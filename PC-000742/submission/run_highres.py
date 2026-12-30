#!/usr/bin/env python3
"""
Production Driver for Archived Homogeneous (exp1_*) and Long-Time Variable-N(z)
Tropopause (exp2b_*) 3D Pseudospectral Rotating Stratified Boussinesq PDE
Simulations (PC-000742).

Imports Boussinesq3D, REGIME_BASE_CFGS, run_homogeneous_simulation, and
run_tropopause_simulation directly from verify.py so that run parameters,
strict cubic dealiasing (3*kmax < N), and diagnostics are guaranteed identical
across all resolutions and time horizons.

Usage:
  # Run everything (10 homogeneous + 3 long-time tropopause):
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 run_highres.py
  # Run only the 3 long-time tropopause simulations:
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 run_highres.py --trop-only
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from verify import run_homogeneous_simulation, run_tropopause_simulation


def _run_job(job):
    kind = job['kind']
    out_path = os.path.join(HERE, job['filename'])
    t0 = time.time()
    if kind == 'hom':
        res = run_homogeneous_simulation(
            regime_key=job['regime'],
            Nx=job['Nx'],
            Nz=job['Nz'],
            dt=job.get('dt'),
            n_samples=job.get('n_samples', 10),
            workers=job.get('workers', 1),
        )
    elif kind == 'trop':
        res = run_tropopause_simulation(
            Nx=job['Nx'],
            Nz=job['Nz'],
            dt=job['dt'],
            T_end=job['T_end'],
            sample_dt=job['sample_dt'],
            windows=job['windows'],
            workers=job.get('workers', 1),
            seed=job.get('seed', 77),
            ts_stride_steps=job.get('ts_stride_steps', 50),
        )
    else:
        raise ValueError(f"Unknown job kind: {kind}")

    with open(out_path, 'w') as fp:
        json.dump(res, fp, indent=2)
    return job['filename'], time.time() - t0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--trop-only', action='store_true',
                        help='Run only the 3 long-time tropopause simulations (exp2b_*).')
    args = parser.parse_args()

    hom_jobs = [
        # Regime A (Catalytic low-Ro) across 48x48x32, 64x64x48, 96x96x48
        dict(kind='hom', regime='A', Nx=48, Nz=32, dt=0.04,   n_samples=10, workers=1, filename='exp1_A_48x48x32.json'),
        dict(kind='hom', regime='A', Nx=64, Nz=48, dt=0.025,  n_samples=10, workers=1, filename='exp1_A_64x64x48.json'),
        dict(kind='hom', regime='A', Nx=96, Nz=48, dt=0.02,   n_samples=10, workers=2, filename='exp1_A_96x96x48.json'),
        # Regime B (Finite-Ro transition) across 48x48x32, 64x64x48, 96x96x48
        dict(kind='hom', regime='B', Nx=48, Nz=32, dt=0.02,   n_samples=10, workers=1, filename='exp1_B_48x48x32.json'),
        dict(kind='hom', regime='B', Nx=64, Nz=48, dt=0.0125, n_samples=10, workers=1, filename='exp1_B_64x64x48.json'),
        dict(kind='hom', regime='B', Nx=96, Nz=48, dt=0.01,   n_samples=10, workers=2, filename='exp1_B_96x96x48.json'),
        # Regime C (Pure G-only forcing, zero explicit wave forcing) across 48x48x32, 64x64x48, 96x96x48, and 96x96x64
        dict(kind='hom', regime='C', Nx=48, Nz=32, dt=0.012,  n_samples=10, workers=1, filename='exp1_C_48x48x32.json'),
        dict(kind='hom', regime='C', Nx=64, Nz=48, dt=0.009,  n_samples=10, workers=1, filename='exp1_C_64x64x48.json'),
        dict(kind='hom', regime='C', Nx=96, Nz=48, dt=0.006,  n_samples=10, workers=2, filename='exp1_C_96x96x48.json'),
        dict(kind='hom', regime='C', Nx=96, Nz=64, dt=0.006,  n_samples=10, workers=4, filename='exp1_C_96x96x64.json'),
    ]
    trop_jobs = [
        # Long-time 48x48x36 tropopause benchmark (T_end=120 = 19.1 inertial periods, seed=77, matches Suite 5 up to t=60)
        dict(
            kind='trop', Nx=48, Nz=36, dt=0.018, T_end=120.0, sample_dt=0.45,
            windows=[(7.2, 9.9), (25.2, 27.9), (36.0, 48.0), (48.0, 60.0), (60.0, 90.0), (90.0, 120.0), (60.0, 120.0)],
            workers=1, seed=77, ts_stride_steps=50, filename='exp2b_48x48x36.json',
        ),
        # Independent random-seed 48x48x36 tropopause realization (T_end=120, seed=177)
        dict(
            kind='trop', Nx=48, Nz=36, dt=0.018, T_end=120.0, sample_dt=0.45,
            windows=[(7.2, 9.9), (25.2, 27.9), (60.0, 90.0), (90.0, 120.0), (60.0, 120.0)],
            workers=1, seed=177, ts_stride_steps=50, filename='exp2b_48x48x36_seed177.json',
        ),
        # Long-time 64x64x48 tropopause benchmark (T_end=72 = 11.5 inertial periods, seed=77)
        dict(
            kind='trop', Nx=64, Nz=48, dt=0.012, T_end=72.0, sample_dt=0.30,
            windows=[(7.2, 9.9), (25.2, 27.9), (25.0, 40.0), (40.0, 56.0), (56.0, 72.0), (40.0, 72.0)],
            workers=1, seed=77, ts_stride_steps=50, filename='exp2b_64x64x48.json',
        ),
    ]

    jobs = trop_jobs if args.trop_only else (hom_jobs + trop_jobs)
    t_all = time.time()
    print(f"Launching {len(jobs)} matched production runs in parallel...", flush=True)
    with ProcessPoolExecutor(max_workers=len(jobs)) as ex:
        for fname, el in ex.map(_run_job, jobs):
            print(f"  [DONE] {fname} in {el:.1f} s", flush=True)
    print(f"ALL {len(jobs)} PRODUCTION RUNS COMPLETED IN {time.time()-t_all:.1f} s!", flush=True)


if __name__ == '__main__':
    main()
