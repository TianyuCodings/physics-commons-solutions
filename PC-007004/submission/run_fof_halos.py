#!/usr/bin/env python3
"""
Real 3D Friends-of-Friends (FOF) halo bias sweep at strictly fixed nbar = 1.5e-4 h^3/Mpc^3
across 8 independent 3D FastPM N-body realizations (L = 300 Mpc/h, 144^3 particles).
Compares:
  - fof_DM_1.5e-4:   Random DM subsample (b ~ 1.0)
  - fof_LoM_1.5e-4:  Random subsample of all FOF halos >= 6 particles (lower mass, lower b)
  - fof_HiM_1.5e-4:  Top-mass FOF halos (strictly same nbar = 1.5e-4, higher b!)
for BOTH ZOBOV/VIDE and Spherical(-0.5) void finders and ALL THREE tensors (M, K, 1-c/a).
"""
import os
os.environ["OMP_NUM_THREADS"] = "2"
os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["NUMBA_NUM_THREADS"] = "2"

import time
from multiprocessing import Pool
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from run_fastpm_ofat_suite import run_fastpm, measure_Pk_bias, find_voids


def worker_fof(seed):
    L, Np1d = 300.0, 144
    pos_dm, _ = run_fastpm(L, Np1d=Np1d, Ng=144, n_steps=12, a_ini=0.05, seed=seed)
    l_link = 0.20 * (L / Np1d)
    tree = cKDTree(pos_dm, boxsize=L)
    pairs = tree.query_pairs(r=l_link, output_type='ndarray')
    N = len(pos_dm)
    adj = csr_matrix((np.ones(len(pairs), dtype=np.int8), (pairs[:, 0], pairs[:, 1])), shape=(N, N))
    n_comp, labels = connected_components(adj, directed=False)
    counts = np.bincount(labels)
    good = np.where(counts >= 6)[0]
    is_good_pt = counts[labels] >= 6
    idx_pts = np.where(is_good_pt)[0]
    remap = np.full(n_comp, -1, dtype=np.int32)
    remap[good] = np.arange(len(good))
    hid = remap[labels[idx_pts]]
    anchor = np.zeros((len(good), 3))
    anchor[hid] = pos_dm[idx_pts]
    rel = pos_dm[idx_pts] - anchor[hid]
    rel -= L * np.round(rel / L)
    com = np.zeros((len(good), 3))
    for c in range(3):
        np.add.at(com[:, c], hid, rel[:, c])
    h_mass = counts[good]
    com = (anchor + com / h_mass[:, None]) % L
    order = np.argsort(h_mass)[::-1]
    com, h_mass = com[order], h_mass[order]

    rng = np.random.default_rng(seed + 8888)
    nbar = 1.5e-4
    N_h = int(round(nbar * L**3))  # 4050 halos in 300^3
    assert len(com) >= 2 * N_h, f"len(com)={len(com)} < 2*N_h={2*N_h}"
    res = {}
    for lbl, pts in [
        ("fof_DM_1.5e-4",  pos_dm[rng.choice(len(pos_dm), size=N_h, replace=False)]),
        ("fof_LoM_1.5e-4", com[rng.choice(len(com), size=N_h, replace=False)]),
        ("fof_HiM_1.5e-4", com[:N_h]),
    ]:
        ks, Pt, Pm, b_lin = measure_Pk_bias(pts, pos_dm, L, Ng=128)
        zob, sph, _ = find_voids(pts, L, sph_thresholds=(-0.5,))
        res[lbl] = (zob, sph[-0.5], ks, Pt, Pm, b_lin, nbar)
    return res


if __name__ == "__main__":
    t0 = time.time()
    with Pool(8) as pool:
        outs = pool.map(worker_fof, range(4000, 4008))
    save_fof = {}
    for lbl in ["fof_DM_1.5e-4", "fof_LoM_1.5e-4", "fof_HiM_1.5e-4"]:
        zob = np.vstack([o[lbl][0] for o in outs if len(o[lbl][0]) > 0])
        sph = np.vstack([o[lbl][1] for o in outs if len(o[lbl][1]) > 0])
        b_m = float(np.mean([o[lbl][5] for o in outs]))
        b_e = float(np.std([o[lbl][5] for o in outs]) / np.sqrt(len(outs)))
        ks = outs[0][lbl][2]
        Pt = np.mean([o[lbl][3] for o in outs], axis=0)
        Pm = np.mean([o[lbl][4] for o in outs], axis=0)
        save_fof[f"{lbl}__zob"] = zob
        save_fof[f"{lbl}__sph5"] = sph
        save_fof[f"{lbl}__ks"] = ks
        save_fof[f"{lbl}__Pt"] = Pt
        save_fof[f"{lbl}__Pm"] = Pm
        save_fof[f"{lbl}__meta"] = np.array([1.5e-4, b_m, b_e, len(outs)])
        print(f"  {lbl:15s}: b={b_m:.3f}+/-{b_e:.3f} | ZOB Nv={len(zob):4d} medR={np.median(zob[:,1]):5.2f} <eM>={zob[:,2].mean():.4f} <eK>={zob[:,3].mean():.4f} Sig={np.sqrt(np.mean(zob[:,5]**2)):.4f} | "
              f"SPH5 Nv={len(sph):3d} medR={np.median(sph[:,1]):5.2f} <eM>={sph[:,2].mean():.4f} <eK>={sph[:,3].mean():.4f} Sig={np.sqrt(np.mean(sph[:,5]**2)):.4f}")
    np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ofat_fof_halos.npz"), **save_fof)
    print(f"Saved ofat_fof_halos.npz in {time.time()-t0:.1f}s")
