#!/usr/bin/env python3
"""
prod_rfim_T0.py — Deterministic production script for exact T=0 3D RFIM
domain-wall stiffness crossings up to L = 24 (using scipy maximum_flow).

Produces:
  - data/rfim_T0_L24.npz (per-sample DW energies, relative to submission root)
  - data/rfim_T0_L24.json (summary table)

All RNG seeds are explicit fixed integers (independent of PYTHONHASHSEED).
Parallelism capped to <= 32 worker processes with OMP_NUM_THREADS=1 per worker.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import json
import time
import pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow

THETA_3D = 1.49  # Fytas & Martin-Mayor (2013), arXiv:1304.0318
SCALE = 100000
SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
OUT_DIR = SCRIPT_DIR.parent / "data"


def solve_rfim_gs_maxflow(L, h_field, Jx, Jy, Jz, bc_lo, bc_hi, return_mag=False):
    """Exact T=0 ground-state energy (and optionally bulk magnetization) via min s-t cut."""
    N = L * L * L
    SRC, SNK = N, N + 1
    idx = np.arange(N, dtype=np.int32).reshape(L, L, L)
    h_eff = h_field.copy()
    if bc_lo != 0:
        h_eff[0, :, :] += bc_lo * 1000.0
    if bc_hi != 0:
        h_eff[L - 1, :, :] += bc_hi * 1000.0

    u_x = idx[:-1, :, :].ravel()
    v_x = idx[1:, :, :].ravel()
    c_x = np.maximum(np.rint(2.0 * Jx[:-1, :, :].ravel() * SCALE).astype(np.int64), 1)
    u_y = idx.ravel()
    v_y = np.roll(idx, -1, axis=1).ravel()
    c_y = np.maximum(np.rint(2.0 * Jy.ravel() * SCALE).astype(np.int64), 1)
    u_z = idx.ravel()
    v_z = np.roll(idx, -1, axis=2).ravel()
    c_z = np.maximum(np.rint(2.0 * Jz.ravel() * SCALE).astype(np.int64), 1)

    if bc_lo == 0 and bc_hi == 0:
        # Periodic along x too for bulk magnetization H_coex determination
        u_xp = idx[-1, :, :].ravel()
        v_xp = idx[0, :, :].ravel()
        c_xp = np.maximum(np.rint(2.0 * Jx[-1, :, :].ravel() * SCALE).astype(np.int64), 1)
        u_b = np.concatenate([u_x, v_x, u_xp, v_xp, u_y, v_y, u_z, v_z])
        v_b = np.concatenate([v_x, u_x, v_xp, u_xp, v_y, u_y, v_z, u_z])
        c_b = np.concatenate([c_x, c_x, c_xp, c_xp, c_y, c_y, c_z, c_z])
        E_J = np.sum(Jx) + np.sum(Jy) + np.sum(Jz)
    else:
        u_b = np.concatenate([u_x, v_x, u_y, v_y, u_z, v_z])
        v_b = np.concatenate([v_x, u_x, v_y, u_y, v_z, u_z])
        c_b = np.concatenate([c_x, c_x, c_y, c_y, c_z, c_z])
        E_J = np.sum(Jx[:-1, :, :]) + np.sum(Jy) + np.sum(Jz)

    hf = h_eff.ravel()
    pm = hf > 0
    nm = hf < 0
    u_s = np.full(int(np.sum(pm)), SRC, dtype=np.int32)
    v_s = np.where(pm)[0].astype(np.int32)
    c_s = np.rint(2.0 * hf[pm] * SCALE).astype(np.int64)
    u_t = np.where(nm)[0].astype(np.int32)
    v_t = np.full(int(np.sum(nm)), SNK, dtype=np.int32)
    c_t = np.rint(-2.0 * hf[nm] * SCALE).astype(np.int64)

    rows = np.concatenate([u_b, u_s, u_t])
    cols = np.concatenate([v_b, v_s, v_t])
    caps = np.concatenate([c_b, c_s, c_t])
    graph = csr_matrix((caps, (rows, cols)), shape=(N + 2, N + 2))
    res = maximum_flow(graph, SRC, SNK)
    E = float(-E_J - np.sum(np.abs(h_eff)) + res.flow_value / SCALE)
    if not return_mag:
        return E

    # Recover ground-state spin assignment via residual BFS from SRC
    # Residual capacity = graph - res.flow (only positive residual edges)
    resid = (graph - res.flow).tocsr()
    visited = np.zeros(N + 2, dtype=np.bool_)
    queue = [SRC]
    visited[SRC] = True
    indptr = resid.indptr
    indices = resid.indices
    data = resid.data
    head = 0
    while head < len(queue):
        u = queue[head]
        head += 1
        for p in range(indptr[u], indptr[u + 1]):
            if data[p] > 0:
                v = indices[p]
                if not visited[v]:
                    visited[v] = True
                    queue.append(v)
    # Sites reachable from SRC have s_i = +1, others -1
    n_plus = int(np.sum(visited[:N]))
    mag = (2.0 * n_plus - N) / N
    return E, mag


def make_disorder(L, kind, param, rng):
    """Generate unit-variance random field hu, normalized bonds (Jx, Jy, Jz), and exact V_c."""
    Jx = np.ones((L, L, L), dtype=np.float64)
    Jy = np.ones((L, L, L), dtype=np.float64)
    Jz = np.ones((L, L, L), dtype=np.float64)
    V_c = 1.0

    if kind == "iid":
        hu = rng.standard_normal((L, L, L))
    elif kind in ("gauss", "exp"):
        white = rng.standard_normal((L, L, L))
        freqs = 2.0 * np.pi * np.fft.fftfreq(L)
        kx, ky, kz = np.meshgrid(freqs, freqs, freqs, indexing="ij")
        k2 = kx * kx + ky * ky + kz * kz
        xi = float(param)
        if kind == "gauss":
            Pk = np.exp(-0.5 * (xi * xi) * k2)
        else:
            Pk = 1.0 / ((1.0 + (xi * xi) * k2) ** 2)
        Pk = Pk * ((L ** 3) / np.sum(Pk))
        V_c = float(Pk[0, 0, 0])
        hu = np.fft.ifftn(np.fft.fftn(white) * np.sqrt(Pk)).real
    elif kind == "rb":
        hu = rng.standard_normal((L, L, L))
        sigJ = float(param)
        Jx = np.maximum(0.05, 1.0 + sigJ * rng.standard_normal((L, L, L)))
        Jy = np.maximum(0.05, 1.0 + sigJ * rng.standard_normal((L, L, L)))
        Jz = np.maximum(0.05, 1.0 + sigJ * rng.standard_normal((L, L, L)))
        mJ = (Jx.mean() + Jy.mean() + Jz.mean()) / 3.0
        Jx /= mJ; Jy /= mJ; Jz /= mJ
    elif kind == "skew":
        g1 = float(param)
        kk = 4.0 / (g1 * g1)
        hu = (rng.gamma(kk, 1.0, size=(L, L, L)) - kk) / np.sqrt(kk)
    elif kind == "rb_corr":
        sigJ, rho_hJ = float(param[0]), float(param[1])
        hu = rng.standard_normal((L, L, L))
        srem = np.sqrt(max(1.0 - rho_hJ * rho_hJ, 0.0))
        zx = rho_hJ * (hu + np.roll(hu, -1, 0)) / np.sqrt(2.0) + srem * rng.standard_normal((L, L, L))
        zy = rho_hJ * (hu + np.roll(hu, -1, 1)) / np.sqrt(2.0) + srem * rng.standard_normal((L, L, L))
        zz = rho_hJ * (hu + np.roll(hu, -1, 2)) / np.sqrt(2.0) + srem * rng.standard_normal((L, L, L))
        Jx = np.maximum(0.05, 1.0 + sigJ * zx)
        Jy = np.maximum(0.05, 1.0 + sigJ * zy)
        Jz = np.maximum(0.05, 1.0 + sigJ * zz)
        mJ = (Jx.mean() + Jy.mean() + Jz.mean()) / 3.0
        Jx /= mJ; Jy /= mJ; Jz /= mJ
    else:
        raise ValueError(kind)
    return hu, Jx, Jy, Jz, V_c


def _worker_dw_sample(args):
    L, h_val, kind, param, H_shift, seed = args
    rng = np.random.default_rng(seed)
    hu, Jx, Jy, Jz, V_c = make_disorder(L, kind, param, rng)
    hf = h_val * hu + H_shift
    epp = solve_rfim_gs_maxflow(L, hf, Jx, Jy, Jz, +1, +1)
    emm = solve_rfim_gs_maxflow(L, hf, Jx, Jy, Jz, -1, -1)
    epm = solve_rfim_gs_maxflow(L, hf, Jx, Jy, Jz, +1, -1)
    emp = solve_rfim_gs_maxflow(L, hf, Jx, Jy, Jz, -1, +1)
    dE = 0.5 * (epm + emp) - 0.5 * (epp + emm)
    return dE / (L ** THETA_3D), V_c


def _worker_mag_sample(args):
    L, h_val, kind, param, H_grid, seed = args
    rng = np.random.default_rng(seed)
    hu, Jx, Jy, Jz, _ = make_disorder(L, kind, param, rng)
    mags = np.empty(len(H_grid), dtype=np.float64)
    for i, H in enumerate(H_grid):
        _, mags[i] = solve_rfim_gs_maxflow(L, h_val * hu + H, Jx, Jy, Jz, 0, 0, return_mag=True)
    return mags


def find_H_coex(pool, L, h_ref, kind, param, n_samp, seed0):
    """Find coexistence field H_coex where <m(H)> = 0 for asymmetric disorder."""
    H_grid = np.linspace(-0.08, 0.08, 9)
    tasks = [(L, h_ref, kind, param, H_grid, seed0 + k) for k in range(n_samp)]
    res = np.array(list(pool.map(_worker_mag_sample, tasks)))
    m_mean = res.mean(axis=0)
    # Linear interpolation of zero crossing
    for i in range(len(H_grid) - 1):
        if m_mean[i] * m_mean[i + 1] <= 0 and m_mean[i] != m_mean[i + 1]:
            return float(H_grid[i] + (H_grid[i + 1] - H_grid[i]) * (-m_mean[i]) / (m_mean[i + 1] - m_mean[i]))
    return 0.0


def eval_crossing(pool, label, L1, L2, h_grid, kind, param, n1, n2, seed_base, find_H=False, h_ref_H=2.2):
    H_coex = 0.0
    if find_H:
        H_coex = find_H_coex(pool, L1, h_ref_H, kind, param, min(n1, 120), seed_base + 900000)

    def run_L(L, ns, s_off):
        tasks = []
        for ih, hv in enumerate(h_grid):
            for k in range(ns):
                tasks.append((L, float(hv), kind, param, H_coex, s_off + ih * 10000 + k))
        out = list(pool.map(_worker_dw_sample, tasks))
        vals = np.array([o[0] for o in out], dtype=np.float64).reshape(len(h_grid), ns)
        vc = float(out[0][1])
        return vals, vc

    m1, vc1 = run_L(L1, n1, seed_base)
    m2, vc2 = run_L(L2, n2, seed_base + 500000)

    def get_x(y1, y2):
        d = y1 - y2
        for i in range(len(h_grid) - 1):
            if d[i] * d[i + 1] <= 0 and d[i] != d[i + 1]:
                return float(h_grid[i] + (h_grid[i + 1] - h_grid[i]) * d[i] / (d[i] - d[i + 1]))
        return np.nan

    x0 = get_x(m1.mean(1), m2.mean(1))
    rng_b = np.random.default_rng(20260101 + seed_base)
    xs = []
    for _ in range(1000):
        i1 = rng_b.integers(0, n1, size=n1)
        i2 = rng_b.integers(0, n2, size=n2)
        v = get_x(m1[:, i1].mean(1), m2[:, i2].mean(1))
        if not np.isnan(v):
            xs.append(v)
    se = float(np.std(xs, ddof=1))
    Rc = x0 * (vc2 ** (1.0 / 3.0))
    Rc_se = se * (vc2 ** (1.0 / 3.0))
    print(f"  {label:34s} | L=({L1:2d},{L2:2d}) | Vc={vc2:6.2f} | H_coex={H_coex:+.4f} | "
          f"h_c={x0:.4f}±{se:.4f} | R_c={Rc:.4f}±{Rc_se:.4f}")
    return {
        "label": label, "kind": kind, "param": param, "L1": L1, "L2": L2,
        "V_c_L1": vc1, "V_c_L2": vc2, "H_coex": H_coex,
        "h_grid": [float(x) for x in h_grid],
        "h_c": x0, "h_c_se": se, "R_c": Rc, "R_c_se": Rc_se,
        "n1": n1, "n2": n2, "seed_base": seed_base,
    }, m1, m2


def main():
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        # (key, label, L1, L2, h_grid, kind, param, n1, n2, seed_base, find_H, h_ref_H)
        ("iid_14_18",    "i.i.d. Gaussian (cubic)",          14, 18, [2.10, 2.20, 2.30, 2.40, 2.50], "iid",     0.0,         160, 120, 100000, False, 0.0),
        ("iid_10_14",    "i.i.d. Gaussian (10,14 base)",     10, 14, [2.10, 2.20, 2.30, 2.40, 2.50], "iid",     0.0,         200, 160, 110000, False, 0.0),
        ("gauss_075",    "Gaussian corr xi=0.75",            16, 20, [1.20, 1.30, 1.40, 1.50, 1.60], "gauss",   0.75,        120, 100, 200000, False, 0.0),
        ("gauss_125",    "Gaussian corr xi=1.25",            16, 20, [0.72, 0.78, 0.84, 0.90, 0.96], "gauss",   1.25,        140, 120, 300000, False, 0.0),
        ("gauss_200",    "Gaussian corr xi=2.00",            20, 24, [0.46, 0.51, 0.56, 0.61, 0.66], "gauss",   2.00,        120,  90, 400000, False, 0.0),
        ("exp_100",      "Exponential (3D OU) xi=1.00",      18, 22, [0.74, 0.80, 0.86, 0.92, 0.98], "exp",     1.00,        140, 110, 500000, False, 0.0),
        ("rb_03",        "Random bonds sigJ/J=0.3",          14, 18, [1.95, 2.05, 2.15, 2.25, 2.35], "rb",      0.30,        160, 120, 600000, False, 0.0),
        ("rb_05",        "Random bonds sigJ/J=0.5",          14, 18, [1.95, 2.05, 2.15, 2.25, 2.35], "rb",      0.50,        160, 120, 610000, False, 0.0),
        ("rb_08",        "Random bonds sigJ/J=0.8",          14, 18, [1.85, 1.95, 2.05, 2.15, 2.25], "rb",      0.80,        160, 120, 620000, False, 0.0),
        ("skew_05",      "Gamma skewed gamma1=0.5",          10, 14, [2.10, 2.20, 2.30, 2.40, 2.50], "skew",    0.50,        200, 160, 700000, True,  2.30),
        ("skew_10",      "Gamma skewed gamma1=1.0",          10, 14, [2.10, 2.20, 2.30, 2.40, 2.50], "skew",    1.00,        200, 160, 710000, True,  2.30),
        ("skew_15",      "Gamma skewed gamma1=1.5",          10, 14, [2.15, 2.25, 2.35, 2.45, 2.55], "skew",    1.50,        200, 160, 720000, True,  2.35),
        ("rbcorr_m06",   "Cross-corr sigJ=0.4 rho=-0.6",     10, 14, [1.95, 2.05, 2.15, 2.25, 2.35], "rb_corr", [0.4, -0.6], 200, 160, 800000, True,  2.15),
        ("rbcorr_00",    "Cross-corr sigJ=0.4 rho=0.0",      10, 14, [1.95, 2.05, 2.15, 2.25, 2.35], "rb_corr", [0.4,  0.0], 200, 160, 810000, False, 2.15),
        ("rbcorr_p06",   "Cross-corr sigJ=0.4 rho=+0.6",     10, 14, [1.95, 2.05, 2.15, 2.25, 2.35], "rb_corr", [0.4, +0.6], 200, 160, 820000, True,  2.15),
    ]

    summary = []
    npz_data = {}
    print("=== Running T=0 3D RFIM Max-Flow Production Suite (L <= 24, 32 workers) ===")
    with ProcessPoolExecutor(max_workers=32) as pool:
        for key, label, L1, L2, hg, kind, param, n1, n2, sbase, fH, hrH in specs:
            rec, m1, m2 = eval_crossing(pool, label, L1, L2, hg, kind, param, n1, n2, sbase, fH, hrH)
            rec["key"] = key
            summary.append(rec)
            npz_data[f"{key}_h_grid"] = np.array(hg, dtype=np.float64)
            npz_data[f"{key}_m1"] = m1
            npz_data[f"{key}_m2"] = m2
            npz_data[f"{key}_meta"] = np.array([L1, L2, rec["V_c_L2"], rec["H_coex"]], dtype=np.float64)

    np.savez_compressed(OUT_DIR / "rfim_T0_L24.npz", **npz_data)
    with open(OUT_DIR / "rfim_T0_L24.json", "w") as f:
        json.dump({"theta_3d": THETA_3D, "results": summary, "runtime_s": time.time() - t0}, f, indent=2)
    print(f"Saved {OUT_DIR / 'rfim_T0_L24.npz'} and .json in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
