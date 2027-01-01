# PC-6120 Reproducible Data-Processing Pipeline

This directory contains the complete, self-contained scripts that download, rasterize,
and aggregate all six public CONUS geospatial datasets directly into the compact
sufficient-statistics files loaded by `../verify.py`:

- `../data/pc6120_sufficient_stats.json`
- `../data/pc6120_sufficient_stats.npz`

## Dependencies

**Python 3.10+ standard library + `numpy` + `scipy` ONLY** (zero `gdal`, `rasterio`,
`pyproj`, `geopandas`, `shapely`, `fiona`, or `netCDF4` required).
If `numba` is installed, JIT acceleration is enabled automatically for LZW decompression
and sub-pixel polygon scanline rasterization; otherwise an identical pure-NumPy/Python
fallback executes automatically.

## Pipeline Scripts

| Step | Script | Public Source(s) | Output |
|---|---|---|---|
| Shared lib | `geo_utils.py` | — | Pure-Python Classic/BigTIFF & HTTP-COG reader (DEFLATE, LZW, PackBits, predictors 1–3), ESRI Shapefile+DBF reader, exact analytical projections (Mollweide `EPSG:54009`, CONUS Albers `EPSG:5070`, Vulcan LCC + exact areal scale $1/k^2(\phi)$, Equi7 NA geodesic), scanline rasterizer, conservative splat reprojector |
| 1 | `download_ghsl_conus.py` | JRC GHSL R2023A COGs (`https://jrc-ghsl.s3.amazonaws.com/`) | 66 CONUS 1-km rasters (1975–2025 × 6 layers) + 3 CONUS 100-m 2020 rasters (`pop`, `built_s`, `built_v`) + `ghsl_manifest.json` |
| 2 | `rasterize_census_blocks.py` | U.S. Census TIGER2010BLKPOPHU, TIGER2020/TABBLOCK20 (49 CONUS states), TIGER2025/STATE | 49-state CONUS masks + conservatively apportioned 2010 & 2020 `POP` and `HOUSING` grids on 1-km Mollweide, 1-km Vulcan LCC, and 250-m/1-km Albers + `census_manifest.json` |
| 3 | `process_nlcd_albers.py` | USGS/MRLC Annual NLCD C1V1 Fractional Impervious (`1985..2024`, 30-m Albers) | 9 CONUS 1-km Albers impervious rasters + 250-m sub-grids (2010, 2020) + conservatively reprojected GHSL `GHS-POP` (1985–2024) + `nlcd_manifest.json` |
| 4 | `process_vulcan_and_worldpop.py` | Vulcan v4.0 (`10.5281/zenodo.15446748`, 6 sectors × 13 yrs) & WorldPop USA 1-km (`2000, 2005, 2010..2020`) | 78 CONUS 1-km LCC CO₂ rasters (checked against official 2022 MtC totals) + exact LCC area map + 13 reprojected WorldPop rasters + manifests |
| 5 | `process_yang2026_calibration.py` | Yang et al. (2026) / Frantz et al. (2023) 2020 CONUS Equi7 rasters (`10.5281/zenodo.20594106`) | Decoded 1-km Equi7 baseline rasters + 2020 GHSL reprojected onto Equi7 for cell-level material-stock cross-calibration + `yang_manifest.json` |
| 6 | `aggregate_statistics.py` | Processed rasters from Steps 1–5 | `../data/pc6120_sufficient_stats.json` & `.npz` (all 9-filter trajectories, 8 estimators + 32×32 zero-inclusive histograms, 100+16 sub-km shifts, 3 projections, 100-km block matrices, exact 5-term drift decompositions, physical strata, 48-state matrices, SHA-256 provenance) |
| Driver | `run_all.py` | Steps 1–6 + `../verify.py` | End-to-end reproduction from raw public URLs to offline verification |

## Running the Full Pipeline

```bash
python3 pipeline/run_all.py --work-dir /tmp/pc6120_work --workers 8
```

Each script also runs standalone with `--work-dir <dir> --skip-existing`.
Offline verification (zero network, < 1 s) runs directly on the committed or freshly rebuilt artifacts:

```bash
python3 verify.py
# or against a freshly rebuilt output directory:
python3 verify.py --data-dir /path/to/rebuilt/data
```
