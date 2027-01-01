#!/usr/bin/env python3
"""Equilibrate 2D crystal and gas base states across box sizes and compute Part A linear stability."""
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


def equil_one(cfg):
    t0 = time.time()
    name, N, nx_v, ny_v, a_hex, gam, T_end, dt, mode, seed = cfg
    Lx = nx_v * a_hex
    Ly = ny_v * 0.5 * np.sqrt(3.0) * a_hex
    sol = eng.FastSolver2D(N=N, Lx=Lx, Ly=Ly, gamma=gam, eps=1.0, seed=seed)
    if mode == "crystal":
        centers = [(((i + (0.5 if j % 2 else 0.0)) * (Lx / nx_v)) % Lx, (j + 0.5) * (Ly / ny_v))
                   for j in range(ny_v) for i in range(nx_v)]
        rc = 0.424 * eng.ELL1 / np.sqrt(2.0)
        E_init = 83.0 if gam <= 0.06 else (112.0 if gam <= 0.11 else 430.0)
    else:
        rng = np.random.default_rng(seed + 7)
        Nv_t = nx_v * ny_v
        centers = []
        while len(centers) < Nv_t:
            cx, cy = rng.uniform(0, Lx), rng.uniform(0, Ly)
            if all((((cx - px + 0.5 * Lx) % Lx - 0.5 * Lx)**2 + ((cy - py + 0.5 * Ly) % Ly - 0.5 * Ly)**2) >= (1.45 * eng.ELL1)**2
                   for px, py in centers):
                centers.append((cx, cy))
        rc = 0.358 * eng.ELL1 / np.sqrt(2.0)
        E_init = 430.0

    wh = sol.init_vortices(centers, amp=1.0, r_core=rc, tripole_eps=0.10)
    wh *= np.sqrt(E_init / sol.diagnostics(wh)["E"])

    # Also save the short verify.py-style IC (t=0.162) for c05_16v!
    if name == "c05_16v":
        wh_short = sol.integrate_ifab3(wh, 900, 1.8e-4)
        np.savez_compressed("/workspace/work/PC-002722/ic2d_c05_16v_short.npz",
                            wh=wh_short, Lx=Lx, Ly=Ly, N=N, gamma=gam)

    ts = []
    n_blks = int(round(T_end / 1.0))
    steps_per = int(round(1.0 / dt))
    dt_eff = 1.0 / steps_per
    for blk in range(n_blks + 1):
        if blk > 0:
            wh = sol.integrate_ifab3(wh, steps_per, dt_eff)
        d = sol.diagnostics(wh)
        w = eng.irfft2(wh, s=(N, N), workers=1)
        cc, sg = eng.detect_vortices(w, Lx, Ly)
        cm = eng.crystal_metrics_full(cc, Lx, Ly)
        pr = eng.radial_profile(w, cc, sg, Lx, Ly) if len(cc) >= 4 else {"sh": 0.0, "wm_over_w0": 0.0, "sig_ray": 0.0}
        ts.append({
            "t": float(blk), "E": d["E"], "Om": d["Omega_norm"], "q_bnd": d["q_bound"],
            "P_inst": d["P_inst"], "D2": d["D2"], "Pb": d["Pb"],
            "Nv": len(cc), "Psi6": cm["Psi6"], "f6": cm["f6"], "S_Bragg": cm["S_Bragg"], "g6_far": cm["g6_far"],
            "sh": pr["sh"], "wm_over_w0": pr["wm_over_w0"], "sig_ray": pr["sig_ray"],
        })

    # Part A coupled tangent-linear 3D stability on equilibrated state!
    # Use prev.Solver2D instance for run_tangent_bundle compatibility
    sol_p = prev.Solver2D(N=N, Lx=Lx, Ly=Ly, gamma=gam, eps=1.0, seed=seed + 1000)
    q_list = [50.0, 90.0, 94.0, 97.0, 100.0, 104.0] if gam < 0.2 else [68.0, 104.0, 108.0, 112.0, 116.0]
    lm, qc, qbnd, locs = prev.run_tangent_bundle(sol_p, wh, q_list, nsteps=800, renorm_every=40, seed=seed + 500)

    # Also compute 1D axisymmetric q_c on final radial profile
    w_fin = eng.irfft2(wh, s=(N, N), workers=1)
    cc_f, sg_f = eng.detect_vortices(w_fin, Lx, Ly)
    pr_f = eng.radial_profile(w_fin, cc_f, sg_f, Lx, Ly)
    m1 = pr_f["r"] <= 1.15 * eng.ELL1
    r1 = (np.arange(60) + 0.5) * (float(pr_f["r"][m1][-1]) / 60.0)
    w1 = np.interp(r1, pr_f["r"][m1], pr_f["w"][m1])
    dr1 = r1[1] - r1[0]
    C1 = 2 * np.pi * np.cumsum(w1 * r1 * dr1); u1 = C1 / (2 * np.pi * r1); Om1 = u1 / r1
    l1 = [prev.solve_1d_centrifugal(r1, Om1, w1, u1, q) for q in q_list]
    qc_1d = np.nan
    for j in range(len(q_list) - 1):
        if l1[j] > 0 and l1[j + 1] <= 0:
            qc_1d = q_list[j] + (q_list[j + 1] - q_list[j]) * (-l1[j]) / (l1[j + 1] - l1[j])
            break

    np.savez_compressed(f"/workspace/work/PC-002722/ic2d_{name}.npz",
                        wh=wh, Lx=Lx, Ly=Ly, N=N, gamma=gam, qc=qc, qbnd=qbnd, qc_1d=qc_1d)
    return {
        "name": name, "N": N, "Lx": Lx, "Ly": Ly, "gamma": gam, "T_end": T_end,
        "wall_s": round(time.time() - t0, 1),
        "q_list": q_list, "lm": [float(x) for x in lm], "l1": [float(x) for x in l1],
        "qc": float(qc), "Hc": float(2 * np.pi / qc) if np.isfinite(qc) else None,
        "qc_1d": float(qc_1d), "qbnd": float(qbnd),
        "f_sh_peak": float(locs[0][0]), "f_core_peak": float(locs[0][1]),
        "ts": ts,
    }


def main():
    # Pre-warm numba compilation in main process before forking/spawning
    _s = eng.FastSolver2D(N=32, Lx=1.0, Ly=1.0, gamma=0.05)
    _w = _s.init_vortices([(0.5, 0.5)], amp=10.0, r_core=0.1)
    _s.integrate_ifab3(_w, 5, 1e-4)

    a0 = eng.A_HEX
    jobs = [
        ("c05_16v",    128, 4,  4, a0, 0.05, 25.0, 2.5e-4, "crystal", 101),
        ("c05_16v_s2", 128, 4,  4, a0, 0.05, 25.0, 2.5e-4, "crystal", 202),
        ("c05_64v",    256, 8,  8, a0, 0.05, 20.0, 2.5e-4, "crystal", 101),
        ("c05_80v",    256, 8, 10, a0, 0.05, 20.0, 2.5e-4, "crystal", 101),
        ("c10_64v",    256, 8,  8, a0, 0.10, 20.0, 2.0e-4, "crystal", 101),
        ("g50_16v",    128, 4,  4, a0, 0.50,  8.0, 8.0e-5, "gas",     107),
        ("g50_64v",    256, 8,  8, a0, 0.50,  8.0, 8.0e-5, "gas",     107),
    ]
    print(f"Launching {len(jobs)} 2D equilibrations on 7 workers...")
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=7) as ex:
        res = list(ex.map(equil_one, jobs))
    print(f"All 2D equilibrations finished in {time.time() - t0:.1f}s!")
    with open("/workspace/work/PC-002722/equil_2d_summary.json", "w") as f:
        json.dump(res, f, indent=1)
    for r in res:
        late = [x for x in r["ts"] if x["t"] >= 0.5 * r["T_end"]]
        m = lambda k: float(np.mean([x[k] for x in late]))
        print(f"{r['name']:11s} wall={r['wall_s']:5.1f}s | E={m('E'):6.2f} Om={m('Om'):6.0f} Pin={m('P_inst'):5.2f} "
              f"D2={m('D2'):5.2f} Pb={m('Pb'):5.2f} | Nv={m('Nv'):4.1f} Psi6={m('Psi6'):.3f} f6={m('f6'):.3f} "
              f"sh={m('sh'):.3f} wm/w0={m('wm_over_w0'):+.3f} sigR={m('sig_ray'):5.1f} | "
              f"qc={r['qc']:.2f} (Hc={r['Hc']:.4f}) qc1d={r['qc_1d']:.2f} qbnd={r['qbnd']:.2f}")


if __name__ == "__main__":
    main()
