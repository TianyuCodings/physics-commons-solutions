#!/usr/bin/env python3
"""
extract_fire2_dwarfs.py
=======================
FIRE-2 Public Data Release 1 & 2 halo selection, particle extraction, intrinsic
3D kinematics, and 1-snapshot / 2-snapshot Eulerian disequilibrium measurements
for Physics Commons PC-5805 (PC-005805).

Data source (CC-BY-4.0, Wetzel et al. 2023, 2025):
  https://users.flatironinstitute.org/~mgrudic/fire2_public_release/core/

Usage examples:
  # Extract VL-11 dwarfs from already-downloaded snapshots:
  python3 extract_fire2_dwarfs.py --data-dir /path/to/fire2 --out-dir /path/to/extracted

  # Download and extract a single simulation (e.g. m12i_res7100 or m11i_res7100):
  python3 extract_fire2_dwarfs.py --sims m11i_res7100 m12i_res7100 --download \
      --data-dir /path/to/fire2 --out-dir /path/to/extracted

  # Run 2-snapshot (snap 599 -> 600) Eulerian validation on m11 dwarfs:
  python3 extract_fire2_dwarfs.py --two-snap-m11 --data-dir /path/to/fire2 --out-dir /path/to/extracted
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
from concurrent.futures import ProcessPoolExecutor
import glob
import json
import math
import re
import subprocess
import time
import urllib.request

import h5py
import numpy as np
from scipy.spatial import cKDTree

# Physical constants in (kpc, km/s, Msun)
G_KPC = 4.3009172706e-6          # kpc (km/s)^2 / Msun
KPC_PER_KM = 1.0 / 3.0856775814913673e16
SEC_PER_MYR = 3.15576e13
KMS_MYR_TO_KPC = SEC_PER_MYR * KPC_PER_KM  # 1 km/s * 1 Myr = 0.001022712 kpc

FLATHUB_BASE = "https://users.flatironinstitute.org/~mgrudic/fire2_public_release/core/"

VL11_SIMS = [
    "m12b_res7100",
    "m12c_res7100",
    "m12f_res7100",
    "m12i_res7100",
    "m12m_res7100",
    "m12r_res7100",
    "m12w_res7100",
    "m12z_res4200",
    "m12_elvis_RomeoJuliet_res3500",
    "m12_elvis_RomulusRemus_res4000",
    "m12_elvis_ThelmaLouise_res4000",
]

M11_BASE_SIMS = [
    "m11b_res2100",
    "m11d_res7100",
    "m11e_res7100",
    "m11h_res7100",
    "m11i_res7100",
    "m11q_res880",
]

M11_TWOSNAP_SIMS = [
    "m11b_res2100",
    "m11d_res7100",
    "m11e_res7100",
    "m11h_res7100",
    "m11i_res7100",
]


def download_file(url: str, dst: str) -> str:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst) and os.path.getsize(dst) > 1024:
        return dst
    print(f"[download] {url} -> {dst}", flush=True)
    rc = subprocess.call(["curl", "-sSL", "--retry", "3", "-C", "-", url, "-o", dst])
    if rc != 0:
        raise RuntimeError(f"Failed downloading {url}")
    return dst


def ensure_sim_files(sim: str, data_dir: str, snap_num: int = 600, download: bool = False):
    """Locate (and optionally download) Rockstar halo_600.hdf5 and snapshot files."""
    halo_dir = os.path.join(data_dir, "halos")
    sim_dir = os.path.join(data_dir, sim)
    os.makedirs(halo_dir, exist_ok=True)
    os.makedirs(sim_dir, exist_ok=True)

    halo_path = os.path.join(halo_dir, f"{sim}_halo_600.hdf5")
    if not os.path.exists(halo_path):
        alt = os.path.join(sim_dir, "halo_600.hdf5")
        if os.path.exists(alt):
            halo_path = alt
        elif download:
            url = f"{FLATHUB_BASE}{sim}/halo/rockstar_dm/catalog_hdf5/halo_600.hdf5"
            download_file(url, halo_path)
        else:
            raise FileNotFoundError(f"Missing halo catalog: {halo_path}")

    # Find local snapshot HDF5 files for snap_num
    single = os.path.join(sim_dir, f"snapshot_{snap_num:03d}.hdf5")
    multi = sorted(glob.glob(os.path.join(sim_dir, f"snapshot_{snap_num:03d}.*.hdf5")))
    if os.path.exists(single):
        snap_files = [single]
    elif multi:
        snap_files = multi
    elif download:
        html = urllib.request.urlopen(f"{FLATHUB_BASE}{sim}/output/").read().decode("utf-8", "ignore")
        sdir_name = f"snapdir_{snap_num:03d}/"
        if sdir_name in html:
            h2 = urllib.request.urlopen(f"{FLATHUB_BASE}{sim}/output/{sdir_name}").read().decode("utf-8", "ignore")
            fnames = sorted(set(re.findall(rf'href="(snapshot_{snap_num:03d}[^"]*\.hdf5)"', h2)))
            snap_files = []
            for fn in fnames:
                snap_files.append(download_file(f"{FLATHUB_BASE}{sim}/output/{sdir_name}{fn}", os.path.join(sim_dir, fn)))
        else:
            fn = f"snapshot_{snap_num:03d}.hdf5"
            snap_files = [download_file(f"{FLATHUB_BASE}{sim}/output/{fn}", os.path.join(sim_dir, fn))]
    else:
        raise FileNotFoundError(f"Missing snapshot_{snap_num:03d} in {sim_dir}")

    return halo_path, snap_files


def select_halos(halo_path: str, sim: str, pop: str):
    """
    Volume-limited field dwarf selection (VL-11) or primary isolated m11 central.

    VL-11 criteria (strictly reproducible from halo_600.hdf5):
      - Clean high-res halo: mass.lowres / mass < 0.01
      - Distinct halo: not inside R_vir of any strictly more massive halo
      - Field isolation: d_host > 400 kpc from MW/M31 host halo center(s)
      - Circular velocity range: 28.0 <= V_max <= 120.0 km/s
    """
    with h5py.File(halo_path, "r") as f:
        vmax = f["vel.circ.max"][:].astype(np.float64)
        pos = f["position"][:].astype(np.float64)
        vel = f["velocity"][:].astype(np.float64)
        rad = f["radius"][:].astype(np.float64)
        mass = f["mass"][:].astype(np.float64)
        mlr = f["mass.lowres"][:].astype(np.float64)
        box_len = float(f["info:box.length"][()])

    lr_frac = mlr / np.maximum(mass, 1.0)
    clean = lr_frac < 0.01

    if pop == "M11_BASE":
        cidx = np.where(clean)[0]
        i0 = int(cidx[np.argmax(mass[cidx])])
        return [{
            "halo_idx": i0,
            "gal_id": f"{sim}__h{i0}",
            "sim": sim,
            "pop": pop,
            "pos_cat": pos[i0],
            "vel_cat": vel[i0],
            "rvir": float(rad[i0]),
            "mvir": float(mass[i0]),
            "vmax_cat": float(vmax[i0]),
            "d_host": 0.0,
            "lr_frac_cat": float(lr_frac[i0]),
        }]

    # VL-11 volume-limited field selection
    n_hosts = 2 if "elvis" in sim else 1
    cidx = np.where(clean)[0]
    hosts = cidx[np.argsort(mass[cidx])[::-1][:n_hosts]]

    def pdist(p_arr, p0):
        d = p_arr - p0
        d = ((d + 0.5 * box_len) % box_len) - 0.5 * box_len
        return np.linalg.norm(d, axis=1)

    d_host = np.min([pdist(pos, pos[h]) for h in hosts], axis=0)
    cand = np.where(clean & (vmax >= 28.0) & (vmax <= 120.0) & (d_host > 400.0))[0]
    big = np.where(mass > 1e9)[0]

    selected = []
    for idx in cand:
        d = pdist(pos[big], pos[idx])
        parents = big[(mass[big] > mass[idx]) & (d < rad[big])]
        if len(parents) == 0:
            selected.append({
                "halo_idx": int(idx),
                "gal_id": f"{sim}__h{int(idx)}",
                "sim": sim,
                "pop": pop,
                "pos_cat": pos[idx],
                "vel_cat": vel[idx],
                "rvir": float(rad[idx]),
                "mvir": float(mass[idx]),
                "vmax_cat": float(vmax[idx]),
                "d_host": float(d_host[idx]),
                "lr_frac_cat": float(lr_frac[idx]),
            })
    return selected


def periodic_delta(x: np.ndarray, x0: np.ndarray, box_len: float) -> np.ndarray:
    d = x - x0
    return ((d + 0.5 * box_len) % box_len) - 0.5 * box_len


def extract_particles_multi(snap_files, halos):
    """
    Single-pass streaming extraction of all particles within r_cut around each
    selected halo in a simulation volume.
    """
    with h5py.File(snap_files[0], "r") as f0:
        hdr = f0["Header"].attrs
        h = float(hdr["HubbleParam"])
        a = float(hdr["Time"])
        redshift = float(hdr["Redshift"])
        omega_m = float(hdr["Omega0"])
        omega_l = float(hdr["OmegaLambda"])
        box_phys = float(hdr["BoxSize"]) * a / h

    n_h = len(halos)
    centers = np.array([hl["pos_cat"] for hl in halos], dtype=np.float64)
    rcuts = np.array([float(np.clip(0.45 * hl["rvir"], 25.0, 60.0)) for hl in halos], dtype=np.float64)
    # Pad extraction slightly by +5 kpc so shrinking-sphere recentering never clips r_cut
    r_pad = rcuts + 5.0

    buckets = [{
        "g_pos": [], "g_vel": [], "g_m": [], "g_nh": [], "g_ne": [], "g_u": [],
        "g_z": [], "g_he": [], "g_rho": [], "g_hsml": [],
        "dm_pos": [], "dm_vel": [], "dm_m": [],
        "lr_pos": [], "lr_m": [],
        "st_pos": [], "st_vel": [], "st_m": [],
    } for _ in range(n_h)]

    pos_scale = a / h
    vel_scale = math.sqrt(a)
    mass_scale = 1e10 / h
    rho_scale = 1e10 * (h * h) / (a ** 3)

    chunk_sz = 2000000

    for sf in snap_files:
        with h5py.File(sf, "r") as f:
            # Gas (PartType0)
            if "PartType0" in f and len(f["PartType0/Masses"]) > 0:
                n_tot = len(f["PartType0/Masses"])
                for s0 in range(0, n_tot, chunk_sz):
                    s1 = min(s0 + chunk_sz, n_tot)
                    c_all = f["PartType0/Coordinates"][s0:s1].astype(np.float64) * pos_scale
                    for ih in range(n_h):
                        d = periodic_delta(c_all, centers[ih], box_phys)
                        m_box = (np.abs(d[:, 0]) < r_pad[ih]) & (np.abs(d[:, 1]) < r_pad[ih]) & (np.abs(d[:, 2]) < r_pad[ih])
                        idx_l = np.where(m_box)[0]
                        if len(idx_l) == 0:
                            continue
                        r2 = np.sum(d[idx_l] ** 2, axis=1)
                        idx_l = idx_l[r2 < r_pad[ih] ** 2]
                        if len(idx_l) == 0:
                            continue
                        idx = idx_l + s0
                        b = buckets[ih]
                        b["g_pos"].append(d[idx_l].astype(np.float32))
                        b["g_vel"].append((f["PartType0/Velocities"][idx] * vel_scale).astype(np.float32))
                        b["g_m"].append((f["PartType0/Masses"][idx] * mass_scale).astype(np.float32))
                        b["g_nh"].append(f["PartType0/NeutralHydrogenAbundance"][idx].astype(np.float32))
                        b["g_ne"].append(f["PartType0/ElectronAbundance"][idx].astype(np.float32))
                        b["g_u"].append(f["PartType0/InternalEnergy"][idx].astype(np.float32))
                        zarr = f["PartType0/Metallicity"][idx]
                        b["g_z"].append(zarr[:, 0].astype(np.float32))
                        b["g_he"].append(zarr[:, 1].astype(np.float32))
                        b["g_rho"].append((f["PartType0/Density"][idx] * rho_scale).astype(np.float32))
                        b["g_hsml"].append((f["PartType0/SmoothingLength"][idx] * pos_scale).astype(np.float32))

            # High-res DM (PartType1)
            if "PartType1" in f and len(f["PartType1/Masses"]) > 0:
                n_tot = len(f["PartType1/Masses"])
                for s0 in range(0, n_tot, chunk_sz):
                    s1 = min(s0 + chunk_sz, n_tot)
                    c_all = f["PartType1/Coordinates"][s0:s1].astype(np.float64) * pos_scale
                    for ih in range(n_h):
                        d = periodic_delta(c_all, centers[ih], box_phys)
                        m_box = (np.abs(d[:, 0]) < r_pad[ih]) & (np.abs(d[:, 1]) < r_pad[ih]) & (np.abs(d[:, 2]) < r_pad[ih])
                        idx_l = np.where(m_box)[0]
                        if len(idx_l) == 0:
                            continue
                        r2 = np.sum(d[idx_l] ** 2, axis=1)
                        idx_l = idx_l[r2 < r_pad[ih] ** 2]
                        if len(idx_l) == 0:
                            continue
                        idx = idx_l + s0
                        b = buckets[ih]
                        b["dm_pos"].append(d[idx_l].astype(np.float32))
                        b["dm_vel"].append((f["PartType1/Velocities"][idx] * vel_scale).astype(np.float32))
                        b["dm_m"].append((f["PartType1/Masses"][idx] * mass_scale).astype(np.float32))

            # Low-res DM (PartType2)
            if "PartType2" in f and len(f["PartType2/Masses"]) > 0:
                n_tot = len(f["PartType2/Masses"])
                for s0 in range(0, n_tot, chunk_sz):
                    s1 = min(s0 + chunk_sz, n_tot)
                    c_all = f["PartType2/Coordinates"][s0:s1].astype(np.float64) * pos_scale
                    for ih in range(n_h):
                        d = periodic_delta(c_all, centers[ih], box_phys)
                        m_box = (np.abs(d[:, 0]) < r_pad[ih]) & (np.abs(d[:, 1]) < r_pad[ih]) & (np.abs(d[:, 2]) < r_pad[ih])
                        idx_l = np.where(m_box)[0]
                        if len(idx_l) == 0:
                            continue
                        r2 = np.sum(d[idx_l] ** 2, axis=1)
                        idx_l = idx_l[r2 < r_pad[ih] ** 2]
                        if len(idx_l) == 0:
                            continue
                        idx = idx_l + s0
                        b = buckets[ih]
                        b["lr_pos"].append(d[idx_l].astype(np.float32))
                        b["lr_m"].append((f["PartType2/Masses"][idx] * mass_scale).astype(np.float32))

            # Stars (PartType4)
            if "PartType4" in f and len(f["PartType4/Masses"]) > 0:
                n_tot = len(f["PartType4/Masses"])
                for s0 in range(0, n_tot, chunk_sz):
                    s1 = min(s0 + chunk_sz, n_tot)
                    c_all = f["PartType4/Coordinates"][s0:s1].astype(np.float64) * pos_scale
                    for ih in range(n_h):
                        d = periodic_delta(c_all, centers[ih], box_phys)
                        m_box = (np.abs(d[:, 0]) < r_pad[ih]) & (np.abs(d[:, 1]) < r_pad[ih]) & (np.abs(d[:, 2]) < r_pad[ih])
                        idx_l = np.where(m_box)[0]
                        if len(idx_l) == 0:
                            continue
                        r2 = np.sum(d[idx_l] ** 2, axis=1)
                        idx_l = idx_l[r2 < r_pad[ih] ** 2]
                        if len(idx_l) == 0:
                            continue
                        idx = idx_l + s0
                        b = buckets[ih]
                        b["st_pos"].append(d[idx_l].astype(np.float32))
                        b["st_vel"].append((f["PartType4/Velocities"][idx] * vel_scale).astype(np.float32))
                        b["st_m"].append((f["PartType4/Masses"][idx] * mass_scale).astype(np.float32))

    merged = []
    for ih, b in enumerate(buckets):
        out = {}
        for k, v in b.items():
            if len(v) == 0:
                out[k] = np.zeros((0, 3), dtype=np.float64) if ("pos" in k or "vel" in k) else np.zeros((0,), dtype=np.float64)
            else:
                out[k] = np.concatenate(v, axis=0).astype(np.float64)
        out["r_cut"] = float(rcuts[ih])
        merged.append(out)

    meta = {"h": h, "a": a, "redshift": redshift, "omega_m": omega_m, "omega_l": omega_l, "box_phys": box_phys}
    return merged, meta


def shrinking_sphere_center(pos: np.ndarray, mass: np.ndarray, r_init: float = 12.0, r_min: float = 0.4):
    """Shrinking-sphere mass-weighted centroid on DM + star particles."""
    c = np.zeros(3, dtype=np.float64)
    r = r_init
    for _ in range(25):
        d = pos - c
        r2 = np.sum(d * d, axis=1)
        m = r2 < (r * r)
        if np.sum(m) < 80:
            break
        w = mass[m]
        c = np.sum(pos[m] * w[:, None], axis=0) / np.sum(w)
        if r <= r_min:
            break
        r = max(r * 0.75, r_min)
    return c


def compute_hi_properties(g_m, g_nh, g_ne, g_u, g_z, g_he, g_rho, g_hsml):
    """
    Atomic HI mass via Krumholz & Gnedin (2011) self-shielding (excluding H2)
    and 1D atomic HI thermal velocity dispersion sigma_th = sqrt(k_B T / m_p).
    """
    xh = np.clip(1.0 - g_z - g_he, 0.50, 0.80)
    sigma_pc2 = np.maximum(g_rho * g_hsml * 1e-6, 1e-12)  # Msun / pc^2
    zp = np.maximum(g_z / 0.02, 1e-4)
    tau_c = 0.066 * zp * sigma_pc2
    chi = 3.1 * (1.0 + 3.1 * (zp ** 0.365)) / 4.1
    s = np.log(1.0 + 0.6 * chi + 0.01 * chi * chi) / np.maximum(0.6 * tau_c, 1e-12)
    f_h2 = np.clip(1.0 - 0.75 * s / (1.0 + 0.25 * s), 0.0, 1.0)
    m_hi = g_m * xh * np.clip(g_nh, 0.0, 1.0) * (1.0 - f_h2)

    # Exact mean molecular weight and 1D thermal dispersion of atomic H (mass m_p)
    mu = 4.0 / np.maximum(1.0 + 3.0 * xh + 4.0 * xh * np.clip(g_ne, 0.0, 2.0), 0.5)
    # In Gizmo, u is in (km/s)^2 and k_B T / m_p = (gamma - 1) * mu * u with gamma = 5/3
    sig_th = np.sqrt(np.maximum((2.0 / 3.0) * mu * g_u, 0.25))
    return m_hi, sig_th


def build_rotation_matrix(z_axis: np.ndarray) -> np.ndarray:
    """Right-handed rotation matrix mapping z_axis -> +z."""
    z = z_axis / max(float(np.linalg.norm(z_axis)), 1e-12)
    ref = np.array([1.0, 0.0, 0.0]) if abs(z[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
    x = np.cross(ref, z)
    x /= max(float(np.linalg.norm(x)), 1e-12)
    y = np.cross(z, x)
    return np.vstack([x, y, z])


def compute_midplane_gravity(all_pos: np.ndarray, all_m: np.ndarray, grid_pts: np.ndarray, eps_soft: float = 0.08, seed: int = 101):
    """
    Direct softened Newtonian gravitational acceleration vector g(x) at midplane
    grid points (kpc -> (km/s)^2 / kpc). Uses exact summation up to 120k particles,
    and mass-preserving stratified subsampling in outer shells only if N > 120k.
    """
    n_p = len(all_m)
    if n_p > 120000:
        r_p = np.linalg.norm(all_pos, axis=1)
        rng = np.random.default_rng(seed)
        inner = np.where(r_p < 8.0)[0]
        outer = np.where(r_p >= 8.0)[0]
        keep_p = []
        keep_m = []
        if len(inner) <= 60000:
            keep_p.append(all_pos[inner])
            keep_m.append(all_m[inner])
            n_out = 120000 - len(inner)
        else:
            sel = rng.choice(inner, size=60000, replace=False)
            keep_p.append(all_pos[sel])
            keep_m.append(all_m[sel] * (len(inner) / 60000.0))
            n_out = 60000
        if len(outer) <= n_out:
            keep_p.append(all_pos[outer])
            keep_m.append(all_m[outer])
        else:
            sel = rng.choice(outer, size=n_out, replace=False)
            keep_p.append(all_pos[sel])
            keep_m.append(all_m[sel] * (len(outer) / float(n_out)))
        pos_use = np.concatenate(keep_p, axis=0).astype(np.float32)
        m_use = np.concatenate(keep_m, axis=0).astype(np.float32)
    else:
        pos_use = all_pos.astype(np.float32)
        m_use = all_m.astype(np.float32)

    eps2 = np.float32(eps_soft * eps_soft)
    n_g = len(grid_pts)
    g_out = np.zeros((n_g, 3), dtype=np.float64)
    # Chunk over grid points to keep memory modest and vectorize efficiently
    chunk = 64
    for i0 in range(0, n_g, chunk):
        gp = grid_pts[i0:i0 + chunk].astype(np.float32)  # (C, 3)
        dx = pos_use[None, :, 0] - gp[:, None, 0]
        dy = pos_use[None, :, 1] - gp[:, None, 1]
        dz = pos_use[None, :, 2] - gp[:, None, 2]
        inv_r3 = 1.0 / np.power(dx * dx + dy * dy + dz * dz + eps2, 1.5)
        w = m_use[None, :] * inv_r3
        g_out[i0:i0 + chunk, 0] = G_KPC * np.sum(w * dx, axis=1, dtype=np.float64)
        g_out[i0:i0 + chunk, 1] = G_KPC * np.sum(w * dy, axis=1, dtype=np.float64)
        g_out[i0:i0 + chunk, 2] = G_KPC * np.sum(w * dz, axis=1, dtype=np.float64)
    return g_out


def evaluate_shepard_euler(
    hi_pos: np.ndarray,
    hi_vel: np.ndarray,
    hi_m: np.ndarray,
    hi_sig_th: np.ndarray,
    r_vals: np.ndarray,
    phi_vals: np.ndarray,
    g_r_grid: np.ndarray,
    h_sph: float,
):
    """
    Shepard-normalized Gaussian SPH evaluation of the steady-state radial Euler
    balance residual (Dado et al. 2025 Eq. 4a) on a cylindrical midplane grid (R, phi):
      eps_steady = [v_R d_R v_R + (v_phi/R) d_phi v_R - v_phi^2/R + (1/rho) d_R P_eff] / g_r - 1.
    Returns (eps_steady, v_r_grid, v_phi_grid, rho_grid, valid_mask).
    """
    nr = len(r_vals)
    nphi = len(phi_vals)
    rr, pp = np.meshgrid(r_vals, phi_vals, indexing="ij")
    gx = (rr * np.cos(pp)).ravel()
    gy = (rr * np.sin(pp)).ravel()
    gz = np.zeros_like(gx)
    gpts = np.column_stack([gx, gy, gz])
    n_g = len(gpts)

    # Filter gas near midplane (|z| < 4*h_sph) for fast KDTree queries
    near_mid = np.abs(hi_pos[:, 2]) < (4.0 * h_sph)
    p_pos = hi_pos[near_mid]
    p_vel = hi_vel[near_mid]
    p_m = hi_m[near_mid]
    p_sth2 = hi_sig_th[near_mid] ** 2

    eps_out = np.full(n_g, np.nan, dtype=np.float64)
    vr_out = np.full(n_g, np.nan, dtype=np.float64)
    vphi_out = np.full(n_g, np.nan, dtype=np.float64)
    rho_out = np.zeros(n_g, dtype=np.float64)
    valid = np.zeros(n_g, dtype=bool)

    if len(p_m) < 20:
        return (eps_out.reshape(nr, nphi), vr_out.reshape(nr, nphi),
                vphi_out.reshape(nr, nphi), rho_out.reshape(nr, nphi), valid.reshape(nr, nphi))

    tree = cKDTree(p_pos)
    r_search = 3.2 * h_sph
    inv_h2 = 1.0 / (h_sph * h_sph)
    norm_3d = 1.0 / ((2.0 * math.pi) ** 1.5 * (h_sph ** 3))

    nbr_lists = tree.query_ball_point(gpts, r=r_search)
    gr_flat = g_r_grid.ravel()
    cos_p = np.cos(pp).ravel()
    sin_p = np.sin(pp).ravel()
    rad_flat = rr.ravel()

    # Exact radial & azimuthal unit vectors at each grid point
    for k in range(n_g):
        nbrs = nbr_lists[k]
        if len(nbrs) < 8:
            continue
        idx = np.asarray(nbrs, dtype=np.int64)
        # dx_vec = x_grid - x_i (so grad_x W = -(x_grid - x_i)/h^2 * W)
        dx = gpts[k] - p_pos[idx]
        r2 = np.sum(dx * dx, axis=1)
        W = norm_3d * np.exp(-0.5 * r2 * inv_h2)
        mw = p_m[idx] * W
        rho = float(np.sum(mw))
        if rho <= 1e-30:
            continue
        rho_out[k] = rho

        # Shepard-averaged Cartesian velocity & exact spatial gradient tensor dv_a / dx_b
        v_mean = np.sum(mw[:, None] * p_vel[idx], axis=0) / rho  # (3,)
        dv = p_vel[idx] - v_mean[None, :]                        # (N, 3)
        # dW / dx_b = -dx[:, b] * inv_h2 * W
        dW = (-inv_h2) * dx * W[:, None]                         # (N, 3)
        mdW = p_m[idx][:, None] * dW                             # (N, 3)

        # J[a, b] = dv_a / dx_b = sum m_i (v_{i,a} - v_a) dW/dx_b / rho
        J = (dv.T @ mdW) / rho                                   # (3, 3)
        drho = np.sum(mdW, axis=0)                               # (3,)

        # Local effective velocity dispersion squared: sigma_th^2 + (1/3)|v_i - v_mean|^2
        s_i2 = p_sth2[idx] + np.sum(dv * dv, axis=1) / 3.0
        s_eff2 = float(np.sum(mw * s_i2) / rho)
        # Exact Shepard gradient of s_eff^2 (holding v_mean's first-order term: d/dx_b <v^2> - 2 v_mean . dv/dx_b)
        ds_eff2 = np.sum(mdW * (s_i2 - s_eff2)[:, None], axis=0) / rho

        # Project into local cylindrical basis (e_R, e_phi)
        eR = np.array([cos_p[k], sin_p[k], 0.0])
        eP = np.array([-sin_p[k], cos_p[k], 0.0])
        R = rad_flat[k]
        vR = float(np.dot(v_mean, eR))
        vP = float(np.dot(v_mean, eP))
        vr_out[k] = vR
        vphi_out[k] = vP

        # [(v . grad) v]_R in Cartesian is simply eR . (J @ v_mean)!!
        # Wait: exact check! In cylindrical coords:
        # eR . ((v . grad) v) = v_R d_R v_R + (v_phi/R) d_phi v_R + v_z d_z v_R - v_phi^2 / R
        # Because J[a,b] = d v_a / d x_b is in fixed Cartesian coordinates,
        # eR . (J @ v_mean) ALREADY EQUALS v_R d_R v_R + (v_phi/R) d_phi v_R + v_z d_z v_R - v_phi^2/R EXACTLY!
        # Let's include the exact planar 2D convective term (omitting vertical advection v_z d_z v_R to match Dado+25 midplane 2D Eq. 4a,
        # or full 3D (v.grad)v_R): Dado+25 Eq. 4a uses full midplane [(v.grad)v]_r = eR . (J @ v_mean).
        v_planar = np.array([v_mean[0], v_mean[1], 0.0])
        conv_R = float(np.dot(eR, J @ v_planar))

        # Radial pressure gradient acceleration: (1/rho) d_R (rho * s_eff2) = (d_R rho / rho) * s_eff2 + d_R s_eff2
        gradP_R = float(np.dot(eR, drho) / rho * s_eff2 + np.dot(eR, ds_eff2))

        gr = float(gr_flat[k])
        if gr < -1e-6:
            eps_out[k] = (conv_R + gradP_R) / gr - 1.0
            valid[k] = True

    return (
        eps_out.reshape(nr, nphi),
        vr_out.reshape(nr, nphi),
        vphi_out.reshape(nr, nphi),
        rho_out.reshape(nr, nphi),
        valid.reshape(nr, nphi),
    )


def weighted_median(values: np.ndarray, weights: np.ndarray) -> float:
    m = np.isfinite(values) & np.isfinite(weights) & (weights > 0)
    if not np.any(m):
        return float("nan")
    v = values[m]
    w = weights[m]
    order = np.argsort(v)
    v, w = v[order], w[order]
    cdf = np.cumsum(w) / np.sum(w)
    return float(np.interp(0.5, cdf, v))


def process_halo(hl: dict, pdata: dict, out_dir: str):
    """Compute full intrinsic diagnostics & save compact extracted .npz for one halo."""
    r_cut = pdata["r_cut"]

    # Check actual PartType2 contamination within r_cut
    m_lr_in = float(np.sum(pdata["lr_m"][np.linalg.norm(pdata["lr_pos"], axis=1) < r_cut])) if len(pdata["lr_m"]) else 0.0
    m_dm_in = float(np.sum(pdata["dm_m"][np.linalg.norm(pdata["dm_pos"], axis=1) < r_cut])) if len(pdata["dm_m"]) else 0.0
    m_g_in = float(np.sum(pdata["g_m"][np.linalg.norm(pdata["g_pos"], axis=1) < r_cut])) if len(pdata["g_m"]) else 0.0
    m_st_in = float(np.sum(pdata["st_m"][np.linalg.norm(pdata["st_pos"], axis=1) < r_cut])) if len(pdata["st_m"]) else 0.0
    m_tot_in = m_lr_in + m_dm_in + m_g_in + m_st_in
    lr_frac_snap = m_lr_in / max(m_tot_in, 1.0)
    if lr_frac_snap >= 0.01:
        return {"gal_id": hl["gal_id"], "status": "contaminated", "lr_frac_snap": lr_frac_snap}

    # 1. Shrinking-sphere DM+star center and systemic velocity
    if len(pdata["st_m"]) > 0:
        dyn_pos = np.vstack([pdata["dm_pos"], pdata["st_pos"]])
        dyn_vel = np.vstack([pdata["dm_vel"], pdata["st_vel"]])
        dyn_m = np.concatenate([pdata["dm_m"], pdata["st_m"]])
    else:
        dyn_pos, dyn_vel, dyn_m = pdata["dm_pos"], pdata["dm_vel"], pdata["dm_m"]

    x0 = shrinking_sphere_center(dyn_pos, dyn_m, r_init=12.0, r_min=0.4)
    r_dyn = np.linalg.norm(dyn_pos - x0, axis=1)
    v_mask = r_dyn < 3.0
    if np.sum(v_mask) < 30:
        v_mask = r_dyn < 6.0
    v_sys = np.sum(dyn_vel[v_mask] * dyn_m[v_mask, None], axis=0) / np.sum(dyn_m[v_mask])

    # Recenter all particle sets and clip to r_cut
    def recenter(pos, vel, m):
        if len(m) == 0:
            return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0,))
        p = pos - x0
        ok = np.linalg.norm(p, axis=1) < r_cut
        return p[ok], (vel[ok] - v_sys) if vel is not None else None, m[ok]

    dm_p, dm_v, dm_m = recenter(pdata["dm_pos"], pdata["dm_vel"], pdata["dm_m"])
    st_p, st_v, st_m = recenter(pdata["st_pos"], pdata["st_vel"], pdata["st_m"])
    lr_p, _, lr_m = recenter(pdata["lr_pos"], None, pdata["lr_m"])

    g_p_raw = pdata["g_pos"] - x0
    g_ok = np.linalg.norm(g_p_raw, axis=1) < r_cut
    g_p = g_p_raw[g_ok]
    g_v = pdata["g_vel"][g_ok] - v_sys
    g_m = pdata["g_m"][g_ok]
    m_hi_all, sig_th_all = compute_hi_properties(
        g_m, pdata["g_nh"][g_ok], pdata["g_ne"][g_ok], pdata["g_u"][g_ok],
        pdata["g_z"][g_ok], pdata["g_he"][g_ok], pdata["g_rho"][g_ok], pdata["g_hsml"][g_ok]
    )

    # Observable optical/stellar center inside 5 kpc
    if len(st_m) > 0:
        r_st = np.linalg.norm(st_p, axis=1)
        m5 = r_st < 5.0
        if np.sum(m5) >= 20:
            x_star = np.sum(st_p[m5] * st_m[m5, None], axis=0) / np.sum(st_m[m5])
        elif np.sum(r_st < 10.0) >= 10:
            m10 = r_st < 10.0
            x_star = np.sum(st_p[m10] * st_m[m10, None], axis=0) / np.sum(st_m[m10])
        else:
            x_star = np.zeros(3)
    else:
        x_star = np.zeros(3)
    star_offset_kpc = float(np.linalg.norm(x_star))

    # Total HI mass inside r_cut
    m_hi_tot = float(np.sum(m_hi_all))
    m_star_tot = float(np.sum(st_m[np.linalg.norm(st_p, axis=1) < 15.0])) if len(st_m) else 0.0

    # Exact spherical enclosed-mass reference curve v_ref(r) = sqrt(G M(<r) / r)
    all_p_list = [dm_p, g_p]
    all_m_list = [dm_m, g_m]
    if len(st_m) > 0:
        all_p_list.append(st_p); all_m_list.append(st_m)
    if len(lr_m) > 0:
        all_p_list.append(lr_p); all_m_list.append(lr_m)
    all_p = np.vstack(all_p_list)
    all_m = np.concatenate(all_m_list)
    r_all = np.linalg.norm(all_p, axis=1)
    r_grid = np.linspace(0.05, min(r_cut, 30.0), 600)
    ord_r = np.argsort(r_all)
    r_sorted = r_all[ord_r]
    m_cum = np.cumsum(all_m[ord_r])
    idx_g = np.searchsorted(r_sorted, r_grid, side="right") - 1
    m_enc = np.where(idx_g >= 0, m_cum[np.clip(idx_g, 0, len(m_cum) - 1)], 0.0)
    v_ref_grid = np.sqrt(G_KPC * m_enc / r_grid)
    v_ref_max = float(np.max(v_ref_grid))
    r_fid = v_ref_max / 35.0

    if m_hi_tot < 5e5:
        return {
            "gal_id": hl["gal_id"],
            "sim": hl["sim"],
            "pop": hl["pop"],
            "status": "hi_poor",
            "m_hi": m_hi_tot,
            "m_star": m_star_tot,
            "v_ref_max": v_ref_max,
            "lr_frac_snap": lr_frac_snap,
        }

    # Select HI-bearing gas particles (retain >= 99.9% of HI mass)
    hi_mask = m_hi_all > (1e-6 * m_hi_tot / max(len(m_hi_all), 1))
    hi_p = g_p[hi_mask]
    hi_v = g_v[hi_mask]
    hi_m = m_hi_all[hi_mask]
    hi_sth = sig_th_all[hi_mask]
    r_hi_3d = np.linalg.norm(hi_p, axis=1)
    ord_hi = np.argsort(r_hi_3d)
    cdf_hi = np.cumsum(hi_m[ord_hi]) / np.sum(hi_m)
    r50_hi = float(np.interp(0.50, cdf_hi, r_hi_3d[ord_hi]))
    r90_hi = float(np.interp(0.90, cdf_hi, r_hi_3d[ord_hi]))

    # HI angular momentum frame within R_90,HI
    in90 = r_hi_3d <= max(r90_hi, 1.0)
    L_vec = np.sum(hi_m[in90, None] * np.cross(hi_p[in90], hi_v[in90]), axis=0)
    if np.linalg.norm(L_vec) < 1e-12:
        L_vec = np.array([0.0, 0.0, 1.0])
    R_mat = build_rotation_matrix(L_vec)

    hi_pr = hi_p @ R_mat.T
    hi_vr = hi_v @ R_mat.T
    all_pr = all_p @ R_mat.T
    x_star_r = x_star @ R_mat.T

    # Intrinsic 3D shape (c/a)_HI and rotational support kappa_rot,HI within R_90,HI
    w90 = hi_m[in90]
    p90 = hi_pr[in90]
    v90 = hi_vr[in90]
    I_tens = (p90.T * w90) @ p90 / np.sum(w90)
    eigvals = np.sort(np.maximum(np.linalg.eigvalsh(I_tens), 1e-12))
    ca_hi = float(math.sqrt(eigvals[0] / eigvals[2]))

    R90_cyl = np.hypot(p90[:, 0], p90[:, 1])
    vphi90 = (p90[:, 0] * v90[:, 1] - p90[:, 1] * v90[:, 0]) / np.maximum(R90_cyl, 1e-6)
    k_tot = float(np.sum(w90 * np.sum(v90 * v90, axis=1)))
    k_rot = float(np.sum(w90 * (vphi90 * vphi90)))
    kappa_rot_hi = k_rot / max(k_tot, 1e-12)

    # 3D cylindrical radial profiles (for intrinsic ground truth AND matched equilibrium controls)
    r_prof_max = float(np.clip(1.4 * r90_hi, 3.0, min(r_cut, 22.0)))
    dr_p = 0.25
    n_p_bins = max(int(math.ceil(r_prof_max / dr_p)), 12)
    r_edges = np.arange(n_p_bins + 1) * dr_p
    r_mid = 0.5 * (r_edges[:-1] + r_edges[1:])

    R_cyl = np.hypot(hi_pr[:, 0], hi_pr[:, 1])
    z_cyl = hi_pr[:, 2]
    v_phi = (hi_pr[:, 0] * hi_vr[:, 1] - hi_pr[:, 1] * hi_vr[:, 0]) / np.maximum(R_cyl, 1e-6)
    v_rad = (hi_pr[:, 0] * hi_vr[:, 0] + hi_pr[:, 1] * hi_vr[:, 1]) / np.maximum(R_cyl, 1e-6)
    v_z = hi_vr[:, 2]

    sigma_hi = np.zeros(n_p_bins)
    hz_rms = np.zeros(n_p_bins)
    hz_mad = np.zeros(n_p_bins)
    vphi_3d = np.zeros(n_p_bins)
    sig_r_3d = np.zeros(n_p_bins)
    sig_p_3d = np.zeros(n_p_bins)
    sig_z_3d = np.zeros(n_p_bins)
    sig_th_3d = np.zeros(n_p_bins)
    sig_1d_tot = np.zeros(n_p_bins)
    sig_1d_loc = np.zeros(n_p_bins)

    # KDTree for local 0.35 kpc ISM velocity dispersion (excludes large-scale coherent streaming)
    hi_tree = cKDTree(hi_pr)
    rng_loc = np.random.default_rng(hl["halo_idx"] + 7919)

    for k in range(n_p_bins):
        inr = (R_cyl >= r_edges[k]) & (R_cyl < r_edges[k + 1])
        area_pc2 = math.pi * (r_edges[k + 1] ** 2 - r_edges[k] ** 2) * 1e6
        if np.sum(inr) >= 5:
            wk = hi_m[inr]
            wsum = float(np.sum(wk))
            sigma_hi[k] = wsum / area_pc2
            hz_rms[k] = float(math.sqrt(np.sum(wk * z_cyl[inr] ** 2) / wsum))
            hz_mad[k] = 1.4826 * weighted_median(np.abs(z_cyl[inr]), wk)
            vp_m = float(np.sum(wk * v_phi[inr]) / wsum)
            vr_m = float(np.sum(wk * v_rad[inr]) / wsum)
            vz_m = float(np.sum(wk * v_z[inr]) / wsum)
            vphi_3d[k] = vp_m
            sig_r_3d[k] = float(math.sqrt(np.sum(wk * (v_rad[inr] - vr_m) ** 2) / wsum))
            sig_p_3d[k] = float(math.sqrt(np.sum(wk * (v_phi[inr] - vp_m) ** 2) / wsum))
            sig_z_3d[k] = float(math.sqrt(np.sum(wk * (v_z[inr] - vz_m) ** 2) / wsum))
            sig_th_3d[k] = float(math.sqrt(np.sum(wk * (hi_sth[inr] ** 2)) / wsum))
            sig_1d_tot[k] = float(math.sqrt(
                sig_th_3d[k] ** 2 + (sig_r_3d[k] ** 2 + sig_p_3d[k] ** 2 + sig_z_3d[k] ** 2) / 3.0
            ))
            # Local 0.35 kpc patch dispersion (thermal + local isotropic turbulence)
            idx_in = np.where(inr)[0]
            samp = rng_loc.choice(idx_in, size=min(48, len(idx_in)), replace=False)
            lvars = []
            for p_i in samp:
                nbr = hi_tree.query_ball_point(hi_pr[p_i], r=0.35)
                if len(nbr) >= 5:
                    wn = hi_m[nbr]
                    wsn = float(np.sum(wn))
                    vmn = np.sum(wn[:, None] * hi_vr[nbr], axis=0) / wsn
                    dv2n = np.sum((hi_vr[nbr] - vmn[None, :]) ** 2, axis=1) / 3.0
                    lvars.append(float(np.sum(wn * (hi_sth[nbr] ** 2 + dv2n)) / wsn))
            sig_1d_loc[k] = math.sqrt(float(np.median(lvars))) if lvars else sig_1d_tot[k]

    # Intrinsic 3D Jeans/ADC curve using smoothed rho_mid * sigma_R,tot^2
    ok_b = sigma_hi > 1e-3
    v_adc_3d = np.copy(vphi_3d)
    if np.sum(ok_b) >= 4:
        rho_mid = np.where(ok_b, sigma_hi / np.maximum(2.0 * np.maximum(hz_rms, 0.05), 0.1), 1e-6)
        s_rtot2 = sig_r_3d ** 2 + sig_th_3d ** 2
        log_p = np.log(np.maximum(rho_mid * s_rtot2, 1e-12))
        dlogp_dr = np.gradient(log_p, r_mid)
        v_adc_3d = np.sqrt(np.maximum(vphi_3d ** 2 - r_mid * s_rtot2 * dlogp_dr, 0.0))

    # Direct midplane gravity & Shepard-SPH Eulerian disequilibrium (Dado+25 Eq. 4a)
    r_eul_max = float(np.clip(1.1 * r90_hi, 2.0, min(r_cut, 20.0)))
    r_eul = np.arange(0.25, r_eul_max + 0.01, 0.25)
    phi_eul = np.linspace(0.0, 2.0 * math.pi, 36, endpoint=False)
    rr, pp = np.meshgrid(r_eul, phi_eul, indexing="ij")
    gpts = np.column_stack([(rr * np.cos(pp)).ravel(), (rr * np.sin(pp)).ravel(), np.zeros(rr.size)])
    g_vec = compute_midplane_gravity(all_pr, all_m, gpts, eps_soft=0.08, seed=hl["halo_idx"] + 17)
    g_r = (g_vec[:, 0] * np.cos(pp).ravel() + g_vec[:, 1] * np.sin(pp).ravel()).reshape(rr.shape)
    vc_mid_eul = np.sqrt(r_eul * np.maximum(-np.mean(g_r, axis=1), 0.0))
    # Interpolate vc_mid onto r_grid (outside r_eul_max fall back to v_ref_grid)
    v_cmid_grid = np.interp(r_grid, r_eul, vc_mid_eul, left=vc_mid_eul[0], right=v_ref_grid[-1])
    # Smoothly blend to v_ref beyond r_eul[-1]
    beyond = r_grid > r_eul[-1]
    if np.any(beyond):
        v_cmid_grid[beyond] = v_ref_grid[beyond]

    h_sph = float(np.clip(0.15 * r90_hi, 0.25, 0.45))
    eps_st, vr_eul, vp_eul, rho_eul, val_eul = evaluate_shepard_euler(
        hi_pr, hi_vr, hi_m, hi_sth, r_eul, phi_eul, g_r, h_sph=h_sph
    )

    # Inner radial range definition (nominal 0.40 kpc to max(R_fid, 1.50 kpc))
    r_in_lo = 0.40
    r_in_hi = max(r_fid, 1.50)

    w_eul = np.where(val_eul, rho_eul * rr, 0.0)
    in_eul = val_eul & (rr >= r_in_lo) & (rr <= r_in_hi)
    f_eps_all = float(np.sum(w_eul[val_eul & (np.abs(eps_st) > 0.2)]) / max(np.sum(w_eul[val_eul]), 1e-30)) if np.any(val_eul) else float("nan")
    f_eps_in = float(np.sum(w_eul[in_eul & (np.abs(eps_st) > 0.2)]) / max(np.sum(w_eul[in_eul]), 1e-30)) if np.any(in_eul) else float("nan")
    med_eps_in = weighted_median(np.abs(eps_st[in_eul]), w_eul[in_eul]) if np.any(in_eul) else float("nan")

    # Intrinsic inner error diagnostics over [0.40, max(R_fid, 1.50)]
    in_p = (r_mid >= r_in_lo) & (r_mid <= r_in_hi) & ok_b
    vref_p = np.interp(r_mid, r_grid, v_ref_grid)
    vcmid_p = np.interp(r_mid, r_grid, v_cmid_grid)
    if np.any(in_p):
        asph_in = float(np.median(np.abs(vcmid_p[in_p] - vref_p[in_p]) / np.maximum(vref_p[in_p], 1.0)))
        vp3_err_in = float(np.median(np.abs(vphi_3d[in_p] - vref_p[in_p]) / np.maximum(vref_p[in_p], 1.0)))
        va3_err_in = float(np.median(np.abs(v_adc_3d[in_p] - vref_p[in_p]) / np.maximum(vref_p[in_p], 1.0)))
        va3_sgn_in = float(np.median((v_adc_3d[in_p] - vref_p[in_p]) / np.maximum(vref_p[in_p], 1.0)))
    else:
        asph_in = vp3_err_in = va3_err_in = va3_sgn_in = float("nan")

    # Save compact extracted particle + profile archive for mock_hi_generator.py
    os.makedirs(out_dir, exist_ok=True)
    npz_path = os.path.join(out_dir, f"{hl['gal_id']}.npz")
    np.savez_compressed(
        npz_path,
        gal_id=np.array(hl["gal_id"]),
        sim=np.array(hl["sim"]),
        pop=np.array(hl["pop"]),
        halo_idx=np.int64(hl["halo_idx"]),
        x0_cat_offset=x0.astype(np.float64),
        x0_phys=(hl["pos_cat"] + x0).astype(np.float64),
        v_sys=v_sys.astype(np.float64),
        R_mat=R_mat.astype(np.float64),
        x_star_rot=x_star_r.astype(np.float64),
        star_offset_kpc=np.float64(star_offset_kpc),
        m_hi=np.float64(m_hi_tot),
        m_star=np.float64(m_star_tot),
        mvir=np.float64(hl["mvir"]),
        rvir=np.float64(hl["rvir"]),
        d_host=np.float64(hl["d_host"]),
        lr_frac_snap=np.float64(lr_frac_snap),
        v_ref_max=np.float64(v_ref_max),
        r_fid=np.float64(r_fid),
        r50_hi=np.float64(r50_hi),
        r90_hi=np.float64(r90_hi),
        ca_hi=np.float64(ca_hi),
        kappa_rot_hi=np.float64(kappa_rot_hi),
        f_eps_all=np.float64(f_eps_all),
        f_eps_in=np.float64(f_eps_in),
        med_eps_in=np.float64(med_eps_in),
        asph_in=np.float64(asph_in),
        vp3_err_in=np.float64(vp3_err_in),
        va3_err_in=np.float64(va3_err_in),
        va3_sgn_in=np.float64(va3_sgn_in),
        # Radial ground-truth curves
        r_grid=r_grid.astype(np.float32),
        v_ref_grid=v_ref_grid.astype(np.float32),
        v_cmid_grid=v_cmid_grid.astype(np.float32),
        # Cylindrical HI profiles (for matched equilibrium controls)
        r_mid=r_mid.astype(np.float32),
        sigma_hi=sigma_hi.astype(np.float32),
        hz_rms=hz_rms.astype(np.float32),
        hz_mad=hz_mad.astype(np.float32),
        vphi_3d=vphi_3d.astype(np.float32),
        v_adc_3d=v_adc_3d.astype(np.float32),
        sig_r_3d=sig_r_3d.astype(np.float32),
        sig_p_3d=sig_p_3d.astype(np.float32),
        sig_z_3d=sig_z_3d.astype(np.float32),
        sig_th_3d=sig_th_3d.astype(np.float32),
        sig_1d_tot=sig_1d_tot.astype(np.float32),
        sig_1d_loc=sig_1d_loc.astype(np.float32),
        # HI particle cloud in disc frame (float32 for compact storage)
        hi_pos=hi_pr.astype(np.float32),
        hi_vel=hi_vr.astype(np.float32),
        hi_m=hi_m.astype(np.float32),
        hi_sig_th=hi_sth.astype(np.float32),
    )

    return {
        "gal_id": hl["gal_id"],
        "sim": hl["sim"],
        "pop": hl["pop"],
        "status": "ok",
        "m_hi": m_hi_tot,
        "m_star": m_star_tot,
        "v_ref_max": v_ref_max,
        "r_fid": r_fid,
        "r50_hi": r50_hi,
        "r90_hi": r90_hi,
        "ca_hi": ca_hi,
        "kappa_rot_hi": kappa_rot_hi,
        "star_offset_kpc": star_offset_kpc,
        "f_eps_all": f_eps_all,
        "f_eps_in": f_eps_in,
        "med_eps_in": med_eps_in,
        "asph_in": asph_in,
        "vp3_err_in": vp3_err_in,
        "va3_err_in": va3_err_in,
        "va3_sgn_in": va3_sgn_in,
        "n_hi_part": int(len(hi_m)),
        "npz": npz_path,
    }


def cosmic_time_gyr(a: float, omega_m: float, omega_l: float, h: float) -> float:
    """Flat LCDM cosmic time t(a) in Gyr via Gauss-Legendre quadrature."""
    from scipy.integrate import quad
    H0_gyr = h * 0.1022712165  # 100 km/s/Mpc in Gyr^-1
    val, _ = quad(lambda x: 1.0 / (x * math.sqrt(omega_m / (x ** 3) + omega_l)), 1e-8, a, epsabs=1e-12, epsrel=1e-12)
    return val / H0_gyr


def run_two_snap_validation(data_dir: str, out_dir: str, download: bool = False):
    """
    Validate 1-snapshot Eulerian disequilibrium eps_steady against direct
    2-snapshot time derivative eps_dt = -(dv_r/dt) / g_r (snap 599 -> 600)
    in exact comoving-inertial coordinates on 5 FIRE-2 m11 dwarfs.
    """
    results = []
    for sim in M11_TWOSNAP_SIMS:
        halo_path, s600 = ensure_sim_files(sim, data_dir, snap_num=600, download=download)
        _, s599 = ensure_sim_files(sim, data_dir, snap_num=599, download=download)
        hl = select_halos(halo_path, sim, "M11_BASE")[0]

        # Extract snap 600
        pd600_list, meta600 = extract_particles_multi(s600, [hl])
        pd600 = pd600_list[0]
        rec600 = process_halo(hl, pd600, out_dir)
        d600 = np.load(rec600["npz"])

        # Exact snapshot time difference dt_myr
        with h5py.File(s599[0], "r") as f599:
            a599 = float(f599["Header"].attrs["Time"])
            h_p = float(f599["Header"].attrs["HubbleParam"])
            om = float(f599["Header"].attrs["Omega0"])
            ol = float(f599["Header"].attrs["OmegaLambda"])
            box599_com = float(f599["Header"].attrs["BoxSize"]) / h_p
        a600 = meta600["a"]
        t600 = cosmic_time_gyr(a600, om, ol, h_p)
        t599 = cosmic_time_gyr(a599, om, ol, h_p)
        dt_myr = (t600 - t599) * 1000.0

        # Exact comoving-inertial center at snap 599:
        # x_com(t599) = x_com(t600) - (v_sys / a600) * dt
        x0_phys_600 = d600["x0_phys"]
        v_sys = d600["v_sys"]
        R_mat = d600["R_mat"]
        x0_com_600 = x0_phys_600 / a600
        x0_com_599 = x0_com_600 - (v_sys / a600) * (dt_myr * KMS_MYR_TO_KPC)
        x0_phys_599 = x0_com_599 * a599

        # Extract snap 599 gas particles around x0_phys_599
        hl599 = dict(hl)
        hl599["pos_cat"] = x0_phys_599
        pd599_list, _ = extract_particles_multi(s599, [hl599])
        pd599 = pd599_list[0]
        g_p599 = pd599["g_pos"]  # already relative to x0_phys_599
        g_v599 = pd599["g_vel"] - v_sys
        m_hi599, sth599 = compute_hi_properties(
            pd599["g_m"], pd599["g_nh"], pd599["g_ne"], pd599["g_u"],
            pd599["g_z"], pd599["g_he"], pd599["g_rho"], pd599["g_hsml"]
        )
        ok599 = m_hi599 > (1e-6 * float(d600["m_hi"]) / max(len(m_hi599), 1))
        hi_p599_r = g_p599[ok599] @ R_mat.T
        hi_v599_r = g_v599[ok599] @ R_mat.T

        # Evaluate both snapshots on identical cylindrical midplane grid
        r90 = float(d600["r90_hi"])
        r_eul_max = float(np.clip(1.1 * r90, 2.0, 20.0))
        r_eul = np.arange(0.25, r_eul_max + 0.01, 0.25)
        phi_eul = np.linspace(0.0, 2.0 * math.pi, 36, endpoint=False)
        rr, pp = np.meshgrid(r_eul, phi_eul, indexing="ij")
        gpts = np.column_stack([(rr * np.cos(pp)).ravel(), (rr * np.sin(pp)).ravel(), np.zeros(rr.size)])

        # Recompute gravity from snap 600 particles
        x0_off = d600["x0_cat_offset"]
        r_cut = pd600["r_cut"]
        parts_p, parts_m = [], []
        for kp, km in [("dm_pos", "dm_m"), ("g_pos", "g_m"), ("st_pos", "st_m"), ("lr_pos", "lr_m")]:
            if len(pd600[km]) > 0:
                p = pd600[kp] - x0_off
                ok = np.linalg.norm(p, axis=1) < r_cut
                parts_p.append(p[ok] @ R_mat.T)
                parts_m.append(pd600[km][ok])
        g_vec = compute_midplane_gravity(np.vstack(parts_p), np.concatenate(parts_m), gpts, eps_soft=0.08, seed=hl["halo_idx"] + 17)
        g_r = (g_vec[:, 0] * np.cos(pp).ravel() + g_vec[:, 1] * np.sin(pp).ravel()).reshape(rr.shape)

        h_sph = float(np.clip(0.15 * r90, 0.25, 0.45))
        eps_st, vr600, _, rho600, val600 = evaluate_shepard_euler(
            d600["hi_pos"].astype(np.float64), d600["hi_vel"].astype(np.float64),
            d600["hi_m"].astype(np.float64), d600["hi_sig_th"].astype(np.float64),
            r_eul, phi_eul, g_r, h_sph=h_sph
        )
        _, vr599, _, _, val599 = evaluate_shepard_euler(
            hi_p599_r, hi_v599_r, m_hi599[ok599], sth599[ok599],
            r_eul, phi_eul, g_r, h_sph=h_sph
        )

        # dv_r / dt in (km/s)^2 / kpc: (vr600 - vr599) / (dt_myr * KMS_MYR_TO_KPC)
        dv_dt = (vr600 - vr599) / (dt_myr * KMS_MYR_TO_KPC)
        eps_dt = -dv_dt / np.where(g_r < -1e-6, g_r, np.nan)
        both = val600 & val599 & np.isfinite(eps_st) & np.isfinite(eps_dt)
        w = np.where(both, rho600 * rr, 0.0)
        r_fid = float(d600["r_fid"])
        in_m = both & (rr >= 0.40) & (rr <= max(r_fid, 1.50))

        f_dt_all = float(np.sum(w[both & (np.abs(eps_dt) > 0.2)]) / max(np.sum(w[both]), 1e-30))
        f_st_all = float(np.sum(w[both & (np.abs(eps_st) > 0.2)]) / max(np.sum(w[both]), 1e-30))
        f_dt_in = float(np.sum(w[in_m & (np.abs(eps_dt) > 0.2)]) / max(np.sum(w[in_m]), 1e-30))
        f_st_in = float(np.sum(w[in_m & (np.abs(eps_st) > 0.2)]) / max(np.sum(w[in_m]), 1e-30))

        # Pixel-wise Pearson correlation (clipped to [-5, 5] to avoid single-pixel gravity-zero outliers)
        c_mask = both & (np.abs(eps_st) < 5.0) & (np.abs(eps_dt) < 5.0)
        corr = float(np.corrcoef(eps_st[c_mask], eps_dt[c_mask])[0, 1]) if np.sum(c_mask) > 10 else float("nan")

        row = {
            "sim": sim,
            "dt_myr": dt_myr,
            "v_ref_max": float(d600["v_ref_max"]),
            "r_fid_kpc": r_fid,
            "f_eps_dt_gt02_all": f_dt_all,
            "f_eps_steady_gt02_all": f_st_all,
            "f_eps_dt_gt02_inner": f_dt_in,
            "f_eps_steady_gt02_inner": f_st_in,
            "med_abs_eps_dt_inner": weighted_median(np.abs(eps_dt[in_m]), w[in_m]),
            "med_abs_eps_steady_inner": weighted_median(np.abs(eps_st[in_m]), w[in_m]),
            "corr_eps_dt_vs_steady": corr,
        }
        results.append(row)
        print(f"[2-snap] {sim}: dt={dt_myr:.2f} Myr | f(|eps_dt|>0.2)={100*f_dt_all:.1f}% vs steady={100*f_st_all:.1f}% "
              f"(inner {100*f_dt_in:.1f}% vs {100*f_st_in:.1f}%, r={corr:+.3f})", flush=True)

    out_json = os.path.join(out_dir, "euler_two_snap_m11.json")
    with open(out_json, "w") as f:
        json.dump(results, f, indent=2)
    return results


def extract_single_sim(sim: str, data_dir: str, out_dir: str, download: bool):
    pop = "M11_BASE" if sim in M11_BASE_SIMS else "VL11"
    t1 = time.time()
    halo_path, snap_files = ensure_sim_files(sim, data_dir, snap_num=600, download=download)
    halos = select_halos(halo_path, sim, pop)
    print(f"[{sim}] ({pop}) selected {len(halos)} candidate halos ({len(snap_files)} snap files)", flush=True)
    if not halos:
        return []
    pdatas, _ = extract_particles_multi(snap_files, halos)
    sim_census = []
    for hl, pd in zip(halos, pdatas):
        rec = process_halo(hl, pd, out_dir)
        sim_census.append(rec)
        if rec["status"] == "ok":
            print(f"  OK  {rec['gal_id']:38s}: M_HI={rec['m_hi']:.2e}, Vref={rec['v_ref_max']:5.1f}, "
                  f"c/a={rec['ca_hi']:.2f}, f_eps={100*rec['f_eps_all']:4.1f}%, med|eps|_in={rec['med_eps_in']:.2f}", flush=True)
    print(f"[{sim}] finished in {time.time() - t1:.1f}s", flush=True)
    with open(os.path.join(out_dir, f"census_{sim}.json"), "w") as f:
        json.dump(sim_census, f, indent=2)
    return sim_census


def main():
    ap = argparse.ArgumentParser(description="Extract FIRE-2 dwarf galaxies for PC-5805.")
    ap.add_argument("--data-dir", required=True, help="Directory holding FIRE-2 halos/ and <sim>/ snapshots.")
    ap.add_argument("--out-dir", required=True, help="Output directory for per-galaxy .npz and census JSON.")
    ap.add_argument("--sims", nargs="+", default=None, help="Specific simulations to process (default: all VL-11 + M11_BASE).")
    ap.add_argument("--download", action="store_true", help="Download missing FlatHUB HDF5 files.")
    ap.add_argument("--two-snap-m11", action="store_true", help="Run 2-snapshot (snap 599 -> 600) Eulerian validation on 5 m11 dwarfs.")
    ap.add_argument("--workers", type=int, default=1, help="Number of parallel simulation worker processes.")
    args = ap.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    if args.two_snap_m11:
        run_two_snap_validation(args.data_dir, args.out_dir, download=args.download)
        if args.sims is None:
            return

    sims = args.sims if args.sims is not None else (VL11_SIMS + M11_BASE_SIMS)
    census = []
    t0 = time.time()
    if args.workers > 1 and len(sims) > 1:
        with ProcessPoolExecutor(max_workers=min(args.workers, len(sims))) as ex:
            futs = [ex.submit(extract_single_sim, s, args.data_dir, args.out_dir, args.download) for s in sims]
            for fut in futs:
                census.extend(fut.result())
    else:
        for sim in sims:
            census.extend(extract_single_sim(sim, args.data_dir, args.out_dir, args.download))

    census_path = os.path.join(args.out_dir, "fire2_census.json")
    with open(census_path, "w") as f:
        json.dump(census, f, indent=2)
    n_clean = sum(1 for r in census if r["pop"] == "VL11" and r["status"] != "contaminated")
    n_hi = sum(1 for r in census if r["pop"] == "VL11" and r["status"] == "ok")
    print(f"\nExtraction complete in {time.time() - t0:.1f}s: VL11 clean={n_clean}, HI>=5e5={n_hi}. Saved {census_path}", flush=True)


if __name__ == "__main__":
    main()
