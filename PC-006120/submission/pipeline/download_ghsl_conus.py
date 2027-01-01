#!/usr/bin/env python3
"""
Download and extract CONUS windows from JRC GHSL R2023A Cloud-Optimized GeoTIFFs (EPSG:54009)
directly via HTTP Range requests from the public AWS Open Data bucket (https://jrc-ghsl.s3.amazonaws.com/).

Outputs (under <work_dir>/processed/ghsl/):
  - 1-km CONUS window (3040 x 5600, origin x0=-10841000.0, y0=5900000.0, dx=dy=1000 m)
    for 11 epochs (1975..2025, 5-yr intervals) and 6 layers:
      pop, built_s, built_s_nres, built_v, built_v_nres, smod
  - 100-m CONUS 2020 window (30400 x 56000) for pop, built_s, built_v (used for the
    exhaustive 10x10 = 100 sub-km grid-placement shift analysis)
  - ghsl_manifest.json with exact S3 URLs, grid metadata, and SHA-256 digests.

Dependencies: Python 3 stdlib + numpy + scipy only (via geo_utils.py).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo_utils as gu

S3_BASE = "https://jrc-ghsl.s3.amazonaws.com"
EPOCHS = [1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025]

# Fixed CONUS Mollweide window aligned to GHSL 1000-m global grid (x0=-18041000, y0=9000000):
# Covers all 49 CONUS states with >40 km buffer on all sides, cleanly divisible by 100.
R0_1KM, R1_1KM = 3100, 6140   # H = 3040
C0_1KM, C1_1KM = 7200, 12800  # W = 5600
X0_1KM = -18041000.0 + C0_1KM * 1000.0  # -10841000.0
Y0_1KM = 9000000.0 - R0_1KM * 1000.0    # +5900000.0

LAYERS_1KM = {
    "pop":          ("ghs-pop",          "GHS_POP",          "V1_0", np.float32),
    "built_s":      ("ghs-built-s",      "GHS_BUILT_S",      "V1_0", np.float32),
    "built_s_nres": ("ghs-built-s-nres", "GHS_BUILT_S_NRES", "V1_0", np.float32),
    "built_v":      ("ghs-built-v",      "GHS_BUILT_V",      "V1_0", np.float32),
    "built_v_nres": ("ghs-built-v-nres", "GHS_BUILT_V_NRES", "V1_0", np.float32),
    "smod":         ("ghs-smod",         "GHS_SMOD",         "V2_0", np.uint8),
}

LAYERS_100M_2020 = {
    "pop":     ("ghs-pop",     "GHS_POP",     "V1_0", np.float32),
    "built_s": ("ghs-built-s", "GHS_BUILT_S", "V1_0", np.uint16),
    "built_v": ("ghs-built-v", "GHS_BUILT_V", "V1_0", np.uint32),
}


def fetch_1km_layer(layer: str, ep: int, out_dir: Path, skip_existing: bool) -> dict:
    prefix, fname, ver, out_dt = LAYERS_1KM[layer]
    url = f"{S3_BASE}/{prefix}/r2023a/54009/1000m/{ep}/{fname}_E{ep}_GLOBE_R2023A_54009_1000_{ver}.tif"
    out_path = out_dir / f"ghsl_1km_{layer}_{ep}.npy"
    if skip_existing and out_path.exists():
        return {"layer": layer, "epoch": ep, "url": url, "file": out_path.name,
                "sha256": gu.sha256_file(out_path), "cached": True}

    t0 = time.time()
    with gu.GeoTIFF(url) as tif:
        arr = tif.read_window(R0_1KM, R1_1KM, C0_1KM, C1_1KM)
        nodata = tif.nodata
        fetched = tif._src.bytes_fetched

    if out_dt == np.float32:
        a = arr.astype(np.float32)
        if nodata is not None:
            a = np.where((a == nodata) | (~np.isfinite(a)) | (a < 0), 0.0, a).astype(np.float32)
        else:
            a = np.where((~np.isfinite(a)) | (a < 0), 0.0, a).astype(np.float32)
    else:
        a = arr.astype(out_dt)
        if nodata is not None:
            a = np.where(arr == nodata, 0, a).astype(out_dt)

    tmp = out_path.with_suffix(".tmp.npy")
    np.save(tmp, a)
    tmp.replace(out_path)
    sha = gu.sha256_file(out_path)
    print(f"  [GHSL 1km] {layer:12s} {ep}: fetched {fetched/1e6:5.2f} MB in {time.time()-t0:4.1f}s | sum={float(a.sum(dtype=np.float64)):.3e}")
    return {"layer": layer, "epoch": ep, "url": url, "file": out_path.name,
            "sha256": sha, "bytes_fetched": fetched, "cached": False}


def fetch_100m_2020_layer(layer: str, out_dir: Path, skip_existing: bool, workers: int) -> dict:
    """Fetch 2020 100-m CONUS window (30400 x 56000) streaming directly to a disk-backed memmap (<1 GB RAM)."""
    prefix, fname, ver, out_dt = LAYERS_100M_2020[layer]
    url = f"{S3_BASE}/{prefix}/r2023a/54009/100m/2020/{fname}_E2020_GLOBE_R2023A_54009_100_{ver}.tif"
    out_path = out_dir / f"ghsl_100m_{layer}_2020.npy"
    if skip_existing and out_path.exists():
        return {"layer": layer, "epoch": 2020, "url": url, "file": out_path.name,
                "sha256": gu.sha256_file(out_path), "cached": True}

    t0 = time.time()
    r0_100, r1_100 = R0_1KM * 10, R1_1KM * 10
    c0_100, c1_100 = C0_1KM * 10, C1_1KM * 10
    H, W = r1_100 - r0_100, c1_100 - c0_100

    with gu.GeoTIFF(url) as tif_hdr:
        nodata = tif_hdr.nodata
        tile_h = tif_hdr.tile_h

    band_rows = []
    first_tr = r0_100 // tile_h
    last_tr = (r1_100 - 1) // tile_h
    for tr in range(first_tr, last_tr + 1):
        br0 = max(r0_100, tr * tile_h)
        br1 = min(r1_100, (tr + 1) * tile_h)
        band_rows.append((br0, br1))

    tmp = out_path.with_suffix(".tmp.npy")
    out_mm = np.lib.format.open_memmap(tmp, mode="w+", dtype=out_dt, shape=(H, W))

    def _fetch_band(br0_br1):
        br0, br1 = br0_br1
        with gu.GeoTIFF(url) as tif:
            sub = tif.read_window(br0, br1, c0_100, c1_100)
            fetched = tif._src.bytes_fetched
        if out_dt == np.float32:
            s = sub.astype(np.float32)
            if nodata is not None:
                s = np.where((s == nodata) | (~np.isfinite(s)) | (s < 0), 0.0, s).astype(np.float32)
            else:
                s = np.where((~np.isfinite(s)) | (s < 0), 0.0, s).astype(np.float32)
        else:
            s = sub.astype(out_dt)
            if nodata is not None:
                s = np.where(sub == nodata, 0, s).astype(out_dt)
        return br0, br1, s, fetched

    total_fetched = 0
    total_sum = 0.0
    # Bounded concurrency (<=4 threads) keeps peak RAM < 1 GB while streaming to disk
    n_thr = min(max(1, workers), 4)
    with concurrent.futures.ThreadPoolExecutor(max_workers=n_thr) as ex:
        pending = set()
        it = iter(band_rows)
        for _ in range(n_thr * 2):
            try:
                pending.add(ex.submit(_fetch_band, next(it)))
            except StopIteration:
                break
        while pending:
            done, pending = concurrent.futures.wait(pending, return_when=concurrent.futures.FIRST_COMPLETED)
            for fut in done:
                br0, br1, s, fbytes = fut.result()
                out_mm[br0 - r0_100:br1 - r0_100, :] = s
                total_sum += float(s.sum(dtype=np.float64))
                total_fetched += fbytes
                del s
                try:
                    pending.add(ex.submit(_fetch_band, next(it)))
                except StopIteration:
                    break

    out_mm.flush()
    del out_mm
    tmp.replace(out_path)
    sha = gu.sha256_file(out_path)
    print(f"  [GHSL 100m] {layer:12s} 2020: fetched {total_fetched/1e6:6.2f} MB in {time.time()-t0:5.1f}s | sum={total_sum:.3e}")
    return {"layer": layer, "epoch": 2020, "url": url, "file": out_path.name,
            "sha256": sha, "bytes_fetched": total_fetched, "cached": False}


def main() -> None:
    ap = argparse.ArgumentParser(description="Download JRC GHSL R2023A CONUS windows via HTTP Range reads.")
    ap.add_argument("--work-dir", type=Path, default=Path("./pc6120_work"))
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--skip-existing", action="store_true", default=True)
    ap.add_argument("--no-skip-existing", dest="skip_existing", action="store_false")
    ap.add_argument("--skip-100m", action="store_true", default=False)
    args = ap.parse_args()

    out_dir = args.work_dir / "processed" / "ghsl"
    out_dir.mkdir(parents=True, exist_ok=True)
    workers = max(1, min(args.workers, 32))

    print(f"=== Downloading GHSL R2023A CONUS 1-km (11 epochs x 6 layers = 66 COGs) ===")
    t0 = time.time()
    tasks = [(layer, ep) for ep in EPOCHS for layer in LAYERS_1KM]
    records_1km = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(workers, 16)) as ex:
        futs = [ex.submit(fetch_1km_layer, layer, ep, out_dir, args.skip_existing) for layer, ep in tasks]
        for fut in concurrent.futures.as_completed(futs):
            records_1km.append(fut.result())
    records_1km.sort(key=lambda r: (r["epoch"], r["layer"]))

    records_100m = []
    if not args.skip_100m:
        print(f"=== Downloading GHSL R2023A CONUS 100-m 2020 (pop, built_s, built_v) ===")
        for layer in LAYERS_100M_2020:
            records_100m.append(fetch_100m_2020_layer(layer, out_dir, args.skip_existing, workers))

    manifest = {
        "source": "JRC GHSL R2023A (EPSG:54009 World Mollweide)",
        "s3_base": S3_BASE,
        "grid_1km": {
            "r0": R0_1KM, "r1": R1_1KM, "c0": C0_1KM, "c1": C1_1KM,
            "height": R1_1KM - R0_1KM, "width": C1_1KM - C0_1KM,
            "x0": X0_1KM, "y0": Y0_1KM, "dx": 1000.0, "dy": 1000.0,
        },
        "grid_100m": {
            "r0": R0_1KM * 10, "r1": R1_1KM * 10, "c0": C0_1KM * 10, "c1": C1_1KM * 10,
            "height": (R1_1KM - R0_1KM) * 10, "width": (C1_1KM - C0_1KM) * 10,
            "x0": X0_1KM, "y0": Y0_1KM, "dx": 100.0, "dy": 100.0,
        },
        "layers_1km": records_1km,
        "layers_100m_2020": records_100m,
    }
    manifest_path = out_dir / "ghsl_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2))
    print(f"=== GHSL complete in {time.time()-t0:.1f}s | manifest: {manifest_path} (sha256={gu.sha256_file(manifest_path)}) ===")


if __name__ == "__main__":
    main()
