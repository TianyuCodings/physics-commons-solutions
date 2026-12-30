#!/usr/bin/env python3
"""
End-to-end reproducible data & EOF builder for Physics Commons problem PC-003265 (PC-3265):
"Sign, magnitude, and external drivers of the forced Interdecadal Pacific Oscillation response"

Builds all EOF patterns (observed ERSSTv5 EOF1 under GMSST regression and linear detrending,
plus model-specific Lin & Watanabe 2026 linear-detrended EOF, GMSST-regressed EOF, and purely
internal EOF1) and all per-member series / trend arrays embedded in `verify.py` directly from
official public source archives:

  1. 10 CMIP5/CMIP6 Large Ensembles (481 members, 1920-2023) & 3 preprocessed obs SST products
     (ERSSTv5, HadISST1, COBE-SST2):
       Lin & Watanabe (2026), Zenodo https://doi.org/10.5281/zenodo.20074749
       Archive: https://zenodo.org/records/20074749/files/NCOMMS-25-54711-T_DATA.zip?download=1
       (Supports HTTP Range extraction of individual .nc files via ZIP64 Central Directory!)
  2. Extended NOAA ERSSTv5 monthly SST (1854-2026):
       NOAA PSL https://downloads.psl.noaa.gov/Datasets/noaa.ersst.v5/sst.mnmean.nc
  3. Kaplan Extended SST v3 (1856-2026):
       Columbia IRI/LDEO https://iridl.ldeo.columbia.edu/SOURCES/.KAPLAN/.EXTENDED/.v3/.ssta/data.nc
  4. ETIN-MIP 9 coupled GCMs (ctl, stoa, ntoa; ts.nc and pr.nc):
       Kang et al. (2020), Zenodo https://doi.org/10.5281/zenodo.3362615
       Archive: https://zenodo.org/records/3362615/files/ETIMMIP_long_term_mean.zip?download=1
  5. Dong et al. (2026) 6 CESM1-SOM perturbation runs (base, cloud-adjust, flux-adjust):
       Zenodo https://doi.org/10.5281/zenodo.19055349
  6. CMIP6 DAMIP single-forcing monthly surface temperature (Amon/ts; 222 hist-GHG/hist-aer/hist-nat
     with continuous ssp245-GHG/ssp245-aer extensions + 33 hist-stratO3 = 255 realizations) and
     2 historical Amon/ts files for ocean-masked ts-vs-SST validation:
       ESGF ORNL/Globus bridge https://esgf-node.ornl.gov/esgf-1-5-bridge/

Dependencies: Python 3 standard library, numpy, scipy, netCDF4.
Note: `verify.py` itself remains 100% offline (stdlib + numpy + scipy only).

Example usages:
  # Quick single- or two-model check (downloads only ERSSTv5 + requested models via HTTP Range):
  python3 build_ipo_data.py --data-dir ./pc3265_data --download \
      --components obs,le10 --models GISS-E2-1-G,MIROC6 \
      --verify-against verify.py --save-eofs ./eofs_check.npz

  # Full end-to-end rebuild & parity verification against verify.py using local data:
  python3 build_ipo_data.py --data-dir ./pc3265_data \
      --components all --verify-against verify.py \
      --save-eofs ./eofs_all.npz \
      --out-json ./rebuilt_data.json
"""

from __future__ import annotations

import argparse
import base64
import glob
import hashlib
import importlib.util
import json
import os
import re
import struct
import sys
import time
import urllib.parse
import urllib.request
import zipfile
import zlib
from concurrent.futures import ThreadPoolExecutor, as_completed

import numpy as np
from scipy.signal import butter, filtfilt
from scipy.sparse.linalg import LinearOperator, eigsh


def _get_nc():
    """Import netCDF4 lazily so `--help` and CLI validation work without netCDF4 installed."""
    try:
        import netCDF4 as nc
    except ImportError as exc:
        raise ImportError(
            "netCDF4 is required to read public NetCDF source files "
            "(install via `pip install netCDF4`)."
        ) from exc
    return nc

# ---------------------------------------------------------------------------
# Constants, Grid, Domain Boxes, and Public Archive Metadata
# ---------------------------------------------------------------------------
CMIP_LAT = np.arange(-89.0, 90.0, 2.0)   # 90 latitudes: -89, -87, ..., +89
CMIP_LON = np.arange(0.0, 360.0, 2.0)    # 180 longitudes: 0, 2, ..., 358
PAC_LAT_MASK = (CMIP_LAT >= -60.0) & (CMIP_LAT <= 60.0)
PAC_LON_MASK = (CMIP_LON >= 110.0) & (CMIP_LON <= 280.0)
PAC_LAT = CMIP_LAT[PAC_LAT_MASK]
PAC_LON = CMIP_LON[PAC_LON_MASK]
YEARS_104 = np.arange(1920, 2024, dtype=int)
WIN_79_22 = (YEARS_104 >= 1979) & (YEARS_104 <= 2022)
MONTH_DAYS_STD = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31], dtype=np.float64)

LE10_META = {
    "ACCESS-ESM1-5": {"gen": "CMIP6", "N": 40},
    "CanESM5":       {"gen": "CMIP6", "N": 50},
    "CESM1":         {"gen": "CMIP5", "N": 40},
    "CESM2":         {"gen": "CMIP6", "N": 100},
    "GFDL-ESM2M":    {"gen": "CMIP5", "N": 30},
    "GISS-E2-1-G":   {"gen": "CMIP6", "N": 10},
    "IPSL-CM6A-LR":  {"gen": "CMIP6", "N": 11},
    "MIROC6":        {"gen": "CMIP6", "N": 50},
    "MPI-ESM-LR":    {"gen": "CMIP5", "N": 100},
    "MPI-ESM1-2-LR": {"gen": "CMIP6", "N": 50},
}

ZENODO_LW26_URL = "https://zenodo.org/records/20074749/files/NCOMMS-25-54711-T_DATA.zip?download=1"
ZENODO_LW26_SIZE = 10682116302
ZENODO_ETIN_URL = "https://zenodo.org/records/3362615/files/ETIMMIP_long_term_mean.zip?download=1"
ZENODO_DONG_BASE = "https://zenodo.org/records/19055349/files"
NOAA_ERSST_URL = "https://downloads.psl.noaa.gov/Datasets/noaa.ersst.v5/sst.mnmean.nc"
KAPLAN_V3_URL = "https://iridl.ldeo.columbia.edu/SOURCES/.KAPLAN/.EXTENDED/.v3/.ssta/data.nc"
ESGF_BRIDGE = "https://esgf-node.ornl.gov/esgf-1-5-bridge/"

DONG_FILES = [
    "CESM1-SOM.base.control.nc",
    "CESM1-SOM.base.SEP-cooling.nc",
    "CESM1-SOM.cloud-adjust.control.nc",
    "CESM1-SOM.cloud-adjust.SEP-cooling.nc",
    "CESM1-SOM.flux-adjust.control.nc",
    "CESM1-SOM.flux-adjust.SEP-cooling.nc",
]

ETIN_MODELS = ["cesm", "cm2p1", "gfdl", "hadgem", "ipsl", "miroc", "mpi", "noresm", "ucla"]

# Exact DAMIP & hist-stratO3 member specification matching verify.py (222 + 33 = 255 realizations)
DAMIP_PF = {
    "CanESM5": "p1f1",
    "MIROC6": "p1f1",
    "IPSL-CM6A-LR": "p1f1",
    "CNRM-CM6-1": "p1f2",
    "HadGEM3-GC31-LL": "p1f3",
    "GISS-E2-1-G": "p1f2",
    "MRI-ESM2-0": "p1f1",
    "BCC-CSM2-MR": "p1f1",
    "ACCESS-ESM1-5": "p1f1",
}

DAMIP_SPEC = {
    "CanESM5": {
        "hist-GHG": [(f"r{i}i1p1f1", 2023 if i <= 10 else 2020) for i in [1,2,3,4,5,6,8,9,10,11,12,13,14,15]],
        "hist-aer": [(f"r{i}i1p1f1", 2023 if i <= 10 else 2020) for i in range(1, 16)],
        "hist-nat": [(f"r{i}i1p1f1", 2020) for i in range(1, 16)],
    },
    "MIROC6": {
        "hist-GHG": [(f"r{i}i1p1f1", 2023) for i in [1, 2, 3, 9, 12]],
        "hist-aer": [(f"r{i}i1p1f1", 2023) for i in range(1, 11)],
        "hist-nat": [(f"r{i}i1p1f1", 2020) for i in range(1, 16)],
    },
    "IPSL-CM6A-LR": {
        "hist-GHG": [(f"r{i}i1p1f1", 2020) for i in range(1, 11)],
        "hist-aer": [(f"r{i}i1p1f1", 2020) for i in range(1, 11)],
        "hist-nat": [(f"r{i}i1p1f1", 2020) for i in range(1, 11)],
    },
    "CNRM-CM6-1": {
        "hist-GHG": [(f"r{i}i1p1f2", 2020) for i in range(1, 11)],
        "hist-aer": [(f"r{i}i1p1f2", 2020) for i in range(1, 11)],
        "hist-nat": [(f"r{i}i1p1f2", 2020) for i in range(1, 11)],
    },
    "HadGEM3-GC31-LL": {
        "hist-GHG": [(f"r{i}i1p1f3", 2020) for i in range(1, 6)],
        "hist-aer": [(f"r{i}i1p1f3", 2020) for i in [1,2,3,4,5,11,12,13,14,15,16,17,18,19,20]],
        "hist-nat": [(f"r{i}i1p1f3", 2020) for i in range(1, 11)],
    },
    "GISS-E2-1-G": {
        "hist-GHG": [(f"r{i}i1p1f2", 2023 if i <= 5 else 2014) for i in range(1, 11)],
        "hist-aer": [(f"r{i}i1p1f2", 2023 if i <= 5 else 2014) for i in range(1, 11)],
        "hist-nat": [(f"r{i}i1p1f2", 2014) for i in range(1, 6)],
    },
    "MRI-ESM2-0": {
        "hist-GHG": [(f"r{i}i1p1f1", 2020) for i in range(1, 6)],
        "hist-aer": [(f"r{i}i1p1f1", 2020) for i in range(1, 6)],
        "hist-nat": [(f"r{i}i1p1f1", 2020) for i in range(1, 6)],
    },
    "BCC-CSM2-MR": {
        "hist-GHG": [(f"r{i}i1p1f1", 2020) for i in range(1, 4)],
        "hist-aer": [(f"r{i}i1p1f1", 2020) for i in range(1, 4)],
        "hist-nat": [(f"r{i}i1p1f1", 2020) for i in range(1, 4)],
    },
    "ACCESS-ESM1-5": {
        "hist-GHG": [(f"r{i}i1p1f1", 2020) for i in range(1, 4)],
        "hist-aer": [(f"r{i}i1p1f1", 2020) for i in range(1, 4)],
        "hist-nat": [(f"r{i}i1p1f1", 2020) for i in range(1, 4)],
    },
}

STRATO3_SPEC = {
    "CanESM5":      ("p1f1", [(f"r{i}i1p1f1", 2020) for i in range(1, 11)]),
    "MIROC6":       ("p1f1", [(f"r{i}i1p1f1", 2020) for i in range(1, 11)]),
    "IPSL-CM6A-LR": ("p1f1", [(f"r{i}i1p1f1", 2020) for i in range(1, 11)]),
    "MRI-ESM2-0":   ("p1f1", [(f"r{i}i1p1f1", 2020) for i in [1, 3, 5]]),
}


# ---------------------------------------------------------------------------
# Core Numerical Primitives
# ---------------------------------------------------------------------------
def lowpass_10y(arr: np.ndarray) -> np.ndarray:
    """Zero-phase 2nd-order 10-yr low-pass Butterworth filter along last axis."""
    b, a = butter(2, 0.1 / 0.5, btype="low", analog=False)
    return filtfilt(b, a, arr, axis=-1)


def trend_span(y: np.ndarray, years_sub: np.ndarray, span: float | None = None) -> np.ndarray:
    """OLS linear trend along last axis multiplied by span (default len in years)."""
    if span is None:
        span = float(years_sub[-1] - years_sub[0] + 1)
    x = np.asarray(years_sub, dtype=np.float64)
    xm = x - x.mean()
    ym = np.mean(y, axis=-1, keepdims=True)
    slope = np.tensordot(y - ym, xm, axes=([-1], [0])) / np.sum(xm ** 2)
    return slope * span


def nanmean_safe(arr: np.ndarray, axis: int = 0, keepdims: bool = False) -> np.ndarray:
    """Warning-free nanmean returning NaN where all entries along axis are NaN."""
    v = np.isfinite(arr)
    cnt = np.sum(v, axis=axis, keepdims=keepdims)
    tot = np.sum(np.where(v, arr, 0.0), axis=axis, keepdims=keepdims)
    return np.where(cnt > 0, tot / np.where(cnt > 0, cnt, 1), np.nan)


def lin_detrend_axis(arr: np.ndarray, years: np.ndarray, axis: int = -1) -> np.ndarray:
    """OLS linear detrending over `years` along `axis`."""
    x = np.asarray(years, dtype=np.float64)
    xm = x - x.mean()
    sxx = float(np.sum(xm ** 2))
    a = np.moveaxis(arr, axis, -1)
    ym = np.mean(a, axis=-1, keepdims=True)
    sl = np.sum((a - ym) * xm, axis=-1, keepdims=True) / sxx
    return np.moveaxis((a - ym) - sl * xm, -1, axis)


def reg_mean(
    arr: np.ndarray,
    lat: np.ndarray,
    lon: np.ndarray,
    lat_min: float,
    lat_max: float,
    lon_min: float,
    lon_max: float,
    mask2d: np.ndarray | None = None,
) -> np.ndarray:
    """cos(lat)-weighted area mean over [lat_min, lat_max] x [lon_min, lon_max], ignoring NaNs."""
    lon_m = np.asarray(lon, dtype=np.float64) % 360.0
    lat_a = np.asarray(lat, dtype=np.float64)
    lm = (lat_a >= lat_min) & (lat_a <= lat_max)
    if lon_min <= lon_max:
        om = (lon_m >= lon_min) & (lon_m <= lon_max)
    else:
        om = (lon_m >= lon_min) | (lon_m <= lon_max)
    sub = arr[..., lm, :][..., :, om]
    w = np.cos(np.deg2rad(lat_a[lm]))[:, None] * np.ones((1, int(om.sum())), dtype=np.float64)
    if mask2d is not None:
        w = np.where(mask2d[np.ix_(lm, om)], w, 0.0)
    valid = np.isfinite(sub) & (w > 0.0)
    wb = np.where(valid, w, 0.0)
    num = np.sum(np.where(valid, sub, 0.0) * wb, axis=(-2, -1))
    den = np.sum(wb, axis=(-2, -1))
    return np.where(den > 0.0, num / np.where(den > 0.0, den, 1.0), np.nan)


def compute_tpi(arr: np.ndarray, lat: np.ndarray, lon: np.ndarray, mask2d: np.ndarray | None = None):
    """Henley et al. (2015) Tripole Index = R2 - 0.5*(R1 + R3) and individual lobes."""
    r1 = reg_mean(arr, lat, lon, 25.0, 45.0, 140.0, 215.0, mask2d)
    r2 = reg_mean(arr, lat, lon, -10.0, 10.0, 170.0, 270.0, mask2d)
    r3 = reg_mean(arr, lat, lon, -50.0, -15.0, 150.0, 200.0, mask2d)
    return r2 - 0.5 * (r1 + r3), r1, r2, r3


def regrid_2x2_batch(
    arr3d: np.ndarray,
    lat: np.ndarray,
    lon: np.ndarray,
    nan_safe: bool = False,
    min_weight: float = 0.5,
) -> np.ndarray:
    """Bilinearly regrid (T, nlat, nlon) onto harmonized 2x2 CMIP grid (-89..89, 0..358)."""
    lat_a = np.asarray(lat, dtype=np.float64)
    lon_a = np.asarray(lon, dtype=np.float64) % 360.0
    a = np.asarray(arr3d, dtype=np.float64)
    if lat_a[0] > lat_a[-1]:
        lat_a = lat_a[::-1]
        a = a[:, ::-1, :]
    order = np.argsort(lon_a)
    lon_a = lon_a[order]
    a = a[:, :, order]
    # Periodic wrap in longitude
    lon_ext = np.concatenate([lon_a[-1:] - 360.0, lon_a, lon_a[:1] + 360.0])
    a_ext = np.concatenate([a[:, :, -1:], a, a[:, :, :1]], axis=-1)

    i1 = np.clip(np.searchsorted(lat_a, CMIP_LAT), 1, len(lat_a) - 1)
    i0 = i1 - 1
    wlat = (CMIP_LAT - lat_a[i0]) / (lat_a[i1] - lat_a[i0])
    oob_lat = (CMIP_LAT < lat_a[0]) | (CMIP_LAT > lat_a[-1])

    j1 = np.clip(np.searchsorted(lon_ext, CMIP_LON), 1, len(lon_ext) - 1)
    j0 = j1 - 1
    wlon = (CMIP_LON - lon_ext[j0]) / (lon_ext[j1] - lon_ext[j0])

    if not nan_safe:
        v_lat = a_ext[:, i0, :] * (1.0 - wlat[None, :, None]) + a_ext[:, i1, :] * wlat[None, :, None]
        if np.any(oob_lat):
            v_lat[:, oob_lat, :] = np.nan
        return v_lat[:, :, j0] * (1.0 - wlon[None, None, :]) + v_lat[:, :, j1] * wlon[None, None, :]

    valid = np.isfinite(a_ext).astype(np.float64)
    val0 = np.where(np.isfinite(a_ext), a_ext, 0.0)
    w00 = (1.0 - wlat)[:, None] * (1.0 - wlon)[None, :]
    w01 = (1.0 - wlat)[:, None] * wlon[None, :]
    w10 = wlat[:, None] * (1.0 - wlon)[None, :]
    w11 = wlat[:, None] * wlon[None, :]
    num = (
        val0[:, i0][:, :, j0] * w00
        + val0[:, i0][:, :, j1] * w01
        + val0[:, i1][:, :, j0] * w10
        + val0[:, i1][:, :, j1] * w11
    )
    den = (
        valid[:, i0][:, :, j0] * w00
        + valid[:, i0][:, :, j1] * w01
        + valid[:, i1][:, :, j0] * w10
        + valid[:, i1][:, :, j1] * w11
    )
    out = np.where(den > min_weight, num / np.where(den > 0.0, den, 1.0), np.nan)
    if np.any(oob_lat):
        out[:, oob_lat, :] = np.nan
    return out


def weighted_eof_svd(arr_t_lat_lon: np.ndarray, lat: np.ndarray, neofs: int = 2):
    """
    Exact sqrt(cos(lat))-weighted Pacific EOF solver (matching eofs.standard.Eof).
    Uses exact SVD for small T (obs) and deterministic Lanczos eigsh on the implicit
    covariance LinearOperator for large concatenated ensembles (T up to 10,400).

    Returns:
      eofs_0  : (neofs, nlat, nlon) unit-norm eigenvectors in weighted space
      pcs_1   : (T, neofs) standardized PCs (variance = 1 with ddof=1)
      eigs    : (neofs,) eigenvalues S^2 / (T - 1)
      varfrac : (neofs,) explained variance fractions
      w2d     : (nlat, nlon) sqrt(cos(lat)) weight field (0 where all-NaN)
    """
    T, nlat, nlon = arr_t_lat_lon.shape
    w1d = np.sqrt(np.cos(np.deg2rad(lat)))
    w2d = np.tile(w1d[:, None], (1, nlon))
    w2d[np.all(~np.isfinite(arr_t_lat_lon), axis=0)] = 0.0

    X = np.nan_to_num(arr_t_lat_lon, nan=0.0)
    X = X - X.mean(axis=0, keepdims=True)
    M = (X * w2d[None, :, :]).reshape(T, nlat * nlon)
    valid = w2d.ravel() > 0.0
    Mv = M[:, valid]
    P = Mv.shape[1]
    inv_tm1 = 1.0 / (T - 1)
    tot_var = float(np.sum(Mv ** 2) * inv_tm1)

    if T <= 400:
        U, S, Vt = np.linalg.svd(Mv, full_matrices=False)
        eigs = (S[:neofs] ** 2) * inv_tm1
        pcs_1 = U[:, :neofs] * np.sqrt(T - 1)
        V = Vt[:neofs, :].T
    else:
        def matvec(v):
            return (Mv.T @ (Mv @ v)) * inv_tm1

        op = LinearOperator((P, P), matvec=matvec, dtype=np.float64)
        v0 = np.random.default_rng(42).standard_normal(P)
        evals, evecs = eigsh(op, k=neofs, which="LA", v0=v0, ncv=20, tol=1e-10)
        idx = np.argsort(evals)[::-1]
        eigs = evals[idx]
        V = evecs[:, idx]
        pcs_1 = (Mv @ V) / np.sqrt(eigs[None, :])

    eofs_0 = np.zeros((neofs, nlat * nlon), dtype=np.float64)
    eofs_0[:, valid] = V.T
    eofs_0 = eofs_0.reshape(neofs, nlat, nlon)
    varfrac = eigs / tot_var
    return eofs_0, pcs_1, eigs, varfrac, w2d


def calc_pr_star(pr: np.ndarray, lat: np.ndarray) -> float:
    """Dong et al. (2026) ITCZ precipitation asymmetry index pr*."""
    pr_z = nanmean_safe(pr, axis=1)
    lat_a = np.asarray(lat, dtype=np.float64)
    nh_max = float(np.max(pr_z[(lat_a >= 0.0) & (lat_a <= 15.0)]))
    sh_max = float(np.max(pr_z[(lat_a >= -15.0) & (lat_a <= 0.0)]))
    tr_m = (lat_a >= -15.0) & (lat_a <= 15.0)
    w = np.cos(np.deg2rad(lat_a[tr_m]))
    tr_mean = float(np.sum(pr_z[tr_m] * w) / np.sum(w))
    return (nh_max - sh_max) / tr_mean


# ---------------------------------------------------------------------------
# Public Source File Discovery & Optional Downloaders
# ---------------------------------------------------------------------------
def find_file(data_dir: str, basename: str, extra_subdirs: tuple[str, ...] = ()) -> str | None:
    """Locate a public source file flexibly under data_dir."""
    candidates = [os.path.join(data_dir, basename)]
    for sub in extra_subdirs:
        candidates.append(os.path.join(data_dir, sub, basename))
    for c in candidates:
        if os.path.exists(c):
            return c
    hits = glob.glob(os.path.join(data_dir, "**", basename), recursive=True)
    return hits[0] if hits else None


def read_remote_zip64_index(url: str, total_size: int) -> dict[str, tuple[int, int, int, int, int]]:
    """Fetch only the ZIP64 Central Directory (last 64 KB) via HTTP Range."""
    tail_req = min(65536, total_size)
    req = urllib.request.Request(
        url,
        headers={
            "Range": f"bytes={total_size - tail_req}-{total_size - 1}",
            "User-Agent": "OpenRSI-PC3265-Builder/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        status = getattr(r, "status", 206)
        cr = r.headers.get("Content-Range", "") if hasattr(r, "headers") else ""
        tail = r.read()
    if status not in (200, 206) or not tail:
        raise RuntimeError(f"Unexpected HTTP response (status={status}, bytes={len(tail)}) reading ZIP64 tail")
    if status == 206 and "/" in cr:
        cr_total = cr.rsplit("/", 1)[-1].strip()
        if cr_total.isdigit():
            total_size = int(cr_total)
    z64_pos = tail.rfind(b"PK\x06\x06")
    if z64_pos == -1:
        raise RuntimeError("ZIP64 EOCD not found in remote archive tail")
    _, _, _, _, _, _, _, _, cd_size, cd_offset = struct.unpack(
        "<4sQHHIIQQQQ", tail[z64_pos : z64_pos + 56]
    )
    cd_start = cd_offset - (total_size - len(tail))
    if cd_start >= 0 and cd_start + cd_size <= len(tail):
        cd = tail[cd_start : cd_start + cd_size]
    else:
        req2 = urllib.request.Request(
            url,
            headers={
                "Range": f"bytes={cd_offset}-{cd_offset + cd_size - 1}",
                "User-Agent": "OpenRSI-PC3265-Builder/1.0",
            },
        )
        with urllib.request.urlopen(req2, timeout=60) as r:
            cd = r.read()
        if len(cd) != cd_size:
            raise RuntimeError(f"Short read fetching ZIP64 Central Directory: {len(cd)} != {cd_size}")
    entries = {}
    p = 0
    while p < len(cd) and cd[p : p + 4] == b"PK\x01\x02":
        (
            _, _, _, method, _, _, crc, csize, usize, nlen, elen, clen, _, _, _, loff
        ) = struct.unpack("<HHHHHHIIIHHHHHII", cd[p + 4 : p + 46])
        name = cd[p + 46 : p + 46 + nlen].decode("utf-8", errors="replace")
        extra = cd[p + 46 + nlen : p + 46 + nlen + elen]
        if csize == 0xFFFFFFFF or usize == 0xFFFFFFFF or loff == 0xFFFFFFFF:
            ep = 0
            while ep + 4 <= len(extra):
                eid, esz = struct.unpack("<HH", extra[ep : ep + 4])
                if eid == 0x0001:
                    vals = extra[ep + 4 : ep + 4 + esz]
                    vp = 0
                    if usize == 0xFFFFFFFF:
                        usize = struct.unpack("<Q", vals[vp : vp + 8])[0]
                        vp += 8
                    if csize == 0xFFFFFFFF:
                        csize = struct.unpack("<Q", vals[vp : vp + 8])[0]
                        vp += 8
                    if loff == 0xFFFFFFFF:
                        loff = struct.unpack("<Q", vals[vp : vp + 8])[0]
                        vp += 8
                    break
                ep += 4 + esz
        p += 46 + nlen + elen + clen
        if name.endswith(".nc"):
            entries[os.path.basename(name)] = (loff, csize, usize, method, crc)
    return entries


def download_from_remote_zip64(
    url: str, entry: tuple[int, int, int, int, int], dst_path: str
) -> str:
    """Stream-extract a single .nc file from a remote ZIP64 archive using 64 MB HTTP Ranges."""
    loff, csize, _, method, crc = entry
    if method not in (0, 8):
        raise RuntimeError(f"Unsupported ZIP compression method {method} for {dst_path}")
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    req = urllib.request.Request(
        url,
        headers={
            "Range": f"bytes={loff}-{loff + 255}",
            "User-Agent": "OpenRSI-PC3265-Builder/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        lhdr = r.read()
    if len(lhdr) < 30 or lhdr[:4] != b"PK\x03\x04":
        raise RuntimeError(f"Invalid ZIP local file header for {dst_path}")
    nlen, elen = struct.unpack("<HH", lhdr[26:30])
    dstart = loff + 30 + nlen + elen
    dend = dstart + csize - 1

    chunk_sz = 64 * 1024 * 1024
    decomp = zlib.decompressobj(-zlib.MAX_WBITS) if method == 8 else None
    sha = hashlib.sha256()
    crc_calc = 0
    cur = dstart
    part = dst_path + ".part"
    try:
        with open(part, "wb") as out:
            while cur <= dend:
                hi = min(dend, cur + chunk_sz - 1)
                for attempt in range(6):
                    try:
                        rq = urllib.request.Request(
                            url,
                            headers={
                                "Range": f"bytes={cur}-{hi}",
                                "User-Agent": "OpenRSI-PC3265-Builder/1.0",
                            },
                        )
                        with urllib.request.urlopen(rq, timeout=180) as r:
                            buf = r.read()
                        if len(buf) != (hi - cur + 1):
                            raise IOError(f"Short read {len(buf)} != {hi - cur + 1}")
                        dec = decomp.decompress(buf) if decomp else buf
                        out.write(dec)
                        sha.update(dec)
                        crc_calc = zlib.crc32(dec, crc_calc)
                        cur = hi + 1
                        time.sleep(0.3)
                        break
                    except Exception as exc:
                        if attempt == 5:
                            raise RuntimeError(f"Download failed for {dst_path}: {exc}") from exc
                        time.sleep(4 * (attempt + 1))
            if decomp is not None:
                dec = decomp.flush()
                if dec:
                    out.write(dec)
                    sha.update(dec)
                    crc_calc = zlib.crc32(dec, crc_calc)
    except Exception:
        if os.path.exists(part):
            os.remove(part)
        raise
    if (crc_calc & 0xFFFFFFFF) != crc:
        os.remove(part)
        raise RuntimeError(f"CRC32 mismatch on {dst_path}")
    os.replace(part, dst_path)
    return sha.hexdigest()


def download_simple(url: str, dst_path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    part = dst_path + ".part"
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "OpenRSI-PC3265-Builder/1.0"})
            with urllib.request.urlopen(req, timeout=300) as r, open(part, "wb") as f:
                while True:
                    buf = r.read(1024 * 256)
                    if not buf:
                        break
                    f.write(buf)
            os.replace(part, dst_path)
            return
        except Exception as exc:
            if os.path.exists(part):
                os.remove(part)
            if attempt == 4:
                raise RuntimeError(f"Failed downloading {url}: {exc}") from exc
            time.sleep(3 * (attempt + 1))


def ensure_downloads(data_dir: str, components: set[str], models: list[str]) -> None:
    """Download any missing public source files required for the requested components."""
    lw_dir = os.path.join(data_dir, "lw26_data", "extracted")
    need_lw = []
    # ERSSTv5 + MIROC6 are needed for obs EOFs & the 11,014-cell ocean mask
    need_lw.append("noaa_ersstv5_sst_anomaly_10_year_filters_1854-2023.nc")
    if components & {"obs", "all"}:
        need_lw.extend([
            "HadISST_sst_annual_mean_1870-2024.nc",
            "noaa_cobesst2_sst_annual_mean_1850-2024.nc",
        ])
    if components & {"etinmip", "dong2026", "damip", "strato3", "val", "all"}:
        need_lw.append("MIROC6_SST_preprocessed_1920-2023.nc")
    if components & {"le10", "all"}:
        for m in models:
            need_lw.append(f"{m}_SST_preprocessed_1920-2023.nc")
    if components & {"val", "all"}:
        need_lw.extend([
            "CanESM5_SST_preprocessed_1920-2023.nc",
            "IPSL-CM6A-LR_SST_preprocessed_1920-2023.nc",
        ])

    missing_lw = [fn for fn in sorted(set(need_lw)) if find_file(data_dir, fn, ("lw26_data/extracted",)) is None]
    if missing_lw:
        print(f"[download] Reading Zenodo 20074749 ZIP64 index for {len(missing_lw)} file(s)...")
        idx = read_remote_zip64_index(ZENODO_LW26_URL, ZENODO_LW26_SIZE)
        for fn in missing_lw:
            dst = os.path.join(lw_dir, fn)
            print(f"[download] Fetching {fn} ({idx[fn][1]/1e6:.1f} MB compressed) via HTTP Range...")
            sha = download_from_remote_zip64(ZENODO_LW26_URL, idx[fn], dst)
            print(f"           -> OK sha256={sha}")

    if components & {"obs", "all"}:
        obs_dir = os.path.join(data_dir, "obs")
        if find_file(data_dir, "kaplan_v3.nc", ("obs",)) is None:
            print("[download] Fetching Kaplan Extended SST v3...")
            download_simple(KAPLAN_V3_URL, os.path.join(obs_dir, "kaplan_v3.nc"))
        if find_file(data_dir, "ersstv5_sst_mnmean.nc", ("obs",)) is None:
            print("[download] Fetching NOAA PSL ERSSTv5 monthly SST...")
            download_simple(NOAA_ERSST_URL, os.path.join(obs_dir, "ersstv5_sst_mnmean.nc"))

    if components & {"dong2026", "all"}:
        ddir = os.path.join(data_dir, "dong2026")
        for fn in DONG_FILES:
            if find_file(data_dir, fn, ("dong2026",)) is None:
                print(f"[download] Fetching Dong et al. (2026) {fn}...")
                download_simple(f"{ZENODO_DONG_BASE}/{fn}", os.path.join(ddir, fn))
                time.sleep(1.5)

    if components & {"etinmip", "all"}:
        edir = os.path.join(data_dir, "etinmip")
        if not os.path.exists(os.path.join(edir, "cesm", "ctl", "ts.nc")):
            zpath = os.path.join(edir, "ETIMMIP_long_term_mean.zip")
            if not os.path.exists(zpath):
                print("[download] Fetching ETIN-MIP archive from Zenodo 3362615 (1.07 GB)...")
                download_simple(ZENODO_ETIN_URL, zpath)
            print("[download] Extracting ETIN-MIP archive...")
            with zipfile.ZipFile(zpath) as zf:
                zf.extractall(edir)

    if components & {"damip", "strato3", "all"}:
        download_esgf_damip(data_dir, include_damip=bool(components & {"damip", "all"}), include_strato3=bool(components & {"strato3", "all"}))

    if components & {"val", "all"}:
        vdir = os.path.join(data_dir, "damip_val")
        os.makedirs(vdir, exist_ok=True)
        for m, mid in [("CanESM5", "r1i1p1f1"), ("IPSL-CM6A-LR", "r1i1p1f1")]:
            if glob.glob(os.path.join(vdir, f"ts_Amon_{m}_historical_{mid}_*.nc")):
                continue
            params = urllib.parse.urlencode({
                "project": "CMIP6", "activity_id": "CMIP", "experiment_id": "historical",
                "source_id": m, "member_id": mid, "table_id": "Amon", "variable_id": "ts",
                "type": "File", "latest": "true", "format": "application/solr+json", "limit": 20,
            })
            with urllib.request.urlopen(f"{ESGF_BRIDGE}?{params}", timeout=40) as r:
                docs = json.loads(r.read().decode())["response"]["docs"]
            picked = {}
            for d in docs:
                urls = [u.split("|")[0] for u in d.get("url", []) if "|HTTPServer" in u]
                if urls and (d["title"] not in picked or "ornl" in urls[0]):
                    picked[d["title"]] = urls[0]
            for title, u in picked.items():
                print(f"[download] Fetching historical validation {title}...")
                download_simple(u, os.path.join(vdir, title))


def download_esgf_damip(data_dir: str, include_damip: bool = True, include_strato3: bool = True) -> None:
    """Query ESGF ORNL/Globus bridge and download any missing DAMIP Amon/ts files overlapping 1920-2023."""
    needed: dict[tuple[str, str], set[str]] = {}
    if include_damip:
        for m, exps in DAMIP_SPEC.items():
            for exp, mlist in exps.items():
                for mid, y1 in mlist:
                    needed.setdefault((m, exp), set()).add(mid)
                    if y1 > 2020:
                        ssp = "ssp245-GHG" if exp == "hist-GHG" else "ssp245-aer"
                        needed.setdefault((m, ssp), set()).add(mid)
    if include_strato3:
        for m, (_, mlist) in STRATO3_SPEC.items():
            for mid, _ in mlist:
                needed.setdefault((m, "hist-stratO3"), set()).add(mid)

    # Check which (m, exp, mid) already exist locally
    to_query = []
    for (m, exp), mids in sorted(needed.items()):
        exp_dir = os.path.join(data_dir, "damip", m, exp)
        miss = [mid for mid in sorted(mids) if not glob.glob(os.path.join(exp_dir, f"*_{mid}_*.nc"))]
        if miss:
            to_query.append((m, exp, set(miss)))
    if not to_query:
        return

    dl_tasks = []
    for m, exp, want_mids in to_query:
        params = urllib.parse.urlencode({
            "project": "CMIP6", "experiment_id": exp, "source_id": m,
            "table_id": "Amon", "variable_id": "ts", "type": "File",
            "latest": "true", "format": "application/solr+json", "limit": 500,
        })
        with urllib.request.urlopen(f"{ESGF_BRIDGE}?{params}", timeout=60) as r:
            docs = json.loads(r.read().decode())["response"]["docs"]
        picked = {}
        for d in docs:
            mid = d["member_id"][0]
            if mid not in want_mids:
                continue
            title = d["title"]
            mt = re.search(r"(\d{4})\d{2}-(\d{4})\d{2}\.nc$", title)
            if mt and (int(mt.group(2)) < 1920 or int(mt.group(1)) > 2023):
                continue
            urls = [u.split("|")[0] for u in d.get("url", []) if "|HTTPServer" in u]
            if urls and (title not in picked or "esgf-node.ornl.gov" in urls[0]):
                picked[title] = (urls[0], d.get("size", 0))
        for title, (u, sz) in picked.items():
            dst = os.path.join(data_dir, "damip", m, exp, title)
            if not (os.path.exists(dst) and os.path.getsize(dst) == sz):
                dl_tasks.append((u, dst))

    if not dl_tasks:
        return
    print(f"[download] Fetching {len(dl_tasks)} CMIP6 DAMIP files from ESGF ORNL (8 threads)...")
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(download_simple, u, dst) for u, dst in dl_tasks]
        for i, fut in enumerate(as_completed(futs), 1):
            fut.result()
            if i % 25 == 0 or i == len(dl_tasks):
                print(f"           -> {i}/{len(dl_tasks)} DAMIP files downloaded")


# ---------------------------------------------------------------------------
# 1. Observed ERSSTv5 EOF Patterns, Common 11,014-Cell Ocean Mask, and 4 Obs SSTs
# ---------------------------------------------------------------------------
def compute_obs_eof_weights(field_3d: np.ndarray, mode: str) -> dict:
    """
    Compute observed ERSSTv5 Pacific EOF1 (60S-60N, 110E-280E) in sqrt(cos(lat))-weighted space.
      mode == 'gm'  : gridpoint OLS regression onto 60S-60N GMSST prior to SVD
      mode == 'lin' : gridpoint 1920-2023 OLS linear detrending prior to SVD
    Oriented positively with ERSSTv5 Henley TPI.
    """
    pac = field_3d[:, PAC_LAT_MASK, :][:, :, PAC_LON_MASK]
    T = pac.shape[0]
    if mode == "lin":
        pac_d = lin_detrend_axis(pac, np.arange(T, dtype=np.float64), axis=0)
    elif mode == "gm":
        G = reg_mean(field_3d, CMIP_LAT, CMIP_LON, -60.0, 60.0, 0.0, 360.0)
        yc = pac - pac.mean(axis=0, keepdims=True)
        gc = G - G.mean()
        beta = np.mean(yc * gc[:, None, None], axis=0, keepdims=True) / np.mean(gc ** 2)
        pac_d = yc - beta * gc[:, None, None]
    else:
        raise ValueError(f"Unknown obs EOF mode: {mode}")

    eofs_0, pcs_1, eigs, varfrac, w2d = weighted_eof_svd(pac_d, PAC_LAT, neofs=2)
    v0 = eofs_0[0].copy()
    pc0 = pcs_1[:, 0].copy()
    eig0 = float(eigs[0])
    tpi_ref, _, _, _ = compute_tpi(field_3d, CMIP_LAT, CMIP_LON)
    if np.corrcoef(pc0, tpi_ref)[0, 1] < 0.0:
        v0 = -v0
        pc0 = -pc0
    w_proj = (w2d * v0) / np.sqrt(eig0)
    alpha_unif = float(np.sum(w_proj))
    spatial_mean = float(np.sqrt(eig0) * np.sum(w2d * v0) / np.sum(w2d ** 2))
    return {
        "v0": v0,
        "w2d": w2d,
        "eig0": eig0,
        "w_proj": w_proj,
        "pc0": pc0,
        "varfrac": varfrac,
        "alpha_unif": alpha_unif,
        "spatial_mean": spatial_mean,
    }


def build_obs_and_eofs(data_dir: str, need_ocean_mask: bool = True, need_obs4: bool = True) -> tuple[dict, dict]:
    """
    Build all observed ERSSTv5 EOF projection operators, the 11,014-cell open-ocean mask
    (ERSSTv5 ∩ MIROC6), and the 4-product observational summary matching verify.py.
    """
    ersst_path = find_file(
        data_dir,
        "noaa_ersstv5_sst_anomaly_10_year_filters_1854-2023.nc",
        ("lw26_data/extracted", "obs"),
    )
    if ersst_path is None:
        raise FileNotFoundError("Missing Zenodo ERSSTv5 file noaa_ersstv5_sst_anomaly_10_year_filters_1854-2023.nc")

    nc = _get_nc()
    with nc.Dataset(ersst_path) as ds:
        elat = np.asarray(ds.variables["lat"][:], dtype=np.float64)
        elon = np.asarray(ds.variables["lon"][:], dtype=np.float64)
        eyrs = np.asarray(ds.variables["year"][:], dtype=int)
        sel = (eyrs >= 1920) & (eyrs <= 2023)
        e_lp_raw = np.ma.filled(ds.variables["ersst_lowpass"][sel], np.nan).astype(np.float64)
        e_ann_raw = np.ma.filled(ds.variables["ersst_annual"][sel], np.nan).astype(np.float64)

    # Harmonized 2x2 fields:
    #   e_lp_2   : Zenodo pre-filtered (1854-2023) low-pass SST anomalies regridded to 2x2
    #   e_ann_lp : Zenodo annual SST anomalies regridded to 2x2, then 10-yr LP filtered on 1920-2023
    e_lp_2 = regrid_2x2_batch(e_lp_raw, elat, elon, nan_safe=False)
    e_ann_2 = regrid_2x2_batch(e_ann_raw, elat, elon, nan_safe=False)
    valid_ea = np.all(np.isfinite(e_ann_2), axis=0)
    e_ann_lp = np.full_like(e_ann_2, np.nan)
    e_ann_lp[:, valid_ea] = lowpass_10y(e_ann_2[:, valid_ea].T).T

    # Observed EOF1 patterns (two filter windows documented explicitly):
    #   - lp (1854-2023 pre-filtered): used for EOF_obs_pacsub, alpha_unif, and algebraic closure
    #   - ann1920 (1920-2023 LP filtered): used for EOF_obs_gmsub, EOF_obs_dtlin, and obs_4
    eof_gm_lp = compute_obs_eof_weights(e_lp_2, "gm")
    eof_lin_lp = compute_obs_eof_weights(e_lp_2, "lin")
    eof_gm_ann = compute_obs_eof_weights(e_ann_lp, "gm")
    eof_lin_ann = compute_obs_eof_weights(e_ann_lp, "lin")

    # 11,014-cell open-ocean mask shared by ERSSTv5 and MIROC6 (used for global Amon/ts fields)
    ocean_mask = None
    eof_gm_om = None
    obs_tpi_sd_om = None
    if need_ocean_mask:
        miroc_path = find_file(data_dir, "MIROC6_SST_preprocessed_1920-2023.nc", ("lw26_data/extracted",))
        if miroc_path is not None:
            with nc.Dataset(miroc_path) as dm:
                miroc_valid = np.all(np.isfinite(np.ma.filled(dm.variables["sst_anomaly_lp10y"][0, :5], np.nan)), axis=0)
            ocean_mask = miroc_valid & np.all(np.isfinite(e_lp_2), axis=0)
            assert int(ocean_mask.sum()) == 11014, f"Expected 11014 ocean cells, got {int(ocean_mask.sum())}"
            e_lp_om = np.where(ocean_mask[None, :, :], e_lp_2, np.nan)
            eof_gm_om = compute_obs_eof_weights(e_lp_om, "gm")
            tpi_e_om, _, _, _ = compute_tpi(e_lp_om, CMIP_LAT, CMIP_LON)
            obs_tpi_sd_om = float(np.std(tpi_e_om, ddof=1))

    eofs = {
        "gm_lp": eof_gm_lp,
        "lin_lp": eof_lin_lp,
        "gm_ann": eof_gm_ann,
        "lin_ann": eof_lin_ann,
        "gm_om": eof_gm_om,
        "ocean_mask": ocean_mask,
        "obs_tpi_sd_om": obs_tpi_sd_om,
    }

    # ERSSTv5 1920-2023 LP TPI series & SD
    tpi_e_ann, _, _, _ = compute_tpi(e_ann_2, CMIP_LAT, CMIP_LON)
    ersst_lp_tpi = lowpass_10y(tpi_e_ann)
    ersst_tpi_sd = float(np.std(ersst_lp_tpi, ddof=1))

    obs_dict = {
        "ersst_tpi_sd_C": round(ersst_tpi_sd, 4),
        "ersst_lp_tpi_1920_2023": [round(float(x), 4) for x in ersst_lp_tpi],
        "alpha_unif_obs_gm": round(eof_gm_lp["alpha_unif"], 4),
        "spatial_mean_obs_gm": round(eof_gm_lp["spatial_mean"], 4),
        "alpha_unif_obs_lin": round(eof_lin_lp["alpha_unif"], 4),
        "spatial_mean_obs_lin": round(eof_lin_lp["spatial_mean"], 4),
    }

    if not need_obs4:
        return obs_dict, eofs

    obs_4 = {}

    # 1) ERSSTv5 (from Zenodo 1854-2023 archive)
    tpi_e_lp, _, _, _ = compute_tpi(e_lp_2, CMIP_LAT, CMIP_LON)
    tpi_e_dt = lin_detrend_axis(ersst_lp_tpi, YEARS_104, axis=0)
    so_e = reg_mean(e_lp_2, CMIP_LAT, CMIP_LON, -75.0, -45.0, 110.0, 280.0)
    G_e_ann = reg_mean(e_ann_lp, CMIP_LAT, CMIP_LON, -60.0, 60.0, 0.0, 360.0)
    pc_e_gm = np.sum(
        np.nan_to_num(e_ann_lp[:, PAC_LAT_MASK, :][:, :, PAC_LON_MASK] - G_e_ann[:, None, None], 0.0)
        * eof_gm_ann["w_proj"][None, :, :],
        axis=(-2, -1),
    )
    P_e_lp = reg_mean(e_lp_2, CMIP_LAT, CMIP_LON, -60.0, 60.0, 110.0, 280.0)
    pc_e_pac = np.sum(
        np.nan_to_num(e_lp_2[:, PAC_LAT_MASK, :][:, :, PAC_LON_MASK] - P_e_lp[:, None, None], 0.0)
        * eof_gm_lp["w_proj"][None, :, :],
        axis=(-2, -1),
    )
    tpi_e_tr = float(trend_span(tpi_e_lp[WIN_79_22], YEARS_104[WIN_79_22], 44.0))
    obs_4["ERSSTv5"] = {
        "TPI_raw_C": tpi_e_tr,
        "TPI_raw_norm": float(trend_span(ersst_lp_tpi[WIN_79_22], YEARS_104[WIN_79_22], 44.0) / ersst_tpi_sd),
        "TPI_dtlin": float(trend_span(tpi_e_dt[WIN_79_22], YEARS_104[WIN_79_22], 44.0) / np.std(tpi_e_dt, ddof=1)),
        "EOF_obs_pacsub": round(float(trend_span(pc_e_pac[WIN_79_22], YEARS_104[WIN_79_22], 44.0)), 2),
        "EOF_obs_gmsub": float(trend_span(pc_e_gm[WIN_79_22], YEARS_104[WIN_79_22], 44.0)),
        "SO_pac": float(trend_span(so_e[WIN_79_22], YEARS_104[WIN_79_22], 44.0)),
    }

    # 2) HadISST1 (from Zenodo annual mean; mask sea-ice flags < -5 C and require all-104-yr valid cells for SO)
    had_path = find_file(data_dir, "HadISST_sst_annual_mean_1870-2024.nc", ("lw26_data/extracted", "obs"))
    if had_path is not None:
        with nc.Dataset(had_path) as dh:
            hlt = np.asarray(dh.variables["latitude"][:], dtype=np.float64)
            hln = np.asarray(dh.variables["longitude"][:], dtype=np.float64)
            hy = np.asarray(dh.variables["year"][:], dtype=int)
            hsst = np.ma.filled(dh.variables["sst"][(hy >= 1920) & (hy <= 2023)], np.nan).astype(np.float64)
        hsst = np.where(hsst < -5.0, np.nan, hsst)
        clim = (YEARS_104 >= 1981) & (YEARS_104 <= 2010)
        hanom = hsst - nanmean_safe(hsst[clim], axis=0, keepdims=True)
        h2 = regrid_2x2_batch(hanom, hlt, hln, nan_safe=True, min_weight=0.5)
        h2_all = np.where(np.all(np.isfinite(h2), axis=0)[None, :, :], h2, np.nan)
        tpi_h, _, _, _ = compute_tpi(h2, CMIP_LAT, CMIP_LON)
        tpi_h_lp = lowpass_10y(tpi_h)
        tpi_h_dt = lin_detrend_axis(tpi_h_lp, YEARS_104, axis=0)
        so_h_lp = lowpass_10y(reg_mean(h2_all, CMIP_LAT, CMIP_LON, -75.0, -45.0, 110.0, 280.0))
        G_h = reg_mean(h2_all, CMIP_LAT, CMIP_LON, -60.0, 60.0, 0.0, 360.0)
        pc_h_gm = lowpass_10y(
            np.sum(
                np.nan_to_num(h2_all[:, PAC_LAT_MASK, :][:, :, PAC_LON_MASK] - G_h[:, None, None], 0.0)
                * eof_gm_ann["w_proj"][None, :, :],
                axis=(-2, -1),
            )
        )
        tr_h = float(trend_span(tpi_h_lp[WIN_79_22], YEARS_104[WIN_79_22], 44.0))
        proj_h = float(trend_span(pc_h_gm[WIN_79_22], YEARS_104[WIN_79_22], 44.0))
        obs_4["HadISST1"] = {
            "TPI_raw_C": tr_h,
            "TPI_raw_norm": float(tr_h / np.std(tpi_h_lp, ddof=1)),
            "TPI_dtlin": float(trend_span(tpi_h_dt[WIN_79_22], YEARS_104[WIN_79_22], 44.0) / np.std(tpi_h_dt, ddof=1)),
            # Note: HadISST1 & COBE-SST2 store global-mean-subtracted ObsProj identically in both fields (diff vs pacsub <= 0.02 sigma)
            "EOF_obs_pacsub": proj_h,
            "EOF_obs_gmsub": proj_h,
            "SO_pac": float(trend_span(so_h_lp[WIN_79_22], YEARS_104[WIN_79_22], 44.0)),
        }

    # 3) COBE-SST2 (from Zenodo annual mean)
    cobe_path = find_file(data_dir, "noaa_cobesst2_sst_annual_mean_1850-2024.nc", ("lw26_data/extracted", "obs"))
    if cobe_path is not None:
        with nc.Dataset(cobe_path) as dc:
            clt = np.asarray(dc.variables["lat"][:], dtype=np.float64)
            cln = np.asarray(dc.variables["lon"][:], dtype=np.float64)
            cy = np.asarray(dc.variables["year"][:], dtype=int)
            csst = np.ma.filled(dc.variables["sst"][(cy >= 1920) & (cy <= 2023)], np.nan).astype(np.float64)
        clim = (YEARS_104 >= 1981) & (YEARS_104 <= 2010)
        canom = csst - nanmean_safe(csst[clim], axis=0, keepdims=True)
        c2 = regrid_2x2_batch(canom, clt, cln, nan_safe=True, min_weight=0.5)
        tpi_c, _, _, _ = compute_tpi(c2, CMIP_LAT, CMIP_LON)
        tpi_c_lp = lowpass_10y(tpi_c)
        tpi_c_dt = lin_detrend_axis(tpi_c_lp, YEARS_104, axis=0)
        so_c_lp = lowpass_10y(reg_mean(c2, CMIP_LAT, CMIP_LON, -75.0, -45.0, 110.0, 280.0))
        G_c = reg_mean(c2, CMIP_LAT, CMIP_LON, -60.0, 60.0, 0.0, 360.0)
        pc_c_gm = lowpass_10y(
            np.sum(
                np.nan_to_num(c2[:, PAC_LAT_MASK, :][:, :, PAC_LON_MASK] - G_c[:, None, None], 0.0)
                * eof_gm_ann["w_proj"][None, :, :],
                axis=(-2, -1),
            )
        )
        tr_c = float(trend_span(tpi_c_lp[WIN_79_22], YEARS_104[WIN_79_22], 44.0))
        proj_c = float(trend_span(pc_c_gm[WIN_79_22], YEARS_104[WIN_79_22], 44.0))
        obs_4["COBE-SST2"] = {
            "TPI_raw_C": tr_c,
            "TPI_raw_norm": float(tr_c / np.std(tpi_c_lp, ddof=1)),
            "TPI_dtlin": float(trend_span(tpi_c_dt[WIN_79_22], YEARS_104[WIN_79_22], 44.0) / np.std(tpi_c_dt, ddof=1)),
            "EOF_obs_pacsub": proj_c,
            "EOF_obs_gmsub": proj_c,
            "SO_pac": float(trend_span(so_c_lp[WIN_79_22], YEARS_104[WIN_79_22], 44.0)),
        }

    # 4) Kaplan Extended SST v3 (Columbia IRIDL monthly archive, unweighted monthly-to-annual mean)
    kap_path = find_file(data_dir, "kaplan_v3.nc", ("obs",))
    if kap_path is not None:
        with nc.Dataset(kap_path) as dk:
            klt = np.asarray(dk.variables["Y"][:], dtype=np.float64)
            kln = np.asarray(dk.variables["X"][:], dtype=np.float64)
            Tk = np.asarray(dk.variables["T"][:], dtype=np.float64)
            ky = 1960 + np.floor(Tk / 12.0).astype(int)
            kssta = np.ma.filled(dk.variables["ssta"][:], np.nan).astype(np.float64)
        kann = np.empty((len(YEARS_104), len(klt), len(kln)), dtype=np.float64)
        for i, y in enumerate(YEARS_104):
            kann[i] = nanmean_safe(kssta[ky == y], axis=0)
        clim = (YEARS_104 >= 1981) & (YEARS_104 <= 2010)
        kanom = kann - nanmean_safe(kann[clim], axis=0, keepdims=True)
        k2 = regrid_2x2_batch(kanom, klt, kln, nan_safe=True, min_weight=0.5)
        tpi_k, _, _, _ = compute_tpi(k2, CMIP_LAT, CMIP_LON)
        tpi_k_lp = lowpass_10y(tpi_k)
        tpi_k_dt = lin_detrend_axis(tpi_k_lp, YEARS_104, axis=0)
        so_k_lp = lowpass_10y(reg_mean(k2, CMIP_LAT, CMIP_LON, -75.0, -45.0, 110.0, 280.0))
        P_k = reg_mean(k2, CMIP_LAT, CMIP_LON, -60.0, 60.0, 110.0, 280.0)
        G_k = reg_mean(k2, CMIP_LAT, CMIP_LON, -60.0, 60.0, 0.0, 360.0)
        pc_k_p = lowpass_10y(
            np.sum(np.nan_to_num(k2[:, PAC_LAT_MASK, :][:, :, PAC_LON_MASK] - P_k[:, None, None], 0.0) * eof_gm_lp["w_proj"][None], axis=(-2, -1))
        )
        pc_k_g = lowpass_10y(
            np.sum(np.nan_to_num(k2[:, PAC_LAT_MASK, :][:, :, PAC_LON_MASK] - G_k[:, None, None], 0.0) * eof_gm_lp["w_proj"][None], axis=(-2, -1))
        )
        tr_k = float(trend_span(tpi_k_lp[WIN_79_22], YEARS_104[WIN_79_22], 44.0))
        obs_4["Kaplan-v3"] = {
            "TPI_raw_C": tr_k,
            "TPI_raw_norm": float(tr_k / np.std(tpi_k_lp, ddof=1)),
            "TPI_dtlin": float(trend_span(tpi_k_dt[WIN_79_22], YEARS_104[WIN_79_22], 44.0) / np.std(tpi_k_dt, ddof=1)),
            "EOF_obs_pacsub": float(trend_span(pc_k_p[WIN_79_22], YEARS_104[WIN_79_22], 44.0)),
            "EOF_obs_gmsub": float(trend_span(pc_k_g[WIN_79_22], YEARS_104[WIN_79_22], 44.0)),
            "SO_pac": float(trend_span(so_k_lp[WIN_79_22], YEARS_104[WIN_79_22], 44.0)),
        }

    obs_dict["obs_4"] = obs_4

    # 5) Extended ERSSTv5 1854-2025 monthly archive (filtered over full 1854-2025 span)
    ext_path = find_file(data_dir, "ersstv5_sst_mnmean.nc", ("obs",))
    if ext_path is not None:
        with nc.Dataset(ext_path) as de:
            lt = np.asarray(de.variables["lat"][:], dtype=np.float64)
            ln = np.asarray(de.variables["lon"][:], dtype=np.float64)
            tvar = de.variables["time"]
            dates = nc.num2date(tvar[:], tvar.units)
            ey = np.array([d.year for d in dates])
            em = np.array([d.month for d in dates])
            sst = np.ma.filled(de.variables["sst"][:], np.nan).astype(np.float64)
            sst[sst < -100.0] = np.nan
        yrs_ext = np.arange(1854, 2026, dtype=int)
        ann = np.empty((len(yrs_ext), len(lt), len(ln)), dtype=np.float64)
        for i, y in enumerate(yrs_ext):
            idx = ey == y
            w = MONTH_DAYS_STD[em[idx] - 1][:, None, None]
            ann[i] = np.sum(sst[idx] * w, axis=0) / np.sum(w)
        a2 = regrid_2x2_batch(ann, lt, ln, nan_safe=False)
        anom = a2 - a2[(yrs_ext >= 1981) & (yrs_ext <= 2010)].mean(axis=0, keepdims=True)
        tpi_ext, _, _, _ = compute_tpi(anom, CMIP_LAT, CMIP_LON)
        tpi_ext_lp = lowpass_10y(tpi_ext)
        sd_ext = float(np.std(tpi_ext_lp[(yrs_ext >= 1920) & (yrs_ext <= 2023)], ddof=1))
        ext_trends = {}
        for y1 in (2020, 2022, 2023, 2024, 2025):
            w_m = (yrs_ext >= 1979) & (yrs_ext <= y1)
            tr_c = float(trend_span(tpi_ext_lp[w_m], yrs_ext[w_m], float(y1 - 1979 + 1)))
            ext_trends[f"1979-{y1}"] = {"C": round(tr_c, 3), "sig": round(tr_c / sd_ext, 2)}
        obs_dict["ersst_ext_tpi_trends"] = ext_trends

    return obs_dict, eofs


# ---------------------------------------------------------------------------
# 2. 10 CMIP5/CMIP6 Large Ensembles (481 Realizations)
# ---------------------------------------------------------------------------
def build_le10_model(
    model: str,
    nc_path: str,
    eofs: dict,
    save_eof_dict: dict | None = None,
) -> tuple[dict, float, dict]:
    """
    Build all 11 per-member 1979-2022 IPO trends, model EOF patterns, ensemble-mean series,
    remote forced trends, internal slopes, ANOVA fractions, and algebraic closure diagnostics
    for one CMIP large ensemble.
    Also returns (model_dict, internal_so_sd, unified_obs_eof_sensitivity).
    """
    nc = _get_nc()
    with nc.Dataset(nc_path) as ds:
        lat = np.asarray(ds.variables["lat"][:], dtype=np.float64)
        lon = np.asarray(ds.variables["lon"][:], dtype=np.float64)
        yrs = np.asarray(ds.variables["year"][:], dtype=int)
        lp = np.ma.filled(ds.variables["sst_anomaly_lp10y"][:], np.nan).astype(np.float64)
        lp_dt = np.ma.filled(ds.variables["sst_anomaly_lp10y_dt1920_2023"][:], np.nan).astype(np.float64)

    N, T = lp.shape[:2]
    assert np.array_equal(yrs, YEARS_104)
    wm = WIN_79_22
    lp_pac = lp[:, :, PAC_LAT_MASK, :][:, :, :, PAC_LON_MASK]
    dt_pac = lp_dt[:, :, PAC_LAT_MASK, :][:, :, :, PAC_LON_MASK]

    # --- A. Henley Tripole Index family ---
    tpi, _, _, _ = compute_tpi(lp, lat, lon)
    sd_tot = float(np.std(tpi, ddof=1))
    tpi_em = tpi.mean(axis=0)
    tpi_int = tpi - tpi_em[None, :]
    sd_int = float(np.std(tpi_int, ddof=1))
    tpi_dt = lin_detrend_axis(tpi, yrs, axis=1)
    sd_dt = float(np.std(tpi_dt, ddof=1))

    tr_tpi_c = trend_span(tpi[:, wm], yrs[wm], 44.0)
    tr_tpi_norm = tr_tpi_c / sd_tot
    tr_tpi_intsd = tr_tpi_c / sd_int
    tr_tpi_dtlin = trend_span(tpi_dt[:, wm], yrs[wm], 44.0) / sd_dt
    anova_tpi = float(np.var(tpi_em, ddof=1) / np.var(tpi, ddof=1) * 100.0)

    # --- B. Remote forced indices & internal slopes ---
    G = reg_mean(lp, lat, lon, -60.0, 60.0, 0.0, 360.0)
    Pmean = reg_mean(lp, lat, lon, -60.0, 60.0, 110.0, 280.0)
    so_pac = reg_mean(lp, lat, lon, -75.0, -45.0, 110.0, 280.0)
    so_circ = reg_mean(lp, lat, lon, -75.0, -45.0, 0.0, 360.0)
    amv_rel = reg_mean(lp, lat, lon, 0.0, 70.0, 280.0, 360.0) - G
    io_rel = reg_mean(lp, lat, lon, -20.0, 20.0, 40.0, 110.0) - G
    nh_sh = reg_mean(lp, lat, lon, 0.0, 60.0, 0.0, 360.0) - reg_mean(lp, lat, lon, -60.0, 0.0, 0.0, 360.0)
    dsstx = reg_mean(lp, lat, lon, -5.0, 5.0, 110.0, 180.0) - reg_mean(lp, lat, lon, -5.0, 5.0, 180.0, 280.0)

    remote_forced = {
        "so_pac_raw_C": round(float(trend_span(so_pac.mean(axis=0)[wm], yrs[wm], 44.0)), 4),
        "so_pac_rel_C": round(float(trend_span((so_pac - G).mean(axis=0)[wm], yrs[wm], 44.0)), 4),
        "so_circ_raw_C": round(float(trend_span(so_circ.mean(axis=0)[wm], yrs[wm], 44.0)), 4),
        "amv_rel_C": round(float(trend_span(amv_rel.mean(axis=0)[wm], yrs[wm], 44.0)), 4),
        "io_rel_C": round(float(trend_span(io_rel.mean(axis=0)[wm], yrs[wm], 44.0)), 4),
        "gmsst_C": round(float(trend_span(G.mean(axis=0)[wm], yrs[wm], 44.0)), 4),
        "nh_minus_sh_C": round(float(trend_span(nh_sh.mean(axis=0)[wm], yrs[wm], 44.0)), 4),
        "dsstx_C": round(float(trend_span(dsstx.mean(axis=0)[wm], yrs[wm], 44.0)), 4),
    }

    # --- C. EOF_LW26_lin (Lin & Watanabe 2026 concatenated locally linearly detrended Pacific EOF) ---
    e0_lw, pcs_lw, _, vf_lw, _ = weighted_eof_svd(dt_pac.reshape(N * T, len(PAC_LAT), len(PAC_LON)), PAC_LAT, neofs=2)
    # Select IPO-like mode among EOF1/EOF2 by |r(PC_k, TPI_dt)| (matches Lin & Watanabe 2026 mode assignment)
    m_lw = int(np.argmax([abs(float(np.corrcoef(pcs_lw[:, k], tpi_dt.ravel())[0, 1])) for k in range(2)]))
    pc_lw = pcs_lw[:, m_lw].reshape(N, T)
    v_lw = e0_lw[m_lw].copy()
    if np.corrcoef(pc_lw.ravel(), tpi_dt.ravel())[0, 1] < 0.0:
        pc_lw = -pc_lw
        v_lw = -v_lw
    tr_lw = trend_span(pc_lw[:, wm], yrs[wm], 44.0)
    anova_lw = float(np.var(pc_lw.mean(axis=0), ddof=1) / np.var(pc_lw, ddof=1) * 100.0)
    so_pac_dt = lin_detrend_axis(so_pac.mean(axis=0), yrs, axis=0)
    r_so_lw = float(np.corrcoef(so_pac_dt, pc_lw.mean(axis=0))[0, 1])

    # --- D. EOF_GMSST (per-member gridpoint OLS regression onto 60S-60N GMSST + concatenated EOF) ---
    da_c = lp_pac - lp_pac.mean(axis=1, keepdims=True)
    G_c = G - G.mean(axis=1, keepdims=True)
    beta_g = np.mean(da_c * G_c[:, :, None, None], axis=1) / np.mean(G_c ** 2, axis=1)[:, None, None]
    pac_gm = da_c - beta_g[:, None, :, :] * G_c[:, :, None, None]
    e0_gm, pcs_gm, _, vf_gm, _ = weighted_eof_svd(pac_gm.reshape(N * T, len(PAC_LAT), len(PAC_LON)), PAC_LAT, neofs=2)
    m_gm = int(np.argmax([abs(float(np.corrcoef(pcs_gm[:, k], tpi.ravel())[0, 1])) for k in range(2)]))
    pc_gm = pcs_gm[:, m_gm].reshape(N, T)
    v_gm = e0_gm[m_gm].copy()
    if np.corrcoef(pc_gm.ravel(), tpi.ravel())[0, 1] < 0.0:
        pc_gm = -pc_gm
        v_gm = -v_gm
    tr_gm = trend_span(pc_gm[:, wm], yrs[wm], 44.0)
    anova_gm = float(np.var(pc_gm.mean(axis=0), ddof=1) / np.var(pc_gm, ddof=1) * 100.0)

    # --- E. Purely internal model EOF1 (EOF_int_gmsub & EOF_int_dtlin) ---
    pac_int = lp_pac - lp_pac.mean(axis=0, keepdims=True)
    e0_int, pcs_int, eig_int, vf_int, w2d_int = weighted_eof_svd(
        pac_int.reshape(N * T, len(PAC_LAT), len(PAC_LON)), PAC_LAT, neofs=2
    )
    m_int = int(np.argmax([abs(float(np.corrcoef(pcs_int[:, k], tpi_int.ravel())[0, 1])) for k in range(2)]))
    v_int = e0_int[m_int].copy()
    if np.corrcoef(pcs_int[:, m_int], tpi_int.ravel())[0, 1] < 0.0:
        v_int = -v_int
    w_proj_int = (w2d_int * v_int) / np.sqrt(eig_int[m_int])
    pc_int_gm = np.sum(np.nan_to_num(lp_pac - G[:, :, None, None], 0.0) * w_proj_int[None, None, :, :], axis=(-2, -1))
    pc_int_dt = np.sum(np.nan_to_num(dt_pac, 0.0) * w_proj_int[None, None, :, :], axis=(-2, -1))
    tr_int_gm = trend_span(pc_int_gm[:, wm], yrs[wm], 44.0)
    tr_int_dt = trend_span(pc_int_dt[:, wm], yrs[wm], 44.0)

    # --- F. Fixed observed ERSSTv5 EOF1 projections ---
    w_gm_lp = eofs["gm_lp"]["w_proj"]
    w_lin_lp = eofs["lin_lp"]["w_proj"]
    w_gm_ann = eofs["gm_ann"]["w_proj"]
    w_lin_ann = eofs["lin_ann"]["w_proj"]

    # Primary EOF_obs_pacsub (using Zenodo pre-filtered ersst_lowpass EOF1)
    pc_obs_pac = np.sum(np.nan_to_num(lp_pac - Pmean[:, :, None, None], 0.0) * w_gm_lp[None, None, :, :], axis=(-2, -1))
    tr_obs_pac = trend_span(pc_obs_pac[:, wm], yrs[wm], 44.0)

    # EOF_obs_gmsub & EOF_obs_dtlin matching verify.py (using 1920-2023 LP ersst_annual EOF1)
    pc_obs_gm_ann = np.sum(np.nan_to_num(lp_pac - G[:, :, None, None], 0.0) * w_gm_ann[None, None, :, :], axis=(-2, -1))
    pc_obs_dt_ann = np.sum(np.nan_to_num(dt_pac, 0.0) * w_lin_ann[None, None, :, :], axis=(-2, -1))
    tr_obs_gm = trend_span(pc_obs_gm_ann[:, wm], yrs[wm], 44.0)
    tr_obs_dt = trend_span(pc_obs_dt_ann[:, wm], yrs[wm], 44.0)

    # Unified-filter sensitivity (projecting gmsub & dtlin onto the same ersst_lowpass EOF1)
    pc_obs_gm_lp = np.sum(np.nan_to_num(lp_pac - G[:, :, None, None], 0.0) * w_gm_lp[None, None, :, :], axis=(-2, -1))
    pc_obs_dt_lp_wlin = np.sum(np.nan_to_num(dt_pac, 0.0) * w_lin_lp[None, None, :, :], axis=(-2, -1))
    pc_obs_dt_lp_wgm = np.sum(np.nan_to_num(dt_pac, 0.0) * w_gm_lp[None, None, :, :], axis=(-2, -1))

    # --- G. Internal regression slopes across realizations ---
    tr_so = trend_span(so_pac[:, wm], yrs[wm], 44.0)
    tr_amv = trend_span(amv_rel[:, wm], yrs[wm], 44.0)
    sd_so_int = float(np.std(tr_so, ddof=1))
    internal_slopes = {
        "tpi_norm_vs_sopac": round(float(np.cov(tr_so, tr_tpi_norm, ddof=1)[0, 1] / np.var(tr_so, ddof=1)), 4),
        "tpi_C_vs_sopac": round(float(np.cov(tr_so, tr_tpi_c, ddof=1)[0, 1] / np.var(tr_so, ddof=1)), 4),
        # Stored proj_obs_vs_sopac uses EOF_obs_gmsub (matching verify.py; using EOF_obs_pacsub shifts 10-LE mean by -0.030 s/K)
        "proj_obs_vs_sopac": round(float(np.cov(tr_so, tr_obs_gm, ddof=1)[0, 1] / np.var(tr_so, ddof=1)), 4),
        "r_tpi_vs_sopac": round(float(np.corrcoef(tr_so, tr_tpi_norm)[0, 1]), 4),
        "tpi_norm_vs_amv_rel": round(float(np.cov(tr_amv, tr_tpi_norm, ddof=1)[0, 1] / np.var(tr_amv, ddof=1)), 4),
        "r_tpi_vs_amv_rel": round(float(np.corrcoef(tr_amv, tr_tpi_norm)[0, 1]), 4),
    }

    # --- H. Exact algebraic leakage & closure decomposition ---
    alpha_gm = eofs["gm_lp"]["alpha_unif"]
    G_em = G.mean(axis=0)
    P_em = Pmean.mean(axis=0)
    G_em_dt = lin_detrend_axis(G_em, yrs, axis=0)
    PminusG_em = P_em - G_em
    PminusG_em_dt = lin_detrend_axis(PminusG_em, yrs, axis=0)
    pc_pac_em_dt = lin_detrend_axis(pc_obs_pac.mean(axis=0), yrs, axis=0)

    tglob_dt_44 = float(trend_span(G_em_dt[wm], yrs[wm], 44.0))
    tpi_104_slope_44 = float(trend_span(tpi_em / sd_tot, yrs, 44.0))
    algebraic = {
        "obs_pacsub_44yr": round(float(tr_obs_pac.mean()), 4),
        "term_alpha_Tpac_minus_Tglob": round(float(alpha_gm * trend_span(PminusG_em[wm], yrs[wm], 44.0)), 4),
        "obs_gmsub_44yr": round(float(trend_span(pc_obs_gm_lp.mean(axis=0)[wm], yrs[wm], 44.0)), 4),
        "term_alpha_Tglob_dtlin": round(float(alpha_gm * tglob_dt_44), 4),
        "term_pacsub_dtlin": round(float(trend_span(pc_pac_em_dt[wm], yrs[wm], 44.0)), 4),
        "term_alpha_Tptg_dtlin": round(float(alpha_gm * trend_span(PminusG_em_dt[wm], yrs[wm], 44.0)), 4),
        "obs_dtlin_44yr": round(float(trend_span(pc_obs_dt_lp_wgm.mean(axis=0)[wm], yrs[wm], 44.0)), 4),
        "Tglob_dtlin_C_44yr": round(tglob_dt_44, 4),
        "tpi_104yr_slope_per_44yr": round(tpi_104_slope_44, 4),
    }

    if save_eof_dict is not None:
        save_eof_dict[f"le10_{model}_eof_lw26_lin"] = v_lw
        save_eof_dict[f"le10_{model}_eof_gmsst"] = v_gm
        save_eof_dict[f"le10_{model}_eof_internal"] = v_int
        save_eof_dict[f"le10_{model}_varfrac_lw26"] = vf_lw
        save_eof_dict[f"le10_{model}_varfrac_gmsst"] = vf_gm
        save_eof_dict[f"le10_{model}_varfrac_internal"] = vf_int

    mod_dict = {
        "gen": LE10_META[model]["gen"],
        "N": int(N),
        "eof_lin_ipo_mode": int(m_lw + 1),
        "tpi_raw_sd_tot": round(sd_tot, 4),
        "anova_lw26_forced_pct": round(anova_lw, 4),
        "anova_gmreg_forced_pct": round(anova_gm, 4),
        "anova_tpi_raw_forced_pct": round(anova_tpi, 4),
        "r_so_lw26_ensmean": round(r_so_lw, 4),
        "member_trends_44yr": {
            "TPI_raw_C": [round(float(x), 4) for x in tr_tpi_c],
            "TPI_raw_norm": [round(float(x), 4) for x in tr_tpi_norm],
            "TPI_raw_intsd": [round(float(x), 4) for x in tr_tpi_intsd],
            "TPI_dtlin": [round(float(x), 4) for x in tr_tpi_dtlin],
            "EOF_LW26_lin": [round(float(x), 4) for x in tr_lw],
            "EOF_GMSST": [round(float(x), 4) for x in tr_gm],
            "EOF_int_gmsub": [round(float(x), 4) for x in tr_int_gm],
            "EOF_int_dtlin": [round(float(x), 4) for x in tr_int_dt],
            "EOF_obs_gmsub": [round(float(x), 4) for x in tr_obs_gm],
            "EOF_obs_dtlin": [round(float(x), 4) for x in tr_obs_dt],
            "EOF_obs_pacsub": [round(float(x), 4) for x in tr_obs_pac],
        },
        "ensmean_tpi_C": [round(float(x), 4) for x in tpi_em],
        "ensmean_obs_gmsub": [round(float(x), 4) for x in pc_obs_gm_ann.mean(axis=0)],
        "remote_forced_44yr": remote_forced,
        "internal_slopes": internal_slopes,
        "algebraic": algebraic,
    }
    unified_sens = {
        "EOF_obs_gmsub_lp": float(trend_span(pc_obs_gm_lp[:, wm], yrs[wm], 44.0).mean()),
        "EOF_obs_gmsub_ann1920": float(tr_obs_gm.mean()),
        "EOF_obs_dtlin_lp": float(trend_span(pc_obs_dt_lp_wlin[:, wm], yrs[wm], 44.0).mean()),
        "EOF_obs_dtlin_ann1920": float(tr_obs_dt.mean()),
    }
    return mod_dict, sd_so_int, unified_sens


# ---------------------------------------------------------------------------
# 3. ETIN-MIP (9 Coupled GCMs) and Dong et al. (2026) CESM1-SOM (6 Runs)
# ---------------------------------------------------------------------------
def _extract_response_metrics(d2: np.ndarray, w_om: np.ndarray, obs_tpi_sd_om: float) -> dict:
    tpi_c, _, _, _ = compute_tpi(d2, CMIP_LAT, CMIP_LON)
    tpi_c = float(tpi_c)
    P = float(reg_mean(d2, CMIP_LAT, CMIP_LON, -60.0, 60.0, 110.0, 280.0))
    G = float(reg_mean(d2, CMIP_LAT, CMIP_LON, -60.0, 60.0, 0.0, 360.0))
    pac = d2[PAC_LAT_MASK, :][:, PAC_LON_MASK]
    proj_p = float(np.sum(np.nan_to_num(pac - P, 0.0) * w_om))
    proj_g = float(np.sum(np.nan_to_num(pac - G, 0.0) * w_om))
    dx = float(
        reg_mean(d2, CMIP_LAT, CMIP_LON, -5.0, 5.0, 110.0, 180.0)
        - reg_mean(d2, CMIP_LAT, CMIP_LON, -5.0, 5.0, 180.0, 280.0)
    )
    so_p = float(reg_mean(d2, CMIP_LAT, CMIP_LON, -75.0, -45.0, 110.0, 280.0))
    so_c = float(reg_mean(d2, CMIP_LAT, CMIP_LON, -75.0, -45.0, 0.0, 360.0))
    so45 = float(reg_mean(d2, CMIP_LAT, CMIP_LON, -65.0, -45.0, 0.0, 360.0))
    nh45 = float(reg_mean(d2, CMIP_LAT, CMIP_LON, 45.0, 65.0, 0.0, 360.0))
    return {
        "tpi_C": tpi_c,
        "tpi_obs_sigma": tpi_c / obs_tpi_sd_om,
        "proj_obs_pacsub_sigma": proj_p,
        "proj_obs_gmsub_sigma": proj_g,
        "dsstx_C": dx,
        "gmsst_C": G,
        "so_pac_C": so_p,
        "so_circ_C": so_c,
        "so_45_65_C": so45,
        "nh_45_65_C": nh45,
    }


def build_etinmip(data_dir: str, eofs: dict) -> dict:
    nc = _get_nc()
    ocean_mask = eofs["ocean_mask"]
    w_om = eofs["gm_om"]["w_proj"]
    obs_tpi_sd_om = eofs["obs_tpi_sd_om"]
    edir = os.path.join(data_dir, "etinmip")
    out = {}
    for mod in ETIN_MODELS:
        with nc.Dataset(os.path.join(edir, mod, "ctl", "ts.nc")) as ds_c:
            lk = "lat" if "lat" in ds_c.variables else "latitude"
            ok = "lon" if "lon" in ds_c.variables else "longitude"
            lt = np.asarray(ds_c.variables[lk][:], dtype=np.float64)
            ln = np.asarray(ds_c.variables[ok][:], dtype=np.float64)
            c_ts = np.ma.filled(ds_c.variables["ts"][:], np.nan).astype(np.float64)
            while c_ts.ndim > 2:
                c_ts = nanmean_safe(c_ts, axis=0)

        with nc.Dataset(os.path.join(edir, mod, "ctl", "pr.nc")) as ds_pr:
            plk = "lat" if "lat" in ds_pr.variables else "latitude"
            plt_a = np.asarray(ds_pr.variables[plk][:], dtype=np.float64)
            pr = np.ma.filled(ds_pr.variables["pr"][:], np.nan).astype(np.float64)
            while pr.ndim > 2:
                pr = nanmean_safe(pr, axis=0)
        pr_star = calc_pr_star(pr, plt_a)

        res_stoa = None
        res_ntoa = None
        for exp_k in ("stoa", "ntoa"):
            fp = os.path.join(edir, mod, exp_k, "ts.nc")
            if not os.path.exists(fp):
                continue
            with nc.Dataset(fp) as ds_p:
                p_ts = np.ma.filled(ds_p.variables["ts"][:], np.nan).astype(np.float64)
                while p_ts.ndim > 2:
                    p_ts = nanmean_safe(p_ts, axis=0)
            d2 = np.where(ocean_mask, regrid_2x2_batch((p_ts - c_ts)[None, :, :], lt, ln)[0], np.nan)
            rm = _extract_response_metrics(d2, w_om, obs_tpi_sd_om)
            if exp_k == "stoa":
                res_stoa = rm
            else:
                res_ntoa = rm

        out[mod] = {
            "pr_star_ctl": pr_star,
            "stoa_minus_ctl": res_stoa,
            "ntoa_minus_ctl": res_ntoa,
            "gamma_tpi_sig_per_K_sopac": res_stoa["tpi_obs_sigma"] / res_stoa["so_pac_C"],
            "gamma_tpi_C_per_K_sopac": res_stoa["tpi_C"] / res_stoa["so_pac_C"],
            "gamma_proj_pac_sig_per_K_sopac": res_stoa["proj_obs_pacsub_sigma"] / res_stoa["so_pac_C"],
            "gamma_proj_gm_sig_per_K_sopac": res_stoa["proj_obs_gmsub_sigma"] / res_stoa["so_pac_C"],
            "gamma_tpi_sig_per_K_socirc": res_stoa["tpi_obs_sigma"] / res_stoa["so_circ_C"],
        }
    return out


def build_dong2026(data_dir: str, eofs: dict) -> dict:
    nc = _get_nc()
    ocean_mask = eofs["ocean_mask"]
    w_om = eofs["gm_om"]["w_proj"]
    obs_tpi_sd_om = eofs["obs_tpi_sd_om"]
    out = {}
    for tag in ("base", "cloud-adjust", "flux-adjust"):
        fc = find_file(data_dir, f"CESM1-SOM.{tag}.control.nc", ("dong2026",))
        fp = find_file(data_dir, f"CESM1-SOM.{tag}.SEP-cooling.nc", ("dong2026",))
        if fc is None or fp is None:
            raise FileNotFoundError(f"Missing Dong et al. (2026) CESM1-SOM files for {tag}")
        with nc.Dataset(fc) as ds_c, nc.Dataset(fp) as ds_p:
            lt = np.asarray(ds_c.variables["lat"][:], dtype=np.float64)
            ln = np.asarray(ds_c.variables["lon"][:], dtype=np.float64)
            sc = np.ma.filled(ds_c.variables["SST"][:], np.nan).astype(np.float64)
            sp = np.ma.filled(ds_p.variables["SST"][:], np.nan).astype(np.float64)
            pr = np.ma.filled(ds_c.variables["PRECC"][:], 0.0).astype(np.float64) + np.ma.filled(
                ds_c.variables["PRECL"][:], 0.0
            ).astype(np.float64)

        pr_star = calc_pr_star(pr, lt)
        d2 = np.where(ocean_mask, regrid_2x2_batch((sp - sc)[None, :, :], lt, ln)[0], np.nan)
        rm = _extract_response_metrics(d2, w_om, obs_tpi_sd_om)
        sep_box = float(reg_mean(d2, CMIP_LAT, CMIP_LON, -55.0, -35.0, 220.0, 280.0))
        out[tag] = {
            "pr_star_ctl": pr_star,
            "response": rm,
            "sep_box_C": sep_box,
            "gamma_tpi_sig_per_K_sopac": rm["tpi_obs_sigma"] / rm["so_pac_C"],
            "gamma_proj_sig_per_K_sopac": rm["proj_obs_pacsub_sigma"] / rm["so_pac_C"],
            "gamma_tpi_sig_per_K_sepbox": rm["tpi_obs_sigma"] / sep_box,
        }
    return out


# ---------------------------------------------------------------------------
# 4. CMIP6 DAMIP (222 + 33 = 255 Realizations) & Historical ts-vs-SST Validation
# ---------------------------------------------------------------------------
def load_cmip_ts_annual_2x2(files: list[str], y0: int, y1: int) -> tuple[np.ndarray, np.ndarray]:
    """Read monthly CMIP6 Amon/ts across 1+ files, day-weight to annual means, regrid to 2x2."""
    nc = _get_nc()
    year_num: dict[int, np.ndarray] = {}
    year_den: dict[int, float] = {}
    lat_ref = lon_ref = None
    for fp in sorted(files):
        with nc.Dataset(fp) as ds:
            lat = np.asarray(ds.variables["lat"][:], dtype=np.float64)
            lon = np.asarray(ds.variables["lon"][:], dtype=np.float64)
            if lat_ref is None:
                lat_ref, lon_ref = lat, lon
            tvar = ds.variables["time"]
            dates = nc.num2date(tvar[:], tvar.units, getattr(tvar, "calendar", "standard"))
            yrs_m = np.array([d.year for d in dates])
            mos_m = np.array([d.month for d in dates])
            sel = np.where((yrs_m >= y0) & (yrs_m <= y1))[0]
            if len(sel) == 0:
                continue
            i0, i1 = int(sel[0]), int(sel[-1]) + 1
            ts_sl = np.ma.filled(ds.variables["ts"][i0:i1], np.nan).astype(np.float64)
        for k_idx in range(i0, i1):
            y = int(yrs_m[k_idx])
            if y < y0 or y > y1:
                continue
            w = float(MONTH_DAYS_STD[mos_m[k_idx] - 1])
            fld = ts_sl[k_idx - i0]
            if y not in year_num:
                year_num[y] = w * fld
                year_den[y] = w
            else:
                year_num[y] += w * fld
                year_den[y] += w
    yrs_out = np.arange(y0, y1 + 1, dtype=int)
    ann = np.empty((len(yrs_out), len(lat_ref), len(lon_ref)), dtype=np.float64)
    for i, y in enumerate(yrs_out):
        ann[i] = year_num[int(y)] / year_den[int(y)]
    return regrid_2x2_batch(ann, lat_ref, lon_ref, nan_safe=False), yrs_out


def build_damip_member(
    data_dir: str,
    model: str,
    exp: str,
    mid: str,
    y0: int,
    y1: int,
    ocean_mask: np.ndarray,
    w_om: np.ndarray,
    include_lobes: bool = True,
) -> dict:
    h_files = sorted(glob.glob(os.path.join(data_dir, "damip", model, exp, f"*_{mid}_*.nc")))
    if not h_files:
        raise FileNotFoundError(f"Missing DAMIP files for {model} {exp} {mid}")
    ssp_exp = "ssp245-GHG" if exp == "hist-GHG" else ("ssp245-aer" if exp == "hist-aer" else None)
    s_files = (
        sorted(glob.glob(os.path.join(data_dir, "damip", model, ssp_exp, f"*_{mid}_*.nc")))
        if (y1 > 2020 and ssp_exp)
        else []
    )
    yr_ends = []
    for fp in h_files:
        mt = re.search(r"(\d{4})\d{2}-(\d{4})\d{2}\.nc$", fp)
        if mt is None:
            raise ValueError(f"Cannot parse YYYYMM-YYYYMM span from DAMIP filename: {fp}")
        yr_ends.append(int(mt.group(2)))
    h_yr_max = max(yr_ends)
    if s_files:
        sp = min(2020, h_yr_max)
        a_h, _ = load_cmip_ts_annual_2x2(h_files, y0, sp)
        a_s, _ = load_cmip_ts_annual_2x2(s_files, sp + 1, y1)
        a2 = np.concatenate([a_h, a_s], axis=0)
        yrs_i = np.arange(y0, y1 + 1, dtype=int)
    else:
        a2, yrs_i = load_cmip_ts_annual_2x2(h_files, y0, y1)

    clim = (yrs_i >= 1981) & (yrs_i <= 2010)
    anom = np.where(ocean_mask[None, :, :], a2 - a2[clim].mean(axis=0, keepdims=True), np.nan)
    tpi, r1, r2, r3 = compute_tpi(anom, CMIP_LAT, CMIP_LON)
    P = reg_mean(anom, CMIP_LAT, CMIP_LON, -60.0, 60.0, 110.0, 280.0)
    proj = np.sum(
        np.nan_to_num(anom[:, PAC_LAT_MASK, :][:, :, PAC_LON_MASK] - P[:, None, None], 0.0) * w_om[None, :, :],
        axis=(-2, -1),
    )
    so = reg_mean(anom, CMIP_LAT, CMIP_LON, -75.0, -45.0, 110.0, 280.0)
    dx = reg_mean(anom, CMIP_LAT, CMIP_LON, -5.0, 5.0, 110.0, 180.0) - reg_mean(
        anom, CMIP_LAT, CMIP_LON, -5.0, 5.0, 180.0, 280.0
    )
    rec = {
        "id": mid,
        "y0": int(y0),
        "y1": int(y1),
        "tpi": [round(float(x), 4) for x in tpi],
        "proj_pac": [round(float(x), 4) for x in proj],
    }
    if include_lobes:
        rec["r1"] = [round(float(x), 4) for x in r1]
        rec["r2"] = [round(float(x), 4) for x in r2]
        rec["r3"] = [round(float(x), 4) for x in r3]
    rec["so_pac"] = [round(float(x), 4) for x in so]
    rec["dsstx"] = [round(float(x), 4) for x in dx]
    return rec


def build_damip(data_dir: str, eofs: dict) -> dict:
    ocean_mask = eofs["ocean_mask"]
    w_om = eofs["gm_om"]["w_proj"]
    out = {}
    for model, exps in DAMIP_SPEC.items():
        t0 = time.time()
        m_exps = {}
        cnt = 0
        for exp, mlist in exps.items():
            m_exps[exp] = [
                build_damip_member(data_dir, model, exp, mid, 1920, y1, ocean_mask, w_om, include_lobes=True)
                for mid, y1 in mlist
            ]
            cnt += len(mlist)
        out[model] = {"pf": DAMIP_PF[model], "exps": m_exps}
        print(f"  [damip] {model:16s} ({cnt:2d} realizations) built in {time.time() - t0:.1f}s")
    return out


def build_strato3(data_dir: str, eofs: dict) -> dict:
    ocean_mask = eofs["ocean_mask"]
    w_om = eofs["gm_om"]["w_proj"]
    out = {}
    for model, (pf, mlist) in STRATO3_SPEC.items():
        t0 = time.time()
        mems = [
            build_damip_member(data_dir, model, "hist-stratO3", mid, 1920, y1, ocean_mask, w_om, include_lobes=False)
            for mid, y1 in mlist
        ]
        out[model] = {"pf": pf, "members": mems}
        print(f"  [stratO3] {model:14s} ({len(mems):2d} realizations) built in {time.time() - t0:.1f}s")
    return out


def build_ts_vs_sst_val(data_dir: str, eofs: dict) -> dict:
    nc = _get_nc()
    ocean_mask = eofs["ocean_mask"]
    out = {}
    for model, best_m in [("CanESM5", 20), ("IPSL-CM6A-LR", 0)]:
        h_files = sorted(glob.glob(os.path.join(data_dir, "damip_val", f"ts_Amon_{model}_historical_r1i1p1f1_*.nc")))
        z_path = find_file(data_dir, f"{model}_SST_preprocessed_1920-2023.nc", ("lw26_data/extracted",))
        if not h_files or z_path is None:
            continue
        a2, yrs_v = load_cmip_ts_annual_2x2(h_files, 1920, 2014)
        clim = (yrs_v >= 1981) & (yrs_v <= 2010)
        anom = np.where(ocean_mask[None, :, :], a2 - a2[clim].mean(axis=0, keepdims=True), np.nan)
        tpi_ts, _, _, _ = compute_tpi(anom, CMIP_LAT, CMIP_LON)

        with nc.Dataset(z_path) as dz:
            sst_a = np.ma.filled(dz.variables["sst_anomaly"][best_m, :95], np.nan).astype(np.float64)
        tpi_sst, _, _, _ = compute_tpi(sst_a, CMIP_LAT, CMIP_LON)
        out[model] = {
            "best_match_member": best_m,
            "annual_tpi_r": float(np.corrcoef(tpi_ts, tpi_sst)[0, 1]),
            "annual_tpi_rmse_K": float(np.sqrt(np.mean((tpi_ts - tpi_sst) ** 2))),
        }
    return out


# ---------------------------------------------------------------------------
# 5. Parity Verification Against verify.py
# ---------------------------------------------------------------------------
def load_verify_embedded(verify_path: str) -> dict:
    spec = importlib.util.spec_from_file_location("pc3265_verify_ref", verify_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.load_data()


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_against_embedded(rebuilt: dict, verify_path: str, data_dir: str | None = None) -> None:
    ref = load_verify_embedded(verify_path)
    print(f"\n=== PARITY VERIFICATION AGAINST {os.path.basename(verify_path)} ===")

    # 0. Provenance SHA-256 verification for all locally present source archives
    if data_dir is not None and "provenance" in ref:
        checked = 0
        for grp in ("sha256_zenodo_and_obs", "sha256_dong2026_cesm1_som"):
            for fn, expected in ref["provenance"].get(grp, {}).items():
                fp = find_file(data_dir, fn, ("lw26_data/extracted", "obs", "dong2026"))
                if fp is None:
                    continue
                got = _sha256_file(fp)
                assert got == expected, f"SHA-256 mismatch for {fn}: got {got}, expected {expected}"
                checked += 1
        if checked > 0:
            print(f"  [PASS] Source archive SHA-256 provenance: {checked} local file(s) matched bit-for-bit")

    # 1. Obs scalars, series, and 4 obs products
    if "obs" in rebuilt:
        ro, to = rebuilt["obs"], ref["obs"]
        for k in ("ersst_tpi_sd_C", "alpha_unif_obs_gm", "spatial_mean_obs_gm", "alpha_unif_obs_lin", "spatial_mean_obs_lin"):
            if k in ro:
                d = abs(ro[k] - to[k])
                assert d <= 1e-4, f"obs.{k} mismatch: {ro[k]} vs {to[k]}"
        d_ts = float(np.max(np.abs(np.array(ro["ersst_lp_tpi_1920_2023"]) - np.array(to["ersst_lp_tpi_1920_2023"]))))
        assert d_ts <= 1e-4, f"obs.ersst_lp_tpi_1920_2023 max_err={d_ts}"
        print(f"  [PASS] obs scalars & ERSSTv5 1920-2023 LP series: max_err = {d_ts:.6f}")
        if "so_int_sd_pooled" in ro:
            d_so = abs(ro["so_int_sd_pooled"] - to["so_int_sd_pooled"])
            assert d_so <= 1e-4, f"so_int_sd_pooled mismatch: {ro['so_int_sd_pooled']} vs {to['so_int_sd_pooled']}"
            print(f"  [PASS] so_int_sd_pooled: {ro['so_int_sd_pooled']:.4f} vs {to['so_int_sd_pooled']:.4f} (err={d_so:.6f})")
        if "obs_4" in ro:
            for oname, ov in ro["obs_4"].items():
                tv = to["obs_4"][oname]
                diffs = {k: abs(ov[k] - tv[k]) for k in ov}
                mx = max(diffs.values())
                tol = 1e-5
                assert mx <= tol, f"obs_4.{oname} mismatch: {diffs}"
                print(f"  [PASS] obs_4[{oname:10s}]: max_err = {mx:.2e} (TPI_C err={diffs['TPI_raw_C']:.2e}, SO err={diffs['SO_pac']:.2e})")
        if "ersst_ext_tpi_trends" in ro:
            mx_c = max(abs(ro["ersst_ext_tpi_trends"][w]["C"] - to["ersst_ext_tpi_trends"][w]["C"]) for w in ro["ersst_ext_tpi_trends"])
            mx_s = max(abs(ro["ersst_ext_tpi_trends"][w]["sig"] - to["ersst_ext_tpi_trends"][w]["sig"]) for w in ro["ersst_ext_tpi_trends"])
            assert mx_c <= 1e-6 and mx_s <= 1e-6, f"ersst_ext_tpi_trends mismatch: C={mx_c}, sig={mx_s}"
            print(f"  [PASS] ersst_ext_tpi_trends (5 windows 1979-2020..2025): max C err={mx_c:.4f}, max sig err={mx_s:.3f}")

    # 2. 10 CMIP LEs
    if "le10" in rebuilt and rebuilt["le10"]:
        tot_trends = 0
        max_tr_err = 0.0
        max_meta_err = 0.0
        for m, mv in sorted(rebuilt["le10"].items()):
            tv = ref["le10"][m]
            assert mv["gen"] == tv["gen"] and mv["N"] == tv["N"] and mv["eof_lin_ipo_mode"] == tv["eof_lin_ipo_mode"]
            m_tr_max = 0.0
            for dk, arr in mv["member_trends_44yr"].items():
                d = float(np.max(np.abs(np.array(arr) - np.array(tv["member_trends_44yr"][dk]))))
                m_tr_max = max(m_tr_max, d)
                tot_trends += len(arr)
            d_em_tpi = float(np.max(np.abs(np.array(mv["ensmean_tpi_C"]) - np.array(tv["ensmean_tpi_C"]))))
            d_em_gm = float(np.max(np.abs(np.array(mv["ensmean_obs_gmsub"]) - np.array(tv["ensmean_obs_gmsub"]))))
            d_rem = max(abs(mv["remote_forced_44yr"][k] - tv["remote_forced_44yr"][k]) for k in mv["remote_forced_44yr"])
            d_slp = max(abs(mv["internal_slopes"][k] - tv["internal_slopes"][k]) for k in mv["internal_slopes"])
            d_alg = max(abs(mv["algebraic"][k] - tv["algebraic"][k]) for k in mv["algebraic"])
            d_ano = max(
                abs(mv[k] - tv[k])
                for k in ("tpi_raw_sd_tot", "anova_lw26_forced_pct", "anova_gmreg_forced_pct", "anova_tpi_raw_forced_pct", "r_so_lw26_ensmean")
            )
            m_meta = max(d_em_tpi, d_em_gm, d_rem, d_slp, d_alg, d_ano)
            max_tr_err = max(max_tr_err, m_tr_max)
            max_meta_err = max(max_meta_err, m_meta)
            assert m_tr_max <= 1.5e-4, f"LE10 {m} member_trends max_err={m_tr_max}"
            assert m_meta <= 2e-4, f"LE10 {m} meta max_err={m_meta} (tpi={d_em_tpi}, gm={d_em_gm}, rem={d_rem}, slp={d_slp}, alg={d_alg}, ano={d_ano})"
            print(f"  [PASS] LE10 {m:14s} (N={mv['N']:3d}, mode={mv['eof_lin_ipo_mode']}): trends max_err={m_tr_max:.6f}, meta/alg/slopes max_err={m_meta:.6f}")
        print(f"  [PASS] LE10 SUMMARY ({len(rebuilt['le10'])} models, {tot_trends} member trends): max_trend_err={max_tr_err:.6f}, max_meta_err={max_meta_err:.6f}")

    # 3. ETIN-MIP
    if "etinmip" in rebuilt.get("so_tele", {}):
        mx = 0.0
        for mod, mv in sorted(rebuilt["so_tele"]["etinmip"].items()):
            tv = ref["so_tele"]["etinmip"][mod]
            mx = max(mx, abs(mv["pr_star_ctl"] - tv["pr_star_ctl"]))
            for ek in ("stoa_minus_ctl", "ntoa_minus_ctl"):
                if mv[ek] is not None:
                    mx = max(mx, max(abs(mv[ek][k] - tv[ek][k]) for k in mv[ek]))
            for gk in ("gamma_tpi_sig_per_K_sopac", "gamma_tpi_C_per_K_sopac", "gamma_proj_pac_sig_per_K_sopac", "gamma_proj_gm_sig_per_K_sopac", "gamma_tpi_sig_per_K_socirc"):
                mx = max(mx, abs(mv[gk] - tv[gk]))
        assert mx <= 1e-10, f"ETIN-MIP max_err={mx}"
        print(f"  [PASS] ETIN-MIP (9 coupled GCMs): max_err = {mx:.2e}")

    # 4. Dong 2026 CESM1-SOM
    if "dong2026_cesm1_som" in rebuilt.get("so_tele", {}):
        mx = 0.0
        for tag, mv in sorted(rebuilt["so_tele"]["dong2026_cesm1_som"].items()):
            tv = ref["so_tele"]["dong2026_cesm1_som"][tag]
            mx = max(mx, abs(mv["pr_star_ctl"] - tv["pr_star_ctl"]), abs(mv["sep_box_C"] - tv["sep_box_C"]))
            mx = max(mx, max(abs(mv["response"][k] - tv["response"][k]) for k in mv["response"]))
            for gk in ("gamma_tpi_sig_per_K_sopac", "gamma_proj_sig_per_K_sopac", "gamma_tpi_sig_per_K_sepbox"):
                mx = max(mx, abs(mv[gk] - tv[gk]))
        assert mx <= 1e-6, f"Dong2026 max_err={mx}"
        print(f"  [PASS] Dong2026 CESM1-SOM (6 runs): max_err = {mx:.2e}")

    # 5. ts-vs-SST validation
    if "ts_vs_sst_validation" in rebuilt.get("so_tele", {}):
        mx = 0.0
        for m, mv in rebuilt["so_tele"]["ts_vs_sst_validation"].items():
            tv = ref["so_tele"]["ts_vs_sst_validation"][m]
            assert mv["best_match_member"] == tv["best_match_member"]
            mx = max(mx, abs(mv["annual_tpi_r"] - tv["annual_tpi_r"]), abs(mv["annual_tpi_rmse_K"] - tv["annual_tpi_rmse_K"]))
        assert mx <= 1e-4, f"ts_vs_sst_validation max_err={mx}"
        print(f"  [PASS] ts-vs-SST validation (CanESM5 & IPSL-CM6A-LR): max_err = {mx:.2e}")

    # 6. DAMIP & stratO3
    if "damip" in rebuilt:
        mx = 0.0
        n_mems = 0
        for m, mv in rebuilt["damip"].items():
            assert mv["pf"] == ref["damip"][m]["pf"]
            for exp, mlist in mv["exps"].items():
                tlist = ref["damip"][m]["exps"][exp]
                assert len(mlist) == len(tlist)
                for rec, trec in zip(mlist, tlist):
                    assert rec["id"] == trec["id"] and rec["y0"] == trec["y0"] and rec["y1"] == trec["y1"]
                    for k in ("tpi", "proj_pac", "r1", "r2", "r3", "so_pac", "dsstx"):
                        mx = max(mx, float(np.max(np.abs(np.array(rec[k]) - np.array(trec[k])))))
                    n_mems += 1
        assert mx <= 1e-4, f"DAMIP max_err={mx}"
        print(f"  [PASS] CMIP6 DAMIP ({n_mems} realizations across 9 models): max_err = {mx:.6f}")

    if "strato3" in rebuilt:
        mx = 0.0
        n_mems = 0
        for m, mv in rebuilt["strato3"].items():
            assert mv["pf"] == ref["strato3"][m]["pf"]
            tlist = ref["strato3"][m]["members"]
            assert len(mv["members"]) == len(tlist)
            for rec, trec in zip(mv["members"], tlist):
                assert rec["id"] == trec["id"]
                for k in ("tpi", "proj_pac", "so_pac", "dsstx"):
                    mx = max(mx, float(np.max(np.abs(np.array(rec[k]) - np.array(trec[k])))))
                n_mems += 1
        assert mx <= 1e-4, f"stratO3 max_err={mx}"
        print(f"  [PASS] CMIP6 hist-stratO3 ({n_mems} realizations across 4 models): max_err = {mx:.6f}")

    print("=== ALL REBUILT COMPONENTS MATCH verify.py CLEANLY (EXIT 0) ===")


# ---------------------------------------------------------------------------
# CLI Entry Point
# ---------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser(description="Build PC-003265 EOF patterns and per-member series from public archives.")
    ap.add_argument("--data-dir", required=True, help="Directory holding (or to download) public NetCDF source files.")
    ap.add_argument("--download", action="store_true", help="Download any missing required public source files.")
    ap.add_argument(
        "--components",
        default="all",
        help="Comma-separated subset of {all,obs,le10,etinmip,dong2026,damip,strato3,val} (default: all).",
    )
    ap.add_argument(
        "--models",
        default=",".join(sorted(LE10_META.keys())),
        help="Comma-separated subset of the 10 CMIP LEs for the `le10` component.",
    )
    ap.add_argument("--save-eofs", default=None, help="Optional output .npz path to save all EOF spatial patterns & weights.")
    ap.add_argument("--out-json", default=None, help="Optional output JSON path for the reconstructed dataset.")
    ap.add_argument("--verify-against", default=None, help="Path to verify.py to assert parity with embedded DATA_B64.")
    ap.add_argument(
        "--unified-obs-eof-audit",
        action="store_true",
        help="Print sensitivity between 1854-2023 pre-filtered ersst_lowpass vs 1920-2023 LP ersst_annual EOF1.",
    )
    args = ap.parse_args()

    comps = {c.strip().lower() for c in args.components.split(",") if c.strip()}
    if "all" in comps:
        comps = {"obs", "le10", "etinmip", "dong2026", "damip", "strato3", "val"}
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    for m in models:
        if m not in LE10_META:
            raise ValueError(f"Unknown CMIP LE model '{m}'. Valid: {sorted(LE10_META)}")

    if args.download:
        ensure_downloads(args.data_dir, comps, models)

    t0_all = time.time()
    need_om = bool(comps & {"etinmip", "dong2026", "damip", "strato3", "val"})
    print("[1] Building observed ERSSTv5 EOF1 patterns, 11,014-cell ocean mask, and obs products...")
    obs_dict, eofs = build_obs_and_eofs(args.data_dir, need_ocean_mask=need_om, need_obs4=("obs" in comps))

    eof_store = {
        "cmip_lat": CMIP_LAT,
        "cmip_lon": CMIP_LON,
        "pac_lat": PAC_LAT,
        "pac_lon": PAC_LON,
        "obs_eof1_gm_lp_v0": eofs["gm_lp"]["v0"],
        "obs_eof1_gm_lp_wproj": eofs["gm_lp"]["w_proj"],
        "obs_eof1_lin_lp_v0": eofs["lin_lp"]["v0"],
        "obs_eof1_lin_lp_wproj": eofs["lin_lp"]["w_proj"],
        "obs_eof1_gm_ann1920_v0": eofs["gm_ann"]["v0"],
        "obs_eof1_gm_ann1920_wproj": eofs["gm_ann"]["w_proj"],
        "obs_eof1_lin_ann1920_v0": eofs["lin_ann"]["v0"],
        "obs_eof1_lin_ann1920_wproj": eofs["lin_ann"]["w_proj"],
    }
    if eofs["ocean_mask"] is not None:
        eof_store["ocean_mask_11014"] = eofs["ocean_mask"]
        eof_store["obs_eof1_gm_om_v0"] = eofs["gm_om"]["v0"]
        eof_store["obs_eof1_gm_om_wproj"] = eofs["gm_om"]["w_proj"]

    rebuilt: dict = {"years": [int(y) for y in YEARS_104], "obs": obs_dict}

    if "le10" in comps:
        print(f"[2] Building {len(models)} CMIP5/CMIP6 Large Ensembles...")
        le10_out = {}
        so_sds = []
        sens_rows = []
        for m in models:
            tm = time.time()
            fp = find_file(args.data_dir, f"{m}_SST_preprocessed_1920-2023.nc", ("lw26_data/extracted",))
            if fp is None:
                raise FileNotFoundError(f"Missing {m}_SST_preprocessed_1920-2023.nc under {args.data_dir}")
            mdict, sd_so, sens = build_le10_model(m, fp, eofs, save_eof_dict=eof_store if args.save_eofs else None)
            le10_out[m] = mdict
            so_sds.append(sd_so)
            sens_rows.append((m, sens))
            print(
                f"  [le10] {m:14s} (N={mdict['N']:3d}, mode={mdict['eof_lin_ipo_mode']}, {time.time() - tm:4.1f}s): "
                f"EOF_obs_pacsub={np.mean(mdict['member_trends_44yr']['EOF_obs_pacsub']):+.3f}, "
                f"EOF_GMSST={np.mean(mdict['member_trends_44yr']['EOF_GMSST']):+.3f}, "
                f"EOF_LW26={np.mean(mdict['member_trends_44yr']['EOF_LW26_lin']):+.3f}, "
                f"TPI_raw={np.mean(mdict['member_trends_44yr']['TPI_raw_norm']):+.3f}"
            )
        rebuilt["le10"] = le10_out
        if len(models) == 10:
            rebuilt["obs"]["so_int_sd_pooled"] = round(float(np.sqrt(np.mean(np.array(so_sds) ** 2))), 4)
        if args.unified_obs_eof_audit and sens_rows:
            g_lp = np.mean([r[1]["EOF_obs_gmsub_lp"] for r in sens_rows])
            g_an = np.mean([r[1]["EOF_obs_gmsub_ann1920"] for r in sens_rows])
            d_lp = np.mean([r[1]["EOF_obs_dtlin_lp"] for r in sens_rows])
            d_an = np.mean([r[1]["EOF_obs_dtlin_ann1920"] for r in sens_rows])
            print(
                f"\n  [Unified obs-EOF filter sensitivity ({len(sens_rows)} models)]\n"
                f"    EOF_obs_gmsub : 1854-2023 LP={g_lp:+.4f} vs 1920-2023 LP={g_an:+.4f} (diff={g_lp - g_an:+.4f} sigma)\n"
                f"    EOF_obs_dtlin : 1854-2023 LP={d_lp:+.4f} vs 1920-2023 LP={d_an:+.4f} (diff={d_lp - d_an:+.4f} sigma)"
            )

    so_tele: dict = {}
    if "etinmip" in comps:
        print("[3] Building 9 coupled ETIN-MIP GCM responses...")
        so_tele["etinmip"] = build_etinmip(args.data_dir, eofs)
    if "dong2026" in comps:
        print("[4] Building 6 Dong et al. (2026) CESM1-SOM runs...")
        so_tele["dong2026_cesm1_som"] = build_dong2026(args.data_dir, eofs)
    if "val" in comps:
        print("[5] Building historical Amon/ts vs Zenodo SST validation...")
        so_tele["ts_vs_sst_validation"] = build_ts_vs_sst_val(args.data_dir, eofs)
    if so_tele:
        rebuilt["so_tele"] = so_tele

    if "damip" in comps:
        print("[6] Building 222 CMIP6 DAMIP realizations (9 models, incl. ssp245 extensions)...")
        rebuilt["damip"] = build_damip(args.data_dir, eofs)
    if "strato3" in comps:
        print("[7] Building 33 CMIP6 hist-stratO3 realizations (4 models)...")
        rebuilt["strato3"] = build_strato3(args.data_dir, eofs)

    if args.save_eofs:
        os.makedirs(os.path.dirname(os.path.abspath(args.save_eofs)), exist_ok=True)
        np.savez_compressed(args.save_eofs, **eof_store)
        print(f"[save] Wrote {len(eof_store)} EOF pattern arrays to {args.save_eofs}")

    if args.out_json:
        os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump(rebuilt, f)
        print(f"[save] Wrote rebuilt dataset JSON to {args.out_json}")

    if args.verify_against:
        verify_against_embedded(rebuilt, args.verify_against, data_dir=args.data_dir)

    print(f"\nCompleted in {time.time() - t0_all:.1f}s.")


if __name__ == "__main__":
    main()
