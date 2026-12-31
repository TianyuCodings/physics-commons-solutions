#!/usr/bin/env python3
"""
00_prepare_real_cf4_data.py — Build compact offline .npz line-of-sight datasets
for the real public CosmicFlows-4 Tully-Fisher catalogs (Kourkchi+2020, ApJ 902,
145; VizieR J/ApJ/902/145) matched against two published real-space 2MRS
peculiar-velocity/density reconstructions (R_max = 200 h^-1 Mpc):
  1. Lilow & Nusser (2021, MNRAS 507, 1557, CORAS): linear Wiener-filter 2MRS
     (201^3 grid, 5 h^-1 Mpc smoothing; documented constant CF3 external dipole
      (+95, -172, +28) km/s subtracted inside R<=200 h^-1 Mpc to recover the
      purely internal linear velocity field at fiducial f*sigma_8 = 0.405).
  2. Lilow, Ganeschaiah Veena & Nusser (2024, arXiv:2404.02278, 2MRS-NeuralNet):
     neural-network 2MRS reconstruction (128^3 grid, 3 h^-1 Mpc smoothing).

Raw downloaded archives reside in /workspace/work/PC-006996/real_data/;
compact LOS .npz bundles are written to /workspace/submission/PC-006996/data/
so 07_real_cf4_fits.py and verify.py run completely offline with zero network.
"""
import os, json
import numpy as np
from scipy import interpolate

C_LIGHT = 299792.458
RAW_DIR = "/workspace/work/PC-006996/real_data"
OUT_DIR = "/workspace/submission/PC-006996/data"
os.makedirs(OUT_DIR, exist_ok=True)


def load_vizier_tsv(path):
    cols, rows = None, []
    with open(path, "r", errors="ignore") as f:
        lines = f.readlines()
    data_start = None
    for idx, ln in enumerate(lines):
        if ln.startswith("#") or not ln.strip():
            continue
        if cols is None:
            cols = [c.strip() for c in ln.rstrip("\n").split("\t")]
            data_start = idx + 3
            break
    for ln in lines[data_start:]:
        if not ln.strip() or ln.startswith("#"):
            continue
        parts = ln.rstrip("\n").split("\t")
        if len(parts) < len(cols):
            parts += [""] * (len(cols) - len(parts))
        rows.append(parts[:len(cols)])
    return cols, rows


def eq_to_gal(ra_deg, dec_deg):
    ra, dec = np.deg2rad(ra_deg), np.deg2rad(dec_deg)
    x = np.cos(dec) * np.cos(ra)
    y = np.cos(dec) * np.sin(ra)
    z = np.sin(dec)
    R = np.array([
        [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
        [+0.4941094278755837, -0.4448296299600112, +0.7469822444972189],
        [-0.8676661490190047, -0.1980763734312015, +0.4559837761750669],
    ])
    gal = np.vstack([x, y, z]).T @ R.T
    b = np.rad2deg(np.arcsin(np.clip(gal[:, 2], -1.0, 1.0)))
    l = np.rad2deg(np.arctan2(gal[:, 1], gal[:, 0])) % 360.0
    return l, b, gal


def load_cf4_band(band="w1", zcmb_max=0.05, b_min=7.5, eta_min=-0.3):
    c1, r1 = load_vizier_tsv(os.path.join(RAW_DIR, "cf4_tf_table1.tsv"))
    c4, r4 = load_vizier_tsv(os.path.join(RAW_DIR, "cf4_tf_table4.tsv"))
    t4_map = {}
    i_pgc4, i_vcmb4 = c4.index("PGC"), c4.index("Vcmb")
    for row in r4:
        try:
            t4_map[int(row[i_pgc4])] = float(row[i_vcmb4])
        except Exception:
            pass

    def pf(s):
        s = s.strip()
        return float(s) if s else np.nan

    i_pgc = c1.index("PGC")
    i_ra, i_de = c1.index("_RA"), c1.index("_DE")
    i_lw, i_elw = c1.index("logWmxi"), c1.index("e_logWmxi")
    i_mag = c1.index("W1*mag" if band == "w1" else "i*mag")
    i_q = c1.index("QWflag" if band == "w1" else "QSflag")

    out = []
    for row in r1:
        pgc = int(row[i_pgc])
        if pgc not in t4_map:
            continue
        vcmb = t4_map[pgc]
        ra, de = pf(row[i_ra]), pf(row[i_de])
        lw, elw = pf(row[i_lw]), pf(row[i_elw])
        mag = pf(row[i_mag])
        q = int(row[i_q]) if row[i_q].strip() else 0
        eta = lw - 2.5
        if (np.isfinite(ra) and np.isfinite(de) and np.isfinite(eta)
                and np.isfinite(elw) and elw > 0 and np.isfinite(mag)
                and q == 5 and eta > eta_min and 0.0 < vcmb < zcmb_max * C_LIGHT):
            out.append((pgc, ra, de, vcmb, mag, eta, elw))
    arr = np.array(out, dtype=float)
    l_deg, b_deg, rhat = eq_to_gal(arr[:, 1], arr[:, 2])
    m = np.abs(b_deg) > b_min
    arr, l_deg, b_deg, rhat = arr[m], l_deg[m], b_deg[m], rhat[m]
    return {
        "pgc": arr[:, 0].astype(np.int32),
        "l_deg": l_deg.astype(np.float32),
        "b_deg": b_deg.astype(np.float32),
        "rhat": rhat.astype(np.float64),
        "cz_obs": arr[:, 3].astype(np.float64),
        "m_obs": arr[:, 4].astype(np.float64),
        "eta_obs": arr[:, 5].astype(np.float64),
        "sigma_eta": arr[:, 6].astype(np.float64),
    }


def eval_coras_los(tag, rhat, r_grid):
    c = (np.arange(201) - 100.0) * 2.0
    d = np.load(os.path.join(RAW_DIR, f"lilow21/delta_{tag}.npy"))
    v = np.load(os.path.join(RAW_DIR, f"lilow21/vel_{tag}.npy")).copy()
    X, Y, Z = np.meshgrid(c, c, c, indexing="ij")
    inside = (X**2 + Y**2 + Z**2) <= 200.0**2
    # Subtract documented CORAS constant external dipole (+95, -172, +28) km/s
    v[inside, 0] -= 95.0
    v[inside, 1] -= (-172.0)
    v[inside, 2] -= 28.0
    N, Nr = len(rhat), len(r_grid)
    pts = (rhat[:, None, :] * r_grid[None, :, None]).reshape(-1, 3)
    d_los = interpolate.RegularGridInterpolator((c, c, c), d, bounds_error=False, fill_value=0.0)(pts).reshape(N, Nr)
    v_los = (interpolate.RegularGridInterpolator((c, c, c), v[..., 0], bounds_error=False, fill_value=0.0)(pts).reshape(N, Nr) * rhat[:, 0:1]
             + interpolate.RegularGridInterpolator((c, c, c), v[..., 1], bounds_error=False, fill_value=0.0)(pts).reshape(N, Nr) * rhat[:, 1:2]
             + interpolate.RegularGridInterpolator((c, c, c), v[..., 2], bounds_error=False, fill_value=0.0)(pts).reshape(N, Nr) * rhat[:, 2:3])
    return d_los.astype(np.float32), v_los.astype(np.float32)


def eval_lilow24_los(rhat, r_grid):
    c = (np.arange(128) - 63.5) * 3.125
    d = np.nan_to_num(np.load(os.path.join(RAW_DIR, "lilow24/density.npy")) - 1.0, nan=0.0)
    vx = np.nan_to_num(np.load(os.path.join(RAW_DIR, "lilow24/xVelocity.npy")), nan=0.0)
    vy = np.nan_to_num(np.load(os.path.join(RAW_DIR, "lilow24/yVelocity.npy")), nan=0.0)
    vz = np.nan_to_num(np.load(os.path.join(RAW_DIR, "lilow24/zVelocity.npy")), nan=0.0)
    N, Nr = len(rhat), len(r_grid)
    pts = (rhat[:, None, :] * r_grid[None, :, None]).reshape(-1, 3)
    d_los = interpolate.RegularGridInterpolator((c, c, c), d, bounds_error=False, fill_value=0.0)(pts).reshape(N, Nr)
    v_los = (interpolate.RegularGridInterpolator((c, c, c), vx, bounds_error=False, fill_value=0.0)(pts).reshape(N, Nr) * rhat[:, 0:1]
             + interpolate.RegularGridInterpolator((c, c, c), vy, bounds_error=False, fill_value=0.0)(pts).reshape(N, Nr) * rhat[:, 1:2]
             + interpolate.RegularGridInterpolator((c, c, c), vz, bounds_error=False, fill_value=0.0)(pts).reshape(N, Nr) * rhat[:, 2:3])
    return d_los.astype(np.float32), v_los.astype(np.float32)


def main():
    r_grid = np.linspace(1.0, 199.0, 100)
    meta = {}
    for band in ["w1", "i"]:
        cat = load_cf4_band(band=band)
        d_lg, v_lg = eval_coras_los("zLG", cat["rhat"], r_grid)
        d_cmb, v_cmb = eval_coras_los("zCMB", cat["rhat"], r_grid)
        d_nn, v_nn = eval_lilow24_los(cat["rhat"], r_grid)
        out_path = os.path.join(OUT_DIR, f"cf4_{band}_2mrs_los.npz")
        np.savez_compressed(
            out_path,
            r_grid=r_grid,
            pgc=cat["pgc"], l_deg=cat["l_deg"], b_deg=cat["b_deg"],
            rhat=cat["rhat"], cz_obs=cat["cz_obs"], m_obs=cat["m_obs"],
            eta_obs=cat["eta_obs"], sigma_eta=cat["sigma_eta"],
            delta_coras_zLG=d_lg, vint_coras_zLG=v_lg,
            delta_coras_zCMB=d_cmb, vint_coras_zCMB=v_cmb,
            delta_lilow24_nn=d_nn, vint_lilow24_nn=v_nn,
        )
        sz = os.path.getsize(out_path) / (1024 * 1024)
        print(f"Saved {out_path} (N={len(cat['pgc'])}, {sz:.2f} MB)")
        meta[band] = {"N": int(len(cat["pgc"])), "file": os.path.basename(out_path), "size_mb": round(sz, 3)}
    with open(os.path.join(OUT_DIR, "provenance.json"), "w") as f:
        json.dump({
            "cf4_catalog": "Kourkchi et al. (2020), ApJ 902, 145, VizieR J/ApJ/902/145 table1 & table4 (Q==5, eta>-0.3, |b|>7.5 deg, 0<Vcmb<15000 km/s)",
            "coras_linear_2mrs": "Lilow & Nusser (2021), MNRAS 507, 1557 (rlilow/CORAS, 201^3 grid, 5 h^-1 Mpc smoothing; subtracted documented (+95,-172,+28) km/s constant offset inside R<=200 h^-1 Mpc)",
            "lilow24_nn_2mrs": "Lilow, Ganeschaiah Veena & Nusser (2024), arXiv:2404.02278 (rlilow/2MRS-NeuralNet, 128^3 grid, 3 h^-1 Mpc smoothing)",
            "samples": meta,
        }, f, indent=2)


if __name__ == "__main__":
    main()
