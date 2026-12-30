#!/usr/bin/env python3
"""
Supplementary Reproducible Zenodo NetCDF Audit Script for PC-001249 (PC-1249)
=============================================================================
Directly reads the 13 preprocessed NetCDF files from the Lin & Watanabe (2026)
Zenodo reproducibility archive (DOI: 10.5281/zenodo.20074749, NCOMMS-25-54711-T_DATA.zip)
and verifies that the embedded Revision Round 2 arrays and scalars in verify.py
(cmip_m5_cent44, obs_ersst_G_lp, obs_ersst_grad_lp, cmip_grad_lp, and all
de_beta_o masking/regridding variants) reproduce from the raw NetCDF files.

Note: verify.py itself runs 100% offline using Python 3 stdlib + numpy + scipy only.
This optional script additionally requires netCDF4 (and the downloaded Zenodo files).

Usage:
    python3 extract_zenodo_audit.py --data-dir /path/to/NCOMMS-25-54711-T_DATA
"""

import argparse
import os
import sys
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.signal import butter, filtfilt


def _get_nc():
    try:
        import netCDF4 as nc
    except ImportError:
        sys.exit("Error: netCDF4 is required to read raw Zenodo NetCDF files (verify.py does not require netCDF4).")
    return nc


def calc_grad(field, lat, lon):
    lat_m = (lat >= -5.0) & (lat <= 5.0)
    w_m = (lon >= 110.0) & (lon <= 180.0)
    e_m = (lon >= 180.0) & (lon <= 280.0)
    cw = np.cos(np.deg2rad(lat[lat_m]))[:, None]

    def bm(sub):
        ok = np.isfinite(sub)
        w = np.broadcast_to(cw, sub.shape) * ok
        return np.nansum(sub * w, axis=(-2, -1)) / np.sum(w, axis=(-2, -1))

    return bm(field[..., lat_m, :][..., w_m]) - bm(field[..., lat_m, :][..., e_m])


def calc_G(field, lat):
    lm = (lat >= -60.0) & (lat <= 60.0)
    cw = np.cos(np.deg2rad(lat[lm]))[:, None]
    sub = field[..., lm, :]
    ok = np.isfinite(sub)
    w = np.broadcast_to(cw, sub.shape) * ok
    return np.nansum(sub * w, axis=(-2, -1)) / np.sum(w, axis=(-2, -1))


def main():
    parser = argparse.ArgumentParser(description="Verify PC-001249 Zenodo NetCDF derivations against verify.py.")
    parser.add_argument("--data-dir", required=True, help="Path to extracted NCOMMS-25-54711-T_DATA directory.")
    args = parser.parse_args()
    nc = _get_nc()

    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import verify

    d, meta = verify.load_embedded_bundle()
    models = meta["models"]
    offsets = np.concatenate([[0], np.cumsum(d["model_nens"])])

    # 1. Audit Zenodo ERSSTv5 low-pass file (land-zero encoding & de_beta_o variants)
    ersst_path = os.path.join(args.data_dir, "OBS_SST_preprocessed", "noaa_ersstv5_sst_anomaly_10_year_filters_1854-2023.nc")
    with nc.Dataset(ersst_path) as ds_e:
        elat = np.asarray(ds_e.variables["lat"][:], dtype=np.float64)
        elon = np.asarray(ds_e.variables["lon"][:], dtype=np.float64)
        eyr = np.asarray(ds_e.variables["year"][:], dtype=int)
        el_raw = np.asarray(ds_e.variables["ersst_lowpass"][:], dtype=np.float64)
    if elat[0] > elat[-1]:
        elat = elat[::-1]
        el_raw = el_raw[:, ::-1, :]

    n_nan = int(np.isnan(el_raw).sum())
    land_e = np.all(el_raw == 0.0, axis=0)
    n_zero_land = int(land_e.sum())
    assert n_nan == meta["obs_beta_audit"]["n_nan_ersst"] == 0
    assert n_zero_land == meta["obs_beta_audit"]["n_zero_land_cells"] == 5032

    e_asis = el_raw[(eyr >= 1920) & (eyr <= 2023)].copy()
    e_ocn = e_asis.copy()
    e_ocn[:, land_e] = np.nan
    G_asis = calc_G(e_asis, elat)
    G_ocn = calc_G(e_ocn, elat)
    g_asis = calc_grad(e_asis, elat, elon)

    assert np.max(np.abs(G_asis - d["obs_ersst_G_lp"])) < 1e-6
    assert np.max(np.abs(g_asis - d["obs_ersst_grad_lp"])) < 1e-6

    def reg2d(field, G):
        Gc = G - G.mean()
        Tc = field - field.mean(axis=0, keepdims=True)
        return np.einsum("tij,t->ij", Tc, Gc) / np.dot(Gc, Gc)

    beta_asis = reg2d(e_asis, G_asis)
    beta_ocn = reg2d(e_ocn, G_ocn)
    assert abs(float(calc_grad(beta_asis, elat, elon)) - meta["obs_beta_audit"]["nat_asis_de_beta_o"]) < 1e-6
    assert abs(float(calc_grad(beta_ocn, elat, elon)) - meta["obs_beta_audit"]["nat_ocn_de_beta_o"]) < 1e-6

    rgi_asis_lin = RegularGridInterpolator((elat, elon), beta_asis, method="linear", bounds_error=False, fill_value=np.nan)
    rgi_asis_nn = RegularGridInterpolator((elat, elon), beta_asis, method="nearest", bounds_error=False, fill_value=np.nan)
    rgi_ocn_z = RegularGridInterpolator((elat, elon), np.nan_to_num(beta_ocn, nan=0.0), method="linear", bounds_error=False, fill_value=0.0)
    rgi_val = RegularGridInterpolator((elat, elon), (~land_e).astype(np.float64), method="linear", bounds_error=False, fill_value=0.0)

    # 2. Verify all 10 CMIP large ensembles
    b, a = butter(2, 0.1, btype="low", fs=1.0)
    for idx, m in enumerate(models):
        s0, s1 = int(offsets[idx]), int(offsets[idx + 1])
        mpath = os.path.join(args.data_dir, "CMIP_SST_preprocessed", f"{m}_SST_preprocessed_1920-2023.nc")
        with nc.Dataset(mpath) as ds_m:
            mlat = np.asarray(ds_m.variables["lat"][:], dtype=np.float64)
            mlon = np.asarray(ds_m.variables["lon"][:], dtype=np.float64)
            sa = np.asarray(ds_m.variables["sst_anomaly"][:], dtype=np.float64)
            slp = np.asarray(ds_m.variables["sst_anomaly_lp10y"][:], dtype=np.float64)
        sa[np.abs(sa) > 1e10] = np.nan
        slp[np.abs(slp) > 1e10] = np.nan

        g_lp = calc_grad(slp, mlat, mlon)
        g_m5 = filtfilt(b, a, calc_grad(sa, mlat, mlon), axis=1)
        cent_m5 = verify.ols_slope_vec(g_m5) * 44.0
        assert np.max(np.abs(g_lp - d["cmip_grad_lp"][s0:s1])) < 1e-5
        assert np.max(np.abs(cent_m5 - d["cmip_m5_cent44"][s0:s1])) < 1e-5

        mmask = np.isfinite(slp[0, 0])
        MLAT, MLON = np.meshgrid(mlat, mlon, indexing="ij")
        pts = np.stack([MLAT, MLON], axis=-1)
        rm = meta["req2_cmip"]["cos"][m]
        d_bug = float(calc_grad(np.where(mmask, rgi_asis_lin(pts), np.nan), mlat, mlon))
        d_bil = float(calc_grad(rgi_asis_lin(pts), mlat, mlon))
        d_nn = float(calc_grad(rgi_asis_nn(pts), mlat, mlon))
        vw = rgi_val(pts)
        d_ocn = float(calc_grad(np.where(mmask & (vw > 0), rgi_ocn_z(pts) / np.where(vw > 0, vw, 1.0), np.nan), mlat, mlon))
        assert abs(d_bug - rm["de_beta_o_prev_bug"]) < 1e-6
        assert abs(d_bil - rm["de_beta_o_asis_bilin"]) < 1e-6
        assert abs(d_nn - rm["de_beta_o_asis_nn"]) < 1e-6
        assert abs(d_ocn - rm["de_beta_o_ocn_regrid"]) < 1e-6
        print(f"  Verified {m:<14}: cmip_grad_lp, cmip_m5_cent44, de_beta_o(bil={d_bil:+.4f}, ocn={d_ocn:+.4f}, prev_bug={d_bug:+.4f}) OK")

    print("\nALL 11 ZENODO NETCDF FILES REPRODUCED AND MATCHED verify.py WITHIN <1e-5!")


if __name__ == "__main__":
    main()
