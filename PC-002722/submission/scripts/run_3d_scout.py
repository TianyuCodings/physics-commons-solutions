#!/usr/bin/env python3
"""
Scout 3D DNS on 16-vortex 128x128x8 (float64) up to T=30.0:
1. Exact reproduction of reviewer's H=0.066 test from verify.py's short IC (t2d=0.162), continued to T=30.
2. Sweep H = 0.064, 0.0655, 0.066, 0.067, 0.068, 0.072, 0.085, 0.120 from equilibrated 2D crystal (t2d=25) to T=30.
Prints incremental progress every 1.0 time unit and saves full time series + checkpoints.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import sys
import time
import json
from concurrent.futures import ProcessPoolExecutor
import numpy as np

sys.path.insert(0, "/workspace/work/PC-002722")
import dns_engine as eng


def run_job(cfg):
    run_id, ic_path, Nz, H, T_end, noise_3d_amp, seed, dtype_str = cfg
    t0 = time.time()
    d = np.load(ic_path)
    wh0 = d["wh"]
    Nx = int(d["N"])
    Lx = float(d["Lx"])
    Ly = float(d["Ly"])
    gam = float(d["gamma"])
    dtype = np.float64 if dtype_str == "f64" else np.float32

    s3 = eng.FastSolver3D(Nx=Nx, Nz=Nz, Lx=Lx, Ly=Ly, H=H, gamma=gam, eps=1.0, dtype=dtype, seed=seed)
    uh, vh, wh = s3.init_from_2d(wh0, noise_3d_amp=noise_3d_amp, seed=seed + 100)
    dx_m = min(Lx, Ly) / Nx
    dz = H / Nz

    t = 0.0
    di = s3.diagnostics(uh, vh, wh)
    ts = []

    def rec(t_now, di_now):
        m = eng.full_snapshot_metrics(di_now, Lx, Ly)
        m["t"] = round(float(t_now), 5)
        ts.append(m)
        return m

    m0 = rec(0.0, di)

    # Sample schedule: every 0.1 up to 2.0, every 0.25 up to 6.0, every 0.5 up to T_end
    sample_times = list(np.round(np.arange(0.1, 2.001, 0.1), 4))
    sample_times += list(np.round(np.arange(2.25, 6.001, 0.25), 4))
    sample_times += list(np.round(np.arange(6.5, T_end + 1e-6, 0.5), 4))
    sample_times = [x for x in sample_times if x <= T_end + 1e-9]

    out_path = f"/workspace/work/PC-002722/scout_{run_id}.json"
    nsteps = 0
    for target in sample_times:
        while t < target - 1e-12:
            # Conservative CFL=0.25 for AB3 stability
            dt_cfl = 0.25 / max(di["u_max"] / dx_m, di["w_max"] / dz, 1.0)
            dt = min(3.0e-4, dt_cfl)
            rem = target - t
            nb = min(120, max(1, int(np.ceil(rem / dt))))
            dt_b = rem / nb if nb * dt >= rem else dt
            uh, vh, wh = s3.integrate_ifab3(uh, vh, wh, nb, dt_b, preserve_hist=False)
            t += nb * dt_b
            nsteps += nb
            di = s3.diagnostics(uh, vh, wh)
            if not np.isfinite(di["E_tot"]):
                print(f"[{run_id}] BLOWN UP at t={t:.4f}!", flush=True)
                with open(out_path, "w") as f:
                    json.dump({"run_id": run_id, "blown_up": True, "t": t, "ts": ts}, f)
                return run_id, False
        m = rec(t, di)
        if abs(target - 1.2) < 1e-3 or abs(target - round(target)) < 1e-3 and int(round(target)) in (1, 2, 4, 6, 10, 15, 20, 25, 30):
            print(f"[{run_id:16s}] t={t:5.2f} ({time.time()-t0:5.0f}s) E={m['E']:6.2f} E3D/E={m['E3D_frac']:8.2e} "
                  f"D3/Dt={m['D3_frac']:.2f} ELS={m['ELS_frac']:.3f} Nv={m['Nv']:2d} Psi6={m['Psi6']:.3f} "
                  f"f6={m['f6']:.2f} sh={m['sh']:.3f} wm/w0={m['wm_over_w0']:+.3f} sk={m['skew']:+.2f}", flush=True)
            # Save partial results periodically
            with open(out_path, "w") as f:
                json.dump({
                    "run_id": run_id, "ic_path": ic_path, "Nx": Nx, "Nz": Nz, "Lx": Lx, "Ly": Ly,
                    "H": H, "gamma": gam, "seed": seed, "dtype": dtype_str, "noise_3d_amp": noise_3d_amp,
                    "T_now": t, "nsteps": nsteps, "wall_s": round(time.time() - t0, 1), "blown_up": False, "ts": ts
                }, f)

    # Save final state checkpoint for possible continuation
    np.savez_compressed(f"/workspace/work/PC-002722/ckpt_{run_id}.npz",
                        uh=uh, vh=vh, wh=wh, t=t, H=H, Lx=Lx, Ly=Ly, Nx=Nx, Nz=Nz, gamma=gam)
    with open(out_path, "w") as f:
        json.dump({
            "run_id": run_id, "ic_path": ic_path, "Nx": Nx, "Nz": Nz, "Lx": Lx, "Ly": Ly,
            "H": H, "gamma": gam, "seed": seed, "dtype": dtype_str, "noise_3d_amp": noise_3d_amp,
            "T_end": T_end, "nsteps": nsteps, "wall_s": round(time.time() - t0, 1), "blown_up": False, "ts": ts
        }, f)
    return run_id, True


def main():
    # Pre-warm numba cache
    _s = eng.FastSolver3D(Nx=32, Nz=4, Lx=1.0, Ly=1.0, H=0.1, gamma=0.05, dtype=np.float64)
    _w = np.zeros((32, 17), dtype=np.complex128)
    _u, _v, _w3 = _s.init_from_2d(_w, noise_3d_amp=1e-2)
    _s.integrate_ifab3(_u, _v, _w3, 4, 1e-4)

    ic_short = "/workspace/work/PC-002722/ic2d_c05_16v_short.npz"
    ic_eq    = "/workspace/work/PC-002722/ic2d_c05_16v.npz"
    jobs = [
        ("rev_short_H066", ic_short, 8, 0.0660, 20.0, 2e-2, 11, "f64"),
        ("eq_H0640",       ic_eq,    8, 0.0640, 20.0, 2e-2, 101, "f64"),
        ("eq_H0655",       ic_eq,    8, 0.0655, 25.0, 2e-2, 101, "f64"),
        ("eq_H0660",       ic_eq,    8, 0.0660, 25.0, 2e-2, 101, "f64"),
        ("eq_H0670",       ic_eq,    8, 0.0670, 25.0, 2e-2, 101, "f64"),
        ("eq_H0680",       ic_eq,    8, 0.0680, 25.0, 2e-2, 101, "f64"),
        ("eq_H0720",       ic_eq,    8, 0.0720, 25.0, 2e-2, 101, "f64"),
        ("eq_H0850",       ic_eq,    8, 0.0850, 25.0, 2e-2, 101, "f64"),
    ]
    print(f"Launching {len(jobs)} scout 3D DNS runs on 8 workers...", flush=True)
    with ProcessPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(run_job, jobs))
    print("DONE:", res, flush=True)


if __name__ == "__main__":
    main()
