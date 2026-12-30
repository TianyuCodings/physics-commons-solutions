#!/usr/bin/env python3
"""
Offline verification script for Physics Commons PC-000084 (PC-84), Revision 2:
Audit of Steinhardt, Meyerhoff & Luening (2026, arXiv:2603.23594), including
break-mass invariance, reconstructed initial dynamical timescales, like-for-like
GAM correlation comparisons, and forward-model count chi-square / G < 18 /
faint-end completeness diagnostics.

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
import os
import time
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.interpolate import BSpline
from scipy.optimize import brentq, minimize
from scipy.stats import ks_2samp, pearsonr, rankdata, spearmanr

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
    Uses O(1) prefix-sum closed-form WLS + 70-point coarse scan + exact bounded
    Brent refinement and Gauss-Newton covariance for sigma(m_b).
    """
    x = np.log10(m_arr)
    y = np.log10(dndm)
    n = len(x)
    if n < 7:
        return np.nan, np.nan, np.nan, np.nan, 0, 0
    if rel_err is None:
        w = np.ones(n, dtype=float)
    else:
        t = rel_err * 0.4342944819032518  # 1 / ln(10)
        w = 1.0 / np.where(t > 1e-4, t, 1e-4) ** 2

    x_l = x.tolist()
    y_l = y.tolist()
    w_l = w.tolist()
    pw_l = [0.0] * (n + 1)
    px_l = [0.0] * (n + 1)
    px2_l = [0.0] * (n + 1)
    py_l = [0.0] * (n + 1)
    pxy_l = [0.0] * (n + 1)
    sw = sx = sx2 = sy = sxy = sy2 = 0.0
    for i in range(n):
        wi = w_l[i]
        xi = x_l[i]
        yi = y_l[i]
        wxi = wi * xi
        wyi = wi * yi
        sw += wi
        sx += wxi
        sx2 += wxi * xi
        sy += wyi
        sxy += wxi * yi
        sy2 += wyi * yi
        pw_l[i + 1] = sw
        px_l[i + 1] = sx
        px2_l[i + 1] = sx2
        py_l[i + 1] = sy
        pxy_l[i + 1] = sxy

    def eval_xb(xb):
        k = 0
        while k < n and x_l[k] <= xb:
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

    g0 = x_l[2] + 1e-4
    step = ((x_l[n - 3] - 1e-4) - g0) / 69.0
    best_v = 1e300
    ib = 0
    k = 0
    for idx in range(70):
        xb_g = g0 + idx * step
        while k < n and x_l[k] <= xb_g:
            k += 1
        wl = pw_l[k]; xl = px_l[k]; x2l = px2_l[k]; yl = py_l[k]; xyl = pxy_l[k]
        wr = sw - wl; xr = sx - xl; x2r = sx2 - x2l; yr = sy - yl; xyr = sxy - xyl
        s1 = wl * xb_g - xl
        s2 = wr * xb_g - xr
        s11 = wl * xb_g * xb_g - 2.0 * xl * xb_g + x2l
        s22 = wr * xb_g * xb_g - 2.0 * xr * xb_g + x2r
        det = sw * s11 * s22 - s1 * s1 * s22 - s2 * s2 * s11
        if det > 1e-18 and s11 > 1e-18 and s22 > 1e-18:
            s1y = yl * xb_g - xyl
            s2y = yr * xb_g - xyr
            c_s = (sy * s11 * s22 - s1y * s1 * s22 - s2y * s2 * s11) / det
            a1_s = (s1y - s1 * c_s) / s11
            a2_s = (s2y - s2 * c_s) / s22
            val = sy2 - c_s * sy - a1_s * s1y - a2_s * s2y
            if val < best_v:
                best_v = val
                ib = idx

    # Bounded Brent refinement (xatol=1e-5)
    a = g0 + max(0, ib - 1) * step
    b = g0 + min(69, ib + 1) * step
    golden = 0.3819660112501051
    xf = a + golden * (b - a)
    fulc = nfc = xf
    fx = eval_xb(xf)[0]
    ffulc = fnfc = fx
    rat = e = 0.0
    for _ in range(100):
        xm = 0.5 * (a + b)
        tol1 = 1.4901161193847656e-8 * abs(xf) + 1e-5 / 3.0
        tol2 = 2.0 * tol1
        if abs(xf - xm) <= tol2 - 0.5 * (b - a):
            break
        gs = True
        if abs(e) > tol1:
            gs = False
            r = (xf - nfc) * (fx - ffulc)
            q = (xf - fulc) * (fx - fnfc)
            p = (xf - fulc) * q - (xf - nfc) * r
            q = 2.0 * (q - r)
            if q > 0.0:
                p = -p
            q = abs(q)
            r = e
            e = rat
            if (abs(p) < abs(0.5 * q * r)) and (p > q * (a - xf)) and (p < q * (b - xf)):
                rat = p / q
                x_new = xf + rat
                if (x_new - a) < tol2 or (b - x_new) < tol2:
                    rat = tol1 if (xm - xf) >= 0.0 else -tol1
            else:
                gs = True
        if gs:
            e = (b - xf) if xf < xm else (a - xf)
            rat = golden * e
        si = 1.0 if rat >= 0.0 else -1.0
        x_new = xf + (rat if abs(rat) >= tol1 else si * tol1)
        fu = eval_xb(x_new)[0]
        if fu <= fx:
            if x_new >= xf:
                a = xf
            else:
                b = xf
            fulc, ffulc = nfc, fnfc
            nfc, fnfc = xf, fx
            xf, fx = x_new, fu
        else:
            if x_new < xf:
                a = x_new
            else:
                b = x_new
            if fu <= fnfc or nfc == xf:
                fulc, ffulc = nfc, fnfc
                nfc, fnfc = x_new, fu
            elif fu <= ffulc or fulc == xf or fulc == nfc:
                fulc, ffulc = x_new, fu

    xb = xf
    _, c, a1, a2 = eval_xb(xb)
    n_lo = 0
    n_hi = 0
    for xi in x_l:
        if xi < xb:
            n_lo += 1
        elif xi > xb:
            n_hi += 1
    mb = 10.0**xb
    if fast_cut_filter and not (
        n_lo >= 3 and n_hi >= 3 and (-2.85 < -a2 < -1.9) and (-1.7 < -a1 < 1.0)
    ):
        return mb, a1, a2, np.nan, n_lo, n_hi

    eps = 1e-4
    xb_p = xb + eps
    xb_m = xb - eps
    H = np.zeros((4, 4))
    for i in range(n):
        xi = x_l[i]
        wi = w_l[i]
        vp = (c - a1 * (xi - xb_p)) if xi <= xb_p else (c - a2 * (xi - xb_p))
        vm = (c - a1 * (xi - xb_m)) if xi <= xb_m else (c - a2 * (xi - xb_m))
        j0 = (vp - vm) * 5000.0
        j1 = 1.0
        if xi <= xb:
            j2 = -(xi - xb)
            j3 = 0.0
        else:
            j2 = 0.0
            j3 = -(xi - xb)
        jv = (j0, j1, j2, j3)
        for r in range(4):
            wrj = wi * jv[r]
            for s in range(r, 4):
                H[r, s] += wrj * jv[s]
    for r in range(4):
        for s in range(r):
            H[r, s] = H[s, r]
    try:
        cov = np.linalg.inv(H)
        sig_xb = np.sqrt(max(cov[0, 0], 0.0))
    except np.linalg.LinAlgError:
        sig_xb = 9.9
    sig_mb = mb * 2.302585092994046 * sig_xb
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
                    "G_p95": float(r["G_p95"]),
                    "G_max": float(r["G_max"]),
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
    print("VERIFICATION SUITE — PC-000084 Revision 2 (Audit of arXiv:2603.23594)")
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

    print("\n  4B. Real Gaia DR3 raw-count Kroupa fits (Final N=104 & Looser N=409):")
    pass104_idx = set()
    real_fits_all = {}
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
            if age_key == "logA":
                real_fits_all[idx] = (mb, -a1_f, -a2_f, sig_mb)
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

    def run_model_mc(imf_fn, dm, rm, age_key="logA", noise_mode="obs_rate", n_trials=40, track_audit=False):
        pre = []
        for idx, c in enumerate(clusters):
            mc, dm_b, obs_c = c["mc"], c["dm"], c["obs_cnts"]
            if len(mc) < 7:
                continue
            p = reconstruct_initial_and_depletion(c, dm, rm, age_key)
            a1_L = 0.0 if dm == "none" else solve_a1_lamers13(p["lum_rat"], p["m_depl"], c["m_max"], imf_fn)
            dndm = imf_fn(mc) * (10.0 ** lamers13_delta(mc, a1_L, m_depl=p["m_depl"], flat_above=True))
            pre.append((idx, c[age_key], c["dist"], mc, dm_b, obs_c, dndm))
        rng = np.random.default_rng(20260324)
        rr, rg, pv, ns, ra2 = [], [], [], [], []
        ov_l, jac_l, medmb_l, ksp_l = [], [], [], []
        cl_pass = {i: 0 for i in range(len(clusters))}
        cl_mbs = {i: [] for i in range(len(clusters))}
        real_mb_104 = np.array([real_fits_all[i][0] for i in pass104_idx]) if track_audit else None
        for _ in range(n_trials):
            rows, ids_t = [], set()
            for idx, la_i, d_i, mc, dm_b, obs_c, dndm in pre:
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
                    if track_audit:
                        ids_t.add(idx)
                        cl_pass[idx] += 1
                        cl_mbs[idx].append(mb)
            arr = np.array(rows)
            la, ds, mb, sa2 = arr.T
            mbg = fit_gam_2d(la, ds, mb)
            rr.append(spearmanr(la, mb).statistic)
            g = spearmanr(la, mbg)
            rg.append(g.statistic)
            pv.append(g.pvalue)
            ra2.append(spearmanr(la, sa2).statistic)
            ns.append(len(arr))
            if track_audit:
                ov = len(ids_t & pass104_idx)
                ov_l.append(ov)
                jac_l.append(ov / max(len(ids_t | pass104_idx), 1))
                medmb_l.append(np.median(mb))
                ksp_l.append(ks_2samp(real_mb_104, mb).pvalue)
        if not track_audit:
            return np.array(ns), np.array(rr), np.array(rg), np.array(pv), np.array(ra2)
        pr_r, pr_m = [], []
        for i in pass104_idx:
            if len(cl_mbs[i]) >= 3:
                pr_r.append(real_fits_all[i][0])
                pr_m.append(np.median(cl_mbs[i]))
        pr_r, pr_m = np.array(pr_r), np.array(pr_m)
        p_r = np.mean([cl_pass[i] / n_trials for i in pass104_idx])
        p_nr = np.mean([cl_pass[i] / n_trials for i in range(len(clusters)) if i not in pass104_idx])
        audit = {
            "med_ov": float(np.median(ov_l)),
            "med_jac": float(np.median(jac_l)),
            "sel": float(p_r / max(p_nr, 1e-9)),
            "p_r": float(p_r),
            "p_nr": float(p_nr),
            "med_mb": float(np.median(medmb_l)),
            "med_ks": float(np.median(ksp_l)),
            "pair_n": len(pr_r),
            "pair_med_diff": float(np.median(pr_m - pr_r)),
            "pair_rms": float(np.sqrt(np.mean((pr_m - pr_r) ** 2))),
            "pair_rho": float(spearmanr(pr_r, pr_m).statistic),
        }
        return np.array(ns), np.array(rr), np.array(rg), np.array(pv), np.array(ra2), audit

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
    base_audits = {}
    for age_k, tag in [("logA", "HR24"), ("logA_prio", "PRIO")]:
        for lbl, dm, rm in [("NoDepl", "none", "fill"), ("W0=5 fill", "w5", "fill"), ("W0=7 fill", "w7", "fill")]:
            track = (lbl == "W0=5 fill")
            res_mc = run_model_mc(chabrier05_single, dm, rm, age_k, "model_rate", track_audit=track)
            if track:
                ns, rr, rg, pv, ra2, aud = res_mc
                base_audits[age_k] = (ns, rr, rg, pv, aud)
            else:
                ns, rr, rg, pv, ra2 = res_mc
            fmt_mc(f"Chab05_single + {lbl} ({tag}, mod_rate)", ns, rr, rg, pv, ra2)
            if tag == "PRIO" and lbl == "W0=5 fill":
                assert np.median(rg) > 0.40

    # =========================================================================
    # PART 5D: COUNT GOODNESS-OF-FIT (chi2_red), CONSISTENT G<18 CUT, &
    #          EMPIRICAL FAINT-END COMPLETENESS DIAGNOSTICS (REVISION 2)
    # =========================================================================
    print("\n[PART 5D] Count Goodness-of-Fit (chi2_red), Consistent G < 18 Cut, and Faint-End Completeness Audit")

    def model_expected_counts(c, imf_fn, dm, rm, age_key, gcut=None, comp_fn=None):
        mc, dm_b, obs_c, gmed = c["mc"], c["dm"], c["obs_cnts"], c["gmed"]
        if gcut is not None:
            ok = np.isfinite(gmed) & (gmed < gcut)
            mc, dm_b, obs_c, gmed = mc[ok], dm_b[ok], obs_c[ok], gmed[ok]
        if len(mc) < 2:
            return None
        p = reconstruct_initial_and_depletion(c, dm, rm, age_key)
        a1_L = 0.0 if dm == "none" else solve_a1_lamers13(p["lum_rat"], p["m_depl"], c["m_max"], imf_fn)
        dndm = imf_fn(mc) * (10.0 ** lamers13_delta(mc, a1_L, m_depl=p["m_depl"], flat_above=True))
        if comp_fn is not None:
            dndm = dndm * comp_fn(gmed, c)
        raw_e = dndm * dm_b
        E = raw_e * (np.sum(obs_c) / np.sum(raw_e))
        return mc, dm_b, obs_c, gmed, dndm, E

    print("  5D.1. Reduced Pearson chi2 (1 MLE normalization sum(E)=sum(O) per cluster, dof=n-1):")
    for gcut_lbl, gcut in [("ALL BINS", None), ("G < 18.0", 18.0)]:
        print(f"    --- {gcut_lbl} ---")
        for lbl, fn, dm, rm, ak in [
            ("Chab05_s + NoDepl (HR24)", chabrier05_single, "none", "fill", "logA"),
            ("Chab05_s + W0=5 (HR24)", chabrier05_single, "w5", "fill", "logA"),
            ("Chab05_s + W0=5 (PRIO)", chabrier05_single, "w5", "fill", "logA_prio"),
            ("Chab05_s + W0=7 (HR24)", chabrier05_single, "w7", "fill", "logA"),
            ("Chab05_sys + W0=5 (HR24)", chabrier05_system, "w5", "fill", "logA"),
            ("MaschL3 + W0=5 (HR24)", maschberger13_l3, "w5", "fill", "logA"),
            ("Kroupa01 + W0=5 (HR24)", kroupa01, "w5", "fill", "logA"),
        ]:
            rcs, devs, dofs, rcs_rp = [], [], [], []
            for idx, c in enumerate(clusters):
                out = model_expected_counts(c, fn, dm, rm, ak, gcut=gcut)
                if out is None:
                    continue
                _, _, obs_c, _, _, E = out
                dof = len(obs_c) - 1
                rc_v = np.sum((obs_c - E) ** 2 / E) / dof
                rcs.append(rc_v)
                devs.append(2.0 * np.sum(obs_c * np.log(obs_c / E) - (obs_c - E)) / dof)
                dofs.append(dof)
                if gcut is None and idx in pass104_idx:
                    rcs_rp.append(rc_v)
            rcs = np.array(rcs)
            rp_s = f" (Pass104 med={np.median(rcs_rp):.2f})" if (gcut is None and lbl == "Chab05_s + W0=5 (HR24)") else ""
            print(
                f"      {lbl:25s} (N={len(rcs):3d}, med dof={np.median(dofs):4.1f}): "
                f"Pearson med={np.median(rcs):5.2f} [IQR {np.percentile(rcs,25):.2f}-{np.percentile(rcs,75):.2f}], "
                f"Dev med={np.median(devs):5.2f}, <2: {100*np.mean(rcs<2):4.1f}%{rp_s}"
            )
            if gcut is None and lbl == "Chab05_s + NoDepl (HR24)":
                assert 5.1 < np.median(rcs) < 5.4
            if gcut is None and lbl == "Chab05_s + W0=5 (HR24)":
                assert 4.6 < np.median(rcs) < 4.9
            if gcut is None and lbl == "Chab05_s + W0=7 (HR24)":
                assert 4.6 < np.median(rcs) < 4.9
            if gcut == 18.0 and lbl == "Chab05_s + W0=5 (HR24)":
                assert 1.35 < np.median(rcs) < 1.60

        # Free 4-parameter BPL baseline reduced chi2 (dof = n - 4)
        rcs_bpl, rcs_bpl_p = [], []
        for c in clusters:
            mc, dm_b, obs_c, gmed = c["mc"], c["dm"], c["obs_cnts"], c["gmed"]
            if gcut is not None:
                ok = np.isfinite(gmed) & (gmed < gcut)
                mc, dm_b, obs_c, gmed = mc[ok], dm_b[ok], obs_c[ok], gmed[ok]
            if len(mc) < 7:
                continue
            mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(mc, obs_c / dm_b, 1.0 / np.sqrt(obs_c))
            if not np.isfinite(mb):
                continue
            x, xb = np.log10(mc), np.log10(mb)
            raw = (10.0 ** np.where(x <= xb, -a1_f * (x - xb), -a2_f * (x - xb))) * dm_b
            E = raw * (np.sum(obs_c) / np.sum(raw))
            rc = np.sum((obs_c - E) ** 2 / E) / (len(obs_c) - 4)
            rcs_bpl.append(rc)
            if nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
                rcs_bpl_p.append(rc)
        print(
            f"      {'Free 4-param BPL (dof=n-4)':25s} (N={len(rcs_bpl):3d}): "
            f"ALL med={np.median(rcs_bpl):5.2f} [IQR {np.percentile(rcs_bpl,25):.2f}-{np.percentile(rcs_bpl,75):.2f}] | "
            f"PASS (N={len(rcs_bpl_p):3d}) med={np.median(rcs_bpl_p):5.2f}"
        )

    # Drivers of residual chi2_red ~ 1.46 at G < 18.0
    g18_diag = []
    for c in clusters:
        out = model_expected_counts(c, chabrier05_single, "w5", "fill", "logA", gcut=18.0)
        mc_k, dm_k, obs_k, g_k, _, E_k = out
        rc_k = np.sum((obs_k - E_k) ** 2 / E_k) / (len(obs_k) - 1)
        slp = np.polyfit(np.log10(mc_k), np.log10(obs_k / E_k), 1)[0]
        ok_cl = (g_k >= 12.0) & (g_k < c["G_p95"] - 1.5)
        if np.sum(ok_cl) >= 2:
            p = reconstruct_initial_and_depletion(c, "w5", "fill", "logA")
            a1_L = solve_a1_lamers13(p["lum_rat"], p["m_depl"], c["m_max"], chabrier05_single)
            raw_cl = chabrier05_single(mc_k[ok_cl]) * (
                10.0 ** lamers13_delta(mc_k[ok_cl], a1_L, m_depl=p["m_depl"], flat_above=True)
            ) * dm_k[ok_cl]
            E_cl = raw_cl * (np.sum(obs_k[ok_cl]) / np.sum(raw_cl))
            rc_cl = np.sum((obs_k[ok_cl] - E_cl) ** 2 / E_cl) / (len(obs_k[ok_cl]) - 1)
        else:
            rc_cl = np.nan
        g18_diag.append((c["logA"], c["dist"], c["av"], np.sum(obs_k), rc_k, rc_cl, slp))
    gd = np.array(g18_diag)
    r_nstar = spearmanr(gd[:, 3], gd[:, 4])
    r_age_c = spearmanr(gd[:, 0], gd[:, 4])
    r_dst_c = spearmanr(gd[:, 1], gd[:, 4])
    r_av_c = spearmanr(gd[:, 2], gd[:, 4])
    frac_gp95_lt19 = 100.0 * np.mean([c["G_p95"] < 19.0 for c in clusters])
    print("\n  5D.2. Drivers of residual G < 18.0 misfit (Chab05_s + W0=5, HR24):")
    print(f"    Clusters with G_p95 < 19.0: {frac_gp95_lt19:.1f}% ({sum(c['G_p95'] < 19.0 for c in clusters)}/458)")
    print(
        f"    Spearman(chi2_red, N_star)={r_nstar.statistic:+.3f} (p={r_nstar.pvalue:.2e}) | "
        f"vs logA={r_age_c.statistic:+.3f} (p={r_age_c.pvalue:.2f}), dist={r_dst_c.statistic:+.3f}, AV={r_av_c.statistic:+.3f}"
    )
    print(
        f"    Clean plateau 12<=G<min(18, G_p95-1.5): med chi2_red={np.nanmedian(gd[:,5]):.2f} "
        f"[IQR {np.nanpercentile(gd[:,5],25):.2f}-{np.nanpercentile(gd[:,5],75):.2f}] | "
        f"med dlog10(O/E)/dlog10(m)={np.median(gd[:,6]):+.3f} [IQR {np.percentile(gd[:,6],25):+.3f},{np.percentile(gd[:,6],75):+.3f}]"
    )
    qs = np.percentile(gd[:, 3], [0, 25, 50, 75, 100])
    q_strs = []
    for i in range(4):
        m = (gd[:, 3] >= qs[i]) & (gd[:, 3] <= qs[i + 1])
        q_strs.append(f"[{qs[i]:.0f}-{qs[i+1]:.0f}]: {np.median(gd[m,4]):.2f} (clean {np.nanmedian(gd[m,5]):.2f})")
    print("    N_star(G<18) quartiles med chi2_red: " + " | ".join(q_strs))
    assert r_nstar.statistic > 0.40 and r_nstar.pvalue < 1e-20

    # Empirical completeness O/E(G) anchored at G < 17 and logistic completeness fits
    print("\n  5D.3. Empirical completeness profile O/E(G) (anchored at G < 17) & fitted logistic models:")
    emp_rows = []
    base_w5_hr = []
    for c in clusters:
        mc, dm_b, obs_c, gmed = c["mc"], c["dm"], c["obs_cnts"], c["gmed"]
        p = reconstruct_initial_and_depletion(c, "w5", "fill", "logA")
        a1_L = solve_a1_lamers13(p["lum_rat"], p["m_depl"], c["m_max"], chabrier05_single)
        f0 = chabrier05_single(mc) * (10.0 ** lamers13_delta(mc, a1_L, m_depl=p["m_depl"], flat_above=True)) * dm_b
        base_w5_hr.append((c, f0))
        br = np.isfinite(gmed) & (gmed < 17.0)
        if np.sum(br) >= 3:
            e_br = f0 * (np.sum(obs_c[br]) / np.sum(f0[br]))
            for gi, oi, ei in zip(gmed, obs_c, e_br):
                if np.isfinite(gi):
                    emp_rows.append((gi, gi - c["G_p95"], oi / ei, c["dist"]))
    ea = np.array(emp_rows)
    prof_g = []
    for lo, hi in [(14.0, 17.0), (17.0, 17.5), (17.5, 18.0), (18.0, 18.5), (18.5, 19.0), (19.0, 19.5), (19.5, 20.0), (20.0, 21.0)]:
        m = (ea[:, 0] >= lo) & (ea[:, 0] < hi)
        prof_g.append(f"[{lo:.1f},{hi:.1f}): {np.median(ea[m,2]):.2f}")
    print("    O/E vs G_med: " + ", ".join(prof_g))
    prof_dg = []
    for lo, hi in [(-3.0, -2.0), (-2.0, -1.5), (-1.5, -1.0), (-1.0, -0.5), (-0.5, 0.0), (0.0, 0.5), (0.5, 1.5)]:
        m = (ea[:, 1] >= lo) & (ea[:, 1] < hi)
        mn = m & (ea[:, 3] < 700.0)
        mf = m & (ea[:, 3] >= 1200.0)
        prof_dg.append(f"[{lo:+.1f},{hi:+.1f}): {np.median(ea[mn,2]):.2f}/{np.median(ea[mf,2]):.2f}")
    print("    O/E vs (G-G_p95) [d<700 / d>=1200 pc]: " + ", ".join(prof_dg))

    def fit_logistic_comp(mode):
        x0 = [19.0, 0.65] if mode == "global" else [-0.3, 0.50]
        def obj(par):
            g0, w = par
            if w <= 0.05 or w > 5.0:
                return 1e12
            tot = 0.0
            for c, f0 in base_w5_hr:
                g50 = (c["G_p95"] + g0) if mode == "gp95" else g0
                S = 1.0 / (1.0 + np.exp(np.clip((c["gmed"] - g50) / w, -50, 50)))
                raw = f0 * S
                E = raw * (np.sum(c["obs_cnts"]) / np.sum(raw))
                tot += 2.0 * np.sum(c["obs_cnts"] * np.log(c["obs_cnts"] / E) - (c["obs_cnts"] - E))
            return tot
        res = minimize(obj, x0, method="Nelder-Mead")
        return float(res.x[0]), float(res.x[1])

    g50_glob, w_glob = fit_logistic_comp("global")
    dg0_p95, w_p95 = fit_logistic_comp("gp95")
    print(f"    Fitted global logistic S(G):      G50={g50_glob:.3f}, w={w_glob:.3f}")
    print(f"    Fitted cluster S(G - G_p95):      dG0={dg0_p95:+.3f}, w={w_p95:.3f}")

    def S_global(g, c):
        return 1.0 / (1.0 + np.exp(np.clip((g - g50_glob) / w_glob, -50, 50)))

    def S_gp95(g, c):
        return 1.0 / (1.0 + np.exp(np.clip((g - (c["G_p95"] + dg0_p95)) / w_p95, -50, 50)))

    # Fit per-cluster (G50_c, w_c) completeness for Chab05_s + W0=5 (HR24 & PRIO)
    def fit_per_cluster_comp(age_key):
        E_map, rcs = {}, []
        for idx, c in enumerate(clusters):
            mc, dm_b, obs_c, gmed = c["mc"], c["dm"], c["obs_cnts"], c["gmed"]
            p = reconstruct_initial_and_depletion(c, "w5", "fill", age_key)
            a1_L = solve_a1_lamers13(p["lum_rat"], p["m_depl"], c["m_max"], chabrier05_single)
            f0 = chabrier05_single(mc) * (10.0 ** lamers13_delta(mc, a1_L, m_depl=p["m_depl"], flat_above=True)) * dm_b
            def obj(par):
                g50, w = par
                S = 1.0 / (1.0 + np.exp(np.clip((gmed - g50) / w, -50, 50)))
                raw = f0 * S
                E = raw * (np.sum(obs_c) / np.sum(raw))
                return 2.0 * np.sum(obs_c * np.log(obs_c / E) - (obs_c - E))
            res = minimize(obj, [c["G_p95"] - 0.3, 0.5], bounds=[(14.0, 23.0), (0.15, 2.5)])
            g50, w = res.x
            S = 1.0 / (1.0 + np.exp(np.clip((gmed - g50) / w, -50, 50)))
            raw = f0 * S
            E = raw * (np.sum(obs_c) / np.sum(raw))
            rcs.append(np.sum((obs_c - E) ** 2 / E) / max(len(obs_c) - 3, 1))
            E_map[idx] = E
        return E_map, np.array(rcs)

    # Four-metric generative audit helper (counts, passing sample, break masses, correlations)
    def audit_real_and_mc(gcut=None, n_trials=40):
        r_pass, r_all, pre = {}, {}, []
        for idx, c in enumerate(clusters):
            mc, dm_b, obs_c, gmed = c["mc"], c["dm"], c["obs_cnts"], c["gmed"]
            if gcut is not None:
                ok = np.isfinite(gmed) & (gmed < gcut)
                mc, dm_b, obs_c, gmed = mc[ok], dm_b[ok], obs_c[ok], gmed[ok]
            if len(mc) < 7:
                continue
            pre.append((idx, c["logA"], c["logA_prio"], c["dist"], mc, dm_b, obs_c))
            mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(mc, obs_c / dm_b, 1.0 / np.sqrt(obs_c))
            if np.isfinite(mb):
                passed = (nlo >= 3) and (nhi >= 3) and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and (sig_mb < 0.15)
                r_all[idx] = (mb, -a1_f, -a2_f, sig_mb)
                if passed:
                    r_pass[idx] = (c["logA"], c["logA_prio"], c["dist"], mb, -a1_f, -a2_f)
        r_ids = set(r_pass.keys())
        r_arr = np.array(list(r_pass.values()))
        rng = np.random.default_rng(20260324)
        mc_N, mc_ov, mc_jac, mc_mb, mc_ks, mc_gh, mc_gp = [], [], [], [], [], [], []
        cl_p = {i: 0 for i in range(len(clusters))}
        cl_m = {i: [] for i in range(len(clusters))}
        for _ in range(n_trials):
            rows, ids_t = [], set()
            for idx, la_h, la_p, d_i, mc, dm_b, obs_c in pre:
                k = rng.poisson(obs_c)
                ok = k >= 3
                if np.sum(ok) < 7:
                    continue
                mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(mc[ok], k[ok] / dm_b[ok], 1.0 / np.sqrt(k[ok]), fast_cut_filter=True)
                if nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
                    rows.append((la_h, la_p, d_i, mb))
                    ids_t.add(idx)
                    cl_p[idx] += 1
                    cl_m[idx].append(mb)
            arr = np.array(rows)
            mc_N.append(len(arr))
            ov = len(ids_t & r_ids)
            mc_ov.append(ov)
            mc_jac.append(ov / max(len(ids_t | r_ids), 1))
            mc_mb.append(np.median(arr[:, 3]))
            mc_ks.append(ks_2samp(r_arr[:, 3], arr[:, 3]).pvalue)
            mc_gh.append(spearmanr(arr[:, 0], fit_gam_2d(arr[:, 0], arr[:, 2], arr[:, 3])).statistic)
            mc_gp.append(spearmanr(arr[:, 1], fit_gam_2d(arr[:, 1], arr[:, 2], arr[:, 3])).statistic)
        pr_r, pr_m = [], []
        for i in r_ids:
            if len(cl_m[i]) >= 3:
                pr_r.append(r_all[i][0])
                pr_m.append(np.median(cl_m[i]))
        pr_r, pr_m = np.array(pr_r), np.array(pr_m)
        p_r = np.mean([cl_p[i] / n_trials for i in r_ids])
        p_nr = np.mean([cl_p[i] / n_trials for i in range(len(clusters)) if i not in r_ids])
        return {
            "r_ids": r_ids, "r_all": r_all, "r_arr": r_arr,
            "mc_N": float(np.median(mc_N)), "mc_ov": float(np.median(mc_ov)),
            "mc_jac": float(np.median(mc_jac)), "sel": float(p_r / max(p_nr, 1e-9)),
            "real_mb": float(np.median(r_arr[:, 3])), "real_a1": float(np.median(r_arr[:, 4])),
            "mc_mb": float(np.median(mc_mb)), "mc_ks": float(np.median(mc_ks)),
            "pair_rms": float(np.sqrt(np.mean((pr_m - pr_r) ** 2))),
            "pair_rho": float(spearmanr(pr_r, pr_m).statistic),
            "gam_h": (float(np.median(mc_gh)), float(np.percentile(mc_gh, 5)), float(np.percentile(mc_gh, 95))),
            "gam_p": (float(np.median(mc_gp)), float(np.percentile(mc_gp, 5)), float(np.percentile(mc_gp, 95))),
        }

    def audit_model_mc(label, imf_fn, dm, rm, real_ref, age_keys=("logA", "logA_prio"),
                       gcut=None, comp_fn=None, per_cl_E=None, per_cl_rcs=None, n_trials=40):
        # If dm == "none" and len(age_keys) == 2, E is independent of age_key -> evaluate both ages in one pass!
        shared_E = (dm == "none" and per_cl_E is None and len(age_keys) == 2)
        run_keys = [age_keys[0]] if shared_E else list(age_keys)
        r_ids, r_all, r_arr = real_ref["r_ids"], real_ref["r_all"], real_ref["r_arr"]

        for ak in run_keys:
            rcs_all, rcs_rp, pre = [], [], []
            det_pass, det_all = set(), {}
            for idx, c in enumerate(clusters):
                mc, dm_b, obs_c, gmed = c["mc"], c["dm"], c["obs_cnts"], c["gmed"]
                if gcut is not None:
                    ok = np.isfinite(gmed) & (gmed < gcut)
                    mc, dm_b, obs_c, gmed = mc[ok], dm_b[ok], obs_c[ok], gmed[ok]
                if len(mc) < 2:
                    continue
                if per_cl_E is not None:
                    E = per_cl_E[idx]
                    dndm_obs = E / dm_b
                else:
                    out = model_expected_counts(c, imf_fn, dm, rm, ak, gcut=gcut, comp_fn=comp_fn)
                    mc, dm_b, obs_c, gmed, dndm_obs, E = out
                dof = max(len(obs_c) - (3 if per_cl_E is not None else 1), 1)
                rc = np.sum((obs_c - E) ** 2 / E) / dof
                rcs_all.append(rc)
                if idx in r_ids:
                    rcs_rp.append(rc)
                if len(mc) < 7:
                    continue
                pre.append((idx, c["logA"], c["logA_prio"], c["dist"], mc, dm_b, E))
                mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(mc, dndm_obs, 1.0 / np.sqrt(E))
                if np.isfinite(mb):
                    det_all[idx] = (mb, -a1_f, -a2_f)
                    if nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
                        det_pass.add(idx)

            rng = np.random.default_rng(20260324)
            mc_N, mc_ov, mc_jac, mc_mb, mc_ks = [], [], [], [], []
            mc_gam = {k: [] for k in (age_keys if shared_E else [ak])}
            cl_p = {i: 0 for i in range(len(clusters))}
            cl_m = {i: [] for i in range(len(clusters))}
            for _ in range(n_trials):
                rows, ids_t = [], set()
                for idx, la_h, la_p, d_i, mc, dm_b, E in pre:
                    k = rng.poisson(E)
                    ok = k >= 3
                    if np.sum(ok) < 7:
                        continue
                    mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(mc[ok], k[ok] / dm_b[ok], 1.0 / np.sqrt(k[ok]), fast_cut_filter=True)
                    if nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
                        rows.append((la_h, la_p, d_i, mb))
                        ids_t.add(idx)
                        cl_p[idx] += 1
                        cl_m[idx].append(mb)
                arr = np.array(rows)
                mc_N.append(len(arr))
                ov = len(ids_t & r_ids)
                mc_ov.append(ov)
                mc_jac.append(ov / max(len(ids_t | r_ids), 1))
                mc_mb.append(np.median(arr[:, 3]))
                mc_ks.append(ks_2samp(r_arr[:, 3], arr[:, 3]).pvalue)
                for k_eval in mc_gam:
                    col = 0 if k_eval == "logA" else 1
                    mc_gam[k_eval].append(spearmanr(arr[:, col], fit_gam_2d(arr[:, col], arr[:, 2], arr[:, 3])).statistic)

            common = [i for i in r_ids if i in det_all]
            da1 = float(np.median([det_all[i][1] - r_all[i][1] for i in common]))
            dmb_det = float(np.median([det_all[i][0] - r_all[i][0] for i in common]))
            pr_r, pr_m = [], []
            for i in r_ids:
                if len(cl_m[i]) >= 3:
                    pr_r.append(r_all[i][0])
                    pr_m.append(np.median(cl_m[i]))
            pr_r, pr_m = np.array(pr_r), np.array(pr_m)
            p_r = np.mean([cl_p[i] / n_trials for i in r_ids])
            p_nr = np.mean([cl_p[i] / n_trials for i in range(len(clusters)) if i not in r_ids])
            med_rc = float(np.median(per_cl_rcs if per_cl_rcs is not None else rcs_all))
            gam_str = " | ".join(
                f"{'HR24' if k=='logA' else 'PRIO'} GAM={np.median(v):+.3f} [{np.percentile(v,5):+.3f},{np.percentile(v,95):+.3f}]"
                for k, v in mc_gam.items()
            )
            tag_ak = "HR24+PRIO" if shared_E else ("HR24" if ak == "logA" else "PRIO")
            print(
                f"    {label:30s} ({tag_ak:9s}): chi2={med_rc:4.2f} | DET N={len(det_pass):3d} (da1={da1:+.2f}, dmb={dmb_det:+.3f}) | "
                f"MC N={np.median(mc_N):5.1f} (ov={np.median(mc_ov):4.1f}/{len(r_ids)}, Jac={np.median(mc_jac):.2f}, sel={p_r/max(p_nr,1e-9):.2f}x) | "
                f"med_mb={np.median(mc_mb):.3f} (KS p={np.median(mc_ks):.1e}), pair_RMS={np.sqrt(np.mean((pr_m-pr_r)**2)):.3f} (rho={spearmanr(pr_r,pr_m).statistic:+.3f}) | {gam_str}"
            )
            if label == "G<18 Chab05_s + W0=5" and ak == "logA":
                assert len(det_pass) < 15 and np.median(mc_N) < 55.0
            if label == "ALL Kroupa01 + W0=5 + S(G)" and ak == "logA":
                assert np.median(mc_gam["logA"]) > 0.35

    print("\n  5D.4. Four-metric generative audit (Counts, Passing Sample, Break Masses, GAM Correlation):")
    ref_all = audit_real_and_mc(gcut=None)
    print(
        f"    {'REAL-vs-REAL self-bench (ALL)':30s} (HR24+PRIO): N_real={len(ref_all['r_ids']):3d} (med_mb={ref_all['real_mb']:.3f}, -a1={ref_all['real_a1']:+.2f}) | "
        f"MC N={ref_all['mc_N']:5.1f} (ov={ref_all['mc_ov']:4.1f}/{len(ref_all['r_ids'])}, Jac={ref_all['mc_jac']:.2f}, sel={ref_all['sel']:.2f}x) | "
        f"med_mb={ref_all['mc_mb']:.3f} (KS p={ref_all['mc_ks']:.1e}), pair_RMS={ref_all['pair_rms']:.3f} (rho={ref_all['pair_rho']:+.3f}) | "
        f"HR24 GAM={ref_all['gam_h'][0]:+.3f} [{ref_all['gam_h'][1]:+.3f},{ref_all['gam_h'][2]:+.3f}] | "
        f"PRIO GAM={ref_all['gam_p'][0]:+.3f} [{ref_all['gam_p'][1]:+.3f},{ref_all['gam_p'][2]:+.3f}]"
    )
    # Report baseline unattenuated Chab05_s + W0=5 from Part 5C (zero duplicated MC)
    for ak, tag in [("logA", "HR24"), ("logA_prio", "PRIO")]:
        ns_b, _, rg_b, _, aud = base_audits[ak]
        da1_b, dmb_b, det_n_b, a1_pass_b, rcs_b = [], [], 0, [], []
        for idx, c in enumerate(clusters):
            out = model_expected_counts(c, chabrier05_single, "w5", "fill", ak)
            if out is None:
                continue
            obs_b, E_b = out[2], out[5]
            rcs_b.append(np.sum((obs_b - E_b) ** 2 / E_b) / (len(obs_b) - 1))
            if len(out[0]) < 7:
                continue
            mb_m, a1_m, a2_m, sig_m, nlo_m, nhi_m = fit_bpl(out[0], out[4], 1.0 / np.sqrt(E_b))
            if np.isfinite(mb_m) and nlo_m >= 3 and nhi_m >= 3 and (-2.85 < -a2_m < -1.9) and (-1.7 < -a1_m < 1.0) and sig_m < 0.15:
                det_n_b += 1
                a1_pass_b.append(-a1_m)
            if idx in ref_all["r_ids"]:
                da1_b.append(-a1_m - ref_all["r_all"][idx][1])
                dmb_b.append(mb_m - ref_all["r_all"][idx][0])
        print(
            f"    {'ALL Chab05_s + W0=5 (NoComp)':30s} ({tag:9s}): chi2={np.median(rcs_b):4.2f} | "
            f"DET N={det_n_b:3d} (med -a1={np.median(a1_pass_b):+.2f}, da1={np.median(da1_b):+.2f}, dmb={np.median(dmb_b):+.3f}) | "
            f"MC N={np.median(ns_b):5.1f} (ov={aud['med_ov']:4.1f}/104, Jac={aud['med_jac']:.2f}, sel={aud['sel']:.2f}x) | "
            f"med_mb={aud['med_mb']:.3f} (KS p={aud['med_ks']:.1e}), pair_RMS={aud['pair_rms']:.3f} (rho={aud['pair_rho']:+.3f}) | "
            f"{tag} GAM={np.median(rg_b):+.3f} [{np.percentile(rg_b,5):+.3f},{np.percentile(rg_b,95):+.3f}]"
        )
        assert aud["med_jac"] < 0.25 and aud["pair_rms"] > 0.15

    audit_model_mc("ALL Chab05_s + W0=5 + S(G)", chabrier05_single, "w5", "fill", ref_all, ("logA", "logA_prio"), None, S_global)
    audit_model_mc("ALL Chab05_s + W0=5 + S(Gp95)", chabrier05_single, "w5", "fill", ref_all, ("logA", "logA_prio"), None, S_gp95)
    audit_model_mc("ALL Chab05_s + NoDepl + S(Gp95)", chabrier05_single, "none", "fill", ref_all, ("logA", "logA_prio"), None, S_gp95)
    audit_model_mc("ALL Kroupa01 + W0=5 + S(G)", kroupa01, "w5", "fill", ref_all, ("logA", "logA_prio"), None, S_global)
    for ak in ["logA", "logA_prio"]:
        E_per, rcs_per = fit_per_cluster_comp(ak)
        audit_model_mc("ALL Chab05_s + W0=5 + PerCl", chabrier05_single, "w5", "fill", ref_all, (ak,), None, None, E_per, rcs_per)

    ref_g18 = audit_real_and_mc(gcut=18.0)
    print(
        f"    {'REAL-vs-REAL self-bench (G<18)':30s} (HR24+PRIO): N_real={len(ref_g18['r_ids']):3d} (med_mb={ref_g18['real_mb']:.3f}, -a1={ref_g18['real_a1']:+.2f}) | "
        f"MC N={ref_g18['mc_N']:5.1f} (ov={ref_g18['mc_ov']:4.1f}/{len(ref_g18['r_ids'])}, Jac={ref_g18['mc_jac']:.2f}, sel={ref_g18['sel']:.2f}x) | "
        f"med_mb={ref_g18['mc_mb']:.3f} (KS p={ref_g18['mc_ks']:.1e}), pair_RMS={ref_g18['pair_rms']:.3f} (rho={ref_g18['pair_rho']:+.3f}) | "
        f"HR24 GAM={ref_g18['gam_h'][0]:+.3f} [{ref_g18['gam_h'][1]:+.3f},{ref_g18['gam_h'][2]:+.3f}] | "
        f"PRIO GAM={ref_g18['gam_p'][0]:+.3f} [{ref_g18['gam_p'][1]:+.3f},{ref_g18['gam_p'][2]:+.3f}]"
    )
    audit_model_mc("G<18 Chab05_s + W0=5", chabrier05_single, "w5", "fill", ref_g18, ("logA", "logA_prio"), 18.0, None)
    audit_model_mc("G<18 Chab05_s + NoDepl", chabrier05_single, "none", "fill", ref_g18, ("logA", "logA_prio"), 18.0, None)

    # Bright flat plateau G < G_p95 - 1.5 deterministic check
    r_plat, m_plat = [], 0
    for c in clusters:
        ok = np.isfinite(c["gmed"]) & (c["gmed"] < c["G_p95"] - 1.5)
        if np.sum(ok) < 7:
            continue
        mc_k, dm_k, obs_k = c["mc"][ok], c["dm"][ok], c["obs_cnts"][ok]
        mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl(mc_k, obs_k / dm_k, 1.0 / np.sqrt(obs_k))
        if np.isfinite(mb) and nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
            r_plat.append((c["logA"], c["logA_prio"], c["dist"], mb))
        p = reconstruct_initial_and_depletion(c, "w5", "fill", "logA")
        a1_L = solve_a1_lamers13(p["lum_rat"], p["m_depl"], c["m_max"], chabrier05_single)
        dndm = chabrier05_single(mc_k) * (10.0 ** lamers13_delta(mc_k, a1_L, m_depl=p["m_depl"], flat_above=True))
        E = dndm * dm_k
        E = E * (np.sum(obs_k) / np.sum(E))
        mbm, a1m, a2m, sigm, nlom, nhim = fit_bpl(mc_k, dndm, 1.0 / np.sqrt(E))
        if np.isfinite(mbm) and nlom >= 3 and nhim >= 3 and (-2.85 < -a2m < -1.9) and (-1.7 < -a1m < 1.0) and sigm < 0.15:
            m_plat += 1
    rp = np.array(r_plat)
    gh_p = spearmanr(rp[:, 0], fit_gam_2d(rp[:, 0], rp[:, 2], rp[:, 3]))
    gp_p = spearmanr(rp[:, 1], fit_gam_2d(rp[:, 1], rp[:, 2], rp[:, 3]))
    print(
        f"    Bright flat plateau G < G_p95 - 1.5: Real pass N={len(rp)} "
        f"(HR24 GAM={gh_p.statistic:+.3f} p={gh_p.pvalue:.2f}, PRIO GAM={gp_p.statistic:+.3f} p={gp_p.pvalue:.2f}) | "
        f"Model DET pass N={m_plat}"
    )
    assert len(rp) == 62 and m_plat < 10

    elapsed = time.time() - t_start
    print("\n" + "=" * 84)
    print(f"ALL ASSERTIONS PASSED in {elapsed:.1f}s (exit 0).")
    print("=" * 84)


if __name__ == "__main__":
    main()
