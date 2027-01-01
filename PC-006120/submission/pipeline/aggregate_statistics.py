#!/usr/bin/env python3
"""
Aggregate all processed CONUS fixed-grid rasters (GHSL R2023A 1975-2025, USGS Annual NLCD
1985-2024, Vulcan v4.0 2010-2022, U.S. Decennial Census 2010 & 2020, WorldPop 2000-2020,
and Yang et al. 2026 / Frantz et al. 2023 reference rasters) into the compact, exact
sufficient-statistics artifacts consumed by verify.py:
  - <out_dir>/pc6120_sufficient_stats.json
  - <out_dir>/pc6120_sufficient_stats.npz

Every regression exponent, methodological spread (9 filters x 8 estimators x 100+16 sub-km
shifts x 3 projections), 100-km spatial-block bootstrap CI, zero-circularity audit, exact
5-term x1-anchored drift decomposition (separating Cov(x1,dx) from Var(dx)), physical
density-stratum expansion-vs-infill profile, and 48-state Spearman test in SOLUTION.md and
verify.py is produced directly from the raw rasters by this script.

Dependencies: Python 3 stdlib + numpy + scipy only.
"""

from __future__ import annotations

import argparse
import gc
import json
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from scipy.optimize import minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parent))
import geo_utils as gu

FILTERS_ALL = [0.0, 1.0, 5.0, 10.0, 50.0, 100.0, 300.0, 500.0, 1000.0]
FILTERS_CONT = [1.0, 5.0, 10.0]
GHSL_EPOCHS = [1975, 1980, 1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025]
NLCD_EPOCHS = [1985, 1990, 1995, 2000, 2005, 2010, 2015, 2020, 2024]
VULCAN_SECTORS = ["tot", "res", "com", "ind", "onr", "nrd"]
VULCAN_CENSUS_YRS = [2010, 2019, 2020, 2022]
WORLDPOP_VULCAN_YRS = list(range(2010, 2021))
WORLDPOP_NLCD_YRS = [2000, 2005, 2010, 2015, 2020]

# 48 contiguous states (CONUS excluding DC FIPS=11, which has <200 1-km cells)
STATES_48 = [int(f) for f in gu.CONUS_FIPS if f != "11"]


# =============================================================================
# Core Exact Statistical Primitives
# =============================================================================

def suff_ols(rho: np.ndarray, y: np.ndarray, mask: np.ndarray, rho_min: float, y_min: float = 0.0) -> List[float]:
    m = mask & (rho > rho_min) & (y > y_min)
    n = int(m.sum())
    if n < 2:
        return [float(n), 0.0, 0.0, 0.0, 0.0, 0.0]
    lx = np.log(rho[m].astype(np.float64))
    ly = np.log(y[m].astype(np.float64))
    return [
        float(n),
        float(lx.sum()),
        float(ly.sum()),
        float(np.dot(lx, lx)),
        float(np.dot(lx, ly)),
        float(np.dot(ly, ly)),
    ]


def ols_beta_from_suff(s6: Sequence[float]) -> float:
    n, sx, sy, sxx, sxy, _ = s6
    if n < 2:
        return float("nan")
    vx = sxx - sx * sx / n
    return float((sxy - sx * sy / n) / vx) if vx > 0 else float("nan")


@gu.njit(cache=True)
def _irls_lad_numba(lx: np.ndarray, ly: np.ndarray, b_init: float, a_init: float, n_iter: int = 25) -> float:
    n = lx.shape[0]
    bl = b_init
    al = a_init
    for it in range(n_iter):
        sw = 0.0
        swx = 0.0
        swy = 0.0
        for i in range(n):
            r = abs(ly[i] - al - bl * lx[i])
            w = 1.0 / (r if r > 1e-4 else 1e-4)
            sw += w
            swx += w * lx[i]
            swy += w * ly[i]
        mx = swx / sw
        my = swy / sw
        num = 0.0
        den = 0.0
        for i in range(n):
            r = abs(ly[i] - al - bl * lx[i])
            w = 1.0 / (r if r > 1e-4 else 1e-4)
            dx = lx[i] - mx
            num += w * dx * (ly[i] - my)
            den += w * dx * dx
        bn = num / den
        an = my - bn * mx
        if it > 0 and abs(bn - bl) < 1e-5:
            return bn
        bl = bn
        al = an
    return bl


@gu.njit(cache=True)
def _ppml_numba(lx_all: np.ndarray, y_all: np.ndarray, b_init: float) -> float:
    n = lx_all.shape[0]
    sy = 0.0
    syx = 0.0
    lmax = lx_all[0]
    for i in range(n):
        sy += y_all[i]
        syx += y_all[i] * lx_all[i]
        if lx_all[i] > lmax:
            lmax = lx_all[i]
    target = syx / sy
    bp = b_init
    if bp < 0.1: bp = 0.1
    if bp > 1.5: bp = 1.5
    for _ in range(30):
        s0 = 0.0
        s1 = 0.0
        s2 = 0.0
        for i in range(n):
            w = np.exp(bp * (lx_all[i] - lmax))
            x = lx_all[i]
            s0 += w
            s1 += w * x
            s2 += w * x * x
        mu1 = s1 / s0
        var1 = s2 / s0 - mu1 * mu1
        if var1 < 1e-12:
            var1 = 1e-12
        step = (target - mu1) / var1
        bp += step
        if abs(step) < 1e-10:
            break
    return bp


@gu.njit(cache=True)
def _nls_obj_numba(b: float, lx_all: np.ndarray, y_all: np.ndarray, lmax: float) -> float:
    n = lx_all.shape[0]
    num = 0.0
    den = 0.0
    for i in range(n):
        rb = np.exp(b * (lx_all[i] - lmax))
        num += y_all[i] * rb
        den += rb * rb
    if den < 1e-30:
        den = 1e-30
    return -(num * num) / den


def exact_8_estimators_and_hist(
    rho: np.ndarray,
    y: np.ndarray,
    mask: np.ndarray,
    rho_min: float = 1.0,
    y_min: float = 0.0,
    build_hist: bool = True,
) -> Tuple[Dict[str, float], Optional[Tuple[np.ndarray, np.ndarray, np.ndarray]]]:
    """
    Compute all 8 scaling estimators exactly on full CONUS rasters:
      ols, rma, wls_pop, binned_geom, binned_arith, ppml_zeros, nls_zeros, lad_median
    Optionally also build the compact 32x32 zero-inclusive 2D histogram + 40-bin marginal
    so verify.py can independently re-solve all 8 estimators offline.
    """
    m_all = mask & (rho > rho_min)
    m_pos = m_all & (y > y_min)
    m_zer = m_all & (~m_pos)

    rp = rho[m_pos].astype(np.float64)
    yp = y[m_pos].astype(np.float64)
    lx = np.log(rp)
    ly = np.log(yp)

    mx = float(lx.mean())
    my = float(ly.mean())
    dx = lx - mx
    dy = ly - my
    vx = float(np.dot(dx, dx))
    vy = float(np.dot(dy, dy))
    cxy = float(np.dot(dx, dy))
    b_ols = cxy / vx
    r = float(np.sqrt((cxy * cxy) / (vx * vy)))
    b_rma = b_ols / r

    # Population-weighted WLS
    sw = float(rp.sum())
    mxw = float(np.dot(rp, lx)) / sw
    myw = float(np.dot(rp, ly)) / sw
    dxw = lx - mxw
    b_wls = float(np.dot(rp * dxw, ly - myw) / np.dot(rp * dxw, dxw))

    # Exact 40-bin log-density marginals (positive cells)
    xmin, xmax = float(lx.min()), float(lx.max())
    edges40 = np.linspace(xmin, xmax + 1e-9, 41)
    bidx = np.clip(np.searchsorted(edges40, lx, side="right") - 1, 0, 39)
    bc = np.bincount(bidx, minlength=40).astype(np.float64)
    blx = np.bincount(bidx, weights=lx, minlength=40)
    bly = np.bincount(bidx, weights=ly, minlength=40)
    by_ = np.bincount(bidx, weights=yp, minlength=40)
    ok = bc >= 20
    bx = blx[ok] / bc[ok]
    bg = bly[ok] / bc[ok]
    ba = np.log(by_[ok] / bc[ok])
    b_bg = float(np.cov(bx, bg, ddof=0)[0, 1] / np.var(bx))
    b_ba = float(np.cov(bx, ba, ddof=0)[0, 1] / np.var(bx))
    b40 = np.column_stack([bc, blx, bly, by_]).astype(np.float32)

    # Zero-inclusive arrays for PPML & Profile-NLS (retain true non-negative y on all m_all cells,
    # including 0 < y <= y_min trace cells when y_min > 0, rather than artificially zeroing them)
    if np.any(m_zer):
        rz = rho[m_zer].astype(np.float64)
        yz = np.maximum(y[m_zer].astype(np.float64), 0.0)
        lxz = np.log(rz)
        lx_all = np.concatenate([lx, lxz])
        y_all = np.concatenate([yp, yz])
    else:
        lxz = np.empty(0, dtype=np.float64)
        rz = np.empty(0, dtype=np.float64)
        yz = np.empty(0, dtype=np.float64)
        lx_all = lx
        y_all = yp

    lmax_all = float(lx_all.max())
    bp = float(_ppml_numba(lx_all, y_all, b_ols))
    b_nls = float(minimize_scalar(
        lambda b: float(_nls_obj_numba(b, lx_all, y_all, lmax_all)),
        bounds=(0.05, 1.8), method="bounded", options={"xatol": 1e-5}
    ).x)
    bl = float(_irls_lad_numba(lx, ly, b_ols, my - b_ols * mx, 25))

    est = {
        "ols": round(float(b_ols), 6),
        "rma": round(float(b_rma), 6),
        "wls_pop": round(float(b_wls), 6),
        "binned_geom": round(float(b_bg), 6),
        "binned_arith": round(float(b_ba), 6),
        "ppml_zeros": round(float(bp), 6),
        "nls_zeros": round(float(b_nls), 6),
        "lad_median": round(float(bl), 6),
    }

    if not build_hist:
        return est, None

    # Compact 32x32 zero-inclusive 2D histogram preserving cell means (cnt, mean_lx, mean_ly, mean_rho, mean_y)
    ymin, ymax = float(ly.min()), float(ly.max())
    ex = np.linspace(xmin, xmax + 1e-9, 33)
    ey = np.linspace(ymin, ymax + 1e-9, 33)
    ix = np.clip(np.searchsorted(ex, lx, side="right") - 1, 0, 31)
    iy = np.clip(np.searchsorted(ey, ly, side="right") - 1, 0, 31)
    flat = ix * 32 + iy
    cnt = np.bincount(flat, minlength=1024).astype(np.float64)
    nz = cnt > 0
    s_lx = np.bincount(flat, weights=lx, minlength=1024)[nz]
    s_ly = np.bincount(flat, weights=ly, minlength=1024)[nz]
    s_r = np.bincount(flat, weights=rp, minlength=1024)[nz]
    s_y = np.bincount(flat, weights=yp, minlength=1024)[nz]
    c_nz = cnt[nz]
    pb = np.column_stack([c_nz, s_lx / c_nz, s_ly / c_nz, s_r / c_nz, s_y / c_nz]).astype(np.float32)

    if lxz.size > 0:
        exz = np.linspace(float(lxz.min()), float(lxz.max()) + 1e-9, 33)
        ixz = np.clip(np.searchsorted(exz, lxz, side="right") - 1, 0, 31)
        cz = np.bincount(ixz, minlength=32).astype(np.float64)
        nzz = cz > 0
        s_lxz = np.bincount(ixz, weights=lxz, minlength=32)[nzz]
        s_rz = np.bincount(ixz, weights=rz, minlength=32)[nzz]
        s_yz = np.bincount(ixz, weights=yz, minlength=32)[nzz]
        cz_nz = cz[nzz]
        zb = np.column_stack([cz_nz, s_lxz / cz_nz, s_rz / cz_nz, s_yz / cz_nz]).astype(np.float32)
    else:
        zb = np.zeros((0, 4), dtype=np.float32)

    return est, (pb, zb, b40)


def exact_decomp_and_strata(
    rho1: np.ndarray,
    y1: np.ndarray,
    rho2: np.ndarray,
    y2: np.ndarray,
    mask: np.ndarray,
    rho_min: float,
    y_min: float = 0.0,
) -> dict:
    """
    Compute exact sufficient statistics for the full paired-cell drift decomposition
    (S1, S2, P_n, n_E, n_X, P_sums[13]) PLUS model-free physical density-stratum growth
    accounting (entrant, exit, rural 1-10, exurban 10-50, suburban 50-300, urban >300).
    """
    s1_m = mask & (rho1 > rho_min) & (y1 > y_min)
    s2_m = mask & (rho2 > rho_min) & (y2 > y_min)
    p_m = s1_m & s2_m
    e_m = s2_m & (~s1_m)
    x_m = s1_m & (~s2_m)

    S1 = suff_ols(rho1, y1, mask, rho_min, y_min)
    S2 = suff_ols(rho2, y2, mask, rho_min, y_min)

    x1 = np.log(rho1[p_m].astype(np.float64))
    x2 = np.log(rho2[p_m].astype(np.float64))
    z1 = np.log(y1[p_m].astype(np.float64))
    z2 = np.log(y2[p_m].astype(np.float64))
    P_sums = [
        float(x1.sum()), float(x2.sum()), float(z1.sum()), float(z2.sum()),
        float(np.dot(x1, x1)), float(np.dot(x2, x2)), float(np.dot(x1, x2)),
        float(np.dot(x1, z1)), float(np.dot(x2, z2)), float(np.dot(x2, z1)),
        float(np.dot(x1, z2)), float(np.dot(z1, z1)), float(np.dot(z2, z2)),
    ]

    # Physical density-stratum accounting over ALL CONUS cells (model-free expansion vs infill)
    def _stratum_stats(sm: np.ndarray) -> dict:
        n = int(sm.sum())
        if n == 0:
            return {"n": 0, "sum_rho1": 0.0, "sum_rho2": 0.0, "sum_y1": 0.0, "sum_y2": 0.0,
                    "pos_drho": 0.0, "pos_dy": 0.0, "mean_dx": 0.0, "mean_dz": 0.0}
        r1s = rho1[sm].astype(np.float64)
        r2s = rho2[sm].astype(np.float64)
        y1s = y1[sm].astype(np.float64)
        y2s = y2[sm].astype(np.float64)
        both_pos = (r1s > 0) & (r2s > 0) & (y1s > 0) & (y2s > 0)
        mdx = float(np.log(r2s[both_pos] / r1s[both_pos]).mean()) if np.any(both_pos) else 0.0
        mdz = float(np.log(y2s[both_pos] / y1s[both_pos]).mean()) if np.any(both_pos) else 0.0
        return {
            "n": n,
            "sum_rho1": float(r1s.sum()),
            "sum_rho2": float(r2s.sum()),
            "sum_y1": float(y1s.sum()),
            "sum_y2": float(y2s.sum()),
            "pos_drho": float(np.maximum(r2s - r1s, 0.0).sum()),
            "pos_dy": float(np.maximum(y2s - y1s, 0.0).sum()),
            "mean_dx": mdx,
            "mean_dz": mdz,
        }

    strata = {
        "entrant":     _stratum_stats(e_m),
        "exit":        _stratum_stats(x_m),
        "p_le10":      _stratum_stats(p_m & (rho1 <= 10.0)),
        "p_10_50":     _stratum_stats(p_m & (rho1 > 10.0) & (rho1 <= 50.0)),
        "p_50_300":    _stratum_stats(p_m & (rho1 > 50.0) & (rho1 <= 300.0)),
        "p_gt300":     _stratum_stats(p_m & (rho1 > 300.0)),
        "conus_all":   _stratum_stats(mask),
        "conus_r1_lt10":   _stratum_stats(mask & (rho1 < 10.0)),
        "conus_r1_10_300": _stratum_stats(mask & (rho1 >= 10.0) & (rho1 < 300.0)),
        "conus_r1_ge300":  _stratum_stats(mask & (rho1 >= 300.0)),
    }

    return {
        "S1": S1, "S2": S2,
        "P_n": int(p_m.sum()), "n_E": int(e_m.sum()), "n_X": int(x_m.sum()),
        "P_sums": P_sums,
        "physical_strata": strata,
    }


def block_100km_matrix(
    rho1: np.ndarray,
    y1: np.ndarray,
    rho2: np.ndarray,
    y2: np.ndarray,
    mask: np.ndarray,
    rho_min: float = 1.0,
    y_min: float = 0.0,
    blk_sz: int = 100,
) -> np.ndarray:
    """Compute (n_blocks, 10) sufficient-statistic matrix over 100-km spatial blocks."""
    H, W = mask.shape
    nb_c = (W + blk_sz - 1) // blk_sz
    nb_r = (H + blk_sz - 1) // blk_sz
    nb_tot = nb_r * nb_c
    out = np.zeros((nb_tot, 10), dtype=np.float64)

    for slot, (r, y) in enumerate([(rho1, y1), (rho2, y2)]):
        m = mask & (r > rho_min) & (y > y_min)
        rr, cc = np.nonzero(m)
        bid = (rr // blk_sz) * nb_c + (cc // blk_sz)
        lx = np.log(r[rr, cc].astype(np.float64))
        ly = np.log(y[rr, cc].astype(np.float64))
        off = slot * 5
        out[:, off + 0] = np.bincount(bid, minlength=nb_tot)
        out[:, off + 1] = np.bincount(bid, weights=lx, minlength=nb_tot)
        out[:, off + 2] = np.bincount(bid, weights=ly, minlength=nb_tot)
        out[:, off + 3] = np.bincount(bid, weights=lx * lx, minlength=nb_tot)
        out[:, off + 4] = np.bincount(bid, weights=lx * ly, minlength=nb_tot)

    keep = (out[:, 0] > 0) | (out[:, 5] > 0)
    return out[keep].astype(np.float64)


def state_48_matrix(
    rho1: np.ndarray,
    y1: np.ndarray,
    rho2: np.ndarray,
    y2: np.ndarray,
    state_mask: np.ndarray,
    rho_min: float = 1.0,
    y_min: float = 0.0,
) -> List[List[float]]:
    """
    Compute 48-state matrix for cross-state expansion-vs-infill tests (single pass over CONUS).
    Columns per state:
      0: fips
      1: d_beta (beta2 - beta1)
      2: d_beta_entry (beta(S2) - beta(P, t2))
      3: dense_infill_pop_share = sum_{rho1>=300} max(drho,0) / sum_all max(drho,0)
      4: frontier_pop_share     = sum_{rho1<10}   max(drho,0) / sum_all max(drho,0)
      5: frontier_y_share       = sum_{rho1<10}   max(dy,0)   / sum_all max(dy,0)
      6: t_diff_dens            = -b_P1 * Cov_P(x1, dx) / Var_P(x2)
      7: t_pop_disp             = -b_P1 * Var_P(dx)     / Var_P(x2)
      8: t_infra_x1             = Cov_P(x1, dz) / Var_P(x2)
    """
    # Extract CONUS active cells ONCE and group by FIPS code (50x faster than 48 full-grid scans)
    valid = state_mask > 0
    st_v = state_mask[valid]
    r1_v = rho1[valid].astype(np.float64)
    r2_v = rho2[valid].astype(np.float64)
    y1_v = y1[valid].astype(np.float64)
    y2_v = y2[valid].astype(np.float64)

    order = np.argsort(st_v, kind="mergesort")
    st_s = st_v[order]
    r1_s, r2_s, y1_s, y2_s = r1_v[order], r2_v[order], y1_v[order], y2_v[order]
    uniq, starts = np.unique(st_s, return_index=True)
    ends = np.append(starts[1:], st_s.size)
    spans = {int(u): (int(s), int(e)) for u, s, e in zip(uniq, starts, ends)}

    rows = []
    for fips in STATES_48:
        s0, s1 = spans[fips]
        r1 = r1_s[s0:s1]; r2 = r2_s[s0:s1]; y1a = y1_s[s0:s1]; y2a = y2_s[s0:s1]
        m1 = (r1 > rho_min) & (y1a > y_min)
        m2 = (r2 > rho_min) & (y2a > y_min)
        mp = m1 & m2

        def _b_ols(ra, ya):
            lx = np.log(ra); ly = np.log(ya)
            c = np.cov(lx, ly, ddof=0)
            return float(c[0, 1] / c[0, 0])

        b1 = _b_ols(r1[m1], y1a[m1])
        b2 = _b_ols(r2[m2], y2a[m2])

        x1 = np.log(r1[mp]); x2 = np.log(r2[mp]); z1 = np.log(y1a[mp]); z2 = np.log(y2a[mp])
        c1 = np.cov(x1, z1, ddof=0); c2 = np.cov(x2, z2, ddof=0)
        b_P1 = float(c1[0, 1] / c1[0, 0]); b_P2 = float(c2[0, 1] / c2[0, 0])
        vx2 = float(c2[0, 0])
        dx = x2 - x1; dz = z2 - z1
        cov_x1_dx = float(np.cov(x1, dx, ddof=0)[0, 1])
        var_dx = float(np.var(dx))
        cov_x1_dz = float(np.cov(x1, dz, ddof=0)[0, 1])

        pos_dr = np.maximum(r2 - r1, 0.0)
        pos_dy = np.maximum(y2a - y1a, 0.0)
        tot_dr = max(float(pos_dr.sum()), 1e-9)
        tot_dy = max(float(pos_dy.sum()), 1e-9)
        dense_sh = float(pos_dr[r1 >= 300.0].sum()) / tot_dr
        front_p_sh = float(pos_dr[r1 < 10.0].sum()) / tot_dr
        front_y_sh = float(pos_dy[r1 < 10.0].sum()) / tot_dy

        rows.append([
            float(fips),
            round(b2 - b1, 6),
            round(b2 - b_P2, 6),
            round(dense_sh, 6),
            round(front_p_sh, 6),
            round(front_y_sh, 6),
            round(-b_P1 * cov_x1_dx / vx2, 6),
            round(-b_P1 * var_dx / vx2, 6),
            round(cov_x1_dz / vx2, 6),
        ])
    return rows


# =============================================================================
# Sub-km Shift Computations (Streaming Low-RAM for GHSL 100-m + Exact NLCD 250-m)
# =============================================================================

@gu.njit(cache=True)
def _ghsl_100m_strip_shifts_numba(
    p_strip: np.ndarray,
    s_strip: np.ndarray,
    v_strip: np.ndarray,
    m_sub: np.ndarray,
    acc_s: np.ndarray,
    acc_v: np.ndarray,
    filt_arr: np.ndarray,
) -> None:
    """
    Fast O(1)-per-cell 2D-prefix-sum kernel accumulating exact OLS sufficient statistics
    for all 10x10 = 100 sub-km shifts across 5 filters in one pass over a 100-m strip.
    """
    nr, nc = m_sub.shape
    H100, W100 = p_strip.shape
    nf = filt_arr.shape[0]

    # Precompute 2D prefix sums (H100+1) x (W100+1)
    P = np.zeros((H100 + 1, W100 + 1), dtype=np.float64)
    S = np.zeros((H100 + 1, W100 + 1), dtype=np.float64)
    V = np.zeros((H100 + 1, W100 + 1), dtype=np.float64)
    for r in range(H100):
        rp = 0.0
        rs = 0.0
        rv = 0.0
        for c in range(W100):
            rp += float(p_strip[r, c])
            rs += float(s_strip[r, c])
            rv += float(v_strip[r, c])
            P[r + 1, c + 1] = P[r, c + 1] + rp
            S[r + 1, c + 1] = S[r, c + 1] + rs
            V[r + 1, c + 1] = V[r, c + 1] + rv

    for dr in range(10):
        for dc in range(10):
            sh = dr * 10 + dc
            for r in range(nr):
                r0 = r * 10 + dr
                r1 = r0 + 10
                for c in range(nc):
                    if not m_sub[r, c]:
                        continue
                    c0 = c * 10 + dc
                    c1 = c0 + 10
                    pv = P[r1, c1] - P[r0, c1] - P[r1, c0] + P[r0, c0]
                    if pv <= 1.0:
                        continue
                    sv = S[r1, c1] - S[r0, c1] - S[r1, c0] + S[r0, c0]
                    vv = V[r1, c1] - V[r0, c1] - V[r1, c0] + V[r0, c0]
                    lx = np.log(pv)
                    if sv > 0.0:
                        ls = np.log(sv)
                        for fi in range(nf):
                            if pv > filt_arr[fi]:
                                acc_s[fi, sh, 0] += 1.0
                                acc_s[fi, sh, 1] += lx
                                acc_s[fi, sh, 2] += ls
                                acc_s[fi, sh, 3] += lx * lx
                                acc_s[fi, sh, 4] += lx * ls
                                acc_s[fi, sh, 5] += ls * ls
                    if vv > 0.0:
                        lv = np.log(vv)
                        for fi in range(nf):
                            if pv > filt_arr[fi]:
                                acc_v[fi, sh, 0] += 1.0
                                acc_v[fi, sh, 1] += lx
                                acc_v[fi, sh, 2] += lv
                                acc_v[fi, sh, 3] += lx * lx
                                acc_v[fi, sh, 4] += lx * lv
                                acc_v[fi, sh, 5] += lv * lv


def compute_ghsl_100m_shifts(ghsl_dir: Path, conus_mask_1km: np.ndarray) -> dict:
    """
    Exhaustive 10 x 10 = 100 sub-km shifts (dr, dc in {0..9} x 100 m) on 2020 100-m GHSL
    (pop, built_s, built_v). Streams in 50-km (500-row) horizontal chunks so peak RAM < 1 GB.
    """
    t0 = time.time()
    p_mm = np.load(ghsl_dir / "ghsl_100m_pop_2020.npy", mmap_mode="r")
    s_mm = np.load(ghsl_dir / "ghsl_100m_built_s_2020.npy", mmap_mode="r")
    v_mm = np.load(ghsl_dir / "ghsl_100m_built_v_2020.npy", mmap_mode="r")

    H100, W100 = p_mm.shape
    H1, W1 = H100 // 10, W100 // 10  # 3040, 5600
    shift_filters = [1.0, 5.0, 10.0, 50.0, 100.0]
    filt_arr = np.array(shift_filters, dtype=np.float64)

    acc_s = np.zeros((len(shift_filters), 100, 6), dtype=np.float64)
    acc_v = np.zeros((len(shift_filters), 100, 6), dtype=np.float64)

    chunk_1km = 50
    for r1_0 in range(0, H1 - 1, chunk_1km):
        r1_1 = min(H1 - 1, r1_0 + chunk_1km)
        m_sub = conus_mask_1km[r1_0:r1_1, :W1 - 1]
        if not np.any(m_sub):
            continue
        p_strip = np.array(p_mm[r1_0 * 10: r1_1 * 10 + 10, :])
        s_strip = np.array(s_mm[r1_0 * 10: r1_1 * 10 + 10, :])
        v_strip = np.array(v_mm[r1_0 * 10: r1_1 * 10 + 10, :])
        _ghsl_100m_strip_shifts_numba(p_strip, s_strip, v_strip, m_sub, acc_s, acc_v, filt_arr)
        del p_strip, s_strip, v_strip

    del p_mm, s_mm, v_mm
    out = {"built_s": {}, "built_v": {}}
    for fi, rf in enumerate(shift_filters):
        out["built_s"][str(rf)] = [round(ols_beta_from_suff(acc_s[fi, k]), 6) for k in range(100)]
        out["built_v"][str(rf)] = [round(ols_beta_from_suff(acc_v[fi, k]), 6) for k in range(100)]
    print(f"  Computed 100 GHSL 100-m sub-km shifts in {time.time()-t0:.1f}s", flush=True)
    return out


@gu.njit(cache=True)
def _nlcd_250m_shifts_numba(pop250: np.ndarray, imp250: np.ndarray, m_sub: np.ndarray, filt_arr: np.ndarray) -> np.ndarray:
    H1, W1 = m_sub.shape
    nf = filt_arr.shape[0]
    acc = np.zeros((nf, 16, 6), dtype=np.float64)
    for dr in range(4):
        for dc in range(4):
            sh = dr * 4 + dc
            for r in range(H1):
                r0 = r * 4 + dr
                for c in range(W1):
                    if not m_sub[r, c]:
                        continue
                    c0 = c * 4 + dc
                    pv = 0.0
                    yv = 0.0
                    for ir in range(4):
                        for ic in range(4):
                            pv += float(pop250[r0 + ir, c0 + ic])
                            yv += float(imp250[r0 + ir, c0 + ic])
                    if pv <= 1.0 or yv <= 0.0:
                        continue
                    lx = np.log(pv)
                    ly = np.log(yv)
                    for fi in range(nf):
                        if pv > filt_arr[fi]:
                            acc[fi, sh, 0] += 1.0
                            acc[fi, sh, 1] += lx
                            acc[fi, sh, 2] += ly
                            acc[fi, sh, 3] += lx * lx
                            acc[fi, sh, 4] += lx * ly
                            acc[fi, sh, 5] += ly * ly
    return acc


def compute_nlcd_census_250m_shifts(census_dir: Path, nlcd_dir: Path, conus_mask_1km: np.ndarray) -> dict:
    """Exhaustive 4 x 4 = 16 exact 250-m shifts on 2010 & 2020 Pure Census + NLCD."""
    t0 = time.time()
    H1, W1 = conus_mask_1km.shape  # 3250, 4900
    m_sub = conus_mask_1km[:H1 - 1, :W1 - 1]
    filt_arr = np.array(FILTERS_CONT, dtype=np.float64)
    out = {}
    for yr in (2010, 2020):
        pop250 = np.load(census_dir / f"census_{yr}_pop_albers250m.npy")
        imp250 = np.load(nlcd_dir / f"nlcd_imp_{yr}_albers250m.npy")
        acc = _nlcd_250m_shifts_numba(pop250, imp250, m_sub, filt_arr)
        out[str(yr)] = {
            str(rf): [round(ols_beta_from_suff(acc[fi, sh]), 6) for sh in range(16)]
            for fi, rf in enumerate(FILTERS_CONT)
        }
        del pop250, imp250
    print(f"  Computed 16 Pure-Census+NLCD 250-m sub-km shifts in {time.time()-t0:.1f}s", flush=True)
    return out


# =============================================================================
# Main Aggregation Pipeline
# =============================================================================

def main() -> None:
    ap = argparse.ArgumentParser(description="Aggregate all CONUS rasters into exact PC-6120 sufficient statistics.")
    ap.add_argument("--work-dir", type=Path, default=Path("./pc6120_work"))
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent.parent / "data")
    args = ap.parse_args()

    t_start = time.time()
    wd = args.work_dir
    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    ghsl_dir = wd / "processed" / "ghsl"
    census_dir = wd / "processed" / "census"
    nlcd_dir = wd / "processed" / "nlcd"
    vulcan_dir = wd / "processed" / "vulcan"
    wp_dir = wd / "processed" / "worldpop"
    yang_dir = wd / "processed" / "yang2026"

    meta: Dict[str, object] = {}
    npz_arrays: Dict[str, np.ndarray] = {}

    # ------------------------------------------------------------------
    # 1. Yang et al. (2026) Baseline & GHSL Cross-Calibration (Equi7 1-km)
    # ------------------------------------------------------------------
    print("=== [1/6] Aggregating Yang et al. (2026) baseline & GHSL cross-calibration ===", flush=True)
    y_pop = np.load(yang_dir / "yang_pop.npy")
    y_mask = np.ones(y_pop.shape, dtype=bool)
    yang_suff = {}
    exact_est = {}
    for key in ["total_mass", "building_mass_tot", "building_footprint_tot", "vulcan2015_res_co2"]:
        arr = np.load(yang_dir / f"yang_{key}.npy")
        yang_suff[key] = {str(rf): suff_ols(y_pop, arr, y_mask, rf, y_min=1.0) for rf in FILTERS_ALL}
        if key in ("total_mass", "building_mass_tot"):
            ek = f"yang2026_{key}"
            est, (pb, zb, b40) = exact_8_estimators_and_hist(y_pop, arr, y_mask, rho_min=1.0, y_min=1.0, build_hist=True)
            exact_est[ek] = est
            npz_arrays[f"h32_pos_{ek}"] = pb
            npz_arrays[f"h32_zer_{ek}"] = zb
            npz_arrays[f"b40_{ek}"] = b40
    meta["yang2026_suff"] = yang_suff

    # GHSL 2020 -> Equi7 cross-calibration against Frantz et al. (2023) / Yang et al. (2026)
    g_eq_pop = np.load(yang_dir / "ghsl2020_pop_equi7.npy")
    g_eq_bs = np.load(yang_dir / "ghsl2020_built_s_equi7.npy")
    g_eq_bs_nr = np.load(yang_dir / "ghsl2020_built_s_nres_equi7.npy")
    g_eq_bv = np.load(yang_dir / "ghsl2020_built_v_equi7.npy")
    g_eq_bv_nr = np.load(yang_dir / "ghsl2020_built_v_nres_equi7.npy")
    g_eq_bv_res = np.maximum(g_eq_bv - g_eq_bv_nr, 0.0)

    mp10 = (y_pop > 10.0) & (g_eq_pop > 0.0)
    pop_r = float(np.corrcoef(y_pop[mp10].astype(np.float64), g_eq_pop[mp10].astype(np.float64))[0, 1])

    calib = {"pop_corr_rho10": {"n": int(mp10.sum()), "pearson_r": round(pop_r, 6)}}
    calib_pairs = [
        ("Frantz_BldgMass_Tot_vs_GHS_BUILT_V_Tot", "building_mass_tot", g_eq_bv),
        ("Frantz_BldgMass_Res_vs_GHS_BUILT_V_Res", "building_mass_res", g_eq_bv_res),
        ("Frantz_BldgMass_NRes_vs_GHS_BUILT_V_NRes", "building_mass_nres", g_eq_bv_nr),
        ("Frantz_BldgFootprint_Tot_vs_GHS_BUILT_S_Tot", "building_footprint_tot", g_eq_bs),
        ("Frantz_TotalMass_vs_GHS_BUILT_V_Tot", "total_mass", g_eq_bv),
    ]
    for cname, yk, garr in calib_pairs:
        yarr = np.load(yang_dir / f"yang_{yk}.npy")
        mc = (y_pop > 1.0) & (yarr > 1.0) & (garr > 0.0)
        ly = np.log(yarr[mc].astype(np.float64))
        lg = np.log(garr[mc].astype(np.float64))
        lp = np.log(y_pop[mc].astype(np.float64))
        c_yg = np.cov(lg, ly, ddof=0)
        c_yp = np.cov(lp, ly, ddof=0)
        c_gp = np.cov(lp, lg, ddof=0)
        calib[cname] = {
            "n": int(mc.sum()),
            "log_elasticity_y_on_ghsl": float(c_yg[0, 1] / c_yg[0, 0]),
            "r2_y_on_ghsl": float((c_yg[0, 1] ** 2) / (c_yg[0, 0] * c_yg[1, 1])),
            "aggregate_ratio_y_over_ghsl": float(yarr[mc].sum(dtype=np.float64) / garr[mc].sum(dtype=np.float64)),
            "beta_yang_on_census": float(c_yp[0, 1] / c_yp[0, 0]),
            "beta_ghsl_on_census": float(c_gp[0, 1] / c_gp[0, 0]),
            "beta_diff": float(c_gp[0, 1] / c_gp[0, 0] - c_yp[0, 1] / c_yp[0, 0]),
        }
    meta["calibration_ghsl_yang"] = calib
    del y_pop, g_eq_pop, g_eq_bs, g_eq_bs_nr, g_eq_bv, g_eq_bv_nr, g_eq_bv_res
    gc.collect()

    # ------------------------------------------------------------------
    # 2. Track A — GHSL R2023A 1975-2025 (1-km Mollweide) + 100-m Shifts + Zero-Circularity
    # ------------------------------------------------------------------
    print("=== [2/6] Aggregating GHSL R2023A 1975-2025, 100-m shifts, and zero-circularity ===", flush=True)
    sm_moll = np.load(census_dir / "state_mask_moll1km.npy")
    m_moll = sm_moll > 0

    def _load_ghsl_ep(ep: int) -> Dict[str, np.ndarray]:
        pop = np.load(ghsl_dir / f"ghsl_1km_pop_{ep}.npy")
        bs = np.load(ghsl_dir / f"ghsl_1km_built_s_{ep}.npy")
        bs_nr = np.load(ghsl_dir / f"ghsl_1km_built_s_nres_{ep}.npy")
        bv = np.load(ghsl_dir / f"ghsl_1km_built_v_{ep}.npy")
        bv_nr = np.load(ghsl_dir / f"ghsl_1km_built_v_nres_{ep}.npy")
        return {
            "pop": pop,
            "built_s_tot": bs,
            "built_s_res": np.maximum(bs - bs_nr, 0.0),
            "built_s_nres": bs_nr,
            "built_v_tot": bv,
            "built_v_res": np.maximum(bv - bv_nr, 0.0),
            "built_v_nres": bv_nr,
        }

    ghsl_measures = ["built_s_tot", "built_s_res", "built_s_nres", "built_v_tot", "built_v_res", "built_v_nres"]
    ghsl_suff_ts = {mn: {str(rf): {} for rf in FILTERS_ALL} for mn in ghsl_measures}
    ghsl_conus_totals = {}
    est_endpoints: Dict[str, Dict[str, Dict[str, float]]] = {}

    cache_ep: Dict[int, Dict[str, np.ndarray]] = {}
    for ep in GHSL_EPOCHS:
        d = _load_ghsl_ep(ep)
        ghsl_conus_totals[str(ep)] = {
            "pop": float(d["pop"][m_moll].sum(dtype=np.float64)),
            "built_s_tot_m2": float(d["built_s_tot"][m_moll].sum(dtype=np.float64)),
            "built_v_tot_m3": float(d["built_v_tot"][m_moll].sum(dtype=np.float64)),
        }
        for mn in ghsl_measures:
            for rf in FILTERS_ALL:
                ghsl_suff_ts[mn][str(rf)][str(ep)] = suff_ols(d["pop"], d[mn], m_moll, rf, 0.0)
        if ep in (1975, 2000, 2010, 2020, 2025):
            cache_ep[ep] = d
        if ep in (1975, 2020, 2025):
            for mn in ghsl_measures:
                if ep == 2020:
                    ek = f"ghsl2020_{mn}"
                    est, (pb, zb, b40) = exact_8_estimators_and_hist(d["pop"], d[mn], m_moll, 1.0, 0.0, build_hist=True)
                    exact_est[ek] = est
                    npz_arrays[f"h32_pos_{ek}"] = pb
                    npz_arrays[f"h32_zer_{ek}"] = zb
                    npz_arrays[f"b40_{ek}"] = b40
                if ep in (1975, 2025):
                    for rf in (1.0, 10.0):
                        est_e, _ = exact_8_estimators_and_hist(d["pop"], d[mn], m_moll, rf, 0.0, build_hist=False)
                        est_endpoints.setdefault(f"ghsl_{mn}_rho{int(rf)}", {})[str(ep)] = est_e
        if ep not in cache_ep:
            del d
    meta["ghsl_suff_ts"] = ghsl_suff_ts
    meta["ghsl_conus_totals"] = ghsl_conus_totals

    # GHSL decompositions, 100-km blocks, and 48-state matrices
    ghsl_decomps = {mn: {} for mn in ghsl_measures}
    state_48 = {}
    for mn in ghsl_measures:
        ghsl_decomps[mn]["1975_2025_rho1"] = exact_decomp_and_strata(
            cache_ep[1975]["pop"], cache_ep[1975][mn], cache_ep[2025]["pop"], cache_ep[2025][mn], m_moll, 1.0)
        ghsl_decomps[mn]["1975_2025_rho10"] = exact_decomp_and_strata(
            cache_ep[1975]["pop"], cache_ep[1975][mn], cache_ep[2025]["pop"], cache_ep[2025][mn], m_moll, 10.0)
        npz_arrays[f"blk100_ghsl_{mn}"] = block_100km_matrix(
            cache_ep[1975]["pop"], cache_ep[1975][mn], cache_ep[2025]["pop"], cache_ep[2025][mn], m_moll, 1.0)
        if mn in ("built_s_tot", "built_v_tot"):
            ghsl_decomps[mn]["1975_2000_rho1"] = exact_decomp_and_strata(
                cache_ep[1975]["pop"], cache_ep[1975][mn], cache_ep[2000]["pop"], cache_ep[2000][mn], m_moll, 1.0)
            ghsl_decomps[mn]["2000_2025_rho1"] = exact_decomp_and_strata(
                cache_ep[2000]["pop"], cache_ep[2000][mn], cache_ep[2025]["pop"], cache_ep[2025][mn], m_moll, 1.0)
            ghsl_decomps[mn]["1975_2000_rho10"] = exact_decomp_and_strata(
                cache_ep[1975]["pop"], cache_ep[1975][mn], cache_ep[2000]["pop"], cache_ep[2000][mn], m_moll, 10.0)
            ghsl_decomps[mn]["2000_2025_rho10"] = exact_decomp_and_strata(
                cache_ep[2000]["pop"], cache_ep[2000][mn], cache_ep[2025]["pop"], cache_ep[2025][mn], m_moll, 10.0)
            state_48[f"ghsl_{mn}_rho1"] = state_48_matrix(
                cache_ep[1975]["pop"], cache_ep[1975][mn], cache_ep[2025]["pop"], cache_ep[2025][mn], sm_moll, 1.0)
            state_48[f"ghsl_{mn}_rho10"] = state_48_matrix(
                cache_ep[1975]["pop"], cache_ep[1975][mn], cache_ep[2025]["pop"], cache_ep[2025][mn], sm_moll, 10.0)
    meta["ghsl_decomps"] = ghsl_decomps

    # Zero-circularity audit (Pure Census vs GHS-POP on identical Mollweide 2010 & 2020 cells)
    c10_moll = np.load(census_dir / "census_2010_pop_moll1km.npy")
    c20_moll = np.load(census_dir / "census_2020_pop_moll1km.npy")
    c10_pop_raster_sum = int(round(float(c10_moll.sum(dtype=np.float64))))
    c20_pop_raster_sum = int(round(float(c20_moll.sum(dtype=np.float64))))
    hu10_moll = np.load(census_dir / "census_2010_hu_moll1km.npy")
    hu20_moll = np.load(census_dir / "census_2020_hu_moll1km.npy")
    circularity = {mn: {} for mn in ghsl_measures}
    for mn in ghsl_measures:
        for rf in FILTERS_CONT:
            circularity[mn][str(rf)] = {
                "census_2010": suff_ols(c10_moll, cache_ep[2010][mn], m_moll, rf, 0.0),
                "census_2020": suff_ols(c20_moll, cache_ep[2020][mn], m_moll, rf, 0.0),
                "ghspop_2010": suff_ols(cache_ep[2010]["pop"], cache_ep[2010][mn], m_moll, rf, 0.0),
                "ghspop_2020": suff_ols(cache_ep[2020]["pop"], cache_ep[2020][mn], m_moll, rf, 0.0),
            }
    meta["circularity_suff"] = circularity

    # Projection sensitivity (Mollweide part, housing_units > 0.5 matching >=1/2 unit)
    proj_sens = {"Mollweide_54009": {}}
    for rf in FILTERS_CONT:
        s10 = suff_ols(c10_moll, hu10_moll, m_moll, rf, 0.5)
        s20 = suff_ols(c20_moll, hu20_moll, m_moll, rf, 0.5)
        b10, b20 = ols_beta_from_suff(s10), ols_beta_from_suff(s20)
        proj_sens["Mollweide_54009"][str(rf)] = {
            "2010": b10, "2020": b20, "delta": b20 - b10, "n20": int(s20[0]),
        }

    # Free large 1-km epoch caches before streaming 100-m shifts
    del cache_ep, c10_moll, c20_moll, hu10_moll, hu20_moll, sm_moll
    gc.collect()
    # 100 GHSL 100-m sub-km shifts
    meta["shifts_ghsl_100m"] = compute_ghsl_100m_shifts(ghsl_dir, m_moll)
    del m_moll
    gc.collect()

    # ------------------------------------------------------------------
    # 3. Track B — USGS Annual NLCD (1985-2024) + Pure Census + Housing Units + WorldPop (Albers 1-km)
    # ------------------------------------------------------------------
    print("=== [3/6] Aggregating Annual NLCD (Albers 1-km & 250-m shifts) & Census Housing Units ===", flush=True)
    sm_alb = np.load(census_dir / "state_mask_albers1km.npy")
    m_alb = sm_alb > 0
    c10_alb = np.load(census_dir / "census_2010_pop_albers1km.npy")
    c20_alb = np.load(census_dir / "census_2020_pop_albers1km.npy")
    hu10_alb = np.load(census_dir / "census_2010_hu_albers1km.npy")
    hu20_alb = np.load(census_dir / "census_2020_hu_albers1km.npy")

    nlcd_suff = {
        "pure_census": {str(rf): {} for rf in FILTERS_ALL},
        "housing_units": {str(rf): {} for rf in FILTERS_ALL},
        "ghspop_1985_2024": {str(rf): {} for rf in FILTERS_ALL},
        "worldpop_2000_2020": {str(rf): {} for rf in FILTERS_CONT},
    }
    nlcd_totals = {}
    nlcd_cache = {}
    ghspop_alb_cache = {}

    for yr in NLCD_EPOCHS:
        imp = np.load(nlcd_dir / f"nlcd_imp_{yr}_albers1km.npy")
        gp = np.load(nlcd_dir / f"ghspop_{yr}_albers1km.npy")
        nlcd_totals[str(yr)] = float(imp[m_alb].sum(dtype=np.float64)) / 1e6
        for rf in FILTERS_ALL:
            nlcd_suff["ghspop_1985_2024"][str(rf)][str(yr)] = suff_ols(gp, imp, m_alb, rf, 0.0)
        if yr in (1985, 2005, 2010, 2020, 2024):
            nlcd_cache[yr] = imp
            ghspop_alb_cache[yr] = gp
        if yr in (2000, 2005, 2010, 2015, 2020):
            wp_p = wp_dir / f"worldpop_{yr}_albers1km.npy"
            if wp_p.exists():
                wp = np.load(wp_p)
                for rf in FILTERS_CONT:
                    nlcd_suff["worldpop_2000_2020"][str(rf)][str(yr)] = suff_ols(wp, imp, m_alb, rf, 0.0)
        if yr in (2010, 2020):
            cp = c10_alb if yr == 2010 else c20_alb
            hu = hu10_alb if yr == 2010 else hu20_alb
            for rf in FILTERS_ALL:
                nlcd_suff["pure_census"][str(rf)][str(yr)] = suff_ols(cp, imp, m_alb, rf, 0.0)
                nlcd_suff["housing_units"][str(rf)][str(yr)] = suff_ols(cp, hu, m_alb, rf, 0.5)
            for rf in (1.0, 10.0):
                est_e, _ = exact_8_estimators_and_hist(cp, imp, m_alb, rf, 0.0, build_hist=False)
                est_endpoints.setdefault(f"nlcd_census_rho{int(rf)}", {})[str(yr)] = est_e
            if yr == 2020:
                est, (pb, zb, b40) = exact_8_estimators_and_hist(cp, imp, m_alb, 1.0, 0.0, build_hist=True)
                exact_est["nlcd2020_census"] = est
                npz_arrays["h32_pos_nlcd2020_census"] = pb
                npz_arrays["h32_zer_nlcd2020_census"] = zb
                npz_arrays["b40_nlcd2020_census"] = b40
                est_gp, (pb_gp, zb_gp, b40_gp) = exact_8_estimators_and_hist(gp, imp, m_alb, 1.0, 0.0, build_hist=True)
                exact_est["nlcd2020_ghspop"] = est_gp
                npz_arrays["h32_pos_nlcd2020_ghspop"] = pb_gp
                npz_arrays["h32_zer_nlcd2020_ghspop"] = zb_gp
                npz_arrays["b40_nlcd2020_ghspop"] = b40_gp
        if yr in (1985, 2005, 2024):
            for rf in (1.0, 10.0):
                est_e, _ = exact_8_estimators_and_hist(gp, imp, m_alb, rf, 0.0, build_hist=False)
                est_endpoints.setdefault(f"nlcd_ghspop_rho{int(rf)}", {})[str(yr)] = est_e

    meta["nlcd_suff"] = nlcd_suff
    meta["nlcd_conus_imp_km2"] = nlcd_totals

    # NLCD decompositions at BOTH rho>1 and rho>10 (directly addressing Reviewer 3!)
    meta["nlcd_decomps"] = {
        "census_2010_2020_rho1":   exact_decomp_and_strata(c10_alb, nlcd_cache[2010], c20_alb, nlcd_cache[2020], m_alb, 1.0),
        "census_2010_2020_rho10":  exact_decomp_and_strata(c10_alb, nlcd_cache[2010], c20_alb, nlcd_cache[2020], m_alb, 10.0),
        "ghspop_1985_2005_rho1":   exact_decomp_and_strata(ghspop_alb_cache[1985], nlcd_cache[1985], ghspop_alb_cache[2005], nlcd_cache[2005], m_alb, 1.0),
        "ghspop_2005_2024_rho1":   exact_decomp_and_strata(ghspop_alb_cache[2005], nlcd_cache[2005], ghspop_alb_cache[2024], nlcd_cache[2024], m_alb, 1.0),
        "ghspop_1985_2024_rho1":   exact_decomp_and_strata(ghspop_alb_cache[1985], nlcd_cache[1985], ghspop_alb_cache[2024], nlcd_cache[2024], m_alb, 1.0),
        "ghspop_1985_2005_rho10":  exact_decomp_and_strata(ghspop_alb_cache[1985], nlcd_cache[1985], ghspop_alb_cache[2005], nlcd_cache[2005], m_alb, 10.0),
        "ghspop_2005_2024_rho10":  exact_decomp_and_strata(ghspop_alb_cache[2005], nlcd_cache[2005], ghspop_alb_cache[2024], nlcd_cache[2024], m_alb, 10.0),
        "ghspop_1985_2024_rho10":  exact_decomp_and_strata(ghspop_alb_cache[1985], nlcd_cache[1985], ghspop_alb_cache[2024], nlcd_cache[2024], m_alb, 10.0),
    }
    npz_arrays["blk100_nlcd_census"] = block_100km_matrix(c10_alb, nlcd_cache[2010], c20_alb, nlcd_cache[2020], m_alb, 1.0)
    npz_arrays["blk100_nlcd_census_rho10"] = block_100km_matrix(c10_alb, nlcd_cache[2010], c20_alb, nlcd_cache[2020], m_alb, 10.0)
    npz_arrays["blk100_nlcd_ghspop_85_24_rho1"] = block_100km_matrix(ghspop_alb_cache[1985], nlcd_cache[1985], ghspop_alb_cache[2024], nlcd_cache[2024], m_alb, 1.0)
    npz_arrays["blk100_nlcd_ghspop_85_05_rho10"] = block_100km_matrix(ghspop_alb_cache[1985], nlcd_cache[1985], ghspop_alb_cache[2005], nlcd_cache[2005], m_alb, 10.0)
    npz_arrays["blk100_nlcd_ghspop_05_24_rho10"] = block_100km_matrix(ghspop_alb_cache[2005], nlcd_cache[2005], ghspop_alb_cache[2024], nlcd_cache[2024], m_alb, 10.0)

    state_48["nlcd_census_rho1"] = state_48_matrix(c10_alb, nlcd_cache[2010], c20_alb, nlcd_cache[2020], sm_alb, 1.0)
    state_48["nlcd_census_rho10"] = state_48_matrix(c10_alb, nlcd_cache[2010], c20_alb, nlcd_cache[2020], sm_alb, 10.0)
    state_48["nlcd_ghspop_85_05_rho10"] = state_48_matrix(ghspop_alb_cache[1985], nlcd_cache[1985], ghspop_alb_cache[2005], nlcd_cache[2005], sm_alb, 10.0)
    state_48["nlcd_ghspop_05_24_rho10"] = state_48_matrix(ghspop_alb_cache[2005], nlcd_cache[2005], ghspop_alb_cache[2024], nlcd_cache[2024], sm_alb, 10.0)

    proj_sens["Albers_5070"] = {}
    for rf in FILTERS_CONT:
        s10 = suff_ols(c10_alb, hu10_alb, m_alb, rf, 0.5)
        s20 = suff_ols(c20_alb, hu20_alb, m_alb, rf, 0.5)
        b10, b20 = ols_beta_from_suff(s10), ols_beta_from_suff(s20)
        proj_sens["Albers_5070"][str(rf)] = {"2010": b10, "2020": b20, "delta": b20 - b10, "n20": int(s20[0])}

    meta["shifts_nlcd_census_250m"] = compute_nlcd_census_250m_shifts(census_dir, nlcd_dir, m_alb)
    del c10_alb, c20_alb, hu10_alb, hu20_alb, sm_alb, m_alb, nlcd_cache, ghspop_alb_cache
    gc.collect()

    # ------------------------------------------------------------------
    # 4. Track C — Vulcan v4.0 (2010-2022) + Pure Census + WorldPop Annual (Vulcan LCC 1-km)
    # ------------------------------------------------------------------
    print("=== [4/6] Aggregating Vulcan v4.0 (2010-2022) with Pure Census & Annual WorldPop ===", flush=True)
    sm_vlcc = np.load(census_dir / "state_mask_vlcc1km.npy")
    m_vlcc = sm_vlcc > 0
    c10_vlcc = np.load(census_dir / "census_2010_pop_vlcc1km.npy")
    c20_vlcc = np.load(census_dir / "census_2020_pop_vlcc1km.npy")
    hu10_vlcc = np.load(census_dir / "census_2010_hu_vlcc1km.npy")
    hu20_vlcc = np.load(census_dir / "census_2020_hu_vlcc1km.npy")
    area_vlcc = np.load(vulcan_dir / "vulcan_area_km2.npy")

    proj_sens["Vulcan_LCC"] = {}
    for rf in FILTERS_CONT:
        s10 = suff_ols(c10_vlcc, hu10_vlcc, m_vlcc, rf, 0.5)
        s20 = suff_ols(c20_vlcc, hu20_vlcc, m_vlcc, rf, 0.5)
        b10, b20 = ols_beta_from_suff(s10), ols_beta_from_suff(s20)
        proj_sens["Vulcan_LCC"][str(rf)] = {"2010": b10, "2020": b20, "delta": b20 - b10, "n20": int(s20[0])}
    meta["projection_sensitivity"] = proj_sens

    # Baseline Vulcan threshold y > 1.0 tC/yr (matching Yang et al. 2026 vulcan2015_res_co2 rule),
    # plus y > 0.0 sensitivity recorded separately for full transparency on trace (<1 tC/yr) cells.
    VULCAN_YMIN = 1.0
    vulcan_suff = {sec: {str(rf): {} for rf in FILTERS_ALL} for sec in VULCAN_SECTORS}
    vulcan_ymin0_suff = {sec: {str(rf): {} for rf in FILTERS_CONT} for sec in VULCAN_SECTORS}
    vulcan_wp_suff = {sec: {str(rf): {} for rf in FILTERS_CONT} for sec in VULCAN_SECTORS}
    vulcan_area_norm = {sec: {} for sec in VULCAN_SECTORS}
    vulcan_decomps = {sec: {} for sec in VULCAN_SECTORS}

    # Preload annual WorldPop on Vulcan LCC
    wp_vlcc = {}
    for yr in WORLDPOP_VULCAN_YRS:
        wp_p = wp_dir / f"worldpop_{yr}_vlcc1km.npy"
        if wp_p.exists():
            wp_vlcc[yr] = np.load(wp_p)

    for sec in VULCAN_SECTORS:
        v10 = np.load(vulcan_dir / f"vulcan_{sec}_2010.npy")
        v20 = np.load(vulcan_dir / f"vulcan_{sec}_2020.npy")
        for yr in VULCAN_CENSUS_YRS:
            vy = v10 if yr == 2010 else (v20 if yr == 2020 else np.load(vulcan_dir / f"vulcan_{sec}_{yr}.npy"))
            cp = c10_vlcc if yr == 2010 else c20_vlcc
            for rf in FILTERS_ALL:
                vulcan_suff[sec][str(rf)][str(yr)] = suff_ols(cp, vy, m_vlcc, rf, VULCAN_YMIN)
            for rf in FILTERS_CONT:
                vulcan_ymin0_suff[sec][str(rf)][str(yr)] = suff_ols(cp, vy, m_vlcc, rf, 0.0)
            if yr in (2010, 2020):
                # Area-normalization check: (rho/A, y/A) vs raw (rho, y)
                b_raw = ols_beta_from_suff(vulcan_suff[sec]["1.0"][str(yr)])
                b_norm = ols_beta_from_suff(suff_ols(cp / area_vlcc, vy / area_vlcc, m_vlcc, 1.0, VULCAN_YMIN))
                vulcan_area_norm[sec][str(yr)] = {
                    "beta_raw": round(b_raw, 6), "beta_area_norm": round(b_norm, 6), "diff": round(b_norm - b_raw, 6),
                }
                for rf in (1.0, 10.0):
                    est_e, _ = exact_8_estimators_and_hist(cp, vy, m_vlcc, rf, VULCAN_YMIN, build_hist=False)
                    est_endpoints.setdefault(f"vulcan_{sec}_rho{int(rf)}", {})[str(yr)] = est_e
                if yr == 2020:
                    ek = f"vulcan2020_{sec}"
                    est, (pb, zb, b40) = exact_8_estimators_and_hist(cp, vy, m_vlcc, 1.0, VULCAN_YMIN, build_hist=True)
                    exact_est[ek] = est
                    npz_arrays[f"h32_pos_{ek}"] = pb
                    npz_arrays[f"h32_zer_{ek}"] = zb
                    npz_arrays[f"b40_{ek}"] = b40

        # Annual WorldPop 2010-2020 cross-check
        for yr, wp in wp_vlcc.items():
            vy = v10 if yr == 2010 else (v20 if yr == 2020 else np.load(vulcan_dir / f"vulcan_{sec}_{yr}.npy"))
            for rf in FILTERS_CONT:
                vulcan_wp_suff[sec][str(rf)][str(yr)] = suff_ols(wp, vy, m_vlcc, rf, VULCAN_YMIN)

        vulcan_decomps[sec]["2010_2020_rho1"] = exact_decomp_and_strata(c10_vlcc, v10, c20_vlcc, v20, m_vlcc, 1.0, VULCAN_YMIN)
        vulcan_decomps[sec]["2010_2020_rho10"] = exact_decomp_and_strata(c10_vlcc, v10, c20_vlcc, v20, m_vlcc, 10.0, VULCAN_YMIN)
        npz_arrays[f"blk100_vulcan_{sec}"] = block_100km_matrix(c10_vlcc, v10, c20_vlcc, v20, m_vlcc, 1.0, VULCAN_YMIN)
        state_48[f"vulcan_{sec}_rho1"] = state_48_matrix(c10_vlcc, v10, c20_vlcc, v20, sm_vlcc, 1.0, VULCAN_YMIN)
        state_48[f"vulcan_{sec}_rho10"] = state_48_matrix(c10_vlcc, v10, c20_vlcc, v20, sm_vlcc, 10.0, VULCAN_YMIN)

    meta["vulcan_suff"] = vulcan_suff
    meta["vulcan_ymin0_suff"] = vulcan_ymin0_suff
    meta["vulcan_worldpop_suff"] = vulcan_wp_suff
    meta["vulcan_area_norm_check"] = {
        "area_km2_min_conus": round(float(area_vlcc[m_vlcc].min()), 5),
        "area_km2_max_conus": round(float(area_vlcc[m_vlcc].max()), 5),
        "sectors": vulcan_area_norm,
    }
    meta["vulcan_decomps"] = vulcan_decomps
    meta["state_48_data"] = state_48
    meta["exact_fullraster_estimators"] = exact_est
    meta["estimator_endpoints"] = est_endpoints

    # ------------------------------------------------------------------
    # 5. Provenance SHA-256 Digests (from all pipeline manifests & rasters)
    # ------------------------------------------------------------------
    print("=== [5/6] Recording full SHA-256 provenance digests ===", flush=True)
    prov = {}
    for label, p in [
        ("ghsl_manifest", ghsl_dir / "ghsl_manifest.json"),
        ("census_manifest", census_dir / "census_manifest.json"),
        ("nlcd_manifest", nlcd_dir / "nlcd_manifest.json"),
        ("vulcan_manifest", vulcan_dir / "vulcan_manifest.json"),
        ("worldpop_manifest", wp_dir / "worldpop_manifest.json"),
        ("yang_manifest", yang_dir / "yang_manifest.json"),
        ("census_2010_moll", census_dir / "census_2010_pop_moll1km.npy"),
        ("census_2020_moll", census_dir / "census_2020_pop_moll1km.npy"),
        ("census_2010_vlcc", census_dir / "census_2010_pop_vlcc1km.npy"),
        ("census_2020_vlcc", census_dir / "census_2020_pop_vlcc1km.npy"),
        ("census_2010_alb", census_dir / "census_2010_pop_albers1km.npy"),
        ("census_2020_alb", census_dir / "census_2020_pop_albers1km.npy"),
    ]:
        if p.exists():
            prov[label] = gu.sha256_file(p)
    if (yang_dir / "yang_manifest.json").exists():
        ym = json.loads((yang_dir / "yang_manifest.json").read_text())
        prov["yang_2020_pop_tif"] = ym["yang_rasters"]["pop"]["tif_sha256"]
        prov["yang_2020_mass_tif"] = ym["yang_rasters"]["total_mass"]["tif_sha256"]
    if (vulcan_dir / "vulcan_manifest.json").exists():
        vm = json.loads((vulcan_dir / "vulcan_manifest.json").read_text())
        meta["vulcan_official_2022_mtc"] = {
            sec: {"computed": round(vm["annual_mtc"][sec]["2022"], 4), "official": vm["official_2022_ref_mtc"][sec]}
            for sec in VULCAN_SECTORS
        }
    if (census_dir / "census_manifest.json").exists():
        cm = json.loads((census_dir / "census_manifest.json").read_text())
        meta["census_totals"] = {
            "2010_pop": cm["years"]["2010"].get("dbf_pop_total", c10_pop_raster_sum),
            "2020_pop": cm["years"]["2020"].get("dbf_pop_total", c20_pop_raster_sum),
            "conus_cells": {k: v["conus_cells"] for k, v in cm["masks"].items()},
        }
    meta["provenance_sha256"] = prov

    # ------------------------------------------------------------------
    # 6. Write final artifacts for verify.py
    # ------------------------------------------------------------------
    print("=== [6/6] Writing compact sufficient-statistics artifacts ===", flush=True)
    json_path = out_dir / "pc6120_sufficient_stats.json"
    npz_path = out_dir / "pc6120_sufficient_stats.npz"
    json_path.write_text(json.dumps(meta, indent=2))
    np.savez_compressed(npz_path, **npz_arrays)
    print(f"  Wrote {json_path} ({json_path.stat().st_size/1e3:.1f} KB, sha256={gu.sha256_file(json_path)[:16]}...)")
    print(f"  Wrote {npz_path} ({npz_path.stat().st_size/1e3:.1f} KB, sha256={gu.sha256_file(npz_path)[:16]}...)")
    print(f"=== Aggregation complete in {time.time()-t_start:.1f}s ===")


if __name__ == "__main__":
    main()
