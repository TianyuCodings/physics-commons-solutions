#!/usr/bin/env python3
"""Deterministic builder for radio_dipole_sufficient_stats.json.gz (Physics Commons PC-000123).

Downloads (unless --skip-download is passed) and parses 11 public astronomical catalogues
using ONLY Python 3 standard library + numpy + scipy (no astropy, no healpy), and compiles
all raw HEALPix count maps, multi-resolution Fano diagnostics, shared-source cross-matches,
uncentered degree-4 OLS/HC0 tomography tensors, and declination flux-step profiles into
`radio_dipole_sufficient_stats.json.gz`.

Zero fitted dipole vectors, covariances, or chi-squared statistics are stored in the output
archive; every statistical fit is recomputed from scratch by `verify.py`.

Usage:
  # Full public download + build into current directory:
  python3 build_sufficient_stats.py --cache-dir ./raw_catalogues

  # Offline build from pre-downloaded public catalogues:
  python3 build_sufficient_stats.py --cache-dir /path/to/raw_catalogues --skip-download
"""
import argparse
import csv
import gzip
import hashlib
import json
import math
import os
import tarfile
import time
import urllib.parse
import urllib.request
import numpy as np
from scipy.spatial import cKDTree

# =============================================================================
# Public Catalogue Registry (11 Public Sources)
# =============================================================================
CASDA_TAP_SYNC = "https://casda.csiro.au/casda_vo_tools/tap/sync"

CATALOGUE_SPECS = [
    {
        "survey": "NVSS",
        "filename": "nvss.dat.gz",
        "kind": "url",
        "urls": [
            "https://vizier.cfa.harvard.edu/ftp/cats/VIII/65/nvss.dat.gz",
            "https://vizier.china-vo.org/ftp/cats/VIII/65/nvss.dat.gz",
        ],
        "source_url": "https://vizier.cfa.harvard.edu/ftp/cats/VIII/65/nvss.dat.gz (VizieR VIII/65)",
        "reference": "Condon et al. 1998, AJ 115, 1693 (1.400 GHz, 45\" FWHM)",
    },
    {
        "survey": "SUMSS",
        "filename": "sumss212.dat.gz",
        "kind": "url",
        "urls": [
            "https://vizier.cfa.harvard.edu/ftp/cats/VIII/81B/sumss212.dat.gz",
            "https://vizier.china-vo.org/ftp/cats/VIII/81B/sumss212.dat.gz",
        ],
        "source_url": "https://vizier.cfa.harvard.edu/ftp/cats/VIII/81B/sumss212.dat.gz (VizieR VIII/81B, V2.1)",
        "reference": "Mauch et al. 2003, MNRAS 342, 1117 (843 MHz, 45\" csc|dec|)",
    },
    {
        "survey": "TGSS_ADR1",
        "filename": "TGSSADR1_7sigma_catalog.fits",
        "kind": "url",
        "urls": [
            "https://tgssadr.strw.leidenuniv.nl/catalogs/TGSSADR1_7sigma_catalog.fits",
        ],
        "source_url": "https://tgssadr.strw.leidenuniv.nl/catalogs/TGSSADR1_7sigma_catalog.fits",
        "reference": "Intema et al. 2017, A&A 598, A78 (147.5 MHz, 25\" FWHM)",
    },
    {
        "survey": "LoTSS_DR2",
        "filename": "LoTSS_DR2_v110_masked.srl.fits",
        "kind": "url",
        "urls": [
            "https://lofar-surveys.org/public/DR2/catalogues/LoTSS_DR2_v110_masked.srl.fits",
        ],
        "source_url": "https://lofar-surveys.org/public/DR2/catalogues/LoTSS_DR2_v110_masked.srl.fits",
        "reference": "Shimwell et al. 2022, A&A 659, A1 (144 MHz, 6\" FWHM)",
    },
    {
        "survey": "RACS_low1",
        "filename": "racs_low1_gt5mJy.csv",
        "kind": "casda_tap",
        "adql": (
            "SELECT source_id, ra, dec, total_flux_source, e_total_flux_source, "
            "peak_flux, noise, s_code, flag_close, n_gaus, tile_id, sbid "
            "FROM AS110.racs_dr1_sources_galacticcut_v2021_08_v02 "
            "WHERE total_flux_source >= 5"
        ),
        "source_url": "https://casda.csiro.au/casda_vo_tools/tap (table AS110.racs_dr1_sources_galacticcut_v2021_08_v02, total_flux_source>=5)",
        "reference": "Hale et al. 2021, PASA 38, e058 (887.5 MHz, 25\" FWHM)",
    },
    {
        "survey": "RACS_low2",
        "filename": "racs_low2_gt10mJy.csv",
        "kind": "casda_tap",
        "adql": (
            "SELECT source_id, ra, dec, dec_corr, total_flux, e_total_flux, "
            "peak_flux, noise, s_code, flag, field_id "
            "FROM AS110.racs_low2_v02 WHERE total_flux >= 10"
        ),
        "source_url": "https://casda.csiro.au/casda_vo_tools/tap (table AS110.racs_low2_v02, total_flux>=10)",
        "reference": "Duchesne et al. 2026 (CASDA AS110.racs_low2_v02, 887.5 MHz)",
    },
    {
        "survey": "RACS_mid1_multires",
        "filename": "racs_mid1_multires_gt5mJy.csv",
        "kind": "casda_tap",
        "adql": (
            "SELECT source_id, ra, dec, dec_corr, total_flux, e_total_flux, "
            "peak_flux, noise, s_code, flag, n_gaussians, psf_maj, psf_min, "
            "field_id, sbid, scan_start_mjd "
            "FROM AS110.racs_mid_sources_v01 WHERE total_flux >= 5"
        ),
        "source_url": "https://casda.csiro.au/casda_vo_tools/tap (table AS110.racs_mid_sources_v01, total_flux>=5)",
        "reference": "Duchesne et al. 2024, PASA 41, e003 (1367.5 MHz, multi-res, NVSS/SUMSS-scaled)",
    },
    {
        "survey": "RACS_mid1_25arcsec",
        "filename": "racs_mid1_25arcsec_gt5mJy.csv",
        "kind": "casda_tap",
        "adql": (
            "SELECT source_id, ra, dec, dec_corr, total_flux, e_total_flux, "
            "peak_flux, noise, s_code, flag, n_gaussians, field_id, sbid "
            "FROM AS110.racs_mid_25arcsec_sources_v01 WHERE total_flux >= 5"
        ),
        "source_url": "https://casda.csiro.au/casda_vo_tools/tap (table AS110.racs_mid_25arcsec_sources_v01, total_flux>=5)",
        "reference": "Duchesne et al. 2024, PASA 41, e003 (1367.5 MHz, 25\"-convolved)",
    },
    {
        "survey": "RACS_high1",
        "filename": "racs_high1_gt5mJy.csv",
        "kind": "casda_tap",
        "adql": (
            "SELECT source_id, ra, dec, dec_corr, total_flux, e_total_flux, "
            "peak_flux, noise, s_code, flag, n_gaussians, field_id "
            "FROM AS110.racs_high_sources_v01 WHERE total_flux >= 5"
        ),
        "source_url": "https://casda.csiro.au/casda_vo_tools/tap (table AS110.racs_high_sources_v01, total_flux>=5)",
        "reference": "Duchesne et al. 2025, PASA 42, e038 (1655.5 MHz, multi-res)",
    },
    {
        "survey": "2MRS_v240",
        "filename": "2mrs_v240.tgz",
        "kind": "url",
        "urls": [
            "http://tdc-www.harvard.edu/2mrs/2mrs_v240.tgz",
        ],
        "source_url": "http://tdc-www.harvard.edu/2mrs/2mrs_v240.tgz",
        "reference": "Huchra et al. 2012, ApJS 199, 26 (2MRS v2.4, 43,533 galaxies)",
    },
    {
        "survey": "RACS_mid1_noscale",
        "filename": "RACS-mid1_noscale_srl.fits",
        "kind": "url",
        "urls": [
            "https://www.dropbox.com/scl/fi/j3srlty79n182n0rzinky/RACS-mid1_noscale_srl.fits?rlkey=ujfxsv68j3nf8gbspl3zk7931&st=d78345tw&e=1&dl=1",
        ],
        "source_url": "https://data.csiro.au/collection/csiro:78906v1 (Oayda+ 2026 unscaled RACS-mid1; GitHub cracking-into-racs-i required-data.yaml)",
        "reference": "Oayda et al. 2026, arXiv:2610.35207 (1367.5 MHz, unscaled multi-res)",
    },
]

# =============================================================================
# Coordinate & Pure-NumPy HEALPix RING Geometry (Gorski et al. 2005)
# =============================================================================
_R_EQ2GAL = np.array([
    [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
    [+0.4941094278755837, -0.4448296299600112, +0.7469822444972189],
    [-0.8676661490190047, -0.1980763734312015, +0.4559837761750669],
], dtype=np.float64)


def radec_to_vec(ra_deg, dec_deg):
    ra = np.deg2rad(ra_deg)
    dec = np.deg2rad(dec_deg)
    c = np.cos(dec)
    return np.stack([c * np.cos(ra), c * np.sin(ra), np.sin(dec)], axis=-1)


def radec_to_lb(ra_deg, dec_deg):
    v_eq = radec_to_vec(ra_deg, dec_deg)
    v_gal = v_eq @ _R_EQ2GAL.T
    b = np.rad2deg(np.arcsin(np.clip(v_gal[..., 2], -1.0, 1.0)))
    l = np.rad2deg(np.arctan2(v_gal[..., 1], v_gal[..., 0])) % 360.0
    return l, b


def nside2npix(nside):
    return 12 * nside * nside


def ang2pix_ring(nside, theta, phi):
    theta = np.asarray(theta, dtype=np.float64)
    phi = np.asarray(phi, dtype=np.float64) % (2.0 * np.pi)
    z = np.cos(theta)
    za = np.abs(z)
    tt = phi / (0.5 * np.pi)
    pix = np.empty(theta.shape, dtype=np.int64)

    eq = za <= (2.0 / 3.0)
    if np.any(eq):
        temp1 = nside * (0.5 + tt[eq])
        temp2 = nside * z[eq] * 0.75
        jp = np.floor(temp1 - temp2).astype(np.int64)
        jm = np.floor(temp1 + temp2).astype(np.int64)
        ir = nside + 1 + jp - jm
        kshift = 1 - (ir & 1)
        ip = ((jp + jm - nside + kshift + 1) // 2) % (4 * nside)
        pix[eq] = 2 * nside * (nside - 1) + (ir - 1) * 4 * nside + ip

    pol = ~eq
    if np.any(pol):
        tp = tt[pol] - np.floor(tt[pol])
        sin_half = np.where(z[pol] > 0, np.sin(0.5 * theta[pol]), np.cos(0.5 * theta[pol]))
        tmp = nside * np.sqrt(6.0) * sin_half
        jp = np.floor(tp * tmp).astype(np.int64)
        jm = np.floor((1.0 - tp) * tmp).astype(np.int64)
        ir = np.minimum(jp + jm + 1, nside)
        ip = np.floor(tt[pol] * ir).astype(np.int64) % (4 * ir)
        north = z[pol] > 0
        p_pol = np.empty(np.sum(pol), dtype=np.int64)
        p_pol[north] = 2 * ir[north] * (ir[north] - 1) + ip[north]
        p_pol[~north] = 12 * nside * nside - 2 * ir[~north] * (ir[~north] + 1) + ip[~north]
        pix[pol] = p_pol
    return pix


def pix2ang_ring(nside, ipix=None):
    npix = nside2npix(nside)
    ipix = np.arange(npix, dtype=np.int64) if ipix is None else np.asarray(ipix, dtype=np.int64)
    ncap = 2 * nside * (nside - 1)
    theta = np.empty(ipix.shape, dtype=np.float64)
    phi = np.empty(ipix.shape, dtype=np.float64)

    north = ipix < ncap
    if np.any(north):
        p = ipix[north]
        iring = (1 + np.floor(np.sqrt(1 + 2 * p)).astype(np.int64)) // 2
        while True:
            over = 2 * iring * (iring - 1) > p
            if not np.any(over):
                break
            iring[over] -= 1
        while True:
            under = 2 * iring * (iring + 1) <= p
            if not np.any(under):
                break
            iring[under] += 1
        iphi = p + 1 - 2 * iring * (iring - 1)
        z = 1.0 - (iring.astype(np.float64) ** 2) / (3.0 * nside * nside)
        theta[north] = np.arccos(np.clip(z, -1.0, 1.0))
        phi[north] = (iphi - 0.5) * (np.pi / (2.0 * iring))

    south = ipix >= (npix - ncap)
    if np.any(south):
        p = npix - 1 - ipix[south]
        iring = (1 + np.floor(np.sqrt(1 + 2 * p)).astype(np.int64)) // 2
        while True:
            over = 2 * iring * (iring - 1) > p
            if not np.any(over):
                break
            iring[over] -= 1
        while True:
            under = 2 * iring * (iring + 1) <= p
            if not np.any(under):
                break
            iring[under] += 1
        iphi = 4 * iring + 1 - (p + 1 - 2 * iring * (iring - 1))
        z = -1.0 + (iring.astype(np.float64) ** 2) / (3.0 * nside * nside)
        theta[south] = np.arccos(np.clip(z, -1.0, 1.0))
        phi[south] = (iphi - 0.5) * (np.pi / (2.0 * iring))

    eq = (~north) & (~south)
    if np.any(eq):
        p = ipix[eq] - ncap
        iring = (p // (4 * nside)) + nside
        iphi = (p % (4 * nside)) + 1
        fodd = 0.5 * (1 + ((iring + nside) & 1))
        z = (2 * nside - iring) / (1.5 * nside)
        theta[eq] = np.arccos(np.clip(z, -1.0, 1.0))
        phi[eq] = (iphi - fodd) * (np.pi / (2.0 * nside))

    return theta, phi


def radec2pix(nside, ra_deg, dec_deg):
    return ang2pix_ring(
        nside,
        np.deg2rad(90.0 - np.asarray(dec_deg, dtype=np.float64)),
        np.deg2rad(np.asarray(ra_deg, dtype=np.float64)),
    )


def pix2radec(nside, ipix=None):
    th, ph = pix2ang_ring(nside, ipix)
    return np.rad2deg(ph), 90.0 - np.rad2deg(th)


def pix2vec(nside, ipix=None):
    th, ph = pix2ang_ring(nside, ipix)
    st = np.sin(th)
    return np.stack([st * np.cos(ph), st * np.sin(ph), np.cos(th)], axis=-1)


# =============================================================================
# Downloader & File Hashing
# =============================================================================
def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_catalogues(cache_dir, skip_download=False):
    os.makedirs(cache_dir, exist_ok=True)
    provenance = []
    for spec in CATALOGUE_SPECS:
        path = os.path.join(cache_dir, spec["filename"])
        if not os.path.isfile(path):
            if skip_download:
                raise FileNotFoundError(
                    f"Missing {path} (re-run without --skip-download to fetch publicly)"
                )
            print(f"[download] Fetching {spec['survey']} -> {spec['filename']} ...")
            t0 = time.time()
            tmp = path + ".part"
            if spec["kind"] == "casda_tap":
                payload = urllib.parse.urlencode(
                    {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": spec["adql"]}
                ).encode("utf-8")
                req = urllib.request.Request(
                    CASDA_TAP_SYNC, data=payload, method="POST",
                    headers={"User-Agent": "PC-000123-builder/1.0"},
                )
                with urllib.request.urlopen(req, timeout=900) as resp, open(tmp, "wb") as out:
                    while True:
                        chunk = resp.read(1 << 20)
                        if not chunk:
                            break
                        out.write(chunk)
            else:
                last_err = None
                for url in spec["urls"]:
                    try:
                        req = urllib.request.Request(url, headers={"User-Agent": "PC-000123-builder/1.0"})
                        with urllib.request.urlopen(req, timeout=900) as resp, open(tmp, "wb") as out:
                            while True:
                                chunk = resp.read(1 << 20)
                                if not chunk:
                                    break
                                out.write(chunk)
                        last_err = None
                        break
                    except Exception as exc:
                        last_err = exc
                        print(f"  mirror failed ({url}): {exc}")
                if last_err is not None:
                    raise RuntimeError(f"All mirrors failed for {spec['filename']}: {last_err}")
            os.replace(tmp, path)
            print(f"  saved {os.path.getsize(path):,d} bytes in {time.time() - t0:.1f}s")
        provenance.append({
            "survey": spec["survey"],
            "filename": spec["filename"],
            "bytes": int(os.path.getsize(path)),
            "sha256": file_sha256(path),
            "source_url": spec["source_url"],
            "reference": spec["reference"],
        })
    return provenance


# =============================================================================
# Pure-Python / NumPy Catalogue Parsers (No Astropy Required)
# =============================================================================
def read_fits_bintable_cols(path, wanted_cols):
    """Stream-read selected numeric columns from the first FITS BINTABLE extension."""
    with open(path, "rb") as f:
        # Primary HDU
        while True:
            hdr = f.read(2880)
            if not hdr:
                raise RuntimeError(f"Unexpected EOF in primary HDU of {path}")
            if any(hdr[i:i + 8] == b"END     " for i in range(0, 2880, 80)):
                break
        # Extension BINTABLE HDU
        cards = []
        while True:
            hdr = f.read(2880)
            if not hdr:
                raise RuntimeError(f"Unexpected EOF in BINTABLE HDU of {path}")
            cs = [hdr[i:i + 80].decode("ascii", errors="ignore") for i in range(0, 2880, 80)]
            cards.extend(cs)
            if any(c.startswith("END     ") for c in cs):
                break
        kv = {}
        for c in cards:
            if "=" in c[:10]:
                kv[c[:8].strip()] = c[10:].split("/")[0].strip().strip("'").strip()
        naxis1 = int(kv["NAXIS1"])
        naxis2 = int(kv["NAXIS2"])
        tfields = int(kv["TFIELDS"])
        type_map = {"D": ">f8", "E": ">f4", "J": ">i4", "K": ">i8", "I": ">i2", "B": "u1", "L": "b1"}
        dt_fields = []
        for i in range(1, tfields + 1):
            nm = kv[f"TTYPE{i}"]
            tform = kv[f"TFORM{i}"]
            code = tform[-1]
            rep = int(tform[:-1]) if len(tform) > 1 else 1
            if code == "A":
                dt_fields.append((nm, f"S{rep}"))
            elif rep == 1:
                dt_fields.append((nm, type_map[code]))
            else:
                dt_fields.append((nm, type_map[code], (rep,)))
        dt = np.dtype(dt_fields)
        assert dt.itemsize == naxis1, f"FITS row size mismatch in {path}: {dt.itemsize} != {naxis1}"
        out = {c: np.empty(naxis2, dtype=np.float64) for c in wanted_cols if c in dt.names}
        chunk_rows = 300000
        pos = 0
        while pos < naxis2:
            n_read = min(chunk_rows, naxis2 - pos)
            arr = np.frombuffer(f.read(n_read * naxis1), dtype=dt)
            for c in out:
                out[c][pos:pos + n_read] = arr[c]
            pos += n_read
        return out


def load_nvss(cache_dir, min_flux=5.0):
    ra, dec, fl = [], [], []
    with gzip.open(os.path.join(cache_dir, "nvss.dat.gz"), "rt", encoding="ascii", errors="ignore") as f:
        for line in f:
            if len(line) < 84:
                continue
            try:
                s = float(line[75:84])
            except ValueError:
                continue
            if s < min_flux:
                continue
            rp = line[40:51].split()
            ds = line[52:63]
            sgn = -1.0 if ds[0] == "-" else 1.0
            dp = ds[1:].split()
            ra.append(15.0 * (float(rp[0]) + float(rp[1]) / 60.0 + float(rp[2]) / 3600.0))
            dec.append(sgn * (float(dp[0]) + float(dp[1]) / 60.0 + float(dp[2]) / 3600.0))
            fl.append(s)
    return np.array(ra, dtype=np.float64), np.array(dec, dtype=np.float64), np.array(fl, dtype=np.float64)


def load_sumss(cache_dir, min_flux=5.0):
    ra, dec, fl = [], [], []
    with gzip.open(os.path.join(cache_dir, "sumss212.dat.gz"), "rt", encoding="ascii", errors="ignore") as f:
        for line in f:
            parts = line.split()
            if len(parts) < 11:
                continue
            try:
                s = float(parts[10])
                if s < min_flux:
                    continue
                rh, rm, rs = float(parts[0]), float(parts[1]), float(parts[2])
                sgn = -1.0 if parts[3].startswith("-") else 1.0
                dd, dm, ds = abs(float(parts[3])), float(parts[4]), float(parts[5])
            except ValueError:
                continue
            ra.append(15.0 * (rh + rm / 60.0 + rs / 3600.0))
            dec.append(sgn * (dd + dm / 60.0 + ds / 3600.0))
            fl.append(s)
    return np.array(ra, dtype=np.float64), np.array(dec, dtype=np.float64), np.array(fl, dtype=np.float64)


def load_racs_csv(cache_dir, filename, flux_col="total_flux", use_dec_corr=True, min_flux=5.0):
    ra, dec, fl = [], [], []
    with open(os.path.join(cache_dir, filename), "r", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            s = float(r[flux_col])
            if s < min_flux:
                continue
            ra.append(float(r["ra"]))
            dc = r.get("dec_corr", "") if use_dec_corr else ""
            dec.append(float(dc) if dc != "" else float(r["dec"]))
            fl.append(s)
    return np.array(ra, dtype=np.float64), np.array(dec, dtype=np.float64), np.array(fl, dtype=np.float64)


def load_2mrs(cache_dir):
    ra, dec, z = [], [], []
    with tarfile.open(os.path.join(cache_dir, "2mrs_v240.tgz"), "r:gz") as tf:
        for raw_l in tf.extractfile("catalog/2mrs_1175_done.dat"):
            line = raw_l.decode("ascii", errors="ignore")
            if line.startswith("#") or not line.strip():
                continue
            p = line.split()
            ra.append(float(p[1]))
            dec.append(float(p[2]))
            z.append(float(p[24]) / 299792.458)
    return np.array(ra, dtype=np.float64), np.array(dec, dtype=np.float64), np.array(z, dtype=np.float64)


# =============================================================================
# Core Computation Primitives: Erosion, Maps, Fano, Cross-Matches, Tensors
# =============================================================================
def build_nb_graph(vecs32, radius_deg=3.3):
    t = cKDTree(vecs32)
    chord = 2.0 * math.sin(math.radians(radius_deg) / 2.0)
    return t.query_ball_tree(t, r=chord)


def erode_mask(mask, nb_graph, steps=1):
    m = mask.copy()
    for _ in range(steps):
        m = np.array([m[p] and all(m[q] for q in nb_graph[p]) for p in range(len(m))], dtype=bool)
    return m


def pack_map32(counts, mask):
    pix = np.nonzero(mask)[0]
    return {"pix": pix.tolist(), "cnt": counts[pix].astype(np.int64).tolist()}


def remove_2mrs(ra, dec, tree_2mrs, radius_arcsec=45.0):
    v = radec_to_vec(ra, dec)
    chord = 2.0 * math.sin(math.radians(radius_arcsec / 3600.0) / 2.0)
    d, _ = tree_2mrs.query(v)
    return d > chord


def compute_fano_high_res(ra, dec, mask32, nside_list=(128, 64)):
    rows = []
    for ns in nside_list:
        p_ra, p_dec = pix2radec(ns)
        parent32 = radec2pix(32, p_ra, p_dec)
        keep = mask32[parent32]
        cnt = np.bincount(radec2pix(ns, ra, dec), minlength=nside2npix(ns))[keep].astype(np.float64)
        v = pix2vec(ns)[keep]
        mu = float(np.mean(cnt))
        fano_raw = float(np.var(cnt, ddof=1) / mu)
        X = np.column_stack([np.ones(len(cnt)), v])
        r = cnt - X @ np.linalg.lstsq(X, cnt, rcond=None)[0]
        fano_nodip = float(np.sum(r * r) / (len(cnt) - 4) / mu)
        rows.append({
            "nside": int(ns),
            "n_pix": int(len(cnt)),
            "mean_N": mu,
            "fano_raw": fano_raw,
            "fano_nodip": fano_nodip,
        })
    return rows


def compute_tensor_deg4(X, y):
    """Exact uncentered degree-4 moment tensors for OLS + White HC0 sandwich covariance."""
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n, p = X.shape
    XtX = X.T @ X
    Xty = X.T @ y
    M_y2_XX = (X * (y * y)[:, None]).T @ X
    # M_y_XXX[a,b,c] = sum_i y_i X_ia X_ib X_ic
    Xy = X * y[:, None]
    M_y_XXX = np.einsum("ia,ib,ic->abc", Xy, X, X, optimize=True)
    # M_XXXX[a,b,c,d] = sum_i X_ia X_ib X_ic X_id
    XX = (X[:, :, None] * X[:, None, :]).reshape(n, p * p)
    M_XXXX = (XX.T @ XX).reshape(p, p, p, p)
    return {
        "n": int(n),
        "XtX": XtX.tolist(),
        "Xty": Xty.tolist(),
        "M_y2_XX": M_y2_XX.tolist(),
        "M_y_XXX": M_y_XXX.tolist(),
        "M_XXXX": M_XXXX.tolist(),
    }


def isolated_mutual_match(raA, decA, sA, raB, decB, sB, r_match_as=15.0, r_iso_as=90.0):
    """Strict 1-to-1 isolated mutual nearest-neighbor cross-match between A and B."""
    vA = radec_to_vec(raA, decA)
    vB = radec_to_vec(raB, decB)
    tA = cKDTree(vA)
    tB = cKDTree(vB)
    ch_iso = 2.0 * math.sin(math.radians(r_iso_as / 3600.0) / 2.0)
    ch_m = 2.0 * math.sin(math.radians(r_match_as / 3600.0) / 2.0)
    isoA = tA.query(vA, k=2)[0][:, 1] > ch_iso
    isoB = tB.query(vB, k=2)[0][:, 1] > ch_iso
    dAB, iAB = tB.query(vA, distance_upper_bound=ch_m)
    ok = (dAB < 1.0) & isoA
    iA = np.nonzero(ok)[0]
    iB = iAB[iA]
    _, iBA = tA.query(vB[iB])
    mut = (iBA == iA) & isoB[iB]
    return iA[mut], iB[mut]


def mad_clip_mask(y, n_mad=4.0):
    med = float(np.median(y))
    mad = 1.4826 * float(np.median(np.abs(y - med)))
    if mad <= 0:
        return np.ones(len(y), dtype=bool)
    return np.abs(y - med) < (n_mad * mad)


def bin_stats(y_arr):
    y_arr = np.asarray(y_arr, dtype=np.float64)
    return {
        "n": int(len(y_arr)),
        "sum_y": float(np.sum(y_arr)),
        "sum_y2": float(np.sum(y_arr * y_arr)),
    }


def compute_dec_step_profile(dec_m, y_centered, include_1deg=False, dec_bins_edges=None):
    out = {
        "n_tot": int(len(y_centered)),
        "south_all": bin_stats(y_centered[dec_m < -10.0]),
        "north_all": bin_stats(y_centered[dec_m >= -10.0]),
        "south_loc8": bin_stats(y_centered[(dec_m >= -18.0) & (dec_m < -10.0)]),
        "north_loc8": bin_stats(y_centered[(dec_m >= -10.0) & (dec_m < -2.0)]),
    }
    if include_1deg:
        b1 = []
        for dlo in range(-20, 1):
            m = (dec_m >= dlo) & (dec_m < dlo + 1)
            st = bin_stats(y_centered[m])
            st["dec_lo"] = int(dlo)
            st["dec_hi"] = int(dlo + 1)
            b1.append(st)
        out["bins_1deg"] = b1
    if dec_bins_edges is not None:
        bd = []
        for dlo, dhi in dec_bins_edges:
            m = (dec_m >= dlo) & (dec_m < dhi)
            st = bin_stats(y_centered[m])
            st["dec_lo"] = int(dlo)
            st["dec_hi"] = int(dhi)
            bd.append(st)
        out["bins_dec"] = bd
    return out


def local_count_slope(flux_arr, s0, factor=1.35):
    n1 = int(np.sum(flux_arr >= s0 / factor))
    n2 = int(np.sum(flux_arr >= s0 * factor))
    return float(math.log(n1 / n2) / math.log(factor * factor))


def build_archive(cache_dir, output_path, skip_download=False):
    t0 = time.time()
    print("=" * 80)
    print("BUILDING PC-000123 SUFFICIENT-STATISTICS ARCHIVE FROM PUBLIC CATALOGUES")
    print("=" * 80)

    provenance = ensure_catalogues(cache_dir, skip_download=skip_download)
    print(f"[1/7] Verified/downloaded all {len(provenance)} public raw catalogues ({time.time() - t0:.1f}s).")

    # HEALPix Nside=32 and Nside=16 geometry
    p32_ra, p32_dec = pix2radec(32)
    _, p32_b = radec_to_lb(p32_ra, p32_dec)
    vecs32 = pix2vec(32)
    p32_to_16 = radec2pix(16, p32_ra, p32_dec)
    nb33 = build_nb_graph(vecs32, radius_deg=3.3)

    # Load all raw catalogues
    print("[2/7] Loading raw catalogues ...")
    nv_ra, nv_dec, nv_s = load_nvss(cache_dir, min_flux=5.0)
    su_ra, su_dec, su_s = load_sumss(cache_dir, min_flux=5.0)
    rl1_ra, rl1_dec, rl1_s = load_racs_csv(cache_dir, "racs_low1_gt5mJy.csv", "total_flux_source", False, 5.0)
    rl2_ra, rl2_dec, rl2_s = load_racs_csv(cache_dir, "racs_low2_gt10mJy.csv", "total_flux", True, 10.0)
    rmm_ra, rmm_dec, rmm_s = load_racs_csv(cache_dir, "racs_mid1_multires_gt5mJy.csv", "total_flux", True, 5.0)
    rm25_ra, rm25_dec, rm25_s = load_racs_csv(cache_dir, "racs_mid1_25arcsec_gt5mJy.csv", "total_flux", True, 5.0)
    rh1_ra, rh1_dec, rh1_s = load_racs_csv(cache_dir, "racs_high1_gt5mJy.csv", "total_flux", True, 5.0)

    tg = read_fits_bintable_cols(os.path.join(cache_dir, "TGSSADR1_7sigma_catalog.fits"), ["RA", "DEC", "Total_flux"])
    tg_ra, tg_dec, tg_s = tg["RA"], tg["DEC"], tg["Total_flux"]

    lt = read_fits_bintable_cols(os.path.join(cache_dir, "LoTSS_DR2_v110_masked.srl.fits"), ["RA", "DEC", "Total_flux"])
    lt_ra, lt_dec, lt_s = lt["RA"], lt["DEC"], lt["Total_flux"]

    nos = read_fits_bintable_cols(
        os.path.join(cache_dir, "RACS-mid1_noscale_srl.fits"),
        ["RA", "DEC", "cDEC", "DEC_corr", "Total_flux"],
    )
    nos_s_all = nos["Total_flux"] * 1000.0  # Jy -> mJy
    nos_ok = np.isfinite(nos_s_all) & (nos_s_all >= 5.0)
    nos_ra = nos["RA"][nos_ok]
    if "cDEC" in nos:
        nos_dec = nos["cDEC"][nos_ok]
    elif "DEC_corr" in nos:
        nos_dec = nos["DEC_corr"][nos_ok]
    else:
        nos_dec = nos["DEC"][nos_ok]
    nos_s = nos_s_all[nos_ok]
    del nos, nos_s_all

    m2_ra, m2_dec, m2_z = load_2mrs(cache_dir)
    tree_2mrs_all = cKDTree(radec_to_vec(m2_ra, m2_dec))
    tree_2mrs_002 = cKDTree(radec_to_vec(m2_ra[m2_z < 0.02], m2_dec[m2_z < 0.02]))
    tree_2mrs_010 = cKDTree(radec_to_vec(m2_ra[m2_z < 0.10], m2_dec[m2_z < 0.10]))
    print(f"  Loaded all 11 catalogues ({time.time() - t0:.1f}s).")

    # =========================================================================
    # [3/7] Build all HEALPix Nside=32 maps & masks
    # =========================================================================
    print("[3/7] Building HEALPix Nside=32 maps and masks ...")
    maps = {}

    def count32(ra, dec):
        return np.bincount(radec2pix(32, ra, dec), minlength=12288)

    # NVSS masks (VLA Orion/Virgo/Fornax dynamic-range artifact boxes)
    sel_nv20 = nv_s >= 20.0
    c_nv20 = count32(nv_ra[sel_nv20], nv_dec[sel_nv20])
    m_nv_unb = erode_mask(c_nv20 > 0, nb33, 1) & (np.abs(p32_b) >= 10.0) & (p32_dec >= -39.0)
    nv_boxes = (
        ((p32_ra >= 82.0) & (p32_ra <= 90.5) & (p32_dec >= -6.5) & (p32_dec <= -1.0))     # Orion A/B
        | ((p32_ra >= 185.0) & (p32_ra <= 189.0) & (p32_dec >= 11.5) & (p32_dec <= 14.0)) # Virgo A / M87
        | ((p32_ra >= 49.5) & (p32_ra <= 52.0) & (p32_dec >= -38.0) & (p32_dec <= -36.0)) # Fornax A
    )
    m_nv = m_nv_unb & (~nv_boxes)
    maps["NVSS_20_raw_unboxed"] = pack_map32(c_nv20, m_nv_unb)
    maps["NVSS_20_raw"] = pack_map32(c_nv20, m_nv)

    k_nv20_002 = remove_2mrs(nv_ra[sel_nv20], nv_dec[sel_nv20], tree_2mrs_002, 45.0)
    k_nv20_010 = remove_2mrs(nv_ra[sel_nv20], nv_dec[sel_nv20], tree_2mrs_010, 45.0)
    maps["NVSS_20_2mrs002"] = pack_map32(count32(nv_ra[sel_nv20][k_nv20_002], nv_dec[sel_nv20][k_nv20_002]), m_nv)
    maps["NVSS_20_2mrs010"] = pack_map32(count32(nv_ra[sel_nv20][k_nv20_010], nv_dec[sel_nv20][k_nv20_010]), m_nv)

    sel_nv15 = nv_s >= 15.0
    k_nv15_010 = remove_2mrs(nv_ra[sel_nv15], nv_dec[sel_nv15], tree_2mrs_010, 45.0)
    maps["NVSS_15_2mrs010"] = pack_map32(count32(nv_ra[sel_nv15][k_nv15_010], nv_dec[sel_nv15][k_nv15_010]), m_nv)

    # RACS-low1 masks (4 high-RMS / bad-tile boxes: 0000+18A, 2215+18A, Virgo 1212/1237+12A, Hercules 1710+06A)
    sel_rl20 = rl1_s >= 20.0
    c_rl20 = count32(rl1_ra[sel_rl20], rl1_dec[sel_rl20])
    rl_boxes = (
        (((p32_ra >= 357.0) | (p32_ra <= 3.0)) & (p32_dec >= 16.5) & (p32_dec <= 21.0))
        | ((p32_ra >= 330.0) & (p32_ra <= 336.5) & (p32_dec >= 16.5) & (p32_dec <= 21.0))
        | ((p32_ra >= 184.0) & (p32_ra <= 191.5) & (p32_dec >= 9.5) & (p32_dec <= 15.0))
        | ((p32_ra >= 253.0) & (p32_ra <= 260.5) & (p32_dec >= 3.5) & (p32_dec <= 8.5))
    )
    m_rl20 = erode_mask(c_rl20 > 0, nb33, 1) & (np.abs(p32_b) >= 10.0) & (p32_dec >= -78.0) & (p32_dec <= 28.0) & (~rl_boxes)
    maps["RACS_low1_20_raw"] = pack_map32(c_rl20, m_rl20)
    k_rl20_002 = remove_2mrs(rl1_ra[sel_rl20], rl1_dec[sel_rl20], tree_2mrs_002, 25.0)
    k_rl20_010 = remove_2mrs(rl1_ra[sel_rl20], rl1_dec[sel_rl20], tree_2mrs_010, 25.0)
    maps["RACS_low1_20_2mrs002"] = pack_map32(count32(rl1_ra[sel_rl20][k_rl20_002], rl1_dec[sel_rl20][k_rl20_002]), m_rl20)
    maps["RACS_low1_20_2mrs010"] = pack_map32(count32(rl1_ra[sel_rl20][k_rl20_010], rl1_dec[sel_rl20][k_rl20_010]), m_rl20)

    sel_rl15 = rl1_s >= 15.0
    c_rl15 = count32(rl1_ra[sel_rl15], rl1_dec[sel_rl15])
    m_rl15 = erode_mask(c_rl15 > 0, nb33, 1) & (np.abs(p32_b) >= 10.0) & (p32_dec >= -78.0) & (p32_dec <= 28.0) & (~rl_boxes)
    k_rl15_010 = remove_2mrs(rl1_ra[sel_rl15], rl1_dec[sel_rl15], tree_2mrs_010, 25.0)
    maps["RACS_low1_15_2mrs010"] = pack_map32(count32(rl1_ra[sel_rl15][k_rl15_010], rl1_dec[sel_rl15][k_rl15_010]), m_rl15)

    # LoTSS-DR2 (2-step 3.3 deg erosion; 15" 2MRS cross-match matched to 6" PSF + extended lobes)
    sel_lt5 = lt_s >= 5.0
    c_lt5 = count32(lt_ra[sel_lt5], lt_dec[sel_lt5])
    m_lt = erode_mask(c_lt5 > 0, nb33, 2)
    maps["LoTSS_DR2_5_raw"] = pack_map32(c_lt5, m_lt)
    # Apply 2MRS removal only to LoTSS sources inside m_lt for speed
    in_lt_m = m_lt[radec2pix(32, lt_ra[sel_lt5], lt_dec[sel_lt5])]
    lt_ra_m = lt_ra[sel_lt5][in_lt_m]
    lt_dec_m = lt_dec[sel_lt5][in_lt_m]
    k_lt_002 = remove_2mrs(lt_ra_m, lt_dec_m, tree_2mrs_002, 15.0)
    k_lt_010 = remove_2mrs(lt_ra_m, lt_dec_m, tree_2mrs_010, 15.0)
    maps["LoTSS_DR2_5_2mrs002"] = pack_map32(count32(lt_ra_m[k_lt_002], lt_dec_m[k_lt_002]), m_lt)
    maps["LoTSS_DR2_5_2mrs010"] = pack_map32(count32(lt_ra_m[k_lt_010], lt_dec_m[k_lt_010]), m_lt)

    # RACS-mid1 25" (25" beam-matched 2MRS radius)
    sel_rm25 = rm25_s >= 20.0
    c_rm25 = count32(rm25_ra[sel_rm25], rm25_dec[sel_rm25])
    m_rm25_b = (np.abs(p32_b) >= 10.0) & (p32_dec >= -78.0) & (p32_dec <= 28.0) & (c_rm25 > 0)
    m_rm25_d26 = (np.abs(p32_b) >= 10.0) & (p32_dec >= -78.0) & (p32_dec <= 26.0) & (c_rm25 > 0)
    k_rm25_010 = remove_2mrs(rm25_ra[sel_rm25], rm25_dec[sel_rm25], tree_2mrs_010, 25.0)
    maps["RACS_mid1_25_20_raw_boehme"] = pack_map32(c_rm25, m_rm25_b)
    maps["RACS_mid1_25_20_raw_d26"] = pack_map32(c_rm25, m_rm25_d26)
    maps["RACS_mid1_25_20_2mrs010"] = pack_map32(count32(rm25_ra[sel_rm25][k_rm25_010], rm25_dec[sel_rm25][k_rm25_010]), m_rm25_d26)

    # RACS-mid1 multi-res (public CASDA: 20" 2MRS radius for standard census + 5" for Oayda 15 mJy comparison)
    sel_rmm20 = rmm_s >= 20.0
    c_rmm20 = count32(rmm_ra[sel_rmm20], rmm_dec[sel_rmm20])
    m_rmm = (np.abs(p32_b) >= 10.0) & (p32_dec >= -78.0) & (p32_dec <= 48.0) & (c_rmm20 > 0)
    k_rmm12_010 = remove_2mrs(rmm_ra[rmm_s >= 12.0], rmm_dec[rmm_s >= 12.0], tree_2mrs_010, 20.0)
    k_rmm12_all5 = remove_2mrs(rmm_ra[rmm_s >= 12.0], rmm_dec[rmm_s >= 12.0], tree_2mrs_all, 5.0)
    rmm12_ra = rmm_ra[rmm_s >= 12.0]
    rmm12_dec = rmm_dec[rmm_s >= 12.0]
    rmm12_s = rmm_s[rmm_s >= 12.0]
    maps["RACS_mid1_multi_20_raw"] = pack_map32(c_rmm20, m_rmm)
    maps["RACS_mid1_multi_20_2mrs010"] = pack_map32(
        count32(rmm12_ra[(rmm12_s >= 20.0) & k_rmm12_010], rmm12_dec[(rmm12_s >= 20.0) & k_rmm12_010]), m_rmm
    )

    # Source-level step-corrected maps for RACS-mid1 multi-res (Reviewer Point 2;
    # using this archive's measured local +-8 deg step 1.257% and 1-deg scan step 1.647%)
    m_rmm_oayda = (np.abs(p32_b) >= 5.0) & (p32_dec <= 48.7) & (count32(rmm12_ra[rmm12_s >= 15.0], rmm12_dec[rmm12_s >= 15.0]) > 0)
    maps["RACS_mid1_multi_15_oayda_raw"] = pack_map32(count32(rmm12_ra[rmm12_s >= 15.0], rmm12_dec[rmm12_s >= 15.0]), m_rmm_oayda)
    for tag, step_pct in [("base", 0.0), ("step126", 1.257), ("step165", 1.647)]:
        s_eff = rmm12_s.copy()
        if step_pct > 0.0:
            s_eff[rmm12_dec >= -10.0] /= math.exp(step_pct / 100.0)
        # 15 mJy Oayda-like (|b|>=5, dec<=48.7, 2MRS 5")
        sel_o = (s_eff >= 15.0) & k_rmm12_all5
        kname_o = "RACS_mid1_multi_15_oayda_2mrs5" if tag == "base" else f"RACS_mid1_multi_15_oayda_{tag}"
        maps[kname_o] = pack_map32(count32(rmm12_ra[sel_o], rmm12_dec[sel_o]), m_rmm_oayda)
        # 15 mJy standard (|b|>=10, -78<=dec<=48, 2MRS 20" z<0.10)
        sel_s15 = (s_eff >= 15.0) & k_rmm12_010
        kname_s15 = "RACS_mid1_multi_15_std_2mrs010" if tag == "base" else f"RACS_mid1_multi_15_std_{tag}"
        maps[kname_s15] = pack_map32(count32(rmm12_ra[sel_s15], rmm12_dec[sel_s15]), m_rmm)
        # 20 mJy standard step-corrected
        if step_pct > 0.0:
            sel_s20 = (s_eff >= 20.0) & k_rmm12_010
            maps[f"RACS_mid1_multi_20_2mrs010_{tag}"] = pack_map32(count32(rmm12_ra[sel_s20], rmm12_dec[sel_s20]), m_rmm)

    # Oayda et al. (2026) UNSCALED RACS-mid1 multi-res maps (15 mJy & 20 mJy)
    nos12_sel = nos_s >= 12.0
    nos12_ra, nos12_dec, nos12_s = nos_ra[nos12_sel], nos_dec[nos12_sel], nos_s[nos12_sel]
    k_nos_all5 = remove_2mrs(nos12_ra, nos12_dec, tree_2mrs_all, 5.0)
    k_nos_010 = remove_2mrs(nos12_ra, nos12_dec, tree_2mrs_010, 20.0)
    c_nos15 = count32(nos12_ra[nos12_s >= 15.0], nos12_dec[nos12_s >= 15.0])
    m_nos_oayda = (np.abs(p32_b) >= 5.0) & (p32_dec <= 48.7) & (c_nos15 > 0)
    m_nos_std = (np.abs(p32_b) >= 10.0) & (p32_dec >= -78.0) & (p32_dec <= 48.0) & (c_nos15 > 0)
    maps["RACS_mid1_noscale_15_oayda_raw"] = pack_map32(c_nos15, m_nos_oayda)
    maps["RACS_mid1_noscale_15_oayda_2mrs5"] = pack_map32(
        count32(nos12_ra[(nos12_s >= 15.0) & k_nos_all5], nos12_dec[(nos12_s >= 15.0) & k_nos_all5]), m_nos_oayda
    )
    maps["RACS_mid1_noscale_15_std_2mrs010"] = pack_map32(
        count32(nos12_ra[(nos12_s >= 15.0) & k_nos_010], nos12_dec[(nos12_s >= 15.0) & k_nos_010]), m_nos_std
    )
    maps["RACS_mid1_noscale_20_std_2mrs010"] = pack_map32(
        count32(nos12_ra[(nos12_s >= 20.0) & k_nos_010], nos12_dec[(nos12_s >= 20.0) & k_nos_010]), m_nos_std
    )

    # RACS-high1 (20" beam-matched 2MRS radius)
    sel_rh20 = rh1_s >= 20.0
    c_rh20 = count32(rh1_ra[sel_rh20], rh1_dec[sel_rh20])
    m_rh = erode_mask(c_rh20 > 0, nb33, 1) & (np.abs(p32_b) >= 10.0) & (p32_dec >= -78.0) & (p32_dec <= 48.0)
    k_rh20_010 = remove_2mrs(rh1_ra[sel_rh20], rh1_dec[sel_rh20], tree_2mrs_010, 20.0)
    maps["RACS_high1_20_raw"] = pack_map32(c_rh20, m_rh)
    maps["RACS_high1_20_2mrs010"] = pack_map32(count32(rh1_ra[sel_rh20][k_rh20_010], rh1_dec[sel_rh20][k_rh20_010]), m_rh)

    # SUMSS
    sel_su20 = su_s >= 20.0
    c_su20 = count32(su_ra[sel_su20], su_dec[sel_su20])
    m_su = erode_mask(c_su20 > 0, nb33, 1) & (np.abs(p32_b) >= 10.0) & (p32_dec <= -32.0)
    k_su20_010 = remove_2mrs(su_ra[sel_su20], su_dec[sel_su20], tree_2mrs_010, 45.0)
    maps["SUMSS_20_raw"] = pack_map32(c_su20, m_su)
    maps["SUMSS_20_2mrs010"] = pack_map32(count32(su_ra[sel_su20][k_su20_010], su_dec[sel_su20][k_su20_010]), m_su)

    # TGSS ADR1
    sel_tg100 = tg_s >= 100.0
    c_tg100 = count32(tg_ra[sel_tg100], tg_dec[sel_tg100])
    m_tg = erode_mask(c_tg100 > 0, nb33, 1) & (np.abs(p32_b) >= 10.0) & (p32_dec >= -49.0) & (p32_dec <= 80.0) & (c_tg100 >= 5)
    maps["TGSS_100_raw"] = pack_map32(c_tg100, m_tg)

    # Clean NVSS cap RACS-low1 overlap pixels (-38 <= Dec <= +26)
    m_ov_clean = m_nv & m_rl20 & (p32_dec >= -38.0) & (p32_dec <= 26.0)
    idx_ov_clean = np.nonzero(m_ov_clean)[0]
    maps["ov_racs_nvss_clean_pix"] = idx_ov_clean.tolist()
    print(f"  Built {len(maps)} maps (NVSS={int(m_nv.sum())}, RACS-low1={int(m_rl20.sum())}, LoTSS={int(m_lt.sum())}, clean_ov={len(idx_ov_clean)}).")

    # =========================================================================
    # [4/7] High-resolution Fano scaling (Nside=128, 64) & LoTSS flux-cut Fano
    # =========================================================================
    print("[4/7] Computing multi-resolution Fano diagnostics ...")
    fano_high_res = {
        "NVSS": compute_fano_high_res(nv_ra[sel_nv20], nv_dec[sel_nv20], m_nv),
        "RACS-low1": compute_fano_high_res(rl1_ra[sel_rl20], rl1_dec[sel_rl20], m_rl20),
        "RACS-mid1-25": compute_fano_high_res(rm25_ra[sel_rm25], rm25_dec[sel_rm25], m_rm25_d26),
        "RACS-mid1-mul": compute_fano_high_res(rmm_ra[sel_rmm20], rmm_dec[sel_rmm20], m_rmm),
        "RACS-high1": compute_fano_high_res(rh1_ra[sel_rh20], rh1_dec[sel_rh20], m_rh),
        "LoTSS-DR2": compute_fano_high_res(lt_ra[sel_lt5], lt_dec[sel_lt5], m_lt),
        "TGSS": compute_fano_high_res(tg_ra[sel_tg100], tg_dec[sel_tg100], m_tg),
    }
    lt_flux_rows = []
    v_lt_m = vecs32[m_lt]
    X_lt_m = np.column_stack([np.ones(int(m_lt.sum())), v_lt_m])
    for smin in [3.0, 5.0, 10.0, 20.0, 30.0]:
        sel = lt_s >= smin
        cnt = count32(lt_ra[sel], lt_dec[sel])[m_lt].astype(np.float64)
        mu = float(np.mean(cnt))
        r = cnt - X_lt_m @ np.linalg.lstsq(X_lt_m, cnt, rcond=None)[0]
        fn = float(np.sum(r * r) / (len(cnt) - 4) / mu)
        lt_flux_rows.append({"s_min": float(smin), "mean_N": mu, "fano_nodip": fn})
    fano_high_res["LoTSS_DR2_by_flux_N32"] = lt_flux_rows

    # =========================================================================
    # [5/7] Shared-Source Overlap Cross-Matching (NVSS, RACS-low1, LoTSS-DR2)
    # =========================================================================
    print("[5/7] Computing shared-source overlap cross-matches ...")

    def overlap_match(ra1, dec1, m1, ra2, dec2, m2):
        ov = m1 & m2
        in1 = ov[radec2pix(32, ra1, dec1)]
        in2 = ov[radec2pix(32, ra2, dec2)]
        r1_ov, d1_ov = ra1[in1], dec1[in1]
        # Match against all s2 sources above its flux cut (preventing artificial pixel-edge splits)
        t2 = cKDTree(radec_to_vec(ra2, dec2))
        d, _ = t2.query(radec_to_vec(r1_ov, d1_ov))
        ch225 = 2.0 * math.sin(math.radians(22.5 / 3600.0) / 2.0)
        ch450 = 2.0 * math.sin(math.radians(45.0 / 3600.0) / 2.0)
        sh225 = d <= ch225
        sh450 = d <= ch450
        # Bin 45" shared sources onto Nside=16 pixels where both surveys have >= 3 child pixels
        k16_1 = np.bincount(p32_to_16[m1], minlength=3072) >= 3
        k16_2 = np.bincount(p32_to_16[m2], minlength=3072) >= 3
        k16 = k16_1 & k16_2
        cnt16 = np.bincount(radec2pix(16, r1_ov[sh450], d1_ov[sh450]), minlength=3072)
        p16_nz = np.nonzero(k16 & (cnt16 > 0))[0]
        return {
            "n_pix32_ov": int(np.sum(ov)),
            "n1_ov": int(np.sum(in1)),
            "n2_ov": int(np.sum(in2)),
            "n_shared_22p5": int(np.sum(sh225)),
            "n_shared_45p0": int(np.sum(sh450)),
            "sh16_pix": p16_nz.tolist(),
            "sh16_cnt": cnt16[p16_nz].astype(np.int64).tolist(),
        }

    overlap_source_matching = {
        "NVSS_RACS": overlap_match(nv_ra[sel_nv20], nv_dec[sel_nv20], m_nv, rl1_ra[sel_rl20], rl1_dec[sel_rl20], m_rl20),
        "NVSS_LoTSS": overlap_match(nv_ra[sel_nv20], nv_dec[sel_nv20], m_nv, lt_ra[sel_lt5], lt_dec[sel_lt5], m_lt),
        "RACS_LoTSS": overlap_match(rl1_ra[sel_rl20], rl1_dec[sel_rl20], m_rl20, lt_ra[sel_lt5], lt_dec[sel_lt5], m_lt),
    }

    # =========================================================================
    # [6/7] Inter-Survey Tomography Uncentered Degree-4 Tensors
    # =========================================================================
    print("[6/7] Computing Doppler-invariant flux-ratio & multiplicity degree-4 tensors ...")
    tomography = {}

    # 6A. RACS-low1 vs NVSS: 1/S multiplicative+additive law + matched-depth shells + maps
    sn10 = nv_s >= 10.0
    sr10 = rl1_s >= 10.0
    iN_rn, iR_rn = isolated_mutual_match(
        nv_ra[sn10], nv_dec[sn10], nv_s[sn10],
        rl1_ra[sr10], rl1_dec[sr10], rl1_s[sr10],
        r_match_as=15.0, r_iso_as=90.0,
    )
    ra_rn = nv_ra[sn10][iN_rn]
    dec_rn = nv_dec[sn10][iN_rn]
    fN_rn = nv_s[sn10][iN_rn]
    fR_rn = rl1_s[sr10][iR_rn]
    in_ov_rn = m_ov_clean[radec2pix(32, ra_rn, dec_rn)]
    ra_rn, dec_rn, fN_rn, fR_rn = ra_rn[in_ov_rn], dec_rn[in_ov_rn], fN_rn[in_ov_rn], fR_rn[in_ov_rn]
    lr_rn = np.log(fR_rn / fN_rn)
    R0_rn = float(np.exp(np.median(lr_rn)))
    sg_rn = np.sqrt((fR_rn / R0_rn) * fN_rn)
    v_rn = radec_to_vec(ra_rn, dec_rn)

    # 8-parameter multiplicative + additive (1/S) fit on S_geom >= 18 mJy
    sel18 = sg_rn >= 18.0
    ok18 = mad_clip_mask(lr_rn[sel18], 4.0)
    y18 = lr_rn[sel18][ok18]
    v18 = v_rn[sel18][ok18]
    invS18 = 1.0 / sg_rn[sel18][ok18]
    X18 = np.column_stack([np.ones(len(y18)), v18, invS18, v18 * invS18[:, None]])
    t_ma = compute_tensor_deg4(X18, y18)
    t_ma["p"] = 8

    # Matched-depth count maps on clean overlap pixels & local-shell flux-ratio tensors
    # Symmetric local flux shell [S_N / sqrt(2), S_N * sqrt(2)] (width 2x centered on S_N)
    s_nv_ov = nv_s[m_ov_clean[radec2pix(32, nv_ra, nv_dec)]]
    s_rl_ov = rl1_s[m_ov_clean[radec2pix(32, rl1_ra, rl1_dec)]]
    shells_rn = {}
    for sN in [15, 20, 30, 50]:
        sR = R0_rn * sN
        maps[f"ov_NVSS_{sN}_cnt"] = count32(nv_ra[nv_s >= sN], nv_dec[nv_s >= sN])[idx_ov_clean].astype(np.int64).tolist()
        maps[f"ov_RACS_low1_matched_{sN}_cnt"] = count32(rl1_ra[rl1_s >= sR], rl1_dec[rl1_s >= sR])[idx_ov_clean].astype(np.int64).tolist()
        # Symmetric local shell [sN / sqrt(2), sN * sqrt(2)] around threshold
        m_sh = (sg_rn >= sN / math.sqrt(2.0)) & (sg_rn <= sN * math.sqrt(2.0))
        ok_sh = mad_clip_mask(lr_rn[m_sh], 4.0)
        y_sh = lr_rn[m_sh][ok_sh]
        v_sh = v_rn[m_sh][ok_sh]
        t_sh = compute_tensor_deg4(np.column_stack([np.ones(len(y_sh)), v_sh]), y_sh)
        # Effective local cumulative count slope (mean of NVSS at sN and RACS at sR)
        x_loc = 0.5 * (local_count_slope(s_nv_ov, sN, 1.35) + local_count_slope(s_rl_ov, sR, 1.35))
        t_sh["x_loc"] = float(x_loc)
        t_sh["sN"] = float(sN)
        t_sh["sR"] = float(sR)
        shells_rn[str(sN)] = t_sh

    tomography["racs_low1_vs_nvss"] = {
        "R0_median": R0_rn,
        "shells": shells_rn,
        "mult_add_1overS": t_ma,
    }

    # 6B. RACS-mid1 25" vs multi-res strictly within Dec <= +26, |b| >= 10
    sm25_15 = rm25_s >= 15.0
    smm_15 = rmm_s >= 15.0
    i25, imul = isolated_mutual_match(
        rm25_ra[sm25_15], rm25_dec[sm25_15], rm25_s[sm25_15],
        rmm_ra[smm_15], rmm_dec[smm_15], rmm_s[smm_15],
        r_match_as=10.0, r_iso_as=60.0,
    )
    ra_25m = rm25_ra[sm25_15][i25]
    dec_25m = rm25_dec[sm25_15][i25]
    f25 = rm25_s[sm25_15][i25]
    fmul = rmm_s[smm_15][imul]
    ov_mm = m_rm25_d26 & m_rmm
    in_ov_mm = ov_mm[radec2pix(32, ra_25m, dec_25m)]
    ra_25m, dec_25m, f25, fmul = ra_25m[in_ov_mm], dec_25m[in_ov_mm], f25[in_ov_mm], fmul[in_ov_mm]
    lr_25m = np.log(f25 / fmul)
    R0_25m = float(np.exp(np.median(lr_25m)))
    sg_25m = np.sqrt((f25 / R0_25m) * fmul)
    v_25m = radec_to_vec(ra_25m, dec_25m)

    m_faint = (sg_25m >= 20.0) & (sg_25m <= 35.0)
    ok_f = mad_clip_mask(lr_25m[m_faint], 4.0)
    t_faint = compute_tensor_deg4(np.column_stack([np.ones(int(ok_f.sum())), v_25m[m_faint][ok_f]]), lr_25m[m_faint][ok_f])

    m_bright = sg_25m >= 50.0
    ok_b = mad_clip_mask(lr_25m[m_bright], 4.0)
    t_bright = compute_tensor_deg4(np.column_stack([np.ones(int(ok_b.sum())), v_25m[m_bright][ok_b]]), lr_25m[m_bright][ok_b])

    s_rmm_ov = rmm_s[ov_mm[radec2pix(32, rmm_ra, rmm_dec)]]
    tomography["racs_mid1_25_vs_multi_d26"] = {
        "R0_median": R0_25m,
        "x_loc": local_count_slope(s_rmm_ov, 20.0, 1.35),
        "faint_20_35": t_faint,
        "bright_50p": t_bright,
    }

    # 6C. Component multiplicity per NVSS (>= 20 mJy) source within 45"
    def multiplicity_tensor(ra_ref, dec_ref, mask_ov, ra_hi, dec_hi, r_as=45.0):
        in_m = mask_ov[radec2pix(32, ra_ref, dec_ref)]
        rr, dd = ra_ref[in_m], dec_ref[in_m]
        vr = radec_to_vec(rr, dd)
        t_hi = cKDTree(radec_to_vec(ra_hi, dec_hi))
        chord = 2.0 * math.sin(math.radians(r_as / 3600.0) / 2.0)
        counts = np.array([len(lst) for lst in t_hi.query_ball_point(vr, r=chord)], dtype=np.float64)
        det = counts >= 1.0
        m_vals = counts[det]
        v_det = vr[det]
        mean_m = float(np.mean(m_vals))
        frac_m = float(np.mean(m_vals >= 2.0))
        y_m = m_vals / mean_m - 1.0
        t = compute_tensor_deg4(np.column_stack([np.ones(len(y_m)), v_det]), y_m)
        t["mean_mult"] = mean_m
        t["frac_multi"] = frac_m
        return t

    tomography["mult_racs_mid1_multi_per_nvss"] = multiplicity_tensor(
        nv_ra[sel_nv20], nv_dec[sel_nv20], m_nv & m_rmm,
        rmm_ra[rmm_s >= 5.0], rmm_dec[rmm_s >= 5.0], 45.0,
    )
    tomography["mult_lotss_per_nvss"] = multiplicity_tensor(
        nv_ra[sel_nv20], nv_dec[sel_nv20], m_lt,
        lt_ra[sel_lt5], lt_dec[sel_lt5], 45.0,
    )

    # 6D. RACS-high1 vs RACS-mid1-multi full overlap & TGSS vs NVSS full overlap
    sh20 = rh1_s >= 20.0
    sm20 = rmm_s >= 20.0
    iH, iM = isolated_mutual_match(
        rh1_ra[sh20], rh1_dec[sh20], rh1_s[sh20],
        rmm_ra[sm20], rmm_dec[sm20], rmm_s[sm20],
        r_match_as=15.0, r_iso_as=90.0,
    )
    ov_hm = m_rh & m_rmm
    in_hm = ov_hm[radec2pix(32, rh1_ra[sh20][iH], rh1_dec[sh20][iH])]
    v_hm = radec_to_vec(rh1_ra[sh20][iH][in_hm], rh1_dec[sh20][iH][in_hm])
    fH_hm, fM_hm = rh1_s[sh20][iH][in_hm], rmm_s[sm20][iM][in_hm]
    lr_hm = np.log(fH_hm / fM_hm)
    R0_hm = float(np.exp(np.median(lr_hm)))
    ok_hm = mad_clip_mask(lr_hm, 4.0)
    t_hm = compute_tensor_deg4(np.column_stack([np.ones(int(ok_hm.sum())), v_hm[ok_hm]]), lr_hm[ok_hm])
    t_hm["R0_median"] = R0_hm
    s_rh_ov = rh1_s[ov_hm[radec2pix(32, rh1_ra, rh1_dec)]]
    t_hm["x_loc"] = local_count_slope(s_rh_ov, 20.0, 1.35)
    tomography["racs_high1_vs_mid1_multi_full"] = t_hm

    # TGSS (>= 60 mJy) vs NVSS (>= 15 mJy) on TGSS cap NVSS overlap
    st60 = tg_s >= 60.0
    sn15 = nv_s >= 15.0
    iT, iN_tn = isolated_mutual_match(
        tg_ra[st60], tg_dec[st60], tg_s[st60],
        nv_ra[sn15], nv_dec[sn15], nv_s[sn15],
        r_match_as=15.0, r_iso_as=90.0,
    )
    ov_tn = m_tg & m_nv
    in_tn = ov_tn[radec2pix(32, tg_ra[st60][iT], tg_dec[st60][iT])]
    v_tn = radec_to_vec(tg_ra[st60][iT][in_tn], tg_dec[st60][iT][in_tn])
    fT_tn, fN_tn = tg_s[st60][iT][in_tn], nv_s[sn15][iN_tn][in_tn]
    lr_tn = np.log(fT_tn / fN_tn)
    R0_tn = float(np.exp(np.median(lr_tn)))
    sg_tn = np.sqrt((fT_tn / R0_tn) * fN_tn)
    sel_tn = sg_tn >= 20.0
    ok_tn = mad_clip_mask(lr_tn[sel_tn], 4.0)
    t_tn = compute_tensor_deg4(np.column_stack([np.ones(int(ok_tn.sum())), v_tn[sel_tn][ok_tn]]), lr_tn[sel_tn][ok_tn])
    t_tn["R0_median"] = R0_tn
    s_tg_ov = tg_s[ov_tn[radec2pix(32, tg_ra, tg_dec)]]
    t_tn["x_loc"] = local_count_slope(s_tg_ov, 100.0, 1.35)
    tomography["tgss_vs_nvss_full"] = t_tn

    # 6E. 5-Survey Common-Belt Pairwise Tensors (-38 <= Dec <= +26, |b| >= 10, S_geom >= 50 mJy)
    print("  Building 5-survey common-belt pairwise tensors (10 pairs) ...")
    surv5_data = {
        "NVSS": (nv_ra[nv_s >= 20.0], nv_dec[nv_s >= 20.0], nv_s[nv_s >= 20.0]),
        "RACS_low1": (rl1_ra[rl1_s >= 20.0], rl1_dec[rl1_s >= 20.0], rl1_s[rl1_s >= 20.0]),
        "RACS_low2": (rl2_ra[rl2_s >= 20.0], rl2_dec[rl2_s >= 20.0], rl2_s[rl2_s >= 20.0]),
        "RACS_mid1_multi": (rmm_ra[rmm_s >= 20.0], rmm_dec[rmm_s >= 20.0], rmm_s[rmm_s >= 20.0]),
        "RACS_high1": (rh1_ra[rh1_s >= 20.0], rh1_dec[rh1_s >= 20.0], rh1_s[rh1_s >= 20.0]),
    }
    surv5_names = ["NVSS", "RACS_low1", "RACS_low2", "RACS_mid1_multi", "RACS_high1"]
    # Precompute KD-trees and 90" self-isolation once per survey
    s5_cache = {}
    ch90 = 2.0 * math.sin(math.radians(90.0 / 3600.0) / 2.0)
    for nm in surv5_names:
        ra_a, dec_a, fl_a = surv5_data[nm]
        v_a = radec_to_vec(ra_a, dec_a)
        tr_a = cKDTree(v_a)
        iso_a = tr_a.query(v_a, k=2)[0][:, 1] > ch90
        s5_cache[nm] = (ra_a, dec_a, fl_a, v_a, tr_a, iso_a)

    ch15 = 2.0 * math.sin(math.radians(15.0 / 3600.0) / 2.0)
    common_belt = {}
    for i in range(5):
        for j in range(i + 1, 5):
            nA, nB = surv5_names[i], surv5_names[j]
            raA, decA, flA, vA, tA, isoA = s5_cache[nA]
            raB, decB, flB, vB, tB, isoB = s5_cache[nB]
            dAB, iAB = tB.query(vA, distance_upper_bound=ch15)
            ok = (dAB < 1.0) & isoA
            iA = np.nonzero(ok)[0]
            iB = iAB[iA]
            _, iBA = tA.query(vB[iB])
            mut = (iBA == iA) & isoB[iB]
            iA, iB = iA[mut], iB[mut]
            ra_m, dec_m = raA[iA], decA[iA]
            _, b_m = radec_to_lb(ra_m, dec_m)
            in_b = (dec_m >= -38.0) & (dec_m <= 26.0) & (np.abs(b_m) >= 10.0)
            fA, fB, v_m = flA[iA][in_b], flB[iB][in_b], vA[iA][in_b]
            lr = np.log(fA / fB)
            R0 = float(np.exp(np.median(lr)))
            sg = np.sqrt((fA / R0) * fB)
            sel50 = sg >= 50.0
            ok50 = mad_clip_mask(lr[sel50], 4.0)
            t_pair = compute_tensor_deg4(
                np.column_stack([np.ones(int(ok50.sum())), v_m[sel50][ok50]]),
                lr[sel50][ok50],
            )
            t_pair["R0_median"] = R0
            common_belt[f"{nA}_vs_{nB}"] = t_pair
    tomography["common_belt_5survey"] = common_belt

    # =========================================================================
    # [7/7] Declination Step-Function Profiles at Dec = -10 deg (+ Oayda Noscale)
    # =========================================================================
    print("[7/7] Computing Dec = -10 deg step profiles (8 original + 2 Oayda-noscale + LoTSS S/F) ...")

    def build_dec_pair(raA, decA, flA, raB, decB, flB, r_m=15.0, r_iso=90.0, s_geom_min=40.0,
                       dec_min=-38.0, include_1deg=False, dec_bins_edges=None):
        iA, iB = isolated_mutual_match(raA, decA, flA, raB, decB, flB, r_m, r_iso)
        ra_m, dec_m = raA[iA], decA[iA]
        _, b_m = radec_to_lb(ra_m, dec_m)
        ok_b = (np.abs(b_m) >= 10.0) & (dec_m >= dec_min)
        dec_m, fA, fB = dec_m[ok_b], flA[iA][ok_b], flB[iB][ok_b]
        lr = np.log(fA / fB)
        R0 = float(np.exp(np.median(lr)))
        sg = np.sqrt((fA / R0) * fB)
        sel = sg >= s_geom_min
        lr_s = lr[sel] - math.log(R0)
        dec_s = dec_m[sel]
        ok_m = mad_clip_mask(lr_s, 4.0)
        return compute_dec_step_profile(dec_s[ok_m], lr_s[ok_m], include_1deg=include_1deg, dec_bins_edges=dec_bins_edges)

    nv20_d = (nv_ra[nv_s >= 20.0], nv_dec[nv_s >= 20.0], nv_s[nv_s >= 20.0])
    rl1_20_d = (rl1_ra[rl1_s >= 20.0], rl1_dec[rl1_s >= 20.0], rl1_s[rl1_s >= 20.0])
    rl2_20_d = (rl2_ra[rl2_s >= 20.0], rl2_dec[rl2_s >= 20.0], rl2_s[rl2_s >= 20.0])
    rmm_20_d = (rmm_ra[rmm_s >= 20.0], rmm_dec[rmm_s >= 20.0], rmm_s[rmm_s >= 20.0])
    rm25_20_d = (rm25_ra[rm25_s >= 20.0], rm25_dec[rm25_s >= 20.0], rm25_s[rm25_s >= 20.0])
    rh1_20_d = (rh1_ra[rh1_s >= 20.0], rh1_dec[rh1_s >= 20.0], rh1_s[rh1_s >= 20.0])
    tg_60_d = (tg_ra[tg_s >= 60.0], tg_dec[tg_s >= 60.0], tg_s[tg_s >= 60.0])
    nos_20_d = (nos_ra[nos_s >= 20.0], nos_dec[nos_s >= 20.0], nos_s[nos_s >= 20.0])

    dec_bins_nvss = [(-38, -20), (-20, -13), (-13, -10), (-10, -8), (-8, 0), (0, 10), (10, 20), (20, 35), (35, 48)]
    dec_bins_full = [(-78, -40), (-40, -20), (-20, -13), (-13, -10), (-10, -8), (-8, 0), (0, 10), (10, 20), (20, 35), (35, 48)]

    dec_step_profiles = {
        "RACS_mid1_multi_over_NVSS": build_dec_pair(*rmm_20_d, *nv20_d, dec_min=-38.0, include_1deg=True, dec_bins_edges=dec_bins_nvss),
        "RACS_mid1_25_over_NVSS": build_dec_pair(*rm25_20_d, *nv20_d, dec_min=-38.0),
        "RACS_low1_over_NVSS": build_dec_pair(*rl1_20_d, *nv20_d, dec_min=-38.0),
        "RACS_low2_over_NVSS": build_dec_pair(*rl2_20_d, *nv20_d, dec_min=-38.0),
        "RACS_high1_over_NVSS": build_dec_pair(*rh1_20_d, *nv20_d, dec_min=-38.0),
        "TGSS_over_NVSS": build_dec_pair(*tg_60_d, *nv20_d, dec_min=-38.0),
        "RACS_mid1_multi_over_RACS_low1": build_dec_pair(*rmm_20_d, *rl1_20_d, dec_min=-38.0),
        "RACS_high1_over_RACS_mid1_multi": build_dec_pair(*rh1_20_d, *rmm_20_d, dec_min=-38.0),
        # New profiles directly auditing Oayda et al. (2026) unscaled RACS-mid1 vs public CASDA & NVSS
        "RACS_mid1_noscale_over_NVSS": build_dec_pair(*nos_20_d, *nv20_d, dec_min=-38.0, include_1deg=True, dec_bins_edges=dec_bins_nvss),
        "RACS_mid1_pub_over_noscale": build_dec_pair(*rmm_20_d, *nos_20_d, r_m=5.0, r_iso=60.0, dec_min=-78.0, include_1deg=True, dec_bins_edges=dec_bins_full),
    }

    # LoTSS Spring (110 <= RA <= 260) vs Fall (outside) bright flux ratio vs NVSS
    lt_in_m = m_lt[radec2pix(32, lt_ra, lt_dec)] & (lt_s >= 50.0)
    nv_in_m = m_lt[radec2pix(32, nv_ra, nv_dec)] & (nv_s >= 20.0)
    iL_sf, iN_sf = isolated_mutual_match(
        lt_ra[lt_in_m], lt_dec[lt_in_m], lt_s[lt_in_m],
        nv_ra[nv_in_m], nv_dec[nv_in_m], nv_s[nv_in_m],
        r_match_as=15.0, r_iso_as=90.0,
    )
    ra_sf = lt_ra[lt_in_m][iL_sf]
    fL_sf = lt_s[lt_in_m][iL_sf]
    fN_sf = nv_s[nv_in_m][iN_sf]
    lr_sf = np.log(fL_sf / fN_sf)
    R0_sf = float(np.exp(np.median(lr_sf)))
    lr_sf_c = lr_sf - math.log(R0_sf)
    ok_sf = mad_clip_mask(lr_sf_c, 4.0)
    ra_sf, lr_sf_c = ra_sf[ok_sf], lr_sf_c[ok_sf]
    is_spring = (ra_sf >= 110.0) & (ra_sf <= 260.0)
    dec_step_profiles["LoTSS_Spring_vs_Fall_flux_over_NVSS"] = {
        "spring": bin_stats(lr_sf_c[is_spring]),
        "fall": bin_stats(lr_sf_c[~is_spring]),
    }

    archive = {
        "description": (
            "Offline sufficient-statistics archive for PC-000123 (radio-source & quasar cosmic dipole), "
            "built deterministically from 11 public catalogues by build_sufficient_stats.py. "
            "Zero fitted dipole vectors, covariances, or chi-squared values stored."
        ),
        "provenance": provenance,
        "maps_nside32": maps,
        "overlap_source_matching": overlap_source_matching,
        "fano_high_res": fano_high_res,
        "tomography_tensors": tomography,
        "dec_step_profiles": dec_step_profiles,
    }

    # Deterministic gzip output (mtime=0 so repeated runs yield identical SHA-256!)
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    raw_json = json.dumps(archive, separators=(",", ":")).encode("utf-8")
    with open(output_path, "wb") as raw_f:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw_f, compresslevel=9, mtime=0) as gz:
            gz.write(raw_json)

    sha = file_sha256(output_path)
    sz = os.path.getsize(output_path)
    print("\n" + "=" * 80)
    print(f"WROTE {output_path} ({sz:,d} bytes, SHA-256={sha}) in {time.time() - t0:.1f}s!")
    print("=" * 80)
    return sha


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parser.add_argument("--cache-dir", default=os.path.join(script_dir, "raw_catalogues"),
                        help="Directory to store/read raw public catalogues.")
    parser.add_argument("--output", default=os.path.join(script_dir, "radio_dipole_sufficient_stats.json.gz"),
                        help="Output gzipped JSON archive path.")
    parser.add_argument("--skip-download", action="store_true",
                        help="Require all raw catalogues to already exist in --cache-dir (offline mode).")
    args = parser.parse_args()
    build_archive(args.cache_dir, args.output, skip_download=args.skip_download)


if __name__ == "__main__":
    main()
