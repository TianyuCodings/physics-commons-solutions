#!/usr/bin/env python3
"""
Verification script for PC-000533:
Critical endpoint between ductile and brittle yielding of amorphous solids.

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network access.
Deterministic seeds, capped at <= 64 worker processes, single persistent pool
with LPT task scheduling, runs well under 2 minutes.
Exits with status 0 if all analytical and numerical assertions pass.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
import multiprocessing as mp
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import fft as sfft
from scipy import integrate, special

N_WORKERS = min(64, os.cpu_count() or 1)


# =============================================================================
# Kernel builders (exact published discrete Eshelby kernels + uniaxial control)
# =============================================================================

def build_eshelby_2d(L, lam=1.0, nn_boost=0.3583):
    """2D Eshelby-RFIM kernel (Rossi et al., PRB 108, L220202, 2023, SM Sec. I.C)
    with generalized global unloading stiffness lam in [0, 1] (lam=1: strain control,
    lam=0: stress control) and G(r=0) = 0 exactly.
    """
    n = np.fft.fftfreq(L) * L
    qy = 2.0 * np.pi * n[:, None] / L
    qx = 2.0 * np.pi * n[None, :] / L
    ky2, kx2 = np.broadcast_arrays(2.0 - 2.0 * np.cos(qy), 2.0 - 2.0 * np.cos(qx))
    k2 = kx2 + ky2
    m = k2 > 0
    N = L * L
    GE = np.zeros((L, L))
    GE[m] = -4.0 * kx2[m] * ky2[m] / (k2[m] ** 2)
    I2 = -np.sum(GE) / N
    Gq_s = GE / I2 + 1.0 + 2.0 * nn_boost * (np.cos(qx) + np.cos(qy))
    Gq_s -= np.mean(Gq_s)
    Gmax = float(Gq_s[0, 0])
    Gq = Gq_s.copy()
    Gq[0, 0] -= lam * Gmax
    Gq[m] += lam * Gmax / (N - 1.0)
    Gr = np.fft.ifft2(Gq).real
    assert abs(Gr[0, 0]) < 1e-11
    return Gr, Gq, Gmax, I2


def build_eshelby_3d(L, lam=1.0, nn_xy=0.38, nn_z=0.0, uniaxial=False):
    """3D Eshelby-RFIM kernel (Rossi et al., PRB 108, L220202, 2023, SM Sec. I.C)
    with generalized global unloading stiffness lam in [0, 1] and G(r=0) = 0.
    If uniaxial=True, builds a single-soft-axis (S_Y = {qx=qz=0}) control kernel
    with the same leading small-angle expansion -(4 kx^2 + kz^2)/ky^2 and Gmax.
    """
    n = np.fft.fftfreq(L) * L
    qy = 2.0 * np.pi * n[:, None, None] / L
    qx = 2.0 * np.pi * n[None, :, None] / L
    qz = 2.0 * np.pi * n[None, None, :] / L
    ky2, kx2, kz2 = np.broadcast_arrays(
        2.0 - 2.0 * np.cos(qy), 2.0 - 2.0 * np.cos(qx), 2.0 - 2.0 * np.cos(qz)
    )
    k2 = kx2 + ky2 + kz2
    m = k2 > 0
    N = L ** 3
    GE = np.zeros((L, L, L))
    if not uniaxial:
        GE[m] = -4.0 * kx2[m] * ky2[m] / (k2[m] ** 2) - kz2[m] / k2[m]
    else:
        GE[m] = -(4.0 * kx2[m] + kz2[m]) / (4.0 * kx2[m] + ky2[m] + kz2[m])
    I3 = -np.sum(GE) / N
    Gq_s = GE / I3 + 1.0 + 2.0 * nn_xy * (np.cos(qx) + np.cos(qy)) + 2.0 * nn_z * np.cos(qz)
    Gq_s -= np.mean(Gq_s)
    Gmax = float(Gq_s[0, 0, 0])
    Gq = Gq_s.copy()
    Gq[0, 0, 0] -= lam * Gmax
    Gq[m] += lam * Gmax / (N - 1.0)
    Gr = np.fft.ifftn(Gq).real
    assert abs(Gr[0, 0, 0]) < 1e-11
    return Gr, Gq, Gmax, I3


def build_epm_2d(L, lam=1.0):
    """Exact 2D lattice EPM kernel (Rossi et al., PRL 129, 228002, 2022)
    with machine stiffness lam in (0, 1] and G(r=0) = -1 exactly.
    """
    n = np.fft.fftfreq(L) * L
    qy = 2.0 * np.pi * n[:, None] / L
    qx = 2.0 * np.pi * n[None, :] / L
    ky2, kx2 = np.broadcast_arrays(2.0 - 2.0 * np.cos(qy), 2.0 - 2.0 * np.cos(qx))
    k2 = kx2 + ky2
    m = k2 > 0
    N = L * L
    GE = np.zeros((L, L))
    GE[m] = -4.0 * kx2[m] * ky2[m] / (k2[m] ** 2)
    Gnorm = -np.sum(GE) / (N - 1.0)
    Gq = np.zeros((L, L))
    Gq[0, 0] = -lam
    Gq[m] = GE[m] / Gnorm - (1.0 - lam) / (N - 1.0)
    Gr = np.fft.ifft2(Gq).real
    assert abs(Gr[0, 0] + 1.0) < 1e-11
    return Gr, Gq


# =============================================================================
# Shared read-only kernel table (inherited copy-on-write via fork) & workers
# =============================================================================

_KERNELS = {}


def _init_kernels(kernels):
    _KERNELS.update(kernels)


def _sim_2d_rfim(args):
    kid, L, R, seed, m_lim_frac, return_sf = args
    G2p_x = _KERNELS[kid]
    rng = np.random.default_rng(seed)
    N = L * L
    h = rng.normal(0.0, R, size=(L, L)).astype(np.float32).ravel()
    s = np.full(N, -1, dtype=np.int8)
    sf = np.full(N, -1.0, dtype=np.float32)
    up_mask = np.zeros(N, dtype=np.bool_)
    heff = h - np.max(h)
    row_sum = np.full(L, -L, dtype=np.int32)
    col_sum = np.full(L, -L, dtype=np.int32)
    m_sum = -N
    m_limit = int(m_lim_frac * N)
    dm_max = 0.0
    dmb_max = 0.0
    w_best = 0.0
    best_ds = None
    tmp = np.empty(N, dtype=np.float32)
    mask = np.empty(N, dtype=np.bool_)
    neg_inf = np.float32(-1e30)
    thr = np.float32(-1e-5)

    while m_sum < m_limit:
        np.copyto(tmp, heff)
        tmp[up_mask] = neg_inf
        idx = int(np.argmax(tmp))
        iy, ix = divmod(idx, L)
        dH = -float(heff[idx])
        if dH > 0.0:
            heff += np.float32(dH)
        if return_sf:
            s_before = s.copy()
        m_before = m_sum
        mb_before = max(int(row_sum.max()), int(col_sum.max()))
        row_before = row_sum.copy()
        col_before = col_sum.copy()
        s[idx] = 1
        sf[idx] = 1.0
        up_mask[idx] = True
        m_sum += 2
        row_sum[iy] += 2
        col_sum[ix] += 2
        off = (L - iy) * L
        heff += G2p_x[ix, off:off + N]
        flips = 1
        while True:
            np.multiply(heff, sf, out=tmp)
            np.less(tmp, thr, out=mask)
            u = np.flatnonzero(mask)
            nu = u.size
            if nu == 0:
                break
            fidx = int(u[int(rng.integers(nu))]) if nu > 1 else int(u[0])
            fy, fx = divmod(fidx, L)
            off = (L - fy) * L
            if s[fidx] == -1:
                s[fidx] = 1
                sf[fidx] = 1.0
                up_mask[fidx] = True
                m_sum += 2
                row_sum[fy] += 2
                col_sum[fx] += 2
                heff += G2p_x[fx, off:off + N]
            else:
                s[fidx] = -1
                sf[fidx] = -1.0
                up_mask[fidx] = False
                m_sum -= 2
                row_sum[fy] -= 2
                col_sum[fx] -= 2
                heff -= G2p_x[fx, off:off + N]
            flips += 1
            if flips > 10 * N:
                break
        dm = (m_sum - m_before) / N
        max_r = int(row_sum.max())
        max_c = int(col_sum.max())
        dmb = (max(max_r, max_c) - mb_before) / L
        if dm > dm_max:
            dm_max = dm
            prof = (row_sum - row_before) if max_r >= max_c else (col_sum - col_before)
            prof = prof.astype(np.float64) / (2.0 * L)
            s1 = float(np.sum(np.abs(prof)))
            s2 = float(np.sum(prof ** 2))
            w_best = (s1 * s1 / s2) if s2 > 0 else 0.0
            if return_sf:
                best_ds = ((s - s_before).astype(np.float32) * 0.5).reshape(L, L)
        if dmb > dmb_max:
            dmb_max = dmb

    if return_sf:
        rp = np.sum(best_ds, axis=1)
        cp = np.sum(best_ds, axis=0)
        if np.max(np.abs(cp)) > np.max(np.abs(rp)):
            best_ds = best_ds.T
        ds_f = best_ds - np.mean(best_ds)
        Sk = (np.abs(np.fft.fft2(ds_f)) ** 2 / N).astype(np.float64)
        return dm_max, dmb_max, w_best, Sk
    return dm_max, dmb_max, w_best


def _sim_3d_rfim(args):
    kid, L, R, seed, m_lim_frac, mode_flag = args
    # mode_flag: 0=basic, 1=return_sf, 2=record_sig_curve, 3=return (dm, dmb, dmb_y, dmb_x)
    G3p_xz, Gmax = _KERNELS[kid]
    rng = np.random.default_rng(seed)
    N = L ** 3
    L2 = L * L
    h = rng.normal(0.0, R, size=(L, L, L)).astype(np.float32).ravel()
    s = np.full(N, -1, dtype=np.int8)
    sf = np.full(N, -1.0, dtype=np.float32)
    up_mask = np.zeros(N, dtype=np.bool_)
    H_ext = float(-np.max(h))
    heff = (h + np.float32(H_ext)).astype(np.float32)
    py_sum = np.full(L, -L2, dtype=np.int32)
    px_sum = np.full(L, -L2, dtype=np.int32)
    m_sum = -N
    m_limit = int(m_lim_frac * N)
    dm_max = 0.0
    dmb_max = 0.0
    dmb_y_max = 0.0
    dmb_x_max = 0.0
    w_best = 0.0
    best_ds = None
    tmp = np.empty(N, dtype=np.float32)
    mask = np.empty(N, dtype=np.bool_)
    neg_inf = np.float32(-1e30)
    thr = np.float32(-1e-5)

    if mode_flag == 2:
        m_grid = np.linspace(-0.95, 0.85, 37)
        sig_curve = np.full(m_grid.size, np.nan)
        gi = 0

    while m_sum < m_limit:
        np.copyto(tmp, heff)
        tmp[up_mask] = neg_inf
        idx = int(np.argmax(tmp))
        iy = idx // L2
        rem = idx % L2
        ix = rem // L
        iz = rem % L
        dH = -float(heff[idx])
        if dH > 0.0:
            H_ext += dH
            heff += np.float32(dH)
        if mode_flag == 2:
            m_val = m_sum / N
            sig_val = H_ext - Gmax * m_val
            while gi < m_grid.size and m_val >= m_grid[gi]:
                sig_curve[gi] = sig_val
                gi += 1
        if mode_flag == 1:
            s_before = s.copy()
        m_before = m_sum
        my_b = int(py_sum.max())
        mx_b = int(px_sum.max())
        mb_before = max(my_b, mx_b)
        py_before = py_sum.copy()
        px_before = px_sum.copy()
        s[idx] = 1
        sf[idx] = 1.0
        up_mask[idx] = True
        m_sum += 2
        py_sum[iy] += 2
        px_sum[ix] += 2
        off = (L - iy) * L2
        heff += G3p_xz[ix, iz, off:off + N]
        flips = 1
        while True:
            np.multiply(heff, sf, out=tmp)
            np.less(tmp, thr, out=mask)
            u = np.flatnonzero(mask)
            nu = u.size
            if nu == 0:
                break
            fidx = int(u[int(rng.integers(nu))]) if nu > 1 else int(u[0])
            fy = fidx // L2
            rem = fidx % L2
            fx = rem // L
            fz = rem % L
            off = (L - fy) * L2
            if s[fidx] == -1:
                s[fidx] = 1
                sf[fidx] = 1.0
                up_mask[fidx] = True
                m_sum += 2
                py_sum[fy] += 2
                px_sum[fx] += 2
                heff += G3p_xz[fx, fz, off:off + N]
            else:
                s[fidx] = -1
                sf[fidx] = -1.0
                up_mask[fidx] = False
                m_sum -= 2
                py_sum[fy] -= 2
                px_sum[fx] -= 2
                heff -= G3p_xz[fx, fz, off:off + N]
            flips += 1
            if flips > 10 * N:
                break
        dm = (m_sum - m_before) / N
        max_y = int(py_sum.max())
        max_x = int(px_sum.max())
        dmb = (max(max_y, max_x) - mb_before) / L2
        dmby = (max_y - my_b) / L2
        dmbx = (max_x - mx_b) / L2
        if dm > dm_max:
            dm_max = dm
            prof = (py_sum - py_before) if max_y >= max_x else (px_sum - px_before)
            prof = prof.astype(np.float64) / (2.0 * L2)
            s1 = float(np.sum(np.abs(prof)))
            s2 = float(np.sum(prof ** 2))
            w_best = (s1 * s1 / s2) if s2 > 0 else 0.0
            if mode_flag == 1:
                best_ds = ((s - s_before).astype(np.float32) * 0.5).reshape(L, L, L)
        if dmb > dmb_max:
            dmb_max = dmb
        if dmby > dmb_y_max:
            dmb_y_max = dmby
        if dmbx > dmb_x_max:
            dmb_x_max = dmbx

    if mode_flag == 1:
        pyp = np.sum(best_ds, axis=(1, 2))
        pxp = np.sum(best_ds, axis=(0, 2))
        if np.max(np.abs(pxp)) > np.max(np.abs(pyp)):
            best_ds = np.swapaxes(best_ds, 0, 1)
        ds_f = best_ds - np.mean(best_ds)
        Sk = (np.abs(np.fft.fftn(ds_f)) ** 2 / N).astype(np.float64)
        return dm_max, dmb_max, w_best, Sk
    if mode_flag == 2:
        m_val = m_sum / N
        sig_val = H_ext - Gmax * m_val
        while gi < m_grid.size:
            sig_curve[gi] = sig_val
            gi += 1
        return dm_max, dmb_max, w_best, sig_curve
    if mode_flag == 3:
        return dm_max, dmb_max, dmb_y_max, dmb_x_max
    return dm_max, dmb_max, w_best


def _run_batch(batch):
    return [fn(arg) for fn, arg in batch]


def _sample_p0_epm(rng, shape, R):
    out = np.empty(shape, dtype=np.float64).ravel()
    n = out.size
    filled = 0
    while filled < n:
        need = n - filled
        batch = max(need * 3, 256)
        if R < 0.7:
            x = rng.normal(0.0, R, size=batch)
            x = x[np.abs(x) < 1.0]
            acc = x[rng.random(x.size) < (1.0 - x * x)]
        else:
            x = rng.uniform(-1.0, 1.0, size=batch)
            acc = x[rng.random(batch) < (1.0 - x * x) * np.exp(-0.5 * (x / R) ** 2)]
        take = min(need, acc.size)
        out[filled:filled + take] = acc[:take]
        filled += take
    return out.reshape(shape)


def _sim_epm_2d(args):
    kid, L, R, seed, single_yield = args
    Gr2, Gq_r = _KERNELS[kid]
    lam = -float(Gq_r[0, 0])
    rng = np.random.default_rng(seed)
    sig = _sample_p0_epm(rng, (L, L), R)
    n_bin = np.zeros((L, L), dtype=np.int8)
    row_bin = np.zeros(L, dtype=np.int32)
    col_bin = np.zeros(L, dtype=np.int32)
    gamma = 0.0
    gamma_max = 1.6 if lam >= 0.5 else 2.2
    dnb_max = 0.0
    dsig_max = 0.0
    ds = np.zeros((L, L), dtype=np.float64)
    step = 0
    while gamma < gamma_max and step < 30000:
        step += 1
        if single_yield:
            avail = (n_bin == 0)
            if not np.any(avail):
                break
            gaps = np.where(avail, 1.0 - sig, 1e9)
            idx = int(np.argmin(gaps))
            d_ext = max(0.0, float(gaps.flat[idx]))
        else:
            idx = int(np.argmax(sig))
            d_ext = max(0.0, 1.0 - float(sig.flat[idx]))
        sig += d_ext
        gamma += d_ext
        sig_before = float(np.mean(sig))
        nb_before = max(int(row_bin.max()), int(col_bin.max())) / L
        iy, ix = divmod(idx, L)
        eta = float(rng.exponential(1.0))
        if n_bin[iy, ix] == 0:
            n_bin[iy, ix] = 1
            row_bin[iy] += 1
            col_bin[ix] += 1
        sig += eta * Gr2[L - iy:2 * L - iy, L - ix:2 * L - ix]

        sub = 0
        while sub < 4000:
            if single_yield:
                unst = (np.abs(sig) > 1.0) & (n_bin == 0)
            else:
                unst = np.abs(sig) > 1.0
            nu = int(np.count_nonzero(unst))
            if nu == 0:
                break
            sub += 1
            uv = sig[unst]
            drops = np.sign(uv) * (np.abs(uv) - 1.0 + rng.exponential(1.0, size=nu))
            newly = unst & (n_bin == 0)
            if np.any(newly):
                n_bin[newly] = 1
                ys, xs = np.nonzero(newly)
                np.add.at(row_bin, ys, 1)
                np.add.at(col_bin, xs, 1)
            if nu <= 4:
                ys_u, xs_u = np.nonzero(unst)
                for k in range(nu):
                    ky, kx = int(ys_u[k]), int(xs_u[k])
                    sig += drops[k] * Gr2[L - ky:2 * L - ky, L - kx:2 * L - kx]
            else:
                ds.fill(0.0)
                ds[unst] = drops
                sig += sfft.irfft2(sfft.rfft2(ds) * Gq_r, s=(L, L))

        dsig = sig_before - float(np.mean(sig))
        dnb = max(int(row_bin.max()), int(col_bin.max())) / L - nb_before
        if dsig > dsig_max:
            dsig_max = dsig
        if dnb > dnb_max:
            dnb_max = dnb
    return dsig_max, dnb_max


def estimate_peak(Rs, ys):
    i = int(np.argmax(ys))
    if 0 < i < len(Rs) - 1:
        x0, x1, x2 = Rs[i - 1], Rs[i], Rs[i + 1]
        y0, y1, y2 = ys[i - 1], ys[i], ys[i + 1]
        denom = (x0 - x1) * (x0 - x2) * (x1 - x2)
        A = (x2 * (y1 - y0) + x1 * (y0 - y2) + x0 * (y2 - y1)) / denom
        B = (x2 ** 2 * (y0 - y1) + x1 ** 2 * (y2 - y0) + x0 ** 2 * (y1 - y2)) / denom
        if A < 0:
            xp = -B / (2.0 * A)
            if x0 <= xp <= x2:
                return xp
    return Rs[i]


def bootstrap_peak(Rs, samples_per_R, scale, nboot=500, seed=42):
    rng = np.random.default_rng(seed)
    peaks = []
    for _ in range(nboot):
        ys = []
        for arr in samples_per_R:
            idx = rng.integers(0, len(arr), size=len(arr))
            ys.append(scale * float(np.var(arr[idx])))
        peaks.append(estimate_peak(Rs, ys))
    return float(np.mean(peaks)), float(np.std(peaks))


def hwhm_pos(arr, dq_bin):
    half = 0.5 * arr[0]
    for k in range(1, len(arr)):
        if arr[k] <= half:
            return (k - 1 + (arr[k - 1] - half) / (arr[k - 1] - arr[k])) * dq_bin
    return np.nan


def weighted_linear_extrap(xs, ys, sigmas):
    """Weighted linear fit y = c0 + c1 * x; returns intercept c0 and its standard error."""
    w = 1.0 / (sigmas ** 2)
    S = np.sum(w)
    Sx = np.sum(w * xs)
    Sy = np.sum(w * ys)
    Sxx = np.sum(w * xs * xs)
    Sxy = np.sum(w * xs * ys)
    det = S * Sxx - Sx * Sx
    c0 = (Sxx * Sy - Sx * Sxy) / det
    c1 = (S * Sxy - Sx * Sy) / det
    se_c0 = np.sqrt(Sxx / det)
    chi2 = float(np.sum(w * (ys - (c0 + c1 * xs)) ** 2))
    return float(c0), float(se_c0), float(c1), chi2


# =============================================================================
# Main verification suite
# =============================================================================

def main():
    t0 = time.time()
    print(f"Running PC-000533 verification suite (workers={N_WORKERS})...\n", flush=True)

    # -------------------------------------------------------------------------
    # MODULE 1: Compressible Eshelby Kernel, 1-Loop Integrals (d_u = 7/2),
    #           Zero-Momentum Map & Finite-Momentum Breakdown
    # -------------------------------------------------------------------------
    print("=== MODULE 1: Compressible Eshelby Kernel, 1-Loop Integrals (d_u = 7/2), Zero-p Map & Finite-p Breakdown ===", flush=True)

    # First-principles verification of G^E(q) from Navier elasticity M_ik u_k = -i q_j sigma_kj^pl
    rng_el = np.random.default_rng(2026)
    max_el_err = 0.0
    for d_el in [2, 3]:
        for lam_L in [0.0, 1.0, 10.0]:
            mu_L = 1.0
            kap = (lam_L + mu_L) / (lam_L + 2.0 * mu_L)
            sig_pl = np.zeros((d_el, d_el))
            sig_pl[0, 1] = sig_pl[1, 0] = 2.0 * mu_L
            for _ in range(25):
                qv = rng_el.normal(size=d_el)
                q2 = float(np.dot(qv, qv))
                M = (lam_L + mu_L) * np.outer(qv, qv) + mu_L * q2 * np.eye(d_el)
                uv = np.linalg.solve(M, -1j * (sig_pl @ qv))
                eps_tot = 0.5 * 1j * (qv[0] * uv[1] + qv[1] * uv[0])
                ge_num = float((eps_tot - 1.0).real)
                qp2 = float(np.sum(qv[2:] ** 2)) if d_el > 2 else 0.0
                ge_ana = -qp2 / q2 - 4.0 * kap * (qv[0] ** 2 * qv[1] ** 2) / (q2 ** 2)
                max_el_err = max(max_el_err, abs(ge_num - ge_ana))
    print(f"  First-principles Navier check of compressible G^E(q) (d=2,3; lam/mu=0,1,10): max_err={max_el_err:.2e}")
    assert max_el_err < 1e-13

    def I3_1sec(d, r, c=1.0, gE=1.0, kappa=1.0):
        return (
            special.gamma(d / 2.0) * special.gamma(3.5 - d)
            / (2.0 ** (d + 2) * np.pi ** ((d + 1) / 2.0) * np.sqrt(kappa) * gE ** ((d - 1) / 2.0) * c ** (d / 2.0))
            * r ** (-(3.5 - d))
        )

    for d, r, kappa in [(2, 1e-4, 1.0), (2, 1e-4, 0.5), (3, 1e-4, 1.0), (3, 1e-4, 0.5)]:
        if d == 2:
            val, _ = integrate.dblquad(
                lambda th, qy: 4.0 * qy / ((2 * np.pi) ** 2 * np.cos(th) ** 2 * (r + qy ** 2 + 4.0 * kappa * np.tan(th) ** 2) ** 3),
                0.0, np.inf, 0.0, np.pi / 2.0, epsrel=1e-7
            )
        else:
            val1, _ = integrate.dblquad(
                lambda th, qy: (2 * np.pi / np.sqrt(kappa)) * np.tan(th) * qy ** 2 / ((2 * np.pi) ** 3 * np.cos(th) ** 2 * (r + qy ** 2 + np.tan(th) ** 2) ** 3),
                0.0, 1.0, 0.0, np.pi / 2.0, epsrel=1e-7
            )
            val2, _ = integrate.dblquad(
                lambda th, u: (2 * np.pi / np.sqrt(kappa)) * np.tan(th) / ((2 * np.pi) ** 3 * np.cos(th) ** 2 * u ** 4 * (r + 1.0 / u ** 2 + np.tan(th) ** 2) ** 3),
                0.0, 1.0, 0.0, np.pi / 2.0, epsrel=1e-7
            )
            val = val1 + val2
        ex = I3_1sec(d, r, 1.0, 1.0, kappa)
        ratio = val / ex
        print(f"  1-sector I3 (d={d}, kappa={kappa}, r={r:.0e}): num={val:.6e}, exact={ex:.6e}, ratio={ratio:.6f}")
        assert abs(ratio - 1.0) < 1e-4

    val2_full, _ = integrate.dblquad(
        lambda q, th: 8.0 * q / ((2 * np.pi) ** 2 * (1e-4 + q ** 2 + np.sin(2 * th) ** 2) ** 3),
        0.0, np.pi / 4.0, 0.0, 100.0, epsrel=1e-7
    )
    r2_full = val2_full / (2.0 * I3_1sec(2, 1e-4))
    val3_full, _ = integrate.dblquad(
        lambda u, phi: (1.0 / (2 * np.pi) ** 3) * (np.pi / 16.0) * 8.0 * (1e-4 + (1.0 - u ** 2) ** 2 * np.sin(2 * phi) ** 2 + u ** 2) ** (-1.5),
        0.0, np.pi / 2.0, 0.0, 1.0, epsrel=1e-7
    )
    r3_full = val3_full / (2.0 * I3_1sec(3, 1e-4))
    print(f"  Full 2-sector I3 (d=2, r=1e-4) / (2*I3_1sec) = {r2_full:.6f}")
    print(f"  Full 2-sector I3 (d=3, r=1e-4) / (2*I3_1sec) = {r3_full:.6f}")
    assert abs(r2_full - 1.0) < 1e-3
    assert abs(r3_full - 1.0) < 5e-3

    for d in [2, 3]:
        Deff0 = 2 * d - 1
        ratios_n = []
        for n_pow in [3, 4, 5]:
            In_esh = (
                special.gamma(d / 2.0) * special.gamma(n_pow - d + 0.5)
                / (2.0 ** (d + 1) * np.pi ** ((d + 1) / 2.0) * special.gamma(n_pow))
            )
            In_iso = special.gamma(n_pow - Deff0 / 2.0) / ((4.0 * np.pi) ** (Deff0 / 2.0) * special.gamma(n_pow))
            ratios_n.append(In_esh / In_iso)
        print(f"  Zero-p 1-sector map d={d} -> D_eff^(0)={Deff0}: I_n^(esh)/I_n^(iso) for n=3,4,5 = {[round(float(x), 6) for x in ratios_n]}")
        assert np.max(np.abs(np.array(ratios_n) - ratios_n[0])) < 1e-12

    def _I_qx(a1, b1, a2, b2):
        A = np.sqrt(a1 / b1)
        B = np.sqrt(a2 / b2)
        return (np.pi / (b1 ** 2 * b2)) * (B + 2.0 * A) / (2.0 * A ** 3 * B * (A + B) ** 2)

    def J_esh_1sec(p, r=1.0, c=1.0, gE=1.0, kappa=0.25):
        def integrand(qy):
            if abs(qy) < 1e-14 or abs(qy + p) < 1e-14:
                return 0.0
            a1, b1 = r + c * qy ** 2, 4.0 * kappa * gE / (qy ** 2)
            a2, b2 = r + c * (qy + p) ** 2, 4.0 * kappa * gE / ((qy + p) ** 2)
            return _I_qx(a1, b1, a2, b2) / ((2.0 * np.pi) ** 2)
        if p == 0.0:
            return 2.0 * integrate.quad(integrand, 0.0, np.inf, epsabs=1e-13, epsrel=1e-11, limit=200)[0]
        v1 = integrate.quad(integrand, -np.inf, -p, epsabs=1e-13, epsrel=1e-11, limit=200)[0]
        v2 = integrate.quad(integrand, -p, 0.0, epsabs=1e-13, epsrel=1e-11, limit=200)[0]
        v3 = integrate.quad(integrand, 0.0, np.inf, epsabs=1e-13, epsrel=1e-11, limit=200)[0]
        return v1 + v2 + v3

    j_esh_0 = J_esh_1sec(0.0)
    print("  Finite-p breakdown (d=2, r=c=g_E=1, kappa=1/4, p along soft axis vs isotropic D=3):")
    for p_val in [0.05, 0.10, 0.25, 0.50]:
        r_esh = J_esh_1sec(p_val) / j_esh_0
        r_iso = 4.0 / (4.0 + p_val ** 2)
        print(f"    p={p_val:4.2f}: J_esh(p)/J_esh(0)={r_esh:.6f} vs J_iso(p)/J_iso(0)={r_iso:.6f} (diff={r_esh - r_iso:+.6f})")
    r_esh_05 = J_esh_1sec(0.50) / j_esh_0
    r_iso_05 = 16.0 / 17.0
    assert abs(r_esh_05 - 0.817381) < 1e-5
    assert abs(r_iso_05 - 0.941176) < 1e-5
    assert abs(r_esh_05 - r_iso_05) > 0.12

    # Exact small-p asymptotics across d=2 (non-analytic p^2 ln(4/p)) and d=3, 7/2 (C_ratio(d) = (4d-5)/(d-2))
    def _f2_clean(qy, p):
        s1 = np.sqrt(1.0 + qy * qy)
        s2 = np.sqrt(1.0 + (qy + p) * (qy + p))
        A = abs(qy) * s1
        B = abs(qy + p) * s2
        if A + B == 0.0:
            return 0.0
        return (abs(qy) * abs(qy + p) * (B + 2.0 * A)) / (8.0 * np.pi * (s1 ** 3) * s2 * ((A + B) ** 2))

    def _J2_diff(p):
        def g(qy):
            return 2.0 * _f2_clean(qy, 0.0) - _f2_clean(qy, p) - _f2_clean(-qy, p)
        pts = sorted(set([x for x in [0.0, 0.5 * p, p, 2.0 * p, 10.0 * p, 1.0, 10.0] if x <= 10.0]))
        tot = sum(integrate.quad(g, a0, b0, epsabs=1e-15, epsrel=1e-13, limit=200)[0] for a0, b0 in zip(pts[:-1], pts[1:]))
        return tot + integrate.quad(g, pts[-1], np.inf, epsabs=1e-15, epsrel=1e-13, limit=200)[0]

    C2_exact = 0.75 * (np.log(4.0) - 1.0)
    print(f"  Exact d=2 small-p non-analytic asymptote: 1 - J_esh(p)/J_esh(0) ~ (3/4)*p^2*(ln(4/p) - 1), C_2_exact={C2_exact:.7f}:")
    c2_small = 0.0
    for p_val in [1e-4, 1e-3, 1e-2]:
        c_eff = _J2_diff(p_val) / (j_esh_0 * p_val * p_val)
        c_rem = c_eff - 0.75 * np.log(1.0 / p_val)
        if p_val == 1e-4:
            c2_small = c_rem
        print(f"    p={p_val:7.1e}: (1-J/J0)/p^2={c_eff:.7f}, minus (3/4)ln(1/p)={c_rem:.7f} (exact {C2_exact:.7f})")
    assert abs(c2_small - C2_exact) < 1e-6

    def _F_transverse(m, rho):
        delta = rho - 1.0
        if abs(delta) < 0.05:
            a = 0.5 * m
            term = special.beta(a, 3.0 - a)
            s = term
            for k in range(1, 15):
                term *= -delta * (a + k - 1.0) / (k + 2.0)
                s += term
            return s
        if abs(m - 2.0) < 1e-12:
            return (1.0 - rho + rho * np.log(rho)) / ((1.0 - rho) ** 2)
        a = 0.5 * m
        csc = np.pi / np.sin(np.pi * a)
        return (1.0 / (1.0 - rho)) * (1.0 - a) * csc - (rho / ((1.0 - rho) ** 2)) * (1.0 - (rho ** (1.0 - a))) * csc

    def _I_par_d(d_val, qy, qy2):
        m = d_val - 1.0
        a1, b1 = 1.0 + qy * qy, 1.0 / (qy * qy)
        a2, b2 = 1.0 + qy2 * qy2, 1.0 / (qy2 * qy2)
        rho = (a1 * b2) / (a2 * b1)
        pref = 1.0 / ((4.0 * np.pi) ** (0.5 * m) * special.gamma(0.5 * m))
        return pref * ((a1 / b1) ** (0.5 * m)) / (a1 * a1 * a2) * _F_transverse(m, rho)

    def _J_diff_d(d_val, p):
        def g(qy):
            if qy < 1e-15:
                return 0.0
            f0 = _I_par_d(d_val, qy, qy)
            fp1 = _I_par_d(d_val, qy, qy + p)
            fp2 = 0.0 if abs(qy - p) < 1e-15 else _I_par_d(d_val, qy, p - qy)
            return (2.0 * f0 - fp1 - fp2) / (2.0 * np.pi)
        pts = sorted(set([x for x in [0.0, 0.5 * p, p, 2.0 * p, 10.0 * p, 1.0, 10.0, 100.0] if x <= 100.0]))
        tot = sum(integrate.quad(g, a0, b0, epsabs=1e-15, epsrel=1e-11, limit=200)[0] for a0, b0 in zip(pts[:-1], pts[1:]))
        return tot + integrate.quad(g, pts[-1], np.inf, epsabs=1e-15, epsrel=1e-11, limit=200)[0]

    j30 = special.gamma(1.5) * special.gamma(0.5) / (16.0 * np.pi ** 2)
    r3_esh_05 = 1.0 - _J_diff_d(3.0, 0.50) / j30
    r3_iso_05 = integrate.quad(lambda x: (1.0 + x * (1.0 - x) * 0.25) ** (-0.5), 0.0, 1.0)[0]
    c_rat_3 = (_J_diff_d(3.0, 1e-4) / (j30 * 1e-8)) / (1.0 / 12.0)
    N_35 = (2.0 ** 2.5) * (np.pi ** 0.75) * special.gamma(1.75)
    c_iso_35 = 1.0 / (12.0 * (4.0 * np.pi) ** 3)
    c_rat_35 = (_J_diff_d(3.5, 1e-3) / 1e-6) / (N_35 * c_iso_35)
    print(f"  Exact small-p curvature ratio C_ratio(d) = (4d-5)/(d-2):")
    print(f"    d=3   (D=5): C_ratio(p=1e-4)={c_rat_3:.6f} vs exact 7.000000 | at p=0.50: J_esh/J0={r3_esh_05:.6f} vs J_iso5/J0={r3_iso_05:.6f} (diff={r3_esh_05 - r3_iso_05:+.6f})")
    print(f"    d=7/2 (D=6): C_ratio(p=1e-3)={c_rat_35:.6f} vs exact 6.000000")
    assert abs(c_rat_3 - 7.0) < 1e-3
    assert abs(c_rat_35 - 6.0) < 1e-3
    assert abs(r3_esh_05 - 0.908394) < 1e-5 and abs(r3_iso_05 - 0.979915) < 1e-5

    # Direct 2-loop perturbative anomalous dimensions (eta_perp, etabar_perp) near d_u = 7/2
    # vs pure m=1 (d_c = 5/2), m=2 uniaxial dipolar (d_c = 3 pure, d_u = 4 RFIM), and isotropic 1/54*eps^2
    def _gf_contour_m1(d_val, rho, theta=np.pi / 5.0, n_pts=450):
        m = d_val - 1.0
        nu = 0.5 * m - 1.0
        pref = (2.0 * np.pi) ** (-0.5 * m) * (rho ** (1.0 - 0.5 * m))
        ei = np.exp(1j * theta)
        u = np.linspace(-18.0, 14.0, n_pts)
        du = u[1] - u[0]
        t0_s = min(1.0, 1.0 / np.sqrt(max(rho, 1e-12)))
        t = t0_s * np.exp(u)
        a = t * ei
        da = (t * du) * ei
        Q = 2.0 * a * a
        z = Q * rho
        mask = (np.abs(z) < 400.0) & (np.abs(a) < 200.0)
        a, da, Q, z = a[mask], da[mask], Q[mask], z[mask]
        H = special.hankel1(nu, z)
        G_c = ((1.0 + 1j) * np.exp(-(1.0 - 1j) * a) + (1.0 - 1j) * np.exp(-(1.0 + 1j) * a)) / (8.0 * a)
        F_c = ((1.0 - 1j + 2j * a) * np.exp(-(1.0 - 1j) * a) + (1.0 + 1j - 2j * a) * np.exp(-(1.0 + 1j) * a)) / (64.0 * a ** 3)
        jac = 4.0 * a * (Q ** (0.5 * m)) * H * da
        return float(pref * np.real(np.sum(jac * G_c))), float(pref * np.real(np.sum(jac * F_c)))

    def _A1_esh(d_val, n_pow):
        return special.gamma(0.5 * d_val) / (2.0 ** (d_val - 1.0) * np.pi ** (0.5 * (d_val + 1.0)) * special.gamma(n_pow))

    # Pure m=1 (d = 5/2 - eps/2)
    Sm_p = 2.0 * (np.pi ** 0.75) / special.gamma(0.75)
    vs_p = np.linspace(-18.0, 20.0, 400)
    dv_p = vs_p[1] - vs_p[0]
    rhos_p = np.exp(vs_p)
    gs_p = np.array([_gf_contour_m1(2.5, r)[0] for r in rhos_p])
    B2_p = float(np.sum(Sm_p * (rhos_p ** 1.5) * (gs_p ** 3) * dv_p))
    A1_p = _A1_esh(2.5, 2)
    eta_m1_pure = (2.0 / 27.0) * B2_p / (A1_p ** 2)

    # RFIM m=1 (d = 7/2 - eps/2)
    Sm_r = 2.0 * (np.pi ** 1.25) / special.gamma(1.25)
    vs_r = np.linspace(-18.0, 26.0, 500)
    dv_r = vs_r[1] - vs_r[0]
    rhos_r = np.exp(vs_r)
    vals_r = [_gf_contour_m1(3.5, r) for r in rhos_r]
    gs_r = np.array([v[0] for v in vals_r])
    fs_r = np.array([v[1] for v in vals_r])
    B2_rf = float(np.sum(Sm_r * (rhos_r ** 2.5) * gs_r * (fs_r ** 2) * dv_r))
    c_f_tail = fs_r[-1] * rhos_r[-1]
    B2_del = float(np.sum(2.0 * Sm_r * (rhos_r ** 2.5) * (fs_r ** 3) * dv_r)) + 4.0 * Sm_r * (c_f_tail ** 3) / np.sqrt(rhos_r[-1])
    A1_r = _A1_esh(3.5, 3)
    eta_m1_rf = (1.0 / 18.0) * B2_rf / (A1_r ** 2)
    etabar_m1_rf = 2.0 * eta_m1_rf - (1.0 / 54.0) * B2_del / (A1_r ** 2)

    # Independent r=0 momentum-space Schwinger-simplex cross-check of B2_del / A1^2
    def _clustered_01(n_gl, p_cl=4):
        xs_c, ws_c = np.polynomial.legendre.leggauss(n_gl)
        s_c = 0.5 * (xs_c + 1.0)
        ws_c = 0.5 * ws_c
        sp, qp = s_c ** p_cl, (1.0 - s_c) ** p_cl
        den = sp + qp
        return sp / den, p_cl * (s_c ** (p_cl - 1)) * ((1.0 - s_c) ** (p_cl - 1)) / (den ** 2) * ws_c

    u_c, wu_c = _clustered_01(36, 4)
    v_c, wv_c = _clustered_01(36, 4)
    U_c, V_c = np.meshgrid(u_c, v_c, indexing="ij")
    WU_c, WV_c = np.meshgrid(wu_c, wv_c, indexing="ij")
    x1_c, x2_c, x3_c = U_c.ravel(), ((1.0 - U_c) * V_c).ravel(), ((1.0 - U_c) * (1.0 - V_c)).ravel()
    Uw_c = ((x1_c * x2_c + x2_c * x3_c + x3_c * x1_c) ** (-1.25)) * (x1_c * x2_c * x3_c) * ((1.0 - U_c) * WU_c * WV_c).ravel()
    up_c, wp_c0 = _clustered_01(40, 3)
    tot_del_mom = 0.0
    for a_p, b_p in [(0.0, 0.5 * np.pi), (0.5 * np.pi, 0.75 * np.pi), (0.75 * np.pi, np.pi)]:
        phis_c = a_p + (b_p - a_p) * up_c
        wp_c = (b_p - a_p) * wp_c0
        c1, c2 = np.cos(phis_c), np.sin(phis_c)
        c3 = -(c1 + c2)
        den_c = (c1 ** 4)[:, None] * x1_c[None, :] + (c2 ** 4)[:, None] * x2_c[None, :] + (c3 ** 4)[:, None] * x3_c[None, :]
        val_sc = np.sum(Uw_c[None, :] * (den_c ** (-3.5)), axis=1)
        tot_del_mom += 2.0 * float(np.sum(wp_c * ((c1 * c2 * c3) ** 4) * val_sc))
    B2_del_mom = special.gamma(3.5) / ((4.0 * np.pi) ** 2.5) / ((2.0 * np.pi) ** 2) * tot_del_mom

    # m=2 uniaxial dipolar RFIM benchmark (d = 4 - eps/2; exact pure d=3 gives +4/243*eps^2)
    def _gf_contour_m2(u_val, theta=np.pi / 8.0, n_pts=260):
        ei = np.exp(1j * theta)
        vv = np.linspace(-14.0, 6.0, n_pts)
        dvv = vv[1] - vv[0]
        t0_s = min(1.0, 1.0 / max(u_val, 1e-6))
        s = (t0_s * np.exp(vv)) * ei
        ds = (t0_s * np.exp(vv) * dvv) * ei
        z1, z2 = s * u_val, s * s
        mask = (np.abs(z1) < 400.0) & (np.abs(z2) < 400.0)
        s, ds, z1, z2 = s[mask], ds[mask], z1[mask], z2[mask]
        H0 = special.hankel1(0, z1)
        return (
            float(np.real(np.sum((s ** 3) * H0 * special.kv(0, z2) * ds)) / (4.0 * np.pi ** 2)),
            float(np.real(np.sum((s ** 3) * H0 * special.kv(1, z2) * ds)) / (8.0 * np.pi ** 2)),
        )

    vs_m2 = np.linspace(-16.0, 12.0, 400)
    dv_m2 = vs_m2[1] - vs_m2[0]
    us_m2 = np.exp(vs_m2)
    vals_m2 = [_gf_contour_m2(u_v) for u_v in us_m2]
    gs_m2 = np.array([v[0] for v in vals_m2])
    fs_m2 = np.array([v[1] for v in vals_m2])
    A1_m2 = 1.0 / (16.0 * np.pi ** 2)
    B2_m2_rf = 2.0 * (np.pi ** 2) * float(np.sum((us_m2 ** 4) * gs_m2 * (fs_m2 ** 2) * dv_m2))
    B2_m2_del = 8.0 * (np.pi ** 2) * float(np.sum((us_m2 ** 2) * (fs_m2 ** 3) * dv_m2))
    eta_m2_rf = (1.0 / 18.0) * B2_m2_rf / (A1_m2 ** 2)
    etabar_m2_rf = 2.0 * eta_m2_rf - (1.0 / 54.0) * B2_m2_del / (A1_m2 ** 2)

    # Direct 3D lattice FFT sign verification of S_2(p_y) - S_2(0) (m=1 vs m=2 dipolar)
    L_fft, dx_fft = 48, 0.3
    q_fft = 2.0 * np.pi * np.fft.fftfreq(L_fft, d=dx_fft)
    qy_f, qx_f, qz_f = np.meshgrid(q_fft, q_fft, q_fft, indexing="ij")
    Gq_m1_f = np.zeros((L_fft, L_fft, L_fft))
    m1_f = np.abs(qy_f) > 0
    Gq_m1_f[m1_f] = (qy_f[m1_f] ** 2) / (qy_f[m1_f] ** 4 + qy_f[m1_f] ** 2 + qx_f[m1_f] ** 2 + qz_f[m1_f] ** 2)
    Gx_m1_f = np.fft.ifftn(Gq_m1_f).real / (dx_fft ** 3)
    Fx_m1_f = np.fft.ifftn(Gq_m1_f ** 2).real / (dx_fft ** 3)
    dS2_m1_p = float((np.fft.fftn(Gx_m1_f ** 3).real[1, 0, 0] - np.fft.fftn(Gx_m1_f ** 3).real[0, 0, 0]) * (dx_fft ** 3))
    dS2_m1_r = float((np.fft.fftn(Gx_m1_f * (Fx_m1_f ** 2)).real[1, 0, 0] - np.fft.fftn(Gx_m1_f * (Fx_m1_f ** 2)).real[0, 0, 0]) * (dx_fft ** 3))
    Gq_m2_f = np.zeros((L_fft, L_fft, L_fft))
    kp2_f = qx_f ** 2 + qy_f ** 2
    m2_f = kp2_f > 0
    Gq_m2_f[m2_f] = kp2_f[m2_f] / (kp2_f[m2_f] ** 2 + kp2_f[m2_f] + qz_f[m2_f] ** 2)
    Gx_m2_f = np.fft.ifftn(Gq_m2_f).real / (dx_fft ** 3)
    dS2_m2_p = float((np.fft.fftn(Gx_m2_f ** 3).real[1, 0, 0] - np.fft.fftn(Gx_m2_f ** 3).real[0, 0, 0]) * (dx_fft ** 3))

    print("  2-loop perturbative anomalous dimensions (eps = 2*(d_c - d), vs isotropic eta = etabar = +1/54*eps^2 = +0.018519*eps^2):")
    print(f"    m=2 dipolar pure (d=3-eps/2, analytic): eta_perp = +4/243*eps^2 = +{4.0/243.0:.6f}*eps^2")
    print(f"    m=2 dipolar RFIM (d=4-eps/2)          : eta_perp = {eta_m2_rf:+.6f}*eps^2, etabar_perp = {etabar_m2_rf:+.6f}*eps^2 (etabar-eta = {etabar_m2_rf - eta_m2_rf:+.6f}*eps^2)")
    print(f"    m=1 elastic pure (d=5/2-eps/2)        : B2/A1^2={B2_p/A1_p**2:+.6f} => eta_perp = {eta_m1_pure:+.6f}*eps^2 ({eta_m1_pure*54:+.6f} * eps^2/54)")
    print(f"    m=1 Eshelby RFIM (d=7/2-eps/2)        : B2_RF/A1^2={B2_rf/A1_r**2:+.6f}, B2_Del/A1^2={B2_del/A1_r**2:+.6f} (mom-space {B2_del_mom/A1_r**2:+.6f})")
    print(f"    m=1 Eshelby RFIM (d=7/2-eps/2)        : eta_perp = {eta_m1_rf:+.6f}*eps^2 ({eta_m1_rf*54:+.6f} * eps^2/54), etabar_perp = {etabar_m1_rf:+.6f}*eps^2, etabar-eta = {etabar_m1_rf - eta_m1_rf:+.6f}*eps^2")
    print(f"    3D FFT sunrise sign check (py={q_fft[1]:.3f}): m=1 pure dS2={dS2_m1_p:+.3e} (>0), m=1 RF dS2={dS2_m1_r:+.3e} (>0), m=2 dip dS2={dS2_m2_p:+.3e} (<0)")
    assert abs(eta_m1_pure - (-0.005380)) < 1e-5
    assert abs(eta_m1_rf - (-0.017092)) < 1e-5
    assert abs(etabar_m1_rf - (-0.047760)) < 1e-5
    assert abs(B2_del / (A1_r ** 2) - B2_del_mom / (A1_r ** 2)) < 5e-4
    assert abs(eta_m2_rf - 0.013542) < 1e-5 and abs(etabar_m2_rf - 0.008834) < 1e-5
    assert dS2_m1_p > 0.0 and dS2_m1_r > 0.0 and dS2_m2_p < 0.0

    eta3_fytas, etabar3_fytas = 0.5153, 2.0 * 0.5153 - 0.0026
    deff_2d_iso = 3.0 - 0.5 * eta3_fytas
    two_beta_over_nu_incons = deff_2d_iso - 4.0 + etabar3_fytas
    print(f"  Algebraic check: D_eff(d=3/2) = 2 - eta_perp/4; at d=2 with D=3 RFIM (eta={eta3_fytas}, etabar={etabar3_fytas:.4f}): D_eff={deff_2d_iso:.4f}, D_eff-4+etabar={two_beta_over_nu_incons:+.4f} < 0")
    assert two_beta_over_nu_incons < -0.20

    # -------------------------------------------------------------------------
    # MODULE 2: Exact Continuum Lenticular, Rectangular & |q_par|^1 Wall Energies
    # -------------------------------------------------------------------------
    print("\n=== MODULE 2: Exact Lenticular vs Rectangular & |q_par|^1 Wall Energies ===", flush=True)
    L = 1024
    n = np.fft.fftfreq(L) * L
    qy = 2 * np.pi * n[:, None] / L
    qx = 2 * np.pi * n[None, :] / L
    ky2, kx2 = np.broadcast_arrays(2 - 2 * np.cos(qy), 2 - 2 * np.cos(qx))
    k2 = kx2 + ky2
    m = k2 > 0
    GE2 = np.zeros((L, L))
    GE2[m] = -4.0 * kx2[m] * ky2[m] / k2[m] ** 2
    I2 = -np.sum(GE2) / (L * L)
    print(f"  2D L=1024 BZ normalization I_2d={I2:.6f} vs exact 2/pi={2.0/np.pi:.6f} (ratio={I2/(2.0/np.pi):.6f})")
    assert abs(I2 - 2.0 / np.pi) < 1e-4
    y = np.arange(L)[:, None] - L / 2.0
    x = np.arange(L)[None, :] - L / 2.0
    Ly = 20.0
    for Lx in [80.0, 160.0, 240.0]:
        rect = ((np.abs(x) < Lx / 2) & (np.abs(y) < Ly / 2)).astype(float) * 2.0
        lent = (((2 * x / Lx) ** 2 + (2 * y / Ly) ** 2) < 1.0).astype(float) * 2.0
        E_rect = 0.5 * np.sum((-GE2 / I2) * np.abs(np.fft.fft2(rect)) ** 2) / (L * L)
        E_lent = 0.5 * np.sum((-GE2 / I2) * np.abs(np.fft.fft2(lent)) ** 2) / (L * L)
        E_lent_ex = (np.pi / I2) * (Ly ** 2) / (1.0 + Ly / Lx) ** 2
        print(
            f"  2D L=1024 Ly={Ly:.0f} Lx={Lx:3.0f} | E_rect/Ly^2={E_rect/Ly**2:.4f} (2*ln={2*np.log(Lx/Ly):.4f}) | "
            f"E_lent/Ly^2={E_lent/Ly**2:.4f} vs exact={E_lent_ex/Ly**2:.4f} (ratio={E_lent/E_lent_ex:.4f})"
        )
        assert abs(E_lent / E_lent_ex - 1.0) < 0.05

    A_amp = 4.0
    ratios_w = []
    for k_mode in [1, 2, 3, 4]:
        q0 = 2.0 * np.pi * k_mode / L
        hx = A_amp * np.sin(q0 * np.arange(L))[None, :]
        prof = np.tanh((y - hx) / 1.5)
        E_wall = 0.5 * np.sum((-GE2 / I2) * np.abs(np.fft.fft2(prof)) ** 2) / (L * L)
        E_wall_ex = (L * (A_amp ** 2) * q0) / I2
        ratios_w.append(E_wall / E_wall_ex)
    E_wall_ratios_str = ", ".join(f"{r:.4f}" for r in ratios_w)
    print(f"  2D |q_par|^1 domain-wall E_wall/(L A^2 q0 / I2) for k=1..4: [{E_wall_ratios_str}]")
    assert all(0.92 < r < 1.05 for r in ratios_w)

    L3 = 64
    n3 = np.fft.fftfreq(L3) * L3
    qy3 = 2 * np.pi * n3[:, None, None] / L3
    qx3 = 2 * np.pi * n3[None, :, None] / L3
    qz3 = 2 * np.pi * n3[None, None, :] / L3
    ky3, kx3, kz3 = np.broadcast_arrays(2 - 2 * np.cos(qy3), 2 - 2 * np.cos(qx3), 2 - 2 * np.cos(qz3))
    k23 = kx3 + ky3 + kz3
    m3 = k23 > 0
    GE3 = np.zeros((L3, L3, L3))
    GE3[m3] = -4.0 * kx3[m3] * ky3[m3] / k23[m3] ** 2 - kz3[m3] / k23[m3]
    I3 = -np.sum(GE3) / (L3 ** 3)
    y3 = np.arange(L3)[:, None, None] - L3 / 2.0
    x3 = np.arange(L3)[None, :, None] - L3 / 2.0
    z3 = np.arange(L3)[None, None, :] - L3 / 2.0
    Ly3, Lp3 = 6.0, 32.0
    penny = (((2 * y3 / Ly3) ** 2 + (2 * x3 / Lp3) ** 2 + (2 * z3 / Lp3) ** 2) < 1.0).astype(float) * 2.0
    E_lat3 = 0.5 * np.sum((-GE3 / I3) * np.abs(np.fft.fftn(penny)) ** 2) / (L3 ** 3)
    r3 = Ly3 / Lp3
    A3_r, _ = integrate.quad(
        lambda u: np.pi * r3 ** 2 * (1 - u ** 2) * (4 * u ** 2 / (u ** 2 + r3 ** 2 * (1 - u ** 2)) ** 2 + 1.0 / (u ** 2 + r3 ** 2 * (1 - u ** 2))),
        -1.0, 1.0, limit=400
    )
    E_cont3 = (2.0 / I3) * (1 / (8 * np.pi ** 3)) * (16 * np.pi ** 2 / 9) * ((Lp3 / 2) ** 2 * (Ly3 / 2)) * (3 * np.pi / 2) * A3_r
    A3_asym = np.pi ** 2 * (1.0 + 2.0 * 1.0) * r3
    print(f"  3D L=64 penny (Ly=6, Lpar=32, r=0.1875): E_lat={E_lat3:.2f}, E_cont(exact finite-r)={E_cont3:.2f}, ratio={E_lat3/E_cont3:.4f} (A3(r)/A3_asym={A3_r/A3_asym:.4f})")
    assert abs(E_lat3 / E_cont3 - 1.0) < 0.08

    # -------------------------------------------------------------------------
    # MODULE 3: Exact Lattice Slab-Field Identity, Hamiltonian & Local-Field Identities
    #           (2D and 3D, general lambda in [0, 1], edge widths w=1, 2, general nn_z)
    # -------------------------------------------------------------------------
    print("\n=== MODULE 3: Exact Lattice Slab-Field, Hamiltonian & Local-Field Identities ===", flush=True)
    rng_m3 = np.random.default_rng(31415)
    for d, Ls, w_s, c_nn, c_nnz, lam_s in [
        (2, 64, 10, 0.3583, 0.0, 1.0),
        (2, 64, 10, 0.3583, 0.0, 0.5),
        (2, 64, 10, 0.3583, 0.0, 0.0),
        (2, 64, 1, 0.3583, 0.0, 0.5),
        (2, 64, 2, 0.3583, 0.0, 0.25),
        (3, 24, 6, 0.38, 0.0, 1.0),
        (3, 24, 6, 0.38, 0.0, 0.5),
        (3, 24, 1, 0.38, 0.0, 0.5),
        (3, 16, 4, 0.38, 0.20, 0.5),
    ]:
        N_s = Ls ** d
        if d == 2:
            _, Gq_0, Gmax_s, _ = build_eshelby_2d(Ls, lam=0.0, nn_boost=c_nn)
            _, Gq_l, _, _ = build_eshelby_2d(Ls, lam=lam_s, nn_boost=c_nn)
            Gmax_ana = 1.0 + 4.0 * c_nn
        else:
            _, Gq_0, Gmax_s, _ = build_eshelby_3d(Ls, lam=0.0, nn_xy=c_nn, nn_z=c_nnz)
            _, Gq_l, _, _ = build_eshelby_3d(Ls, lam=lam_s, nn_xy=c_nn, nn_z=c_nnz)
            Gmax_ana = 1.0 + 4.0 * c_nn + 2.0 * c_nnz
        assert abs(Gmax_s - Gmax_ana) < 1e-13

        Gmax_eff = Gmax_s * N_s / (N_s - 1.0)
        # Random-spin check of exact H_lam - H_stress and h_i^(lam) - h_i^(stress)
        s_rand = rng_m3.choice([-1.0, 1.0], size=(Ls,) * d)
        m_rand = float(np.mean(s_rand))
        sk_r = np.fft.fftn(s_rand)
        dH_num = float(-0.5 * np.sum((Gq_l - Gq_0) * (np.abs(sk_r) ** 2)).real / N_s)
        dH_ana = 0.5 * lam_s * Gmax_eff * N_s * (m_rand ** 2) - 0.5 * (lam_s * Gmax_s / (N_s - 1.0)) * N_s
        err_H = abs(dH_num - dH_ana)
        dh_num = np.fft.ifftn(sk_r * (Gq_l - Gq_0)).real
        dh_ana = -lam_s * Gmax_eff * m_rand + (lam_s * Gmax_s / (N_s - 1.0)) * s_rand
        err_hf = float(np.max(np.abs(dh_num - dh_ana)))
        assert err_H < 1e-11 and err_hf < 1e-13

        # Slab-field check for w_s
        ds = np.zeros((Ls,) * d)
        ds[:w_s] = 2.0
        h_slab = np.fft.ifftn(np.fft.fftn(ds) * Gq_l).real
        h1d = h_slab[(slice(None),) + (0,) * (d - 1)]
        h_int_ex = 2.0 * Gmax_s * (1.0 + lam_s / (N_s - 1.0)) - 2.0 * lam_s * Gmax_eff * (w_s / Ls)
        h_ext_ex = -2.0 * lam_s * Gmax_eff * (w_s / Ls)
        if w_s == 1:
            err_int = 0.0
            err_bdy = float(abs(h1d[0] - (h_int_ex - 4.0 * c_nn)))
            err_adj = float(max(abs(h1d[1] - (h_ext_ex + 2.0 * c_nn)), abs(h1d[Ls - 1] - (h_ext_ex + 2.0 * c_nn))))
            err_far = float(np.max(np.abs(h1d[2:Ls - 1] - h_ext_ex)))
        else:
            err_int = float(np.max(np.abs(h1d[1:w_s - 1] - h_int_ex))) if w_s >= 3 else 0.0
            err_bdy = float(max(abs(h1d[0] - (h_int_ex - 2.0 * c_nn)), abs(h1d[w_s - 1] - (h_int_ex - 2.0 * c_nn))))
            err_adj = float(max(abs(h1d[w_s] - (h_ext_ex + 2.0 * c_nn)), abs(h1d[Ls - 1] - (h_ext_ex + 2.0 * c_nn))))
            err_far = float(np.max(np.abs(h1d[w_s + 1:Ls - 1] - h_ext_ex)))
        assert max(err_int, err_bdy, err_adj, err_far) < 1e-13
        if (d, w_s, lam_s, c_nnz) in [(2, 10, 1.0, 0.0), (2, 10, 0.5, 0.0), (2, 1, 0.5, 0.0), (3, 6, 1.0, 0.0), (3, 6, 0.5, 0.0), (3, 4, 0.5, 0.20)]:
            print(
                f"  d={d} (L={Ls:2d}, w={w_s:2d}, lam={lam_s:4.2f}, nn_z={c_nnz:4.2f}): "
                f"slab_err(int={err_int:.2e}, bdy={err_bdy:.2e}, adj={err_adj:.2e}, ext={err_far:.2e}) | "
                f"rand_err(dH={err_H:.2e}, dh={err_hf:.2e})"
            )

    # -------------------------------------------------------------------------
    # Pre-register all simulation kernels & dispatch Modules 4-7 in ONE pool
    # (Longest-Processing-Time-First scheduling -> zero straggler tails,
    #  bit-for-bit identical per-sample seeds and ordering)
    # -------------------------------------------------------------------------
    _KERNELS.clear()

    def reg_2d(L2, lam, nn_boost):
        key = ("2d", L2, lam, nn_boost)
        if key not in _KERNELS:
            Gr, _, _, _ = build_eshelby_2d(L2, lam=lam, nn_boost=nn_boost)
            G2p = (2.0 * np.tile(Gr, (2, 2))).astype(np.float32)
            G2p_x = np.empty((L2, 2 * L2 * L2), dtype=np.float32)
            for fx in range(L2):
                G2p_x[fx] = G2p[:, L2 - fx:2 * L2 - fx].ravel()
            _KERNELS[key] = G2p_x
        return key

    def reg_3d(L3, lam, nn_xy, nn_z=0.0, uniaxial=False):
        key = ("3d", L3, lam, nn_xy, nn_z, uniaxial)
        if key not in _KERNELS:
            Gr, _, Gmax3, _ = build_eshelby_3d(L3, lam=lam, nn_xy=nn_xy, nn_z=nn_z, uniaxial=uniaxial)
            G3p = (2.0 * np.tile(Gr, (2, 2, 2))).astype(np.float32)
            G3p_xz = np.empty((L3, L3, 2 * (L3 ** 3)), dtype=np.float32)
            for fx in range(L3):
                for fz in range(L3):
                    G3p_xz[fx, fz] = G3p[:, L3 - fx:2 * L3 - fx, L3 - fz:2 * L3 - fz].ravel()
            _KERNELS[key] = (G3p_xz, Gmax3)
        return key

    def reg_epm(Le, lam):
        key = ("epm", Le, lam)
        if key not in _KERNELS:
            Gr, Gq = build_epm_2d(Le, lam=lam)
            Gr2 = np.ascontiguousarray(np.tile(Gr, (2, 2)))
            Gq_r = np.ascontiguousarray(Gq[:, :Le // 2 + 1])
            _KERNELS[key] = (Gr2, Gq_r)
        return key

    # Build task specs for Modules 4-7 with (priority_cost, tag, fn, args)
    # Higher priority_cost submitted first to eliminate tail stragglers.
    mod4a_cfg = [
        (16, [0.28, 0.34, 0.40, 0.46], 64),
        (32, [0.24, 0.30, 0.36, 0.42], 48),
        (64, [0.20, 0.25, 0.30, 0.35], 32),
        (128, [0.18, 0.22, 0.26, 0.30], 24),
    ]
    mod4b_cfg = [(32, 48), (64, 32), (128, 24)]
    Rs_3d_c0 = [0.28, 0.32, 0.36, 0.40, 0.44, 0.48, 0.52]
    mod4c_cfg = [(12, 96), (16, 64), (20, 48)]
    Rs_ov = [1.25, 1.35, 1.40, 1.45, 1.50, 1.60]
    Rs_str = [1.32, 1.36, 1.40, 1.44, 1.48, 1.52, 1.56]
    mod6b_cfg = [(12, 144), (16, 96), (20, 64), (24, 48)]
    Rs3_lam = [0.90, 0.98, 1.06, 1.14, 1.22, 1.30, 1.38, 1.46]
    mod6c_cfg = [
        (12, [0.5, 0.25, 0.125, 0.0625], 96),
        (16, [0.5, 0.25, 0.125], 72),
        (20, [0.5, 0.25, 0.125], 40),
    ]
    mod6d_cfg = [
        (12, 1.00, [0.45, 0.55, 0.65, 0.75, 0.85, 0.95], 64),
        (16, 1.00, [0.55, 0.65, 0.75, 0.85, 0.95, 1.05], 48),
        (12, 0.25, [0.95, 1.05, 1.15, 1.25, 1.35], 64),
        (16, 0.25, [1.00, 1.10, 1.20, 1.30, 1.40], 48),
    ]
    Rs_epm_cmp = [0.10, 0.15, 0.20]
    Rs_epm = [0.16, 0.20, 0.24, 0.28, 0.32, 0.36, 0.40]

    jobs = []  # (est_cost, bucket_key, idx_in_bucket, fn, args)

    # 4a
    for L2, Rs2, ns in mod4a_cfg:
        kid = reg_2d(L2, 1.0, 0.0)
        for i_r, R in enumerate(Rs2):
            for s in range(ns):
                jobs.append((L2 * L2, ("4a", L2, i_r), s, _sim_2d_rfim, (kid, L2, R, 10000 + L2 * 100 + int(R * 100) + s * 31, 0.50, False)))
    # 4b
    for L2, ns in mod4b_cfg:
        kid = reg_2d(L2, 1.0, 0.3583)
        for s in range(ns):
            jobs.append((L2 * L2, ("4b", L2), s, _sim_2d_rfim, (kid, L2, 0.70, 20000 + L2 * 100 + s * 37, 0.50, False)))
    # 4c
    for L3, ns in mod4c_cfg:
        kid = reg_3d(L3, 1.0, 0.0, 0.0)
        for i_r, R in enumerate(Rs_3d_c0):
            for s in range(ns):
                jobs.append((L3 ** 3, ("4c", L3, i_r), s, _sim_3d_rfim, (kid, L3, R, 110000 + L3 * 1000 + int(R * 100) * 13 + s * 29, 0.45, 0)))
    # 5a
    kid_5a = reg_2d(128, 1.0, 0.3583)
    for s in range(64):
        jobs.append((128 * 128 + 100, ("5a",), s, _sim_2d_rfim, (kid_5a, 128, 0.92, 40000 + s * 53, 0.55, True)))
    # 5c & 5d: fast 2D L=64 diagnostic comparing finite-size (L=64 vs L=128) & loading control (lam=1 strain vs lam=0 stress)
    kid_5c = reg_2d(64, 1.0, 0.3583)
    for s in range(64):
        jobs.append((64 * 64 + 50, ("5c",), s, _sim_2d_rfim, (kid_5c, 64, 0.92, 95000 + s * 53, 0.55, True)))
    kid_5d = reg_2d(64, 0.0, 0.3583)
    for s in range(64):
        jobs.append((64 * 64 + 50, ("5d",), s, _sim_2d_rfim, (kid_5d, 64, 0.92, 92000 + 92 * 19 + s * 53, 0.85, True)))
    # 5b
    kid_5b = reg_3d(24, 0.0, 0.38, 0.0)
    for s in range(48):
        jobs.append((24 ** 3 + 100, ("5b",), s, _sim_3d_rfim, (kid_5b, 24, 1.48, 45000 + s * 59, 0.85, 1)))
    # 6a
    kid_6a = reg_3d(20, 1.0, 0.38, 0.0)
    for i_r, R in enumerate(Rs_ov):
        for s in range(32):
            jobs.append((20 ** 3, ("6a", i_r), s, _sim_3d_rfim, (kid_6a, 20, R, 50000 + int(R * 100) * 100 + s, 0.90, 2)))
    # 6b
    for L3, ns in mod6b_cfg:
        kid = reg_3d(L3, 0.0, 0.38, 0.0)
        for i_r, R in enumerate(Rs_str):
            for s in range(ns):
                jobs.append((L3 ** 3 + 50, ("6b", L3, i_r), s, _sim_3d_rfim, (kid, L3, R, 500000 + L3 * 1000 + int(R * 100) * 19 + s * 43, 0.90, 0)))
    # 6c
    for L3, lams, ns in mod6c_cfg:
        for lam in lams:
            kid = reg_3d(L3, lam, 0.38, 0.0)
            for i_r, R in enumerate(Rs3_lam):
                for s in range(ns):
                    jobs.append((L3 ** 3, ("6c", L3, lam, i_r), s, _sim_3d_rfim, (kid, L3, R, 60000 + L3 * 1000 + int(lam * 10000) + int(R * 100) * 7 + s * 67, 0.45, 0)))
    # 6d
    for uniax in [False, True]:
        for L3, lam, Rs_c, ns in mod6d_cfg:
            kid = reg_3d(L3, lam, 0.38, 0.0, uniaxial=uniax)
            for i_r, R in enumerate(Rs_c):
                for s in range(ns):
                    jobs.append((L3 ** 3, ("6d", uniax, L3, lam, i_r), s, _sim_3d_rfim, (kid, L3, R, 600000 + int(uniax) * 50000 + L3 * 1000 + int(lam * 1000) + int(R * 100) * 11 + s * 47, 0.45, 3)))
    # 7a
    for L_e, ns in [(32, 48), (64, 32)]:
        kid = reg_epm(L_e, 1.0)
        for R_e in Rs_epm_cmp:
            for sy in (False, True):
                for s in range(ns):
                    jobs.append((L_e * L_e * 2, ("7a", L_e, R_e, sy), s, _sim_epm_2d, (kid, L_e, R_e, 70000 + L_e * 100 + int(R_e * 100) + s * 71, sy)))
    # 7b
    for lam in [1.0, 0.5, 0.25, 0.125]:
        kid = reg_epm(32, lam)
        for i_r, R_e in enumerate(Rs_epm):
            for s in range(64):
                jobs.append((32 * 32 * 4, ("7b", lam, i_r), s, _sim_epm_2d, (kid, 32, R_e, 80000 + int(lam * 1000) * 10 + int(R_e * 100) + s * 73, False)))

    # Sort longest-first and pack into small batches (heavy=1, medium=4, light=12)
    # to eliminate both tail stragglers and per-task IPC overhead.
    jobs.sort(key=lambda item: -item[0])
    batches = []
    cur_meta, cur_work = [], []
    for cost, bkey, sidx, fn, arg in jobs:
        cap = 1 if cost >= 12000 else (4 if cost >= 4000 else 12)
        cur_meta.append((bkey, sidx))
        cur_work.append((fn, arg))
        if len(cur_work) >= cap:
            batches.append((cur_meta, cur_work))
            cur_meta, cur_work = [], []
    if cur_work:
        batches.append((cur_meta, cur_work))

    use_fork = "fork" in mp.get_all_start_methods()
    pool_kwargs = {"max_workers": N_WORKERS}
    if use_fork:
        pool_kwargs["mp_context"] = mp.get_context("fork")
    else:
        pool_kwargs["initializer"] = _init_kernels
        pool_kwargs["initargs"] = (_KERNELS,)

    buckets = {}
    with ProcessPoolExecutor(**pool_kwargs) as ex:
        futs = [(meta, ex.submit(_run_batch, work)) for meta, work in batches]
        for meta, fut in futs:
            for (bkey, sidx), val in zip(meta, fut.result()):
                buckets.setdefault(bkey, {})[sidx] = val

    def get_bucket(bkey, count):
        d = buckets[bkey]
        return [d[i] for i in range(count)]

    # -------------------------------------------------------------------------
    # MODULE 4: Sharp c=0 vs c>0 Core-Stiffness Dichotomy in 2D and 3D Eshelby-RFIM
    # -------------------------------------------------------------------------
    print("\n=== MODULE 4: Sharp c=0 vs c>0 Dichotomy in 2D and 3D Eshelby-RFIM ===", flush=True)
    Rc_2d_c0 = {}
    for L2, Rs2, ns in mod4a_cfg:
        chi_bs = []
        for i_r in range(len(Rs2)):
            res = get_bucket(("4a", L2, i_r), ns)
            chi_bs.append(L2 * np.var([r[1] for r in res]))
        rc = estimate_peak(Rs2, chi_bs)
        Rc_2d_c0[L2] = rc
        ratio_log = rc / (np.log(L2) / np.sqrt(L2))
        print(f"  2D c=0 L={L2:3d}: R_c(L)={rc:.3f}, R_c/(ln(L)/sqrt(L))={ratio_log:.3f}")
    assert Rc_2d_c0[16] > Rc_2d_c0[32] > Rc_2d_c0[64] > Rc_2d_c0[128]

    chi_2d_cpos, w_2d_cpos, dmb_2d_cpos = {}, {}, {}
    for L2, ns in mod4b_cfg:
        res = get_bucket(("4b", L2), ns)
        dms = np.array([r[0] for r in res])
        dmbs = np.array([r[1] for r in res])
        chi_2d_cpos[L2] = L2 * np.var(dmbs)
        dmb_2d_cpos[L2] = float(dmbs.mean())
        w_2d_cpos[L2] = L2 * float(dms.mean()) / float(dmbs.mean())
        print(f"  2D c>0 L={L2:3d} R=0.70: <dmb>={dmb_2d_cpos[L2]:.3f}, chi_b={chi_2d_cpos[L2]:5.2f}, w_ratio=L<dm>/<dmb>={w_2d_cpos[L2]:.2f}")
    assert chi_2d_cpos[128] > chi_2d_cpos[64] > chi_2d_cpos[32]
    assert dmb_2d_cpos[128] > 0.85
    w_exp_2d = np.log(w_2d_cpos[128] / w_2d_cpos[32]) / np.log(4.0)
    print(f"  2D c>0 band-width scaling exponent (L=32..128): w ~ L^{w_exp_2d:.3f} (sublinear < 0.75)")
    assert 0.30 < w_exp_2d < 0.75

    rc_3d_c0, peak_chi_3d_c0, dmb_3d_c0 = {}, {}, {}
    for L3, ns in mod4c_cfg:
        cbs, dmbs, samps = [], [], []
        for i_r in range(len(Rs_3d_c0)):
            res = get_bucket(("4c", L3, i_r), ns)
            arr = np.array([r[1] for r in res])
            samps.append(arr)
            cbs.append((L3 ** 2) * float(np.var(arr)))
            dmbs.append(float(np.mean(arr)))
        rc_pk = estimate_peak(Rs_3d_c0, cbs)
        bm, bs = bootstrap_peak(Rs_3d_c0, samps, L3 ** 2, nboot=500, seed=100 + L3)
        rc_3d_c0[L3] = (rc_pk, bm, bs)
        peak_chi_3d_c0[L3] = max(cbs)
        dmb_3d_c0[L3] = dmbs
        print(
            f"  3D c=0 L={L3:2d}: R_c(pk)={rc_pk:.3f} (boot {bm:.3f}+/-{bs:.3f}), max(chi_b)={max(cbs):5.1f}, "
            f"<dmb>@(0.28,0.36,0.40,0.44,0.52)=({dmbs[0]:.3f},{dmbs[2]:.3f},{dmbs[3]:.3f},{dmbs[4]:.3f},{dmbs[6]:.3f})"
        )
    assert dmb_3d_c0[20][0] > dmb_3d_c0[16][0] > dmb_3d_c0[12][0] > 1.75
    assert dmb_3d_c0[20][6] < dmb_3d_c0[16][6] < dmb_3d_c0[12][6]
    assert peak_chi_3d_c0[20] > peak_chi_3d_c0[16] > peak_chi_3d_c0[12]
    assert all(0.38 < rc_3d_c0[L3][0] < 0.46 for L3 in [12, 16, 20])

    # -------------------------------------------------------------------------
    # MODULE 5: Direct Anisotropic Structure Factor S_ava(q_perp, q_par)
    # -------------------------------------------------------------------------
    print("\n=== MODULE 5: Anisotropic Critical Structure Factor S_ava(q_perp, q_par) ===", flush=True)
    L2s = 128
    res2_sf = get_bucket(("5a",), 64)
    Sk2 = np.mean([r[3] for r in res2_sf], axis=0)
    dq_bin2 = 2.0 * np.pi / L2s
    qs2, dqs2_int, dqs2_hw, s02 = [], [], [], []
    printed_nys, printed_dq_int, printed_dq_hw = [], [], []
    idx_qpar = np.concatenate([np.arange(0, L2s // 4 + 1), np.arange(L2s - L2s // 4, L2s)])
    for ny in [12, 14, 16, 18, 20, 24, 28]:
        qy_v = ny * dq_bin2
        sl = 0.5 * (Sk2[ny, :] + Sk2[L2s - ny, :])
        s0 = sl[0]
        dq_int = (float(np.sum(sl[idx_qpar])) * dq_bin2 / s0) * (2.0 / np.pi)
        sl_pos = 0.5 * (sl[:L2s // 4] + np.concatenate([[sl[0]], sl[L2s - 1:L2s - L2s // 4:-1]]))
        dq_hw = hwhm_pos(sl_pos, dq_bin2)
        if ny in [12, 16, 20, 24, 28]:
            printed_nys.append(ny)
            printed_dq_int.append(dq_int)
            printed_dq_hw.append(dq_hw)
            print(
                f"  2D strain L=128 R=0.92 | ny={ny:2d} q_perp={qy_v:.4f} S(q_perp,0)={s0:7.3f} "
                f"dq_int={dq_int:.4f} dq_HWHM={dq_hw:.4f} dq_int/q_perp^2={dq_int/qy_v**2:.3f}"
            )
        if dq_int > 2.0 * dq_bin2 and not np.isnan(dq_hw):
            qs2.append(qy_v)
            dqs2_int.append(dq_int)
            dqs2_hw.append(dq_hw)
            s02.append(s0)
    zeta_2d = float(np.polyfit(np.log(qs2), np.log(dqs2_int), 1)[0])
    zeta_2d_hw = float(np.polyfit(np.log(qs2), np.log(dqs2_hw), 1)[0])
    alpha_2d = float(-np.polyfit(np.log(qs2), np.log(s02), 1)[0])
    loc_slopes_int = [
        float(np.log(printed_dq_int[i + 1] / printed_dq_int[i]) / np.log(printed_nys[i + 1] / printed_nys[i]))
        for i in range(len(printed_nys) - 1)
    ]
    loc_slopes_hw = [
        float(np.log(printed_dq_hw[i + 1] / printed_dq_hw[i]) / np.log(printed_nys[i + 1] / printed_nys[i]))
        for i in range(len(printed_nys) - 1)
    ]
    G2_ava = np.fft.ifft2(Sk2).real
    G2_ava /= G2_ava[0, 0]
    print(f"  2D strain FIT (7 pts, ny=12,14,16,18,20,24,28): zeta(int)={zeta_2d:.3f}, zeta(HWHM)={zeta_2d_hw:.3f}, S~q_perp^(-{alpha_2d:.3f})")
    int_sl_str = ", ".join(f"{x:.3f}" for x in loc_slopes_int)
    hw_sl_str = ", ".join(f"{x:.3f}" for x in loc_slopes_hw)
    print(f"  2D local slopes (ny=12->16->20->24->28): int=[{int_sl_str}], HWHM=[{hw_sl_str}]")
    print(f"  2D strain G_ava(r=64): G_par={G2_ava[0, 64]:+.4f} vs G_perp={G2_ava[64, 0]:+.4f}")
    assert abs(zeta_2d - 1.760) < 0.01
    assert abs(zeta_2d_hw - 2.579) < 0.01
    assert 2.50 < alpha_2d < 3.60
    assert G2_ava[0, 64] > 0.15 and G2_ava[0, 64] > 5.0 * abs(G2_ava[64, 0])

    # 2D L=64 diagnostic at identical physical wavevectors q_perp = 0.5890..1.3744 (ny=6,8,10,12,14)
    L2d = 64
    dq_bin_d = 2.0 * np.pi / L2d
    idx_qpar_d = np.concatenate([np.arange(0, L2d // 4 + 1), np.arange(L2d - L2d // 4, L2d)])
    diag_2d = {}
    for bkey_d, label_d in [(("5c",), "2D strain L=64 lam=1 R=0.92"), (("5d",), "2D stress L=64 lam=0 R=0.92")]:
        res_d = get_bucket(bkey_d, 64)
        Sk_d = np.mean([r[3] for r in res_d], axis=0)
        G_d = np.fft.ifft2(Sk_d).real
        G_d /= G_d[0, 0]
        nys_d = [6, 8, 10, 12, 14]
        qs_d, dqi_d, dqh_d = [], [], []
        for ny_d in nys_d:
            qy_d = ny_d * dq_bin_d
            sl_d = 0.5 * (Sk_d[ny_d, :] + Sk_d[L2d - ny_d, :])
            s0_d = sl_d[0]
            dq_int_d = (float(np.sum(sl_d[idx_qpar_d])) * dq_bin_d / s0_d) * (2.0 / np.pi)
            sl_pos_d = 0.5 * (sl_d[:L2d // 4] + np.concatenate([[sl_d[0]], sl_d[L2d - 1:L2d - L2d // 4:-1]]))
            dq_hw_d = hwhm_pos(sl_pos_d, dq_bin_d)
            qs_d.append(qy_d)
            dqi_d.append(dq_int_d)
            dqh_d.append(dq_hw_d)
        zi_d = float(np.polyfit(np.log(qs_d), np.log(dqi_d), 1)[0])
        zh_d = float(np.polyfit(np.log(qs_d), np.log(dqh_d), 1)[0])
        loc_d = [float(np.log(dqi_d[i + 1] / dqi_d[i]) / np.log(nys_d[i + 1] / nys_d[i])) for i in range(len(nys_d) - 1)]
        diag_2d[bkey_d[0]] = (zi_d, zh_d, loc_d, float(G_d[0, 32]), float(G_d[32, 0]))
        loc_d_str = ", ".join(f"{x:.3f}" for x in loc_d)
        print(
            f"  {label_d} (same q_perp, ny=6..14): zeta(int)={zi_d:.3f}, zeta(HWHM)={zh_d:.3f}, "
            f"loc_int=[{loc_d_str}] | G_par(32)={G_d[0, 32]:+.4f} vs G_perp(32)={G_d[32, 0]:+.4f}"
        )
    assert diag_2d["5c"][3] > 0.15 and diag_2d["5d"][3] > diag_2d["5c"][3] + 0.08
    assert zeta_2d > diag_2d["5c"][0] + 0.30  # confirms strong L=64 -> L=128 finite-size drift

    L3s = 24
    res3_sf = get_bucket(("5b",), 48)
    Sk3 = np.mean([r[3] for r in res3_sf], axis=0)
    dq_bin3 = 2.0 * np.pi / L3s
    ratios_zx = []
    for ny in [4, 5, 6]:
        qy_v = ny * dq_bin3
        rx = 0.5 * (Sk3[ny, :L3s // 2, 0] + Sk3[L3s - ny, :L3s // 2, 0])
        rz = 0.5 * (Sk3[ny, 0, :L3s // 2] + Sk3[L3s - ny, 0, :L3s // 2])
        dqx = hwhm_pos(rx, dq_bin3)
        dqz = hwhm_pos(rz, dq_bin3)
        ratios_zx.append(dqz / dqx)
        print(f"  3D stress L=24 R=1.48 | ny={ny} q_y={qy_v:.4f} dqx={dqx:.4f} dqz={dqz:.4f} dqz/dqx={dqz/dqx:.3f} (bare 2*sqrt(kappa)=2.000)")
    G3_ava = np.fft.ifftn(Sk3).real
    G3_ava /= G3_ava[0, 0, 0]
    print(f"  3D stress mean dqz/dqx (ny=4..6) = {float(np.mean(ratios_zx)):.3f} (bare 2*sqrt(kappa)=2.000)")
    print(f"  3D stress G_ava(r=12): G_x={G3_ava[0, 12, 0]:+.4f}, G_z={G3_ava[0, 0, 12]:+.4f}, G_y={G3_ava[12, 0, 0]:+.4f}")
    assert 1.70 < float(np.mean(ratios_zx)) < 2.35
    assert G3_ava[0, 12, 0] > 0.08 and G3_ava[0, 0, 12] > 0.08 and G3_ava[12, 0, 0] < 0.02

    # -------------------------------------------------------------------------
    # MODULE 6: 3D Overshoot R_o, Stress-Control FSS, lambda-Scaling, & Uniaxial Control
    # -------------------------------------------------------------------------
    print("\n=== MODULE 6: 3D Overshoot R_o, Stress FSS, lambda-Scaling & Uniaxial Control ===", flush=True)
    m_grid = np.linspace(-0.95, 0.85, 37)
    idx_win = (m_grid >= -0.75) & (m_grid <= 0.45)
    overshoots = {}
    rng_ov = np.random.default_rng(5150)
    for i_r, R in enumerate(Rs_ov):
        res = get_bucket(("6a", i_r), 32)
        curves = np.array([r[3] for r in res])[:, idx_win]
        msig = np.nanmean(curves, axis=0)
        pk = int(np.nanargmax(msig))
        ov = float(msig[pk] - np.nanmin(msig[pk:]))
        bovs = []
        for _ in range(500):
            ii = rng_ov.integers(0, len(curves), size=len(curves))
            mb = np.nanmean(curves[ii], axis=0)
            p_b = int(np.nanargmax(mb))
            bovs.append(float(mb[p_b] - np.nanmin(mb[p_b:])))
        overshoots[R] = ov
        print(f"  3D strain L=20 R={R:4.2f}: overshoot={ov:.5f} (boot {float(np.mean(bovs)):.5f}+/-{float(np.std(bovs)):.5f})")
    assert overshoots[1.35] > 0.03 and overshoots[1.40] > 0.01 and overshoots[1.60] < 0.002

    fss_Ls, fss_rm_pt, fss_rm, fss_sm, fss_rb_pt, fss_rb, fss_sb = [], [], [], [], [], [], []
    all_samps_m = []
    peak_chim = {}
    for L3, ns in mod6b_cfg:
        chim, dms, chib, samps_m, samps_b = [], [], [], [], []
        for i_r in range(len(Rs_str)):
            res = get_bucket(("6b", L3, i_r), ns)
            am = np.array([r[0] for r in res])
            ab = np.array([r[1] for r in res])
            samps_m.append(am)
            samps_b.append(ab)
            chim.append((L3 ** 3) * float(np.var(am)))
            dms.append(float(np.mean(am)))
            chib.append((L3 ** 2) * float(np.var(ab)))
        rc_m = estimate_peak(Rs_str, chim)
        bm_m, bs_m = bootstrap_peak(Rs_str, samps_m, L3 ** 3, nboot=500, seed=200 + L3)
        rc_b = estimate_peak(Rs_str, chib)
        bm_b, bs_b = bootstrap_peak(Rs_str, samps_b, L3 ** 2, nboot=500, seed=300 + L3)
        fss_Ls.append(float(L3))
        fss_rm_pt.append(rc_m)
        fss_rm.append(bm_m)
        fss_sm.append(bs_m)
        fss_rb_pt.append(rc_b)
        fss_rb.append(bm_b)
        fss_sb.append(bs_b)
        all_samps_m.append((L3, samps_m))
        peak_chim[L3] = max(chim)
        print(
            f"  3D stress FSS L={L3:2d} (ns={ns:3d}): R_pk(chi_m)={rc_m:.3f} (boot {bm_m:.3f}+/-{bs_m:.3f}, max chi_m={max(chim):6.1f}) | "
            f"R_pk(chi_b)={rc_b:.3f} (boot {bm_b:.3f}+/-{bs_b:.3f}) | <dm>@(1.36,1.44,1.56)=({dms[1]:.3f},{dms[3]:.3f},{dms[6]:.3f})"
        )
    fss_Ls = np.array(fss_Ls)
    fss_rm_pt = np.array(fss_rm_pt)
    fss_rm = np.array(fss_rm)
    fss_sm = np.array(fss_sm)
    fss_rb_pt = np.array(fss_rb_pt)
    fss_rb = np.array(fss_rb)
    fss_sb = np.array(fss_sb)
    # Joint end-to-end bootstrap of the weighted FSS extrapolation (checks SE realism)
    rng_jb = np.random.default_rng(777)
    jb_peaks = np.empty((500, len(fss_Ls)))
    for b_idx in range(500):
        for li, (L3, samps_m) in enumerate(all_samps_m):
            ys_b = [float((L3 ** 3) * np.var(arr[rng_jb.integers(0, len(arr), size=len(arr))])) for arr in samps_m]
            jb_peaks[b_idx, li] = estimate_peak(Rs_str, ys_b)
    print("  3D stress FSS extrapolations R_pk(chi_m, L) = R_c^stress(inf) - a * L^(-1/nu):")
    extrap_vals = {}
    for inv_nu in [0.81, 1.00, 1.20, 1.60]:
        xs_nu = fss_Ls ** (-inv_nu)
        c0_pt, se0_pt, _, chi2_pt = weighted_linear_extrap(xs_nu, fss_rm_pt, fss_sm)
        c0_bm, se0_bm, _, chi2_bm = weighted_linear_extrap(xs_nu, fss_rm, fss_sm)
        jb_c0 = [weighted_linear_extrap(xs_nu, jb_peaks[b_idx], fss_sm)[0] for b_idx in range(500)]
        extrap_vals[inv_nu] = (c0_pt, se0_pt, c0_bm, se0_bm)
        print(
            f"    1/nu={inv_nu:.2f}: point-fit={c0_pt:.3f}+/-{se0_pt:.3f} (chi2/2dof={chi2_pt/2:.2f}) | "
            f"boot-mean-fit={c0_bm:.3f}+/-{se0_bm:.3f} (chi2/2dof={chi2_bm/2:.2f}) | "
            f"joint-boot SE={float(np.std(jb_c0)):.3f}"
        )
    c0_b, se0_b, _, chi2_b = weighted_linear_extrap(fss_Ls ** (-1.00), fss_rb_pt, fss_sb)
    print(f"    chi_b check (1/nu=1.00, point-fit): R_c^stress(inf) = {c0_b:.3f} +/- {se0_b:.3f} (chi2/2dof={chi2_b/2:.2f})")
    assert peak_chim[24] > peak_chim[20] > peak_chim[16] > peak_chim[12]
    assert fss_rm[-1] > fss_rm[0]
    assert 1.40 < extrap_vals[1.00][0] < 1.56

    lam_pts = []
    for L3, lams, ns in mod6c_cfg:
        for lam in lams:
            cbs, dmbs = [], []
            for i_r in range(len(Rs3_lam)):
                res = get_bucket(("6c", L3, lam, i_r), ns)
                arr_b = np.array([r[1] for r in res])
                cbs.append((L3 * L3) * float(np.var(arr_b)))
                dmbs.append(float(np.mean(arr_b)))
            rc_pk = estimate_peak(Rs3_lam, cbs)
            # Linear crossing where <dmb> descends through 0.70 (verify monotone crossing)
            r_half = float("nan")
            for j in range(len(dmbs) - 1):
                if dmbs[j] >= 0.70 >= dmbs[j + 1]:
                    r_half = Rs3_lam[j] + (0.70 - dmbs[j]) / (dmbs[j + 1] - dmbs[j]) * (Rs3_lam[j + 1] - Rs3_lam[j])
                    break
            assert not np.isnan(r_half)
            lam_pts.append((L3 / lam, L3, lam, rc_pk, r_half))
            print(f"  3D lam-scaling L={L3:2d} lam={lam:6.4f} (L/lam={L3/lam:5.1f}): R_c(pk)={rc_pk:.3f}, R(<dmb>=0.7)={r_half:.3f}")

    Ro_3d = 1.455
    Leff_arr = np.array([p[0] for p in lam_pts])
    dR_pk = Ro_3d - np.array([p[3] for p in lam_pts])
    dR_hf = Ro_3d - np.array([p[4] for p in lam_pts])
    sl_pk, ic_pk = np.polyfit(np.log(Leff_arr), np.log(dR_pk), 1)
    r2_pk = 1.0 - np.sum((np.log(dR_pk) - (sl_pk * np.log(Leff_arr) + ic_pk)) ** 2) / np.sum((np.log(dR_pk) - np.mean(np.log(dR_pk))) ** 2)
    sl_hf, ic_hf = np.polyfit(np.log(Leff_arr), np.log(dR_hf), 1)
    r2_hf = 1.0 - np.sum((np.log(dR_hf) - (sl_hf * np.log(Leff_arr) + ic_hf)) ** 2) / np.sum((np.log(dR_hf) - np.mean(np.log(dR_hf))) ** 2)
    print(f"  3D lambda-scaling FIT (anchored to R_o={Ro_3d}):")
    print(f"    from chi_b peak : slope={sl_pk:.4f} => nu_eff={-1/sl_pk:.3f}, R^2={r2_pk:.4f}")
    print(f"    from <dmb>=0.70 : slope={sl_hf:.4f} => nu_eff={-1/sl_hf:.3f}, R^2={r2_hf:.4f}")
    assert 1.45 < (-1.0 / sl_pk) < 2.35 and r2_pk > 0.90
    assert r2_hf > 0.92 and lam_pts[3][3] > 1.25

    # Exact PDF vector coordinates extracted from Fig. S9(b) (Rc_and_Ro.pdf) of Rossi et al. (PRB 2023)
    rossi_L = np.array([48.0, 64.0, 80.0, 104.0, 128.0])
    rossi_Rc = np.array([1.105, 1.145, 1.175, 1.205, 1.225])
    sl_r, ic_r = np.polyfit(np.log(rossi_L), np.log(1.44 - rossi_Rc), 1)
    r2_r = 1.0 - np.sum((np.log(1.44 - rossi_Rc) - (sl_r * np.log(rossi_L) + ic_r)) ** 2) / np.sum((np.log(1.44 - rossi_Rc) - np.mean(np.log(1.44 - rossi_Rc))) ** 2)
    print(f"  Vector-extracted Rossi et al. 3D Fig.S9b anchored to R_o=1.44: slope={sl_r:.4f} (nu_eff={-1/sl_r:.3f}), R^2={r2_r:.4f}")
    assert r2_r > 0.995

    print("  3D Uniaxial vs Biaxial control (identical G_max=2.520 and leading S_Y small-angle form -(4kx^2+kz^2)/ky^2):")
    uniax_res = {}
    for uniax in [False, True]:
        tag = "UNIAXIAL" if uniax else "BIAXIAL "
        for L3, lam, Rs_c, ns in mod6d_cfg:
            _, _, Gmax3, I3_c = build_eshelby_3d(L3, lam=lam, nn_xy=0.38, nn_z=0.0, uniaxial=uniax)
            cbs, samps, dmb_y, dmb_x = [], [], [], []
            for i_r in range(len(Rs_c)):
                res = get_bucket(("6d", uniax, L3, lam, i_r), ns)
                arr = np.array([r[2] if uniax else r[1] for r in res])
                samps.append(arr)
                cbs.append((L3 ** 2) * float(np.var(arr)))
                dmb_y.append(float(np.mean([r[2] for r in res])))
                dmb_x.append(float(np.mean([r[3] for r in res])))
            rc = estimate_peak(Rs_c, cbs)
            bm, bs = bootstrap_peak(Rs_c, samps, L3 ** 2, nboot=400, seed=400 + int(uniax) * 50 + L3)
            uniax_res[(uniax, L3, lam)] = (rc, bm, bs, max(cbs), dmb_y, dmb_x)
            idx_ref = 2
            print(
                f"    {tag} L={L3:2d} lam={lam:4.2f} (Gmax={Gmax3:.3f}, I3={I3_c:.4f}): R_c(pk)={rc:.3f} (boot {bm:.3f}+/-{bs:.3f}), "
                f"max(chi_b)={max(cbs):5.1f}, @R={Rs_c[idx_ref]:.2f}: <dmb_y>={dmb_y[idx_ref]:.3f} vs <dmb_x>={dmb_x[idx_ref]:.3f}"
            )
    assert uniax_res[(True, 16, 1.00)][4][2] > 4.0 * uniax_res[(True, 16, 1.00)][5][2]
    assert uniax_res[(True, 16, 1.00)][3] > uniax_res[(True, 12, 1.00)][3]
    assert uniax_res[(True, 16, 0.25)][0] > uniax_res[(True, 16, 1.00)][0] + 0.40
    assert uniax_res[(False, 16, 0.25)][0] > uniax_res[(False, 16, 1.00)][0] + 0.25

    # -------------------------------------------------------------------------
    # MODULE 7: Multi-Yield vs Single-Yield Exact 2D Lattice EPM (c=0) + EPM lambda-Scaling
    # -------------------------------------------------------------------------
    print("\n=== MODULE 7: 2D Lattice EPM (Rossi PRL 2022, c=0): Multi-Yield vs Single-Yield & lambda-Scaling ===", flush=True)
    dnb_my, dnb_sy = {}, {}
    for L_e, ns in [(32, 48), (64, 32)]:
        for R_e in Rs_epm_cmp:
            rm = get_bucket(("7a", L_e, R_e, False), ns)
            rs = get_bucket(("7a", L_e, R_e, True), ns)
            dnb_my[(L_e, R_e)] = float(np.mean([r[1] for r in rm]))
            dnb_sy[(L_e, R_e)] = float(np.mean([r[1] for r in rs]))
        print(
            f"  2D EPM c=0 L={L_e:2d}: Multi-yield <dnb>@(0.10,0.15,0.20)=({dnb_my[(L_e,0.10)]:.3f},{dnb_my[(L_e,0.15)]:.3f},{dnb_my[(L_e,0.20)]:.3f}) | "
            f"Single-yield=({dnb_sy[(L_e,0.10)]:.3f},{dnb_sy[(L_e,0.15)]:.3f},{dnb_sy[(L_e,0.20)]:.3f})"
        )
    assert dnb_sy[(64, 0.15)] < dnb_sy[(32, 0.15)] - 0.05
    assert dnb_sy[(64, 0.20)] < dnb_sy[(32, 0.20)] - 0.15
    assert dnb_my[(64, 0.15)] > dnb_sy[(64, 0.15)] + 0.10
    assert dnb_my[(64, 0.20)] > dnb_sy[(64, 0.20)] + 0.18

    epm_dnb_32 = {}
    idx_032 = Rs_epm.index(0.32)
    for lam in [1.0, 0.5, 0.25, 0.125]:
        cbs, dm32 = [], []
        for i_r in range(len(Rs_epm)):
            res = get_bucket(("7b", lam, i_r), 64)
            cbs.append(32.0 * float(np.var([r[1] for r in res])))
            dm32.append(float(np.mean([r[1] for r in res])))
        rc_e = estimate_peak(Rs_epm, cbs)
        assert all(dm32[j] > dm32[j + 1] for j in range(len(dm32) - 1))
        r50_e = float(np.interp(0.50, dm32[::-1], Rs_epm[::-1]))
        epm_dnb_32[lam] = (rc_e, dm32[idx_032], r50_e)
        print(f"  2D EPM L=32 lam={lam:5.3f}: R_c(chi_b)={rc_e:.3f}, R(<dnb>=0.50)={r50_e:.3f}, <dnb>@R=0.32={dm32[idx_032]:.3f}")
    assert epm_dnb_32[0.125][1] > epm_dnb_32[0.25][1] > epm_dnb_32[0.5][1] > epm_dnb_32[1.0][1]
    assert epm_dnb_32[0.125][2] > epm_dnb_32[0.25][2] > epm_dnb_32[0.5][2] > epm_dnb_32[1.0][2]
    assert epm_dnb_32[0.125][0] > epm_dnb_32[1.0][0] + 0.04

    elapsed = time.time() - t0
    print(f"\nALL PC-000533 VERIFICATION ASSERTIONS PASSED in {elapsed:.1f}s!")


if __name__ == "__main__":
    main()
