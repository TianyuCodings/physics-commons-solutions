#!/usr/bin/env python3
"""Generate Track 1 direct FIRE-2 cosmological hydrodynamical Binulator + GravSphere runs
(323 runs across 7 Milky Way-mass hosts + 2 res30 isolated zooms) and the 14-host
Rockstar+star dwarf catalog (`cat_14host.json`, 444 dwarfs).

Input Data References (Public FIRE-2 Data Release):
  - Publication: Wetzel et al. (2023), ApJS 265, 44 (arXiv:2202.06969).
  - Archive root: https://users.flatironinstitute.org/~mgrudic/fire2_public_release/core/
  - Catalog files per simulation:
      {sim}/halo/rockstar_dm/catalog_hdf5/halo_600.hdf5
      {sim}/halo/rockstar_dm/catalog_hdf5/star_600.hdf5
      {sim}/snapshot_times.txt
  - Snapshot particle files (z=0) per Track 1 simulation:
      {sim}/output/snapdir_600/snapshot_600.{0..N-1}.hdf5
  - Simulations included:
      * 14-host catalog (11 simulations):
          ELVIS pairs (6 hosts): m12_elvis_RomeoJuliet_res3500, m12_elvis_RomulusRemus_res4000,
                                 m12_elvis_ThelmaLouise_res4000
          m12z (1 host):         m12z_res4200
          Latte (7 hosts):       m12b_res7100, m12c_res7100, m12f_res7100, m12i_res7100,
                                 m12m_res7100, m12r_res7100, m12w_res7100
      * Track 1 snapshot extraction & 323 Binulator+GravSphere runs (5 MW/LG sims = 7 hosts + 2 res30):
          m12_elvis_RomeoJuliet_res3500, m12_elvis_ThelmaLouise_res4000, m12z_res4200,
          m12f_res7100, m12i_res7100, m10q_res30, m10v_res30.

Dependencies:
  Python 3 + numpy + scipy + h5py (h5py required for reading FIRE-2 HDF5 catalogs/snapshots).

Usage:
  # Stage 1: compile 14-host Rockstar+star catalog (444 dwarfs, ~700 MB download)
  python3 generate_track1_fire2.py --stage catalog --data-dir ./fire2_data --out-dir ./out_t1 --download

  # Stage 2: extract 3D mass profiles & 6D star cutouts for selected simulations
  python3 generate_track1_fire2.py --stage extract --data-dir ./fire2_data --out-dir ./out_t1 --sims m12i_res7100 --download

  # Stage 3: generate random-LOS + 3-orthogonal-LOS mocks and run Binulator + GravSphere MCMC
  python3 generate_track1_fire2.py --stage fit --out-dir ./out_t1 --sims m12i_res7100 --workers 32
"""
import argparse
import hashlib
import json
import os
import re
import time
import urllib.request
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np

from gravsphere_engine import G_ACC_SI, G_KPC_KMS, binulate_catalog, run_gravsphere_mcmc

FIRE2_BASE_URL = "https://users.flatironinstitute.org/~mgrudic/fire2_public_release/core"

SIMS_14HOST = [
    ("m12_elvis_RomeoJuliet_res3500", 2),
    ("m12_elvis_RomulusRemus_res4000", 2),
    ("m12_elvis_ThelmaLouise_res4000", 2),
    ("m12z_res4200", 1),
    ("m12b_res7100", 1),
    ("m12c_res7100", 1),
    ("m12f_res7100", 1),
    ("m12i_res7100", 1),
    ("m12m_res7100", 1),
    ("m12r_res7100", 1),
    ("m12w_res7100", 1),
]

SIMS_TRACK1_MW = [
    "m12_elvis_RomeoJuliet_res3500",
    "m12_elvis_ThelmaLouise_res4000",
    "m12z_res4200",
    "m12f_res7100",
    "m12i_res7100",
]

SIMS_TRACK1_ISO30 = ["m10q_res30", "m10v_res30"]

# Simulations where 3 orthogonal LOS (x, y, z) projections are also run on weak-tide satellites
ORTHO_LOS_SIMS = {
    "m12_elvis_RomeoJuliet_res3500": 18,
    "m12i_res7100": 8,
    "m12z_res4200": 6,
}


def _download_if_missing(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return
    os.makedirs(os.path.dirname(os.path.abspath(dst)), exist_ok=True)
    print(f"Downloading {url} -> {dst}")
    urllib.request.urlretrieve(url, dst)


def _load_snap_redshifts(snap_times_path):
    z_by_snap = {}
    with open(snap_times_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) >= 3:
                try:
                    z_by_snap[int(parts[0])] = float(parts[2])
                except ValueError:
                    pass
    return z_by_snap


def _deterministic_seed(key, base_seed=300000):
    h = int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:8], 16)
    return int((base_seed + h) % (2 ** 31 - 1))


def _estimate_jacobi_rt(d_host_kpc, M_bound, M_host_enc):
    """Point-mass / isothermal Jacobi tidal radius r_t = d * (M_sat / (2 * M_host(<d)))^(1/3)."""
    if d_host_kpc > 400.0 or M_host_enc <= 0.0:
        return 999.0
    return float(d_host_kpc * (max(M_bound, 1e4) / (2.0 * M_host_enc)) ** (1.0 / 3.0))


def build_14host_catalog(data_dir, out_dir, download=False, sims_filter=None):
    import h5py

    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for sim, n_hosts in SIMS_14HOST:
        if sims_filter and sim not in sims_filter:
            continue
        sdir = os.path.join(data_dir, sim)
        f_halo = os.path.join(sdir, "halo_600.hdf5")
        f_star = os.path.join(sdir, "star_600.hdf5")
        f_times = os.path.join(sdir, "snapshot_times.txt")
        if download:
            _download_if_missing(f"{FIRE2_BASE_URL}/{sim}/halo/rockstar_dm/catalog_hdf5/halo_600.hdf5", f_halo)
            _download_if_missing(f"{FIRE2_BASE_URL}/{sim}/halo/rockstar_dm/catalog_hdf5/star_600.hdf5", f_star)
            _download_if_missing(f"{FIRE2_BASE_URL}/{sim}/snapshot_times.txt", f_times)
        z_map = _load_snap_redshifts(f_times)
        with h5py.File(f_halo, "r") as fh, h5py.File(f_star, "r") as fs:
            h_cosmo = float(fh["cosmology:hubble"][()])
            om_cosmo = float(fh["cosmology:omega_matter"][()])
            m200m = fh["mass.200m"][:]
            m_bound = fh["mass.bound"][:]
            m_peak = fh["mass.peak"][:]
            vmax = fh["vel.circ.max"][:]
            vpeak = fh["vel.circ.peak"][:]
            pos = fh["position"][:]
            r200m = fh["radius"][:]
            snap_pk = fh["mass.peak.snapshot"][:]
            m_star = fs["star.mass"][:]
            n_star = fs["star.number"][:]
            r50 = fs["star.radius.50"][:]
            t90 = fs["star.form.time.90"][:]
            lowres = fh["mass.lowres"][:] if "mass.lowres" in fh else np.zeros(len(m200m))

            # Identify primary high-resolution MW-mass host(s) by largest stellar mass
            host_order = np.argsort(m_star)[::-1]
            host_idxs = []
            for hi in host_order:
                if len(host_idxs) == 0:
                    host_idxs.append(int(hi))
                elif len(host_idxs) < n_hosts:
                    if all(np.linalg.norm(pos[hi] - pos[hj]) > 250.0 for hj in host_idxs):
                        host_idxs.append(int(hi))
                if len(host_idxs) >= n_hosts:
                    break

            for i in range(len(m200m)):
                if i in host_idxs:
                    continue
                if n_star[i] < 40 or m_star[i] < 1.0e5 or m_star[i] > 1.0e8:
                    continue
                if m_peak[i] <= 0.0 or vpeak[i] <= 0.0:
                    continue
                if lowres[i] / max(float(m_bound[i]), 1.0) >= 0.02:
                    continue
                dists = [float(np.linalg.norm(pos[i] - pos[hj])) for hj in host_idxs]
                j_near = int(np.argmin(dists))
                d_kpc = dists[j_near]
                h_idx = host_idxs[j_near]
                if d_kpc < 350.0:
                    env = "sat"
                    # Approximate host enclosed mass within d_kpc using isothermal/NFW scaling
                    m_host_d = float(m200m[h_idx]) * min(1.0, d_kpc / max(float(r200m[h_idx]), 1.0))
                    rt_kpc = _estimate_jacobi_rt(d_kpc, float(m_bound[i]), m_host_d)
                elif 450.0 < d_kpc < 2500.0:
                    env = "fld"
                    rt_kpc = 999.0
                else:
                    continue
                rows.append({
                    "sim": sim,
                    "idx": int(i),
                    "env": env,
                    "d_kpc": round(d_kpc, 4),
                    "Mstar": float(m_star[i]),
                    "Nstar": int(n_star[i]),
                    "r50_kpc": round(float(r50[i]), 4),
                    "M_bound": float(m_bound[i]),
                    "M_peak": float(m_peak[i]),
                    "Vmax": round(float(vmax[i]), 4),
                    "Vpeak": round(float(vpeak[i]), 4),
                    "r_tidal_kpc": round(rt_kpc, 4),
                    "z_peak": round(float(z_map.get(int(snap_pk[i]), 0.0)), 4),
                    "t_form90": round(float(t90[i]), 4),
                    "h": round(h_cosmo, 4),
                    "omega_m": round(om_cosmo, 4),
                })

    out_path = os.path.join(out_dir, "cat_14host.json")
    with open(out_path, "w") as f:
        json.dump(rows, f)
    n_sat = sum(1 for r in rows if r["env"] == "sat")
    n_fld = sum(1 for r in rows if r["env"] == "fld")
    print(f"[Stage 1] Compiled {len(rows)} dwarfs ({n_sat} sat, {n_fld} fld) -> {out_path}")
    return rows


def _power03_rconv(r_dm, m_dm_part, rho_crit=135.05):
    """Power et al. (2003) relaxation convergence radius (kappa_P = 0.6)."""
    if len(r_dm) < 50:
        return 1.0
    r_s = np.sort(r_dm)
    n_enc = np.arange(1, len(r_s) + 1, dtype=np.float64)
    rho_bar = (n_enc * m_dm_part) / ((4.0 / 3.0) * np.pi * np.maximum(r_s, 1e-4) ** 3)
    t_rat = (np.sqrt(200.0) / 8.0) * (n_enc / np.log(np.maximum(n_enc, 2.0))) * np.sqrt(rho_crit / np.maximum(rho_bar, 1e-10))
    ok = np.where((t_rat >= 0.6) & (n_enc >= 200))[0]
    return float(r_s[ok[0]]) if len(ok) > 0 else float(r_s[-1])


def extract_snapshots(data_dir, out_dir, sims, download=False):
    import h5py
    from scipy.spatial import cKDTree

    os.makedirs(os.path.join(out_dir, "cutouts"), exist_ok=True)
    cat_path = os.path.join(out_dir, "cat_14host.json")
    cat_by_sim = {}
    if os.path.exists(cat_path):
        with open(cat_path) as f:
            for r in json.load(f):
                cat_by_sim.setdefault(r["sim"], []).append(r)

    rj_dm_check = {}
    for sim in sims:
        t0 = time.time()
        sdir = os.path.join(data_dir, sim)
        f_halo = os.path.join(sdir, "halo_600.hdf5")
        f_star = os.path.join(sdir, "star_600.hdf5")
        f_times = os.path.join(sdir, "snapshot_times.txt")
        snap_dir = os.path.join(sdir, "snapdir_600")
        os.makedirs(snap_dir, exist_ok=True)

        if download:
            _download_if_missing(f"{FIRE2_BASE_URL}/{sim}/halo/rockstar_dm/catalog_hdf5/halo_600.hdf5", f_halo)
            _download_if_missing(f"{FIRE2_BASE_URL}/{sim}/halo/rockstar_dm/catalog_hdf5/star_600.hdf5", f_star)
            _download_if_missing(f"{FIRE2_BASE_URL}/{sim}/snapshot_times.txt", f_times)
            url_dir = f"{FIRE2_BASE_URL}/{sim}/output/snapdir_600/"
            html = urllib.request.urlopen(url_dir, timeout=30).read().decode()
            snap_files = sorted(set(re.findall(r'href="(snapshot_600[^"]*\.hdf5)"', html)))
            for sf in snap_files:
                _download_if_missing(url_dir + sf, os.path.join(snap_dir, sf))

        snap_files = sorted(
            os.path.join(snap_dir, fn) for fn in os.listdir(snap_dir) if fn.startswith("snapshot_600") and fn.endswith(".hdf5")
        )
        if not snap_files:
            raise FileNotFoundError(f"No snapshot_600.*.hdf5 files in {snap_dir}; pass --download.")

        # Target halos for this simulation
        with h5py.File(f_halo, "r") as fh, h5py.File(f_star, "r") as fs:
            pos_h = fh["position"][:]
            vel_h = fh["velocity"][:]
            m_dm_part = float(fh["info:dark.particle.mass"][()])
            if sim in SIMS_TRACK1_ISO30:
                i_main = int(np.argmax(fs["star.mass"][:]))
                targets = [{
                    "sim": sim,
                    "idx": i_main,
                    "env": "isolated_zoom",
                    "d_kpc": 9999.0,
                    "r_tidal_kpc": 999.0,
                    "M_peak": float(fh["mass.peak"][i_main]),
                    "M_bound": float(fh["mass.bound"][i_main]),
                    "Vmax": float(fh["vel.circ.max"][i_main]),
                    "Vpeak": float(fh["vel.circ.peak"][i_main]),
                    "t_form90": float(fs["star.form.time.90"][i_main]),
                }]
            else:
                targets = [
                    {**r, "env": ("satellite" if r["env"] == "sat" else "field")}
                    for r in cat_by_sim.get(sim, [])
                ]

            star_idx_map = {t["idx"]: np.asarray(fs["star.indices"][t["idx"]], dtype=np.int64) for t in targets}

        # Read snapshot chunks and accumulate particles within 12 kpc of each target halo
        t_pos = np.array([pos_h[t["idx"]] for t in targets], dtype=np.float64)
        t_vel = np.array([vel_h[t["idx"]] for t in targets], dtype=np.float64)
        dm_r_lists = [[] for _ in targets]
        dm_m_lists = [[] for _ in targets]
        gas_r_lists = [[] for _ in targets]
        gas_m_lists = [[] for _ in targets]
        # Store member star phase space keyed by global star index
        all_needed_sidx = set()
        for arr in star_idx_map.values():
            all_needed_sidx.update(arr.tolist())
        star_store = {}
        star_offset = 0

        for sf in snap_files:
            with h5py.File(sf, "r") as fp:
                h_val = float(fp["Header"].attrs["HubbleParam"])
                # Stars (PartType4): extract Rockstar-assigned member stars
                if "PartType4" in fp and "Coordinates" in fp["PartType4"]:
                    n_s = fp["PartType4/Coordinates"].shape[0]
                    # Check which global indices fall in [star_offset, star_offset + n_s)
                    local_need = [gi - star_offset for gi in all_needed_sidx if star_offset <= gi < star_offset + n_s]
                    if local_need:
                        local_need.sort()
                        sc = fp["PartType4/Coordinates"][local_need] / h_val
                        sv = fp["PartType4/Velocities"][local_need]
                        sm = fp["PartType4/Masses"][local_need] * (1.0e10 / h_val)
                        for loc_k, loc_i in enumerate(local_need):
                            star_store[star_offset + loc_i] = (sc[loc_k], sv[loc_k], float(sm[loc_k]))
                    star_offset += n_s

                # DM (PartType1) & Gas (PartType0): query particles within 12 kpc of target centers
                for pt, r_lists, m_lists in (("PartType1", dm_r_lists, dm_m_lists), ("PartType0", gas_r_lists, gas_m_lists)):
                    if pt not in fp or "Coordinates" not in fp[pt]:
                        continue
                    coords = fp[f"{pt}/Coordinates"][:] / h_val
                    masses = fp[f"{pt}/Masses"][:] * (1.0e10 / h_val)
                    # Coarse bounding box around all targets
                    bmin = t_pos.min(axis=0) - 15.0
                    bmax = t_pos.max(axis=0) + 15.0
                    in_bb = np.all((coords >= bmin) & (coords <= bmax), axis=1)
                    if not np.any(in_bb):
                        continue
                    c_sub = coords[in_bb]
                    m_sub = masses[in_bb]
                    pt_tree = cKDTree(c_sub)
                    # For each target halo, collect nearby particles within 12 kpc
                    for ti in range(len(targets)):
                        idx_p = pt_tree.query_ball_point(t_pos[ti], r=12.0)
                        if idx_p:
                            d_p = np.linalg.norm(c_sub[idx_p] - t_pos[ti], axis=1)
                            r_lists[ti].append(d_p)
                            m_lists[ti].append(m_sub[idx_p])

        # Save extracted cutouts and 3D spherical profiles for this simulation
        extracted = []
        r_prof = np.geomspace(0.03, 10.0, 50)
        for ti, t in enumerate(targets):
            sidx = star_idx_map[t["idx"]]
            s_rows = [star_store[int(gi)] for gi in sidx if int(gi) in star_store]
            if len(s_rows) < 35:
                continue
            s_pos = np.array([x[0] for x in s_rows], dtype=np.float64) - t_pos[ti]
            s_vel = np.array([x[1] for x in s_rows], dtype=np.float64) - t_vel[ti]
            s_m = np.array([x[2] for x in s_rows], dtype=np.float64)
            # Re-center on stellar median position & velocity
            s_pos -= np.median(s_pos, axis=0)
            s_vel -= np.median(s_vel, axis=0)
            r_s = np.linalg.norm(s_pos, axis=1)
            r50_3d = float(np.median(r_s))

            dm_r = np.concatenate(dm_r_lists[ti]) if dm_r_lists[ti] else np.array([])
            dm_m = np.concatenate(dm_m_lists[ti]) if dm_m_lists[ti] else np.array([])
            gas_r = np.concatenate(gas_r_lists[ti]) if gas_r_lists[ti] else np.array([])
            gas_m = np.concatenate(gas_m_lists[ti]) if gas_m_lists[ti] else np.array([])

            m_dm_enc = np.array([float(np.sum(dm_m[dm_r < rv])) for rv in r_prof])
            m_st_enc = np.array([float(np.sum(s_m[r_s < rv])) for rv in r_prof])
            m_gs_enc = np.array([float(np.sum(gas_m[gas_r < rv])) for rv in r_prof])
            r_conv = _power03_rconv(dm_r, m_dm_part)

            # Inner DM density log-slope gamma_DM(0.3 - 1.0 kpc)
            edges_g = np.geomspace(0.3, 1.0, 6)
            rc_g = np.sqrt(edges_g[:-1] * edges_g[1:])
            vols_g = (4.0 / 3.0) * np.pi * (edges_g[1:] ** 3 - edges_g[:-1] ** 3)
            rhos_g = np.array([
                float(np.sum(dm_m[(dm_r >= edges_g[j]) & (dm_r < edges_g[j + 1])])) / vols_g[j]
                for j in range(len(rc_g))
            ])
            gamma_dm = float(np.polyfit(np.log10(rc_g), np.log10(rhos_g), 1)[0]) if np.all(rhos_g > 0) else None

            key = f"{sim}__h{t['idx']}"
            if sim == "m12_elvis_RomeoJuliet_res3500":
                rj_dm_check[key] = [float(np.sum(dm_m[dm_r < 1.0])), float(np.sum(dm_m[dm_r < 2.0]))]

            extracted.append({
                "key": key,
                "sim": sim,
                "idx": t["idx"],
                "env": t["env"],
                "d_host_kpc": t["d_kpc"],
                "rt_over_r50": float(t["r_tidal_kpc"] / max(r50_3d, 1e-3)),
                "Mstar_mem": float(np.sum(s_m)),
                "Mgas_2r50": float(np.sum(gas_m[gas_r < 2.0 * r50_3d])) if len(gas_r) else 0.0,
                "n_star_mem": int(len(s_m)),
                "r50_3d": r50_3d,
                "r_conv_kpc": r_conv,
                "m_dm_part": m_dm_part,
                "cat_M_peak": float(t["M_peak"]),
                "cat_M_bound": float(t["M_bound"]),
                "cat_Vmax": float(t["Vmax"]),
                "cat_Vpeak": float(t["Vpeak"]),
                "t_form_90": float(t["t_form90"]),
                "gamma_dm_03_10": gamma_dm,
                "r_prof": r_prof.tolist(),
                "m_dm_enc": m_dm_enc.tolist(),
                "m_st_enc": m_st_enc.tolist(),
                "m_gs_enc": m_gs_enc.tolist(),
                "star_pos": s_pos.astype(np.float32).tolist(),
                "star_vel": s_vel.astype(np.float32).tolist(),
            })

        out_sim = os.path.join(out_dir, "cutouts", f"{sim}.json")
        with open(out_sim, "w") as f:
            json.dump(extracted, f)
        print(f"[Stage 2] Extracted {len(extracted)} halos for {sim} in {time.time() - t0:.1f}s -> {out_sim}")

    if rj_dm_check:
        with open(os.path.join(out_dir, "rj_dm_check.json"), "w") as f:
            json.dump(rj_dm_check, f)


def _fit_one_fire2_projection(job):
    g = job["gal"]
    los = job["los"]
    seed = job["seed"]
    rng = np.random.default_rng(seed)

    pos = np.asarray(g["star_pos"], dtype=np.float64)
    vel = np.asarray(g["star_vel"], dtype=np.float64)

    # Choose unit line-of-sight vector n_hat
    if los == "x":
        u_los = np.array([1.0, 0.0, 0.0])
    elif los == "y":
        u_los = np.array([0.0, 1.0, 0.0])
    elif los == "z":
        u_los = np.array([0.0, 0.0, 1.0])
    else:
        vec = rng.normal(size=3)
        u_los = vec / np.linalg.norm(vec)

    z_proj = pos @ u_los
    r_perp_vec = pos - z_proj[:, None] * u_los[None, :]
    R_proj = np.linalg.norm(r_perp_vec, axis=1)
    vz_true = vel @ u_los

    # Mock spectroscopic sample: up to N_kin = 1000 stars with sigma_v = 2.0 km/s
    n_tot = len(R_proj)
    n_kin = min(1000, n_tot)
    sel = rng.choice(n_tot, size=n_kin, replace=False) if n_tot > n_kin else np.arange(n_tot)
    R_kin = R_proj[sel]
    vz_err = np.full(n_kin, 2.0, dtype=np.float64)
    vz_obs = vz_true[sel] + rng.normal(0.0, vz_err)

    Mbar_tot = g["Mstar_mem"] + g["Mgas_2r50"]
    bdat = binulate_catalog(
        R_proj,
        np.ones(n_tot),
        R_kin,
        vz_obs,
        vz_err,
        np.ones(n_kin),
        Mstar=Mbar_tot,
        target_per_bin=30.0,
        max_bins=25,
        min_bins=4,
        clip_sigma=None,
        seed=seed + 1000,
    )
    r_kin = np.asarray(bdat["r_kin"], dtype=np.float64)
    r_eval = np.geomspace(max(0.03, r_kin[0]), max(r_kin[-1], 2.0 * bdat["Rhalf"]), 36)

    fit = run_gravsphere_mcmc(
        bdat,
        r_eval=r_eval,
        n_walkers=job["n_walkers"],
        n_steps=job["n_steps"],
        burn=job["burn"],
        prior_mode="julio25_wide",
        nr=52,
        nth=32,
        seed=seed + 2000,
    )
    rp = np.asarray(g["r_prof"], dtype=np.float64)
    mb_t = np.interp(r_eval, rp, np.asarray(g["m_st_enc"]) + np.asarray(g["m_gs_enc"]))
    mt_t = mb_t + np.interp(r_eval, rp, np.asarray(g["m_dm_enc"]))

    return {
        "key": g["key"],
        "sim": g["sim"],
        "env": g["env"],
        "los": los,
        "d_host_kpc": g["d_host_kpc"],
        "rt_over_r50": g["rt_over_r50"],
        "Mstar_mem": g["Mstar_mem"],
        "Mgas_2r50": g["Mgas_2r50"],
        "n_star_mem": g["n_star_mem"],
        "r50_3d": g["r50_3d"],
        "Rhalf_fit": float(bdat["Rhalf"]),
        "r_conv_kpc": g["r_conv_kpc"],
        "m_dm_part": g["m_dm_part"],
        "cat_M_peak": g["cat_M_peak"],
        "cat_M_bound": g["cat_M_bound"],
        "cat_Vmax": g["cat_Vmax"],
        "cat_Vpeak": g["cat_Vpeak"],
        "t_form_90": g["t_form_90"],
        "gamma_dm_03_10": g["gamma_dm_03_10"],
        "r_kin_min": float(r_kin[0]),
        "r_kin_max": float(r_kin[-1]),
        "r_eval": r_eval.tolist(),
        "log_gbar_true": np.log10(np.maximum(G_ACC_SI * mb_t / (r_eval ** 2), 1e-20)).tolist(),
        "log_gobs_true": np.log10(np.maximum(G_ACC_SI * mt_t / (r_eval ** 2), 1e-20)).tolist(),
        "log_gbar_med": fit["log_gbar_med"],
        "log_gobs_med": fit["log_gobs_med"],
        "log_gobs_lo": fit["log_gobs_lo"],
        "log_gobs_hi": fit["log_gobs_hi"],
    }


def fit_track1(out_dir, sims, workers=32, n_walkers=36, n_steps=400, burn=200, base_seed=300000):
    jobs = []
    for sim in sims:
        cpath = os.path.join(out_dir, "cutouts", f"{sim}.json")
        if not os.path.exists(cpath):
            raise FileNotFoundError(f"Missing cutout file {cpath}; run --stage extract first.")
        with open(cpath) as f:
            gals = json.load(f)
        for g in gals:
            jobs.append({
                "gal": g,
                "los": "random",
                "seed": _deterministic_seed(f"{g['key']}__random", base_seed),
                "n_walkers": n_walkers,
                "n_steps": n_steps,
                "burn": burn,
            })
        # Add 3 orthogonal LOS projections (x, y, z) for res30 isolated zooms and top weak-tide satellites
        if sim in SIMS_TRACK1_ISO30:
            ortho_gals = gals
        elif sim in ORTHO_LOS_SIMS:
            wk_sats = [
                g for g in gals
                if g["env"] == "satellite" and g["rt_over_r50"] > 4.0 and g["d_host_kpc"] > 50.0 and g["cat_Vmax"] > 8.0
            ]
            wk_sats.sort(key=lambda g: g["n_star_mem"], reverse=True)
            ortho_gals = wk_sats[: ORTHO_LOS_SIMS[sim]]
        else:
            ortho_gals = []
        for g in ortho_gals:
            for axis in ("x", "y", "z"):
                jobs.append({
                    "gal": g,
                    "los": axis,
                    "seed": _deterministic_seed(f"{g['key']}__{axis}", base_seed),
                    "n_walkers": n_walkers,
                    "n_steps": n_steps,
                    "burn": burn,
                })

    t0 = time.time()
    print(f"[Stage 3] Running {len(jobs)} FIRE-2 Track 1 Binulator+GravSphere MCMC fits across {workers} workers...")
    with ProcessPoolExecutor(max_workers=min(workers, max(1, len(jobs)))) as ex:
        results = list(ex.map(_fit_one_fire2_projection, jobs))
    out_path = os.path.join(out_dir, "fire_t1.json")
    with open(out_path, "w") as f:
        json.dump(results, f)
    print(f"[Stage 3] Completed {len(results)} Track 1 runs in {time.time() - t0:.1f}s -> {out_path}")
    return results


def main():
    ap = argparse.ArgumentParser(description="End-to-end FIRE-2 Track 1 extraction, mock observation, and fitting pipeline.")
    ap.add_argument("--stage", choices=["catalog", "extract", "fit", "all"], required=True)
    ap.add_argument("--data-dir", default="./fire2_data", help="Directory for downloaded FIRE-2 HDF5 catalogs/snapshots")
    ap.add_argument("--out-dir", default="./out_t1", help="Output directory for JSON catalogs, cutouts, and fits")
    ap.add_argument("--sims", nargs="*", default=None, help="Subset of simulation names (default: all Track 1 sims)")
    ap.add_argument("--download", action="store_true", help="Download missing FIRE-2 files from Flatiron public release")
    ap.add_argument("--workers", type=int, default=min(10, os.cpu_count() or 1))
    ap.add_argument("--n-walkers", type=int, default=36)
    ap.add_argument("--n-steps", type=int, default=400)
    ap.add_argument("--burn", type=int, default=200)
    ap.add_argument("--seed", type=int, default=300000)
    args = ap.parse_args()

    sims_use = args.sims if args.sims else (SIMS_TRACK1_MW + SIMS_TRACK1_ISO30)
    if args.stage in ("catalog", "all"):
        build_14host_catalog(args.data_dir, args.out_dir, download=args.download, sims_filter=(args.sims if args.stage == "catalog" and args.sims else None))
    if args.stage in ("extract", "all"):
        extract_snapshots(args.data_dir, args.out_dir, sims=sims_use, download=args.download)
    if args.stage in ("fit", "all"):
        fit_track1(args.out_dir, sims=sims_use, workers=args.workers, n_walkers=args.n_walkers, n_steps=args.n_steps, burn=args.burn, base_seed=args.seed)


if __name__ == "__main__":
    main()
