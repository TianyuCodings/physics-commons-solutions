#!/usr/bin/env python3
"""
run_survey.py
=============
End-to-end synthetic 21 cm HI survey & matched dynamical-equilibrium control
runner for Physics Commons PC-5805 (PC-005805).

Dependencies: Python 3 standard library, numpy, scipy ONLY (no h5py, no astropy).

Runs the exact same blind 3D tilted-ring + Iorio+17 ADC pipeline and quality
cuts on:
  1. Real FIRE-2 cosmological dwarfs ('FIRE2'),
  2. 1-to-1 matched thick-disc dynamical-equilibrium controls ('EQ_Matched':
     matched v_ref(r), Sigma_HI(R), M_HI, local sigma_1D(R), vertical thickness
     h_z / (c/a)_HI, stellar center offset, viewing geometry, beam, and noise),
  3. 1-to-1 matched thin-disc dynamical-equilibrium controls ('EQ_Thin':
     identical to EQ_Matched except h_z = 0.15 kpc and zero center offset,
     isolating pure blind geometry + beam + noise + ADC recovery error).

Quick regeneration of sample galaxies from bundled offline particle archive:
  python3 run_survey.py --sample-bundle sample_galaxies.npz --surveys S1_LV \
      --out-json /tmp/regen_sample.json --workers 4

Full survey regeneration from extracted FIRE-2 .npz directory:
  python3 run_survey.py --extracted-dir /path/to/extracted --out-json /path/to/survey_results.json \
      --workers 32
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
from concurrent.futures import ProcessPoolExecutor
import glob
import hashlib
import json
import math
import time

import numpy as np

from hi_cube_pipeline import analyze_hi_cube, build_3d_mask
from mock_hi_generator import (
    SURVEY_CONFIGS,
    generate_matched_equilibrium_galaxy,
    generate_mock_cube,
    sample_survey_geometries,
    stable_seed,
)

# Packed 31-element cube-summary vector layout (exact match to verify.py)
(
    DET, RES, MHI, RHI, NB, NR, INC, SIG, S3D, VOS, AK, AM, AN, RF, HI,
    IA, IS, IM, IMS, R05A, R05S, RFA, RFS, R2A, R2S, OA, OS, RAWA, RAWS, B2DA, B2DS,
) = range(31)


def _r(x, nd=4):
    if x is None:
        return None
    xf = float(x)
    if not math.isfinite(xf):
        return None
    return round(xf, nd)


def pack_block(res: dict):
    """Pack analyze_hi_cube output into a lossless compact 31-element list."""
    if not res or not res.get("detected", False):
        return [0] + [0] * 30
    if not res.get("resolved", False):
        out = [1, 0] + [None] * 29
        out[MHI] = _r(res.get("m_hi_obs"), 1)
        out[NB] = _r(res.get("n_beams"), 4)
        out[NR] = int(res.get("n_rings", 0))
        out[INC] = _r(res.get("inc_kin"), 4)
        return out
    return [
        1,
        1,
        _r(res.get("m_hi_obs"), 1),
        _r(res.get("r_hi_kpc"), 4),
        _r(res.get("n_beams"), 4),
        int(res.get("n_rings", 0)),
        _r(res.get("inc_kin"), 4),
        _r(res.get("sigma_los"), 4),
        _r(res.get("sigma_3d"), 4),
        _r(res.get("v_over_sig"), 4),
        _r(res.get("a_kin"), 4),
        _r(res.get("a_morph"), 4),
        _r(res.get("a_ncm_rel"), 4),
        _r(res.get("res_frac"), 4),
        1 if res.get("has_inner", False) else 0,
        _r(res.get("in_abs"), 4),
        _r(res.get("in_sgn"), 4),
        _r(res.get("in_mid_abs"), 4),
        _r(res.get("in_mid_sgn"), 4),
        _r(res.get("r05_abs"), 4),
        _r(res.get("r05_sgn"), 4),
        _r(res.get("rfid_abs"), 4),
        _r(res.get("rfid_sgn"), 4),
        _r(res.get("r2_abs"), 4),
        _r(res.get("r2_sgn"), 4),
        _r(res.get("out_abs"), 4),
        _r(res.get("out_sgn"), 4),
        _r(res.get("raw3d_abs"), 4),
        _r(res.get("raw3d_sgn"), 4),
        _r(res.get("b2d_abs"), 4),
        _r(res.get("b2d_sgn"), 4),
    ]


def load_galaxy_dict(npz_path: str) -> dict:
    with np.load(npz_path) as d:
        return {k: d[k] for k in d.files}


def load_sample_bundle(bundle_path: str):
    """Load multi-galaxy compact .npz bundle created for offline sample regeneration."""
    with np.load(bundle_path) as d:
        gids = [str(x) for x in d["gal_ids"]]
        out = {}
        for gid in gids:
            pref = f"{gid}__"
            g = {}
            for k in d.files:
                if k.startswith(pref):
                    g[k[len(pref):]] = d[k]
            out[gid] = g
        return out


def run_single_cube(src: dict, geom: dict, survey_name: str, run_kin_blind: bool = False):
    """Synthesize one noisy 3D cube and analyze in opt_blind, opt_true_i, and optional kin_blind."""
    cfg = SURVEY_CONFIGS[survey_name]
    mc = generate_mock_cube(
        src["hi_pos"].astype(np.float64),
        src["hi_vel"].astype(np.float64),
        src["hi_m"].astype(np.float64),
        src["hi_sig_th"].astype(np.float64),
        geom["inc_deg"],
        geom["phi_deg"],
        geom["pa_deg"],
        geom["dist_mpc"],
        cfg,
        geom["noise_seed"],
        x_star_rot=src["x_star_rot"],
    )
    beam_pix = mc["beam_pix"]
    sig_beam = beam_pix / 2.354820045
    mask_opt = build_3d_mask(mc["cube"], sig_beam, beam_pix, prior_center=(mc["xc_star"], mc["yc_star"]))

    res_ob = analyze_hi_cube(
        mc["cube"], mc["vel"], mc["dv"], mc["beam_arcsec"], mc["beam_arcsec"],
        mc["pix_arcsec"], mc["dist_mpc"],
        center_xy=(mc["xc_star"], mc["yc_star"]),
        fixed_inc_deg=None, fit_center=False, truth=src, precomputed_mask=mask_opt,
    )
    res_ti = analyze_hi_cube(
        mc["cube"], mc["vel"], mc["dv"], mc["beam_arcsec"], mc["beam_arcsec"],
        mc["pix_arcsec"], mc["dist_mpc"],
        center_xy=(mc["xc_star"], mc["yc_star"]),
        fixed_inc_deg=geom["inc_deg"], fit_center=False, truth=src, precomputed_mask=mask_opt,
    )
    res_kb = None
    if run_kin_blind:
        mask_kin = build_3d_mask(mc["cube"], sig_beam, beam_pix, prior_center=None)
        res_kb = analyze_hi_cube(
            mc["cube"], mc["vel"], mc["dv"], mc["beam_arcsec"], mc["beam_arcsec"],
            mc["pix_arcsec"], mc["dist_mpc"],
            center_xy=None, fixed_inc_deg=None, fit_center=True, truth=src, precomputed_mask=mask_kin,
        )

    entry = [
        SURVEY_CONFIGS[survey_name]["code"],
        round(geom["inc_deg"], 3),
        round(geom["dist_mpc"], 3),
        pack_block(res_ob),
        pack_block(res_ti),
    ]
    if run_kin_blind:
        entry.append(pack_block(res_kb))
    return entry


def process_suite_worker(task):
    """Run all requested surveys for one (galaxy, suite) pair (maximizes parallelism)."""
    gid, gal_src, suite_name, surveys, run_kin_blind = task
    t0 = time.time()
    gal = load_galaxy_dict(gal_src) if isinstance(gal_src, str) else gal_src

    eq_meta = None
    if suite_name == "FIRE2":
        src = gal
    else:
        eq_seed = stable_seed("eq_cloud", gid, suite_name)
        src = generate_matched_equilibrium_galaxy(gal, mode=suite_name, seed=eq_seed, n_part=60000)
        eq_meta = {
            "hz_kpc": _r(src["hz_used"], 4),
            "ca_eq": _r(src["ca_eq"], 4),
            "pfloor": _r(src["pressure_floor_frac"], 4),
            "sig_med": _r(src["sig_tot_med"], 3),
            "rd_kpc": _r(src["rd_kpc"], 3),
        }

    cubes = []
    for sname in surveys:
        geoms = sample_survey_geometries(gid, sname)
        kb_flag = run_kin_blind and (sname == "S1_LV") and (suite_name in ("FIRE2", "EQ_Matched"))
        for gm in geoms:
            cubes.append(run_single_cube(src, gm, sname, run_kin_blind=kb_flag))

    gal_meta = None
    if suite_name == "FIRE2":
        gal_meta = {
            "gid": gid,
            "pop": str(gal["pop"]),
            "m_hi": _r(float(gal["m_hi"]), 1),
            "v_ref_max": _r(float(gal["v_ref_max"]), 4),
            "r_fid": _r(float(gal["r_fid"]), 4),
            "r90_hi": _r(float(gal["r90_hi"]), 4),
            "ca_hi": _r(float(gal["ca_hi"]), 4),
            "kappa_rot_hi": _r(float(gal["kappa_rot_hi"]), 4),
            "star_offset_kpc": _r(float(gal["star_offset_kpc"]), 4),
            "f_eps_all": _r(float(gal["f_eps_all"]), 4),
            "f_eps_in": _r(float(gal["f_eps_in"]), 4),
            "med_eps_in": _r(float(gal["med_eps_in"]), 4),
            "asph_in": _r(float(gal["asph_in"]), 4),
            "vp3_err_in": _r(float(gal["vp3_err_in"]), 4),
            "va3_err_in": _r(float(gal["va3_err_in"]), 4),
            "va3_sgn_in": _r(float(gal["va3_sgn_in"]), 4),
        }

    return gid, suite_name, cubes, gal_meta, eq_meta, round(time.time() - t0, 2)


def summarize_quick(records, survey_code=0):
    def count_t1(recs, key):
        vals = []
        for r in recs:
            cs = r["fire2"] if key == "FIRE2" else r["controls"].get(key, [])
            for c in cs:
                if c[0] != survey_code:
                    continue
                b = c[3]
                if b and len(b) >= 31 and b[DET] == 1 and b[RES] == 1 and b[HI] == 1:
                    if b[NB] >= 3.0 and b[NR] >= 3 and 30.0 <= b[INC] <= 80.0 and b[VOS] >= 2.0 and b[AK] <= 0.30 and b[RF] <= 0.35 and b[AM] <= 0.45:
                        vals.append(b[IA])
        return vals

    for key in ["FIRE2", "EQ_Matched", "EQ_Thin"]:
        vals = count_t1(records, key)
        if vals:
            arr = np.array(vals)
            print(f"  [{key:10s}] S1_LV T1: N={len(arr):4d} | med|dV/V|={100*np.median(arr):5.1f}% | f(>20%)={100*np.mean(arr>0.20):5.1f}%", flush=True)


def main():
    ap = argparse.ArgumentParser(description="Run PC-5805 synthetic 21 cm survey & matched equilibrium controls.")
    ap.add_argument("--extracted-dir", default=None, help="Directory containing per-galaxy extracted .npz files.")
    ap.add_argument("--sample-bundle", default=None, help="Compact multi-galaxy offline .npz bundle.")
    ap.add_argument("--galaxies", nargs="+", default=None, help="Subset of galaxy IDs to run.")
    ap.add_argument("--surveys", nargs="+", default=["S1_LV", "S1_4Mpc", "S2_WALLABY"], choices=list(SURVEY_CONFIGS.keys()))
    ap.add_argument("--controls", nargs="+", default=["EQ_Matched", "EQ_Thin"],
                    choices=["EQ_Matched", "EQ_Matched_ZeroOff", "EQ_Thin"])
    ap.add_argument("--no-controls", action="store_true", help="Skip equilibrium control suites.")
    ap.add_argument("--no-kin-blind", action="store_true", help="Skip kin_blind centering mode.")
    ap.add_argument("--workers", type=int, default=8, help="Parallel worker processes.")
    ap.add_argument("--out-json", required=True, help="Output catalog JSON path.")
    args = ap.parse_args()

    controls = [] if args.no_controls else list(args.controls)
    suites = ["FIRE2"] + controls
    run_kb = not args.no_kin_blind

    gal_items = []
    if args.sample_bundle is not None:
        gmap = load_sample_bundle(args.sample_bundle)
        gids = sorted(gmap.keys()) if args.galaxies is None else [g for g in args.galaxies if g in gmap]
        for gid in gids:
            gal_items.append((gid, gmap[gid]))
    elif args.extracted_dir is not None:
        npzs = sorted(glob.glob(os.path.join(args.extracted_dir, "*.npz")))
        for p in npzs:
            gid = os.path.basename(p)[:-4]
            if args.galaxies is not None and gid not in set(args.galaxies):
                continue
            gal_items.append((gid, p))
    else:
        raise ValueError("Must specify either --extracted-dir or --sample-bundle")

    tasks = [(gid, src, st, args.surveys, run_kb) for gid, src in gal_items for st in suites]
    print(f"Running {len(gal_items)} galaxies x {len(suites)} suites = {len(tasks)} tasks across surveys={args.surveys}, workers={args.workers}...", flush=True)
    t0 = time.time()

    by_gid = {gid: {"eq_meta": {}, "controls": {}} for gid, _ in gal_items}
    if args.workers > 1 and len(tasks) > 1:
        with ProcessPoolExecutor(max_workers=min(args.workers, len(tasks))) as ex:
            for i, (gid, st, cubes, gmeta, emeta, dt) in enumerate(ex.map(process_suite_worker, tasks), 1):
                if st == "FIRE2":
                    by_gid[gid].update(gmeta)
                    by_gid[gid]["fire2"] = cubes
                else:
                    by_gid[gid]["controls"][st] = cubes
                    by_gid[gid]["eq_meta"][st] = emeta
                if i % 30 == 0 or i == len(tasks):
                    print(f"  progress: {i}/{len(tasks)} tasks ({time.time() - t0:.1f}s)", flush=True)
    else:
        for i, tk in enumerate(tasks, 1):
            gid, st, cubes, gmeta, emeta, dt = process_suite_worker(tk)
            if st == "FIRE2":
                by_gid[gid].update(gmeta)
                by_gid[gid]["fire2"] = cubes
            else:
                by_gid[gid]["controls"][st] = cubes
                by_gid[gid]["eq_meta"][st] = emeta
            if i % 10 == 0 or i == len(tasks):
                print(f"  progress: {i}/{len(tasks)} tasks ({time.time() - t0:.1f}s)", flush=True)

    records = [by_gid[gid] for gid in sorted(by_gid.keys())]
    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    payload = {
        "surveys": args.surveys,
        "controls": controls,
        "n_galaxies": len(records),
        "galaxies": records,
    }
    raw_bytes = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    with open(args.out_json, "wb") as f:
        f.write(raw_bytes)
    sha = hashlib.sha256(raw_bytes).hexdigest()
    print(f"\nSurvey complete in {time.time() - t0:.1f}s -> {args.out_json} (sha256={sha})", flush=True)
    if "S1_LV" in args.surveys:
        summarize_quick(records, survey_code=0)


if __name__ == "__main__":
    main()
