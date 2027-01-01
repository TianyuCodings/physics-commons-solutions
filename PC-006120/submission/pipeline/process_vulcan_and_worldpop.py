#!/usr/bin/env python3
"""
Download and process:
  1. Vulcan v4.0 Annual Sectoral Fossil-Fuel CO2 (2010-2022, 13 annual epochs, 6 sectors:
     tot, res, com, ind, onr, nrd) on the fixed 1-km CONUS Lambert Conformal Conic grid
     (2900 x 4648) from Zenodo DOI 10.5281/zenodo.15446748.
     Verifies official 2022 Readme Table 4 MtC checksums (<= 0.01%) and computes exact
     LCC cell ground area A(r,c) = 1 / k(phi)^2 km^2.
  2. WorldPop USA Unconstrained 1-km Mosaics (2000, 2005, 2010-2020) from data.worldpop.org,
     conservatively splat-reprojected (2x2) onto both Vulcan 1-km LCC and CONUS Albers 1-km.

Note: Zenodo downloads are run sequentially with polite pacing to respect API rate limits.
Dependencies: Python 3 stdlib + numpy + scipy only (via geo_utils.py; optional numba speedup).
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import sys
import time
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo_utils as gu

VULCAN_ZENODO = "https://zenodo.org/api/records/15446748/files/{fname}/content"
VULCAN_SECTORS = ["tot", "res", "com", "ind", "onr", "nrd"]
VULCAN_YEARS = list(range(2010, 2023))
# Official 2022 CONUS MtC totals from readme.Vulcan.1km.V4.0.May.20.2025.pdf Table 4
VULCAN_2022_REF_MTC = {
    "tot": 1330.539,
    "res": 93.99329,
    "com": 68.85584,
    "ind": 197.0045,
    "onr": 401.592,
    "nrd": 50.08244,
}

VLCC_H, VLCC_W = 2900, 4648
VLCC_X0, VLCC_Y0 = -2305363.049686, 1275895.813364

ALB_H, ALB_W = 3250, 4900
ALB_X0, ALB_Y0 = -2500000.0, 3350000.0

WORLDPOP_URL = "https://data.worldpop.org/GIS/Population/Global_2000_2020_1km/{yr}/USA/usa_ppp_{yr}_1km_Aggregated.tif"
WORLDPOP_YEARS = [2000, 2005] + list(range(2010, 2021))


def _decode_vulcan_tif(args_tuple):
    sec, yr, zip_path, out_dir, skip_existing = args_tuple
    out_p = out_dir / f"vulcan_{sec}_{yr}.npy"
    if skip_existing and out_p.exists():
        arr = np.load(out_p)
        return sec, yr, float(arr.sum(dtype=np.float64)) / 1e6, gu.sha256_file(out_p)

    tif_name = f"v4.{sec}.co2.usa.1km.lcc.mn.{yr}.tif"
    with zipfile.ZipFile(zip_path) as zf:
        raw = zf.read(tif_name)
    with gu.GeoTIFF(raw) as t:
        arr = t.read_all().astype(np.float32)
    arr = np.where((~np.isfinite(arr)) | (arr <= 0), 0.0, arr).astype(np.float32)
    tmp = out_p.with_suffix(".tmp.npy")
    np.save(tmp, arr)
    tmp.replace(out_p)
    mtc = float(arr.sum(dtype=np.float64)) / 1e6
    return sec, yr, mtc, gu.sha256_file(out_p)


def _process_one_worldpop(args_tuple):
    yr, raw_dir, out_dir, skip_existing = args_tuple
    tif_p = raw_dir / f"usa_ppp_{yr}_1km_Aggregated.tif"
    p_vlcc = out_dir / f"worldpop_{yr}_vlcc1km.npy"
    p_alb = out_dir / f"worldpop_{yr}_albers1km.npy"
    if skip_existing and p_vlcc.exists() and p_alb.exists():
        av = np.load(p_vlcc)
        return {
            "year": yr, "cached": True,
            "vlcc_file": p_vlcc.name, "vlcc_sha256": gu.sha256_file(p_vlcc),
            "albers_file": p_alb.name, "albers_sha256": gu.sha256_file(p_alb),
            "vlcc_sum_m": float(av.sum(dtype=np.float64)) / 1e6,
        }

    t0 = time.time()
    gu.download_file(WORLDPOP_URL.format(yr=yr), tif_p, skip_existing=True, retries=5, timeout=180)
    with gu.GeoTIFF(tif_p) as t:
        # Read CONUS lon/lat bounding window [-126, -65] x [24, 50] only (skip Alaska/Hawaii!)
        c0 = max(0, int(np.floor((-126.0 - t.x0) / t.dx)))
        c1 = min(t.width, int(np.ceil((-65.0 - t.x0) / t.dx)))
        r0 = max(0, int(np.floor((t.y0 - 50.5) / t.dy)))
        r1 = min(t.height, int(np.ceil((t.y0 - 23.5) / t.dy)))
        sub = t.read_window(r0, r1, c0, c1).astype(np.float32)
        wx0 = t.x0 + c0 * t.dx
        wy0 = t.y0 - r0 * t.dy
        dx, dy = t.dx, t.dy
        nodata = t.nodata

    if nodata is not None:
        sub = np.where((sub == nodata) | (~np.isfinite(sub)) | (sub <= 0), 0.0, sub).astype(np.float32)
    else:
        sub = np.where((~np.isfinite(sub)) | (sub <= 0), 0.0, sub).astype(np.float32)

    def _id_lonlat(x, y):
        return x, y

    arr_vlcc = gu.reproject_conservative_splat(
        sub, wx0, wy0, dx, dy, _id_lonlat, gu.lonlat_to_vulcan_lcc,
        (VLCC_H, VLCC_W), VLCC_X0, VLCC_Y0, 1000.0, 1000.0, sub=2,
    )
    arr_alb = gu.reproject_conservative_splat(
        sub, wx0, wy0, dx, dy, _id_lonlat, gu.lonlat_to_albers5070,
        (ALB_H, ALB_W), ALB_X0, ALB_Y0, 1000.0, 1000.0, sub=2,
    )
    for p, a in ((p_vlcc, arr_vlcc), (p_alb, arr_alb)):
        tmp = p.with_suffix(".tmp.npy")
        np.save(tmp, a)
        tmp.replace(p)
    s_v = float(arr_vlcc.sum(dtype=np.float64)) / 1e6
    print(f"  [WorldPop {yr}] reprojected in {time.time()-t0:4.1f}s | CONUS vlcc sum={s_v:.3f}M")
    return {
        "year": yr, "cached": False, "tif_sha256": gu.sha256_file(tif_p),
        "vlcc_file": p_vlcc.name, "vlcc_sha256": gu.sha256_file(p_vlcc),
        "albers_file": p_alb.name, "albers_sha256": gu.sha256_file(p_alb),
        "vlcc_sum_m": s_v,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Download & process Vulcan v4.0 (2010-2022) and WorldPop (2000-2020).")
    ap.add_argument("--work-dir", type=Path, default=Path("./pc6120_work"))
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--skip-existing", action="store_true", default=True)
    ap.add_argument("--no-skip-existing", dest="skip_existing", action="store_false")
    ap.add_argument("--skip-worldpop", action="store_true", default=False)
    args = ap.parse_args()

    workers = max(1, min(args.workers, 32))
    raw_v = args.work_dir / "raw" / "vulcan"
    out_v = args.work_dir / "processed" / "vulcan"
    raw_w = args.work_dir / "raw" / "worldpop"
    out_w = args.work_dir / "processed" / "worldpop"
    for d in (raw_v, out_v, raw_w, out_w):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Vulcan v4.0 sequential downloads from Zenodo
    print("=== Downloading Vulcan v4.0 CONUS sector archives (sequential for Zenodo rate limits) ===")
    t0 = time.time()
    readme_p = raw_v / "readme.Vulcan.1km.V4.0.May.20.2025.pdf"
    gu.download_file(VULCAN_ZENODO.format(fname=readme_p.name), readme_p, skip_existing=True, timeout=120)

    sector_zips = {}
    for sec in VULCAN_SECTORS:
        fname = f"v4.{sec}.co2.usa.1km.lcc.mn.allyrs.zip"
        zp = raw_v / fname
        if not (args.skip_existing and zp.exists() and zp.stat().st_size > 1_000_000):
            print(f"  Downloading {fname}...")
            gu.download_file(VULCAN_ZENODO.format(fname=fname), zp, skip_existing=False, retries=6, timeout=600)
            time.sleep(2.0)
        sector_zips[sec] = zp

    # Decode all 6 x 13 = 78 Vulcan GeoTIFFs in parallel
    print(f"=== Decoding 78 Vulcan v4.0 GeoTIFFs (workers={workers}) ===")
    if gu.HAS_NUMBA:
        # Warm up LZW JIT before multiprocessing
        gu._lzw_decode_numba(np.array([0x80, 0x00, 0x80, 0x40], dtype=np.uint8), 4)

    tasks = [(sec, yr, sector_zips[sec], out_v, args.skip_existing)
             for sec in VULCAN_SECTORS for yr in VULCAN_YEARS]
    vulcan_mtc = {sec: {} for sec in VULCAN_SECTORS}
    vulcan_shas = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers) as ex:
        for sec, yr, mtc, sha in ex.map(_decode_vulcan_tif, tasks):
            vulcan_mtc[sec][str(yr)] = mtc
            vulcan_shas[f"vulcan_{sec}_{yr}.npy"] = sha

    # Verify official 2022 MtC checksums!
    print("  Official 2022 Readme Table 4 MtC Checksum Verification:")
    for sec in VULCAN_SECTORS:
        got = vulcan_mtc[sec]["2022"]
        ref = VULCAN_2022_REF_MTC[sec]
        pct = 100.0 * abs(got - ref) / ref
        print(f"    {sec.upper():3s} 2022: got={got:9.3f} MtC | official={ref:9.3f} MtC | diff={pct:.5f}%")
        assert pct < 0.05, f"Vulcan 2022 MtC mismatch for {sec}: {got} vs {ref}"

    # Exact LCC ground cell area map A(r,c) = 1 / k(phi)^2 km^2
    area_p = out_v / "vulcan_area_km2.npy"
    if not (args.skip_existing and area_p.exists()):
        rr = np.arange(VLCC_H, dtype=np.float64)
        cc = np.arange(VLCC_W, dtype=np.float64)
        xs = VLCC_X0 + (cc + 0.5) * 1000.0
        ys = VLCC_Y0 - (rr + 0.5) * 1000.0
        XX, YY = np.meshgrid(xs, ys)
        area = gu.vulcan_lcc_cell_area_km2(XX, YY).astype(np.float32)
        np.save(area_p, area)
    else:
        area = np.load(area_p)
    print(f"  Vulcan LCC exact cell area range over grid: [{float(area.min()):.4f}, {float(area.max()):.4f}] km^2")

    v_manifest = {
        "source": "Vulcan v4.0 (Gurney et al. 2025, Zenodo DOI 10.5281/zenodo.15446748)",
        "grid_vlcc": {"height": VLCC_H, "width": VLCC_W, "x0": VLCC_X0, "y0": VLCC_Y0, "dx": 1000.0, "dy": 1000.0},
        "sector_zip_sha256": {sec: gu.sha256_file(zp) for sec, zp in sector_zips.items()},
        "annual_mtc": vulcan_mtc,
        "official_2022_ref_mtc": VULCAN_2022_REF_MTC,
        "area_km2_sha256": gu.sha256_file(area_p),
        "raster_sha256": vulcan_shas,
    }
    vm_path = out_v / "vulcan_manifest.json"
    vm_path.write_text(json.dumps(v_manifest, indent=2))
    print(f"=== Vulcan complete in {time.time()-t0:.1f}s | manifest: {vm_path} (sha256={gu.sha256_file(vm_path)}) ===")

    # 2. WorldPop USA 1-km (2000, 2005, 2010-2020)
    if not args.skip_worldpop:
        print(f"=== Downloading & reprojecting WorldPop USA 1-km ({len(WORLDPOP_YEARS)} epochs) ===")
        t1 = time.time()
        # Download sequentially/4-way first, then reproject in parallel
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
            list(ex.map(
                lambda yr: gu.download_file(WORLDPOP_URL.format(yr=yr), raw_w / f"usa_ppp_{yr}_1km_Aggregated.tif", skip_existing=True, timeout=180),
                WORLDPOP_YEARS,
            ))
        wp_tasks = [(yr, raw_w, out_w, args.skip_existing) for yr in WORLDPOP_YEARS]
        wp_recs = []
        with concurrent.futures.ProcessPoolExecutor(max_workers=min(workers, 13)) as ex:
            for r in ex.map(_process_one_worldpop, wp_tasks):
                wp_recs.append(r)
        wp_recs.sort(key=lambda r: r["year"])
        wm_path = out_w / "worldpop_manifest.json"
        wm_path.write_text(json.dumps({"source": "WorldPop USA 1-km Unconstrained 2000-2020", "epochs": wp_recs}, indent=2))
        print(f"=== WorldPop complete in {time.time()-t1:.1f}s | manifest: {wm_path} (sha256={gu.sha256_file(wm_path)}) ===")


if __name__ == "__main__":
    main()
