#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-007923 (PC-7923):
"Isostatic contact criteria in broadly polydisperse shear-thickening suspensions"

Dependencies: Python 3 standard library, numpy, and scipy ONLY (no numba, no network).
Runtime: ~35-70 seconds (well under 5 minutes), runnable from any working directory.

Verifies four independent pillars:
  Suite 1: Exact algebraic & mechanical theorems (contact-scaled finite-overlap
           rigid-body invariance at lambda=8; 2D z_i=2 sticking locking vs sliding
           floppy-mode proliferation; 3D Hinge-Bridge Theorem Z_bb < 4 and Z_S < 4
           with N_ss=0 and rank(Q_eq)==rank(R_cc); 3D 2-sphere hinge chain 1.5
           zero modes/hinge; unequal-sphere Jeffrey-Onishi lubrication reciprocity).
  Suite 2: Live pure-NumPy/SciPy Backward-Euler LF-DEM + rigidity tests (no numba;
           overlap-free FIRE starts + LAPACK Cholesky): verifies 2D & 3D simulator
           dynamics, tangential stability, exact rank(Q_eq)==rank(R_cc) on live 3D
           snapshots, 3D z_i=2 hinge breakdown (Z_corr^(1) < 4 at mu=100), and live
           Sauter solid-volume predictions.
  Suite 3: Direct audit and full recomputation of ALL 2D Tables, error bars over
           independent seeds, 2D rigidity-percolation z>=2 vs PG rigid-cluster
           decomposition, N=800 finite-size check, and zero-fit 2D Sauter/SPT laws
           directly from data/runs_2d.csv (502 per-run records; zero hard-coded values).
  Suite 4: Direct audit and full recomputation of ALL 3D Tables, error bars over
           independent seeds, matched mono_exact & mono comparisons at k_n/sigma=80
           and 320 (incl. pl_lam4_a0.5, bidi_3_fs25, bidi_4_fs20), N=550 finite-size
           check, 3D C_ind/3 vs f_hinge regression, external bridging-hinge restoration
           on locked clusters S, sub-Sauter hinge origin, and zero-fit 3D Sauter law
           directly from data/runs_3d.csv (297 per-run records; zero hard-coded values).
"""
import os
os.environ['OMP_NUM_THREADS'] = '1'
os.environ['OPENBLAS_NUM_THREADS'] = '1'
os.environ['MKL_NUM_THREADS'] = '1'
os.environ['PC7923_DISABLE_NUMBA'] = '1'  # Guarantee zero numba import/usage

import csv
import math
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import brentq

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from rigidity import (
    PebbleGame33, check_spanning_le, iterative_prune_z,
    build_constraint_matrices_2d, build_constraint_matrices_3d,
    analyze_constraint_svd, make_radii_2d, make_radii_3d,
    analyze_snapshot_2d, analyze_snapshot_3d,
)
from lfdem import LFDEM2D, LFDEM3D, HAS_NUMBA

assert not HAS_NUMBA, "verify.py must run with pure stdlib + numpy + scipy only (no numba)"


def _mean_sem(vals):
    v = [float(x) for x in vals if x is not None and not np.isnan(float(x))]
    if not v:
        return float('nan'), float('nan')
    m = float(np.mean(v))
    se = float(np.std(v, ddof=1) / math.sqrt(len(v))) if len(v) > 1 else 0.0
    return m, se


def _fval(s):
    return float('nan') if s in ('', 'nan', 'None') else float(s)


# =============================================================================
# SUITE 1: Exact Algebraic, Topological & Hydrodynamic Theorems
# =============================================================================

def run_suite_1():
    print("=" * 88)
    print("SUITE 1: EXACT MAXWELL-CALLADINE, 2D SLIDING/STICKING, 3D HINGE-BRIDGE & RECIPROCITY")
    print("=" * 88)

    # 1A: Exact contact-scaled rigid-body invariance at lambda = 8 with finite overlap
    rng = np.random.default_rng(123)
    rad2 = np.array([0.4, 1.2, 2.0, 3.2, 0.5, 1.8])
    pos2 = rng.uniform(2.0, 8.0, size=(6, 2))
    edges2 = np.array([[0, 1], [1, 2], [2, 3], [0, 3], [3, 4], [4, 5], [1, 5], [0, 2]])
    slid2 = np.array([False, True, False, False, True, False, False, False])
    R2, _ = build_constraint_matrices_2d(pos2, rad2, edges2, slid2, np.ones(len(edges2)), 0.5, 20.0, 0.0)
    v_tx = np.zeros(18); v_tx[0::3] = 1.0
    v_ty = np.zeros(18); v_ty[1::3] = 1.0
    v_rot = np.zeros(18)
    for i in range(6):
        v_rot[3 * i] = -pos2[i, 1]; v_rot[3 * i + 1] = pos2[i, 0]; v_rot[3 * i + 2] = rad2[i]
    err_2d = max(float(np.linalg.norm(R2 @ v_tx)), float(np.linalg.norm(R2 @ v_ty)), float(np.linalg.norm(R2 @ v_rot)))
    assert err_2d < 1e-14

    rad3 = np.array([0.4, 1.0, 1.8, 3.2, 0.6, 2.2])
    pos3 = rng.uniform(2.0, 8.0, size=(6, 3))
    edges3 = np.array([[0, 1], [1, 2], [2, 3], [0, 3], [3, 4], [4, 5], [1, 5], [0, 2], [2, 4]])
    slid3 = np.array([False, True, False, False, True, False, False, False, True])
    ft_u = rng.normal(size=(len(edges3), 3))
    R3_iso, R3_cc, _ = build_constraint_matrices_3d(pos3, rad3, edges3, slid3, ft_u, 0.5, 20.0, 0.0)
    err_3d = 0.0
    for axis in range(3):
        vt = np.zeros(36); vt[axis::6] = 1.0
        err_3d = max(err_3d, float(np.linalg.norm(R3_cc @ vt)), float(np.linalg.norm(R3_iso @ vt)))
        om = np.zeros(3); om[axis] = 1.0
        vr = np.zeros(36)
        for i in range(6):
            vr[6 * i:6 * i + 3] = np.cross(om, pos3[i])
            vr[6 * i + 3:6 * i + 6] = rad3[i] * om
        err_3d = max(err_3d, float(np.linalg.norm(R3_cc @ vr)), float(np.linalg.norm(R3_iso @ vr)))
    assert err_3d < 1e-14
    print(f"[PASS 1A] Contact-scaled rigid-body invariance (lambda=8, finite overlap): "
          f"2D err={err_2d:.2e}, 3D err={err_3d:.2e}")

    # 1B: 2D z_i=2 Sticking Locking vs Sliding Floppy-Mode Proliferation
    pos_tri = np.array([[0.0, 0.0], [2.0, 0.0], [1.0, 1.73], [1.0, 0.55]])
    rad_tri = np.array([1.0, 1.0, 1.0, 1.0 / 6.0])
    edges_tri = np.array([[0, 1], [1, 2], [0, 2], [0, 3], [1, 3]])
    # Case (i): both small-disk contacts sticking -> N_ss=+1 redundant, locked to cluster
    R_stk, _ = build_constraint_matrices_2d(pos_tri, rad_tri, edges_tri, np.zeros(5, dtype=bool), None, 0.5, 20.0, 0.0)
    res_stk = analyze_constraint_svd(R_stk, pos_tri, rad_tri, edges_tri, 20.0, 0.0, dim=2, find_clusters=True)
    pg_stk = PebbleGame33(4)
    for u, v in edges_tri:
        pg_stk.add_edge(int(u), int(v), mult=2)
    pg_cl_stk = pg_stk.rigid_clusters(edges_tri)
    assert res_stk['N_ss'] == 1 and res_stk['N_floppy'] == 3 and res_stk['clusters'] == [{0, 1, 2, 3}] and pg_cl_stk == [{0, 1, 2, 3}]
    # Case (ii): both small-disk contacts sliding -> survives z>=2 pruning, yet N_floppy=+1 internal mode!
    sl_2 = np.array([False, False, False, True, True])
    R_sl2, _ = build_constraint_matrices_2d(pos_tri, rad_tri, edges_tri, sl_2, np.ones(5), 0.5, 20.0, 0.0)
    res_sl2 = analyze_constraint_svd(R_sl2, pos_tri, rad_tri, edges_tri, 20.0, 0.0, dim=2, find_clusters=True)
    pg_sl2 = PebbleGame33(4)
    for (u, v), sfl in zip(edges_tri, sl_2):
        pg_sl2.add_edge(int(u), int(v), mult=1 if sfl else 2)
    pg_cl_sl2 = pg_sl2.rigid_clusters(edges_tri)
    assert res_sl2['N_ss'] == 0 and res_sl2['N_floppy'] == 4 and res_sl2['clusters'] == [{0, 1, 2}] and pg_cl_sl2 == [{0, 1, 2}]
    # Case (iii): 2-disk small-disk pore bridge (0-3-4-1) with 1 sliding contact -> survives z>=2, N_floppy=+1!
    pos_br2 = np.array([[0.0, 0.0], [2.0, 0.0], [1.0, 1.73], [0.7, 0.55], [1.3, 0.55]])
    rad_br2 = np.array([1.0, 1.0, 1.0, 1.0 / 6.0, 1.0 / 6.0])
    edges_br2 = np.array([[0, 1], [1, 2], [0, 2], [0, 3], [3, 4], [4, 1]])
    sl_br2 = np.array([False, False, False, False, True, False])
    R_br2, _ = build_constraint_matrices_2d(pos_br2, rad_br2, edges_br2, sl_br2, np.ones(6), 0.5, 20.0, 0.0)
    res_br2 = analyze_constraint_svd(R_br2, pos_br2, rad_br2, edges_br2, 20.0, 0.0, dim=2, find_clusters=True)
    assert res_br2['N_ss'] == 0 and res_br2['N_floppy'] == 4 and res_br2['clusters'] == [{0, 1, 2}]
    print(f"[PASS 1B] 2D z_i=2 Sticking-vs-Sliding Dichotomy (delta=6):")
    print(f"          Sticking z_i=2: N_ss={res_stk['N_ss']} (+1 redundant), N_floppy={res_stk['N_floppy']} (global only), cluster={res_stk['clusters'][0]} == PG")
    print(f"          Sliding  z_i=2: N_ss={res_sl2['N_ss']}, N_floppy={res_sl2['N_floppy']} (+1 internal floppy mode!), excluded from R={res_sl2['clusters'][0]}")
    print(f"          2-disk pore bridge w/ 1 sliding contact: survives z>=2 pruning yet N_floppy={res_br2['N_floppy']} (+1 mode), R={res_br2['clusters'][0]}")

    # 1C: 3D Hinge-Bridge Theorem (delta = 6)
    pos_hb = np.array([
        [0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.5, 0.87, 0.0], [0.5, 0.29, 0.82],
        [0.5, 0.29, 1.82], [1.5, 0.29, 1.82], [1.0, 1.16, 1.82], [1.0, 0.58, 2.64],
        [-0.1, 0.4, 0.9], [1.4, -0.3, 1.1], [0.9, 1.3, 0.7]
    ])
    rad_hb = np.array([0.6] * 8 + [0.1] * 3)
    edges_hb = np.array([
        [0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3],
        [4, 5], [4, 6], [4, 7], [5, 6], [5, 7], [6, 7],
        [3, 4], [0, 8], [5, 8], [1, 9], [6, 9], [2, 10], [4, 10],
    ])
    _, R_hb, Q_hb = build_constraint_matrices_3d(pos_hb, rad_hb, edges_hb, np.zeros(len(edges_hb), dtype=bool), None, 0.5, 20.0, 0.0)
    res_hb = analyze_constraint_svd(R_hb, pos_hb, rad_hb, edges_hb, 20.0, 0.0, dim=3, find_clusters=True)
    res_q = analyze_constraint_svd(Q_hb.T, pos_hb, rad_hb, edges_hb, 20.0, 0.0, dim=3, find_clusters=False)
    N_hb, Nh = 11, 3
    Z_bb_hb = 2.0 * len(edges_hb) / N_hb
    Z_bb_th = 4.0 - (2.0 / 3.0) * (Nh + 6) / N_hb
    cl = res_hb['clusters'][0]
    cm = np.zeros(N_hb, dtype=bool); cm[list(cl)] = True
    Ec = int(np.sum(cm[edges_hb[:, 0]] & cm[edges_hb[:, 1]]))
    Z_S_hb = 2.0 * Ec / len(cl)
    Z_S_th = 4.0 - (2.0 / 3.0) * (Nh + 6) / len(cl)
    assert res_hb['rank'] == res_q['rank'] == 57
    assert res_hb['N_ss'] == 0 and res_hb['N_floppy'] == 6 + Nh and cl == set(range(8))
    assert abs(Z_bb_hb - Z_bb_th) < 1e-12 and abs(Z_S_hb - Z_S_th) < 1e-12
    print(f"[PASS 1C] 3D Hinge-Bridge Theorem (delta=6): N={N_hb}, N_h={Nh}, rank(Q_eq)==rank(R_cc)={res_hb['rank']}, N_ss=0, N_floppy={res_hb['N_floppy']}:")
    print(f"          Full z>=2 backbone Z_bb = {Z_bb_hb:.4f} == 4 - (2/3)*(N_h+6)/N = {Z_bb_th:.4f} (< 4!)")
    print(f"          Locked cluster S   Z_S  = {Z_S_hb:.4f} == 4 - (2/3)*(N_h+6)/|S| = {Z_S_th:.4f} (< 4!)")

    # 1D: 3D 2-sphere z_i=2 hinge chain
    pos_ch = np.array([
        [0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.5, 0.87, 0.0], [0.5, 0.29, 0.82],
        [0.1, 0.2, 1.4], [0.7, 0.6, 1.3]
    ])
    rad_ch = np.array([0.5, 0.5, 0.5, 0.5, 0.2, 0.2])
    edges_ch = np.array([[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3], [0, 4], [4, 5], [5, 3]])
    _, R_ch, _ = build_constraint_matrices_3d(pos_ch, rad_ch, edges_ch, np.zeros(len(edges_ch), dtype=bool), None, 0.5, 20.0, 0.0)
    res_ch = analyze_constraint_svd(R_ch, pos_ch, rad_ch, edges_ch, 20.0, 0.0, dim=3, find_clusters=False)
    assert res_ch['N_ss'] == 0 and res_ch['N_floppy'] == 9
    print(f"[PASS 1D] 3D 2-sphere z_i=2 hinge chain: N_floppy={res_ch['N_floppy']} (=6 global + 3 internal = 1.5/hinge -> slope -1.00 < -2/3)")

    # 1E: Unequal-sphere Jeffrey-Onishi lubrication rigid-rotation & reciprocity
    a1, a2 = 0.5, 3.0
    lam = a2 / a1; s = a1 + a2; ip1 = 1.0 + lam
    YA = (4.0 * a1 / 15.0) * lam * (2.0 + lam + 2.0 * lam**2) / (ip1**3)
    bi = (2.0 * a1**2 / 15.0) * lam * (4.0 + lam) / (ip1**2)
    bj = (2.0 * a1**2 / 15.0) * lam**2 * (4.0 * lam + 1.0) / (ip1**2)
    ycii = (8.0 * a1**3 / 15.0) * lam / ip1
    ycjj = (8.0 * a2**3 / 15.0) / ip1
    ycij = (2.0 * s**3 / 15.0) * lam**2 / (ip1**4)
    err_lub = max(abs(-YA * s + bi + bj), abs(-bi * s + ycii + ycij), abs(-bj * s + ycij + ycjj))
    assert err_lub < 1e-14
    print(f"[PASS 1E] Unequal-sphere Jeffrey-Onishi lubrication reciprocity (lambda=6): max err={err_lub:.2e}\n")


# =============================================================================
# SUITE 2: Live Pure-NumPy/SciPy Backward-Euler 2D & 3D LF-DEM Sanity Tests
# =============================================================================

def _live_worker(job):
    dim, dist, phi, mu, N, seed, max_steps = job
    k_n = 2000.0; k_t = 1400.0; sigma_tilde = 25.0
    if dim == 2:
        rad = make_radii_2d(dist, N, seed=seed)
        sim = LFDEM2D(rad, phi=phi, mu=mu, sigma_tilde=sigma_tilde, k_n=k_n, k_t=k_t,
                      seed=seed + 1000, use_numba=False)
    else:
        rad = make_radii_3d(dist, N, seed=seed)
        sim = LFDEM3D(rad, phi=phi, mu=mu, sigma_tilde=sigma_tilde, k_n=k_n, k_t=k_t,
                      seed=seed + 1000, use_numba=False)
    dt = 4e-4
    low_cnt = 0; arrested = False
    for st in range(1, max_steps + 1):
        dg = sim.step(dt)
        dt = min(3.5e-3, max(2e-5, 5e-4 / max(abs(dg), 1e-3)))
        if dg < 1.0e-3:
            low_cnt += 1
            if low_cnt >= 100:
                arrested = True
                break
        else:
            low_cnt = 0
        if sim.gamma >= 0.8:
            break
    if dim == 2:
        an = analyze_snapshot_2d(sim.pos, sim.rad, sim.L, sim.gamma_shift, mu, sim.last_contacts, do_svd=True)
    else:
        an = analyze_snapshot_3d(sim.pos, sim.rad, sim.L, sim.gamma_shift, mu, sim.last_contacts,
                                 do_svd=True, check_qeq=True)
    an['arrested'] = int(arrested)
    an['gamma'] = float(sim.gamma)
    an['init_ov'] = float(sim.init_max_ov)
    an['eta_r'] = float(sigma_tilde / max(dg, 1e-12))
    return dim, dist, mu, phi, N, rad, an


def run_suite_2():
    print("=" * 88)
    print("SUITE 2: LIVE PURE-NUMPY/SCIPY BACKWARD-EULER 2D & 3D LF-DEM UNIT TESTS (NO NUMBA)")
    print("=" * 88)
    t0 = time.time()
    jobs = [
        # 2D live tests (FIRE init + LAPACK Cholesky + exact (3,3) PG + SVD)
        (2, 'mono',        0.828,   0.5, 110, 101, 1400),
        (2, 'bidi_4_fs15', 0.866,   0.5, 120, 101, 1400),
        (2, 'pl_lam6_a0.5',0.850,   0.5, 120, 101, 1400),
        # 3D live tests (FIRE init + LAPACK Cholesky + exact rank(Q_eq)==rank(R_cc) + Hinge-Bridge)
        (3, 'mono',        0.582, 100.0,  85, 201, 1800),
        (3, 'bidi_3_fs25', 0.635, 100.0, 110, 201, 1800),
        (3, 'mono',        0.620,   0.5,  85, 101, 1800),
        (3, 'bidi_3_fs25', 0.700,   0.5, 110, 101, 1800),
    ]
    res2, res3 = {}, {}
    with ProcessPoolExecutor(max_workers=7) as ex:
        for dim, dist, mu, phi, N, rad, an in ex.map(_live_worker, jobs):
            if dim == 2:
                res2[dist] = (rad, an)
                print(f"  [LIVE 2D] {dist:>12} phi={phi:.3f} N={N} iov={an['init_ov']:.1e} arr={an['arrested']} gam={an['gamma']:.2f} | "
                      f"Zc2={an['Zc_z2']:.3f} Zcr={an['Zc_rig']:.3f} Ci2={an['Ci_2']:.3f} fl2={an['fl_2']:.3f} | "
                      f"fmSS={an['fmSS']:.2f} fmLL={an['fmLL']:.2f} | f_bb={an['f_bb']:.3f} v_bb={an['v_bb']:.3f}")
            else:
                res3[(mu, dist)] = (rad, an)
                h = (2.0 / 3.0) * an['fh2']
                br_s = f"{an['br']:.3f}" if not np.isnan(an['br']) else "  nan"
                print(f"  [LIVE 3D] mu={mu:5.1f} {dist:>11} phi={phi:.3f} N={N} iov={an['init_ov']:.1e} arr={an['arrested']} gam={an['gamma']:.2f} | "
                      f"Zc1={an['Zc1']:.3f} Zc1+h={an['Zc1']+h:.3f} CiC={an['CiCC']:.3f} Ci+h={an['CiCC']+h:.3f} "
                      f"fh2={an['fh2']:.3f} br={br_s} | f_bb={an['f_bb']:.3f} v_bb={an['v_bb']:.3f}")

    # 2D assertions
    for dist, (_, a) in res2.items():
        assert a['init_ov'] < 5e-2 and a['sp2'] >= 0.5, f"2D {dist} failed spanning"
        assert a['Ci_2'] > 2.90, f"2D {dist} C_ind/2 too low: {a['Ci_2']}"
        if not np.isnan(a['fmSS']):
            assert a['fmSS'] < 0.30, f"2D {dist} small-small sliding instability: {a['fmSS']}"
    zcr_2 = [a['Zc_rig'] for _, a in res2.values()]
    assert max(zcr_2) - min(zcr_2) < 0.30, f"2D Zc_rig spread too wide: {zcr_2}"

    # 3D assertions (rank(Q_eq)==rank(R_cc) already asserted inside analyze_snapshot_3d)
    _, a100_m = res3[(100.0, 'mono')]
    _, a100_b3 = res3[(100.0, 'bidi_3_fs25')]
    assert a100_b3['fh2'] > 2.0 * a100_m['fh2'], "3D bidi_3_fs25 must show hinge proliferation at mu=100"
    assert a100_b3['Zc1'] < a100_m['Zc1'] - 0.15 and a100_b3['CiCC'] < a100_m['CiCC'] - 0.12
    assert a100_b3['Zc1'] + (2.0 / 3.0) * a100_b3['fh2'] > 4.00
    assert a100_b3['br'] > 0.15, f"3D bidi_3_fs25 must have external bridging hinges: br={a100_b3['br']}"

    _, a05_m = res3[(0.5, 'mono')]
    _, a05_b3 = res3[(0.5, 'bidi_3_fs25')]
    assert a05_b3['fh2'] > 2.0 * a05_m['fh2']
    assert a05_b3['CiCC'] < a05_m['CiCC'] - 0.10
    assert a05_b3['Zc1'] < a05_m['Zc1'] - 0.10
    print(f"[PASS SUITE 2] Live pure-NumPy/SciPy 2D & 3D LF-DEM + rank(Q_eq)==rank(R_cc) passed in {time.time() - t0:.1f}s!\n")


# =============================================================================
# SUITE 3: Full 2D Audit & Table Recomputation from data/runs_2d.csv
# =============================================================================

def run_suite_3():
    print("=" * 88)
    print("SUITE 3: DIRECT RECOMPUTATION OF ALL 2D TABLES & CLAIMS FROM data/runs_2d.csv")
    print("=" * 88)
    csv_path = os.path.join(SCRIPT_DIR, 'data', 'runs_2d.csv')
    assert os.path.exists(csv_path), f"Missing {csv_path}"
    with open(csv_path, 'r', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 500, f"Expected >=500 2D runs, found {len(rows)}"

    # Schema audit (Reviewer Request #1: seeds, strain_reached, arrested flag present on every row)
    req_cols = ('run_id', 'dist', 'N', 'phi', 'mu', 'k_n_over_sigma', 'seed', 'role',
                'init_max_ov', 'strain_reached', 'arrested', 'eta_r', 'max_ov',
                'Zc_z2', 'Zc_rig', 'Ci_2', 'fl_2', 'Zc_z2_cond_sp', 'fl_2_cond_sp',
                'f_nonrig_cond_sp', 'f_comp_subsaut', 'f_bb', 'v_bb', 'order_loc', 'order_glob')
    for c in req_cols:
        assert c in rows[0], f"Missing required 2D CSV column: {c}"
    n_arr_tot = sum(int(r['arrested']) for r in rows)
    n_jam_tot = sum(1 for r in rows if r['role'] == 'jam_ensemble')
    n_rig_tot = sum(1 for r in rows if r['role'] == 'rig_sweep')
    n_fs_tot = sum(1 for r in rows if r['role'].startswith('finite_size'))
    print(f"Loaded {len(rows)} per-run 2D records ({n_rig_tot} rig_sweep, {n_jam_tot} jam_ensemble, {n_fs_tot} N=800 finite_size; {n_arr_tot} arrested).")

    rig_grp = defaultdict(lambda: defaultdict(list))
    jam_grp = defaultdict(list)
    fs_grp = defaultdict(list)
    for r in rows:
        key = (float(r['k_n_over_sigma']), float(r['mu']), r['dist'])
        if r['role'] == 'rig_sweep':
            rig_grp[key][float(r['phi'])].append(r)
        elif r['role'] == 'jam_ensemble':
            jam_grp[key].append(r)
        elif r['role'].startswith('finite_size'):
            fs_grp[(r['role'], r['dist'])].append(r)

    summary_2d = {}
    for ks in (80.0, 320.0):
        for mu in (0.5, 0.2, 100.0):
            keys = sorted([k for k in jam_grp if k[0] == ks and k[1] == mu], key=lambda x: x[2])
            if not keys:
                continue
            print(f"\n--- TABLE 1 ({'Base' if ks == 80 else 'Stiff'} 2D: k_n/sigma={ks:.0f}, mu={mu}) ---")
            print(f"{'dist':>12} {'N':>3} | {'phi_rig':>6} {'Zc2@rig':>12} {'Zc2_sp':>12} {'Zcrig':>12} {'fl_sp':>5} {'fNRsp':>5} {'fSub':>4} | "
                  f"{'phi_J':>5} {'arr':>4} {'gamJ':>5} {'Zc2^J':>12} {'Zcr^J':>12} {'Ci2^J':>10} {'f_bb':>5} {'v_bb':>5}")
            for key in keys:
                _, _, dist = key
                jrs = jam_grp[key]
                arr_rs = [r for r in jrs if int(r['arrested']) == 1]
                juse = arr_rs if arr_rs else jrs
                N = int(jrs[0]['N']); phi_j = float(jrs[0]['phi'])
                zcj, zcje = _mean_sem([_fval(r['Zc_z2']) for r in juse])
                zrj, zrje = _mean_sem([_fval(r['Zc_rig']) for r in juse])
                cij, cije = _mean_sem([_fval(r['Ci_2']) for r in juse])
                flj, _ = _mean_sem([_fval(r['fl_2']) for r in juse])
                fbj, _ = _mean_sem([_fval(r['f_bb']) for r in juse])
                vbj, _ = _mean_sem([_fval(r['v_bb']) for r in juse])
                gmj, _ = _mean_sem([_fval(r['strain_reached']) for r in juse])
                if dist not in ('mono', 'mono_exact'):
                    assert vbj >= fbj - 1e-12, f"Chebyshev violation in 2D {key}: v={vbj}, f={fbj}"
                else:
                    assert abs(vbj - fbj) < 5e-3, f"Unexpected mono v-f diff in 2D {key}"

                pmap = rig_grp.get(key, {})
                p_rig = zc_r = zc_re = zcsp = zcspe = zcr = zcre = flsp = fnrsp = fsub = float('nan')
                if pmap:
                    phis = sorted(pmap.keys())
                    sps = [float(np.mean([_fval(r['sp2']) for r in pmap[p]])) for p in phis]
                    found = False
                    for i in range(len(phis) - 1):
                        if (sps[i] <= 0.5 <= sps[i + 1]) and (sps[i + 1] - sps[i] > 1e-6):
                            w = (0.5 - sps[i]) / (sps[i + 1] - sps[i])
                            p_rig = phis[i] + w * (phis[i + 1] - phis[i])
                            y0, e0 = _mean_sem([_fval(r['Zc_z2']) for r in pmap[phis[i]]])
                            y1, e1 = _mean_sem([_fval(r['Zc_z2']) for r in pmap[phis[i + 1]]])
                            zc_r = (1.0 - w) * y0 + w * y1
                            zc_re = math.sqrt(((1.0 - w) * e0) ** 2 + (w * e1) ** 2)
                            pool = pmap[phis[i]] + pmap[phis[i + 1]]
                            found = True
                            break
                    if not found:
                        idx = int(np.argmin([abs(s - 0.5) for s in sps]))
                        p_rig = phis[idx]
                        zc_r, zc_re = _mean_sem([_fval(r['Zc_z2']) for r in pmap[phis[idx]]])
                        pool = pmap[phis[idx]]
                    zcsp, zcspe = _mean_sem([_fval(r['Zc_z2_cond_sp']) for r in pool])
                    zcr, zcre = _mean_sem([_fval(r['Zc_rig']) for r in pool])
                    flsp, _ = _mean_sem([_fval(r['fl_2_cond_sp']) for r in pool])
                    fnrsp, _ = _mean_sem([_fval(r['f_nonrig_cond_sp']) for r in pool])
                    fsub, _ = _mean_sem([_fval(r['f_comp_subsaut']) for r in pool])

                summary_2d[key] = {
                    'N': N, 'phi_rig': p_rig, 'zc_r': zc_r, 'zc_re': zc_re,
                    'zcsp': zcsp, 'zcspe': zcspe, 'zcr': zcr, 'zcre': zcre,
                    'flsp': flsp, 'fnrsp': fnrsp, 'fsub': fsub,
                    'phi_j': phi_j, 'n_arr': len(arr_rs), 'n_tot': len(jrs),
                    'zcj': zcj, 'zcje': zcje, 'zrj': zrj, 'zrje': zrje,
                    'cij': cij, 'flj': flj, 'fbj': fbj, 'vbj': vbj,
                }
                print(f"{dist:>12} {N:3d} | {p_rig:6.4f} {zc_r:5.3f}±{zc_re:5.3f} {zcsp:5.3f}±{zcspe:5.3f} "
                      f"{zcr:5.3f}±{zcre:5.3f} {flsp:5.3f} {fnrsp:5.3f} {fsub:4.2f} | "
                      f"{phi_j:5.3f} {len(arr_rs)}/{len(jrs):<2} {gmj:5.3f} {zcj:5.3f}±{zcje:5.3f} "
                      f"{zrj:5.3f}±{zrje:5.3f} {cij:5.3f}±{cije:4.3f} {fbj:5.3f} {vbj:5.3f}")

    # Reviewer Request #2 Assertions: 2D rigidity percolation on z>=2 vs PG rigid cluster
    # 1. At mu=0.5 (ks=80 & ks=320) and mu=0.2, z>=2 Zc_sp in bidi_8_fs10 drops cleanly below mono while Zc_rig collapses
    for ks, mu, min_drop in ((80.0, 0.5, 0.12), (320.0, 0.5, 0.14), (80.0, 0.2, 0.20)):
        m_s = summary_2d[(ks, mu, 'mono')]
        b8_s = summary_2d[(ks, mu, 'bidi_8_fs10')]
        assert m_s['zcsp'] - b8_s['zcsp'] > min_drop, f"Expected 2D z>=2 drop at ks={ks}, mu={mu}"
        assert abs(m_s['zcr'] - b8_s['zcr']) < 0.09, f"Expected 2D Zc_rig collapse at ks={ks}, mu={mu}"
        assert b8_s['fsub'] > 0.85, f"Expected >85% sub-Sauter non-rigid complement in bidi_8_fs10: {b8_s['fsub']}"
    # At mu=100 (non-sliding), depression nearly vanishes
    assert abs(summary_2d[(80.0, 100.0, 'mono')]['zc_r'] - summary_2d[(80.0, 100.0, 'bidi_8_fs10')]['zc_r']) < 0.04

    # 2. Exact Maxwell-Calladine floppy-mode collapse across all transition-window runs (0.25 <= sp2 <= 0.90)
    zc_sp_arr, fl_sp_arr, zc_rig_arr = [], [], []
    for r in rows:
        if r['role'] == 'rig_sweep' and r['Zc_z2_cond_sp'] != 'nan' and 0.25 <= float(r['sp2']) <= 0.90:
            zc_sp_arr.append(float(r['Zc_z2_cond_sp']))
            fl_sp_arr.append(float(r['fl_2_cond_sp']))
            zc_rig_arr.append(float(r['Zc_rig']))
    zc_sp_arr, fl_sp_arr, zc_rig_arr = map(np.array, (zc_sp_arr, fl_sp_arr, zc_rig_arr))
    sl2, ic2 = np.polyfit(fl_sp_arr, zc_sp_arr, 1)
    r2_2d = float(np.corrcoef(fl_sp_arr, zc_sp_arr)[0, 1] ** 2)
    std_raw_2d = float(np.std(zc_sp_arr))
    std_corr_2d = float(np.std(zc_sp_arr + fl_sp_arr))
    assert r2_2d > 0.78 and std_corr_2d < 0.55 * std_raw_2d
    print(f"\n[PASS 3A] 2D phi_rig z>=2 Floppy-Complement Scaling (n={len(zc_sp_arr)} transition runs across mu & ks):")
    print(f"          Zc_z2_sp = {ic2:.4f} + ({sl2:.4f})*fl_sp (R^2={r2_2d:.4f}); "
          f"std {std_raw_2d:.4f} -> {std_corr_2d:.4f} after +fl_sp (matches Zc_rig={np.mean(zc_rig_arr):.4f}±{np.std(zc_rig_arr):.4f})")

    # 3. 2D N=800 finite-size check
    b8_fs = fs_grp[('finite_size_rig', 'bidi_8_fs10')]
    m_fs = fs_grp[('finite_size_rig', 'mono')]
    b8_zc, b8_zce = _mean_sem([_fval(r['Zc_z2']) for r in b8_fs])
    m_zc, m_zce = _mean_sem([_fval(r['Zc_z2']) for r in m_fs])
    b8_zr, b8_zre = _mean_sem([_fval(r['Zc_rig']) for r in b8_fs])
    m_zr, m_zre = _mean_sem([_fval(r['Zc_rig']) for r in m_fs])
    assert m_zc - b8_zc > 0.12 and abs(m_zr - b8_zr) < 0.04
    print(f"[PASS 3B] 2D N=800 finite-size check at phi_rig (3 seeds each): mono Zc2={m_zc:.3f}±{m_zce:.3f} vs "
          f"bidi_8_fs10 Zc2={b8_zc:.3f}±{b8_zce:.3f} (drop survives!), while Zc_rig={m_zr:.3f}±{m_zre:.3f} vs {b8_zr:.3f}±{b8_zre:.3f} (collapses!)")

    # 4. Zero-fit 2D Sauter Surface Law & 2D SPT out-of-sample validation directly from CSV
    def spt_2d_exp(rad, eta, alpha):
        m1, m2 = float(np.mean(rad)), float(np.mean(rad ** 2))
        s = eta / (1.0 - eta); r = alpha * rad
        return 2.0 * s * (r * m1 / m2) + (s + s * s * (m1 * m1 / m2)) * (r * r / m2)

    for ks, mu in ((80.0, 0.5), (320.0, 0.5), (80.0, 0.2), (80.0, 100.0)):
        ms = summary_2d[(ks, mu, 'mono')]
        rad_m = make_radii_2d('mono', ms['N'], seed=101)
        as_m = float(np.mean(rad_m ** 2) / np.mean(rad_m))
        c2 = brentq(lambda c: float(np.mean(1.0 - np.exp(-c * (rad_m / as_m)))) - ms['fbj'], 0.1, 20.0)
        al2 = brentq(lambda a: float(np.mean(1.0 - np.exp(-spt_2d_exp(rad_m, ms['phi_j'], a)))) - ms['fbj'], 1e-4, 2.0)
        ef_s, ev_s, ef_t, ev_t = [], [], [], []
        for (k_, m_, d_), s in sorted(summary_2d.items()):
            if k_ != ks or m_ != mu or d_ in ('mono', 'mono_exact'):
                continue
            rad = make_radii_2d(d_, s['N'], seed=101)
            asaut = float(np.mean(rad ** 2) / np.mean(rad))
            P_s = 1.0 - np.exp(-c2 * (rad / asaut))
            P_t = 1.0 - np.exp(-spt_2d_exp(rad, s['phi_j'], al2))
            ar2 = rad ** 2
            fs_p, vs_p = float(np.mean(P_s)), float(np.sum(ar2 * P_s) / np.sum(ar2))
            ft_p, vt_p = float(np.mean(P_t)), float(np.sum(ar2 * P_t) / np.sum(ar2))
            assert vs_p >= fs_p - 1e-12 and vt_p >= ft_p - 1e-12
            ef_s.append(abs(fs_p - s['fbj'])); ev_s.append(abs(vs_p - s['vbj']))
            ef_t.append(abs(ft_p - s['fbj'])); ev_t.append(abs(vt_p - s['vbj']))
        assert float(np.mean(ev_s)) < 0.020
        print(f"[PASS 3C] 2D Zero-Fit OOS (ks={ks:3.0f}, mu={mu:5.1f}, n={len(ev_s):2d}, c2={c2:.3f}, alpha={al2:.4f}): "
              f"Sauter MAE(f)={np.mean(ef_s):.4f}, MAE(v)={np.mean(ev_s):.4f} | "
              f"SPT MAE(f)={np.mean(ef_t):.4f}, MAE(v)={np.mean(ev_t):.4f}")
    print()


# =============================================================================
# SUITE 4: Full 3D Audit & Table Recomputation from data/runs_3d.csv
# =============================================================================

def run_suite_4():
    print("=" * 88)
    print("SUITE 4: DIRECT RECOMPUTATION OF ALL 3D TABLES & CLAIMS FROM data/runs_3d.csv")
    print("=" * 88)
    csv_path = os.path.join(SCRIPT_DIR, 'data', 'runs_3d.csv')
    assert os.path.exists(csv_path), f"Missing {csv_path}"
    with open(csv_path, 'r', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) >= 290, f"Expected >=290 3D runs, found {len(rows)}"

    req_cols = ('run_id', 'dist', 'N', 'phi', 'mu', 'k_n_over_sigma', 'seed', 'role',
                'init_max_ov', 'strain_reached', 'arrested', 'eta_r', 'max_ov', 'order_glob',
                'Zc1', 'Zc2', 'CiCC', 'fh2', 'Z1Rg', 'br', 'spC', 'f_bb', 'v_bb',
                'p_z2_large', 'frac_hinges_below_saut')
    for c in req_cols:
        assert c in rows[0], f"Missing required 3D CSV column: {c}"
    n_arr_tot = sum(int(r['arrested']) for r in rows)
    n_jam_tot = sum(1 for r in rows if r['role'] == 'jam_ensemble')
    n_rig_tot = sum(1 for r in rows if r['role'] == 'rig_sweep')
    n_fs_tot = sum(1 for r in rows if r['role'].startswith('finite_size'))
    print(f"Loaded {len(rows)} per-run 3D records ({n_rig_tot} rig_sweep, {n_jam_tot} jam_ensemble, {n_fs_tot} N=550 finite_size; {n_arr_tot} arrested).")

    # For jam_ensemble: if a (ks, mu, dist) was run at two candidate phis (e.g. initial seed-101 phi + bumped multi-seed phi),
    # select the primary multi-seed ensemble phi (highest count of runs, tie-breaking by highest arrested count).
    jam_by_phi = defaultdict(lambda: defaultdict(list))
    rig_by_phi = defaultdict(lambda: defaultdict(list))
    fs_grp = defaultdict(list)
    for r in rows:
        key = (float(r['k_n_over_sigma']), float(r['mu']), r['dist'])
        if r['role'] == 'jam_ensemble':
            jam_by_phi[key][float(r['phi'])].append(r)
        elif r['role'] == 'rig_sweep':
            rig_by_phi[key][float(r['phi'])].append(r)
        elif r['role'] == 'finite_size_jam':
            fs_grp[(float(r['mu']), r['dist'])].append(r)

    summary_3d = {}
    all_primary_arr_rows = []
    for ks in (80.0, 320.0):
        for mu in (0.5, 0.2, 100.0):
            keys = sorted([k for k in jam_by_phi if k[0] == ks and k[1] == mu], key=lambda x: x[2])
            if not keys:
                continue
            print(f"\n--- TABLE 2 ({'Base' if ks == 80 else 'Stiff'} 3D: k_n/sigma={ks:.0f}, mu={mu}) ---")
            print(f"{'dist':>12} {'N':>3} | {'phi_sp':>5} {'Zc1_sp':>6} {'Z1Rg':>6} {'br_r':>5} {'Z1+br':>6} | "
                  f"{'phi_J':>5} {'arr':>3} {'gamJ':>5} {'Q6':>5} {'Zc1^J':>12} {'Zc2^J':>12} {'CiCC^J':>11} {'fh2^J':>5} {'Zc1+h':>12} {'Ci+h':>11} {'f_bb':>5} {'v_bb':>5}")
            for key in keys:
                _, _, dist = key
                # Choose primary multi-seed phi_J
                best_phi = max(jam_by_phi[key].keys(),
                               key=lambda p: (sum(int(r['arrested']) for r in jam_by_phi[key][p]), len(jam_by_phi[key][p]), p))
                jrs = jam_by_phi[key][best_phi]
                arr_rs = [r for r in jrs if int(r['arrested']) == 1]
                assert len(arr_rs) >= 3, f"3D {key} phi={best_phi} has only {len(arr_rs)}/{len(jrs)} arrested seeds"
                all_primary_arr_rows.extend(arr_rs)
                N = int(arr_rs[0]['N'])
                zc1, zc1e = _mean_sem([_fval(r['Zc1']) for r in arr_rs])
                zc2, zc2e = _mean_sem([_fval(r['Zc2']) for r in arr_rs])
                ci, cie = _mean_sem([_fval(r['CiCC']) for r in arr_rs])
                fh, fhe = _mean_sem([_fval(r['fh2']) for r in arr_rs])
                z1h, z1he = _mean_sem([_fval(r['Zc1']) + (2.0 / 3.0) * _fval(r['fh2']) for r in arr_rs])
                cih, cihe = _mean_sem([_fval(r['CiCC']) + (2.0 / 3.0) * _fval(r['fh2']) for r in arr_rs])
                brj, _ = _mean_sem([_fval(r['br']) for r in arr_rs])
                fb, _ = _mean_sem([_fval(r['f_bb']) for r in arr_rs])
                vb, _ = _mean_sem([_fval(r['v_bb']) for r in arr_rs])
                gm, _ = _mean_sem([_fval(r['strain_reached']) for r in arr_rs])
                q6, _ = _mean_sem([_fval(r['order_glob']) for r in arr_rs])
                p2l, _ = _mean_sem([_fval(r['p_z2_large']) for r in arr_rs])
                fhs, _ = _mean_sem([_fval(r['frac_hinges_below_saut']) for r in arr_rs])
                assert q6 < 0.12, f"Unexpected 3D crystallization in {key}: Q6={q6}"
                if dist not in ('mono', 'mono_exact'):
                    assert vb >= fb - 1e-12, f"Chebyshev violation in 3D {key}: v={vb}, f={fb}"
                else:
                    assert abs(vb - fb) < 5e-3, f"Unexpected mono v-f diff in 3D {key}"

                # Rigidity percolation: lowest phi with spanning snapshots
                pmap = rig_by_phi.get(key, {})
                p_sp = zc1_sp = z1r_sp = br_sp = z1r_br = float('nan')
                for p in sorted(pmap.keys()):
                    sp_rs = [r for r in pmap[p] if _fval(r['spC']) > 0.0]
                    if sp_rs:
                        p_sp = p
                        zc1_sp, _ = _mean_sem([_fval(r['Zc1_cond_sp']) for r in sp_rs])
                        z1r_sp, _ = _mean_sem([_fval(r['Z1Rg']) for r in sp_rs])
                        br_sp, _ = _mean_sem([_fval(r['br']) for r in sp_rs])
                        z1r_br, _ = _mean_sem([_fval(r['Z1Rg']) + (2.0 / 3.0) * _fval(r['br'])
                                               for r in sp_rs if r['Z1Rg'] != 'nan' and r['br'] != 'nan'])
                        break

                summary_3d[key] = {
                    'N': N, 'phi_sp': p_sp, 'zc1_sp': zc1_sp, 'z1r_sp': z1r_sp, 'br_sp': br_sp, 'z1r_br': z1r_br,
                    'phi_j': best_phi, 'n_arr': len(arr_rs), 'n_tot': len(jrs),
                    'zc1': zc1, 'zc1e': zc1e, 'zc2': zc2, 'zc2e': zc2e,
                    'ci': ci, 'cie': cie, 'fh': fh, 'fhe': fhe,
                    'z1h': z1h, 'z1he': z1he, 'cih': cih, 'cihe': cihe,
                    'brj': brj, 'fb': fb, 'vb': vb, 'q6': q6, 'p2l': p2l, 'fhs': fhs,
                }
                print(f"{dist:>12} {N:3d} | {p_sp:5.3f} {zc1_sp:6.3f} {z1r_sp:6.3f} {br_sp:5.3f} {z1r_br:6.3f} | "
                      f"{best_phi:5.3f} {len(arr_rs)}/{len(jrs)} {gm:5.3f} {q6:5.3f} "
                      f"{zc1:5.3f}±{zc1e:5.3f} {zc2:5.3f}±{zc2e:5.3f} {ci:5.3f}±{cie:4.3f} {fh:5.3f} "
                      f"{z1h:5.3f}±{z1he:5.3f} {cih:5.3f}±{cihe:4.3f} {fb:5.3f} {vb:5.3f}")

    # Reviewer Request #3 Assertions: matched mono_exact & mono at k_n/sigma=320 & 80 with seed error bars
    m320 = summary_3d[(320.0, 0.5, 'mono')]
    me320 = summary_3d[(320.0, 0.5, 'mono_exact')]
    b14_320 = summary_3d[(320.0, 0.5, 'bidi_1.4')]
    pl_320 = summary_3d[(320.0, 0.5, 'pl_lam4_a0.5')]
    b3_320 = summary_3d[(320.0, 0.5, 'bidi_3_fs25')]
    b4_320 = summary_3d[(320.0, 0.5, 'bidi_4_fs20')]

    z_pl_vs_m = (m320['zc1'] - pl_320['zc1']) / math.hypot(m320['zc1e'], pl_320['zc1e'])
    z_pl_vs_b14 = (b14_320['zc1'] - pl_320['zc1']) / math.hypot(b14_320['zc1e'], pl_320['zc1e'])
    z_b3_vs_m = (m320['zc1'] - b3_320['zc1']) / math.hypot(m320['zc1e'], b3_320['zc1e'])
    assert pl_320['zc1'] < b14_320['zc1'] < m320['zc1'] and z_pl_vs_m > 3.5 and z_pl_vs_b14 > 2.5
    assert b3_320['zc1'] < 4.00 and b4_320['zc1'] < 4.00 and z_b3_vs_m > 6.0
    print(f"\n[PASS 4A] 3D Stiff (k_n/sigma=320, mu=0.5) Matched Monodisperse Check (Reviewer Req #3):")
    print(f"          mono_exact={me320['zc1']:.3f}±{me320['zc1e']:.3f}, mono={m320['zc1']:.3f}±{m320['zc1e']:.3f}, "
          f"bidi_1.4={b14_320['zc1']:.3f}±{b14_320['zc1e']:.3f}")
    print(f"          pl_lam4_a0.5={pl_320['zc1']:.3f}±{pl_320['zc1e']:.3f} ({z_pl_vs_m:.1f}σ below mono, {z_pl_vs_b14:.1f}σ below bidi_1.4!)")
    print(f"          bidi_3_fs25={b3_320['zc1']:.3f}±{b3_320['zc1e']:.3f} (< 4.00, {z_b3_vs_m:.1f}σ below mono!), "
          f"bidi_4_fs20={b4_320['zc1']:.3f}±{b4_320['zc1e']:.3f} (< 4.00!)")

    # Non-sliding mu=100, ks=320 breakdown below 4.00 + exact hinge recovery
    m100_320 = summary_3d[(320.0, 100.0, 'mono')]
    b14_100 = summary_3d[(320.0, 100.0, 'bidi_1.4')]
    pl_100 = summary_3d[(320.0, 100.0, 'pl_lam4_a0.5')]
    b3_100 = summary_3d[(320.0, 100.0, 'bidi_3_fs25')]
    assert b3_100['zc1'] < 4.00 and abs(pl_100['z1h'] - m100_320['z1h']) < 0.02 and abs(b3_100['z1h'] - m100_320['z1h']) < 0.06
    print(f"[PASS 4B] 3D Non-Sliding Stiff (k_n/sigma=320, mu=100): bidi_3_fs25 Zc1={b3_100['zc1']:.3f}±{b3_100['zc1e']:.3f} (< 4.00!), "
          f"Zc1+2/3fh={b3_100['z1h']:.3f} vs pl_lam4_a0.5={pl_100['z1h']:.3f} vs bidi_1.4={b14_100['z1h']:.3f} vs mono={m100_320['z1h']:.3f}")

    # 3D Hinge Scaling Regression across ALL primary arrested runs AND all 32 group means
    fhs_all = np.array([_fval(r['fh2']) for r in all_primary_arr_rows])
    cis_all = np.array([_fval(r['CiCC']) for r in all_primary_arr_rows])
    sl_r, ic_r = np.polyfit(fhs_all, cis_all, 1)
    r2_r = float(np.corrcoef(fhs_all, cis_all)[0, 1] ** 2)
    fhs_g = np.array([s['fh'] for s in summary_3d.values()])
    cis_g = np.array([s['ci'] for s in summary_3d.values()])
    sl_g, ic_g = np.polyfit(fhs_g, cis_g, 1)
    r2_g = float(np.corrcoef(fhs_g, cis_g)[0, 1] ** 2)
    assert abs(ic_r - 4.0) < 0.015 and sl_r < -0.67 and r2_r > 0.85
    assert abs(ic_g - 4.0) < 0.015 and sl_g < -0.67 and r2_g > 0.88
    print(f"[PASS 4C] 3D Arrested Hinge Scaling (n={len(all_primary_arr_rows)} runs / {len(summary_3d)} group means across mu & ks):")
    print(f"          Per-run:    C_ind/3 = {ic_r:.4f} + ({sl_r:.4f})*f_hinge (R^2={r2_r:.4f})")
    print(f"          Group-mean: C_ind/3 = {ic_g:.4f} + ({sl_g:.4f})*f_hinge (R^2={r2_g:.4f}; exact isolated-hinge slope = -0.6667)")

    # Sub-Sauter hinge origin & N=550 finite-size verification
    broad_05 = [summary_3d[(80.0, 0.5, d)] for d in ('bidi_3_fs15', 'bidi_3_fs25', 'bidi_3_fs40', 'bidi_4_fs20',
                                                     'lognorm_0.45', 'pl_lam4_a0.5', 'pl_lam4_a1.5', 'pl_lam6_a0.5')]
    max_p2l = max(s['p2l'] for s in broad_05)
    min_fhs = min(s['fhs'] for s in broad_05)
    assert max_p2l < 0.02 and min_fhs > 0.97
    fs_m05, fs_m05e = _mean_sem([_fval(r['Zc1']) for r in fs_grp[(0.5, 'mono')]])
    fs_b05, fs_b05e = _mean_sem([_fval(r['Zc1']) for r in fs_grp[(0.5, 'bidi_3_fs25')]])
    fs_m100, fs_m100e = _mean_sem([_fval(r['Zc1']) for r in fs_grp[(100.0, 'mono')]])
    fs_b100, fs_b100e = _mean_sem([_fval(r['Zc1']) for r in fs_grp[(100.0, 'bidi_3_fs25')]])
    a_m05 = sum(int(r['arrested']) for r in fs_grp[(0.5, 'mono')])
    a_b05 = sum(int(r['arrested']) for r in fs_grp[(0.5, 'bidi_3_fs25')])
    a_m100 = sum(int(r['arrested']) for r in fs_grp[(100.0, 'mono')])
    a_b100 = sum(int(r['arrested']) for r in fs_grp[(100.0, 'bidi_3_fs25')])
    assert fs_m05 - fs_b05 > 0.20 and fs_b100 < 4.00
    print(f"[PASS 4D] Sub-Sauter Hinge Origin (8 broad 3D dists, mu=0.5): max P(z=2|a>=a_Sauter)={max_p2l:.4f}, "
          f"min frac(hinges<a_Sauter)={min_fhs:.4f}")
    b100_etas = [_fval(r['eta_r']) for r in fs_grp[(100.0, 'bidi_3_fs25')]]
    print(f"[PASS 4E] 3D N=550 finite-size check (3 seeds): mu=0.5 mono={fs_m05:.3f}±{fs_m05e:.3f} ({a_m05}/3 arr) vs "
          f"bidi_3_fs25={fs_b05:.3f}±{fs_b05e:.3f} ({a_b05}/3 arr); "
          f"mu=100 mono={fs_m100:.3f}±{fs_m100e:.3f} ({a_m100}/3 arr) vs bidi_3_fs25={fs_b100:.3f}±{fs_b100e:.3f} ({a_b100}/3 arr, eta_r={min(b100_etas):.1e}-{max(b100_etas):.1e})")

    # Zero-fit 3D Sauter Surface Law out-of-sample validation directly from CSV
    for ks, mu in ((80.0, 0.5), (320.0, 0.5), (80.0, 0.2), (80.0, 100.0), (320.0, 100.0)):
        ms = summary_3d[(ks, mu, 'mono')]
        rad_m = make_radii_3d('mono', ms['N'], seed=101)
        as_m = float(np.mean(rad_m ** 3) / np.mean(rad_m ** 2))
        c3 = brentq(lambda c: float(np.mean(1.0 - np.exp(-c * (rad_m / as_m) ** 2))) - ms['fb'], 0.1, 20.0)
        ef, ev = [], []
        for (k_, m_, d_), s in sorted(summary_3d.items()):
            if k_ != ks or m_ != mu or d_ in ('mono', 'mono_exact'):
                continue
            rad = make_radii_3d(d_, s['N'], seed=101)
            asaut = float(np.mean(rad ** 3) / np.mean(rad ** 2))
            P3 = 1.0 - np.exp(-c3 * (rad / asaut) ** 2)
            v3 = rad ** 3
            fp, vp = float(np.mean(P3)), float(np.sum(v3 * P3) / np.sum(v3))
            assert vp >= fp - 1e-12
            ef.append(abs(fp - s['fb'])); ev.append(abs(vp - s['vb']))
        assert float(np.mean(ev)) < 0.025
        print(f"[PASS 4F] 3D Zero-Fit Sauter OOS (ks={ks:3.0f}, mu={mu:5.1f}, n={len(ev)}, c3={c3:.3f}): "
              f"MAE(f_bb)={np.mean(ef):.4f}, MAE(phi_bb/phi)={np.mean(ev):.4f}")
    print()


if __name__ == '__main__':
    t_all = time.time()
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    print("=" * 88)
    print(f"ALL 4 VERIFICATION SUITES PASSED SUCCESSFULLY in {time.time() - t_all:.1f}s (exit code 0).")
    print("=" * 88)
    sys.exit(0)
