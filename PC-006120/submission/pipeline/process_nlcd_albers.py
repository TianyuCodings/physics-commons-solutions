#!/usr/bin/env python3
"""
Download and conservatively aggregate USGS Annual NLCD Collection 1 Version 1
Fractional Impervious Surface (30-m CONUS Albers EPSG:5070, 1985-2024) onto:
  - Fixed 1-km CONUS Albers grid (3250 x 4900, origin x0=-2500000, y0=3350000)
    for 9 epochs: 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024
  - Fixed 250-m CONUS Albers sub-grid (13000 x 19600) for 2010 and 2020
    (used for the 4x4 = 16 sub-km grid-placement shift audit with Pure Census blocks)
  - Also conservatively splat-reprojects GHSL GHS-POP (1985..2025, linearly
    interpolating 2024 as 0.2*2020 + 0.8*2025) from 1-km Mollweide onto the
    identical 1-km CONUS Albers grid for the 39-year 1985-2024 longitudinal series.

Dependencies: Python 3 stdlib + numpy + scipy only (via geo_utils.py; optional numba speedup).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import multiprocessing
import sys
import time
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo_utils as gu

NLCD_URL = "https://www.mrlc.gov/downloads/sciweb1/shared/mrlc/data-bundles/Annual_NLCD_FctImp_{yr}_CU_C1V1.zip"
NLCD_YEARS = [1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024]

ALB_H1, ALB_W1 = 3250, 4900
ALB_H250, ALB_W250 = 13000, 19600
ALB_X0, ALB_Y0 = -2500000.0, 3350000.0


@gu.njit(cache=True)
def _accum_tile_band_to_grid(
    tile_band: np.ndarray,
    r_start: int,
    c_start: int,
    src_x0: float,
    src_y0: float,
    src_dx: float,
    src_dy: float,
    dst_x0: float,
    dst_y0: float,
    dst_dx: float,
    dst_dy: float,
    dst_h: int,
    dst_w: int,
    out_area_m2: np.ndarray,
) -> None:
    """Conservatively accumulate valid 30-m NLCD FctImp (0..100%) -> 9.0*v m^2 into target Albers grid."""
    bh, bw = tile_band.shape
    pix_factor = (src_dx * src_dy) / 100.0  # 30*30/100 = 9.0 m^2 per 1%
    # Precompute destination row & col index arrays for this band
    dr_arr = np.empty(bh, dtype=np.int32)
    for r in range(bh):
        yc = src_y0 - (r_start + r + 0.5) * src_dy
        dr_arr[r] = int(np.floor((dst_y0 - yc) / dst_dy))
    dc_arr = np.empty(bw, dtype=np.int32)
    for c in range(bw):
        xc = src_x0 + (c_start + c + 0.5) * src_dx
        dc_arr[c] = int(np.floor((xc - dst_x0) / dst_dx))

    for r in range(bh):
        dr = dr_arr[r]
        if dr < 0 or dr >= dst_h:
            continue
        for c in range(bw):
            v = tile_band[r, c]
            if v == 0 or v > 100:
                continue
            dc = dc_arr[c]
            if 0 <= dc < dst_w:
                out_area_m2[dr, dc] += v * pix_factor


def _process_tile_row_group(args_tuple):
    """Worker: decode a group of BigTIFF tile rows and accumulate into target grid."""
    tif_path, tr_start, tr_end, dst_dx, dst_h, dst_w = args_tuple
    with gu.GeoTIFF(tif_path) as t:
        r0 = tr_start * t.tile_h
        r1 = min(t.height, tr_end * t.tile_h)
        # Compute destination row bounds for this strip so worker allocates tiny local buffer!
        y_top = t.y0 - r0 * t.dy
        y_bot = t.y0 - r1 * t.dy
        dr0 = max(0, int(np.floor((ALB_Y0 - y_top) / dst_dx)) - 1)
        dr1 = min(dst_h, int(np.ceil((ALB_Y0 - y_bot) / dst_dx)) + 1)
        if dr0 >= dr1:
            return dr0, dr1, np.zeros((0, dst_w), dtype=np.float64)
        local_out = np.zeros((dr1 - dr0, dst_w), dtype=np.float64)
        loc_y0 = ALB_Y0 - dr0 * dst_dx
        for tr in range(tr_start, tr_end):
            tr_r0 = tr * t.tile_h
            tr_r1 = min(t.height, (tr + 1) * t.tile_h)
            if tr_r0 >= tr_r1:
                continue
            for tc in range(t.tiles_across):
                idx = tr * t.tiles_across + tc
                bc = int(t.byte_counts[idx])
                if bc == 0:
                    continue
                raw = t._src.read_range(int(t.offsets[idx]), bc)
                tile = t._decompress_chunk(raw, t.tile_h, t.tile_w)
                th = tr_r1 - tr_r0
                tw = min(t.tile_w, t.width - tc * t.tile_w)
                sub = tile[:th, :tw]
                # Fast skip if tile has zero positive valid impervious pixels (common over ocean/rural!)
                if not np.any((sub > 0) & (sub <= 100)):
                    continue
                _accum_tile_band_to_grid(
                    sub, tr_r0, tc * t.tile_w,
                    t.x0, t.y0, t.dx, t.dy,
                    ALB_X0, loc_y0, dst_dx, dst_dx,
                    dr1 - dr0, dst_w, local_out,
                )
        return dr0, dr1, local_out


def process_nlcd_year(yr: int, raw_dir: Path, out_dir: Path, workers: int, skip_existing: bool, keep_tif: bool) -> dict:
    need_250m = yr in (2010, 2020)
    p1km = out_dir / f"nlcd_imp_{yr}_albers1km.npy"
    p250 = out_dir / f"nlcd_imp_{yr}_albers250m.npy"
    zip_path = raw_dir / f"Annual_NLCD_FctImp_{yr}_CU_C1V1.zip"

    if skip_existing and p1km.exists() and (not need_250m or p250.exists()):
        a1 = np.load(p1km)
        rec = {
            "year": yr, "url": NLCD_URL.format(yr=yr), "cached": True,
            "file_1km": p1km.name, "sha256_1km": gu.sha256_file(p1km),
            "total_imp_km2": float(a1.sum(dtype=np.float64)) / 1e6,
        }
        if need_250m:
            rec["file_250m"] = p250.name
            rec["sha256_250m"] = gu.sha256_file(p250)
        print(f"  [NLCD {yr}] cached | total_imp = {rec['total_imp_km2']:,.2f} km^2")
        return rec

    t0 = time.time()
    gu.download_file(NLCD_URL.format(yr=yr), zip_path, skip_existing=True, retries=5, timeout=300)
    zip_sha = gu.sha256_file(zip_path)

    tif_name = f"Annual_NLCD_FctImp_{yr}_CU_C1V1.tif"
    tif_path = raw_dir / tif_name
    if not tif_path.exists():
        with zipfile.ZipFile(zip_path) as zf:
            zf.extract(tif_name, raw_dir)

    with gu.GeoTIFF(tif_path) as t:
        tiles_down = t.tiles_down

    # Warm up Numba JIT before spawning workers
    if gu.HAS_NUMBA:
        _accum_tile_band_to_grid(
            np.ones((2, 2), dtype=np.uint8), 0, 0,
            -2415585.0, 3314805.0, 30.0, 30.0,
            ALB_X0, ALB_Y0, 1000.0, 1000.0, 10, 10,
            np.zeros((10, 10), dtype=np.float64),
        )

    dst_dx = 250.0 if need_250m else 1000.0
    dst_h, dst_w = (ALB_H250, ALB_W250) if need_250m else (ALB_H1, ALB_W1)
    out_acc = np.zeros((dst_h, dst_w), dtype=np.float64)

    step = max(1, (tiles_down + workers * 2 - 1) // (workers * 2))
    tasks = [(str(tif_path), tr, min(tiles_down, tr + step), dst_dx, dst_h, dst_w)
             for tr in range(0, tiles_down, step)]

    ctx = multiprocessing.get_context("spawn")
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as ex:
        for dr0, dr1, loc in ex.map(_process_tile_row_group, tasks):
            if loc.size > 0:
                out_acc[dr0:dr1, :] += loc

    if need_250m:
        tmp250 = p250.with_suffix(".tmp.npy")
        np.save(tmp250, out_acc.astype(np.float32))
        tmp250.replace(p250)
        out_1km = out_acc.reshape(ALB_H1, 4, ALB_W1, 4).sum(axis=(1, 3))
    else:
        out_1km = out_acc

    tmp1 = p1km.with_suffix(".tmp.npy")
    np.save(tmp1, out_1km.astype(np.float32))
    tmp1.replace(p1km)

    if not keep_tif and tif_path.exists():
        tif_path.unlink()

    tot_km2 = float(out_1km.sum()) / 1e6
    print(f"  [NLCD {yr}] aggregated in {time.time()-t0:5.1f}s | total_imp = {tot_km2:,.2f} km^2")
    rec = {
        "year": yr, "url": NLCD_URL.format(yr=yr), "cached": False,
        "zip_sha256": zip_sha,
        "file_1km": p1km.name, "sha256_1km": gu.sha256_file(p1km),
        "total_imp_km2": tot_km2,
    }
    if need_250m:
        rec["file_250m"] = p250.name
        rec["sha256_250m"] = gu.sha256_file(p250)
    return rec


def reproject_ghspop_to_albers(work_dir: Path, out_dir: Path, skip_existing: bool) -> dict:
    """Conservatively splat-reproject GHSL GHS-POP (1985..2025) from 1-km Mollweide to 1-km Albers."""
    ghsl_dir = work_dir / "processed" / "ghsl"
    ghsl_manifest = json.loads((ghsl_dir / "ghsl_manifest.json").read_text())
    g1 = ghsl_manifest["grid_1km"]

    def _moll_to_ll(x, y):
        return gu.mollweide_to_lonlat(x, y)

    out_info = {}
    ghsl_epochs = [1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025]
    reproj_cache = {}
    for ep in ghsl_epochs:
        p = out_dir / f"ghspop_{ep}_albers1km.npy"
        if skip_existing and p.exists():
            arr = np.load(p)
        else:
            t0 = time.time()
            src = np.load(ghsl_dir / f"ghsl_1km_pop_{ep}.npy")
            arr = gu.reproject_conservative_splat(
                src, g1["x0"], g1["y0"], g1["dx"], g1["dy"],
                _moll_to_ll, gu.lonlat_to_albers5070,
                (ALB_H1, ALB_W1), ALB_X0, ALB_Y0, 1000.0, 1000.0, sub=2,
            )
            tmp = p.with_suffix(".tmp.npy")
            np.save(tmp, arr)
            tmp.replace(p)
            print(f"  [GHSL->Albers] pop {ep} in {time.time()-t0:.1f}s | sum={float(arr.sum(dtype=np.float64))/1e6:.3f}M")
        reproj_cache[ep] = arr
        out_info[str(ep)] = {"file": p.name, "sha256": gu.sha256_file(p)}

    # Construct 2024 population via linear interpolation 0.2*2020 + 0.8*2025
    p24 = out_dir / "ghspop_2024_albers1km.npy"
    if not (skip_existing and p24.exists()):
        arr24 = (0.2 * reproj_cache[2020].astype(np.float64) + 0.8 * reproj_cache[2025].astype(np.float64)).astype(np.float32)
        tmp = p24.with_suffix(".tmp.npy")
        np.save(tmp, arr24)
        tmp.replace(p24)
    out_info["2024"] = {"file": p24.name, "sha256": gu.sha256_file(p24), "note": "0.2*E2020 + 0.8*E2025"}
    return out_info


def main() -> None:
    ap = argparse.ArgumentParser(description="Download & aggregate USGS Annual NLCD C1V1 FctImp onto CONUS Albers.")
    ap.add_argument("--work-dir", type=Path, default=Path("./pc6120_work"))
    ap.add_argument("--workers", type=int, default=24)
    ap.add_argument("--skip-existing", action="store_true", default=True)
    ap.add_argument("--no-skip-existing", dest="skip_existing", action="store_false")
    ap.add_argument("--keep-tif", action="store_true", default=False)
    ap.add_argument("--skip-ghspop", action="store_true", default=False)
    args = ap.parse_args()

    workers = max(1, min(args.workers, 32))
    raw_dir = args.work_dir / "raw" / "nlcd"
    out_dir = args.work_dir / "processed" / "nlcd"
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"=== Processing USGS Annual NLCD C1V1 FctImp (9 epochs: {NLCD_YEARS}) ===")
    t0 = time.time()
    # Download remaining zips (2-way polite concurrency) and verify zip integrity
    def _dl(yr):
        zp = raw_dir / f"Annual_NLCD_FctImp_{yr}_CU_C1V1.zip"
        for attempt in range(4):
            if zp.exists() and zipfile.is_zipfile(zp):
                return yr
            if zp.exists():
                zp.unlink()
            gu.download_file(NLCD_URL.format(yr=yr), zp, skip_existing=False, retries=5, timeout=300, min_bytes=10_000_000)
            if zipfile.is_zipfile(zp):
                return yr
            time.sleep(3 * (attempt + 1))
        raise zipfile.BadZipFile(f"Failed to download valid NLCD zip for {yr}: {zp}")

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        list(ex.map(_dl, NLCD_YEARS))
    print(f"  All 9 NLCD zips ready in {time.time()-t0:.1f}s")

    nlcd_records = []
    for yr in NLCD_YEARS:
        nlcd_records.append(process_nlcd_year(yr, raw_dir, out_dir, workers, args.skip_existing, args.keep_tif))

    ghspop_info = {}
    if not args.skip_ghspop and (args.work_dir / "processed" / "ghsl" / "ghsl_manifest.json").exists():
        print("=== Conservatively reprojecting GHSL GHS-POP (1985-2025) onto 1-km CONUS Albers ===")
        ghspop_info = reproject_ghspop_to_albers(args.work_dir, out_dir, args.skip_existing)

    manifest = {
        "source": "USGS / MRLC Annual NLCD Collection 1 Version 1 Fractional Impervious Surface (EPSG:5070)",
        "grid_1km": {"height": ALB_H1, "width": ALB_W1, "x0": ALB_X0, "y0": ALB_Y0, "dx": 1000.0, "dy": 1000.0},
        "grid_250m": {"height": ALB_H250, "width": ALB_W250, "x0": ALB_X0, "y0": ALB_Y0, "dx": 250.0, "dy": 250.0},
        "nlcd_epochs": nlcd_records,
        "ghspop_albers": ghspop_info,
    }
    mpath = out_dir / "nlcd_manifest.json"
    mpath.write_text(json.dumps(manifest, indent=2))
    print(f"=== NLCD pipeline complete in {time.time()-t0:.1f}s | manifest: {mpath} (sha256={gu.sha256_file(mpath)}) ===")


if __name__ == "__main__":
    main()
