#!/usr/bin/env python3
"""
Download and process Yang et al. (2026) 2020 CONUS 1-km reference rasters
(Zenodo DOI 10.5281/zenodo.20594106, Equi7 North America Azimuthal Equidistant,
3000 x 4700, origin x0=6000000, y0=4900000) and conservatively reproject 2020 GHSL
(GHS-POP, GHS-BUILT-S, GHS-BUILT-S-NRES, GHS-BUILT-V, GHS-BUILT-V-NRES) onto Yang's
exact Equi7 grid for cell-by-cell material-stock cross-calibration.

Dependencies: Python 3 stdlib + numpy + scipy only (via geo_utils.py; optional numba speedup).
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo_utils as gu

YANG_URL = "https://zenodo.org/api/records/20594106/files/input.zip/content"
EQ7_H, EQ7_W = 3000, 4700
EQ7_X0, EQ7_Y0 = 6000000.0, 4900000.0

YANG_RASTERS = {
    "pop":                    "input/1000m/1000m_census_block_population.tif",
    "total_mass":             "input/1000m/1000m_US_mass_total.tif",
    "building_mass_tot":      "input/1000m/1000m_US_mass_building_total.tif",
    "building_mass_res":      "input/1000m/1000m_US_mass_residential_building.tif",
    "building_mass_nres":     "input/1000m/1000m_US_mass_non_residential_building.tif",
    "building_footprint_tot": "input/1000m/1000m_US_footprint_total_building_float.tif",
    "vulcan2015_res_co2":     "input/1000m/1000m_residential_carbon_emission_Vulcan_2015.tif",
    "infra_area_tot":         "input/1000m/1000m_US_area_infrastructure_total_float.tif",
    "street_area_tot":        "input/1000m/1000m_US_area_street_total_float.tif",
    "darte2017_onroad_co2":   "input/1000m/1000m_carbon_emission_onroad_DARTE_2017.tif",
}


def main() -> None:
    ap = argparse.ArgumentParser(description="Process Yang et al. (2026) 2020 reference rasters & GHSL Equi7 calibration.")
    ap.add_argument("--work-dir", type=Path, default=Path("./pc6120_work"))
    ap.add_argument("--skip-existing", action="store_true", default=True)
    ap.add_argument("--no-skip-existing", dest="skip_existing", action="store_false")
    args = ap.parse_args()

    raw_dir = args.work_dir / "raw" / "yang2026"
    out_dir = args.work_dir / "processed" / "yang2026"
    raw_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    zip_p = raw_dir / "input.zip"
    gu.download_file(YANG_URL, zip_p, skip_existing=True, retries=6, timeout=600)

    t0 = time.time()
    print("=== Decoding Yang et al. (2026) 1-km Equi7 CONUS rasters ===")
    raster_info = {}
    with zipfile.ZipFile(zip_p) as zf:
        for key, member in YANG_RASTERS.items():
            out_p = out_dir / f"yang_{key}.npy"
            raw = zf.read(member)
            tif_sha = gu.sha256_bytes(raw)
            if args.skip_existing and out_p.exists():
                arr = np.load(out_p)
            else:
                with gu.GeoTIFF(raw) as t:
                    arr = t.read_all().astype(np.float64)
                    nd = t.nodata
                if nd is not None:
                    arr = np.where((arr == nd) | (~np.isfinite(arr)) | (arr < 0), 0.0, arr)
                else:
                    arr = np.where((~np.isfinite(arr)) | (arr < 0), 0.0, arr)
                arr = arr.astype(np.float32)
                tmp = out_p.with_suffix(".tmp.npy")
                np.save(tmp, arr)
                tmp.replace(out_p)
            raster_info[key] = {
                "member": member,
                "tif_sha256": tif_sha,
                "npy_file": out_p.name,
                "npy_sha256": gu.sha256_file(out_p),
                "positive_sum": float(arr[arr > 0].sum(dtype=np.float64)),
            }
            print(f"  [Yang] {key:24s}: tif_sha256={tif_sha[:16]}... sum={raster_info[key]['positive_sum']:.3e}")

    # Conservatively splat-reproject 2020 GHSL onto Yang's Equi7 grid for cross-calibration
    ghsl_dir = args.work_dir / "processed" / "ghsl"
    ghsl_calib_info = {}
    if (ghsl_dir / "ghsl_manifest.json").exists():
        print("=== Conservatively reprojecting 2020 GHSL onto Yang Equi7 1-km grid ===")
        g1 = json.loads((ghsl_dir / "ghsl_manifest.json").read_text())["grid_1km"]
        for layer in ["pop", "built_s", "built_s_nres", "built_v", "built_v_nres"]:
            out_p = out_dir / f"ghsl2020_{layer}_equi7.npy"
            if args.skip_existing and out_p.exists():
                arr = np.load(out_p)
            else:
                t1 = time.time()
                src = np.load(ghsl_dir / f"ghsl_1km_{layer}_2020.npy")
                arr = gu.reproject_conservative_splat(
                    src, g1["x0"], g1["y0"], g1["dx"], g1["dy"],
                    gu.mollweide_to_lonlat, gu.lonlat_to_equi7_na,
                    (EQ7_H, EQ7_W), EQ7_X0, EQ7_Y0, 1000.0, 1000.0, sub=2,
                )
                tmp = out_p.with_suffix(".tmp.npy")
                np.save(tmp, arr)
                tmp.replace(out_p)
                print(f"  [GHSL->Equi7] {layer:14s} in {time.time()-t1:.1f}s | sum={float(arr.sum(dtype=np.float64)):.3e}")
            ghsl_calib_info[layer] = {"file": out_p.name, "sha256": gu.sha256_file(out_p)}

    manifest = {
        "source": "Yang et al. (2026) / Frantz et al. (2023) 2020 CONUS 1-km Equi7 rasters (Zenodo 10.5281/zenodo.20594106)",
        "zip_sha256": gu.sha256_file(zip_p),
        "grid_equi7": {"height": EQ7_H, "width": EQ7_W, "x0": EQ7_X0, "y0": EQ7_Y0, "dx": 1000.0, "dy": 1000.0},
        "yang_rasters": raster_info,
        "ghsl2020_equi7": ghsl_calib_info,
    }
    mpath = out_dir / "yang_manifest.json"
    mpath.write_text(json.dumps(manifest, indent=2))
    print(f"=== Yang 2026 calibration data complete in {time.time()-t0:.1f}s | manifest: {mpath} ===")


if __name__ == "__main__":
    main()
