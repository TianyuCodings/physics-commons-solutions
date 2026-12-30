#!/usr/bin/env python3
"""
Production Monte Carlo & Coupled-Cavity Bethe 1RSB simulation suite for
Physics Commons problem PC-001849 (PC-1849):
  Takahashi & Hukushima (2015, arXiv:1408.1495) 3D p=7, c=26 bimodal Potts glass.

Generates all compact JSON datasets archived in ./data/:
  --stage bethe    -> data/bethe_50k.json      (N_pop=50000 coupled-cavity Bethe 1RSB + Gardner)
  --stage statics  -> data/statics_3d.json     (L=4,6,8 PT statics, L=4,6 entropy, L=4,6 equilibrated loop-PT FP, annealed e_GS UB)
  --stage fp_eq    -> updates the equilibrated L=4,6 loop-PT Franz-Parisi block inside data/statics_3d.json
  --stage rattler  -> data/rattler_pinning.json (L=10 static-vs-dynamic rattler pinning decomposition)
  --stage pts_dyn  -> data/pts_dyn_L14.json    (L=14 bulk PT + dynamics + chi4/xi4 + k=0..5 dual-start PTS
                                                + L=10,12 finite-size checks)
  --stage all      -> runs all four stages sequentially.

Requires: numpy, scipy, numba. All final summaries are independently verified by
verify.py (pure stdlib + numpy + scipy, no numba).
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import json
import math
import time
from itertools import permutations
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from numba import njit

X_TH = (1.0 - 1.0 / math.sqrt(2.0)) / 2.0
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
N_WORKERS = min(8, os.cpu_count() or 4)


# =============================================================================
# SHARED GEOMETRY & NUMBA KERNELS
# =============================================================================

def build_neighbors(L):
    N = L ** 3
    nbr = np.empty((N, 26), dtype=np.int32)
    edge_id = np.empty((N, 26), dtype=np.int32)
    linf_from_0 = np.empty(N, dtype=np.int32)
    coords = np.empty((N, 3), dtype=np.int32)
    offsets = [(dx, dy, dz) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
               if not (dx == 0 and dy == 0 and dz == 0)]
    edge_map = {}
    n_edges = 0
    for x in range(L):
        for y in range(L):
            for z in range(L):
                i = (x * L + y) * L + z
                coords[i] = (x, y, z)
                linf_from_0[i] = max(min(x, L - x), min(y, L - y), min(z, L - z))
                for m, (dx, dy, dz) in enumerate(offsets):
                    j = (((x + dx) % L) * L + ((y + dy) % L)) * L + ((z + dz) % L)
                    nbr[i, m] = j
                    key = (i, j) if i < j else (j, i)
                    eid = edge_map.get(key)
                    if eid is None:
                        eid = n_edges
                        edge_map[key] = eid
                        n_edges += 1
                    edge_id[i, m] = eid
    return nbr, edge_id, n_edges, linf_from_0, coords


def sample_J(edge_id, n_edges, seed):
    rng = np.random.default_rng(seed)
    J_edge = np.where(rng.random(n_edges) < X_TH, 1, -1).astype(np.int8)
    return J_edge[edge_id]


def build_optimal_ladder(T_min, T_max, N, target_dS=0.88):
    def cv_approx(T):
        if T < 0.25: return 0.20
        if T < 0.60: return 0.25 + 1.20 * ((T - 0.25) / 0.35) ** 0.85
        if T < 0.70: return 1.45
        return 1.45 * (0.70 / T) ** 1.6
    Ts = [float(T_min)]
    while Ts[-1] < T_max:
        T = Ts[-1]
        dT = T * target_dS / math.sqrt(N * max(0.25, cv_approx(T)))
        Tn = min(float(T_max), T + dT)
        if T_max - Tn < 0.4 * dT:
            Tn = float(T_max)
        Ts.append(Tn)
    return np.array(Ts, dtype=np.float64)


def get_moore_cavity(L, cx, cy, cz, k_rad):
    sites = []
    for x in range(L):
        dx = min((x - cx) % L, (cx - x) % L)
        if dx > k_rad:
            continue
        for y in range(L):
            dy = min((y - cy) % L, (cy - y) % L)
            if dy > k_rad:
                continue
            for z in range(L):
                dz = min((z - cz) % L, (cz - z) % L)
                if dz <= k_rad:
                    sites.append((x * L + y) * L + z)
    return np.array(sites, dtype=np.int32)


@njit(cache=True)
def compute_energy_all(sp, nbr, J_nbr):
    N = sp.shape[0]
    E = 0
    for i in range(N):
        si = sp[i]
        for m in range(26):
            if sp[nbr[i, m]] == si:
                E -= int(J_nbr[i, m])
    return E // 2


@njit(cache=True)
def make_exp_tabs(betas):
    nT = len(betas)
    tabs = np.empty((nT, 53), dtype=np.float64)
    for t in range(nT):
        b = betas[t]
        for d in range(53):
            tabs[t, d] = math.exp(-b * d)
    return tabs


@njit(cache=True)
def hb_sweep_subset(sp, sites, nbr, J_nbr, exp_tab, E):
    h = np.empty(7, dtype=np.int32)
    w = np.empty(7, dtype=np.float64)
    for idx in range(len(sites)):
        i = sites[idx]
        old_s = sp[i]
        for c in range(7):
            h[c] = 0
        for m in range(26):
            h[sp[nbr[i, m]]] += J_nbr[i, m]
        hmax = h[0]
        for c in range(1, 7):
            if h[c] > hmax:
                hmax = h[c]
        tot = 0.0
        for c in range(7):
            tot += exp_tab[hmax - h[c]]
            w[c] = tot
        u = np.random.random() * tot
        new_s = 6
        for c in range(6):
            if u < w[c]:
                new_s = c
                break
        if new_s != old_s:
            sp[i] = new_s
            E -= (h[new_s] - h[old_s])
    return E


@njit(cache=True)
def classify_rattlers(sp, nbr, J_nbr):
    N = len(sp)
    is_ratt = np.zeros(N, dtype=np.int8)
    n_ratt_nbr = np.zeros(N, dtype=np.int8)
    h = np.empty(7, dtype=np.int32)
    for i in range(N):
        si = sp[i]
        for c in range(7):
            h[c] = 0
        for m in range(26):
            h[sp[nbr[i, m]]] += J_nbr[i, m]
        hc = h[si]
        h_other = -1000
        for c in range(7):
            if c != si and h[c] > h_other:
                h_other = h[c]
        if h_other >= hc:
            is_ratt[i] = 1
    for i in range(N):
        cnt = 0
        for m in range(26):
            cnt += is_ratt[nbr[i, m]]
        n_ratt_nbr[i] = cnt
    return is_ratt, n_ratt_nbr


# =============================================================================
# STAGE A: HIGH-PRECISION N_pop=50000 BETHE 1RSB + TYPE-II (GARDNER) STABILITY
# =============================================================================

def build_perms_by_s():
    perms_rest = np.array([[0] + list(p) for p in permutations(range(1, 7))], dtype=np.int32)
    perms_by_s = np.empty((7, 720, 7), dtype=np.int32)
    for s in range(7):
        p_arr = perms_rest.copy()
        if s != 0:
            mask = (p_arr == s)
            p_arr[:, 0] = s
            p_arr[mask] = 0
            inv = np.empty_like(p_arr)
            inv[np.arange(720)[:, None], p_arr] = np.arange(7)[None, :]
            perms_by_s[s] = inv
        else:
            perms_by_s[0] = p_arr
    return perms_by_s


@njit(cache=True)
def bethe_pop_dynamics(T, Npop, niter, Nmeas, perms_by_s, seed):
    np.random.seed(seed)
    beta = 1.0 / T
    ep = math.exp(beta)
    em = math.exp(-beta)
    p0p = ep / (ep + 6.0)
    p0m = em / (em + 6.0)
    zp = (ep + 6.0) / 7.0
    zm = (em + 6.0) / 7.0

    pop = np.zeros((Npop, 7), dtype=np.float64)
    pop[:, 0] = 1.0
    pop_new = np.empty((Npop, 7), dtype=np.float64)

    tang = np.empty((Npop, 7), dtype=np.float64)
    tang_new = np.empty((Npop, 7), dtype=np.float64)
    n2_sum = 0.0
    for i in range(Npop):
        m = 0.0
        for c in range(7):
            v = np.random.standard_normal()
            tang[i, c] = v
            m += v
        m /= 7.0
        for c in range(7):
            tang[i, c] -= m
            n2_sum += tang[i, c] * tang[i, c]
    scale = math.sqrt(n2_sum / Npop)
    for i in range(Npop):
        for c in range(7):
            tang[i, c] /= scale

    lam_sum = 0.0
    lam_sq = 0.0
    lam_cnt = 0
    n_avg_lam = 50
    lp = np.empty(7, dtype=np.float64)
    G = np.empty(7, dtype=np.float64)

    for it in range(niter):
        mn2 = 0.0
        for i in range(Npop):
            for c in range(7):
                lp[c] = 0.0
                G[c] = 0.0
            for r in range(25):
                idx = np.random.randint(0, Npop)
                if np.random.random() < X_TH:
                    p0 = p0p
                    ebm1 = ep - 1.0
                else:
                    p0 = p0m
                    ebm1 = em - 1.0
                sc = 0 if (np.random.random() < p0) else np.random.randint(1, 7)
                rp = np.random.randint(0, 720)
                sgn = 1.0 if np.random.random() < 0.5 else -1.0
                for c in range(7):
                    src = perms_by_s[sc, rp, c]
                    cp = pop[idx, src]
                    ct = tang[idx, src]
                    msg = 1.0 + ebm1 * cp
                    if msg < 1e-300:
                        msg = 1e-300
                    lp[c] += math.log(msg)
                    G[c] += sgn * (ebm1 / msg) * ct
            lmax = lp[0]
            for c in range(1, 7):
                if lp[c] > lmax:
                    lmax = lp[c]
            wsum = 0.0
            for c in range(7):
                v = math.exp(lp[c] - lmax)
                pop_new[i, c] = v
                wsum += v
            pG = 0.0
            for c in range(7):
                pop_new[i, c] /= wsum
                pG += pop_new[i, c] * G[c]
            for c in range(7):
                tv = pop_new[i, c] * (G[c] - pG)
                tang_new[i, c] = tv
                mn2 += tv * tv
        mn2 /= Npop
        inv_s = 1.0 / math.sqrt(mn2 + 1e-300)
        for i in range(Npop):
            for c in range(7):
                pop[i, c] = pop_new[i, c]
                tang[i, c] = tang_new[i, c] * inv_s
        if it >= niter - n_avg_lam:
            lv = math.log(mn2 + 1e-300)
            lam_sum += lv
            lam_sq += lv * lv
            lam_cnt += 1

    q_sum = 0.0
    for i in range(Npop):
        q_sum += pop[i, 0]
    q_cav = (7.0 * (q_sum / Npop) - 1.0) / 6.0

    # Coupled-cavity complexity estimator (independent complementary 25 children per edge)
    sig_sum = 0.0
    sig_sq = 0.0
    lmsg = np.empty((26, 7), dtype=np.float64)
    cp_arr = np.empty((26, 7), dtype=np.float64)
    ebm1_arr = np.empty(26, dtype=np.float64)
    zj_arr = np.empty(26, dtype=np.float64)
    lp_tot = np.empty(7, dtype=np.float64)

    for _ in range(Nmeas):
        for c in range(7):
            lp_tot[c] = 0.0
        for r in range(26):
            idx = np.random.randint(0, Npop)
            if np.random.random() < X_TH:
                p0 = p0p; ebm1 = ep - 1.0; zj = zp
            else:
                p0 = p0m; ebm1 = em - 1.0; zj = zm
            ebm1_arr[r] = ebm1
            zj_arr[r] = zj
            sc = 0 if (np.random.random() < p0) else np.random.randint(1, 7)
            rp = np.random.randint(0, 720)
            for c in range(7):
                src = perms_by_s[sc, rp, c]
                cp = pop[idx, src]
                cp_arr[r, c] = cp
                val = (1.0 + ebm1 * cp) / zj
                if val < 1e-300:
                    val = 1e-300
                lm = math.log(val)
                lmsg[r, c] = lm
                lp_tot[c] += lm
        lmax = lp_tot[0]
        for c in range(1, 7):
            if lp_tot[c] > lmax:
                lmax = lp_tot[c]
        s_exp = 0.0
        for c in range(7):
            s_exp += math.exp(lp_tot[c] - lmax)
        dsite = lmax + math.log(s_exp / 7.0)

        dedge_sum = 0.0
        for r in range(26):
            lc_max = lp_tot[0] - lmsg[r, 0]
            for c in range(1, 7):
                v = lp_tot[c] - lmsg[r, c]
                if v > lc_max:
                    lc_max = v
            ws = 0.0
            dot = 0.0
            for c in range(7):
                w = math.exp((lp_tot[c] - lmsg[r, c]) - lc_max)
                ws += w
                dot += w * cp_arr[r, c]
            dot /= ws
            val = (1.0 + ebm1_arr[r] * dot) / zj_arr[r]
            if val < 1e-300:
                val = 1e-300
            dedge_sum += math.log(val)
        sv = 0.5 * dedge_sum - dsite
        sig_sum += sv
        sig_sq += sv * sv

    sig_mean = sig_sum / Nmeas
    sig_err = math.sqrt(max(0.0, sig_sq / Nmeas - sig_mean * sig_mean) / Nmeas)
    lam_mean = lam_sum / lam_cnt
    lam_err = math.sqrt(max(0.0, lam_sq / lam_cnt - lam_mean * lam_mean) / lam_cnt)
    return q_cav, sig_mean, sig_err, lam_mean, lam_err


def _bethe_worker(args):
    T, Npop, niter, Nmeas, seed = args
    p_s = build_perms_by_s()
    qc, sm, se, lm, le = bethe_pop_dynamics(T, Npop, niter, Nmeas, p_s, seed)
    return {"T": T, "Npop": Npop, "niter": niter, "Nmeas": Nmeas, "seed": seed,
            "q_cav": qc, "Sigma": sm, "Sigma_err": se, "Lambda_II": lm, "Lambda_II_err": le}


def run_stage_bethe():
    t0 = time.time()
    print("=== STAGE A: High-precision Bethe 1RSB + Gardner (N_pop=50000) ===")
    p_s = build_perms_by_s()
    bethe_pop_dynamics(0.58, 100, 10, 100, p_s, 1)  # JIT warmup

    grid = [
        (0.5960, 50000, 200, 400000, 202601),
        (0.5900, 50000, 350, 400000, 202602),
        (0.5892, 50000, 500, 400000, 202603),
        (0.5890, 50000, 550, 400000, 202604),
        (0.5888, 50000, 550, 400000, 202605),
        (0.5886, 50000, 550, 800000, 202606),
        (0.5885, 50000, 550, 800000, 202607),
        (0.5882, 50000, 450, 800000, 202608),
        (0.5880, 50000, 400, 800000, 202609),
        (0.5875, 50000, 350, 800000, 202610),
        (0.5870, 50000, 300, 800000, 202611),
        (0.5865, 50000, 300, 600000, 202612),
        (0.5860, 50000, 280, 600000, 202613),
        (0.5850, 50000, 250, 600000, 202614),
        (0.5800, 50000, 200, 400000, 202615),
        (0.56563887, 50000, 200, 400000, 202616),
        (0.5000, 50000, 180, 400000, 202617),
        (0.4210, 50000, 180, 400000, 202618),
    ]
    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        rows = list(ex.map(_bethe_worker, grid))

    # Extract T_d, T_K (weighted linear fit near crossing), and Sigma_max
    nt_rows = [r for r in rows if r["q_cav"] > 0.05]
    rs_rows = [r for r in rows if r["q_cav"] <= 0.05]
    T_d_lo = max(r["T"] for r in nt_rows)
    T_d_hi = min(r["T"] for r in rs_rows if r["T"] > T_d_lo)
    T_d_est = 0.5 * (T_d_lo + T_d_hi)
    T_d_err = 0.5 * (T_d_hi - T_d_lo)

    fit_rows = [r for r in nt_rows if 0.5850 <= r["T"] <= T_d_lo]
    Tf = np.array([r["T"] for r in fit_rows])
    Sf = np.array([r["Sigma"] for r in fit_rows])
    Wf = np.array([1.0 / (r["Sigma_err"] ** 2) for r in fit_rows])
    # Weighted linear fit Sigma(T) = a + b*(T - Tbar)
    Tbar = float(np.sum(Wf * Tf) / np.sum(Wf))
    Sbar = float(np.sum(Wf * Sf) / np.sum(Wf))
    slope = float(np.sum(Wf * (Tf - Tbar) * (Sf - Sbar)) / np.sum(Wf * (Tf - Tbar) ** 2))
    var_a = 1.0 / float(np.sum(Wf))
    var_b = 1.0 / float(np.sum(Wf * (Tf - Tbar) ** 2))
    T_K_est = Tbar - Sbar / slope
    T_K_err = math.sqrt(var_a / (slope ** 2) + (Sbar ** 2) * var_b / (slope ** 4))

    top_row = max(nt_rows, key=lambda r: r["T"])
    out = {
        "model": "p=7, c=26, x=(1-1/sqrt(2))/2 Bethe lattice (m=1 coupled-cavity 1RSB + Type-II Gardner)",
        "Npop": 50000,
        "T_d": T_d_est,
        "T_d_err": max(T_d_err, 0.0002),
        "T_d_bracket": [T_d_lo, T_d_hi],
        "T_K": T_K_est,
        "T_K_err": max(T_K_err, 0.0002),
        "rel_window_pct": 100.0 * (T_d_est - T_K_est) / T_K_est,
        "Sigma_max": top_row["Sigma"],
        "Sigma_max_err": top_row["Sigma_err"],
        "Sigma_max_T": top_row["T"],
        "rows": rows,
        "runtime_sec": round(time.time() - t0, 2),
    }
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, "bethe_50k.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Saved {path} in {time.time()-t0:.1f}s:")
    print(f"  T_d = {T_d_est:.5f} +/- {out['T_d_err']:.5f}, T_K = {T_K_est:.5f} +/- {out['T_K_err']:.5f}, "
          f"(T_d-T_K)/T_K = {out['rel_window_pct']:.3f}%, Sigma_max({top_row['T']}) = {top_row['Sigma']:.6f} +/- {top_row['Sigma_err']:.6f}")
    for r in rows:
        print(f"   T={r['T']:10.6f} | q_cav={r['q_cav']:.5f} | Sigma={r['Sigma']:+.6f}+/-{r['Sigma_err']:.6f} | LamII={r['Lambda_II']:+.4f}+/-{r['Lambda_II_err']:.4f}")


# =============================================================================
# STAGE B: 3D EQUILIBRATED PT STATICS (L=4,6,8) + ENTROPY + FP + ANNEALED e_GS
# =============================================================================

@njit(cache=True)
def run_pt_statics_3rep(nbr, J_nbr, linf_0, betas, n_therm, n_meas, max_k, seed):
    np.random.seed(seed)
    N = nbr.shape[0]
    nT = len(betas)
    all_sites = np.arange(N, dtype=np.int32)
    exp_tabs = make_exp_tabs(betas)

    sp = np.random.randint(0, 7, size=(3, nT, N)).astype(np.int8)
    E = np.empty((3, nT), dtype=np.int64)
    for r in range(3):
        for t in range(nT):
            E[r, t] = compute_energy_all(sp[r, t], nbr, J_nbr)

    # Track round trips for all replicas
    rep_lbl = np.empty((3, nT), dtype=np.int8)  # 1: last visited 0, -1: last visited nT-1
    for r in range(3):
        for t in range(nT):
            rep_lbl[r, t] = 0
        rep_lbl[r, 0] = 1
        rep_lbl[r, nT - 1] = -1
    rt_cnt = 0

    acc = np.zeros(nT - 1, dtype=np.int64)
    att = np.zeros(nT - 1, dtype=np.int64)

    es = np.zeros(nT); e2s = np.zeros(nT)
    q2s = np.zeros(nT); q4s = np.zeros(nT)
    q21 = np.zeros(nT); q22 = np.zeros(nT)
    t1s = np.zeros(nT); t2s = np.zeros(nT)
    pqs = np.zeros((nT, 50))
    gsg = np.zeros((nT, max_k + 1))

    cnt = 0; c1 = 0; c2 = 0
    half_m = n_meas // 2
    M01 = np.empty((7, 7), dtype=np.float64)
    M12 = np.empty((7, 7), dtype=np.float64)
    M20 = np.empty((7, 7), dtype=np.float64)
    c0 = np.empty(7, dtype=np.float64)
    c1c = np.empty(7, dtype=np.float64)
    c2c = np.empty(7, dtype=np.float64)

    for sw in range(n_therm + n_meas):
        for r in range(3):
            for t in range(nT):
                E[r, t] = hb_sweep_subset(sp[r, t], all_sites, nbr, J_nbr, exp_tabs[t], E[r, t])
        off = sw & 1
        for r in range(3):
            for t in range(off, nT - 1, 2):
                att[t] += 1
                arg = (betas[t] - betas[t + 1]) * (E[r, t] - E[r, t + 1])
                if arg >= 0.0 or np.random.random() < math.exp(arg):
                    acc[t] += 1
                    te = E[r, t]; E[r, t] = E[r, t + 1]; E[r, t + 1] = te
                    tl = rep_lbl[r, t]; rep_lbl[r, t] = rep_lbl[r, t + 1]; rep_lbl[r, t + 1] = tl
                    for i in range(N):
                        ts = sp[r, t, i]; sp[r, t, i] = sp[r, t + 1, i]; sp[r, t + 1, i] = ts
            if rep_lbl[r, 0] == -1:
                rt_cnt += 1
                rep_lbl[r, 0] = 1
            elif rep_lbl[r, 0] == 0:
                rep_lbl[r, 0] = 1
            if rep_lbl[r, nT - 1] == 1:
                rt_cnt += 1
                rep_lbl[r, nT - 1] = -1
            elif rep_lbl[r, nT - 1] == 0:
                rep_lbl[r, nT - 1] = -1

        if sw >= n_therm and ((sw - n_therm) % 5 == 0):
            cnt += 1
            in1 = (sw - n_therm) < half_m
            if in1: c1 += 1
            else: c2 += 1
            for t in range(nT):
                em = (E[0, t] + E[1, t] + E[2, t]) / 3.0
                e2m = (E[0, t] * E[0, t] + E[1, t] * E[1, t] + E[2, t] * E[2, t]) / 3.0
                es[t] += em
                e2s[t] += e2m
                for a in range(7):
                    c0[a] = 0.0; c1c[a] = 0.0; c2c[a] = 0.0
                    for b in range(7):
                        M01[a, b] = 0.0; M12[a, b] = 0.0; M20[a, b] = 0.0
                s00 = sp[0, t, 0]; s10 = sp[1, t, 0]; s20 = sp[2, t, 0]
                for i in range(N):
                    a0 = sp[0, t, i]; a1 = sp[1, t, i]; a2 = sp[2, t, i]
                    c0[a0] += 1.0; c1c[a1] += 1.0; c2c[a2] += 1.0
                    M01[a0, a1] += 1.0; M12[a1, a2] += 1.0; M20[a2, a0] += 1.0
                    d0 = (7.0 if a0 == s00 else 0.0) - 1.0
                    d1 = (7.0 if a1 == s10 else 0.0) - 1.0
                    d2 = (7.0 if a2 == s20 else 0.0) - 1.0
                    gsg[t, linf_0[i]] += (d0 * d1 + d1 * d2 + d2 * d0) / 108.0
                invN = 1.0 / N
                q01 = 0.0; q12 = 0.0; q20 = 0.0; t2v = 0.0
                for a in range(7):
                    for b in range(7):
                        m01 = (M01[a, b] - (c0[a] + c1c[b]) / 7.0 + N / 49.0) * invN
                        m12 = (M12[a, b] - (c1c[a] + c2c[b]) / 7.0 + N / 49.0) * invN
                        m20 = (M20[a, b] - (c2c[a] + c0[b]) / 7.0 + N / 49.0) * invN
                        M01[a, b] = m01; M12[a, b] = m12; M20[a, b] = m20
                        q01 += m01 * m01; q12 += m12 * m12; q20 += m20 * m20
                        t2v += m01 * m01 * m01 + m12 * m12 * m12 + m20 * m20 * m20
                q01 *= 49.0 / 36.0; q12 *= 49.0 / 36.0; q20 *= 49.0 / 36.0
                qa = (q01 + q12 + q20) / 3.0
                q2s[t] += qa
                q4s[t] += (q01 * q01 + q12 * q12 + q20 * q20) / 3.0
                if in1: q21[t] += qa
                else: q22[t] += qa
                for qv in (math.sqrt(max(0.0, q01)), math.sqrt(max(0.0, q12)), math.sqrt(max(0.0, q20))):
                    bi = int(qv / 0.01)
                    if bi < 0: bi = 0
                    if bi > 49: bi = 49
                    pqs[t, bi] += 1.0 / 3.0
                t1v = 0.0
                for a in range(7):
                    for b in range(7):
                        for c in range(7):
                            t1v += M01[a, b] * M12[b, c] * M20[c, a]
                t1s[t] += t1v
                t2s[t] += t2v / 3.0

    k_cnt = np.zeros(max_k + 1, dtype=np.float64)
    for i in range(N):
        k_cnt[linf_0[i]] += 1.0
    for t in range(nT):
        for k in range(max_k + 1):
            gsg[t, k] /= (cnt * k_cnt[k])

    em = es / cnt; e2m = e2s / cnt
    e_o = em / N
    cv_o = (betas ** 2) * (e2m - em * em) / N
    min_acc = 1.0
    for t in range(nT - 1):
        r = acc[t] / max(1, att[t])
        if r < min_acc:
            min_acc = r
    mean_rt = rt_cnt / (2.0 * 3.0 * nT)
    return e_o, cv_o, q2s / cnt, q4s / cnt, q21 / c1, q22 / c2, t1s / cnt, t2s / cnt, pqs / cnt, gsg, min_acc, mean_rt


@njit(cache=True)
def run_pt_entropy_1rep(nbr, J_nbr, betas, n_therm, n_meas, seed):
    np.random.seed(seed)
    N = nbr.shape[0]; nT = len(betas)
    all_sites = np.arange(N, dtype=np.int32)
    exp_tabs = make_exp_tabs(betas)
    sp = np.random.randint(0, 7, size=(nT, N)).astype(np.int8)
    E = np.empty(nT, dtype=np.int64)
    for t in range(nT):
        E[t] = compute_energy_all(sp[t], nbr, J_nbr)
    es = np.zeros(nT); fr = np.zeros(nT); cnt = 0
    for sw in range(n_therm + n_meas):
        for t in range(nT):
            E[t] = hb_sweep_subset(sp[t], all_sites, nbr, J_nbr, exp_tabs[t], E[t])
        off = sw & 1
        for t in range(off, nT - 1, 2):
            arg = (betas[t] - betas[t + 1]) * (E[t] - E[t + 1])
            if arg >= 0.0 or np.random.random() < math.exp(arg):
                te = E[t]; E[t] = E[t + 1]; E[t + 1] = te
                for i in range(N):
                    ts = sp[t, i]; sp[t, i] = sp[t + 1, i]; sp[t + 1, i] = ts
        if sw >= n_therm and ((sw - n_therm) % 10 == 0):
            cnt += 1
            for t in range(nT):
                es[t] += E[t] / N
                ir, _ = classify_rattlers(sp[t], nbr, J_nbr)
                fr[t] += ir.sum() / N
    return es / cnt, fr / cnt


@njit(cache=True)
def run_anneal_gs_ub(nbr, J_nbr, n_restarts, seed):
    """Slow simulated annealing + greedy zero-T quench to obtain a tight upper bound on e_GS."""
    np.random.seed(seed)
    N = nbr.shape[0]
    all_sites = np.arange(N, dtype=np.int32)
    best_E = 10**9
    Ts_ann = np.geomspace(1.0, 0.03, 24)
    exp_tabs = make_exp_tabs(1.0 / Ts_ann)
    h = np.empty(7, dtype=np.int32)
    for _ in range(n_restarts):
        sp = np.random.randint(0, 7, size=N).astype(np.int8)
        E = compute_energy_all(sp, nbr, J_nbr)
        for ti in range(len(Ts_ann)):
            for _sw in range(25):
                E = hb_sweep_subset(sp, all_sites, nbr, J_nbr, exp_tabs[ti], E)
        # Greedy zero-T descent
        improved = True
        while improved:
            improved = False
            for i in range(N):
                old_s = sp[i]
                for c in range(7): h[c] = 0
                for m in range(26): h[sp[nbr[i, m]]] += J_nbr[i, m]
                best_c = old_s; best_h = h[old_s]
                for c in range(7):
                    if h[c] > best_h:
                        best_h = h[c]; best_c = c
                if best_c != old_s:
                    sp[i] = best_c
                    E -= (best_h - h[old_s])
                    improved = True
        if E < best_E:
            best_E = E
    return best_E / N


@njit(cache=True)
def run_fp_loop_pt(ref, nbr, J_nbr, loop_betas, loop_eps, n_target, n_therm, n_meas, seed):
    """
    Closed-loop (beta, eps) Parallel Tempering + exact global S_7 color-permutation moves
    for the quenched Franz-Parisi ensemble P(sigma | ref) propto exp(-beta H(sigma) + beta eps M(sigma, ref)).
    Runs two independent ensembles: planted start (all replicas initialized at ref) and
    random start (all replicas initialized i.i.d. uniform).
    Uses exact lookup tables for exp(-beta * d) and exp(beta * eps) for speed.
    """
    np.random.seed(seed)
    N = len(ref)
    nL = len(loop_betas)
    exp_tabs = make_exp_tabs(loop_betas)
    eb_ep = np.empty(nL, dtype=np.float64)
    for g in range(nL):
        eb_ep[g] = math.exp(loop_betas[g] * loop_eps[g])

    sp = np.empty((2, nL, N), dtype=np.int8)
    E = np.empty((2, nL), dtype=np.int64)
    M = np.empty((2, nL), dtype=np.int64)

    for g in range(nL):
        m_rn = 0
        for i in range(N):
            sp[0, g, i] = ref[i]
            s = np.random.randint(0, 7)
            sp[1, g, i] = s
            if s == ref[i]:
                m_rn += 1
        E[0, g] = compute_energy_all(sp[0, g], nbr, J_nbr)
        E[1, g] = compute_energy_all(sp[1, g], nbr, J_nbr)
        M[0, g] = N
        M[1, g] = m_rn

    h = np.empty(7, dtype=np.int32)
    w = np.empty(7, dtype=np.float64)
    Cmat = np.empty((7, 7), dtype=np.int64)
    perm = np.empty(7, dtype=np.int8)

    q_sum = np.zeros((2, n_target), dtype=np.float64)
    q2_sum = np.zeros((2, n_target), dtype=np.float64)
    nbins = 35
    q_hist = np.zeros((2, n_target, nbins), dtype=np.float64)
    acc = np.zeros(nL, dtype=np.int64)
    att = np.zeros(nL, dtype=np.int64)
    cnt = 0

    for sw in range(n_therm + n_meas):
        for ens in range(2):
            for g in range(nL):
                beta = loop_betas[g]
                ep = loop_eps[g]
                efac = eb_ep[g]
                etab = exp_tabs[g]
                dE = 0
                dM = 0
                for i in range(N):
                    old_s = sp[ens, g, i]
                    rs = ref[i]
                    for c in range(7):
                        h[c] = 0
                    for m in range(26):
                        h[sp[ens, g, nbr[i, m]]] += J_nbr[i, m]
                    hmax = h[0]
                    for c in range(1, 7):
                        if h[c] > hmax:
                            hmax = h[c]
                    tot = 0.0
                    for c in range(7):
                        wv = etab[hmax - h[c]]
                        if c == rs and ep != 0.0:
                            wv *= efac
                        tot += wv
                        w[c] = tot
                    u = np.random.random() * tot
                    new_s = 6
                    for c in range(6):
                        if u < w[c]:
                            new_s = c
                            break
                    if new_s != old_s:
                        sp[ens, g, i] = new_s
                        dE -= (h[new_s] - h[old_s])
                        if new_s == rs:
                            dM += 1
                        elif old_s == rs:
                            dM -= 1
                E[ens, g] += dE
                M[ens, g] += dM

                # Exact global S_7 color-permutation move (leaves E strictly invariant!)
                if ep == 0.0:
                    for c in range(7):
                        perm[c] = c
                    for c in range(6, 0, -1):
                        j = np.random.randint(0, c + 1)
                        tmp = perm[c]; perm[c] = perm[j]; perm[j] = tmp
                    m_new = 0
                    for i in range(N):
                        ns = perm[sp[ens, g, i]]
                        sp[ens, g, i] = ns
                        if ns == ref[i]:
                            m_new += 1
                    M[ens, g] = m_new
                else:
                    for a in range(7):
                        for b in range(7):
                            Cmat[a, b] = 0
                    for i in range(N):
                        Cmat[sp[ens, g, i], ref[i]] += 1
                    for c in range(7):
                        perm[c] = c
                    cur_m = M[ens, g]
                    changed = False
                    for _ in range(6):
                        a = np.random.randint(0, 7)
                        b = np.random.randint(0, 6)
                        if b >= a:
                            b += 1
                        pa = 0; pb = 0
                        for c in range(7):
                            if perm[c] == a: pa = c
                            if perm[c] == b: pb = c
                        dm = (Cmat[pa, b] + Cmat[pb, a]) - (Cmat[pa, a] + Cmat[pb, b])
                        arg = beta * ep * dm
                        if arg >= 0.0 or np.random.random() < math.exp(arg):
                            perm[pa] = b; perm[pb] = a
                            cur_m += dm
                            changed = True
                    if changed:
                        for i in range(N):
                            sp[ens, g, i] = perm[sp[ens, g, i]]
                        M[ens, g] = cur_m

        # Cyclic-ring (beta, eps) Parallel Tempering swaps (even nL)
        off = sw & 1
        for ens in range(2):
            for k in range(off, nL, 2):
                k2 = k + 1 if (k + 1) < nL else 0
                if ens == 0:
                    att[k] += 1
                arg = ((loop_betas[k] - loop_betas[k2]) * (E[ens, k] - E[ens, k2])
                       - (loop_betas[k] * loop_eps[k] - loop_betas[k2] * loop_eps[k2]) * (M[ens, k] - M[ens, k2]))
                if arg >= 0.0 or np.random.random() < math.exp(arg):
                    if ens == 0:
                        acc[k] += 1
                    te = E[ens, k]; E[ens, k] = E[ens, k2]; E[ens, k2] = te
                    tm = M[ens, k]; M[ens, k] = M[ens, k2]; M[ens, k2] = tm
                    for i in range(N):
                        ts = sp[ens, k, i]; sp[ens, k, i] = sp[ens, k2, i]; sp[ens, k2, i] = ts

        if sw >= n_therm and ((sw - n_therm) % 4 == 0):
            cnt += 1
            for ens in range(2):
                for g in range(n_target):
                    qv = (7.0 * (M[ens, g] / N) - 1.0) / 6.0
                    q_sum[ens, g] += qv
                    q2_sum[ens, g] += qv * qv
                    bi = int((qv + 1.0 / 6.0) / (7.0 / 6.0) * nbins)
                    if bi < 0: bi = 0
                    if bi >= nbins: bi = nbins - 1
                    q_hist[ens, g, bi] += 1.0

    min_acc = 1.0
    for k in range(nL):
        if att[k] > 0:
            r = acc[k] / att[k]
            if r < min_acc:
                min_acc = r
    return q_sum / cnt, q2_sum / cnt, q_hist / cnt, min_acc


def build_fp_loop(T_star, eps_grid, L):
    """Build an even-length closed loop in (T, eps) around the crossover region."""
    N = L ** 3
    eps_max = float(eps_grid[-1])
    T_top = 1.05
    T_list = [float(T_star)] * len(eps_grid)
    E_list = [float(e) for e in eps_grid]
    Ts_up = build_optimal_ladder(T_star, T_top, N, target_dS=0.90)
    for Tv in Ts_up[1:]:
        T_list.append(float(Tv))
        E_list.append(eps_max)
    n_hi_eps = 6 if L == 4 else 10
    for ev in np.linspace(eps_max, 0.0, n_hi_eps + 2)[1:-1]:
        T_list.append(float(T_top))
        E_list.append(float(ev))
    Ts_dn = build_optimal_ladder(T_star, T_top, N, target_dS=0.88)
    for Tv in Ts_dn[::-1][:-1]:
        T_list.append(float(Tv))
        E_list.append(0.0)
    if len(T_list) % 2 == 1:
        mid_idx = len(eps_grid) + len(Ts_up)
        T_list.insert(mid_idx, float(T_top))
        E_list.insert(mid_idx, 0.5 * (E_list[mid_idx - 1] + E_list[mid_idx]))
    return 1.0 / np.array(T_list, dtype=np.float64), np.array(E_list, dtype=np.float64)


def _worker_statics(args):
    L, Ts, n_th, n_me, sid, base_seed = args
    nbr, eid, ne, linf0, _ = build_neighbors(L)
    J = sample_J(eid, ne, base_seed + sid * 10007)
    return run_pt_statics_3rep(nbr, J, linf0, 1.0 / Ts, n_th, n_me, L // 2, base_seed + sid * 99991 + 7)


def _worker_entropy(args):
    L, Ts, n_th, n_me, sid, base_seed = args
    nbr, eid, ne, _, _ = build_neighbors(L)
    J = sample_J(eid, ne, base_seed + sid * 10007)
    return run_pt_entropy_1rep(nbr, J, 1.0 / Ts, n_th, n_me, base_seed + sid * 55551 + 3)


def _worker_anneal(args):
    L, n_restarts, sid, base_seed = args
    nbr, eid, ne, _, _ = build_neighbors(L)
    J = sample_J(eid, ne, base_seed + sid * 10007)
    return run_anneal_gs_ub(nbr, J, n_restarts, base_seed + sid * 31337 + 9)


def _worker_fp_eq(args):
    L, sid, base_seed, fp_targets, eps_grid, n_therm, n_meas = args
    N = L ** 3
    nbr, eid, ne, _, _ = build_neighbors(L)
    J = sample_J(eid, ne, base_seed + sid * 10007)
    Ts_bulk = build_optimal_ladder(min(fp_targets) - 0.01, 1.25, N, target_dS=0.80)
    Ts_all = np.sort(np.unique(np.concatenate([Ts_bulk, np.array(fp_targets, dtype=np.float64)])))
    betas_all = 1.0 / Ts_all
    np.random.seed(base_seed + sid * 1777)
    sp = np.random.randint(0, 7, size=(len(Ts_all), N)).astype(np.int8)
    E = np.array([compute_energy_all(sp[t], nbr, J) for t in range(len(Ts_all))], dtype=np.int64)
    exp_tabs = make_exp_tabs(betas_all)
    all_sites = np.arange(N, dtype=np.int32)
    for sw in range(3000):
        for t in range(len(Ts_all)):
            E[t] = hb_sweep_subset(sp[t], all_sites, nbr, J, exp_tabs[t], E[t])
        off = sw & 1
        for t in range(off, len(Ts_all) - 1, 2):
            arg = (betas_all[t] - betas_all[t + 1]) * (E[t] - E[t + 1])
            if arg >= 0.0 or np.random.random() < math.exp(arg):
                E[t], E[t + 1] = E[t + 1], E[t]
                tmp = sp[t].copy(); sp[t] = sp[t + 1]; sp[t + 1] = tmp
    nT_t = len(fp_targets); nG = len(eps_grid)
    qm = np.zeros((nT_t, 2, nG))
    q2m = np.zeros((nT_t, 2, nG))
    qh = np.zeros((nT_t, 2, nG, 35))
    min_accs = np.zeros(nT_t)
    for fi, Tv in enumerate(fp_targets):
        ti = int(np.argmin(np.abs(Ts_all - Tv)))
        lb, le = build_fp_loop(float(Ts_all[ti]), eps_grid, L)
        qs, q2s, hst, ma = run_fp_loop_pt(sp[ti], nbr, J, lb, le, nG, n_therm, n_meas, base_seed + sid * 700 + fi)
        qm[fi] = qs; q2m[fi] = q2s; qh[fi] = hst; min_accs[fi] = ma
    return qm, q2m, qh, min_accs


def compute_fp_eq_block():
    """Run genuinely equilibrated closed-loop (T, eps)-PT + global S_7 FP scans on L=4 and L=6."""
    nbr4, eid4, ne4, _, _ = build_neighbors(4)
    J4 = sample_J(eid4, ne4, 1)
    lb4, le4 = build_fp_loop(0.5, np.array([0.0, 0.2]), 4)
    run_fp_loop_pt(np.zeros(64, dtype=np.int8), nbr4, J4, lb4, le4, 2, 5, 10, 1)

    target_Ts = [0.435, 0.459, 0.511, 0.590]
    fp_eq_out = {}
    configs = [
        (4, 32, np.array([0.0, 0.04, 0.08, 0.12, 0.16, 0.20, 0.24, 0.29, 0.35, 0.43, 0.54]), 2500, 3500),
        (6, 24, np.array([0.0, 0.02, 0.04, 0.05, 0.06, 0.08, 0.10, 0.125, 0.155, 0.19, 0.235, 0.29, 0.36, 0.44]), 5000, 7000),
    ]
    n_w = min(24, os.cpu_count() or 8)
    for L, nsamp, eps_grid, nth, nme in configs:
        tfp = time.time()
        N = L ** 3
        with ProcessPoolExecutor(max_workers=n_w) as ex:
            outs = list(ex.map(_worker_fp_eq, [(L, s, 61415 + 1000 * L, target_Ts, eps_grid, nth, nme) for s in range(nsamp)]))
        qm = np.array([o[0] for o in outs])
        q2m = np.array([o[1] for o in outs])
        qh = np.array([o[2] for o in outs])
        ma = np.min([o[3] for o in outs], axis=0)
        rows = []
        for fi, Tv in enumerate(target_Ts):
            q_pl = qm[:, fi, 0, :].mean(axis=0)
            q_rn = qm[:, fi, 1, :].mean(axis=0)
            diff = q_pl - q_rn
            diff_err = (qm[:, fi, 0, :] - qm[:, fi, 1, :]).std(axis=0) / math.sqrt(nsamp)
            q_eq = 0.5 * (q_pl + q_rn)
            var_pl = q2m[:, fi, 0, :] - qm[:, fi, 0, :] ** 2
            var_rn = q2m[:, fi, 1, :] - qm[:, fi, 1, :] ** 2
            chi_th = (6.0 / 7.0) * N * (1.0 / Tv) * 0.5 * (var_pl.mean(axis=0) + var_rn.mean(axis=0))
            ipk = int(np.argmax(chi_th))
            p_pk = 0.5 * (qh[:, fi, 0, ipk, :].mean(axis=0) + qh[:, fi, 1, ipk, :].mean(axis=0))
            # Legendre potential beta * [V_FP(q_ref=0.65) - V_FP(0)] = (6/7) * beta * int_0^{0.65} eps_eq(q) dq
            q_leg = 0.65
            # Interpolate eps(q) on monotone q_eq
            idx_hi = int(np.searchsorted(q_eq, q_leg))
            if 0 < idx_hi < len(q_eq):
                q_arr = np.concatenate([[0.0], q_eq[1:idx_hi], [q_leg]])
                frac = (q_leg - q_eq[idx_hi - 1]) / max(1e-12, q_eq[idx_hi] - q_eq[idx_hi - 1])
                eps_hi = eps_grid[idx_hi - 1] + frac * (eps_grid[idx_hi] - eps_grid[idx_hi - 1])
                e_arr = np.concatenate([[0.0], eps_grid[1:idx_hi], [eps_hi]])
                beta_dV_065 = float((6.0 / 7.0) / Tv * np.sum(0.5 * (e_arr[:-1] + e_arr[1:]) * np.diff(q_arr)))
            else:
                beta_dV_065 = float("nan")
            rows.append({
                "T": float(Tv),
                "min_loop_acc": float(ma[fi]),
                "max_abs_diff": float(np.max(np.abs(diff))),
                "max_z": float(np.max(np.abs(diff) / np.maximum(1e-9, diff_err))),
                "chi_peak": float(chi_th[ipk]),
                "chi_peak_over_N": float(chi_th[ipk] / N),
                "eps_peak": float(eps_grid[ipk]),
                "q_at_peak": float(q_eq[ipk]),
                "beta_dV_q065": beta_dV_065,
                "s_sym_ln7f_over_N": float(math.lgamma(8.0) / N),
                "q_pl": [float(v) for v in q_pl],
                "q_rn": [float(v) for v in q_rn],
                "q_eq": [float(v) for v in q_eq],
                "diff_err": [float(v) for v in diff_err],
                "chi_th": [float(v) for v in chi_th],
                "P_eq_at_peak": [float(v) for v in p_pk],
            })
        fp_eq_out[f"L{L}"] = {
            "L": L, "N": N, "nsamp": nsamp, "n_therm": nth, "n_meas": nme,
            "eps_grid": [float(v) for v in eps_grid],
            "hist_bin_centers": [float(-1.0 / 6.0 + (b + 0.5) * (7.0 / 6.0) / 35.0) for b in range(35)],
            "rows": rows,
        }
        print(f"  Equilibrated FP loop-PT L={L} (nsamp={nsamp}) in {time.time()-tfp:.1f}s:")
        for r in rows:
            print(f"    T={r['T']:.3f} | min_acc={r['min_loop_acc']:.3f} | q(0)={r['q_pl'][0]:+.4f}/{r['q_rn'][0]:+.4f} | "
                  f"max|pl-rn|={r['max_abs_diff']:.4f} (max_z={r['max_z']:.2f}) | "
                  f"chi_pk={r['chi_peak']:.2f} (chi/N={r['chi_peak_over_N']:.4f}) at eps*={r['eps_peak']:.3f} | "
                  f"beta*dV(0.65)={r['beta_dV_q065']:.4f} vs ln(7!)/N={r['s_sym_ln7f_over_N']:.4f}")
    return fp_eq_out


def run_stage_fp_eq():
    t0 = time.time()
    print("=== STAGE B-FP: Equilibrated Closed-Loop (T, eps)-PT + Global S_7 Franz-Parisi (L=4, 6) ===")
    fp_eq_out = compute_fp_eq_block()
    path = os.path.join(DATA_DIR, "statics_3d.json")
    with open(path, "r") as f:
        d = json.load(f)
    d.pop("franz_parisi_L6", None)
    d["franz_parisi_eq"] = fp_eq_out
    with open(path, "w") as f:
        json.dump(d, f, indent=2)
    print(f"Updated {path} with franz_parisi_eq in {time.time()-t0:.1f}s.")


def run_stage_statics():
    t0 = time.time()
    print("=== STAGE B: Equilibrated 3D Statics (L=4,6,8) + Entropy + FP + Annealed e_GS UB ===")
    # JIT warmup
    nbr4, eid4, ne4, linf4, _ = build_neighbors(4)
    J4 = sample_J(eid4, ne4, 1)
    run_pt_statics_3rep(nbr4, J4, linf4, np.array([2.0, 1.0]), 5, 10, 2, 1)
    run_pt_entropy_1rep(nbr4, J4, np.array([2.0, 1.0]), 5, 10, 1)
    run_anneal_gs_ub(nbr4, J4, 1, 1)

    statics_out = {}
    for L, nsamp, n_th, n_me, T_min, dS, targets in [
        (4, 128, 3500, 3500, 0.297, 0.85, [0.297, 0.421, 0.507, 0.600, 0.800, 1.200]),
        (6,  64, 5000, 5000, 0.297, 0.88, [0.297, 0.421, 0.480, 0.507, 0.600, 0.800, 1.200]),
        (8,  32, 5000, 5000, 0.470, 0.90, [0.480, 0.507, 0.550, 0.620, 0.800, 1.200]),
    ]:
        ts = time.time()
        N = L ** 3
        Ts = build_optimal_ladder(T_min, 1.20, N, target_dS=dS)
        with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
            outs = list(ex.map(_worker_statics, [(L, Ts, n_th, n_me, s, 91000 + 1000 * L) for s in range(nsamp)]))
        e_o = np.array([o[0] for o in outs])
        cv_o = np.array([o[1] for o in outs])
        q2_o = np.array([o[2] for o in outs])
        q4_o = np.array([o[3] for o in outs])
        h1_o = np.array([o[4] for o in outs])
        h2_o = np.array([o[5] for o in outs])
        T1_o = np.array([o[6] for o in outs])
        T2_o = np.array([o[7] for o in outs])
        Pq_o = np.array([o[8] for o in outs])
        Gsg = np.array([o[9] for o in outs])
        min_acc = float(min(o[10] for o in outs))
        mean_rt = float(np.mean([o[11] for o in outs]))

        rows = []
        for tt in targets:
            ti = int(np.argmin(np.abs(Ts - tt)))
            em = float(e_o[:, ti].mean()); e_err = float(e_o[:, ti].std() / math.sqrt(nsamp))
            cvm = float(cv_o[:, ti].mean()); cv_err = float(cv_o[:, ti].std() / math.sqrt(nsamp))
            q2m = float(q2_o[:, ti].mean()); q4m = float(q4_o[:, ti].mean())
            g4 = float(18.0 * (1.0 + 2.0 / 36.0 - q4m / (q2m ** 2)))
            # Jackknife error for g4 and lambda
            g4_jk = np.array([18.0 * (1.0 + 2.0 / 36.0 - (q4_o[:, ti].sum() - q4_o[i, ti]) / (nsamp - 1) / (((q2_o[:, ti].sum() - q2_o[i, ti]) / (nsamp - 1)) ** 2)) for i in range(nsamp)])
            g4_err = float(math.sqrt((nsamp - 1.0) / nsamp * np.sum((g4_jk - g4_jk.mean()) ** 2)))
            rh = float(h1_o[:, ti].mean() / h2_o[:, ti].mean())
            t1 = (N ** 2) * T1_o[:, ti]; t2 = (N ** 2) * T2_o[:, ti]
            lam = float(4.2 * t2.mean() / t1.mean())
            jk = 4.2 * (t2.sum() - t2) / (t1.sum() - t1)
            lerr = float(math.sqrt((nsamp - 1.0) / nsamp * np.sum((jk - jk.mean()) ** 2)))
            rows.append({
                "T": float(Ts[ti]), "e": em, "e_err": e_err, "Cv": cvm, "Cv_err": cv_err,
                "g4": g4, "g4_err": g4_err, "h1_over_h2": rh,
                "lambda": lam, "lambda_err": lerr,
                "G_SG": [float(v) for v in Gsg[:, ti, :].mean(axis=0)],
            })
        statics_out[f"L{L}"] = {
            "L": L, "N": N, "nsamp": nsamp, "nT": len(Ts), "n_therm": n_th, "n_meas": n_me,
            "min_acc": min_acc, "mean_round_trips_per_replica": mean_rt,
            "rows": rows,
            "PQ_Tmin": [float(v) for v in Pq_o[:, 0, :].mean(axis=0)],
        }
        print(f"  Statics L={L} (nsamp={nsamp}, nT={len(Ts)}, min_acc={min_acc:.3f}, rt={mean_rt:.1f}) in {time.time()-ts:.1f}s")
        for r in rows:
            print(f"    T={r['T']:.4f} | e={r['e']:+.5f}+/-{r['e_err']:.5f} | Cv={r['Cv']:.3f} | g4={r['g4']:+.2f}+/-{r['g4_err']:.2f} | h1/h2={r['h1_over_h2']:.3f} | lam={r['lambda']:.3f}+/-{r['lambda_err']:.3f}")

    # Entropy integration on L=4 and L=6
    entropy_out = {}
    for L, nsamp, T_min, n_th, n_me in [(4, 64, 0.08, 2500, 2500), (6, 32, 0.12, 3500, 3500)]:
        te = time.time()
        N = L ** 3
        Ts_lo = build_optimal_ladder(T_min, 1.50, N, target_dS=0.92)
        Ts_ent = np.concatenate([Ts_lo, np.array([1.9, 2.6, 3.8, 6.0, 12.0, 25.0])])
        with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
            eouts = list(ex.map(_worker_entropy, [(L, Ts_ent, n_th, n_me, s, 77000 + 1000 * L) for s in range(nsamp)]))
        e_arr = np.array([o[0] for o in eouts])
        fr_arr = np.array([o[1] for o in eouts])
        b_asc = np.concatenate([[0.0], (1.0 / Ts_ent)[::-1]])
        e0_exact = 13.0 / (7.0 * math.sqrt(2.0))
        s_samps = np.empty((nsamp, len(b_asc)))
        for si in range(nsamp):
            ea = np.concatenate([[e0_exact], e_arr[si, ::-1]])
            s_samps[si] = math.log(7.0) + b_asc * ea - np.concatenate([[0.0], np.cumsum(0.5 * (ea[:-1] + ea[1:]) * np.diff(b_asc))])
        s_mean = s_samps.mean(axis=0)[1:][::-1]
        s_err = (s_samps.std(axis=0) / math.sqrt(nsamp))[1:][::-1]
        fr_mean = fr_arr.mean(axis=0)
        e_mean = e_arr.mean(axis=0)
        ti_tc = int(np.argmin(np.abs(Ts_ent - 0.421)))
        s_sym = math.lgamma(8.0) / N
        entropy_out[f"L{L}"] = {
            "L": L, "nsamp": nsamp, "T_min": float(Ts_ent[0]),
            "e_Tmin": float(e_mean[0]), "e_Tmin_err": float(e_arr[:, 0].std() / math.sqrt(nsamp)),
            "s_Tmin": float(s_mean[0]), "s_Tmin_err": float(s_err[0]),
            "s_sym_ln7f_over_N": s_sym,
            "s_Tmin_minus_sym": float(s_mean[0] - s_sym),
            "f_ratt_Tmin": float(fr_mean[0]),
            "f_ratt_ln2_Tmin": float(fr_mean[0] * math.log(2.0)),
            "T_near_Tc": float(Ts_ent[ti_tc]),
            "s_near_Tc": float(s_mean[ti_tc]), "s_near_Tc_err": float(s_err[ti_tc]),
        }
        print(f"  Entropy L={L} (T_min={Ts_ent[0]:.3f}) in {time.time()-te:.1f}s: e={e_mean[0]:+.5f}, s={s_mean[0]:.4f}+/-{s_err[0]:.4f}, s-sym={s_mean[0]-s_sym:.4f} vs f_ratt*ln2={fr_mean[0]*math.log(2):.4f}; s(Tc)={s_mean[ti_tc]:.4f}")

    # Low-T annealed ground-state energy upper bound (Request 3b)
    anneal_out = {}
    for L, nsamp, nrest in [(4, 64, 8), (6, 32, 8), (8, 24, 6), (10, 16, 4)]:
        ta = time.time()
        with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
            vals = np.array(list(ex.map(_worker_anneal, [(L, nrest, s, 83000 + 1000 * L) for s in range(nsamp)])))
        anneal_out[f"L{L}"] = {
            "L": L, "nsamp": nsamp, "n_restarts": nrest,
            "e_ub": float(vals.mean()), "e_ub_err": float(vals.std() / math.sqrt(nsamp)),
        }
        print(f"  Annealed e_GS UB L={L}: {vals.mean():+.5f} +/- {vals.std()/math.sqrt(nsamp):.5f} J ({time.time()-ta:.1f}s)")

    # Equilibrated closed-loop (T, eps)-PT + global S_7 Franz-Parisi on L=4 and L=6
    fp_eq_out = compute_fp_eq_block()

    out = {
        "statics": statics_out,
        "entropy": entropy_out,
        "annealed_gs_upper_bound": anneal_out,
        "franz_parisi_eq": fp_eq_out,
        "runtime_sec": round(time.time() - t0, 2),
    }
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, "statics_3d.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Saved {path} in {time.time()-t0:.1f}s.")


# =============================================================================
# STAGE D: RATTLER PINNING STATIC-VS-DYNAMIC DECOMPOSITION (REQUEST 3d)
# =============================================================================

@njit(cache=True)
def run_pinned_dynamics(ref, free_sites, eval_sites, nbr, J_nbr, beta, t_grid, seed):
    np.random.seed(seed)
    sp = ref.copy()
    exp_tab = np.empty(53, dtype=np.float64)
    for d in range(53):
        exp_tab[d] = math.exp(-beta * d)
    E = compute_energy_all(sp, nbr, J_nbr)
    nt = len(t_grid); C_eval = np.zeros(nt, dtype=np.float64)
    ptr = 0; max_t = t_grid[nt - 1]; ne = len(eval_sites)
    for step in range(1, max_t + 1):
        E = hb_sweep_subset(sp, free_sites, nbr, J_nbr, exp_tab, E)
        if step == t_grid[ptr]:
            same = 0
            for idx in range(ne):
                s = eval_sites[idx]
                if sp[s] == ref[s]: same += 1
            C_eval[ptr] = (7.0 * (same / ne) - 1.0) / 6.0
            ptr += 1
            if ptr >= nt: break
    return C_eval


@njit(cache=True)
def run_free_cond_dynamics(ref, is_ratt, n_ratt_nbr, nbr, J_nbr, beta, t_grid, seed):
    np.random.seed(seed)
    N = len(ref); sp = ref.copy()
    all_sites = np.arange(N, dtype=np.int32)
    exp_tab = np.empty(53, dtype=np.float64)
    for d in range(53): exp_tab[d] = math.exp(-beta * d)
    E = compute_energy_all(sp, nbr, J_nbr)
    nt = len(t_grid)
    C_all = np.zeros(nt); C_bk = np.zeros(nt); C_lo = np.zeros(nt); C_hi = np.zeros(nt)
    s_nr = 0; n_bk = 0
    for i in range(N):
        if is_ratt[i] == 0:
            s_nr += n_ratt_nbr[i]; n_bk += 1
    thr = s_nr / max(1, n_bk)
    ptr = 0; max_t = t_grid[nt - 1]
    for step in range(1, max_t + 1):
        E = hb_sweep_subset(sp, all_sites, nbr, J_nbr, exp_tab, E)
        if step == t_grid[ptr]:
            sa = 0; sb = 0; sl = 0; nl = 0; sh = 0; nh = 0
            for i in range(N):
                eq = 1 if sp[i] == ref[i] else 0
                sa += eq
                if is_ratt[i] == 0:
                    sb += eq
                    if n_ratt_nbr[i] <= thr: sl += eq; nl += 1
                    else: sh += eq; nh += 1
            C_all[ptr] = (7.0 * (sa / N) - 1.0) / 6.0
            C_bk[ptr] = (7.0 * (sb / max(1, n_bk)) - 1.0) / 6.0
            C_lo[ptr] = (7.0 * (sl / max(1, nl)) - 1.0) / 6.0
            C_hi[ptr] = (7.0 * (sh / max(1, nh)) - 1.0) / 6.0
            ptr += 1
            if ptr >= nt: break
    return C_all, C_bk, C_lo, C_hi


@njit(cache=True)
def run_pinned_pt_static(ref, free_sites, eval_sites, nbr, J_nbr, betas_p, n_therm, n_meas, seed):
    np.random.seed(seed)
    nTp = len(betas_p); N = len(ref)
    exp_tabs = make_exp_tabs(betas_p)
    sp_pl = np.empty((nTp, N), dtype=np.int8)
    sp_rn = np.empty((nTp, N), dtype=np.int8)
    E_pl = np.empty(nTp, dtype=np.int64)
    E_rn = np.empty(nTp, dtype=np.int64)
    for t in range(nTp):
        for i in range(N):
            sp_pl[t, i] = ref[i]; sp_rn[t, i] = ref[i]
        for idx in range(len(free_sites)):
            sp_rn[t, free_sites[idx]] = np.random.randint(0, 7)
        E_pl[t] = compute_energy_all(sp_pl[t], nbr, J_nbr)
        E_rn[t] = compute_energy_all(sp_rn[t], nbr, J_nbr)
    q_pl = 0.0; q_rn = 0.0; cnt = 0; ne = len(eval_sites)
    for sw in range(n_therm + n_meas):
        for t in range(nTp):
            E_pl[t] = hb_sweep_subset(sp_pl[t], free_sites, nbr, J_nbr, exp_tabs[t], E_pl[t])
            E_rn[t] = hb_sweep_subset(sp_rn[t], free_sites, nbr, J_nbr, exp_tabs[t], E_rn[t])
        off = sw & 1
        for t in range(off, nTp - 1, 2):
            db = betas_p[t] - betas_p[t + 1]
            arg1 = db * (E_pl[t] - E_pl[t + 1])
            if arg1 >= 0.0 or np.random.random() < math.exp(arg1):
                te = E_pl[t]; E_pl[t] = E_pl[t + 1]; E_pl[t + 1] = te
                for idx in range(len(free_sites)):
                    i = free_sites[idx]
                    ts = sp_pl[t, i]; sp_pl[t, i] = sp_pl[t + 1, i]; sp_pl[t + 1, i] = ts
            arg2 = db * (E_rn[t] - E_rn[t + 1])
            if arg2 >= 0.0 or np.random.random() < math.exp(arg2):
                te = E_rn[t]; E_rn[t] = E_rn[t + 1]; E_rn[t + 1] = te
                for idx in range(len(free_sites)):
                    i = free_sites[idx]
                    ts = sp_rn[t, i]; sp_rn[t, i] = sp_rn[t + 1, i]; sp_rn[t + 1, i] = ts
        if sw >= n_therm and ((sw - n_therm) % 4 == 0):
            cnt += 1
            s1 = 0; s2 = 0
            for idx in range(ne):
                s = eval_sites[idx]
                if sp_pl[0, s] == ref[s]: s1 += 1
                if sp_rn[0, s] == ref[s]: s2 += 1
            q_pl += (7.0 * (s1 / ne) - 1.0) / 6.0
            q_rn += (7.0 * (s2 / ne) - 1.0) / 6.0
    return q_pl / cnt, q_rn / cnt


@njit(cache=True)
def run_bulk_pt_1rep(nbr, J_nbr, betas, n_therm, n_meas, seed):
    np.random.seed(seed)
    N = nbr.shape[0]; nT = len(betas)
    all_sites = np.arange(N, dtype=np.int32)
    exp_tabs = make_exp_tabs(betas)
    sp = np.random.randint(0, 7, size=(nT, N)).astype(np.int8)
    E = np.empty(nT, dtype=np.int64)
    for t in range(nT): E[t] = compute_energy_all(sp[t], nbr, J_nbr)
    rep_lbl = np.zeros(nT, dtype=np.int8)
    rep_lbl[0] = 1; rep_lbl[nT - 1] = -1
    rt_cnt = 0
    acc = np.zeros(nT - 1, dtype=np.int64); att = np.zeros(nT - 1, dtype=np.int64)
    e1 = np.zeros(nT); e2 = np.zeros(nT); c1 = 0; c2 = 0; hm = n_meas // 2
    for sw in range(n_therm + n_meas):
        for t in range(nT):
            E[t] = hb_sweep_subset(sp[t], all_sites, nbr, J_nbr, exp_tabs[t], E[t])
        off = sw & 1
        for t in range(off, nT - 1, 2):
            att[t] += 1
            arg = (betas[t] - betas[t + 1]) * (E[t] - E[t + 1])
            if arg >= 0.0 or np.random.random() < math.exp(arg):
                acc[t] += 1
                te = E[t]; E[t] = E[t + 1]; E[t + 1] = te
                tl = rep_lbl[t]; rep_lbl[t] = rep_lbl[t + 1]; rep_lbl[t + 1] = tl
                for i in range(N):
                    ts = sp[t, i]; sp[t, i] = sp[t + 1, i]; sp[t + 1, i] = ts
        if rep_lbl[0] == -1: rt_cnt += 1; rep_lbl[0] = 1
        elif rep_lbl[0] == 0: rep_lbl[0] = 1
        if rep_lbl[nT - 1] == 1: rt_cnt += 1; rep_lbl[nT - 1] = -1
        elif rep_lbl[nT - 1] == 0: rep_lbl[nT - 1] = -1
        if sw >= n_therm and ((sw - n_therm) % 5 == 0):
            if sw - n_therm < hm:
                c1 += 1
                for t in range(nT): e1[t] += E[t]
            else:
                c2 += 1
                for t in range(nT): e2[t] += E[t]
    min_acc = 1.0
    for t in range(nT - 1):
        r = acc[t] / max(1, att[t])
        if r < min_acc: min_acc = r
    return sp, e1 / (max(1, c1) * N), e2 / (max(1, c2) * N), min_acc, rt_cnt / (2.0 * nT)


def _worker_rattler(args):
    L, sid, target_Ts = args
    N = L ** 3
    nbr, eid, ne, _, _ = build_neighbors(L)
    J = sample_J(eid, ne, 333000 + sid * 10007)
    Ts = build_optimal_ladder(min(target_Ts) - 0.005, 1.02, N, target_dS=0.88)
    sp, eh1, eh2, macc, rt = run_bulk_pt_1rep(nbr, J, 1.0 / Ts, 4000, 4000, 444000 + sid * 997)
    t_idxs = [int(np.argmin(np.abs(Ts - tt))) for tt in target_Ts]
    T_act = Ts[t_idxs]
    t_grid = np.unique(np.concatenate([np.arange(1, 20), np.round(np.geomspace(20, 10000, 38)).astype(np.int32)]))
    nt = len(t_grid); nTd = len(t_idxs)
    rng = np.random.default_rng(555000 + sid * 7919)

    f_ratt = np.zeros(nTd)
    C_all = np.zeros((nTd, nt)); C_bk = np.zeros((nTd, nt))
    C_lo = np.zeros((nTd, nt)); C_hi = np.zeros((nTd, nt))
    C_pr = np.zeros((nTd, nt)); C_pb = np.zeros((nTd, nt)); C_pa = np.zeros((nTd, nt))
    q_pr = np.zeros((nTd, 2)); q_pb = np.zeros((nTd, 2)); q_pa = np.zeros((nTd, 2))

    for di, ti in enumerate(t_idxs):
        ref = sp[ti]; T = Ts[ti]; beta = 1.0 / T
        is_ratt, n_rnbr = classify_rattlers(ref, nbr, J)
        nr = int(is_ratt.sum()); f_ratt[di] = nr / N
        bk_sites = np.where(is_ratt == 0)[0].astype(np.int32)

        ca, cb, clo, chi = run_free_cond_dynamics(ref, is_ratt, n_rnbr, nbr, J, beta, t_grid, 600000 + sid * 100 + di)
        C_all[di] = ca; C_bk[di] = cb; C_lo[di] = clo; C_hi[di] = chi

        C_pr[di] = run_pinned_dynamics(ref, bk_sites, bk_sites, nbr, J, beta, t_grid, 610000 + sid * 100 + di)

        npin = min(nr, len(bk_sites) - 1)
        pin_bk = rng.choice(bk_sites, size=npin, replace=False)
        pin_bk_mask = np.zeros(N, dtype=bool); pin_bk_mask[pin_bk] = True
        free_pb = np.where(~pin_bk_mask)[0].astype(np.int32)
        eval_pb = np.where((is_ratt == 0) & (~pin_bk_mask))[0].astype(np.int32)
        C_pb[di] = run_pinned_dynamics(ref, free_pb, eval_pb, nbr, J, beta, t_grid, 620000 + sid * 100 + di)

        pin_any = rng.choice(N, size=nr, replace=False)
        pin_any_mask = np.zeros(N, dtype=bool); pin_any_mask[pin_any] = True
        free_pa = np.where(~pin_any_mask)[0].astype(np.int32)
        eval_pa = np.where((is_ratt == 0) & (~pin_any_mask))[0].astype(np.int32)
        C_pa[di] = run_pinned_dynamics(ref, free_pa, eval_pa, nbr, J, beta, t_grid, 630000 + sid * 100 + di)

        Ts_p = build_optimal_ladder(T, 0.95, len(bk_sites), target_dS=0.95)
        bp = 1.0 / Ts_p
        n_pt = 1500 if T < 0.51 else 900
        q_pr[di] = run_pinned_pt_static(ref, bk_sites, bk_sites, nbr, J, bp, n_pt, n_pt, 640000 + sid * 100 + di)
        q_pb[di] = run_pinned_pt_static(ref, free_pb, eval_pb, nbr, J, bp, n_pt, n_pt, 650000 + sid * 100 + di)
        q_pa[di] = run_pinned_pt_static(ref, free_pa, eval_pa, nbr, J, bp, n_pt, n_pt, 660000 + sid * 100 + di)
    return T_act, t_grid, eh1[t_idxs], eh2[t_idxs], macc, rt, f_ratt, C_all, C_bk, C_lo, C_hi, C_pr, C_pb, C_pa, q_pr, q_pb, q_pa


def get_tau(Ct, tgrid, thresh=math.exp(-1.0)):
    idx = np.where(Ct <= thresh)[0]
    if len(idx) == 0:
        return None
    i1 = int(idx[0])
    if i1 == 0:
        return float(tgrid[0])
    f0, f1 = float(Ct[i1 - 1]), float(Ct[i1])
    return float(math.exp(math.log(tgrid[i1 - 1]) + (thresh - f0) / (f1 - f0) * (math.log(tgrid[i1]) - math.log(tgrid[i1 - 1]))))


def run_stage_rattler():
    t0 = time.time()
    print("=== STAGE D: Rattler Pinning Static-vs-Dynamic Decomposition (L=10, nsamp=32) ===")
    L = 10; nsamp = 32
    target_Ts = [0.485, 0.535, 0.615, 0.720]
    # Warmup
    nbr4, eid4, ne4, _, _ = build_neighbors(4)
    J4 = sample_J(eid4, ne4, 1)
    run_bulk_pt_1rep(nbr4, J4, np.array([2.0, 1.0]), 5, 10, 1)
    ir4, nr4 = classify_rattlers(np.zeros(64, dtype=np.int8), nbr4, J4)
    run_free_cond_dynamics(np.zeros(64, dtype=np.int8), ir4, nr4, nbr4, J4, 1.5, np.array([1, 2], dtype=np.int32), 1)
    run_pinned_dynamics(np.zeros(64, dtype=np.int8), np.arange(32, dtype=np.int32), np.arange(32, dtype=np.int32), nbr4, J4, 1.5, np.array([1, 2], dtype=np.int32), 1)
    run_pinned_pt_static(np.zeros(64, dtype=np.int8), np.arange(32, dtype=np.int32), np.arange(32, dtype=np.int32), nbr4, J4, np.array([2.0, 1.0]), 5, 10, 1)

    with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
        outs = list(ex.map(_worker_rattler, [(L, s, target_Ts) for s in range(nsamp)]))

    T_act, tg = outs[0][0], outs[0][1]
    e1 = np.mean([o[2] for o in outs], axis=0)
    e2 = np.mean([o[3] for o in outs], axis=0)
    min_acc = float(min(o[4] for o in outs))
    mean_rt = float(np.mean([o[5] for o in outs]))
    fr = np.mean([o[6] for o in outs], axis=0)
    Ca = np.mean([o[7] for o in outs], axis=0)
    Cb = np.mean([o[8] for o in outs], axis=0)
    Clo = np.mean([o[9] for o in outs], axis=0)
    Chi = np.mean([o[10] for o in outs], axis=0)
    Cpr = np.mean([o[11] for o in outs], axis=0)
    Cpb = np.mean([o[12] for o in outs], axis=0)
    Cpa = np.mean([o[13] for o in outs], axis=0)
    qpr = np.mean([o[14] for o in outs], axis=0)
    qpb = np.mean([o[15] for o in outs], axis=0)
    qpa = np.mean([o[16] for o in outs], axis=0)

    rows = []
    for di, T in enumerate(T_act):
        tb = get_tau(Cb[di], tg)
        tlo = get_tau(Clo[di], tg)
        thi = get_tau(Chi[di], tg)
        qpr_m = float(0.5 * (qpr[di, 0] + qpr[di, 1]))
        qpb_m = float(0.5 * (qpb[di, 0] + qpb[di, 1]))
        qpa_m = float(0.5 * (qpa[di, 0] + qpa[di, 1]))
        tpr_d = get_tau((Cpr[di] - qpr_m) / max(1e-6, 1.0 - qpr_m), tg)
        tpb_d = get_tau((Cpb[di] - qpb_m) / max(1e-6, 1.0 - qpb_m), tg)
        tpa_d = get_tau((Cpa[di] - qpa_m) / max(1e-6, 1.0 - qpa_m), tg)
        rows.append({
            "T": float(T), "e_h1": float(e1[di]), "e_h2": float(e2[di]), "f_ratt": float(fr[di]),
            "tau_all_free": get_tau(Ca[di], tg),
            "tau_bk_free": tb, "tau_bk_ratt_poor": tlo, "tau_bk_ratt_rich": thi,
            "cond_ratio_poor_over_rich": float(tlo / thi) if (tlo and thi) else None,
            "C_bk_final": float(Cb[di, -1]),
            "pinRatt_final": float(Cpr[di, -1]), "q_inf_pinRatt_pl": float(qpr[di, 0]), "q_inf_pinRatt_rn": float(qpr[di, 1]), "tau_dec_pinRatt": tpr_d,
            "pinRand_final": float(Cpb[di, -1]), "q_inf_pinRand_pl": float(qpb[di, 0]), "q_inf_pinRand_rn": float(qpb[di, 1]), "tau_dec_pinRand": tpb_d,
            "pinAny_final": float(Cpa[di, -1]),  "q_inf_pinAny_pl": float(qpa[di, 0]),  "q_inf_pinAny_rn": float(qpa[di, 1]),  "tau_dec_pinAny": tpa_d,
            "C_bk_curve": [float(v) for v in Cb[di]],
            "C_pinRatt_curve": [float(v) for v in Cpr[di]],
            "C_pinRand_curve": [float(v) for v in Cpb[di]],
            "C_pinAny_curve": [float(v) for v in Cpa[di]],
        })
        print(f"  T={T:.3f} | f_ratt={fr[di]:.4f} | tau_bk={tb:.1f} (poor/rich={tlo/thi:.2f}x) | "
              f"C_bk={Cb[di,-1]:+.3f} | pinRatt={Cpr[di,-1]:+.3f} (q_inf={qpr_m:.3f}, diff={qpr[di,0]-qpr[di,1]:+.3f}, tau_d={tpr_d}) | "
              f"pinRand={Cpb[di,-1]:+.3f} (q_inf={qpb_m:.3f}) | pinAny={Cpa[di,-1]:+.3f} (q_inf={qpa_m:.3f})")

    out = {
        "L": L, "nsamp": nsamp, "min_bulk_PT_acc": min_acc, "mean_round_trips_per_replica": mean_rt,
        "t_grid": [int(v) for v in tg], "rows": rows, "runtime_sec": round(time.time() - t0, 2),
    }
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, "rattler_pinning.json")
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Saved {path} in {time.time()-t0:.1f}s.")


# =============================================================================
# STAGE C: HEADLINE L=14 RESOLVED PTS (k=0..5) + DYNAMICS + chi4/xi4 + L=10,12 CHECK
# =============================================================================

@njit(cache=True)
def run_cavity_pt_dual(ref, cav_sites, c_site, nbr, J_nbr, betas_c, n_therm, n_meas, seed):
    np.random.seed(seed)
    nTc = len(betas_c); N = len(ref)
    exp_tabs = make_exp_tabs(betas_c)
    sp_pl = np.empty((nTc, N), dtype=np.int8)
    sp_rn = np.empty((nTc, N), dtype=np.int8)
    E_pl = np.empty(nTc, dtype=np.int64)
    E_rn = np.empty(nTc, dtype=np.int64)
    for t in range(nTc):
        for i in range(N):
            sp_pl[t, i] = ref[i]; sp_rn[t, i] = ref[i]
        for idx in range(len(cav_sites)):
            sp_rn[t, cav_sites[idx]] = np.random.randint(0, 7)
        E_pl[t] = compute_energy_all(sp_pl[t], nbr, J_nbr)
        E_rn[t] = compute_energy_all(sp_rn[t], nbr, J_nbr)
    acc = np.zeros(nTc - 1, dtype=np.int64)
    hit_pl = 0; hit_rn = 0; cnt = 0; ref_c = ref[c_site]
    for sw in range(n_therm + n_meas):
        for t in range(nTc):
            E_pl[t] = hb_sweep_subset(sp_pl[t], cav_sites, nbr, J_nbr, exp_tabs[t], E_pl[t])
            E_rn[t] = hb_sweep_subset(sp_rn[t], cav_sites, nbr, J_nbr, exp_tabs[t], E_rn[t])
        off = sw & 1
        for t in range(off, nTc - 1, 2):
            db = betas_c[t] - betas_c[t + 1]
            arg1 = db * (E_pl[t] - E_pl[t + 1])
            if arg1 >= 0.0 or np.random.random() < math.exp(arg1):
                acc[t] += 1
                te = E_pl[t]; E_pl[t] = E_pl[t + 1]; E_pl[t + 1] = te
                for idx in range(len(cav_sites)):
                    i = cav_sites[idx]
                    ts = sp_pl[t, i]; sp_pl[t, i] = sp_pl[t + 1, i]; sp_pl[t + 1, i] = ts
            arg2 = db * (E_rn[t] - E_rn[t + 1])
            if arg2 >= 0.0 or np.random.random() < math.exp(arg2):
                te = E_rn[t]; E_rn[t] = E_rn[t + 1]; E_rn[t + 1] = te
                for idx in range(len(cav_sites)):
                    i = cav_sites[idx]
                    ts = sp_rn[t, i]; sp_rn[t, i] = sp_rn[t + 1, i]; sp_rn[t + 1, i] = ts
        if sw >= n_therm and ((sw - n_therm) % 2 == 0):
            cnt += 1
            if sp_pl[0, c_site] == ref_c: hit_pl += 1
            if sp_rn[0, c_site] == ref_c: hit_rn += 1
    q_pl = (7.0 * (hit_pl / cnt) - 1.0) / 6.0
    q_rn = (7.0 * (hit_rn / cnt) - 1.0) / 6.0
    min_acc = 1.0
    for t in range(nTc - 1):
        r = acc[t] / max(1, (n_therm + n_meas) // 2)
        if r < min_acc: min_acc = r
    return q_pl, q_rn, min_acc


@njit(cache=True)
def exact_q_r0_numba(ref, nbr, J_nbr, beta):
    N = len(ref); s = 0.0
    h = np.empty(7, dtype=np.int32)
    for i in range(N):
        for c in range(7): h[c] = 0
        for m in range(26): h[ref[nbr[i, m]]] += J_nbr[i, m]
        hmax = h[0]
        for c in range(1, 7):
            if h[c] > hmax: hmax = h[c]
        wsum = 0.0
        for c in range(7): wsum += math.exp(beta * (h[c] - hmax))
        p0 = math.exp(beta * (h[ref[i]] - hmax)) / wsum
        s += (7.0 * p0 - 1.0) / 6.0
    return s / N


@njit(cache=True)
def run_dyn_s4_single(ref, is_ratt, nbr, J_nbr, coords, L, beta, t_grid, seed):
    """
    Runs unperturbed single-site Heat-Bath dynamics from equilibrium ref, recording:
      - C_all(t), C_back(t)
      - S4_0(t) = N * q(t)^2 (for chi4), S4_kmin(t) = N * |q(k_min, t)|^2 averaged over 3 axes
        (exact Ornstein-Zernike xi_4(t) = (1/(2 sin(pi/L))) * sqrt(S4_0_conn / S4_kmin_conn - 1))
      - Real-space G4(k, t) in Moore-hop shells around origin (averaged over 4 origin shifts).
    """
    np.random.seed(seed)
    N = len(ref); sp = ref.copy()
    all_sites = np.arange(N, dtype=np.int32)
    exp_tab = np.empty(53, dtype=np.float64)
    for d in range(53): exp_tab[d] = math.exp(-beta * d)
    E = compute_energy_all(sp, nbr, J_nbr)
    nt = len(t_grid)
    C_all = np.zeros(nt); C_bk = np.zeros(nt)
    s4_kmin = np.zeros(nt)
    max_k = L // 2
    g4_raw = np.zeros((nt, max_k + 1))

    # Precompute cos/sin(2*pi*coord/L)
    cs = np.empty(L, dtype=np.float64); sn = np.empty(L, dtype=np.float64)
    for a in range(L):
        ang = 2.0 * math.pi * a / L
        cs[a] = math.cos(ang); sn[a] = math.sin(ang)

    n_bk = 0
    for i in range(N):
        if is_ratt[i] == 0: n_bk += 1

    # Shell counts around origin
    k_cnt = np.zeros(max_k + 1, dtype=np.float64)
    for i in range(N):
        dx = min(coords[i, 0], L - coords[i, 0])
        dy = min(coords[i, 1], L - coords[i, 1])
        dz = min(coords[i, 2], L - coords[i, 2])
        dk = max(dx, max(dy, dz))
        k_cnt[dk] += 1.0

    # 8 well-spaced probe origins for G4(k, t)
    n_orig = 8
    orig_xyz = np.empty((n_orig, 3), dtype=np.int32)
    orig_id = np.empty(n_orig, dtype=np.int32)
    hL = L // 2
    idx_o = 0
    for ox in (0, hL):
        for oy in (0, hL):
            for oz in (0, hL):
                orig_xyz[idx_o, 0] = ox; orig_xyz[idx_o, 1] = oy; orig_xyz[idx_o, 2] = oz
                orig_id[idx_o] = (ox * L + oy) * L + oz
                idx_o += 1

    qi = np.empty(N, dtype=np.float64)
    ptr = 0; max_t = t_grid[nt - 1]
    for step in range(1, max_t + 1):
        E = hb_sweep_subset(sp, all_sites, nbr, J_nbr, exp_tab, E)
        if step == t_grid[ptr]:
            sa = 0.0; sb = 0.0
            rx = 0.0; ix = 0.0; ry = 0.0; iy = 0.0; rz = 0.0; iz = 0.0
            for i in range(N):
                qval = 1.0 if sp[i] == ref[i] else -1.0 / 6.0
                qi[i] = qval
                sa += qval
                if is_ratt[i] == 0: sb += qval
                cx = coords[i, 0]; cy = coords[i, 1]; cz = coords[i, 2]
                rx += qval * cs[cx]; ix += qval * sn[cx]
                ry += qval * cs[cy]; iy += qval * sn[cy]
                rz += qval * cs[cz]; iz += qval * sn[cz]
            C_all[ptr] = sa / N
            C_bk[ptr] = sb / max(1, n_bk)
            s4_kmin[ptr] = ((rx * rx + ix * ix) + (ry * ry + iy * iy) + (rz * rz + iz * iz)) / (3.0 * N)
            for oi in range(n_orig):
                q0 = qi[orig_id[oi]]
                ox = orig_xyz[oi, 0]; oy = orig_xyz[oi, 1]; oz = orig_xyz[oi, 2]
                for i in range(N):
                    dx = abs(coords[i, 0] - ox); dx = min(dx, L - dx)
                    dy = abs(coords[i, 1] - oy); dy = min(dy, L - dy)
                    dz = abs(coords[i, 2] - oz); dz = min(dz, L - dz)
                    dk = max(dx, max(dy, dz))
                    g4_raw[ptr, dk] += q0 * qi[i]
            for k in range(max_k + 1):
                g4_raw[ptr, k] /= (n_orig * k_cnt[k])
            ptr += 1
            if ptr >= nt: break
    return C_all, C_bk, s4_kmin, g4_raw


@njit(cache=True)
def measure_gsg_2rep(sp1, sp2, coords, L):
    """Exact 2-point spin-glass correlation G_SG(k) and Fourier xi_SG from 2 independent bulk replicas."""
    N = len(sp1)
    max_k = L // 2
    # Fourier chi_SG(0) and chi_SG(k_min) via 7x7 centered overlap matrix
    M0 = np.zeros((7, 7), dtype=np.float64)
    c1 = np.zeros(7, dtype=np.float64); c2 = np.zeros(7, dtype=np.float64)
    cs = np.empty(L, dtype=np.float64); sn = np.empty(L, dtype=np.float64)
    for a in range(L):
        ang = 2.0 * math.pi * a / L
        cs[a] = math.cos(ang); sn[a] = math.sin(ang)
    Mr = np.zeros((3, 7, 7), dtype=np.float64)
    Mi = np.zeros((3, 7, 7), dtype=np.float64)
    c1r = np.zeros((3, 7), dtype=np.float64); c1i = np.zeros((3, 7), dtype=np.float64)
    c2r = np.zeros((3, 7), dtype=np.float64); c2i = np.zeros((3, 7), dtype=np.float64)

    for i in range(N):
        a = sp1[i]; b = sp2[i]
        M0[a, b] += 1.0; c1[a] += 1.0; c2[b] += 1.0
        for ax in range(3):
            cc = cs[coords[i, ax]]; ss = sn[coords[i, ax]]
            Mr[ax, a, b] += cc; Mi[ax, a, b] += ss
            c1r[ax, a] += cc; c1i[ax, a] += ss
            c2r[ax, b] += cc; c2i[ax, b] += ss
    chi0 = 0.0
    for a in range(7):
        for b in range(7):
            v = M0[a, b] - (c1[a] + c2[b]) / 7.0 + N / 49.0
            chi0 += v * v
    chi0 *= (49.0 / 36.0) / N
    chik = 0.0
    for ax in range(3):
        s_ax = 0.0
        for a in range(7):
            for b in range(7):
                # Note sum_i e^{ikx} = 0 for k != 0
                vr = Mr[ax, a, b] - (c1r[ax, a] + c2r[ax, b]) / 7.0
                vi = Mi[ax, a, b] - (c1i[ax, a] + c2i[ax, b]) / 7.0
                s_ax += vr * vr + vi * vi
        chik += s_ax * (49.0 / 36.0) / N
    chik /= 3.0

    # Real-space G_SG(k) averaged over 8 origins
    k_cnt = np.zeros(max_k + 1, dtype=np.float64)
    for i in range(N):
        dx = min(coords[i, 0], L - coords[i, 0])
        dy = min(coords[i, 1], L - coords[i, 1])
        dz = min(coords[i, 2], L - coords[i, 2])
        k_cnt[max(dx, max(dy, dz))] += 1.0
    gsg = np.zeros(max_k + 1, dtype=np.float64)
    hL = L // 2
    for ox in (0, hL):
        for oy in (0, hL):
            for oz in (0, hL):
                oid = (ox * L + oy) * L + oz
                s10 = sp1[oid]; s20 = sp2[oid]
                for i in range(N):
                    d1 = (7.0 if sp1[i] == s10 else 0.0) - 1.0
                    d2 = (7.0 if sp2[i] == s20 else 0.0) - 1.0
                    dx = abs(coords[i, 0] - ox); dx = min(dx, L - dx)
                    dy = abs(coords[i, 1] - oy); dy = min(dy, L - dy)
                    dz = abs(coords[i, 2] - oz); dz = min(dz, L - dz)
                    gsg[max(dx, max(dy, dz))] += (d1 * d2) / 36.0
    for k in range(max_k + 1):
        gsg[k] /= (8.0 * k_cnt[k])
    return chi0, chik, gsg


def _worker_pts_dyn(args):
    L, sid, target_Ts, k_list, n_bulk_th, n_bulk_me, t_max_dyn, base_seed = args
    N = L ** 3
    nbr, eid, ne, _, coords = build_neighbors(L)
    J = sample_J(eid, ne, base_seed + 1000 * L + sid * 10007)
    Ts = build_optimal_ladder(min(target_Ts) - 0.005, 1.02, N, target_dS=0.90)
    betas = 1.0 / Ts

    # Two independent equilibrated bulk PT chains per disorder sample!
    sp1, e1_h1, e1_h2, acc1, rt1 = run_bulk_pt_1rep(nbr, J, betas, n_bulk_th, n_bulk_me, base_seed + sid * 1337 + 1)
    sp2, e2_h1, e2_h2, acc2, rt2 = run_bulk_pt_1rep(nbr, J, betas, n_bulk_th, n_bulk_me, base_seed + sid * 1337 + 2)

    t_idxs = [int(np.argmin(np.abs(Ts - tt))) for tt in target_Ts]
    T_act = Ts[t_idxs]
    nTd = len(t_idxs); nk = len(k_list); max_k = L // 2

    e_h1 = 0.5 * (e1_h1[t_idxs] + e2_h1[t_idxs])
    e_h2 = 0.5 * (e1_h2[t_idxs] + e2_h2[t_idxs])
    min_acc = min(acc1, acc2)
    mean_rt = 0.5 * (rt1 + rt2)

    # Static 2-point chi_SG(0), chi_SG(k_min), G_SG(k) from the 2 independent bulk replicas
    chi0 = np.zeros(nTd); chik = np.zeros(nTd); gsg = np.zeros((nTd, max_k + 1))
    f_ratt = np.zeros(nTd)
    qr0 = np.zeros(nTd)

    # Dynamics grids
    t_grid = np.unique(np.concatenate([np.arange(1, 20), np.round(np.geomspace(20, t_max_dyn, 42)).astype(np.int32)]))
    nt = len(t_grid)
    # Save per-trajectory C_all (2 trajectories per sample) for exact chi4 = N * Var(C_all)
    Ca_traj = np.zeros((2, nTd, nt))
    Cb_traj = np.zeros((2, nTd, nt))
    s4k_traj = np.zeros((2, nTd, nt))
    g4_traj = np.zeros((2, nTd, nt, max_k + 1))

    # PTS arrays
    qpl = np.zeros((nTd, nk)); qrn = np.zeros((nTd, nk)); cacc = np.ones((nTd, nk))
    hL = L // 2
    centers_4 = [(0, 0, 0), (hL, hL, 0), (hL, 0, hL), (0, hL, hL)]

    for di, ti in enumerate(t_idxs):
        T = float(Ts[ti]); beta = 1.0 / T
        c0v, ckv, gsv = measure_gsg_2rep(sp1[ti], sp2[ti], coords, L)
        chi0[di] = c0v; chik[di] = ckv; gsg[di] = gsv

        # Dynamics on both independent replicas
        for ri, ref in enumerate((sp1[ti], sp2[ti])):
            ir, _ = classify_rattlers(ref, nbr, J)
            f_ratt[di] += 0.5 * (ir.sum() / N)
            qr0[di] += 0.5 * exact_q_r0_numba(ref, nbr, J, beta)
            ca, cb, s4k, g4r = run_dyn_s4_single(
                ref, ir, nbr, J, coords, L, beta, t_grid, base_seed + sid * 10000 + di * 50 + ri
            )
            Ca_traj[ri, di] = ca; Cb_traj[ri, di] = cb
            s4k_traj[ri, di] = s4k; g4_traj[ri, di] = g4r

        # Dual-start Moore-ball cavity PT
        for ki, k_rad in enumerate(k_list):
            ncav = (2 * k_rad + 1) ** 3
            T_top_cav = max(0.92, T + 0.12)
            Ts_c = build_optimal_ladder(T, T_top_cav, ncav, target_dS=0.90)
            betas_c = 1.0 / Ts_c
            # Adaptive centers & sweeps: 4 independent center evals (2 per replica) for k<=4,
            # 2 independent center evals (1 per replica) with deeper sweeps for k=5
            if k_rad <= 4:
                eval_list = [(sp1[ti], centers_4[0]), (sp1[ti], centers_4[1]),
                             (sp2[ti], centers_4[2]), (sp2[ti], centers_4[3])]
                nth = 1000 if k_rad <= 2 else (1400 if k_rad == 3 else 2000)
                nme = nth
            else:
                eval_list = [(sp1[ti], centers_4[0]), (sp2[ti], (hL, hL, hL))]
                nth = 2600 if T < 0.55 else 1600
                nme = nth
            qp_s = 0.0; qr_s = 0.0
            for ci, (ref_use, (cx, cy, cz)) in enumerate(eval_list):
                csite = (cx * L + cy) * L + cz
                cav = get_moore_cavity(L, cx, cy, cz, k_rad)
                qp, qr, ca_v = run_cavity_pt_dual(
                    ref_use, cav, csite, nbr, J, betas_c, nth, nme,
                    base_seed + 500000 + sid * 10000 + di * 300 + ki * 20 + ci
                )
                qp_s += qp; qr_s += qr
                if ca_v < cacc[di, ki]: cacc[di, ki] = ca_v
            qpl[di, ki] = qp_s / len(eval_list)
            qrn[di, ki] = qr_s / len(eval_list)

    return (T_act, t_grid, e_h1, e_h2, min_acc, mean_rt, chi0, chik, gsg, f_ratt,
            qr0, qpl, qrn, cacc, Ca_traj, Cb_traj, s4k_traj, g4_traj)


def summarize_pts_dyn(L, k_list, outs):
    nsamp = len(outs)
    T_act = outs[0][0]
    t_grid = outs[0][1]
    N = L ** 3
    nTd = len(T_act); nk = len(k_list)

    e_h1 = np.array([o[2] for o in outs])
    e_h2 = np.array([o[3] for o in outs])
    min_acc = float(min(o[4] for o in outs))
    mean_rt = float(np.mean([o[5] for o in outs]))
    chi0 = np.array([o[6] for o in outs])
    chik = np.array([o[7] for o in outs])
    gsg = np.array([o[8] for o in outs])
    f_ratt = np.array([o[9] for o in outs])
    qr0 = np.array([o[10] for o in outs])
    qpl = np.array([o[11] for o in outs])
    qrn = np.array([o[12] for o in outs])
    cacc = np.min([o[13] for o in outs], axis=0)
    # Shape: (nsamp, 2, nTd, nt)
    Ca = np.array([o[14] for o in outs])
    Cb = np.array([o[15] for o in outs])
    s4k = np.array([o[16] for o in outs])
    g4r = np.array([o[17] for o in outs])

    # Per-sample averaged PTS q(k) for exact bootstrap error bars
    qavg_s = 0.5 * (qpl + qrn)  # (nsamp, nTd, nk)
    rows = []
    for di, T in enumerate(T_act):
        c0m = float(chi0[:, di].mean()); ckm = float(chik[:, di].mean())
        xi_sg = float(1.0 / (2.0 * math.sin(math.pi / L)) * math.sqrt(max(0.0, c0m / max(1e-12, ckm) - 1.0)))

        # Dynamics averages & exact chi4(t) = N * (<q^2> - <q>^2) over all 2*nsamp trajectories
        Ca_flat = Ca[:, :, di, :].reshape(2 * nsamp, len(t_grid))
        Cb_flat = Cb[:, :, di, :].reshape(2 * nsamp, len(t_grid))
        Ca_m = Ca_flat.mean(axis=0); Cb_m = Cb_flat.mean(axis=0)
        chi4_tot = N * np.var(Ca_flat, axis=0)
        # Thermal-only chi4 = N * E_J[0.5*(q1 - q2)^2] (unbiased within-sample variance)
        chi4_th = N * np.mean(0.5 * (Ca[:, 0, di, :] - Ca[:, 1, di, :]) ** 2, axis=0)
        s4k_m = s4k[:, :, di, :].mean(axis=(0, 1))

        tau_a = get_tau(Ca_m, t_grid)
        tau_b = get_tau(Cb_m, t_grid)
        # Jackknife error on tau_a across disorder samples
        Ca_samp = Ca[:, :, di, :].mean(axis=1)
        ta_jk = []
        for si in range(nsamp):
            c_loo = (Ca_samp.sum(axis=0) - Ca_samp[si]) / (nsamp - 1)
            tv = get_tau(c_loo, t_grid)
            if tv is not None: ta_jk.append(tv)
        tau_a_err = float(math.sqrt((nsamp - 1.0) / nsamp * np.sum((np.array(ta_jk) - np.mean(ta_jk)) ** 2))) if len(ta_jk) == nsamp else None

        # Peak chi4 and xi_4(t_peak) & xi_4(tau_alpha)
        pk_idx = int(np.argmax(chi4_tot))
        chi4_max = float(chi4_tot[pk_idx])
        t_chi4_max = int(t_grid[pk_idx])
        s4k_pk = float(s4k_m[pk_idx])
        xi4_pk = float(1.0 / (2.0 * math.sin(math.pi / L)) * math.sqrt(max(0.0, chi4_max / max(1e-12, s4k_pk) - 1.0)))
        if tau_a is not None:
            ti_ta = int(np.argmin(np.abs(t_grid - tau_a)))
            chi4_ta = float(chi4_tot[ti_ta]); s4k_ta = float(s4k_m[ti_ta])
            xi4_ta = float(1.0 / (2.0 * math.sin(math.pi / L)) * math.sqrt(max(0.0, chi4_ta / max(1e-12, s4k_ta) - 1.0)))
            g4_ta = (g4r[:, :, di, ti_ta, :].mean(axis=(0, 1)) - Ca_m[ti_ta] ** 2)
        else:
            chi4_ta = None; xi4_ta = None; g4_ta = np.zeros(L // 2 + 1)

        # PTS mean, stderr, and planted-vs-random difference
        q0_m = float(qr0[:, di].mean()); q0_err = float(qr0[:, di].std() / math.sqrt(nsamp))
        qk_m = [q0_m] + [float(v) for v in qavg_s[:, di, :].mean(axis=0)]
        qk_err = [q0_err] + [float(v) for v in qavg_s[:, di, :].std(axis=0) / math.sqrt(nsamp)]
        qpl_m = [q0_m] + [float(v) for v in qpl[:, di, :].mean(axis=0)]
        qrn_m = [q0_m] + [float(v) for v in qrn[:, di, :].mean(axis=0)]

        rows.append({
            "T": float(T),
            "e_h1": float(e_h1[:, di].mean()), "e_h2": float(e_h2[:, di].mean()),
            "e_err": float((0.5 * (e_h1[:, di] + e_h2[:, di])).std() / math.sqrt(nsamp)),
            "f_ratt": float(f_ratt[:, di].mean()),
            "chi_SG_0": c0m, "chi_SG_kmin": ckm, "xi_SG": xi_sg,
            "G_SG": [float(v) for v in gsg[:, di, :].mean(axis=0)],
            "tau_alpha": tau_a, "tau_alpha_err": tau_a_err, "tau_back": tau_b,
            "chi4_max": chi4_max, "chi4_th_at_peak": float(chi4_th[pk_idx]), "t_chi4_max": t_chi4_max,
            "xi4_at_peak": xi4_pk, "xi4_at_tau": xi4_ta,
            "G4_conn_at_tau": [float(v) for v in g4_ta],
            "C_all_curve": [float(v) for v in Ca_m],
            "C_back_curve": [float(v) for v in Cb_m],
            "q_PTS_k": [0] + list(k_list),
            "q_PTS_mean": qk_m, "q_PTS_err": qk_err,
            "q_PTS_pl": qpl_m, "q_PTS_rn": qrn_m,
            "max_cav_diff": float(np.max(np.abs(np.array(qpl_m) - np.array(qrn_m)))),
            "min_cav_acc": [float(v) for v in cacc[di]],
            # Save per-sample q_PTS matrix (nsamp x (nk+1)) for exact bootstrap CI in verify.py!
            "q_PTS_samples": [[float(qr0[si, di])] + [float(v) for v in qavg_s[si, di, :]] for si in range(nsamp)],
            "tau_samples": [get_tau(Ca_samp[si], t_grid) for si in range(nsamp)],
        })
    return {
        "L": L, "N": N, "nsamp": nsamp, "min_bulk_PT_acc": min_acc,
        "mean_round_trips_per_replica": mean_rt, "t_grid": [int(v) for v in t_grid],
        "rows": rows,
    }


def run_stage_pts_dyn():
    t0 = time.time()
    print("=== STAGE C: Headline L=14 Resolved PTS (k=0..5) + Dynamics + L=10,12 Finite-Size Checks ===")
    # Warmup
    nbr4, eid4, ne4, _, c4 = build_neighbors(4)
    J4 = sample_J(eid4, ne4, 1)
    sp4 = np.zeros(64, dtype=np.int8)
    run_bulk_pt_1rep(nbr4, J4, np.array([2.0, 1.0]), 5, 10, 1)
    run_cavity_pt_dual(sp4, np.arange(27, dtype=np.int32), 0, nbr4, J4, np.array([2.0, 1.0]), 5, 10, 1)
    exact_q_r0_numba(sp4, nbr4, J4, 1.5)
    ir4, _ = classify_rattlers(sp4, nbr4, J4)
    run_dyn_s4_single(sp4, ir4, nbr4, J4, c4, 4, 1.5, np.array([1, 2], dtype=np.int32), 1)
    measure_gsg_2rep(sp4, sp4, c4, 4)

    result = {}
    configs = [
        ("L10", 10, 24, [0.485, 0.540, 0.620, 0.690], [1, 2, 3], 4500, 4500, 10000, 510000),
        ("L12", 12, 24, [0.485, 0.540, 0.620, 0.690], [1, 2, 3, 4], 5500, 5500, 10000, 520000),
        ("L14", 14, 32, [0.485, 0.510, 0.540, 0.575, 0.620, 0.690, 0.800], [1, 2, 3, 4, 5], 6000, 6000, 12000, 540000),
    ]
    for key, L, nsamp, t_list, k_list, n_th, n_me, t_max, bseed in configs:
        ts = time.time()
        print(f"\n--- Running {key} (L={L}, N={L**3}, nsamp={nsamp}, k={k_list}, T={t_list}) ---")
        tasks = [(L, s, t_list, k_list, n_th, n_me, t_max, bseed) for s in range(nsamp)]
        with ProcessPoolExecutor(max_workers=N_WORKERS) as ex:
            outs = list(ex.map(_worker_pts_dyn, tasks))
        summary = summarize_pts_dyn(L, k_list, outs)
        result[key] = summary
        print(f"  {key} done in {time.time()-ts:.1f}s (min_acc={summary['min_bulk_PT_acc']:.3f}, rt={summary['mean_round_trips_per_replica']:.2f})")
        for r in summary["rows"]:
            qs = ",".join([f"{v:.3f}" for v in r["q_PTS_mean"]])
            print(f"    T={r['T']:.3f} | e={r['e_h1']:+.4f}/{r['e_h2']:+.4f} | tau={r['tau_alpha']:.1f} | "
                  f"chi4={r['chi4_max']:.2f} xi4={r['xi4_at_tau']:.2f} xiSG={r['xi_SG']:.2f} | "
                  f"q_PTS=({qs}) max_d={r['max_cav_diff']:.4f}")
        # Save incrementally after each L so no progress is ever lost!
        os.makedirs(DATA_DIR, exist_ok=True)
        path = os.path.join(DATA_DIR, "pts_dyn_L14.json")
        result["runtime_sec"] = round(time.time() - t0, 2)
        with open(path, "w") as f:
            json.dump(result, f, indent=2)
    print(f"\nSaved {path} in {time.time()-t0:.1f}s.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["bethe", "statics", "fp_eq", "rattler", "pts_dyn", "all"], default="all")
    args = ap.parse_args()
    if args.stage in ("bethe", "all"):
        run_stage_bethe()
    if args.stage in ("statics", "all"):
        run_stage_statics()
    if args.stage == "fp_eq":
        run_stage_fp_eq()
    if args.stage in ("rattler", "all"):
        run_stage_rattler()
    if args.stage in ("pts_dyn", "all"):
        run_stage_pts_dyn()


if __name__ == "__main__":
    main()
