#!/usr/bin/env python3
"""
Final Focused Production Burst (~20-25 min on 8 workers):
1. Large-box crystal trajectories (64v & 80v, 256x256x4 f32) at H = 0.066, 0.067, 0.068 to T = 10-12 (~2 tau_L).
2. Polarized vortex gas branch (gamma = 0.50, tau_L = 0.625) across H = 0.055..0.150 to T = 5.0 (8 tau_L!)
   on 16v (128x128 f64) + large-box 64v check at H = 0.060 (T = 3.0 = 4.8 tau_L).
3. Also tests gamma=0.50 pure 2D LSC/gas stability & Part A long-window Lyapunov check (T_lyap=1.5).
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

OUT_DIR = "/workspace/work/PC-002722/prod_final"
os.makedirs(OUT_DIR, exist_ok=True)


def run_job(cfg):
    run_id, ic_path, Nz, H, T_end, noise_3d_amp, seed, dtype_str = cfg
    t0 = time.time()
    d = np.load(ic_path)
    Nx = int(d["N"]); Lx = float(d["Lx"]); Ly = float(d["Ly"]); gam = float(d["gamma"])
    dtype = np.float64 if dtype_str == "f64" else np.float32

    s3 = eng.FastSolver3D(Nx=Nx, Nz=Nz, Lx=Lx, Ly=Ly, H=H, gamma=gam, eps=1.0, dtype=dtype, seed=seed)
    uh, vh, wh = s3.init_from_2d(d["wh"], noise_3d_amp=noise_3d_amp, seed=seed + 100)
    dx_m = min(Lx, Ly) / Nx
    dz = H / Nz

    t = 0.0
    di = s3.diagnostics(uh, vh, wh)
    ts = []
    m0 = eng.full_snapshot_metrics(di, Lx, Ly)
    m0["t"] = 0.0
    ts.append(m0)

    if gam >= 0.4:
        sample_times = list(np.round(np.arange(0.1, 1.001, 0.1), 4))
        sample_times += list(np.round(np.arange(1.25, T_end + 1e-6, 0.25), 4))
    else:
        sample_times = list(np.round(np.arange(0.2, 2.001, 0.2), 4))
        sample_times += list(np.round(np.arange(2.5, 6.001, 0.5), 4))
        sample_times += list(np.round(np.arange(7.0, T_end + 1e-6, 1.0), 4))
    sample_times = [x for x in sample_times if x <= T_end + 1e-9]

    out_path = os.path.join(OUT_DIR, f"{run_id}.json")
    nsteps = 0
    for target in sample_times:
        while t < target - 1e-12:
            dt_cfl = 0.31 / max(di["u_max"] / dx_m, di["w_max"] / dz, 1.0)
            dt = min(3.4e-4 if gam < 0.2 else 2.2e-4, dt_cfl)
            rem = target - t
            nb = min(200, max(1, int(np.ceil(rem / dt))))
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
        m = eng.full_snapshot_metrics(di, Lx, Ly)
        m["t"] = round(t, 5)
        ts.append(m)
        if abs(target - 1.2) < 1e-3 or (abs(target - round(target)) < 1e-3 and int(round(target)) in (1, 2, 3, 4, 5, 6, 8, 10, 12)):
            print(f"[{run_id:15s}] t={t:4.1f} ({time.time()-t0:4.0f}s) E={m['E']:6.2f} E3D/E={m['E3D_frac']:8.2e} "
                  f"D3/Dt={m['D3_frac']:.2f} ELS={m['ELS_frac']:.3f} Nv={m['Nv']:2d} Psi6={m['Psi6']:.3f} "
                  f"f6={m['f6']:.2f} S_B={m['S_Bragg']:4.1f} g6={m['g6_far']:+.2f} sh={m['sh']:.3f} wm/w0={m['wm_over_w0']:+.3f} sk={m['skew']:+.2f}", flush=True)
            with open(out_path, "w") as f:
                json.dump({
                    "run_id": run_id, "ic_path": ic_path, "Nx": Nx, "Nz": Nz, "Lx": Lx, "Ly": Ly,
                    "H": H, "gamma": gam, "seed": seed, "dtype": dtype_str, "noise_3d_amp": noise_3d_amp,
                    "T_now": t, "nsteps": nsteps, "wall_s": round(time.time() - t0, 1), "blown_up": False, "ts": ts
                }, f)

    with open(out_path, "w") as f:
        json.dump({
            "run_id": run_id, "ic_path": ic_path, "Nx": Nx, "Nz": Nz, "Lx": Lx, "Ly": Ly,
            "H": H, "gamma": gam, "seed": seed, "dtype": dtype_str, "noise_3d_amp": noise_3d_amp,
            "T_end": T_end, "nsteps": nsteps, "wall_s": round(time.time() - t0, 1), "blown_up": False, "ts": ts
        }, f)
    return run_id, True


def main():
    _s1 = eng.FastSolver3D(Nx=32, Nz=4, Lx=1.0, Ly=1.0, H=0.1, gamma=0.05, dtype=np.float32)
    _w = np.zeros((32, 17), dtype=np.complex128)
    _u, _v, _w3 = _s1.init_from_2d(_w, noise_3d_amp=1e-2)
    _s1.integrate_ifab3(_u, _v, _w3, 4, 1e-4)
    _s2 = eng.FastSolver3D(Nx=32, Nz=4, Lx=1.0, Ly=1.0, H=0.1, gamma=0.50, dtype=np.float64)
    _u, _v, _w3 = _s2.init_from_2d(_w, noise_3d_amp=1e-2)
    _s2.integrate_ifab3(_u, _v, _w3, 4, 1e-4)

    ic64  = "/workspace/work/PC-002722/ic2d_c05_64v.npz"
    ic80  = "/workspace/work/PC-002722/ic2d_c05_80v.npz"
    icg16 = "/workspace/work/PC-002722/ic2d_g50_16v.npz"
    icg64 = "/workspace/work/PC-002722/ic2d_g50_64v.npz"

    # Put fast gas runs FIRST alongside the 4 critical large-box runs so gas finishes in <6 min!
    jobs = [
        # 4 critical large-box crystal runs (64v & 80v, 256x256x4 f32) to T=10-12 (~2 tau_L)
        ("v64_H0660",    ic64,   4, 0.0660, 12.0, 2e-2, 101, "f32"),
        ("v64_H0670",    ic64,   4, 0.0670, 12.0, 2e-2, 101, "f32"),
        ("v64_H0680",    ic64,   4, 0.0680, 12.0, 2e-2, 101, "f32"),
        ("v80_H0670",    ic80,   4, 0.0670, 10.0, 2e-2, 101, "f32"),
        # 6 polarized vortex gas runs (gamma=0.50, tau_L=0.625 -> T=5.0 = 8.0 tau_L!)
        ("g50_16v_H055", icg16,  4, 0.0550,  3.0, 2e-2, 101, "f64"),
        ("g50_16v_H058", icg16,  4, 0.0580,  5.0, 2e-2, 101, "f64"),
        ("g50_16v_H060", icg16,  4, 0.0600,  5.0, 2e-2, 101, "f64"),
        ("g50_16v_H062", icg16,  4, 0.0620,  5.0, 2e-2, 101, "f64"),
        ("g50_16v_H068", icg16,  8, 0.0680,  5.0, 2e-2, 101, "f64"),
        ("g50_16v_H150", icg16, 16, 0.1500,  5.0, 2e-2, 101, "f64"),
        # Extra large-box runs (run on workers freed as fast gas runs complete!)
        ("v80_H0660",    ic80,   4, 0.0660, 10.0, 2e-2, 101, "f32"),
        ("g50_64v_H060", icg64,  4, 0.0600,  3.0, 2e-2, 101, "f32"),
    ]
    print(f"Launching Final Focused Burst ({len(jobs)} runs) on 8 workers...", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(run_job, jobs))
    print(f"Final Focused Burst finished in {time.time() - t0:.1f}s! Results: {res}", flush=True)


if __name__ == "__main__":
    main()
