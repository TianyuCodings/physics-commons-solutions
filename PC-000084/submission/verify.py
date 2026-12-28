#!/usr/bin/env python3
"""
Offline verification script for Physics Commons PC-000084 (PC-84):
Refutation of the claimed Milky Way IMF break-mass evolution in
Steinhardt, Meyerhoff & Luening (2026, arXiv:2603.23594).

Dependencies: Python 3 stdlib + numpy + scipy ONLY. Zero network calls.
Data: hr24_458_clusters.csv (compiled verbatim from Hunt & Reffert 2024,
      A&A 686, A42, VizieR J/A+A/686/A42, DOI:10.26093/cds/vizier.36860042).
"""

import csv
import math
import time
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.interpolate import BSpline
from scipy.optimize import brentq, minimize_scalar
from scipy.stats import pearsonr, rankdata, spearmanr

HERE = Path(__file__).resolve().parent
CSV_PATH = HERE / "hr24_458_clusters.csv"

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
    for a1 given remaining luminous mass fraction since t_depl.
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


# ---------------------------------------------------------------------------
# Exact globally optimal broken power-law fitter & additive penalized GAM
# ---------------------------------------------------------------------------

def fit_bpl_exact(m_arr, dndm, rel_err=None):
    """
    Continuous two-segment broken power-law fit in log10(dN/dm) vs log10(m):
      y(x) = c - alpha_1*(x - x_b) [x <= x_b],  c - alpha_2*(x - x_b) [x > x_b].
    Uses exact weighted linear least squares at each candidate x_b plus bounded
    1D refinement and Gauss-Newton covariance for sigma(m_b).
    """
    x = np.log10(m_arr)
    y = np.log10(dndm)
    if rel_err is None:
        w = np.ones_like(x)
    else:
        w = 1.0 / np.maximum(rel_err / np.log(10.0), 1e-4) ** 2
    if len(x) < 7:
        return np.nan, np.nan, np.nan, np.nan, 0, 0

    def eval_xb(xb):
        d_lo = np.where(x <= xb, -(x - xb), 0.0)
        d_hi = np.where(x > xb, -(x - xb), 0.0)
        A = np.column_stack([np.ones_like(x), d_lo, d_hi])
        ATW = A.T * w
        try:
            p = np.linalg.solve(ATW @ A, ATW @ y)
        except np.linalg.LinAlgError:
            return np.inf, 0.0, 0.0, 0.0
        resid = y - A @ p
        return float(np.sum(w * resid**2)), p[0], p[1], p[2]

    # Vectorized 70-point coarse scan (mathematically identical to scalar loop, ~5x faster)
    grid = np.linspace(x[2] + 1e-4, x[-3] - 1e-4, 70)
    dx = x[None, :] - grid[:, None]  # (G, N)
    d_lo = np.where(dx <= 0.0, -dx, 0.0)
    d_hi = np.where(dx > 0.0, -dx, 0.0)
    w_row = w[None, :]
    sw = np.sum(w)
    s1 = np.sum(w_row * d_lo, axis=1)
    s2 = np.sum(w_row * d_hi, axis=1)
    s11 = np.sum(w_row * d_lo * d_lo, axis=1)
    s22 = np.sum(w_row * d_hi * d_hi, axis=1)
    sy = np.sum(w * y)
    s1y = np.sum(w_row * d_lo * y[None, :], axis=1)
    s2y = np.sum(w_row * d_hi * y[None, :], axis=1)
    # 3x3 symmetric normal matrix per grid point (s12 = 0 identically since d_lo*d_hi == 0!)
    # M = [[sw, s1, s2], [s1, s11, 0], [s2, 0, s22]] -> closed-form analytical 3x3 inverse!
    det = sw * s11 * s22 - s1 * s1 * s22 - s2 * s2 * s11
    valid = det > 1e-18
    safe_det = np.where(valid, det, 1.0)
    c_v = (sy * s11 * s22 - s1y * s1 * s22 - s2y * s2 * s11) / safe_det
    a1_v = np.where(s11 > 1e-18, (s1y - s1 * c_v) / np.where(s11 > 1e-18, s11, 1.0), 0.0)
    a2_v = np.where(s22 > 1e-18, (s2y - s2 * c_v) / np.where(s22 > 1e-18, s22, 1.0), 0.0)
    pred = c_v[:, None] + a1_v[:, None] * d_lo + a2_v[:, None] * d_hi
    vals = np.where(valid, np.sum(w_row * (y[None, :] - pred) ** 2, axis=1), np.inf)
    ib = int(np.argmin(vals))
    res = minimize_scalar(
        lambda xb: eval_xb(xb)[0],
        bounds=(grid[max(0, ib - 1)], grid[min(len(grid) - 1, ib + 1)]),
        method="bounded",
    )
    xb = float(res.x)
    chi2, c, a1, a2 = eval_xb(xb)
    n_lo = int(np.sum(x < xb))
    n_hi = int(np.sum(x > xb))

    def pred_fn(p):
        return np.where(x <= p[0], p[1] - p[2] * (x - p[0]), p[1] - p[3] * (x - p[0]))

    p0 = np.array([xb, c, a1, a2])
    J = np.zeros((len(x), 4))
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
    mb = 10.0**xb
    sig_mb = mb * np.log(10.0) * sig_xb
    return mb, a1, a2, sig_mb, n_lo, n_hi


def fit_gam_2d(x1, x2, y, n_knots=6):
    """
    Additive penalized cubic B-spline GAM: y = beta0 + f1(x1) + f2(x2) + eps
    with smoothing penalty chosen by generalized cross-validation (GCV).
    Returns partial residual y_corr = y - f2(x2) removing the x2 component.
    """
    def bspline_basis(x, nk):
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

    B1, P1 = bspline_basis(x1, n_knots)
    B2, P2 = bspline_basis(x2, n_knots)
    n = len(y)
    X = np.column_stack([np.ones(n), B1, B2])
    k1 = B1.shape[1]
    best_gcv = np.inf
    best_coef = None
    for lam in np.logspace(-3, 3, 21):
        P = np.zeros((X.shape[1], X.shape[1]))
        P[1 : 1 + k1, 1 : 1 + k1] = lam * P1
        P[1 + k1 :, 1 + k1 :] = lam * P2
        H_inv = np.linalg.pinv(X.T @ X + P)
        coef = H_inv @ (X.T @ y)
        yhat = X @ coef
        trH = np.trace(X @ H_inv @ X.T)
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
# Load Hunt & Reffert (2024) 458-cluster dataset from CSV
# ---------------------------------------------------------------------------

def load_hr24_clusters():
    G_myr = 4.498502e-3  # pc^3 Msun^-1 Myr^-2
    clusters = []
    with open(CSV_PATH, "r", newline="") as f:
        for r in csv.DictReader(f):
            logA = float(r["logAge50"])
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
            N_est = max(m_use / 0.50, 20.0)
            # Spitzer (1987) half-mass relaxation time [Myr]
            t_rh = (
                0.138
                * np.sqrt(m_use)
                * (rh_3d**1.5)
                / (np.sqrt(G_myr) * 0.50 * np.log(0.11 * N_est))
            )
            rh_rJ = min(rh_3d / rJ, 1.0) if (np.isfinite(rJ) and rJ > 0) else 0.25
            # Lamers, Baumgardt & Gieles (2013) Eq. (7) & Eq. (9)
            t_depl = 10.0 ** (-0.210 + 0.873 * np.log10(t_rh) - 1.084 * np.log10(rh_rJ))
            m_depl = (1.14**5 + (0.60 * m_to_hurley00(t_depl)) ** 5) ** 0.2

            X_pc = float(r["X"])
            Y_pc = float(r["Y"])
            R_gal_kpc = np.sqrt((8200.0 - X_pc) ** 2 + Y_pc**2) / 1000.0
            # Lamers+13 Appendix A Eq. (A1) W0=5 smooth tidal field
            t0_w5 = 13.3 * (0.50 ** (-0.65)) * (R_gal_kpc / 8.5)
            dt_dep = max(age_myr - t_depl, 0.0)
            lum_rat_w5 = (1.0 + 0.65 * dt_dep / (t0_w5 * (m_use**0.65))) ** (-1.0 / 0.65)
            # Lamers+13 Appendix A Eq. (A1) W0=7 smooth tidal field
            t0_w7 = 3.5 * (0.50 ** (-0.80)) * (R_gal_kpc / 8.5)
            lum_rat_w7 = (1.0 + 0.80 * dt_dep / (t0_w7 * (m_use**0.80))) ** (-1.0 / 0.80)
            # Lamers et al. (2005, astro-ph/0505558) empirical MW disk dissolution (t0=3.3 Myr, gamma=0.62)
            t0_disk = 3.3 * (R_gal_kpc / 8.5)
            lum_rat_disk = (1.0 + 0.62 * dt_dep / (t0_disk * (m_use**0.62))) ** (-1.0 / 0.62)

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
                    "ID": int(r["ID"]),
                    "Name": r["Name"],
                    "logA": logA,
                    "age_myr": age_myr,
                    "dist": dist,
                    "av": av,
                    "MassJ": m_j,
                    "MassTot": m_tot,
                    "M_use": m_use,
                    "r50": r50,
                    "rJ": rJ,
                    "t_rh": t_rh,
                    "t_depl": t_depl,
                    "m_depl": m_depl,
                    "lum_rat_w5": lum_rat_w5,
                    "lum_rat_w7": lum_rat_w7,
                    "lum_rat_disk": lum_rat_disk,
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
    print("=" * 80)
    print("VERIFICATION SUITE — PC-000084 (Audit of Steinhardt, Meyerhoff & Luening 2026)")
    print("=" * 80)

    # =========================================================================
    # PART 1: EXACT ALGEBRAIC CLOSURE & BREAK-MASS INVARIANCE CATCH-22
    # =========================================================================
    print("\n[PART 1] Exact Algebraic Closure of Log-Normal & Break-Mass Invariance Catch-22")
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
        print(f"  Log-normal * m^{gam:.1f}: exact shifted m_c' = {mc_new:.4f} Msun (max rel err = {rel_err:.2e})")
    assert max_rel_err < 1e-14

    # Chabrier(2005) slope at m=1 Msun
    slope_chab_1 = np.log10(0.20) / (0.55**2 * np.log(10.0))
    print(f"  Chabrier (2005) d(log10 dN/dlog10 m)/d(log10 m) at m=1 Msun = {slope_chab_1:.4f} (C^0 stitched to -1.35)")

    # Pure power-law depletion m^gamma on fixed window [0.15, 5.0] Msun (18 log bins):
    # Unweighted vs Poisson weights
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
            mb_u, a1_u, a2_u, _, _, _ = fit_bpl_exact(mc_b, dndm, rel_err=None)
            mb_p, a1_p, a2_p, _, _, _ = fit_bpl_exact(mc_b, dndm, rel_err=1.0 / np.sqrt(cnts))
            mbs_u.append(mb_u)
            mbs_p.append(mb_p)
            a2s_u.append(-a2_u)
        drift_u = (mbs_u[-1] / mbs_u[0] - 1.0) * 100.0
        drift_p = (mbs_p[-1] / mbs_p[0] - 1.0) * 100.0
        print(
            f"    {name:18s}: UNW mb=[{', '.join(f'{v:.3f}' for v in mbs_u)}] (drift {drift_u:+.2f}%, -a2: {a2s_u[0]:+.2f} -> {a2s_u[-1]:+.2f}) | "
            f"POISSON mb=[{', '.join(f'{v:.3f}' for v in mbs_p)}] (drift {drift_p:+.1f}%)"
        )
        assert abs(drift_u) < 1e-3  # exact unweighted invariance under global power law
        if name != "Kroupa01":
            assert drift_p > 20.0  # Poisson weighting breaks invariance by >20%!

    # =========================================================================
    # PART 2: AUDIT OF 2603.23594 FIG. 6 VS EXACT LAMERS+13 (1305.2652)
    # =========================================================================
    print("\n[PART 2] Exact Lamers, Baumgardt & Gieles (2013) Table 1 & Eqs. (6)-(9) vs 2603.23594 Fig. 2 (Fig6_1216.png)")
    # All 43 log10(m_depl) values verbatim from Lamers+13 (arXiv:1305.2652) Table 1, col. 15:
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

    # Sub-pixel extracted solid curve differences Delta(mu=0.3 - mu=1.0) from 2603.23594 Fig6_1216.png (top-left panel)
    fig6_lo = np.array([
        (0.055, -1.353), (0.065, -1.250), (0.080, -1.122), (0.100, -1.006),
        (0.120, -0.891), (0.150, -0.795), (0.200, -0.641), (0.300, -0.462),
        (0.360, -0.385), (0.420, -0.308), (0.460, -0.250),
    ])
    fig6_hi = np.array([-0.212, -0.173, -0.173, -0.160, -0.173, -0.173])
    l_f6 = np.log10(fig6_lo[:, 0] / 0.50)
    c2_f6, c1_f6, c0_f6 = np.polyfit(l_f6, fig6_lo[:, 1], 2)
    rms_f6 = np.sqrt(np.mean((fig6_lo[:, 1] - (c0_f6 + c1_f6 * l_f6 + c2_f6 * l_f6**2)) ** 2))
    a2_lamers_expected = 0.356 * c1_f6 + 0.019 * c1_f6**2
    print(
        f"  2603.23594 Fig. 2 (Fig6_1216.png) top-left (m<0.50): a0={c0_f6:+.4f}, a1={c1_f6:+.4f}, a2={c2_f6:+.4f} "
        f"(RMS={rms_f6:.4f} dex); flat above 0.52 Msun: Delta={np.mean(fig6_hi):+.4f}+/-{np.std(fig6_hi):.4f}"
    )
    print(
        f"  Lamers+13 Eq. (6) at same a1={c1_f6:.4f}: a2_Lamers = +{a2_lamers_expected:.4f} (OPPOSITE SIGN!)"
    )
    assert c2_f6 < -0.20 and a2_lamers_expected > 0.30

    # Exact Lamers+13 Eq. (6) + Eq. (9) + Hurley+00 MS turnoff at FIXED m_min = 0.20 Msun (zero distance bias)
    print("\n  Exact Lamers+13 hinged quadratic depletion + MS turnoff m_TO(t) at fixed m_min=0.20 Msun:")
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
        for logA, a1_L, mdep in age_seq:
            mTO = m_to_hurley00(10.0 ** (logA - 6.0))
            ed = np.logspace(np.log10(0.20), np.log10(mTO), 17)
            mc = np.sqrt(ed[:-1] * ed[1:])
            dm = np.diff(ed)
            dndm = fn(mc) * (10.0 ** lamers13_delta(mc, a1_L, m_depl=mdep, flat_above=True))
            cnts = dndm * dm * (1000.0 / np.sum(dndm * dm))
            mb, a1_f, a2_f, _, _, _ = fit_bpl_exact(mc, dndm, rel_err=1.0 / np.sqrt(cnts))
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
    # PART 3: DIRECT AUDIT OF ALL 458 REAL HUNT & REFFERT (2024) CLUSTERS
    # =========================================================================
    clusters = load_hr24_clusters()
    assert len(clusters) == 458
    print(f"\n[PART 3] Real Hunt & Reffert (2024) Catalog Audit (N = {len(clusters)} clusters, "
          f"{sum(c['N_mem'] for c in clusters)} Gaia DR3 stars)")

    logA = np.array([c["logA"] for c in clusters])
    age_myr = np.array([c["age_myr"] for c in clusters])
    dist = np.array([c["dist"] for c in clusters])
    av = np.array([c["av"] for c in clusters])
    t_rh = np.array([c["t_rh"] for c in clusters])
    t_depl = np.array([c["t_depl"] for c in clusters])
    m_min = np.array([c["m_min"] for c in clusters])
    m_p05 = np.array([c["m_p05"] for c in clusters])
    m_G162 = np.array([c["m_G162"] for c in clusters])
    m_G180 = np.array([c["m_G180"] for c in clusters])

    r_da = spearmanr(logA, dist)
    r_tr = spearmanr(logA, age_myr / t_rh)
    n_below_05 = int(np.sum(m_min < 0.50))
    print(f"  Intrinsic Spearman(logAge50, dist50) = {r_da.statistic:+.3f} (p = {r_da.pvalue:.2e})")
    print(f"  Spearman(logAge50, Age/t_rh)         = {r_tr.statistic:+.3f} (p = {r_tr.pvalue:.2e})")
    print(f"  Clusters with m_min < 0.50 Msun      = {n_below_05}/{len(clusters)} ({100*n_below_05/len(clusters):.1f}%)")
    assert r_da.statistic > 0.55 and r_da.pvalue < 1e-35

    print("\n  Dynamical timescales by age bin (real HR24 clusters):")
    frac_depl_bins = []
    for lo, hi in [(6.5, 7.5), (7.5, 8.0), (8.0, 8.5), (8.5, 9.0), (9.0, 9.8)]:
        m = (logA >= lo) & (logA < hi)
        f_rh = 100.0 * np.mean(age_myr[m] > t_rh[m])
        f_dep = 100.0 * np.mean(age_myr[m] > t_depl[m])
        frac_depl_bins.append(f_dep)
        print(
            f"    logAge [{lo:.1f},{hi:.1f}) N={m.sum():3d}: med(d)={np.median(dist[m]):5.0f} pc, "
            f"med(t_rh)={np.median(t_rh[m]):5.1f} Myr, med(Age/t_rh)={np.median(age_myr[m]/t_rh[m]):4.2f}, "
            f"frac(Age>t_rh)={f_rh:5.1f}%, med(t_depl)={np.median(t_depl[m]):5.1f} Myr, frac(Age>t_depl)={f_dep:5.1f}%"
        )
    assert frac_depl_bins[0] < 5.0 and frac_depl_bins[3] > 85.0 and frac_depl_bins[4] > 95.0

    # Sensitivity to +/-0.15 dex age uncertainty
    rng_age = np.random.default_rng(123)
    age_pert = 10.0 ** (logA + rng_age.normal(0.0, 0.15, size=len(logA)) - 6.0)
    f_dep_old_pert = 100.0 * np.mean(age_pert[logA >= 8.5] > t_depl[logA >= 8.5])
    print(f"  Age-perturbation sensitivity (+/-0.15 dex Gaussian): frac(Age>t_depl | logAge>=8.5) = {f_dep_old_pert:.1f}%")

    # Showcase 4 clusters from 2603.23594 Fig. 4 (Fig2_0902.png)
    print("\n  Showcase clusters of 2603.23594 Fig. 4 (Fig2_0902.png; real HR24 catalog & real Gaia bins):")
    mb_2603 = {"Melotte_22": 0.40, "Theia_181": 0.74, "NGC_1912": 0.94, "NGC_6067": 1.28}
    g_at_mbs = []
    for name in ["Melotte_22", "Theia_181", "NGC_1912", "NGC_6067"]:
        c = [x for x in clusters if x["Name"] == name][0]
        ok_g = np.isfinite(c["gmed_all"])
        g_mb = float(np.interp(np.log10(mb_2603[name]), np.log10(c["mc_all"][ok_g]), c["gmed_all"][ok_g]))
        g_at_mbs.append(g_mb)
        rel = 1.0 / np.sqrt(c["obs_cnts"])
        mb_raw, _, _, _, _, _ = fit_bpl_exact(c["mc"], c["obs_cnts"] / c["dm"], rel)
        mb_ch, _, _, _, _, _ = fit_bpl_exact(c["mc"], chabrier05_single(c["mc"]), rel)
        mb_ms, _, _, _, _, _ = fit_bpl_exact(c["mc"], maschberger13_l3(c["mc"]), rel)
        print(
            f"    {name:11s}: d={c['dist']:6.1f} pc, AV={c['av']:.2f}, Age={c['age_myr']:5.1f} Myr (logA={c['logA']:.3f}), "
            f"m_min={c['m_min']:.3f}, m_max={c['m_max']:.2f} | m_b(2603)={mb_2603[name]:.2f} -> G(m_b)={g_mb:.2f} mag | "
            f"Raw={mb_raw:.2f}, UnivChab05={mb_ch:.2f}, UnivMaschL3={mb_ms:.2f}"
        )
    print(f"  Mean G(m_b) across all 4 Fig. 4 showcase clusters = {np.mean(g_at_mbs):.2f} +/- {np.std(g_at_mbs):.2f} mag")
    assert np.std(g_at_mbs) < 0.20

    # =========================================================================
    # PART 4: PMS FADING AT FIXED DISTANCE & FAILURE OF DISTANCE-ONLY GAM
    # =========================================================================
    print("\n[PART 4] Real-Data PMS Fading Proof & Failure of Distance-Only GAM")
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
            f"GAM(d) rho={r_gd.statistic:+.3f} (p={r_gd.pvalue:.2e}) | "
            f"GAM(log d) rho={r_gld.statistic:+.3f} (p={r_gld.pvalue:.2e})"
        )
        if "m_min" in label:
            assert r_gd.statistic > 0.25 and r_gd.pvalue < 1e-8
        if "m_p05" in label:
            assert r_gd.statistic > 0.18 and r_gd.pvalue < 1e-4

    # Fixed-distance, low-extinction slice: 400 <= d <= 900 pc, AV < 0.6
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
    print(f"  Fixed-distance PMS rise ([6.6-7.3] -> [8.3-8.8]): m_p05 +{pct_p05:.1f}%, m(G=18.0) +{pct_g18:.1f}% (then flat on ZAMS!)")
    assert pct_p05 > 60.0 and pct_g18 > 20.0

    # Real raw Gaia DR3 broken power-law fits passing Table 2 cuts
    raw_rows = []
    for c in clusters:
        if len(c["mc"]) < 7:
            continue
        dndm_obs = c["obs_cnts"] / c["dm"]
        mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl_exact(c["mc"], dndm_obs, 1.0 / np.sqrt(c["obs_cnts"]))
        if nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
            ok_g = np.isfinite(c["gmed_all"])
            g_mb = float(np.interp(np.log10(mb), np.log10(c["mc_all"][ok_g]), c["gmed_all"][ok_g]))
            raw_rows.append((c["logA"], c["dist"], c["m_p05"], mb, g_mb))
    raw_arr = np.array(raw_rows)
    r_raw_age = spearmanr(raw_arr[:, 0], raw_arr[:, 3])
    r_raw_p05 = spearmanr(raw_arr[:, 2], raw_arr[:, 3])
    r_raw_gam = spearmanr(raw_arr[:, 0], fit_gam_2d(raw_arr[:, 0], raw_arr[:, 1], raw_arr[:, 3]))
    print(
        f"\n  Real raw Gaia DR3 Kroupa fits passing Table 2 cuts (N={len(raw_arr)}): "
        f"RAW rho(age)={r_raw_age.statistic:+.3f} (p={r_raw_age.pvalue:.2e}), "
        f"GAM(d) rho={r_raw_gam.statistic:+.3f} (p={r_raw_gam.pvalue:.2e}), "
        f"rho(m_b_raw, m_p05)={r_raw_p05.statistic:+.3f} (p={r_raw_p05.pvalue:.2e}), "
        f"med G(m_b)={np.median(raw_arr[:,4]):.2f} IQR=[{np.percentile(raw_arr[:,4],25):.2f}, {np.percentile(raw_arr[:,4],75):.2f}]"
    )
    assert r_raw_p05.statistic > 0.85

    # =========================================================================
    # PART 5: STRICTLY UNIVERSAL IMF FORWARD MODEL ON ALL 458 REAL CLUSTERS
    # =========================================================================
    print("\n[PART 5] Strictly Universal IMF Forward Model on All 458 Real HR24 Clusters (ZERO IMF Variation)")

    def run_deterministic(imf_fn, depl_key):
        fin, loose = [], []
        for c in clusters:
            mc, obs_c = c["mc"], c["obs_cnts"]
            if len(mc) < 7:
                continue
            a1_L = 0.0 if depl_key is None else solve_a1_lamers13(c[depl_key], c["m_depl"], c["m_max"], imf_fn)
            dndm = imf_fn(mc) * (10.0 ** lamers13_delta(mc, a1_L, m_depl=c["m_depl"], flat_above=True))
            mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl_exact(mc, dndm, 1.0 / np.sqrt(obs_c))
            if not np.isfinite(mb):
                continue
            if nlo >= 1 and nhi >= 1 and (-5.0 < -a2_f < 5.0) and (-5.0 < -a1_f < 5.0) and sig_mb < 0.50:
                loose.append((c["logA"], c["dist"], mb, -a1_f, -a2_f))
            if nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
                fin.append((c["logA"], c["dist"], mb, -a1_f, -a2_f))
        return np.array(fin), np.array(loose)

    print("  5A. Deterministic real-Gaia-bin fits (Final & Looser Table 2 cuts):")
    for imf_label, imf_fn in [
        ("Chabrier05_single", chabrier05_single),
        ("Chabrier05_system", chabrier05_system),
        ("Maschberger13_L3", maschberger13_l3),
        ("Kroupa01", kroupa01),
    ]:
        for d_label, d_key in [
            ("NoDepl", None),
            ("Lamers13_W05", "lum_rat_w5"),
            ("Lamers13_W07", "lum_rat_w7"),
            ("Lamers05_disk", "lum_rat_disk"),
        ]:
            fin, loose = run_deterministic(imf_fn, d_key)
            r_raw = spearmanr(fin[:, 0], fin[:, 2])
            r_gam = spearmanr(fin[:, 0], fit_gam_2d(fin[:, 0], fin[:, 1], fin[:, 2]))
            r_a2 = spearmanr(fin[:, 0], fin[:, 4])
            r_rawL = spearmanr(loose[:, 0], loose[:, 2])
            r_gamL = spearmanr(loose[:, 0], fit_gam_2d(loose[:, 0], loose[:, 1], loose[:, 2]))
            print(
                f"    {imf_label:17s} | {d_label:13s} | Final N={len(fin):3d} raw={r_raw.statistic:+.3f} "
                f"GAM={r_gam.statistic:+.3f} (p={r_gam.pvalue:.1e}) ra2={r_a2.statistic:+.2f} | "
                f"Loose N={len(loose):3d} raw={r_rawL.statistic:+.3f} GAM={r_gamL.statistic:+.3f} (p={r_gamL.pvalue:.1e})"
            )
            if imf_label == "Chabrier05_single" and d_label in ("NoDepl", "Lamers13_W05", "Lamers05_disk"):
                assert r_gam.statistic > 0.65 and r_gam.pvalue < 1e-7

    print("\n  5B. Robustness across all 5 distance-correction methods (Chabrier05_single + Lamers13_W05):")
    fin_c5, _ = run_deterministic(chabrier05_single, "lum_rat_w5")
    la_c, ds_c, mb_c = fin_c5[:, 0], fin_c5[:, 1], fin_c5[:, 2]
    g_lin_lin = spearmanr(la_c, fit_gam_2d(la_c, ds_c, mb_c))
    g_lin_log = spearmanr(la_c, fit_gam_2d(la_c, np.log10(ds_c), mb_c))
    g_log_lin = spearmanr(la_c, 10.0 ** fit_gam_2d(la_c, ds_c, np.log10(mb_c)))
    g_log_log = spearmanr(la_c, 10.0 ** fit_gam_2d(la_c, np.log10(ds_c), np.log10(mb_c)))
    p_sp = partial_spearman(la_c, mb_c, ds_c)
    print(
        f"    N={len(fin_c5)}: GAM(mb,d)={g_lin_lin.statistic:+.3f} ({g_lin_lin.pvalue:.1e}) | "
        f"GAM(mb,logd)={g_lin_log.statistic:+.3f} ({g_lin_log.pvalue:.1e}) | "
        f"GAM(logmb,d)={g_log_lin.statistic:+.3f} ({g_log_lin.pvalue:.1e}) | "
        f"GAM(logmb,logd)={g_log_log.statistic:+.3f} ({g_log_log.pvalue:.1e}) | "
        f"PartialSpearman={p_sp.statistic:+.3f} ({p_sp.pvalue:.1e})"
    )
    assert min(g_lin_lin.statistic, g_lin_log.statistic, g_log_lin.statistic, g_log_log.statistic, p_sp.statistic) > 0.65

    print("\n  5C. 40-Realization Poisson Monte Carlo on All 458 Real HR24 Clusters (seed=20260324):")
    rng = np.random.default_rng(20260324)
    n_trials = 40
    for m_label, imf_fn, d_key in [
        ("Chabrier05_single + NoDepl", chabrier05_single, None),
        ("Chabrier05_single + Lamers13_W05", chabrier05_single, "lum_rat_w5"),
        ("Chabrier05_single + Lamers13_W07", chabrier05_single, "lum_rat_w7"),
        ("Chabrier05_single + Lamers05_disk", chabrier05_single, "lum_rat_disk"),
    ]:
        pre = []
        for c in clusters:
            mc, obs_c = c["mc"], c["obs_cnts"]
            if len(mc) < 7:
                continue
            a1_L = 0.0 if d_key is None else solve_a1_lamers13(c[d_key], c["m_depl"], c["m_max"], imf_fn)
            dndm = imf_fn(mc) * (10.0 ** lamers13_delta(mc, a1_L, m_depl=c["m_depl"], flat_above=True))
            pre.append((c["logA"], c["dist"], mc, obs_c, dndm))

        rhos_raw, rhos_gam, pvals_gam, ns_pass, rhos_a2, med_bins = [], [], [], [], [], []
        for _ in range(n_trials):
            rows_t = []
            for la_i, d_i, mc, obs_c, dndm in pre:
                k_draw = rng.poisson(obs_c)
                ok = k_draw >= 3
                if np.sum(ok) < 7:
                    continue
                dndm_n = dndm[ok] * (k_draw[ok] / obs_c[ok])
                mb, a1_f, a2_f, sig_mb, nlo, nhi = fit_bpl_exact(mc[ok], dndm_n, 1.0 / np.sqrt(k_draw[ok]))
                if nlo >= 3 and nhi >= 3 and (-2.85 < -a2_f < -1.9) and (-1.7 < -a1_f < 1.0) and sig_mb < 0.15:
                    rows_t.append((la_i, d_i, mb, -a1_f, -a2_f))
            arr = np.array(rows_t)
            la, ds, mb, sa1, sa2 = arr.T
            mbg = fit_gam_2d(la, ds, mb)
            rhos_raw.append(spearmanr(la, mb).statistic)
            rg = spearmanr(la, mbg)
            rhos_gam.append(rg.statistic)
            pvals_gam.append(rg.pvalue)
            rhos_a2.append(spearmanr(la, sa2).statistic)
            ns_pass.append(len(arr))
            med_bins.append([
                float(np.median(mbg[(la >= a) & (la < b)])) if np.any((la >= a) & (la < b)) else np.nan
                for a, b in [(6.7, 7.5), (7.5, 8.1), (8.1, 8.6), (8.6, 9.5)]
            ])
        mb_arr = np.array(med_bins)
        med_curve = [round(float(np.nanmedian(mb_arr[:, j])), 3) for j in range(4)]
        print(
            f"    {m_label:34s}: N_pass={np.median(ns_pass):5.1f} [{min(ns_pass)}-{max(ns_pass)}] | "
            f"RAW rho={np.median(rhos_raw):+.3f} | GAM rho={np.median(rhos_gam):+.3f} "
            f"(IQR [{np.percentile(rhos_gam,25):+.3f},{np.percentile(rhos_gam,75):+.3f}], med p={np.median(pvals_gam):.1e}, "
            f"frac p<1e-3={100*np.mean(np.array(pvals_gam)<1e-3):.0f}%) | rho(-a2)={np.median(rhos_a2):+.2f} | "
            f"GAM med={med_curve}"
        )
        if "disk" in m_label:
            assert np.median(rhos_gam) > 0.42 and np.mean(np.array(pvals_gam) < 1e-3) >= 0.80

    # =========================================================================
    # PART 6: COSMOLOGICAL TIMESCALE & CONVEXITY TEST ON 2603.23594 FIG. 3
    # =========================================================================
    print("\n[PART 6] Cosmological Timescale & Convexity Refutation of Cosmic T_SF(t) Evolution")
    # Planck 2018 (arXiv:1807.06209) flat LCDM: H0 = 67.4 km/s/Mpc, Om = 0.315, Ol = 0.685
    H0_gyr = 67.4 * 1e5 / 3.08567758e24 * (365.25 * 86400.0 * 1e9)
    t_H = 1.0 / H0_gyr
    Om, Ol = 0.315, 0.685

    def lookback_gyr(z):
        val, _ = quad(lambda zp: 1.0 / ((1.0 + zp) * np.sqrt(Om * (1.0 + zp) ** 3 + Ol)), 0.0, z)
        return t_H * val

    def z_of_t_gyr(t_gyr):
        return brentq(lambda z: lookback_gyr(z) - t_gyr, 0.0, 20.0)

    # Sub-pixel extracted running median of 2603.23594 Fig. 5 (Fig3_0220.png) right panel (selection-bias-corrected)
    fig3_key = [(7.00, 0.522), (7.50, 0.555), (8.00, 0.615), (8.20, 0.639), (8.50, 0.639), (9.00, 0.675), (9.20, 0.674)]
    for logA_k, mb_k in fig3_key:
        t_gyr = 10.0 ** (logA_k - 9.0)
        z_k = z_of_t_gyr(t_gyr)
        T_cmb = 2.7255 * (1.0 + z_k)
        T_sf = 20.0 * np.sqrt(mb_k / 0.50)  # Steinhardt+20b (arXiv:1909.12303)
        print(f"  logAge={logA_k:4.2f} (t={t_gyr:6.4f} Gyr, z={z_k:6.4f}, T_CMB={T_cmb:5.3f} K): m_b={mb_k:.3f} Msun -> T_SF={T_sf:5.2f} K")

    t1a, mb1a = 10.0 ** (7.0 - 9.0), 0.522
    t1b, mb1b = 10.0 ** (8.2 - 9.0), 0.639
    t2b, mb2b = 10.0 ** (9.2 - 9.0), 0.674
    T1a, T1b, T2b = [20.0 * np.sqrt(v / 0.50) for v in (mb1a, mb1b, mb2b)]
    dt1 = t1b - t1a
    dt2 = t2b - t1b
    r_mb1 = (mb1b - mb1a) / dt1
    r_mb2 = (mb2b - mb1b) / dt2
    r_T1 = (T1b - T1a) / dt1
    r_T2 = (T2b - T1b) / dt2
    r_cmb = 2.7255 * (z_of_t_gyr(t1b) - z_of_t_gyr(t1a)) / dt1
    rate_ratio = r_mb1 / r_mb2
    cmb_ratio = r_T1 / r_cmb
    print(f"\n  Interval 1 [10 -> 158 Myr, dt={dt1:.4f} Gyr]: dm_b/dt = {r_mb1:+.3f} Msun/Gyr, dT_SF/dt = {r_T1:+.2f} K/Gyr ({cmb_ratio:.1f}x dT_CMB/dt)")
    print(f"  Interval 2 [158 -> 1585 Myr, dt={dt2:.4f} Gyr = {dt2/dt1:.2f}x longer]: dm_b/dt = {r_mb2:+.4f} Msun/Gyr, dT_SF/dt = {r_T2:+.2f} K/Gyr")
    print(f"  Rate slowdown ratio (Interval 1 / Interval 2) = {rate_ratio:.1f}x (convexity inversion vs linear-in-t Galactic cooling!)")
    assert rate_ratio > 30.0 and cmb_ratio > 70.0

    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t_start:.1f}s (exit 0).")
    print("=" * 80)


if __name__ == "__main__":
    main()
