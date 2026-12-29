#!/usr/bin/env python3
"""
Build `catwise_quaia_sufficient_stats.json.gz` directly from the four public
Zenodo FITS catalogues for Physics Commons problem PC-001798.

Dependencies: Python 3 stdlib, numpy, and scipy ONLY (zero astropy/healpy).
Implements an exact FITS BINTABLE reader and exact HEALPix RING/NESTED pixelization
(Gorski et al. 2005) directly in NumPy.

Public Zenodo input catalogues (exact SHA-256 checksums verified at runtime):
  1. catwise_agns_masked_final_w1lt16p5_alpha.fits
     DOI: 10.5281/zenodo.8303800
     URL: https://zenodo.org/api/records/8303800/files/catwise_agns_masked_final_w1lt16p5_alpha.fits/content
     SHA-256: 1fc8bcfc19da3602037dc7bdaa1a044a1d0c13cc76816b21c9e97e68f014605d
  2. MASKS_exclude_master_final.fits
     DOI: 10.5281/zenodo.8303800
     URL: https://zenodo.org/api/records/8303800/files/MASKS_exclude_master_final.fits/content
     SHA-256: fcacb23a6805c2c0cc2fdd64c55d546fb56343555580c100f99fca80ebab6131
  3. quaia_G20.0.fits
     DOI: 10.5281/zenodo.8060755
     URL: https://zenodo.org/api/records/8060755/files/quaia_G20.0.fits/content
     SHA-256: 87b03f9dc9bd5105c9df85574a890a269a7d404392b3907d15c790082bbf2ef1
  4. selection_function_NSIDE64_G20.0.fits
     DOI: 10.5281/zenodo.8060755
     URL: https://zenodo.org/api/records/8060755/files/selection_function_NSIDE64_G20.0.fits/content
     SHA-256: f51b40b4ec42bec91f0e8972515247ea6cb06c0c77b6d9af4b97beddb71aa887

Usage:
  python3 build_sufficient_stats.py --data-dir /path/to/fits [--download] \
      --out catwise_quaia_sufficient_stats.json.gz
"""
import argparse
import gzip
import hashlib
import json
import os
import re
import time
import urllib.request

os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
os.environ.setdefault("OMP_NUM_THREADS", "4")

import numpy as np
from scipy import optimize
from scipy.spatial import cKDTree

ZENODO_FILES = {
    "catwise_fits": {
        "filename": "catwise_agns_masked_final_w1lt16p5_alpha.fits",
        "zenodo_doi": "10.5281/zenodo.8303800",
        "url": "https://zenodo.org/api/records/8303800/files/catwise_agns_masked_final_w1lt16p5_alpha.fits/content",
        "sha256": "1fc8bcfc19da3602037dc7bdaa1a044a1d0c13cc76816b21c9e97e68f014605d",
    },
    "catwise_mask_fits": {
        "filename": "MASKS_exclude_master_final.fits",
        "zenodo_doi": "10.5281/zenodo.8303800",
        "url": "https://zenodo.org/api/records/8303800/files/MASKS_exclude_master_final.fits/content",
        "sha256": "fcacb23a6805c2c0cc2fdd64c55d546fb56343555580c100f99fca80ebab6131",
    },
    "quaia_fits": {
        "filename": "quaia_G20.0.fits",
        "zenodo_doi": "10.5281/zenodo.8060755",
        "url": "https://zenodo.org/api/records/8060755/files/quaia_G20.0.fits/content",
        "sha256": "87b03f9dc9bd5105c9df85574a890a269a7d404392b3907d15c790082bbf2ef1",
    },
    "quaia_sf_fits": {
        "filename": "selection_function_NSIDE64_G20.0.fits",
        "zenodo_doi": "10.5281/zenodo.8060755",
        "url": "https://zenodo.org/api/records/8060755/files/selection_function_NSIDE64_G20.0.fits/content",
        "sha256": "f51b40b4ec42bec91f0e8972515247ea6cb06c0c77b6d9af4b97beddb71aa887",
    },
}

# Standard IAU / Hipparcos ICRS <-> Galactic and J2000 Ecliptic rotation matrices
R_ICRS_TO_GAL = np.array([
    [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
    [ 0.4941094278755837, -0.4448296299600112,  0.7469822444972189],
    [-0.8676661490190047, -0.1980763734312015,  0.4559837761750669],
])
_EPS_J2000 = np.deg2rad(23.43929111111111)
R_ICRS_TO_ECL = np.array([
    [1.0, 0.0, 0.0],
    [0.0, np.cos(_EPS_J2000), np.sin(_EPS_J2000)],
    [0.0, -np.sin(_EPS_J2000), np.cos(_EPS_J2000)],
])
R_GAL_TO_ECL = R_ICRS_TO_ECL @ R_ICRS_TO_GAL.T

# Planck 2018 CMB kinematic dipole direction (Secrest et al. 2021)
L_CMB, B_CMB = 264.021, 48.253
N_CMB = np.array([
    np.cos(np.deg2rad(B_CMB)) * np.cos(np.deg2rad(L_CMB)),
    np.cos(np.deg2rad(B_CMB)) * np.sin(np.deg2rad(L_CMB)),
    np.sin(np.deg2rad(B_CMB)),
])


# ============================================================================
# File Verification, Download, and Pure-NumPy FITS BINTABLE Reader
# ============================================================================

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def ensure_data_files(data_dir, download=False, skip_checksum=False):
    os.makedirs(data_dir, exist_ok=True)
    paths = {}
    provenance = {}
    for key, info in ZENODO_FILES.items():
        fpath = os.path.join(data_dir, info["filename"])
        if not os.path.exists(fpath):
            if not download:
                raise FileNotFoundError(
                    f"Missing {fpath}. Download from {info['url']} or pass --download."
                )
            print(f"Downloading {info['filename']} from Zenodo ({info['zenodo_doi']})...")
            urllib.request.urlretrieve(info["url"], fpath)
        digest = sha256_file(fpath)
        if not skip_checksum and digest != info["sha256"]:
            raise ValueError(
                f"SHA-256 mismatch for {info['filename']}: got {digest}, expected {info['sha256']}"
            )
        paths[key] = fpath
        provenance[key] = {
            "filename": info["filename"],
            "zenodo_doi": info["zenodo_doi"],
            "sha256": digest,
        }
    return paths, provenance


def read_fits_bintable(path, hdu_index=1, columns=None):
    """Read a FITS BINTABLE HDU into a dict of native-endian NumPy arrays."""
    fits_types = {
        "L": "i1", "B": "u1", "I": ">i2", "J": ">i4", "K": ">i8",
        "E": ">f4", "D": ">f8", "A": "S1",
    }
    with open(path, "rb") as f:
        cur = 0
        while True:
            hdr = b""
            while True:
                blk = f.read(2880)
                if not blk:
                    raise EOFError(f"HDU {hdu_index} not found in {path}")
                hdr += blk
                cards = [blk[i:i + 80].decode("ascii", errors="replace") for i in range(0, 2880, 80)]
                if any(c.startswith("END ") or c.strip() == "END" for c in cards):
                    break
            cards = [hdr[i:i + 80].decode("ascii", errors="replace") for i in range(0, len(hdr), 80)]
            meta = {}
            for c in cards:
                k = c[:8].strip()
                if k == "END":
                    break
                if "=" in c[8:10]:
                    v = c[10:].split("/")[0].strip().strip("'").strip()
                    meta[k] = v
            naxis = int(meta.get("NAXIS", 0))
            if naxis > 0:
                bitpix = abs(int(meta["BITPIX"])) // 8
                n1 = int(meta.get("NAXIS1", 1))
                n2 = int(meta.get("NAXIS2", 1)) if naxis >= 2 else 1
                pcount = int(meta.get("PCOUNT", 0))
                gcount = int(meta.get("GCOUNT", 1))
                nbytes = bitpix * n1 * n2 * gcount + pcount
            else:
                n1 = n2 = nbytes = 0
            if cur == hdu_index:
                tfields = int(meta["TFIELDS"])
                dtype_list = []
                names = []
                for j in range(1, tfields + 1):
                    name = meta[f"TTYPE{j}"]
                    tform = meta[f"TFORM{j}"]
                    m = re.match(r"^(\d*)([A-Z])$", tform)
                    if not m:
                        raise ValueError(f"Unsupported FITS TFORM: {tform}")
                    rep = int(m.group(1)) if m.group(1) else 1
                    code = m.group(2)
                    if code == "A":
                        dt = f"S{rep}"
                    elif rep == 1:
                        dt = fits_types[code]
                    else:
                        dt = (fits_types[code], (rep,))
                    dtype_list.append((name, dt))
                    names.append(name)
                rec_dtype = np.dtype(dtype_list)
                if rec_dtype.itemsize != n1:
                    raise ValueError(f"Row size mismatch: {rec_dtype.itemsize} vs {n1}")
                arr = np.fromfile(f, dtype=rec_dtype, count=n2)
                want = names if columns is None else columns
                out = {}
                for col in want:
                    val = arr[col]
                    if val.dtype.kind in ("f", "i", "u"):
                        out[col] = np.asarray(val, dtype=val.dtype.newbyteorder("="))
                    else:
                        out[col] = val
                return out
            pad = ((nbytes + 2879) // 2880) * 2880
            f.seek(pad, 1)
            cur += 1


# ============================================================================
# Pure-NumPy HEALPix RING/NESTED Geometry (Gorski et al. 2005)
# ============================================================================

def lb_to_vec(l_deg, b_deg):
    l = np.deg2rad(l_deg)
    b = np.deg2rad(b_deg)
    cb = np.cos(b)
    return np.column_stack([cb * np.cos(l), cb * np.sin(l), np.sin(b)])


def ang2pix_ring(nside, lon_deg, lat_deg):
    theta = np.deg2rad(90.0 - np.asarray(lat_deg, dtype=np.float64))
    phi = np.deg2rad(np.asarray(lon_deg, dtype=np.float64)) % (2.0 * np.pi)
    z = np.cos(theta)
    za = np.abs(z)
    tt = phi / (0.5 * np.pi)
    ipix = np.empty(z.shape, dtype=np.int64)
    nl4 = 4 * nside
    ncap = 2 * nside * (nside - 1)
    npix = 12 * nside * nside

    eq = za <= (2.0 / 3.0)
    if np.any(eq):
        temp1 = nside * (0.5 + tt[eq])
        temp2 = nside * (0.75 * z[eq])
        jp = np.floor(temp1 - temp2).astype(np.int64)
        jm = np.floor(temp1 + temp2).astype(np.int64)
        ir = nside + 1 + jp - jm
        kshift = 1 - (ir & 1)
        ip = (jp + jm - nside + kshift + 1) // 2
        ip = np.where(ip >= nl4, ip - nl4, ip)
        ip = np.where(ip < 0, ip + nl4, ip)
        ipix[eq] = ncap + (ir - 1) * nl4 + ip

    pol = ~eq
    if np.any(pol):
        tp = tt[pol] - np.floor(tt[pol])
        st = np.sin(theta[pol])
        omza = (st * st) / (1.0 + za[pol])
        tmp = nside * np.sqrt(3.0 * omza)
        jp = np.floor(tp * tmp).astype(np.int64)
        jm = np.floor((1.0 - tp) * tmp).astype(np.int64)
        ir = jp + jm + 1
        ip = np.floor(tt[pol] * ir).astype(np.int64)
        ip = np.minimum(ip, 4 * ir - 1)
        north = z[pol] > 0.0
        p_idx = np.empty_like(ir)
        p_idx[north] = 2 * ir[north] * (ir[north] - 1) + ip[north]
        p_idx[~north] = npix - 2 * ir[~north] * (ir[~north] + 1) + ip[~north]
        ipix[pol] = p_idx
    return ipix


def pix2ang_ring(nside, ipix):
    ip = np.asarray(ipix, dtype=np.int64)
    npix = 12 * nside * nside
    ncap = 2 * nside * (nside - 1)
    nl2 = 2 * nside
    nl4 = 4 * nside
    fact2 = 4.0 / npix
    fact1 = (2 * nside) * fact2

    z = np.empty(ip.shape, dtype=np.float64)
    phi = np.empty(ip.shape, dtype=np.float64)

    m_n = ip < ncap
    if np.any(m_n):
        ip_n = ip[m_n]
        iring = ((1 + np.sqrt(1 + 2 * ip_n)).astype(np.int64)) // 2
        while True:
            t = 2 * iring * (iring - 1) > ip_n
            if not np.any(t):
                break
            iring[t] -= 1
        while True:
            t = 2 * iring * (iring + 1) <= ip_n
            if not np.any(t):
                break
            iring[t] += 1
        iphi = ip_n - 2 * iring * (iring - 1) + 1
        z[m_n] = 1.0 - (iring * iring) * fact2
        phi[m_n] = (iphi - 0.5) * (0.5 * np.pi / iring)

    m_eq = (ip >= ncap) & (ip < npix - ncap)
    if np.any(m_eq):
        ip_e = ip[m_eq] - ncap
        iring = (ip_e // nl4) + nside
        iphi = (ip_e % nl4) + 1
        fodd = np.where(((iring + nside) & 1) == 1, 1.0, 0.5)
        z[m_eq] = (nl2 - iring) * fact1
        phi[m_eq] = (iphi - fodd) * (0.5 * np.pi / nside)

    m_s = ip >= npix - ncap
    if np.any(m_s):
        ip_s = npix - ip[m_s]
        iring = ((1 + np.sqrt(2 * ip_s - 1)).astype(np.int64)) // 2
        while True:
            t = 2 * iring * (iring - 1) >= ip_s
            if not np.any(t):
                break
            iring[t] -= 1
        while True:
            t = 2 * iring * (iring + 1) < ip_s
            if not np.any(t):
                break
            iring[t] += 1
        iphi = 4 * iring + 1 - (ip_s - 2 * iring * (iring - 1))
        z[m_s] = -1.0 + (iring * iring) * fact2
        phi[m_s] = (iphi - 0.5) * (0.5 * np.pi / iring)

    return np.rad2deg(phi) % 360.0, np.rad2deg(np.arcsin(np.clip(z, -1.0, 1.0)))


def _deinterleave(p):
    x = np.zeros_like(p)
    y = np.zeros_like(p)
    for b in range(16):
        x |= ((p >> (2 * b)) & 1) << b
        y |= ((p >> (2 * b + 1)) & 1) << b
    return x, y


def nest2ring(nside, ipnest):
    ip = np.asarray(ipnest, dtype=np.int64)
    npface = nside * nside
    face = ip // npface
    p = ip % npface
    ix, iy = _deinterleave(p)
    jrll = np.array([2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4], dtype=np.int64)
    jpll = np.array([1, 3, 5, 7, 0, 2, 4, 6, 1, 3, 5, 7], dtype=np.int64)
    jr = jrll[face] * nside - ix - iy - 1
    npix = 12 * npface
    ncap = 2 * nside * (nside - 1)
    nl4 = 4 * nside

    nr = np.empty_like(jr)
    kshift = np.zeros_like(jr)
    n_before = np.empty_like(jr)
    m_n = jr < nside
    m_s = jr > 3 * nside
    m_e = (~m_n) & (~m_s)

    nr[m_n] = jr[m_n]
    n_before[m_n] = 2 * nr[m_n] * (nr[m_n] - 1)
    nr[m_s] = 4 * nside - jr[m_s]
    n_before[m_s] = npix - 2 * (nr[m_s] + 1) * nr[m_s]
    nr[m_e] = nside
    kshift[m_e] = (jr[m_e] - nside) & 1
    n_before[m_e] = ncap + (jr[m_e] - nside) * nl4

    jp = (jpll[face] * nr + ix - iy + 1 + kshift) // 2
    max_jp = 4 * nr
    jp = np.where(jp > max_jp, jp - max_jp, jp)
    jp = np.where(jp < 1, jp + max_jp, jp)
    return n_before + jp - 1


def ring2nest_table(nside):
    npix = 12 * nside * nside
    n2r = nest2ring(nside, np.arange(npix, dtype=np.int64))
    r2n = np.empty(npix, dtype=np.int64)
    r2n[n2r] = np.arange(npix, dtype=np.int64)
    return r2n


# ============================================================================
# Secrest et al. (2021) Mask Construction & Linear Estimators
# ============================================================================

def offset_by_deg(lon_deg, lat_deg, posang_deg, dist_deg):
    cos_a = np.cos(np.deg2rad(dist_deg))
    sin_a = np.sin(np.deg2rad(dist_deg))
    cos_c = np.sin(np.deg2rad(lat_deg))
    sin_c = np.cos(np.deg2rad(lat_deg))
    cos_B = np.cos(np.deg2rad(posang_deg))
    sin_B = np.sin(np.deg2rad(posang_deg))
    cos_b = cos_c * cos_a + sin_c * sin_a * cos_B
    xsin_A = sin_a * sin_B * sin_c
    xcos_A = cos_a - cos_b * cos_c
    A = np.arctan2(xsin_A, xcos_A)
    return (lon_deg + np.rad2deg(A)) % 360.0, np.rad2deg(np.arcsin(np.clip(cos_b, -1.0, 1.0)))


def build_catwise_mask64(masks, gal_cut=30.0, nside_hi=512, nside_lo=64):
    """Exact Nside=512->64 Secrest et al. (2021) mask (onesided, strict downgrade)."""
    npix_lo = 12 * nside_lo * nside_lo
    p_lo = np.arange(npix_lo, dtype=np.int64)
    l_lo, b_lo = pix2ang_ring(nside_lo, p_lo)
    v_lo = lb_to_vec(l_lo, b_lo)
    r2n_lo = ring2nest_table(nside_lo)

    m_v_gal = lb_to_vec(masks["ra"], masks["dec"]) @ R_ICRS_TO_GAL.T
    m_l = np.rad2deg(np.arctan2(m_v_gal[:, 1], m_v_gal[:, 0])) % 360.0
    m_b = np.rad2deg(np.arcsin(np.clip(m_v_gal[:, 2], -1.0, 1.0)))

    margin = 1.5
    def_masked = np.abs(b_lo) <= (gal_cut - margin)
    boundary = (np.abs(b_lo) > (gal_cut - margin)) & (np.abs(b_lo) <= (gal_cut + margin))

    circ_idx = np.where((masks["pa"] <= 2.0) & (masks["radius"] < 30.0))[0]
    ell_idx = np.where(masks["pa"] > 2.0)[0]

    for i in circ_idx:
        rad = float(masks["radius"][i])
        dots = v_lo @ m_v_gal[i]
        if rad > margin:
            def_masked |= (dots >= np.cos(np.deg2rad(rad - margin)))
        boundary |= (dots >= np.cos(np.deg2rad(rad + margin))) & (~def_masked)

    for i in ell_idx:
        rad = float(masks["radius"][i])
        dots = v_lo @ m_v_gal[i]
        boundary |= (dots >= np.cos(np.deg2rad(rad + margin))) & (~def_masked)

    keep64 = ~def_masked
    bnd_ring = np.where(boundary & (~def_masked))[0]
    factor = (nside_hi // nside_lo) ** 2
    bnd_nest_lo = r2n_lo[bnd_ring]
    sub_nest_hi = (bnd_nest_lo[:, None] * factor + np.arange(factor, dtype=np.int64)[None, :]).ravel()
    sub_ring_hi = nest2ring(nside_hi, sub_nest_hi)
    lh, bh = pix2ang_ring(nside_hi, sub_ring_hi)
    vh = lb_to_vec(lh, bh)

    kh = np.abs(bh) > gal_cut
    for i in circ_idx:
        rad = float(masks["radius"][i])
        kh &= (vh @ m_v_gal[i] < np.cos(np.deg2rad(rad)))
    for i in ell_idx:
        rad = float(masks["radius"][i])
        ba = float(masks["ba"][i])
        pa = float(masks["pa"][i])
        c = rad * ba
        l1, b1 = offset_by_deg(m_l[i], m_b[i], 90.0 - pa, c)
        l2, b2 = offset_by_deg(m_l[i], m_b[i], 270.0 - pa, c)
        v1 = lb_to_vec(np.array([l1]), np.array([b1]))[0]
        v2 = lb_to_vec(np.array([l2]), np.array([b2]))[0]
        s1 = np.rad2deg(np.arccos(np.clip(vh @ v1, -1.0, 1.0)))
        s2 = np.rad2deg(np.arccos(np.clip(vh @ v2, -1.0, 1.0)))
        kh &= ((s1 + s2) > (2.0 * rad))

    keep64[bnd_ring] = np.all(kh.reshape(len(bnd_ring), factor), axis=1)
    return keep64


def fit_gp_b_mle(counts, lam):
    """Exact Consul & Jain Generalised Poisson MLE for overdispersion b and Fisher SE."""
    N = np.asarray(counts, dtype=np.float64)
    L = np.asarray(lam, dtype=np.float64)

    def neg_ll(b):
        a = L * (1.0 - b)
        t = a + N * b
        if np.any(a <= 0) or np.any(t <= 0):
            return 1e30
        return -float(np.sum(np.log(a) + (N - 1.0) * np.log(t) - a - N * b))

    res = optimize.minimize_scalar(neg_ll, bounds=(-0.15, 0.95), method="bounded", options={"xatol": 1e-8})
    b_hat = float(res.x)
    denom = L * (1.0 - b_hat) + N * b_hat
    info = float(np.sum(1.0 / ((1.0 - b_hat) ** 2) + (N - 1.0) * ((N - L) ** 2) / (denom ** 2)))
    return b_hat, 1.0 / np.sqrt(info)


def fit_map_ols(counts, weights, vecs, becl, include_becl=True):
    N = np.asarray(counts, dtype=np.float64)
    w = np.asarray(weights, dtype=np.float64)
    nb = float(np.sum(N) / np.sum(w))
    y = N / (w * nb) - 1.0
    if include_becl:
        X = np.column_stack([np.ones(len(N)), vecs, becl - np.mean(becl)])
    else:
        X = np.column_stack([np.ones(len(N)), vecs])
    XW = X * w[:, None]
    XtWX = X.T @ XW
    beta = np.linalg.solve(XtWX, XW.T @ y)
    D = beta[1:4] / (1.0 + beta[0])
    y_ecl = float(beta[4] / (1.0 + beta[0])) if include_becl else 0.0
    lam = nb * w * (1.0 + X @ beta)
    cov_sn = np.linalg.inv(XtWX)[1:4, 1:4] / nb
    return D, y_ecl, lam, cov_sn


def fit_src_dipole(y, vecs, becl):
    X = np.column_stack([np.ones(len(y)), vecs, becl - np.mean(becl)])
    XtX = X.T @ X
    beta = np.linalg.solve(XtX, X.T @ y)
    resid = y - X @ beta
    s2 = float(np.dot(resid, resid) / (len(y) - X.shape[1]))
    cov = s2 * np.linalg.inv(XtX)
    return beta[1:4], cov[1:4, 1:4], float(beta[0])


def rlist(arr, dec=6):
    return [round(float(x), dec) for x in arr]


def rmat(arr, dec=10):
    return [[round(float(x), dec) for x in row] for row in arr]


# ============================================================================
# Main Archive Builder
# ============================================================================

def build_archive(data_dir, download=False, skip_checksum=False):
    t0 = time.time()
    paths, provenance = ensure_data_files(data_dir, download=download, skip_checksum=skip_checksum)
    print(f"Verified all 4 Zenodo FITS files ({time.time() - t0:.1f}s).")

    cw = read_fits_bintable(
        paths["catwise_fits"],
        columns=["ra", "dec", "l", "b", "elat", "ebv", "w1", "w2", "w12", "w12e", "alpha_W1"],
    )
    masks = read_fits_bintable(paths["catwise_mask_fits"])
    q = read_fits_bintable(
        paths["quaia_fits"],
        columns=["ra", "dec", "l", "b", "redshift_quaia", "phot_g_mean_mag", "mag_w1_vg", "mag_w2_vg"],
    )
    sf64_icrs = read_fits_bintable(paths["quaia_sf_fits"])["T"].ravel()

    # 1. Build exact Secrest et al. (2021) Nside=512->64 Galactic mask
    mask64 = build_catwise_mask64(masks)
    n_unm64 = int(np.sum(mask64))
    p64 = np.arange(49152, dtype=np.int64)
    l64, b64 = pix2ang_ring(64, p64)
    v64 = lb_to_vec(l64, b64)
    becl64 = np.abs(np.rad2deg(np.arcsin(np.clip((v64 @ R_GAL_TO_ECL.T)[:, 2], -1.0, 1.0))))
    r2n_64 = ring2nest_table(64)

    ip64_cw = ang2pix_ring(64, cw["l"], cw["b"])
    in_m64 = mask64[ip64_cw]
    in_s21_all = cw["w1"] < 16.4
    in_s22_all = cw["w1"] < 16.5
    in_s21 = in_s21_all & in_m64
    in_s22 = in_s22_all & in_m64
    print(f"Mask Nside=64: {n_unm64:,} unmasked pixels (f_sky={n_unm64/49152:.6f}), "
          f"N_s21={np.sum(in_s21):,}, N_s22={np.sum(in_s22):,}")

    # 2. Aggregate gal16 (Nside=16 RING, f_p >= 0.25)
    parent16_ring = nest2ring(16, r2n_64 // 16)
    cnt16_ok = np.bincount(parent16_ring, weights=mask64.astype(np.int64), minlength=3072)
    f_p16 = cnt16_ok / 16.0
    keep16 = np.where(f_p16 >= 0.25)[0]
    ip16_cw = parent16_ring[ip64_cw]

    N16_s21 = np.bincount(ip16_cw[in_s21], minlength=3072)[keep16]
    N16_s22 = np.bincount(ip16_cw[in_s22], minlength=3072)[keep16]
    N16_s21_b = np.bincount(ip16_cw[in_s21 & (cw["w12"] < 1.10)], minlength=3072)[keep16]
    N16_s21_r = np.bincount(ip16_cw[in_s21 & (cw["w12"] >= 1.10)], minlength=3072)[keep16]
    N16_s22_b = np.bincount(ip16_cw[in_s22 & (cw["w12"] < 1.10)], minlength=3072)[keep16]
    N16_s22_r = np.bincount(ip16_cw[in_s22 & (cw["w12"] >= 1.10)], minlength=3072)[keep16]

    rx16 = np.bincount(parent16_ring[mask64], weights=v64[mask64, 0], minlength=3072)[keep16] / cnt16_ok[keep16]
    ry16 = np.bincount(parent16_ring[mask64], weights=v64[mask64, 1], minlength=3072)[keep16] / cnt16_ok[keep16]
    rz16 = np.bincount(parent16_ring[mask64], weights=v64[mask64, 2], minlength=3072)[keep16] / cnt16_ok[keep16]
    rn16 = np.sqrt(rx16 ** 2 + ry16 ** 2 + rz16 ** 2)
    rx16, ry16, rz16 = rx16 / rn16, ry16 / rn16, rz16 / rn16
    becl16 = np.bincount(parent16_ring[mask64], weights=becl64[mask64], minlength=3072)[keep16] / cnt16_ok[keep16]
    absb16 = np.bincount(parent16_ring[mask64], weights=np.abs(b64[mask64]), minlength=3072)[keep16] / cnt16_ok[keep16]
    ebv16 = np.bincount(ip16_cw[in_s22], weights=cw["ebv"][in_s22], minlength=3072)[keep16] / N16_s22

    gal16 = {
        "n_pix": int(len(keep16)),
        "fsky_nside64": round(n_unm64 / 49152.0, 6),
        "n_unmasked_nside64": n_unm64,
        "N_s21_total_catalog": int(np.sum(in_s21_all)),
        "N_s22_total_catalog": int(np.sum(in_s22_all)),
        "N_s21_unmasked_64": int(np.sum(in_s21)),
        "N_s22_unmasked_64": int(np.sum(in_s22)),
        "ipix16": [int(x) for x in keep16],
        "f_p": [round(float(x), 6) for x in f_p16[keep16]],
        "rx": rlist(rx16, 6),
        "ry": rlist(ry16, 6),
        "rz": rlist(rz16, 6),
        "abs_becl": rlist(becl16, 4),
        "abs_b": rlist(absb16, 4),
        "N_s21": [int(x) for x in N16_s21],
        "N_s22": [int(x) for x in N16_s22],
        "N_s21_blue": [int(x) for x in N16_s21_b],
        "N_s21_red": [int(x) for x in N16_s21_r],
        "N_s22_blue": [int(x) for x in N16_s22_b],
        "N_s22_red": [int(x) for x in N16_s22_r],
        "ebv": rlist(ebv16, 6),
    }

    # 3. Cross-match CatWISE S21 -> Quaia (<2" ICRS)
    v_cw_icrs = lb_to_vec(cw["ra"], cw["dec"])
    v_q_icrs = lb_to_vec(q["ra"], q["dec"])
    tree_q = cKDTree(v_q_icrs)
    max_chord = 2.0 * np.sin(np.deg2rad(2.0 / 3600.0) / 2.0)

    s21_all_idx = np.where(in_s21_all)[0]
    dist_c2q, iq_c2q = tree_q.query(v_cw_icrs[s21_all_idx], k=1, distance_upper_bound=max_chord)
    m_c2q = np.isfinite(dist_c2q) & (iq_c2q < len(q["ra"]))
    ic_sh_all = s21_all_idx[m_c2q]
    iq_sh_all = iq_c2q[m_c2q]

    # 4. Joint CatWISE S21 x Quaia ICRS Nside=64 -> Nside=16 map
    ra64, dec64 = pix2ang_ring(64, p64)
    v64_icrs = lb_to_vec(ra64, dec64)
    v64_i2g = v64_icrs @ R_ICRS_TO_GAL.T
    l64_i2g = np.rad2deg(np.arctan2(v64_i2g[:, 1], v64_i2g[:, 0])) % 360.0
    b64_i2g = np.rad2deg(np.arcsin(np.clip(v64_i2g[:, 2], -1.0, 1.0)))
    becl64_i = np.abs(np.rad2deg(np.arcsin(np.clip((v64_icrs @ R_ICRS_TO_ECL.T)[:, 2], -1.0, 1.0))))
    cw_mask_on_icrs64 = mask64[ang2pix_ring(64, l64_i2g, b64_i2g)]
    joint_m64 = cw_mask_on_icrs64 & (sf64_icrs >= 0.5)

    ip64_cw_icrs = ang2pix_ring(64, cw["ra"], cw["dec"])
    ip64_q_icrs = ang2pix_ring(64, q["ra"], q["dec"])
    in_j_cw = in_s21_all & joint_m64[ip64_cw_icrs]
    in_j_q = joint_m64[ip64_q_icrs]
    in_j_sh = joint_m64[ip64_cw_icrs[ic_sh_all]]

    cnt16_j = np.bincount(parent16_ring, weights=joint_m64.astype(np.int64), minlength=3072)
    f_cw16 = cnt16_j / 16.0
    f_q16 = np.bincount(parent16_ring, weights=(joint_m64 * sf64_icrs), minlength=3072) / 16.0
    keep16_j = np.where(f_cw16 >= 0.25)[0]

    ip16_cw_i = parent16_ring[ip64_cw_icrs]
    ip16_q_i = parent16_ring[ip64_q_icrs]
    N16_j_cw = np.bincount(ip16_cw_i[in_j_cw], minlength=3072)[keep16_j]
    N16_j_q = np.bincount(ip16_q_i[in_j_q], minlength=3072)[keep16_j]
    N16_j_sh = np.bincount(ip16_cw_i[ic_sh_all[in_j_sh]], minlength=3072)[keep16_j]

    rx_j = np.bincount(parent16_ring[joint_m64], weights=v64_i2g[joint_m64, 0], minlength=3072)[keep16_j] / cnt16_j[keep16_j]
    ry_j = np.bincount(parent16_ring[joint_m64], weights=v64_i2g[joint_m64, 1], minlength=3072)[keep16_j] / cnt16_j[keep16_j]
    rz_j = np.bincount(parent16_ring[joint_m64], weights=v64_i2g[joint_m64, 2], minlength=3072)[keep16_j] / cnt16_j[keep16_j]
    rn_j = np.sqrt(rx_j ** 2 + ry_j ** 2 + rz_j ** 2)
    rx_j, ry_j, rz_j = rx_j / rn_j, ry_j / rn_j, rz_j / rn_j
    becl_j = np.bincount(parent16_ring[joint_m64], weights=becl64_i[joint_m64], minlength=3072)[keep16_j] / cnt16_j[keep16_j]

    joint16 = {
        "n_pix": int(len(keep16_j)),
        "n_unmasked_icrs64": int(np.sum(joint_m64)),
        "fsky_icrs64": round(float(np.sum(joint_m64)) / 49152.0, 6),
        "N_cw_total": int(np.sum(in_j_cw)),
        "N_q_total": int(np.sum(in_j_q)),
        "N_shared_total": int(np.sum(in_j_sh)),
        "ipix16_icrs": [int(x) for x in keep16_j],
        "f_cw": rlist(f_cw16[keep16_j], 6),
        "f_q": rlist(f_q16[keep16_j], 6),
        "rx": rlist(rx_j, 6),
        "ry": rlist(ry_j, 6),
        "rz": rlist(rz_j, 6),
        "abs_becl": rlist(becl_j, 4),
        "N_cw": [int(x) for x in N16_j_cw],
        "N_q": [int(x) for x in N16_j_q],
        "N_shared": [int(x) for x in N16_j_sh],
    }

    # 5. Redshift histograms (Quaia all + S21 matched Blue/Red in mask64)
    in_m64_sh = in_m64[ic_sh_all]
    ic_m = ic_sh_all[in_m64_sh]
    iq_m = iq_sh_all[in_m64_sh]
    z_edges = np.linspace(0.0, 4.5, 91)
    h_q_all, _ = np.histogram(q["redshift_quaia"], bins=z_edges)
    h_mb, _ = np.histogram(q["redshift_quaia"][iq_m[cw["w12"][ic_m] < 1.10]], bins=z_edges)
    h_mr, _ = np.histogram(q["redshift_quaia"][iq_m[cw["w12"][ic_m] >= 1.10]], bins=z_edges)
    z_hists = {
        "z_edges": [round(float(x), 4) for x in z_edges],
        "quaia_all_counts": [int(x) for x in h_q_all],
        "matched_blue_counts": [int(x) for x in h_mb],
        "matched_red_counts": [int(x) for x in h_mr],
    }

    # 6. Generalised Poisson resolution scaling (S22: Nside = 128, 64, 32, 16, 8, 4)
    # Fit baseline M+D+|b_ecl| rate at Nside=64 and aggregate/subdivide consistently across resolutions
    idx64 = np.where(mask64)[0]
    c64_s22_all = np.bincount(ip64_cw[in_s22], minlength=49152)
    _, _, lam64_unm, _ = fit_map_ols(c64_s22_all[idx64], np.ones(len(idx64)), v64[idx64], becl64[idx64])
    lam64_full = np.zeros(49152, dtype=np.float64)
    lam64_full[idx64] = lam64_unm

    gp_res = []
    # Nside=128: upgrade mask64 to 128 via nest -> 4 children per mask64 pixel
    ip128_cw = ang2pix_ring(128, cw["l"][in_s22], cw["b"][in_s22])
    r2n_128 = ring2nest_table(128)
    m64_nest = np.zeros(49152, dtype=bool)
    m64_nest[r2n_64] = mask64
    m128 = m64_nest[r2n_128 // 4]
    idx128 = np.where(m128)[0]
    l128, b128 = pix2ang_ring(128, idx128)
    v128 = lb_to_vec(l128, b128)
    becl128 = np.abs(np.rad2deg(np.arcsin(np.clip((v128 @ R_GAL_TO_ECL.T)[:, 2], -1.0, 1.0))))
    c128 = np.bincount(ip128_cw, minlength=12 * 128 * 128)[idx128]
    _, _, lam128, _ = fit_map_ols(c128, np.ones(len(idx128)), v128, becl128)
    F128 = float(np.var((c128 - lam128) / np.sqrt(lam128)))
    b128_hat, se128 = fit_gp_b_mle(c128, lam128)
    gp_res.append({
        "nside": 128, "n_pix": int(len(idx128)), "mean_N": round(float(np.mean(c128)), 3),
        "mean_fp": 1.0, "F_obs": round(F128, 5), "b_mle": round(b128_hat, 5), "se_b": round(se128, 5),
    })

    for ns in [64, 32, 16, 8, 4]:
        fac = (64 // ns) ** 2
        p_ring = nest2ring(ns, r2n_64 // fac)
        npix_ns = 12 * ns * ns
        cnt_ok = np.bincount(p_ring, weights=mask64.astype(np.int64), minlength=npix_ns)
        fp_ns = cnt_ok / float(fac)
        thr = 1.0 if ns >= 8 else 0.9
        keep_ns = np.where(fp_ns >= thr)[0]
        c_ns = np.bincount(p_ring[ip64_cw[in_s22]], minlength=npix_ns)[keep_ns]
        lam_ns = np.bincount(p_ring, weights=lam64_full, minlength=npix_ns)[keep_ns]
        F_ns = float(np.mean(((c_ns - lam_ns) ** 2) / lam_ns))
        b_ns, se_ns = fit_gp_b_mle(c_ns, lam_ns)
        gp_res.append({
            "nside": ns, "n_pix": int(len(keep_ns)), "mean_N": round(float(np.mean(c_ns)), 3),
            "mean_fp": round(float(np.mean(fp_ns[keep_ns])), 5),
            "F_obs": round(F_ns, 5), "b_mle": round(b_ns, 5), "se_b": round(se_ns, 5),
        })

    # 7. Generalised Poisson flux-cut scaling at Nside=64 (W1 < 15.8 .. 16.5)
    gp_flux = []
    for wcut in [15.8, 15.9, 16.0, 16.1, 16.2, 16.3, 16.4, 16.5]:
        sel_w = in_m64 & (cw["w1"] < wcut)
        c64 = np.bincount(ip64_cw[sel_w], minlength=49152)[idx64]
        _, _, lam64, _ = fit_map_ols(c64, np.ones(len(idx64)), v64[idx64], becl64[idx64])
        F64 = float(np.var((c64 - lam64) / np.sqrt(lam64)))
        b64, se64 = fit_gp_b_mle(c64, lam64)
        gp_flux.append({
            "w1_cut": wcut, "N_in": int(np.sum(sel_w)), "mean_N64": round(float(np.mean(c64)), 4),
            "F_obs": round(F64, 5), "b_mle": round(b64, 5), "se_b": round(se64, 5),
        })

    # 8. Coupled flux-color Ellis-Baldwin boundary summary
    eb_summary = {}
    for key, sel, wcut in [("s21", in_s21, 16.4), ("s22", in_s22, 16.5)]:
        w1s = cw["w1"][sel]
        cs = cw["w12"][sel]
        alps = -cw["alpha_W1"][sel]
        x_bin = float(2.5 / np.log(10.0) * np.mean((w1s >= wcut - 0.02) & (w1s < wcut)) / 0.02)
        grid = np.linspace(wcut - 0.5, wcut, 11)
        logN = np.log10([np.sum(w1s < g) for g in grid])
        p2 = np.polyfit(grid - wcut, logN, 2)
        x_quad = float(2.5 * p2[1])
        k_w1 = float(np.log(10.0) / 2.5 * x_bin)
        xc_bin = float(np.mean((cs >= 0.80) & (cs < 0.82)) / 0.02)
        eb_summary[key] = {
            "N_in": int(np.sum(sel)),
            "x_w1_bin002": round(x_bin, 5),
            "x_w1_quad": round(x_quad, 5),
            "k_w1": round(k_w1, 5),
            "x_c_bin002": round(xc_bin, 5),
            "alpha_full": round(float(np.mean(alps)), 5),
            "alpha_faint_bnd": round(float(np.mean(alps[w1s >= wcut - 0.05])), 5),
            "alpha_color_bnd": round(float(np.mean(alps[cs < 0.85])), 5),
        }

    # 9. Disjoint W1-W2 color slices on S21
    color_slices_s21 = []
    for lo, hi in [(0.8, 0.9), (0.9, 1.0), (1.0, 1.1), (1.1, 1.25), (1.25, 9.9)]:
        sel_c = in_s21 & (cw["w12"] >= lo) & (cw["w12"] < hi)
        c64 = np.bincount(ip64_cw[sel_c], minlength=49152)[idx64]
        D_c, yecl_c, _, _ = fit_map_ols(c64, np.ones(len(idx64)), v64[idx64], becl64[idx64])
        color_slices_s21.append({
            "lo": lo, "hi": hi, "N_in": int(np.sum(sel_c)),
            "D_vec": rlist(D_c, 6), "y_ecl": round(yecl_c, 6),
        })

    # 10. Inter-pipeline CatWISE_raw - unWISE photometric calibration & selection-free controls
    A1_m = 0.039 * 3.1 * cw["ebv"][ic_m]
    A2_m = 0.026 * 3.1 * cw["ebv"][ic_m]
    cw_w1_r = cw["w1"][ic_m] + A1_m
    cw_w2_r = cw["w2"][ic_m] + A2_m
    cw_w12_r = cw_w1_r - cw_w2_r
    cw_w12_d = cw["w12"][ic_m]
    uw_w1 = q["mag_w1_vg"][iq_m]
    uw_w2 = q["mag_w2_vg"][iq_m]
    uw_w12 = uw_w1 - uw_w2
    dw1 = cw_w1_r - uw_w1
    dw2 = cw_w2_r - uw_w2
    dw12 = dw1 - dw2
    v_m = lb_to_vec(cw["l"][ic_m], cw["b"][ic_m])
    be_m = np.abs(cw["elat"][ic_m])
    absb_m = np.abs(cw["b"][ic_m])
    g_m = q["phot_g_mean_mag"][iq_m]

    clip25 = (np.abs(dw1) < 0.25) & (np.abs(dw2) < 0.25)
    cal_subsets = {
        "all_matched_clipped": clip25,
        "bright_uW1lt15p5_uW12gt1": clip25 & (uw_w1 < 15.5) & (uw_w12 > 1.0),
        "bright_30_45": clip25 & (uw_w1 < 15.5) & (uw_w12 > 1.0) & (absb_m <= 45.0),
        "bright_gt45": clip25 & (uw_w1 < 15.5) & (uw_w12 > 1.0) & (absb_m > 45.0),
        "very_bright_uW1lt14p5_Glt18p5": clip25 & (uw_w1 < 14.5) & (uw_w12 > 1.0) & (g_m < 18.5),
    }
    cw_minus_unwise_cal = {}
    for kname, msub in cal_subsets.items():
        b1, c1, _ = fit_src_dipole(dw1[msub], v_m[msub], be_m[msub])
        b2, c2, _ = fit_src_dipole(dw2[msub], v_m[msub], be_m[msub])
        b12, c12, _ = fit_src_dipole(dw12[msub], v_m[msub], be_m[msub])
        cw_minus_unwise_cal[kname] = {
            "N": int(np.sum(msub)),
            "dw1": rlist(b1, 7), "dw1_cov": rmat(c1, 11),
            "dw2": rlist(b2, 7), "dw2_cov": rmat(c2, 11),
            "dw12": rlist(b12, 7), "dw12_cov": rmat(c12, 11),
        }

    # Selection-free color-split controls on the 379,211 matched quasars & all 461,276 Quaia W12>=0.8
    def binary_split_stat(I_arr, v_arr, be_arr, denom_override=None):
        f0 = float(np.mean(I_arr))
        denom = f0 * (1.0 - f0) if denom_override is None else float(denom_override)
        b, c, _ = fit_src_dipole(I_arr, v_arr, be_arr)
        return {"dD": rlist(b / denom, 6), "cov": rmat(c / (denom ** 2), 10)}

    I_cw_d = (cw_w12_d >= 1.10).astype(np.float64)
    I_cw_r = (cw_w12_r >= 1.10).astype(np.float64)
    I_uw_r = (uw_w12 >= 1.10).astype(np.float64)
    denom_cw_d = float(np.mean(I_cw_d) * (1.0 - np.mean(I_cw_d)))

    ip64_q_gal = ang2pix_ring(64, q["l"], q["b"])
    q_u12_all = q["mag_w1_vg"] - q["mag_w2_vg"]
    q_sel_08 = mask64[ip64_q_gal] & (q_u12_all >= 0.80)
    v_q08 = lb_to_vec(q["l"][q_sel_08], q["b"][q_sel_08])
    be_q08 = np.abs(np.rad2deg(np.arcsin(np.clip((v_q08 @ R_GAL_TO_ECL.T)[:, 2], -1.0, 1.0))))
    q_all_stat = binary_split_stat((q_u12_all[q_sel_08] >= 1.10).astype(np.float64), v_q08, be_q08)
    q_all_stat["N"] = int(np.sum(q_sel_08))

    selection_free_color_splits = {
        "matched_N": int(len(ic_m)),
        "matched_cw": binary_split_stat(I_cw_d, v_m, be_m),
        "matched_uw": binary_split_stat(I_uw_r, v_m, be_m),
        "paired_flip_raw": binary_split_stat(I_cw_r - I_uw_r, v_m, be_m, denom_override=denom_cw_d),
        "paired_flip_dered": binary_split_stat(I_cw_d - I_uw_r, v_m, be_m, denom_override=denom_cw_d),
        "quaia_all_w12ge0p8": q_all_stat,
    }

    # 11. Direct source-level dust / R_V & d_W12 propagation check at interior cut (W1<16.30, W12>=0.85)
    c64_s21 = np.bincount(ip64_cw[in_s21], minlength=49152)[idx64]
    D_s21_64, _, _, _ = fit_map_ols(c64_s21, np.ones(len(idx64)), v64[idx64], becl64[idx64])
    D_res = D_s21_64 - 0.0074 * N_CMB
    u_res = D_res / np.linalg.norm(D_res)

    sel_int0 = in_m64 & (cw["w1"] < 16.30) & (cw["w12"] >= 0.85)
    w1_int0 = cw["w1"][sel_int0]
    c_int0 = cw["w12"][sel_int0]
    k_w1_int = float(np.mean((w1_int0 >= 16.28) & (w1_int0 < 16.30)) / 0.02)
    x_c_int = float(np.mean((c_int0 >= 0.85) & (c_int0 < 0.87)) / 0.02)
    c64_int0 = np.bincount(ip64_cw[sel_int0], minlength=49152)[idx64]
    D_int0, _, _, _ = fit_map_ols(c64_int0, np.ones(len(idx64)), v64[idx64], becl64[idx64])

    v_cw_gal_m = lb_to_vec(cw["l"][in_m64], cw["b"][in_m64])
    ip64_m = ip64_cw[in_m64]
    w1_m = cw["w1"][in_m64]
    c_m = cw["w12"][in_m64]
    ebv_m = cw["ebv"][in_m64]
    cos_res_m = v_cw_gal_m @ u_res

    dust_defs = [
        ("undo_full_dust", 0.1209, 0.0403, 0.0),
        ("wang19_1sig_anticorr", 0.0124, 0.0248, 0.0),
        ("wang19_1sig_corr", 0.0124, 0.0, 0.0),
        ("global_rv_plus0p30", 0.0117, 0.0039, 0.0),
        ("adversarial_rv_dipole_0p30", 0.0, 0.0, 0.30),
        ("extreme_rv_dipole_1p00", 0.0, 0.0, 1.00),
    ]
    dust_tests = []
    for name, dc1, dc12, drv in dust_defs:
        if drv == 0.0:
            w1_p = w1_m + dc1 * ebv_m
            c_p = c_m + dc12 * ebv_m
        else:
            w1_p = w1_m + (0.039 * drv * cos_res_m) * ebv_m
            c_p = c_m + (0.013 * drv * cos_res_m) * ebv_m
        sel_p = (w1_p < 16.30) & (c_p >= 0.85)
        c64_p = np.bincount(ip64_m[sel_p], minlength=49152)[idx64]
        D_p, _, _, _ = fit_map_ols(c64_p, np.ones(len(idx64)), v64[idx64], becl64[idx64])
        dust_tests.append({
            "name": name, "dc1": dc1, "dc12": dc12, "drv": drv,
            "dD_src": rlist(D_p - D_int0, 6),
        })

    # Direct source-level propagation of bright-interior d_W12 at W1<16.30, W12>=0.85
    # Subtracting d_W12.r shifts dipole from D_int0 to D_sub => induced dipole is D_int0 - D_sub ~ +x_C_int * d_W12
    d12_br = np.array(cw_minus_unwise_cal["bright_uW1lt15p5_uW12gt1"]["dw12"])
    c_cal_sub = c_m - (v_cw_gal_m @ d12_br)
    sel_cal = (w1_m < 16.30) & (c_cal_sub >= 0.85)
    c64_cal = np.bincount(ip64_m[sel_cal], minlength=49152)[idx64]
    D_cal_sub, _, _, _ = fit_map_ols(c64_cal, np.ones(len(idx64)), v64[idx64], becl64[idx64])

    dust_interior_cut = {
        "N_in": int(np.sum(sel_int0)),
        "k_w1_int": round(k_w1_int, 5),
        "x_c_int": round(x_c_int, 5),
        "D_s21_nside64": rlist(D_s21_64, 6),
        "tests": dust_tests,
        "cal_d12_src_shift": rlist(D_int0 - D_cal_sub, 6),
    }

    # 12. NEW: Comprehensive Color-Split & Photometric-Offset Audit (Reviewer Requests #1 & #2)
    color_split_audit = {}
    for key, sel, wcut in [("s21", in_s21, 16.4), ("s22", in_s22, 16.5)]:
        w1s = cw["w1"][sel]
        cs = cw["w12"][sel]
        alps = -cw["alpha_W1"][sel]
        sb = cs < 1.10
        sr = cs >= 1.10
        fR = float(np.mean(sr))
        fB = 1.0 - fR
        p080 = float(np.mean((cs >= 0.80) & (cs < 0.82)) / 0.02)
        p110 = float(np.mean((cs >= 1.09) & (cs < 1.11)) / 0.02)
        xb = float(2.5 / np.log(10.0) * np.mean(w1s[sb] >= wcut - 0.02) / 0.02)
        xr = float(2.5 / np.log(10.0) * np.mean(w1s[sr] >= wcut - 0.02) / 0.02)
        color_split_audit[f"{key}_boundary"] = {
            "N_blue": int(np.sum(sb)),
            "N_red": int(np.sum(sr)),
            "f_B": round(fB, 6),
            "f_R": round(fR, 6),
            "p_080": round(p080, 5),
            "p_110": round(p110, 5),
            "x_w1_blue": round(xb, 5),
            "x_w1_red": round(xr, 5),
            "alpha_blue": round(float(np.mean(alps[sb])), 5),
            "alpha_red": round(float(np.mean(alps[sr])), 5),
            "alpha_bnd_blue": round(float(np.mean(alps[sb & (w1s >= wcut - 0.05)])), 5),
            "alpha_bnd_red": round(float(np.mean(alps[sr & (w1s >= wcut - 0.05)])), 5),
        }

    # Unbiased color/magnitude regression of dw12 on S21 matched interior (c_avg >= 0.90, |dw12|<0.5)
    c_avg_m = 0.5 * (cw_w12_r + uw_w12)
    w1_avg_m = 0.5 * (cw_w1_r + uw_w1)
    ok_reg = (c_avg_m >= 0.90) & (np.abs(dw12) < 0.5)
    dc_r = c_avg_m[ok_reg] - 1.10
    dw_r = w1_avg_m[ok_reg] - 15.5
    v_r = v_m[ok_reg]
    be_r = be_m[ok_reg] - np.mean(be_m[ok_reg])
    X_reg = np.column_stack([np.ones(np.sum(ok_reg)), dc_r, dw_r, be_r, v_r, v_r * dc_r[:, None], v_r * dw_r[:, None]])
    XtX_r = X_reg.T @ X_reg
    b_reg = np.linalg.solve(XtX_r, X_reg.T @ dw12[ok_reg])
    res_reg = dw12[ok_reg] - X_reg @ b_reg
    s2_reg = float(np.dot(res_reg, res_reg) / (len(res_reg) - X_reg.shape[1]))
    se_reg = np.sqrt(np.diag(s2_reg * np.linalg.inv(XtX_r)))
    d0_vec = b_reg[4:7]
    dc_vec = b_reg[7:10]
    dw_vec = b_reg[10:13]
    color_split_audit["dw12_color_mag_regression"] = {
        "N": int(np.sum(ok_reg)),
        "d0_vec": rlist(d0_vec, 7), "d0_se": rlist(se_reg[4:7], 7),
        "dc_vec": rlist(dc_vec, 7), "dc_se": rlist(se_reg[7:10], 7),
        "dw_vec": rlist(dw_vec, 7), "dw_se": rlist(se_reg[10:13], 7),
    }

    # Direct source-level two-boundary re-selection on unmasked S21 (C >= 0.85)
    v_s21 = lb_to_vec(cw["l"][in_s21], cw["b"][in_s21])
    be_s21 = np.abs(cw["elat"][in_s21])
    w1_s21 = cw["w1"][in_s21]
    c_s21 = cw["w12"][in_s21]
    reselect_tests = {}
    for label, shift_arr in [
        ("unshifted_c_ge_0p85", np.zeros(len(c_s21))),
        ("minus_uniform_d12_br", v_s21 @ d12_br),
        ("minus_linear_d12_c_w1", (v_s21 @ d0_vec) + (v_s21 @ dc_vec) * (c_s21 - 1.10) + (v_s21 @ dw_vec) * (w1_s21 - 15.5)),
    ]:
        c_corr = c_s21 - shift_arr
        keep = c_corr >= 0.85
        stat = binary_split_stat((c_corr[keep] >= 1.10).astype(np.float64), v_s21[keep], be_s21[keep])
        stat["N"] = int(np.sum(keep))
        reselect_tests[label] = stat
    color_split_audit["s21_source_reselection_c085"] = reselect_tests

    # Fixed-sample paired flip before and after subtracting uniform d12_br on the 379,211 matched quasars
    c_cw_r_corr = cw_w12_r - (v_m @ d12_br)
    p_m_110 = float(np.mean((uw_w12 >= 1.08) & (uw_w12 < 1.12)) / 0.04)
    f0_m_uw = float(np.mean(I_uw_r))
    color_split_audit["matched_fixed_sample_flip_test"] = {
        "N": int(len(ic_m)),
        "f0_uw": round(f0_m_uw, 6),
        "p_uw_110": round(p_m_110, 5),
        "raw_flip_before": binary_split_stat(I_cw_r - I_uw_r, v_m, be_m, denom_override=denom_cw_d),
        "raw_flip_after_minus_d12_br": binary_split_stat((c_cw_r_corr >= 1.10).astype(np.float64) - I_uw_r, v_m, be_m, denom_override=denom_cw_d),
    }

    # Eddington scatter bias from spatially varying (CW_raw - uW_raw)^2 variance dipole
    ok_sc = (c_avg_m >= 0.90) & (np.abs(dw12) < 0.30)
    res_sc = dw12[ok_sc] - np.median(dw12[ok_sc])
    b_s2, c_s2, m_s2 = fit_src_dipole(res_sc ** 2, v_m[ok_sc], be_m[ok_sc])
    bins_c = np.linspace(0.80, 1.50, 71)
    h_c, _ = np.histogram(c_s21, bins=bins_c)
    p_c = h_c / (len(c_s21) * 0.01)
    dp_c = np.gradient(p_c, 0.01)
    color_split_audit["eddington_scatter_check"] = {
        "N_matched_sc": int(np.sum(ok_sc)),
        "mean_var": round(m_s2, 7),
        "d_var_vec": rlist(b_s2, 7),
        "d_var_se": rlist(np.sqrt(np.diag(c_s2)), 7),
        "dp_dc_080": round(float(dp_c[1]), 4),
        "dp_dc_110": round(float(dp_c[30]), 4),
    }

    # Selection-function-weighted Quaia G20.0 Blue vs Red split on joint clean footprint
    idx_jq = np.where(joint_m64)[0]
    sf_jq = sf64_icrs[idx_jq]
    v_jq_gal = v64_i2g[idx_jq]
    be_jq = becl64_i[idx_jq]
    q_u1 = q["mag_w1_vg"]
    q_u12 = q["mag_w1_vg"] - q["mag_w2_vg"]
    quaia_sf_splits = {}
    for kname, qsel in [
        ("uW12_ge_0p80", q_u12 >= 0.80),
        ("uW1_lt_16p4_uW12_ge_0p80", (q_u1 < 16.4) & (q_u12 >= 0.80)),
    ]:
        sb = qsel & (q_u12 < 1.10) & joint_m64[ip64_q_icrs]
        sr = qsel & (q_u12 >= 1.10) & joint_m64[ip64_q_icrs]
        cb = np.bincount(ip64_q_icrs[sb], minlength=49152)[idx_jq]
        cr = np.bincount(ip64_q_icrs[sr], minlength=49152)[idx_jq]
        Db, _, _, cov_b = fit_map_ols(cb, sf_jq, v_jq_gal, be_jq, include_becl=False)
        Dr, _, _, cov_r = fit_map_ols(cr, sf_jq, v_jq_gal, be_jq, include_becl=False)
        quaia_sf_splits[kname] = {
            "N_blue": int(np.sum(sb)), "N_red": int(np.sum(sr)),
            "D_blue": rlist(Db, 6), "D_red": rlist(Dr, 6),
            "dD": rlist(Dr - Db, 6), "cov_sn": rmat(cov_b + cov_r, 10),
        }
    color_split_audit["quaia_sf_weighted_splits"] = quaia_sf_splits

    # Subsample robustness of CatWISE S21 R-B color split (matched vs non-Quaia, North/South, Belt/Cap, raw)
    in_quaia_s21 = np.zeros(len(cw["w1"]), dtype=bool)
    in_quaia_s21[ic_m] = True
    sub_splits = {}
    for kname, msub, use_raw in [
        ("s21_matched_quaia", in_s21 & in_quaia_s21, False),
        ("s21_non_quaia", in_s21 & (~in_quaia_s21), False),
        ("s21_north", in_s21 & (cw["b"] > 30.0), False),
        ("s21_south", in_s21 & (cw["b"] < -30.0), False),
        ("s21_belt_30_45", in_s21 & (np.abs(cw["b"]) <= 45.0), False),
        ("s21_cap_gt45", in_s21 & (np.abs(cw["b"]) > 45.0), False),
        ("s21_bright_w1lt15p5", in_s21 & (cw["w1"] < 15.5), False),
        ("s21_faint_16p0_16p4", in_s21 & (cw["w1"] >= 16.0), False),
        ("s21_raw_undered_c085", in_s21 & ((cw["w12"] + 0.013 * 3.1 * cw["ebv"]) >= 0.85), True),
    ]:
        c_u = (cw["w12"][msub] + 0.013 * 3.1 * cw["ebv"][msub]) if use_raw else cw["w12"][msub]
        v_u = lb_to_vec(cw["l"][msub], cw["b"][msub])
        be_u = np.abs(cw["elat"][msub])
        st = binary_split_stat((c_u >= 1.10).astype(np.float64), v_u, be_u)
        st["N"] = int(np.sum(msub))
        st["f_R"] = round(float(np.mean(c_u >= 1.10)), 5)
        sub_splits[kname] = st
    color_split_audit["s21_subsample_splits"] = sub_splits

    archive = {
        "provenance": provenance,
        "gal16": gal16,
        "joint16": joint16,
        "z_hists": z_hists,
        "gp_resolution_scaling_s22": gp_res,
        "gp_fluxcut_scaling_nside64": gp_flux,
        "eb_boundary_summary": eb_summary,
        "dust_interior_cut": dust_interior_cut,
        "color_slices_s21": color_slices_s21,
        "cw_minus_unwise_cal": cw_minus_unwise_cal,
        "selection_free_color_splits": selection_free_color_splits,
        "color_split_audit": color_split_audit,
    }
    print(f"Built full sufficient-statistics archive in {time.time() - t0:.1f}s.")
    return archive


def main():
    parser = argparse.ArgumentParser(
        description="Build catwise_quaia_sufficient_stats.json.gz from public Zenodo FITS catalogues."
    )
    parser.add_argument("--data-dir", default=".", help="Directory containing (or to store) the 4 Zenodo FITS files.")
    parser.add_argument("--out", default="catwise_quaia_sufficient_stats.json.gz", help="Output gzipped JSON path.")
    parser.add_argument("--download", action="store_true", help="Download missing FITS files from Zenodo.")
    parser.add_argument("--skip-checksum", action="store_true", help="Skip SHA-256 verification.")
    args = parser.parse_args()

    archive = build_archive(args.data_dir, download=args.download, skip_checksum=args.skip_checksum)
    with gzip.open(args.out, "wt", encoding="utf-8", compresslevel=9) as f:
        json.dump(archive, f, separators=(",", ":"))
    size_kb = os.path.getsize(args.out) / 1024.0
    print(f"Wrote {args.out} ({size_kb:.1f} KB).")


if __name__ == "__main__":
    main()
