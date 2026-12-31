#!/usr/bin/env python3
"""Direct Swap MC collective-overlap & clock-mismatch dynamics on certified equilibrated
configurations of the 3D Lerner (2019) / Pica Ciamarra (2026) non-additive r^-10 liquid.

Follows the exact observable & clock-extraction protocol of arXiv:2610.16168:
  - Normalized COM-subtracted collective overlap F_Theta(a_hat, t) at
    a_hat = a / l_0 in {0.15, 0.20, 0.25, 0.30, 0.35}, reference probe a_hat_0 = 0.30.
  - Swap rates p_s in {0, 1e-4, 1e-3, 1e-2, 1e-1} with fixed translational step delta=0.20.
  - Monotonic-envelope inversion + trajectory-level bootstrap (500 resamples) for
    Delta log10 h(a_hat, a_hat_0; F) and delta F_equiv(a_hat; F).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import argparse
import json
import math
import sys
import time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lerner_mc_fast as lmc

RHO = 0.58
L0 = RHO ** (-1.0 / 3.0)
SMAX = 2.20
A_HATS = np.array([0.15, 0.20, 0.25, 0.30, 0.35])
A_ARR = A_HATS * L0
DELTA_DYN = 0.20  # Fixed translational MC step across all T and p_s!


def monotonic_envelope(y):
    """Non-increasing envelope matching arXiv:2610.16168 Sec. IV.B."""
    return np.minimum.accumulate(y)


def invert_logt(ts, y_curve, target):
    """Invert non-increasing curve y(t) at target in log10(t) coordinates."""
    m = ts > 0
    lt = np.log10(ts[m].astype(np.float64))
    yv = monotonic_envelope(y_curve[m])
    if target > yv[0] or target < yv[-1]:
        return float("nan")
    # Find first index where yv <= target
    idx = int(np.searchsorted(-yv, -target))
    if idx <= 0:
        return 10.0 ** float(lt[0])
    if idx >= len(yv):
        return 10.0 ** float(lt[-1])
    y0, y1 = yv[idx - 1], yv[idx]
    if abs(y1 - y0) < 1e-15:
        return 10.0 ** float(lt[idx])
    frac = (target - y0) / (y1 - y0)
    return 10.0 ** float(lt[idx - 1] + frac * (lt[idx] - lt[idx - 1]))


def eval_logt(ts, y_curve, t_val):
    m = ts > 0
    lt = np.log10(ts[m].astype(np.float64))
    yv = monotonic_envelope(y_curve[m])
    ltv = math.log10(t_val)
    if ltv < lt[0] or ltv > lt[-1]:
        return float("nan")
    return float(np.interp(ltv, lt, yv))


def compute_clock_mismatch(ts_ref, F_ref_mean, ts_sw, F_sw_mean, stages):
    """Compute Delta log10 h(a_hat, 0.30) and delta F_equiv(a_hat) at each stage F = F_sw(0.30, t)."""
    na = F_ref_mean.shape[1]
    i0 = 3  # a_hat = 0.30
    dlogh = np.full((len(stages), na), np.nan)
    dfeq = np.full((len(stages), na), np.nan)
    for si, f_st in enumerate(stages):
        t_sw = invert_logt(ts_sw, F_sw_mean[:, i0], f_st)
        if math.isnan(t_sw):
            continue
        h_ref0 = invert_logt(ts_ref, F_ref_mean[:, i0], f_st)
        if math.isnan(h_ref0):
            continue
        for k in range(na):
            fk = eval_logt(ts_sw, F_sw_mean[:, k], t_sw)
            if math.isnan(fk):
                continue
            hk = invert_logt(ts_ref, F_ref_mean[:, k], fk)
            if math.isnan(hk):
                continue
            dlogh[si, k] = math.log10(hk / h_ref0)
            f_pred = eval_logt(ts_ref, F_ref_mean[:, k], h_ref0)
            if not math.isnan(f_pred):
                dfeq[si, k] = abs(fk - f_pred)
    return dlogh, dfeq


def bootstrap_clock(ts_ref, F_ref_all, ts_sw, F_sw_all, stages, n_boot=400, seed=2026):
    """Trajectory-level bootstrap matching arXiv:2610.16168 Sec. III."""
    n_ref = F_ref_all.shape[0]
    n_sw = F_sw_all.shape[0]
    dlogh_m, dfeq_m = compute_clock_mismatch(ts_ref, np.mean(F_ref_all, axis=0),
                                             ts_sw, np.mean(F_sw_all, axis=0), stages)
    rng = np.random.default_rng(seed)
    dl_b = np.empty((n_boot, len(stages), F_ref_all.shape[2]))
    df_b = np.empty((n_boot, len(stages), F_ref_all.shape[2]))
    for b in range(n_boot):
        ir = rng.integers(0, n_ref, size=n_ref)
        isw = rng.integers(0, n_sw, size=n_sw)
        dl, df = compute_clock_mismatch(ts_ref, np.mean(F_ref_all[ir], axis=0),
                                        ts_sw, np.mean(F_sw_all[isw], axis=0), stages)
        dl_b[b] = dl
        df_b[b] = df
    return dlogh_m, np.nanstd(dl_b, axis=0), dfeq_m, np.nanstd(df_b, axis=0)


def make_log_times(t_max, n_pts=65):
    pts = np.unique(np.concatenate(([0, 1, 2, 3, 5, 8, 10], np.round(np.logspace(1.0, math.log10(t_max), n_pts)).astype(np.int64))))
    return pts


def run_temp_dynamics(T, eq_dir, out_dir, ps_schedule, n_decorr_sw):
    tag = f"T{int(round(T * 100)):03d}"
    d_eq = np.load(os.path.join(eq_dir, f"equil_{tag}.npz"))
    pos0 = d_eq["pos"]  # (24, N, 3)
    sig0 = d_eq["sig"]  # (24, N)
    L = float(d_eq["L"][0])
    n_base = pos0.shape[0]
    N = pos0.shape[1]

    # Generate a 2nd independent equilibrated batch of 24 configs by evolving >= 3*tau_sw at ps=0.20
    # giving 48 independent equilibrated initial configurations!
    pos1 = pos0.copy()
    unw1 = pos1.copy()
    sig1 = sig0.copy()
    s_dec = np.array([99000001 + int(round(T * 1000)) * 1000 + 7919 * c for c in range(n_base)], dtype=np.uint64)
    t0 = time.time()
    delta_eq = 0.20 if T >= 0.50 else (0.19 if T >= 0.45 else 0.17)
    lmc.run_batch_equil(pos1, unw1, sig1, L, T, n_decorr_sw, delta_eq, 0.20, SMAX, 0.60, s_dec)
    pos_init = np.concatenate([pos0, pos1], axis=0)  # (48, N, 3)
    sig_init = np.concatenate([sig0, sig1], axis=0)  # (48, N)
    n_traj = pos_init.shape[0]
    print(f"\n=== Clock Dynamics T={T:.2f} (N={N}, n_traj={n_traj}, decorr={n_decorr_sw} sw in {time.time()-t0:.1f}s) ===", flush=True)

    npz_dict = {"T": np.array([T]), "L": np.array([L]), "a_hats": A_HATS, "delta": np.array([DELTA_DYN])}
    summary = {"T": T, "N": N, "L": L, "n_traj": n_traj, "delta": DELTA_DYN, "rules": {}, "clocks": {}}

    for ps_label, ps_val, t_max in ps_schedule:
        t1 = time.time()
        ts = make_log_times(t_max, n_pts=68)
        p_run = pos_init.copy()
        u_run = p_run.copy()
        s_run = sig_init.copy()
        seeds = np.array([
            500000001 + int(round(T * 1000)) * 100000 + int(round((ps_val + 1e-6) * 1e7)) * 100 + 104729 * c
            for c in range(n_traj)
        ], dtype=np.uint64)
        F_all, E_all, ad, asw, _ = lmc.run_batch_traj(
            p_run, u_run, s_run, L, T, ts, DELTA_DYN, ps_val, SMAX, 0.60, seeds, A_ARR, RHO
        )
        Fm = np.mean(F_all, axis=0)
        tau_50 = invert_logt(ts, Fm[:, 3], 0.50)
        tau_e = invert_logt(ts, Fm[:, 3], math.exp(-1.0))
        dt = time.time() - t1
        print(f"  ps={ps_label:>6s} (t_max={t_max:7d}): {dt:6.1f}s | F30_end={Fm[-1,3]:+.4f} | tau_0.5={tau_50:9.1f} | tau_1/e={tau_e:9.1f} | u={np.mean(E_all[:, -1]):.4f} | acc_d={np.mean(ad):.3f} acc_sw={np.mean(asw):.4f}", flush=True)

        npz_dict[f"ts_{ps_label}"] = ts
        npz_dict[f"F_{ps_label}"] = F_all.astype(np.float32)
        summary["rules"][ps_label] = {
            "p_s": ps_val, "t_max": int(t_max), "F30_end": float(Fm[-1, 3]),
            "tau_05": float(tau_50), "tau_1e": float(tau_e),
            "acc_disp": float(np.mean(ad)), "acc_sw": float(np.mean(asw)),
            "u_mean": float(np.mean(E_all[:, -1])), "wall_s": dt,
        }

    # Compute clock mismatches for all relevant (ref, sw) pairs!
    stages = [0.75, 0.70, 0.65, 0.60, 0.50, 0.40, 0.30, 0.25]
    pairs = []
    labels = [p[0] for p in ps_schedule]
    if "1e-4" in labels:
        for sw_l in ["1e-3", "1e-2", "1e-1"]:
            if sw_l in labels:
                pairs.append(("1e-4", sw_l))
    if "1e-3" in labels and "1e-1" in labels:
        pairs.append(("1e-3", "1e-1"))
    if "0" in labels and "1e-1" in labels:
        pairs.append(("0", "1e-1"))

    print("  Clock mismatch Delta log10 h(a_hat=0.15 / 0.30) +/- SE:", flush=True)
    for ref_l, sw_l in pairs:
        dl, dl_se, df, df_se = bootstrap_clock(
            npz_dict[f"ts_{ref_l}"], npz_dict[f"F_{ref_l}"].astype(np.float64),
            npz_dict[f"ts_{sw_l}"], npz_dict[f"F_{sw_l}"].astype(np.float64),
            stages, n_boot=400, seed=2026 + int(round(T * 100))
        )
        key = f"{sw_l}_vs_{ref_l}"
        summary["clocks"][key] = {
            "ref": ref_l, "sw": sw_l, "stages": stages,
            "dlogh_mean": np.where(np.isnan(dl), None, dl).tolist(),
            "dlogh_se": np.where(np.isnan(dl_se), None, dl_se).tolist(),
            "dfeq_mean": np.where(np.isnan(df), None, df).tolist(),
            "dfeq_se": np.where(np.isnan(df_se), None, df_se).tolist(),
        }
        # Print concise line for a_hat=0.15 (col 0) at F=0.75, 0.65, 0.50, 0.30
        parts = []
        for idx_s in [0, 2, 4, 6]:
            v = dl[idx_s, 0]; e = dl_se[idx_s, 0]
            if not math.isnan(v):
                parts.append(f"F={stages[idx_s]:.2f}: {v:+.4f}+/-{e:.4f}")
        print(f"    {key:>12s}: " + " | ".join(parts), flush=True)

    np.savez_compressed(os.path.join(out_dir, f"traj_{tag}.npz"), **npz_dict)
    with open(os.path.join(out_dir, f"clock_{tag}.json"), "w") as f:
        json.dump(summary, f, indent=2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", choices=["T50_55_60_70", "T45_40"], required=True)
    ap.add_argument("--eq_dir", default="/workspace/work/PC-007116/equil_out")
    ap.add_argument("--out_dir", default="/workspace/work/PC-007116/clock_out")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    if args.group == "T50_55_60_70":
        run_temp_dynamics(0.70, args.eq_dir, args.out_dir, [
            ("0",    0.0,   30000),
            ("1e-4", 1e-4,  30000),
            ("1e-3", 1e-3,  20000),
            ("1e-2", 1e-2,  15000),
            ("1e-1", 1e-1,  10000),
        ], n_decorr_sw=10000)

        run_temp_dynamics(0.60, args.eq_dir, args.out_dir, [
            ("0",    0.0,   150000),
            ("1e-4", 1e-4,  120000),
            ("1e-3", 1e-3,   50000),
            ("1e-2", 1e-2,   25000),
            ("1e-1", 1e-1,   15000),
        ], n_decorr_sw=15000)

        run_temp_dynamics(0.55, args.eq_dir, args.out_dir, [
            ("0",    0.0,   600000),
            ("1e-4", 1e-4,  400000),
            ("1e-3", 1e-3,  120000),
            ("1e-2", 1e-2,   50000),
            ("1e-1", 1e-1,   25000),
        ], n_decorr_sw=20000)

        run_temp_dynamics(0.50, args.eq_dir, args.out_dir, [
            ("0",    0.0,   1500000),
            ("1e-4", 1e-4,  2500000),
            ("1e-3", 1e-3,   400000),
            ("1e-2", 1e-2,   120000),
            ("1e-1", 1e-1,    50000),
        ], n_decorr_sw=30000)

    elif args.group == "T45_40":
        run_temp_dynamics(0.45, args.eq_dir, args.out_dir, [
            ("1e-4", 1e-4,  2000000),
            ("1e-3", 1e-3,  1500000),
            ("1e-2", 1e-2,   300000),
            ("1e-1", 1e-1,   120000),
        ], n_decorr_sw=70000)

        run_temp_dynamics(0.40, args.eq_dir, args.out_dir, [
            ("1e-3", 1e-3,  2000000),
            ("1e-2", 1e-2,   600000),
            ("1e-1", 1e-1,   250000),
        ], n_decorr_sw=160000)


if __name__ == "__main__":
    main()
