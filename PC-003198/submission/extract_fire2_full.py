#!/usr/bin/env python3
"""
Reproducible FIRE-2 DR2 z=0 snapshot extraction pipeline for PC-003198:
  "The radial acceleration relation and its intrinsic scatter in LCDM disk galaxy simulations"

Downloads raw z=0 HDF5 snapshots (snapshot_600 / snapdir_600) and Rockstar halo
catalogs (halo_600.hdf5, where available) for all 49 public FIRE-2 DR2 galaxies
from the Flatiron Institute public release archive:
  https://users.flatironinstitute.org/~mgrudic/fire2_public_release/core/
(Wetzel et al. 2023, ApJS 265, 44; Wetzel et al. 2025, FIRE-2 DR2).

Outputs the exact two CSV tables embedded in verify.py:
  - fire2_meta.csv     (49 rows, 35 columns)
  - fire2_profiles.csv (4,410 rows = 49 galaxies x 90 radial bins, 30 columns)

Extracted quantities per galaxy:
  1. Host centering via clean Rockstar catalog (mass.lowres / mass.200m < 0.01;
     top-1 host for isolated runs, top-2 hosts for ELVIS Local Group pairs; Core
     host hint reused for MHD+/CR siblings without Rockstar catalogs; 50 kpc 3D
     high-res dark-matter halo peak fallback for m11a/c/v pairs), refined by
     iterative mass-weighted stellar shrinking sphere to 1 kpc.
  2. Disk alignment to the angular momentum of cold HI gas (r < 15 kpc, T < 2e4 K,
     m_HI > 0; fallback to stars r < 15 kpc if < 200 cold HI particles).
  3. Spherical enclosed mass & acceleration profiles (g_tot_sph, g_bar_sph) via
     exact cumulative radial histograms over 90 radial bins from 0.25 to 45 kpc.
  4. Direct multipole-free midplane gravitational acceleration (g_tot_mid,
     g_bar_hi_mid, g_star_mid, g_hi_mid) averaged over N_phi = 12 midplane
     azimuths with Plummer softening eps = 0.06 kpc (keeping up to 200k inner
     r < 15 kpc and 100k/80k outer 15 <= r < 65 kpc mass-conserving particles).
  5. Cold-HI (T < 2e4 K, m_HI > 0) cylindrical kinematics (V_phi_HI weighted
     median; sigma_phi_HI, sigma_R_HI mass-weighted dispersions; N_HI_bin;
     face-on neutral-H surface density Sigma_HI in Msun/pc^2; R_HI_1).
  6. Direct 4-component midplane pressure budget: volume-weighted (V_i = m_i/rho_i)
     cylindrical-annulus averages (|z| < max(2.0, 0.25 R)) for both cold HI
     (_cold) and all disk gas (_disk): density rho [Msun/kpc^3], thermal pressure
     P_th = (2/3) rho u, magnetic pressure P_B = |B|^2 / (8 pi), and cosmic-ray
     pressure P_CR = (1/3) E_CR_phys / V_i [all in Msun kpc^-3 (km/s)^2].
  7. 3D projected 4-azimuth mock HI tilted-ring harmonic fits (i = 60 deg,
     phi_obs in {0, 45, 90, 135} deg): HI-mass-weighted 2nd-order harmonic fit
       v_los(theta) = c0 + c1 sin(i) cos(theta) + s1 sin(i) sin(theta)
                         + c2 sin(i) cos(2 theta) + s2 sin(i) sin(2 theta)
     in deprojected elliptical rings, giving Vrot_p0..3 = c1, residual slos_p0..3,
     approaching/receding asymmetry A_kin_0..3 & A_kin_med, V_over_sig_med, and
     non-circular harmonic fraction f_nc_med over observable rings
     (R >= 0.5 kpc, Sigma_HI >= 1 Msun/pc^2, Vrot > 5 km/s).

Dependencies: Python 3 stdlib + numpy + h5py ONLY.
Raw snapshots are deleted immediately after each extraction unless --keep-snaps
is supplied. Supports multi-process extraction and per-galaxy resumable caching.
"""
import argparse
import concurrent.futures
import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import h5py
import numpy as np

BASE_URL = "https://users.flatironinstitute.org/~mgrudic/fire2_public_release/core"

# Physical constants matching verify.py and GIZMO FIRE-2 unit conventions
G_KPC = 4.30091e-6        # kpc (km/s)^2 / Msun
KPC_M = 3.08567758e19     # m / kpc
KPC_CM = 3.08567758e21    # cm / kpc
KMS_MS = 1.0e3            # (m/s) / (km/s)
ACC_CONV = (KMS_MS ** 2) / KPC_M
M_PROTON_G = 1.6726219e-24
K_BOLTZ_CGS = 1.380649e-16
MSUN_G = 1.989e33
# 1 Msun kpc^-3 (km/s)^2 expressed in erg cm^-3 (dyne cm^-2):
UNIT_P_CGS = (MSUN_G / (KPC_CM ** 3)) * 1.0e10

R_GRID = np.unique(np.concatenate([
    np.arange(0.25, 10.01, 0.25),
    np.arange(10.5, 25.01, 0.5),
    np.arange(26.0, 45.01, 1.0),
]))  # 90 radial bins from 0.25 to 45.0 kpc

META_FIELDS = [
    "sim_suite", "feedback", "galaxy_id", "halo_base",
    "center_x", "center_y", "center_z",
    "M_star_30", "M_gas_30", "M_HIHe_30", "M_bar_30", "M_bar_HI_30", "f_gas_30",
    "R_eff_star", "R_90_star", "Sigma_eff_star", "R_HI_1",
    "V_max", "V_flat", "kappa_gas", "kappa_star",
    "gamma_dm_05_2kpc", "gamma_dm_1_3kpc",
    "has_B", "has_CR",
    "A_kin_med", "V_over_sig_med", "f_nc_med",
    "A_kin_0", "A_kin_1", "A_kin_2", "A_kin_3",
    "n_star_65", "n_gas_65", "n_dm_65",
]

PROF_FIELDS = [
    "sim_suite", "galaxy_id", "halo_base", "r_kpc",
    "g_tot_sph", "g_bar_sph", "g_tot_mid", "g_bar_hi_mid", "g_star_mid", "g_hi_mid",
    "V_phi_HI", "sigma_phi_HI", "sigma_R_HI", "N_HI_bin", "Sigma_HI",
    "rho_cold", "Pth_cold", "PB_cold", "PCR_cold",
    "rho_disk", "PB_disk", "PCR_disk",
    "Vrot_p0", "slos_p0", "Vrot_p1", "slos_p1",
    "Vrot_p2", "slos_p2", "Vrot_p3", "slos_p3",
]

# Complete catalog of all 46 public FIRE-2 DR2 z=0 snapshots -> 49 galaxies
# Each entry: (rel_path, core_hint_rel_or_None, [(galaxy_id, suite, feedback, halo_base, host_rank), ...])
SNAPSHOT_JOBS = [
    # --- Core suite: 16 isolated + 3 ELVIS Local Group pairs = 22 galaxies (20 SPARC-mass + 2 UF) ---
    ("m11b_res2100", None, [("m11b_core", "FIRE2_Core", "bursty_SN", "m11b", 0)]),
    ("m11d_res7100", None, [("m11d_core", "FIRE2_Core", "bursty_SN", "m11d", 0)]),
    ("m11e_res7100", None, [("m11e_core", "FIRE2_Core", "bursty_SN", "m11e", 0)]),
    ("m11h_res7100", None, [("m11h_core", "FIRE2_Core", "bursty_SN", "m11h", 0)]),
    ("m11i_res7100", None, [("m11i_core", "FIRE2_Core", "bursty_SN", "m11i", 0)]),
    ("m11q_res880",  None, [("m11q_core", "FIRE2_Core", "bursty_SN", "m11q", 0)]),
    ("m12b_res7100", None, [("m12b_core", "FIRE2_Core", "bursty_SN", "m12b", 0)]),
    ("m12c_res7100", None, [("m12c_core", "FIRE2_Core", "bursty_SN", "m12c", 0)]),
    ("m12f_res7100", None, [("m12f_core", "FIRE2_Core", "bursty_SN", "m12f", 0)]),
    ("m12i_res7100", None, [("m12i_core", "FIRE2_Core", "bursty_SN", "m12i", 0)]),
    ("m12m_res7100", None, [("m12m_core", "FIRE2_Core", "bursty_SN", "m12m", 0)]),
    ("m12r_res7100", None, [("m12r_core", "FIRE2_Core", "bursty_SN", "m12r", 0)]),
    ("m12w_res7100", None, [("m12w_core", "FIRE2_Core", "bursty_SN", "m12w", 0)]),
    ("m12z_res4200", None, [("m12z_core", "FIRE2_Core", "bursty_SN", "m12z", 0)]),
    ("m10q_res30",   None, [("m10q_core", "FIRE2_Core", "bursty_SN", "m10q", 0)]),
    ("m10v_res30",   None, [("m10v_core", "FIRE2_Core", "bursty_SN", "m10v", 0)]),
    ("m12_elvis_RomeoJuliet_res3500", None, [
        ("m12Romeo_core",  "FIRE2_Core", "bursty_SN", "m12Romeo",  0),
        ("m12Juliet_core", "FIRE2_Core", "bursty_SN", "m12Juliet", 1),
    ]),
    ("m12_elvis_RomulusRemus_res4000", None, [
        ("m12Romulus_core", "FIRE2_Core", "bursty_SN", "m12Romulus", 0),
        ("m12Remus_core",   "FIRE2_Core", "bursty_SN", "m12Remus",   1),
    ]),
    ("m12_elvis_ThelmaLouise_res4000", None, [
        ("m12Thelma_core", "FIRE2_Core", "bursty_SN", "m12Thelma", 0),
        ("m12Louise_core", "FIRE2_Core", "bursty_SN", "m12Louise", 1),
    ]),
    # --- MHD+ suite (12 galaxies) ---
    ("mhd/m11a_res2100", None,           [("m11a_mhd", "FIRE2_MHD", "MHD", "m11a", 0)]),
    ("mhd/m11b_res2100", "m11b_res2100", [("m11b_mhd", "FIRE2_MHD", "MHD", "m11b", 0)]),
    ("mhd/m11c_res2100", None,           [("m11c_mhd", "FIRE2_MHD", "MHD", "m11c", 0)]),
    ("mhd/m11d_res7100", "m11d_res7100", [("m11d_mhd", "FIRE2_MHD", "MHD", "m11d", 0)]),
    ("mhd/m11e_res7100", "m11e_res7100", [("m11e_mhd", "FIRE2_MHD", "MHD", "m11e", 0)]),
    ("mhd/m11h_res7100", "m11h_res7100", [("m11h_mhd", "FIRE2_MHD", "MHD", "m11h", 0)]),
    ("mhd/m11i_res7100", "m11i_res7100", [("m11i_mhd", "FIRE2_MHD", "MHD", "m11i", 0)]),
    ("mhd/m11v_res7100", None,           [("m11v_mhd", "FIRE2_MHD", "MHD", "m11v", 0)]),
    ("mhd/m12f_res7100", "m12f_res7100", [("m12f_mhd", "FIRE2_MHD", "MHD", "m12f", 0)]),
    ("mhd/m12i_res7100", "m12i_res7100", [("m12i_mhd", "FIRE2_MHD", "MHD", "m12i", 0)]),
    ("mhd/m12m_res7100", "m12m_res7100", [("m12m_mhd", "FIRE2_MHD", "MHD", "m12m", 0)]),
    ("mhd/m12z_res4200", "m12z_res4200", [("m12z_mhd", "FIRE2_MHD", "MHD", "m12z", 0)]),
    # --- Cosmic Ray diffusion suite (12 galaxies) ---
    ("cosmic_ray/m11a_res2100", None,           [("m11a_cr", "FIRE2_CR", "CR_diff", "m11a", 0)]),
    ("cosmic_ray/m11b_res2100", "m11b_res2100", [("m11b_cr", "FIRE2_CR", "CR_diff", "m11b", 0)]),
    ("cosmic_ray/m11c_res2100", None,           [("m11c_cr", "FIRE2_CR", "CR_diff", "m11c", 0)]),
    ("cosmic_ray/m11d_res7100", "m11d_res7100", [("m11d_cr", "FIRE2_CR", "CR_diff", "m11d", 0)]),
    ("cosmic_ray/m11e_res7100", "m11e_res7100", [("m11e_cr", "FIRE2_CR", "CR_diff", "m11e", 0)]),
    ("cosmic_ray/m11h_res7100", "m11h_res7100", [("m11h_cr", "FIRE2_CR", "CR_diff", "m11h", 0)]),
    ("cosmic_ray/m11i_res7100", "m11i_res7100", [("m11i_cr", "FIRE2_CR", "CR_diff", "m11i", 0)]),
    ("cosmic_ray/m11v_res7100", None,           [("m11v_cr", "FIRE2_CR", "CR_diff", "m11v", 0)]),
    ("cosmic_ray/m12f_res7100", "m12f_res7100", [("m12f_cr", "FIRE2_CR", "CR_diff", "m12f", 0)]),
    ("cosmic_ray/m12i_res7100", "m12i_res7100", [("m12i_cr", "FIRE2_CR", "CR_diff", "m12i", 0)]),
    ("cosmic_ray/m12m_res7100", "m12m_res7100", [("m12m_cr", "FIRE2_CR", "CR_diff", "m12m", 0)]),
    ("cosmic_ray/m12z_res4200", "m12z_res4200", [("m12z_cr", "FIRE2_CR", "CR_diff", "m12z", 0)]),
    # --- Later Reionization suite (3 L* spirals) ---
    ("reionize_later/m12f_res7100", "m12f_res7100", [("m12f_reion", "FIRE2_Reion", "reion_late", "m12f", 0)]),
    ("reionize_later/m12i_res7100", "m12i_res7100", [("m12i_reion", "FIRE2_Reion", "reion_late", "m12i", 0)]),
    ("reionize_later/m12m_res7100", "m12m_res7100", [("m12m_reion", "FIRE2_Reion", "reion_late", "m12m", 0)]),
]


# =============================================================================
# 1. Remote Archive Helpers (Flatiron Public FIRE-2 DR2)
# =============================================================================

def list_remote_hrefs(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        html = resp.read().decode("utf-8", errors="ignore")
    return sorted(set(re.findall(r'href="([^"]+)"', html)))


def download_file(url, dst, min_bytes=10000):
    if os.path.exists(dst) and os.path.getsize(dst) >= min_bytes:
        return True
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".part"
    cmd = ["curl", "-sL", "--fail", "--retry", "4", "--retry-delay", "3", "--max-time", "1800", "-o", tmp, url]
    ret = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
    if ret != 0 or (not os.path.exists(tmp)) or os.path.getsize(tmp) < min_bytes:
        if os.path.exists(tmp):
            os.remove(tmp)
        return False
    os.replace(tmp, dst)
    return True


def download_snapshot_and_halo(rel_path, core_hint_rel, workdir):
    out_url = f"{BASE_URL}/{rel_path}/output/"
    entries = list_remote_hrefs(out_url)
    snap_files = []
    if "snapshot_600.hdf5" in entries:
        dst = os.path.join(workdir, "snapshot_600.hdf5")
        if not download_file(out_url + "snapshot_600.hdf5", dst):
            raise RuntimeError(f"Download failed: {out_url}snapshot_600.hdf5")
        snap_files.append(dst)
    elif "snapdir_600/" in entries:
        sub_url = out_url + "snapdir_600/"
        sub_entries = [e for e in list_remote_hrefs(sub_url) if e.startswith("snapshot_600.") and e.endswith(".hdf5")]
        # Sort numerically by chunk index
        sub_entries.sort(key=lambda s: int(s.split(".")[1]))
        for e in sub_entries:
            dst = os.path.join(workdir, e)
            if not download_file(sub_url + e, dst):
                raise RuntimeError(f"Download failed: {sub_url}{e}")
            snap_files.append(dst)
    else:
        raise RuntimeError(f"No snapshot_600 in {out_url}")

    # Download Rockstar halo_600.hdf5 if available (try own run first, else matched Core run)
    halo_file = None
    for cand_rel in ([rel_path] + ([core_hint_rel] if core_hint_rel else [])):
        h_url = f"{BASE_URL}/{cand_rel}/halo/rockstar_dm/catalog_hdf5/halo_600.hdf5"
        dst_h = os.path.join(workdir, "halo_600.hdf5")
        if download_file(h_url, dst_h, min_bytes=10000):
            halo_file = dst_h
            break
    return snap_files, halo_file


def read_halo_center_hints(halo_file, n_hosts=1):
    """Return top n_hosts clean (low-res contamination < 1%) halos sorted by mass.200m."""
    if halo_file is None or not os.path.exists(halo_file):
        return []
    with h5py.File(halo_file, "r") as fh:
        pos = fh["position"][:]
        if "mass.200m" in fh and "mass.lowres" in fh:
            m200 = fh["mass.200m"][:]
            ml = fh["mass.lowres"][:]
            clean = np.where((m200 > 0) & ((ml / np.maximum(m200, 1.0)) < 0.01))[0]
            if len(clean) >= n_hosts:
                top = clean[np.argsort(m200[clean])[::-1][:n_hosts]]
                return [np.array(pos[i], dtype=np.float64) for i in top]
        if "host.index" in fh:
            hi = int(fh["host.index"][0])
            return [np.array(pos[hi], dtype=np.float64)]
    return []


# =============================================================================
# 2. Core Numerical Kernels (Pure NumPy, Vectorized)
# =============================================================================

def weighted_median(vals, wts):
    order = np.argsort(vals)
    v = vals[order]
    w = wts[order]
    cw = np.cumsum(w) / np.sum(w)
    return float(np.interp(0.5, cw, v))


def downsample_conserving_mass(pos, mass, max_n, seed):
    n = len(mass)
    if n <= max_n:
        return np.ascontiguousarray(pos, dtype=np.float64), np.ascontiguousarray(mass, dtype=np.float64)
    rng = np.random.default_rng(seed)
    idx = rng.choice(n, size=max_n, replace=False)
    scale = float(n) / float(max_n)
    return np.ascontiguousarray(pos[idx], dtype=np.float64), np.ascontiguousarray(mass[idx] * scale, dtype=np.float64)


def prep_force_particles(pos, mass, max_in=200000, max_outer=100000, seed=42):
    r = np.linalg.norm(pos, axis=1)
    m_in = r < 15.0
    p_in, w_in = downsample_conserving_mass(pos[m_in], mass[m_in], max_in, seed=seed)
    p_out, w_out = downsample_conserving_mass(pos[~m_in], mass[~m_in], max_outer, seed=seed + 1)
    if len(w_in) == 0:
        return p_out, w_out
    if len(w_out) == 0:
        return p_in, w_in
    return np.ascontiguousarray(np.vstack([p_in, p_out])), np.ascontiguousarray(np.concatenate([w_in, w_out]))


def compute_midplane_gr_si(pos_xyz, mass, r_eval, n_phi=12, eps=0.06, chunk=15000):
    """
    Direct multipole-free azimuthal-mean midplane (z = 0) inward radial
    gravitational acceleration g_R = -dPhi/dR in m s^-2.
    """
    if len(mass) == 0:
        return np.zeros(len(r_eval), dtype=np.float64)
    eps2 = eps * eps
    ang = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False)
    cp, sp = np.cos(ang), np.sin(ang)
    ex = (r_eval[:, None] * cp[None, :]).ravel()
    ey = (r_eval[:, None] * sp[None, :]).ravel()
    ux = np.broadcast_to(cp[None, :], (len(r_eval), n_phi)).ravel()
    uy = np.broadcast_to(sp[None, :], (len(r_eval), n_phi)).ravel()
    acc = np.zeros(len(ex), dtype=np.float64)
    for s in range(0, len(mass), chunk):
        px = pos_xyz[s:s + chunk, 0]
        py = pos_xyz[s:s + chunk, 1]
        pz2 = pos_xyz[s:s + chunk, 2] ** 2
        ms = mass[s:s + chunk]
        dx = ex[:, None] - px[None, :]
        dy = ey[:, None] - py[None, :]
        d2 = dx * dx + dy * dy + pz2[None, :] + eps2
        inv_d3 = 1.0 / (d2 * np.sqrt(d2))
        acc += ((dx * ux[:, None] + dy * uy[:, None]) * inv_d3) @ ms
    return G_KPC * acc.reshape(len(r_eval), n_phi).mean(axis=1) * ACC_CONV


def find_dm_host_hint(snap_files, a, h, cell=50.0):
    """Locate primary high-res dark-matter host halo peak on a coarse 3D grid when no Rockstar catalog exists."""
    cell_mass = {}
    cell_pos = {}
    for sf in snap_files:
        with h5py.File(sf, "r") as f:
            if "PartType1" in f and f["PartType1/Masses"].shape[0] > 0:
                p = f["PartType1/Coordinates"][:] * (a / h)
                m = f["PartType1/Masses"][:] * (1.0e10 / h)
                idx = np.floor(p / cell).astype(np.int64)
                # Pack integer cell triplets via unique rows
                mins = idx.min(axis=0)
                rel = idx - mins
                dims = rel.max(axis=0) + 1
                keys = rel[:, 0] * (dims[1] * dims[2]) + rel[:, 1] * dims[2] + rel[:, 2]
                uk, inv = np.unique(keys, return_inverse=True)
                wsum = np.bincount(inv, weights=m)
                wx = np.bincount(inv, weights=m * p[:, 0])
                wy = np.bincount(inv, weights=m * p[:, 1])
                wz = np.bincount(inv, weights=m * p[:, 2])
                # Decode back to absolute integer grid coordinates
                z_k = uk % dims[2]
                y_k = (uk // dims[2]) % dims[1]
                x_k = uk // (dims[1] * dims[2])
                for j in range(len(uk)):
                    key = (int(x_k[j] + mins[0]), int(y_k[j] + mins[1]), int(z_k[j] + mins[2]))
                    cell_mass[key] = cell_mass.get(key, 0.0) + float(wsum[j])
                    prev = cell_pos.get(key)
                    if prev is None:
                        cell_pos[key] = [float(wx[j]), float(wy[j]), float(wz[j])]
                    else:
                        prev[0] += float(wx[j]); prev[1] += float(wy[j]); prev[2] += float(wz[j])
    # Sum mass over 3x3x3 neighborhood (~150 kpc cube) to identify the primary DM halo unambiguously
    best_key, best_m = None, -1.0
    for k in cell_mass:
        kx, ky, kz = k
        nb = sum(cell_mass.get((kx + dx, ky + dy, kz + dz), 0.0)
                 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1))
        if nb > best_m:
            best_m = nb
            best_key = k
    m_best = cell_mass[best_key]
    wp = cell_pos[best_key]
    return np.array([wp[0] / m_best, wp[1] / m_best, wp[2] / m_best], dtype=np.float64)


def find_stellar_center(st_pos, st_m, center_hint=None):
    """Locate host galaxy center by shrinking sphere from hint or 30 kpc mass peak."""
    if center_hint is not None:
        c = np.array(center_hint, dtype=np.float64)
        if np.sum(np.sum((st_pos - c) ** 2, axis=1) < 100.0 ** 2) >= 100:
            radii = [100.0, 40.0, 15.0, 8.0, 4.0, 2.0, 1.0]
        else:
            radii = [400.0, 150.0, 60.0, 25.0, 10.0, 4.0, 2.0, 1.0]
    else:
        c = np.median(st_pos, axis=0)
        radii = [500.0, 200.0, 80.0, 30.0, 12.0, 5.0, 2.0, 1.0]

    for rmax in radii:
        d2 = np.sum((st_pos - c) ** 2, axis=1)
        msk = d2 < (rmax * rmax)
        if int(msk.sum()) >= 50:
            c = np.average(st_pos[msk], axis=0, weights=st_m[msk])
    return c


def align_disk_frame(st_pos, st_m, st_vel, gas_pos, gas_vel, gas_hi, gas_T):
    """Build right-handed disk basis [x_hat, y_hat, z_hat] with z_hat along cold HI L."""
    r_g = np.linalg.norm(gas_pos, axis=1)
    m_cold = (r_g < 15.0) & (gas_T < 2.0e4) & (gas_hi > 0.0)
    if int(m_cold.sum()) >= 200:
        L = np.sum(gas_hi[m_cold, None] * np.cross(gas_pos[m_cold], gas_vel[m_cold]), axis=0)
    else:
        r_s = np.linalg.norm(st_pos, axis=1)
        m_s = r_s < 15.0
        if int(m_s.sum()) < 20:
            m_s = np.ones(len(st_m), dtype=bool)
        L = np.sum(st_m[m_s, None] * np.cross(st_pos[m_s], st_vel[m_s]), axis=0)
    norm_L = float(np.linalg.norm(L))
    z_hat = L / norm_L if norm_L > 1e-30 else np.array([0.0, 0.0, 1.0])
    ref = np.array([1.0, 0.0, 0.0]) if abs(z_hat[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    x_hat = np.cross(ref, z_hat)
    x_hat /= np.linalg.norm(x_hat)
    y_hat = np.cross(z_hat, x_hat)
    return np.vstack([x_hat, y_hat, z_hat])


# =============================================================================
# 3. Single-Galaxy Extraction from Loaded Snapshot Files
# =============================================================================

def extract_host_from_snapshot(snap_files, tag, suite, feedback, halo_base, center_hint=None, r_cut=65.0):
    t0 = time.time()
    with h5py.File(snap_files[0], "r") as f0:
        h = float(f0["Header"].attrs["HubbleParam"])
        a = float(f0["Header"].attrs["Time"])
        has_B = int("PartType0" in f0 and "MagneticField" in f0["PartType0"])
        has_CR = int("PartType0" in f0 and "CosmicRayEnergy" in f0["PartType0"])

    if center_hint is None:
        center_hint = find_dm_host_hint(snap_files, a, h, cell=50.0)

    # Pass 1: Load stars (filtered to 400 kpc if center_hint provided) to locate center
    st_p_l, st_m_l, st_v_l = [], [], []
    for sf in snap_files:
        with h5py.File(sf, "r") as f:
            if "PartType4" in f and f["PartType4/Masses"].shape[0] > 0:
                p = f["PartType4/Coordinates"][:] * (a / h)
                m = f["PartType4/Masses"][:] * (1.0e10 / h)
                v = f["PartType4/Velocities"][:] * math.sqrt(a)
                if center_hint is not None:
                    d2 = np.sum((p - center_hint) ** 2, axis=1)
                    msk = d2 < (400.0 ** 2)
                    if int(msk.sum()) >= 200:
                        p, m, v = p[msk], m[msk], v[msk]
                st_p_l.append(p)
                st_m_l.append(m)
                st_v_l.append(v)

    st_pos_all = np.concatenate(st_p_l, axis=0)
    st_m_all = np.concatenate(st_m_l, axis=0)
    st_vel_all = np.concatenate(st_v_l, axis=0)

    c = find_stellar_center(st_pos_all, st_m_all, center_hint=center_hint)

    m_st_cut = np.sum((st_pos_all - c) ** 2, axis=1) < (r_cut ** 2)
    st_pos = (st_pos_all[m_st_cut] - c).astype(np.float64)
    st_m = st_m_all[m_st_cut].astype(np.float64)
    st_vel = st_vel_all[m_st_cut].astype(np.float64)
    del st_pos_all, st_m_all, st_vel_all

    r_st = np.linalg.norm(st_pos, axis=1)
    m_in = r_st < 5.0
    if int(m_in.sum()) < 50:
        m_in = r_st < 15.0
    if int(m_in.sum()) < 10:
        m_in = np.ones(len(st_m), dtype=bool)
    v_bulk = np.average(st_vel[m_in], axis=0, weights=st_m[m_in])
    st_vel -= v_bulk

    # Pass 2: Stream gas (PartType0) and DM (PartType1) inside r < r_cut
    gp_l, gm_l, gv_l, ghi_l, gT_l, grho_l, gu_l, gB2_l, gCR_l = [], [], [], [], [], [], [], [], []
    dm_p_l, dm_m_l = [], []
    r_bins_hist = np.concatenate([[0.0], R_GRID])
    M_dm_hist = np.zeros(len(R_GRID), dtype=np.float64)
    n_dm_65 = 0

    for sf in snap_files:
        with h5py.File(sf, "r") as f:
            if "PartType0" in f and f["PartType0/Masses"].shape[0] > 0:
                p = f["PartType0/Coordinates"][:] * (a / h) - c
                msk = np.sum(p * p, axis=1) < (r_cut * r_cut)
                if msk.any():
                    p = p[msk].astype(np.float64)
                    m = (f["PartType0/Masses"][:][msk] * (1.0e10 / h)).astype(np.float64)
                    v = (f["PartType0/Velocities"][:][msk] * math.sqrt(a) - v_bulk).astype(np.float64)
                    nhi = f["PartType0/NeutralHydrogenAbundance"][:][msk].astype(np.float64)
                    u_int = f["PartType0/InternalEnergy"][:][msk].astype(np.float64)
                    ne = f["PartType0/ElectronAbundance"][:][msk].astype(np.float64)
                    Z = f["PartType0/Metallicity"][:][msk]
                    y_he = Z[:, 1].astype(np.float64) if (Z.ndim == 2 and Z.shape[1] > 1) else np.full(len(m), 0.24)
                    z_met = Z[:, 0].astype(np.float64) if Z.ndim == 2 else Z.astype(np.float64)
                    x_H = np.clip(1.0 - y_he - z_met, 0.5, 0.78)
                    mu = 4.0 / (1.0 + 3.0 * x_H + 4.0 * x_H * ne)
                    T_K = (2.0 / 3.0) * u_int * 1.0e10 * mu * (M_PROTON_G / K_BOLTZ_CGS)
                    rho = (f["PartType0/Density"][:][msk] * (1.0e10 * h * h / (a ** 3))).astype(np.float64)
                    gp_l.append(p)
                    gm_l.append(m)
                    gv_l.append(v)
                    ghi_l.append(m * x_H * nhi)
                    gT_l.append(T_K)
                    grho_l.append(rho)
                    gu_l.append(u_int)
                    if has_B and "MagneticField" in f["PartType0"]:
                        B = f["PartType0/MagneticField"][:][msk].astype(np.float64)
                        gB2_l.append(np.sum(B * B, axis=1))
                    else:
                        gB2_l.append(np.zeros(len(m), dtype=np.float64))
                    if has_CR and "CosmicRayEnergy" in f["PartType0"]:
                        ecr = f["PartType0/CosmicRayEnergy"][:][msk].astype(np.float64) * (1.0e10 / h)
                        gCR_l.append(ecr)
                    else:
                        gCR_l.append(np.zeros(len(m), dtype=np.float64))

            if "PartType1" in f and f["PartType1/Masses"].shape[0] > 0:
                p1 = f["PartType1/Coordinates"][:] * (a / h) - c
                r2_1 = np.sum(p1 * p1, axis=1)
                msk1 = r2_1 < (r_cut * r_cut)
                if msk1.any():
                    p1_c = p1[msk1].astype(np.float32)
                    m1_c = (f["PartType1/Masses"][:][msk1] * (1.0e10 / h)).astype(np.float32)
                    n_dm_65 += len(m1_c)
                    r1 = np.sqrt(r2_1[msk1])
                    M_dm_hist += np.histogram(r1, bins=r_bins_hist, weights=m1_c.astype(np.float64))[0]
                    dm_p_l.append(p1_c)
                    dm_m_l.append(m1_c)

    if gp_l:
        gas_pos = np.concatenate(gp_l, axis=0)
        gas_m = np.concatenate(gm_l, axis=0)
        gas_vel = np.concatenate(gv_l, axis=0)
        gas_hi = np.concatenate(ghi_l, axis=0)
        gas_T = np.concatenate(gT_l, axis=0)
        gas_rho = np.concatenate(grho_l, axis=0)
        gas_u = np.concatenate(gu_l, axis=0)
        gas_B2 = np.concatenate(gB2_l, axis=0)
        gas_ecr = np.concatenate(gCR_l, axis=0)
    else:
        gas_pos = np.zeros((0, 3)); gas_m = np.zeros(0); gas_vel = np.zeros((0, 3))
        gas_hi = np.zeros(0); gas_T = np.zeros(0); gas_rho = np.zeros(0)
        gas_u = np.zeros(0); gas_B2 = np.zeros(0); gas_ecr = np.zeros(0)

    dm_pos = np.concatenate(dm_p_l, axis=0) if dm_p_l else np.zeros((0, 3), dtype=np.float32)
    dm_m = np.concatenate(dm_m_l, axis=0) if dm_m_l else np.zeros(0, dtype=np.float32)

    # Disk frame alignment
    Rmat = align_disk_frame(st_pos, st_m, st_vel, gas_pos, gas_vel, gas_hi, gas_T)
    st_pos = st_pos @ Rmat.T
    st_vel = st_vel @ Rmat.T
    gas_pos = gas_pos @ Rmat.T
    gas_vel = gas_vel @ Rmat.T

    # Spherical enclosed masses via exact cumulative radial histograms
    M_dm = np.cumsum(M_dm_hist)
    M_st = np.cumsum(np.histogram(np.linalg.norm(st_pos, axis=1), bins=r_bins_hist, weights=st_m)[0])
    r_gas_3d = np.linalg.norm(gas_pos, axis=1)
    M_gs = np.cumsum(np.histogram(r_gas_3d, bins=r_bins_hist, weights=gas_m)[0])
    M_hi_he = np.cumsum(np.histogram(r_gas_3d, bins=r_bins_hist, weights=1.33 * gas_hi)[0])

    V_dm_sph = np.sqrt(G_KPC * M_dm / R_GRID)
    V_st_sph = np.sqrt(G_KPC * M_st / R_GRID)
    V_gs_sph = np.sqrt(G_KPC * M_gs / R_GRID)
    V_bar_sph = np.sqrt(V_st_sph ** 2 + V_gs_sph ** 2)
    V_tot_sph = np.sqrt(V_dm_sph ** 2 + V_bar_sph ** 2)
    g_tot_sph = (V_tot_sph ** 2) / R_GRID * ACC_CONV
    g_bar_sph = (V_bar_sph ** 2) / R_GRID * ACC_CONV

    # Downsample DM BEFORE rotating (saves 60M-particle rotation for m10q/m10v!)
    p_dm_f, w_dm_f = prep_force_particles(dm_pos, dm_m, max_in=200000, max_outer=100000, seed=11)
    del dm_pos, dm_m
    p_dm_f = np.ascontiguousarray(p_dm_f @ Rmat.T)
    p_st_f, w_st_f = prep_force_particles(st_pos, st_m, max_in=200000, max_outer=80000, seed=22)
    p_gs_f, w_gs_f = prep_force_particles(gas_pos, gas_m, max_in=200000, max_outer=80000, seed=33)
    m_hi_pos = gas_hi > 0.0
    p_hi_f, w_hi_f = prep_force_particles(gas_pos[m_hi_pos], (1.33 * gas_hi)[m_hi_pos], max_in=200000, max_outer=80000, seed=44)

    g_dm_mid = compute_midplane_gr_si(p_dm_f, w_dm_f, R_GRID, n_phi=12, eps=0.06)
    g_st_mid = compute_midplane_gr_si(p_st_f, w_st_f, R_GRID, n_phi=12, eps=0.06)
    g_gs_mid = compute_midplane_gr_si(p_gs_f, w_gs_f, R_GRID, n_phi=12, eps=0.06)
    g_hi_mid = compute_midplane_gr_si(p_hi_f, w_hi_f, R_GRID, n_phi=12, eps=0.06)
    g_bar_hi_mid = g_st_mid + g_hi_mid
    g_tot_mid = g_dm_mid + g_st_mid + g_gs_mid

    # Cylindrical annulus edges
    edges = np.empty(len(R_GRID) + 1)
    edges[1:-1] = 0.5 * (R_GRID[:-1] + R_GRID[1:])
    edges[0] = max(0.05, R_GRID[0] - 0.5 * (R_GRID[1] - R_GRID[0]))
    edges[-1] = R_GRID[-1] + 0.5 * (R_GRID[-1] - R_GRID[-2])

    # Cold-HI kinematics, Sigma_HI, and 4-component volume-weighted pressures
    R_gas = np.hypot(gas_pos[:, 0], gas_pos[:, 1])
    z_gas = np.abs(gas_pos[:, 2])
    phi_gas = np.arctan2(gas_pos[:, 1], gas_pos[:, 0])
    v_R_gas = gas_vel[:, 0] * np.cos(phi_gas) + gas_vel[:, 1] * np.sin(phi_gas)
    v_phi_gas = -gas_vel[:, 0] * np.sin(phi_gas) + gas_vel[:, 1] * np.cos(phi_gas)
    cold_mask = (gas_T < 2.0e4) & (gas_hi > 0.0)

    # Per-particle cell volume V_i = m_i / rho_i [kpc^3] and local pressures [Msun kpc^-3 (km/s)^2]
    V_part = gas_m / np.maximum(gas_rho, 1e-30)
    Pth_part = (2.0 / 3.0) * gas_rho * gas_u
    PB_part = (gas_B2 / (8.0 * np.pi)) / UNIT_P_CGS
    PCR_part = (1.0 / 3.0) * gas_ecr / np.maximum(V_part, 1e-30)

    n_r = len(R_GRID)
    v_phi_hi = np.full(n_r, np.nan)
    sig_phi_hi = np.full(n_r, np.nan)
    sig_R_hi = np.full(n_r, np.nan)
    n_hi_bin = np.zeros(n_r, dtype=int)
    Sigma_hi = np.zeros(n_r, dtype=np.float64)
    rho_cold = np.full(n_r, np.nan); Pth_cold = np.full(n_r, np.nan)
    PB_cold = np.full(n_r, np.nan);  PCR_cold = np.full(n_r, np.nan)
    rho_disk = np.full(n_r, np.nan); PB_disk = np.full(n_r, np.nan); PCR_disk = np.full(n_r, np.nan)

    for j, r in enumerate(R_GRID):
        area_pc2 = np.pi * ((edges[j + 1] * 1.0e3) ** 2 - (edges[j] * 1.0e3) ** 2)
        in_ann = (R_gas >= edges[j]) & (R_gas < edges[j + 1])
        mh_proj = in_ann & (z_gas < 10.0)
        Sigma_hi[j] = float(np.sum(gas_hi[mh_proj]) / area_pc2)

        zmax = max(2.0, 0.25 * r)
        md = in_ann & (z_gas < zmax)
        if int(md.sum()) >= 5:
            Vd = V_part[md]
            Vsum_d = float(np.sum(Vd))
            if Vsum_d > 0.0:
                rho_disk[j] = float(np.sum(gas_m[md]) / Vsum_d)
                PB_disk[j] = float(np.sum(PB_part[md] * Vd) / Vsum_d)
                PCR_disk[j] = float(np.sum(PCR_part[md] * Vd) / Vsum_d)

        mg = cold_mask & md
        n_hi_bin[j] = int(mg.sum())
        if n_hi_bin[j] >= 15:
            w = gas_hi[mg]
            wsum = float(np.sum(w))
            vp = v_phi_gas[mg]
            vr = v_R_gas[mg]
            v_phi_hi[j] = weighted_median(vp, w)
            mean_vp = float(np.sum(w * vp) / wsum)
            mean_vr = float(np.sum(w * vr) / wsum)
            sig_phi_hi[j] = math.sqrt(float(np.sum(w * (vp - mean_vp) ** 2) / wsum))
            sig_R_hi[j] = math.sqrt(float(np.sum(w * (vr - mean_vr) ** 2) / wsum))
            Vc = V_part[mg]
            Vsum_c = float(np.sum(Vc))
            if Vsum_c > 0.0:
                rho_cold[j] = float(np.sum(gas_m[mg]) / Vsum_c)
                Pth_cold[j] = float(np.sum(Pth_part[mg] * Vc) / Vsum_c)
                PB_cold[j] = float(np.sum(PB_part[mg] * Vc) / Vsum_c)
                PCR_cold[j] = float(np.sum(PCR_part[mg] * Vc) / Vsum_c)

    # 3D Projected 4-azimuth mock HI tilted-ring harmonic decomposition (i = 60 deg)
    inc = math.radians(60.0)
    sin_i, cos_i = math.sin(inc), math.cos(inc)
    gp_c = gas_pos[cold_mask]
    gv_c = gas_vel[cold_mask]
    wh_c = gas_hi[cold_mask]

    Vrot_p = np.full((4, n_r), np.nan)
    slos_p = np.full((4, n_r), np.nan)
    A_kin_views = [np.nan] * 4
    vs_views = []
    fnc_views = []

    for iv, phi_deg in enumerate([0.0, 45.0, 90.0, 135.0]):
        p0 = math.radians(phi_deg)
        cp, sp = math.cos(p0), math.sin(p0)
        xp = gp_c[:, 0] * cp + gp_c[:, 1] * sp
        yp = -gp_c[:, 0] * sp + gp_c[:, 1] * cp
        zp = gp_c[:, 2]
        vyp = -gv_c[:, 0] * sp + gv_c[:, 1] * cp
        vzp = gv_c[:, 2]
        x_sky = xp
        y_sky = yp * cos_i - zp * sin_i
        v_los = vyp * sin_i + vzp * cos_i
        y_dep = y_sky / cos_i
        R_ell = np.hypot(x_sky, y_dep)
        theta = np.arctan2(y_dep, x_sky)

        # Bin particles into radial rings once via searchsorted for O(N) speed
        ring_idx = np.searchsorted(edges, R_ell) - 1
        ak_ring, vs_ring, fnc_ring = [], [], []
        for j in range(n_r):
            mg = (ring_idx == j)
            n_ring = int(mg.sum())
            if n_ring < 20:
                continue
            w = wh_c[mg]
            vl = v_los[mg]
            th = theta[mg]
            cth = np.cos(th)
            sth = np.sin(th)
            X = np.column_stack([
                np.ones(n_ring),
                cth * sin_i,
                sth * sin_i,
                np.cos(2.0 * th) * sin_i,
                np.sin(2.0 * th) * sin_i,
            ])
            sw = np.sqrt(w)
            beta, *_ = np.linalg.lstsq(X * sw[:, None], vl * sw, rcond=None)
            c0, c1, s1, c2, s2 = (float(beta[k]) for k in range(5))
            res = vl - (X @ beta)
            sl = math.sqrt(float(np.sum(w * res * res) / np.sum(w)))
            Vrot_p[iv, j] = c1
            slos_p[iv, j] = sl

            if R_GRID[j] >= 0.5 and Sigma_hi[j] >= 1.0 and c1 > 5.0 and sl > 0.0:
                vs_ring.append(c1 / sl)
                fnc_ring.append(math.sqrt(s1 * s1 + c2 * c2 + s2 * s2) / c1)
                mp = cth > 0.0
                mn = cth < 0.0
                if int(mp.sum()) >= 5 and int(mn.sum()) >= 5:
                    vuse = vl - c0
                    denom_p = sin_i * float(np.sum(w[mp] * cth[mp] ** 2))
                    denom_n = sin_i * float(np.sum(w[mn] * cth[mn] ** 2))
                    if denom_p > 1e-12 and denom_n > 1e-12:
                        v_rec = float(np.sum(w[mp] * vuse[mp] * cth[mp])) / denom_p
                        v_app = float(np.sum(w[mn] * vuse[mn] * cth[mn])) / denom_n
                        ak_ring.append(abs(v_rec - v_app) / (2.0 * abs(c1)))
        if ak_ring:
            A_kin_views[iv] = float(np.median(ak_ring))
        if vs_ring:
            vs_views.append(float(np.median(vs_ring)))
        if fnc_ring:
            fnc_views.append(float(np.median(fnc_ring)))

    valid_ak = [x for x in A_kin_views if math.isfinite(x)]
    A_kin_med = float(np.median(valid_ak)) if valid_ak else np.nan
    V_over_sig_med = float(np.median(vs_views)) if vs_views else np.nan
    f_nc_med = float(np.median(fnc_views)) if fnc_views else np.nan

    # Global structural & dynamical summary metadata
    m_st_30 = float(np.interp(30.0, R_GRID, M_st))
    m_gs_30 = float(np.interp(30.0, R_GRID, M_gs))
    m_hi_30 = float(np.interp(30.0, R_GRID, M_hi_he))
    r_half_st = float(np.interp(0.5 * m_st_30, M_st, R_GRID)) if m_st_30 > 0 else np.nan
    r_90_st = float(np.interp(0.9 * m_st_30, M_st, R_GRID)) if m_st_30 > 0 else np.nan
    Sigma_eff_st = (0.5 * m_st_30) / (np.pi * (r_half_st * 1.0e3) ** 2) if (m_st_30 > 0 and r_half_st > 0) else np.nan
    r_hi_1_bins = R_GRID[Sigma_hi >= 1.0]
    R_HI_1 = float(r_hi_1_bins.max()) if len(r_hi_1_bins) > 0 else 0.0

    m_k = cold_mask & (R_gas < 15.0) & (z_gas < 3.0)
    if int(m_k.sum()) > 50:
        ke_tot = float(np.sum(gas_hi[m_k] * np.sum(gas_vel[m_k] ** 2, axis=1)))
        ke_co = float(np.sum(gas_hi[m_k] * (np.maximum(v_phi_gas[m_k], 0.0) ** 2)))
        kappa_gas = ke_co / max(ke_tot, 1e-30)
    else:
        kappa_gas = np.nan

    phi_s = np.arctan2(st_pos[:, 1], st_pos[:, 0])
    v_phi_s = -st_vel[:, 0] * np.sin(phi_s) + st_vel[:, 1] * np.cos(phi_s)
    ms_k = np.linalg.norm(st_pos, axis=1) < 15.0
    if int(ms_k.sum()) > 10:
        ke_st = float(np.sum(st_m[ms_k] * np.sum(st_vel[ms_k] ** 2, axis=1)))
        ke_st_co = float(np.sum(st_m[ms_k] * (np.maximum(v_phi_s[ms_k], 0.0) ** 2)))
        kappa_star = ke_st_co / max(ke_st, 1e-30)
    else:
        kappa_star = np.nan

    r_mid = 0.5 * (R_GRID[:-1] + R_GRID[1:])
    dM = np.diff(M_dm) / np.diff(R_GRID)
    rho_dm = np.maximum(dM / (4.0 * np.pi * r_mid ** 2), 1e-30)

    def dm_slope(rlo, rhi):
        mm = (r_mid >= rlo) & (r_mid <= rhi) & (dM > 0.0)
        return float(np.polyfit(np.log10(r_mid[mm]), np.log10(rho_dm[mm]), 1)[0]) if int(mm.sum()) >= 3 else np.nan

    gamma_05_2 = dm_slope(0.5, 2.0)
    gamma_1_3 = dm_slope(1.0, 3.0)

    r_flat_lo = max(2.0 * (r_half_st if math.isfinite(r_half_st) else 2.0), 4.0)
    r_flat_hi = min(35.0, max(5.0 * (r_half_st if math.isfinite(r_half_st) else 3.0), 15.0))
    m_flat = (R_GRID >= r_flat_lo) & (R_GRID <= r_flat_hi)
    v_flat = float(np.median(V_tot_sph[m_flat]))

    def fmt_f(x):
        return "nan" if (x is None or not math.isfinite(float(x))) else f"{float(x):.6g}"

    def fmt_m(x):
        return "nan" if (x is None or not math.isfinite(float(x))) else repr(float(x))

    meta = {
        "sim_suite": suite, "feedback": feedback, "galaxy_id": tag, "halo_base": halo_base,
        "center_x": fmt_m(c[0]), "center_y": fmt_m(c[1]), "center_z": fmt_m(c[2]),
        "M_star_30": fmt_m(m_st_30), "M_gas_30": fmt_m(m_gs_30), "M_HIHe_30": fmt_m(m_hi_30),
        "M_bar_30": fmt_m(m_st_30 + m_gs_30), "M_bar_HI_30": fmt_m(m_st_30 + m_hi_30),
        "f_gas_30": fmt_m(m_hi_30 / max(m_st_30 + m_hi_30, 1.0)),
        "R_eff_star": fmt_m(r_half_st), "R_90_star": fmt_m(r_90_st), "Sigma_eff_star": fmt_m(Sigma_eff_st),
        "R_HI_1": fmt_m(R_HI_1), "V_max": fmt_m(float(V_tot_sph.max())), "V_flat": fmt_m(v_flat),
        "kappa_gas": fmt_m(kappa_gas), "kappa_star": fmt_m(kappa_star),
        "gamma_dm_05_2kpc": fmt_m(gamma_05_2), "gamma_dm_1_3kpc": fmt_m(gamma_1_3),
        "has_B": str(has_B), "has_CR": str(has_CR),
        "A_kin_med": fmt_m(A_kin_med), "V_over_sig_med": fmt_m(V_over_sig_med), "f_nc_med": fmt_m(f_nc_med),
        "A_kin_0": fmt_m(A_kin_views[0]), "A_kin_1": fmt_m(A_kin_views[1]),
        "A_kin_2": fmt_m(A_kin_views[2]), "A_kin_3": fmt_m(A_kin_views[3]),
        "n_star_65": str(len(st_m)), "n_gas_65": str(len(gas_m)), "n_dm_65": str(n_dm_65),
    }

    rows = []
    for j, r in enumerate(R_GRID):
        rows.append({
            "sim_suite": suite, "galaxy_id": tag, "halo_base": halo_base,
            "r_kpc": fmt_f(float(r)),
            "g_tot_sph": fmt_f(float(g_tot_sph[j])),
            "g_bar_sph": fmt_f(float(g_bar_sph[j])),
            "g_tot_mid": fmt_f(float(g_tot_mid[j])),
            "g_bar_hi_mid": fmt_f(float(g_bar_hi_mid[j])),
            "g_star_mid": fmt_f(float(g_st_mid[j])),
            "g_hi_mid": fmt_f(float(g_hi_mid[j])),
            "V_phi_HI": fmt_f(float(v_phi_hi[j])),
            "sigma_phi_HI": fmt_f(float(sig_phi_hi[j])),
            "sigma_R_HI": fmt_f(float(sig_R_hi[j])),
            "N_HI_bin": str(int(n_hi_bin[j])),
            "Sigma_HI": fmt_f(float(Sigma_hi[j])),
            "rho_cold": fmt_f(float(rho_cold[j])),
            "Pth_cold": fmt_f(float(Pth_cold[j])),
            "PB_cold": fmt_f(float(PB_cold[j])),
            "PCR_cold": fmt_f(float(PCR_cold[j])),
            "rho_disk": fmt_f(float(rho_disk[j])),
            "PB_disk": fmt_f(float(PB_disk[j])),
            "PCR_disk": fmt_f(float(PCR_disk[j])),
            "Vrot_p0": fmt_f(float(Vrot_p[0, j])), "slos_p0": fmt_f(float(slos_p[0, j])),
            "Vrot_p1": fmt_f(float(Vrot_p[1, j])), "slos_p1": fmt_f(float(slos_p[1, j])),
            "Vrot_p2": fmt_f(float(Vrot_p[2, j])), "slos_p2": fmt_f(float(slos_p[2, j])),
            "Vrot_p3": fmt_f(float(Vrot_p[3, j])), "slos_p3": fmt_f(float(slos_p[3, j])),
        })

    dt = time.time() - t0
    print(
        f"[OK] {tag:16s} ({suite:11s}) M*={m_st_30:.2e} R_HI1={R_HI_1:4.1f} "
        f"A_kin={A_kin_med:.3f} V/s={V_over_sig_med:.2f} gam={gamma_05_2:+.2f} ({dt:.1f}s)",
        flush=True,
    )
    return meta, rows


# =============================================================================
# 4. Snapshot Job Runner & Parallel Orchestration
# =============================================================================

def run_snapshot_job(job, cache_dir, workroot, keep_snaps=False, resume=True):
    rel_path, core_hint_rel, hosts = job
    # Check per-galaxy cache
    if resume and all(os.path.exists(os.path.join(cache_dir, f"{h[0]}.json")) for h in hosts):
        print(f"[CACHE] {rel_path} ({', '.join(h[0] for h in hosts)})", flush=True)
        return [h[0] for h in hosts]

    safe_name = rel_path.replace("/", "__")
    workdir = os.path.join(workroot, safe_name)
    os.makedirs(workdir, exist_ok=True)
    t0 = time.time()
    try:
        snap_files, halo_file = download_snapshot_and_halo(rel_path, core_hint_rel, workdir)
        dl_dt = time.time() - t0
        print(f"[DL] {rel_path} ({len(snap_files)} files, {dl_dt:.1f}s)", flush=True)
        hints = read_halo_center_hints(halo_file, n_hosts=max(h[4] for h in hosts) + 1)
        done = []
        for tag, suite, fb, hb, rank in hosts:
            cpath = os.path.join(cache_dir, f"{tag}.json")
            if resume and os.path.exists(cpath):
                done.append(tag)
                continue
            hint = hints[rank] if rank < len(hints) else None
            meta, rows = extract_host_from_snapshot(snap_files, tag, suite, fb, hb, center_hint=hint)
            tmp = cpath + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fo:
                json.dump({"meta": meta, "rows": rows}, fo)
            os.replace(tmp, cpath)
            done.append(tag)
        return done
    finally:
        if not keep_snaps:
            shutil.rmtree(workdir, ignore_errors=True)


def assemble_csvs(cache_dir, outdir, selected_tags=None):
    all_meta, all_rows = [], []
    for _, _, hosts in SNAPSHOT_JOBS:
        for tag, *_ in hosts:
            if selected_tags is not None and tag not in selected_tags:
                continue
            cpath = os.path.join(cache_dir, f"{tag}.json")
            if not os.path.exists(cpath):
                raise FileNotFoundError(f"Missing extracted cache for {tag}: {cpath}")
            with open(cpath, "r", encoding="utf-8") as fi:
                d = json.load(fi)
            all_meta.append(d["meta"])
            all_rows.extend(d["rows"])

    os.makedirs(outdir, exist_ok=True)
    meta_path = os.path.join(outdir, "fire2_meta.csv")
    prof_path = os.path.join(outdir, "fire2_profiles.csv")
    with open(meta_path, "w", newline="", encoding="utf-8") as fm:
        w = csv.DictWriter(fm, fieldnames=META_FIELDS)
        w.writeheader()
        w.writerows(all_meta)
    with open(prof_path, "w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=PROF_FIELDS)
        w.writeheader()
        w.writerows(all_rows)
    print(f"[SAVED] {len(all_meta)} galaxies -> {meta_path} and {len(all_rows)} rows -> {prof_path}", flush=True)


def main():
    ap = argparse.ArgumentParser(description="Extract all 49 public FIRE-2 DR2 z=0 galaxies for PC-003198.")
    ap.add_argument("--outdir", default="./fire2_extracted", help="Output directory for fire2_meta.csv & fire2_profiles.csv")
    ap.add_argument("--workroot", default="./.fire2_tmp", help="Temporary download directory (cleaned after each galaxy)")
    ap.add_argument("--workers", type=int, default=4, help="Number of parallel snapshot workers")
    ap.add_argument("--galaxies", default="", help="Optional comma-separated subset of galaxy_ids (e.g. m11i_cr,m11b_cr)")
    ap.add_argument("--keep-snaps", action="store_true", help="Keep downloaded raw HDF5 snapshots on disk")
    ap.add_argument("--no-resume", action="store_true", help="Re-extract even if cached JSON exists")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    cache_dir = os.path.join(args.outdir, "cache")
    os.makedirs(cache_dir, exist_ok=True)
    os.makedirs(args.workroot, exist_ok=True)

    selected = set(g.strip() for g in args.galaxies.split(",") if g.strip()) if args.galaxies else None
    jobs = []
    for rel, hint, hosts in SNAPSHOT_JOBS:
        if selected is None:
            jobs.append((rel, hint, hosts))
        else:
            sub = [h for h in hosts if h[0] in selected]
            if sub:
                jobs.append((rel, hint, sub))

    t0 = time.time()
    print(f"Starting FIRE-2 DR2 extraction: {len(jobs)} snapshots, workers={args.workers}", flush=True)
    if args.workers <= 1:
        for job in jobs:
            run_snapshot_job(job, cache_dir, args.workroot, keep_snaps=args.keep_snaps, resume=not args.no_resume)
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
            futs = {
                ex.submit(run_snapshot_job, job, cache_dir, args.workroot, args.keep_snaps, not args.no_resume): job[0]
                for job in jobs
            }
            for fut in concurrent.futures.as_completed(futs):
                rel = futs[fut]
                try:
                    fut.result()
                except Exception as e:
                    print(f"[ERR] {rel}: {e}", file=sys.stderr, flush=True)
                    raise

    assemble_csvs(cache_dir, args.outdir, selected_tags=selected)
    print(f"DONE in {(time.time() - t0)/60.0:.1f} min.", flush=True)


if __name__ == "__main__":
    main()
