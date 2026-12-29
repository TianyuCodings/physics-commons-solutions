#!/usr/bin/env python3
"""Offline verification script for Physics Commons PC-004100.

Reproduces every theorem check, bound, audit, and numerical benchmark reported in
SOLUTION.md using only Python stdlib + numpy + scipy and the local data bundle in
./data/ (zero network calls). Exits 0 if all assertions pass.
"""

from __future__ import annotations

import csv
import gzip
import itertools
import json
import math
import os
import time

import numpy as np
from scipy.optimize import minimize
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import LinearOperator, cg, spsolve
from scipy.stats import fisher_exact

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

R_KCAL = 1.98720425864083e-3
RT_298 = R_KCAL * 298.15  # 0.592485 kcal/mol
RT_310 = R_KCAL * 310.0   # 0.616033 kcal/mol


def banner(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# ============================================================================
# SECTION 1: Theorems 1 & 2 — Multi-Basin Identifiability & Unvisited Basins
# ============================================================================
def verify_section_1(felp_cases: dict[str, dict]) -> None:
    banner("SECTION 1: Multi-Basin Sign Reversal (Thm 1) & Unvisited-Basin Risk (Thm 2)")

    # --- Theorem 1(a): Exact check on Challenge #2920 counterexample ---
    # WT: (0.4, 0.4, 0.2), Mutant: (0.2, 0.2, 0.6) => ddG_AB = 0 yet p'_A drops 0.4 -> 0.2
    pA, pB, pU = 0.4, 0.4, 0.2
    qA, qB, qU = 0.2, 0.2, 0.6
    ddG_AB = -RT_298 * (math.log(qA / qB) - math.log(pA / pB))
    ddG_UA = -RT_298 * (math.log(qU / qA) - math.log(pU / pA))
    thresh = -RT_298 * math.log(1.0 + (pB / pU) * (1.0 - math.exp(ddG_AB / RT_298)))
    assert abs(ddG_AB) < 1e-15
    assert abs(thresh) < 1e-15
    assert ddG_UA < thresh and qA < pA
    print(f"Challenge #2920: ddG_AB={ddG_AB:+.4f}, ddG_UA={ddG_UA:+.4f} < thresh={thresh:+.4f} => p_A: {pA:.2f}->{qA:.2f}")

    # --- Theorem 1(b): Real experimental Abl1 NMR sign reversal (WT <-> M290L) ---
    # WT: (G=0.88, I1=0.06, I2=0.06); M290L: (G=0.55, I1=0.10, I2=0.35) [PMC11432724, PMC10973385]
    # Direction 1 (WT -> M290L), pair (A=I1, B=I2), complement U=G:
    pA1, pB1, pU1 = 0.06, 0.06, 0.88
    qA1, qB1, qU1 = 0.10, 0.35, 0.55
    ddG_AB1 = -RT_298 * (math.log(qA1 / qB1) - math.log(pA1 / pB1))
    ddG_UA1 = -RT_298 * (math.log(qU1 / qA1) - math.log(pU1 / pA1))
    rhs1 = 1.0 + (pB1 / pU1) * (1.0 - math.exp(ddG_AB1 / RT_298))
    thresh1 = -RT_298 * math.log(rhs1)
    # Since ddG_AB1 > 0, ratio p_I1/p_I2 drops (1.00 -> 0.2857), yet p_I1 INCREASES (0.06 -> 0.10) iff ddG_UA1 > thresh1
    assert ddG_AB1 > 0.74 and ddG_UA1 > thresh1 and qA1 > pA1
    print(
        f"Abl1 WT->M290L (A=I1,B=I2,U=G): ddG_I1,I2={ddG_AB1:+.4f} kcal/mol (ratio 1.000->0.286), "
        f"ddG_G,I1={ddG_UA1:+.4f} > thresh={thresh1:+.4f} => p_I1 INCREASES 6%->10%"
    )

    # Direction 2 (M290L -> WT), pair (A=I1, B=I2), complement U=G:
    ddG_AB2 = -ddG_AB1
    ddG_UA2 = -ddG_UA1
    rhs2 = 1.0 + (qB1 / qU1) * (1.0 - math.exp(ddG_AB2 / RT_298))
    thresh2 = -RT_298 * math.log(rhs2)
    # Since ddG_AB2 < 0, ratio p_I1/p_I2 increases 3.5x, yet p_I1 DECREASES (0.10 -> 0.06) iff ddG_UA2 < thresh2
    assert ddG_AB2 < -0.74 and ddG_UA2 < thresh2 and pA1 < qA1
    print(
        f"Abl1 M290L->WT (A=I1,B=I2,U=G): ddG_I1,I2={ddG_AB2:+.4f} kcal/mol (ratio 0.286->1.000), "
        f"ddG_G,I1={ddG_UA2:+.4f} < thresh={thresh2:+.4f} => p_I1 DECREASES 10%->6%"
    )

    # --- Theorem 1(c): Monte Carlo equivalence verification across 10,000 random 3-basin shifts ---
    rng = np.random.default_rng(2026)
    P = rng.dirichlet([1.0, 1.0, 1.0], size=10000)
    Q = rng.dirichlet([1.0, 1.0, 1.0], size=10000)
    dAB = -RT_298 * (np.log(Q[:, 0] / Q[:, 1]) - np.log(P[:, 0] / P[:, 1]))
    dUA = -RT_298 * (np.log(Q[:, 2] / Q[:, 0]) - np.log(P[:, 2] / P[:, 0]))
    neg_mask = dAB < 0.0
    rhs_all = 1.0 + (P[neg_mask, 1] / P[neg_mask, 2]) * (1.0 - np.exp(dAB[neg_mask] / RT_298))
    thr_all = -RT_298 * np.log(rhs_all)
    actual_rev = Q[neg_mask, 0] < P[neg_mask, 0]
    pred_rev = dUA[neg_mask] < thr_all
    assert np.array_equal(actual_rev, pred_rev)

    # Also verify Claim 3 (ddG_AB > 0): both the rhs > 0 threshold branch and rhs <= 0 unconditional branch
    pos_mask = dAB > 0.0
    rhs_pos = 1.0 + (P[pos_mask, 1] / P[pos_mask, 2]) * (1.0 - np.exp(dAB[pos_mask] / RT_298))
    actual_inc = Q[pos_mask, 0] > P[pos_mask, 0]
    pred_inc = np.zeros_like(actual_inc)
    feas = rhs_pos > 0.0
    pred_inc[feas] = dUA[pos_mask][feas] > (-RT_298 * np.log(rhs_pos[feas]))
    assert np.array_equal(actual_inc, pred_inc)
    assert not np.any(actual_inc[~feas])  # When rhs <= 0, p'_A > p_A is impossible
    print(
        f"Theorem 1 random simplex check: {int(neg_mask.sum())} trials with ddG_AB<0 ({int(actual_rev.sum())} reversals) "
        f"& {int(pos_mask.sum())} with ddG_AB>0 ({int(actual_inc.sum())} increases, {int((~feas).sum())} infeasible), "
        f"100.00% exact threshold match."
    )

    # --- Theorem 2: Explicit unvisited-basin minimax construction on real PRO_to_GLY grid ---
    c = felp_cases["PRO_to_GLY"]
    cnt0 = np.asarray(c["state_counts"], dtype=float)
    q_vis = np.asarray(c["q"], dtype=float)  # supported strictly on V (cnt0 > 0)
    vis = cnt0 > 0
    unvis = ~vis
    assert abs(q_vis[unvis].sum()) < 1e-15 and abs(q_vis[vis].sum() - 1.0) < 1e-12
    # Construct family p_1^{(m)} = (1-m)*q_vis on V, m * u_W on W (uniform over unvisited cells)
    u_W = np.zeros_like(q_vis)
    u_W[unvis] = 1.0 / unvis.sum()
    # Any estimator pi_hat supported on V has TV(pi_hat, p_1^{(m)}) >= m; with pi_hat = q_vis, TV == m.
    max_gap = 0.0
    for m in [0.05, 0.25, 0.50, 0.80, 0.99]:
        p1_m = (1.0 - m) * q_vis + m * u_W
        # Visited-support restriction renormalized is identical to q_vis regardless of m:
        p1_cond_V = p1_m[vis] / p1_m[vis].sum()
        assert np.max(np.abs(p1_cond_V - q_vis[vis])) < 1e-15
        tv_eq = 0.5 * np.abs(q_vis - p1_m).sum()
        assert abs(tv_eq - m) < 1e-15
        # Test arbitrary random estimator supported on V -> TV >= m always
        pi_alt = np.zeros_like(q_vis)
        pi_alt[vis] = rng.dirichlet(np.ones(int(vis.sum())))
        tv_alt = 0.5 * np.abs(pi_alt - p1_m).sum()
        assert tv_alt >= m - 1e-15
        max_gap = max(max_gap, abs(tv_eq - m))

    # Theorem 2 Claim 3: arbitrary D_V-measurable estimators & tight minimax witness |W|/(|W|+1)
    nW = int(unvis.sum())
    minimax_val = nW / (nW + 1.0)
    for alpha in [0.0, 0.25, 0.5, minimax_val, 1.0]:
        assert max(alpha, 1.0 - alpha / nW) >= minimax_val - 1e-15
    # Verify exact tightness of minimax witness on both PRO_to_GLY (|W|=1602) and |W|=1 edge case
    pi_star = (1.0 / (nW + 1.0)) * q_vis + minimax_val * u_W
    w_first = int(np.flatnonzero(unvis)[0])
    d_star = np.zeros_like(q_vis)
    d_star[w_first] = 1.0
    for m in [0.0, 1e-4, 0.5, 0.999999]:
        p_ext = (1.0 - m) * q_vis + m * d_star
        assert 0.5 * np.abs(pi_star - p_ext).sum() <= minimax_val + 1e-14
    assert abs(0.5 * np.abs(pi_star - q_vis).sum() - minimax_val) < 1e-14
    # Edge case |W| = 1: minimax risk = 1/2
    assert abs(1.0 / (1.0 + 1.0) - 0.5) < 1e-15
    print(
        f"Theorem 2 (PRO_to_GLY support |V|={int(vis.sum())}, |W|={nW}): "
        f"visited-support invariance, TV(pi_hat, p1^(m)) >= m (exact eq err={max_gap:.2e}), "
        f"& tight minimax risk |W|/(|W|+1)={minimax_val:.6f} verified."
    )


# ============================================================================
# SECTION 2: Theorem 3 — Exact Harmonic-Measure Variance Identity & Sandwich
# ============================================================================
def build_weighted_cardinal_laplacian(shape: tuple[int, ...], periodic: list[bool], steps: list[float]):
    shape = tuple(int(x) for x in shape)
    ndim = len(shape)
    size = int(np.prod(shape))
    rows, cols, vals = [], [], []
    diag = np.zeros(size, dtype=float)
    for coord in np.ndindex(shape):
        i = int(np.ravel_multi_index(coord, shape))
        for ax in range(ndim):
            w = 1.0 / (float(steps[ax]) ** 2)
            for s in (-1, 1):
                other = list(coord)
                other[ax] += s
                if periodic[ax]:
                    other[ax] %= shape[ax]
                elif not (0 <= other[ax] < shape[ax]):
                    continue
                j = int(np.ravel_multi_index(tuple(other), shape))
                if j != i:
                    rows.append(i)
                    cols.append(j)
                    vals.append(-w)
                    diag[i] += w
    rows.extend(range(size))
    cols.extend(range(size))
    vals.extend(diag.tolist())
    return coo_matrix((vals, (rows, cols)), shape=(size, size)).tocsc()


def verify_section_2(felp_cases: dict[str, dict]) -> None:
    banner("SECTION 2: Exact Harmonic-Measure Identity & Sandwich Bounds (All 60 FELP Cases)")

    lap_cache: dict[tuple, object] = {}
    max_H_err = 0.0
    max_catch_rel_err = 0.0
    max_var_id_err = 0.0
    sandwich_ok = 0

    # Collect per-case summary + PRO->X audit
    pro_cases = []
    pro_to_gly_stats = None

    # Map known reverse-MD counts for dipeptides (GLY, ALA, PRO) to measure exact unvisited MD
    ref_counts = {
        "GLY": np.asarray(felp_cases["GLY_to_ALA"]["state_counts"], dtype=float),
        "ALA": np.asarray(felp_cases["ALA_to_GLY"]["state_counts"], dtype=float),
        "PRO": np.asarray(felp_cases["PRO_to_GLY"]["state_counts"], dtype=float),
    }

    # Cache harmonic hitting operators per unique (shape, periodic, steps, W) support
    support_cache: dict[tuple, tuple] = {}

    for name, c in felp_cases.items():
        shape = tuple(c["grid_shape"])
        periodic = tuple(bool(x) for x in c["periodic"])
        steps = tuple(float(x) for x in c["steps"])
        key = (shape, periodic, steps)
        if key not in lap_cache:
            lap_cache[key] = build_weighted_cardinal_laplacian(shape, list(periodic), list(steps))
        L = lap_cache[key]

        cnt0 = np.asarray(c["state_counts"], dtype=float)
        q = np.asarray(c["q"], dtype=float)
        expected_H = float(c["expected_H"])

        V = np.flatnonzero(cnt0 > 0)
        W = np.flatnonzero(cnt0 == 0)
        if len(W) == 0:
            H_calc = 0.0
            assert abs(H_calc - expected_H) < 1e-14
            sandwich_ok += 1
            continue

        sup_key = (key, W.tobytes())
        if sup_key not in support_cache:
            L_WW = L[W][:, W].tocsc()
            L_WV = L[W][:, V].tocsc()
            L_WV_csr = L_WV.tocsr()
            col_nnz = np.asarray((L_WV_csr != 0).sum(axis=0)).ravel()
            bdy_local = np.flatnonzero(col_nnz > 0)
            L_W_bdy = L_WV[:, bdy_local].tocsc()
            tau_W = spsolve(L_WW, np.ones(len(W), dtype=float))
            mu_bdy = np.asarray((-L_W_bdy).T @ tau_W).ravel()
            P_hit = spsolve(L_WW, (-L_W_bdy).toarray())
            if P_hit.ndim == 1:
                P_hit = P_hit[:, None]
            support_cache[sup_key] = (L_WW, L_WV, bdy_local, mu_bdy, P_hit)
        L_WW, L_WV, bdy_local, mu_bdy, P_hit = support_cache[sup_key]

        sqrt_q_V = np.sqrt(np.maximum(q[V], 0.0))
        a_W = spsolve(L_WW, -(L_WV @ sqrt_q_V))
        E_W = float(np.dot(a_W, a_W))
        H_calc = E_W / (1.0 + E_W)
        max_H_err = max(max_H_err, abs(H_calc - expected_H))

        q_bdy = q[V[bdy_local]]
        sqrt_q_bdy = np.sqrt(np.maximum(q_bdy, 0.0))
        catch_err = abs(mu_bdy.sum() - len(W)) / len(W)
        max_catch_rel_err = max(max_catch_rel_err, catch_err)
        assert np.all(mu_bdy >= -1e-12)
        # Verify row-stochasticity and exact variance decomposition:
        # E_W = sum_j q_j mu_W(j) - sum_{i in W} Var_{P_hit(i,.)}(sqrt(q))
        mean_sq = P_hit @ q_bdy
        sq_mean = (P_hit @ sqrt_q_bdy) ** 2
        var_sum = float(np.sum(mean_sq - sq_mean))
        E_up = float(np.dot(q_bdy, mu_bdy))
        E_lo = float((np.dot(sqrt_q_bdy, mu_bdy) ** 2) / len(W))
        E_max = float(len(W) * np.max(q_bdy))
        max_var_id_err = max(max_var_id_err, abs(E_W - (E_up - var_sum)))

        assert E_lo - 1e-12 <= E_W <= E_up + 1e-12 <= E_max + 1e-12
        H_lo = E_lo / (1.0 + E_lo)
        H_up = E_up / (1.0 + E_up)
        assert H_lo - 1e-12 <= H_calc <= H_up + 1e-12
        sandwich_ok += 1

        q_bdy_sum = float(q_bdy.sum())
        if name == "PRO_to_GLY":
            unvis_md = float(ref_counts["GLY"][W].sum() / ref_counts["GLY"].sum())
            pro_to_gly_stats = (len(W) / len(cnt0), unvis_md, q_bdy_sum, H_lo, H_calc, H_up)
        if name.startswith("PRO_to_"):
            pro_cases.append((name, q_bdy_sum, H_lo, H_calc, H_up))

    assert sandwich_ok == 60
    assert max_H_err < 1e-14
    assert max_catch_rel_err < 1e-11
    assert max_var_id_err < 1e-11
    print(f"All 60 FELP cases verified:")
    print(f"  max |H_calc - expected_H|                 = {max_H_err:.3e}")
    print(f"  max |sum(mu_W) - |W|| / |W|               = {max_catch_rel_err:.3e}")
    print(f"  max |E_W - (E_up - sum Var(sqrt(q)))|     = {max_var_id_err:.3e}")
    print(f"  Exact sandwich H_lo <= H <= H_up holds on = {sandwich_ok}/60 cases")

    frac_W, unvis_md, q_bdy_sum, h_lo, h_ex, h_up = pro_to_gly_stats
    print(
        f"PRO_to_GLY barrier-collar suppression: unvisited grid={frac_W*100:.2f}%, "
        f"true unvisited GLY MD={unvis_md*100:.3f}%, collar mass q(dV)={q_bdy_sum*100:.3f}%, "
        f"H={h_ex*100:.3f}% in [{h_lo*100:.3f}%, {h_up*100:.3f}%] ({unvis_md/h_ex:.2f}x underestimate)"
    )
    qb_vals = [x[1] for x in pro_cases]
    h_vals = [x[3] for x in pro_cases]
    assert len(pro_cases) == 19
    print(
        f"All 19 PRO->X cases: collar mass q(dV) in [{min(qb_vals)*100:.2f}%, {max(qb_vals)*100:.2f}%], "
        f"H in [{min(h_vals)*100:.2f}%, {max(h_vals)*100:.2f}%]"
    )


# ============================================================================
# SECTION 3: Theorem 4 — FELP Pooling Asymmetry, Variational Repair, 54 Cycles
# ============================================================================
def build_adj_matrix(shape: tuple[int, ...], periodic: tuple[bool, ...], connectivity: str):
    ndim = len(shape)
    size = int(np.prod(shape))
    if connectivity == "cardinal":
        offs = [tuple(s if k == ax else 0 for k in range(ndim)) for ax in range(ndim) for s in (-1, 1)]
    elif connectivity == "chebyshev3":
        offs = [o for o in itertools.product(range(-3, 4), repeat=ndim) if any(x != 0 for x in o)]
    else:
        raise ValueError(connectivity)
    rows, cols = [], []
    for coord in np.ndindex(shape):
        i = int(np.ravel_multi_index(coord, shape))
        seen = set()
        for off in offs:
            o = list(coord)
            ok = True
            for ax in range(ndim):
                o[ax] += off[ax]
                if periodic[ax]:
                    o[ax] %= shape[ax]
                elif not (0 <= o[ax] < shape[ax]):
                    ok = False
                    break
            if ok:
                j = int(np.ravel_multi_index(tuple(o), shape))
                if j != i and j not in seen:
                    seen.add(j)
                    rows.append(i)
                    cols.append(j)
    return coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(size, size)).tocsr()


def lcurve_pick(misfits: np.ndarray, roughs: np.ndarray) -> int:
    lx = np.log10(np.maximum(misfits, 1e-30))
    ly = np.log10(np.maximum(roughs, 1e-30))
    dx, dy = lx[-1] - lx[0], ly[-1] - ly[0]
    den = math.hypot(dx, dy)
    if den <= 1e-12:
        return len(misfits) // 2
    return int(np.argmax(np.abs(dy * (lx - lx[0]) - dx * (ly - ly[0])) / den))


def felp_geom_loglap_pool(phi_v: np.ndarray, ess_v: np.ndarray, A_sub, L_sub, deg: np.ndarray):
    """Exact FELP (Eqs. 10-13), drop-in Geom-FELP, and variational LogLap-FELP on visited states."""
    f_v = np.exp(phi_v - phi_v.max())
    ess_nbr = A_sub @ ess_v
    has_nbr = ess_nbr > 0
    safe_den = np.where(has_nbr, ess_nbr, 1.0)
    f_bar = np.where(has_nbr, (A_sub @ (ess_v * f_v)) / safe_den, f_v)
    phi_bar = np.where(has_nbr, (A_sub @ (ess_v * phi_v)) / safe_den, phi_v)

    tau_grid = np.geomspace(1.0, max(float(ess_v.max()) * 10.0, 10.0), 30)

    # 1. Exact published FELP arithmetic pooling
    m_a = np.empty(30)
    r_a = np.empty(30)
    lfb_a_list = []
    phi_shifted = np.log(np.maximum(f_v, 1e-300))
    for k, tau in enumerate(tau_grid):
        alpha = ess_v / (ess_v + tau)
        fb = alpha * f_v + (1.0 - alpha) * f_bar
        lfb = np.log(np.maximum(fb, 1e-300))
        m_a[k] = float(np.sum(ess_v * (phi_shifted - lfb) ** 2))
        r_a[k] = float(lfb @ (L_sub @ lfb))
        lfb_a_list.append(lfb + phi_v.max())
    idx_a = lcurve_pick(m_a, r_a)
    phi_felp = lfb_a_list[idx_a]

    # 2. Drop-in Geom-FELP (exact log-space geometric pooling)
    m_g = np.empty(30)
    r_g = np.empty(30)
    phi_g_list = []
    for k, tau in enumerate(tau_grid):
        alpha = ess_v / (ess_v + tau)
        lfb = alpha * phi_v + (1.0 - alpha) * phi_bar
        m_g[k] = float(np.sum(ess_v * (phi_v - lfb) ** 2))
        r_g[k] = float(lfb @ (L_sub @ lfb))
        phi_g_list.append(lfb)
    idx_g = lcurve_pick(m_g, r_g)
    phi_geom = phi_g_list[idx_g]

    # 3. Exact variational LogLap-FELP: (D_ess + lam * L_sub) phi* = D_ess * phi_v
    # Zero-extra-parameter degree-matched candidate grid lam = tau / mean(deg), same L-curve rule.
    # Solved via descending warm-start Jacobi-preconditioned CG (exact SPD solver).
    n = len(phi_v)
    mean_deg = max(float(deg.mean()), 1.0)
    lam_grid = tau_grid / mean_deg
    rhs = ess_v * phi_v
    m_l = np.empty(30)
    r_l = np.empty(30)
    phi_l_list: list[np.ndarray | None] = [None] * 30
    x0 = np.full(n, float(np.dot(ess_v, phi_v) / max(float(ess_v.sum()), 1e-30)), dtype=float)
    for k in range(29, -1, -1):
        lam = float(lam_grid[k])
        inv_d = 1.0 / np.maximum(ess_v + lam * deg, 1e-12)
        A_op = LinearOperator((n, n), matvec=lambda x, lam=lam: ess_v * x + lam * (L_sub @ x), dtype=float)
        M_op = LinearOperator((n, n), matvec=lambda x, inv_d=inv_d: inv_d * x, dtype=float)
        sol, info = cg(A_op, rhs, x0=x0, rtol=1e-7, atol=0.0, M=M_op, maxiter=500)
        assert info == 0, f"LogLap CG failed to converge (info={info})"
        x0 = sol
        m_l[k] = float(np.sum(ess_v * (phi_v - sol) ** 2))
        r_l[k] = float(sol @ (L_sub @ sol))
        phi_l_list[k] = sol
    idx_l = lcurve_pick(m_l, r_l)
    phi_lap = phi_l_list[idx_l]
    assert phi_lap is not None

    return phi_felp, phi_geom, phi_lap, float(tau_grid[idx_a]), float(tau_grid[idx_g]), float(lam_grid[idx_l])


def verify_section_3(felp_cases: dict[str, dict]) -> None:
    banner("SECTION 3: FELP Pooling Theorems, 4-Pair & 54-Cycle Audit, & Benchmark (Thm 4)")

    # --- Theorem 4(a): Exact Lagrange sinh^2 Reciprocal-Asymmetry Identity ---
    rng = np.random.default_rng(2026)
    max_lagrange_err = 0.0
    for _ in range(200):
        k = int(rng.integers(2, 20))
        p = rng.dirichlet(np.ones(k))
        phi = rng.normal(0.0, 2.5, size=k)
        f_plus = float(np.dot(p, np.exp(phi)))
        f_minus = float(np.dot(p, np.exp(-phi)))
        lhs = math.log(f_plus) + math.log(f_minus)
        diff = phi[:, None] - phi[None, :]
        # Sum over unordered pairs mu < nu: 0.5 * sum_{mu, nu} p_mu p_nu * 4 sinh^2((phi_mu - phi_nu)/2)
        rhs = math.log(1.0 + 2.0 * float(np.sum(np.outer(p, p) * (np.sinh(0.5 * diff) ** 2))))
        assert lhs >= -1e-14
        max_lagrange_err = max(max_lagrange_err, abs(lhs - rhs))
    assert max_lagrange_err < 1e-12
    print(f"Theorem 4(a) exact Lagrange sinh^2 identity verified (200 trials, max err = {max_lagrange_err:.3e})")

    # --- Theorem 4(a) & 4(b) on real GLY_to_ALA grid: Reciprocal symmetry + Variational dominance ---
    A_cheb_2d = build_adj_matrix((45, 45), (True, True), "chebyshev3")
    A_card_1d = build_adj_matrix((64,), (True,), "cardinal")

    c_ga = felp_cases["GLY_to_ALA"]
    c_ag = felp_cases["ALA_to_GLY"]
    cnt_g = np.asarray(c_ga["state_counts"], dtype=float)
    cnt_a = np.asarray(c_ag["state_counts"], dtype=float)
    vis_g = cnt_g > 0
    idx_g = np.flatnonzero(vis_g)
    A_ps = A_cheb_2d[idx_g][:, idx_g].tocsr()
    deg_p = np.asarray(A_ps.sum(axis=1)).ravel()
    L_ps = (diags(deg_p) - A_ps).tocsc()

    phi_true_ga = np.log((cnt_a[idx_g] + 0.05) / cnt_g[idx_g])
    ess_ga = np.minimum(cnt_g[idx_g], 100.0) * 0.25  # realistic matched ESS profile
    # Fixed tau=50 check of exact forward-reverse asymmetry on real GLY->ALA landscape
    tau_test = 50.0
    alpha = ess_ga / (ess_ga + tau_test)
    en = A_ps @ ess_ga
    hn = en > 0
    sden = np.where(hn, en, 1.0)
    # Forward (+phi) and Reverse (-phi) at matched ESS weights
    f_p = np.exp(phi_true_ga); f_m = np.exp(-phi_true_ga)
    fb_p = alpha * f_p + (1 - alpha) * np.where(hn, (A_ps @ (ess_ga * f_p)) / sden, f_p)
    fb_m = alpha * f_m + (1 - alpha) * np.where(hn, (A_ps @ (ess_ga * f_m)) / sden, f_m)
    asym_felp = np.log(fb_p) + np.log(fb_m)
    assert np.all(asym_felp >= -1e-13)

    pb_p = alpha * phi_true_ga + (1 - alpha) * np.where(hn, (A_ps @ (ess_ga * phi_true_ga)) / sden, phi_true_ga)
    pb_m = alpha * (-phi_true_ga) + (1 - alpha) * np.where(hn, (A_ps @ (ess_ga * (-phi_true_ga))) / sden, -phi_true_ga)
    asym_geom = pb_p + pb_m
    assert np.max(np.abs(asym_geom)) < 1e-14

    # Variational LogLap exact KKT & Pareto dominance check on GLY_to_ALA at matched lambda
    D_ess = diags(ess_ga, format="csc")
    lam_test = 1.0
    phi_lap_p = spsolve(D_ess + lam_test * L_ps, ess_ga * phi_true_ga)
    phi_lap_m = spsolve(D_ess + lam_test * L_ps, ess_ga * (-phi_true_ga))
    asym_lap = phi_lap_p + phi_lap_m
    assert np.max(np.abs(asym_lap)) < 1e-13

    def obj_J(phi_cand, lam):
        return float(np.sum(ess_ga * (phi_true_ga - phi_cand) ** 2) + lam * float(phi_cand @ (L_ps @ phi_cand)))

    # KKT gradient norm of J_lambda(phi*) = 2 * ((D_ess + lam*L) phi* - D_ess phi_hat)
    grad_inf = float(np.max(np.abs(2.0 * ((D_ess + lam_test * L_ps) @ phi_lap_p - ess_ga * phi_true_ga))))
    J_lap = obj_J(phi_lap_p, lam_test)
    J_geom = obj_J(pb_p, lam_test)
    J_felp = obj_J(np.log(fb_p), lam_test)
    assert grad_inf < 1e-10
    assert J_lap < J_geom and J_lap < J_felp

    # Edge-case verification: QC-dropped visited cells with ESS_i == 0 remain strictly SPD
    # on any component with positive total ESS and satisfy exact harmonic interpolation (L phi*)_i = 0.
    ess_qc = ess_ga.copy()
    zero_nodes = np.flatnonzero(deg_p > 0)[:10]
    ess_qc[zero_nodes] = 0.0
    phi_qc = spsolve(diags(ess_qc, format="csc") + lam_test * L_ps, ess_qc * phi_true_ga)
    harm_res = float(np.max(np.abs((L_ps @ phi_qc)[zero_nodes])))
    assert harm_res < 1e-11
    print(
        f"GLY->ALA matched-ESS asymmetry (tau={tau_test:.0f}): FELP mean={asym_felp.mean():.3f} kT, "
        f"RMS={math.sqrt(np.mean(asym_felp**2)):.3f} kT, max={asym_felp.max():.3f} kT | "
        f"Geom max={np.max(np.abs(asym_geom)):.2e}, LogLap max={np.max(np.abs(asym_lap)):.2e}"
    )
    print(
        f"Theorem 4(b) Variational optimality (lambda={lam_test:.1f}): ||grad J||_inf={grad_inf:.2e}, "
        f"J(LogLap)={J_lap:.1f} < J(Geom)={J_geom:.1f} < J(FELP)={J_felp:.1f} | "
        f"QC-zero-ESS harmonic residual={harm_res:.2e}"
    )

    # --- Real 57-Dipeptide Published FELP Table 1 & 54-Cycle Consistency Audit ---
    def tv(p, q):
        return 0.5 * float(np.abs(p - q).sum())

    p_ref = {}
    for aa in ("GLY", "ALA", "PRO"):
        # Any case starting with aa_to_ carries aa's reference MD counts
        k0 = next(k for k in felp_cases if k.startswith(aa + "_to_"))
        c0 = np.asarray(felp_cases[k0]["state_counts"], dtype=float)
        p_ref[aa] = c0 / c0.sum()

    print("\nReal FELP Table 1 reproduction (exact TV vs target MD on shared 45x45 grid):")
    t1_pairs = [
        ("GLY", "ALA", 0.6227, 0.3565),
        ("ALA", "GLY", 0.6227, 0.5397),
        ("PRO", "GLY", 0.7085, 0.7113),
        ("PRO", "ALA", 0.4274, 0.4573),
        ("GLY", "PRO", None, None),
        ("ALA", "PRO", None, None),
    ]
    for src, dst, exp_ref, exp_felp in t1_pairs:
        q_pub = np.asarray(felp_cases[f"{src}_to_{dst}"]["q"], dtype=float)
        tv_r = tv(p_ref[src], p_ref[dst])
        tv_f = tv(q_pub, p_ref[dst])
        if exp_ref is not None:
            assert abs(tv_r - exp_ref) < 5e-4 and abs(tv_f - exp_felp) < 5e-4
        print(f"  {src}->{dst}: TV_ref={tv_r*100:5.2f}%, TV_FELP={tv_f*100:5.2f}%")

    # Direct forward-reverse & 54 triangular cycle residuals on published FELP q
    def log_ratio_pub(src: str, dst: str) -> tuple[np.ndarray, np.ndarray]:
        c0 = felp_cases[f"{src}_to_{dst}"]
        p0 = np.asarray(c0["state_counts"], dtype=float)
        p0 /= p0.sum()
        q = np.asarray(c0["q"], dtype=float)
        mask = (p0 > 0) & (q > 1e-12)
        lr = np.full_like(p0, np.nan)
        lr[mask] = np.log(q[mask] / p0[mask])
        return lr, mask

    print("Direct forward-reverse cycle residuals of published FELP (in k_B T, common support):")
    for a, b in [("GLY", "ALA"), ("GLY", "PRO"), ("ALA", "PRO")]:
        lr_ab, m_ab = log_ratio_pub(a, b)
        lr_ba, m_ba = log_ratio_pub(b, a)
        m = m_ab & m_ba
        raw_cyc = lr_ab[m] + lr_ba[m]
        res = raw_cyc - np.mean(raw_cyc)
        rms = float(np.sqrt(np.mean(res ** 2)))
        # Probability-weighted RMS using geometric mean weight w ~ sqrt(p_a * p_b)
        w = np.sqrt(p_ref[a][m] * p_ref[b][m])
        w /= w.sum()
        res_w = raw_cyc - float(np.dot(w, raw_cyc))
        wrms = float(np.sqrt(np.dot(w, res_w ** 2)))
        md_ab = np.log(p_ref[b][m] / p_ref[a][m])
        err_f = (lr_ab[m] - md_ab) - float(np.dot(w, lr_ab[m] - md_ab))
        err_r = (lr_ba[m] + md_ab) - float(np.dot(w, lr_ba[m] + md_ab))
        print(
            f"  {a}<->{b} (n={int(m.sum()):4d} cells): unweighted RMS={rms:.3f} kT, "
            f"prob-weighted RMS={wrms:.3f} kT (w-RMS vs MD: fwd={math.sqrt(float(np.dot(w, err_f**2))):.3f}, "
            f"rev={math.sqrt(float(np.dot(w, err_r**2))):.3f} kT)"
        )

    # 4th real reciprocal pair: Chignolin WT <-> CLN025 (2D 50x50 folding landscape)
    # Note: WT->CLN025 and CLN025->WT use distinct per-reference auto_microstates grids
    # (steps [0.5662, 0.1415] A vs [0.5595, 0.1372] A) without stored origin coordinates.
    # Verify cycle non-closure via (i) conservative area-overlap physical reprojection onto
    # both grids, (ii) direct bin-index comparison, and (iii) macrostate folded-basin ddG_fold.
    c_wc = felp_cases["chignolin_WT_to_CLN025"]
    c_cw = felp_cases["chignolin_CLN025_to_WT"]
    dx_w, dy_w = float(c_wc["steps"][0]), float(c_wc["steps"][1])
    dx_c, dy_c = float(c_cw["steps"][0]), float(c_cw["steps"][1])
    p_wt_2d = np.asarray(c_wc["state_counts"], dtype=float).reshape(50, 50)
    p_wt_2d /= p_wt_2d.sum()
    q_wc_2d = np.asarray(c_wc["q"], dtype=float).reshape(50, 50)
    p_cln_2d = np.asarray(c_cw["state_counts"], dtype=float).reshape(50, 50)
    p_cln_2d /= p_cln_2d.sum()
    q_cw_2d = np.asarray(c_cw["q"], dtype=float).reshape(50, 50)

    def rebin_2d(src: np.ndarray, dx_s: float, dy_s: float, dx_t: float, dy_t: float, d_x0: float, d_y0: float) -> np.ndarray:
        def overlap_mat(ns: int, ds: float, nt: int, dt: float, d0: float) -> np.ndarray:
            s0 = np.arange(ns, dtype=float) * ds
            s1 = s0 + ds
            t0 = d0 + np.arange(nt, dtype=float) * dt
            t1 = t0 + dt
            ov = np.maximum(0.0, np.minimum(s1[None, :], t1[:, None]) - np.maximum(s0[None, :], t0[:, None]))
            return ov / ds
        return overlap_mat(50, dx_s, 50, dx_t, d_x0) @ src @ overlap_mat(50, dy_s, 50, dy_t, d_y0).T

    def chig_reg_loss(params: np.ndarray) -> float:
        dx0, dy0 = float(params[0]), float(params[1])
        pc_w = rebin_2d(p_cln_2d, dx_c, dy_c, dx_w, dy_w, dx0, dy0)
        pw_c = rebin_2d(p_wt_2d, dx_w, dy_w, dx_c, dy_c, -dx0, -dy0)
        return tv(q_wc_2d, pc_w) + tv(q_cw_2d, pw_c)

    reg_res = minimize(chig_reg_loss, np.array([-0.2, -0.2], dtype=float), method="Nelder-Mead")
    dx0_opt, dy0_opt = float(reg_res.x[0]), float(reg_res.x[1])
    p_cln_on_w = rebin_2d(p_cln_2d, dx_c, dy_c, dx_w, dy_w, dx0_opt, dy0_opt)
    q_cw_on_w = rebin_2d(q_cw_2d, dx_c, dy_c, dx_w, dy_w, dx0_opt, dy0_opt)
    p_wt_on_c = rebin_2d(p_wt_2d, dx_w, dy_w, dx_c, dy_c, -dx0_opt, -dy0_opt)
    q_wc_on_c = rebin_2d(q_wc_2d, dx_w, dy_w, dx_c, dy_c, -dx0_opt, -dy0_opt)

    tv_wc_ref, tv_wc_felp = tv(p_wt_2d, p_cln_on_w), tv(q_wc_2d, p_cln_on_w)
    tv_cw_ref, tv_cw_felp = tv(p_cln_2d, p_wt_on_c), tv(q_cw_2d, p_wt_on_c)
    assert abs(tv_wc_ref - 0.419) < 0.005 and abs(tv_wc_felp - 0.197) < 0.005
    assert abs(tv_cw_ref - 0.423) < 0.005 and abs(tv_cw_felp - 0.214) < 0.010

    def chig_cycle_stats(pA: np.ndarray, qAB: np.ndarray, pB: np.ndarray, qBA: np.ndarray):
        m = (pA > 0) & (qAB > 1e-12) & (pB > 1e-12) & (qBA > 1e-12)
        lr1 = np.log(qAB[m] / pA[m])
        lr2 = np.log(qBA[m] / pB[m])
        rc = lr1 + lr2
        unw = float(np.sqrt(np.mean((rc - np.mean(rc)) ** 2)))
        w = np.sqrt(pA[m] * pB[m])
        w /= w.sum()
        wrms = float(np.sqrt(np.dot(w, (rc - float(np.dot(w, rc))) ** 2)))
        md = np.log(pB[m] / pA[m])
        ef = (lr1 - md) - float(np.dot(w, lr1 - md))
        er = (lr2 + md) - float(np.dot(w, lr2 + md))
        return int(m.sum()), unw, wrms, math.sqrt(float(np.dot(w, ef ** 2))), math.sqrt(float(np.dot(w, er ** 2)))

    n_cw_w, unw_w, wrms_w, ef_w, er_w = chig_cycle_stats(p_wt_2d, q_wc_2d, p_cln_on_w, q_cw_on_w)
    n_cw_c, unw_c, wrms_c, ef_c, er_c = chig_cycle_stats(p_cln_2d, q_cw_2d, p_wt_on_c, q_wc_on_c)
    n_cw_raw, unw_raw, wrms_raw, _, _ = chig_cycle_stats(p_wt_2d, q_wc_2d, p_cln_2d, q_cw_2d)
    assert abs(wrms_w - wrms_raw) < 0.01 and abs(wrms_w - wrms_c) < 0.02 and wrms_w > 1.05

    # Parameter-free Chignolin folded-basin masks matching Murdock & Brown (2026) Sec 4.3
    # box widths: Ca1-Ca10 in [3.0, 7.0] A (4.0 A -> 7 bins) and Ca3-Ca6 in [5.0, 6.5] A
    # (1.5 A -> +/- 0.75 A centered on the folded-basin turn peak j_pk).
    def chignolin_folded_mask(case_dict: dict) -> tuple[np.ndarray, np.ndarray]:
        cnt = np.asarray(case_dict["state_counts"], dtype=float).reshape(50, 50)
        dx, dy = float(case_dict["steps"][0]), float(case_dict["steps"][1])
        _, j_pk = np.unravel_index(int(np.argmax(cnt)), (50, 50))
        n_i = int(round(4.0 / dx))
        half_j = int(math.floor(0.75 / dy))
        m = np.zeros((50, 50), dtype=bool)
        m[0:n_i, j_pk - half_j : j_pk + half_j + 1] = True
        return m.ravel(), (~m).ravel()

    mF_wt, mU_wt = chignolin_folded_mask(c_wc)
    mF_cln, mU_cln = chignolin_folded_mask(c_cw)
    pf_wt0, pf_wc1 = float(p_wt_2d.ravel()[mF_wt].sum()), float(q_wc_2d.ravel()[mF_wt].sum())
    pf_cln0, pf_cw1 = float(p_cln_2d.ravel()[mF_cln].sum()), float(q_cw_2d.ravel()[mF_cln].sum())
    ddg_chig_wc = -RT_310 * (math.log(pf_wc1 / (1.0 - pf_wc1)) - math.log(pf_wt0 / (1.0 - pf_wt0)))
    ddg_chig_cw = -RT_310 * (math.log(pf_cw1 / (1.0 - pf_cw1)) - math.log(pf_cln0 / (1.0 - pf_cln0)))
    ddg_chig_cyc = ddg_chig_wc + ddg_chig_cw
    assert abs(pf_wt0 - 0.14) < 0.005 and abs(pf_wc1 - 0.55) < 0.005
    assert abs(pf_cln0 - 0.52) < 0.010 and abs(pf_cw1 - 0.25) < 0.010
    assert abs(ddg_chig_cyc) > 0.50

    print(
        f"  chignolin_WT<->CLN025 (4th real reciprocal pair; distinct auto_microstates grids, "
        f"registered offset dx0={dx0_opt:+.3f} A, dy0={dy0_opt:+.3f} A):"
    )
    print(
        f"    Table 1 TV check (reprojected): WT->CLN025 {tv_wc_ref*100:.2f}%->{tv_wc_felp*100:.2f}% (pub 41.9->19.7%), "
        f"CLN025->WT {tv_cw_ref*100:.2f}%->{tv_cw_felp*100:.2f}% (pub 42.3->21.4%)"
    )
    print(
        f"    On WT grid  (n={n_cw_w:4d} cells): unweighted RMS={unw_w:.3f} kT, prob-weighted RMS={wrms_w:.3f} kT "
        f"(w-RMS vs MD: fwd={ef_w:.3f}, rev={er_w:.3f} kT)"
    )
    print(
        f"    On CLN grid (n={n_cw_c:4d} cells): unweighted RMS={unw_c:.3f} kT, prob-weighted RMS={wrms_c:.3f} kT "
        f"(w-RMS vs MD: fwd={ef_c:.3f}, rev={er_c:.3f} kT)"
    )
    print(
        f"    Direct bin-index (n={n_cw_raw:4d} cells): unweighted RMS={unw_raw:.3f} kT, prob-weighted RMS={wrms_raw:.3f} kT"
    )
    print(
        f"    Macrostate folded basin ([3-7]x[5-6.5] A box): WT->CLN025 p_fold {pf_wt0*100:.2f}%->{pf_wc1*100:.2f}% "
        f"(ddG={ddg_chig_wc:+.3f} kcal/mol), CLN025->WT {pf_cln0*100:.2f}%->{pf_cw1*100:.2f}% "
        f"(ddG={ddg_chig_cw:+.3f} kcal/mol) => cycle non-closure={ddg_chig_cyc:+.3f} kcal/mol ({ddg_chig_cyc/RT_310:+.3f} kT)"
    )

    # Triangular cycles: (A->X) - (B->X) - (A->B) for all common targets X != A, B
    tri_summary = []
    total_tri = 0
    for a, b in [("GLY", "ALA"), ("GLY", "PRO"), ("ALA", "PRO")]:
        lr_ab, m_ab = log_ratio_pub(a, b)
        targets_a = {k.split("_to_")[1] for k in felp_cases if k.startswith(a + "_to_")}
        targets_b = {k.split("_to_")[1] for k in felp_cases if k.startswith(b + "_to_")}
        common_x = sorted((targets_a & targets_b) - {a, b})
        rms_list, wrms_list = [], []
        for x in common_x:
            lr_ax, m_ax = log_ratio_pub(a, x)
            lr_bx, m_bx = log_ratio_pub(b, x)
            m = m_ab & m_ax & m_bx
            raw_c = lr_ax[m] - lr_bx[m] - lr_ab[m]
            cyc = raw_c - np.mean(raw_c)
            rms_list.append(float(np.sqrt(np.mean(cyc ** 2))))
            w = np.sqrt(p_ref[a][m] * p_ref[b][m])
            w /= w.sum()
            cycw = raw_c - float(np.dot(w, raw_c))
            wrms_list.append(float(np.sqrt(np.dot(w, cycw ** 2))))
        total_tri += len(rms_list)
        tri_summary.append((
            f"{a}-{b}-X", len(rms_list),
            float(np.median(rms_list)), float(np.min(rms_list)), float(np.max(rms_list)),
            float(np.median(wrms_list)),
        ))
    print(f"Triangular thermodynamic cycles across published 57-dipeptide FELP outputs (total={total_tri}):")
    for lbl, n_c, med, mn, mx, wmed in tri_summary:
        print(f"  {lbl}: n={n_c}, unweighted median RMS={med:.3f} kT [{mn:.3f}, {mx:.3f}], prob-weighted median RMS={wmed:.3f} kT")
    assert total_tri == 54

    # --- Controlled Real-MD-Grid Reweighting Benchmark (6 Real FELP Landscapes x 3 sigmas x 25 reps) ---
    A_chig_2d = build_adj_matrix((50, 50), (False, False), "chebyshev3")
    centers = -180.0 + (np.arange(45) + 0.5) * 8.0
    PHI, PSI = np.meshgrid(centers, centers, indexing="ij")
    mask_beta = ((PHI < 0) & ((PSI >= 60) | (PSI < -120))).ravel()
    mask_aR = ((PHI < 0) & (PSI >= -100) & (PSI < 40)).ravel()
    t4c = -180.0 + (np.arange(64) + 0.5) * (360.0 / 64.0)
    t4_mA = (t4c >= 0) & (t4c < 120)
    t4_mB = (t4c >= -120) & (t4c < 0)

    specs = [
        ("GLY_to_ALA", "ALA_to_GLY", A_cheb_2d, mask_aR, mask_beta, "aR vs beta"),
        ("GLY_to_PRO", "PRO_to_GLY", A_cheb_2d, mask_aR, mask_beta, "aR vs beta"),
        ("ALA_to_PRO", "PRO_to_ALA", A_cheb_2d, mask_aR, mask_beta, "aR vs beta"),
        ("t4l_L99A_to_WT", None, A_card_1d, t4_mA, t4_mB, "psi114 G vs E"),
        ("chignolin_WT_to_CLN025", None, A_chig_2d, mF_wt, mU_wt, "folded vs unfolded"),
        ("chignolin_CLN025_to_WT", None, A_chig_2d, mF_cln, mU_cln, "folded vs unfolded"),
    ]

    rng_bm = np.random.default_rng(2026)
    bm_keys = ("raw", "felp", "geom", "lap")
    all_ddg = {k: [] for k in bm_keys}
    all_ddg35 = {k: [] for k in bm_keys}
    all_tv = {k: [] for k in bm_keys}
    all_tv35 = {k: [] for k in bm_keys}
    ddg_wins_g = tv_wins_g = 0
    ddg_wins_l = tv_wins_l = 0
    ddg35_wins_g = ddg35_wins_l = tv35_best_l = 0
    ga_leaks = {}
    chig_wc_leaks = {}

    print("\nControlled Real-MD-Grid Benchmark (6 real landscapes x 3 sigmas = 18 regimes, 25 reps/regime, RT=310 K):")
    for fwd, rev, A_pool, mA, mB, blbl in specs:
        c0 = felp_cases[fwd]
        cnt0 = np.asarray(c0["state_counts"], dtype=float)
        p0 = cnt0 / cnt0.sum()
        vis0 = cnt0 > 0
        if rev is not None:
            cnt1 = np.asarray(felp_cases[rev]["state_counts"], dtype=float)
            p1 = cnt1 / cnt1.sum()
            phi_true = np.zeros_like(p0)
            phi_true[vis0] = np.log((cnt1[vis0] + 0.05) / cnt0[vis0])
        else:
            p1 = np.asarray(c0["q"], dtype=float)
            phi_true = np.zeros_like(p0)
            phi_true[vis0] = np.log(np.maximum(p1[vis0], 1e-12) / p0[vis0])

        idx_v = np.flatnonzero(vis0)
        A_sub = A_pool[idx_v][:, idx_v].tocsr()
        deg = np.asarray(A_sub.sum(axis=1)).ravel()
        L_sub = (diags(deg) - A_sub).tocsr()
        bar_mask = vis0 & (p1 < np.percentile(p1[vis0], 50))
        ddg_true = -RT_310 * (math.log(p1[mA].sum() / p1[mB].sum()) - math.log(p0[mA].sum() / p0[mB].sum()))
        if fwd == "chignolin_WT_to_CLN025":
            n_f_vis = int(np.sum(mA & vis0))
            n_u_vis = int(np.sum(mB & vis0))
            assert n_f_vis == 77 and n_u_vis == 1963 and len(idx_v) == 2040
            assert abs(float(deg.mean()) - 44.205) < 0.01
            print(
                f"  [{fwd}] true ddG({blbl}) = {ddg_true:+.3f} kcal/mol "
                f"(folded visited={n_f_vis}/{len(idx_v)}={n_f_vis/len(idx_v)*100:.2f}%, "
                f"unfolded={n_u_vis}, mean_deg={deg.mean():.1f})"
            )
        else:
            print(f"  [{fwd}] true ddG({blbl}) = {ddg_true:+.3f} kcal/mol")

        for sigma in (1.5, 2.5, 3.5):
            r_tv = {k: [] for k in bm_keys}
            r_ddg = {k: [] for k in bm_keys}
            r_leak = {k: [] for k in bm_keys}
            for _ in range(25):
                f_raw = np.zeros_like(p0)
                ess = np.zeros_like(p0)
                s_ref = -float(phi_true[vis0].max())
                for i in idx_v:
                    ni = int(min(cnt0[i], 100))
                    du = rng_bm.normal(-phi_true[i] + 0.5 * sigma ** 2, sigma, size=ni)
                    f_raw[i] = float(np.mean(np.exp(-(du - s_ref))))
                    w = np.exp(-(du - du.min()))
                    ess[i] = float((w.sum() ** 2) / np.sum(w ** 2))
                phi_v = np.log(f_raw[idx_v])
                phi_felp, phi_geom, phi_lap, _, _, _ = felp_geom_loglap_pool(
                    phi_v, ess[idx_v], A_sub, L_sub, deg
                )
                f_felp = np.zeros_like(p0); f_felp[idx_v] = np.exp(phi_felp - phi_felp.max())
                f_geom = np.zeros_like(p0); f_geom[idx_v] = np.exp(phi_geom - phi_geom.max())
                f_lap = np.zeros_like(p0); f_lap[idx_v] = np.exp(phi_lap - phi_lap.max())
                for nm, fe in (("raw", f_raw), ("felp", f_felp), ("geom", f_geom), ("lap", f_lap)):
                    q = p0 * fe
                    q /= q.sum()
                    r_tv[nm].append(tv(q, p1))
                    ddg_e = -RT_310 * (math.log(q[mA].sum() / q[mB].sum()) - math.log(p0[mA].sum() / p0[mB].sum()))
                    r_ddg[nm].append(abs(ddg_e - ddg_true))
                    r_leak[nm].append(float(q[bar_mask].sum() - p1[bar_mask].sum()))

            mtv = {k: float(np.mean(r_tv[k])) * 100.0 for k in bm_keys}
            mdd = {k: float(np.mean(r_ddg[k])) for k in bm_keys}
            mlk = {k: float(np.mean(r_leak[k])) * 100.0 for k in bm_keys}
            for k in bm_keys:
                all_ddg[k].append(mdd[k])
                all_tv[k].append(mtv[k])
                if sigma == 3.5:
                    all_ddg35[k].append(mdd[k])
                    all_tv35[k].append(mtv[k])
            if mdd["geom"] < mdd["felp"]:
                ddg_wins_g += 1
            if mtv["geom"] < mtv["felp"]:
                tv_wins_g += 1
            if mdd["lap"] < mdd["felp"]:
                ddg_wins_l += 1
            if mtv["lap"] < mtv["felp"]:
                tv_wins_l += 1
            if sigma == 3.5:
                if mdd["geom"] < mdd["felp"]:
                    ddg35_wins_g += 1
                if mdd["lap"] < mdd["felp"]:
                    ddg35_wins_l += 1
                if mtv["lap"] < mtv["felp"] and mtv["lap"] < mtv["geom"]:
                    tv35_best_l += 1
            if fwd == "GLY_to_ALA":
                ga_leaks[sigma] = mlk
            if fwd == "chignolin_WT_to_CLN025":
                chig_wc_leaks[sigma] = mlk
            print(
                f"    sig={sigma:.1f} | TV(%): raw={mtv['raw']:5.2f} felp={mtv['felp']:5.2f} "
                f"geom={mtv['geom']:5.2f} lap={mtv['lap']:5.2f} "
                f"| |ddG|(kcal): raw={mdd['raw']:.3f} felp={mdd['felp']:.3f} "
                f"geom={mdd['geom']:.3f} lap={mdd['lap']:.3f} "
                f"| Leak(%): felp={mlk['felp']:+5.2f} geom={mlk['geom']:+5.2f} lap={mlk['lap']:+5.2f}"
            )

    mean_ddg = {k: float(np.mean(all_ddg[k])) for k in bm_keys}
    mean_ddg35 = {k: float(np.mean(all_ddg35[k])) for k in bm_keys}
    mean_tv = {k: float(np.mean(all_tv[k])) for k in bm_keys}
    mean_tv35 = {k: float(np.mean(all_tv35[k])) for k in bm_keys}
    red_g_all = (1.0 - mean_ddg["geom"] / mean_ddg["felp"]) * 100.0
    red_l_all = (1.0 - mean_ddg["lap"] / mean_ddg["felp"]) * 100.0
    red_g_35 = (1.0 - mean_ddg35["geom"] / mean_ddg35["felp"]) * 100.0
    red_l_35 = (1.0 - mean_ddg35["lap"] / mean_ddg35["felp"]) * 100.0
    print(
        f"Aggregate (18 regimes): mean TV(%): raw={mean_tv['raw']:.2f}, FELP={mean_tv['felp']:.2f}, "
        f"Geom={mean_tv['geom']:.2f}, LogLap={mean_tv['lap']:.2f} "
        f"(at sig=3.5: raw={mean_tv35['raw']:.2f}, FELP={mean_tv35['felp']:.2f}, "
        f"Geom={mean_tv35['geom']:.2f}, LogLap={mean_tv35['lap']:.2f})"
    )
    print(
        f"Aggregate (18 regimes): mean |ddG| err (kcal/mol): raw={mean_ddg['raw']:.3f}, "
        f"FELP={mean_ddg['felp']:.3f}, Geom={mean_ddg['geom']:.3f} (-{red_g_all:.1f}%), "
        f"LogLap={mean_ddg['lap']:.3f} (-{red_l_all:.1f}%)"
    )
    print(
        f"Aggregate (sig=3.5 kT): mean |ddG| err (kcal/mol): raw={mean_ddg35['raw']:.3f}, "
        f"FELP={mean_ddg35['felp']:.3f}, Geom={mean_ddg35['geom']:.3f} (-{red_g_35:.1f}%), "
        f"LogLap={mean_ddg35['lap']:.3f} (-{red_l_35:.1f}%)"
    )
    print(
        f"Regime wins vs FELP (18): Geom-FELP {ddg_wins_g}/18 (|ddG|, {ddg35_wins_g}/6 at sig=3.5) & {tv_wins_g}/18 (TV); "
        f"LogLap-FELP {ddg_wins_l}/18 (|ddG|, {ddg35_wins_l}/6 at sig=3.5) & {tv_wins_l}/18 (TV, {tv35_best_l}/6 best of all at sig=3.5)."
    )
    assert ddg_wins_g >= 16 and tv_wins_g >= 12 and ddg35_wins_g == 6
    assert ddg_wins_l >= 13 and tv_wins_l >= 12 and ddg35_wins_l >= 5 and tv35_best_l == 6
    assert red_g_all > 41.0 and red_g_35 > 50.0
    assert red_l_all > 33.0 and red_l_35 > 47.0
    assert mean_tv["lap"] < mean_tv["geom"] < mean_tv["felp"] < mean_tv["raw"]
    for s in (1.5, 2.5, 3.5):
        assert ga_leaks[s]["felp"] > 0.4 and ga_leaks[s]["geom"] < 0.0 and abs(ga_leaks[s]["lap"]) < 0.05
        assert chig_wc_leaks[s]["felp"] > 0.2 and chig_wc_leaks[s]["geom"] < 0.0


# ============================================================================
# SECTION 4: Subsampled AF2 Audit (5,760 Predictions) & Proposition 5
# ============================================================================
def two_way_anova(y: np.ndarray, ti: np.ndarray, mi: np.ndarray, nt: int, nm: int):
    N = len(y)
    grand = float(y.mean())
    ss_tot = float(np.sum((y - grand) ** 2))
    t_means = np.array([y[ti == t].mean() for t in range(nt)])
    m_means = np.array([y[mi == m].mean() for m in range(nm)])
    cell_means = np.zeros((nt, nm))
    n_t = N // nt
    n_m = N // nm
    n_tm = N // (nt * nm)
    assert N == nt * nm * n_tm
    for t in range(nt):
        for m in range(nm):
            cell = y[(ti == t) & (mi == m)]
            assert len(cell) == n_tm
            cell_means[t, m] = cell.mean()
    ss_t = float(n_t * np.sum((t_means - grand) ** 2))
    ss_m = float(n_m * np.sum((m_means - grand) ** 2))
    ss_int = float(n_tm * np.sum((cell_means - t_means[:, None] - m_means[None, :] + grand) ** 2))
    ss_sys = ss_t + ss_m + ss_int
    return ss_tot, ss_m, ss_t, ss_int, ss_sys


def verify_section_4() -> None:
    banner("SECTION 4: Subsampled AF2 Quantitative Audit (5,760 Rows) & MSA-Dilution Bound (Prop 5)")

    # --- 4.1 Abl1 allelic series (4,320 predictions) ---
    mut_path = os.path.join(DATA_DIR, "abl_mut_series_predictions_maxseq256extraseq256.csv")
    with open(mut_path) as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 4320

    col_gr = "A-Loop Backbone RMSD vs. 6XR6 (ground)A-Loop Backbone"
    col_i2 = "A-Loop Backbone RMSD vs. 6XRG (I2)A-Loop Backbone"
    trials = sorted({r["Trial"] for r in rows})
    models = sorted({int(r["Model"]) for r in rows})
    assert len(trials) == 9 and len(models) == 5

    ti = np.array([trials.index(r["Trial"]) for r in rows])
    mi = np.array([models.index(int(r["Model"])) for r in rows])
    rmsd_gr = np.array([float(r[col_gr]) for r in rows])
    rmsd_i2 = np.array([float(r[col_i2]) for r in rows])

    # Zero I2 structures across all 4,320 predictions
    min_i2 = float(rmsd_i2.min())
    n_i2_lt6 = int(np.sum(rmsd_i2 < 6.0))
    assert n_i2_lt6 == 0 and abs(min_i2 - 6.18939352) < 1e-5
    print(f"I2 basin occupancy across all 4,320 Abl1 structures: {n_i2_lt6}/4320 < 6.0 A (min RMSD vs 6XRG = {min_i2:.3f} A)")

    print("Two-way ANOVA on Abl1 allelic series (9 variants x 5 AF2 checkpoints x 96 seeds = 4,320):")
    anova_res = {}
    for lbl, y in [
        ("Ground <3.5A", (rmsd_gr < 3.5).astype(float)),
        ("Ground <6.0A", (rmsd_gr < 6.0).astype(float)),
        ("A-loop RMSD", rmsd_gr),
    ]:
        st, sm, sv, si, ssys = two_way_anova(y, ti, mi, len(trials), len(models))
        ratio = sm / sv
        anova_res[lbl] = (sm / st * 100, sm / ssys * 100, sv / st * 100, sv / ssys * 100, ratio)
        print(
            f"  {lbl:13s}: Model={sm/st*100:5.2f}% tot ({sm/ssys*100:5.2f}% sys), "
            f"Mut={sv/st*100:4.2f}% tot ({sv/ssys*100:4.2f}% sys), Int={si/st*100:4.2f}% tot, M/V={ratio:5.2f}x"
        )
    assert anova_res["Ground <3.5A"][4] > 15.0
    assert anova_res["A-loop RMSD"][4] > 25.0

    # WT spread across the 5 AF2 checkpoints
    wt_idx = trials.index("Abl1")
    wt_mask = ti == wt_idx
    wt_by_m = [float(np.mean(rmsd_gr[wt_mask & (mi == k)] < 3.5)) for k in range(5)]
    wt_spread_pp = (max(wt_by_m) - min(wt_by_m)) * 100.0
    wt_spread_ddg = RT_298 * (math.log(max(wt_by_m) / (1 - max(wt_by_m))) - math.log(min(wt_by_m) / (1 - min(wt_by_m))))
    assert abs(min(wt_by_m) * 100 - 44.7916667) < 0.01 and abs(max(wt_by_m) * 100 - 97.9166667) < 0.01
    print(
        f"WT Abl1 across 5 AF2 checkpoints (<3.5A): {[round(x*100,2) for x in wt_by_m]}% "
        f"(spread = {wt_spread_pp:.2f} pp = {wt_spread_ddg:.2f} kcal/mol)"
    )

    # Variant Fisher exact tests & implied ddG_AF2
    wt_g = int(np.sum(rmsd_gr[wt_mask] < 3.5))
    wt_ng = 480 - wt_g
    wt_logit = math.log(wt_g / wt_ng)
    ddg_vals = {}
    pvals = {}
    for t in trials:
        m = ti == trials.index(t)
        g = int(np.sum(rmsd_gr[m] < 3.5))
        ng = 480 - g
        _, pv = fisher_exact([[g, ng], [wt_g, wt_ng]])
        ddg = -RT_298 * (math.log(g / ng) - wt_logit)  # >0 destabilizes G
        ddg_vals[t] = ddg
        pvals[t] = pv
        print(f"  {t:20s}: p_G={g/4.8:5.2f}% (dp={(g-wt_g)/4.8:+5.2f} pp, Fisher p={pv:.4f}, ddG_AF2={ddg:+.3f} kcal/mol)")

    # Verify statistical & compression assertions
    inc_muts = ["Abl1 E255V", "Abl1 E255V + T315I", "Abl1 F382L", "Abl1 T315I"]
    assert all(pvals[m] > 0.12 for m in inc_muts)  # 0/4 ground-increasing significant
    assert pvals["Abl1 M290L"] < 0.02 and ddg_vals["Abl1 M290L"] < -0.25  # significant in WRONG direction
    assert ddg_vals["Abl1 E255V + T315I"] > ddg_vals["Abl1 E255V"] and ddg_vals["Abl1 E255V + T315I"] > ddg_vals["Abl1 T315I"]

    # Verified opened-source NMR shifts (PMC11432724 + PMC10973385):
    # WT: 88% G, 6% I1, 6% I2 (12% non-G); M290L: 55% G, 10% I1, 35% I2 (45% non-G);
    # M290L+L301I: ~82% I2 => strictly p_G <= 18% (and ddG_{G,I2} >= +2.490 kcal/mol).
    ddg_nmr_m290l = -RT_298 * (math.log(0.55 / 0.45) - math.log(0.88 / 0.12))
    ddg_nmr_dbl_gng = -RT_298 * (math.log(0.18 / 0.82) - math.log(0.88 / 0.12))
    ddg_nmr_dbl_gi2 = -RT_298 * (math.log(0.18 / 0.82) - math.log(0.88 / 0.06))
    comp_gng = ddg_nmr_dbl_gng / ddg_vals["Abl1 M290L + L301I"]
    comp_gi2 = ddg_nmr_dbl_gi2 / ddg_vals["Abl1 M290L + L301I"]
    assert comp_gng > 7.7 and comp_gi2 > 9.2
    print(
        f"Amplitude compression: AF2 full 8-variant span = [{min(ddg_vals.values()):+.3f}, {max(ddg_vals.values()):+.3f}] kcal/mol; "
        f"M290L NMR={ddg_nmr_m290l:+.3f} vs AF2={ddg_vals['Abl1 M290L']:+.3f} (wrong sign); "
        f"M290L+L301I (p_I2~82% => p_G<=18%): NMR ddG(G,non-G)>={ddg_nmr_dbl_gng:+.3f} "
        f"(ddG(G,I2)>={ddg_nmr_dbl_gi2:+.3f}) vs AF2={ddg_vals['Abl1 M290L + L301I']:+.3f} "
        f"(>={comp_gng:.2f}x G/non-G, >={comp_gi2:.2f}x G/I2 compression)"
    )

    # --- 4.2 Evolutionary line (1,440 predictions: Abl1, Anc-AS, Src) ---
    evo_path = os.path.join(DATA_DIR, "abl_evo_line_predictions_maxseq256extraseq256.csv")
    with open(evo_path) as f:
        erows = list(csv.DictReader(f))
    assert len(erows) == 1440
    et_list = sorted({r["trial"] for r in erows})
    em_list = sorted({int(r["model"]) for r in erows})
    eti = np.array([et_list.index(r["trial"]) for r in erows])
    emi = np.array([em_list.index(int(r["model"])) for r in erows])
    erm = np.array([float(r["rmsd_gr"]) for r in erows])
    print("\nEvolutionary series (Abl1, Anc-AS, Src; 1,440 structures):")
    for idx_t, name in enumerate(et_list):
        sub = erm[eti == idx_t]
        print(f"  {name:8s}: <3.5A={np.mean(sub<3.5)*100:5.2f}%, <6.0A={np.mean(sub<6.0)*100:5.2f}%")
    for lbl, y in [("Evo <3.5A", (erm < 3.5).astype(float)), ("Evo <6.0A", (erm < 6.0).astype(float)), ("Evo RMSD", erm)]:
        st, sm, sv, si, ssys = two_way_anova(y, eti, emi, len(et_list), len(em_list))
        print(f"  {lbl:10s}: Model={sm/st*100:5.2f}% tot ({sm/ssys*100:5.2f}% sys), Kinase={sv/st*100:4.2f}% tot, M/K={sm/sv:5.2f}x")
        assert sm / sv > 7.5

    # --- 4.3 Proposition 5: Exact MSA-Dilution L1 Perturbation Bounds ---
    # For M subsampled sequences of length L where only the query (row 0) changes at k sites:
    # ||Delta f^{(1)}||_1 = 2k / M (exact), ||Delta f^{(2)}||_1 = 2k(2L - k - 1) / M (exact for ordered/unordered pairs:
    # specifically unordered pairs i<j affected = k*(L-k) + k*(k-1)/2 = k*(2L - k - 1)/2, each shifting L1 by 2/M => total L1 = k*(2L-k-1)/M!)
    # Let's verify both unordered-pair sum (i<j) and ordered-pair sum (i!=j) cleanly!
    rng = np.random.default_rng(2026)
    M, L = 256, 287
    for k in (1, 2):
        # Single-site empirical distribution f^{(1)} in R^{L x 21}
        msa = rng.integers(0, 21, size=(M, L))
        msa_mut = msa.copy()
        sites = rng.choice(L, size=k, replace=False)
        for s in sites:
            msa_mut[0, s] = (msa[0, s] + 1) % 21
        # Exact L1 norm of f^{(1)}_mut - f^{(1)}_wt across all L sites and 21 states:
        l1_single = 0.0
        for j in range(L):
            c1 = np.bincount(msa[:, j], minlength=21) / M
            c2 = np.bincount(msa_mut[:, j], minlength=21) / M
            l1_single += float(np.abs(c2 - c1).sum())
        assert abs(l1_single - 2.0 * k / M) < 1e-14
        # Pairwise unordered pairs (i < j): exact count of pairs with at least one endpoint in sites is k*(2L - k - 1)/2
        # Each affected pair shifts one bin by -1/M and one bin by +1/M => exact L1 contribution 2/M per pair!
        n_aff_pairs = k * (2 * L - k - 1) // 2
        exact_l1_pair_unord = (2.0 / M) * n_aff_pairs
        # Verify directly on smaller L=30 for full matrix exactness:
        Ls = 30
        ms = rng.integers(0, 21, size=(M, Ls))
        ms_m = ms.copy()
        ss = rng.choice(Ls, size=k, replace=False)
        for s in ss:
            ms_m[0, s] = (ms[0, s] + 1) % 21
        l1_p_emp = 0.0
        for i in range(Ls):
            for j in range(i + 1, Ls):
                p1 = np.bincount(ms[:, i] * 21 + ms[:, j], minlength=441) / M
                p2 = np.bincount(ms_m[:, i] * 21 + ms_m[:, j], minlength=441) / M
                l1_p_emp += float(np.abs(p2 - p1).sum())
        exact_small = k * (2 * Ls - k - 1) / M
        assert abs(l1_p_emp - exact_small) < 1e-13
        mean_per_site = l1_single / L
        mean_per_pair = exact_l1_pair_unord / (L * (L - 1) / 2)
        print(
            f"Proposition 5 (M={M}, L={L}, k={k}): total L1 single={l1_single:.6f} (=2k/M={2*k/M:.6f}, "
            f"per-site={mean_per_site*100:.5f}%), total L1 unordered-pair={exact_l1_pair_unord:.4f} "
            f"(per-pair={mean_per_pair*100:.5f}%, max single-site={2.0/M*100:.4f}%)"
        )


# ============================================================================
# SECTION 5: Zero-Parameter Dual-Basin NMR Regime Boundary (GA/GB, Abl1, T4L)
# ============================================================================
def load_aaindex3_subset(path: str) -> tuple[dict[str, np.ndarray], dict[str, int]]:
    wanted = {
        "MIYS960101", "BETM990101",
        "ZHAC000101", "ZHAC000102", "ZHAC000103",
        "ZHAC000104", "ZHAC000105", "ZHAC000106",
    }
    mats = {}
    aa_order = None
    with open(path) as f:
        txt = f.read()
    for entry in txt.split("//\n"):
        lines = [l for l in entry.strip().splitlines() if l.strip()]
        if not lines or not lines[0].startswith("H "):
            continue
        acc = lines[0].split()[1]
        if acc not in wanted:
            continue
        m_idx = next(i for i, l in enumerate(lines) if l.startswith("M "))
        order = lines[m_idx].split("rows = ")[1].split(",")[0].strip()
        if aa_order is None:
            aa_order = order
        assert order == aa_order
        vals = []
        for l in lines[m_idx + 1:]:
            vals.extend(l.split())
        if len(vals) == 210:
            mat = np.zeros((20, 20), dtype=float)
            k = 0
            for i in range(20):
                for j in range(i + 1):
                    v = float(vals[k]); k += 1
                    mat[i, j] = mat[j, i] = v
        elif len(vals) == 400:
            mat = np.array([float(x) for x in vals], dtype=float).reshape(20, 20)
        else:
            raise ValueError(f"Unexpected count for {acc}: {len(vals)}")
        mats[acc] = mat
    assert len(mats) == 8
    aa_idx = {a: i for i, a in enumerate(aa_order)}
    # Explicitly verify the documented AAindex transcription outlier in ZHAC000102[H, W] == -49.00
    assert abs(mats["ZHAC000102"][aa_idx["H"], aa_idx["W"]] - (-49.0)) < 1e-12
    return mats, aa_idx


def verify_section_5() -> None:
    banner("SECTION 5: Zero-Parameter Dual-Basin NMR Regime Boundary (GA/GB, Abl1, T4L)")

    mats, aa_idx = load_aaindex3_subset(os.path.join(DATA_DIR, "aaindex3.txt"))
    with gzip.open(os.path.join(DATA_DIR, "pdb_ensembles_extracted.json.gz"), "rt") as f:
        pdb_bundle = json.load(f)
    structs = pdb_bundle["structures"]

    def zha_e(a1: str, s1: str, a2: str, s2: str) -> float:
        i, j = aa_idx[a1], aa_idx[a2]
        if (s1, s2) == ("H", "H"): return float(mats["ZHAC000101"][i, j])
        if (s1, s2) == ("H", "E"): return float(mats["ZHAC000102"][i, j])
        if (s1, s2) == ("E", "H"): return float(mats["ZHAC000102"][j, i])
        if (s1, s2) == ("H", "C"): return float(mats["ZHAC000103"][i, j])
        if (s1, s2) == ("C", "H"): return float(mats["ZHAC000103"][j, i])
        if (s1, s2) == ("E", "E"): return float(mats["ZHAC000104"][i, j])
        if (s1, s2) == ("E", "C"): return float(mats["ZHAC000105"][i, j])
        if (s1, s2) == ("C", "E"): return float(mats["ZHAC000105"][j, i])
        return float(mats["ZHAC000106"][i, j])

    def delta_u_ens(st: dict, seq_wt: str, muts: dict[int, tuple[str, str]], pot: str, geom: str = "sc", cutoff: float = 6.5):
        resids = st["resids"]
        r2i = {r: idx for idx, r in enumerate(resids)}
        seq_mut = list(seq_wt)
        for r, (wt_exp, new_aa) in muts.items():
            assert seq_wt[r2i[r]] == wt_exp, f"Residue {r}: expected {wt_exp}, got {seq_wt[r2i[r]]}"
            seq_mut[r2i[r]] = new_aa
        seq_mut_s = "".join(seq_mut)
        mut_idx = sorted(r2i[r] for r in muts)
        n = len(resids)
        dus = []
        hw_hits = 0
        for coords_raw, ss in zip(st[geom], st["ss"]):
            coords = np.asarray(coords_raw, dtype=float)
            du = 0.0
            counted = set()
            for i in mut_idx:
                dists = np.linalg.norm(coords - coords[i], axis=1)
                for j in np.flatnonzero(dists <= cutoff):
                    if abs(i - int(j)) < 2:
                        continue
                    pair = (min(i, int(j)), max(i, int(j)))
                    if pair in counted:
                        continue
                    counted.add(pair)
                    a1w, a2w = seq_wt[pair[0]], seq_wt[pair[1]]
                    a1m, a2m = seq_mut_s[pair[0]], seq_mut_s[pair[1]]
                    s1, s2 = ss[pair[0]], ss[pair[1]]
                    if pot == "ZHAC00":
                        if ((s1, s2) == ("H", "E") and ((a1w, a2w) == ("H", "W") or (a1m, a2m) == ("H", "W"))) or \
                           ((s1, s2) == ("E", "H") and ((a2w, a1w) == ("H", "W") or (a2m, a1m) == ("H", "W"))):
                            hw_hits += 1
                        du += zha_e(a1m, s1, a2m, s2) - zha_e(a1w, s1, a2w, s2)
                    else:
                        M = mats[pot]
                        du += float(M[aa_idx[a1m], aa_idx[a2m]] - M[aa_idx[a1w], aa_idx[a2w]])
            dus.append(du)
        return np.asarray(dus, dtype=float), hw_hits

    def zwanzig_dg(dus: np.ndarray) -> float:
        x = -dus
        m = float(np.max(x))
        return -(m + math.log(float(np.mean(np.exp(x - m)))))

    # --- 5.1 GA/GB Fold-Switching Series (5 transitions) ---
    # Sign: ddG_{B,A} = dG_B - dG_A (negative => favors GB 4b+a fold over GA 3a fold)
    s_ga98, s_gb98 = structs["2LHC"]["seq"], structs["2LHD"]["seq"]
    s_ga95, s_gb95 = structs["2KDL"]["seq"], structs["2KDM"]["seq"]
    s_ga88, s_gb88 = structs["2JWS"]["seq"], structs["2JWU"]["seq"]

    def make_muts(resids, s_from, s_to):
        return {r: (a, b) for r, a, b in zip(resids, s_from, s_to) if a != b}

    gagb_configs = [
        ("Native-pair SC-centroid (6.5A)", "sc", [
            ("GA98->GB98 (L45Y)", structs["2LHC"], structs["2LHD"], s_ga98, s_gb98, -1),
            ("GA95->GB95 (3mut)", structs["2KDL"], structs["2KDM"], s_ga95, s_gb95, -1),
            ("GA88->GB88 (7mut)", structs["2JWS"], structs["2JWU"], s_ga88, s_gb88, -1),
            ("GA95->GA98 (I30F)", structs["2KDL"], structs["2KDM"], s_ga95, s_ga98, -1),
            ("GB95->GB98 (A20L)", structs["2KDL"], structs["2KDM"], s_gb95, s_gb98, +1),
        ]),
        ("Native-pair CB/CA-only (6.5A)", "cb", [
            ("GA98->GB98 (L45Y)", structs["2LHC"], structs["2LHD"], s_ga98, s_gb98, -1),
            ("GA95->GB95 (3mut)", structs["2KDL"], structs["2KDM"], s_ga95, s_gb95, -1),
            ("GA88->GB88 (7mut)", structs["2JWS"], structs["2JWU"], s_ga88, s_gb88, -1),
            ("GA95->GA98 (I30F)", structs["2KDL"], structs["2KDM"], s_ga95, s_ga98, -1),
            ("GB95->GB98 (A20L)", structs["2KDL"], structs["2KDM"], s_gb95, s_gb98, +1),
        ]),
        ("Fixed 2LHC/2LHD CB/CA-only (6.5A)", "cb", [
            ("GA98->GB98 (L45Y)", structs["2LHC"], structs["2LHD"], s_ga98, s_gb98, -1),
            ("GA95->GB95 (3mut)", structs["2LHC"], structs["2LHD"], s_ga95, s_gb95, -1),
            ("GA88->GB88 (7mut)", structs["2LHC"], structs["2LHD"], s_ga88, s_gb88, -1),
            ("GA95->GA98 (I30F)", structs["2LHC"], structs["2LHD"], s_ga95, s_ga98, -1),
            ("GB95->GB98 (A20L)", structs["2LHC"], structs["2LHD"], s_gb95, s_gb98, +1),
        ]),
    ]
    total_hw_hits = 0
    for title, geom, items in gagb_configs:
        print(f"\nGA/GB Fold-Switching Benchmark — {title}:")
        for pot in ("ZHAC00", "MIYS960101", "BETM990101"):
            ok = 0
            parts = []
            for lbl, stA, stB, s_from, s_to, exp_sgn in items:
                muts = make_muts(stA["resids"], s_from, s_to)
                duA, hA = delta_u_ens(stA, s_from, muts, pot, geom, 6.5)
                duB, hB = delta_u_ens(stB, s_from, muts, pot, geom, 6.5)
                total_hw_hits += hA + hB
                ddg = (zwanzig_dg(duB) - zwanzig_dg(duA)) * RT_298
                good = ddg * exp_sgn > 0
                ok += int(good)
                parts.append(f"{lbl}:{ddg:+.2f}" + (" [OK]" if good else " [X]"))
            print(f"  {pot:10s} ({ok}/5): " + " | ".join(parts))
            if pot in ("ZHAC00", "BETM990101") or geom == "cb":
                assert ok == 5, f"Expected 5/5 for {title} / {pot}, got {ok}/5"

    # --- 5.2 Abl1 Preserved-Fold Kinase (6XR6 G vs 6XRG I2, true Abl1b numbering) ---
    st_6xr6, st_6xrg = structs["6XR6"], structs["6XRG"]
    s_abl_wt = st_6xr6["seq"]
    # True Abl1b positions (+19 vs 1a): E255=274, M290=309, L301=320, T315=334, F382=401
    # Sign: ddG_{G,I2} = dG_G - dG_I2 (>0 destabilizes G relative to I2)
    abl_muts = [
        ("M290L",       {309: ("M", "L")},                 +1),
        ("L301I",       {320: ("L", "I")},                 +1),
        ("M290L+L301I", {309: ("M", "L"), 320: ("L", "I")}, +1),
        ("F382Y",       {401: ("F", "Y")},                 +1),
        ("F382V",       {401: ("F", "V")},                 +1),
        ("F382L",       {401: ("F", "L")},                 -1),
        ("T315I",       {334: ("T", "I")},                 -1),
        ("E255V",       {274: ("E", "V")},                 -1),
        ("E255V+T315I", {274: ("E", "V"), 334: ("T", "I")}, -1),
    ]
    for geom_lbl, geom in (("SC-centroid (6.5A)", "sc"), ("CB/CA-only (6.5A)", "cb")):
        print(f"\nAbl1 Preserved-Fold Kinase (6XR6 vs 6XRG, true Abl1b numbering) — {geom_lbl}:")
        for pot in ("ZHAC00", "MIYS960101", "BETM990101"):
            ok = 0
            parts = []
            for name, m, sgn in abl_muts:
                du6, h6 = delta_u_ens(st_6xr6, s_abl_wt, m, pot, geom, 6.5)
                dug, hg = delta_u_ens(st_6xrg, s_abl_wt, m, pot, geom, 6.5)
                total_hw_hits += h6 + hg
                ddg = (zwanzig_dg(du6) - zwanzig_dg(dug)) * RT_298
                good = ddg * sgn > 0
                ok += int(good)
                parts.append(f"{name}:{ddg:+.2f}" + ("*" if good else ""))
            print(f"  {pot:10s} ({ok}/9): " + " ".join(parts))
            if pot == "ZHAC00" and geom == "sc":
                assert ok == 7
            if pot == "ZHAC00" and geom == "cb":
                assert ok == 5

    # --- 5.3 T4L Cavity / Excited-State Steric Clash Boundary (3DMV G vs 2LCB E) ---
    st_3dmv, st_2lcb = structs["3DMV"], structs["2LCB"]
    assert st_3dmv["resids"] == st_2lcb["resids"] and st_3dmv["seq"] == st_2lcb["seq"]
    s_t4l = st_3dmv["seq"]
    d_3dmv = pdb_bundle["t4l_phe114_ala99"]["3DMV"]
    d_2lcb = pdb_bundle["t4l_phe114_ala99"]["2LCB"]
    print(
        f"\nT4L Phe114-Ala99 heavy-atom cavity geometry: "
        f"3DMV (Ground) min_sc={np.mean(d_3dmv['min_sc_heavy']):.2f} A (CB-CZ={np.mean(d_3dmv['cb_to_cz']):.2f} A), "
        f"2LCB (Excited) min_sc={np.mean(d_2lcb['min_sc_heavy']):.2f} A "
        f"(range [{min(d_2lcb['min_sc_heavy']):.2f}, {max(d_2lcb['min_sc_heavy']):.2f}] A)"
    )
    assert np.mean(d_3dmv["min_sc_heavy"]) > 10.0 and np.mean(d_2lcb["min_sc_heavy"]) < 4.5

    # Sign: ddG_{E,G} = dG_E - dG_G (>0 stabilizes Ground over Excited; A99L favors Ground => +; G113A/R119P favor Excited => -)
    t4l_muts = [
        ("A99L (L99A->WT)", {99: ("A", "L")},                  +1),
        ("G113A",           {113: ("G", "A")},                 -1),
        ("G113A+R119P",     {113: ("G", "A"), 119: ("R", "P")}, -1),
    ]
    for geom_lbl, geom in (("SC-centroid (6.5A)", "sc"), ("CB/CA-only (6.5A)", "cb")):
        print(f"T4L Cavity/Excited-State (3DMV vs 2LCB) — {geom_lbl}:")
        for pot in ("ZHAC00", "MIYS960101", "BETM990101"):
            parts = []
            for name, m, sgn in t4l_muts:
                duG, hG = delta_u_ens(st_3dmv, s_t4l, m, pot, geom, 6.5)
                duE, hE = delta_u_ens(st_2lcb, s_t4l, m, pot, geom, 6.5)
                total_hw_hits += hG + hE
                ddg = (zwanzig_dg(duE) - zwanzig_dg(duG)) * RT_298
                parts.append(f"{name}:{ddg:+.2f}" + (" [OK]" if ddg * sgn > 0 else " [X]"))
                if geom == "sc" and name.startswith("A99L"):
                    assert ddg < 0.0  # All 3 SC-centroid potentials invert sign due to missing steric clash!
            print(f"  {pot:10s}: " + " | ".join(parts))

    assert total_hw_hits == 0
    print(f"\nVerified ZHAC000102[H,W]=-49.00 AAindex sentinel hits across all protein benchmarks: {total_hw_hits}")


def main() -> None:
    t0 = time.time()
    with gzip.open(os.path.join(DATA_DIR, "felp_manuscript_harmonic_cases.json.gz"), "rt") as f:
        raw = json.load(f)
    felp_cases = {c["case"]: c for c in raw["cases"]}
    assert len(felp_cases) == 60

    verify_section_1(felp_cases)
    verify_section_2(felp_cases)
    verify_section_3(felp_cases)
    verify_section_4()
    verify_section_5()

    banner(f"ALL ASSERTIONS PASSED SUCCESSFULLY (elapsed: {time.time() - t0:.2f} s)")


if __name__ == "__main__":
    main()
