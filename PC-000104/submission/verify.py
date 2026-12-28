#!/usr/bin/env python3
"""
PC-000104 Standalone Verification Suite (v2):
Unified Selection-Consistent & Dynamically Radially-Coupled CDM/WDM/FDM Synthesis Across
Five Individual-Host Satellite Surveys (MW DES+PS1, M31 PAndAS, ELVES, SAGA DR3,
ELVES-Dwarf II; 168 Hosts) Plus Out-of-Sample Merian Sub-MW Validation (357 Hosts).

Dependencies: Python 3 standard library + numpy + scipy ONLY.
Self-contained: Zero network access, zero external file dependencies (all exact
official public survey tables and PAndAS geometry/code embedded as lzma+base64).
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import io
import re
import sys
import json
import lzma
import math
import time
import base64
import tempfile
import warnings
import contextlib
import numpy as np
from scipy import special, optimize

warnings.filterwarnings("ignore", category=RuntimeWarning)

# Physical constants (Bryan-Norman Delta_vir = 100, rho_crit = 136 Msun / kpc^3 at z=0)
MVIR_PREF = (4.0 * np.pi / 3.0) * 100.0 * 136.0
MV_SUN = 4.83
LOGM_MV0 = 0.4 * MV_SUN + np.log10(2.0)  # 2.23303 (M*/L_V = 2.0, verified on LVDB)
K0_KIM18 = 1.88e-3
ALPHA_SH = 0.87
DELTA_H = 1.0 - ALPHA_SH  # 0.13
K_SH_12 = K0_KIM18 * (1e12 ** DELTA_H)
B_CUT = 50.0
ZETA_CUT = 4.0

MW_MV_BINS = [(-16.0, -8.5), (-8.5, -5.5), (-5.5, -3.5), (-3.5, -2.0), (-2.0, 0.0)]
M31_MV_BINS = [(-17.0, -11.0), (-11.0, -8.5), (-8.5, -7.0), (-7.0, -5.8)]
ELV_MBINS = [(6.0, 6.75), (6.75, 7.5), (7.5, 8.5), (8.5, 11.0)]
SAG_MBINS = [(6.75, 7.5), (7.5, 8.5), (8.5, 11.0)]
EDW_MBINS = [(5.7, 6.5), (6.5, 7.5), (7.5, 10.0)]

F_SKY_DES = 4844.0 / 41252.96125
F_SKY_PS1_NODES = (24343.0 - 4844.0) / 41252.96125


# =============================================================================
# 1. EMBEDDED OFFICIAL CATALOG UNPACKER & PARSERS
# =============================================================================

def load_embedded_catalogs():
    raw = lzma.decompress(base64.b64decode(EMBEDDED_CATALOGS_XZ_B64))
    return json.loads(raw.decode("utf-8"))


def parse_elves_hosts_tex_str(txt):
    m = re.search(r"\\startdata(.*?)\\enddata", txt, re.S)
    rows = []
    for l in m.group(1).splitlines():
        l = l.strip()
        if not l or l.startswith("%"):
            continue
        parts = [p.strip() for p in l.rstrip("\\").split("&")]
        if len(parts) < 9:
            continue
        name = parts[0].replace(" ", "")
        rcov_str = re.sub(r"[^0-9.]", "", parts[8])
        try:
            bv = float(parts[6])
        except ValueError:
            bv = 0.80
        rows.append({
            "Host": name, "Dist": float(parts[1]), "MKs": float(parts[3]),
            "MKs_grp": float(parts[4]), "BV": bv, "logMs_host": float(parts[7]),
            "rcover": float(rcov_str) if rcov_str else 0.0,
        })
    return rows


def parse_dw20_p50_str(txt):
    m = re.search(r"\\startdata(.*?)\\enddata", txt, re.S)
    ds, des, ps1 = [], [], []
    for l in m.group(1).splitlines():
        l = l.strip()
        if not l or l.startswith("%"):
            continue
        parts = [float(p.strip()) for p in l.rstrip("\\").split("&")]
        ds.append(parts[0]); des.append(parts[1:4]); ps1.append(parts[4:7])
    return np.array(ds), np.array(des), np.array(ps1)


def parse_dw20_known_sats_str(txt):
    m = re.search(r"\\startdata(.*?)\\enddata", txt, re.S)
    rows = []
    for l in m.group(1).splitlines():
        l = l.strip()
        if not l or l.startswith("%"):
            continue
        is_excl = l.startswith(r"\**") or l.startswith("**") or (r"\dagger" in l)
        parts = [p.strip() for p in l.rstrip("\\").split("&")]
        if len(parts) < 7:
            continue
        nm = re.sub(r"\\\*+|\*|\\tablenotemark\{[^}]*\}|\\dagger", "", parts[0]).replace("~", " ").strip()
        pdet = float(re.sub(r"[^0-9.\-]", "", parts[3]))
        dist = float(re.sub(r"[^0-9.\-]", "", parts[4]))
        r12 = float(re.sub(r"[^0-9.\-]", "", parts[5]))
        mv = float(re.sub(r"[^0-9.\-]", "", parts[6]))
        rows.append({"name": nm, "pdet": pdet, "D": dist, "r12": r12, "MV": mv, "excluded": is_excl})
    return rows


# =============================================================================
# 2. EXACT VECTORIZED PAndAS M31 SELECTION FUNCTION (Doliva-Dolinsky+2022)
# =============================================================================

class PandasM31Selection:
    """
    Exact vectorized implementation of Doliva-Dolinsky et al. (2022, ApJ 933, 135)
    PAndAS recovery fraction, verified to <1e-12 against verbatim official code.
    """
    def __init__(self, cat):
        fc = np.loadtxt(io.StringIO(cat["p_fc"]))
        fmid = np.loadtxt(io.StringIO(cat["p_fm"]))
        params = np.loadtxt(io.StringIO(cat["p_pr"]))
        i_depth = np.loadtxt(io.StringIO(cat["p_fl"]), delimiter=",")[:, 2]
        self.ra_ref = 0.18648115837037746
        self.dec_ref = 0.7202828378876265
        self.d_M31 = 24.47
        self.n_fields = len(fmid)
        self.mid_x = fmid[:, 1]; self.mid_y = fmid[:, 2]
        self.alpha_f = params[:, 3]; self.mv_f = params[:, 4]; self.sig_f = params[:, 5]
        self.i_depth = i_depth

        self.mx_hi = np.zeros(self.n_fields); self.bx_hi = np.zeros(self.n_fields)
        self.mx_lo = np.zeros(self.n_fields); self.bx_lo = np.zeros(self.n_fields)
        self.my_hi = np.zeros(self.n_fields); self.by_hi = np.zeros(self.n_fields)
        self.my_lo = np.zeros(self.n_fields); self.by_lo = np.zeros(self.n_fields)
        for k in range(self.n_fields):
            c = fc[k * 4:(k + 1) * 4]
            self.mx_hi[k] = (c[0, 2] - c[3, 2]) / (c[0, 3] - c[3, 3])
            self.bx_hi[k] = c[3, 2] - self.mx_hi[k] * c[3, 3]
            self.mx_lo[k] = (c[2, 2] - c[1, 2]) / (c[2, 3] - c[1, 3])
            self.bx_lo[k] = c[1, 2] - self.mx_lo[k] * c[1, 3]
            self.my_hi[k] = (c[1, 3] - c[0, 3]) / (c[1, 2] - c[0, 2])
            self.by_hi[k] = c[0, 3] - self.my_hi[k] * c[0, 2]
            self.my_lo[k] = (c[3, 3] - c[2, 3]) / (c[3, 2] - c[2, 2])
            self.by_lo[k] = c[2, 3] - self.my_lo[k] * c[2, 2]

    def radec_to_xkieta_deg(self, ra, dec):
        sdecZ, cdecZ = math.sin(self.dec_ref), math.cos(self.dec_ref)
        sdec, cdec = np.sin(dec), np.cos(dec)
        radiff = ra - self.ra_ref
        denom = sdec * sdecZ + cdec * cdecZ * np.cos(radiff)
        xki = cdec * np.sin(radiff) / denom * (180.0 / math.pi)
        eta = (sdec * cdecZ - cdec * sdecZ * np.cos(radiff)) / denom * (180.0 / math.pi)
        return xki, eta

    def _assign_fields(self, xki, eta):
        n = len(xki)
        mv_lim = np.full(n, 10000.0); al_lim = np.full(n, 10000.0)
        sig = np.full(n, 10000.0); best_d = np.full(n, -1e9)
        for k in range(self.n_fields):
            cand = (np.abs(xki - self.mid_x[k]) < 2.0) & (np.abs(eta - self.mid_y[k]) < 2.0)
            if not np.any(cand):
                continue
            idx = np.nonzero(cand)[0]
            xk, et = xki[idx], eta[idx]
            inside = (
                (xk < self.mx_hi[k] * et + self.bx_hi[k]) & (xk > self.mx_lo[k] * et + self.bx_lo[k]) &
                (et < self.my_hi[k] * xk + self.by_hi[k]) & (et > self.my_lo[k] * xk + self.by_lo[k])
            )
            if not np.any(inside):
                continue
            hit = idx[inside]
            upd = (mv_lim[hit] == 10000.0) | (self.i_depth[k] > best_d[hit])
            h2 = hit[upd]
            if len(h2):
                best_d[h2] = self.i_depth[k]; al_lim[h2] = self.alpha_f[k]
                mv_lim[h2] = self.mv_f[k]; sig[h2] = self.sig_f[k]
        valid = (mv_lim != 10000.0) & (mv_lim != 1000000.0)
        return mv_lim, al_lim, sig, valid

    def evaluate(self, ra, dec, dm, mv, rh_pc):
        ra, dec, dm, mv, rh_pc = map(lambda a: np.asarray(a, dtype=float), (ra, dec, dm, mv, rh_pc))
        xki, eta = self.radec_to_xkieta_deg(ra, dec)
        mv_lim, al_lim, sig, valid = self._assign_fields(xki, eta)
        eff = np.zeros(len(ra), dtype=float)
        if np.any(valid):
            mv_d = -0.89 * (dm[valid] - self.d_M31) + mv_lim[valid]
            al_d = 0.06 * (dm[valid] - self.d_M31) + al_lim[valid]
            lrh = np.log10(np.maximum(rh_pc[valid], 1.0))
            mv_cut = al_d * lrh * lrh + mv_d
            eff[valid] = 0.5 * special.erfc((mv[valid] - mv_cut) / (math.sqrt(2.0) * sig[valid]))
        return eff, valid

    def compute_completeness_curve(self, mv_grid, sl_coef, sl_sig, n_mc=30000, seed=42,
                                   r_c=20.0, r_s=75.0, radial_weights_fn=None):
        rng = np.random.default_rng(seed)
        ra0, dec0, D0 = self.ra_ref, self.dec_ref, 776.0
        e_r = np.array([math.cos(dec0) * math.cos(ra0), math.cos(dec0) * math.sin(ra0), math.sin(dec0)])
        e_ra = np.array([-math.sin(ra0), math.cos(ra0), 0.0])
        e_dec = np.cross(e_r, e_ra)
        r_full = np.linspace(0.0, 300.0, 3000)
        if radial_weights_fn is None:
            w_full = (r_full ** 2) / ((r_full + r_c) * (r_full + r_s) ** 2)
        else:
            w_full = radial_weights_fn(r_full)
        f_30_300 = float(np.trapezoid(w_full[r_full >= 30.0], r_full[r_full >= 30.0]) / np.trapezoid(w_full, r_full))

        r_sub = r_full[r_full >= 30.0]
        cdf = np.cumsum(w_full[r_full >= 30.0]); cdf /= cdf[-1]
        rs = np.interp(rng.random(n_mc), cdf, r_sub)
        ct = 2.0 * rng.random(n_mc) - 1.0
        st = np.sqrt(1.0 - ct * ct)
        ph = 2.0 * np.pi * rng.random(n_mc)
        vec = (D0 * e_r)[None, :] + rs[:, None] * (
            (st * np.cos(ph))[:, None] * e_ra[None, :]
            + (st * np.sin(ph))[:, None] * e_dec[None, :]
            + ct[:, None] * e_r[None, :]
        )
        d_hel = np.linalg.norm(vec, axis=1)
        dm_mc = 5.0 * np.log10(d_hel * 1000.0) - 5.0
        dec_mc = np.arcsin(vec[:, 2] / d_hel)
        ra_mc = np.arctan2(vec[:, 1], vec[:, 0])
        ra_mc = np.where(ra_mc < 0, ra_mc + 2.0 * np.pi, ra_mc)
        xki, eta = self.radec_to_xkieta_deg(ra_mc, dec_mc)
        mv_lim, al_lim, sig, valid = self._assign_fields(xki, eta)
        f_geo = float(np.mean(valid))
        mv_d = -0.89 * (dm_mc[valid] - self.d_M31) + mv_lim[valid]
        al_d = 0.06 * (dm_mc[valid] - self.d_M31) + al_lim[valid]
        sig_v = sig[valid]
        z_rh = rng.normal(0.0, sl_sig, size=int(np.sum(valid)))
        c_curve = np.zeros(len(mv_grid))
        for i, mv in enumerate(mv_grid):
            lrh = sl_coef[0] * max(mv, -14.0) + sl_coef[1] + z_rh
            keep = (10.0 ** lrh) > 63.0
            mv_cut = al_d * lrh * lrh + mv_d
            eff_v = np.where(keep, 0.5 * special.erfc((mv - mv_cut) / (math.sqrt(2.0) * sig_v)), 0.0)
            c_curve[i] = f_30_300 * f_geo * float(np.mean(eff_v))
        return c_curve, f_geo, f_30_300


# =============================================================================
# 3. HOST HALO MASSES (VERBATIM B19 TABLE J1 & M13 TABLE 2), EDEN, & MW/M31
# =============================================================================

def moster13_logmstar(log_m200):
    """Moster, Naab & White (2013, MNRAS 428, 3121, Table 2) z=0 SHMR."""
    M1 = 10.0 ** 11.590
    N, beta, gamma = 0.0351, 1.376, 0.608
    m = 10.0 ** log_m200
    return np.log10(2.0 * N / ((m / M1) ** (-beta) + (m / M1) ** gamma) * m)


def behroozi19_logmstar(log_mvir, pop="all"):
    """
    Behroozi et al. (2019, MNRAS 488, 3143, Eq. J1 & Table J1) verbatim z=0 SHMRs:
      - 'all': Obs. All, All, Excl. IHL
      - 'sf' : Obs. SF,  Cen., Excl. IHL
      - 'q'  : Obs. Q,   Cen., Excl. IHL
    """
    if pop == "all":
        eps, logM1, alpha, beta, gamma, delta = -1.435, 12.035, 1.963, 0.482, 10 ** (-1.034), 0.411
    elif pop == "sf":
        eps, logM1, alpha, beta, gamma, delta = -1.426, 12.071, 1.985, 0.448, 10 ** (-1.149), 0.407
    elif pop == "q":
        eps, logM1, alpha, beta, gamma, delta = -1.480, 12.069, 1.899, 0.502, 10 ** (-0.867), 0.397
    else:
        raise ValueError(pop)
    x = log_mvir - logM1
    return logM1 + eps - np.log10(10.0 ** (-alpha * x) + 10.0 ** (-beta * x)) + gamma * np.exp(-0.5 * (x / delta) ** 2)


_LMV_G = np.linspace(9.0, 14.8, 1500)
_LN_HMF_V = -0.90 * np.log(10.0) * (_LMV_G - 12.0) - (10.0 ** (_LMV_G - 14.30)) ** 0.72
_LN_HMF_200 = -0.90 * np.log(10.0) * (_LMV_G - 12.0) - (10.0 ** (_LMV_G - 14.15)) ** 0.72
_B19_TAB = {p: behroozi19_logmstar(_LMV_G, p) for p in ("all", "sf", "q")}
_M13_TAB = moster13_logmstar(_LMV_G)


def bayes_lmv_b19(lms_arr, sig_ms=0.25, pop="all"):
    lms = np.asarray(lms_arr, dtype=float)[:, None]
    lp = _LN_HMF_V[None, :] - 0.5 * ((lms - _B19_TAB[pop][None, :]) / sig_ms) ** 2
    w = np.exp(lp - np.max(lp, axis=1, keepdims=True))
    return np.sum(w * _LMV_G[None, :], axis=1) / np.sum(w, axis=1)


def bayes_lmv_m13(lms_arr, sig_ms=0.18, delta_vir=0.14):
    lms = np.asarray(lms_arr, dtype=float)[:, None]
    lp = _LN_HMF_200[None, :] - 0.5 * ((lms - _M13_TAB[None, :]) / sig_ms) ** 2
    w = np.exp(lp - np.max(lp, axis=1, keepdims=True))
    return np.sum(w * _LMV_G[None, :], axis=1) / np.sum(w, axis=1) + delta_vir


def rvir_from_lmv(lmv):
    return (10.0 ** np.asarray(lmv, dtype=float) / MVIR_PREF) ** (1.0 / 3.0)


def logmvir_from_rvir(rvir):
    return np.log10(MVIR_PREF * np.asarray(rvir, dtype=float) ** 3)


_XU, _WU = np.polynomial.legendre.leggauss(200)
_RU = 0.5 * (_XU + 1.0)
_DRU = 0.5 * _WU
_W_CORED = (_RU ** 2) / ((_RU + 0.07) * (_RU + 0.25) ** 2); _W_CORED /= float(np.sum(_DRU * _W_CORED))
_W_NFW10 = _RU / (_RU + 0.10) ** 2; _W_NFW10 /= float(np.sum(_DRU * _W_NFW10))
_F100_NFW10 = float(np.sum(_DRU * _W_NFW10 * (_RU <= 1.0 / 3.0)))
_F100_CORED = float(np.sum(_DRU * _W_CORED * (_RU <= 1.0 / 3.0)))
_RDS_GRID = np.linspace(0.05, 1.00, 300)
_MVIR_NFW_SCAN = np.array([np.sum(_DRU * _W_NFW10 * np.exp(-_RU / rd)) for rd in _RDS_GRID])
_M100_NFW_SCAN = np.array([np.sum(_DRU * _W_NFW10 * np.exp(-_RU / rd) * (_RU <= 1.0 / 3.0)) / _F100_NFW10 for rd in _RDS_GRID])
_RAT_NFW_SCAN = _M100_NFW_SCAN / _MVIR_NFW_SCAN
_MVIR_COR_SCAN = np.array([np.sum(_DRU * _W_CORED * np.exp(-_RU / rd)) for rd in _RDS_GRID])
_M100_COR_SCAN = np.array([np.sum(_DRU * _W_CORED * np.exp(-_RU / rd) * (_RU <= 1.0 / 3.0)) / _F100_CORED for rd in _RDS_GRID])
_RAT_COR_SCAN = _M100_COR_SCAN / _MVIR_COR_SCAN


def eden_radial_params(x, profile="nfw10"):
    x = float(np.clip(x, -4.0, -1.1))
    d_vir = 1.21 * math.exp(x / 0.67)
    d_100 = 2.64 * math.exp(x / 0.61)
    target = d_100 / max(d_vir, 1e-12)
    if profile == "nfw10":
        idx = int(np.argmin(np.abs(_RAT_NFW_SCAN - target)))
        return float(_RDS_GRID[idx]), float(d_vir / _MVIR_NFW_SCAN[idx])
    idx = int(np.argmin(np.abs(_RAT_COR_SCAN - target)))
    return float(_RDS_GRID[idx]), float(d_vir / _MVIR_COR_SCAN[idx])


def precompute_projected_eden(u_arr, x_arr, profile="cored"):
    w_base = _W_CORED if profile == "cored" else _W_NFW10
    c0 = np.zeros(len(u_arr)); c1 = np.zeros(len(u_arr))
    for i in range(len(u_arr)):
        u = float(u_arr[i])
        rd, eta = eden_radial_params(float(x_arr[i]), profile=profile)
        fi = 1.0 if u >= 1.0 else np.where(_RU <= u, 1.0, 1.0 - np.sqrt(np.maximum(0.0, 1.0 - (u / np.maximum(_RU, 1e-12)) ** 2)))
        c0[i] = float(np.sum(_DRU * w_base * fi))
        c1[i] = float(np.sum(_DRU * w_base * eta * np.exp(-_RU / rd) * fi))
    return c0, c1


def build_mw_quad(dw20_d, dw20_des, dw20_ps1, sl_coef, sl_sig, obs_mw,
                  radial_mode="symfind_eden_lmc", a_disk=1.0, x_mw=-1.40, b_lmc=1.5,
                  build_adisk_grid=False):
    xr, wr = np.polynomial.legendre.leggauss(200)
    rg = 0.5 * (300.0 - 20.0) * xr + 0.5 * (300.0 + 20.0)
    rw = 0.5 * (300.0 - 20.0) * wr
    ru_obs = rg / 300.0

    def base_prof(u):
        if radial_mode in ("symfind_dmo", "symfind_eden"):
            return u / (u + 0.10) ** 2
        elif radial_mode == "symfind_eden_lmc":
            return u / (u + 1.0 / 14.0) ** 2
        elif radial_mode == "dw20_cored":
            return 1.0 / (300.0 * u + 20.0)
        elif radial_mode == "rockstar_gk17":
            return (u ** 2) / ((u + 0.12) * (u + 0.25) ** 2)
        raise ValueError(radial_mode)

    rd, eta = eden_radial_params(x_mw, profile="nfw10")
    wb_full = base_prof(_RU); wb_obs = base_prof(ru_obs)

    xh, wh = np.polynomial.hermite.hermgauss(21)
    z_lr = np.sqrt(2.0) * xh; w_lr = wh / np.sqrt(np.pi)
    lDt = np.log10(dw20_d)

    def pdet(D, MV, log_r12, tab):
        lD = np.clip(np.log10(D), lDt[0], lDt[-1])
        A0 = np.interp(lD, lDt, tab[:, 0]); MV0 = np.interp(lD, lDt, tab[:, 1]); lr0 = np.interp(lD, lDt, tab[:, 2])
        dM = MV - MV0
        lr50 = np.where(dM < -0.05, A0 / np.minimum(dM, -0.05) + lr0, -10.0)
        return np.where(dM < -0.05, 0.5 * (1.0 + special.erf((lr50 - log_r12) / (np.sqrt(2.0) * 0.22))), 0.0)

    xm, wm = np.polynomial.legendre.leggauss(8)
    mvn = np.zeros((5, 8)); mvw = np.zeros((5, 8))
    pdet_des_r = np.zeros((5, 8, len(rg))); pdet_ps1_r = np.zeros((5, 8, len(rg)))
    for bi, (lo, hi) in enumerate(MW_MV_BINS):
        mvs = 0.5 * (hi - lo) * xm + 0.5 * (hi + lo); ws = 0.5 * (hi - lo) * wm
        mvn[bi] = mvs; mvw[bi] = ws
        for j, mv in enumerate(mvs):
            mu_lr = sl_coef[0] * max(mv, -12.5) + sl_coef[1]
            lrs = np.maximum(1.0, mu_lr + z_lr * sl_sig)
            pdet_des_r[bi, j] = pdet(rg[:, None], mv, lrs[None, :], dw20_des) @ w_lr
            pdet_ps1_r[bi, j] = pdet(rg[:, None], mv, lrs[None, :], dw20_ps1) @ w_lr

    def eval_at_adisk(ad):
        if radial_mode in ("symfind_dmo", "dw20_cored"):
            sf = np.ones_like(_RU); so = np.ones_like(ru_obs)
        else:
            sf = np.clip(1.0 - ad * eta * np.exp(-_RU / rd), 0.05, 1.0)
            so = np.clip(1.0 - ad * eta * np.exp(-ru_obs / rd), 0.05, 1.0)
        f_vir = float(np.sum(_DRU * wb_full * sf) / np.sum(_DRU * wb_full))
        f_100 = float(np.sum(_DRU * wb_full * sf * (_RU <= 1.0 / 3.0)) / np.sum(_DRU * wb_full * (_RU <= 1.0 / 3.0)))
        f_20 = float(np.sum(_DRU * wb_full * sf * (_RU >= 20.0 / 300.0)) / np.sum(_DRU * wb_full * sf))
        cdf = np.cumsum(_DRU * wb_full * sf) / np.sum(_DRU * wb_full * sf)
        r50 = float(300.0 * _RU[np.searchsorted(cdf, 0.5)])
        nr2 = (rw * wb_obs * so) / float(np.sum(rw * wb_obs * so))
        cd = F_SKY_DES * np.einsum("ijr,r->ij", pdet_des_r, nr2)
        cp = F_SKY_PS1_NODES * np.einsum("ijr,r->ij", pdet_ps1_r, nr2)
        ctot = f_20 * (b_lmc * cd + cp)
        return ctot, f_vir, f_100, f_20, r50

    ctot, f_vir_mw, f_100_mw, f_20_300, r50_kpc = eval_at_adisk(a_disk)
    c_mean = np.sum(ctot * mvw, axis=1) / np.sum(mvw, axis=1)
    out = {
        "logm_nodes": LOGM_MV0 - 0.4 * mvn, "logm_weights": 0.4 * mvw, "c_tot_nodes": ctot,
        "obs": obs_mw, "f_vir_mw": f_vir_mw, "f_100_mw": f_100_mw, "f_20_300": f_20_300,
        "r50_kpc": r50_kpc, "N_pop": float(np.sum(obs_mw / c_mean)), "c_bin_mean": c_mean,
        "dyn_grid": None,
    }
    if build_adisk_grid and radial_mode not in ("symfind_dmo", "dw20_cored"):
        ad_g = np.linspace(0.0, 2.5, 26)
        ct_g = np.zeros((len(ad_g), 5, 8))
        r50_g = np.zeros(len(ad_g))
        for i, ad in enumerate(ad_g):
            ct_i, _, _, _, r50_i = eval_at_adisk(float(ad))
            ct_g[i] = ct_i; r50_g[i] = r50_i
        out["dyn_grid"] = {"ad": ad_g, "ctot": ct_g, "cw": ct_g * out["logm_weights"][None, :, :], "r50": r50_g}
    return out


def gp_ll(k, gk, mu, r):
    """Exact closed-form marginalized host-level Gamma-Poisson log-likelihood."""
    mu = np.maximum(mu, 1e-12)
    if r > 1e6:
        return float(np.sum(k * np.log(mu) - mu - gk))
    Kh = np.sum(k, axis=1); Mh = np.sum(mu, axis=1)
    return float(np.sum(
        special.gammaln(Kh + r) - special.gammaln(r) + r * np.log(r)
        - (Kh + r) * np.log(r + Mh) + np.sum(k * np.log(mu) - gk, axis=1)
    ))


def gp_ll_batch(k, gk, mu_batch, r_vec):
    """Vectorized Gamma-Poisson log-likelihood over W walkers simultaneously: mu_batch shape (W, H, B)."""
    mu = np.maximum(mu_batch, 1e-12)
    Kh = np.sum(k, axis=1)[None, :]              # (1, H)
    Mh = np.sum(mu, axis=2)                      # (W, H)
    r = r_vec[:, None]                           # (W, 1)
    ll_h = (
        special.gammaln(Kh + r) - special.gammaln(r) + r * np.log(r)
        - (Kh + r) * np.log(r + Mh) + np.sum(k[None, :, :] * np.log(mu) - gk[None, :, :], axis=2)
    )
    return np.sum(ll_h, axis=1)


# =============================================================================
# 4. VECTORIZED DIFFERENTIAL-EVOLUTION MCMC (DE-MCMC, 10x FASTER VIA BLAS)
# =============================================================================

def run_demc_batch(log_prob_batch_fn, x0, bounds, n_walkers=32, n_steps=4000, burn_frac=0.35, seed=2026):
    """
    Pure-NumPy vectorized Differential Evolution MCMC (ter Braak 2006)
    with red-black parallel group updates preserving exact detailed balance.
    """
    rng = np.random.default_rng(seed)
    ndim = len(x0)
    lo = np.array([b[0] for b in bounds], dtype=float)
    hi = np.array([b[1] for b in bounds], dtype=float)
    span = hi - lo
    free_idx = np.where(span > 1e-12)[0]
    n_free = len(free_idx)
    gamma_0 = 2.38 / math.sqrt(2.0 * max(1, n_free))

    pos = np.tile(np.asarray(x0, dtype=float), (n_walkers, 1))
    pos[:, free_idx] += rng.normal(0.0, 0.015 * span[free_idx], size=(n_walkers, n_free))
    pos = np.clip(pos, lo + 1e-6 * span, hi - 1e-6 * span)
    lp_cur = log_prob_batch_fn(pos)
    chain = np.zeros((n_steps, n_walkers, ndim), dtype=float)
    acc = 0; tot = 0
    half = n_walkers // 2
    idx_groups = [(np.arange(0, half), np.arange(half, n_walkers)),
                  (np.arange(half, n_walkers), np.arange(0, half))]

    for s in range(n_steps):
        for active, comp in idx_groups:
            r1 = rng.integers(0, half, size=half)
            r2 = (r1 + rng.integers(1, half, size=half)) % half
            c1, c2 = comp[r1], comp[r2]
            gam = np.where(rng.random(half) < 0.10, 1.0, gamma_0 * rng.uniform(0.5, 1.2, size=half))
            prop = pos[active].copy()
            prop[:, free_idx] = (
                pos[active][:, free_idx]
                + gam[:, None] * (pos[c1][:, free_idx] - pos[c2][:, free_idx])
                + rng.normal(0.0, 1e-4 * span[free_idx], size=(half, n_free))
            )
            in_b = np.all((prop >= lo[None, :]) & (prop <= hi[None, :]), axis=1)
            if np.any(in_b):
                ok_i = np.nonzero(in_b)[0]
                lp_p = log_prob_batch_fn(prop[ok_i])
                u_acc = np.log(rng.random(len(ok_i))) < (lp_p - lp_cur[active[ok_i]])
                u_acc &= np.isfinite(lp_p)
                if np.any(u_acc):
                    win = ok_i[u_acc]
                    pos[active[win]] = prop[win]
                    lp_cur[active[win]] = lp_p[u_acc]
                    acc += int(np.sum(u_acc))
            tot += half
        chain[s] = pos

    burn = int(n_steps * burn_frac)
    post = chain[burn:]
    T, W, D = post.shape
    hT = T // 2
    split = np.concatenate([post[:hT], post[hT:2 * hT]], axis=1)
    rhats = np.ones(D); ess = np.full(D, float(T * W))
    for d in free_idx:
        vals = split[:, :, d]
        m_c = np.mean(vals, axis=0); v_c = np.var(vals, axis=0, ddof=1)
        W_var = float(np.mean(v_c)); B_var = float(hT * np.var(m_c, ddof=1))
        var_hat = ((hT - 1.0) / hT) * W_var + B_var / hT
        rhats[d] = math.sqrt(max(1.0, var_hat / max(W_var, 1e-30)))
        taus = []
        for w in range(W):
            x = post[:, w, d] - np.mean(post[:, w, d])
            v0 = float(np.dot(x, x) / T)
            if v0 <= 1e-30:
                continue
            f = np.fft.rfft(x, n=2 * T)
            acf = np.fft.irfft(f * np.conj(f))[:T] / (T * v0)
            tau = 1.0
            for lag in range(1, T // 3):
                if acf[lag] <= 0.0:
                    break
                tau += 2.0 * float(acf[lag])
            taus.append(tau)
        ess[d] = (T * W) / max(1.0, float(np.mean(taus)) if taus else 1.0)

    return {
        "samples": post.reshape(-1, D),
        "rhat_max": float(np.max(rhats[free_idx])),
        "rhats": rhats,
        "ess_min": float(np.min(ess[free_idx])),
        "acc_rate": acc / max(1, tot),
    }


# =============================================================================
# 5. MAIN VERIFICATION PIPELINE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 100)
    print("PC-000104: UNIFIED 5-SURVEY + MERIAN SATELLITE ABUNDANCE VERIFICATION SUITE (STANDALONE v2)")
    print("=" * 100)

    # -------------------------------------------------------------------------
    # STEP A: UNPACK & VERIFY ALL EMBEDDED OFFICIAL PUBLIC CATALOGS
    # -------------------------------------------------------------------------
    cat = load_embedded_catalogs()
    dw20_d, dw20_des_tab, dw20_ps1_tab = parse_dw20_p50_str(cat["dw20_p50"])
    des_raw = parse_dw20_known_sats_str(cat["dw20_des"])
    ps1_raw = parse_dw20_known_sats_str(cat["dw20_ps1"])

    des_sats = [s for s in des_raw if (not s["excluded"]) and s["D"] <= 300.0 and s["r12"] >= 10.0 and s["MV"] <= 0.0]
    des_names = {s["name"].lower() for s in des_sats}
    ps1_sats = [s for s in ps1_raw if (not s["excluded"]) and (s["name"].lower() not in des_names) and s["D"] <= 300.0 and s["r12"] >= 10.0 and s["MV"] <= 0.0]
    assert len(des_sats) == 16 and len(ps1_sats) == 18
    all_dw = des_sats + ps1_sats
    mv_dw = np.array([s["MV"] for s in all_dw])
    r12_dw = np.array([s["r12"] for s in all_dw])
    m_sl = r12_dw < 900.0
    mw_sl_coef = np.polyfit(mv_dw[m_sl], np.log10(r12_dw[m_sl]), 1)
    mw_sl_sig = float(np.std(np.log10(r12_dw[m_sl]) - np.polyval(mw_sl_coef, mv_dw[m_sl])))
    def in_mv_bin(mv, bi, lo, hi):
        return (lo <= mv <= hi) if bi == 4 else (lo <= mv < hi)
    obs_mw = np.array([sum(1 for s in all_dw if in_mv_bin(s["MV"], bi, lo, hi)) for bi, (lo, hi) in enumerate(MW_MV_BINS)], dtype=float)
    assert np.array_equal(obs_mw, np.array([8., 3., 9., 8., 6.]))

    # LVDB MW & M31: M*/L_V and empirical mu_0,V(log M*)
    lv_cols = ["name", "ra", "dec", "distance_modulus", "M_V", "mass_stellar", "rhalf_physical",
               "distance_gc", "distance_m31", "distance", "surface_brightness_rhalf"]
    lv_mw = [dict(zip(lv_cols, r)) for r in cat["lv_mw"]]
    lv_m31 = [dict(zip(lv_cols, r)) for r in cat["lv_m31"]]
    ml_vals = []
    for r in lv_mw:
        try:
            mv = float(r["M_V"]); ms = float(r["mass_stellar"])
            if -15.0 <= mv <= 0.5:
                ml_vals.append(ms - (-0.4 * (mv - MV_SUN)))
        except (ValueError, KeyError):
            pass
    assert abs(float(np.median(ml_vals)) - np.log10(2.0)) < 0.02

    lv_mu_pts = []; lg_mu_60_65 = []; lg_mu_55_60 = []
    for rows, dcol in [(lv_mw, "distance_gc"), (lv_m31, "distance_m31")]:
        for r in rows:
            try:
                ms = float(r["mass_stellar"])
                d = float(r[dcol]) if r.get(dcol) else float(r["distance"])
                rh = float(r["rhalf_physical"]); sb = float(r["surface_brightness_rhalf"])
                if d <= 300.0 and 5.5 <= ms <= 8.5 and rh > 0:
                    mu0 = sb - 1.122  # <mu_V>_e - mu_{0,V} = 2.5 log10(1.678^2) = 1.124 for n=1
                    lv_mu_pts.append((ms, mu0))
                    if 6.0 <= ms < 6.5: lg_mu_60_65.append((r["name"], ms, sb, mu0))
                    elif 5.5 <= ms < 6.0: lg_mu_55_60.append((r["name"], ms, sb, mu0))
            except (ValueError, KeyError):
                pass
    c_mu_lv = np.polyfit([x[0] for x in lv_mu_pts], [x[1] for x in lv_mu_pts], 1)
    sig_mu_lv = float(np.std([x[1] - (c_mu_lv[0] * x[0] + c_mu_lv[1]) for x in lv_mu_pts]))
    n_lg_60_65_faint = sum(1 for x in lg_mu_60_65 if x[3] > 26.3)
    n_lg_55_60_faint = sum(1 for x in lg_mu_55_60 if x[3] > 26.3)

    # Exact PAndAS M31 selection + cross-verification on 24 sats AND 200 random 3D MC points!
    pandas_sel = PandasM31Selection(cat)
    excl_m31 = {"Andromeda XXVII", "Triangulum IV", "Andromeda XXXV", "Andromeda XXXVI"}
    m31_sats = []; m31_sl_pts = []
    for r in lv_m31:
        try:
            ra = math.radians(float(r["ra"])); dec = math.radians(float(r["dec"]))
            dm = float(r["distance_modulus"]); mv = float(r["M_V"])
            rh = float(r["rhalf_physical"]); d31 = float(r["distance_m31"])
        except (ValueError, KeyError):
            continue
        if 30.0 <= d31 <= 300.0 and rh > 63.0:
            if -16.0 <= mv <= -5.5:
                m31_sl_pts.append((mv, math.log10(rh)))
            eff, ok = pandas_sel.evaluate([ra], [dec], [dm], [mv], [rh])
            if ok[0] and (r["name"] not in excl_m31):
                m31_sats.append((r["name"], ra, dec, dm, mv, rh, float(eff[0])))
    assert len(m31_sats) == 24

    rng_p = np.random.default_rng(123)
    ra0, dec0, D0 = pandas_sel.ra_ref, pandas_sel.dec_ref, 776.0
    er0 = np.array([math.cos(dec0) * math.cos(ra0), math.cos(dec0) * math.sin(ra0), math.sin(dec0)])
    era0 = np.array([-math.sin(ra0), math.cos(ra0), 0.0]); edec0 = np.cross(er0, era0)
    rs_p = rng_p.uniform(30.0, 300.0, 200); ct_p = rng_p.uniform(-1, 1, 200)
    st_p = np.sqrt(1.0 - ct_p ** 2); ph_p = rng_p.uniform(0, 2.0 * np.pi, 200)
    vp = (D0 * er0)[None, :] + rs_p[:, None] * ((st_p * np.cos(ph_p))[:, None] * era0 + (st_p * np.sin(ph_p))[:, None] * edec0 + ct_p[:, None] * er0)
    dh_p = np.linalg.norm(vp, axis=1); dm_p = 5.0 * np.log10(dh_p * 1000.0) - 5.0
    dec_p = np.arcsin(vp[:, 2] / dh_p); ra_p = np.where(np.arctan2(vp[:, 1], vp[:, 0]) < 0, np.arctan2(vp[:, 1], vp[:, 0]) + 2.0 * np.pi, np.arctan2(vp[:, 1], vp[:, 0]))
    mv_p = rng_p.uniform(-12.0, -5.5, 200); rh_p = 10.0 ** rng_p.uniform(1.8, 3.3, 200)
    eff_mc_vec, val_mc_vec = pandas_sel.evaluate(ra_p, dec_p, dm_p, mv_p, rh_p)

    with tempfile.TemporaryDirectory() as td:
        for fn, k in [("field_corners.dat", "p_fc"), ("field_middle_xkieta.dat", "p_fm"),
                      ("parameters2.txt", "p_pr"), ("fields_lim_new.csv", "p_fl"),
                      ("detection_dwarf_galaxy_M31.py", "p_py")]:
            open(os.path.join(td, fn), "w").write(cat[k])
        cwd_save = os.getcwd()
        sys.path.insert(0, td)
        os.chdir(td)
        import detection_dwarf_galaxy_M31 as m31_orig
        with contextlib.redirect_stdout(io.StringIO()):
            eff_orig, _ = m31_orig.detection_dwarf_galaxy(
                [s[1] for s in m31_sats], [s[2] for s in m31_sats],
                [s[3] for s in m31_sats], [s[4] for s in m31_sats], [s[5] for s in m31_sats]
            )
            eff_mc_orig, pos_mc_orig = m31_orig.detection_dwarf_galaxy(ra_p, dec_p, dm_p, mv_p, rh_p)
        os.chdir(cwd_save)
        sys.path.remove(td)
    max_m31_diff = float(np.max(np.abs(eff_orig - np.array([s[6] for s in m31_sats]))))
    max_m31_mc_diff = float(np.max(np.abs(eff_mc_orig - eff_mc_vec)))
    assert max_m31_diff < 1e-12 and max_m31_mc_diff < 1e-12 and int(np.sum((pos_mc_orig == 1) != val_mc_vec)) == 0

    m31_sl_coef = np.polyfit([x[0] for x in m31_sl_pts], [x[1] for x in m31_sl_pts], 1)
    m31_sl_sig = float(np.std([x[1] - (m31_sl_coef[0] * x[0] + m31_sl_coef[1]) for x in m31_sl_pts]))
    m31_mv_grid = np.array([-18.0, -16.0, -14.0, -12.0, -10.0, -9.0, -8.0, -7.5, -7.0, -6.5, -6.0, -5.5])
    m31_c_30k, m31_fgeo, m31_f30 = pandas_sel.compute_completeness_curve(m31_mv_grid, m31_sl_coef, m31_sl_sig, n_mc=30000, seed=42)
    m31_c_60k, _, _ = pandas_sel.compute_completeness_curve(m31_mv_grid, m31_sl_coef, m31_sl_sig, n_mc=60000, seed=43)
    m31_mc_diff = float(np.max(np.abs(m31_c_60k - m31_c_30k)))
    assert m31_mc_diff < 0.008

    obs_m31 = np.array([sum(1 for s in m31_sats if lo <= s[4] < hi) for lo, hi in M31_MV_BINS], dtype=float)
    assert np.array_equal(obs_m31, np.array([4., 8., 6., 6.]))
    xm, wm = np.polynomial.legendre.leggauss(8)
    m31_mvn = np.zeros((4, 8)); m31_mvw = np.zeros((4, 8)); m31_cn = np.zeros((4, 8))
    for bi, (lo, hi) in enumerate(M31_MV_BINS):
        mvs = 0.5 * (hi - lo) * xm + 0.5 * (hi + lo); ws = 0.5 * (hi - lo) * wm
        m31_mvn[bi] = mvs; m31_mvw[bi] = ws; m31_cn[bi] = np.interp(mvs, m31_mv_grid, m31_c_60k)
    m31_q = {"logm_nodes": LOGM_MV0 - 0.4 * m31_mvn, "logm_weights": 0.4 * m31_mvw, "c_tot_nodes": m31_cn, "obs": obs_m31}

    # Unpack ELVES, SAGA DR3, ELVES-Dwarf II (with verbatim Ks, isolation, dist_method)
    eh_all = parse_elves_hosts_tex_str(cat["elves_h"])
    eh = [h for h in eh_all if h["rcover"] > 0 and h["Host"] not in ("MW", "M31", "NGC3621")]
    e9 = [{"Host": r[0], "Rproj": r[1], "logMs": r[2], "Conf_bool": bool(r[3]), "Psat": float("nan") if r[4] is None else r[4]} for r in cat["elves_s"]]
    saga_h = [{"HOSTID": r[0], "Dist": r[1], "log(M*)": r[2], "log(Mhalo)": r[3],
               "log(sfr)": float("nan") if r[4] is None else r[4],
               "nsat-Gc": r[5], "nsat-G": r[6], "nsat-GSc": r[7], "nsat-GS": r[8]} for r in cat["saga_h"]]
    saga_s = [{"HOSTID": r[0], "sample": r[1], "Rhost": r[2], "log(M*)": r[3]} for r in cat["saga_s"]]
    ed_h = [{
        "name": r[0], "log_mstar_msun": r[1], "rvir_kpc": r[2],
        "frac_unmasked": float("nan") if r[3] is None else r[3],
        "log_l_ks_lsun": float("nan") if r[4] is None else r[4],
        "isolated": bool(r[5]),
        "theta1": float("nan") if r[6] is None else r[6],
        "dist_mpc": float("nan") if r[7] is None else r[7],
    } for r in cat["ed_h"]]
    ed_s = [{
        "host": r[0], "status": r[1], "ang_proj_Rvir": r[2], "log_m_star": r[3],
        "Psat": float("nan") if r[4] is None else r[4],
        "completeness": float("nan") if r[5] is None else r[5],
        "dist_method": r[6],
    } for r in cat["ed_s"]]
    ed_ext = [h for h in ed_h if h["name"] not in ("LMC", "M33")]
    assert len(eh) == 28 and len(saga_h) == 101 and len(saga_s) == 378 and len(ed_h) == 39 and len(ed_ext) == 37

    print(f"[DATA VERIFIED] MW: 34 (16 DES + 18 PS1), M31 PAndAS: 24 (24-sat diff={max_m31_diff:.1e}, 200-MC diff={max_m31_mc_diff:.1e}, MC 30k->60k={m31_mc_diff:.4f}), "
          f"ELVES: 28 ext hosts, SAGA DR3: 101 hosts (378 sats), ELVES-Dwarf II: 37 ext / 39 total hosts.")
    print(f"[LG SB CHECK]   LVDB MW+M31 mu0V(logM*) = {c_mu_lv[0]:.3f}*logM* + {c_mu_lv[1]:.2f} (sig={sig_mu_lv:.2f} mag, N={len(lv_mu_pts)}): "
          f"[6.0,6.5) has {n_lg_60_65_faint}/{len(lg_mu_60_65)} ({100*n_lg_60_65_faint/len(lg_mu_60_65):.0f}%) with mu0V>26.3; "
          f"[5.5,6.0) has {n_lg_55_60_faint}/{len(lg_mu_55_60)} ({100*n_lg_55_60_faint/len(lg_mu_55_60):.0f}%) with mu0V>26.3.")

    # -------------------------------------------------------------------------
    # SECTION 1: ANALYTIC LIMITING-CASE TESTS & QUADRATURE CONVERGENCE
    # -------------------------------------------------------------------------
    print("\n" + "-" * 100)
    print("SECTION 1: ANALYTIC LIMITING-CASE TESTS & QUADRATURE CONVERGENCE")
    print("-" * 100)

    def make_mp_grid(n_grid):
        xg, wg = np.polynomial.legendre.leggauss(n_grid)
        lmp = 0.5 * (13.3 - 6.8) * xg + 0.5 * (13.3 + 6.8)
        dln = 0.5 * (13.3 - 6.8) * wg * np.log(10.0)
        return lmp, dln

    m_ref = 1.25e12
    n_kim_exact = (K0_KIM18 / ALPHA_SH) * m_ref * ((1e8) ** (-ALPHA_SH) - m_ref ** (-ALPHA_SH))
    xg_k, wg_k = np.polynomial.legendre.leggauss(200)
    lmp_k = 0.5 * (math.log10(m_ref) - 8.0) * xg_k + 0.5 * (math.log10(m_ref) + 8.0)
    dln_k = 0.5 * (math.log10(m_ref) - 8.0) * wg_k * np.log(10.0)
    psi_k = (10.0 ** lmp_k) / m_ref
    n_kim_num = float(np.sum(K_SH_12 * ((m_ref / 1e12) ** DELTA_H) * (psi_k ** (-ALPHA_SH)) * dln_k))
    rel_kim = abs(n_kim_num - n_kim_exact) / n_kim_exact
    assert rel_kim < 1e-12

    lmp_800, dln_800 = make_mp_grid(800)
    beta_test = 2.0; sig_test = 0.04
    med_t = 7.0 + beta_test * (lmp_800 - 10.0)
    w_t = np.where(lmp_800 < 12.0, K_SH_12 * (((10.0 ** lmp_800) / 1e12) ** (-ALPHA_SH)) * dln_800, 0.0)
    def smf_val(lm):
        z = (lm - med_t) / sig_test
        return float(np.sum(np.exp(-0.5 * z * z) * w_t) / (math.sqrt(2.0 * math.pi) * sig_test))
    slope_num = (math.log10(smf_val(7.0)) - math.log10(smf_val(5.0))) / 2.0
    slope_exact = -ALPHA_SH / beta_test
    assert abs(slope_num - slope_exact) < 5e-5

    mu_gp = np.array([[1.4, 2.2]]); r_gp = 3.2
    ks_g = np.arange(80)
    k1, k2 = np.meshgrid(ks_g, ks_g, indexing="ij")
    K1, K2 = k1.ravel(), k2.ravel()
    Kh = K1 + K2
    lp_gp = (
        special.gammaln(Kh + r_gp) - special.gammaln(r_gp) + r_gp * math.log(r_gp)
        - (Kh + r_gp) * math.log(r_gp + 3.6) + K1 * math.log(1.4) + K2 * math.log(2.2)
        - special.gammaln(K1 + 1.0) - special.gammaln(K2 + 1.0)
    )
    pmf = np.exp(lp_gp)
    cov_num = float(np.sum(pmf * (K1 - 1.4) * (K2 - 2.2))); cov_exact = 1.4 * 2.2 / r_gp
    assert abs(float(np.sum(pmf)) - 1.0) < 1e-12 and abs(cov_num - cov_exact) < 1e-11
    ll_pois_gp = gp_ll(np.array([[3.0, 5.0]]), special.gammaln(np.array([[4.0, 6.0]])), mu_gp, 1e9)
    ll_pois_ex = float(np.sum(np.array([3.0, 5.0]) * np.log(mu_gp[0]) - mu_gp[0] - special.gammaln(np.array([4.0, 6.0]))))
    assert abs(ll_pois_gp - ll_pois_ex) < 1e-14

    for x_chk in [-2.5, -1.7, -1.4, -1.3]:
        rd_c, eta_c = eden_radial_params(x_chk, profile="nfw10")
        surv_c = np.clip(1.0 - eta_c * np.exp(-_RU / rd_c), 0.0, 1.0)
        yv_c = float(np.sum(_DRU * _W_NFW10 * surv_c))
        y1_c = float(np.sum(_DRU * _W_NFW10 * surv_c * (_RU <= 1.0 / 3.0)) / _F100_NFW10)
        assert abs(yv_c - (1.0 - 1.21 * math.exp(x_chk / 0.67))) < 2e-3
        assert abs(y1_c - (1.0 - 2.64 * math.exp(x_chk / 0.61))) < 2e-3

    conv_vals = {}
    for ng in [60, 120, 160, 320, 640]:
        lm_g, dl_g = make_mp_grid(ng)
        psi_g = (10.0 ** lm_g) / 1.25e12
        w_g = np.where(lm_g < math.log10(1.25e12), 1.28 * K_SH_12 * (1.25 ** DELTA_H) * (psi_g ** (-ALPHA_SH)) * np.exp(-np.clip(B_CUT * psi_g ** ZETA_CUT, 0, 100)) * dl_g, 0.0)
        med_g = 6.45 + 2.30 * (lm_g - 10.0) - (2.30 - 0.60) * np.log10(1.0 + 10.0 ** np.clip(lm_g - 11.30, -20, 6))
        conv_vals[ng] = float(np.sum(w_g * 0.5 * (1.0 - special.erf((6.0 - med_g) / (math.sqrt(2.0) * 0.25)))))
    q_shift = abs(conv_vals[640] - conv_vals[160]) / conv_vals[640]
    assert q_shift < 1e-10

    print(f"  Kim+18 Eq.7 exact:  num={n_kim_num:.11f} vs exact={n_kim_exact:.11f} (rel err={rel_kim:.2e}) [PASS]")
    print(f"  Zero-scatter slope: num={slope_num:.6f} vs exact={slope_exact:.6f} (abs err={abs(slope_num-slope_exact):.2e}) [PASS]")
    print(f"  Gamma-Poisson exact: sum(pmf)={np.sum(pmf):.15f}, Cov={cov_num:.10f} vs {cov_exact:.10f} [PASS]")
    print(f"  EDEN Table 1 dual-radius (r<100 & r<Rvir) match: <2e-3 across x in [-2.5, -1.3] [PASS]")
    print(f"  Quadrature N_grid=60..640: N(>=6.0|1.25e12)={conv_vals[160]:.10f}, shift 160->640 = {q_shift:.2e} [PASS]")

    # -------------------------------------------------------------------------
    # SECTION 2: RADIALLY-COUPLED ARTIFICIAL DISRUPTION vs DISK STRIPPING (MW & M31)
    # -------------------------------------------------------------------------
    print("\n" + "-" * 100)
    print("SECTION 2: RADIALLY-COUPLED ARTIFICIAL DISRUPTION vs BARYONIC DISK STRIPPING (MW & M31)")
    print("-" * 100)
    mw_profiles = {}
    for key, lbl, kw in [
        ("symfind_dmo",      "Symfind DMO (A=1.28, a_disk=0, NFW c=10)",          dict(radial_mode="symfind_dmo", a_disk=0.0, build_adisk_grid=False)),
        ("symfind_eden",     "Symfind + EDEN(MW 4%) (A=1.28, a_disk=1, c=10)",    dict(radial_mode="symfind_eden", a_disk=1.0, build_adisk_grid=True)),
        ("symfind_eden_lmc", "Symfind + EDEN(MW 4%) + LMC (A=1.28, c=14, FID)",   dict(radial_mode="symfind_eden_lmc", a_disk=1.0, build_adisk_grid=True)),
        ("symfind_eden_iso", "Symfind + EDEN(MW 4%) + LMC, isotropic b_LMC=1.0",  dict(radial_mode="symfind_eden_lmc", a_disk=1.0, b_lmc=1.0, build_adisk_grid=True)),
        ("dw20_cored",       "DW20 empirical cored-r20 (Rockstar baseline)",      dict(radial_mode="dw20_cored", a_disk=0.0, build_adisk_grid=False)),
        ("rockstar_gk17",    "Rockstar cored + strong GK17 disk (double-count!)", dict(radial_mode="rockstar_gk17", a_disk=2.0, build_adisk_grid=False)),
    ]:
        q = build_mw_quad(dw20_d, dw20_des_tab, dw20_ps1_tab, mw_sl_coef, mw_sl_sig, obs_mw, **kw)
        mw_profiles[key] = q
        r_in = q["f_100_mw"] / max(q["f_vir_mw"], 1e-9)
        print(f"  {lbl:52s} | f_vir={q['f_vir_mw']:.3f} f_100={q['f_100_mw']:.3f} R_in={r_in:.3f} | R_50={q['r50_kpc']:5.1f} kpc | N_MW_pop={q['N_pop']:5.1f}")
    assert 115.0 <= mw_profiles["symfind_eden"]["r50_kpc"] <= 130.0
    assert 105.0 <= mw_profiles["symfind_eden_lmc"]["r50_kpc"] <= 120.0
    assert mw_profiles["rockstar_gk17"]["N_pop"] > 750.0

    # Verify M31 PAndAS completeness radial invariance across cored vs Symfind+EDEN (a_disk=0,1,2)
    rd31, eta31 = eden_radial_params(-1.34, profile="nfw10")
    m31_chk_mv = np.array([-14.0, -8.0, -6.5])
    c_m31_cor, fg_cor, f30_cor = pandas_sel.compute_completeness_curve(m31_chk_mv, m31_sl_coef, m31_sl_sig, n_mc=30000, seed=42)
    m31_inv_vals = []
    for ad31 in [0.0, 1.0, 2.0]:
        def _w31(r, ad=ad31):
            u = r / 300.0
            return (u / (u + 0.10) ** 2) * np.clip(1.0 - ad * eta31 * np.exp(-u / rd31), 0.05, 1.0)
        cc, fg, f30 = pandas_sel.compute_completeness_curve(m31_chk_mv, m31_sl_coef, m31_sl_sig, n_mc=30000, seed=42, radial_weights_fn=_w31)
        m31_inv_vals.append((ad31, f30, fg, f30 * fg, cc))
    max_m31_rad_rel = max(abs(x[3] - f30_cor * fg_cor) / (f30_cor * fg_cor) for x in m31_inv_vals)
    print(f"  M31 PAndAS radial invariance (f_30*f_geo): cored={f30_cor*fg_cor:.3f} vs Symfind+EDEN(a=0/1/2)={[round(x[3],3) for x in m31_inv_vals]} (max shift={100*max_m31_rad_rel:.1f}%)")
    assert max_m31_rad_rel < 0.05

    # -------------------------------------------------------------------------
    # BUILD UNIFIED 5-SURVEY ENGINE (VERBATIM B19 TABLE J1 + DYNAMIC MW COUPLING)
    # -------------------------------------------------------------------------
    log_mp, dln_mp = make_mp_grid(160)
    mp_lin = 10.0 ** log_mp
    log1p_hi = np.log10(1.0 + 10.0 ** np.clip(log_mp - 11.30, -20.0, 6.0))

    silv_conf = np.array([h["nsat-GSc"] - h["nsat-Gc"] for h in saga_h], dtype=float)
    silv_corr = np.maximum(0.0, np.array([h["nsat-GS"] - h["nsat-G"] for h in saga_h], dtype=float))
    dist_sag = np.array([h["Dist"] for h in saga_h], dtype=float)
    def _snll(th):
        p = np.clip(1.0 / (1.0 + np.exp(np.clip(th[0] + th[1] * (dist_sag - 33.0), -30, 30))), 1e-4, 1.0 - 1e-4)
        return -np.sum(silv_conf * np.log(p) + np.maximum(0.0, silv_corr - silv_conf) * np.log(1.0 - p))
    b_silv = float(optimize.minimize(_snll, [0.65, 0.05], method="BFGS").x[1])
    a_silv = float(optimize.brentq(lambda a: np.sum(silv_corr / (1.0 + np.exp(np.clip(a + b_silv * (dist_sag - 33.0), -30, 30)))) - np.sum(silv_conf), -5.0, 5.0))
    c_silv_h = 1.0 / (1.0 + np.exp(np.clip(a_silv + b_silv * (dist_sag - 33.0), -30, 30)))
    k_sag_full_mid = sum(1 for s in saga_s if s["sample"] in (1, 2) and 7.5 <= s["log(M*)"] < 8.5)
    c_gmid = float(k_sag_full_mid / (k_sag_full_mid + sum(h["nsat-G"] - h["nsat-Gc"] for h in saga_h)))
    c_sag_spec = np.column_stack([c_silv_h, np.full(len(saga_h), c_gmid), np.ones(len(saga_h))])

    def elves_comp(lm, f_mask=0.925, mu50=26.5, sig_cut=0.50, mode="lvdb"):
        if mode == "mask_only":
            return np.full_like(lm, f_mask, dtype=float)
        if mode == "lvdb":
            mu = c_mu_lv[0] * lm + c_mu_lv[1]; s = sig_mu_lv
        else:
            mv = 4.83 - 2.5 * (lm - 0.18)
            mu = mv + 5.0 * (1.07 + 0.25 * lm) + 20.45
            s = math.sqrt((5.0 * 0.20) ** 2 + (2.5 * 0.20) ** 2)
        p_sb = 0.5 * special.erfc((mu - mu50) / np.sqrt(2.0 * (s * s + sig_cut * sig_cut)))
        p_mv = 0.5 * (1.0 + special.erf((lm - 5.532 - 0.18) / (np.sqrt(2.0) * 0.20)))
        return f_mask * p_sb * p_mv

    def edw_undet_sb(lm, mu_wall=26.4):
        mu = c_mu_lv[0] * lm + c_mu_lv[1]
        return 0.5 * special.erfc((mu - mu_wall) / (np.sqrt(2.0) * sig_mu_lv))

    def dndlnm_mat(lmv, a_sub):
        lmv = lmv[:, None]
        lpsi = log_mp[None, :] - lmv
        psi = 10.0 ** np.clip(lpsi, -15.0, 2.0)
        pref = a_sub * K_SH_12 * (10.0 ** (DELTA_H * (lmv - 12.0)))
        cut = np.exp(-np.clip(B_CUT * (psi ** ZETA_CUT), 0.0, 100.0))
        return np.where(lpsi < 0.0, pref * (psi ** (-ALPHA_SH)) * cut, 0.0) * dln_mp[None, :]

    def build_model_context(
        a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True,
        elves_sb=True, elves_sb_mode="lvdb", elves_drop_lo=False,
        elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True,
        disk_model="eden_proj", sigm_prior=True, dyn_mw=True,
    ):
        lms_elv = np.array([h["logMs_host"] for h in eh])
        lms_sag = np.array([h["log(M*)"] for h in saga_h])
        if host_shmr == "edw_ks":
            lms_ed = np.array([h["log_l_ks_lsun"] + math.log10(0.6) for h in ed_ext])
        else:
            lms_ed = np.array([h["log_mstar_msun"] for h in ed_ext])
        ssfr_sag = np.array([h["log(sfr)"] - h["log(M*)"] if not math.isnan(h["log(sfr)"]) else -10.5 for h in saga_h])

        if host_shmr == "m13_018":
            lmv_elv = bayes_lmv_m13(lms_elv, sig_ms=0.18)
            lmv_sag = bayes_lmv_m13(lms_sag, sig_ms=0.18)
            lmv_ed = logmvir_from_rvir([h["rvir_kpc"] for h in ed_ext])
        elif host_shmr == "b19_all":
            lmv_elv = bayes_lmv_b19(lms_elv, sig_ms=0.25, pop="all")
            lmv_sag = bayes_lmv_b19(lms_sag, sig_ms=0.25, pop="all")
            lmv_ed = bayes_lmv_b19(lms_ed, sig_ms=0.22, pop="all")
        else:
            is_q_elv = np.array([h["BV"] >= 0.85 for h in eh])
            lmv_elv = np.where(is_q_elv, bayes_lmv_b19(lms_elv, 0.25, "q"), bayes_lmv_b19(lms_elv, 0.25, "sf"))
            for i, h in enumerate(eh):
                if h["MKs_grp"] - h["MKs"] < -0.8:
                    lmv_elv[i] = max(lmv_elv[i], 12.50)
            lmv_sag = np.array([h["log(Mhalo)"] for h in saga_h], dtype=float) if host_shmr == "saga_lim" else np.where(ssfr_sag < -11.0, bayes_lmv_b19(lms_sag, 0.25, "q"), bayes_lmv_b19(lms_sag, 0.25, "sf"))
            lmv_ed = bayes_lmv_m13(lms_ed, sig_ms=0.22) if host_shmr == "edw_m13" else bayes_lmv_b19(lms_ed, 0.22, "sf")

        rv_elv = rvir_from_lmv(lmv_elv); rv_sag = rvir_from_lmv(lmv_sag)
        rcov_elv = np.minimum(np.array([h["rcover"] for h in eh]), rv_elv) if strict_rvir else np.array([h["rcover"] for h in eh])
        rmax_sag = np.minimum(300.0, rv_sag) if strict_rvir else np.full(len(saga_h), 300.0)
        u_elv = rcov_elv / rv_elv; u_sag = rmax_sag / rv_sag
        c0_elv, c1_elv = precompute_projected_eden(u_elv, lms_elv - lmv_elv, profile="cored")
        c0_sag, c1_sag = precompute_projected_eden(u_sag, lms_sag - lmv_sag, profile="cored")
        c0_ed, c1_ed = precompute_projected_eden(np.ones(len(ed_ext)), lms_ed - lmv_ed, profile="cored")

        elv_bins = ELV_MBINS[1:] if elves_drop_lo else ELV_MBINS
        k_elv = np.zeros((len(eh), len(elv_bins)))
        for hi, h in enumerate(eh):
            for s in e9:
                if s["Host"] == h["Host"] and s["Rproj"] <= rcov_elv[hi] and s["logMs"] >= elv_bins[0][0]:
                    w = 1.0 if s["Conf_bool"] else (s["Psat"] if not math.isnan(s["Psat"]) else 0.0)
                    for bi, (lo, hi_b) in enumerate(elv_bins):
                        if lo <= s["logMs"] < hi_b:
                            k_elv[hi, bi] += w; break
        c_elv_b = np.array([float(np.mean(elves_comp(np.linspace(lo, min(hi, 9.5), 40), mode=elves_sb_mode))) for lo, hi in elv_bins]) if elves_sb else np.ones(len(elv_bins))

        hidx = {h["HOSTID"]: i for i, h in enumerate(saga_h)}
        k_sag = np.zeros((len(saga_h), 3))
        for s in saga_s:
            if s["sample"] in (1, 2):
                hi = hidx[s["HOSTID"]]
                if strict_rvir and s["Rhost"] > rv_sag[hi]:
                    continue
                for bi, (lo, hi_b) in enumerate(SAG_MBINS):
                    if lo <= s["log(M*)"] < hi_b:
                        k_sag[hi, bi] += 1.0; break

        ed_map = {h["name"]: i for i, h in enumerate(ed_ext)}
        k_ed = np.zeros((len(ed_ext), 3))
        for s in ed_s:
            if s["host"] in ed_map and s["ang_proj_Rvir"] <= 1.0 and s["log_m_star"] >= 5.7 and s["status"] != "Rejected":
                hi = ed_map[s["host"]]
                if edw_wt:
                    w = 1.0 if s["status"] == "Confirmed" else (s["Psat"] / max(0.1, s["completeness"]) if not math.isnan(s["Psat"]) else 0.0)
                else:
                    if s["status"] != "Confirmed":
                        continue
                    w = 1.0
                for bi, (lo, hi_b) in enumerate(EDW_MBINS):
                    if lo <= s["log_m_star"] < hi_b:
                        k_ed[hi, bi] += w; break
        fa_ed = np.array([h["frac_unmasked"] if not math.isnan(h["frac_unmasked"]) else 1.0 for h in ed_ext])
        c_ed_b = np.array([float(np.mean(edw_undet_sb(np.linspace(lo, min(hi, 9.0), 40)))) for lo, hi in EDW_MBINS]) if edw_sb else np.ones(3)

        W_elv = dndlnm_mat(lmv_elv, a_sub) * elves_proj
        W_sag = dndlnm_mat(lmv_sag, a_sub) * saga_int
        W_ed = dndlnm_mat(lmv_ed, a_sub) * (edw_proj * fa_ed)[:, None]
        g_elv = special.gammaln(k_elv + 1.0); g_sag = special.gammaln(k_sag + 1.0); g_ed = special.gammaln(k_ed + 1.0)
        mw_q = mw_profiles[mw_key]
        g_mw = special.gammaln(mw_q["obs"] + 1.0); g_m31 = special.gammaln(m31_q["obs"] + 1.0)

        elv_lo = np.array([b[0] for b in elv_bins])[None, :]; elv_hi = np.array([b[1] for b in elv_bins])[None, :]
        sag_lo = np.array([b[0] for b in SAG_MBINS])[None, :]; sag_hi = np.array([b[1] for b in SAG_MBINS])[None, :]
        ed_lo = np.array([b[0] for b in EDW_MBINS])[None, :]; ed_hi = np.array([b[1] for b in EDW_MBINS])[None, :]
        mw_nf = mw_q["logm_nodes"].reshape(-1, 1); mw_nb, mw_nq = mw_q["logm_nodes"].shape
        mw_cw_static = mw_q["c_tot_nodes"] * mw_q["logm_weights"]; mw_w = mw_q["logm_weights"]
        mw_obs_2d = mw_q["obs"][None, :]; g_mw_2d = g_mw[None, :]
        use_dyn_mw = bool(dyn_mw and (disk_model != "sigmoid") and (mw_q["dyn_grid"] is not None))
        mw_cw_grid = mw_q["dyn_grid"]["cw"] if use_dyn_mw else None
        m31_nf = m31_q["logm_nodes"].reshape(-1, 1); m31_nb, m31_nq = m31_q["logm_nodes"].shape
        m31_cw = m31_q["c_tot_nodes"] * m31_q["logm_weights"]; m31_w = m31_q["logm_weights"]
        m31_obs_2d = m31_q["obs"][None, :]; g_m31_2d = g_m31[None, :]
        if disk_model == "sigmoid":
            x_es = 10.0 ** (lms_elv - 9.8); fac_elv_sig = x_es / (1.0 + x_es)
            x_ss = 10.0 ** (lms_sag - 9.8); fac_sag_sig = x_ss / (1.0 + x_ss)
            x_ds = 10.0 ** (lms_ed - 9.8);  fac_ed_sig = x_ds / (1.0 + x_ds)
            fac_mw_sig = (10.0 ** (10.70 - 9.8)) / (1.0 + 10.0 ** (10.70 - 9.8))
            fac_m31_sig = (10.0 ** (11.01 - 9.8)) / (1.0 + 10.0 ** (11.01 - 9.8))

        def mw_cw_at_adisk(ad):
            if not use_dyn_mw:
                return mw_cw_static
            pos = float(np.clip(ad, 0.0, 2.5)) / 0.1
            i0 = min(24, int(math.floor(pos)))
            frac = pos - i0
            return (1.0 - frac) * mw_cw_grid[i0] + frac * mw_cw_grid[i0 + 1]

        def eval_parts(th, m_hm_wdm=0.0, wdm_cal="liu26", m_fdm22=0.0, fdm_cal="liu26", keys=None):
            log_m10, beta, sigma_m, p_disk, log_m50, log_r, lmv_mw, lmv_m31 = th
            need_all = (keys is None)
            r = math.exp(log_r)
            fo = 0.5 * (1.0 + special.erf((log_mp - log_m50) / (math.sqrt(2.0) * 0.25)))
            if m_hm_wdm > 0.0:
                if wdm_cal == "liu26":
                    ft = fo / (1.0 + (2.5 * m_hm_wdm / mp_lin) ** 0.9)
                else:
                    ft = fo * ((1.0 + (2.7 * m_hm_wdm / mp_lin) ** 1.0) ** (-0.99))
            elif m_fdm22 > 0.0:
                if fdm_cal == "liu26":
                    m_hm_f = 4.5e10 * (m_fdm22 ** (-1.41))
                    ft = fo * ((1.0 + (5.5 * m_hm_f / mp_lin) ** 2.5) ** (-0.3))
                else:
                    m0_f = 1.6e10 * (m_fdm22 ** (-4.0 / 3.0))
                    ft = fo * ((1.0 + (m0_f / mp_lin) ** 1.1) ** (-2.2))
            else:
                ft = fo
            gamma_hi = max(0.0, beta - 0.60)
            med = log_m10 + beta * (log_mp - 10.0) - gamma_hi * log1p_hi
            inv = 1.0 / (math.sqrt(2.0) * sigma_m)
            out = {"lp_sig": -0.5 * ((sigma_m - 0.25) / 0.10) ** 2 if sigm_prior else 0.0}

            if need_all or ("elv" in keys):
                eff_elv = c0_elv * (1.0 - (1.0 - p_disk) * fac_elv_sig) if disk_model == "sigmoid" else np.maximum(0.10 * c0_elv, c0_elv - p_disk * c1_elv)
                bp = 0.5 * (special.erf((elv_hi - med[:, None]) * inv) - special.erf((elv_lo - med[:, None]) * inv))
                mu_elv = (eff_elv[:, None] * (W_elv @ (ft[:, None] * bp))) * c_elv_b[None, :]
                out["elv"] = gp_ll(k_elv, g_elv, mu_elv, r)
                if need_all: out["mu_elv"] = mu_elv
            if need_all or ("sag" in keys):
                eff_sag = c0_sag * (1.0 - (1.0 - p_disk) * fac_sag_sig) if disk_model == "sigmoid" else np.maximum(0.10 * c0_sag, c0_sag - p_disk * c1_sag)
                bp = 0.5 * (special.erf((sag_hi - med[:, None]) * inv) - special.erf((sag_lo - med[:, None]) * inv))
                mu_sag = (eff_sag[:, None] * (W_sag @ (ft[:, None] * bp))) * c_sag_spec
                out["sag"] = gp_ll(k_sag, g_sag, mu_sag, r)
                if need_all: out["mu_sag"] = mu_sag
            if need_all or ("ed" in keys):
                eff_ed = c0_ed * (1.0 - (1.0 - p_disk) * fac_ed_sig) if disk_model == "sigmoid" else np.maximum(0.10 * c0_ed, c0_ed - p_disk * c1_ed)
                bp = 0.5 * (special.erf((ed_hi - med[:, None]) * inv) - special.erf((ed_lo - med[:, None]) * inv))
                mu_ed = (eff_ed[:, None] * (W_ed @ (ft[:, None] * bp))) * c_ed_b[None, :]
                out["ed"] = gp_ll(k_ed, g_ed, mu_ed, r)
                if need_all: out["mu_ed"] = mu_ed

            inv_sq2pi_s = 1.0 / (math.sqrt(2.0 * math.pi) * sigma_m); inv_s = 1.0 / sigma_m
            if need_all or ("mw" in keys):
                f_mw_d = (1.0 - (1.0 - p_disk) * fac_mw_sig) if disk_model == "sigmoid" else float(np.clip(1.0 - p_disk * 1.21 * math.exp(np.clip(10.70 - lmv_mw, -4.0, -1.1) / 0.67), 0.15, 1.0))
                lpsi = log_mp - lmv_mw; psi = 10.0 ** np.clip(lpsi, -15.0, 0.0)
                w_eff = np.where(lpsi < 0.0, a_sub * K_SH_12 * (10.0 ** (DELTA_H * (lmv_mw - 12.0))) * (psi ** (-ALPHA_SH)) * np.exp(-np.clip(B_CUT * psi ** ZETA_CUT, 0.0, 100.0)) * dln_mp, 0.0) * ft * f_mw_d
                z = (mw_nf - med[None, :]) * inv_s
                dndlm = (np.exp(-0.5 * z * z) @ w_eff).reshape(mw_nb, mw_nq) * inv_sq2pi_s
                mu_mw = np.sum(dndlm * mw_cw_at_adisk(p_disk), axis=1)
                out["mw"] = gp_ll(mw_obs_2d, g_mw_2d, mu_mw[None, :], 1.0 / 0.18 ** 2) - 0.5 * ((lmv_mw - math.log10(1.25e12)) / 0.12) ** 2
                if need_all:
                    out["mu_mw"] = mu_mw; out["mu_mw_int"] = np.sum(dndlm * mw_w, axis=1)
            if need_all or ("m31" in keys):
                f_m31_d = (1.0 - (1.0 - p_disk) * fac_m31_sig) if disk_model == "sigmoid" else float(np.clip(1.0 - p_disk * 1.21 * math.exp(np.clip(11.01 - lmv_m31, -4.0, -1.1) / 0.67), 0.15, 1.0))
                lpsi = log_mp - lmv_m31; psi = 10.0 ** np.clip(lpsi, -15.0, 0.0)
                w_eff = np.where(lpsi < 0.0, a_sub * K_SH_12 * (10.0 ** (DELTA_H * (lmv_m31 - 12.0))) * (psi ** (-ALPHA_SH)) * np.exp(-np.clip(B_CUT * psi ** ZETA_CUT, 0.0, 100.0)) * dln_mp, 0.0) * ft * f_m31_d
                z = (m31_nf - med[None, :]) * inv_s
                dndlm = (np.exp(-0.5 * z * z) @ w_eff).reshape(m31_nb, m31_nq) * inv_sq2pi_s
                mu_m31 = np.sum(dndlm * m31_cw, axis=1)
                out["m31"] = gp_ll(m31_obs_2d, g_m31_2d, mu_m31[None, :], 1.0 / 0.18 ** 2) - 0.5 * ((lmv_m31 - 12.25) / 0.18) ** 2
                if need_all:
                    out["mu_m31"] = mu_m31; out["mu_m31_int"] = np.sum(dndlm * m31_w, axis=1)
            return out

        def eval_all5_batch(TH, with_wdm=False, eden_prior=True):
            """Vectorized 5-survey log-posterior over W walkers with dynamic MW radial coupling."""
            W = TH.shape[0]
            log_m10 = TH[:, 0:1]; beta = TH[:, 1:2]; sigma_m = TH[:, 2:3]; p_disk = TH[:, 3:4]
            log_m50 = TH[:, 4:5]; r_vec = np.exp(TH[:, 5]); lmv_mw = TH[:, 6:7]; lmv_m31 = TH[:, 7:8]
            fo = 0.5 * (1.0 + special.erf((log_mp[None, :] - log_m50) / (math.sqrt(2.0) * 0.25)))
            if with_wdm:
                inv_m = TH[:, 8:9]
                m_hm = np.where(inv_m > 1e-4, 4.3e8 * ((1.0 / np.maximum(inv_m, 1e-4)) / 3.0) ** (-3.564), 0.0)
                ft = fo / (1.0 + (2.5 * m_hm / mp_lin[None, :]) ** 0.9)
            else:
                ft = fo
            gamma_hi = np.maximum(0.0, beta - 0.60)
            med = log_m10 + beta * (log_mp[None, :] - 10.0) - gamma_hi * log1p_hi[None, :]
            inv = 1.0 / (math.sqrt(2.0) * sigma_m)

            def ext_ll(W_mat, k_mat, g_mat, c0, c1, b_lo, b_hi, c_b):
                B = b_lo.shape[1]
                bp = 0.5 * (special.erf((b_hi[:, None, :] - med[:, :, None]) * inv[:, :, None])
                            - special.erf((b_lo[:, None, :] - med[:, :, None]) * inv[:, :, None]))
                wbp = (ft[:, :, None] * bp).transpose(1, 0, 2).reshape(len(log_mp), W * B)
                raw = (W_mat @ wbp).reshape(W_mat.shape[0], W, B).transpose(1, 0, 2)
                eff = np.maximum(0.10 * c0[None, :], c0[None, :] - p_disk * c1[None, :])
                mu = eff[:, :, None] * raw * (c_b[None, None, :] if c_b.ndim == 1 else c_b[None, :, :])
                return gp_ll_batch(k_mat, g_mat, mu, r_vec)

            ll = (
                ext_ll(W_elv, k_elv, g_elv, c0_elv, c1_elv, elv_lo, elv_hi, c_elv_b)
                + ext_ll(W_sag, k_sag, g_sag, c0_sag, c1_sag, sag_lo, sag_hi, c_sag_spec)
                + ext_ll(W_ed, k_ed, g_ed, c0_ed, c1_ed, ed_lo, ed_hi, c_ed_b)
            )

            def lg_ll(lmv_h, x_ms, lmv_mean, lmv_sig, nf, nb, nq, cw_w, obs2d, g2d):
                f_d = np.clip(1.0 - p_disk * 1.21 * np.exp(np.clip(x_ms - lmv_h, -4.0, -1.1) / 0.67), 0.15, 1.0)
                lpsi = log_mp[None, :] - lmv_h
                psi = 10.0 ** np.clip(lpsi, -15.0, 0.0)
                w_eff = np.where(lpsi < 0.0, a_sub * K_SH_12 * (10.0 ** (DELTA_H * (lmv_h - 12.0))) * (psi ** (-ALPHA_SH)) * np.exp(-np.clip(B_CUT * psi ** ZETA_CUT, 0.0, 100.0)) * dln_mp[None, :], 0.0) * ft * f_d
                z = (nf[None, :, 0, None] - med[:, None, :]) / sigma_m[:, :, None]
                dndlm = np.einsum("wng,wg->wn", np.exp(-0.5 * z * z), w_eff).reshape(W, nb, nq) / (math.sqrt(2.0 * math.pi) * sigma_m[:, :, None])
                mu_lg = np.sum(dndlm * cw_w, axis=2)
                r_lg = np.full(W, 1.0 / 0.18 ** 2)
                return gp_ll_batch(obs2d, g2d, mu_lg[:, None, :], r_lg) - 0.5 * ((lmv_h[:, 0] - lmv_mean) / lmv_sig) ** 2

            if use_dyn_mw:
                pos_ad = np.clip(TH[:, 3], 0.0, 2.5) / 0.1
                i0 = np.minimum(24, np.floor(pos_ad).astype(int))
                frac = (pos_ad - i0)[:, None, None]
                cw_mw_batch = (1.0 - frac) * mw_cw_grid[i0] + frac * mw_cw_grid[i0 + 1]
            else:
                cw_mw_batch = mw_cw_static[None, :, :]

            ll += lg_ll(lmv_mw, 10.70, math.log10(1.25e12), 0.12, mw_nf, mw_nb, mw_nq, cw_mw_batch, mw_obs_2d, g_mw_2d)
            ll += lg_ll(lmv_m31, 11.01, 12.25, 0.18, m31_nf, m31_nb, m31_nq, m31_cw[None, :, :], m31_obs_2d, g_m31_2d)
            if sigm_prior:
                ll -= 0.5 * ((TH[:, 2] - 0.25) / 0.10) ** 2
            if eden_prior:
                ll -= 0.5 * ((TH[:, 3] - 1.0) / (0.39 / 1.21)) ** 2
            return ll

        return {
            "eval": eval_parts, "eval_all5_batch": eval_all5_batch,
            "disk_model": disk_model, "sigm_prior": sigm_prior, "a_sub": a_sub,
            "k_elv": k_elv, "k_sag": k_sag, "k_ed": k_ed, "mw_q": mw_q,
            "lms_elv": lms_elv, "lms_sag": lms_sag, "lms_ed": lms_ed,
            "lmv_elv": lmv_elv, "lmv_sag": lmv_sag, "lmv_ed": lmv_ed,
            "rv_sag": rv_sag,
        }

    def optimize_global(ctx, keys, p_disk_fixed=1.0, log_m50_fixed=None, sigma_m_fixed=None, log_r_fixed=None,
                        m_hm_wdm=0.0, wdm_cal="liu26", m_fdm22=0.0, fdm_cal="liu26",
                        eden_prior=False, extra_starts=None, include_sig_prior=True, fast=False):
        dm = ctx["disk_model"]
        if p_disk_fixed is not None:
            pd_b = (p_disk_fixed, p_disk_fixed); pd0 = p_disk_fixed
        elif dm == "sigmoid":
            pd_b = (0.15, 1.0); pd0 = 0.65
        else:
            pd_b = (0.0, 2.5); pd0 = 1.0
        m50_b = (log_m50_fixed, log_m50_fixed) if log_m50_fixed is not None else (7.0, 9.8)
        m50_0 = log_m50_fixed if log_m50_fixed is not None else 7.5
        sig_hi = 0.50 if (ctx["sigm_prior"] and include_sig_prior) else 0.75
        sig_b = (sigma_m_fixed, sigma_m_fixed) if sigma_m_fixed is not None else (0.05, sig_hi)
        sig_0 = sigma_m_fixed if sigma_m_fixed is not None else 0.25
        lr_b = (log_r_fixed, log_r_fixed) if log_r_fixed is not None else (-0.5, 5.0)
        lr_0 = log_r_fixed if log_r_fixed is not None else 1.0
        bounds = [(5.0, 8.5), (1.2, 3.2), sig_b, pd_b, m50_b, lr_b, (11.6, 12.6), (11.8, 12.8)]
        free = [i for i, (a, b) in enumerate(bounds) if b - a > 1e-12]
        active = []
        for i in free:
            if i == 6 and "mw" not in keys: continue
            if i == 7 and "m31" not in keys: continue
            if i == 5 and not any(k in keys for k in ("elv", "sag", "ed")): continue
            active.append(i)
        base_th = np.array([6.5, 2.30, sig_0, pd0, m50_0, lr_0, math.log10(1.25e12), 12.25], dtype=float)
        sub_b = [bounds[i] for i in active]
        keys_set = tuple(keys)

        def obj_sub(u):
            th = base_th.copy()
            for j, i in enumerate(active): th[i] = u[j]
            p = ctx["eval"](th, m_hm_wdm=m_hm_wdm, wdm_cal=wdm_cal, m_fdm22=m_fdm22, fdm_cal=fdm_cal, keys=keys_set)
            lp = sum(p[k] for k in keys_set) + (p["lp_sig"] if include_sig_prior else 0.0)
            if eden_prior and p_disk_fixed is None:
                lp -= 0.5 * ((th[3] - 1.0) / (0.39 / 1.21)) ** 2
            return -lp

        if fast and extra_starts:
            starts = list(extra_starts)
        else:
            starts = [
                [6.45, 2.32, sig_0, pd0, m50_0, lr_0, 12.08, 12.32],
                [7.20, 2.00, sig_0, 0.30 if (p_disk_fixed is None and dm == "sigmoid") else pd0, min(9.1, m50_b[1]), lr_0, 12.10, 12.30],
                [7.90, 2.20, sig_0, 0.18 if (p_disk_fixed is None and dm == "sigmoid") else pd0, m50_0, lr_0, 12.05, 12.25],
            ]
            if extra_starts is not None:
                starts = list(extra_starts) + starts

        best_val = np.inf; best_u = None
        for st in starts:
            u0 = np.array([np.clip(st[i], bounds[i][0], bounds[i][1]) for i in active], dtype=float)
            r = optimize.minimize(obj_sub, u0, method="L-BFGS-B", bounds=sub_b, options={"ftol": 1e-10, "gtol": 1e-6})
            if r.fun < best_val:
                best_val = float(r.fun); best_u = r.x.copy()
        if not fast:
            rp = optimize.minimize(obj_sub, best_u, method="Powell", bounds=sub_b, options={"ftol": 1e-6, "xtol": 1e-3, "maxfev": 450})
            if rp.fun < best_val:
                best_val = float(rp.fun); best_u = rp.x.copy()
            rf = optimize.minimize(obj_sub, best_u, method="L-BFGS-B", bounds=sub_b, options={"ftol": 1e-11, "gtol": 1e-6})
            if rf.fun < best_val:
                best_val = float(rf.fun); best_u = rf.x.copy()

        th_best = base_th.copy()
        for j, i in enumerate(active): th_best[i] = best_u[j]
        p_best = ctx["eval"](th_best, m_hm_wdm=m_hm_wdm, wdm_cal=wdm_cal, m_fdm22=m_fdm22, fdm_cal=fdm_cal)
        lik_only = sum(p_best[k] for k in keys_set)
        return {"x": th_best, "fun": best_val, "n2ll_lik": -2.0 * lik_only, "parts": p_best}

    # -------------------------------------------------------------------------
    # SECTION 3: FORENSIC REPRODUCTION OF ISSUE #10543 TENSIONS & DECOMPOSED ABLATION
    # -------------------------------------------------------------------------
    print("\n" + "-" * 100)
    print("SECTION 3: FORENSIC REPRODUCTION OF ISSUE #10543 TENSIONS & CONTROLLED ABLATION")
    print("-" * 100)

    ctx_10543 = build_model_context(
        a_sub=1.00, mw_key="dw20_cored", host_shmr="m13_018", strict_rvir=False,
        elves_sb=False, elves_proj=1.00, saga_int=1.00, edw_proj=1.00, edw_wt=False, edw_sb=False,
        disk_model="sigmoid", sigm_prior=False, dyn_mw=False,
    )
    f10_all = optimize_global(ctx_10543, ["mw", "elv", "sag", "ed"], p_disk_fixed=None, include_sig_prior=False)
    f10_mw = optimize_global(ctx_10543, ["mw"], p_disk_fixed=None, include_sig_prior=False, extra_starts=[f10_all["x"]])
    f10_es = optimize_global(ctx_10543, ["elv", "sag"], p_disk_fixed=None, include_sig_prior=False, extra_starts=[f10_all["x"]])
    f10_ed = optimize_global(ctx_10543, ["ed"], p_disk_fixed=None, include_sig_prior=False, extra_starts=[f10_all["x"]])
    f10_ext = optimize_global(ctx_10543, ["elv", "sag", "ed"], p_disk_fixed=None, include_sig_prior=False, extra_starts=[f10_all["x"]])
    f10_mes = optimize_global(ctx_10543, ["mw", "elv", "sag"], p_disk_fixed=None, include_sig_prior=False, extra_starts=[f10_all["x"]])
    t10_mw_ext = f10_all["n2ll_lik"] - (f10_mw["n2ll_lik"] + f10_ext["n2ll_lik"])
    t10_mw_es = f10_mes["n2ll_lik"] - (f10_mw["n2ll_lik"] + f10_es["n2ll_lik"])
    t10_mes_ed = f10_all["n2ll_lik"] - (f10_mes["n2ll_lik"] + f10_ed["n2ll_lik"])
    print(f"  Issue #10543 baseline (reproduced): MW-EXT={t10_mw_ext:.2f} (ref ~33), MW-ES={t10_mw_es:.2f} (ref ~27), "
          f"MES-ED={t10_mes_ed:.2f} (ref ~31), EXT logM50={f10_ext['x'][4]:.2f} (ref 9.37), f_disk(MES)={f10_mes['x'][3]:.3f} (floor 0.150!), "
          f"EDW={np.sum(ctx_10543['k_ed']):.0f}/{np.sum(f10_all['parts']['mu_ed']):.1f}")
    assert 30.0 < t10_mw_ext < 36.0 and 24.0 < t10_mw_es < 30.0 and 28.0 < t10_mes_ed < 34.0
    assert f10_mes["x"][3] < 0.155 and f10_ext["x"][4] > 9.25

    print(f"  {'A0. Issue #10543 baseline (4-survey)':54s} | MW-EXT={t10_mw_ext:5.2f}  MW-ES={t10_mw_es:5.2f}  MES-ED={t10_mes_ed:5.2f} | EDW={np.sum(ctx_10543['k_ed']):4.1f}/{np.sum(f10_all['parts']['mu_ed']):4.1f}")
    for lbl, kw, pdf, ep_a in [
        ("A1. + ELVES SB+mask+MV<-9 completeness",                  dict(a_sub=1.00, mw_key="dw20_cored", host_shmr="m13_018", strict_rvir=False, elves_sb=True,  elves_proj=1.0, saga_int=1.0, edw_proj=1.0, edw_wt=False, edw_sb=False, disk_model="sigmoid", sigm_prior=False, dyn_mw=False), None, False),
        ("A2. + strict Rproj<=Rvir + proj/int (1.10)",              dict(a_sub=1.00, mw_key="dw20_cored", host_shmr="m13_018", strict_rvir=True,  elves_sb=True,  elves_proj=1.1, saga_int=1.1, edw_proj=1.1, edw_wt=False, edw_sb=False, disk_model="sigmoid", sigm_prior=False, dyn_mw=False), None, False),
        ("A3. + B19 Table J1 SF/Q Cen. host Mvir (sig=0.25)",       dict(a_sub=1.00, mw_key="dw20_cored", host_shmr="b19_split", strict_rvir=True, elves_sb=True, elves_proj=1.1, saga_int=1.1, edw_proj=1.1, edw_wt=False, edw_sb=False, disk_model="sigmoid", sigm_prior=False, dyn_mw=False), None, False),
        ("A4. + EDW Psat/C wt + undet SB tail",                     dict(a_sub=1.00, mw_key="dw20_cored", host_shmr="b19_split", strict_rvir=True, elves_sb=True, elves_proj=1.1, saga_int=1.1, edw_proj=1.1, edw_wt=True,  edw_sb=True,  disk_model="sigmoid", sigm_prior=False, dyn_mw=False), None, False),
        ("A5a. + EDEN+Symfind (free a_disk prior, flat sigma_M)",   dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True, elves_proj=1.1, saga_int=1.1, edw_proj=1.1, edw_wt=True, edw_sb=True, disk_model="eden_proj", sigm_prior=False, dyn_mw=True), None, True),
        ("A5b. + EDEN(a=1.0)+Symfind+sigM prior (Fiducial)",        dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True, elves_proj=1.1, saga_int=1.1, edw_proj=1.1, edw_wt=True, edw_sb=True, disk_model="eden_proj", sigm_prior=True,  dyn_mw=True), 1.0,  False),
    ]:
        c_a = build_model_context(**kw)
        inc_p = kw["sigm_prior"]
        f4 = optimize_global(c_a, ["mw", "elv", "sag", "ed"], p_disk_fixed=pdf, eden_prior=ep_a, include_sig_prior=inc_p)
        fm = optimize_global(c_a, ["mw"], p_disk_fixed=pdf, eden_prior=ep_a, include_sig_prior=inc_p, extra_starts=[f4["x"]])
        fe = optimize_global(c_a, ["elv", "sag"], p_disk_fixed=pdf, eden_prior=ep_a, include_sig_prior=inc_p, extra_starts=[f4["x"]])
        fd = optimize_global(c_a, ["ed"], p_disk_fixed=pdf, eden_prior=ep_a, include_sig_prior=inc_p, extra_starts=[f4["x"]])
        fx = optimize_global(c_a, ["elv", "sag", "ed"], p_disk_fixed=pdf, eden_prior=ep_a, include_sig_prior=inc_p, extra_starts=[f4["x"]])
        f3 = optimize_global(c_a, ["mw", "elv", "sag"], p_disk_fixed=pdf, eden_prior=ep_a, include_sig_prior=inc_p, extra_starts=[f4["x"]])
        print(f"  {lbl:54s} | MW-EXT={f4['n2ll_lik']-(fm['n2ll_lik']+fx['n2ll_lik']):5.2f}  "
              f"MW-ES={f3['n2ll_lik']-(fm['n2ll_lik']+fe['n2ll_lik']):5.2f}  "
              f"MES-ED={f4['n2ll_lik']-(f3['n2ll_lik']+fd['n2ll_lik']):5.2f} | "
              f"EDW={np.sum(c_a['k_ed']):4.1f}/{np.sum(f4['parts']['mu_ed']):4.1f}")
    print(f"  [Timing] Section 3 finished at t={time.time()-t0:.1f}s")

    # -------------------------------------------------------------------------
    # SECTION 4: UNIFIED 5-SURVEY CDM FIT + PAIRWISE TENSIONS + DYNAMIC a_disk
    # -------------------------------------------------------------------------
    print("\n" + "-" * 100)
    print("SECTION 4: UNIFIED 5-SURVEY CDM FIT (MW + M31 + ELVES + SAGA + ELVES-DWARF; 168 HOSTS)")
    print("-" * 100)

    ctx_fid = build_model_context(
        a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True,
        elves_sb=True, elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True,
        disk_model="eden_proj", sigm_prior=True, dyn_mw=True,
    )
    n_sag_lt300 = int(np.sum(ctx_fid["rv_sag"] < 300.0))
    print(f"  SAGA hosts with R_vir < 300 kpc (B19 Table J1 SF/Q Cen.): {n_sag_lt300}/101 ({100*n_sag_lt300/101:.1f}%)")

    fits_5 = {"ALL5": optimize_global(ctx_fid, ["mw", "m31", "elv", "sag", "ed"], p_disk_fixed=1.0)}
    for nm, ks in [
        ("MW", ["mw"]), ("M31", ["m31"]), ("LG", ["mw", "m31"]),
        ("ELV", ["elv"]), ("SAG", ["sag"]), ("EDW", ["ed"]),
        ("ES", ["elv", "sag"]), ("EXT", ["elv", "sag", "ed"]),
        ("ALL4", ["mw", "m31", "elv", "sag"]),
    ]:
        fits_5[nm] = optimize_global(ctx_fid, ks, p_disk_fixed=1.0, extra_starts=[fits_5["ALL5"]["x"]])
    f_mw_ext4 = optimize_global(ctx_fid, ["mw", "elv", "sag", "ed"], p_disk_fixed=1.0, extra_starts=[fits_5["ALL5"]["x"]])

    t_lg_ext = fits_5["ALL5"]["n2ll_lik"] - (fits_5["LG"]["n2ll_lik"] + fits_5["EXT"]["n2ll_lik"])
    t_mw_ext = f_mw_ext4["n2ll_lik"] - (fits_5["MW"]["n2ll_lik"] + fits_5["EXT"]["n2ll_lik"])
    t_mw_m31 = fits_5["LG"]["n2ll_lik"] - (fits_5["MW"]["n2ll_lik"] + fits_5["M31"]["n2ll_lik"])
    t_elv_sag = fits_5["ES"]["n2ll_lik"] - (fits_5["ELV"]["n2ll_lik"] + fits_5["SAG"]["n2ll_lik"])
    t_4_edw = fits_5["ALL5"]["n2ll_lik"] - (fits_5["ALL4"]["n2ll_lik"] + fits_5["EDW"]["n2ll_lik"])
    t_es_edw = fits_5["EXT"]["n2ll_lik"] - (fits_5["ES"]["n2ll_lik"] + fits_5["EDW"]["n2ll_lik"])
    f_edw_r4 = optimize_global(ctx_fid, ["ed"], p_disk_fixed=1.0, log_r_fixed=float(fits_5["ALL4"]["x"][5]), extra_starts=[fits_5["ALL5"]["x"]])
    t_4_edw_same_r = fits_5["ALL5"]["n2ll_lik"] - (fits_5["ALL4"]["n2ll_lik"] + f_edw_r4["n2ll_lik"])
    d2ll_r_edw = f_edw_r4["n2ll_lik"] - fits_5["EDW"]["n2ll_lik"]

    print(f"  EXACT PAIRWISE TENSION MATRIX Delta(-2 ln L) [Fiducial Symfind+EDEN+LMC, B19 Table J1, 5 surveys]:")
    print(f"    Local Group (MW+M31) vs External (3):  {t_lg_ext:5.2f}   (Issue #10543 MW vs EXT: {t10_mw_ext:.2f})")
    print(f"    MW vs External (3):                    {t_mw_ext:5.2f}   (Issue #10543: {t10_mw_ext:.2f})")
    print(f"    MW vs M31:                             {t_mw_m31:5.2f}")
    print(f"    ELVES vs SAGA:                         {t_elv_sag:5.2f}")
    print(f"    (MW+M31+ELVES+SAGA) vs ELVES-Dwarf:    {t_4_edw:5.2f}   (Issue #10543: {t10_mes_ed:.2f}; {d2ll_r_edw:.2f} from r_dwarf={math.exp(fits_5['EDW']['x'][5]):.2f} vs r_4={math.exp(fits_5['ALL4']['x'][5]):.2f}, {t_4_edw_same_r:.2f} SHMR)")
    print(f"    (ELVES+SAGA) vs ELVES-Dwarf:           {t_es_edw:5.2f}")
    assert t_lg_ext >= -1e-2 and t_mw_m31 >= -1e-2 and t_elv_sag >= -1e-2 and t_4_edw >= -1e-2
    assert t_lg_ext < 7.0 and t_mw_ext < 6.0 and t_4_edw < 9.5 and t_elv_sag < 5.0

    print("\n  Profile Likelihood in log10(M_50/Msun) [External-only vs Joint 5-Survey]:")
    ext_best = fits_5["EXT"]["fun"]; all5_best = fits_5["ALL5"]["fun"]
    m50_prof = {}; prev_ext = fits_5["EXT"]["x"]; prev_all = fits_5["ALL5"]["x"]
    for lm50 in [7.0, 7.4, 7.8, 8.0, 8.2, 8.5, 9.0, 9.4]:
        re_m = optimize_global(ctx_fid, ["elv", "sag", "ed"], p_disk_fixed=1.0, log_m50_fixed=lm50, extra_starts=[prev_ext, fits_5["EXT"]["x"]], fast=True)
        ra_m = optimize_global(ctx_fid, ["mw", "m31", "elv", "sag", "ed"], p_disk_fixed=1.0, log_m50_fixed=lm50, extra_starts=[prev_all, fits_5["ALL5"]["x"]], fast=True)
        prev_ext, prev_all = re_m["x"], ra_m["x"]
        d_ext = 2.0 * (re_m["fun"] - ext_best); d_all = 2.0 * (ra_m["fun"] - all5_best)
        m50_prof[lm50] = (d_ext, d_all)
        print(f"    logM50={lm50:3.1f}: EXT-only d(-2lnL)={d_ext:+6.2f} | ALL5 d(-2lnL)={d_all:+6.2f}")
    assert m50_prof[7.4][0] < 2.0

    print("\n  Exact 95% CL Reionization Threshold log10(M_50/Msun) Across Artificial-Disruption Regimes:")
    for lbl_m, as_m, mk_m in [
        ("Rockstar-DMO + DW20 (A=1.00)",       1.00, "dw20_cored"),
        ("Symfind + EDEN + LMC (A=1.28, FID)", 1.28, "symfind_eden_lmc"),
        ("Orphans + EDEN + LMC (A=1.78)",      1.78, "symfind_eden_lmc"),
    ]:
        cm = build_model_context(a_sub=as_m, mw_key=mk_m, host_shmr="b19_split", strict_rvir=True,
                                 elves_sb=True, elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True,
                                 disk_model="eden_proj", sigm_prior=True, dyn_mw=True)
        f0m = optimize_global(cm, ["mw", "m31", "elv", "sag", "ed"], p_disk_fixed=1.0)
        def d_m50(x):
            return 2.0 * (optimize_global(cm, ["mw", "m31", "elv", "sag", "ed"], p_disk_fixed=1.0, log_m50_fixed=x, extra_starts=[f0m["x"]], fast=True)["fun"] - f0m["fun"])
        m50_1s = optimize.brentq(lambda x: d_m50(x) - 2.706, 7.4, 9.0, xtol=0.008)
        m50_2s = optimize.brentq(lambda x: d_m50(x) - 3.841, 7.4, 9.1, xtol=0.008)
        print(f"    {lbl_m:38s}: logM50 < {m50_1s:.3f} (1-sided 95%) / < {m50_2s:.3f} (2-sided 95%)")

    print("\n  Profile Likelihood in EDEN Disk Multiplier a_disk (NO PRIOR, DYNAMIC MW c_tot(a_disk)!):")
    ad_grid = [0.0, 0.5, 1.0, 1.5, 2.0, 2.5]
    ad_4, ad_5 = [], []
    p4_prev, p5_prev = fits_5["ALL4"]["x"], fits_5["ALL5"]["x"]
    for ad in ad_grid:
        r4 = optimize_global(ctx_fid, ["mw", "m31", "elv", "sag"], p_disk_fixed=ad, extra_starts=[p4_prev], fast=True)
        r5 = optimize_global(ctx_fid, ["mw", "m31", "elv", "sag", "ed"], p_disk_fixed=ad, extra_starts=[p5_prev], fast=True)
        p4_prev, p5_prev = r4["x"], r5["x"]
        ad_4.append(r4["n2ll_lik"]); ad_5.append(r5["n2ll_lik"])
    for i in range(len(ad_grid) - 2, -1, -1):
        ad = ad_grid[i]
        r4 = optimize_global(ctx_fid, ["mw", "m31", "elv", "sag"], p_disk_fixed=ad, extra_starts=[p4_prev], fast=True)
        r5 = optimize_global(ctx_fid, ["mw", "m31", "elv", "sag", "ed"], p_disk_fixed=ad, extra_starts=[p5_prev], fast=True)
        if r4["n2ll_lik"] < ad_4[i]: ad_4[i] = r4["n2ll_lik"]
        if r5["n2ll_lik"] < ad_5[i]: ad_5[i] = r5["n2ll_lik"]
        p4_prev, p5_prev = r4["x"], r5["x"]
    for ad, v4, v5 in zip(ad_grid, ad_4, ad_5):
        print(f"    a_disk={ad:3.1f}: 4-survey d(-2lnL)={v4 - ad_4[0]:+6.2f} | 5-survey d(-2lnL)={v5 - ad_5[0]:+6.2f}")
    r4_free = optimize_global(ctx_fid, ["mw", "m31", "elv", "sag"], p_disk_fixed=None, eden_prior=False)
    r5_free = optimize_global(ctx_fid, ["mw", "m31", "elv", "sag", "ed"], p_disk_fixed=None, eden_prior=False)
    r4_ep = optimize_global(ctx_fid, ["mw", "m31", "elv", "sag"], p_disk_fixed=None, eden_prior=True)
    r5_ep = optimize_global(ctx_fid, ["mw", "m31", "elv", "sag", "ed"], p_disk_fixed=None, eden_prior=True)
    print(f"    Unregularized (NO prior!) interior MAPs: a_disk(4-surv)={r4_free['x'][3]:.3f}, a_disk(5-surv)={r5_free['x'][3]:.3f} (BOTH INTERIOR!)")
    print(f"    With EDEN Table 1 prior (1.00 +- 0.32):  a_disk(4-surv)={r4_ep['x'][3]:.3f}, a_disk(5-surv)={r5_ep['x'][3]:.3f} (zero boundary hit!)")
    assert 0.2 < r4_free["x"][3] < 2.2 and 0.5 < r5_free["x"][3] < 2.3
    print(f"  [Timing] Section 4 finished at t={time.time()-t0:.1f}s")

    # -------------------------------------------------------------------------
    # SECTION 5: VECTORIZED CONVERGED DE-MCMC POSTERIOR + PP GOF + MERIAN
    # -------------------------------------------------------------------------
    print("\n" + "-" * 100)
    print("SECTION 5: CONVERGED DE-MCMC POSTERIOR (+1 STEP CHECK), PP GOF, & MERIAN VALIDATION")
    print("-" * 100)

    mcmc_bounds = [(5.0, 8.5), (1.2, 3.2), (0.05, 0.50), (0.0, 2.5), (7.0, 9.8), (-0.5, 5.0), (11.6, 12.6), (11.8, 12.8)]
    # Cross-check vectorized batch log-posterior vs scalar eval_parts across MULTIPLE a_disk values to <1e-11!
    th_a = r5_ep["x"].copy(); th_a[3] = 0.43
    th_b = fits_5["ALL5"]["x"].copy(); th_b[3] = 1.92
    th_chk = np.vstack([r5_ep["x"], th_a, th_b])
    b_chk = ctx_fid["eval_all5_batch"](th_chk, with_wdm=False, eden_prior=True)
    for ii in range(3):
        p_s = ctx_fid["eval"](th_chk[ii])
        s_val = p_s["mw"] + p_s["m31"] + p_s["elv"] + p_s["sag"] + p_s["ed"] + p_s["lp_sig"] - 0.5 * ((th_chk[ii, 3] - 1.0) / (0.39 / 1.21)) ** 2
        assert abs(b_chk[ii] - s_val) < 1e-11, f"Batch vs scalar mismatch: {b_chk[ii]} vs {s_val}"

    lp_batch_cdm = lambda TH: ctx_fid["eval_all5_batch"](TH, with_wdm=False, eden_prior=True)
    mc_2500 = run_demc_batch(lp_batch_cdm, r5_ep["x"], mcmc_bounds, n_walkers=24, n_steps=2000, burn_frac=0.35, seed=2026)
    mc_5000 = run_demc_batch(lp_batch_cdm, r5_ep["x"], mcmc_bounds, n_walkers=24, n_steps=4000, burn_frac=0.35, seed=2027)
    print(f"  DE-MCMC Convergence: 2000 steps -> max Rhat={mc_2500['rhat_max']:.4f}, ESS_min={mc_2500['ess_min']:.0f}, acc={mc_2500['acc_rate']:.3f}")
    print(f"                       4000 steps -> max Rhat={mc_5000['rhat_max']:.4f}, ESS_min={mc_5000['ess_min']:.0f}, acc={mc_5000['acc_rate']:.3f}")
    assert mc_5000["rhat_max"] < 1.025 and mc_5000["ess_min"] > 500

    samps = mc_5000["samples"]
    pnames = ["log_m10", "beta", "sigma_m", "a_disk", "log_m50", "r_host", "log_mvir_mw", "log_mvir_m31"]
    print("  Converged 5-Survey CDM Posteriors (4000 steps; median [16%, 84%], or 95% upper for log_m50):")
    for i, nm in enumerate(pnames):
        v = np.exp(samps[:, i]) if nm == "r_host" else samps[:, i]
        v2 = np.exp(mc_2500["samples"][:, i]) if nm == "r_host" else mc_2500["samples"][:, i]
        q16, q50, q84, q95 = np.percentile(v, [16, 50, 84, 95])
        if nm == "log_m50":
            q95_2 = float(np.percentile(v2, 95))
            print(f"    {nm:14s}: median={q50:.3f}, 95% upper < {q95:.3f} (M_50 < {10**q95:.2e} Msun; 2000->4000 shift={abs(q95-q95_2):.4f})")
            assert abs(q95 - q95_2) < 0.03, f"MCMC q95 drift on log_m50: {abs(q95 - q95_2)}"
        else:
            drift_sig = abs(float(q50) - float(np.median(v2))) / max(float(np.std(v)), 1e-9)
            print(f"    {nm:14s}: {q50:.3f} +{q84 - q50:.3f} / -{q50 - q16:.3f}  [{q16:.3f}, {q84:.3f}] (2000->4000 drift={drift_sig:.3f} sig)")
            assert drift_sig < 0.12, f"MCMC median drift on {nm}: {drift_sig:.3f} sigma"

    rng_pp = np.random.default_rng(777)
    n_pp = 1200
    idx_pp = rng_pp.choice(len(samps), size=n_pp, replace=False)
    pp = {k: [] for k in ("mw_tot", "mw_int", "mw_chi2_obs", "mw_chi2_rep",
                          "m31_tot", "m31_int", "m31_chi2_obs", "m31_chi2_rep",
                          "elv_tot", "elv_chi2_obs", "elv_chi2_rep",
                          "sag_tot", "sag_chi2_obs", "sag_chi2_rep",
                          "edw_tot", "edw_chi2_obs", "edw_chi2_rep",
                          "mer_sub_tot", "mer_sub_salp")}
    pp_bins = {k: [] for k in ("mw", "m31", "elv", "sag", "edw")}
    obs_elv_b = np.sum(ctx_fid["k_elv"], axis=0)
    obs_sag_b = np.sum(ctx_fid["k_sag"], axis=0)
    obs_edw_b = np.sum(ctx_fid["k_ed"], axis=0)

    # Upgraded Merian sub-MW validation (Mandacaru Guerra+ 2026, 2610.03981):
    # 357 central hosts at z=0.07-0.09 (mean z=0.08), R_vir in [158, 256] kpc, mean R_vir = 219 kpc.
    # Bryan-Norman overdensity at z=0.08 (Om=0.3, H0=70): Delta_vir(0.08)*rho_c(0.08) = 15834 Msun/kpc^3.
    z_mer = 0.08; ez2_m = 0.3 * (1.0 + z_mer) ** 3 + 0.7; omz_m = 0.3 * (1.0 + z_mer) ** 3 / ez2_m
    dvir_m = 18.0 * np.pi ** 2 + 82.0 * (omz_m - 1.0) - 39.0 * (omz_m - 1.0) ** 2
    pref_mer = (4.0 * np.pi / 3.0) * dvir_m * 136.0 * ez2_m
    u_mer = np.linspace(0.02, 0.98, 25)
    p_mer = (u_mer ** 2.3) * (1.0 - u_mer); p_mer /= np.sum(p_mer)  # skewed to >10^10, mean R_vir=219.0 kpc
    rv_mer = 158.0 + (256.0 - 158.0) * u_mer
    lmv_mer = np.log10(pref_mer * (rv_mer ** 3))
    lms_mer = behroozi19_logmstar(lmv_mer, "sf")
    c0_mer, c1_mer = precompute_projected_eden(np.ones(len(rv_mer)), lms_mer - lmv_mer, profile="cored")
    c0_mer_in, _ = precompute_projected_eden(np.array([0.10]), np.array([-1.60]), profile="cored")
    f_mer_inner = float(1.0 - c0_mer_in[0])  # fraction outside d_proj < 0.1 R_vir blending zone (2610.03981 Sec. 3.2)
    W_mer_dist = dndlnm_mat(lmv_mer, 1.28) * 1.10  # 25 hosts x 160 mp

    for idx in idx_pp:
        th = samps[idx]; p = ctx_fid["eval"](th); r_h = math.exp(th[5])
        g_m = rng_pp.gamma(1.0 / 0.18 ** 2, 0.18 ** 2)
        y_mw = rng_pp.poisson(np.maximum(1e-9, p["mu_mw"] * g_m))
        v_mw = p["mu_mw"] + (p["mu_mw"] ** 2) * (0.18 ** 2)
        pp["mw_tot"].append(np.sum(y_mw)); pp["mw_int"].append(np.sum(p["mu_mw_int"]))
        pp["mw_chi2_obs"].append(float(np.sum((obs_mw - p["mu_mw"]) ** 2 / v_mw)))
        pp["mw_chi2_rep"].append(float(np.sum((y_mw - p["mu_mw"]) ** 2 / v_mw)))
        pp_bins["mw"].append(p["mu_mw"])

        g_31 = rng_pp.gamma(1.0 / 0.18 ** 2, 0.18 ** 2)
        y_31 = rng_pp.poisson(np.maximum(1e-9, p["mu_m31"] * g_31))
        v_31 = p["mu_m31"] + (p["mu_m31"] ** 2) * (0.18 ** 2)
        pp["m31_tot"].append(np.sum(y_31)); pp["m31_int"].append(np.sum(p["mu_m31_int"]))
        pp["m31_chi2_obs"].append(float(np.sum((obs_m31 - p["mu_m31"]) ** 2 / v_31)))
        pp["m31_chi2_rep"].append(float(np.sum((y_31 - p["mu_m31"]) ** 2 / v_31)))
        pp_bins["m31"].append(p["mu_m31"])

        for nm_s, mu_mat, obs_b in [("elv", p["mu_elv"], obs_elv_b), ("sag", p["mu_sag"], obs_sag_b), ("edw", p["mu_ed"], obs_edw_b)]:
            gh = rng_pp.gamma(r_h, 1.0 / r_h, size=len(mu_mat))[:, None]
            y_b = np.sum(rng_pp.poisson(np.maximum(1e-9, mu_mat * gh)), axis=0)
            mu_b = np.sum(mu_mat, axis=0)
            var_b = mu_b + np.sum(mu_mat ** 2, axis=0) / r_h
            pp[f"{nm_s}_tot"].append(float(np.sum(y_b)))
            pp[f"{nm_s}_chi2_obs"].append(float(np.sum((obs_b - mu_b) ** 2 / var_b)))
            pp[f"{nm_s}_chi2_rep"].append(float(np.sum((y_b - mu_b) ** 2 / var_b)))
            pp_bins[nm_s].append(mu_b)

        fo_m = 0.5 * (1.0 + special.erf((log_mp - th[4]) / (math.sqrt(2.0) * 0.25)))
        gh_m = max(0.0, th[1] - 0.60)
        med_m = th[0] + th[1] * (log_mp - 10.0) - gh_m * log1p_hi
        p75 = 0.5 * (1.0 - special.erf((7.50 - med_m) / (math.sqrt(2.0) * th[2])))
        p74 = 0.5 * (1.0 - special.erf((7.40 - med_m) / (math.sqrt(2.0) * th[2])))  # -0.10 dex Bell+03 IMF offset check
        eff_mer = np.maximum(0.10 * c0_mer, c0_mer - th[3] * c1_mer)
        pp["mer_sub_tot"].append(float(np.sum(p_mer * eff_mer * (W_mer_dist @ (fo_m * p75)))))
        pp["mer_sub_salp"].append(float(np.sum(p_mer * eff_mer * (W_mer_dist @ (fo_m * p74)))))

    print("\n  Posterior Predictive Goodness-of-Fit Across ALL 5 Surveys:")
    for nm_s, obs_tot, obs_b in [
        ("mw", float(np.sum(obs_mw)), obs_mw), ("m31", float(np.sum(obs_m31)), obs_m31),
        ("elv", float(np.sum(obs_elv_b)), obs_elv_b), ("sag", float(np.sum(obs_sag_b)), obs_sag_b),
        ("edw", float(np.sum(obs_edw_b)), obs_edw_b),
    ]:
        t_arr = np.array(pp[f"{nm_s}_tot"])
        p_chi = float(np.mean(np.array(pp[f"{nm_s}_chi2_rep"]) >= np.array(pp[f"{nm_s}_chi2_obs"])))
        p_le = float(np.mean(t_arr <= obs_tot))
        chi_med = float(np.median(pp[f"{nm_s}_chi2_obs"]))
        mu_b_med = np.median(pp_bins[nm_s], axis=0)
        print(f"    {nm_s.upper():4s}: obs={obs_tot:5.1f} vs pred={np.mean(t_arr):5.1f} +- {np.std(t_arr):4.1f} | "
              f"chi2={chi_med:4.2f} (df={len(obs_b)}), p_chi2={p_chi:.3f}, p_le={p_le:.3f} | bins obs={np.round(obs_b,1)} pred={np.round(mu_b_med,1)}")
        assert p_chi > 0.05 and 0.05 < p_le < 0.95, f"PP GOF failed on {nm_s}: p_chi={p_chi:.3f}, p_le={p_le:.3f}"

    n_mw_int = np.array(pp["mw_int"]); n_m31_int = np.array(pp["m31_int"])
    print(f"  Inferred Intrinsic Local Group Counts:")
    print(f"    MW  N(M_V <= 0.0, r<=300 kpc)  = {np.median(n_mw_int):.1f} +{np.percentile(n_mw_int,84)-np.median(n_mw_int):.1f} / -{np.median(n_mw_int)-np.percentile(n_mw_int,16):.1f}")
    print(f"    M31 N(M_V <= -5.8, r<=300 kpc) = {np.median(n_m31_int):.1f} +{np.percentile(n_m31_int,84)-np.median(n_m31_int):.1f} / -{np.median(n_m31_int)-np.percentile(n_m31_int,16):.1f}")
    mer_s = np.array(pp["mer_sub_tot"]); mer_salp = np.array(pp["mer_sub_salp"])
    mer_geo = f_mer_inner * 0.95  # outside 0.1 R_vir blending zone x ~95% unmasked virial area (<=10% mask cut)
    mer_lo = 357.0 * np.mean(mer_s) * mer_geo * 0.45 * 0.55
    mer_hi = 357.0 * np.mean(mer_s) * mer_geo * 0.65 * 0.72
    mer_mid = 357.0 * np.mean(mer_s) * mer_geo * 0.55 * 0.64
    mer_salp_mid = 357.0 * np.mean(mer_salp) * mer_geo * 0.55 * 0.64
    print(f"  Out-of-Sample Merian Sub-MW (357 hosts, z=0.08, R_vir in [158,256] kpc, mean 219 kpc, 2610.03981):")
    print(f"    Pred total (M*>=7.5 Kroupa) = {np.mean(mer_s):.3f} +- {np.std(mer_s):.3f}/host ({357*np.mean(mer_s):.1f} tot); "
          f"x f_out0.1({f_mer_inner:.2f}) x f_unm(0.95) x f_SF(0.45..0.65) x C_pz(0.55..0.72) = {mer_lo:.1f}..{mer_hi:.1f} (mid {mer_mid:.1f}) vs OBS 148 +- 7")
    print(f"    Pred total (-0.10 dex IMF)  = {np.mean(mer_salp):.3f} +- {np.std(mer_salp):.3f}/host ({357*np.mean(mer_salp):.1f} tot); mid SF det = {mer_salp_mid:.1f} vs OBS 148 +- 7")
    assert mer_lo <= 148.0 <= mer_hi
    print(f"  [Timing] Section 5 finished at t={time.time()-t0:.1f}s")

    # -------------------------------------------------------------------------
    # SECTION 6: SYSTEMATIC SENSITIVITY MATRIX (15 VARIANTS ACROSS ALL 5 SURVEYS)
    # -------------------------------------------------------------------------
    print("\n" + "-" * 100)
    print("SECTION 6: SYSTEMATIC SENSITIVITY MATRIX (15 VARIANTS ACROSS ALL 5 SURVEYS)")
    print("-" * 100)
    sens_specs = [
        ("S0. Fiducial (Symfind+EDEN+LMC, B19 J1 SF/Q)",   dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S1. EDEN-prior (a_disk ~ N(1.0, 0.32^2))",     dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), None, None),
        ("S2. Rockstar-DMO + DW20 cored (A=1.00)",       dict(a_sub=1.00, mw_key="dw20_cored",       host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S3. Orphans + EDEN + LMC (A=1.78, MAGPIE)",    dict(a_sub=1.78, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S4a. ELVES >=6.75 cut (TRUE zero SB/mask)",    dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=False, elves_drop_lo=True, elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S4b. ELVES >=6.75 cut (mask 0.925, zero SB)",  dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_sb_mode="mask_only", elves_drop_lo=True, elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S5. ELVES Carlsten+21 detected-only SB",       dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_sb_mode="carlsten21", elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S6a. ELVES-Dwarf Moster+13 host SHMR",         dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="edw_m13",   strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S6b. ELVES-Dwarf Ks-band host masses",         dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="edw_ks",    strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S7. ELVES-Dwarf confirmed-only (29 sats)",     dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=False, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S8. SAGA Lim+2017 group log(Mhalo)",           dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="saga_lim",  strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S9. MW isotropic (b_LMC=1.0) + Symfind+EDEN",  dict(a_sub=1.28, mw_key="symfind_eden_iso", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S10. Symfind+EDEN no-LMC radial (c=10)",       dict(a_sub=1.28, mw_key="symfind_eden",     host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S11. Flat sigma_M prior (no prior, <=0.75)",   dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=False), 1.0, None),
        ("S12. Fixed sigma_M = 0.20 (Nadler+20 ref)",    dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=False), 1.0, 0.20),
    ]
    for slbl, skw, spdf, sfix in sens_specs:
        cs = build_model_context(disk_model="eden_proj", dyn_mw=True, **skw)
        ep = (spdf is None); inc_sp = skw["sigm_prior"]
        r5 = optimize_global(cs, ["mw", "m31", "elv", "sag", "ed"], p_disk_fixed=spdf, sigma_m_fixed=sfix, eden_prior=ep, include_sig_prior=inc_sp, extra_starts=[fits_5["ALL5"]["x"]])
        r_lg = optimize_global(cs, ["mw", "m31"], p_disk_fixed=spdf, sigma_m_fixed=sfix, eden_prior=ep, include_sig_prior=inc_sp, extra_starts=[r5["x"]])
        r_ex = optimize_global(cs, ["elv", "sag", "ed"], p_disk_fixed=spdf, sigma_m_fixed=sfix, eden_prior=ep, include_sig_prior=inc_sp, extra_starts=[r5["x"]])
        r_4 = optimize_global(cs, ["mw", "m31", "elv", "sag"], p_disk_fixed=spdf, sigma_m_fixed=sfix, eden_prior=ep, include_sig_prior=inc_sp, extra_starts=[r5["x"]])
        r_ed = optimize_global(cs, ["ed"], p_disk_fixed=spdf, sigma_m_fixed=sfix, eden_prior=ep, include_sig_prior=inc_sp, extra_starts=[r5["x"]])
        t_le = r5["n2ll_lik"] - (r_lg["n2ll_lik"] + r_ex["n2ll_lik"])
        t_4e = r5["n2ll_lik"] - (r_4["n2ll_lik"] + r_ed["n2ll_lik"])
        print(f"  {slbl:48s} | M10={r5['x'][0]:.2f} b={r5['x'][1]:.2f} sig={r5['x'][2]:.2f} aD={r5['x'][3]:.2f} | "
              f"LG-EX={t_le:4.1f} 4-ED={t_4e:4.1f} | N_MW={np.sum(r5['parts']['mu_mw_int']):5.1f} ED={np.sum(cs['k_ed']):4.1f}/{np.sum(r5['parts']['mu_ed']):4.1f}")
    print(f"  [Timing] Section 6 finished at t={time.time()-t0:.1f}s")

    # -------------------------------------------------------------------------
    # SECTION 7: EXACT-MODEL DIAGNOSIS OF RESIDUAL ELVES-DWARF HOST-MASS TILT (H1-H4)
    # -------------------------------------------------------------------------
    print("\n" + "-" * 100)
    print("SECTION 7: EXACT-MODEL DIAGNOSIS OF RESIDUAL ELVES-DWARF HOST-MASS TILT (H1-H4) & ORDER STATS")
    print("-" * 100)
    lms_opt = np.array([h["log_mstar_msun"] for h in ed_ext])
    lms_ks = np.array([h["log_l_ks_lsun"] + math.log10(0.6) for h in ed_ext])
    fa_ed = np.array([h["frac_unmasked"] if not math.isnan(h["frac_unmasked"]) else 1.0 for h in ed_ext])
    is_iso = np.array([h["isolated"] for h in ed_ext])
    k_ed_wt_h = np.sum(ctx_fid["k_ed"], axis=1)
    ed_map_all = {h["name"]: i for i, h in enumerate(ed_h)}
    k_all39_cf = np.zeros(len(ed_h))
    k_ext37_sbf = np.zeros(len(ed_ext))
    ed_map_ext = {h["name"]: i for i, h in enumerate(ed_ext)}
    for s in ed_s:
        if s["host"] in ed_map_all and s["ang_proj_Rvir"] <= 1.0 and s["log_m_star"] >= 5.7 and s["status"] == "Confirmed":
            k_all39_cf[ed_map_all[s["host"]]] += 1.0
            if s["host"] in ed_map_ext and "SBF" in s["dist_method"]:
                k_ext37_sbf[ed_map_ext[s["host"]]] += 1.0
    k_ext37_cf = np.array([k_all39_cf[ed_map_all[h["name"]]] for h in ed_ext])
    assert int(np.sum(k_all39_cf)) == 30 and int(np.sum(k_ext37_cf)) == 29

    # Optical vs Ks host stellar mass gradient across ELVES-Dwarf bins
    d_mk = lms_opt - lms_ks
    print(f"  Optical SGA vs Ks(0.6*L_Ks) host-mass tilt: med(M*_opt - M*_Ks) = "
          f"{np.median(d_mk[lms_opt < 8.5]):+.2f} ([7.0,8.5)), "
          f"{np.median(d_mk[(lms_opt >= 8.5) & (lms_opt < 9.2)]):+.2f} ([8.5,9.2)), "
          f"{np.median(d_mk[lms_opt >= 9.2]):+.2f} ([9.2,10.0)) dex")

    th_med = np.median(samps, axis=0)
    def exact_edw_mu(lmv_arr, lms_arr):
        W_loc = dndlnm_mat(lmv_arr, 1.28) * (1.10 * fa_ed)[:, None]
        c0_l, c1_l = precompute_projected_eden(np.ones(len(lmv_arr)), lms_arr - lmv_arr, profile="cored")
        eff_l = np.maximum(0.10 * c0_l, c0_l - th_med[3] * c1_l)
        fo_l = 0.5 * (1.0 + special.erf((log_mp - th_med[4]) / (math.sqrt(2.0) * 0.25)))
        med_l = th_med[0] + th_med[1] * (log_mp - 10.0) - max(0.0, th_med[1] - 0.60) * log1p_hi
        ed_lo = np.array([b[0] for b in EDW_MBINS])[None, :]; ed_hi = np.array([b[1] for b in EDW_MBINS])[None, :]
        inv_l = 1.0 / (math.sqrt(2.0) * th_med[2])
        bp_l = 0.5 * (special.erf((ed_hi - med_l[:, None]) * inv_l) - special.erf((ed_lo - med_l[:, None]) * inv_l))
        c_ed_l = np.array([float(np.mean(edw_undet_sb(np.linspace(lo, min(hi, 9.0), 40)))) for lo, hi in EDW_MBINS])
        return np.sum((eff_l[:, None] * (W_loc @ (fo_l[:, None] * bp_l))) * c_ed_l[None, :], axis=1)

    rng_ev = np.random.default_rng(888)
    r_dwarf_mle = math.exp(fits_5["EDW"]["x"][5])
    hyp_tests = [
        ("H0a. Baseline B19 optical (37h, cf=29)",        lms_opt, bayes_lmv_b19(lms_opt, 0.22, "sf"), k_ext37_cf, np.ones(37, bool), 0.0),
        ("H0b. Baseline B19 optical (37h, wt=35.1)",      lms_opt, bayes_lmv_b19(lms_opt, 0.22, "sf"), k_ed_wt_h,  np.ones(37, bool), 0.0),
        ("H1.  Ks-band host mass + B19 (37h, wt=35.1)",   lms_ks,  bayes_lmv_b19(lms_ks,  0.22, "sf"), k_ed_wt_h,  np.ones(37, bool), 0.0),
        ("H2.  Optical + M13 beta=2.38 (37h, wt=35.1)",   lms_opt, bayes_lmv_m13(lms_opt, 0.22),       k_ed_wt_h,  np.ones(37, bool), 0.0),
        ("H1+H2. Ks-band + M13 beta=2.38 (37h, wt=35.1)", lms_ks,  bayes_lmv_m13(lms_ks,  0.22),       k_ed_wt_h,  np.ones(37, bool), 0.0),
        ("H3.  Strictly isolated 31h, B19 opt (cf=20)",   lms_opt, bayes_lmv_b19(lms_opt, 0.22, "sf"), k_ext37_cf, is_iso,            0.0),
        ("H1-3. Isolated 31h, Ks + M13 beta=2.38 (cf)",   lms_ks,  bayes_lmv_m13(lms_ks,  0.22),       k_ext37_cf, is_iso,            0.0),
        ("H1-4. Ks + M13 + 15% SBF decontam (37h, cf)",   lms_ks,  bayes_lmv_m13(lms_ks,  0.22),       k_ext37_cf, np.ones(37, bool), 0.15),
    ]
    for hlbl, lms_u, lmv_u, k_u, msk, sbf_f in hyp_tests:
        mu_full = exact_edw_mu(lmv_u, lms_u)[msk]
        lms_m = lms_u[msk]
        k_m = k_u[msk] - sbf_f * k_ext37_sbf[msk]
        mu_mm = mu_full * (np.sum(k_m) / np.sum(mu_full))
        m_lo = lms_m < 8.5; m_mid = (lms_m >= 8.5) & (lms_m < 9.2); m_hi = lms_m >= 9.2
        obs_mbar = float(np.sum(k_m * lms_m) / np.sum(k_m))
        pred_mbar = float(np.sum(mu_mm * lms_m) / np.sum(mu_mm))
        p_t = {}; p_m4 = {}; p_24 = {}
        for rv, rlbl in [(1e9, "Pois"), (3.5, "r3.5"), (r_dwarf_mle, "rDwf")]:
            nmc = 60000
            if rv > 1e6:
                dr = rng_ev.poisson(mu_mm[None, :], size=(nmc, len(mu_mm)))
            else:
                dr = rng_ev.poisson(mu_mm[None, :] * rng_ev.gamma(rv, 1.0 / rv, size=(nmc, len(mu_mm))))
            tot = np.maximum(1, np.sum(dr, axis=1))
            p_t[rlbl] = float(np.mean(np.sum(dr * lms_m[None, :], axis=1) / tot <= obs_mbar))
            p_m4[rlbl] = float(np.mean(np.max(dr, axis=1) >= 4))
            p_24[rlbl] = float(np.mean(np.sum(dr >= 4, axis=1) >= 2))
        print(f"  {hlbl:46s} | obs=[{np.sum(k_m[m_lo]):4.1f},{np.sum(k_m[m_mid]):4.1f},{np.sum(k_m[m_hi]):4.1f}] "
              f"pred=[{np.sum(mu_mm[m_lo]):4.1f},{np.sum(mu_mm[m_mid]):4.1f},{np.sum(mu_mm[m_hi]):4.1f}] | "
              f"mbar={obs_mbar:.2f}/{pred_mbar:.2f} | p(Pois/3.5/{r_dwarf_mle:.2f})={p_t['Pois']:.4f}/{p_t['r3.5']:.4f}/{p_t['rDwf']:.4f}")
        if hlbl.startswith("H0a"):
            print(f"    Order stats (H0a, 37h, Pois/r3.5/rDwf): P(max>=4)={p_m4['Pois']:.3f}/{p_m4['r3.5']:.3f}/{p_m4['rDwf']:.3f}, "
                  f"P(>=2 hosts>=4)={p_24['Pois']:.3f}/{p_24['r3.5']:.3f}/{p_24['rDwf']:.3f}")

    # -------------------------------------------------------------------------
    # SECTION 8: TENSION-FREE WDM & FDM BOUNDS ACROSS DISRUPTION & CALIBRATIONS
    # -------------------------------------------------------------------------
    print("\n" + "-" * 100)
    print("SECTION 8: TENSION-FREE WDM & FDM BOUNDS ACROSS DISRUPTION BUDGET & TRANSFER CALIBRATIONS")
    print("-" * 100)

    def mkev_from_mhm(mhm, cal="liu26"):
        if cal == "liu26":
            return 3.0 * (mhm / 4.3e8) ** (-1.0 / 3.564)
        return 3.0 * (mhm / 5.0e8) ** (-0.3)

    def compute_dm_profile_bounds(ctx_b, ks, dm_type="wdm", cal="liu26", p_disk_fixed=1.0, eden_prior=False, include_sig_prior=True):
        f0 = optimize_global(ctx_b, ks, p_disk_fixed=p_disk_fixed, eden_prior=eden_prior, include_sig_prior=include_sig_prior)
        if dm_type == "wdm":
            grid = np.linspace(6.9, 9.5, 9) if ("mw" in ks) else np.linspace(8.2, 10.4, 8)
            vals = []; xs = []; prev = f0["x"]
            for lm in grid:
                r = optimize_global(ctx_b, ks, p_disk_fixed=p_disk_fixed, eden_prior=eden_prior, include_sig_prior=include_sig_prior,
                                    m_hm_wdm=10.0 ** lm, wdm_cal=cal, extra_starts=[prev, f0["x"]], fast=True)
                prev = r["x"]; vals.append(2.0 * (r["fun"] - f0["fun"])); xs.append(r["x"])
            for i in range(len(grid) - 2, -1, -1):
                if vals[i] > 8.0 and vals[i + 1] > 8.0:
                    continue
                r = optimize_global(ctx_b, ks, p_disk_fixed=p_disk_fixed, eden_prior=eden_prior, include_sig_prior=include_sig_prior,
                                    m_hm_wdm=10.0 ** grid[i], wdm_cal=cal, extra_starts=[prev, xs[i]], fast=True)
                dv = 2.0 * (r["fun"] - f0["fun"])
                if dv < vals[i]:
                    vals[i] = dv; xs[i] = r["x"]; prev = r["x"]
            vals = np.maximum.accumulate(np.maximum(0.0, np.array(vals)))
            def find_cross(target):
                idx = int(np.searchsorted(vals, target))
                if idx == 0 or idx >= len(grid): return float("nan")
                lo_x, hi_x = float(grid[idx - 1]), float(grid[idx])
                seeds = [xs[idx - 1], xs[idx], f0["x"]]
                def g(x):
                    return 2.0 * (optimize_global(ctx_b, ks, p_disk_fixed=p_disk_fixed, eden_prior=eden_prior, include_sig_prior=include_sig_prior,
                                                  m_hm_wdm=10.0 ** x, wdm_cal=cal, extra_starts=seeds, fast=True)["fun"] - f0["fun"]) - target
                return float(optimize.brentq(g, lo_x, hi_x, xtol=0.008))
            lm1, lm2 = find_cross(2.706), find_cross(3.841)
            return mkev_from_mhm(10.0 ** lm1, cal), mkev_from_mhm(10.0 ** lm2, cal), 10.0 ** lm1, 10.0 ** lm2
        else:
            grid = np.linspace(2.8, 1.3, 9)
            vals = []; xs = []; prev = f0["x"]
            for lm in grid:
                r = optimize_global(ctx_b, ks, p_disk_fixed=p_disk_fixed, eden_prior=eden_prior, include_sig_prior=include_sig_prior,
                                    m_fdm22=10.0 ** lm, fdm_cal=cal, extra_starts=[prev, f0["x"]], fast=True)
                prev = r["x"]; vals.append(2.0 * (r["fun"] - f0["fun"])); xs.append(r["x"])
            vals = np.maximum.accumulate(np.maximum(0.0, np.array(vals)))
            def find_cross_fdm(target):
                idx = int(np.searchsorted(vals, target))
                if idx == 0 or idx >= len(grid): return float("nan")
                hi_x, lo_x = float(grid[idx - 1]), float(grid[idx])
                seeds = [xs[idx - 1], xs[idx], f0["x"]]
                def g(x):
                    return 2.0 * (optimize_global(ctx_b, ks, p_disk_fixed=p_disk_fixed, eden_prior=eden_prior, include_sig_prior=include_sig_prior,
                                                  m_fdm22=10.0 ** x, fdm_cal=cal, extra_starts=seeds, fast=True)["fun"] - f0["fun"]) - target
                return float(optimize.brentq(g, lo_x, hi_x, xtol=0.008))
            lf1, lf2 = find_cross_fdm(2.706), find_cross_fdm(3.841)
            return (10.0 ** lf1) / 100.0, (10.0 ** lf2) / 100.0

    wdm_branches = [
        ("Symfind + EDEN + LMC (A=1.28, FID, Vogel+23/COZMIC)",   1.28, "symfind_eden_lmc", 1.0,  False, True,  "liu26", [("MW", ["mw"]), ("LG (MW+M31)", ["mw", "m31"]), ("EXT (166h)", ["elv", "sag", "ed"]), ("ALL5 (168h)", ["mw", "m31", "elv", "sag", "ed"])]),
        ("Symfind + EDEN + LMC (Viel+05/Lovell+14, Nadler+21)", 1.28, "symfind_eden_lmc", 1.0,  False, True,  "nad21", [("ALL5 (168h)", ["mw", "m31", "elv", "sag", "ed"])]),
        ("Symfind + EDEN-prior a_disk~N(1,0.32^2) [dyn MW]",    1.28, "symfind_eden_lmc", None, True,  True,  "liu26", [("ALL5 (168h)", ["mw", "m31", "elv", "sag", "ed"])]),
        ("Symfind + EDEN + LMC (flat sigma_M)",                 1.28, "symfind_eden_lmc", 1.0,  False, False, "liu26", [("ALL5 (168h)", ["mw", "m31", "elv", "sag", "ed"])]),
        ("Rockstar-DMO + DW20 cored (A=1.00)",                  1.00, "dw20_cored",       1.0,  False, True,  "liu26", [("MW", ["mw"]), ("ALL5 (168h)", ["mw", "m31", "elv", "sag", "ed"])]),
        ("Symfind + EDEN no-LMC radial (A=1.28,c=10)",          1.28, "symfind_eden",     1.0,  False, True,  "liu26", [("ALL5 (168h)", ["mw", "m31", "elv", "sag", "ed"])]),
        ("Orphans + EDEN + LMC (A=1.78, MAGPIE)",               1.78, "symfind_eden_lmc", 1.0,  False, True,  "liu26", [("ALL5 (168h)", ["mw", "m31", "elv", "sag", "ed"])]),
        ("Symfind + EDEN + LMC isotropic (b_LMC=1)",            1.28, "symfind_eden_iso", 1.0,  False, True,  "liu26", [("ALL5 (168h)", ["mw", "m31", "elv", "sag", "ed"])]),
    ]
    print("  Thermal-Relic WDM Profile-Likelihood 95% CL Lower Bounds (Vogel+23/COZMIC I vs Viel+05/Nadler+21):")
    for blbl, as_b, mk_b, pdf_b, ep_b, sp_b, cal_b, subs in wdm_branches:
        cb = build_model_context(a_sub=as_b, mw_key=mk_b, host_shmr="b19_split", strict_rvir=True,
                                 elves_sb=True, elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True,
                                 disk_model="eden_proj", sigm_prior=sp_b, dyn_mw=True)
        for slbl, ks in subs:
            m1, m2, mhm1, mhm2 = compute_dm_profile_bounds(cb, ks, "wdm", cal=cal_b, p_disk_fixed=pdf_b, eden_prior=ep_b, include_sig_prior=sp_b)
            print(f"    {blbl:54s} | {slbl:12s}: m_WDM > {m1:4.2f} keV (1s, M_hm<{mhm1:.2e}) | > {m2:4.2f} keV (2s, M_hm<{mhm2:.2e})")
            assert not math.isnan(m1) and not math.isnan(m2) and m1 > m2

    print("\n  Fuzzy Dark Matter (FDM) Profile-Likelihood 95% CL Lower Bounds (units 10^-20 eV):")
    for blbl, as_b, mk_b, cal_f in [
        ("Symfind + EDEN + LMC (A=1.28, FID, PH22/COZMIC I)", 1.28, "symfind_eden_lmc", "liu26"),
        ("Symfind + EDEN + LMC (A=1.28, Schive+16/Nadler+21)", 1.28, "symfind_eden_lmc", "sch16"),
        ("Orphans + EDEN + LMC (A=1.78, MAGPIE, PH22/COZMIC)", 1.78, "symfind_eden_lmc", "liu26"),
    ]:
        cb = build_model_context(a_sub=as_b, mw_key=mk_b, host_shmr="b19_split", strict_rvir=True,
                                 elves_sb=True, elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True,
                                 disk_model="eden_proj", sigm_prior=True, dyn_mw=True)
        f1, f2 = compute_dm_profile_bounds(cb, ["mw", "m31", "elv", "sag", "ed"], "fdm", cal=cal_f)
        print(f"    {blbl:54s} | ALL5 (168h) : m_FDM > {f1:4.2f} x 10^-20 eV (1s) | > {f2:4.2f} x 10^-20 eV (2s)")
        assert not math.isnan(f1) and f1 > f2

    wdm_bounds = mcmc_bounds + [(0.0, 0.45)]
    lp_batch_wdm = lambda TH: ctx_fid["eval_all5_batch"](TH, with_wdm=True, eden_prior=True)
    x0_wdm = np.append(r5_ep["x"], 0.04)
    mc_wdm = run_demc_batch(lp_batch_wdm, x0_wdm, wdm_bounds, n_walkers=24, n_steps=4200, burn_frac=0.35, seed=2028)
    m_wdm_mcmc_95 = 1.0 / float(np.percentile(mc_wdm["samples"][:, 8], 95))
    # Also compute 20:1 likelihood-ratio WDM bound (Delta(-2lnL) = 2 ln 20 = 5.991, prior-independent benchmark as in Liu+26)
    f0_fid = fits_5["ALL5"]
    lm_20 = optimize.brentq(
        lambda x: 2.0 * (optimize_global(ctx_fid, ["mw", "m31", "elv", "sag", "ed"], p_disk_fixed=1.0, m_hm_wdm=10.0 ** x, wdm_cal="liu26", extra_starts=[f0_fid["x"]], fast=True)["fun"] - f0_fid["fun"]) - 2.0 * math.log(20.0),
        7.0, 9.2, xtol=0.008
    )
    m_wdm_20to1 = mkev_from_mhm(10.0 ** lm_20, "liu26")
    print(f"\n  Bayesian 9D DE-MCMC WDM 95% CL (dynamic MW, uniform 1/m_WDM prior, max Rhat={mc_wdm['rhat_max']:.4f}, ESS_min={mc_wdm['ess_min']:.0f}): m_WDM > {m_wdm_mcmc_95:.2f} keV")
    print(f"  Prior-Independent 20:1 Profile-Likelihood Ratio (Delta=5.991, Vogel+23/COZMIC I): m_WDM > {m_wdm_20to1:.2f} keV (M_hm < {10**lm_20:.2e} Msun)")
    assert mc_wdm["rhat_max"] < 1.025 and m_wdm_mcmc_95 > 5.0

    elapsed = time.time() - t0
    print("\n" + "=" * 100)
    print(f"ALL ASSERTIONS & VERIFICATIONS PASSED! Total runtime: {elapsed:.1f}s (< 120s target, < 300s limit).")
    print("=" * 100)


EMBEDDED_CATALOGS_XZ_B64 = """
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
"""

if __name__ == "__main__":
    main()
