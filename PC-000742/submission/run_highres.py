#!/usr/bin/env python3
"""
Production Driver for Archived Homogeneous (exp1_*) and Tropopause (exp2b_*)
3D Pseudospectral Rotating Stratified Boussinesq PDE Simulations (PC-000742).

Imports Boussinesq3D, REGIME_BASE_CFGS, run_homogeneous_simulation, and
run_tropopause_simulation directly from verify.py so that run parameters,
strict cubic dealiasing (3*kmax < N), and diagnostics are guaranteed identical
across all resolutions (48x48x32, 64x64x48, 96x96x48, 96x96x64).

Usage:
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 run_highres.py
"""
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
            n_spin=job['n_spin'],
            n_avg=job['n_avg'],
            sample_every=job['sample_every'],
            workers=job.get('workers', 1),
            seed=job.get('seed', 77),
        )
    else:
        raise ValueError(f"Unknown job kind: {kind}")

    with open(out_path, 'w') as fp:
        json.dump(res, fp, indent=2)
    return job['filename'], time.time() - t0


def main():
    jobs = [
        # Regime A (Catalytic low-Ro) across 48x48x32, 64x64x48, 96x96x48
        dict(kind='hom', regime='A', Nx=48, Nz=32, dt=0.04,   n_samples=10, workers=1, filename='exp1_A_48x48x32.json'),
        dict(kind='hom', regime='A', Nx=64, Nz=48, dt=0.025,  n_samples=10, workers=2, filename='exp1_A_64x64x48.json'),
        dict(kind='hom', regime='A', Nx=96, Nz=48, dt=0.02,   n_samples=10, workers=4, filename='exp1_A_96x96x48.json'),
        # Regime B (Finite-Ro transition) across 48x48x32, 64x64x48, 96x96x48
        dict(kind='hom', regime='B', Nx=48, Nz=32, dt=0.02,   n_samples=10, workers=1, filename='exp1_B_48x48x32.json'),
        dict(kind='hom', regime='B', Nx=64, Nz=48, dt=0.0125, n_samples=10, workers=2, filename='exp1_B_64x64x48.json'),
        dict(kind='hom', regime='B', Nx=96, Nz=48, dt=0.01,   n_samples=10, workers=4, filename='exp1_B_96x96x48.json'),
        # Regime C (Pure G-only forcing, zero explicit wave forcing) across 48x48x32, 64x64x48, 96x96x48, and 96x96x64
        dict(kind='hom', regime='C', Nx=48, Nz=32, dt=0.012,  n_samples=10, workers=1, filename='exp1_C_48x48x32.json'),
        dict(kind='hom', regime='C', Nx=64, Nz=48, dt=0.009,  n_samples=10, workers=2, filename='exp1_C_64x64x48.json'),
        dict(kind='hom', regime='C', Nx=96, Nz=48, dt=0.006,  n_samples=10, workers=4, filename='exp1_C_96x96x48.json'),
        dict(kind='hom', regime='C', Nx=96, Nz=64, dt=0.006,  n_samples=10, workers=6, filename='exp1_C_96x96x64.json'),
        # Variable-N(z) Tropopause benchmark (64x64x48, matching Suite 5 48x48x36 physical times T_spin=7.2, T_avg=2.7)
        dict(kind='trop', Nx=64, Nz=48, dt=0.012, n_spin=600, n_avg=225, sample_every=25, workers=4, seed=77, filename='exp2b_64x64x48.json'),
    ]
    # Total threads = 1+2+4 + 1+2+4 + 1+2+4+6 + 4 = 31 <= 48 cores!
    t_all = time.time()
    print(f"Launching {len(jobs)} matched production runs in parallel (total <= 31 threads)...", flush=True)
    with ProcessPoolExecutor(max_workers=len(jobs)) as ex:
        for fname, el in ex.map(_run_job, jobs):
            print(f"  [DONE] {fname} in {el:.1f} s", flush=True)
    print(f"ALL {len(jobs)} PRODUCTION RUNS COMPLETED IN {time.time()-t_all:.1f} s!", flush=True)


if __name__ == '__main__':
    main()
