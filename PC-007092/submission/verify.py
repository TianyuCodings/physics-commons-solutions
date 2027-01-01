#!/usr/bin/env python3
"""
Verification script for PC-7092 (PC-007092) — Revision 1:
Globular cluster abundance and local environmental density in Local Volume
star-forming dwarf irregular galaxies (10^6 <= M_*/M_sun <= 10^9).

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
Loads sibling CSV catalogs via Path(__file__).resolve().parent (CWD-independent).
"""
import csv
import math
from pathlib import Path
import numpy as np
from scipy import optimize, special, stats

HERE = Path(__file__).resolve().parent

# Calibrated median R_e / (a_26 / 2) from 40 Georgiev+2009a galaxies with rp / rp.n
MED_RE_RATIO = 0.504
GL_X, GL_W = np.polynomial.legendre.leggauss(48)
GL_LOGW = np.log(GL_W)


def ffloat(x, default=np.nan):
    try:
        v = float(x)
        return v if math.isfinite(v) else default
    except Exception:
        return default


def angsep_arcmin(ra1, dec1, ra2, dec2):
    r1, d1, r2, d2 = map(math.radians, [ra1, dec1, ra2, dec2])
    c = max(-1.0, min(1.0, math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(r1 - r2)))
    return math.degrees(math.acos(c)) * 60.0


def load_lv_catalog():
    rows = []
    with (HERE / "lv_dirr_gc_catalog.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            for k in [
                "ra", "dec", "T_hoyer", "dist_mpc", "dm", "AV", "a26_arcmin", "ba",
                "re_g09_arcmin", "logM_hoyer", "elogM_hoyer", "logM_K", "MHI_ungc",
                "Theta1_H21", "Theta5_H21", "Theta10_H21",
                "Ti1_UNGC", "Ti5_UNGC", "Tij_UNGC",
            ]:
                r[k] = ffloat(r[k])
            for k in ["TT_ungc", "N_tot14", "N_blue", "N_g10_corr"]:
                r[k] = int(float(r[k])) if r[k] != "" else -99
            rows.append(r)
    return rows


def load_cluster_catalog():
    rows = []
    with (HERE / "cluster_dirr_seth2004.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            for k in ["T_hoyer", "logM_hoyer", "Theta1_H21", "Theta5_H21", "Theta10_H21", "BG_red", "C_tot"]:
                r[k] = ffloat(r[k])
            r["is_sf"] = int(r["is_sf"])
            r["N_obs"] = int(r["N_obs"])
            rows.append(r)
    return rows


def load_hoyer_nuc():
    rows = []
    with (HERE / "hoyer2021_nucleation_dwarfs.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            for k in [
                "T_hoyer", "TT_ungc", "logM_hoyer", "Theta1_H21", "Theta5_H21", "Theta10_H21",
                "Ti1_UNGC", "Ti5_UNGC", "Tij_UNGC",
            ]:
                r[k] = ffloat(r[k])
            r["Nuc"] = int(r["Nuc"])
            rows.append(r)
    return rows


def calc_completeness(r, mv_to=-7.30, sigma_gclf=1.10, kappa_gc=1.5):
    """Return (C_tot, f_mag, f_fov) for a Local Volume galaxy."""
    dm = r["dm"]
    av = r["AV"] if np.isfinite(r["AV"]) else 0.1
    surv = r["survey"]
    if surv in ("G08_ACS", "G09a_ACS"):
        # Worst-case ESO 223-09 (dm=29.06, AV=0.81) reaches 90% at MV=-4.50 -> V_lim=25.35
        mv_lim = 25.35 - dm - av
        f_mag = float(stats.norm.cdf((mv_lim - mv_to) / sigma_gclf))
        r_fov = 3.37 / math.sqrt(math.pi)  # 3.37' x 3.37' ACS
    elif surv == "S05_WFPC2":
        # Sharina+2005 600s WFPC2: complete to MV=-5.0 at D=5 Mpc (dm=28.5) -> V_lim=23.50
        mv_lim = 23.50 - dm - av
        f_mag = float(stats.norm.cdf((mv_lim - mv_to) / sigma_gclf))
        r_fov = math.sqrt(5.0 / math.pi)  # WFPC2 L-shaped ~5.0 arcmin^2
    elif surv == "LG_complete":
        f_mag = float(stats.norm.cdf((-4.5 - mv_to) / sigma_gclf))
        r_fov = 999.0
    else:  # Targeted_LV
        if r["name"] == "IC2574":
            return 23.0 / 27.0, 0.90, (23.0 / 27.0) / 0.90
        if r["name"] == "HolmII":
            return 0.95, 0.95, 1.00
        if r["name"] == "NGC5238":
            fm = float(stats.norm.cdf((-5.8 - mv_to) / sigma_gclf))
            return fm, fm, 1.00
        return 0.95, 0.95, 1.00

    if kappa_gc <= 0.0 or r_fov > 500.0:
        f_fov = 1.0
    else:
        re_am = r["re_g09_arcmin"] if np.isfinite(r["re_g09_arcmin"]) else MED_RE_RATIO * 0.5 * r["a26_arcmin"]
        ba = r["ba"] if np.isfinite(r["ba"]) else 0.6
        re_circ = re_am * math.sqrt(max(0.2, min(1.0, ba)))
        h_gc = (kappa_gc * re_circ) / 1.678347
        x = r_fov / h_gc
        f_fov = 1.0 - (1.0 + x) * math.exp(-x)
    if r["name"] == "NGC 247" and kappa_gc > 0.0:
        f_fov = 2.0 / 25.0  # Offset ACS pointing corrected in Georgiev+2010
    c_tot = max(0.05, min(1.0, f_mag * f_fov))
    return c_tot, f_mag, f_fov


# ---------------------- Statistical Models ---------------------- #

def nb2_nll(params, y, xM, th, C, bg, extra_X=None):
    a, b, g, log_alpha = params[0], params[1], params[2], params[3]
    eta = a + b * xM + g * th
    if extra_X is not None:
        eta = eta + extra_X @ params[4:]
    alpha = math.exp(max(-12.0, min(5.0, float(log_alpha))))
    lam = np.exp(np.clip(eta, -20.0, 20.0)) * C + bg
    r = 1.0 / alpha
    ll = (
        special.gammaln(y + r) - special.gammaln(r) - special.gammaln(y + 1.0)
        + r * np.log(r / (r + lam))
        + y * np.log(np.maximum(1e-30, lam) / (r + lam))
    )
    return -float(np.sum(ll))


def nb2_nll_and_grad(params, y, xM, th, C, bg, extra_X=None):
    a, b, g, log_alpha = params[0], params[1], params[2], params[3]
    eta = a + b * xM + g * th
    if extra_X is not None:
        eta = eta + extra_X @ params[4:]
    eta_c = np.clip(eta, -20.0, 20.0)
    mu_c = np.exp(eta_c) * C
    lam = np.maximum(1e-30, mu_c + bg)
    s_c = max(-12.0, min(5.0, float(log_alpha)))
    alpha = math.exp(s_c)
    r = 1.0 / alpha
    rp = r + lam
    ll = (
        special.gammaln(y + r) - special.gammaln(r) - special.gammaln(y + 1.0)
        + r * np.log(r / rp)
        + y * np.log(lam / rp)
    )
    nll = -float(np.sum(ll))
    d_eta = -(r * (y - lam) / (lam * rp)) * mu_c * ((eta > -20.0) & (eta < 20.0))
    d_r = special.digamma(y + r) - special.digamma(r) + np.log(r / rp) + (lam - y) / rp
    d_s = float(r * np.sum(d_r)) if (-12.0 < log_alpha < 5.0) else 0.0
    grad = [float(np.sum(d_eta)), float(np.dot(d_eta, xM)), float(np.dot(d_eta, th)), d_s]
    if extra_X is not None:
        grad.extend((extra_X.T @ d_eta).tolist())
    return nll, np.array(grad, float)


def num_hess_se(fn, x_hat, eps=1e-4):
    d = len(x_hat)
    H = np.zeros((d, d))
    f0 = fn(x_hat)
    for i in range(d):
        ei = np.zeros(d)
        ei[i] = eps
        H[i, i] = (fn(x_hat + ei) - 2.0 * f0 + fn(x_hat - ei)) / (eps ** 2)
        for j in range(i + 1, d):
            ej = np.zeros(d)
            ej[j] = eps
            H[i, j] = H[j, i] = (
                fn(x_hat + ei + ej) - fn(x_hat + ei - ej)
                - fn(x_hat - ei + ej) + fn(x_hat - ei - ej)
            ) / (4.0 * eps ** 2)
    try:
        cov = np.linalg.inv(H)
        return np.sqrt(np.maximum(0.0, np.diag(cov)))
    except Exception:
        return np.full(d, np.nan)


def fit_nb2(y, logM, th, C, bg=0.0, extra_X=None, profile_ci=True):
    xM = logM - 7.5
    bg_arr = np.full_like(y, bg, dtype=float) if np.isscalar(bg) else np.asarray(bg, float)
    ke = 0 if extra_X is None else extra_X.shape[1]

    def nll_grad_fix_g(p_sub, g_val):
        p_full = np.concatenate([[p_sub[0], p_sub[1], g_val, p_sub[2]], p_sub[3:]])
        val, gr = nb2_nll_and_grad(p_full, y, xM, th, C, bg_arr, extra_X)
        gr_sub = np.concatenate([[gr[0], gr[1], gr[3]], gr[4:]])
        return val, gr_sub

    res0 = optimize.minimize(nll_grad_fix_g, [0.0, 1.0, 0.0] + [0.0] * ke, args=(0.0,), method="BFGS", jac=True)
    p_start = np.concatenate([[res0.x[0], res0.x[1], 0.0, res0.x[2]], res0.x[3:]])
    res = optimize.minimize(nb2_nll_and_grad, p_start, args=(y, xM, th, C, bg_arr, extra_X), method="BFGS", jac=True)
    if res.fun > res0.fun:
        res = optimize.minimize(nb2_nll, p_start, args=(y, xM, th, C, bg_arr, extra_X), method="Nelder-Mead")
    p_hat = res.x
    nll_hat = res.fun
    lrt = max(0.0, 2.0 * (res0.fun - nll_hat))
    pval = float(stats.chi2.sf(lrt, df=1))
    se = num_hess_se(lambda p: nb2_nll(p, y, xM, th, C, bg_arr, extra_X), p_hat)

    ci95 = (np.nan, np.nan)
    u95_1s = np.nan
    if profile_ci and np.isfinite(se[2]) and se[2] > 0:
        p0_null = np.concatenate([[p_hat[0], p_hat[1], p_hat[3]], p_hat[4:]])
        g0 = p_hat[2]
        step = max(0.05, se[2])

        def solve_bound(delta_nll, direction):
            target = nll_hat + delta_nll

            def diff(gv):
                rp = optimize.minimize(nll_grad_fix_g, p0_null, args=(gv,), method="BFGS", jac=True)
                return rp.fun - target

            b = g0 + direction * 2.0 * step
            for _ in range(12):
                if diff(b) > 0:
                    break
                b += direction * step
            try:
                lo, hi = (b, g0) if direction < 0 else (g0, b)
                return float(optimize.brentq(diff, lo, hi, xtol=1e-4))
            except Exception:
                return float(g0 + direction * math.sqrt(2.0 * delta_nll) * se[2])

        ci_lo = solve_bound(0.5 * stats.chi2.ppf(0.95, df=1), -1.0)
        ci_hi = solve_bound(0.5 * stats.chi2.ppf(0.95, df=1), +1.0)
        u95_1s = solve_bound(0.5 * stats.chi2.ppf(0.90, df=1), +1.0)
        ci95 = (ci_lo, ci_hi)

    return {"p": p_hat, "se": se, "lrt": lrt, "pval": pval, "ci95": ci95, "u95_1s": u95_1s, "nll": nll_hat}


def fit_pln(y, logM, th, C, elogM=None, bg=0.0):
    xM = logM - 7.5
    eM = np.zeros_like(logM) if elogM is None else np.asarray(elogM, float)
    bg_arr = np.full_like(y, bg, dtype=float) if np.isscalar(bg) else np.asarray(bg, float)
    zero_bg = bool(np.all(bg_arr == 0.0))
    log_C = np.log(C)
    log_yfact = special.gammaln(y + 1.0)
    half_log_2pi = 0.5 * math.log(2.0 * math.pi)

    def nll(p):
        a, b, g, log_sig = p
        sig_int = math.exp(max(-6.0, min(2.0, float(log_sig))))
        sig = np.sqrt(sig_int ** 2 + (b * eM) ** 2)
        eta0 = np.clip(a + b * xM + g * th, -20.0, 20.0)
        muC = np.exp(eta0) * C
        # Mode-centered split Gauss-Legendre (48+48 nodes) handles large sig_eff (e.g. e_logM* > 1.5)
        z = np.zeros_like(y)
        for _ in range(15):
            m = muC * np.exp(np.clip(sig * z, -40.0, 40.0))
            if zero_bg:
                fp = y * sig - sig * m - z
                fpp = -(sig ** 2) * m - 1.0
            else:
                lam = m + bg_arr
                frac = m / np.maximum(1e-30, lam)
                fp = y * sig * frac - sig * m - z
                fpp = np.minimum((sig ** 2) * (y * frac * (1.0 - frac) - m) - 1.0, -0.5)
            dz = fp / fpp
            z = z - np.clip(dz, -5.0, 5.0)
            if np.max(np.abs(dz)) < 1e-11:
                break
        m_star = muC * np.exp(np.clip(sig * z, -40.0, 40.0))
        tau = 1.0 / np.sqrt((sig ** 2) * m_star + 1.0)
        L_left = np.full_like(y, 9.0)
        L_right = np.minimum(9.0, 12.0 * tau)
        z_L = (z - 0.5 * L_left)[:, None] + (0.5 * L_left)[:, None] * GL_X[None, :]
        z_R = (z + 0.5 * L_right)[:, None] + (0.5 * L_right)[:, None] * GL_X[None, :]
        lw_L = np.log(0.5 * L_left)[:, None] + GL_LOGW[None, :]
        lw_R = np.log(0.5 * L_right)[:, None] + GL_LOGW[None, :]
        zg = np.concatenate([z_L, z_R], axis=1)
        lwg = np.concatenate([lw_L, lw_R], axis=1)
        log_m = log_C[:, None] + eta0[:, None] + sig[:, None] * zg
        m_grid = np.exp(np.clip(log_m, -40.0, 40.0))
        if zero_bg:
            gv = y[:, None] * log_m - m_grid - log_yfact[:, None] - 0.5 * (zg ** 2) - half_log_2pi
        else:
            lam_g = np.maximum(1e-30, m_grid + bg_arr[:, None])
            gv = y[:, None] * np.log(lam_g) - lam_g - log_yfact[:, None] - 0.5 * (zg ** 2) - half_log_2pi
        return -float(np.sum(special.logsumexp(gv + lwg, axis=1)))

    r0 = optimize.minimize(lambda q: nll([q[0], q[1], 0.0, q[2]]), [0.0, 1.3, -0.2], method="BFGS")
    r0 = optimize.minimize(
        lambda q: nll([q[0], q[1], 0.0, q[2]]), r0.x, method="Nelder-Mead",
        options={"xatol": 1e-7, "fatol": 1e-7},
    )
    r1 = optimize.minimize(nll, [r0.x[0], r0.x[1], 0.0, r0.x[2]], method="BFGS")
    r1 = optimize.minimize(nll, r1.x, method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-7})
    lrt = max(0.0, 2.0 * (r0.fun - r1.fun))
    pv = float(stats.chi2.sf(lrt, df=1))
    se = num_hess_se(nll, r1.x)
    return {"p": r1.x, "se": se, "lrt": lrt, "pval": pv, "sig_int": math.exp(r1.x[3])}


def fit_hurdle(y, logM, th, C):
    xM = logM - 7.5
    yb = (y > 0).astype(float)

    # Part 1: completeness-offset complementary log-log P(Y>=1) = 1 - exp(-C * exp(eta))
    def nll_occ(p):
        a, b, g = p
        lam = np.exp(np.clip(a + b * xM + g * th, -20.0, 20.0)) * C
        p1 = -np.expm1(-lam)
        p0 = np.exp(-lam)
        return -float(np.sum(yb * np.log(np.maximum(1e-30, p1)) + (1.0 - yb) * np.log(np.maximum(1e-30, p0))))

    r1_0 = optimize.minimize(lambda q: nll_occ([q[0], q[1], 0.0]), [0.0, 1.0], method="BFGS")
    r1 = optimize.minimize(nll_occ, [r1_0.x[0], r1_0.x[1], 0.0], method="BFGS")
    lrt1 = max(0.0, 2.0 * (r1_0.fun - r1.fun))
    pv1 = float(stats.chi2.sf(lrt1, df=1))
    se1 = num_hess_se(nll_occ, r1.x)

    # Part 2: Zero-truncated NB2 on y > 0
    pos = y > 0
    yp, xMp, thp, Cp = y[pos], xM[pos], th[pos], C[pos]

    def nll_zt(p):
        a, b, g, log_alpha = p
        alpha = math.exp(max(-12.0, min(5.0, log_alpha)))
        lam = np.exp(np.clip(a + b * xMp + g * thp, -20.0, 20.0)) * Cp
        r = 1.0 / alpha
        ll_nb = (
            special.gammaln(yp + r) - special.gammaln(r) - special.gammaln(yp + 1.0)
            + r * np.log(r / (r + lam))
            + yp * np.log(np.maximum(1e-30, lam) / (r + lam))
        )
        p0 = (r / (r + lam)) ** r
        return -float(np.sum(ll_nb - np.log(np.maximum(1e-30, 1.0 - p0))))

    r2_0 = optimize.minimize(lambda q: nll_zt([q[0], q[1], 0.0, q[2]]), [0.5, 1.0, -0.5], method="BFGS")
    r2 = optimize.minimize(nll_zt, [r2_0.x[0], r2_0.x[1], 0.0, r2_0.x[2]], method="BFGS")
    lrt2 = max(0.0, 2.0 * (r2_0.fun - r2.fun))
    pv2 = float(stats.chi2.sf(lrt2, df=1))
    se2 = num_hess_se(nll_zt, r2.x)
    return {
        "occ_g": r1.x[2], "occ_se": se1[2], "occ_p": pv1,
        "pos_g": r2.x[2], "pos_se": se2[2], "pos_p": pv2, "n_pos": int(pos.sum()),
    }


def fit_logistic(y_bin, logM, th):
    xM = logM - 7.5

    def nll(p):
        eta = np.clip(p[0] + p[1] * xM + p[2] * th, -25.0, 25.0)
        return float(np.sum(np.logaddexp(0.0, eta) - y_bin * eta))

    r0 = optimize.minimize(lambda q: nll([q[0], q[1], 0.0]), [0.0, 1.0], method="BFGS")
    r1 = optimize.minimize(nll, [r0.x[0], r0.x[1], 0.0], method="BFGS")
    lrt = max(0.0, 2.0 * (r0.fun - r1.fun))
    pv = float(stats.chi2.sf(lrt, df=1))
    se = num_hess_se(nll, r1.x)
    return {"p": r1.x, "se": se, "lrt": lrt, "pval": pv}


def mass_stratified_perm(y, logM, th, C, n_perm=10000, seed=42):
    rng = np.random.default_rng(seed)
    yc = np.log((y / C) + 0.5)
    sl, ic = np.polyfit(logM, yc, 1)
    resid = yc - (sl * logM + ic)
    obs_rho, sp_p = stats.spearmanr(th, resid)
    obs_tau, kt_p = stats.kendalltau(th, resid)
    bins = np.digitize(logM, [6.5, 7.0, 7.5, 8.0, 8.5])
    strata = [np.where(bins == b)[0] for b in range(6) if np.any(bins == b)]
    rr = stats.rankdata(resid)
    rr -= rr.mean()
    rnorm = np.linalg.norm(rr)
    th_p = th.copy()
    ge = 0
    for _ in range(n_perm):
        for idx in strata:
            th_p[idx] = rng.permutation(th[idx])
        tr = stats.rankdata(th_p)
        tr -= tr.mean()
        rp = float(np.dot(tr, rr) / (np.linalg.norm(tr) * rnorm))
        if abs(rp) >= abs(obs_rho):
            ge += 1
    return float(obs_rho), float(sp_p), float(obs_tau), float(kt_p), float((ge + 1.0) / (n_perm + 1.0))


def bootstrap_nb2(y, logM, th, C, n_boot=1000, seed=123):
    rng = np.random.default_rng(seed)
    n = len(y)
    gs = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        try:
            r = fit_nb2(y[idx], logM[idx], th[idx], C[idx], profile_ci=False)
            if np.isfinite(r["p"][2]) and abs(r["p"][2]) < 5.0:
                gs.append(r["p"][2])
        except Exception:
            pass
    gs = np.array(gs)
    return float(np.percentile(gs, 2.5)), float(np.percentile(gs, 97.5)), float(np.std(gs))


def main():
    lv_rows = load_lv_catalog()
    cl_rows = load_cluster_catalog()
    nuc_rows = load_hoyer_nuc()

    # Compute baseline completeness
    for r in lv_rows:
        c, fm, ff = calc_completeness(r, mv_to=-7.30, sigma_gclf=1.10, kappa_gc=1.5)
        r["C_tot"], r["f_mag"], r["f_fov"] = c, fm, ff

    # ------------------------------------------------------------------
    # 1. Catalog Integrity & Deduplication Audit
    # ------------------------------------------------------------------
    print("=" * 78)
    print("1. CATALOG INTEGRITY, OVERLAP, AND COMPLETENESS CALIBRATION")
    print("=" * 78)
    n_dups = 0
    for i in range(len(lv_rows)):
        for j in range(i + 1, len(lv_rows)):
            if angsep_arcmin(lv_rows[i]["ra"], lv_rows[i]["dec"], lv_rows[j]["ra"], lv_rows[j]["dec"]) < 1.0:
                n_dups += 1
    assert n_dups == 0, f"Found {n_dups} duplicate coordinate pairs!"

    def sub_filt(tier="primary", classes=("dIrr", "Sm_Scd"), mmin=6.0, mmax=9.0, surveys=None, exclude=()):
        return [
            r for r in lv_rows
            if (not tier or r["sample_tier"] == tier)
            and (not classes or r["morph_class"] in classes)
            and (not surveys or r["survey"] in surveys)
            and (r["name"] not in exclude)
            and np.isfinite(r["logM_hoyer"])
            and mmin <= r["logM_hoyer"] <= mmax
        ]

    prim77 = sub_filt("primary", ("dIrr", "Sm_Scd"), 6.0, 9.0)
    prim72 = sub_filt("primary", ("dIrr",), 6.0, 9.0)
    acs50 = sub_filt("primary", ("dIrr", "Sm_Scd"), 6.0, 9.0, ("G08_ACS", "G09a_ACS"))
    prim89 = sub_filt("primary", ("dIrr", "Sm_Scd", "dTrans"), 6.0, 9.0)
    prim92 = sub_filt("primary", ("dIrr", "Sm_Scd", "dTrans", "tidal_dIrr"), 6.0, 9.0)
    targ6 = sub_filt("targeted_lv", ("dIrr", "Sm_Scd"), 6.0, 9.0)
    etg36 = sub_filt("etg_control", ("dSph_dE",), 6.0, 9.0)

    assert len(lv_rows) == 152
    assert len(prim77) == 77 and sum(r["N_tot14"] == 0 for r in prim77) == 34
    assert len(prim72) == 72 and sum(r["N_tot14"] == 0 for r in prim72) == 33
    assert len(acs50) == 50 and sum(r["N_tot14"] == 0 for r in acs50) == 21
    assert len(prim89) == 89 and len(prim92) == 92 and len(targ6) == 6 and len(etg36) == 36

    print(f"Total deduplicated LV galaxies in catalog : {len(lv_rows)} (0 sky duplicates)")
    print(f"Primary Unbiased dIrr+Sm (6<=logM*<=9)    : N={len(prim77)} (34 zero-GC, sum N14={sum(r['N_tot14'] for r in prim77)}, sum Nblue={sum(r['N_blue'] for r in prim77)})")
    print(f"Primary Strict Pure dIrr (6<=logM*<=9)    : N={len(prim72)} (33 zero-GC, sum N14={sum(r['N_tot14'] for r in prim72)}, sum Nblue={sum(r['N_blue'] for r in prim72)})")
    print(f"Homogeneous HST/ACS-Only dIrr+Sm (6-9)    : N={len(acs50)} (21 zero-GC, sum N14={sum(r['N_tot14'] for r in acs50)}, sum Nblue={sum(r['N_blue'] for r in acs50)})")
    print(f"Primary + dTrans / + Tidal / + Targeted   : N={len(prim89)} / {len(prim92)} / {len(prim77)+len(targ6)}")
    print(f"LV Early-Type Control dE/dSph (6-9)       : N={len(etg36)} (sum N14={sum(r['N_tot14'] for r in etg36)})")

    with (HERE / "overlap_acs_wfpc2_check.csv").open(newline="") as f:
        ov = list(csv.DictReader(f))
    assert len(ov) == 7
    print("ACS vs WFPC2 overlap (7 galaxies): 0.7<=(V-I)0<=1.4 filtering cuts Sharina U3755 32->16, KK65 1->0 (matches ACS=0)")

    # ------------------------------------------------------------------
    # 2. Primary Multi-Model Environmental Analysis (6 Density Metrics)
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("2. PRIMARY ENVIRONMENTAL DEPENDENCE (dIrr+Sm N=77, Pure dIrr N=72, ACS N=50)")
    print("=" * 78)
    prim_results = {}
    for sname, sub in [
        ("PRIMARY dIrr+Sm (N=77)", prim77),
        ("PRIMARY Pure dIrr (N=72)", prim72),
        ("ACS-ONLY dIrr+Sm (N=50)", acs50),
    ]:
        print(f"\n--- {sname} ---")
        for tcol in ["Theta1_H21", "Theta5_H21", "Theta10_H21", "Ti1_UNGC", "Ti5_UNGC", "Tij_UNGC"]:
            ss = [r for r in sub if np.isfinite(r[tcol])]
            y = np.array([r["N_tot14"] for r in ss], float)
            lm = np.array([r["logM_hoyer"] for r in ss], float)
            elm = np.array([r["elogM_hoyer"] for r in ss], float)
            th = np.array([r[tcol] for r in ss], float)
            C = np.array([r["C_tot"] for r in ss], float)

            nb = fit_nb2(y, lm, th, C)
            pln = fit_pln(y, lm, th, C, elogM=None)
            pln_eiv = fit_pln(y, lm, th, C, elogM=elm)
            hur = fit_hurdle(y, lm, th, C)
            rho, sp_p, tau, kt_p, perm_p = mass_stratified_perm(y, lm, th, C, n_perm=10000, seed=42)
            b0 = (th >= 0.0).astype(float)
            r0_bin = fit_nb2(y, lm, b0, C) if (b0.sum() >= 5 and (1 - b0).sum() >= 5) else None

            prim_results[(sname, tcol)] = (nb, pln, pln_eiv, hur, perm_p, r0_bin)
            assert not (nb["p"][2] > 0 and nb["pval"] < 0.05), f"Unexpected positive detection in {sname} {tcol}!"
            r0_str = (
                f"R(>=0/<0)={math.exp(r0_bin['p'][2]):.2f}[{math.exp(r0_bin['ci95'][0]):.2f},{math.exp(r0_bin['ci95'][1]):.2f}](p={r0_bin['pval']:.3f},n+={int(b0.sum())})"
                if r0_bin else "n+<5"
            )
            print(
                f"  {tcol:11s} (n={len(ss):2d}): NB2 g={nb['p'][2]:+.3f}+/-{nb['se'][2]:.3f} "
                f"Prof95%=[{nb['ci95'][0]:+.3f},{nb['ci95'][1]:+.3f}] U95_1s={nb['u95_1s']:+.3f} (p={nb['pval']:.4f}) "
                f"e^g={math.exp(nb['p'][2]):.2f}[{math.exp(nb['ci95'][0]):.2f},{math.exp(nb['ci95'][1]):.2f}]"
            )
            print(
                f"    PLN/EIV={pln['p'][2]:+.3f}(p={pln['pval']:.3f}) / {pln_eiv['p'][2]:+.3f}(p={pln_eiv['pval']:.3f},sig={pln_eiv['sig_int']:.2f}) | "
                f"Hurdle Occ={hur['occ_g']:+.3f}(p={hur['occ_p']:.3f}) Pos={hur['pos_g']:+.3f}(p={hur['pos_p']:.3f}) | "
                f"rho={rho:+.3f}(perm p={perm_p:.3f}) | {r0_str}"
            )

    nb_h10 = prim_results[("PRIMARY dIrr+Sm (N=77)", "Theta10_H21")][0]
    nb_ti1 = prim_results[("PRIMARY dIrr+Sm (N=77)", "Ti1_UNGC")][0]
    nb_tij = prim_results[("PRIMARY dIrr+Sm (N=77)", "Tij_UNGC")][0]
    assert abs(nb_h10["p"][2] - (-0.241)) < 0.005 and abs(nb_h10["ci95"][1] - 0.054) < 0.005
    assert abs(nb_ti1["p"][2] - (-0.062)) < 0.005 and abs(nb_ti1["ci95"][1] - 0.186) < 0.005
    assert abs(nb_tij["p"][2] - (+0.045)) < 0.005 and abs(nb_tij["ci95"][1] - 0.299) < 0.005

    # ------------------------------------------------------------------
    # 2B. Count-Choice & Targeted-Sample Bounds (Full Profile 95% CIs)
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("2B. ENVIRONMENTAL BOUNDS ACROSS LG COUNT CHOICES & TARGETED LV dIrrs")
    print("=" * 78)
    y_base = lambda r: r["N_tot14"]
    y_howell_A = lambda r: 11 if r["name"] == "NGC6822" else (9 if r["name"] == "IC0010" else (14 if r["name"] == "SMC" else r["N_tot14"]))
    y_howell_B = lambda r: 11 if r["name"] == "NGC6822" else (9 if r["name"] == "IC0010" else (1 if r["name"] == "SexB" else r["N_tot14"]))

    count_choices = [
        ("Baseline ancient LG (N=77)",                 prim77,         y_base),
        ("Howell+26 A: 6822=11,IC10=9,SMC=14 (N=77)",  prim77,         y_howell_A),
        ("Howell+26 B: 6822=11,IC10=9,SMC=1,SexB=1",   prim77,         y_howell_B),
        ("Baseline + Targeted LV dIrrs (N=83)",        prim77 + targ6, y_base),
        ("Howell+26 A + Targeted LV dIrrs (N=83)",     prim77 + targ6, y_howell_A),
        ("Howell+26 B + Targeted LV dIrrs (N=83)",     prim77 + targ6, y_howell_B),
    ]
    cc_results = {}
    for tcol in ["Theta1_H21", "Theta5_H21", "Theta10_H21", "Ti1_UNGC", "Ti5_UNGC", "Tij_UNGC"]:
        print(f"\n  [{tcol}]")
        gs, ci_los, ci_his, u1s = [], [], [], []
        for clbl, sub_c, yf in count_choices:
            ss = [r for r in sub_c if np.isfinite(r[tcol])]
            rf = fit_nb2(
                np.array([yf(r) for r in ss], float),
                np.array([r["logM_hoyer"] for r in ss], float),
                np.array([r[tcol] for r in ss], float),
                np.array([r["C_tot"] for r in ss], float),
                profile_ci=True,
            )
            cc_results[(clbl, tcol)] = rf
            gs.append(rf["p"][2])
            ci_los.append(rf["ci95"][0])
            ci_his.append(rf["ci95"][1])
            u1s.append(rf["u95_1s"])
            assert not (rf["p"][2] > 0 and rf["pval"] < 0.05)
            print(
                f"    {clbl:43s} (n={len(ss):2d}): g={rf['p'][2]:+.3f}+/-{rf['se'][2]:.3f} "
                f"Prof95%=[{rf['ci95'][0]:+.3f},{rf['ci95'][1]:+.3f}] U95_1s={rf['u95_1s']:+.3f} "
                f"e^g={math.exp(rf['p'][2]):.2f}[{math.exp(rf['ci95'][0]):.2f},{math.exp(rf['ci95'][1]):.2f}] (p={rf['pval']:.4f})"
            )
        print(
            f"    --> Union across 6 count choices: g in [{min(gs):+.3f}, {max(gs):+.3f}], "
            f"95% CI union [{min(ci_los):+.3f}, {max(ci_his):+.3f}] (e^g<={math.exp(max(ci_his)):.2f}x/dex), "
            f"max U95_1s={max(u1s):+.3f} ({math.exp(max(u1s)):.2f}x/dex)"
        )

    nb_howA_h10 = cc_results[("Howell+26 A: 6822=11,IC10=9,SMC=14 (N=77)", "Theta10_H21")]
    assert abs(nb_howA_h10["p"][2] - (-0.045)) < 0.005
    assert abs(nb_howA_h10["ci95"][0] - (-0.279)) < 0.005 and abs(nb_howA_h10["ci95"][1] - (+0.198)) < 0.005

    # Nonparametric 1000-draw bootstrap for PRIMARY (N=77) + Howell+26 A (Theta10_H21)
    print("\nBootstrap (1,000 resamples) for PRIMARY dIrr+Sm (N=77) & Howell+26 A:")
    for tcol in ["Theta1_H21", "Theta10_H21", "Ti1_UNGC", "Ti5_UNGC", "Tij_UNGC"]:
        ss = [r for r in prim77 if np.isfinite(r[tcol])]
        blo, bhi, bsd = bootstrap_nb2(
            np.array([r["N_tot14"] for r in ss], float),
            np.array([r["logM_hoyer"] for r in ss], float),
            np.array([r[tcol] for r in ss], float),
            np.array([r["C_tot"] for r in ss], float),
            n_boot=1000, seed=123,
        )
        print(f"  Baseline  {tcol:11s}: Boot SD={bsd:.3f}, 95%CI=[{blo:+.3f}, {bhi:+.3f}] -> e^g=[{math.exp(blo):.2f}, {math.exp(bhi):.2f}]")
    blo_h, bhi_h, bsd_h = bootstrap_nb2(
        np.array([y_howell_A(r) for r in prim77], float),
        np.array([r["logM_hoyer"] for r in prim77], float),
        np.array([r["Theta10_H21"] for r in prim77], float),
        np.array([r["C_tot"] for r in prim77], float),
        n_boot=1000, seed=123,
    )
    print(f"  Howell+26A Theta10_H21: Boot SD={bsd_h:.3f}, 95%CI=[{blo_h:+.3f}, {bhi_h:+.3f}] -> e^g=[{math.exp(blo_h):.2f}, {math.exp(bhi_h):.2f}]")

    # ------------------------------------------------------------------
    # 3. Survey Fixed Effects, Background Modeling, & 21-Variant Grid
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("3. SURVEY FIXED EFFECTS, BACKGROUND MODEL, & 21-VARIANT SYSTEMATIC GRID")
    print("=" * 78)
    y77 = np.array([r["N_tot14"] for r in prim77], float)
    lm77 = np.array([r["logM_hoyer"] for r in prim77], float)
    C77 = np.array([r["C_tot"] for r in prim77], float)
    X_surv = np.column_stack([
        np.array([1.0 if r["survey"] == "S05_WFPC2" else 0.0 for r in prim77]),
        np.array([1.0 if r["survey"] == "LG_complete" else 0.0 for r in prim77]),
    ])
    for tcol in ["Theta10_H21", "Ti1_UNGC", "Tij_UNGC"]:
        ok = np.array([np.isfinite(r[tcol]) for r in prim77])
        th = np.array([r[tcol] for r in prim77], float)
        rf = fit_nb2(y77[ok], lm77[ok], th[ok], C77[ok], extra_X=X_surv[ok], profile_ci=False)
        print(f"  Survey-FE ({tcol:11s}): g={rf['p'][2]:+.3f}+/-{rf['se'][2]:.3f} (p={rf['pval']:.4f}) | d_WFPC2={rf['p'][4]:+.3f}+/-{rf['se'][4]:.3f}, d_LG={rf['p'][5]:+.3f}+/-{rf['se'][5]:.3f}")
        assert abs(rf["p"][4]) < rf["se"][4], "WFPC2 survey offset should be consistent with zero after re-filtering!"

    is_hst = np.array([1.0 if r["survey"] in ("G08_ACS", "G09a_ACS", "S05_WFPC2") else 0.0 for r in prim77])
    for b_val in [0.15, 0.30]:
        rh = fit_nb2(y77, lm77, np.array([r["Theta10_H21"] for r in prim77]), C77, bg=b_val * is_hst, profile_ci=False)
        ru = fit_nb2(y77, lm77, np.array([r["Ti1_UNGC"] for r in prim77]), C77, bg=b_val * is_hst, profile_ci=False)
        print(f"  Fixed bg={b_val:.2f}/HST-field: Theta10_H21 g={rh['p'][2]:+.3f}+/-{rh['se'][2]:.3f} (p={rh['pval']:.4f}) | Ti1_UNGC g={ru['p'][2]:+.3f}+/-{ru['se'][2]:.3f} (p={ru['pval']:.4f})")

    for tcol in ["Theta10_H21", "Ti1_UNGC"]:
        th = np.array([r[tcol] for r in prim77], float)
        res_bg = optimize.minimize(
            lambda p: nb2_nll(p[:4], y77, lm77 - 7.5, th, C77, math.exp(p[4]) * is_hst),
            [0.0, 1.3, 0.0, 0.0, -2.0], method="BFGS",
        )
        print(f"  Free MLE b_HST ({tcol:11s}): b_HST={math.exp(res_bg.x[4]):.3f}/field, g={res_bg.x[2]:+.3f}, beta={res_bg.x[1]:.2f}")

    # Full 21-variant systematic grid WITH profile 95% CIs
    sys_specs = [
        ("GCLF Bright/Narrow (-7.5, 1.0)",           prim77,         y_base, lambda r: r["logM_hoyer"], lambda r: calc_completeness(r, -7.5, 1.0, 1.5)[0]),
        ("GCLF Faint/Wide (-7.1, 1.2)",              prim77,         y_base, lambda r: r["logM_hoyer"], lambda r: calc_completeness(r, -7.1, 1.2, 1.5)[0]),
        ("FOV kappa=0.0 (no FOV corr)",              prim77,         y_base, lambda r: r["logM_hoyer"], lambda r: calc_completeness(r, -7.3, 1.1, 0.0)[0]),
        ("FOV kappa=1.0 (R_GC=1.0 Re)",              prim77,         y_base, lambda r: r["logM_hoyer"], lambda r: calc_completeness(r, -7.3, 1.1, 1.0)[0]),
        ("FOV kappa=2.0 (R_GC=2.0 Re)",              prim77,         y_base, lambda r: r["logM_hoyer"], lambda r: calc_completeness(r, -7.3, 1.1, 2.0)[0]),
        ("FOV kappa=2.5 (R_GC=2.5 Re)",              prim77,         y_base, lambda r: r["logM_hoyer"], lambda r: calc_completeness(r, -7.3, 1.1, 2.5)[0]),
        ("G10 published spatial-corr N_g10 (f_mag)", prim77,         lambda r: r["N_g10_corr"], lambda r: r["logM_hoyer"], lambda r: r["f_mag"]),
        ("Clean Blue GCs 0.7<=(V-I)0<=1.0",          prim77,         lambda r: r["N_blue"], lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("UNGC K-band Mass Scale (logM_K)",          prim77,         y_base, lambda r: r["logM_K"], lambda r: r["C_tot"]),
        ("Howell+26 A (6822=11,IC10=9,SMC=14)",      prim77,         y_howell_A, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("Howell+26 B (6822=11,IC10=9,SMC=1,SexB=1)",prim77,         y_howell_B, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("Wide mass 5.5<=logM*<=9.5 (dIrr+Sm)",      sub_filt("primary", ("dIrr", "Sm_Scd"), 5.5, 9.5), y_base, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("Wide mass 6.0-10.3 (+LMC,N247,N4605)",     sub_filt("primary", ("dIrr", "Sm_Scd"), 6.0, 10.5), y_base, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("Primary + dTrans (6-9)",                   prim89,         y_base, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("Primary + dTrans + M81 Tidal (6-9)",       prim92,         y_base, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("ACS + WFPC2 only (No LG, 6-9)",            sub_filt("primary", ("dIrr", "Sm_Scd"), 6.0, 9.0, ("G08_ACS", "G09a_ACS", "S05_WFPC2")), y_base, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("No SMC (6-9)",                             sub_filt("primary", ("dIrr", "Sm_Scd"), 6.0, 9.0, exclude=("SMC",)), y_base, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("No Starbursts (no E269-58,IC10,N5237)",    sub_filt("primary", ("dIrr", "Sm_Scd"), 6.0, 9.0, exclude=("ESO 269-58", "IC0010", "NGC 5237")), y_base, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("Extended (+Targeted LV, 6-9)",             prim77 + targ6, y_base, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("Extended + Howell+26 A (N=83)",            prim77 + targ6, y_howell_A, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
        ("Extended + Howell+26 B (N=83)",            prim77 + targ6, y_howell_B, lambda r: r["logM_hoyer"], lambda r: r["C_tot"]),
    ]
    print("  21-variant systematic grid (n = Theta10&Ti1 / Tij_UNGC):")
    sys_g = {"Theta10_H21": [], "Ti1_UNGC": [], "Tij_UNGC": []}
    sys_ci_hi = {"Theta10_H21": [], "Ti1_UNGC": [], "Tij_UNGC": []}
    sys_ci_lo = {"Theta10_H21": [], "Ti1_UNGC": [], "Tij_UNGC": []}
    for label, sub_l, yf, mf, cf in sys_specs:
        parts = []
        n_by = {}
        for tcol in ["Theta10_H21", "Ti1_UNGC", "Tij_UNGC"]:
            ss = [r for r in sub_l if np.isfinite(r[tcol]) and np.isfinite(mf(r))]
            n_by[tcol] = len(ss)
            rf = fit_nb2(
                np.array([yf(r) for r in ss], float),
                np.array([mf(r) for r in ss], float),
                np.array([r[tcol] for r in ss], float),
                np.array([cf(r) for r in ss], float),
                profile_ci=True,
            )
            sys_g[tcol].append(rf["p"][2])
            sys_ci_lo[tcol].append(rf["ci95"][0])
            sys_ci_hi[tcol].append(rf["ci95"][1])
            parts.append(f"{tcol[:4]}:{rf['p'][2]:+.3f}[{rf['ci95'][0]:+.3f},{rf['ci95'][1]:+.3f}](p={rf['pval']:.3f})")
        print(f"  {label:43s} (n={n_by['Theta10_H21']:2d}/{n_by['Tij_UNGC']:2d}): " + " | ".join(parts))

    assert max(sys_g["Theta10_H21"]) < 0.0, "All 21 systematic point estimates on Theta10_H21 are <= 0!"
    assert max(sys_ci_hi["Theta10_H21"]) < 0.21
    assert max(sys_g["Ti1_UNGC"]) < 0.08 and min(sys_g["Ti1_UNGC"]) > -0.15
    assert max(sys_g["Tij_UNGC"]) < 0.13 and min(sys_g["Tij_UNGC"]) > -0.05
    print(
        f"  21-variant point envelope : Theta10=[{min(sys_g['Theta10_H21']):+.3f}, {max(sys_g['Theta10_H21']):+.3f}] | "
        f"Ti1=[{min(sys_g['Ti1_UNGC']):+.3f}, {max(sys_g['Ti1_UNGC']):+.3f}] | "
        f"Tij=[{min(sys_g['Tij_UNGC']):+.3f}, {max(sys_g['Tij_UNGC']):+.3f}]"
    )
    print(
        f"  21-variant 95%CI envelope : Theta10=[{min(sys_ci_lo['Theta10_H21']):+.3f}, {max(sys_ci_hi['Theta10_H21']):+.3f}] | "
        f"Ti1=[{min(sys_ci_lo['Ti1_UNGC']):+.3f}, {max(sys_ci_hi['Ti1_UNGC']):+.3f}] | "
        f"Tij=[{min(sys_ci_lo['Tij_UNGC']):+.3f}, {max(sys_ci_hi['Tij_UNGC']):+.3f}]"
    )

    print("\nLeave-one-out influence, Mass x Environment interaction, and 80%-power MDE (N=77):")
    for tcol in ["Theta10_H21", "Ti1_UNGC", "Tij_UNGC"]:
        ss = [r for r in prim77 if np.isfinite(r[tcol])]
        yy = np.array([r["N_tot14"] for r in ss], float)
        mm = np.array([r["logM_hoyer"] for r in ss], float)
        tt = np.array([r[tcol] for r in ss], float)
        cc = np.array([r["C_tot"] for r in ss], float)
        loo = []
        for i in range(len(ss)):
            m_idx = np.arange(len(ss)) != i
            rf = fit_nb2(yy[m_idx], mm[m_idx], tt[m_idx], cc[m_idx], profile_ci=False)
            loo.append((rf["p"][2], ss[i]["name"]))
        loo.sort()
        r_int = fit_nb2(yy, mm, (mm - 7.5) * tt, cc, extra_X=tt[:, None], profile_ci=False)
        se_g = prim_results[("PRIMARY dIrr+Sm (N=77)", tcol)][0]["se"][2]
        mde = 2.8016 * se_g
        print(f"  {tcol:11s}: LOO=[{loo[0][0]:+.3f} (-{loo[0][1]}), {loo[-1][0]:+.3f} (-{loo[-1][1]})] | M*Th={r_int['p'][2]:+.3f}+/-{r_int['se'][2]:.3f}(p={r_int['pval']:.3f}) | 80%-MDE |g|={mde:.3f}/dex ({math.exp(mde):.2f}x)")

    # ------------------------------------------------------------------
    # 4. External Extensions: Virgo/Fornax Cluster dIrrs & LV ETG Control
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("4. CLUSTER dIrr EXTENSION (SETH+2004) & LV EARLY-TYPE CONTROL (dE/dSph)")
    print("=" * 78)
    sf_cl = [c for c in cl_rows if c["is_sf"] == 1 and 6.0 <= c["logM_hoyer"] <= 9.0]
    all_seth = [c for c in cl_rows if c["name"] != "NGC 1427A"]
    assert len(sf_cl) == 8 and len(all_seth) == 11
    for label, cl_l, yf_lv in [
        ("LV Baseline (N=77) + 8 SF Virgo/Fornax dIrrs (6-9)", sf_cl, y_base),
        ("LV Howell+26 A (N=77) + 8 SF Virgo/Fornax dIrrs",    sf_cl, y_howell_A),
        ("LV Baseline (N=77) + all 11 Seth+04 dIrrs (6-9.3)",  all_seth, y_base),
        ("LV Baseline (N=77) + 8 SF Seth+04 + NGC 1427A",      sf_cl + [c for c in cl_rows if c["name"] == "NGC 1427A"], y_base),
    ]:
        yc = np.array([yf_lv(r) for r in prim77] + [c["N_obs"] for c in cl_l], float)
        lmc = np.array([r["logM_hoyer"] for r in prim77] + [c["logM_hoyer"] for c in cl_l], float)
        thc = np.array([r["Theta10_H21"] for r in prim77] + [c["Theta10_H21"] for c in cl_l], float)
        Cc = np.array([r["C_tot"] for r in prim77] + [c["C_tot"] for c in cl_l], float)
        bgc = np.array([0.0] * len(prim77) + [c["BG_red"] for c in cl_l], float)
        is_c = np.array([0.0] * len(prim77) + [1.0] * len(cl_l), float)
        rc = fit_nb2(yc, lmc, thc, Cc, bg=bgc)
        rs = fit_nb2(yc, lmc, is_c, Cc, bg=bgc)
        print(f"  {label}:")
        print(f"    Continuous Theta10: g={rc['p'][2]:+.3f}+/-{rc['se'][2]:.3f} Prof95%=[{rc['ci95'][0]:+.3f},{rc['ci95'][1]:+.3f}] (p={rc['pval']:.4f}) | Cluster/LV={math.exp(rs['p'][2]):.2f}x [{math.exp(rs['ci95'][0]):.2f},{math.exp(rs['ci95'][1]):.2f}] (p={rs['pval']:.4f})")

    for tcol in ["Theta10_H21", "Ti1_UNGC"]:
        re_f = fit_nb2(
            np.array([r["N_tot14"] for r in etg36], float),
            np.array([r["logM_hoyer"] for r in etg36], float),
            np.array([r[tcol] for r in etg36], float),
            np.array([r["C_tot"] for r in etg36], float),
        )
        print(f"  LV ETG Control (N=36, {tcol:11s}): g={re_f['p'][2]:+.3f}+/-{re_f['se'][2]:.3f} Prof95%=[{re_f['ci95'][0]:+.3f},{re_f['ci95'][1]:+.3f}] (p={re_f['pval']:.4f})")
    comb = [(r, 0.0) for r in prim77] + [(r, 1.0) for r in etg36]
    yc = np.array([r["N_tot14"] for r, _ in comb], float)
    lmc = np.array([r["logM_hoyer"] for r, _ in comb], float)
    Cc = np.array([r["C_tot"] for r, _ in comb], float)
    ise = np.array([e for _, e in comb], float)
    rm = fit_nb2(yc, lmc, ise, Cc)
    thc10 = np.array([r["Theta10_H21"] for r, _ in comb], float)
    rint = fit_nb2(yc, lmc, ise * thc10, Cc, extra_X=np.column_stack([ise, thc10]), profile_ci=False)
    print(f"  Morphology contrast ETG/dIrr (N=113): {math.exp(rm['p'][2]):.2f}x [{math.exp(rm['ci95'][0]):.2f},{math.exp(rm['ci95'][1]):.2f}] (p={rm['pval']:.4f}) | Slope diff g_ETG-g_dIrr (Theta10)={rint['p'][2]:+.3f}+/-{rint['se'][2]:.3f} (p={rint['pval']:.4f})")

    # ------------------------------------------------------------------
    # 5. Hoyer+2021 Nucleation Audit (Nucleation-Blind Morphology Cuts)
    #    & Analytic Thinned-NB2 GC-Inspiral Test
    # ------------------------------------------------------------------
    print("\n" + "=" * 78)
    print("5. HOYER+2021 NUCLEATION AUDIT (MORPHOLOGY-ONLY, NUCLEATION-BLIND)")
    print("   & THINNED-NB2 GC-INSPIRAL CONSISTENCY TEST")
    print("=" * 78)
    lv_nuc = [r for r in nuc_rows if r["env"] == "LV"]

    # 5A. Set-difference audit between Hoyer+21 T>=7 (N=320) and UNGC TT>=7 (N=303)
    s320 = {r["name"]: r for r in lv_nuc if np.isfinite(r["T_hoyer"]) and r["T_hoyer"] >= 7.0}
    s303 = {r["name"]: r for r in lv_nuc if np.isfinite(r["TT_ungc"]) and r["TT_ungc"] >= 7.0}
    inter_names = set(s320) & set(s303)
    drop_names = set(s320) - set(s303)
    add_names = set(s303) - set(s320)
    assert len(s320) == 320 and len(s303) == 303
    assert len(inter_names) == 274 and len(drop_names) == 46 and len(add_names) == 29
    assert len(s320) - len(drop_names) + len(add_names) == len(s303)

    d_le0 = [s320[n] for n in drop_names if np.isfinite(s320[n]["TT_ungc"]) and s320[n]["TT_ungc"] <= 0.0]
    d_1to6 = [s320[n] for n in drop_names if np.isfinite(s320[n]["TT_ungc"]) and 0.0 < s320[n]["TT_ungc"] < 7.0]
    d_nan = [s320[n] for n in drop_names if not np.isfinite(s320[n]["TT_ungc"])]
    a_le0 = [s303[n] for n in add_names if np.isfinite(s303[n]["T_hoyer"]) and s303[n]["T_hoyer"] <= 0.0]
    a_1to6 = [s303[n] for n in add_names if np.isfinite(s303[n]["T_hoyer"]) and 0.0 < s303[n]["T_hoyer"] < 7.0]
    a_nan = [s303[n] for n in add_names if not np.isfinite(s303[n]["T_hoyer"])]
    assert len(d_le0) == 23 and len(d_1to6) == 1 and len(d_nan) == 22
    assert len(a_le0) == 11 and len(a_1to6) == 18 and len(a_nan) == 0
    assert not np.isfinite(s320["dw1240-1118"]["TT_ungc"]), "dw1240-1118 has no UNGC type in table"

    print("Set-difference accounting: LV H21 T>=7 (N=320) vs LV UNGC TT>=7 (N=303):")
    print(f"  Intersection (T>=7 & TT>=7) : {len(inter_names)}")
    print(
        f"  Dropped from N=320 ({len(drop_names):2d})      : "
        f"{len(d_le0)} UNGC TT<=0 (nuc={sum(r['Nuc'] for r in d_le0)}, non-nuc={sum(1 - r['Nuc'] for r in d_le0)}), "
        f"{len(d_1to6)} with 0<TT<7 (NGC4618, nuc={sum(r['Nuc'] for r in d_1to6)}), "
        f"{len(d_nan)} UNGC-unmatched TT=NaN (nuc={sum(r['Nuc'] for r in d_nan)}, non-nuc={sum(1 - r['Nuc'] for r in d_nan)}; incl. dw1240-1118)"
    )
    print(
        f"  Added to N=303 ({len(add_names):2d})          : "
        f"{len(a_le0)} with H21 T<=0 (nuc={sum(r['Nuc'] for r in a_le0)}), "
        f"{len(a_1to6)} with 0<T<7 (nuc={sum(r['Nuc'] for r in a_1to6)}), "
        f"{len(a_nan)} with T=NaN"
    )

    # 5B. Nucleation-blind morphology definitions (applied regardless of Nuc or Theta10)
    sub_h21_320 = [r for r in lv_nuc if np.isfinite(r["T_hoyer"]) and r["T_hoyer"] >= 7.0]
    sub_no_ttle0_297 = [r for r in sub_h21_320 if not (np.isfinite(r["TT_ungc"]) and r["TT_ungc"] <= 0.0)]
    sub_both_gt0_275 = [r for r in sub_h21_320 if np.isfinite(r["TT_ungc"]) and r["TT_ungc"] > 0.0]
    sub_inter_274 = [r for r in sub_h21_320 if np.isfinite(r["TT_ungc"]) and r["TT_ungc"] >= 7.0]
    sub_ungc_303 = [r for r in lv_nuc if np.isfinite(r["TT_ungc"]) and r["TT_ungc"] >= 7.0]
    sub_ungc_308 = [r for r in lv_nuc if np.isfinite(r["TT_ungc"]) and r["TT_ungc"] > 0.0]
    sub_all_t7_341 = [r for r in nuc_rows if np.isfinite(r["T_hoyer"]) and r["T_hoyer"] >= 7.0]
    sub_all_t7_318 = [r for r in sub_all_t7_341 if not (r["env"] == "LV" and np.isfinite(r["TT_ungc"]) and r["TT_ungc"] <= 0.0)]
    sub_lv_etg_h21 = [r for r in lv_nuc if np.isfinite(r["T_hoyer"]) and r["T_hoyer"] <= 0.0]
    sub_lv_etg_ungc = [r for r in lv_nuc if np.isfinite(r["TT_ungc"]) and r["TT_ungc"] <= 0.0]

    assert len(sub_no_ttle0_297) == 297 and len(sub_both_gt0_275) == 275 and len(sub_inter_274) == 274
    assert len(sub_ungc_303) == 303 and len(sub_ungc_308) == 308 and len(sub_all_t7_318) == 318
    assert len(sub_lv_etg_h21) == 94 and len(sub_lv_etg_ungc) == 74

    print("\nLogistic nucleation regressions (controlling for logM*, nucleation-blind morphology cuts):")
    nuc_fits = {}
    for label, sub_n, tcol in [
        ("LV raw H21 T>=7 (Theta10)",                sub_h21_320,      "Theta10_H21"),
        ("LV H21 T>=7 minus TT<=0 (Theta10)",        sub_no_ttle0_297, "Theta10_H21"),
        ("LV H21 T>=7 & UNGC TT>0 (Theta10)",        sub_both_gt0_275, "Theta10_H21"),
        ("LV H21 T>=7 & UNGC TT>=7 (Theta10)",       sub_inter_274,    "Theta10_H21"),
        ("LV UNGC TT>=7 [320-46+29] (Theta10)",      sub_ungc_303,     "Theta10_H21"),
        ("LV UNGC TT>0 (Theta10)",                   sub_ungc_308,     "Theta10_H21"),
        ("LV H21 T>=7 & UNGC TT>0 (Ti1_UNGC)",       [r for r in sub_both_gt0_275 if np.isfinite(r["Ti1_UNGC"])], "Ti1_UNGC"),
        ("LV H21 T>=7 & UNGC TT>=7 (Ti1_UNGC)",      [r for r in sub_inter_274 if np.isfinite(r["Ti1_UNGC"])], "Ti1_UNGC"),
        ("LV UNGC TT>=7 (Ti1_UNGC)",                 [r for r in sub_ungc_303 if np.isfinite(r["Ti1_UNGC"])], "Ti1_UNGC"),
        ("LV+F+V raw H21 T>=7 (Theta10)",            sub_all_t7_341,   "Theta10_H21"),
        ("LV+F+V H21 T>=7 minus LV TT<=0 (Theta10)", sub_all_t7_318,   "Theta10_H21"),
        ("LV Early-types H21 T<=0 (Theta10)",        sub_lv_etg_h21,   "Theta10_H21"),
        ("LV Early-types UNGC TT<=0 (Theta10)",      sub_lv_etg_ungc,  "Theta10_H21"),
        ("LV+Fornax+Virgo ALL types (Theta10)",      nuc_rows,         "Theta10_H21"),
    ]:
        yn = np.array([r["Nuc"] for r in sub_n], float)
        lmn = np.array([r["logM_hoyer"] for r in sub_n], float)
        thn = np.array([r[tcol] for r in sub_n], float)
        fl = fit_logistic(yn, lmn, thn)
        nuc_fits[label] = (fl, float(yn.mean()), len(yn))
        n_lo, n_hi = int((thn < 0).sum()), int((thn >= 0).sum())
        k_lo, k_hi = int(yn[thn < 0].sum()), int(yn[thn >= 0].sum())
        f_lo = k_lo / n_lo if n_lo else np.nan
        f_hi = k_hi / n_hi if n_hi else np.nan
        print(
            f"  {label:42s}: N={len(yn):3d}, fn={yn.mean():.3f} "
            f"(<0:{k_lo:2d}/{n_lo:3d}={f_lo:.3f}, >=0:{k_hi:2d}/{n_hi:3d}={f_hi:.3f}) | "
            f"logit g={fl['p'][2]:+.3f}+/-{fl['se'][2]:.3f} (p={fl['pval']:.2e})"
        )

    # Every nucleation-blind UNGC-cleaned LV late-type subset shows no significant gradient (all p > 0.6)
    for k in [
        "LV H21 T>=7 minus TT<=0 (Theta10)",
        "LV H21 T>=7 & UNGC TT>0 (Theta10)",
        "LV H21 T>=7 & UNGC TT>=7 (Theta10)",
        "LV UNGC TT>=7 [320-46+29] (Theta10)",
        "LV UNGC TT>0 (Theta10)",
    ]:
        assert nuc_fits[k][0]["pval"] > 0.60, f"Expected null nucleation trend for {k}, got p={nuc_fits[k][0]['pval']}"

    # 5C. Analytic thinned-NB2 elasticity check & GC-inspiral consistency across count choices
    f_n0 = nuc_fits["LV H21 T>=7 minus TT<=0 (Theta10)"][1]  # 44/297 = 0.1481
    print(f"\nThinned-NB2 elasticity & GC-inspiral test (reference f_n0={f_n0:.4f} from N=297 H21 T>=7 minus TT<=0):")
    for clbl, nb_ref in [
        ("Baseline ancient LG (N=77)", nb_h10),
        ("Howell+26 A >=5Gyr LG (N=77)", nb_howA_h10),
    ]:
        alpha_hat = math.exp(nb_ref["p"][3])
        elast_analytic = (1.0 - (1.0 - f_n0) ** alpha_hat) / (alpha_hat * f_n0)
        lam0 = ((1.0 - f_n0) ** (-alpha_hat) - 1.0) / alpha_hat
        eps_fd = 1e-6
        fn_p = 1.0 - (1.0 + alpha_hat * lam0 * math.exp(+eps_fd)) ** (-1.0 / alpha_hat)
        fn_m = 1.0 - (1.0 + alpha_hat * lam0 * math.exp(-eps_fd)) ** (-1.0 / alpha_hat)
        elast_fd = (special.logit(fn_p) - special.logit(fn_m)) / (2.0 * eps_fd)
        assert abs(elast_analytic - elast_fd) < 1e-8, f"Elasticity identity mismatch: {elast_analytic} vs {elast_fd}"

        g_pred = elast_analytic * nb_ref["p"][2]
        se_pred = elast_analytic * nb_ref["se"][2]
        ci_pred = (elast_analytic * nb_ref["ci95"][0], elast_analytic * nb_ref["ci95"][1])
        print(
            f"  [{clbl}] alpha={alpha_hat:.3f}, E_analytic={elast_analytic:.6f} (E_fd={elast_fd:.6f}, diff<1e-8) -> "
            f"g_nuc_pred={g_pred:+.3f}+/-{se_pred:.3f}, 95%CI=[{ci_pred[0]:+.3f}, {ci_pred[1]:+.3f}]"
        )
        for k in [
            "LV+Fornax+Virgo ALL types (Theta10)",
            "LV Early-types H21 T<=0 (Theta10)",
            "LV H21 T>=7 minus TT<=0 (Theta10)",
            "LV H21 T>=7 & UNGC TT>=7 (Theta10)",
            "LV UNGC TT>=7 [320-46+29] (Theta10)",
        ]:
            obs_g = nuc_fits[k][0]["p"][2]
            obs_se = nuc_fits[k][0]["se"][2]
            z = (obs_g - g_pred) / math.sqrt(obs_se ** 2 + se_pred ** 2)
            p2 = float(2.0 * stats.norm.sf(abs(z)))
            print(f"    vs {k:40s}: obs={obs_g:+.3f}+/-{obs_se:.3f}, Z={z:+.2f}, p={p2:.4e}")

        # Assert key conclusions hold under BOTH baseline AND Howell+26 A count choices!
        z_all = (nuc_fits["LV+Fornax+Virgo ALL types (Theta10)"][0]["p"][2] - g_pred) / math.sqrt(
            nuc_fits["LV+Fornax+Virgo ALL types (Theta10)"][0]["se"][2] ** 2 + se_pred ** 2
        )
        z_etg = (nuc_fits["LV Early-types H21 T<=0 (Theta10)"][0]["p"][2] - g_pred) / math.sqrt(
            nuc_fits["LV Early-types H21 T<=0 (Theta10)"][0]["se"][2] ** 2 + se_pred ** 2
        )
        z_297 = abs(nuc_fits["LV H21 T>=7 minus TT<=0 (Theta10)"][0]["p"][2] - g_pred) / math.sqrt(
            nuc_fits["LV H21 T>=7 minus TT<=0 (Theta10)"][0]["se"][2] ** 2 + se_pred ** 2
        )
        z_303 = abs(nuc_fits["LV UNGC TT>=7 [320-46+29] (Theta10)"][0]["p"][2] - g_pred) / math.sqrt(
            nuc_fits["LV UNGC TT>=7 [320-46+29] (Theta10)"][0]["se"][2] ** 2 + se_pred ** 2
        )
        assert z_all > 3.0, f"Expected >3 sigma rejection vs global nucleation gradient under {clbl}, got Z={z_all}"
        assert z_etg > 2.2, f"Expected >2.2 sigma tension vs LV ETG nucleation under {clbl}, got Z={z_etg}"
        assert z_297 < 1.6 and z_303 < 1.5, f"Expected consistency with cleaned LV late-type nucleation under {clbl}"

    print("\nALL VERIFICATION CHECKS PASSED (exit 0).")


if __name__ == "__main__":
    main()
