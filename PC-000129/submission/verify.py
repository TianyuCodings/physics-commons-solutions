#!/usr/bin/env python3
"""
Self-contained offline verification script for Physics Commons problem PC-000129:
  "Reality of the reported large-scale cluster bulk flow" ("Dark flow") — Revision Round 2.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network access).
Reads companion data bundle `pc0129_data.json.gz` located beside this script
(containing public HEASARC MCXC, VizieR RASS, Planck 2018, and WMAP 9yr tables
with full source URLs and SHA-256 provenance).

Modules:
  1. Theorem 1 (Frozen-filter inverse-chi^2 moments) & Theorem 1b (Exact Stein /
     James-Stein nonlinear back-reaction identity E[DPhi_l(g)[s]] = (1 - r_l) s),
     plus exact zero-crossing multipoles l_0 of E[F_l^{KAB}] vs r_l=0.5 (l_eq),
     and filtered-map / 25' RMS and low-l variance concentration.
  2. Theorem 2: Exact inter-cluster harmonic covariance with Step-5 cut-sky
     monopole/dipole subtraction (MCXC, ablations, pixel-union weighting,
     Top-200, RASS T1, high-Lx bins, standalone VizieR RASS, Wiener filter).
  3. (3a) Like-for-like comparison against exact EPS-decoded Planck XIII Figs. 10-12
     histograms (diagnosing Knox f_sky=0.75 ensemble overshoot vs realized-sky
     pixel-union weighted N=1,321 & Top-200 matches at actual thresholds 3.244,
     2.527, and 4.0 uK);
     (3b) Comprehensive 4-point audit of Atrio-Barandela (2013) Sec. 4 on Z-axis
     rotations (symmetric-mask Fubini identity vs single-sky scatter, correlated
     rotations / N_eff / single-sky C(a_1i, a_1j) / m=0 locking of d_z, X-Y error
     mixing & Table 1 coadded-stack weighting, and exact asymmetric-mask Step-5
     mismatch + cluster-excision loss via ExactSHT).
  4. Exact KAB-filtered aperture optical-depth transfer C_{1,100}(25'):
     multipole-band decomposition across [4, l_0-1], [l_0, 526], [527, 964],
     [965, 2000], 7 gas profiles x 10 WMAP/Planck channels for BOTH frozen-linear
     and exact nonlinear (1 - r_l) transfers, 2,000-sky exact nonlinear harmonic MC
     to lmax=2000, high-l convergence check to lmax=5000, aperture scan 2'-40',
     complete binning/smoothing sweep (Dl = 1..inf across all channels), edge-case
     filter tests, full N x N cross-cluster ringing, Planck XIII Table 1 FWHM
     sensitivity, spherical Legendre vs Hankel J_0 validation, and 8x8 cross-channel
     primary-CMB residual correlation matrix at 25'.
  5. End-to-end real-space cut-sky 6-step map SHT pipeline verification
     (Steps 1-6 of Atrio-Barandela et al. 2015, arXiv:1411.4180): (5a) exact
     map-level 1,000 km/s kSZ injection test (WMAP9 W1, Planck 100 GHz, Planck
     143 GHz; linear vs full nonlinear compared to Theorems 1 and 1b), and (5b)
     60-sky cut-sky 6-step SHT map-level MCXC (unweighted & pixel-union weighted,
     N=1,644, N=1,321, Top-200) vs Random comparison against Planck XIII Figs. 11-12.
  6. Comprehensive KAEEK (arXiv:0910.4958) Table 1 audit (all 12 bins + combined
     N=598 caption sample, exact 3D disjoint shells beyond z=0.16, exact 36x36
     cross-bin covariance & 200,000-draw look-elsewhere global p-value, joint
     disjoint 4-Lx-bin 12-dof tests, cross-Lx-bin CMB correlation & re-evaluation
     of KAEEK's combined-luminosity regression, per-cluster filtered tSZ dipole
     leakage at 25'), plus Planck 2018 linear LCDM bulk-flow top-hat synthesis.
"""

import gzip
import hashlib
import json
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad
from scipy.special import eval_legendre, j0
from scipy.stats import chi2


# ==============================================================================
# Data loading & spherical utilities
# ==============================================================================
def load_bundle():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "pc0129_data.json.gz")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Missing companion data bundle: {path}")
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    bundle_sha = h.hexdigest()
    with gzip.open(path, "rt", encoding="utf-8") as f:
        data = json.load(f)
    return data, bundle_sha


def dl_to_cl(Dl_arr):
    Dl = np.asarray(Dl_arr, dtype=np.float64)
    ell = np.arange(len(Dl), dtype=np.float64)
    Cl = np.zeros_like(Dl)
    m = ell >= 2
    Cl[m] = Dl[m] * 2.0 * np.pi / (ell[m] * (ell[m] + 1.0))
    return Cl


def disc_window_Wl(lmax, theta_arcmin):
    """Exact spherical-cap (top-hat disc) harmonic window function W_l(theta_ap)."""
    th = np.deg2rad(theta_arcmin / 60.0)
    mu = np.cos(th)
    P = np.zeros(lmax + 2, dtype=np.float64)
    P[0] = 1.0
    P[1] = mu
    for l in range(1, lmax + 1):
        P[l + 1] = ((2 * l + 1) * mu * P[l] - l * P[l - 1]) / (l + 1)
    W = np.zeros(lmax + 1, dtype=np.float64)
    W[0] = 1.0
    denom = 1.0 - mu
    for l in range(1, lmax + 1):
        W[l] = (P[l - 1] - P[l + 1]) / ((2 * l + 1) * denom)
    return W


def gauss_beam(ell, fwhm_arcmin):
    sig = np.deg2rad(fwhm_arcmin / 60.0) / np.sqrt(8.0 * np.log(2.0))
    return np.exp(-0.5 * ell * (ell + 1.0) * sig**2)


def pixel_union_weights(rows, radius_arcmin=25.0):
    """Disc-overlap downweighting approximating HEALPix remove_dipole on the pixel union."""
    l_rad = np.deg2rad([r["l"] for r in rows])
    b_rad = np.deg2rad([r["b"] for r in rows])
    vecs = np.column_stack([np.cos(b_rad) * np.cos(l_rad), np.cos(b_rad) * np.sin(l_rad), np.sin(b_rad)])
    cos_ij = np.clip(vecs @ vecs.T, -1.0, 1.0)
    ang_am = np.rad2deg(np.arccos(cos_ij)) * 60.0
    np.fill_diagonal(ang_am, 1e9)
    diam = 2.0 * radius_arcmin
    ov_pairs = int(np.sum(ang_am < diam) // 2)
    u_ov = np.clip(ang_am / diam, 0.0, 1.0)
    ov_frac = np.where(
        ang_am < diam,
        (2.0 / np.pi) * (np.arccos(u_ov) - u_ov * np.sqrt(np.maximum(0.0, 1.0 - u_ov**2))),
        0.0,
    )
    return 1.0 / (1.0 + np.sum(ov_frac, axis=1)), ov_pairs


def compute_u_lm_catalog(l_deg, b_deg, lmax, weights=None):
    """
    Exact spherical harmonic transforms u_{lm} = sum_i A_{:, i} Y_{lm}(n_i)
    for 0 <= m <= l <= lmax, where A = (X^T W X)^{-1} X^T W.
    """
    phi = np.deg2rad(np.asarray(l_deg, dtype=np.float64))
    b = np.deg2rad(np.asarray(b_deg, dtype=np.float64))
    x = np.sin(b)
    sin_th = np.cos(b)
    vecs = np.column_stack([sin_th * np.cos(phi), sin_th * np.sin(phi), x])
    N = len(phi)
    X = np.column_stack([np.ones(N), vecs])
    if weights is None:
        XtX_inv = np.linalg.inv(X.T @ X)
        A = XtX_inv @ X.T
        AAt = XtX_inv
    else:
        w = np.asarray(weights, dtype=np.float64)
        Xw = X * w[:, None]
        A = np.linalg.inv(X.T @ Xw) @ Xw.T
        AAt = A @ A.T

    n_modes = (lmax + 1) * (lmax + 2) // 2
    u = np.zeros((n_modes, 4), dtype=np.complex128)
    p_mm = np.full(N, 1.0 / np.sqrt(4.0 * np.pi), dtype=np.float64)
    for m in range(0, lmax + 1):
        if m > 0:
            p_mm = -np.sqrt((2.0 * m + 1.0) / (2.0 * m)) * sin_th * p_mm
        Ae = A * np.exp(1j * m * phi)[None, :]
        p2 = p_mm
        u[m * (m + 1) // 2 + m] = Ae @ p2
        if m < lmax:
            p1 = np.sqrt(2.0 * m + 3.0) * x * p2
            u[(m + 1) * (m + 2) // 2 + m] = Ae @ p1
            for l in range(m + 2, lmax + 1):
                c = np.sqrt((4.0 * l * l - 1.0) / (l * l - m * m))
                d = np.sqrt(((2.0 * l + 1.0) * ((l - 1.0) ** 2 - m * m)) / ((2.0 * l - 3.0) * (l * l - m * m)))
                pc = c * x * p1 - d * p2
                u[l * (l + 1) // 2 + m] = Ae @ pc
                p2, p1 = p1, pc
    return u, AAt, vecs


def compute_u_lm_cutsky(bmin_deg, lmax):
    """Exact cut-sky monopole/dipole harmonic projection u_{lm}^{sky} on |b| >= bmin_deg."""
    s0 = np.sin(np.deg2rad(bmin_deg))
    M0 = 4.0 * np.pi * (1.0 - s0)
    Mz = (4.0 * np.pi / 3.0) * (1.0 - s0**3)
    Mxy = (4.0 * np.pi / 3.0) * (1.0 - 1.5 * s0 + 0.5 * s0**3)

    nq = lmax + 40
    t_q, w_q = leggauss(nq)
    mu = 0.5 * (1.0 - s0) * t_q + 0.5 * (1.0 + s0)
    w = 0.5 * (1.0 - s0) * w_q
    sin_th = np.sqrt(1.0 - mu**2)

    n_modes = (lmax + 1) * (lmax + 2) // 2
    u_sky = np.zeros((n_modes, 4), dtype=np.complex128)

    p0 = np.full(nq, 1.0 / np.sqrt(4.0 * np.pi))
    p1 = np.sqrt(3.0) * mu * p0
    for l in range(0, lmax + 1):
        if l == 0:
            p = p0
        elif l == 1:
            p = p1
        else:
            c = np.sqrt((4.0 * l * l - 1.0) / (l * l))
            d = np.sqrt(((2.0 * l + 1.0) * (l - 1.0) ** 2) / ((2.0 * l - 3.0) * l * l))
            p = c * mu * p1 - d * p0
            p0, p1 = p1, p
        idx = l * (l + 1) // 2
        if l % 2 == 0:
            u_sky[idx, 0] = (4.0 * np.pi / M0) * np.sum(w * p)
        else:
            u_sky[idx, 3] = (4.0 * np.pi / Mz) * np.sum(w * mu * p)

    p11 = -np.sqrt(3.0 / 2.0) * sin_th * (1.0 / np.sqrt(4.0 * np.pi))
    p21 = np.sqrt(5.0) * mu * p11
    for l in range(1, lmax + 1):
        if l == 1:
            p = p11
        elif l == 2:
            p = p21
        else:
            c = np.sqrt((4.0 * l * l - 1.0) / (l * l - 1.0))
            d = np.sqrt(((2.0 * l + 1.0) * ((l - 1.0) ** 2 - 1.0)) / ((2.0 * l - 3.0) * (l * l - 1.0)))
            p = c * mu * p21 - d * p11
            p11, p21 = p21, p
        if l % 2 == 1:
            idx = l * (l + 1) // 2 + 1
            I1 = np.sum(w * sin_th * p)
            u_sky[idx, 1] = (2.0 * np.pi / Mxy) * I1
            u_sky[idx, 2] = (2.0j * np.pi / Mxy) * I1
    return u_sky


def cov_from_u(u_cl, u_sky, Cl_fil, Wl, step5=True, lmin=4, lmax=None):
    if lmax is None:
        lmax = len(Cl_fil) - 1
    C = np.zeros((4, 4), dtype=np.float64)
    w_s5 = np.array([1.0, Wl[1], Wl[1], Wl[1]])
    for l in range(lmin, lmax + 1):
        if Cl_fil[l] == 0.0:
            continue
        i0 = l * (l + 1) // 2
        v = Wl[l] * u_cl[i0:i0 + l + 1]
        if step5:
            v = v - w_s5[None, :] * u_sky[i0:i0 + l + 1]
        G_l = np.outer(v[0], v[0].conj()).real
        if l > 0:
            G_l += 2.0 * (v[1:].T @ v[1:].conj()).real
        C += Cl_fil[l] * G_l
    return C


def cross_cov_3x3(va, vb, Cl_fil, lmin=4, lmax=None):
    if lmax is None:
        lmax = len(Cl_fil) - 1
    C = np.zeros((3, 3), dtype=np.float64)
    for l in range(lmin, lmax + 1):
        if Cl_fil[l] == 0.0:
            continue
        i0 = l * (l + 1) // 2
        a = va[i0:i0 + l + 1, 1:]
        b = vb[i0:i0 + l + 1, 1:]
        C += Cl_fil[l] * (np.outer(a[0], b[0].conj()).real + 2.0 * (a[1:].T @ b[1:].conj()).real)
    return C


# ==============================================================================
# Exact Gauss-Legendre SHT (used in Module 3b asymmetric mask & Module 5)
# ==============================================================================
class ExactSHT:
    """Gauss-Legendre spherical harmonic transform with precomputed normalized P_l^m tables."""
    def __init__(self, lmax):
        self.lmax = lmax
        self.n_th = lmax + 2
        self.n_phi = 2 * lmax + 2
        self.mu, self.w_th = leggauss(self.n_th)
        self.sin_th = np.sqrt(1.0 - self.mu**2)
        self.phi = np.linspace(0.0, 2.0 * np.pi, self.n_phi, endpoint=False)
        self.dphi = 2.0 * np.pi / self.n_phi
        self.P_m = []
        self.idx_m = []
        p_mm = np.full(self.n_th, 1.0 / np.sqrt(4.0 * np.pi), dtype=np.float64)
        mu, st = self.mu, self.sin_th
        for m in range(0, lmax + 1):
            if m > 0:
                p_mm = -np.sqrt((2.0 * m + 1.0) / (2.0 * m)) * st * p_mm
            Pm = np.empty((lmax - m + 1, self.n_th), dtype=np.float64)
            Pm[0] = p_mm
            if m < lmax:
                Pm[1] = np.sqrt(2.0 * m + 3.0) * mu * p_mm
                for l in range(m + 2, lmax + 1):
                    c = np.sqrt((4.0 * l * l - 1.0) / (l * l - m * m))
                    d = np.sqrt(((2.0 * l + 1.0) * ((l - 1.0) ** 2 - m * m)) / ((2.0 * l - 3.0) * (l * l - m * m)))
                    Pm[l - m] = c * mu * Pm[l - m - 1] - d * Pm[l - m - 2]
            self.P_m.append(Pm)
            ls = np.arange(m, lmax + 1, dtype=np.int64)
            self.idx_m.append(ls * (ls + 1) // 2 + m)

    def alm_to_map(self, alm):
        lmax = self.lmax
        F_m = np.zeros((self.n_th, lmax + 1), dtype=np.complex128)
        for m in range(0, lmax + 1):
            F_m[:, m] = alm[self.idx_m[m]] @ self.P_m[m]
        X = np.zeros((self.n_th, self.n_phi // 2 + 1), dtype=np.complex128)
        X[:, 0] = F_m[:, 0].real * self.n_phi
        X[:, 1:lmax + 1] = F_m[:, 1:lmax + 1] * self.n_phi
        return np.fft.irfft(X, n=self.n_phi, axis=1)

    def map_to_alm(self, m_arr):
        lmax = self.lmax
        alm = np.zeros((lmax + 1) * (lmax + 2) // 2, dtype=np.complex128)
        wG = (np.fft.rfft(m_arr, axis=1)[:, :lmax + 1] * self.dphi) * self.w_th[:, None]
        for m in range(0, lmax + 1):
            alm[self.idx_m[m]] = self.P_m[m] @ wG[:, m]
        return alm

    def alm_power(self, alm):
        Cl = np.zeros(self.lmax + 1)
        for l in range(self.lmax + 1):
            i0 = l * (l + 1) // 2
            a0 = alm[i0]
            s = a0.real**2 + a0.imag**2
            if l > 0:
                am = alm[i0 + 1:i0 + l + 1]
                s += 2.0 * np.sum(am.real**2 + am.imag**2)
            Cl[l] = s / (2 * l + 1)
        return Cl


def compute_u_lm_mask_sht(sht, in_mask_fn):
    """Exact Step-5 monopole/dipole harmonic projection u_{lm}^{sky} on an arbitrary mask."""
    b_grid = np.rad2deg(np.arcsin(sht.mu))[:, None] * np.ones((1, sht.n_phi))
    l_grid = np.rad2deg(sht.phi)[None, :] * np.ones((sht.n_th, 1))
    keep = (~in_mask_fn(l_grid.ravel(), b_grid.ravel())).reshape(sht.n_th, sht.n_phi).astype(np.float64)
    W2 = (sht.w_th[:, None] * sht.dphi) * keep
    fsky = float(np.sum(W2) / (4.0 * np.pi))
    nx = sht.sin_th[:, None] * np.cos(sht.phi)[None, :]
    ny = sht.sin_th[:, None] * np.sin(sht.phi)[None, :]
    nz = np.broadcast_to(sht.mu[:, None], nx.shape)
    basis = [np.ones_like(nx), nx, ny, nz]
    M = np.zeros((4, 4), dtype=np.float64)
    for i in range(4):
        for j in range(4):
            M[i, j] = np.sum(W2 * basis[i] * basis[j])
    Minv = np.linalg.inv(M)
    n_modes = (sht.lmax + 1) * (sht.lmax + 2) // 2
    I_lm = np.zeros((n_modes, 4), dtype=np.complex128)
    for k in range(4):
        I_lm[:, k] = np.conj(sht.map_to_alm(keep * basis[k]))
    return I_lm @ Minv.T, fsky


def remove_mdq_masked(m_arr, sht, bmin_deg, max_deg=2):
    s0 = np.sin(np.deg2rad(bmin_deg))
    mask = np.abs(sht.mu) >= s0
    mu_m, st_m, w_m = sht.mu[mask], sht.sin_th[mask], sht.w_th[mask]
    cphi, sphi = np.cos(sht.phi), np.sin(sht.phi)
    nx = st_m[:, None] * cphi[None, :]
    ny = st_m[:, None] * sphi[None, :]
    nz = np.broadcast_to(mu_m[:, None], nx.shape)
    basis = [np.ones_like(nx), nx, ny, nz]
    if max_deg >= 2:
        basis += [3.0 * nz**2 - 1.0, nx * nz, ny * nz, nx**2 - ny**2, nx * ny]
    W2 = np.broadcast_to(w_m[:, None] * sht.dphi, nx.shape)
    nb = len(basis)
    M = np.zeros((nb, nb))
    rhs = np.zeros(nb)
    y_m = m_arr[mask, :]
    for i in range(nb):
        wb = W2 * basis[i]
        rhs[i] = np.sum(wb * y_m)
        for j in range(i, nb):
            val = np.sum(wb * basis[j])
            M[i, j] = M[j, i] = val
    coeff = np.linalg.solve(M, rhs)
    nx_f = sht.sin_th[:, None] * cphi[None, :]
    ny_f = sht.sin_th[:, None] * sphi[None, :]
    nz_f = np.broadcast_to(sht.mu[:, None], nx_f.shape)
    basis_f = [np.ones_like(nx_f), nx_f, ny_f, nz_f]
    if max_deg >= 2:
        basis_f += [3.0 * nz_f**2 - 1.0, nx_f * nz_f, ny_f * nz_f, nx_f**2 - ny_f**2, nx_f * ny_f]
    fit = sum(c * bf for c, bf in zip(coeff, basis_f))
    return m_arr - fit, coeff


# ==============================================================================
# Cluster 3D -> 2D gas profile Hankel transforms
# ==============================================================================
def build_profile_hankel(profile_type, x_max=5.0, n_r=300):
    c500, gamma, alpha, beta = 1.177, 0.3081, 1.0510, 5.4905
    P0 = 8.403

    def p_gnfw(x):
        xc = c500 * x
        return P0 / (xc**gamma * (1.0 + xc**alpha) ** ((beta - gamma) / alpha))

    def T_ratio(xx):
        return 1.19 * (xx / 0.12 + 0.4) / (xx / 0.12 + 0.55) / (1.0 + (xx / 0.55) ** 2) ** 0.33

    def f3d_raw(x):
        if x >= x_max:
            return 0.0
        if profile_type == "gnfw_iso":
            return p_gnfw(x)
        if profile_type == "gnfw_noniso_k05":
            if x <= 1.0:
                return p_gnfw(x) / T_ratio(x)
            n1 = p_gnfw(1.0) / T_ratio(1.0)
            return n1 * (p_gnfw(x) / p_gnfw(1.0)) ** 0.6 * (x ** (-0.3))
        if profile_type == "gnfw_noniso_k11":
            if x <= 1.0:
                return p_gnfw(x) / T_ratio(x)
            n1 = p_gnfw(1.0) / T_ratio(1.0)
            return n1 * (p_gnfw(x) / p_gnfw(1.0)) ** 0.6 * (x ** (-0.66))
        if profile_type in ("beta23_rc015", "beta23_rc015_x10"):
            return (1.0 + (x / 0.15) ** 2) ** (-1.0)
        if profile_type == "beta23_rc025":
            return (1.0 + (x / 0.25) ** 2) ** (-1.0)
        if profile_type == "poly_nfw":
            return 1.0 / ((0.15 + 3.2 * x) ** 0.3 * (1.0 + (3.2 * x) ** 1.2) ** 1.45)
        raise ValueError(profile_type)

    I1_raw, _ = quad(lambda x: 4.0 * np.pi * f3d_raw(x) * x**2, 1e-5, 1.0, limit=200)
    norm = 0.6541 / I1_raw

    xi_grid = np.geomspace(1e-4, x_max * (1.0 - 1e-6), n_r)
    Sigma = np.zeros_like(xi_grid)
    for k, xi in enumerate(xi_grid):
        zmax = np.sqrt(max(0.0, x_max**2 - xi**2))
        if zmax > 0:
            t = np.linspace(0.0, np.arcsinh(zmax / xi), 160)
            r = xi * np.cosh(t)
            vals = np.array([norm * f3d_raw(rv) for rv in r])
            Sigma[k] = 2.0 * np.trapezoid(vals * r, t)

    m1 = xi_grid <= 1.0
    J1 = 2.0 * np.pi * np.trapezoid(Sigma[m1] * xi_grid[m1], xi_grid[m1])
    Jmax = 2.0 * np.pi * np.trapezoid(Sigma * xi_grid, xi_grid)

    u_grid = np.concatenate([[0.0], np.geomspace(1e-3, 500.0, 480)])
    H = np.array([2.0 * np.pi * np.trapezoid(Sigma * j0(u * xi_grid) * xi_grid, xi_grid) for u in u_grid])
    return u_grid, H, J1, Jmax


def cluster_params(rows):
    th500, tau500_sr, Y500_sr = [], [], []
    am2_to_sr = (np.deg2rad(1.0 / 60.0)) ** 2
    for r in rows:
        z = r["z"]
        if z <= 0:
            continue
        Ez = np.sqrt(0.3 * (1.0 + z) ** 3 + 0.7)
        DA_Mpc = (r["scale"] * 1e-3) / np.deg2rad(1.0 / 3600.0)
        t500 = r["r500"] / DA_Mpc
        M500 = r["m500"]
        Y500_am2 = 1.38e-3 * (Ez ** (2.0 / 3.0)) * (M500 / 3.0e14) ** 1.78 * (DA_Mpc / 500.0) ** (-2.0)
        kT = 5.0 * (Ez * M500 / 4.10e14) ** (1.0 / 1.49)
        tau500_am2 = Y500_am2 * (511.0 / kT)
        th500.append(t500)
        tau500_sr.append(tau500_am2 * am2_to_sr)
        Y500_sr.append(Y500_am2 * am2_to_sr)
    return np.array(th500), np.array(tau500_sr), np.array(Y500_sr)


# ==============================================================================
# Linear LCDM Bulk Velocity (Eisenstein & Hu 1998 transfer function, Planck 2018)
# ==============================================================================
def lcdm_vrms_tophat(R_list):
    Om, Ob, h, ns, s8 = 0.3153, 0.0493, 0.6736, 0.9649, 0.8111
    theta27 = 2.7255 / 2.7
    omh2, obh2, fb = Om * h**2, Ob * h**2, Ob / Om

    z_eq = 2.50e4 * omh2 * theta27 ** (-4)
    k_eq = 7.46e-2 * omh2 * theta27 ** (-2)
    b1 = 0.313 * omh2 ** (-0.419) * (1.0 + 0.607 * omh2**0.674)
    b2 = 0.238 * omh2**0.223
    z_d = 1291.0 * (omh2**0.251 / (1.0 + 0.659 * omh2**0.828)) * (1.0 + b1 * obh2**b2)
    R_eq = 31.5 * obh2 * theta27 ** (-4) * (1000.0 / z_eq)
    R_d = 31.5 * obh2 * theta27 ** (-4) * (1000.0 / z_d)
    s = (2.0 / (3.0 * k_eq)) * np.sqrt(6.0 / R_eq) * np.log((np.sqrt(1.0 + R_d) + np.sqrt(R_d + R_eq)) / (1.0 + np.sqrt(R_eq)))
    k_silk = 1.6 * obh2**0.52 * omh2**0.73 * (1.0 + (10.4 * omh2) ** (-0.95))

    a1 = (46.9 * omh2) ** 0.670 * (1.0 + (32.1 * omh2) ** (-0.532))
    a2 = (12.0 * omh2) ** 0.424 * (1.0 + (45.0 * omh2) ** (-0.582))
    alpha_c = a1 ** (-fb) * a2 ** (-(fb**3))
    b1c = 0.944 / (1.0 + (458.0 * omh2) ** (-0.708))
    b2c = (0.395 * omh2) ** (-0.0266)
    beta_c = 1.0 / (1.0 + b1c * ((1.0 - fb) ** b2c - 1.0))

    y = (1.0 + z_eq) / (1.0 + z_d)
    Gy = y * (-6.0 * np.sqrt(1.0 + y) + (2.0 + 3.0 * y) * np.log((np.sqrt(1.0 + y) + 1.0) / (np.sqrt(1.0 + y) - 1.0)))
    alpha_b = 2.07 * k_eq * s * (1.0 + R_d) ** (-0.75) * Gy
    beta_b = 0.5 + fb + (3.0 - 2.0 * fb) * np.sqrt((17.2 * omh2) ** 2 + 1.0)
    beta_node = 8.41 * omh2**0.435

    def T_eh98(k_hmpc):
        k = k_hmpc * h
        q = k / (13.41 * k_eq)

        def T0_t(al, be):
            C = 14.2 / al + 386.0 / (1.0 + 69.9 * q**1.08)
            return np.log(np.e + 1.8 * be * q) / (np.log(np.e + 1.8 * be * q) + C * q**2)

        f = 1.0 / (1.0 + (k * s / 5.4) ** 4)
        Tc = f * T0_t(1.0, beta_c) + (1.0 - f) * T0_t(alpha_c, beta_c)
        s_t = s / (1.0 + (beta_node / (k * s)) ** 3) ** (1.0 / 3.0)
        Tb = (T0_t(1.0, 1.0) / (1.0 + (k * s / 5.2) ** 2) + alpha_b / (1.0 + (beta_b / (k * s)) ** 3) * np.exp(-((k / k_silk) ** 1.4))) * np.sinc(k * s_t / np.pi)
        return fb * Tb + (1.0 - fb) * Tc

    k_grid = np.geomspace(1e-5, 20.0, 8000)
    Pk_raw = (k_grid**ns) * (T_eh98(k_grid) ** 2)

    def W_th(x):
        return np.where(x < 1e-4, 1.0 - x**2 / 10.0, 3.0 * (np.sin(x) - x * np.cos(x)) / x**3)

    sig8_sq = np.trapezoid((k_grid**2 / (2.0 * np.pi**2)) * Pk_raw * W_th(k_grid * 8.0) ** 2, k_grid)
    Pk = Pk_raw * (s8**2 / sig8_sq)

    def E(a):
        return np.sqrt(Om / a**3 + (1.0 - Om))

    I0, _ = quad(lambda a: 1.0 / (a * E(a)) ** 3, 0.0, 1.0)
    f0 = -1.5 * Om + 1.0 / (I0 * E(1.0) ** 2)

    out = {}
    for R in R_list:
        v2 = (100.0 * f0) ** 2 / (2.0 * np.pi**2) * np.trapezoid(Pk * W_th(k_grid * R) ** 2, k_grid)
        v_rms = np.sqrt(v2)
        out[R] = (v_rms, v_rms / np.sqrt(3.0), v_rms * np.sqrt(chi2.ppf(0.95, 3) / 3.0))
    return f0, out


# ==============================================================================
# Main Verification Driver
# ==============================================================================
def main():
    t_start = time.time()
    data, bundle_sha = load_bundle()

    mcxc = [
        {
            "l": r[0], "b": r[1], "z": r[2], "cat": r[3],
            "scale": r[4], "lx": r[5], "m500": r[6], "r500": r[7],
        }
        for r in data["mcxc"]
    ]
    vizier_rass = np.asarray(data["vizier_rass"], dtype=np.float64)
    Cl_th_2000 = dl_to_cl(data["planck18_Dl_th_uK2"])
    Cl_obs_2000 = dl_to_cl(data["planck18_Dl_obs_uK2"])
    Cl_w9_1200 = dl_to_cl(data["wmap9_Dl_obs_uK2"])
    beams_w = {k: np.asarray(v, dtype=np.float64) for k, v in data["wmap9_beams"].items()}

    assert len(mcxc) == 1743, f"Expected 1743 MCXC clusters, got {len(mcxc)}"
    assert len(vizier_rass) == 870, f"Expected 870 unique VizieR RASS clusters, got {len(vizier_rass)}"
    assert len(Cl_th_2000) == 2001 and len(Cl_obs_2000) == 2001 and len(Cl_w9_1200) == 1201

    print("=" * 94)
    print("PC-000129 OFFLINE VERIFICATION SUITE (REVISION ROUND 2)")
    print(f"Data bundle SHA-256: {bundle_sha}")
    print(f"Loaded MCXC N={len(mcxc)}, VizieR RASS N={len(vizier_rass)}, Planck18 lmax=2000, WMAP9 lmax=1200")
    print("=" * 94)

    # ==========================================================================
    # MODULE 1: Theorem 1 (Frozen Inverse-chi^2) & Theorem 1b (Exact Nonlinear Back-Reaction)
    # ==========================================================================
    print("\n[MODULE 1] Theorem 1 (Frozen KAB Moments), Theorem 1b (Nonlinear Back-Reaction), & Exact l_0")
    rng1 = np.random.default_rng(1001)
    f_sky = 0.75
    n_mc1 = 200_000
    print("  -- 1a. Frozen-filter inverse-chi^2 moments (200,000 draws, f_sky=0.75) --")
    for l_test, r_test in [(4, 0.999), (10, 0.995), (50, 0.98), (200, 0.85)]:
        nu = (2 * l_test + 1) * f_sky
        assert nu > 4.0, f"Domain violation nu={nu} <= 4"
        X = rng1.chisquare(df=nu, size=n_mc1) / nu
        F = 1.0 - r_test / X
        ef_th = (1.0 - r_test) - 2.0 * r_test / (nu - 2.0)
        vf_th = (r_test**2) * 2.0 * (nu**2) / ((nu - 2.0) ** 2 * (nu - 4.0))
        cf_th = (1.0 - r_test) ** 2 + 2.0 * (r_test**2) / (nu - 2.0)
        ef_mc = float(np.mean(F))
        vf_mc = float(np.var(F))
        cf_mc = float(np.mean((F**2) * X))
        assert abs(ef_mc - ef_th) < 5.0 * np.sqrt(vf_th / n_mc1), f"E[F] mismatch at l={l_test}"
        assert abs(cf_mc - cf_th) / cf_th < 0.025, f"E[F^2 X] mismatch at l={l_test}"
        assert abs(vf_mc - vf_th) / vf_th < 0.06, f"Var[F] mismatch at l={l_test}"
        print(f"    l={l_test:3d} (nu={nu:6.2f}, r={r_test:.3f}): E[F]={ef_th:+.5f} (MC {ef_mc:+.5f}), "
              f"Var[F]={vf_th:.5f} (MC {vf_mc:.5f}), E[F^2 X]={cf_th:.5f} (MC {cf_mc:.5f})")

    print("  -- 1b. Theorem 1b (Stein / James-Stein Exact Nonlinear Back-Reaction Identity, 200,000 draws) --")
    rng1b = np.random.default_rng(1002)
    for nu_i, r_test, cos_th in [(9, 0.999, 1.0), (9, 0.999, 0.5), (21, 0.995, 1.0), (101, 0.980, 0.7)]:
        g = rng1b.standard_normal((n_mc1, nu_i))
        s_vec = np.zeros(nu_i); s_vec[0] = 1.0
        w_vec = np.zeros(nu_i); w_vec[0] = cos_th; w_vec[1] = np.sqrt(1.0 - cos_th**2)
        norm2 = np.sum(g**2, axis=1)
        c_th = r_test * nu_i
        val_nl = (1.0 - c_th / norm2) * cos_th + (2.0 * c_th / (norm2**2)) * (g @ s_vec) * (g @ w_vec)
        mean_th = (1.0 - r_test) * cos_th
        e_num = (cos_th**2) * (1.0 - 4.0 / nu_i + 8.0 / (nu_i * (nu_i + 2.0))) + 4.0 / (nu_i * (nu_i + 2.0))
        var_th = (r_test**2) * ((nu_i**2) * e_num / ((nu_i - 2.0) * (nu_i - 4.0)) - cos_th**2)
        mean_mc = float(np.mean(val_nl))
        var_mc = float(np.var(val_nl))
        assert abs(mean_mc - mean_th) < 5.0 * np.sqrt(var_th / n_mc1), f"NL mean mismatch nu={nu_i}"
        assert abs(var_mc - var_th) / var_th < 0.08, f"NL var mismatch nu={nu_i}"
        print(f"    nu={nu_i:3d}, r={r_test:.3f}, cos={cos_th:.1f}: E[w^T DPhi[s]]={mean_th:+.5f} (MC {mean_mc:+.5f}), "
              f"Var={var_th:.5f} (MC {var_mc:.5f})")

    lmax_b = 2000
    ell_b = np.arange(lmax_b + 1, dtype=np.float64)
    nu_b = (2.0 * ell_b + 1.0) * f_sky
    uK_am = np.deg2rad(1.0 / 60.0)

    def g_tsz(nu_GHz):
        x = nu_GHz / 56.78
        return x / np.tanh(x / 2.0) - 4.0

    channels = {
        "WMAP5_W1":     (beams_w["W1"],            (1000.0 * uK_am) ** 2, g_tsz(94.0)),
        "WMAP9_W1":     (beams_w["W1"],            (750.0  * uK_am) ** 2, g_tsz(94.0)),
        "Pl_PR1_44":    (gauss_beam(ell_b, 28.0),  (350.0  * uK_am) ** 2, g_tsz(44.0)),
        "Pl_PR1_70":    (gauss_beam(ell_b, 13.3),  (280.0  * uK_am) ** 2, g_tsz(70.0)),
        "Pl_PR1_100":   (gauss_beam(ell_b, 9.66),  (110.0  * uK_am) ** 2, g_tsz(100.0)),
        "Pl_PR1_143":   (gauss_beam(ell_b, 7.27),  (48.0   * uK_am) ** 2, g_tsz(143.0)),
        "Pl_PR1_217":   (gauss_beam(ell_b, 5.01),  (70.0   * uK_am) ** 2, 0.0),
        "Pl_PR1_353":   (gauss_beam(ell_b, 4.82),  (220.0  * uK_am) ** 2, g_tsz(353.0)),
        "Pl_PR1_SMICA": (gauss_beam(ell_b, 5.00),  (35.0   * uK_am) ** 2, 0.0),
        "Pl_PR1_143x2": (gauss_beam(ell_b, 7.27),  (96.0   * uK_am) ** 2, g_tsz(143.0)),
    }

    print("  -- 1c. Exact zero-crossing multipoles l_0 (E[F_l]>0) vs noise-CMB crossover l_eq (r_l<=0.5) --")
    expected_l0 = {
        "WMAP5_W1": 52, "WMAP9_W1": 67, "Pl_PR1_44": 137, "Pl_PR1_70": 183,
        "Pl_PR1_100": 305, "Pl_PR1_143": 403, "Pl_PR1_217": 357, "Pl_PR1_353": 226, "Pl_PR1_SMICA": 565,
    }
    l0_map = {}
    for cname in ["WMAP5_W1", "WMAP9_W1", "Pl_PR1_44", "Pl_PR1_70", "Pl_PR1_100", "Pl_PR1_143", "Pl_PR1_217", "Pl_PR1_353", "Pl_PR1_SMICA"]:
        Bl, Nl, _ = channels[cname]
        C_tot = Cl_th_2000 * Bl**2 + Nl
        r = np.where(C_tot > 0, (Cl_th_2000 * Bl**2) / C_tot, 0.0)
        EF = np.zeros(lmax_b + 1)
        EF[4:] = (1.0 - r[4:]) - 2.0 * r[4:] / (nu_b[4:] - 2.0)
        l0 = int(np.argmax(EF[4:] > 0)) + 4
        neg_after = np.where(EF[l0:] <= 0)[0]
        assert len(neg_after) == 0, f"Unexpected negative re-crossing in {cname}"
        assert l0 == expected_l0[cname], f"l0 mismatch for {cname}: got {l0}, expected {expected_l0[cname]}"
        l_eq = int(np.argmax(r[4:] <= 0.5)) + 4
        l0_map[cname] = l0
        print(f"    {cname:13s}: E[F_l]<0 on [4, {l0-1:3d}], E[F_l]>0 for all l>={l0:3d} "
              f"(2/(nu_l0-2)={2.0/(nu_b[l0]-2.0):.5f}) | noise=CMB (r_l=0.5) at l_eq={l_eq:4d}")

    lmax_cov = 300
    ell_c = np.arange(lmax_cov + 1, dtype=np.float64)
    Cl_th_c = Cl_th_2000[:lmax_cov + 1]
    Cl_obs_c = Cl_obs_2000[:lmax_cov + 1]
    Cl_w9_c = Cl_w9_1200[:lmax_cov + 1]
    B_pl5 = gauss_beam(ell_c, 5.0)
    B_w1_c = beams_w["W1"][:lmax_cov + 1]
    N_pl25 = np.full(lmax_cov + 1, (25.0 * uK_am) ** 2)
    N_w1_750 = np.full(lmax_cov + 1, (750.0 * uK_am) ** 2)
    N_w1_1000 = np.full(lmax_cov + 1, (1000.0 * uK_am) ** 2)

    def kab_spectra(Cl_t, Cl_o, Bl, Nl, fsky_local=0.75):
        larr = np.arange(len(Cl_t), dtype=np.float64)
        nu_l = (2.0 * larr + 1.0) * fsky_local
        C_tot = Cl_t * Bl**2 + Nl
        r = np.where(C_tot > 0, (Cl_t * Bl**2) / C_tot, 0.0)
        C_ens = np.zeros_like(Cl_t)
        C_wien = np.zeros_like(Cl_t)
        m = (larr >= 4) & (nu_l > 2.0)
        C_ens[m] = C_tot[m] * ((1.0 - r[m]) ** 2 + 2.0 * (r[m] ** 2) / (nu_l[m] - 2.0))
        C_wien[m] = C_tot[m] * ((1.0 - r[m]) ** 2)
        C_sky = Cl_o * Bl**2 + Nl
        F_r = np.zeros_like(Cl_t)
        F_r[m] = (C_sky[m] - Cl_t[m] * Bl[m] ** 2) / C_sky[m]
        C_real = (F_r**2) * C_sky
        C_fix_th = (F_r**2) * C_tot
        return C_ens, C_real, C_wien, C_fix_th

    Cl_pl_ens, Cl_pl_real, Cl_pl_wien, Cl_pl_fix_th = kab_spectra(Cl_th_c, Cl_obs_c, B_pl5, N_pl25, 0.75)
    Cl_pl_ens_f100, _, _, _ = kab_spectra(Cl_th_c, Cl_obs_c, B_pl5, N_pl25, 1.00)
    _, Cl_pl_real_w9, _, Cl_pl_fix_w9 = kab_spectra(Cl_th_c, Cl_w9_c, B_pl5, N_pl25, 0.75)
    Cl_w1_ens, Cl_w1_real, Cl_w1_wien, _ = kab_spectra(Cl_th_c, Cl_obs_c, B_w1_c, N_w1_750, 0.75)
    Cl_w5_ens, Cl_w5_real, _, _ = kab_spectra(Cl_th_c, Cl_obs_c, B_w1_c, N_w1_1000, 0.75)
    W25_c = disc_window_Wl(lmax_cov, 25.0)
    fac_c = (2.0 * ell_c + 1.0) / (4.0 * np.pi)

    print("  -- 1d. Filtered-map & 25' aperture RMS and low-l concentration --")
    for lbl, Cf in [("Planck KAB (ens f75)", Cl_pl_ens), ("Planck KAB (ens f100)", Cl_pl_ens_f100),
                    ("Planck KAB (real P18)", Cl_pl_real), ("Planck KAB (real W9)", Cl_pl_real_w9),
                    ("WMAP9 W1 KAB (ens)", Cl_w1_ens), ("WMAP9 W1 KAB (real P18)", Cl_w1_real),
                    ("WMAP9 W1 Opt-Wiener", Cl_w1_wien)]:
        s_map = np.sqrt(np.sum(fac_c[4:] * Cf[4:]))
        s_25 = np.sqrt(np.sum(fac_c[4:] * Cf[4:] * W25_c[4:] ** 2))
        frac_4_30 = np.sum(fac_c[4:31] * Cf[4:31] * W25_c[4:31] ** 2) / (s_25**2) if s_25 > 0 else 0.0
        print(f"    {lbl:26s}: sigma_map(l<=300)={s_map:6.2f} uK, sigma_25'={s_25:6.2f} uK, frac(l=4..30)={100*frac_4_30:5.1f}%")
    assert np.sum(fac_c[4:31] * Cl_pl_ens[4:31] * W25_c[4:31] ** 2) / np.sum(fac_c[4:] * Cl_pl_ens[4:] * W25_c[4:] ** 2) > 0.80

    # ==========================================================================
    # MODULE 2: Theorem 2 (Exact Harmonic Covariance with Step-5 Cut-Sky Removal)
    # ==========================================================================
    print("\n[MODULE 2] Theorem 2: Exact Harmonic Covariance with Step-5 Masked Dipole Removal")
    u_sky_15 = compute_u_lm_cutsky(15.0, lmax_cov)
    u_sky_20 = compute_u_lm_cutsky(20.0, lmax_cov)

    mcxc_b15 = [r for r in mcxc if abs(r["b"]) >= 15.0 and r["m500"] >= 1e13]
    mcxc_b15_noNEP = [r for r in mcxc_b15 if r["cat"] != "NEP"]
    mcxc_b15_RASS = [r for r in mcxc_b15 if r["cat"] in ("NORAS/REFLEX", "BCS", "SGP", "NEP", "CIZA", "MACS")]
    mcxc_b15_RASS_noNEP = [r for r in mcxc_b15_RASS if r["cat"] != "NEP"]
    mcxc_top200 = sorted(mcxc_b15, key=lambda r: r["m500"], reverse=True)[:200]
    rng2 = np.random.default_rng(999)
    mcxc_1321 = [mcxc_b15[i] for i in rng2.choice(len(mcxc_b15), size=1321, replace=False)]

    rass_all = [r for r in mcxc if r["cat"] in ("NORAS/REFLEX", "BCS", "SGP", "NEP", "CIZA", "MACS") and abs(r["b"]) >= 20.0]
    rass_T1 = [r for r in rass_all if r["lx"] >= 0.5e44]
    rass_T1_noNEP = [r for r in rass_T1 if r["cat"] != "NEP"]
    rass_Lx2_z25 = [r for r in rass_T1 if r["lx"] >= 2.0e44 and r["z"] <= 0.25]
    rass_Lx2_z20 = [r for r in rass_T1 if r["lx"] >= 2.0e44 and r["z"] <= 0.20]
    rass_Lx2_z16 = [r for r in rass_T1 if r["lx"] >= 2.0e44 and r["z"] <= 0.16]

    vz_b15 = [{"l": float(x[0]), "b": float(x[1])} for x in vizier_rass if abs(x[1]) >= 15.0]
    vz_b20 = [{"l": float(x[0]), "b": float(x[1])} for x in vizier_rass if abs(x[1]) >= 20.0]

    rng_rand = np.random.default_rng(777)

    def rand_unmasked(N, bmin):
        out = []
        while len(out) < N:
            b = float(np.rad2deg(np.arcsin(rng_rand.uniform(-1.0, 1.0))))
            if abs(b) >= bmin:
                out.append({"l": float(rng_rand.uniform(0.0, 360.0)), "b": b})
        return out

    rand_1644 = rand_unmasked(len(mcxc_b15), 15.0)
    rand_1321 = rand_unmasked(1321, 15.0)
    rand_200 = rand_unmasked(200, 15.0)
    rand_797 = rand_unmasked(len(rass_T1), 20.0)

    sample_defs = [
        ("MCXC |b|>=15, M>=1e13 (Full)", mcxc_b15, 15.0),
        ("MCXC |b|>=15, no NEP", mcxc_b15_noNEP, 15.0),
        ("MCXC |b|>=15, N=1321 proxy", mcxc_1321, 15.0),
        ("MCXC |b|>=15, RASS (w/ NEP)", mcxc_b15_RASS, 15.0),
        ("MCXC |b|>=15, RASS (no NEP)", mcxc_b15_RASS_noNEP, 15.0),
        ("MCXC Top-200 Massive (Fig 12)", mcxc_top200, 15.0),
        ("Random N=1644 |b|>=15", rand_1644, 15.0),
        ("Random N=1321 |b|>=15", rand_1321, 15.0),
        ("Random N=200  |b|>=15", rand_200, 15.0),
        ("RASS T1 (Lx>=0.5, |b|>=20)", rass_T1, 20.0),
        ("RASS T1 no-NEP", rass_T1_noNEP, 20.0),
        ("Random N=797  |b|>=20", rand_797, 20.0),
        ("VizieR RASS |b|>=15", vz_b15, 15.0),
        ("VizieR RASS |b|>=20", vz_b20, 20.0),
        ("RASS Lx>=2, z<=0.25", rass_Lx2_z25, 20.0),
        ("RASS Lx>=2, z<=0.20", rass_Lx2_z20, 20.0),
        ("RASS Lx>=2, z<=0.16", rass_Lx2_z16, 20.0),
    ]

    u_cache = {}
    for sname, srows, bmin in sample_defs:
        u, AAt, vecs = compute_u_lm_catalog([r["l"] for r in srows], [r["b"] for r in srows], lmax_cov)
        u_cache[sname] = (len(srows), u, AAt, u_sky_15 if bmin == 15.0 else u_sky_20, vecs)

    w_pix_full, ov_pairs = pixel_union_weights(mcxc_b15)
    u_mcxc_wt, AAt_wt, _ = compute_u_lm_catalog([r["l"] for r in mcxc_b15], [r["b"] for r in mcxc_b15], lmax_cov, weights=w_pix_full)
    w_pix_1321, _ = pixel_union_weights(mcxc_1321)
    u_mcxc_1321_wt, AAt_1321_wt, _ = compute_u_lm_catalog([r["l"] for r in mcxc_1321], [r["b"] for r in mcxc_1321], lmax_cov, weights=w_pix_1321)
    w_pix_top200, _ = pixel_union_weights(mcxc_top200)
    u_top200_wt, AAt_top200_wt, _ = compute_u_lm_catalog([r["l"] for r in mcxc_top200], [r["b"] for r in mcxc_top200], lmax_cov, weights=w_pix_top200)

    var_ap_pl_ens = float(np.sum(fac_c[4:] * Cl_pl_ens[4:] * W25_c[4:] ** 2))
    var_ap_pl_real = float(np.sum(fac_c[4:] * Cl_pl_real[4:] * W25_c[4:] ** 2))
    var_ap_w1_wien = float(np.sum(fac_c[4:] * Cl_w1_wien[4:] * W25_c[4:] ** 2))
    var_ap_w5_ens = float(np.sum(fac_c[4:] * Cl_w5_ens[4:] * W25_c[4:] ** 2))

    print(f"  {'Sample':30s} {'N':>4s} | {'Diag(ens)':>17s} | {'NoSt5(ens)':>17s} | {'Step5(ens)':>17s} | {'Rat(ens)':>8s} | {'Rat(real)':>9s} | {'Rat(Wien)':>9s}")
    ratios_ens = {}
    ratios_real = {}
    for sname, _, _ in sample_defs:
        N, u, AAt, usky, _ = u_cache[sname]
        Cd_e = var_ap_pl_ens * AAt
        Cn_e = cov_from_u(u, usky, Cl_pl_ens, W25_c, step5=False)
        C5_e = cov_from_u(u, usky, Cl_pl_ens, W25_c, step5=True)
        Cd_r = var_ap_pl_real * AAt
        C5_r = cov_from_u(u, usky, Cl_pl_real, W25_c, step5=True)
        Cd_w = var_ap_w1_wien * AAt
        C5_w = cov_from_u(u, usky, Cl_w1_wien, W25_c, step5=True)

        sd = np.sqrt(np.diag(Cd_e)[1:])
        sn = np.sqrt(np.diag(Cn_e)[1:])
        s5 = np.sqrt(np.diag(C5_e)[1:])
        re = np.sqrt(np.trace(C5_e[1:, 1:]) / np.trace(Cd_e[1:, 1:]))
        rr = np.sqrt(np.trace(C5_r[1:, 1:]) / np.trace(Cd_r[1:, 1:]))
        rw = np.sqrt(np.trace(C5_w[1:, 1:]) / np.trace(Cd_w[1:, 1:]))
        ratios_ens[sname] = (re, s5 / sd, s5)
        ratios_real[sname] = (rr, np.sqrt(np.diag(C5_r)[1:]) / np.sqrt(np.diag(Cd_r)[1:]))
        print(f"  {sname:30s} {N:4d} | {sd[0]:5.2f},{sd[1]:5.2f},{sd[2]:5.2f} | {sn[0]:5.2f},{sn[1]:5.2f},{sn[2]:5.2f} | "
              f"{s5[0]:5.2f},{s5[1]:5.2f},{s5[2]:5.2f} | {re:7.3f}x | {rr:8.3f}x | {rw:8.3f}x")

    C5_wt = cov_from_u(u_mcxc_wt, u_sky_15, Cl_pl_ens, W25_c, step5=True)
    Cd_wt = var_ap_pl_ens * AAt_wt
    rat_wt = np.sqrt(np.trace(C5_wt[1:, 1:]) / np.trace(Cd_wt[1:, 1:]))
    s5_wt = np.sqrt(np.diag(C5_wt)[1:])
    sd_wt = np.sqrt(np.diag(Cd_wt)[1:])
    C5_wt_r = cov_from_u(u_mcxc_wt, u_sky_15, Cl_pl_real, W25_c, step5=True)
    Cd_wt_r = var_ap_pl_real * AAt_wt
    rat_wt_r = np.sqrt(np.trace(C5_wt_r[1:, 1:]) / np.trace(Cd_wt_r[1:, 1:]))
    print(f"  MCXC Pixel-Union Weighted (ov_pairs={ov_pairs}, sum_w={np.sum(w_pix_full):.1f}): "
          f"Diag(ens)=({sd_wt[0]:.2f},{sd_wt[1]:.2f},{sd_wt[2]:.2f}), Exact(ens)=({s5_wt[0]:.2f},{s5_wt[1]:.2f},{s5_wt[2]:.2f}), "
          f"Rat(ens)={rat_wt:.3f}x (Y={s5_wt[1]/sd_wt[1]:.2f}x), Rat(real)={rat_wt_r:.3f}x")

    u_mcxc_full = u_cache["MCXC |b|>=15, M>=1e13 (Full)"][1]
    rms_l = {}
    for lc in [50, 100, 200, 300]:
        Cc = cov_from_u(u_mcxc_full, u_sky_15, Cl_pl_ens, W25_c, step5=True, lmax=lc)
        rms_l[lc] = float(np.sqrt(np.trace(Cc[1:, 1:])))
    print(f"  lmax convergence (MCXC Full RMS): l=50:{rms_l[50]:.4f}, l=100:{rms_l[100]:.4f}, "
          f"l=200:{rms_l[200]:.4f}, l=300:{rms_l[300]:.4f} uK (l<=200 captures {100*rms_l[200]/rms_l[300]:.2f}%)")

    assert 2.10 < ratios_ens["MCXC |b|>=15, M>=1e13 (Full)"][0] < 2.25
    assert 1.85 < rat_wt < 1.95
    assert 0.90 < ratios_ens["Random N=1644 |b|>=15"][0] < 1.05
    assert 0.90 < ratios_ens["MCXC Top-200 Massive (Fig 12)"][0] < 1.05
    assert 1.50 < ratios_ens["RASS T1 (Lx>=0.5, |b|>=20)"][0] < 1.60
    assert 1.42 < ratios_ens["VizieR RASS |b|>=20"][0] < 1.53
    assert rms_l[200] / rms_l[300] > 0.998

    # ==========================================================================
    # MODULE 3: (3a) Like-for-Like Planck XIII Figs. 10-12 Comparison &
    #           (3b) Comprehensive 4-Point Audit of Atrio-Barandela (2013) Sec. 4
    # ==========================================================================
    print("\n[MODULE 3] Like-for-Like Planck XIII Figs. 10-12 Audit & Atrio-Barandela (2013) Sec. 4 Z-Rotation Tests")
    print("  -- 3a. Like-for-Like Comparison Against Planck XIII Figs. 10-12 (EPS-Decoded Reference Benchmarks) --")
    print("    Planck XIII Published EPS Benchmarks (2D-ILC, N=1321 in Figs 10-11, Top-200 in Fig 12):")
    print("      Fig 10 (2D-ILC M1 Rand N=1321): sigma_0=0.413 uK => sigma_25'~15.0 uK; d_meas=(+1.562,-2.560,+1.237), |d|=3.244 uK")
    print("      Fig 11 (N=1321, d_meas=3.244):  Black=1.226 (0.0%/0.0%), Blue=1.237 (0.0%/0.0%),")
    print("                                      Green(M2)=2.159 (10.38%>=3.244, 3.90%>=4.0, 1.761x), Red(M3)=2.289 (10.50%, 3.89%, 1.867x)")
    print("      Fig 12 (Top200, d_meas=2.527):  Black=3.001 (55.62%>=2.527, 14.73%>=4.0),")
    print("                                      Green(M2)=3.291 (55.68%, 21.33%, 1.097x), Red(M3)=3.360 (56.66%, 24.63%, 1.120x)")

    s25_p18 = float(np.sqrt(np.sum(fac_c[4:] * Cl_pl_real[4:] * W25_c[4:] ** 2)))
    Cl_pl_norm15 = Cl_pl_real * (15.0 / s25_p18) ** 2

    like_cats = [
        ("Rand N=1321 |b|>=15", u_cache["Random N=1321 |b|>=15"][1], u_sky_15),
        ("MCXC N=1321 pixwt",   u_mcxc_1321_wt, u_sky_15),
        ("MCXC N=1644 pixwt",   u_mcxc_wt, u_sky_15),
        ("MCXC N=1644 unwt",    u_cache["MCXC |b|>=15, M>=1e13 (Full)"][1], u_sky_15),
        ("Rand N=200  |b|>=15", u_cache["Random N=200  |b|>=15"][1], u_sky_15),
        ("Top-200     pixwt",   u_top200_wt, u_sky_15),
        ("RASS T1     N=797",   u_cache["RASS T1 (Lx>=0.5, |b|>=20)"][1], u_sky_20),
        ("Rand N=797  |b|>=20", u_cache["Random N=797  |b|>=20"][1], u_sky_20),
    ]

    rng3a = np.random.default_rng(101)
    n_draws_g = 100_000
    z3_std = rng3a.standard_normal((n_draws_g, 3)) ** 2

    spec_list_3a = [
        ("Knox ens f75 (19.54 uK; old baseline)", Cl_pl_ens),
        ("Realized P18 (16.32 uK; unscaled)",     Cl_pl_real),
        ("Realized W9  (14.86 uK; unscaled)",     Cl_pl_real_w9),
        ("Realized P18 scaled to Fig10 15.0 uK",  Cl_pl_norm15),
        ("Fixed W9 F_l on th CMB (14.61 uK)",     Cl_pl_fix_w9),
    ]
    rms_summary_3a = {}
    for s_lbl, Cf_u in spec_list_3a:
        print(f"    [{s_lbl}]")
        rms_map = {}
        for c_lbl, u_cat, u_sk in like_cats:
            C3 = cov_from_u(u_cat, u_sk, Cf_u, W25_c, step5=True)[1:, 1:]
            rms = float(np.sqrt(np.trace(C3)))
            evals = np.linalg.eigvalsh(C3)
            amps = np.sqrt(z3_std @ np.maximum(evals, 0.0))
            p324 = 100.0 * float(np.mean(amps >= 3.244))
            p40 = 100.0 * float(np.mean(amps >= 4.0))
            p253 = 100.0 * float(np.mean(amps >= 2.527))
            rms_map[c_lbl] = (rms, p324, p40, p253)
            print(f"      {c_lbl:20s}: RMS={rms:.3f} uK | P(>=3.244)={p324:5.2f}%, P(>=4.0)={p40:5.2f}%, P(>=2.527)={p253:5.2f}%")
        r_1321 = rms_map["MCXC N=1321 pixwt"][0] / rms_map["Rand N=1321 |b|>=15"][0]
        r_200 = rms_map["Top-200     pixwt"][0] / rms_map["Rand N=200  |b|>=15"][0]
        print(f"      Widening ratios: MCXC-1321(pixwt)/Rand-1321={r_1321:.3f}x (Fig11 Green: 1.761x), "
              f"Top200(pixwt)/Rand-200={r_200:.3f}x (Fig12 Green: 1.097x)")
        rms_summary_3a[s_lbl] = rms_map

    # 10-seed stability check of N=1,321 random MCXC subsamples (pixel-union weighted)
    rng_seed10 = np.random.default_rng(123)
    s10_p18, s10_p15, s10_w9 = [], [], []
    for _ in range(10):
        sub = [mcxc_b15[i] for i in rng_seed10.choice(len(mcxc_b15), size=1321, replace=False)]
        w_s, _ = pixel_union_weights(sub)
        u_s, _, _ = compute_u_lm_catalog([r["l"] for r in sub], [r["b"] for r in sub], lmax_cov, weights=w_s)
        s10_p18.append(float(np.sqrt(np.trace(cov_from_u(u_s, u_sky_15, Cl_pl_real, W25_c, step5=True)[1:, 1:]))))
        s10_p15.append(float(np.sqrt(np.trace(cov_from_u(u_s, u_sky_15, Cl_pl_norm15, W25_c, step5=True)[1:, 1:]))))
        s10_w9.append(float(np.sqrt(np.trace(cov_from_u(u_s, u_sky_15, Cl_pl_real_w9, W25_c, step5=True)[1:, 1:]))))
    print(f"    10-seed N=1321 MCXC(pixwt) RMS stability: P18={np.mean(s10_p18):.3f}+-{np.std(s10_p18):.3f} uK, "
          f"P18_15uK={np.mean(s10_p15):.3f}+-{np.std(s10_p15):.3f} uK, W9={np.mean(s10_w9):.3f}+-{np.std(s10_w9):.3f} uK")

    # 2,000-sky full spherical-harmonic MC cross-check against analytic Theorem 2 (on Realized P18 & Knox ens)
    w_s5 = np.array([1.0, W25_c[1], W25_c[1], W25_c[1]])
    n_modes_c = (lmax_cov + 1) * (lmax_cov + 2) // 2
    m_arr_c = np.zeros(n_modes_c, dtype=np.int32)
    sqrt_C_real = np.zeros(n_modes_c)
    for l in range(4, lmax_cov + 1):
        i0 = l * (l + 1) // 2
        sqrt_C_real[i0:i0 + l + 1] = np.sqrt(Cl_pl_real[l])
        m_arr_c[i0:i0 + l + 1] = np.arange(l + 1)
    active = sqrt_C_real > 0
    m0_act = (m_arr_c[active] == 0)
    s_act_r = sqrt_C_real[active]
    rng3_mc = np.random.default_rng(102)
    n_sims3 = 2000
    g0_all = rng3_mc.standard_normal((n_sims3, int(np.sum(m0_act))))
    gr_all = rng3_mc.standard_normal((n_sims3, int(np.sum(~m0_act))))
    gi_all = rng3_mc.standard_normal((n_sims3, int(np.sum(~m0_act))))
    print("    2,000-sky spherical-harmonic MC validation vs Theorem 2 (Realized P18, 16.32 uK):")
    for c_lbl, u_cat, u_sk in like_cats[:6]:
        C_th = cov_from_u(u_cat, u_sk, Cl_pl_real, W25_c, step5=True)[1:, 1:]
        rms_th = float(np.sqrt(np.trace(C_th)))
        v = np.zeros((n_modes_c, 4), dtype=np.complex128)
        for l in range(4, lmax_cov + 1):
            i0 = l * (l + 1) // 2
            v[i0:i0 + l + 1] = W25_c[l] * u_cat[i0:i0 + l + 1] - w_s5[None, :] * u_sk[i0:i0 + l + 1]
        v_act = v[active]
        v_m0 = v_act[m0_act].real * s_act_r[m0_act, None]
        v_mp = v_act[~m0_act] * (np.sqrt(2.0) * s_act_r[~m0_act, None])
        betas = g0_all @ v_m0 + gr_all @ v_mp.real - gi_all @ v_mp.imag
        amps = np.linalg.norm(betas[:, 1:], axis=1)
        rms_mc = float(np.sqrt(np.mean(amps**2)))
        assert abs(rms_mc - rms_th) / rms_th < 0.035, f"2000-sky MC mismatch on {c_lbl}"
        print(f"      {c_lbl:20s}: Analytic RMS={rms_th:.3f} vs 2000-sky MC={rms_mc:.3f} uK "
              f"(P>=3.244:{100*np.mean(amps>=3.244):5.2f}%, P>=4.0:{100*np.mean(amps>=4.0):5.2f}%)")

    assert 2.00 < rms_summary_3a["Realized W9  (14.86 uK; unscaled)"]["MCXC N=1321 pixwt"][0] < 2.25
    assert 2.15 < rms_summary_3a["Realized P18 (16.32 uK; unscaled)"]["MCXC N=1321 pixwt"][0] < 2.40
    assert 3.00 < rms_summary_3a["Realized W9  (14.86 uK; unscaled)"]["Top-200     pixwt"][0] < 3.40

    # -- 3b. Comprehensive 4-Point Audit of Atrio-Barandela (2013) Sec. 4 on Z-Axis Rotations --
    print("  -- 3b. 4-Point Audit of Atrio-Barandela (2013) Sec. 4 on Z-Axis Rotations --")
    lmax_rot = 150
    W25_r = W25_c[:lmax_rot + 1]
    w_s5_r = np.array([1.0, W25_r[1], W25_r[1], W25_r[1]])
    Cl_rot = Cl_pl_real[:lmax_rot + 1]
    u_sky_15_r = u_sky_15[:(lmax_rot + 1) * (lmax_rot + 2) // 2]
    u_sky_20_r = u_sky_20[:(lmax_rot + 1) * (lmax_rot + 2) // 2]
    n_rot_skies = 200
    dphis = np.deg2rad(np.arange(360))
    phase_rot = np.exp(1j * np.outer(dphis, np.arange(lmax_rot + 1)))
    cos_p, sin_p = np.cos(dphis), np.sin(dphis)

    rng3b = np.random.default_rng(4242)
    rot_a0 = np.zeros((n_rot_skies, lmax_rot + 1))
    rot_am = []
    for k in range(n_rot_skies):
        am_k = {}
        for l in range(4, lmax_rot + 1):
            sd = np.sqrt(Cl_rot[l])
            rot_a0[k, l] = rng3b.standard_normal() * sd
            am_k[l] = (rng3b.standard_normal(l) + 1j * rng3b.standard_normal(l)) * (sd / np.sqrt(2.0))
        rot_am.append(am_k)

    rot_cases = [
        ("MCXC_b15_pixwt", u_mcxc_wt[:(lmax_rot + 1) * (lmax_rot + 2) // 2], u_sky_15_r),
        ("RASS_T1_b20",    u_cache["RASS T1 (Lx>=0.5, |b|>=20)"][1][:(lmax_rot + 1) * (lmax_rot + 2) // 2], u_sky_20_r),
        ("Rand_1321_b15",  u_cache["Random N=1321 |b|>=15"][1][:(lmax_rot + 1) * (lmax_rot + 2) // 2], u_sky_15_r),
    ]
    print("    (i-iii) Symmetric-mask Fubini mean vs single-sky scatter, ACF/N_eff, off-diag C(a_1i,a_1j), m=0 lock, & X-Y mixing:")
    for rlbl, u_cl_r, u_sk_r in rot_cases:
        C_th = cov_from_u(u_cl_r, u_sk_r, Cl_rot, W25_r, step5=True, lmax=lmax_rot)[1:, 1:]
        sx_th, sy_th, sz_th = np.sqrt(np.diag(C_th))
        rms_th = float(np.sqrt(np.trace(C_th)))
        sxy_mix = float(np.sqrt(0.5 * (sx_th**2 + sy_th**2)))
        var_z_m0 = float(sum(Cl_rot[l] * abs(W25_r[l] * u_cl_r[l * (l + 1) // 2, 3] - w_s5_r[3] * u_sk_r[l * (l + 1) // 2, 3]) ** 2 for l in range(4, lmax_rot + 1)))

        rms_sky = np.zeros(n_rot_skies)
        rx_sky = np.zeros(n_rot_skies); ry_sky = np.zeros(n_rot_skies); rz_sky = np.zeros(n_rot_skies)
        sdz_sky = np.zeros(n_rot_skies)
        c_xy = np.zeros(n_rot_skies); c_xz = np.zeros(n_rot_skies); c_yz = np.zeros(n_rot_skies)
        p324_sky = np.zeros(n_rot_skies)
        acf_sum = np.zeros(180)

        for k in range(n_rot_skies):
            S_m = np.zeros((lmax_rot + 1, 4), dtype=np.complex128)
            bsky = np.zeros(4)
            am_k = rot_am[k]
            for l in range(4, lmax_rot + 1):
                i0 = l * (l + 1) // 2
                a0 = rot_a0[k, l]; am = am_k[l]
                S_m[0] += a0 * W25_r[l] * u_cl_r[i0]
                S_m[1:l + 1] += (am * W25_r[l])[:, None] * u_cl_r[i0 + 1:i0 + l + 1]
                bsky += (a0 * u_sk_r[i0]).real + 2.0 * (am[0] * u_sk_r[i0 + 1]).real
            b_cr = S_m[0].real[None, :] + 2.0 * (phase_rot[:, 1:] @ S_m[1:]).real
            bx = cos_p * b_cr[:, 1] - sin_p * b_cr[:, 2] - w_s5_r[1] * bsky[1]
            by = sin_p * b_cr[:, 1] + cos_p * b_cr[:, 2] - w_s5_r[2] * bsky[2]
            bz = b_cr[:, 3] - w_s5_r[3] * bsky[3]
            amp = np.sqrt(bx**2 + by**2 + bz**2)
            rms_sky[k] = np.sqrt(np.mean(amp**2))
            rx_sky[k] = np.sqrt(np.mean(bx**2))
            ry_sky[k] = np.sqrt(np.mean(by**2))
            rz_sky[k] = np.sqrt(np.mean(bz**2))
            sdz_sky[k] = np.std(bz)
            p324_sky[k] = np.mean(amp >= 3.244)
            c_xy[k] = np.mean(bx * by) / (rx_sky[k] * ry_sky[k])
            c_xz[k] = np.mean(bx * bz) / (rx_sky[k] * rz_sky[k])
            c_yz[k] = np.mean(by * bz) / (ry_sky[k] * rz_sky[k])
            ya = amp - np.mean(amp)
            fa = np.fft.rfft(ya)
            ac = np.fft.irfft(fa * np.conj(fa), n=360)
            acf_sum += ac[:180] / max(ac[0], 1e-30)

        acf_m = acf_sum / n_rot_skies
        dphi_e = int(np.argmax(acf_m < 1.0 / np.e))
        dphi_0 = int(np.argmax(acf_m <= 0.0))
        n_eff_acf = float(360.0 / (1.0 + 2.0 * np.sum(acf_m[1:] ** 2)))
        V_sky = rms_sky**2
        nu_eff_chi2 = float(2.0 * (np.mean(V_sky) ** 2) / np.var(V_sky))
        n_eff_3d = float(2.0 * np.trace(C_th @ C_th) / np.var(V_sky))
        fub_rms = float(np.sqrt(np.mean(V_sky)))
        fub_x = float(np.sqrt(np.mean(rx_sky**2)))
        fub_y = float(np.sqrt(np.mean(ry_sky**2)))
        fub_z = float(np.sqrt(np.mean(rz_sky**2)))
        assert abs(fub_rms - rms_th) / rms_th < 0.04, f"Fubini mismatch on {rlbl}"
        assert abs(fub_x - sxy_mix) / sxy_mix < 0.05 and abs(fub_y - sxy_mix) / sxy_mix < 0.05
        print(f"      {rlbl:15s}: Thm2 RMS={rms_th:.3f} (sx={sx_th:.3f}, sy={sy_th:.3f}, sz={sz_th:.3f}; mix_xy={sxy_mix:.3f}) | "
              f"Fubini={fub_rms:.3f} (x={fub_x:.3f}, y={fub_y:.3f}, z={fub_z:.3f})")
        print(f"        Single-sky RMS_rot: mean={np.mean(rms_sky):.3f}, std={np.std(rms_sky):.3f} ({100*np.std(rms_sky)/rms_th:.1f}%), "
              f"q05..q95=[{np.quantile(rms_sky,0.05):.2f}, {np.quantile(rms_sky,0.95):.2f}] | "
              f"P(>=3.244): mean={100*np.mean(p324_sky):.1f}%, q05..q95=[{100*np.quantile(p324_sky,0.05):.1f}%, {100*np.quantile(p324_sky,0.95):.1f}%]")
        print(f"        Correlations: ACF(1/e)={dphi_e} deg, zero={dphi_0} deg, N_eff(ACF)={n_eff_acf:.1f}, nu_eff(chi2)={nu_eff_chi2:.1f}, N_eff(3D)={n_eff_3d:.1f} | "
              f"med|C_xy,xz,yz|=({np.median(np.abs(c_xy)):.3f},{np.median(np.abs(c_xz)):.3f},{np.median(np.abs(c_yz)):.3f}) "
              f"[q90=({np.quantile(np.abs(c_xy),0.9):.3f},{np.quantile(np.abs(c_xz),0.9):.3f},{np.quantile(np.abs(c_yz),0.9):.3f})]")
        print(f"        m=0 locking of d_z: m=0 var frac={100*var_z_m0/sz_th**2:.1f}% -> mean-sub std(dz)={np.sqrt(np.mean(sdz_sky**2)):.3f} vs true sz={sz_th:.3f} uK")

    # Table 1 geometry check (Atrio-Barandela 2013 Sec. 4.2 polar hit-density 1/cos(b) weighting vs equal-cluster rotation)
    l_t1 = np.deg2rad([r["l"] for r in rass_T1]); b_t1 = np.deg2rad([r["b"] for r in rass_T1])
    xt1, yt1, zt1 = np.cos(b_t1) * np.cos(l_t1), np.cos(b_t1) * np.sin(l_t1), np.sin(b_t1)
    mx_eq = 0.5 * np.mean(xt1**2 + yt1**2); mz_eq = np.mean(zt1**2)
    w_stk = 1.0 / np.maximum(np.cos(b_t1), 0.05); w_stk /= np.sum(w_stk)
    mx_st = 0.5 * np.sum(w_stk * (xt1**2 + yt1**2)); mz_st = np.sum(w_stk * zt1**2)
    print(f"    (iv) Atrio-Barandela (2013) Table 1 geometry on RASS T1 [3<n_i^2>]^(-1/2):")
    print(f"      Direct T1:          X={1/np.sqrt(3*np.mean(xt1**2)):.3f}, Y={1/np.sqrt(3*np.mean(yt1**2)):.3f}, Z={1/np.sqrt(3*np.mean(zt1**2)):.3f}")
    print(f"      True rot-avg (eq):  X={1/np.sqrt(3*mx_eq):.3f}, Y={1/np.sqrt(3*mx_eq):.3f}, Z={1/np.sqrt(3*mz_eq):.3f} (Z strictly unchanged!)")
    print(f"      Hit-dens 1/cos(b):  X={1/np.sqrt(3*mx_st):.3f}, Y={1/np.sqrt(3*mx_st):.3f}, Z={1/np.sqrt(3*mz_st):.3f} (polar hit-density weighting inflates X,Y & shrinks Z)")

    # (v) Exact analytic asymmetric Galactic + point-source mask test via ExactSHT(120)
    lmax_as = 120
    sht120 = ExactSHT(lmax_as)
    rng_ps = np.random.default_rng(314)
    ps_l = rng_ps.uniform(0.0, 360.0, 120)
    ps_b = np.rad2deg(np.arcsin(rng_ps.uniform(-1.0, 1.0, 120)))
    ps_v = np.column_stack([
        np.cos(np.deg2rad(ps_b)) * np.cos(np.deg2rad(ps_l)),
        np.cos(np.deg2rad(ps_b)) * np.sin(np.deg2rad(ps_l)),
        np.sin(np.deg2rad(ps_b)),
    ])
    cos_ps = np.cos(np.deg2rad(1.5))

    def in_asym_kq75(l_deg, b_deg):
        l_rad = np.deg2rad(l_deg); b_rad = np.deg2rad(b_deg)
        b_cut = 12.0 + 16.0 * (np.cos(0.5 * l_rad) ** 4) + 8.0 * np.exp(-((np.mod(l_deg - 195.0 + 180.0, 360.0) - 180.0) / 30.0) ** 2)
        m_gal = np.abs(b_deg) < b_cut
        v = np.column_stack([np.cos(b_rad) * np.cos(l_rad), np.cos(b_rad) * np.sin(l_rad), np.sin(b_rad)])
        return m_gal | np.any((v @ ps_v.T) > cos_ps, axis=1)

    u_sky_asym, fsky_asym = compute_u_lm_mask_sht(sht120, in_asym_kq75)
    m13_all = [r for r in mcxc if r["m500"] >= 1e13]
    mcxc_asym = [r for r, bad in zip(m13_all, in_asym_kq75(np.array([r["l"] for r in m13_all]), np.array([r["b"] for r in m13_all]))) if not bad]
    rass_raw = [r for r in mcxc if r["cat"] in ("NORAS/REFLEX", "BCS", "SGP", "NEP", "CIZA", "MACS") and r["lx"] >= 0.5e44]
    rass_asym = [r for r, bad in zip(rass_raw, in_asym_kq75(np.array([r["l"] for r in rass_raw]), np.array([r["b"] for r in rass_raw]))) if not bad]

    print(f"    (v) Exact analytic non-axisymmetric KQ75/2D-ILC proxy mask (f_sky={fsky_asym:.3f}, lmax={lmax_as}, Realized P18):")
    for albl, arows, do_wt in [("MCXC_asym_pixwt", mcxc_asym, True), ("RASS_T1_asym", rass_asym, False)]:
        ls = np.array([r["l"] for r in arows]); bs = np.array([r["b"] for r in arows])
        w0 = pixel_union_weights(arows)[0] if do_wt else np.ones(len(arows))
        u0, _, _ = compute_u_lm_catalog(ls, bs, lmax_as, weights=w0)
        C0 = cov_from_u(u0, u_sky_asym, Cl_pl_real[:lmax_as + 1], W25_c[:lmax_as + 1], step5=True, lmax=lmax_as)[1:, 1:]
        rms0 = float(np.sqrt(np.trace(C0))); sx0, sy0, sz0 = np.sqrt(np.diag(C0))
        C_nm = np.zeros((3, 3)); C_wm = np.zeros((3, 3)); losses = []
        for ang_d in range(0, 360, 10):
            la = (ls + ang_d) % 360.0
            bad_a = in_asym_kq75(la, bs)
            losses.append(float(np.mean(bad_a)))
            u_nm, _, _ = compute_u_lm_catalog(la, bs, lmax_as, weights=w0)
            C_nm += cov_from_u(u_nm, u_sky_asym, Cl_pl_real[:lmax_as + 1], W25_c[:lmax_as + 1], step5=True, lmax=lmax_as)[1:, 1:]
            kp = ~bad_a
            u_wm, _, _ = compute_u_lm_catalog(la[kp], bs[kp], lmax_as, weights=w0[kp])
            C_wm += cov_from_u(u_wm, u_sky_asym, Cl_pl_real[:lmax_as + 1], W25_c[:lmax_as + 1], step5=True, lmax=lmax_as)[1:, 1:]
        C_nm /= 36.0; C_wm /= 36.0
        r_nm = float(np.sqrt(np.trace(C_nm))); r_wm = float(np.sqrt(np.trace(C_wm)))
        assert r_wm > r_nm > rms0, f"Expected asymmetric Step-5 mismatch + mask-loss inflation on {albl}"
        print(f"      {albl:16s} (N={len(arows)}, rot loss mean={100*np.mean(losses):.2f}%, max={100*np.max(losses):.2f}%):")
        print(f"        Method 2 (dphi=0):   RMS={rms0:.3f} (sx={sx0:.3f}, sy={sy0:.3f}, sz={sz0:.3f})")
        print(f"        Z-rot NO mask loss:  RMS={r_nm:.3f} (sx={np.sqrt(C_nm[0,0]):.3f}, sy={np.sqrt(C_nm[1,1]):.3f}, sz={np.sqrt(C_nm[2,2]):.3f}) [Step-5 mismatch={r_nm/rms0:.4f}x]")
        print(f"        Z-rot WITH loss:     RMS={r_wm:.3f} (sx={np.sqrt(C_wm[0,0]):.3f}, sy={np.sqrt(C_wm[1,1]):.3f}, sz={np.sqrt(C_wm[2,2]):.3f}) [total={r_wm/rms0:.4f}x, loss={r_wm/r_nm:.4f}x]")

    # ==========================================================================
    # MODULE 4: Exact KAB Aperture Optical-Depth Transfer & Multi-Frequency Audit
    # ==========================================================================
    print("\n[MODULE 4] Exact KAB Aperture Optical-Depth Transfer (Frozen vs Nonlinear, Multipole Regimes)")
    th_test = np.deg2rad(10.0 / 60.0)
    tg = np.geomspace(1e-4, 5.0, 400) * th_test
    prof_t = (1.0 + (tg / (0.15 * th_test)) ** 2) ** (-0.5)
    max_rel_han = 0.0
    for l_chk in [4, 20, 100, 300, 600, 1000]:
        I_leg = 2.0 * np.pi * np.trapezoid(prof_t * eval_legendre(l_chk, np.cos(tg)) * np.sin(tg), tg)
        I_han = 2.0 * np.pi * np.trapezoid(prof_t * j0((l_chk + 0.5) * tg) * tg, tg)
        max_rel_han = max(max_rel_han, abs(I_leg - I_han) / abs(I_leg))
    print(f"  4a. Spherical Legendre vs Hankel J_0((l+0.5)theta) max rel err (l=4..1000): {max_rel_han:.2e}")
    assert max_rel_han < 1e-5

    fac_b = (2.0 * ell_b + 1.0) / (4.0 * np.pi)
    T0_uK = 2.7255e6
    T0_100 = T0_uK * (100.0 / 299792.458)

    th500_pk, tau500_pk, Y500_pk = cluster_params(rass_Lx2_z16)
    W25_b = disc_window_Wl(lmax_b, 25.0)
    W5_b = disc_window_Wl(lmax_b, 5.0)
    z_w25 = np.where(np.diff(np.sign(W25_b[1:])) != 0)[0] + 1
    assert z_w25[0] == 526 and z_w25[1] == 964, f"Unexpected W_l(25') zeros: {z_w25[:4]}"

    prof_specs = [
        ("gnfw_iso", 5.0),
        ("gnfw_noniso_k05", 5.0),
        ("gnfw_noniso_k11", 5.0),
        ("beta23_rc015", 5.0),
        ("beta23_rc025", 5.0),
        ("beta23_rc015_x10", 10.0),
        ("poly_nfw", 5.0),
    ]
    tau_l_profs = {}
    ug_k05, Hg_k05 = None, None
    ug_iso, Hg_iso = None, None
    for pname, xm in prof_specs:
        ug, Hg, J1, Jmax = build_profile_hankel(pname, x_max=xm)
        if pname == "gnfw_noniso_k05":
            ug_k05, Hg_k05 = ug, Hg
        if pname == "gnfw_iso":
            ug_iso, Hg_iso = ug, Hg
        tl = np.array([np.mean(tau500_pk * np.interp((l + 0.5) * th500_pk, ug, Hg, right=0.0)) for l in range(lmax_b + 1)])
        tau_l_profs[pname] = tl

    tl_k05 = tau_l_profs["gnfw_noniso_k05"]
    tl_iso = tau_l_profs["gnfw_iso"]

    print("  -- 4b. Multipole-Regime Decomposition of C_{1,100}(25') (gnfw_noniso_k05, W_l zeros at 526, 964) --")
    for cname in ["WMAP5_W1", "WMAP9_W1", "Pl_PR1_44", "Pl_PR1_70", "Pl_PR1_100", "Pl_PR1_143", "Pl_PR1_217", "Pl_PR1_353", "Pl_PR1_SMICA"]:
        Bl, Nl, _ = channels[cname]
        C_tot = Cl_th_2000 * Bl**2 + Nl
        r = np.where(C_tot > 0, (Cl_th_2000 * Bl**2) / C_tot, 0.0)
        EF = np.zeros(lmax_b + 1); EF[4:] = (1.0 - r[4:]) - 2.0 * r[4:] / (nu_b[4:] - 2.0)
        FW = np.zeros(lmax_b + 1); FW[4:] = 1.0 - r[4:]
        w = T0_100 * fac_b * Bl * tl_k05 * W25_b
        l0 = l0_map[cname]
        l_cut = min(l0, 527)
        ef_tot = float(np.sum(w[4:] * EF[4:]))
        ef_a = float(np.sum(w[4:l_cut] * EF[4:l_cut]))
        ef_b = float(np.sum(w[l_cut:527] * EF[l_cut:527]))
        ef_c = float(np.sum(w[527:965] * EF[527:965]))
        ef_d = float(np.sum(w[965:] * EF[965:]))
        assert abs((ef_a + ef_b + ef_c + ef_d) - ef_tot) < 1e-12
        fw_tot = float(np.sum(w[4:] * FW[4:]))
        fw_m = float(np.sum(w[4:527] * FW[4:527]))
        fw_c = float(np.sum(w[527:965] * FW[527:965]))
        fw_s2 = float(np.sum(w[965:1399] * FW[965:1399]))
        fw_d = float(np.sum(w[965:] * FW[965:]))
        assert abs((fw_m + fw_c + fw_d) - fw_tot) < 1e-12
        b_lbl = f"[{l_cut}..526]" if l_cut <= 526 else "[empty]"
        print(f"    {cname:13s} (l0={l0:3d}): Lin E[F]={ef_tot:+.5f} "
              f"([4..{l_cut-1}]={ef_a:+.5f}, {b_lbl}={ef_b:+.5f}, [527..964]={ef_c:+.5f}, [965..]={ef_d:+.5f}) | "
              f"NL/W={fw_tot:+.5f} (main={fw_m:+.5f}, sl1={fw_c:+.5f}, sl2={fw_s2:+.5f}, hi={fw_d:+.5f})")

    print(f"  -- 4c. KAEEK peak bin proxy (RASS Lx>=2e44, z<=0.16, N={len(th500_pk)}, med theta_500={np.rad2deg(np.median(th500_pk))*60:.2f}') --")
    for pname, _ in prof_specs:
        tl = tau_l_profs[pname]
        print(f"    Profile: {pname}")
        for cname in ["WMAP5_W1", "WMAP9_W1", "Pl_PR1_44", "Pl_PR1_70", "Pl_PR1_100", "Pl_PR1_143", "Pl_PR1_217", "Pl_PR1_353", "Pl_PR1_SMICA", "Pl_PR1_143x2"]:
            Bl, Nl, _ = channels[cname]
            C_tot = Cl_th_2000 * Bl**2 + Nl
            r = np.where(C_tot > 0, (Cl_th_2000 * Bl**2) / C_tot, 0.0)
            E_F = np.zeros(lmax_b + 1)
            V_F = np.zeros(lmax_b + 1)
            E_F[4:] = (1.0 - r[4:]) - 2.0 * r[4:] / (nu_b[4:] - 2.0)
            V_F[4:] = (r[4:] ** 2) * 2.0 * (nu_b[4:] ** 2) / ((nu_b[4:] - 2.0) ** 2 * (nu_b[4:] - 4.0))
            F_W = np.zeros(lmax_b + 1); F_W[4:] = 1.0 - r[4:]

            C_sky_p = Cl_obs_2000 * Bl**2 + Nl
            F_p = np.zeros(lmax_b + 1)
            F_p[4:] = (C_sky_p[4:] - Cl_th_2000[4:] * Bl[4:] ** 2) / C_sky_p[4:]

            coeff = T0_100 * fac_b * Bl * tl * W25_b
            c_unf5 = float(T0_100 * np.sum(fac_b * Bl * tl * W5_b))
            c_kab5 = float(T0_100 * np.sum(fac_b[4:] * F_p[4:] * Bl[4:] * tl[4:] * W5_b[4:]))
            c_ens = float(np.sum(coeff[4:] * E_F[4:]))
            c_std = float(np.sqrt(np.sum((coeff[4:] ** 2) * V_F[4:])))
            c_rp = float(np.sum(coeff[4:] * F_p[4:]))
            c_nl = float(np.sum(coeff[4:] * F_W[4:]))
            v_req = 8.0 / abs(c_rp) * 100.0
            if cname in ("Pl_PR1_70", "Pl_PR1_100", "Pl_PR1_143", "Pl_PR1_217", "Pl_PR1_353", "Pl_PR1_SMICA"):
                assert c_ens < 0.0 and c_rp < 0.0, f"Expected negative frozen-linear Planck transfer for {pname}/{cname}"
                assert abs(c_rp) < 0.015, f"Expected |C1,100| < 0.015 for {pname}/{cname}"
                assert abs(c_nl) < 0.0040, f"Expected |C1,100^NL| < 0.0040 for {pname}/{cname}"
            if cname in ("Pl_PR1_100", "Pl_PR1_353"):
                assert c_nl > 0.0, f"Expected positive NL/Wiener transfer at {cname} for {pname}"
            if cname in ("Pl_PR1_143", "Pl_PR1_217", "Pl_PR1_SMICA"):
                assert c_nl < 0.0 and abs(c_nl) < 0.0010, f"Expected tiny negative NL transfer at l<=2000 for {pname}/{cname}"
            if pname in ("gnfw_noniso_k05", "gnfw_iso", "beta23_rc015", "poly_nfw") or cname in ("WMAP5_W1", "WMAP9_W1", "Pl_PR1_100", "Pl_PR1_143", "Pl_PR1_SMICA"):
                rf5 = c_unf5 / c_kab5 if abs(c_kab5) > 1e-6 else np.nan
                print(f"      {cname:13s}: unf5'={c_unf5:.3f}, RF5'={rf5:6.2f}, lin_ens={c_ens:+.4f}+-{c_std:.4f}, "
                      f"realP18={c_rp:+.4f}, NL/W={c_nl:+.5f}, V_req(real)={v_req:9,.0f} km/s")

    print("  -- 4d. 2,000-Sky Exact Nonlinear vs Frozen-Linear Harmonic MC (l<=2000, gnfw_noniso_k05, 25') --")
    rng_nl = np.random.default_rng(2026)
    n_sk_nl = 2000
    n_ell_nl = lmax_b - 3
    g_par = rng_nl.standard_normal((n_sk_nl, n_ell_nl))
    u_perp = rng_nl.chisquare(df=nu_b[4:] - 1.0, size=(n_sk_nl, n_ell_nl))
    X_cmb = (g_par**2 + u_perp) / nu_b[4:]
    for cname in ["WMAP9_W1", "Pl_PR1_70", "Pl_PR1_100", "Pl_PR1_143", "Pl_PR1_217", "Pl_PR1_353", "Pl_PR1_SMICA"]:
        Bl, Nl, _ = channels[cname]
        r = (Cl_th_2000[4:] * Bl[4:]**2) / (Cl_th_2000[4:] * Bl[4:]**2 + Nl)
        w = T0_100 * fac_b[4:] * Bl[4:] * tl_k05[4:] * W25_b[4:]
        F_lin = 1.0 - r[None, :] / X_cmb
        F_nl = F_lin + (2.0 * r[None, :] / (nu_b[4:][None, :] * (X_cmb**2))) * (g_par**2)
        c_lin = F_lin @ w
        c_nl = F_nl @ w
        th_lin = float(np.sum(w * ((1.0 - r) - 2.0 * r / (nu_b[4:] - 2.0))))
        th_nl = float(np.sum(w * (1.0 - r)))
        assert abs(np.mean(c_lin) - th_lin) < 4.0 * np.std(c_lin) / np.sqrt(n_sk_nl)
        assert abs(np.mean(c_nl) - th_nl) < 4.0 * np.std(c_nl) / np.sqrt(n_sk_nl)
        print(f"    {cname:13s}: LIN={np.mean(c_lin):+.5f}+-{np.std(c_lin):.5f} (Th={th_lin:+.5f}, P<0={100*np.mean(c_lin<0):5.1f}%) | "
              f"NL={np.mean(c_nl):+.5f}+-{np.std(c_nl):.5f} (Th={th_nl:+.5f}, P<0={100*np.mean(c_nl<0):5.1f}%)")

    print("  -- 4e. High-l Convergence Check (lmax=2000 vs 5000, gnfw_noniso_k05, 25') --")
    lmax_5k = 5000
    ell_5k = np.arange(lmax_5k + 1, dtype=np.float64)
    Cl_th_5k = np.zeros(lmax_5k + 1)
    Cl_th_5k[:2001] = Cl_th_2000
    silk_rate = np.log(Cl_th_2000[1800] / Cl_th_2000[2000]) / 200.0
    Cl_th_5k[2001:] = Cl_th_2000[2000] * np.exp(-silk_rate * (ell_5k[2001:] - 2000.0))
    fac_5k = (2.0 * ell_5k + 1.0) / (4.0 * np.pi)
    nu_5k = (2.0 * ell_5k + 1.0) * f_sky
    W25_5k = disc_window_Wl(lmax_5k, 25.0)
    tl_5k = np.array([np.mean(tau500_pk * np.interp((l + 0.5) * th500_pk, ug_k05, Hg_k05, right=0.0)) for l in range(lmax_5k + 1)])
    for cname, fwhm, sigN in [
        ("Pl_PR1_70", 13.3, 280.0), ("Pl_PR1_100", 9.66, 110.0), ("Pl_PR1_143", 7.27, 48.0),
        ("Pl_PR1_217", 5.01, 70.0), ("Pl_PR1_353", 4.82, 220.0), ("Pl_PR1_SMICA", 5.00, 35.0),
    ]:
        Bl5 = gauss_beam(ell_5k, fwhm)
        Nl5 = (sigN * uK_am) ** 2
        r5 = (Cl_th_5k * Bl5**2) / (Cl_th_5k * Bl5**2 + Nl5)
        EF5 = np.zeros(lmax_5k + 1); EF5[4:] = (1.0 - r5[4:]) - 2.0 * r5[4:] / (nu_5k[4:] - 2.0)
        FW5 = np.zeros(lmax_5k + 1); FW5[4:] = 1.0 - r5[4:]
        w5 = T0_100 * fac_5k * Bl5 * tl_5k * W25_5k
        c_lin2k, c_lin5k = float(np.sum(w5[4:2001] * EF5[4:2001])), float(np.sum(w5[4:] * EF5[4:]))
        c_nl2k, c_nl5k = float(np.sum(w5[4:2001] * FW5[4:2001])), float(np.sum(w5[4:] * FW5[4:]))
        assert c_lin5k < 0.0 and abs(c_nl5k) < 0.0030
        print(f"    {cname:13s}: LIN(l<=2000 -> 5000): {c_lin2k:+.5f} -> {c_lin5k:+.5f} | "
              f"NL/W(l<=2000 -> 5000): {c_nl2k:+.5f} -> {c_nl5k:+.5f}")

    print("  -- 4f. Aperture scan 2' .. 40' (gnfw_noniso_k05, realized P18) --")
    Y_to_tau = float(np.mean(Y500_pk) / np.mean(tau500_pk))
    for ap in [2, 5, 10, 15, 20, 25, 30, 35, 40]:
        W_ap = disc_window_Wl(lmax_b, float(ap))
        vals = {}
        for cname in ["WMAP9_W1", "Pl_PR1_70", "Pl_PR1_100", "Pl_PR1_143", "Pl_PR1_SMICA"]:
            Bl, Nl, gnu = channels[cname]
            Cs = Cl_obs_2000 * Bl**2 + Nl
            Fr = np.zeros(lmax_b + 1)
            Fr[4:] = (Cs[4:] - Cl_th_2000[4:] * Bl[4:] ** 2) / Cs[4:]
            vals[cname] = float(T0_100 * np.sum(fac_b[4:] * Fr[4:] * Bl[4:] * tl_k05[4:] * W_ap[4:]))
            if cname in ("WMAP9_W1", "Pl_PR1_70"):
                vals[cname + "_tsz"] = float(T0_uK * gnu * np.sum(fac_b[4:] * Fr[4:] * Bl[4:] * tl_iso[4:] * Y_to_tau * W_ap[4:]))
        print(f"    ap={ap:2d}': W1_KAB={vals['WMAP9_W1']:+.4f} (tSZ={vals['WMAP9_W1_tsz']:+6.2f} uK) | "
              f"P70={vals['Pl_PR1_70']:+.4f} (tSZ={vals['Pl_PR1_70_tsz']:+6.2f}) | "
              f"P100={vals['Pl_PR1_100']:+.4f} | P143={vals['Pl_PR1_143']:+.4f} | SMICA={vals['Pl_PR1_SMICA']:+.4f}")

    print("  -- Binning/Smoothing Sweep Dl = 1, 5, 10, 20, inf (gnfw_noniso_k05, 25', ALL channels) --")
    for cname in ["WMAP5_W1", "WMAP9_W1", "Pl_PR1_44", "Pl_PR1_70", "Pl_PR1_100", "Pl_PR1_143", "Pl_PR1_217", "Pl_PR1_353", "Pl_PR1_SMICA"]:
        Bl, Nl, _ = channels[cname]
        C_tot = Cl_th_2000 * Bl**2 + Nl
        r = np.where(C_tot > 0, (Cl_th_2000 * Bl**2) / C_tot, 0.0)
        res = []
        for dl in [1.0, 5.0, 10.0, 20.0, np.inf]:
            E_F = np.zeros(lmax_b + 1)
            if np.isinf(dl):
                E_F[4:] = 1.0 - r[4:]
            else:
                E_F[4:] = (1.0 - r[4:]) - 2.0 * r[4:] / ((2.0 * ell_b[4:] + 1.0) * f_sky * dl - 2.0)
            res.append(float(T0_100 * np.sum(fac_b[4:] * E_F[4:] * Bl[4:] * tl_k05[4:] * W25_b[4:])))
        print(f"    {cname:13s}: Dl=1:{res[0]:+.5f}, Dl=5:{res[1]:+.5f}, Dl=10:{res[2]:+.5f}, "
              f"Dl=20:{res[3]:+.5f}, Dl=inf:{res[4]:+.5f} (V_req={8.0/abs(res[4])*100:,.0f} km/s)")
        if cname in ("Pl_PR1_100", "Pl_PR1_353"):
            assert res[0] < 0.0 and res[1] > 0.0 and res[4] > 0.0
        if cname in ("Pl_PR1_70", "Pl_PR1_100", "Pl_PR1_143", "Pl_PR1_217", "Pl_PR1_353", "Pl_PR1_SMICA"):
            assert abs(res[4]) < 0.0025

    B143, N143, _ = channels["Pl_PR1_143"]
    Cs143 = Cl_obs_2000 * B143**2 + N143
    F143 = np.zeros(lmax_b + 1); F143[4:] = (Cs143[4:] - Cl_th_2000[4:] * B143[4:] ** 2) / Cs143[4:]
    F143_cl = np.maximum(0.0, F143)
    Cs143_fg = 1.10 * Cl_obs_2000 * B143**2 + N143
    F143_fg = np.zeros(lmax_b + 1); F143_fg[4:] = (Cs143_fg[4:] - Cl_th_2000[4:] * B143[4:] ** 2) / Cs143_fg[4:]
    c_cl = float(T0_100 * np.sum(fac_b[4:] * F143_cl[4:] * B143[4:] * tl_k05[4:] * W25_b[4:]))
    c_fg = float(T0_100 * np.sum(fac_b[4:] * F143_fg[4:] * B143[4:] * tl_k05[4:] * W25_b[4:]))
    print(f"  -- Edge-case filters (Pl_PR1_143, 25'): F>=0 clamped -> {c_cl:+.5f} (V_req={8/c_cl*100:,.0f} km/s); "
          f"+10% excess sky -> {c_fg:+.5f} (V_req={8/c_fg*100:,.0f} km/s)")
    assert c_cl < 0.015 and c_fg < 0.030

    lmax_cc = 700
    l_pk = np.deg2rad([r["l"] for r in rass_Lx2_z16])
    b_pk = np.deg2rad([r["b"] for r in rass_Lx2_z16])
    v_pk = np.column_stack([np.cos(b_pk) * np.cos(l_pk), np.cos(b_pk) * np.sin(l_pk), np.sin(b_pk)])
    N_pk = len(rass_Lx2_z16)
    X_pk = np.column_stack([np.ones(N_pk), v_pk])
    A_pk = np.linalg.inv(X_pk.T @ X_pk) @ X_pk.T
    cos_pk = np.clip(v_pk @ v_pk.T, -1.0, 1.0)
    s_y = T0_100 * v_pk[:, 1]
    tau_jl = np.zeros((N_pk, lmax_cc + 1))
    for l in range(lmax_cc + 1):
        tau_jl[:, l] = tau500_pk * np.interp((l + 0.5) * th500_pk, ug_k05, Hg_k05, right=0.0)
    cc_chs = ["WMAP9_W1", "Pl_PR1_70", "Pl_PR1_143", "Pl_PR1_SMICA"]
    t_full = {c: np.zeros(N_pk) for c in cc_chs}
    t_self = {c: np.zeros(N_pk) for c in cc_chs}
    F_cc = {}
    for c in cc_chs:
        Bl, Nl, _ = channels[c]
        Cs = Cl_obs_2000[:lmax_cc + 1] * Bl[:lmax_cc + 1] ** 2 + Nl
        F = np.zeros(lmax_cc + 1)
        F[4:] = (Cs[4:] - Cl_th_2000[4:lmax_cc + 1] * Bl[4:lmax_cc + 1] ** 2) / Cs[4:]
        F_cc[c] = (F, Bl[:lmax_cc + 1])
    P0, P1 = np.ones((N_pk, N_pk)), cos_pk.copy()
    for l in range(lmax_cc + 1):
        if l == 0:
            Pl = P0
        elif l == 1:
            Pl = P1
        else:
            P2 = ((2 * l - 1) * cos_pk * P1 - (l - 1) * P0) / l
            P0, P1 = P1, P2
            Pl = P1
        if l >= 4:
            wl = (2 * l + 1) / (4.0 * np.pi) * W25_b[l]
            vl = Pl @ (s_y * tau_jl[:, l])
            for c in cc_chs:
                F, Bl = F_cc[c]
                t_full[c] += wl * F[l] * Bl[l] * vl
                t_self[c] += wl * F[l] * Bl[l] * (s_y * tau_jl[:, l])
    print("  -- Full N x N cross-cluster ringing check (100 km/s along +Y, l<=700) --")
    for c in cc_chs:
        bf = A_pk @ t_full[c]
        bs = A_pk @ t_self[c]
        rel_diff = abs(bf[2] - bs[2]) / max(abs(bs[2]), 1e-6)
        assert rel_diff < 0.03, f"Cross-cluster mismatch on {c}"
        print(f"    {c:13s}: self-only d_y={bs[2]:+.5f}, full N x N d_y={bf[2]:+.5f} (rel diff={100*rel_diff:.2f}%)")

    max_beam_diff = 0.0
    for cname, fwhm_p13 in [("Pl_PR1_100", 9.88), ("Pl_PR1_143", 7.18), ("Pl_PR1_217", 4.87), ("Pl_PR1_353", 4.65)]:
        Bl_0, Nl_0, _ = channels[cname]
        Bl_1 = gauss_beam(ell_b, fwhm_p13)
        Cs0 = Cl_obs_2000 * Bl_0**2 + Nl_0
        Cs1 = Cl_obs_2000 * Bl_1**2 + Nl_0
        F0 = np.zeros(lmax_b + 1); F0[4:] = (Cs0[4:] - Cl_th_2000[4:] * Bl_0[4:]**2) / Cs0[4:]
        F1 = np.zeros(lmax_b + 1); F1[4:] = (Cs1[4:] - Cl_th_2000[4:] * Bl_1[4:]**2) / Cs1[4:]
        c0 = float(T0_100 * np.sum(fac_b[4:] * F0[4:] * Bl_0[4:] * tl_k05[4:] * W25_b[4:]))
        c1 = float(T0_100 * np.sum(fac_b[4:] * F1[4:] * Bl_1[4:] * tl_k05[4:] * W25_b[4:]))
        assert c1 < 0.0
        max_beam_diff = max(max_beam_diff, abs(c1 - c0))
    print(f"  -- Planck XIII Table 1 FWHM sensitivity (100-353 GHz, 25'): max |dC1,100| = {max_beam_diff:.5f} uK/(100 km/s)")

    ch8 = [
        ("WMAP_Q1",   beams_w["Q1"],           (1000.0 * uK_am) ** 2),
        ("WMAP_V1",   beams_w["V1"],           (850.0  * uK_am) ** 2),
        ("WMAP_W1",   beams_w["W1"],           (750.0  * uK_am) ** 2),
        ("Pl_70GHz",  gauss_beam(ell_b, 13.3), (280.0  * uK_am) ** 2),
        ("Pl_100GHz", gauss_beam(ell_b, 9.66), (110.0  * uK_am) ** 2),
        ("Pl_143GHz", gauss_beam(ell_b, 7.27), (48.0   * uK_am) ** 2),
        ("Pl_217GHz", gauss_beam(ell_b, 5.01), (70.0   * uK_am) ** 2),
        ("Pl_SMICA",  gauss_beam(ell_b, 5.00), (35.0   * uK_am) ** 2),
    ]
    F8 = []
    for _, Bl, Nl in ch8:
        Cs = Cl_obs_2000 * Bl**2 + Nl
        F = np.zeros(lmax_b + 1)
        F[4:] = (Cs[4:] - Cl_th_2000[4:] * Bl[4:] ** 2) / Cs[4:]
        F8.append(F)
    cov8 = np.zeros((8, 8))
    for i in range(8):
        Bi, Ni = ch8[i][1], ch8[i][2]
        for j in range(8):
            Bj, Nj = ch8[j][1], ch8[j][2]
            cc = Cl_obs_2000 * Bi * Bj + (Ni if i == j else 0.0)
            cov8[i, j] = np.sum(fac_b[4:] * F8[i][4:] * F8[j][4:] * cc[4:] * W25_b[4:] ** 2)
    std8 = np.sqrt(np.diag(cov8))
    corr8 = cov8 / np.outer(std8, std8)
    sub70 = corr8[3:, 3:]
    off70 = sub70[~np.eye(5, dtype=bool)]
    print("  -- Cross-channel primary-CMB residual correlation at 25' (realized P18) --")
    print("    RMS (uK): " + ", ".join(f"{ch8[i][0]}={std8[i]:.2f}" for i in range(8)))
    print(f"    Pl_70..SMICA pairwise r = {np.min(off70):.4f} .. {np.max(off70):.4f}, Pl_100..SMICA min r = {np.min(corr8[4:, 4:]):.4f}")
    print(f"    WMAP_W1 vs Pl_70..SMICA r   = {corr8[2, 3]:.4f} .. {corr8[2, 7]:.4f}")
    assert np.min(corr8[3:, 3:]) > 0.990
    assert np.min(corr8[2, 3:]) > 0.825

    # ==========================================================================
    # MODULE 5: End-to-End Real-Space Cut-Sky 6-Step Map SHT Pipeline
    # ==========================================================================
    print("\n[MODULE 5] End-to-End Cut-Sky 6-Step Map SHT Pipeline Verification")
    lmax_s5 = 320
    sht320 = ExactSHT(lmax_s5)
    rng5 = np.random.default_rng(2026)
    n_modes_s5 = (lmax_s5 + 1) * (lmax_s5 + 2) // 2
    t_alm = np.zeros(n_modes_s5, dtype=np.complex128)
    for l in range(lmax_s5 + 1):
        i0 = l * (l + 1) // 2
        t_alm[i0] = rng5.standard_normal()
        if l > 0:
            t_alm[i0 + 1:i0 + l + 1] = (rng5.standard_normal(l) + 1j * rng5.standard_normal(l)) / np.sqrt(2.0)
    err_rt = float(np.max(np.abs(sht320.map_to_alm(sht320.alm_to_map(t_alm)) - t_alm)))
    print(f"  ExactSHT(lmax={lmax_s5}) round-trip max abs error: {err_rt:.3e}")
    assert err_rt < 1e-10

    bmin_s5 = 15.0
    s0_s5 = np.sin(np.deg2rad(bmin_s5))
    mask_s5 = (np.abs(sht320.mu) >= s0_s5).astype(np.float64)
    f_sky_s5 = 1.0 - s0_s5
    W_out_s5 = (sht320.w_th[:, None] * sht320.dphi) * mask_s5[:, None] * np.ones((1, sht320.n_phi))
    W25_s5 = disc_window_Wl(lmax_s5, 25.0)
    ell_s5 = np.arange(lmax_s5 + 1, dtype=np.float64)
    fac_s5 = (2.0 * ell_s5 + 1.0) / (4.0 * np.pi)
    T0_1000 = 10.0 * T0_100
    n_skies_5a = 20

    u_pk_s5, _, vecs_pk_s5 = compute_u_lm_catalog([r["l"] for r in rass_Lx2_z16], [r["b"] for r in rass_Lx2_z16], lmax_s5)
    phi_pk_s5 = np.deg2rad([r["l"] for r in rass_Lx2_z16])
    b_pk_s5 = np.deg2rad([r["b"] for r in rass_Lx2_z16])
    x_pk_s5, st_pk_s5 = np.sin(b_pk_s5), np.cos(b_pk_s5)
    s_y_1000 = T0_1000 * vecs_pk_s5[:, 1]
    alm_ksz_unb = np.zeros(n_modes_s5, dtype=np.complex128)
    p_mm_k = np.full(len(phi_pk_s5), 1.0 / np.sqrt(4.0 * np.pi), dtype=np.float64)
    for m in range(0, lmax_s5 + 1):
        if m > 0:
            p_mm_k = -np.sqrt((2.0 * m + 1.0) / (2.0 * m)) * st_pk_s5 * p_mm_k
        em_k = np.exp(-1j * m * phi_pk_s5)
        p2_k = p_mm_k
        alm_ksz_unb[m * (m + 1) // 2 + m] = np.sum(s_y_1000 * tau_jl[:, m] * p2_k * em_k)
        if m < lmax_s5:
            p1_k = np.sqrt(2.0 * m + 3.0) * x_pk_s5 * p2_k
            alm_ksz_unb[(m + 1) * (m + 2) // 2 + m] = np.sum(s_y_1000 * tau_jl[:, m + 1] * p1_k * em_k)
            for l in range(m + 2, lmax_s5 + 1):
                c = np.sqrt((4.0 * l * l - 1.0) / (l * l - m * m))
                d = np.sqrt(((2.0 * l + 1.0) * ((l - 1.0) ** 2 - m * m)) / ((2.0 * l - 3.0) * (l * l - m * m)))
                pc_k = c * x_pk_s5 * p1_k - d * p2_k
                alm_ksz_unb[l * (l + 1) // 2 + m] = np.sum(s_y_1000 * tau_jl[:, l] * pc_k * em_k)
                p2_k, p1_k = p1_k, pc_k

    def eval_dip_s5(alm, u_cat):
        beta = np.zeros(4)
        for l in range(lmax_s5 + 1):
            i0 = l * (l + 1) // 2
            beta += W25_s5[l] * (alm[i0] * u_cat[i0]).real
            if l > 0:
                beta += 2.0 * W25_s5[l] * np.sum(alm[i0 + 1:i0 + l + 1, None] * u_cat[i0 + 1:i0 + l + 1], axis=0).real
        return beta[1:]

    for cname in ["WMAP9_W1", "Pl_PR1_143", "Pl_PR1_100"]:
        Bl = channels[cname][0][:lmax_s5 + 1]
        Nl = channels[cname][1]
        C_tot = Cl_th_2000[:lmax_s5 + 1] * Bl**2 + Nl
        alm_ksz_ch = np.zeros_like(alm_ksz_unb)
        for l in range(lmax_s5 + 1):
            i0 = l * (l + 1) // 2
            alm_ksz_ch[i0:i0 + l + 1] = Bl[l] * alm_ksz_unb[i0:i0 + l + 1]
        m_ksz_ch = sht320.alm_to_map(alm_ksz_ch)
        m_ksz_cln, _ = remove_mdq_masked(m_ksz_ch, sht320, bmin_s5, max_deg=2)
        alm_ksz_m = sht320.map_to_alm(m_ksz_cln * mask_s5[:, None])

        sig_outs, ksz_1d, ksz_map_lin, ksz_map_nl = [], [], [], []
        for _ in range(n_skies_5a):
            alm_raw = np.zeros(n_modes_s5, dtype=np.complex128)
            for l in range(2, lmax_s5 + 1):
                i0 = l * (l + 1) // 2
                sd = np.sqrt(C_tot[l])
                alm_raw[i0] = rng5.standard_normal() * sd
                alm_raw[i0 + 1:i0 + l + 1] = (rng5.standard_normal(l) + 1j * rng5.standard_normal(l)) * (sd / np.sqrt(2.0))
            m_cmb = sht320.alm_to_map(alm_raw)
            m_cln, _ = remove_mdq_masked(m_cmb, sht320, bmin_s5, max_deg=2)
            alm_m = sht320.map_to_alm(m_cln * mask_s5[:, None])
            Cl_sky_m = sht320.alm_power(alm_m) / f_sky_s5
            F_l = np.zeros(lmax_s5 + 1)
            F_l[4:] = (Cl_sky_m[4:] - Cl_th_2000[4:lmax_s5 + 1] * Bl[4:] ** 2) / Cl_sky_m[4:]

            alm_tot_m = alm_m + alm_ksz_m
            Cl_sky_tot = sht320.alm_power(alm_tot_m) / f_sky_s5
            F_l_tot = np.zeros(lmax_s5 + 1)
            F_l_tot[4:] = (Cl_sky_tot[4:] - Cl_th_2000[4:lmax_s5 + 1] * Bl[4:] ** 2) / Cl_sky_tot[4:]

            alm_fil = np.zeros_like(alm_m)
            alm_ksz_f = np.zeros_like(alm_ksz_m)
            alm_tot_f = np.zeros_like(alm_tot_m)
            for l in range(4, lmax_s5 + 1):
                i0 = l * (l + 1) // 2
                alm_fil[i0:i0 + l + 1] = F_l[l] * alm_m[i0:i0 + l + 1]
                alm_ksz_f[i0:i0 + l + 1] = F_l[l] * alm_ksz_m[i0:i0 + l + 1]
                alm_tot_f[i0:i0 + l + 1] = F_l_tot[l] * alm_tot_m[i0:i0 + l + 1]

            m_fil5, _ = remove_mdq_masked(sht320.alm_to_map(alm_fil), sht320, bmin_s5, max_deg=1)
            m_ksz5, _ = remove_mdq_masked(sht320.alm_to_map(alm_ksz_f), sht320, bmin_s5, max_deg=1)
            m_tot5, _ = remove_mdq_masked(sht320.alm_to_map(alm_tot_f), sht320, bmin_s5, max_deg=1)

            sig_outs.append(float(np.sqrt(np.sum(W_out_s5 * m_fil5**2) / np.sum(W_out_s5))))
            ksz_1d.append(float(T0_1000 * np.sum(fac_s5[4:] * F_l[4:] * Bl[4:] * tl_k05[4:lmax_s5 + 1] * W25_s5[4:])))
            d_cmb = eval_dip_s5(sht320.map_to_alm(m_fil5), u_pk_s5)
            d_lin = eval_dip_s5(sht320.map_to_alm(m_ksz5), u_pk_s5)
            d_tot = eval_dip_s5(sht320.map_to_alm(m_tot5), u_pk_s5)
            ksz_map_lin.append(float(d_lin[1]))
            ksz_map_nl.append(float((d_tot - d_cmb)[1]))
        nu_s5 = (2.0 * ell_s5 + 1.0) * f_sky_s5
        r_s5 = (Cl_th_2000[:lmax_s5 + 1] * Bl**2) / C_tot
        EF_s5 = np.zeros(lmax_s5 + 1); EF_s5[4:] = (1.0 - r_s5[4:]) - 2.0 * r_s5[4:] / (nu_s5[4:] - 2.0)
        FW_s5 = np.zeros(lmax_s5 + 1); FW_s5[4:] = 1.0 - r_s5[4:]
        ksz_th_lin = float(T0_1000 * np.sum(fac_s5[4:] * EF_s5[4:] * Bl[4:] * tl_k05[4:lmax_s5 + 1] * W25_s5[4:]))
        ksz_th_nl = float(T0_1000 * np.sum(fac_s5[4:] * FW_s5[4:] * Bl[4:] * tl_k05[4:lmax_s5 + 1] * W25_s5[4:]))
        print(f"  Cut-sky 6-step ({cname:10s}, l<=320, {n_skies_5a} skies): RMS_out={np.mean(sig_outs):.2f}+-{np.std(sig_outs):.2f} uK")
        print(f"    1000 km/s kSZ(25'): map_lin={np.mean(ksz_map_lin):+.4f}+-{np.std(ksz_map_lin):.4f} uK (1D_Fl={np.mean(ksz_1d):+.4f}, Th1={ksz_th_lin:+.4f}) | "
              f"map_NL(tot-cmb)={np.mean(ksz_map_nl):+.4f}+-{np.std(ksz_map_nl):.4f} uK (Th1b={ksz_th_nl:+.4f}, shift={np.mean(ksz_map_nl)-np.mean(ksz_map_lin):+.4f})")
        if cname in ("Pl_PR1_100", "Pl_PR1_143"):
            assert np.mean(ksz_map_lin) < 0.0 and abs(np.mean(ksz_map_lin)) < 0.06
            assert np.mean(ksz_map_nl) > np.mean(ksz_map_lin) and abs(np.mean(ksz_map_nl)) < 0.05

    # 5b. Cut-sky 6-step map-level per-sky KAB MC (lmax=120, 60 skies): unweighted & pixel-union weighted
    lmax_m5 = 120
    mask_120 = (np.abs(sht120.mu) >= s0_s5).astype(np.float64)
    W_out_120 = (sht120.w_th[:, None] * sht120.dphi) * mask_120[:, None] * np.ones((1, sht120.n_phi))
    W25_120 = disc_window_Wl(lmax_m5, 25.0)
    ell_120 = np.arange(lmax_m5 + 1, dtype=np.float64)
    B_120 = gauss_beam(ell_120, 5.0)
    C_tot_120 = Cl_th_2000[:lmax_m5 + 1] * B_120**2 + (25.0 * uK_am) ** 2
    n_modes_120 = (lmax_m5 + 1) * (lmax_m5 + 2) // 2

    m5_cats = {
        "MCXC_1644_unwt":  u_cache["MCXC |b|>=15, M>=1e13 (Full)"][1][:n_modes_120],
        "MCXC_1644_pixwt": u_mcxc_wt[:n_modes_120],
        "MCXC_1321_pixwt": u_mcxc_1321_wt[:n_modes_120],
        "Rand_1644":       u_cache["Random N=1644 |b|>=15"][1][:n_modes_120],
        "Rand_1321":       u_cache["Random N=1321 |b|>=15"][1][:n_modes_120],
        "Top200_pixwt":    u_top200_wt[:n_modes_120],
        "Rand_200":        u_cache["Random N=200  |b|>=15"][1][:n_modes_120],
    }

    def eval_dip_alm(alm, u_cat):
        beta = np.zeros(4)
        for l in range(lmax_m5 + 1):
            i0 = l * (l + 1) // 2
            beta += W25_120[l] * (alm[i0] * u_cat[i0]).real
            if l > 0:
                beta += 2.0 * W25_120[l] * np.sum(alm[i0 + 1:i0 + l + 1, None] * u_cat[i0 + 1:i0 + l + 1], axis=0).real
        return beta[1:]

    rng5b = np.random.default_rng(2027)
    n_skies_5b = 60
    dm_5b = {k: np.zeros((n_skies_5b, 3)) for k in m5_cats}
    s25_5b = np.zeros(n_skies_5b)
    for k in range(n_skies_5b):
        alm_r = np.zeros(n_modes_120, dtype=np.complex128)
        for l in range(2, lmax_m5 + 1):
            i0 = l * (l + 1) // 2
            sd = np.sqrt(C_tot_120[l])
            alm_r[i0] = rng5b.standard_normal() * sd
            alm_r[i0 + 1:i0 + l + 1] = (rng5b.standard_normal(l) + 1j * rng5b.standard_normal(l)) * (sd / np.sqrt(2.0))
        m_c, _ = remove_mdq_masked(sht120.alm_to_map(alm_r), sht120, bmin_s5, max_deg=2)
        alm_m = sht120.map_to_alm(m_c * mask_120[:, None])
        Cl_sm = sht120.alm_power(alm_m) / f_sky_s5
        F_l = np.zeros(lmax_m5 + 1)
        F_l[4:] = (Cl_sm[4:] - Cl_th_2000[4:lmax_m5 + 1] * B_120[4:] ** 2) / Cl_sm[4:]
        alm_f = np.zeros_like(alm_m)
        for l in range(4, lmax_m5 + 1):
            i0 = l * (l + 1) // 2
            alm_f[i0:i0 + l + 1] = F_l[l] * alm_m[i0:i0 + l + 1]
        m_f5, _ = remove_mdq_masked(sht120.alm_to_map(alm_f), sht120, bmin_s5, max_deg=1)
        alm_f5 = sht120.map_to_alm(m_f5)
        alm_25 = np.zeros_like(alm_f5)
        for l in range(lmax_m5 + 1):
            i0 = l * (l + 1) // 2
            alm_25[i0:i0 + l + 1] = W25_120[l] * alm_f5[i0:i0 + l + 1]
        m_25 = sht120.alm_to_map(alm_25)
        s25_5b[k] = float(np.sqrt(np.sum(W_out_120 * m_25**2) / np.sum(W_out_120)))
        for k_c, u_c in m5_cats.items():
            dm_5b[k_c][k] = eval_dip_alm(alm_f5, u_c)

    print(f"  Cut-sky 6-step Map MC (l<=120, {n_skies_5b} skies, per-sky F_l): "
          f"sigma_25'_out mean={np.mean(s25_5b):.2f}, med={np.median(s25_5b):.2f}, RMS={np.sqrt(np.mean(s25_5b**2)):.2f} uK")
    for k_c, d_arr in dm_5b.items():
        amps = np.linalg.norm(d_arr, axis=1)
        cap = 6.0 if "200" not in k_c else 9.0
        print(f"    {k_c:16s}: RMS_all={np.sqrt(np.mean(amps**2)):.2f}, RMS(<={cap:.0f})={np.sqrt(np.mean(amps[amps<=cap]**2)):.2f}, "
              f"med={np.median(amps):.2f} uK | P(>=3.244)={100*np.mean(amps>=3.244):4.1f}%, P(>=4.0)={100*np.mean(amps>=4.0):4.1f}%, P(>=2.527)={100*np.mean(amps>=2.527):4.1f}%")
    rms_m5_mcxc = float(np.sqrt(np.mean(np.sum(dm_5b["MCXC_1644_unwt"] ** 2, axis=1))))
    rms_m5_rand = float(np.sqrt(np.mean(np.sum(dm_5b["Rand_1644"] ** 2, axis=1))))
    y_rat_m5 = float(np.std(dm_5b["MCXC_1644_unwt"][:, 1]) / np.std(dm_5b["Rand_1644"][:, 1]))
    print(f"    Unweighted MCXC/Random inflation={rms_m5_mcxc/rms_m5_rand:.3f}x (Y={y_rat_m5:.3f}x); "
          f"Pixel-union MCXC-1321/Rand-1321={np.sqrt(np.mean(np.sum(dm_5b['MCXC_1321_pixwt']**2,axis=1)))/np.sqrt(np.mean(np.sum(dm_5b['Rand_1321']**2,axis=1))):.3f}x")
    assert rms_m5_mcxc / rms_m5_rand > 2.2

    # ==========================================================================
    # MODULE 6: Comprehensive KAEEK Table 1 Audit & Linear LCDM Synthesis
    # ==========================================================================
    print("\n[MODULE 6] Comprehensive KAEEK (0910.4958) Table 1 Audit & Linear LCDM Synthesis")
    kaeek_bins = [
        ("z<=0.12, Lx 0.2-0.5", 0.12, 0.2e44, 0.5e44, 142, 2.8, np.array([-4.2, -0.7,  0.5]), np.array([2.7, 2.3, 2.3])),
        ("z<=0.12, Lx 0.5-1",   0.12, 0.5e44, 1.0e44, 194, 3.5, np.array([-2.7, -2.3,  1.4]), np.array([2.3, 2.0, 2.0])),
        ("z<=0.12, Lx >1",      0.12, 1.0e44, 1e99,   180, 5.4, np.array([ 4.9, -4.5,  1.5]), np.array([2.4, 2.1, 2.0])),
        ("z<=0.16, Lx 0.5-1",   0.16, 0.5e44, 1.0e44, 226, 3.5, np.array([-1.5, -0.6,  2.1]), np.array([2.2, 1.9, 1.8])),
        ("z<=0.16, Lx 1-2",     0.16, 1.0e44, 2.0e44, 191, 4.4, np.array([ 1.9, -2.8, -0.5]), np.array([2.3, 2.0, 2.0])),
        ("z<=0.16, Lx >2",      0.16, 2.0e44, 1e99,   130, 6.8, np.array([ 4.2, -8.0,  4.9]), np.array([2.8, 2.4, 2.4])),
        ("z<=0.20, Lx 0.5-1",   0.20, 0.5e44, 1.0e44, 238, 3.5, np.array([-2.5, -1.3,  1.0]), np.array([2.1, 1.8, 1.8])),
        ("z<=0.20, Lx 1-2",     0.20, 1.0e44, 2.0e44, 248, 4.4, np.array([ 0.1, -1.8, -0.3]), np.array([2.0, 1.8, 1.7])),
        ("z<=0.20, Lx >2",      0.20, 2.0e44, 1e99,   208, 6.6, np.array([ 3.6, -5.8,  4.5]), np.array([2.2, 1.9, 1.9])),
        ("z<=0.25, Lx 0.5-1",   0.25, 0.5e44, 1.0e44, 240, 3.5, np.array([-2.3, -1.1,  0.9]), np.array([2.1, 1.8, 1.8])),
        ("z<=0.25, Lx 1-2",     0.25, 1.0e44, 2.0e44, 276, 4.4, np.array([-0.2, -1.4,  0.7]), np.array([2.0, 1.7, 1.6])),
        ("z<=0.25, Lx >2",      0.25, 2.0e44, 1e99,   322, 6.6, np.array([ 3.7, -4.1,  4.1]), np.array([1.8, 1.5, 1.5])),
    ]
    extra_cap = ("z<=0.25, Lx>=1 (cap)", 0.25, 1.0e44, 1e99, 598, 5.5, np.array([-0.3, -2.5, 2.4]), np.array([1.2, 1.1, 1.1]))

    def build_v_bin(rows):
        u, AAt, _ = compute_u_lm_catalog([r["l"] for r in rows], [r["b"] for r in rows], lmax_cov)
        v = np.zeros_like(u)
        for l in range(4, lmax_cov + 1):
            i0 = l * (l + 1) // 2
            v[i0:i0 + l + 1] = W25_c[l] * u[i0:i0 + l + 1] - w_s5[None, :] * u_sky_20[i0:i0 + l + 1]
        return v, AAt

    print("  -- 6a. All 12 KAEEK Table 1 bins + N=598 caption sample (Method 1 vs diag/full 3x3 clustering) --")
    bin_vs, bin_AAts = [], []
    for lbl, zm, l0_v, l1_v, N_k, _, av, sv in kaeek_bins + [extra_cap]:
        rows = [r for r in rass_all if r["z"] <= zm and l0_v <= r["lx"] < l1_v]
        v, AAt = build_v_bin(rows)
        if lbl != extra_cap[0]:
            bin_vs.append(v)
            bin_AAts.append(AAt)
        C_r = cross_cov_3x3(v, v, Cl_pl_real)
        C_e = cross_cov_3x3(v, v, Cl_pl_ens)
        Cd_r = var_ap_pl_real * AAt[1:, 1:]
        Cd_e = var_ap_pl_ens * AAt[1:, 1:]

        def sc_c2(Cf, Cd):
            dr = sv / np.sqrt(np.diag(Cd))
            Cs = (dr[:, None] * Cf) * dr[None, :]
            c_d = float(np.sum((av / (sv * np.sqrt(np.diag(Cf) / np.diag(Cd)))) ** 2))
            c_f = float(av @ np.linalg.inv(Cs) @ av)
            return c_d, c_f

        c_m1 = float(np.sum((av / sv) ** 2))
        c_dr, c_fr = sc_c2(C_r, Cd_r)
        c_de, c_fe = sc_c2(C_e, Cd_e)
        print(f"    {lbl:21s} (N={len(rows):3d}/{N_k:3d}): M1={c_m1:5.2f}(p={chi2.sf(c_m1,3):.4f}) | "
              f"real={c_dr:5.2f}/{c_fr:5.2f}(p={chi2.sf(c_fr,3):.4f}) | ens={c_de:5.2f}/{c_fe:5.2f}(p={chi2.sf(c_fe,3):.4f})")

    print("  -- 6b. Nested Lx>2 correlations & exact 3D disjoint shells beyond z=0.16 --")
    idx_z = [5, 8, 11]
    vy = [cross_cov_3x3(bin_vs[i], bin_vs[i], Cl_pl_ens)[1, 1] for i in idx_z]
    cz = np.array([[cross_cov_3x3(bin_vs[idx_z[i]], bin_vs[idx_z[j]], Cl_pl_ens)[1, 1] / np.sqrt(vy[i] * vy[j])
                    for j in range(3)] for i in range(3)])
    print(f"    Nested z<=(0.16, 0.20, 0.25) a_1y correlations: r(16,20)={cz[0,1]:.4f}, r(20,25)={cz[1,2]:.4f}, r(16,25)={cz[0,2]:.4f}")

    k1, s1, N1 = kaeek_bins[5][6], kaeek_bins[5][7], kaeek_bins[5][4]
    k2, s2, N2 = kaeek_bins[8][6], kaeek_bins[8][7], kaeek_bins[8][4]
    k3, s3, N3 = kaeek_bins[11][6], kaeek_bins[11][7], kaeek_bins[11][4]
    Cm = np.mean([s1**2 * N1, s2**2 * N2, s3**2 * N3], axis=0)
    sh2 = (N2 * k2 - N1 * k1) / (N2 - N1); sig_sh2 = np.sqrt(Cm / (N2 - N1))
    sh3 = (N3 * k3 - N2 * k2) / (N3 - N2); sig_sh3 = np.sqrt(Cm / (N3 - N2))
    sh23 = (N3 * k3 - N1 * k1) / (N3 - N1); sig_sh23 = np.sqrt(Cm / (N3 - N1))
    for lbl, vec, sig in [("0.16 < z <= 0.20 (N=78) ", sh2, sig_sh2),
                          ("0.20 < z <= 0.25 (N=114)", sh3, sig_sh3),
                          ("0.16 < z <= 0.25 (N=192)", sh23, sig_sh23)]:
        c2 = float(np.sum((vec / sig) ** 2))
        print(f"    {lbl}: d=({vec[0]:+.2f}+-{sig[0]:.2f}, {vec[1]:+.2f}+-{sig[1]:.2f}, {vec[2]:+.2f}+-{sig[2]:.2f}) uK | "
              f"|a_1y|/sig={abs(vec[1])/sig[1]:.2f} | 3D chi2_3={c2:.2f} (p={chi2.sf(c2,3):.4f})")
        assert chi2.sf(c2, 3) > 0.10

    print("  -- 6c. Exact 36x36 Joint Covariance, Look-Elsewhere Global p-value (200k MC), & Joint 12-dof Disjoint Lx Tests --")
    for mode_lbl, Cl_u, var_u in [("Planck KAB realized P18", Cl_pl_real, var_ap_pl_real),
                                  ("Planck KAB ensemble", Cl_pl_ens, var_ap_pl_ens),
                                  ("WMAP5 W1 ensemble", Cl_w5_ens, var_ap_w5_ens)]:
        C36 = np.zeros((36, 36))
        d_sc = np.zeros(36)
        for i in range(12):
            Cd_i = var_u * bin_AAts[i][1:, 1:]
            d_sc[3 * i:3 * i + 3] = kaeek_bins[i][7] / np.sqrt(np.diag(Cd_i))
            for j in range(i, 12):
                Cij = cross_cov_3x3(bin_vs[i], bin_vs[j], Cl_u)
                C36[3 * i:3 * i + 3, 3 * j:3 * j + 3] = Cij
                if i != j:
                    C36[3 * j:3 * j + 3, 3 * i:3 * i + 3] = Cij.T
        C36_sc = (d_sc[:, None] * C36) * d_sc[None, :]

        C_inv_b, obs_f = [], []
        for i in range(12):
            Ci = C36_sc[3 * i:3 * i + 3, 3 * i:3 * i + 3]
            C_inv_b.append(np.linalg.inv(Ci))
            obs_f.append(float(kaeek_bins[i][6] @ C_inv_b[-1] @ kaeek_bins[i][6]))
        max_obs_f = max(obs_f)

        eigvals, eigvecs = np.linalg.eigh(C36_sc)
        L36 = eigvecs * np.sqrt(np.maximum(eigvals, 0.0))[None, :]
        rng_le = np.random.default_rng(12345)
        Z = rng_le.standard_normal((200_000, 36)) @ L36.T
        max_cf = np.zeros(200_000)
        for i in range(12):
            zi = Z[:, 3 * i:3 * i + 3]
            max_cf = np.maximum(max_cf, np.einsum("ij,jk,ik->i", zi, C_inv_b[i], zi))
        p_glob = float(np.mean(max_cf >= max_obs_f))

        def j_chi2(idxs):
            sl = np.concatenate([np.arange(3 * i, 3 * i + 3) for i in idxs])
            aj = np.concatenate([kaeek_bins[i][6] for i in idxs])
            Cj = C36_sc[np.ix_(sl, sl)]
            v_c = float(aj @ np.linalg.inv(Cj) @ aj)
            return v_c, float(chi2.sf(v_c, 3 * len(idxs)))

        j16_3 = j_chi2([3, 4, 5])
        j16_4 = j_chi2([0, 3, 4, 5])
        j20_4 = j_chi2([0, 6, 7, 8])
        j25_4 = j_chi2([0, 9, 10, 11])
        print(f"    [{mode_lbl:23s}] peak max chi2_3={max_obs_f:.2f} (p_loc={chi2.sf(max_obs_f,3):.4f}, p_glob12={p_glob:.4f})")
        print(f"      Joint disjoint Lx: z<=0.16(9dof)={j16_3[0]:.2f}(p={j16_3[1]:.4f}), z<=0.16(12dof)={j16_4[0]:.2f}(p={j16_4[1]:.4f}), "
              f"z<=0.20(12dof)={j20_4[0]:.2f}(p={j20_4[1]:.4f}), z<=0.25(12dof)={j25_4[0]:.2f}(p={j25_4[1]:.4f})")

        if mode_lbl in ("Planck KAB realized P18", "Planck KAB ensemble"):
            idxs16 = [0, 3, 4, 5]
            sl_y = [3 * i + 1 for i in idxs16]
            Cy4 = C36_sc[np.ix_(sl_y, sl_y)]
            sy4 = np.sqrt(np.diag(Cy4))
            ry4 = Cy4 / np.outer(sy4, sy4)
            print(f"      Disjoint 4-Lx a_1y corr (z<=0.16): r(0.2-0.5, 0.5-1)={ry4[0,1]:+.3f}, r(0.2-0.5, 1-2)={ry4[0,2]:+.3f}, "
                  f"r(0.5-1, 1-2)={ry4[1,2]:+.3f}, r(Lx>2, lower)=({ry4[3,0]:+.3f},{ry4[3,1]:+.3f},{ry4[3,2]:+.3f})")
            for zlbl, idxs in [("z<=0.16", [0, 3, 4, 5]), ("z<=0.20", [0, 6, 7, 8]), ("z<=0.25", [0, 9, 10, 11])]:
                sl = np.concatenate([np.arange(3 * i, 3 * i + 3) for i in idxs])
                a12 = np.concatenate([kaeek_bins[i][6] for i in idxs])
                s12 = np.concatenate([kaeek_bins[i][7] for i in idxs])
                H = np.zeros((12, 3))
                for k_i, bi in enumerate(idxs):
                    H[3 * k_i:3 * k_i + 3, :] = kaeek_bins[bi][5] * np.eye(3)
                Cm1_inv = np.diag(1.0 / (s12**2))
                cov_m1 = np.linalg.inv(H.T @ Cm1_inv @ H)
                th_m1 = cov_m1 @ H.T @ Cm1_inv @ a12
                c2_m1 = float(th_m1 @ np.linalg.inv(cov_m1) @ th_m1)
                C12_sc = C36_sc[np.ix_(sl, sl)]
                W_est = cov_m1 @ H.T @ Cm1_inv
                cov_true = W_est @ C12_sc @ W_est.T
                c2_est = float(th_m1 @ np.linalg.inv(cov_true) @ th_m1)
                print(f"      KAEEK Table 1 combined-Lx regression ({zlbl}): M1 chi2_3={c2_m1:.2f}(p={chi2.sf(c2_m1,3):.4f}) -> "
                      f"true corr-cov chi2_3={c2_est:.2f}(p={chi2.sf(c2_est,3):.4f})")

    print("  -- 6e. Per-cluster KAB-filtered tSZ monopole & dipole leakage at 25' (rass_Lx2_z16, N=110) --")
    Y_jl = np.zeros((N_pk, lmax_b + 1))
    for l in range(lmax_b + 1):
        Y_jl[:, l] = Y500_pk * np.interp((l + 0.5) * th500_pk, ug_iso, Hg_iso, right=0.0)
    W10_b = disc_window_Wl(lmax_b, 10.0)
    for cname in ["WMAP5_W1", "WMAP9_W1", "Pl_PR1_100", "Pl_PR1_143"]:
        Bl, Nl, gnu = channels[cname]
        Cs = Cl_obs_2000 * Bl**2 + Nl
        Fr = np.zeros(lmax_b + 1); Fr[4:] = (Cs[4:] - Cl_th_2000[4:] * Bl[4:] ** 2) / Cs[4:]
        t25 = T0_uK * gnu * (Y_jl[:, 4:] @ (fac_b[4:] * Fr[4:] * Bl[4:] * W25_b[4:]))
        t10 = T0_uK * gnu * (Y_jl @ (fac_b * Bl * W10_b))
        b25 = A_pk @ t25
        b10 = A_pk @ t10
        d_amp = float(np.linalg.norm(b25[1:]))
        assert d_amp < 0.5
        print(f"    {cname:10s}: unf10' a0={b10[0]:+6.2f} uK | fil25' a0={b25[0]:+6.3f} uK, "
              f"d_tSZ=({b25[1]:+.2f},{b25[2]:+.2f},{b25[3]:+.2f}) uK (|d|={d_amp:.2f} uK)")

    f0, v_lcdm = lcdm_vrms_tophat([100, 174, 200, 258, 300, 349, 500, 703, 997, 1400])
    print(f"  -- 6f. Planck 2018 linear LCDM growth rate f(z=0) = {f0:.5f} --")
    for R, (vr, v1, v95) in v_lcdm.items():
        print(f"    R_TH={R:4d} h^-1 Mpc: V_rms(3D)={vr:5.1f} km/s, V_1D={v1:5.1f} km/s, 95% CL={v95:5.1f} km/s")
    assert 0.52 < f0 < 0.535
    assert 130.0 < v_lcdm[200][0] < 138.0
    assert 82.0 < v_lcdm[349][0] < 89.0

    print("\n" + "=" * 94)
    print(f"ALL 6 VERIFICATION MODULES & ASSERTIONS PASSED in {time.time() - t_start:.2f}s!")
    print("=" * 94)


if __name__ == "__main__":
    main()
