#!/usr/bin/env python3
"""Self-contained offline verification script for Physics Commons problem PC-002771:
  "Hemispherical power asymmetry and dipolar modulation of the cosmic microwave background"

Dependencies: Python 3 standard library, numpy, and scipy ONLY (zero network access).
Inputs: pc2771_data.npz and DATA_PROVENANCE.json in the same directory as this script.

Reproduces every analytical theorem, Monte Carlo verification, and real-data audit
reported in SOLUTION.md from strictly raw/preprocessed public Planck PR3, Planck PR4 (NPIPE),
and WMAP-9 observational data, with independent cross-checks and explicit assertions.
Exits 0 on complete verification.
"""
import os
for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import json
import time
import hashlib
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.special import erfc, hyp1f1, gammaln, eval_legendre, roots_legendre
from scipy.optimize import brentq, minimize
from scipy.linalg import eigh_tridiagonal


# =============================================================================
# 0. Self-Contained HEALPix, Batched Spin-0 / Spin-2 SHT, Wigner-3j & BipoSH Engine
# =============================================================================

_RING_INFO_CACHE = {}
_SPIN0_BASIS_CACHE = {}
_SPIN0_BASIS_F32_CACHE = {}
_SPIN2_BASIS_CACHE = {}
_LOG_FACT = gammaln(np.arange(1000, dtype=np.float64) + 1.0)


def ring_info(nside):
    if nside in _RING_INFO_CACHE:
        return _RING_INFO_CACHE[nside]
    nrings = 4 * nside - 1
    start_pix = np.empty(nrings, dtype=np.int64)
    n_phi = np.empty(nrings, dtype=np.int64)
    cos_theta = np.empty(nrings, dtype=np.float64)
    phi0 = np.empty(nrings, dtype=np.float64)
    cur = 0
    for i in range(1, nrings + 1):
        r = i - 1
        start_pix[r] = cur
        if i < nside:
            np_r = 4 * i
            ct = 1.0 - (i * i) / (3.0 * nside * nside)
            p0 = np.pi / (4.0 * i)
        elif i <= 3 * nside:
            np_r = 4 * nside
            ct = (4.0 / 3.0) - (2.0 * i) / (3.0 * nside)
            s = (i - nside + 1) & 1
            p0 = np.pi / (4.0 * nside) * s
        else:
            ip = 4 * nside - i
            np_r = 4 * ip
            ct = -(1.0 - (ip * ip) / (3.0 * nside * nside))
            p0 = np.pi / (4.0 * ip)
        n_phi[r] = np_r
        cos_theta[r] = ct
        phi0[r] = p0
        cur += np_r
    assert cur == 12 * nside * nside
    res = (start_pix, n_phi, cos_theta, phi0)
    _RING_INFO_CACHE[nside] = res
    return res


def pix2vec_ring(nside):
    npix = 12 * nside * nside
    start_pix, n_phi, cos_theta, phi0 = ring_info(nside)
    x = np.empty(npix, dtype=np.float64)
    y = np.empty(npix, dtype=np.float64)
    z = np.empty(npix, dtype=np.float64)
    for r in range(len(start_pix)):
        s = start_pix[r]
        n = n_phi[r]
        ct = cos_theta[r]
        st = np.sqrt(max(0.0, 1.0 - ct * ct))
        phis = phi0[r] + (2.0 * np.pi / n) * np.arange(n, dtype=np.float64)
        x[s:s + n] = st * np.cos(phis)
        y[s:s + n] = st * np.sin(phis)
        z[s:s + n] = ct
    return x, y, z


def vec2lb(v):
    v = np.asarray(v, dtype=np.float64)
    norm = np.linalg.norm(v, axis=-1, keepdims=True)
    u = v / np.where(norm == 0.0, 1.0, norm)
    l = np.degrees(np.arctan2(u[..., 1], u[..., 0])) % 360.0
    b = np.degrees(np.arcsin(np.clip(u[..., 2], -1.0, 1.0)))
    return float(l), float(b)


def lb2vec(l_deg, b_deg):
    l = np.radians(l_deg)
    b = np.radians(b_deg)
    return np.array([np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.sin(b)], dtype=np.float64)


def ang_sep(d1, d2):
    u1 = np.asarray(d1, dtype=np.float64)
    u2 = np.asarray(d2, dtype=np.float64)
    n1 = np.linalg.norm(u1)
    n2 = np.linalg.norm(u2)
    if n1 == 0.0 or n2 == 0.0:
        return float("nan")
    return float(np.degrees(np.arccos(np.clip(np.dot(u1, u2) / (n1 * n2), -1.0, 1.0))))


def alm_index(l, m, lmax):
    return m * (2 * lmax + 1 - m) // 2 + l


def alm_size(lmax):
    return (lmax + 1) * (lmax + 2) // 2


def _compute_ylm_m_north(m, lmax, x_north):
    nx = len(x_north)
    out = np.zeros((lmax - m + 1, nx), dtype=np.float64)
    if m == 0:
        p_mm = np.full(nx, np.sqrt(1.0 / (4.0 * np.pi)), dtype=np.float64)
    else:
        ks = np.arange(1, m + 1, dtype=np.float64)
        log_ratio = np.sum(np.log((2.0 * ks - 1.0) / (2.0 * ks)))
        log_pref = 0.5 * (np.log((2.0 * m + 1.0) / (4.0 * np.pi)) + log_ratio)
        sin_t = np.sqrt(np.clip(1.0 - x_north * x_north, 0.0, 1.0))
        sign = -1.0 if (m % 2 == 1) else 1.0
        safe_sin = np.where(sin_t > 0.0, sin_t, 1e-300)
        log_val = log_pref + m * np.log(safe_sin)
        p_mm = sign * np.where(log_val > -700.0, np.exp(np.clip(log_val, -700.0, 700.0)), 0.0)
    out[0] = p_mm
    if m == lmax:
        return out
    c_prev = np.sqrt(2.0 * m + 3.0)
    p_m1m = x_north * c_prev * p_mm
    out[1] = p_m1m
    p_prev2 = p_mm
    p_prev1 = p_m1m
    for l in range(m + 2, lmax + 1):
        c_curr = np.sqrt((4.0 * l * l - 1.0) / (l * l - m * m))
        p_curr = c_curr * (x_north * p_prev1 - (1.0 / c_prev) * p_prev2)
        out[l - m] = p_curr
        p_prev2, p_prev1, c_prev = p_prev1, p_curr, c_curr
    return out


def _compute_spin2_m_north(m, lmax, x_north):
    lam = _compute_ylm_m_north(m, lmax, x_north)
    lstart = max(2, m)
    nl = lmax - lstart + 1
    nx = len(x_north)
    W = np.zeros((nl, nx), dtype=np.float64)
    X = np.zeros((nl, nx), dtype=np.float64)
    inv_s2 = 1.0 / np.clip(1.0 - x_north * x_north, 1e-300, 1.0)
    for l in range(lstart, lmax + 1):
        il = l - m
        lam_l = lam[il]
        if l > m:
            lam_lm1 = lam[il - 1]
            c_rec = np.sqrt((2.0 * l + 1.0) / (2.0 * l - 1.0) * (l * l - m * m))
        else:
            lam_lm1 = 0.0
            c_rec = 0.0
        dlam = (-l * x_north * lam_l + c_rec * lam_lm1) * inv_s2
        Nl = np.sqrt(float((l - 1) * l * (l + 1) * (l + 2)))
        W[l - lstart] = ((2.0 * m * m * inv_s2 - l * (l + 1)) * lam_l + 2.0 * x_north * dlam) / Nl
        X[l - lstart] = (2.0 * m * (dlam + x_north * inv_s2 * lam_l)) / Nl
    return W, X


def _get_spin0_basis(nside, lmax):
    key = (nside, lmax)
    if key not in _SPIN0_BASIS_CACHE:
        _, _, cos_theta, _ = ring_info(nside)
        mid = (4 * nside - 1) // 2
        x_north = cos_theta[:mid + 1]
        basis = []
        for m in range(lmax + 1):
            lam = _compute_ylm_m_north(m, lmax, x_north)
            # Flush subnormals to zero to prevent x86-64 hardware microcode traps in BLAS DGEMM
            lam = np.where(np.abs(lam) < 1e-150, 0.0, lam)
            basis.append((np.ascontiguousarray(lam[0::2]), np.ascontiguousarray(lam[1::2])))
        _SPIN0_BASIS_CACHE[key] = basis
    return _SPIN0_BASIS_CACHE[key]


def _get_spin2_basis(nside, lmax):
    key = (nside, lmax)
    if key not in _SPIN2_BASIS_CACHE:
        _, _, cos_theta, _ = ring_info(nside)
        mid = (4 * nside - 1) // 2
        x_north = cos_theta[:mid + 1]
        basis = []
        for m in range(lmax + 1):
            lstart = max(2, m)
            W, X = _compute_spin2_m_north(m, lmax, x_north)
            W = np.where(np.abs(W) < 1e-150, 0.0, W)
            X = np.where(np.abs(X) < 1e-150, 0.0, X)
            par0 = (lstart - m) & 1
            ev_k = slice(0 if par0 == 0 else 1, None, 2)
            od_k = slice(1 if par0 == 0 else 0, None, 2)
            basis.append((
                np.ascontiguousarray(W[ev_k]), np.ascontiguousarray(W[od_k]),
                np.ascontiguousarray(X[ev_k]), np.ascontiguousarray(X[od_k]),
                lstart, W.shape[0], par0,
            ))
        _SPIN2_BASIS_CACHE[key] = basis
    return _SPIN2_BASIS_CACHE[key]


def _ring_fft_m_batch(maps, start_pix, n_phi, phi0, lmax, nside):
    K = maps.shape[0]
    nrings = len(start_pix)
    F = np.empty((K, nrings, lmax + 1), dtype=np.complex128)
    m_arr = np.arange(lmax + 1, dtype=np.float64)
    r_eq0 = nside - 1
    r_eq1 = 3 * nside
    n_eq_rings = r_eq1 - r_eq0
    n_eq = 4 * nside
    half_eq = n_eq // 2
    s_eq0 = start_pix[r_eq0]
    s_eq1 = start_pix[r_eq1 - 1] + n_eq
    eq_block = maps[:, s_eq0:s_eq1].reshape(K, n_eq_rings, n_eq)
    spec_eq = np.fft.rfft(eq_block, axis=-1)
    if lmax <= half_eq:
        fm_eq = spec_eq[:, :, :lmax + 1]
    else:
        k = np.arange(lmax + 1) % n_eq
        fm_eq = np.where(
            k[None, None, :] <= half_eq,
            spec_eq[:, :, np.minimum(k, half_eq)],
            np.conj(spec_eq[:, :, np.minimum(n_eq - k, half_eq)]),
        )
    ph_eq = np.exp(-1j * phi0[r_eq0:r_eq1, None] * m_arr[None, :])
    F[:, r_eq0:r_eq1, :] = fm_eq * ph_eq[None, :, :]
    for r in list(range(0, r_eq0)) + list(range(r_eq1, nrings)):
        s = start_pix[r]
        n = n_phi[r]
        spec = np.fft.rfft(maps[:, s:s + n], axis=-1)
        half = n // 2
        if lmax <= half:
            fm = spec[:, :lmax + 1]
        else:
            k = np.arange(lmax + 1) % n
            fm = np.where(
                k[None, :] <= half,
                spec[:, np.minimum(k, half)],
                np.conj(spec[:, np.minimum(n - k, half)]),
            )
        if phi0[r] != 0.0:
            fm = fm * np.exp(-1j * m_arr * phi0[r])[None, :]
        F[:, r, :] = fm
    return F


def _inv_ring_fft_m_batch(F_all, start_pix, n_phi, phi0, lmax, nside):
    K = F_all.shape[0]
    nrings = len(start_pix)
    m_arr = np.arange(lmax + 1, dtype=np.float64)
    out = np.empty((K, 12 * nside * nside), dtype=np.float64)
    r_eq0 = nside - 1
    r_eq1 = 3 * nside
    n_eq_rings = r_eq1 - r_eq0
    n_eq = 4 * nside
    half_eq = n_eq // 2
    s_eq0 = start_pix[r_eq0]
    s_eq1 = start_pix[r_eq1 - 1] + n_eq
    ph_eq = np.exp(1j * phi0[r_eq0:r_eq1, None] * m_arr[None, :])
    fm_eq = F_all[:, r_eq0:r_eq1, :] * ph_eq[None, :, :]
    if lmax <= half_eq:
        spec_eq = np.zeros((K, n_eq_rings, half_eq + 1), dtype=np.complex128)
        spec_eq[:, :, :lmax + 1] = fm_eq
        spec_eq[:, :, 0] = fm_eq[:, :, 0].real
        if lmax == half_eq:
            spec_eq[:, :, half_eq] = 2.0 * fm_eq[:, :, half_eq].real
        eq_maps = np.fft.irfft(spec_eq, n=n_eq, axis=-1) * n_eq
        out[:, s_eq0:s_eq1] = eq_maps.reshape(K, n_eq_rings * n_eq)
    else:
        n_blk = (lmax + n_eq) // n_eq
        M = n_blk * n_eq
        pad = np.zeros((K, n_eq_rings, M), dtype=np.complex128)
        pad[:, :, 1:lmax + 1] = fm_eq[:, :, 1:]
        pos_fold = pad.reshape(K, n_eq_rings, n_blk, n_eq).sum(axis=2)
        neg_idx = (-np.arange(n_eq)) % n_eq
        spec_full = pos_fold + np.conj(pos_fold[:, :, neg_idx])
        spec_full[:, :, 0] += fm_eq[:, :, 0].real
        eq_maps = np.fft.ifft(spec_full, axis=-1).real * n_eq
        out[:, s_eq0:s_eq1] = eq_maps.reshape(K, n_eq_rings * n_eq)
    for r in list(range(0, r_eq0)) + list(range(r_eq1, nrings)):
        s = start_pix[r]
        n = n_phi[r]
        half = n // 2
        fm = F_all[:, r, :]
        if phi0[r] != 0.0:
            fm = fm * np.exp(1j * m_arr * phi0[r])[None, :]
        if lmax <= half:
            spec = np.zeros((K, half + 1), dtype=np.complex128)
            spec[:, :lmax + 1] = fm
            spec[:, 0] = fm[:, 0].real
            if lmax == half:
                spec[:, half] = 2.0 * fm[:, half].real
            out[:, s:s + n] = np.fft.irfft(spec, n=n, axis=-1) * n
        else:
            n_blk = (lmax + n) // n
            M = n_blk * n
            pad = np.zeros((K, M), dtype=np.complex128)
            pad[:, 1:lmax + 1] = fm[:, 1:]
            pos_fold = pad.reshape(K, n_blk, n).sum(axis=1)
            neg_idx = (-np.arange(n)) % n
            spec_full = pos_fold + np.conj(pos_fold[:, neg_idx])
            spec_full[:, 0] += fm[:, 0].real
            out[:, s:s + n] = np.fft.ifft(spec_full, axis=-1).real * n
    return out


def map2alm_spin0_batch(maps_ring, lmax):
    maps_ring = np.atleast_2d(np.asarray(maps_ring, dtype=np.float64))
    K, npix = maps_ring.shape
    nside = int(round(np.sqrt(npix / 12.0)))
    start_pix, n_phi, _, phi0 = ring_info(nside)
    nrings = len(start_pix)
    mid = nrings // 2
    w_pix = 4.0 * np.pi / npix
    basis = _get_spin0_basis(nside, lmax)
    F = _ring_fft_m_batch(maps_ring, start_pix, n_phi, phi0, lmax, nside)
    F_N = F[:, :mid, :]
    F_S = F[:, nrings - 1:mid:-1, :]
    F_even = np.ascontiguousarray(np.concatenate([F_N + F_S, F[:, mid:mid + 1, :]], axis=1).transpose(2, 0, 1))
    F_odd = np.ascontiguousarray(np.concatenate([F_N - F_S, np.zeros((K, 1, lmax + 1), dtype=np.complex128)], axis=1).transpose(2, 0, 1))
    Fe_r, Fe_i = np.ascontiguousarray(F_even.real), np.ascontiguousarray(F_even.imag)
    Fo_r, Fo_i = np.ascontiguousarray(F_odd.real), np.ascontiguousarray(F_odd.imag)
    alms = np.zeros((K, alm_size(lmax)), dtype=np.complex128)
    for m in range(lmax + 1):
        lam_ev, lam_od = basis[m]
        idx0 = alm_index(m, m, lmax)
        nl = lmax - m + 1
        alms[:, idx0:idx0 + nl:2] = w_pix * ((Fe_r[m] @ lam_ev.T) + 1j * (Fe_i[m] @ lam_ev.T))
        if lam_od.shape[0] > 0:
            alms[:, idx0 + 1:idx0 + nl:2] = w_pix * ((Fo_r[m] @ lam_od.T) + 1j * (Fo_i[m] @ lam_od.T))
    return alms


def alm2map_spin0_batch(alms, nside, lmax):
    alms = np.atleast_2d(np.asarray(alms, dtype=np.complex128))
    K = alms.shape[0]
    start_pix, n_phi, _, phi0 = ring_info(nside)
    nrings = len(start_pix)
    mid = nrings // 2
    basis = _get_spin0_basis(nside, lmax)
    F_N = np.zeros((lmax + 1, K, mid + 1), dtype=np.complex128)
    F_S = np.zeros((lmax + 1, K, mid), dtype=np.complex128)
    ar_T = np.ascontiguousarray(alms.real.T)
    ai_T = np.ascontiguousarray(alms.imag.T)
    for m in range(lmax + 1):
        lam_ev, lam_od = basis[m]
        idx0 = alm_index(m, m, lmax)
        nl = lmax - m + 1
        aev_r = np.ascontiguousarray(ar_T[idx0:idx0 + nl:2].T)
        aev_i = np.ascontiguousarray(ai_T[idx0:idx0 + nl:2].T)
        ev = (aev_r @ lam_ev) + 1j * (aev_i @ lam_ev)
        if lam_od.shape[0] > 0:
            aod_r = np.ascontiguousarray(ar_T[idx0 + 1:idx0 + nl:2].T)
            aod_i = np.ascontiguousarray(ai_T[idx0 + 1:idx0 + nl:2].T)
            od = (aod_r @ lam_od) + 1j * (aod_i @ lam_od)
            F_N[m] = ev + od
            F_S[m] = (ev - od)[:, :mid]
        else:
            F_N[m] = ev
            F_S[m] = ev[:, :mid]
    F_all = np.ascontiguousarray(np.concatenate([F_N, F_S[:, :, ::-1]], axis=2).transpose(1, 2, 0))
    return _inv_ring_fft_m_batch(F_all, start_pix, n_phi, phi0, lmax, nside)


def _get_spin0_basis_f32(nside, lmax):
    key = (nside, lmax)
    if key not in _SPIN0_BASIS_F32_CACHE:
        b = _get_spin0_basis(nside, lmax)
        # Flush subnormals (< 1e-30, safely above float32 min normal ~1.18e-38) to prevent x86 SGEMM traps
        _SPIN0_BASIS_F32_CACHE[key] = [
            (np.ascontiguousarray(np.where(np.abs(ev) < 1e-30, 0.0, ev), dtype=np.float32),
             np.ascontiguousarray(np.where(np.abs(od) < 1e-30, 0.0, od), dtype=np.float32))
            for ev, od in b
        ]
    return _SPIN0_BASIS_F32_CACHE[key]


def map2alm_spin0_batch_f32(maps_ring, lmax):
    """Fast float32-SGEMM spin-0 SHT for Monte Carlo ensembles (~2.7e-7 relative precision, matching complex64 inputs)."""
    maps_ring = np.atleast_2d(np.asarray(maps_ring, dtype=np.float64))
    K, npix = maps_ring.shape
    nside = int(round(np.sqrt(npix / 12.0)))
    start_pix, n_phi, _, phi0 = ring_info(nside)
    nrings = len(start_pix)
    mid = nrings // 2
    w_pix = np.float32(4.0 * np.pi / npix)
    basis = _get_spin0_basis_f32(nside, lmax)
    F = _ring_fft_m_batch(maps_ring, start_pix, n_phi, phi0, lmax, nside)
    F_N = F[:, :mid, :]
    F_S = F[:, nrings - 1:mid:-1, :]
    F_even = np.ascontiguousarray(np.concatenate([F_N + F_S, F[:, mid:mid + 1, :]], axis=1).transpose(2, 0, 1))
    F_odd = np.ascontiguousarray(np.concatenate([F_N - F_S, np.zeros((K, 1, lmax + 1), dtype=np.complex128)], axis=1).transpose(2, 0, 1))
    Fe_r = np.ascontiguousarray(F_even.real, dtype=np.float32)
    Fe_i = np.ascontiguousarray(F_even.imag, dtype=np.float32)
    Fo_r = np.ascontiguousarray(F_odd.real, dtype=np.float32)
    Fo_i = np.ascontiguousarray(F_odd.imag, dtype=np.float32)
    alms = np.zeros((K, alm_size(lmax)), dtype=np.complex128)
    for m in range(lmax + 1):
        lam_ev, lam_od = basis[m]
        idx0 = alm_index(m, m, lmax)
        nl = lmax - m + 1
        alms[:, idx0:idx0 + nl:2] = w_pix * ((Fe_r[m] @ lam_ev.T) + 1j * (Fe_i[m] @ lam_ev.T))
        if lam_od.shape[0] > 0:
            alms[:, idx0 + 1:idx0 + nl:2] = w_pix * ((Fo_r[m] @ lam_od.T) + 1j * (Fo_i[m] @ lam_od.T))
    return alms


def alm2map_spin0_batch_f32(alms, nside, lmax):
    """Fast float32-SGEMM inverse spin-0 SHT for Monte Carlo ensembles."""
    alms = np.atleast_2d(np.asarray(alms, dtype=np.complex64))
    K = alms.shape[0]
    start_pix, n_phi, _, phi0 = ring_info(nside)
    nrings = len(start_pix)
    mid = nrings // 2
    basis = _get_spin0_basis_f32(nside, lmax)
    F_N = np.zeros((lmax + 1, K, mid + 1), dtype=np.complex64)
    F_S = np.zeros((lmax + 1, K, mid), dtype=np.complex64)
    ar_T = np.ascontiguousarray(alms.real.T)
    ai_T = np.ascontiguousarray(alms.imag.T)
    for m in range(lmax + 1):
        lam_ev, lam_od = basis[m]
        idx0 = alm_index(m, m, lmax)
        nl = lmax - m + 1
        ev = (np.ascontiguousarray(ar_T[idx0:idx0 + nl:2].T) @ lam_ev) + 1j * (np.ascontiguousarray(ai_T[idx0:idx0 + nl:2].T) @ lam_ev)
        if lam_od.shape[0] > 0:
            od = (np.ascontiguousarray(ar_T[idx0 + 1:idx0 + nl:2].T) @ lam_od) + 1j * (np.ascontiguousarray(ai_T[idx0 + 1:idx0 + nl:2].T) @ lam_od)
            F_N[m] = ev + od
            F_S[m] = (ev - od)[:, :mid]
        else:
            F_N[m] = ev
            F_S[m] = ev[:, :mid]
    F_all = np.ascontiguousarray(np.concatenate([F_N, F_S[:, :, ::-1]], axis=2).transpose(1, 2, 0), dtype=np.complex128)
    return _inv_ring_fft_m_batch(F_all, start_pix, n_phi, phi0, lmax, nside)


def map2alm_spin0(m_ring, lmax, n_iter=0):
    nside = int(round(np.sqrt(len(m_ring) / 12.0)))
    alm = map2alm_spin0_batch(m_ring[None, :], lmax)[0]
    for _ in range(n_iter):
        m_rec = alm2map_spin0_batch(alm[None, :], nside, lmax)[0]
        alm = alm + map2alm_spin0_batch((m_ring - m_rec)[None, :], lmax)[0]
    return alm


def alm2map_spin0(alm, nside, lmax):
    return alm2map_spin0_batch(alm[None, :], nside, lmax)[0]


def map2alm_spin2_batch(q_batch, u_batch, lmax):
    q_batch = np.atleast_2d(np.asarray(q_batch, dtype=np.float64))
    u_batch = np.atleast_2d(np.asarray(u_batch, dtype=np.float64))
    K, npix = q_batch.shape
    nside = int(round(np.sqrt(npix / 12.0)))
    start_pix, n_phi, _, phi0 = ring_info(nside)
    nrings = len(start_pix)
    mid = nrings // 2
    w_pix = 4.0 * np.pi / npix
    basis = _get_spin2_basis(nside, lmax)
    FQ = _ring_fft_m_batch(q_batch, start_pix, n_phi, phi0, lmax, nside)
    FU = _ring_fft_m_batch(u_batch, start_pix, n_phi, phi0, lmax, nside)
    FQ_ev = np.ascontiguousarray(np.concatenate([FQ[:, :mid, :] + FQ[:, nrings - 1:mid:-1, :], FQ[:, mid:mid + 1, :]], axis=1).transpose(2, 0, 1))
    FQ_od = np.ascontiguousarray(np.concatenate([FQ[:, :mid, :] - FQ[:, nrings - 1:mid:-1, :], np.zeros((K, 1, lmax + 1), dtype=np.complex128)], axis=1).transpose(2, 0, 1))
    FU_ev = np.ascontiguousarray(np.concatenate([FU[:, :mid, :] + FU[:, nrings - 1:mid:-1, :], FU[:, mid:mid + 1, :]], axis=1).transpose(2, 0, 1))
    FU_od = np.ascontiguousarray(np.concatenate([FU[:, :mid, :] - FU[:, nrings - 1:mid:-1, :], np.zeros((K, 1, lmax + 1), dtype=np.complex128)], axis=1).transpose(2, 0, 1))
    FQe_r, FQe_i = np.ascontiguousarray(FQ_ev.real), np.ascontiguousarray(FQ_ev.imag)
    FQo_r, FQo_i = np.ascontiguousarray(FQ_od.real), np.ascontiguousarray(FQ_od.imag)
    FUe_r, FUe_i = np.ascontiguousarray(FU_ev.real), np.ascontiguousarray(FU_ev.imag)
    FUo_r, FUo_i = np.ascontiguousarray(FU_od.real), np.ascontiguousarray(FU_od.imag)
    alm_E = np.zeros((K, alm_size(lmax)), dtype=np.complex128)
    alm_B = np.zeros((K, alm_size(lmax)), dtype=np.complex128)
    for m in range(lmax + 1):
        W_ev, W_od, X_ev, X_od, lstart, nl, par0 = basis[m]
        idx0 = alm_index(lstart, m, lmax)
        if W_ev.shape[0] > 0:
            qW = (FQe_r[m] @ W_ev.T) + 1j * (FQe_i[m] @ W_ev.T)
            uX = (FUo_r[m] @ X_ev.T) + 1j * (FUo_i[m] @ X_ev.T)
            uW = (FUe_r[m] @ W_ev.T) + 1j * (FUe_i[m] @ W_ev.T)
            qX = (FQo_r[m] @ X_ev.T) + 1j * (FQo_i[m] @ X_ev.T)
            s_idx = idx0 + (0 if par0 == 0 else 1)
            alm_E[:, s_idx:idx0 + nl:2] = -w_pix * (qW + 1j * uX)
            alm_B[:, s_idx:idx0 + nl:2] = -w_pix * (uW - 1j * qX)
        if W_od.shape[0] > 0:
            qW = (FQo_r[m] @ W_od.T) + 1j * (FQo_i[m] @ W_od.T)
            uX = (FUe_r[m] @ X_od.T) + 1j * (FUe_i[m] @ X_od.T)
            uW = (FUo_r[m] @ W_od.T) + 1j * (FUo_i[m] @ W_od.T)
            qX = (FQe_r[m] @ X_od.T) + 1j * (FQe_i[m] @ X_od.T)
            s_idx = idx0 + (1 if par0 == 0 else 0)
            alm_E[:, s_idx:idx0 + nl:2] = -w_pix * (qW + 1j * uX)
            alm_B[:, s_idx:idx0 + nl:2] = -w_pix * (uW - 1j * qX)
    return alm_E, alm_B


def alm2map_spin2_batch(alm_E, alm_B, nside, lmax):
    alm_E = np.atleast_2d(np.asarray(alm_E, dtype=np.complex128))
    alm_B = np.atleast_2d(np.asarray(alm_B, dtype=np.complex128))
    K = alm_E.shape[0]
    start_pix, n_phi, _, phi0 = ring_info(nside)
    nrings = len(start_pix)
    mid = nrings // 2
    basis = _get_spin2_basis(nside, lmax)
    FQ_N = np.zeros((lmax + 1, K, mid + 1), dtype=np.complex128)
    FQ_S = np.zeros((lmax + 1, K, mid), dtype=np.complex128)
    FU_N = np.zeros((lmax + 1, K, mid + 1), dtype=np.complex128)
    FU_S = np.zeros((lmax + 1, K, mid), dtype=np.complex128)
    eR_T = np.ascontiguousarray(alm_E.real.T)
    eI_T = np.ascontiguousarray(alm_E.imag.T)
    bR_T = np.ascontiguousarray(alm_B.real.T)
    bI_T = np.ascontiguousarray(alm_B.imag.T)
    def _mm(rT, iT, sl, M):
        return (np.ascontiguousarray(rT[sl].T) @ M) + 1j * (np.ascontiguousarray(iT[sl].T) @ M)
    for m in range(lmax + 1):
        W_ev, W_od, X_ev, X_od, lstart, nl, par0 = basis[m]
        idx0 = alm_index(lstart, m, lmax)
        s_ev = slice(idx0 + (0 if par0 == 0 else 1), idx0 + nl, 2)
        s_od = slice(idx0 + (1 if par0 == 0 else 0), idx0 + nl, 2)
        if W_ev.shape[0] > 0:
            Q_ev = -_mm(eR_T, eI_T, s_ev, W_ev)
            U_ev = -_mm(bR_T, bI_T, s_ev, W_ev)
            Q_od = -1j * _mm(bR_T, bI_T, s_ev, X_ev)
            U_od = +1j * _mm(eR_T, eI_T, s_ev, X_ev)
        else:
            Q_ev = np.zeros((K, mid + 1), dtype=np.complex128)
            U_ev = np.zeros((K, mid + 1), dtype=np.complex128)
            Q_od = np.zeros((K, mid + 1), dtype=np.complex128)
            U_od = np.zeros((K, mid + 1), dtype=np.complex128)
        if W_od.shape[0] > 0:
            Q_ev = Q_ev - 1j * _mm(bR_T, bI_T, s_od, X_od)
            Q_od = Q_od - _mm(eR_T, eI_T, s_od, W_od)
            U_ev = U_ev + 1j * _mm(eR_T, eI_T, s_od, X_od)
            U_od = U_od - _mm(bR_T, bI_T, s_od, W_od)
        FQ_N[m] = Q_ev + Q_od
        FQ_S[m] = (Q_ev - Q_od)[:, :mid]
        FU_N[m] = U_ev + U_od
        FU_S[m] = (U_ev - U_od)[:, :mid]
    FQ_all = np.ascontiguousarray(np.concatenate([FQ_N, FQ_S[:, :, ::-1]], axis=2).transpose(1, 2, 0))
    FU_all = np.ascontiguousarray(np.concatenate([FU_N, FU_S[:, :, ::-1]], axis=2).transpose(1, 2, 0))
    Q = _inv_ring_fft_m_batch(FQ_all, start_pix, n_phi, phi0, lmax, nside)
    U = _inv_ring_fft_m_batch(FU_all, start_pix, n_phi, phi0, lmax, nside)
    return Q, U


def map2alm_spin2(q_ring, u_ring, lmax):
    aE, aB = map2alm_spin2_batch(q_ring[None, :], u_ring[None, :], lmax)
    return aE[0], aB[0]


def alm2map_spin2(alm_E, alm_B, nside, lmax):
    Q, U = alm2map_spin2_batch(alm_E[None, :], alm_B[None, :], nside, lmax)
    return Q[0], U[0]


def alm2cl_batch(alm1, alm2=None, lmax=None):
    if alm2 is None:
        alm2 = alm1
    if lmax is None:
        lmax = int(round((-3 + np.sqrt(1 + 8 * alm1.shape[1])) / 2))
    cl = np.zeros((alm1.shape[0], lmax + 1), dtype=np.float64)
    cl += (alm1[:, :lmax + 1] * np.conj(alm2[:, :lmax + 1])).real
    for m in range(1, lmax + 1):
        idx0 = alm_index(m, m, lmax)
        a1 = alm1[:, idx0:idx0 + (lmax - m + 1)]
        a2 = alm2[:, idx0:idx0 + (lmax - m + 1)]
        cl[:, m:] += 2.0 * (a1 * np.conj(a2)).real
    ls = np.arange(lmax + 1, dtype=np.float64)
    return cl / (2.0 * ls + 1.0)[None, :]


def alm2cl(alm1, alm2=None, lmax=None):
    a1 = np.asarray(alm1, dtype=np.complex128)[None, :]
    a2 = a1 if alm2 is None else np.asarray(alm2, dtype=np.complex128)[None, :]
    return alm2cl_batch(a1, a2, lmax)[0]


def alm_to_full_dict(alm, lmax):
    alm = np.asarray(alm, dtype=np.complex128)
    A = np.zeros((lmax + 1, 2 * lmax + 1), dtype=np.complex128)
    for m in range(lmax + 1):
        idx0 = alm_index(m, m, lmax)
        vals = alm[idx0:idx0 + (lmax - m + 1)]
        A[m:, lmax + m] = vals
        if m > 0:
            sign = -1.0 if (m % 2 == 1) else 1.0
            A[m:, lmax - m] = sign * np.conj(vals)
    return A


def biposh_dipole_scores_per_l_batch(alms_W, alms_Z, lmax):
    """Exact vectorized spin-0 BipoSH Cartesian dipole scores for K maps: shape (K, lmax, 3)."""
    alms_W = np.atleast_2d(np.asarray(alms_W, dtype=np.complex128))
    alms_Z = np.atleast_2d(np.asarray(alms_Z, dtype=np.complex128))
    K = alms_W.shape[0]
    S = np.zeros((K, lmax, 3), dtype=np.float64)
    Sp = np.zeros((K, lmax), dtype=np.complex128)
    ls_all = np.arange(lmax, dtype=np.float64)
    den_all = np.sqrt((2.0 * ls_all + 1.0) * (2.0 * ls_all + 3.0))
    for m in range(lmax):
        l0 = max(2, m)
        ls = ls_all[l0:lmax]
        den = den_all[l0:lmax]
        Alm = np.sqrt((ls + 1.0) ** 2 - m * m) / den
        Blm_p = np.sqrt((ls + m + 1.0) * (ls + m + 2.0) / 2.0) / den
        i_m = alm_index(l0, m, lmax)
        n_l = lmax - l0
        W_lm = alms_W[:, i_m:i_m + n_l]
        Z_lm = alms_Z[:, i_m:i_m + n_l]
        W_l1m = alms_W[:, i_m + 1:i_m + 1 + n_l]
        Z_l1m = alms_Z[:, i_m + 1:i_m + 1 + n_l]
        prod0 = 0.5 * (np.conj(W_lm) * Z_l1m + np.conj(Z_lm) * W_l1m).real
        S[:, l0:lmax, 2] += (1.0 if m == 0 else 2.0) * prod0 * Alm[None, :]
        i_m1 = alm_index(l0 + 1, m + 1, lmax)
        W_l1m1 = alms_W[:, i_m1:i_m1 + n_l]
        Z_l1m1 = alms_Z[:, i_m1:i_m1 + n_l]
        Sp[:, l0:lmax] += 0.5 * (np.conj(W_lm) * Z_l1m1 + np.conj(Z_lm) * W_l1m1) * Blm_p[None, :]
        k = m + 1
        lk0 = max(2, k)
        if lk0 < lmax:
            lsk = ls_all[lk0:lmax]
            denk = den_all[lk0:lmax]
            Blm_n = np.sqrt((lsk - k + 1.0) * (lsk - k + 2.0) / 2.0) / denk
            ik = alm_index(lk0, k, lmax)
            nk = lmax - lk0
            W_lk = alms_W[:, ik:ik + nk]
            Z_lk = alms_Z[:, ik:ik + nk]
            im_k1 = alm_index(lk0 + 1, k - 1, lmax)
            W_l1k1 = alms_W[:, im_k1:im_k1 + nk]
            Z_l1k1 = alms_Z[:, im_k1:im_k1 + nk]
            Sp[:, lk0:lmax] -= 0.5 * (W_lk * np.conj(Z_l1k1) + Z_lk * np.conj(W_l1k1)) * Blm_n[None, :]
    S[:, :, 0] = -np.sqrt(2.0) * Sp.real
    S[:, :, 1] = +np.sqrt(2.0) * Sp.imag
    return S


def biposh_dipole_scores_per_l(alm_W, alm_Z, lmax, spin_W=0, spin_Z=0):
    AW = alm_to_full_dict(alm_W, lmax)
    AZ = alm_to_full_dict(alm_Z, lmax)
    S_vec = np.zeros((lmax, 3), dtype=np.float64)
    for l in range(2, lmax):
        ms = np.arange(-l, l + 1, dtype=np.float64)
        denom = np.sqrt((2.0 * l + 1.0) * (2.0 * l + 3.0))
        Alm = np.sqrt((l + 1.0) ** 2 - ms ** 2) / denom
        Blm = np.sqrt((l + ms + 1.0) * (l + ms + 2.0) / 2.0) / denom
        f_spin = np.sqrt((l - 1.0) * (l + 3.0)) / (l + 1.0) if (spin_W == 2 and spin_Z == 2) else 1.0
        m_idx = (ms + lmax).astype(np.int64)
        prod0 = 0.5 * (np.conj(AW[l, m_idx]) * AZ[l + 1, m_idx] + np.conj(AZ[l, m_idx]) * AW[l + 1, m_idx])
        prodp = 0.5 * (np.conj(AW[l, m_idx]) * AZ[l + 1, m_idx + 1] + np.conj(AZ[l, m_idx]) * AW[l + 1, m_idx + 1])
        S0 = np.sum(Alm * prod0).real * f_spin
        Sp1 = np.sum(Blm * prodp) * f_spin
        S_vec[l, 0] = -np.sqrt(2.0) * Sp1.real
        S_vec[l, 1] = +np.sqrt(2.0) * Sp1.imag
        S_vec[l, 2] = S0
    return S_vec


def eb_3axis_cross_per_l(aE1, aB1, aE2, aB2, lmax):
    AE1 = alm_to_full_dict(aE1, lmax)
    AB1 = alm_to_full_dict(aB1, lmax)
    AE2 = alm_to_full_dict(aE2, lmax)
    AB2 = alm_to_full_dict(aB2, lmax)
    S = np.zeros((lmax + 1, 3), dtype=np.float64)
    for l in range(2, lmax + 1):
        ms = np.arange(-l, l + 1, dtype=np.float64)
        idx = (ms + lmax).astype(np.int64)
        fac = -2.0 / (l * (l + 1.0))
        m_hi = np.arange(-l + 1, l + 1, dtype=np.float64)
        m_lo = np.arange(-l, l, dtype=np.float64)
        c_p = np.sqrt((l + m_hi) * (l - m_hi + 1.0))
        c_m = np.sqrt((l - m_lo) * (l + m_lo + 1.0))
        for AE, AB in [(AE1, AB2), (AE2, AB1)]:
            e_l = AE[l, idx]
            b_l = AB[l, idx]
            Jz_e = ms * e_l
            Jp_e = np.zeros_like(e_l)
            Jm_e = np.zeros_like(e_l)
            Jp_e[1:] = c_p * e_l[:-1]
            Jm_e[:-1] = c_m * e_l[1:]
            Jx_e = 0.5 * (Jp_e + Jm_e)
            Jy_e = -0.5j * (Jp_e - Jm_e)
            for k, Jk in enumerate([Jx_e, Jy_e, Jz_e]):
                S[l, k] += 0.5 * fac * np.sum((Jk * np.conj(b_l)).imag)
    return S


def build_spin2_w3j_sq_tensor(lmax):
    nL = 2 * lmax + 1
    Tp = np.zeros((lmax + 1, lmax + 1, nL), dtype=np.float64)
    Tm = np.zeros((lmax + 1, lmax + 1, nL), dtype=np.float64)
    lf = _LOG_FACT
    m1, m2 = 2, -2
    for l1 in range(2, lmax + 1):
        for l2 in range(l1, lmax + 1):
            L_arr = np.arange(l2 - l1, l1 + l2 + 1, dtype=np.int64)
            log_delta = (
                lf[l1 + l2 - L_arr] + lf[l1 - l2 + L_arr]
                + lf[-l1 + l2 + L_arr] - lf[l1 + l2 + L_arr + 1]
            )
            log_m = lf[l1 + m1] + lf[l1 - m1] + lf[l2 + m2] + lf[l2 - m2] + 2.0 * lf[L_arr]
            log_pref = 0.5 * (log_delta + log_m)
            t_hi = min(l1 - m1, l2 + m2)
            w_vals = np.zeros(len(L_arr), dtype=np.float64)
            for t in range(0, t_hi + 1):
                a1 = l1 + l2 - L_arr - t
                a2 = L_arr - l2 + m1 + t
                a3 = L_arr - l1 - m2 + t
                ok = (a1 >= 0) & (a2 >= 0) & (a3 >= 0)
                if not np.any(ok):
                    continue
                log_den = lf[t] + lf[a1[ok]] + lf[l1 - m1 - t] + lf[l2 + m2 - t] + lf[a2[ok]] + lf[a3[ok]]
                term = np.exp(log_pref[ok] - log_den)
                if t & 1:
                    w_vals[ok] -= term
                else:
                    w_vals[ok] += term
            w2 = (w_vals * w_vals) * (2.0 * L_arr + 1.0) / (8.0 * np.pi)
            even = ((l1 + l2 + L_arr) & 1) == 0
            odd = ~even
            Le = L_arr[even]
            Lo = L_arr[odd]
            Tp[l1, l2, Le] = 2.0 * (2 * l2 + 1) * w2[even]
            Tp[l2, l1, Le] = 2.0 * (2 * l1 + 1) * w2[even]
            Tm[l1, l2, Lo] = 2.0 * (2 * l2 + 1) * w2[odd]
            Tm[l2, l1, Lo] = 2.0 * (2 * l1 + 1) * w2[odd]
    return Tp, Tm


def smooth_qu_160am(Q, U, lmax=128, fwhm_arcmin=160.0):
    aE, aB = map2alm_spin2(Q, U, lmax)
    ls = np.arange(lmax + 1, dtype=np.float64)
    sig = np.radians(fwhm_arcmin / 60.0) / np.sqrt(8.0 * np.log(2.0))
    bl = np.exp(-0.5 * ls * (ls + 1.0) * sig * sig)
    for m in range(lmax + 1):
        i0 = alm_index(m, m, lmax)
        aE[i0:i0 + (lmax + 1 - m)] *= bl[m:]
        aB[i0:i0 + (lmax + 1 - m)] *= bl[m:]
    return alm2map_spin2(aE, aB, 64, lmax)


def mb_survival(r):
    return float(erfc(r / np.sqrt(2.0)) + np.sqrt(2.0 / np.pi) * r * np.exp(-0.5 * r * r))


def bessel_ou_continuous_lee(r_star, delta_u, n_grid=500, n_modes=40):
    dr = r_star / (n_grid + 1)
    r = np.linspace(dr, r_star - dr, n_grid)
    diag = 2.0 / (dr * dr) + (0.25 * r * r - 1.5)
    off = np.full(n_grid - 1, -1.0 / (dr * dr))
    evals, evecs = eigh_tridiagonal(diag, off, select="i", select_range=(0, min(n_modes - 1, n_grid - 1)))
    phi = evecs / np.sqrt(dr)
    q = (2.0 / np.pi) ** 0.25 * r * np.exp(-0.25 * r * r)
    c_k = (q @ phi) * dr
    p_lee = float(1.0 - np.sum((c_k ** 2) * np.exp(-evals * delta_u)))
    lam0_fd = float(evals[0])
    lam0_kummer = float(brentq(
        lambda lam: float(hyp1f1(-0.5 * lam, 1.5, 0.5 * r_star * r_star)),
        max(1e-12, lam0_fd * 0.5), lam0_fd * 1.5 + 0.1, xtol=1e-12,
    ))
    xg, wg = roots_legendre(80)
    rg = 0.5 * r_star * (xg + 1.0)
    wrg = 0.5 * r_star * wg
    p_eq_g = np.sqrt(2.0 / np.pi) * rg * rg * np.exp(-0.5 * rg * rg)
    F_g = 1.0 - (erfc(rg / np.sqrt(2.0)) + np.sqrt(2.0 / np.pi) * rg * np.exp(-0.5 * rg * rg))
    lam0_kramers = float(1.0 / np.sum(wrg * (F_g / p_eq_g)))
    return p_lee, lam0_fd, lam0_kummer, lam0_kramers


def bessel_ou_discrete_ck(r_star, t_grid, n_quad=180):
    xg, wg = roots_legendre(n_quad)
    r = 0.5 * r_star * (xg + 1.0)
    w = 0.5 * r_star * wg
    p = np.sqrt(2.0 / np.pi) * r * r * np.exp(-0.5 * r * r)
    for k in range(1, len(t_grid)):
        rho = np.sqrt(t_grid[k - 1] / t_grid[k])
        s2 = 1.0 - rho * rho
        s = np.sqrt(s2)
        diff = r[:, None] - rho * r[None, :]
        arg = 2.0 * rho * r[:, None] * r[None, :] / s2
        K = (
            (r[:, None] / (rho * r[None, :] * np.sqrt(2.0 * np.pi) * s))
            * np.exp(-0.5 * diff * diff / s2)
            * (-np.expm1(-arg))
        )
        p = K @ (p * w)
    return float(1.0 - np.sum(p * w))


def cap_beam_bl(lmax, r_deg):
    mu = np.cos(np.radians(r_deg))
    ls = np.arange(lmax + 3)
    P = np.array([eval_legendre(int(l), mu) for l in ls], dtype=np.float64)
    b = np.ones(lmax + 2, dtype=np.float64)
    denom = 1.0 - mu
    for l in range(1, lmax + 2):
        b[l] = (P[l - 1] - P[l + 1]) / ((2.0 * l + 1.0) * denom)
    return b


def lve_exact_transfer_kernel(Cl_eff, r_deg):
    lmax = len(Cl_eff) - 1
    b = cap_beam_bl(lmax, r_deg)
    ls = np.arange(lmax + 1, dtype=np.float64)
    b_tilde = np.zeros(lmax + 1, dtype=np.float64)
    b_tilde[1:] = (
        ((ls[1:] + 1.0) / (2.0 * ls[1:] + 1.0)) * b[2:lmax + 2]
        + (ls[1:] / (2.0 * ls[1:] + 1.0)) * b[0:lmax]
    )
    w_iso = (2.0 * ls + 1.0) * Cl_eff * (1.0 - b[:lmax + 1] ** 2)
    w_iso[:2] = 0.0
    var_iso = float(np.sum(w_iso) / (4.0 * np.pi))
    num_l = (2.0 * ls + 1.0) * Cl_eff * (b[1] - b[:lmax + 1] * b_tilde)
    num_l[:2] = 0.0
    K_r = num_l / np.sum(w_iso)
    return K_r, var_iso, float(b[1])


def compute_lve_map(mp, pix_lists):
    out = np.empty(len(pix_lists), dtype=np.float64)
    for i, idx in enumerate(pix_lists):
        vals = mp[idx]
        d = vals - vals.mean()
        out[i] = float(np.dot(d, d) / len(vals))
    return out


def fit_dipole_wls(xi, vecs, inv_var):
    M = np.column_stack([np.ones(len(xi)), vecs])
    Mw = M * inv_var[:, None]
    coef = np.linalg.solve(M.T @ Mw, Mw.T @ xi)
    return coef[1:4]


# =============================================================================
# PARALLEL FORK WORKER FUNCTIONS (exact deterministic RNG & bit-identical logic)
# =============================================================================

_POOL_STATE = {}


def _w1_bessel_ou_scan(l2):
    I_l = _POOL_STATE["I_l"]
    cum_I = _POOL_STATE["cum_I"]
    r_list = _POOL_STATE["r_list"]
    l1 = 10
    t_grid = np.array([cum_I[lm - 1] for lm in range(l1, l2 + 1)])
    du = float(0.5 * np.log(t_grid[-1] / t_grid[0]))
    rng_m = np.random.default_rng(2026 + l2)
    n_mc2 = 50000
    I_vec = I_l[2:l2]
    sqI = np.sqrt(I_vec)
    cI = np.concatenate([[0.0], np.cumsum(I_vec)])
    lmin_grid = [l for l in [2, 5, 10, 15, 20, 30, 40, 50, 65, 100] if l + 8 <= l2]
    max_1d = np.empty(n_mc2)
    max_2dg = np.empty(n_mc2)
    inv_cI1 = 1.0 / cI[l1 - 2:l2 - 1]
    for s0 in range(0, n_mc2, 2000):
        m = min(2000, n_mc2 - s0)
        X = rng_m.normal(size=(m, len(I_vec), 3))
        X *= sqI[None, :, None]
        S = np.empty((3, m, len(I_vec) + 1), dtype=np.float64)
        S[:, :, 0] = 0.0
        np.cumsum(X[:, :, 0], axis=1, out=S[0, :, 1:])
        np.cumsum(X[:, :, 1], axis=1, out=S[1, :, 1:])
        np.cumsum(X[:, :, 2], axis=1, out=S[2, :, 1:])
        S2 = S[0] * S[0] + S[1] * S[1] + S[2] * S[2]
        m1_sq = np.max(S2[:, l1 - 2:l2 - 1] * inv_cI1[None, :], axis=1)
        max_1d[s0:s0 + m] = np.sqrt(m1_sq)
        m2_sq = m1_sq.copy()
        for la in lmin_grid:
            ka = la - 2
            kb0 = max(ka + 8, l1 - 2)
            if kb0 > l2 - 2:
                continue
            inv_dc = 1.0 / (cI[kb0:l2 - 1] - cI[ka])
            dot = (
                S[0, :, kb0:l2 - 1] * S[0, :, ka:ka + 1]
                + S[1, :, kb0:l2 - 1] * S[1, :, ka:ka + 1]
                + S[2, :, kb0:l2 - 1] * S[2, :, ka:ka + 1]
            )
            d2 = (S2[:, kb0:l2 - 1] + S2[:, ka:ka + 1] - 2.0 * dot) * inv_dc[None, :]
            np.maximum(m2_sq, np.max(d2, axis=1), out=m2_sq)
        max_2dg[s0:s0 + m] = np.sqrt(np.maximum(0.0, m2_sq))
    rows = []
    for r in r_list:
        p_loc = mb_survival(r)
        p_cont, lam_fd, lam_1f1, _ = bessel_ou_continuous_lee(r, du)
        p_ck = bessel_ou_discrete_ck(r, t_grid)
        p_mc1 = float(np.mean(max_1d >= r))
        p_mc2 = float(np.mean(max_2dg >= r))
        rows.append((r, p_loc, p_cont, p_ck, p_mc1, p_mc2, lam_fd, lam_1f1))
    return l2, du, rows


def _w1_full_alm(_):
    Cl_TT = _POOL_STATE["Cl_TT"]
    w_l_th = _POOL_STATE["w_l_th"]
    cum_I = _POOL_STATE["cum_I"]
    rng_fa = np.random.default_rng(31415)
    n_fa = 30000
    lmax_fa = 132
    A_pos = {}
    Bp_pos = {}
    Bn_pos = {}
    for l in range(2, lmax_fa):
        den = np.sqrt((2.0 * l + 1.0) * (2.0 * l + 3.0))
        ms0 = np.arange(0, l + 1, dtype=np.float64)
        A_pos[l] = np.sqrt((l + 1.0) ** 2 - ms0 ** 2) / den
        A_pos[l][1:] *= 2.0
        Bp_pos[l] = np.sqrt((l + ms0 + 1.0) * (l + ms0 + 2.0) / 2.0) / den
        ks = np.arange(1, l + 1, dtype=np.float64)
        Bn_pos[l] = np.sqrt((l - ks + 1.0) * (l - ks + 2.0) / 2.0) / den
    max_fa64 = np.empty(n_fa)
    max_fa132 = np.empty(n_fa)
    sqrt2 = np.sqrt(2.0)
    for s0 in range(0, n_fa, 5000):
        m = min(5000, n_fa - s0)
        cum_X = np.zeros((m, 3))
        m64 = np.zeros(m)
        m132 = np.zeros(m)
        pr = pi = None
        for l in range(2, lmax_fa + 1):
            c = Cl_TT[l]
            re0 = rng_fa.normal(0.0, np.sqrt(c), size=(m, 1))
            s_ap = np.sqrt(c / 2.0)
            cr = np.empty((m, l + 1), dtype=np.float64)
            ci = np.empty((m, l + 1), dtype=np.float64)
            cr[:, 0] = re0[:, 0]
            ci[:, 0] = 0.0
            cr[:, 1:] = rng_fa.normal(0.0, s_ap, size=(m, l))
            ci[:, 1:] = rng_fa.normal(0.0, s_ap, size=(m, l))
            if pr is not None:
                lp = l - 1
                p0 = (pr * cr[:, :lp + 1] + pi * ci[:, :lp + 1]) @ A_pos[lp]
                bp = Bp_pos[lp]
                bn = Bn_pos[lp]
                pp_r = (
                    (pr * cr[:, 1:lp + 2] + pi * ci[:, 1:lp + 2]) @ bp
                    - (pr[:, 1:] * cr[:, :lp] + pi[:, 1:] * ci[:, :lp]) @ bn
                )
                pp_i = (
                    (pr * ci[:, 1:lp + 2] - pi * cr[:, 1:lp + 2]) @ bp
                    - (pi[:, 1:] * cr[:, :lp] - pr[:, 1:] * ci[:, :lp]) @ bn
                )
                w = w_l_th[lp]
                cum_X[:, 0] += (-w * sqrt2) * pp_r
                cum_X[:, 1] += (+w * sqrt2) * pp_i
                cum_X[:, 2] += w * p0
                if l >= 10:
                    Rc = np.sqrt(cum_X[:, 0] ** 2 + cum_X[:, 1] ** 2 + cum_X[:, 2] ** 2) / np.sqrt(cum_I[lp])
                    if l <= 64:
                        np.maximum(m64, Rc, out=m64)
                    np.maximum(m132, Rc, out=m132)
            pr, pi = cr, ci
        max_fa64[s0:s0 + m] = m64
        max_fa132[s0:s0 + m] = m132
    p_ck64 = bessel_ou_discrete_ck(3.37, np.array([cum_I[lm - 1] for lm in range(10, 65)]))
    p_ck132 = bessel_ou_discrete_ck(3.37, np.array([cum_I[lm - 1] for lm in range(10, 133)]))
    p_fa64 = float(np.mean(max_fa64 >= 3.37))
    p_fa132 = float(np.mean(max_fa132 >= 3.37))
    return p_ck64, p_ck132, p_fa64, p_fa132


def _w1_sec4_mc(_):
    Cl_TT = _POOL_STATE["Cl_TT"]
    Cl_TE = _POOL_STATE["Cl_TE"]
    Cl_EE = _POOL_STATE["Cl_EE"]
    rng3 = np.random.default_rng(2607)
    n_mc3 = 40000
    lmax_3 = 40
    S_TT3 = np.zeros((n_mc3, lmax_3, 3))
    S_TE3 = np.zeros((n_mc3, lmax_3, 3))
    S_EE3 = np.zeros((n_mc3, lmax_3, 3))
    aTp = aEp = None
    for l in range(2, lmax_3 + 1):
        cTT, cTE, cEE = Cl_TT[l], Cl_TE[l], Cl_EE[l]
        al = cTE / cTT
        cEu = max(0.0, cEE - cTE * cTE / cTT)
        def _draw(c):
            r0 = rng3.normal(0.0, np.sqrt(c), size=(n_mc3, 1))
            ap = rng3.normal(0.0, np.sqrt(c / 2.0), size=(n_mc3, l)) + 1j * rng3.normal(0.0, np.sqrt(c / 2.0), size=(n_mc3, l))
            sg = np.where((np.arange(1, l + 1) % 2) == 1, -1.0, 1.0)[None, :]
            return np.concatenate([(sg * np.conj(ap))[:, ::-1], r0.astype(np.complex128), ap], axis=1)
        aT = _draw(cTT)
        aE = al * aT + _draw(cEu)
        if aTp is not None:
            lp = l - 1
            ms = np.arange(-lp, lp + 1, dtype=np.float64)
            den = np.sqrt((2.0 * lp + 1.0) * (2.0 * lp + 3.0))
            Alm = np.sqrt((lp + 1.0) ** 2 - ms ** 2) / den
            Blm = np.sqrt((lp + ms + 1.0) * (lp + ms + 2.0) / 2.0) / den
            f2 = np.sqrt((lp - 1.0) * (lp + 3.0)) / (lp + 1.0)
            def _sc(W0, Z1, sc):
                p0 = (np.conj(W0) * Z1[:, 1:2 * lp + 2]) @ Alm
                pp = (np.conj(W0) * Z1[:, 2:2 * lp + 3]) @ Blm
                return np.column_stack([-np.sqrt(2.0) * pp.real, +np.sqrt(2.0) * pp.imag, p0.real]) * sc
            S_TT3[:, lp] = _sc(aTp, aT, 1.0)
            S_EE3[:, lp] = _sc(aEp, aE, f2)
            S_TE3[:, lp] = 0.5 * (_sc(aTp, aE, 1.0) + _sc(aEp, aT, 1.0))
        aTp, aEp = aT, aE
    rows = []
    max_corr_err = 0.0
    for l in [2, 15, 25, 39]:
        fac = (l + 1.0) / 3.0
        f2 = np.sqrt((l - 1.0) * (l + 3.0)) / (l + 1.0)
        C_th = np.array([
            [fac * Cl_TT[l] * Cl_TT[l + 1], fac * 0.5 * (Cl_TT[l] * Cl_TE[l + 1] + Cl_TE[l] * Cl_TT[l + 1]), fac * f2 * Cl_TE[l] * Cl_TE[l + 1]],
            [fac * 0.5 * (Cl_TT[l] * Cl_TE[l + 1] + Cl_TE[l] * Cl_TT[l + 1]), fac * 0.25 * (Cl_TT[l] * Cl_EE[l + 1] + Cl_EE[l] * Cl_TT[l + 1] + 2 * Cl_TE[l] * Cl_TE[l + 1]), fac * f2 * 0.5 * (Cl_EE[l] * Cl_TE[l + 1] + Cl_TE[l] * Cl_EE[l + 1])],
            [fac * f2 * Cl_TE[l] * Cl_TE[l + 1], fac * f2 * 0.5 * (Cl_EE[l] * Cl_TE[l + 1] + Cl_TE[l] * Cl_EE[l + 1]), fac * f2 * f2 * Cl_EE[l] * Cl_EE[l + 1]],
        ])
        C_mc = sum(np.cov(np.vstack([S_TT3[:, l, ax], S_TE3[:, l, ax], S_EE3[:, l, ax]])) for ax in range(3)) / 3.0
        r_th = C_th / np.sqrt(np.outer(np.diag(C_th), np.diag(C_th)))
        r_mc = C_mc / np.sqrt(np.outer(np.diag(C_mc), np.diag(C_mc)))
        max_corr_err = max(max_corr_err, float(np.max(np.abs(r_mc - r_th))))
        rows.append((l, r_th, r_mc))
    return max_corr_err, rows


def _w2_sec2a_batch(b0):
    st = _POOL_STATE
    lmax_T = st["lmax_T"]
    n_sim_T = st["n_sim_T"]
    n_cal_T = st["n_cal_T"]
    W_proj_full = st["W_proj_full"]
    M_xyz = st["M_xyz"]
    w_ap = st["w_ap"]
    axes_256 = st["axes_256"]
    K = min(50, n_sim_T - b0)
    alms = st["alms_2a"][b0:b0 + K]
    mps = alm2map_spin0_batch_f32(alms, 256, lmax_T)
    def _prep(mp_b, inplace=False):
        coefs = mp_b @ W_proj_full
        out = mp_b if inplace else mp_b.copy()
        out -= coefs @ M_xyz.T
        out *= w_ap[None, :]
        return out
    kc = max(0, min(K, n_cal_T - b0))
    S_resp_part = None
    if kc > 0:
        a_ms = map2alm_spin0_batch_f32(_prep(mps, inplace=False), lmax_T)
        S_chunk = biposh_dipole_scores_per_l_batch(a_ms, a_ms, lmax_T)
        S_resp_part = np.zeros((3, lmax_T, 3))
        for ax in range(3):
            a_md = map2alm_spin0_batch_f32(_prep(mps[:kc] * (1.0 + 0.10 * axes_256[ax])[None, :], inplace=True), lmax_T)
            S_resp_part[ax] = np.sum(biposh_dipole_scores_per_l_batch(a_md, a_md, lmax_T) - S_chunk[:kc], axis=0) / (0.10 * n_cal_T)
    else:
        a_ms = map2alm_spin0_batch_f32(_prep(mps, inplace=True), lmax_T)
        S_chunk = biposh_dipole_scores_per_l_batch(a_ms, a_ms, lmax_T)
    return b0, S_chunk, S_resp_part


def _w3_sec2b_shard(args):
    mask_idx, s0, s1 = args
    st = _POOL_STATE
    mps = st["mps_q_all"][s0:s1]
    mask_use = st["masks_2b"][mask_idx]
    x64_q, y64_q, z64_q = st["xyz64_q"]
    sq_Sq_r = st["sq_Sq_r"]
    Sq_r = st["Sq_r"]
    inv_sq_Sq_r = st["inv_sq_Sq_r"]
    M4_q_full = st["M4_q_full"]
    Cl_N_q = st["Cl_N_q"]
    nside_q = st["nside_q"]
    lmax_q = st["lmax_q"]
    sz_q = st["sz_q"]
    n_real_q = st["n_real_q"]
    n_pq = st["n_pq"]
    K = mps.shape[0]
    fsky = float(np.mean(mask_use))
    M_diag = 1.0 / (1.0 + fsky * Sq_r / Cl_N_q)
    good = mask_use > 0
    M4 = np.column_stack([np.ones(good.sum()), x64_q[good], y64_q[good], z64_q[good]])
    wt = mask_use[good]
    Mw_pinv_q = np.linalg.pinv(M4 * wt[:, None])
    c4 = (mps[:, good] * wt[None, :]) @ Mw_pinv_q.T
    mps0 = mps - c4 @ M4_q_full.T

    def c2r_b(a):
        out = np.empty((K, n_real_q), dtype=np.float64)
        out[:, :lmax_q + 1] = a[:, :lmax_q + 1].real
        pos = lmax_q + 1
        ap = a[:, lmax_q + 1:]
        out[:, pos:pos + n_pq] = ap.real * np.sqrt(2.0)
        out[:, pos + n_pq:] = ap.imag * np.sqrt(2.0)
        return out

    def r2c_b(x):
        out = np.empty((K, sz_q), dtype=np.complex128)
        out[:, :lmax_q + 1] = x[:, :lmax_q + 1]
        pos = lmax_q + 1
        out[:, lmax_q + 1:] = (x[:, pos:pos + n_pq] + 1j * x[:, pos + n_pq:]) / np.sqrt(2.0)
        return out

    b_a = map2alm_spin0_batch(mps0 * mask_use[None, :], lmax_q) / Cl_N_q
    # Reuse the exact same masked map2alm for pseudo-BipoSH! (b_a * Cl_N_q == A_p_shard!)
    S_p_shard = biposh_dipole_scores_per_l_batch(b_a * Cl_N_q, b_a * Cl_N_q, lmax_q)
    B = c2r_b(b_a) * sq_Sq_r[None, :]
    X = np.zeros_like(B)
    R = B.copy()
    Z = R * M_diag[None, :]
    P = Z.copy()
    rz = np.sum(R * Z, axis=1)
    bnorm = np.linalg.norm(B, axis=1)
    for _ in range(1, 81):
        ms = alm2map_spin0_batch(r2c_b(P * sq_Sq_r[None, :]), nside_q, lmax_q)
        ao = map2alm_spin0_batch(ms * mask_use[None, :], lmax_q) / Cl_N_q
        AP = P + c2r_b(ao) * sq_Sq_r[None, :]
        pAp = np.sum(P * AP, axis=1)
        alpha = np.where(pAp > 0, rz / np.maximum(pAp, 1e-300), 0.0)
        X += alpha[:, None] * P
        R -= alpha[:, None] * AP
        if float(np.max(np.linalg.norm(R, axis=1) / np.maximum(bnorm, 1e-300))) < 2e-4:
            break
        Z = R * M_diag[None, :]
        rz_new = np.sum(R * Z, axis=1)
        beta = np.where(rz > 0, rz_new / np.maximum(rz, 1e-300), 0.0)
        P = Z + beta[:, None] * P
        rz = rz_new
    U = r2c_b(X * inv_sq_Sq_r[None, :])
    U[:, 0] = U[:, 1] = U[:, alm_index(1, 1, lmax_q)] = 0.0
    S_q_shard = biposh_dipole_scores_per_l_batch(U, U, lmax_q)
    return mask_idx, s0, s1, S_q_shard, S_p_shard


def _slice_alm_lmax_helper(alms_hi, lmax_hi, lmax_lo):
    out = np.empty((alms_hi.shape[0], alm_size(lmax_lo)), dtype=alms_hi.dtype)
    for m in range(lmax_lo + 1):
        i_hi = alm_index(m, m, lmax_hi)
        i_lo = alm_index(m, m, lmax_lo)
        n_l = lmax_lo + 1 - m
        out[:, i_lo:i_lo + n_l] = alms_hi[:, i_hi:i_hi + n_l]
    return out


def _compute_lve_batch_helper(mps_b, pix_lists):
    K = mps_b.shape[0]
    out = np.empty((K, len(pix_lists)), dtype=np.float64)
    for i, idx in enumerate(pix_lists):
        vals = mps_b[:, idx]
        d = vals - vals.mean(axis=1, keepdims=True)
        out[:, i] = np.einsum("ij,ij->i", d, d) / vals.shape[1]
    return out


def _w4_sec3_lve(args):
    kind, b0, b1 = args
    st = _POOL_STATE
    lmax_lv = st["lmax_lv"]
    mask_union = st["mask_union"]
    Mu_pinv = st["Mu_pinv"]
    M_xyz = st["M_xyz"]
    discs = st["discs"]
    if kind == "iso":
        alms = st["alms_3_iso"][b0:b1]
        mps = alm2map_spin0_batch_f32(alms, 256, lmax_lv)
        mps = mps - (mps[:, mask_union] @ Mu_pinv.T) @ M_xyz.T
        res = {r: _compute_lve_batch_helper(mps, discs[r]["pix_lists"]) for r in st["radii_all"]}
    else:
        alms = st["alms_3_sig"][b0:b1]
        p_dot = st["p_dot"]
        mps = alm2map_spin0_batch_f32(alms, 256, lmax_lv) + 0.07 * p_dot[None, :] * alm2map_spin0_batch_f32(
            _slice_alm_lmax_helper(alms, lmax_lv, 64), 256, 64
        )
        mps = mps - (mps[:, mask_union] @ Mu_pinv.T) @ M_xyz.T
        res = {r: _compute_lve_batch_helper(mps, discs[r]["pix_lists"]) for r in st["radii_fit"]}
    return kind, b0, b1, res


def _w5_ecl_mc(idx_job):
    st = _POOL_STATE
    Q1, U1, Q2, U2, cross_freq, n_mc_bb, seed_bb = st["ecl_jobs"][idx_job]
    mask_pol = st["mask_pol"]
    mpol_b = st["mpol_b"]
    cos_ecl64 = st["cos_ecl64"]
    lmax_p = st["lmax_p"]
    Minv_pol78 = st["Minv_pol78"]
    P_dl = st["P_dl"]
    bl2_bin = st["bl2_bin"]
    w1540 = st["w1540"]
    nb = st["nb"]
    E1, B1 = map2alm_spin2(Q1 * mask_pol, U1 * mask_pol, lmax_p)
    E2, B2 = map2alm_spin2(Q2 * mask_pol, U2 * mask_pol, lmax_p)
    def _sm5(c):
        s = np.convolve(np.pad(c, 2, mode="edge"), np.ones(5) / 5.0, mode="valid")
        s[:2] = 0.0
        return np.maximum(s, 0.0)
    nE1, nE2 = _sm5(alm2cl(E1, E1, lmax_p) / mask_pol.mean()), _sm5(alm2cl(E2, E2, lmax_p) / mask_pol.mean())
    nB1, nB2 = _sm5(alm2cl(B1, B1, lmax_p) / mask_pol.mean()), _sm5(alm2cl(B2, B2, lmax_p) / mask_pol.mean())
    if cross_freq:
        pn = np.sqrt(0.5 * (Q1 ** 2 + U1 ** 2) * 0.5 * (Q2 ** 2 + U2 ** 2))
    else:
        pn = 0.5 * ((Q1 - Q2) ** 2 + (U1 - U2) ** 2)
    ce = np.polyfit(cos_ecl64[mpol_b] ** 2, pn[mpol_b], 2)
    w_ecl = np.sqrt(np.clip(np.polyval(ce, cos_ecl64 ** 2), 0.1 * pn[mpol_b].mean(), 10.0 * pn[mpol_b].mean()))
    w_ecl /= np.sqrt(np.mean(w_ecl[mpol_b] ** 2))
    sz_p = alm_size(lmax_p)
    sqE1 = np.zeros(sz_p); sqB1 = np.zeros(sz_p); sqE2 = np.zeros(sz_p); sqB2 = np.zeros(sz_p)
    for m in range(lmax_p + 1):
        i0 = alm_index(m, m, lmax_p)
        sqE1[i0:i0 + lmax_p + 1 - m] = np.sqrt(nE1[m:])
        sqB1[i0:i0 + lmax_p + 1 - m] = np.sqrt(nB1[m:])
        sqE2[i0:i0 + lmax_p + 1 - m] = np.sqrt(nE2[m:])
        sqB2[i0:i0 + lmax_p + 1 - m] = np.sqrt(nB2[m:])
    rng_b = np.random.default_rng(seed_bb)
    def _dq(K, sqE, sqB):
        r1, i1 = rng_b.normal(size=(K, sz_p)), rng_b.normal(size=(K, sz_p))
        aE = ((r1 + 1j * i1) / np.sqrt(2.0)) * sqE[None, :]; aE[:, :lmax_p + 1] = r1[:, :lmax_p + 1] * sqE[None, :lmax_p + 1]
        r2, i2 = rng_b.normal(size=(K, sz_p)), rng_b.normal(size=(K, sz_p))
        aB = ((r2 + 1j * i2) / np.sqrt(2.0)) * sqB[None, :]; aB[:, :lmax_p + 1] = r2[:, :lmax_p + 1] * sqB[None, :lmax_p + 1]
        return alm2map_spin2_batch(aE, aB, 64, lmax_p)
    dBB_mc = np.empty(n_mc_bb)
    wm_e = (mask_pol * w_ecl)[None, :]
    for b0 in range(0, n_mc_bb, 100):
        K = min(100, n_mc_bb - b0)
        Q1s, U1s = _dq(K, sqE1, sqB1)
        Q2s, U2s = _dq(K, sqE2, sqB2)
        E1s, B1s = map2alm_spin2_batch(Q1s * wm_e, U1s * wm_e, lmax_p)
        E2s, B2s = map2alm_spin2_batch(Q2s * wm_e, U2s * wm_e, lmax_p)
        decs = (Minv_pol78 @ np.concatenate([alm2cl_batch(E1s, E2s, lmax_p) @ P_dl.T,
                                             alm2cl_batch(B1s, B2s, lmax_p) @ P_dl.T], axis=1).T).T
        dBB_mc[b0:b0 + K] = (decs[:, nb + 2:nb + 5] / bl2_bin[None, :]) @ w1540
    return idx_job, float(np.std(dBB_mc))


def _w5_5c_mf(k):
    st = _POOL_STATE
    W_mat = st["W_mat"]
    lmax_p = st["lmax_p"]
    aE_k, aB_k = map2alm_spin2_batch(W_mat * st["Q_mf"][k][None, :], W_mat * st["U_mf"][k][None, :], lmax_p)
    return alm2cl_batch(aE_k, aE_k, lmax_p), alm2cl_batch(aB_k, aB_k, lmax_p)


def _w5_5c_base(key):
    st = _POOL_STATE
    W_mat = st["W_mat"]
    Q0, U0 = st["base_maps"][key]
    aE, aB = map2alm_spin2_batch(W_mat * Q0[None, :], W_mat * U0[None, :], st["lmax_p"])
    return key, aE, aB


def _w5_5d_chunk(args):
    b0, b1 = args
    st = _POOL_STATE
    lmax_g = st["lmax_g"]
    w_ecl_n = st["w_ecl_n"]
    w_sym = st["w_sym"]
    aT_sym = st["aT_sym"]
    K = b1 - b0
    sz_g = st["aE_5d"].shape[1]
    Qs, Us = alm2map_spin2_batch(st["aE_5d"][b0:b1], np.zeros((K, sz_g), dtype=np.complex128), 64, lmax_g)
    Qn1, Un1 = alm2map_spin2_batch(st["aEn1_5d"][b0:b1], st["aBn1_5d"][b0:b1], 64, lmax_g)
    Qn2, Un2 = alm2map_spin2_batch(st["aEn2_5d"][b0:b1], st["aBn2_5d"][b0:b1], 64, lmax_g)
    E1_s, _ = map2alm_spin2_batch((Qs + Qn1 * w_ecl_n[None, :]) * w_sym[None, :], (Us + Un1 * w_ecl_n[None, :]) * w_sym[None, :], lmax_g)
    E2_s, _ = map2alm_spin2_batch((Qs + Qn2 * w_ecl_n[None, :]) * w_sym[None, :], (Us + Un2 * w_ecl_n[None, :]) * w_sym[None, :], lmax_g)
    ls_s2 = np.arange(lmax_g, dtype=np.float64)
    f_spin2 = np.zeros(lmax_g, dtype=np.float64)
    f_spin2[2:] = np.sqrt((ls_s2[2:] - 1.0) * (ls_s2[2:] + 3.0)) / (ls_s2[2:] + 1.0)
    SEE_c = biposh_dipole_scores_per_l_batch(E1_s, E2_s, lmax_g) * f_spin2[None, :, None]
    aT_rep = np.broadcast_to(aT_sym[None, :], E1_s.shape)
    STE_c = 0.5 * (
        biposh_dipole_scores_per_l_batch(aT_rep, E2_s, lmax_g)
        + biposh_dipole_scores_per_l_batch(aT_rep, E1_s, lmax_g)
    )
    return b0, b1, SEE_c, STE_c


# =============================================================================
# MAIN VERIFICATION PIPELINE
# =============================================================================

def main():
    t_start = time.time()
    n_workers = min(8, os.cpu_count() or 4)
    mp_ctx = mp.get_context("fork")
    base_dir = os.path.dirname(os.path.abspath(__file__))
    npz_path = os.path.join(base_dir, "pc2771_data.npz")
    prov_path = os.path.join(base_dir, "DATA_PROVENANCE.json")

    print("=" * 80)
    print("PC-002771 OFFLINE VERIFICATION SUITE (stdlib + numpy + scipy ONLY)")
    print("=" * 80)

    # -------------------------------------------------------------------------
    # SECTION 0: Bundle Integrity & SHT / Estimator Unit Cross-Checks
    # -------------------------------------------------------------------------
    print("\n[SECTION 0] Bundle SHA-256 Integrity & SHT / Dipole Injection Unit Cross-Checks")
    with open(prov_path, "r") as f:
        prov = json.load(f)
    h = hashlib.sha256()
    with open(npz_path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    actual_sha = h.hexdigest()
    assert actual_sha == prov["bundle_sha256"], f"SHA-256 mismatch: {actual_sha} != {prov['bundle_sha256']}"
    print(f"  Bundle SHA-256 verified: {actual_sha}")

    data = np.load(npz_path)
    l_th = data["theory_l"]
    lmax_th = int(l_th.max())
    Cl_TT = np.zeros(lmax_th + 1)
    Cl_TE = np.zeros(lmax_th + 1)
    Cl_EE = np.zeros(lmax_th + 1)
    Cl_BB = np.zeros(lmax_th + 1)
    fac_th = 2.0 * np.pi / (l_th.astype(np.float64) * (l_th.astype(np.float64) + 1.0))
    Cl_TT[l_th] = data["theory_D_TT"] * fac_th
    Cl_TE[l_th] = data["theory_D_TE"] * fac_th
    Cl_EE[l_th] = data["theory_D_EE"] * fac_th
    Cl_BB[l_th] = data["theory_D_BB"] * fac_th

    # SHT unit tests: Spin-0 round-trip, Spin-2 pure-E round-trip, and 3-axis pixel modulation recovery
    rng0 = np.random.default_rng(42)
    sz96 = alm_size(96)
    a0 = (rng0.normal(size=sz96) + 1j * rng0.normal(size=sz96)) / np.sqrt(2.0)
    a0[:97] = a0[:97].real * np.sqrt(2.0)
    a0_rec = map2alm_spin0(alm2map_spin0(a0, 64, 96), 96, n_iter=3)
    err_s0 = float(np.linalg.norm(a0_rec - a0) / np.linalg.norm(a0))
    assert err_s0 < 1e-5, f"Spin-0 round-trip error too large: {err_s0}"

    sz64 = alm_size(64)
    aE_u = (rng0.normal(size=sz64) + 1j * rng0.normal(size=sz64)) / np.sqrt(2.0)
    aE_u[:65] = aE_u[:65].real * np.sqrt(2.0)
    aE_u[0] = aE_u[1] = aE_u[alm_index(1, 1, 64)] = 0.0
    Q_u, U_u = alm2map_spin2(aE_u, np.zeros_like(aE_u), 64, 64)
    aE_u2, aB_u2 = map2alm_spin2(Q_u, U_u, 64)
    err_s2 = float(np.linalg.norm(aE_u2 - aE_u) / np.linalg.norm(aE_u))
    leak_s2 = float(np.linalg.norm(aB_u2) / np.linalg.norm(aE_u))
    assert err_s2 < 5e-3 and leak_s2 < 5e-3, f"Spin-2 round-trip error: {err_s2}, {leak_s2}"
    print(f"  SHT round-trip checks: Spin-0 (Nside=64,lmax=96)={err_s0:.2e}, Spin-2 pure-E={err_s2:.2e}, B-leak={leak_s2:.2e}")

    # 3-axis Spin-2 EB Wigner-Eckart & TE pixel-space injection checks
    x64, y64, z64 = pix2vec_ring(64)
    A_inj_eb = np.array([0.08, -0.06, 0.05])
    mod_eb = 1.0 + A_inj_eb[0] * x64 + A_inj_eb[1] * y64 + A_inj_eb[2] * z64
    lmax_eb = 40
    sz40 = alm_size(lmax_eb)
    rng_eb = np.random.default_rng(999)
    A_eb_rec = np.zeros((lmax_eb + 1, 3))
    n_eb = 30
    re_e = rng_eb.normal(size=(n_eb, sz40))
    im_e = rng_eb.normal(size=(n_eb, sz40))
    aE_b = (re_e + 1j * im_e) / np.sqrt(2.0)
    aE_b[:, :lmax_eb + 1] = re_e[:, :lmax_eb + 1]
    aE_b[:, 0] = aE_b[:, 1] = aE_b[:, alm_index(1, 1, lmax_eb)] = 0.0
    Qb, Ub = alm2map_spin2_batch(aE_b, np.zeros_like(aE_b), 64, lmax_eb)
    aEm_b, aBm_b = map2alm_spin2_batch(Qb * mod_eb[None, :], Ub * mod_eb[None, :], lmax_eb)
    for k in range(n_eb):
        S_k = eb_3axis_cross_per_l(aEm_b[k], aBm_b[k], aEm_b[k], aBm_b[k], lmax_eb)
        for l in range(2, lmax_eb + 1):
            A_eb_rec[l] += S_k[l] / (4.0 * (2 * l + 1.0) / (3.0 * l * (l + 1.0)) * n_eb)
    A_eb_mean = A_eb_rec[2:25].mean(axis=0)
    assert np.max(np.abs(A_eb_mean - A_inj_eb)) < 0.01, f"3-axis EB injection failed: {A_eb_mean}"
    print(f"  3-axis parity-odd Delta_l=0 EB Wigner-Eckart injection: true={A_inj_eb}, rec={np.round(A_eb_mean, 4)}")

    # -------------------------------------------------------------------------
    # SECTION 1: Theorem 1 (m=0 / 1506.04405) & Theorem 2 (Bessel-OU Stopping Time)
    # -------------------------------------------------------------------------
    print("\n[SECTION 1] Theorem 1 (Exact m=0 Moments & 1506.04405 Fix) & Theorem 2 (Bessel-OU Stopping-Time Theory)")
    rng1 = np.random.default_rng(12345)
    n_mc1 = 50000
    lmax_mc1 = 16
    S_mc1 = np.zeros((n_mc1, lmax_mc1, 3), dtype=np.float64)
    a_prev = None
    for l in range(2, lmax_mc1 + 1):
        c = Cl_TT[l]
        re0 = rng1.normal(0.0, np.sqrt(c), size=(n_mc1, 1))
        ap = rng1.normal(0.0, np.sqrt(c / 2.0), size=(n_mc1, l)) + 1j * rng1.normal(0.0, np.sqrt(c / 2.0), size=(n_mc1, l))
        signs = np.where((np.arange(1, l + 1) % 2) == 1, -1.0, 1.0)[None, :]
        an = (signs * np.conj(ap))[:, ::-1]
        a_curr = np.concatenate([an, re0.astype(np.complex128), ap], axis=1)
        if a_prev is not None:
            lp = l - 1
            ms = np.arange(-lp, lp + 1, dtype=np.float64)
            denom = np.sqrt((2.0 * lp + 1.0) * (2.0 * lp + 3.0))
            Alm = np.sqrt((lp + 1.0) ** 2 - ms ** 2) / denom
            Blm = np.sqrt((lp + ms + 1.0) * (lp + ms + 2.0) / 2.0) / denom
            p0 = (np.conj(a_prev) * a_curr[:, 1:2 * lp + 2]) @ Alm
            pp = (np.conj(a_prev) * a_curr[:, 2:2 * lp + 3]) @ Blm
            S_mc1[:, lp, 0] = -np.sqrt(2.0) * pp.real
            S_mc1[:, lp, 1] = +np.sqrt(2.0) * pp.imag
            S_mc1[:, lp, 2] = p0.real
        a_prev = a_curr

    max_var_err = 0.0
    for l in [2, 3, 5, 10, 15]:
        c_prod = Cl_TT[l] * Cl_TT[l + 1]
        var_th = ((l + 1.0) / 3.0) * c_prod
        I_ex = ((l + 1.0) / 3.0) * ((Cl_TT[l] + Cl_TT[l + 1]) ** 2 / c_prod)
        ms = np.arange(-l, l + 1, dtype=np.float64)
        Alm = np.sqrt((l + 1.0) ** 2 - ms ** 2) / np.sqrt((2.0 * l + 1.0) * (2.0 * l + 3.0))
        kurt_th = float(6.0 * np.sum(Alm ** 4) / (((l + 1.0) / 3.0) ** 2))
        v_mc = np.var(S_mc1[:, l, :], axis=0)
        max_var_err = max(max_var_err, float(np.max(np.abs(v_mc / var_th - 1.0))))
        k_mc = float(np.mean(S_mc1[:, l, 2] ** 4) / (v_mc[2] ** 2) - 3.0)
        print(f"  l={l:2d}: Var(x,y,z)/Var_th=({v_mc[0]/var_th:.4f},{v_mc[1]/var_th:.4f},{v_mc[2]/var_th:.4f}) | I_l={I_ex:.3f} | kurt_z MC={k_mc:.4f} vs exact={kurt_th:.4f}")
    max_adj = max(abs(float(np.corrcoef(S_mc1[:, l, ax], S_mc1[:, l + 1, ax])[0, 1]))
                  for l in range(2, lmax_mc1 - 1) for ax in range(3))
    assert max_var_err < 0.02 and max_adj < 0.02
    print(f"  Max variance rel err = {max_var_err:.4f}, max adjacent-l |corr| = {max_adj:.4f}")

    # Exact Aiola+ (2015, 1506.04405) Eq. (19) m=0 variance audit
    for a, b in [(2, 2), (2, 10), (2, 63)]:
        inv_vx = (2.0 / 3.0) * (b + a + 2) * (b - a + 1)
        inv_vz_aiola = (4.0 * (b - a + 1) * (a * (2 * b + 3) * (a + b + 4) + (b + 2) * (b + 3))) / (3.0 * (2 * a + 1) * (2 * b + 3))
        excess_ex = sum(4.0 * (l + 1.0) ** 2 / ((2 * l + 1.0) * (2 * l + 3.0)) for l in range(a, b + 1))
        assert abs((inv_vz_aiola - inv_vx) - excess_ex) < 1e-11
        print(f"  Aiola+15 Eq.(19) l=[{a},{b}]: true I={inv_vx:.4f}, Eq.(19) I_z={inv_vz_aiola:.4f} (+{100*(inv_vz_aiola/inv_vx-1):.2f}%, sigma_z bias {100*(np.sqrt(inv_vx/inv_vz_aiola)-1):.2f}%)")

    # Theorem 2: Continuous Bessel-OU PDE vs Kummer 1F1 vs Discrete CK vs 50k Markov-chain MC vs 30k full-alm MC
    I_l = np.zeros(1502)
    w_l_th = np.zeros(1502)
    for l in range(2, 1501):
        I_l[l] = ((l + 1.0) / 3.0) * ((Cl_TT[l] + Cl_TT[l + 1]) ** 2 / (Cl_TT[l] * Cl_TT[l + 1]))
        w_l_th[l] = (Cl_TT[l] + Cl_TT[l + 1]) / (Cl_TT[l] * Cl_TT[l + 1])
    cum_I = np.cumsum(I_l)

    r_list = [3.0, 3.37, 3.5, 3.7, 4.0]
    _POOL_STATE.clear()
    _POOL_STATE.update({"I_l": I_l, "cum_I": cum_I, "r_list": r_list, "Cl_TT": Cl_TT, "Cl_TE": Cl_TE, "Cl_EE": Cl_EE, "w_l_th": w_l_th})
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as ex:
        f_ou = {l2: ex.submit(_w1_bessel_ou_scan, l2) for l2 in [1500, 512, 384, 132, 64]}
        f_fa = ex.submit(_w1_full_alm, None)
        f_s4 = ex.submit(_w1_sec4_mc, None)
        f_w3j = ex.submit(build_spin2_w3j_sq_tensor, 96)
        ou_res = {l2: f_ou[l2].result() for l2 in [64, 132, 384, 512, 1500]}
        p_ck64, p_ck132, p_fa64, p_fa132 = f_fa.result()
        sec4_max_corr_err, sec4_rows = f_s4.result()
        Tp, Tm = f_w3j.result()
    _POOL_STATE.clear()

    for l2 in [64, 132, 384, 512, 1500]:
        l1 = 10
        _, du, rows = ou_res[l2]
        print(f"\n  Bessel-OU Scan l_max in [{l1}, {l2}] (Delta_u={du:.4f}):")
        print(f"    {'r*':>5s} {'p_loc%':>7s} {'ContPDE%':>9s} {'DiscCK%':>9s} {'MC_1D%':>8s} {'MC_2Dg%':>8s} {'lam0_FD':>9s} {'lam0_1F1':>9s}")
        for r, p_loc, p_cont, p_ck, p_mc1, p_mc2, lam_fd, lam_1f1 in rows:
            assert abs(lam_fd - lam_1f1) < 2e-4, f"Kummer vs FD mismatch: {lam_fd} vs {lam_1f1}"
            assert abs(p_ck - p_mc1) < 0.006, f"DiscCK vs MC_1D mismatch at r={r}, l2={l2}: {p_ck} vs {p_mc1}"
            print(f"    {r:5.2f} {100*p_loc:7.3f} {100*p_cont:9.3f} {100*p_ck:9.3f} {100*p_mc1:8.3f} {100*p_mc2:8.3f} {lam_fd:9.5f} {lam_1f1:9.5f}")

    # 30,000 exact full-a_{lm} quadratic skies on [10, 64] & [10, 132] (quantifying low-l kurtosis shift)
    print("\n  Full-a_{lm} Quadratic MC (30k skies) vs DiscCK at r*=3.37:")
    print(f"    [10, 64]: DiscCK={100*p_ck64:.3f}% vs FullAlmMC={100*p_fa64:.3f}% (kurtosis excess +{100*(p_fa64-p_ck64):.2f}%)")
    print(f"    [10,132]: DiscCK={100*p_ck132:.3f}% vs FullAlmMC={100*p_fa132:.3f}% (kurtosis excess +{100*(p_fa132-p_ck132):.2f}%)")
    assert p_fa64 > p_ck64 and p_fa132 > p_ck132

    # -------------------------------------------------------------------------
    # SECTION 2: Pillar 1 Real-Data Multi-Frequency/Multi-Satellite BipoSH (l=2..384) & Ecliptic Variance
    # -------------------------------------------------------------------------
    print("\n[SECTION 2] Real Planck PR3 & WMAP-9 BipoSH Audit (l=2..384) & Ecliptic Variance Decomposition")
    mask_int = data["pr3_mask_int_256"].astype(np.float64)
    alm_m = map2alm_spin0(mask_int, 256)
    ls_m = np.arange(257, dtype=np.float64)
    sig_ap = np.radians(1.5) / np.sqrt(8.0 * np.log(2.0))
    bl_ap = np.exp(-0.5 * ls_m * (ls_m + 1.0) * sig_ap ** 2)
    for m in range(257):
        i0 = alm_index(m, m, 256)
        alm_m[i0:i0 + (257 - m)] *= bl_ap[m:]
    w_ap = np.clip((np.clip(alm2map_spin0(alm_m, 256, 256), 0.0, 1.0) * mask_int - 0.5) * 2.0, 0.0, 1.0)
    fsky_ap = float(np.mean(w_ap ** 2))
    print(f"  PR3 Int apodized mask: mean(w)={w_ap.mean():.4f}, fsky_w2={fsky_ap:.4f}")

    lmax_T = 384
    ls_T = np.arange(lmax_T + 1, dtype=np.float64)
    # Effective Nside=256 pixel+beam transfer measured directly from SMICA HM1 x HM2
    a_s1 = data["almT_pr3_smica_hm1"].astype(np.complex128)
    a_s2 = data["almT_pr3_smica_hm2"].astype(np.complex128)
    cl_obs_s = alm2cl(a_s1, a_s2, lmax_T) / fsky_ap
    ratio_s = np.clip(cl_obs_s[20:360] / Cl_TT[20:360], 0.05, 2.0)
    ll_s = ls_T[20:360] * (ls_T[20:360] + 1.0)
    alpha_eff = float(-np.sum(ll_s * np.log(ratio_s)) / np.sum(ll_s * ll_s))
    W_eff = np.exp(-0.5 * alpha_eff * ls_T * (ls_T + 1.0))
    Cl_sim_T = Cl_TT[:lmax_T + 1] * (W_eff ** 2)
    Cl_sim_T[:2] = 0.0

    # Real-data BipoSH scores on exact w_ap mask
    real_S = {}
    for pipe in ["commander", "sevem", "smica", "nilc", "smica_nosz"]:
        a1 = data[f"almT_pr3_{pipe}_hm1"].astype(np.complex128)
        a2 = data[f"almT_pr3_{pipe}_hm2"].astype(np.complex128)
        real_S[f"PR3_{pipe}"] = biposh_dipole_scores_per_l(a1, a2, lmax_T, 0, 0)
    for freq in ["100", "143", "217"]:
        af = data[f"almT_pr3_sevem_{freq}"].astype(np.complex128)
        real_S[f"PR3_sevem_{freq}"] = biposh_dipole_scores_per_l(af, af, lmax_T, 0, 0)
    for wk in ["ilc", "Q", "V", "W"]:
        aw = data[f"almT_wmap9_{wk}"].astype(np.complex128)
        real_S[f"WMAP9_{wk}"] = biposh_dipole_scores_per_l(aw, aw, 128, 0, 0)

    # Inter-pipeline & inter-frequency temperature difference-map RMS (l=2..64)
    def diff_rms_l64(aA, aB, lmd):
        cl_d = alm2cl(aA - aB, aA - aB, lmd) / fsky_ap
        ls64 = np.arange(2, 65, dtype=np.float64)
        rms = float(np.sqrt(np.sum((2 * ls64 + 1) / (4 * np.pi) * cl_d[2:65])))
        pfrac = float(np.sum((2 * ls64 + 1) * cl_d[2:65]) / np.sum((2 * ls64 + 1) * Cl_TT[2:65]))
        return rms, pfrac

    a_sm_avg = 0.5 * (data["almT_pr3_smica_hm1"].astype(np.complex128) + data["almT_pr3_smica_hm2"].astype(np.complex128))
    a_ns_avg = 0.5 * (data["almT_pr3_smica_nosz_hm1"].astype(np.complex128) + data["almT_pr3_smica_nosz_hm2"].astype(np.complex128))
    a_co_avg = 0.5 * (data["almT_pr3_commander_hm1"].astype(np.complex128) + data["almT_pr3_commander_hm2"].astype(np.complex128))
    a_se_avg = 0.5 * (data["almT_pr3_sevem_hm1"].astype(np.complex128) + data["almT_pr3_sevem_hm2"].astype(np.complex128))
    for dname, aA, aB, lmd in [
        ("SMICA - SMICA_noSZ", a_sm_avg, a_ns_avg, lmax_T),
        ("Commander - SMICA", a_co_avg, a_sm_avg, lmax_T),
        ("SEVEM - SMICA", a_se_avg, a_sm_avg, lmax_T),
        ("SEVEM100 - SEVEM217", data["almT_pr3_sevem_100"].astype(np.complex128), data["almT_pr3_sevem_217"].astype(np.complex128), lmax_T),
        ("WMAP9_V - WMAP9_W", data["almT_wmap9_V"].astype(np.complex128), data["almT_wmap9_W"].astype(np.complex128), 128),
    ]:
        rms_d, pf_d = diff_rms_l64(aA, aB, lmd)
        print(f"  Diff {dname:20s}: RMS(l=2..64) = {rms_d:.3f} uK (power frac = {pf_d:.2e})")
        assert pf_d < 5e-3

    # Verify exact vectorized batch BipoSH matches per-map reference to machine precision
    S_ref_chk = biposh_dipole_scores_per_l(a_s1, a_s2, lmax_T, 0, 0)
    S_bat_chk = biposh_dipole_scores_per_l_batch(a_s1[None, :], a_s2[None, :], lmax_T)[0]
    assert np.max(np.abs(S_bat_chk - S_ref_chk)) < 1e-11, "Batch BipoSH mismatch!"

    # Calibrate cut-sky mean-field M_l, 3x3 mask response Lambda_l, empirical covariance, and l_max-scan
    # via 1000 masked isotropic simulations (Nside=256, lmax=384)
    x256, y256, z256 = pix2vec_ring(256)
    good_w = w_ap > 0
    M_w = np.column_stack([np.ones(good_w.sum()), x256[good_w], y256[good_w], z256[good_w]])
    wt_w = w_ap[good_w]
    Mw_pinv = np.linalg.pinv(M_w * wt_w[:, None])
    M_xyz = np.column_stack([np.ones(len(x256)), x256, y256, z256])
    W_proj_full = np.zeros((len(x256), 4), dtype=np.float64)
    W_proj_full[good_w] = (Mw_pinv * wt_w[None, :]).T

    def prep_batch(mp_b, inplace=False):
        coefs = mp_b @ W_proj_full
        out = mp_b if inplace else mp_b.copy()
        out -= coefs @ M_xyz.T
        out *= w_ap[None, :]
        return out

    n_sim_T = 1000
    n_cal_T = 60
    rng_T = np.random.default_rng(2771)
    sz_T = alm_size(lmax_T)
    sq_T = np.zeros(sz_T)
    for m in range(lmax_T + 1):
        i0 = alm_index(m, m, lmax_T)
        sq_T[i0:i0 + (lmax_T + 1 - m)] = np.sqrt(Cl_sim_T[m:])
    S_sims_T = np.zeros((n_sim_T, lmax_T, 3))
    S_resp_T = np.zeros((3, lmax_T, 3))
    axes_256 = [x256, y256, z256]
    t_s1 = time.time()
    # Pre-warm Nside=256 basis before fork so all workers share it read-only via COW
    _get_spin0_basis_f32(256, lmax_T)
    alms_2a = np.empty((n_sim_T, sz_T), dtype=np.complex64)
    for b0 in range(0, n_sim_T, 50):
        K = min(50, n_sim_T - b0)
        re = rng_T.normal(size=(K, sz_T))
        im = rng_T.normal(size=(K, sz_T))
        alms = ((re + 1j * im) / np.sqrt(2.0)) * sq_T[None, :]
        alms[:, :lmax_T + 1] = re[:, :lmax_T + 1] * sq_T[None, :lmax_T + 1]
        alms_2a[b0:b0 + K] = alms.astype(np.complex64)
    _POOL_STATE.clear()
    _POOL_STATE.update({
        "alms_2a": alms_2a, "lmax_T": lmax_T, "n_sim_T": n_sim_T, "n_cal_T": n_cal_T,
        "W_proj_full": W_proj_full, "M_xyz": M_xyz, "w_ap": w_ap, "axes_256": axes_256,
    })
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as ex:
        for b0, S_chunk, S_resp_part in ex.map(_w2_sec2a_batch, range(0, n_sim_T, 50)):
            S_sims_T[b0:b0 + len(S_chunk)] = S_chunk
            if S_resp_part is not None:
                S_resp_T += S_resp_part
    _POOL_STATE.clear()
    del alms_2a
    print(f"  Calibrated cut-sky T BipoSH ({n_sim_T} masked sims + {n_cal_T}x3 cal, Nside=256, lmax={lmax_T}) in {time.time()-t_s1:.1f}s")

    M_l_T = S_sims_T.mean(axis=0)
    loo_fac = n_sim_T / (n_sim_T - 1.0)
    w_l_T = np.zeros(lmax_T)
    I_f_T = np.zeros(lmax_T)
    for l in range(2, lmax_T):
        w_l_T[l] = (Cl_sim_T[l] + Cl_sim_T[l + 1]) / (Cl_sim_T[l] * Cl_sim_T[l + 1])
        I_f_T[l] = ((l + 1.0) / 3.0) * ((Cl_sim_T[l] + Cl_sim_T[l + 1]) ** 2 / (Cl_sim_T[l] * Cl_sim_T[l + 1]))

    print(f"  2A. Real-Data Cut-Sky Deconvolved BipoSH (Simulation-Calibrated Local p-Values, N_sim={n_sim_T} LOO):")
    for la, lb in [(2, 64), (2, 67), (65, 128), (129, 256), (257, 384), (65, 384), (2, 384)]:
        Lam = np.column_stack([np.sum(w_l_T[la:lb, None] * S_resp_T[ax, la:lb], axis=0) for ax in range(3)])
        Linv = np.linalg.inv(Lam)
        sig_th = float(1.0 / np.sqrt(np.sum(I_f_T[la:lb]) * fsky_ap))
        Xs_T = np.sum(w_l_T[None, la:lb, None] * (S_sims_T[:, la:lb] - M_l_T[None, la:lb]) * loo_fac, axis=1)
        As_T = (Linv @ Xs_T.T).T
        cov_T = np.cov(As_T.T)
        iCov_T = np.linalg.inv(cov_T)
        std_xyz = np.sqrt(np.diag(cov_T))
        sig_rms = float(np.sqrt(np.trace(cov_T) / 3.0))
        amps_s = np.linalg.norm(As_T, axis=1)
        rmah_s = np.sqrt(np.einsum("ij,jk,ik->i", As_T, iCov_T, As_T))
        print(f"  Window l=[{la:3d},{lb:3d}] (sig_th={sig_th:.4f}, sig_rms={sig_rms:.4f}, std_xyz=[{std_xyz[0]:.4f},{std_xyz[1]:.4f},{std_xyz[2]:.4f}]):")
        keys_w = ["PR3_commander", "PR3_smica", "PR3_smica_nosz", "PR3_sevem", "PR3_nilc",
                  "PR3_sevem_100", "PR3_sevem_143", "PR3_sevem_217"]
        if lb <= 128:
            keys_w += ["WMAP9_ilc", "WMAP9_Q", "WMAP9_V", "WMAP9_W"]
        amps_l64 = []
        for k in keys_w:
            Xd = np.sum(w_l_T[la:lb, None] * (real_S[k][la:lb] - M_l_T[la:lb]), axis=0)
            Ad = Linv @ Xd
            amp = float(np.linalg.norm(Ad))
            ld, bd = vec2lb(Ad)
            R_iso = amp / sig_th
            R_mah = float(np.sqrt(Ad @ iCov_T @ Ad))
            p_sim_a = float((np.sum(amps_s >= amp) + 1) / (n_sim_T + 1))
            p_sim_m = float((np.sum(rmah_s >= R_mah) + 1) / (n_sim_T + 1))
            p_mb_m = mb_survival(R_mah)
            print(f"    {k:15s}: A={amp:.4f} ({ld:5.1f},{bd:+5.1f}) | p_sim(|A|)={100*p_sim_a:5.2f}% | "
                  f"R_mah={R_mah:.2f} (p_sim={100*p_sim_m:5.2f}%, p_MB={100*p_mb_m:5.2f}%) [uncal R_th={R_iso:.2f}]")
            if (la, lb) == (2, 64) and k.startswith("PR3_"):
                amps_l64.append(amp)
                if k in ("PR3_commander", "PR3_smica", "PR3_sevem", "PR3_nilc"):
                    assert p_sim_a > 0.008 and p_sim_m > 0.012, f"Unexpectedly low calibrated p_sim for {k}: {p_sim_a}, {p_sim_m}"
            if (la, lb) == (65, 384) and k == "PR3_commander":
                assert p_sim_a > 0.25 and p_sim_m > 0.25, "High-l [65,384] Commander should be null!"
        if (la, lb) == (2, 64):
            assert (max(amps_l64) - min(amps_l64)) / np.mean(amps_l64) < 0.04, "Achromaticity violated!"

    # Direct Masked-Simulation l_max-Scan Look-Elsewhere Probabilities (l_min=2, l_max in [10, 64], [10, 132], [10, 384])
    print(f"\n  Direct Masked-Simulation l_max-Scan Look-Elsewhere PTEs (N_sim={n_sim_T} LOO, PR3 maps):")
    cum_X_sims = np.cumsum(w_l_T[None, :, None] * (S_sims_T - M_l_T[None, :, :]) * loo_fac, axis=1)
    cum_Resp = np.cumsum(np.stack([w_l_T[:, None] * S_resp_T[ax] for ax in range(3)], axis=0), axis=1)
    pr3_keys = ["PR3_commander", "PR3_smica", "PR3_smica_nosz", "PR3_sevem", "PR3_nilc",
                "PR3_sevem_100", "PR3_sevem_143", "PR3_sevem_217"]
    cum_X_real = {k: np.cumsum(w_l_T[:, None] * (real_S[k] - M_l_T), axis=0) for k in pr3_keys}

    lmax_grid = np.arange(10, lmax_T + 1)
    n_g = len(lmax_grid)
    amp_s_g = np.empty((n_sim_T, n_g))
    rmah_s_g = np.empty((n_sim_T, n_g))
    rrms_s_g = np.empty((n_sim_T, n_g))
    pa_s_g = np.empty((n_sim_T, n_g))
    pm_s_g = np.empty((n_sim_T, n_g))
    amp_r_g = {k: np.empty(n_g) for k in pr3_keys}
    rmah_r_g = {k: np.empty(n_g) for k in pr3_keys}
    rrms_r_g = {k: np.empty(n_g) for k in pr3_keys}
    p_emp_a_g = {k: np.empty(n_g) for k in pr3_keys}
    p_emp_m_g = {k: np.empty(n_g) for k in pr3_keys}
    dir_r_g = {k: np.empty((n_g, 2)) for k in pr3_keys}

    for ig, lb in enumerate(lmax_grid):
        Lam = np.column_stack([cum_Resp[ax, lb - 1] for ax in range(3)])
        Linv = np.linalg.inv(Lam)
        As = (Linv @ cum_X_sims[:, lb - 1, :].T).T
        cov = np.cov(As.T)
        iCov = np.linalg.inv(cov)
        srms = float(np.sqrt(np.trace(cov) / 3.0))
        aa = np.linalg.norm(As, axis=1)
        rm = np.sqrt(np.einsum("ij,jk,ik->i", As, iCov, As))
        amp_s_g[:, ig] = aa
        rmah_s_g[:, ig] = rm
        rrms_s_g[:, ig] = aa / srms
        ord_a = np.argsort(-aa)
        rk_a = np.empty(n_sim_T, dtype=np.float64)
        rk_a[ord_a] = np.arange(1, n_sim_T + 1)
        pa_s_g[:, ig] = rk_a / n_sim_T
        ord_m = np.argsort(-rm)
        rk_m = np.empty(n_sim_T, dtype=np.float64)
        rk_m[ord_m] = np.arange(1, n_sim_T + 1)
        pm_s_g[:, ig] = rk_m / n_sim_T
        for k in pr3_keys:
            Ar = Linv @ cum_X_real[k][lb - 1]
            am = float(np.linalg.norm(Ar))
            rmr = float(np.sqrt(Ar @ iCov @ Ar))
            amp_r_g[k][ig] = am
            rmah_r_g[k][ig] = rmr
            rrms_r_g[k][ig] = am / srms
            dir_r_g[k][ig] = vec2lb(Ar)
            p_emp_a_g[k][ig] = float((np.sum(aa >= am) + 1) / (n_sim_T + 1))
            p_emp_m_g[k][ig] = float((np.sum(rm >= rmr) + 1) / (n_sim_T + 1))

    for k in ["PR3_commander", "PR3_smica"]:
        print(f"    Cumulative profile [{k}]:")
        for l_chk in [37, 64, 67, 68, 102, 132, 186, 193, 220, 240, 243, 384]:
            ig = l_chk - 10
            print(f"      l_max={l_chk:3d}: A={amp_r_g[k][ig]:.4f} ({dir_r_g[k][ig,0]:5.1f},{dir_r_g[k][ig,1]:+5.1f}) | "
                  f"R_rms={rrms_r_g[k][ig]:.2f} (p_sim={100*p_emp_a_g[k][ig]:5.2f}%) | "
                  f"R_mah={rmah_r_g[k][ig]:.2f} (p_sim={100*p_emp_m_g[k][ig]:5.2f}%)")

    for l_hi in [64, 132, 384]:
        m_idx = lmax_grid <= l_hi
        max_rrms_s = np.max(rrms_s_g[:, m_idx], axis=1)
        max_rmah_s = np.max(rmah_s_g[:, m_idx], axis=1)
        min_pa_s = np.min(pa_s_g[:, m_idx], axis=1)
        min_pm_s = np.min(pm_s_g[:, m_idx], axis=1)
        print(f"    Scan l_max in [10, {l_hi:3d}]:")
        for k in pr3_keys:
            rr_max = float(np.max(rrms_r_g[k][m_idx]))
            l_rr = int(lmax_grid[m_idx][np.argmax(rrms_r_g[k][m_idx])])
            pte_rr = float((np.sum(max_rrms_s >= rr_max) + 1) / (n_sim_T + 1))
            rm_max = float(np.max(rmah_r_g[k][m_idx]))
            l_rm = int(lmax_grid[m_idx][np.argmax(rmah_r_g[k][m_idx])])
            pte_rm = float((np.sum(max_rmah_s >= rm_max) + 1) / (n_sim_T + 1))
            pa_eq_arr = (np.sum(amp_s_g[:, m_idx] >= amp_r_g[k][m_idx][None, :], axis=0) + 1) / n_sim_T
            pa_min_eq = float(np.min(pa_eq_arr))
            l_pa = int(lmax_grid[m_idx][np.argmin(pa_eq_arr)])
            pte_pa = float((np.sum(min_pa_s <= pa_min_eq) + 1) / (n_sim_T + 1))
            pm_eq_arr = (np.sum(rmah_s_g[:, m_idx] >= rmah_r_g[k][m_idx][None, :], axis=0) + 1) / n_sim_T
            pm_min_eq = float(np.min(pm_eq_arr))
            pte_pm = float((np.sum(min_pm_s <= pm_min_eq) + 1) / (n_sim_T + 1))
            print(f"      {k:14s}: min_p(|A|)={100*pa_min_eq:4.2f}%@l={l_pa:3d} -> PTE_scan(|A|)={100*pte_pa:5.2f}% | "
                  f"max_Rrms={rr_max:.2f}@l={l_rr:3d} -> PTE={100*pte_rr:5.2f}% | "
                  f"max_Rmah={rm_max:.2f}@l={l_rm:3d} -> PTE(Rmah)={100*pte_rm:5.2f}% [emp={100*pte_pm:5.2f}%]")
            if l_hi == 132 and k in ("PR3_commander", "PR3_smica", "PR3_sevem", "PR3_nilc"):
                assert 0.04 < pte_pa < 0.12 and 0.08 < pte_rm < 0.18

    # -------------------------------------------------------------------------
    # SECTION 2B: Amplitude Reconciliation — Exact C^-1 QML vs Cut-Sky Pseudo-BipoSH (Nside=64, lmax=96)
    # -------------------------------------------------------------------------
    print("\n  2B. Amplitude Reconciliation: Exact C^-1-Filtered QML vs Cut-Sky Pseudo-BipoSH (Nside=64, lmax=96):")
    t_q0 = time.time()
    nside_q = 64
    lmax_q = 96
    npix_q = 12 * nside_q * nside_q
    sz_q = alm_size(lmax_q)
    n_real_q = (lmax_q + 1) ** 2
    n_pq = sz_q - (lmax_q + 1)

    x64_q, y64_q, z64_q = pix2vec_ring(nside_q)
    alm_m256_q = map2alm_spin0(mask_int, 128)
    mask64_bin = (alm2map_spin0(alm_m256_q, nside_q, 128) > 0.5).astype(np.float64)
    ls_m64 = np.arange(129, dtype=np.float64)
    bl_ap64 = np.exp(-0.5 * ls_m64 * (ls_m64 + 1.0) * sig_ap ** 2)
    alm_m64_ap = alm_m256_q.copy()
    for m in range(129):
        i0 = alm_index(m, m, 128)
        alm_m64_ap[i0:i0 + 129 - m] *= bl_ap64[m:]
    w_ap64 = np.clip((np.clip(alm2map_spin0(alm_m64_ap, nside_q, 128), 0.0, 1.0) * mask64_bin - 0.5) * 2.0, 0.0, 1.0)

    Cl_q = Cl_TT[:lmax_q + 1].copy()
    Cl_q[0] = Cl_q[1] = 0.0
    sq_Sq_c = np.zeros(sz_q)
    Sq_c = np.zeros(sz_q)
    for m in range(lmax_q + 1):
        i0 = alm_index(m, m, lmax_q)
        sq_Sq_c[i0:i0 + lmax_q + 1 - m] = np.sqrt(Cl_q[m:])
        Sq_c[i0:i0 + lmax_q + 1 - m] = Cl_q[m:]
    sq_Sq_r = np.concatenate([sq_Sq_c[:lmax_q + 1], sq_Sq_c[lmax_q + 1:], sq_Sq_c[lmax_q + 1:]])
    Sq_r = np.concatenate([Sq_c[:lmax_q + 1], Sq_c[lmax_q + 1:], Sq_c[lmax_q + 1:]])
    inv_sq_Sq_r = np.where(sq_Sq_r > 0, 1.0 / np.where(sq_Sq_r > 0, sq_Sq_r, 1.0), 0.0)
    Cl_N_q = 0.10  # uK^2 regularization floor (<< Cl_TT[64]=1.56 uK^2)
    M4_q_full = np.column_stack([np.ones(npix_q), x64_q, y64_q, z64_q])

    def cinv_filter_batch(mps, mask_use, tol=2e-4, maxiter=80):
        K = mps.shape[0]
        fsky = float(np.mean(mask_use))
        M_diag = 1.0 / (1.0 + fsky * Sq_r / Cl_N_q)
        good = mask_use > 0
        M4 = np.column_stack([np.ones(good.sum()), x64_q[good], y64_q[good], z64_q[good]])
        wt = mask_use[good]
        Mw_pinv_q = np.linalg.pinv(M4 * wt[:, None])
        c4 = (mps[:, good] * wt[None, :]) @ Mw_pinv_q.T
        mps0 = mps - c4 @ M4_q_full.T

        def c2r_b(a):
            out = np.empty((K, n_real_q), dtype=np.float64)
            out[:, :lmax_q + 1] = a[:, :lmax_q + 1].real
            pos = lmax_q + 1
            ap = a[:, lmax_q + 1:]
            out[:, pos:pos + n_pq] = ap.real * np.sqrt(2.0)
            out[:, pos + n_pq:] = ap.imag * np.sqrt(2.0)
            return out

        def r2c_b(x):
            out = np.empty((K, sz_q), dtype=np.complex128)
            out[:, :lmax_q + 1] = x[:, :lmax_q + 1]
            pos = lmax_q + 1
            out[:, lmax_q + 1:] = (x[:, pos:pos + n_pq] + 1j * x[:, pos + n_pq:]) / np.sqrt(2.0)
            return out

        def A_apply(Y):
            a = r2c_b(Y * sq_Sq_r[None, :])
            ms = alm2map_spin0_batch(a, nside_q, lmax_q)
            ao = map2alm_spin0_batch(ms * mask_use[None, :], lmax_q) / Cl_N_q
            return Y + c2r_b(ao) * sq_Sq_r[None, :]

        b_a = map2alm_spin0_batch(mps0 * mask_use[None, :], lmax_q) / Cl_N_q
        B = c2r_b(b_a) * sq_Sq_r[None, :]
        X = np.zeros_like(B)
        R = B.copy()
        Z = R * M_diag[None, :]
        P = Z.copy()
        rz = np.sum(R * Z, axis=1)
        bnorm = np.linalg.norm(B, axis=1)
        for _ in range(1, maxiter + 1):
            AP = A_apply(P)
            pAp = np.sum(P * AP, axis=1)
            alpha = np.where(pAp > 0, rz / np.maximum(pAp, 1e-300), 0.0)
            X += alpha[:, None] * P
            R -= alpha[:, None] * AP
            if float(np.max(np.linalg.norm(R, axis=1) / np.maximum(bnorm, 1e-300))) < tol:
                break
            Z = R * M_diag[None, :]
            rz_new = np.sum(R * Z, axis=1)
            beta = np.where(rz > 0, rz_new / np.maximum(rz, 1e-300), 0.0)
            P = Z + beta[:, None] * P
            rz = rz_new
        U = r2c_b(X * inv_sq_Sq_r[None, :])
        U[:, 0] = U[:, 1] = U[:, alm_index(1, 1, lmax_q)] = 0.0
        return U

    real_q_names = ["pr3_commander", "pr3_smica", "pr3_smica_nosz", "pr3_sevem", "pr3_nilc", "wmap9_ilc"]
    real_q_mps = []
    for k in real_q_names:
        af = data[f"almFull256_{k}"].astype(np.complex128)
        af_q = np.zeros(sz_q, dtype=np.complex128)
        for m in range(lmax_q + 1):
            af_q[alm_index(m, m, lmax_q):alm_index(m, m, lmax_q) + lmax_q + 1 - m] = af[alm_index(m, m, 256):alm_index(m, m, 256) + lmax_q + 1 - m]
        real_q_mps.append(alm2map_spin0(af_q, nside_q, lmax_q))
    real_q_mps = np.array(real_q_mps)

    n_qs = 160
    n_qc = 30
    rng_q = np.random.default_rng(2018)
    rq_e = rng_q.normal(size=(n_qs, sz_q))
    iq_e = rng_q.normal(size=(n_qs, sz_q))
    a_q_sims = ((rq_e + 1j * iq_e) / np.sqrt(2.0)) * sq_Sq_c[None, :]
    a_q_sims[:, :lmax_q + 1] = rq_e[:, :lmax_q + 1] * sq_Sq_c[None, :lmax_q + 1]
    mps_q_sim = alm2map_spin0_batch(a_q_sims, nside_q, lmax_q)

    axes64_q = [x64_q, y64_q, z64_q]
    A_inj_q = 0.063 * lb2vec(225.0, -20.0)
    mod_inj_q = 1.0 + A_inj_q[0] * x64_q + A_inj_q[1] * y64_q + A_inj_q[2] * z64_q
    w_q = np.zeros(lmax_q)
    w_p64 = np.zeros(lmax_q)
    for l in range(2, lmax_q):
        w_q[l] = Cl_TT[l] + Cl_TT[l + 1]
        w_p64[l] = (Cl_TT[l] + Cl_TT[l + 1]) / (Cl_TT[l] * Cl_TT[l + 1])

    # Stack all (real + sims + 3*cal + inj) maps into a SINGLE batched CG solve per mask for peak BLAS throughput!
    n_qr = len(real_q_mps)
    mps_q_all = np.concatenate(
        [real_q_mps, mps_q_sim]
        + [mps_q_sim[:n_qc] * (1.0 + 0.10 * axes64_q[ax])[None, :] for ax in range(3)]
        + [mps_q_sim[:n_qc] * mod_inj_q[None, :]],
        axis=0,
    )

    # Pre-warm Nside=64 basis before fork and solve both masks in parallel (unsharded for bit-identical CG stopping)
    _get_spin0_basis(nside_q, lmax_q)
    mask_specs_2b = [
        ("Binary PR3 common mask (fsky=0.785)", mask64_bin),
        ("Apodized w_ap mask (fsky_w2=0.697)", w_ap64),
    ]
    n_tot_q = mps_q_all.shape[0]
    shard_jobs = [(0, 0, n_tot_q), (1, 0, n_tot_q)]
    _POOL_STATE.clear()
    _POOL_STATE.update({
        "mps_q_all": mps_q_all, "masks_2b": [m for _, m in mask_specs_2b],
        "xyz64_q": (x64_q, y64_q, z64_q), "sq_Sq_r": sq_Sq_r, "Sq_r": Sq_r, "inv_sq_Sq_r": inv_sq_Sq_r,
        "M4_q_full": M4_q_full, "Cl_N_q": Cl_N_q, "nside_q": nside_q, "lmax_q": lmax_q,
        "sz_q": sz_q, "n_real_q": n_real_q, "n_pq": n_pq,
    })
    S_q_by_mask = [np.empty((n_tot_q, lmax_q, 3)) for _ in range(2)]
    S_p_by_mask = [np.empty((n_tot_q, lmax_q, 3)) for _ in range(2)]
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as ex:
        for mi, s0, s1, sq_c, sp_c in ex.map(_w3_sec2b_shard, shard_jobs):
            S_q_by_mask[mi][s0:s1] = sq_c
            S_p_by_mask[mi][s0:s1] = sp_c
    _POOL_STATE.clear()

    for mask_idx, (mask_lbl, m_use) in enumerate(mask_specs_2b):
        S_q_all = S_q_by_mask[mask_idx]
        S_q_real = S_q_all[:n_qr]
        S_q_sims = S_q_all[n_qr:n_qr + n_qs]
        S_q_resp = np.zeros((3, lmax_q, 3))
        for ax in range(3):
            s0 = n_qr + n_qs + ax * n_qc
            S_q_resp[ax] = np.mean(S_q_all[s0:s0 + n_qc] - S_q_sims[:n_qc], axis=0) / 0.10
        S_q_inj = S_q_all[n_qr + n_qs + 3 * n_qc:]

        S_p_all = S_p_by_mask[mask_idx]
        S_p_real = S_p_all[:n_qr]
        S_p_sims = S_p_all[n_qr:n_qr + n_qs]
        S_p_resp = np.zeros((3, lmax_q, 3))
        for ax in range(3):
            s0 = n_qr + n_qs + ax * n_qc
            S_p_resp[ax] = np.mean(S_p_all[s0:s0 + n_qc] - S_p_sims[:n_qc], axis=0) / 0.10
        S_p_inj = S_p_all[n_qr + n_qs + 3 * n_qc:]

        print(f"    Mask: {mask_lbl}")
        loo_q = n_qs / (n_qs - 1.0)
        for la, lb in [(2, 64), (2, 67)]:
            Mq = S_q_sims.mean(axis=0)
            Lam_q = np.column_stack([np.sum(w_q[la:lb, None] * S_q_resp[ax, la:lb], axis=0) for ax in range(3)])
            Li_q = np.linalg.inv(Lam_q)
            Aq_s = (Li_q @ np.sum(w_q[None, la:lb, None] * (S_q_sims[:, la:lb] - Mq[None, la:lb]) * loo_q, axis=1).T).T
            cov_q = np.cov(Aq_s.T); std_q = np.sqrt(np.diag(cov_q)); iCq = np.linalg.inv(cov_q)
            Aq_inj_rec = (Li_q @ np.sum(w_q[None, la:lb, None] * (S_q_inj[:, la:lb] - S_q_sims[:n_qc, la:lb]), axis=1).T).T

            Mp = S_p_sims.mean(axis=0)
            Lam_p = np.column_stack([np.sum(w_p64[la:lb, None] * S_p_resp[ax, la:lb], axis=0) for ax in range(3)])
            Li_p = np.linalg.inv(Lam_p)
            Ap_s = (Li_p @ np.sum(w_p64[None, la:lb, None] * (S_p_sims[:, la:lb] - Mp[None, la:lb]) * loo_q, axis=1).T).T
            cov_p = np.cov(Ap_s.T); std_p = np.sqrt(np.diag(cov_p)); iCp = np.linalg.inv(cov_p)
            Ap_inj_rec = (Li_p @ np.sum(w_p64[None, la:lb, None] * (S_p_inj[:, la:lb] - S_p_sims[:n_qc, la:lb]), axis=1).T).T

            amp_diff = np.linalg.norm(Ap_s, axis=1) - np.linalg.norm(Aq_s, axis=1)
            q_rec_amp = float(np.linalg.norm(Aq_inj_rec.mean(0)))
            p_rec_amp = float(np.linalg.norm(Ap_inj_rec.mean(0)))
            assert abs(q_rec_amp - 0.063) / 0.063 < 0.03 and abs(p_rec_amp - 0.063) / 0.063 < 0.03
            print(f"      l=[{la},{lb}] Inj(0.0630)-> QML={q_rec_amp:.4f}, Pseudo={p_rec_amp:.4f} | "
                  f"QML std={np.round(std_q,4)}, Pseudo std={np.round(std_p,4)} | "
                  f"|Ap|-|Aq|={np.mean(amp_diff):+.4f}±{np.std(amp_diff):.4f}")
            for idx, k in enumerate(real_q_names):
                Aq_r = Li_q @ np.sum(w_q[la:lb, None] * (S_q_real[idx, la:lb] - Mq[la:lb]), axis=0)
                Ap_r = Li_p @ np.sum(w_p64[la:lb, None] * (S_p_real[idx, la:lb] - Mp[la:lb]), axis=0)
                lq, bq = vec2lb(Aq_r); lp_, bp_ = vec2lb(Ap_r)
                Rq = float(np.sqrt(Aq_r @ iCq @ Aq_r)); Rp = float(np.sqrt(Ap_r @ iCp @ Ap_r))
                pq = float((np.sum(np.linalg.norm(Aq_s, axis=1) >= np.linalg.norm(Aq_r)) + 1) / (n_qs + 1))
                pp = float((np.sum(np.linalg.norm(Ap_s, axis=1) >= np.linalg.norm(Ap_r)) + 1) / (n_qs + 1))
                print(f"        {k:15s} | QML: A={np.linalg.norm(Aq_r):.4f} ({lq:5.1f},{bq:+5.1f}) R_m={Rq:.2f} p={100*pq:4.1f}% | "
                      f"Pseudo: A={np.linalg.norm(Ap_r):.4f} ({lp_:5.1f},{bp_:+5.1f}) R_m={Rp:.2f} p={100*pp:4.1f}% | dA={np.linalg.norm(Ap_r)-np.linalg.norm(Aq_r):+.4f}")
                if "Binary" in mask_lbl and (la, lb) == (2, 64) and k in ("pr3_commander", "pr3_smica", "pr3_sevem", "pr3_nilc"):
                    assert 0.065 < np.linalg.norm(Aq_r) < 0.075, f"Binary PR3 QML should match Planck 2018 VII (0.069-0.070): {np.linalg.norm(Aq_r)}"
    print(f"    Section 2B QML vs Pseudo reconciliation done in {time.time()-t_q0:.1f}s")

    # Scale-decomposed Northern vs Southern Ecliptic Hemisphere Variance
    nep = lb2vec(96.384, 29.811)
    cos_ecl = x256 * nep[0] + y256 * nep[1] + z256 * nep[2]
    n_ecl = (cos_ecl > 0) & (mask_int > 0.5)
    s_ecl = (cos_ecl < 0) & (mask_int > 0.5)
    print("\n  Northern vs Southern Ecliptic Hemisphere Variance Split (l<=64 vs l=65..256):")
    for k in ["pr3_smica", "pr3_smica_nosz", "pr3_commander", "pr3_sevem", "pr3_nilc", "wmap9_ilc"]:
        a256 = data[f"almFull256_{k}"].astype(np.complex128)
        a_lo = np.zeros_like(a256)
        a_hi = a256.copy()
        for m in range(65):
            i0 = alm_index(m, m, 256)
            a_lo[i0:i0 + (65 - m)] = a256[i0:i0 + (65 - m)]
            a_hi[i0:i0 + (65 - m)] = 0.0
        m_tot = alm2map_spin0(a256, 256, 256)
        m_lo = alm2map_spin0(a_lo, 256, 256)
        m_hi = alm2map_spin0(a_hi, 256, 256)
        vNt, vSt = float(np.var(m_tot[n_ecl])), float(np.var(m_tot[s_ecl]))
        vNl, vSl = float(np.var(m_lo[n_ecl])), float(np.var(m_lo[s_ecl]))
        vNh, vSh = float(np.var(m_hi[n_ecl])), float(np.var(m_hi[s_ecl]))
        frac_lo = (vSl - vNl) / (vSt - vNt)
        print(f"    {k:15s}: Tot(N={vNt:6.1f},S={vSt:6.1f},asym={(vSt-vNt)/(vSt+vNt):+.4f}) | "
              f"l<=64(N={vNl:6.1f},S={vSl:6.1f},asym={(vSl-vNl)/(vSl+vNl):+.4f}) | "
              f"65..256(N={vNh:6.1f},S={vSh:6.1f},asym={(vSh-vNh)/(vSh+vNh):+.4f}) | low-l share={100*frac_lo:.1f}%")
        assert abs((vSh - vNh) / (vSh + vNh)) < 0.01

    # -------------------------------------------------------------------------
    # SECTION 3: Pillar 2 Exact Analytical LVE Kernel K_r(l) & Full-Covariance Audit of 2601.13830
    # -------------------------------------------------------------------------
    print("\n[SECTION 3] Pillar 2: Exact Analytical LVE Kernel K_r(l) & Full-Covariance Audit of 2601.13830")
    lmax_k = 1024
    ls_k = np.arange(lmax_k + 1, dtype=np.float64)
    sig_30 = np.radians(0.5) / np.sqrt(8.0 * np.log(2.0))
    bl_30 = np.exp(-0.5 * ls_k * (ls_k + 1.0) * sig_30 ** 2)
    Cl_30 = Cl_TT[:lmax_k + 1] * (bl_30 ** 2)

    radii_all = [4, 6, 8, 10, 12, 15, 20, 25, 30, 40]
    radii_fit = [6, 8, 10, 12, 15, 20, 25, 30]
    fit_idx = [radii_all.index(r) for r in radii_fit]
    l_naive = np.array([180.0 / r for r in radii_fit], dtype=np.float64)

    print("  Exact Analytical LVE Kernel K_r(l) at FWHM=30':")
    A_step64_v = []
    A_step40_v = []
    A_const_v = []
    for r in radii_all:
        Kr, var_iso, _ = lve_exact_transfer_kernel(Cl_30, r)
        b_r = cap_beam_bl(lmax_k, r)[:lmax_k + 1]
        cdf = np.cumsum((2 * ls_k + 1) * Cl_30 * (1.0 - b_r ** 2))
        l_med = int(np.searchsorted(cdf / cdf[-1], 0.5))
        f64 = float(np.sum(Kr[:65]) / np.sum(Kr))
        ac = float(2.0 * np.sum(Kr * 0.07))
        a64 = float(2.0 * np.sum(Kr[:65] * 0.07))
        a40 = float(2.0 * np.sum(Kr[:41] * 0.07))
        print(f"    r={r:2d}d (180/r={180/r:4.1f}): var_iso={var_iso:6.1f}, l_med={l_med:3d}, frac(l<=64)={100*f64:5.2f}%, A_LV(step64)={a64:.5f}, A_LV(step40)={a40:.5f}")
        if r in radii_fit:
            A_const_v.append(ac)
            A_step64_v.append(a64)
            A_step40_v.append(a40)

    for lbl, vec in [("Constant A=0.07 (all l)", A_const_v), ("Pure STEP A=0.07 (l<=40)", A_step40_v), ("Pure STEP A=0.07 (l<=64)", A_step64_v)]:
        v = np.array(vec)
        slope, intercept = np.polyfit(np.log(l_naive / 10.0), np.log(v), 1)
        n_app = float(-slope)
        A0_app = float(np.exp(intercept))
        mres = float(np.max(np.abs(v - A0_app * (10.0 / l_naive) ** n_app) / v))
        print(f"  Induced apparent slope [{lbl:25s}]: A0_app={A0_app:.4f}, n_app={n_app:+.4f}, max_rel_resid={100*mres:.2f}%")

    # Precompute union-mask discs at Nside=256 and cross-check raw PR3_SMICA disc variances pixel-by-pixel!
    mask_union = (data["pr3_mask_int_256"] > 0) & (data["wmap_kq85_256"] > 0)
    nside_grid_map = {4: 8, 6: 8, 8: 4, 10: 4, 12: 4, 15: 4, 20: 2, 25: 2, 30: 2, 40: 2}
    vecs256 = np.column_stack([x256, y256, z256])
    discs = {}
    for r in radii_all:
        xg, yg, zg = pix2vec_ring(nside_grid_map[r])
        vg = np.column_stack([xg, yg, zg])
        dots = vg @ vecs256.T
        cos_r = np.cos(np.radians(r))
        vc = []
        pl = []
        for ic in range(len(xg)):
            in_d = dots[ic] >= cos_r
            in_u = in_d & mask_union
            if in_u.sum() >= max(100, int(np.ceil(0.50 * in_d.sum()))):
                vc.append(ic)
                pl.append(np.nonzero(in_u)[0].astype(np.int32))
        discs[r] = {"vecs": vg[vc], "pix_lists": pl}

    # Direct pixel-level verification of bundled PR3_SMICA disc variances
    m30_sm = data["map30_PR3_SMICA_256"].astype(np.float64)
    for r in [6, 10, 15, 30]:
        v_re = compute_lve_map(m30_sm, discs[r]["pix_lists"])
        v_bu = data[f"lvm_PR3_SMICA_r{r}"]
        rel_diff = float(np.max(np.abs(v_re - v_bu) / v_bu))
        assert rel_diff < 1e-5, f"PR3_SMICA disc variance mismatch at r={r}: {rel_diff}"
    print("  Pixel-by-pixel verification of PR3_SMICA 30'-FWHM LVE disc variances passed (<1e-5)!")

    # Direct pixel-space MC verification of K_r(l) (25 paired skies, Nside=256, lmax=384 — reuses cached basis!)
    lmax_lv = 384
    Cl_30_s = Cl_30[:lmax_lv + 1].copy()
    Cl_30_s[:2] = 0.0
    sz_lv = alm_size(lmax_lv)
    sq_lv = np.zeros(sz_lv)
    for m in range(lmax_lv + 1):
        i0 = alm_index(m, m, lmax_lv)
        sq_lv[i0:i0 + (lmax_lv + 1 - m)] = np.sqrt(Cl_30_s[m:])

    def slice_alm_lmax(alms_hi, lmax_hi, lmax_lo):
        out = np.empty((alms_hi.shape[0], alm_size(lmax_lo)), dtype=np.complex128)
        for m in range(lmax_lo + 1):
            i_hi = alm_index(m, m, lmax_hi)
            i_lo = alm_index(m, m, lmax_lo)
            n_l = lmax_lo + 1 - m
            out[:, i_lo:i_lo + n_l] = alms_hi[:, i_hi:i_hi + n_l]
        return out

    def compute_lve_batch(mps_b, pix_lists):
        K = mps_b.shape[0]
        out = np.empty((K, len(pix_lists)), dtype=np.float64)
        for i, idx in enumerate(pix_lists):
            vals = mps_b[:, idx]
            d = vals - vals.mean(axis=1, keepdims=True)
            out[:, i] = np.einsum("ij,ij->i", d, d) / vals.shape[1]
        return out

    # Full-sky discs for kernel check
    discs_full = {}
    for r in [6, 10, 15, 30]:
        xg, yg, zg = pix2vec_ring(nside_grid_map[r])
        vg = np.column_stack([xg, yg, zg])
        dots = vg @ vecs256.T
        cos_r = np.cos(np.radians(r))
        pl = [np.nonzero(dots[ic] >= cos_r)[0].astype(np.int32) for ic in range(len(xg))]
        discs_full[r] = {"vecs": vg, "pix_lists": pl}

    rng_k = np.random.default_rng(777)
    n_kc = 25
    re_k = rng_k.normal(size=(n_kc, sz_lv))
    im_k = rng_k.normal(size=(n_kc, sz_lv))
    alms_k = ((re_k + 1j * im_k) / np.sqrt(2.0)) * sq_lv[None, :]
    alms_k[:, :lmax_lv + 1] = re_k[:, :lmax_lv + 1] * sq_lv[None, :lmax_lv + 1]
    mps_i = alm2map_spin0_batch(alms_k, 256, lmax_lv)
    mps_l = alm2map_spin0_batch(slice_alm_lmax(alms_k, lmax_lv, 64), 256, 64)
    dip_k = {r: np.zeros(3) for r in [6, 10, 15, 30]}
    for i in range(n_kc):
        mp_m = mps_i[i] + 0.10 * z256 * mps_l[i]
        for r in [6, 10, 15, 30]:
            v0 = compute_lve_map(mps_i[i], discs_full[r]["pix_lists"])
            vm = compute_lve_map(mp_m, discs_full[r]["pix_lists"])
            d0 = fit_dipole_wls(v0, discs_full[r]["vecs"], np.ones(len(v0)))
            dm = fit_dipole_wls(vm, discs_full[r]["vecs"], np.ones(len(vm)))
            dip_k[r] += (dm - d0) / n_kc
    print("  Pixel-space MC verification of K_r(l) (step A=0.10 on l<=64, 25 paired skies):")
    for r in [6, 10, 15, 30]:
        Kr, vth, _ = lve_exact_transfer_kernel(Cl_30_s, r)
        ath = float(2.0 * np.sum(Kr[:65] * 0.10))
        amc = float(dip_k[r][2] / vth)
        err = (amc / ath - 1.0)
        print(f"    r={r:2d}d: A_LV MC={amc:.5f} vs exact K_r={ath:.5f} (rel diff={100*err:+.2f}%)")
        assert abs(err) < 0.025

    # 200 isotropic + 120 step-modulated masked LVE sims for exact 8x8 cross-radius covariance & GLS vs Diagonal fits
    t_lv = time.time()
    n_iso_lv = 200
    n_sig_lv = 120
    rng_lv = np.random.default_rng(2601)
    M_u = np.column_stack([np.ones(mask_union.sum()), x256[mask_union], y256[mask_union], z256[mask_union]])
    Mu_pinv = np.linalg.pinv(M_u)
    lvm_iso = {r: np.empty((n_iso_lv, len(discs[r]["pix_lists"]))) for r in radii_all}
    lvm_sig = {r: np.empty((n_sig_lv, len(discs[r]["pix_lists"]))) for r in radii_fit}
    p_hpa = lb2vec(215.0, -25.0)
    p_dot = p_hpa[0] * x256 + p_hpa[1] * y256 + p_hpa[2] * z256
    # Pre-draw both iso (50x4) and sig (40x3) alms in exact rng_lv order, then run all chunks in parallel!
    _get_spin0_basis_f32(256, 64)
    alms_3_iso = np.empty((n_iso_lv, sz_lv), dtype=np.complex64)
    for b0 in range(0, n_iso_lv, 50):
        K = min(50, n_iso_lv - b0)
        re = rng_lv.normal(size=(K, sz_lv))
        im = rng_lv.normal(size=(K, sz_lv))
        alms = ((re + 1j * im) / np.sqrt(2.0)) * sq_lv[None, :]
        alms[:, :lmax_lv + 1] = re[:, :lmax_lv + 1] * sq_lv[None, :lmax_lv + 1]
        alms_3_iso[b0:b0 + K] = alms.astype(np.complex64)
    alms_3_sig = np.empty((n_sig_lv, sz_lv), dtype=np.complex64)
    for b0 in range(0, n_sig_lv, 40):
        K = min(40, n_sig_lv - b0)
        re = rng_lv.normal(size=(K, sz_lv))
        im = rng_lv.normal(size=(K, sz_lv))
        alms = ((re + 1j * im) / np.sqrt(2.0)) * sq_lv[None, :]
        alms[:, :lmax_lv + 1] = re[:, :lmax_lv + 1] * sq_lv[None, :lmax_lv + 1]
        alms_3_sig[b0:b0 + K] = alms.astype(np.complex64)
    _POOL_STATE.clear()
    _POOL_STATE.update({
        "alms_3_iso": alms_3_iso, "alms_3_sig": alms_3_sig, "lmax_lv": lmax_lv,
        "mask_union": mask_union, "Mu_pinv": Mu_pinv, "M_xyz": M_xyz,
        "discs": discs, "radii_all": radii_all, "radii_fit": radii_fit, "p_dot": p_dot,
    })
    lve_jobs = (
        [("iso", b0, min(b0 + 25, n_iso_lv)) for b0 in range(0, n_iso_lv, 25)]
        + [("sig", b0, min(b0 + 20, n_sig_lv)) for b0 in range(0, n_sig_lv, 20)]
    )
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as ex:
        for kind, b0, b1, res_d in ex.map(_w4_sec3_lve, lve_jobs):
            target_d = lvm_iso if kind == "iso" else lvm_sig
            for r, arr in res_d.items():
                target_d[r][b0:b1] = arr
    _POOL_STATE.clear()
    del alms_3_iso, alms_3_sig

    mean_lvm = {}
    iv_lvm = {}
    A_sims = np.empty((n_iso_lv, len(radii_all)))
    for ir, r in enumerate(radii_all):
        mu = lvm_iso[r].mean(axis=0)
        mean_lvm[r] = mu
        xi_s = (lvm_iso[r] - mu[None, :]) / mu[None, :]
        iv = 1.0 / np.var(xi_s, axis=0)
        iv_lvm[r] = iv
        M_d = np.column_stack([np.ones(len(iv)), discs[r]["vecs"]])
        Mw_d = M_d * iv[:, None]
        coefs_d = np.linalg.solve(M_d.T @ Mw_d, Mw_d.T @ xi_s.T)
        A_sims[:, ir] = np.linalg.norm(coefs_d[1:4, :], axis=0)

    A_rms_iso = np.sqrt(np.mean(A_sims ** 2, axis=0))
    sig_diag_iso = 0.5 * (np.percentile(A_sims, 84, axis=0) - np.percentile(A_sims, 16, axis=0))
    cov_iso_fit = np.cov(A_sims[:, fit_idx].T)
    corr_fit = cov_iso_fit / np.outer(np.sqrt(np.diag(cov_iso_fit)), np.sqrt(np.diag(cov_iso_fit)))
    evals_c = np.linalg.eigvalsh(corr_fit)[::-1]
    n_eff = float((np.sum(evals_c) ** 2) / np.sum(evals_c ** 2))
    assert 1.8 < n_eff < 3.0, f"Unexpected N_eff={n_eff}"

    A_sig_sims = np.empty((n_sig_lv, len(radii_fit)))
    for jf, r in enumerate(radii_fit):
        xis = (lvm_sig[r] - mean_lvm[r][None, :]) / mean_lvm[r][None, :]
        M_d = np.column_stack([np.ones(len(iv_lvm[r])), discs[r]["vecs"]])
        Mw_d = M_d * iv_lvm[r][:, None]
        coefs_s = np.linalg.solve(M_d.T @ Mw_d, Mw_d.T @ xis.T)
        A_sig_sims[:, jf] = np.linalg.norm(coefs_s[1:4, :], axis=0)
    cov_sig_fit = np.cov(A_sig_sims.T)
    print(f"  LVE covariance sims ({n_iso_lv}+{n_sig_lv}) done in {time.time()-t_lv:.1f}s: N_eff = {n_eff:.2f} out of 8 radii!")

    T_step64 = np.array([2.0 * np.sum(lve_exact_transfer_kernel(Cl_30_s, r)[0][:65]) for r in radii_fit])
    T_const = np.array([2.0 * np.sum(lve_exact_transfer_kernel(Cl_30_s, r)[0]) for r in radii_fit])

    def fit_lve_models(y, cov_m):
        Cinv = np.linalg.inv(cov_m)
        def chi2_pl(p):
            A0, n = p
            if A0 <= 0:
                return 1e9
            res = y - A0 * (10.0 / l_naive) ** n
            return float(res @ Cinv @ res)
        opt = minimize(chi2_pl, [0.09, 0.3], method="Nelder-Mead")
        A0_b, n_b = float(opt.x[0]), float(opt.x[1])
        J = np.column_stack([(10.0 / l_naive) ** n_b, A0_b * ((10.0 / l_naive) ** n_b) * np.log(10.0 / l_naive)])
        cov_p = np.linalg.inv(J.T @ Cinv @ J)
        A_s = float((T_step64 @ Cinv @ y) / (T_step64 @ Cinv @ T_step64))
        c2_s = float((y - A_s * T_step64) @ Cinv @ (y - A_s * T_step64))
        A_c = float((T_const @ Cinv @ y) / (T_const @ Cinv @ T_const))
        c2_c = float((y - A_c * T_const) @ Cinv @ (y - A_c * T_const))
        return A0_b, float(np.sqrt(cov_p[0, 0])), n_b, float(np.sqrt(cov_p[1, 1])), float(opt.fun), c2_s, c2_c, A_s

    print("  Real-Data LVE Diagonal (2601.13830) vs Full-Covariance GLS (Power-Law vs 1-Param Step l<=64 vs Constant):")
    for mname in ["PR3_SMICA", "PR3_Commander", "PR3_SEVEM", "PR3_NILC", "PR3_SEVEM_100", "PR3_SEVEM_143", "PR3_SEVEM_217", "WMAP9_V", "WMAP9_W"]:
        y_fit = np.empty(len(radii_fit))
        for jf, r in enumerate(radii_fit):
            ir = radii_all.index(r)
            v = data[f"lvm_{mname}_r{r}"]
            xi = (v - mean_lvm[r]) / mean_lvm[r]
            a = float(np.linalg.norm(fit_dipole_wls(xi, discs[r]["vecs"], iv_lvm[r])))
            y_fit[jf] = float(np.sqrt(max(0.0, a * a - A_rms_iso[ir] ** 2)))
        fd = fit_lve_models(y_fit, np.diag(sig_diag_iso[fit_idx] ** 2))
        gi = fit_lve_models(y_fit, cov_iso_fit)
        gs = fit_lve_models(y_fit, cov_sig_fit)
        print(f"    {mname:14s} | DIAG: A0={fd[0]:.4f}±{fd[1]:.4f}, n={fd[2]:+.3f}±{fd[3]:.3f} (chi2={fd[4]:.2f}) | "
              f"GLS-iso: A0={gi[0]:.4f}±{gi[1]:.4f}, n={gi[2]:+.3f}±{gi[3]:.3f} (pl={gi[4]:.2f}, step64={gi[5]:.2f}, const={gi[6]:.2f}) | "
              f"GLS-sig: sigA0={gs[1]:.4f} (pl={gs[4]:.2f}, step64={gs[5]:.2f})")
        assert gi[1] > 1.8 * fd[1] and (gs[5] - gs[4]) < 1.5

    # -------------------------------------------------------------------------
    # SECTION 4: Theorem 3A (Joint TT/TE/EE Covariance) & Theorem 3B (Parity-Odd EB Fisher Dominance)
    # -------------------------------------------------------------------------
    print("\n[SECTION 4] Theorem 3A (Joint TT/TE/EE Covariance) & Theorem 3B (Parity-Odd Delta_l=0 EB Fisher Dominance)")
    max_corr_err = sec4_max_corr_err
    for l, r_th, r_mc in sec4_rows:
        print(f"  l={l:2d}: rho(TT,TE)={r_th[0,1]:+.4f} (MC {r_mc[0,1]:+.4f}) | rho(TT,EE)={r_th[0,2]:+.4f} (MC {r_mc[0,2]:+.4f}) | rho(TE,EE)={r_th[1,2]:+.4f} (MC {r_mc[1,2]:+.4f})")
    assert max_corr_err < 0.015
    print(f"  Max 3x3 correlation error (40k skies x 3 axes) = {max_corr_err:.4f}")

    # Theorem 3B: Exact EB (Delta_l=0) vs EE (Delta_l=1) Fisher Information Table
    print("\n  Exact Fisher Sensitivity (sigma_A on l=2..64): EE (Delta_l=1) vs Parity-Odd EB (Delta_l=0):")
    for ename, sigP in [("CV-limited (r=0, lens B)", 0.0), ("CMB-S4/PICO (1.0 uK-am)", 1.0),
                        ("LiteBIRD (2.2 uK-arcmin)", 2.2), ("SO/AliCPT (10 uK-arcmin)", 10.0),
                        ("Planck PR4 (45 uK-am)", 45.0), ("Planck PR3 (60 uK-am)", 60.0)]:
        np_l = (sigP * np.pi / (180.0 * 60.0)) ** 2
        I_ee = I_eb1 = I_eb07 = I_eb15 = 0.0
        for l in range(2, 64):
            f2 = np.sqrt((l - 1.0) * (l + 3.0)) / (l + 1.0)
            cE0, cE1 = Cl_EE[l] + np_l, Cl_EE[l + 1] + np_l
            I_ee += ((l + 1.0) / 3.0) * (f2 ** 2) * ((Cl_EE[l] + Cl_EE[l + 1]) ** 2 / (cE0 * cE1))
        for l in range(2, 65):
            cE0, cB0 = Cl_EE[l] + np_l, Cl_BB[l] + np_l
            ieb = (4.0 * (2 * l + 1.0) / (3.0 * l * (l + 1.0))) * ((Cl_EE[l] + Cl_BB[l]) ** 2 / (cE0 * cB0))
            I_eb1 += ieb
            I_eb07 += (0.49 if l <= 10 else 1.0) * ieb
            if l >= 15:
                I_eb15 += ieb
        s_ee, s_eb1, s_eb07, s_eb15 = 1 / np.sqrt(I_ee), 1 / np.sqrt(I_eb1), 1 / np.sqrt(I_eb07), 1 / np.sqrt(I_eb15)
        print(f"    {ename:25s}: sig_EE={s_ee:.4f} (SNR={0.07/s_ee:4.2f}) | sig_EB(a=1)={s_eb1:.4f} | sig_EB(a_re=0.7)={s_eb07:.4f} (SNR={0.07/s_eb07:4.2f}) | EB(15..64)={s_eb15:.4f}")
        if sigP == 2.2:
            assert I_eb1 / I_ee > 9.5 and 0.07 / s_eb07 > 8.0

    # -------------------------------------------------------------------------
    # SECTION 5: Pillar 3 Forensic Audit of Lynch (2026, 2607.28774 §7.2) on PR3 + PR4 (NPIPE)
    # -------------------------------------------------------------------------
    print("\n[SECTION 5] Direct Real-Data Audit of 2607.28774 §7.2 (Planck PR3 HM1/HM2 + Zero-Shared-Noise PR4 A/B)")
    mask_pol = data["pr3_mask_pol_64"].astype(np.float64)
    mpol_b = mask_pol > 0.5
    hpa_T = lb2vec(221.0, -22.0)
    pipes = ["commander", "sevem", "smica", "nilc"]

    qu_sm = {}
    for p in pipes:
        for sp in ["hm1", "hm2"]:
            qu_sm[f"{p}_{sp}"] = smooth_qu_160am(data[f"pr3_{p}_{sp}_Q"].astype(np.float64), data[f"pr3_{p}_{sp}_U"].astype(np.float64), lmax=128)
    q353_s, u353_s = smooth_qu_160am(data["pr4_353_Q"].astype(np.float64) * mask_pol, data["pr4_353_U"].astype(np.float64) * mask_pol, lmax=128)
    q030_s, u030_s = smooth_qu_160am(data["pr4_030_Q"].astype(np.float64) * mask_pol, data["pr4_030_U"].astype(np.float64) * mask_pol, lmax=128)

    # Zero-shared-noise PR4 100A/B & 143A/B cleaned independently with 353A/353B (+ 30 GHz and 353A/B-only!)
    def clean_pr4(q_raw, u_raw, q353, u353, use030=True):
        Y = np.concatenate([q_raw[mpol_b], u_raw[mpol_b]])
        if use030:
            X = np.column_stack([
                np.concatenate([q353[mpol_b], u353[mpol_b]]),
                np.concatenate([data["pr4_030_Q"].astype(np.float64)[mpol_b], data["pr4_030_U"].astype(np.float64)[mpol_b]]),
            ])
            beta = np.linalg.lstsq(X, Y, rcond=None)[0]
            qc = (q_raw - beta[0] * q353 - beta[1] * data["pr4_030_Q"].astype(np.float64)) * mask_pol
            uc = (u_raw - beta[0] * u353 - beta[1] * data["pr4_030_U"].astype(np.float64)) * mask_pol
        else:
            X = np.concatenate([q353[mpol_b], u353[mpol_b]])[:, None]
            beta = np.linalg.lstsq(X, Y, rcond=None)[0]
            qc = (q_raw - beta[0] * q353) * mask_pol
            uc = (u_raw - beta[0] * u353) * mask_pol
        return smooth_qu_160am(qc, uc, lmax=128)

    pr4_clean = {}
    for fr in ["100", "143"]:
        for ab in ["A", "B"]:
            q_r = data[f"pr4_{fr}{ab}_Q"].astype(np.float64)
            u_r = data[f"pr4_{fr}{ab}_U"].astype(np.float64)
            q3 = data[f"pr4_353{ab}_Q"].astype(np.float64)
            u3 = data[f"pr4_353{ab}_U"].astype(np.float64)
            pr4_clean[f"{fr}{ab}"] = clean_pr4(q_r, u_r, q3, u3, use030=True)
            pr4_clean[f"{fr}{ab}_353only"] = clean_pr4(q_r, u_r, q3, u3, use030=False)

    # Template deprojection of PR3 maps against PR4 353 + 30 GHz
    X_fg = np.column_stack([np.concatenate([q353_s[mpol_b], u353_s[mpol_b]]), np.concatenate([q030_s[mpol_b], u030_s[mpol_b]])])
    qu_dp = {}
    dp_betas = {}
    print("  Global PR4 353+30 GHz template regression on PR3 (160' FWHM, 78% pol mask):")
    for p in pipes:
        for sp in ["hm1", "hm2"]:
            q, u = qu_sm[f"{p}_{sp}"]
            b = np.linalg.lstsq(X_fg, np.concatenate([q[mpol_b], u[mpol_b]]), rcond=None)[0]
            dp_betas[f"{p}_{sp}"] = b
            qu_dp[f"{p}_{sp}"] = (q - b[0] * q353_s - b[1] * q030_s, u - b[0] * u353_s - b[1] * u030_s)
        qa = 0.5 * (qu_sm[f"{p}_hm1"][0] + qu_sm[f"{p}_hm2"][0])
        ua = 0.5 * (qu_sm[f"{p}_hm1"][1] + qu_sm[f"{p}_hm2"][1])
        ba = np.linalg.lstsq(X_fg, np.concatenate([qa[mpol_b], ua[mpol_b]]), rcond=None)[0]
        print(f"    {p:10s}: a_353={ba[0]:+.5f}, a_030={ba[1]:+.5f}")

    # 5A: Global 78%-mask MASTER-deconvolved HM1 x HM2 D_EE & D_BB (l=15..40) + Galactic/Ecliptic mask ablation + PR4 A x B
    lmax_p = 96
    # Tp, Tm already computed in parallel during Wave 1!
    bins = [(2, 7), (8, 14), (15, 22), (23, 31), (32, 40), (41, 52), (53, 64), (65, 80), (81, 96)]
    nb = len(bins)
    ls_p = np.arange(lmax_p + 1, dtype=np.float64)
    sig_160 = np.radians(160.0 / 60.0) / np.sqrt(8.0 * np.log(2.0))
    bl_p = np.exp(-0.5 * ls_p * (ls_p + 1.0) * sig_160 ** 2)
    w1540 = np.array([8.0, 9.0, 9.0]) / 26.0
    bl2_bin = np.array([np.mean(bl_p[15:23] ** 2), np.mean(bl_p[23:32] ** 2), np.mean(bl_p[32:41] ** 2)])
    ls_1540 = np.arange(15, 41, dtype=np.float64)

    def make_PQ(mode):
        P_bl = np.zeros((nb, lmax_p + 1))
        Q_lb = np.zeros((lmax_p + 1, nb))
        for ib, (la, lb) in enumerate(bins):
            if mode == "flat_Cl":
                P_bl[ib, la:lb + 1] = 1.0 / (lb - la + 1)
                Q_lb[la:lb + 1, ib] = 1.0
            else:
                wd = ls_p[la:lb + 1] * (ls_p[la:lb + 1] + 1.0) / (2.0 * np.pi)
                P_bl[ib, la:lb + 1] = wd / (lb - la + 1)
                Q_lb[la:lb + 1, ib] = 1.0 / wd
        return P_bl, Q_lb

    P_dl, Q_dl = make_PQ("flat_Dl")
    Tp_dl = np.einsum("al,lmL,mb->abL", P_dl, Tp, Q_dl)
    Tm_dl = np.einsum("al,lmL,mb->abL", P_dl, Tm, Q_dl)

    def global_master_spec(wm, Q1, U1, Q2, U2, use_bl=True):
        aw = map2alm_spin0(wm, 2 * lmax_p)
        WL = alm2cl(aw, aw, 2 * lmax_p)
        Mp = np.einsum("abL,L->ab", Tp_dl, WL)
        Mm = np.einsum("abL,L->ab", Tm_dl, WL)
        Minv = np.linalg.inv(np.block([[Mp, Mm], [Mm, Mp]]))
        E1, B1 = map2alm_spin2(Q1 * wm, U1 * wm, lmax_p)
        E2, B2 = map2alm_spin2(Q2 * wm, U2 * wm, lmax_p)
        dec = Minv @ np.concatenate([P_dl @ alm2cl(E1, E2, lmax_p), P_dl @ alm2cl(B1, B2, lmax_p)])
        bf = bl2_bin if use_bl else np.ones(3)
        dEE = float((dec[2:5] / bf) @ w1540)
        dBB = float((dec[nb + 2:nb + 5] / bf) @ w1540)
        dec1 = Minv @ np.concatenate([P_dl @ alm2cl(E1, E1, lmax_p), P_dl @ alm2cl(B1, B1, lmax_p)])
        dec2 = Minv @ np.concatenate([P_dl @ alm2cl(E2, E2, lmax_p), P_dl @ alm2cl(B2, B2, lmax_p)])
        b1_1540 = float((dec1[nb + 2:nb + 5] / bf) @ w1540)
        b2_1540 = float((dec2[nb + 2:nb + 5] / bf) @ w1540)
        fsky_eff = float((np.mean(wm ** 2) ** 2) / np.mean(wm ** 4))
        sig_bb_auto = float(np.sqrt(np.sum((b1_1540 * b2_1540) / ((2.0 * ls_1540 + 1.0) * fsky_eff))) / 26.0)
        En, Bn = 0.5 * (E1 - E2), 0.5 * (B1 - B2)
        decn = Minv @ np.concatenate([P_dl @ alm2cl(En, En, lmax_p), P_dl @ alm2cl(Bn, Bn, lmax_p)])
        dEEn = 2.0 * float((decn[2:5] / bf) @ w1540)
        dBBn = 2.0 * float((decn[nb + 2:nb + 5] / bf) @ w1540)
        sig_bb_diff = float(np.sqrt(np.sum((dBBn ** 2) / ((2.0 * ls_1540 + 1.0) * wm.mean()))) / 26.0)
        return dEE, dBB, sig_bb_auto, sig_bb_diff, dEEn, dBBn

    cos_ecl64 = x64 * nep[0] + y64 * nep[1] + z64 * nep[2]
    aw_pol78 = map2alm_spin0(mask_pol, 2 * lmax_p)
    WL_pol78 = alm2cl(aw_pol78, aw_pol78, 2 * lmax_p)
    Minv_pol78 = np.linalg.inv(np.block([
        [np.einsum("abL,L->ab", Tp_dl, WL_pol78), np.einsum("abL,L->ab", Tm_dl, WL_pol78)],
        [np.einsum("abL,L->ab", Tm_dl, WL_pol78), np.einsum("abL,L->ab", Tp_dl, WL_pol78)],
    ]))

    # Prepare 5A ecl_jobs, 5C patch masks/maps, and 5D T_obs-conditioned inputs, then run ONE unified Wave 5 pool!
    lmax_g = 64
    ls_g = np.arange(lmax_g + 1, dtype=np.float64)
    bl_g = np.exp(-0.5 * ls_g * (ls_g + 1.0) * sig_160 ** 2)
    fac_Dg = ls_g * (ls_g + 1.0) / (2.0 * np.pi)
    sl15 = slice(15, 41)

    pr4_5a_specs = [
        ("PR4_100Ax100B (353A/B+030)", pr4_clean["100A"], pr4_clean["100B"], False),
        ("PR4_100Ax100B (353A/B only)", pr4_clean["100A_353only"], pr4_clean["100B_353only"], False),
        ("PR4_143Ax143B (353A/B+030)", pr4_clean["143A"], pr4_clean["143B"], False),
        ("PR4_143Ax143B (353A/B only)", pr4_clean["143A_353only"], pr4_clean["143B_353only"], False),
        ("PR4_100Ax143B (353A/B+030)", pr4_clean["100A"], pr4_clean["143B"], True),
        ("PR4_100Bx143A (353A/B+030)", pr4_clean["100B"], pr4_clean["143A"], True),
        ("PR4_100Ax143B (353A/B only)", pr4_clean["100A_353only"], pr4_clean["143B_353only"], True),
        ("PR4_100Bx143A (353A/B only)", pr4_clean["100B_353only"], pr4_clean["143A_353only"], True),
    ]
    ecl_jobs = []
    ecl_key_to_idx = {}
    for idx_p, p in enumerate(pipes):
        ecl_key_to_idx[("pr3", p)] = len(ecl_jobs)
        ecl_jobs.append((*qu_sm[f"{p}_hm1"], *qu_sm[f"{p}_hm2"], False, 100, 5050 + idx_p))
    for idx_t, (tag, (qa, ua), (qb, ub), is_xf) in enumerate(pr4_5a_specs):
        if "only" not in tag:
            ecl_key_to_idx[("pr4", idx_t)] = len(ecl_jobs)
            ecl_jobs.append((qa, ua, qb, ub, is_xf, 100, 5060 + idx_t))

    vecs64 = np.column_stack([x64, y64, z64])
    x4, y4, z4 = pix2vec_ring(4)
    v4 = np.column_stack([x4, y4, z4])
    dots4 = v4 @ vecs64.T
    cos15 = np.cos(np.radians(15.0))
    v_idx = []
    p_masks = []
    for ic in range(len(x4)):
        in_d = dots4[ic] >= cos15
        wp = (in_d & mpol_b).astype(np.float64)
        if wp.sum() >= 0.60 * in_d.sum():
            v_idx.append(ic)
            p_masks.append(wp)
    W_mat = np.array(p_masks)
    vecs_p = v4[v_idx]
    np_loc = len(v_idx)
    aw_p = map2alm_spin0_batch(W_mat, 2 * lmax_p)
    WL_p = alm2cl_batch(aw_p, aw_p, 2 * lmax_p)
    M_dip = np.column_stack([np.ones(np_loc), vecs_p])

    rng_mf = np.random.default_rng(2607)
    n_mf = 40
    sz96 = alm_size(lmax_p)
    sqE96 = np.zeros(sz96)
    sqB96 = np.zeros(sz96)
    for m in range(lmax_p + 1):
        i0 = alm_index(m, m, lmax_p)
        sqE96[i0:i0 + (lmax_p + 1 - m)] = np.sqrt(Cl_EE[m:lmax_p + 1]) * bl_p[m:lmax_p + 1]
        sqB96[i0:i0 + (lmax_p + 1 - m)] = np.sqrt(Cl_BB[m:lmax_p + 1]) * bl_p[m:lmax_p + 1]
    r1 = rng_mf.normal(size=(n_mf, sz96)); i1 = rng_mf.normal(size=(n_mf, sz96))
    aE_mf = ((r1 + 1j * i1) / np.sqrt(2.0)) * sqE96[None, :]; aE_mf[:, :lmax_p + 1] = r1[:, :lmax_p + 1] * sqE96[None, :lmax_p + 1]
    r2 = rng_mf.normal(size=(n_mf, sz96)); i2 = rng_mf.normal(size=(n_mf, sz96))
    aB_mf = ((r2 + 1j * i2) / np.sqrt(2.0)) * sqB96[None, :]; aB_mf[:, :lmax_p + 1] = r2[:, :lmax_p + 1] * sqB96[None, :lmax_p + 1]
    Q_mf, U_mf = alm2map_spin2_batch(aE_mf, aB_mf, 64, lmax_p)

    base_maps_5c = {
        "FG_PR4_353": (q353_s, u353_s),
        "FG_PR4_030": (q030_s, u030_s),
        "PR4_100A": pr4_clean["100A"],
        "PR4_100B": pr4_clean["100B"],
        "PR4_143A": pr4_clean["143A"],
        "PR4_143B": pr4_clean["143B"],
    }
    for p in pipes:
        for sp in ["hm1", "hm2"]:
            base_maps_5c[f"{p}_{sp}"] = qu_sm[f"{p}_{sp}"]

    b_deg64 = np.degrees(np.arcsin(np.clip(z64, -1.0, 1.0)))
    w_sym = np.clip((np.abs(b_deg64) - 20.0) / 10.0, 0.0, 1.0)
    w_sym = 0.5 - 0.5 * np.cos(np.pi * w_sym)
    d_sym = float(np.linalg.norm([np.mean(w_sym * x64), np.mean(w_sym * y64), np.mean(w_sym * z64)]))
    assert d_sym < 1e-12, f"Symmetric mask has nonzero dipole: {d_sym}"
    f2_sym = float(np.mean(w_sym ** 2))

    def smT64(mp):
        a = map2alm_spin0(mp.astype(np.float64), 128)
        l2 = np.arange(129, dtype=np.float64)
        b = np.exp(-0.5 * l2 * (l2 + 1.0) * sig_160 ** 2)
        for m in range(129):
            i0 = alm_index(m, m, 128)
            a[i0:i0 + (129 - m)] *= b[m:]
        return alm2map_spin0(a, 64, 128)

    T_avg = 0.5 * (smT64(data["pr3_smica_hm1_I"]) + smT64(data["pr3_smica_hm2_I"]))
    aT_full = map2alm_spin0(T_avg, lmax_g)
    aT_sym = map2alm_spin0(T_avg * w_sym, lmax_g)
    aE_cond = np.zeros_like(aT_full)
    for m in range(lmax_g + 1):
        i0 = alm_index(m, m, lmax_g)
        lv = np.arange(m, lmax_g + 1)
        rat = np.where((lv >= 2) & (Cl_TT[lv] > 0), Cl_TE[lv] / np.maximum(Cl_TT[lv], 1e-30), 0.0)
        aE_cond[i0:i0 + len(lv)] = rat * aT_full[i0:i0 + len(lv)]

    qC1, uC1 = qu_sm["commander_hm1"]
    qC2, uC2 = qu_sm["commander_hm2"]
    En_c, _ = map2alm_spin2(0.5 * (qC1 - qC2) * w_sym, 0.5 * (uC1 - uC2) * w_sym, lmax_g)
    N_emp = 2.0 * alm2cl(En_c, En_c, lmax_g) / f2_sym
    N_sm = np.convolve(np.pad(N_emp, 2, mode="edge"), np.ones(5) / 5.0, mode="valid")
    p_n = 0.5 * ((qC1 - qC2) ** 2 + (uC1 - uC2) ** 2)
    coef_e = np.polyfit(cos_ecl64[w_sym > 0.5] ** 2, p_n[w_sym > 0.5], 2)
    w_ecl_n = np.sqrt(np.clip(np.polyval(coef_e, cos_ecl64 ** 2), 0.1 * p_n.mean(), 10.0 * p_n.mean()))
    w_ecl_n /= np.sqrt(np.mean(w_ecl_n[w_sym > 0.5] ** 2))

    n_tc = 200
    rng_tc = np.random.default_rng(2026)
    sz_g = alm_size(lmax_g)
    sqEu = np.zeros(sz_g)
    sqN = np.zeros(sz_g)
    for m in range(lmax_g + 1):
        i0 = alm_index(m, m, lmax_g)
        lv = np.arange(m, lmax_g + 1)
        cT = Cl_TT[lv] * bl_g[lv] ** 2
        cTE = Cl_TE[lv] * bl_g[lv] ** 2
        cE = Cl_EE[lv] * bl_g[lv] ** 2
        cEu = np.where(lv >= 2, np.maximum(0.0, cE - np.where(cT > 0, cTE ** 2 / np.maximum(cT, 1e-30), 0.0)), 0.0)
        sqEu[i0:i0 + len(lv)] = np.sqrt(cEu)
        sqN[i0:i0 + len(lv)] = np.sqrt(np.maximum(N_sm[lv], 0.0))

    def _draw_g(K, sq):
        r = rng_tc.normal(size=(K, sz_g))
        im = rng_tc.normal(size=(K, sz_g))
        a = ((r + 1j * im) / np.sqrt(2.0)) * sq[None, :]
        a[:, :lmax_g + 1] = r[:, :lmax_g + 1] * sq[None, :lmax_g + 1]
        return a

    aE_5d = aE_cond[None, :] + _draw_g(n_tc, sqEu)
    aEn1_5d = _draw_g(n_tc, sqN); aBn1_5d = _draw_g(n_tc, sqN)
    aEn2_5d = _draw_g(n_tc, sqN); aBn2_5d = _draw_g(n_tc, sqN)

    # Pre-warm Spin-2 bases before fork, then execute ALL 5A + 5C + 5D heavy SHT jobs in parallel!
    _get_spin2_basis(64, lmax_p)
    _get_spin2_basis(64, lmax_g)
    _POOL_STATE.clear()
    _POOL_STATE.update({
        "ecl_jobs": ecl_jobs, "mask_pol": mask_pol, "mpol_b": mpol_b, "cos_ecl64": cos_ecl64,
        "lmax_p": lmax_p, "Minv_pol78": Minv_pol78, "P_dl": P_dl, "bl2_bin": bl2_bin, "w1540": w1540, "nb": nb,
        "W_mat": W_mat, "Q_mf": Q_mf, "U_mf": U_mf, "base_maps": base_maps_5c,
        "lmax_g": lmax_g, "w_ecl_n": w_ecl_n, "w_sym": w_sym, "aT_sym": aT_sym,
        "aE_5d": aE_5d, "aEn1_5d": aEn1_5d, "aBn1_5d": aBn1_5d, "aEn2_5d": aEn2_5d, "aBn2_5d": aBn2_5d,
    })
    ecl_sigmas = {}
    cEE_mf_avg = np.zeros((np_loc, lmax_p + 1))
    cBB_mf_avg = np.zeros((np_loc, lmax_p + 1))
    base_alm = {}
    SEE_s = np.empty((n_tc, lmax_g, 3))
    STE_s = np.empty((n_tc, lmax_g, 3))
    with ProcessPoolExecutor(max_workers=n_workers, mp_context=mp_ctx) as ex:
        f_ecl = [ex.submit(_w5_ecl_mc, idx_j) for idx_j in range(len(ecl_jobs))]
        f_mf = [ex.submit(_w5_5c_mf, k) for k in range(n_mf)]
        f_base = [ex.submit(_w5_5c_base, k) for k in base_maps_5c]
        f_5d = [ex.submit(_w5_5d_chunk, (b0, min(b0 + 50, n_tc))) for b0 in range(0, n_tc, 50)]
        for fut in f_ecl:
            idx_j, sm = fut.result()
            ecl_sigmas[idx_j] = sm
        for fut in f_mf:
            cEE_k, cBB_k = fut.result()
            cEE_mf_avg += cEE_k / n_mf
            cBB_mf_avg += cBB_k / n_mf
        for fut in f_base:
            key_b, aE_b, aB_b = fut.result()
            base_alm[key_b] = (aE_b, aB_b)
        for fut in f_5d:
            b0, b1, sEE_c, sTE_c = fut.result()
            SEE_s[b0:b1] = sEE_c
            STE_s[b0:b1] = sTE_c
    _POOL_STATE.clear()
    del aE_5d, aEn1_5d, aBn1_5d, aEn2_5d, aBn2_5d

    print("\n  5A. Global 78%-Mask MASTER-Deconvolved Cross-Spectra (l=15..40, beam-corrected D_l in uK^2; LCDM EE=0.0209, BB=0.00005):")
    for idx_p, p in enumerate(pipes):
        dEE, dBB, s_auto, s_diff, dEEn, dBBn = global_master_spec(mask_pol, *qu_sm[f"{p}_hm1"], *qu_sm[f"{p}_hm2"])
        s_mc = ecl_sigmas[ecl_key_to_idx[("pr3", p)]]
        print(f"    PR3 {p:10s}: D_EE(x)={dEE:+.4f}, D_BB(x)={dBB:+.4f}±{s_auto:.4f} ({dBB/s_auto:+.1f}σ auto; ±{s_mc:.4f} [{dBB/s_mc:+.1f}σ MC_ecl]; diff ±{s_diff:.4f} [{dBB/s_diff:+.1f}σ]) | D_BB(n)={dBBn:.4f}")
        assert dBB / s_auto > 3.5 and dBB / s_diff > 4.0, f"Expected >3.5 sigma PR3 BB excess in {p}"
    for idx_t, (tag, (qa, ua), (qb, ub), is_xf) in enumerate(pr4_5a_specs):
        dEE, dBB, s_auto, s_diff, dEEn, dBBn = global_master_spec(mask_pol, qa, ua, qb, ub)
        if "only" not in tag:
            s_mc = ecl_sigmas[ecl_key_to_idx[("pr4", idx_t)]]
            mc_str = f"; ±{s_mc:.4f} [{dBB/s_mc:+.1f}σ MC_ecl]"
        else:
            s_mc = s_auto
            mc_str = ""
        print(f"    {tag:28s}: D_EE(x)={dEE:+.4f}, D_BB(x)={dBB:+.4f}±{s_auto:.4f} ({dBB/s_auto:+.1f}σ auto{mc_str}; diff ±{s_diff:.4f} [{dBB/s_diff:+.1f}σ])")
        if "100Ax100B" in tag:
            assert abs(dBB / s_auto) < 1.5, f"PR4 100Ax100B D_BB should be null: {dBB/s_auto}"
        if "143Ax143B" in tag:
            assert dBB / s_auto > 2.5, f"PR4 143Ax143B retains ~3 sigma BB excess: {dBB/s_auto}"

    # Galactic vs Ecliptic vs 4-deg Apodized mask ablation on BOTH PR3 Commander AND PR4 143Ax143B (and 100Ax100B)
    alm_mp4 = map2alm_spin0(mask_pol, 128)
    ls_mp4 = np.arange(129, dtype=np.float64)
    sig_ap4 = np.radians(4.0) / np.sqrt(8.0 * np.log(2.0))
    bl_ap4 = np.exp(-0.5 * ls_mp4 * (ls_mp4 + 1.0) * sig_ap4 ** 2)
    for m in range(129):
        i0 = alm_index(m, m, 128)
        alm_mp4[i0:i0 + 129 - m] *= bl_ap4[m:]
    w_pol_ap4 = np.clip((np.clip(alm2map_spin0(alm_mp4, 64, 128), 0.0, 1.0) * mask_pol - 0.5) * 2.0, 0.0, 1.0)

    print("  Mask ablation of PR3 Commander D_BB(x) (Galactic vs Ecliptic vs Deprojected vs Raw vs 4-deg Apodized):")
    for mname, wm, use_dp, raw in [
        ("PR3_pol_78% (160')", mask_pol, False, False),
        ("PR3_pol_78% (353+30 DP)", mask_pol, True, False),
        ("PR3_pol_78% (RAW N64)", mask_pol, False, True),
        ("PR3_pol_ap4 (RAW N64)", w_pol_ap4, False, True),
        ("HighGal |b|>30 (f=.49)", mask_pol * (np.abs(z64) > np.sin(np.radians(30))), False, False),
        ("Ecl_eq |bE|<30 (f=.39)", mask_pol * (np.abs(cos_ecl64) < np.sin(np.radians(30))), False, False),
        ("Ecl_pol |bE|>30 (f=.39)", mask_pol * (np.abs(cos_ecl64) > np.sin(np.radians(30))), False, False),
    ]:
        if raw:
            qa, ua = data["pr3_commander_hm1_Q"].astype(np.float64), data["pr3_commander_hm1_U"].astype(np.float64)
            qb, ub = data["pr3_commander_hm2_Q"].astype(np.float64), data["pr3_commander_hm2_U"].astype(np.float64)
        elif use_dp:
            qa, ua = qu_dp["commander_hm1"]
            qb, ub = qu_dp["commander_hm2"]
        else:
            qa, ua = qu_sm["commander_hm1"]
            qb, ub = qu_sm["commander_hm2"]
        dEE, dBB, s_auto, _, _, _ = global_master_spec(wm, qa, ua, qb, ub, use_bl=(not raw))
        print(f"    {mname:26s}: D_EE(x)={dEE:+.4f}, D_BB(x)={dBB:+.4f}±{s_auto:.4f} ({dBB/s_auto:+.1f}σ)")

    # Clean unsmoothed PR4 143A/B for RAW N64 & 4-deg apodized check
    def clean_pr4_raw(fr, ab, wm_fit):
        qr = data[f"pr4_{fr}{ab}_Q"].astype(np.float64)
        ur = data[f"pr4_{fr}{ab}_U"].astype(np.float64)
        q3 = data[f"pr4_353{ab}_Q"].astype(np.float64)
        u3 = data[f"pr4_353{ab}_U"].astype(np.float64)
        q0 = data["pr4_030_Q"].astype(np.float64)
        u0 = data["pr4_030_U"].astype(np.float64)
        fm = wm_fit > 0.5
        X = np.column_stack([np.concatenate([q3[fm], u3[fm]]), np.concatenate([q0[fm], u0[fm]])])
        beta = np.linalg.lstsq(X, np.concatenate([qr[fm], ur[fm]]), rcond=None)[0]
        return qr - beta[0] * q3 - beta[1] * q0, ur - beta[0] * u3 - beta[1] * u0

    print("  Mask ablation of PR4 143Ax143B & 100Ax100B D_BB(x) (Galactic vs Ecliptic vs Raw vs 4-deg Apodized):")
    for pname_ab, fr_ab in [("PR4_143Ax143B", "143"), ("PR4_100Ax100B", "100")]:
        qa_s, ua_s = pr4_clean[f"{fr_ab}A"]
        qb_s, ub_s = pr4_clean[f"{fr_ab}B"]
        for mname, wm, raw in [
            ("78% pol (160')", mask_pol, False),
            ("78% pol (RAW N64)", mask_pol, True),
            ("4-deg apod (RAW N64)", w_pol_ap4, True),
            ("HighGal |b|>30 (f=.49)", mask_pol * (np.abs(z64) > np.sin(np.radians(30))), False),
            ("HighGal |b|>40 (f=.35)", mask_pol * (np.abs(z64) > np.sin(np.radians(40))), False),
            ("Ecl_eq |bE|<30 (f=.39)", mask_pol * (np.abs(cos_ecl64) < np.sin(np.radians(30))), False),
            ("Ecl_pol |bE|>30 (f=.39)", mask_pol * (np.abs(cos_ecl64) > np.sin(np.radians(30))), False),
        ]:
            if raw:
                qa, ua = clean_pr4_raw(fr_ab, "A", wm)
                qb, ub = clean_pr4_raw(fr_ab, "B", wm)
            else:
                qa, ua, qb, ub = qa_s, ua_s, qb_s, ub_s
            dEE, dBB, s_auto, _, _, _ = global_master_spec(wm, qa, ua, qb, ub, use_bl=(not raw))
            print(f"    {pname_ab} {mname:22s}: D_EE(x)={dEE:+.4f}, D_BB(x)={dBB:+.4f}±{s_auto:.4f} ({dBB/s_auto:+.1f}σ)")

    # Inter-pipeline HM1 x HM2 difference cross-spectra & dust/synch correlations (l=15..40)
    alm_g = {}
    for k, (q, u) in list(qu_sm.items()) + [("pr4_353", (q353_s, u353_s)), ("pr4_030", (q030_s, u030_s))]:
        alm_g[k] = map2alm_spin2(q * mask_pol, u * mask_pol, lmax_g)

    def band_corr(a1, a2):
        w = 2 * ls_g[sl15] + 1
        c12 = alm2cl(a1, a2, lmax_g)[sl15]
        c11 = alm2cl(a1, a1, lmax_g)[sl15]
        c22 = alm2cl(a2, a2, lmax_g)[sl15]
        return float(np.sum(w * c12) / np.sqrt(np.sum(w * c11) * np.sum(w * c22)))

    print("\n  5B. Inter-Pipeline Difference HM1 x HM2 Cross-Spectra (Zero CMB, Zero Independent Noise, l=15..40):")
    for p1, p2 in [("commander", "smica"), ("commander", "sevem"), ("commander", "nilc"), ("sevem", "smica"), ("smica", "nilc")]:
        dE1 = alm_g[f"{p1}_hm1"][0] - alm_g[f"{p2}_hm1"][0]
        dE2 = alm_g[f"{p1}_hm2"][0] - alm_g[f"{p2}_hm2"][0]
        dB1 = alm_g[f"{p1}_hm1"][1] - alm_g[f"{p2}_hm1"][1]
        dB2 = alm_g[f"{p1}_hm2"][1] - alm_g[f"{p2}_hm2"][1]
        de_x = float(np.mean((fac_Dg * alm2cl(dE1, dE2, lmax_g) / mask_pol.mean() / bl_g ** 2)[sl15]))
        db_x = float(np.mean((fac_Dg * alm2cl(dB1, dB2, lmax_g) / mask_pol.mean() / bl_g ** 2)[sl15]))
        rE353 = band_corr(0.5 * (dE1 + dE2), alm_g["pr4_353"][0])
        rE030 = band_corr(0.5 * (dE1 + dE2), alm_g["pr4_030"][0])
        rB353 = band_corr(0.5 * (dB1 + dB2), alm_g["pr4_353"][1])
        print(f"    {p1+'-'+p2:16s}: D_EE_diff(x)={de_x:+.5f}, D_BB_diff(x)={db_x:+.5f} | r(dE,353)={rE353:+.4f}, r(dE,030)={rE030:+.4f}, r(dB,353)={rB353:+.4f}")
        if (p1, p2) == ("commander", "smica"):
            assert rE353 > 0.40
        if (p1, p2) == ("smica", "nilc"):
            assert abs(rE353) < 0.05

    # 5C: Fine-binned (9 bins up to lmax=96) Spin-2 MASTER LBE (flat_Cl matching 2607.28774 Eq. 4 & flat_Dl)
    print("\n  5C. Fine-Binned Spin-2 MASTER LBE (lmax=96, l=15..40, R=15 deg, Nside=4, 142 patches):")
    # W_mat, WL_p, M_dip, cEE_mf_avg, cBB_mf_avg, and base_alm were computed in parallel in Wave 5!

    aE353, aB353 = base_alm["FG_PR4_353"]
    aE030, aB030 = base_alm["FG_PR4_030"]
    pseudo_cache = {
        "FG_PR4_353": (alm2cl_batch(aE353, aE353, lmax_p), alm2cl_batch(aB353, aB353, lmax_p)),
        "FG_PR4_030": (alm2cl_batch(aE030, aE030, lmax_p), alm2cl_batch(aB030, aB030, lmax_p)),
        "PR4_100_AxB": (alm2cl_batch(base_alm["PR4_100A"][0], base_alm["PR4_100B"][0], lmax_p),
                        alm2cl_batch(base_alm["PR4_100A"][1], base_alm["PR4_100B"][1], lmax_p)),
        "PR4_143_AxB": (alm2cl_batch(base_alm["PR4_143A"][0], base_alm["PR4_143B"][0], lmax_p),
                        alm2cl_batch(base_alm["PR4_143A"][1], base_alm["PR4_143B"][1], lmax_p)),
    }
    for p in pipes:
        aE1, aB1 = base_alm[f"{p}_hm1"]
        aE2, aB2 = base_alm[f"{p}_hm2"]
        b1 = dp_betas[f"{p}_hm1"]
        b2 = dp_betas[f"{p}_hm2"]
        aEn, aBn = 0.5 * (aE1 - aE2), 0.5 * (aB1 - aB2)
        aEd1, aBd1 = aE1 - b1[0] * aE353 - b1[1] * aE030, aB1 - b1[0] * aB353 - b1[1] * aB030
        aEd2, aBd2 = aE2 - b2[0] * aE353 - b2[1] * aE030, aB2 - b2[0] * aB353 - b2[1] * aB030
        pseudo_cache[f"{p}_HM1"] = (alm2cl_batch(aE1, aE1, lmax_p), alm2cl_batch(aB1, aB1, lmax_p))
        pseudo_cache[f"{p}_HM2"] = (alm2cl_batch(aE2, aE2, lmax_p), alm2cl_batch(aB2, aB2, lmax_p))
        pseudo_cache[f"{p}_CROSS"] = (alm2cl_batch(aE1, aE2, lmax_p), alm2cl_batch(aB1, aB2, lmax_p))
        pseudo_cache[f"{p}_NOISE"] = (alm2cl_batch(aEn, aEn, lmax_p), alm2cl_batch(aBn, aBn, lmax_p))
        pseudo_cache[f"{p}_DEPROJ_CROSS"] = (alm2cl_batch(aEd1, aEd2, lmax_p), alm2cl_batch(aBd1, aBd2, lmax_p))

    for mode in ["flat_Cl", "flat_Dl"]:
        P_m, Q_m = make_PQ(mode)
        Tp_m = np.einsum("al,lmL,mb->abL", P_m, Tp, Q_m)
        Tm_m = np.einsum("al,lmL,mb->abL", P_m, Tm, Q_m)
        Minv_m = np.empty((np_loc, 2 * nb, 2 * nb))
        for i in range(np_loc):
            Mp = np.einsum("abL,L->ab", Tp_m, WL_p[i])
            Mm = np.einsum("abL,L->ab", Tm_m, WL_p[i])
            Minv_m[i] = np.linalg.inv(np.block([[Mp, Mm], [Mm, Mp]]))
        dec_mf = np.einsum("pij,pj->pi", Minv_m, np.concatenate([cEE_mf_avg @ P_m.T, cBB_mf_avg @ P_m.T], axis=1))
        ee_mf = dec_mf[:, 2:5] @ w1540
        bb_mf = dec_mf[:, nb + 2:nb + 5] @ w1540
        leak_frac = abs(float(bb_mf.mean())) / float(ee_mf.mean())
        print(f"    Mode {mode:7s}: pure-LCDM ee_mean={ee_mf.mean():+.3e}, bb_leak={bb_mf.mean():+.3e} (leak/EE={100*leak_frac:.2f}%)")
        if mode == "flat_Cl":
            assert leak_frac > 0.35
        else:
            assert leak_frac < 0.08

        dec_map = {}
        for k, (cEE, cBB) in pseudo_cache.items():
            dec = np.einsum("pij,pj->pi", Minv_m, np.concatenate([cEE @ P_m.T, cBB @ P_m.T], axis=1))
            ee = dec[:, 2:5] @ w1540
            bb = dec[:, nb + 2:nb + 5] @ w1540
            de = np.linalg.lstsq(M_dip, ee - ee_mf, rcond=None)[0][1:4]
            db = np.linalg.lstsq(M_dip, bb - bb_mf, rcond=None)[0][1:4]
            dec_map[k] = (ee, bb, de, db)

        for p in pipes:
            ee1, _, _, _ = dec_map[f"{p}_HM1"]
            ee2, _, _, _ = dec_map[f"{p}_HM2"]
            een, _, _, _ = dec_map[f"{p}_NOISE"]
            eex, bbx, dx, dbx = dec_map[f"{p}_CROSS"]
            _, _, dx_dp, _ = dec_map[f"{p}_DEPROJ_CROSS"]
            d1_ns = np.linalg.lstsq(M_dip, ee1 - 2.0 * een, rcond=None)[0][1:4]
            d2_ns = np.linalg.lstsq(M_dip, ee2 - 2.0 * een, rcond=None)[0][1:4]
            le, be = vec2lb(dx)
            lb_b, bb_b = vec2lb(dbx)
            print(f"      {p:10s}: CROSS_EE=({le:5.1f},{be:+5.1f}) [dT={ang_sep(dx,hpa_T):4.1f}d], DEPROJ_shift={ang_sep(dx,dx_dp):4.1f}d | "
                  f"NOISE-SUB HM1<->HM2={ang_sep(d1_ns,d2_ns):4.1f}d | BB_x/EE_x={bbx.mean()/eex.mean():.2f}, BB_dir=({lb_b:5.1f},{bb_b:+5.1f}) [EE<->BB={ang_sep(dx,dbx):4.1f}d]")
        for ek in ["FG_PR4_353", "FG_PR4_030", "PR4_100_AxB", "PR4_143_AxB"]:
            eex, bbx, dx, dbx = dec_map[ek]
            le, be = vec2lb(dx)
            print(f"      {ek:11s}: ee_mean={eex.mean():+.3e}, bb_mean={bbx.mean():+.3e}, EE_dir=({le:5.1f},{be:+5.1f}) [dT={ang_sep(dx,hpa_T):5.1f}d]")

    # 5D: Zero-Mask-Dipole Symmetric Cut (|b|>20..30 deg) T_obs-Conditioned Cross-BipoSH + Real-Data Parity-Odd EB
    print("\n  5D. Zero-Mask-Dipole Symmetric Cut (|b|>20..30 deg) T_obs-Conditioned EE/BB/TE/TB & Parity-Odd EB Check:")
    # SEE_s and STE_s (200 T_obs-conditioned sims) were computed in parallel in Wave 5!

    for la, lb in [(15, 40), (2, 64)]:
        wE = np.zeros(lmax_g); dE = 0.0
        wTE = np.zeros(lmax_g); dTE = 0.0
        for l in range(la, lb):
            f2s = np.sqrt((l - 1.0) * (l + 3.0)) / (l + 1.0)
            s0, s1 = Cl_EE[l] * bl_g[l] ** 2, Cl_EE[l + 1] * bl_g[l + 1] ** 2
            t0, t1 = s0 + N_sm[l], s1 + N_sm[l + 1]
            vE = 0.5 * ((l + 1.0) / 3.0) * (f2s ** 2) * (t0 * t1 + s0 * s1) * f2_sym
            srE = ((l + 1.0) / 3.0) * (f2s ** 2) * (s0 + s1) * f2_sym
            wE[l] = srE / vE; dE += wE[l] * srE
            cT0, cT1 = Cl_TT[l] * bl_g[l] ** 2, Cl_TT[l + 1] * bl_g[l + 1] ** 2
            cTE0, cTE1 = Cl_TE[l] * bl_g[l] ** 2, Cl_TE[l + 1] * bl_g[l + 1] ** 2
            vTE = ((l + 1.0) / 3.0) * 0.25 * (cT0 * (s1 + 0.5 * N_sm[l + 1]) + (s0 + 0.5 * N_sm[l]) * cT1 + 2 * cTE0 * cTE1) * f2_sym
            srTE = ((l + 1.0) / 3.0) * (cTE0 + cTE1) * f2_sym
            wTE[l] = srTE / vTE; dTE += wTE[l] * srTE
        AE_s = np.sum(wE[None, la:lb, None] * SEE_s[:, la:lb], axis=1) / dE
        ATE_s = np.sum(wTE[None, la:lb, None] * STE_s[:, la:lb], axis=1) / dTE
        muE, covE = AE_s.mean(axis=0), np.cov(AE_s.T)
        muTE, covTE = ATE_s.mean(axis=0), np.cov(ATE_s.T)
        iCE, iCTE = np.linalg.inv(covE), np.linalg.inv(covTE)
        R_sE = np.sqrt(np.einsum("ij,jk,ik->i", AE_s - muE, iCE, AE_s - muE))
        R_sTE = np.sqrt(np.einsum("ij,jk,ik->i", ATE_s - muTE, iCTE, ATE_s - muTE))
        print(f"    Window [{la:2d},{lb:2d}] (E[|A_EE||T]={np.linalg.norm(muE):.3f}, E[|A_TE||T]={np.linalg.norm(muTE):.3f}):")
        for pname, (qa, ua), (qb, ub) in [
            ("PR3_Comm", qu_sm["commander_hm1"], qu_sm["commander_hm2"]),
            ("PR3_SEVEM", qu_sm["sevem_hm1"], qu_sm["sevem_hm2"]),
            ("PR3_SMICA", qu_sm["smica_hm1"], qu_sm["smica_hm2"]),
            ("PR4_100AB", pr4_clean["100A"], pr4_clean["100B"]),
            ("PR4_143AB", pr4_clean["143A"], pr4_clean["143B"]),
        ]:
            E1, B1 = map2alm_spin2(qa * w_sym, ua * w_sym, lmax_g)
            E2, B2 = map2alm_spin2(qb * w_sym, ub * w_sym, lmax_g)
            AE_r = np.sum(wE[la:lb, None] * biposh_dipole_scores_per_l(E1, E2, lmax_g, 2, 2)[la:lb], axis=0) / dE
            AB_r = np.sum(wE[la:lb, None] * biposh_dipole_scores_per_l(B1, B2, lmax_g, 2, 2)[la:lb], axis=0) / dE
            ATE_r = np.sum(wTE[la:lb, None] * (0.5 * (biposh_dipole_scores_per_l(aT_sym, E2, lmax_g, 0, 2) + biposh_dipole_scores_per_l(aT_sym, E1, lmax_g, 0, 2)))[la:lb], axis=0) / dTE
            ATB_r = np.sum(wTE[la:lb, None] * (0.5 * (biposh_dipole_scores_per_l(aT_sym, B2, lmax_g, 0, 2) + biposh_dipole_scores_per_l(aT_sym, B1, lmax_g, 0, 2)))[la:lb], axis=0) / dTE
            pE = float(np.mean(R_sE >= np.sqrt((AE_r - muE) @ iCE @ (AE_r - muE))))
            pTE = float(np.mean(R_sTE >= np.sqrt((ATE_r - muTE) @ iCTE @ (ATE_r - muTE))))
            print(f"      {pname:10s}: EE={np.linalg.norm(AE_r):.3f} (BB={np.linalg.norm(AB_r):.3f}, p_cond={100*pE:4.1f}%) | "
                  f"TE={np.linalg.norm(ATE_r):.3f} (TB={np.linalg.norm(ATB_r):.3f}, p_cond={100*pTE:4.1f}%)")

    # Real-data parity-odd Delta_l=0 EB cross-BipoSH on 78% pol mask (l=2..64)
    print("  Real-Data Parity-Odd Delta_l=0 EB Cross-BipoSH (l=2..64, 78% pol mask, Planck noise-limited null check):")
    for pname, (qa, ua), (qb, ub) in [
        ("PR3_Comm", qu_sm["commander_hm1"], qu_sm["commander_hm2"]),
        ("PR3_SEVEM", qu_sm["sevem_hm1"], qu_sm["sevem_hm2"]),
        ("PR3_SMICA", qu_sm["smica_hm1"], qu_sm["smica_hm2"]),
        ("PR4_100AB", pr4_clean["100A"], pr4_clean["100B"]),
        ("PR4_143AB", pr4_clean["143A"], pr4_clean["143B"]),
    ]:
        E1, B1 = map2alm_spin2(qa * mask_pol, ua * mask_pol, lmax_g)
        E2, B2 = map2alm_spin2(qb * mask_pol, ub * mask_pol, lmax_g)
        S_eb = eb_3axis_cross_per_l(E1, B1, E2, B2, lmax_g)
        cEt = 0.5 * (alm2cl(E1, E1, lmax_g) + alm2cl(E2, E2, lmax_g)) / mask_pol.mean()
        cBt = 0.5 * (alm2cl(B1, B1, lmax_g) + alm2cl(B2, B2, lmax_g)) / mask_pol.mean()
        num = np.zeros(3); den = 0.0; var = 0.0
        for l in range(2, 65):
            sE, sB = Cl_EE[l] * bl_g[l] ** 2, Cl_BB[l] * bl_g[l] ** 2
            n_l = 4.0 * (2 * l + 1.0) / (3.0 * l * (l + 1.0))
            sr = n_l * (sE + sB) * mask_pol.mean()
            vl = 0.5 * n_l * cEt[l] * cBt[l] * mask_pol.mean()
            w = sr / vl
            num += w * S_eb[l]; den += w * sr; var += w * w * vl
        A_eb = num / den
        sig_eb = float(np.sqrt(var) / den)
        assert np.linalg.norm(A_eb) / sig_eb < 2.5
        print(f"    {pname:10s}: |A_EB(2..64)| = {np.linalg.norm(A_eb):.3f} ± {sig_eb:.3f} (SNR={np.linalg.norm(A_eb)/sig_eb:.2f})")

    print("\n" + "=" * 80)
    print(f"ALL PC-002771 ASSERTIONS & INDEPENDENT CROSS-CHECKS PASSED in {time.time() - t_start:.1f}s!")
    print("=" * 80)


if __name__ == "__main__":
    main()
