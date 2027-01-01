#!/usr/bin/env python3
"""
things_benchmark.py
===================
Real VLA 21 cm THINGS cube benchmark & SPARC rotation-curve validation using
the exact same 3D HI pipeline (hi_cube_pipeline.py) applied to our mock cubes.

Dependencies: Python 3 standard library, numpy, scipy ONLY (includes a pure-
Python FITS reader for standard 3D/4D big-endian VLA data cubes; no astropy).

Public data archives:
  - THINGS VLA natural-weighted cubes (Walter et al. 2008, AJ 136, 2563):
    https://things.www3.mpia.de/Data_files/<NAME>_NA_CUBE_THINGS.FITS
  - SPARC Table 1 & Rotmod_LTG.zip (Lelli, McGaugh & Schombert 2016, AJ 152, 157):
    https://astroweb.cwru.edu/SPARC/

Usage example:
  python3 things_benchmark.py --things-dir /path/to/things --sparc-dir /path/to/sparc \
      --out-json /path/to/things_benchmark.json
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import math
import re
import subprocess
import time
import zipfile

import numpy as np

from hi_cube_pipeline import analyze_hi_cube, pass_tier

THINGS_URL_BASE = "https://things.www3.mpia.de/Data_files/"
SPARC_URL_BASE = "https://astroweb.cwru.edu/SPARC/"

# Galaxy optical centers (J2000), distances (Mpc), and literature inclinations
# directly from Walter et al. (2008, AJ 136, 2563, Table 1) and Lelli et al. (2016, SPARC Table 1).
THINGS_SAMPLE = [
    # (name, fits_file, ra_hms, dec_dms, dist_mpc, inc_lit, sparc_name)
    ("DDO154",   "DDO154_NA_CUBE_THINGS.FITS",   "12 54 05.9", "+27 09 10", 4.04, 64.0, "DDO154"),
    ("DDO53",    "DDO53_NA_CUBE_THINGS.FITS",    "08 34 07.2", "+66 10 54", 3.60, 31.0, None),
    ("HO_I",     "HO_I_NA_CUBE_THINGS.FITS",     "09 40 32.3", "+71 10 56", 3.80, 12.0, None),
    ("HO_II",    "HO_II_NA_CUBE_THINGS.FITS",    "08 19 05.0", "+70 43 12", 3.40, 41.0, None),
    ("IC_2574",  "IC_2574_NA_CUBE_THINGS.FITS",  "10 28 27.7", "+68 24 59", 3.91, 75.0, "IC2574"),
    ("M81_DWA",  "M81_DWA_NA_CUBE_THINGS.FITS",  "08 23 56.0", "+71 01 45", 3.60, 23.0, None),
    ("M81_DWB",  "M81_DWB_NA_CUBE_THINGS.FITS",  "10 05 30.6", "+70 21 52", 5.30, 44.0, None),
    ("NGC_1569", "NGC_1569_NA_CUBE_THINGS.FITS", "04 30 49.0", "+64 50 53", 2.00, 63.0, None),
    ("NGC_2366", "NGC_2366_NA_CUBE_THINGS.FITS", "07 28 53.4", "+69 12 51", 3.27, 68.0, "NGC2366"),
    ("NGC_2976", "NGC_2976_NA_CUBE_THINGS.FITS", "09 47 15.3", "+67 55 00", 3.58, 61.0, "NGC2976"),
    ("NGC_3077", "NGC_3077_NA_CUBE_THINGS.FITS", "10 03 19.1", "+68 44 02", 3.80, 46.0, None),
    ("NGC_4214", "NGC_4214_NA_CUBE_THINGS.FITS", "12 15 39.2", "+36 19 37", 2.87, 15.0, "NGC4214"),
    ("NGC_7793", "NGC_7793_NA_CUBE_THINGS.FITS", "23 57 49.7", "-32 35 28", 3.61, 47.0, "NGC7793"),
    ("NGC_925",  "NGC_925_NA_CUBE_THINGS.FITS",  "02 27 16.5", "+33 34 44", 9.20, 66.0, None),
]


def hms_to_deg(hms: str) -> float:
    h, m, s = [float(x) for x in hms.strip().split()]
    return 15.0 * (h + m / 60.0 + s / 3600.0)


def dms_to_deg(dms: str) -> float:
    s = dms.strip()
    sgn = -1.0 if s.startswith("-") else 1.0
    parts = [abs(float(x)) for x in s.lstrip("+-").split()]
    return sgn * (parts[0] + parts[1] / 60.0 + parts[2] / 3600.0)


def read_fits_cube(fits_path: str, spatial_bin: int = 2):
    """
    Pure-Python FITS cube reader (stdlib + numpy, no astropy).
    Supports 3D/4D big-endian float32/float64 cubes with AIPS CLEAN BMAJ/BMIN
    cards and standard TAN/SIN WCS axes. Optionally bins spatially by
    `spatial_bin x spatial_bin` (preserving Jy/beam intensity).
    """
    hdr = {}
    history_lines = []
    with open(fits_path, "rb") as f:
        n_blocks = 0
        while True:
            blk = f.read(2880)
            if not blk:
                raise ValueError(f"Unexpected EOF in FITS header: {fits_path}")
            n_blocks += 1
            txt = blk.decode("ascii", "ignore")
            done = False
            for i in range(0, 2880, 80):
                card = txt[i:i + 80]
                if card.startswith("END     "):
                    done = True
                    break
                if card.startswith("HISTORY "):
                    history_lines.append(card)
                elif "=" in card[:10]:
                    k = card[:8].strip()
                    v = card[10:].split("/")[0].strip().strip("'").strip()
                    hdr[k] = v
            if done:
                break

        bitpix = int(hdr["BITPIX"])
        naxis = int(hdr["NAXIS"])
        nx = int(hdr["NAXIS1"])
        ny = int(hdr["NAXIS2"])
        nv = int(hdr["NAXIS3"])
        n4 = int(hdr.get("NAXIS4", 1))
        dtype = { -32: ">f4", -64: ">f8", 16: ">i2", 32: ">i4" }[bitpix]
        n_elem = nx * ny * nv * n4
        arr = np.fromfile(f, dtype=dtype, count=n_elem)

    bscale = float(hdr.get("BSCALE", 1.0))
    bzero = float(hdr.get("BZERO", 0.0))
    cube = arr.reshape((n4, nv, ny, nx))[0].astype(np.float32)
    if bscale != 1.0 or bzero != 0.0:
        cube = cube * bscale + bzero
    cube = np.nan_to_num(cube, nan=0.0, posinf=0.0, neginf=0.0)

    # Beam BMAJ/BMIN (degrees -> arcsec), checking both header and AIPS HISTORY
    bmaj_deg = float(hdr["BMAJ"]) if "BMAJ" in hdr else None
    bmin_deg = float(hdr["BMIN"]) if "BMIN" in hdr else None
    if bmaj_deg is None or bmin_deg is None:
        for hl in history_lines:
            m = re.search(r"BMAJ=\s*([0-9.Ee+-]+)\s+BMIN=\s*([0-9.Ee+-]+)", hl)
            if m:
                bmaj_deg = float(m.group(1))
                bmin_deg = float(m.group(2))
                break
    bmaj_arcsec = (bmaj_deg * 3600.0) if bmaj_deg else 12.0
    bmin_arcsec = (bmin_deg * 3600.0) if bmin_deg else 12.0

    # WCS coordinates (1-indexed FITS -> 0-indexed numpy)
    crval1 = float(hdr["CRVAL1"])
    crval2 = float(hdr["CRVAL2"])
    crpix1 = float(hdr["CRPIX1"]) - 1.0
    crpix2 = float(hdr["CRPIX2"]) - 1.0
    cdelt1 = float(hdr["CDELT1"])
    cdelt2 = float(hdr["CDELT2"])
    pix_arcsec = abs(cdelt2) * 3600.0

    # Velocity axis in km/s (THINGS stores m/s in CRVAL3/CDELT3)
    crval3 = float(hdr["CRVAL3"])
    crpix3 = float(hdr["CRPIX3"]) - 1.0
    cdelt3 = float(hdr["CDELT3"])
    vel = (crval3 + (np.arange(nv, dtype=np.float64) - crpix3) * cdelt3) / 1000.0
    dv = abs(cdelt3) / 1000.0
    if cdelt3 < 0:
        cube = cube[::-1]
        vel = vel[::-1]

    # Spatial binning (e.g. 2x2 from 1.5" -> 3.0"/pix, preserving Jy/beam)
    if spatial_bin > 1:
        b = spatial_bin
        ny_b = (ny // b) * b
        nx_b = (nx // b) * b
        cube = cube[:, :ny_b, :nx_b].reshape(nv, ny_b // b, b, nx_b // b, b).mean(axis=(2, 4))
        pix_arcsec *= b
        cdelt1 *= b
        cdelt2 *= b
        crpix1 = (crpix1 - 0.5 * (b - 1)) / b
        crpix2 = (crpix2 - 0.5 * (b - 1)) / b

    return {
        "cube": cube,
        "vel": vel,
        "dv": dv,
        "bmaj_arcsec": bmaj_arcsec,
        "bmin_arcsec": bmin_arcsec,
        "pix_arcsec": pix_arcsec,
        "wcs": (crval1, crval2, crpix1, crpix2, cdelt1, cdelt2),
    }


def sky_to_pixel(ra_deg: float, dec_deg: float, wcs: tuple):
    """Gnomonic TAN projection sky (RA, DEC in deg) -> 0-indexed (x, y) pixel."""
    ra0, dec0, x0, y0, dx, dy = wcs
    dra = ((ra_deg - ra0 + 180.0) % 360.0) - 180.0
    cos_d = math.cos(math.radians(dec0))
    x = x0 + (dra * cos_d) / dx
    y = y0 + (dec_deg - dec0) / dy
    return float(x), float(y)


def load_sparc_rotmod(sparc_dir: str, sparc_name: str):
    """Read published SPARC rotation curve (Rad [kpc], Vobs [km/s], errV [km/s])."""
    zip_path = os.path.join(sparc_dir, "Rotmod_LTG.zip")
    if not os.path.exists(zip_path) or sparc_name is None:
        return None
    target = f"{sparc_name}_rotmod.dat"
    with zipfile.ZipFile(zip_path, "r") as zf:
        if target not in zf.namelist():
            return None
        lines = zf.read(target).decode("utf-8", "ignore").splitlines()
    r_l, v_l, e_l = [], [], []
    for ln in lines:
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        parts = ln.split()
        r_l.append(float(parts[0]))
        v_l.append(float(parts[1]))
        e_l.append(float(parts[2]))
    return np.array(r_l), np.array(v_l), np.array(e_l)


def parse_sparc_dwarfs(sparc_dir: str):
    """Parse SPARC_Lelli2016c.mrt for dwarf galaxies (V_f <= 120 km/s or T >= 7)."""
    mrt_path = os.path.join(sparc_dir, "SPARC_Lelli2016c.mrt")
    if not os.path.exists(mrt_path):
        return [], None
    sha = hashlib.sha256(open(mrt_path, "rb").read()).hexdigest()
    rows = []
    started = False
    with open(mrt_path, "r") as f:
        for ln in f:
            if ln.startswith("-----"):
                started = True
                continue
            if not started or not ln.strip():
                continue
            parts = ln.split()
            if len(parts) < 18:
                continue
            try:
                name = parts[0]
                htype = int(parts[1])
                mhi = float(parts[13]) * 1e9  # 10^9 Msun -> Msun
                rhi = float(parts[14])        # kpc
                vf = float(parts[15])         # km/s
                qflag = int(parts[17])
            except ValueError:
                continue
            if (vf > 0 and vf <= 120.0) or (vf == 0 and htype >= 7):
                rows.append([name, qflag, mhi, rhi, vf])
    return rows, sha


def benchmark_one_things(entry, things_dir: str, sparc_dir: str, download: bool):
    name, fname, ra_s, dec_s, dist_mpc, inc_lit, sparc_name = entry
    fpath = os.path.join(things_dir, fname)
    if not os.path.exists(fpath):
        if download:
            os.makedirs(things_dir, exist_ok=True)
            subprocess.check_call(["curl", "-sSL", "--retry", "3", "-C", "-", THINGS_URL_BASE + fname, "-o", fpath])
        else:
            raise FileNotFoundError(f"Missing THINGS FITS cube: {fpath}")

    t0 = time.time()
    fits = read_fits_cube(fpath, spatial_bin=2)
    xc, yc = sky_to_pixel(hms_to_deg(ra_s), dms_to_deg(dec_s), fits["wcs"])

    # Run blind pipeline (same opt_blind mode as mocks!)
    res_bl = analyze_hi_cube(
        fits["cube"], fits["vel"], fits["dv"],
        fits["bmaj_arcsec"], fits["bmin_arcsec"], fits["pix_arcsec"], dist_mpc,
        center_xy=(xc, yc), fixed_inc_deg=None, fit_center=False, maxiter_3d=35
    )
    # Also run at published inclination for direct apples-to-apples SPARC RC validation
    res_inc = analyze_hi_cube(
        fits["cube"], fits["vel"], fits["dv"],
        fits["bmaj_arcsec"], fits["bmin_arcsec"], fits["pix_arcsec"], dist_mpc,
        center_xy=(xc, yc), fixed_inc_deg=inc_lit, fit_center=False, maxiter_3d=35
    )

    sparc_cmp = None
    sp = load_sparc_rotmod(sparc_dir, sparc_name)
    if sp is not None and res_bl.get("resolved") and res_inc.get("resolved"):
        r_sp, v_sp, _ = sp
        # Evaluate over overlapping radial range where SPARC has Vobs > 5 km/s
        r_lo = max(float(res_inc["r_mid"][0]), float(res_inc["b_fwhm_kpc"]))
        r_hi = min(float(res_inc["r_mid"][-1]), float(res_bl["r_mid"][-1]))
        ov = (r_sp >= r_lo) & (r_sp <= r_hi) & (v_sp > 5.0)
        if np.sum(ov) >= 3:
            v_ours_inc = np.interp(r_sp[ov], res_inc["r_mid"], res_inc["v_rc_adc"])
            v_ours_bl = np.interp(r_sp[ov], res_bl["r_mid"], res_bl["v_rc_adc"])
            err_inc = float(np.median(np.abs(v_ours_inc - v_sp[ov]) / v_sp[ov]))
            rms_inc = float(math.sqrt(np.mean((v_ours_inc - v_sp[ov]) ** 2)))
            err_bl = float(np.median(np.abs(v_ours_bl - v_sp[ov]) / v_sp[ov]))
            sparc_cmp = {"n": int(np.sum(ov)), "err_inc": round(err_inc, 4), "rms_inc": round(rms_inc, 3), "err_bl": round(err_bl, 4)}

    rec = {
        "name": name,
        "dist_mpc": dist_mpc,
        "inc_lit": inc_lit,
        "nb": round(float(res_bl["n_beams"]), 3),
        "nr": int(res_bl["n_rings"]),
        "inc": round(float(res_bl["inc_kin"]), 3),
        "vmax_bl": round(float(res_bl["v_max_adc"]), 3),
        "vmax_inc": round(float(res_inc["v_max_adc"]), 3) if res_inc.get("resolved") else None,
        "sig": round(float(res_bl["sigma_los"]), 3),
        "s3d": round(float(res_bl["sigma_3d"]), 3),
        "vos": round(float(res_bl["v_over_sig"]), 3),
        "ak": round(float(res_bl["a_kin"]), 4),
        "am": round(float(res_bl["a_morph"]), 4),
        "an": round(float(res_bl["a_ncm_rel"]), 4) if res_bl.get("a_ncm_rel") is not None else None,
        "rf": round(float(res_bl["res_frac"]), 4),
        "m_hi_obs": round(float(res_bl["m_hi_obs"]), 1),
        "r_hi_kpc": round(float(res_bl["r_hi_kpc"]), 3),
        "t1": pass_tier(res_bl, "T1_Standard"),
        "t2": pass_tier(res_bl, "T2_Strict"),
        "t3": pass_tier(res_bl, "T3_Gold"),
        "sparc": sparc_cmp,
    }
    sp_str = f" | SPARC err_inc={100*sparc_cmp['err_inc']:.1f}% (RMS {sparc_cmp['rms_inc']:.1f} km/s, bl={100*sparc_cmp['err_bl']:.1f}%)" if sparc_cmp else ""
    print(f"[THINGS] {name:8s} ({time.time()-t0:4.1f}s): nb={rec['nb']:4.1f}, i={rec['inc']:4.1f}(lit {inc_lit:2.0f}), "
          f"sig={rec['sig']:5.2f}, V/s={rec['vos']:4.2f}, Ak={rec['ak']:.3f}, Am={rec['am']:.3f}, rf={rec['rf']:.3f}, "
          f"T1/2/3={int(rec['t1'])}/{int(rec['t2'])}/{int(rec['t3'])}{sp_str}", flush=True)
    return rec


def main():
    ap = argparse.ArgumentParser(description="Benchmark 3D HI pipeline on real VLA THINGS cubes & SPARC.")
    ap.add_argument("--things-dir", required=True, help="Directory holding THINGS *_NA_CUBE_THINGS.FITS files.")
    ap.add_argument("--sparc-dir", required=True, help="Directory holding SPARC_Lelli2016c.mrt and Rotmod_LTG.zip.")
    ap.add_argument("--out-json", required=True, help="Output JSON path.")
    ap.add_argument("--galaxies", nargs="+", default=None, help="Subset of THINGS galaxy names to run.")
    ap.add_argument("--download", action="store_true", help="Download missing THINGS/SPARC files.")
    ap.add_argument("--workers", type=int, default=4, help="Parallel worker processes.")
    args = ap.parse_args()

    if args.download:
        os.makedirs(args.sparc_dir, exist_ok=True)
        for fn in ["SPARC_Lelli2016c.mrt", "Rotmod_LTG.zip"]:
            dst = os.path.join(args.sparc_dir, fn)
            if not os.path.exists(dst):
                subprocess.check_call(["curl", "-sSL", SPARC_URL_BASE + fn, "-o", dst])

    sample = THINGS_SAMPLE if args.galaxies is None else [e for e in THINGS_SAMPLE if e[0] in set(args.galaxies)]
    t0 = time.time()
    if args.workers > 1 and len(sample) > 1:
        with ProcessPoolExecutor(max_workers=min(args.workers, len(sample))) as ex:
            rows = list(ex.map(benchmark_one_things, sample, [args.things_dir]*len(sample), [args.sparc_dir]*len(sample), [args.download]*len(sample)))
    else:
        rows = [benchmark_one_things(e, args.things_dir, args.sparc_dir, args.download) for e in sample]

    sparc_dw, sparc_sha = parse_sparc_dwarfs(args.sparc_dir)
    ddo_path = os.path.join(args.things_dir, "DDO154_NA_CUBE_THINGS.FITS")
    ddo_sha = hashlib.sha256(open(ddo_path, "rb").read()).hexdigest() if os.path.exists(ddo_path) else None

    out = {
        "things": rows,
        "sparc_dw": sparc_dw,
        "sparc_mrt_sha256": sparc_sha,
        "things_ddo154_fits_sha256": ddo_sha,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    with open(args.out_json, "w") as f:
        json.dump(out, f, indent=2)
    n1 = sum(1 for r in rows if r["t1"])
    n2 = sum(1 for r in rows if r["t2"])
    n3 = sum(1 for r in rows if r["t3"])
    print(f"\nTHINGS benchmark complete in {time.time()-t0:.1f}s: T1={n1}/{len(rows)}, T2={n2}/{len(rows)}, T3={n3}/{len(rows)}. Saved {args.out_json}", flush=True)


if __name__ == "__main__":
    main()
