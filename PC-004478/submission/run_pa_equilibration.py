#!/usr/bin/env python3
"""
Production Benchmark Script 3 for PC-004478 (PC-4478):
Two Independent Large-Population iso-kSwap Population Annealing Runs (2 x R=1000)
on Canonical 3D SSV3D (N=72, T = 0.0950 -> 0.0380).

Produces auditable raw output:
  data/pa_n72.json

Tracks at every temperature step for independent Runs A and B (R=1000 each):
  - Mean potential energy <e>_A, <e>_B, family-clustered SEM, and inter-run z-score
  - Fluctuation specific heat c_V^fluct vs numerical derivative d<e>/dT
  - Three family-diversity diagnostics:
      R_eff = 1 / sum(f_k^2)   [mean-square effective family count; Wang-Machta rho_t = R / R_eff]
      R_ent = exp(-sum(f_k ln f_k)) [entropic effective family count]
      n_fam = #{k : f_k > 0}   [distinct surviving ancestor families]
  - Free-energy estimator Delta(beta F)/N
  - Local bond-orientational order Q_6 and SciPy L-BFGS inherent-structure energy <e_IS>

Uses Numba JIT when available with automatic pure-NumPy compatibility.
Cap workers <= 32, OMP_NUM_THREADS=1. Deterministic seeds throughout.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import argparse
import json
import math
import multiprocessing as mp
import platform
import time
import numpy as np
from scipy.optimize import minimize

try:
    import numba
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def dec(fn):
            return fn
        return dec

XC = 1.25
XC2 = XC * XC
C0 = -28.0 * XC**(-12)
C2 = 48.0 * XC**(-14)
C4 = -21.0 * XC**(-16)
EPS_NA = 0.2


def make_diameters(N, r_ratio=0.4492):
    smin = (1.0 + r_ratio) / 2.0
    smax = smin / r_ratio
    u = (np.arange(N) + 0.5) / N
    sig = 1.0 / np.sqrt(smin**(-2) - u * (smin**(-2) - smax**(-2)))
    return sig / np.mean(sig)


def make_inv_sij2(sig_sorted):
    sij = 0.5 * (sig_sorted[:, None] + sig_sorted[None, :]) * (
        1.0 - EPS_NA * np.abs(sig_sorted[:, None] - sig_sorted[None, :])
    )
    return 1.0 / (sij * sij)


def build_isometric_chain(psi_sorted, dpsi, offset):
    N = len(psi_sorted)
    targets = np.arange(psi_sorted[0] + offset, psi_sorted[-1] + 1e-12, dpsi)
    idx = np.clip(np.searchsorted(psi_sorted, targets), 0, N - 1)
    prev = np.maximum(0, idx - 1)
    closer_prev = np.abs(psi_sorted[prev] - targets) < np.abs(psi_sorted[idx] - targets)
    return np.unique(np.where(closer_prev, prev, idx))


def make_chain_table(psi_sorted, T, K_blk=256, seed=99):
    rng = np.random.default_rng(seed)
    chs = [build_isometric_chain(psi_sorted, (0.8 + 2.4 * rng.random()) * T, rng.random() * 3.2 * T)
           for _ in range(K_blk)]
    max_mc = max(len(c) for c in chs)
    ch_arr = np.zeros((K_blk, max_mc), dtype=np.int64)
    ch_len = np.zeros(K_blk, dtype=np.int64)
    for k, c in enumerate(chs):
        ch_len[k] = len(c); ch_arr[k, :len(c)] = c
    return ch_arr, ch_len


def forces_and_energy_all(pos, sig, L):
    invL = 1.0 / L
    diff = pos[None, :, :] - pos[:, None, :]
    diff -= L * np.rint(diff * invL)
    r2 = np.sum(diff * diff, axis=2)
    np.fill_diagonal(r2, 100.0)
    sij = 0.5 * (sig[:, None] + sig[None, :]) * (1.0 - EPS_NA * np.abs(sig[:, None] - sig[None, :]))
    s2 = sij * sij
    x2 = r2 / s2
    mask = x2 < XC2
    x2c = np.where(mask, x2, XC2)
    inv2 = 1.0 / x2c
    inv6 = inv2 * inv2 * inv2
    e = 0.5 * float(np.sum(np.where(mask, inv6 * inv6 + C0 + C2 * x2c + C4 * x2c * x2c, 0.0)))
    dv_r = np.where(mask, (2.0 / s2) * (-6.0 * inv6 * inv6 * inv2 + C2 + 2.0 * C4 * x2c), 0.0)
    f = np.einsum("ij,ijd->id", dv_r, diff)
    return e, f


def quench_is_lbfgs(pos, sig, L):
    N = pos.shape[0]
    def fun_grad(x_flat):
        e, f = forces_and_energy_all(x_flat.reshape(N, 3) % L, sig, L)
        return e, (-f).ravel()
    res = minimize(fun_grad, pos.ravel(), method="L-BFGS-B", jac=True,
                   options={"gtol": 1e-6, "ftol": 1e-12, "maxiter": 600})
    return float(res.fun) / N


def compute_Q6(pos, sig, L):
    N = pos.shape[0]; invL = 1.0 / L
    diff = pos[None, :, :] - pos[:, None, :]
    diff -= L * np.rint(diff * invL)
    r2 = np.sum(diff * diff, axis=2)
    np.fill_diagonal(r2, 100.0)
    sij = 0.5 * (sig[:, None] + sig[None, :]) * (1.0 - EPS_NA * np.abs(sig[:, None] - sig[None, :]))
    nb_mask = r2 < (1.4 * sij)**2
    q6 = []
    for i in range(N):
        js = np.where(nb_mask[i])[0]
        if len(js) == 0: continue
        u = diff[i, js] / np.sqrt(r2[i, js])[:, None]
        c = u @ u.T; c2 = c * c
        p6 = (231.0 * c2 * c2 * c2 - 315.0 * c2 * c2 + 105.0 * c2 - 5.0) * 0.0625
        q6.append(np.sqrt(max(0.0, float(np.mean(p6)))))
    return float(np.mean(q6))


@njit(cache=False)
def total_energy_nb(pos, rk, inv_sij2, L):
    N = pos.shape[0]; invL = 1.0 / L
    e = 0.0
    for i in range(N):
        xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]; ri = rk[i]
        for j in range(i + 1, N):
            dx = pos[j, 0] - xi; dx -= L * np.rint(dx * invL)
            dy = pos[j, 1] - yi; dy -= L * np.rint(dy * invL)
            dz = pos[j, 2] - zi; dz -= L * np.rint(dz * invL)
            x2 = (dx * dx + dy * dy + dz * dz) * inv_sij2[ri, rk[j]]
            if x2 < XC2:
                inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
                e += inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
    return e


@njit(cache=False)
def dE_trans_nb(pos, rk, inv_sij2, L, invL, i, ri, nx, ny, nz):
    N = pos.shape[0]
    ox = pos[i, 0]; oy = pos[i, 1]; oz = pos[i, 2]
    dE = 0.0
    for j in range(N):
        if j == i: continue
        xj = pos[j, 0]; yj = pos[j, 1]; zj = pos[j, 2]
        inv_s2 = inv_sij2[ri, rk[j]]
        dx0 = xj - ox; dx0 -= L * np.rint(dx0 * invL)
        dy0 = yj - oy; dy0 -= L * np.rint(dy0 * invL)
        dz0 = zj - oz; dz0 -= L * np.rint(dz0 * invL)
        x2_0 = (dx0 * dx0 + dy0 * dy0 + dz0 * dz0) * inv_s2
        if x2_0 < XC2:
            inv2 = 1.0 / x2_0; inv6 = inv2 * inv2 * inv2
            dE -= (inv6 * inv6 + C0 + C2 * x2_0 + C4 * x2_0 * x2_0)
        dx1 = xj - nx; dx1 -= L * np.rint(dx1 * invL)
        dy1 = yj - ny; dy1 -= L * np.rint(dy1 * invL)
        dz1 = zj - nz; dz1 -= L * np.rint(dz1 * invL)
        x2_1 = (dx1 * dx1 + dy1 * dy1 + dz1 * dz1) * inv_s2
        if x2_1 < XC2:
            inv2 = 1.0 / x2_1; inv6 = inv2 * inv2 * inv2
            dE += (inv6 * inv6 + C0 + C2 * x2_1 + C4 * x2_1 * x2_1)
    return dE


@njit(cache=False)
def dE_swap_nb(pos, rk, inv_sij2, L, invL, u, w, ru, rw):
    N = pos.shape[0]
    xu = pos[u, 0]; yu = pos[u, 1]; zu = pos[u, 2]
    xw = pos[w, 0]; yw = pos[w, 1]; zw = pos[w, 2]
    dE = 0.0
    for j in range(N):
        if j == u or j == w: continue
        rj = rk[j]
        xj = pos[j, 0]; yj = pos[j, 1]; zj = pos[j, 2]
        dxu = xj - xu; dxu -= L * np.rint(dxu * invL)
        dyu = yj - yu; dyu -= L * np.rint(dyu * invL)
        dzu = zj - zu; dzu -= L * np.rint(dzu * invL)
        r2u = dxu * dxu + dyu * dyu + dzu * dzu
        x2 = r2u * inv_sij2[rw, rj]
        if x2 < XC2:
            inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
            dE += inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
        x2 = r2u * inv_sij2[ru, rj]
        if x2 < XC2:
            inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
            dE -= inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
        dxw = xj - xw; dxw -= L * np.rint(dxw * invL)
        dyw = yj - yw; dyw -= L * np.rint(dyw * invL)
        dzw = zj - zw; dzw -= L * np.rint(dzw * invL)
        r2w = dxw * dxw + dyw * dyw + dzw * dzw
        x2 = r2w * inv_sij2[ru, rj]
        if x2 < XC2:
            inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
            dE += inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
        x2 = r2w * inv_sij2[rw, rj]
        if x2 < XC2:
            inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
            dE -= inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
    return dE


@njit(cache=False)
def pa_sweeps_batch_nb(pos_b, rk_b, inv_sij2, ch_arr, ch_len, L, beta, delta, n_sw, seed):
    np.random.seed(seed)
    R, N, _ = pos_b.shape
    K_blk = ch_arr.shape[0]
    invL = 1.0 / L
    E_out = np.empty(R)
    s_arr = np.empty(N, dtype=np.int64)
    for r in range(R):
        pos = pos_b[r]; rk = rk_b[r]
        for i in range(N):
            s_arr[rk[i]] = i
        for sw in range(n_sw):
            if sw % 4 == 0:
                n_blks = max(1, N // 8)
                for _ in range(n_blks):
                    ck = np.random.randint(0, K_blk)
                    mc = ch_len[ck]
                    if mc < 2: continue
                    d = 1 if np.random.random() < 0.5 else -1
                    a = np.random.randint(0, mc)
                    for _st in range(8):
                        an = a + d
                        if an < 0: a = mc - 1; continue
                        if an >= mc: a = 0; continue
                        r1 = ch_arr[ck, a]; r2 = ch_arr[ck, an]
                        u = s_arr[r1]; w = s_arr[r2]
                        dE = dE_swap_nb(pos, rk, inv_sij2, L, invL, u, w, r1, r2)
                        if dE <= 0.0 or (beta * dE < 50.0 and np.random.random() < np.exp(-beta * dE)):
                            rk[u] = r2; rk[w] = r1
                            s_arr[r1] = w; s_arr[r2] = u
                        a = an
            else:
                for _ in range(N):
                    i = np.random.randint(0, N); ri = rk[i]
                    nx = (pos[i, 0] + (2.0 * np.random.random() - 1.0) * delta) % L
                    ny = (pos[i, 1] + (2.0 * np.random.random() - 1.0) * delta) % L
                    nz = (pos[i, 2] + (2.0 * np.random.random() - 1.0) * delta) % L
                    dE = dE_trans_nb(pos, rk, inv_sij2, L, invL, i, ri, nx, ny, nz)
                    if dE <= 0.0 or (beta * dE < 50.0 and np.random.random() < np.exp(-beta * dE)):
                        pos[i, 0] = nx; pos[i, 1] = ny; pos[i, 2] = nz
        E_out[r] = total_energy_nb(pos, rk, inv_sij2, L)
    return E_out


def _init_chunk_worker(args):
    R_c, N, L, T0, n_eq_sw, inv_sij2, ch_arr_hot, ch_len_hot, ch_arr0, ch_len0, seed = args
    rng = np.random.default_rng(seed)
    n_side = int(math.ceil(N**(1.0 / 3.0)))
    grid_all = np.mgrid[0:n_side, 0:n_side, 0:n_side].reshape(3, -1).T * (L / n_side)
    pos = np.empty((R_c, N, 3)); rk = np.empty((R_c, N), dtype=np.int64)
    for r in range(R_c):
        pick = rng.choice(len(grid_all), size=N, replace=False)
        pos[r] = (grid_all[pick] + 0.05 * rng.standard_normal((N, 3))) % L
        rk[r] = rng.permutation(N)
    # Melt at T=0.50 (400 sw), anneal through T=0.18 (800 sw), then deeply equilibrate at T0 (n_eq_sw)!
    pa_sweeps_batch_nb(pos, rk, inv_sij2, ch_arr_hot, ch_len_hot, L, 2.0, 0.20, 400, seed + 1)
    pa_sweeps_batch_nb(pos, rk, inv_sij2, ch_arr_hot, ch_len_hot, L, 1.0 / 0.18, 0.14, 800, seed + 2)
    E = pa_sweeps_batch_nb(pos, rk, inv_sij2, ch_arr0, ch_len0, L, 1.0 / T0,
                           float(np.clip(0.11 * (T0 / 0.10)**0.45, 0.04, 0.20)), n_eq_sw, seed + 3)
    return pos, rk, E


def _step_chunk_worker(args):
    pos_c, rk_c, inv_sij2, ch_arr, ch_len, L, beta, delta, n_sw, seed = args
    E = pa_sweeps_batch_nb(pos_c, rk_c, inv_sij2, ch_arr, ch_len, L, beta, delta, n_sw, seed)
    return pos_c, rk_c, E


def family_clustered_sem(vals, fam, R):
    """Unbiased family-clustered SEM accounting for clonal correlations in Population Annealing."""
    # Group values by surviving ancestor family id
    uniq = np.unique(fam)
    if len(uniq) <= 1:
        return float("nan")
    w_k = np.array([np.sum(fam == u) for u in uniq], dtype=np.float64) / R
    m_k = np.array([np.mean(vals[fam == u]) for u in uniq], dtype=np.float64)
    mu = float(np.sum(w_k * m_k))
    # Weighted variance of family means: Var(sum w_k m_k) ~= sum w_k^2 (m_k - mu)^2 * (K / (K - 1))
    K = len(uniq)
    var_est = float(np.sum((w_k**2) * (m_k - mu)**2) * (K / (K - 1.0)))
    return math.sqrt(max(0.0, var_est))


def systematic_resample(pos, rk, E, fam, dbeta, rng):
    R = len(E)
    lw = -dbeta * E
    lw_max = float(lw.max())
    w_unnorm = np.exp(lw - lw_max)
    log_Q = lw_max + math.log(float(w_unnorm.mean()))
    w = w_unnorm / float(w_unnorm.sum())
    cdf = np.cumsum(w)
    cdf[-1] = 1.0
    u0 = rng.random() / R
    idx = np.clip(np.searchsorted(cdf, u0 + np.arange(R) / R), 0, R - 1)
    fam_n = fam[idx].copy()
    counts = np.bincount(fam_n, minlength=R)
    fr = counts[counts > 0] / float(R)
    R_eff = float(1.0 / np.sum(fr * fr))
    R_ent = float(math.exp(-float(np.sum(fr * np.log(fr)))))
    n_fam = int(len(fr))
    return pos[idx].copy(), rk[idx].copy(), fam_n, log_Q, R_eff, R_ent, n_fam


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=20)
    ap.add_argument("--R", type=int, default=1000)
    ap.add_argument("--n_steps", type=int, default=30)
    ap.add_argument("--sweeps_per_step", type=int, default=800)
    ap.add_argument("--out", type=str,
                    default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pa_n72.json"))
    args = ap.parse_args()
    n_workers = min(32, max(2, args.workers), os.cpu_count() or 1)
    t_all = time.time()

    N = 72; L = N**(1.0 / 3.0); R = args.R
    T0 = 0.0950; T_min = 0.0380
    sig_sorted = make_diameters(N)
    inv_sij2 = make_inv_sij2(sig_sorted)
    psi_sorted = (2.05 / 0.45) * (sig_sorted**0.45 - sig_sorted[0]**0.45)
    ch_hot, cl_hot = make_chain_table(psi_sorted, 0.25, 256, 4001)
    ch_0, cl_0 = make_chain_table(psi_sorted, T0, 256, 4002)

    print(f"PC-004478 Population Annealing (2 x R={R}, N={N}, {args.n_steps} steps x {args.sweeps_per_step} sw/step, "
          f"backend={'numba ' + numba.__version__ if HAS_NUMBA else 'pure-numpy'}, workers={n_workers})")

    with mp.Pool(processes=n_workers) as pool:
        # Stage 1: Generate 2 * R truly independent equilibrated configs at T0 = 0.0950 (8,000 sweeps!)
        t1 = time.time()
        R_tot = 2 * R
        chunks = np.array_split(np.arange(R_tot), n_workers)
        init_tasks = [(len(c), N, L, T0, 8000, inv_sij2, ch_hot, cl_hot, ch_0, cl_0, 50000 + ci)
                      for ci, c in enumerate(chunks)]
        init_res = pool.map(_init_chunk_worker, init_tasks)
        all_p = np.concatenate([x[0] for x in init_res], axis=0)
        all_rk = np.concatenate([x[1] for x in init_res], axis=0)
        all_E = np.concatenate([x[2] for x in init_res], axis=0)

        pA, rkA, EA = all_p[:R].copy(), all_rk[:R].copy(), all_E[:R].copy()
        pB, rkB, EB = all_p[R:2 * R].copy(), all_rk[R:2 * R].copy(), all_E[R:2 * R].copy()
        famA = np.arange(R, dtype=np.int64)
        famB = np.arange(R, dtype=np.int64)
        print(f"  Stage 1 equilibrated 2 x R={R} at T0={T0:.4f} in {time.time()-t1:.1f}s: "
              f"<e>_A={EA.mean()/N:.5f}, <e>_B={EB.mean()/N:.5f}")

        # Stage 2: Stepwise PA from T0 down to T_min
        T_grid = np.geomspace(T0, T_min, args.n_steps + 1)
        rngA = np.random.default_rng(61001)
        rngB = np.random.default_rng(62002)
        n_side = max(1, n_workers // 2)
        chA_idx = np.array_split(np.arange(R), n_side)
        chB_idx = np.array_split(np.arange(R), n_side)

        beta_prev = 1.0 / T0
        df_A = 0.0; df_B = 0.0
        records = []
        # Record initial T0 point
        q6_0 = 0.5 * (float(np.mean([compute_Q6(pA[k], sig_sorted[rkA[k]], L) for k in range(0, R, R // 10)])) +
                      float(np.mean([compute_Q6(pB[k], sig_sorted[rkB[k]], L) for k in range(0, R, R // 10)])))
        eis_0 = 0.5 * (float(np.mean([quench_is_lbfgs(pA[k], sig_sorted[rkA[k]], L) for k in range(0, R, R // 8)])) +
                       float(np.mean([quench_is_lbfgs(pB[k], sig_sorted[rkB[k]], L) for k in range(0, R, R // 8)])))
        records.append({
            "step": 0, "T": float(T0),
            "e_A": float(EA.mean() / N), "e_B": float(EB.mean() / N),
            "sem_A": float(EA.std(ddof=1) / (N * math.sqrt(R))),
            "sem_B": float(EB.std(ddof=1) / (N * math.sqrt(R))),
            "cV_A": float(EA.var() / (N * T0 * T0)), "cV_B": float(EB.var() / (N * T0 * T0)),
            "R_eff_A": float(R), "R_eff_B": float(R),
            "R_ent_A": float(R), "R_ent_B": float(R),
            "rho_t_A": 1.0, "rho_t_B": 1.0,
            "n_fam_A": int(R), "n_fam_B": int(R),
            "delta_betaF_per_N_A": 0.0, "delta_betaF_per_N_B": 0.0,
            "Q6": q6_0, "e_IS": eis_0,
        })

        is_steps = {5, 10, 15, 20, 25, args.n_steps}
        for ti in range(1, len(T_grid)):
            Tc = float(T_grid[ti])
            beta_c = 1.0 / Tc
            dbeta = beta_c - beta_prev
            pA, rkA, famA, lqA, ReA, RentA, nfA = systematic_resample(pA, rkA, EA, famA, dbeta, rngA)
            pB, rkB, famB, lqB, ReB, RentB, nfB = systematic_resample(pB, rkB, EB, famB, dbeta, rngB)
            df_A -= lqA / N
            df_B -= lqB / N

            ch_t, cl_t = make_chain_table(psi_sorted, Tc, 256, 7000 + ti)
            delta = float(np.clip(0.11 * (Tc / 0.10)**0.45, 0.04, 0.20))
            tasks = ([(pA[c].copy(), rkA[c].copy(), inv_sij2, ch_t, cl_t, L, beta_c, delta,
                       args.sweeps_per_step, 100000 + 500 * ti + ci) for ci, c in enumerate(chA_idx)] +
                     [(pB[c].copy(), rkB[c].copy(), inv_sij2, ch_t, cl_t, L, beta_c, delta,
                       args.sweeps_per_step, 200000 + 500 * ti + ci) for ci, c in enumerate(chB_idx)])
            res = pool.map(_step_chunk_worker, tasks)
            resA, resB = res[:n_side], res[n_side:]
            pA = np.concatenate([x[0] for x in resA], axis=0)
            rkA = np.concatenate([x[1] for x in resA], axis=0)
            EA = np.concatenate([x[2] for x in resA], axis=0)
            pB = np.concatenate([x[0] for x in resB], axis=0)
            rkB = np.concatenate([x[1] for x in resB], axis=0)
            EB = np.concatenate([x[2] for x in resB], axis=0)

            semA = family_clustered_sem(EA / N, famA, R)
            semB = family_clustered_sem(EB / N, famB, R)
            q6 = 0.5 * (float(np.mean([compute_Q6(pA[k], sig_sorted[rkA[k]], L) for k in range(0, R, R // 10)])) +
                        float(np.mean([compute_Q6(pB[k], sig_sorted[rkB[k]], L) for k in range(0, R, R // 10)])))
            eis = None
            if ti in is_steps:
                eis = 0.5 * (float(np.mean([quench_is_lbfgs(pA[k], sig_sorted[rkA[k]], L) for k in range(0, R, R // 8)])) +
                             float(np.mean([quench_is_lbfgs(pB[k], sig_sorted[rkB[k]], L) for k in range(0, R, R // 8)])))

            records.append({
                "step": ti, "T": Tc,
                "e_A": float(EA.mean() / N), "e_B": float(EB.mean() / N),
                "sem_A": float(semA) if math.isfinite(semA) else None,
                "sem_B": float(semB) if math.isfinite(semB) else None,
                "cV_A": float(EA.var() / (N * Tc * Tc)), "cV_B": float(EB.var() / (N * Tc * Tc)),
                "R_eff_A": ReA, "R_eff_B": ReB,
                "R_ent_A": RentA, "R_ent_B": RentB,
                "rho_t_A": float(R / ReA), "rho_t_B": float(R / ReB),
                "n_fam_A": nfA, "n_fam_B": nfB,
                "delta_betaF_per_N_A": float(df_A), "delta_betaF_per_N_B": float(df_B),
                "Q6": q6, "e_IS": eis,
            })
            beta_prev = beta_c

    # Compute numerical d<e>/dT and inter-run z-scores
    Ts = np.array([r["T"] for r in records])
    em = np.array([0.5 * (r["e_A"] + r["e_B"]) for r in records])
    cVdE = np.gradient(em, Ts)
    T_healthy_Reff20 = None
    for i, r in enumerate(records):
        r["cV_dEdT"] = float(cVdE[i])
        if r["sem_A"] is not None and r["sem_B"] is not None and (r["sem_A"]**2 + r["sem_B"]**2) > 0:
            r["z_AB"] = float((r["e_A"] - r["e_B"]) / math.sqrt(r["sem_A"]**2 + r["sem_B"]**2))
        else:
            r["z_AB"] = None
        if min(r["R_eff_A"], r["R_eff_B"]) >= 20.0:
            T_healthy_Reff20 = r["T"]

    print(f"\n  {'Step':>4} {'T':>7} {'<e>_A':>8} {'<e>_B':>8} {'diff':>8} {'z_AB':>6} {'cV_A':>5} {'cV_B':>5} {'dE/dT':>5} "
          f"{'ReffA':>6} {'ReffB':>6} {'RentA':>6} {'RentB':>6} {'Q6':>5} {'<e_IS>':>8}")
    for r in records:
        zs = f"{r['z_AB']:+6.2f}" if r["z_AB"] is not None else "   ---"
        eis_s = f"{r['e_IS']:8.5f}" if r["e_IS"] is not None else "     ---"
        print(f"  {r['step']:4d} {r['T']:7.4f} {r['e_A']:8.5f} {r['e_B']:8.5f} {r['e_A']-r['e_B']:+8.5f} {zs} "
              f"{r['cV_A']:5.2f} {r['cV_B']:5.2f} {r['cV_dEdT']:5.2f} "
              f"{r['R_eff_A']:6.1f} {r['R_eff_B']:6.1f} {r['R_ent_A']:6.1f} {r['R_ent_B']:6.1f} "
              f"{r['Q6']:5.3f} {eis_s}")
    print(f"\n  Lowest T with min(R_eff_A, R_eff_B) >= 20 (rho_t <= {R/20:.0f}): T = {T_healthy_Reff20:.4f}")

    out_data = {
        "metadata": {
            "script": "run_pa_equilibration.py",
            "backend": f"numba {numba.__version__}" if HAS_NUMBA else "pure-numpy",
            "python": platform.python_version(), "numpy": np.__version__,
            "workers": n_workers, "wall_s": time.time() - t_all,
        },
        "N": N, "L": float(L), "R_per_run": R, "T0": T0, "T_min": T_min,
        "n_steps": args.n_steps, "sweeps_per_step": args.sweeps_per_step,
        "T_healthy_Reff20": T_healthy_Reff20,
        "steps": records,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w") as f:
        json.dump(out_data, f, indent=2)
    print(f"Saved {args.out} cleanly in {time.time() - t_all:.1f}s!")


if __name__ == "__main__":
    main()
