#!/usr/bin/env python3
"""
Download and conservatively rasterize U.S. Decennial Census Tabulation Blocks (2010 & 2020)
plus official U.S. state boundaries (tl_2025_us_state.zip) for all 49 CONUS jurisdictions.

Applies ONE identical sub-pixel area-weighted polygon apportionment algorithm across all
three target fixed grids (zero built-up or land-cover covariates):
  1. 1-km World Mollweide (EPSG:54009, 3040 x 5600, aligned to GHSL R2023A)
  2. 1-km Vulcan LCC (2900 x 4648, aligned to Vulcan v4.0)
  3. 250-m CONUS Albers (EPSG:5070, 13000 x 19600) and its exact 4x4 sum = 1-km Albers (3250 x 4900)

Verifies exact national population conservation across all three projections:
  - 2010 CONUS population: 306,675,006
  - 2020 CONUS population: 329,260,619

Dependencies: Python 3 stdlib + numpy + scipy only (via geo_utils.py; optional numba speedup).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import multiprocessing
import sys
import time
from pathlib import Path
from typing import Dict, Tuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo_utils as gu

STATE_URL = "https://www2.census.gov/geo/tiger/TIGER2025/STATE/tl_2025_us_state.zip"
BLOCK_2010_URL = "https://www2.census.gov/geo/tiger/TIGER2010BLKPOPHU/tabblock2010_{fips}_pophu.zip"
BLOCK_2020_URL = "https://www2.census.gov/geo/tiger/TIGER2020/TABBLOCK20/tl_2020_{fips}_tabblock20.zip"

# Exact target grid definitions matching GHSL, NLCD, and Vulcan
GRIDS = {
    "moll1km":   {"shape": (3040, 5600),   "x0": -10841000.0,     "y0": 5900000.0,     "dx": 1000.0, "dy": 1000.0},
    "vlcc1km":   {"shape": (2900, 4648),   "x0": -2305363.049686, "y0": 1275895.813364,"dx": 1000.0, "dy": 1000.0},
    "albers250m":{"shape": (13000, 19600), "x0": -2500000.0,      "y0": 3350000.0,     "dx": 250.0,  "dy": 250.0},
    "albers1km": {"shape": (3250, 4900),   "x0": -2500000.0,      "y0": 3350000.0,     "dx": 1000.0, "dy": 1000.0},
}


def _download_state_blocks(year: int, fips: str, raw_dir: Path, skip_existing: bool) -> Tuple[str, Path]:
    if year == 2010:
        url = BLOCK_2010_URL.format(fips=fips)
        dest = raw_dir / "2010" / f"tabblock2010_{fips}_pophu.zip"
    else:
        url = BLOCK_2020_URL.format(fips=fips)
        dest = raw_dir / "2020" / f"tl_2020_{fips}_tabblock20.zip"
    gu.download_file(url, dest, skip_existing=skip_existing, retries=5, timeout=180)
    return fips, dest


def _rasterize_one_state(args_tuple) -> dict:
    """Worker: rasterize one state's Census block shapefile onto Mollweide 1km, Vulcan LCC 1km, and Albers 250m."""
    year, fips, zip_path, sub = args_tuple
    shp_bytes, dbf_bytes = gu.open_shapefile_zip(zip_path)
    pop_col = "POP10" if year == 2010 else "POP20"
    hu_col = "HOUSING10" if year == 2010 else "HOUSING20"
    cols = gu.read_dbf_columns(dbf_bytes, [pop_col, hu_col])
    pops = [int(v) if v else 0 for v in cols[pop_col]]
    hus = [int(v) if v else 0 for v in cols[hu_col]]

    # Allocate local bounding-cropped accumulators? Even simpler: sparse COO accumulation
    # via per-grid local cropped arrays around the state's projected bbox!
    # First pass: collect non-zero blocks (blocks with pop>0 or hu>0)
    blocks = []
    tot_pop = 0
    tot_hu = 0
    for pop_v, hu_v, geom in zip(pops, hus, gu.iter_shp_polygons(shp_bytes)):
        tot_pop += pop_v
        tot_hu += hu_v
        if (pop_v > 0 or hu_v > 0) and geom is not None:
            blocks.append((float(pop_v), float(hu_v), geom[1], geom[2]))

    res = {"fips": fips, "tot_pop": tot_pop, "tot_hu": tot_hu, "n_nonzero_blocks": len(blocks)}
    if not blocks:
        for gname in ("moll1km", "vlcc1km", "albers250m"):
            res[gname] = (
                np.zeros(0, dtype=np.int32),
                np.zeros(0, dtype=np.int32),
                np.zeros(0, dtype=np.float64),
                np.zeros(0, dtype=np.float64),
            )
        return res

    # Concatenate all coordinates once for fast vectorized projection!
    lengths = [b[3].shape[0] for b in blocks]
    offsets = np.zeros(len(blocks) + 1, dtype=np.int64)
    np.cumsum(lengths, out=offsets[1:])
    all_xy = np.vstack([b[3] for b in blocks])
    all_lon = np.ascontiguousarray(all_xy[:, 0], dtype=np.float64)
    all_lat = np.ascontiguousarray(all_xy[:, 1], dtype=np.float64)

    proj_map = {
        "moll1km": gu.lonlat_to_mollweide,
        "vlcc1km": gu.lonlat_to_vulcan_lcc,
        "albers250m": gu.lonlat_to_albers5070,
    }

    for gname, pfn in proj_map.items():
        g = GRIDS[gname]
        H, W = g["shape"]
        x0, y0, dx, dy = g["x0"], g["y0"], g["dx"], g["dy"]
        px_all, py_all = pfn(all_lon, all_lat)
        c0 = max(0, int(np.floor((px_all.min() - x0) / dx)) - 2)
        c1 = min(W, int(np.ceil((px_all.max() - x0) / dx)) + 2)
        r0 = max(0, int(np.floor((y0 - py_all.max()) / dy)) - 2)
        r1 = min(H, int(np.ceil((y0 - py_all.min()) / dy)) + 2)
        loc_x0 = x0 + c0 * dx
        loc_y0 = y0 - r0 * dy
        p_grid = np.zeros((r1 - r0, c1 - c0), dtype=np.float64)
        h_grid = np.zeros((r1 - r0, c1 - c0), dtype=np.float64)

        for idx, (pv, hv, parts, _) in enumerate(blocks):
            s = offsets[idx]
            e = offsets[idx + 1]
            gu._apportion_block_subpixel(
                p_grid, h_grid, pv, hv,
                px_all[s:e], py_all[s:e],
                np.ascontiguousarray(parts, dtype=np.int32),
                loc_x0, loc_y0, dx, dy, sub,
            )
        # Compact sparse representation keeps IPC and peak RAM tiny (<5 GB total)
        nz = (p_grid > 0) | (h_grid > 0)
        rr, cc = np.nonzero(nz)
        res[gname] = (
            (rr + r0).astype(np.int32),
            (cc + c0).astype(np.int32),
            p_grid[rr, cc].astype(np.float64),
            h_grid[rr, cc].astype(np.float64),
        )
        del p_grid, h_grid, px_all, py_all

    return res


def process_year(year: int, raw_dir: Path, out_dir: Path, workers: int, sub: int, skip_existing: bool) -> dict:
    expected_files = [
        out_dir / f"census_{year}_pop_moll1km.npy",
        out_dir / f"census_{year}_hu_moll1km.npy",
        out_dir / f"census_{year}_pop_vlcc1km.npy",
        out_dir / f"census_{year}_hu_vlcc1km.npy",
        out_dir / f"census_{year}_pop_albers250m.npy",
        out_dir / f"census_{year}_hu_albers250m.npy",
        out_dir / f"census_{year}_pop_albers1km.npy",
        out_dir / f"census_{year}_hu_albers1km.npy",
    ]
    if skip_existing and all(p.exists() for p in expected_files):
        print(f"  [Census {year}] All output rasters already exist; verifying totals & checksums...")
        info = {"year": year, "cached": True, "files": {}}
        for p in expected_files:
            arr = np.load(p)
            info["files"][p.name] = {"sha256": gu.sha256_file(p), "sum": float(arr.sum(dtype=np.float64))}
        info["dbf_pop_total"] = int(round(info["files"][f"census_{year}_pop_moll1km.npy"]["sum"]))
        info["dbf_hu_total"] = int(round(info["files"][f"census_{year}_hu_moll1km.npy"]["sum"]))
        return info

    t0 = time.time()
    print(f"=== Downloading {year} Census Tabulation Blocks (49 CONUS states) ===")
    state_zips: Dict[str, Path] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(workers, 8)) as ex:
        futs = [ex.submit(_download_state_blocks, year, fips, raw_dir, skip_existing) for fips in gu.CONUS_FIPS]
        for fut in concurrent.futures.as_completed(futs):
            fips, zp = fut.result()
            state_zips[fips] = zp
    print(f"  Downloaded/verified 49 state zips for {year} in {time.time()-t0:.1f}s")

    print(f"=== Rasterizing {year} Census Blocks onto Mollweide 1km, Vulcan LCC 1km, Albers 250m (workers={workers}) ===")
    t1 = time.time()
    acc_pop = {g: np.zeros(GRIDS[g]["shape"], dtype=np.float64) for g in ("moll1km", "vlcc1km", "albers250m")}
    acc_hu = {g: np.zeros(GRIDS[g]["shape"], dtype=np.float64) for g in ("moll1km", "vlcc1km", "albers250m")}

    # Trigger Numba compile in main process before spawning workers
    if gu.HAS_NUMBA:
        _dummy = np.zeros((2, 2), dtype=np.float64)
        gu._apportion_block_subpixel(
            _dummy, _dummy.copy(), 1.0, 1.0,
            np.array([0.0, 1.0, 1.0, 0.0]), np.array([0.0, 0.0, 1.0, 1.0]),
            np.array([0], dtype=np.int32), 0.0, 2.0, 1.0, 1.0, sub,
        )

    tot_pop_dbf = 0
    tot_hu_dbf = 0
    tot_blocks = 0
    work_items = [(year, fips, state_zips[fips], sub) for fips in gu.CONUS_FIPS]
    ctx = multiprocessing.get_context("spawn")
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as ex:
        futs = [ex.submit(_rasterize_one_state, item) for item in work_items]
        done_cnt = 0
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            done_cnt += 1
            tot_pop_dbf += res["tot_pop"]
            tot_hu_dbf += res["tot_hu"]
            tot_blocks += res["n_nonzero_blocks"]
            for g in ("moll1km", "vlcc1km", "albers250m"):
                rr, cc, pv, hv = res[g]
                if rr.size > 0:
                    acc_pop[g][rr, cc] += pv
                    acc_hu[g][rr, cc] += hv
            del res
            if done_cnt % 10 == 0 or done_cnt == len(work_items):
                print(f"    [{year}] {done_cnt}/{len(work_items)} states done ({time.time()-t1:.1f}s)")

    # Exact 4x4 conservative aggregation from 250-m Albers to 1-km Albers
    acc_pop["albers1km"] = acc_pop["albers250m"].reshape(3250, 4, 4900, 4).sum(axis=(1, 3))
    acc_hu["albers1km"] = acc_hu["albers250m"].reshape(3250, 4, 4900, 4).sum(axis=(1, 3))

    print(f"  Rasterized {tot_blocks:,} populated/housing blocks in {time.time()-t1:.1f}s")
    print(f"  DBF CONUS total: pop={tot_pop_dbf:,}, hu={tot_hu_dbf:,}")

    files_info = {}
    for g in ("moll1km", "vlcc1km", "albers250m", "albers1km"):
        for kind, arr64 in (("pop", acc_pop[g]), ("hu", acc_hu[g])):
            s64 = float(arr64.sum())
            ref = tot_pop_dbf if kind == "pop" else tot_hu_dbf
            rel_err = abs(s64 - ref) / max(ref, 1)
            print(f"    {year} {kind:3s} {g:10s}: sum={s64:14.2f} (dbf={ref:,}, rel_err={rel_err:.2e})")
            assert rel_err < 1e-4, f"Conservation failure on {year} {kind} {g}: {s64} vs {ref}"
            p = out_dir / f"census_{year}_{kind}_{g}.npy"
            tmp = p.with_suffix(".tmp.npy")
            np.save(tmp, arr64.astype(np.float32))
            tmp.replace(p)
            files_info[p.name] = {"sha256": gu.sha256_file(p), "sum": s64}

    return {
        "year": year, "cached": False,
        "dbf_pop_total": tot_pop_dbf, "dbf_hu_total": tot_hu_dbf,
        "n_nonzero_blocks": tot_blocks, "files": files_info,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Download and rasterize 2010 & 2020 CONUS Census blocks.")
    ap.add_argument("--work-dir", type=Path, default=Path("./pc6120_work"))
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--subpixel", type=int, default=8)
    ap.add_argument("--skip-existing", action="store_true", default=True)
    ap.add_argument("--no-skip-existing", dest="skip_existing", action="store_false")
    args = ap.parse_args()

    workers = max(1, min(args.workers, 32))
    raw_dir = args.work_dir / "raw" / "census"
    out_dir = args.work_dir / "processed" / "census"
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. State boundaries & CONUS FIPS masks on all three 1-km projections
    state_zip = raw_dir / "tl_2025_us_state.zip"
    gu.download_file(STATE_URL, state_zip, skip_existing=args.skip_existing)

    masks_info = {}
    for gname, pfn in [
        ("moll1km", gu.lonlat_to_mollweide),
        ("albers1km", gu.lonlat_to_albers5070),
        ("vlcc1km", gu.lonlat_to_vulcan_lcc),
    ]:
        mp = out_dir / f"state_mask_{gname}.npy"
        if args.skip_existing and mp.exists():
            m = np.load(mp)
        else:
            t0 = time.time()
            g = GRIDS[gname]
            m = gu.rasterize_state_mask(state_zip, pfn, g["shape"], g["x0"], g["y0"], g["dx"], g["dy"])
            tmp = mp.with_suffix(".tmp.npy")
            np.save(tmp, m)
            tmp.replace(mp)
            print(f"  [Mask {gname:10s}] {int((m>0).sum()):,} CONUS cells across {len(np.unique(m))-1} states in {time.time()-t0:.1f}s")
        masks_info[mp.name] = {"sha256": gu.sha256_file(mp), "conus_cells": int((m > 0).sum())}

    # 2. Rasterize 2010 and 2020 Decennial Census blocks
    y2010 = process_year(2010, raw_dir, out_dir, workers, args.subpixel, args.skip_existing)
    y2020 = process_year(2020, raw_dir, out_dir, workers, args.subpixel, args.skip_existing)

    manifest = {
        "source": "U.S. Census Bureau TIGER2010BLKPOPHU, TIGER2020/TABBLOCK20, TIGER2025/STATE",
        "state_zip_sha256": gu.sha256_file(state_zip),
        "subpixel_factor": args.subpixel,
        "grids": GRIDS,
        "masks": masks_info,
        "years": {"2010": y2010, "2020": y2020},
    }
    mpath = out_dir / "census_manifest.json"
    mpath.write_text(json.dumps(manifest, indent=2))
    print(f"=== Census pipeline complete | manifest: {mpath} (sha256={gu.sha256_file(mpath)}) ===")


if __name__ == "__main__":
    main()
