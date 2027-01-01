"""
Production 20-run 2D3V EM-PIC parameter sweep driver for PC-002654:
  "Parameter scaling and temporal evolution of kinetic relative entropy
   during magnetic reconnection."

Runs all four series (A: upstream beta_i/beta_e scaling including orthogonal
single-species sweeps; B: guide field Bg/B0; C: pressure-balanced inflow
asymmetry B2/B1 & n2/n1; D: numerical convergence & mass-ratio checks) using
pic2d3v.py and writes per-run JSON outputs plus a manifest to outputs/.

Usage:
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 \
      python3 run_sweep.py [--workers 8] [--only R0_base A1_lowbeta]
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import sys
import json
import time
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import pic2d3v


def build_sweep_configs():
    """Return the exact 20 production run configurations."""
    base = {
        "nx": 128, "ny": 64, "Lx": 16.0, "Ly": 8.0,
        "w0": 0.5, "n_cs": 1.0, "mass_ratio": 16.0,
        "ppc_bg": 48, "mx": 32, "my": 16,
        "smooth_passes": 2, "perturb_amp": 0.10,
        "diag_dt": 1.0, "fd_dt": 0.50,
    }

    specs = [
        # Baseline + Series A (upstream beta_i, beta_e: diagonal T_i/T_e=5 + orthogonal sweeps)
        {"name": "R0_base",      "series": "A,B,D", "beta_i1": 0.50, "beta_e1": 0.10, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0072, "t_end": 28.0, "seed": 265401},
        {"name": "A1_lowbeta",   "series": "A",     "beta_i1": 0.15, "beta_e1": 0.03, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0072, "t_end": 24.0, "seed": 265402},
        {"name": "A2_medbeta",   "series": "A",     "beta_i1": 1.00, "beta_e1": 0.20, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0072, "t_end": 30.0, "seed": 265403},
        {"name": "A3_highbeta",  "series": "A",     "beta_i1": 2.00, "beta_e1": 0.40, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 12.0, "dt": 0.0060, "t_end": 42.0, "seed": 265404},
        {"name": "A4_highBe",    "series": "A",     "beta_i1": 0.50, "beta_e1": 0.50, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 12.0, "dt": 0.0060, "t_end": 30.0, "seed": 265405},
        {"name": "A5_lowBi",     "series": "A",     "beta_i1": 0.10, "beta_e1": 0.10, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0072, "t_end": 24.0, "seed": 265406},
        {"name": "A6_highBi",    "series": "A",     "beta_i1": 1.50, "beta_e1": 0.10, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0072, "t_end": 34.0, "seed": 265407},
        {"name": "A7_lowBe",     "series": "A",     "beta_i1": 0.50, "beta_e1": 0.03, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0072, "t_end": 28.0, "seed": 265408},

        # Series B (guide field Bg/B0 at beta_i1=0.50, beta_e1=0.10)
        {"name": "B1_Bg05",      "series": "B",     "beta_i1": 0.50, "beta_e1": 0.10, "Bg": 0.5, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0072, "t_end": 30.0, "seed": 265409},
        {"name": "B2_Bg10",      "series": "B",     "beta_i1": 0.50, "beta_e1": 0.10, "Bg": 1.0, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0072, "t_end": 32.0, "seed": 265410},
        {"name": "B2b_Bg15",     "series": "B",     "beta_i1": 0.50, "beta_e1": 0.10, "Bg": 1.5, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0065, "t_end": 34.0, "seed": 265411},
        {"name": "B3_Bg20",      "series": "B",     "beta_i1": 0.50, "beta_e1": 0.10, "Bg": 2.0, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0060, "t_end": 36.0, "seed": 265412},

        # Series C (pressure-balanced inflow asymmetry at beta_i1=2.00, beta_e1=0.30)
        {"name": "C0_sym",       "series": "A,C",   "beta_i1": 2.00, "beta_e1": 0.30, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 12.0, "dt": 0.0060, "t_end": 42.0, "seed": 265413},
        {"name": "C1_asym_n",    "series": "C",     "beta_i1": 2.00, "beta_e1": 0.30, "Bg": 0.0, "B2": 1.0, "n2": 0.35, "c": 12.0, "dt": 0.0060, "t_end": 36.0, "seed": 265414},
        {"name": "C2_asym_B",    "series": "C",     "beta_i1": 2.00, "beta_e1": 0.30, "Bg": 0.0, "B2": 1.6, "n2": 1.00, "c": 12.0, "dt": 0.0060, "t_end": 32.0, "seed": 265415},
        {"name": "C3_asym_mp",   "series": "C",     "beta_i1": 2.00, "beta_e1": 0.30, "Bg": 0.0, "B2": 1.6, "n2": 0.35, "c": 12.0, "dt": 0.0060, "t_end": 28.0, "seed": 265416},
        {"name": "C4_asym_mp_Bg","series": "C",     "beta_i1": 2.00, "beta_e1": 0.30, "Bg": 1.0, "B2": 1.6, "n2": 0.35, "c": 12.0, "dt": 0.0060, "t_end": 32.0, "seed": 265417},

        # Series D (convergence & mass-ratio checks on R0_base parameters)
        {"name": "D1_ppc96",     "series": "D",     "beta_i1": 0.50, "beta_e1": 0.10, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0072, "t_end": 28.0, "ppc_bg": 96, "seed": 265418},
        {"name": "D2_hires",     "series": "D",     "beta_i1": 0.50, "beta_e1": 0.10, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 10.0, "dt": 0.0050, "t_end": 28.0, "nx": 192, "ny": 96, "ppc_bg": 32, "seed": 265419},
        {"name": "D3_mr25",      "series": "D",     "beta_i1": 0.50, "beta_e1": 0.10, "Bg": 0.0, "B2": 1.0, "n2": 1.00, "c": 12.0, "dt": 0.0060, "t_end": 28.0, "mass_ratio": 25.0, "seed": 265420},
    ]

    configs = []
    for sp in specs:
        cfg = dict(base)
        cfg.update(sp)
        configs.append(cfg)
    return configs


def _run_one(args):
    cfg, out_dir = args
    out_path = os.path.join(out_dir, f"{cfg['name']}.json")
    res = pic2d3v.run_simulation(cfg, out_path=out_path, verbose=True)
    return cfg["name"], res["summary"]


def main():
    parser = argparse.ArgumentParser(description="Run PC-002654 20-run production PIC sweep.")
    parser.add_argument("--workers", type=int, default=8, help="Parallel worker processes (default: 8)")
    parser.add_argument("--outdir", type=str, default=os.path.join(SCRIPT_DIR, "outputs"))
    parser.add_argument("--only", nargs="*", default=None, help="Optional subset of case names to run")
    parser.add_argument("--skip-existing", action="store_true", help="Skip cases whose JSON already exists")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    configs = build_sweep_configs()
    if args.only:
        want = set(args.only)
        configs = [c for c in configs if c["name"] in want]

    # Pre-compile Numba kernels once in parent process before spawning workers
    print("Warming up Numba JIT cache...", flush=True)
    pic2d3v.run_simulation(
        {"name": "_warmup", "beta_i1": 0.5, "beta_e1": 0.1, "ppc_bg": 8,
         "dt": 0.007, "t_end": 0.3, "diag_dt": 0.2, "fd_dt": 0.1},
        out_path=None, verbose=False,
    )

    to_run = []
    for cfg in configs:
        p = os.path.join(args.outdir, f"{cfg['name']}.json")
        if args.skip_existing and os.path.exists(p):
            print(f"[SKIP] {cfg['name']} already exists.", flush=True)
        else:
            to_run.append((cfg, args.outdir))

    # Schedule heaviest runs first for optimal load balancing across workers
    def weight(item):
        c = item[0]
        return c["ppc_bg"] * c["nx"] * c["ny"] * (c["t_end"] / c["dt"])
    to_run.sort(key=weight, reverse=True)

    t0 = time.time()
    print(f"Launching {len(to_run)} production PIC runs across {args.workers} workers...", flush=True)
    summaries = {}
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        futs = [ex.submit(_run_one, item) for item in to_run]
        for fut in as_completed(futs):
            nm, summ = fut.result()
            summaries[nm] = summ

    # Build/update manifest across all present JSON files
    manifest = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "runs": []}
    for cfg in build_sweep_configs():
        p = os.path.join(args.outdir, f"{cfg['name']}.json")
        if os.path.exists(p):
            with open(p) as f:
                d = json.load(f)
            manifest["runs"].append({
                "name": cfg["name"],
                "series": cfg["series"],
                "file": f"{cfg['name']}.json",
                "config": d["config"],
                "summary": d["summary"],
            })
    with open(os.path.join(args.outdir, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)

    print(f"\nCompleted {len(to_run)} runs in {time.time() - t0:.1f}s. Manifest has {len(manifest['runs'])} runs.", flush=True)


if __name__ == "__main__":
    main()
