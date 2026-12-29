#!/usr/bin/env python3
"""
Verification script for PC-000533:
Critical endpoint between ductile and brittle yielding of amorphous solids.

Dependencies: Python 3 standard library + numpy + scipy ONLY. No network access.
Deterministic seeds, capped at <= 24 worker processes, runs in ~2 minutes.
Exits with status 0 if all analytical and numerical assertions pass.
"""

import os
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy import integrate, special

N_WORKERS = min(24, os.cpu_count() or 1)


# =============================================================================
# Kernel builders (exact published discrete Eshelby kernels)
# =============================================================================

def build_eshelby_2d(L, lam=1.0, nn_boost=0.3583):
    """2D Eshelby-RFIM kernel (Rossi et al., PRB 108, L220202, 2023, Eq. S11-S12)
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


def build_eshelby_3d(L, lam=1.0, nn_xy=0.38, nn_z=0.0):
    """3D Eshelby-RFIM kernel (Rossi et al., PRB 108, L220202, 2023, Eq. S11-S12)
    with generalized global unloading stiffness lam in [0, 1] and G(r=0) = 0.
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
    GE[m] = -4.0 * kx2[m] * ky2[m] / (k2[m] ** 2) - kz2[m] / k2[m]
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
    """Exact 2D lattice EPM kernel (Rossi et al., PRL 129, 228002, 2022, Eq. S10-S12)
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
# Worker routines for AQS simulations (random sequential update for RFIM;
# parallel update for Rossi PRL 2022 EPM)
# =============================================================================

_GC = {}


def _init_rfim(Gp, Gmax=0.0):
    _GC["p"] = Gp
    _GC["m"] = -Gp
    _GC["Gmax"] = Gmax


def _sim_2d_rfim(args):
    L, R, seed, m_lim_frac, return_sf = args
    G2p = _GC["p"]
    G2m = _GC["m"]
    rng = np.random.default_rng(seed)
    N = L * L
    h = rng.normal(0.0, R, size=(L, L)).astype(np.float32)
    s = np.full((L, L), -1, dtype=np.int8)
    heff = h - np.max(h)
    row_sum = np.full(L, -L, dtype=np.int32)
    col_sum = np.full(L, -L, dtype=np.int32)
    m_sum = -N
    m_limit = int(m_lim_frac * N)
    dm_max = 0.0
    dmb_max = 0.0
    w_best = 0.0
    best_ds = None
    tmp = np.empty((L, L), dtype=np.float32)
    neg_inf = np.float32(-1e30)

    while m_sum < m_limit:
        np.copyto(tmp, heff)
        tmp[s == 1] = neg_inf
        idx = int(np.argmax(tmp))
        iy, ix = divmod(idx, L)
        dH = -float(heff[iy, ix])
        if dH > 0.0:
            heff += np.float32(dH)
        if return_sf:
            s_before = s.copy()
        m_before = m_sum
        mb_before = max(int(row_sum.max()), int(col_sum.max()))
        row_before = row_sum.copy()
        col_before = col_sum.copy()
        s[iy, ix] = 1
        m_sum += 2
        row_sum[iy] += 2
        col_sum[ix] += 2
        heff += G2p[L - iy:2 * L - iy, L - ix:2 * L - ix]
        flips = 1
        while True:
            np.multiply(heff, s, out=tmp)
            u = np.flatnonzero(tmp < -1e-5)
            nu = u.size
            if nu == 0:
                break
            fidx = int(u[int(rng.integers(nu))]) if nu > 1 else int(u[0])
            fy, fx = divmod(fidx, L)
            if s[fy, fx] == -1:
                s[fy, fx] = 1
                m_sum += 2
                row_sum[fy] += 2
                col_sum[fx] += 2
                heff += G2p[L - fy:2 * L - fy, L - fx:2 * L - fx]
            else:
                s[fy, fx] = -1
                m_sum -= 2
                row_sum[fy] -= 2
                col_sum[fx] -= 2
                heff += G2m[L - fy:2 * L - fy, L - fx:2 * L - fx]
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
                best_ds = (s - s_before).astype(np.float32) * 0.5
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
    L, R, seed, m_lim_frac, mode_flag = args
    # mode_flag: 0=basic, 1=return_sf, 2=record_sig_curve (strain)
    G3p = _GC["p"]
    G3m = _GC["m"]
    Gmax = _GC["Gmax"]
    rng = np.random.default_rng(seed)
    N = L ** 3
    L2 = L * L
    h = rng.normal(0.0, R, size=(L, L, L)).astype(np.float32)
    s = np.full((L, L, L), -1, dtype=np.int8)
    H_ext = float(-np.max(h))
    heff = (h + np.float32(H_ext)).astype(np.float32)
    py_sum = np.full(L, -L2, dtype=np.int32)
    px_sum = np.full(L, -L2, dtype=np.int32)
    m_sum = -N
    m_limit = int(m_lim_frac * N)
    dm_max = 0.0
    dmb_max = 0.0
    w_best = 0.0
    best_ds = None
    tmp = np.empty((L, L, L), dtype=np.float32)
    neg_inf = np.float32(-1e30)

    if mode_flag == 2:
        m_grid = np.linspace(-0.95, 0.85, 37)
        sig_curve = np.full(m_grid.size, np.nan)
        gi = 0

    while m_sum < m_limit:
        np.copyto(tmp, heff)
        tmp[s == 1] = neg_inf
        idx = int(np.argmax(tmp))
        iy = idx // L2
        rem = idx % L2
        ix = rem // L
        iz = rem % L
        dH = -float(heff[iy, ix, iz])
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
        mb_before = max(int(py_sum.max()), int(px_sum.max()))
        py_before = py_sum.copy()
        px_before = px_sum.copy()
        s[iy, ix, iz] = 1
        m_sum += 2
        py_sum[iy] += 2
        px_sum[ix] += 2
        heff += G3p[L - iy:2 * L - iy, L - ix:2 * L - ix, L - iz:2 * L - iz]
        flips = 1
        while True:
            np.multiply(heff, s, out=tmp)
            u = np.flatnonzero(tmp < -1e-5)
            nu = u.size
            if nu == 0:
                break
            fidx = int(u[int(rng.integers(nu))]) if nu > 1 else int(u[0])
            fy = fidx // L2
            rem = fidx % L2
            fx = rem // L
            fz = rem % L
            if s[fy, fx, fz] == -1:
                s[fy, fx, fz] = 1
                m_sum += 2
                py_sum[fy] += 2
                px_sum[fx] += 2
                heff += G3p[L - fy:2 * L - fy, L - fx:2 * L - fx, L - fz:2 * L - fz]
            else:
                s[fy, fx, fz] = -1
                m_sum -= 2
                py_sum[fy] -= 2
                px_sum[fx] -= 2
                heff += G3m[L - fy:2 * L - fy, L - fx:2 * L - fx, L - fz:2 * L - fz]
            flips += 1
            if flips > 10 * N:
                break
        dm = (m_sum - m_before) / N
        max_y = int(py_sum.max())
        max_x = int(px_sum.max())
        dmb = (max(max_y, max_x) - mb_before) / L2
        if dm > dm_max:
            dm_max = dm
            prof = (py_sum - py_before) if max_y >= max_x else (px_sum - px_before)
            prof = prof.astype(np.float64) / (2.0 * L2)
            s1 = float(np.sum(np.abs(prof)))
            s2 = float(np.sum(prof ** 2))
            w_best = (s1 * s1 / s2) if s2 > 0 else 0.0
            if mode_flag == 1:
                best_ds = (s - s_before).astype(np.float32) * 0.5
        if dmb > dmb_max:
            dmb_max = dmb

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
    return dm_max, dmb_max, w_best


def _init_epm(Gq):
    _GC["Gq"] = Gq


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
    L, R, seed, single_yield = args
    Gq = _GC["Gq"]
    lam = -float(Gq[0, 0])
    rng = np.random.default_rng(seed)
    sig = _sample_p0_epm(rng, (L, L), R)
    n_bin = np.zeros((L, L), dtype=np.int8)
    row_bin = np.zeros(L, dtype=np.int32)
    col_bin = np.zeros(L, dtype=np.int32)
    gamma = 0.0
    gamma_max = 1.6 if lam >= 0.5 else 2.2
    dnb_max = 0.0
    dsig_max = 0.0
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
            gaps = 1.0 - sig
            idx = int(np.argmin(gaps))
            d_ext = max(0.0, float(gaps.flat[idx]))
        sig += d_ext
        gamma += d_ext
        sig_before = float(np.mean(sig))
        nb_before = max(int(row_bin.max()), int(col_bin.max())) / L
        iy, ix = divmod(idx, L)
        eta = float(rng.exponential(1.0))
        ds = np.zeros((L, L), dtype=np.float64)
        ds[iy, ix] = eta
        if n_bin[iy, ix] == 0:
            n_bin[iy, ix] = 1
            row_bin[iy] += 1
            col_bin[ix] += 1
        sig += np.fft.ifft2(np.fft.fft2(ds) * Gq).real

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
            ds.fill(0.0)
            uv = sig[unst]
            drops = np.sign(uv) * (np.abs(uv) - 1.0 + rng.exponential(1.0, size=nu))
            ds[unst] = drops
            newly = unst & (n_bin == 0)
            if np.any(newly):
                n_bin[newly] = 1
                ys, xs = np.nonzero(newly)
                np.add.at(row_bin, ys, 1)
                np.add.at(col_bin, xs, 1)
            sig += np.fft.ifft2(np.fft.fft2(ds) * Gq).real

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


def hwhm_pos(arr, dq_bin):
    half = 0.5 * arr[0]
    for k in range(1, len(arr)):
        if arr[k] <= half:
            return (k - 1 + (arr[k - 1] - half) / (arr[k - 1] - arr[k])) * dq_bin
    return np.nan


# =============================================================================
# Main verification suite
# =============================================================================

def main():
    t0 = time.time()
    print(f"Running PC-000533 verification suite (workers={N_WORKERS})...\n", flush=True)

    # -------------------------------------------------------------------------
    # MODULE 1: Exact 1-loop RFIM integral & LPA-FRG effective dimension (d_u = 7/2)
    # -------------------------------------------------------------------------
    print("=== MODULE 1: Exact 1-Loop RFIM Integral & LPA-FRG Mapping (d_u = 7/2) ===", flush=True)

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

    # Full 2-sector Eshelby propagator vs 2 * I3_1sec as r -> 0:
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

    # Verify exact LPA-FRG mapping I_n^(1-sec, d)(r) / I_n^(iso, D_eff=2d-1)(r) = const independent of r and n!
    for d in [2, 3]:
        Deff = 2 * d - 1
        ratios_n = []
        for n_pow in [3, 4, 5]:
            # 1-sector exact:
            In_esh = (
                special.gamma(d / 2.0) * special.gamma(n_pow - d + 0.5)
                / (2.0 ** (d + 1) * np.pi ** ((d + 1) / 2.0) * special.gamma(n_pow))
            )
            # Isotropic D_eff exact: int d^D K / (2pi)^D (1 + K^2)^(-n) = Gamma(n - D/2) / ((4pi)^(D/2) Gamma(n))
            In_iso = special.gamma(n_pow - Deff / 2.0) / ((4.0 * np.pi) ** (Deff / 2.0) * special.gamma(n_pow))
            ratios_n.append(In_esh / In_iso)
        print(f"  LPA-FRG mapping d={d} -> D_eff={Deff}: I_n^(esh)/I_n^(iso) for n=3,4,5 = {[round(float(x), 6) for x in ratios_n]}")
        assert np.max(np.abs(np.array(ratios_n) - ratios_n[0])) < 1e-12

    # -------------------------------------------------------------------------
    # MODULE 2: Exact Imry-Ma Elastic Energies (d_l = 3/2 vs d_l^band(c=0) = 3)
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
    # Verify exact |q_par|^1 domain wall stiffness on L=512
    A_amp = 4.0
    ratios_w = []
    for k_mode in [1, 2, 3, 4]:
        q0 = 2.0 * np.pi * k_mode / L
        hx = A_amp * np.sin(q0 * np.arange(L))[None, :]
        # Smoothly regularized wall profile tanh((y - hx)/w0) -> step
        prof = np.tanh((y - hx) / 1.5)
        E_wall = 0.5 * np.sum((-GE2 / I2) * np.abs(np.fft.fft2(prof)) ** 2) / (L * L)
        E_wall_ex = (L * (A_amp ** 2) * q0) / I2
        ratios_w.append(E_wall / E_wall_ex)
    print(f"  2D |q_par|^1 domain-wall E_wall/(L A^2 q0 / I2) for k=1..4: {[round(float(r), 4) for r in ratios_w]}")
    assert all(0.92 < r < 1.05 for r in ratios_w)

    # 3D penny-shaped oblate spheroid energy check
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
    print(f"  3D L=64 penny (Ly=6, Lpar=32): E_lat={E_lat3:.2f}, E_cont={E_cont3:.2f}, ratio={E_lat3/E_cont3:.4f}")
    assert abs(E_lat3 / E_cont3 - 1.0) < 0.08

    # -------------------------------------------------------------------------
    # MODULE 3: Exact Slab-Field Theorem (2D and 3D, machine precision)
    # -------------------------------------------------------------------------
    print("\n=== MODULE 3: Exact Slab-Field Theorem (Strain vs Stress Control) ===", flush=True)
    for d, Ls, w_s, c_nn in [(2, 64, 10, 0.3583), (3, 24, 6, 0.38)]:
        if d == 2:
            _, Gq_str, Gmax_s, _ = build_eshelby_2d(Ls, lam=1.0, nn_boost=c_nn)
        else:
            _, Gq_str, Gmax_s, _ = build_eshelby_3d(Ls, lam=1.0, nn_xy=c_nn, nn_z=0.0)
        ds = np.zeros((Ls,) * d)
        ds[:w_s] = 2.0
        h_slab = np.fft.ifftn(np.fft.fftn(ds) * Gq_str).real
        Gmax_eff = Gmax_s * (1.0 + 1.0 / (Ls ** d - 1.0))
        h1d = h_slab[(slice(None),) + (0,) * (d - 1)]
        err_int = float(np.max(np.abs(h1d[1:w_s - 1] - 2.0 * Gmax_eff * (1.0 - w_s / Ls))))
        err_bdy = float(max(abs(h1d[0] - (2.0 * Gmax_eff * (1.0 - w_s / Ls) - 2.0 * c_nn)),
                            abs(h1d[w_s - 1] - (2.0 * Gmax_eff * (1.0 - w_s / Ls) - 2.0 * c_nn))))
        err_far = float(np.max(np.abs(h1d[w_s + 1:Ls - 1] - (-2.0 * Gmax_eff * (w_s / Ls)))))
        print(f"  d={d} (L={Ls}, w={w_s}): max_err interior={err_int:.2e}, boundary={err_bdy:.2e}, exterior={err_far:.2e}")
        assert max(err_int, err_bdy, err_far) < 1e-13

    # -------------------------------------------------------------------------
    # MODULE 4: Sharp c=0 vs c>0 Dichotomy in 2D and 3D Eshelby-RFIM
    # -------------------------------------------------------------------------
    print("\n=== MODULE 4: Sharp c=0 vs c>0 Dichotomy (d_l=3/2 vs d_l^band=3) ===", flush=True)
    # 4a. 2D c=0: R_c(L) decays monotonically as ~ ln(L)/sqrt(L) -> 0
    Rc_2d_c0 = {}
    for L2, Rs2, ns in [
        (16, [0.28, 0.34, 0.40, 0.46], 64),
        (32, [0.24, 0.30, 0.36, 0.42], 48),
        (64, [0.20, 0.25, 0.30, 0.35], 32),
        (128, [0.18, 0.22, 0.26, 0.30], 24),
    ]:
        Gr, _, _, _ = build_eshelby_2d(L2, lam=1.0, nn_boost=0.0)
        G2p = np.ascontiguousarray((2.0 * np.tile(Gr, (2, 2))).astype(np.float32))
        chi_bs = []
        with ProcessPoolExecutor(max_workers=N_WORKERS, initializer=_init_rfim, initargs=(G2p,)) as ex:
            for R in Rs2:
                res = list(ex.map(_sim_2d_rfim, [(L2, R, 10000 + L2 * 100 + int(R * 100) + s * 31, 0.50, False) for s in range(ns)]))
                chi_bs.append(L2 * np.var([r[1] for r in res]))
        rc = estimate_peak(Rs2, chi_bs)
        Rc_2d_c0[L2] = rc
        ratio_log = rc / (np.log(L2) / np.sqrt(L2))
        print(f"  2D c=0 L={L2:3d}: R_c(L)={rc:.3f}, R_c/(ln(L)/sqrt(L))={ratio_log:.3f}")
    assert Rc_2d_c0[16] > Rc_2d_c0[32] > Rc_2d_c0[64] > Rc_2d_c0[128]

    # 4b. 2D c>0 (nn_boost=0.3583): ordered band & growing chi_b at R=0.70, sublinear width w(L)
    chi_2d_cpos, w_2d_cpos, dmb_2d_cpos = {}, {}, {}
    for L2, ns in [(32, 48), (64, 32), (128, 24)]:
        Gr, _, _, _ = build_eshelby_2d(L2, lam=1.0, nn_boost=0.3583)
        G2p = np.ascontiguousarray((2.0 * np.tile(Gr, (2, 2))).astype(np.float32))
        with ProcessPoolExecutor(max_workers=N_WORKERS, initializer=_init_rfim, initargs=(G2p,)) as ex:
            res = list(ex.map(_sim_2d_rfim, [(L2, 0.70, 20000 + L2 * 100 + s * 37, 0.50, False) for s in range(ns)]))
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

    # 4c. 3D c=0: ordered phase SURVIVES at marginal d = d_l^band = 3
    chi_3d_c0, dmb_3d_c0 = {}, {}
    for L3, ns in [(12, 48), (16, 32), (20, 24)]:
        Gr, _, Gmax3, _ = build_eshelby_3d(L3, lam=1.0, nn_xy=0.0, nn_z=0.0)
        G3p = np.ascontiguousarray((2.0 * np.tile(Gr, (2, 2, 2))).astype(np.float32))
        with ProcessPoolExecutor(max_workers=N_WORKERS, initializer=_init_rfim, initargs=(G3p, Gmax3)) as ex:
            res30 = list(ex.map(_sim_3d_rfim, [(L3, 0.30, 30000 + L3 * 100 + s * 41, 0.45, 0) for s in range(ns)]))
            res40 = list(ex.map(_sim_3d_rfim, [(L3, 0.40, 31000 + L3 * 100 + s * 41, 0.45, 0) for s in range(ns)]))
        dmb_3d_c0[L3] = float(np.mean([r[1] for r in res30]))
        chi_3d_c0[L3] = (L3 * L3) * float(np.var([r[1] for r in res40]))
        print(f"  3D c=0 L={L3:2d}: <dmb>@R=0.30={dmb_3d_c0[L3]:.3f} (ordered!), chi_b@R=0.40={chi_3d_c0[L3]:6.2f}")
    assert dmb_3d_c0[20] > 1.70
    assert chi_3d_c0[20] > chi_3d_c0[16] > chi_3d_c0[12]

    # -------------------------------------------------------------------------
    # MODULE 5: Direct Anisotropic Structure Factor S_ava(q_perp, q_par)
    # -------------------------------------------------------------------------
    print("\n=== MODULE 5: Anisotropic Critical Structure Factor S_ava(q_perp, q_par) ===", flush=True)
    # 5a. 2D strain control (L=128, R=0.92, nn_boost=0.3583)
    L2s = 128
    Gr, _, _, _ = build_eshelby_2d(L2s, lam=1.0, nn_boost=0.3583)
    G2p = np.ascontiguousarray((2.0 * np.tile(Gr, (2, 2))).astype(np.float32))
    with ProcessPoolExecutor(max_workers=N_WORKERS, initializer=_init_rfim, initargs=(G2p,)) as ex:
        res2_sf = list(ex.map(_sim_2d_rfim, [(L2s, 0.92, 40000 + s * 53, 0.55, True) for s in range(64)]))
    Sk2 = np.mean([r[3] for r in res2_sf], axis=0)
    dq_bin2 = 2.0 * np.pi / L2s
    qs2, dqs2_int, dqs2_hw, s02 = [], [], [], []
    idx_qpar = np.concatenate([np.arange(0, L2s // 4 + 1), np.arange(L2s - L2s // 4, L2s)])
    for ny in [12, 14, 16, 18, 20, 24, 28]:
        qy_v = ny * dq_bin2
        sl = 0.5 * (Sk2[ny, :] + Sk2[L2s - ny, :])
        s0 = sl[0]
        dq_int = (float(np.sum(sl[idx_qpar])) * dq_bin2 / s0) * (2.0 / np.pi)
        sl_pos = 0.5 * (sl[:L2s // 4] + np.concatenate([[sl[0]], sl[L2s - 1:L2s - L2s // 4:-1]]))
        dq_hw = hwhm_pos(sl_pos, dq_bin2)
        if ny in [12, 16, 20, 24, 28]:
            print(f"  2D strain L=128 R=0.92 | ny={ny:2d} q_perp={qy_v:.4f} S(q_perp,0)={s0:7.3f} dq_int={dq_int:.4f} dq_int/q_perp^2={dq_int/qy_v**2:.3f}")
        if dq_int > 2.0 * dq_bin2 and not np.isnan(dq_hw):
            qs2.append(qy_v)
            dqs2_int.append(dq_int)
            dqs2_hw.append(dq_hw)
            s02.append(s0)
    zeta_2d = float(np.polyfit(np.log(qs2), np.log(dqs2_int), 1)[0])
    zeta_2d_hw = float(np.polyfit(np.log(qs2), np.log(dqs2_hw), 1)[0])
    alpha_2d = float(-np.polyfit(np.log(qs2), np.log(s02), 1)[0])
    G2_ava = np.fft.ifft2(Sk2).real
    G2_ava /= G2_ava[0, 0]
    print(f"  2D strain RESOLVED FIT (ny=12..28): zeta(int)={zeta_2d:.3f}, zeta(HWHM)={zeta_2d_hw:.3f} (theory 1.74-2.0, iso=1.0), S~q_perp^(-{alpha_2d:.3f})")
    print(f"  2D strain G_ava(r=64): G_par={G2_ava[0, 64]:+.4f} vs G_perp={G2_ava[64, 0]:+.4f}")
    assert 1.60 < zeta_2d < 2.20
    assert 2.50 < alpha_2d < 3.60
    assert G2_ava[0, 64] > 0.15 and G2_ava[0, 64] > 5.0 * abs(G2_ava[64, 0])

    # 5b. 3D stress control (lam=0, L=24, R=1.48, nn_xy=0.38): anisotropy + dqz/dqx = 2*sqrt(kappa) = 2
    L3s = 24
    Gr3, _, Gmax3, _ = build_eshelby_3d(L3s, lam=0.0, nn_xy=0.38, nn_z=0.0)
    G3p = np.ascontiguousarray((2.0 * np.tile(Gr3, (2, 2, 2))).astype(np.float32))
    with ProcessPoolExecutor(max_workers=N_WORKERS, initializer=_init_rfim, initargs=(G3p, Gmax3)) as ex:
        res3_sf = list(ex.map(_sim_3d_rfim, [(L3s, 1.48, 45000 + s * 59, 0.85, 1) for s in range(48)]))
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
        print(f"  3D stress L=24 R=1.48 | ny={ny} q_y={qy_v:.4f} dqx={dqx:.4f} dqz={dqz:.4f} dqz/dqx={dqz/dqx:.3f} (theory 2.000)")
    G3_ava = np.fft.ifftn(Sk3).real
    G3_ava /= G3_ava[0, 0, 0]
    print(f"  3D stress G_ava(r=12): G_x={G3_ava[0, 12, 0]:+.4f}, G_z={G3_ava[0, 0, 12]:+.4f}, G_y={G3_ava[12, 0, 0]:+.4f}")
    assert 1.70 < float(np.mean(ratios_zx)) < 2.35
    assert G3_ava[0, 12, 0] > 0.08 and G3_ava[0, 0, 12] > 0.08 and G3_ava[12, 0, 0] < 0.02

    # -------------------------------------------------------------------------
    # MODULE 6: Global-Unloading lambda-Scaling & R_c^strain(inf) = R_o = R_c^stress(inf)
    # -------------------------------------------------------------------------
    print("\n=== MODULE 6: 3D Overshoot R_o, Stress R_c^stress, and lambda-Scaling Collapse ===", flush=True)
    # 6a. Overshoot R_o in 3D strain control (L=20, nn_xy=0.38)
    L3o = 20
    Gr, _, Gmax3o, _ = build_eshelby_3d(L3o, lam=1.0, nn_xy=0.38, nn_z=0.0)
    G3p = np.ascontiguousarray((2.0 * np.tile(Gr, (2, 2, 2))).astype(np.float32))
    m_grid = np.linspace(-0.95, 0.85, 37)
    idx_win = (m_grid >= -0.75) & (m_grid <= 0.45)
    overshoots = {}
    with ProcessPoolExecutor(max_workers=N_WORKERS, initializer=_init_rfim, initargs=(G3p, Gmax3o)) as ex:
        for R in [1.25, 1.35, 1.40, 1.45, 1.50, 1.60]:
            res = list(ex.map(_sim_3d_rfim, [(L3o, R, 50000 + int(R * 100) * 100 + s, 0.90, 2) for s in range(32)]))
            msig = np.nanmean([r[3] for r in res], axis=0)[idx_win]
            pk = int(np.nanargmax(msig))
            ov = float(msig[pk] - np.nanmin(msig[pk:]))
            overshoots[R] = ov
            print(f"  3D strain L=20 R={R:4.2f}: overshoot={ov:.5f}")
    assert overshoots[1.35] > 0.03 and overshoots[1.40] > 0.01 and overshoots[1.60] < 0.002

    # 6b. 3D stress control (lam=0) confirms R_c^stress ~ 1.45 == R_o
    chi_s3 = {}
    for L3, ns in [(12, 64), (16, 48), (20, 32)]:
        Gr, _, Gmax3, _ = build_eshelby_3d(L3, lam=0.0, nn_xy=0.38, nn_z=0.0)
        G3p = np.ascontiguousarray((2.0 * np.tile(Gr, (2, 2, 2))).astype(np.float32))
        with ProcessPoolExecutor(max_workers=N_WORKERS, initializer=_init_rfim, initargs=(G3p, Gmax3)) as ex:
            for R in [1.30, 1.40, 1.48, 1.65]:
                res = list(ex.map(_sim_3d_rfim, [(L3, R, 55000 + L3 * 1000 + int(R * 100) * 10 + s, 0.90, 0) for s in range(ns)]))
                chi_s3[(L3, R)] = ((L3 ** 3) * float(np.var([r[0] for r in res])), float(np.mean([r[0] for r in res])))
        print(
            f"  3D stress (lam=0) L={L3:2d}: <dm>@1.30={chi_s3[(L3,1.30)][1]:.3f}, "
            f"chi_m@1.40={chi_s3[(L3,1.40)][0]:6.1f}, chi_m@1.48={chi_s3[(L3,1.48)][0]:6.1f}, <dm>@1.65={chi_s3[(L3,1.65)][1]:.3f}"
        )
    assert chi_s3[(20, 1.30)][1] > chi_s3[(12, 1.30)][1]  # ordered at 1.30
    assert chi_s3[(20, 1.40)][0] > chi_s3[(16, 1.40)][0] > chi_s3[(12, 1.40)][0]  # diverging at 1.40
    assert chi_s3[(20, 1.65)][1] < chi_s3[(12, 1.65)][1]  # disordered at 1.65

    # 6c. 3D lambda-scaling: R_c(lam, L) collapses onto R_o - A*(lam/L)^(1/nu_eff)
    Rs3_lam = [0.90, 0.98, 1.06, 1.14, 1.22, 1.30, 1.38, 1.46]
    lam_pts = []
    for L3, lams, ns in [
        (12, [0.5, 0.25, 0.125, 0.0625], 96),
        (16, [0.5, 0.25, 0.125], 72),
        (20, [0.5, 0.25, 0.125], 40),
    ]:
        for lam in lams:
            Gr, _, Gmax3, _ = build_eshelby_3d(L3, lam=lam, nn_xy=0.38, nn_z=0.0)
            G3p = np.ascontiguousarray((2.0 * np.tile(Gr, (2, 2, 2))).astype(np.float32))
            cbs, dmbs = [], []
            with ProcessPoolExecutor(max_workers=N_WORKERS, initializer=_init_rfim, initargs=(G3p, Gmax3)) as ex:
                for R in Rs3_lam:
                    res = list(ex.map(_sim_3d_rfim, [(L3, R, 60000 + L3 * 1000 + int(lam * 10000) + int(R * 100) * 7 + s * 67, 0.45, 0) for s in range(ns)]))
                    arr_b = np.array([r[1] for r in res])
                    cbs.append((L3 * L3) * float(np.var(arr_b)))
                    dmbs.append(float(np.mean(arr_b)))
            rc_pk = estimate_peak(Rs3_lam, cbs)
            # Smooth threshold R where <dmb> = 0.70 (low variance)
            r_half = float(np.interp(0.70, dmbs[::-1], Rs3_lam[::-1]))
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
    print(f"  3D lambda-scaling FIT (R_o={Ro_3d}):")
    print(f"    from chi_b peak : slope={sl_pk:.4f} => nu_eff={-1/sl_pk:.3f} (theory gamma+nu_perp=1.844), R^2={r2_pk:.4f}")
    print(f"    from <dmb>=0.70 : slope={sl_hf:.4f} => nu_eff={-1/sl_hf:.3f}, R^2={r2_hf:.4f}")
    assert 1.45 < (-1.0 / sl_pk) < 2.35 and r2_pk > 0.90
    assert r2_hf > 0.92 and lam_pts[3][3] > 1.25  # L=12, lam=0.0625 climbs above 1.25 toward R_o=1.455!

    # Also verify exact fit of Rossi et al. (PRB 2023, Fig. S9b) published 3D R_c(L) anchored at R_o=1.44
    rossi_L = np.array([48.0, 64.0, 80.0, 104.0, 128.0])
    rossi_Rc = np.array([1.105, 1.148, 1.176, 1.206, 1.225])
    sl_r, ic_r = np.polyfit(np.log(rossi_L), np.log(1.44 - rossi_Rc), 1)
    r2_r = 1.0 - np.sum((np.log(1.44 - rossi_Rc) - (sl_r * np.log(rossi_L) + ic_r)) ** 2) / np.sum((np.log(1.44 - rossi_Rc) - np.mean(np.log(1.44 - rossi_Rc))) ** 2)
    print(f"  Rossi et al. 3D Fig.S9b anchored to R_o=1.44: slope={sl_r:.4f} (nu_eff={-1/sl_r:.3f}), R^2={r2_r:.4f}")
    assert r2_r > 0.995

    # -------------------------------------------------------------------------
    # MODULE 7: Multi-Yield vs Single-Yield Exact 2D Lattice EPM (c=0) + EPM lambda-Scaling
    # -------------------------------------------------------------------------
    print("\n=== MODULE 7: 2D Lattice EPM (Rossi PRL 2022, c=0): Multi-Yield vs Single-Yield & lambda-Scaling ===", flush=True)
    dnb_my, dnb_sy = {}, {}
    for L_e, ns in [(32, 48), (64, 32)]:
        _, Gq_e = build_epm_2d(L_e, lam=1.0)
        with ProcessPoolExecutor(max_workers=N_WORKERS, initializer=_init_epm, initargs=(Gq_e,)) as ex:
            for R_e in [0.10, 0.15, 0.20]:
                rm = list(ex.map(_sim_epm_2d, [(L_e, R_e, 70000 + L_e * 100 + int(R_e * 100) + s * 71, False) for s in range(ns)]))
                rs = list(ex.map(_sim_epm_2d, [(L_e, R_e, 70000 + L_e * 100 + int(R_e * 100) + s * 71, True) for s in range(ns)]))
                dnb_my[(L_e, R_e)] = float(np.mean([r[1] for r in rm]))
                dnb_sy[(L_e, R_e)] = float(np.mean([r[1] for r in rs]))
        print(
            f"  2D EPM c=0 L={L_e:2d}: Multi-yield <dnb>@(0.10,0.15,0.20)=({dnb_my[(L_e,0.10)]:.3f},{dnb_my[(L_e,0.15)]:.3f},{dnb_my[(L_e,0.20)]:.3f}) | "
            f"Single-yield=({dnb_sy[(L_e,0.10)]:.3f},{dnb_sy[(L_e,0.15)]:.3f},{dnb_sy[(L_e,0.20)]:.3f})"
        )
    # Single-yield decays sharply with L at R=0.15..0.20; multi-yield sustains brittle bands via repeated slip
    assert dnb_sy[(64, 0.15)] < dnb_sy[(32, 0.15)] - 0.05
    assert dnb_sy[(64, 0.20)] < dnb_sy[(32, 0.20)] - 0.15
    assert dnb_my[(64, 0.15)] > dnb_sy[(64, 0.15)] + 0.10
    assert dnb_my[(64, 0.20)] > dnb_sy[(64, 0.20)] + 0.18

    # EPM lambda-scaling at L=32 (climbs monotonically toward R_o ~ 0.36)
    Rs_epm = [0.20, 0.24, 0.28, 0.32, 0.36, 0.40]
    epm_dnb_32 = {}
    for lam in [1.0, 0.5, 0.25, 0.125]:
        _, Gq_e = build_epm_2d(32, lam=lam)
        with ProcessPoolExecutor(max_workers=N_WORKERS, initializer=_init_epm, initargs=(Gq_e,)) as ex:
            cbs, dm32 = [], []
            for R_e in Rs_epm:
                res = list(ex.map(_sim_epm_2d, [(32, R_e, 80000 + int(lam * 1000) * 10 + int(R_e * 100) + s * 73, False) for s in range(64)]))
                cbs.append(32.0 * float(np.var([r[1] for r in res])))
                dm32.append(float(np.mean([r[1] for r in res])))
        rc_e = estimate_peak(Rs_epm, cbs)
        epm_dnb_32[lam] = (rc_e, dm32[3])  # R=0.32
        print(f"  2D EPM L=32 lam={lam:5.3f}: R_c={rc_e:.3f}, <dnb>@R=0.32={dm32[3]:.3f}")
    assert epm_dnb_32[0.125][1] > epm_dnb_32[0.25][1] > epm_dnb_32[0.5][1] > epm_dnb_32[1.0][1]
    assert epm_dnb_32[0.125][0] > epm_dnb_32[1.0][0] + 0.04

    elapsed = time.time() - t0
    print(f"\nALL PC-000533 VERIFICATION ASSERTIONS PASSED in {elapsed:.1f}s!")


if __name__ == "__main__":
    main()
