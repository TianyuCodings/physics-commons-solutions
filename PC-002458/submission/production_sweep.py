#!/usr/bin/env python3
"""
Production high-resolution 4-grid convergence sweep generator for PC-002458.
Reproduces production_data.json (including 240x120 and 320x160 clustered and uniform grids
on both the near-critical L0 = 0.80625 and supercritical L0 = 0.95 branches).

Uses only Python 3 stdlib, numpy, and scipy (imports solver directly from verify.py).
Run with e.g. OMP_NUM_THREADS=16 OPENBLAS_NUM_THREADS=8 python3 production_sweep.py.
"""
import json
import pathlib
import time
import numpy as np

from verify import (
    StretchedAxisymEVSolver,
    analyze_2d_light_rings,
    compute_exact_flux_growth_rate,
    fast_global_zero_mode,
    solve_interior_mode,
)


def run_near_critical():
    E0_seq = [0.90, 0.85, 0.80, 0.75, 0.70, 0.67, 0.66, 0.63, 0.61, 0.59, 0.57, 0.56, 0.55]
    rep = {0.80, 0.67, 0.66, 0.61, 0.59, 0.57, 0.56, 0.55}
    mode_targets = {0.59: [3, 4], 0.57: [2, 3, 4], 0.56: [2, 3, 4], 0.55: [2, 3]}
    out = {}
    for Nx, Nth in [(96, 48), (160, 80), (240, 120), (320, 160)]:
        name = f"unif_{Nx}x{Nth}"
        sv = StretchedAxisymEVSolver(Nx=Nx, Nth=Nth, r_s=1.8, A_r=0.0, kappa=1.0)
        init = None
        gres = {}
        for E0 in E0_seq:
            d = sv.solve(E0=E0, L0=0.80625, rotating=True, init=init, tol=1e-9)
            assert d["res"] < 1e-8
            init = (d["nu"], d["B"], d["mu"], d["om"])
            if E0 in rep:
                m0, info = fast_global_zero_mode(sv, d)
                _, lr_m, gmax = analyze_2d_light_rings(sv, d)
                entry = dict(
                    res=float(d["res"]), J=float(d["J"]), j0=float(d["j0"]), Eb=float(d["Eb"]),
                    Gamma=float(d["Gamma"]), m0=float(m0) if np.isfinite(m0) else None,
                    mc=int(info[0]) if info else None, H_m_SLR=float(lr_m[0]["H"]),
                    gmax_on_eq=bool(gmax["on_equator"]), modes={},
                )
                if Nx >= 160 and E0 in mode_targets:
                    for m in mode_targets[E0]:
                        Om_R, psi_2d, loc = solve_interior_mode(sv, d, m, m0, lr_m[0]["H"])
                        rates = compute_exact_flux_growth_rate(sv, d, m, Om_R, psi_2d, (4.0, 6.0, 8.0))
                        oi = [float(v) for _, v in rates]
                        entry["modes"][str(m)] = dict(
                            Om_R=float(Om_R), loc=float(loc), Om_I=oi,
                            spread_pct=float(100.0 * (max(oi) - min(oi)) / np.mean(oi)),
                            tau_6=float(1.0 / oi[1]),
                        )
                gres[f"{E0:.2f}"] = entry
        out[name] = gres
    return out


def run_supercritical_clustered():
    clust_kw = dict(r_s=1.8, r_c=1.44, A_r=5.0, sig_x=0.07, kappa=5.0)
    E0_seq = [0.90, 0.85, 0.80, 0.75, 0.70, 0.67, 0.66, 0.65, 0.63, 0.61, 0.60, 0.59, 0.58, 0.575, 0.57, 0.565, 0.56]
    rep = {0.80, 0.67, 0.66, 0.65, 0.63, 0.61, 0.60, 0.59, 0.58, 0.575, 0.57, 0.565, 0.56}
    mode_targets = {0.61: [17, 18, 19, 20, 21, 22], 0.59: [14, 15, 16, 17, 18, 19, 20],
                    0.58: [14, 15, 16], 0.57: [14, 15, 16, 18, 19, 20]}
    out = {}
    for Nx, Nth in [(120, 60), (160, 80), (240, 120), (320, 160)]:
        name = f"clust_{Nx}x{Nth}"
        sv = StretchedAxisymEVSolver(Nx=Nx, Nth=Nth, **clust_kw)
        init = None
        gres = {}
        for E0 in E0_seq:
            d = sv.solve(E0=E0, L0=0.95, rotating=True, init=init, tol=1e-9)
            if d["res"] >= 1e-8:
                d = sv.solve(E0=E0, L0=0.95, rotating=True, init=(d["nu"], d["B"], d["mu"], d["om"]),
                             damp=0.25, max_iter=100, tol=1e-9, aa_depth=5, polish_nk=True)
            assert d["res"] < 1e-8
            init = (d["nu"], d["B"], d["mu"], d["om"])
            if E0 in rep:
                m0, info = fast_global_zero_mode(sv, d)
                _, lr_m, gmax = analyze_2d_light_rings(sv, d)
                entry = dict(
                    res=float(d["res"]), J=float(d["J"]), j0=float(d["j0"]), Eb=float(d["Eb"]),
                    Gamma=float(d["Gamma"]), mat=int(d["n_mat"]), ergo=int(d["n_ergo"]),
                    m0=float(m0) if np.isfinite(m0) else None, mc=int(info[0]) if info else None,
                    H_m_SLR=float(lr_m[0]["H"]), gmax_on_eq=bool(gmax["on_equator"]), modes={},
                )
                if Nx >= 160 and E0 in mode_targets:
                    for m in mode_targets[E0]:
                        if m0 is not None and m <= m0:
                            continue
                        Om_R, psi_2d, loc = solve_interior_mode(sv, d, m, m0, lr_m[0]["H"])
                        rates = compute_exact_flux_growth_rate(sv, d, m, Om_R, psi_2d, (4.0, 6.0, 8.0))
                        oi = [float(v) for _, v in rates]
                        entry["modes"][str(m)] = dict(Om_R=float(Om_R), loc=float(loc), Om_I=oi, tau_6=float(1.0 / oi[1]))
                gres[f"{E0:.3f}"] = entry
        out[name] = gres
    return out


def run_supercritical_uniform():
    E0_seq = [0.90, 0.85, 0.80, 0.75, 0.70, 0.67, 0.66, 0.65, 0.63, 0.61, 0.60, 0.59, 0.58]
    rep = {0.66, 0.65, 0.63, 0.61, 0.60, 0.59, 0.58}
    out = {}
    for Nx, Nth in [(96, 48), (160, 80), (240, 120), (320, 160)]:
        name = f"unif_{Nx}x{Nth}"
        sv = StretchedAxisymEVSolver(Nx=Nx, Nth=Nth, r_s=1.8, A_r=0.0, kappa=1.0)
        init = None
        gres = {}
        for E0 in E0_seq:
            d = sv.solve(E0=E0, L0=0.95, rotating=True, init=init, tol=1e-9)
            if d["res"] >= 1e-8:
                d = sv.solve(E0=E0, L0=0.95, rotating=True, init=(d["nu"], d["B"], d["mu"], d["om"]),
                             damp=0.25, max_iter=100, tol=1e-9, aa_depth=5, polish_nk=True)
            assert d["res"] < 1e-8
            init = (d["nu"], d["B"], d["mu"], d["om"])
            if E0 in rep:
                m0, info = fast_global_zero_mode(sv, d)
                _, lr_m, _ = analyze_2d_light_rings(sv, d)
                gres[f"{E0:.2f}"] = dict(
                    res=float(d["res"]), J=float(d["J"]), j0=float(d["j0"]), Eb=float(d["Eb"]),
                    Gamma=float(d["Gamma"]), mat=int(d["n_mat"]), ergo=int(d["n_ergo"]),
                    m0=float(m0), mc=int(info[0]), H_m_SLR=float(lr_m[0]["H"]),
                )
        out[name] = gres
    return out


def main():
    t0 = time.time()
    data = {
        "metadata": {
            "description": "High-resolution 4-grid convergence production tables for PC-2458",
            "clust_params_L0_095": {"r_s": 1.8, "r_c": 1.44, "A_r": 5.0, "sig_x": 0.07, "kappa": 5.0},
            "unif_params": {"r_s": 1.8, "A_r": 0.0, "kappa": 1.0},
        },
        "near_critical_L0_080625": run_near_critical(),
        "supercritical_L0_095_clustered": run_supercritical_clustered(),
        "supercritical_L0_095_uniform": run_supercritical_uniform(),
    }
    out_path = pathlib.Path(__file__).resolve().parent / "production_data.json"
    out_path.write_text(json.dumps(data, indent=2))
    print(f"Wrote {out_path} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
