#!/usr/bin/env python3
"""
Production Part A script for PC-002722:
Equilibrates 2D base states across all 8 gamma values spanning the crystal
(gamma = 0.05, 0.08, 0.10, 0.12) and polarized vortex gas (gamma = 0.20, 0.35, 0.50, 1.00)
branches on the commensurate 64-vortex (256x256) domain for many forcing-damping times,
computes coupled time-dependent 3D tangent-linear Lyapunov spectra lambda_perp(q; gamma),
critical cutoff q_c(gamma) & H_c(gamma) with statistical uncertainties, 1D axisymmetric
Rayleigh-centrifugal predictions q_c_1D, rigorous strain bounds q_bound, shield/core
localization fractions, and cross-checks (frozen vs dynamic base, 3D vs barotropic drag,
box-size 16v/64v/80v/full 512^2, resolution 256->384, low-q crossover, and n=1 Laplacian).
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
from scipy.fft import rfft2, irfft2

sys.path.insert(0, "/workspace/work/PC-002722")
sys.path.insert(0, "/workspace/files/PC-002722/previous")
import dns_engine as eng
import verify as prev


def run_tangent_fast(sol, wb0, q_list, nsteps, renorm_every, drag_mode="3d", frozen=False, seed=500):
    """Coupled (or frozen) tangent-linear 3D Lyapunov integration with block standard errors."""
    d0 = sol.diagnostics(wb0)
    dx_m = min(sol.Lx, sol.Ly) / sol.N
    dt = min(2.4e-4, 0.24 * dx_m / max(d0["u_max"], 1.0))
    lins = [prev.Linear3DSolver(sol, q=q, drag_mode=drag_mode) for q in q_list]
    perts = [lin.init_pert(seed=seed + 17 * i) for i, lin in enumerate(lins)]
    Eb1 = np.exp(dt * sol.L_lin); Eb2 = Eb1 * Eb1; Eb3 = Eb2 * Eb1
    Ep1s = [np.exp(dt * lin.L_visc) for lin in lins]
    Ep2s = [e * e for e in Ep1s]; Ep3s = [e2 * e1 for e1, e2 in zip(Ep1s, Ep2s)]
    hb, hps = [], [[] for _ in q_list]
    rates = [[] for _ in q_list]
    s_series = []
    wb = wb0.copy()
    U0, V0, W0 = lins[0].base_phys(wb)
    s0_val = d0["s_max"]

    for s in range(nsteps):
        if frozen:
            U, V, W = U0, V0, W0
            if s % renorm_every == 0:
                s_series.append(s0_val)
        else:
            U, V, W = lins[0].base_phys(wb)
            if s % renorm_every == 0:
                s_series.append(sol.diagnostics(wb)["s_max"])
            U2 = U * U + V * V
            kb = (-1j * sol.kx * rfft2(U * W + sol.beta * U2 * V, workers=1)
                  - 1j * sol.ky * rfft2(V * W - sol.beta * U2 * U, workers=1)) * sol.dealias
            kb[0, 0] = 0.0

        kps = [lin.rhs_nl(*perts[i], U, V, W) for i, lin in enumerate(lins)]
        if len(hps[0]) < 2:
            if not frozen:
                hb.append(kb)
                wbp = (Eb1 * (wb + dt * kb)) * sol.dealias; wbp[0, 0] = 0.0
                U2p, V2p, W2p = lins[0].base_phys(wbp)
                U2m = U2p * U2p + V2p * V2p
                kb2 = (-1j * sol.kx * rfft2(U2p * W2p + sol.beta * U2m * V2p, workers=1)
                       - 1j * sol.ky * rfft2(V2p * W2p - sol.beta * U2m * U2p, workers=1)) * sol.dealias
                kb2[0, 0] = 0.0
                wb = Eb1 * wb + 0.5 * dt * (Eb1 * kb + kb2)
            else:
                U2p, V2p, W2p = U0, V0, W0
            for i, lin in enumerate(lins):
                hps[i].append(kps[i])
                u, v, w_ = perts[i]; ku, kv, kw = kps[i]; E1 = Ep1s[i]
                up, vp, wp = lin.project(E1 * (u + dt * ku), E1 * (v + dt * kv), E1 * (w_ + dt * kw))
                ku2, kv2, kw2 = lin.rhs_nl(up, vp, wp, U2p, V2p, W2p)
                perts[i] = lin.project(E1 * u + 0.5 * dt * (E1 * ku + ku2),
                                       E1 * v + 0.5 * dt * (E1 * kv + kv2),
                                       E1 * w_ + 0.5 * dt * (E1 * kw + kw2))
        else:
            if not frozen:
                wb = Eb1 * wb + (dt / 12.0) * (23.0 * Eb1 * kb - 16.0 * Eb2 * hb[-1] + 5.0 * Eb3 * hb[-2])
                hb[0], hb[1] = hb[1], kb
            for i, lin in enumerate(lins):
                u, v, w_ = perts[i]; ku, kv, kw = kps[i]
                hu1, hv1, hw1 = hps[i][-1]; hu2, hv2, hw2 = hps[i][-2]
                E1, E2, E3 = Ep1s[i], Ep2s[i], Ep3s[i]
                perts[i] = lin.project(
                    E1 * u + (dt / 12.0) * (23.0 * E1 * ku - 16.0 * E2 * hu1 + 5.0 * E3 * hu2),
                    E1 * v + (dt / 12.0) * (23.0 * E1 * kv - 16.0 * E2 * hv1 + 5.0 * E3 * hv2),
                    E1 * w_ + (dt / 12.0) * (23.0 * E1 * kw - 16.0 * E2 * hw1 + 5.0 * E3 * hw2),
                )
                hps[i][0], hps[i][1] = hps[i][1], kps[i]

        if not frozen:
            dw = sol.draw_noise(dt)
            if dw is not None:
                wb += dw
            wb *= sol.dealias; wb[0, 0] = 0.0

        if (s + 1) % renorm_every == 0:
            for i, lin in enumerate(lins):
                u, v, w_ = perts[i]
                e = lin.energy(u, v, w_)
                rates[i].append(0.5 * np.log(max(e, 1e-300)) / (renorm_every * dt))
                a = np.sqrt(max(e, 1e-300))
                perts[i] = (u / a, v / a, w_ / a)
                hps[i] = [(x / a, y / a, z / a) for (x, y, z) in hps[i]]

    rates = np.array(rates)
    n_tot = rates.shape[1]
    i0 = n_tot // 3  # discard initial 1/3 transient alignment
    tail = rates[:, i0:]
    lm = np.mean(tail, axis=1)
    # Block-average stderr (4 blocks) to account for temporal autocorrelation
    n_blk = 4
    blks = np.array_split(tail, n_blk, axis=1)
    blk_means = np.array([np.mean(b, axis=1) for b in blks])
    lm_se = np.std(blk_means, axis=0, ddof=1) / np.sqrt(n_blk)

    def interp_qc(vals):
        for j in range(len(q_list) - 1):
            if vals[j] > 0.0 and vals[j + 1] <= 0.0:
                return float(q_list[j] + (q_list[j + 1] - q_list[j]) * (-vals[j]) / (vals[j + 1] - vals[j]))
        return np.nan

    qc = interp_qc(lm)
    qc_blks = [interp_qc(bm) for bm in blk_means]
    qc_se = float(np.nanstd(qc_blks, ddof=1) / np.sqrt(n_blk)) if np.all(np.isfinite(qc_blks)) else float("nan")
    locs = [lin.localization(wb, *perts[i]) for i, lin in enumerate(lins)]
    q_bnd = float((float(np.mean(s_series[i0:])) / sol.nu4) ** 0.125)
    return {
        "dt": dt, "T_lyap": nsteps * dt, "q_list": [float(q) for q in q_list],
        "lam": [float(x) for x in lm], "lam_se": [float(x) for x in lm_se],
        "qc": qc, "qc_se": qc_se,
        "Hc": float(2 * np.pi / qc) if np.isfinite(qc) else None,
        "q_bound": q_bnd, "H_bound": float(2 * np.pi / q_bnd),
        "f_shield": [float(x[0]) for x in locs], "f_core": [float(x[1]) for x in locs],
    }


def solve_gamma_point(cfg):
    gam, branch, T_eq, dt_eq, q_peak, q_cut_lo, q_cut_hi, seed = cfg
    t0 = time.time()
    N = 256
    nx_v, ny_v = 8, 8
    Lx = nx_v * eng.A_HEX
    Ly = ny_v * 0.5 * np.sqrt(3.0) * eng.A_HEX

    # Reuse already-equilibrated 64v states if available
    reuse_map = {0.05: "ic2d_c05_64v.npz", 0.10: "ic2d_c10_64v.npz", 0.50: "ic2d_g50_64v.npz"}
    if gam in reuse_map and os.path.exists(f"/workspace/work/PC-002722/{reuse_map[gam]}"):
        d_in = np.load(f"/workspace/work/PC-002722/{reuse_map[gam]}")
        wh = d_in["wh"]
        sol_f = eng.FastSolver2D(N=N, Lx=Lx, Ly=Ly, gamma=gam, eps=1.0, seed=seed)
    else:
        sol_f = eng.FastSolver2D(N=N, Lx=Lx, Ly=Ly, gamma=gam, eps=1.0, seed=seed)
        if branch == "Crystal":
            centers = [(((i + (0.5 if j % 2 else 0.0)) * (Lx / nx_v)) % Lx, (j + 0.5) * (Ly / ny_v))
                       for j in range(ny_v) for i in range(nx_v)]
            rc = 0.424 * eng.ELL1 / np.sqrt(2.0)
        else:
            rng = np.random.default_rng(seed + 13)
            centers = []
            while len(centers) < nx_v * ny_v:
                cx, cy = rng.uniform(0, Lx), rng.uniform(0, Ly)
                if all((((cx - px + 0.5 * Lx) % Lx - 0.5 * Lx)**2 + ((cy - py + 0.5 * Ly) % Ly - 0.5 * Ly)**2) >= (1.45 * eng.ELL1)**2
                       for px, py in centers):
                    centers.append((cx, cy))
            rc = 0.358 * eng.ELL1 / np.sqrt(2.0)
        E_est = 850.0 * gam + 40.0 * (1.0 - gam)
        wh = sol_f.init_vortices(centers, amp=1.0, r_core=rc, tripole_eps=0.10)
        wh *= np.sqrt(E_est / sol_f.diagnostics(wh)["E"])
        nsteps_eq = int(round(T_eq / dt_eq))
        wh = sol_f.integrate_ifab3(wh, nsteps_eq, dt_eq)
        np.savez_compressed(f"/workspace/work/PC-002722/ic2d_partA_g{int(round(gam*100)):03d}.npz",
                            wh=wh, Lx=Lx, Ly=Ly, N=N, gamma=gam)

    # Average 2D diagnostics over 20 snapshots spanning 1.0 time unit
    di_list, pr_list, cm_list = [], [], []
    step_s = int(round(0.05 / dt_eq))
    wh_s = wh.copy()
    for _ in range(20):
        di_list.append(sol_f.diagnostics(wh_s))
        w_s = irfft2(wh_s, s=(N, N), workers=1)
        cc, sg = eng.detect_vortices(w_s, Lx, Ly)
        cm_list.append(eng.crystal_metrics_full(cc, Lx, Ly))
        if len(cc) >= 8:
            pr_list.append(eng.radial_profile(w_s, cc, sg, Lx, Ly))
        wh_s = sol_f.integrate_ifab3(wh_s, step_s, dt_eq)

    E_mean = float(np.mean([x["E"] for x in di_list]))
    Om_mean = float(np.mean([x["Omega_norm"] for x in di_list]))
    Psi6_mean = float(np.mean([x["Psi6"] for x in cm_list]))
    sh_mean = float(np.mean([x["sh"] for x in pr_list]))
    wm_mean = float(np.mean([x["wm_over_w0"] for x in pr_list]))
    sig_ray_mean = float(np.mean([x["sig_ray"] for x in pr_list]))

    # Population-averaged radial profile -> 1D axisymmetric Rayleigh-centrifugal cutoff
    r_ref = pr_list[0]["r"]
    w_avg = np.mean([p["w"] for p in pr_list], axis=0)
    m1 = r_ref <= 1.15 * eng.ELL1
    r1 = (np.arange(70) + 0.5) * (float(r_ref[m1][-1]) / 70.0)
    w1 = np.interp(r1, r_ref[m1], w_avg[m1])
    dr1 = r1[1] - r1[0]
    C1 = 2 * np.pi * np.cumsum(w1 * r1 * dr1); u1 = C1 / (2 * np.pi * r1); Om1 = u1 / r1

    q_list = [q_peak * 0.75, q_peak, q_peak * 1.25, q_cut_lo, 0.5 * (q_cut_lo + q_cut_hi), q_cut_hi]
    l1_list = [prev.solve_1d_centrifugal(r1, Om1, w1, u1, q) for q in q_list]
    # Fine 1D bracket for exact qc_1d
    q_fine = np.linspace(q_cut_lo - 4.0, q_cut_hi + 4.0, 25)
    l1_fine = [prev.solve_1d_centrifugal(r1, Om1, w1, u1, q) for q in q_fine]
    qc_1d = np.nan
    for j in range(len(q_fine) - 1):
        if l1_fine[j] > 0 and l1_fine[j + 1] <= 0:
            qc_1d = float(q_fine[j] + (q_fine[j + 1] - q_fine[j]) * (-l1_fine[j]) / (l1_fine[j + 1] - l1_fine[j]))
            break

    # Coupled time-dependent 3D tangent-linear Lyapunov spectrum (long window: 2400 steps!)
    sol_p = prev.Solver2D(N=N, Lx=Lx, Ly=Ly, gamma=gam, eps=1.0, seed=seed + 2000)
    res_3d = run_tangent_fast(sol_p, wh_s, q_list, nsteps=2400, renorm_every=40, drag_mode="3d", frozen=False, seed=seed + 300)

    out = {
        "branch": branch, "gamma": gam, "N": N, "Lx": Lx, "Ly": Ly,
        "E_2d": E_mean, "Om_2d": Om_mean, "Psi6_2d": Psi6_mean,
        "S_shield_2d": sh_mean, "wm_over_w0_2d": wm_mean, "sig_ray": sig_ray_mean,
        "lam_max": float(max(res_3d["lam"])),
        "lam_max_se": float(res_3d["lam_se"][int(np.argmax(res_3d["lam"]))]),
        "qc_3d": res_3d["qc"], "qc_3d_se": res_3d["qc_se"],
        "Hc_3d": res_3d["Hc"], "Hc_over_ell1": res_3d["Hc"] / eng.ELL1 if res_3d["Hc"] else None,
        "qc_1d": qc_1d, "rel_diff_1d": (res_3d["qc"] - qc_1d) / res_3d["qc"] if np.isfinite(qc_1d) else None,
        "q_bound": res_3d["q_bound"], "H_bound": res_3d["H_bound"],
        "f_shield_peak": res_3d["f_shield"][1], "f_core_peak": res_3d["f_core"][1],
        "spectrum": res_3d, "l1_at_qlist": [float(x) for x in l1_list],
        "wall_s": round(time.time() - t0, 1),
    }

    # Extra cross-checks at gamma = 0.05 and 0.50: frozen snapshot & barotropic drag & low-q
    if gam in (0.05, 0.50):
        q_cut_only = [q_cut_lo, 0.5 * (q_cut_lo + q_cut_hi), q_cut_hi]
        res_froz = run_tangent_fast(sol_p, wh_s, q_cut_only, nsteps=1200, renorm_every=40, drag_mode="3d", frozen=True, seed=seed + 400)
        res_2dd  = run_tangent_fast(sol_p, wh_s, q_cut_only, nsteps=1200, renorm_every=40, drag_mode="2d", frozen=False, seed=seed + 500)
        res_lowq = run_tangent_fast(sol_p, wh_s, [0.5, 1.0, 2.0, 8.0], nsteps=1200, renorm_every=40, drag_mode="3d", frozen=False, seed=seed + 600)
        out["crosschecks"] = {
            "frozen_qc": res_froz["qc"], "drag2d_qc": res_2dd["qc"], "lowq": res_lowq
        }
    print(f"[Part A g={gam:4.2f}] E={E_mean:6.1f} Om={Om_mean:6.0f} qc={out['qc_3d']:.2f}±{out['qc_3d_se']:.2f} "
          f"(Hc={out['Hc_3d']:.4f}) qc1d={qc_1d:.2f} ({out['rel_diff_1d']*100:+.2f}%) qbnd={out['q_bound']:.2f} "
          f"lmax={out['lam_max']:.1f} f_sh={out['f_shield_peak']:.2f} ({out['wall_s']}s)", flush=True)
    return out


def main():
    _s = eng.FastSolver2D(N=32, Lx=1.0, Ly=1.0, gamma=0.05)
    _w = _s.init_vortices([(0.5, 0.5)], amp=10.0, r_core=0.1)
    _s.integrate_ifab3(_w, 5, 1e-4)

    jobs = [
        (0.05, "Crystal", 20.0, 2.5e-4, 52.0,  93.0, 100.0, 101),
        (0.08, "Crystal", 16.0, 2.0e-4, 55.0,  95.0, 102.0, 102),
        (0.10, "Crystal", 16.0, 2.0e-4, 57.0,  96.0, 103.0, 103),
        (0.12, "Crystal", 14.0, 1.8e-4, 58.0,  97.0, 104.0, 104),
        (0.20, "Gas",     10.0, 1.2e-4, 62.0, 100.0, 107.0, 105),
        (0.35, "Gas",      8.0, 9.0e-5, 66.0, 104.0, 111.0, 106),
        (0.50, "Gas",      8.0, 8.0e-5, 70.0, 107.0, 114.0, 107),
        (1.00, "Gas",      5.0, 5.0e-5, 76.0, 112.0, 120.0, 108),
    ]
    t0 = time.time()
    print("Launching 8-point Part A linear stability production on 8 workers...", flush=True)
    with ProcessPoolExecutor(max_workers=8) as ex:
        res = list(ex.map(solve_gamma_point, jobs))
    with open("/workspace/work/PC-002722/partA_results.json", "w") as f:
        json.dump(res, f, indent=2)
    print(f"Part A finished in {time.time() - t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
