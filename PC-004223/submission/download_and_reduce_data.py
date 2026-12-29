#!/usr/bin/env python3
"""
PC-004223: Reproducible Mission Data Download & Reduction Pipeline
===================================================================
Downloads and reduces all Parker Solar Probe (PSP), Solar Orbiter (SolO),
Wind/3DP, and OMNI2 datasets required for PC-004223 using Python 3 stdlib +
NumPy/SciPy ONLY (including a built-in pure-Python NASA CDF v3/v2 reader).

Data Sources (canonical CDAWeb HAPI IDs <-> official PI/mission archives):
  - PSP_SWP_SPI_SF00_L3_MOM        <-> CfA SWEAP L3 spi_sf00 (protons)
  - PSP_SWP_SPI_SF0A_L3_MOM        <-> CfA SWEAP L3 spi_sf0a (alphas)
  - PSP_FLD_L3_SQTN_RFS_V1V2/V3V4  <-> UC Berkeley FIELDS L3 SQTN
  - PSP_FLD_L2_MAG_RTN_1MIN        <-> UC Berkeley FIELDS L2 MAG 1-min
  - SOLO_L2_SWA-PAS-GRND-MOM       <-> ESA SOAR TAP SWA-PAS L2 moments
  - SOLO_L2_MAG-RTN-NORMAL-1-MINUTE<-> ESA SOAR TAP MAG L2 1-min + AMDA so-mag-1min
  - SOLO_HELIO1HR_POSITION         <-> CDPP AMDA HAPI so-orb-all
  - WI_ELM2_3DP                    <-> UC Berkeley Wind/3DP ground-calibrated elm2
  - OMNI2_H0_MRG1HR                <-> CDPP AMDA HAPI omni-hour-all

Every reduced interval includes exact ISO-8601 UTC start/end timestamps,
selection rule provenance, quality flags, and source filenames. Rejected
candidate intervals are logged explicitly in `rejected_intervals` and in
`interval_manifest.csv`.
"""
import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import struct
import tarfile
import time
import urllib.parse
import urllib.request
import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np

# ==============================================================================
# PHYSICAL CONSTANTS (CODATA 2018 / IAU 2015)
# ==============================================================================
MP = 1.67262192369e-27
ME = 9.1093837015e-31
E_CHG = 1.602176634e-19
KB = 1.380649e-23
MU0 = 4.0 * np.pi * 1e-7
RSUN_KM = 6.957e5
AU_RS = 215.032

# ==============================================================================
# CANONICAL DATASET MAPPING (CDAWeb HAPI <-> Official NASA/ESA/CDPP Archives)
# ==============================================================================
DATASET_PROVENANCE = {
    "psp_spi_p": {
        "cdaweb_hapi_id": "PSP_SWP_SPI_SF00_L3_MOM",
        "archive_url": "https://sweap.cfa.harvard.edu/pub/data/sci/sweap/spi/L3/spi_sf00",
        "notes": "PSP SWEAP SPAN-I L3 proton moments (DENS, TEMP, T_TENSOR_INST, VEL_RTN_SUN, MAGF_SC, MAGF_INST, QUAT_SC_TO_RTN, SUN_DIST); excludes _INST_ duplicates",
    },
    "psp_spi_a": {
        "cdaweb_hapi_id": "PSP_SWP_SPI_SF0A_L3_MOM",
        "archive_url": "https://sweap.cfa.harvard.edu/pub/data/sci/sweap/spi/L3/spi_sf0a",
        "notes": "PSP SWEAP SPAN-I L3 alpha moments (DENS, TEMP, VEL_RTN_SUN)",
    },
    "psp_sqtn_v12": {
        "cdaweb_hapi_id": "PSP_FLD_L3_SQTN_RFS_V1V2",
        "archive_url": "https://research.ssl.berkeley.edu/data/psp/data/sci/fields/l3/sqtn_rfs_V1V2",
        "notes": "PSP FIELDS L3 simplified QTN electron density & core temperature (V1-V2 dipole, primary)",
    },
    "psp_sqtn_v34": {
        "cdaweb_hapi_id": "PSP_FLD_L3_SQTN_RFS_V3V4",
        "archive_url": "https://research.ssl.berkeley.edu/data/psp/data/sci/fields/l3/sqtn_rfs_V3V4",
        "notes": "PSP FIELDS L3 simplified QTN electron density & core temperature (V3-V4 dipole fallback)",
    },
    "psp_mag_1min": {
        "cdaweb_hapi_id": "PSP_FLD_L2_MAG_RTN_1MIN",
        "archive_url": "https://research.ssl.berkeley.edu/data/psp/data/sci/fields/l2/mag_RTN_1min",
        "notes": "PSP FIELDS L2 1-minute RTN magnetic field (used for +-12h open-field unipolarity guard & E22/E23 HCS detection)",
    },
    "solo_pas": {
        "cdaweb_hapi_id": "SOLO_L2_SWA-PAS-GRND-MOM",
        "archive_url": "https://soar.esac.esa.int/soar-sl-tap/",
        "notes": "Solar Orbiter SWA-PAS L2 ground-computed proton moments (N, V_RTN, T)",
    },
    "solo_mag": {
        "cdaweb_hapi_id": "SOLO_L2_MAG-RTN-NORMAL-1-MINUTE",
        "archive_url": "https://soar.esac.esa.int/soar-sl-tap/",
        "notes": "Solar Orbiter MAG L2 1-minute RTN magnetic field; full-mission HCS scan via CDPP AMDA HAPI so-mag-1min",
    },
    "solo_orb": {
        "cdaweb_hapi_id": "SOLO_HELIO1HR_POSITION",
        "archive_url": "https://amda.irap.omp.eu/service/hapi/",
        "notes": "Solar Orbiter heliocentric distance via CDPP AMDA HAPI so-orb-all",
    },
    "wind_elm2": {
        "cdaweb_hapi_id": "WI_ELM2_3DP",
        "archive_url": "https://sprg.ssl.berkeley.edu/wind3dp/data/wi/3dp/elm2",
        "notes": "Wind 3DP EESA-Low ground-calibrated L2 electron moments including lab-frame EFLUX & PTENS (2022-2024 contemporaneous Solar Cycle 25)",
    },
    "omni_1hr": {
        "cdaweb_hapi_id": "OMNI2_H0_MRG1HR",
        "archive_url": "https://amda.irap.omp.eu/service/hapi/",
        "notes": "1-hour OMNI IMF & proton plasma via CDPP AMDA HAPI omni-hour-all (1 AU HCS identification & proton matching)",
    },
}

SELECTION_RULES = {
    "psp_streamer_belt": (
        "Flanks +-[10, 120] min around all 38 non-CME Fargette et al. (2025, arXiv:2512.02572) Table A1 "
        "HCS crossings (<50 Rs; event #14 excluded as CME-disturbed per Fargette+2025 Sec. 4 & Phan+2025) "
        "plus 3 MAG_RTN_1MIN E22/E23 perihelion HCS crossings (flanks trimmed by +-10 min around any adjacent "
        "catalog core), combined with 5 Chen et al. (2021, arXiv:2101.00246) PSP E4 outbound streamer-belt "
        "days (DOY 30-34, |phi_HCS|<4 deg). Quality filter: time-matched (|dt|<15 s) SPAN-I/SQTN FOV ratio "
        "0.55 <= n_SPI/n_SQTN <= 1.45, >=20 valid SPI samples, and >=1 fluctuation block. When SQTN coverage "
        "<50% due to high-density RFS LFR frequency cutoff (e.g., F27_E18 at 11.5 Rs), density uses "
        "n_e = n_SPI / fov_matched to eliminate survival bias."
    ),
    "psp_open_field": (
        "Strictly unipolar 6h-24h PSP control intervals (E4-E24) satisfying ALL of: (1) >=12 h separation "
        "from every Fargette+2025 full (Table A1) and partial (Table A2) HCS crossing and all E22/E23 HCS "
        "crossings; (2) 100% constant polarity of rolling 2-hour median Br across the full +-12 h guard band "
        "in PSP_FLD_L2_MAG_RTN_1MIN; (3) zero temporal overlap with any other Open or Streamer-Belt window; "
        "(4) time-matched SPAN-I/SQTN FOV ratio 0.55 <= fov <= 1.45."
    ),
    "psp_hcs_cores": (
        "Exact Fargette+2025 Table A1 [t_i, t_f] core UTC intervals paired with their own FOV-clean flanking "
        "streamer-belt medians; requires >=3 valid SPI core samples (N=34 FOV-clean non-CME cores)."
    ),
    "solo_outer_hcs": (
        "Objective HCS crossing detection on hourly-median SolO MAG Br (2021-2025): 12 h pre- vs 12 h post-crossing "
        "median Br reverses sign with |med Br| >= 0.30 * med |B| on both sides (>=8 valid hours each side), "
        "clustered at >=72 h separation picking minimum |Br| hour. Flanking plasma evaluated on +-[0.5, 6.0] h "
        "from ESA SOAR L2 SWA-PAS + MAG (>=50 PAS & >=30 MAG samples) with trailing-stream metric v_tr48 = median vr "
        "and v_tr90 = 90th-pct vr over [+6, +54] h. Strictly isolated subset: v_tr48 <= 380 km/s; isolated: "
        "v_tr48 <= 450 km/s; SIR-associated: v_tr48 > 450 km/s."
    ),
    "solo_hires_hcs": (
        "All SolO outer HCS crossings with v_tr48 <= 450 km/s and >=2 matched 1-min SWA-PAS+MAG fluctuation "
        "blocks inside +-[0.5, 6.0] h flanks. Primary outer wave reduction uses fixed 3600 s blocks (slow-wind "
        "1 AU correlation scale, avoiding multi-hour DC HCS/HPS sector rotation), with 1800 s and adaptive "
        "tau_inj(r) = max(360 s, 1e4 s * r / 215.032 Rs) sensitivity diagnostics stored alongside."
    ),
    "wind_1au_elm2_2022_2024": (
        "Contemporaneous Solar Cycle 25 (2022-2024) 1 AU slow-wind HCS crossings detected from OMNI2 hourly "
        "IMF (12 h pre/post median Bx sign reversal, |med Bx| >= 0.35 * med |B|, flank med v <= 450 km/s, "
        ">=120 h separation) and reduced over +-[0.5, 6.0] h flanks using UC Berkeley Wind/3DP ground-calibrated "
        "wi_elm2_3dp CDFs (VALID==1, >=20 samples). Exact plasma-frame electron heat flux computed via "
        "q_e = EFLUX - U_int * V - P_e . V (verified 99.7% field-aligned)."
    ),
}

# ==============================================================================
# EXACT INPUT CATALOGS (UTC WINDOWS)
# ==============================================================================
# Fargette et al. (2025, arXiv:2512.02572) Appendix Table A1 (39 E6-E21 HCS crossings < 50 Rs)
FARGETTE_FULL = [
    (1,  "E6",  "2020-09-25T17:45:00Z", "2020-09-25T19:21:00Z", "*"),
    (2,  "E7",  "2021-01-17T13:14:00Z", "2021-01-17T13:31:00Z", "+"),
    (3,  "E7",  "2021-01-19T21:09:00Z", "2021-01-19T23:16:00Z", "+"),
    (4,  "E8",  "2021-04-24T16:02:30Z", "2021-04-24T16:03:10Z", ""),
    (5,  "E8",  "2021-04-29T00:54:15Z", "2021-04-29T01:54:00Z", "+*"),
    (6,  "E8",  "2021-04-29T08:14:00Z", "2021-04-29T08:29:00Z", "+"),
    (7,  "E8",  "2021-04-29T13:40:30Z", "2021-04-29T14:24:00Z", "*"),
    (8,  "E9",  "2021-08-10T00:28:00Z", "2021-08-10T01:53:00Z", "+"),
    (9,  "E9",  "2021-08-10T10:35:00Z", "2021-08-10T10:42:00Z", "+"),
    (10, "E9",  "2021-08-10T11:04:00Z", "2021-08-10T11:14:00Z", ""),
    (11, "E9",  "2021-08-10T17:57:00Z", "2021-08-10T18:51:00Z", ""),
    (12, "E11", "2022-02-25T12:28:00Z", "2022-02-25T12:36:00Z", "+"),
    (13, "E12", "2022-06-02T17:24:00Z", "2022-06-02T17:36:00Z", "+"),
    (14, "E13", "2022-09-06T17:27:00Z", "2022-09-06T17:40:00Z", "+"),  # CME-disturbed (excluded)
    (15, "E14", "2022-12-12T06:18:00Z", "2022-12-12T10:00:00Z", "-"),
    (16, "E15", "2023-03-16T04:40:00Z", "2023-03-16T04:44:00Z", "+"),
    (17, "E15", "2023-03-17T21:03:00Z", "2023-03-17T21:14:00Z", ""),
    (18, "E16", "2023-06-22T00:23:00Z", "2023-06-22T01:54:00Z", "+"),
    (19, "E16", "2023-06-22T04:40:00Z", "2023-06-22T06:08:00Z", "+*"),
    (20, "E16", "2023-06-24T04:44:00Z", "2023-06-24T08:00:00Z", "+"),
    (21, "E17", "2023-09-25T20:44:00Z", "2023-09-25T23:32:00Z", "+"),
    (22, "E17", "2023-09-26T16:47:00Z", "2023-09-26T17:24:00Z", ""),
    (23, "E17", "2023-09-26T18:59:00Z", "2023-09-26T19:08:00Z", ""),
    (24, "E17", "2023-09-26T20:18:00Z", "2023-09-26T21:31:00Z", "+"),
    (25, "E17", "2023-09-27T19:50:00Z", "2023-09-27T20:00:00Z", "-"),
    (26, "E17", "2023-09-28T06:18:00Z", "2023-09-28T07:03:00Z", "+"),
    (27, "E18", "2023-12-29T02:21:00Z", "2023-12-29T02:53:00Z", "-"),
    (28, "E19", "2024-03-29T23:08:00Z", "2024-03-29T23:15:00Z", "+"),
    (29, "E19", "2024-03-30T12:34:00Z", "2024-03-30T12:56:00Z", "-"),
    (30, "E20", "2024-06-29T12:28:00Z", "2024-06-29T12:35:00Z", "+"),
    (31, "E20", "2024-06-29T23:51:00Z", "2024-06-30T00:42:00Z", "-"),
    (32, "E20", "2024-07-01T17:07:00Z", "2024-07-01T18:33:00Z", "+"),
    (33, "E20", "2024-07-04T05:01:00Z", "2024-07-04T05:22:00Z", ""),
    (34, "E21", "2024-09-26T05:47:00Z", "2024-09-26T10:39:00Z", "+"),
    (35, "E21", "2024-09-29T13:05:00Z", "2024-09-29T13:18:00Z", "-"),
    (36, "E21", "2024-09-30T01:55:19Z", "2024-09-30T01:55:54Z", "-"),
    (37, "E21", "2024-09-30T11:51:00Z", "2024-09-30T12:39:00Z", "+"),
    (38, "E21", "2024-10-04T03:22:00Z", "2024-10-04T03:47:00Z", "+"),
    (39, "E21", "2024-10-04T06:31:00Z", "2024-10-04T06:46:00Z", "+"),
]

# Fargette et al. (2025) Appendix Table A2 (29 partial crossings, open-field guard list)
FARGETTE_PARTIALS = [
    ("2020-09-25T08:43:00Z", "2020-09-25T14:20:00Z"),
    ("2020-09-30T08:40:00Z", "2020-09-30T17:20:00Z"),
    ("2021-01-17T13:42:00Z", "2021-01-17T14:42:00Z"),
    ("2021-01-19T13:15:00Z", "2021-01-19T17:20:00Z"),
    ("2021-04-29T09:23:00Z", "2021-04-29T10:23:00Z"),
    ("2021-08-10T13:30:00Z", "2021-08-10T17:00:00Z"),
    ("2021-11-22T01:10:00Z", "2021-11-22T01:50:00Z"),
    ("2021-11-22T02:10:00Z", "2021-11-22T02:38:00Z"),
    ("2022-06-02T14:00:00Z", "2022-06-02T14:30:00Z"),
    ("2022-06-02T19:28:00Z", "2022-06-02T19:51:00Z"),
    ("2023-03-14T22:47:00Z", "2023-03-15T11:15:00Z"),
    ("2023-06-24T08:30:00Z", "2023-06-24T09:50:00Z"),
    ("2023-06-25T05:15:00Z", "2023-06-25T11:17:00Z"),
    ("2023-09-23T16:30:00Z", "2023-09-23T17:50:00Z"),
    ("2023-09-23T20:00:00Z", "2023-09-25T01:17:00Z"),
    ("2023-09-25T15:53:00Z", "2023-09-25T17:44:00Z"),
    ("2023-09-25T18:40:00Z", "2023-09-25T19:25:00Z"),
    ("2023-09-25T19:42:00Z", "2023-09-25T20:07:00Z"),
    ("2023-09-26T00:42:00Z", "2023-09-26T01:16:00Z"),
    ("2023-09-26T05:52:00Z", "2023-09-26T08:32:00Z"),
    ("2023-09-26T12:00:00Z", "2023-09-26T14:10:00Z"),
    ("2024-06-29T12:16:00Z", "2024-06-29T12:19:00Z"),
    ("2024-07-01T20:30:00Z", "2024-07-02T02:14:00Z"),
    ("2024-07-03T12:30:00Z", "2024-07-03T15:00:00Z"),
    ("2024-09-29T09:50:00Z", "2024-09-29T10:00:00Z"),
    ("2024-09-29T10:30:00Z", "2024-09-29T11:00:00Z"),
    ("2024-09-30T01:56:40Z", "2024-09-30T01:57:33Z"),
    ("2024-09-30T02:19:00Z", "2024-09-30T02:31:00Z"),
    ("2024-10-04T06:17:00Z", "2024-10-04T06:24:00Z"),
]

# Deep-perihelion E22 & E23 HCS crossings from MAG_RTN_1MIN
E22_E23_HCS = [
    ("e22_hcs",  22, "2024-12-23T22:15:00Z", "2024-12-23T22:20:00Z"),
    ("e23_hcs1", 23, "2025-03-22T01:10:00Z", "2025-03-22T01:16:00Z"),
    ("e23_hcs2", 23, "2025-03-23T17:40:00Z", "2025-03-23T17:58:00Z"),
]

# Chen et al. (2021) PSP E4 outbound streamer-belt days (DOY 30-34, |phi_HCS| < 4 deg)
E4_SB_DAYS = [
    ("E4_d30", 4, "2020-01-30T00:00:00Z", "2020-01-31T00:00:00Z"),
    ("E4_d31", 4, "2020-01-31T00:00:00Z", "2020-02-01T00:00:00Z"),
    ("E4_d32", 4, "2020-02-01T00:00:00Z", "2020-02-02T00:00:00Z"),
    ("E4_d33", 4, "2020-02-02T00:00:00Z", "2020-02-03T00:00:00Z"),
    ("E4_d34", 4, "2020-02-03T00:00:00Z", "2020-02-04T00:00:00Z"),
]

# Candidate PSP Open-Field control windows (E4-E24; programmatically filtered for >=12h HCS separation,
# +-12h 2h-median Br unipolarity, non-overlap, and 0.55 <= fov <= 1.45)
OPEN_CANDIDATES = [
    ("OP_E04_d25", 4,  "2020-01-25T00:00:00Z", "2020-01-26T00:00:00Z", "PSP_E4_Open"),
    ("OP_E04_d26", 4,  "2020-01-26T00:00:00Z", "2020-01-27T00:00:00Z", "PSP_E4_Open"),
    ("OP_E04_d27", 4,  "2020-01-27T00:00:00Z", "2020-01-28T00:00:00Z", "PSP_E4_Open"),
    ("OP_E04_d28", 4,  "2020-01-28T00:00:00Z", "2020-01-29T00:00:00Z", "PSP_E4_Open"),
    ("OP_E05_in",  5,  "2020-06-06T06:00:00Z", "2020-06-06T12:00:00Z", "PSP_Open_Control"),
    ("OP_E06_per", 6,  "2020-09-26T12:00:00Z", "2020-09-26T18:00:00Z", "PSP_Open_Control"),
    ("OP_E07_in",  7,  "2021-01-15T15:00:00Z", "2021-01-15T21:00:00Z", "PSP_Open_Control"),
    ("OP_E08_in",  8,  "2021-04-27T03:00:00Z", "2021-04-27T09:00:00Z", "PSP_Open_Control"),
    ("OP_E09_in",  9,  "2021-08-08T23:00:00Z", "2021-08-09T05:00:00Z", "PSP_Open_Control"),
    ("OP_E10_per", 10, "2021-11-20T22:00:00Z", "2021-11-21T04:00:00Z", "PSP_Open_Control"),
    ("OP_E11_out", 11, "2022-02-26T07:00:00Z", "2022-02-26T13:00:00Z", "PSP_Open_Control"),
    ("OP_E12_in",  12, "2022-06-01T13:00:00Z", "2022-06-01T19:00:00Z", "PSP_Open_Control"),
    ("OP_E14_per", 14, "2022-12-11T03:00:00Z", "2022-12-11T09:00:00Z", "PSP_Open_Control"),
    ("OP_E15_out", 15, "2023-03-18T15:00:00Z", "2023-03-18T21:00:00Z", "PSP_Open_Control"),
    ("OP_E16_in",  16, "2023-06-21T02:00:00Z", "2023-06-21T08:00:00Z", "PSP_Open_Control"),
    ("OP_E16_out", 16, "2023-06-22T19:00:00Z", "2023-06-23T01:00:00Z", "PSP_Open_Control"),
    ("OP_E17_out", 17, "2023-09-29T23:00:00Z", "2023-09-30T05:00:00Z", "PSP_Open_Control"),
    ("OP_E18_in",  18, "2023-12-27T22:00:00Z", "2023-12-28T04:00:00Z", "PSP_Open_Control"),
    ("OP_E19_in",  19, "2024-03-29T00:00:00Z", "2024-03-29T06:00:00Z", "PSP_Open_Control"),
    ("OP_E20_in",  20, "2024-06-28T06:00:00Z", "2024-06-28T12:00:00Z", "PSP_Open_Control"),
    ("OP_E21_in",  21, "2024-09-27T03:00:00Z", "2024-09-27T09:00:00Z", "PSP_Open_Control"),
    ("OP_E22_per", 22, "2024-12-24T16:00:00Z", "2024-12-24T22:00:00Z", "PSP_Open_Control"),
    ("OP_E23_in",  23, "2025-03-21T00:00:00Z", "2025-03-21T06:00:00Z", "PSP_Open_Control"),
    ("OP_E24_per", 24, "2025-06-18T16:00:00Z", "2025-06-18T22:00:00Z", "PSP_Open_Control"),
    ("OP_E24_out", 24, "2025-06-20T06:00:00Z", "2025-06-20T12:00:00Z", "PSP_Open_Control"),
]

PSP_BASES = {
    "spi0": "https://sweap.cfa.harvard.edu/pub/data/sci/sweap/spi/L3/spi_sf00",
    "spia": "https://sweap.cfa.harvard.edu/pub/data/sci/sweap/spi/L3/spi_sf0a",
    "sq12": "https://research.ssl.berkeley.edu/data/psp/data/sci/fields/l3/sqtn_rfs_V1V2",
    "sq34": "https://research.ssl.berkeley.edu/data/psp/data/sci/fields/l3/sqtn_rfs_V3V4",
    "mag1": "https://research.ssl.berkeley.edu/data/psp/data/sci/fields/l2/mag_RTN_1min",
}

CDAWEB_PSP_BASES = {
    "spi0": "https://cdaweb.gsfc.nasa.gov/pub/data/psp/sweap/spi/l3/spi_sf00_l3_mom",
    "spia": "https://cdaweb.gsfc.nasa.gov/pub/data/psp/sweap/spi/l3/spi_sf0a_l3_mom",
    "sq12": "https://cdaweb.gsfc.nasa.gov/pub/data/psp/fields/l3/sqtn_rfs_v1v2",
    "sq34": "https://cdaweb.gsfc.nasa.gov/pub/data/psp/fields/l3/sqtn_rfs_v3v4",
    "mag1": "https://cdaweb.gsfc.nasa.gov/pub/data/psp/fields/l2/mag_rtn_1min",
}

WIND_ELM2_BASES = {
    "archives": "https://sprg.ssl.berkeley.edu/wind3dp/data/wi/3dp/elm2",
    "cdaweb": "https://cdaweb.gsfc.nasa.gov/pub/data/wind/3dp/3dp_elm2",
}

SOLO_MAG_CHUNKS = [
    ("2021-01-01T00:00:00Z", "2021-07-01T00:00:00Z", "so_mag_2021H1.csv"),
    ("2021-07-01T00:00:00Z", "2022-01-01T00:00:00Z", "so_mag_2021H2.csv"),
    ("2022-01-01T00:00:00Z", "2022-07-01T00:00:00Z", "so_mag_2022H1.csv"),
    ("2022-07-01T00:00:00Z", "2023-01-01T00:00:00Z", "so_mag_2022H2.csv"),
    ("2023-01-01T00:00:00Z", "2023-07-01T00:00:00Z", "so_mag_2023H1.csv"),
    ("2023-07-01T00:00:00Z", "2024-01-01T00:00:00Z", "so_mag_2023H2.csv"),
    ("2024-01-01T00:00:00Z", "2024-07-01T00:00:00Z", "so_mag_2024H1.csv"),
    ("2024-07-01T00:00:00Z", "2025-01-01T00:00:00Z", "so_mag_2024H2.csv"),
    ("2025-01-01T00:00:00Z", "2025-07-01T00:00:00Z", "so_mag_2025H1.csv"),
    ("2025-07-01T00:00:00Z", "2026-01-01T00:00:00Z", "so_mag_2025H2.csv"),
]

# ==============================================================================
# TIME UTILITIES & PURE-PYTHON NASA CDF v3/v2 READER
# ==============================================================================
def parse_utc(s):
    s = s.strip().rstrip("Z")
    if "." in s:
        s = s.split(".")[0]
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S").replace(
        tzinfo=datetime.timezone.utc
    ).timestamp()


def fmt_utc(ts):
    return datetime.datetime.fromtimestamp(ts, tz=datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )


def tt2000_to_unix(ns_arr):
    # TT2000 = ns since 2000-01-01T12:00:00 TT (TT - UTC = 69.184 s since 2017-01-01)
    return 946728000.0 + ns_arr.astype(np.float64) * 1e-9 - 69.184


def days_in_range(t0, t1):
    d = datetime.datetime.fromtimestamp(t0, tz=datetime.timezone.utc).date()
    de = datetime.datetime.fromtimestamp(t1 - 1e-3, tz=datetime.timezone.utc).date()
    res = []
    while d <= de:
        res.append(d.strftime("%Y%m%d"))
        d += datetime.timedelta(days=1)
    return res


def quat_rotate(q, v):
    w = q[:, 0:1]
    u = q[:, 1:4]
    t = 2.0 * np.cross(u, v)
    return v + w * t + np.cross(u, t)


def read_cdf(path, target_vars=None):
    """Pure-Python NASA CDF v3 (and v2.6) zVariable reader (stdlib + numpy only).
    Automatically unwraps ESA SOAR tar archives containing CDF member(s)."""
    with open(path, "rb") as fh:
        data = fh.read()
    magic = data[:4]
    if magic not in (b"\xcd\xf3\x00\x01", b"\xcd\xf2\x60\x02", b"\xcd\xf2\x00\x01"):
        if tarfile.is_tarfile(path):
            with tarfile.open(path, "r:*") as tf:
                cdfs = sorted((m for m in tf.getmembers() if m.name.endswith(".cdf")), key=lambda m: m.name)
                if not cdfs:
                    raise ValueError(f"No .cdf member in tar archive {path}")
                with tf.extractfile(cdfs[-1]) as mf:
                    data = mf.read()
            magic = data[:4]
    is_v3 = (magic == b"\xcd\xf3\x00\x01")
    is_v2 = (magic in (b"\xcd\xf2\x60\x02", b"\xcd\xf2\x00\x01"))
    if not (is_v3 or is_v2):
        raise ValueError(f"Unsupported CDF magic {magic.hex()} in {path}")

    dtype_map = {
        1: ("i1", 1), 2: ("i2", 2), 4: ("i4", 4), 8: ("i8", 8),
        11: ("u1", 1), 12: ("u2", 2), 14: ("u4", 4),
        21: ("f4", 4), 22: ("f8", 8), 31: ("f8", 8), 33: ("i8", 8),
        41: ("i1", 1), 44: ("f4", 4), 45: ("f8", 8),
    }

    if is_v3:
        if struct.unpack(">i", data[16:20])[0] == 10:  # CCR compressed CDF
            rsize = struct.unpack(">q", data[8:16])[0]
            data = data[:4] + b"\x00\x00\xff\xff" + zlib.decompress(
                data[40:8 + rsize], 15 + 32
            )
        _, _, gdr_off, _, _, enc = struct.unpack(">qiqiii", data[8:40])
        bo = "<" if enc in (4, 6, 13, 16, 17, 19, 21) else ">"
        _, _, _, zvdr_h, _, _, _, _, _, _, _ = struct.unpack(
            ">qiqqqqiiiii", data[gdr_off:gdr_off + 64]
        )

        def read_vxr_v3(off):
            chunks = []
            while off > 0:
                _, _, vxr_next, nent, nused = struct.unpack(">qiqii", data[off:off + 28])
                pos = off + 28
                firsts = struct.unpack(f">{nent}i", data[pos:pos + 4 * nent])
                pos += 4 * nent
                lasts = struct.unpack(f">{nent}i", data[pos:pos + 4 * nent])
                pos += 4 * nent
                offs = struct.unpack(f">{nent}q", data[pos:pos + 8 * nent])
                for i in range(nused):
                    stp = struct.unpack(">i", data[offs[i] + 8:offs[i] + 12])[0]
                    if stp == 6:
                        chunks.extend(read_vxr_v3(offs[i]))
                    else:
                        chunks.append((firsts[i], lasts[i], offs[i], stp))
                off = vxr_next
            return chunks

        out = {}
        voff = zvdr_h
        while voff > 0:
            (_, _, vnext, dt, maxrec, vxr_h, _, _, _, _, _, _, nelems, _, _, _) = (
                struct.unpack(">qiqiiqqiiiiiiiqi", data[voff:voff + 84])
            )
            name = data[voff + 84:voff + 340].split(b"\x00", 1)[0].decode(
                "ascii", errors="ignore"
            )
            zndim = struct.unpack(">i", data[voff + 340:voff + 344])[0]
            zdims = (
                list(struct.unpack(f">{zndim}i", data[voff + 344:voff + 344 + 4 * zndim]))
                if zndim > 0 else []
            )
            if (target_vars is None or name in target_vars) and dt in dtype_map and maxrec >= 0 and vxr_h > 0:
                dt_code, esize = dtype_map[dt]
                nrecs = maxrec + 1
                rec_bytes = (int(np.prod(zdims)) if zdims else 1) * max(nelems, 1) * esize
                buf = bytearray(nrecs * rec_bytes)
                for f0, l0, coff, ctp in read_vxr_v3(vxr_h):
                    if f0 >= nrecs:
                        continue
                    l0 = min(l0, nrecs - 1)
                    csz = struct.unpack(">q", data[coff:coff + 8])[0]
                    if ctp == 7:
                        payload = data[coff + 12:coff + csz]
                    elif ctp == 13:
                        c_sz = struct.unpack(">q", data[coff + 16:coff + 24])[0]
                        payload = zlib.decompress(data[coff + 24:coff + 24 + c_sz], 15 + 32)
                    else:
                        continue
                    nb = min(len(payload), (l0 - f0 + 1) * rec_bytes)
                    buf[f0 * rec_bytes:f0 * rec_bytes + nb] = payload[:nb]
                arr = np.frombuffer(bytes(buf), dtype=np.dtype(bo + dt_code))
                shape = (nrecs,) + tuple(zdims) + ((nelems,) if nelems > 1 else ())
                if arr.size == int(np.prod(shape)):
                    out[name] = arr.reshape(shape)
            voff = vnext
        return out

    # CDF v2.6 path
    if data[4:8] == b"\xcc\xcc\x00\x01":
        data = data[:8] + zlib.decompress(data[28:], 16 + zlib.MAX_WBITS)
    gdr_off, _, _, enc = struct.unpack_from(">iiii", data, 16)
    bo = "<" if enc in (4, 6, 13, 16, 17, 19, 21) else ">"
    gdr = struct.unpack_from(">14i", data, gdr_off)
    zvdr_h = gdr[3]

    def read_vxr_v2(vxr_off, buf, rec_bytes, nrecs):
        p = vxr_off
        while p > 0:
            _, _, nxt, nent, nused = struct.unpack_from(">5i", data, p)
            firsts = struct.unpack_from(f">{nent}i", data, p + 20)
            lasts = struct.unpack_from(f">{nent}i", data, p + 20 + 4 * nent)
            offs = struct.unpack_from(f">{nent}i", data, p + 20 + 8 * nent)
            for k in range(nused):
                f0, l0, off = firsts[k], min(lasts[k], nrecs - 1), offs[k]
                if f0 > l0 or off <= 0:
                    continue
                rt = struct.unpack_from(">i", data, off + 4)[0]
                if rt == 6:
                    read_vxr_v2(off, buf, rec_bytes, nrecs)
                elif rt == 7:
                    nb = (l0 - f0 + 1) * rec_bytes
                    buf[f0 * rec_bytes:(l0 + 1) * rec_bytes] = data[off + 8:off + 8 + nb]
                elif rt == 13:
                    csz = struct.unpack_from(">i", data, off)[0]
                    raw_c = zlib.decompress(data[off + 16:off + csz], 16 + zlib.MAX_WBITS)
                    nb = min((l0 - f0 + 1) * rec_bytes, len(raw_c))
                    buf[f0 * rec_bytes:f0 * rec_bytes + nb] = raw_c[:nb]
            p = nxt

    out = {}
    p = zvdr_h
    while p > 0:
        h = struct.unpack_from(">16i", data, p)
        nxt, dt, maxrec, vxr_h, nelems = h[2], h[3], h[4], h[5], h[12]
        name = data[p + 64:p + 128].split(b"\x00", 1)[0].decode("ascii", errors="ignore").strip()
        if (target_vars is None or name in target_vars) and dt in dtype_map and maxrec >= 0 and vxr_h > 0:
            znd = struct.unpack_from(">i", data, p + 128)[0]
            zdims = list(struct.unpack_from(f">{znd}i", data, p + 132)) if znd > 0 else []
            nrecs = maxrec + 1
            dt_code, esize = dtype_map[dt]
            rec_bytes = (int(np.prod(zdims)) if zdims else 1) * max(nelems, 1) * esize
            buf = bytearray(nrecs * rec_bytes)
            read_vxr_v2(vxr_h, buf, rec_bytes, nrecs)
            arr = np.frombuffer(bytes(buf), dtype=np.dtype(bo + dt_code))
            shape = (nrecs,) + tuple(zdims) + ((nelems,) if nelems > 1 else ())
            if arr.size == int(np.prod(shape)):
                out[name] = arr.reshape(shape)
        p = nxt
    return out


# ==============================================================================
# STAGE 1: PARKER SOLAR PROBE REDUCTION
# ==============================================================================
def run_stage1_psp(cache_psp, offline_cache=False, workers=12, source="archives"):
    os.makedirs(cache_psp, exist_ok=True)
    psp_bases = CDAWEB_PSP_BASES if source == "cdaweb" else PSP_BASES
    days_spi, days_mag = set(), set()

    for num, _, ti, tf, _ in FARGETTE_FULL:
        if num == 14:
            continue
        t0, t1 = parse_utc(ti) - 7200.0, parse_utc(tf) + 7200.0
        days_spi.update(days_in_range(t0, t1))
        days_mag.update(days_in_range(t0, t1))

    for _, _, ti, tf in E22_E23_HCS:
        t0, t1 = parse_utc(ti) - 7200.0, parse_utc(tf) + 7200.0
        days_spi.update(days_in_range(t0, t1))
        days_mag.update(days_in_range(t0, t1))

    for _, _, s0, s1 in E4_SB_DAYS:
        t0, t1 = parse_utc(s0), parse_utc(s1)
        days_spi.update(days_in_range(t0, t1))
        days_mag.update(days_in_range(t0, t1))

    for _, _, s0, s1, _ in OPEN_CANDIDATES:
        t0, t1 = parse_utc(s0), parse_utc(s1)
        days_spi.update(days_in_range(t0, t1))
        days_mag.update(days_in_range(t0 - 12 * 3600.0, t1 + 12 * 3600.0))

    # Index already-cached PSP CDFs
    pat_map = {
        "spi0": re.compile(r"spi_sf00_l3_mom_(\d{8})_v[\d.]+\.cdf$"),
        "spia": re.compile(r"spi_sf0a_l3_mom_(\d{8})_v[\d.]+\.cdf$"),
        "sq12": re.compile(r"sqtn_rfs_v1v2_(\d{8})_v[\d.]+\.cdf$"),
        "sq34": re.compile(r"sqtn_rfs_v3v4_(\d{8})_v[\d.]+\.cdf$"),
        "mag1": re.compile(r"mag_rtn_1min_(\d{8})_v[\d.]+\.cdf$"),
    }

    def scan_local():
        idx = {k: {} for k in pat_map}
        for fn in sorted(os.listdir(cache_psp)):
            if "_INST_" in fn or not fn.endswith(".cdf"):
                continue
            fl = fn.lower()
            for prod, pat in pat_map.items():
                m = pat.search(fl)
                if m:
                    idx[prod][m.group(1)] = os.path.join(cache_psp, fn)
        return idx

    files = scan_local()
    missing_dirs = set()
    for prod, dset in [("spi0", days_spi), ("spia", days_spi), ("sq12", days_spi), ("sq34", days_spi), ("mag1", days_mag)]:
        for d in dset:
            if d not in files[prod]:
                missing_dirs.add((prod, d[:4], d[4:6]))

    if missing_dirs and not offline_cache:
        print(f"  [PSP] Fetching {len(missing_dirs)} missing remote directory indices...")

        def fetch_idx(key):
            prod, yr, mo = key
            for url in (f"{psp_bases[prod]}/{yr}/{mo}/", f"{psp_bases[prod]}/{yr}/"):
                try:
                    with urllib.request.urlopen(url, timeout=20) as resp:
                        return key, (url, resp.read().decode())
                except Exception:
                    pass
            return key, ("", "")

        dir_html = {}
        with ThreadPoolExecutor(max_workers=workers) as ex:
            for k, val in ex.map(fetch_idx, sorted(missing_dirs)):
                dir_html[k] = val

        dl_tasks = []
        for prod, dset in [("spi0", days_spi), ("spia", days_spi), ("sq12", days_spi), ("sq34", days_spi), ("mag1", days_mag)]:
            for d in sorted(dset):
                if d in files[prod]:
                    continue
                yr, mo = d[:4], d[4:6]
                base_u, html = dir_html.get((prod, yr, mo), ("", ""))
                matches = sorted(set(
                    fn for fn in re.findall(r'href="([^"]*' + d + r'[^"]*\.cdf)"', html)
                    if "_INST_" not in fn
                ))
                if not matches:
                    continue
                fn = matches[-1]
                outp = os.path.join(cache_psp, fn)
                url = base_u + fn
                dl_tasks.append((prod, d, url, outp))

        if dl_tasks:
            print(f"  [PSP] Downloading {len(dl_tasks)} missing CDF files...")

            def do_dl(item):
                prod, d, url, outp = item
                tmp = outp + ".part"
                try:
                    urllib.request.urlretrieve(url, tmp)
                    os.replace(tmp, outp)
                    return True
                except Exception:
                    if os.path.exists(tmp):
                        os.remove(tmp)
                    return False

            with ThreadPoolExecutor(max_workers=workers) as ex:
                list(ex.map(do_dl, dl_tasks))
        files = scan_local()

    print("  [PSP] Cached files:", {k: len(v) for k, v in files.items()})

    cdf_mem = {}

    def load_days(prod, day_list, var_set):
        chunks = {v: [] for v in var_set}
        used_files = []
        fs = frozenset(var_set)
        for d in sorted(set(day_list)):
            p = files[prod].get(d)
            if not p:
                continue
            ck = (p, fs)
            if ck not in cdf_mem:
                try:
                    cdf_mem[ck] = read_cdf(p, var_set)
                except Exception:
                    cdf_mem[ck] = {}
            vs = cdf_mem[ck]
            if not all(v in vs for v in var_set):
                continue
            used_files.append(os.path.basename(p))
            for v in var_set:
                chunks[v].append(vs[v])
        if not chunks[next(iter(var_set))]:
            return None, used_files
        return {v: np.concatenate(chunks[v], axis=0) for v in var_set}, used_files

    # Instrument self-consistency audit (F01_E6: 2020-09-25)
    inst_checks = {}
    spi_chk, _ = load_days(
        "spi0", ["20200925"],
        {"Epoch", "TEMP", "T_TENSOR_INST", "MAGF_SC", "QUAT_SC_TO_RTN", "MAGF_INST"},
    )
    mag_chk, _ = load_days("mag1", ["20200925"], {"epoch_mag_RTN_1min", "psp_fld_l2_mag_RTN_1min"})
    if spi_chk is not None and mag_chk is not None:
        T_s = spi_chk["TEMP"]
        Tt = spi_chk["T_TENSOR_INST"]
        ok_t = np.isfinite(T_s) & (T_s > 0) & np.all(np.isfinite(Tt), axis=1)
        tr_err = np.abs((Tt[ok_t, 0] + Tt[ok_t, 1] + Tt[ok_t, 2]) / 3.0 - T_s[ok_t])
        t_s = tt2000_to_unix(spi_chk["Epoch"])
        t_m = tt2000_to_unix(mag_chk["epoch_mag_RTN_1min"])
        B_spi_rtn = quat_rotate(spi_chk["QUAT_SC_TO_RTN"], spi_chk["MAGF_SC"])
        ok_s = np.all(np.isfinite(B_spi_rtn), axis=1) & (np.linalg.norm(B_spi_rtn, axis=1) < 1e5)
        ts_ok, Bs_ok = t_s[ok_s], B_spi_rtn[ok_s]
        B_fld = mag_chk["psp_fld_l2_mag_RTN_1min"]
        rel_errs = []
        for i in range(len(t_m)):
            if not np.all(np.isfinite(B_fld[i])) or np.linalg.norm(B_fld[i]) < 1.0:
                continue
            sel = (ts_ok >= t_m[i] - 30.0) & (ts_ok < t_m[i] + 30.0)
            if np.sum(sel) >= 3:
                bmean = np.mean(Bs_ok[sel], axis=0)
                rel_errs.append(float(np.linalg.norm(bmean - B_fld[i]) / np.linalg.norm(B_fld[i])))
        inst_checks = {
            "event": "F01_E6 (2020-09-25)",
            "trace_max_abs_err_eV": float(f"{np.max(tr_err):.3e}"),
            "trace_n_samples": int(np.sum(ok_t)),
            "quat_median_rel_err": round(float(np.median(rel_errs)), 6),
            "quat_n_samples": int(len(rel_errs)),
        }

    def reduce_psp_window(intervals, fixed_win_sec=None):
        all_days = set()
        for a0, a1 in intervals:
            all_days.update(days_in_range(a0, a1))
        spi, f_spi = load_days(
            "spi0", all_days,
            {"Epoch", "DENS", "TEMP", "T_TENSOR_INST", "VEL_RTN_SUN", "MAGF_SC", "MAGF_INST", "QUAT_SC_TO_RTN", "SUN_DIST"},
        )
        if spi is None:
            return None, "missing_spi"
        spia, f_spia = load_days("spia", all_days, {"Epoch", "DENS", "TEMP", "VEL_RTN_SUN"})

        t_spi = tt2000_to_unix(spi["Epoch"])

        def mask_int(t_arr):
            m = np.zeros(len(t_arr), dtype=bool)
            for a0, a1 in intervals:
                m |= (t_arr >= a0) & (t_arr <= a1)
            return m

        D = spi["DENS"]
        T = spi["TEMP"]
        Tt = spi["T_TENSOR_INST"]
        V = spi["VEL_RTN_SUN"]
        Bsc = spi["MAGF_SC"]
        Bi = spi["MAGF_INST"]
        Q = spi["QUAT_SC_TO_RTN"]
        R = spi["SUN_DIST"] / RSUN_KM

        valid = (
            mask_int(t_spi)
            & np.isfinite(D) & (D > 0.5) & (D < 1e6)
            & np.isfinite(T) & (T > 1.0) & (T < 1e4)
            & np.all(np.isfinite(V), axis=1) & (V[:, 0] > 40.0) & (V[:, 0] < 1200.0)
            & np.all(np.isfinite(Bsc), axis=1) & np.all(np.isfinite(Bi), axis=1)
            & np.all(np.isfinite(Q), axis=1) & np.all(np.isfinite(Tt), axis=1)
            & np.isfinite(R) & (R > 5.0) & (R < 150.0)
            & (np.linalg.norm(Bi, axis=1) > 0.5)
        )
        if np.sum(valid) < 20:
            return None, f"too_few_spi({int(np.sum(valid))})"

        tv = t_spi[valid]
        Dv = D[valid]
        Tv = T[valid]
        Ttv = Tt[valid]
        Vv = V[valid]
        Rv = R[valid]
        Biv = Bi[valid]
        Bv = quat_rotate(Q[valid], Bsc[valid])
        Bmag = np.linalg.norm(Bv, axis=1)

        # SQTN electron density & core temperature (V1V2 primary, V3V4 fallback, SPI fallback when RFS offline e.g. E11)
        sq, f_sq, sq_src = None, [], "SPI_fallback"
        for prod_sq, label_sq in (("sq12", "SQTN_V1V2"), ("sq34", "SQTN_V3V4")):
            cand, fc = load_days(prod_sq, all_days, {"Epoch", "electron_density", "electron_core_temperature"})
            if cand is not None:
                ts = tt2000_to_unix(cand["Epoch"])
                ms = mask_int(ts) & np.isfinite(cand["electron_density"]) & (cand["electron_density"] > 1.0) & (cand["electron_density"] < 1e7)
                if np.sum(ms) >= 10:
                    sq, f_sq, sq_src = cand, fc, label_sq
                    break

        t_sq = ne_sq = te_sq = None
        sqtn_cov = 0.0
        if sq is not None:
            ts = tt2000_to_unix(sq["Epoch"])
            ms = mask_int(ts) & np.isfinite(sq["electron_density"]) & (sq["electron_density"] > 1.0) & (sq["electron_density"] < 1e7)
            t_sq = ts[ms]
            ne_sq = sq["electron_density"][ms]
            mt = mask_int(ts) & np.isfinite(sq["electron_core_temperature"]) & (sq["electron_core_temperature"] > 1.0) & (sq["electron_core_temperature"] < 500.0)
            te_sq = sq["electron_core_temperature"][mt] if np.sum(mt) >= 5 else None
            idx_m = np.clip(np.searchsorted(tv, t_sq), 0, len(tv) - 1)
            ok_m = np.abs(tv[idx_m] - t_sq) < 15.0
            if np.sum(ok_m) >= 10:
                fov = float(np.median(Dv[idx_m[ok_m]] / ne_sq[ok_m]))
            else:
                fov = float(np.median(Dv) / np.median(ne_sq))
            sqtn_cov = float(len(t_sq)) / max(float(len(tv)), 1.0)
            ne_med = float(np.median(ne_sq)) if sqtn_cov >= 0.50 else float(np.median(Dv) / max(fov, 0.1))
            Te_med = float(np.median(te_sq)) if te_sq is not None else None
        else:
            fov = 1.0
            sqtn_cov = 0.0
            ne_med = float(np.median(Dv)) * 1.04
            Te_med = None

        # Gyrotropic proton Tpar & Tperp in instrument frame
        bhat_i = Biv / np.linalg.norm(Biv, axis=1, keepdims=True)
        Tpar_arr = (
            Ttv[:, 0] * bhat_i[:, 0] ** 2
            + Ttv[:, 1] * bhat_i[:, 1] ** 2
            + Ttv[:, 2] * bhat_i[:, 2] ** 2
            + 2.0 * (
                Ttv[:, 3] * bhat_i[:, 0] * bhat_i[:, 1]
                + Ttv[:, 4] * bhat_i[:, 0] * bhat_i[:, 2]
                + Ttv[:, 5] * bhat_i[:, 1] * bhat_i[:, 2]
            )
        )
        Tperp_arr = 0.5 * ((Ttv[:, 0] + Ttv[:, 1] + Ttv[:, 2]) - Tpar_arr)
        ok_tp = (Tpar_arr > 0.5) & (Tperp_arr > 0.5)
        if np.sum(ok_tp) < 10:
            return None, "bad_tensor"

        r_med = float(np.median(Rv))
        vr_med = float(np.median(Vv[:, 0]))
        Tp_med = float(np.median(Tv))
        Tpar_med = float(np.median(Tpar_arr[ok_tp]))
        Tperp_med = float(np.median(Tperp_arr[ok_tp]))
        B_med = float(np.median(Bmag))
        Br_med = float(np.median(np.abs(Bv[:, 0])))
        cos_th_med = float(np.median(np.abs(Bv[:, 0]) / np.maximum(Bmag, 1e-6)))

        Ta_med = fa_med = dva_med = None
        if spia is not None:
            t_a = tt2000_to_unix(spia["Epoch"])
            ma = (
                mask_int(t_a)
                & np.isfinite(spia["DENS"]) & (spia["DENS"] > 0)
                & np.isfinite(spia["TEMP"]) & (spia["TEMP"] > 1.0) & (spia["TEMP"] < 1e4)
                & np.all(np.isfinite(spia["VEL_RTN_SUN"]), axis=1)
            )
            if np.sum(ma) >= 20:
                Ta_med = float(np.median(spia["TEMP"][ma]))
                fa_med = float(np.median(spia["DENS"][ma]) / max(ne_med / 1.04, 1.0))
                dva_med = float(np.median(spia["VEL_RTN_SUN"][ma, 0]) - vr_med)

        ne_at_spi = (
            np.interp(tv, t_sq, ne_sq)
            if (t_sq is not None and sqtn_cov >= 0.50)
            else (Dv / max(fov, 0.1) if t_sq is not None else Dv * 1.04)
        )
        win_sec = (
            float(fixed_win_sec)
            if fixed_win_sec is not None
            else float(max(360.0, 1e4 * (r_med / AU_RS)))
        )
        m_eff = 1.08 * MP
        ne_rat = 1.04

        Ew_els_b, Ew_dak_b, Pw_perp_b, Pw_tot_b = [], [], [], []
        Ew_comp_b, Ew_comp_mag_b, CB_b, zp_b, zm_b, sc_b, sr_b, dB_B0_b = [], [], [], [], [], [], [], []
        for a0, a1 in intervals:
            for e0 in np.arange(a0, a1, win_sec):
                e1 = min(e0 + win_sec, a1)
                if (e1 - e0) < 0.5 * win_sec:
                    continue
                sel = (tv >= e0) & (tv < e1)
                if np.sum(sel) < 10:
                    continue
                Vb = Vv[sel]
                Bb = Bv[sel]
                neb = float(np.median(ne_at_spi[sel]))
                B0 = np.mean(Bb, axis=0)
                B0m = float(np.linalg.norm(B0))
                if B0m < 0.5:
                    continue
                bh0 = B0 / B0m
                dB = Bb - B0
                dV = Vb - np.mean(Vb, axis=0)
                np_m3 = (neb / ne_rat) * 1e6
                rho = np_m3 * m_eff
                db = (dB * 1e-9) / np.sqrt(MU0 * rho) / 1e3  # km/s
                sgn = -1.0 if B0[0] >= 0 else +1.0
                zp = dV + sgn * db
                zm = dV - sgn * db
                zp2 = float(np.mean(np.sum(zp ** 2, axis=1)))
                zm2 = float(np.mean(np.sum(zm ** 2, axis=1)))
                dv2 = float(np.mean(np.sum(dV ** 2, axis=1)))
                db2 = float(np.mean(np.sum(db ** 2, axis=1)))
                VA = (B0m * 1e-9) / np.sqrt(MU0 * rho) / 1e3
                vrb = float(np.mean(Vb[:, 0]))
                cth = abs(B0[0]) / B0m
                # Exact two-way Jacques/Chandran Alfvénic energy flux per proton
                ew_e = (
                    0.25 * m_eff
                    * (zp2 * (1.5 + VA * cth / max(vrb, 40.0)) + zm2 * (1.5 - VA * cth / max(vrb, 40.0)))
                    * 1e6 / E_CHG
                )
                # Exact MHD Poynting + kinetic wave energy flux per proton (Dakeyo+2026 Eq. 20)
                dv_dot_db = float(np.mean(np.sum(dV * (sgn * db), axis=1)))
                ew_d = m_eff * (0.5 * dv2 + db2 + dv_dot_db * VA * cth / max(vrb, 40.0)) * 1e6 / E_CHG
                dB_par = np.sum(dB * bh0, axis=1)
                dV_par = np.sum(dV * bh0, axis=1)
                dB2 = float(np.mean(np.sum(dB ** 2, axis=1)))
                dB_perp2 = max(dB2 - float(np.mean(dB_par ** 2)), 0.0)
                pw_perp = (dB_perp2 * 1e-18 / (2.0 * MU0)) / (np_m3 * E_CHG)
                pw_tot = (dB2 * 1e-18 / (2.0 * MU0)) / (np_m3 * E_CHG)
                bm_arr = np.linalg.norm(Bb, axis=1)
                dBmag2 = float(np.mean((bm_arr - np.mean(bm_arr)) ** 2))
                cb = float(np.sqrt(dBmag2 / max(dB2, 1e-12)))
                # Compressible fluctuation energy per proton: magnetic + parallel acoustic velocity
                ecomp_mag = (dBmag2 * 1e-18 / MU0) / (np_m3 * E_CHG)
                ecomp_tot = ecomp_mag + 0.5 * m_eff * float(np.mean(dV_par ** 2)) * 1e6 / E_CHG
                sc = (zp2 - zm2) / max(zp2 + zm2, 1e-12)
                sr = (dv2 - db2) / max(dv2 + db2, 1e-12)
                Ew_els_b.append(max(ew_e, 1e-4))
                Ew_dak_b.append(max(ew_d, 1e-4))
                Pw_perp_b.append(max(pw_perp, 1e-5))
                Pw_tot_b.append(max(pw_tot, 1e-5))
                Ew_comp_b.append(max(ecomp_tot, 1e-5))
                Ew_comp_mag_b.append(max(ecomp_mag, 1e-5))
                CB_b.append(cb)
                zp_b.append(np.sqrt(zp2))
                zm_b.append(np.sqrt(zm2))
                sc_b.append(sc)
                sr_b.append(sr)
                dB_B0_b.append(np.sqrt(dB2) / B0m)

        if not Ew_els_b:
            return None, "no_fluctuation_blocks"

        np_m3_med = (ne_med / ne_rat) * 1e6
        VA_med = (B_med * 1e-9) / np.sqrt(MU0 * np_m3_med * m_eff) / 1e3
        t_mid = float(np.median(tv))
        yr_val = 1970.0 + t_mid / (365.25 * 86400.0)
        beta_p = (np_m3_med * Tp_med * E_CHG) / ((B_med * 1e-9) ** 2 / (2.0 * MU0))
        beta_e = (
            (ne_med * 1e6 * Te_med * E_CHG) / ((B_med * 1e-9) ** 2 / (2.0 * MU0))
            if Te_med is not None else None
        )

        rec = {
            "r": round(r_med, 6), "year": round(yr_val, 6),
            "vr": round(vr_med, 4), "ne": round(ne_med, 4), "fov": round(fov, 6),
            "sqtn_cov": round(sqtn_cov, 4),
            "Te": round(Te_med, 4) if Te_med is not None else None,
            "Tp": round(Tp_med, 4), "Tpar": round(Tpar_med, 4), "Tperp": round(Tperp_med, 4),
            "Tani": round(Tperp_med / Tpar_med, 6),
            "Ta": round(Ta_med, 4) if Ta_med is not None else None,
            "fa": round(fa_med, 6) if fa_med is not None else None,
            "dva": round(dva_med, 4) if dva_med is not None else None,
            "B": round(B_med, 4), "Br": round(Br_med, 4), "cos_th": round(cos_th_med, 6),
            "VA": round(VA_med, 4), "MA": round(vr_med / VA_med, 6),
            "beta_p": round(beta_p, 6),
            "beta_e": round(beta_e, 6) if beta_e is not None else None,
            "Ew_els": round(float(np.median(Ew_els_b)), 6),
            "Ew_dak": round(float(np.median(Ew_dak_b)), 6),
            "Pw_perp_eV": round(float(np.median(Pw_perp_b)), 6),
            "Pw_tot_eV": round(float(np.median(Pw_tot_b)), 6),
            "Ew_comp": round(float(np.median(Ew_comp_b)), 6),
            "Ew_comp_mag": round(float(np.median(Ew_comp_mag_b)), 6),
            "CB": round(float(np.median(CB_b)), 6),
            "zp": round(float(np.median(zp_b)), 4), "zm": round(float(np.median(zm_b)), 4),
            "sc": round(float(np.median(sc_b)), 6), "sr": round(float(np.median(sr_b)), 6),
            "dB_B0": round(float(np.median(dB_B0_b)), 6),
            "win_sec": round(win_sec, 3), "n_blocks": int(len(Ew_els_b)),
            "n_spi_samples": int(np.sum(valid)),
            "sqtn_src": sq_src,
            "source_files": sorted(set(f_spi + (f_spia or []) + (f_sq or []))),
        }
        return rec, "OK"

    all_hcs_cores = [(parse_utc(ti), parse_utc(tf)) for num, _, ti, tf, _ in FARGETTE_FULL if num != 14]
    all_hcs_cores += [(parse_utc(ti), parse_utc(tf)) for _, _, ti, tf in E22_E23_HCS]
    excl_10m = [(c0 - 600.0, c1 + 600.0) for c0, c1 in all_hcs_cores]

    def subtract_intervals(base_list, excl_list):
        res = list(base_list)
        for e0, e1 in excl_list:
            nxt = []
            for a0, a1 in res:
                if e1 <= a0 or e0 >= a1:
                    nxt.append((a0, a1))
                else:
                    if a0 < e0:
                        nxt.append((a0, e0))
                    if e1 < a1:
                        nxt.append((e1, a1))
            res = nxt
        return [(a0, a1) for a0, a1 in res if (a1 - a0) >= 600.0]

    sb_tau, sb_3600, cores, rejected = [], [], [], []

    for num, enc_s, ti, tf, jet in FARGETTE_FULL:
        eid = f"F{num:02d}_{enc_s}"
        enc_num = int(enc_s[1:])
        if num == 14:
            rejected.append({
                "id": eid, "group": "SB", "enc_num": enc_num, "core_utc": [ti, tf],
                "reason": "CME-disturbed event #14 (Fargette+2025 Sec. 4; Phan+2025)",
            })
            continue
        c0, c1 = parse_utc(ti), parse_utc(tf)
        flanks = subtract_intervals([(c0 - 7200.0, c0 - 600.0), (c1 + 600.0, c1 + 7200.0)], excl_10m)
        rec, st = reduce_psp_window(flanks, fixed_win_sec=None)
        if rec is None:
            rejected.append({
                "id": eid, "group": "SB", "enc_num": enc_num, "core_utc": [ti, tf],
                "flank_windows_utc": [[fmt_utc(a), fmt_utc(b)] for a, b in flanks],
                "reason": st,
            })
            continue
        if not (0.55 <= rec["fov"] <= 1.45):
            rejected.append({
                "id": eid, "group": "SB", "enc_num": enc_num, "core_utc": [ti, tf],
                "flank_windows_utc": [[fmt_utc(a), fmt_utc(b)] for a, b in flanks],
                "fov": rec["fov"],
                "reason": f"SPAN-I FOV out of [0.55, 1.45] (fov={rec['fov']:.3f})",
            })
            continue
        rec["id"] = eid
        rec["src"] = "Fargette2025"
        rec["enc_num"] = enc_num
        rec["jet"] = jet
        rec["core_utc"] = [ti, tf]
        rec["flank_windows_utc"] = [[fmt_utc(a), fmt_utc(b)] for a, b in flanks]
        rec["selection_rule"] = "Fargette+2025 non-CME HCS flanks +-[10,120]min (trimmed for adjacent cores), 0.55<=fov<=1.45"
        sb_tau.append(rec)

        rec36, _ = reduce_psp_window(flanks, fixed_win_sec=3600.0)
        if rec36 is not None:
            rec36["id"] = eid
            rec36["src"] = "Fargette2025"
            rec36["enc_num"] = enc_num
            rec36["jet"] = jet
            rec36["core_utc"] = [ti, tf]
            rec36["flank_windows_utc"] = rec["flank_windows_utc"]
            sb_3600.append(rec36)

        # Direct HCS core audit
        all_d = set(days_in_range(c0, c1))
        spi, _ = load_days(
            "spi0", all_d,
            {"Epoch", "DENS", "TEMP", "T_TENSOR_INST", "VEL_RTN_SUN", "MAGF_SC", "MAGF_INST", "QUAT_SC_TO_RTN", "SUN_DIST"},
        )
        sq, _ = load_days("sq12", all_d, {"Epoch", "electron_density", "electron_core_temperature"})
        if sq is None:
            sq, _ = load_days("sq34", all_d, {"Epoch", "electron_density", "electron_core_temperature"})
        t_s2 = tt2000_to_unix(spi["Epoch"])
        mc = (
            (t_s2 >= c0) & (t_s2 <= c1)
            & (spi["DENS"] > 0) & (spi["TEMP"] > 0)
            & np.all(np.isfinite(spi["VEL_RTN_SUN"]), axis=1)
            & np.all(np.isfinite(spi["T_TENSOR_INST"]), axis=1)
            & (np.linalg.norm(spi["MAGF_INST"], axis=1) > 0.1)
        )
        if np.sum(mc) >= 3:
            B_c_vec = quat_rotate(spi["QUAT_SC_TO_RTN"][mc], spi["MAGF_SC"][mc])
            B_c = float(np.median(np.linalg.norm(B_c_vec, axis=1)))
            vr_arr_c = spi["VEL_RTN_SUN"][mc, 0]
            vr_c = float(np.median(vr_arr_c))
            vr_pk = float(np.percentile(vr_arr_c, 5) if jet == "-" else np.percentile(vr_arr_c, 95))
            Tp_c = float(np.median(spi["TEMP"][mc]))
            Bi = spi["MAGF_INST"][mc]
            bh = Bi / np.linalg.norm(Bi, axis=1, keepdims=True)
            Ti = spi["T_TENSOR_INST"][mc]
            Tpa_c = (
                Ti[:, 0] * bh[:, 0] ** 2 + Ti[:, 1] * bh[:, 1] ** 2 + Ti[:, 2] * bh[:, 2] ** 2
                + 2.0 * (Ti[:, 3] * bh[:, 0] * bh[:, 1] + Ti[:, 4] * bh[:, 0] * bh[:, 2] + Ti[:, 5] * bh[:, 1] * bh[:, 2])
            )
            Tpr_c = 0.5 * ((Ti[:, 0] + Ti[:, 1] + Ti[:, 2]) - Tpa_c)
            ne_c = float(np.median(spi["DENS"][mc])) * 1.04
            Te_c = None
            if sq is not None:
                tsqc = tt2000_to_unix(sq["Epoch"])
                msqc = (tsqc >= c0) & (tsqc <= c1) & np.isfinite(sq["electron_density"]) & (sq["electron_density"] > 0)
                if np.sum(msqc) >= 3:
                    ne_c = float(np.median(sq["electron_density"][msqc]))
                mtec = (tsqc >= c0) & (tsqc <= c1) & np.isfinite(sq["electron_core_temperature"]) & (sq["electron_core_temperature"] > 1.0)
                if np.sum(mtec) >= 3:
                    Te_c = float(np.median(sq["electron_core_temperature"][mtec]))
            cores.append({
                "id": eid, "enc_num": enc_num, "jet": jet, "r": rec["r"], "dur_s": round(c1 - c0, 1),
                "core_utc": [ti, tf], "flank_windows_utc": rec["flank_windows_utc"],
                "vr_c": round(vr_c, 4), "vr_f": rec["vr"], "vr_pk": round(vr_pk, 4),
                "ne_c": round(ne_c, 4), "ne_f": rec["ne"],
                "Tp_c": round(Tp_c, 4), "Tp_f": rec["Tp"],
                "Tpar_c": round(float(np.median(Tpa_c[Tpa_c > 0])), 4), "Tpar_f": rec["Tpar"],
                "Tprp_c": round(float(np.median(Tpr_c[Tpr_c > 0])), 4), "Tprp_f": rec["Tperp"],
                "Te_c": round(Te_c, 4) if Te_c is not None else None, "Te_f": rec["Te"],
                "B_c": round(B_c, 4), "B_f": rec["B"],
            })

    # E22-E23 HCS crossings
    for eid, enc_num, ti, tf in E22_E23_HCS:
        c0, c1 = parse_utc(ti), parse_utc(tf)
        flanks = [(c0 - 7200.0, c0 - 600.0), (c1 + 600.0, c1 + 7200.0)]
        rec, st = reduce_psp_window(flanks, fixed_win_sec=None)
        if rec is None or not (0.55 <= rec["fov"] <= 1.45):
            rejected.append({
                "id": eid, "group": "SB", "enc_num": enc_num, "core_utc": [ti, tf],
                "reason": st if rec is None else f"fov={rec['fov']:.3f}",
            })
            continue
        rec["id"] = eid
        rec["src"] = "PSP_E22_E23"
        rec["enc_num"] = enc_num
        rec["jet"] = "?"
        rec["core_utc"] = [ti, tf]
        rec["flank_windows_utc"] = [[fmt_utc(a), fmt_utc(b)] for a, b in flanks]
        rec["selection_rule"] = "MAG_RTN_1MIN polarity-reversal HCS flanks +-[10,120]min, 0.55<=fov<=1.45"
        sb_tau.append(rec)
        rec36, _ = reduce_psp_window(flanks, fixed_win_sec=3600.0)
        if rec36 is not None:
            rec36["id"] = eid
            rec36["src"] = "PSP_E22_E23"
            rec36["enc_num"] = enc_num
            rec36["jet"] = "?"
            rec36["core_utc"] = [ti, tf]
            rec36["flank_windows_utc"] = rec["flank_windows_utc"]
            sb_3600.append(rec36)

    # E4 outbound streamer-belt days
    for eid, enc_num, s0, s1 in E4_SB_DAYS:
        a0, a1 = parse_utc(s0), parse_utc(s1)
        rec, st = reduce_psp_window([(a0, a1)], fixed_win_sec=None)
        if rec is None or not (0.55 <= rec["fov"] <= 1.45):
            rejected.append({
                "id": eid, "group": "SB", "enc_num": enc_num, "window_utc": [s0, s1],
                "reason": st if rec is None else f"fov={rec['fov']:.3f}",
            })
            continue
        rec["id"] = eid
        rec["src"] = "PSP_E4_Chen2021"
        rec["enc_num"] = enc_num
        rec["jet"] = "SB"
        rec["core_utc"] = None
        rec["flank_windows_utc"] = [[s0, s1]]
        rec["selection_rule"] = "Chen+2021 PSP E4 outbound streamer belt (DOY 30-34, |phi_HCS|<4 deg), 0.55<=fov<=1.45"
        sb_tau.append(rec)
        rec36, _ = reduce_psp_window([(a0, a1)], fixed_win_sec=3600.0)
        if rec36 is not None:
            rec36["id"] = eid
            rec36["src"] = "PSP_E4_Chen2021"
            rec36["enc_num"] = enc_num
            rec36["jet"] = "SB"
            rec36["core_utc"] = None
            rec36["flank_windows_utc"] = [[s0, s1]]
            sb_3600.append(rec36)

    # Strictly unipolar Open-Field Control candidates
    all_hcs_ref = [(parse_utc(ti), parse_utc(tf)) for _, _, ti, tf, _ in FARGETTE_FULL]
    all_hcs_ref += [(parse_utc(ti), parse_utc(tf)) for ti, tf in FARGETTE_PARTIALS]
    all_hcs_ref += [(parse_utc(ti), parse_utc(tf)) for _, _, ti, tf in E22_E23_HCS]

    op_tau, op_3600 = [], []
    for cid, enc_num, s0, s1, src in OPEN_CANDIDATES:
        a0, a1 = parse_utc(s0), parse_utc(s1)
        min_dt_h = min(max(0.0, max(c0 - a1, a0 - c1)) / 3600.0 for c0, c1 in all_hcs_ref)
        g_days = days_in_range(a0 - 12 * 3600.0, a1 + 12 * 3600.0)
        mag_g, _ = load_days("mag1", g_days, {"epoch_mag_RTN_1min", "psp_fld_l2_mag_RTN_1min"})
        tm = tt2000_to_unix(mag_g["epoch_mag_RTN_1min"])
        Bm = mag_g["psp_fld_l2_mag_RTN_1min"]
        mg = np.all(np.isfinite(Bm), axis=1) & (np.abs(Bm[:, 0]) < 1e5)
        tm, br = tm[mg], Bm[mg, 0]
        in_w = (tm >= a0) & (tm <= a1)
        dom_sgn = 1 if float(np.median(br[in_w])) >= 0 else -1
        meds = [
            float(np.median(br[(tm >= tc - 3600.0) & (tm < tc + 3600.0)]))
            for tc in np.arange(a0 - 11 * 3600.0, a1 + 11 * 3600.0, 1200.0)
            if np.sum((tm >= tc - 3600.0) & (tm < tc + 3600.0)) >= 20
        ]
        unipol_ok = bool(len(meds) > 0 and all(np.sign(m) == dom_sgn for m in meds))
        win_dom_frac = float(np.mean(np.sign(br[in_w]) == dom_sgn))

        if min_dt_h < 12.0 or not unipol_ok:
            rejected.append({
                "id": cid, "group": "Open", "enc_num": enc_num, "window_utc": [s0, s1],
                "min_dt_hcs_hr": round(min_dt_h, 2), "unipol_ok": unipol_ok,
                "reason": "failed_hcs_separation_or_unipolarity",
            })
            continue
        rec, st = reduce_psp_window([(a0, a1)], fixed_win_sec=None)
        if rec is None or not (0.55 <= rec["fov"] <= 1.45):
            rejected.append({
                "id": cid, "group": "Open", "enc_num": enc_num, "window_utc": [s0, s1],
                "fov": rec["fov"] if rec else None,
                "reason": st if rec is None else f"fov_out_of_range({rec['fov']:.3f})",
            })
            continue
        rec["id"] = cid
        rec["src"] = src
        rec["enc_num"] = enc_num
        rec["window_utc"] = [s0, s1]
        rec["polarity"] = dom_sgn
        rec["min_dt_hcs_hr"] = round(min_dt_h, 2)
        rec["guard_2h_unipolar_12h"] = unipol_ok
        rec["win_1min_dom_polarity_frac"] = round(win_dom_frac, 4)
        rec["selection_rule"] = (
            "Unipolar 2h-median Br across +-12h guard band, >=12h from all Fargette+2025 full/partial "
            "& E22/E23 HCS crossings, non-overlapping, 0.55<=fov<=1.45"
        )
        op_tau.append(rec)

        rec36, _ = reduce_psp_window([(a0, a1)], fixed_win_sec=3600.0)
        if rec36 is not None:
            rec36["id"] = cid
            rec36["src"] = src
            rec36["enc_num"] = enc_num
            rec36["window_utc"] = [s0, s1]
            op_3600.append(rec36)

    sb_tau.sort(key=lambda x: x["r"])
    sb_3600.sort(key=lambda x: x["r"])
    op_tau.sort(key=lambda x: x["r"])
    op_3600.sort(key=lambda x: x["r"])
    cores.sort(key=lambda x: x["r"])

    used_psp_files = sorted(set(
        fn for grp in (sb_tau, op_tau) for x in grp for fn in x.get("source_files", [])
    ))
    return {
        "psp_streamer_belt_tau_inj": sb_tau,
        "psp_streamer_belt_3600s": sb_3600,
        "psp_open_field_tau_inj": op_tau,
        "psp_open_field_3600s": op_3600,
        "psp_hcs_cores": cores,
        "instrument_checks": inst_checks,
        "rejected_intervals": rejected,
        "_used_files": used_psp_files,
    }


# ==============================================================================
# STAGE 2: WIND 1 AU (2022-2024) & SOLAR ORBITER OUTER HCS (2021-2025)
# ==============================================================================
def run_stage2_outer(cache_root, offline_cache=False, workers=12, source="archives"):
    cache_amda = os.path.join(cache_root, "amda")
    cache_wind = os.path.join(cache_root, "wind")
    cache_solo = os.path.join(cache_root, "solo")
    wind_base = WIND_ELM2_BASES.get(source, WIND_ELM2_BASES["archives"])
    for d in (cache_amda, cache_wind, cache_solo):
        os.makedirs(d, exist_ok=True)

    def fetch_amda_csv(dataset_id, tmin, tmax, params, cache_name):
        outp = os.path.join(cache_amda, cache_name)
        if not os.path.exists(outp):
            if offline_cache:
                raise FileNotFoundError(f"Offline cache missing {outp}")
            url = "https://amda.irap.omp.eu/service/hapi/data?" + urllib.parse.urlencode({
                "id": dataset_id, "time.min": tmin, "time.max": tmax, "parameters": params,
            })
            with urllib.request.urlopen(url, timeout=60) as resp:
                txt = resp.read().decode()
            with open(outp, "w") as fh:
                fh.write(txt)
        with open(outp, "r") as fh:
            return fh.read()

    # --- 2A: Contemporaneous Wind 2022-2024 1 AU HCS Crossings (OMNI + wi_elm2_3dp) ---
    txt_omni = fetch_amda_csv(
        "omni-hour-all", "2022-01-01T00:00:00Z", "2025-01-01T00:00:00Z",
        "omni_imf_mag,omni_imf,omni_sw_n,omni_sw_t,omni_sw_v", "omni_2022_2024.csv",
    )
    ts, bm, bx, np_a, tp_K, vp = [], [], [], [], [], []
    for line in txt_omni.splitlines():
        if not line.strip():
            continue
        parts = line.split(",")
        if len(parts) < 8:
            continue
        try:
            vals = [float(x) for x in parts[1:8]]
        except ValueError:
            continue
        ts.append(parse_utc(parts[0]))
        bm.append(vals[0] if vals[0] > -1e20 else np.nan)
        bx.append(vals[1] if vals[1] > -1e20 else np.nan)
        np_a.append(vals[4] if vals[4] > 0 else np.nan)
        tp_K.append(vals[5] if vals[5] > 0 else np.nan)
        vp.append(vals[6] if vals[6] > 100 else np.nan)
    ts = np.array(ts)
    bm = np.array(bm)
    bx = np.array(bx)
    np_a = np.array(np_a)
    tp_K = np.array(tp_K)
    vp = np.array(vp)

    raw_cands = []
    for i in range(12, len(ts) - 12):
        pre = bx[i - 12:i]
        post = bx[i + 1:i + 13]
        bpre = bm[i - 12:i]
        bpost = bm[i + 1:i + 13]
        if np.sum(np.isfinite(pre)) < 8 or np.sum(np.isfinite(post)) < 8:
            continue
        m_pre = float(np.nanmedian(pre))
        m_post = float(np.nanmedian(post))
        if m_pre * m_post >= 0:
            continue
        if abs(m_pre) < 0.35 * float(np.nanmedian(bpre)) or abs(m_post) < 0.35 * float(np.nanmedian(bpost)):
            continue
        v_fl = np.concatenate([vp[i - 6:i], vp[i + 1:i + 7]])
        if np.sum(np.isfinite(v_fl)) < 6 or float(np.nanmedian(v_fl)) > 450.0:
            continue
        raw_cands.append((i, abs(bx[i]) if np.isfinite(bx[i]) else 999.0))

    wind_sel = []
    for idx, abx in raw_cands:
        if not wind_sel or (ts[idx] - ts[wind_sel[-1][0]]) >= 120 * 3600.0:
            wind_sel.append((idx, abx))
        elif abx < wind_sel[-1][1]:
            wind_sel[-1] = (idx, abx)

    # Scan cached Wind elm2 CDFs; download any missing
    wind_local = {}
    for fn in sorted(os.listdir(cache_wind)):
        m = re.search(r"wi_elm2_3dp_(\d{8})_v\d+\.cdf$", fn)
        if m:
            wind_local[m.group(1)] = os.path.join(cache_wind, fn)

    need_w_days = set()
    for idx, _ in wind_sel:
        tc = ts[idx]
        for dt_h in (-6, 0, +6):
            need_w_days.add(
                datetime.datetime.fromtimestamp(tc + dt_h * 3600.0, tz=datetime.timezone.utc).strftime("%Y%m%d")
            )
    miss_w = sorted(d for d in need_w_days if d not in wind_local)
    if miss_w and not offline_cache:
        yr_html = {}
        for yr in sorted(set(d[:4] for d in miss_w)):
            try:
                with urllib.request.urlopen(f"{wind_base}/{yr}/", timeout=20) as resp:
                    yr_html[yr] = resp.read().decode()
            except Exception:
                yr_html[yr] = ""

        def dl_w(d):
            yr = d[:4]
            matches = sorted(set(re.findall(r'href="([^"]*' + d + r'[^"]*\.cdf)"', yr_html.get(yr, ""))))
            if not matches:
                return None
            fn = matches[-1]
            outp = os.path.join(cache_wind, fn)
            tmp = outp + ".part"
            try:
                urllib.request.urlretrieve(f"{wind_base}/{yr}/{fn}", tmp)
                os.replace(tmp, outp)
                return d, outp
            except Exception:
                if os.path.exists(tmp):
                    os.remove(tmp)
                return None

        with ThreadPoolExecutor(max_workers=workers) as ex:
            for r in ex.map(dl_w, miss_w):
                if r:
                    wind_local[r[0]] = r[1]

    wind_22_24 = []
    for k_i, (idx, _) in enumerate(wind_sel):
        tc = ts[idx]
        flanks = [(tc - 6 * 3600.0, tc - 1800.0), (tc + 1800.0, tc + 6 * 3600.0)]
        days = sorted(set(
            datetime.datetime.fromtimestamp(t, tz=datetime.timezone.utc).strftime("%Y%m%d")
            for a, b in flanks for t in (a, b)
        ))
        req_keys = ("TIME", "VALID", "DENSITY", "AVGTEMP", "MAGT3", "VELOCITY", "MAGF", "PTENS", "EFLUX")
        chunks = {k: [] for k in req_keys}
        used_files = []
        for d in days:
            p = wind_local.get(d)
            if not p:
                continue
            vs = read_cdf(p, set(req_keys))
            if not all(k in vs for k in req_keys):
                continue
            used_files.append(os.path.basename(p))
            for k in req_keys:
                chunks[k].append(vs[k])
        if not chunks["TIME"]:
            continue
        vs = {k: np.concatenate(chunks[k], axis=0) for k in req_keys}
        t_e = vs["TIME"]
        mf = ((t_e >= flanks[0][0]) & (t_e <= flanks[0][1])) | ((t_e >= flanks[1][0]) & (t_e <= flanks[1][1]))
        ok = (
            mf & (vs["VALID"] == 1)
            & np.isfinite(vs["DENSITY"]) & (vs["DENSITY"] > 0.2) & (vs["DENSITY"] < 200.0)
            & np.isfinite(vs["AVGTEMP"]) & (vs["AVGTEMP"] > 2.0) & (vs["AVGTEMP"] < 80.0)
            & np.all(np.isfinite(vs["MAGT3"]), axis=1) & np.all(np.isfinite(vs["MAGF"]), axis=1)
            & np.all(np.isfinite(vs["EFLUX"]), axis=1) & np.all(np.isfinite(vs["PTENS"]), axis=1)
            & np.all(np.isfinite(vs["VELOCITY"]), axis=1)
        )
        if np.sum(ok) < 20:
            continue
        ne = vs["DENSITY"][ok]
        te = vs["AVGTEMP"][ok]
        mt = vs["MAGT3"][ok]
        vel = vs["VELOCITY"][ok]
        magf = vs["MAGF"][ok]
        eflux = vs["EFLUX"][ok]
        ptens = vs["PTENS"][ok]
        bmag = np.linalg.norm(magf, axis=1)
        bhat = magf / np.maximum(bmag[:, None], 1e-6)
        U_int = 0.5 * (ptens[:, 0] + ptens[:, 1] + ptens[:, 2])
        Pv = np.column_stack([
            ptens[:, 0] * vel[:, 0] + ptens[:, 3] * vel[:, 1] + ptens[:, 4] * vel[:, 2],
            ptens[:, 3] * vel[:, 0] + ptens[:, 1] * vel[:, 1] + ptens[:, 5] * vel[:, 2],
            ptens[:, 4] * vel[:, 0] + ptens[:, 5] * vel[:, 1] + ptens[:, 2] * vel[:, 2],
        ]) * 1e5
        q_vec = eflux - U_int[:, None] * vel * 1e5 - Pv
        q_mag = np.linalg.norm(q_vec, axis=1)
        q_par = np.abs(np.sum(q_vec * bhat, axis=1))
        cos_qb = q_par / np.maximum(q_mag, 1e-30)
        q_par_Wm2 = q_par * (E_CHG * 1e4)
        q_rad_Wm2 = np.abs(q_vec[:, 0]) * (E_CHG * 1e4)
        v_the = np.sqrt(2.0 * te * E_CHG / ME)
        Q0_Wm2 = 1.5 * (ne * 1e6) * (te * E_CHG) * v_the

        m_o = ((ts >= flanks[0][0]) & (ts <= flanks[0][1])) | ((ts >= flanks[1][0]) & (ts <= flanks[1][1]))
        v_o = float(np.nanmedian(vp[m_o]))
        n_o = float(np.nanmedian(np_a[m_o]))
        Tp_eV = float(np.nanmedian(tp_K[m_o])) * KB / E_CHG
        B_o = float(np.nanmedian(bm[m_o]))
        if not (np.isfinite(v_o) and np.isfinite(Tp_eV) and np.isfinite(B_o) and B_o > 0.5):
            continue
        Eq_par = float(np.median(q_par_Wm2 / ((ne * 1e6) * (v_o * 1e3) * E_CHG)))
        Eq_rad = float(np.median(q_rad_Wm2 / ((ne * 1e6) * (v_o * 1e3) * E_CHG)))
        q_med = float(np.median(q_par_Wm2))
        q_rad_med = float(np.median(q_rad_Wm2))
        beta_e = float(np.median(((ne * 1e6) * (te * E_CHG)) / ((bmag * 1e-9) ** 2 / (2.0 * MU0))))
        cos_b_rad = float(np.median(np.abs(magf[:, 0]) / np.maximum(bmag, 1e-6)))
        wind_22_24.append({
            "id": f"wind_sc25_{len(wind_22_24) + 1:02d}",
            "crossing_utc": fmt_utc(tc),
            "flank_windows_utc": [[fmt_utc(a), fmt_utc(b)] for a, b in flanks],
            "v": round(v_o, 2), "n_omni": round(n_o, 3), "Tp_eV": round(Tp_eV, 4), "B": round(B_o, 3),
            "Ne": round(float(np.median(ne)), 3),
            "Te_tot_eV": round(float(np.median(te)), 4),
            "Te_par_eV": round(float(np.median(mt[:, 2])), 4),
            "Te_perp_eV": round(float(np.median(0.5 * (mt[:, 0] + mt[:, 1]))), 4),
            "q_par_Wm2": float(f"{q_med:.4e}"),
            "q_rad_Wm2": float(f"{q_rad_med:.4e}"),
            "q_par_r2_1Rs_Wm2": round(q_med * (AU_RS ** 2), 4),
            "q_rad_r2_1Rs_Wm2": round(q_rad_med * (AU_RS ** 2), 4),
            "Eq_par_eV_per_e": round(Eq_par, 4),
            "Eq_rad_eV_per_e": round(Eq_rad, 4),
            "q_over_Q0": round(float(np.median(q_par_Wm2 / Q0_Wm2)), 5),
            "beta_e": round(beta_e, 4),
            "cos_qB": round(float(np.median(cos_qb)), 4),
            "cos_Br_B": round(cos_b_rad, 4),
            "n_samples": int(np.sum(ok)),
            "source_files": sorted(set(used_files)),
        })

    # --- 2B: Solar Orbiter Outer HCS (2021-2025) & Rivera+2025 E11 Benchmark ---
    orb_txt = fetch_amda_csv(
        "so-orb-all", "2021-01-01T00:00:00Z", "2026-01-01T00:00:00Z", "so_r_sun", "so_orb_2021_2025.csv"
    )
    t_orb, r_orb_rs = [], []
    for line in orb_txt.splitlines():
        if not line.strip():
            continue
        p = line.split(",")
        try:
            r_au = float(p[1])
            if r_au > 0.1:
                t_orb.append(parse_utc(p[0]))
                r_orb_rs.append(r_au * AU_RS)
        except Exception:
            continue
    t_orb = np.array(t_orb)
    r_orb_rs = np.array(r_orb_rs)

    def dl_somag(c):
        return c[2], fetch_amda_csv("so-mag-1min", c[0], c[1], "solo_b_rtn,solo_b_rtn_tot", c[2])

    mag_txts = {}
    with ThreadPoolExecutor(max_workers=min(6, workers)) as ex:
        for fn, txt in ex.map(dl_somag, SOLO_MAG_CHUNKS):
            mag_txts[fn] = txt

    hr_br, hr_bm = {}, {}
    for _, _, fn in SOLO_MAG_CHUNKS:
        for line in mag_txts[fn].splitlines():
            if not line.strip():
                continue
            p = line.split(",")
            if len(p) < 5:
                continue
            try:
                br = float(p[1])
                bm_v = float(p[4])
                if abs(br) > 1e5 or bm_v <= 0 or bm_v > 1e5:
                    continue
                t = parse_utc(p[0])
                h = int(t // 3600)
                hr_br.setdefault(h, []).append(br)
                hr_bm.setdefault(h, []).append(bm_v)
            except Exception:
                continue

    hrs = sorted(hr_br.keys())
    h_min, h_max = hrs[0], hrs[-1]
    n_h = h_max - h_min + 1
    br_h = np.full(n_h, np.nan)
    bm_h = np.full(n_h, np.nan)
    for h in hrs:
        br_h[h - h_min] = float(np.median(hr_br[h]))
        bm_h[h - h_min] = float(np.median(hr_bm[h]))
    ts_h = (np.arange(n_h) + h_min + 0.5) * 3600.0
    r_h = np.interp(ts_h, t_orb, r_orb_rs)

    raw_so = []
    for i in range(12, n_h - 12):
        pre = br_h[i - 12:i]
        post = br_h[i + 1:i + 13]
        bpre = bm_h[i - 12:i]
        bpost = bm_h[i + 1:i + 13]
        if np.sum(np.isfinite(pre)) < 8 or np.sum(np.isfinite(post)) < 8:
            continue
        mp0 = float(np.nanmedian(pre))
        mp1 = float(np.nanmedian(post))
        if mp0 * mp1 >= 0:
            continue
        if abs(mp0) < 0.30 * float(np.nanmedian(bpre)) or abs(mp1) < 0.30 * float(np.nanmedian(bpost)):
            continue
        raw_so.append((i, abs(br_h[i]) if np.isfinite(br_h[i]) else 999.0))

    so_crossings = []
    for idx, abr in raw_so:
        if not so_crossings or (ts_h[idx] - ts_h[so_crossings[-1][0]]) >= 72 * 3600.0:
            so_crossings.append((idx, abr))
        elif abr < so_crossings[-1][1]:
            so_crossings[-1] = (idx, abr)

    # Scan cached ESA SOAR CDFs
    soar_files = {}
    for fn in sorted(os.listdir(cache_solo)):
        if not fn.endswith(".cdf"):
            continue
        m = re.match(r"^(pas|mag)_(\d{8})_", fn)
        if m:
            soar_files[(m.group(1), m.group(2))] = os.path.join(cache_solo, fn)

    need_pas_days = {"20220228", "20220301", "20220302"}
    need_mag_days = {"20220228", "20220301", "20220302"}
    cand_so = []
    for idx, _ in so_crossings:
        tc = ts_h[idx]
        flank_days = sorted(set(
            datetime.datetime.fromtimestamp(t, tz=datetime.timezone.utc).strftime("%Y%m%d")
            for t in (tc - 6 * 3600.0, tc, tc + 6 * 3600.0)
        ))
        tr_days = sorted(set(
            datetime.datetime.fromtimestamp(tc + h * 3600.0, tz=datetime.timezone.utc).strftime("%Y%m%d")
            for h in range(6, 55, 12)
        ))
        cand_so.append((idx, tc, flank_days, tr_days))
        need_pas_days.update(flank_days)
        need_pas_days.update(tr_days)
        need_mag_days.update(flank_days)

    missing_soar = (
        [("pas", d) for d in sorted(need_pas_days) if ("pas", d) not in soar_files]
        + [("mag", d) for d in sorted(need_mag_days) if ("mag", d) not in soar_files]
    )
    if missing_soar and not offline_cache:
        def query_soar_catalog(descriptor):
            q = (
                f"SELECT data_item_id,begin_time,filename FROM v_sc_data_item "
                f"WHERE descriptor='{descriptor}' AND begin_time>='2021-01-01T00:00:00' "
                f"AND begin_time<'2026-01-01T00:00:00'"
            )
            url = "https://soar.esac.esa.int/soar-sl-tap/tap/sync?" + urllib.parse.urlencode({
                "REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": q,
            })
            with urllib.request.urlopen(url, timeout=30) as resp:
                res = json.loads(resp.read().decode())
            by_day = {}
            for item_id, _, fn in res["data"]:
                m = re.search(r"(\d{8})", fn)
                if m:
                    d = m.group(1)
                    if d not in by_day or fn > by_day[d][1]:
                        by_day[d] = (item_id, fn)
            return by_day

        pas_cat = query_soar_catalog("swa-pas-grnd-mom")
        mag_cat = query_soar_catalog("mag-rtn-normal-1-minute")
        dl_tasks = []
        for kind, d in missing_soar:
            cat = pas_cat if kind == "pas" else mag_cat
            if d in cat:
                dl_tasks.append((kind, d, cat[d][0], cat[d][1]))

        def dl_soar_item(args):
            kind, d, item_id, fn = args
            outp = os.path.join(cache_solo, f"{kind}_{d}_{fn}")
            durl = "https://soar.esac.esa.int/soar-sl-tap/data?" + urllib.parse.urlencode({
                "retrieval_type": "PRODUCT", "product_type": "SCIENCE", "data_item_id": item_id,
            })
            tmp = outp + ".part"
            for _ in range(3):
                try:
                    urllib.request.urlretrieve(durl, tmp)
                    os.replace(tmp, outp)
                    return kind, d, outp, True
                except Exception:
                    if os.path.exists(tmp):
                        os.remove(tmp)
                    time.sleep(0.5)
            return kind, d, outp, False

        if dl_tasks:
            print(f"  [SolO] Downloading {len(dl_tasks)} missing ESA SOAR CDF files...")
            with ThreadPoolExecutor(max_workers=workers) as ex:
                for kind, d, outp, ok in ex.map(dl_soar_item, dl_tasks):
                    if ok:
                        soar_files[(kind, d)] = outp

    so_mem = {}

    def load_so(kind, day_list):
        vars_need = {"Epoch", "N", "V_RTN", "T"} if kind == "pas" else {"EPOCH", "B_RTN"}
        chunks = {v: [] for v in vars_need}
        used = []
        for d in sorted(set(day_list)):
            p = soar_files.get((kind, d))
            if not p:
                continue
            if p not in so_mem:
                try:
                    so_mem[p] = read_cdf(p, vars_need)
                except Exception:
                    so_mem[p] = {}
            vs = so_mem[p]
            if not all(v in vs for v in vars_need):
                continue
            used.append(os.path.basename(p))
            for v in vars_need:
                chunks[v].append(vs[v])
        if not chunks[next(iter(vars_need))]:
            return None, used
        return {v: np.concatenate(chunks[v], axis=0) for v in vars_need}, used

    # Rivera et al. (2025) E11 SolO benchmark (2022-02-28T13:30:00Z/16:00:00Z + trailing 48h)
    pas_e11, f_e11p = load_so("pas", ["20220228", "20220301", "20220302"])
    mag_e11, f_e11m = load_so("mag", ["20220228"])
    t_pe11 = tt2000_to_unix(pas_e11["Epoch"])
    t_me11 = tt2000_to_unix(mag_e11["EPOCH"])
    t0_e11 = parse_utc("2022-02-28T13:30:00Z")
    t1_e11 = parse_utc("2022-02-28T16:00:00Z")
    m_e11 = (
        (t_pe11 >= t0_e11) & (t_pe11 <= t1_e11)
        & (pas_e11["N"] > 0) & (pas_e11["N"] < 1e5) & (pas_e11["V_RTN"][:, 0] > 100.0)
    )
    m_tr11 = (
        (t_pe11 >= t1_e11) & (t_pe11 <= t1_e11 + 48 * 3600.0)
        & (pas_e11["V_RTN"][:, 0] > 100.0) & (pas_e11["V_RTN"][:, 0] < 1500.0)
    )
    mm_e11 = (
        (t_me11 >= t0_e11) & (t_me11 <= t1_e11)
        & np.all(np.isfinite(mag_e11["B_RTN"]), axis=1)
        & (np.abs(mag_e11["B_RTN"][:, 0]) < 1e4)
    )
    e11_bm = {
        "window_utc": "2022-02-28T13:30:00Z/2022-02-28T16:00:00Z",
        "trailing_48h_utc": "2022-02-28T16:00:00Z/2022-03-02T16:00:00Z",
        "n_pas_samples": int(np.sum(m_e11)),
        "np_mean": round(float(np.mean(pas_e11["N"][m_e11])), 6),
        "np_std": round(float(np.std(pas_e11["N"][m_e11])), 6),
        "vr_mean": round(float(np.mean(pas_e11["V_RTN"][m_e11, 0])), 6),
        "vr_std": round(float(np.std(pas_e11["V_RTN"][m_e11, 0])), 6),
        "Tp_eV_mean": round(float(np.mean(pas_e11["T"][m_e11])), 6),
        "Tp_MK_mean": round(float(np.mean(pas_e11["T"][m_e11]) * E_CHG / (KB * 1e6)), 6),
        "Br_mean": round(float(np.mean(mag_e11["B_RTN"][mm_e11, 0])), 6),
        "Br_std": round(float(np.std(mag_e11["B_RTN"][mm_e11, 0])), 6),
        "B_mean": round(float(np.mean(np.linalg.norm(mag_e11["B_RTN"][mm_e11], axis=1))), 6),
        "trailing_48h_v_p90": round(float(np.percentile(pas_e11["V_RTN"][m_tr11, 0], 90)), 2),
        "trailing_48h_v_max": round(float(np.max(pas_e11["V_RTN"][m_tr11, 0])), 2),
        "source_files": sorted(set(f_e11p + f_e11m)),
    }

    # Helper to compute SolO wave diagnostics at a given block scale
    m_eff = 1.08 * MP

    def calc_solo_waves(tg, Bg, Vg, Ng, flanks, win_sec):
        Ew_b, Ewd_b, Pwp_b, Ec_b, Ecm_b, CB_b, sc_b, dB_b = [], [], [], [], [], [], [], []
        for a0, a1 in flanks:
            for e0 in np.arange(a0, a1, win_sec):
                e1 = min(e0 + win_sec, a1)
                if (e1 - e0) < 0.5 * win_sec:
                    continue
                sel = (tg >= e0) & (tg < e1)
                if np.sum(sel) < 10:
                    continue
                Vb = Vg[sel]
                Bb = Bg[sel]
                npb = float(np.median(Ng[sel]))
                B0 = np.mean(Bb, axis=0)
                B0m = float(np.linalg.norm(B0))
                if B0m < 0.2:
                    continue
                bh0 = B0 / B0m
                dB = Bb - B0
                dV = Vb - np.mean(Vb, axis=0)
                np_m3 = npb * 1e6
                rho = np_m3 * m_eff
                db = (dB * 1e-9) / np.sqrt(MU0 * rho) / 1e3
                sgn = -1.0 if B0[0] >= 0 else +1.0
                zp = dV + sgn * db
                zm = dV - sgn * db
                zp2 = float(np.mean(np.sum(zp ** 2, axis=1)))
                zm2 = float(np.mean(np.sum(zm ** 2, axis=1)))
                dv2 = float(np.mean(np.sum(dV ** 2, axis=1)))
                db2 = float(np.mean(np.sum(db ** 2, axis=1)))
                VA = (B0m * 1e-9) / np.sqrt(MU0 * rho) / 1e3
                vrb = float(np.mean(Vb[:, 0]))
                cth = abs(B0[0]) / B0m
                ew_e = (
                    0.25 * m_eff
                    * (zp2 * (1.5 + VA * cth / max(vrb, 50.0)) + zm2 * (1.5 - VA * cth / max(vrb, 50.0)))
                    * 1e6 / E_CHG
                )
                dv_dot_db = float(np.mean(np.sum(dV * (sgn * db), axis=1)))
                ew_d = m_eff * (0.5 * dv2 + db2 + dv_dot_db * VA * cth / max(vrb, 50.0)) * 1e6 / E_CHG
                dB2 = float(np.mean(np.sum(dB ** 2, axis=1)))
                dB_perp2 = max(dB2 - float(np.mean(np.sum(dB * bh0, axis=1) ** 2)), 0.0)
                pw_p = (dB_perp2 * 1e-18 / (2.0 * MU0)) / (np_m3 * E_CHG)
                bm_a = np.linalg.norm(Bb, axis=1)
                dBm2 = float(np.mean((bm_a - np.mean(bm_a)) ** 2))
                cb = float(np.sqrt(dBm2 / max(dB2, 1e-12)))
                ecm = (dBm2 * 1e-18 / MU0) / (np_m3 * E_CHG)
                dv_par = np.sum(dV * bh0, axis=1)
                ec = ecm + 0.5 * m_eff * float(np.mean(dv_par ** 2)) * 1e6 / E_CHG
                sc = (zp2 - zm2) / max(zp2 + zm2, 1e-12)
                Ew_b.append(max(ew_e, 1e-4))
                Ewd_b.append(max(ew_d, 1e-4))
                Pwp_b.append(max(pw_p, 1e-5))
                Ec_b.append(max(ec, 1e-5))
                Ecm_b.append(max(ecm, 1e-5))
                CB_b.append(cb)
                sc_b.append(sc)
                dB_b.append(np.sqrt(dB2) / B0m)
        if len(Ew_b) < 2:
            return None
        return {
            "Ew_els": round(float(np.median(Ew_b)), 6),
            "Ew_dak": round(float(np.median(Ewd_b)), 6),
            "Pw_perp_eV": round(float(np.median(Pwp_b)), 6),
            "Ew_comp": round(float(np.median(Ec_b)), 6),
            "Ew_comp_mag": round(float(np.median(Ecm_b)), 6),
            "CB": round(float(np.median(CB_b)), 6),
            "sc": round(float(np.median(sc_b)), 6),
            "dB_B0": round(float(np.median(dB_b)), 6),
        }

    solo_outer, solo_hires = [], []
    for idx, tc, fdays, tdays in cand_so:
        if not (all(("pas", d) in soar_files for d in fdays) and all(("mag", d) in soar_files for d in fdays)):
            continue
        r_rs = float(r_h[idx])
        flanks = [(tc - 6 * 3600.0, tc - 1800.0), (tc + 1800.0, tc + 6 * 3600.0)]
        tr_win = (tc + 6 * 3600.0, tc + 54 * 3600.0)
        pas, fp = load_so("pas", fdays + tdays)
        mag, fm = load_so("mag", fdays)
        if pas is None or mag is None:
            continue
        tp_u = tt2000_to_unix(pas["Epoch"])
        tm_u = tt2000_to_unix(mag["EPOCH"])
        mf_p = ((tp_u >= flanks[0][0]) & (tp_u <= flanks[0][1])) | ((tp_u >= flanks[1][0]) & (tp_u <= flanks[1][1]))
        ok_p = (
            mf_p & (pas["N"] > 0.1) & (pas["N"] < 1e5)
            & (pas["T"] > 0.2) & (pas["T"] < 500.0)
            & (pas["V_RTN"][:, 0] > 100.0) & (pas["V_RTN"][:, 0] < 1200.0)
            & np.all(np.isfinite(pas["V_RTN"]), axis=1)
        )
        mf_m = ((tm_u >= flanks[0][0]) & (tm_u <= flanks[0][1])) | ((tm_u >= flanks[1][0]) & (tm_u <= flanks[1][1]))
        ok_m = mf_m & np.all(np.isfinite(mag["B_RTN"]), axis=1) & (np.abs(mag["B_RTN"][:, 0]) < 1e4)
        mt_tr = (tp_u >= tr_win[0]) & (tp_u <= tr_win[1]) & (pas["V_RTN"][:, 0] > 100.0) & (pas["V_RTN"][:, 0] < 1200.0)
        if np.sum(ok_p) < 50 or np.sum(ok_m) < 30 or np.sum(mt_tr) < 50:
            continue
        vr_m = float(np.median(pas["V_RTN"][ok_p, 0]))
        np_m = float(np.median(pas["N"][ok_p]))
        Tp_m = float(np.median(pas["T"][ok_p]))
        B_arr = mag["B_RTN"][ok_m]
        B_m = float(np.median(np.linalg.norm(B_arr, axis=1)))
        Br_m = float(np.median(np.abs(B_arr[:, 0])))
        v_tr48 = float(np.median(pas["V_RTN"][mt_tr, 0]))
        v_tr90 = float(np.percentile(pas["V_RTN"][mt_tr, 0], 90))
        P_tot_Pa = (np_m * 1e6 * Tp_m * E_CHG) + ((B_m * 1e-9) ** 2 / (2.0 * MU0))
        Ptot_r2 = P_tot_Pa * 1e9 * ((r_rs / AU_RS) ** 2)

        rec_o = {
            "id": f"solo_out_{len(solo_outer) + 1:03d}",
            "sc": "SolO",
            "crossing_utc": fmt_utc(tc),
            "flank_windows_utc": [[fmt_utc(a), fmt_utc(b)] for a, b in flanks],
            "trailing_48h_utc": [fmt_utc(tr_win[0]), fmt_utc(tr_win[1])],
            "t": round(tc, 1), "r": round(r_rs, 4),
            "vr": round(vr_m, 3), "np": round(np_m, 3), "Tp": round(Tp_m, 4),
            "bm": round(B_m, 3), "Br": round(Br_m, 3),
            "Ptot_r2": round(Ptot_r2, 6),
            "v_tr48": round(v_tr48, 2), "v_tr90": round(v_tr90, 2), "dv_tr": round(v_tr90 - vr_m, 2),
            "source_files": sorted(set(fp + fm)),
        }
        solo_outer.append(rec_o)

        t_grid = tm_u[ok_m]
        tp_ok = tp_u[ok_p]
        V_ok = pas["V_RTN"][ok_p]
        N_ok = pas["N"][ok_p]
        idx_near = np.clip(np.searchsorted(tp_ok, t_grid), 0, len(tp_ok) - 1)
        ok_g = np.abs(tp_ok[idx_near] - t_grid) < 90.0
        if np.sum(ok_g) >= 30:
            tg = t_grid[ok_g]
            Bg = B_arr[ok_g]
            Vg = np.column_stack([np.interp(tg, tp_ok, V_ok[:, i]) for i in range(3)])
            Ng = np.interp(tg, tp_ok, N_ok)
            w3600 = calc_solo_waves(tg, Bg, Vg, Ng, flanks, 3600.0)
            w1800 = calc_solo_waves(tg, Bg, Vg, Ng, flanks, 1800.0)
            win_tau = float(max(360.0, 1e4 * (r_rs / AU_RS)))
            wtau = calc_solo_waves(tg, Bg, Vg, Ng, flanks, win_tau)
            if w3600 is not None:
                rec_o.update(w3600)
                rec_o["win_sec"] = 3600.0
                if w1800 is not None:
                    rec_o["Ew_els_1800"] = w1800["Ew_els"]
                    rec_o["Pw_perp_1800"] = w1800["Pw_perp_eV"]
                if wtau is not None:
                    rec_o["Ew_els_tau"] = wtau["Ew_els"]
                    rec_o["Pw_perp_tau"] = wtau["Pw_perp_eV"]
                    rec_o["win_tau_sec"] = round(win_tau, 2)
                if v_tr48 <= 450.0:
                    hr_rec = {
                        "id": f"solo_hcs_{len(solo_hires) + 1:03d}",
                        "crossing_utc": rec_o["crossing_utc"],
                        "flank_windows_utc": rec_o["flank_windows_utc"],
                        "r": rec_o["r"], "vr": rec_o["vr"], "np": rec_o["np"], "Tp": rec_o["Tp"],
                        "B": rec_o["bm"], "Br": rec_o["Br"],
                        "v_tr48": rec_o["v_tr48"], "win_sec": 3600.0,
                    }
                    hr_rec.update(w3600)
                    if w1800 is not None:
                        hr_rec["Ew_els_1800"] = w1800["Ew_els"]
                        hr_rec["Pw_perp_1800"] = w1800["Pw_perp_eV"]
                    if wtau is not None:
                        hr_rec["Ew_els_tau"] = wtau["Ew_els"]
                        hr_rec["Pw_perp_tau"] = wtau["Pw_perp_eV"]
                        hr_rec["win_tau_sec"] = round(win_tau, 2)
                    solo_hires.append(hr_rec)

    solo_outer.sort(key=lambda x: x["t"])
    solo_hires.sort(key=lambda x: x["r"])
    used_outer_files = sorted(set(
        [fn for x in wind_22_24 for fn in x.get("source_files", [])]
        + [fn for x in solo_outer for fn in x.get("source_files", [])]
        + e11_bm.get("source_files", [])
    ))
    return {
        "solo_outer_hcs": solo_outer,
        "solo_hires_hcs": solo_hires,
        "solo_e11_rivera25_benchmark": e11_bm,
        "wind_1au_elm2_2022_2024": wind_22_24,
        "_used_files": used_outer_files,
    }


def write_interval_manifest(ds, out_csv):
    rows = []
    for x in ds["psp_streamer_belt_tau_inj"]:
        rows.append([
            "psp_streamer_belt", x["id"], x["src"], f"E{x['enc_num']}", f"{x['r']:.3f}",
            "/".join(x["core_utc"]) if x["core_utc"] else "",
            "; ".join(f"{a}/{b}" for a, b in x["flank_windows_utc"]),
            "INCLUDED", f"fov={x['fov']:.3f}; jet={x['jet']}; vr={x['vr']:.1f}",
        ])
    for x in ds["psp_open_field_tau_inj"]:
        rows.append([
            "psp_open_field", x["id"], x["src"], f"E{x['enc_num']}", f"{x['r']:.3f}",
            "", "/".join(x["window_utc"]),
            "INCLUDED",
            f"fov={x['fov']:.3f}; pol={x['polarity']:+d}; min_dt_hcs={x['min_dt_hcs_hr']:.1f}h; unipol_12h={x['guard_2h_unipolar_12h']}",
        ])
    for x in ds["psp_hcs_cores"]:
        rows.append([
            "psp_hcs_cores", x["id"], "Fargette2025", f"E{x['enc_num']}", f"{x['r']:.3f}",
            "/".join(x["core_utc"]),
            "; ".join(f"{a}/{b}" for a, b in x["flank_windows_utc"]),
            "INCLUDED", f"jet={x['jet']}; dur={x['dur_s']:.0f}s; vr_c={x['vr_c']:.1f}; vr_f={x['vr_f']:.1f}",
        ])
    for x in ds["rejected_intervals"]:
        w = x.get("flank_windows_utc") or ([x["window_utc"]] if "window_utc" in x else [])
        c = "/".join(x["core_utc"]) if x.get("core_utc") else ""
        rows.append([
            f"rejected_{x['group']}", x["id"], x["group"], f"E{x.get('enc_num', '')}", "",
            c, "; ".join(f"{a}/{b}" for a, b in w), "REJECTED", x["reason"],
        ])
    for x in ds["solo_outer_hcs"]:
        rows.append([
            "solo_outer_hcs", x["id"], "SolO_SOAR", x["crossing_utc"][:4], f"{x['r']:.2f}",
            x["crossing_utc"], "; ".join(f"{a}/{b}" for a, b in x["flank_windows_utc"]),
            "INCLUDED", f"vr={x['vr']:.1f}; Tp={x['Tp']:.2f}; v_tr48={x['v_tr48']:.1f}",
        ])
    bm = ds["solo_e11_rivera25_benchmark"]
    rows.append([
        "solo_e11_benchmark", "Rivera2025_E11_SolO", "SolO_SOAR", "2022", "124.7",
        bm["window_utc"], bm["trailing_48h_utc"],
        "BENCHMARK", f"vr={bm['vr_mean']:.1f}; np={bm['np_mean']:.2f}; tr48_p90={bm['trailing_48h_v_p90']:.1f}",
    ])
    for x in ds["wind_1au_elm2_2022_2024"]:
        rows.append([
            "wind_1au_2022_2024", x["id"], "Wind_3DP_ELM2", x["crossing_utc"][:4], "215.03",
            x["crossing_utc"], "; ".join(f"{a}/{b}" for a, b in x["flank_windows_utc"]),
            "INCLUDED", f"Te={x['Te_tot_eV']:.2f}; Eq_par={x['Eq_par_eV_per_e']:.2f}; cos_qB={x['cos_qB']:.3f}",
        ])
    with open(out_csv, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([
            "dataset", "id", "source", "enc_or_yr", "r_Rs",
            "core_or_crossing_utc", "windows_utc", "status", "metrics_or_reason",
        ])
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser(description="Download and reduce PC-004223 multi-mission solar wind dataset.")
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--cache-dir", default=os.path.join(here, "raw_cache"), help="Local cache for raw CDF/CSV files")
    ap.add_argument("--out-json", default=os.path.join(here, "pc4223_reduced_dataset.json"), help="Output reduced JSON path")
    ap.add_argument("--out-manifest", default=os.path.join(here, "interval_manifest.csv"), help="Output interval manifest CSV path")
    ap.add_argument("--source", choices=("archives", "cdaweb"), default="archives",
                    help="CDF mirror: official PI/ESA archives (default) or CDAWeb/SPDF HTTPS")
    ap.add_argument("--offline-cache", action="store_true", help="Read strictly from --cache-dir with zero network requests")
    ap.add_argument("--workers", type=int, default=12, help="Download worker threads (<=32)")
    args = ap.parse_args()
    workers = max(1, min(args.workers, 32))

    t0 = time.perf_counter()
    print("=== PC-004223 Reproducible Multi-Mission Reduction Pipeline ===")
    s1 = run_stage1_psp(os.path.join(args.cache_dir, "psp"), offline_cache=args.offline_cache, workers=workers, source=args.source)
    s2 = run_stage2_outer(args.cache_dir, offline_cache=args.offline_cache, workers=workers, source=args.source)

    used_all = sorted(set(s1.pop("_used_files") + s2.pop("_used_files")))
    file_list_sha256 = hashlib.sha256("\n".join(used_all).encode("utf-8")).hexdigest()

    dataset = {
        "schema_version": "pc4223_v2_reproducible_2026",
        "description": (
            "Reproducible multi-mission reduced dataset for PC-004223 with full ISO-8601 UTC windows, "
            "programmatic selection rules, rejection log, cleaned strictly unipolar PSP open-field control, "
            "Solar Orbiter L2 SWA-PAS+MAG outer HCS crossings (2021-2025), and contemporaneous Solar Cycle 25 "
            "Wind/3DP wi_elm2_3dp 1 AU electron heat-flux crossings (2022-2024)."
        ),
        "selection_rules": SELECTION_RULES,
        "provenance": {
            "generator_script": "download_and_reduce_data.py",
            "datasets": DATASET_PROVENANCE,
            "n_raw_files_referenced": len(used_all),
            "raw_file_list_sha256": file_list_sha256,
            "note_1998_2000_wind": (
                "Legacy 1998-2000 Wind WI_H0_SWE data from issue #11923 is superseded by contemporaneous "
                "2022-2024 Solar Cycle 25 Wind/3DP wi_elm2_3dp (N=60 HCS crossings) to eliminate the 25-year "
                "solar-cycle epoch gap; 1998-2000 wi_elm2_3dp v02 CDFs do not contain the EFLUX variable."
            ),
        },
        **s1,
        **s2,
    }

    with open(args.out_json, "w") as fh:
        json.dump(dataset, fh, indent=2, sort_keys=True, allow_nan=False)
    write_interval_manifest(dataset, args.out_manifest)

    with open(args.out_json, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    dt = time.perf_counter() - t0
    print(f"=== COMPLETE in {dt:.1f}s ===")
    print(f"  Output JSON    : {args.out_json} (SHA-256={sha})")
    print(f"  Output Manifest: {args.out_manifest}")
    print(
        f"  Counts: PSP_SB={len(dataset['psp_streamer_belt_tau_inj'])}, "
        f"PSP_Open={len(dataset['psp_open_field_tau_inj'])}, "
        f"PSP_Cores={len(dataset['psp_hcs_cores'])}, "
        f"Rejected={len(dataset['rejected_intervals'])}, "
        f"SolO_Outer={len(dataset['solo_outer_hcs'])}, "
        f"SolO_HiRes={len(dataset['solo_hires_hcs'])}, "
        f"Wind_2022_2024={len(dataset['wind_1au_elm2_2022_2024'])}"
    )


if __name__ == "__main__":
    main()
