#!/usr/bin/env python3
"""
Production Part B (Batch B1): Long-time 16-vortex (128x128) crystal branch (gamma=0.05) study.
Includes:
1. Ultra-long continuations (t=25 -> 60, ~10 tau_L) of Nz=8 f64 runs at H=0.0655, 0.0660, 0.0670.
2. Adiabatic continuation in H from equilibrated marginally-3D crystal at H=0.0670 (t=25)
   to H = 0.0680, 0.0690, 0.0700, 0.0720 (T=35) to test basin switching vs true upper limit.
3. Multi-seed ensemble at H = 0.0660, 0.0670, 0.0680 (from ic2d_c05_16v and ic2d_c05_16v_s2, T=35).
4. Deep-H transition sweep H = 0.095, 0.105, 0.120, 0.160, 0.250 (Nz=8..16 f64, T=20-25).
5. Subcritical hysteresis (H=0.060, 0.063 with 10% 3D noise), Nz=16 convergence (H=0.066),
   barotropic drag check (H=0.066), and pure 2D LSC equilibration + linear 3D stability H_c^LSC.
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
sys.path.insert(0, "/workspace/files/PC-002722/previous")
import dns_engine as eng
import verify as prev

OUT_DIR = "/workspace/work/PC-002722/prod_b1"
os.makedirs(OUT_DIR, exist_ok=True)


def run_3d_traj(cfg):
    (run_id, mode, init_path, prev_json, Nz, H, T_end, noise_3d_amp,
     drag_mode, seed, dtype_str) = cfg
    t0 = time.time()
    dtype = np.float64 if dtype_str == "f64" else np.float32

    if mode == "from_2d":
        d = np.load(init_path)
        Nx = int(d["N"]); Lx = float(d["Lx"]); Ly = float(d["Ly"]); gam = float(d["gamma"])
        s3 = eng.FastSolver3D(Nx=Nx, Nz=Nz, Lx=Lx, Ly=Ly, H=H, gamma=gam, eps=1.0,
                              drag_mode=drag_mode, dtype=dtype, seed=seed)
        uh, vh, wh = s3.init_from_2d(d["wh"], noise_3d_amp=noise_3d_amp, seed=seed + 100)
        t = 0.0
        ts = []
    elif mode == "continue":
        ck = np.load(init_path)
        Nx = int(ck["Nx"]); Lx = float(ck["Lx"]); Ly = float(ck["Ly"]); gam = float(ck["gamma"])
        Nz_in = int(ck["Nz"])
        assert Nz_in == Nz, f"Nz mismatch {Nz_in} vs {Nz}"
        s3 = eng.FastSolver3D(Nx=Nx, Nz=Nz, Lx=Lx, Ly=Ly, H=H, gamma=gam, eps=1.0,
                              drag_mode=drag_mode, dtype=dtype, seed=seed)
        uh = ck["uh"].astype(s3.ctype); vh = ck["vh"].astype(s3.ctype); wh = ck["wh"].astype(s3.ctype)
        t = float(ck["t"])
        with open(prev_json) as f:
            ts = json.load(f)["ts"]
    elif mode == "adiabatic":
        # Load 3D checkpoint from smaller H (possibly larger Nz) and project onto new H & Nz
        ck = np.load(init_path)
        Nx = int(ck["Nx"]); Lx = float(ck["Lx"]); Ly = float(ck["Ly"]); gam = float(ck["gamma"])
        Nz_in = int(ck["Nz"])
        s3 = eng.FastSolver3D(Nx=Nx, Nz=Nz, Lx=Lx, Ly=Ly, H=H, gamma=gam, eps=1.0,
                              drag_mode=drag_mode, dtype=dtype, seed=seed)
        uh = np.zeros((Nz, Nx, Nx // 2 + 1), dtype=np.complex128)
        vh = np.zeros_like(uh); wh = np.zeros_like(uh)
        scale = float(Nz) / float(Nz_in)
        uh[0] = ck["uh"][0] * scale; vh[0] = ck["vh"][0] * scale; wh[0] = ck["wh"][0] * scale
        if Nz >= 4 and Nz_in >= 4:
            uh[1] = ck["uh"][1] * scale; uh[-1] = ck["uh"][-1] * scale
            vh[1] = ck["vh"][1] * scale; vh[-1] = ck["vh"][-1] * scale
            wh[1] = ck["wh"][1] * scale; wh[-1] = ck["wh"][-1] * scale
        # Project to ensure div u = 0 at the new H!
        uh, vh, wh = s3.project(uh.astype(s3.ctype), vh.astype(s3.ctype), wh.astype(s3.ctype))
        t = 0.0
        ts = []
    else:
        raise ValueError(mode)

    dx_m = min(Lx, Ly) / Nx
    dz = H / Nz
    di = s3.diagnostics(uh, vh, wh)
    if not ts:
        m0 = eng.full_snapshot_metrics(di, Lx, Ly)
        m0["t"] = round(t, 5)
        ts.append(m0)

    # Sample schedule
    sample_times = []
    if t < 2.0:
        sample_times += [x for x in np.round(np.arange(0.2, 2.001, 0.2), 4) if x > t + 1e-6]
    if t < 6.0:
        sample_times += [x for x in np.round(np.arange(2.5, 6.001, 0.5), 4) if x > t + 1e-6]
    sample_times += [x for x in np.round(np.arange(max(6.5, np.floor(t * 2) / 2 + 0.5), T_end + 1e-6, 0.5), 4) if x > t + 1e-6]
    sample_times = [x for x in sample_times if x <= T_end + 1e-9]

    out_path = os.path.join(OUT_DIR, f"{run_id}.json")
    nsteps = 0
    for target in sample_times:
        while t < target - 1e-12:
            dt_cfl = 0.26 / max(di["u_max"] / dx_m, di["w_max"] / dz, 1.0)
            dt = min(3.2e-4, dt_cfl)
            rem = target - t
            nb = min(150, max(1, int(np.ceil(rem / dt))))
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
        if abs(target - round(target)) < 1e-3 and int(round(target)) in (5, 10, 15, 20, 25, 30, 35, 40, 50, 60):
            print(f"[{run_id:20s}] t={t:5.1f} ({time.time()-t0:5.0f}s) E={m['E']:6.2f} E3D/E={m['E3D_frac']:8.2e} "
                  f"D3/Dt={m['D3_frac']:.2f} ELS={m['ELS_frac']:.3f} Nv={m['Nv']:2d} Psi6={m['Psi6']:.3f} "
                  f"f6={m['f6']:.2f} sh={m['sh']:.3f} wm/w0={m['wm_over_w0']:+.3f} sk={m['skew']:+.2f}", flush=True)
            with open(out_path, "w") as f:
                json.dump({
                    "run_id": run_id, "mode": mode, "init_path": init_path,
                    "Nx": Nx, "Nz": Nz, "Lx": Lx, "Ly": Ly, "H": H, "gamma": gam,
                    "drag_mode": drag_mode, "seed": seed, "dtype": dtype_str,
                    "noise_3d_amp": noise_3d_amp, "T_now": t, "nsteps": nsteps,
                    "wall_s": round(time.time() - t0, 1), "blown_up": False, "ts": ts
                }, f)

    np.savez_compressed(os.path.join(OUT_DIR, f"ckpt_{run_id}.npz"),
                        uh=uh, vh=vh, wh=wh, t=t, H=H, Lx=Lx, Ly=Ly, Nx=Nx, Nz=Nz, gamma=gam)
    with open(out_path, "w") as f:
        json.dump({
            "run_id": run_id, "mode": mode, "init_path": init_path,
            "Nx": Nx, "Nz": Nz, "Lx": Lx, "Ly": Ly, "H": H, "gamma": gam,
            "drag_mode": drag_mode, "seed": seed, "dtype": dtype_str,
            "noise_3d_amp": noise_3d_amp, "T_end": T_end, "nsteps": nsteps,
            "wall_s": round(time.time() - t0, 1), "blown_up": False, "ts": ts
        }, f)
    return run_id, True


def run_lsc_2d_equil_and_stability():
    """Equilibrate pure 2D LSC at gamma=0.05 (from small random IC) and find its exact H_c^LSC."""
    Lx = 4.0 * eng.A_HEX
    Ly = 4.0 * 0.5 * np.sqrt(3.0) * eng.A_HEX
    sol = eng.FastSolver2D(N=128, Lx=Lx, Ly=Ly, gamma=0.05, eps=1.0, seed=777)
    rng = np.random.default_rng(777)
    w0 = 0.5 * rng.standard_normal((128, 128))
    wh = eng.rfft2(w0) * sol.dealias; wh[0, 0] = 0.0
    ts = []
    # Integrate to t = 120 in blocks of 5.0
    for blk in range(1, 25):
        wh = sol.integrate_ifab3(wh, 10000, 5.0e-4)
        d = sol.diagnostics(wh)
        nf = 1.0 / (128**4)
        uh, vh = sol.w_to_uv_hat(wh)
        em = sol.mult * (np.abs(uh)**2 + np.abs(vh)**2) * nf
        e_ls = float(np.sum(em[sol.k_arr < 10.0])) / max(d["E"], 1e-30)
        ts.append({"t": 5.0 * blk, "E": d["E"], "Om": d["Omega_norm"], "ELS_frac": e_ls, "q_bnd": d["q_bound"]})
    # Measure exact linear 3D stability of the equilibrated 2D LSC!
    sol_p = prev.Solver2D(N=128, Lx=Lx, Ly=Ly, gamma=0.05, eps=1.0, seed=778)
    qs = [20.0, 40.0, 50.0, 60.0, 65.0, 70.0, 75.0, 80.0, 90.0]
    lm, qc, qbnd, _ = prev.run_tangent_bundle(sol_p, wh, qs, nsteps=1200, renorm_every=40, seed=779)
    res = {
        "E_final": ts[-1]["E"], "Om_final": ts[-1]["Om"], "ELS_frac": ts[-1]["ELS_frac"],
        "q_list": qs, "lam": [float(x) for x in lm], "qc_LSC": float(qc),
        "Hc_LSC": float(2 * np.pi / qc) if np.isfinite(qc) else None, "q_bnd_LSC": float(qbnd),
        "ts": ts
    }
    with open(os.path.join(OUT_DIR, "lsc_2d_stability.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(f"[LSC 2D equil t=120] E={res['E_final']:.2f}, Om={res['Om_final']:.0f}, ELS={res['ELS_frac']:.3f}, "
          f"qc_LSC={res['qc_LSC']:.2f} (Hc_LSC={res['Hc_LSC']}), lam={[round(x,1) for x in res['lam']]}", flush=True)
    return "lsc_2d_stability", True


def main():
    _s = eng.FastSolver3D(Nx=32, Nz=4, Lx=1.0, Ly=1.0, H=0.1, gamma=0.05, dtype=np.float64)
    _w = np.zeros((32, 17), dtype=np.complex128)
    _u, _v, _w3 = _s.init_from_2d(_w, noise_3d_amp=1e-2)
    _s.integrate_ifab3(_u, _v, _w3, 4, 1e-4)

    ic1 = "/workspace/work/PC-002722/ic2d_c05_16v.npz"
    ic2 = "/workspace/work/PC-002722/ic2d_c05_16v_s2.npz"
    ck655 = "/workspace/work/PC-002722/ckpt_eq_H0655.npz"
    ck660 = "/workspace/work/PC-002722/ckpt_eq_H0660.npz"
    ck670 = "/workspace/work/PC-002722/ckpt_eq_H0670.npz"

    # Run LSC 2D equil first (single-core ~25s)
    run_lsc_2d_equil_and_stability()

    jobs = [
        # 1. Ultra-long Nz=8 f64 continuations to T=60 (~10 tau_L!)
        ("cont_H0655_T60", "continue", ck655, "/workspace/work/PC-002722/scout_eq_H0655.json", 8, 0.0655, 60.0, 0.0, "3d", 501, "f64"),
        ("cont_H0660_T60", "continue", ck660, "/workspace/work/PC-002722/scout_eq_H0660.json", 8, 0.0660, 60.0, 0.0, "3d", 502, "f64"),
        ("cont_H0670_T60", "continue", ck670, "/workspace/work/PC-002722/scout_eq_H0670.json", 8, 0.0670, 60.0, 0.0, "3d", 503, "f64"),
        # 2. Adiabatic continuation from H=0.0670 (t=25) -> 0.068, 0.069, 0.070, 0.072 (Nz=4 f64, T=35)
        ("adiab_H0680", "adiabatic", ck670, None, 4, 0.0680, 35.0, 0.0, "3d", 601, "f64"),
        ("adiab_H0690", "adiabatic", ck670, None, 4, 0.0690, 35.0, 0.0, "3d", 602, "f64"),
        ("adiab_H0700", "adiabatic", ck670, None, 4, 0.0700, 35.0, 0.0, "3d", 603, "f64"),
        ("adiab_H0720", "adiabatic", ck670, None, 4, 0.0720, 35.0, 0.0, "3d", 604, "f64"),
        # 3. Multi-seed ensemble near H_c (Nz=4 f64, T=35)
        ("seed2_H0660", "from_2d", ic1, None, 4, 0.0660, 35.0, 2e-2, "3d", 202, "f64"),
        ("seed3_H0660", "from_2d", ic2, None, 4, 0.0660, 35.0, 2e-2, "3d", 303, "f64"),
        ("seed2_H0670", "from_2d", ic1, None, 4, 0.0670, 35.0, 2e-2, "3d", 202, "f64"),
        ("seed3_H0670", "from_2d", ic2, None, 4, 0.0670, 35.0, 2e-2, "3d", 303, "f64"),
        ("seed2_H0680", "from_2d", ic1, None, 4, 0.0680, 35.0, 2e-2, "3d", 202, "f64"),
        ("seed3_H0680", "from_2d", ic2, None, 4, 0.0680, 35.0, 2e-2, "3d", 303, "f64"),
        # 4. Deep-H transition sweep (H = 0.095, 0.105, 0.120, 0.160, 0.250)
        ("deep_H0095", "from_2d", ic1, None,  8, 0.0950, 25.0, 2e-2, "3d", 701, "f64"),
        ("deep_H0105", "from_2d", ic1, None, 12, 0.1050, 20.0, 2e-2, "3d", 702, "f64"),
        ("deep_H0120", "from_2d", ic1, None, 16, 0.1200, 20.0, 2e-2, "3d", 703, "f64"),
        ("deep_H0160", "from_2d", ic1, None, 16, 0.1600, 15.0, 2e-2, "3d", 704, "f64"),
        ("deep_H0250", "from_2d", ic1, None, 16, 0.2500, 15.0, 2e-2, "3d", 705, "f64"),
        # 5. Convergence & hysteresis checks
        ("conv_Nz16_H066", "from_2d", ic1, None, 16, 0.0660, 15.0, 2e-2, "3d", 801, "f64"),
        ("drag2d_H066",    "from_2d", ic1, None,  4, 0.0660, 25.0, 2e-2, "2d", 802, "f64"),
        ("hyst_H0620",     "from_2d", ic1, None,  8, 0.0620, 10.0, 3.0,  "3d", 803, "f64"),
    ]
    print(f"Launching Batch B1 ({len(jobs)} 16v 3D DNS runs) on 8 workers...", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(run_3d_traj, jobs))
    print(f"Batch B1 finished in {time.time() - t0:.1f}s! Results: {res}", flush=True)


if __name__ == "__main__":
    main()
