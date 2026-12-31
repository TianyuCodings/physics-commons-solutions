#!/usr/bin/env python3
"""
Complete MD Production Manifest for PC-005992 (80:20 KA-LJ and KA-WCA).

Documents and reproduces EVERY SINGLE ONE of the 169 simulations embedded in
verify.py (exact particle count N, timestep dt, independent replica count n_reps,
NVT equilibration length t_eq, NVT static-sampling length t_nvt, and pure Newtonian
NVE production length t_nve):
  - Group 1: 25 former 'pilot' main states (N=600, 4 replicas each, full static + audit).
  - Group 2: 14 flagged / deeply supercooled main states (N=600, 4 replicas each, full static + audit;
             5 borderline states upgraded in Round 3 so ALL 56/56 states satisfy t_eq/tau >= 7.3, t_nve/tau >= 9.8).
  - Group 3: 17 former 'deep' main states freshly rerun in Round 2 (all 13 rho=1.10 states,
             KA-LJ rho=1.20 T=0.450 & 0.470, KA-LJ rho=1.40 T=0.980, KA-WCA rho=1.40 T=0.830;
             N=600, 4 replicas each except KA-LJ rho=1.20 T=0.450 upgraded in Round 3 to 8 replicas
             at t_eq=26000, t_nvt=1000, t_nve=26000, full static + audit). Groups 1+2+3 = ALL 56/56 main states!
  - Group 4: All 6 finite-size (N=1000) & timestep (dt/2) controls (3 replicas each).
  - Group 5: All 20 configurational-adiabat & falsify NVE runs (N=600, 4 replicas each).
  - Group 6: All 5 Stage-0 repeat & sub-Tc diagnostic NVE runs (N=600, 2 replicas each;
             t_nvt=0.0 direct NVT equilibration -> NVE: 3 LJ repeats + 2 lengthened 8000+8000
             tau_LJ sub-Tc WCA diagnostics).
  - Group 7: All 82 thermodynamic-integration NVT points freshly simulated in Revision Round 2
             (N=600, 4 replicas each, t_eq=30.0, t_nvt=80.0, t_nve=0.0: 36 isotherm points at
             T=10.0 + 46 high-T isochore points).

Usage (requires Python 3.12, numpy, numba; set --workers <= container CPU cores):
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 \\
        python3 run_all_production.py [--workers 10] [--out-dir ./prod_output]
"""

import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "1"

import argparse
from md_production import run_batch, run_ti_batch

# Baseline timesteps by density (tightened for high-T / long low-T runs: LJ 1.40 T=2.500 uses
# dt=0.0025; WCA 1.10 T=0.145 uses 0.0035; WCA 1.10 T=0.132 uses 0.0025; WCA 1.20 T=0.295 uses
# 0.0030; WCA 1.40 T=0.830 uses 0.0030; high-T TI runs use dt=0.0015-0.0025; keeping NVE E_drift
# <= 2.1e-3 across all LJ states and <= 5.1e-3 across all WCA states, verified benign by dt_half_WCA).
DT_BY_RHO = {1.10: 0.005, 1.20: 0.005, 1.40: 0.004, 1.60: 0.003}

# Group 1: All 25 former 'pilot' main states (N=600, 4 independent replicas each)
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

# Group 2: 14 flagged / deeply supercooled main states (Round 1 + Round 3 deep-equilibration upgrades, N=600, 4 replicas each)
GROUP2_DEEP_RERUNS = [
    ("LJ",  1.20, 0.500, 0.0050,  1800.0,  400.0,  2200.0, 4),
    ("LJ",  1.40, 1.150, 0.0040,   800.0,  300.0,  1200.0, 4),
    ("LJ",  1.40, 1.050, 0.0040,  2600.0,  500.0,  3400.0, 4),
    ("LJ",  1.60, 2.050, 0.0030,   900.0,  300.0,  1300.0, 4),
    ("LJ",  1.60, 2.200, 0.0030,   500.0,  250.0,   800.0, 4),
    ("LJ",  1.60, 1.920, 0.0030,  2800.0,  500.0,  3600.0, 4),
    ("WCA", 1.20, 0.350, 0.0050,  1600.0,  400.0,  2200.0, 4),
    ("WCA", 1.20, 0.320, 0.0050,  3500.0,  500.0,  4500.0, 4),
    ("WCA", 1.20, 0.295, 0.0030, 15000.0, 1000.0, 18000.0, 4),
    ("WCA", 1.40, 1.000, 0.0040,  1200.0,  350.0,  1600.0, 4),
    ("WCA", 1.40, 0.900, 0.0040,  3200.0,  500.0,  4000.0, 4),
    ("WCA", 1.60, 2.000, 0.0030,   800.0,  300.0,  1200.0, 4),
    ("WCA", 1.60, 1.880, 0.0030,  2800.0,  500.0,  3600.0, 4),
    ("WCA", 1.60, 1.800, 0.0030,  5500.0,  600.0,  7000.0, 4),
]

# Group 3: All 17 former 'deep' main states freshly simulated in Round 2 (N=600, 4 replicas each;
# KA-LJ rho=1.20 T=0.450 further upgraded in Round 3 to 8 replicas, t_eq=26000, t_nvt=1000, t_nve=26000).
# Covers all 13 rho=1.10 states, KA-LJ rho=1.20 T=0.450 & 0.470, KA-LJ rho=1.40 T=0.980,
# and KA-WCA rho=1.40 T=0.830 (bringing main-state coverage to 56/56 'prod', 0 'deep', 0 'pilot').
GROUP3_FORMER_DEEP_RERUNS = [
    ("LJ",  1.10, 0.320, 0.0050,  2500.0,  450.0,  3200.0, 4),
    ("LJ",  1.10, 0.350, 0.0050,   800.0,  300.0,  1200.0, 4),
    ("LJ",  1.10, 0.400, 0.0050,   350.0,  200.0,   500.0, 4),
    ("LJ",  1.10, 0.500, 0.0050,   160.0,  150.0,   250.0, 4),
    ("LJ",  1.10, 0.700, 0.0050,    80.0,  100.0,   120.0, 4),
    ("LJ",  1.10, 1.500, 0.0050,    60.0,   80.0,    80.0, 4),
    ("LJ",  1.20, 0.450, 0.0050, 26000.0, 1000.0, 26000.0, 8),
    ("LJ",  1.20, 0.470, 0.0050,  5000.0,  500.0,  6500.0, 4),
    ("LJ",  1.40, 0.980, 0.0040,  6000.0,  600.0,  8000.0, 4),
    ("WCA", 1.10, 0.132, 0.0025, 15000.0, 1000.0, 18000.0, 4),
    ("WCA", 1.10, 0.145, 0.0035,  3000.0,  500.0,  4000.0, 4),
    ("WCA", 1.10, 0.170, 0.0050,  1200.0,  350.0,  1600.0, 4),
    ("WCA", 1.10, 0.220, 0.0050,   350.0,  200.0,   500.0, 4),
    ("WCA", 1.10, 0.320, 0.0050,   160.0,  150.0,   250.0, 4),
    ("WCA", 1.10, 0.500, 0.0050,    80.0,  100.0,   120.0, 4),
    ("WCA", 1.10, 1.500, 0.0050,    60.0,   80.0,    80.0, 4),
    ("WCA", 1.40, 0.830, 0.0030, 16000.0, 1000.0, 20000.0, 4),
]

ALL_MAIN_STATES = GROUP1_PILOT_REPLACEMENTS + GROUP2_DEEP_RERUNS + GROUP3_FORMER_DEEP_RERUNS

# Group 4: All 6 finite-size (N=1000) & timestep (dt/2) controls
# (job_id, model, rho, T, N, dt, t_eq, t_nvt, t_nve, n_reps)
GROUP4_CONTROLS = [
    ("N1000_LJ1.2",  "LJ",  1.20, 0.5000, 1000, 0.0050, 1500.0, 350.0, 1800.0, 3),
    ("dt_half_LJ",   "LJ",  1.20, 0.5000,  600, 0.0025, 1500.0, 350.0, 1800.0, 3),
    ("N1000_LJ1.4",  "LJ",  1.40, 1.1500, 1000, 0.0040,  800.0, 250.0, 1200.0, 3),
    ("N1000_WCA1.2", "WCA", 1.20, 0.3500, 1000, 0.0050, 1600.0, 350.0, 2000.0, 3),
    ("dt_half_WCA",  "WCA", 1.20, 0.3500,  600, 0.0025, 1600.0, 350.0, 2000.0, 3),
    ("N1000_WCA1.4", "WCA", 1.40, 1.0000, 1000, 0.0040, 1200.0, 300.0, 1600.0, 3),
]

# Group 5: All 20 configurational-adiabat & falsify NVE runs (N=600, 4 replicas each)
# (job_id, kind, model, rho, T, dt, t_eq, t_nvt, t_nve, n_reps)
GROUP5_ADIABATS = [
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

# Group 6: All 5 Stage-0 independent repeat & sub-Tc diagnostic NVE runs (N=600, 2 replicas,
# t_nvt=0.0 direct NVT equilibration -> NVE without separate NVT static-sampling block)
# (job_id, kind, model, rho, T, dt, t_eq, t_nvt, t_nve, n_reps)
GROUP6_DIAGNOSTICS = [
    ("LJ_1.2_0.50",    "stage0_repeat",  "LJ",  1.20, 0.5000, 0.0050, 1500.0, 0.0, 2000.0, 2),
    ("LJ_1.6_2.05",    "stage0_repeat",  "LJ",  1.60, 2.0500, 0.0030,  800.0, 0.0, 1200.0, 2),
    ("LJ_1.6_2.10",    "stage0_repeat",  "LJ",  1.60, 2.1000, 0.0030,  800.0, 0.0, 1200.0, 2),
    ("WCA_1.6_1.6335", "subTc_diag",     "WCA", 1.60, 1.6335, 0.0030, 8000.0, 0.0, 8000.0, 2),
    ("WCA_1.6_1.642",  "subTc_diag",     "WCA", 1.60, 1.6420, 0.0030, 8000.0, 0.0, 8000.0, 2),
]

# Group 7: All 82 high-T / low-rho NVT thermodynamic-integration points (N=600, 4 replicas each,
# t_eq=30.0, t_nvt=80.0, t_nve=0.0; 36 isotherm points at T=10.0 + 46 high-T isochore points)
TI_ISOTHERM_RHOS = [
    0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70,
    0.80, 0.90, 1.00, 1.10, 1.20, 1.30, 1.40, 1.50, 1.60,
]
TI_ISOCHORE_GRID = {
    1.10: [0.60, 0.85, 1.20, 1.80, 2.50, 3.50, 5.00, 7.00],
    1.20: [1.25, 1.50, 2.50, 3.50, 5.00, 7.00],
    1.40: [2.00, 3.20, 4.00, 5.50, 7.50],
    1.60: [3.20, 5.20, 6.50, 8.00],
}


TI_N = 600
TI_T_REF = 10.0
TI_T_EQ = 30.0
TI_T_NVT = 80.0
TI_T_NVE = 0.0
TI_N_REPS = 4
TI_DT_RULES = [(7.0, 0.0015), (4.0, 0.0020), (2.0, 0.0025)]


def _ti_dt(rho, T):
    for T_min, dt_val in TI_DT_RULES:
        if T >= T_min:
            return dt_val
    return DT_BY_RHO[rho]


def build_group7_ti_specs():
    """Return all 82 TI NVT run specifications: (kind, model, rho, T, N, dt, t_eq, t_nvt, n_reps)."""
    specs = []
    for model in ("LJ", "WCA"):
        for rho in TI_ISOTHERM_RHOS:
            specs.append(("isotherm", model, rho, TI_T_REF, TI_N, _ti_dt(rho, TI_T_REF), TI_T_EQ, TI_T_NVT, TI_N_REPS))
        for rho, Ts in TI_ISOCHORE_GRID.items():
            for T in sorted(Ts, reverse=True):
                specs.append(("isochore", model, rho, T, TI_N, _ti_dt(rho, T), TI_T_EQ, TI_T_NVT, TI_N_REPS))
    return specs


GROUP7_TI_NVT = build_group7_ti_specs()


def main():
    ap = argparse.ArgumentParser(description="Run full 169-simulation PC-005992 MD production suite.")
    ap.add_argument("--workers", type=int, default=10, help="Parallel worker processes (cap <= available cores)")
    ap.add_argument("--out-dir", type=str, default="./prod_output", help="Output directory")
    args = ap.parse_args()

    st_dir = os.path.join(args.out_dir, "prod_states")
    nve_dir = os.path.join(args.out_dir, "prod_nve")
    ti_path = os.path.join(args.out_dir, "ti_results_82.json")

    main_jobs = []
    for model, rho, T, dt, t_eq, t_nvt, t_nve, n_reps in ALL_MAIN_STATES:
        main_jobs.append({
            "job_id": f"main_{model}_{rho:.2f}_{T:.3f}",
            "model": model, "rho": rho, "T": T, "N": 600, "dt": dt,
            "t_eq": t_eq, "t_nvt": t_nvt, "t_nve": t_nve,
            "n_reps": n_reps, "full_static": True,
        })
    run_batch(main_jobs, st_dir, max_workers=args.workers)

    nve_jobs = []
    for jid, model, rho, T, N, dt, t_eq, t_nvt, t_nve, n_reps in GROUP4_CONTROLS:
        nve_jobs.append({
            "job_id": jid, "kind": "control", "model": model, "rho": rho, "T": T,
            "N": N, "dt": dt, "t_eq": t_eq, "t_nvt": t_nvt, "t_nve": t_nve,
            "n_reps": n_reps, "full_static": False,
        })
    for jid, kind, model, rho, T, dt, t_eq, t_nvt, t_nve, n_reps in GROUP5_ADIABATS + GROUP6_DIAGNOSTICS:
        nve_jobs.append({
            "job_id": jid, "kind": kind, "model": model, "rho": rho, "T": T,
            "N": 600, "dt": dt, "t_eq": t_eq, "t_nvt": t_nvt, "t_nve": t_nve,
            "n_reps": n_reps, "full_static": False,
        })
    run_batch(nve_jobs, nve_dir, max_workers=args.workers)

    run_ti_batch(GROUP7_TI_NVT, ti_path, max_workers=args.workers)


if __name__ == "__main__":
    main()
