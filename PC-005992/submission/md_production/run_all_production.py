#!/usr/bin/env python3
"""
Complete MD Production Manifest for PC-005992 (80:20 KA-LJ and KA-WCA).

Documents and reproduces EVERY production run (equilibration length t_eq,
NVT static-sampling length t_nvt, pure Newtonian NVE production length t_nve,
particle count N, timestep dt, and independent replica count n_reps):
  - Group 1: All 25 former 'pilot' states (4 replicas each, full static + audit).
  - Group 2: 14 flagged / deeply supercooled main states (4 replicas each, full static + audit).
  - Group 3: All 6 finite-size (N=1000) & timestep (dt/2) controls (3 replicas each).
  - Group 4: All 20 configurational-adiabat & falsify NVE runs (4 replicas each).
  - Group 5: 2 lengthened 8000+8000 tau_LJ diagnostic runs at WCA rho=1.60,
             T=1.6420 (old WCA_iso2_1.60) and T=1.6335 (old WCA_sep_falsify_1.60).

Usage (requires Python 3.12, numpy, numba; set max_workers <= container CPU cores):
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 \\
        python3 run_all_production.py [--workers 10] [--out-dir ./prod_output]
"""

import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"

import argparse
from md_production import run_batch

# Standard timesteps by density (LJ 1.40 T=2.500 uses dt=0.0025 for tight NVE E_drift)
DT_BY_RHO = {1.10: 0.005, 1.20: 0.005, 1.40: 0.004, 1.60: 0.003}

# Group 1: All 25 former 'pilot' states (N=600, 4 independent replicas each)
# (model, rho, T, dt, t_eq, t_nvt, t_nve, n_reps)
GROUP1_PILOT_REPLACEMENTS = [
    ("LJ",  1.20, 0.550, 0.0050,  800.0, 300.0, 1200.0, 4),
    ("LJ",  1.20, 0.600, 0.0050,  350.0, 200.0,  500.0, 4),
    ("LJ",  1.20, 0.800, 0.0050,  100.0, 120.0,  200.0, 4),
    ("LJ",  1.20, 1.000, 0.0050,   80.0, 100.0,  120.0, 4),
    ("LJ",  1.20, 2.000, 0.0050,   50.0,  80.0,   80.0, 4),
    ("LJ",  1.40, 1.300, 0.0040,  300.0, 200.0,  450.0, 4),
    ("LJ",  1.40, 1.600, 0.0040,  100.0, 120.0,  160.0, 4),
    ("LJ",  1.40, 2.500, 0.0025,   60.0,  80.0,   80.0, 4),
    ("LJ",  1.60, 2.100, 0.0030,  800.0, 300.0, 1200.0, 4),
    ("LJ",  1.60, 2.600, 0.0030,  150.0, 150.0,  250.0, 4),
    ("LJ",  1.60, 4.000, 0.0030,   60.0,  80.0,   80.0, 4),
    ("WCA", 1.20, 0.400, 0.0050,  600.0, 300.0,  900.0, 4),
    ("WCA", 1.20, 0.500, 0.0050,  200.0, 150.0,  350.0, 4),
    ("WCA", 1.20, 0.550, 0.0050,  160.0, 150.0,  250.0, 4),
    ("WCA", 1.20, 0.600, 0.0050,  120.0, 120.0,  200.0, 4),
    ("WCA", 1.20, 0.800, 0.0050,   80.0, 100.0,  120.0, 4),
    ("WCA", 1.20, 1.000, 0.0050,   60.0,  80.0,  100.0, 4),
    ("WCA", 1.20, 2.000, 0.0050,   50.0,  80.0,   80.0, 4),
    ("WCA", 1.40, 1.150, 0.0040,  300.0, 200.0,  450.0, 4),
    ("WCA", 1.40, 1.300, 0.0040,  150.0, 150.0,  250.0, 4),
    ("WCA", 1.40, 1.600, 0.0040,  100.0, 120.0,  150.0, 4),
    ("WCA", 1.40, 2.500, 0.0040,   60.0,  80.0,   80.0, 4),
    ("WCA", 1.60, 2.100, 0.0030,  500.0, 250.0,  800.0, 4),
    ("WCA", 1.60, 2.600, 0.0030,  120.0, 120.0,  200.0, 4),
    ("WCA", 1.60, 4.000, 0.0030,   60.0,  80.0,   80.0, 4),
]

# Group 2: 14 flagged / deeply supercooled main states (N=600, 4 independent replicas each)
GROUP2_DEEP_RERUNS = [
    ("LJ",  1.20, 0.500, 0.0050,  1800.0,  400.0,  2200.0, 4),
    ("LJ",  1.40, 1.150, 0.0040,   800.0,  300.0,  1200.0, 4),
    ("LJ",  1.40, 1.050, 0.0040,  1600.0,  400.0,  2200.0, 4),
    ("LJ",  1.60, 2.050, 0.0030,   900.0,  300.0,  1300.0, 4),
    ("LJ",  1.60, 2.200, 0.0030,   500.0,  250.0,   800.0, 4),
    ("LJ",  1.60, 1.920, 0.0030,  1400.0,  350.0,  1800.0, 4),
    ("WCA", 1.20, 0.350, 0.0050,  1600.0,  400.0,  2200.0, 4),
    ("WCA", 1.20, 0.320, 0.0050,  3500.0,  500.0,  4500.0, 4),
    ("WCA", 1.20, 0.295, 0.0050, 10000.0, 1000.0, 12000.0, 4),
    ("WCA", 1.40, 1.000, 0.0040,  1200.0,  350.0,  1600.0, 4),
    ("WCA", 1.40, 0.900, 0.0040,  3200.0,  500.0,  4000.0, 4),
    ("WCA", 1.60, 2.000, 0.0030,   800.0,  300.0,  1200.0, 4),
    ("WCA", 1.60, 1.880, 0.0030,  1500.0,  350.0,  2000.0, 4),
    ("WCA", 1.60, 1.800, 0.0030,  3200.0,  500.0,  4000.0, 4),
]

# Group 3: All 6 finite-size (N=1000) & timestep (dt/2) controls
# (job_id, model, rho, T, N, dt, t_eq, t_nvt, t_nve, n_reps)
GROUP3_CONTROLS = [
    ("N1000_LJ1.2",  "LJ",  1.20, 0.5000, 1000, 0.0050, 1500.0, 350.0, 1800.0, 3),
    ("dt_half_LJ",   "LJ",  1.20, 0.5000,  600, 0.0025, 1500.0, 350.0, 1800.0, 3),
    ("N1000_LJ1.4",  "LJ",  1.40, 1.1500, 1000, 0.0040,  800.0, 250.0, 1200.0, 3),
    ("N1000_WCA1.2", "WCA", 1.20, 0.3500, 1000, 0.0050, 1600.0, 350.0, 2000.0, 3),
    ("dt_half_WCA",  "WCA", 1.20, 0.3500,  600, 0.0025, 1600.0, 350.0, 2000.0, 3),
    ("N1000_WCA1.4", "WCA", 1.40, 1.0000, 1000, 0.0040, 1200.0, 300.0, 1600.0, 3),
]

# Group 4: All 20 configurational-adiabat & falsify NVE runs (N=600, 4 replicas each)
# (job_id, kind, model, rho, T, dt, t_eq, t_nvt, t_nve, n_reps)
GROUP4_ADIABATS = [
    ("WCA_iso1_1.10",        "WCA_iso1",        "WCA", 1.10, 0.2009, 0.0050,  600.0, 250.0,  900.0, 4),
    ("WCA_iso1_1.20",        "WCA_iso1",        "WCA", 1.20, 0.4000, 0.0050,  600.0, 250.0,  900.0, 4),
    ("WCA_iso1_1.40",        "WCA_iso1",        "WCA", 1.40, 1.0136, 0.0040, 1200.0, 350.0, 1800.0, 4),
    ("WCA_iso1_1.60",        "WCA_iso1",        "WCA", 1.60, 1.9800, 0.0030, 1200.0, 350.0, 1800.0, 4),
    ("WCA_iso1_1.60_sex",    "WCA_iso1_sex",    "WCA", 1.60, 2.0350, 0.0030, 1000.0, 300.0, 1500.0, 4),
    ("WCA_sex598_1.10",      "WCA_sex598",      "WCA", 1.10, 0.1696, 0.0050, 1600.0, 400.0, 2200.0, 4),
    ("WCA_sex598_1.20",      "WCA_sex598",      "WCA", 1.20, 0.3469, 0.0050, 1600.0, 400.0, 2200.0, 4),
    ("WCA_iso2_1.10",        "WCA_iso2",        "WCA", 1.10, 0.1663, 0.0050, 1600.0, 400.0, 2200.0, 4),
    ("WCA_iso2_1.20",        "WCA_iso2",        "WCA", 1.20, 0.3300, 0.0050, 3500.0, 500.0, 4500.0, 4),
    ("WCA_iso2_1.40",        "WCA_iso2",        "WCA", 1.40, 0.8422, 0.0040, 6000.0, 800.0, 7500.0, 4),
    ("WCA_iso2_1.60_sex",    "WCA_iso2_sex",    "WCA", 1.60, 1.7626, 0.0030, 6000.0, 800.0, 7500.0, 4),
    ("WCA_sep_falsify_1.10", "WCA_sep_falsify", "WCA", 1.10, 0.1658, 0.0050, 1600.0, 400.0, 2200.0, 4),
    ("LJ_iso1_1.10",         "LJ_iso1",         "LJ",  1.10, 0.3455, 0.0050,  900.0, 300.0, 1400.0, 4),
    ("LJ_iso1_1.20",         "LJ_iso1",         "LJ",  1.20, 0.5500, 0.0050,  800.0, 300.0, 1200.0, 4),
    ("LJ_iso1_1.40",         "LJ_iso1",         "LJ",  1.40, 1.1736, 0.0040,  700.0, 250.0, 1100.0, 4),
    ("LJ_iso1_1.60",         "LJ_iso1",         "LJ",  1.60, 2.1935, 0.0030,  500.0, 250.0,  800.0, 4),
    ("LJ_iso2_1.10",         "LJ_iso2",         "LJ",  1.10, 0.3059, 0.0050, 1600.0, 400.0, 2200.0, 4),
    ("LJ_iso2_1.20",         "LJ_iso2",         "LJ",  1.20, 0.4800, 0.0050, 2200.0, 400.0, 2800.0, 4),
    ("LJ_iso2_1.40",         "LJ_iso2",         "LJ",  1.40, 1.0400, 0.0040, 1600.0, 350.0, 2000.0, 4),
    ("LJ_iso2_1.60",         "LJ_iso2",         "LJ",  1.60, 1.9448, 0.0030, 1200.0, 350.0, 1600.0, 4),
]

# Group 5: Lengthened diagnostic runs at old sub-Tc WCA rho=1.60 temperatures
GROUP5_DIAGNOSTICS = [
    ("WCA_iso2_1.60_diag",        "WCA_iso2_diag",   "WCA", 1.60, 1.6420, 0.0030, 8000.0, 200.0, 8000.0, 2),
    ("WCA_sep_falsify_1.60_diag", "WCA_sep_falsify", "WCA", 1.60, 1.6335, 0.0030, 8000.0, 200.0, 8000.0, 2),
]


def main():
    ap = argparse.ArgumentParser(description="Run full PC-005992 MD production suite.")
    ap.add_argument("--workers", type=int, default=10, help="Parallel worker processes (cap <= available cores)")
    ap.add_argument("--out-dir", type=str, default="./prod_output", help="Output directory")
    args = ap.parse_args()

    st_dir = os.path.join(args.out_dir, "prod_states")
    nve_dir = os.path.join(args.out_dir, "prod_nve")

    main_jobs = []
    for model, rho, T, dt, t_eq, t_nvt, t_nve, n_reps in GROUP1_PILOT_REPLACEMENTS + GROUP2_DEEP_RERUNS:
        main_jobs.append({
            "job_id": f"main_{model}_{rho:.2f}_{T:.3f}",
            "model": model, "rho": rho, "T": T, "N": 600, "dt": dt,
            "t_eq": t_eq, "t_nvt": t_nvt, "t_nve": t_nve,
            "n_reps": n_reps, "full_static": True,
        })
    run_batch(main_jobs, st_dir, max_workers=args.workers)

    nve_jobs = []
    for jid, model, rho, T, N, dt, t_eq, t_nvt, t_nve, n_reps in GROUP3_CONTROLS:
        nve_jobs.append({
            "job_id": jid, "kind": "control", "model": model, "rho": rho, "T": T,
            "N": N, "dt": dt, "t_eq": t_eq, "t_nvt": t_nvt, "t_nve": t_nve,
            "n_reps": n_reps, "full_static": False,
        })
    for jid, kind, model, rho, T, dt, t_eq, t_nvt, t_nve, n_reps in GROUP4_ADIABATS + GROUP5_DIAGNOSTICS:
        nve_jobs.append({
            "job_id": jid, "kind": kind, "model": model, "rho": rho, "T": T,
            "N": 600, "dt": dt, "t_eq": t_eq, "t_nvt": t_nvt, "t_nve": t_nve,
            "n_reps": n_reps, "full_static": False,
        })
    run_batch(nve_jobs, nve_dir, max_workers=args.workers)


if __name__ == "__main__":
    main()
