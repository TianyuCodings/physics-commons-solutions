#!/usr/bin/env python3
"""
SOFIA Surface Ocean Temperature (thetao, lev=0 m) Extraction Script for PC-003264 (PC-3264).

Extracts annual-mean surface ocean potential temperature anomalies (thetao at uppermost WOA
level lev=0 m, antwater minus piControl climatology) for all 8 standardized SOFIA Tier-1
models from the live ECCC SOFIA processed archive:
  https://crd-data-donnees-rdc.ec.gc.ca/CCCMA/SOFIA/processed/latest/monthly/

Models extracted (16 4D NetCDF4/HDF5 files + area.nc):
  access-esm1-5, canesm5, cesm2, foci, gfdl-cm4, gfdl-esm4, giss-e2-1-g, hadgem3-gc31-ll

Engineering notes:
  1. Each 4D thetao file is 0.8-29 GB (33 WOA depth levels, uncompressed contiguous float32
     HDF5). This script uses HTTP Range requests (batched multipart/byteranges) to read ONLY
     the HDF5 metadata header and the surface level (lev=0 m) over 45S-75S (lat indices
     15..44, -74.5 to -45.5 deg), reducing network transfer by ~200x (~1 GB total instead
     of ~210 GB) while reproducing bit-exact float32 slices. Local downloaded files are also
     supported via --local-dir.
  2. Strict common finite ocean mask intersection is enforced between antwater and piControl
     for every model, resolving (a) the 66-cell coastal mask mismatch in gfdl-cm4 between the
     2023 antwater and 2024 piControl files, and (b) constant-zero land encoding in foci.
  3. Area-weighted averages use exact cell_area from SOFIA area.nc over 45S-75S, 45S-60S,
     60S-75S, 50S-65S (Kaufman et al., 2025 comparison band), South Pacific (150E-60W),
     and Atlantic+Indian sectors.

Dependencies: Python 3 standard library, numpy, h5py.
Usage:
  python3 extract_sofia_thetao.py --out-dir ./sofia_cache --output-json ./sofia_thetao_8models.json
"""
import argparse
import hashlib
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
import numpy as np


def _get_h5py():
    try:
        import h5py
    except ImportError as exc:
        raise SystemExit("Error: h5py is required to read SOFIA HDF5/NetCDF4 files (verify.py does not require h5py).") from exc
    return h5py

SOFIA_BASE = "https://crd-data-donnees-rdc.ec.gc.ca/CCCMA/SOFIA/processed/latest/monthly/"
MODELS = [
    "access-esm1-5",
    "canesm5",
    "cesm2",
    "foci",
    "gfdl-cm4",
    "gfdl-esm4",
    "giss-e2-1-g",
    "hadgem3-gc31-ll",
]


def http_get_with_retry(url, headers=None, max_tries=8, base_sleep=2.0):
    req_headers = {"User-Agent": "PC-003264-SOFIA-Extractor/1.0"}
    if headers:
        req_headers.update(headers)
    for attempt in range(max_tries):
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                return resp.status, dict(resp.headers.items()), resp.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt + 1 < max_tries:
                wait = base_sleep * (attempt + 1)
                print(f"    HTTP {e.code} on {os.path.basename(url)}, retrying in {wait:.1f}s...", flush=True)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt + 1 < max_tries:
                wait = base_sleep * (attempt + 1)
                print(f"    Network error ({e}), retrying in {wait:.1f}s...", flush=True)
                time.sleep(wait)
                continue
            raise
    raise RuntimeError(f"Failed to fetch {url} after {max_tries} attempts")


class HTTPRangeFile(io.RawIOBase):
    """Seekable read-only file backed by HTTP Range requests with 64 KB block caching."""

    def __init__(self, url, block_size=65536):
        self.url = url
        self.block_size = block_size
        self.pos = 0
        self.cache = {}
        status, hdrs, data = http_get_with_retry(url, {"Range": f"bytes=0-{block_size - 1}"})
        if status not in (200, 206):
            raise RuntimeError(f"Unexpected HTTP status {status} for {url}")
        self.headers = {k.lower(): v for k, v in hdrs.items()}
        if "content-range" in self.headers:
            self.size = int(self.headers["content-range"].split("/")[-1])
        else:
            self.size = len(data)
        self.cache[0] = data

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=io.SEEK_SET):
        if whence == io.SEEK_SET:
            self.pos = offset
        elif whence == io.SEEK_CUR:
            self.pos += offset
        elif whence == io.SEEK_END:
            self.pos = self.size + offset
        return self.pos

    def readinto(self, b):
        n = min(len(b), self.size - self.pos)
        if n <= 0:
            return 0
        blk = self.pos // self.block_size
        if (self.pos + n) <= (blk + 1) * self.block_size:
            if blk not in self.cache:
                s = blk * self.block_size
                e = min(self.size - 1, s + self.block_size - 1)
                _, _, data = http_get_with_retry(self.url, {"Range": f"bytes={s}-{e}"})
                self.cache[blk] = data
            off = self.pos - blk * self.block_size
            chunk = self.cache[blk][off:off + n]
            b[:len(chunk)] = chunk
            self.pos += len(chunk)
            return len(chunk)
        _, _, data = http_get_with_retry(self.url, {"Range": f"bytes={self.pos}-{self.pos + n - 1}"})
        b[:len(data)] = data
        self.pos += len(data)
        return len(data)


def parse_multipart_ranges(headers, body, expected_len):
    ct = ""
    for k, v in headers.items():
        if k.lower() == "content-type":
            ct = v
            break
    if "multipart/byteranges" not in ct.lower():
        if len(body) != expected_len:
            raise ValueError(f"Single-range body length {len(body)} != {expected_len}")
        return [body]
    m = re.search(r"boundary=([^\s;]+)", ct, flags=re.I)
    if not m:
        raise ValueError(f"Missing boundary in Content-Type: {ct}")
    boundary = ("--" + m.group(1).strip('"')).encode("ascii")
    parts = body.split(boundary)
    out = []
    for p in parts[1:]:
        if p.startswith(b"--"):
            break
        idx = p.find(b"\r\n\r\n")
        if idx < 0:
            continue
        payload = p[idx + 4:]
        if payload.endswith(b"\r\n"):
            payload = payload[:-2]
        if len(payload) != expected_len:
            raise ValueError(f"Part length {len(payload)} != {expected_len}")
        out.append(payload)
    return out


def fetch_surface_thetao_45_75(model, exp, batch_size=120, sleep_sec=0.35, local_dir=None):
    """Extract annual-mean surface thetao(lev=0 m) over 45S-75S (lat indices 15..44)."""
    h5py = _get_h5py()
    fname = f"thetao_{model}_{exp}.nc"
    url = SOFIA_BASE + fname
    row_start, n_rows = 15, 30  # lat = -74.5 .. -45.5 deg

    if local_dir and os.path.exists(os.path.join(local_dir, fname)):
        fpath = os.path.join(local_dir, fname)
        with h5py.File(fpath, "r") as f:
            ds = f["thetao"]
            lev = f["lev"][:]
            lat = f["lat"][:]
            tvals = f["time"][:]
            tunits = f["time"].attrs.get("units", b"")
            if isinstance(tunits, bytes):
                tunits = tunits.decode()
            if float(lev[0]) != 0.0:
                raise RuntimeError(f"Expected lev[0]=0.0 for {fname}, got {lev[0]}")
            if not (np.isclose(lat[row_start], -74.5) and np.isclose(lat[row_start + n_rows - 1], -45.5)):
                raise RuntimeError(f"Unexpected lat bounds for {fname}")
            raw = np.array(ds[:, 0, row_start:row_start + n_rows, :], dtype=np.float32)
            meta = {
                "url": url,
                "source": "local",
                "content_length": os.path.getsize(fpath),
                "shape": list(ds.shape),
                "lev0": float(lev[0]),
                "time_units": tunits,
                "time_start": float(tvals[0]),
                "time_end": float(tvals[-1]),
            }
    else:
        hf = HTTPRangeFile(url)
        with h5py.File(hf, "r") as f:
            ds = f["thetao"]
            shape = ds.shape
            dtype = ds.dtype
            if ds.chunks is not None or ds.compression is not None:
                raise RuntimeError(f"Expected contiguous uncompressed dataset for {fname}")
            data_off = ds.id.get_offset()
            lev = f["lev"][:]
            lat = f["lat"][:]
            tvals = f["time"][:]
            tunits = f["time"].attrs.get("units", b"")
            if isinstance(tunits, bytes):
                tunits = tunits.decode()
            if float(lev[0]) != 0.0:
                raise RuntimeError(f"Expected lev[0]=0.0 for {fname}, got {lev[0]}")
            if not (np.isclose(lat[row_start], -74.5) and np.isclose(lat[row_start + n_rows - 1], -45.5)):
                raise RuntimeError(f"Unexpected lat bounds for {fname}")

        T, Z, NY, NX = shape
        itemsize = dtype.itemsize
        stride_t = Z * NY * NX * itemsize
        slice_off = row_start * NX * itemsize
        slice_len = n_rows * NX * itemsize
        np_dt = "<f4" if dtype.byteorder in ("<", "=") else ">f4"

        raw = np.empty((T, n_rows, NX), dtype=np.float32)
        t0 = time.time()
        n_reqs = 0
        for ts in range(0, T, batch_size):
            te = min(T, ts + batch_size)
            ranges = [
                f"{data_off + t * stride_t + slice_off}-{data_off + t * stride_t + slice_off + slice_len - 1}"
                for t in range(ts, te)
            ]
            _, hdrs, body = http_get_with_retry(url, {"Range": "bytes=" + ",".join(ranges)})
            n_reqs += 1
            parts = parse_multipart_ranges(hdrs, body, slice_len)
            if len(parts) != (te - ts):
                raise RuntimeError(f"Expected {te - ts} parts, got {len(parts)} for {fname}")
            for i, buf in enumerate(parts):
                raw[ts + i] = np.frombuffer(buf, dtype=np_dt).reshape(n_rows, NX)
            time.sleep(sleep_sec)

        meta = {
            "url": url,
            "content_length": hf.size,
            "etag": hf.headers.get("etag", ""),
            "last_modified": hf.headers.get("last-modified", ""),
            "shape": list(shape),
            "data_offset": int(data_off),
            "lev0": float(lev[0]),
            "time_units": tunits,
            "time_start": float(tvals[0]),
            "time_end": float(tvals[-1]),
            "http_requests": n_reqs,
            "elapsed_sec": round(time.time() - t0, 2),
        }
        print(
            f"  Extracted {fname}: shape={shape}, {n_reqs} HTTP reqs in {meta['elapsed_sec']:.1f}s",
            flush=True,
        )

    # Convert monthly -> annual means (foci thetao is already annual: T=100 antwater, T=300 piControl)
    T = raw.shape[0]
    if model == "foci":
        ann = raw.astype(np.float64)
        meta["cadence"] = "annual"
    else:
        if T % 12 != 0:
            raise RuntimeError(f"Expected multiple of 12 months for {fname}, got T={T}")
        n_yr = T // 12
        ann = raw.reshape(n_yr, 12, n_rows, 360).astype(np.float64).mean(axis=1)
        meta["cadence"] = "monthly"

    meta["n_years"] = int(ann.shape[0])
    meta["extracted_sha256"] = hashlib.sha256(ann.astype(np.float32).tobytes()).hexdigest()
    return ann, meta


def load_area(out_dir, local_dir=None):
    h5py = _get_h5py()
    area_path = os.path.join(local_dir, "area.nc") if local_dir and os.path.exists(os.path.join(local_dir, "area.nc")) else os.path.join(out_dir, "area.nc")
    if not os.path.exists(area_path):
        _, _, data = http_get_with_retry(SOFIA_BASE + "area.nc")
        with open(area_path, "wb") as fh:
            fh.write(data)
    with h5py.File(area_path, "r") as f:
        lat = f["lat"][:]
        lon = f["lon"][:]
        cell_area = f["cell_area"][:]
    with open(area_path, "rb") as fh:
        area_sha = hashlib.sha256(fh.read()).hexdigest()
    return lat, lon, cell_area, area_sha


def area_weighted_series(anom_yr, valid_mask, cell_area_sub, lat_sub, lat_lo, lat_hi, lon_filter=None):
    m_lat = (lat_sub >= lat_lo) & (lat_sub <= lat_hi)
    m2d = valid_mask & m_lat[:, None]
    if lon_filter is not None:
        m2d = m2d & lon_filter[None, :]
    w = np.where(m2d, cell_area_sub, 0.0)
    w_sum = float(w.sum())
    if w_sum <= 0.0:
        raise RuntimeError("Empty spatial mask")
    vals = np.where(m2d[None, :, :], anom_yr, 0.0)
    return (vals * w[None, :, :]).sum(axis=(1, 2)) / w_sum


def process_model(model, lat, lon, cell_area, out_dir, batch_size=120, sleep_sec=0.35, local_dir=None):
    npz_path = os.path.join(out_dir, f"thetao_{model}_45_75.npz")
    meta_path = os.path.join(out_dir, f"thetao_{model}_meta.json")
    if os.path.exists(npz_path) and os.path.exists(meta_path):
        print(f"[{model}] Loading cached {npz_path}", flush=True)
        z = np.load(npz_path)
        aw_ann = z["antwater_ann"]
        pi_ann = z["piControl_ann"]
        with open(meta_path) as fh:
            meta = json.load(fh)
    else:
        print(f"[{model}] Extracting surface thetao (lev=0 m) from ECCC SOFIA...", flush=True)
        aw_ann, m_aw = fetch_surface_thetao_45_75(model, "antwater", batch_size, sleep_sec, local_dir)
        pi_ann, m_pi = fetch_surface_thetao_45_75(model, "piControl", batch_size, sleep_sec, local_dir)
        np.savez_compressed(npz_path, antwater_ann=aw_ann.astype(np.float32), piControl_ann=pi_ann.astype(np.float32))
        meta = {"antwater": m_aw, "piControl": m_pi}
        with open(meta_path, "w") as fh:
            json.dump(meta, fh, indent=2)

    lat_sub = lat[15:45]
    ca_sub = cell_area[15:45, :]

    valid_aw = np.all(np.isfinite(aw_ann), axis=0)
    valid_pi = np.all(np.isfinite(pi_ann), axis=0)
    if model == "foci":
        land_zero = np.all(aw_ann == 0.0, axis=0) & np.all(pi_ann == 0.0, axis=0)
        valid_aw = valid_aw & (~land_zero)
        valid_pi = valid_pi & (~land_zero)
    common_mask = valid_aw & valid_pi

    pi_clim_full = pi_ann.mean(axis=0)
    pi_clim_100 = pi_ann[:100].mean(axis=0)
    anom_full = aw_ann[:100] - pi_clim_full[None, :, :]
    anom_100 = aw_ann[:100] - pi_clim_100[None, :, :]

    pac_lon = (lon >= 150.0) | (lon <= -60.0)
    npac_lon = ~pac_lon

    def extract_bands(anom):
        return {
            "so_45_75": area_weighted_series(anom, common_mask, ca_sub, lat_sub, -75.0, -45.0).tolist(),
            "so_45_60": area_weighted_series(anom, common_mask, ca_sub, lat_sub, -60.0, -45.0).tolist(),
            "so_60_75": area_weighted_series(anom, common_mask, ca_sub, lat_sub, -75.0, -60.0).tolist(),
            "so_50_65": area_weighted_series(anom, common_mask, ca_sub, lat_sub, -65.0, -50.0).tolist(),
            "so_pac":   area_weighted_series(anom, common_mask, ca_sub, lat_sub, -75.0, -45.0, pac_lon).tolist(),
            "so_npac":  area_weighted_series(anom, common_mask, ca_sub, lat_sub, -75.0, -45.0, npac_lon).tolist(),
        }

    bands_full = extract_bands(anom_full)
    bands_100 = extract_bands(anom_100)

    pi_ts_4575 = area_weighted_series(pi_ann, common_mask, ca_sub, lat_sub, -75.0, -45.0)
    t_pi = np.arange(len(pi_ts_4575), dtype=np.float64)
    pi_slope_century = float(np.polyfit(t_pi, pi_ts_4575, 1)[0] * 100.0)

    r4575 = np.array(bands_full["so_45_75"])
    r5065 = np.array(bands_full["so_50_65"])
    print(
        f"  [{model:15s}] common_ocn={int(common_mask.sum())} | "
        f"45-75S yr11-40={r4575[10:40].mean():+.4f}, yr71-100={r4575[70:100].mean():+.4f} | "
        f"50-65S yr60-70={r5065[60:70].mean():+.4f} | pi_drift={pi_slope_century:+.4f} K/100yr",
        flush=True,
    )

    return {
        "model": model,
        "common_ocean_cells_45_75": int(common_mask.sum()),
        "valid_aw_cells_45_75": int(valid_aw.sum()),
        "valid_pi_cells_45_75": int(valid_pi.sum()),
        "ocean_area_frac_45_75": float(ca_sub[common_mask].sum() / ca_sub.sum()),
        "pi_drift_45_75_K_per_100yr": pi_slope_century,
        "full_pi_mean": bands_full,
        "first100_pi_mean": bands_100,
        "provenance": meta,
    }


def main():
    ap = argparse.ArgumentParser(description="Extract SOFIA surface thetao (lev=0 m) for all 8 standardized models.")
    ap.add_argument("--out-dir", default="./sofia_cache", help="Directory for cached NPZ slices & metadata")
    ap.add_argument("--output-json", default="./sofia_thetao_8models.json", help="Output summary JSON")
    ap.add_argument("--local-dir", default=None, help="Optional directory containing locally downloaded thetao_*.nc files")
    ap.add_argument("--batch-size", type=int, default=120, help="Time steps per HTTP multi-range request")
    ap.add_argument("--sleep", type=float, default=0.35, help="Polite delay (seconds) between HTTP requests")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    lat, lon, cell_area, area_sha = load_area(args.out_dir, args.local_dir)

    results = {
        "source_base_url": SOFIA_BASE,
        "area_nc_sha256": area_sha,
        "models": {},
    }
    for m in MODELS:
        results["models"][m] = process_model(
            m, lat, lon, cell_area, args.out_dir,
            batch_size=args.batch_size, sleep_sec=args.sleep, local_dir=args.local_dir
        )

    with open(args.output_json, "w") as fh:
        json.dump(results, fh, indent=2)
    print(f"\nWrote 8-model SOFIA surface thetao dataset to {args.output_json}", flush=True)


if __name__ == "__main__":
    main()
