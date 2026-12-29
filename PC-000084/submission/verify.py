#!/usr/bin/env python3
"""
Offline verification script for Physics Commons PC-000084 (PC-84), Revision 1:
Audit and like-for-like universal-IMF forward-model analysis of
Steinhardt, Meyerhoff & Luening (2026, arXiv:2603.23594).

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network calls.
Local data files (resolved relative to this script):
  - hr24_458_clusters.csv : 458 Hunt & Reffert (2024, A&A 686, A42; VizieR
    J/A+A/686/A42, DOI:10.26093/cds/vizier.36860042) clusters passing Table 2
    catalog-level cuts.
  - hr24_priority_ages.csv : priority-order literature ages (Bossini+19 >
    Dias+21 > Cantat-Gaudin+20 > Hunt & Reffert 2024) for the same 458 clusters
    compiled verbatim from VizieR J/A+A/623/A108, J/MNRAS/504/356, J/A+A/640/A1,
    and J/A+A/686/A42.
"""

import csv
import time
from pathlib import Path
import numpy as np
from scipy.interpolate import BSpline
from scipy.optimize import brentq, minimize_scalar
from scipy.stats import pearsonr, rankdata, spearmanr

HERE = Path(__file__).resolve().parent
CSV_PATH = HERE / "hr24_458_clusters.csv"
PRIO_AGE_PATH = HERE / "hr24_priority_ages.csv"

G_MYR = 4.498502e-3  # pc^3 Msun^-1 Myr^-2


# ---------------------------------------------------------------------------
# Published reference IMFs (dN/dm)
# ---------------------------------------------------------------------------

def chabrier05_single(m):
    """Chabrier (2005, astro-ph/0409465) Eq. (1) single-star IMF in dN/dm."""
    m = np.asarray(m, dtype=float)
    x = np.log10(m)
    xc = np.log10(0.20)
    y_lo = np.exp(-0.5 * ((x - xc) / 0.55) ** 2) / (m * np.log(10.0))
    y_at_1 = np.exp(-0.5 * ((0.0 - xc) / 0.55) ** 2) / np.log(10.0)
    return np.where(m <= 1.0, y_lo, y_at_1 * m ** (-2.35))


def chabrier05_system(m):
    """Chabrier (2005, astro-ph/0409465) Eq. (2) system IMF (m_c=0.25, sig=0.55)."""
    m = np.asarray(m, dtype=float)
    x = np.log10(m)
    xc = np.log10(0.25)
    y_lo = np.exp(-0.5 * ((x - xc) / 0.55) ** 2) / (m * np.log(10.0))
    y_at_1 = np.exp(-0.5 * ((0.0 - xc) / 0.55) ** 2) / np.log(10.0)
    return np.where(m <= 1.0, y_lo, y_at_1 * m ** (-2.35))


def maschberger13_l3(m):
    """Maschberger (2013, arXiv:1212.0939) canonical L3 IMF (mu=0.2, alpha=2.3, beta=1.4)."""
    u = np.asarray(m, dtype=float) / 0.20
    return (u ** (-2.3)) * (1.0 + u ** (-1.3)) ** (-1.4)


def kroupa01(m):
    """Kroupa (2001, astro-ph/0009005) Eq. (2) IMF in dN/dm."""
    m = np.asarray(m, dtype=float)
    return np.where(
        m < 0.08,
        (m / 0.08) ** (-0.3) * (0.08 / 0.50) ** (-1.3),
        np.where(m <= 0.50, (m / 0.50) ** (-1.3), (m / 0.50) ** (-2.3)),
    )


# ---------------------------------------------------------------------------
# Published stellar evolution & cluster dynamical evolution formulas
# ---------------------------------------------------------------------------

def t_ms_hurley00_myr(m):
    """Hurley, Pols & Tout (2000, astro-ph/0001295) Eq. (4) Z=0.02 t_BGB [Myr]."""
    a1, a2, a3, a4, a5 = 1.593890e3, 2.706708e3, 1.466143e2, 4.141960e-2, 3.426349e-1
    return (a1 + a2 * m**4 + a3 * m**5.5 + m**7) / (a4 * m**2 + a5 * m**7)


def m_to_hurley00(t_myr):
    """Main-sequence turnoff mass m_TO(t_Myr) from Hurley, Pols & Tout (2000)."""
    if t_myr <= t_ms_hurley00_myr(100.0):
        return 100.0
    if t_myr >= t_ms_hurley00_myr(0.5):
        return 0.5
    return brentq(lambda m: t_ms_hurley00_myr(m) - t_myr, 0.5, 100.0)


def q_se_lamers05(t_myr):
    """Lamers et al. (2005, astro-ph/0505558) Eq. (2) Table 1 (Z=0.02) q_se(t)."""
    logt = np.log10(t_myr * 1e6)
    if logt <= 7.097:  # 12.5 Myr
        return 0.0
    return min(10.0 ** ((logt - 7.00) ** 0.255 - 1.805), 0.45)


def t_rh_spitzer(m_cl, r_h, mbar=0.50):
    """Spitzer (1987) half-mass relaxation time [Myr] as used in Lamers et al. (2013)."""
    n_star = max(m_cl / mbar, 20.0)
    return 0.138 * np.sqrt(m_cl) * (r_h**1.5) / (np.sqrt(G_MYR) * mbar * np.log(0.11 * n_star))


def t_depl_lamers13(t_rh_i, rh_rJ_i):
    """Lamers, Baumgardt & Gieles (2013, arXiv:1305.2652) Eq. (7) depletion onset [Myr]."""
    return 10.0 ** (-0.210 + 0.873 * np.log10(t_rh_i) - 1.084 * np.log10(rh_rJ_i))


def invert_gieles10_rhi(rh_now, m_i, t_myr, mbar=0.50):
    """
    Invert Lamers et al. (2013) Eq. (10) (Gieles et al. 2010):
      r_h(t) = r_h,i * [(t/t*)^(2*delta) + (chi * t / t_rh,i)^(4/3)]^(1/2)
    with delta=0.07, t*=2 Myr, chi=3*(t/t*)^(-0.3).
    Because t_rh,i propto r_h,i^(3/2), the second term inside r_h(t)^2 is
    independent of r_h,i, yielding a closed-form inversion (floored at
    r_h,i = 0.10 pc when isolated expansion exceeds present tidally truncated r_h).
    """
    t_eff = max(t_myr, 2.0)
    term1 = (t_eff / 2.0) ** (2.0 * 0.07)
    chi = 3.0 * (t_eff / 2.0) ** (-0.3)
    n_i = max(m_i / mbar, 20.0)
    c_trh = 0.138 * np.sqrt(m_i) / (np.sqrt(G_MYR) * mbar * np.log(0.11 * n_i))
    c_exp = (chi * t_eff / c_trh) ** (4.0 / 3.0)
    val = (rh_now**2 - c_exp) / term1
    if val <= 0.01:
        return 0.10
    return float(min(np.sqrt(val), rh_now))


def lamers13_delta(m, a1, m_depl, flat_above=True):
    """
    Lamers, Baumgardt & Gieles (2013, arXiv:1305.2652) Eq. (6):
      Delta(mu, m) = a0 + a1*l + a2*l^2, l = log10(m / m_depl),
      a2 = 0.356*a1 + 0.019*a1^2 > 0 (concave up).
    """
    l = np.log10(m / m_depl)
    a2 = 0.356 * a1 + 0.019 * a1**2
    d = a1 * l + a2 * l**2
    if flat_above:
        d = np.where(m > m_depl, 0.0, d)
    return d


def solve_a1_lamers13(lum_ratio, m_depl, m_max_t, imf_fn):
    """
    Solve Lamers, Baumgardt & Gieles (2013) Eq. (4) luminous-mass conservation
    for a1 given remaining dynamical luminous-mass fraction since t_depl.
    """
    if lum_ratio >= 0.995 or m_max_t <= 0.15:
        return 0.0
    lum_ratio = max(lum_ratio, 0.10)
    ms = np.logspace(np.log10(0.10), np.log10(max(m_max_t, 0.30)), 400)
    base = np.trapezoid(ms * imf_fn(ms), ms)
    l = np.log10(ms / m_depl)

    def resid(a1):
        a2 = 0.356 * a1 + 0.019 * a1**2
        d = np.where(ms < m_depl, a1 * l + a2 * l**2, 0.0)
        return np.trapezoid(ms * imf_fn(ms) * (10.0**d), ms) / base - lum_ratio

    if resid(0.0) <= 0.0:
        return 0.0
    if resid(8.0) >= 0.0:
        return 8.0
    return brentq(resid, 0.0, 8.0)


def reconstruct_initial_and_depletion(c, diss_mode, rhi_mode, age_key="logA", use_find=False):
    """
    Reconstruct initial (M_i, r_h,i, r_J,i, t_rh,i) from present-day Hunt &
    Reffert (2024) cluster parameters under a stated dissolution law and initial
    half-mass radius model, using corrected Galactocentric R_Gal = sqrt(X^2+Y^2).

    Returns dict with M_i, r_h_i, r_J_i, t_rh_i, t_depl, m_depl, lum_rat.
    """
    age = 10.0 ** (c[age_key] - 6.0)
    m_now = c["M_use"]
    rh_now = (4.0 / 3.0) * c["r50"]
    rJ_now = c["rJ"]
    R_gal = c["R_gal"]
    qse = q_se_lamers05(age)
    muse = 1.0 - qse

    if diss_mode == "none":
        return {
            "M_i": m_now / muse,
            "r_h_i": rh_now,
            "r_J_i": rJ_now,
            "t_rh_i": t_rh_spitzer(m_now / muse, rh_now),
            "t_depl": np.inf,
            "m_depl": 1.50,
            "lum_rat": 1.0,
        }
    elif diss_mode == "se_only":
        m_i = m_now / muse
        t0, gam = np.inf, 0.65
    elif diss_mode == "w5":
        t0, gam = 13.3 * (0.50 ** (-0.65)) * (R_gal / 8.5), 0.65
    elif diss_mode == "w7":
        t0, gam = 3.5 * (0.50 ** (-0.80)) * (R_gal / 8.5), 0.80
    elif diss_mode == "disk":
        t0, gam = 3.3 * (R_gal / 8.5), 0.62
    else:
        raise ValueError(diss_mode)

    if diss_mode != "se_only":
        if not use_find:
            m_i = ((m_now**gam + gam * age / t0) ** (1.0 / gam)) / muse
        else:
            def eq_mi(mi):
                find = max(0.25 * np.log10(max(t0 * (mi**gam) / 1e3, 1.0)), 0.0)
                rem = max(1.0 - (1.0 + find) * qse, 0.2)
                return (mi * rem) ** gam - gam * age / t0 - m_now**gam
            m_i = brentq(eq_mi, m_now, 1e7)

    rJ_i = rJ_now * (m_i / m_now) ** (1.0 / 3.0) if (np.isfinite(rJ_now) and rJ_now > 0) else np.nan

    if rhi_mode == "present":
        rh_i = rh_now
        rh_rJ_i = min(rh_now / rJ_now, 1.0) if (np.isfinite(rJ_now) and rJ_now > 0) else 0.25
        t_rh_i = t_rh_spitzer(m_now, rh_now)
    elif rhi_mode == "const_rh":
        rh_i = rh_now
        rh_rJ_i = min(rh_i / rJ_i, 1.0) if (np.isfinite(rJ_i) and rJ_i > 0) else 0.25
        t_rh_i = t_rh_spitzer(m_i, rh_i)
    elif rhi_mode == "fill":
        rh_rJ_i = 0.116 if diss_mode == "w7" else 0.187
        rh_i = rh_rJ_i * rJ_i if (np.isfinite(rJ_i) and rJ_i > 0) else rh_now
        t_rh_i = t_rh_spitzer(m_i, rh_i)
    elif rhi_mode == "compact_1pc":
        rh_i = 1.0
        fill_lim = 0.116 if diss_mode == "w7" else 0.187
        rh_rJ_i = min(rh_i / rJ_i, fill_lim) if (np.isfinite(rJ_i) and rJ_i > 0) else 0.08
        t_rh_i = t_rh_spitzer(m_i, rh_i)
    elif rhi_mode == "mk12":
        # Marks & Kroupa (2012, arXiv:1205.1508) Eq. (7): r_h,i = 0.10 * M_i^0.13 pc
        rh_i = 0.10 * (m_i**0.13)
        fill_lim = 0.116 if diss_mode == "w7" else 0.187
        rh_rJ_i = min(rh_i / rJ_i, fill_lim) if (np.isfinite(rJ_i) and rJ_i > 0) else 0.05
        t_rh_i = t_rh_spitzer(m_i, rh_i)
    elif rhi_mode == "gieles10":
        rh_i = invert_gieles10_rhi(rh_now, m_i, age)
        rh_rJ_i = min(rh_i / rJ_i, 1.0) if (np.isfinite(rJ_i) and rJ_i > 0) else 0.10
        t_rh_i = t_rh_spitzer(m_i, rh_i)
    else:
        raise ValueError(rhi_mode)

    t_dep = t_depl_lamers13(t_rh_i, rh_rJ_i)
    m_dep = (1.14**5 + (0.60 * m_to_hurley00(t_dep)) ** 5) ** 0.2
    dt_dep = max(age - t_dep, 0.0)
    if diss_mode == "se_only" or dt_dep <= 0.0:
        lum_rat = 1.0
    else:
        lum_rat = (1.0 + gam * dt_dep / (t0 * (m_now**gam))) ** (-1.0 / gam)
    return {
        "M_i": m_i,
        "r_h_i": rh_i,
        "r_J_i": rJ_i,
        "t_rh_i": t_rh_i,
        "t_depl": t_dep,
        "m_depl": m_dep,
        "lum_rat": lum_rat,
    }


# ---------------------------------------------------------------------------
# Globally optimal broken power-law fitter & additive penalized GAMs
# ---------------------------------------------------------------------------

def fit_bpl(m_arr, dndm, rel_err=None, fast_cut_filter=False):
    """
    Continuous two-segment broken power-law fit in log10(dN/dm) vs log10(m):
      y(x) = c - alpha_1*(x - x_b) [x <= x_b],  c - alpha_2*(x - x_b) [x > x_b].
    Uses closed-form weighted linear least squares at each candidate x_b (via O(1)
    prefix-sum moments for sorted x) plus bounded 1D refinement and
    Gauss-Newton covariance for sigma(m_b).
    """
    x = np.log10(m_arr)
    y = np.log10(dndm)
    if rel_err is None:
        w = np.ones_like(x)
    else:
        w = 1.0 / np.maximum(rel_err / np.log(10.0), 1e-4) ** 2
    n = len(x)
    if n < 7:
        return np.nan, np.nan, np.nan, np.nan, 0, 0

    # Precompute prefix sums for O(1) closed-form WLS evaluation at any candidate x_b
    wx = w * x
    wx2 = wx * x
    wy = w * y
    wxy = wx * y
    pw = np.empty(n + 1); pw[0] = 0.0; np.cumsum(w, out=pw[1:])
    px = np.empty(n + 1); px[0] = 0.0; np.cumsum(wx, out=px[1:])
    px2 = np.empty(n + 1); px2[0] = 0.0; np.cumsum(wx2, out=px2[1:])
    py = np.empty(n + 1); py[0] = 0.0; np.cumsum(wy, out=py[1:])
    pxy = np.empty(n + 1); pxy[0] = 0.0; np.cumsum(wxy, out=pxy[1:])
    sw = float(pw[n])
    sx = float(px[n])
    sx2 = float(px2[n])
    sy = float(py[n])
    sxy = float(pxy[n])
    sy2 = float(np.dot(wy, y))
    x_list = x.tolist()
    pw_l, px_l, px2_l, py_l, pxy_l = pw.tolist(), px.tolist(), px2.tolist(), py.tolist(), pxy.tolist()

    def eval_xb(xb):
        # Count k = number of x <= xb (x is strictly increasing)
        k = 0
        while k < n and x_list[k] <= xb:
            k += 1
        wl = pw_l[k]; xl = px_l[k]; x2l = px2_l[k]; yl = py_l[k]; xyl = pxy_l[k]
        wr = sw - wl; xr = sx - xl; x2r = sx2 - x2l; yr = sy - yl; xyr = sxy - xyl
        s1 = wl * xb - xl
        s2 = wr * xb - xr
        s11 = wl * xb * xb - 2.0 * xl * xb + x2l
        s22 = wr * xb * xb - 2.0 * xr * xb + x2r
        s1y = yl * xb - xyl
        s2y = yr * xb - xyr
        det = sw * s11 * s22 - s1 * s1 * s22 - s2 * s2 * s11
        if det <= 1e-18 or s11 <= 1e-18 or s22 <= 1e-18:
            return 1e300, 0.0, 0.0, 0.0
        c_s = (sy * s11 * s22 - s1y * s1 * s22 - s2y * s2 * s11) / det
        a1_s = (s1y - s1 * c_s) / s11
        a2_s = (s2y - s2 * c_s) / s22
        chi2 = sy2 - c_s * sy - a1_s * s1y - a2_s * s2y
        return chi2, c_s, a1_s, a2_s

    # Vectorized 70-point coarse scan via prefix sums
    grid = np.linspace(x[2] + 1e-4, x[-3] - 1e-4, 70)
    ks = np.searchsorted(x, grid, side="right")
    wl = pw[ks]; xl = px[ks]; x2l = px2[ks]; yl = py[ks]; xyl = pxy[ks]
    wr = sw - wl; xr = sx - xl; x2r = sx2 - x2l; yr = sy - yl; xyr = sxy - xyl
    s1 = wl * grid - xl
    s2 = wr * grid - xr
    s11 = wl * grid * grid - 2.0 * xl * grid + x2l
    s22 = wr * grid * grid - 2.0 * xr * grid + x2r
    s1y = yl * grid - xyl
    s2y = yr * grid - xyr
    det = sw * s11 * s22 - s1 * s1 * s22 - s2 * s2 * s11
    valid = (det > 1e-18) & (s11 > 1e-18) & (s22 > 1e-18)
    safe_det = np.where(valid, det, 1.0)
    c_v = (sy * s11 * s22 - s1y * s1 * s22 - s2y * s2 * s11) / safe_det
    a1_v = np.where(valid, (s1y - s1 * c_v) / np.where(valid, s11, 1.0), 0.0)
    a2_v = np.where(valid, (s2y - s2 * c_v) / np.where(valid, s22, 1.0), 0.0)
    vals = np.where(valid, sy2 - c_v * sy - a1_v * s1y - a2_v * s2y, np.inf)
    ib = int(np.argmin(vals))
    res = minimize_scalar(
        lambda xb: eval_xb(xb)[0],
        bounds=(float(grid[max(0, ib - 1)]), float(grid[min(len(grid) - 1, ib + 1)])),
        method="bounded",
    )
    xb = float(res.x)
    _, c, a1, a2 = eval_xb(xb)

    n_lo = int(np.sum(x < xb))
    n_hi = int(np.sum(x > xb))
    mb = 10.0**xb
    if fast_cut_filter and not (
        n_lo >= 3 and n_hi >= 3 and (-2.85 < -a2 < -1.9) and (-1.7 < -a1 < 1.0)
    ):
        return mb, a1, a2, np.nan, n_lo, n_hi

    def pred_fn(p):
        return np.where(x <= p[0], p[1] - p[2] * (x - p[0]), p[1] - p[3] * (x - p[0]))

    p0 = np.array([xb, c, a1, a2])
    J = np.zeros((n, 4))
    eps = 1e-4
    for j in range(4):
        dp = np.zeros(4)
        dp[j] = eps
        J[:, j] = (pred_fn(p0 + dp) - pred_fn(p0 - dp)) / (2.0 * eps)
    H = (J.T * w) @ J
    try:
        cov = np.linalg.inv(H)
        sig_xb = np.sqrt(max(cov[0, 0], 0.0))
    except np.linalg.LinAlgError:
        sig_xb = 9.9
    sig_mb = mb * np.log(10.0) * sig_xb
    return mb, a1, a2, sig_mb, n_lo, n_hi


def _bspline_basis(x, nk):
    lo, hi = np.min(x), np.max(x)
    xn = (x - lo) / (hi - lo + 1e-12)
    interior = np.linspace(0.0, 1.0, nk + 2)[1:-1]
    knots = np.concatenate([[0, 0, 0, 0], interior, [1, 1, 1, 1]])
    n_b = len(knots) - 4
    B = np.column_stack(
        [BSpline.basis_element(knots[i : i + 5], extrapolate=True)(xn) for i in range(n_b)]
    )
    B = B - B.mean(axis=0, keepdims=True)
    D2 = np.diff(np.eye(n_b), n=2, axis=0)
    return B, D2.T @ D2


def fit_gam_2d(x1, x2, y, n_knots=6, separate_lam=False):
    """
    Additive penalized cubic B-spline GAM: y = beta0 + f1(x1) + f2(x2) + eps
    with smoothing penalty chosen by GCV. Returns y_corr = y - f2(x2).
    """
    B1, P1 = _bspline_basis(x1, n_knots)
    B2, P2 = _bspline_basis(x2, n_knots)
    n = len(y)
    X = np.column_stack([np.ones(n), B1, B2])
    k1 = B1.shape[1]
    XTX = X.T @ X
    XTy = X.T @ y
    best_gcv = np.inf
    best_coef = None
    if not separate_lam:
        grid = [(lam, lam) for lam in np.logspace(-3, 3, 21)]
    else:
        lams = np.logspace(-3, 3, 13)
        grid = [(l1, l2) for l1 in lams for l2 in lams]
    for l1, l2 in grid:
        P = np.zeros((X.shape[1], X.shape[1]))
        P[1 : 1 + k1, 1 : 1 + k1] = l1 * P1
        P[1 + k1 :, 1 + k1 :] = l2 * P2
        H_inv = np.linalg.pinv(XTX + P)
        coef = H_inv @ XTy
        yhat = X @ coef
        trH = float(np.sum(H_inv * XTX))
        gcv = np.mean((y - yhat) ** 2) / max(1.0 - trH / n, 1e-3) ** 2
        if gcv < best_gcv:
            best_gcv = gcv
            best_coef = coef
    return y - (B2 @ best_coef[1 + k1 :])


def partial_spearman(x, y, z):
    """Non-parametric partial Spearman correlation of (x, y) controlling for z."""
    rx, ry, rz = rankdata(x), rankdata(y), rankdata(z)

    def resid(u, v):
        b = np.cov(u, v)[0, 1] / np.var(v)
        return u - b * (v - np.mean(v))

    return pearsonr(resid(rx, rz), resid(ry, rz))


# ---------------------------------------------------------------------------
# Load Hunt & Reffert (2024) 458-cluster dataset + priority-order ages
# ---------------------------------------------------------------------------

def load_hr24_clusters():
    prio_map = {}
    with open(PRIO_AGE_PATH, "r", newline="") as f:
        for r in csv.DictReader(f):
            prio_map[int(r["ID"])] = r

    clusters = []
    with open(CSV_PATH, "r", newline="") as f:
        for r in csv.DictReader(f):
            cid = int(r["ID"])
            pr = prio_map[cid]
            logA = float(r["logAge50"])
            logA_prio = float(pr["logAge_prio"])
            age_myr = 10.0 ** (logA - 6.0)
            dist = float(r["dist50"])
            av = float(r["AV50"])
            m_j = float(r["MassJ"]) if r["MassJ"] else np.nan
            m_tot = float(r["MassTot"]) if r["MassTot"] else np.nan
            m_use = m_j if (np.isfinite(m_j) and m_j > 0) else m_tot
            r50j = float(r["r50Jpc"]) if r["r50Jpc"] else np.nan
            r50 = r50j if (np.isfinite(r50j) and r50j > 0) else float(r["r50pc"])
            rJ = float(r["rJpc"]) if r["rJpc"] else np.nan
            rh_3d = (4.0 / 3.0) * r50
            X_pc = float(r["X"])
            Y_pc = float(r["Y"])
            # Verified Galactocentric coordinates (Sun at X = -8122 pc, Y = 0)
            R_gal = float(np.sqrt(X_pc**2 + Y_pc**2) / 1000.0)
            R_gal_old_bug = float(np.sqrt((8200.0 - X_pc) ** 2 + Y_pc**2) / 1000.0)

            m_min = float(r["m_min"])
            m_max = float(r["m_max"])
            edges = np.logspace(np.log10(m_min), np.log10(m_max), 17)
            mc_all = np.sqrt(edges[:-1] * edges[1:])
            dm_all = np.diff(edges)
            cnts_all = np.array([int(x) for x in r["bin16_counts"].split(";")], dtype=float)
            gmed_all = np.array(
                [float(x) if x else np.nan for x in r["bin16_Gmed"].split(";")], dtype=float
            )
            ok = cnts_all >= 3

            clusters.append(
                {
                    "ID": cid,
                    "Name": r["Name"],
                    "Type": r["Type"],
                    "logA": logA,
                    "logA_prio": logA_prio,
                    "prio_source": pr["prio_source"],
                    "logA_b19": float(pr["logAge_Bossini19"]) if pr["logAge_Bossini19"] else np.nan,
                    "logA_d21": float(pr["logAge_Dias21"]) if pr["logAge_Dias21"] else np.nan,
                    "logA_cg20": float(pr["logAge_CG20"]) if pr["logAge_CG20"] else np.nan,
                    "age_myr": age_myr,
                    "dist": dist,
                    "av": av,
                    "X": X_pc,
                    "Y": Y_pc,
                    "R_gal": R_gal,
                    "R_gal_old_bug": R_gal_old_bug,
                    "MassJ": m_j,
                    "MassTot": m_tot,
                    "M_use": m_use,
                    "r50": r50,
                    "rh_3d": rh_3d,
                    "rJ": rJ,
                    "t_rh_now": t_rh_spitzer(m_use, rh_3d),
                    "N_mem": int(r["N_mem"]),
                    "m_min": m_min,
                    "m_p05": float(r["m_p05"]),
                    "m_med": float(r["m_med"]),
                    "m_max": m_max,
                    "m_G162": float(r["m_G162"]) if r["m_G162"] else np.nan,
                    "m_G180": float(r["m_G180"]) if r["m_G180"] else np.nan,
                    "mc": mc_all[ok],
                    "dm": dm_all[ok],
                    "obs_cnts": cnts_all[ok],
                    "gmed": gmed_all[ok],
                    "mc_all": mc_all,
                    "gmed_all": gmed_all,
                }
            )
    return clusters


def main():
    t_start = time.time()
    print("=" * 84)
    print("VERIFICATION SUITE — PC-000084 Revision 1 (Audit of arXiv:2603.23594)")
    print("=" * 84)

    # =========================================================================
    # PART 1: ALGEBRAIC CLOSURE OF LOG-NORMAL & BREAK-MASS INVARIANCE CONDITIONS
    # =========================================================================
    print("\n[PART 1] Algebraic Closure of Log-Normal & Break-Mass Invariance Conditions")
    m_grid = np.logspace(np.log10(0.05), np.log10(1.0), 500)
    x_grid = np.log10(m_grid)
    mc0, sig0 = 0.20, 0.55
    ln_base = np.exp(-0.5 * ((x_grid - np.log10(mc0)) / sig0) ** 2)
    max_rel_err = 0.0
    for gam in [0.3, 0.6, 1.0, 1.4]:
        lhs = ln_base * (m_grid**gam)
        mc_new = mc0 * 10.0 ** (gam * sig0**2 * np.log(10.0))
        rhs = np.exp(-0.5 * ((x_grid - np.log10(mc_new)) / sig0) ** 2)
        ratio = lhs / rhs
        rel_err = np.max(np.abs(ratio / np.mean(ratio) - 1.0))
        max_rel_err = max(max_rel_err, rel_err)
        print(f"  Log-normal * m^{gam:.1f}: shifted m_c' = {mc_new:.4f} Msun (max rel err = {rel_err:.2e})")
    assert max_rel_err < 1e-14

    slope_chab_1 = np.log10(0.20) / (0.55**2 * np.log(10.0))
    print(f"  Chabrier (2005) d(log10 dN/dlog10 m)/d(log10 m) at 1 Msun = {slope_chab_1:.4f} (stitched to -1.35)")

    edges = np.logspace(np.log10(0.15), np.log10(5.0), 19)
    mc_b = np.sqrt(edges[:-1] * edges[1:])
    dm_b = np.diff(edges)
    print("\n  Pure power-law depletion m^gamma on fixed [0.15, 5.0] Msun (18 log bins):")
    for name, fn in [
        ("Chabrier05_single", chabrier05_single),
        ("Maschberger13_L3", maschberger13_l3),
        ("Kroupa01", kroupa01),
    ]:
        mbs_u, mbs_p, a2s_u = [], [], []
        for gam in [0.0, 0.3, 0.6, 1.0, 1.4]:
            dndm = fn(mc_b) * (mc_b**gam)
            cnts = dndm * dm_b
            cnts = cnts * (1000.0 / np.sum(cnts))
            mb_u, _, a2_u, _, _, _ = fit_bpl(mc_b, dndm, rel_err=None)
            mb_p, _, _, _, _, _ = fit_bpl(mc_b, dndm, rel_err=1.0 / np.sqrt(cnts))
            mbs_u.append(mb_u)
            mbs_p.append(mb_p)
            a2s_u.append(-a2_u)
        drift_u = (mbs_u[-1] / mbs_u[0] - 1.0) * 100.0
        drift_p = (mbs_p[-1] / mbs_p[0] - 1.0) * 100.0
        print(
            f"    {name:18s}: UNW mb=[{', '.join(f'{v:.3f}' for v in mbs_u)}] "
            f"(drift {drift_u:+.2f}%, -a2: {a2s_u[0]:+.2f} -> {a2s_u[-1]:+.2f}) | "
            f"POISSON mb=[{', '.join(f'{v:.3f}' for v in mbs_p)}] (drift {drift_p:+.1f}%)"
        )
        assert abs(drift_u) < 1e-3
        if name != "Kroupa01":
            assert drift_p > 20.0

    # =========================================================================
    # PART 2: AUDIT OF 2603.23594 FIG. 2 (Fig6_1216.png) VS LAMERS+13
    # =========================================================================
    print("\n[PART 2] Lamers, Baumgardt & Gieles (2013) Table 1 & Eqs. (6)-(9) vs Fig. 2 (Fig6_1216.png)")
    lamers13_table1_log_mdepl = np.array([
        0.05, 0.10, 0.10, 0.08, 0.13, 0.08, 0.08, 0.08, 0.15, 0.17,
        0.08, 0.12, 0.18, 0.21, 0.31, 0.04, 0.08, 0.09, 0.14, 0.18,
        0.12, 0.16, 0.18, 0.22, 0.25, 0.15, 0.13, 0.11, 0.11, 0.14,
        0.11, 0.08, 0.08, 0.10, 0.07, 0.06, 0.05, 0.05, 0.04, 0.04,
        0.12, 0.07, 0.10,
    ])
    mdepl_tab = 10.0**lamers13_table1_log_mdepl
    print(
        f"  Lamers+13 Table 1 (N={len(mdepl_tab)} N-body models): "
        f"m_depl in [{mdepl_tab.min():.2f}, {mdepl_tab.max():.2f}] Msun, median = {np.median(mdepl_tab):.2f} Msun"
    )
    assert len(mdepl_tab) == 43 and mdepl_tab.min() > 1.09

    # Dash-free solid-curve pixels extracted directly from arXiv:2603.23594 Fig6_1216.png (top-left panel, mu=0.3 - mu=1.0)
    fig6_lo = np.array([
        (0.0611, -1.2756), (0.0704, -1.1983), (0.0824, -1.1067), (0.0951, -1.0239),
        (0.1248, -0.8732), (0.1461, -0.7953), (0.1685, -0.7254), (0.2180, -0.5953),
        (0.2552, -0.5235), (0.2944, -0.4592), (0.3863, -0.3413), (0.4521, -0.2823),
    ])
    fig6_hi = np.array([-0.1899, -0.1718, -0.1720, -0.1763, -0.1768, -0.1755, -0.1758, -0.1790])
    l_f6 = np.log10(fig6_lo[:, 0] / 0.50)
    c2_f6, c1_f6, c0_f6 = np.polyfit(l_f6, fig6_lo[:, 1], 2)
    rms_f6 = np.sqrt(np.mean((fig6_lo[:, 1] - (c0_f6 + c1_f6 * l_f6 + c2_f6 * l_f6**2)) ** 2))
    a2_lamers_expected = 0.356 * c1_f6 + 0.019 * c1_f6**2
    print(
        f"  Fig. 2 (Fig6_1216.png) dash-free solid curve (m<0.46): a0={c0_f6:+.4f}, a1={c1_f6:+.4f}, "
        f"a2={c2_f6:+.4f} (RMS={rms_f6:.4f} dex)"
    )
    print(
        f"  Flat above 0.58 Msun (0.58-9.93 Msun): Delta={np.mean(fig6_hi):+.4f}+/-{np.std(fig6_hi):.4f} dex; "
        f"Lamers+13 Eq. (6) expects a2=+{a2_lamers_expected:.4f} (opposite sign)"
    )
    assert c2_f6 < -0.20 and a2_lamers_expected > 0.30 and rms_f6 < 0.005

    print("\n  Published Lamers+13 hinged quadratic depletion + Hurley+00 m_TO(t) at fixed m_min=0.20 Msun:")
    age_seq = [
        (7.0, 0.0, 1.80), (7.5, 0.0, 1.65), (8.0, 0.3, 1.50), (8.3, 0.5, 1.40),
        (8.5, 0.7, 1.35), (8.8, 1.0, 1.25), (9.0, 1.3, 1.20), (9.3, 1.6, 1.15),
    ]
    for name, fn in [
        ("Chabrier05_single", chabrier05_single),
        ("Maschberger13_L3", maschberger13_l3),
        ("Kroupa01", kroupa01),
    ]:
        mbs_seq, pass_cnt = [], 0
        for logA_s, a1_L, mdep in age_seq:
            mTO = m_to_hurley00(10.0 ** (logA_s - 6.0))
            ed = np.logspace(np.log10(0.20), np.log10(mTO), 17)
            mc = np.sqrt(ed[:-1] * ed[1:])
            dm = np.diff(ed)
            dndm = fn(mc) * (10.0 ** lamers13_delta(mc, a1_L, m_depl=mdep, flat_above=True))
            cnts = dndm * dm * (1000.0 / np.sum(dndm * dm))
            mb, a1_f, a2_f, _, _, _ = fit_bpl(mc, dndm, rel_err=1.0 / np.sqrt(cnts))
            if (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0):
                pass_cnt += 1
            mbs_seq.append(mb)
        print(
            f"    {name:18s}: Poisson mb(logAge 7.0..9.3) = [{', '.join(f'{v:.3f}' for v in mbs_seq)}] Msun "
            f"(pass slope cuts: {pass_cnt}/8)"
        )
        if name == "Chabrier05_single":
            assert pass_cnt == 8 and mbs_seq[6] / mbs_seq[1] > 1.55

    # =========================================================================
    # PART 3: HR24 CATALOG AUDIT, INITIAL-CONDITION RECONSTRUCTION & SHOWCASE
    # =========================================================================
    clusters = load_hr24_clusters()
    assert len(clusters) == 458
    print(f"\n[PART 3] Hunt & Reffert (2024) Catalog Audit & Initial-Condition Reconstruction (N={len(clusters)}, "
          f"{sum(c['N_mem'] for c in clusters)} stars)")

    logA = np.array([c["logA"] for c in clusters])
    logA_prio = np.array([c["logA_prio"] for c in clusters])
    age_myr = np.array([c["age_myr"] for c in clusters])
    dist = np.array([c["dist"] for c in clusters])
    av = np.array([c["av"] for c in clusters])
    R_gal = np.array([c["R_gal"] for c in clusters])
    R_gal_bug = np.array([c["R_gal_old_bug"] for c in clusters])
    m_min = np.array([c["m_min"] for c in clusters])
    m_p05 = np.array([c["m_p05"] for c in clusters])
    m_G162 = np.array([c["m_G162"] for c in clusters])
    m_G180 = np.array([c["m_G180"] for c in clusters])

    type_cnt = {}
    for c in clusters:
        type_cnt[c["Type"]] = type_cnt.get(c["Type"], 0) + 1
    assert type_cnt.get("o", 0) == 421 and type_cnt.get("m", 0) == 37
    print(f"  Cluster Type breakdown (Table 2 'o'/'m'): {type_cnt}")
    src_cnt = {}
    for c in clusters:
        src_cnt[c["prio_source"]] = src_cnt.get(c["prio_source"], 0) + 1
    print(f"  Priority-age crossmatch breakdown: {src_cnt}")
    r_da = spearmanr(logA, dist)
    r_da_pr = spearmanr(logA_prio, dist)
    print(f"  Intrinsic Spearman(logAge50, dist50)   = {r_da.statistic:+.3f} (p = {r_da.pvalue:.2e})")
    print(f"  Intrinsic Spearman(logAge_prio, dist50)= {r_da_pr.statistic:+.3f} (p = {r_da_pr.pvalue:.2e})")
    print(f"  Galactocentric R_Gal (corrected sqrt(X^2+Y^2)): med={np.median(R_gal):.2f} kpc "
          f"[{R_gal.min():.2f}, {R_gal.max():.2f}] (vs previous buggy med={np.median(R_gal_bug):.2f} kpc)")
    print(f"  Clusters with m_min < 0.50 Msun        = {int(np.sum(m_min < 0.50))}/{len(clusters)} "
          f"({100.0 * np.mean(m_min < 0.50):.1f}%)")
    assert r_da.statistic > 0.55 and 8.0 < np.median(R_gal) < 8.6

    # Reconstructed initial-condition sensitivity across dissolution & initial-radius models
    bins = [(6.5, 7.5), (7.5, 8.0), (8.0, 8.5), (8.5, 9.0), (9.0, 9.8)]
    print("\n  3A. Lamers+13 Eq. (7) depletion-onset fractions using RECONSTRUCTED INITIAL (M_i, r_h,i, r_J,i):")
    for label, dm, rm, use_f in [
        ("W0=5 tidal + fill (0.187)", "w5", "fill", False),
        ("W0=5 tidal + fill + f_ind^se", "w5", "fill", True),
        ("W0=5 tidal + compact 1 pc", "w5", "compact_1pc", False),
        ("W0=5 tidal + MK12 (0.10 M^0.13)", "w5", "mk12", False),
        ("W0=5 tidal + Gieles+10 inv", "w5", "gieles10", False),
        ("W0=7 tidal + fill (0.116)", "w7", "fill", False),
        ("W0=7 tidal + compact 1 pc", "w7", "compact_1pc", False),
        ("SE-only + const r_h", "se_only", "const_rh", False),
        ("Lamers05 disk + fill (0.187)", "disk", "fill", False),
        ("Lamers05 disk + compact 1 pc", "disk", "compact_1pc", False),
        ("Lamers05 disk + MK12", "disk", "mk12", False),
        ("Lamers05 disk + Gieles+10 inv", "disk", "gieles10", False),
    ]:
        pars = [reconstruct_initial_and_depletion(c, dm, rm, "logA", use_f) for c in clusters]
        tds = np.array([p["t_depl"] for p in pars])
        mus = np.array([c["M_use"] / p["M_i"] for c, p in zip(clusters, pars)])
        fracs = [100.0 * np.mean(age_myr[(logA >= a) & (logA < b)] > tds[(logA >= a) & (logA < b)]) for a, b in bins]
        med_td = [float(np.median(tds[(logA >= a) & (logA < b)])) for a, b in bins]
        med_mu = [float(np.median(mus[(logA >= a) & (logA < b)])) for a, b in bins]
        fl_s = ""
        if rm == "gieles10":
            n_fl = sum(1 for p in pars if p["r_h_i"] <= 0.1001)
            fl_s = f" (0.10pc floor: {n_fl}/{len(clusters)})"
        print(
            f"    {label:32s} | frac(t>t_dep)=[{' '.join(f'{x:5.1f}%' for x in fracs)}] | "
            f"med t_dep=[{' '.join(f'{x:4.0f}' for x in med_td)}] Myr | med M/Mi=[{' '.join(f'{x:4.2f}' for x in med_mu)}]{fl_s}"
        )

    # Priority-age robustness check on tidal-filling onset fractions (bins up to 10.0 to include NGC 6791 & Berkeley 39)
    bins_pr = [(6.5, 7.5), (7.5, 8.0), (8.0, 8.5), (8.5, 9.0), (9.0, 10.0)]
    age_pr_all = 10.0 ** (logA_prio - 6.0)
    for label, dm, rm in [
        ("W0=5 tidal + fill (PRIO ages)", "w5", "fill"),
        ("W0=7 tidal + fill (PRIO ages)", "w7", "fill"),
    ]:
        pars = [reconstruct_initial_and_depletion(c, dm, rm, "logA_prio", False) for c in clusters]
        tds = np.array([p["t_depl"] for p in pars])
        mus = np.array([c["M_use"] / p["M_i"] for c, p in zip(clusters, pars)])
        fracs = [100.0 * np.mean(age_pr_all[(logA_prio >= a) & (logA_prio < b)] > tds[(logA_prio >= a) & (logA_prio < b)]) for a, b in bins_pr]
        med_td = [float(np.median(tds[(logA_prio >= a) & (logA_prio < b)])) for a, b in bins_pr]
        med_mu = [float(np.median(mus[(logA_prio >= a) & (logA_prio < b)])) for a, b in bins_pr]
        print(
            f"    {label:32s} | frac(t>t_dep)=[{' '.join(f'{x:5.1f}%' for x in fracs)}] | "
            f"med t_dep=[{' '.join(f'{x:4.0f}' for x in med_td)}] Myr | med M/Mi=[{' '.join(f'{x:4.2f}' for x in med_mu)}]"
        )

    print("\n  3B. Depletion onset vs actual post-onset depletion amplitude (reconstructed initial conditions):")
    for label, dm, rm in [
        ("W0=5 tidal + fill_w5 (0.187)", "w5", "fill"),
        ("W0=7 tidal + fill_w7 (0.116)", "w7", "fill"),
        ("Lamers05 disk + fill_w5 (0.187)", "disk", "fill"),
        ("Lamers05 disk + compact 1 pc", "disk", "compact_1pc"),
    ]:
        print(f"    Model: {label}")
        pars = [reconstruct_initial_and_depletion(c, dm, rm, "logA") for c in clusters]
        for lo, hi in bins:
            idxs = [i for i, c in enumerate(clusters) if lo <= c["logA"] < hi]
            f_on, t_deps, tr_rats, m_deps, mloss, a1s, d02s = [], [], [], [], [], [], []
            for i in idxs:
                c, p = clusters[i], pars[i]
                a1_L = solve_a1_lamers13(p["lum_rat"], p["m_depl"], c["m_max"], chabrier05_single)
                d02 = float(lamers13_delta(0.2, a1_L, p["m_depl"]) - lamers13_delta(1.0, a1_L, p["m_depl"]))
                f_on.append(c["age_myr"] > p["t_depl"])
                t_deps.append(p["t_depl"])
                tr_rats.append(c["age_myr"] / p["t_rh_i"])
                m_deps.append(p["m_depl"])
                mloss.append(1.0 - p["lum_rat"])
                a1s.append(a1_L)
                d02s.append(d02)
            print(
                f"      [{lo:.1f},{hi:.1f}) N={len(idxs):3d}: frac(t>t_dep)={100*np.mean(f_on):5.1f}%, "
                f"med Age/t_rh,i={np.median(tr_rats):4.2f}, med t_dep={np.median(t_deps):4.0f} Myr, "
                f"med m_dep={np.median(m_deps):.2f}, med(1-M/M_dep)={100*np.median(mloss):4.1f}%, "
                f"med a1={np.median(a1s):.2f}, med dDelta(0.2-1.0)={np.median(d02s):+.2f} dex, "
                f"frac(|dDelta|>0.2)={100*np.mean(np.abs(d02s)>0.2):4.1f}%"
            )

    print("\n  3C. Showcase clusters of 2603.23594 Fig. 4 (Fig2_0902.png; HR24 & priority ages):")
    mb_2603 = {"Melotte_22": 0.40, "Theia_181": 0.74, "NGC_1912": 0.94, "NGC_6067": 1.28}
    g_at_mbs = []
    for name in ["Melotte_22", "Theia_181", "NGC_1912", "NGC_6067"]:
        c = [x for x in clusters if x["Name"] == name][0]
        ok_g = np.isfinite(c["gmed_all"])
        g_mb = float(np.interp(np.log10(mb_2603[name]), np.log10(c["mc_all"][ok_g]), c["gmed_all"][ok_g]))
        g_at_mbs.append(g_mb)
        rel = 1.0 / np.sqrt(c["obs_cnts"])
        mb_raw, a1_r, a2_r, _, _, _ = fit_bpl(c["mc"], c["obs_cnts"] / c["dm"], rel)
        mb_ch, _, _, _, _, _ = fit_bpl(c["mc"], chabrier05_single(c["mc"]), rel)
        mb_ms, _, _, _, _, _ = fit_bpl(c["mc"], maschberger13_l3(c["mc"]), rel)
        age_pr = 10.0 ** (c["logA_prio"] - 6.0)
        cg_s = f", CG20={10.0 ** (c['logA_cg20'] - 6.0):5.1f} Myr" if np.isfinite(c["logA_cg20"]) else ""
        print(
            f"    {name:11s}: d={c['dist']:6.1f} pc, AV={c['av']:.2f}, Age(HR24)={c['age_myr']:5.1f} Myr, "
            f"Age(prio,{c['prio_source']})={age_pr:5.1f} Myr{cg_s} | m_min={c['m_min']:.3f}, m_max={c['m_max']:.2f} | "
            f"m_b(2603)={mb_2603[name]:.2f} -> G(m_b)={g_mb:.2f} | Raw={mb_raw:.2f}(-a1={-a1_r:+.2f}), "
            f"Chab05={mb_ch:.2f}, MaschL3={mb_ms:.2f}"
        )
        if name == "NGC_6067":
            assert abs(c["age_myr"] - 89.0) < 0.2 and abs(age_pr - 127.4) < 0.2
            assert abs(10.0 ** (c["logA_cg20"] - 6.0) - 125.9) < 0.2
    print(f"  Mean G(m_b) across all 4 Fig. 4 showcase clusters = {np.mean(g_at_mbs):.2f} +/- {np.std(g_at_mbs):.2f} mag")
    assert np.std(g_at_mbs) < 0.20

    # =========================================================================
    # PART 4: PMS FADING & REAL-DATA PIPELINE BENCHMARK (LIKE-FOR-LIKE)
    # =========================================================================
    print("\n[PART 4] PMS Fading & Real-Data Pipeline Benchmark (HR24 & Priority Ages)")
    for label, y_arr in [
        ("m_min (faintest member)", m_min),
        ("m_p05 (5th-pct mass)", m_p05),
        ("m(G=18.0) real mass", m_G180),
    ]:
        ok = np.isfinite(y_arr) & (y_arr > 0)
        r_raw = spearmanr(logA[ok], y_arr[ok])
        r_gd = spearmanr(logA[ok], fit_gam_2d(logA[ok], dist[ok], y_arr[ok]))
        r_gld = spearmanr(logA[ok], fit_gam_2d(logA[ok], np.log10(dist[ok]), y_arr[ok]))
        print(
            f"  {label:24s} (N={ok.sum():3d}): RAW rho={r_raw.statistic:+.3f} (p={r_raw.pvalue:.2e}) | "
            f"GAM(d) rho={r_gd.statistic:+.3f} (p={r_gd.pvalue:.2e}) | GAM(log d) rho={r_gld.statistic:+.3f}"
        )
        if "m_min" in label:
            assert r_gd.statistic > 0.25 and r_gd.pvalue < 1e-8

    sl = (dist >= 400.0) & (dist <= 900.0) & (av < 0.6) & np.isfinite(m_G162) & np.isfinite(m_G180)
    print(f"\n  Fixed-distance low-extinction slice (400<=d<=900 pc, AV<0.6, N={sl.sum()} real clusters):")
    p05_bins, g18_bins = [], []
    for lo, hi in [(6.6, 7.3), (7.3, 7.8), (7.8, 8.3), (8.3, 8.8), (8.8, 9.5)]:
        m = sl & (logA >= lo) & (logA < hi)
        p05_med = float(np.median(m_p05[m]))
        g16_med = float(np.median(m_G162[m]))
        g18_med = float(np.median(m_G180[m]))
        p05_bins.append(p05_med)
        g18_bins.append(g18_med)
        print(
            f"    logAge [{lo:.1f},{hi:.1f}) N={m.sum():2d}, med(d)={np.median(dist[m]):3.0f} pc, "
            f"med(AV)={np.median(av[m]):.2f} | med m_p05={p05_med:.3f}, "
            f"med m(G=16.2)={g16_med:.3f}, med m(G=18.0)={g18_med:.3f} Msun"
        )
    pct_p05 = (p05_bins[3] / p05_bins[0] - 1.0) * 100.0
    pct_g18 = (g18_bins[3] / g18_bins[0] - 1.0) * 100.0
    print(f"  Fixed-distance PMS rise ([6.6-7.3] -> [8.3-8.8]): m_p05 +{pct_p05:.1f}%, m(G=18.0) +{pct_g18:.1f}%")
    assert pct_p05 > 60.0 and pct_g18 > 20.0

    # Real raw Gaia DR3 broken power-law fits: Final & Looser cuts, 6 distance methods, 500x bootstrap
    print("\n  4B. Real Gaia DR3 raw-count Kroupa fits (Final N=104 & Looser N=409):")
    pass104_idx = set()
    for age_key, age_lbl in [("logA", "HR24 ages"), ("logA_prio", "Priority ages")]:
        fin, loose = [], []
        for idx, c in enumerate(clusters):
            if len(c["mc"]) < 7:
                continue
            mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(
                c["mc"], c["obs_cnts"] / c["dm"], 1.0 / np.sqrt(c["obs_cnts"])
            )
            if not np.isfinite(mb):
                continue
            if nlo >= 1 and nhi >= 1 and (-5.0 < -a2_f < 5.0) and (-5.0 < -a1_f < 5.0) and sig_mb < 0.50:
                loose.append((c[age_key], c["dist"], mb))
            if nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
                ok_g = np.isfinite(c["gmed_all"])
                g_mb = float(np.interp(np.log10(mb), np.log10(c["mc_all"][ok_g]), c["gmed_all"][ok_g]))
                fin.append((c[age_key], c["dist"], c["m_p05"], mb, g_mb, -a2_f))
                if age_key == "logA":
                    pass104_idx.add(idx)
        fa = np.array(fin)
        la_r, ds_r, p05_r, mb_r, g_r, a2_r = fa.T
        r_raw = spearmanr(la_r, mb_r)
        r_a2r = spearmanr(la_r, a2_r)
        r_dm = spearmanr(ds_r, mb_r)
        r_p05 = spearmanr(p05_r, mb_r)
        r_g1 = spearmanr(la_r, fit_gam_2d(la_r, ds_r, mb_r, separate_lam=False))
        r_gsep = spearmanr(la_r, fit_gam_2d(la_r, ds_r, mb_r, separate_lam=True))
        r_gld = spearmanr(la_r, fit_gam_2d(la_r, np.log10(ds_r), mb_r))
        r_glm = spearmanr(la_r, 10.0 ** fit_gam_2d(la_r, ds_r, np.log10(mb_r)))
        r_gll = spearmanr(la_r, 10.0 ** fit_gam_2d(la_r, np.log10(ds_r), np.log10(mb_r)))
        r_psp = partial_spearman(la_r, mb_r, ds_r)
        rng_b = np.random.default_rng(20260324)
        boots = []
        for _ in range(500):
            ii = rng_b.integers(0, len(fa), size=len(fa))
            boots.append(spearmanr(la_r[ii], fit_gam_2d(la_r[ii], ds_r[ii], mb_r[ii])).statistic)
        lo_a = np.array(loose)
        r_rawL = spearmanr(lo_a[:, 0], lo_a[:, 2])
        r_gamL = spearmanr(lo_a[:, 0], fit_gam_2d(lo_a[:, 0], lo_a[:, 1], lo_a[:, 2]))
        print(f"    {age_lbl:13s} Final (N={len(fa)}): RAW={r_raw.statistic:+.3f} (p={r_raw.pvalue:.2e}), "
              f"ra2={r_a2r.statistic:+.3f} (p={r_a2r.pvalue:.2e}), "
              f"rho(d,mb)={r_dm.statistic:+.3f}, rho(p05,mb)={r_p05.statistic:+.3f}, "
              f"med G(mb)={np.median(g_r):.2f} IQR=[{np.percentile(g_r,25):.2f},{np.percentile(g_r,75):.2f}]")
        print(f"      Distance-corr: GAM(sh)={r_g1.statistic:+.3f} (p={r_g1.pvalue:.2e}), "
              f"GAM(sep)={r_gsep.statistic:+.3f}, GAM(logd)={r_gld.statistic:+.3f}, "
              f"GAM(logm)={r_glm.statistic:+.3f}, GAM(logm,logd)={r_gll.statistic:+.3f}, "
              f"PartSpear={r_psp.statistic:+.3f} (p={r_psp.pvalue:.2e})")
        print(f"      500x cluster bootstrap: med={np.median(boots):+.3f}, 5-95%=[{np.percentile(boots,5):+.3f}, {np.percentile(boots,95):+.3f}]")
        print(f"      Looser (N={len(lo_a)}): RAW={r_rawL.statistic:+.3f} (p={r_rawL.pvalue:.2e}), "
              f"GAM={r_gamL.statistic:+.3f} (p={r_gamL.pvalue:.2e})")
        assert len(fa) == 104 and r_p05.statistic > 0.85

    print("\n  4C. Faint-magnitude truncation test on real Gaia counts (mitigating faint roll-off):")
    for gcut in [19.5, 19.0, 18.5, 18.0, 17.5]:
        res_str = []
        for age_key, tag in [("logA", "HR24"), ("logA_prio", "PRIO")]:
            rows = []
            for c in clusters:
                ok = np.isfinite(c["gmed"]) & (c["gmed"] < gcut)
                if np.sum(ok) < 7:
                    continue
                mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(
                    c["mc"][ok], c["obs_cnts"][ok] / c["dm"][ok], 1.0 / np.sqrt(c["obs_cnts"][ok])
                )
                if np.isfinite(mb) and nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
                    rows.append((c[age_key], c["dist"], mb))
            arr = np.array(rows)
            rg = spearmanr(arr[:, 0], fit_gam_2d(arr[:, 0], arr[:, 1], arr[:, 2]))
            res_str.append(f"{tag}: N={len(arr):3d} GAM={rg.statistic:+.3f} (p={rg.pvalue:.1e})")
        print(f"    G < {gcut:4.1f}: " + " | ".join(res_str))

    # =========================================================================
    # PART 5: LIKE-FOR-LIKE UNIVERSAL-IMF FORWARD MODEL (CORRECTED R_Gal & INIT)
    # =========================================================================
    print("\n[PART 5] Like-for-Like Universal-IMF Forward Model (Corrected R_Gal & Reconstructed Initial Conditions)")

    def run_deterministic(imf_fn, dm, rm, age_key="logA"):
        fin, loose = [], []
        n_fail_sig, n_fail_slope = 0, 0
        for c in clusters:
            mc, obs_c = c["mc"], c["obs_cnts"]
            if len(mc) < 7:
                continue
            p = reconstruct_initial_and_depletion(c, dm, rm, age_key)
            a1_L = 0.0 if dm == "none" else solve_a1_lamers13(p["lum_rat"], p["m_depl"], c["m_max"], imf_fn)
            dndm = imf_fn(mc) * (10.0 ** lamers13_delta(mc, a1_L, m_depl=p["m_depl"], flat_above=True))
            mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(mc, dndm, 1.0 / np.sqrt(obs_c))
            if not np.isfinite(mb):
                continue
            if nlo >= 1 and nhi >= 1 and (-5.0 < -a2_f < 5.0) and (-5.0 < -a1_f < 5.0) and sig_mb < 0.50:
                loose.append((c[age_key], c["dist"], mb, -a1_f, -a2_f))
            ok_n = (nlo >= 3) and (nhi >= 3)
            ok_s = (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0)
            if ok_n and ok_s and sig_mb < 0.15:
                fin.append((c[age_key], c["dist"], mb, -a1_f, -a2_f))
            elif ok_n and ok_s:
                n_fail_sig += 1
            elif ok_n:
                n_fail_slope += 1
        return np.array(fin), np.array(loose), n_fail_sig, n_fail_slope

    print("  5A. Deterministic real-Gaia-bin fits (HR24 ages, reconstructed initial conditions):")
    for imf_label, imf_fn in [
        ("Chabrier05_single", chabrier05_single),
        ("Chabrier05_system", chabrier05_system),
        ("Maschberger13_L3", maschberger13_l3),
        ("Kroupa01", kroupa01),
    ]:
        for d_label, dm, rm in [
            ("NoDepl", "none", "fill"),
            ("W05_fill", "w5", "fill"),
            ("W07_fill", "w7", "fill"),
            ("Disk_fill", "disk", "fill"),
            ("Disk_1pc", "disk", "compact_1pc"),
        ]:
            fin, loose, n_fs, _ = run_deterministic(imf_fn, dm, rm, "logA")
            r_raw = spearmanr(fin[:, 0], fin[:, 2])
            r_gam = spearmanr(fin[:, 0], fit_gam_2d(fin[:, 0], fin[:, 1], fin[:, 2]))
            r_a2 = spearmanr(fin[:, 0], fin[:, 4])
            r_gamL = spearmanr(loose[:, 0], fit_gam_2d(loose[:, 0], loose[:, 1], loose[:, 2]))
            extra = f" (fail_sig_only={n_fs})" if (imf_label == "Chabrier05_single" and d_label == "NoDepl") else ""
            print(
                f"    {imf_label:17s} | {d_label:9s} | Final N={len(fin):3d} raw={r_raw.statistic:+.3f} "
                f"GAM={r_gam.statistic:+.3f} (p={r_gam.pvalue:.1e}) ra2={r_a2.statistic:+.2f} | "
                f"Loose N={len(loose):3d} GAM={r_gamL.statistic:+.3f}{extra}"
            )
            if imf_label == "Chabrier05_single" and d_label == "W05_fill":
                assert r_gam.statistic > 0.70 and r_gam.pvalue < 1e-9

    print("\n  5B. Distance-correction robustness (Chabrier05_single + W0=5 tidal-filling, HR24 ages):")
    fin_w5, _, _, _ = run_deterministic(chabrier05_single, "w5", "fill", "logA")
    la_c, ds_c, mb_c = fin_w5[:, 0], fin_w5[:, 1], fin_w5[:, 2]
    g1 = spearmanr(la_c, fit_gam_2d(la_c, ds_c, mb_c, separate_lam=False))
    g2 = spearmanr(la_c, fit_gam_2d(la_c, ds_c, mb_c, separate_lam=True))
    g3 = spearmanr(la_c, fit_gam_2d(la_c, np.log10(ds_c), mb_c))
    g4 = spearmanr(la_c, 10.0 ** fit_gam_2d(la_c, ds_c, np.log10(mb_c)))
    g5 = spearmanr(la_c, 10.0 ** fit_gam_2d(la_c, np.log10(ds_c), np.log10(mb_c)))
    p_sp = partial_spearman(la_c, mb_c, ds_c)
    print(
        f"    N={len(fin_w5)}: GAM(sh)={g1.statistic:+.3f} ({g1.pvalue:.1e}) | GAM(sep)={g2.statistic:+.3f} | "
        f"GAM(logd)={g3.statistic:+.3f} | GAM(logm)={g4.statistic:+.3f} | "
        f"GAM(logm,logd)={g5.statistic:+.3f} | PartSpear={p_sp.statistic:+.3f} ({p_sp.pvalue:.1e})"
    )
    assert min(g1.statistic, g2.statistic, g3.statistic, g4.statistic, g5.statistic, p_sp.statistic) > 0.65

    # 5C. Like-for-like 40-trial Poisson Monte Carlo (real counts resampled vs universal-IMF models)
    print("\n  5C. Like-for-Like 40-Trial Poisson Monte Carlo (seed=20260324):")

    def run_real_mc(age_key, n_trials=40, fixed_104=False):
        rng = np.random.default_rng(20260324)
        rr, rg, pv, ns = [], [], [], []
        for _ in range(n_trials):
            rows = []
            for idx, c in enumerate(clusters):
                if len(c["mc"]) < 7:
                    continue
                k = rng.poisson(c["obs_cnts"])
                ok = k >= 3
                if np.sum(ok) < 7:
                    continue
                mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(
                    c["mc"][ok], k[ok] / c["dm"][ok], 1.0 / np.sqrt(k[ok]), fast_cut_filter=(not fixed_104)
                )
                if not np.isfinite(mb):
                    continue
                if fixed_104:
                    if idx in pass104_idx:
                        rows.append((c[age_key], c["dist"], mb))
                else:
                    if nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
                        rows.append((c[age_key], c["dist"], mb))
            arr = np.array(rows)
            la, ds, mb = arr.T
            mbg = fit_gam_2d(la, ds, mb)
            rr.append(spearmanr(la, mb).statistic)
            g = spearmanr(la, mbg)
            rg.append(g.statistic)
            pv.append(g.pvalue)
            ns.append(len(arr))
        return np.array(ns), np.array(rr), np.array(rg), np.array(pv)

    def run_model_mc(imf_fn, dm, rm, age_key="logA", noise_mode="obs_rate", n_trials=40):
        pre = []
        for c in clusters:
            mc, dm_b, obs_c = c["mc"], c["dm"], c["obs_cnts"]
            if len(mc) < 7:
                continue
            p = reconstruct_initial_and_depletion(c, dm, rm, age_key)
            a1_L = 0.0 if dm == "none" else solve_a1_lamers13(p["lum_rat"], p["m_depl"], c["m_max"], imf_fn)
            dndm = imf_fn(mc) * (10.0 ** lamers13_delta(mc, a1_L, m_depl=p["m_depl"], flat_above=True))
            pre.append((c[age_key], c["dist"], mc, dm_b, obs_c, dndm))
        rng = np.random.default_rng(20260324)
        rr, rg, pv, ns, ra2 = [], [], [], [], []
        for _ in range(n_trials):
            rows = []
            for la_i, d_i, mc, dm_b, obs_c, dndm in pre:
                if noise_mode == "obs_rate":
                    k = rng.poisson(obs_c)
                    ok = k >= 3
                    if np.sum(ok) < 7:
                        continue
                    dndm_n = dndm[ok] * (k[ok] / obs_c[ok])
                elif noise_mode == "model_rate":
                    exp_c = dndm * dm_b
                    exp_c = exp_c * (np.sum(obs_c) / np.sum(exp_c))
                    k = rng.poisson(exp_c)
                    ok = k >= 3
                    if np.sum(ok) < 7:
                        continue
                    dndm_n = k[ok] / dm_b[ok]
                mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(
                    mc[ok], dndm_n, 1.0 / np.sqrt(k[ok]), fast_cut_filter=True
                )
                if nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
                    rows.append((la_i, d_i, mb, -a2_f))
            arr = np.array(rows)
            la, ds, mb, sa2 = arr.T
            mbg = fit_gam_2d(la, ds, mb)
            rr.append(spearmanr(la, mb).statistic)
            g = spearmanr(la, mbg)
            rg.append(g.statistic)
            pv.append(g.pvalue)
            ra2.append(spearmanr(la, sa2).statistic)
            ns.append(len(arr))
        return np.array(ns), np.array(rr), np.array(rg), np.array(pv), np.array(ra2)

    def fmt_mc(label, ns, rr, rg, pv, ra2=None):
        ra2_s = f" | ra2={np.median(ra2):+.2f}" if ra2 is not None else ""
        print(
            f"    {label:38s}: N={np.median(ns):5.1f} [{int(ns.min()):3d}-{int(ns.max()):3d}] | "
            f"raw={np.median(rr):+.3f} | GAM={np.median(rg):+.3f} "
            f"(IQR [{np.percentile(rg,25):+.3f},{np.percentile(rg,75):+.3f}], "
            f"5-95% [{np.percentile(rg,5):+.3f},{np.percentile(rg,95):+.3f}], "
            f"med p={np.median(pv):.1e}, p<1e-3: {100*np.mean(pv<1e-3):3.0f}%){ra2_s}"
        )

    print("    --- HR24 ages (like-for-like obs_rate Poisson noise) ---")
    ns, rr, rg, pv = run_real_mc("logA", fixed_104=False)
    fmt_mc("REAL Gaia counts (Poisson+recut)", ns, rr, rg, pv)
    ns_f, rr_f, rg_f, pv_f = run_real_mc("logA", fixed_104=True)
    fmt_mc("REAL Gaia counts (Poisson, fixed 104)", ns_f, rr_f, rg_f, pv_f)
    for lbl, fn, dm, rm in [
        ("Chab05_single + NoDepl", chabrier05_single, "none", "fill"),
        ("Chab05_single + W0=5 fill", chabrier05_single, "w5", "fill"),
        ("Chab05_single + W0=5 compact 1pc", chabrier05_single, "w5", "compact_1pc"),
        ("Chab05_single + W0=5 Gieles+10", chabrier05_single, "w5", "gieles10"),
        ("Chab05_single + W0=7 fill", chabrier05_single, "w7", "fill"),
        ("Chab05_single + Lamers05 fill", chabrier05_single, "disk", "fill"),
        ("Chab05_single + Lamers05 1pc", chabrier05_single, "disk", "compact_1pc"),
        ("Chab05_system + W0=5 fill", chabrier05_system, "w5", "fill"),
        ("Maschberger_L3 + W0=5 fill", maschberger13_l3, "w5", "fill"),
        ("Kroupa01 + W0=5 fill", kroupa01, "w5", "fill"),
    ]:
        ns, rr, rg, pv, ra2 = run_model_mc(fn, dm, rm, "logA", "obs_rate")
        fmt_mc(lbl, ns, rr, rg, pv, ra2)
        if lbl == "Chab05_single + W0=5 fill":
            assert np.median(rg) > 0.30
        if lbl == "Kroupa01 + W0=5 fill":
            assert np.median(rg) < 0.15

    print("\n    --- Priority ages (Bossini+19 > Dias+21 > CG20 > HR24, obs_rate noise) ---")
    ns, rr, rg, pv = run_real_mc("logA_prio", fixed_104=False)
    fmt_mc("REAL Gaia counts (Poisson+recut)", ns, rr, rg, pv)
    for lbl, fn, dm, rm in [
        ("Chab05_single + NoDepl", chabrier05_single, "none", "fill"),
        ("Chab05_single + W0=5 fill", chabrier05_single, "w5", "fill"),
        ("Chab05_single + W0=7 fill", chabrier05_single, "w7", "fill"),
        ("Chab05_single + Lamers05 1pc", chabrier05_single, "disk", "compact_1pc"),
    ]:
        ns, rr, rg, pv, ra2 = run_model_mc(fn, dm, rm, "logA_prio", "obs_rate")
        fmt_mc(lbl, ns, rr, rg, pv, ra2)
        if lbl == "Chab05_single + W0=5 fill":
            assert np.median(rg) > 0.35

    print("\n    --- True model-rate Poisson noise (k ~ Poisson(model_expected_counts)) ---")
    for age_k, tag in [("logA", "HR24"), ("logA_prio", "PRIO")]:
        for lbl, dm, rm in [("NoDepl", "none", "fill"), ("W0=5 fill", "w5", "fill"), ("W0=7 fill", "w7", "fill")]:
            ns, rr, rg, pv, ra2 = run_model_mc(chabrier05_single, dm, rm, age_k, "model_rate")
            fmt_mc(f"Chab05_single + {lbl} ({tag}, mod_rate)", ns, rr, rg, pv, ra2)
            if tag == "PRIO" and lbl == "W0=5 fill":
                assert np.median(rg) > 0.40

    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t_start:.1f}s (exit 0).")
    print("=" * 84)


if __name__ == "__main__":
    main()
