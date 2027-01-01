#!/usr/bin/env python3
"""
End-to-end reproducible data pipeline for PC-6120:
  "Temporal stability of fixed-grid settlement scaling in the contiguous United States"

Downloads, rasterizes, and aggregates all raw open CONUS datasets (JRC GHSL R2023A,
U.S. Decennial Census 2010 & 2020 blocks, USGS Annual NLCD C1V1, Vulcan v4.0,
WorldPop USA 1-km, and Yang et al. 2026 / Frantz et al. 2023 reference rasters)
using ONLY Python 3 standard library + numpy + scipy (optional numba JIT speedup),
writes the exact sufficient-statistics artifacts in ../data/, and runs ../verify.py.

Usage:
  python3 pipeline/run_all.py --work-dir /path/to/scratch --workers 8
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path


def run_step(cmd: list[str], title: str) -> None:
    print(f"\n{'='*80}\nSTEP: {title}\nCMD:  {' '.join(cmd)}\n{'='*80}", flush=True)
    t0 = time.time()
    subprocess.run(cmd, check=True)
    print(f"[OK] {title} finished in {time.time()-t0:.1f}s", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Run the complete PC-6120 raw-data-to-verification pipeline.")
    ap.add_argument("--work-dir", type=Path, default=Path("./pc6120_work"))
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent.parent / "data")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--no-skip-existing", action="store_true", default=False)
    args = ap.parse_args()

    pdir = Path(__file__).resolve().parent
    skip_flag = ["--no-skip-existing"] if args.no_skip_existing else ["--skip-existing"]
    workers = str(max(1, min(args.workers, 32)))
    wd = str(args.work_dir)
    py = sys.executable

    t_all = time.time()
    run_step([py, str(pdir / "download_ghsl_conus.py"), "--work-dir", wd, "--workers", str(min(int(workers), 4))] + skip_flag,
             "1/6 Download JRC GHSL R2023A CONUS 1-km (1975-2025) & 100-m (2020)")
    run_step([py, str(pdir / "rasterize_census_blocks.py"), "--work-dir", wd, "--workers", workers] + skip_flag,
             "2/6 Download & Rasterize U.S. Census 2010 & 2020 Blocks (49 CONUS states)")
    run_step([py, str(pdir / "process_nlcd_albers.py"), "--work-dir", wd, "--workers", workers] + skip_flag,
             "3/6 Download & Aggregate USGS Annual NLCD C1V1 (1985-2024) + Reproject GHS-POP")
    run_step([py, str(pdir / "process_vulcan_and_worldpop.py"), "--work-dir", wd, "--workers", workers] + skip_flag,
             "4/6 Download & Process Vulcan v4.0 (2010-2022) & WorldPop USA (2000-2020)")
    run_step([py, str(pdir / "process_yang2026_calibration.py"), "--work-dir", wd] + skip_flag,
             "5/6 Download & Cross-Calibrate Yang et al. (2026) / Frantz et al. (2023)")
    run_step([py, str(pdir / "aggregate_statistics.py"), "--work-dir", wd, "--out-dir", str(args.out_dir)],
             "6/6 Aggregate All Rasters into Compact Sufficient Statistics")
    run_step([py, str(pdir.parent / "verify.py"), "--data-dir", str(args.out_dir)],
             "VERIFICATION: Offline verify.py on Rebuilt Sufficient Statistics")
    print(f"\nALL PIPELINE STEPS + VERIFICATION SUCCEEDED in {time.time()-t_all:.1f}s!")


if __name__ == "__main__":
    main()
