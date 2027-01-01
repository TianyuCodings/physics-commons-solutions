#!/usr/bin/env python3
"""
Reproducible data-construction pipeline for Physics Commons problem PC-008594:
Massive-black-hole occupation in nearby irregular (dIrr) and blue compact dwarf (BCD)
galaxies with stellar masses 1e7 <= M_* / M_sun <= 3e8.

Uses ONLY Python 3 standard library + numpy + scipy (no astropy/astroquery needed).
Directly queries live public archives and catalogs:
  1. 50 Mpc Galaxy Catalog (50MGC; Ohlson et al. 2024):
       https://raw.githubusercontent.com/davidohlson/50MGC/master/data/catalog.fits
  2. Chandra Source Catalog Release 2.2 (CSC 2.2) TAP service:
       https://cda.cfa.harvard.edu/csc22tap/sync
       - ivoa.ObsCore (all 10,886 ACIS stack footprints & s_region polygons)
       - csc22.detect_stack (detect_stack_id -> constituent obsid mapping)
       - csc22.master_source (compact ACIS point sources in galaxy & outer field annuli)
  3. Chandra Data Archive (CXC) TAP service:
       https://cda.cfa.harvard.edu/cxctap/sync
       - cxc.observation LEFT OUTER JOIN cxc.proposal (chronological targeting/serendipitous flags)

Outputs the complete JSON dataset embedded in verify.py, fits the field-annulus
marked-Poisson completeness calibration (Kim et al. 2007 CXB), and optionally verifies
exact record-by-record agreement against verify.py (--verify-against verify.py).

Usage:
  python3 build_sample.py --out sample_data.json
  python3 build_sample.py --out sample_data.json --cache-dir /tmp/pc008594_cache
  python3 build_sample.py --verify-against verify.py
"""

import argparse
import json
import math
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import numpy as np
from scipy.optimize import minimize

# ============================================================================
# 1. PUBLIC ENDPOINTS, PHYSICAL CONSTANTS, AND LITERATURE TABLES
# ============================================================================
URL_50MGC_FITS = "https://raw.githubusercontent.com/davidohlson/50MGC/master/data/catalog.fits"
URL_CSC22_TAP  = "https://cda.cfa.harvard.edu/csc22tap/sync"
URL_CXC_TAP    = "https://cda.cfa.harvard.edu/cxctap/sync"

VOTABLE_NS = "{http://www.ivoa.net/xml/VOTable/v1.2}"

# Power-law flux band conversions (int_{E1}^{E2} E^{1-Gamma} dE):
#   Gamma = 1.8 for CSC 2.2 point sources (h: 2-7 keV -> 2-10 keV; b: 0.5-7 keV -> 2-10 keV)
CONV_H_TO_210 = (10.0**0.2 - 2.0**0.2) / (7.0**0.2 - 2.0**0.2)     # 1.333624
CONV_B_TO_210 = (10.0**0.2 - 2.0**0.2) / (7.0**0.2 - 0.5**0.2)     # 0.720718
#   Gamma = 1.4 for Kim et al. (2007) CXB (2-8 keV -> 2-10 keV)
CONV_CXB_28_TO_210 = (10.0**0.6 - 2.0**0.6) / (8.0**0.6 - 2.0**0.6) # 1.246411

# Fiducial CSC 2.2 ACIS completeness parameters (re-fitted and verified below by MLE):
F50_A_FID   = -13.592
F50_BT_FID  = -0.767
F50_CTH_FID = 0.0846
F50_DYR_FID = 0.155
W_COMP_FID  = 0.174
ETA_ANN_FID = 0.892

# Chronological targeting bias proposal classification (audited from cxc.proposal):
# Bit 1 (PRE_SELECTED_TITLE_PROPOSALS): Proposals whose earliest on-axis (theta < 1.5')
#   coverage targeted pre-selected AGN/IMBH/ULX/HeII-nebula/lensed-quasar candidates
#   (explicitly indicated in CXC proposal titles and abstracts).
PRE_SELECTED_TITLE_PROPOSALS = {
    "01700068",  # LOW-LUMINOSITY ACTIVE GALACTIC NUCLEI IN NEARBY GALAXIES (NGC 4395)
    "02600539",  # PROBING THE NATURE OF SUPER-LUMINOUS X-RAY SOURCES IN NEARBY GALAXIES (NGC 5204)
    "07620651",  # A Complete Sample of ULX Host Galaxies (NGC 3274, NGC 4509, UGC 06850)
    "08700652",  # Demographics of black holes in the local Universe (UGC 09912)
    "11400012",  # Chandra follow-up of X-ray sources in interacting galaxies (PGC 049221)
    "11700503",  # Is there an AGN in the Blue Compact Dwarf Galaxy Mrk 996? (PGC 005441)
    "19620343",  # X-ray Ionized Nebulae in Nearby Dwarf Galaxies (HeII nebulae: 4 dIrr/BCDs)
    "19700788",  # A Chandra Survey of Nearby Optical AGN Candidates in Dwarf Galaxies (PGC 038855)
    "21700004",  # Confiming the nature of IMBHs selected from the SIBLING survey (2 dIrr/BCDs)
    "22700210",  # Quantifying the Rate of Nearby Dual AGN (UGC 01958)
    "22700333",  # A CHANDRA LOOK AT VARIABILITY-SELECTED LOW-MASS AGN CANDIDATES (PGC 1857972)
    "23700533",  # Chandra Observations of New Quadruply Lensed Quasars (PGC 3105872)
    "24620363",  # Investigating an extreme ULX detected in eRASS1 (ESO 364-029)
}

# Bit 8 (PRE_SELECTED_ABSTRACT_PROPOSALS): Additional ACTIVE GALAXIES AND QUASARS proposals
#   with generic titles whose full CXC abstracts state optical/binary/radio candidate pre-selection.
#   Used to construct the stricter Abstract-Vetted Unbiased subsample (N=142; also excluded by
#   No-AGN-Category N=139 which drops all Bit 2 proposals).
PRE_SELECTED_ABSTRACT_PROPOSALS = {
    "13700563",  # Probing the Early Evolution... ("first radio-selected sample of star-forming BCDs"; UGC 09560)
    "16700335",  # MERGER-TRIGGERED NUCLEAR ACTIVITY... ("seven sub-kpc binary AGN candidates"; PGC 028251, PGC 032346)
    "18700075",  # Searching for IMBHs in XMPs ("optical spectra indicate possible active BH"; PGC 027864 + 4 XMPs)
    "23700654",  # Searching for SMBHs in Dwarf Galaxies ("follow up on three dwarf galaxies that may host an accreting BH"; IC 0549)
}

# Direct Local Volume literature SFR (log10 M_sun/yr) and 12+log(O/H) overrides:
#   Geda et al. (2024, ApJ 965, 67, Tables 1 & 2)
#   Latimer et al. (2019, ApJ 884, 78, Table 5) [BCD SFRs]
#   Direct-Te BCD metallicities: James et al. (2009, MNRAS 398, 2) [Mrk 996],
#     Guseva et al. (2001, A&A 378, 756) [SBS 0940+544],
#     Kehrig et al. (2008, A&A 477, 813) [II Zw 70]
#   Thygesen et al. (2023, MNRAS 519, 5848, Table 1)
LIT_OVERRIDES = {
    # objname: (lit_logSFR, lit_oh, reference)
    "NGC1705":  (-1.20,  7.96, "Geda+24 Tables 1-2"),
    "NGC2915":  (-1.51,  8.15, "Geda+24 Tables 1-2"),
    "NGC3274":  (None,   8.33, "Geda+24 Table 1"),
    "NGC3738":  (-1.45,  8.04, "Geda+24 Tables 1-2"),
    "NGC4214":  (-0.93,  8.38, "Geda+24 Tables 1-2"),
    "NGC4395":  (None,   8.26, "Geda+24 Table 1"),
    "PGC005441": (-0.824, 8.00, "Latimer+19 Table 5 (Mrk 996 SFR=0.15); James+09 (O/H=8.0)"),
    "PGC027886": (-1.523, 7.46, "Latimer+19 Table 5 (SBS 0940+544 SFR=0.03); Guseva+01 (O/H=7.46)"),
    "PGC031259": (-0.921, 7.80, "Thygesen+23 Table 1 & Sec. 4.1 (Mrk 1434 SFR=0.12, O/H=7.8)"),
    "SDSSJ121326.02+543631.6": (-2.20, None, "Thygesen+23 Table 1 (logSFR=-2.2)"),
    "UGC04459": (-2.49,  7.82, "Geda+24 Tables 1-2"),
    "UGC05139": (-2.37,  8.00, "Geda+24 Tables 1-2 (Holmberg I)"),
    "UGC05340": (-1.44,  7.20, "Geda+24 Tables 1-2 (DDO 68)"),
    "UGC08201": (-1.95,  7.80, "Geda+24 Tables 1-2"),
    "UGC09560": (-0.569, 7.80, "Latimer+19 Table 5 (II Zw 70 SFR=0.27); Kehrig+08 (O/H~7.8)"),
}

# Galaxies used for the 12-object (g-i) -> log(sSFR) Local Volume calibration
# (excludes SDSSJ121326 at D=38.3 Mpc from Thygesen+23 Table 1, and
#  NGC3274/NGC4395 which lack FUV SFRs in Geda+24 Table 2):
COLOR_CAL_NAMES = [
    "NGC1705", "NGC2915", "NGC3738", "NGC4214", "PGC005441", "PGC027886",
    "PGC031259", "UGC04459", "UGC05139", "UGC05340", "UGC08201", "UGC09560",
]

# ============================================================================
# 2. STDLIB FITS BINARY-TABLE PARSER & IVOA TAP CLIENT
# ============================================================================
def read_fits_bintable(path):
    """Parse the first FITS BINTABLE extension using only Python stdlib + numpy."""
    with open(path, "rb") as f:
        # Advance past primary HDU header
        while True:
            hdr = f.read(2880).decode("ascii", errors="ignore")
            if any(hdr[i:i + 8] == "END     " for i in range(0, 2880, 80)):
                break
        # Read BINTABLE header cards
        cards = []
        while True:
            blk = f.read(2880).decode("ascii", errors="ignore")
            done = False
            for i in range(0, 2880, 80):
                c = blk[i:i + 80]
                cards.append(c)
                if c.startswith("END     "):
                    done = True
                    break
            if done:
                break
        kv = {}
        for c in cards:
            if "=" in c[:10]:
                k, v = c.split("=", 1)
                kv[k.strip()] = v.split("/")[0].strip().strip("'").strip()
        naxis1 = int(kv["NAXIS1"])
        naxis2 = int(kv["NAXIS2"])
        tfields = int(kv["TFIELDS"])
        type_map = {"B": "u1", "I": ">i2", "J": ">i4", "K": ">i8", "E": ">f4", "D": ">f8"}
        dt_fields = []
        for i in range(1, tfields + 1):
            name = kv[f"TTYPE{i}"]
            form = kv[f"TFORM{i}"]
            code = form[-1]
            rep = int(form[:-1]) if len(form) > 1 else 1
            if code in ("A", "L"):
                dt_fields.append((name, f"S{rep}"))
            elif code in type_map:
                dt_fields.append((name, type_map[code] if rep == 1 else f"({rep},){type_map[code]}"))
            else:
                raise ValueError(f"Unsupported FITS TFORM '{form}' for column '{name}'")
        raw = f.read(naxis1 * naxis2)
    dt = np.dtype(dt_fields)
    if dt.itemsize != naxis1:
        raise ValueError(f"FITS row size mismatch: {dt.itemsize} != {naxis1}")
    return np.frombuffer(raw, dtype=dt, count=naxis2)


def download_file(url, dest_path, use_cache=True):
    """Download URL to dest_path if not already cached."""
    if use_cache and dest_path and os.path.exists(dest_path) and os.path.getsize(dest_path) > 0:
        return dest_path
    req = urllib.request.Request(url, headers={"User-Agent": "PC-008594-build_sample/1.0"})
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = resp.read()
    os.makedirs(os.path.dirname(os.path.abspath(dest_path)), exist_ok=True)
    with open(dest_path, "wb") as f:
        f.write(data)
    return dest_path


def tap_query_votable(url, sql, timeout=180, retries=3):
    """Execute an ADQL synchronous TAP query and return raw VOTABLE XML bytes."""
    payload = urllib.parse.urlencode({
        "REQUEST": "doQuery",
        "LANG": "ADQL",
        "QUERY": sql,
    }).encode("utf-8")
    last_err = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=payload, headers={"User-Agent": "PC-008594-build_sample/1.0"})
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as e:
            last_err = e
            if attempt + 1 < retries:
                time.sleep(2.0 * (attempt + 1))
    raise RuntimeError(f"TAP query failed after {retries} attempts: {last_err}\nSQL: {sql[:300]}")


def parse_votable_rows(raw_xml):
    """Parse small/medium VOTABLE XML bytes into (field_names, rows)."""
    root = ET.fromstring(raw_xml)
    fields = [f.attrib["name"] for f in root.iter(VOTABLE_NS + "FIELD")]
    rows = []
    for tr in root.iter(VOTABLE_NS + "TR"):
        rows.append([td.text or "" for td in tr.findall(VOTABLE_NS + "TD")])
    return fields, rows


# ============================================================================
# 3. SPHERICAL GEOMETRY & TANGENT-PLANE POINT-IN-POLYGON MATCHING
# ============================================================================
def ang_sep_arcsec(ra1, dec1, ra2, dec2):
    """Great-circle angular separation in arcseconds."""
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    cos_sep = math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(r1 - r2)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos_sep)))) * 3600.0


def point_in_polygon_gnomonic(ra0, dec0, poly_ra, poly_dec):
    """
    Test whether sky position (ra0, dec0) [deg] lies inside spherical polygon
    (poly_ra, poly_dec) [deg] via gnomonic tangent-plane projection centered at (ra0, dec0)
    and even-odd ray-casting for the origin (0, 0).
    """
    r0 = math.radians(ra0)
    d0 = math.radians(dec0)
    sd0, cd0 = math.sin(d0), math.cos(d0)
    pr = np.radians(poly_ra)
    pd = np.radians(poly_dec)
    dra = (pr - r0 + math.pi) % (2.0 * math.pi) - math.pi
    cd = np.cos(pd)
    sd = np.sin(pd)
    denom = sd0 * sd + cd0 * cd * np.cos(dra)
    if np.any(denom <= 0.0):
        return False
    x = cd * np.sin(dra) / denom
    y = (cd0 * sd - sd0 * cd * np.cos(dra)) / denom
    inside = False
    n = len(x)
    j = n - 1
    for i in range(n):
        yi, yj = y[i], y[j]
        if (yi > 0.0) != (yj > 0.0):
            if 0.0 < x[i] + (0.0 - yi) * (x[j] - x[i]) / (yj - yi):
                inside = not inside
        j = i
    return inside


def parse_stc_polygons(s_region):
    """Extract all (ra_array, dec_array) polygons from an IVOA STC-S s_region string."""
    polys = []
    pat = r"Polygon(?:\s+ICRS(?:\s+TOPOCENTER)?)?\s+([0-9eE.+\-\s]+)"
    for pm in re.finditer(pat, s_region):
        nums = [float(x) for x in pm.group(1).split()]
        if len(nums) >= 6:
            polys.append((np.array(nums[0::2]), np.array(nums[1::2])))
    return polys


# ============================================================================
# 4. FIELD-ANNULUS MARKED-POISSON COMPLETENESS MLE
# ============================================================================
def cxb_dNdlogS210(logS210):
    """Kim et al. (2007, ApJ 659, 29, Table 4) ChaMP+CDFs 2-8 keV CXB -> 2-10 keV."""
    S210 = 10.0**(logS210 + 15.0)
    S28 = S210 / CONV_CXB_28_TO_210
    K, g1, g2, Sb = 1258.0, 1.58, 2.59, 14.4
    dNdS28 = np.where(S28 < Sb, K * (S28**(-g1)), K * (Sb**(g2 - g1)) * (S28**(-g2)))
    return (dNdS28 / CONV_CXB_28_TO_210) * S210 * math.log(10.0)


def fit_field_annulus_mle(field_annuli):
    """Fit logistic CSC 2.2 completeness (a, bt, cth, dyr, w, eta_ann) by marked-Poisson MLE."""
    s_grid = np.linspace(-16.5, -10.5, 601)
    ds = s_grid[1] - s_grid[0]
    dN_grid = cxb_dNdlogS210(s_grid)
    t_arr = np.array([math.log10(r[0]) for r in field_annuli])
    th_arr = np.array([r[1] for r in field_annuli])
    yr_arr = np.array([(r[2] - 2010.0) / 10.0 for r in field_annuli])
    ar_arr = np.array([r[3] for r in field_annuli])
    src_idx, src_lf = [], []
    for i, r in enumerate(field_annuli):
        for lf in r[4]:
            src_idx.append(i)
            src_lf.append(lf)
    src_idx = np.array(src_idx)
    src_lf = np.array(src_lf)
    dN_src = cxb_dNdlogS210(src_lf)

    def neg_ll(params):
        a, bt, cth, dyr, w, eta = params
        if w < 0.03 or w > 1.0 or eta < 0.2 or eta > 2.0:
            return 1e12
        lf50 = a + bt * t_arr + cth * th_arr + dyr * yr_arr
        comp_grid = 1.0 / (1.0 + np.exp(-np.clip((s_grid[None, :] - lf50[:, None]) / w, -40.0, 40.0)))
        lam_tot = eta * float(np.sum(ar_arr[:, None] * comp_grid * dN_grid[None, :]) * ds)
        comp_src = 1.0 / (1.0 + np.exp(-np.clip((src_lf - lf50[src_idx]) / w, -40.0, 40.0)))
        return -(float(np.sum(np.log(np.maximum(1e-300, eta * dN_src * comp_src)))) - lam_tot)

    init = np.array([F50_A_FID, F50_BT_FID, F50_CTH_FID, F50_DYR_FID, W_COMP_FID, ETA_ANN_FID])
    res1 = minimize(neg_ll, init, method="Nelder-Mead", options={"maxiter": 8000})
    res2 = minimize(neg_ll, res1.x, method="BFGS")
    return res2.x


# ============================================================================
# 5. MAIN END-TO-END LIVE PIPELINE
# ============================================================================
def build_dataset(cache_dir, use_cache=True):
    t0 = time.time()
    os.makedirs(cache_dir, exist_ok=True)

    # --- STEP 1: 50MGC download & mass selection ---
    print("[Step 1] Loading 50MGC catalog.fits (Ohlson et al. 2024)...")
    fits_path = os.path.join(cache_dir, "50MGC_catalog.fits")
    download_file(URL_50MGC_FITS, fits_path, use_cache=use_cache)
    cat = read_fits_bintable(fits_path)
    lm = cat["logmass"]
    mask_mass = np.isfinite(lm) & (lm >= 7.0) & (lm <= math.log10(3e8))
    sub = cat[mask_mass]
    print(f"  50MGC total = {len(cat)}, mass-selected [1e7, 3e8] M_sun = {len(sub)}")
    assert len(cat) == 15424 and len(sub) == 4400

    # --- STEP 2: CSC 2.2 ivoa.ObsCore ACIS stack footprints ---
    print("[Step 2] Querying CSC 2.2 ivoa.ObsCore for all ACIS stack footprints...")
    obscore_xml = os.path.join(cache_dir, "csc22_acis_obscore.xml")
    if not (use_cache and os.path.exists(obscore_xml) and os.path.getsize(obscore_xml) > 1_000_000):
        sql_obscore = (
            "SELECT obs_id, s_ra, s_dec, s_fov, s_region "
            "FROM ivoa.ObsCore WHERE instrument_name = 'ACIS'"
        )
        raw_obs = tap_query_votable(URL_CSC22_TAP, sql_obscore, timeout=240)
        with open(obscore_xml, "wb") as f:
            f.write(raw_obs)
    stacks = []
    for _, elem in ET.iterparse(obscore_xml, events=("end",)):
        if elem.tag == VOTABLE_NS + "TR":
            tds = [td.text or "" for td in elem.findall(VOTABLE_NS + "TD")]
            polys = parse_stc_polygons(tds[4])
            stacks.append((tds[0], float(tds[1]), float(tds[2]), polys))
            elem.clear()
    print(f"  Parsed {len(stacks)} ACIS stack footprints ({time.time() - t0:.1f}s)")
    assert len(stacks) == 10886

    # --- STEP 3: Tangent-plane ray-casting point-in-polygon match ---
    print("[Step 3] Running tangent-plane point-in-polygon matching on 4,400 dwarfs...")
    s_ra = np.radians([s[1] for s in stacks])
    s_dec = np.radians([s[2] for s in stacks])
    sx = np.cos(s_dec) * np.cos(s_ra)
    sy = np.cos(s_dec) * np.sin(s_ra)
    sz = np.sin(s_dec)
    cos_cut = math.cos(math.radians(1.5))

    matched_all = {}
    for row in sub:
        ra = float(row["ra"])
        dec = float(row["dec"])
        rr, dd = math.radians(ra), math.radians(dec)
        gx, gy, gz = math.cos(dd) * math.cos(rr), math.cos(dd) * math.sin(rr), math.sin(dd)
        cands = np.where(sx * gx + sy * gy + sz * gz >= cos_cut)[0]
        hits = []
        for ci in cands:
            for pra, pdec in stacks[ci][3]:
                if point_in_polygon_gnomonic(ra, dec, pra, pdec):
                    hits.append(stacks[ci][0])
                    break
        if hits:
            nm = row["objname"].decode("ascii").strip()
            matched_all[nm] = {
                "objname": nm,
                "ra": ra,
                "dec": dec,
                "logmass": float(row["logmass"]),
                "bestdist": float(row["bestdist"]),
                "d25": float(row["d25"]) if np.isfinite(row["d25"]) and float(row["d25"]) > 0 else None,
                "t_type": float(row["t_type"]) if np.isfinite(row["t_type"]) else None,
                "best_type": row["best_type"].decode("ascii").strip(),
                "gi_color": float(row["gi_color"]) if np.isfinite(row["gi_color"]) else None,
                "chandra_obs_50mgc": int(row["chandra_observation"]),
                "stacks": sorted(hits),
            }

    n_50mgc_ch = int(np.sum(sub["chandra_observation"] == 1))
    n_rec_ch = sum(1 for g in matched_all.values() if g["chandra_obs_50mgc"] == 1)
    n_lt2 = sum(1 for g in matched_all.values() if g["bestdist"] < 2.0)
    n_gt50 = sum(1 for g in matched_all.values() if g["bestdist"] > 50.0)
    matched_428 = {k: v for k, v in matched_all.items() if 2.0 <= v["bestdist"] <= 50.0}
    print(f"  ACIS-covered dwarfs (all D): {len(matched_all)} (recovers {n_rec_ch}/{n_50mgc_ch} = {100.0*n_rec_ch/n_50mgc_ch:.1f}% of 50MGC flag)")
    print(f"  Removed by 2 <= D <= 50 Mpc: {n_lt2} with D<2 Mpc (NGC0292, IC1613), {n_gt50} with D>50 Mpc -> N = {len(matched_428)}")
    assert len(matched_all) == 437 and len(matched_428) == 428 and n_lt2 == 2 and n_gt50 == 7

    # Also retain the 4 D>50 Mpc late-type (T>=9 or T<=0) fields for outer sky-annulus CXB calibration
    annulus_extra = {
        k: v for k, v in matched_all.items()
        if k not in matched_428
        and v["best_type"] == "late"
        and v["t_type"] is not None
        and (v["t_type"] >= 9.0 or v["t_type"] <= 0.0)
        and v["bestdist"] > 2.0
    }
    work_gals = dict(matched_428)
    work_gals.update(annulus_extra)

    # --- STEP 4: csc22.detect_stack -> cxc.observation + cxc.proposal ---
    print("[Step 4] Mapping CSC 2.2 detect stacks to CXC observations and proposals...")
    all_stacks = sorted({s for g in work_gals.values() for s in g["stacks"]})
    stack_obs = {}
    for i in range(0, len(all_stacks), 100):
        chunk = all_stacks[i:i + 100]
        in_str = ",".join(f"'{s}'" for s in chunk)
        sql = f"SELECT detect_stack_id, obsid, obi FROM csc22.detect_stack WHERE detect_stack_id IN ({in_str})"
        _, rows = parse_votable_rows(tap_query_votable(URL_CSC22_TAP, sql))
        for sid, oid, _ in rows:
            stack_obs.setdefault(sid, set()).add(int(oid))
    all_obsids = sorted({o for s in stack_obs.values() for o in s})
    obs_meta = {}
    for i in range(0, len(all_obsids), 200):
        chunk = all_obsids[i:i + 200]
        in_str = ",".join(str(o) for o in chunk)
        sql = (
            "SELECT o.obsid, o.target_name, o.ra, o.dec, o.instrument, o.grating, "
            "o.proposal_number, o.start_date, o.exposure_time, "
            "p.category, p.title "
            "FROM cxc.observation o "
            "LEFT OUTER JOIN cxc.proposal p ON o.proposal_number = p.number "
            f"WHERE o.obsid IN ({in_str})"
        )
        fields, rows = parse_votable_rows(tap_query_votable(URL_CXC_TAP, sql))
        for r in rows:
            d = dict(zip(fields, r))
            obs_meta[int(d["obsid"])] = d
    print(f"  Mapped {len(stack_obs)} stacks -> {len(obs_meta)} unique ACIS ObsIDs ({time.time() - t0:.1f}s)")

    # --- STEP 5: csc22.master_source extraction around all galaxies & outer annuli ---
    print("[Step 5] Querying csc22.master_source for compact ACIS point sources...")
    g_names = sorted(work_gals.keys())
    master_srcs = {}
    batch_size = 30
    for i in range(0, len(g_names), batch_size):
        chunk = g_names[i:i + batch_size]
        conds = []
        for nm in chunk:
            g = work_gals[nm]
            r25_as = (g["d25"] * 30.0) if g["d25"] is not None else 15.0
            rad_deg = max(r25_as + 5.0, 160.0) / 3600.0
            ra, dec = g["ra"], g["dec"]
            dra = rad_deg / max(0.05, math.cos(math.radians(dec)))
            dec_lo, dec_hi = max(-90.0, dec - rad_deg), min(90.0, dec + rad_deg)
            if ra - dra < 0.0:
                conds.append(f"((ra >= {ra - dra + 360.0:.6f} OR ra <= {ra + dra:.6f}) AND dec BETWEEN {dec_lo:.6f} AND {dec_hi:.6f})")
            elif ra + dra >= 360.0:
                conds.append(f"((ra >= {ra - dra:.6f} OR ra <= {ra + dra - 360.0:.6f}) AND dec BETWEEN {dec_lo:.6f} AND {dec_hi:.6f})")
            else:
                conds.append(f"(ra BETWEEN {ra - dra:.6f} AND {ra + dra:.6f} AND dec BETWEEN {dec_lo:.6f} AND {dec_hi:.6f})")
        sql = (
            "SELECT name, ra, dec, acis_num, extent_flag, flux_aper90_h, flux_aper90_b, "
            "flux_aper90_hilim_b, err_ellipse_r0, err_ellipse_r1, significance, var_flag "
            "FROM csc22.master_source WHERE acis_num > 0 AND (" + " OR ".join(conds) + ")"
        )
        fields, rows = parse_votable_rows(tap_query_votable(URL_CSC22_TAP, sql))
        for r in rows:
            d = dict(zip(fields, r))
            master_srcs[d["name"]] = d
    print(f"  Fetched {len(master_srcs)} unique ACIS master_source rows ({time.time() - t0:.1f}s)")

    # Filter compact sources and precompute 2-10 keV fluxes
    compact_srcs = []
    for sname, sd in master_srcs.items():
        if sd["extent_flag"] == "T":
            continue
        fh = float(sd["flux_aper90_h"]) if sd["flux_aper90_h"] else 0.0
        fb = float(sd["flux_aper90_b"]) if sd["flux_aper90_b"] else 0.0
        fhb = float(sd["flux_aper90_hilim_b"]) if sd["flux_aper90_hilim_b"] else 0.0
        if fh > 0.0:
            f210, is_hilim = CONV_H_TO_210 * fh, False
        elif fb > 0.0:
            f210, is_hilim = CONV_B_TO_210 * fb, False
        elif fhb > 0.0:
            f210, is_hilim = 0.5 * CONV_B_TO_210 * fhb, True
        else:
            continue
        r0 = float(sd["err_ellipse_r0"]) if sd["err_ellipse_r0"] else 0.0
        sig = float(sd["significance"]) if sd["significance"] else 0.0
        compact_srcs.append((sname, float(sd["ra"]), float(sd["dec"]), f210, is_hilim, r0, sig, sd["var_flag"] == "T"))

    # --- STEP 6: Assemble 428 galaxy records, 162 field annuli, and inner-3" diagnostics ---
    print("[Step 6] Assembling 428 galaxy records and 162 field-annulus CXB regions...")
    galaxies_out = []
    nuc3_audit = []
    for nm in sorted(matched_428.keys()):
        g = matched_428[nm]
        bt, tt = g["best_type"], g["t_type"]
        if bt == "early":
            mcode = 0
        elif tt is not None and tt >= 9.0:
            mcode = 1
        elif tt is not None and tt <= 0.0 and nm != "NGC4627":
            mcode = 2
        else:
            mcode = 3

        obsids = sorted({o for s in g["stacks"] for o in stack_obs[s]})
        obs_list = []
        for o in obsids:
            m = obs_meta[o]
            th_am = ang_sep_arcsec(g["ra"], g["dec"], float(m["ra"]), float(m["dec"])) / 60.0
            texp_ks = float(m["exposure_time"])
            yr = float(m["start_date"][:4])
            obs_list.append((m["start_date"], o, th_am, texp_ks, yr, m["category"], m["proposal_number"], m["title"]))
        obs_list.sort()

        th_min = min(x[2] for x in obs_list)
        t_eff = sum(
            x[3] * 10.0**(-(F50_CTH_FID * x[2] + F50_DYR_FID * (x[4] - 2010.0) / 10.0) / abs(F50_BT_FID))
            for x in obs_list
        )
        ser_obs = [x for x in obs_list if x[2] >= 1.5]
        th_min_ser = min(x[2] for x in ser_obs) if ser_obs else 99.0
        t_eff_ser = sum(
            x[3] * 10.0**(-(F50_CTH_FID * x[2] + F50_DYR_FID * (x[4] - 2010.0) / 10.0) / abs(F50_BT_FID))
            for x in ser_obs
        )

        # Chronological targeting bitmask based on earliest observation
        first = obs_list[0]
        first_ser = (first[2] >= 1.5)
        sflags = 0
        if first_ser:
            sflags |= 4
        else:
            if first[6] in PRE_SELECTED_TITLE_PROPOSALS:
                sflags |= 1
            if first[5] == "ACTIVE GALAXIES AND QUASARS":
                sflags |= 2
            if first[6] in PRE_SELECTED_ABSTRACT_PROPOSALS:
                sflags |= 8

        r25_as = round(g["d25"] * 30.0, 1) if g["d25"] is not None else 15.0
        r_max = max(r25_as, 3.0)
        d_cm = g["bestdist"] * 3.08567758e24
        gal_srcs = []
        for (sname, sra, sdec, f210, is_hilim, r0, sig, vflag) in compact_srcs:
            if abs(sdec - g["dec"]) > (r_max + 5.0) / 3600.0:
                continue
            sep = ang_sep_arcsec(g["ra"], g["dec"], sra, sdec)
            if sep <= r_max:
                lL = math.log10(f210 * 4.0 * math.pi * d_cm**2)
                gal_srcs.append([round(sep, 2), round(lL, 3)])
                if mcode == 1 and not (sflags & 1) and th_min <= 15.0 and sep <= 3.0:
                    nuc3_audit.append([
                        nm, sname, round(sep, 2), round(lL, 3), round(r0, 2), round(sig, 2),
                        int(is_hilim), int(vflag), first[6], sflags,
                        round(g["gi_color"], 3) if g["gi_color"] is not None else None,
                    ])
        gal_srcs.sort()
        nuc3_audit.sort()

        lit_sfr, lit_oh = (LIT_OVERRIDES[nm][0], LIT_OVERRIDES[nm][1]) if nm in LIT_OVERRIDES else (None, None)
        galaxies_out.append([
            nm, mcode,
            round(tt, 1) if tt is not None else None,
            round(g["logmass"], 3),
            round(g["bestdist"], 2),
            r25_as,
            round(g["gi_color"], 3) if g["gi_color"] is not None else None,
            round(th_min, 2),
            round(t_eff, 3),
            round(th_min_ser, 2),
            round(t_eff_ser, 3),
            sflags,
            lit_sfr,
            lit_oh,
            gal_srcs,
        ])

    # Field annuli: late-type with (T >= 9.0 or T <= 0.0), theta_w <= 12', max(1.5*R25, 35") < r <= 150"
    field_annuli = []
    for nm in sorted(work_gals.keys()):
        g = work_gals[nm]
        if not (g["best_type"] == "late" and g["t_type"] is not None and (g["t_type"] >= 9.0 or g["t_type"] <= 0.0)):
            continue
        obsids = sorted({o for s in g["stacks"] for o in stack_obs[s]})
        t_tot = sum(float(obs_meta[o]["exposure_time"]) for o in obsids)
        th_w = sum(
            float(obs_meta[o]["exposure_time"]) * ang_sep_arcsec(g["ra"], g["dec"], float(obs_meta[o]["ra"]), float(obs_meta[o]["dec"])) / 60.0
            for o in obsids
        ) / t_tot
        yr_w = sum(float(obs_meta[o]["exposure_time"]) * float(obs_meta[o]["start_date"][:4]) for o in obsids) / t_tot
        r25_as = (g["d25"] * 30.0) if g["d25"] is not None else 15.0
        r_in = max(1.5 * r25_as, 35.0)
        if th_w <= 12.0 and r_in < 150.0:
            area_deg2 = math.pi * (150.0**2 - r_in**2) / (3600.0**2)
            flist = []
            for (sname, sra, sdec, f210, is_hilim, _, _, _) in compact_srcs:
                if is_hilim:
                    continue  # field-annulus completeness uses measured aperture fluxes only
                if abs(sdec - g["dec"]) > 155.0 / 3600.0:
                    continue
                sep = ang_sep_arcsec(g["ra"], g["dec"], sra, sdec)
                if r_in < sep <= 150.0:
                    flist.append(round(math.log10(f210), 3))
            flist.sort()
            field_annuli.append([round(t_tot, 2), round(th_w, 2), round(yr_w, 2), round(area_deg2, 6), flist])

    # Color-sSFR calibration table (12 Local Volume dwarf overlaps)
    color_ssfr_cal = []
    for nm in COLOR_CAL_NAMES:
        g = matched_428[nm]
        lit_sfr = LIT_OVERRIDES[nm][0]
        ssfr = round(lit_sfr - round(g["logmass"], 3), 3)
        color_ssfr_cal.append([nm, round(g["gi_color"], 3), ssfr])

    # Run marked-Poisson MLE completeness fit on the freshly extracted field annuli
    mle_params = fit_field_annulus_mle(field_annuli)
    print(f"  Assembled {len(galaxies_out)} galaxies, {len(field_annuli)} field annuli ({sum(len(x[4]) for x in field_annuli)} field sources), {len(nuc3_audit)} inner-3\" unbiased dIrr+BCD sources.")
    print("  Field-annulus marked-Poisson MLE: a={:.3f}, bt={:.3f}, cth={:.4f}, dyr={:.3f}, w={:.3f}, eta={:.3f}".format(*mle_params))
    print(f"  Total build runtime: {time.time() - t0:.1f} s")

    return {
        "galaxies": galaxies_out,
        "field_annuli": field_annuli,
        "color_ssfr_cal": color_ssfr_cal,
        "nuc3_audit": nuc3_audit,
    }


def verify_against_script(built, verify_py_path):
    """Compare freshly built JSON record-by-record against EMBEDDED_JSON in verify.py."""
    with open(verify_py_path, "r", encoding="utf-8") as f:
        txt = f.read()
    m = re.search(r"EMBEDDED_JSON\s*=\s*r'''(.*?)'''", txt, re.S)
    if not m:
        raise RuntimeError(f"Could not locate EMBEDDED_JSON in {verify_py_path}")
    emb = json.loads(m.group(1))

    assert len(built["galaxies"]) == len(emb["galaxies"]), f"Galaxy count mismatch: {len(built['galaxies'])} vs {len(emb['galaxies'])}"
    gal_diffs = 0
    for bg, eg in zip(built["galaxies"], emb["galaxies"]):
        if bg != eg:
            gal_diffs += 1
            print(f"  GALAXY DIFF [{bg[0]}]: built={bg} vs emb={eg}")
    assert len(built["field_annuli"]) == len(emb["field_annuli"]), "Field-annuli count mismatch"
    ann_diffs = 0
    for k, (ba, ea) in enumerate(zip(built["field_annuli"], emb["field_annuli"])):
        if ba[:4] != ea[:4] or sorted(ba[4]) != sorted(ea[4]):
            ann_diffs += 1
            print(f"  ANNULUS DIFF [{k}]: built={ba[:4]}({len(ba[4])}) vs emb={ea[:4]}({len(ea[4])})")
    cal_diffs = 0 if built["color_ssfr_cal"] == emb["color_ssfr_cal"] else 1
    nuc_diffs = 0 if ("nuc3_audit" not in emb or built["nuc3_audit"] == emb["nuc3_audit"]) else 1

    print(f"\n[Reconciliation vs {verify_py_path}]")
    print(f"  Galaxies exact match:     {len(built['galaxies']) - gal_diffs}/{len(built['galaxies'])} (diffs={gal_diffs})")
    print(f"  Field annuli exact match: {len(built['field_annuli']) - ann_diffs}/{len(built['field_annuli'])} (diffs={ann_diffs})")
    print(f"  Color-sSFR cal match:     {'EXACT' if cal_diffs == 0 else 'DIFF'}")
    print(f"  Inner-3\" audit match:     {'EXACT' if nuc_diffs == 0 else 'DIFF'}")
    if gal_diffs or ann_diffs or cal_diffs or nuc_diffs:
        sys.exit(1)
    print("  100% EXACT RECORD-BY-RECORD REPRODUCTION VERIFIED.")


def main():
    ap = argparse.ArgumentParser(description="Build PC-008594 50MGC x CSC 2.2 sample from live archives.")
    ap.add_argument("--out", default="", help="Optional output JSON path.")
    ap.add_argument("--cache-dir", default="/tmp/pc008594_cache", help="Directory for caching large downloads.")
    ap.add_argument("--no-cache", action="store_true", help="Force fresh live download of 50MGC and CSC 2.2 ObsCore.")
    ap.add_argument("--verify-against", default="", help="Path to verify.py to check exact record-by-record equality.")
    args = ap.parse_args()

    built = build_dataset(args.cache_dir, use_cache=not args.no_cache)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(built, f, separators=(",", ":"))
        print(f"Wrote built dataset JSON ({os.path.getsize(args.out):,} bytes) to {args.out}")
    if args.verify_against:
        verify_against_script(built, args.verify_against)


if __name__ == "__main__":
    main()
