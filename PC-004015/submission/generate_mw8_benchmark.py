#!/usr/bin/env python3
"""Generate the 8 Milky Way classical dSph benchmark fits (`MW8_GS`) directly from
the raw photometric and spectroscopic star catalogs of `justinread/gravsphere`.

Input Data References:
  - Repository: https://github.com/justinread/gravsphere/tree/master/Data/Walker_dwarfs
  - Files: {car,dra,for,leo1,leo2,scl,sex,umi}_justin1_{phot,spec}.dat
    (Compiled from Walker et al. 2009, Mateo et al. 2008, Spencer et al. 2017/2018,
    and Read, Walker & Steger 2019, arXiv:1808.06634).
  - Distances & stellar masses: Julio et al. (2025, arXiv:2510.06905, Table 1).

Usage:
  python3 generate_mw8_benchmark.py --data-dir /path/to/walker_dwarfs --out-dir ./out_mw8 [--download] [--sensitivity]
"""
import argparse
import json
import os
import urllib.request
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np

from gravsphere_engine import (
    ARCMIN_PER_RAD,
    binulate_catalog,
    extract_intersections,
    run_gravsphere_mcmc,
    safe_nanmean,
    summarize_per_x,
)

RAW_BASE_URL = "https://raw.githubusercontent.com/justinread/gravsphere/master/Data/Walker_dwarfs"

# Parameters matching Julio et al. (2025, Table 1) and Read et al. (2019, Table 1)
MW8_SPEC = [
    {"name": "Carina",    "pfx": "car",  "d_kpc": 106.0, "Mstar": 0.38e6, "target_per_bin": 30.0},
    {"name": "Draco",     "pfx": "dra",  "d_kpc":  76.0, "Mstar": 0.29e6, "target_per_bin": 30.0},
    {"name": "Fornax",    "pfx": "for",  "d_kpc": 138.0, "Mstar": 43.0e6, "target_per_bin": 50.0},
    {"name": "LeoI",      "pfx": "leo1", "d_kpc": 254.0, "Mstar":  5.5e6, "target_per_bin": 25.0},
    {"name": "LeoII",     "pfx": "leo2", "d_kpc": 233.0, "Mstar": 0.74e6, "target_per_bin": 25.0},
    {"name": "Sculptor",  "pfx": "scl",  "d_kpc":  86.0, "Mstar":  2.3e6, "target_per_bin": 40.0},
    {"name": "Sextans",   "pfx": "sex",  "d_kpc":  86.0, "Mstar": 0.44e6, "target_per_bin": 30.0},
    {"name": "UrsaMinor", "pfx": "umi",  "d_kpc":  76.0, "Mstar": 0.29e6, "target_per_bin": 30.0},
]


def download_walker_dwarfs(data_dir):
    os.makedirs(data_dir, exist_ok=True)
    for g in MW8_SPEC:
        pfx = g["pfx"]
        for suffix in ("phot", "spec"):
            dst = os.path.join(data_dir, f"{pfx}_{suffix}.dat")
            alt = os.path.join(data_dir, f"{pfx}_justin1_{suffix}.dat")
            if os.path.exists(dst) or os.path.exists(alt):
                continue
            url = f"{RAW_BASE_URL}/{pfx}_justin1_{suffix}.dat"
            print(f"Downloading {url} -> {dst}")
            urllib.request.urlretrieve(url, dst)


def _resolve_file(data_dir, pfx, suffix):
    for cand in (f"{pfx}_justin1_{suffix}.dat", f"{pfx}_{suffix}.dat"):
        path = os.path.join(data_dir, cand)
        if os.path.exists(path):
            return path
    raise FileNotFoundError(f"Missing {pfx}_{suffix}.dat in {data_dir}; pass --download to fetch.")


def _fit_one_dwarf(args):
    k, g, data_dir, n_walkers, n_steps, burn, prior_mode, clip_sigma, base_seed = args
    f_phot = _resolve_file(data_dir, g["pfx"], "phot")
    f_spec = _resolve_file(data_dir, g["pfx"], "spec")

    # Follow binulator_apis.py:walker_api column mapping
    dp = np.genfromtxt(f_phot, dtype=np.float64)
    R_phot = dp[:, 4] * g["d_kpc"] / ARCMIN_PER_RAD
    w_phot = dp[:, 10]

    dk = np.genfromtxt(f_spec, dtype=np.float64)
    gotvz = np.where(dk[:, 6] != 0.0)[0]
    R_kin = dk[gotvz, 4] * g["d_kpc"] / ARCMIN_PER_RAD
    vz = dk[gotvz, 6]
    vz_err = dk[gotvz, 7]
    w_kin = dk[gotvz, 15]

    bdat = binulate_catalog(
        R_phot,
        w_phot,
        R_kin,
        vz,
        vz_err,
        w_kin,
        Mstar=g["Mstar"],
        target_per_bin=g["target_per_bin"],
        max_bins=50,
        min_bins=7,
        clip_sigma=clip_sigma,
        seed=base_seed + 100 + k,
    )
    bdat["name"] = g["name"]
    bdat["d_kpc"] = g["d_kpc"]

    r_kin = np.asarray(bdat["r_kin"], dtype=np.float64)
    r_eval = np.geomspace(r_kin[0], r_kin[-1], 45)
    fit = run_gravsphere_mcmc(
        bdat,
        r_eval=r_eval,
        n_walkers=n_walkers,
        n_steps=n_steps,
        burn=burn,
        prior_mode=prior_mode,
        nr=56,
        nth=36,
        seed=base_seed + 200 + k,
    )
    bench = {
        "name": g["name"],
        "Rhalf_kpc": bdat["Rhalf"],
        "Mstar": g["Mstar"],
        "r_kin": bdat["r_kin"],
        **fit,
    }
    return bdat, bench


def run_suite(data_dir, n_walkers=48, n_steps=600, burn=300, prior_mode="julio25_wide", clip_sigma=None, base_seed=1000, workers=8):
    tasks = [(k, g, data_dir, n_walkers, n_steps, burn, prior_mode, clip_sigma, base_seed) for k, g in enumerate(MW8_SPEC)]
    with ProcessPoolExecutor(max_workers=min(workers, len(tasks))) as ex:
        results = list(ex.map(_fit_one_dwarf, tasks))
    binned = [r[0] for r in results]
    bench = [r[1] for r in results]
    return binned, bench


def main():
    ap = argparse.ArgumentParser(description="Generate MW8_GS benchmark from raw Walker_dwarfs catalogs.")
    ap.add_argument("--data-dir", required=True, help="Directory holding Walker_dwarfs .dat files")
    ap.add_argument("--out-dir", required=True, help="Output directory for mw_binned.json and mw_bench.json")
    ap.add_argument("--download", action="store_true", help="Download missing Walker_dwarfs files from GitHub")
    ap.add_argument("--n-walkers", type=int, default=48)
    ap.add_argument("--n-steps", type=int, default=600)
    ap.add_argument("--burn", type=int, default=300)
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--sensitivity", action="store_true", help="Also run 3-sigma clip and Read+19 isotropic-core sensitivity checks")
    args = ap.parse_args()

    if args.download:
        download_walker_dwarfs(args.data_dir)
    os.makedirs(args.out_dir, exist_ok=True)

    grid_x = np.arange(-14.25, -11.24, 0.25)
    mid_xs = [-13.25, -13.0, -12.75, -12.5]
    hi_xs = [-12.0, -11.75, -11.5]

    configs = [("baseline_julio25_wide", "julio25_wide", None)]
    if args.sensitivity:
        configs.extend([
            ("clip3sig_julio25_wide", "julio25_wide", 3.0),
            ("clip3sig_read19_iso",   "read19_iso",   3.0),
        ])

    for tag, pmode, csig in configs:
        binned, bench = run_suite(
            args.data_dir,
            n_walkers=args.n_walkers,
            n_steps=args.n_steps,
            burn=args.burn,
            prior_mode=pmode,
            clip_sigma=csig,
            base_seed=args.seed,
            workers=args.workers,
        )
        if tag == "baseline_julio25_wide":
            with open(os.path.join(args.out_dir, "mw_binned.json"), "w") as f:
                json.dump(binned, f)
            with open(os.path.join(args.out_dir, "mw_bench.json"), "w") as f:
                json.dump(bench, f)
        s_all = summarize_per_x(extract_intersections(bench, grid_x, mode="gs"), min_n=2, seed=42)
        s_out = summarize_per_x(extract_intersections(bench, grid_x, mode="gs", outer_only=True), min_n=2, seed=42)
        mid_sig = safe_nanmean([s_all[x]["sig68_tot"] for x in mid_xs])
        mid_med = safe_nanmean([s_all[x]["med"] for x in mid_xs])
        hi_sig = safe_nanmean([s_all[x]["sig68_tot"] for x in hi_xs])
        hi_med = safe_nanmean([s_all[x]["med"] for x in hi_xs])
        print(
            f"[{tag:22s}] Mid: sig={mid_sig:.3f}, med={mid_med:.3f} | "
            f"High: sig={hi_sig:.3f}, med={hi_med:.3f} | "
            f"at -12.00: full={s_all[-12.0]['sig68_tot']:.3f}, outer={s_out[-12.0]['sig68_tot']:.3f}"
        )


if __name__ == "__main__":
    main()
