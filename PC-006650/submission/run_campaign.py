#!/usr/bin/env python3
"""
run_campaign.py — Reproducible Production & Convergence PIC Campaign Driver
for Physics Commons Problem PC-006650.

Executes pic2d_rad_v2.py across all 32 simulations covering:
  - Stage 1 (30 runs):
      * Primary 6-point magnetization scan (P01..P06, sigma in [2.72, 87.15], 512x256, 12 ppc)
      * Cooling rescaling & mechanism audit (K01..K06: unscaled C104 vs C104_scaled_L,
        uncooled, fixed_cool_ratio, synchrotron + external IC)
      * Constant-lambda asymptotic series (T01, T02)
      * Zero-guide-field p-e scan (A01..A03), guide-field scan (A04, A05), and
        matched-sigma_hot cooled pair-plasma controls (A06, A07)
      * Box-size intermediate convergence at 3 magnetizations (B01..B03, Lx=8000 d_e0, 800x400)
      * Particle-per-cell convergence (PPC01..PPC06: 8 and 32 ppc at 3 magnetizations)
  - Stage 2 (2 full-box convergence runs matching Zhang et al. 2024's exact 16000x8000 d_e0 box
    with unscaled physical C104=200 at 2 magnetizations: FB01 at sigma=5.45, FB02 at fiducial sigma=21.79)

Every run logs its full CLI command, exact time step dt = cfl * dx, and saves a
compact per-run JSON file in <out-dir>/<name>.json.
"""

import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PIC_SCRIPT = os.path.join(SCRIPT_DIR, "pic2d_rad_v2.py")


def build_run_table():
    """Return list of run specification dicts with explicit physical & numerical inputs."""
    runs = []

    def add(stage, name, sigma_e, nx, nz, Lx, nppc, bg=0.2, C104=200.0,
            rad_mode="C104_scaled_L", ic_ratio=0.0, lam=0.0, m_ratio=1836.0,
            theta_e=100.0, cfl=0.50, t_end=2.5, snap_dt=0.05, n_filter=2,
            pert_amp=0.04, seed=42, threads=1, group=""):
        runs.append({
            "stage": stage, "group": group, "name": name,
            "sigma_e": sigma_e, "m_ratio": m_ratio, "bg": bg, "theta_e": theta_e,
            "C104": C104, "rad_mode": rad_mode, "ic_ratio": ic_ratio,
            "Lx": Lx, "nx": nx, "nz": nz, "dx": Lx / nx,
            "cfl": cfl, "dt": cfl * (Lx / nx), "nppc": nppc, "lam": lam,
            "n_filter": n_filter, "pert_amp": pert_amp, "t_end": t_end,
            "snap_dt": snap_dt, "seed": seed, "threads": threads,
        })

    # =========================================================================
    # STAGE 1: Primary scan, cooling audit, ablations, intermediate box & ppc
    # =========================================================================
    # 1A. Primary 6-point magnetization scan (512x256, Lx=5120 d_e0, 12 ppc, C104_scaled_L)
    for idx_s, (nm, se) in enumerate([
        ("P01_sig2.7",  5000.0),
        ("P02_sig5.4",  10000.0),
        ("P03_sig10.9", 20000.0),
        ("P04_sig21.8", 40000.0),
        ("P05_sig43.6", 80000.0),
        ("P06_sig87.1", 160000.0),
    ]):
        add(1, nm, sigma_e=se, nx=512, nz=256, Lx=5120.0, nppc=12,
            rad_mode="C104_scaled_L", cfl=0.50, t_end=2.5, seed=101 + idx_s, group="primary")

    # 1B. Cooling rescaling & mechanism audit (direct C104 vs C104_scaled_L, none, fixcool, synch+IC)
    add(1, "K01_sig21.8_unscaledC104", sigma_e=40000.0, nx=512, nz=256, Lx=5120.0, nppc=12,
        rad_mode="C104", cfl=0.50, t_end=2.5, seed=201, group="cooling")
    add(1, "K02_sig87.1_unscaledC104", sigma_e=160000.0, nx=512, nz=256, Lx=5120.0, nppc=12,
        rad_mode="C104", cfl=0.50, t_end=2.5, seed=202, group="cooling")
    add(1, "K03_sig21.8_nocool", sigma_e=40000.0, nx=512, nz=256, Lx=5120.0, nppc=12,
        C104=0.0, rad_mode="none", cfl=0.50, t_end=2.5, seed=203, group="cooling")
    add(1, "K04_sig87.1_nocool", sigma_e=160000.0, nx=512, nz=256, Lx=5120.0, nppc=12,
        C104=0.0, rad_mode="none", cfl=0.50, t_end=2.5, seed=204, group="cooling")
    add(1, "K05_sig87.1_fixcool", sigma_e=160000.0, nx=512, nz=256, Lx=5120.0, nppc=12,
        rad_mode="fixed_cool_ratio", cfl=0.50, t_end=2.5, seed=205, group="cooling")
    add(1, "K06_sig21.8_synchic", sigma_e=40000.0, nx=512, nz=256, Lx=5120.0, nppc=12,
        rad_mode="C104_scaled_L", ic_ratio=1.0, cfl=0.50, t_end=2.5, seed=206, group="cooling")

    # 1C. Constant-lambda/Lz asymptotic series (lam = 60 d_e0 fixed across sigma=5.45, 21.79, 87.15)
    # Note: P02_sig5.4 already has lam = 0.6*sqrt(10000) = 60 d_e0!
    add(1, "T01_sig21.8_thinlam", sigma_e=40000.0, nx=512, nz=256, Lx=5120.0, nppc=12,
        lam=60.0, rad_mode="C104_scaled_L", cfl=0.50, t_end=2.5, seed=301, group="thinlam")
    add(1, "T02_sig87.1_thinlam", sigma_e=160000.0, nx=512, nz=256, Lx=5120.0, nppc=12,
        lam=60.0, rad_mode="C104_scaled_L", cfl=0.50, t_end=2.5, seed=302, group="thinlam")

    # 1D. Mechanistic ablations (bg=0 scan, bg scan at sig=21.8, pair-plasma collapse controls)
    add(1, "A01_bg0_s5.4",  sigma_e=10000.0,  nx=512, nz=256, Lx=5120.0, nppc=8, bg=0.0,
        rad_mode="C104_scaled_L", cfl=0.50, t_end=2.5, seed=401, group="ablation")
    add(1, "A02_bg0_s21.8", sigma_e=40000.0,  nx=512, nz=256, Lx=5120.0, nppc=8, bg=0.0,
        rad_mode="C104_scaled_L", cfl=0.50, t_end=2.5, seed=402, group="ablation")
    add(1, "A03_bg0_s87.1", sigma_e=160000.0, nx=512, nz=256, Lx=5120.0, nppc=8, bg=0.0,
        rad_mode="C104_scaled_L", cfl=0.50, t_end=2.5, seed=403, group="ablation")
    add(1, "A04_bg01_s21.8", sigma_e=40000.0, nx=512, nz=256, Lx=5120.0, nppc=12, bg=0.1,
        rad_mode="C104_scaled_L", cfl=0.50, t_end=2.5, seed=404, group="ablation")
    add(1, "A05_bg03_s21.8", sigma_e=40000.0, nx=512, nz=256, Lx=5120.0, nppc=12, bg=0.3,
        rad_mode="C104_scaled_L", cfl=0.50, t_end=2.5, seed=405, group="ablation")
    # Pair-plasma controls (m_p/m_e=1, theta_e=theta_p=1 => h=4.3704, 2h=8.7409; sigma_e=140.1 => sigma_hot=16.03 matching fiducial!)
    add(1, "A06_pair_bg0_cool",  sigma_e=140.1, m_ratio=1.0, theta_e=1.0, nx=512, nz=256, Lx=400.0,
        nppc=8, bg=0.0, rad_mode="fixed_cool_ratio", cfl=0.50, t_end=2.5, seed=406, group="pair")
    add(1, "A07_pair_bg02_cool", sigma_e=140.1, m_ratio=1.0, theta_e=1.0, nx=512, nz=256, Lx=400.0,
        nppc=8, bg=0.2, rad_mode="fixed_cool_ratio", cfl=0.50, t_end=2.5, seed=407, group="pair")

    # 1E. Intermediate box-size convergence (Lx=8000 d_e0, 800x400, dx=10 d_e0) at 3 magnetizations
    for idx_b, (nm, se) in enumerate([
        ("B01_sig5.4_Lx8k",  10000.0),
        ("B02_sig21.8_Lx8k", 40000.0),
        ("B03_sig87.1_Lx8k", 160000.0),
    ]):
        add(1, nm, sigma_e=se, nx=800, nz=400, Lx=8000.0, nppc=8,
            rad_mode="C104_scaled_L", cfl=0.55, t_end=2.5, seed=501 + idx_b, group="conv_box")

    # 1F. PPC convergence (8 ppc and 32 ppc at 3 magnetizations; 12 ppc already in P02, P04, P06)
    for idx_p, (nm, se, nppc) in enumerate([
        ("PPC01_sig5.4_ppc8",   10000.0,  8),
        ("PPC02_sig21.8_ppc8",  40000.0,  8),
        ("PPC03_sig87.1_ppc8",  160000.0, 8),
        ("PPC04_sig5.4_ppc32",  10000.0,  32),
        ("PPC05_sig21.8_ppc32", 40000.0,  32),
        ("PPC06_sig87.1_ppc32", 160000.0, 32),
    ]):
        add(1, nm, sigma_e=se, nx=512, nz=256, Lx=5120.0, nppc=nppc,
            rad_mode="C104_scaled_L", cfl=0.50, t_end=2.5, seed=601 + idx_p, group="conv_ppc")

    # =========================================================================
    # STAGE 2: Full Zhang et al. (2024) 16000x8000 d_e0 Box with Unscaled Physical C104=200
    #          at 2 magnetizations (sigma=5.45 and fiducial sigma=21.79)
    # =========================================================================
    for idx_f, (nm, se, bgv) in enumerate([
        ("FB01_sig5.4_Lx16k",       10000.0,  0.2),
        ("FB02_sig21.8_Lx16k",      40000.0,  0.2),
    ]):
        add(2, nm, sigma_e=se, nx=1024, nz=512, Lx=16000.0, nppc=6, bg=bgv,
            rad_mode="C104", cfl=0.60, t_end=2.5, seed=701 + idx_f, threads=1, group="fullbox_16k")

    return runs


def run_one(spec, out_dir, log_dir, resume=True):
    out_path = os.path.join(out_dir, f"{spec['name']}.json")
    log_path = os.path.join(log_dir, f"{spec['name']}.log")
    if resume and os.path.exists(out_path) and os.path.getsize(out_path) > 500:
        return spec["name"], "SKIP", 0.0

    cmd = [
        sys.executable, PIC_SCRIPT,
        "--name", spec["name"],
        "--sigma-e", str(spec["sigma_e"]),
        "--m-ratio", str(spec["m_ratio"]),
        "--bg", str(spec["bg"]),
        "--theta-e", str(spec["theta_e"]),
        "--C104", str(spec["C104"]),
        "--rad-mode", spec["rad_mode"],
        "--ic-ratio", str(spec["ic_ratio"]),
        "--Lx", str(spec["Lx"]),
        "--nx", str(spec["nx"]),
        "--nz", str(spec["nz"]),
        "--nppc", str(spec["nppc"]),
        "--cfl", str(spec["cfl"]),
        "--lam", str(spec["lam"]),
        "--n-filter", str(spec["n_filter"]),
        "--pert-amp", str(spec["pert_amp"]),
        "--t-end", str(spec["t_end"]),
        "--snap-dt", str(spec["snap_dt"]),
        "--seed", str(spec["seed"]),
        "--threads", str(spec["threads"]),
        "--out", out_path,
        "--verbose",
    ]
    env = os.environ.copy()
    th = str(spec["threads"])
    env["OMP_NUM_THREADS"] = th
    env["NUMBA_NUM_THREADS"] = th
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["MKL_NUM_THREADS"] = "1"

    t0 = time.time()
    with open(log_path, "w") as lf:
        lf.write("# CMD: " + " ".join(cmd) + "\n")
        lf.flush()
        proc = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT, env=env)
    dt = time.time() - t0
    status = "OK" if proc.returncode == 0 else f"FAIL({proc.returncode})"
    return spec["name"], status, dt


def main():
    p = argparse.ArgumentParser(description="Run PC-006650 PIC simulation campaign")
    p.add_argument("--stage", type=int, default=0, choices=[0, 1, 2], help="0=all, 1=stage1, 2=stage2")
    p.add_argument("--max-workers", type=int, default=10, help="Concurrent 1-thread processes (cgroup quota=10)")
    p.add_argument("--out-dir", type=str, default=os.path.join(SCRIPT_DIR, "outputs"))
    p.add_argument("--log-dir", type=str, default=os.path.join(SCRIPT_DIR, "logs"))
    p.add_argument("--no-resume", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--only", type=str, default="", help="Comma-separated subset of run names")
    args = p.parse_args()

    runs = build_run_table()
    if args.stage > 0:
        runs = [r for r in runs if r["stage"] == args.stage]
    if args.only:
        want = set(args.only.split(","))
        runs = [r for r in runs if r["name"] in want]

    # Sort longest-job-first (by particle-steps = nx*nz*nppc*nx*t_end/cfl) for optimal load balance!
    runs.sort(key=lambda r: -(r["nx"] * r["nz"] * r["nppc"] * r["nx"] * r["t_end"] / r["cfl"]))

    if args.dry_run:
        print(f"Planned {len(runs)} runs (max_workers={args.max_workers}):")
        print(f"{'Name':26s} {'Stg':>3s} {'Grid':>10s} {'Lx':>7s} {'dx':>5s} {'dt':>6s} {'ppc':>3s} {'sig':>6s} {'bg':>4s} {'rad_mode':>16s} {'p-steps':>9s}")
        tot_ps = 0.0
        for r in runs:
            ps = 2.0 * r["nx"] * r["nz"] * r["nppc"] * (r["t_end"] * r["nx"] / r["cfl"])
            tot_ps += ps
            print(f"{r['name']:26s} {r['stage']:3d} {r['nx']:4d}x{r['nz']:<5d} {r['Lx']:7.0f} {r['dx']:5.1f} "
                  f"{r['dt']:6.2f} {r['nppc']:3d} {r['sigma_e']/r['m_ratio']:6.2f} {r['bg']:4.2f} {r['rad_mode']:>16s} {ps:9.2e}")
        print(f"Total particle-steps: {tot_ps:.3e} (~{tot_ps/5.8e9:.1f} wall-min at 10 cores)")
        return

    os.makedirs(args.out_dir, exist_ok=True)
    os.makedirs(args.log_dir, exist_ok=True)
    print(f"Launching {len(runs)} runs with {args.max_workers} concurrent workers...", flush=True)
    t_all = time.time()
    n_ok = n_fail = n_skip = 0
    with ThreadPoolExecutor(max_workers=args.max_workers) as ex:
        futs = {ex.submit(run_one, r, args.out_dir, args.log_dir, not args.no_resume): r for r in runs}
        for fut in as_completed(futs):
            nm, st, dt = fut.result()
            if st == "OK":
                n_ok += 1
            elif st == "SKIP":
                n_skip += 1
            else:
                n_fail += 1
            print(f"  [{n_ok+n_skip+n_fail:2d}/{len(runs)}] {nm:26s} -> {st:8s} ({dt/60:.1f} min) [elap={(time.time()-t_all)/60:.1f}m]", flush=True)
    print(f"Campaign complete: OK={n_ok}, SKIP={n_skip}, FAIL={n_fail} in {(time.time()-t_all)/60:.1f} min", flush=True)
    if n_fail > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
