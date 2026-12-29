#!/usr/bin/env python3
"""
Reproducible data-extraction pipeline for Physics Commons PC-000125 (PC-125):
"Origin of the CMB quadrupole-octopole alignment and Cold Spot"

Reads the 26 public Planck PR3/PR4 and WMAP 9-yr HEALPix FITS sky maps listed in
DATA_PROVENANCE.json (18 component-separated / mask / half-mission / SEVEM-fgsub
maps + 8 raw non-foreground-subtracted Planck PR3 30-545 GHz full-mission maps)
and deterministically generates `planck_wmap_pc125_data.npz` and updates
`DATA_PROVENANCE.json`.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no astropy, no healpy).

Usage:
  # Run offline against already-downloaded FITS maps:
  python3 extract_all_maps.py --maps-dir /path/to/maps

  # Download any missing public FITS maps from ESA PLA / NASA IRSA / LAMBDA first:
  python3 extract_all_maps.py --maps-dir ./maps --download
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.request
import numpy as np
from scipy.special import sph_harm_y

HERE = os.path.dirname(os.path.abspath(__file__))

THEORY_CL_URL = (
    "https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/"
    "cosmoparams/COM_PowerSpect_CMB-base-plikHM-TTTEEE-lowl-lowE-lensing-minimum-theory_R3.01.txt"
)

# Public ESA PLA / NASA IRSA / NASA LAMBDA URLs for all 26 source FITS maps.
MAP_URLS = {
    "wmap_ilc_9yr_v5.fits": (
        "https://lambda.gsfc.nasa.gov/data/map/dr5/dfp/ilc/wmap_ilc_9yr_v5.fits"
    ),
    "mask_int_R3.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/"
        "masks/COM_Mask_CMB-common-Mask-Int_2048_R3.00.fits"
    ),
    "mask_pol_R3.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/ancillary-data/"
        "masks/COM_Mask_CMB-common-Mask-Pol_2048_R3.00.fits"
    ),
    "smica_R3_full.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/"
        "maps/component-maps/cmb/COM_CMB_IQU-smica_2048_R3.00_full.fits"
    ),
    "smica_R3_hm1.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/"
        "maps/component-maps/cmb/COM_CMB_IQU-smica_2048_R3.00_hm1.fits"
    ),
    "smica_R3_hm2.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-smica_2048_R3.00_hm2.fits"
    ),
    "smica_nosz_R3_full.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-smica-nosz_2048_R3.00_full.fits"
    ),
    "sevem_R3_full.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-sevem_2048_R3.01_full.fits"
    ),
    "sevem_R3_hm1.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-sevem_2048_R3.00_hm1.fits"
    ),
    "sevem_R3_hm2.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-sevem_2048_R3.00_hm2.fits"
    ),
    "commander_R3_full.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-commander_2048_R3.00_full.fits"
    ),
    "nilc_R3_full.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-nilc_2048_R3.00_full.fits"
    ),
    "sevem_070_R3.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-070-fgsub-sevem_1024_R3.00_full.fits"
    ),
    "sevem_100_R3.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-100-fgsub-sevem_2048_R3.00_full.fits"
    ),
    "sevem_143_R3.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-143-fgsub-sevem_2048_R3.00_full.fits"
    ),
    "sevem_217_R3.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-217-fgsub-sevem_2048_R3.00_full.fits"
    ),
    "sevem_R4_full.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-sevem_2048_R4.00.fits"
    ),
    "commander_R4_full.fits": (
        "https://pla.esac.esa.int/pla/aio/product-action?"
        "MAP.MAP_ID=COM_CMB_IQU-commander_4096_R4.00_full.fits"
    ),
    # 8 RAW (non-foreground-subtracted) Planck PR3 full-mission frequency maps:
    "raw_030_R3.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/"
        "maps/LFI_SkyMap_030_1024_R3.00_full.fits"
    ),
    "raw_044_R3.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/"
        "maps/LFI_SkyMap_044_1024_R3.00_full.fits"
    ),
    "raw_070_R3.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/"
        "maps/LFI_SkyMap_070_1024_R3.00_full.fits"
    ),
    "raw_100_R3.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/"
        "maps/HFI_SkyMap_100_2048_R3.01_full.fits"
    ),
    "raw_143_R3.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/"
        "maps/HFI_SkyMap_143_2048_R3.01_full.fits"
    ),
    "raw_217_R3.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/"
        "maps/HFI_SkyMap_217_2048_R3.01_full.fits"
    ),
    "raw_353_R3.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/"
        "maps/HFI_SkyMap_353_2048_R3.01_full.fits"
    ),
    "raw_545_R3.fits": (
        "https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/"
        "maps/HFI_SkyMap_545_2048_R3.01_full.fits"
    ),
}

# Planck 2018 I (arXiv:1807.06205) Table 4 centre/reference frequencies & beam FWHMs
RAW_BAND_SPECS = [
    ("raw_030_R3", "raw_030_R3.fits", 28.4, 32.29, "I_STOKES", "II_cov", 1e6, 1e12),
    ("raw_044_R3", "raw_044_R3.fits", 44.1, 27.94, "I_STOKES", "II_cov", 1e6, 1e12),
    ("raw_070_R3", "raw_070_R3.fits", 70.4, 13.08, "I_STOKES", "II_cov", 1e6, 1e12),
    ("raw_100_R3", "raw_100_R3.fits", 100.0, 9.66, "I_STOKES", "II_COV", 1e6, 1e12),
    ("raw_143_R3", "raw_143_R3.fits", 143.0, 7.22, "I_STOKES", "II_COV", 1e6, 1e12),
    ("raw_217_R3", "raw_217_R3.fits", 217.0, 4.90, "I_STOKES", "II_COV", 1e6, 1e12),
    ("raw_353_R3", "raw_353_R3.fits", 353.0, 4.92, "I_STOKES", "II_COV", 1e6, 1e12),
    ("raw_545_R3", "raw_545_R3.fits", 545.0, 4.67, "I_STOKES", "II_COV", 1.0, 1.0),
]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(url, dst_path):
    os.makedirs(os.path.dirname(os.path.abspath(dst_path)), exist_ok=True)
    tmp_path = dst_path + ".part"
    print(f"  Downloading {os.path.basename(dst_path)} from {url} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "PC-000125-extractor/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp_path, "wb") as out:
        while True:
            buf = resp.read(4 * 1024 * 1024)
            if not buf:
                break
            out.write(buf)
    os.replace(tmp_path, dst_path)


# =============================================================================
# Minimal Pure-NumPy FITS BINTABLE & HEALPix NESTED Reader (zero astropy/healpy)
# =============================================================================

def parse_fits_card_value(card):
    """Parse a standard 80-char FITS header card value, respecting quoted strings."""
    if len(card) < 10 or card[8:10] != "= ":
        return None
    rest = card[10:].strip()
    if rest.startswith("'"):
        # FITS string: closing single quote (ignoring escaped '')
        m = re.match(r"^'((?:''|[^'])*)'", rest)
        if m:
            return m.group(1).replace("''", "'").strip()
    val = rest.split("/", 1)[0].strip()
    return val


def parse_fits_hdu1(path):
    """Parse HDU1 BINTABLE header and return (header_dict, fields_dict, data_offset)."""
    with open(path, "rb") as f:
        def read_hdr():
            cards = []
            while True:
                blk = f.read(2880)
                if len(blk) < 2880:
                    raise EOFError(f"Unexpected EOF reading FITS header in {path}")
                for i in range(0, 2880, 80):
                    c = blk[i:i + 80].decode("ascii", errors="replace")
                    cards.append(c)
                    if c.startswith("END     "):
                        return cards

        h0 = read_hdr()
        # Skip primary data if NAXIS > 0
        h0_map = {c[:8].strip(): parse_fits_card_value(c) for c in h0 if c[8:10] == "= "}
        naxis0 = int(h0_map.get("NAXIS", "0"))
        if naxis0 > 0:
            bitpix = abs(int(h0_map["BITPIX"])) // 8
            nelem = 1
            for ia in range(1, naxis0 + 1):
                nelem *= int(h0_map[f"NAXIS{ia}"])
            nbytes0 = ((nelem * bitpix + 2879) // 2880) * 2880
            f.seek(nbytes0, os.SEEK_CUR)

        h1 = read_hdr()
        data_offset = f.tell()

    hdr = {}
    for c in h1:
        k = c[:8].strip()
        if c[8:10] == "= ":
            hdr[k] = parse_fits_card_value(c)

    naxis1 = int(hdr["NAXIS1"])
    tfields = int(hdr["TFIELDS"])
    dt_map = {"E": ">f4", "D": ">f8", "J": ">i4", "I": ">i2", "K": ">i8", "B": "u1"}
    fields = {}
    offset = 0
    for i in range(1, tfields + 1):
        tt = hdr[f"TTYPE{i}"]
        tf = hdr[f"TFORM{i}"]
        cnt = int(tf[:-1]) if len(tf) > 1 else 1
        code = tf[-1]
        if code not in dt_map:
            raise ValueError(f"Unsupported FITS TFORM={tf} for {tt} in {path}")
        dt = np.dtype(dt_map[code])
        fields[tt] = (dt, cnt, offset)
        offset += cnt * dt.itemsize
    if offset != naxis1:
        raise ValueError(f"FITS row width mismatch in {path}: {offset} != {naxis1}")
    return hdr, fields, data_offset


def read_healpix_nested(path, col_names, nside_out, scales, variance_cols=None):
    """
    Read specified columns from a NESTED HEALPix FITS BINTABLE via memmap and
    downgrade cleanly to `nside_out` in float64, filtering HEALPix UNSEEN pixels
    (|val| >= 1e20 or non-finite).

    For columns listed in `variance_cols`, propagates the variance of the block
    mean: Var(mean) = sum(var_i) / N_good^2.
    """
    if variance_cols is None:
        variance_cols = set()
    hdr, fields, data_offset = parse_fits_hdu1(path)
    ordering = hdr.get("ORDERING", "").upper()
    if ordering != "NESTED":
        raise ValueError(f"Expected NESTED HEALPix map in {path}, got {ordering!r}")

    nside_in = int(hdr["NSIDE"])
    naxis1 = int(hdr["NAXIS1"])
    naxis2 = int(hdr["NAXIS2"])
    npix_in = 12 * nside_in * nside_in
    npix_out = 12 * nside_out * nside_out
    if npix_in < npix_out or (npix_in % npix_out) != 0:
        raise ValueError(f"Cannot downgrade NSIDE={nside_in} to {nside_out} in {path}")
    fac = npix_in // npix_out

    out = {}
    for cn, sc in zip(col_names, scales):
        if cn not in fields:
            raise KeyError(f"Column {cn!r} not in {path} (available: {list(fields)})")
        dt, cnt, off = fields[cn]
        is_var = cn in variance_cols

        if naxis2 == 1:
            if cnt != npix_in:
                raise ValueError(f"Row-vector length {cnt} != npix {npix_in} in {path}")
            mm = np.memmap(path, dtype=np.uint8, mode="r", offset=data_offset, shape=(naxis1,))
            arr = np.frombuffer(mm[off:off + cnt * dt.itemsize], dtype=dt)
            res = _downgrade_1d(arr, npix_out, fac, sc, is_var)
        elif cnt == 1:
            if naxis2 != npix_in:
                raise ValueError(f"Row count {naxis2} != npix {npix_in} in {path}")
            rec = np.dtype({"names": [cn], "formats": [dt], "offsets": [off], "itemsize": naxis1})
            arr = np.memmap(path, dtype=rec, mode="r", offset=data_offset, shape=(naxis2,))[cn]
            res = _downgrade_1d(arr, npix_out, fac, sc, is_var)
        else:
            if naxis2 * cnt != npix_in:
                raise ValueError(f"Blocked shape {naxis2}x{cnt} != {npix_in} in {path}")
            rec = np.dtype({"names": [cn], "formats": [(dt, (cnt,))], "offsets": [off], "itemsize": naxis1})
            arr = np.memmap(path, dtype=rec, mode="r", offset=data_offset, shape=(naxis2,))[cn]
            res = np.empty(npix_out, dtype=np.float64)
            if cnt >= fac:
                p_per_row_out = cnt // fac
                rows_chunk = max(1, min(1024, naxis2))
                for r0 in range(0, naxis2, rows_chunk):
                    r1 = min(naxis2, r0 + rows_chunk)
                    blk = arr[r0:r1].reshape((r1 - r0) * p_per_row_out, fac).astype(np.float64)
                    res[r0 * p_per_row_out:r1 * p_per_row_out] = _reduce_blocks(blk, sc, is_var)
            else:
                # Multiple rows per output pixel (e.g. cnt=1024, fac=4096)
                rows_per_out = fac // cnt
                out_chunk = max(1, min(4096, npix_out))
                for s in range(0, npix_out, out_chunk):
                    e = min(npix_out, s + out_chunk)
                    blk = arr[s * rows_per_out:e * rows_per_out].reshape(e - s, fac).astype(np.float64)
                    res[s:e] = _reduce_blocks(blk, sc, is_var)
        out[cn] = res
    return out


def _reduce_blocks(blk, scale, is_var):
    good = np.isfinite(blk) & (np.abs(blk) < 1e20)
    cg = good.sum(axis=1)
    sg = np.where(good, blk, 0.0).sum(axis=1)
    denom = (np.maximum(cg, 1).astype(np.float64) ** 2) if is_var else np.maximum(cg, 1).astype(np.float64)
    return np.where(cg > 0, (sg / denom) * scale, np.nan)


def _downgrade_1d(arr, npix_out, fac, scale, is_var):
    if fac == 1:
        v = arr.astype(np.float64)
        return np.where(np.isfinite(v) & (np.abs(v) < 1e20), v * scale, np.nan)
    res = np.empty(npix_out, dtype=np.float64)
    chunk = 65536
    for s in range(0, npix_out, chunk):
        e = min(npix_out, s + chunk)
        blk = arr[s * fac:e * fac].reshape(e - s, fac).astype(np.float64)
        res[s:e] = _reduce_blocks(blk, scale, is_var)
    return res


# =============================================================================
# HEALPix NESTED Geometry, Monopole/Dipole Removal, Radial Profiles, & SHT
# =============================================================================

def nest2ang(nside):
    """Exact vectorized HEALPix NESTED pixel centers (theta, phi) in radians."""
    npix = 12 * nside * nside
    ipix = np.arange(npix, dtype=np.int64)
    npface = nside * nside
    face = ipix // npface
    ipf = ipix % npface
    kbits = int(round(np.log2(nside)))
    ix = np.zeros_like(ipf)
    iy = np.zeros_like(ipf)
    for b in range(kbits):
        ix |= ((ipf >> (2 * b)) & 1) << b
        iy |= ((ipf >> (2 * b + 1)) & 1) << b
    jrll = np.array([2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4], dtype=np.int64)
    jpll = np.array([1, 3, 5, 7, 0, 2, 4, 6, 1, 3, 5, 7], dtype=np.int64)
    jr = jrll[face] * nside - ix - iy - 1

    z = np.empty(npix, dtype=np.float64)
    nr = np.empty(npix, dtype=np.int64)
    kshift = np.empty(npix, dtype=np.int64)
    north = jr < nside
    south = jr > 3 * nside
    eq = ~(north | south)

    nr[north] = jr[north]
    z[north] = 1.0 - (nr[north] ** 2) / (3.0 * nside * nside)
    kshift[north] = 0

    nr[south] = 4 * nside - jr[south]
    z[south] = (nr[south] ** 2) / (3.0 * nside * nside) - 1.0
    kshift[south] = 0

    nr[eq] = nside
    z[eq] = (2 * nside - jr[eq]) * (2.0 / (3.0 * nside))
    kshift[eq] = (jr[eq] - nside) & 1

    jp = (jpll[face] * nr + ix - iy + 1 + kshift) // 2
    jp = np.where(jp > 4 * nside, jp - 4 * nside, jp)
    jp = np.where(jp < 1, jp + 4 * nside, jp)
    phi = np.mod((jp - 0.5 * (kshift + 1)) * (np.pi / (2.0 * nr)), 2.0 * np.pi)
    theta = np.arccos(np.clip(z, -1.0, 1.0))
    return theta, phi


def ang2vec(theta, phi):
    st = np.sin(theta)
    return np.stack([st * np.cos(phi), st * np.sin(phi), np.cos(theta)], axis=-1)


def lb2vec(l_deg, b_deg):
    lr, br = np.deg2rad(l_deg), np.deg2rad(b_deg)
    cb = np.cos(br)
    return np.array([cb * np.cos(lr), cb * np.sin(lr), np.sin(br)], dtype=np.float64)


def fibonacci_high_lat(n_total, b_min_deg):
    """Deterministic Fibonacci sphere grid filtered to |b| >= b_min_deg."""
    phi_gold = 0.5 * (1.0 + np.sqrt(5.0))
    ga_deg = 360.0 * (1.0 - 1.0 / phi_gold)
    idx = np.arange(n_total, dtype=np.float64)
    z = 1.0 - 2.0 * (idx + 0.5) / n_total
    b_deg = np.rad2deg(np.arcsin(np.clip(z, -1.0, 1.0)))
    l_deg = np.mod(idx * ga_deg, 360.0)
    sel = np.abs(b_deg) >= b_min_deg
    return np.column_stack([l_deg[sel], b_deg[sel]])


def remove_mono_dip(m, vec, mask):
    """Fit and subtract monopole + dipole on `mask & isfinite(m)`."""
    ok = mask & np.isfinite(m)
    X = np.column_stack([np.ones(int(ok.sum()), dtype=np.float64), vec[ok]])
    coef, *_ = np.linalg.lstsq(X, m[ok], rcond=None)
    return m - (coef[0] + vec @ coef[1:])


def smhw_weights_40(edges_40, R_deg):
    dmu = np.cos(np.deg2rad(edges_40[:-1])) - np.cos(np.deg2rad(edges_40[1:]))
    th_mid = np.deg2rad(0.5 * (edges_40[:-1] + edges_40[1:]))
    R = np.deg2rad(R_deg)
    y = 2.0 * np.tan(0.5 * th_mid)
    N = R * np.sqrt(1.0 + 0.5 * R**2 + 0.25 * R**4)
    psi = (1.0 / (np.sqrt(2.0 * np.pi) * N)) * (1.0 + 0.25 * y**2)**2 * (2.0 - (y / R)**2) * np.exp(-0.5 * (y / R)**2)
    return 2.0 * np.pi * psi * dmu


class LowEllSHT64:
    """0-iteration scalar and spin-2 (COSMO convention) SHT at NSIDE=64 using exact Wigner-d matrices for l=2..10."""

    def __init__(self, th64, ph64, lm_pairs):
        npix = len(th64)
        self.dO = 4.0 * np.pi / npix
        self.lm_pairs = lm_pairs
        # Scalar Y_{lm}^*
        self.Y0_conj = np.array([np.conj(sph_harm_y(l, m, th64, ph64)) for l, m in lm_pairs], dtype=np.complex128)
        # Spin-2 _{+-2}Y_{lm}^* via exact Wigner small-d^l_{m, +-2}(theta) from J_y eigendecomposition
        th_u, inv = np.unique(np.round(th64, 12), return_inverse=True)
        th_exact = np.array([th64[inv == i][0] for i in range(len(th_u))], dtype=np.float64)
        self.Yp2_conj = np.zeros((len(lm_pairs), npix), dtype=np.complex128)
        self.Ym2_conj = np.zeros((len(lm_pairs), npix), dtype=np.complex128)
        lm_to_k = {(int(l), int(m)): k for k, (l, m) in enumerate(lm_pairs)}
        for l in range(2, 11):
            dim = 2 * l + 1
            Jy = np.zeros((dim, dim), dtype=np.complex128)
            for idx_m in range(dim - 1):
                mv = -l + idx_m
                c = np.sqrt((l - mv) * (l + mv + 1.0))
                Jy[idx_m + 1, idx_m] = -0.5j * c
                Jy[idx_m, idx_m + 1] = 0.5j * c
            w, V = np.linalg.eigh(Jy)
            expw = np.exp(-1j * th_exact[:, None] * w[None, :])
            d_p2 = (expw * np.conj(V[l + 2, :])[None, :]) @ V.T
            d_m2 = (expw * np.conj(V[l - 2, :])[None, :]) @ V.T
            norm = np.sqrt((2 * l + 1.0) / (4.0 * np.pi))
            for m in range(0, l + 1):
                k = lm_to_k[(l, m)]
                ep = np.exp(-1j * m * ph64)
                self.Yp2_conj[k] = norm * np.conj(d_m2[inv, m + l]) * ep
                self.Ym2_conj[k] = norm * np.conj(d_p2[inv, m + l]) * ep

    def map2alm_T(self, T64):
        return (self.Y0_conj @ T64) * self.dO

    def map2alm_EB(self, Q64, U64):
        ap2 = (self.Yp2_conj @ (Q64 + 1j * U64)) * self.dO
        am2 = (self.Ym2_conj @ (Q64 - 1j * U64)) * self.dO
        return -0.5 * (ap2 + am2), 0.5j * (ap2 - am2)


def precompute_cap60_geometry(centers_lb, vec512, th512, ph512, mask_ok):
    """
    Precompute pixel indices, 1-deg ring bins (0..59), and COSMO spin-2 rotation
    factors (cos 2psi, sin 2psi) within theta < 60 deg for a list of sky centers.
    """
    cos60 = np.cos(np.deg2rad(60.0))
    st, ct = np.sin(th512), np.cos(th512)
    sp, cp = np.sin(ph512), np.cos(ph512)
    # Local spherical basis vectors e_theta, e_phi at every NSIDE=512 pixel
    eth_x, eth_y, eth_z = ct * cp, ct * sp, -st
    eph_x, eph_y = -sp, cp

    geom = []
    for l_deg, b_deg in centers_lb:
        n0 = lb2vec(l_deg, b_deg)
        dots = vec512 @ n0
        sel = mask_ok & (dots > cos60)
        idx = np.nonzero(sel)[0]
        ang = np.rad2deg(np.arccos(np.clip(dots[idx], -1.0, 1.0)))
        ib = np.clip(np.floor(ang).astype(np.int64), 0, 59)
        cnt = np.bincount(ib, minlength=60).astype(np.int32)
        g_th = n0[0] * eth_x[idx] + n0[1] * eth_y[idx] + n0[2] * eth_z[idx]
        g_ph = n0[0] * eph_x[idx] + n0[1] * eph_y[idx]
        gn2 = np.maximum(g_th * g_th + g_ph * g_ph, 1e-30)
        c2 = (g_th * g_th - g_ph * g_ph) / gn2
        s2 = (2.0 * g_th * g_ph) / gn2
        geom.append((idx, ib, cnt, c2, s2))
    return geom


def profile_cap60(geom, T=None, Q=None, U=None):
    """Compute 60x1 deg binned T, Q_r, U_r profiles over precomputed cap geometry."""
    nc = len(geom)
    out_T = np.zeros((nc, 60), dtype=np.float32) if T is not None else None
    out_Qr = np.zeros((nc, 60), dtype=np.float32) if Q is not None else None
    out_Ur = np.zeros((nc, 60), dtype=np.float32) if Q is not None else None
    for ic, (idx, ib, cnt, c2, s2) in enumerate(geom):
        den = np.maximum(cnt, 1).astype(np.float64)
        if T is not None:
            out_T[ic] = (np.bincount(ib, weights=T[idx], minlength=60) / den).astype(np.float32)
        if Q is not None:
            q, u = Q[idx], U[idx]
            qr = q * c2 + u * s2
            ur = -q * s2 + u * c2
            out_Qr[ic] = (np.bincount(ib, weights=qr, minlength=60) / den).astype(np.float32)
            out_Ur[ic] = (np.bincount(ib, weights=ur, minlength=60) / den).astype(np.float32)
    return out_T, out_Qr, out_Ur


def profile_full180(centers_lb, vec512, m512, mask=None):
    """Compute 720x0.25 deg full-sky radial temperature profile around each center."""
    nc = len(centers_lb)
    out = np.zeros((nc, 720), dtype=np.float32)
    if mask is None:
        v_use = vec512
        m_use = m512
    else:
        ok = mask & np.isfinite(m512)
        v_use = vec512[ok]
        m_use = m512[ok]
    for ic, (l_deg, b_deg) in enumerate(centers_lb):
        n0 = lb2vec(l_deg, b_deg)
        ang = np.rad2deg(np.arccos(np.clip(v_use @ n0, -1.0, 1.0)))
        ib = np.clip(np.floor(ang * 4.0).astype(np.int64), 0, 719)
        cnt = np.bincount(ib, minlength=720)
        num = np.bincount(ib, weights=m_use, minlength=720)
        out[ic] = (num / np.maximum(cnt, 1)).astype(np.float32)
    return out


def compute_cs_m_power(T512, vec512, mask_ok, l_cs=209.0, b_cs=-57.0):
    """Compute 2D azimuthal harmonic power P_m(r) for r in 0..20 deg (1 deg bins), m=0..4."""
    n0 = lb2vec(l_cs, b_cs)
    # Local orthonormal tangent basis (e1, e2) perpendicular to n0
    z_axis = np.array([0.0, 0.0, 1.0])
    e1 = np.cross(z_axis, n0)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(n0, e1)

    dots = vec512 @ n0
    sel = mask_ok & (dots > np.cos(np.deg2rad(20.0))) & np.isfinite(T512)
    v = vec512[sel]
    t = T512[sel]
    ang = np.rad2deg(np.arccos(np.clip(dots[sel], -1.0, 1.0)))
    ib = np.clip(np.floor(ang).astype(np.int64), 0, 19)
    phi_loc = np.arctan2(v @ e2, v @ e1)

    mp = np.zeros((20, 5), dtype=np.float32)
    for r in range(20):
        s = (ib == r)
        tr = t[s]
        pr = phi_loc[s]
        n = len(tr)
        if n == 0:
            continue
        mp[r, 0] = float(np.mean(tr) ** 2)
        for m in range(1, 5):
            cm = 2.0 * float(np.mean(tr * np.cos(m * pr)))
            sm = 2.0 * float(np.mean(tr * np.sin(m * pr)))
            mp[r, m] = 0.5 * (cm * cm + sm * sm)
    return mp


def build_provenance_entry(fname, fpath):
    hdr, _, _ = parse_fits_hdu1(fpath)
    return {
        "url": MAP_URLS[fname],
        "bytes": os.path.getsize(fpath),
        "sha256": sha256_file(fpath),
        "NSIDE": int(hdr["NSIDE"]),
        "ORDERING": hdr.get("ORDERING"),
        "COORDSYS": hdr.get("COORDSYS"),
        "POLCCONV": hdr.get("POLCCONV"),
        "TUNIT1": hdr.get("TUNIT1", ""),
        "TFIELDS": int(hdr["TFIELDS"]),
    }


def main():
    parser = argparse.ArgumentParser(description="Extract PC-000125 data bundle from public Planck & WMAP FITS maps.")
    parser.add_argument("--maps-dir", default=os.path.join(HERE, "maps"), help="Directory containing the 26 public FITS maps.")
    parser.add_argument("--out-npz", default=os.path.join(HERE, "planck_wmap_pc125_data.npz"), help="Output .npz bundle path.")
    parser.add_argument("--out-prov", default=os.path.join(HERE, "DATA_PROVENANCE.json"), help="Output/verified DATA_PROVENANCE.json path.")
    parser.add_argument("--theory-cl", default=os.path.join(HERE, "planck2018_theory_cl.txt"), help="Path to Planck 2018 theory Cl file.")
    parser.add_argument("--download", action="store_true", help="Download any missing public FITS maps & theory Cl file.")
    parser.add_argument("--write-provenance", action="store_true", help="Write/update DATA_PROVENANCE.json with exact hashes.")
    parser.add_argument("--skip-hash-check", action="store_true", help="Skip SHA-256 verification of input FITS files against DATA_PROVENANCE.json.")
    args = parser.parse_args()

    t0 = time.time()
    print("=" * 78)
    print("PC-000125 REPRODUCIBLE FITS MAP EXTRACTION (pure Python/numpy/scipy)")
    print("=" * 78)

    # 0. Ensure files exist (optionally downloading missing ones) and check provenance
    if args.download and not os.path.exists(args.theory_cl):
        download_file(THEORY_CL_URL, args.theory_cl)
    for fname, url in MAP_URLS.items():
        fpath = os.path.join(args.maps_dir, fname)
        if not os.path.exists(fpath):
            if args.download:
                download_file(url, fpath)
            else:
                raise FileNotFoundError(
                    f"Missing required FITS map: {fpath}\n"
                    f"Pass --download to fetch from {url}, or specify --maps-dir."
                )

    if (not args.skip_hash_check) and (not args.write_provenance) and os.path.exists(args.out_prov):
        with open(args.out_prov, "r") as f:
            existing_prov = json.load(f)
        print("Verifying input FITS SHA-256 checksums against DATA_PROVENANCE.json ...")
        for fname, meta in existing_prov.get("maps", {}).items():
            fpath = os.path.join(args.maps_dir, fname)
            h = sha256_file(fpath)
            if h != meta["sha256"]:
                raise RuntimeError(f"SHA-256 mismatch for {fname}: got {h}, expected {meta['sha256']}")
        print(f"  [OK] All {len(existing_prov.get('maps', {}))} FITS checksums verified.")

    # 1. Geometry grids at NSIDE=512 and NSIDE=64
    print("Building HEALPix NESTED geometry (NSIDE=512 & NSIDE=64) and sky center grids ...")
    th512, ph512 = nest2ang(512)
    vec512 = ang2vec(th512, ph512)
    th64, ph64 = nest2ang(64)
    vec64 = ang2vec(th64, ph64)

    rand30 = fibonacci_high_lat(130, 50.0)
    assert len(rand30) == 30, f"Expected 30 random centers, got {len(rand30)}"
    grid1_centers = np.vstack([[[209.0, -57.0], [176.0, -52.0]], rand30])
    grid1_names = np.array(["Peak5_CS", "Peak4"] + [f"Rand_{i:02d}" for i in range(1, 31)])
    ens_centers = fibonacci_high_lat(600, 42.0)
    assert len(ens_centers) == 198, f"Expected 198 ensemble centers, got {len(ens_centers)}"

    edges_180 = np.linspace(0.0, 180.0, 721)
    theta_60 = np.linspace(0.0, 60.0, 61)
    edges_40 = np.linspace(0.0, 40.0, 161)
    lm_pairs = np.array([(l, m) for l in range(2, 11) for m in range(0, l + 1)], dtype=np.int32)
    sht64 = LowEllSHT64(th64, ph64, lm_pairs)

    # 2. Common Planck PR3 temperature & polarization masks
    tmask512 = read_healpix_nested(os.path.join(args.maps_dir, "mask_int_R3.fits"), ["TMASK"], 512, [1.0])["TMASK"]
    pmask512 = read_healpix_nested(os.path.join(args.maps_dir, "mask_pol_R3.fits"), ["PMASK"], 512, [1.0])["PMASK"]
    tm_ok = tmask512 >= 0.9
    pm_ok = pmask512 >= 0.9
    tmask64 = tmask512.reshape(12 * 64 * 64, 64).mean(axis=1)
    tm64_ok = tmask64 >= 0.9

    # Precompute cap geometries
    geom_g1_pm = precompute_cap60_geometry(grid1_centers, vec512, th512, ph512, pm_ok)
    geom_ens_pm = precompute_cap60_geometry(ens_centers, vec512, th512, ph512, pm_ok)

    # Ring pixel counts on grid1 (full sky, PMASK>=0.9, PMASKINP>=0.9)
    pminp512 = read_healpix_nested(os.path.join(args.maps_dir, "smica_R3_full.fits"), ["PMASKINP"], 512, [1.0])["PMASKINP"]
    pminp_ok = pminp512 >= 0.9
    g1_N60_mp = np.array([g[2] for g in geom_g1_pm], dtype=np.int32)
    g1_N60_full = np.zeros((32, 60), dtype=np.int32)
    g1_N60_pminp = np.zeros((32, 60), dtype=np.int32)
    cos60 = np.cos(np.deg2rad(60.0))
    for ic, (l_deg, b_deg) in enumerate(grid1_centers):
        n0 = lb2vec(l_deg, b_deg)
        dots = vec512 @ n0
        sel_f = dots > cos60
        ib_f = np.clip(np.floor(np.rad2deg(np.arccos(np.clip(dots[sel_f], -1.0, 1.0)))).astype(np.int64), 0, 59)
        g1_N60_full[ic] = np.bincount(ib_f, minlength=60).astype(np.int32)
        sel_p = pminp_ok & sel_f
        ib_p = np.clip(np.floor(np.rad2deg(np.arccos(np.clip(dots[sel_p], -1.0, 1.0)))).astype(np.int64), 0, 59)
        g1_N60_pminp[ic] = np.bincount(ib_p, minlength=60).astype(np.int32)

    # Cold Spot 0-40 deg (0.25 deg bins) precomputed geometry on TMASK>=0.9
    v_cs = lb2vec(209.0, -57.0)
    ang_cs = np.rad2deg(np.arccos(np.clip(vec512 @ v_cs, -1.0, 1.0)))
    cs_sel40 = tm_ok & (ang_cs < 40.0)
    cs_idx40 = np.nonzero(cs_sel40)[0]
    cs_ib40 = np.clip(np.floor(ang_cs[cs_idx40] * 4.0).astype(np.int64), 0, 159)

    def prof_cs40(m512, var512=None):
        v = m512[cs_idx40]
        ok = np.isfinite(v)
        ib = cs_ib40[ok]
        cnt = np.bincount(ib, minlength=160)
        den = np.maximum(cnt, 1).astype(np.float64)
        mean_p = (np.bincount(ib, weights=v[ok], minlength=160) / den).astype(np.float32)
        if var512 is None:
            return mean_p
        vv = var512[cs_idx40][ok]
        var_p = (np.bincount(ib, weights=vv, minlength=160) / (den ** 2)).astype(np.float32)
        return mean_p, var_p

    # Allocate output arrays for Groups 1-4 (matching previous schema exactly)
    T180_labels = np.array(["smica_R3_inp", "smica_R3", "sevem_R3", "commander_R3", "nilc_R3", "sevem_R4"])
    P60_labels = np.array(["smica_R3", "sevem_R3", "commander_R3", "nilc_R3", "sevem_R4", "smica_R3_hmdiff", "sevem_R3_hmdiff"])
    ens_full_labels = np.array(["smica_R3", "sevem_R3", "commander_R3", "nilc_R3", "sevem_R4"])
    ens_hm_labels = np.array(["smica_R3_hmdiff", "sevem_R3_hmdiff"])
    g3_labels = np.array([
        "wmap9_ilc", "sevem_070_R3", "sevem_100_R3", "sevem_143_R3", "sevem_217_R3",
        "smica_R3", "smica_nosz_R3", "sevem_R3", "commander_R3", "nilc_R3",
        "sevem_R4", "commander_R4", "smica_R3_hmdiff", "sevem_R3_hmdiff",
    ])
    lowl_labels = np.array([
        "wmap9_ilc", "smica_R3_inp", "smica_nosz_inp", "sevem_R3_inp", "commander_R3_inp",
        "nilc_R3_inp", "sevem_R4_clip", "commander_R4_clip", "smica_R3_hmdiff", "sevem_R3_hmdiff",
    ])
    cs_m_labels = np.array(["smica_R3", "sevem_R4"])

    g1_T180 = np.zeros((6, 32, 720), dtype=np.float32)
    g1_T60 = np.zeros((7, 32, 60), dtype=np.float32)
    g1_Qr60 = np.zeros((7, 32, 60), dtype=np.float32)
    g1_Ur60 = np.zeros((7, 32, 60), dtype=np.float32)
    ens_Ur_full = np.zeros((5, 198, 60), dtype=np.float32)
    ens_Qr_hm = np.zeros((2, 198, 60), dtype=np.float32)
    ens_Ur_hm = np.zeros((2, 198, 60), dtype=np.float32)
    g3_T40 = np.zeros((14, 160), dtype=np.float32)
    g4_aT = np.zeros((10, 63), dtype=np.complex128)
    g4_aE = np.zeros((10, 63), dtype=np.complex128)
    g4_aB = np.zeros((10, 63), dtype=np.complex128)
    g4_has_pol = np.zeros(10, dtype=bool)
    cs_m_power = np.zeros((2, 20, 5), dtype=np.float32)

    # 3. Extract the 4 PR3 IQU full-mission component-separated CMB maps
    pr3_full_specs = [
        ("smica_R3", "smica_R3_full.fits", 1, 0, 5, 1, True),
        ("sevem_R3", "sevem_R3_full.fits", 2, 1, 7, 3, False),
        ("commander_R3", "commander_R3_full.fits", 3, 2, 8, 4, False),
        ("nilc_R3", "nilc_R3_full.fits", 4, 3, 9, 5, False),
    ]
    for lbl, fname, i_t180, i_p60, i_g3, i_g4, is_smica in pr3_full_specs:
        print(f"Processing {lbl} ({fname}) ...")
        cols = ["I_STOKES", "Q_STOKES", "U_STOKES", "I_STOKES_INP", "Q_STOKES_INP", "U_STOKES_INP"]
        m5 = read_healpix_nested(os.path.join(args.maps_dir, fname), cols, 512, [1e6] * 6)
        T_md = remove_mono_dip(m5["I_STOKES"], vec512, tm_ok)
        if is_smica:
            g1_T180[0] = profile_full180(grid1_centers, vec512, m5["I_STOKES_INP"], mask=None)
            cs_m_power[0] = compute_cs_m_power(T_md, vec512, tm_ok)
        g1_T180[i_t180] = profile_full180(grid1_centers, vec512, T_md, mask=tm_ok)
        t60, qr60, ur60 = profile_cap60(geom_g1_pm, T_md, m5["Q_STOKES"], m5["U_STOKES"])
        g1_T60[i_p60], g1_Qr60[i_p60], g1_Ur60[i_p60] = t60, qr60, ur60
        _, _, ens_Ur_full[i_p60] = profile_cap60(geom_ens_pm, None, m5["Q_STOKES"], m5["U_STOKES"])
        g3_T40[i_g3] = prof_cs40(T_md)

        T64 = m5["I_STOKES_INP"].reshape(12 * 64 * 64, 64).mean(axis=1)
        Q64 = m5["Q_STOKES_INP"].reshape(12 * 64 * 64, 64).mean(axis=1)
        U64 = m5["U_STOKES_INP"].reshape(12 * 64 * 64, 64).mean(axis=1)
        g4_aT[i_g4] = sht64.map2alm_T(T64)
        g4_aE[i_g4], g4_aB[i_g4] = sht64.map2alm_EB(Q64, U64)
        g4_has_pol[i_g4] = True

    # 4. Planck PR4 NPIPE SEVEM & Commander
    print("Processing sevem_R4 (sevem_R4_full.fits) ...")
    s4 = read_healpix_nested(
        os.path.join(args.maps_dir, "sevem_R4_full.fits"),
        ["TEMPERATURE", "Q_POLARISATION", "U_POLARISATION"], 512, [1e6, 1e6, 1e6],
    )
    T_s4_md = remove_mono_dip(s4["TEMPERATURE"], vec512, tm_ok)
    g1_T180[5] = profile_full180(grid1_centers, vec512, T_s4_md, mask=tm_ok)
    g1_T60[4], g1_Qr60[4], g1_Ur60[4] = profile_cap60(geom_g1_pm, T_s4_md, s4["Q_POLARISATION"], s4["U_POLARISATION"])
    _, _, ens_Ur_full[4] = profile_cap60(geom_ens_pm, None, s4["Q_POLARISATION"], s4["U_POLARISATION"])
    g3_T40[10] = prof_cs40(T_s4_md)
    cs_m_power[1] = compute_cs_m_power(T_s4_md, vec512, tm_ok)
    T64_s4 = remove_mono_dip(s4["TEMPERATURE"].reshape(12 * 64 * 64, 64).mean(axis=1), vec64, tm64_ok)
    Q64_s4 = np.clip(s4["Q_POLARISATION"].reshape(12 * 64 * 64, 64).mean(axis=1), -50.0, 50.0)
    U64_s4 = np.clip(s4["U_POLARISATION"].reshape(12 * 64 * 64, 64).mean(axis=1), -50.0, 50.0)
    g4_aT[6] = sht64.map2alm_T(np.clip(T64_s4, -400.0, 400.0))
    g4_aE[6], g4_aB[6] = sht64.map2alm_EB(Q64_s4, U64_s4)
    g4_has_pol[6] = True

    print("Processing commander_R4 (commander_R4_full.fits) ...")
    c4_T = read_healpix_nested(os.path.join(args.maps_dir, "commander_R4_full.fits"), ["TEMPERATURE"], 512, [1e6])["TEMPERATURE"]
    T_c4_md = remove_mono_dip(c4_T, vec512, tm_ok)
    g3_T40[11] = prof_cs40(T_c4_md)
    T64_c4 = remove_mono_dip(c4_T.reshape(12 * 64 * 64, 64).mean(axis=1), vec64, tm64_ok)
    g4_aT[7] = sht64.map2alm_T(np.clip(T64_c4, -400.0, 400.0))
    g4_has_pol[7] = False

    # 5. Half-mission difference maps: 0.5 * (hm1 - hm2)
    hm_specs = [
        ("smica_R3_hmdiff", "smica_R3_hm1.fits", "smica_R3_hm2.fits", 5, 0, 12, 8),
        ("sevem_R3_hmdiff", "sevem_R3_hm1.fits", "sevem_R3_hm2.fits", 6, 1, 13, 9),
    ]
    for lbl, f1, f2, i_p60, i_ens, i_g3, i_g4 in hm_specs:
        print(f"Processing {lbl} ({f1} - {f2}) ...")
        m1 = read_healpix_nested(os.path.join(args.maps_dir, f1), ["I_STOKES", "Q_STOKES", "U_STOKES"], 512, [1e6] * 3)
        m2 = read_healpix_nested(os.path.join(args.maps_dir, f2), ["I_STOKES", "Q_STOKES", "U_STOKES"], 512, [1e6] * 3)
        dT = 0.5 * (m1["I_STOKES"] - m2["I_STOKES"])
        dQ = 0.5 * (m1["Q_STOKES"] - m2["Q_STOKES"])
        dU = 0.5 * (m1["U_STOKES"] - m2["U_STOKES"])
        g1_T60[i_p60], g1_Qr60[i_p60], g1_Ur60[i_p60] = profile_cap60(geom_g1_pm, dT, dQ, dU)
        _, ens_Qr_hm[i_ens], ens_Ur_hm[i_ens] = profile_cap60(geom_ens_pm, None, dQ, dU)
        g3_T40[i_g3] = prof_cs40(dT)
        g4_aT[i_g4] = sht64.map2alm_T(np.clip(dT.reshape(12 * 64 * 64, 64).mean(axis=1), -200.0, 200.0))
        g4_aE[i_g4], g4_aB[i_g4] = sht64.map2alm_EB(
            np.clip(dQ.reshape(12 * 64 * 64, 64).mean(axis=1), -50.0, 50.0),
            np.clip(dU.reshape(12 * 64 * 64, 64).mean(axis=1), -50.0, 50.0),
        )
        g4_has_pol[i_g4] = True

    # 6. WMAP 9-yr ILC, SMICA-noSZ, and SEVEM foreground-subtracted frequency maps (70-217 GHz)
    print("Processing wmap9_ilc (wmap_ilc_9yr_v5.fits) ...")
    w9 = read_healpix_nested(os.path.join(args.maps_dir, "wmap_ilc_9yr_v5.fits"), ["TEMPERATURE"], 512, [1e3])["TEMPERATURE"]
    g3_T40[0] = prof_cs40(remove_mono_dip(w9, vec512, tm_ok))
    g4_aT[0] = sht64.map2alm_T(w9.reshape(12 * 64 * 64, 64).mean(axis=1))
    g4_has_pol[0] = False

    print("Processing smica_nosz_R3 (smica_nosz_R3_full.fits) ...")
    # NOTE: I_STOKES is in K_CMB (*1e6), whereas I_STOKES_INP is already stored in uK_CMB (*1.0) despite TUNIT2='K_CMB'.
    nsz = read_healpix_nested(
        os.path.join(args.maps_dir, "smica_nosz_R3_full.fits"),
        ["I_STOKES", "I_STOKES_INP"], 512, [1e6, 1.0],
    )
    g3_T40[6] = prof_cs40(remove_mono_dip(nsz["I_STOKES"], vec512, tm_ok))
    T64_nsz = remove_mono_dip(nsz["I_STOKES_INP"].reshape(12 * 64 * 64, 64).mean(axis=1), vec64, tm64_ok)
    g4_aT[2] = sht64.map2alm_T(T64_nsz)
    g4_has_pol[2] = False

    for i_g3, fname in [
        (1, "sevem_070_R3.fits"),
        (2, "sevem_100_R3.fits"),
        (3, "sevem_143_R3.fits"),
        (4, "sevem_217_R3.fits"),
    ]:
        print(f"Processing SEVEM fgsub {fname} ...")
        ms = read_healpix_nested(os.path.join(args.maps_dir, fname), ["I_STOKES"], 512, [1e6])["I_STOKES"]
        g3_T40[i_g3] = prof_cs40(remove_mono_dip(ms, vec512, tm_ok))

    # 7. NEW: 8 RAW (non-foreground-subtracted) Planck PR3 single-frequency maps (30-545 GHz)
    print("Processing 8 RAW (non-foreground-subtracted) Planck PR3 frequency maps (30-545 GHz) ...")
    raw_labels = np.array([s[0] for s in RAW_BAND_SPECS])
    raw_freqs_ghz = np.array([s[2] for s in RAW_BAND_SPECS], dtype=np.float64)
    raw_fwhm_arcmin = np.array([s[3] for s in RAW_BAND_SPECS], dtype=np.float64)
    raw_T40 = np.zeros((8, 160), dtype=np.float32)
    raw_T40_nomd = np.zeros((8, 160), dtype=np.float32)
    raw_var40 = np.zeros((8, 160), dtype=np.float32)
    raw_grid1_W4 = np.zeros((8, 32), dtype=np.float32)
    raw_grid1_W5 = np.zeros((8, 32), dtype=np.float32)

    w_sm4 = smhw_weights_40(edges_40, 4.0)
    w_sm5 = smhw_weights_40(edges_40, 5.0)
    # Precompute 0-40 deg (0.25 deg bins) cap indices on TMASK>=0.9 for all 32 grid1 centers
    cos40 = np.cos(np.deg2rad(40.0))
    g1_cap40 = []
    for l_deg, b_deg in grid1_centers:
        n0 = lb2vec(l_deg, b_deg)
        dots = vec512 @ n0
        sel = tm_ok & (dots > cos40)
        idx = np.nonzero(sel)[0]
        ib = np.clip(np.floor(np.rad2deg(np.arccos(np.clip(dots[idx], -1.0, 1.0))) * 4.0).astype(np.int64), 0, 159)
        g1_cap40.append((idx, ib))

    hilat_mask = tm_ok & (np.abs(vec512[:, 2]) >= np.sin(np.deg2rad(45.0)))
    raw_hilat_maps = {}
    for ir, (lbl, fname, fghz, fwhm, cI, cV, scI, scV) in enumerate(RAW_BAND_SPECS):
        print(f"  Reading {lbl} ({fname}, {fghz} GHz) ...")
        mr = read_healpix_nested(
            os.path.join(args.maps_dir, fname),
            [cI, cV], 512, [scI, scV], variance_cols={cV},
        )
        I_raw = mr[cI]
        V_raw = mr[cV]
        I_md = remove_mono_dip(I_raw, vec512, tm_ok)
        raw_T40_nomd[ir] = prof_cs40(I_raw)
        raw_T40[ir], raw_var40[ir] = prof_cs40(I_md, V_raw)
        # SMHW R=4, 5 deg at all 32 grid1 centers (Peak5_CS, Peak4, 30 high-lat random centers)
        for ic, (idx, ib) in enumerate(g1_cap40):
            vals = I_md[idx]
            ok = np.isfinite(vals)
            ib_ok = ib[ok]
            den = np.maximum(np.bincount(ib_ok, minlength=160), 1).astype(np.float64)
            prof = np.bincount(ib_ok, weights=vals[ok], minlength=160) / den
            raw_grid1_W4[ir, ic] = float(w_sm4 @ prof)
            raw_grid1_W5[ir, ic] = float(w_sm5 @ prof)
        raw_hilat_maps[lbl] = I_md[hilat_mask]

    # Global high-latitude (|b|>=45 deg, TMASK>=0.9) empirical dust regression:
    # (raw_nu - raw_070) vs raw_545 (zero Cold Spot tuning; independent noise!)
    x545 = raw_hilat_maps["raw_545_R3"]
    r070 = raw_hilat_maps["raw_070_R3"]
    raw_dust_slope_545 = np.zeros(7, dtype=np.float64)
    raw_dust_corr_545 = np.zeros(7, dtype=np.float64)
    for ir in range(7):
        lbl = RAW_BAND_SPECS[ir][0]
        diff = raw_hilat_maps[lbl] - r070
        ok = np.isfinite(diff) & np.isfinite(x545)
        x = x545[ok] - np.mean(x545[ok])
        y = diff[ok] - np.mean(diff[ok])
        xx = float(np.dot(x, x))
        yy = float(np.dot(y, y))
        xy = float(np.dot(x, y))
        raw_dust_slope_545[ir] = xy / xx if xx > 0 else 0.0
        raw_dust_corr_545[ir] = xy / np.sqrt(xx * yy) if (xx > 0 and yy > 0) else 0.0

    # 8. Save deterministic compressed bundle
    print(f"Writing {args.out_npz} ...")
    np.savez_compressed(
        args.out_npz,
        grid1_centers=grid1_centers,
        grid1_names=grid1_names,
        edges_180=edges_180,
        theta_60=theta_60,
        T180_labels=T180_labels,
        P60_labels=P60_labels,
        g1_T180=g1_T180,
        g1_T60=g1_T60,
        g1_Qr60=g1_Qr60,
        g1_Ur60=g1_Ur60,
        g1_N60_mp=g1_N60_mp,
        g1_N60_full=g1_N60_full,
        g1_N60_pminp=g1_N60_pminp,
        ens_centers=ens_centers,
        ens_full_labels=ens_full_labels,
        ens_hm_labels=ens_hm_labels,
        ens_Ur_full=ens_Ur_full,
        ens_Qr_hm=ens_Qr_hm,
        ens_Ur_hm=ens_Ur_hm,
        edges_40=edges_40,
        g3_labels=g3_labels,
        g3_T40=g3_T40,
        lm_pairs=lm_pairs,
        lowl_labels=lowl_labels,
        g4_aT=g4_aT,
        g4_aE=g4_aE,
        g4_aB=g4_aB,
        g4_has_pol=g4_has_pol,
        cs_m_power=cs_m_power,
        cs_m_labels=cs_m_labels,
        # New raw Planck PR3 30-545 GHz arrays
        raw_labels=raw_labels,
        raw_freqs_ghz=raw_freqs_ghz,
        raw_fwhm_arcmin=raw_fwhm_arcmin,
        raw_T40=raw_T40,
        raw_T40_nomd=raw_T40_nomd,
        raw_var40=raw_var40,
        raw_grid1_W4=raw_grid1_W4,
        raw_grid1_W5=raw_grid1_W5,
        raw_dust_slope_545=raw_dust_slope_545,
        raw_dust_corr_545=raw_dust_corr_545,
    )

    if args.write_provenance:
        print(f"Writing {args.out_prov} ...")
        prov = {
            "theory_cl": {
                "url": THEORY_CL_URL,
                "bytes": os.path.getsize(args.theory_cl),
                "sha256": sha256_file(args.theory_cl),
            },
            "maps": {
                fname: build_provenance_entry(fname, os.path.join(args.maps_dir, fname))
                for fname in MAP_URLS
            },
            "extracted_bundle": {
                "file": os.path.basename(args.out_npz),
                "bytes": os.path.getsize(args.out_npz),
                "sha256": sha256_file(args.out_npz),
            },
            "notes": [
                "COM_CMB_IQU-smica-nosz_2048_R3.00_full.fits column I_STOKES_INP stores values in uK_CMB despite FITS header TUNIT2='K_CMB' (verified via std ~ 78 uK vs I_STOKES std ~ 7.8e-5 K); extracted with scale=1.0.",
                "COM_CMB_IQU-commander_4096_R4.00_full.fits retains the ~3366.5 uK solar dipole; monopole and dipole are fitted and removed outside COM_Mask_CMB-common-Mask-Int_2048_R3.00.fits prior to low-ell Galactic-core clipping (|T|<=400 uK) and Cold Spot profiling.",
                "COM_CMB_IQU-{070,100,143,217}-fgsub-sevem maps have internal foreground difference templates subtracted (Planck 2018 IV, arXiv:1807.06208, Sec. 2.3 & Appendix C); raw_030_R3..raw_545_R3 are the uncleaned, non-foreground-subtracted Planck PR3 full-mission frequency maps used for the uncircular multi-frequency foreground and tSZ test.",
                "HEALPix UNSEEN sentinel pixels (|val| >= 1e20, e.g. in HFI_SkyMap_100_2048_R3.01_full.fits) are excluded when block-averaging NESTED sub-pixels to NSIDE=512; pixel noise variances II_COV/II_cov are propagated as Var(mean) = sum(var_i)/N_good^2.",
            ],
        }
        with open(args.out_prov, "w") as f:
            json.dump(prov, f, indent=2)
            f.write("\n")

    print(f"DONE in {time.time() - t0:.2f}s. Bundle SHA-256: {sha256_file(args.out_npz)}")


if __name__ == "__main__":
    main()
