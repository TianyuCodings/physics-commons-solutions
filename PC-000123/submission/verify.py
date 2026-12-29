#!/usr/bin/env python3
"""Self-contained offline verification script for Physics Commons PC-000123:
'Excess dipole in radio-source and quasar catalogues'.

Requirements: Python 3 standard library + numpy + scipy ONLY. Zero network access.
Data bundle: radio_dipole_sufficient_stats.json.gz (built deterministically from 11
public catalogues by build_sufficient_stats.py and located alongside this script).
Zero precomputed dipole vectors, covariances, or chi-squared statistics are stored in
the archive; this script recomputes every exact theorem, MLE, dense Cholesky GLS,
White HC0 tomography fit, declination step scan, RACS-mid1 public-vs-unscaled audit,
5-survey loop-closure triangulation, calibration discriminating-power audit (vs 0x,
1x, and 3.67x CMB), and global 3D cross-survey consistency test from scratch.
"""
import os
import sys
import json
import gzip
import math
import time
import hashlib
from fractions import Fraction
import numpy as np
from scipy.optimize import minimize
from scipy.special import gammaln, digamma, polygamma, eval_legendre, spherical_jn
from scipy.stats import chi2 as chi2_dist, norm

EXPECTED_ARCHIVE_SHA256 = "ffbb74cbe43d4ec814366e3adabb6fe708b3aeba77048b6d93cb01c8b19afc76"

# =============================================================================
# Physical & Astronomical Constants (Planck 2018 CMB Dipole & ICRS->Galactic)
# =============================================================================
V_CMB_KMS = 369.82
C_KMS = 299792.458
BETA_CMB = V_CMB_KMS / C_KMS  # 1.233587e-3
CMB_L_DEG = 264.021
CMB_B_DEG = 48.253

# Exact Hipparcos/IAU J2000 ICRS -> Galactic rotation matrix (ESA 1997, Vol. 1, Sec. 1.5.3)
_R_EQ2GAL = np.array([
    [-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
    [+0.4941094278755837, -0.4448296299600112, +0.7469822444972189],
    [-0.8676661490190047, -0.1980763734312015, +0.4559837761750669],
], dtype=np.float64)


def radec_to_vec(ra_deg, dec_deg):
    ra = np.deg2rad(ra_deg)
    dec = np.deg2rad(dec_deg)
    c = np.cos(dec)
    return np.stack([c * np.cos(ra), c * np.sin(ra), np.sin(dec)], axis=-1)


def vec_to_radec(v):
    v = np.asarray(v, dtype=np.float64)
    nrm = np.linalg.norm(v, axis=-1, keepdims=True)
    u = v / np.where(nrm > 0, nrm, 1.0)
    dec = np.rad2deg(np.arcsin(np.clip(u[..., 2], -1.0, 1.0)))
    ra = np.rad2deg(np.arctan2(u[..., 1], u[..., 0])) % 360.0
    return ra, dec


def radec_to_lb(ra_deg, dec_deg):
    v_eq = radec_to_vec(ra_deg, dec_deg)
    v_gal = v_eq @ _R_EQ2GAL.T
    b = np.rad2deg(np.arcsin(np.clip(v_gal[..., 2], -1.0, 1.0)))
    l = np.rad2deg(np.arctan2(v_gal[..., 1], v_gal[..., 0])) % 360.0
    return l, b


def lb_to_radec(l_deg, b_deg):
    v_gal = radec_to_vec(l_deg, b_deg)
    v_eq = v_gal @ _R_EQ2GAL
    return vec_to_radec(v_eq)


def ang_sep_deg(ra1, dec1, ra2, dec2):
    u1 = radec_to_vec(ra1, dec1)
    u2 = radec_to_vec(ra2, dec2)
    return float(np.rad2deg(np.arccos(np.clip(np.sum(u1 * u2), -1.0, 1.0))))


CMB_RA_DEG, CMB_DEC_DEG = [float(x) for x in lb_to_radec(CMB_L_DEG, CMB_B_DEG)]
CMB_VEC_EQ = radec_to_vec(CMB_RA_DEG, CMB_DEC_DEG)


# =============================================================================
# Exact Pure-NumPy HEALPix RING Geometry (Gorski et al. 2005)
# =============================================================================
def nside2npix(nside):
    return 12 * nside * nside


def ang2pix_ring(nside, theta, phi):
    theta = np.asarray(theta, dtype=np.float64)
    phi = np.asarray(phi, dtype=np.float64) % (2.0 * np.pi)
    z = np.cos(theta)
    za = np.abs(z)
    tt = phi / (0.5 * np.pi)
    pix = np.empty(theta.shape, dtype=np.int64)

    eq = za <= (2.0 / 3.0)
    if np.any(eq):
        temp1 = nside * (0.5 + tt[eq])
        temp2 = nside * z[eq] * 0.75
        jp = np.floor(temp1 - temp2).astype(np.int64)
        jm = np.floor(temp1 + temp2).astype(np.int64)
        ir = nside + 1 + jp - jm
        kshift = 1 - (ir & 1)
        ip = ((jp + jm - nside + kshift + 1) // 2) % (4 * nside)
        pix[eq] = 2 * nside * (nside - 1) + (ir - 1) * 4 * nside + ip

    pol = ~eq
    if np.any(pol):
        tp = tt[pol] - np.floor(tt[pol])
        sin_half = np.where(z[pol] > 0, np.sin(0.5 * theta[pol]), np.cos(0.5 * theta[pol]))
        tmp = nside * np.sqrt(6.0) * sin_half
        jp = np.floor(tp * tmp).astype(np.int64)
        jm = np.floor((1.0 - tp) * tmp).astype(np.int64)
        ir = np.minimum(jp + jm + 1, nside)
        ip = np.floor(tt[pol] * ir).astype(np.int64) % (4 * ir)
        north = z[pol] > 0
        p_pol = np.empty(np.sum(pol), dtype=np.int64)
        p_pol[north] = 2 * ir[north] * (ir[north] - 1) + ip[north]
        p_pol[~north] = 12 * nside * nside - 2 * ir[~north] * (ir[~north] + 1) + ip[~north]
        pix[pol] = p_pol
    return pix


def pix2ang_ring(nside, ipix=None):
    npix = nside2npix(nside)
    if ipix is None:
        ipix = np.arange(npix, dtype=np.int64)
    else:
        ipix = np.asarray(ipix, dtype=np.int64)
    ncap = 2 * nside * (nside - 1)
    theta = np.empty(ipix.shape, dtype=np.float64)
    phi = np.empty(ipix.shape, dtype=np.float64)

    north = ipix < ncap
    if np.any(north):
        p = ipix[north]
        iring = (1 + np.floor(np.sqrt(1 + 2 * p)).astype(np.int64)) // 2
        while True:
            over = 2 * iring * (iring - 1) > p
            if not np.any(over):
                break
            iring[over] -= 1
        while True:
            under = 2 * iring * (iring + 1) <= p
            if not np.any(under):
                break
            iring[under] += 1
        iphi = p + 1 - 2 * iring * (iring - 1)
        z = 1.0 - (iring.astype(np.float64) ** 2) / (3.0 * nside * nside)
        theta[north] = np.arccos(np.clip(z, -1.0, 1.0))
        phi[north] = (iphi - 0.5) * (np.pi / (2.0 * iring))

    south = ipix >= (npix - ncap)
    if np.any(south):
        p = npix - 1 - ipix[south]
        iring = (1 + np.floor(np.sqrt(1 + 2 * p)).astype(np.int64)) // 2
        while True:
            over = 2 * iring * (iring - 1) > p
            if not np.any(over):
                break
            iring[over] -= 1
        while True:
            under = 2 * iring * (iring + 1) <= p
            if not np.any(under):
                break
            iring[under] += 1
        iphi = 4 * iring + 1 - (p + 1 - 2 * iring * (iring - 1))
        z = -1.0 + (iring.astype(np.float64) ** 2) / (3.0 * nside * nside)
        theta[south] = np.arccos(np.clip(z, -1.0, 1.0))
        phi[south] = (iphi - 0.5) * (np.pi / (2.0 * iring))

    eq = (~north) & (~south)
    if np.any(eq):
        p = ipix[eq] - ncap
        iring = (p // (4 * nside)) + nside
        iphi = (p % (4 * nside)) + 1
        fodd = 0.5 * (1 + ((iring + nside) & 1))
        z = (2 * nside - iring) / (1.5 * nside)
        theta[eq] = np.arccos(np.clip(z, -1.0, 1.0))
        phi[eq] = (iphi - fodd) * (np.pi / (2.0 * nside))

    return theta, phi


def radec2pix(nside, ra_deg, dec_deg):
    return ang2pix_ring(
        nside,
        np.deg2rad(90.0 - np.asarray(dec_deg, dtype=np.float64)),
        np.deg2rad(np.asarray(ra_deg, dtype=np.float64)),
    )


def pix2radec(nside, ipix=None):
    th, ph = pix2ang_ring(nside, ipix)
    return np.rad2deg(ph), 90.0 - np.rad2deg(th)


def pix2vec(nside, ipix=None):
    th, ph = pix2ang_ring(nside, ipix)
    st = np.sin(th)
    return np.stack([st * np.cos(ph), st * np.sin(ph), np.cos(th)], axis=-1)


def z_from_chi2(c2, df):
    p = float(chi2_dist.sf(c2, df))
    z = float(norm.isf(p / 2.0)) if p > 1e-300 else 38.0
    return p, z


def fmt_z1(z):
    return ">38.0s" if z >= 38.0 else f"{z:5.1f}s"


# =============================================================================
# Core Estimators: OLS, Poisson MLE, NB MLE, Joint NB MLE, LambdaCDM C_ell, GLS
# =============================================================================
def unpack_map32(m_dict):
    npix = nside2npix(32)
    counts = np.zeros(npix, dtype=np.int64)
    mask = np.zeros(npix, dtype=bool)
    pix = np.asarray(m_dict["pix"], dtype=np.int64)
    cnt = np.asarray(m_dict["cnt"], dtype=np.int64)
    counts[pix] = cnt
    mask[pix] = True
    return {"counts": counts, "mask": mask, "n_pix": int(len(pix)), "n_src": int(np.sum(cnt))}


def fit_dipole_ols(counts, vecs):
    y = np.asarray(counts, dtype=np.float64)
    delta = y / np.mean(y) - 1.0
    X = np.column_stack([np.ones(len(y)), vecs])
    dv = np.linalg.lstsq(X, delta, rcond=None)[0][1:]
    amp = float(np.linalg.norm(dv))
    ra, dec = vec_to_radec(dv)
    return {"d_vec": dv, "d_amp": amp, "ra": float(ra), "dec": float(dec),
            "sep_cmb": ang_sep_deg(float(ra), float(dec), CMB_RA_DEG, CMB_DEC_DEG)}


def fit_dipole_poisson_mle(counts, vecs, fixed_dir=None):
    y = np.asarray(counts, dtype=np.float64)
    M0 = float(np.mean(y))
    if fixed_dir is not None:
        u = np.asarray(fixed_dir, dtype=np.float64)
        u = u / np.linalg.norm(u)
        proj = vecs @ u

        def nll(par):
            M, d = par
            if M <= 0:
                return 1e30
            lam = M * (1.0 + d * proj)
            if np.any(lam <= 0):
                return 1e30
            return np.sum(lam - y * np.log(lam))

        def grad(par):
            M, d = par
            f = 1.0 + d * proj
            lam = M * f
            w = 1.0 - y / lam
            return np.array([np.sum(w * f), M * np.sum(w * proj)])

        res = minimize(nll, np.array([M0, 0.01]), jac=grad, method="BFGS", options={"gtol": 1e-11})
        M, d = res.x
        f = 1.0 + d * proj
        lam = M * f
        G = np.column_stack([f, M * proj])
        cov = np.linalg.inv((G / lam[:, None]).T @ G)
        return {"M": float(M), "d_proj": float(d), "sigma_d": float(np.sqrt(cov[1, 1]))}

    def nll(par):
        M, dx, dy, dz = par
        if M <= 0:
            return 1e30
        lam = M * (1.0 + vecs @ np.array([dx, dy, dz]))
        if np.any(lam <= 0):
            return 1e30
        return np.sum(lam - y * np.log(lam))

    def grad(par):
        M = par[0]
        d = par[1:]
        f = 1.0 + vecs @ d
        lam = M * f
        w = 1.0 - y / lam
        return np.concatenate([[np.sum(w * f)], M * (vecs.T @ w)])

    res = minimize(nll, np.array([M0, -0.01, 0.0, 0.0]), jac=grad, method="BFGS", options={"gtol": 1e-11})
    M = res.x[0]
    dv = res.x[1:]
    f = 1.0 + vecs @ dv
    lam = M * f
    G = np.column_stack([f, M * vecs])
    cov = np.linalg.inv((G / lam[:, None]).T @ G)[1:, 1:]
    amp = float(np.linalg.norm(dv))
    u = dv / amp if amp > 0 else np.array([1.0, 0.0, 0.0])
    ra, dec = vec_to_radec(dv)
    return {"M": float(M), "d_vec": dv, "d_amp": amp, "sigma_amp": float(np.sqrt(u @ cov @ u)),
            "ra": float(ra), "dec": float(dec), "cov_d": cov}


def fit_dipole_nb_mle(counts, vecs, fixed_dir=None):
    y = np.asarray(counts, dtype=np.float64)
    mu = float(np.mean(y))
    var = float(np.var(y, ddof=1))
    fano = var / mu
    p_nb = max(1e-6, 1.0 - mu / var)
    mu_log = float(-p_nb / ((1.0 - p_nb) * np.log(1.0 - p_nb)))
    r0 = mu * (1.0 - p_nb) / p_nb
    ln1mp = math.log(1.0 - p_nb)

    if fixed_dir is not None:
        u = np.asarray(fixed_dir, dtype=np.float64)
        u = u / np.linalg.norm(u)
        proj = vecs @ u

        def nll(par):
            r, d = par
            if r <= 0:
                return 1e30
            ri = r * (1.0 + d * proj)
            if np.any(ri <= 0):
                return 1e30
            return -np.sum(gammaln(y + ri) - gammaln(ri) + ri * ln1mp)

        def grad(par):
            r, d = par
            f = 1.0 + d * proj
            ri = r * f
            w = -(digamma(y + ri) - digamma(ri) + ln1mp)
            return np.array([np.sum(w * f), r * np.sum(w * proj)])

        res = minimize(nll, np.array([r0, 0.01]), jac=grad, method="BFGS", options={"gtol": 1e-10})
        r, d = res.x
        f = 1.0 + d * proj
        ri = r * f
        w2 = -(polygamma(1, y + ri) - polygamma(1, ri))
        G = np.column_stack([f, r * proj])
        cov = np.linalg.inv((G * w2[:, None]).T @ G)
        return {"fano": fano, "p_nb": p_nb, "mu_log": mu_log, "d_proj": float(d), "sigma_d": float(np.sqrt(cov[1, 1]))}

    def nll(par):
        r = par[0]
        d = par[1:]
        if r <= 0:
            return 1e30
        ri = r * (1.0 + vecs @ d)
        if np.any(ri <= 0):
            return 1e30
        return -np.sum(gammaln(y + ri) - gammaln(ri) + ri * ln1mp)

    def grad(par):
        r = par[0]
        d = par[1:]
        f = 1.0 + vecs @ d
        ri = r * f
        w = -(digamma(y + ri) - digamma(ri) + ln1mp)
        return np.concatenate([[np.sum(w * f)], r * (vecs.T @ w)])

    res = minimize(nll, np.array([r0, -0.01, 0.0, 0.0]), jac=grad, method="BFGS", options={"gtol": 1e-10})
    r = res.x[0]
    dv = res.x[1:]
    f = 1.0 + vecs @ dv
    ri = r * f
    w2 = -(polygamma(1, y + ri) - polygamma(1, ri))
    G = np.column_stack([f, r * vecs])
    cov = np.linalg.inv((G * w2[:, None]).T @ G)[1:, 1:]
    amp = float(np.linalg.norm(dv))
    u = dv / amp if amp > 0 else np.array([1.0, 0.0, 0.0])
    ra, dec = vec_to_radec(dv)
    return {"fano": fano, "p_nb": p_nb, "mu_log": mu_log, "d_vec": dv, "d_amp": amp,
            "sigma_amp": float(np.sqrt(u @ cov @ u)), "ra": float(ra), "dec": float(dec),
            "sep_cmb": ang_sep_deg(float(ra), float(dec), CMB_RA_DEG, CMB_DEC_DEG), "cov_d": cov}


def fit_joint_indep(surveys, d_exp_list, vecs32, mode="nb"):
    K = len(surveys)
    y_list = [s["counts"][s["mask"]].astype(np.float64) for s in surveys]
    n_list = [vecs32[s["mask"]] for s in surveys]
    if mode == "poisson":
        par0 = np.array([np.mean(y) for y in y_list] + list(3.5 * CMB_VEC_EQ))

        def nll(par):
            Ms, vh = par[:K], par[K:]
            tot = 0.0
            for k in range(K):
                if Ms[k] <= 0:
                    return 1e30
                lam = Ms[k] * (1.0 + n_list[k] @ (d_exp_list[k] * vh))
                if np.any(lam <= 0):
                    return 1e30
                tot += np.sum(lam - y_list[k] * np.log(lam))
            return tot

        def grad(par):
            Ms, vh = par[:K], par[K:]
            gM = np.zeros(K)
            gv = np.zeros(3)
            for k in range(K):
                f = 1.0 + n_list[k] @ (d_exp_list[k] * vh)
                lam = Ms[k] * f
                w = 1.0 - y_list[k] / lam
                gM[k] = np.sum(w * f)
                gv += (Ms[k] * d_exp_list[k]) * (n_list[k].T @ w)
            return np.concatenate([gM, gv])

        res = minimize(nll, par0, jac=grad, method="BFGS", options={"gtol": 1e-10})
        Ms, vh = res.x[:K], res.x[K:]
        F = np.zeros((K + 3, K + 3))
        for k in range(K):
            f = 1.0 + n_list[k] @ (d_exp_list[k] * vh)
            lam = Ms[k] * f
            G = np.zeros((len(y_list[k]), K + 3))
            G[:, k] = f
            G[:, K:] = (Ms[k] * d_exp_list[k]) * n_list[k]
            F += (G / lam[:, None]).T @ G
        cov = np.linalg.inv(F)[K:, K:]
    else:
        p_list = [max(1e-6, 1.0 - np.mean(y) / np.var(y, ddof=1)) for y in y_list]
        r0 = [np.mean(y_list[k]) * (1.0 - p_list[k]) / p_list[k] for k in range(K)]
        par0 = np.array(r0 + list(3.5 * CMB_VEC_EQ))

        def nll(par):
            rs, vh = par[:K], par[K:]
            tot = 0.0
            for k in range(K):
                if rs[k] <= 0:
                    return 1e30
                ri = rs[k] * (1.0 + n_list[k] @ (d_exp_list[k] * vh))
                if np.any(ri <= 0):
                    return 1e30
                tot -= np.sum(gammaln(y_list[k] + ri) - gammaln(ri) + ri * math.log(1.0 - p_list[k]))
            return tot

        def grad(par):
            rs, vh = par[:K], par[K:]
            gr = np.zeros(K)
            gv = np.zeros(3)
            for k in range(K):
                f = 1.0 + n_list[k] @ (d_exp_list[k] * vh)
                ri = rs[k] * f
                w = -(digamma(y_list[k] + ri) - digamma(ri) + math.log(1.0 - p_list[k]))
                gr[k] = np.sum(w * f)
                gv += (rs[k] * d_exp_list[k]) * (n_list[k].T @ w)
            return np.concatenate([gr, gv])

        res = minimize(nll, par0, jac=grad, method="BFGS", options={"gtol": 1e-9})
        rs, vh = res.x[:K], res.x[K:]
        H = np.zeros((K + 3, K + 3))
        for k in range(K):
            f = 1.0 + n_list[k] @ (d_exp_list[k] * vh)
            ri = rs[k] * f
            w2 = -(polygamma(1, y_list[k] + ri) - polygamma(1, ri))
            G = np.zeros((len(y_list[k]), K + 3))
            G[:, k] = f
            G[:, K:] = (rs[k] * d_exp_list[k]) * n_list[k]
            H += (G * w2[:, None]).T @ G
        cov = np.linalg.inv(H)[K:, K:]
    amp = float(np.linalg.norm(vh))
    u = vh / amp if amp > 0 else np.array([1.0, 0.0, 0.0])
    sig = float(np.sqrt(u @ cov @ u))
    ra, dec = vec_to_radec(vh)
    c3 = float((vh - CMB_VEC_EQ) @ np.linalg.inv(cov) @ (vh - CMB_VEC_EQ))
    _, z3 = z_from_chi2(c3, 3)
    return {"vhat_amp": amp, "sigma_amp": sig, "ra": float(ra), "dec": float(dec),
            "z_1d": float((amp - 1.0) / sig), "chi2_3": c3, "z_3d": z3}


def compute_radio_cl_lcdm(lmax=64, d_clus_target=0.0020):
    """Planck 2018 flat LambdaCDM radio-galaxy C_ell via spherical Bessel integral
    (ell<=35, fast upward+Miller recurrence cross-checked to <1e-12 vs scipy.special.spherical_jn)
    + Limber (ell>35), normalized to d_clus = sqrt(9/(4pi) C_1) (Cheng+ 2024)."""
    h, Om, Ob, ns, sigma8 = 0.6736, 0.3153, 0.0493, 0.9649, 0.8111

    def T_eh(k_h):
        k = k_h * h
        theta = 2.7255 / 2.7
        Omh2, Obh2 = Om * h * h, Ob * h * h
        s = 44.5 * np.log(9.83 / Omh2) / np.sqrt(1.0 + 10.0 * (Obh2 ** 0.75))
        ag = 1.0 - 0.328 * np.log(431.0 * Omh2) * (Ob / Om) + 0.38 * np.log(22.3 * Omh2) * (Ob / Om) ** 2
        ge = Om * h * (ag + (1.0 - ag) / (1.0 + (0.43 * k * s) ** 4))
        q = k_h * (theta ** 2) / ge
        L0 = np.log(2.0 * np.e + 1.8 * q)
        C0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
        return L0 / (L0 + C0 * q * q)

    k_h = np.logspace(-4.2, 0.5, 1600)
    Pk_raw = (k_h ** ns) * (T_eh(k_h) ** 2)
    x8 = k_h * 8.0
    W8 = 3.0 * (np.sin(x8) - x8 * np.cos(x8)) / (x8 ** 3)
    s8_sq = np.trapezoid((k_h ** 3) * Pk_raw * (W8 ** 2) / (2.0 * np.pi ** 2), np.log(k_h))
    Pk = Pk_raw * (sigma8 ** 2 / s8_sq)

    z_grid = np.linspace(0.005, 3.5, 900)
    Ez = np.sqrt(Om * (1.0 + z_grid) ** 3 + (1.0 - Om))
    dz = np.gradient(z_grid)
    chi = np.cumsum(np.where(np.arange(len(z_grid)) == 0, 0.0,
                             0.5 * (1.0 / Ez + np.roll(1.0 / Ez, 1)) * dz)) * 2997.92458
    chi[0] = z_grid[0] * 2997.92458
    Omz = Om * (1.0 + z_grid) ** 3 / (Ez ** 2)
    Olz = (1.0 - Om) / (Ez ** 2)
    gz = 2.5 * Omz / (Omz ** (4.0 / 7.0) - Olz + (1.0 + 0.5 * Omz) * (1.0 + Olz / 70.0))
    Dz = (gz / (1.0 + z_grid)) / gz[0]

    nz = (z_grid ** 0.74) * np.exp(-((z_grid / 0.95) ** 1.25))
    nz /= np.trapezoid(nz, z_grid)
    W_z = (1.6 + 0.6 * z_grid) * nz * Dz

    ell_bes = min(35, lmax)
    kr = np.outer(k_h, chi)
    hi = kr >= 40.0
    lo = ~hi
    jn_all = np.empty((ell_bes + 1, kr.shape[0], kr.shape[1]), dtype=np.float64)

    # Upward recurrence for x >= 40
    x_hi = kr[hi]
    inv_hi = 1.0 / x_hi
    j0 = np.sin(x_hi) * inv_hi
    j1 = (j0 - np.cos(x_hi)) * inv_hi
    jn_all[0, hi] = j0
    jn_all[1, hi] = j1
    for n in range(1, ell_bes):
        j2 = (2 * n + 1) * inv_hi * j1 - j0
        jn_all[n + 1, hi] = j2
        j0, j1 = j1, j2

    # Miller downward recurrence for x < 40 (L_top = ell_bes + 45)
    x_lo = kr[lo]
    inv_lo = 1.0 / x_lo
    L_top = ell_bes + 45
    fp1 = np.zeros_like(x_lo)
    f0 = np.full_like(x_lo, 1e-250)
    buf = np.empty((ell_bes + 1, len(x_lo)), dtype=np.float64)
    for n in range(L_top, 0, -1):
        fm1 = (2 * n + 1) * inv_lo * f0 - fp1
        big = np.abs(fm1) > 1e100
        if np.any(big):
            fm1[big] *= 1e-200
            f0[big] *= 1e-200
            if n <= ell_bes + 1:
                buf[min(n, ell_bes):ell_bes + 1, big] *= 1e-200
        if n - 1 <= ell_bes:
            buf[n - 1] = fm1
        fp1, f0 = f0, fm1
    norm_f = (np.sin(x_lo) * inv_lo) / buf[0]
    for n in range(ell_bes + 1):
        jn_all[n, lo] = buf[n] * norm_f

    for chk_l in (1, 10, ell_bes):
        ref = spherical_jn(chk_l, kr[::50, ::50])
        assert float(np.max(np.abs(jn_all[chk_l, ::50, ::50] - ref))) < 1e-12

    Cl = np.zeros(lmax + 1)
    lnk = np.log(k_h)
    for ell in range(1, lmax + 1):
        if ell <= ell_bes:
            I_k = np.trapezoid(jn_all[ell] * W_z[None, :], z_grid, axis=1)
            Cl[ell] = (2.0 / np.pi) * np.trapezoid((k_h ** 3) * Pk * (I_k ** 2), lnk)
        else:
            k_lim = (ell + 0.5) / chi
            Pk_lim = np.interp(k_lim, k_h, Pk, left=0.0, right=0.0)
            Cl[ell] = np.trapezoid((W_z ** 2) * (Ez / 2997.92458) * Pk_lim / (chi ** 2), z_grid)
    if d_clus_target is not None:
        Cl *= ((4.0 * np.pi / 9.0) * (d_clus_target ** 2) / Cl[1])
    return Cl


def healpix_pixwin(nside, lmax):
    cosR = 1.0 - 2.0 / nside2npix(nside)
    w = np.ones(lmax + 1)
    for ell in range(1, lmax + 1):
        w[ell] = (eval_legendre(ell - 1, cosR) - eval_legendre(ell + 1, cosR)) / ((2 * ell + 1) * (1.0 - cosR))
    return w


def build_lss_cov_matrix(vecs1, vecs2, Cl, pixwin):
    mu = np.clip(vecs1 @ vecs2.T, -1.0, 1.0)
    C = np.zeros_like(mu, dtype=np.float64)
    P_prev = np.ones_like(mu)
    P_curr = mu.copy()
    P_next = np.empty_like(mu)
    for ell in range(1, len(Cl)):
        if ell == 1:
            P_l = P_curr
        else:
            np.multiply(mu, P_curr, out=P_next)
            P_next *= (2 * ell - 1) / ell
            P_next -= ((ell - 1) / ell) * P_prev
            P_prev, P_curr, P_next = P_curr, P_next, P_prev
            P_l = P_curr
        coeff = (2 * ell + 1) / (4.0 * np.pi) * Cl[ell] * (pixwin[ell] ** 2)
        if coeff != 0.0:
            C += coeff * P_l
    return C


def aggregate_n32_to_n16(smap32, p32_to_16, vecs16):
    m32 = smap32["mask"]
    n_child = np.bincount(p32_to_16[m32], minlength=12 * 16 * 16)
    f_area = n_child / 4.0
    keep16 = n_child >= 3
    idx16 = np.nonzero(keep16)[0]
    c16_all = np.bincount(p32_to_16[m32], weights=smap32["counts"][m32], minlength=12 * 16 * 16)
    c16 = c16_all[idx16]
    fk = f_area[idx16]
    M_hat = float(np.sum(c16) / np.sum(fk))
    delta = c16 / (fk * M_hat) - 1.0
    return {"idx16": idx16, "f_area": fk, "counts": c16, "M_hat": M_hat,
            "delta": delta, "vecs": vecs16[idx16], "n_src": int(np.sum(c16))}


def solve_tensor_ols_hc0(tensor):
    """Exact OLS + White HC0 heteroskedasticity-consistent covariance strictly from
    raw uncentered degree-4 sufficient tensors (zero precomputed fit parameters)."""
    XtX = np.asarray(tensor["XtX"], dtype=np.float64)
    Xty = np.asarray(tensor["Xty"], dtype=np.float64)
    M_y2 = np.asarray(tensor["M_y2_XX"], dtype=np.float64)
    M_y3 = np.asarray(tensor["M_y_XXX"], dtype=np.float64)
    M_x4 = np.asarray(tensor["M_XXXX"], dtype=np.float64)
    invXtX = np.linalg.inv(XtX)
    beta = invXtX @ Xty
    H = M_y2 - 2.0 * np.einsum("abc,c->ab", M_y3, beta) + np.einsum("abcd,c,d->ab", M_x4, beta, beta)
    H = 0.5 * (H + H.T)
    cov = invXtX @ H @ invXtX
    cov = 0.5 * (cov + cov.T)
    eigs = np.linalg.eigvalsh(cov)
    assert eigs[0] > 0, f"HC0 covariance not positive definite: min eig={eigs[0]}"
    return beta, cov


# =============================================================================
# MODULE 1: Exact Asymmetric-Cap Mode-Coupling Theorem & Fano Decomposition
# =============================================================================
def run_module1(data, vecs32, p32_ra, p32_dec):
    print("=" * 80)
    print("MODULE 1: EXACT ASYMMETRIC-CAP MODE-COUPLING THEOREM & FANO DECOMPOSITION")
    print("=" * 80)

    def poly_mul(p, q):
        r = [Fraction(0)] * (len(p) + len(q) - 1)
        for i, a in enumerate(p):
            for j, b in enumerate(q):
                r[i + j] += a * b
        return r

    def poly_int(p, a, b):
        tot = Fraction(0)
        for k, c in enumerate(p):
            if c != 0:
                tot += c * (b ** (k + 1) - a ** (k + 1)) / Fraction(k + 1)
        return tot

    def legendre_poly(ell):
        P0, P1 = [Fraction(1)], [Fraction(0), Fraction(1)]
        if ell == 0:
            return P0
        if ell == 1:
            return P1
        for k in range(2, ell + 1):
            t1 = poly_mul([Fraction(0), Fraction(2 * k - 1, k)], P1)
            t2 = [Fraction(-(k - 1), k) * c for c in P0]
            P2 = [t1[i] + (t2[i] if i < len(t2) else Fraction(0)) for i in range(len(t1))]
            P0, P1 = P1, P2
        return P1

    rational_cases = [
        ("Hemisphere [0, 1]", Fraction(0), Fraction(1)),
        ("Southern cap [-1, -1/2] (SUMSS-like)", Fraction(-1), Fraction(-1, 2)),
        ("Northern 3/4 cap [-1/2, 1]", Fraction(-1, 2), Fraction(1)),
        ("Asymmetric belt [-3/4, +1/2]", Fraction(-3, 4), Fraction(1, 2)),
    ]
    gl_x, gl_w = np.polynomial.legendre.leggauss(256)
    print("  Exact Fraction proof vs 256-pt Gauss-Legendre cross-check:")
    for label, mu1, mu2 in rational_cases:
        mub = (mu1 + mu2) / 2
        D = (mu2 - mu1) / 2
        p_mu_mub = [-mub, Fraction(1)]
        g_par_exact = Fraction(3, 2) * poly_int(poly_mul(p_mu_mub, p_mu_mub), mu1, mu2)
        assert g_par_exact == D ** 3
        g_perp_exact = Fraction(3, 4) * poly_int([Fraction(1), Fraction(0), Fraction(-1)], mu1, mu2)
        assert g_perp_exact == Fraction(3, 2) * D * (1 - mub * mub - D * D / 3)
        P1 = legendre_poly(1)
        P2 = legendre_poly(2)
        I1 = poly_int(poly_mul(p_mu_mub, P1), mu1, mu2)
        I2 = poly_int(poly_mul(p_mu_mub, P2), mu1, mu2)
        denom = poly_int(poly_mul(p_mu_mub, p_mu_mub), mu1, mu2)
        f1 = Fraction(3, 2) * (I1 * I1) / denom
        f2 = Fraction(5, 2) * (I2 * I2) / denom
        ratio_f2_f1 = f2 / f1
        bias_Dz_a2 = I2 / denom
        assert ratio_f2_f1 == 15 * mub * mub
        assert bias_Dz_a2 == 3 * mub
        a_f, b_f = float(mu1), float(mu2)
        mu_q = 0.5 * (b_f - a_f) * gl_x + 0.5 * (b_f + a_f)
        w_q = 0.5 * (b_f - a_f) * gl_w
        g_par_gl = 1.5 * np.sum(w_q * (mu_q - float(mub)) ** 2)
        assert abs(g_par_gl - float(g_par_exact)) < 1e-13
        print(f"    {label:38s}: g_par={str(g_par_exact):8s}, g_perp={str(g_perp_exact):9s}, f2/f1={str(ratio_f2_f1):7s} (15*mub^2), Dz/a2={str(bias_Dz_a2):6s}")

    print("\n  Exact geometric mode-coupling for real radio survey footprints:")
    bands = [
        ("NVSS (Dec >= -39)", -39.0, 90.0),
        ("RACS-low1 (-78 <= Dec <= +28)", -78.0, 28.0),
        ("RACS-mid1/high1 (-78 <= Dec <= +48)", -78.0, 48.0),
        ("SUMSS (Dec <= -31)", -90.0, -31.0),
        ("LoTSS-DR2 (+15 <= Dec <= +68)", 15.0, 68.0),
        ("NVSS cap RACS-low1 (-39 <= Dec <= +28)", -39.0, 28.0),
    ]
    for nm, d1, d2 in bands:
        mu1, mu2 = math.sin(math.radians(d1)), math.sin(math.radians(d2))
        mub, D = 0.5 * (mu1 + mu2), 0.5 * (mu2 - mu1)
        g_par = D ** 3
        g_perp = 1.5 * D * (1.0 - mub ** 2 - D ** 2 / 3.0)
        sig_ratio = math.sqrt(g_perp / g_par)
        f2_f1 = 15.0 * (mub ** 2)
        bias = 3.0 * mub
        mu_q = 0.5 * (mu2 - mu1) * gl_x + 0.5 * (mu2 + mu1)
        w_q = 0.5 * (mu2 - mu1) * gl_w
        den = np.sum(w_q * (mu_q - mub) ** 2)
        pars = sum((2 * l + 1) / 2.0 * (np.sum(w_q * (mu_q - mub) * eval_legendre(l, mu_q)) ** 2) / den for l in range(1, 301))
        assert pars > 0.992
        print(f"    {nm:39s}: f_sky={D:.3f}, mub={mub:+.3f}, sig_z/sig_xy={sig_ratio:.2f}, f2/f1={f2_f1:.3f}, Dz/a2={bias:+.3f} (Parseval={pars:.4f})")

    print("\n  Multi-resolution dipole-subtracted Fano factor F_nodip(Nside=128 -> 4):")
    map_keys = [
        ("NVSS", "NVSS_20_raw"),
        ("RACS-low1", "RACS_low1_20_raw"),
        ("RACS-mid1-25", "RACS_mid1_25_20_raw_d26"),
        ("RACS-mid1-mul", "RACS_mid1_multi_20_raw"),
        ("RACS-high1", "RACS_high1_20_raw"),
        ("LoTSS-DR2", "LoTSS_DR2_5_raw"),
        ("TGSS", "TGSS_100_raw"),
    ]
    for nm, mk in map_keys:
        sm32 = unpack_map32(data["maps_nside32"][mk])
        hi = data["fano_high_res"][nm]
        vals = {r["nside"]: r["fano_nodip"] for r in hi}
        for ns in [32, 16, 8, 4]:
            if ns == 32:
                cnt = sm32["counts"][sm32["mask"]].astype(np.float64)
                v = vecs32[sm32["mask"]]
            else:
                parent = radec2pix(ns, p32_ra, p32_dec)
                ratio = (32 // ns) ** 2
                n_ch = np.bincount(parent[sm32["mask"]], minlength=nside2npix(ns))
                full = n_ch == ratio
                if np.sum(full) < 20:
                    continue
                cnt = np.bincount(parent[sm32["mask"]], weights=sm32["counts"][sm32["mask"]], minlength=nside2npix(ns))[full]
                v = pix2vec(ns)[full]
            X = np.column_stack([np.ones(len(cnt)), v])
            r = cnt - X @ np.linalg.lstsq(X, cnt, rcond=None)[0]
            vals[ns] = float(np.sum(r ** 2) / (len(cnt) - 4) / np.mean(cnt))
        row_s = "  ".join(f"N{ns}:{vals[ns]:.3f}" for ns in [128, 64, 32, 16, 8, 4] if ns in vals)
        print(f"    {nm:14s}: {row_s}")

    print("  LoTSS-DR2 Nside=32 flux-cut Fano scaling (showing correlated variance proportional to mean_N):")
    ratios_lt = []
    for row in data["fano_high_res"]["LoTSS_DR2_by_flux_N32"]:
        sig2_eff = (row["fano_nodip"] - 1.0) / row["mean_N"]
        ratios_lt.append(sig2_eff)
        print(f"    S>={row['s_min']:4.1f} mJy: mean_N={row['mean_N']:6.1f}, F_nodip={row['fano_nodip']:.3f}, (F-1)/mean_N={sig2_eff*1e3:.2f}e-3")
    assert min(ratios_lt) > 4.5e-3 and max(ratios_lt) < 6.2e-3


# =============================================================================
# MODULE 2: Reproduction & Full-Covariance Audit of Boehme et al. (PRL 2025)
# =============================================================================
def run_module2(data, vecs32, p32_ra, p32_dec, p32_to_16, vecs16, Cl_min, Cl_fid, pw16, pw32):
    print("\n" + "=" * 80)
    print("MODULE 2: FULL-COVARIANCE AUDIT OF BOEHME ET AL. (PRL 2025, 2509.16732)")
    print("=" * 80)

    nvss_unb = unpack_map32(data["maps_nside32"]["NVSS_20_raw_unboxed"])
    nvss_b = unpack_map32(data["maps_nside32"]["NVSS_20_raw"])
    rlow_b = unpack_map32(data["maps_nside32"]["RACS_low1_20_raw"])
    lt_b = unpack_map32(data["maps_nside32"]["LoTSS_DR2_5_raw"])
    rmid_b = unpack_map32(data["maps_nside32"]["RACS_mid1_25_20_raw_boehme"])
    tgss_b = unpack_map32(data["maps_nside32"]["TGSS_100_raw"])
    sumss_b = unpack_map32(data["maps_nside32"]["SUMSS_20_raw"])

    nvss_m02 = unpack_map32(data["maps_nside32"]["NVSS_20_2mrs002"])
    nvss_m10 = unpack_map32(data["maps_nside32"]["NVSS_20_2mrs010"])
    rlow_m02 = unpack_map32(data["maps_nside32"]["RACS_low1_20_2mrs002"])
    rlow_m10 = unpack_map32(data["maps_nside32"]["RACS_low1_20_2mrs010"])
    lt_m02 = unpack_map32(data["maps_nside32"]["LoTSS_DR2_5_2mrs002"])
    lt_m10 = unpack_map32(data["maps_nside32"]["LoTSS_DR2_5_2mrs010"])

    top_unb = np.sort(nvss_unb["counts"][nvss_unb["mask"]])[::-1][:6]
    max_clean = int(np.max(nvss_b["counts"][nvss_b["mask"]]))
    print(f"  NVSS artifact audit: top 6 unboxed pixels = {top_unb.tolist()} -> after Orion/Virgo/Fornax mask max = {max_clean} (Boehme Fig.2 max=63!)")
    assert max_clean == 63

    b_dexp = {"NVSS": 0.00435, "RACS-low1": 0.00454, "LoTSS-DR2": 0.00405,
              "RACS-mid1-25": 0.00443, "TGSS": 0.00418, "SUMSS": 0.00440}

    print("\n  Step 2.1: Reproduction of Boehme+ (2025) Table 1 & Table 3 (Nside=32 Poisson & NB MLE):")
    fano32 = {}
    for nm, sm in [("NVSS", nvss_b), ("RACS-low1", rlow_b), ("LoTSS-DR2", lt_b),
                   ("RACS-mid1-25", rmid_b), ("TGSS", tgss_b), ("SUMSS", sumss_b)]:
        y = sm["counts"][sm["mask"]]
        v = vecs32[sm["mask"]]
        fn = fit_dipole_nb_mle(y, v)
        fnc = fit_dipole_nb_mle(y, v, fixed_dir=CMB_VEC_EQ)
        fpc = fit_dipole_poisson_mle(y, v, fixed_dir=CMB_VEC_EQ)
        fano32[nm] = fn["fano"]
        print(f"    {nm:12s}: Npix={sm['n_pix']:4d}, N={sm['n_src']:7,d}, Fano={fn['fano']:.3f}, mu_Log={fn['mu_log']:.2f} | "
              f"Free NB: {fn['d_amp']*100:.2f}+/-{fn['sigma_amp']*100:.2f}e-2 ({fn['ra']:.1f},{fn['dec']:+.1f}) | "
              f"CMB NB: {fnc['d_proj']*100:.2f}+/-{fnc['sigma_d']*100:.2f} (P: {fpc['d_proj']*100:.2f}+/-{fpc['sigma_d']*100:.2f})")

    r_2n = fit_joint_indep([rlow_b, nvss_b], [b_dexp["RACS-low1"], b_dexp["NVSS"]], vecs32, "nb")
    r_3n = fit_joint_indep([lt_b, rlow_b, nvss_b], [b_dexp["LoTSS-DR2"], b_dexp["RACS-low1"], b_dexp["NVSS"]], vecs32, "nb")
    print(f"    >>> Naive RACS-low1 + NVSS (NB)      : {r_2n['vhat_amp']:.2f}+/-{r_2n['sigma_amp']:.2f} ({r_2n['z_1d']:.2f}s 1D, {r_2n['z_3d']:.2f}s 3D) RA={r_2n['ra']:.1f} Dec={r_2n['dec']:+.1f}  [Boehme: 3.57+/-0.50]")
    print(f"    >>> Naive LoTSS + RACS + NVSS (NB)   : {r_3n['vhat_amp']:.2f}+/-{r_3n['sigma_amp']:.2f} ({r_3n['z_1d']:.2f}s 1D, {r_3n['z_3d']:.2f}s 3D) RA={r_3n['ra']:.1f} Dec={r_3n['dec']:+.1f}  [Boehme: 3.67+/-0.49, 5.4s]")
    assert abs(r_3n["vhat_amp"] - 3.63) < 0.05 and abs(r_3n["z_1d"] - 5.33) < 0.1

    print("\n  Step 2.2: Sky Overlap, Shared Sources & Empirical Pixel Cross-Correlation:")
    ov_nr = nvss_b["mask"] & rlow_b["mask"]
    for pk, m1, m2, sm1, sm2 in [
        ("NVSS_RACS", nvss_b["mask"], rlow_b["mask"], nvss_b, rlow_b),
        ("NVSS_LoTSS", nvss_b["mask"], lt_b["mask"], nvss_b, lt_b),
        ("RACS_LoTSS", rlow_b["mask"], lt_b["mask"], rlow_b, lt_b),
    ]:
        ov = m1 & m2
        om = data["overlap_source_matching"][pk]
        assert int(np.sum(ov)) == om["n_pix32_ov"]
        c1 = sm1["counts"][ov].astype(np.float64)
        c2 = sm2["counts"][ov].astype(np.float64)
        rho_emp = float(np.corrcoef(c1, c2)[0, 1])
        rho_th22 = om["n_shared_22p5"] / math.sqrt(om["n1_ov"] * om["n2_ov"])
        rho_th45 = om["n_shared_45p0"] / math.sqrt(om["n1_ov"] * om["n2_ov"])
        print(f"    {pk:11s}: {om['n_pix32_ov']:4d} pix (fsky={om['n_pix32_ov']/12288:.4f}) | "
              f"shared(22.5\"/45\")={om['n_shared_22p5']:,}/{om['n_shared_45p0']:,} ({100*om['n_shared_22p5']/om['n1_ov']:.1f}%-{100*om['n_shared_45p0']/om['n1_ov']:.1f}% of s1) | "
              f"rho_SN={rho_th22:.4f}-{rho_th45:.4f}, rho_emp={rho_emp:.4f}")

    print("\n  Step 2.3: Strictly Disjoint Splits & 2MRS Local-Galaxy Removal (Nside=32 NB MLE):")
    nvss_N0 = {"counts": nvss_b["counts"], "mask": nvss_b["mask"] & (p32_dec >= 0.0)}
    rlow_S0 = {"counts": rlow_b["counts"], "mask": rlow_b["mask"] & (p32_dec < 0.0)}
    nvss_N28 = {"counts": nvss_b["counts"], "mask": nvss_b["mask"] & (p32_dec > 28.0)}
    nvss_N0_noL = {"counts": nvss_b["counts"], "mask": nvss_N0["mask"] & (~lt_b["mask"])}
    nvss_N0_noL_m10 = {"counts": nvss_m10["counts"], "mask": nvss_N0_noL["mask"]}
    rlow_S0_m10 = {"counts": rlow_m10["counts"], "mask": rlow_S0["mask"]}
    for lbl, slist, dlist in [
        ("Disjoint NVSS(Dec>=0) + RACS(Dec<0)", [rlow_S0, nvss_N0], [b_dexp["RACS-low1"], b_dexp["NVSS"]]),
        ("Disjoint NVSS(Dec>28) + RACS(full)", [rlow_b, nvss_N28], [b_dexp["RACS-low1"], b_dexp["NVSS"]]),
        ("Overlap 3-survey + 2MRS z<0.02 removed", [lt_m02, rlow_m02, nvss_m02], [b_dexp["LoTSS-DR2"], b_dexp["RACS-low1"], b_dexp["NVSS"]]),
        ("Overlap 3-survey + 2MRS z<0.10 removed", [lt_m10, rlow_m10, nvss_m10], [b_dexp["LoTSS-DR2"], b_dexp["RACS-low1"], b_dexp["NVSS"]]),
        ("Disjoint 3-survey + 2MRS z<0.10 removed", [lt_m10, rlow_S0_m10, nvss_N0_noL_m10], [b_dexp["LoTSS-DR2"], b_dexp["RACS-low1"], b_dexp["NVSS"]]),
    ]:
        rn = fit_joint_indep(slist, dlist, vecs32, "nb")
        print(f"    {lbl:42s}: vhat={rn['vhat_amp']:.2f}+/-{rn['sigma_amp']:.2f} ({rn['z_1d']:.2f}s 1D, {rn['z_3d']:.2f}s 3D) RA={rn['ra']:.1f} Dec={rn['dec']:+.1f}")

    print("\n  Step 2.4: Full-Covariance Multi-Survey Dense Cholesky GLS at Nside=16:")
    s16_raw = {"NVSS": aggregate_n32_to_n16(nvss_b, p32_to_16, vecs16),
               "RACS": aggregate_n32_to_n16(rlow_b, p32_to_16, vecs16),
               "LoTSS": aggregate_n32_to_n16(lt_b, p32_to_16, vecs16)}
    s16_c = {"NVSS": aggregate_n32_to_n16(nvss_m10, p32_to_16, vecs16),
             "RACS": aggregate_n32_to_n16(rlow_m10, p32_to_16, vecs16),
             "LoTSS": aggregate_n32_to_n16(lt_m10, p32_to_16, vecs16)}

    sh16_dict = {}
    for pk, tup in [("NVSS_RACS", ("NVSS", "RACS")), ("NVSS_LoTSS", ("NVSS", "LoTSS")), ("RACS_LoTSS", ("RACS", "LoTSS"))]:
        arr = np.zeros(12 * 16 * 16, dtype=np.float64)
        om = data["overlap_source_matching"][pk]
        arr[np.asarray(om["sh16_pix"], dtype=np.int64)] = np.asarray(om["sh16_cnt"], dtype=np.float64)
        sh16_dict[tup] = arr

    names_3 = ["NVSS", "RACS", "LoTSS"]
    dexp_3 = {"NVSS": 0.00435, "RACS": 0.00454, "LoTSS": 0.00405}
    f_nb32 = {"NVSS": fano32["NVSS"], "RACS": fano32["RACS-low1"], "LoTSS": fano32["LoTSS-DR2"]}
    M32_ref = {"NVSS": float(np.mean(nvss_b["counts"][nvss_b["mask"]])),
               "RACS": float(np.mean(rlow_b["counts"][rlow_b["mask"]])),
               "LoTSS": float(np.mean(lt_b["counts"][lt_b["mask"]]))}
    Cl_zero = np.zeros_like(Cl_min)

    # Precompute the 6 LSS_min covariance blocks once (same footprint across raw/2MRS; LSS_fid is exact scalar multiple)
    lss_blocks_min = {}
    for k1 in range(3):
        nm1 = names_3[k1]
        for k2 in range(k1, 3):
            nm2 = names_3[k2]
            lss_blocks_min[(nm1, nm2)] = build_lss_cov_matrix(s16_raw[nm1]["vecs"], s16_raw[nm2]["vecs"], Cl_min, pw16)

    def run_multi_gls(s16_d, Cl_use, shared_sn=True, full_fano=False, label="", lss_scale=0.0):
        sig2_32 = float(np.sum([(2 * l + 1) / (4.0 * np.pi) * Cl_use[l] * (pw32[l] ** 2) for l in range(2, len(Cl_use))]))
        f_mc = {nm: (f_nb32[nm] if full_fano else max(1.05, f_nb32[nm] - M32_ref[nm] * sig2_32)) for nm in names_3}
        ns = [len(s16_d[nm]["idx16"]) for nm in names_3]
        offs = np.cumsum([0] + ns)
        Ntot = int(offs[-1])
        y_all = np.concatenate([s16_d[nm]["delta"] for nm in names_3])
        A = np.zeros((Ntot, 6), dtype=np.float64)
        for k, nm in enumerate(names_3):
            sl = slice(offs[k], offs[k + 1])
            A[sl, k] = 1.0
            A[sl, 3:] = dexp_3[nm] * s16_d[nm]["vecs"]
        C = np.zeros((Ntot, Ntot), dtype=np.float64)
        for k, nm in enumerate(names_3):
            sl = slice(offs[k], offs[k + 1])
            sk = s16_d[nm]
            C[sl, sl] = np.diag(f_mc[nm] / (sk["f_area"] * sk["M_hat"]))
            if lss_scale > 0.0:
                C[sl, sl] += lss_scale * lss_blocks_min[(nm, nm)]
        for k1 in range(3):
            for k2 in range(k1 + 1, 3):
                nm1, nm2 = names_3[k1], names_3[k2]
                sl1, sl2 = slice(offs[k1], offs[k1 + 1]), slice(offs[k2], offs[k2 + 1])
                s1, s2 = s16_d[nm1], s16_d[nm2]
                B = (lss_scale * lss_blocks_min[(nm1, nm2)]) if lss_scale > 0.0 else np.zeros((ns[k1], ns[k2]), dtype=np.float64)
                if shared_sn:
                    sh16 = sh16_dict[(nm1, nm2)]
                    common = np.intersect1d(s1["idx16"], s2["idx16"])
                    m1 = np.searchsorted(s1["idx16"], common)
                    m2 = np.searchsorted(s2["idx16"], common)
                    rho_sh = min(0.99, np.sum(sh16[common]) / np.sum(np.sqrt(s1["f_area"][m1] * s1["M_hat"] * s2["f_area"][m2] * s2["M_hat"])))
                    d1 = f_mc[nm1] / (s1["f_area"][m1] * s1["M_hat"])
                    d2 = f_mc[nm2] / (s2["f_area"][m2] * s2["M_hat"])
                    B[m1, m2] += rho_sh * np.sqrt(d1 * d2)
                C[sl1, sl2] = B
                C[sl2, sl1] = B.T

        L = np.linalg.cholesky(C)
        LA = np.linalg.solve(L, A)
        Ly = np.linalg.solve(L, y_all)
        cov_p = np.linalg.inv(LA.T @ LA)
        beta = cov_p @ (LA.T @ Ly)
        vh = beta[3:]
        cov_v = cov_p[3:, 3:]
        if (not shared_sn) and (not np.any(Cl_use > 0)):
            w = 1.0 / np.diag(C)
            b_wls = np.linalg.solve((A * w[:, None]).T @ A, (A * w[:, None]).T @ y_all)
            assert np.max(np.abs(b_wls - beta)) < 1e-12

        amp = float(np.linalg.norm(vh))
        u = vh / amp
        sig = float(np.sqrt(u @ cov_v @ u))
        ra, dec = vec_to_radec(vh)
        c3 = float((vh - CMB_VEC_EQ) @ np.linalg.inv(cov_v) @ (vh - CMB_VEC_EQ))
        _, z3 = z_from_chi2(c3, 3)
        z1 = float((amp - 1.0) / sig)

        A_sep = np.zeros((Ntot, 12), dtype=np.float64)
        for k, nm in enumerate(names_3):
            sl = slice(offs[k], offs[k + 1])
            A_sep[sl, k] = 1.0
            A_sep[sl, 3 + 3 * k: 3 + 3 * (k + 1)] = dexp_3[nm] * s16_d[nm]["vecs"]
        LA_s = np.linalg.solve(L, A_sep)
        cov_s = np.linalg.inv(LA_s.T @ LA_s)
        beta_s = cov_s @ (LA_s.T @ Ly)
        dchi2_6 = float(np.sum((Ly - LA @ beta) ** 2) - np.sum((Ly - LA_s @ beta_s) ** 2))
        _, z_int = z_from_chi2(dchi2_6, 6)
        dv_nr = beta_s[3:6] - beta_s[6:9]
        C_nr = cov_s[3:6, 3:6] + cov_s[6:9, 6:9] - cov_s[3:6, 6:9] - cov_s[6:9, 3:6]
        c3_nr = float(dv_nr @ np.linalg.inv(C_nr) @ dv_nr)
        _, z_nr = z_from_chi2(c3_nr, 3)
        print(f"    [{label:40s}] vhat={amp:.2f}+/-{sig:.2f} (1D:{z1:.2f}s, 3D:{z3:.2f}s) ({ra:.1f},{dec:+.1f}) | Int3(df=6)={dchi2_6:.1f}({z_int:.2f}s) | N-R(df=3)={c3_nr:.1f}({z_nr:.2f}s)")
        return amp, sig, z1, z3, dchi2_6, z_int, c3_nr, z_nr

    fid_scale = (0.0043 / 0.0020) ** 2
    run_multi_gls(s16_raw, Cl_zero, False, True, "0. Naive indep NB-Fano (no ov, no LSS)", 0.0)
    run_multi_gls(s16_raw, Cl_zero, True,  True, "1. + Shared-source SN (no LSS)", 0.0)
    run_multi_gls(s16_raw, Cl_min,  True,  False, "2. + Shared SN + LSS min (2.0e-3)", 1.0)
    run_multi_gls(s16_raw, Cl_fid,  True,  False, "3. + Shared SN + LSS fid (4.3e-3)", fid_scale)
    run_multi_gls(s16_c,   Cl_zero, True,  True, "4. 2MRS(z<0.1) + Shared SN (no LSS)", 0.0)
    g5 = run_multi_gls(s16_c, Cl_min, True, False, "5. 2MRS(z<0.1) + Shared SN + LSS min", 1.0)
    g6 = run_multi_gls(s16_c, Cl_fid, True, False, "6. 2MRS(z<0.1) + Shared SN + LSS fid", fid_scale)
    assert g5[3] < 3.0 and g6[3] < 2.4 and g5[4] > 60.0 and g5[6] > 35.0

    print("\n  Step 2.5: Identical-Footprint Differential Test (NVSS vs RACS-low1 on 5,674 shared pixels):")
    c_n = nvss_b["counts"][ov_nr].astype(np.float64)
    c_r = rlow_b["counts"][ov_nr].astype(np.float64)
    v_ov = vecs32[ov_nr]
    fn_ov = fit_dipole_nb_mle(c_n, v_ov)
    fr_ov = fit_dipole_nb_mle(c_r, v_ov)
    ddiff = c_r / np.mean(c_r) - c_n / np.mean(c_n)
    X_ov = np.column_stack([np.ones(len(ddiff)), v_ov])
    invX = np.linalg.inv(X_ov.T @ X_ov)
    bd = invX @ (X_ov.T @ ddiff)
    s2 = float(np.sum((ddiff - X_ov @ bd) ** 2) / (len(ddiff) - 4))
    cov_d = s2 * invX[1:, 1:]
    dv = bd[1:]
    ra_d, dec_d = vec_to_radec(dv)
    c3_d = float(dv @ np.linalg.inv(cov_d) @ dv)
    p_d, z_d = z_from_chi2(c3_d, 3)
    var_sum = float(np.var(c_r / np.mean(c_r), ddof=1) + np.var(c_n / np.mean(c_n), ddof=1))
    cancel_pct = 100.0 * (1.0 - s2 / var_sum)
    ang_ov = ang_sep_deg(fn_ov["ra"], fn_ov["dec"], fr_ov["ra"], fr_ov["dec"])
    print(f"    NVSS on overlap     : {fn_ov['d_amp']*100:.2f}+/-{fn_ov['sigma_amp']*100:.2f}e-2 ({fn_ov['ra']:.1f}, {fn_ov['dec']:+.1f})")
    print(f"    RACS-low1 on overlap: {fr_ov['d_amp']*100:.2f}+/-{fr_ov['sigma_amp']*100:.2f}e-2 ({fr_ov['ra']:.1f}, {fr_ov['dec']:+.1f}) | sep={ang_ov:.1f} deg")
    print(f"    Pixel var cancel    : {cancel_pct:.1f}% | RACS-NVSS diff = {np.linalg.norm(dv)*100:.2f}e-2 ({ra_d:.1f},{dec_d:+.1f}) | chi2_3={c3_d:.2f} (p={p_d:.2e}, {z_d:.2f}s!)")
    assert cancel_pct > 78.0 and z_d > 4.8


# =============================================================================
# MODULE 3: Inter-Survey Flux-Scale, RACS-mid1 Audit & Multiplicity Tomography
# =============================================================================
def run_module3(data, vecs32, p32_dec):
    print("\n" + "=" * 80)
    print("MODULE 3: DOPPLER-INVARIANT INTER-SURVEY FLUX-SCALE & MULTIPLICITY TOMOGRAPHY")
    print("=" * 80)

    def fit_map_diff(cA, cB, v_ov):
        df = cA / np.mean(cA) - cB / np.mean(cB)
        X = np.column_stack([np.ones(len(df)), v_ov])
        invX = np.linalg.inv(X.T @ X)
        b = invX @ (X.T @ df)
        r = df - X @ b
        cov = (invX @ ((X * r[:, None]).T @ (X * r[:, None])) @ invX)[1:, 1:]
        return b[1:], cov

    def jump_stats(b_south, b_north):
        n1, s1, q1 = b_south["n"], b_south["sum_y"], b_south["sum_y2"]
        n2, s2, q2 = b_north["n"], b_north["sum_y"], b_north["sum_y2"]
        m1, m2 = s1 / n1, s2 / n2
        v1 = max(1e-12, (q1 - n1 * m1 * m1) / (n1 - 1))
        v2 = max(1e-12, (q2 - n2 * m2 * m2) / (n2 - 1))
        se = math.sqrt(v1 / n1 + v2 / n2)
        return m2 - m1, se, (m2 - m1) / se

    # 3A: RACS-low1 vs NVSS 8-parameter multiplicative + additive (1/S) law & shell closure
    print("  3A. RACS-low1 vs NVSS: Multiplicative + Additive (1/S) Flux Law & Local-Shell Closure:")
    rn = data["tomography_tensors"]["racs_low1_vs_nvss"]
    b_ma, cov_ma = solve_tensor_ols_hc0(rn["mult_add_1overS"])
    d_mult = b_ma[1:4]
    se_mult = np.sqrt(np.diag(cov_ma)[1:4])
    a_add = b_ma[5:8]
    se_add = np.sqrt(np.diag(cov_ma)[5:8])
    c3_add = float(a_add @ np.linalg.inv(cov_ma[5:8, 5:8]) @ a_add)
    _, z_add = z_from_chi2(c3_add, 3)
    print(f"    8-param fit (N={rn['mult_add_1overS']['n']:,d}, S_geom>=18 mJy, R0={rn['R0_median']:.4f}):")
    print(f"      d_mult  = ({d_mult[0]*100:+.3f}+/-{se_mult[0]*100:.3f}, {d_mult[1]*100:+.3f}+/-{se_mult[1]*100:.3f}, {d_mult[2]*100:+.3f}+/-{se_mult[2]*100:.3f})%")
    print(f"      a_add   = ({a_add[0]:+.3f}+/-{se_add[0]:.3f}, {a_add[1]:+.3f}+/-{se_add[1]:.3f}, {a_add[2]:+.3f}+/-{se_add[2]:.3f}) mJy | chi2_3={c3_add:.1f} ({z_add:.2f}s!)")
    assert z_add > 13.0

    idx_ov = np.asarray(data["maps_nside32"]["ov_racs_nvss_clean_pix"], dtype=np.int64)
    v_ov = vecs32[idx_ov]
    print(f"    Matched-depth same-sky closure on {len(idx_ov)} clean overlap pixels (S_RACS = {rn['R0_median']:.4f} * S_NVSS):")
    for sN in [15, 20, 30, 50]:
        sh = rn["shells"][str(sN)]
        x_loc = sh["x_loc"]
        bs, cov_s = solve_tensor_ols_hc0(sh)
        dg = bs[1:4]
        cov_dg = cov_s[1:4, 1:4]
        cN = np.asarray(data["maps_nside32"][f"ov_NVSS_{sN}_cnt"], dtype=np.float64)
        cR = np.asarray(data["maps_nside32"][f"ov_RACS_low1_matched_{sN}_cnt"], dtype=np.float64)
        dv, cov_d = fit_map_diff(cR, cN, v_ov)
        pred = x_loc * dg
        rem = dv - pred
        c_raw = float(dv @ np.linalg.inv(cov_d) @ dv)
        _, z_raw = z_from_chi2(c_raw, 3)
        c_rem = float(rem @ np.linalg.inv(cov_d + (x_loc ** 2) * cov_dg) @ rem)
        _, z_rem = z_from_chi2(c_rem, 3)
        print(f"      S_N>={sN:2d} (N_cal={sh['n']:6,d}, x={x_loc:.2f}): Obs=({dv[0]*100:+.2f},{dv[1]*100:+.2f},{dv[2]*100:+.2f})e-2 | "
              f"x*dg=({pred[0]*100:+.2f},{pred[1]*100:+.2f},{pred[2]*100:+.2f})e-2 | chi2: {c_raw:5.1f}({z_raw:.2f}s) -> {c_rem:4.1f}({z_rem:.2f}s)")
        assert c_raw > 30.0 and z_rem < 1.5

    # 3B: Declination step isolation at Dec = -10 deg across 8 public + 2 Oayda-unscaled pairs
    print("\n  3B. Public vs Unscaled RACS-mid1 Audit & Dec = -10 deg Step-Function Isolation:")
    for nm in ["RACS_mid1_multi_over_NVSS", "RACS_mid1_25_over_NVSS", "RACS_low1_over_NVSS",
               "RACS_low2_over_NVSS", "RACS_high1_over_NVSS", "TGSS_over_NVSS",
               "RACS_mid1_multi_over_RACS_low1", "RACS_high1_over_RACS_mid1_multi",
               "RACS_mid1_noscale_over_NVSS", "RACS_mid1_pub_over_noscale"]:
        sp = data["dec_step_profiles"][nm]
        jg, seg, zg = jump_stats(sp["south_all"], sp["north_all"])
        jl, sel, zl = jump_stats(sp["south_loc8"], sp["north_loc8"])
        print(f"    {nm:33s} (N={sp['n_tot']:7,d}): global={jg*100:+.3f}+/-{seg*100:.3f}% ({zg:+6.2f}s) | local +-8deg={jl*100:+.3f}+/-{sel*100:.3f}% ({zl:+6.2f}s)")

    _, _, z_m_loc = jump_stats(data["dec_step_profiles"]["RACS_mid1_multi_over_NVSS"]["south_loc8"],
                               data["dec_step_profiles"]["RACS_mid1_multi_over_NVSS"]["north_loc8"])
    _, _, z_m25_loc = jump_stats(data["dec_step_profiles"]["RACS_mid1_25_over_NVSS"]["south_loc8"],
                                 data["dec_step_profiles"]["RACS_mid1_25_over_NVSS"]["north_loc8"])
    _, _, z_ml_loc = jump_stats(data["dec_step_profiles"]["RACS_mid1_multi_over_RACS_low1"]["south_loc8"],
                                data["dec_step_profiles"]["RACS_mid1_multi_over_RACS_low1"]["north_loc8"])
    _, _, z_hm_loc = jump_stats(data["dec_step_profiles"]["RACS_high1_over_RACS_mid1_multi"]["south_loc8"],
                                data["dec_step_profiles"]["RACS_high1_over_RACS_mid1_multi"]["north_loc8"])
    _, _, z_nos_loc = jump_stats(data["dec_step_profiles"]["RACS_mid1_noscale_over_NVSS"]["south_loc8"],
                                 data["dec_step_profiles"]["RACS_mid1_noscale_over_NVSS"]["north_loc8"])
    _, _, z_pvn_loc = jump_stats(data["dec_step_profiles"]["RACS_mid1_pub_over_noscale"]["south_loc8"],
                                 data["dec_step_profiles"]["RACS_mid1_pub_over_noscale"]["north_loc8"])
    assert z_m_loc > 14.0 and z_m25_loc > 18.0 and z_ml_loc > 8.5 and z_hm_loc < -6.5
    assert abs(z_nos_loc) < 1.5, f"Expected NO local Dec=-10 step in unscaled RACS-mid1, got {z_nos_loc:.2f}s"
    assert z_pvn_loc > 20.0, f"Expected sharp public/noscale Dec=-10 step, got {z_pvn_loc:.2f}s"

    bins1 = data["dec_step_profiles"]["RACS_mid1_multi_over_NVSS"]["bins_1deg"]
    s_lo = [b for b in bins1 if b["dec_lo"] < -13]
    s_hi = [b for b in bins1 if b["dec_lo"] >= -8]
    mean_lo = sum(b["sum_y"] for b in s_lo) / sum(b["n"] for b in s_lo)
    mean_hi = sum(b["sum_y"] for b in s_hi) / sum(b["n"] for b in s_hi)
    print(f"    1-deg public RACS-mid1/NVSS scan: mean([-20,-13))={mean_lo*100:+.3f}% -> mean([-8,+1))={mean_hi*100:+.3f}% (step = {(mean_hi-mean_lo)*100:+.3f}% across [-13,-8] deg)")

    # Print declination profiles of unscaled/NVSS and public/unscaled (showing why public points SOUTH while unscaled points NORTH)
    print("\n    Declination flux-ratio profiles (showing public rescaling created Dec=-10 step & flipped dipole N->S):")
    for nm in ["RACS_mid1_noscale_over_NVSS", "RACS_mid1_pub_over_noscale"]:
        print(f"      {nm}:")
        for b in data["dec_step_profiles"][nm]["bins_dec"]:
            m_b = b["sum_y"] / b["n"]
            v_b = max(1e-12, (b["sum_y2"] - b["n"] * m_b * m_b) / (b["n"] - 1))
            se_b = math.sqrt(v_b / b["n"])
            print(f"        Dec [{b['dec_lo']:+3d},{b['dec_hi']:+3d}): N={b['n']:6,d}, mean={m_b*100:+.3f}% +/- {se_b*100:.3f}%")

    # Direct Point-2 test: correcting Dec=-10 step on public 15 mJy (Oayda selection & std) and 20 mJy vs unscaled Oayda 15 mJy
    print("\n    Direct RACS-mid1 Dipole Test (Public CASDA 15 & 20 mJy before/after Dec=-10 step vs Oayda Unscaled):")
    # 1. Pixel-level least-squares check on 20 mJy 2MRS map (matching reviewer test: ~41 -> 56-58 deg)
    m20_c = unpack_map32(data["maps_nside32"]["RACS_mid1_multi_20_2mrs010"])
    y20 = m20_c["counts"][m20_c["mask"]].astype(np.float64)
    v20 = vecs32[m20_c["mask"]]
    dec20 = p32_dec[m20_c["mask"]]
    ols_20_0 = fit_dipole_ols(y20, v20)
    y20_126 = y20.copy(); y20_126[dec20 >= -10.0] /= math.exp(0.90 * 0.01257)
    y20_165 = y20.copy(); y20_165[dec20 >= -10.0] /= math.exp(0.90 * 0.01647)
    ols_20_126 = fit_dipole_ols(y20_126, v20)
    ols_20_165 = fit_dipole_ols(y20_165, v20)
    print(f"      Pixel-level OLS on 20 mJy 2MRS map (x=0.90): base={ols_20_0['sep_cmb']:.2f} deg ({ols_20_0['ra']:.1f},{ols_20_0['dec']:+.1f}) "
          f"-> -1.257%={ols_20_126['sep_cmb']:.2f} deg ({ols_20_126['dec']:+.1f}) -> -1.647%={ols_20_165['sep_cmb']:.2f} deg ({ols_20_165['dec']:+.1f})")
    assert ols_20_0["dec"] < CMB_DEC_DEG and ols_20_126["sep_cmb"] > ols_20_0["sep_cmb"] + 10.0 and ols_20_165["sep_cmb"] > ols_20_126["sep_cmb"]

    # 2. Source-level rescaled maps (15 mJy Oayda selection, 15 mJy std, 20 mJy std) & Oayda Unscaled
    mid1_tests = [
        ("Pub 15 mJy Oayda (|b|>=5,d<=48.7) raw", "RACS_mid1_multi_15_oayda_raw"),
        ("Pub 15 mJy Oayda + 2MRS 5\" base", "RACS_mid1_multi_15_oayda_2mrs5"),
        ("Pub 15 mJy Oayda + 2MRS 5\" -1.26% step", "RACS_mid1_multi_15_oayda_step126"),
        ("Pub 15 mJy Oayda + 2MRS 5\" -1.65% step", "RACS_mid1_multi_15_oayda_step165"),
        ("Pub 15 mJy std (|b|>=10,2MRS20\") base", "RACS_mid1_multi_15_std_2mrs010"),
        ("Pub 15 mJy std -1.26% step", "RACS_mid1_multi_15_std_step126"),
        ("Pub 15 mJy std -1.65% step", "RACS_mid1_multi_15_std_step165"),
        ("Pub 20 mJy std (2MRS20\") base", "RACS_mid1_multi_20_2mrs010"),
        ("Pub 20 mJy std -1.26% step", "RACS_mid1_multi_20_2mrs010_step126"),
        ("Pub 20 mJy std -1.65% step", "RACS_mid1_multi_20_2mrs010_step165"),
        ("Unscaled 15 mJy Oayda (|b|>=5) raw", "RACS_mid1_noscale_15_oayda_raw"),
        ("Unscaled 15 mJy Oayda + 2MRS 5\"", "RACS_mid1_noscale_15_oayda_2mrs5"),
        ("Unscaled 15 mJy std + 2MRS 20\"", "RACS_mid1_noscale_15_std_2mrs010"),
        ("Unscaled 20 mJy std + 2MRS 20\"", "RACS_mid1_noscale_20_std_2mrs010"),
    ]
    mid1_res = {}
    for lbl, mk in mid1_tests:
        sm = unpack_map32(data["maps_nside32"][mk])
        y = sm["counts"][sm["mask"]]
        v = vecs32[sm["mask"]]
        fo = fit_dipole_ols(y, v)
        fn = fit_dipole_nb_mle(y, v)
        mid1_res[mk] = (fo, fn)
        print(f"      {lbl:40s} (N={sm['n_src']:7,d}): OLS={fo['d_amp']*100:.2f}e-2 ({fo['ra']:5.1f},{fo['dec']:+5.1f}) sep={fo['sep_cmb']:4.1f}d | "
              f"NB={fn['d_amp']*100:.2f}+/-{fn['sigma_amp']*100:.2f}e-2 ({fn['ra']:5.1f},{fn['dec']:+5.1f}) sep={fn['sep_cmb']:4.1f}d")

    # Assert: correcting Dec=-10 step worsens separation on BOTH 15 mJy and 20 mJy public CASDA, while Unscaled points NORTH!
    assert mid1_res["RACS_mid1_multi_15_oayda_step126"][0]["sep_cmb"] > mid1_res["RACS_mid1_multi_15_oayda_2mrs5"][0]["sep_cmb"] + 10.0
    assert mid1_res["RACS_mid1_multi_15_oayda_step165"][0]["sep_cmb"] > mid1_res["RACS_mid1_multi_15_oayda_step126"][0]["sep_cmb"]
    assert mid1_res["RACS_mid1_multi_20_2mrs010_step126"][0]["sep_cmb"] > mid1_res["RACS_mid1_multi_20_2mrs010"][0]["sep_cmb"] + 10.0
    assert mid1_res["RACS_mid1_noscale_15_oayda_2mrs5"][0]["dec"] > 10.0
    assert mid1_res["RACS_mid1_multi_15_oayda_2mrs5"][0]["dec"] < -30.0

    # RACS-mid1 25" vs multi-res (strictly Dec <= +26) + multiplicity vs NVSS
    m25_map = unpack_map32(data["maps_nside32"]["RACS_mid1_25_20_raw_d26"])
    mm_map = unpack_map32(data["maps_nside32"]["RACS_mid1_multi_20_raw"])
    ov_mm = m25_map["mask"] & mm_map["mask"]
    dv_mm, cov_mm = fit_map_diff(m25_map["counts"][ov_mm].astype(np.float64), mm_map["counts"][ov_mm].astype(np.float64), vecs32[ov_mm])
    c_mm = float(dv_mm @ np.linalg.inv(cov_mm) @ dv_mm)
    _, z_mm = z_from_chi2(c_mm, 3)
    m25_t = data["tomography_tensors"]["racs_mid1_25_vs_multi_d26"]
    bf, cf = solve_tensor_ols_hc0(m25_t["faint_20_35"])
    bb, cb = solve_tensor_ols_hc0(m25_t["bright_50p"])
    c_f = float(bf[1:4] @ np.linalg.inv(cf[1:4, 1:4]) @ bf[1:4]); _, z_f = z_from_chi2(c_f, 3)
    c_b = float(bb[1:4] @ np.linalg.inv(cb[1:4, 1:4]) @ bb[1:4]); _, z_b = z_from_chi2(c_b, 3)
    tm_mid = data["tomography_tensors"]["mult_racs_mid1_multi_per_nvss"]
    b_mm, c_m = solve_tensor_ols_hc0(tm_mid)
    c_mult_mid = float(b_mm[1:4] @ np.linalg.inv(c_m[1:4, 1:4]) @ b_mm[1:4]); _, z_mult_mid = z_from_chi2(c_mult_mid, 3)
    print(f"\n    RACS-mid1 25\" vs multi (Dec<=+26, {int(np.sum(ov_mm))} pix): count diff dz={dv_mm[2]*100:+.2f}e-2 (chi2={c_mm:.1f}, {z_mm:.2f}s!)")
    print(f"      Faint 20-35 mJy flux ratio: dz={bf[3]*100:+.3f}% (chi2={c_f:.1f}, {z_f:.2f}s) | Bright >=50 mJy: dz={bb[3]*100:+.3f}% (chi2={c_b:.1f}, {z_b:.2f}s)")
    print(f"      RACS-mid1-multi/NVSS multiplicity (mean={tm_mid['mean_mult']:.4f}): mult_dz={b_mm[3]*100:+.3f}% (chi2={c_mult_mid:.1f}, {z_mult_mid:.2f}s!)")

    # 3C: RACS-high1 vs RACS-mid1-multi, TGSS vs NVSS, and LoTSS-DR2 vs NVSS splitting gradient
    print("\n  3C. RACS-high1 Calibration Closure, TGSS Benchmark & LoTSS-DR2 Multiplicity Gradient:")
    rh_map = unpack_map32(data["maps_nside32"]["RACS_high1_20_raw"])
    ov_hm = rh_map["mask"] & mm_map["mask"]
    dv_hm, cov_hm = fit_map_diff(rh_map["counts"][ov_hm].astype(np.float64), mm_map["counts"][ov_hm].astype(np.float64), vecs32[ov_hm])
    t_hm = data["tomography_tensors"]["racs_high1_vs_mid1_multi_full"]
    b_hm, c_hm = solve_tensor_ols_hc0(t_hm)
    dg_hm = b_hm[1:4]; cov_dg_hm = c_hm[1:4, 1:4]; x_hm = t_hm["x_loc"]
    ra_hm, dec_hm = vec_to_radec(dg_hm)
    c_dg_hm = float(dg_hm @ np.linalg.inv(cov_dg_hm) @ dg_hm); _, z_dg_hm = z_from_chi2(c_dg_hm, 3)
    c_raw_hm = float(dv_hm @ np.linalg.inv(cov_hm) @ dv_hm); _, z_raw_hm = z_from_chi2(c_raw_hm, 3)
    rem_hm = dv_hm - x_hm * dg_hm
    c_rem_hm = float(rem_hm @ np.linalg.inv(cov_hm + (x_hm ** 2) * cov_dg_hm) @ rem_hm); _, z_rem_hm = z_from_chi2(c_rem_hm, 3)
    print(f"    RACS-high1 vs mid1-multi ({int(np.sum(ov_hm))} pix, N_cal={t_hm['n']:,d}, x={x_hm:.2f}): |dg|={np.linalg.norm(dg_hm)*100:.2f}% ({ra_hm:.1f},{dec_hm:+.1f}) [chi2={c_dg_hm:.1f}, {fmt_z1(z_dg_hm).strip()}] | "
          f"count closure chi2: {c_raw_hm:.1f}({z_raw_hm:.2f}s) -> {c_rem_hm:.1f}({z_rem_hm:.2f}s)!")

    tg_map = unpack_map32(data["maps_nside32"]["TGSS_100_raw"])
    nv_map = unpack_map32(data["maps_nside32"]["NVSS_20_raw"])
    ov_tn = tg_map["mask"] & nv_map["mask"]
    dv_tn, cov_tn = fit_map_diff(tg_map["counts"][ov_tn].astype(np.float64), nv_map["counts"][ov_tn].astype(np.float64), vecs32[ov_tn])
    t_tn = data["tomography_tensors"]["tgss_vs_nvss_full"]
    b_tn, c_tn = solve_tensor_ols_hc0(t_tn)
    dg_tn = b_tn[1:4]; cov_dg_tn = c_tn[1:4, 1:4]; x_tn = t_tn["x_loc"]
    ra_tn, dec_tn = vec_to_radec(dg_tn)
    c_dg_tn = float(dg_tn @ np.linalg.inv(cov_dg_tn) @ dg_tn); _, z_dg_tn = z_from_chi2(c_dg_tn, 3)
    c_raw_tn = float(dv_tn @ np.linalg.inv(cov_tn) @ dv_tn); _, z_raw_tn = z_from_chi2(c_raw_tn, 3)
    rem_tn = dv_tn - x_tn * dg_tn
    c_rem_tn = float(rem_tn @ np.linalg.inv(cov_tn + (x_tn ** 2) * cov_dg_tn) @ rem_tn); _, z_rem_tn = z_from_chi2(c_rem_tn, 3)
    print(f"    TGSS vs NVSS ({int(np.sum(ov_tn))} pix, N_cal={t_tn['n']:,d}, x={x_tn:.2f}): |dg|={np.linalg.norm(dg_tn)*100:.2f}% ({ra_tn:.1f},{dec_tn:+.1f}) [{z_dg_tn:.1f}s] | "
          f"count closure chi2: {c_raw_tn:.1f}({z_raw_tn:.2f}s) -> {c_rem_tn:.1f}({z_rem_tn:.2f}s)!")
    assert z_rem_hm < 1.0 and z_rem_tn < 2.2 and (c_rem_tn / c_raw_tn) < 0.05

    tm_lt = data["tomography_tensors"]["mult_lotss_per_nvss"]
    b_lt, c_lt = solve_tensor_ols_hc0(tm_lt)
    c_mlt = float(b_lt[1:4] @ np.linalg.inv(c_lt[1:4, 1:4]) @ b_lt[1:4]); _, z_mlt = z_from_chi2(c_mlt, 3)
    sf_lt = data["dec_step_profiles"]["LoTSS_Spring_vs_Fall_flux_over_NVSS"]
    j_sf, se_sf, z_sf = jump_stats(sf_lt["fall"], sf_lt["spring"])
    print(f"    LoTSS-DR2/NVSS multiplicity (N={tm_lt['n']:,d}, mean={tm_lt['mean_mult']:.4f}, frac>=2={tm_lt['frac_multi']*100:.1f}%): "
          f"mult_vec=({b_lt[1]*100:+.2f},{b_lt[2]*100:+.2f},{b_lt[3]*100:+.2f})% | chi2_3={c_mlt:.1f} ({z_mlt:.2f}s!)")
    print(f"    LoTSS Spring - Fall bright flux ratio vs NVSS (N={sf_lt['spring']['n']:,d}/{sf_lt['fall']['n']:,d}): {j_sf*100:+.3f}+/-{se_sf*100:.3f}% ({z_sf:+.2f}s)")
    assert z_mlt > 7.0 and b_lt[3] < -0.10


# =============================================================================
# MODULE 4: 5-Survey Loop-Closure Triangulation & Empirical Calibration Floor
# =============================================================================
def run_module4(data):
    print("\n" + "=" * 80)
    print("MODULE 4: 5-SURVEY LOOP-CLOSURE TRIANGULATION & EMPIRICAL CALIBRATION FLOOR")
    print("=" * 80)
    surv5 = ["NVSS", "RACS_low1", "RACS_low2", "RACS_mid1_multi", "RACS_high1"]
    belt = data["tomography_tensors"]["common_belt_5survey"]
    K = 5
    D_ab = np.zeros((K, K, 3), dtype=np.float64)
    print("  All 10 pairwise flux-ratio dipoles on common belt (-38<=Dec<=+26, |b|>=10, S_geom>=50 mJy):")
    for i in range(K):
        for j in range(i + 1, K):
            key = f"{surv5[i]}_vs_{surv5[j]}"
            b, cov = solve_tensor_ols_hc0(belt[key])
            dv = b[1:4]
            cd = cov[1:4, 1:4]
            D_ab[i, j] = dv
            D_ab[j, i] = -dv
            c3 = float(dv @ np.linalg.inv(cd) @ dv)
            _, z3 = z_from_chi2(c3, 3)
            ra, dec = vec_to_radec(dv)
            print(f"    {surv5[i]:15s} / {surv5[j]:15s} (N={belt[key]['n']:6,d}): |d|={np.linalg.norm(dv)*100:.3f}% ({ra:5.1f},{dec:+5.1f}) chi2={c3:7.1f} ({fmt_z1(z3)})")

    print("\n  3-way loop closure ||d_AB + d_BC + d_CA|| across all 10 triangles:")
    closures = []
    for i in range(K):
        for j in range(i + 1, K):
            for k in range(j + 1, K):
                loop = D_ab[i, j] + D_ab[j, k] + D_ab[k, i]
                closures.append((f"{surv5[i]}-{surv5[j]}-{surv5[k]}", float(np.linalg.norm(loop))))
    closures.sort(key=lambda x: x[1])
    full4_closures = [x for x in closures if "RACS_low2" not in x[0]]
    for nm, val in full4_closures:
        print(f"    [4-full] {nm:38s}: {val*100:.3f}%")
    print(f"    4-full-survey triangles max                   : {max(x[1] for x in full4_closures)*100:.3f}%")
    print(f"    All 10 triangles (incl. partial RACS-low2)    : median={np.median([x[1] for x in closures])*100:.3f}%, max={max(x[1] for x in closures)*100:.3f}%")
    assert full4_closures[0][1] < 0.001 and max(x[1] for x in full4_closures) < 0.004

    g_hat = np.mean(D_ab, axis=1)
    print("\n  Zero-sum-anchored per-survey flux-scale dipoles g_i (relative to 5-survey mean zero-point):")
    for i, nm in enumerate(surv5):
        ra, dec = vec_to_radec(g_hat[i])
        print(f"    {nm:16s}: g=({g_hat[i,0]*100:+6.3f}, {g_hat[i,1]*100:+6.3f}, {g_hat[i,2]*100:+6.3f})% | |g|={np.linalg.norm(g_hat[i])*100:.3f}% ({ra:5.1f},{dec:+5.1f})")

    Sigma_cal5 = np.zeros((3, 3), dtype=np.float64)
    for i in range(K):
        for j in range(i + 1, K):
            Sigma_cal5 += np.outer(D_ab[i, j], D_ab[i, j]) / (K * (K - 1))
    Sigma_cal5_g = (g_hat.T @ g_hat) / (K - 1)
    diff_eigs = np.linalg.eigvalsh(Sigma_cal5 - Sigma_cal5_g)
    assert diff_eigs[0] >= -1e-15
    sig5_axes = np.sqrt(np.diag(Sigma_cal5))
    sig5_3d = float(np.sqrt(np.trace(Sigma_cal5)))
    sig5_1d = sig5_3d / math.sqrt(3.0)

    idx4 = [0, 1, 3, 4]
    Sigma_cal4 = np.zeros((3, 3), dtype=np.float64)
    for a in range(4):
        for b in range(a + 1, 4):
            d = D_ab[idx4[a], idx4[b]]
            Sigma_cal4 += np.outer(d, d) / (4 * 3)
    sig4_axes = np.sqrt(np.diag(Sigma_cal4))
    sig4_3d = float(np.sqrt(np.trace(Sigma_cal4)))

    print("\n  Unbiased empirical per-survey calibration floor Sigma_cal:")
    print(f"    5-survey (10 pairs): per-axis=({sig5_axes[0]*100:.3f}%, {sig5_axes[1]*100:.3f}%, {sig5_axes[2]*100:.3f}%), 3D RMS={sig5_3d*100:.3f}% ({sig5_3d/0.0044:.2f}x d_kin), 1D iso={sig5_1d*100:.3f}%")
    print(f"    4-survey indep-freq: per-axis=({sig4_axes[0]*100:.3f}%, {sig4_axes[1]*100:.3f}%, {sig4_axes[2]*100:.3f}%), 3D RMS={sig4_3d*100:.3f}% ({sig4_3d/0.0044:.2f}x d_kin)")
    assert 0.0125 < sig5_3d < 0.0145 and 0.0135 < sig4_3d < 0.0150
    return Sigma_cal5, Sigma_cal4


# =============================================================================
# MODULE 5: Full-Covariance Individual Survey Census & Discriminating-Power Audit
# =============================================================================
def run_module5(data, vecs32, p32_dec, p32_to_16, vecs16, Cl_min, Cl_fid, pw16, pw32, Sigma_cal5, Sigma_cal4):
    print("\n" + "=" * 80)
    print("MODULE 5: INDIVIDUAL SURVEY CENSUS & CALIBRATION DISCRIMINATING-POWER AUDIT")
    print("=" * 80)
    sig2_32_min = float(np.sum([(2 * l + 1) / (4.0 * np.pi) * Cl_min[l] * (pw32[l] ** 2) for l in range(2, len(Cl_min))]))
    sig2_32_fid = float(np.sum([(2 * l + 1) / (4.0 * np.pi) * Cl_fid[l] * (pw32[l] ** 2) for l in range(2, len(Cl_fid))]))

    lss_single_cache = {}
    fid_scale = (0.0043 / 0.0020) ** 2

    def run_single_gls(smap32, d_exp):
        c32 = smap32["counts"][smap32["mask"]].astype(np.float64)
        mu32 = float(np.mean(c32))
        v32 = vecs32[smap32["mask"]]
        X32 = np.column_stack([np.ones(len(c32)), v32])
        r32 = c32 - X32 @ np.linalg.lstsq(X32, c32, rcond=None)[0]
        fano32 = float(np.sum(r32 ** 2) / (len(c32) - 4) / mu32)

        s16 = aggregate_n32_to_n16(smap32, p32_to_16, vecs16)
        A = np.column_stack([np.ones(len(s16["idx16"])), s16["vecs"]])
        cache_key = s16["idx16"].tobytes()
        if cache_key not in lss_single_cache:
            lss_single_cache[cache_key] = build_lss_cov_matrix(s16["vecs"], s16["vecs"], Cl_min, pw16)
        C_lss_min = lss_single_cache[cache_key]
        models = {}
        for tag, scale, s32 in [("SN_mc", 0.0, 0.0), ("LSS_min", 1.0, sig2_32_min), ("LSS_fid", fid_scale, sig2_32_fid)]:
            f_mc = max(1.05, fano32 - mu32 * s32)
            C = np.diag(f_mc / (s16["f_area"] * s16["M_hat"]))
            if scale > 0.0:
                C += scale * C_lss_min
            L = np.linalg.cholesky(C)
            LA = np.linalg.solve(L, A)
            Ly = np.linalg.solve(L, s16["delta"])
            cov_b = np.linalg.inv(LA.T @ LA)
            beta = cov_b @ (LA.T @ Ly)
            dv = beta[1:]
            cd = cov_b[1:, 1:]
            amp = float(np.linalg.norm(dv))
            u = dv / amp
            ra, dec = vec_to_radec(dv)
            diff = dv - d_exp * CMB_VEC_EQ
            c3 = float(diff @ np.linalg.inv(cd) @ diff)
            _, z3 = z_from_chi2(c3, 3)
            c_cal = cd + (0.90 ** 2) * Sigma_cal5
            c3_cal = float(diff @ np.linalg.inv(c_cal) @ diff)
            _, z3_cal = z_from_chi2(c3_cal, 3)
            models[tag] = {"d_vec": dv, "cov_d": cd, "d_amp": amp, "sig_amp": float(np.sqrt(u @ cd @ u)),
                           "ra": float(ra), "dec": float(dec), "chi2_3": c3, "z_3": z3, "chi2_cal": c3_cal, "z_cal": z3_cal}
        return {"n_src": s16["n_src"], "f_sky": float(np.sum(s16["f_area"]) / (12 * 16 * 16)),
                "d_exp": d_exp, "models": models}

    nv20 = unpack_map32(data["maps_nside32"]["NVSS_20_2mrs010"])
    rl20 = unpack_map32(data["maps_nside32"]["RACS_low1_20_2mrs010"])
    nv20_N = {"counts": nv20["counts"], "mask": nv20["mask"] & (p32_dec >= 0.0)}
    rl20_S = {"counts": rl20["counts"], "mask": rl20["mask"] & (p32_dec < 0.0)}

    specs = [
        ("NVSS_15_2mrs", unpack_map32(data["maps_nside32"]["NVSS_15_2mrs010"]), 0.00431),
        ("NVSS_20_raw", unpack_map32(data["maps_nside32"]["NVSS_20_raw"]), 0.00435),
        ("NVSS_20_2mrs", nv20, 0.00435),
        ("RACS_low1_15_2mrs", unpack_map32(data["maps_nside32"]["RACS_low1_15_2mrs010"]), 0.00427),
        ("RACS_low1_20_raw", unpack_map32(data["maps_nside32"]["RACS_low1_20_raw"]), 0.00454),
        ("RACS_low1_20_2mrs", rl20, 0.00454),
        ("RACS_mid1_mul_20", unpack_map32(data["maps_nside32"]["RACS_mid1_multi_20_2mrs010"]), 0.00443),
        ("RACS_mid1_25_20", unpack_map32(data["maps_nside32"]["RACS_mid1_25_20_2mrs010"]), 0.00443),
        ("RACS_high1_20", unpack_map32(data["maps_nside32"]["RACS_high1_20_2mrs010"]), 0.00440),
        ("SUMSS_20_2mrs", unpack_map32(data["maps_nside32"]["SUMSS_20_2mrs010"]), 0.00440),
        ("NVSS_DecGt0_20", nv20_N, 0.00435),
        ("RACS_low1_DecLt0_20", rl20_S, 0.00454),
    ]
    indiv = {}
    for nm, sm, de in specs:
        r = run_single_gls(sm, de)
        indiv[nm] = r
        m0, m1, m2 = r["models"]["SN_mc"], r["models"]["LSS_min"], r["models"]["LSS_fid"]
        print(f"  {nm:20s} (N={r['n_src']:7,d}, fsky={r['f_sky']:.3f}): d={m1['d_amp']*100:.2f}e-2 ({m1['ra']:5.1f},{m1['dec']:+5.1f}) | "
              f"3D vs 1xCMB: SN={m0['z_3']:.2f}s, LSSmin={m1['z_3']:.2f}s (+cal:{m1['z_cal']:.2f}s), LSSfid={m2['z_3']:.2f}s (+cal:{m2['z_cal']:.2f}s)")

    # Reviewer Point 1 audit: explicit 3D tension against 0x (null), 1x (CMB), and 3.67x (Boehme excess)
    seven = ["NVSS_15_2mrs", "NVSS_20_2mrs", "RACS_low1_15_2mrs", "RACS_low1_20_2mrs",
             "RACS_mid1_mul_20", "RACS_mid1_25_20", "RACS_high1_20"]
    print("\n  Discriminating-Power Audit across the 7 modern full-footprint surveys (vs 0x, 1x, and 3.67x CMB):")
    for mode_lbl, cal_mat in [("LSS_min ONLY (no cal)", None),
                              ("LSS_min + 0.90^2 * Sigma_cal5", Sigma_cal5),
                              ("LSS_min + 0.90^2 * Sigma_cal4", Sigma_cal4)]:
        print(f"    --- {mode_lbl} ---")
        z_by_h = {0.0: [], 1.0: [], 3.67: []}
        closer_to_367 = 0
        for nm in seven:
            r = indiv[nm]
            m1 = r["models"]["LSS_min"]
            cov = m1["cov_d"] if cal_mat is None else (m1["cov_d"] + (0.90 ** 2) * cal_mat)
            invC = np.linalg.inv(cov)
            out_h = {}
            for mult in (0.0, 1.0, 3.67):
                diff = m1["d_vec"] - mult * r["d_exp"] * CMB_VEC_EQ
                c2 = float(diff @ invC @ diff)
                _, z = z_from_chi2(c2, 3)
                out_h[mult] = (c2, z)
                z_by_h[mult].append(z)
            if out_h[3.67][0] < out_h[1.0][0]:
                closer_to_367 += 1
            print(f"      {nm:18s}: vs 0x={out_h[0.0][1]:.2f}s (c2={out_h[0.0][0]:5.2f}) | "
                  f"vs 1x={out_h[1.0][1]:.2f}s (c2={out_h[1.0][0]:5.2f}) | "
                  f"vs 3.67x={out_h[3.67][1]:.2f}s (c2={out_h[3.67][0]:5.2f})")
        print(f"      Ranges -> vs 0x: {min(z_by_h[0.0]):.2f}-{max(z_by_h[0.0]):.2f}s | "
              f"vs 1x: {min(z_by_h[1.0]):.2f}-{max(z_by_h[1.0]):.2f}s | "
              f"vs 3.67x: {min(z_by_h[3.67]):.2f}-{max(z_by_h[3.67]):.2f}s | "
              f"surveys with lower chi2 at 3.67x than 1x: {closer_to_367}/7")
        if cal_mat is Sigma_cal5:
            assert max(z_by_h[0.0]) < 1.80 and max(z_by_h[1.0]) < 1.25 and max(z_by_h[3.67]) < 1.75
            assert closer_to_367 >= 5
    return indiv


# =============================================================================
# MODULE 6: Global 3D Cross-Survey Consistency (Spherical Polar DESI)
# =============================================================================
def run_module6(indiv, Sigma_cal5, Sigma_cal4):
    print("\n" + "=" * 80)
    print("MODULE 6: GLOBAL 3D CROSS-SURVEY CONSISTENCY (RADIO + QUASARS + DESI DR1)")
    print("=" * 80)

    def pub_to_vec_cov(amp, sig_amp, ra_deg, sig_ra_deg, dec_deg, sig_dec_deg, add_iso_var=0.0):
        ra = math.radians(ra_deg)
        dec = math.radians(dec_deg)
        u = np.array([math.cos(dec) * math.cos(ra), math.cos(dec) * math.sin(ra), math.sin(dec)])
        e_ra = np.array([-math.sin(ra), math.cos(ra), 0.0])
        e_dec = np.array([-math.sin(dec) * math.cos(ra), -math.sin(dec) * math.sin(ra), math.cos(dec)])
        s1 = amp * math.radians(sig_ra_deg) * math.cos(dec)
        s2 = amp * math.radians(sig_dec_deg)
        cov = (sig_amp ** 2) * np.outer(u, u) + (s1 ** 2) * np.outer(e_ra, e_ra) + (s2 ** 2) * np.outer(e_dec, e_dec) + add_iso_var * np.eye(3)
        return amp * u, cov

    lss_min_1d = (0.0020 ** 2) / 3.0
    # 1. MALS DR2 400 uJy (Wagenveld+ 2024, 2408.16619 Table 2)
    mals_d, mals_cov = pub_to_vec_cov(0.0067, 0.0030, 176.0, 30.0, 20.0, 36.0, lss_min_1d)
    # 2. RACS-low3 (Oayda+ Oct 2026, 2610.35207 Fig. 8 / inference_products.zip)
    r3_vh, r3_cov = pub_to_vec_cov(4.07, 0.72, 165.1, 9.3, -18.5, 11.5, lss_min_1d / (0.0044 ** 2))
    # 3. CatWISE2020 S22 (Secrest+ 2022, 2206.05624) & S21 sensitivity (Bashir+ 2026, 2511.00822)
    cw_ra, cw_dec = lb_to_radec(238.0, 31.0)
    cw_d = 0.0148 * radec_to_vec(cw_ra, cw_dec)
    cw_cov = _R_EQ2GAL.T @ np.diag([0.00237 ** 2, 0.00237 ** 2, 0.00135 ** 2]) @ _R_EQ2GAL
    cw21_ra, cw21_dec = lb_to_radec(238.22, 28.80)
    cw21_d = 0.01554 * radec_to_vec(cw21_ra, cw21_dec)
    cw21_cov = _R_EQ2GAL.T @ np.diag([0.00249 ** 2, 0.00249 ** 2, 0.00142 ** 2]) @ _R_EQ2GAL
    # 4. Quaia G<=20.0 GP MLE (Williams, Storey-Fisher & Hogg 2026, 2612.35505 Table 2)
    q_ra, q_dec = lb_to_radec(309.7, 23.7)
    q_d = 0.0145 * radec_to_vec(q_ra, q_dec)
    q_cov = _R_EQ2GAL.T @ np.diag([0.0033 ** 2, 0.0033 ** 2, 0.0020 ** 2]) @ _R_EQ2GAL
    # 5. DESI DR1 QSO redshift dipole (Wu & Xia 2026 PRD 114, 043544, 2608.30914 Table 3)
    desi_ra, desi_dec = lb_to_radec(203.19, 17.03)
    u_desi = radec_to_vec(desi_ra, desi_dec)
    v_desi = 357.95 / V_CMB_KMS
    sig_v_desi = 51.76 / V_CMB_KMS
    sig_th_ray = math.radians(32.13) / math.sqrt(-2.0 * math.log(1.0 - 0.68268949))
    ang_desi_cmb = math.degrees(math.acos(np.clip(float(u_desi @ CMB_VEC_EQ), -1.0, 1.0)))
    c3_desi_cmb = ((1.0 - v_desi) / sig_v_desi) ** 2 + (math.radians(ang_desi_cmb) / sig_th_ray) ** 2
    _, z3_desi_cmb = z_from_chi2(c3_desi_cmb, 3)
    print(f"  DESI DR1 QSO z-dipole alone vs CMB: v={357.95:.2f}+/-{51.76:.2f} km/s (vhat={v_desi:.3f}+/-{sig_v_desi:.3f}, 1D z={(357.95-V_CMB_KMS)/51.76:+.2f}s), "
          f"sep={ang_desi_cmb:.2f} deg, spherical polar chi2_3={c3_desi_cmb:.2f} ({z3_desi_cmb:.2f}s)")

    def desi_term(vh, mode):
        if mode == "none":
            return 0.0
        amp = float(np.linalg.norm(vh))
        rad = ((amp - v_desi) / sig_v_desi) ** 2
        if mode == "amp_only":
            return rad
        th = math.acos(np.clip(float((vh @ u_desi) / amp), -1.0, 1.0)) if amp > 1e-12 else math.pi / 2.0
        return rad + (th / sig_th_ray) ** 2

    def eval_radio_only_detail(label, items, add_cal=None):
        covs = [(cd + (0.90 ** 2) * add_cal) if (add_cal is not None and is_r) else cd.copy() for (_, is_r, _, _, cd) in items]
        invs = [np.linalg.inv(c) for c in covs]
        F = sum((items[k][2] ** 2) * invs[k] for k in range(len(items)))
        cov_v = np.linalg.inv(F)
        vh = cov_v @ sum(items[k][2] * (invs[k] @ items[k][3]) for k in range(len(items)))
        amp = float(np.linalg.norm(vh))
        u = vh / amp
        sig = float(np.sqrt(u @ cov_v @ u))
        ra, dec = vec_to_radec(vh)
        df = 3 * len(items)
        hyps = {}
        for mult in (0.0, 1.0, 3.67):
            c2 = sum(float((items[k][3] - mult * items[k][2] * CMB_VEC_EQ) @ invs[k] @ (items[k][3] - mult * items[k][2] * CMB_VEC_EQ))
                     for k in range(len(items)))
            _, z = z_from_chi2(c2, df)
            hyps[mult] = (c2, z)
        w_desi_share = (1.0 / sig_v_desi ** 2) / (1.0 / sig_v_desi ** 2 + 1.0 / sig ** 2)
        print(f"    {label:40s}: vhat={amp:.2f}+/-{sig:.2f} ({ra:5.1f},{dec:+5.1f}) | "
              f"vs 0x:{hyps[0.0][0]:5.2f}/{df}({hyps[0.0][1]:.2f}s) | "
              f"vs 1x:{hyps[1.0][0]:5.2f}/{df}({hyps[1.0][1]:.2f}s) | "
              f"vs 3.67x:{hyps[3.67][0]:5.2f}/{df}({hyps[3.67][1]:.2f}s) | DESI inv-var share={w_desi_share*100:.1f}%")
        return amp, sig, hyps

    def eval_suite(label, items, desi_mode="polar_ray", add_cal=None):
        covs = [(cd + (0.90 ** 2) * add_cal) if (add_cal is not None and is_r) else cd.copy() for (_, is_r, _, _, cd) in items]
        invs = [np.linalg.inv(c) for c in covs]
        df0 = 3 * len(items) + (3 if desi_mode == "polar_ray" else (1 if desi_mode == "amp_only" else 0))
        df1 = df0 - 3

        c_H0 = sum(float((items[k][3] - items[k][2] * CMB_VEC_EQ) @ invs[k] @ (items[k][3] - items[k][2] * CMB_VEC_EQ))
                   for k in range(len(items))) + desi_term(CMB_VEC_EQ, desi_mode)

        def obj_H1(vh):
            return sum(float((items[k][3] - items[k][2] * vh) @ invs[k] @ (items[k][3] - items[k][2] * vh))
                       for k in range(len(items))) + desi_term(vh, desi_mode)

        if desi_mode == "none":
            F1 = sum((items[k][2] ** 2) * invs[k] for k in range(len(items)))
            vh1 = np.linalg.inv(F1) @ sum(items[k][2] * (invs[k] @ items[k][3]) for k in range(len(items)))
            c_H1 = obj_H1(vh1)
            r_chk = minimize(obj_H1, CMB_VEC_EQ, method="BFGS", options={"gtol": 1e-11})
            assert abs(r_chk.fun - c_H1) < 1e-10
        else:
            best = None
            for x0 in [CMB_VEC_EQ, 1.5 * CMB_VEC_EQ, 2.5 * CMB_VEC_EQ, v_desi * u_desi]:
                r = minimize(obj_H1, x0, method="BFGS", options={"gtol": 1e-10})
                if best is None or r.fun < best.fun:
                    best = r
            vh1 = best.x
            c_H1 = float(best.fun)

        F2 = sum(invs)
        dres = np.linalg.inv(F2) @ sum(invs[k] @ (items[k][3] - items[k][2] * CMB_VEC_EQ) for k in range(len(items)))
        c_H2 = sum(float((items[k][3] - items[k][2] * CMB_VEC_EQ - dres) @ invs[k] @ (items[k][3] - items[k][2] * CMB_VEC_EQ - dres))
                   for k in range(len(items))) + desi_term(CMB_VEC_EQ, desi_mode)

        _, z0 = z_from_chi2(c_H0, df0)
        _, z1 = z_from_chi2(c_H1, df1)
        _, z2 = z_from_chi2(c_H2, df1)
        print(f"  {label:50s} [{desi_mode:9s}]: H0={c_H0:5.2f}/{df0}({z0:.2f}s) | H1={c_H1:5.2f}/{df1}({z1:.2f}s, v={np.linalg.norm(vh1):.2f}) | H2={c_H2:5.2f}/{df1}({z2:.2f}s)")
        return (c_H0, z0), (c_H1, z1, float(np.linalg.norm(vh1))), (c_H2, z2)

    def from_ind(k):
        r = indiv[k]
        m = r["models"]["LSS_min"]
        return r["d_exp"], m["d_vec"], m["cov_d"]

    d_nN = from_ind("NVSS_DecGt0_20")
    d_rS = from_ind("RACS_low1_DecLt0_20")
    d_sum = from_ind("SUMSS_20_2mrs")

    g_A = [("NVSS_N", True, *d_nN), ("RACS_S", True, *d_rS), ("MALS", True, 0.0044, mals_d, mals_cov)]
    g_B = g_A + [("CatWISE", False, 0.0073, cw_d, cw_cov), ("Quaia", False, 0.0053, q_d, q_cov)]
    g_B21 = g_A + [("CatWISE_S21", False, 0.0074, cw21_d, cw21_cov), ("Quaia", False, 0.0053, q_d, q_cov)]
    g_C = [("NVSS_N", True, *d_nN), ("SUMSS", True, *d_sum), ("MALS", True, 0.0044, mals_d, mals_cov),
           ("CatWISE", False, 0.0073, cw_d, cw_cov), ("Quaia", False, 0.0053, q_d, q_cov)]
    g_E = [("RACS_low3", True, 0.0044, 0.0044 * r3_vh, (0.0044 ** 2) * r3_cov), ("MALS", True, 0.0044, mals_d, mals_cov)]

    print("\n  Radio-Only Best-Fit Amplitudes & 0x/1x/3.67x Comparison (WITHOUT DESI — Reviewer Point 1):")
    a0 = eval_radio_only_detail("A. Disjoint Radio (NVSS_N+RACS_S+MALS)", g_A, None)
    a1 = eval_radio_only_detail("A'. Disjoint Radio + Sigma_cal5", g_A, Sigma_cal5)
    eval_radio_only_detail("A''. Disjoint Radio + Sigma_cal4", g_A, Sigma_cal4)
    eval_radio_only_detail("E_noDESI. RACS-low3 + MALS (no cal)", g_E, None)
    e1_nd = eval_radio_only_detail("E'_noDESI. RACS-low3 + MALS + Sigma_cal5", g_E, Sigma_cal5)
    eval_radio_only_detail("E''_noDESI. RACS-low3+MALS + Sigma_cal4", g_E, Sigma_cal4)
    assert abs(a1[0] - 2.59) < 0.05 and abs(a1[1] - 1.28) < 0.05
    assert a1[2][0.0][1] < 1.0 and a1[2][1.0][1] < 0.5 and a1[2][3.67][1] < 0.5
    assert e1_nd[2][3.67][0] < e1_nd[2][1.0][0]

    print("\n  Full Multi-Probe Suite Results (LSS_min baseline vs +Empirical Radio Calibration Floor Sigma_cal):")
    eval_suite("A. Disjoint Radio (NVSS_N+RACS_S+MALS)", g_A, "none", None)
    rA1 = eval_suite("A'. Disjoint Radio + Sigma_cal", g_A, "none", Sigma_cal5)
    eval_suite("D. Disjoint Radio + DESI z-dipole", g_A, "polar_ray", None)
    rD1 = eval_suite("D'. Disjoint Radio + DESI + Sigma_cal", g_A, "polar_ray", Sigma_cal5)
    rD1a = eval_suite("D'. Disjoint Radio + DESI + Sigma_cal", g_A, "amp_only", Sigma_cal5)
    rE0 = eval_suite("E. RACS-low3 + MALS + DESI z-dipole", g_E, "polar_ray", None)
    rE0a = eval_suite("E. RACS-low3 + MALS + DESI z-dipole", g_E, "amp_only", None)
    rE1 = eval_suite("E'. RACS-low3 + MALS + DESI + Sigma_cal", g_E, "polar_ray", Sigma_cal5)
    rE1a = eval_suite("E'. RACS-low3 + MALS + DESI + Sigma_cal", g_E, "amp_only", Sigma_cal5)
    rE1c4 = eval_suite("E''. RACS-low3 + MALS + DESI + Sigma_cal4", g_E, "polar_ray", Sigma_cal4)
    rB0 = eval_suite("B. Disjoint Radio + CatWISE(S22) + Quaia + DESI", g_B, "polar_ray", None)
    rB0a = eval_suite("B. Disjoint Radio + CatWISE(S22) + Quaia + DESI", g_B, "amp_only", None)
    rB21 = eval_suite("B_S21. Same w/ CatWISE S21 (Bashir+26)", g_B21, "polar_ray", None)
    eval_suite("B'. Same + Sigma_cal on Radio", g_B, "polar_ray", Sigma_cal5)
    rC0 = eval_suite("C. NVSS_N + SUMSS + MALS + CatWISE + Quaia + DESI", g_C, "polar_ray", None)

    assert rA1[0][1] < 0.2 and rD1[0][1] < 0.8 and rD1a[0][1] < 0.2
    assert rE0[1][1] > 3.0 and rE0a[1][1] > 3.0 and rE1[0][1] < 1.3 and rE1a[0][1] < 0.5 and rE1c4[0][1] < 1.3
    assert rB0[1][1] > 3.6 and rB0a[1][1] > 3.5 and rB21[1][1] > 3.8 and rC0[1][1] > 4.2


def main():
    t0 = time.time()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    archive_path = os.path.join(script_dir, "radio_dipole_sufficient_stats.json.gz")
    if not os.path.isfile(archive_path):
        sys.exit(f"ERROR: Missing data archive {archive_path}")

    h = hashlib.sha256()
    with open(archive_path, "rb") as f:
        h.update(f.read())
    got_sha = h.hexdigest()
    assert got_sha == EXPECTED_ARCHIVE_SHA256, f"SHA-256 mismatch: {got_sha} != {EXPECTED_ARCHIVE_SHA256}"
    print(f"Verified offline archive: {os.path.basename(archive_path)} (SHA-256={got_sha[:16]}...)")

    for ns in [16, 32]:
        ra, dec = pix2radec(ns)
        p_back = radec2pix(ns, ra, dec)
        assert np.array_equal(p_back, np.arange(nside2npix(ns)))
    print("Verified exact HEALPix RING round-trip identity for Nside=16 and Nside=32.")

    with gzip.open(archive_path, "rt", encoding="utf-8") as f:
        data = json.load(f)
    assert len(data["provenance"]) == 11

    p32_ra, p32_dec = pix2radec(32)
    vecs32 = pix2vec(32)
    vecs16 = pix2vec(16)
    p32_to_16 = radec2pix(16, p32_ra, p32_dec)

    Cl_min = compute_radio_cl_lcdm(lmax=48, d_clus_target=0.0020)
    Cl_fid = Cl_min * ((0.0043 / 0.0020) ** 2)
    pw16 = healpix_pixwin(16, 48)
    pw32 = healpix_pixwin(32, 48)

    run_module1(data, vecs32, p32_ra, p32_dec)
    run_module2(data, vecs32, p32_ra, p32_dec, p32_to_16, vecs16, Cl_min, Cl_fid, pw16, pw32)
    run_module3(data, vecs32, p32_dec)
    Sigma_cal5, Sigma_cal4 = run_module4(data)
    indiv = run_module5(data, vecs32, p32_dec, p32_to_16, vecs16, Cl_min, Cl_fid, pw16, pw32, Sigma_cal5, Sigma_cal4)
    run_module6(indiv, Sigma_cal5, Sigma_cal4)

    print("\n" + "=" * 80)
    print(f"ALL 6 VERIFICATION MODULES & ASSERTIONS PASSED IN {time.time() - t0:.1f}s!")
    print("=" * 80)


if __name__ == "__main__":
    main()
