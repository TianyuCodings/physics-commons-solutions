#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons Problem PC-003186 (PC-3186):
  "Redshift-dependent Type Ia supernova distance bias from progenitor-age evolution"

Dependencies: Python 3 standard library + numpy + scipy ONLY (zero network calls).
Data directory: Path(__file__).resolve().parent / "data" (all staged offline datasets).
Usage: python3 verify.py (works from any current working directory)

Reproduces and asserts every numerical result in SOLUTION.md and CHANGES.md across four pillars:
  1. Redshift-binned age-matched young-host cosmology, cosmology-free Quiescent-vs-Coeval
     differential test, direct comparison with Son et al. (2025, Sec. 5 & Fig. 10), and
     full model-family breakdown (SN-only LCDM / wCDM / w0waCDM [wa>=-3 & free wa],
     Joint SN+BAO, and Joint SN+BAO+CMB flat w0waCDM with Student-t importance sampling).
  2. Simultaneous non-linear EIV standardization (broken-alpha + beta(M_*) + global/local
     mass & age) across volume-limited ZTF SN Ia DR2 (z <= 0.06, N=883, dust-free c<0 &
     outskirts dDLR>1), DES-Dovekie (P_Ia>0.99, N=1,619), and Pantheon+ (N=1,590 / 1,469),
     plus Nicolas+21 prompt-fraction cosmological propagation.
  3. Forensic audit of Sah, Rameez & Sarkar (2026, arXiv:2606.09650, MNRAS) Analysis C1
     (Table 2) & Analysis C2 (Table 1) across all 4 reference frames (zHD, zCMB, zHEL, zLG),
     exposing the +biasCor_m_b sign bug via exact rank-14 + CID-block Woodbury likelihood.
  4. Free-scatter Kelly (2007) LINMIX & controlled EIV reproduction/audit of Chung et al.
     (2026, arXiv:2605.21586) Fig. 1 (exact vector-extracted N=196/195/100 Pantheon+ sample
     and error inputs, settling Revision Round 2 Request 1) plus Chung+25 / Park+26
     HR_young(z) subtraction error-transfer audit.
"""
from __future__ import annotations

import csv
import math
import multiprocessing as mp
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

# Prevent OpenBLAS/OMP thread oversubscription on small-matrix Woodbury & Cholesky calls
for _blas_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_blas_var] = "1"

import numpy as np
from scipy import linalg, optimize, special
from scipy.interpolate import CubicSpline

DATA_DIR = Path(__file__).resolve().parent / "data"
C_KMS = 299792.458
H0_FID = 70.0
H0_GYR = 70.0 / 977.79222168  # Gyr^-1

# ---------------------------------------------------------------------------
# Cosmology, Cosmic Age, SFH+DTD Age Models, & DESI DR2 BAO + Planck 2018 CMB
# ---------------------------------------------------------------------------
GL_X, GL_W = np.polynomial.legendre.leggauss(48)

# DESI DR2 BAO (arXiv:2503.14738, Table IV) + exact official covariance
DESI_DR2_Z = np.array([0.295, 0.510, 0.510, 0.706, 0.706, 0.934, 0.934, 1.321, 1.321, 1.484, 1.484, 2.330, 2.330])
DESI_DR2_TYPE = ["DV", "DM", "DH", "DM", "DH", "DM", "DH", "DM", "DH", "DM", "DH", "DM", "DH"]
DESI_DR2_OBS = np.array([
    7.942, 13.588, 21.863, 17.351, 19.455, 21.576, 17.641,
    27.601, 14.176, 30.512, 12.817, 38.988, 8.632,
])
DESI_DR2_ERR = np.array([
    0.075, 0.167, 0.425, 0.177, 0.330, 0.152, 0.193,
    0.318, 0.221, 0.760, 0.516, 0.531, 0.101,
])
DESI_DR2_CORR_PAIRS = [
    (1, 2, -0.459), (3, 4, -0.404), (5, 6, -0.416),
    (7, 8, -0.434), (9, 10, -0.500), (11, 12, -0.431),
]
_C_BAO = np.diag(DESI_DR2_ERR ** 2)
for _i, _j, _r in DESI_DR2_CORR_PAIRS:
    _C_BAO[_i, _j] = _C_BAO[_j, _i] = _r * DESI_DR2_ERR[_i] * DESI_DR2_ERR[_j]
BAO_ICOV = linalg.inv(_C_BAO)

# Planck 2018 TT,TE,EE+lowE+lensing compressed shift parameters (Chen et al. 2019, w0waCDM)
CMB_MEAN = np.array([1.74963, 301.80845, 0.02237])
_CMB_ERR = np.array([0.0046, 0.088, 0.00015])
_CMB_CORR = np.array([
    [1.00, 0.46, -0.66],
    [0.46, 1.00, -0.33],
    [-0.66, -0.33, 1.00],
])
CMB_ICOV = linalg.inv(np.outer(_CMB_ERR, _CMB_ERR) * _CMB_CORR)


def t_univ_gyr(z, Om=0.315):
    """Exact flat-LCDM cosmic age in Gyr (H0=70 km/s/Mpc, Om=0.315)."""
    z = np.asarray(z, dtype=np.float64)
    a = 1.0 / (1.0 + z)
    Ol = 1.0 - Om
    return (2.0 / (3.0 * H0_GYR * np.sqrt(Ol))) * np.arcsinh(np.sqrt((Ol / Om) * (a ** 3)))


# SFH inversion lookup grids (Chabrier return fraction R=0.40)
_R_RET = 0.40
_X_GRID = np.geomspace(1e-3, 80.0, 2000)
_EX = np.exp(-_X_GRID)
_SSFR_T_DEL = (_X_GRID ** 2 * _EX) / (1.0 - (1.0 + _X_GRID) * _EX)  # delayed-tau: 2 -> 0
_SSFR_T_EXP = (_X_GRID * _EX) / (1.0 - _EX)                          # exp-tau: 1 -> 0


def sfh_ages_from_ssfr(z_arr, log_ssfr_arr, sfh_type="delayed_tau", t_form=0.5, dtd_type="C14"):
    """
    Invert a parametric SFH (delayed-tau psi(t)=t*exp(-t/tau) or exponential-tau psi(t)=exp(-t/tau))
    starting at t_form=0.5 Gyr (or younger burst duration T_eff < T_max when sSFR exceeds the rising
    limit) to estimate mass-weighted host age t_host and DTD-convolved SN Ia progenitor ages.
    DTD choices:
      - 'C14': Childress+14 / Son+25 smooth power-law peaking near tp=0.3 Gyr, slope -1
      - 'W26': Wiseman+26 / Maoz+14 prompt power-law dt^-1.13 for dt >= 0.04 Gyr
    """
    z_arr = np.asarray(z_arr, dtype=np.float64)
    ssfr_gyr = (10.0 ** np.clip(np.asarray(log_ssfr_arr, dtype=np.float64), -25.0, -7.0)) * 1e9
    T_max = np.maximum(t_univ_gyr(z_arr) - t_form, 0.5)
    N = len(z_arr)
    t_host = np.empty(N, dtype=np.float64)
    t_prog_mean = np.empty(N, dtype=np.float64)
    t_prog_med = np.empty(N, dtype=np.float64)

    u = np.linspace(1e-4, 1.0 - 1e-4, 300)
    du = u[1] - u[0]
    lut = _SSFR_T_DEL if sfh_type == "delayed_tau" else _SSFR_T_EXP

    for i in range(N):
        Tm = T_max[i]
        s = ssfr_gyr[i]
        dim_val = s * Tm * (1.0 - _R_RET)
        if dim_val >= lut[0]:
            if sfh_type == "delayed_tau":
                T_eff = float(np.clip(2.0 / ((1.0 - _R_RET) * s), 0.10, Tm))
                psi = 1.0 - u
            else:
                T_eff = float(np.clip(1.0 / ((1.0 - _R_RET) * s), 0.10, Tm))
                psi = np.ones_like(u)
            dt = u * T_eff
        else:
            T_eff = Tm
            x = _X_GRID[-1] if dim_val <= lut[-1] else float(np.interp(dim_val, lut[::-1], _X_GRID[::-1]))
            dt = u * T_eff
            psi = (1.0 - u) * np.exp(-x * (1.0 - u)) if sfh_type == "delayed_tau" else np.exp(-x * (1.0 - u))

        t_host[i] = float(np.sum(dt * psi) / np.sum(psi))

        if dtd_type == "C14":
            r = dt / 0.3
            phi = np.where(
                dt >= 0.04,
                np.where(r > 2.0, (1.0 / r) / (1.0 + r ** (-11.0)), (r ** 10) / (r ** 11 + 1.0)),
                0.0,
            )
        elif dtd_type == "W26":
            phi = np.where(dt >= 0.04, dt ** (-1.13), 0.0)
        else:
            raise ValueError(dtd_type)

        w_p = psi * phi * du
        sw = float(np.sum(w_p))
        if sw <= 0.0:
            t_prog_mean[i] = 0.04
            t_prog_med[i] = 0.04
        else:
            w_p /= sw
            t_prog_mean[i] = float(np.sum(dt * w_p))
            t_prog_med[i] = float(np.interp(0.5, np.cumsum(w_p), dt))

    return t_host, t_prog_mean, t_prog_med


def select_age_matched(z, age, base_mask, target_age, half_width, zbins, tol=0.15):
    """
    Deterministic redshift-binned age matching strictly blind to SN brightness/MU/HR.
    Within each redshift bin, starts from |age - target_age| <= half_width and iteratively trims
    the extreme age outlier on the biased side until |mean(age) - target_age| <= tol (or N <= 10).
    """
    sel = np.zeros(len(z), dtype=bool)
    for zlo, zhi in zbins:
        in_bin = np.where(
            base_mask & (z >= zlo) & (z < zhi)
            & (age >= target_age - half_width) & (age <= target_age + half_width)
        )[0]
        if len(in_bin) == 0:
            continue
        cur = list(in_bin)
        while len(cur) > 10:
            m = float(np.mean(age[cur]))
            if abs(m - target_age) <= tol:
                break
            j = int(np.argmax(age[cur])) if m > target_age else int(np.argmin(age[cur]))
            cur.pop(j)
        sel[cur] = True
    return sel


def E_w0wa(z, Om, w0, wa, Or=0.0):
    zp1 = 1.0 + z
    Ode = 1.0 - Om - Or
    de = Ode * (zp1 ** (3.0 * (1.0 + w0 + wa))) * np.exp(-3.0 * wa * z / zp1)
    val = Om * zp1 ** 3 + Or * zp1 ** 4 + de
    return np.sqrt(np.maximum(val, 1e-30))


def dM_dimless(z_arr, Om, w0, wa, Or=0.0):
    z = np.atleast_1d(np.asarray(z_arr, dtype=np.float64))
    zg = 0.5 * z[:, None] * (GL_X[None, :] + 1.0)
    Ez = E_w0wa(zg, Om, w0, wa, Or=Or)
    return 0.5 * z * np.sum(GL_W[None, :] / Ez, axis=1)


def mu_theory_w0wa(zHD, zHEL, Om, w0, wa):
    dM = dM_dimless(zHD, Om, w0, wa, Or=0.0)
    dL_Mpc = (C_KMS / H0_FID) * (1.0 + zHEL) * dM
    return 5.0 * np.log10(np.maximum(dL_Mpc, 1e-30)) + 25.0


def chi2_desi_bao_only(Om, w0, wa):
    """Exact DESI DR2 BAO chi2 analytically profiling the single scale factor c/(100*h*r_d)."""
    dm = dM_dimless(DESI_DR2_Z, Om, w0, wa, Or=0.0)
    ez = E_w0wa(DESI_DR2_Z, Om, w0, wa, Or=0.0)
    vec = np.empty(len(DESI_DR2_Z), dtype=np.float64)
    for i, tp in enumerate(DESI_DR2_TYPE):
        if tp == "DM":
            vec[i] = dm[i]
        elif tp == "DH":
            vec[i] = 1.0 / ez[i]
        else:
            vec[i] = (DESI_DR2_Z[i] * dm[i] * dm[i] / ez[i]) ** (1.0 / 3.0)
    Iv = BAO_ICOV @ vec
    a_hat = float(np.dot(Iv, DESI_DR2_OBS) / np.dot(vec, Iv))
    r = a_hat * vec - DESI_DR2_OBS
    return float(r @ BAO_ICOV @ r)


def chi2_desi_planck(Om, h, obh2, w0, wa):
    if not (0.05 < Om < 0.85 and 0.40 < h < 1.00 and 0.015 < obh2 < 0.030):
        return 1e12
    omh2 = Om * h * h
    Tcmb = 2.7255
    theta_cmb = Tcmb / 2.7
    Or_h2 = 2.469e-5 * (1.0 + 0.2271 * 3.046) * (Tcmb / 2.725) ** 4
    Or = Or_h2 / (h * h)
    rd = 55.154 * np.exp(-72.3 * (0.0006 + 0.06 / 93.14) ** 2) / (omh2 ** 0.25351 * obh2 ** 0.12807)
    c_H0 = C_KMS / (100.0 * h)

    dm_unique = dM_dimless(DESI_DR2_Z, Om, w0, wa, Or=Or)
    Ez_bao = E_w0wa(DESI_DR2_Z, Om, w0, wa, Or=Or)
    pred = np.empty(len(DESI_DR2_Z), dtype=np.float64)
    for i, tp in enumerate(DESI_DR2_TYPE):
        DM = c_H0 * dm_unique[i]
        DH = c_H0 / Ez_bao[i]
        if tp == "DM":
            pred[i] = DM / rd
        elif tp == "DH":
            pred[i] = DH / rd
        else:
            pred[i] = ((DESI_DR2_Z[i] * DM * DM * DH) ** (1.0 / 3.0)) / rd
    r_bao = pred - DESI_DR2_OBS
    chi2 = float(r_bao @ BAO_ICOV @ r_bao)

    g1 = (0.0783 * obh2 ** (-0.238)) / (1.0 + 39.5 * obh2 ** 0.763)
    g2 = 0.560 / (1.0 + 21.1 * obh2 ** 1.81)
    z_star = 1048.0 * (1.0 + 0.00124 * obh2 ** (-0.738)) * (1.0 + g1 * omh2 ** g2)
    a_star = 1.0 / (1.0 + z_star)
    Rb = 31500.0 * obh2 * theta_cmb ** (-4)
    ts = np.sqrt(a_star)
    t_nodes = 0.5 * (GL_X + 1.0) * ts
    a_nodes = t_nodes * t_nodes
    E_a2 = np.sqrt(
        np.maximum(
            Om * a_nodes + Or
            + (1.0 - Om - Or) * a_nodes ** (1.0 - 3.0 * (w0 + wa)) * np.exp(-3.0 * wa * (1.0 - a_nodes)),
            1e-30,
        )
    )
    rs = c_H0 * np.sum(0.5 * ts * GL_W * (2.0 * t_nodes) / (E_a2 * np.sqrt(3.0 * (1.0 + Rb * a_nodes))))

    dm_low = dM_dimless(5.0, Om, w0, wa, Or=Or)[0]
    a_lo, a_hi = a_star, 1.0 / 6.0
    a_m = 0.5 * (a_hi - a_lo) * GL_X + 0.5 * (a_hi + a_lo)
    E_m = np.sqrt(
        np.maximum(
            Om * a_m + Or
            + (1.0 - Om - Or) * a_m ** (1.0 - 3.0 * (w0 + wa)) * np.exp(-3.0 * wa * (1.0 - a_m)),
            1e-30,
        )
    )
    dm_star_dim = dm_low + 0.5 * (a_hi - a_lo) * np.sum(GL_W / E_m)
    R_th = np.sqrt(Om) * dm_star_dim
    lA_th = np.pi * (c_H0 * dm_star_dim) / rs
    dv = np.array([R_th, lA_th, obh2]) - CMB_MEAN
    chi2 += float(dv @ CMB_ICOV @ dv)
    return chi2


# ---------------------------------------------------------------------------
# Offline Data Loaders (Path(__file__).resolve().parent / "data")
# ---------------------------------------------------------------------------
def load_des_dovekie():
    def load_snana(path):
        rows = []
        hdr = None
        with open(path) as f:
            for line in f:
                if line.startswith("VARNAMES:"):
                    hdr = line.strip().split()[1:]
                elif line.startswith("SN:"):
                    rows.append(line.strip().split()[1:])
        return hdr, rows

    hd_hdr, hd_rows = load_snana(DATA_DIR / "DES-Dovekie_HD.csv")
    meta_hdr, meta_rows = load_snana(DATA_DIR / "DES-Dovekie_Metadata.csv")
    hi = {h: i for i, h in enumerate(hd_hdr)}
    mi = {h: i for i, h in enumerate(meta_hdr)}
    meta_map = {(r[mi["CID"]], int(r[mi["IDSURVEY"]])): r for r in meta_rows}
    matched = [meta_map[(r[hi["CID"]], int(r[hi["IDSURVEY"]]))] for r in hd_rows]

    d = {}
    for k in ["zHD", "zHEL", "MU", "MUERR", "PROBIA_BEAMS"]:
        d[k] = np.array([float(r[hi[k]]) for r in hd_rows], dtype=np.float64)
    d["IDSURVEY"] = np.array([int(r[hi["IDSURVEY"]]) for r in hd_rows])
    for k in [
        "mB", "mBERR", "x1", "x1ERR", "c", "cERR", "COV_x1_c", "COV_x1_x0", "COV_c_x0",
        "x0", "biasCor_mu", "HOST_LOGMASS", "HOST_LOGsSFR", "HOST_COLOR", "HOST_DDLR", "MUERR_VPEC",
    ]:
        d[k] = np.array([float(r[mi[k]]) for r in matched], dtype=np.float64)

    npz = np.load(DATA_DIR / "DES_STAT+SYS.npz")
    n = int(npz["nsn"][0])
    icov = np.zeros((n, n), dtype=np.float64)
    iu = np.triu_indices(n)
    icov[iu] = npz["cov"]
    icov = icov + icov.T - np.diag(np.diag(icov))
    cov = linalg.inv(icov)
    return d, cov


def load_pantheon_all():
    with open(DATA_DIR / "Pantheon+SH0ES.dat") as f:
        hdr = f.readline().strip().split()
        rows = [l.strip().split() for l in f if l.strip()]
    cols = {h: i for i, h in enumerate(hdr)}
    d = {"CID": np.array([r[cols["CID"]] for r in rows])}
    for k in [
        "zHD", "zHEL", "zCMB", "MU_SH0ES", "MU_SH0ES_ERR_DIAG", "m_b_corr", "mB", "mBERR",
        "x1", "x1ERR", "c", "cERR", "x0", "COV_x1_c", "COV_x1_x0", "COV_c_x0",
        "HOST_LOGMASS", "biasCor_m_b", "IS_CALIBRATOR", "RA", "DEC",
        "m_b_corr_err_DIAG", "m_b_corr_err_RAW", "m_b_corr_err_VPEC",
        "biasCor_m_b_COVADD", "biasCor_m_b_COVSCALE", "IDSURVEY",
    ]:
        d[k] = np.array([float(r[cols[k]]) for r in rows], dtype=np.float64)

    ra_lg, dec_lg, v_lg = 333.53277784, 49.33111122, 299.0
    ca = cos_angle_deg(ra_lg, dec_lg, d["RA"], d["DEC"])
    beta_v = v_lg * ca / C_KMS
    zDF = np.sqrt((1.0 - beta_v) / (1.0 + beta_v)) - 1.0
    d["zLG"] = ((1.0 + d["zHEL"]) / (1.0 + zDF)) - 1.0

    npz = np.load(DATA_DIR / "PantheonPlus_STAT+SYS_ut32.npz")
    n = int(npz["n"][0])
    cov = np.zeros((n, n), dtype=np.float64)
    iu = np.triu_indices(n)
    cov[iu] = npz["ut"].astype(np.float64)
    cov = cov + cov.T - np.diag(np.diag(cov))
    return d, cov


def load_ztf_dr2():
    def read_csv_map(path, key_col="ztfname"):
        out = {}
        with open(path) as f:
            for row in csv.DictReader(f):
                out[row[key_col]] = row
        return out

    gh = read_csv_map(DATA_DIR / "ztfdr2/tables__globalhost_data.csv")
    lh = read_csv_map(DATA_DIR / "ztfdr2/tables__localhost_data.csv")

    keys = [
        "z", "z_err", "x0", "x0_err", "x1", "x1_err", "c", "c_err",
        "cov_x0_x1", "cov_x0_c", "cov_x1_c", "gmass", "gmass_err",
        "lmass", "lmass_err", "lgz", "lgz_err", "ddlr",
    ]
    buf = {k: [] for k in keys}
    with open(DATA_DIR / "ztfdr2/tables__snia_data.csv") as f:
        for r in csv.DictReader(f):
            if r.get("lccoverage_flag") != "1.0" or r.get("fitquality_flag") != "1.0":
                continue
            if r.get("sn_type") != "snia-cosmo":
                continue
            name = r["ztfname"]
            if name not in gh or name not in lh:
                continue
            g, l = gh[name], lh[name]
            if any(g[k] == "" for k in ("mass", "mass_err", "restframe_gz", "restframe_gz_err", "d_dlr")):
                continue
            if any(l[k] == "" for k in ("mass", "mass_err", "restframe_gz", "restframe_gz_err")):
                continue
            if any(r[k] == "" for k in ("x0", "x0_err", "x1", "x1_err", "c", "c_err", "cov_x0_x1", "cov_x0_c", "cov_x1_c", "redshift_err")):
                continue
            z = float(r["redshift"])
            if not (0.005 < z <= 0.06):
                continue
            x0 = float(r["x0"])
            if x0 <= 0:
                continue
            vals = [
                z, float(r["redshift_err"]), x0, float(r["x0_err"]),
                float(r["x1"]), float(r["x1_err"]), float(r["c"]), float(r["c_err"]),
                float(r["cov_x0_x1"]), float(r["cov_x0_c"]), float(r["cov_x1_c"]),
                float(g["mass"]), max(float(g["mass_err"]), 0.01),
                float(l["mass"]), max(float(l["mass_err"]), 0.01),
                float(l["restframe_gz"]), max(float(l["restframe_gz_err"]), 0.01),
                float(g["d_dlr"]),
            ]
            for k, v in zip(keys, vals):
                buf[k].append(v)

    d = {k: np.array(v, dtype=np.float64) for k, v in buf.items()}
    fac = -2.5 / (np.log(10.0) * d["x0"])
    d["mB"] = -2.5 * np.log10(d["x0"]) + 10.635
    d["mB_err"] = np.abs(fac) * d["x0_err"]
    d["cov_mB_x1"] = fac * d["cov_x0_x1"]
    d["cov_mB_c"] = fac * d["cov_x0_c"]
    d["mu_fid"] = mu_theory_w0wa(d["z"], d["z"], 0.315, -1.0, 0.0)
    sig_vpec = (5.0 / np.log(10.0)) * (250.0 / C_KMS) / d["z"]
    sig_z = (5.0 / np.log(10.0)) * d["z_err"] / d["z"]
    d["sig_vpec"] = np.hypot(sig_vpec, sig_z)
    return d


def load_son25_spline():
    zs, dages = [], []
    with open(DATA_DIR / "sah26/median_deltaage.csv") as f:
        for line in f:
            parts = line.strip().split(",")
            if len(parts) < 2:
                continue
            try:
                zs.append(float(parts[0])); dages.append(float(parts[1]))
            except ValueError:
                continue
    order = np.argsort(zs)
    return CubicSpline(np.array(zs)[order], np.array(dages)[order])


def cos_angle_deg(ra1, dec1, ra2, dec2):
    r1, d1 = np.deg2rad(ra1), np.deg2rad(dec1)
    r2, d2 = np.deg2rad(ra2), np.deg2rad(dec2)
    return np.cos(d1) * np.cos(d2) * np.cos(r1 - r2) + np.sin(d1) * np.sin(d2)


# ---------------------------------------------------------------------------
# PILLAR 1: Coeval / Age-Matched Cosmology, Model-Family Audit & Son+25 Comparison
# ---------------------------------------------------------------------------
class ExactSubsetSN:
    def __init__(self, zHD, zHEL, mu_obs, cov_sub):
        self.zHD = zHD
        self.zHEL = zHEL
        self.mu_obs = mu_obs
        self.N = len(zHD)
        self.cf = linalg.cho_factor(cov_sub, lower=True, check_finite=False)
        self.ones = np.ones(self.N)
        self.Ci_1 = linalg.cho_solve(self.cf, self.ones, check_finite=False)
        self.s11 = float(np.dot(self.ones, self.Ci_1))

    def chi2(self, Om, w0, wa):
        r = self.mu_obs - mu_theory_w0wa(self.zHD, self.zHEL, Om, w0, wa)
        Ci_r = linalg.cho_solve(self.cf, r, check_finite=False)
        Mhat = float(np.dot(self.ones, Ci_r)) / self.s11
        return float(np.dot(r - Mhat, Ci_r - Mhat * self.Ci_1))


def fit_joint_w0wa_laplace(sn_like):
    res_om = optimize.minimize_scalar(lambda om: sn_like.chi2(om, -1.0, 0.0), bounds=(0.05, 0.85), method="bounded")
    om_sn = float(res_om.x)
    h_o = 0.004
    c0 = float(res_om.fun)
    d2 = (sn_like.chi2(om_sn + h_o, -1.0, 0.0) - 2.0 * c0 + sn_like.chi2(om_sn - h_o, -1.0, 0.0)) / (h_o * h_o)
    sig_om_sn = float(np.sqrt(2.0 / max(d2, 1e-6)))

    def tot(p):
        Om, h, obh2, w0, wa = p
        if not (0.10 < Om < 0.65 and 0.50 < h < 0.90 and 0.018 < obh2 < 0.027 and -2.5 < w0 < 0.5 and -4.0 < wa < 2.0):
            return 1e12
        return sn_like.chi2(Om, w0, wa) + chi2_desi_planck(Om, h, obh2, w0, wa)

    x0 = np.array([0.315, 0.675, 0.02237, -0.80, -0.70])
    res = optimize.minimize(tot, x0, method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-5, "maxiter": 4000})
    res = optimize.minimize(tot, res.x, method="BFGS", options={"gtol": 1e-5})
    p = res.x
    f0 = float(res.fun)
    eps = np.array([5e-4, 5e-4, 2e-5, 2e-3, 5e-3])
    H = np.zeros((5, 5))
    for i in range(5):
        ei = np.zeros(5); ei[i] = eps[i]
        H[i, i] = (tot(p + ei) - 2.0 * f0 + tot(p - ei)) / (eps[i] ** 2)
        for j in range(i + 1, 5):
            ej = np.zeros(5); ej[j] = eps[j]
            H[i, j] = H[j, i] = (tot(p + ei + ej) - tot(p + ei - ej) - tot(p - ei + ej) + tot(p - ei - ej)) / (4.0 * eps[i] * eps[j])
    cov_p = 2.0 * linalg.inv(H)
    sig = np.sqrt(np.maximum(np.diag(cov_p), 1e-12))
    Om, w0, wa = float(p[0]), float(p[3]), float(p[4])
    q0 = 0.5 + 1.5 * (1.0 - Om) * w0
    dq = np.array([-1.5 * w0, 0.0, 0.0, 1.5 * (1.0 - Om), 0.0])
    sig_q0 = float(np.sqrt(max(float(dq @ cov_p @ dq), 1e-12)))
    return {
        "N": sn_like.N, "Om_sn": om_sn, "sig_Om_sn": sig_om_sn,
        "Om": Om, "sig_Om": float(sig[0]), "w0": w0, "sig_w0": float(sig[3]),
        "wa": wa, "sig_wa": float(sig[4]), "q0": q0, "sig_q0": sig_q0,
        "p_map": p, "cov_p": cov_p, "chi2_map": f0,
    }


def profile_joint_q0(sn_like, q0_target):
    """Profile chi2 of Joint SN + DESI DR2 BAO + Planck 2018 CMB at fixed q0_target in flat w0waCDM."""
    def tot(p):
        Om, h, obh2, wa = p
        if not (0.10 < Om < 0.65 and 0.50 < h < 0.90 and 0.018 < obh2 < 0.027 and -4.0 < wa < 2.0):
            return 1e12
        w0 = (2.0 * q0_target - 1.0) / (3.0 * (1.0 - Om))
        if not (-2.5 < w0 < 0.5):
            return 1e12
        return sn_like.chi2(Om, w0, wa) + chi2_desi_planck(Om, h, obh2, w0, wa)

    r = optimize.minimize(tot, [0.35, 0.65, 0.02237, -1.5], method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-5, "maxiter": 4000})
    r = optimize.minimize(tot, r.x, method="BFGS", options={"gtol": 1e-5})
    return float(r.fun)


def fit_joint_bao_only(sn_like):
    """Joint SN + DESI DR2 BAO (without CMB) in flat w0waCDM (wa in [-3, 2])."""
    def tot(p):
        Om, w0, wa = p
        if not (0.10 < Om < 0.65 and -2.5 < w0 < 0.5 and -3.0 <= wa <= 2.0):
            return 1e12
        return sn_like.chi2(Om, w0, wa) + chi2_desi_bao_only(Om, w0, wa)

    r = optimize.minimize(tot, [0.32, -0.80, -0.60], method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-5, "maxiter": 4000})
    Om, w0, wa = r.x
    q0 = 0.5 + 1.5 * (1.0 - Om) * w0

    def tot0(p):
        Om_, wa_ = p
        if not (0.10 < Om_ < 0.65 and -3.0 <= wa_ <= 2.0):
            return 1e12
        w0_ = -1.0 / (3.0 * (1.0 - Om_))
        if not (-2.5 < w0_ < 0.5):
            return 1e12
        return sn_like.chi2(Om_, w0_, wa_) + chi2_desi_bao_only(Om_, w0_, wa_)

    r0 = optimize.minimize(tot0, [0.36, -1.7], method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-5, "maxiter": 4000})
    return float(q0), max(0.0, float(r0.fun - r.fun))


def profile_sn_only_wcdm_q0(sn_like):
    def chi2_at_q0(q0):
        def f(Om):
            w = (2.0 * q0 - 1.0) / (3.0 * (1.0 - Om))
            if w < -3.0 or w > 0.5:
                return 1e12
            return sn_like.chi2(Om, w, 0.0)
        grid = np.linspace(0.05, 0.65, 13)
        vals = [f(o) for o in grid]
        o0 = grid[int(np.argmin(vals))]
        res = optimize.minimize_scalar(f, bounds=(max(0.05, o0 - 0.08), min(0.75, o0 + 0.08)), method="bounded", options={"xatol": 1e-3})
        return float(res.fun), float(res.x)

    qgrid = np.linspace(-0.70, 0.20, 19)
    cvals = [chi2_at_q0(q)[0] for q in qgrid]
    q0_init = qgrid[int(np.argmin(cvals))]
    res_b = optimize.minimize_scalar(lambda q: chi2_at_q0(q)[0], bounds=(q0_init - 0.08, q0_init + 0.08), method="bounded", options={"xatol": 1e-3})
    q_best = float(res_b.x)
    c_best, om_best = chi2_at_q0(q_best)
    c_zero, _ = chi2_at_q0(0.0)
    q_lo = optimize.brentq(lambda q: chi2_at_q0(q)[0] - (c_best + 1.0), -1.0, q_best, xtol=2e-3)
    q_hi = optimize.brentq(lambda q: chi2_at_q0(q)[0] - (c_best + 1.0), q_best, 0.5, xtol=2e-3)
    return q_best, q_lo - q_best, q_hi - q_best, c_zero - c_best, float(np.sqrt(max(0.0, c_zero - c_best))), om_best


def sn_only_model_family_q0_audit(sn_like):
    """
    Fast, globally accurate SN-only q0=0 / q0>=0 chi2 penalties across:
      1. Flat LCDM (w0=-1, wa=0; q0=0 <=> Om=2/3)
      2. Flat wCDM (wa=0, constant w)
      3. Flat w0waCDM with DESI prior wa in [-3, 2]
      4. Flat w0waCDM with unconstrained wa in [-25, 2]
    """
    r_l = optimize.minimize_scalar(lambda om: sn_like.chi2(om, -1.0, 0.0), bounds=(0.05, 0.85), method="bounded")
    dc_lcdm = max(0.0, sn_like.chi2(2.0 / 3.0, -1.0, 0.0) - float(r_l.fun))
    q_w, dq_lo, dq_hi, dc_wcdm, sig_wcdm, _ = profile_sn_only_wcdm_q0(sn_like)

    def solve_w0wa(wa_min):
        # 2D coarse scan for q0=0 (w0 = -1/(3*(1-Om))), refine top 3 via L-BFGS-B
        oms0 = np.linspace(0.10, 0.62, 7)
        was0 = np.linspace(wa_min, 1.0, 7) if wa_min > -5.0 else np.array([wa_min, -15.0, -8.0, -5.0, -3.0, -1.0, 0.5])
        cand0 = []
        for om in oms0:
            w0 = -1.0 / (3.0 * (1.0 - om))
            if not (-3.0 <= w0 <= 1.0):
                continue
            for wa in was0:
                cand0.append((sn_like.chi2(om, w0, wa), om, wa))
        cand0.sort(key=lambda t: t[0])
        bnds0 = [(0.05, 0.66), (wa_min, 2.0)]
        best0 = (1e12, None)
        for _, om, wa in cand0[:2]:
            r = optimize.minimize(lambda p: sn_like.chi2(p[0], -1.0 / (3.0 * (1.0 - p[0])), p[1]),
                                  [om, wa], method="L-BFGS-B", bounds=bnds0, options={"ftol": 1e-9, "gtol": 1e-4})
            if r.fun < best0[0]:
                best0 = (float(r.fun), r.x.copy())

        # 3D coarse scan for unconstrained minimum, refine top 2 + best0 seed via L-BFGS-B
        candf = []
        for om in (0.20, 0.35, 0.48):
            for w0 in (-1.1, -0.7, -0.3, 0.2):
                for wa in (was0[0], was0[len(was0) // 2], -1.0, 0.5):
                    candf.append((sn_like.chi2(om, w0, wa), om, w0, wa))
        candf.sort(key=lambda t: t[0])
        om0, wa0 = best0[1]
        w00 = -1.0 / (3.0 * (1.0 - om0))
        seeds = [(om, w0, wa) for _, om, w0, wa in candf[:2]] + [(om0, w00, wa0)]
        bndsf = [(0.05, 0.85), (-3.0, 1.0), (wa_min, 2.0)]
        bestf = (1e12, None)
        for s in seeds:
            r = optimize.minimize(lambda p: sn_like.chi2(p[0], p[1], p[2]), s, method="L-BFGS-B", bounds=bndsf, options={"ftol": 1e-9, "gtol": 1e-4})
            if r.fun < bestf[0]:
                bestf = (float(r.fun), r.x.copy())
        Omf, w0f, waf = bestf[1]
        qf = 0.5 + 1.5 * (1.0 - Omf) * w0f
        dc_eq0 = max(0.0, best0[0] - bestf[0])
        dc_ge0 = 0.0 if qf >= 0.0 else dc_eq0
        return dc_eq0, dc_ge0, float(qf), bestf[1], best0[1]

    dc3_eq0, dc3_ge0, qf3, _, x0_3 = solve_w0wa(-3.0)
    dcf_eq0, dcf_ge0, qff, _, x0_f = solve_w0wa(-25.0)
    return {
        "dc_lcdm": dc_lcdm, "q_wcdm": q_w, "dq_lo": dq_lo, "dq_hi": dq_hi,
        "dc_wcdm": dc_wcdm, "sig_wcdm": sig_wcdm,
        "dc_wa3_eq0": dc3_eq0, "dc_wa3_ge0": dc3_ge0, "qf3": qf3,
        "dc_waf_eq0": dcf_eq0, "dc_waf_ge0": dcf_ge0, "qff": qff,
    }


def importance_sample_joint(sn_like, lap, n_draws=2000, seed=3186):
    """Exact non-Gaussian Student-t(df=6) importance sampling around Laplace MAP."""
    rng = np.random.default_rng(seed)
    df = 6.0
    p_map = lap["p_map"]
    C = 1.35 * lap["cov_p"]
    L = linalg.cholesky(C, lower=True)
    logdet_C = 2.0 * np.sum(np.log(np.diag(L)))
    z_g = rng.standard_normal((n_draws, 5))
    u_chi = rng.chisquare(df, size=n_draws)
    draws = p_map[None, :] + (z_g @ L.T) * np.sqrt(df / u_chi)[:, None]
    quad_prop = np.sum(z_g ** 2, axis=1) * (df / u_chi)
    log_q = -0.5 * (df + 5.0) * np.log(1.0 + quad_prop / df) - 0.5 * logdet_C

    log_w = np.full(n_draws, -np.inf)
    for k in range(n_draws):
        Om, h, obh2, w0, wa = draws[k]
        if not (0.10 < Om < 0.65 and 0.50 < h < 0.90 and 0.018 < obh2 < 0.027 and -2.5 < w0 < 0.5 and -4.0 < wa < 2.0):
            continue
        c2 = sn_like.chi2(Om, w0, wa) + chi2_desi_planck(Om, h, obh2, w0, wa)
        log_w[k] = -0.5 * c2 - log_q[k]
    m_max = np.max(log_w)
    w = np.exp(log_w - m_max)
    w /= np.sum(w)
    ess = float(1.0 / np.sum(w ** 2))
    q0_s = 0.5 + 1.5 * (1.0 - draws[:, 0]) * draws[:, 3]
    w0_mean = float(np.sum(w * draws[:, 3]))
    q0_mean = float(np.sum(w * q0_s))
    q0_sd = float(np.sqrt(np.sum(w * (q0_s - q0_mean) ** 2)))
    p_pos = float(np.sum(w[q0_s > 0.0]))
    return {"ess": ess, "w0": w0_mean, "q0": q0_mean, "sig_q0": q0_sd, "P_q0_pos": p_pos}


def fit_raw_tripp_subset(zHD, zHEL, mB, x1, c, cov_sub):
    """Joint raw Tripp (M0, alpha, beta) + flat LCDM/w0waCDM using fixed cov_sub."""
    cf = linalg.cho_factor(cov_sub, lower=True, check_finite=False)
    U = np.column_stack([np.ones(len(zHD)), -x1, c])
    Ci_U = linalg.cho_solve(cf, U, check_finite=False)
    Ut_Ci_U = U.T @ Ci_U

    def sn_chi2_raw(Om, w0, wa):
        y = mB - mu_theory_w0wa(zHD, zHEL, Om, w0, wa)
        Ci_y = linalg.cho_solve(cf, y, check_finite=False)
        th = linalg.solve(Ut_Ci_U, U.T @ Ci_y, assume_a="pos")
        r = y - U @ th
        return float(np.dot(r, Ci_y - Ci_U @ th)), th

    res_om = optimize.minimize_scalar(lambda om: sn_chi2_raw(om, -1.0, 0.0)[0], bounds=(0.05, 0.85), method="bounded")
    om_sn = float(res_om.x)
    _, th_om = sn_chi2_raw(om_sn, -1.0, 0.0)
    h_o = 0.004
    d2 = (sn_chi2_raw(om_sn + h_o, -1.0, 0.0)[0] - 2.0 * float(res_om.fun) + sn_chi2_raw(om_sn - h_o, -1.0, 0.0)[0]) / (h_o * h_o)
    sig_om = float(np.sqrt(2.0 / max(d2, 1e-6)))

    def tot(p):
        Om, h, obh2, w0, wa = p
        if not (0.10 < Om < 0.65 and 0.50 < h < 0.90 and 0.018 < obh2 < 0.027 and -2.5 < w0 < 0.5 and -4.0 < wa < 2.0):
            return 1e12
        return sn_chi2_raw(Om, w0, wa)[0] + chi2_desi_planck(Om, h, obh2, w0, wa)

    res = optimize.minimize(tot, [0.32, 0.675, 0.02237, -0.75, -0.80], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-4, "maxiter": 3000})
    p = res.x
    q0 = 0.5 + 1.5 * (1.0 - p[0]) * p[3]
    return {"Om_sn": om_sn, "sig_Om_sn": sig_om, "alpha": float(th_om[1]), "beta": float(th_om[2]), "w0": float(p[3]), "wa": float(p[4]), "q0": float(q0)}


# ---------------------------------------------------------------------------
# PILLAR 2: Simultaneous Non-Linear Standardization (ZTF DR2, DES-Dovekie, Pantheon+)
# ---------------------------------------------------------------------------
def fit_ztf_simultaneous(d, mask=None, broken_alpha=False, split_beta_mass=False,
                         tracers=("lgz",), x1_cut=-0.48):
    sel = np.ones(len(d["z"]), dtype=bool) if mask is None else mask
    mB = d["mB"][sel]; mBe = d["mB_err"][sel]
    x1 = d["x1"][sel]; x1e = d["x1_err"][sel]
    c = d["c"][sel]; ce = d["c_err"][sel]
    cm1 = d["cov_mB_x1"][sel]; cmc = d["cov_mB_c"][sel]; c1c = d["cov_x1_c"][sel]
    mu_fid = d["mu_fid"][sel]; svp = d["sig_vpec"][sel]
    N = len(mB)

    env_p = {}
    for tr in tracers:
        if tr == "gmass":
            env_p[tr] = 0.5 * (1.0 + special.erf((d["gmass"][sel] - 10.0) / (np.sqrt(2.0) * d["gmass_err"][sel])))
        elif tr == "lmass":
            env_p[tr] = 0.5 * (1.0 + special.erf((d["lmass"][sel] - 9.0) / (np.sqrt(2.0) * np.maximum(d["lmass_err"][sel], 0.05))))
        elif tr == "lgz":
            env_p[tr] = 0.5 * (1.0 + special.erf((d["lgz"][sel] - 1.0) / (np.sqrt(2.0) * d["lgz_err"][sel])))
    p_hi_m = 0.5 * (1.0 + special.erf((d["gmass"][sel] - 10.0) / (np.sqrt(2.0) * d["gmass_err"][sel])))

    names = ["M0"]
    p0 = [-19.05]
    if broken_alpha:
        names += ["a_lo", "a_hi"]; p0 += [0.22, 0.10]
    else:
        names += ["alpha"]; p0 += [0.16]
    if split_beta_mass:
        names += ["b_LM", "b_HM"]; p0 += [3.05, 3.00]
    else:
        names += ["beta"]; p0 += [3.00]
    for tr in tracers:
        names.append(f"g_{tr}"); p0.append(0.10)
    names.append("log_sint"); p0.append(np.log(0.14))
    p0 = np.array(p0, dtype=np.float64)

    x1_lo = np.minimum(x1 - x1_cut, 0.0)
    x1_hi = np.maximum(x1 - x1_cut, 0.0)

    def m2ll(p):
        idx = 0
        M0 = p[idx]; idx += 1
        if broken_alpha:
            a_lo, a_hi = p[idx], p[idx + 1]; idx += 2
            a_i = np.where(x1 < x1_cut, a_lo, a_hi)
            sterm = a_lo * x1_lo + a_hi * x1_hi
        else:
            a = p[idx]; idx += 1
            a_i = np.full(N, a)
            sterm = a * x1
        if split_beta_mass:
            b_lm, b_hm = p[idx], p[idx + 1]; idx += 2
            b_i = b_lm * (1.0 - p_hi_m) + b_hm * p_hi_m
        else:
            b = p[idx]; idx += 1
            b_i = np.full(N, b)
        step = np.zeros(N)
        for tr in tracers:
            g = p[idx]; idx += 1
            step += g * (env_p[tr] - 0.5)
        sint = np.exp(p[idx])
        if sint > 1.0 or sint < 1e-4:
            return 1e12
        mu_obs = mB + sterm - b_i * c - M0 + step
        res = mu_obs - mu_fid
        var = (
            mBe ** 2 + (a_i * x1e) ** 2 + (b_i * ce) ** 2
            + 2.0 * a_i * cm1 - 2.0 * b_i * cmc - 2.0 * a_i * b_i * c1c
            + svp ** 2 + sint ** 2
        )
        if np.any(var <= 1e-8):
            return 1e12
        return float(np.sum(np.log(var) + (res ** 2) / var))

    res = optimize.minimize(m2ll, p0, method="BFGS", options={"gtol": 1e-6})
    p = res.x
    f0 = float(res.fun)
    k = len(p)
    eps = 1e-4
    H = np.zeros((k, k))
    for i in range(k):
        ei = np.zeros(k); ei[i] = eps
        H[i, i] = (m2ll(p + ei) - 2.0 * f0 + m2ll(p - ei)) / (eps * eps)
        for j in range(i + 1, k):
            ej = np.zeros(k); ej[j] = eps
            H[i, j] = H[j, i] = (m2ll(p + ei + ej) - m2ll(p + ei - ej) - m2ll(p - ei + ej) + m2ll(p - ei - ej)) / (4.0 * eps * eps)
    cov_p = 2.0 * linalg.pinv(H)
    se = np.sqrt(np.maximum(np.diag(cov_p), 1e-12))
    val = {n: float(p[i]) for i, n in enumerate(names)}
    err = {n: float(se[i]) for i, n in enumerate(names)}
    out = {"N": N, "m2ll": f0, "val": val, "err": err, "cov": cov_p, "names": names, "sig_int": float(np.exp(val["log_sint"]))}
    if broken_alpha:
        i0, i1 = names.index("a_lo"), names.index("a_hi")
        da = p[i1] - p[i0]
        se_da = float(np.sqrt(max(cov_p[i0, i0] + cov_p[i1, i1] - 2.0 * cov_p[i0, i1], 1e-12)))
        out["da"] = float(da); out["se_da"] = se_da
    return out


def fit_raw_salt_eiv_psd(zHD, zHEL, mB, mBerr, x1, x1err, c, cerr, cov_x1_c, cov_x1_x0, cov_c_x0, x0,
                         hm_flag, ssfr_flag=None, broken_alpha=False, split_beta=False, x1_cut=-0.5):
    N = len(zHD)
    fac = -2.5 / (np.log(10.0) * x0)
    cm1 = fac * cov_x1_x0
    cmc = fac * cov_c_x0
    C3 = np.zeros((N, 3, 3), dtype=np.float64)
    C3[:, 0, 0] = mBerr ** 2; C3[:, 1, 1] = x1err ** 2; C3[:, 2, 2] = cerr ** 2
    C3[:, 0, 1] = C3[:, 1, 0] = cm1
    C3[:, 0, 2] = C3[:, 2, 0] = cmc
    C3[:, 1, 2] = C3[:, 2, 1] = cov_x1_c
    n_repaired = 0
    for i in range(N):
        w, v = linalg.eigh(C3[i])
        if w[0] < 1e-10:
            n_repaired += 1
            w = np.maximum(w, 1e-10)
            C3[i] = (v * w) @ v.T

    v_len = (0.055 * zHD) ** 2 + ((5.0 / np.log(10.0)) * (250.0 / C_KMS) / np.maximum(zHD, 0.005)) ** 2
    x1_lo = np.minimum(x1 - x1_cut, 0.0)
    x1_hi = np.maximum(x1 - x1_cut, 0.0)
    hm_c = hm_flag.astype(np.float64) - 0.5
    sf_c = (ssfr_flag.astype(np.float64) - 0.5) if ssfr_flag is not None else None

    names = ["Om", "M0"]
    p0 = [0.35, -19.30]
    if broken_alpha:
        names += ["a_lo", "a_hi"]; p0 += [0.15, 0.13]
    else:
        names += ["alpha"]; p0 += [0.14]
    if split_beta:
        names += ["b_LM", "b_HM"]; p0 += [2.80, 2.30]
    else:
        names += ["beta"]; p0 += [2.50]
    names.append("gM"); p0.append(0.05)
    if sf_c is not None:
        names.append("gSF"); p0.append(0.04)
    names.append("log_sint"); p0.append(np.log(0.11))
    p0 = np.array(p0, dtype=np.float64)

    def m2ll(p):
        Om, M0 = p[0], p[1]
        if not (0.05 < Om < 0.85):
            return 1e12
        idx = 2
        if broken_alpha:
            a_lo, a_hi = p[idx], p[idx + 1]; idx += 2
            a_i = np.where(x1 < x1_cut, a_lo, a_hi)
            st = a_lo * x1_lo + a_hi * x1_hi
        else:
            a = p[idx]; idx += 1
            a_i = np.full(N, a)
            st = a * x1
        if split_beta:
            b_lm, b_hm = p[idx], p[idx + 1]; idx += 2
            b_i = np.where(hm_flag, b_hm, b_lm)
        else:
            b = p[idx]; idx += 1
            b_i = np.full(N, b)
        gM = p[idx]; idx += 1
        step = gM * hm_c
        if sf_c is not None:
            gSF = p[idx]; idx += 1
            step = step - gSF * sf_c
        sint = np.exp(p[idx])
        if sint < 1e-4 or sint > 1.0:
            return 1e12
        mu_obs = mB + st - b_i * c - M0 + step
        res = mu_obs - mu_theory_w0wa(zHD, zHEL, Om, -1.0, 0.0)
        v_meas = (
            C3[:, 0, 0] + a_i ** 2 * C3[:, 1, 1] + b_i ** 2 * C3[:, 2, 2]
            + 2.0 * a_i * C3[:, 0, 1] - 2.0 * b_i * C3[:, 0, 2] - 2.0 * a_i * b_i * C3[:, 1, 2]
        )
        var = v_meas + v_len + sint ** 2
        return float(np.sum(np.log(var) + (res ** 2) / var))

    res = optimize.minimize(m2ll, p0, method="BFGS", options={"gtol": 1e-6})
    p = res.x
    f0 = float(res.fun)
    k = len(p)
    eps = 1e-4
    H = np.zeros((k, k))
    for i in range(k):
        ei = np.zeros(k); ei[i] = eps
        H[i, i] = (m2ll(p + ei) - 2.0 * f0 + m2ll(p - ei)) / (eps * eps)
        for j in range(i + 1, k):
            ej = np.zeros(k); ej[j] = eps
            H[i, j] = H[j, i] = (m2ll(p + ei + ej) - m2ll(p + ei - ej) - m2ll(p - ei + ej) + m2ll(p - ei - ej)) / (4.0 * eps * eps)
    cov_p = 2.0 * linalg.pinv(H)
    se = np.sqrt(np.maximum(np.diag(cov_p), 1e-12))
    val = {n: float(p[i]) for i, n in enumerate(names)}
    err = {n: float(se[i]) for i, n in enumerate(names)}
    out = {"N": N, "m2ll": f0, "val": val, "err": err, "sint": float(np.exp(val["log_sint"])), "n_repaired": n_repaired}
    if broken_alpha:
        i0, i1 = names.index("a_lo"), names.index("a_hi")
        out["da"] = float(p[i1] - p[i0])
        out["se_da"] = float(np.sqrt(max(cov_p[i0, i0] + cov_p[i1, i1] - 2.0 * cov_p[i0, i1], 1e-12)))
    if split_beta:
        i0, i1 = names.index("b_LM"), names.index("b_HM")
        out["db"] = float(p[i1] - p[i0])
        out["se_db"] = float(np.sqrt(max(cov_p[i0, i0] + cov_p[i1, i1] - 2.0 * cov_p[i0, i1], 1e-12)))
    return out


def fit_bbc_nonlinear_joint(zHD, zHEL, mu_bbc, x1, c, hm_flag, cov_sub, ssfr_flag=None,
                            broken_alpha=False, split_beta=False, lowx1q_flag=None, x1_cut=-0.5):
    N = len(zHD)
    cf = linalg.cho_factor(cov_sub, lower=True, check_finite=False)
    cols = [np.ones(N)]
    names = ["dM0"]
    if broken_alpha:
        cols.append(-np.minimum(x1 - x1_cut, 0.0)); names.append("da_lo")
        cols.append(-np.maximum(x1 - x1_cut, 0.0)); names.append("da_hi")
    else:
        cols.append(-x1); names.append("da")
    if split_beta:
        cols.append(np.where(hm_flag, 0.0, c)); names.append("db_LM")
        cols.append(np.where(hm_flag, c, 0.0)); names.append("db_HM")
    else:
        cols.append(c); names.append("db")
    cols.append(-(hm_flag.astype(np.float64) - 0.5)); names.append("gM")
    if ssfr_flag is not None:
        cols.append(ssfr_flag.astype(np.float64) - 0.5); names.append("gSF")
    if lowx1q_flag is not None:
        cols.append(lowx1q_flag.astype(np.float64)); names.append("glQ")

    U = np.column_stack(cols)
    Ci_U = linalg.cho_solve(cf, U, check_finite=False)
    Ut_Ci_U = U.T @ Ci_U
    cov_th = linalg.inv(Ut_Ci_U)

    def sn_chi2_marg(Om, w0, wa):
        y = mu_bbc - mu_theory_w0wa(zHD, zHEL, Om, w0, wa)
        Ci_y = linalg.cho_solve(cf, y, check_finite=False)
        th = linalg.solve(Ut_Ci_U, U.T @ Ci_y, assume_a="pos")
        r = y - U @ th
        return float(np.dot(r, Ci_y - Ci_U @ th)), th

    res_om = optimize.minimize_scalar(lambda om: sn_chi2_marg(om, -1.0, 0.0)[0], bounds=(0.05, 0.85), method="bounded")
    chi2_sn, th_sn = sn_chi2_marg(float(res_om.x), -1.0, 0.0)

    def tot(p):
        Om, h, obh2, w0, wa = p
        if not (0.10 < Om < 0.65 and 0.50 < h < 0.90 and 0.018 < obh2 < 0.027 and -2.5 < w0 < 0.5 and -4.0 < wa < 2.0):
            return 1e12
        return sn_chi2_marg(Om, w0, wa)[0] + chi2_desi_planck(Om, h, obh2, w0, wa)

    res = optimize.minimize(tot, [0.315, 0.675, 0.02237, -0.82, -0.63], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-4, "maxiter": 3000})
    p = res.x
    q0 = 0.5 + 1.5 * (1.0 - p[0]) * p[3]
    se_th = np.sqrt(np.diag(cov_th))
    out = {
        "chi2_sn": float(chi2_sn), "Om_sn": float(res_om.x),
        "w0": float(p[3]), "wa": float(p[4]), "q0": float(q0),
        "th": {n: float(th_sn[i]) for i, n in enumerate(names)},
        "se": {n: float(se_th[i]) for i, n in enumerate(names)},
    }
    if broken_alpha:
        i0, i1 = names.index("da_lo"), names.index("da_hi")
        out["da_diff"] = float(th_sn[i1] - th_sn[i0])
        out["se_da_diff"] = float(np.sqrt(cov_th[i0, i0] + cov_th[i1, i1] - 2.0 * cov_th[i0, i1]))
    return out


# ---------------------------------------------------------------------------
# PILLAR 3: Forensic Audit of Sah, Rameez & Sarkar (2026, arXiv:2606.09650)
# ---------------------------------------------------------------------------
CMB_DIP_RA, CMB_DIP_DEC = 168.0, -7.0
LG_DIP_RA, LG_DIP_DEC = 162.95389715, -25.96734154


def dL_taylor3(z_use, z_hel, q0, j0):
    return (C_KMS / H0_FID) * z_use * (
        1.0 + 0.5 * (1.0 - q0) * z_use - (1.0 / 6.0) * (1.0 - q0 - 3.0 * q0 ** 2 + j0) * z_use ** 2
    ) * (1.0 + z_hel) / (1.0 + z_use)


def dL_y3(z_use, z_hel, q0, j0):
    y = z_use / (1.0 + z_use)
    return (C_KMS / H0_FID) * y * (
        1.0 + 0.5 * (3.0 - q0) * y + (1.0 / 6.0) * (11.0 - 5.0 * q0 + 3.0 * q0 ** 2 - j0) * y ** 2
    ) * (1.0 + z_hel) / (1.0 + z_use)


def dL_flat_lcdm(z_use, z_hel, Om):
    return (C_KMS / H0_FID) * (1.0 + z_hel) * dM_dimless(z_use, Om, -1.0, 0.0, Or=0.0)


def mu_from_dL(dL):
    return 5.0 * np.log10(np.maximum(dL, 1e-30)) + 25.0


def fit_c1_spectral(pp, cov_pp, frame="zHD", revb=True, age_corr=None, model="taylor3", with_dipole=True):
    mb = pp["m_b_corr"].copy()
    if revb:
        mb = mb + pp["biasCor_m_b"]
    if age_corr is not None:
        mb = mb - age_corr
    sel = (pp["zHEL"] > 0.00937) & (pp["zHEL"] < 0.8)
    z_use = pp[frame][sel]; z_hel = pp["zHEL"][sel]; y = mb[sel]
    ra = pp["RA"][sel]; dec = pp["DEC"][sel]
    N = len(y)
    C0 = cov_pp[np.ix_(sel, sel)]
    lam, Q = linalg.eigh(C0)
    lam = np.maximum(lam, 1e-12)
    q1 = Q.T @ np.ones(N)
    qy = Q.T @ y
    cos_a = cos_angle_deg(LG_DIP_RA, LG_DIP_DEC, ra, dec) if frame == "zLG" else cos_angle_deg(CMB_DIP_RA, CMB_DIP_DEC, ra, dec)
    S_min = float(z_use[np.argsort(z_hel)[0]])

    def m2ll(p):
        s_int = np.exp(p[0])
        if s_int > 0.5:
            return 1e12
        inv_l = 1.0 / (lam + s_int * s_int)
        if with_dipole:
            qm, j0, qd, S = p[1], p[2], p[3], p[4]
            if S < S_min or S > 0.5:
                return 1e12
            q = qm + qd * cos_a * np.exp(-z_use / S)
            dL = dL_taylor3(z_use, z_hel, q, j0)
        elif model == "lcdm":
            qm = p[1]; Om = 2.0 * (qm + 1.0) / 3.0
            if not (0.01 < Om < 1.5):
                return 1e12
            dL = dL_flat_lcdm(z_use, z_hel, Om)
        else:
            qm, j0 = p[1], p[2]
            dL = dL_taylor3(z_use, z_hel, qm, j0) if model == "taylor3" else dL_y3(z_use, z_hel, qm, j0)
        if np.any(dL <= 1e-12):
            return 1e12
        r = qy - Q.T @ mu_from_dL(dL)
        s11 = float(np.sum(q1 * q1 * inv_l))
        Mhat = float(np.sum(q1 * r * inv_l)) / s11
        r_m = r - Mhat * q1
        return float(np.sum(np.log(lam + s_int * s_int)) + np.sum(r_m * r_m * inv_l))

    if with_dipole:
        qd0 = -36.0 if frame == "zLG" else (-6.0 if frame == "zHEL" else (21.0 if frame == "zCMB" else 13.0))
        p0 = [np.log(0.05), -0.35, 0.4, qd0, max(0.015, S_min + 0.002)]
    elif model == "lcdm":
        p0 = [np.log(0.05), -0.45]
    else:
        p0 = [np.log(0.05), -0.45, 0.8]
    res = optimize.minimize(m2ll, p0, method="Nelder-Mead", options={"xatol": 1e-5, "fatol": 1e-5, "maxiter": 6000})
    p = res.x
    out = {"N": N, "m2ll": float(res.fun), "qm": float(p[1])}
    if with_dipole:
        out.update({"j0": float(p[2]), "qd": float(p[3]), "S": float(p[4])})
    elif model == "lcdm":
        out["Om"] = float(2.0 * (p[1] + 1.0) / 3.0)
    else:
        out["j0"] = float(p[2])
    return out


def prepare_c2_sub_blocks(decomp, sel):
    sel = np.asarray(sel, dtype=np.int64)
    N = len(sel)
    old_to_new = np.full(decomp["U_sys"].shape[0] // 3, -1, dtype=np.int64)
    old_to_new[sel] = np.arange(N, dtype=np.int64)
    tempind = (3 * sel[:, None] + np.arange(3)).ravel()
    U_sub = np.ascontiguousarray(decomp["U_sys"][tempind, :])

    by_mult = {}
    block_rows = decomp["block_rows"]
    block_offsets = decomp["block_offsets"]
    block_data = decomp["block_data"]
    pos_d = 0
    for g in range(len(block_offsets) - 1):
        ks = block_rows[block_offsets[g]:block_offsets[g + 1]]
        m0 = 3 * len(ks)
        blk = block_data[pos_d:pos_d + m0 * m0].reshape(m0, m0)
        pos_d += m0 * m0
        local_keep = [j for j, k in enumerate(ks) if old_to_new[k] >= 0]
        if not local_keep:
            continue
        new_ks = np.array([old_to_new[ks[j]] for j in local_keep], dtype=np.int64)
        loc_idx = (3 * np.array(local_keep)[:, None] + np.arange(3)).ravel()
        sub_blk = blk[np.ix_(loc_idx, loc_idx)]
        by_mult.setdefault(len(new_ks), []).append((new_ks, sub_blk))

    batches = []
    for mult, items in sorted(by_mult.items()):
        B = len(items)
        idx_3m = np.empty((B, 3 * mult), dtype=np.int64)
        D0 = np.empty((B, 3 * mult, 3 * mult), dtype=np.float64)
        for b, (nks, sb) in enumerate(items):
            idx_3m[b] = (3 * nks[:, None] + np.arange(3)).ravel()
            D0[b] = sb
        batches.append((mult, idx_3m, D0))
    return U_sub, batches


def woodbury_eval(U_sub, batches, sM, A, sX, B, sC, y, U_mean):
    M, r = U_sub.shape
    k_mean = U_mean.shape[1]
    blk3 = np.array([
        [sM * sM + (sX * sX) * A * A + (sC * sC) * B * B, -(sX * sX) * A, (sC * sC) * B],
        [-(sX * sX) * A, sX * sX, 0.0],
        [(sC * sC) * B, 0.0, sC * sC],
    ], dtype=np.float64)
    RHS = np.empty((M, r + k_mean + 1), dtype=np.float64)
    RHS[:, :r] = U_sub; RHS[:, r:r + k_mean] = U_mean; RHS[:, -1] = y
    Dinv_RHS = np.empty_like(RHS)
    logdet_D = 0.0
    S_Dinv = np.zeros((3, 3), dtype=np.float64)

    for mult, idx_3m, D0 in batches:
        Db = D0.copy()
        for t in range(mult):
            s = 3 * t
            Db[:, s:s + 3, s:s + 3] += blk3
        L = np.linalg.cholesky(Db)
        logdet_D += 2.0 * float(np.sum(np.log(np.diagonal(L, axis1=1, axis2=2))))
        Db_inv = np.linalg.inv(Db)
        Dinv_RHS[idx_3m] = Db_inv @ RHS[idx_3m]
        for t in range(mult):
            s = 3 * t
            S_Dinv += np.sum(Db_inv[:, s:s + 3, s:s + 3], axis=0)

    Di_U = Dinv_RHS[:, :r]; Di_Um = Dinv_RHS[:, r:r + k_mean]; Di_y = Dinv_RHS[:, -1]
    K = np.eye(r, dtype=np.float64) + U_sub.T @ Di_U
    cf_K = linalg.cho_factor(K, lower=True, check_finite=False)
    logdet = logdet_D + 2.0 * float(np.sum(np.log(np.diag(cf_K[0]))))
    Ci_Um = Di_Um - Di_U @ linalg.cho_solve(cf_K, U_sub.T @ Di_Um, check_finite=False)
    Ci_y = Di_y - Di_U @ linalg.cho_solve(cf_K, U_sub.T @ Di_y, check_finite=False)
    Wt = linalg.solve_triangular(cf_K[0], Di_U.T, lower=True, check_finite=False).reshape(r, M // 3, 3)
    S_P = S_Dinv - np.einsum("ria,rib->ab", Wt, Wt)
    return logdet, Ci_y, Ci_Um, S_P


def fit_c2_woodbury(pp, decomp, idx_lane, frame="zHD", bias_mode="revb_bug", age_corr=None,
                    model="taylor3", with_dipole=True, z_evol_xc=False, host_mass_step=False,
                    fixed_qm=None, init_p=None, verify_grad=False):
    mB_all = pp["mB"].copy()
    if bias_mode == "revb_bug":
        mB_all = mB_all + pp["biasCor_m_b"]
    elif bias_mode == "bbc":
        mB_all = mB_all - pp["biasCor_m_b"]
    if age_corr is not None:
        mB_all = mB_all - age_corr

    z_hel_l = pp["zHEL"][idx_lane]
    sel = np.where((z_hel_l > 0.00937) & (z_hel_l < 0.8))[0]
    N = len(sel)
    U_sub, batches = prepare_c2_sub_blocks(decomp, sel)
    z_use = pp[frame][idx_lane][sel]
    z_hel = z_hel_l[sel]
    hm = (pp["HOST_LOGMASS"][idx_lane][sel] >= 10.0).astype(np.float64) - 0.5
    ra = pp["RA"][idx_lane][sel]; dec = pp["DEC"][idx_lane][sel]
    cos_a = cos_angle_deg(LG_DIP_RA, LG_DIP_DEC, ra, dec) if frame == "zLG" else cos_angle_deg(CMB_DIP_RA, CMB_DIP_DEC, ra, dec)

    Z_vec = np.empty(3 * N, dtype=np.float64)
    Z_vec[0::3] = mB_all[idx_lane][sel]; Z_vec[1::3] = pp["x1"][idx_lane][sel]; Z_vec[2::3] = pp["c"][idx_lane][sel]
    em = np.zeros(3 * N); em[0::3] = 1.0
    ex = np.zeros(3 * N); ex[1::3] = 1.0
    ec = np.zeros(3 * N); ec[2::3] = 1.0

    def build_U(A, B):
        cols = [em, ex, ec]
        if z_evol_xc:
            ux = np.zeros(3 * N); ux[0::3] = -A * z_use; ux[1::3] = z_use
            uc = np.zeros(3 * N); uc[0::3] = B * z_use; uc[2::3] = z_use
            cols.extend([ux, uc])
        if host_mass_step:
            uh = np.zeros(3 * N); uh[0::3] = hm
            cols.append(uh)
        return np.column_stack(cols)

    def mu_and_dmu(cp):
        if with_dipole:
            qm = fixed_qm if fixed_qm is not None else cp[0]
            j0, qd, S = (cp[0], cp[1], cp[2]) if fixed_qm is not None else (cp[1], cp[2], cp[3])
            full_cp = np.array([qm, j0, qd, S], dtype=np.float64)
            free_idx = [1, 2, 3] if fixed_qm is not None else [0, 1, 2, 3]
            q = qm + qd * cos_a * np.exp(-z_use / S)
            dL = dL_taylor3(z_use, z_hel, q, j0)
            if np.any(dL <= 1e-12):
                return None, None
            mu = mu_from_dL(dL)
            eps = np.array([1e-6, 1e-6, 1e-4, 1e-6])
            dmu = np.empty((len(free_idx), N))
            for r_i, k in enumerate(free_idx):
                pp_ = full_cp.copy(); pp_[k] += eps[k]
                pm_ = full_cp.copy(); pm_[k] -= eps[k]
                qp = pp_[0] + pp_[2] * cos_a * np.exp(-z_use / pp_[3])
                qmv = pm_[0] + pm_[2] * cos_a * np.exp(-z_use / pm_[3])
                dmu[r_i] = (mu_from_dL(dL_taylor3(z_use, z_hel, qp, pp_[1])) - mu_from_dL(dL_taylor3(z_use, z_hel, qmv, pm_[1]))) / (2.0 * eps[k])
            return mu, dmu
        elif model == "lcdm":
            qm = fixed_qm if fixed_qm is not None else cp[0]
            Om = 2.0 * (qm + 1.0) / 3.0
            if not (0.01 < Om < 1.5):
                return None, None
            mu = mu_from_dL(dL_flat_lcdm(z_use, z_hel, Om))
            if fixed_qm is not None:
                return mu, np.zeros((0, N))
            e = 1e-6
            dmu = ((mu_from_dL(dL_flat_lcdm(z_use, z_hel, 2.0 * (qm + e + 1.0) / 3.0))
                    - mu_from_dL(dL_flat_lcdm(z_use, z_hel, 2.0 * (qm - e + 1.0) / 3.0))) / (2.0 * e))[None, :]
            return mu, dmu
        else:
            f = dL_taylor3 if model == "taylor3" else dL_y3
            qm = fixed_qm if fixed_qm is not None else cp[0]
            j0 = cp[0] if fixed_qm is not None else cp[1]
            dL = f(z_use, z_hel, qm, j0)
            if np.any(dL <= 1e-12):
                return None, None
            mu = mu_from_dL(dL)
            e = 1e-6
            if fixed_qm is not None:
                dmu = ((mu_from_dL(f(z_use, z_hel, qm, j0 + e)) - mu_from_dL(f(z_use, z_hel, qm, j0 - e))) / (2.0 * e))[None, :]
            else:
                dmu = np.vstack([
                    (mu_from_dL(f(z_use, z_hel, qm + e, j0)) - mu_from_dL(f(z_use, z_hel, qm - e, j0))) / (2.0 * e),
                    (mu_from_dL(f(z_use, z_hel, qm, j0 + e)) - mu_from_dL(f(z_use, z_hel, qm, j0 - e))) / (2.0 * e),
                ])
            return mu, dmu

    B0 = 3.18 if bias_mode == "revb_bug" else (3.85 if bias_mode == "raw" else 4.40)
    sM0 = 0.156 if bias_mode == "revb_bug" else (0.121 if bias_mode == "raw" else 0.100)
    qd0 = -61.0 if frame == "zLG" else (-31.5 if frame == "zHEL" else (21.1 if frame == "zCMB" else 11.4))
    S_min = float(z_use[0])

    if with_dipole:
        if fixed_qm is None:
            p0 = np.array([sM0, 0.16, 0.96, B0, 0.056, -0.15, 0.2, qd0, max(0.0105, S_min + 0.0005)])
            scale = np.array([0.05, 0.05, 0.2, 0.5, 0.02, 0.3, 1.0, 20.0, 0.005])
            bnds_p = [(0.01, 0.4), (0.01, 0.35), (0.3, 2.0), (0.5, 6.0), (0.015, 0.25),
                      (-1.5, 1.5), (-6.0, 6.0), (-150.0, 150.0), (S_min, 0.2)]
        else:
            p0 = np.array([sM0, 0.16, 0.96, B0, 0.056, 0.2, qd0, max(0.0105, S_min + 0.0005)])
            scale = np.array([0.05, 0.05, 0.2, 0.5, 0.02, 1.0, 20.0, 0.005])
            bnds_p = [(0.01, 0.4), (0.01, 0.35), (0.3, 2.0), (0.5, 6.0), (0.015, 0.25),
                      (-6.0, 6.0), (-150.0, 150.0), (S_min, 0.2)]
    elif model == "lcdm":
        if fixed_qm is None:
            p0 = np.array([sM0, 0.16, 0.96, B0, 0.056, -0.45])
            scale = np.array([0.05, 0.05, 0.2, 0.5, 0.02, 0.3])
            bnds_p = [(0.01, 0.4), (0.01, 0.35), (0.3, 2.0), (0.5, 6.0), (0.015, 0.25), (-0.95, 0.8)]
        else:
            p0 = np.array([sM0, 0.16, 0.96, B0, 0.056])
            scale = np.array([0.05, 0.05, 0.2, 0.5, 0.02])
            bnds_p = [(0.01, 0.4), (0.01, 0.35), (0.3, 2.0), (0.5, 6.0), (0.015, 0.25)]
    else:
        if fixed_qm is None:
            p0 = np.array([sM0, 0.16, 0.96, B0, 0.056, -0.4, 0.5])
            scale = np.array([0.05, 0.05, 0.2, 0.5, 0.02, 0.3, 1.0])
            bnds_p = [(0.01, 0.4), (0.01, 0.35), (0.3, 2.0), (0.5, 6.0), (0.015, 0.25), (-1.5, 1.5), (-15.0, 15.0)]
        else:
            p0 = np.array([sM0, 0.16, 0.96, B0, 0.056, 0.5])
            scale = np.array([0.05, 0.05, 0.2, 0.5, 0.02, 1.0])
            bnds_p = [(0.01, 0.4), (0.01, 0.35), (0.3, 2.0), (0.5, 6.0), (0.015, 0.25), (-15.0, 15.0)]

    if init_p is not None:
        p0 = init_p.copy()

    def val_and_grad_u(u):
        p = u * scale
        sM, A, sX, B, sC = p[:5]
        cp = p[5:]
        mu, dmu = mu_and_dmu(cp)
        if mu is None:
            return 1e20, np.zeros_like(u)
        U_m = build_U(A, B)
        y = Z_vec.copy(); y[0::3] -= mu
        try:
            logdet, Ci_y, Ci_U, S_P = woodbury_eval(U_sub, batches, sM, A, sX, B, sC, y, U_m)
        except linalg.LinAlgError:
            return 1e20, np.zeros_like(u)
        th = linalg.solve(U_m.T @ Ci_U, U_m.T @ Ci_y, assume_a="pos")
        r_vec = y - U_m @ th
        w = Ci_y - Ci_U @ th
        m2ll = 3 * N * np.log(2.0 * np.pi) + logdet + float(np.dot(r_vec, w))
        w3 = w.reshape(N, 3)
        M3 = S_P - (w3.T @ w3)
        Ds = [
            np.array([[2 * sM, 0, 0], [0, 0, 0], [0, 0, 0]]),
            np.array([[2 * A * sX ** 2, -sX ** 2, 0], [-sX ** 2, 0, 0], [0, 0, 0]]),
            np.array([[2 * sX * A ** 2, -2 * sX * A, 0], [-2 * sX * A, 2 * sX, 0], [0, 0, 0]]),
            np.array([[2 * B * sC ** 2, 0, sC ** 2], [0, 0, 0], [sC ** 2, 0, 0]]),
            np.array([[2 * sC * B ** 2, 0, 2 * sC * B], [0, 0, 0], [2 * sC * B, 0, 2 * sC]]),
        ]
        grad = np.empty_like(p)
        for k in range(5):
            grad[k] = float(np.sum(M3 * Ds[k]))
        if z_evol_xc:
            grad[1] += 2.0 * th[3] * float(np.dot(w3[:, 0], z_use))
            grad[3] -= 2.0 * th[4] * float(np.dot(w3[:, 0], z_use))
        if len(cp) > 0:
            grad[5:] = -2.0 * (dmu @ w3[:, 0])
        return m2ll, grad * scale

    if verify_grad:
        u0 = p0 / scale
        _, g0 = val_and_grad_u(u0)
        gn = np.zeros_like(u0)
        eps = 1e-5
        for k in range(len(u0)):
            up = u0.copy(); up[k] += eps
            um = u0.copy(); um[k] -= eps
            gn[k] = (val_and_grad_u(up)[0] - val_and_grad_u(um)[0]) / (2.0 * eps)
        rel = float(np.max(np.abs(g0 - gn) / np.maximum(1.0, np.abs(gn))))
        assert rel < 1e-4, f"C2 gradient check failed: {rel}"
        print(f"  [ASSERT PASS] C2 exact analytical vs central-FD gradient max rel err = {rel:.2e}")

    bnds_u = [(lo / s, hi / s) for (lo, hi), s in zip(bnds_p, scale)]
    res = optimize.minimize(
        val_and_grad_u, p0 / scale, jac=True, method="L-BFGS-B", bounds=bnds_u,
        options={"ftol": 1e-13, "gtol": 1e-7, "maxiter": 200},
    )
    p = res.x * scale
    sM, A, sX, B, sC = p[:5]
    cp = p[5:]
    U_m = build_U(A, B)
    mu, _ = mu_and_dmu(cp)
    y = Z_vec.copy(); y[0::3] -= mu
    _, Ci_y, Ci_U, _ = woodbury_eval(U_sub, batches, sM, A, sX, B, sC, y, U_m)
    th = linalg.solve(U_m.T @ Ci_U, U_m.T @ Ci_y, assume_a="pos")
    out = {
        "N": N, "m2ll": float(res.fun), "p_opt": p,
        "sM": float(sM), "A": float(A), "B": float(B),
        "qm": float(fixed_qm if fixed_qm is not None else cp[0]),
    }
    if with_dipole:
        out.update({"j0": float(cp[1] if fixed_qm is None else cp[0]),
                    "qd": float(cp[2] if fixed_qm is None else cp[1]),
                    "S": float(cp[3] if fixed_qm is None else cp[2])})
    elif model == "lcdm":
        out["Om"] = float(2.0 * (out["qm"] + 1.0) / 3.0)
    else:
        out["j0"] = float(cp[1] if fixed_qm is None else cp[0])
    if z_evol_xc:
        out["X1_z"] = float(th[3]); out["C1_z"] = float(th[4])
    if host_mass_step:
        out["gamma_M"] = float(th[-1])
    return out


def profile_c2_qm_se(pp, decomp, idx_lane, base_res, **kwargs):
    qm0 = base_res["qm"]; f0 = base_res["m2ll"]
    init_sub = np.delete(base_res["p_opt"], 5)
    h = 0.08
    r_lo = fit_c2_woodbury(pp, decomp, idx_lane, fixed_qm=qm0 - h, init_p=init_sub, **kwargs)
    r_hi = fit_c2_woodbury(pp, decomp, idx_lane, fixed_qm=qm0 + h, init_p=init_sub, **kwargs)
    return h / np.sqrt(max(1e-6, r_lo["m2ll"] - f0)), h / np.sqrt(max(1e-6, r_hi["m2ll"] - f0))


# ---------------------------------------------------------------------------
# PILLAR 4: Free-Scatter Kelly (2007) LINMIX Audit of Chung+26 Fig. 1 & HR_young(z)
# ---------------------------------------------------------------------------
def load_chung26_fig1(pp, cov_pp):
    """
    Load exact vector-extracted data points & error bars from Chung et al. (2026, arXiv:2605.21586)
    fig1.pdf (N=196 union; N=195 plotted in Panels 1-3, N=100 in Panel 4), matched 1-to-1 to
    Pantheon+SH0ES.dat (IDSURVEY==1) and Pantheon+ STAT+SYS covariance diagonal.
    """
    sdss = {}
    for i in range(len(pp["zHD"])):
        if int(pp["IDSURVEY"][i]) == 1:
            cid = pp["CID"][i].strip()
            if cid not in sdss:
                sdss[cid] = i

    diag_cov = np.sqrt(np.diag(cov_pp))
    rows = []
    with open(DATA_DIR / "vizier/chung26_fig1_extracted.csv") as f:
        for r in csv.DictReader(l for l in f if not l.startswith("#")):
            rows.append(r)

    cids = np.array([r["CID"] for r in rows])
    idxs = np.array([sdss[c] for c in cids], dtype=np.int64)
    age = np.array([float(r["age_gyr"]) for r in rows], dtype=np.float64)
    age_err = np.array([float(r["age_err_gyr"]) for r in rows], dtype=np.float64)
    in_p1 = np.array([r["in_p1"] == "1" for r in rows], dtype=bool)
    in_p2 = np.array([r["in_p2"] == "1" for r in rows], dtype=bool)
    in_p4 = np.array([r["in_p4"] == "1" for r in rows], dtype=bool)
    hr_p1 = np.array([float(r["hr_p1"]) if r["hr_p1"] != "" else np.nan for r in rows], dtype=np.float64)
    shr_p1 = np.array([float(r["shr_p1"]) if r["shr_p1"] != "" else np.nan for r in rows], dtype=np.float64)
    hr_p2 = np.array([float(r["hr_p2"]) if r["hr_p2"] != "" else np.nan for r in rows], dtype=np.float64)
    shr_p2 = np.array([float(r["shr_p2"]) if r["shr_p2"] != "" else np.nan for r in rows], dtype=np.float64)
    shr_p3 = np.array([float(r["shr_p3"]) if r["shr_p3"] != "" else np.nan for r in rows], dtype=np.float64)

    z = pp["zHD"][idxs]
    zhel = pp["zHEL"][idxs]
    logM = pp["HOST_LOGMASS"][idxs]
    c_sn = pp["c"][idxs]
    x1_sn = pp["x1"][idxs]
    covadd = pp["biasCor_m_b_COVADD"][idxs]
    covscale = pp["biasCor_m_b_COVSCALE"][idxs]
    raw_err = pp["m_b_corr_err_RAW"][idxs]
    vpec_err = pp["m_b_corr_err_VPEC"][idxs]
    sig_lens = 0.055 * z
    sig_cov = diag_cov[idxs]
    sig_stat = np.sqrt(raw_err ** 2 + vpec_err ** 2 + sig_lens ** 2)
    mu_th73 = mu_theory_w0wa(z, zhel, 0.334, -1.0, 0.0) - 5.0 * np.log10(73.04 / 70.0)
    hr_bbc_pp = pp["MU_SH0ES"][idxs] - mu_th73 + 0.022
    hr_raw_pp = (pp["mB"][idxs] + 0.148 * x1_sn - 3.09 * c_sn + 19.253) - mu_th73 - 0.031

    # Flag G11 membership from VizieR table
    g11_ids = set()
    with open(DATA_DIR / "vizier/gupta2011_t2.tsv") as f:
        cv = None
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            if cv is None:
                cv = [x.strip() for x in line.rstrip("\n").split("\t")]
                next(f); next(f); continue
            g11_ids.add(line.rstrip("\n").split("\t")[cv.index("SNID")].strip())
    in_g11 = np.array([c in g11_ids for c in cids], dtype=bool)

    return {
        "cids": cids, "idxs": idxs, "z": z, "zhel": zhel, "logM": logM, "c": c_sn, "x1": x1_sn,
        "age": age, "age_err": age_err, "in_p1": in_p1, "in_p2": in_p2, "in_p4": in_p4, "in_g11": in_g11,
        "hr_p1": hr_p1, "shr_p1": shr_p1, "hr_p2": hr_p2, "shr_p2": shr_p2, "shr_p3": shr_p3,
        "hr_bbc_pp": hr_bbc_pp, "hr_raw_pp": hr_raw_pp, "covadd": covadd, "covscale": covscale,
        "raw_err": raw_err, "vpec_err": vpec_err, "sig_lens": sig_lens, "sig_cov": sig_cov, "sig_stat": sig_stat,
    }


def linmix_collapsed_kelly2007(x, y, xsig, ysig, K=3, nchains=4, n_iter=3000, burn=1000, seed=3186):
    """
    Exact Collapsed Kelly (2007, ApJ 665, 1489) hierarchical Bayesian EIV Gibbs sampler:
    analytically integrates out latent eta_i so y_i | xi_i ~ N(alpha + beta*xi_i, ysig_i^2 + sigsqr),
    sampling the exact Kelly (2007) posterior (K-component Gaussian mixture prior on latent xi_i,
    flat priors on alpha, beta, and FREE intrinsic scatter variance sigsqr >= 0) without
    slow mixing as sigsqr -> 0. Returns posterior summaries and Gelman-Rubin R-hat.
    """
    x = np.asarray(x, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    xvar = np.asarray(xsig, dtype=np.float64) ** 2
    yvar = np.asarray(ysig, dtype=np.float64) ** 2
    inv_xvar = 1.0 / xvar
    x_over_xvar = x * inv_xvar
    N = len(x)
    var_x = float(np.var(x, ddof=1))
    var_y = float(np.var(y, ddof=1))
    cov_xy = float(np.cov(x, y, ddof=1)[0, 1])
    med_xvar = float(np.median(xvar))
    usqrmax = 1.5 * var_x
    n_keep = n_iter - burn

    beta_ch = np.empty((nchains, n_keep), dtype=np.float64)
    alpha_ch = np.empty((nchains, n_keep), dtype=np.float64)
    sig_ch = np.empty((nchains, n_keep), dtype=np.float64)
    seeds = np.random.default_rng(seed).integers(0, 2 ** 31 - 1, size=nchains)

    sig2_grid = np.concatenate([[0.0], np.geomspace(1e-7, max(4.0 * var_y, 0.25), 120)])
    dsig2 = np.empty_like(sig2_grid)
    dsig2[0] = 0.5 * (sig2_grid[1] - sig2_grid[0])
    dsig2[-1] = 0.5 * (sig2_grid[-1] - sig2_grid[-2])
    dsig2[1:-1] = 0.5 * (sig2_grid[2:] - sig2_grid[:-2])
    log_dsig2 = np.log(dsig2)
    vy_g = yvar[:, None] + sig2_grid[None, :]
    hlv = 0.5 * np.sum(np.log(vy_g), axis=0)
    ivg = 0.5 / vy_g

    for ch in range(nchains):
        rng = np.random.default_rng(int(seeds[ch]))
        beta = cov_xy / max(var_x, 1e-6) + rng.normal(0.0, 0.02)
        alpha = float(np.mean(y)) - beta * float(np.mean(x)) + rng.normal(0.0, 0.05)
        sigsqr = max(0.01 * var_y * rng.exponential(1.0), 1e-5)
        mu0 = float(np.median(x)) + rng.normal(0.0, 0.2)
        wsqr = max(var_x - med_xvar, 0.05 * var_x)
        usqr = 0.5 * var_x
        tausqr = np.full(K, max(0.5 * wsqr, 0.1))
        mu = mu0 + rng.normal(0.0, np.sqrt(wsqr), size=K)
        G = np.argmin(np.abs(x[:, None] - mu[None, :]), axis=1)
        pi = rng.dirichlet(np.bincount(G, minlength=K) + 1.0)
        xi = x.copy()

        for it in range(n_iter):
            inv_vy = 1.0 / (yvar + sigsqr)
            inv_tg = 1.0 / tausqr[G]
            v_xi = 1.0 / (inv_xvar + (beta * beta) * inv_vy + inv_tg)
            m_xi = v_xi * (x_over_xvar + beta * (y - alpha) * inv_vy + mu[G] * inv_tg)
            xi = m_xi + np.sqrt(v_xi) * rng.standard_normal(N)

            sw = float(np.sum(inv_vy))
            swx = float(np.dot(inv_vy, xi))
            swx2 = float(np.dot(inv_vy, xi * xi))
            swy = float(np.dot(inv_vy, y))
            swxy = float(np.dot(inv_vy, xi * y))
            det = sw * swx2 - swx * swx
            i00 = swx2 / det; i01 = -swx / det; i11 = sw / det
            l00 = np.sqrt(i00); l10 = i01 / l00; l11 = np.sqrt(max(i11 - l10 * l10, 1e-18))
            z0, z1 = rng.standard_normal(2)
            alpha = (i00 * swy + i01 * swxy) + l00 * z0
            beta = (i01 * swy + i11 * swxy) + l10 * z0 + l11 * z1

            r2 = (y - alpha - beta * xi) ** 2
            lp = log_dsig2 - hlv - (r2 @ ivg)
            lp -= np.max(lp)
            ps = np.exp(lp); ps /= np.sum(ps)
            idx_s = min(int(np.searchsorted(np.cumsum(ps), rng.random())), len(sig2_grid) - 1)
            lo_s = sig2_grid[idx_s] if idx_s == 0 else 0.5 * (sig2_grid[idx_s - 1] + sig2_grid[idx_s])
            hi_s = sig2_grid[idx_s] if idx_s == len(sig2_grid) - 1 else 0.5 * (sig2_grid[idx_s] + sig2_grid[idx_s + 1])
            sigsqr = lo_s + (hi_s - lo_s) * rng.random()

            lq = np.log(np.maximum(pi, 1e-300))[None, :] - 0.5 * np.log(tausqr)[None, :] - 0.5 * ((xi[:, None] - mu[None, :]) ** 2) / tausqr[None, :]
            lq -= np.max(lq, axis=1, keepdims=True)
            q = np.exp(lq); q /= np.sum(q, axis=1, keepdims=True)
            G = np.minimum(np.sum(rng.random(N)[:, None] > np.cumsum(q, axis=1), axis=1), K - 1)

            nk = np.bincount(G, minlength=K).astype(np.float64)
            pi = rng.dirichlet(nk + 1.0)
            for k in range(K):
                if nk[k] > 0:
                    xk = xi[G == k]
                    vmk = 1.0 / (1.0 / usqr + nk[k] / tausqr[k])
                    mu[k] = vmk * (mu0 / usqr + float(np.sum(xk)) / tausqr[k]) + np.sqrt(vmk) * rng.standard_normal()
                    ssk = float(np.sum((xk - mu[k]) ** 2))
                else:
                    mu[k] = mu0 + np.sqrt(usqr) * rng.standard_normal()
                    ssk = 0.0
                tausqr[k] = (wsqr + ssk) / rng.chisquare(nk[k] + 1.0)

            mu0 = float(np.mean(mu)) + np.sqrt(usqr / K) * rng.standard_normal()
            ssu = wsqr + float(np.sum((mu - mu0) ** 2))
            for _ in range(200):
                uc = ssu / rng.chisquare(K + 1.0)
                if uc <= usqrmax:
                    usqr = uc
                    break
            wsqr = rng.gamma(0.5 * (K + 3.0), 1.0 / (0.5 * (1.0 / usqr + float(np.sum(1.0 / tausqr)))))

            if it >= burn:
                j = it - burn
                beta_ch[ch, j] = beta
                alpha_ch[ch, j] = alpha
                sig_ch[ch, j] = np.sqrt(sigsqr)

    W = float(np.mean(np.var(beta_ch, axis=1, ddof=1)))
    B = float(n_keep * np.var(np.mean(beta_ch, axis=1), ddof=1))
    rhat = float(np.sqrt((((n_keep - 1.0) / n_keep) * W + B / n_keep) / max(W, 1e-18)))
    ba = beta_ch.ravel(); aa = alpha_ch.ravel(); sa = sig_ch.ravel()
    q16, q50, q84 = np.percentile(ba, [16, 50, 84])
    return {
        "mean": float(np.mean(ba)), "std": float(np.std(ba)),
        "med": float(q50), "lo": float(q50 - q16), "hi": float(q84 - q50),
        "alpha_med": float(np.median(aa)), "sig_med": float(np.median(sa)),
        "sig_95": float(np.percentile(sa, 95)), "rhat": rhat,
    }


def load_vizier_matched(pp):
    """Exact SDSS (IDSURVEY==1) cross-match of Pantheon+ with Gupta+11 (N=165) & Rose+19 (N=35 non-overlapping)."""
    sdss = {}
    for i in range(len(pp["zHD"])):
        if int(pp["IDSURVEY"][i]) == 1:
            cid = pp["CID"][i].strip()
            err = float(pp["MU_SH0ES_ERR_DIAG"][i])
            if cid not in sdss or err < float(pp["MU_SH0ES_ERR_DIAG"][sdss[cid]]):
                sdss[cid] = i

    def read_vizier_tsv(path):
        cols = None
        rows = []
        with open(path) as f:
            for line in f:
                if line.startswith("#") or not line.strip():
                    continue
                if cols is None:
                    cols = [c.strip() for c in line.rstrip("\n").split("\t")]
                    next(f); next(f)
                    continue
                parts = [p.strip() for p in line.rstrip("\n").split("\t")]
                if len(parts) < len(cols):
                    parts += [""] * (len(cols) - len(parts))
                rows.append(dict(zip(cols, parts)))
        return rows

    g11 = read_vizier_tsv(DATA_DIR / "vizier/gupta2011_t2.tsv")
    r19_1 = read_vizier_tsv(DATA_DIR / "vizier/rose2019_t1.tsv")
    r19_7 = read_vizier_tsv(DATA_DIR / "vizier/rose2019_t7.tsv")
    r19_map = {r["SNID"]: r for r in r19_7}

    recs = []
    seen_sids = set()
    for r in g11:
        sid = r["SNID"]
        if sid in sdss and sid not in seen_sids:
            seen_sids.add(sid)
            age = float(r["Age"])
            age_err = max(0.5 * (float(r["B_Age"]) - float(r["b_Age"])), 0.1)
            logM = float(r["M"])
            recs.append(("G11", sdss[sid], age, age_err, logM))

    for r1 in r19_1:
        sid = r1["SNID"]
        if sid in sdss and sid in r19_map and sid not in seen_sids:
            seen_sids.add(sid)
            r7 = r19_map[sid]
            age = float(r7["logAg"])
            age_err = max(float(r7["e_logAg"]), 0.1)
            logM = float(r7["logM"])
            recs.append(("R19", sdss[sid], age, age_err, logM))

    idxs = np.array([x[1] for x in recs], dtype=np.int64)
    src = np.array([x[0] for x in recs])
    age = np.array([x[2] for x in recs], dtype=np.float64)
    age_err = np.array([x[3] for x in recs], dtype=np.float64)
    logM = np.array([x[4] for x in recs], dtype=np.float64)
    z = pp["zHD"][idxs]
    mu_th = mu_theory_w0wa(pp["zHD"][idxs], pp["zHEL"][idxs], 0.334, -1.0, 0.0)
    hr_bbc = pp["MU_SH0ES"][idxs] - mu_th
    hr_bbc -= np.mean(hr_bbc)
    hr_raw = (pp["mB"][idxs] + 0.148 * pp["x1"][idxs] - 3.09 * pp["c"][idxs]) - mu_th
    hr_raw -= np.mean(hr_raw)
    sig_full = pp["MU_SH0ES_ERR_DIAG"][idxs]
    sig_strip = np.hypot(pp["m_b_corr_err_RAW"][idxs], pp["m_b_corr_err_VPEC"][idxs])
    return {
        "idxs": idxs, "src": src, "z": z, "age": age, "age_err": age_err, "logM": logM,
        "hr_bbc": hr_bbc, "hr_raw": hr_raw, "sig_full": sig_full, "sig_strip": sig_strip,
    }


def eiv_fit_1d(x, sx, y, sy, free_sint=True, controls=None):
    N = len(x)
    X_z = np.ones((N, 1)) if controls is None else np.column_stack([np.ones(N)] + [np.asarray(c) for c in controls])
    kz = X_z.shape[1]

    def m2ll_full(p, use_si):
        b = p[0]
        gx = p[1:1 + kz]
        gy = p[1 + kz:1 + 2 * kz]
        tx = np.exp(p[1 + 2 * kz])
        si = np.exp(p[2 + 2 * kz]) if use_si else 0.0
        if tx < 0.05 or tx > 20.0 or si > 1.0:
            return 1e20
        vx = tx * tx + sx * sx
        mx = X_z @ gx
        ll_x = np.sum(np.log(vx) + ((x - mx) ** 2) / vx)
        w = (tx * tx) / vx
        m_post = w * x + (1.0 - w) * mx
        v_post = (tx * tx) * (sx * sx) / vx
        vy = sy * sy + si * si + (b * b) * v_post
        my = b * m_post + X_z @ gy
        ll_y = np.sum(np.log(vy) + ((y - my) ** 2) / vy)
        return float(ll_x + ll_y)

    def fit_mode(use_si):
        best_r = None
        for b0 in (-0.03, 0.0, +0.03):
            p0 = [b0] + [float(np.mean(x))] + [0.0] * (kz - 1) + [0.0] * kz + [np.log(max(float(np.std(x)), 0.5))]
            if use_si:
                p0 += [np.log(0.08)]
            p0 = np.array(p0, dtype=np.float64)
            obj = lambda q: m2ll_full(q, use_si)
            r = optimize.minimize(obj, p0, method="Nelder-Mead", options={"maxiter": 6000, "xatol": 1e-6, "fatol": 1e-6})
            r = optimize.minimize(obj, r.x, method="BFGS")
            if best_r is None or r.fun < best_r.fun:
                best_r = r
        return best_r.x, float(best_r.fun)

    if not free_sint:
        p, f0 = fit_mode(False)
        use_si = False
    else:
        p1, f1 = fit_mode(True)
        p0, f0_z = fit_mode(False)
        if np.exp(p1[-1]) < 1e-3 or f0_z <= f1 + 1e-4:
            p, f0, use_si = p0, f0_z, False
        else:
            p, f0, use_si = p1, f1, True

    obj = lambda q: m2ll_full(q, use_si)
    k = len(p); eps = 1e-4
    H = np.zeros((k, k))
    for i in range(k):
        ei = np.zeros(k); ei[i] = eps
        H[i, i] = (obj(p + ei) - 2.0 * f0 + obj(p - ei)) / (eps * eps)
        for j in range(i + 1, k):
            ej = np.zeros(k); ej[j] = eps
            H[i, j] = H[j, i] = (obj(p + ei + ej) - obj(p + ei - ej) - obj(p - ei + ej) + obj(p - ei - ej)) / (4.0 * eps * eps)
    cov_p = 2.0 * linalg.pinv(H)
    se_b = float(np.sqrt(max(cov_p[0, 0], 1e-12)))
    si_out = float(np.exp(p[2 + 2 * kz])) if use_si else 0.0
    tx = float(np.exp(p[1 + 2 * kz]))
    mx = X_z @ p[1:1 + kz]
    vx = tx * tx + sx * sx
    m_post = (tx * tx / vx) * x + (sx * sx / vx) * mx
    v_post = (tx * tx * sx * sx) / vx
    return float(p[0]), se_b, si_out, m_post - np.mean(m_post), v_post


# ---------------------------------------------------------------------------
# Parallel Fork Workers (exact deterministic per-job seeds & read-only COW)
# ---------------------------------------------------------------------------
_P3186 = {}


def _w_sec2_job(job):
    kind, name, idx = job
    if kind == "2B":
        des = _P3186["des"]; cov_des = _P3186["cov_des"]
        sn = ExactSubsetSN(des["zHD"][idx], des["zHEL"][idx], des["MU"][idx], cov_des[np.ix_(idx, idx)])
        lap = fit_joint_w0wa_laplace(sn)
        aud = sn_only_model_family_q0_audit(sn)
        q_bao, dc_bao = fit_joint_bao_only(sn)
        dc_j0 = max(0.0, profile_joint_q0(sn, 0.0) - lap["chi2_map"])
        dc_j178 = max(0.0, profile_joint_q0(sn, 0.178) - lap["chi2_map"])
        is_r = importance_sample_joint(sn, lap, n_draws=2000, seed=3186)
        return kind, name, (len(idx), lap, aud, q_bao, dc_bao, dc_j0, dc_j178, is_r)
    if kind == "2E":
        des = _P3186["des"]; cov_des = _P3186["cov_des"]; mu_nomass = _P3186["mu_nomass"]
        c_sub = cov_des[np.ix_(idx, idx)]
        nm = fit_joint_w0wa_laplace(ExactSubsetSN(des["zHD"][idx], des["zHEL"][idx], mu_nomass[idx], c_sub))
        rw = fit_raw_tripp_subset(des["zHD"][idx], des["zHEL"][idx], des["mB"][idx], des["x1"][idx], des["c"][idx], c_sub)
        return kind, name, (nm, rw)
    # kind == "2F"
    pp_hf = _P3186["pp_hf"]; cov_hf = _P3186["cov_hf"]
    c_sub = cov_hf[np.ix_(idx, idx)]
    sn = ExactSubsetSN(pp_hf["zHD"][idx], pp_hf["zHEL"][idx], pp_hf["MU_SH0ES"][idx], c_sub)
    b_r = fit_joint_w0wa_laplace(sn)
    aud = sn_only_model_family_q0_audit(sn)
    q_bao, dc_bao = fit_joint_bao_only(sn)
    dc_j0 = max(0.0, profile_joint_q0(sn, 0.0) - b_r["chi2_map"])
    r_r = fit_raw_tripp_subset(pp_hf["zHD"][idx], pp_hf["zHEL"][idx], pp_hf["mB"][idx], pp_hf["x1"][idx], pp_hf["c"][idx], c_sub)
    return kind, name, (len(idx), b_r, aud, q_bao, dc_bao, dc_j0, r_r)


def _w_linmix_job(idx_job):
    tag, xv, yv, sxv, syv = _P3186["lm_jobs"][idx_job]
    return tag, linmix_collapsed_kelly2007(xv, yv, sxv, syv, K=3, nchains=4, n_iter=3000, burn=1000, seed=3186)


# ---------------------------------------------------------------------------
# Main Verification Driver
# ---------------------------------------------------------------------------
def main():
    t_start = time.time()
    n_workers = min(8, os.cpu_count() or 4)
    mp_ctx = mp.get_context("fork")
    print("=" * 112)
    print("PC-003186 OFFLINE VERIFICATION SUITE (stdlib + numpy + scipy ONLY, ZERO NETWORK CALLS)")
    print("=" * 112)

    # =========================================================================
    # SECTION 1: Data Integrity & Exact Tripp / Sign Identities
    # =========================================================================
    print("\n[SECTION 1] Data Integrity & Exact Standardization Identities")
    des, cov_des = load_des_dovekie()
    pp, cov_pp = load_pantheon_all()
    ztf = load_ztf_dr2()
    cs_son25 = load_son25_spline()
    vz = load_vizier_matched(pp)
    decomp_npz = np.load(DATA_DIR / "sah26/cov_final_exact_decomp.npz")
    decomp = {k: decomp_npz[k] for k in ["U_sys", "block_rows", "block_offsets", "block_data"]}
    idx_lane = decomp_npz["index_sorted_lane"]

    assert len(des["zHD"]) == 1820 and cov_des.shape == (1820, 1820)
    assert len(pp["zHD"]) == 1701 and cov_pp.shape == (1701, 1701)
    assert len(ztf["z"]) == 883

    des_hm = (des["HOST_LOGMASS"] >= 10.0).astype(float)
    X_des = np.column_stack([np.ones(1820), des["x1"], -des["c"], -des["biasCor_mu"], des_hm])
    c_des, *_ = linalg.lstsq(X_des, des["MU"] - des["mB"])
    std_des = float(np.std((des["MU"] - des["mB"]) - X_des @ c_des))
    print(f"  DES-Dovekie (N=1820): MU - mB = {c_des[0]:.4f} + {c_des[1]:.4f}*x1 - {c_des[2]:.4f}*c - {c_des[3]:.4f}*biasCor_mu + {c_des[4]:.4f}*(M>=10), resid std = {std_des:.5f} mag")
    assert std_des < 5e-4 and abs(c_des[3] - 1.0) < 0.01

    mB_from_x0 = -2.5 * np.log10(pp["x0"]) + 10.635001
    std_mB_x0 = float(np.std(pp["mB"] - mB_from_x0))
    X_pp = np.column_stack([np.ones(1701), pp["x1"], -pp["c"], -pp["biasCor_m_b"]])
    c_pp, *_ = linalg.lstsq(X_pp, pp["m_b_corr"] - pp["mB"])
    std_pp_corr = float(np.std((pp["m_b_corr"] - pp["mB"]) - X_pp @ c_pp))
    print(f"  Pantheon+ (N=1701): std(mB - (-2.5 log10(x0) + 10.635001)) = {std_mB_x0:.6f} mag (raw SALT2, ZERO biasCor_m_b)")
    print(f"  Pantheon+ (N=1701): m_b_corr - mB = {c_pp[0]:+.4f} + {c_pp[1]:.4f}*x1 - {c_pp[2]:.4f}*c - {c_pp[3]:.4f}*biasCor_m_b, resid std = {std_pp_corr:.6f} mag")
    assert std_mB_x0 < 1e-4 and std_pp_corr < 1e-4 and abs(c_pp[3] - 1.0) < 1e-3

    # =========================================================================
    # SECTION 2: PILLAR 1 — Redshift-Binned Age-Matched Cosmology, Model-Family
    #            Audit, Differential Quiescent Test, & Son+25 Sec. 5 / Fig. 10
    # =========================================================================
    print("\n[SECTION 2] PILLAR 1: Coevality Audit, Redshift-Binned Age Matching, Son+25 Fig. 10 & Model-Family Breakdown")
    p99 = des["PROBIA_BEAMS"] > 0.99
    p99_v = p99 & (des["HOST_LOGsSFR"] > -25.0) & (des["HOST_LOGMASS"] > 5.0)
    z_d = des["zHD"]; ssfr_d = des["HOST_LOGsSFR"]
    th_del, tpm_c14, tpd_c14 = sfh_ages_from_ssfr(z_d, ssfr_d, sfh_type="delayed_tau", dtd_type="C14")
    _, tpm_w26, tpd_w26 = sfh_ages_from_ssfr(z_d, ssfr_d, sfh_type="delayed_tau", dtd_type="W26")
    th_exp, tpm_exp, _ = sfh_ages_from_ssfr(z_d, ssfr_d, sfh_type="exp_tau", dtd_type="C14")

    r_ur_th = float(np.corrcoef(des["HOST_COLOR"][p99_v], th_del[p99_v])[0, 1])
    r_m_th = float(np.corrcoef(des["HOST_LOGMASS"][p99_v], th_del[p99_v])[0, 1])
    r_ur_ssfr = float(np.corrcoef(des["HOST_COLOR"][p99_v], ssfr_d[p99_v])[0, 1])
    print(f"  --- 2A. SFH+DTD Host/Progenitor Age Calibration & Fixed-sSFR Drift Audit (DES P>0.99, N={int(np.sum(p99_v))}) ---")
    print(f"    Delayed-tau t_host validation: corr(u-r, t_host) = {r_ur_th:+.3f} (vs corr(u-r, sSFR) = {r_ur_ssfr:+.3f}), corr(logM, t_host) = {r_m_th:+.3f}")
    assert r_ur_th > 0.80

    zbins = [(0.02, 0.15), (0.15, 0.30), (0.30, 0.45), (0.45, 0.60), (0.60, 0.80), (0.80, 1.15)]
    m_th_match = select_age_matched(z_d, th_del, p99_v, target_age=2.8, half_width=1.8, zbins=zbins)
    m_th_young = select_age_matched(z_d, th_del, p99_v, target_age=1.5, half_width=1.4, zbins=zbins)
    m_c14_match = select_age_matched(z_d, tpm_c14, p99_v, target_age=1.8, half_width=1.5, zbins=zbins)
    m_w26_match = select_age_matched(z_d, tpm_w26, p99_v, target_age=1.0, half_width=1.0, zbins=zbins)
    m_exp_match = select_age_matched(z_d, th_exp, p99_v, target_age=2.5, half_width=1.6, zbins=zbins)
    m_quiesc = p99 & (ssfr_d <= -10.5)

    for nm, mk in [
        ("Full P>0.99", p99),
        ("Fixed SF (sSFR>-10.5)", p99 & (ssfr_d > -10.5)),
        ("Fixed Strong SF (sSFR>-10.0)", p99 & (ssfr_d > -10.0)),
        ("Fixed Starburst (sSFR>-9.5)", p99 & (ssfr_d > -9.5)),
        ("Quiescent (sSFR<=-10.5)", m_quiesc),
        ("z-bin Matched t_host~2.9 Gyr", m_th_match),
        ("z-bin Matched young t_host~1.5", m_th_young),
        ("z-bin Matched C14 t_prog~1.8", m_c14_match),
        ("z-bin Matched W26 t_prog~1.0", m_w26_match),
        ("z-bin Matched Exp-tau t_host~2.5", m_exp_match),
    ]:
        lo = mk & (z_d >= 0.02) & (z_d < 0.15)
        hi = mk & (z_d >= 0.80) & (z_d < 1.15)
        sl_h = float(np.polyfit(z_d[mk], th_del[mk], 1)[0])
        sl_c = float(np.polyfit(z_d[mk], tpm_c14[mk], 1)[0])
        sl_w = float(np.polyfit(z_d[mk], tpm_w26[mk], 1)[0])
        print(
            f"    {nm:33s} (N={int(np.sum(mk)):4d}) | lo->hi t_host: {np.mean(th_del[lo]):.2f}->{np.mean(th_del[hi]):.2f} "
            f"(d={np.mean(th_del[hi])-np.mean(th_del[lo]):+.2f}, sl={sl_h:+.2f}) | "
            f"tp_C14: {np.mean(tpm_c14[lo]):.2f}->{np.mean(tpm_c14[hi]):.2f} (sl={sl_c:+.2f}) | "
            f"tp_W26: {np.mean(tpm_w26[lo]):.2f}->{np.mean(tpm_w26[hi]):.2f} (sl={sl_w:+.2f})"
        )

    print("    Detailed 6-bin profile for z-bin Matched t_host ~ 2.9 Gyr (N=459):")
    for zlo, zhi in zbins:
        bm = m_th_match & (z_d >= zlo) & (z_d < zhi)
        print(f"      [{zlo:.2f},{zhi:.2f}) N={int(np.sum(bm)):3d} <z>={np.mean(z_d[bm]):.3f} <sSFR>={np.mean(ssfr_d[bm]):+.2f} <t_host>={np.mean(th_del[bm]):.2f} <tp_C14>={np.mean(tpm_c14[bm]):.2f} <tp_W26>={np.mean(tpm_w26[bm]):.2f}")
        assert abs(float(np.mean(th_del[bm])) - 2.93) < 0.05

    print("  --- 2B. DES-Dovekie Full Model-Family Audit (SN-only LCDM/wCDM/w0waCDM vs Joint SN+BAO & SN+BAO+CMB) ---")
    des_subs = [
        ("Full DES-Dovekie", np.ones(1820, dtype=bool)),
        ("SF (sSFR>-10.5, P>0.99)", p99 & (ssfr_d > -10.5)),
        ("Strong SF (sSFR>-10.0)", p99 & (ssfr_d > -10.0)),
        ("Starburst (sSFR>-9.5)", p99 & (ssfr_d > -9.5)),
        ("Blue host (u-r<1.0)", p99 & (des["HOST_COLOR"] < 1.0)),
        ("Dust-free blue SF (c<0,>-10)", p99 & (des["c"] < 0) & (ssfr_d > -10.0)),
        ("Matched t_host ~ 2.9 Gyr", m_th_match),
        ("Matched young t_host ~ 1.5", m_th_young),
        ("Matched C14 t_prog ~ 1.8", m_c14_match),
        ("Matched W26 t_prog ~ 1.0", m_w26_match),
        ("Matched Exp-tau t_host ~ 2.5", m_exp_match),
        ("Quiescent (sSFR<=-10.5)", m_quiesc),
    ]
    mu_nomass = des["MU"] + float(c_des[4]) * (des_hm - 0.5)
    des_2e_subs = [
        ("Full DES-Dovekie", np.ones(1820, dtype=bool)),
        ("SF (sSFR>-10.5, P>0.99)", p99 & (ssfr_d > -10.5)),
        ("Starburst (sSFR>-9.5)", p99 & (ssfr_d > -9.5)),
        ("Matched t_host ~ 2.9 Gyr", m_th_match),
        ("Matched C14 t_prog ~ 1.8", m_c14_match),
        ("Dust-free blue SF (c<0,>-10)", p99 & (des["c"] < 0) & (ssfr_d > -10.0)),
        ("Quiescent (sSFR<=-10.5)", m_quiesc),
    ]
    hf = pp["zHD"] > 0.01
    pp_hf = {k: v[hf] for k, v in pp.items()}
    cov_hf = cov_pp[np.ix_(hf, hf)]
    pp_subs = [
        ("Full Pantheon+ (zHD>0.01)", np.ones(len(pp_hf["zHD"]), dtype=bool)),
        ("Low-mass (7.01<logM<10)", (pp_hf["HOST_LOGMASS"] > 7.01) & (pp_hf["HOST_LOGMASS"] < 10.0)),
        ("High-mass (logM>=10)", pp_hf["HOST_LOGMASS"] >= 10.0),
        ("Low-mass + high-x1 (youngest)", (pp_hf["HOST_LOGMASS"] > 7.01) & (pp_hf["HOST_LOGMASS"] < 10.0) & (pp_hf["x1"] > 0.0)),
        ("Dust-free blue + low-mass", (pp_hf["HOST_LOGMASS"] > 7.01) & (pp_hf["HOST_LOGMASS"] < 10.0) & (pp_hf["c"] < 0.0)),
    ]
    sec2_jobs = (
        [("2B", nm, np.where(mk)[0]) for nm, mk in des_subs]
        + [("2F", nm, np.where(mk)[0]) for nm, mk in pp_subs]
        + [("2E", nm, np.where(mk)[0]) for nm, mk in des_2e_subs]
    )
    # Sort longest-N first (LPT) so largest subsets finish early without tail stall
    sec2_jobs_lpt = sorted(sec2_jobs, key=lambda j: (j[0] != "2E", len(j[2])), reverse=True)
    _P3186.clear()
    _P3186.update({"des": des, "cov_des": cov_des, "mu_nomass": mu_nomass, "pp_hf": pp_hf, "cov_hf": cov_hf})
    res_2b, res_2e, res_2f = {}, {}, {}
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as ex:
        for kind, nm, payload in ex.map(_w_sec2_job, sec2_jobs_lpt):
            if kind == "2B":
                res_2b[nm] = payload
            elif kind == "2E":
                res_2e[nm] = payload
            else:
                res_2f[nm] = payload
    _P3186.clear()

    des_p1 = {}
    for name, _ in des_subs:
        n_sub, lap, aud, q_bao, dc_bao, dc_j0, dc_j178, is_r = res_2b[name]
        des_p1[name] = (lap, aud, q_bao, dc_bao, dc_j0, dc_j178, is_r)
        print(
            f"    {name:28s} (N={n_sub:4d}) | Om_SN={lap['Om_sn']:.4f}±{lap['sig_Om_sn']:.4f} | "
            f"SN dc(q0=0): LCDM={aud['dc_lcdm']:5.1f} wCDM={aud['dc_wcdm']:5.1f}({aud['sig_wcdm']:4.1f}s) "
            f"w0wa3={aud['dc_wa3_eq0']:4.2f}[1s:{aud['dc_wa3_ge0']:4.2f}] w0waF={aud['dc_waf_eq0']:4.2f}[1s:{aud['dc_waf_ge0']:4.2f}] | "
            f"SN+BAO q0={q_bao:+.3f}(dc0={dc_bao:4.2f}) | "
            f"SN+BAO+CMB q0={lap['q0']:+.3f}±{lap['sig_q0']:.3f} dc0={dc_j0:5.2f}({np.sqrt(dc_j0):3.1f}s) dc178={dc_j178:5.2f}({np.sqrt(dc_j178):3.1f}s) "
            f"IS[ESS={is_r['ess']:.0f}]: q0={is_r['q0']:+.3f}±{is_r['sig_q0']:.3f} P(>0)={is_r['P_q0_pos']:.4f}"
        )

    # Assert exact Reviewer Request 3 reproduction on DES SF: wCDM ~106, w0wa(wa>=-3) ~2.8, w0wa(free) <0.1!
    sf_aud = des_p1["SF (sSFR>-10.5, P>0.99)"][1]
    assert 104.0 < sf_aud["dc_wcdm"] < 109.0 and 2.5 < sf_aud["dc_wa3_eq0"] < 3.1 and sf_aud["dc_waf_eq0"] < 0.10
    # Assert age-matched subsamples strongly reject Son+25 q0=+0.178 and favor q0<0 in Joint SN+BAO+CMB w0waCDM
    for k_chk in ("Matched t_host ~ 2.9 Gyr", "Matched C14 t_prog ~ 1.8", "Matched W26 t_prog ~ 1.0", "Matched Exp-tau t_host ~ 2.5"):
        assert des_p1[k_chk][4] > 9.0 and des_p1[k_chk][5] > 20.0 and des_p1[k_chk][6]["P_q0_pos"] < 0.005

    print("  --- 2C. Cosmology-Free Full-Covariance Differential Test: Quiescent vs Age-Matched Coeval ---")
    mu_ref = mu_theory_w0wa(des["zHD"], des["zHEL"], 0.330, -1.0, 0.0)
    for cname, cmask in [
        ("Matched t_host ~ 2.9 Gyr", m_th_match),
        ("Matched C14 t_prog ~ 1.8", m_c14_match),
        ("Starburst (sSFR > -9.5)", p99 & (ssfr_d > -9.5)),
    ]:
        m_c = cmask & (~m_quiesc)
        u = np.where(m_c | m_quiesc)[0]
        qf = m_quiesc[u].astype(np.float64)
        zu = des["zHD"][u]
        cf = linalg.cho_factor(cov_des[np.ix_(u, u)], lower=True)
        # BBC GLS: HR = a0 + a1*z + b0*Q + b1*(z*Q)
        X_bbc = np.column_stack([np.ones(len(u)), zu, qf, zu * qf])
        CiX_bbc = linalg.cho_solve(cf, X_bbc)
        cov_b_bbc = linalg.inv(X_bbc.T @ CiX_bbc)
        b_bbc = cov_b_bbc @ (CiX_bbc.T @ (des["MU"][u] - mu_ref[u]))
        se_bbc = float(np.sqrt(cov_b_bbc[3, 3]))
        # RAW SALT3 free-(alpha, beta) GLS: mB - mu_ref = a0 + a1*z + b0*Q + b1*(z*Q) - alpha*x1 + beta*c
        X_raw = np.column_stack([np.ones(len(u)), zu, qf, zu * qf, -des["x1"][u], des["c"][u]])
        CiX_raw = linalg.cho_solve(cf, X_raw)
        cov_b_raw = linalg.inv(X_raw.T @ CiX_raw)
        b_raw = cov_b_raw @ (CiX_raw.T @ (des["mB"][u] - mu_ref[u]))
        se_raw = float(np.sqrt(cov_b_raw[3, 3]))

        d_sth = float(np.polyfit(zu[qf == 1], th_del[u][qf == 1], 1)[0] - np.polyfit(zu[qf == 0], th_del[u][qf == 0], 1)[0])
        d_stp = float(np.polyfit(zu[qf == 1], tpm_c14[u][qf == 1], 1)[0] - np.polyfit(zu[qf == 0], tpm_c14[u][qf == 0], 1)[0])
        pred_h = -0.030 * d_sth
        pred_p = -0.030 * d_stp
        s_imp = float(b_bbc[3] / d_sth)
        se_imp = float(se_bbc / abs(d_sth))
        print(
            f"    Q vs {cname:24s} (N_c={int(np.sum(qf==0)):3d},N_q={int(np.sum(qf==1)):3d}) | "
            f"d(dAge/dz)={d_sth:+.2f}(host)/{d_stp:+.2f}(C14) | Son25 pred b1={pred_h:+.4f}/{pred_p:+.4f} mag/z | "
            f"OBS BBC b1={b_bbc[3]:+.4f}±{se_bbc:.4f} ({(b_bbc[3]-pred_h)/se_bbc:+.1f}s/{(b_bbc[3]-pred_p)/se_bbc:+.1f}s, s_imp={s_imp:+.4f}±{se_imp:.4f}) | "
            f"RAW free-(a,b) b1={b_raw[3]:+.4f}±{se_raw:.4f} ({(b_raw[3]-pred_h)/se_raw:+.1f}s)"
        )
        assert (b_bbc[3] - pred_h) / se_bbc < -3.9 and (b_raw[3] - pred_h) / se_raw < -3.5

    print("  --- 2D. Direct Comparison with Son et al. (2025, Sec. 5 & Fig. 10): 0.05<z<0.40 Young + 0.60<=z<=0.80 All ---")
    # 1. Exact Pantheon+ x (G11+R19) young (<4.5 Gyr) at 0.05<z<0.40 + all Pantheon+ at 0.60<=z<=0.80
    lo_vz_m = (vz["z"] > 0.05) & (vz["z"] < 0.40) & (vz["age"] < 4.5)
    lo_pp_idx = vz["idxs"][lo_vz_m]
    hi_pp_idx = np.where((pp["zHD"] >= 0.60) & (pp["zHD"] <= 0.80))[0]
    comb_pp = np.concatenate([lo_pp_idx, hi_pp_idx])
    print(f"    Pantheon+ x (G11+R19) window: low-z young (<4.5 Gyr) N={len(lo_pp_idx)} (mean Age={np.mean(vz['age'][lo_vz_m]):.2f} Gyr) + high-z all N={len(hi_pp_idx)} (total N={len(comb_pp)})")
    hf = pp["zHD"] > 0.01
    mu_l_pp = mu_theory_w0wa(pp["zHD"], pp["zHEL"], 0.30, -1.0, 0.0)
    mu_w_pp = mu_theory_w0wa(pp["zHD"], pp["zHEL"], 0.35, -0.42, -1.75)
    cf_hf_pp = linalg.cho_factor(cov_pp[np.ix_(hf, hf)], lower=True)
    o_hf_pp = np.ones(int(np.sum(hf)))
    s11_hf_pp = float(np.dot(o_hf_pp, linalg.cho_solve(cf_hf_pp, o_hf_pp)))
    C_cpp = cov_pp[np.ix_(comb_pp, comb_pp)]
    cf_cpp = linalg.cho_factor(C_cpp, lower=True)
    for tag, mu_v in [
        ("Pantheon+ BBC", pp["MU_SH0ES"]),
        ("Pantheon+ RAW SALT2 (no mass step)", pp["mB"] + 0.1475 * pp["x1"] - 3.0922 * pp["c"] + 19.30),
    ]:
        M0_f = float(np.dot(o_hf_pp, linalg.cho_solve(cf_hf_pp, mu_v[hf] - mu_l_pp[hf])) / s11_hf_pp)
        off_lo = float(np.mean(mu_v[lo_pp_idx] - mu_l_pp[lo_pp_idx]) - M0_f)
        sn_c = ExactSubsetSN(pp["zHD"][comb_pp], pp["zHEL"][comb_pp], mu_v[comb_pp], C_cpp)
        dc_marg = sn_c.chi2(0.35, -0.42, -1.75) - sn_c.chi2(0.30, -1.0, 0.0)
        rl_fix = (mu_v[comb_pp] - M0_f - 0.146) - mu_l_pp[comb_pp]
        rw_fix = (mu_v[comb_pp] - M0_f - 0.146) - mu_w_pp[comb_pp]
        dc_fix = float(rw_fix @ linalg.cho_solve(cf_cpp, rw_fix) - rl_fix @ linalg.cho_solve(cf_cpp, rl_fix))
        lap_c = fit_joint_w0wa_laplace(sn_c)
        print(f"      {tag:34s} | actual low-z offset={off_lo:+.4f} mag | M0-marg dchi2[w0wa-LCDM]={dc_marg:+.2f} (Om_SN={lap_c['Om_sn']:.4f}±{lap_c['sig_Om_sn']:.4f}, Joint q0={lap_c['q0']:+.3f}±{lap_c['sig_q0']:.3f}) | FIXED -0.146 offset dchi2={dc_fix:+.2f}")

    # 2. Exact DES-Dovekie reproduction of Son+25 Fig. 10 window (low-z 0.05<z<0.40 matched to high-z 0.60<=z<=0.80 mean age 3.19 Gyr)
    des_hi_all = np.where(p99_v & (z_d >= 0.60) & (z_d <= 0.80))[0]
    t_hi_des = float(np.mean(th_del[des_hi_all]))
    des_lo_cand = list(np.where(p99_v & (z_d > 0.05) & (z_d < 0.40) & (th_del < 5.5))[0])
    while len(des_lo_cand) > 20 and abs(float(np.mean(th_del[des_lo_cand])) - t_hi_des) > 0.02:
        if float(np.mean(th_del[des_lo_cand])) < t_hi_des:
            des_lo_cand.pop(int(np.argmin(th_del[des_lo_cand])))
        else:
            des_lo_cand.pop(int(np.argmax(th_del[des_lo_cand])))
    des_lo_ex = np.array(des_lo_cand, dtype=np.int64)
    comb_des = np.concatenate([des_lo_ex, des_hi_all])
    C_cdes = cov_des[np.ix_(comb_des, comb_des)]
    cf_cdes = linalg.cho_factor(C_cdes, lower=True)
    mu_l_des = mu_theory_w0wa(des["zHD"], des["zHEL"], 0.30, -1.0, 0.0)
    mu_w_des = mu_theory_w0wa(des["zHD"], des["zHEL"], 0.35, -0.42, -1.75)
    mu_raw_des = des["mB"] + float(c_des[1]) * des["x1"] - float(c_des[2]) * des["c"] + float(c_des[0])
    cf_des_all = linalg.cho_factor(cov_des, lower=True)
    o_des_all = np.ones(1820)
    s11_des_all = float(np.dot(o_des_all, linalg.cho_solve(cf_des_all, o_des_all)))
    print(f"    DES-Dovekie exact Son+25 window: low-z matched N={len(des_lo_ex)} (mean t_host={np.mean(th_del[des_lo_ex]):.3f} Gyr) + high-z all N={len(des_hi_all)} (mean t_host={t_hi_des:.3f} Gyr, total N={len(comb_des)})")
    for tag, mu_v in [("DES-Dovekie BBC", des["MU"]), ("DES-Dovekie RAW SALT3", mu_raw_des)]:
        M0_f = float(np.dot(o_des_all, linalg.cho_solve(cf_des_all, mu_v - mu_l_des)) / s11_des_all)
        off_lo = float(np.mean(mu_v[des_lo_ex] - mu_l_des[des_lo_ex]) - M0_f)
        sn_c = ExactSubsetSN(des["zHD"][comb_des], des["zHEL"][comb_des], mu_v[comb_des], C_cdes)
        dc_marg = sn_c.chi2(0.35, -0.42, -1.75) - sn_c.chi2(0.30, -1.0, 0.0)
        rl_fix = (mu_v[comb_des] - M0_f - 0.146) - mu_l_des[comb_des]
        rw_fix = (mu_v[comb_des] - M0_f - 0.146) - mu_w_des[comb_des]
        dc_fix = float(rw_fix @ linalg.cho_solve(cf_cdes, rw_fix) - rl_fix @ linalg.cho_solve(cf_cdes, rl_fix))
        lap_c = fit_joint_w0wa_laplace(sn_c)
        print(f"      {tag:34s} | actual low-z offset={off_lo:+.4f} mag | M0-marg dchi2[w0wa-LCDM]={dc_marg:+.2f} (Om_SN={lap_c['Om_sn']:.4f}±{lap_c['sig_Om_sn']:.4f}, Joint q0={lap_c['q0']:+.3f}±{lap_c['sig_q0']:.3f}) | FIXED -0.146 offset dchi2={dc_fix:+.2f}")
        if tag == "DES-Dovekie BBC":
            assert dc_marg > 20.0 and dc_fix < -300.0

    print("  --- 2E. DES-Dovekie Mass-Step-Removed BBC & RAW SALT3 (No BBC, No Mass Step, No R_V) ---")
    for name, _ in des_2e_subs:
        nm, rw = res_2e[name]
        print(
            f"    {name:28s} | NoMassBBC: Om={nm['Om_sn']:.4f} q0={nm['q0']:+.3f}±{nm['sig_q0']:.3f} | "
            f"RAW SALT3: Om={rw['Om_sn']:.4f}±{rw['sig_Om_sn']:.4f} q0={rw['q0']:+.3f}"
        )

    print("  --- 2F. Pantheon+ (zHD > 0.01, N=1590) Coeval Proxies (Full Model-Family + RAW SALT2) ---")
    for name, _ in pp_subs:
        n_sub, b_r, aud, q_bao, dc_bao, dc_j0, r_r = res_2f[name]
        print(
            f"    {name:30s} (N={n_sub:4d}) | BBC Om={b_r['Om_sn']:.4f}±{b_r['sig_Om_sn']:.4f} | "
            f"SN dc(q0=0): LCDM={aud['dc_lcdm']:5.1f} wCDM={aud['dc_wcdm']:5.1f}({aud['sig_wcdm']:4.1f}s) "
            f"w0wa3={aud['dc_wa3_eq0']:5.2f}[1s:{aud['dc_wa3_ge0']:5.2f}] w0waF={aud['dc_waf_eq0']:4.2f}[1s:{aud['dc_waf_ge0']:4.2f}] | "
            f"SN+BAO q0={q_bao:+.3f}(dc0={dc_bao:5.2f}) | SN+BAO+CMB w0={b_r['w0']:+.3f} q0={b_r['q0']:+.3f}±{b_r['sig_q0']:.3f}(dc0={dc_j0:5.2f}) | "
            f"RAW SALT2: Om={r_r['Om_sn']:.4f} q0={r_r['q0']:+.3f}"
        )
        assert b_r["q0"] < -0.15

    # =========================================================================
    # SECTION 3: PILLAR 2 — Simultaneous Non-Linear Standardization + Propagation
    # =========================================================================
    print("\n[SECTION 3] PILLAR 2: Simultaneous Non-Linear Standardization (ZTF DR2, DES-Dovekie, Pantheon+)")
    print("  --- 3A. ZTF SN Ia DR2 Volume-Limited (z <= 0.06, N=883, Zero Malmquist Bias) ---")
    ztf_configs = [
        ("Joint Linear-a + b(M_*) + gmass + lgz", None, False, True, ("gmass", "lgz")),
        ("Joint Broken-a + b(M_*) + gmass + lgz", None, True, True, ("gmass", "lgz")),
        ("Joint Broken-a + b(M_*) + gM + lM + lgz", None, True, True, ("gmass", "lmass", "lgz")),
        ("Dust-free BLUE (c<0) Broken-a + gM + lgz", ztf["c"] < 0, True, False, ("gmass", "lgz")),
        ("Dustless OUTSKIRTS (dDLR>1.5) Broken-a", ztf["ddlr"] > 1.5, True, False, ("gmass", "lgz")),
        ("BLUE + OUTSKIRTS (c<0, dDLR>1.0) Brk-a", (ztf["c"] < 0) & (ztf["ddlr"] > 1.0), True, False, ("gmass", "lgz")),
        ("High-M BLUE (M>=10, c<0) Broken-a + lgz", (ztf["gmass"] >= 10.0) & (ztf["c"] < 0), True, False, ("lgz",)),
        ("High-x1 BLUE (x1>-0.5, c<0) Lin-a+gM+lgz", (ztf["x1"] > -0.5) & (ztf["c"] < 0), False, False, ("gmass", "lgz")),
    ]
    ztf_res = {}
    for lbl, m, ba, sb, trs in ztf_configs:
        r = fit_ztf_simultaneous(ztf, mask=m, broken_alpha=ba, split_beta_mass=sb, tracers=trs)
        ztf_res[lbl] = r
        v, e = r["val"], r["err"]
        parts = [f"N={r['N']:3d}", f"sint={r['sig_int']:.4f}"]
        if ba:
            parts.append(f"da={r['da']:+.3f}±{r['se_da']:.3f}")
        parts.append(f"b={v['b_LM']:.2f}/{v['b_HM']:.2f}" if sb else f"b={v['beta']:.2f}±{e['beta']:.2f}")
        for tr in trs:
            parts.append(f"g_{tr}={v['g_'+tr]:+.4f}±{e['g_'+tr]:.4f}({v['g_'+tr]/e['g_'+tr]:+.1f}s)")
        print(f"    {lbl:42s} | " + " | ".join(parts))

    assert ztf_res["Joint Broken-a + b(M_*) + gmass + lgz"]["val"]["g_lgz"] > 0.08
    assert ztf_res["Dust-free BLUE (c<0) Broken-a + gM + lgz"]["val"]["g_lgz"] > 0.07
    assert ztf_res["High-M BLUE (M>=10, c<0) Broken-a + lgz"]["val"]["g_lgz"] > 0.08

    print("  --- 3B. DES-Dovekie (P_Ia>0.99, N=1619) & Pantheon+ (N=1590/1469) Simultaneous Standardization ---")
    i99 = np.where(p99)[0]
    cov_99 = cov_des[np.ix_(i99, i99)]
    hm_99 = des["HOST_LOGMASS"][i99] >= 10.0
    sf_99 = des["HOST_LOGsSFR"][i99] > -10.5
    lxq_99 = (des["x1"][i99] < -0.5) & (~sf_99)

    r_des_base = fit_bbc_nonlinear_joint(des["zHD"][i99], des["zHEL"][i99], des["MU"][i99], des["x1"][i99], des["c"][i99], hm_99, cov_99)
    r_des_full = fit_bbc_nonlinear_joint(des["zHD"][i99], des["zHEL"][i99], des["MU"][i99], des["x1"][i99], des["c"][i99], hm_99, cov_99, ssfr_flag=sf_99, broken_alpha=True, split_beta=True)
    r_des_lxq = fit_bbc_nonlinear_joint(des["zHD"][i99], des["zHEL"][i99], des["MU"][i99], des["x1"][i99], des["c"][i99], hm_99, cov_99, broken_alpha=True, split_beta=True, lowx1q_flag=lxq_99)
    print(f"    DES BBC Baseline (Lin-a, single-b, M_*)   | chi2={r_des_base['chi2_sn']:.2f} | w0={r_des_base['w0']:+.3f} wa={r_des_base['wa']:+.3f} q0={r_des_base['q0']:+.3f}")
    print(f"    DES BBC Broken-a + b(M_*) + M_* + sSFR    | chi2={r_des_full['chi2_sn']:.2f} (dchi2={r_des_full['chi2_sn']-r_des_base['chi2_sn']:+.2f}) | da={r_des_full['da_diff']:+.3f}±{r_des_full['se_da_diff']:.3f} | gSF={r_des_full['th']['gSF']:+.4f}±{r_des_full['se']['gSF']:.4f} | w0={r_des_full['w0']:+.3f} q0={r_des_full['q0']:+.3f}")
    print(f"    DES BBC Broken-a + b(M_*) + M_* + lowx1Q  | chi2={r_des_lxq['chi2_sn']:.2f} (dchi2={r_des_lxq['chi2_sn']-r_des_base['chi2_sn']:+.2f}) | glQ={r_des_lxq['th']['glQ']:+.4f}±{r_des_lxq['se']['glQ']:.4f} | w0={r_des_lxq['w0']:+.3f} q0={r_des_lxq['q0']:+.3f}")

    for lbl, sub_m, ba, sb in [
        ("DES RAW SALT3 Full (Brk-a + b(M_*)+M+sSFR)", p99, True, True),
        ("DES RAW SALT3 BLUE (c<0, P>0.99)", p99 & (des["c"] < 0), True, False),
        ("DES RAW SALT3 BLUE+OUTSKIRTS (c<0, dDLR>1)", p99 & (des["c"] < 0) & (des["HOST_DDLR"] > 1.0), True, False),
    ]:
        ii = np.where(sub_m)[0]
        r = fit_raw_salt_eiv_psd(
            des["zHD"][ii], des["zHEL"][ii], des["mB"][ii], des["mBERR"][ii],
            des["x1"][ii], des["x1ERR"][ii], des["c"][ii], des["cERR"][ii],
            des["COV_x1_c"][ii], des["COV_x1_x0"][ii], des["COV_c_x0"][ii], des["x0"][ii],
            des["HOST_LOGMASS"][ii] >= 10.0, ssfr_flag=(des["HOST_LOGsSFR"][ii] > -10.5),
            broken_alpha=ba, split_beta=sb,
        )
        v, e = r["val"], r["err"]
        b_s = f"db={r['db']:+.2f}±{r['se_db']:.2f}" if sb else f"b={v['beta']:.2f}±{e['beta']:.2f}"
        print(f"    {lbl:44s} (N={r['N']:4d}) | Om={v['Om']:.4f} | da={r['da']:+.3f}±{r['se_da']:.3f} | {b_s} | gM={v['gM']:+.4f}±{e['gM']:.4f} | gSF={v['gSF']:+.4f}±{e['gSF']:.4f} | sint={r['sint']:.4f}")

    pp_vm = pp_hf["HOST_LOGMASS"] > 7.01
    ii_p = np.where(pp_vm)[0]
    r_pp_lin = fit_raw_salt_eiv_psd(
        pp_hf["zHD"][ii_p], pp_hf["zHEL"][ii_p], pp_hf["mB"][ii_p], pp_hf["mBERR"][ii_p],
        pp_hf["x1"][ii_p], pp_hf["x1ERR"][ii_p], pp_hf["c"][ii_p], pp_hf["cERR"][ii_p],
        pp_hf["COV_x1_c"][ii_p], pp_hf["COV_x1_x0"][ii_p], pp_hf["COV_c_x0"][ii_p], pp_hf["x0"][ii_p],
        pp_hf["HOST_LOGMASS"][ii_p] >= 10.0, broken_alpha=False, split_beta=False,
    )
    r_pp_brk = fit_raw_salt_eiv_psd(
        pp_hf["zHD"][ii_p], pp_hf["zHEL"][ii_p], pp_hf["mB"][ii_p], pp_hf["mBERR"][ii_p],
        pp_hf["x1"][ii_p], pp_hf["x1ERR"][ii_p], pp_hf["c"][ii_p], pp_hf["cERR"][ii_p],
        pp_hf["COV_x1_c"][ii_p], pp_hf["COV_x1_x0"][ii_p], pp_hf["COV_c_x0"][ii_p], pp_hf["x0"][ii_p],
        pp_hf["HOST_LOGMASS"][ii_p] >= 10.0, broken_alpha=True, split_beta=True,
    )
    print(f"    Pantheon+ RAW SALT2 (N={r_pp_brk['N']}): Linear->Brk-a+b(M_*) d(-2lnL)={r_pp_brk['m2ll']-r_pp_lin['m2ll']:+.1f} | da={r_pp_brk['da']:+.3f}±{r_pp_brk['se_da']:.3f} | db={r_pp_brk['db']:+.2f}±{r_pp_brk['se_db']:.2f} | gM={r_pp_brk['val']['gM']:+.4f}±{r_pp_brk['err']['gM']:.4f}")
    r_pp_bbc_lin = fit_bbc_nonlinear_joint(pp_hf["zHD"], pp_hf["zHEL"], pp_hf["MU_SH0ES"], pp_hf["x1"], pp_hf["c"], pp_hf["HOST_LOGMASS"] >= 10.0, cov_hf, broken_alpha=False)
    r_pp_bbc_brk = fit_bbc_nonlinear_joint(pp_hf["zHD"], pp_hf["zHEL"], pp_hf["MU_SH0ES"], pp_hf["x1"], pp_hf["c"], pp_hf["HOST_LOGMASS"] >= 10.0, cov_hf, broken_alpha=True)
    print(f"    Pantheon+ BBC (N=1590) Broken-a shift: da={r_pp_bbc_brk['da_diff']:+.3f}±{r_pp_bbc_brk['se_da_diff']:.3f}, dw0={r_pp_bbc_brk['w0']-r_pp_bbc_lin['w0']:+.3f}, dwa={r_pp_bbc_brk['wa']-r_pp_bbc_lin['wa']:+.3f}, dq0={r_pp_bbc_brk['q0']-r_pp_bbc_lin['q0']:+.3f}")

    print("  --- 3C. Cosmological Propagation via Nicolas+21 Prompt Fraction (Delta f_young(z=1) = +0.354) ---")
    f_nic = lambda z: 1.0 / (1.0 + 0.87 * (1.0 + z) ** (-2.8))
    df1 = f_nic(1.0) - f_nic(0.0)
    g_des_sf = r_des_full["th"]["gSF"]
    g_ztf_blue = ztf_res["Dust-free BLUE (c<0) Broken-a + gM + lgz"]["val"]["g_lgz"]
    g_ztf_hm = ztf_res["High-M BLUE (M>=10, c<0) Broken-a + lgz"]["val"]["g_lgz"]
    for ds_name, zH, zHe, mu_v, C_v in [
        ("DES-Dovekie", des["zHD"], des["zHEL"], des["MU"], cov_des),
        ("Pantheon+", pp_hf["zHD"], pp_hf["zHEL"], pp_hf["MU_SH0ES"], cov_hf),
    ]:
        df_z = f_nic(zH) - f_nic(0.0)
        b_f = fit_joint_w0wa_laplace(ExactSubsetSN(zH, zHe, mu_v, C_v))
        for tag, gam in [
            ("DES sim BBC sSFR", g_des_sf),
            ("ZTF blue local (g-z)", g_ztf_blue),
            ("ZTF high-M blue local (g-z)", g_ztf_hm),
        ]:
            cf = fit_joint_w0wa_laplace(ExactSubsetSN(zH, zHe, mu_v - gam * df_z, C_v))
            print(f"    {ds_name:11s} + {tag:27s} (g={gam:+.4f}, dmu(1)={gam*df1:+.4f}): dw0={cf['w0']-b_f['w0']:+.4f}, dwa={cf['wa']-b_f['wa']:+.4f}, q0={cf['q0']:+.4f}±{cf['sig_q0']:.4f} ({-cf['q0']/cf['sig_q0']:.1f}s acc)")
            assert cf["q0"] < -0.20

    # =========================================================================
    # SECTION 4: PILLAR 3 — Forensic Audit of Sah, Rameez & Sarkar (2026, 2606.09650)
    # =========================================================================
    print("\n[SECTION 4] PILLAR 3: Forensic Audit of Sah, Rameez & Sarkar (2026, arXiv:2606.09650)")
    son25_corr = 0.030 * cs_son25(pp["zHEL"])
    emp_corr = (0.0181 / 0.1622) * son25_corr

    print("  --- 4A. Analysis C1 (Appendix A, Table 2) Exact Reproduction Across All 4 Frames ---")
    for fr in ["zHEL", "zLG", "zCMB", "zHD"]:
        c_bug = fit_c1_spectral(pp, cov_pp, frame=fr, revb=True, age_corr=None)
        c_son = fit_c1_spectral(pp, cov_pp, frame=fr, revb=True, age_corr=son25_corr)
        c_std = fit_c1_spectral(pp, cov_pp, frame=fr, revb=False, age_corr=None)
        c_emp = fit_c1_spectral(pp, cov_pp, frame=fr, revb=False, age_corr=emp_corr)
        print(f"    {fr:4s} (N={c_bug['N']}): Sah+26(REVB=T) qm={c_bug['qm']:+.4f} -> +Son25={c_son['qm']:+.4f} | Std BBC(REVB=F)={c_std['qm']:+.4f} -> +Emp={c_emp['qm']:+.4f}")
        assert c_emp["qm"] < -0.30

    print("  --- 4B. Analysis C2 (Main Text Table 1) Exact Rank-14+CID Woodbury Audit & Sign-Bug Waterfall ---")
    c2_table1_targets = {"zHD": (-0.14, +0.21), "zCMB": (-0.03, +0.32), "zHEL": (+0.01, +0.35), "zLG": (-0.04, +0.31)}
    for fr in ["zHD", "zCMB", "zHEL", "zLG"]:
        print(f"    Frame {fr} (0.00937 < z_hel < 0.8, N=1547):")
        r1 = fit_c2_woodbury(pp, decomp, idx_lane, frame=fr, bias_mode="revb_bug", age_corr=None, verify_grad=(fr == "zHD"))
        e1 = profile_c2_qm_se(pp, decomp, idx_lane, r1, frame=fr, bias_mode="revb_bug", age_corr=None)
        r2 = fit_c2_woodbury(pp, decomp, idx_lane, frame=fr, bias_mode="revb_bug", age_corr=son25_corr, init_p=r1["p_opt"])
        e2 = profile_c2_qm_se(pp, decomp, idx_lane, r2, frame=fr, bias_mode="revb_bug", age_corr=son25_corr)
        r3 = fit_c2_woodbury(pp, decomp, idx_lane, frame=fr, bias_mode="raw", age_corr=None)
        e3 = profile_c2_qm_se(pp, decomp, idx_lane, r3, frame=fr, bias_mode="raw", age_corr=None)
        r5 = fit_c2_woodbury(pp, decomp, idx_lane, frame=fr, bias_mode="raw", age_corr=None, z_evol_xc=True, host_mass_step=True, init_p=r3["p_opt"], verify_grad=(fr == "zHD"))
        r6 = fit_c2_woodbury(pp, decomp, idx_lane, frame=fr, bias_mode="raw", age_corr=emp_corr, z_evol_xc=True, host_mass_step=True, init_p=r5["p_opt"])
        r8 = fit_c2_woodbury(pp, decomp, idx_lane, frame=fr, bias_mode="bbc", age_corr=None, z_evol_xc=True)
        r9 = fit_c2_woodbury(pp, decomp, idx_lane, frame=fr, bias_mode="bbc", age_corr=emp_corr, z_evol_xc=True, init_p=r8["p_opt"])
        e9 = profile_c2_qm_se(pp, decomp, idx_lane, r9, frame=fr, bias_mode="bbc", age_corr=emp_corr, z_evol_xc=True)
        r10 = fit_c2_woodbury(pp, decomp, idx_lane, frame=fr, bias_mode="bbc", age_corr=son25_corr, z_evol_xc=True, init_p=r9["p_opt"])

        print(f"      1. Sah+26 BUG (mB+biasCor) base    : qm={r1['qm']:+.4f}[-{e1[0]:.3f}/+{e1[1]:.3f}] qd={r1['qd']:+6.2f} S={r1['S']:.4f} sM={r1['sM']:.3f} m2ll={r1['m2ll']:7.1f}")
        print(f"      2. Sah+26 BUG (mB+biasCor) + Son25 : qm={r2['qm']:+.4f}[-{e2[0]:.3f}/+{e2[1]:.3f}] qd={r2['qd']:+6.2f} S={r2['S']:.4f} sM={r2['sM']:.3f} m2ll={r2['m2ll']:7.1f}")
        print(f"      3. FIXED RAW  (true mB)    base    : qm={r3['qm']:+.4f}[-{e3[0]:.3f}/+{e3[1]:.3f}] sM={r3['sM']:.3f} m2ll={r3['m2ll']:7.1f} (d[-2lnL]={r3['m2ll']-r1['m2ll']:+.1f})")
        print(f"      5. FIXED RAW  + z-evol + HM base   : qm={r5['qm']:+.4f} sM={r5['sM']:.3f} gM={r5['gamma_M']:+.4f} m2ll={r5['m2ll']:7.1f} (d[-2lnL]={r5['m2ll']-r1['m2ll']:+.1f})")
        print(f"      6. FIXED RAW  + z-evol + HM + Emp  : qm={r6['qm']:+.4f} m2ll={r6['m2ll']:7.1f}")
        print(f"      8. BBC-CORR (mB-biasCor)+z-evol    : qm={r8['qm']:+.4f} sM={r8['sM']:.3f} m2ll={r8['m2ll']:7.1f} (d[-2lnL]={r8['m2ll']-r1['m2ll']:+.1f})")
        print(f"      9. BBC-CORR + z-evol + Emp         : qm={r9['qm']:+.4f}[-{e9[0]:.3f}/+{e9[1]:.3f}] ({-r9['qm']/e9[1]:.1f}s acc)")
        print(f"     10. BBC-CORR + z-evol + Son25       : qm={r10['qm']:+.4f} (STILL accelerating even w/ Son+25!)")

        t_base, t_son = c2_table1_targets[fr]
        assert abs(r1["qm"] - t_base) < 0.015 and abs(r2["qm"] - t_son) < 0.015
        assert (r3["m2ll"] - r1["m2ll"]) < -300.0
        assert (r8["m2ll"] - r1["m2ll"]) < -420.0
        assert r9["qm"] < -0.40 and r10["qm"] < -0.10

    print("  --- 4C. Cosmographic Truncation (taylor3 vs y3 vs flat LCDM, C2 zHD monopole, BBC+z-evol) ---")
    for mdl in ["taylor3", "y3", "lcdm"]:
        rm = fit_c2_woodbury(pp, decomp, idx_lane, frame="zHD", bias_mode="bbc", with_dipole=False, z_evol_xc=True, model=mdl)
        em = profile_c2_qm_se(pp, decomp, idx_lane, rm, frame="zHD", bias_mode="bbc", with_dipole=False, z_evol_xc=True, model=mdl)
        print(f"    C2 monopole {mdl:8s}: qm={rm['qm']:+.4f}[-{em[0]:.3f}/+{em[1]:.3f}], j0/Om={rm.get('j0', rm.get('Om')):+.4f}, m2ll={rm['m2ll']:.2f}")

    # =========================================================================
    # SECTION 5: PILLAR 4 — Free-Scatter Kelly (2007) LINMIX Audit of Chung+26
    #            Fig. 1 (Exact Sample & Error Inputs) & HR_young(z) Transfer
    # =========================================================================
    print("\n[SECTION 5] PILLAR 4: Free-Scatter LINMIX Audit of Chung+26 Fig. 1 & Chung+25/Park+26 HR_young(z)")
    c26 = load_chung26_fig1(pp, cov_pp)
    N_c26 = len(c26["z"])
    p1_m, p2_m, p4_m = c26["in_p1"], c26["in_p2"], c26["in_p4"]
    both_m = p1_m & p2_m
    hi_m = p2_m & (~p4_m)
    print(f"  --- 5A. Provenance & Algebraic Verification of Chung+26 Fig. 1 Inputs (N_union={N_c26}, P1={p1_m.sum()}, P2/P3={p2_m.sum()}, P4={p4_m.sum()}, High-z={hi_m.sum()}) ---")
    assert N_c26 == 196 and int(p1_m.sum()) == 195 and int(p2_m.sum()) == 195 and int(p4_m.sum()) == 100 and int(hi_m.sum()) == 95

    # Validate 7 published preview rows from Chung+25 (2411.05299, Tables 1-2)
    c25_ref = {"762": (6.96, 3.77), "1032": (8.21, 4.23), "1253": (6.46, 3.56),
               "1371": (7.34, 1.24), "1580": (6.70, 1.57), "1688": (3.23, 1.13), "1794": (2.48, 0.92)}
    cid_to_i = {c: i for i, c in enumerate(c26["cids"])}
    max_da = max(abs(c26["age"][cid_to_i[c]] - v[0]) for c, v in c25_ref.items())
    max_dsa = max(abs(c26["age_err"][cid_to_i[c]] - v[1]) for c, v in c25_ref.items())
    std_hr1 = float(np.std(c26["hr_p1"][both_m] - c26["hr_bbc_pp"][both_m]))
    std_hr2 = float(np.std(c26["hr_p2"][both_m] - c26["hr_raw_pp"][both_m]))
    diff23_sq = c26["shr_p2"][p2_m] ** 2 - c26["shr_p3"][p2_m] ** 2
    ca_p2 = c26["covadd"][p2_m]
    r_covadd = float(np.corrcoef(diff23_sq, ca_p2)[0, 1])
    med_covadd_res = float(np.median(np.abs(diff23_sq - ca_p2)))
    frac_zero_ca = float(np.mean(np.abs(diff23_sq) < 5e-4))
    pred_s2 = np.sqrt((1.0 + c26["covscale"]) * c26["raw_err"] ** 2 + 2.0 * (c26["vpec_err"] ** 2 + c26["sig_lens"] ** 2) + 2.0 * c26["covadd"])
    med_s2_res = float(np.median(np.abs(c26["shr_p2"][p2_m] - pred_s2[p2_m])))
    print(f"    Chung+25 Tables 1-2 (7 preview rows) match: max|dAge|={max_da:.3f} Gyr, max|d(sig_Age)|={max_dsa:.3f} Gyr")
    print(f"    Pantheon+ 196-SN monotonic CID match: std(HR_P1-HR_BBC)={std_hr1:.5f} mag, std(HR_P2-HR_RAW)={std_hr2:.5f} mag")
    print(f"    Exact Pantheon+ COVADD identity: corr(s_P2^2 - s_P3^2, biasCor_m_b_COVADD) = {r_covadd:.5f}, med|resid|={med_covadd_res:.6f} mag^2 ({100*frac_zero_ca:.1f}% zero)")
    print(f"    Input HR error scale: med(s_P2)={np.median(c26['shr_p2'][p2_m]):.4f} (med|s_P2-pred|={med_s2_res:.5f}, s_P2/sig_cov={np.median(c26['shr_p2'][p2_m]/c26['sig_cov'][p2_m]):.3f}x), "
          f"med(s_P3)={np.median(c26['shr_p3'][p2_m]):.4f} full-z / {np.median(c26['shr_p3'][p4_m]):.4f} narrow-z (s_P3/sig_stat={np.median(c26['shr_p3'][p2_m]/c26['sig_stat'][p2_m]):.3f}x; std(HR)={np.std(c26['hr_p2'][p2_m]):.4f}/{np.std(c26['hr_p2'][p4_m]):.4f})")
    print(f"    Exact Panel 4 z-boundary: P4 zHD in [{c26['z'][p4_m].min():.5f}, {c26['z'][p4_m].max():.5f}] (zHEL<={c26['zhel'][p4_m].max():.5f}) | high-z zHD >= {c26['z'][hi_m].min():.5f}")
    assert max_da < 0.015 and max_dsa < 0.015 and std_hr1 < 0.003 and std_hr2 < 0.003 and r_covadd > 0.999

    print("  --- 5B. Direct Free-Scatter Kelly (2007) LINMIX Reproduction of ALL 4 Panels of Chung+26 Fig. 1 ---")
    c26_panels = [
        ("Panel 1: 0.06<z<0.42 Pantheon+ BBC+mass", p1_m, c26["hr_p1"], c26["shr_p1"], -0.007, 0.011),
        ("Panel 2: 0.06<z<0.42 w/o mass",           p2_m, c26["hr_p2"], c26["shr_p2"], -0.022, 0.012),
        ("Panel 3: 0.06<z<0.42 w/o COVADD, w/o M",  p2_m, c26["hr_p2"], c26["shr_p3"], -0.024, 0.012),
        ("Panel 4: 0.06<z<0.20 w/o COVADD, w/o M",  p4_m, c26["hr_p2"], c26["shr_p3"], -0.034, 0.012),
    ]
    N_tot = len(vz["z"])
    narrow_v = (vz["z"] >= 0.06) & (vz["z"] <= 0.20)
    N_nar_v = int(np.sum(narrow_v))
    assert N_tot == 200 and N_nar_v == 101
    vz_lm_specs = [
        ("Orig VizieR full-z BBC+mass (sig_full)",    vz["age"], vz["age_err"], vz["hr_bbc"], vz["sig_full"]),
        ("Orig VizieR narrow-z BBC+mass (sig_strip)", vz["age"][narrow_v], vz["age_err"][narrow_v], vz["hr_bbc"][narrow_v], vz["sig_strip"][narrow_v]),
        ("Orig VizieR narrow-z RAW (sig_strip)",      vz["age"][narrow_v], vz["age_err"][narrow_v], vz["hr_raw"][narrow_v], vz["sig_strip"][narrow_v]),
    ]
    extra_lm = [
        ("Omitted P1-narrow: 0.06<z<0.20 BBC+mass (s1/s2)", p4_m, c26["hr_p1"], c26["shr_p1"]),
        ("Omitted P1-narrow: 0.06<z<0.20 BBC+mass (sig_cov)", p4_m, c26["hr_bbc_pp"], c26["sig_cov"]),
        ("Omitted P2-narrow: 0.06<z<0.20 w/o M + COVADD(s2)", p4_m, c26["hr_p2"], c26["shr_p2"]),
        ("P4 + TRUE sig_cov (0.06<z<0.20 w/o M, diag_cov)", p4_m, c26["hr_p2"], c26["sig_cov"]),
        ("P4 + TRUE sig_stat (0.06<z<0.20 w/o M, raw+vp+l)", p4_m, c26["hr_p2"], c26["sig_stat"]),
        ("Full-z BBC+mass (0.06<z<0.42, TRUE sig_cov)", p1_m, c26["hr_bbc_pp"], c26["sig_cov"]),
        ("Full-z w/o mass (0.06<z<0.42, TRUE sig_stat)", p2_m, c26["hr_p2"], c26["sig_stat"]),
        ("Omitted High-z (0.20<=z<0.42) BBC+mass (s1/s2)", p1_m & (~p4_m), c26["hr_p1"], c26["shr_p1"]),
        ("Omitted High-z (0.20<=z<0.42) w/o M (s3)", hi_m, c26["hr_p2"], c26["shr_p3"]),
        ("Omitted High-z (0.20<=z<0.42) w/o M (sig_stat)", hi_m, c26["hr_p2"], c26["sig_stat"]),
    ]
    lm_jobs = (
        [(("5B", lbl), c26["age"][mk], yv[mk], c26["age_err"][mk], syv[mk]) for lbl, mk, yv, syv, _, _ in c26_panels]
        + [(("5Bvz", lbl_v), xv, yv, sxv, syv) for lbl_v, xv, sxv, yv, syv in vz_lm_specs]
        + [(("5C", lbl), c26["age"][mk], yv[mk], c26["age_err"][mk], syv[mk]) for lbl, mk, yv, syv in extra_lm]
    )
    _P3186.clear()
    _P3186["lm_jobs"] = lm_jobs
    lm_all = {}
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as ex:
        for tag, lm_out in ex.map(_w_linmix_job, range(len(lm_jobs))):
            lm_all[tag] = lm_out
    _P3186.clear()

    p_lm_res = {}
    for lbl, mk, yv, syv, ref_b, ref_se in c26_panels:
        xv, sxv, ysub, sysub = c26["age"][mk], c26["age_err"][mk], yv[mk], syv[mk]
        lm = lm_all[("5B", lbl)]
        bmf, semf, simf, _, _ = eiv_fit_1d(xv, sxv, ysub, sysub, free_sint=True)
        b_ols = float(np.polyfit(xv, ysub, 1)[0])
        w_y = 1.0 / (sysub ** 2)
        xm = float(np.sum(w_y * xv) / np.sum(w_y)); ym = float(np.sum(w_y * ysub) / np.sum(w_y))
        b_wls = float(np.sum(w_y * (xv - xm) * (ysub - ym)) / np.sum(w_y * (xv - xm) ** 2))
        p_lm_res[lbl] = lm
        print(
            f"    {lbl:41s} (N={int(mk.sum()):3d}) | Chung+26: {ref_b:+.3f}±{ref_se:.3f} | "
            f"LINMIX(free si): {lm['mean']:+.4f}±{lm['std']:.4f} ({lm['mean']/lm['std']:+.2f}s, med={lm['med']:+.4f}, si_med={lm['sig_med']:.4f}, Rhat={lm['rhat']:.4f}) | "
            f"EIV-MLE: {bmf:+.4f}±{semf:.4f} (si={simf:.4f}) | OLS={b_ols:+.4f} WLS={b_wls:+.4f}"
        )
        assert lm["rhat"] < 1.02
    lm_p4 = p_lm_res["Panel 4: 0.06<z<0.20 w/o COVADD, w/o M"]
    assert abs(lm_p4["mean"] - (-0.034)) < 0.003 and abs(lm_p4["std"] - 0.012) < 0.002

    # Transparent comparison on original VizieR G11+R19 ages (N=200 / narrow-z N=101) with FREE-SCATTER LINMIX
    print(f"    Original VizieR G11+R19 (N={N_tot}, narrow-z N={N_nar_v}) free-scatter LINMIX comparison:")
    for lbl_v, xv, sxv, yv, syv in vz_lm_specs:
        lmv = lm_all[("5Bvz", lbl_v)]
        print(f"      {lbl_v:43s} (N={len(xv):3d}) | LINMIX(free si): {lmv['mean']:+.4f}±{lmv['std']:.4f} ({lmv['mean']/lmv['std']:+.2f}s, si_med={lmv['sig_med']:.4f}, Rhat={lmv['rhat']:.4f})")
        assert lmv["rhat"] < 1.02

    print("  --- 5C. Omitted Controls, True Error Models, Redshift-Split Refutation & EIV De-Attenuation on Chung+26 Sample ---")
    ex_res = {}
    for lbl, mk, yv, syv in extra_lm:
        xv, sxv, ysub, sysub = c26["age"][mk], c26["age_err"][mk], yv[mk], syv[mk]
        lm = lm_all[("5C", lbl)]
        b_ols = float(np.polyfit(xv, ysub, 1)[0])
        ex_res[lbl] = lm
        print(f"    {lbl:51s} (N={int(mk.sum()):3d}) | LINMIX: {lm['mean']:+.4f}±{lm['std']:.4f} ({lm['mean']/lm['std']:+.2f}s, si_med={lm['sig_med']:.4f}, Rhat={lm['rhat']:.4f}) | OLS={b_ols:+.4f}")
        assert lm["rhat"] < 1.02

    assert abs(ex_res["Omitted P1-narrow: 0.06<z<0.20 BBC+mass (s1/s2)"]["mean"] / ex_res["Omitted P1-narrow: 0.06<z<0.20 BBC+mass (s1/s2)"]["std"]) < 1.6
    assert abs(ex_res["Omitted High-z (0.20<=z<0.42) w/o M (s3)"]["mean"] / ex_res["Omitted High-z (0.20<=z<0.42) w/o M (s3)"]["std"]) < 1.0

    # Controlled free-scatter EIV MLE (controlling for z, mass-step, logM without R_V dust model)
    hm_c26 = (c26["logM"] >= 10.0).astype(float)
    print("    Controlled free-scatter EIV MLE (no R_V dust model) & blue/red color split:")
    for lbl, mk, yv, syv, ctrls in [
        ("Full-z (N=195) RAW s3 | z",               p2_m, c26["hr_p2"], c26["shr_p3"], [c26["z"]]),
        ("Full-z (N=195) RAW s3 | logM, z",         p2_m, c26["hr_p2"], c26["shr_p3"], [c26["logM"], c26["z"]]),
        ("Full-z (N=195) RAW sig_stat | z",         p2_m, c26["hr_p2"], c26["sig_stat"], [c26["z"]]),
        ("Full-z (N=195) RAW sig_stat | logM, z",   p2_m, c26["hr_p2"], c26["sig_stat"], [c26["logM"], c26["z"]]),
        ("Narrow-z (N=100) RAW s3 | mass-step",     p4_m, c26["hr_p2"], c26["shr_p3"], [hm_c26]),
        ("Narrow-z (N=100) RAW s3 | logM",          p4_m, c26["hr_p2"], c26["shr_p3"], [c26["logM"]]),
        ("Narrow-z (N=100) RAW sig_stat | mass-step", p4_m, c26["hr_p2"], c26["sig_stat"], [hm_c26]),
        ("Narrow-z (N=100) RAW sig_stat | logM",    p4_m, c26["hr_p2"], c26["sig_stat"], [c26["logM"]]),
        ("High-z (N=95) RAW sig_stat | z",          hi_m, c26["hr_p2"], c26["sig_stat"], [c26["z"]]),
        ("Narrow-z BLUE (c<0) RAW sig_stat",        p4_m & (c26["c"] < 0), c26["hr_p2"], c26["sig_stat"], None),
        ("Narrow-z RED (c>=0) RAW sig_stat",        p4_m & (c26["c"] >= 0), c26["hr_p2"], c26["sig_stat"], None),
    ]:
        cs_sub = None if ctrls is None else [cc[mk] for cc in ctrls]
        b_c, se_c, si_c, _, _ = eiv_fit_1d(c26["age"][mk], c26["age_err"][mk], yv[mk], syv[mk], free_sint=True, controls=cs_sub)
        print(f"      {lbl:44s} (N={int(mk.sum()):3d}) | EIV(free si): {b_c:+.4f}±{se_c:.4f} ({b_c/se_c:+.2f}s, si={si_c:.4f})")

    # Redshift-evolution & EIV predictor-noise diagnostics refuting Chung+26's 3-Gyr flattening claim
    d_age_hilo = float(np.mean(c26["age"][hi_m]) - np.mean(c26["age"][p4_m]))
    r_az_c26 = float(np.corrcoef(c26["age"][p2_m], c26["z"][p2_m])[0, 1])
    var_a_lo = float(np.var(c26["age"][p4_m])); ms2_lo = float(np.mean(c26["age_err"][p4_m] ** 2))
    var_a_hi = float(np.var(c26["age"][hi_m])); ms2_hi = float(np.mean(c26["age_err"][hi_m] ** 2))
    print(f"    Age-z evolution in Chung+26 N=195: <Age>(low-z)={np.mean(c26['age'][p4_m]):.2f} -> <Age>(high-z)={np.mean(c26['age'][hi_m]):.2f} Gyr (Delta={d_age_hilo:+.2f} Gyr, NOT -3 Gyr; corr(Age,z)={r_az_c26:+.3f})")
    print(f"    Broadband age-error / signal ratio: low-z <s_age^2>/Var(Age) = {ms2_lo:.2f}/{var_a_lo:.2f} = {ms2_lo/var_a_lo:.2f} | high-z = {ms2_hi:.2f}/{var_a_hi:.2f} = {ms2_hi/var_a_hi:.2f}")
    print("    Narrow redshift-bin OLS/WLS breakdown (showing break at z=0.20):")
    for zlo, zhi in [(0.06, 0.14), (0.14, 0.20), (0.20, 0.28), (0.28, 0.42)]:
        bm = p2_m & (c26["z"] >= zlo) & (c26["z"] < zhi)
        bo_r = float(np.polyfit(c26["age"][bm], c26["hr_p2"][bm], 1)[0])
        bo_b = float(np.polyfit(c26["age"][bm], c26["hr_bbc_pp"][bm], 1)[0])
        w_b = 1.0 / (c26["shr_p3"][bm] ** 2)
        xmb = float(np.sum(w_b * c26["age"][bm]) / np.sum(w_b)); ymb = float(np.sum(w_b * c26["hr_p2"][bm]) / np.sum(w_b))
        bw_r = float(np.sum(w_b * (c26["age"][bm] - xmb) * (c26["hr_p2"][bm] - ymb)) / np.sum(w_b * (c26["age"][bm] - xmb) ** 2))
        se_wb = float(1.0 / np.sqrt(np.sum(w_b * (c26["age"][bm] - xmb) ** 2)))
        print(f"      [{zlo:.2f},{zhi:.2f}) N={int(bm.sum()):2d} <Age>={np.mean(c26['age'][bm]):.2f}±{np.std(c26['age'][bm]):.2f} med(sA)={np.median(c26['age_err'][bm]):.2f} | RAW: OLS={bo_r:+.4f}, WLS={bw_r:+.4f}±{se_wb:.4f} | BBC+mass OLS={bo_b:+.4f}")

    print("  --- 5D. Chung+25 / Park+26 HR_young(z) Subtraction Error-Transfer & Pure-Mass-Step Null MC ---")
    rng = np.random.default_rng(3186)
    for tag_g, z_g, a_g, m_g in [
        ("Original VizieR G11", vz["z"][vz["src"] == "G11"], vz["age"][vz["src"] == "G11"], vz["logM"][vz["src"] == "G11"]),
        ("Chung+25 remeasured G11", c26["z"][c26["in_g11"]], c26["age"][c26["in_g11"]], c26["logM"][c26["in_g11"]]),
    ]:
        cov_za = float(np.cov(z_g, a_g, ddof=0)[0, 1])
        var_a = float(np.var(a_g, ddof=0))
        K_trans = -cov_za / var_a
        n_mc2 = 1000
        t_vals = np.empty(n_mc2)
        young_g = a_g <= 4.0
        hm_g = (m_g >= 10.0).astype(float)
        X_a = np.column_stack([np.ones(len(a_g)), a_g - np.mean(a_g)])
        XtX_inv = linalg.inv(X_a.T @ X_a)
        for k in range(n_mc2):
            y_sim = -0.08 * hm_g + rng.normal(0.0, 0.14, size=len(a_g))
            zy = z_g[young_g]; yy = y_sim[young_g]
            bz = np.cov(zy, yy, ddof=0)[0, 1] / np.var(zy, ddof=0)
            y_corr = y_sim - bz * (z_g - np.mean(z_g))
            beta = XtX_inv @ (X_a.T @ y_corr)
            res_s = y_corr - X_a @ beta
            s2 = float(np.sum(res_s ** 2)) / (len(a_g) - 2)
            se_s = float(np.sqrt(s2 * XtX_inv[1, 1]))
            t_vals[k] = beta[1] / se_s
        fpr2 = float(np.mean(np.abs(t_vals) > 2.0))
        fpr3 = float(np.mean(np.abs(t_vals) > 3.0))
        print(f"    {tag_g:24s} (N={len(z_g):3d}): corr(z,Age)={np.corrcoef(z_g,a_g)[0,1]:+.4f}, K_trans={K_trans:+.5f} z/Gyr | 1000-draw pure-mass-step Null MC: FPR(|t|>2)={100*fpr2:.1f}%, FPR(|t|>3)={100*fpr3:.1f}%")
        assert fpr2 > 0.40

    print("\n" + "=" * 112)
    print(f"ALL VERIFICATION ASSERTIONS PASSED! Total runtime: {time.time() - t_start:.1f}s")
    print("=" * 112)


if __name__ == "__main__":
    main()
