#!/usr/bin/env python3
"""
PC-000104 Standalone Verification Suite (v3):
Conditional Five-Survey CDM/WDM/FDM Synthesis Across 168 Hosts (MW DES+PS1, M31 PAndAS,
ELVES, SAGA DR3, ELVES-Dwarf II), Residual Misfit Audit (ELVES-Dwarf Host-Mass Split,
MW Luminosity Dip, ELVES Surface-Brightness Ladder), and Literature-Anchored Diagnostic
Documenting Withdrawal of Merian DR1 as an Out-of-Sample Validation.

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
    print("PC-000104: CONDITIONAL 5-SURVEY SATELLITE ABUNDANCE & MISFIT AUDIT SUITE (STANDALONE v3)")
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
    e9 = [{
        "Host": r[0], "Rproj": r[1], "logMs": r[2], "Conf_bool": bool(r[3]),
        "Psat": float("nan") if r[4] is None else r[4],
        "mu0V": float("nan") if r[5] is None else r[5],
        "ETG": None if r[6] is None else bool(r[6]),
    } for r in cat["elves_s"]]
    e9_sb_pts = [(s["logMs"], s["mu0V"]) for s in e9 if 5.5 <= s["logMs"] <= 8.5 and not math.isnan(s["mu0V"])]
    c_mu_e9 = np.polyfit([x[0] for x in e9_sb_pts], [x[1] for x in e9_sb_pts], 1)
    sig_mu_e9 = float(np.std([x[1] - (c_mu_e9[0] * x[0] + c_mu_e9[1]) for x in e9_sb_pts]))
    # Verbatim ELVES Table 9 morphological ETG quenched fractions by satellite stellar mass (cf. Greene+2023)
    e9_fq_bins = [(7.5, 8.0), (8.0, 8.5), (8.5, 9.0), (9.0, 11.0)]
    e9_fq_vals = []
    for lo_q, hi_q in e9_fq_bins:
        sub_q = [s for s in e9 if lo_q <= s["logMs"] < hi_q and s["ETG"] is not None]
        wt_q = sum(1.0 if s["Conf_bool"] else (s["Psat"] if not math.isnan(s["Psat"]) else 0.0) for s in sub_q)
        wq_q = sum((1.0 if s["Conf_bool"] else (s["Psat"] if not math.isnan(s["Psat"]) else 0.0)) for s in sub_q if s["ETG"])
        e9_fq_vals.append(wq_q / wt_q)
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
    # Exact exponential (n=1) central surface-brightness zero-point: mu_{0,V} = M_V + 5 log10(r_e/pc) + C_exp
    # F_tot = 2*pi*I_0*(r_e/1.678347)^2 at D=10 pc (1 pc = 20626.4806 arcsec)
    c_exp_n1 = 5.0 * math.log10(180.0 / math.pi * 3600.0 * 0.1) + 2.5 * math.log10(2.0 * math.pi / (1.678347 ** 2))
    assert abs(c_exp_n1 - 22.4431666) < 1e-4
    print(f"  Quadrature N_grid=60..640: N(>=6.0|1.25e12)={conv_vals[160]:.10f}, shift 160->640 = {q_shift:.2e} [PASS]")
    print(f"  Exponential (n=1) SB zero-point: C_exp = {c_exp_n1:.4f} mag (ELVES T9 detected fit: mu0V={c_mu_e9[0]:.3f}*logM*+{c_mu_e9[1]:.2f}, sig={sig_mu_e9:.2f}, N={len(e9_sb_pts)}) [PASS]")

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
        p_mv = 0.5 * (1.0 + special.erf((lm - 5.532 - 0.18) / (np.sqrt(2.0) * 0.20)))
        if mode == "mask_only":
            return np.full_like(lm, f_mask, dtype=float)
        if mode == "no_sb_mask_mv":
            return f_mask * p_mv
        if mode == "lvdb":
            mu = c_mu_lv[0] * lm + c_mu_lv[1]; s = sig_mu_lv
        elif mode == "carlsten21_exact":
            # Exact n=1 exponential conversion with verbatim Carlsten+21 Table 2 (LV, all): a=1.071, b=0.247, sig_r=0.181
            mv = 4.83 - 2.5 * (lm - 0.18)
            mu = mv + 5.0 * (1.071 + 0.247 * lm) + c_exp_n1
            s = math.sqrt((5.0 * 0.181) ** 2 + (2.5 * 0.20) ** 2)
        elif mode == "elves_t9":
            mu = c_mu_e9[0] * lm + c_mu_e9[1]; s = sig_mu_e9
        elif mode == "carlsten21_prev_buggy":
            # Previous submission S5 formula (omitted +2.5 log10(2*pi) = +1.995 mag; kept solely to reproduce prior 10.23)
            mv = 4.83 - 2.5 * (lm - 0.18)
            mu = mv + 5.0 * (1.07 + 0.25 * lm) + 20.45
            s = math.sqrt((5.0 * 0.20) ** 2 + (2.5 * 0.20) ** 2)
        else:
            raise ValueError(mode)
        p_sb = 0.5 * special.erfc((mu - mu50) / np.sqrt(2.0 * (s * s + sig_cut * sig_cut)))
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
    print("SECTION 5: CONVERGED DE-MCMC POSTERIOR, PP GOF, REMAINING MISFITS, & MERIAN WITHDRAWAL DIAGNOSTIC")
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
                          "mer_sub_tot", "mer_sub_salp",
                          "mer_elves_50", "mer_elves_ramp", "mer_elves_75",
                          "mer_saga_50", "mer_saga_ramp", "mer_saga_75",
                          "mer_edw_50", "mer_edw_ramp", "mer_edw_75")}
    # Mass-dependent grid for literature-fixed Merian withdrawal diagnostic (logM* in [7.5, 10.5])
    lms_mer_g = np.linspace(7.50, 10.50, 151)
    # 1. ELVES Table 9 / Greene+2023 verbatim morphological quenched fractions (0.691, 0.360, 0.364, 0.200)
    fsf_mer_elves = np.where(lms_mer_g < 8.0, 1.0 - e9_fq_vals[0],
                    np.where(lms_mer_g < 8.5, 1.0 - e9_fq_vals[1],
                    np.where(lms_mer_g < 9.0, 1.0 - e9_fq_vals[2], 1.0 - e9_fq_vals[3])))
    # 2. SAGA IV Table 1 (Geha+2024) completeness-corrected H-alpha+NUV quenched fractions
    saga4_lm = np.array([7.31, 7.57, 7.83, 8.15, 8.62, 9.38])
    saga4_fq = np.array([0.562, 0.408, 0.335, 0.259, 0.160, 0.135])
    fsf_mer_saga = 1.0 - np.interp(lms_mer_g, saga4_lm, saga4_fq)
    # 3. ELVES-Dwarf II (Li+2026 Sec. 5.5) dwarf-host quenched fraction above 10^7 Msun: f_q = 2/12 = 16.7%
    fsf_mer_edw = np.full_like(lms_mer_g, 1.0 - 2.0 / 12.0)
    # Two published Merian photo-z anchors (full curve in Y. Luo+2026 in prep. is UNPUBLISHED):
    #   C_pz = 0.50 at logM*=7.5 (Mandacaru Guerra+2026 Sec. 2.3.1), 0.75 COSMOS avg (Pan+2026 Sec. 2.3.3)
    cpz_50 = np.full_like(lms_mer_g, 0.50)
    cpz_ramp = np.interp(lms_mer_g, [7.5, 8.0], [0.50, 0.75])
    cpz_75 = np.full_like(lms_mer_g, 0.75)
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
        p74 = 0.5 * (1.0 - special.erf((7.40 - med_m) / (math.sqrt(2.0) * th[2])))
        eff_mer = np.maximum(0.10 * c0_mer, c0_mer - th[3] * c1_mer)
        w_mer_avg = (p_mer * eff_mer) @ W_mer_dist
        pp["mer_sub_tot"].append(float(np.sum(w_mer_avg * fo_m * p75)))
        pp["mer_sub_salp"].append(float(np.sum(w_mer_avg * fo_m * p74)))
        z_mg = (lms_mer_g[:, None] - med_m[None, :]) / th[2]
        dndlms_m = (np.exp(-0.5 * z_mg * z_mg) @ (w_mer_avg * fo_m)) / (math.sqrt(2.0 * math.pi) * th[2])
        pp["mer_elves_50"].append(float(np.trapezoid(dndlms_m * fsf_mer_elves * cpz_50, lms_mer_g)))
        pp["mer_elves_ramp"].append(float(np.trapezoid(dndlms_m * fsf_mer_elves * cpz_ramp, lms_mer_g)))
        pp["mer_elves_75"].append(float(np.trapezoid(dndlms_m * fsf_mer_elves * cpz_75, lms_mer_g)))
        pp["mer_saga_50"].append(float(np.trapezoid(dndlms_m * fsf_mer_saga * cpz_50, lms_mer_g)))
        pp["mer_saga_ramp"].append(float(np.trapezoid(dndlms_m * fsf_mer_saga * cpz_ramp, lms_mer_g)))
        pp["mer_saga_75"].append(float(np.trapezoid(dndlms_m * fsf_mer_saga * cpz_75, lms_mer_g)))
        pp["mer_edw_50"].append(float(np.trapezoid(dndlms_m * fsf_mer_edw * cpz_50, lms_mer_g)))
        pp["mer_edw_ramp"].append(float(np.trapezoid(dndlms_m * fsf_mer_edw * cpz_ramp, lms_mer_g)))
        pp["mer_edw_75"].append(float(np.trapezoid(dndlms_m * fsf_mer_edw * cpz_75, lms_mer_g)))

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

    # Explicit check of MW intermediate-luminosity bin misfit (M_V in [-8.5, -5.5): 3 obs vs 11.8 pred)
    mw_bin1_pred = float(np.median(pp_bins["mw"], axis=0)[1])
    r_mw_int = 1.0 / (0.18 ** 2)
    p_mw_bin1_pois = float(sum(math.exp(-mw_bin1_pred) * (mw_bin1_pred ** k) / math.factorial(k) for k in range(4)))
    p_mw_bin1_nb = float(sum(
        math.exp(special.gammaln(k + r_mw_int) - special.gammaln(r_mw_int) - special.gammaln(k + 1.0)
                 + r_mw_int * math.log(r_mw_int / (r_mw_int + mw_bin1_pred))
                 + k * math.log(mw_bin1_pred / (r_mw_int + mw_bin1_pred)))
        for k in range(4)
    ))
    print(f"  [REMAINING MISFIT — MW BIN] M_V in [-8.5, -5.5): obs=3 vs pred={mw_bin1_pred:.1f} "
          f"(single-bin P(K<=3) = {p_mw_bin1_pois:.4f} Poisson, {p_mw_bin1_nb:.4f} Gamma-Poisson sig=0.18)")
    assert obs_mw[1] == 3.0 and 10.5 < mw_bin1_pred < 13.0 and p_mw_bin1_nb < 0.02

    n_mw_int = np.array(pp["mw_int"]); n_m31_int = np.array(pp["m31_int"])
    print(f"  Inferred Intrinsic Local Group Counts:")
    print(f"    MW  N(M_V <= 0.0, r<=300 kpc)  = {np.median(n_mw_int):.1f} +{np.percentile(n_mw_int,84)-np.median(n_mw_int):.1f} / -{np.median(n_mw_int)-np.percentile(n_mw_int,16):.1f}")
    print(f"    M31 N(M_V <= -5.8, r<=300 kpc) = {np.median(n_m31_int):.1f} +{np.percentile(n_m31_int,84)-np.median(n_m31_int):.1f} / -{np.median(n_m31_int)-np.percentile(n_m31_int,16):.1f}")

    # WITHDRAWN AS OUT-OF-SAMPLE VALIDATION: Literature-anchored Merian DR1 sensitivity diagnostic
    mer_s = np.array(pp["mer_sub_tot"]); mer_salp = np.array(pp["mer_sub_salp"])
    mer_geo = f_mer_inner * 0.95  # illustrative geometric factor (d_proj > 0.1 R_vir x 95% unmasked; uncalibrated in 2610.03981)
    print(f"  [MERIAN DR1 WITHDRAWAL DIAGNOSTIC — NOT AN OUT-OF-SAMPLE VALIDATION] (357 hosts, 2610.03981; obs = 148 +- 7):")
    print(f"    Unfiltered predicted total (logM*>=7.5 Kroupa) = {np.mean(mer_s):.3f} +- {np.std(mer_s):.3f}/host ({357*np.mean(mer_s):.1f} tot); "
          f"-0.10 dex Salpeter/Bell+03 offset = {np.mean(mer_salp):.3f}/host ({357*np.mean(mer_salp):.1f} tot, +{100*(np.mean(mer_salp)/np.mean(mer_s)-1):.1f}%)")
    print(f"    Verbatim ELVES Table 9 f_q(M*): {[round(x, 3) for x in e9_fq_vals]} across [7.5,8.0 / 8.0,8.5 / 8.5,9.0 / 9.0,11.0)")
    mer_diag = {}
    for key_m, lbl_m in [
        ("elves", "ELVES T9/Greene+23 f_SF(M*) [fq=0.69 at 7.5-8.0]"),
        ("saga",  "SAGA IV Table 1 f_SF(M*)    [fq=0.41 at 7.57]   "),
        ("edw",   "ELVES-Dwarf II (Li+26)      [fq=0.17 at >7.0]   "),
    ]:
        v50 = 357.0 * mer_geo * float(np.mean(pp[f"mer_{key_m}_50"]))
        vrp = 357.0 * mer_geo * float(np.mean(pp[f"mer_{key_m}_ramp"]))
        v75 = 357.0 * mer_geo * float(np.mean(pp[f"mer_{key_m}_75"]))
        v50_ng = 357.0 * float(np.mean(pp[f"mer_{key_m}_50"]))
        v75_ng = 357.0 * float(np.mean(pp[f"mer_{key_m}_75"]))
        mer_diag[key_m] = (v50, vrp, v75, v50_ng, v75_ng)
        print(f"    {lbl_m}: geo(0.87) C_pz=0.50/ramp/0.75 -> {v50:5.1f} / {vrp:5.1f} / {v75:5.1f}  (no geo cut: {v50_ng:5.1f}..{v75_ng:5.1f})")
    # Verify quantitatively why Merian cannot serve as an independent validation:
    # independently fixed published quenching + photo-z anchors span >2x, and SAGA IV + 75% overpredicts 148 +- 7!
    assert mer_diag["edw"][2] / mer_diag["elves"][0] > 2.2
    assert mer_diag["saga"][2] > 148.0 + 5.0 * 7.0
    print(f"  [Timing] Section 5 finished at t={time.time()-t0:.1f}s")

    # -------------------------------------------------------------------------
    # SECTION 6: SYSTEMATIC SENSITIVITY MATRIX (15 VARIANTS ACROSS ALL 5 SURVEYS)
    # -------------------------------------------------------------------------
    print("\n" + "-" * 100)
    print("SECTION 6: SYSTEMATIC SENSITIVITY MATRIX (19 VARIANTS, INCL. FULL ELVES SB LADDER)")
    print("-" * 100)
    sens_specs = [
        ("S0.  Fiducial (LVDB LG SB, Symfind+EDEN+LMC)",   dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S1.  EDEN-prior (a_disk ~ N(1.0, 0.32^2))",      dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), None, None),
        ("S2.  Rockstar-DMO + DW20 cored (A=1.00)",        dict(a_sub=1.00, mw_key="dw20_cored",       host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S3.  Orphans + EDEN + LMC (A=1.78, MAGPIE)",     dict(a_sub=1.78, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S4a. ELVES >=6.75 cut (TRUE zero SB/mask)",      dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=False, elves_drop_lo=True, elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S4b. ELVES >=6.75 cut (mask 0.925, zero SB)",    dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_sb_mode="mask_only", elves_drop_lo=True, elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S5a. ELVES Carlsten+21 SB (exact C=22.443)",     dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_sb_mode="carlsten21_exact", elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S5b. ELVES Table 9 direct detected mu0V fit",    dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_sb_mode="elves_t9", elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S5c. ELVES mask+MV<-9 only (NO SB cut)",         dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_sb_mode="no_sb_mask_mv", elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S5d. ELVES zero SB/mask/MV (c=1.00 all bins)",   dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=False, elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
        ("S5*. Prev v2 buggy C=20.45 (repro 10.23 ref)",   dict(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True, elves_sb=True,  elves_sb_mode="carlsten21_prev_buggy", elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True, sigm_prior=True), 1.0, None),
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
              f"LG-EX={t_le:5.2f} 4-ED={t_4e:5.2f} | N_MW={np.sum(r5['parts']['mu_mw_int']):5.1f} ED={np.sum(cs['k_ed']):4.1f}/{np.sum(r5['parts']['mu_ed']):4.1f}")
        if slbl.startswith("S5a."): assert 6.0 < t_le < 8.0
        if slbl.startswith("S5b."): assert 7.0 < t_le < 9.0
        if slbl.startswith("S5c."): assert 9.5 < t_le < 11.5
        if slbl.startswith("S5*."): assert 9.8 < t_le < 10.7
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
              f"mm=[{np.sum(mu_mm[m_lo]):4.1f},{np.sum(mu_mm[m_mid]):4.1f},{np.sum(mu_mm[m_hi]):4.1f}] "
              f"raw=[{np.sum(mu_full[m_lo]):4.1f},{np.sum(mu_full[m_mid]):4.1f},{np.sum(mu_full[m_hi]):4.1f}] | "
              f"mbar={obs_mbar:.2f}/{pred_mbar:.2f} | p(Pois/3.5/{r_dwarf_mle:.2f})={p_t['Pois']:.4f}/{p_t['r3.5']:.4f}/{p_t['rDwf']:.4f}")
        if hlbl.startswith("H0a"):
            print(f"    Order stats (H0a, 37h, Pois/r3.5/rDwf): P(max>=4)={p_m4['Pois']:.3f}/{p_m4['r3.5']:.3f}/{p_m4['rDwf']:.3f}, "
                  f"P(>=2 hosts>=4)={p_24['Pois']:.3f}/{p_24['r3.5']:.3f}/{p_24['rDwf']:.3f}")
        if hlbl.startswith("H0b"):
            assert abs(np.sum(k_m[m_lo]) - 13.0) < 0.2 and abs(np.sum(k_m[m_mid]) - 12.5) < 0.2 and abs(np.sum(k_m[m_hi]) - 9.6) < 0.2
            assert 4.5 < np.sum(mu_mm[m_lo]) < 5.3 and 9.2 < np.sum(mu_mm[m_mid]) < 10.2 and 19.8 < np.sum(mu_mm[m_hi]) < 21.4
            assert p_t["rDwf"] < 0.01

    # -------------------------------------------------------------------------
    # SECTION 8: CONDITIONAL WDM & FDM BOUNDS ACROSS DISRUPTION, CALIBRATIONS, & ELVES-SB
    # -------------------------------------------------------------------------
    print("\n" + "-" * 100)
    print("SECTION 8: CONDITIONAL WDM & FDM BOUNDS ACROSS DISRUPTION, CALIBRATIONS, & ELVES-SB VARIANTS")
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
    # Check WDM sensitivity to ELVES surface-brightness modeling (S4a drop<6.75, S5a exact C21, S5c no SB cut)
    for blbl, e_sb, e_mode, e_drop in [
        ("ELVES-SB check S4a: drop [6.0,6.75), zero SB/mask",  False, "lvdb",             True),
        ("ELVES-SB check S5a: exact Carlsten+21 SB (LG-EX 6.9)", True,  "carlsten21_exact", False),
        ("ELVES-SB check S5c: mask+MV only, NO SB (LG-EX 10.4)", True,  "no_sb_mask_mv",    False),
    ]:
        cb = build_model_context(a_sub=1.28, mw_key="symfind_eden_lmc", host_shmr="b19_split", strict_rvir=True,
                                 elves_sb=e_sb, elves_sb_mode=e_mode, elves_drop_lo=e_drop,
                                 elves_proj=1.10, saga_int=1.10, edw_proj=1.10, edw_wt=True, edw_sb=True,
                                 disk_model="eden_proj", sigm_prior=True, dyn_mw=True)
        m1, m2, mhm1, mhm2 = compute_dm_profile_bounds(cb, ["mw", "m31", "elv", "sag", "ed"], "wdm", cal="liu26", p_disk_fixed=1.0)
        print(f"    {blbl:54s} | ALL5 (168h) : m_WDM > {m1:4.2f} keV (1s, M_hm<{mhm1:.2e}) | > {m2:4.2f} keV (2s, M_hm<{mhm2:.2e})")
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
78t3fjvEzBKPgEbkAPuJaeXgTgwsOY/72dTFmvh7SW8Sk7JYWXd+RKfJu9G6W5w7wlEZCnxTx5/d02vwE1mWXr/yA86P+02B2x9B
r/Q/T1QcacTkRm6PhYroAufVtt3mw0LWljWoccy5cvMNbjkUs9ljO7UIliZmXi7RXUk+LhtlXFZhoGOX40YEndAdcOzXnj8VQUE1
X0J698lhvvvi83GXz/J6TbPQEdD0qsohCn749jSsNrv61wXHzpE1kPQQ85imiQaNvuQPScwwhApIdZBrOsR73mVinyp+WHcidPr5
YCGjo+o33CHUkYh8gEiLZPH+LG0GsebGE5KqJQZtahtEDSyWe1egDf4eydZTRbEKAh+Y9so67vLHHL5ync1hiMombYM02NNCfK0Y
gRBv02KDmaK9DWhBo1zZ3DZroA8QbRdpPbm1Xjb0vvdFt88zPTVwotTmnqUY5xdxwU2v6/EVvlnzBwQ83KwYvUh4FwgmVCS93HZc
nM34lxmCbxyHrvNufXbHPw1XJ9Rl3LCv3YSloUep909te9bd6lgQlK/WX05fVx5e58vqi3QXI/LdT2W52FcwlLguG26JyAzftNE0
+yI+znhRGtvpGh0uWUcBBhAcdLcsBzpvwyIfVjBeY5KDqo9bRigcfx1rCg+mzCcG1MuS0eCR+cvY3TG4pE7Ub+4GD7CK6xqhmr7R
wfHPMG7Bguv9Uc7qvCz2ZeN62rpT8yF8xQ3InEGMfNoE6+EhjknO7rJAcZZtoCiAfupL6ErscNG7mi+CF1rzzzS9YQP4EMgKlHEO
X3RFre+p6owKr96bty00a+YSIsJgUjnB6mNBLljQ3++eaydAMGKO8yw/Xhwg1SbUDjPkOeSTtu3Ribpy/EBrlcsfNFd+MzvV2Y0e
4+chALT1JsA8gLl4oZtPyfdYjbRVb4mo0jKrSndC4OZhxSr5fM1O//tRYyvwP+tGZ6CM+Ka2z6PS7cCUlYdZvqrHtycuP7wouLSX
rKSkl+Ik7PLG7Jiz8U9M5I+WDnNOaAv48K9D9yH1yOkaU5u0cq/DdPbVwAQ7pckGgraeqrr5hEfwzQsmD4ExRE/QCbOr9gO6O1uj
ZW3pkMPF2Ar+ei2esdbCFPOKNqI7fe9cLPZBkBPtFu021B5dG/RNtjwsFABrTPcs4yd71/lXAvV7BtgGQXReE85fKG/0JLyjUNIv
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
NHN897HEZ/sCAAAAAARZWg==
"""

if __name__ == "__main__":
    main()
