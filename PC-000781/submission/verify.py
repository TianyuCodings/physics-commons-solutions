#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons problem PC-000781 (PC-781):
Quantitative mechanism of antigen discrimination by alpha-beta T cells (Revision 2).

Dependencies: Python 3 standard library + numpy + scipy ONLY (no network, no external paths).
Runs from ANY working directory (e.g. `cd /tmp && python3 /workspace/submission/PC-000781/verify.py`),
and even standalone without the adjacent `data/` folder via embedded verbatim published datasets.
If `data/` is present next to this script, exact byte-for-byte agreement with the embedded data is asserted.
Deterministic: all Monte Carlo and optimization routines use fixed np.random.default_rng seeds.

Provenance of bundled/embedded published datasets and model parameters:
  1. Huhn et al., EMBO J. (2026; epub Nov 2025), DOI 10.1038/s44318-025-00644-5 / PMC12811252:
     Table 1 (37 C 3D active KD geometric mean, geometric SD, replicate count n; kon = 0.13 uM^-1 s^-1).
  2. Kondo et al., Cell 188(9), 2372-2389.e35 (2025), DOI 10.1016/j.cell.2025.03.017 / PMC12107475,
     codebase Zenodo DOI 10.5281/zenodo.14838283 & data Zenodo DOI 10.5281/zenodo.14837936:
     - data/potencies_df_2021.json (Daniels 2006, Zehn 2009, Achar 2020, Achar 2021 OT-I relative EC50s)
     - Published MCMC MAP parameters for Revised AKPR (TCR/TCR & TCR/CAR).
  3. Pettmann et al., eLife 10, e67092 (2021), DOI 10.7554/eLife.67092 / PMC8219380:
     - data/pettmann_1g4/fig1_data2.csv (37 C Bmax-constrained KD mean, SD, n for NY-ESO-1 1G4 peptides)
     - data/pettmann_1g4/naive/*.csv & blasts/*.csv (raw APC CD69 dose-response curves, Fig. 2-source data 1).
  4. Francois et al., PNAS 110, E888-E897 (2013), DOI 10.1073/pnas.1300752110 / PMC3593884:
     - Published SHP-1 implicit-feedback AKPR parameters (N=5, m=1).
  5. Lever et al., PNAS 113, E6630-E6638 (2016), DOI 10.1073/pnas.1608820113 / PMC5087047:
     - KPL-IFF (rank-1 kinetic proofreading with limited signaling + incoherent feedforward) structure.
"""

import csv
import io
import json
import os
import time
import numpy as np
from scipy.integrate import quad
from scipy.linalg import solve
from scipy.optimize import brentq, minimize, minimize_scalar
from scipy.stats import norm

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")

# Verbatim embedded copy of published open-access data/ files (checked against data/ if present)
EMBEDDED_DATA = {
  "potencies_df_2021.json": "{\"Daniels 2006\":{\"N4\":1.0,\"A2\":null,\"Y3\":null,\"Q4\":39.0,\"Q7\":268.0,\"T4\":122.0,\"V4\":1419.0,\"G4\":7515.0,\"E1\":56524.0},\"Zehn 2009\":{\"N4\":1.0,\"A2\":2.7,\"Y3\":4.1,\"Q4\":18.3,\"Q7\":null,\"T4\":70.7,\"V4\":680.0,\"G4\":null,\"E1\":null},\"Achar 2020\":{\"N4\":1.0,\"A2\":2.4,\"Y3\":7.6,\"Q4\":21.5,\"Q7\":null,\"T4\":150.0,\"V4\":1336.0,\"G4\":28292.0,\"E1\":null},\"Achar 2021\":{\"N4\":1.0,\"A2\":3.0528154714,\"Y3\":12.2309950862,\"Q4\":14.1363369453,\"Q7\":null,\"T4\":53.4516433139,\"V4\":6496.6850565433,\"G4\":164593.8162991725,\"E1\":477593.2596098757}}",
  "pettmann_1g4/fig1_data2.csv": ",,KD (Bmax fitted),,,,KD (Bmax const.),,,\nName,Sequence,Mean (\u03bcM),SD (\u03bcM),CV (%),n,Mean (\u03bcM),SD (\u03bcM),CV (%),n\nNYE 9V,SLLMWITQV,7.97,2.55,32,10,4.93,1.22,24.8,7\nNYE 3A,SLAMWITQV,7.04,1.49,21.1,5,6.28,2.16,34.3,5\nNYE 6V,SLLMWVTQV,17.6,5.28,30,6,22.8,13.8,60.8,6\nNYE 3Y,SLYMWITQV,36.3,10.4,28.7,5,47.3,8.58,18.1,3\nNYE 4D,SLLDWITQV,90.8,41.7,45.9,4,140,18.3,13,4\nNYE 6T,SLLMWTTQV,84.6,30.3,35.9,4,162,26.3,16.2,4\nNYE 4A,SLLAWITQV,157,80.8,51.4,4,299,48.6,16.3,4\nNYE 5Y,SLLMYITQV,191,107,56.3,3,433,103,23.8,3\nNYE 5F,SLLMFITQV,756,1092,144.5,8,1309,505,38.6,8\n",
  "pettmann_1g4/naive/190708d3 naive CD69 Pos.csv": ",9V,6V,3Y,6T,4D,4A,5Y,5F\n125,89.2,87.5,84.6,68,25.46,25.46,22.41,38.1\n25,89.1,86.5,83.6,72.1,21.94,21.94,20.82,20.81\n5,88.6,88.9,82,68.8,17.89,17.89,17.27,11.25\n1,87.7,82.8,74.7,65,11.97,11.97,11.19,6.56\n0.2,85,75.1,67.2,55.3,6.28,6.28,7.7,6.14\n0.04,70.6,72.4,40.5,27.94,4.26,4.26,5.67,6.19\n0.008,61.8,49.3,19.18,11.05,3.49,3.49,5.08,4.17\n0.0016,24.86,16.14,5.77,5.46,3.48,3.48,4.6,5.26\n0.00032,9.13,5.7,3.86,4.8,3.31,3.31,4.33,3.95\n0.000064,3.93,3.85,2.69,3.41,2.84,2.84,4.26,5.85\n0.0000128,2.3,2.58,3.32,3.07,3.17,3.17,3.48,4.35\n",
  "pettmann_1g4/naive/190715d1 naive CD69 Pos.csv": ",9V,6V,3Y,6T,4D,4A,5Y,5F\n125,89,87.3,87.9,82.7,73.1,42.5,50,38\n25,88.9,88.7,87.3,76,67.3,37.47,42.3,39.6\n5,91.5,78,84.7,82.5,64.8,30.3,38.9,26.37\n1,86.9,79.4,82.6,76.5,63.6,28.05,33.71,19.6\n0.2,84,85.2,75.4,76.1,54.3,18.9,26.39,12.18\n0.04,67.3,55.2,64.6,69.5,46.5,8.51,12.95,7.26\n0.008,64.2,58.3,46.9,52,25.26,6.15,7.96,3.35\n0.0016,47.8,35.8,34.1,20.67,12.33,4.72,4.42,4.63\n0.00032,21.08,15.66,9.63,8.04,5.08,3.92,4.43,3.55\n0.000064,9.42,8.94,15.47,3.85,2.84,3.24,4.08,3.31\n0.0000128,4.74,2.81,2.69,4.31,4.57,2.45,3.27,4.26\n",
  "pettmann_1g4/naive/190715d2 naive CD69 Pos.csv": ",9V,6V,3Y,6T,4D,4A,5Y,5F\n125,85.5,83.3,82.3,55.7,53.8,7.48,15.59,18.08\n25,85.9,81.8,80.5,56.1,45.5,4.97,13.81,11.26\n5,84.4,79.1,75.1,54.6,48.4,3.86,12.75,6.34\n1,82.3,79.6,69.2,51.7,38.6,2.45,10.42,2.09\n0.2,75.2,73.9,56.3,39.1,34.8,1.33,6.24,2.05\n0.04,63.9,72.7,37.7,27.09,20.49,0.69,2.66,0.82\n0.008,40.8,40.7,14.01,10.09,8.09,0.82,0.8,0.66\n0.0016,26.53,23.75,6.6,2.19,1.37,0.6,0.71,0.6\n0.00032,9.3,4.27,0.77,0.61,0.66,6.02,0.52,0.52\n0.000064,2.28,0.91,0.82,0.34,0.55,0.59,0.4,0.53\n0.0000128,0.44,0.47,0.4,0.85,0.5,0.44,0.46,0.56\n",
  "pettmann_1g4/naive/190715d4 naive CD69 Pos.csv": ",9V,6V,3Y,6T,4D,4A,5Y,5F\n125,88.3,86.8,87.2,73,52.1,15.61,26.49,28.06\n25,87.3,84.9,83.1,68.1,59.5,17.55,26.5,14.2\n5,86.6,84.8,79.7,64.5,59.7,18.41,49.4,9.58\n1,82,80.8,67.1,60.6,48.5,9.87,24.07,7.05\n0.2,68.2,77.6,48.9,56.5,43.3,5.98,18.22,3.17\n0.04,65.8,62,45.2,39.3,26.98,3.83,6.52,3.26\n0.008,47.5,45.4,20.1,21.74,15.48,2.56,2.46,2.27\n0.0016,32.1,22.9,17.45,9.5,5.15,2.72,2.38,1.78\n0.00032,13.43,9.31,1.8,1.86,2.29,1.61,1.73,2.35\n0.000064,2.56,2.7,4.11,1.56,1.33,1.35,1.69,1.18\n0.0000128,1.79,1.84,1.38,1.01,1.04,1.18,1.08,1.44\n",
  "pettmann_1g4/naive/190807d2 naive CD69 Pos.csv": ",9V,6V,3Y,6T,4D,4A,5Y,5F\n125,83.9,78.5,73.7,70.4,72,27.37,19.89,30.6\n25,86.4,79.8,82,72.5,71.2,23.53,18.58,22.74\n5,86.7,83.2,76.3,68.2,68.8,38.8,20.36,18.37\n1,82.2,84.7,69.2,69.1,60.4,13.94,13.91,9.77\n0.2,84.4,80.9,63.5,54.5,52.8,8.92,8.32,8.83\n0.04,70.1,67.3,47.2,37.3,35.2,6.25,6.58,5.68\n0.008,53.5,46.3,19.12,11.54,19.88,5.91,4.86,6.33\n0.0016,40.5,25,8.37,7.38,5.65,4.19,5.18,5.55\n0.00032,13.94,6.83,4.11,5.97,6.2,5.31,4.75,5.24\n0.000064,4.63,4.04,3.5,4.09,4.49,5.58,3.99,4.74\n0.0000128,4.66,3.7,3.07,4.94,3.28,3.03,4.28,4.78\n",
  "pettmann_1g4/naive/190816d8 naive CD69 Pos.csv": ",9V,6V,3Y,6T,4D,4A,5Y,5F\n125,95,95.6,92,95.5,89.5,55.3,89.6,91.3\n25,96.9,96.3,95.3,94.8,91.5,65.5,85.1,81.5\n5,96.9,97,95.2,95.8,92.1,50,89.8,74.4\n1,97.7,95.9,94.8,95.3,91,46.9,86,53.9\n0.2,96.7,96.4,95,94.2,89,41.3,74.8,41.4\n0.04,97.4,94.9,92.5,91.9,85.7,35.68,44.7,35.99\n0.008,96.3,94.5,83.3,85.7,64.3,28.01,32.18,80.2\n0.0016,77.6,80.6,50.7,53,40.6,25.69,33.45,35.48\n0.00032,77.5,63.9,46.6,40.48,36.93,27.72,24.02,33.75\n0.000064,48.6,39.8,38.61,37.5,31.94,35.31,38.58,39\n0.0000128,39.78,39.11,43.2,33.87,38.93,42.8,31.77,42.58\n",
  "pettmann_1g4/blasts/200122 1G4 CD69 Pos.csv": ",9V,6V,3Y,6T,4A,4D,5Y,5F\n10,85.7,84.7,81.7,85.2,76.8,91.4,50.3,71.4\n2,86.8,84.3,82.6,81.8,75.7,83.7,46.6,65.6\n0.3,84.3,82.4,81.3,79.5,71.6,81.5,45,55.6\n0.05,85,82.5,79.8,77.3,65.4,78.8,42,47.2\n0.008,82.8,80.7,75.3,72.2,51.2,74.9,42.2,41.9\n0.001,77.8,72.7,61.1,55.1,41.8,61,41.3,42.6\n0.0002,59.5,52.8,43.8,42.5,41.4,44.2,42,40.9\n0.00004,45.6,43.4,41.1,41.3,40.9,41.6,41.2,41.6\n0.000006,43.6,42.9,41.9,41.5,41,41.8,41.3,42.2\n0.000001,43.3,40.4,42.3,41.2,42.1,41,41.6,42.3\n0.0000002,43.1,41.8,42.1,42.2,41.9,42,41.3,41.2\n0.00E+00,42.6,41.5,41.5,40.4,40.9,41.1,41.3,40.6\n",
  "pettmann_1g4/blasts/200130 1G4 CD69 Pos.csv": ",9V,6V,3Y,6T,4D,4A,5Y,5F\n10,72.4,72.9,71,70,75.6,62.2,55.4,62\n2,73.4,71,70.8,72.3,69.6,61.7,55.1,59.3\n0.3,74.2,72.4,70.7,67.6,69.2,,54.6,56.7\n0.05,,69.4,68.5,64,66.5,56.9,53,55\n0.008,69.9,68.2,66.1,59.4,61.3,54.4,,54.8\n0.001,65.8,62,,,,,,54.3\n0.0002,59.3,56.9,56.1,53.1,54.5,,53.6,54.5\n0.00004,55.7,56.7,55.4,54.1,54.4,,52.6,55.2\n0.000006,55.3,56.6,55.2,55.4,54.8,56.1,55.3,55.3\n0.000001,55.7,55.8,56,56,55.3,55.9,55.2,55.2\n0.0000002,54,54.7,54.2,54.9,55,55.1,54.8,55.3\n0.00E+00,52.4,52.9,55.9,54,54.9,54.3,55.3,54.9\n",
  "pettmann_1g4/blasts/200220 1G4 CD69 Pos.csv": ",9V,6V,3Y,6T,4D,4A,5Y,5F\n10,90.4,89.5,87.9,85.7,85.8,78,33.9,70.8\n2,90.9,91.1,89.5,87.6,87.9,77.3,33.7,68.3\n0.4,90.6,90.3,89.4,86.2,87.5,71,31.7,51\n0.08,90.8,90.2,87.4,83.8,86,49.6,32.9,35.4\n0.02,88.3,85.8,77.1,73.8,77.3,32.7,30.6,32.3\n0.003,86.4,77,48.7,40.2,45.5,31.6,30.8,30.5\n0.0006,60.6,40.5,32.3,30.3,30.8,30.9,30.9,29.2\n0.0001,36.1,32.4,31.3,29.4,31,30.8,30,28.8\n0.00003,33.7,31.3,30.8,29.5,30.4,31.2,29.6,29.9\n0.000005,31.1,32.2,31,32,33.2,32.4,31.7,29\n0.000001,33.3,34.1,32.7,32.7,30.8,31.3,29.7,30.7\n0.00E+00,32.4,32,32.2,31,30.9,30.7,29.6,29.7\n",
  "pettmann_1g4/blasts/200305 1G4 CD69 Pos.csv": ",9V,6V,3Y,6T,4D,4A,5Y,5F\n10,86.8,87,85.7,81.8,82.8,71.3,35.2,59\n2,87,87.1,86.6,82.1,83.7,68.8,33.4,46.9\n0.3,86.6,85.3,84.6,82.7,83.4,59.9,30.6,41.1\n0.05,86.1,85,83.2,77.5,80.3,41,29.6,32.4\n0.008,83.4,80.5,72.8,68.1,70.3,32.2,30.3,29.9\n0.001,74.4,66.1,54.4,46.6,45.9,30.5,30.3,30.2\n0.0002,59.4,44.5,33.3,32.6,32.7,30.5,29.9,30\n0.00004,37.2,30.9,29.7,30.5,30.5,30.6,31.2,30.3\n0.000006,31.3,31.1,31.1,29.9,31,30.1,30.9,30\n0.000001,30.5,29.6,30.1,28.6,29.9,29.8,31.5,30\n0.0000002,31.6,29.8,30,30.7,30.9,31.4,30.7,30.8\n0.00E+00,31.3,31,29.2,30.9,31.8,30.6,30.8,30.7\n",
  "pettmann_1g4/blasts/200311 1G4 CD69 Pos.csv": ",9V,6V,3Y,6T,4D,4A,5Y,5F\n10,95.1,95.2,92.7,91,90.4,83.5,38,67.8\n2,95.4,94.6,94.1,90.9,91.9,84.9,36.5,63.4\n0.3,94.6,94.1,92.4,88.7,90,76.5,31.9,43.6\n0.05,93.8,92.1,88.5,83.9,87.7,54.3,30.2,33.2\n0.008,91.1,86.9,82.7,72.9,79.4,34.3,29.9,29.1\n0.001,84.1,76.1,67.9,44.8,59.2,30.9,29.5,29.7\n0.0002,73.7,55.4,37.6,31.7,31.8,29.9,32.4,28.7\n0.00004,53.8,31.8,31.7,30.4,30.1,29.8,31.7,30.9\n0.000006,33.9,31.6,30.9,30.2,30.6,30.9,30.9,31\n0.000001,32.1,30.9,31.1,32,32.1,31.5,31.1,30.2\n0.0000002,30.2,31,31.8,31.1,31.3,30.3,30.2,30.5\n0.00E+00,29.3,32.1,29.5,31.2,30.2,28.4,31.1,30.6\n"
}


def load_data_text(rel_path):
    """Load data from sibling data/ if present (verifying consistency with embedded copy), else embedded."""
    disk_path = os.path.join(DATA_DIR, rel_path)
    emb = EMBEDDED_DATA[rel_path]
    if os.path.isfile(disk_path):
        disk_txt = open(disk_path, encoding="utf-8-sig").read()
        assert disk_txt == emb, f"Mismatch between {disk_path} and embedded dataset!"
        return disk_txt
    return emb


def list_embedded_prefix(prefix):
    return sorted(k for k in EMBEDDED_DATA if k.startswith(prefix))


# ==============================================================================
# PUBLISHED DATA TABLES & EXACT MODEL SOLVERS
# ==============================================================================

# Huhn et al. (EMBO J 2026, PMC12811252, Table 1): active 37 C KD (uM), geom SD, n
HUHN_2026_TABLE1 = {
    "N4":     (34.46, 1.189, 24),
    "A2":     (97.50, 1.084,  4),
    "Q4":    (194.30, 1.235,  5),
    "Q4R7":  (252.00, 1.325,  3),
    "T4":    (388.70, 1.166,  4),
    "Q7":    (523.70, 1.284,  3),
    "Q4H7":  (556.90, 1.245,  3),
    "V4":    (794.10, 1.183,  4),
    "G4":    (941.80, 1.114,  4),
    "Catnb":(2024.00, 1.088,  6),
    "Mapk1":(2335.00, 1.490,  4),
    "VSV":  (3103.00, 1.357,  6),
    "Null": (3361.00, 1.403,  3),
    "Stat3":(3435.00, 1.451,  3),
    "E1":   (3637.00, 1.809,  9),
    "Cappa1":(3956.0, 1.789,  6),
    "R4":   (5066.00, 1.313,  6),
}
KON_OTI = 0.13  # uM^-1 s^-1 (Huhn et al. 2026, Fig. 6C & Methods)
TAU_OTI = {p: 1.0 / (KON_OTI * v[0]) for p, v in HUHN_2026_TABLE1.items()}

# Kondo et al. (Cell 2025, Zenodo 14838283) published MCMC MAP parameters
KONDO_2025_TCR = dict(
    phi=0.11882304439087531,
    kappa=1e-4,
    Cm_th=1965.156312364633,
    I_th=5.742594822090548e-5,
    k_I=1,
    psi0=2.9109786444190947e-6,
    Rtot=121793.30786718402,
    N=6,
    m=4,
    f=1,
)
KONDO_2025_CAR = dict(
    phi_C=0.11882304439087531 * 0.005,
    kappa_C=1e-3,
    Cm_th_C=10**5.6941604751337405,
    I_th_C=10**(-2.908996123583728),
    gamma_TC=10**(-0.36682379188573544),
    gamma_CT=10**(2.2128223813848478),
    tau_c_T=10**0.6105367600834984,
    tau_c_C=10**2.4810919464974157,
    psi0_C=8.025388579019567e-5,
    Rtot_C=981184.8823272954,
    L_C_E2aPBX=106510.143849,
    tau_C=500.0,
)
# Francois et al. (PNAS 2013, PMC3593884) published SHP-1 parameters
FRANCOIS_2013_SHP1 = dict(
    phi=0.09, b=0.04, gamma=1.2e-6, ST=6e5, Cstar=500.0,
    kappa=1e-4, Rtot=3e4, N=5, m=1,
)


def rb_1lig(L, tau, Rtot, kappa):
    b = L + Rtot + 1.0 / (kappa * tau)
    return 0.5 * (b - np.sqrt(max(0.0, b * b - 4.0 * Rtot * L)))


def rb_2lig(L1, tau1, L2, tau2, Rtot, kappa):
    kt1, kt2 = kappa * tau1, kappa * tau2
    def eq(F):
        return F + L1 * (kt1 * F) / (1.0 + kt1 * F) + L2 * (kt2 * F) / (1.0 + kt2 * F) - Rtot
    F = brentq(eq, 0.0, Rtot, xtol=1e-14, rtol=1e-14)
    q1 = (kt1 * F) / (1.0 + kt1 * F)
    q2 = (kt2 * F) / (1.0 + kt2 * F)
    return L1 * q1, L2 * q2, F, q1, q2


def solve_akpr_2lig(L1, tau1, L2, tau2, phi, kappa, Cm_th, I_th, k_I, psi0, Rtot, N, m, f):
    """Exact steady-state solver for Revised AKPR (explicit m < N-f AND implicit m >= N-f)."""
    Rb1, Rb2, F, q1, q2 = rb_2lig(L1, tau1, L2, tau2, Rtot, kappa)
    Phi1 = (phi * tau1) / (phi * tau1 + 1.0)
    Phi2 = (phi * tau2) / (phi * tau2 + 1.0)

    def eval_given_I(I):
        psi = phi * (I_th**k_I) / (I_th**k_I + I**k_I) + psi0
        PhiI1 = (psi * tau1) / (psi * tau1 + 1.0)
        PhiI2 = (psi * tau2) / (psi * tau2 + 1.0)
        if m < N - f:
            g1 = (Phi1**m) / (phi * tau1 + 1.0)
            g2 = (Phi2**m) / (phi * tau2 + 1.0)
        else:
            g1 = (Phi1**(N - f)) * (PhiI1**(m - (N - f))) / (psi * tau1 + 1.0)
            g2 = (Phi2**(N - f)) * (PhiI2**(m - (N - f))) / (psi * tau2 + 1.0)
        f1 = (Phi1**(N - f)) * (PhiI1**f)
        f2 = (Phi2**(N - f)) * (PhiI2**f)
        return f1, f2, g1, g2, psi

    if m < N - f:
        _, _, g1, g2, _ = eval_given_I(0.0)
        M = Rb1 * g1 + Rb2 * g2
        I = M / (Cm_th + M)
    else:
        def eqI(Iv):
            _, _, g1, g2, _ = eval_given_I(Iv)
            M = Rb1 * g1 + Rb2 * g2
            return Iv - M / (Cm_th + M)
        I = brentq(eqI, 0.0, 1.0, xtol=1e-14, rtol=1e-14)
    f1, f2, g1, g2, psi = eval_given_I(I)
    O = Rb1 * f1 + Rb2 * f2
    return O, I, F, q1, q2, f1, f2, g1, g2, psi


def exact_Lec50_f1k1(tau, Theta, phi, kappa, Cm_th, I_th, psi0, Rtot, N, m):
    """Exact closed-form quadratic inversion for single-ligand EC50 in explicit Revised AKPR (f=1, k_I=1, m < N-1)."""
    Phi = (phi * tau) / (phi * tau + 1.0)
    Am = (Phi**m) / (phi * tau + 1.0)
    p0 = (phi + psi0) * I_th
    p1 = phi * I_th + psi0 * (I_th + 1.0)
    q0, q1 = I_th, I_th + 1.0
    Kt = Theta * Am / ((Phi**(N - 1)) * Cm_th)
    a = p1 * tau
    b = p0 * tau - Kt * (p1 * tau + q1)
    c = -Kt * (p0 * tau + q0)
    u = (-b + np.sqrt(max(0.0, b * b - 4.0 * a * c))) / (2.0 * a)
    Rb = u * Cm_th / Am
    if Rb >= Rtot:
        return np.inf
    return Rb + Rb / (kappa * tau * (Rtot - Rb))


def exact_Lec50_6F(tau, Theta, phi, kappa, Rtot, N):
    """Exact single-ligand EC50 for 6F-CD3zeta (pure KPR, I=0, exact finite R_tot)."""
    Phi = (phi * tau) / (phi * tau + 1.0)
    Rb = Theta / (Phi**N)
    if Rb >= Rtot:
        return np.inf
    return Rb + Rb / (kappa * tau * (Rtot - Rb))


def shp1_profile(tau, S, phi, b, gamma, N):
    """Exact steady-state fractions C_n / R_b for Francois et al. (2013) SHP-1 model."""
    B = b + gamma * S
    A = np.zeros((N + 1, N + 1))
    rhs = np.zeros(N + 1)
    rhs[0] = 1.0 / tau
    A[0, 0] = phi + 1.0 / tau
    A[0, 1] = -B
    for n in range(1, N):
        A[n, n - 1] = -phi
        A[n, n] = phi + B + 1.0 / tau
        A[n, n + 1] = -B
    A[N, N - 1] = -phi
    A[N, N] = B + 1.0 / tau
    return np.linalg.solve(A, rhs)


def solve_shp1_2lig(L1, tau1, L2, tau2, phi, b, gamma, ST, Cstar, kappa, Rtot, N, m):
    Rb1, Rb2, F, q1, q2 = rb_2lig(L1, tau1, L2, tau2, Rtot, kappa)
    def eqS(S):
        c1 = shp1_profile(tau1, S, phi, b, gamma, N)
        c2 = shp1_profile(tau2, S, phi, b, gamma, N)
        M = Rb1 * c1[m] + Rb2 * c2[m]
        return S - ST * M / (Cstar + M)
    S = brentq(eqS, 0.0, ST, xtol=1e-14, rtol=1e-14)
    c1 = shp1_profile(tau1, S, phi, b, gamma, N)
    c2 = shp1_profile(tau2, S, phi, b, gamma, N)
    O = Rb1 * c1[N] + Rb2 * c2[N]
    return O, S, F, q1, q2, c1[N], c2[N], c1[m], c2[m]


# ==============================================================================
# BLOCK 1: THEOREM 1 — EXACT FINITE-ALPHA & FINITE-RTOT ELASTICITY-ANTAGONISM IDENTITY
# ==============================================================================
def verify_block1():
    print("=" * 78)
    print("BLOCK 1: THEOREM 1 (EXACT FINITE-ALPHA & FINITE-RTOT ELASTICITY-ANTAGONISM)")
    print("=" * 78)

    k = KONDO_2025_TCR
    k_exp = (k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["k_I"], k["psi0"], k["Rtot"], k["N"], k["m"], k["f"])
    k_imp = (k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["k_I"], k["psi0"], k["Rtot"], 6, 5, 2)
    s = FRANCOIS_2013_SHP1
    s_par = (s["phi"], s["b"], s["gamma"], s["ST"], s["Cstar"], s["kappa"], s["Rtot"], s["N"], s["m"])

    max_err = 0.0
    for name, fn, par, L1_list in [
        ("Kondo2025-explicit(N6,m4,f1)", solve_akpr_2lig, k_exp, [10.0, 500.0, 50000.0]),
        ("Kondo2025-implicit(N6,m5,f2)", solve_akpr_2lig, k_imp, [10.0, 500.0, 50000.0]),
        ("Francois2013-SHP1(N5,m1)",     solve_shp1_2lig, s_par, [10.0, 500.0, 20000.0]),
    ]:
        for L1 in L1_list:
            tau1, tau2 = 10.0, 3.0
            O1, I1, F1, q1, q2, f1, f2, g1, g2 = fn(L1, tau1, 0.0, tau2, *par)[:9]
            h = 1e-6
            O_Lp = fn(L1 * (1 + h), tau1, 0.0, tau2, *par)[0]
            O_Lm = fn(L1 * (1 - h), tau1, 0.0, tau2, *par)[0]
            eps_L = (np.log(O_Lp) - np.log(O_Lm)) / (np.log(1 + h) - np.log(1 - h))
            q1_p = fn(L1 * (1 + h), tau1, 0.0, tau2, *par)[3]
            q1_m = fn(L1 * (1 - h), tau1, 0.0, tau2, *par)[3]
            theta_R = -(np.log(q1_p) - np.log(q1_m)) / (np.log(1 + h) - np.log(1 - h))
            Gamma_0 = 1.0 - eps_L / (1.0 - theta_R)
            dL2 = L1 * 1e-7
            O_mix = fn(L1, tau1, dL2, tau2, *par)[0]
            lhs = (L1 / O1) * (O_mix - O1) / dL2
            rhs = (q2 / q1) * ((f2 / f1) - Gamma_0 * (g2 / g1) - theta_R * (1.0 - Gamma_0))
            err = abs(lhs - rhs)
            max_err = max(max_err, err)
            print(f"  {name:30s} L1={L1:7.0f}: eps_L={eps_L:+.5f}, theta_R={theta_R:.5f}, Gamma_0={Gamma_0:.5f}, |err|={err:.2e}")
            assert err < 1e-6, f"Theorem 1 failed: {err}"

    # Verify Francois 2013 asymptotic bell-shaped slope eps_L -> 1 - N/2 = -1.5 (N=5)
    h = 1e-5
    L_hi = 1e4
    O_a = solve_shp1_2lig(L_hi, 10.0, 0.0, 1.0, 0.09, 0.04, 1.2e-6, 1e14, 1e8, 1e-4, 1e12, 5, 1)[0]
    O_b = solve_shp1_2lig(L_hi * (1 + h), 10.0, 0.0, 1.0, 0.09, 0.04, 1.2e-6, 1e14, 1e8, 1e-4, 1e12, 5, 1)[0]
    eps_shp1_hi = (np.log(O_b) - np.log(O_a)) / np.log(1 + h)
    print(f"  Francois 2013 unsaturated feedback-dominated slope (N=5): eps_L = {eps_shp1_hi:.4f} (asymptote 1 - N/2 = -1.5000)")
    assert abs(eps_shp1_hi - (-1.5)) < 0.02
    print(f"  [PASS] Block 1 max identity error = {max_err:.2e}\n")


# ==============================================================================
# BLOCK 2: THEOREM 2 — RANK-1 IMPOSSIBILITY & GLOBAL MONOTONICITY ANTAGONISM FLOOR
# ==============================================================================
def verify_block2():
    print("=" * 78)
    print("BLOCK 2: THEOREM 2 (RANK-1 IMPOSSIBILITY & GLOBAL MONOTONICITY FLOOR)")
    print("=" * 78)
    rng = np.random.default_rng(2026)

    def F_kpl_iff(S, K1, K2):
        return (S / (K1 + S)) * (K2 / (K2 + S))

    n_antag_kpl = 0
    n_selective_viol = 0
    for _ in range(1000):
        K1 = 10**rng.uniform(-1, 2)
        K2 = 10**rng.uniform(0, 4)
        S1 = 10**rng.uniform(-1, 3)
        S2_weak = 10**rng.uniform(-1, 3)
        S2_strong = S2_weak * 10**rng.uniform(0.05, 2.0)
        F1 = F_kpl_iff(S1, K1, K2)
        F_weak = F_kpl_iff(S1 + S2_weak, K1, K2)
        F_strong = F_kpl_iff(S1 + S2_strong, K1, K2)
        if F_weak < F1:
            n_antag_kpl += 1
            if F_strong > F_weak + 1e-15:
                n_selective_viol += 1
    print(f"  Part A (Lever 2016 KPL-IFF, 1000 random trials): {n_antag_kpl} antagonizing weak mixtures, {n_selective_viol} selective-antagonism exceptions")
    assert n_antag_kpl > 100 and n_selective_viol == 0

    n_neg_dO = 0
    n_floor_viol = 0
    min_dO_rel = np.inf
    min_margin = np.inf
    for _ in range(2000):
        N = int(rng.integers(2, 7))
        m = int(rng.integers(0, N - 1))
        phi = 10**rng.uniform(-1, 3)
        kap = 10**rng.uniform(-6, -1)
        Cm_th = 10**rng.uniform(-2, 5)
        I_th = 10**rng.uniform(-5, 0)
        psi0 = phi * 10**rng.uniform(-5, -0.1)
        Rtot = 10**rng.uniform(2, 6)
        tau2 = 10**rng.uniform(-3, 1)
        tau1 = tau2 * 10**rng.uniform(0.05, 2.5)
        L1 = 10**rng.uniform(-1, 6.5)
        L2 = 10**rng.uniform(-1, 6.5)
        O_mix = solve_akpr_2lig(L1, tau1, L2, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        O_mix_p = solve_akpr_2lig(L1 * (1 + 1e-5), tau1, L2, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        O_2only = solve_akpr_2lig(0.0, tau1, L2, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        O_1only = solve_akpr_2lig(L1, tau1, 0.0, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        dO_rel = (O_mix_p - O_mix) / (1e-5 * O_mix)
        min_dO_rel = min(min_dO_rel, dO_rel)
        if dO_rel < -1e-10:
            n_neg_dO += 1
        margin = (O_mix - O_2only) / max(O_1only, 1e-300)
        min_margin = min(min_margin, margin)
        if margin < -1e-12:
            n_floor_viol += 1
    print(f"  Part B (Finite-Rtot Global Monotonicity Floor, 2000 random trials): neg dO/dL1 = {n_neg_dO}/2000 (min={min_dO_rel:.3e}), floor violations = {n_floor_viol}/2000 (min margin={min_margin:.3e})")
    assert n_neg_dO == 0 and n_floor_viol == 0
    print("  [PASS] Block 2 verified\n")


# ==============================================================================
# BLOCK 3: REVISED THEOREM 3 — SCALE-FREE CEILING, FINITE-TAU p_g(tau), & CHORD IDENTITY
# ==============================================================================
def verify_block3(recal_N4m2):
    print("=" * 78)
    print("BLOCK 3: REVISED THEOREM 3 (SCALE-FREE BOUNDS, FINITE-TAU p_g(tau), CHORD ID)")
    print("=" * 78)

    def fc_sf(x, rho, pf, pg, G):
        return (1.0 + rho * (x**pf)) / ((1.0 + rho * (x**pg))**G)

    print("  Part A1: Scale-free power-law bounds (0 < p_g < p_f < alpha, Gamma in (0,1)):")
    print("           Exact non-asymptotic: 1/(1 + C_ant^-1 rho^eta) <= FC_min(rho) < C_ant rho^-eta")
    for alpha_v, pg in [(2.0, 1.0), (2.4, 1.0), (4.0, 1.0), (4.0, 2.0), (6.0, 2.0)]:
        pf_opt = np.sqrt(alpha_v * pg)
        G_opt = np.sqrt(alpha_v) / (np.sqrt(alpha_v) + np.sqrt(pg))
        eta_th = (np.sqrt(alpha_v) - np.sqrt(pg)) / (np.sqrt(alpha_v) + np.sqrt(pg))
        theta = G_opt * pg / pf_opt
        C_ant = (1.0 - theta)**(-(1.0 - theta)) * (theta**(-theta))
        rho = 1e4
        r_phys = minimize_scalar(lambda lx: fc_sf(10**lx, rho, pf_opt, pg, G_opt), bounds=(-12, 0), method="bounded")
        fc_ex = r_phys.fun
        fc_ub = C_ant * (rho**(-eta_th))
        fc_lb_sub = 1.0 / (1.0 + (rho**eta_th) / C_ant)
        fc_lb_hol = (1.0 + rho)**(-eta_th)
        fcs_hi = [minimize_scalar(lambda lx: fc_sf(10**lx, rh, pf_opt, pg, G_opt), bounds=(-24, 0), method="bounded").fun
                  for rh in (1e14, 1e18)]
        eta_num = -(np.log(fcs_hi[1]) - np.log(fcs_hi[0])) / np.log(1e4)
        print(f"    alpha={alpha_v:.1f}, pg={pg:.1f} (a/pg={alpha_v/pg:.1f}): pf*={pf_opt:.4f}, G*={G_opt:.4f}, eta_max={eta_th:.5f} (num={eta_num:.5f}) | "
              f"rho=1e4: LB={fc_lb_sub:.4f} <= FC_min={fc_ex:.4f} < UB={fc_ub:.4f}")
        assert abs(eta_num - eta_th) < 5e-4
        assert fc_lb_hol <= fc_ex and fc_lb_sub <= fc_ex and fc_ex < fc_ub

    # Explicit verification of p_g = 2, p_f = 3, Gamma = 0.5 (alpha = 4 > p_g: antagonism DOES occur!)
    pg_c, pf_c, G_c = 2.0, 3.0, 0.5
    alpha_c = (pf_c - G_c * pg_c) / (1.0 - G_c)
    eta_c = G_c * (1.0 - pg_c / pf_c)
    r_c = minimize_scalar(lambda lx: fc_sf(10**lx, 1e4, pf_c, pg_c, G_c), bounds=(-12, 0), method="bounded")
    print(f"    Antagonism with p_g=2 (p_g < alpha): pg=2, pf=3, Gamma=0.5 => alpha={alpha_c:.1f}, eta={eta_c:.5f}, "
          f"FC_min(1e4)={r_c.fun:.4f} at x*={10**r_c.x:.5f}")
    assert abs(alpha_c - 4.0) < 1e-12 and abs(r_c.fun - 0.39244) < 1e-3

    # Exact no-go ONLY when p_g >= alpha (e.g. alpha=2, p_g=2 => p_f=2 => FC >= 1)
    r_nogo = minimize_scalar(lambda lx: fc_sf(10**lx, 1e6, 2.0, 2.0, 0.5), bounds=(-8, 0), method="bounded")
    assert r_nogo.fun >= 1.0 - 1e-12
    print(f"    Exact no-go iff p_g >= alpha (checked at alpha=2.0, pg=2.0, rho=1e6): min FC = {r_nogo.fun:.6f} >= 1.0")

    # Part A2: Exact local p_g(tau) in explicit Revised AKPR & unsaturable non-monotonic escape vs saturable requirements
    phi_r, Cm_r, Ith_r, psi0_r = recal_N4m2
    kR = KONDO_2025_TCR["kappa"] * KONDO_2025_TCR["Rtot"]
    N_r, m_r = 4, 2
    print(f"  Part A2: Exact local p_g(tau) = 1/(1+kR*tau) + (m - phi*tau)/(1+phi*tau) at recalibrated N=4, m=2 (phi={phi_r:.2f} s^-1):")
    h = 1e-6
    def log_geff(t):
        q0 = (kR * t) / (1.0 + kR * t)
        Phi = (phi_r * t) / (1.0 + phi_r * t)
        return np.log(q0 * (Phi**m_r) / (1.0 + phi_r * t))

    pg_vals = {}
    for label, t in [("N4", TAU_OTI["N4"]), ("T4", TAU_OTI["T4"]), ("G4", TAU_OTI["G4"]),
                     ("E1", TAU_OTI["E1"]), ("tau=1e-6s", 1e-6)]:
        pg_an = 1.0 / (1.0 + kR * t) + (m_r - phi_r * t) / (1.0 + phi_r * t)
        pg_num = (log_geff(t * (1 + h)) - log_geff(t * (1 - h))) / (np.log(1 + h) - np.log(1 - h))
        pg_vals[label] = pg_an
        assert abs(pg_an - pg_num) < 1e-8
        print(f"    {label:9s} (tau={t:.5g}s, phi*tau={phi_r*t:6.2f}): p_g = {pg_an:+.4f} (num={pg_num:+.4f})")
    assert abs(pg_vals["N4"] - (-0.6350)) < 5e-3
    assert abs(pg_vals["tau=1e-6s"] - (m_r + 1.0)) < 1e-3

    # Unsaturable non-monotonic g(tau) escape & why saturable feedback is STILL needed (floor shift under 100x L2)
    def unsat_fg(t):
        q0 = (kR * t) / (1.0 + kR * t)
        Phi = (phi_r * t) / (1.0 + phi_r * t)
        return q0 * (Phi**N_r), q0 * (Phi**m_r) / (1.0 + phi_r * t)
    G_u = 0.5
    f1_u, g1_u = unsat_fg(TAU_OTI["N4"])
    fG_u, gG_u = unsat_fg(TAU_OTI["G4"])
    Lrel_G4_u = ((gG_u / g1_u)**G_u / (fG_u / f1_u))**(1.0 / (1.0 - G_u))
    alpha_u_N4G4 = np.log(Lrel_G4_u) / np.log(TAU_OTI["N4"] / TAU_OTI["G4"])
    def fc_unsat(t2, rho_v):
        f2, g2 = unsat_fg(t2)
        return (1.0 + rho_v * (f2 / f1_u)) / ((1.0 + rho_v * (g2 / g1_u))**G_u)
    fc_u_hi = minimize_scalar(lambda lt: fc_unsat(10**lt, 5e4 / 184.0), bounds=(-5, np.log10(TAU_OTI["N4"])), method="bounded").fun
    fc_u_lo = minimize_scalar(lambda lt: fc_unsat(10**lt, 5e2 / 184.0), bounds=(-5, np.log10(TAU_OTI["N4"])), method="bounded").fun
    alpha_u_lim = ((N_r + 1.0) - G_u * (m_r + 1.0)) / (1.0 - G_u)
    print(f"    Unsaturable non-monotonic escape (N=4,m=2,phi={phi_r:.1f},Gamma=0.5): alpha(N4->G4)={alpha_u_N4G4:.2f}, "
          f"FC_min(L2=5e4)={fc_u_hi:.4f} (escapes small-tau bound!),")
    print(f"      BUT 100x L2 drop shifts FC_min to {fc_u_lo:.4f} (no constant floor -> breaks Thm 4 collapse), "
          f"and alpha(tau->0)={alpha_u_lim:.1f} (never flattens to alpha_KPR).")
    assert fc_u_hi < 0.25 and fc_u_lo > 3.0 * fc_u_hi

    # Part B: Exact closed-form quadratic EC50 inversion & Regime I -> III chord decomposition
    phi, kap, Cm_th, I_th, psi0, Rtot, N, m = 50.0, 1e-4, 1e3, 1e-3, 0.5, 1e8, 4, 2
    tau1, tau2 = 0.223, 0.00817
    L1 = 10.0
    Th = solve_akpr_2lig(L1, tau1, 0.0, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
    L2_exact = exact_Lec50_f1k1(tau2, Th, phi, kap, Cm_th, I_th, psi0, Rtot, N, m)
    Th_check = solve_akpr_2lig(L2_exact, tau2, 0.0, tau2, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
    rel_err_inv = abs(Th_check - Th) / Th
    assert rel_err_inv < 1e-11

    I_th_ch, Cm_ch, L1_ch, tau2_ch = 1e-1, 1e-10, 1e-12, 2e-4
    psi_min = phi * I_th_ch / (I_th_ch + 1.0) + psi0
    Th_u, I1_u = solve_akpr_2lig(L1_ch, tau1, 0.0, tau2_ch, phi, 1e-14, Cm_ch, I_th_ch, 1, psi0, 1e14, N, m, 1)[:2]
    L2_u = exact_Lec50_f1k1(tau2_ch, Th_u, phi, 1e-14, Cm_ch, I_th_ch, psi0, 1e14, N, m)
    _, I2_u = solve_akpr_2lig(L2_u, tau2_ch, 0.0, tau2_ch, phi, 1e-14, Cm_ch, I_th_ch, 1, psi0, 1e14, N, m, 1)[:2]
    alpha_tot = np.log(L2_u / L1_ch) / np.log(tau1 / tau2_ch)
    q1_u, q2_u = tau1 / (1.0 + tau1), tau2_ch / (1.0 + tau2_ch)
    Phi1, Phi2 = (phi * tau1) / (1 + phi * tau1), (phi * tau2_ch) / (1 + phi * tau2_ch)
    alpha_kpr = np.log((q1_u / q2_u) * (Phi1 / Phi2)**N) / np.log(tau1 / tau2_ch)
    psi1_u = phi * I_th_ch / (I_th_ch + I1_u) + psi0
    psi2_u = phi * I_th_ch / (I_th_ch + I2_u) + psi0
    G1 = ((psi1_u * tau1) / (1 + psi1_u * tau1)) / Phi1
    G2 = ((psi2_u * tau2_ch) / (1 + psi2_u * tau2_ch)) / Phi2
    alpha_exact_gen = alpha_kpr + np.log(G1 / G2) / np.log(tau1 / tau2_ch)
    R_inh_tau2 = Phi2 / ((psi_min * tau2_ch) / (1 + psi_min * tau2_ch))
    alpha_reg13 = alpha_kpr + np.log(R_inh_tau2) / np.log(tau1 / tau2_ch)
    print(f"  Part B: Exact quadratic EC50 inversion rel_err = {rel_err_inv:.2e}")
    print(f"          Exact general chord identity (I1={I1_u:.2e}, I2={I2_u:.6f}): alpha_tot={alpha_tot:.6f}, exact={alpha_exact_gen:.6f} (|err|={abs(alpha_tot-alpha_exact_gen):.2e})")
    print(f"          Regime I->III limit: alpha_KPR={alpha_kpr:.5f} + delta_fb={np.log(R_inh_tau2)/np.log(tau1/tau2_ch):.5f} = {alpha_reg13:.5f} (|err|={abs(alpha_tot-alpha_reg13):.2e})")
    assert abs(alpha_tot - alpha_exact_gen) < 1e-10
    assert abs(alpha_tot - alpha_reg13) < 5e-3
    print("  [PASS] Block 3 verified\n")


# ==============================================================================
# BLOCK 4: THEOREM 4 — UNIVERSAL COLLAPSE, FALLING-BRANCH BREAKDOWN & KONDO 2025 AUDIT
# ==============================================================================
def verify_block4():
    print("=" * 78)
    print("BLOCK 4: THEOREM 4 (UNIVERSAL COLLAPSE, BREAKDOWN & KONDO 2025 AUDIT)")
    print("=" * 78)

    # 4A: Exact parameter-free Regime-III rising-branch collapse (TCR/TCR & TCR/CAR)
    N, m, phi, Rtot, kap = 6, 2, 2.0, 1e22, 1e-22
    Cm_th, I_th, psi0 = 1e-5, 0.02, 1e-6
    tau1, L1 = 2.0, 1e-9
    O1 = solve_akpr_2lig(L1, tau1, 0.0, tau1, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
    psi_min = phi * I_th / (I_th + 1.0) + psi0
    Rb1 = L1 * (kap * Rtot * tau1) / (1.0 + kap * Rtot * tau1)
    Phi1 = (phi * tau1) / (1.0 + phi * tau1)
    FC_floor = (Rb1 * (Phi1**(N - 1)) * (psi_min * tau1) / (psi_min * tau1 + 1.0)) / O1
    Th_III = O1 * 1e6

    max_err_tcr = 0.0
    print(f"  4A-TCR/TCR (strong antagonism FC_floor={FC_floor:.6f}, non-power-law finite q0(tau) & Phi(phi*tau)):")
    for L2 in [1e3, 1e4, 1e5]:
        tc = brentq(lambda t: solve_akpr_2lig(L1, tau1, L2, t, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / O1 - 1.0, 1e-4, 1.99)
        ec_c = exact_Lec50_f1k1(tc, Th_III, phi, kap, Cm_th, I_th, psi0, Rtot, N, m)
        errs = []
        for w in [0.5, 1.0, 2.0, 5.0, 10.0, 20.0]:
            tw = brentq(lambda t: np.log(exact_Lec50_f1k1(t, Th_III, phi, kap, Cm_th, I_th, psi0, Rtot, N, m) / (w * ec_c)), 1e-5, 1.99)
            fc_n = solve_akpr_2lig(L1, tau1, L2, tw, phi, kap, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / O1
            errs.append(abs(fc_n - (FC_floor + (1.0 - FC_floor) / w)))
        max_err_tcr = max(max_err_tcr, max(errs))
        print(f"    L2={L2:.0e}: tau_cross={tc:.5f}s, max|FC_num - FC_master| = {max(errs):.2e}")
    assert max_err_tcr < 1e-3

    # 4A-TCR/CAR collapse (exact Hill h=2, N=4, m=2)
    N_c, m_c, phi_c, Rtot_c, kap_c = 4, 2, 2.0, 1e18, 1e-18
    Cm_c, Ith_c, psi0_c = 1e-4, 1e-3, 0.04
    O1_c = solve_akpr_2lig(1e-8, 2.0, 0.0, 2.0, phi_c, kap_c, Cm_c, Ith_c, 1, psi0_c, Rtot_c, N_c, m_c, 1)[0]
    Th_c = O1_c * 1e9
    Z_C0, Z_C_sat, h_T, eps_p = 0.8, 0.16, 2.0, 0.1
    FC_floor_C = Z_C_sat / Z_C0
    max_err_car = 0.0
    print(f"  4A-TCR/CAR (FC_floor^C={FC_floor_C:.3f}, h={h_T:.0f}, eps_part={eps_p:.1f}):")
    for L2 in [1e5, 1e6, 1e7]:
        cn_target = Th_c * (eps_p / (1.0 - eps_p))**(1.0 / h_T)
        tp = brentq(lambda t: solve_akpr_2lig(0.0, 2.0, L2, t, phi_c, kap_c, Cm_c, Ith_c, 1, psi0_c, Rtot_c, N_c, m_c, 1)[0] - cn_target, 1e-4, 5.0)
        ec_p = exact_Lec50_f1k1(tp, Th_c, phi_c, kap_c, Cm_c, Ith_c, psi0_c, Rtot_c, N_c, m_c)
        errs_c = []
        for wp in [0.2, 0.5, 1.0, 2.0, 5.0, 10.0]:
            tw = brentq(lambda t: np.log(exact_Lec50_f1k1(t, Th_c, phi_c, kap_c, Cm_c, Ith_c, psi0_c, Rtot_c, N_c, m_c) / (wp * ec_p)), 1e-5, 5.0)
            CN2, I2 = solve_akpr_2lig(0.0, 2.0, L2, tw, phi_c, kap_c, Cm_c, Ith_c, 1, psi0_c, Rtot_c, N_c, m_c, 1)[:2]
            ZT = (CN2**h_T) / (CN2**h_T + Th_c**h_T)
            f_I = Ith_c / (Ith_c + I2)
            ZC = Z_C_sat + (Z_C0 - Z_C_sat) * (f_I - Ith_c / (1.0 + Ith_c)) / (1.0 - Ith_c / (1.0 + Ith_c))
            fc_num = (ZT + ZC) / Z_C0
            fc_mas = FC_floor_C + (1.0 / Z_C0) * (wp**(-h_T)) / (wp**(-h_T) + (1.0 / eps_p - 1.0))
            errs_c.append(abs(fc_num - fc_mas))
        max_err_car = max(max_err_car, max(errs_c))
        print(f"    L2={L2:.0e}: tau_part={tp:.5f}s, max|FC_CAR - master| = {max(errs_c):.2e}")
    assert max_err_car < 1e-5

    # 4B: Exact falling-branch scaling violation w_onset(L2) ~ L2^((N+1)/(m+1) - 1) = L2^(2/3) (N=4, m=2)
    N, m = 4, 2
    phi_p, Rtot_p, kap_p, Cm_p, Ith_p, psi0_p = 0.01, 1e20, 1e-20, 1e-6, 1e-2, 1e-3
    O1_p = solve_akpr_2lig(1e-4, 1.0, 0.0, 1.0, phi_p, kap_p, Cm_p, Ith_p, 1, psi0_p, Rtot_p, N, m, 1)[0]
    Th_p = O1_p * 100.0
    L2s = [1e6, 1e7, 1e8]
    w_ons = []
    for L2 in L2s:
        grid = np.geomspace(1e-5, 0.99, 800)
        fcs = np.array([solve_akpr_2lig(1e-4, 1.0, L2, t, phi_p, kap_p, Cm_p, Ith_p, 1, psi0_p, Rtot_p, N, m, 1)[0] / O1_p for t in grid])
        imin = np.argmin(fcs)
        fc_mid = 0.5 * (1.0 + fcs[imin])
        tc = brentq(lambda t: solve_akpr_2lig(1e-4, 1.0, L2, t, phi_p, kap_p, Cm_p, Ith_p, 1, psi0_p, Rtot_p, N, m, 1)[0] / O1_p - 1.0, grid[imin], 0.999)
        to = brentq(lambda t: solve_akpr_2lig(1e-4, 1.0, L2, t, phi_p, kap_p, Cm_p, Ith_p, 1, psi0_p, Rtot_p, N, m, 1)[0] / O1_p - fc_mid, grid[0], grid[imin])
        w_ons.append(exact_Lec50_f1k1(to, Th_p, phi_p, kap_p, Cm_p, Ith_p, psi0_p, Rtot_p, N, m) /
                     exact_Lec50_f1k1(tc, Th_p, phi_p, kap_p, Cm_p, Ith_p, psi0_p, Rtot_p, N, m))
    emp_exp = np.log(w_ons[-1] / w_ons[0]) / np.log(L2s[-1] / L2s[0])
    pred_exp = (N + 1.0) / (m + 1.0) - 1.0
    print(f"  4B-Falling-branch violation: w_onset(1e6..1e8)={[f'{v:.2e}' for v in w_ons]} => exp={emp_exp:.5f} vs exact (N+1)/(m+1)-1 = {pred_exp:.5f} (rel err={abs(emp_exp-pred_exp)/pred_exp:.2e})")
    assert abs(emp_exp - pred_exp) / pred_exp < 0.01

    # 4C: Audit of Kondo et al. (2025) published MCMC TCR & TCR/CAR model
    k = KONDO_2025_TCR
    c = KONDO_2025_CAR
    def CN_k(L, tau):
        return solve_akpr_2lig(L, tau, 0.0, tau, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], 1, k["psi0"], k["Rtot"], k["N"], k["m"], 1)[0]

    Th_T = CN_k(1e12, c["tau_c_T"])
    L_N4_ThT = exact_Lec50_f1k1(10.0, Th_T, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    L_T4_ThT = exact_Lec50_f1k1(4.48, Th_T, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    L_V4_ThT = exact_Lec50_f1k1(2.67, Th_T, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    L_G4_ThT = exact_Lec50_f1k1(1.77, Th_T, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    alpha_k_ThT = np.log(L_T4_ThT / L_N4_ThT) / np.log(10.0 / 4.48)
    Th_10 = CN_k(10.0, 10.0)
    L_Q4_10 = exact_Lec50_f1k1(5.65, Th_10, k["phi"], k["kappa"], k["Cm_th"], k["I_th"], k["psi0"], k["Rtot"], k["N"], k["m"])
    alpha_k_10 = np.log(L_Q4_10 / 10.0) / np.log(10.0 / 5.65)

    RbC_inf = rb_1lig(1e12, c["tau_c_C"], c["Rtot_C"], c["kappa_C"])
    PhiC_c = (c["phi_C"] * c["tau_c_C"]) / (c["phi_C"] * c["tau_c_C"] + 1.0)
    sc0 = brentq(lambda sc: sc - (RbC_inf / ((c["phi_C"] * c["I_th_C"] / (c["I_th_C"] + sc / (1 + sc)) + c["psi0_C"]) * c["tau_c_C"] + 1.0) * PhiC_c**2) / c["Cm_th_C"], 0.0, 1e6)
    pC0 = c["phi_C"] * c["I_th_C"] / (c["I_th_C"] + sc0 / (1 + sc0)) + c["psi0_C"]
    Th_C = RbC_inf * (PhiC_c**2) * (pC0 * c["tau_c_C"]) / (pC0 * c["tau_c_C"] + 1.0)

    def Z_tc(L_T, tau_T):
        RbT = rb_1lig(L_T, tau_T, k["Rtot"], k["kappa"])
        RbC = rb_1lig(c["L_C_E2aPBX"], c["tau_C"], c["Rtot_C"], c["kappa_C"])
        PhiT = (k["phi"] * tau_T) / (k["phi"] * tau_T + 1.0)
        PhiC = (c["phi_C"] * c["tau_C"]) / (c["phi_C"] * c["tau_C"] + 1.0)
        sigT = (RbT / (k["phi"] * tau_T + 1.0) * PhiT**4) / k["Cm_th"]
        def eq_sC(sigC):
            d = 1.0 + sigT + sigC
            pC = c["phi_C"] * c["I_th_C"] / (c["I_th_C"] + c["gamma_CT"] * (sigT / d) + (sigC / d)) + c["psi0_C"]
            return sigC - (RbC / (pC * c["tau_C"] + 1.0) * PhiC**2) / c["Cm_th_C"]
        sigC = brentq(eq_sC, 0.0, 1e6)
        d = 1.0 + sigT + sigC
        IT, IC = sigT / d, sigC / d
        psiT = k["phi"] * k["I_th"] / (k["I_th"] + IT + c["gamma_TC"] * IC) + k["psi0"]
        psiC = c["phi_C"] * c["I_th_C"] / (c["I_th_C"] + c["gamma_CT"] * IT + IC) + c["psi0_C"]
        CNT = RbT * (PhiT**5) * (psiT * tau_T) / (psiT * tau_T + 1.0)
        CNC = RbC * (PhiC**2) * (psiC * c["tau_C"]) / (psiC * c["tau_C"] + 1.0)
        return (CNT**2) / (CNT**2 + Th_T**2), (CNC**2) / (CNC**2 + Th_C**2)

    ZC0 = Z_tc(0.0, 0.001)[1]
    t_parts, t_peaks = {}, {}
    print(f"  4C-Kondo 2025 Audit: Theta_T={Th_T:.4e}, L_EC50(N4)={L_N4_ThT:.2f}, alpha(N4->T4 @Th_T)={alpha_k_ThT:.2f}, alpha(N4->Q4 @L0=10)={alpha_k_10:.2f}")
    print(f"     L_EC50(V4@Th_T)={L_V4_ThT}, L_EC50(G4@Th_T)={L_G4_ThT} (non-activatable!)")
    for LT in [1e5, 1e4, 1e3]:
        tp = brentq(lambda t: (CN_k(LT, t)**2 / (CN_k(LT, t)**2 + Th_T**2)) - 0.1, 0.5, 20.0)
        tc = brentq(lambda t: (sum(Z_tc(LT, t)) / ZC0) - 1.0, 2.0, 20.0)
        rp = minimize_scalar(lambda t: sum(Z_tc(LT, t)) / ZC0, bounds=(0.1, tc), method="bounded")
        t_parts[LT], t_peaks[LT] = tp, rp.x
        print(f"     TCR/CAR L_T={LT:7.0e}: tau_part={tp:.3f}s, tau_cross={tc:.3f}s, tau_peak={rp.x:.3f}s, FC_min={rp.fun:.4f}, peak/part={rp.x/tp:.3f}")
    shift_part = t_parts[1e3] / t_parts[1e5]
    shift_peak = t_peaks[1e3] / t_peaks[1e5]
    print(f"     100x L_T shift (1e5->1e3): tau_part shifts {shift_part:.2f}x vs tau_peak shifts {shift_peak:.2f}x (adaptive-plateau collapse breakdown!)")
    assert np.isinf(L_V4_ThT) and np.isinf(L_G4_ThT)
    assert alpha_k_ThT > 11.0 and shift_part < 1.2 and shift_peak > 2.2
    print("  [PASS] Block 4 verified\n")


# ==============================================================================
# BLOCK 5: THEOREM 5 — EXACT HETEROGENEOUS-RATE MFPT & CUI-MEHTA SPEED RESOLUTION
# ==============================================================================
def compute_exact_mfpt(N, phi, psi_last, kappa, Rtot, tau, K=10):
    kbind = kappa * Rtot
    koff = 1.0 / tau
    Q = np.zeros((N + 1, N + 1))
    Q[0, 0] = -kbind
    Q[0, 1] = kbind
    for s in range(N):
        rf = psi_last if s == N - 1 else phi
        Q[s + 1, 0] = koff
        Q[s + 1, s + 1] = -(koff + rf)
        if s < N - 1:
            Q[s + 1, s + 2] = rf
    T1_ctmc = solve(Q, -np.ones(N + 1))[0]
    P_pass = ((phi * tau) / (1.0 + phi * tau))**(N - 1) * ((psi_last * tau) / (1.0 + psi_last * tau))
    T1_analytic = (1.0 / kbind + tau) / P_pass - tau
    evals, evecs = np.linalg.eig(Q)
    c_vec = evecs[0, :] * np.linalg.solve(evecs, np.ones(N + 1))
    def S1(t):
        return float(np.real(np.dot(c_vec, np.exp(evals * t))))
    TK_exact, _ = quad(lambda t: max(0.0, S1(t))**K, 0.0, 20.0 * T1_analytic / K + 5.0 * tau, limit=250)
    return T1_analytic, T1_ctmc, TK_exact, P_pass


def verify_block5(recal_N4m2):
    print("=" * 78)
    print("BLOCK 5: THEOREM 5 (EXACT HETEROGENEOUS-RATE MFPT & SPEED-PARADOX RESOLUTION)")
    print("=" * 78)
    k = KONDO_2025_TCR
    psi_min_k = k["phi"] * k["I_th"] / (1.0 + k["I_th"]) + k["psi0"]
    tau_N4_true = TAU_OTI["N4"]

    phi_r, Cm_r, Ith_r, psi0_r = recal_N4m2
    psi_min_r = phi_r * Ith_r / (1.0 + Ith_r) + psi0_r

    cases = [
        ("Kondo 2025 (alone, tau=10s)",         6, k["phi"], k["phi"],   k["kappa"], k["Rtot"], 10.0),
        ("Kondo 2025 (saturated, tau=10s)",     6, k["phi"], psi_min_k,  k["kappa"], k["Rtot"], 10.0),
        ("Recal N=4,m=2 (alone, tau=0.223s)",   4, phi_r,    phi_r,      1e-4,       k["Rtot"], tau_N4_true),
        ("Recal N=4,m=2 (saturated, 0.223s)",   4, phi_r,    psi_min_r,  1e-4,       k["Rtot"], tau_N4_true),
    ]
    res_map = {}
    for label, N, phi, psi_last, kap, Rtot, tau in cases:
        T1_an, T1_ctmc, T10, P_pass = compute_exact_mfpt(N, phi, psi_last, kap, Rtot, tau, K=10)
        rel_err = abs(T1_ctmc - T1_an) / T1_ctmc
        res_map[label] = (T1_an, T10, P_pass)
        print(f"  {label:36s}: P_pass={P_pass:.3e} | T1={T1_an:.4e}s (CTMC err={rel_err:.1e}) | T10_exact={T10:.4e}s (T1/10={T1_an/10:.4e}s)")
        assert rel_err < 1e-9

    sd_k = (res_map["Kondo 2025 (saturated, tau=10s)"][0] + 10.0) / (res_map["Kondo 2025 (alone, tau=10s)"][0] + 10.0)
    sd_k_th = ((k["phi"] * 10.0) / (1 + k["phi"] * 10.0)) / ((psi_min_k * 10.0) / (1 + psi_min_k * 10.0))
    sd_r = (res_map["Recal N=4,m=2 (saturated, 0.223s)"][0] + tau_N4_true) / (res_map["Recal N=4,m=2 (alone, tau=0.223s)"][0] + tau_N4_true)
    sd_r_th = ((phi_r * tau_N4_true) / (1 + phi_r * tau_N4_true)) / ((psi_min_r * tau_N4_true) / (1 + psi_min_r * tau_N4_true))
    Rinh_r = phi_r / psi_min_r
    speedup_T10 = res_map["Kondo 2025 (saturated, tau=10s)"][1] / res_map["Recal N=4,m=2 (saturated, 0.223s)"][1]
    print(f"  Exact slowdown factor: Kondo={sd_k:.2f} (theory={sd_k_th:.2f}, R_inh={k['phi']/psi_min_k:.1f})")
    print(f"                         Recal={sd_r:.2f} (theory={sd_r_th:.2f}, R_inh={Rinh_r:.1f}, fast-step suppression={(1+phi_r*tau_N4_true):.1f}x!)")
    print(f"  Saturated T10 speedup (Kondo 2025 / Recal N=4,m=2): {speedup_T10:.2e}x")
    assert abs(sd_k - sd_k_th) / sd_k_th < 1e-12
    assert abs(sd_r - sd_r_th) / sd_r_th < 1e-12
    assert speedup_T10 > 1e5
    print("  [PASS] Block 5 verified\n")


# ==============================================================================
# BLOCK 6: REVISED SINGLE-LIGAND MODEL COMPARISON (AICc, UNCONSTRAINED N, LOO-CV)
# ==============================================================================
def exact_Lrel_3param(tau, tau0, phi, beta, Rinf, N, m):
    def eval_cn(Lrel, t):
        Phi = (phi * t) / (phi * t + 1.0)
        Am = (Phi**m) / (phi * t + 1.0)
        v = beta * Lrel * t * Am
        psi = phi * (1.0 / (1.0 + v) + 1.0 / Rinf)
        return Lrel * t * (Phi**(N - 1)) * (psi * t) / (psi * t + 1.0)
    Th = eval_cn(1.0, tau0)
    Phi = (phi * tau) / (phi * tau + 1.0)
    Am = (Phi**m) / (phi * tau + 1.0)
    K = Th * beta * Am / (Phi**(N - 1))
    pt = phi * tau
    a = pt
    b = pt * (Rinf + 1.0) - K * (pt + Rinf)
    c = -K * (pt * (Rinf + 1.0) + Rinf)
    v = (-b + np.sqrt(max(0.0, b * b - 4.0 * a * c))) / (2.0 * a)
    return v / (beta * tau * Am)


def fit_pure_kpr_logspace(tau0, ts, y_obs, Nmax):
    """Fit 2-param pure KPR in log10 space (no power overflow) up to N <= Nmax."""
    best = (np.inf, None)
    n_starts = [v for v in (1.0, 2.0, 4.0, 8.0, 15.0, 35.0, 80.0, 200.0) if v <= Nmax]
    for N0 in n_starts:
        for lp0 in (-1.0, 0.0, 1.0, 2.0, 3.0, 4.0):
            def lk(x):
                Nn, lp = x[0], x[1]
                if not (0.0 <= Nn <= Nmax and -4.0 <= lp <= 7.0):
                    return 1e9
                pp = 10.0**lp
                lP0 = np.log10((pp * tau0) / (pp * tau0 + 1.0))
                lPs = np.log10((pp * ts) / (pp * ts + 1.0))
                pred = np.log10(tau0 / ts) + Nn * (lP0 - lPs)
                return float(np.mean((pred - y_obs)**2))
            rk = minimize(lk, [N0, lp0], method="Nelder-Mead", options={"maxiter": 4000})
            if rk.fun < best[0]:
                best = (float(rk.fun), rk.x)
    # Exact N -> inf deterministic time-delay limit (1-param: tau_kp = N / phi)
    dx = (1.0 / ts - 1.0 / tau0) / np.log(10.0)
    y_rem = y_obs - np.log10(tau0 / ts)
    tau_kp = max(0.0, float(np.dot(dx, y_rem) / np.dot(dx, dx)))
    mse_inf = float(np.mean((tau_kp * dx - y_rem)**2))
    return best[0], best[1], mse_inf, tau_kp


def fit_sat_akpr_3param(tau0, ts, y_obs, nm_list, seed, n_restarts=30):
    rng = np.random.default_rng(seed)
    best = (np.inf, None)
    for (Nn, mm) in nm_list:
        for _ in range(n_restarts):
            x0 = np.array([rng.uniform(-1.5, 2.8), rng.uniform(-5.0, 2.5), rng.uniform(0.5, 4.5)])
            def la(x):
                lp, lb, lR = x
                if not (-3.0 <= lp <= 4.0 and -8.0 <= lb <= 5.0 and 0.1 <= lR <= 6.0):
                    return 1e9
                ps = np.array([exact_Lrel_3param(t, tau0, 10.0**lp, 10.0**lb, 10.0**lR, Nn, mm) for t in ts])
                return float(np.mean((np.log10(ps) - y_obs)**2))
            ra = minimize(la, x0, method="Nelder-Mead", options={"maxiter": 1800})
            if ra.fun < best[0]:
                best = (float(ra.fun), (Nn, mm, ra.x))
    return best[0], best[1]


def compute_ics(mse, n, k):
    aic = n * np.log(mse) + 2.0 * k
    bic = n * np.log(mse) + k * np.log(n)
    # AICc without counting residual variance sigma^2 (p = k)
    aicc_k = aic + 2.0 * k * (k + 1.0) / (n - k - 1.0) if n > k + 1 else np.inf
    # Hurvich & Tsai (1989) AICc counting residual variance sigma^2 (p = k + 1)
    p = k + 1.0
    aicc_ht = (n * np.log(mse) + 2.0 * p + 2.0 * p * (p + 1.0) / (n - p - 1.0)) if n > p + 1 else np.inf
    return aic, bic, aicc_k, aicc_ht


def verify_block6():
    print("=" * 78)
    print("BLOCK 6: SINGLE-LIGAND MODEL COMPARISON (AICc, UNCONSTRAINED N, LOO-CV)")
    print("=" * 78)

    pot_oti = json.loads(load_data_text("potencies_df_2021.json"))

    # 6A: OT-I OLS slopes against Huhn 2026 active KD
    print("  6A: OT-I OLS discrimination power alpha against Huhn et al. (2026) active KD:")
    for ds_name, peps in [
        ("Daniels 2006", ["N4", "Q4", "T4", "Q7", "V4", "G4", "E1"]),
        ("Zehn 2009",    ["N4", "A2", "Q4", "T4", "V4"]),
        ("Achar 2020",   ["N4", "A2", "Q4", "T4", "V4", "G4"]),
        ("Achar 2021",   ["N4", "A2", "Q4", "T4", "V4", "G4", "E1"]),
    ]:
        xs = np.log10([HUHN_2026_TABLE1[p][0] for p in peps])
        ys = np.log10([pot_oti[ds_name][p] for p in peps])
        slope, _ = np.polyfit(xs, ys, 1)
        r2 = np.corrcoef(xs, ys)[0, 1]**2
        print(f"    {ds_name:14s} (n={len(peps)}): alpha_OLS = {slope:.3f}, R^2 = {r2:.4f}")

    # 6B: Parse raw Pettmann 2021 1G4 CSVs
    kd_1g4, kd_1g4_sd, kd_1g4_n = {}, {}, {}
    rows = list(csv.reader(io.StringIO(load_data_text("pettmann_1g4/fig1_data2.csv"))))
    for row in rows[2:]:
        if not row or not row[0].strip():
            continue
        name = row[0].strip().replace("NYE ", "")
        kd_1g4[name] = float(row[6])
        kd_1g4_sd[name] = float(row[7])
        kd_1g4_n[name] = int(row[9])
    tau_1g4 = {p: 1.0 / (0.05 * v) for p, v in kd_1g4.items()}

    def fit_p15(concs, resps, rel=False):
        mask = (concs > 0) & np.isfinite(resps)
        c, r = concs[mask], resps[mask]
        order = np.argsort(c)
        c, r = c[order], r[order]
        target = np.min(resps[np.isfinite(resps)]) + 15.0 if rel else 15.0
        if np.max(r) < target or np.min(r) > target:
            return np.nan
        for i in range(len(c) - 1):
            if r[i] <= target <= r[i + 1] and r[i + 1] > r[i]:
                frac = (target - r[i]) / (r[i + 1] - r[i])
                return 10.0**(np.log10(c[i]) + frac * (np.log10(c[i + 1]) - np.log10(c[i])))
        return np.nan

    cohorts = {}
    for cname, sub, rel in [("Naive+DC", "naive", False), ("Blasts+U87", "blasts", True)]:
        exps = []
        alphas_e = []
        for rel_fp in list_embedded_prefix(f"pettmann_1g4/{sub}/"):
            rows = list(csv.reader(io.StringIO(load_data_text(rel_fp))))
            hdr = [h.strip() for h in rows[0]]
            concs = np.array([float(r[0]) for r in rows[1:] if r and r[0]])
            d = {}
            for j, p in enumerate(hdr[1:], 1):
                if p not in kd_1g4:
                    continue
                vals = []
                for r in rows[1:]:
                    if not r or not r[0]:
                        continue
                    try:
                        vals.append(float(r[j]))
                    except ValueError:
                        vals.append(np.nan)
                p15 = fit_p15(concs, np.array(vals), rel=rel)
                if np.isfinite(p15):
                    d[p] = p15
            if "9V" in d and len(d) >= 4:
                kds_e = [kd_1g4[k] for k in d]
                p15_e = [d[k] for k in d]
                alphas_e.append(np.polyfit(np.log10(kds_e), np.log10(p15_e), 1)[0])
                exps.append({k: v / d["9V"] for k, v in d.items()})
        cohorts[cname] = (exps, alphas_e)

    print("  6B: Human 1G4 per-experiment OLS alpha (Pettmann 2021 raw APC CSVs):")
    print(f"    Naive+DC = {np.mean(cohorts['Naive+DC'][1]):.3f} +/- {np.std(cohorts['Naive+DC'][1]):.3f} (n={len(cohorts['Naive+DC'][1])}), "
          f"Blasts+U87 = {np.mean(cohorts['Blasts+U87'][1]):.3f} +/- {np.std(cohorts['Blasts+U87'][1]):.3f} (n={len(cohorts['Blasts+U87'][1])})")

    # 6C: Fair single-ligand model comparison across all 7 datasets with AICc & unconstrained N <= 100 (and N -> inf)
    print("  6C: Single-ligand AICc audit (Sat AKPR k=3 minus Pure KPR k=2; POSITIVE favours Pure KPR):")
    peps_1g4 = ["9V", "6V", "3Y", "4D", "6T", "4A", "5Y", "5F"]
    ds_specs = [
        ("OT-I Achar 2021 (N4..G4)", np.array([TAU_OTI[p] for p in ["N4","A2","Q4","T4","V4","G4"]]),
         np.log10([pot_oti["Achar 2021"][p] for p in ["A2","Q4","T4","V4","G4"]]), [(2,0),(3,1),(4,2)], 601),
        ("OT-I Achar 2021 (N4..E1)", np.array([TAU_OTI[p] for p in ["N4","A2","Q4","T4","V4","G4","E1"]]),
         np.log10([pot_oti["Achar 2021"][p] for p in ["A2","Q4","T4","V4","G4","E1"]]), [(2,0),(3,1),(4,2)], 602),
        ("OT-I Daniels 2006 (N4..E1)", np.array([TAU_OTI[p] for p in ["N4","Q4","T4","Q7","V4","G4","E1"]]),
         np.log10([pot_oti["Daniels 2006"][p] for p in ["Q4","T4","Q7","V4","G4","E1"]]), [(2,0),(3,1),(4,2)], 603),
        ("OT-I Achar 2020 (N4..G4)", np.array([TAU_OTI[p] for p in ["N4","A2","Q4","T4","V4","G4"]]),
         np.log10([pot_oti["Achar 2020"][p] for p in ["A2","Q4","T4","V4","G4"]]), [(2,0),(3,1),(4,2)], 604),
    ]
    pooled_exps = cohorts["Naive+DC"][0] + cohorts["Blasts+U87"][0]
    for gname, exps, sd in [
        ("1G4 Naive+DC (n=5)", cohorts["Naive+DC"][0], 701),
        ("1G4 Blasts+U87 (n=5)", cohorts["Blasts+U87"][0], 702),
        ("1G4 Pooled (n=10)", pooled_exps, 703),
    ]:
        peps = [p for p in peps_1g4 if sum(p in e for e in exps) >= 3]
        ym = {p: float(np.mean([np.log10(e[p]) for e in exps if p in e])) for p in peps}
        ds_specs.append((gname, np.array([tau_1g4[p] for p in peps]), np.array([ym[p] for p in peps[1:]]), [(1,0),(2,0),(3,1)], sd))

    best_akpr_topo = {}
    for name, taus, y_obs, nm_list, sd in ds_specs:
        n = len(y_obs)
        lx = np.log10(taus[0] / taus[1:])
        alpha_pl = float(np.dot(lx, y_obs) / np.dot(lx, lx))
        mse_pl = float(np.mean((alpha_pl * lx - y_obs)**2))
        mse_k10, x_k10, mse_kinf, tkp_inf = fit_pure_kpr_logspace(taus[0], taus[1:], y_obs, 10.0)
        mse_k100, x_k100, _, _ = fit_pure_kpr_logspace(taus[0], taus[1:], y_obs, 100.0)
        mse_a, x_a = fit_sat_akpr_3param(taus[0], taus[1:], y_obs, nm_list, sd)
        best_akpr_topo[name] = (x_a[0], x_a[1])

        ic_k10 = compute_ics(mse_k10, n, 2)
        ic_k100 = compute_ics(mse_k100, n, 2)
        ic_kinf = compute_ics(mse_kinf, n, 1)
        ic_a = compute_ics(mse_a, n, 3)

        dAICc_10 = ic_a[2] - ic_k10[2]
        dAICc_100 = ic_a[2] - ic_k100[2]
        dAICc_ht_100 = ic_a[3] - ic_k100[3]
        print(f"    {name:26s} (n={n}): PL={np.sqrt(mse_pl):.4f} | KPR(N<=10)={np.sqrt(mse_k10):.4f}(N={x_k10[0]:4.1f}) | "
              f"KPR(N<=100)={np.sqrt(mse_k100):.4f}(N={x_k100[0]:5.1f}) | KPR(N->inf)={np.sqrt(mse_kinf):.4f} | "
              f"SatAKPR(N={x_a[0]},m={x_a[1]})={np.sqrt(mse_a):.4f}")
        print(f"       Delta(Sat - KPR): [N<=10] dAIC={ic_a[0]-ic_k10[0]:+6.2f}, dAICc(p=k)={dAICc_10:+6.2f} | "
              f"[N<=100] dAIC={ic_a[0]-ic_k100[0]:+6.2f}, dAICc(p=k)={dAICc_100:+6.2f}, dAICc(p=k+1)={dAICc_ht_100:+6.2f}")
        # Assert honest result: once N <= 10 bound is lifted, EVERY dataset has dAICc(p=k) > 0!
        assert dAICc_100 > 0.0, f"Unexpected negative dAICc_100 on {name}: {dAICc_100}"
        assert dAICc_ht_100 > 0.0

    # 6D: Leave-One-Out Cross-Validation (LOO-CV) RMSE on core benchmark datasets
    print("  6D: Leave-One-Out CV RMSE (Pure KPR N<=100 vs Sat AKPR at selected topology):")
    for name, taus, y_obs, _, sd in [ds_specs[0], ds_specs[1], ds_specs[6]]:
        Nn, mm = best_akpr_topo[name]
        errs_k, errs_a = [], []
        for i in range(len(y_obs)):
            mask = np.arange(len(y_obs)) != i
            _, xk, _, _ = fit_pure_kpr_logspace(taus[0], taus[1:][mask], y_obs[mask], 100.0)
            pp = 10.0**xk[1]
            pk = float(np.log10(taus[0] / taus[1 + i]) + xk[0] * (np.log10((pp * taus[0]) / (pp * taus[0] + 1.0)) - np.log10((pp * taus[1 + i]) / (pp * taus[1 + i] + 1.0))))
            errs_k.append(pk - y_obs[i])
            _, xa = fit_sat_akpr_3param(taus[0], taus[1:][mask], y_obs[mask], [(Nn, mm)], sd + 50 + i, n_restarts=15)
            pa = float(np.log10(exact_Lrel_3param(taus[1 + i], taus[0], 10.0**xa[2][0], 10.0**xa[2][1], 10.0**xa[2][2], Nn, mm)))
            errs_a.append(pa - y_obs[i])
        print(f"    {name:26s}: LOO-CV PureKPR(N<=100)={np.sqrt(np.mean(np.array(errs_k)**2)):.4f} vs SatAKPR(N={Nn},m={mm})={np.sqrt(np.mean(np.array(errs_a)**2)):.4f}")

    # 6E: Non-parametric Monte Carlo local slopes (qualitative peak-and-flatten diagnostic; MHC-loading caveat applies)
    rng = np.random.default_rng(2026)
    n_mc = 10000
    kd_mc = {p: HUHN_2026_TABLE1[p][0] * np.exp(rng.normal(0.0, np.log(HUHN_2026_TABLE1[p][1]) / np.sqrt(HUHN_2026_TABLE1[p][2]), n_mc))
             for p in ("N4", "T4", "V4", "G4", "E1")}
    print("  6E: Non-parametric MC local slopes (10,000 draws; qualitative check, subject to APC loading caveat):")
    for ds_name in ("Achar 2021", "Daniels 2006"):
        ds = pot_oti[ds_name]
        a1 = np.log10(ds["T4"] / ds["N4"]) / np.log10(kd_mc["T4"] / kd_mc["N4"])
        a2 = np.log10(ds["G4"] / ds["T4"]) / np.log10(kd_mc["G4"] / kd_mc["T4"])
        a3 = np.log10(ds["E1"] / ds["G4"]) / np.log10(kd_mc["E1"] / kd_mc["G4"])
        p_nonmono = float(np.mean(a2 > a3))
        print(f"    OT-I {ds_name:12s}: N4->T4={np.median(a1):.2f} [{np.percentile(a1,2.5):.2f},{np.percentile(a1,97.5):.2f}] | "
              f"T4->G4={np.median(a2):.2f} [{np.percentile(a2,2.5):.2f},{np.percentile(a2,97.5):.2f}] | "
              f"G4->E1={np.median(a3):.2f} [{np.percentile(a3,2.5):.2f},{np.percentile(a3,97.5):.2f}] | P(T4->G4 > G4->E1)={p_nonmono:.5f}")
        assert p_nonmono > 0.999

    ym_pool = {p: float(np.mean([np.log10(e[p]) for e in pooled_exps if p in e])) for p in peps_1g4}
    yse_pool = {p: float(np.std([np.log10(e[p]) for e in pooled_exps if p in e], ddof=1) / np.sqrt(sum(p in e for e in pooled_exps))) if p != "9V" else 0.0 for p in peps_1g4}
    kd_m = np.array([kd_1g4[p] for p in peps_1g4])
    kd_se = np.array([kd_1g4_sd[p] / np.sqrt(kd_1g4_n[p]) for p in peps_1g4])
    ym_arr = np.array([ym_pool[p] for p in peps_1g4])
    yse_arr = np.array([yse_pool[p] for p in peps_1g4])
    kd_draw = np.maximum(0.1, rng.normal(kd_m, kd_se, size=(n_mc, len(peps_1g4))))
    y_draw = rng.normal(ym_arr, yse_arr, size=(n_mc, len(peps_1g4)))
    a_6t4a = (y_draw[:, 5] - y_draw[:, 4]) / np.log10(kd_draw[:, 5] / kd_draw[:, 4])
    a_4d4a = (y_draw[:, 5] - y_draw[:, 3]) / np.log10(kd_draw[:, 5] / kd_draw[:, 3])
    a_4a5f = (y_draw[:, 7] - y_draw[:, 5]) / np.log10(kd_draw[:, 7] / kd_draw[:, 5])
    p_6t = float(np.mean(a_6t4a > a_4a5f))
    p_4d = float(np.mean(a_4d4a > a_4a5f))
    print(f"    1G4 Pooled (n=10): 6T->4A={np.median(a_6t4a):.2f} [{np.percentile(a_6t4a,2.5):.2f},{np.percentile(a_6t4a,97.5):.2f}] (P>4A->5F: {p_6t:.4f}) | "
          f"4D->4A={np.median(a_4d4a):.2f} [{np.percentile(a_4d4a,2.5):.2f},{np.percentile(a_4d4a,97.5):.2f}] (P: {p_4d:.4f}) | "
          f"4A->5F={np.median(a_4a5f):.2f} [{np.percentile(a_4a5f,2.5):.2f},{np.percentile(a_4a5f,97.5):.2f}]")
    assert p_6t > 0.995 and p_4d > 0.95
    print("  [PASS] Block 6 verified (single-ligand parametric comparison honestly inconclusive/favors pure KPR under AICc)\n")


# ==============================================================================
# BLOCK 7: JOINT 4-PARAM RECALIBRATION, PURE-KPR MIXTURE FAILURE, & SELF m-LAW
# ==============================================================================
def verify_block7():
    print("=" * 78)
    print("BLOCK 7: 4-PARAM RECALIBRATION, PURE-KPR MIXTURE FAILURE & SELF m-LAW")
    print("=" * 78)
    achar21 = json.loads(load_data_text("potencies_df_2021.json"))["Achar 2021"]

    Rtot = KONDO_2025_TCR["Rtot"]
    kappa = KONDO_2025_TCR["kappa"]  # 1e-4 s^-1
    L0 = 18.4   # Kondo 2025 E2aPBX N4 EC50 molecule count
    L1 = 184.0  # 10x EC50
    L2_hi = 5e4
    pnames = ["N4", "A2", "Q4", "T4", "V4", "G4"]
    taus = np.array([TAU_OTI[p] for p in pnames])
    y_obs = np.log10([achar21[p] for p in pnames[1:]])

    # Unconstrained Pure KPR baseline with exact finite-Rtot Rb across N = 4..100 + exact mixture FC!
    print("  7A: Exact finite-Rtot Pure KPR baseline across N = 4..100 (decisive failure on mixture antagonism):")
    for N in (4, 6, 10, 20, 100):
        best_phi = (np.inf, None)
        for lp0 in (0.5, 1.5, 2.5, 3.5):
            def lk(x):
                phi = 10.0**x[0]
                Rb0 = rb_1lig(L0, taus[0], Rtot, kappa)
                Th = Rb0 * ((phi * taus[0]) / (1.0 + phi * taus[0]))**N
                ps = [exact_Lec50_6F(t, Th, phi, kappa, Rtot, N) / L0 for t in taus[1:]]
                if not np.all(np.isfinite(ps)):
                    return 1e9
                return float(np.mean((np.log10(ps) - y_obs)**2))
            rk = minimize(lk, [lp0], method="Nelder-Mead")
            if rk.fun < best_phi[0]:
                best_phi = (float(rk.fun), 10.0**rk.x[0])
        phi = best_phi[1]
        Rb1_0 = rb_1lig(L1, taus[0], Rtot, kappa)
        O1 = Rb1_0 * ((phi * taus[0]) / (1.0 + phi * taus[0]))**N
        fcs = {}
        for p in ("T4", "V4", "G4"):
            tp = TAU_OTI[p]
            Rb1, Rb2, _, _, _ = rb_2lig(L1, taus[0], L2_hi, tp, Rtot, kappa)
            fcs[p] = (Rb1 * ((phi * taus[0]) / (1.0 + phi * taus[0]))**N + Rb2 * ((phi * tp) / (1.0 + phi * tp))**N) / O1
        print(f"    Pure KPR N={N:3d}: phi={phi:7.2f} s^-1, single-lig RMSE={np.sqrt(best_phi[0]):.4f} dec | "
              f"exact finite-Rtot FC(L2=5e4): T4={fcs['T4']:.4f}, V4={fcs['V4']:.4f}, G4={fcs['G4']:.4f}")
        # Assert pure KPR cannot produce antagonism (< 0.99) at ANY N even with exact finite-Rtot receptor competition!
        assert fcs["V4"] > 1.0 and fcs["G4"] > 0.995

    # Distributed self-pMHC repertoire (200 deterministic lognormal quantiles, median 10 mM, >= Catnb 2024 uM, sum=1e5)
    u_q = (np.arange(200) + 0.5) / 200.0
    kd_dist = np.maximum(2024.0, 10000.0 * np.exp(0.9 * norm.ppf(u_q)))
    L_dist = np.full(200, 1e5 / 200.0)
    tau_dist = 1.0 / (KON_OTI * kd_dist)

    print("  7B: Joint 4-param Revised AKPR recalibration (fixed Kondo kappa=1e-4, Rtot) & self-background m-law:")
    recal_results = {}
    fc_self_list = []
    snr_list = []
    for (N, m) in [(2, 0), (3, 1), (4, 2), (5, 3)]:
        best = (np.inf, None)
        rng = np.random.default_rng(700 + 10 * N + m + len(pnames))
        for _ in range(30):
            x0 = np.array([rng.uniform(0.5, 2.5), rng.uniform(1.5, 4.8), rng.uniform(-4.5, -1.5), rng.uniform(-3.5, -1.0)])
            def loss(x):
                lphi, lCm, lIth, lrat = x
                if not (-0.5 <= lphi <= 3.5 and -4.0 <= lCm <= 6.0 and -6.0 <= lIth <= 0.0 and -4.5 <= lrat <= -0.2):
                    return 1e9
                phi, Cm_th, I_th = 10.0**lphi, 10.0**lCm, 10.0**lIth
                psi0 = phi * (10.0**lrat)
                Th = solve_akpr_2lig(L0, taus[0], 0.0, taus[0], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
                errs = []
                for t, y in zip(taus[1:], y_obs):
                    Lp = exact_Lec50_f1k1(t, Th, phi, kappa, Cm_th, I_th, psi0, Rtot, N, m)
                    errs.append(4.0 if (not np.isfinite(Lp) or Lp > 1e12) else (np.log10(Lp / L0) - y))
                mse = float(np.mean(np.array(errs)**2))
                CN_ag = solve_akpr_2lig(L1, taus[0], 0.0, taus[0], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
                fc_g4 = solve_akpr_2lig(L1, taus[0], L2_hi, TAU_OTI["G4"], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / CN_ag
                fc_v4 = solve_akpr_2lig(L1, taus[0], L2_hi, TAU_OTI["V4"], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / CN_ag
                psi_min = phi * I_th / (I_th + 1.0) + psi0
                kbind = kappa * Rtot
                Psat = (((phi * taus[0]) / (phi * taus[0] + 1.0))**(N - 1)) * ((psi_min * taus[0]) / (psi_min * taus[0] + 1.0))
                T10_sat = ((1.0 / kbind + taus[0]) / Psat - taus[0]) / 10.0
                pen = (4.0 * max(0.0, np.log10(max(fc_g4, 1e-6) / 0.15))**2
                       + 2.0 * max(0.0, np.log10(max(fc_v4, 1e-6) / 0.25))**2
                       + 2.0 * max(0.0, np.log10(max(T10_sat, 1e-3) / 30.0))**2)
                return mse + pen
            res = minimize(loss, x0, method="Nelder-Mead", options={"maxiter": 1400})
            if res.fun < best[0]:
                best = (float(res.fun), res.x)

        x = best[1]
        phi, Cm_th, I_th = 10.0**x[:3]
        psi0 = phi * (10.0**x[3])
        psi_min = phi * I_th / (1.0 + I_th) + psi0
        Rinh = phi / psi_min

        Th = solve_akpr_2lig(L0, taus[0], 0.0, taus[0], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        preds = [exact_Lec50_f1k1(t, Th, phi, kappa, Cm_th, I_th, psi0, Rtot, N, m) / L0 for t in taus]
        Th6f = rb_1lig(L0, taus[0], Rtot, kappa) * ((phi * taus[0]) / (1.0 + phi * taus[0]))**N
        preds6f = [exact_Lec50_6F(t, Th6f, phi, kappa, Rtot, N) / L0 for t in taus]
        rmse = float(np.sqrt(np.mean([(np.log10(p) - y)**2 for p, y in zip(preds[1:], y_obs)])))

        CN_ag = solve_akpr_2lig(L1, taus[0], 0.0, taus[0], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0]
        fcs_hi = {p: solve_akpr_2lig(L1, taus[0], L2_hi, TAU_OTI[p], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / CN_ag
                  for p in ("T4", "V4", "G4", "Catnb", "E1")}
        fcs_lo = {p: solve_akpr_2lig(L1, taus[0], 5e2, TAU_OTI[p], phi, kappa, Cm_th, I_th, 1, psi0, Rtot, N, m, 1)[0] / CN_ag
                  for p in ("Q4", "T4", "V4", "G4", "Catnb")}

        kt1 = kappa * taus[0]
        kts = kappa * tau_dist
        F_d = brentq(lambda Fv: Fv + L1 * (kt1 * Fv) / (1 + kt1 * Fv) + np.sum(L_dist * (kts * Fv) / (1 + kts * Fv)) - Rtot, 0.0, Rtot, xtol=1e-13)
        Rb1_d = L1 * (kt1 * F_d) / (1 + kt1 * F_d)
        Rbs_d = L_dist * (kts * F_d) / (1 + kts * F_d)
        Phi1 = (phi * taus[0]) / (phi * taus[0] + 1.0)
        Phis = (phi * tau_dist) / (phi * tau_dist + 1.0)
        M_tot = Rb1_d / (phi * taus[0] + 1.0) * (Phi1**m) + np.sum(Rbs_d / (phi * tau_dist + 1.0) * (Phis**m))
        I_d = M_tot / (Cm_th + M_tot)
        psi_d = phi * I_th / (I_th + I_d) + psi0
        CN_mix_d = Rb1_d * (Phi1**(N - 1)) * (psi_d * taus[0]) / (psi_d * taus[0] + 1.0) + np.sum(Rbs_d * (Phis**(N - 1)) * (psi_d * tau_dist) / (psi_d * tau_dist + 1.0))
        fc_dist = float(CN_mix_d / CN_ag)

        F_10 = brentq(lambda Fv: Fv + 10.0 * (kt1 * Fv) / (1 + kt1 * Fv) + np.sum(L_dist * (kts * Fv) / (1 + kts * Fv)) - Rtot, 0.0, Rtot, xtol=1e-13)
        Rb10 = 10.0 * (kt1 * F_10) / (1 + kt1 * F_10)
        Rbs10 = L_dist * (kts * F_10) / (1 + kts * F_10)
        M10 = Rb10 / (phi * taus[0] + 1.0) * (Phi1**m) + np.sum(Rbs10 / (phi * tau_dist + 1.0) * (Phis**m))
        I10 = M10 / (Cm_th + M10)
        psi10 = phi * I_th / (I_th + I10) + psi0
        CN_sig10 = Rb10 * (Phi1**(N - 1)) * (psi10 * taus[0]) / (psi10 * taus[0] + 1.0)
        CN_bg10 = float(np.sum(Rbs10 * (Phis**(N - 1)) * (psi10 * tau_dist) / (psi10 * tau_dist + 1.0)))
        snr10 = float(CN_sig10 / np.sqrt(CN_sig10 + CN_bg10))
        sb10 = float(CN_sig10 / CN_bg10)

        _, _, T10_0, _ = compute_exact_mfpt(N, phi, phi, kappa, Rtot, taus[0], K=10)
        _, _, T10_s, _ = compute_exact_mfpt(N, phi, psi_min, kappa, Rtot, taus[0], K=10)

        fc_self_list.append(fc_dist)
        snr_list.append(snr10)
        recal_results[(N, m)] = (phi, Cm_th, I_th, psi0)
        print(f"    N={N},m={m}: RMSE={rmse:.4f} dec | phi={phi:.2f}, Cm_th={Cm_th:.2e}, I_th={I_th:.2e}, R_inh={Rinh:.1f}")
        print(f"             FC(5e4): T4={fcs_hi['T4']:.3f}, V4={fcs_hi['V4']:.3f}, G4={fcs_hi['G4']:.3f}, Catnb={fcs_hi['Catnb']:.3f}, E1={fcs_hi['E1']:.3f}")
        print(f"             FC(5e2): Q4={fcs_lo['Q4']:.3f}, T4={fcs_lo['T4']:.3f}, V4={fcs_lo['V4']:.3f}, G4={fcs_lo['G4']:.3f}, Catnb={fcs_lo['Catnb']:.3f}")
        print(f"             Self(1e5 dist): FC={fc_dist:.3f}, S/B(10 N4)={sb10:.1f}, SNR={snr10:.2f} | T10_exact={T10_0:.3f}s -> {T10_s:.3f}s")
        if (N, m) == (4, 2):
            print("             N=4,m=2 WT vs 6F-CD3zeta (Gaud 2023 prediction):")
            for p, pr, p6 in zip(pnames, preds, preds6f):
                print(f"               {p:4s}: obs={achar21[p]:9.1f}  WT={pr:9.1f}  6F={p6:7.1f}  (6F boost={pr/p6:6.1f}x)")
            assert rmse < 0.42
            assert fcs_hi["V4"] < 0.20 and fcs_hi["G4"] < 0.20 and fcs_hi["E1"] > fcs_hi["G4"] * 2.0
            assert fcs_lo["T4"] < fcs_lo["G4"]
            assert (preds[4] / preds6f[4]) > 100.0 and (preds[5] / preds6f[5]) > 200.0 and abs(preds[1] / preds6f[1] - 1.0) < 0.2
            assert T10_s < 2.0

    for i in range(len(fc_self_list) - 1):
        assert fc_self_list[i + 1] > fc_self_list[i], f"Self immunity not increasing in m: {fc_self_list}"
        assert snr_list[i + 1] > snr_list[i], f"SNR not increasing in m: {snr_list}"
    print(f"  Self-background m-selection law verified: FC(1e5 dist-self) = {[round(x,3) for x in fc_self_list]}, SNR = {[round(x,2) for x in snr_list]}")
    print("  [PASS] Block 7 verified\n")
    return recal_results[(4, 2)]


def main():
    t0 = time.time()
    verify_block1()
    verify_block2()
    recal_N4m2 = verify_block7()
    verify_block3(recal_N4m2)
    verify_block4()
    verify_block5(recal_N4m2)
    verify_block6()
    print("=" * 78)
    print(f"ALL 7 VERIFICATION BLOCKS PASSED SUCCESSFULLY in {time.time() - t0:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
