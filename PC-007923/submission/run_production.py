#!/usr/bin/env python3
"""
Production simulation and rigidity-analysis script for PC-007923:
"Isostatic contact criteria in broadly polydisperse shear-thickening suspensions"

Produces and reproduces all per-run CSV records in data/runs_2d.csv and data/runs_3d.csv.

Usage examples:
  # Reproduce a single run (e.g., to spot-check any row of runs_2d.csv / runs_3d.csv):
  python3 run_production.py --single --dim 3 --dist pl_lam4_a0.5 --phi 0.658 --mu 0.5 --N 380 --kn 8000 --seed 101 --role jam_ensemble

  # Reproduce the full 2D or 3D production datasets (uses numba if installed, else pure numpy/scipy):
  python3 run_production.py --reproduce-csv data/runs_2d.csv --workers 10 --out runs_2d_repro.csv
  python3 run_production.py --reproduce-csv data/runs_3d.csv --workers 10 --out runs_3d_repro.csv
"""
import os
os.environ.setdefault('OMP_NUM_THREADS', '1')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
os.environ.setdefault('MKL_NUM_THREADS', '1')

import argparse
import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from rigidity import (
    make_radii_2d, make_radii_3d, dist_stats,
    analyze_snapshot_2d, analyze_snapshot_3d,
    order_psi6_2d, order_Q6_3d,
)
from lfdem import LFDEM2D, LFDEM3D, HAS_NUMBA


FIELDS_2D = [
    'run_id', 'dim', 'dist', 'N', 'phi', 'mu', 'k_n', 'sigma_tilde', 'k_n_over_sigma',
    'seed', 'role', 'lam', 'pdi', 'skew', 'a_sauter',
    'init_max_ov', 'dt_max', 'steps', 'strain_reached', 'arrested',
    'eta_r', 'max_ov', 'n_snaps', 'n_sp_snaps', 'order_loc', 'order_glob', 'wall_s',
    'N_bb', 'N_rig', 'Z_z2', 'nm_z2', 'Zc_z2', 'Ci_2', 'fl_2', 'ss_2',
    'Zc_rig', 'sp2', 'f_rig_all', 'f_rig_in_bb', 'f_nonrig_in_bb',
    'f_comp_subsaut', 'Zc_nonrig_eff',
    'Zc_z2_cond_sp', 'Ci_2_cond_sp', 'fl_2_cond_sp', 'ss_2_cond_sp', 'f_nonrig_cond_sp',
    'f_bb', 'v_bb', 'p_bb_large', 'p_bb_sub', 'fmSS', 'fmLS', 'fmLL',
]

FIELDS_3D = [
    'run_id', 'dim', 'dist', 'N', 'phi', 'mu', 'k_n', 'sigma_tilde', 'k_n_over_sigma',
    'seed', 'role', 'lam', 'pdi', 'skew', 'a_sauter',
    'init_max_ov', 'dt_max', 'steps', 'strain_reached', 'arrested',
    'eta_r', 'max_ov', 'n_snaps', 'n_sp_snaps', 'order_loc', 'order_glob', 'wall_s',
    'N_bb', 'N_rig', 'Z_z2', 'nm_z2', 'Zc1', 'Zc2', 'CiCC', 'CiIso', 'ssCC', 'flCC',
    'fh2', 'fh2_stick', 'fh2_slid', 'fh2_chain',
    'p_z2_large', 'p_bb_large', 'p_z3_large', 'p_bb_sub', 'p_z3_sub', 'frac_hinges_below_saut',
    'Z1Rg', 'br', 'spC', 'spIso',
    'Zc1_cond_sp', 'CiCC_cond_sp', 'fh2_cond_sp', 'ssCC_cond_sp',
    'f_bb', 'v_bb', 'fmSS', 'fmLS', 'fmLL',
]


def _safe_mean(vals):
    v = [x for x in vals if x is not None and not np.isnan(x)]
    return float(np.mean(v)) if v else float('nan')


def run_single_simulation(job, use_numba=True):
    """Execute one 2D or 3D Backward-Euler LF-DEM trajectory from an overlap-free
    FIRE initial packing and return a flat dict of all observables.

    job = (dim, dist, phi, mu, N, k_n, seed, role, max_steps, gamma_max)

    Identical arrest criterion across ALL runs:
      dot_gamma < 1.0e-3 (eta_r = sigma_tilde / dot_gamma > 25,000) sustained
      for 150 consecutive time steps.
    """
    dim, dist, phi, mu, N, k_n, seed, role, max_steps, gamma_max = job
    sigma_tilde = 25.0
    k_t = 0.7 * k_n
    t0 = time.time()

    if dim == 2:
        rad = make_radii_2d(dist, N, seed=seed)
        sim = LFDEM2D(rad, phi=phi, mu=mu, sigma_tilde=sigma_tilde,
                      k_n=k_n, k_t=k_t, seed=seed + 1000, use_numba=use_numba)
    else:
        rad = make_radii_3d(dist, N, seed=seed)
        sim = LFDEM3D(rad, phi=phi, mu=mu, sigma_tilde=sigma_tilde,
                      k_n=k_n, k_t=k_t, seed=seed + 1000, use_numba=use_numba)

    dstat = dist_stats(rad, dim)
    if k_n >= 6000.0:
        dt_max = 1.5e-3 if ('_8_' in dist or '_6_' in dist or 'lam8' in dist or ('_4_fs' in dist and dim == 3)) else 2.0e-3
    else:
        dt_max = 3.5e-3
    dgam_step = 5.0e-4
    dt = 3.0e-4
    dg_arr_thresh = 1.0e-3
    hold_steps = 150

    low_cnt = 0
    arrested = False
    snaps = []
    dgs = []
    ovs = []
    last_snap_g = -1.0
    snap_interval = 0.20 if dim == 2 else 0.30
    transient_g = 0.35

    dg = 0.0
    st = 0
    for st in range(1, max_steps + 1):
        dg = sim.step(dt)
        dt = min(dt_max, max(2.0e-5, dgam_step / max(abs(dg), 1.0e-3)))
        if dg < dg_arr_thresh:
            low_cnt += 1
            if low_cnt >= hold_steps:
                arrested = True
                an = (analyze_snapshot_2d(sim.pos, sim.rad, sim.L, sim.gamma_shift, mu, sim.last_contacts, do_svd=True)
                      if dim == 2 else
                      analyze_snapshot_3d(sim.pos, sim.rad, sim.L, sim.gamma_shift, mu, sim.last_contacts, do_svd=True))
                snaps = [an]
                dgs = [dg]
                ovs = [sim.last_max_ov]
                break
        else:
            low_cnt = 0

        if role != 'jam_ensemble' and sim.gamma >= transient_g and (sim.gamma - last_snap_g >= snap_interval):
            last_snap_g = sim.gamma
            an = (analyze_snapshot_2d(sim.pos, sim.rad, sim.L, sim.gamma_shift, mu, sim.last_contacts, do_svd=True)
                  if dim == 2 else
                  analyze_snapshot_3d(sim.pos, sim.rad, sim.L, sim.gamma_shift, mu, sim.last_contacts, do_svd=True))
            snaps.append(an)
            dgs.append(dg)
            ovs.append(sim.last_max_ov)

        if sim.gamma >= gamma_max:
            break

    if not snaps:
        an = (analyze_snapshot_2d(sim.pos, sim.rad, sim.L, sim.gamma_shift, mu, sim.last_contacts, do_svd=True)
              if dim == 2 else
              analyze_snapshot_3d(sim.pos, sim.rad, sim.L, sim.gamma_shift, mu, sim.last_contacts, do_svd=True))
        snaps.append(an)
        dgs.append(dg)
        ovs.append(sim.last_max_ov)

    row = {}
    for k in snaps[0]:
        row[k] = _safe_mean([s[k] for s in snaps])

    if dim == 2:
        sp_snaps = [s for s in snaps if s['sp2'] > 0.5]
        row['n_sp_snaps'] = len(sp_snaps)
        row['Zc_z2_cond_sp'] = _safe_mean([s['Zc_z2'] for s in sp_snaps])
        row['Ci_2_cond_sp'] = _safe_mean([s['Ci_2'] for s in sp_snaps])
        row['fl_2_cond_sp'] = _safe_mean([s['fl_2'] for s in sp_snaps])
        row['ss_2_cond_sp'] = _safe_mean([s['ss_2'] for s in sp_snaps])
        row['f_nonrig_cond_sp'] = _safe_mean([s['f_nonrig_in_bb'] for s in sp_snaps])
        p6_loc, p6_glob = order_psi6_2d(sim.pos, sim.rad, sim.L, sim.gamma_shift)
        row['order_loc'] = p6_loc
        row['order_glob'] = p6_glob
    else:
        sp_snaps = [s for s in snaps if s['spC'] > 0.5]
        row['n_sp_snaps'] = len(sp_snaps)
        row['Zc1_cond_sp'] = _safe_mean([s['Zc1'] for s in sp_snaps])
        row['CiCC_cond_sp'] = _safe_mean([s['CiCC'] for s in sp_snaps])
        row['fh2_cond_sp'] = _safe_mean([s['fh2'] for s in sp_snaps])
        row['ssCC_cond_sp'] = _safe_mean([s['ssCC'] for s in sp_snaps])
        row['order_loc'] = float('nan')
        row['order_glob'] = order_Q6_3d(sim.pos, sim.rad, sim.L, sim.gamma_shift)

    mean_dg = float(np.mean(dgs))
    run_id = f"{dim}d_{dist}_mu{mu:g}_ks{int(round(k_n/sigma_tilde))}_N{N}_phi{phi:.4f}_s{seed}_{role}"
    row.update({
        'run_id': run_id, 'dim': dim, 'dist': dist, 'N': N, 'phi': phi,
        'mu': mu, 'k_n': k_n, 'sigma_tilde': sigma_tilde,
        'k_n_over_sigma': k_n / sigma_tilde, 'seed': seed, 'role': role,
        'lam': dstat['lam'], 'pdi': dstat['pdi'], 'skew': dstat['skew'], 'a_sauter': dstat['a_sauter'],
        'init_max_ov': float(sim.init_max_ov), 'dt_max': dt_max,
        'steps': st, 'strain_reached': float(sim.gamma), 'arrested': int(arrested),
        'eta_r': float(sigma_tilde / max(mean_dg, 1e-12)),
        'max_ov': float(np.mean(ovs)), 'n_snaps': len(snaps),
        'wall_s': float(time.time() - t0),
    })
    return row


def append_rows_csv(path, rows, fields):
    exists = os.path.exists(path) and os.path.getsize(path) > 0
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, 'a', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if not exists:
            w.writeheader()
        for r in rows:
            out = {}
            for k in fields:
                v = r.get(k, '')
                if isinstance(v, float) and np.isnan(v):
                    out[k] = 'nan'
                elif isinstance(v, float):
                    out[k] = f"{v:.6g}"
                else:
                    out[k] = v
            w.writerow(out)


def jobs_from_csv(ref_csv):
    """Extract exact job list from a reference runs_{2,3}d.csv file for exact reproduction."""
    jobs = []
    with open(ref_csv, 'r', newline='') as f:
        for r in csv.DictReader(f):
            dim = int(r['dim'])
            role = r['role']
            if role == 'jam_ensemble':
                max_steps = 6000 if dim == 2 else 5200
                gamma_max = 2.0 if dim == 2 else 1.8
            elif role == 'finite_size_jam':
                max_steps = 5000 if dim == 2 else 4800
                gamma_max = 1.8 if dim == 2 else 1.6
            elif role == 'finite_size_rig':
                max_steps = 3600
                gamma_max = 1.2
            else:
                max_steps = 4200 if dim == 2 else 2800
                gamma_max = 1.3 if dim == 2 else 1.1
            jobs.append((dim, r['dist'], float(r['phi']), float(r['mu']),
                         int(r['N']), float(r['k_n']), int(r['seed']),
                         role, max_steps, gamma_max))
    return jobs


def run_batch(jobs, csv_path, dim, max_workers=10, label='batch'):
    fields = FIELDS_2D if dim == 2 else FIELDS_3D
    if HAS_NUMBA:
        if dim == 2:
            LFDEM2D(make_radii_2d('bidi_1.4', 20, 0), 0.78, use_numba=True).step(1e-4)
        else:
            LFDEM3D(make_radii_3d('bidi_1.4', 20, 0), 0.55, use_numba=True).step(1e-4)

    done_ids = set()
    if os.path.exists(csv_path) and os.path.getsize(csv_path) > 0:
        with open(csv_path, 'r', newline='') as f:
            for r in csv.DictReader(f):
                done_ids.add(r['run_id'])

    todo = []
    for j in jobs:
        d, dist, phi, mu, N, k_n, seed, role, _, _ = j
        rid = f"{d}d_{dist}_mu{mu:g}_ks{int(round(k_n/25.0))}_N{N}_phi{phi:.4f}_s{seed}_{role}"
        if rid not in done_ids:
            todo.append(j)

    print(f"[{label}] {len(todo)} jobs to run ({len(jobs)-len(todo)} already in {csv_path})", flush=True)
    if not todo:
        return
    t0 = time.time()
    buf = []
    done = 0
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(run_single_simulation, j) for j in todo]
        for fut in as_completed(futs):
            buf.append(fut.result())
            done += 1
            if len(buf) >= 10 or done == len(todo):
                append_rows_csv(csv_path, buf, fields)
                buf = []
                print(f"  [{label}] {done}/{len(todo)} saved ({time.time()-t0:.1f}s)", flush=True)


def main():
    ap = argparse.ArgumentParser(description='PC-007923 LF-DEM + Rigidity Production Runner')
    ap.add_argument('--single', action='store_true', help='Run a single trajectory and print JSON')
    ap.add_argument('--dim', type=int, default=2, choices=(2, 3))
    ap.add_argument('--dist', type=str, default='bidi_1.4')
    ap.add_argument('--phi', type=float, default=0.824)
    ap.add_argument('--mu', type=float, default=0.5)
    ap.add_argument('--N', type=int, default=450)
    ap.add_argument('--kn', type=float, default=2000.0)
    ap.add_argument('--seed', type=int, default=101)
    ap.add_argument('--role', type=str, default='jam_ensemble')
    ap.add_argument('--max-steps', type=int, default=5500)
    ap.add_argument('--gamma-max', type=float, default=1.8)
    ap.add_argument('--no-numba', action='store_true', help='Force pure-NumPy/SciPy Cholesky solver')
    ap.add_argument('--reproduce-csv', type=str, default='', help='Reproduce all runs listed in a reference CSV')
    ap.add_argument('--out', type=str, default='', help='Output CSV path for batch reproduction')
    ap.add_argument('--workers', type=int, default=10)
    args = ap.parse_args()

    if args.single:
        job = (args.dim, args.dist, args.phi, args.mu, args.N, args.kn,
               args.seed, args.role, args.max_steps, args.gamma_max)
        res = run_single_simulation(job, use_numba=not args.no_numba)
        print(json.dumps(res, indent=2))
    elif args.reproduce_csv:
        jobs = jobs_from_csv(args.reproduce_csv)
        dim = jobs[0][0]
        out_path = args.out or (args.reproduce_csv + '.reproduced.csv')
        run_batch(jobs, out_path, dim=dim, max_workers=args.workers, label=f'repro-{dim}d')
    else:
        ap.print_help()


if __name__ == '__main__':
    main()
