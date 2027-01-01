#!/usr/bin/env python3
"""
Production 3D incompressible Navier-Stokes DNS driver for PC-002716:
Quadratic height scaling of residual forward energy flux in thin-layer turbulence.

Runs systematic multi-seed, genuinely resolved 3D pseudospectral DNS campaigns:
  - batch1:
      * grid_kH16: Grid-refinement ladder at k_H=16, Re_H~4 (128^2x12 to 256^2x20, +fp64 check)
      * grid_kH24: Grid-refinement ladder at k_H=24, Re_H~4 (160^2x10, 256^2x16, 320^2x16)
      * sweep_p1_ReH4: Resolved constant-Re_H~4 height sweep k_H in {10,12,16,20,24,32} (k_max > k_nu)
      * sweep_ReH_kH16: Re_H scan at k_H=16 (Re_H in {1.6, 2.0, 2.8, 4.0, 6.2})
      * sweep_ReH_kH12: Re_H scan at k_H=12 (Re_H in {2.0, 4.0, 6.3})
      * drag_linear: Uniform linear Ekman drag check at k_H=16 (alpha=1.2)
  - batch2:
      * ultra_384: Ultra-resolved 384^2x16 runs at k_H=24,32 (Re_H~4) and k_H=32 (p=2)
      * sweep_p2_ReH50: Resolved biharmonic (p=2, Re_H^(2)~50) height sweep k_H in {10,12,16,20,24,32}
      * p2_checks: Biharmonic grid-refinement and Re_H^(2) sensitivity at k_H=16 (Re_H^(2)=16, 50, 120)
  - batch3:
      * sweep_p1_ReH6: Resolved constant-Re_H~6.3 height sweep k_H in {10,12,16,20,24} (up to 320^2x16, k_max > 1.7*k_nu)
      * p2_checks: Higher-Re_H^(2)~120 biharmonic check at k_H=16 (288^2x16)
      * kf6_checks: Resolved forcing-scale invariance checks k_f=6 at k_H=24 (256^2x16) and k_H=30 (288^2x16, k_max=95 > k_nu=59)

Each run writes its complete raw output (parameters, seed, resolution diagnostics,
full stationary time series, averaged spectra, and summary budgets) atomically to
<out_dir>/<run_id>.json, and updates <out_dir>/production_summary.csv.

Dependencies: Python 3 standard library + numpy + scipy ONLY.
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from thin_layer_dns import ThinLayerDNS


def build_run_catalog():
    """Return list of all production run specifications with explicit parameters and seeds."""
    runs = []

    def add(
        run_id, batch, group, Nx, Nz, k_H, nu, seeds,
        p=1, kf=4.0, drag_type="hypo2", alpha=18.0,
        t_eq=3.5, t_avg=8.5, diag_dt=0.25, precision="fp32",
        E2d_init=1.0, E3d_init=0.08,
    ):
        for s in seeds:
            rid = f"{run_id}_s{s}" if len(seeds) > 1 or precision == "fp32" else f"{run_id}_s{s}"
            runs.append(dict(
                run_id=rid,
                base_id=run_id,
                batch=batch,
                group=group,
                Nx=Nx,
                Ny=Nx,
                Nz=Nz,
                k_H=float(k_H),
                nu=float(nu),
                p=int(p),
                eps0=1.0,
                kf=float(kf),
                dkf=0.5,
                drag_type=drag_type,
                alpha=float(alpha),
                seed=int(s),
                t_eq=float(t_eq),
                t_avg=float(t_avg),
                diag_dt=float(diag_dt),
                precision=precision,
                E2d_init=float(E2d_init),
                E3d_init=float(E3d_init),
            ))

    # =========================================================================
    # BATCH 1: Core resolved p=1 height sweep, grid refinements, Re_H scans
    # =========================================================================
    # 1a. Grid refinement ladder at k_H=16, Re_H~4.0 (p=1, nu=2.5e-3)
    add("p1_kH16_ReH4_128x12", "batch1", "grid_kH16", 128, 12, 16.0, 2.5e-3, [101, 102, 103], t_eq=3.5, t_avg=10.0)
    add("p1_kH16_ReH4_128x12_fp64", "batch1", "grid_kH16", 128, 12, 16.0, 2.5e-3, [101], t_eq=3.5, t_avg=10.0, precision="fp64")
    add("p1_kH16_ReH4_192x12", "batch1", "grid_kH16", 192, 12, 16.0, 2.5e-3, [101, 102, 103], t_eq=3.5, t_avg=10.0)
    add("p1_kH16_ReH4_192x16", "batch1", "grid_kH16", 192, 16, 16.0, 2.5e-3, [101, 102, 103], t_eq=3.5, t_avg=10.0)
    # 256^2x16 is BOTH grid_kH16 and primary sweep_p1_ReH4 point (kmax_h=85, kmax_z=80, kmax*eta3d~1.15)
    add("p1_kH16_ReH4_256x16", "batch1", "sweep_p1_ReH4", 256, 16, 16.0, 2.5e-3, [101, 102, 103], t_eq=3.5, t_avg=9.0)
    add("p1_kH16_ReH4_256x20", "batch1", "grid_kH16", 256, 20, 16.0, 2.5e-3, [101, 102], t_eq=3.5, t_avg=8.5)

    # 1b. Grid refinement ladder at k_H=24, Re_H~4.0 (p=1, nu=1.1e-3)
    add("p1_kH24_ReH4_160x10", "batch1", "grid_kH24", 160, 10, 24.0, 1.1e-3, [201, 202, 203], t_eq=3.5, t_avg=10.0)
    add("p1_kH24_ReH4_256x16", "batch1", "grid_kH24", 256, 16, 24.0, 1.1e-3, [201, 202, 203], t_eq=3.5, t_avg=9.0)
    add("p1_kH24_ReH4_320x16", "batch1", "sweep_p1_ReH4", 320, 16, 24.0, 1.1e-3, [201, 202, 203], t_eq=3.5, t_avg=8.0)

    # 1c. Remaining points of resolved constant-Re_H~4.0 height sweep (p=1)
    add("p1_kH10_ReH4_192x20", "batch1", "sweep_p1_ReH4", 192, 20, 10.0, 6.3e-3, [301, 302, 303], t_eq=3.5, t_avg=10.0)
    add("p1_kH12_ReH4_192x20", "batch1", "sweep_p1_ReH4", 192, 20, 12.0, 4.4e-3, [311, 312, 313], t_eq=3.5, t_avg=10.0)
    add("p1_kH20_ReH4_288x16", "batch1", "sweep_p1_ReH4", 288, 16, 20.0, 1.58e-3, [321, 322, 323], t_eq=3.5, t_avg=8.5)
    # k_H=32 at 256^2x16 (kmax_h=85 > k_nu_2d=64) in batch1; 384^2x16 (kmax_h=127 = 2*k_nu_2d) in batch2
    add("p1_kH32_ReH4_256x16", "batch1", "grid_kH32", 256, 16, 32.0, 6.2e-4, [331, 332], t_eq=3.5, t_avg=8.0)

    # 1d. Re_H sweeps at k_H=16 and k_H=12 (p=1)
    add("p1_kH16_ReH16_192x16", "batch1", "sweep_ReH_kH16", 192, 16, 16.0, 6.5e-3, [401, 402], t_eq=3.5, t_avg=10.0)
    add("p1_kH16_ReH20_192x16", "batch1", "sweep_ReH_kH16", 192, 16, 16.0, 5.0e-3, [403, 404], t_eq=3.5, t_avg=10.0)
    add("p1_kH16_ReH28_192x16", "batch1", "sweep_ReH_kH16", 192, 16, 16.0, 3.5e-3, [405, 406], t_eq=3.5, t_avg=10.0)
    add("p1_kH16_ReH62_320x20", "batch1", "sweep_ReH_kH16", 320, 20, 16.0, 1.6e-3, [411, 412, 413], t_eq=3.5, t_avg=8.0)

    add("p1_kH12_ReH20_192x20", "batch1", "sweep_ReH_kH12", 192, 20, 12.0, 8.8e-3, [418, 419], t_eq=3.5, t_avg=10.0)
    add("p1_kH12_ReH63_256x24", "batch1", "sweep_ReH_kH12", 256, 24, 12.0, 2.8e-3, [421, 422, 423], t_eq=3.5, t_avg=8.5)

    # 1e. Linear Ekman drag check (van Kan 2024 Eq. 1)
    add("p1_kH16_lin_192x16", "batch1", "drag_linear", 192, 16, 16.0, 2.5e-3, [601, 602],
        drag_type="linear", alpha=1.2, t_eq=3.0, t_avg=8.0, E2d_init=0.2, E3d_init=0.05)

    # =========================================================================
    # BATCH 2: Ultra-resolved 384^2x16 runs + resolved biharmonic (p=2) suite
    # =========================================================================
    # 2a. Ultra-resolved 384^2x16 at k_H=24 (kmax*eta3d >= 1.0) and k_H=32 (kmax_h=127 = 2*k_nu_2d)
    add("p1_kH24_ReH4_384x16", "batch2", "grid_kH24", 384, 16, 24.0, 1.1e-3, [201, 202], t_eq=3.5, t_avg=8.0)
    add("p1_kH32_ReH4_384x16", "batch2", "sweep_p1_ReH4", 384, 16, 32.0, 6.2e-4, [331, 332, 333], t_eq=3.5, t_avg=7.5)

    # 2b. Resolved biharmonic (p=2, Re_H^(2)~50) height sweep (ALL k_max >= k_nu_3d^(2))
    add("p2_kH10_ReH50_192x20", "batch2", "sweep_p2_ReH50", 192, 20, 10.0, 5.0e-6, [501, 502, 503], p=2, t_eq=3.5, t_avg=9.5)
    add("p2_kH12_ReH50_192x20", "batch2", "sweep_p2_ReH50", 192, 20, 12.0, 2.43e-6, [511, 512, 513], p=2, t_eq=3.5, t_avg=9.5)
    add("p2_kH16_ReH50_192x16", "batch2", "p2_checks", 192, 16, 16.0, 7.7e-7, [521, 522], p=2, t_eq=3.5, t_avg=9.5)
    add("p2_kH16_ReH50_256x16", "batch2", "sweep_p2_ReH50", 256, 16, 16.0, 7.7e-7, [521, 522, 523], p=2, t_eq=3.5, t_avg=9.0)
    add("p2_kH16_ReH16_256x16", "batch2", "p2_checks", 256, 16, 16.0, 2.4e-6, [525, 526], p=2, t_eq=3.5, t_avg=9.0)
    add("p2_kH20_ReH50_256x16", "batch2", "sweep_p2_ReH50", 256, 16, 20.0, 3.15e-7, [531, 532, 533], p=2, t_eq=3.5, t_avg=8.5)
    add("p2_kH24_ReH50_320x16", "batch2", "sweep_p2_ReH50", 320, 16, 24.0, 1.52e-7, [541, 542, 543], p=2, t_eq=3.5, t_avg=8.0)
    add("p2_kH32_ReH50_384x16", "batch2", "sweep_p2_ReH50", 384, 16, 32.0, 4.8e-8, [551, 552], p=2, t_eq=3.5, t_avg=7.5)

    # =========================================================================
    # BATCH 3: Resolved Re_H~6.3 sweep, high-Re_H^(2) check, resolved k_f=6 checks
    # =========================================================================
    add("p1_kH10_ReH63_256x24", "batch3", "sweep_p1_ReH6", 256, 24, 10.0, 4.0e-3, [431, 432], t_eq=3.0, t_avg=6.5)
    add("p1_kH20_ReH63_288x16", "batch3", "sweep_p1_ReH6", 288, 16, 20.0, 1.0e-3, [441, 442], t_eq=3.0, t_avg=6.5)
    add("p1_kH24_ReH63_320x16", "batch3", "sweep_p1_ReH6", 320, 16, 24.0, 7.0e-4, [451, 452], t_eq=3.0, t_avg=6.5)
    add("p2_kH16_ReH120_288x16", "batch3", "p2_checks", 288, 16, 16.0, 3.2e-7, [528], p=2, t_eq=3.0, t_avg=6.5)
    add("p1_kf6_kH24_ReH4_256x16", "batch3", "kf6_checks", 256, 16, 24.0, 1.43e-3, [611], kf=6.0, t_eq=2.5, t_avg=6.0)
    add("p1_kf6_kH30_ReH4_288x16", "batch3", "kf6_checks", 288, 16, 30.0, 9.2e-4, [621, 622], kf=6.0, t_eq=2.5, t_avg=6.0)

    return runs


def execute_single_run(spec, out_dir_str):
    out_dir = Path(out_dir_str)
    out_path = out_dir / f"{spec['run_id']}.json"
    tmp_path = out_dir / f".{spec['run_id']}.json.tmp"

    sim = ThinLayerDNS(
        Nx=spec["Nx"],
        Ny=spec["Ny"],
        Nz=spec["Nz"],
        k_H=spec["k_H"],
        nu=spec["nu"],
        p=spec["p"],
        eps0=spec["eps0"],
        kf=spec["kf"],
        dkf=spec["dkf"],
        drag_type=spec["drag_type"],
        alpha=spec["alpha"],
        seed=spec["seed"],
        workers=1,
        precision=spec["precision"],
    )
    sim.init_random(E2d=spec["E2d_init"], E3d=spec["E3d_init"])
    res = sim.run(
        t_eq=spec["t_eq"],
        t_avg=spec["t_avg"],
        diag_dt=spec["diag_dt"],
        cfl=0.32,
        record_pre_eq=False,
        include_spectra=True,
    )
    payload = dict(
        run_id=spec["run_id"],
        base_id=spec["base_id"],
        batch=spec["batch"],
        group=spec["group"],
        params=res["params"],
        summary=res["summary"],
        spectra=res["spectra"],
        timeseries=res["timeseries"],
    )
    with open(tmp_path, "w") as f:
        json.dump(payload, f)
    tmp_path.replace(out_path)
    return spec["run_id"], res["summary"]


def write_summary_csv(out_dir: Path):
    rows = []
    for p in sorted(out_dir.glob("*.json")):
        if p.name.startswith(".") or p.name == "production_manifest.json":
            continue
        with open(p) as f:
            d = json.load(f)
        pr = d["params"]
        sm = d["summary"]
        rows.append(dict(
            run_id=d["run_id"],
            base_id=d["base_id"],
            batch=d["batch"],
            group=d["group"],
            p=pr["p"],
            Nx=pr["Nx"],
            Ny=pr["Ny"],
            Nz=pr["Nz"],
            kf=pr["kf"],
            k_H=pr["k_H"],
            H_over_lf=sm["H_over_lf"],
            nu=pr["nu"],
            drag_type=pr["drag_type"],
            alpha=pr["alpha"],
            seed=pr["seed"],
            precision=pr["precision"],
            t_eq=pr["t_eq"],
            t_avg=pr["t_avg"],
            Re_H=sm["Re_H"],
            eps=sm["eps"],
            eta=sm["eta"],
            Pi_over_eps=sm["Pi_over_eps"],
            Pi_norm=sm["Pi_norm"],
            Pi_norm_se_acf=sm["Pi_norm_se_acf"],
            Pi_norm_tau_int=sm["Pi_norm_tau_int"],
            Dnu_norm=sm["Dnu_norm"],
            Dnu_norm_se_acf=sm["Dnu_norm_se_acf"],
            D3d_norm=sm["D3d_norm"],
            D2dlt_norm=sm["D2dlt_norm"],
            Tlt_norm=sm["Tlt_norm"],
            Tge_over_Tlt=sm["Tge_over_Tlt"],
            Tlow_over_Tlt=sm["Tlow_over_Tlt"],
            f_Z_lt_3d=sm["f_Z_lt_3d"],
            f_Z_alpha=sm["f_Z_alpha"],
            keff_lt=sm["keff_lt"],
            E_tot=sm["E_tot"],
            E_3d=sm["E_3d"],
            E_k1_frac=sm["E_k1_frac"],
            L_alpha_over_L=sm["L_alpha_over_L"],
            L_alpha_over_lf=sm["L_alpha_over_lf"],
            k_max_h=sm["k_max_h"],
            k_max_z=sm["k_max_z"],
            k_nu_2d=sm["k_nu_2d"],
            k_nu_3d=sm["k_nu_3d"],
            kmax_h_over_knu2d=sm["kmax_h_over_knu2d"],
            kmax_h_eta3d=sm["kmax_h_eta3d"],
            kmax_z_eta3d=sm["kmax_z_eta3d"],
            errE=sm["errE"],
            errZlt=sm["errZlt"],
            errPi=sm["errPi"],
            errPi_dyn=sm["errPi_dyn"],
            n_steps=sm["n_steps"],
            wall_s=sm["wall_s"],
        ))
    if not rows:
        return
    csv_path = out_dir / "production_summary.csv"
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description="Run PC-002716 3D thin-layer DNS production suite.")
    ap.add_argument("--batch", default="batch1", choices=["batch1", "batch2", "batch3", "all"])
    ap.add_argument("--group", default=None, help="Optional filter by group name")
    ap.add_argument("--run-id", default=None, help="Optional substring filter on run_id")
    ap.add_argument("--workers", type=int, default=8, help="Concurrent single-thread DNS processes")
    ap.add_argument("--out-dir", default=str(SCRIPT_DIR / "data"), help="Output directory for raw JSON/CSV")
    ap.add_argument("--overwrite", action="store_true", help="Re-run even if output JSON exists")
    ap.add_argument("--list", action="store_true", help="List matching runs and exit")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    catalog = build_run_catalog()
    selected = []
    for spec in catalog:
        if args.batch != "all" and spec["batch"] != args.batch:
            continue
        if args.group and spec["group"] != args.group:
            continue
        if args.run_id and args.run_id not in spec["run_id"]:
            continue
        if not args.overwrite and (out_dir / f"{spec['run_id']}.json").exists():
            continue
        selected.append(spec)

    if args.list:
        print(f"Matched {len(selected)} runs (out of {len(catalog)} total):")
        for s in selected:
            print(f"  {s['run_id']:32s} | {s['batch']} {s['group']:16s} | {s['Nx']}x{s['Ny']}x{s['Nz']} p={s['p']} kH={s['k_H']} nu={s['nu']:.2e} seed={s['seed']}")
        return

    print(f"Launching {len(selected)} DNS runs with {args.workers} concurrent workers -> {out_dir}", flush=True)
    if not selected:
        write_summary_csv(out_dir)
        print("Nothing left to run; summary CSV updated.", flush=True)
        return

    # Schedule largest grids first so long runs start immediately and don't form a tail
    selected.sort(key=lambda s: -(s["Nx"] * s["Ny"] * s["Nz"] * (s["t_eq"] + s["t_avg"]) * (2 if s["precision"] == "fp64" else 1)))

    t_all = time.perf_counter()
    done = 0
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(execute_single_run, s, str(out_dir)): s for s in selected}
        for fut in as_completed(futs):
            spec = futs[fut]
            rid, sm = fut.result()
            done += 1
            write_summary_csv(out_dir)
            print(
                f"[{done:2d}/{len(selected):2d}] {rid:30s} | "
                f"ReH={sm['Re_H']:5.2f} Pi={sm['Pi_norm']:.4f}+-{sm['Pi_norm_se_acf']:.4f} "
                f"Dnu={sm['Dnu_norm']:.4f} D2d<={sm['D2dlt_norm']:.4f} "
                f"keff={sm['keff_lt']:4.2f} kmax/knu2d={sm['kmax_h_over_knu2d']:.2f} "
                f"keta={sm['kmax_h_eta3d']:.2f}/{sm['kmax_z_eta3d']:.2f} "
                f"errE={sm['errE']:.3f} errPi={sm['errPi']:.3f} ({sm['wall_s']:.0f}s)",
                flush=True,
            )

    print(f"Completed {done} runs in {time.perf_counter() - t_all:.1f} s.", flush=True)


if __name__ == "__main__":
    main()
