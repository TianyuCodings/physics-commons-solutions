#!/usr/bin/env python3
"""
Stratified Geodesic-Ball Monte Carlo Estimator for Physics Commons problem
PC-009318 (PC-9318):
  "Differential cross section of a planar three-body Lagrange beam"
  Equal masses m_1 = m_2 = m_3 = 1, G = 1, E = 1.

Self-contained (uses the integrator in sibling global_survey.py), deterministic
Monte Carlo estimator computing unbiased geodesic-ball averages
  f_bar_R(omega*; r) = (1 / Vol(B_r(omega*))) * integral_{||b|| <= R} 1_{SC(b) in B_r(omega*)} d^3 b
for ALL 12 canonical benchmark directions P1..P12 (including P3) across four
geodesic ball radii r in {0.04, 0.06, 0.08, 0.10} rad and eight target-agnostic
radial shells partitioning ||b|| in [0, 80] in the D_3 fundamental domain B_fund
(3,008,000 B_fund = 18,048,000 full-space orbits).

Exact D_3 symmetry accounting:
  For each sampled b_i in B_fund, all 6 group images g . SC(b_i) (g in D_3)
  are checked against B_r(omega*), counting multiplicity c_i in {0, ..., 6}.
  Because R^3 = disjoint_union_{g in D_3} g . B_fund (up to measure zero),
    hat{mu}_s = (V_{s,fund} / V_ball(r)) * mean(c_i)
  is an exact unbiased estimator of the stratum contribution to f_bar_R(omega*; r),
  where V_ball(r) = 2*pi*(r - sin(r)*cos(r)) is the exact round S^3 ball volume.

Important methodological scope:
  Geodesic-ball Monte Carlo estimates a ball-averaged, beam-truncated density
  f_bar_{R=80}(omega*; r) and does NOT prove pointwise completeness of branch
  enumeration (small-|b| chaotic branches can carry negligible mass while
  finite-ball curvature, nearby singular strata C_ij / S_{ij,jk} / T_{ij,jk,kl},
  and outer-shell rare-hit variance affect finite-r averages).

Outputs (written to script directory by default):
  - mc_estimator_output.json
  - mc_estimator_raw.txt
"""

import argparse
import concurrent.futures
import json
import math
import os
import sys
import time
import numpy as np

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from global_survey import (
    HAS_NUMBA, njit, E_VAL, SQRT3, INV_SQRT2,
    Z1R, Z1I, Z2R, Z2I, dopri5_scatter_survey,
)

# Canonical 12 benchmark targets & verified branch sums (from verified 78-branch atlas)
# Tuple: (name, omega_raw, f_branches_all, f_branches_R80, f_branches_R10, f_branches_R2p5, d_sing_min)
BENCHMARKS_META = [
    ("P1_Born",         [0.9981053979093211, -0.059886323874559264, 0.009981053979093211, 0.009981053979093211],
                        3.0673831e+09, 3.0673831e+09, 4.2531624e-03, 4.2531624e-03, 0.0181),
    ("P2_Lagrange90",   [0.0, -1.0, 0.0, 0.0],
                        3.7754604e+00, 3.7754604e+00, 3.7754604e+00, 3.7754604e+00, 0.2486),
    ("P3_Lagrange135",  [-INV_SQRT2, -INV_SQRT2, 0.0, 0.0],
                        1.4113950e-04, 1.4113950e-04, 1.4113950e-04, 1.4113950e-04, 0.1126),
    ("P4_Lminus_anti",  [0.0, 0.0, 0.5, 0.5 * SQRT3],
                        2.3276130e+00, 2.3276130e+00, 2.3276130e+00, 2.3276130e+00, 0.3812),
    ("P5_Lminus_nearC", [0.04328323024845001, 0.024989584635339162, 0.9987502603949663, 0.0],
                        4.4979578e+05, 4.4979578e+05, 2.7890708e-02, 2.7890708e-02, 0.0241),
    ("P6_C23_shadow",   [0.5147727669757416, 0.48477726677324595, 0.5147727669757416, -0.48477726677324595],
                        3.7948848e+04, 3.7948848e+04, 2.4338129e+00, 8.6668186e-03, 0.0247),
    ("P7_C23_lit2",     [0.49768773348547896, 0.5228659073895916, 0.49768773348547896, -0.4808586931374256],
                        3.2015260e+08, 1.9147097e+00, 1.9147097e+00, 1.9249074e-02, 0.0067),
    ("P8_Euler90",      [0.0, INV_SQRT2, -0.5 * SQRT3 * INV_SQRT2, 0.5 * INV_SQRT2],
                        2.5510154e+01, 2.5510154e+01, 2.5510154e+01, 1.6264175e+01, 0.2121),
    ("P9_Euler180",     [-INV_SQRT2, 0.0, -0.5 * INV_SQRT2, -0.5 * SQRT3 * INV_SQRT2],
                        2.5657350e+00, 2.5657350e+00, 2.5657350e+00, 8.2142859e-01, 0.2618),
    ("P10_NearDelta",   [0.5, 0.5, 0.4253364407842004, 0.5648795554284369],
                        1.8191963e+04, 1.8191963e+04, 2.6813805e+00, 2.4152682e-02, 0.0653),
    ("P11_IntNorth",    [-0.5 * SQRT3 * 0.5, 0.75, -0.5 * SQRT3 * 0.5, 0.25],
                        1.0764743e+01, 1.0764743e+01, 1.0764743e+01, 1.0495989e-01, 0.0754),
    ("P12_IntSouth",    [-0.25, -0.25 * SQRT3, 0.0, -0.5 * SQRT3],
                        2.1031342e+01, 2.1031342e+01, 2.1031342e+01, 2.2107178e-01, 0.1522),
]

TARGETS_ARR = np.array([
    np.array(m[1], dtype=np.float64) / np.linalg.norm(m[1]) for m in BENCHMARKS_META
], dtype=np.float64)

RADII = np.array([0.04, 0.06, 0.08, 0.10], dtype=np.float64)
COS_RADII = np.cos(RADII)
BALL_VOLS = np.array([2.0 * math.pi * (r - math.sin(r) * math.cos(r)) for r in RADII], dtype=np.float64)


@njit(cache=True)
def eval_mc_chunk_nb(ys, x1s, x2s, targets, cos_radii, s_init, t_max, max_steps):
    """
    Integrates a batch of B_fund orbits and accumulates exact D_3 hit counts
    sum_c (sum of c_i), sum_c2 (sum of c_i^2), and raw_orbits_hit (number of
    B_fund orbits with c_i > 0) for each (target m, radius k).
    """
    M = targets.shape[0]
    K = len(cos_radii)
    sum_c = np.zeros((M, K), dtype=np.int64)
    sum_c2 = np.zeros((M, K), dtype=np.int64)
    raw_hits = np.zeros((M, K), dtype=np.int64)
    c_loc = np.zeros(K, dtype=np.int64)

    n_hyp = 0
    n_cap = 0
    n_to = 0

    for i in range(len(ys)):
        st, o0, o1, o2, o3, dH = dopri5_scatter_survey(
            ys[i], x1s[i], x2s[i], s_init, t_max, 1e-10, 1e-12, max_steps
        )
        if st == 1:
            n_hyp += 1
            # Precompute all 6 D_3 images of (o0, o1, o2, o3)
            # g = 0,1,2: refl=False; g = 3,4,5: refl=True
            for m in range(M):
                t0, t1, t2, t3 = targets[m, 0], targets[m, 1], targets[m, 2], targets[m, 3]
                for k in range(K):
                    c_loc[k] = 0
                for g in range(6):
                    gk = g % 3
                    refl = g >= 3
                    zp_r = o0
                    zp_i = -o1 if refl else o1
                    zm_r = o2
                    zm_i = -o3 if refl else o3
                    if gk == 1:
                        nr = Z1R * zm_r - Z1I * zm_i
                        ni = Z1R * zm_i + Z1I * zm_r
                        zm_r, zm_i = nr, ni
                    elif gk == 2:
                        nr = Z2R * zm_r - Z2I * zm_i
                        ni = Z2R * zm_i + Z2I * zm_r
                        zm_r, zm_i = nr, ni
                    dot = zp_r * t0 + zp_i * t1 + zm_r * t2 + zm_i * t3
                    if dot > cos_radii[K - 1]:
                        for k in range(K):
                            if dot > cos_radii[k]:
                                c_loc[k] += 1
                for k in range(K):
                    ck = c_loc[k]
                    if ck > 0:
                        sum_c[m, k] += ck
                        sum_c2[m, k] += ck * ck
                        raw_hits[m, k] += 1
        elif st >= 2:
            n_cap += 1
        else:
            n_to += 1

    return sum_c, sum_c2, raw_hits, n_hyp, n_cap, n_to


def _mc_worker(args):
    rmin, rmax, n, seed, s_init, t_max, max_steps = args
    rng = np.random.default_rng(seed)
    u = rng.uniform(0.0, 1.0, n)
    r = (rmin**3 + u * (rmax**3 - rmin**3)) ** (1.0 / 3.0)
    cos_t = rng.uniform(0.0, 1.0, n)
    sin_t = np.sqrt(np.maximum(0.0, 1.0 - cos_t * cos_t))
    phi = rng.uniform(0.0, 2.0 * math.pi / 3.0, n)
    ys = r * cos_t
    x1s = r * sin_t * np.cos(phi)
    x2s = r * sin_t * np.sin(phi)
    sc, sc2, rh, nh, nc, nt = eval_mc_chunk_nb(
        ys, x1s, x2s, TARGETS_ARR, COS_RADII, s_init, t_max, max_steps
    )
    spot = []
    if seed % 1000 == 0:
        for idx in range(min(2, n)):
            st, o0, o1, o2, o3, dH = dopri5_scatter_survey(
                float(ys[idx]), float(x1s[idx]), float(x2s[idx]), s_init, t_max, 1e-10, 1e-12, max_steps
            )
            spot.append({
                "b": [float(ys[idx]), float(x1s[idx]), float(x2s[idx])],
                "status": int(st),
                "omega": [float(o0), float(o1), float(o2), float(o3)],
                "dH": float(dH),
            })
    return sc, sc2, rh, int(nh), int(nc), int(nt), spot


def main():
    parser = argparse.ArgumentParser(description="PC-009318 Stratified Geodesic-Ball MC Estimator")
    parser.add_argument("--quick", action="store_true", help="Run a small 1% smoke test")
    parser.add_argument("--workers", type=int, default=min(16, os.cpu_count() or 1))
    parser.add_argument("--out-dir", type=str, default=SCRIPT_DIR)
    args = parser.parse_args()

    t0 = time.time()
    scale = 0.01 if args.quick else 1.0

    # 8 seamless target-agnostic radial shells covering ||b|| in [0, 80] in B_fund
    # Total = 3,008,000 B_fund orbits = 18,048,000 full-space orbits!
    strata_spec = [
        (0.00, 0.25, int(512000 * scale), 2000.0, 15000.0, 150000),
        (0.25, 0.85, int(640000 * scale), 2000.0, 15000.0, 150000),
        (0.85, 2.50, int(384000 * scale), 2500.0, 18000.0, 150000),
        (2.50, 6.00, int(384000 * scale), 3000.0, 20000.0, 150000),
        (6.00, 10.0, int(512000 * scale), 3500.0, 22000.0, 150000),
        (10.0, 20.0, int(256000 * scale), 4500.0, 28000.0, 150000),
        (20.0, 40.0, int(192000 * scale), 7000.0, 38000.0, 150000),
        (40.0, 80.0, int(128000 * scale), 12000.0, 50000.0, 150000),
    ]

    if HAS_NUMBA:
        _ = eval_mc_chunk_nb(
            np.array([1.5]), np.array([0.1]), np.array([0.2]), TARGETS_ARR, COS_RADII, 2000.0, 10000.0, 50000
        )

    lines = []
    def log(msg):
        print(msg, flush=True)
        lines.append(msg)

    log(f"PC-009318 Stratified Geodesic-Ball MC Estimator (workers={args.workers}, numba={HAS_NUMBA}, quick={args.quick})")
    log("=" * 84)

    M = len(BENCHMARKS_META)
    K = len(RADII)
    S = len(strata_spec)

    # Store per-stratum statistics
    stratum_mu = np.zeros((S, M, K), dtype=np.float64)
    stratum_var = np.zeros((S, M, K), dtype=np.float64)
    stratum_sum_c = np.zeros((S, M, K), dtype=np.int64)
    stratum_raw_hits = np.zeros((S, M, K), dtype=np.int64)
    strata_meta = []
    spot_checks = []
    total_N_fund = 0

    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
        for s_idx, (rmin, rmax, tot_n, s_init, t_max, max_steps) in enumerate(strata_spec):
            ts = time.time()
            n_chunks = max(1, min(64, args.workers * 4))
            per_chunk = max(1, tot_n // n_chunks)
            actual_n = per_chunk * n_chunks
            total_N_fund += actual_n
            tasks = [
                (rmin, rmax, per_chunk, 30370000 + 1000 * s_idx + c, s_init, t_max, max_steps)
                for c in range(n_chunks)
            ]
            res = list(ex.map(_mc_worker, tasks))
            sc = sum(r[0] for r in res)
            sc2 = sum(r[1] for r in res)
            rh = sum(r[2] for r in res)
            nh = sum(r[3] for r in res)
            nc = sum(r[4] for r in res)
            nt = sum(r[5] for r in res)
            for r in res:
                for sp in r[6]:
                    sp["stratum"] = f"[{rmin}, {rmax}]"
                    spot_checks.append(sp)

            V_fund = (2.0 * math.pi / 9.0) * (rmax**3 - rmin**3)
            for m in range(M):
                for k in range(K):
                    mean_c = sc[m, k] / float(actual_n)
                    # Unbiased sample variance of c_i divided by actual_n
                    var_c = max(0.0, (sc2[m, k] / float(actual_n)) - mean_c * mean_c) * (
                        actual_n / max(1.0, float(actual_n - 1))
                    )
                    scale_w = V_fund / BALL_VOLS[k]
                    stratum_mu[s_idx, m, k] = scale_w * mean_c
                    stratum_var[s_idx, m, k] = (scale_w ** 2) * (var_c / float(actual_n))
                    stratum_sum_c[s_idx, m, k] = int(sc[m, k])
                    stratum_raw_hits[s_idx, m, k] = int(rh[m, k])

            dt = time.time() - ts
            strata_meta.append({
                "r_min": rmin, "r_max": rmax, "N_fund": actual_n, "N_full_equiv": actual_n * 6,
                "V_fund": V_fund, "V_full": 6.0 * V_fund,
                "n_hyp": nh, "n_cap": nc, "n_timeout": nt, "sec": round(dt, 2),
            })
            log(f"  Stratum [{rmin:5.2f}, {rmax:5.2f}]: N_fund={actual_n:7d} ({dt:5.1f}s), "
                f"hyp={nh:7d}, cap={nc:7d}, to={nt:4d} ({100*nt/actual_n:.3f}%)")

    log(f"\nTotal sampled: N_fund = {total_N_fund:,} ({6*total_N_fund:,} full-space orbits)")
    log("\nBenchmark Geodesic-Ball MC Estimates (R_max = 80) vs Certified Branch Lower Bounds:")
    log(f"{'Name':16s} | {'f_br(<=80)':12s} | {'r=0.04':19s} | {'r=0.06':19s} | {'r=0.08':19s} | {'r=0.10':19s} | {'d_sing':6s}")
    log("-" * 124)

    benchmarks_out = []
    for m, (name, om_raw, f_all, f_80, f_10, f_25, d_sing) in enumerate(BENCHMARKS_META):
        radii_out = {}
        row_strs = []
        for k, r in enumerate(RADII):
            mu_80 = float(np.sum(stratum_mu[:, m, k]))
            se_80 = float(math.sqrt(np.sum(stratum_var[:, m, k])))
            mu_10 = float(np.sum(stratum_mu[:5, m, k]))
            se_10 = float(math.sqrt(np.sum(stratum_var[:5, m, k])))
            mu_25 = float(np.sum(stratum_mu[:3, m, k]))
            se_25 = float(math.sqrt(np.sum(stratum_var[:3, m, k])))
            hits_fund_80 = int(np.sum(stratum_raw_hits[:, m, k]))
            hits_d3_80 = int(np.sum(stratum_sum_c[:, m, k]))
            z_80 = ((f_80 - mu_80) / se_80) if se_80 > 0 else None

            per_s = []
            for s_idx in range(S):
                per_s.append({
                    "r_range": [strata_meta[s_idx]["r_min"], strata_meta[s_idx]["r_max"]],
                    "raw_hits_fund": int(stratum_raw_hits[s_idx, m, k]),
                    "hits_d3": int(stratum_sum_c[s_idx, m, k]),
                    "mu": float(stratum_mu[s_idx, m, k]),
                    "se": float(math.sqrt(stratum_var[s_idx, m, k])),
                })
            radii_out[f"{r:.2f}"] = {
                "r": float(r), "V_ball": float(BALL_VOLS[k]),
                "intersects_singular_stratum": bool(r >= d_sing),
                "R80": {"mean": mu_80, "se": se_80, "raw_hits_fund": hits_fund_80, "hits_d3": hits_d3_80, "z_vs_f_br80": z_80},
                "R10": {"mean": mu_10, "se": se_10, "raw_hits_fund": int(np.sum(stratum_raw_hits[:5, m, k])), "hits_d3": int(np.sum(stratum_sum_c[:5, m, k]))},
                "R2p5": {"mean": mu_25, "se": se_25, "raw_hits_fund": int(np.sum(stratum_raw_hits[:3, m, k])), "hits_d3": int(np.sum(stratum_sum_c[:3, m, k]))},
                "per_stratum": per_s,
            }
            if hits_fund_80 > 0:
                row_strs.append(f"{mu_80:8.2e}+/-{se_80:7.1e}")
            else:
                row_strs.append(f"{'0 hits':>19s}")

        log(f"{name:16s} | {f_80:12.4e} | " + " | ".join(row_strs) + f" | {d_sing:6.4f}")
        benchmarks_out.append({
            "name": name, "omega": TARGETS_ARR[m].tolist(),
            "f_branches_all": f_all, "f_branches_R80": f_80,
            "f_branches_R10": f_10, "f_branches_R2p5": f_25,
            "d_nearest_infinite_b_singularity": d_sing,
            "radii": radii_out,
        })

    # Detailed print for key benchmarks (especially P2, P3, P4, P8, P9, P11, P12)
    log("\nDetailed Stratum Breakdown (r = 0.06, plus r = 0.08 & 0.10 for P3):")
    for bm in benchmarks_out:
        r_key = "0.10" if bm["name"] == "P3_Lagrange135" else "0.06"
        rd = bm["radii"][r_key]
        r80 = rd["R80"]
        z_str = f"{r80['z_vs_f_br80']:+.2f} sigma" if r80["z_vs_f_br80"] is not None else "N/A"
        log(f"  {bm['name']:16s} (r={r_key}): f_br(<=80)={bm['f_branches_R80']:.6e}, "
            f"MC_R80={r80['mean']:.6e} +/- {r80['se']:.3e} (hits_fund={r80['raw_hits_fund']}, hits_D3={r80['hits_d3']}, diff={z_str})")
        for ps in rd["per_stratum"]:
            if ps["raw_hits_fund"] > 0:
                log(f"      shell [{ps['r_range'][0]:4.2f},{ps['r_range'][1]:5.2f}]: "
                    f"hits_fund={ps['raw_hits_fund']:4d} (D3={ps['hits_d3']:4d}), "
                    f"contrib={ps['mu']:.4e} +/- {ps['se']:.2e}")
        if bm["name"] == "P3_Lagrange135":
            for rk2 in ["0.06", "0.08"]:
                rd2 = bm["radii"][rk2]["R80"]
                log(f"    P3 (r={rk2}): MC_R80={rd2['mean']:.6e} +/- {rd2['se']:.3e} (hits_fund={rd2['raw_hits_fund']}, hits_D3={rd2['hits_d3']})")

    elapsed = time.time() - t0
    log(f"\nCompleted in {elapsed:.1f} s.")

    out_json = {
        "meta": {
            "R_max": 80.0, "E": E_VAL, "N_fund_total": total_N_fund,
            "N_full_equiv_total": 6 * total_N_fund, "radii": RADII.tolist(),
            "numba": HAS_NUMBA, "quick": args.quick, "elapsed_sec": round(elapsed, 2),
        },
        "strata": strata_meta,
        "benchmarks": benchmarks_out,
        "spot_checks": spot_checks,
    }
    os.makedirs(args.out_dir, exist_ok=True)
    json_path = os.path.join(args.out_dir, "mc_estimator_output.json")
    txt_path = os.path.join(args.out_dir, "mc_estimator_raw.txt")
    with open(json_path, "w") as f:
        json.dump(out_json, f, indent=2)
    with open(txt_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"Wrote {json_path} and {txt_path}", flush=True)


if __name__ == "__main__":
    main()
