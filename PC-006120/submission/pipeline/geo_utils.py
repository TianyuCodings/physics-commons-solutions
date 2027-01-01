#!/usr/bin/env python3
"""
Pure-Python + NumPy + SciPy geospatial I/O, map projections, and rasterization utilities
for PC-6120 ("Temporal stability of fixed-grid settlement scaling in the contiguous United States").

Zero external geospatial C-library dependencies (no GDAL, rasterio, pyproj, shapely, geopandas).
Optional Numba JIT acceleration is used automatically when installed, with exact pure-NumPy/Python fallback.

Capabilities:
  1. Classic TIFF (42) and BigTIFF (43) reader for local files, ZipFile members, and
     HTTP Range-read Cloud-Optimized GeoTIFFs (COGs).
     Supports tiled & striped layouts; Uncompressed (1), TIFF LZW (5), DEFLATE (8/32946),
     PackBits (32773); Predictors 1, 2, 3; uint/int/float 8/16/32/64-bit.
  2. Pure-Python ESRI Shapefile (.shp) + dBASE (.dbf) reader (works directly on .zip archives).
  3. Exact analytical ellipsoidal/spherical map projections:
       - World Mollweide (EPSG:54009 / ESRI:54009, R = WGS84 a = 6378137.0 m)
       - CONUS Albers Equal-Area Conic (EPSG:5070, GRS80/WGS84)
       - Vulcan Lambert Conformal Conic 2SP (WGS84, lat1=33, lat2=45, lat0=40, lon0=-97)
         plus exact areal scale factor A(phi) = 1 / k(phi)^2
       - Equi7 North America Azimuthal Equidistant (WGS84, Vincenty ellipsoidal geodesic)
  4. Fast scanline polygon rasterizer (state masks) and conservative sub-pixel
     area-weighted Census block apportionment.
"""

from __future__ import annotations

import hashlib
import io
import math
import os
import struct
import time
import urllib.request
import zipfile
import zlib
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple, Union

import numpy as np

try:
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False

    def njit(*args, **kwargs):
        def _wrap(fn):
            return fn
        if len(args) == 1 and callable(args[0]):
            return args[0]
        return _wrap


# =============================================================================
# 1. File / HTTP Download Helpers & Checksums
# =============================================================================

def sha256_file(path: Union[str, Path], chunk_size: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk_size)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def download_file(
    url: str,
    dest: Union[str, Path],
    skip_existing: bool = True,
    retries: int = 5,
    timeout: int = 120,
    min_bytes: int = 1024,
) -> Path:
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    if skip_existing and dest.exists() and dest.stat().st_size >= min_bytes:
        return dest
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "PC-6120-Reproducible-Pipeline/1.0"},
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp, open(tmp, "wb") as out:
                expected_len = resp.headers.get("Content-Length")
                received = 0
                while True:
                    chunk = resp.read(1 << 20)
                    if not chunk:
                        break
                    out.write(chunk)
                    received += len(chunk)
            if expected_len is not None and int(expected_len) > 0 and received != int(expected_len):
                raise IOError(f"Truncated download ({received} / {expected_len} bytes): {url}")
            if tmp.stat().st_size < min_bytes:
                raise IOError(f"Downloaded file too small ({tmp.stat().st_size} bytes): {url}")
            os.replace(tmp, dest)
            return dest
        except Exception as exc:
            if tmp.exists():
                try:
                    tmp.unlink()
                except OSError:
                    pass
            if attempt == retries - 1:
                raise
            wait = min(30, 2 ** (attempt + 1))
            print(f"  [retry {attempt+1}/{retries}] {url}: {exc} (sleeping {wait}s)")
            time.sleep(wait)
    return dest


# =============================================================================
# 2. TIFF Compression Decoders (LZW, DEFLATE, PackBits) & Predictors
# =============================================================================

@njit(cache=True)
def _lzw_decode_numba(src: np.ndarray, expected_len: int) -> np.ndarray:
    """TIFF 6.0 MSB-first LZW decoder with early-change bit-width increase."""
    out = np.empty(expected_len, dtype=np.uint8)
    out_pos = 0

    prefix = np.empty(4096, dtype=np.int32)
    suffix = np.empty(4096, dtype=np.uint8)
    first_byte = np.empty(4096, dtype=np.uint8)
    stack = np.empty(4096, dtype=np.uint8)

    for i in range(256):
        prefix[i] = -1
        suffix[i] = i
        first_byte[i] = i

    n = src.shape[0]
    bit_pos = 0
    total_bits = n * 8
    code_size = 9
    next_code = 258
    old_code = -1

    while bit_pos + code_size <= total_bits:
        byte_idx = bit_pos >> 3
        bit_off = bit_pos & 7
        val = int(src[byte_idx]) << 16
        if byte_idx + 1 < n:
            val |= int(src[byte_idx + 1]) << 8
        if byte_idx + 2 < n:
            val |= int(src[byte_idx + 2])
        code = (val >> (24 - bit_off - code_size)) & ((1 << code_size) - 1)
        bit_pos += code_size

        if code == 256:  # CLEAR
            code_size = 9
            next_code = 258
            old_code = -1
            continue
        if code == 257:  # EOI
            break

        if old_code == -1:
            if code < 256:
                if out_pos < expected_len:
                    out[out_pos] = code
                    out_pos += 1
                old_code = code
            continue

        sp = 0
        if code < next_code:
            cur = code
            while cur >= 0:
                stack[sp] = suffix[cur]
                sp += 1
                cur = prefix[cur]
            fb = first_byte[code]
        elif code == next_code:
            fb = first_byte[old_code]
            stack[sp] = fb
            sp += 1
            cur = old_code
            while cur >= 0:
                stack[sp] = suffix[cur]
                sp += 1
                cur = prefix[cur]
        else:
            break

        while sp > 0:
            sp -= 1
            if out_pos < expected_len:
                out[out_pos] = stack[sp]
                out_pos += 1

        if next_code < 4096:
            prefix[next_code] = old_code
            suffix[next_code] = fb
            first_byte[next_code] = first_byte[old_code]
            next_code += 1
            if next_code == 511:
                code_size = 10
            elif next_code == 1023:
                code_size = 11
            elif next_code == 2047:
                code_size = 12
        old_code = code

    return out[:out_pos]


def _lzw_decode_python(src_bytes: bytes, expected_len: int) -> bytes:
    """Pure-Python TIFF 6.0 MSB-first LZW decoder (used when Numba is unavailable)."""
    table: List[bytes] = [bytes([i]) for i in range(256)] + [b"", b""]
    out = bytearray()
    n = len(src_bytes)
    bit_pos = 0
    total_bits = n * 8
    code_size = 9
    old_entry = b""

    while bit_pos + code_size <= total_bits:
        byte_idx = bit_pos >> 3
        bit_off = bit_pos & 7
        val = src_bytes[byte_idx] << 16
        if byte_idx + 1 < n:
            val |= src_bytes[byte_idx + 1] << 8
        if byte_idx + 2 < n:
            val |= src_bytes[byte_idx + 2]
        code = (val >> (24 - bit_off - code_size)) & ((1 << code_size) - 1)
        bit_pos += code_size

        if code == 256:
            table = [bytes([i]) for i in range(256)] + [b"", b""]
            code_size = 9
            old_entry = b""
            continue
        if code == 257:
            break

        if not old_entry:
            entry = table[code]
            out.extend(entry)
            old_entry = entry
            continue

        if code < len(table):
            entry = table[code]
        elif code == len(table):
            entry = old_entry + old_entry[:1]
        else:
            break

        out.extend(entry)
        if len(table) < 4096:
            table.append(old_entry + entry[:1])
            lt = len(table)
            if lt == 511:
                code_size = 10
            elif lt == 1023:
                code_size = 11
            elif lt == 2047:
                code_size = 12
        old_entry = entry

    return bytes(out[:expected_len])


def decode_lzw(raw: bytes, expected_len: int) -> bytes:
    if HAS_NUMBA:
        arr = np.frombuffer(raw, dtype=np.uint8)
        return _lzw_decode_numba(arr, expected_len).tobytes()
    return _lzw_decode_python(raw, expected_len)


def decode_packbits(raw: bytes, expected_len: int) -> bytes:
    out = bytearray()
    i = 0
    n = len(raw)
    while i < n and len(out) < expected_len:
        b = raw[i]
        i += 1
        if b < 128:
            cnt = b + 1
            out.extend(raw[i:i + cnt])
            i += cnt
        elif b > 128:
            cnt = 257 - b
            if i < n:
                out.extend(bytes([raw[i]]) * cnt)
                i += 1
    return bytes(out[:expected_len])


def _apply_predictor(arr: np.ndarray, predictor: int, endian: str) -> np.ndarray:
    """Undo TIFF predictor (2 = horizontal diff, 3 = floating-point diff)."""
    if predictor == 1:
        return arr
    if predictor == 2:
        return np.cumsum(arr, axis=-1, dtype=arr.dtype)
    if predictor == 3:
        # Floating-point horizontal differencing operates on byte planes
        h, w = arr.shape
        itemsize = arr.dtype.itemsize
        raw_u8 = np.frombuffer(arr.tobytes(), dtype=np.uint8).reshape(h, itemsize, w)
        raw_u8 = np.cumsum(raw_u8, axis=-1, dtype=np.uint8)
        # Re-interleave bytes (stored big-endian in TIFF predictor 3)
        inter = np.transpose(raw_u8, (0, 2, 1)).copy()
        be_dtype = arr.dtype.newbyteorder(">")
        return np.frombuffer(inter.tobytes(), dtype=be_dtype).reshape(h, w).astype(arr.dtype)
    raise ValueError(f"Unsupported TIFF predictor: {predictor}")


# =============================================================================
# 3. GeoTIFF / BigTIFF / HTTP-COG Reader
# =============================================================================

_TIFF_TYPE_SIZES = {
    1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 6: 1, 7: 1, 8: 2, 9: 4, 10: 8,
    11: 4, 12: 8, 16: 8, 17: 8, 18: 8,
}
_TIFF_TYPE_FMT = {
    1: "B", 2: "s", 3: "H", 4: "I", 6: "b", 8: "h", 9: "i",
    11: "f", 12: "d", 16: "Q", 17: "q", 18: "Q",
}


class _ByteSource:
    """Abstract random-access byte reader for local files, bytes, or HTTP Range URLs."""

    def read_range(self, offset: int, length: int) -> bytes:
        raise NotImplementedError

    def close(self) -> None:
        pass


class _FileSource(_ByteSource):
    def __init__(self, path: Union[str, Path]):
        self._f = open(path, "rb")

    def read_range(self, offset: int, length: int) -> bytes:
        self._f.seek(offset)
        return self._f.read(length)

    def close(self) -> None:
        self._f.close()


class _MemorySource(_ByteSource):
    def __init__(self, data: bytes):
        self._mv = memoryview(data)

    def read_range(self, offset: int, length: int) -> bytes:
        return self._mv[offset:offset + length].tobytes()


class _HttpRangeSource(_ByteSource):
    def __init__(self, url: str, retries: int = 5, timeout: int = 60):
        self.url = url
        self.retries = retries
        self.timeout = timeout
        self.bytes_fetched = 0

    def read_range(self, offset: int, length: int) -> bytes:
        if length <= 0:
            return b""
        end = offset + length - 1
        for attempt in range(self.retries):
            try:
                req = urllib.request.Request(
                    self.url,
                    headers={
                        "Range": f"bytes={offset}-{end}",
                        "User-Agent": "PC-6120-COG-Reader/1.0",
                    },
                )
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = resp.read()
                self.bytes_fetched += len(data)
                return data
            except Exception as exc:
                if attempt == self.retries - 1:
                    raise
                time.sleep(min(20, 1.5 ** (attempt + 1)))
        return b""


class GeoTIFF:
    """Pure-Python/NumPy GeoTIFF & BigTIFF reader supporting local files, bytes, and HTTP COGs."""

    def __init__(self, source: Union[str, Path, bytes]):
        if isinstance(source, bytes):
            self._src: _ByteSource = _MemorySource(source)
            self._prefetch = None
        elif isinstance(source, str) and source.startswith(("http://", "https://")):
            self._src = _HttpRangeSource(source)
            # Prefetch initial 64 KB for COG header & IFD
            self._prefetch = self._src.read_range(0, 65536)
        else:
            self._src = _FileSource(source)
            self._prefetch = None

        hdr = self._read(0, 16)
        if hdr[:2] == b"II":
            self.endian = "<"
        elif hdr[:2] == b"MM":
            self.endian = ">"
        else:
            raise ValueError(f"Not a TIFF file (magic={hdr[:4]!r})")

        self.version = struct.unpack(self.endian + "H", hdr[2:4])[0]
        self.is_bigtiff = (self.version == 43)
        if self.version not in (42, 43):
            raise ValueError(f"Unsupported TIFF version: {self.version}")

        if not self.is_bigtiff:
            ifd_off = struct.unpack(self.endian + "I", hdr[4:8])[0]
        else:
            ifd_off = struct.unpack(self.endian + "Q", hdr[8:16])[0]

        self.tags = self._parse_ifd(ifd_off)

        self.width = int(self._tag_scalar(256))
        self.height = int(self._tag_scalar(257))
        self.bits_per_sample = int(self._tag_scalar(258, 8))
        self.compression = int(self._tag_scalar(259, 1))
        self.samples_per_pixel = int(self._tag_scalar(277, 1))
        self.predictor = int(self._tag_scalar(317, 1))
        self.sample_format = int(self._tag_scalar(339, 1))

        self.dtype = self._resolve_dtype()

        # Layout: tiled vs striped
        if 322 in self.tags and 323 in self.tags:
            self.is_tiled = True
            self.tile_w = int(self._tag_scalar(322))
            self.tile_h = int(self._tag_scalar(323))
            self.offsets = self._tag_array(324)
            self.byte_counts = self._tag_array(325)
            self.tiles_across = (self.width + self.tile_w - 1) // self.tile_w
            self.tiles_down = (self.height + self.tile_h - 1) // self.tile_h
        else:
            self.is_tiled = False
            self.rows_per_strip = int(self._tag_scalar(278, self.height))
            self.offsets = self._tag_array(273)
            self.byte_counts = self._tag_array(279)

        # Georeferencing
        self.pixel_scale = self._tag_array(33550) if 33550 in self.tags else None
        self.tiepoint = self._tag_array(33922) if 33922 in self.tags else None
        self.geo_double_params = self._tag_array(34736) if 34736 in self.tags else None
        self.geo_ascii_params = self._tag_string(34737) if 34737 in self.tags else ""
        self.nodata_str = self._tag_string(42113) if 42113 in self.tags else None
        self.nodata: Optional[float] = None
        if self.nodata_str is not None:
            s = self.nodata_str.strip("\x00 ").strip()
            if s:
                try:
                    self.nodata = float(s)
                except ValueError:
                    self.nodata = None

        if self.pixel_scale is not None and self.tiepoint is not None:
            self.dx = float(self.pixel_scale[0])
            self.dy = float(self.pixel_scale[1])
            self.x0 = float(self.tiepoint[3]) - float(self.tiepoint[0]) * self.dx
            self.y0 = float(self.tiepoint[4]) + float(self.tiepoint[1]) * self.dy
        else:
            self.dx = self.dy = 1.0
            self.x0 = self.y0 = 0.0

    def close(self) -> None:
        self._src.close()

    def __enter__(self) -> "GeoTIFF":
        return self

    def __exit__(self, *args) -> None:
        self.close()

    def _read(self, offset: int, length: int) -> bytes:
        if self._prefetch is not None and offset + length <= len(self._prefetch):
            return self._prefetch[offset:offset + length]
        return self._src.read_range(offset, length)

    def _parse_ifd(self, ifd_off: int) -> Dict[int, Tuple[int, int, bytes]]:
        tags: Dict[int, Tuple[int, int, bytes]] = {}
        if not self.is_bigtiff:
            n_ent = struct.unpack(self.endian + "H", self._read(ifd_off, 2))[0]
            raw = self._read(ifd_off + 2, n_ent * 12)
            for i in range(n_ent):
                p = i * 12
                tag, typ, cnt = struct.unpack(self.endian + "HHI", raw[p:p + 8])
                val_bytes = raw[p + 8:p + 12]
                tags[tag] = (typ, cnt, val_bytes)
        else:
            n_ent = struct.unpack(self.endian + "Q", self._read(ifd_off, 8))[0]
            raw = self._read(ifd_off + 8, n_ent * 20)
            for i in range(n_ent):
                p = i * 20
                tag, typ, cnt = struct.unpack(self.endian + "HHQ", raw[p:p + 12])
                val_bytes = raw[p + 12:p + 20]
                tags[tag] = (typ, cnt, val_bytes)
        return tags

    def _read_tag_raw(self, tag: int) -> Tuple[int, int, bytes]:
        typ, cnt, val_bytes = self.tags[tag]
        sz = _TIFF_TYPE_SIZES[typ] * cnt
        inline_limit = 8 if self.is_bigtiff else 4
        if sz <= inline_limit:
            return typ, cnt, val_bytes[:sz]
        off_fmt = self.endian + ("Q" if self.is_bigtiff else "I")
        off = struct.unpack(off_fmt, val_bytes)[0]
        return typ, cnt, self._read(off, sz)

    def _tag_scalar(self, tag: int, default=None):
        if tag not in self.tags:
            return default
        typ, cnt, raw = self._read_tag_raw(tag)
        fmt = _TIFF_TYPE_FMT[typ]
        return struct.unpack(self.endian + fmt, raw[:_TIFF_TYPE_SIZES[typ]])[0]

    def _tag_array(self, tag: int) -> np.ndarray:
        typ, cnt, raw = self._read_tag_raw(tag)
        np_map = {
            1: "u1", 3: "u2", 4: "u4", 6: "i1", 8: "i2", 9: "i4",
            11: "f4", 12: "f8", 16: "u8", 17: "i8", 18: "u8",
        }
        dt = np.dtype(self.endian + np_map[typ])
        return np.frombuffer(raw, dtype=dt, count=cnt).copy()

    def _tag_string(self, tag: int) -> str:
        _, _, raw = self._read_tag_raw(tag)
        return raw.decode("latin1", errors="replace")

    def _resolve_dtype(self) -> np.dtype:
        b = self.bits_per_sample
        sf = self.sample_format
        if sf == 1:
            code = f"u{b // 8}"
        elif sf == 2:
            code = f"i{b // 8}"
        elif sf == 3:
            code = f"f{b // 8}"
        else:
            raise ValueError(f"Unsupported SampleFormat={sf}, BitsPerSample={b}")
        return np.dtype(self.endian + code)

    def _decompress_chunk(self, raw: bytes, h: int, w: int) -> np.ndarray:
        expected = h * w * self.dtype.itemsize
        if self.compression == 1:
            dec = raw
        elif self.compression in (8, 32946):
            dec = zlib.decompress(raw)
        elif self.compression == 5:
            dec = decode_lzw(raw, expected)
        elif self.compression == 32773:
            dec = decode_packbits(raw, expected)
        else:
            raise ValueError(f"Unsupported TIFF compression: {self.compression}")
        arr = np.frombuffer(dec[:expected], dtype=self.dtype).reshape(h, w)
        if self.predictor != 1:
            arr = _apply_predictor(arr, self.predictor, self.endian)
        return arr

    def read_window(self, r0: int, r1: int, c0: int, c1: int) -> np.ndarray:
        """Read pixel window [r0:r1, c0:c1] efficiently, fetching only intersecting tiles/strips."""
        r0 = max(0, int(r0))
        r1 = min(self.height, int(r1))
        c0 = max(0, int(c0))
        c1 = min(self.width, int(c1))
        out = np.zeros((r1 - r0, c1 - c0), dtype=self.dtype)

        if self.is_tiled:
            tr0 = r0 // self.tile_h
            tr1 = (r1 - 1) // self.tile_h
            tc0 = c0 // self.tile_w
            tc1 = (c1 - 1) // self.tile_w
            is_http = isinstance(self._src, _HttpRangeSource)

            for tr in range(tr0, tr1 + 1):
                # Coalesce contiguous tiles along each tile row for fast HTTP COG fetches
                if is_http:
                    non_empty = [
                        (tc, int(self.offsets[tr * self.tiles_across + tc]),
                         int(self.byte_counts[tr * self.tiles_across + tc]))
                        for tc in range(tc0, tc1 + 1)
                        if self.byte_counts[tr * self.tiles_across + tc] > 0
                    ]
                    if not non_empty:
                        continue
                    # Group tiles into spans with <= 256 KB gaps to minimize HTTP round-trips
                    groups: List[List[Tuple[int, int, int]]] = [[non_empty[0]]]
                    for item in non_empty[1:]:
                        prev_tc, prev_off, prev_bc = groups[-1][-1]
                        if item[1] >= prev_off + prev_bc and (item[1] - (prev_off + prev_bc)) <= 262144 and (item[1] + item[2] - groups[-1][0][1]) <= (16 << 20):
                            groups[-1].append(item)
                        else:
                            groups.append([item])
                    for grp in groups:
                        g_start = grp[0][1]
                        g_end = max(off + bc for _, off, bc in grp)
                        buf = self._src.read_range(g_start, g_end - g_start)
                        for tc, off, bc in grp:
                            raw = buf[off - g_start:off - g_start + bc]
                            tile = self._decompress_chunk(raw, self.tile_h, self.tile_w)
                            yr0 = max(r0, tr * self.tile_h)
                            yr1 = min(r1, (tr + 1) * self.tile_h)
                            xc0 = max(c0, tc * self.tile_w)
                            xc1 = min(c1, (tc + 1) * self.tile_w)
                            out[yr0 - r0:yr1 - r0, xc0 - c0:xc1 - c0] = tile[
                                yr0 - tr * self.tile_h:yr1 - tr * self.tile_h,
                                xc0 - tc * self.tile_w:xc1 - tc * self.tile_w,
                            ]
                else:
                    for tc in range(tc0, tc1 + 1):
                        idx = tr * self.tiles_across + tc
                        bc = int(self.byte_counts[idx])
                        if bc == 0:
                            continue
                        raw = self._src.read_range(int(self.offsets[idx]), bc)
                        tile = self._decompress_chunk(raw, self.tile_h, self.tile_w)
                        yr0 = max(r0, tr * self.tile_h)
                        yr1 = min(r1, (tr + 1) * self.tile_h)
                        xc0 = max(c0, tc * self.tile_w)
                        xc1 = min(c1, (tc + 1) * self.tile_w)
                        out[yr0 - r0:yr1 - r0, xc0 - c0:xc1 - c0] = tile[
                            yr0 - tr * self.tile_h:yr1 - tr * self.tile_h,
                            xc0 - tc * self.tile_w:xc1 - tc * self.tile_w,
                        ]
        else:
            s0 = r0 // self.rows_per_strip
            s1 = (r1 - 1) // self.rows_per_strip
            for s in range(s0, s1 + 1):
                sr0 = s * self.rows_per_strip
                sh = min(self.rows_per_strip, self.height - sr0)
                bc = int(self.byte_counts[s])
                if bc == 0:
                    continue
                raw = self._src.read_range(int(self.offsets[s]), bc)
                strip = self._decompress_chunk(raw, sh, self.width)
                yr0 = max(r0, sr0)
                yr1 = min(r1, sr0 + sh)
                out[yr0 - r0:yr1 - r0, :] = strip[yr0 - sr0:yr1 - sr0, c0:c1]

        return out

    def read_all(self) -> np.ndarray:
        return self.read_window(0, self.height, 0, self.width)


# =============================================================================
# 4. Pure-Python ESRI Shapefile (.shp) + dBASE (.dbf) Reader
# =============================================================================

def read_dbf_columns(dbf_bytes: bytes, cols: Sequence[str]) -> Dict[str, List[str]]:
    """Read selected string/numeric fields from a DBF binary buffer."""
    nrec, hlen, rlen = struct.unpack("<IHH", dbf_bytes[4:12])
    fields = []
    off = 32
    pos = 1  # byte 0 of each record is deletion flag
    while dbf_bytes[off] != 0x0D:
        name = dbf_bytes[off:off + 11].split(b"\x00", 1)[0].decode("ascii")
        flen = dbf_bytes[off + 16]
        fields.append((name, pos, flen))
        pos += flen
        off += 32

    wanted = [(name, p, l) for name, p, l in fields if name in cols]
    out: Dict[str, List[str]] = {c: [] for c in cols}
    mv = memoryview(dbf_bytes)
    base = hlen
    for i in range(nrec):
        rec = mv[base + i * rlen: base + (i + 1) * rlen]
        for name, p, l in wanted:
            out[name].append(rec[p:p + l].tobytes().decode("latin1").strip())
    return out


def iter_shp_polygons(shp_bytes: bytes):
    """
    Yield (bbox, parts_idx, xy_array) for each record in a Polygon shapefile (.shp).
    bbox = (xmin, ymin, xmax, ymax); parts_idx = int32 array of ring start indices;
    xy_array = float64 (n_pts, 2) array of (lon, lat). Null shapes yield None.
    """
    mv = memoryview(shp_bytes)
    pos = 100
    total = len(shp_bytes)
    while pos + 8 <= total:
        _, clen_words = struct.unpack(">II", mv[pos:pos + 8])
        pos += 8
        rec_end = pos + clen_words * 2
        stype = struct.unpack("<I", mv[pos:pos + 4])[0]
        if stype == 0:
            yield None
        elif stype in (5, 15, 25):  # Polygon, PolygonZ, PolygonM
            xmin, ymin, xmax, ymax = struct.unpack("<4d", mv[pos + 4:pos + 36])
            n_parts, n_pts = struct.unpack("<II", mv[pos + 36:pos + 44])
            p_start = pos + 44
            parts = np.frombuffer(mv[p_start:p_start + 4 * n_parts], dtype="<i4")
            pts_start = p_start + 4 * n_parts
            xy = np.frombuffer(mv[pts_start:pts_start + 16 * n_pts], dtype="<f8").reshape(n_pts, 2)
            yield (xmin, ymin, xmax, ymax), parts, xy
        else:
            raise ValueError(f"Unsupported shapefile shape type: {stype}")
        pos = rec_end


def open_shapefile_zip(zip_path: Union[str, Path]) -> Tuple[bytes, bytes]:
    with zipfile.ZipFile(zip_path) as zf:
        shp_name = [n for n in zf.namelist() if n.lower().endswith(".shp")][0]
        dbf_name = [n for n in zf.namelist() if n.lower().endswith(".dbf")][0]
        return zf.read(shp_name), zf.read(dbf_name)


# =============================================================================
# 5. Exact Analytical Map Projections (Zero pyproj dependency)
# =============================================================================

_WGS84_A = 6378137.0
_WGS84_F = 1.0 / 298.257223563
_WGS84_E2 = 2.0 * _WGS84_F - _WGS84_F * _WGS84_F
_WGS84_E = math.sqrt(_WGS84_E2)

_GRS80_A = 6378137.0
_GRS80_F = 1.0 / 298.257222101
_GRS80_E2 = 2.0 * _GRS80_F - _GRS80_F * _GRS80_F
_GRS80_E = math.sqrt(_GRS80_E2)


# --- 5a. World Mollweide (EPSG:54009 / ESRI:54009, spherical R = WGS84 a) ---

def lonlat_to_mollweide(lon_deg: np.ndarray, lat_deg: np.ndarray, R: float = _WGS84_A) -> Tuple[np.ndarray, np.ndarray]:
    lon = np.deg2rad(lon_deg)
    lat = np.deg2rad(lat_deg)
    pi_sin = math.pi * np.sin(lat)
    # Initial guess and Newton-Raphson for 2*theta + sin(2*theta) = pi*sin(lat)
    theta = lat.copy()
    for _ in range(8):
        f = 2.0 * theta + np.sin(2.0 * theta) - pi_sin
        df = 2.0 + 2.0 * np.cos(2.0 * theta)
        theta = theta - f / np.maximum(df, 1e-12)
    x = (2.0 * math.sqrt(2.0) / math.pi) * R * lon * np.cos(theta)
    y = math.sqrt(2.0) * R * np.sin(theta)
    return x, y


def mollweide_to_lonlat(x: np.ndarray, y: np.ndarray, R: float = _WGS84_A) -> Tuple[np.ndarray, np.ndarray]:
    sin_t = np.clip(y / (math.sqrt(2.0) * R), -1.0, 1.0)
    theta = np.arcsin(sin_t)
    cos_t = np.cos(theta)
    lon = (math.pi * x) / (2.0 * math.sqrt(2.0) * R * np.maximum(cos_t, 1e-12))
    sin_lat = np.clip((2.0 * theta + np.sin(2.0 * theta)) / math.pi, -1.0, 1.0)
    lat = np.arcsin(sin_lat)
    return np.rad2deg(lon), np.rad2deg(lat)


# --- 5b. CONUS Albers Equal-Area Conic (EPSG:5070, GRS80) ---

def _albers_q(sin_phi: np.ndarray, e: float, e2: float) -> np.ndarray:
    esin = e * sin_phi
    return (1.0 - e2) * (sin_phi / (1.0 - esin * esin) - (1.0 / (2.0 * e)) * np.log((1.0 - esin) / (1.0 + esin)))


def _albers_m(phi: float, e2: float) -> float:
    s = math.sin(phi)
    return math.cos(phi) / math.sqrt(1.0 - e2 * s * s)


def _albers5070_constants():
    phi1 = math.radians(29.5)
    phi2 = math.radians(45.5)
    phi0 = math.radians(23.0)
    lon0 = math.radians(-96.0)
    e, e2 = _GRS80_E, _GRS80_E2
    q1 = float(_albers_q(math.sin(phi1), e, e2))
    q2 = float(_albers_q(math.sin(phi2), e, e2))
    q0 = float(_albers_q(math.sin(phi0), e, e2))
    m1 = _albers_m(phi1, e2)
    m2 = _albers_m(phi2, e2)
    n = (m1 * m1 - m2 * m2) / (q2 - q1)
    C = m1 * m1 + n * q1
    rho0 = _GRS80_A * math.sqrt(C - n * q0) / n
    return lon0, n, C, rho0, e, e2, _GRS80_A


_ALB5070 = _albers5070_constants()


def lonlat_to_albers5070(lon_deg: np.ndarray, lat_deg: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    lon0, n, C, rho0, e, e2, a = _ALB5070
    lon = np.deg2rad(lon_deg)
    lat = np.deg2rad(lat_deg)
    q = _albers_q(np.sin(lat), e, e2)
    rho = a * np.sqrt(np.maximum(C - n * q, 0.0)) / n
    theta = n * (lon - lon0)
    x = rho * np.sin(theta)
    y = rho0 - rho * np.cos(theta)
    return x, y


def albers5070_to_lonlat(x: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    lon0, n, C, rho0, e, e2, a = _ALB5070
    dy = rho0 - y
    rho = np.hypot(x, dy)
    theta = np.arctan2(x, dy)
    q = (C - (rho * n / a) ** 2) / n
    lon = lon0 + theta / n
    # Iterative inverse of q(phi)
    phi = np.arcsin(np.clip(q / 2.0, -1.0, 1.0))
    for _ in range(6):
        s = np.sin(phi)
        c = np.cos(phi)
        es = e * s
        om = 1.0 - es * es
        q_cur = (1.0 - e2) * (s / om - (1.0 / (2.0 * e)) * np.log((1.0 - es) / (1.0 + es)))
        dphi = (om * om) / (2.0 * np.maximum(c, 1e-12)) * ((q - q_cur) / (1.0 - e2))
        phi = phi + dphi
    return np.rad2deg(lon), np.rad2deg(phi)


# --- 5c. Vulcan v4.0 Lambert Conformal Conic 2SP (WGS84, 33/45/40/-97) ---

def _lcc_t(phi: np.ndarray, e: float) -> np.ndarray:
    s = np.sin(phi)
    return np.tan(math.pi / 4.0 - phi / 2.0) / (((1.0 - e * s) / (1.0 + e * s)) ** (e / 2.0))


def _vulcan_lcc_constants():
    phi1 = math.radians(33.0)
    phi2 = math.radians(45.0)
    phi0 = math.radians(40.0)
    lon0 = math.radians(-97.0)
    e, e2, a = _WGS84_E, _WGS84_E2, _WGS84_A
    m1 = _albers_m(phi1, e2)
    m2 = _albers_m(phi2, e2)
    t1 = float(_lcc_t(phi1, e))
    t2 = float(_lcc_t(phi2, e))
    t0 = float(_lcc_t(phi0, e))
    n = (math.log(m1) - math.log(m2)) / (math.log(t1) - math.log(t2))
    F = m1 / (n * (t1 ** n))
    rho0 = a * F * (t0 ** n)
    return lon0, n, F, rho0, e, e2, a


_VLCC = _vulcan_lcc_constants()


def lonlat_to_vulcan_lcc(lon_deg: np.ndarray, lat_deg: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    lon0, n, F, rho0, e, _, a = _VLCC
    lon = np.deg2rad(lon_deg)
    lat = np.deg2rad(lat_deg)
    t = _lcc_t(lat, e)
    rho = a * F * (t ** n)
    theta = n * (lon - lon0)
    x = rho * np.sin(theta)
    y = rho0 - rho * np.cos(theta)
    return x, y


def vulcan_lcc_to_lonlat(x: np.ndarray, y: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    lon0, n, F, rho0, e, _, a = _VLCC
    dy = rho0 - y
    rho = np.hypot(x, dy)
    theta = np.arctan2(x, dy)
    t = (rho / (a * F)) ** (1.0 / n)
    lon = lon0 + theta / n
    phi = math.pi / 2.0 - 2.0 * np.arctan(t)
    for _ in range(7):
        s = np.sin(phi)
        phi = math.pi / 2.0 - 2.0 * np.arctan(t * (((1.0 - e * s) / (1.0 + e * s)) ** (e / 2.0)))
    return np.rad2deg(lon), np.rad2deg(phi)


def vulcan_lcc_cell_area_km2(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Exact ground area (km^2) of a 1 km x 1 km Vulcan LCC cell: A = 1 / k(phi)^2."""
    lon0, n, F, rho0, e, e2, a = _VLCC
    _, lat_deg = vulcan_lcc_to_lonlat(x, y)
    phi = np.deg2rad(lat_deg)
    s = np.sin(phi)
    m = np.cos(phi) / np.sqrt(1.0 - e2 * s * s)
    t = _lcc_t(phi, e)
    k = (F * n * (t ** n)) / m
    return 1.0 / (k * k)


# --- 5d. Equi7 North America Azimuthal Equidistant (WGS84, Vincenty geodesic) ---

_EQUI7_LAT0 = math.radians(52.0)
_EQUI7_LON0 = math.radians(-97.5)
_EQUI7_X0 = 8264722.17686
_EQUI7_Y0 = 4867518.35323


def lonlat_to_equi7_na(lon_deg: np.ndarray, lat_deg: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """WGS84 ellipsoidal Azimuthal Equidistant (Equi7 NA) via vectorized Vincenty inverse."""
    a, f = _WGS84_A, _WGS84_F
    b = a * (1.0 - f)
    phi1 = _EQUI7_LAT0
    U1 = math.atan((1.0 - f) * math.tan(phi1))
    sinU1, cosU1 = math.sin(U1), math.cos(U1)

    phi2 = np.deg2rad(lat_deg)
    L = np.deg2rad(lon_deg) - _EQUI7_LON0
    U2 = np.arctan((1.0 - f) * np.tan(phi2))
    sinU2, cosU2 = np.sin(U2), np.cos(U2)

    lam = L.copy()
    for _ in range(10):
        sin_lam = np.sin(lam)
        cos_lam = np.cos(lam)
        sin_sig = np.hypot(cosU2 * sin_lam, cosU1 * sinU2 - sinU1 * cosU2 * cos_lam)
        cos_sig = sinU1 * sinU2 + cosU1 * cosU2 * cos_lam
        sig = np.arctan2(sin_sig, cos_sig)
        sin_alpha = np.where(sin_sig > 1e-15, cosU1 * cosU2 * sin_lam / np.maximum(sin_sig, 1e-15), 0.0)
        cos2_alpha = 1.0 - sin_alpha * sin_alpha
        cos_2sm = np.where(cos2_alpha > 1e-15, cos_sig - 2.0 * sinU1 * sinU2 / np.maximum(cos2_alpha, 1e-15), 0.0)
        C = (f / 16.0) * cos2_alpha * (4.0 + f * (4.0 - 3.0 * cos2_alpha))
        lam_new = L + (1.0 - C) * f * sin_alpha * (
            sig + C * sin_sig * (cos_2sm + C * cos_sig * (-1.0 + 2.0 * cos_2sm * cos_2sm))
        )
        if np.max(np.abs(lam_new - lam)) < 1e-12:
            lam = lam_new
            break
        lam = lam_new

    u2 = cos2_alpha * (a * a - b * b) / (b * b)
    A = 1.0 + (u2 / 16384.0) * (4096.0 + u2 * (-768.0 + u2 * (320.0 - 175.0 * u2)))
    B = (u2 / 1024.0) * (256.0 + u2 * (-128.0 + u2 * (74.0 - 47.0 * u2)))
    d_sig = B * sin_sig * (
        cos_2sm + (B / 4.0) * (
            cos_sig * (-1.0 + 2.0 * cos_2sm * cos_2sm)
            - (B / 6.0) * cos_2sm * (-3.0 + 4.0 * sin_sig * sin_sig) * (-3.0 + 4.0 * cos_2sm * cos_2sm)
        )
    )
    s = b * A * (sig - d_sig)
    az1 = np.arctan2(cosU2 * np.sin(lam), cosU1 * sinU2 - sinU1 * cosU2 * np.cos(lam))
    x = _EQUI7_X0 + s * np.sin(az1)
    y = _EQUI7_Y0 + s * np.cos(az1)
    return x, y


# =============================================================================
# 6. Fast Scanline Polygon Rasterizer & Sub-Pixel Block Apportionment
# =============================================================================

@njit(cache=True)
def _scanline_fill_poly(
    grid: np.ndarray,
    val: int,
    px: np.ndarray,
    py: np.ndarray,
    parts: np.ndarray,
    x0: float,
    y0: float,
    dx: float,
    dy: float,
) -> None:
    """Fill a multi-ring polygon into integer grid using exact scanline even-odd rule at pixel centers."""
    H, W = grid.shape
    n_pts = px.shape[0]
    n_parts = parts.shape[0]

    # Per-ring y-bounds for fast scanline skipping
    r_ymin = np.empty(n_parts, dtype=np.float64)
    r_ymax = np.empty(n_parts, dtype=np.float64)
    xmin = px[0]
    xmax = px[0]
    ymin = py[0]
    ymax = py[0]
    for p in range(n_parts):
        s = parts[p]
        e = parts[p + 1] if p + 1 < n_parts else n_pts
        lymin = py[s]
        lymax = py[s]
        for i in range(s, e):
            vx = px[i]
            vy = py[i]
            if vx < xmin: xmin = vx
            if vx > xmax: xmax = vx
            if vy < lymin: lymin = vy
            if vy > lymax: lymax = vy
        r_ymin[p] = lymin
        r_ymax[p] = lymax
        if lymin < ymin: ymin = lymin
        if lymax > ymax: ymax = lymax

    r_start = int(math.floor((y0 - ymax) / dy))
    r_end = int(math.ceil((y0 - ymin) / dy))
    if r_start < 0: r_start = 0
    if r_end > H: r_end = H
    if r_start >= r_end:
        return
    if xmax < x0 or xmin > x0 + W * dx:
        return

    xs_buf = np.empty(max(256, n_pts), dtype=np.float64)

    for r in range(r_start, r_end):
        yc = y0 - (r + 0.5) * dy
        n_int = 0
        for p in range(n_parts):
            if yc < r_ymin[p] or yc > r_ymax[p]:
                continue
            s = parts[p]
            e = parts[p + 1] if p + 1 < n_parts else n_pts
            for i in range(s, e - 1):
                y1 = py[i]
                y2 = py[i + 1]
                if (y1 <= yc and y2 > yc) or (y2 <= yc and y1 > yc):
                    t = (yc - y1) / (y2 - y1)
                    xs_buf[n_int] = px[i] + t * (px[i + 1] - px[i])
                    n_int += 1
        if n_int < 2:
            continue
        for i in range(1, n_int):
            key = xs_buf[i]
            j = i - 1
            while j >= 0 and xs_buf[j] > key:
                xs_buf[j + 1] = xs_buf[j]
                j -= 1
            xs_buf[j + 1] = key
        for k in range(0, n_int - 1, 2):
            x_left = xs_buf[k]
            x_right = xs_buf[k + 1]
            c_start = int(math.ceil((x_left - x0) / dx - 0.5))
            c_end = int(math.floor((x_right - x0) / dx - 0.5))
            if c_start < 0: c_start = 0
            if c_end >= W: c_end = W - 1
            for c in range(c_start, c_end + 1):
                grid[r, c] = val


def reproject_conservative_splat(
    src_arr: np.ndarray,
    src_x0: float,
    src_y0: float,
    src_dx: float,
    src_dy: float,
    src_to_lonlat,
    lonlat_to_dst,
    dst_shape: Tuple[int, int],
    dst_x0: float,
    dst_y0: float,
    dst_dx: float,
    dst_dy: float,
    sub: int = 2,
    nodata_mask: Optional[np.ndarray] = None,
) -> np.ndarray:
    """
    Mass-conserving reprojection of an extensive raster (population, area, volume, mass)
    from a source grid onto a destination grid via sub x sub sub-cell splatting.
    Every positive source cell's value is split equally among its sub*sub sub-cell centers
    and accumulated into the destination cells they project into.
    """
    H_s, W_s = src_arr.shape
    H_d, W_d = dst_shape
    out = np.zeros((H_d, W_d), dtype=np.float64)
    if nodata_mask is None:
        valid = np.isfinite(src_arr) & (src_arr > 0)
    else:
        valid = (~nodata_mask) & np.isfinite(src_arr) & (src_arr > 0)
    rr, cc = np.nonzero(valid)
    if rr.size == 0:
        return out.astype(np.float32)
    vals = src_arr[rr, cc].astype(np.float64) / float(sub * sub)

    # Process in chunks to keep memory modest
    chunk = 500_000
    offs = (np.arange(sub, dtype=np.float64) + 0.5) / sub
    for i0 in range(0, rr.size, chunk):
        r_c = rr[i0:i0 + chunk].astype(np.float64)
        c_c = cc[i0:i0 + chunk].astype(np.float64)
        v_c = vals[i0:i0 + chunk]
        for oy in offs:
            ys = src_y0 - (r_c + oy) * src_dy
            for ox in offs:
                xs = src_x0 + (c_c + ox) * src_dx
                lon, lat = src_to_lonlat(xs, ys)
                xd, yd = lonlat_to_dst(lon, lat)
                dc = np.floor((xd - dst_x0) / dst_dx).astype(np.int64)
                dr = np.floor((dst_y0 - yd) / dst_dy).astype(np.int64)
                ok = (dr >= 0) & (dr < H_d) & (dc >= 0) & (dc < W_d)
                if np.any(ok):
                    np.add.at(out, (dr[ok], dc[ok]), v_c[ok])
    return out.astype(np.float32)


@njit(cache=True)
def _apportion_block_subpixel(
    pop_grid: np.ndarray,
    hu_grid: np.ndarray,
    pop_val: float,
    hu_val: float,
    px: np.ndarray,
    py: np.ndarray,
    parts: np.ndarray,
    x0: float,
    y0: float,
    dx: float,
    dy: float,
    sub: int,
) -> int:
    """
    Conservatively apportion (pop_val, hu_val) of one polygon onto grid cells by exact
    sub-pixel scanline area weighting (sub x sub samples per grid cell).
    Returns 1 if apportioned via scanline, 0 if fell back to polygon centroid (tiny sliver).
    """
    H, W = pop_grid.shape
    n_pts = px.shape[0]
    n_parts = parts.shape[0]

    xmin = px[0]; xmax = px[0]; ymin = py[0]; ymax = py[0]
    for i in range(1, n_pts):
        if px[i] < xmin: xmin = px[i]
        if px[i] > xmax: xmax = px[i]
        if py[i] < ymin: ymin = py[i]
        if py[i] > ymax: ymax = py[i]

    c_min = int(math.floor((xmin - x0) / dx))
    c_max = int(math.floor((xmax - x0) / dx))
    r_min = int(math.floor((y0 - ymax) / dy))
    r_max = int(math.floor((y0 - ymin) / dy))

    # Fast path: entire block lies inside one grid cell (handles >90% of Census blocks!)
    if c_min == c_max and r_min == r_max:
        if 0 <= r_min < H and 0 <= c_min < W:
            pop_grid[r_min, c_min] += pop_val
            hu_grid[r_min, c_min] += hu_val
        return 1

    # Clip to grid
    if c_max < 0 or c_min >= W or r_max < 0 or r_min >= H:
        return 0
    if c_min < 0: c_min = 0
    if c_max >= W: c_max = W - 1
    if r_min < 0: r_min = 0
    if r_max >= H: r_max = H - 1

    nr = r_max - r_min + 1
    nc = c_max - c_min + 1
    # Adaptive sub-pixel factor: finer for small blocks, bounded for huge rural blocks
    s_eff = sub
    if nr * nc > 400:
        s_eff = 2
    elif nr * nc > 64:
        s_eff = 4

    counts = np.zeros((nr, nc), dtype=np.int32)
    total_hits = 0
    sub_dy = dy / s_eff
    sub_dx = dx / s_eff
    xs_buf = np.empty(max(64, n_pts), dtype=np.float64)

    sr_total = nr * s_eff
    for sr in range(sr_total):
        yc = y0 - (r_min * s_eff + sr + 0.5) * sub_dy
        if yc < ymin or yc > ymax:
            continue
        n_int = 0
        for p in range(n_parts):
            s = parts[p]
            e = parts[p + 1] if p + 1 < n_parts else n_pts
            for i in range(s, e - 1):
                y1 = py[i]
                y2 = py[i + 1]
                if (y1 <= yc and y2 > yc) or (y2 <= yc and y1 > yc):
                    t = (yc - y1) / (y2 - y1)
                    xs_buf[n_int] = px[i] + t * (px[i + 1] - px[i])
                    n_int += 1
        if n_int < 2:
            continue
        for i in range(1, n_int):
            key = xs_buf[i]
            j = i - 1
            while j >= 0 and xs_buf[j] > key:
                xs_buf[j + 1] = xs_buf[j]
                j -= 1
            xs_buf[j + 1] = key
        r_loc = sr // s_eff
        for k in range(0, n_int - 1, 2):
            xl = xs_buf[k]
            xr = xs_buf[k + 1]
            sc0 = int(math.ceil((xl - x0) / sub_dx - 0.5)) - c_min * s_eff
            sc1 = int(math.floor((xr - x0) / sub_dx - 0.5)) - c_min * s_eff
            if sc0 < 0: sc0 = 0
            if sc1 >= nc * s_eff: sc1 = nc * s_eff - 1
            for sc in range(sc0, sc1 + 1):
                counts[r_loc, sc // s_eff] += 1
                total_hits += 1

    if total_hits > 0:
        inv = 1.0 / total_hits
        for r_loc in range(nr):
            for c_loc in range(nc):
                cnt = counts[r_loc, c_loc]
                if cnt > 0:
                    w = cnt * inv
                    pop_grid[r_min + r_loc, c_min + c_loc] += pop_val * w
                    hu_grid[r_min + r_loc, c_min + c_loc] += hu_val * w
        return 1

    # Fallback for ultra-thin sliver polygons missed at sub-pixel centers: bounding-box midpoint
    cx = 0.5 * (xmin + xmax)
    cy = 0.5 * (ymin + ymax)
    c_mid = int(math.floor((cx - x0) / dx))
    r_mid = int(math.floor((y0 - cy) / dy))
    if 0 <= r_mid < H and 0 <= c_mid < W:
        pop_grid[r_mid, c_mid] += pop_val
        hu_grid[r_mid, c_mid] += hu_val
    return 0


# Standard 49 CONUS state FIPS codes (48 contiguous states + DC)
CONUS_FIPS = [
    "01", "04", "05", "06", "08", "09", "10", "11", "12", "13",
    "16", "17", "18", "19", "20", "21", "22", "23", "24", "25",
    "26", "27", "28", "29", "30", "31", "32", "33", "34", "35",
    "36", "37", "38", "39", "40", "41", "42", "44", "45", "46",
    "47", "48", "49", "50", "51", "53", "54", "55", "56",
]


def rasterize_state_mask(
    state_zip: Union[str, Path],
    proj_fn,
    shape: Tuple[int, int],
    x0: float,
    y0: float,
    dx: float,
    dy: float,
) -> np.ndarray:
    """Rasterize 49 CONUS states (FIPS codes as uint8) onto a target grid."""
    shp_bytes, dbf_bytes = open_shapefile_zip(state_zip)
    fips_list = read_dbf_columns(dbf_bytes, ["STATEFP"])["STATEFP"]
    conus_set = set(CONUS_FIPS)
    grid = np.zeros(shape, dtype=np.uint8)
    for fips, geom in zip(fips_list, iter_shp_polygons(shp_bytes)):
        if fips not in conus_set or geom is None:
            continue
        _, parts, xy = geom
        px, py = proj_fn(xy[:, 0], xy[:, 1])
        _scanline_fill_poly(
            grid, int(fips),
            np.ascontiguousarray(px, dtype=np.float64),
            np.ascontiguousarray(py, dtype=np.float64),
            np.ascontiguousarray(parts, dtype=np.int32),
            float(x0), float(y0), float(dx), float(dy),
        )
    return grid
