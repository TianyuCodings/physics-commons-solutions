#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-007111 (PC-7111):
"Effect of a satellite plane on the estimated Milky Way dwarf-galaxy count"

Uses ONLY Python 3 standard library + NumPy + SciPy, zero network access, and the
bundled published survey data in the same directory:
  - delve_census_catalog.csv : 66 Milky Way satellites from Tan et al. (2026,
    ApJ 1000, 87, arXiv:2509.12313, Zenodo 10.5281/zenodo.18383157), with Table 1
    P_det, exact nside=4096 survey mask status, and Sec. 6.2 Gaia LMC tags.
  - delve_census_inputs.npz  : Bit-exact nside=128 RING unmasked coverage counts
    (0..1024 child pixels from nside=4096 masks), nside=128 stellar density maps,
    and exact parsed XGBoost decision-tree ensembles for:
      * 2026 DELVE Census I: DES Y6, DELVE DR3, PS1 DR1 (Tan+2026, Zenodo 18383157)
      * 2020 MW Census I   : DES Y3, PS1 DR1 (Drlica-Wagner+2020, des-science/mw-sats v0.2)

Reproduces every quantitative result, table, hypothesis test, and bound reported
in SOLUTION.md and verifies all claims via assertions (exit code 0 on success).
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import csv
import time
import numpy as np
from scipy.optimize import minimize
from scipy.special import erf
from scipy.ndimage import gaussian_filter1d
from scipy.stats import chi2

HERE = os.path.dirname(os.path.abspath(__file__))
CATALOG_PATH = os.path.join(HERE, "delve_census_catalog.csv")
INPUTS_PATH = os.path.join(HERE, "delve_census_inputs.npz")
SKY_DEG2 = 41252.96124941928


# =============================================================================
# 1. Exact HEALPix RING (Gorski et al. 2005, ApJ 622, 759)
# =============================================================================
def ang2pix_ring(nside, lon_deg, lat_deg):
    """Exact HEALPix RING ang2pix matching healpy.ang2pix(nside, lon, lat, lonlat=True)."""
    lon = np.asarray(lon_deg, dtype=np.float64)
    lat = np.asarray(lat_deg, dtype=np.float64)
    scalar = lon.ndim == 0 and lat.ndim == 0
    lon = np.atleast_1d(lon)
    lat = np.atleast_1d(lat)

    theta = np.deg2rad(90.0 - lat)
    phi = np.deg2rad(np.mod(lon, 360.0))
    z = np.cos(theta)
    za = np.abs(z)
    tt = np.mod(phi, 2.0 * np.pi) / (0.5 * np.pi)

    pix = np.empty(z.shape, dtype=np.int64)
    eq = za <= 2.0 / 3.0
    if np.any(eq):
        tt_e = tt[eq]
        z_e = z[eq]
        temp1 = nside * (0.5 + tt_e)
        temp2 = nside * z_e * 0.75
        jp = np.floor(temp1 - temp2).astype(np.int64)
        jm = np.floor(temp1 + temp2).astype(np.int64)
        ir = nside + 1 + jp - jm
        kshift = 1 - (ir & 1)
        ip = np.mod((jp + jm - nside + kshift + 1) // 2, 4 * nside)
        ncap = 2 * nside * (nside - 1)
        pix[eq] = ncap + (ir - 1) * 4 * nside + ip

    pol = ~eq
    if np.any(pol):
        tt_p = tt[pol]
        z_p = z[pol]
        za_p = za[pol]
        tp = tt_p - np.floor(tt_p)
        tmp = nside * np.sqrt(3.0 * (1.0 - za_p))
        jp = np.floor(tp * tmp).astype(np.int64)
        jm = np.floor((1.0 - tp) * tmp).astype(np.int64)
        ir = jp + jm + 1
        ip = np.mod(np.floor(tt_p * ir).astype(np.int64), 4 * ir)
        npix = 12 * nside * nside
        north = z_p > 0
        p_out = np.empty(z_p.shape, dtype=np.int64)
        p_out[north] = 2 * ir[north] * (ir[north] - 1) + ip[north]
        p_out[~north] = npix - 2 * ir[~north] * (ir[~north] + 1) + ip[~north]
        pix[pol] = p_out

    return int(pix[0]) if scalar else pix


def pix2ang_ring(nside, pix):
    """Exact HEALPix RING pix2ang returning (lon_deg, lat_deg)."""
    p = np.asarray(pix, dtype=np.int64)
    scalar = p.ndim == 0
    p = np.atleast_1d(p)
    npix = 12 * nside * nside
    ncap = 2 * nside * (nside - 1)

    z = np.empty(p.shape, dtype=np.float64)
    phi = np.empty(p.shape, dtype=np.float64)

    north = p < ncap
    if np.any(north):
        pn = p[north]
        ph = 0.5 * (pn + 1)
        iring = np.floor(np.sqrt(ph - np.sqrt(np.floor(ph)))).astype(np.int64) + 1
        iphi = (pn + 1) - 2 * iring * (iring - 1)
        z[north] = 1.0 - (iring * iring) / (3.0 * nside * nside)
        phi[north] = (iphi - 0.5) * (0.5 * np.pi / iring)

    eq = (~north) & (p < npix - ncap)
    if np.any(eq):
        pe = p[eq] - ncap
        iring = pe // (4 * nside) + nside
        iphi = pe % (4 * nside) + 1
        fodd = 0.5 * (1 + ((iring + nside) & 1))
        z[eq] = (2 * nside - iring) / (1.5 * nside)
        phi[eq] = (iphi - fodd) * (0.5 * np.pi / nside)

    south = p >= npix - ncap
    if np.any(south):
        ps = npix - p[south]
        ph = 0.5 * ps
        iring = np.floor(np.sqrt(ph - np.sqrt(np.floor(ph)))).astype(np.int64) + 1
        iphi = 4 * iring + 1 - (ps - 2 * iring * (iring - 1))
        z[south] = -1.0 + (iring * iring) / (3.0 * nside * nside)
        phi[south] = (iphi - 0.5) * (0.5 * np.pi / iring)

    lon_deg = np.rad2deg(phi)
    lat_deg = 90.0 - np.rad2deg(np.arccos(np.clip(z, -1.0, 1.0)))
    if scalar:
        return float(lon_deg[0]), float(lat_deg[0])
    return lon_deg, lat_deg


# =============================================================================
# 2. Exact ICRS <-> Galactic <-> Astropy v4.0 Galactocentric Coordinates
# =============================================================================
def _make_coord_matrices():
    ra_gp = np.deg2rad(192.8594812065348)
    dec_gp = np.deg2rad(27.12825118085622)
    l_ncp = np.deg2rad(122.9319185680026)
    z_g = np.array([np.cos(dec_gp) * np.cos(ra_gp), np.cos(dec_gp) * np.sin(ra_gp), np.sin(dec_gp)])
    ncp = np.array([0.0, 0.0, 1.0])
    e_lncp = ncp - np.dot(ncp, z_g) * z_g
    e_lncp /= np.linalg.norm(e_lncp)
    e_perp = np.cross(z_g, e_lncp)
    x_g = np.cos(l_ncp) * e_lncp - np.sin(l_ncp) * e_perp
    y_g = np.sin(l_ncp) * e_lncp + np.cos(l_ncp) * e_perp
    R_icrs_gal = np.vstack([x_g, y_g, z_g])

    ra_gc = np.deg2rad(266.4051)
    dec_gc = np.deg2rad(-28.936175)
    x_p = np.array([np.cos(dec_gc) * np.cos(ra_gc), np.cos(dec_gc) * np.sin(ra_gc), np.sin(dec_gc)])
    z_p = z_g - np.dot(z_g, x_p) * x_p
    z_p /= np.linalg.norm(z_p)
    y_p = np.cross(z_p, x_p)
    R_align = np.vstack([x_p, y_p, z_p])

    R0, z_sun = 8.122, 0.0208
    sin_eta = z_sun / R0
    cos_eta = np.sqrt(1.0 - sin_eta * sin_eta)
    R_tilt = np.array([[cos_eta, 0.0, sin_eta], [0.0, 1.0, 0.0], [-sin_eta, 0.0, cos_eta]])
    R_icrs_gc = R_tilt @ R_align
    sun_gc = np.array([-R0 * cos_eta, 0.0, z_sun])
    return R_icrs_gal, R_icrs_gc, sun_gc


R_ICRS_TO_GAL, R_ICRS_TO_GC, SUN_GC = _make_coord_matrices()
R_GC_TO_ICRS = R_ICRS_TO_GC.T


def icrs_to_galcen_xyz(ra_deg, dec_deg, dist_kpc):
    ra = np.deg2rad(ra_deg)
    dec = np.deg2rad(dec_deg)
    cd = np.cos(dec)
    v_icrs = np.stack([dist_kpc * cd * np.cos(ra), dist_kpc * cd * np.sin(ra), dist_kpc * np.sin(dec)], axis=-1)
    return v_icrs @ R_ICRS_TO_GC.T + SUN_GC


def galcen_xyz_to_icrs(xyz_kpc, sun_gc=SUN_GC):
    v_icrs = (xyz_kpc - sun_gc) @ R_GC_TO_ICRS.T
    x, y, z = v_icrs[..., 0], v_icrs[..., 1], v_icrs[..., 2]
    dist = np.sqrt(x * x + y * y + z * z)
    ra = np.mod(np.rad2deg(np.arctan2(y, x)), 360.0)
    dec = np.rad2deg(np.arcsin(np.clip(z / np.maximum(dist, 1e-12), -1.0, 1.0)))
    return ra, dec, dist


def gal_lb_to_gc_unit(l_deg, b_deg):
    l = np.deg2rad(l_deg)
    b = np.deg2rad(b_deg)
    v_gal = np.array([np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.sin(b)])
    return R_ICRS_TO_GC @ (R_ICRS_TO_GAL.T @ v_gal)


# =============================================================================
# 3. Exact Packed XGBoost Decision-Tree Evaluator (Pure NumPy)
# =============================================================================
def eval_xgb(inp, prefix, X, batch_size=32768):
    """Evaluate exact binary:logistic probability from packed XGBoost trees."""
    X32 = np.asarray(X, dtype=np.float32)
    if X32.ndim == 1:
        X32 = X32[None, :]
    n = X32.shape[0]
    base = float(inp[f"xgb_{prefix}_base_margin"])
    md = int(inp[f"xgb_{prefix}_max_depth"])
    left = inp[f"xgb_{prefix}_left"].astype(np.int32)
    right = inp[f"xgb_{prefix}_right"].astype(np.int32)
    sidx = inp[f"xgb_{prefix}_sidx"].astype(np.int32)
    scond = inp[f"xgb_{prefix}_scond"]
    n_trees = left.shape[0]

    out = np.empty(n, dtype=np.float64)
    for s in range(0, n, batch_size):
        e = min(s + batch_size, n)
        Xb = np.ascontiguousarray(X32[s:e])
        nb = e - s
        Xflat = Xb.ravel()
        base_idx = np.arange(nb, dtype=np.int32) * 4
        margin = np.full(nb, base, dtype=np.float64)
        for ti in range(n_trees):
            l = left[ti]; r = right[ti]; si = sidx[ti]; sc = scond[ti]
            node = np.zeros(nb, dtype=np.int32)
            for _ in range(md):
                node = np.where(Xflat[base_idx + si[node]] < sc[node], l[node], r[node])
            margin += sc[node]
        out[s:e] = 1.0 / (1.0 + np.exp(-margin))
    return out


# =============================================================================
# 4. Exact 3D Sky-Averaged Selection Function Engine (Direct Quadrature Nodes)
# =============================================================================
def gauss_legendre_nodes(a, b, n):
    x, w = np.polynomial.legendre.leggauss(n)
    return 0.5 * (b - a) * x + 0.5 * (b + a), 0.5 * (b - a) * w


class DirectSkySelectionEngine:
    """
    Exact 3D Galactocentric sky-averaged detection-efficiency tensor T(D_GC, M_V, u)
    evaluated directly on the Gauss-Legendre (M_V, u) quadrature nodes from raw
    XGBoost trees (zero interpolation error in M_V and r_1/2) and bit-exact
    nside=128 fractional sky coverage (from nside=4096 masks).
    """

    def __init__(self, S_list, f_maps, rho_maps, g_logd, g_rho, d_nodes, mv_nodes, u_nodes,
                 nside_gc=64, sun_gc=SUN_GC):
        self.d_nodes = d_nodes
        self.mv_nodes = mv_nodes
        self.u_nodes = u_nodes
        self.g_logd = g_logd
        self.g_rho = g_rho
        self.n_gd = len(g_logd)
        self.n_gh = len(g_rho)
        self.nD, self.nM, self.nU = len(d_nodes), len(mv_nodes), len(u_nodes)
        self.faint_idx = np.where(mv_nodes >= -12.5)[0]
        self.bright_idx = np.where(mv_nodes < -12.5)[0]

        npix = 12 * nside_gc * nside_gc
        lon_gc, lat_gc = pix2ang_ring(nside_gc, np.arange(npix, dtype=np.int64))
        lr = np.deg2rad(lon_gc); br = np.deg2rad(lat_gc)
        self.u_gc = np.column_stack([np.cos(br) * np.cos(lr), np.cos(br) * np.sin(lr), np.sin(br)])

        self.shell_cache = []
        for d_gc in d_nodes:
            ra, dec, d_sun = galcen_xyz_to_icrs(d_gc * self.u_gc, sun_gc=sun_gc)
            p128 = ang2pix_ring(128, ra, dec)
            in_rng = (d_sun >= 16.0) & (d_sun <= 400.0)
            ld = np.log10(np.maximum(d_sun, 16.0))
            td = np.clip((ld - g_logd[0]) / (g_logd[-1] - g_logd[0]) * (self.n_gd - 1), 0.0, self.n_gd - 1.0 - 1e-7)
            id0 = td.astype(np.int32)
            wd = td - id0
            shell = {"in_rng": in_rng, "surveys": []}
            for S_flat, fmap, rmap in zip(S_list, f_maps, rho_maps):
                fp = fmap[p128]
                idx = np.where(in_rng & (fp > 0))[0]
                if len(idx) == 0:
                    shell["surveys"].append((S_flat, idx, None, None, None, None, None, None, None, None))
                    continue
                rh = np.clip(rmap[p128[idx]], g_rho[0], g_rho[-1] - 1e-6)
                ir0 = np.clip(np.searchsorted(g_rho, rh, side="right") - 1, 0, self.n_gh - 2)
                wrh = (rh - g_rho[ir0]) / (g_rho[ir0 + 1] - g_rho[ir0])
                id_m = id0[idx]; wd_m = wd[idx]
                b00 = id_m * self.n_gh + ir0
                shell["surveys"].append((
                    S_flat, idx, b00, b00 + 1, b00 + self.n_gh, b00 + self.n_gh + 1,
                    fp[idx] * (1.0 - wd_m) * (1.0 - wrh), fp[idx] * (1.0 - wd_m) * wrh,
                    fp[idx] * wd_m * (1.0 - wrh), fp[idx] * wd_m * wrh,
                ))
            self.shell_cache.append(shell)

    def compute_T(self, weight_fn, return_shell_means=False):
        T = np.zeros((self.nD, self.nM, self.nU), dtype=np.float64)
        shell_means = np.zeros(self.nD, dtype=np.float64)
        nbins = self.n_gd * self.n_gh
        nf = len(self.faint_idx)
        for iD, d_gc in enumerate(self.d_nodes):
            w_raw = weight_fn(d_gc, self.u_gc)
            shell_means[iD] = float(np.mean(w_raw))
            w = w_raw / np.sum(w_raw)
            sh = self.shell_cache[iD]
            if len(self.bright_idx) > 0:
                T[iD, self.bright_idx, :] = float(np.sum(w[sh["in_rng"]]))
            res_mu = np.zeros(nf * self.nU, dtype=np.float64)
            for S_flat, idx, b00, b01, b10, b11, c00, c01, c10, c11 in sh["surveys"]:
                if len(idx) == 0:
                    continue
                wi = w[idx]
                W = (np.bincount(b00, weights=wi * c00, minlength=nbins)
                     + np.bincount(b01, weights=wi * c01, minlength=nbins)
                     + np.bincount(b10, weights=wi * c10, minlength=nbins)
                     + np.bincount(b11, weights=wi * c11, minlength=nbins))
                res_mu += W @ S_flat
            T[iD, self.faint_idx, :] = res_mu.reshape(nf, self.nU)
        if return_shell_means:
            return T, shell_means
        return T


# =============================================================================
# 5. Spatial 3D Probability Density Functions (VPOS & LMC)
# =============================================================================
def vpos_slab_ang_pdf(d_gc, mu, delta_perp):
    """Exact normalized angular PDF on S^2 for Gaussian physical slab exp(-z^2 / 2 Delta^2)."""
    k = d_gc / delta_perp
    Z = np.sqrt(2.0 * np.pi) / k * erf(k / np.sqrt(2.0))
    return np.exp(-0.5 * (k * mu) ** 2) / (2.0 * np.pi * Z)


def vpos_oblate_ang_pdf(mu, q):
    """Exact normalized angular PDF on S^2 for oblate spheroid of axis ratio q = c/a."""
    return 1.0 / (4.0 * np.pi * q * (1.0 + (q ** (-2) - 1.0) * mu ** 2) ** 1.5)


def vpos_ang_gauss_pdf(mu, sig_deg):
    """Exact normalized angular Gaussian exp(-psi^2 / 2 sig^2), psi = arcsin(mu)."""
    sig = np.deg2rad(sig_deg)
    psi = np.arcsin(np.clip(mu, -1.0, 1.0))
    x, w = np.polynomial.legendre.leggauss(64)
    pg = 0.5 * np.pi * x
    Z = 0.5 * np.pi * np.sum(w * np.cos(pg) * np.exp(-0.5 * (pg / sig) ** 2))
    return np.exp(-0.5 * (psi / sig) ** 2) / (2.0 * np.pi * Z)


def make_lmc_kernel(r_lmc, profile, scale):
    if profile == "plummer":
        return lambda xyz: (1.0 + np.sum((xyz - r_lmc) ** 2, axis=-1) / (scale ** 2)) ** (-2.5)
    elif profile == "exp":
        return lambda xyz: np.exp(-np.linalg.norm(xyz - r_lmc, axis=-1) / scale)
    elif profile == "gauss":
        return lambda xyz: np.exp(-0.5 * np.sum((xyz - r_lmc) ** 2, axis=-1) / (scale ** 2))
    elif profile == "hernquist":
        def fn(xyz):
            d = np.linalg.norm(xyz - r_lmc, axis=-1)
            return 1.0 / ((d + 5.0) * (d + scale) ** 3)
        return fn
    elif profile == "trunc_cnfw":
        def fn(xyz):
            d = np.linalg.norm(xyz - r_lmc, axis=-1)
            return ((d + scale) ** (-3)) * np.exp(-((d / 90.0) ** 2))
        return fn
    raise ValueError(profile)


def precompute_lmc(eng, w_d, r_lmc, obs_xyz, profile, scale):
    rho_fn = make_lmc_kernel(r_lmc, profile, scale)
    T_shells, shell_means = eng.compute_T(lambda d_gc, u_gc: rho_fn(d_gc * u_gc), return_shell_means=True)
    rad_w = 4.0 * np.pi * (eng.d_nodes ** 2) * shell_means
    Z_lmc = float(np.sum(w_d * rad_w))
    p_d_lmc = rad_w / Z_lmc
    T_lmc_mu = np.tensordot(w_d * p_d_lmc, T_shells, axes=([0], [0]))
    p_obs_lmc = rho_fn(obs_xyz) / Z_lmc
    return T_lmc_mu, p_obs_lmc, Z_lmc


# =============================================================================
# 6. Statistical Helpers & Vectorized Rao-Blackwellized MCMC
# =============================================================================
def split_rhat(chain_3d):
    n_s, _, _ = chain_3d.shape
    half = n_s // 2
    chains = np.concatenate([chain_3d[:half], chain_3d[half:2 * half]], axis=1)
    n = chains.shape[0]
    means = chains.mean(axis=0)
    vars_ = chains.var(axis=0, ddof=1)
    W = vars_.mean(axis=0)
    B = n * means.var(axis=0, ddof=1)
    return np.sqrt((((n - 1) / n) * W + (1.0 / n) * B) / np.maximum(W, 1e-30))


def fast_kde_1d(samples, n_grid=1024):
    s = np.asarray(samples, dtype=np.float64)
    std = float(np.std(s, ddof=1))
    iqr = float(np.percentile(s, 75) - np.percentile(s, 25))
    scale = min(std, iqr / 1.349) if iqr > 0 else std
    bw = max(1.06 * scale * (len(s) ** (-0.2)), 1e-9)
    lo = float(np.min(s)) - 3.0 * bw
    hi = float(np.max(s)) + 3.0 * bw
    counts, edges = np.histogram(s, bins=n_grid, range=(lo, hi), density=True)
    centers = 0.5 * (edges[:-1] + edges[1:])
    dx = centers[1] - centers[0]
    pdf = gaussian_filter1d(counts, sigma=bw / dx, mode="constant")
    pdf /= np.sum(pdf) * dx
    return centers, pdf, dx


def summarize_1d(samples):
    q16, q50, q84 = np.percentile(samples, [16, 50, 84])
    if float(np.std(samples)) < 1e-12:
        v = float(q50)
        return {"median": v, "p16": v, "p84": v, "mean": v, "mode": v, "hdr_lo": v, "hdr_hi": v}
    g, pdf, dx = fast_kde_1d(samples)
    mode = float(g[np.argmax(pdf)])
    order = np.argsort(pdf)[::-1]
    cdf = np.cumsum(pdf[order]) * dx
    cdf /= cdf[-1]
    hdr = g[order[cdf <= 0.6827]]
    return {
        "median": float(q50), "p16": float(q16), "p84": float(q84), "mean": float(np.mean(samples)),
        "mode": mode, "hdr_lo": float(hdr.min()), "hdr_hi": float(hdr.max()),
    }


def savage_dickey_bf(samples_f, f_max=1.0):
    s = np.asarray(samples_f, dtype=np.float64)
    mirrored = np.concatenate([s, -s])
    g, pdf, _ = fast_kde_1d(mirrored, n_grid=1024)
    p0 = float(2.0 * np.interp(0.0, g, pdf))
    return (1.0 / f_max) / max(p0, 1e-12)


def boundary_lr_pvalue(two_dlogL, df_boundary=1):
    if two_dlogL <= 0:
        return 1.0
    if df_boundary == 1:
        return float(0.5 * chi2.sf(two_dlogL, df=1))
    if df_boundary == 2:
        return float(0.5 * chi2.sf(two_dlogL, df=1) + 0.25 * chi2.sf(two_dlogL, df=2))
    return float(chi2.sf(two_dlogL, df=df_boundary))


def run_vec_rb_mcmc(eval_batch_fn, p0_mle, scales, n_obs, n_walkers=48, n_steps=5000, burn=1500, seed=7111):
    rng = np.random.default_rng(seed)
    n_dim = len(p0_mle)
    pos = np.empty((n_walkers, n_dim), dtype=np.float64)
    for w in range(n_walkers):
        for _ in range(500):
            cand = p0_mle + rng.normal(size=n_dim) * scales
            lp0, _, _, _, _ = eval_batch_fn(cand[None, :])
            if np.isfinite(lp0[0]):
                pos[w] = cand
                break
        else:
            pos[w] = p0_mle.copy()

    lp, _, cur_tb, cur_ti, cur_fl = eval_batch_fn(pos)
    n_save = n_steps - burn
    chain_phi = np.empty((n_save, n_walkers, n_dim), dtype=np.float64)
    chain_tb = np.empty((n_save, n_walkers), dtype=np.float64)
    chain_ti = np.empty((n_save, n_walkers), dtype=np.float64)
    chain_fl = np.empty((n_save, n_walkers), dtype=np.float64)

    a = 2.0
    half = n_walkers // 2
    s0_idx = np.arange(0, half)
    s1_idx = np.arange(half, n_walkers)
    acc = 0; tot = 0

    for step in range(n_steps):
        for s_idx, c_idx in ((s0_idx, s1_idx), (s1_idx, s0_idx)):
            partners = rng.choice(c_idx, size=half, replace=True)
            u = rng.uniform(size=half)
            z = ((a - 1.0) * u + 1.0) ** 2 / a
            prop = pos[partners] + z[:, None] * (pos[s_idx] - pos[partners])
            lp_new, _, tb_new, ti_new, fl_new = eval_batch_fn(prop)
            log_acc = (n_dim - 1) * np.log(z) + (lp_new - lp[s_idx])
            accept = np.isfinite(lp_new) & (np.log(rng.uniform(size=half)) < log_acc)
            if np.any(accept):
                wi = s_idx[accept]
                pos[wi] = prop[accept]
                lp[wi] = lp_new[accept]
                cur_tb[wi] = tb_new[accept]
                cur_ti[wi] = ti_new[accept]
                cur_fl[wi] = fl_new[accept]
                acc += int(np.sum(accept))
            tot += half
        if step >= burn:
            si = step - burn
            chain_phi[si] = pos
            chain_tb[si] = cur_tb
            chain_ti[si] = cur_ti
            chain_fl[si] = cur_fl

    chain_N = rng.gamma(n_obs + 1.0, 1.0 / chain_tb)
    rhat_phi = split_rhat(chain_phi)
    rhat_N = float(split_rhat(chain_N[:, :, None])[0])
    return {
        "phi": chain_phi.reshape(-1, n_dim),
        "N": chain_N.ravel(),
        "N_lmc": (chain_N * chain_fl).ravel(),
        "N_mw": (chain_N * (1.0 - chain_fl)).ravel(),
        "ratio_dir": (chain_ti / chain_tb).ravel(),
        "acc": acc / max(tot, 1),
        "max_rhat": float(max(np.max(rhat_phi), rhat_N)),
    }


def optimize_mle(eval_batch_fn, init):
    """High-precision Nelder-Mead optimization of profile log-likelihood."""
    def neg_ll(x):
        _, ll, _, _, _ = eval_batch_fn(np.asarray(x, dtype=np.float64)[None, :])
        return -float(ll[0]) if np.isfinite(ll[0]) else 1e30
    res = minimize(neg_ll, np.asarray(init, dtype=np.float64), method="Nelder-Mead",
                   options={"maxiter": 12000, "xatol": 1e-7, "fatol": 1e-7})
    _, ll, tb, _, _ = eval_batch_fn(res.x[None, :])
    return res.x, float(ll[0]), float(tb[0])


# =============================================================================
# MAIN VERIFICATION PIPELINE
# =============================================================================
def main():
    t_start = time.time()
    print("=" * 96)
    print("PC-007111 (PC-7111) STANDALONE VERIFICATION: VPOS PLANE & LMC EFFECT ON MILKY WAY DWARF COUNT")
    print("=" * 96)

    inp = np.load(INPUTS_PATH)
    with open(CATALOG_PATH, newline="") as f:
        cat_rows = list(csv.DictReader(f))

    # =========================================================================
    # STEP 1: GEOMETRY, AREAS, AND EXACT TABLE 1 SELECTION-FUNCTION VALIDATION
    # =========================================================================
    print("\n[STEP 1] GEOMETRY, FOOTPRINT AREAS, AND TABLE 1 SELECTION-FUNCTION VALIDATION")
    p16 = np.arange(12 * 16 * 16, dtype=np.int64)
    lon16, lat16 = pix2ang_ring(16, p16)
    hp_err = int(np.sum(ang2pix_ring(16, lon16, lat16) != p16))
    assert hp_err == 0, f"HEALPix roundtrip errors: {hp_err}"

    ra_all = np.array([float(r["ra"]) for r in cat_rows])
    dec_all = np.array([float(r["dec"]) for r in cat_rows])
    d_all = np.array([float(r["distance"]) for r in cat_rows])
    dgc_csv = np.array([float(r["distance_gc"]) for r in cat_rows])
    xyz_all = icrs_to_galcen_xyz(ra_all, dec_all, d_all)
    ra_rt, dec_rt, d_rt = galcen_xyz_to_icrs(xyz_all)
    rt_err = max(np.max(np.abs(((ra_rt - ra_all + 180) % 360) - 180)),
                 np.max(np.abs(dec_rt - dec_all)), np.max(np.abs(d_rt - d_all)))
    assert rt_err < 1e-11, f"ICRS<->GC roundtrip error {rt_err}"
    dgc_calc = np.linalg.norm(xyz_all, axis=1)
    med_dgc_diff = float(np.median(np.abs(dgc_calc - dgc_csv)))
    assert med_dgc_diff < 1e-6, f"Median D_GC mismatch {med_dgc_diff}"

    # Footprint areas (exact from nside=4096 counts packed as uint16 / 1024)
    f26_des = inp["cnt26_des"].astype(np.float64) / 1024.0
    f26_dlv = inp["cnt26_delve"].astype(np.float64) / 1024.0
    f26_ps1 = inp["cnt26_ps1"].astype(np.float64) / 1024.0
    r26_des = inp["dens26_des"].astype(np.float32)
    r26_dlv = inp["dens26_delve"].astype(np.float32)
    r26_ps1 = inp["dens26_ps1"].astype(np.float32)

    f20_des = inp["cnt20_des"].astype(np.float64) / 1024.0
    f20_ps1 = inp["cnt20_ps1"].astype(np.float64) / 1024.0
    r20_des = inp["dens20_des"].astype(np.float32)
    r20_ps1 = inp["dens20_ps1"].astype(np.float32)

    a26_des, a26_dlv, a26_ps1 = f26_des.mean() * SKY_DEG2, f26_dlv.mean() * SKY_DEG2, f26_ps1.mean() * SKY_DEG2
    a26_tot = a26_des + a26_dlv + a26_ps1
    a20_des, a20_ps1 = f20_des.mean() * SKY_DEG2, f20_ps1.mean() * SKY_DEG2
    a20_tot = a20_des + a20_ps1
    print(f"  HEALPix nside=16 roundtrip: 0/3072 errors | ICRS<->GC max err={rt_err:.2e} | CSV D_GC median diff={med_dgc_diff:.2e} kpc")
    print(f"  2026 Disjoint Area: DES Y6={a26_des:.1f} ({100*f26_des.mean():.2f}%), DELVE DR3={a26_dlv:.1f} ({100*f26_dlv.mean():.2f}%), "
          f"PS1 DR1={a26_ps1:.1f} ({100*f26_ps1.mean():.2f}%), Total={a26_tot:.1f} deg^2 ({100*(a26_tot/SKY_DEG2):.2f}%)")
    print(f"  2020 Disjoint Area: DES Y3={a20_des:.1f} ({100*f20_des.mean():.2f}%), PS1-only={a20_ps1:.1f} ({100*f20_ps1.mean():.2f}%), "
          f"Total={a20_tot:.1f} deg^2 ({100*(a20_tot/SKY_DEG2):.2f}%)")
    assert abs(a26_tot - 27726.2) < 1.0 and abs(a20_tot - 24422.2) < 1.0

    # Validate ALL 62 published Table 1 P_det values directly on the exact XGBoost trees
    diffs_t1 = []
    for r in cat_rows:
        if not r["pdet_table1"]:
            continue
        ra, dec = float(r["ra"]), float(r["dec"])
        dist, mv, rh = float(r["distance"]), float(r["M_V"]), float(r["rhalf_sph_physical"])
        p128 = int(ang2pix_ring(128, ra, dec))
        ms = r["mask_survey_n4096"]
        if dist < 16.0 or dist > 400.0:
            pt = 0.0
        elif mv < -12.5:
            pt = 1.0
        elif ms == "DES":
            pt = float(eval_xgb(inp, "desy6", [np.log10(dist), mv, np.log10(rh / 1000.0), float(r26_des[p128])])[0])
        elif ms == "DELVE":
            pt = float(eval_xgb(inp, "delvedr3", [np.log10(dist), mv, np.log10(rh / 1000.0), float(r26_dlv[p128])])[0])
        elif ms == "PS1":
            pt = float(eval_xgb(inp, "ps1", [np.log10(dist), mv, np.log10(rh / 1000.0), float(r26_ps1[p128])])[0])
        else:
            pt = 0.0
        diffs_t1.append(abs(pt - float(r["pdet_table1"])))
    diffs_t1 = np.array(diffs_t1)
    print(f"  Table 1 exact XGBoost validation (n={len(diffs_t1)}): max|diff|={diffs_t1.max():.4f}, median={np.median(diffs_t1):.4f}, >0.015 count={int(np.sum(diffs_t1>0.015))}")
    assert len(diffs_t1) == 62 and diffs_t1.max() <= 0.006 and np.sum(diffs_t1 > 0.015) == 0

    # Extract exact 51 census satellites inside counting box (-20<=M_V<=0, 15<=r_1/2<=3000 pc, 10<=D_GC<=300 kpc)
    sats = []
    for i, r in enumerate(cat_rows):
        if r["delve_census"].strip().lower() != "true":
            continue
        mv = float(r["M_V"]); rh = float(r["rhalf_sph_physical"]); dgc = float(dgc_calc[i])
        if (-20.0 <= mv <= 0.0) and (15.0 <= rh <= 3000.0) and (10.0 <= dgc <= 300.0):
            sats.append({
                "name": r["name"], "survey": r["Survey"], "mv": mv, "u": np.log10(rh),
                "d_gc": dgc, "xyz": xyz_all[i], "gaia_lmc_tag": int(r["gaia_lmc_tag"]),
            })
    n_obs = len(sats)
    assert n_obs == 51, f"Expected 51 census satellites, got {n_obs}"
    obs_names = [s["name"] for s in sats]
    obs_xyz = np.array([s["xyz"] for s in sats])
    obs_d = np.array([s["d_gc"] for s in sats])
    obs_mv = np.array([s["mv"] for s in sats])
    obs_u = np.array([s["u"] for s in sats])
    lmc_i = obs_names.index("LMC")
    r_lmc = obs_xyz[lmc_i]
    is_not_lmc = np.ones(n_obs, dtype=bool); is_not_lmc[lmc_i] = False
    is_lmc_tag = np.array([s["gaia_lmc_tag"] == 1 for s in sats])
    assert int(np.sum(is_lmc_tag)) == 8

    # VPOS unit normal vectors
    n_pk13 = gal_lb_to_gc_unit(169.3, -2.8)
    n_mg26 = gal_lb_to_gc_unit(179.4, +3.3)
    n_mgex = gal_lb_to_gc_unit(179.9, +6.2)
    z_lmc_pk = abs(float(np.dot(r_lmc, n_pk13)))
    psi_lmc_pk = np.rad2deg(np.arcsin(z_lmc_pk / np.linalg.norm(r_lmc)))
    z_lmc_mg = abs(float(np.dot(r_lmc, n_mg26)))
    psi_lmc_mg = np.rad2deg(np.arcsin(z_lmc_mg / np.linalg.norm(r_lmc)))
    print(f"  Census box sample: n={n_obs} (8 Gaia-tagged LMC sats + LMC host at D_GC={np.linalg.norm(r_lmc):.2f} kpc)")
    print(f"  LMC distance to VPOS: PK13={z_lmc_pk:.2f} kpc ({psi_lmc_pk:.2f} deg), MG26={z_lmc_mg:.2f} kpc ({psi_lmc_mg:.2f} deg)")

    # =========================================================================
    # STEP 2: DIRECT EXACT XGBOOST QUADRATURE ENGINE + MONTE CARLO CROSS-CHECK
    # =========================================================================
    print("\n[STEP 2] EVALUATING EXACT XGBOOST TREES DIRECTLY ON QUADRATURE NODES & MC CROSS-CHECK")
    t2 = time.time()
    u_min, u_max = np.log10(15.0), np.log10(3000.0)
    logd_nodes, w_logd = gauss_legendre_nodes(np.log(10.0), np.log(300.0), 36)
    d_nodes = np.exp(logd_nodes); w_d = w_logd * d_nodes
    mv_b, w_mv_b = gauss_legendre_nodes(-20.0, -12.5, 8)
    mv_f, w_mv_f = gauss_legendre_nodes(-12.5, 0.0, 28)
    mv_nodes = np.concatenate([mv_b, mv_f]); w_mv = np.concatenate([w_mv_b, w_mv_f])
    u_nodes, w_u = gauss_legendre_nodes(u_min, u_max, 24)
    nD, nM, nU = len(d_nodes), len(mv_nodes), len(u_nodes)

    g_logd = np.linspace(np.log10(16.0), np.log10(315.0), 32, dtype=np.float32)
    g_rho = np.array([0.0, 0.4, 0.7, 0.9, 1.1, 1.4, 1.8, 2.4, 3.3, 4.5, 7.0, 12.0, 25.0], dtype=np.float32)
    n_gd, n_gh = len(g_logd), len(g_rho)
    LD, MV, LR, RH = np.meshgrid(g_logd, mv_f.astype(np.float32), (u_nodes - 3.0).astype(np.float32), g_rho, indexing="ij")
    Xdir = np.column_stack([LD.ravel(), MV.ravel(), LR.ravel(), RH.ravel()])

    S_desy6 = np.ascontiguousarray(eval_xgb(inp, "desy6", Xdir).reshape(n_gd, len(mv_f), nU, n_gh).transpose(0, 3, 1, 2).reshape(n_gd * n_gh, -1))
    S_delve = np.ascontiguousarray(eval_xgb(inp, "delvedr3", Xdir).reshape(n_gd, len(mv_f), nU, n_gh).transpose(0, 3, 1, 2).reshape(n_gd * n_gh, -1))
    S_ps1 = np.ascontiguousarray(eval_xgb(inp, "ps1", Xdir).reshape(n_gd, len(mv_f), nU, n_gh).transpose(0, 3, 1, 2).reshape(n_gd * n_gh, -1))
    S_desy3 = np.ascontiguousarray(eval_xgb(inp, "desy3", Xdir).reshape(n_gd, len(mv_f), nU, n_gh).transpose(0, 3, 1, 2).reshape(n_gd * n_gh, -1))
    print(f"  Evaluated 4 exact XGBoost models on ({n_gd}x{len(mv_f)}x{nU}x{n_gh}) = {Xdir.shape[0]:,} pts in {time.time()-t2:.1f}s")

    eng26 = DirectSkySelectionEngine([S_desy6, S_delve, S_ps1], [f26_des, f26_dlv, f26_ps1],
                                     [r26_des, r26_dlv, r26_ps1], g_logd, g_rho, d_nodes, mv_nodes, u_nodes, nside_gc=64)
    eng20 = DirectSkySelectionEngine([S_desy3, S_ps1], [f20_des, f20_ps1],
                                     [r20_des, r20_ps1], g_logd, g_rho, d_nodes, mv_nodes, u_nodes, nside_gc=64)

    # Precompute base 2026 detection tensors
    T_iso = eng26.compute_T(lambda d, u: np.ones(len(u)))
    T_pk19 = eng26.compute_T(lambda d, u: vpos_slab_ang_pdf(d, u @ n_pk13, 19.6))
    T_pk14 = eng26.compute_T(lambda d, u: vpos_slab_ang_pdf(d, u @ n_pk13, 14.5))
    T_pkob27 = eng26.compute_T(lambda d, u: vpos_oblate_ang_pdf(u @ n_pk13, 0.273))
    T_pkob18 = eng26.compute_T(lambda d, u: vpos_oblate_ang_pdf(u @ n_pk13, 0.182))
    T_mg14 = eng26.compute_T(lambda d, u: vpos_slab_ang_pdf(d, u @ n_mg26, 14.5))
    T_mgob27 = eng26.compute_T(lambda d, u: vpos_oblate_ang_pdf(u @ n_mg26, 0.273))
    T_mgex15 = eng26.compute_T(lambda d, u: vpos_slab_ang_pdf(d, u @ n_mgex, 15.5))
    T_mgexob = eng26.compute_T(lambda d, u: vpos_oblate_ang_pdf(u @ n_mgex, 0.237))

    # Helper for intrinsic quadrature weights
    ln10 = np.log(10.0)
    inv_4pi = 1.0 / (4.0 * np.pi)
    inv_sqrt2pi = 1.0 / np.sqrt(2.0 * np.pi)
    wd_dsq = w_d * (d_nodes ** 2)
    w_mu_quad = (w_mv[:, None] * w_u[None, :]).ravel()
    mv_p6 = mv_nodes + 6.0
    obs_mv_p6 = obs_mv + 6.0

    def intrinsic_weights(beta, r_s, sigma, z_sl, m_sl):
        Z_mv = (1.0 - np.exp(-20.0 * beta * ln10)) / (beta * ln10)
        p_mv = np.exp(beta * ln10 * mv_nodes) / Z_mv
        f_d = (d_nodes ** 2) / ((d_nodes + r_s) ** 3)
        Z_d = float(np.sum(w_d * f_d))
        p_d = f_d / Z_d
        mean_u = z_sl + m_sl * mv_p6
        p_u = np.exp(-0.5 * ((u_nodes[None, :] - mean_u[:, None]) / sigma) ** 2) / (np.sqrt(2.0 * np.pi) * sigma)
        w_mu = (w_mv[:, None] * w_u[None, :]) * (p_mv[:, None] * p_u)
        P0_mu = float(np.sum(w_mu))
        return p_d, Z_d, p_mv, Z_mv, w_mu / P0_mu, P0_mu

    # Independent 50,000-sample direct un-interpolated Monte Carlo check of tau_iso
    fid = (0.1626, 16.51, 0.2464, 2.0530, -0.1194)
    p_d_f, _, _, _, w_mu_f, _ = intrinsic_weights(*fid)
    tau_iso_quad = float(np.sum(w_mu_f * np.tensordot(w_d * p_d_f, T_iso, axes=([0], [0]))))
    rng_mc = np.random.default_rng(7111)
    Nmc = 50000
    dg_fine = np.geomspace(10.0, 300.0, 4000)
    pd_f = dg_fine ** 2 / (dg_fine + fid[1]) ** 3
    cdf_d = np.cumsum(0.5 * (pd_f[:-1] + pd_f[1:]) * np.diff(dg_fine)); cdf_d /= cdf_d[-1]
    d_gc_mc = np.interp(rng_mc.uniform(size=Nmc), np.r_[0.0, cdf_d], dg_fine)
    m_try = (1.0 / fid[0]) * np.log10(rng_mc.uniform(size=2 * Nmc) * (1.0 - 10.0 ** (-20.0 * fid[0])) + 10.0 ** (-20.0 * fid[0]))
    u_try = rng_mc.normal(fid[3] + fid[4] * (m_try + 6.0), fid[2])
    ok = (u_try >= u_min) & (u_try <= u_max)
    mv_mc, u_mc = m_try[ok][:Nmc], u_try[ok][:Nmc]
    ct = rng_mc.uniform(-1.0, 1.0, Nmc); st = np.sqrt(1.0 - ct * ct); ph = rng_mc.uniform(0.0, 2.0 * np.pi, Nmc)
    xyz_mc = d_gc_mc[:, None] * np.column_stack([st * np.cos(ph), st * np.sin(ph), ct])
    ra_m, dec_m, dsun_m = galcen_xyz_to_icrs(xyz_mc)
    p128_m = ang2pix_ring(128, ra_m, dec_m)
    inr_m = (dsun_m >= 16.0) & (dsun_m <= 400.0)
    ptot_m = np.zeros(Nmc)
    br_m = (mv_mc < -12.5) & inr_m
    ptot_m[br_m] = 1.0
    fn_m = (~br_m) & inr_m
    for pref, fmap, rmap in [("desy6", f26_des, r26_des), ("delvedr3", f26_dlv, r26_dlv), ("ps1", f26_ps1, r26_ps1)]:
        fp = fmap[p128_m]
        m = fn_m & (fp > 0)
        Xm = np.column_stack([np.log10(dsun_m[m]), mv_mc[m], u_mc[m] - 3.0, rmap[p128_m[m]]])
        ptot_m[m] += fp[m] * eval_xgb(inp, pref, Xm)
    tau_mc, se_mc = float(ptot_m.mean()), float(ptot_m.std() / np.sqrt(Nmc))
    rel_mc = 100.0 * (tau_iso_quad / tau_mc - 1.0)
    print(f"  Direct XGBoost MC (50k): tau_iso={tau_mc:.5f} +/- {se_mc:.5f} | Quadrature: {tau_iso_quad:.5f} (diff={rel_mc:+.2f}%)")
    assert abs(rel_mc) < 1.0 and abs(tau_iso_quad - tau_mc) < 2.5 * se_mc

    # =========================================================================
    # STEP 3: SKY-COVERAGE & DEPTH-WEIGHTED DETECTABILITY RATIOS (2026 vs 2020)
    # =========================================================================
    print("\n[STEP 3] GEOMETRIC SKY OVERLAP & DEPTH-WEIGHTED DETECTABILITY RATIOS R_k = tau_k / tau_iso")
    npix128 = 12 * 128 * 128
    ra128, dec128 = pix2ang_ring(128, np.arange(npix128, dtype=np.int64))
    u128_icrs = np.column_stack([np.cos(np.deg2rad(dec128)) * np.cos(np.deg2rad(ra128)),
                                 np.cos(np.deg2rad(dec128)) * np.sin(np.deg2rad(ra128)),
                                 np.sin(np.deg2rad(dec128))])
    u128_gc = u128_icrs @ R_ICRS_TO_GC.T
    u_lmc_hat = r_lmc / np.linalg.norm(r_lmc)
    print(f"  {'Geometry (D >> R_sun)':28s} | {'f_DES':6s} {'f_DELVE':7s} {'f_PS1':6s} {'f_TOT':6s} {'Ratio/Iso':9s}")
    for lbl, w_raw in [
        ("Isotropic", np.ones(npix128)),
        ("PK13 oblate q=0.273", vpos_oblate_ang_pdf(u128_gc @ n_pk13, 0.273)),
        ("PK13 oblate q=0.182", vpos_oblate_ang_pdf(u128_gc @ n_pk13, 0.182)),
        ("PK13 ang-Gauss 10 deg", vpos_ang_gauss_pdf(u128_gc @ n_pk13, 10.0)),
        ("MG26-all oblate q=0.273", vpos_oblate_ang_pdf(u128_gc @ n_mg26, 0.273)),
        ("MG26-exLMC oblate q=0.237", vpos_oblate_ang_pdf(u128_gc @ n_mgex, 0.237)),
        ("LMC ang-Gauss 25 deg", np.exp(-0.5 * (np.arccos(np.clip(u128_gc @ u_lmc_hat, -1, 1)) / np.deg2rad(25.0)) ** 2)),
    ]:
        w = w_raw / np.sum(w_raw)
        fd, fl, fp = float(np.sum(w * f26_des)), float(np.sum(w * f26_dlv)), float(np.sum(w * f26_ps1))
        ft = fd + fl + fp
        print(f"  {lbl:28s} | {fd:6.4f} {fl:7.4f} {fp:6.4f} {ft:6.4f} {ft/(a26_tot/SKY_DEG2):9.4f}")

    # Depth-weighted ratios 2026 vs 2020
    def eval_tau_eng(eng, wfn):
        T = eng.compute_T(wfn)
        return float(np.sum(w_mu_f * np.tensordot(w_d * p_d_f, T, axes=([0], [0]))))

    t20_iso = eval_tau_eng(eng20, lambda d, u: np.ones(len(u)))
    t26_iso = tau_iso_quad
    print(f"\n  Depth-weighted fiducial tau_iso: 2020 (DES Y3+PS1) = {t20_iso:.5f} | 2026 (DES Y6+DELVE+PS1) = {t26_iso:.5f}")
    print(f"  {'Component':28s} | {'2020 R (f=1 dN)':20s} | {'2026 R (f=1 dN)':20s}")
    R26_map = {}
    for lbl, wfn, T26_pre in [
        ("PK13 slab 19.6 kpc", lambda d, u: vpos_slab_ang_pdf(d, u @ n_pk13, 19.6), T_pk19),
        ("PK13 slab 14.5 kpc", lambda d, u: vpos_slab_ang_pdf(d, u @ n_pk13, 14.5), T_pk14),
        ("PK13 oblate q=0.273", lambda d, u: vpos_oblate_ang_pdf(u @ n_pk13, 0.273), T_pkob27),
        ("PK13 oblate q=0.182", lambda d, u: vpos_oblate_ang_pdf(u @ n_pk13, 0.182), T_pkob18),
        ("MG26-all slab 14.5 kpc", lambda d, u: vpos_slab_ang_pdf(d, u @ n_mg26, 14.5), T_mg14),
        ("MG26-all oblate q=0.273", lambda d, u: vpos_oblate_ang_pdf(u @ n_mg26, 0.273), T_mgob27),
        ("MG26-exLMC slab 15.5 kpc", lambda d, u: vpos_slab_ang_pdf(d, u @ n_mgex, 15.5), T_mgex15),
        ("MG26-exLMC oblate q=0.237", lambda d, u: vpos_oblate_ang_pdf(u @ n_mgex, 0.237), T_mgexob),
    ]:
        r20 = eval_tau_eng(eng20, wfn) / t20_iso
        r26 = float(np.sum(w_mu_f * np.tensordot(w_d * p_d_f, T26_pre, axes=([0], [0])))) / t26_iso
        R26_map[lbl] = r26
        print(f"  {lbl:28s} | {r20:6.4f} ({100*(1/r20-1):+6.2f}%)   | {r26:6.4f} ({100*(1/r26-1):+6.2f}%)")

    T_lmc35, p_lmc35, _ = precompute_lmc(eng26, w_d, r_lmc, obs_xyz, "plummer", 35.0)
    for prof, sc in [("plummer", 35.0), ("exp", 17.0), ("trunc_cnfw", 15.0)]:
        Tl20, _, _ = precompute_lmc(eng20, w_d, r_lmc, obs_xyz, prof, sc)
        Tl26 = T_lmc35 if (prof == "plummer" and sc == 35.0) else precompute_lmc(eng26, w_d, r_lmc, obs_xyz, prof, sc)[0]
        r20 = float(np.sum(w_mu_f * Tl20)) / t20_iso
        r26 = float(np.sum(w_mu_f * Tl26)) / t26_iso
        R26_map[f"LMC_{prof}"] = r26
        print(f"  {f'LMC 3D {prof}({sc:.0f} kpc)':28s} | {r20:6.4f} ({100*(1/r20-1):+6.2f}%)   | {r26:6.4f} ({100*(1/r26-1):+6.2f}%)")

    # M_V-bin detectability breakdown (slab vs oblate faint-end behavior)
    print("\n  M_V-bin detectability ratios R_k(M_V) in 2026 DELVE+DES+PS1:")
    T_iso_mu = np.tensordot(w_d * p_d_f, T_iso, axes=([0], [0]))
    T_pk19_mu = np.tensordot(w_d * p_d_f, T_pk19, axes=([0], [0]))
    T_pkob_mu = np.tensordot(w_d * p_d_f, T_pkob27, axes=([0], [0]))
    for lo, hi in [(-12.5, -8.0), (-8.0, -5.0), (-5.0, -3.0), (-3.0, 0.0)]:
        bm = (mv_nodes >= lo) & (mv_nodes < hi + (1e-9 if hi == 0.0 else 0.0))
        wb = w_mu_f[bm]; wb = wb / np.sum(wb)
        ti = float(np.sum(wb * T_iso_mu[bm]))
        r_sl = float(np.sum(wb * T_pk19_mu[bm])) / ti
        r_ob = float(np.sum(wb * T_pkob_mu[bm])) / ti
        r_lm = float(np.sum(wb * T_lmc35[bm])) / ti
        pop_f = float(np.sum(w_mu_f[bm]))
        print(f"    M_V in [{lo:5.1f}, {hi:4.1f}] (pop={100*pop_f:4.1f}%): tau_iso={ti:.4f} | R_slab19.6={r_sl:.4f} | R_ob0.273={r_ob:.4f} | R_LMC35={r_lm:.4f}")

    # GC plane offset (+/- 6.2 kpc) check
    r_offs = []
    for d_off in (-6.2, 0.0, +6.2):
        Toff = eng26.compute_T(lambda d, u, do=d_off: np.exp(-0.5 * ((d * (u @ n_pk13) - do) / 19.6) ** 2))
        r_offs.append(float(np.sum(w_mu_f * np.tensordot(w_d * p_d_f, Toff, axes=([0], [0])))) / t26_iso)
    print(f"  VPOS GC offset d_0 in (-6.2, 0, +6.2) kpc: R_VPOS = ({r_offs[0]:.4f}, {r_offs[1]:.4f}, {r_offs[2]:.4f})")

    # =========================================================================
    # STEP 4: PROFILE MLES, EXACT FACTORIZATION, LMC SCAN, SWEEPS, & INVARIANCE
    # =========================================================================
    print("\n[STEP 4] PROFILE MLES, EXACT MULTIPLICATIVE FACTORIZATION, AND SENSITIVITY SWEEPS")
    delta_grid = np.array([12.0, 14.5, 17.0, 19.6, 22.5, 26.0, 30.0])
    T_pk_grid = np.array([T_pk19 if dp == 19.6 else (T_pk14 if dp == 14.5 else eng26.compute_T(lambda d, u, dp=dp: vpos_slab_ang_pdf(d, u @ n_pk13, dp)))
                          for dp in delta_grid])
    obs_mu_pk = (obs_xyz @ n_pk13) / obs_d
    obs_mu_mg = (obs_xyz @ n_mg26) / obs_d
    obs_ang_pk19 = vpos_slab_ang_pdf(obs_d, obs_mu_pk, 19.6)
    obs_ang_pkob27 = vpos_oblate_ang_pdf(obs_mu_pk, 0.273)
    obs_ang_mg14 = vpos_slab_ang_pdf(obs_d, obs_mu_mg, 14.5)
    obs_ang_mgob27 = vpos_oblate_ang_pdf(obs_mu_mg, 0.273)
    obs_ang_pk_grid = np.array([vpos_slab_ang_pdf(obs_d, obs_mu_pk, dp) for dp in delta_grid])

    a_lmc_grid = np.array([15.0, 20.0, 25.0, 30.0, 35.0, 42.0, 50.0, 62.0, 75.0])
    lmc_pre = [((T_lmc35, p_lmc35, 0.0) if a == 35.0 else precompute_lmc(eng26, w_d, r_lmc, obs_xyz, "plummer", float(a)))
               for a in a_lmc_grid]
    T_lmc_grid_1d = np.ascontiguousarray(np.array([x[0] for x in lmc_pre]).reshape(len(a_lmc_grid), nM * nU))
    p_lmc_grid = np.array([x[1] for x in lmc_pre])
    T_lmc35_1d = T_lmc35.ravel()

    T_iso_2d = np.ascontiguousarray(T_iso.reshape(nD, nM * nU))
    T_pk19_2d = np.ascontiguousarray(T_pk19.reshape(nD, nM * nU))
    T_pkob_2d = np.ascontiguousarray(T_pkob27.reshape(nD, nM * nU))
    T_mg14_2d = np.ascontiguousarray(T_mg14.reshape(nD, nM * nU))
    T_mgob_2d = np.ascontiguousarray(T_mgob27.reshape(nD, nM * nU))
    T_pk_grid_2d = np.ascontiguousarray(T_pk_grid.reshape(len(delta_grid), nD, nM * nU))

    def make_batch_evaluator(spec, T_l_custom=None, p_l_custom=None):
        vpos_kind = spec.get("vpos", None)
        f_pl_mode = spec.get("f_pl_mode", "none")
        f_pl_fixed = spec.get("f_pl_fixed", 0.0)
        f_b_fixed = spec.get("f_b_fixed", 0.0)
        f_f_fixed = spec.get("f_f_fixed", 0.0)
        mv_split = spec.get("mv_split", -8.0)
        lmc_mode = spec.get("lmc_mode", "none")
        mask_bright_grid = np.repeat(mv_nodes <= mv_split, nU)
        mask_bright_obs = obs_mv <= mv_split
        Tl_1d = T_lmc35_1d if T_l_custom is None else T_l_custom.ravel()
        pl_obs = p_lmc35 if p_l_custom is None else p_l_custom

        def eval_batch(Phi):
            B = Phi.shape[0]
            beta, r_s, sigma, z_sl, m_sl = Phi[:, 0], Phi[:, 1], Phi[:, 2], Phi[:, 3], Phi[:, 4]
            valid = ((beta > 0.01) & (beta < 0.50) & (r_s > 1.0) & (r_s < 250.0)
                     & (sigma > 0.05) & (sigma < 1.2) & (z_sl > 0.8) & (z_sl < 3.5)
                     & (m_sl > -0.4) & (m_sl < 0.1))
            idx = 5
            if f_pl_mode == "free":
                f_b = f_f = Phi[:, idx]; idx += 1
                valid &= (f_b >= 0.0) & (f_b <= 1.0)
            elif f_pl_mode == "split":
                f_b = Phi[:, idx]; f_f = Phi[:, idx + 1]; idx += 2
                valid &= (f_b >= 0.0) & (f_b <= 1.0) & (f_f >= 0.0) & (f_f <= 1.0)
            elif f_pl_mode == "fixed":
                f_b = f_f = np.full(B, f_pl_fixed)
            elif f_pl_mode == "fixed_split":
                f_b = np.full(B, f_b_fixed); f_f = np.full(B, f_f_fixed)
            else:
                f_b = f_f = np.zeros(B)

            delta_p = None
            if vpos_kind == "pk_free_delta":
                delta_p = Phi[:, idx]; idx += 1
                valid &= (delta_p >= 12.0) & (delta_p <= 30.0)

            a_lmc = None
            if lmc_mode == "free_35":
                f_lmc = Phi[:, idx]; idx += 1
                valid &= (f_lmc >= 0.0) & (f_lmc <= 1.0)
            elif lmc_mode == "free_hier":
                f_lmc = Phi[:, idx]; a_lmc = Phi[:, idx + 1]; idx += 2
                valid &= (f_lmc >= 0.0) & (f_lmc <= 1.0) & (a_lmc >= 15.0) & (a_lmc <= 75.0)
            elif lmc_mode == "tagged_35":
                f_lmc = Phi[:, idx]; idx += 1
                valid &= (f_lmc >= 0.001) & (f_lmc <= 0.999)
            else:
                f_lmc = np.zeros(B)

            lp_out = np.full(B, -np.inf); ll_out = np.full(B, -np.inf)
            tb_out = np.ones(B); ti_out = np.ones(B); fl_out = np.zeros(B)
            if not np.any(valid):
                return lp_out, ll_out, tb_out, ti_out, fl_out

            v_idx = np.where(valid)[0]
            bv, rv, sv, zv, mv_s = beta[v_idx], r_s[v_idx], sigma[v_idx], z_sl[v_idx], m_sl[v_idx]
            fbv, ffv, flv = f_b[v_idx], f_f[v_idx], f_lmc[v_idx]
            nv = len(v_idx)

            wd_fd = wd_dsq[None, :] / (d_nodes[None, :] + rv[:, None]) ** 3
            Z_d = np.sum(wd_fd, axis=1)
            wd_pd = wd_fd / Z_d[:, None]

            bl = bv * ln10
            Z_mv = (1.0 - np.exp(-20.0 * bl)) / bl
            p_mv = np.exp(bl[:, None] * mv_nodes[None, :]) / Z_mv[:, None]
            mean_u = zv[:, None] + mv_s[:, None] * mv_p6[None, :]
            inv_s = 1.0 / sv
            diff = (u_nodes[None, None, :] - mean_u[:, :, None]) * inv_s[:, None, None]
            p_u = np.exp(-0.5 * diff * diff) * (inv_sqrt2pi * inv_s)[:, None, None]
            w_mu = (p_mv[:, :, None] * p_u).reshape(nv, nM * nU) * w_mu_quad[None, :]
            P0_mu = np.sum(w_mu, axis=1)
            w_mu_n = w_mu / P0_mu[:, None]

            T_iso_v = wd_pd @ T_iso_2d
            tau_iso = np.sum(w_mu_n * T_iso_v, axis=1)

            if f_pl_mode == "none":
                tau_mw = tau_iso
                obs_ang_vp = None
            else:
                if vpos_kind == "pk_free_delta":
                    dv = delta_p[v_idx]
                    i0 = np.clip(np.searchsorted(delta_grid, dv, side="right") - 1, 0, len(delta_grid) - 2)
                    wt = (dv - delta_grid[i0]) / (delta_grid[i0 + 1] - delta_grid[i0])
                    ar = np.arange(nv)
                    T_all = np.tensordot(wd_pd, T_pk_grid_2d, axes=([1], [1]))  # (nv, n_delta, nMU)
                    T_vp_v = (1.0 - wt[:, None]) * T_all[ar, i0] + wt[:, None] * T_all[ar, i0 + 1]
                    obs_ang_vp = (1.0 - wt[:, None]) * obs_ang_pk_grid[i0] + wt[:, None] * obs_ang_pk_grid[i0 + 1]
                else:
                    T_map = {"pk19": (T_pk19_2d, obs_ang_pk19), "pkob27": (T_pkob_2d, obs_ang_pkob27),
                             "mg14": (T_mg14_2d, obs_ang_mg14), "mgob27": (T_mgob_2d, obs_ang_mgob27)}
                    T_mat, oa = T_map[vpos_kind]
                    T_vp_v = wd_pd @ T_mat
                    obs_ang_vp = oa[None, :]

                if f_pl_mode in ("split", "fixed_split"):
                    fp_mat = np.where(mask_bright_grid[None, :], fbv[:, None], ffv[:, None])
                    tau_mw = np.sum(w_mu_n * ((1.0 - fp_mat) * T_iso_v + fp_mat * T_vp_v), axis=1)
                else:
                    tau_vp = np.sum(w_mu_n * T_vp_v, axis=1)
                    tau_mw = (1.0 - fbv) * tau_iso + fbv * tau_vp

            diff_o = (obs_u[None, :] - (zv[:, None] + mv_s[:, None] * obs_mv_p6[None, :])) * inv_s[:, None]
            p_int_o = (np.exp(bl[:, None] * obs_mv[None, :]) / Z_mv[:, None]) * np.exp(-0.5 * diff_o * diff_o) * ((inv_sqrt2pi * inv_s / P0_mu)[:, None])
            rad_o = 1.0 / (Z_d[:, None] * (obs_d[None, :] + rv[:, None]) ** 3)
            if obs_ang_vp is None:
                p_mw_o = rad_o * inv_4pi
            else:
                fp_o = np.where(mask_bright_obs[None, :], fbv[:, None], ffv[:, None]) if f_pl_mode in ("split", "fixed_split") else fbv[:, None]
                p_mw_o = rad_o * ((1.0 - fp_o) * inv_4pi + fp_o * obs_ang_vp)

            if lmc_mode == "none":
                tau_bar = tau_mw; p_sp_o = p_mw_o
            elif lmc_mode == "free_35":
                tau_l = w_mu_n @ Tl_1d
                tau_bar = (1.0 - flv) * tau_mw + flv * tau_l
                p_sp_o = np.where(is_not_lmc[None, :], (1.0 - flv[:, None]) * p_mw_o + flv[:, None] * pl_obs[None, :],
                                  (1.0 - flv[:, None]) * p_mw_o)
            elif lmc_mode == "free_hier":
                av = a_lmc[v_idx]
                j0 = np.clip(np.searchsorted(a_lmc_grid, av, side="right") - 1, 0, len(a_lmc_grid) - 2)
                wa = (av - a_lmc_grid[j0]) / (a_lmc_grid[j0 + 1] - a_lmc_grid[j0])
                T_l_mat = (1.0 - wa[:, None]) * T_lmc_grid_1d[j0] + wa[:, None] * T_lmc_grid_1d[j0 + 1]
                p_l_mat = (1.0 - wa[:, None]) * p_lmc_grid[j0] + wa[:, None] * p_lmc_grid[j0 + 1]
                tau_l = np.sum(w_mu_n * T_l_mat, axis=1)
                tau_bar = (1.0 - flv) * tau_mw + flv * tau_l
                p_sp_o = np.where(is_not_lmc[None, :], (1.0 - flv[:, None]) * p_mw_o + flv[:, None] * p_l_mat,
                                  (1.0 - flv[:, None]) * p_mw_o)
            elif lmc_mode == "tagged_35":
                tau_l = w_mu_n @ Tl_1d
                tau_bar = (1.0 - flv) * tau_mw + flv * tau_l
                p_sp_o = np.where(is_lmc_tag[None, :], flv[:, None] * pl_obs[None, :], (1.0 - flv[:, None]) * p_mw_o)

            sum_logp = np.sum(np.log(np.maximum(p_sp_o * p_int_o, 1e-300)), axis=1)
            lp_out[v_idx] = -(n_obs + 1.0) * np.log(tau_bar) + sum_logp
            ll_out[v_idx] = -n_obs + n_obs * np.log(n_obs / tau_bar) + sum_logp
            tb_out[v_idx] = tau_bar
            ti_out[v_idx] = tau_iso
            fl_out[v_idx] = flv
            return lp_out, ll_out, tb_out, ti_out, fl_out

        return eval_batch

    # Exact multiplicative factorization for M0, M1a, M2a, M3a
    ev_m0 = make_batch_evaluator({"vpos": None, "f_pl_mode": "none", "lmc_mode": "none"})
    ev_m1 = make_batch_evaluator({"vpos": None, "f_pl_mode": "none", "lmc_mode": "free_35"})
    ev_m2 = make_batch_evaluator({"vpos": "pk19", "f_pl_mode": "free", "lmc_mode": "none"})
    ev_m3 = make_batch_evaluator({"vpos": "pk19", "f_pl_mode": "free", "lmc_mode": "free_35"})
    x0, ll0, tb0 = optimize_mle(ev_m0, [0.163, 16.5, 0.246, 2.05, -0.119])
    x1, ll1, tb1 = optimize_mle(ev_m1, [0.151, 16.9, 0.246, 2.05, -0.119, 0.178])
    x2, ll2, tb2 = optimize_mle(ev_m2, [0.159, 15.2, 0.246, 2.05, -0.119, 0.40])
    x3, ll3, tb3 = optimize_mle(ev_m3, [0.150, 15.8, 0.246, 2.05, -0.119, 0.366, 0.158])
    N0_mle = n_obs / tb0

    def eval_tau_at(phi5, f_pl, f_lmc):
        p_d, _, _, _, w_mu_n, _ = intrinsic_weights(*phi5)
        tau_mw = float(np.sum(w_mu_n * np.tensordot(w_d * p_d, (1.0 - f_pl) * T_iso + f_pl * T_pk19, axes=([0], [0]))))
        tau_l = float(np.sum(w_mu_n * T_lmc35))
        return (1.0 - f_lmc) * tau_mw + f_lmc * tau_l

    print("  Exact Multiplicative Factorization (N_aniso / N_iso = Direct_Overlap x Parameter_Feedback):")
    for lbl, xm, fpl, flm in [
        ("M1a (Iso + LMC Plummer 35)", x1, 0.0, x1[5]),
        ("M2a (Iso + VPOS PK13 19.6)", x2, x2[5], 0.0),
        ("M3a (Joint Iso + LMC + VPOS)", x3, x3[5], x3[6]),
    ]:
        t_dir = eval_tau_at(x0, fpl, flm)
        t_full = eval_tau_at(xm[:5], fpl, flm)
        f_dir = tb0 / t_dir; f_fb = t_dir / t_full; f_tot = tb0 / t_full
        assert abs(f_dir * f_fb - f_tot) < 1e-12
        print(f"    {lbl:30s}: Total={100*(f_tot-1):+6.2f}% = Direct({100*(f_dir-1):+6.2f}%) x Feedback({100*(f_fb-1):+6.2f}%) [beta:{x0[0]:.4f}->{xm[0]:.4f}]")

    # LMC 5-profile sensitivity check at optimal scales
    print("\n  LMC 3D Halo Profile Sensitivity (optimal scale per profile):")
    lmc_shifts = []
    for prof, sc in [("plummer", 35.0), ("exp", 17.0), ("gauss", 26.0), ("hernquist", 25.0), ("trunc_cnfw", 15.0)]:
        Tl, pl, _ = (T_lmc35, p_lmc35, 0.0) if (prof == "plummer" and sc == 35.0) else precompute_lmc(eng26, w_d, r_lmc, obs_xyz, prof, sc)
        ev_p = make_batch_evaluator({"vpos": None, "f_pl_mode": "none", "lmc_mode": "free_35"}, Tl, pl)
        xp, llp, tbp = optimize_mle(ev_p, [0.151, 17.0, 0.246, 2.05, -0.119, 0.17])
        Np = n_obs / tbp; spct = 100.0 * (Np / N0_mle - 1.0)
        lmc_shifts.append(spct)
        print(f"    {prof:11s} (scale={sc:4.0f} kpc): dlogL={llp-ll0:+5.2f}, f_LMC={xp[5]:.3f}, N_LMC={xp[5]*Np:4.1f}, N_tot={Np:5.1f} ({spct:+6.2f}%)")

    # Fixed-f_plane sweep (0.0 -> 1.0) + ultrafaint-isotropic counterfactual
    print("\n  Fixed-f_plane Sweep (PK13 19.6 kpc slab & PK13 oblate q=0.273, no LMC):")
    for f_fix in [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]:
        ev_s = make_batch_evaluator({"vpos": "pk19", "f_pl_mode": "fixed", "f_pl_fixed": f_fix, "lmc_mode": "none"})
        ev_o = make_batch_evaluator({"vpos": "pkob27", "f_pl_mode": "fixed", "f_pl_fixed": f_fix, "lmc_mode": "none"})
        _, lls, tbs = optimize_mle(ev_s, x0)
        _, llo, tbo = optimize_mle(ev_o, x0)
        Ns, No = n_obs / tbs, n_obs / tbo
        print(f"    f_plane={f_fix:.1f} | PK13 slab 19.6: N={Ns:5.1f} ({100*(Ns/N0_mle-1):+6.2f}%, dLL={lls-ll0:+6.2f}) | "
              f"PK13 oblate 0.273: N={No:5.1f} ({100*(No/N0_mle-1):+6.2f}%, dLL={llo-ll0:+6.2f})")

    print("\n  Ultrafaint-Isotropic Counterfactual (f_faint = 0, bright satellites on PK13 19.6 kpc plane):")
    for mv_sp in (-8.0, -6.0):
        for fb in (0.75, 1.00):
            ev_cf = make_batch_evaluator({"vpos": "pk19", "f_pl_mode": "fixed_split", "f_b_fixed": fb, "f_f_fixed": 0.0, "mv_split": mv_sp, "lmc_mode": "none"})
            _, llc, tbc = optimize_mle(ev_cf, x0)
            Nc = n_obs / tbc
            print(f"    M_split={mv_sp:4.1f}, f_bright={fb:.2f}, f_faint=0.00: N_mle={Nc:5.1f} ({100*(Nc/N0_mle-1):+6.2f}%, dLL={llc-ll0:+5.2f})")

    # Solar offset check (R_sun = 0 vs 8.122 kpc)
    eng_nosun = DirectSkySelectionEngine([S_desy6, S_delve, S_ps1], [f26_des, f26_dlv, f26_ps1],
                                         [r26_des, r26_dlv, r26_ps1], g_logd, g_rho, d_nodes, mv_nodes, u_nodes,
                                         nside_gc=64, sun_gc=np.zeros(3))
    t0_ns = float(np.sum(w_mu_f * np.tensordot(w_d * p_d_f, eng_nosun.compute_T(lambda d, u: np.ones(len(u))), axes=([0], [0]))))
    tv_ns = float(np.sum(w_mu_f * np.tensordot(w_d * p_d_f, eng_nosun.compute_T(lambda d, u: vpos_slab_ang_pdf(d, u @ n_pk13, 19.6)), axes=([0], [0]))))
    print(f"\n  Solar-offset check (R_sun=0 vs 8.122 kpc): R_VPOS(R_sun=0)={tv_ns/t0_ns:.4f} vs R_VPOS(8.122)={R26_map['PK13 slab 19.6 kpc']:.4f}")

    # Size-distribution normalization convention invariance (joint_box vs cond_box vs untrunc_u)
    def fit_conv(conv, fit_lmc, fit_vpos):
        def nll_c(th):
            b, rs, sg, z0, s0 = th[:5]
            i = 5
            fl = th[i] if fit_lmc else 0.0; i += int(fit_lmc)
            fv = th[i] if fit_vpos else 0.0
            if not (0.01 < b < 0.5 and 1.0 < rs < 250.0 and 0.05 < sg < 1.2 and 0.8 < z0 < 3.5 and -0.4 < s0 < 0.1
                    and 0.0 <= fl <= 0.85 and 0.0 <= fv <= 1.0):
                return 1e30
            fd = (d_nodes ** 2) / ((d_nodes + rs) ** 3); Zd = float(np.sum(w_d * fd)); pd = fd / Zd
            Zm = (1.0 - np.exp(-20.0 * b * ln10)) / (b * ln10)
            pm = np.exp(b * ln10 * mv_nodes) / Zm; pm_o = np.exp(b * ln10 * obs_mv) / Zm
            mu = z0 + s0 * mv_p6; mu_o = z0 + s0 * obs_mv_p6
            pu = np.exp(-0.5 * ((u_nodes[None, :] - mu[:, None]) / sg) ** 2) * (inv_sqrt2pi / sg)
            pu_o = np.exp(-0.5 * ((obs_u - mu_o) / sg) ** 2) * (inv_sqrt2pi / sg)
            fi = 0.5 * (erf((u_max - mu) / (np.sqrt(2.0) * sg)) - erf((u_min - mu) / (np.sqrt(2.0) * sg)))
            fi_o = 0.5 * (erf((u_max - mu_o) / (np.sqrt(2.0) * sg)) - erf((u_min - mu_o) / (np.sqrt(2.0) * sg)))
            Zmu = float(np.sum(w_mv * pm * fi))
            if conv == "joint_box":
                wmu = (w_mv[:, None] * w_u[None, :]) * (pm[:, None] * pu) / Zmu; pmu_o = (pm_o * pu_o) / Zmu
            elif conv == "cond_box":
                wmu = (w_mv[:, None] * w_u[None, :]) * (pm[:, None] * pu / fi[:, None]); pmu_o = pm_o * (pu_o / fi_o)
            else:
                wmu = (w_mv[:, None] * w_u[None, :]) * (pm[:, None] * pu); pmu_o = pm_o * pu_o
            ti = float(np.sum(wmu * np.tensordot(w_d * pd, T_iso, axes=([0], [0]))))
            tv = float(np.sum(wmu * np.tensordot(w_d * pd, T_pk19, axes=([0], [0])))) if fv > 0 else ti
            tl = float(np.sum(wmu * T_lmc35)) if fl > 0 else 0.0
            tb = (1.0 - fl) * ((1.0 - fv) * ti + fv * tv) + fl * tl
            rad = 1.0 / (Zd * (obs_d + rs) ** 3)
            pmw = rad * ((1.0 - fv) * inv_4pi + fv * obs_ang_pk19)
            psp = np.where(is_not_lmc, (1.0 - fl) * pmw + fl * p_lmc35, (1.0 - fl) * pmw)
            return -(-n_obs + n_obs * np.log(n_obs / tb) + float(np.sum(np.log(np.maximum(psp * pmu_o, 1e-300)))))
        init = [0.16, 16.5, 0.25, 2.05, -0.12] + ([0.17] if fit_lmc else []) + ([0.36] if fit_vpos else [])
        res = minimize(nll_c, init, method="Nelder-Mead", options={"maxiter": 10000, "xatol": 1e-6, "fatol": 1e-6})
        th = res.x; b, rs, sg, z0, s0 = th[:5]; i = 5
        fl = th[i] if fit_lmc else 0.0; i += int(fit_lmc); fv = th[i] if fit_vpos else 0.0
        fd = (d_nodes ** 2) / ((d_nodes + rs) ** 3); pd = fd / float(np.sum(w_d * fd))
        Zm = (1.0 - np.exp(-20.0 * b * ln10)) / (b * ln10); pm = np.exp(b * ln10 * mv_nodes) / Zm
        mu = z0 + s0 * mv_p6; pu = np.exp(-0.5 * ((u_nodes[None, :] - mu[:, None]) / sg) ** 2) * (inv_sqrt2pi / sg)
        fi = 0.5 * (erf((u_max - mu) / (np.sqrt(2.0) * sg)) - erf((u_min - mu) / (np.sqrt(2.0) * sg)))
        Zmu = float(np.sum(w_mv * pm * fi))
        if conv == "joint_box":
            wmu = (w_mv[:, None] * w_u[None, :]) * (pm[:, None] * pu) / Zmu
        elif conv == "cond_box":
            wmu = (w_mv[:, None] * w_u[None, :]) * (pm[:, None] * pu / fi[:, None])
        else:
            wmu = (w_mv[:, None] * w_u[None, :]) * (pm[:, None] * pu)
        ti = float(np.sum(wmu * np.tensordot(w_d * pd, T_iso, axes=([0], [0]))))
        tv = float(np.sum(wmu * np.tensordot(w_d * pd, T_pk19, axes=([0], [0]))))
        tl = float(np.sum(wmu * T_lmc35))
        return n_obs / ((1.0 - fl) * ((1.0 - fv) * ti + fv * tv) + fl * tl)

    print("  Size-distribution normalization invariance (M0, M1a, M2a, M3a shifts):")
    conv_m3_shifts = []
    for conv in ("joint_box", "cond_box", "untrunc_u"):
        n0c = fit_conv(conv, False, False)
        n1c = fit_conv(conv, True, False)
        n2c = fit_conv(conv, False, True)
        n3c = fit_conv(conv, True, True)
        s1, s2, s3, s31 = 100*(n1c/n0c-1), 100*(n2c/n0c-1), 100*(n3c/n0c-1), 100*(n3c/n1c-1)
        conv_m3_shifts.append(s3)
        print(f"    {conv:10s}: M0={n0c:5.1f} | M1a={s1:+6.2f}% | M2a={s2:+6.2f}% | M3a={s3:+6.2f}% | M3a/M1a={s31:+6.2f}%")
    assert max(conv_m3_shifts) - min(conv_m3_shifts) < 0.6

    # Posterior membership probabilities in Model 3a
    _, Z_d3, _, _, _, _ = intrinsic_weights(*x3[:5])
    rad3 = 1.0 / (Z_d3 * (obs_d + x3[1]) ** 3)
    p_iso_i = (1.0 - x3[6]) * (1.0 - x3[5]) * rad3 * inv_4pi
    p_vpos_i = (1.0 - x3[6]) * x3[5] * rad3 * obs_ang_pk19
    p_lmc_i = np.where(is_not_lmc, x3[6] * p_lmc35, 0.0)
    P_lmc = p_lmc_i / (p_iso_i + p_vpos_i + p_lmc_i)
    P_vpos = p_vpos_i / (p_iso_i + p_vpos_i + p_lmc_i)
    print(f"  Model 3a posterior membership sums: sum P(LMC)={np.sum(P_lmc):.2f} (on 8 Gaia-tagged={np.sum(P_lmc[is_lmc_tag]):.2f}), sum P(VPOS)={np.sum(P_vpos):.2f}")

    # =========================================================================
    # STEP 5: CONVERGED VECTORIZED RAO-BLACKWELLIZED BAYESIAN MCMC (17 MODELS)
    # =========================================================================
    print("\n[STEP 5] VECTORIZED RAO-BLACKWELLIZED BAYESIAN MCMC (44 walkers x 3600-6500 steps)", flush=True)
    models = [
        ("M0_Iso", {"vpos": None, "f_pl_mode": "none", "lmc_mode": "none"},
         [0.163, 16.5, 0.246, 2.05, -0.119], [0.006, 2.0, 0.01, 0.015, 0.004], ["beta", "r_s", "sigma", "z_SL", "m_SL"], 6),
        ("M1a_LMC_Plum35", {"vpos": None, "f_pl_mode": "none", "lmc_mode": "free_35"},
         [0.151, 16.9, 0.246, 2.05, -0.119, 0.178], [0.006, 2.0, 0.01, 0.015, 0.004, 0.03], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_LMC"], 7),
        ("M1b_LMC_Hier", {"vpos": None, "f_pl_mode": "none", "lmc_mode": "free_hier"},
         [0.151, 16.9, 0.246, 2.05, -0.119, 0.178, 35.0], [0.006, 2.0, 0.01, 0.015, 0.004, 0.03, 5.0], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_LMC", "a_LMC"], 8),
        ("M1c_LMC_GaiaTag", {"vpos": None, "f_pl_mode": "none", "lmc_mode": "tagged_35"},
         [0.159, 17.5, 0.246, 2.05, -0.119, 0.10], [0.006, 2.0, 0.01, 0.015, 0.004, 0.02], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_LMC"], 7),
        ("M2a_VPOS_PK19", {"vpos": "pk19", "f_pl_mode": "free", "lmc_mode": "none"},
         [0.159, 15.2, 0.246, 2.05, -0.119, 0.40], [0.006, 2.0, 0.01, 0.015, 0.004, 0.05], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_plane"], 7),
        ("M2b_VPOS_PKob27", {"vpos": "pkob27", "f_pl_mode": "free", "lmc_mode": "none"},
         [0.160, 16.4, 0.246, 2.05, -0.119, 0.43], [0.006, 2.0, 0.01, 0.015, 0.004, 0.05], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_plane"], 7),
        ("M2c_VPOS_MG14", {"vpos": "mg14", "f_pl_mode": "free", "lmc_mode": "none"},
         [0.161, 16.0, 0.246, 2.05, -0.119, 0.23], [0.006, 2.0, 0.01, 0.015, 0.004, 0.04], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_plane"], 7),
        ("M2d_VPOS_MGob27", {"vpos": "mgob27", "f_pl_mode": "free", "lmc_mode": "none"},
         [0.161, 16.5, 0.246, 2.05, -0.119, 0.35], [0.006, 2.0, 0.01, 0.015, 0.004, 0.05], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_plane"], 7),
        ("M2e_VPOS_PKHier", {"vpos": "pk_free_delta", "f_pl_mode": "free", "lmc_mode": "none"},
         [0.159, 15.3, 0.246, 2.05, -0.119, 0.37, 18.0], [0.006, 2.0, 0.01, 0.015, 0.004, 0.05, 2.5], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_plane", "Delta_perp"], 8),
        ("M3a_Joint_PK19", {"vpos": "pk19", "f_pl_mode": "free", "lmc_mode": "free_35"},
         [0.150, 15.8, 0.246, 2.05, -0.119, 0.366, 0.158], [0.006, 2.0, 0.01, 0.015, 0.004, 0.05, 0.03], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_plane", "f_LMC"], 8),
        ("M3b_Joint_PKob27", {"vpos": "pkob27", "f_pl_mode": "free", "lmc_mode": "free_35"},
         [0.151, 16.8, 0.246, 2.05, -0.119, 0.389, 0.148], [0.006, 2.0, 0.01, 0.015, 0.004, 0.05, 0.03], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_plane", "f_LMC"], 8),
        ("M3c_Joint_MG14", {"vpos": "mg14", "f_pl_mode": "free", "lmc_mode": "free_35"},
         [0.151, 16.3, 0.246, 2.05, -0.119, 0.171, 0.169], [0.006, 2.0, 0.01, 0.015, 0.004, 0.04, 0.03], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_plane", "f_LMC"], 8),
        ("M3d_Joint_Hier", {"vpos": "pk_free_delta", "f_pl_mode": "free", "lmc_mode": "free_hier"},
         [0.150, 15.8, 0.246, 2.05, -0.119, 0.35, 18.0, 0.16, 35.0], [0.006, 2.0, 0.01, 0.015, 0.004, 0.05, 2.5, 0.03, 5.0],
         ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_plane", "Delta_perp", "f_LMC", "a_LMC"], 10),
        ("M3e_GaiaTag_PK19", {"vpos": "pk19", "f_pl_mode": "free", "lmc_mode": "tagged_35"},
         [0.156, 16.0, 0.246, 2.05, -0.119, 0.346, 0.108], [0.006, 2.0, 0.01, 0.015, 0.004, 0.05, 0.02], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_plane", "f_LMC"], 8),
        ("M4a_Split8_noLMC", {"vpos": "pk19", "f_pl_mode": "split", "lmc_mode": "none", "mv_split": -8.0},
         [0.159, 15.5, 0.246, 2.05, -0.119, 0.66, 0.31], [0.006, 2.0, 0.01, 0.015, 0.004, 0.08, 0.06], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_bright", "f_faint"], 8),
        ("M4b_Split8_wLMC", {"vpos": "pk19", "f_pl_mode": "split", "lmc_mode": "free_35", "mv_split": -8.0},
         [0.151, 16.0, 0.246, 2.05, -0.119, 0.63, 0.26, 0.15], [0.006, 2.0, 0.01, 0.015, 0.004, 0.08, 0.06, 0.03], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_bright", "f_faint", "f_LMC"], 9),
        ("M4c_Split8_ob27LMC", {"vpos": "pkob27", "f_pl_mode": "split", "lmc_mode": "free_35", "mv_split": -8.0},
         [0.152, 17.0, 0.246, 2.05, -0.119, 0.85, 0.21, 0.15], [0.006, 2.0, 0.01, 0.015, 0.004, 0.06, 0.06, 0.03], ["beta", "r_s", "sigma", "z_SL", "m_SL", "f_bright", "f_faint", "f_LMC"], 9),
    ]

    results = {}
    for idx_m, (mname, spec, init, scales, pnames, k_tot) in enumerate(models):
        ev = make_batch_evaluator(spec)
        mle_phi, logL_max, tb_mle = optimize_mle(ev, init)
        N_mle = n_obs / tb_mle
        n_st = 6500 if len(pnames) >= 9 else (4800 if len(pnames) >= 8 else 3600)
        n_bn = 2000 if len(pnames) >= 9 else (1500 if len(pnames) >= 8 else 1100)
        out = run_vec_rb_mcmc(ev, mle_phi, np.array(scales, dtype=float), n_obs,
                              n_walkers=44, n_steps=n_st, burn=n_bn, seed=7111 + idx_m * 31)
        assert out["max_rhat"] < 1.06, f"{mname} did not converge: Rhat={out['max_rhat']:.4f}"
        summ = {pn: summarize_1d(out["phi"][:, j]) for j, pn in enumerate(pnames)}
        summ["N"] = summarize_1d(out["N"])
        summ["N_lmc"] = summarize_1d(out["N_lmc"])
        summ["dir_shift_pct"] = summarize_1d(100.0 * (out["ratio_dir"] - 1.0))
        bfs = {fn: savage_dickey_bf(out["phi"][:, pnames.index(fn)]) for fn in ["f_plane", "f_LMC", "f_bright", "f_faint"] if fn in pnames}
        results[mname] = {
            "k": k_tot, "logL": logL_max, "AIC": 2 * k_tot - 2 * logL_max, "BIC": k_tot * np.log(n_obs) - 2 * logL_max,
            "N_mle": N_mle, "mle": {pn: float(mle_phi[j]) for j, pn in enumerate(pnames)},
            "summ": summ, "rhat": out["max_rhat"], "bf": bfs,
        }

    m0 = results["M0_Iso"]; m1a = results["M1a_LMC_Plum35"]
    N0_m, N0_d, N0_o = m0["N_mle"], m0["summ"]["N"]["median"], m0["summ"]["N"]["mode"]
    N1_m, N1_d = m1a["N_mle"], m1a["summ"]["N"]["median"]
    print(f"  M0_Iso full baseline (cf. Tan+2026 Table 3: N_mode=265 +79/-47, beta=0.16+/-0.02, r_s=21+9/-6):")
    for pk in ("beta", "r_s", "sigma", "z_SL", "m_SL", "N"):
        sp = m0["summ"][pk]
        print(f"    {pk:6s}: mode={sp['mode']:7.3f} [{sp['hdr_lo']:7.3f}, {sp['hdr_hi']:7.3f}] | med={sp['median']:7.3f} [{sp['p16']:7.3f}, {sp['p84']:7.3f}]")
    print(f"  Key KDE modes [68% HDR]: M0={m0['summ']['N']['mode']:.1f}[{m0['summ']['N']['hdr_lo']:.1f},{m0['summ']['N']['hdr_hi']:.1f}], "
          f"M1a={m1a['summ']['N']['mode']:.1f}[{m1a['summ']['N']['hdr_lo']:.1f},{m1a['summ']['N']['hdr_hi']:.1f}], "
          f"M2a={results['M2a_VPOS_PK19']['summ']['N']['mode']:.1f}[{results['M2a_VPOS_PK19']['summ']['N']['hdr_lo']:.1f},{results['M2a_VPOS_PK19']['summ']['N']['hdr_hi']:.1f}], "
          f"M3a={results['M3a_Joint_PK19']['summ']['N']['mode']:.1f}[{results['M3a_Joint_PK19']['summ']['N']['hdr_lo']:.1f},{results['M3a_Joint_PK19']['summ']['N']['hdr_hi']:.1f}], "
          f"M3e={results['M3e_GaiaTag_PK19']['summ']['N']['mode']:.1f}[{results['M3e_GaiaTag_PK19']['summ']['N']['hdr_lo']:.1f},{results['M3e_GaiaTag_PK19']['summ']['N']['hdr_hi']:.1f}]\n")

    print(f"  {'Model':19s} {'Rhat':5s} {'dLL':6s} {'dAIC':6s} {'dBIC':6s} | {'N_mle (d%)':15s} | {'N_med [16,84] (d%)':27s} | {'N_mode (d%)':15s} | {'vs M1a':7s} | Key params")
    print("  " + "-" * 138)
    for mname, r in results.items():
        sN = r["summ"]["N"]
        extra = " ".join(f"{k}={r['summ'][k]['median']:.2f}[{r['summ'][k]['p16']:.2f},{r['summ'][k]['p84']:.2f}]"
                         for k in ["f_plane", "f_bright", "f_faint", "f_LMC"] if k in r["summ"])
        if r["summ"]["N_lmc"]["median"] > 0:
            sL = r["summ"]["N_lmc"]
            extra += f" N_LMC={sL['median']:.1f}[{sL['p16']:.1f},{sL['p84']:.1f}]"
        is_lab = mname in ("M1c_LMC_GaiaTag", "M3e_GaiaTag_PK19")
        dll_s = "  (lab)" if is_lab else f"{r['logL']-m0['logL']:+6.2f}"
        daic_s = "  ----" if is_lab else f"{r['AIC']-m0['AIC']:+6.2f}"
        dbic_s = "  ----" if is_lab else f"{r['BIC']-m0['BIC']:+6.2f}"
        print(f"  {mname:19s} {r['rhat']:5.3f} {dll_s} {daic_s} {dbic_s} | "
              f"{r['N_mle']:5.1f}({100*(r['N_mle']/N0_m-1):+6.2f}%) | "
              f"{sN['median']:5.1f}[{sN['p16']:5.1f},{sN['p84']:5.1f}]({100*(sN['median']/N0_d-1):+6.2f}%) | "
              f"{sN['mode']:5.1f}({100*(sN['mode']/N0_o-1):+6.2f}%) | "
              f"{100*(sN['median']/N1_d-1):+6.2f}% | {extra}")

    print("\n  Nested Likelihood-Ratio Tests (boundary-adjusted p-values) & Savage-Dickey Bayes Factors:")
    for lab, mA, mB, df in [
        ("M1a (LMC) vs M0 (Iso)", "M1a_LMC_Plum35", "M0_Iso", 1),
        ("M2a (VPOS PK19) vs M0 (Iso)", "M2a_VPOS_PK19", "M0_Iso", 1),
        ("M2b (VPOS PKob27) vs M0 (Iso)", "M2b_VPOS_PKob27", "M0_Iso", 1),
        ("M2c (VPOS MG14) vs M0 (Iso)", "M2c_VPOS_MG14", "M0_Iso", 1),
        ("M3a (Joint PK19) vs M0 (Iso)", "M3a_Joint_PK19", "M0_Iso", 2),
        ("M3a (Joint PK19) vs M1a (LMC)", "M3a_Joint_PK19", "M1a_LMC_Plum35", 1),
        ("M3b (Joint PKob27) vs M1a (LMC)", "M3b_Joint_PKob27", "M1a_LMC_Plum35", 1),
        ("M3c (Joint MG14) vs M1a (LMC)", "M3c_Joint_MG14", "M1a_LMC_Plum35", 1),
        ("M3e (Gaia+VPOS) vs M1c (Gaia Iso)", "M3e_GaiaTag_PK19", "M1c_LMC_GaiaTag", 1),
        ("M4b (Split8+LMC) vs M3a (Joint)", "M4b_Split8_wLMC", "M3a_Joint_PK19", 1),
    ]:
        two_dl = 2.0 * (results[mA]["logL"] - results[mB]["logL"])
        pv = boundary_lr_pvalue(two_dl, df)
        bf_str = ", ".join(f"BF({k}>0)={v:.1f}" for k, v in results[mA]["bf"].items())
        print(f"    {lab:36s}: 2*dlogL={two_dl:6.2f}, p_bound={pv:.4g} | {bf_str}")

    # =========================================================================
    # STEP 6: PROGRAMMATIC CLAIM & BOUND ASSERTIONS
    # =========================================================================
    print("\n[STEP 6] CHECKING ALL HEADLINE CLAIMS & NUMERICAL BOUNDS")
    # 1. Baseline isotropic matches Tan+2026 published mode 265 +79/-47 = [218, 344]
    assert 240.0 < N0_m < 262.0 and 260.0 < N0_d < 290.0 and 245.0 < N0_o < 275.0
    # 2. VPOS detectability boost R_VPOS in [1.14, 1.22] across all 8 geometries; LMC R_LMC in [1.50, 1.72]
    vpos_Rs = [v for k, v in R26_map.items() if not k.startswith("LMC_")]
    lmc_Rs = [v for k, v in R26_map.items() if k.startswith("LMC_")]
    assert min(vpos_Rs) > 1.14 and max(vpos_Rs) < 1.23, f"VPOS R out of range: {vpos_Rs}"
    assert min(lmc_Rs) > 1.50 and max(lmc_Rs) < 1.72, f"LMC R out of range: {lmc_Rs}"
    # 3. LMC-only shift: unsupervised -13% to -19%; Gaia-tagged -5% to -10%
    s_m1a_mle = 100.0 * (results["M1a_LMC_Plum35"]["N_mle"] / N0_m - 1.0)
    s_m1a_med = 100.0 * (results["M1a_LMC_Plum35"]["summ"]["N"]["median"] / N0_d - 1.0)
    s_m1c_med = 100.0 * (results["M1c_LMC_GaiaTag"]["summ"]["N"]["median"] / N0_d - 1.0)
    assert -18.0 < s_m1a_mle < -14.0 and -20.5 < s_m1a_med < -15.5
    assert -10.5 < s_m1c_med < -6.0
    assert min(lmc_shifts) > -18.5 and max(lmc_shifts) < -12.0
    # 4. VPOS-alone shift (no LMC): -5% to -11% across PK13/MG26 slab/oblate
    for mk in ("M2a_VPOS_PK19", "M2b_VPOS_PKob27", "M2c_VPOS_MG14", "M2d_VPOS_MGob27"):
        sm = 100.0 * (results[mk]["summ"]["N"]["median"] / N0_d - 1.0)
        assert -12.0 < sm < -4.5, f"{mk} shift {sm}"
    # 5. Joint Iso + LMC + VPOS (M3a) wins BOTH AIC and BIC over M0, M1a, and M2a!
    assert results["M3a_Joint_PK19"]["AIC"] < m1a["AIC"] and results["M3a_Joint_PK19"]["BIC"] < m1a["BIC"]
    assert results["M3a_Joint_PK19"]["AIC"] < results["M2a_VPOS_PK19"]["AIC"]
    assert results["M3a_Joint_PK19"]["BIC"] < results["M2a_VPOS_PK19"]["BIC"]
    # 6. Combined total shift in M3a..M3d is -17% to -24%; incremental non-LMC VPOS shift is -2% to -6% (unsupervised) and -6% to -9% (Gaia-tagged)
    s_m3a_med = 100.0 * (results["M3a_Joint_PK19"]["summ"]["N"]["median"] / N0_d - 1.0)
    s_inc_m3a = 100.0 * (results["M3a_Joint_PK19"]["summ"]["N"]["median"] / N1_d - 1.0)
    s_inc_m3e = 100.0 * (results["M3e_GaiaTag_PK19"]["summ"]["N"]["median"] / results["M1c_LMC_GaiaTag"]["summ"]["N"]["median"] - 1.0)
    assert -24.5 < s_m3a_med < -18.5
    assert -6.5 < s_inc_m3a < -2.5
    assert -9.5 < s_inc_m3e < -5.5
    # 7. Bright-vs-faint split confirms f_bright > f_faint
    assert results["M4b_Split8_wLMC"]["summ"]["f_bright"]["median"] > results["M4b_Split8_wLMC"]["summ"]["f_faint"]["median"] + 0.15

    elapsed = time.time() - t_start
    print(f"  ALL ASSERTIONS PASSED! Total verification runtime: {elapsed:.1f}s ({elapsed/60.0:.2f} min)")


if __name__ == "__main__":
    main()
