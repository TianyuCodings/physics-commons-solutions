#!/usr/bin/env python3
"""
Production sweep script for PC-001077:
Direct Real-Frequency Luttinger-Ward (GG)G, (G0G0)G, and (G0G0)G0 BCS-BEC Crossover.

Generates /workspace/submission/PC-001077/crossover_data.json containing every
Master Table row (all 17 couplings including v = -0.30 and +0.15), all five T*
crossover metrics (T*_min, T*_{dN(0)=0.10}, T*_{dN(0)=0.05}, T*_{dN=0.10},
T*_{dN=0.05}), exact-at-Tc slope-competition diagnostics (Point 2), high-T
edge-drift diagnostics (Point 3), Pini Table III & Fine-grid convergence checks
(Point 1), Regime II boundary probe, and direct real-frequency scheme comparisons.

Uses ONLY Python 3 standard library, numpy, and scipy (no numba, no network).
Parallel workers capped at 8 with single-threaded BLAS per worker.
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import lw_realfreq as lw

MAX_WORKERS = 8

GRID_STD = dict(Np=96, p_max=16.0, Nw=1201, w_max=150.0)
GRID_BCS = dict(Np=112, p_max=18.0, Nw=1601, w_max=220.0)
GRID_FINE = dict(Np=128, p_max=20.0, Nw=2001, w_max=250.0)


def grid_for_v(v_t):
    return GRID_BCS if v_t <= -0.65 else GRID_STD


def _bisect_raw_min(v_t, r_lo, r_hi, scheme, gkw, target_width=0.0045, max_steps=6):
    """Bisect exact T*_min bracket [r_lo (has_min=True), r_hi (has_min=False)]."""
    extra = []
    cur_lo, cur_hi = r_lo, r_hi
    for _ in range(max_steps):
        if cur_hi["T_TF"] - cur_lo["T_TF"] <= target_width:
            break
        T_mid = 0.5 * (cur_lo["T_TF"] + cur_hi["T_TF"])
        r_mid = lw.solve_at_v_T(
            v_t, T_mid, cur_lo, scheme=scheme, gkw=gkw,
            max_secant=5, tol_T=5e-3, tol_v=4e-3,
        )
        f_mid = lw.analyze_dos(r_mid)
        rec_mid = lw.compact_record(r_mid, f_mid)
        extra.append(rec_mid)
        if f_mid["has_min"]:
            cur_lo = r_mid
        else:
            cur_hi = r_mid
    return cur_lo, cur_hi, extra


def run_ggg_coupling(cfg):
    """Run exact-at-Tc + full T trajectory + T*_min bisection for one (GG)G coupling."""
    v_t = cfg["v"]
    mu_g = cfg["mu_guess"]
    T_list = cfg["T_grid"]
    gkw = grid_for_v(v_t)
    t0 = time.time()

    r_tc = lw.find_tc_at_v(
        v_t, mu_g, scheme="GGG", tol_v=1.5e-3, max_steps=7,
        max_iter=85, tol=1.5e-4, **gkw,
    )
    f_tc = lw.analyze_dos(r_tc)
    rec_tc = lw.compact_record(r_tc, f_tc)

    traj_raw = [(r_tc, f_tc, rec_tc)]
    prev_r = r_tc
    for T_t in T_list:
        if T_t <= r_tc["T_TF"] + 0.002:
            continue
        r = lw.solve_at_v_T(
            v_t, T_t, prev_r, scheme="GGG", gkw=gkw,
            max_secant=5, tol_T=6e-3, tol_v=4e-3,
        )
        f = lw.analyze_dos(r)
        rec = lw.compact_record(r, f)
        traj_raw.append((r, f, rec))
        prev_r = r

    # Bisect T*_min if present at Tc
    bisect_recs = []
    min_bracket = None
    if f_tc["has_min"]:
        lo_pair, hi_pair = None, None
        for idx in range(len(traj_raw) - 1):
            if traj_raw[idx][1]["has_min"] and not traj_raw[idx + 1][1]["has_min"]:
                lo_pair = traj_raw[idx][0]
                hi_pair = traj_raw[idx + 1][0]
                break
        if lo_pair is not None and hi_pair is not None:
            tw = 0.008 if v_t >= 0.80 else 0.0042
            r_lo, r_hi, bisect_recs = _bisect_raw_min(
                v_t, lo_pair, hi_pair, "GGG", gkw, target_width=tw, max_steps=6,
            )
            f_lo, f_hi = lw.analyze_dos(r_lo), lw.analyze_dos(r_hi)
            min_bracket = {
                "T_lo": float(r_lo["T_TF"]),
                "T_hi": float(r_hi["T_TF"]),
                "T_mid": float(0.5 * (r_lo["T_TF"] + r_hi["T_TF"])),
                "lo": lw.compact_record(r_lo, f_lo),
                "hi": lw.compact_record(r_hi, f_hi),
            }

    # Combine & sort full trajectory by T_TF (deduplicating nearly identical T_TF)
    all_recs = [x[2] for x in traj_raw] + bisect_recs
    all_recs.sort(key=lambda d: d["T_TF"])
    # Ensure exact Tc is first element
    traj = [rec_tc] + [d for d in all_recs if d["T_TF"] > rec_tc["T_TF"] + 1e-4]

    # Extract all 4 broadening-subtracted crossing thresholds
    crossings = {
        "dN0_10": lw.extract_crossing(traj, "dN_0", 0.10),
        "dN0_05": lw.extract_crossing(traj, "dN_0", 0.05),
        "dNmax_10": lw.extract_crossing(traj, "dN_max", 0.10),
        "dNmax_05": lw.extract_crossing(traj, "dN_max", 0.05),
    }
    # Record w_dN_max at crossing for edge-drift audit
    for k in ("dNmax_10", "dNmax_05"):
        c = crossings[k]
        if c["lo_idx"] is not None:
            c["w_dN_lo"] = traj[c["lo_idx"]]["w_dN_max"]
        if c["hi_idx"] is not None:
            c["w_dN_hi"] = traj[c["hi_idx"]]["w_dN_max"]

    saha_50 = float(lw.saha_classical_T_diss(v_t, 0.5)) if v_t > 0.0 else None
    saha_q80 = float(lw.saha_quantum_T_diss(v_t, 0.8)) if v_t >= 0.4 else None

    return {
        "v_target": float(v_t),
        "grid": gkw,
        "elapsed_s": round(time.time() - t0, 2),
        "tc": rec_tc,
        "min_bracket": min_bracket,
        "crossings": crossings,
        "T_saha_50": saha_50,
        "T_saha_q80": saha_q80,
        "trajectory": traj,
    }


def run_scheme_coupling(cfg):
    """Run exact-at-Tc + T*_min & T*_{dN} sweep for (G0G0)G or (G0G0)G0."""
    scheme = cfg["scheme"]
    v_t = cfg["v"]
    mu_g = cfg["mu_guess"]
    T_list = cfg["T_grid"]
    gkw = grid_for_v(v_t)
    t0 = time.time()

    r_tc = lw.find_tc_at_v(
        v_t, mu_g, scheme=scheme, tol_v=2.0e-3, max_steps=7,
        max_iter=80, tol=2.0e-4, **gkw,
    )
    f_tc = lw.analyze_dos(r_tc)
    rec_tc = lw.compact_record(r_tc, f_tc)

    traj_raw = [(r_tc, f_tc, rec_tc)]
    prev_r = r_tc
    for T_t in T_list:
        if T_t <= r_tc["T_TF"] + 0.002:
            continue
        r = lw.solve_at_v_T(
            v_t, T_t, prev_r, scheme=scheme, gkw=gkw,
            max_secant=5, tol_T=7e-3, tol_v=5e-3,
        )
        f = lw.analyze_dos(r)
        rec = lw.compact_record(r, f)
        traj_raw.append((r, f, rec))
        prev_r = r

    bisect_recs = []
    min_bracket = None
    if f_tc["has_min"]:
        lo_pair, hi_pair = None, None
        for idx in range(len(traj_raw) - 1):
            if traj_raw[idx][1]["has_min"] and not traj_raw[idx + 1][1]["has_min"]:
                lo_pair = traj_raw[idx][0]
                hi_pair = traj_raw[idx + 1][0]
                break
        if lo_pair is not None and hi_pair is not None:
            tw = 0.010 if v_t >= 0.70 else 0.005
            r_lo, r_hi, bisect_recs = _bisect_raw_min(
                v_t, lo_pair, hi_pair, scheme, gkw, target_width=tw, max_steps=5,
            )
            f_lo, f_hi = lw.analyze_dos(r_lo), lw.analyze_dos(r_hi)
            min_bracket = {
                "T_lo": float(r_lo["T_TF"]),
                "T_hi": float(r_hi["T_TF"]),
                "T_mid": float(0.5 * (r_lo["T_TF"] + r_hi["T_TF"])),
                "lo": lw.compact_record(r_lo, f_lo),
                "hi": lw.compact_record(r_hi, f_hi),
            }

    all_recs = [x[2] for x in traj_raw] + bisect_recs
    all_recs.sort(key=lambda d: d["T_TF"])
    traj = [rec_tc] + [d for d in all_recs if d["T_TF"] > rec_tc["T_TF"] + 1e-4]

    crossings = {
        "dN0_10": lw.extract_crossing(traj, "dN_0", 0.10),
        "dN0_05": lw.extract_crossing(traj, "dN_0", 0.05),
        "dNmax_10": lw.extract_crossing(traj, "dN_max", 0.10),
        "dNmax_05": lw.extract_crossing(traj, "dN_max", 0.05),
    }

    return {
        "scheme": scheme,
        "v_target": float(v_t),
        "elapsed_s": round(time.time() - t0, 2),
        "tc": rec_tc,
        "min_bracket": min_bracket,
        "crossings": crossings,
        "trajectory": traj,
    }


def run_single_job(job):
    """Run an isolated benchmark / probe / diagnostic job."""
    kind = job["kind"]
    t0 = time.time()
    if kind == "find_tc":
        r = lw.find_tc_at_v(
            job["v"], job["mu_guess"], scheme=job.get("scheme", "GGG"),
            tol_v=job.get("tol_v", 1.2e-3), max_steps=7,
            max_iter=90, tol=1.2e-4, **job["grid"],
        )
    elif kind == "solve_pinned":
        r = lw.solve_lw_realfreq(
            job["mu"], pin_tc=True, scheme=job.get("scheme", "GGG"),
            max_iter=95, tol=1.2e-4, **job["grid"],
        )
    elif kind == "solve_fixed":
        r = lw.solve_lw_realfreq(
            job["mu"], a_inv=job["a_inv"], pin_tc=False, scheme=job.get("scheme", "GGG"),
            max_iter=85, tol=1.5e-4, **job["grid"],
        )
    else:
        raise ValueError(f"Unknown job kind: {kind}")
    f = lw.analyze_dos(r)
    rec = lw.compact_record(r, f)
    rec["tag"] = job["tag"]
    rec["elapsed_s"] = round(time.time() - t0, 2)
    return rec


def main():
    t_start = time.time()
    print("=" * 84)
    print("PC-001077 PRODUCTION SWEEP: Direct Real-Frequency Luttinger-Ward Crossover")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # 1. Full 17-coupling (GG)G Master Table sweep
    # -------------------------------------------------------------------------
    ggg_configs = [
        {"v": -0.90, "mu_guess":  9.91, "T_grid": [0.080, 0.088, 0.098, 0.112, 0.130, 0.155, 0.185]},
        {"v": -0.70, "mu_guess":  7.66, "T_grid": [0.098, 0.106, 0.118, 0.135, 0.155, 0.180, 0.210]},
        {"v": -0.50, "mu_guess":  5.92, "T_grid": [0.116, 0.126, 0.138, 0.155, 0.178, 0.205, 0.240]},
        {"v": -0.30, "mu_guess":  4.50, "T_grid": [0.134, 0.146, 0.158, 0.175, 0.198, 0.225, 0.255]},
        {"v": -0.15, "mu_guess":  3.57, "T_grid": [0.150, 0.164, 0.176, 0.192, 0.215, 0.245, 0.275]},
        {"v":  0.00, "mu_guess":  2.71, "T_grid": [0.162, 0.176, 0.188, 0.205, 0.225, 0.250, 0.280, 0.320]},
        {"v": +0.15, "mu_guess":  1.86, "T_grid": [0.174, 0.188, 0.202, 0.222, 0.250, 0.290, 0.335, 0.385, 0.435]},
        {"v": +0.30, "mu_guess":  1.04, "T_grid": [0.182, 0.196, 0.214, 0.238, 0.270, 0.310, 0.355, 0.405, 0.450]},
        {"v": +0.40, "mu_guess":  0.47, "T_grid": [0.188, 0.202, 0.222, 0.248, 0.280, 0.320, 0.365, 0.415]},
        {"v": +0.46, "mu_guess":  0.12, "T_grid": [0.194, 0.210, 0.232, 0.260, 0.295, 0.340, 0.390, 0.430]},
        {"v": +0.50, "mu_guess": -0.12, "T_grid": [0.196, 0.212, 0.236, 0.265, 0.305, 0.355, 0.410]},
        {"v": +0.55, "mu_guess": -0.43, "T_grid": [0.206, 0.228, 0.258, 0.295, 0.345, 0.395, 0.440]},
        {"v": +0.60, "mu_guess": -0.77, "T_grid": [0.212, 0.236, 0.268, 0.310, 0.360, 0.415]},
        {"v": +0.66, "mu_guess": -1.17, "T_grid": [0.208, 0.224, 0.248, 0.280, 0.325, 0.380]},
        {"v": +0.72, "mu_guess": -1.59, "T_grid": [0.225, 0.255, 0.285, 0.325, 0.375, 0.425]},
        {"v": +0.84, "mu_guess": -2.51, "T_grid": [0.270, 0.350, 0.410, 0.455, 0.500]},
        {"v": +1.00, "mu_guess": -3.97, "T_grid": [0.280, 0.380, 0.480, 0.555, 0.605, 0.645]},
    ]

    print(f"\n[1/4] Running 17-coupling (GG)G Master Table sweep ({MAX_WORKERS} workers)...")
    ggg_results = []
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futs = {ex.submit(run_ggg_coupling, cfg): cfg["v"] for cfg in ggg_configs}
        for fut in as_completed(futs):
            res = fut.result()
            ggg_results.append(res)
            tc = res["tc"]
            mb = res["min_bracket"]
            t_min = f"{mb['T_mid']:.4f}" if mb else "  none"
            def _fmtc(c):
                if c["status"] == "crossed":
                    return f"{c['T_star']:.3f}"
                if c["status"] == "above_Tmax":
                    return f">{c['T_star']:.3f}"
                return "  --- "
            c0 = _fmtc(res["crossings"]["dN0_05"])
            c1 = _fmtc(res["crossings"]["dNmax_10"])
            c2 = _fmtc(res["crossings"]["dNmax_05"])
            print(
                f"  v={tc['v']:+6.3f} Tc={tc['T_TF']:.4f} mu={tc['mu_EF']:+6.3f} C={tc['C_pair_kF4']:.3f} "
                f"min={str(tc['has_min']):5s} dep={tc['dip_depth']:.3f} T*min={t_min} "
                f"dN0_05={c0:6s} dN10={c1:6s} dN05={c2:6s} ({res['elapsed_s']:.1f}s)",
                flush=True,
            )
    ggg_results.sort(key=lambda d: d["v_target"])

    # -------------------------------------------------------------------------
    # 2. Direct Real-Frequency Scheme Comparison: (G0G0)G and (G0G0)G0
    # -------------------------------------------------------------------------
    scheme_configs = [
        {"scheme": "G0G0G",  "v": -0.50, "mu_guess":  4.45, "T_grid": [0.145, 0.160, 0.175, 0.195, 0.220]},
        {"scheme": "G0G0G",  "v":  0.00, "mu_guess":  1.505,"T_grid": [0.215, 0.225, 0.240, 0.265, 0.300, 0.340]},
        {"scheme": "G0G0G",  "v": +0.25, "mu_guess":  0.10, "T_grid": [0.240, 0.265, 0.295, 0.335]},
        {"scheme": "G0G0G",  "v": +0.30, "mu_guess": -0.18, "T_grid": [0.245, 0.270, 0.300, 0.340]},
        {"scheme": "G0G0G",  "v": +0.36, "mu_guess": -0.52, "T_grid": [0.250, 0.275, 0.310, 0.350]},
        {"scheme": "G0G0G",  "v": +0.50, "mu_guess": -0.84, "T_grid": [0.255, 0.275, 0.300, 0.330, 0.370]},
        {"scheme": "G0G0G",  "v": +0.70, "mu_guess": -1.93, "T_grid": [0.300, 0.370, 0.440, 0.500, 0.560]},
        {"scheme": "G0G0G",  "v": +1.00, "mu_guess": -4.30, "T_grid": [0.340, 0.480, 0.600, 0.680, 0.730, 0.780]},
        {"scheme": "G0G0G0", "v": -0.50, "mu_guess":  4.25, "T_grid": [0.165, 0.180, 0.195, 0.220, 0.250]},
        {"scheme": "G0G0G0", "v":  0.00, "mu_guess":  1.505,"T_grid": [0.265, 0.290, 0.310, 0.340, 0.400, 0.500]},
        {"scheme": "G0G0G0", "v": +0.50, "mu_guess": -0.73, "T_grid": [0.320, 0.400, 0.460, 0.510, 0.570]},
        {"scheme": "G0G0G0", "v": +0.70, "mu_guess": -1.80, "T_grid": [0.400, 0.550, 0.680, 0.760, 0.840]},
    ]

    print(f"\n[2/4] Running direct real-frequency (G0G0)G & (G0G0)G0 comparison ({MAX_WORKERS} workers)...")
    scheme_results = []
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futs = [ex.submit(run_scheme_coupling, cfg) for cfg in scheme_configs]
        for fut in as_completed(futs):
            res = fut.result()
            scheme_results.append(res)
            tc = res["tc"]
            mb = res["min_bracket"]
            t_min = f"{mb['T_mid']:.4f}" if mb else "  none"
            print(
                f"  {res['scheme']:6s} v={tc['v']:+6.3f} Tc={tc['T_TF']:.4f} mu={tc['mu_EF']:+6.3f} "
                f"C={tc['C_pair_kF4']:.3f} min={str(tc['has_min']):5s} dep={tc['dip_depth']:.3f} "
                f"T*min={t_min} ({res['elapsed_s']:.1f}s)",
                flush=True,
            )
    scheme_results.sort(key=lambda d: (d["scheme"], d["v_target"]))

    # -------------------------------------------------------------------------
    # 3. Pini Table III exact benchmarks (including v=-1.00), Fine grid at v=0 & v=+1,
    #    Regime II boundary probe, Old-vs-New diagnostic, & Enss BEC check
    # -------------------------------------------------------------------------
    # Extract exact converged mu_c at v=0.00 and v=+1.00 from Section 1 for apples-to-apples Fine check
    tc_v0 = next(r["tc"] for r in ggg_results if abs(r["v_target"] - 0.00) < 1e-6)
    tc_v1 = next(r["tc"] for r in ggg_results if abs(r["v_target"] - 1.00) < 1e-6)

    single_jobs = [
        # Pini Table III v=-1.00 exact-at-Tc
        {"tag": "GGG_v-1.00_Tc",       "kind": "find_tc",      "v": -1.00, "mu_guess": 10.95, "grid": GRID_BCS},
        # Grid convergence Fine (128, 20, 2001, 250) at exact same mu_c for v=0 and v=+1
        {"tag": "GGG_v0.00_Tc_Fine",   "kind": "solve_pinned", "mu": tc_v0["mu"], "grid": GRID_FINE},
        {"tag": "GGG_v+1.00_Tc_Fine",  "kind": "solve_pinned", "mu": tc_v1["mu"], "grid": GRID_FINE},
        # Regime II exact boundary probe in (GG)G
        {"tag": "GGG_probe_v+0.52",    "kind": "find_tc",      "v": +0.52, "mu_guess": -0.25, "grid": GRID_STD},
        {"tag": "GGG_probe_v+0.535",   "kind": "find_tc",      "v": +0.535,"mu_guess": -0.34, "grid": GRID_STD},
        {"tag": "GGG_probe_v+0.62",    "kind": "find_tc",      "v": +0.62, "mu_guess": -0.89, "grid": GRID_STD},
        {"tag": "GGG_probe_v+0.635",   "kind": "find_tc",      "v": +0.635,"mu_guess": -0.99, "grid": GRID_STD},
        # Old-vs-New diagnostic: unpinned normal-state solve at old submission's (mu=-3.6793, a_inv=2.12)
        {"tag": "Diag_old_params_Std", "kind": "solve_fixed",  "mu": -3.6793, "a_inv": 2.12, "grid": GRID_STD},
        {"tag": "Diag_old_params_Fine","kind": "solve_fixed",  "mu": -3.6793, "a_inv": 2.12, "grid": GRID_FINE},
        # Enss (2311.05443) BEC benchmarks at beta*Eb = 8 (a_inv = 2.0)
        {"tag": "Enss_bEb8_mu-4.00",   "kind": "solve_fixed",  "mu": -4.00, "a_inv": 2.00, "grid": GRID_STD},
        {"tag": "Enss_bEb8_mu-3.75",   "kind": "solve_fixed",  "mu": -3.75, "a_inv": 2.00, "grid": GRID_STD},
        {"tag": "Enss_bEb8_mu-3.50",   "kind": "solve_fixed",  "mu": -3.50, "a_inv": 2.00, "grid": GRID_STD},
    ]

    print(f"\n[3/4] Running Pini v=-1.00, Fine-grid (128,20,2001,250), Regime II probe, & diagnostics...")
    single_out = {}
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as ex:
        futs = [ex.submit(run_single_job, j) for j in single_jobs]
        for fut in as_completed(futs):
            rec = fut.result()
            single_out[rec["tag"]] = rec
            print(
                f"  {rec['tag']:22s} v={rec['v']:+7.4f} T/TF={rec['T_TF']:.4f} "
                f"mu/EF={rec['mu_EF']:+7.4f} C={rec['C_pair_kF4']:.4f} "
                f"th={rec['thouless']:+.2e} min={str(rec['has_min']):5s} "
                f"dep={rec['dip_depth']:.4f} ({rec['elapsed_s']:.1f}s)",
                flush=True,
            )

    # -------------------------------------------------------------------------
    # 4. Assemble and save compact JSON dataset
    # -------------------------------------------------------------------------
    payload = {
        "metadata": {
            "description": "Direct real-frequency Luttinger-Ward (GG)G, (G0G0)G, (G0G0)G0 BCS-BEC crossover dataset for PC-001077",
            "grids": {"std": GRID_STD, "bcs": GRID_BCS, "fine": GRID_FINE},
            "eps_th_pin": 1e-9,
            "total_elapsed_s": round(time.time() - t_start, 2),
        },
        "ggg_crossover": ggg_results,
        "scheme_comparison": scheme_results,
        "benchmarks_and_probes": single_out,
    }

    out_path = SCRIPT_DIR / "crossover_data.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    size_kb = out_path.stat().st_size / 1024.0
    print(f"\n[4/4] Saved {out_path} ({size_kb:.1f} KB) in {time.time() - t_start:.1f}s.")
    print("=" * 84)


if __name__ == "__main__":
    main()
