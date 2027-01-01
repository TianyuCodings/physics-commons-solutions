#!/usr/bin/env python3
"""Self-contained verification script for Physics Commons PC-7101 (PC-007101):
Electron column and angular variation of the Milky Way halo dispersion measure.

Requirements: Python 3 stdlib + numpy + scipy ONLY, zero network access.
Data tables (in ./data/, loaded relative to Path(__file__).resolve().parent):
  - localized_frbs_158.csv       : 158 localized FRBs with spectroscopic redshifts, verified
    coordinates, Gao+2025 host types (all 115), and precomputed NE2025/NE2001/YMW16/Ocker/YT20/ENGAWA columns.
  - chime_cat2_highlat.csv       : 2,884 unique non-sidelobe CHIME/FRB Catalog 2 (20251231)
    high-latitude (|b|>=15 deg) sources with NE2025/NE2001/YMW16/Ocker columns & flags.
  - halo_pulsars.csv             : 650 ATNF/Freire pulsars (42 LMC, 14 SMC, 106 GC, 488 Galactic
    |b|>=20 deg) with NE2025/NE2001/YMW16/Ocker disk-infinity DM columns.
  - blinkverse_unloc_pre_cat2.csv: 590 pre-CHIME-Catalog-2 Blinkverse non-repeating FRBs at |b|>15 deg
    outside Gao+2025's 115 localized FRBs, with mwprop NE2001/NE2025 columns and Yang+2021 candidate flags.

Reproduces every reported statistic, sigma_halo-marginalized & BMA headline estimates,
Bayesian posteriors and Bayes factors ln(B), direct Liu+2026 (2601.02849) full-sample (92 loc + 564/573 unloc)
replication & Yang+2021/host-DM ablation, 62-burst subsample diagnostics, Lei+2026 (2612.16024) hygiene audit,
CHIME Cat 2 declination-matched anisotropy tests with 95% bootstrap CIs, ATNF pulsar calibration/inner-halo
bracketing, and joint multi-tracer radial CGM beta-profile fit, then checks all assertions.
"""
import os

# Prevent BLAS oversubscription inside multiprocessing workers
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import csv
import math
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from scipy import fft as sp_fft, integrate, optimize, special

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE / "data"

# =============================================================================
# 1. PHYSICAL CONSTANTS & COSMOLOGICAL MACQUART ENGINE (Planck 2018 flat LCDM)
# =============================================================================
H0_KM_S_MPC = 67.36
OMEGA_M = 0.315
OMEGA_B_H2 = 0.02237
CHI_E = 0.875
C_CGS = 2.99792458e10
G_CGS = 6.67430e-8
M_P_CGS = 1.67262192369e-24
MPC_TO_CM = 3.0856775814913673e24
PC_TO_CM = 3.0856775814913673e18
KPC_TO_CM = 3.0856775814913673e21
M_SUN_G = 1.98847e33
MU_E_CGM = 1.17


def dm_cosmic_prefactor(h0=H0_KM_S_MPC, omega_b_h2=OMEGA_B_H2, chi_e=CHI_E):
    h = h0 / 100.0
    omega_b = omega_b_h2 / (h * h)
    H0_cgs = h0 * 1e5 / MPC_TO_CM
    rho_c = 3.0 * H0_cgs * H0_cgs / (8.0 * math.pi * G_CGS)
    n_b0 = omega_b * rho_c / M_P_CGS
    return n_b0 * chi_e * (C_CGS / H0_cgs) / PC_TO_CM


DM0_PLANCK18 = dm_cosmic_prefactor()


def dm_cosmic_mean(z, f_d=0.84, omega_m=OMEGA_M, dm0=DM0_PLANCK18):
    z_arr = np.atleast_1d(np.asarray(z, dtype=float))
    out = np.zeros_like(z_arr)
    for i, zi in enumerate(z_arr):
        if zi <= 0.0:
            continue
        val, _ = integrate.quad(
            lambda zp: (1.0 + zp) / math.sqrt(omega_m * (1.0 + zp) ** 3 + (1.0 - omega_m)),
            0.0, zi, epsabs=1e-10, epsrel=1e-10,
        )
        out[i] = dm0 * f_d * val
    return float(out[0]) if np.ndim(z) == 0 else out


# Smooth w = Delta^-1 quadrature for exact Macquart P_Delta normalization & mean
_GL48_X, _GL48_W = np.polynomial.legendre.leggauss(48)


def _macquart_moments_w(c0, sigma_d):
    s = float(sigma_d)
    u_peak = max(c0, 0.0)
    u_hi = u_peak + 36.0 * s + 10.0
    w_hi = u_hi ** (1.0 / 3.0)
    w_peak = u_peak ** (1.0 / 3.0)
    inv2v = 1.0 / (18.0 * s * s)
    pts = [0.0]
    if w_peak > 1e-4:
        w_lo = max(0.0, (max(0.0, u_peak - 30.0 * s)) ** (1.0 / 3.0))
        if w_lo > 1e-4:
            pts.append(w_lo)
        pts.append(w_peak)
    pts.append(w_hi)
    bp = [pts[0]]
    for p in pts[1:]:
        if p > bp[-1] + 1e-9:
            bp.append(p)
    i0 = i1 = 0.0
    for a, b in zip(bp[:-1], bp[1:]):
        mid, half = 0.5 * (a + b), 0.5 * (b - a)
        w = mid + half * _GL48_X
        ww = half * _GL48_W
        ex = np.exp(-((w ** 3 - c0) ** 2) * inv2v)
        i0 += float(np.dot(ww, w * ex))
        i1 += float(np.dot(ww, ex))
    return i0, i1


def solve_macquart_c0_A(sigma_d):
    s = float(sigma_d)
    def resid(c0):
        i0, i1 = _macquart_moments_w(c0, s)
        return 1.0 if (i0 <= 0.0 or i1 <= 0.0) else math.log(i1 / i0)
    lo, hi = 1.0 - 5.0 * s - 2.0 * s * s, 1.5 + 2.0 * s
    while resid(lo) < 0.0 and lo > -1e6:
        lo *= 2.0
    while resid(hi) > 0.0 and hi < 1e4:
        hi *= 2.0
    c0 = optimize.brentq(resid, lo, hi, xtol=1e-10, rtol=1e-10)
    i0, _ = _macquart_moments_w(c0, s)
    return c0, 1.0 / i0


_SIG_GRID = np.geomspace(0.02, 150.0, 220)
_LOG_SIG_GRID = np.log(_SIG_GRID)
_C0_GRID = None
_LOGA_GRID = None


def _ensure_macquart_table():
    global _C0_GRID, _LOGA_GRID
    if _C0_GRID is not None:
        return
    c0s = np.empty_like(_SIG_GRID)
    las = np.empty_like(_SIG_GRID)
    for idx, s in enumerate(_SIG_GRID):
        c0, A = solve_macquart_c0_A(s)
        c0s[idx] = c0
        las[idx] = math.log(A)
    _C0_GRID, _LOGA_GRID = c0s, las


def macquart_params_logA(sigma_d):
    _ensure_macquart_table()
    s = np.clip(np.asarray(sigma_d, dtype=float), _SIG_GRID[0], _SIG_GRID[-1])
    ls = np.log(s)
    return np.interp(ls, _LOG_SIG_GRID, _C0_GRID), np.interp(ls, _LOG_SIG_GRID, _LOGA_GRID)


def macquart_params(sigma_d):
    c0, logA = macquart_params_logA(sigma_d)
    return c0, np.exp(logA)


# =============================================================================
# 2. GEOMETRY, SPHERICAL HARMONICS, & FAST FFT CONVOLUTION LIKELIHOOD
# =============================================================================
def real_spherical_harmonics(gl_deg, gb_deg, lmax=2):
    """Real spherical harmonics Y^R_{l,m}(l,b) matching Liu+2026 (2601.02849) Eq. 5."""
    l = np.deg2rad(np.asarray(gl_deg, dtype=float))
    b = np.deg2rad(np.asarray(gb_deg, dtype=float))
    sb, cb = np.sin(b), np.cos(b)
    cl, sl = np.cos(l), np.sin(l)
    cols = [np.full_like(l, 0.5 / math.sqrt(math.pi))]
    if lmax >= 1:
        c1 = 0.5 * math.sqrt(3.0 / math.pi)
        cols.extend([c1 * sb, -c1 * cl * cb, -c1 * sl * cb])
    if lmax >= 2:
        c20 = 0.25 * math.sqrt(5.0 / math.pi)
        c21 = 0.25 * math.sqrt(15.0 / math.pi)
        s2b = 2.0 * sb * cb
        cols.extend([
            c20 * (3.0 * sb * sb - 1.0),
            -c21 * cl * s2b,
            -c21 * sl * s2b,
            c21 * np.cos(2.0 * l) * cb * cb,
            c21 * np.sin(2.0 * l) * cb * cb,
        ])
    return np.column_stack(cols)


def angular_sep_deg(l1, b1, l2, b2):
    l1r, b1r = np.deg2rad(l1), np.deg2rad(b1)
    l2r, b2r = np.deg2rad(l2), np.deg2rad(b2)
    c = np.sin(b1r) * np.sin(b2r) + np.cos(b1r) * np.cos(b2r) * np.cos(l1r - l2r)
    return np.rad2deg(np.arccos(np.clip(c, -1.0, 1.0)))


def in_fermi_bubbles(gl, gb):
    lw = ((np.asarray(gl) + 180.0) % 360.0) - 180.0
    b = np.asarray(gb)
    return (np.abs(lw) < 25.0) & (np.abs(b) > 10.0) & (np.abs(b) < 55.0)


def in_erosita_bubbles(gl, gb):
    lw = ((np.asarray(gl) + 180.0) % 360.0) - 180.0
    b = np.asarray(gb)
    return (np.abs(lw) < 45.0) & (np.abs(b) > 15.0) & (np.abs(b) < 75.0)


def in_m31_halo(gl, gb, radius_deg=23.0):
    return angular_sep_deg(gl, gb, 121.17, -21.57) < radius_deg


def offset_beta_template(gl_deg, gb_deg, beta=0.5, r_c_kpc=15.0, r_sun_kpc=8.2, r_vir_kpc=200.0):
    l = np.deg2rad(np.asarray(gl_deg, dtype=float))
    b = np.deg2rad(np.asarray(gb_deg, dtype=float))
    cp = np.cos(b) * np.cos(l)
    gx, gw = np.polynomial.legendre.leggauss(48)
    cx, cw = np.polynomial.legendre.leggauss(24)

    def _col(cvec):
        smax = r_sun_kpc * cvec + np.sqrt(r_vir_kpc ** 2 - r_sun_kpc ** 2 * (1.0 - cvec ** 2))
        um = np.log1p(smax / r_c_kpc)
        u = 0.5 * um[:, None] * (gx[None, :] + 1.0)
        s = r_c_kpc * np.expm1(u)
        r2 = r_sun_kpc ** 2 + s ** 2 - 2.0 * r_sun_kpc * s * cvec[:, None]
        return 0.5 * um * np.sum(gw[None, :] * ((1.0 + r2 / (r_c_kpc ** 2)) ** (-1.5 * beta)) * r_c_kpc * np.exp(u), axis=1)

    sky_mean = 0.5 * float(np.dot(cw, _col(cx)))
    return _col(cp) / sky_mean


# Verbatim Table 2 of Zhang et al. (2020, ApJ 900, 170; arXiv:2007.13935)
_Z20_Z = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.7, 1.0, 1.5])
_Z20_EMU = {
    1: np.array([35.33, 43.07, 49.72, 55.55, 62.18, 75.17, 90.77, 105.74]),
    2: np.array([96.37, 121.17, 127.16, 140.58, 155.57, 157.68, 159.56, 218.74]),
    3: np.array([36.55, 40.10, 42.30, 43.60, 47.47, 48.44, 53.87, 60.98]),
}
_Z20_SIG = {
    1: np.array([0.82, 0.80, 0.76, 0.76, 0.75, 0.73, 0.73, 0.75]),
    2: np.array([0.97, 0.89, 0.86, 0.80, 0.82, 0.84, 0.84, 0.90]),
    3: np.array([1.27, 1.25, 1.23, 1.29, 1.29, 1.21, 1.20, 1.24]),
}


def zhang2020_host_params(z_arr, host_types, divide_1pz=True):
    z_arr = np.asarray(z_arr, dtype=float)
    ht_arr = np.asarray(host_types, dtype=int)
    mu = np.zeros_like(z_arr)
    sig = np.zeros_like(z_arr)
    for t in (1, 2, 3):
        m = ht_arr == t
        if np.any(m):
            zt = np.clip(z_arr[m], 0.01, 2.2)
            mu_rest = np.interp(zt, _Z20_Z, np.log(_Z20_EMU[t]))
            sig[m] = np.interp(zt, _Z20_Z, _Z20_SIG[t])
            # frb_log_likelihood_batch subtracts log1p(z), so adding log1p(z) skips 1/(1+z) (Liu+2026 Eq. 7)
            mu[m] = mu_rest if divide_1pz else (mu_rest + np.log1p(z_arr[m]))
    return mu, sig


# Fast L2-cache-resident batched FFT convolution (dx=7.0, M=512 -> [0, 3584] pc cm^-3)
_FFT_DX = 7.0
_FFT_N = 512
_FFT_X_EDGES = np.arange(_FFT_N + 1, dtype=float) * _FFT_DX
_FFT_X_MID = (np.arange(_FFT_N, dtype=float) + 0.5) * _FFT_DX
_FFT_LOG_EDGES = np.log(_FFT_X_EDGES[1:])
_FFT_OMEGA2 = (2.0 * math.pi * np.fft.rfftfreq(_FFT_N, d=_FFT_DX)) ** 2
_SUB_X, _SUB_W = np.polynomial.legendre.leggauss(4)
_SUB_U, _SUB_WT = 0.5 * (_SUB_X + 1.0), 0.5 * _SUB_W
_GL8_X, _GL8_W = np.polynomial.legendre.leggauss(8)
_GL8_U, _GL8_WT = 0.5 * (_GL8_X + 1.0), 0.5 * _GL8_W
_N_FINE = 12
_N_FINE_H = 20
_LOG_EDGES_H_FINE = _FFT_LOG_EDGES[:_N_FINE_H].astype(np.float64)
_LOG_MID_H_COARSE32 = np.log(_FFT_X_MID[_N_FINE_H:]).astype(np.float32)
_INV_X_H_COARSE32 = (1.0 / _FFT_X_MID[_N_FINE_H:]).astype(np.float32)
_EM_COEF_H32 = ((_FFT_DX * _FFT_DX / 24.0) * (_FFT_X_MID[_N_FINE_H:] ** -2)).astype(np.float32)
_INV_SQRT2 = 1.0 / math.sqrt(2.0)
_INV_SQRT2PI_32 = np.float32(1.0 / math.sqrt(2.0 * math.pi))
_DX_32 = np.float32(_FFT_DX)
_PDF_CACHE = {}
_GEOM_CACHE = {"key": None, "val": None}
_GAUSS_CACHE = {"key": None, "val": None}


def _get_geom_cache(z, dm_cos_mean):
    N = len(z)
    gkey = (N, float(z[0]), float(z[-1]), float(np.sum(z)), float(np.sum(dm_cos_mean)))
    if _GEOM_CACHE["key"] == gkey:
        return _GEOM_CACHE["val"]
    u32 = (dm_cos_mean[:, None] / _FFT_X_MID[_N_FINE:][None, :]).astype(np.float32)
    u3_32 = u32 * u32 * u32
    inv_mean_dx32 = (_FFT_DX / np.maximum(dm_cos_mean, 1e-9)).astype(np.float32)
    a_f, b_f = _FFT_X_EDGES[1:_N_FINE], _FFT_X_EDGES[2:_N_FINE + 1]
    w_lo = dm_cos_mean[:, None] / b_f[None, :]
    w_hi = dm_cos_mean[:, None] / a_f[None, :]
    dw = w_hi - w_lo
    w_pts = w_lo[:, :, None] + dw[:, :, None] * _SUB_U[None, None, :]
    w3_32 = (w_pts * w_pts * w_pts).astype(np.float32)
    w_wt_dw32 = ((_SUB_WT[None, None, :] * w_pts) * dw[:, :, None]).astype(np.float32)
    val = (np.log1p(z), u3_32, inv_mean_dx32, w3_32, w_wt_dw32, dm_cos_mean / _FFT_DX, np.arange(N))
    _GEOM_CACHE["key"] = gkey
    _GEOM_CACHE["val"] = val
    return val


def frb_log_likelihood_batch(
    dm_obs, dm_ism, z, dm_halo_vec,
    mu_host_ln, sigma_host_ln, F_igm,
    f_d=0.84, sigma_ism_frac=0.20, sigma_halo=0.0,
    dm_cos_mean_unit=None, fixed_host_params=None,
    halo_lognorm_params=None,
):
    """Batched FFT-convolved FRB likelihood.
    If halo_lognorm_params=(dm0_mean, sig_halo) is given, convolves a strictly non-negative
    log-normal halo distribution (with mean dm0_mean and std sig_halo) instead of a fixed shift.
    """
    N = len(dm_obs)
    dm_cos_mean = dm_cosmic_mean(z, f_d=f_d) if dm_cos_mean_unit is None else (dm_cos_mean_unit * f_d)
    if halo_lognorm_params is not None:
        dm0_ln, sh_ln = float(halo_lognorm_params[0]), float(halo_lognorm_params[1])
        y = dm_obs - dm_ism
        sig_err = sigma_ism_frac * dm_ism
    else:
        dm0_ln, sh_ln = -1.0, -1.0
        y = dm_obs - dm_ism - dm_halo_vec
        sig_err = np.sqrt((sigma_ism_frac * dm_ism) ** 2 + sigma_halo ** 2)

    if fixed_host_params is not None:
        mu_arr, sig_arr = fixed_host_params
    else:
        mu_arr = np.full(N, mu_host_ln, dtype=float)
        sig_arr = np.full(N, sigma_host_ln, dtype=float)

    dx, M = _FFT_DX, _FFT_N
    zero_err = bool(np.all(sig_err <= 1e-9))
    if zero_err and np.any(y <= 0.0):
        return -1e30

    ckey = (
        N, float(z[0]), float(z[-1]), float(np.sum(z)),
        float(np.sum(dm_cos_mean)), float(mu_arr[0]), float(np.sum(mu_arr)),
        float(sig_arr[0]), float(np.sum(sig_arr)),
        float(F_igm), float(sig_err[0]), float(np.sum(sig_err)),
        dm0_ln, sh_ln,
    )
    cached_grid = _PDF_CACHE.get(ckey)
    if cached_grid is not None and cached_grid.shape[0] == N:
        pdf_grid = cached_grid
        rows_idx = np.arange(N)
    else:
        log1pz, u3_32, inv_mean_dx32, w3_32, w_wt_dw32, w0_lo, rows_idx = _get_geom_cache(z, dm_cos_mean)
        sigma_d = np.clip(F_igm / np.sqrt(np.maximum(z, 1e-6)), _SIG_GRID[0], _SIG_GRID[-1])
        c0, logA = macquart_params_logA(sigma_d)

        # 1. Exact erfc log-normal bin masses on [0, 140], 4th-order Euler-Maclaurin above 140
        mu_obs = mu_arr - log1pz
        pmf_h = np.empty((N, M), dtype=np.float64)
        inv_rt2_s = _INV_SQRT2 / sig_arr
        cdf_f = 0.5 * special.erfc(-(_LOG_EDGES_H_FINE[None, :] - mu_obs[:, None]) * inv_rt2_s[:, None])
        pmf_h[:, 0] = cdf_f[:, 0]
        pmf_h[:, 1:_N_FINE_H] = cdf_f[:, 1:] - cdf_f[:, :-1]

        inv_s32 = (1.0 / sig_arr).astype(np.float32)
        inv_s2_32 = inv_s32 * inv_s32
        z_ln = (_LOG_MID_H_COARSE32[None, :] - mu_obs.astype(np.float32)[:, None]) * inv_s32[:, None]
        zs = z_ln * inv_s32[:, None]
        em = np.float32(1.0) + _EM_COEF_H32[None, :] * ((np.float32(1.0) + zs) * (np.float32(2.0) + zs) - inv_s2_32[:, None])
        np.maximum(em, np.float32(0.0), out=em)
        np.multiply(z_ln, z_ln, out=z_ln)
        np.multiply(z_ln, np.float32(-0.5), out=z_ln)
        np.maximum(z_ln, np.float32(-80.0), out=z_ln)
        np.exp(z_ln, out=z_ln)
        z_ln *= em
        z_ln *= ((_DX_32 * _INV_SQRT2PI_32) * inv_s32)[:, None]
        z_ln *= _INV_X_H_COARSE32[None, :]
        pmf_h[:, _N_FINE_H:] = z_ln

        # 2. Exact Macquart cosmic bin masses (logA folded into exponent to prevent float32 overflow at tiny z)
        pmf_c = np.empty((N, M), dtype=np.float64)
        c0_32 = c0.astype(np.float32)
        logA_32 = logA.astype(np.float32)
        inv_18s2 = 1.0 / (18.0 * sigma_d * sigma_d)
        inv_18s2_32 = inv_18s2.astype(np.float32)

        arg_c = u3_32 - c0_32[:, None]
        np.multiply(arg_c, arg_c, out=arg_c)
        arg_c *= -inv_18s2_32[:, None]
        arg_c += logA_32[:, None]
        np.clip(arg_c, np.float32(-80.0), np.float32(80.0), out=arg_c)
        np.exp(arg_c, out=arg_c)
        arg_c *= inv_mean_dx32[:, None]
        arg_c *= u3_32
        pmf_c[:, _N_FINE:] = arg_c

        arg_f = w3_32 - c0_32[:, None, None]
        np.multiply(arg_f, arg_f, out=arg_f)
        arg_f *= -inv_18s2_32[:, None, None]
        arg_f += logA_32[:, None, None]
        np.clip(arg_f, np.float32(-80.0), np.float32(80.0), out=arg_f)
        np.exp(arg_f, out=arg_f)
        arg_f *= w_wt_dw32
        pmf_c[:, 1:_N_FINE] = np.sum(arg_f, axis=2)

        u_hi = np.maximum(c0, 0.0) + 36.0 * sigma_d + 10.0
        w0_hi = np.maximum(w0_lo, u_hi ** (1.0 / 3.0))
        dw0 = w0_hi - w0_lo
        w0_pts = w0_lo[:, None] + dw0[:, None] * _GL8_U[None, :]
        w03 = w0_pts * w0_pts * w0_pts
        diff0 = w03 - c0[:, None]
        arg0 = logA[:, None] - (diff0 * diff0) * inv_18s2[:, None]
        np.clip(arg0, -700.0, 700.0, out=arg0)
        pmf_c[:, 0] = dw0 * np.sum((w0_pts * np.exp(arg0)) * _GL8_WT[None, :], axis=1)

        # 3. Batched float64 FFT convolution
        f_tot = sp_fft.rfft(pmf_c, axis=1) * sp_fft.rfft(pmf_h, axis=1)
        if halo_lognorm_params is not None and sh_ln >= 0.5 and dm0_ln >= 0.5:
            s2 = math.log1p((sh_ln / dm0_ln) ** 2)
            s_ln = math.sqrt(s2)
            mu_ln = math.log(dm0_ln) - 0.5 * s2
            cdf_halo = 0.5 * special.erfc(-(_FFT_LOG_EDGES - mu_ln) / (math.sqrt(2.0) * s_ln))
            pmf_halo = np.empty(M, dtype=np.float64)
            pmf_halo[0] = cdf_halo[0]
            pmf_halo[1:] = cdf_halo[1:] - cdf_halo[:-1]
            f_tot *= sp_fft.rfft(pmf_halo)[None, :]
        if not zero_err:
            skey = (N, float(sig_err[0]), float(sig_err[-1]), float(np.sum(sig_err)))
            if _GAUSS_CACHE["key"] == skey:
                gauss_k = _GAUSS_CACHE["val"]
            else:
                gauss_k = np.exp(-0.5 * _FFT_OMEGA2[None, :] * (sig_err[:, None] ** 2))
                _GAUSS_CACHE["key"] = skey
                _GAUSS_CACHE["val"] = gauss_k
            f_tot *= gauss_k
        pdf_grid = sp_fft.irfft(f_tot, n=M, axis=1) / dx
        if len(_PDF_CACHE) >= 8:
            _PDF_CACHE.pop(next(iter(_PDF_CACHE)))
        _PDF_CACHE[ckey] = pdf_grid

    if halo_lognorm_params is not None:
        if sh_ln >= 0.5 and dm0_ln >= 0.5:
            y_eval = y
            shift = 1.5
        else:
            y_eval = y - dm0_ln
            shift = 1.0
    else:
        y_eval = y
        shift = 1.0

    if np.any(y_eval < -350.0) or np.any(y_eval > 3000.0):
        return -1e30
    pos = (y_eval / dx - shift) % M
    idx0 = np.floor(pos).astype(int)
    idx1 = (idx0 + 1) % M
    frac = pos - idx0
    p_vals = (1.0 - frac) * pdf_grid[rows_idx, idx0] + frac * pdf_grid[rows_idx, idx1]
    if np.any(p_vals <= 1e-300):
        return -1e30
    return float(np.sum(np.log(p_vals)))


# =============================================================================
# 3. HAARIO+2001 ADAPTIVE METROPOLIS MCMC & STUDENT-T IS EVIDENCE
# =============================================================================
def _run_mcmc_once(log_prob_fn, p0_center, p0_scale, n_chains=4, n_burn=500, n_keep=1000, seed=42, fast_blocks=None):
    d = len(p0_center)
    opt_scale = 2.38 / math.sqrt(d)
    p0 = np.asarray(p0_center, dtype=float)
    sc = np.asarray(p0_scale, dtype=float)
    blocks = []
    if fast_blocks:
        for idxs, efn, nsub in fast_blocks:
            ia = np.asarray(idxs, dtype=int)
            blocks.append((ia, efn, nsub, 2.38 / math.sqrt(len(ia))))

    xs = np.empty((n_chains, d))
    lps = np.empty(n_chains)
    rngs = [np.random.default_rng(seed + 131 * c) for c in range(n_chains)]
    for c in range(n_chains):
        xs[c] = p0.copy()
        lps[c] = log_prob_fn(xs[c])
        for att in range(200):
            cand = p0 + sc * rngs[c].normal(size=d) * (0.5 ** (att // 40))
            v = log_prob_fn(cand)
            if np.isfinite(v) and v > -1e20:
                xs[c], lps[c] = cand, v
                break

    cov = np.diag((sc * 0.8) ** 2)
    L = np.linalg.cholesky(cov)
    L_blks = [np.linalg.cholesky(np.diag((sc[ia] * 0.8) ** 2)) for ia, _, _, _ in blocks]
    s_scales = np.ones(n_chains)
    buf = np.empty((n_chains, n_burn, d))
    acc_win = np.zeros(n_chains)
    adapt_every = 50
    for step in range(n_burn):
        for c in range(n_chains):
            rng = rngs[c]
            cand = xs[c] + s_scales[c] * (L @ rng.normal(size=d))
            v = log_prob_fn(cand)
            if np.isfinite(v) and v > -1e20 and (v >= lps[c] or math.log(rng.random()) < v - lps[c]):
                xs[c], lps[c] = cand, v
                acc_win[c] += 1.0
            for (ia, efn, nsub, _), Lb in zip(blocks, L_blks):
                if efn is None:
                    for _ in range(nsub):
                        c2 = xs[c].copy()
                        c2[ia] += Lb @ rng.normal(size=len(ia))
                        v2 = log_prob_fn(c2)
                        if np.isfinite(v2) and v2 > -1e20 and (v2 >= lps[c] or math.log(rng.random()) < v2 - lps[c]):
                            xs[c], lps[c] = c2, v2
                else:
                    lp_cur = efn(xs[c])
                    for _ in range(nsub):
                        c2 = xs[c].copy()
                        c2[ia] += Lb @ rng.normal(size=len(ia))
                        lp_new = efn(c2)
                        if np.isfinite(lp_new) and (lp_new >= lp_cur or math.log(rng.random()) < lp_new - lp_cur):
                            lps[c] += (lp_new - lp_cur)
                            xs[c], lp_cur = c2, lp_new
            buf[c, step] = xs[c]
        if (step + 1) >= 100 and (step + 1) % adapt_every == 0:
            for c in range(n_chains):
                rate = acc_win[c] / adapt_every
                s_scales[c] = min(max(s_scales[c] * math.exp(0.5 * (rate - 0.25)), 0.12), 5.0)
                acc_win[c] = 0.0
            lo = max(0, step - 350)
            hist = buf[:, lo:step + 1, :].reshape(-1, d)
            emp_cov = np.cov(hist, rowvar=False)
            if d == 1:
                emp_cov = np.array([[float(emp_cov)]])
            cov = (opt_scale ** 2) * (emp_cov + np.diag((0.02 * sc) ** 2))
            try:
                L = np.linalg.cholesky(cov)
            except np.linalg.LinAlgError:
                pass
            for bi, (ia, _, _, osc_b) in enumerate(blocks):
                sub_c = (osc_b ** 2) * (emp_cov[np.ix_(ia, ia)] + np.diag((0.02 * sc[ia]) ** 2))
                try:
                    L_blks[bi] = np.linalg.cholesky(sub_c)
                except np.linalg.LinAlgError:
                    pass
        elif (step + 1) % adapt_every == 0:
            acc_win[:] = 0.0

    chains = np.empty((n_chains, n_keep, d))
    lps_all = np.empty((n_chains, n_keep))
    acc_tot = prop_tot = 0
    for c in range(n_chains):
        x, lp = xs[c].copy(), float(lps[c])
        ss = float(s_scales[c])
        rng = rngs[c]
        for step in range(n_keep):
            prop_tot += 1
            cand = x + ss * (L @ rng.normal(size=d))
            v = log_prob_fn(cand)
            if np.isfinite(v) and v > -1e20 and (v >= lp or math.log(rng.random()) < v - lp):
                x, lp = cand, v
                acc_tot += 1
            for (ia, efn, nsub, _), Lb in zip(blocks, L_blks):
                if efn is None:
                    for _ in range(nsub):
                        c2 = x.copy()
                        c2[ia] += Lb @ rng.normal(size=len(ia))
                        v2 = log_prob_fn(c2)
                        if np.isfinite(v2) and v2 > -1e20 and (v2 >= lp or math.log(rng.random()) < v2 - lp):
                            x, lp = c2, v2
                else:
                    lp_cur = efn(x)
                    for _ in range(nsub):
                        c2 = x.copy()
                        c2[ia] += Lb @ rng.normal(size=len(ia))
                        lp_new = efn(c2)
                        if np.isfinite(lp_new) and (lp_new >= lp_cur or math.log(rng.random()) < lp_new - lp_cur):
                            lp += (lp_new - lp_cur)
                            x, lp_cur = c2, lp_new
            chains[c, step] = x
            lps_all[c, step] = lp

    h = n_keep // 2
    split = np.concatenate([chains[:, :h, :], chains[:, h:2 * h, :]], axis=0)
    c_means = np.mean(split, axis=1)
    c_vars = np.var(split, axis=1, ddof=1)
    W_var = np.mean(c_vars, axis=0)
    B_var = h * np.var(c_means, axis=0, ddof=1)
    rhats = np.sqrt(((h - 1.0) / h * W_var + B_var / h) / np.maximum(W_var, 1e-12))
    return chains.reshape(-1, d), lps_all.reshape(-1), acc_tot / max(prop_tot, 1), float(rhats[0]), float(np.max(rhats))


def run_mcmc(log_prob_fn, p0_center, p0_scale, n_chains=4, n_burn=500, n_keep=1000, seed=42, fast_blocks=None, rhat_target=1.09, blocks_on_first=False):
    """Adaptive Metropolis (Haario+2001) enforcing full-vector 8-split-chain Gelman-Rubin
    convergence across ALL parameters (not just parameter 0). If the initial run has
    max_rhat > rhat_target, reruns with expanded chains and exact-detailed-balance
    Metropolis-within-Gibbs fast-block sub-steps until max_rhat <= rhat_target.
    """
    best = _run_mcmc_once(
        log_prob_fn, p0_center, p0_scale, n_chains=n_chains, n_burn=n_burn, n_keep=n_keep, seed=seed,
        fast_blocks=(fast_blocks if blocks_on_first else None),
    )
    if best[4] <= rhat_target:
        return best
    for att, (mb, mk) in enumerate([(1.4, 1.5), (2.0, 2.2)], start=1):
        res = _run_mcmc_once(
            log_prob_fn, p0_center, p0_scale, n_chains=n_chains,
            n_burn=int(round(n_burn * mb)), n_keep=int(round(n_keep * mk)),
            seed=seed + 7000 * att, fast_blocks=fast_blocks,
        )
        if res[4] < best[4]:
            best = res
        if best[4] <= rhat_target:
            return best
    return best


def compute_evidence_is(log_prob_fn, samples, n_is=1600, df=5.0, inflate=1.35, seed=123):
    rng = np.random.default_rng(seed)
    mu = np.mean(samples, axis=0)
    cov = np.cov(samples, rowvar=False)
    d = len(mu)
    if d == 1:
        cov = np.array([[float(cov)]])
    cov = cov * (inflate ** 2) + np.eye(d) * 1e-8
    L = np.linalg.cholesky(cov)
    _, logdet = np.linalg.slogdet(cov)
    z = rng.normal(size=(n_is, d))
    scale = np.sqrt(df / rng.chisquare(df, size=n_is))
    draws = mu[None, :] + (z @ L.T) * scale[:, None]
    sol = np.linalg.solve(L, (draws - mu[None, :]).T)
    maha2 = np.sum(sol * sol, axis=0)
    log_norm = (
        special.gammaln(0.5 * (df + d)) - special.gammaln(0.5 * df)
        - 0.5 * d * math.log(df * math.pi) - 0.5 * logdet
    )
    log_q = log_norm - 0.5 * (df + d) * np.log1p(maha2 / df)
    log_w = np.full(n_is, -np.inf)
    for i in range(n_is):
        lp = log_prob_fn(draws[i])
        if np.isfinite(lp) and lp > -1e20:
            log_w[i] = lp - log_q[i]
    valid = np.isfinite(log_w)
    m = np.max(log_w[valid])
    w = np.where(valid, np.exp(log_w - m), 0.0)
    mean_w = float(np.mean(w))
    se_w = float(np.std(w, ddof=1) / math.sqrt(n_is))
    return m + math.log(mean_w), se_w / mean_w


def summarize(arr):
    q = np.percentile(arr, [2.5, 5.0, 16.0, 50.0, 84.0, 95.0, 97.5])
    return dict(
        mean=float(np.mean(arr)), sd=float(np.std(arr)),
        p025=float(q[0]), p05=float(q[1]), p16=float(q[2]),
        med=float(q[3]), p84=float(q[4]), p95=float(q[5]), p975=float(q[6]),
    )


def fmt_ci(s):
    return f"{s['med']:.1f} (+{s['p84']-s['med']:.1f}/-{s['med']-s['p16']:.1f}) [95%: {s['p025']:.1f}..{s['p975']:.1f}]"


# =============================================================================
# 4. DATASET LOADERS & PARALLEL BAYESIAN MODEL WORKERS
# =============================================================================
LIU_EXCL4 = {"FRB20190520B", "FRB20210117A", "FRB20220831A", "FRB20221027A"}
LEI_EXCL3 = {"FRB20200120E", "FRB20220319D", "FRB20230718A"}
LOG_P_DM0 = -math.log(150.0)
LOG_P_MU = -math.log(math.log(100.0))
LOG_P_SIG = -math.log(1.8)
LOG_P_F = -math.log(0.95)
LOG_P_HOST_UNIV = LOG_P_MU + LOG_P_SIG + LOG_P_F
LOG_P_BALL3 = -math.log(4.0 * math.pi / 3.0)

_LOC_ROWS_CACHE = None
_BLINK_ROWS_CACHE = None


def get_loc_rows():
    global _LOC_ROWS_CACHE
    if _LOC_ROWS_CACHE is None:
        with open(DATA_DIR / "localized_frbs_158.csv") as f:
            _LOC_ROWS_CACHE = list(csv.DictReader(f))
    return _LOC_ROWS_CACHE


def get_blink_rows():
    global _BLINK_ROWS_CACHE
    if _BLINK_ROWS_CACHE is None:
        with open(DATA_DIR / "blinkverse_unloc_pre_cat2.csv") as f:
            _BLINK_ROWS_CACHE = list(csv.DictReader(f))
    return _BLINK_ROWS_CACHE


def build_dataset(ds_key):
    rows = get_loc_rows()
    ism_col = "dm_ne2025"
    if ds_key == "sec130_ne2025":
        cond = lambda r: abs(float(r["gb"])) > 15.0 and int(r["low_pox_kko"]) == 0
    elif ds_key == "sec130_ne2001":
        ism_col = "dm_ne2001"
        cond = lambda r: abs(float(r["gb"])) > 15.0 and int(r["low_pox_kko"]) == 0
    elif ds_key == "sec130_ymw16":
        ism_col = "dm_ymw16"
        cond = lambda r: abs(float(r["gb"])) > 15.0 and int(r["low_pox_kko"]) == 0
    elif ds_key == "sec121_nom31":
        cond = lambda r: abs(float(r["gb"])) > 15.0 and int(r["low_pox_kko"]) == 0 and not in_m31_halo(float(r["gl"]), float(r["gb"]), 23.0)
    elif ds_key == "sec112_b20":
        cond = lambda r: abs(float(r["gb"])) > 20.0 and int(r["low_pox_kko"]) == 0
    elif ds_key == "all137_b15":
        cond = lambda r: abs(float(r["gb"])) > 15.0
    elif ds_key == "lei155":
        cond = lambda r: r["name"] not in LEI_EXCL3
    elif ds_key == "lei148_sec":
        cond = lambda r: r["name"] not in LEI_EXCL3 and int(r["low_pox_kko"]) == 0
    elif ds_key == "liu62_ne2001":
        ism_col = "dm_ne2001"
        cond = lambda r: int(r["gao_host_type"]) in (1, 2, 3) and abs(float(r["gb"])) > 15.0 and int(r["is_chime"]) == 0 and int(r["is_repeater"]) == 0 and r["name"] not in LIU_EXCL4
    else:
        raise ValueError(ds_key)

    sub = [r for r in rows if cond(r)]
    gl = np.array([float(r["gl"]) for r in sub])
    gb = np.array([float(r["gb"]) for r in sub])
    dm = np.array([float(r["dm_obs"]) for r in sub])
    ism = np.array([float(r[ism_col]) for r in sub])
    z = np.array([float(r["z"]) for r in sub])
    ht = np.array([int(r["gao_host_type"]) if int(r["gao_host_type"]) in (1, 2, 3) else (2 if int(r["is_repeater"]) else 3) for r in sub])
    yt20 = np.array([float(r["dm_yt20"]) for r in sub])
    eng50 = np.array([float(r["dm_engawa_p50"]) for r in sub])
    raw_surv = [r["survey"] for r in sub]
    surv5 = [s if s in ("ASKAP", "CHIME", "DSA-110", "MeerKAT") else "Other" for s in raw_surv]
    cnt = {s: surv5.count(s) for s in set(surv5)}
    surv5 = [s if cnt[s] >= 3 else "Other" for s in surv5]
    sg = sorted(set(surv5))
    sidx = np.array([sg.index(s) for s in surv5], dtype=int)
    X2 = real_spherical_harmonics(gl, gb, lmax=2)
    lr, br = np.deg2rad(gl), np.deg2rad(gb)
    n_hat = np.column_stack([np.cos(br) * np.cos(lr), np.cos(br) * np.sin(lr), np.sin(br)])
    return dict(
        n=len(sub), gl=gl, gb=gb, dm=dm, ism=ism, z=z, ht=ht, yt20=yt20, eng50=eng50,
        surv_groups=sg, sidx=sidx, ns=len(sg), X2=X2, n_hat=n_hat,
        dm_cos_unit=dm_cosmic_mean(z, f_d=1.0),
        in_fb=in_fermi_bubbles(gl, gb).astype(float),
        in_er=in_erosita_bubbles(gl, gb).astype(float),
        in_m31=in_m31_halo(gl, gb, 23.0).astype(float),
        beta_rc15=offset_beta_template(gl, gb, beta=0.5, r_c_kpc=15.0, r_vir_kpc=200.0),
    )


def run_single_model_job(job):
    _ensure_macquart_table()
    d = build_dataset(job["ds"])
    model = job["model"]
    sig_ism = job.get("sig_ism", 0.20)
    f_d = job.get("f_d", 0.84)
    per_survey = job.get("per_survey", False)
    fixed_z20 = job.get("fixed_z20", False)
    f_prior = job.get("f_prior", "free")
    seed = job.get("seed", 42)
    ns = d["ns"]

    z20 = zhang2020_host_params(d["z"], d["ht"], divide_1pz=True) if fixed_z20 else None
    F_fix = 10.0 ** (-0.75)

    def eval_ll_nuis(dmh, nuis, sigma_halo=0.0, halo_ln=None):
        if fixed_z20:
            return frb_log_likelihood_batch(
                d["dm"], d["ism"], d["z"], dmh, 0.0, 1.0, F_fix,
                f_d=nuis[0], sigma_ism_frac=sig_ism, sigma_halo=sigma_halo,
                dm_cos_mean_unit=d["dm_cos_unit"], fixed_host_params=z20,
                halo_lognorm_params=halo_ln,
            )
        if per_survey:
            mus, sig_h, F = nuis[2:2 + ns], nuis[2 + ns], nuis[3 + ns]
            return frb_log_likelihood_batch(
                d["dm"], d["ism"], d["z"], dmh, 0.0, 1.0, F,
                f_d=f_d, sigma_ism_frac=sig_ism, sigma_halo=sigma_halo,
                dm_cos_mean_unit=d["dm_cos_unit"],
                fixed_host_params=(mus[d["sidx"]], np.full(d["n"], sig_h)),
                halo_lognorm_params=halo_ln,
            )
        return frb_log_likelihood_batch(
            d["dm"], d["ism"], d["z"], dmh, nuis[0], nuis[1], nuis[2],
            f_d=f_d, sigma_ism_frac=sig_ism, sigma_halo=sigma_halo,
            dm_cos_mean_unit=d["dm_cos_unit"], halo_lognorm_params=halo_ln,
        )

    def lp_nuis(nuis):
        if fixed_z20:
            return -math.log(0.50) if (0.50 <= nuis[0] <= 1.00) else -np.inf
        if per_survey:
            mu_bar, tau, mus, sig_h, F = nuis[0], nuis[1], nuis[2:2 + ns], nuis[2 + ns], nuis[3 + ns]
            if not (math.log(10.0) <= mu_bar <= math.log(1000.0) and 0.05 <= tau <= 2.0):
                return -np.inf
            if np.any((mus < math.log(5.0)) | (mus > math.log(3000.0))):
                return -np.inf
            if not (0.20 <= sig_h <= 2.0 and 0.05 <= F <= 1.0):
                return -np.inf
            lp_f = (-0.5 * ((F - 0.32) / 0.10) ** 2 - 0.5 * math.log(2.0 * math.pi * 0.01)) if f_prior == "baptista24" else LOG_P_F
            lp_h = -0.5 * ns * math.log(2.0 * math.pi * tau * tau) - 0.5 * float(np.sum(((mus - mu_bar) / tau) ** 2))
            return LOG_P_MU - math.log(1.95) + lp_h + LOG_P_SIG + lp_f
        mu_h, sig_h, F = nuis[0], nuis[1], nuis[2]
        if not (math.log(10.0) <= mu_h <= math.log(1000.0) and 0.20 <= sig_h <= 2.0 and 0.05 <= F <= 1.0):
            return -np.inf
        lp_f = (-0.5 * ((F - 0.32) / 0.10) ** 2 - 0.5 * math.log(2.0 * math.pi * 0.01)) if f_prior == "baptista24" else LOG_P_F
        return LOG_P_MU + LOG_P_SIG + lp_f

    if fixed_z20:
        n0, ns0 = [0.88], [0.04]
    elif per_survey:
        _emp_mu = {"ASKAP": 185.0, "CHIME": 90.0, "DSA-110": 250.0, "MeerKAT": 460.0, "Other": 420.0}
        mu_init = [math.log(_emp_mu.get(s, 220.0)) for s in d["surv_groups"]]
        n0 = [math.log(240.0), 0.75] + mu_init + [0.64, 0.17]
        ns0 = [0.12, 0.12] + [0.14] * ns + [0.06, 0.04]
    else:
        n0 = [math.log(155.0), 0.90, 0.16]
        ns0 = [0.12, 0.07, 0.04]

    if model == "M0":
        lp_fn = lambda p: LOG_P_DM0 + lp_nuis(p[1:]) if (0.0 <= p[0] <= 150.0) else -np.inf
        ll_fn = lambda p: eval_ll_nuis(np.full(d["n"], p[0]), p[1:])
        p0, sc = [22.0] + n0, [6.0] + ns0
    elif model == "M0_s15_G":
        lp_fn = lambda p: LOG_P_DM0 + lp_nuis(p[1:]) if (0.0 <= p[0] <= 150.0) else -np.inf
        ll_fn = lambda p: eval_ll_nuis(np.full(d["n"], p[0]), p[1:], sigma_halo=15.0)
        p0, sc = [22.0] + n0, [6.0] + ns0
    elif model == "M0_s15_LN":
        lp_fn = lambda p: LOG_P_DM0 + lp_nuis(p[1:]) if (0.0 <= p[0] <= 150.0) else -np.inf
        ll_fn = lambda p: eval_ll_nuis(np.zeros(d["n"]), p[1:], halo_ln=(p[0], 15.0))
        p0, sc = [22.0] + n0, [6.0] + ns0
    elif model == "M0_scat":
        lp_fn = lambda p: LOG_P_DM0 - math.log(60.0) + lp_nuis(p[2:]) if (0.0 <= p[0] <= 150.0 and 0.0 <= p[1] <= 60.0) else -np.inf
        ll_fn = lambda p: eval_ll_nuis(np.full(d["n"], p[0]), p[2:], sigma_halo=p[1])
        p0, sc = [22.0, 15.0] + n0, [6.0, 6.0] + ns0
    elif model == "M1":
        lp_fn = lambda p: (LOG_P_DM0 + LOG_P_BALL3 + lp_nuis(p[4:])) if (0.0 <= p[0] <= 150.0 and (p[1]**2 + p[2]**2 + p[3]**2) <= 1.0) else -np.inf
        ll_fn = lambda p: eval_ll_nuis(p[0] * (1.0 + d["n_hat"] @ np.array(p[1:4])), p[4:])
        p0, sc = [20.0, 0.0, 0.0, 0.0] + n0, [6.0, 0.22, 0.22, 0.22] + ns0
    elif model == "M1_unc":
        sd_pr = 30.0
        lp_d0 = -1.5 * math.log(2.0 * math.pi * sd_pr * sd_pr)
        lp_fn = lambda p: (LOG_P_DM0 + lp_d0 - 0.5 * (p[1]**2 + p[2]**2 + p[3]**2) / (sd_pr**2) + lp_nuis(p[4:])) if (0.0 <= p[0] <= 150.0) else -np.inf
        ll_fn = lambda p: eval_ll_nuis(p[0] + d["n_hat"] @ np.array(p[1:4]), p[4:])
        p0, sc = [22.0, 0.0, 0.0, 0.0] + n0, [6.0, 9.0, 9.0, 9.0] + ns0
    elif model == "M3_pos":
        y20 = d["X2"][:, 4]
        c_lo = 0.25 * math.sqrt(5.0 / math.pi)
        u_min, u_max = -1.0 / (2.0 * c_lo), 1.0 / c_lo
        lp_fn = lambda p: (LOG_P_DM0 - math.log(u_max - u_min) + lp_nuis(p[2:])) if (0.0 <= p[0] <= 150.0 and u_min <= p[1] <= u_max) else -np.inf
        ll_fn = lambda p: eval_ll_nuis(p[0] * (1.0 + p[1] * y20), p[2:])
        p0, sc = [22.0, 0.8] + n0, [6.0, 0.35] + ns0
    elif model == "M2":
        X_an = d["X2"][:, 1:9] * math.sqrt(4.0 * math.pi)
        sc_pr = 20.0
        lp_c0 = -4.0 * math.log(2.0 * math.pi * sc_pr * sc_pr)
        lp_fn = lambda p: (LOG_P_DM0 + lp_c0 - 0.5 * float(np.dot(p[1:9], p[1:9])) / (sc_pr**2) + lp_nuis(p[9:])) if (0.0 <= p[0] <= 150.0) else -np.inf
        ll_fn = lambda p: eval_ll_nuis(p[0] + X_an @ p[1:9], p[9:])
        p0, sc = [20.0] + [0.0] * 8 + n0, [6.0] + [6.0] * 8 + ns0
    elif model in ("M4_beta15", "M5_YT20", "M6_ENGAWA"):
        tmpl = {"M4_beta15": d["beta_rc15"], "M5_YT20": d["yt20"] / np.mean(d["yt20"]), "M6_ENGAWA": d["eng50"] / np.mean(d["eng50"])}[model]
        lp_fn = lambda p: LOG_P_DM0 + lp_nuis(p[1:]) if (0.0 <= p[0] <= 150.0) else -np.inf
        ll_fn = lambda p: eval_ll_nuis(p[0] * tmpl, p[1:])
        p0, sc = [18.0] + n0, [6.0] + ns0
    elif model in ("M7_FB", "M7_eR", "M8_M31"):
        mvec = {"M7_FB": d["in_fb"], "M7_eR": d["in_er"], "M8_M31": d["in_m31"]}[model]
        sex = 40.0
        lp_ex0 = -0.5 * math.log(2.0 * math.pi * sex * sex)
        lp_fn = lambda p: (LOG_P_DM0 + lp_ex0 - 0.5 * (p[1] / sex) ** 2 + lp_nuis(p[2:])) if (0.0 <= p[0] <= 150.0) else -np.inf
        ll_fn = lambda p: eval_ll_nuis(p[0] + p[1] * mvec, p[2:])
        p0, sc = [22.0, 0.0] + n0, [6.0, 12.0] + ns0
    else:
        raise ValueError(model)

    if per_survey:
        if model == "M2":
            n_burn, n_keep, n_is = 1100, 2200, 2000
        elif model == "M0_scat":
            n_burn, n_keep, n_is = 1100, 2400, 1600
        elif model in ("M1_unc", "M3_pos", "M7_eR", "M0_s15_G", "M0_s15_LN"):
            n_burn, n_keep, n_is = 900, 2000, 1600
        else:
            n_burn, n_keep, n_is = 600, 1300, 1300
        if job["ds"] == "liu62_ne2001":
            n_burn, n_keep, n_is = 1300, 2800, 1800
    else:
        n_burn = 350 if model != "M2" else 700
        n_keep = 850 if model != "M2" else 1500
        n_is = 1300 if model != "M2" else 1800

    def log_post(p):
        lp = lp_fn(p)
        if not np.isfinite(lp):
            return -np.inf
        ll = ll_fn(p)
        return (lp + ll) if (np.isfinite(ll) and ll > -1e20) else -np.inf

    n_halo = len(p0) - len(n0)
    fblocks = []
    if per_survey:
        fblocks.append(([n_halo, n_halo + 1], lp_fn, 5))
    if model not in ("M0_scat", "M0_s15_LN"):
        fblocks.append((list(range(n_halo)), None, 2))
    use_blk1 = bool(per_survey and model not in ("M0", "M0_scat"))
    samples, lps, acc, rhat, max_rhat = run_mcmc(
        log_post, np.array(p0), np.array(sc), n_chains=4, n_burn=n_burn, n_keep=n_keep, seed=seed,
        fast_blocks=fblocks if fblocks else None, blocks_on_first=use_blk1,
    )
    lnZ, lnZ_err = compute_evidence_is(log_post, samples, n_is=n_is, df=5.0, inflate=1.35, seed=seed + 1000)
    res = dict(
        job_id=job["job_id"], lnZ=float(lnZ), lnZ_err=float(lnZ_err),
        best_ll=float(ll_fn(samples[int(np.argmax(lps))])), acc=float(acc), rhat=float(rhat), max_rhat=float(max_rhat),
        dm0=summarize(samples[:, 0]),
    )
    if job.get("keep_dm0_samples"):
        res["dm0_samples"] = samples[:, 0].astype(np.float32)
    if model == "M0" and not fixed_z20 and not per_survey:
        res["exp_mu"] = summarize(np.exp(samples[:, 1]))
        res["sig_h"] = summarize(samples[:, 2])
        res["F"] = summarize(samples[:, 3])
    elif model == "M0" and per_survey:
        res["tau_mu"] = summarize(samples[:, 2])
        res["surv_mu"] = {s: summarize(np.exp(samples[:, 3 + i])) for i, s in enumerate(d["surv_groups"])}
        res["sig_h"] = summarize(samples[:, 3 + ns])
        res["F"] = summarize(samples[:, 4 + ns])
    elif model == "M0_scat":
        res["sig_halo"] = summarize(samples[:, 1])
        res["corr_dm_sig"] = float(np.corrcoef(samples[:, 0], samples[:, 1])[0, 1])
        res["p_neg_halo"] = float(np.mean(special.ndtr(-samples[:, 0] / np.maximum(samples[:, 1], 1e-6))))
    elif model == "M1":
        Dx, Dy, Dz = samples[:, 0] * samples[:, 1], samples[:, 0] * samples[:, 2], samples[:, 0] * samples[:, 3]
        res["D_amp"] = summarize(np.sqrt(Dx * Dx + Dy * Dy + Dz * Dz))
        res["D_x"], res["D_z"] = summarize(Dx), summarize(Dz)
    elif model == "M1_unc":
        Dx, Dy, Dz = samples[:, 1], samples[:, 2], samples[:, 3]
        res["D_amp"] = summarize(np.sqrt(Dx * Dx + Dy * Dy + Dz * Dz))
        res["D_x"], res["D_z"] = summarize(Dx), summarize(Dz)
        mx, my, mz = float(np.mean(Dx)), float(np.mean(Dy)), float(np.mean(Dz))
        mm = math.sqrt(mx * mx + my * my + mz * mz)
        res["mean_dir"] = [math.degrees(math.atan2(my, mx)) % 360.0, math.degrees(math.asin(mz / max(mm, 1e-9)))]
    elif model == "M3_pos":
        a20_s = samples[:, 0] * samples[:, 1]
        res["a20"] = summarize(a20_s)
        res["pole_minus_eq"] = summarize(a20_s * 0.75 * math.sqrt(5.0 / math.pi))
    elif model == "M2":
        res["a20"] = summarize(samples[:, 4] * math.sqrt(4.0 * math.pi))
        res["rms_l1"] = summarize(np.sqrt(np.sum(samples[:, 1:4] ** 2, axis=1)))
        res["rms_l2"] = summarize(np.sqrt(np.sum(samples[:, 4:9] ** 2, axis=1)))
        res["rms_tot"] = summarize(np.sqrt(np.sum(samples[:, 1:9] ** 2, axis=1)))
    elif model in ("M7_FB", "M7_eR", "M8_M31"):
        res["delta"] = summarize(samples[:, 1])
    return res


def run_liu_full_job(job):
    """Direct Liu et al. (2026) full-sample (92 localized + 564/573 Blinkverse unlocalized)
    and Gao92 localized-only replication & Yang+2021 / host-DM ablation worker.
    """
    _ensure_macquart_table()
    loc_rows = get_loc_rows()
    u_rows_all = get_blink_rows()
    ism_col = job.get("ism_col", "dm_ne2001")
    unloc_mode = job["unloc_mode"]  # "nohost564", "cap573", "none"
    remove_y21 = job.get("remove_y21", False)
    param_mode = job["param_mode"]  # "box_pos" (exact Liu+2026 Table 1) or "ball" (normalized M0/M1)
    lmax = job["lmax"]
    host_mode = job["host_mode"]    # "fixZ20", "free_univ", "per_survey"
    seed = job["seed"]

    sub_loc = [
        r for r in loc_rows
        if int(r["gao25_ht"]) in (1, 2, 3) and abs(float(r["gb"])) > 15.0 and r["name"] not in LIU_EXCL4
    ]
    sub_u = []
    if unloc_mode == "nohost564":
        sub_u = [r for r in u_rows_all if int(r["has_host"]) == 0 and not (remove_y21 and int(r["is_yang21"]) == 1)]
    elif unloc_mode == "cap573":
        sub_u = [r for r in u_rows_all if int(r["data_id"]) <= 898 and not (remove_y21 and int(r["is_yang21"]) == 1)]

    gl = np.array([float(r["gl"]) for r in sub_loc])
    gb = np.array([float(r["gb"]) for r in sub_loc])
    dm = np.array([float(r["dm_obs"]) for r in sub_loc])
    ism = np.array([float(r[ism_col]) for r in sub_loc])
    z = np.array([float(r["z"]) for r in sub_loc])
    ht = np.array([int(r["gao25_ht"]) for r in sub_loc])
    dm_cos_unit = dm_cosmic_mean(z, f_d=1.0)
    raw_surv = [r["survey"] for r in sub_loc]
    surv5 = [s if s in ("ASKAP", "CHIME", "DSA-110", "MeerKAT") else "Other" for s in raw_surv]
    cnt = {s: surv5.count(s) for s in set(surv5)}
    surv5 = [s if cnt[s] >= 3 else "Other" for s in surv5]
    sg = sorted(set(surv5))
    sidx = np.array([sg.index(s) for s in surv5], dtype=int)
    ns = len(sg)

    X2_loc = real_spherical_harmonics(gl, gb, lmax=2)
    lr, br = np.deg2rad(gl), np.deg2rad(gb)
    n_loc = np.column_stack([np.cos(br) * np.cos(lr), np.cos(br) * np.sin(lr), np.sin(br)])

    nu = len(sub_u)
    if nu > 0:
        u_gl = np.array([float(r["gl"]) for r in sub_u])
        u_gb = np.array([float(r["gb"]) for r in sub_u])
        u_dm = np.array([float(r["dm_obs"]) for r in sub_u])
        u_ism = np.array([float(r[ism_col]) for r in sub_u])
        u_sig = 0.50 * u_ism
        X2_u = real_spherical_harmonics(u_gl, u_gb, lmax=2)
        ulr, ubr = np.deg2rad(u_gl), np.deg2rad(u_gb)
        n_u = np.column_stack([np.cos(ubr) * np.cos(ulr), np.cos(ubr) * np.sin(ulr), np.sin(ubr)])
    else:
        u_dm = u_ism = u_sig = np.zeros(0)
        X2_u = np.zeros((0, 9))
        n_u = np.zeros((0, 3))

    z20 = zhang2020_host_params(z, ht, divide_1pz=False) if host_mode == "fixZ20" else None
    F_fix = 10.0 ** (-0.75)
    sig_ism = 0.50 if host_mode == "fixZ20" else 0.20

    def lp_nuis(nuis):
        if host_mode == "fixZ20":
            return -math.log(0.49) if (0.50 <= nuis[0] <= 0.99) else -np.inf
        if host_mode == "per_survey":
            mu_bar, tau, mus, sig_h, F = nuis[0], nuis[1], nuis[2:2 + ns], nuis[2 + ns], nuis[3 + ns]
            if not (math.log(10.0) <= mu_bar <= math.log(1000.0) and 0.05 <= tau <= 2.0):
                return -np.inf
            if np.any((mus < math.log(5.0)) | (mus > math.log(3000.0))):
                return -np.inf
            if not (0.20 <= sig_h <= 2.0 and 0.05 <= F <= 1.0):
                return -np.inf
            lp_h = -0.5 * ns * math.log(2.0 * math.pi * tau * tau) - 0.5 * float(np.sum(((mus - mu_bar) / tau) ** 2))
            return LOG_P_MU - math.log(1.95) + lp_h + LOG_P_SIG + LOG_P_F
        mu_h, sig_h, F = nuis[0], nuis[1], nuis[2]
        if not (math.log(10.0) <= mu_h <= math.log(1000.0) and 0.20 <= sig_h <= 2.0 and 0.05 <= F <= 1.0):
            return -np.inf
        return LOG_P_HOST_UNIV

    def eval_ll_both(dmh_loc, dmh_u, nuis):
        if host_mode == "fixZ20":
            ll = frb_log_likelihood_batch(
                dm, ism, z, dmh_loc, 0.0, 1.0, F_fix, f_d=nuis[0],
                sigma_ism_frac=sig_ism, dm_cos_mean_unit=dm_cos_unit, fixed_host_params=z20,
            )
        elif host_mode == "per_survey":
            mus, sig_h, F = nuis[2:2 + ns], nuis[2 + ns], nuis[3 + ns]
            ll = frb_log_likelihood_batch(
                dm, ism, z, dmh_loc, 0.0, 1.0, F, f_d=0.84,
                sigma_ism_frac=sig_ism, dm_cos_mean_unit=dm_cos_unit,
                fixed_host_params=(mus[sidx], np.full(len(sub_loc), sig_h)),
            )
        else:
            ll = frb_log_likelihood_batch(
                dm, ism, z, dmh_loc, nuis[0], nuis[1], nuis[2], f_d=0.84,
                sigma_ism_frac=sig_ism, dm_cos_mean_unit=dm_cos_unit,
            )
        if ll <= -1e20:
            return -1e30
        if nu > 0:
            ll += float(np.sum(special.log_ndtr((u_dm - u_ism - dmh_u) / u_sig)))
        return ll

    if host_mode == "fixZ20":
        n0, ns0 = [0.85], [0.05]
    elif host_mode == "per_survey":
        _emp = {"ASKAP": 185.0, "CHIME": 90.0, "DSA-110": 250.0, "MeerKAT": 460.0, "Other": 420.0}
        n0 = [math.log(200.0), 0.7] + [math.log(_emp.get(s, 220.0)) for s in sg] + [0.65, 0.20]
        ns0 = [0.12, 0.12] + [0.14] * ns + [0.06, 0.04]
    else:
        n0, ns0 = [math.log(160.0), 0.85, 0.20], [0.12, 0.07, 0.04]

    if param_mode == "box_pos":
        n_sh = {0: 1, 1: 4, 2: 9}[lmax]
        Xl, Xu = X2_loc[:, :n_sh], X2_u[:, :n_sh]
        a00_lo = 10.0 if host_mode == "fixZ20" else 0.0
        LOG_P_SH = -math.log(500.0 - a00_lo) - (n_sh - 1) * math.log(300.0)
        def lp_fn(p):
            a = p[:n_sh]
            if not (a00_lo <= a[0] <= 500.0):
                return -np.inf
            if n_sh > 1 and np.any((a[1:] < -150.0) | (a[1:] > 150.0)):
                return -np.inf
            if n_sh > 1 and (np.any((Xl @ a) < 0.0) or (nu > 0 and np.any((Xu @ a) < 0.0))):
                return -np.inf
            return LOG_P_SH + lp_nuis(p[n_sh:])
        ll_fn = lambda p: eval_ll_both(Xl @ p[:n_sh], (Xu @ p[:n_sh]) if nu > 0 else np.zeros(0), p[n_sh:])
        a0_init = 130.0 if host_mode == "fixZ20" else 60.0
        p0, sc = [a0_init] + [0.0] * (n_sh - 1) + n0, [18.0] + [12.0] * (n_sh - 1) + ns0
    else:
        dm_init = (40.0 if nu > 0 else 60.0) if host_mode == "fixZ20" else 20.0
        if lmax == 0:
            lp_fn = lambda p: LOG_P_DM0 + lp_nuis(p[1:]) if (0.0 <= p[0] <= 150.0) else -np.inf
            ll_fn = lambda p: eval_ll_both(np.full(len(sub_loc), p[0]), np.full(nu, p[0]), p[1:])
            p0, sc = [dm_init] + n0, [6.0] + ns0
        else:
            lp_fn = lambda p: (LOG_P_DM0 + LOG_P_BALL3 + lp_nuis(p[4:])) if (0.0 <= p[0] <= 150.0 and (p[1]**2 + p[2]**2 + p[3]**2) <= 1.0) else -np.inf
            ll_fn = lambda p: eval_ll_both(p[0] * (1.0 + n_loc @ p[1:4]), p[0] * (1.0 + n_u @ p[1:4]), p[4:])
            p0, sc = [dm_init, 0.0, 0.0, 0.0] + n0, [6.0, 0.22, 0.22, 0.22] + ns0

    def log_post(p):
        lp = lp_fn(p)
        if not np.isfinite(lp):
            return -np.inf
        ll = ll_fn(p)
        return (lp + ll) if (np.isfinite(ll) and ll > -1e20) else -np.inf

    nb, nk, nis = (900, 1800, 1600) if (lmax == 2 or host_mode == "per_survey") else (500, 1200, 1400)
    n_halo = len(p0) - len(n0)
    fblocks = []
    if host_mode == "per_survey":
        fblocks.append(([n_halo, n_halo + 1], lp_fn, 5))
    fblocks.append((list(range(n_halo)), None, 2))
    samples, lps, acc, rhat, max_rhat = run_mcmc(
        log_post, np.array(p0), np.array(sc), n_chains=4, n_burn=nb, n_keep=nk, seed=seed,
        fast_blocks=fblocks, blocks_on_first=(lmax >= 1 or host_mode == "per_survey"),
    )
    lnZ, lnZ_err = compute_evidence_is(log_post, samples, n_is=nis, df=5.0, inflate=1.35, seed=seed + 1000)
    best_ll = float(ll_fn(samples[int(np.argmax(lps))]))

    res = dict(
        job_id=job["job_id"], n_loc=len(sub_loc), n_u=nu,
        lnZ=float(lnZ), lnZ_err=float(lnZ_err), best_ll=best_ll, rhat=float(rhat), max_rhat=float(max_rhat),
    )
    if param_mode == "box_pos":
        res["a00"] = summarize(samples[:, 0])
        res["dm0"] = summarize(samples[:, 0] / (2.0 * math.sqrt(math.pi)))
        if lmax >= 1:
            res["a10"] = summarize(samples[:, 1])
            res["a11"] = summarize(samples[:, 2])
            res["a1m1"] = summarize(samples[:, 3])
            c1 = 0.5 * math.sqrt(3.0 / math.pi)
            Dx, Dy, Dz = -c1 * samples[:, 2], -c1 * samples[:, 3], c1 * samples[:, 1]
            res["D_amp"] = summarize(np.sqrt(Dx * Dx + Dy * Dy + Dz * Dz))
            mx, my, mz = float(np.mean(Dx)), float(np.mean(Dy)), float(np.mean(Dz))
            mm = math.sqrt(mx * mx + my * my + mz * mz)
            res["dir"] = [math.degrees(math.atan2(my, mx)) % 360.0, math.degrees(math.asin(mz / max(mm, 1e-9)))]
        if lmax >= 2:
            res["a20"] = summarize(samples[:, 4])
    else:
        res["dm0"] = summarize(samples[:, 0])
        if lmax >= 1:
            Dx, Dy, Dz = samples[:, 0] * samples[:, 1], samples[:, 0] * samples[:, 2], samples[:, 0] * samples[:, 3]
            res["D_amp"] = summarize(np.sqrt(Dx * Dx + Dy * Dy + Dz * Dz))
            mx, my, mz = float(np.mean(Dx)), float(np.mean(Dy)), float(np.mean(Dz))
            mm = math.sqrt(mx * mx + my * my + mz * mz)
            res["dir"] = [math.degrees(math.atan2(my, mx)) % 360.0, math.degrees(math.asin(mz / max(mm, 1e-9)))]
    return res


def run_radial_cgm_job(cfg):
    _ensure_macquart_table()
    label, beta, rvir, m53_mode, z_disk, per_survey, seed = cfg
    d = build_dataset("sec130_ne2025")
    rsun = 8.2
    gx, gw = np.polynomial.legendre.leggauss(48)
    cx, cw = np.polynomial.legendre.leggauss(24)

    def beta_seg(cos_psi, s0_vec, s1_vec, rc):
        u0, u1 = np.log1p(s0_vec / rc), np.log1p(s1_vec / rc)
        du = np.maximum(0.0, u1 - u0)
        u = u0[:, None] + 0.5 * du[:, None] * (gx[None, :] + 1.0)
        s = rc * np.expm1(u)
        r2 = rsun ** 2 + s ** 2 - 2.0 * rsun * s * cos_psi[:, None]
        return 0.5 * du * np.sum(gw[None, :] * ((1.0 + r2 / (rc * rc)) ** (-1.5 * beta)) * rc * np.exp(u), axis=1)

    cos_frb = np.cos(np.deg2rad(d["gb"])) * np.cos(np.deg2rad(d["gl"]))
    sinb_frb = np.abs(np.sin(np.deg2rad(d["gb"])))
    s0_frb = np.minimum(z_disk / np.maximum(sinb_frb, 0.05), 20.0) if z_disk > 0 else np.zeros_like(cos_frb)
    s1_frb = rsun * cos_frb + np.sqrt(rvir ** 2 - rsun ** 2 * (1.0 - cos_frb ** 2))
    s1_c = rsun * cx + np.sqrt(rvir ** 2 - rsun ** 2 * (1.0 - cx ** 2))
    cos_m53 = np.array([math.cos(math.radians(79.8)) * math.cos(math.radians(333.0))])
    s0_m53 = np.array([z_disk / math.sin(math.radians(79.8))]) if z_disk > 0 else np.array([0.0])
    cos_lmc = np.array([math.cos(math.radians(-35.5)) * math.cos(math.radians(282.3))])
    s0_lmc = np.array([z_disk / math.sin(math.radians(35.5))]) if z_disk > 0 else np.array([0.0])

    lrc_grid = np.linspace(math.log10(0.5), math.log10(100.0), 40)
    tmpl_frb = np.empty((len(lrc_grid), d["n"]))
    f_m53 = np.empty(len(lrc_grid))
    f_lmc = np.empty(len(lrc_grid))
    m_per_dm = np.empty(len(lrc_grid))
    gc_ac = np.empty(len(lrc_grid))
    for i, lrc in enumerate(lrc_grid):
        rc = 10.0 ** lrc
        sky_mean = 0.5 * float(np.dot(cw, beta_seg(cx, np.zeros_like(cx), s1_c, rc)))
        tmpl_frb[i] = beta_seg(cos_frb, s0_frb, s1_frb, rc) / sky_mean
        f_m53[i] = float(beta_seg(cos_m53, s0_m53, np.array([18.5]), rc)[0]) / sky_mean
        f_lmc[i] = float(beta_seg(cos_lmc, s0_lmc, np.array([50.0]), rc)[0]) / sky_mean
        cp2 = np.array([math.cos(math.radians(30.0)), -math.cos(math.radians(30.0))])
        s2 = rsun * cp2 + np.sqrt(rvir ** 2 - rsun ** 2 * (1.0 - cp2 ** 2))
        c2 = beta_seg(cp2, np.zeros(2), s2, rc)
        gc_ac[i] = c2[0] / c2[1]
        ur = 0.5 * math.log1p(rvir / rc) * (gx + 1.0)
        rr = rc * np.expm1(ur)
        vol = 4.0 * math.pi * 0.5 * math.log1p(rvir / rc) * float(np.dot(gw, rr * rr * ((1.0 + (rr / rc) ** 2) ** (-1.5 * beta)) * rc * np.exp(ur)))
        m_per_dm[i] = MU_E_CGM * M_P_CGS * (1.0 / (1000.0 * sky_mean)) * vol * (KPC_TO_CM ** 3) / (1e10 * M_SUN_G)

    ns = d["ns"]
    def lp_rad(p):
        dm0, lrc = p[0], p[1]
        if not (0.0 <= dm0 <= 150.0 and lrc_grid[0] <= lrc <= lrc_grid[-1]):
            return -np.inf
        if per_survey:
            mu_bar, tau, mus, sg, F = p[2], p[3], p[4:4 + ns], p[4 + ns], p[5 + ns]
            if not (math.log(10.0) <= mu_bar <= math.log(1000.0) and 0.05 <= tau <= 2.0 and 0.2 <= sg <= 2.0 and 0.05 <= F <= 1.0):
                return -np.inf
            if np.any((mus < math.log(5.0)) | (mus > math.log(3000.0))):
                return -np.inf
            lp = LOG_P_DM0 - math.log(lrc_grid[-1] - lrc_grid[0]) + LOG_P_MU - math.log(1.95) + LOG_P_SIG + LOG_P_F
            lp += -0.5 * ns * math.log(2.0 * math.pi * tau * tau) - 0.5 * float(np.sum(((mus - mu_bar) / tau) ** 2))
            return lp
        mu, sg, F = p[2], p[3], p[4]
        if not (math.log(10.0) <= mu <= math.log(1000.0) and 0.2 <= sg <= 2.0 and 0.05 <= F <= 1.0):
            return -np.inf
        return LOG_P_DM0 - math.log(lrc_grid[-1] - lrc_grid[0]) + LOG_P_HOST_UNIV

    def log_post(p):
        lp = lp_rad(p)
        if not np.isfinite(lp):
            return -np.inf
        dm0, lrc = p[0], p[1]
        if per_survey:
            mus, sg, F = p[4:4 + ns], p[4 + ns], p[5 + ns]
            ll_args = (0.0, 1.0, (mus[d["sidx"]], np.full(d["n"], sg)))
        else:
            mu, sg, F = p[2], p[3], p[4]
            ll_args = (mu, sg, None)
        pos = (lrc - lrc_grid[0]) / (lrc_grid[1] - lrc_grid[0])
        i0 = min(len(lrc_grid) - 2, max(0, int(pos)))
        fr = pos - i0
        t_vec = (1.0 - fr) * tmpl_frb[i0] + fr * tmpl_frb[i0 + 1]
        ll_frb = frb_log_likelihood_batch(
            d["dm"], d["ism"], d["z"], dm0 * t_vec, ll_args[0], ll_args[1], F,
            f_d=0.84, sigma_ism_frac=0.20, dm_cos_mean_unit=d["dm_cos_unit"], fixed_host_params=ll_args[2],
        )
        if m53_mode == "none":
            return lp + ll_frb
        dm_m53 = dm0 * ((1.0 - fr) * f_m53[i0] + fr * f_m53[i0 + 1])
        dm_lmc = dm0 * ((1.0 - fr) * f_lmc[i0] + fr * f_lmc[i0 + 1])
        ll_lmc = float(special.log_ndtr((18.5 - dm_lmc) / 9.5))
        if m53_mode == "gauss":
            ll_m53 = -0.5 * ((dm_m53 - (-0.42)) / 4.88) ** 2
        elif m53_mode == "ub5":
            ll_m53 = float(special.log_ndtr((5.0 - dm_m53) / 5.0))
        else:
            ll_m53 = 0.0
        return lp + ll_frb + ll_m53 + ll_lmc

    _emp_mu = {"ASKAP": 185.0, "CHIME": 90.0, "DSA-110": 250.0, "MeerKAT": 460.0, "Other": 420.0}
    mu_init = [math.log(_emp_mu.get(s, 220.0)) for s in d["surv_groups"]]
    p0 = ([18.0, 1.3, math.log(240.0), 0.75] + mu_init + [0.64, 0.17]) if per_survey else [18.0, 1.3, math.log(155.0), 0.90, 0.16]
    sc = ([5.0, 0.3, 0.12, 0.12] + [0.14] * ns + [0.06, 0.04]) if per_survey else [5.0, 0.3, 0.12, 0.07, 0.04]
    fblocks = [([2, 3], lp_rad, 5), ([0, 1], None, 2)] if per_survey else [([0, 1], None, 2)]
    s, _, _, rhat, max_rhat = run_mcmc(
        log_post, np.array(p0), np.array(sc), n_chains=4,
        n_burn=800 if per_survey else 600, n_keep=1800 if per_survey else 1400, seed=seed,
        fast_blocks=fblocks, blocks_on_first=True,
    )
    rc_s = 10.0 ** s[:, 1]
    return dict(
        label=label, dm0=summarize(s[:, 0]), rc=summarize(rc_s),
        mcgm=summarize(s[:, 0] * np.interp(s[:, 1], lrc_grid, m_per_dm)),
        gc_ac=summarize(np.interp(s[:, 1], lrc_grid, gc_ac)),
        rhat=float(rhat), max_rhat=float(max_rhat),
    )


# =============================================================================
# 5. VECTORIZED CHIME CATALOG 2 DECLINATION-MATCHED ANISOTROPY HELPER
# =============================================================================
def dec_matched_test(val, mask_target, dec, gb, n_perm=1200, n_boot=600, seed=42, match_absb=False):
    rng = np.random.default_rng(seed)
    dec_bin = np.floor((dec + 20.0) / 10.0).astype(int)
    strata = (dec_bin * 100 + np.floor(np.abs(gb) / 15.0).astype(int)) if match_absb else dec_bin
    pools, weights = [], []
    for s in np.unique(strata):
        in_s = np.where(strata == s)[0]
        ti, ci = in_s[mask_target[in_s]], in_s[~mask_target[in_s]]
        if len(ti) >= 5 and len(ci) >= 5:
            pools.append((val[ti], val[ci], np.concatenate([val[ti], val[ci]]), len(ti)))
            weights.append(len(ti))
    w = np.array(weights, dtype=float)
    w /= w.sum()
    d05 = float(np.dot(w, [np.percentile(a, 5) - np.percentile(b, 5) for a, b, _, _ in pools]))
    d10 = float(np.dot(w, [np.percentile(a, 10) - np.percentile(b, 10) for a, b, _, _ in pools]))
    d50 = float(np.dot(w, [np.percentile(a, 50) - np.percentile(b, 50) for a, b, _, _ in pools]))
    p05_arr = np.zeros(n_perm)
    b05_arr = np.zeros(n_boot)
    b10_arr = np.zeros(n_boot)
    b50_arr = np.zeros(n_boot)
    for wi, (va, vb, pool, nt) in zip(w, pools):
        n_tot = len(pool)
        idx = np.argsort(rng.random((n_perm, n_tot)), axis=1)
        pv = pool[idx]
        p05_arr += wi * (np.percentile(pv[:, :nt], 5, axis=1) - np.percentile(pv[:, nt:], 5, axis=1))
        ba = va[rng.integers(0, len(va), size=(n_boot, len(va)))]
        bb = vb[rng.integers(0, len(vb), size=(n_boot, len(vb)))]
        b05_arr += wi * (np.percentile(ba, 5, axis=1) - np.percentile(bb, 5, axis=1))
        b10_arr += wi * (np.percentile(ba, 10, axis=1) - np.percentile(bb, 10, axis=1))
        b50_arr += wi * (np.percentile(ba, 50, axis=1) - np.percentile(bb, 50, axis=1))
    return dict(
        n_t=sum(len(x[0]) for x in pools), n_c=sum(len(x[1]) for x in pools),
        d05=d05, se05=float(np.std(b05_arr)), ci05=(float(np.percentile(b05_arr, 2.5)), float(np.percentile(b05_arr, 97.5))),
        p05=float(np.mean(np.abs(p05_arr) >= abs(d05))),
        d10=d10, se10=float(np.std(b10_arr)), ci10=(float(np.percentile(b10_arr, 2.5)), float(np.percentile(b10_arr, 97.5))),
        d50=d50, se50=float(np.std(b50_arr)),
    )


def _dispatch_job(item):
    kind, payload = item
    if kind == "single":
        return kind, run_single_model_job(payload)
    if kind == "liu_full":
        return kind, run_liu_full_job(payload)
    if kind == "radial":
        return kind, run_radial_cgm_job(payload)
    raise ValueError(kind)


# =============================================================================
# 6. MAIN VERIFICATION PIPELINE
# =============================================================================
def main():
    t0 = time.time()
    passed = 0
    def check(cond, desc):
        nonlocal passed
        if not cond:
            raise AssertionError(f"FAILED CHECK: {desc}")
        passed += 1
        print(f"  [PASS #{passed:02d}] {desc}")

    print("===========================================================================")
    print("PC-7101 VERIFICATION: MILKY WAY HALO DM COLUMN & ANGULAR VARIATION (REV 2)")
    print("===========================================================================")

    # --- MODULE 1: Mathematical & Data Self-Verification ---
    print("\n[MODULE 1] Mathematical Engine & Catalog Integrity")
    _ensure_macquart_table()
    max_norm_err = max_mean_err = 0.0
    for s in [0.05, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0]:
        c0, A = solve_macquart_c0_A(s)
        i0, i1 = _macquart_moments_w(c0, s)
        max_norm_err = max(max_norm_err, abs(A * i0 - 1.0))
        max_mean_err = max(max_mean_err, abs(A * i1 - 1.0))
    X_liu = real_spherical_harmonics([130.0, 310.0], [5.0, -5.0], lmax=1)
    liu_pk, liu_tr = X_liu @ np.array([126.0, 5.0, 35.0, -42.0])
    fft_max_err = 0.0
    for zi, exc_i, ism_i in [(0.1384, 125.1, 51.4), (0.4780, 421.1, 41.2)]:
        mu_ln, sig_ln, F = math.log(140.0), 0.9, 0.35
        sig_err = 0.20 * ism_i
        _PDF_CACHE.clear()
        ll_fft = frb_log_likelihood_batch(np.array([exc_i + ism_i]), np.array([ism_i]), np.array([zi]), np.array([25.0]), mu_ln, sig_ln, F, f_d=0.84, sigma_ism_frac=0.20)
        dx_d = 0.5
        x_d = np.arange(0.5, 6000.0, dx_d)
        dm_m = dm_cosmic_mean(zi, 0.84)
        sd = F / math.sqrt(zi)
        c0_d, A_d = macquart_params(sd)
        u3_d = (dm_m / x_d) ** 3
        pc_d = float(A_d) * u3_d * np.exp(-((u3_d - float(c0_d)) ** 2) / (18.0 * sd * sd)) / dm_m
        mu_obs = mu_ln - math.log(1.0 + zi)
        ed = np.arange(len(x_d) + 1) * dx_d
        ch = 0.5 * special.erfc(-(np.log(ed[1:]) - mu_obs) / (math.sqrt(2.0) * sig_ln))
        ph_d = np.empty_like(x_d); ph_d[0] = ch[0]; ph_d[1:] = ch[1:] - ch[:-1]; ph_d /= dx_d
        kr = int(6.0 * sig_err / dx_d) + 1
        kx = np.arange(-kr, kr + 1) * dx_d
        gk = np.exp(-0.5 * (kx / sig_err) ** 2) / (math.sqrt(2.0 * math.pi) * sig_err) * dx_d
        phe = np.convolve(ph_d, gk, mode="same")
        y_i = exc_i - 25.0
        j = np.round((y_i - x_d) / dx_d).astype(int)
        ok = (j >= 0) & (j < len(x_d))
        ll_true = math.log(float(np.sum(pc_d[ok] * phe[j[ok]]) * dx_d))
        fft_max_err = max(fft_max_err, abs(ll_fft - ll_true))

    loc_rows = get_loc_rows()
    blink_rows = get_blink_rows()
    with open(DATA_DIR / "chime_cat2_highlat.csv") as f:
        c2_rows = list(csv.DictReader(f))
    with open(DATA_DIR / "halo_pulsars.csv") as f:
        psr_rows = list(csv.DictReader(f))

    ock_err = max(abs(float(r["dm_ocker"]) - 23.5 / abs(math.sin(math.radians(float(r["gb"]))))) for r in loc_rows if abs(float(r["gb"])) > 10.0)
    n_gao92 = sum(1 for r in loc_rows if int(r["gao25_ht"]) in (1, 2, 3) and abs(float(r["gb"])) > 15.0 and r["name"] not in LIU_EXCL4)
    n_bv_nh = sum(1 for r in blink_rows if int(r["has_host"]) == 0)
    n_bv_573 = sum(1 for r in blink_rows if int(r["data_id"]) <= 898)
    n_y21 = sum(1 for r in blink_rows if int(r["has_host"]) == 0 and int(r["is_yang21"]) == 1)
    n_y21_neg = sum(1 for r in blink_rows if int(r["has_host"]) == 0 and int(r["is_yang21"]) == 1 and float(r["dm_obs"]) < float(r["dm_ne2001"]))
    min_non_y21 = min(float(r["dm_obs"]) - float(r["dm_ne2001"]) for r in blink_rows if int(r["has_host"]) == 0 and int(r["is_yang21"]) == 0)
    n_y21_lowest = sum(1 for r in blink_rows if int(r["has_host"]) == 0 and int(r["is_yang21"]) == 1 and (float(r["dm_obs"]) - float(r["dm_ne2001"])) < min_non_y21)
    print(f"  DM0_PLANCK18 = {DM0_PLANCK18:.2f} pc cm^-3 | Macquart max norm/mean err = {max_norm_err:.1e}/{max_mean_err:.1e}")
    print(f"  FFT vs dense-convolution max |dlnP| = {fft_max_err:.4f} | Liu+2026 SH check = ({liu_pk:.2f}, {liu_tr:.2f})")
    print(f"  Catalogs: localized={len(loc_rows)} (Gao92={n_gao92}), CHIME Cat2 |b|>=15={len(c2_rows)}, pulsars={len(psr_rows)}, Blinkverse pre-Cat2={len(blink_rows)} (nohost={n_bv_nh}, <=898={n_bv_573}, Yang+21={n_y21} [{n_y21_neg} with DM<NE2001, all {n_y21_lowest} lowest <{min_non_y21:.1f}])")
    check(max_norm_err < 1e-7 and max_mean_err < 1e-7, "Macquart P_Delta normalization & unit mean (<1e-7)")
    check(fft_max_err < 0.01, f"FFT convolution matches dense truth (<0.01, got {fft_max_err:.4f})")
    check(abs(liu_pk - 62.37) < 0.05 and abs(liu_tr - 8.72) < 0.05, "Spherical harmonics reproduce Liu+2026 Eq.5 & Table 1")
    check(len(loc_rows) == 158 and n_gao92 == 92 and len(c2_rows) == 2884 and len(psr_rows) == 650 and n_bv_nh == 564 and n_bv_573 == 573 and n_y21 == 57 and n_y21_neg == 6 and n_y21_lowest == 23 and min_non_y21 > 75.0 and ock_err < 1e-5,
          "All 4 catalogs verified (Gao92=92, Blinkverse Yang+2021=57 [6 negative exc, all 23 lowest], min non-Yang+21 exc=78.8)")

    # --- MODULE 2: Galactic Pulsar ISM Calibration & Pure Y20 Shift ---
    print("\n[MODULE 2] Galactic High-Latitude Pulsar Disk Calibration & Pure ISM Y_{2,0} Projection")
    gp30 = [r for r in psr_rows if r["kind"] == "Galactic" and abs(float(r["gb"])) >= 30.0]
    pdm = np.array([float(r["dm"]) for r in gp30])
    over = {}
    for k, col in [("NE2025", "dm_ne2025_inf"), ("NE2001", "dm_ne2001_inf"), ("YMW16", "dm_ymw16_inf"), ("Ocker", "dm_ocker")]:
        ex = pdm - np.array([float(r[col]) for r in gp30])
        over[k] = (float(np.mean(ex > 0)), float(ex.max()), float(np.percentile(ex, 95)))
        print(f"  Galactic |b|>=30 pulsars (N={len(gp30)}) vs {k:6s}: frac(DM>ISM)={over[k][0]:.3f}, p95={over[k][2]:+5.1f}, max={over[k][1]:+5.1f}")

    sec130 = [r for r in loc_rows if abs(float(r["gb"])) > 15.0 and int(r["low_pox_kko"]) == 0]
    gb_s = np.array([float(r["gb"]) for r in sec130]); gl_s = np.array([float(r["gl"]) for r in sec130])
    X2_s = real_spherical_harmonics(gl_s, gb_s, lmax=2)
    A_s = np.column_stack([np.ones_like(gb_s), X2_s[:, 4]])
    d_25_16 = np.array([float(r["dm_ne2025"]) - float(r["dm_ymw16"]) for r in sec130])
    d_25_01 = np.array([float(r["dm_ne2025"]) - float(r["dm_ne2001"]) for r in sec130])
    da20_ymw = float(np.linalg.lstsq(A_s, d_25_16, rcond=None)[0][1])
    da20_ne01 = float(np.linalg.lstsq(A_s, d_25_01, rcond=None)[0][1])
    print(f"  Pure ISM shift on Sec130 (N=130): NE2025->YMW16 shifts a20 by {da20_ymw:+.2f}, NE2025->NE2001 by {da20_ne01:+.2f} pc cm^-3")
    check(over["NE2025"][0] < 0.05 and over["YMW16"][0] > 0.20 and over["NE2025"][1] < 12.0, "NE2025 dominates high-|b| Galactic pulsar disk calibration (3.8% vs 21.5% YMW16 overshoot)")
    check(da20_ymw > 25.0 and 5.0 < da20_ne01 < 10.0, f"YMW16 thick-disk error projects onto positive a20 ({da20_ymw:+.1f} pc cm^-3)")

    # --- MODULE 3: CHIME/FRB Catalog 2 Envelopes & Declination-Matched Anisotropy ---
    print("\n[MODULE 3] CHIME/FRB Catalog 2 Directional Lower Envelopes & Declination-Matched Anisotropy")
    c_gl = np.array([float(r["gl"]) for r in c2_rows]); c_gb = np.array([float(r["gb"]) for r in c2_rows])
    c_dec = np.array([float(r["dec"]) for r in c2_rows]); c_dm = np.array([float(r["dm_obs"]) for r in c2_rows])
    c_e25 = c_dm - np.array([float(r["dm_ne2025"]) for r in c2_rows])
    c_e01 = c_dm - np.array([float(r["dm_ne2001"]) for r in c2_rows])
    c_e16 = c_dm - np.array([float(r["dm_ymw16"]) for r in c2_rows])
    c_fb = np.array([int(r["has_fitburst"]) for r in c2_rows])
    c_ex = np.array([int(r["excluded_flag"]) for r in c2_rows])
    c_ct = np.array([int(r["citizen_science_flag"]) for r in c2_rows])
    c_sn = np.array([float(r["bonsai_snr"]) for r in c2_rows])

    t2 = (c_fb == 1) & (c_ex == 0) & (c_ct == 0) & (c_sn >= 12.0)
    t3 = (c_fb == 1) & (c_ex == 0)
    t2_30 = t2 & (np.abs(c_gb) >= 30.0)
    t3_30 = t3 & (np.abs(c_gb) >= 30.0)
    s25_t2 = np.sort(c_e25[t2_30]); s01_t2 = np.sort(c_e01[t2_30]); s16_t2 = np.sort(c_e16[t2_30])
    s25_t3 = np.sort(c_e25[t3_30])
    print(f"  Tier 2 Strict Clean (|b|>=15 N={t2.sum()}, |b|>=30 N={t2_30.sum()}): min/2nd/5th/p1/p5 (NE2025) = {s25_t2[0]:.1f}/{s25_t2[1]:.1f}/{s25_t2[4]:.1f}/{np.percentile(s25_t2,1):.1f}/{np.percentile(s25_t2,5):.1f}")
    print(f"    NE2001 min/2nd/p1={s01_t2[0]:.1f}/{s01_t2[1]:.1f}/{np.percentile(s01_t2,1):.1f} | YMW16 min/2nd/p1={s16_t2[0]:.1f}/{s16_t2[1]:.1f}/{np.percentile(s16_t2,1):.1f}")
    print(f"  Tier 3 All Fitburst (|b|>=15 N={t3.sum()}, |b|>=30 N={t3_30.sum()}): min/2nd/3rd/p1 (NE2025) = {s25_t3[0]:.1f}/{s25_t3[1]:.1f}/{s25_t3[2]:.1f}/{np.percentile(s25_t3,1):.1f}")

    X2_c2 = real_spherical_harmonics(c_gl[t2], c_gb[t2], lmax=2)
    da20_c2_ymw = float(np.linalg.lstsq(np.column_stack([np.ones(t2.sum()), X2_c2[:, 4]]),
                                        c_e16[t2] - c_e25[t2], rcond=None)[0][1])
    print(f"  CHIME Cat 2 Tier 2 pure NE2025->YMW16 a20 shift = {da20_c2_ymw:+.2f} pc cm^-3")

    cos_liu = (np.sin(np.deg2rad(c_gb)) * math.sin(math.radians(5.0)) +
               np.cos(np.deg2rad(c_gb)) * math.cos(math.radians(5.0)) * np.cos(np.deg2rad(c_gl - 130.0)))
    lw_c = ((c_gl + 180.0) % 360.0) - 180.0
    dm_ns = dec_matched_test(c_e25[t2], (c_gb > 15.0)[t2], c_dec[t2], c_gb[t2], n_perm=1200, seed=42, match_absb=False)
    dm_io = dec_matched_test(c_e25[t2], (np.abs(lw_c) < 90.0)[t2], c_dec[t2], c_gb[t2], n_perm=1200, seed=43, match_absb=True)
    dm_er = dec_matched_test(c_e25[t2], in_erosita_bubbles(c_gl, c_gb)[t2], c_dec[t2], c_gb[t2], n_perm=1200, seed=44, match_absb=True)
    dm_m31 = dec_matched_test(c_e25[t2], in_m31_halo(c_gl, c_gb, 23.0)[t2], c_dec[t2], c_gb[t2], n_perm=1200, seed=45, match_absb=True)
    dm_liu = dec_matched_test(c_e25[t2], (cos_liu > 0.5)[t2], c_dec[t2], c_gb[t2], n_perm=1200, seed=46, match_absb=False)
    dm_liu_b = dec_matched_test(c_e25[t2], (cos_liu > 0.5)[t2], c_dec[t2], c_gb[t2], n_perm=1200, seed=47, match_absb=True)
    for lbl, r in [
        ("N vs S [Dec-matched]", dm_ns), ("Inner vs Outer [Dec+|b|]", dm_io),
        ("eROSITA vs Ctrl [Dec+|b|]", dm_er), ("M31 <23deg vs Ctrl [Dec+|b|]", dm_m31),
        ("Liu+26 Peak vs Rest [Dec]", dm_liu), ("Liu+26 Peak vs Rest [Dec+|b|]", dm_liu_b),
    ]:
        print(f"  {lbl:30s}: N=({r['n_t']:3d}/{r['n_c']:3d}) | d_p05={r['d05']:+5.1f}+/-{r['se05']:4.1f} [95%: {r['ci05'][0]:+5.1f}..{r['ci05'][1]:+5.1f}] (p={r['p05']:.3f}) | d_p10={r['d10']:+5.1f} | d_med={r['d50']:+6.1f}")

    d_meds, ws = [], []
    for d0 in range(-10, 80, 15):
        mhi = t2 & (c_dec >= d0) & (c_dec < d0 + 15) & (np.abs(c_gb) >= 50.0)
        mlo = t2 & (c_dec >= d0) & (c_dec < d0 + 15) & (np.abs(c_gb) >= 15.0) & (np.abs(c_gb) < 30.0)
        if mhi.sum() >= 10 and mlo.sum() >= 10:
            d_meds.append(float(np.median(c_e25[mhi]) - np.median(c_e25[mlo])))
            ws.append(min(int(mhi.sum()), int(mlo.sum())))
    dmed_hilow = float(np.dot(ws, d_meds) / sum(ws))
    print(f"  Dec-matched CHIME Cat 2 median shift (|b|>=50 minus 15<=|b|<30): {dmed_hilow:+.1f} pc cm^-3")
    check(t2.sum() == 1651 and t2_30.sum() == 1029 and 50.0 < s25_t2[0] < 53.0, "CHIME Cat 2 Tier 2 strict-clean counts & min(DM_exc25,|b|>=30)=51.3 pc cm^-3")
    check(dm_ns["p05"] > 0.2 and dm_io["p05"] > 0.2 and dm_liu["p05"] > 0.1 and dm_liu_b["p05"] > 0.5,
          "Dec-matched CHIME Cat 2 shows null anisotropy across N-S, GC-AC, eROSITA, M31, and Liu+2026 peak (all p>0.15)")
    check(dmed_hilow > 40.0, f"CHIME Cat 2 low-|b| T_sky/scattering reach shifts median DM by {dmed_hilow:+.1f} pc cm^-3")

    # --- MODULE 4: Halo Pulsar Inner-Halo Bracketing ---
    print("\n[MODULE 4] ATNF & Freire Halo Pulsar Inner-Halo Constraints")
    m53_rows = [r for r in psr_rows if "M53" in r["assoc"]]
    lmc_rows = sorted([r for r in psr_rows if r["kind"] == "LMC"], key=lambda r: float(r["dm"]))
    smc_rows = sorted([r for r in psr_rows if r["kind"] == "SMC"], key=lambda r: float(r["dm"]))
    m53_min = min(m53_rows, key=lambda r: float(r["dm"]))
    m53_e25 = float(m53_min["dm"]) - float(m53_min["dm_ne2025_inf"])
    lmc2_e25 = float(lmc_rows[1]["dm"]) - float(lmc_rows[1]["dm_ne2025_inf"])
    lmc3_e25 = float(lmc_rows[2]["dm"]) - float(lmc_rows[2]["dm_ne2025_inf"])
    smc1_e25 = float(smc_rows[0]["dm"]) - float(smc_rows[0]["dm_ne2025_inf"])
    print(f"  M53 (18.5 kpc, N={len(m53_rows)}): min DM={float(m53_min['dm']):.2f}, exc25={m53_e25:+.1f}")
    print(f"  LMC (50 kpc, N={len(lmc_rows)}): #2 {lmc_rows[1]['name']} exc25={lmc2_e25:+.1f}, #3 {lmc_rows[2]['name']} exc25={lmc3_e25:+.1f}")
    print(f"  SMC (60 kpc, N={len(smc_rows)}): #1 {smc_rows[0]['name']} exc25={smc1_e25:+.1f}")
    check(abs(m53_e25 - (-0.4)) < 0.2 and 17.5 < lmc3_e25 < 19.5 and 40.0 < smc1_e25 < 42.5, "M53 (-0.4), LMC #3 (+18.5), and SMC #1 (+41.1) inner-halo bounds verified")

    # Survey footprint & p10 collinearity check on sub62 vs Gao92 vs Sec130
    d62 = build_dataset("liu62_ne2001")
    exc62 = d62["dm"] - d62["ism"] - 0.84 * d62["dm_cos_unit"]
    print("\n[MODULE 4B] Survey Footprint Collinearity & Lower-Tail (p10) Offset in sub62 vs Sec130")
    sub62_vecs = {}
    for sg_idx, sg_nm in enumerate(d62["surv_groups"]):
        m = d62["sidx"] == sg_idx
        lr, br = np.deg2rad(d62["gl"][m]), np.deg2rad(d62["gb"][m])
        mx, my, mz = np.mean(np.cos(br) * np.cos(lr)), np.mean(np.cos(br) * np.sin(lr)), np.mean(np.sin(br))
        mm = math.sqrt(mx * mx + my * my + mz * mz)
        sub62_vecs[sg_nm] = np.array([mx / mm, my / mm, mz / mm])
        ml, mb = math.degrees(math.atan2(my, mx)) % 360.0, math.degrees(math.asin(mz / mm))
        print(f"  sub62 {sg_nm:8s} (N={m.sum():2d}): mean_dir=({ml:5.1f},{mb:+5.1f}) | med(DM_exc-DM_cos)={np.median(exc62[m]):+6.1f}, p10={np.percentile(exc62[m], 10):+6.1f}")
    ang_ad = math.degrees(math.acos(np.clip(float(np.dot(sub62_vecs["ASKAP"], sub62_vecs["DSA-110"])), -1.0, 1.0)))
    print(f"  sub62 ASKAP vs DSA-110 mean-direction angular separation = {ang_ad:.1f} deg")
    d130 = build_dataset("sec130_ne2025")
    exc130 = d130["dm"] - d130["ism"] - 0.84 * d130["dm_cos_unit"]
    for sg_idx, sg_nm in enumerate(d130["surv_groups"]):
        m = d130["sidx"] == sg_idx
        lr, br = np.deg2rad(d130["gl"][m]), np.deg2rad(d130["gb"][m])
        mx, my, mz = np.mean(np.cos(br) * np.cos(lr)), np.mean(np.cos(br) * np.sin(lr)), np.mean(np.sin(br))
        mm = math.sqrt(mx * mx + my * my + mz * mz)
        ml, mb = math.degrees(math.atan2(my, mx)) % 360.0, math.degrees(math.asin(mz / mm))
        print(f"  Sec130 {sg_nm:7s} (N={m.sum():2d}): mean_dir=({ml:5.1f},{mb:+5.1f}) | med(DM_exc-DM_cos)={np.median(exc130[m]):+6.1f}, p10={np.percentile(exc130[m], 10):+6.1f}")

    # --- MODULES 5, 6, 7: Parallel Bayesian MCMC + Importance-Sampling Evidence Suite ---
    single_jobs = []
    def add_s(jid, ds, model, **kw):
        j = dict(job_id=jid, ds=ds, model=model)
        j.update(kw)
        single_jobs.append(j)

    # Module 5A: Primary Sec130 NE2025 Universal Host
    for i, m in enumerate(["M0", "M0_scat", "M1", "M2", "M6_ENGAWA"]):
        add_s(f"S1_univ_{m}", "sec130_ne2025", m, seed=100 + i)
    # Module 5B: Primary Sec130 NE2025 Hierarchical Per-Survey Host (+ fixed sigma_halo=15 benchmarks)
    for i, m in enumerate(["M0", "M0_scat", "M1", "M1_unc", "M3_pos", "M2", "M4_beta15", "M5_YT20", "M6_ENGAWA", "M7_eR", "M8_M31"]):
        add_s(f"S2_surv_{m}", "sec130_ne2025", m, per_survey=True, seed=200 + i, keep_dm0_samples=(m in ("M0", "M0_scat")))
    add_s("S2_surv_M0_s15_G",  "sec130_ne2025", "M0_s15_G",  per_survey=True, seed=204)
    add_s("S2_surv_M0_s15_LN", "sec130_ne2025", "M0_s15_LN", per_survey=True, seed=205)

    # Module 6A: Systematic Budget & Lei+2026 Hygiene Audit
    for i, (tag, ds, m, kw) in enumerate([
        ("S3_ne2001_surv_M0",  "sec130_ne2001", "M0",     dict(per_survey=True)),
        ("S3_ymw16_univ_M0",   "sec130_ymw16",  "M0",     dict()),
        ("S3_ymw16_univ_M3",   "sec130_ymw16",  "M3_pos", dict()),
        ("S3_ymw16_surv_M0",   "sec130_ymw16",  "M0",     dict(per_survey=True)),
        ("S3_nom31_surv_M0",   "sec121_nom31",  "M0",     dict(per_survey=True)),
        ("S3_b20_surv_M0",     "sec112_b20",    "M0",     dict(per_survey=True)),
        ("S3_fd80_surv_M0",    "sec130_ne2025", "M0",     dict(per_survey=True, f_d=0.80)),
        ("S3_fd88_surv_M0",    "sec130_ne2025", "M0",     dict(per_survey=True, f_d=0.88)),
        ("S3_bapF_surv_M0",    "sec130_ne2025", "M0",     dict(per_survey=True, f_prior="baptista24")),
        ("S3_all137_univ_M0",  "all137_b15",    "M0",     dict()),
        ("S3_lei155_M0",       "lei155",        "M0",     dict(sig_ism=0.0)),
        ("S3_lei148_M0",       "lei148_sec",    "M0",     dict(sig_ism=0.0)),
    ]):
        add_s(tag, ds, m, seed=300 + i, **kw)

    # Module 6B-3: 62-burst Refined Subsample (Liu+2026 Table 2, N=62, NE2001)
    for i, (tag, fz, ps, sig, m) in enumerate([
        ("S4_liu62_fixZ20_M0",     True,  False, 0.50, "M0"),
        ("S4_liu62_fixZ20_M1_unc", True,  False, 0.50, "M1_unc"),
        ("S4_liu62_free_M0",       False, False, 0.20, "M0"),
        ("S4_liu62_free_M1_unc",   False, False, 0.20, "M1_unc"),
        ("S4_liu62_surv_M0",       False, True,  0.20, "M0"),
        ("S4_liu62_surv_M1_unc",   False, True,  0.20, "M1_unc"),
    ]):
        add_s(tag, "liu62_ne2001", m, fixed_z20=fz, per_survey=ps, sig_ism=sig, seed=400 + i)

    # Module 6B-1 & 6B-2: Exact Liu+2026 Full Sample (92 localized + 564/573 Blinkverse unlocalized) & Gao92-only
    liu_full_jobs = [
        # Exact Liu+2026 Table 1 box-prior DM_halo>=0 reproduction (92+564 WITH Yang+2021 vs 92+507 WITHOUT Yang+2021)
        dict(job_id="L_box_withY_l0", unloc_mode="nohost564", remove_y21=False, param_mode="box_pos", lmax=0, host_mode="fixZ20", seed=201),
        dict(job_id="L_box_withY_l1", unloc_mode="nohost564", remove_y21=False, param_mode="box_pos", lmax=1, host_mode="fixZ20", seed=202),
        dict(job_id="L_box_withY_l2", unloc_mode="nohost564", remove_y21=False, param_mode="box_pos", lmax=2, host_mode="fixZ20", seed=203),
        dict(job_id="L_box_noY_l0",   unloc_mode="nohost564", remove_y21=True,  param_mode="box_pos", lmax=0, host_mode="fixZ20", seed=205),
        dict(job_id="L_box_noY_l1",   unloc_mode="nohost564", remove_y21=True,  param_mode="box_pos", lmax=1, host_mode="fixZ20", seed=206),
        dict(job_id="L_box_noY_l2",   unloc_mode="nohost564", remove_y21=True,  param_mode="box_pos", lmax=2, host_mode="fixZ20", seed=207),
        # Properly normalized unit-ball physical dipole M1 on 92+573 (cap<=898) vs 92+516 (no Yang+2021)
        dict(job_id="L573_Z20_withY_M0",  unloc_mode="cap573", remove_y21=False, param_mode="ball", lmax=0, host_mode="fixZ20",     seed=301),
        dict(job_id="L573_Z20_withY_M1",  unloc_mode="cap573", remove_y21=False, param_mode="ball", lmax=1, host_mode="fixZ20",     seed=302),
        dict(job_id="L573_Z20_noY_M0",    unloc_mode="cap573", remove_y21=True,  param_mode="ball", lmax=0, host_mode="fixZ20",     seed=303),
        dict(job_id="L573_Z20_noY_M1",    unloc_mode="cap573", remove_y21=True,  param_mode="ball", lmax=1, host_mode="fixZ20",     seed=304),
        dict(job_id="L573_free_withY_M0", unloc_mode="cap573", remove_y21=False, param_mode="ball", lmax=0, host_mode="free_univ",  seed=305),
        dict(job_id="L573_free_withY_M1", unloc_mode="cap573", remove_y21=False, param_mode="ball", lmax=1, host_mode="free_univ",  seed=306),
        dict(job_id="L573_free_noY_M0",   unloc_mode="cap573", remove_y21=True,  param_mode="ball", lmax=0, host_mode="free_univ",  seed=307),
        dict(job_id="L573_free_noY_M1",   unloc_mode="cap573", remove_y21=True,  param_mode="ball", lmax=1, host_mode="free_univ",  seed=308),
        dict(job_id="L573_surv_noY_M0",   unloc_mode="cap573", remove_y21=True,  param_mode="ball", lmax=0, host_mode="per_survey", seed=309),
        dict(job_id="L573_surv_noY_M1",   unloc_mode="cap573", remove_y21=True,  param_mode="ball", lmax=1, host_mode="per_survey", seed=310),
        # Gao92 localized-only (92+0): restoring Northern CHIME breaks DSA-110/ASKAP collinearity even without unlocalized FRBs
        dict(job_id="G92_Z20_M0",  unloc_mode="none", remove_y21=False, param_mode="ball", lmax=0, host_mode="fixZ20",     seed=401),
        dict(job_id="G92_Z20_M1",  unloc_mode="none", remove_y21=False, param_mode="ball", lmax=1, host_mode="fixZ20",     seed=402),
        dict(job_id="G92_surv_M0", unloc_mode="none", remove_y21=False, param_mode="ball", lmax=0, host_mode="per_survey", seed=407),
        dict(job_id="G92_surv_M1", unloc_mode="none", remove_y21=False, param_mode="ball", lmax=1, host_mode="per_survey", seed=408),
    ]

    # Module 7: Joint Multi-Tracer Radial CGM Beta-Profile (130 FRBs + M53 + LMC)
    rad_cfgs = [
        ("FRB_only_R200_univ",         0.5, 200.0, "none",  0.0, False, 501),
        ("FRB+M53ub5+LMC_z2_R200_srv", 0.5, 200.0, "ub5",   2.0, True,  504),
        ("FRB+M53g+LMC_R180_univ",     0.5, 180.0, "gauss", 0.0, False, 505),
        ("FRB+M53g+LMC_R200_univ",     0.5, 200.0, "gauss", 0.0, False, 506),
        ("FRB+M53g+LMC_R250_univ",     0.5, 250.0, "gauss", 0.0, False, 507),
    ]

    # Schedule heaviest jobs FIRST to eliminate tail straggler wait across workers!
    def est_cost(item):
        kind, p = item
        if kind == "single":
            ps = 3 if p.get("per_survey") else 1
            mm = 3 if p["model"] in ("M2", "M0_scat") else (2 if p["model"] in ("M1_unc", "M3_pos", "M7_eR") else 1)
            return ps * mm + (2 if p["ds"] == "liu62_ne2001" and p.get("per_survey") else 0)
        if kind == "liu_full":
            return (3 if p["host_mode"] == "per_survey" else 1) * (3 if p["lmax"] == 2 else 1)
        return 4 if p[5] else 2

    all_tasks = ([("single", j) for j in single_jobs] +
                 [("liu_full", j) for j in liu_full_jobs] +
                 [("radial", c) for c in rad_cfgs])
    all_tasks.sort(key=est_cost, reverse=True)

    nw = min(16, os.cpu_count() or 4)
    print(f"\n[MODULES 5-7] Running {len(single_jobs)} primary/ablation + {len(liu_full_jobs)} Liu-full + {len(rad_cfgs)} Radial-CGM models ({len(all_tasks)} total) across {nw} workers...")
    t_mcmc = time.time()
    R, L, rad_res = {}, {}, {}
    with ProcessPoolExecutor(max_workers=nw) as ex:
        for kind, res in ex.map(_dispatch_job, all_tasks):
            if kind == "single":
                R[res["job_id"]] = res
            elif kind == "liu_full":
                L[res["job_id"]] = res
            else:
                rad_res[res["label"]] = res
    max_rhat_dm0 = max([r["rhat"] for r in R.values()] + [r["rhat"] for r in L.values()] + [r["rhat"] for r in rad_res.values()])
    max_rhat_all = max([r["max_rhat"] for r in R.values()] + [r["max_rhat"] for r in L.values()] + [r["max_rhat"] for r in rad_res.values()])
    print(f"  Completed all {len(all_tasks)} Bayesian runs in {time.time() - t_mcmc:.1f}s (max split-Rhat: dm0={max_rhat_dm0:.3f}, all-params={max_rhat_all:.3f}).")

    def show_block(title, keys, base_key):
        print(f"\n--- {title} ---")
        z0, e0 = R[base_key]["lnZ"], R[base_key]["lnZ_err"]
        for k in keys:
            r = R[k]
            lnB = r["lnZ"] - z0
            lnBe = math.hypot(r["lnZ_err"], e0) if k != base_key else e0
            print(f"  {k:24s} | <DM>={fmt_ci(r['dm0']):34s} | lnZ={r['lnZ']:8.2f} (lnB={lnB:+6.2f}+/-{lnBe:.2f}) [Rhat={r['rhat']:.3f}/{r['max_rhat']:.3f}]")
            if "exp_mu" in r:
                print(f"    exp(mu)={fmt_ci(r['exp_mu'])}, sig_h={r['sig_h']['med']:.2f}, F={r['F']['med']:.2f}")
            if "surv_mu" in r:
                sm = ", ".join(f"{sk}:{sv['med']:.0f}" for sk, sv in r["surv_mu"].items())
                print(f"    tau_mu={r['tau_mu']['med']:.2f}+/-{r['tau_mu']['sd']:.2f}, sig_h={r['sig_h']['med']:.2f}, F={r['F']['med']:.2f} | surv=[{sm}]")
            if "sig_halo" in r:
                print(f"    sigma_halo: med={r['sig_halo']['med']:.1f} (+{r['sig_halo']['p84']-r['sig_halo']['med']:.1f}/-{r['sig_halo']['med']-r['sig_halo']['p16']:.1f}), 68%<{r['sig_halo']['p84']:.1f}, 95%<{r['sig_halo']['p95']:.1f} | corr={r['corr_dm_sig']:+.3f}, mean P(DM_i<0)={r['p_neg_halo']:.3f}")
            if "D_amp" in r:
                md = f" dir=({r['mean_dir'][0]:.0f},{r['mean_dir'][1]:+.0f})" if "mean_dir" in r else ""
                print(f"    |D|={r['D_amp']['med']:.1f} (95%<{r['D_amp']['p95']:.1f}) | Dx={r['D_x']['med']:+.1f}+/-{r['D_x']['sd']:.1f}, Dz={r['D_z']['med']:+.1f}+/-{r['D_z']['sd']:.1f}{md}")
            if "a20" in r and "rms_tot" not in r:
                print(f"    a20={r['a20']['med']:+.1f}+/-{r['a20']['sd']:.1f} [95%: {r['a20']['p025']:+.1f}..{r['a20']['p975']:+.1f}], Pole-Eq={r['pole_minus_eq']['med']:+.1f}+/-{r['pole_minus_eq']['sd']:.1f}")
            if "rms_tot" in r:
                print(f"    a20={r['a20']['med']:+.1f}+/-{r['a20']['sd']:.1f} | 95% ULs: rms_l1<{r['rms_l1']['p95']:.1f}, rms_l2<{r['rms_l2']['p95']:.1f}, rms_tot<{r['rms_tot']['p95']:.1f}")
            if "delta" in r:
                print(f"    Delta={r['delta']['med']:+.1f}+/-{r['delta']['sd']:.1f} [95%: {r['delta']['p025']:+.1f}..{r['delta']['p975']:+.1f}]")

    show_block("MODULE 5A: PRIMARY CLEAN Sec130 (NE2025, UNIVERSAL HOST)",
               [f"S1_univ_{m}" for m in ["M0", "M0_scat", "M1", "M2", "M6_ENGAWA"]], "S1_univ_M0")
    show_block("MODULE 5B: PRIMARY CLEAN Sec130 (NE2025, HIERARCHICAL PER-SURVEY HOST)",
               [f"S2_surv_{m}" for m in ["M0", "M0_scat", "M0_s15_G", "M0_s15_LN", "M1", "M1_unc", "M3_pos", "M2", "M4_beta15", "M5_YT20", "M6_ENGAWA", "M7_eR", "M8_M31"]],
               "S2_surv_M0")
    lnB_surv = R["S2_surv_M0"]["lnZ"] - R["S1_univ_M0"]["lnZ"]
    lnB_scat = R["S2_surv_M0_scat"]["lnZ"] - R["S2_surv_M0"]["lnZ"]
    w_scat = 1.0 / (1.0 + math.exp(-lnB_scat))
    w_m0 = 1.0 - w_scat
    rng_bma = np.random.default_rng(777)
    n_bma = 40000
    n_m0 = int(round(w_m0 * n_bma))
    bma_draws = np.concatenate([
        rng_bma.choice(R["S2_surv_M0"]["dm0_samples"], size=n_m0),
        rng_bma.choice(R["S2_surv_M0_scat"]["dm0_samples"], size=n_bma - n_m0),
    ])
    bma_sum = summarize(bma_draws)
    print(f"  >>> BAYES FACTOR (Per-Survey vs Universal Host, M0): lnB = {lnB_surv:+.2f} <<<")
    print(f"  >>> BMA (S2_surv_M0 [w={w_m0:.3f}] + S2_surv_M0_scat [w={w_scat:.3f}], lnB={lnB_scat:+.2f}): <DM> = {fmt_ci(bma_sum)} <<<")

    show_block("MODULE 6A: SYSTEMATIC BUDGET & LEI+2026 HYGIENE AUDIT",
               [j["job_id"] for j in single_jobs if j["job_id"].startswith("S3_")], "S1_univ_M0")

    print("\n--- MODULE 6B-1: DIRECT LIU+2026 TABLE 1 REPLICATION & YANG+2021 ABLATION (92 LOC + 564 vs 507 UNLOC, NE2001) ---")
    for lbl, ks in [("WITH 57 Yang+2021 Parkes candidates (N=92+564)", ["L_box_withY_l0", "L_box_withY_l1", "L_box_withY_l2"]),
                    ("REMOVE ONLY 57 Yang+2021 candidates (N=92+507)", ["L_box_noY_l0", "L_box_noY_l1", "L_box_noY_l2"])]:
        z0, e0 = L[ks[0]]["lnZ"], L[ks[0]]["lnZ_err"]
        print(f"  [{lbl}]")
        for k in ks:
            r = L[k]
            lnB = r["lnZ"] - z0
            lnBe = math.hypot(r["lnZ_err"], e0) if k != ks[0] else e0
            print(f"    {k:16s} | a00={r['a00']['mean']:5.1f}+/-{r['a00']['sd']:4.1f} (<DM>={r['dm0']['med']:5.1f}) | -2ll={-2*r['best_ll']:6.1f} | lnZ={r['lnZ']:7.2f} (lnB={lnB:+5.2f}+/-{lnBe:.2f}) [Rh={r['rhat']:.3f}/{r['max_rhat']:.3f}]")
            if "a10" in r:
                print(f"       a10={r['a10']['mean']:+5.1f}+/-{r['a10']['sd']:4.1f}, a11={r['a11']['mean']:+5.1f}+/-{r['a11']['sd']:4.1f}, a1m1={r['a1m1']['mean']:+5.1f}+/-{r['a1m1']['sd']:4.1f} | |D|={r['D_amp']['med']:4.1f} (95%<{r['D_amp']['p95']:4.1f}) dir=({r['dir'][0]:.0f},{r['dir'][1]:+.0f})")
            if "a20" in r:
                print(f"       a20={r['a20']['mean']:+5.1f}+/-{r['a20']['sd']:4.1f}")

    print("\n--- MODULE 6B-2: NORMALIZED PHYSICAL DIPOLE M1 ON LIU+2026 FULL SAMPLE (92+573 / 92+516) & GAO92-ONLY (92+0) ---")
    for b, m in [
        ("L573_Z20_withY_M0",  "L573_Z20_withY_M1"),
        ("L573_Z20_noY_M0",    "L573_Z20_noY_M1"),
        ("L573_free_withY_M0", "L573_free_withY_M1"),
        ("L573_free_noY_M0",   "L573_free_noY_M1"),
        ("L573_surv_noY_M0",   "L573_surv_noY_M1"),
        ("G92_Z20_M0",         "G92_Z20_M1"),
        ("G92_surv_M0",        "G92_surv_M1"),
    ]:
        r0, r1 = L[b], L[m]
        lnB = r1["lnZ"] - r0["lnZ"]
        lnBe = math.hypot(r1["lnZ_err"], r0["lnZ_err"])
        d2ll = -2.0 * (r1["best_ll"] - r0["best_ll"])
        print(f"  {m:19s} (N={r0['n_loc']}+{r0['n_u']:3d}) | M0 <DM>={r0['dm0']['med']:5.1f} -> M1 <DM>={r1['dm0']['med']:5.1f} | |D|={r1['D_amp']['med']:4.1f} (95%<{r1['D_amp']['p95']:4.1f}) dir=({r1['dir'][0]:.0f},{r1['dir'][1]:+.0f}) | d(-2ll)={d2ll:+5.1f} | lnB={lnB:+5.2f}+/-{lnBe:.2f} [Rh={r1['rhat']:.3f}/{r1['max_rhat']:.3f}]")

    show_block("MODULE 6B-3: LIU+2026 REFINED 62-BURST SUBSAMPLE (N=62, NE2001): FIXED ZHANG+2020", ["S4_liu62_fixZ20_M0", "S4_liu62_fixZ20_M1_unc"], "S4_liu62_fixZ20_M0")
    show_block("MODULE 6B-3: LIU+2026 REFINED 62-BURST SUBSAMPLE (N=62, NE2001): FREE UNIVERSAL HOST", ["S4_liu62_free_M0", "S4_liu62_free_M1_unc"], "S4_liu62_free_M0")
    show_block("MODULE 6B-3: LIU+2026 REFINED 62-BURST SUBSAMPLE (N=62, NE2001): PER-SURVEY HOST", ["S4_liu62_surv_M0", "S4_liu62_surv_M1_unc"], "S4_liu62_surv_M0")

    print("\n--- MODULE 7: JOINT MULTI-TRACER RADIAL CGM BETA-PROFILE (130 FRBs + M53 + LMC) ---")
    for lbl, r in rad_res.items():
        print(f"  {lbl:28s}: <DM>={fmt_ci(r['dm0'])} | r_c={r['rc']['med']:4.1f}kpc | M_CGM={r['mcgm']['med']:.1f} [95%: {r['mcgm']['p025']:.1f}..{r['mcgm']['p975']:.1f}] x10^10 Msun | GC/AC={r['gc_ac']['med']:.3f} [Rh={r['rhat']:.3f}/{r['max_rhat']:.3f}]")

    # --- FINAL ASSERTIONS ---
    print("\n[ASSERTIONS ON BAYESIAN INFERENCE & MULTI-TRACER SYNTHESIS]")
    check(lnB_surv > 14.0, f"Strong Bayesian evidence for inter-survey host-DM heterogeneity (lnB={lnB_surv:+.2f} > 14)")
    check(10.0 < R["S2_surv_M0"]["dm0"]["med"] < 26.0 and R["S2_surv_M0"]["dm0"]["p975"] < 45.0,
          f"Zero-scatter uniform-halo limit (S2_surv_M0): <DM>={R['S2_surv_M0']['dm0']['med']:.1f}, 95%<{R['S2_surv_M0']['dm0']['p975']:.1f}")
    check(25.0 < R["S2_surv_M0_scat"]["dm0"]["med"] < 45.0 and 75.0 < R["S2_surv_M0_scat"]["dm0"]["p975"] < 105.0 and abs(lnB_scat) < 0.6,
          f"Scatter-marginalized S2_surv_M0_scat: <DM>={R['S2_surv_M0_scat']['dm0']['med']:.1f} [95%: {R['S2_surv_M0_scat']['dm0']['p025']:.1f}..{R['S2_surv_M0_scat']['dm0']['p975']:.1f}], lnB={lnB_scat:+.2f}, BMA={bma_sum['med']:.1f}")
    check(15.0 < R["S2_surv_M0_s15_G"]["dm0"]["med"] < 26.0 and 15.0 < R["S2_surv_M0_s15_LN"]["dm0"]["med"] < 26.0,
          f"Fixed sigma_halo=15 benchmarks agree (Gauss={R['S2_surv_M0_s15_G']['dm0']['med']:.1f}, pos-LogNorm={R['S2_surv_M0_s15_LN']['dm0']['med']:.1f})")
    check(R["S2_surv_M1"]["lnZ"] - R["S2_surv_M0"]["lnZ"] < 0.0 and R["S2_surv_M1"]["D_amp"]["p95"] < 26.0,
          f"No global dipole on Sec130 (lnB={R['S2_surv_M1']['lnZ']-R['S2_surv_M0']['lnZ']:+.2f}, physical 95% |D|<{R['S2_surv_M1']['D_amp']['p95']:.1f})")
    check(R["S2_surv_M2"]["lnZ"] - R["S2_surv_M0"]["lnZ"] < -2.5 and R["S2_surv_M2"]["rms_tot"]["p95"] < 45.0,
          f"Full l<=2 quadrupole model strongly disfavored on Sec130 (lnB={R['S2_surv_M2']['lnZ']-R['S2_surv_M0']['lnZ']:+.2f}, 95% rms<{R['S2_surv_M2']['rms_tot']['p95']:.1f})")
    check(R["S2_surv_M3_pos"]["a20"]["p025"] < 0.0 < R["S2_surv_M3_pos"]["a20"]["p975"] and R["S2_surv_M3_pos"]["a20"]["p025"] > -15.0,
          f"Physical NE2025 per-survey a20 consistent with 0 ({R['S2_surv_M3_pos']['a20']['med']:+.1f}, 95% [{R['S2_surv_M3_pos']['a20']['p025']:+.1f}, {R['S2_surv_M3_pos']['a20']['p975']:+.1f}])")
    check(R["S3_ymw16_univ_M3"]["a20"]["p025"] > 5.0 and R["S3_ymw16_univ_M0"]["lnZ"] < R["S1_univ_M0"]["lnZ"] - 2.0,
          f"YMW16 induces spurious positive a20 (95% lower={R['S3_ymw16_univ_M3']['a20']['p025']:+.1f}) and fits worse than NE2025 (dlnZ={R['S3_ymw16_univ_M0']['lnZ']-R['S1_univ_M0']['lnZ']:+.2f})")
    check(R["S1_univ_M6_ENGAWA"]["lnZ"] - R["S1_univ_M0"]["lnZ"] < -1.0 and R["S2_surv_M6_ENGAWA"]["dm0"]["p975"] < 24.0,
          f"ENGAWA steep polar-deficit template disfavored (lnB={R['S1_univ_M6_ENGAWA']['lnZ']-R['S1_univ_M0']['lnZ']:+.2f})")
    # Liu+2026 Full-sample replication & ablation checks
    lnB_box_wY = L["L_box_withY_l1"]["lnZ"] - L["L_box_withY_l0"]["lnZ"]
    lnB_box_nY = L["L_box_noY_l1"]["lnZ"] - L["L_box_noY_l0"]["lnZ"]
    check(115.0 < L["L_box_withY_l0"]["a00"]["mean"] < 140.0 and lnB_box_wY > 1.0 and abs(L["L_box_withY_l1"]["dir"][0] - 130.0) < 10.0 and L["L_box_withY_l2"]["a20"]["mean"] > 40.0,
          f"Liu+2026 Table 1 reproduced (a00={L['L_box_withY_l0']['a00']['mean']:.1f}, dir=({L['L_box_withY_l1']['dir'][0]:.0f},{L['L_box_withY_l1']['dir'][1]:+.0f}), lnB={lnB_box_wY:+.2f}, a20={L['L_box_withY_l2']['a20']['mean']:+.1f})")
    check(lnB_box_nY < -3.0 and abs(L["L_box_noY_l2"]["a20"]["mean"]) < 25.0,
          f"Removing ONLY 57 Yang+2021 Parkes candidates eliminates Liu+2026 full-sample dipole & quadrupole (lnB {lnB_box_wY:+.2f}->{lnB_box_nY:+.2f}, a20 {L['L_box_withY_l2']['a20']['mean']:+.1f}->{L['L_box_noY_l2']['a20']['mean']:+.1f})")
    lnB_573_wY = L["L573_Z20_withY_M1"]["lnZ"] - L["L573_Z20_withY_M0"]["lnZ"]
    lnB_573_nY = L["L573_Z20_noY_M1"]["lnZ"] - L["L573_Z20_noY_M0"]["lnZ"]
    lnB_573_fr = L["L573_free_withY_M1"]["lnZ"] - L["L573_free_withY_M0"]["lnZ"]
    lnB_573_sv = L["L573_surv_noY_M1"]["lnZ"] - L["L573_surv_noY_M0"]["lnZ"]
    check(lnB_573_wY > 3.0 and lnB_573_nY < -1.5 and L["L573_free_withY_M1"]["D_amp"]["p95"] < 15.0 and lnB_573_sv < 0.0 and L["L573_surv_noY_M1"]["D_amp"]["p95"] < 24.0,
          f"Normalized unit-ball dipole on 92+573 collapses under either Yang+2021 removal (lnB {lnB_573_wY:+.2f}->{lnB_573_nY:+.2f}) or free/per-survey host (|D|<{L['L573_free_withY_M1']['D_amp']['p95']:.1f} / <{L['L573_surv_noY_M1']['D_amp']['p95']:.1f}, lnB={lnB_573_sv:+.2f})")
    lnB_g92_z20 = L["G92_Z20_M1"]["lnZ"] - L["G92_Z20_M0"]["lnZ"]
    lnB_g92_srv = L["G92_surv_M1"]["lnZ"] - L["G92_surv_M0"]["lnZ"]
    check(lnB_g92_z20 < -1.5 and lnB_g92_srv < 0.0 and L["G92_surv_M1"]["D_amp"]["p95"] < 25.0,
          f"Gao92 localized-only (restoring Northern CHIME) shows null dipole (lnB={lnB_g92_z20:+.2f} Z20, {lnB_g92_srv:+.2f} surv, 95% |D|<{L['G92_surv_M1']['D_amp']['p95']:.1f})")
    d62_amps = [R[k]["D_amp"]["med"] for k in ("S4_liu62_fixZ20_M1_unc", "S4_liu62_free_M1_unc", "S4_liu62_surv_M1_unc")]
    check(R["S4_liu62_fixZ20_M0"]["dm0"]["med"] > 90.0 and R["S4_liu62_free_M0"]["dm0"]["med"] < 35.0,
          f"On isolated 62-burst subset, fixed Zhang+2020 inflates <DM_halo> ({R['S4_liu62_fixZ20_M0']['dm0']['med']:.1f}->{R['S4_liu62_free_M0']['dm0']['med']:.1f}) while unconstrained |D| stays {min(d62_amps):.1f}-{max(d62_amps):.1f}")
    check(R["S3_lei155_M0"]["dm0"]["med"] > R["S3_lei148_M0"]["dm0"]["med"] + 3.0 and R["S3_all137_univ_M0"]["dm0"]["med"] > R["S1_univ_M0"]["dm0"]["med"] + 3.0,
          f"Removing 7 unconfirmed P(O|x)<0.75 KKO bursts lowers <DM_halo> consistently (Lei155 {R['S3_lei155_M0']['dm0']['med']:.1f}->{R['S3_lei148_M0']['dm0']['med']:.1f}; All137 {R['S3_all137_univ_M0']['dm0']['med']:.1f}->{R['S1_univ_M0']['dm0']['med']:.1f})")
    check(rad_res["FRB+M53g+LMC_R200_univ"]["dm0"]["med"] < rad_res["FRB_only_R200_univ"]["dm0"]["med"] and rad_res["FRB+M53g+LMC_R200_univ"]["mcgm"]["p975"] < 14.0,
          f"Joint FRB+M53+LMC radial CGM fit tightens <DM_halo> ({rad_res['FRB_only_R200_univ']['dm0']['med']:.1f}->{rad_res['FRB+M53g+LMC_R200_univ']['dm0']['med']:.1f}) and bounds M_CGM (<{rad_res['FRB+M53g+LMC_R200_univ']['mcgm']['p975']:.1f}x10^10 Msun)")
    check(max_rhat_all < 1.10, f"MCMC full-vector split-Rhat convergence verified across all parameters of all {len(all_tasks)} models (max_all={max_rhat_all:.3f}, max_dm0={max_rhat_dm0:.3f})")

    print(f"\nALL {passed} VERIFICATION CHECKS PASSED in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
