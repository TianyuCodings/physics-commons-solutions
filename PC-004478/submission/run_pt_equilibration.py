#!/usr/bin/env python3
"""
Production Benchmark Script 2 for PC-004478 (PC-4478):
Long-Time Multi-Run Hot-Start vs Cold-Start Parallel Tempering (iso-kSwap-PT)
and Single-Temperature SMC Arrest Controls on Canonical 3D SSV3D (N=72 and N=96).

Produces auditable raw outputs:
  data/pt_n72.json
  data/pt_n72_snaps.npz
  data/pt_n96.json
  data/pt_n96_snaps.npz

Convergence, stationarity & ergodicity diagnostics recorded for every temperature T_m:
  - Independent Hot-Start (T=0.50 melt) vs Deep-Cold-Start (pre-annealed to T_min) ensembles
  - Inter-run & macro-block conservative SEM and Hot-vs-Cold z-score |z_HC|
  - Explicit first-half vs second-half production stationarity check:
      drift = <e>_2nd - <e>_1st, run-to-run SEM_ir, macro-block SE_mb,
      conservative SE_eff = max(SEM_ir, SE_mb), and z_drift = drift / SE_eff
      (plus separate Hot-only and Cold-only production half-drifts)
  - Time-dependent specific heat plateau c_V(t) and c_V^fluct vs numerical d<e>/dT
  - Strict full round-trip counts (hot->cold->hot or cold->hot->cold) per walker
  - Return self-overlap Q_return across completed round trips
  - Time-lagged slot overlap Q_slot(dt) and walker-tracked overlap Q_walker(dt)
  - Local bond-orientational order Q_6 and compositional structure factor max S_cc(k)
  - SciPy L-BFGS inherent-structure energies <e_IS(T)>
  - Single-temperature standard 2-particle SMC arrest controls from equilibrated PT states

Uses Numba JIT when available with automatic pure-NumPy compatibility.
Cap workers <= 32, OMP_NUM_THREADS=1. Deterministic seeds throughout.
"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import argparse
import json
import math
import multiprocessing as mp
import platform
import time
import numpy as np
from scipy.optimize import minimize

try:
    import numba
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False
    def njit(*args, **kwargs):
        def dec(fn):
            return fn
        return dec

XC = 1.25
XC2 = XC * XC
C0 = -28.0 * XC**(-12)
C2 = 48.0 * XC**(-14)
C4 = -21.0 * XC**(-16)
EPS_NA = 0.2


def make_diameters(N, r_ratio=0.4492):
    smin = (1.0 + r_ratio) / 2.0
    smax = smin / r_ratio
    u = (np.arange(N) + 0.5) / N
    sig = 1.0 / np.sqrt(smin**(-2) - u * (smin**(-2) - smax**(-2)))
    return sig / np.mean(sig)


def make_inv_sij2(sig_sorted):
    sij = 0.5 * (sig_sorted[:, None] + sig_sorted[None, :]) * (
        1.0 - EPS_NA * np.abs(sig_sorted[:, None] - sig_sorted[None, :])
    )
    return 1.0 / (sij * sij)


def make_cv_balanced_ladder(T_max, T_min, M):
    """Construct a c_V-weighted temperature ladder with slightly denser spacing at low T."""
    ts = np.geomspace(T_max, T_min, 2000)
    w = np.sqrt(1.75 + 0.55 / (1.0 + (ts / 0.11)**2))
    dlnT = np.abs(np.diff(np.log(ts)))
    cdf = np.concatenate([[0.0], np.cumsum(0.5 * (w[:-1] + w[1:]) * dlnT)])
    cdf /= cdf[-1]
    targets = np.linspace(0.0, 1.0, M)
    ladder = np.interp(targets, cdf, ts)
    ladder[0] = T_max
    ladder[-1] = T_min
    return ladder


def build_isometric_chain(psi_sorted, dpsi, offset):
    N = len(psi_sorted)
    targets = np.arange(psi_sorted[0] + offset, psi_sorted[-1] + 1e-12, dpsi)
    idx = np.clip(np.searchsorted(psi_sorted, targets), 0, N - 1)
    prev = np.maximum(0, idx - 1)
    closer_prev = np.abs(psi_sorted[prev] - targets) < np.abs(psi_sorted[idx] - targets)
    return np.unique(np.where(closer_prev, prev, idx))


def total_energy_np(pos, sig, L):
    diff = pos[:, None, :] - pos[None, :, :]
    diff -= L * np.rint(diff / L)
    r2 = np.sum(diff * diff, axis=2)
    sij = 0.5 * (sig[:, None] + sig[None, :]) * (1.0 - EPS_NA * np.abs(sig[:, None] - sig[None, :]))
    x2 = r2 / (sij * sij)
    mask = np.triu(x2 < XC2, k=1)
    xm = x2[mask]
    inv2 = 1.0 / xm
    inv6 = inv2 * inv2 * inv2
    return float(np.sum(inv6 * inv6 + C0 + C2 * xm + C4 * xm * xm))


def forces_and_energy_all(pos, sig, L):
    invL = 1.0 / L
    diff = pos[None, :, :] - pos[:, None, :]
    diff -= L * np.rint(diff * invL)
    r2 = np.sum(diff * diff, axis=2)
    np.fill_diagonal(r2, 100.0)
    sij = 0.5 * (sig[:, None] + sig[None, :]) * (1.0 - EPS_NA * np.abs(sig[:, None] - sig[None, :]))
    s2 = sij * sij
    x2 = r2 / s2
    mask = x2 < XC2
    x2c = np.where(mask, x2, XC2)
    inv2 = 1.0 / x2c
    inv6 = inv2 * inv2 * inv2
    e = 0.5 * float(np.sum(np.where(mask, inv6 * inv6 + C0 + C2 * x2c + C4 * x2c * x2c, 0.0)))
    dv_r = np.where(mask, (2.0 / s2) * (-6.0 * inv6 * inv6 * inv2 + C2 + 2.0 * C4 * x2c), 0.0)
    f = np.einsum("ij,ijd->id", dv_r, diff)
    return e, f


def quench_is_lbfgs(pos, sig, L):
    N = pos.shape[0]
    def fun_grad(x_flat):
        e, f = forces_and_energy_all(x_flat.reshape(N, 3) % L, sig, L)
        return e, (-f).ravel()
    res = minimize(fun_grad, pos.ravel(), method="L-BFGS-B", jac=True,
                   options={"gtol": 1e-6, "ftol": 1e-12, "maxiter": 600})
    return float(res.fun) / N


def compute_Q6(pos, sig, L):
    N = pos.shape[0]
    invL = 1.0 / L
    diff = pos[None, :, :] - pos[:, None, :]
    diff -= L * np.rint(diff * invL)
    r2 = np.sum(diff * diff, axis=2)
    np.fill_diagonal(r2, 100.0)
    sij = 0.5 * (sig[:, None] + sig[None, :]) * (1.0 - EPS_NA * np.abs(sig[:, None] - sig[None, :]))
    nb_mask = r2 < (1.4 * sij)**2
    q6 = []
    for i in range(N):
        js = np.where(nb_mask[i])[0]
        if len(js) == 0:
            continue
        u = diff[i, js] / np.sqrt(r2[i, js])[:, None]
        c = u @ u.T
        c2 = c * c
        p6 = (231.0 * c2 * c2 * c2 - 315.0 * c2 * c2 + 105.0 * c2 - 5.0) * 0.0625
        q6.append(np.sqrt(max(0.0, float(np.mean(p6)))))
    return float(np.mean(q6))


def compute_Scc_max(pos, sig, L):
    N = len(sig)
    k1 = 2.0 * math.pi / L
    ks = np.array([(nx * k1, ny * k1, nz * k1)
                   for nx in range(-4, 5) for ny in range(-4, 5) for nz in range(-4, 5)
                   if 0 < nx * nx + ny * ny + nz * nz <= 20])
    ds = (sig - sig.mean()) / sig.std()
    kr = pos @ ks.T
    scc = ((ds[:, None] * np.cos(kr)).sum(axis=0)**2 + (ds[:, None] * np.sin(kr)).sum(axis=0)**2) / N
    return float(scc.max())


def self_overlap_com(pos0, pos1, L, a=0.22):
    invL = 1.0 / L
    d = pos1 - pos0
    d -= L * np.rint(d * invL)
    d -= np.mean(d, axis=0, keepdims=True)
    d -= L * np.rint(d * invL)
    return float(np.mean(np.sum(d * d, axis=1) < a * a))


def tau_int_sokal(x):
    x = np.asarray(x, dtype=np.float64)
    n = len(x)
    if n < 10:
        return 1.0
    xm = x - x.mean()
    var = float(np.dot(xm, xm) / n)
    if var <= 1e-30:
        return 1.0
    m = 1 << (2 * n - 1).bit_length()
    f = np.fft.rfft(xm, m)
    acf = np.fft.irfft(f * np.conj(f), m)[:n] / (np.arange(n, 0, -1) * var)
    tau = 0.5
    for t in range(1, n // 2):
        tau += acf[t]
        if t >= 6.0 * tau:
            break
    return max(0.5, float(tau))


# =============================================================================
# Core JIT-Compiled Kernels (IEEE-754 exact, fast splitmix64/xorshift64* PRNG)
# =============================================================================
@njit(cache=False)
def total_energy_nb(pos, rk, inv_sij2, L):
    N = pos.shape[0]; invL = 1.0 / L
    e = 0.0
    for i in range(N):
        xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]; ri = rk[i]
        for j in range(i + 1, N):
            dx = pos[j, 0] - xi; dx -= L * np.rint(dx * invL)
            dy = pos[j, 1] - yi; dy -= L * np.rint(dy * invL)
            dz = pos[j, 2] - zi; dz -= L * np.rint(dz * invL)
            x2 = (dx * dx + dy * dy + dz * dz) * inv_sij2[ri, rk[j]]
            if x2 < XC2:
                inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
                e += inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
    return e


@njit(cache=False)
def dE_trans_nb(pos, rk, inv_sij2, L, invL, i, ri, nx, ny, nz):
    N = pos.shape[0]
    ox = pos[i, 0]; oy = pos[i, 1]; oz = pos[i, 2]
    dE = 0.0
    for j in range(N):
        if j == i:
            continue
        xj = pos[j, 0]; yj = pos[j, 1]; zj = pos[j, 2]
        inv_s2 = inv_sij2[ri, rk[j]]
        dx0 = xj - ox; dx0 -= L * np.rint(dx0 * invL)
        dy0 = yj - oy; dy0 -= L * np.rint(dy0 * invL)
        dz0 = zj - oz; dz0 -= L * np.rint(dz0 * invL)
        x2_0 = (dx0 * dx0 + dy0 * dy0 + dz0 * dz0) * inv_s2
        if x2_0 < XC2:
            inv2 = 1.0 / x2_0; inv6 = inv2 * inv2 * inv2
            dE -= (inv6 * inv6 + C0 + C2 * x2_0 + C4 * x2_0 * x2_0)
        dx1 = xj - nx; dx1 -= L * np.rint(dx1 * invL)
        dy1 = yj - ny; dy1 -= L * np.rint(dy1 * invL)
        dz1 = zj - nz; dz1 -= L * np.rint(dz1 * invL)
        x2_1 = (dx1 * dx1 + dy1 * dy1 + dz1 * dz1) * inv_s2
        if x2_1 < XC2:
            inv2 = 1.0 / x2_1; inv6 = inv2 * inv2 * inv2
            dE += (inv6 * inv6 + C0 + C2 * x2_1 + C4 * x2_1 * x2_1)
    return dE


@njit(cache=False)
def dE_swap_nb(pos, rk, inv_sij2, L, invL, u, w, ru, rw):
    N = pos.shape[0]
    xu = pos[u, 0]; yu = pos[u, 1]; zu = pos[u, 2]
    xw = pos[w, 0]; yw = pos[w, 1]; zw = pos[w, 2]
    dE = 0.0
    for j in range(N):
        if j == u or j == w:
            continue
        rj = rk[j]
        xj = pos[j, 0]; yj = pos[j, 1]; zj = pos[j, 2]
        dxu = xj - xu; dxu -= L * np.rint(dxu * invL)
        dyu = yj - yu; dyu -= L * np.rint(dyu * invL)
        dzu = zj - zu; dzu -= L * np.rint(dzu * invL)
        r2u = dxu * dxu + dyu * dyu + dzu * dzu
        x2 = r2u * inv_sij2[rw, rj]
        if x2 < XC2:
            inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
            dE += inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
        x2 = r2u * inv_sij2[ru, rj]
        if x2 < XC2:
            inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
            dE -= inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
        dxw = xj - xw; dxw -= L * np.rint(dxw * invL)
        dyw = yj - yw; dyw -= L * np.rint(dyw * invL)
        dzw = zj - zw; dzw -= L * np.rint(dzw * invL)
        r2w = dxw * dxw + dyw * dyw + dzw * dzw
        x2 = r2w * inv_sij2[ru, rj]
        if x2 < XC2:
            inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
            dE += inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
        x2 = r2w * inv_sij2[rw, rj]
        if x2 < XC2:
            inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
            dE -= inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
    return dE


@njit(cache=False)
def run_pt_nb(pos, rk, s_arr, inv_sij2, ch_arr, ch_len, betas, deltas, L,
              n_eq_ex, n_prod_ex, sw_per_ex, n_ex_passes, n_blocks_req, n_snaps_req, seed):
    M, N, _ = pos.shape
    K_blk = ch_arr.shape[1]
    invL = 1.0 / L
    E_cur = np.empty(M)
    for m in range(M):
        E_cur[m] = total_energy_nb(pos[m], rk[m], inv_sij2, L)

    # SplitMix64 seeding -> xorshift64* state (fast, exact, deterministic)
    z = np.uint64(seed) + np.uint64(0x9e3779b97f4a7c15)
    z = (z ^ (z >> np.uint64(30))) * np.uint64(0xbf58476d1ce4e5b9)
    z = (z ^ (z >> np.uint64(27))) * np.uint64(0x94d049bb133111eb)
    st = z ^ (z >> np.uint64(31))
    if st == np.uint64(0):
        st = np.uint64(1)
    uN = np.uint64(N)
    uK = np.uint64(K_blk)
    MULT = np.uint64(2685821657736338717)
    INV2_53 = 1.0 / 9007199254740992.0

    walker_id = np.arange(M, dtype=np.int64)
    rt_state = np.zeros(M, dtype=np.int64)
    rt_count = np.zeros(M, dtype=np.int64)
    pair_acc = np.zeros(M - 1, dtype=np.int64)
    pair_att = np.zeros(M - 1, dtype=np.int64)

    blk_ex = max(1, n_prod_ex // max(1, n_blocks_req))
    n_blocks = n_prod_ex // blk_ex
    E_blk = np.zeros((n_blocks, M))
    E2_blk = np.zeros((n_blocks, M))

    snap_int = max(1, n_prod_ex // max(1, n_snaps_req - 1))
    snaps_pos = np.empty((n_snaps_req, M, N, 3))
    snaps_rk = np.empty((n_snaps_req, M, N), dtype=np.int64)
    snaps_wid = np.empty((n_snaps_req, M), dtype=np.int64)
    snaps_ex = np.empty(n_snaps_req, dtype=np.int64)
    snap_idx = 0

    last_cold_pos = np.zeros((M, N, 3))
    has_cold = np.zeros(M, dtype=np.int64)
    q_ret_buf = np.empty(8000)
    n_q_ret = 0

    total_ex = n_eq_ex + n_prod_ex
    for ex in range(total_ex):
        sw_base = ex * sw_per_ex
        for m in range(M):
            beta = betas[m]
            delta = deltas[m]
            ec = E_cur[m]
            for sw in range(sw_per_ex):
                if (sw_base + sw) % 4 == 0:
                    n_blks = max(1, N // 8)
                    for _ in range(n_blks):
                        st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                        r = st * MULT
                        k = np.int64(((r >> np.uint64(32)) * uK) >> np.uint64(32))
                        mc = ch_len[m, k]
                        if mc < 2:
                            continue
                        st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                        r = st * MULT
                        d = np.int64(1) if (r >> np.uint64(63)) == np.uint64(0) else np.int64(-1)
                        a = np.int64(((r & np.uint64(0xffffffff)) * np.uint64(mc)) >> np.uint64(32))
                        for _st in range(8):
                            an = a + d
                            if an < 0:
                                a = mc - 1; continue
                            if an >= mc:
                                a = 0; continue
                            r1 = ch_arr[m, k, a]; r2 = ch_arr[m, k, an]
                            u = s_arr[m, r1]; w = s_arr[m, r2]
                            xu = pos[m, u, 0]; yu = pos[m, u, 1]; zu = pos[m, u, 2]
                            xw = pos[m, w, 0]; yw = pos[m, w, 1]; zw = pos[m, w, 2]
                            dE = 0.0
                            for j in range(N):
                                if j == u or j == w:
                                    continue
                                rj = rk[m, j]
                                xj = pos[m, j, 0]; yj = pos[m, j, 1]; zj = pos[m, j, 2]
                                dxu = xj - xu; dxu -= L * np.rint(dxu * invL)
                                dyu = yj - yu; dyu -= L * np.rint(dyu * invL)
                                dzu = zj - zu; dzu -= L * np.rint(dzu * invL)
                                r2u = dxu * dxu + dyu * dyu + dzu * dzu
                                x2 = r2u * inv_sij2[r2, rj]
                                if x2 < XC2:
                                    inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
                                    dE += inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
                                x2 = r2u * inv_sij2[r1, rj]
                                if x2 < XC2:
                                    inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
                                    dE -= inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
                                dxw = xj - xw; dxw -= L * np.rint(dxw * invL)
                                dyw = yj - yw; dyw -= L * np.rint(dyw * invL)
                                dzw = zj - zw; dzw -= L * np.rint(dzw * invL)
                                r2w = dxw * dxw + dyw * dyw + dzw * dzw
                                x2 = r2w * inv_sij2[r1, rj]
                                if x2 < XC2:
                                    inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
                                    dE += inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
                                x2 = r2w * inv_sij2[r2, rj]
                                if x2 < XC2:
                                    inv2 = 1.0 / x2; inv6 = inv2 * inv2 * inv2
                                    dE -= inv6 * inv6 + C0 + C2 * x2 + C4 * x2 * x2
                            acc = (dE <= 0.0)
                            if not acc:
                                bd = beta * dE
                                if bd < 50.0:
                                    st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                                    u_r = np.float64((st * MULT) >> np.uint64(11)) * INV2_53
                                    acc = (u_r < math.exp(-bd))
                            if acc:
                                rk[m, u] = r2; rk[m, w] = r1
                                s_arr[m, r1] = w; s_arr[m, r2] = u
                                ec += dE
                            a = an
                else:
                    for _ in range(N):
                        st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                        r = st * MULT
                        i = np.int64(((r >> np.uint64(32)) * uN) >> np.uint64(32))
                        ri = rk[m, i]
                        ox = pos[m, i, 0]; oy = pos[m, i, 1]; oz = pos[m, i, 2]
                        st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                        rx = np.float64((st * MULT) >> np.uint64(11)) * INV2_53
                        st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                        ry = np.float64((st * MULT) >> np.uint64(11)) * INV2_53
                        st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                        rz = np.float64((st * MULT) >> np.uint64(11)) * INV2_53
                        nx = ox + (2.0 * rx - 1.0) * delta
                        if nx >= L: nx -= L
                        elif nx < 0.0: nx += L
                        ny = oy + (2.0 * ry - 1.0) * delta
                        if ny >= L: ny -= L
                        elif ny < 0.0: ny += L
                        nz = oz + (2.0 * rz - 1.0) * delta
                        if nz >= L: nz -= L
                        elif nz < 0.0: nz += L
                        dE = 0.0
                        for j in range(N):
                            if j == i:
                                continue
                            inv_s2 = inv_sij2[ri, rk[m, j]]
                            xj = pos[m, j, 0]; yj = pos[m, j, 1]; zj = pos[m, j, 2]
                            dx0 = xj - ox; dx0 -= L * np.rint(dx0 * invL)
                            dy0 = yj - oy; dy0 -= L * np.rint(dy0 * invL)
                            dz0 = zj - oz; dz0 -= L * np.rint(dz0 * invL)
                            x2_0 = (dx0 * dx0 + dy0 * dy0 + dz0 * dz0) * inv_s2
                            if x2_0 < XC2:
                                inv2 = 1.0 / x2_0; inv6 = inv2 * inv2 * inv2
                                dE -= (inv6 * inv6 + C0 + C2 * x2_0 + C4 * x2_0 * x2_0)
                            dx1 = xj - nx; dx1 -= L * np.rint(dx1 * invL)
                            dy1 = yj - ny; dy1 -= L * np.rint(dy1 * invL)
                            dz1 = zj - nz; dz1 -= L * np.rint(dz1 * invL)
                            x2_1 = (dx1 * dx1 + dy1 * dy1 + dz1 * dz1) * inv_s2
                            if x2_1 < XC2:
                                inv2 = 1.0 / x2_1; inv6 = inv2 * inv2 * inv2
                                dE += (inv6 * inv6 + C0 + C2 * x2_1 + C4 * x2_1 * x2_1)
                        acc = (dE <= 0.0)
                        if not acc:
                            bd = beta * dE
                            if bd < 50.0:
                                st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                                u_r = np.float64((st * MULT) >> np.uint64(11)) * INV2_53
                                acc = (u_r < math.exp(-bd))
                        if acc:
                            pos[m, i, 0] = nx; pos[m, i, 1] = ny; pos[m, i, 2] = nz
                            ec += dE
            E_cur[m] = ec

        if ex % 500 == 0:
            for m in range(M):
                E_cur[m] = total_energy_nb(pos[m], rk[m], inv_sij2, L)

        rec = (ex >= n_eq_ex)
        for p in range(n_ex_passes):
            par = (ex + p) % 2
            for m in range(par, M - 1, 2):
                if rec:
                    pair_att[m] += 1
                arg = (betas[m] - betas[m + 1]) * (E_cur[m] - E_cur[m + 1])
                acc_ex = (arg >= 0.0)
                if not acc_ex and arg > -50.0:
                    st ^= st >> np.uint64(12); st ^= st << np.uint64(25); st ^= st >> np.uint64(27)
                    u_r = np.float64((st * MULT) >> np.uint64(11)) * INV2_53
                    acc_ex = (u_r < math.exp(arg))
                if acc_ex:
                    for i in range(N):
                        for d in range(3):
                            tmp = pos[m, i, d]; pos[m, i, d] = pos[m + 1, i, d]; pos[m + 1, i, d] = tmp
                        tr = rk[m, i]; rk[m, i] = rk[m + 1, i]; rk[m + 1, i] = tr
                        ts = s_arr[m, i]; s_arr[m, i] = s_arr[m + 1, i]; s_arr[m + 1, i] = ts
                    te = E_cur[m]; E_cur[m] = E_cur[m + 1]; E_cur[m + 1] = te
                    tw = walker_id[m]; walker_id[m] = walker_id[m + 1]; walker_id[m + 1] = tw
                    if rec:
                        pair_acc[m] += 1

        if rec:
            pex = ex - n_eq_ex
            b = pex // blk_ex
            if b < n_blocks:
                for m in range(M):
                    E_blk[b, m] += E_cur[m]
                    E2_blk[b, m] += E_cur[m] * E_cur[m]

            wh = walker_id[0]; wc = walker_id[M - 1]
            if rt_state[wh] == 0:
                rt_state[wh] = 1
            elif rt_state[wh] == -1:
                rt_state[wh] = -2
            elif rt_state[wh] == 2:
                rt_count[wh] += 1
                rt_state[wh] = 1

            if rt_state[wc] == 0:
                rt_state[wc] = -1
                last_cold_pos[wc] = pos[M - 1]
                has_cold[wc] = 1
            elif rt_state[wc] == 1:
                rt_state[wc] = 2
                last_cold_pos[wc] = pos[M - 1]
                has_cold[wc] = 1
            elif rt_state[wc] == -2:
                rt_count[wc] += 1
                rt_state[wc] = -1
                if has_cold[wc] == 1 and n_q_ret < 8000:
                    mx = 0.0; my = 0.0; mz = 0.0
                    for i in range(N):
                        dx = pos[M - 1, i, 0] - last_cold_pos[wc, i, 0]; dx -= L * np.rint(dx * invL)
                        dy = pos[M - 1, i, 1] - last_cold_pos[wc, i, 1]; dy -= L * np.rint(dy * invL)
                        dz = pos[M - 1, i, 2] - last_cold_pos[wc, i, 2]; dz -= L * np.rint(dz * invL)
                        mx += dx; my += dy; mz += dz
                    mx /= N; my /= N; mz /= N
                    ov = 0
                    for i in range(N):
                        dx = pos[M - 1, i, 0] - last_cold_pos[wc, i, 0]; dx -= L * np.rint(dx * invL); dx -= mx; dx -= L * np.rint(dx * invL)
                        dy = pos[M - 1, i, 1] - last_cold_pos[wc, i, 1]; dy -= L * np.rint(dy * invL); dy -= my; dy -= L * np.rint(dy * invL)
                        dz = pos[M - 1, i, 2] - last_cold_pos[wc, i, 2]; dz -= L * np.rint(dz * invL); dz -= mz; dz -= L * np.rint(dz * invL)
                        if dx * dx + dy * dy + dz * dz < 0.22 * 0.22:
                            ov += 1
                    q_ret_buf[n_q_ret] = ov / N
                    n_q_ret += 1
                last_cold_pos[wc] = pos[M - 1]
                has_cold[wc] = 1

            if snap_idx < n_snaps_req and (pex % snap_int == 0 or pex == n_prod_ex - 1):
                snaps_pos[snap_idx] = pos
                snaps_rk[snap_idx] = rk
                snaps_wid[snap_idx] = walker_id
                snaps_ex[snap_idx] = pex
                snap_idx += 1

    E_blk /= blk_ex
    E2_blk /= blk_ex
    return (E_blk, E2_blk, pair_acc / np.maximum(pair_att, 1), rt_count,
            q_ret_buf[:n_q_ret], snaps_pos[:snap_idx], snaps_rk[:snap_idx],
            snaps_wid[:snap_idx], snaps_ex[:snap_idx])


@njit(cache=False)
def run_smc_single_nb(pos_init, rk_init, sig_sorted, inv_sij2, L, T, n_sweeps, seed):
    """Standard single-temperature 2-particle Swap MC (p_swap=0.20, |dsig|<=0.25) arrest control."""
    np.random.seed(seed)
    N = pos_init.shape[0]; invL = 1.0 / L; beta = 1.0 / T
    delta = 0.11 * (T / 0.10)**0.45
    if delta < 0.04: delta = 0.04
    if delta > 0.20: delta = 0.20
    pos = pos_init.copy(); rk = rk_init.copy()
    for sw in range(n_sweeps):
        if sw % 5 == 0:
            for _ in range(N):
                u = np.random.randint(0, N)
                w = np.random.randint(0, N - 1)
                if w >= u: w += 1
                ru = rk[u]; rw = rk[w]
                if abs(sig_sorted[ru] - sig_sorted[rw]) > 0.25:
                    continue
                dE = dE_swap_nb(pos, rk, inv_sij2, L, invL, u, w, ru, rw)
                if dE <= 0.0 or (beta * dE < 50.0 and np.random.random() < np.exp(-beta * dE)):
                    rk[u] = rw; rk[w] = ru
        else:
            for _ in range(N):
                i = np.random.randint(0, N); ri = rk[i]
                nx = (pos[i, 0] + (2.0 * np.random.random() - 1.0) * delta) % L
                ny = (pos[i, 1] + (2.0 * np.random.random() - 1.0) * delta) % L
                nz = (pos[i, 2] + (2.0 * np.random.random() - 1.0) * delta) % L
                dE = dE_trans_nb(pos, rk, inv_sij2, L, invL, i, ri, nx, ny, nz)
                if dE <= 0.0 or (beta * dE < 50.0 and np.random.random() < np.exp(-beta * dE)):
                    pos[i, 0] = nx; pos[i, 1] = ny; pos[i, 2] = nz
    return pos, rk


def _pt_worker(args):
    name, N, T_lad, n_eq_sw, n_prod_sw, sw_per_ex, cold_init, seed = args
    t0 = time.time()
    M = len(T_lad); L = N**(1.0 / 3.0)
    betas = 1.0 / T_lad
    deltas = np.clip(0.11 * (T_lad / 0.10)**0.45, 0.04, 0.22)
    rng = np.random.default_rng(seed)
    sig_sorted = make_diameters(N)
    inv_sij2 = make_inv_sij2(sig_sorted)
    psi_sorted = (2.05 / 0.45) * (sig_sorted**0.45 - sig_sorted[0]**0.45)

    K_blk = 256
    ch_list = [[build_isometric_chain(psi_sorted, (0.8 + 2.4 * rng.random()) * T_lad[m], rng.random() * 3.2 * T_lad[m])
                for _ in range(K_blk)] for m in range(M)]
    max_mc = max(len(c) for row in ch_list for c in row)
    ch_arr = np.zeros((M, K_blk, max_mc), dtype=np.int64)
    ch_len = np.zeros((M, K_blk), dtype=np.int64)
    for m in range(M):
        for k in range(K_blk):
            c = ch_list[m][k]; ch_len[m, k] = len(c); ch_arr[m, k, :len(c)] = c

    n_side = int(math.ceil(N**(1.0 / 3.0)))
    grid_all = np.mgrid[0:n_side, 0:n_side, 0:n_side].reshape(3, -1).T * (L / n_side)
    pos = np.empty((M, N, 3)); rk = np.empty((M, N), dtype=np.int64); s_arr = np.empty((M, N), dtype=np.int64)
    for m in range(M):
        pick = rng.choice(len(grid_all), size=N, replace=False)
        pos[m] = (grid_all[pick] + 0.05 * rng.standard_normal((N, 3))) % L
        perm = rng.permutation(N); s_arr[m] = perm; rk[m, perm] = np.arange(N)

    # Machine-precision kernel consistency check against pure-NumPy reference
    e_nb0 = float(total_energy_nb(pos[0], rk[0], inv_sij2, L))
    e_np0 = total_energy_np(pos[0], sig_sorted[rk[0]], L)
    assert abs(e_nb0 - e_np0) < 1e-10 * max(1.0, abs(e_np0)), f"Kernel energy mismatch: {e_nb0} vs {e_np0}"

    # High-T melt (1,200 sweeps at T=0.50)
    run_pt_nb(pos, rk, s_arr, inv_sij2, ch_arr, ch_len, np.full(M, 2.0), np.full(M, 0.20),
              L, 300, 1, 4, 0, 1, 2, seed + 10)
    if cold_init:
        # Deep independent cold initialization: anneal all replicas down to T_min before PT starts
        anneal_ex = 2000 if n_eq_sw >= 50000 else 50
        for ci, Tc in enumerate(np.geomspace(0.30, T_lad[-1], 20)):
            run_pt_nb(pos, rk, s_arr, inv_sij2, ch_arr, ch_len, np.full(M, 1.0 / Tc),
                      np.full(M, float(np.clip(0.11 * (Tc / 0.10)**0.45, 0.04, 0.22))),
                      L, anneal_ex, 1, 4, 0, 1, 2, seed + 100 + ci)

    n_blocks_req = 250
    n_snaps_req = 41  # every 2.5% of production!
    E_blk, E2_blk, pt_acc, rt_cnt, q_ret, sn_pos, sn_rk, sn_wid, sn_ex = run_pt_nb(
        pos, rk, s_arr, inv_sij2, ch_arr, ch_len, betas, deltas, L,
        n_eq_sw // sw_per_ex, n_prod_sw // sw_per_ex, sw_per_ex, 4,
        n_blocks_req, n_snaps_req, seed + 1000
    )

    # Post-run exact energy verification against pure-NumPy reference
    end_err = max(abs(float(total_energy_nb(pos[m], rk[m], inv_sij2, L)) -
                      total_energy_np(pos[m], sig_sorted[rk[m]], L)) for m in range(M))
    assert end_err < 1e-10, f"Post-run energy mismatch: {end_err}"

    # Compute time-lagged Q_slot(dt) and Q_walker(dt) averaged over snapshot origins!
    n_sn = len(sn_pos)
    half_lag = n_sn // 2
    q_slot_half = np.zeros(M); q_walk_half = np.zeros(M)
    cnt_half = 0
    for s0 in range(0, n_sn - half_lag, 2):
        s1 = s0 + half_lag
        w0 = sn_wid[s0]; w1 = sn_wid[s1]
        for m in range(M):
            q_slot_half[m] += self_overlap_com(sn_pos[s0, m], sn_pos[s1, m], L)
            m_e = int(np.where(w1 == w0[m])[0][0])
            q_walk_half[m] += self_overlap_com(sn_pos[s0, m], sn_pos[s1, m_e], L)
        cnt_half += 1
    q_slot_half /= max(1, cnt_half)
    q_walk_half /= max(1, cnt_half)

    # Full-span overlap (t=0 -> t=t_prod)
    q_slot_full = [self_overlap_com(sn_pos[0, m], sn_pos[-1, m], L) for m in range(M)]
    q_walk_full = []
    for m in range(M):
        m_e = int(np.where(sn_wid[-1] == sn_wid[0, m])[0][0])
        q_walk_full.append(self_overlap_com(sn_pos[0, m], sn_pos[-1, m_e], L))

    # Q_6, compositional S_cc^max(k), and L-BFGS inherent-structure energy across 5 well-spaced production snapshots
    eval_snaps = np.linspace(n_sn // 5, n_sn - 1, 5).astype(int)
    q6_mean = []
    scc_max_end = []
    eIS_mean = []
    for m in range(M):
        q6_vals = [compute_Q6(sn_pos[k, m], sig_sorted[sn_rk[k, m]], L) for k in eval_snaps]
        eis_vals = [quench_is_lbfgs(sn_pos[k, m], sig_sorted[sn_rk[k, m]], L) for k in eval_snaps]
        q6_mean.append(float(np.mean(q6_vals)))
        eIS_mean.append(float(np.mean(eis_vals)))
        scc_max_end.append(compute_Scc_max(sn_pos[-1, m], sig_sorted[sn_rk[-1, m]], L))

    # Time-dependent cumulative c_V(t) at 20%, 40%, 60%, 80%, 100% of production
    nb = len(E_blk)
    cV_prog = {}
    for frac in (0.2, 0.4, 0.6, 0.8, 1.0):
        k_end = max(2, int(round(nb * frac)))
        eb = E_blk[:k_end]; e2b = E2_blk[:k_end]
        cV_prog[f"{int(frac*100)}pct"] = ((e2b.mean(axis=0) - eb.mean(axis=0)**2) / (N * T_lad**2)).tolist()

    # Keep 2 well-spaced snapshots (mid & end) for raw .npz archival & verify.py verification
    save_pos = np.stack([sn_pos[n_sn // 2], sn_pos[-1]], axis=0)
    save_rk = np.stack([sn_rk[n_sn // 2], sn_rk[-1]], axis=0)

    dt = time.time() - t0
    print(f"  [{name:10s}] N={N}, M={M}, {n_eq_sw+n_prod_sw:,} sw done in {dt:.1f}s | "
          f"RT={int(rt_cnt.sum())} (min/w={int(rt_cnt.min())}) | "
          f"Q_walk_half(Tmin)={q_walk_half[-1]:.3f}, Q_walk_full(Tmin)={q_walk_full[-1]:.3f}, "
          f"<e(Tmin)>={E_blk[:, -1].mean()/N:.5f}", flush=True)
    return {
        "name": name, "cold_init": cold_init, "seed": seed, "wall_s": dt,
        "end_energy_check_err": float(end_err),
        "E_blk_per_N": (E_blk / N).tolist(),
        "E2_blk_per_N2": (E2_blk / (N * N)).tolist(),
        "e_mean": (E_blk.mean(axis=0) / N).tolist(),
        "e_first_half": (E_blk[:nb // 2].mean(axis=0) / N).tolist(),
        "e_second_half": (E_blk[nb // 2:].mean(axis=0) / N).tolist(),
        "cV": ((E2_blk.mean(axis=0) - E_blk.mean(axis=0)**2) / (N * T_lad**2)).tolist(),
        "cV_progression": cV_prog,
        "tau_blk": [tau_int_sokal(E_blk[:, m]) for m in range(M)],
        "pt_acc": pt_acc.tolist(),
        "rt_per_walker": rt_cnt.tolist(),
        "rt_total": int(rt_cnt.sum()),
        "rt_min_walker": int(rt_cnt.min()),
        "q_return": q_ret.tolist(),
        "q_slot_half": q_slot_half.tolist(),
        "q_walk_half": q_walk_half.tolist(),
        "q_slot_full": q_slot_full,
        "q_walk_full": q_walk_full,
        "Q6": q6_mean,
        "Scc_max_end": scc_max_end,
        "e_IS": eIS_mean,
    }, save_pos, save_rk


def _smc_worker(args):
    N, T, pos0, rk0, n_sweeps, seed = args
    L = N**(1.0 / 3.0)
    sig_sorted = make_diameters(N)
    inv_sij2 = make_inv_sij2(sig_sorted)
    pos1, rk1 = run_smc_single_nb(pos0, rk0, sig_sorted, inv_sij2, L, T, n_sweeps, seed)
    q = self_overlap_com(pos0, pos1, L, 0.22)
    e0 = total_energy_np(pos0, sig_sorted[rk0], L) / N
    e1 = total_energy_np(pos1, sig_sorted[rk1], L) / N
    return {"T": float(T), "n_sweeps": int(n_sweeps), "seed": int(seed), "Q_self": q, "e_start": e0, "e_end": e1}


def aggregate_pt_runs(N, T_lad, n_eq_sw, n_prod_sw, sw_per_ex, run_dicts, smc_res):
    M = len(T_lad)
    hot_runs = [r for r in run_dicts if not r["cold_init"]]
    cold_runs = [r for r in run_dicts if r["cold_init"]]
    all_e = np.array([r["e_mean"] for r in run_dicts])
    hot_e = np.array([r["e_mean"] for r in hot_runs])
    cold_e = np.array([r["e_mean"] for r in cold_runs])
    all_cV = np.array([r["cV"] for r in run_dicts])
    hot_cV = np.array([r["cV"] for r in hot_runs])
    cold_cV = np.array([r["cV"] for r in cold_runs])

    # Inter-run SEM + intra-run macro-block SEM floor
    e_hot_m = hot_e.mean(axis=0)
    e_cold_m = cold_e.mean(axis=0)
    sem_hot = hot_e.std(axis=0, ddof=1) / math.sqrt(len(hot_runs))
    sem_cold = cold_e.std(axis=0, ddof=1) / math.sqrt(len(cold_runs))

    def pooled_block_sem(rlist):
        mbs = []
        for r in rlist:
            eb = np.array(r["E_blk_per_N"])
            n_mb = min(10, len(eb))
            if n_mb < 2:
                continue
            mbs.append(eb[:(len(eb) // n_mb) * n_mb].reshape(n_mb, -1, M).mean(axis=1))
        if not mbs:
            return np.zeros(M)
        mbs = np.concatenate(mbs, axis=0)
        return mbs.std(axis=0, ddof=1) / math.sqrt(len(mbs))

    sem_hot_eff = np.maximum(sem_hot, pooled_block_sem(hot_runs))
    sem_cold_eff = np.maximum(sem_cold, pooled_block_sem(cold_runs))
    z_HC = (e_hot_m - e_cold_m) / np.maximum(1e-12, np.sqrt(sem_hot_eff**2 + sem_cold_eff**2))

    e_all_m = all_e.mean(axis=0)
    e_all_sem = np.maximum(all_e.std(axis=0, ddof=1) / math.sqrt(len(run_dicts)), pooled_block_sem(run_dicts))
    cV_all_m = all_cV.mean(axis=0)
    cV_dEdT = np.gradient(e_all_m, T_lad)

    # First-half vs second-half production stationarity diagnostics
    drifts_all = np.array([np.array(r["e_second_half"]) - np.array(r["e_first_half"]) for r in run_dicts])
    drifts_hot = np.array([np.array(r["e_second_half"]) - np.array(r["e_first_half"]) for r in hot_runs])
    drifts_cold = np.array([np.array(r["e_second_half"]) - np.array(r["e_first_half"]) for r in cold_runs])
    drift_12 = drifts_all.mean(axis=0)
    drift_hot = drifts_hot.mean(axis=0)
    drift_cold = drifts_cold.mean(axis=0)
    drift_sem_ir = drifts_all.std(axis=0, ddof=1) / math.sqrt(len(run_dicts))

    # Macro-block SE for 2nd - 1st half (5 macro-blocks per half per run)
    mb1_list, mb2_list = [], []
    for r in run_dicts:
        eb = np.array(r["E_blk_per_N"])
        nh = len(eb) // 2
        k_mb = min(5, nh)
        if k_mb >= 2:
            mb1_list.append(eb[:(nh // k_mb) * k_mb].reshape(k_mb, -1, M).mean(axis=1))
            mb2_list.append(eb[nh:nh + (nh // k_mb) * k_mb].reshape(k_mb, -1, M).mean(axis=1))
    if mb1_list:
        mb1 = np.concatenate(mb1_list, axis=0)
        mb2 = np.concatenate(mb2_list, axis=0)
        drift_sem_mb = np.sqrt(mb1.var(axis=0, ddof=1) / len(mb1) + mb2.var(axis=0, ddof=1) / len(mb2))
    else:
        drift_sem_mb = np.zeros(M)

    drift_sem_eff = np.maximum(drift_sem_ir, drift_sem_mb)
    z_drift_ir = drift_12 / np.maximum(1e-12, drift_sem_ir)
    z_drift_eff = drift_12 / np.maximum(1e-12, drift_sem_eff)

    q_slot_half = np.mean([r["q_slot_half"] for r in run_dicts], axis=0)
    q_walk_half = np.mean([r["q_walk_half"] for r in run_dicts], axis=0)
    q_slot_full = np.mean([r["q_slot_full"] for r in run_dicts], axis=0)
    q_walk_full = np.mean([r["q_walk_full"] for r in run_dicts], axis=0)
    q6_m = np.mean([r["Q6"] for r in run_dicts], axis=0)
    scc_max = np.max([r["Scc_max_end"] for r in run_dicts], axis=0)
    eIS_m = np.mean([r["e_IS"] for r in run_dicts], axis=0)
    eIS_sem = np.std([r["e_IS"] for r in run_dicts], axis=0, ddof=1) / math.sqrt(len(run_dicts))
    pt_acc_m = np.mean([r["pt_acc"] for r in run_dicts], axis=0)
    all_q_ret = [x for r in run_dicts for x in r["q_return"]]

    # Group SMC controls by T
    smc_by_T = {}
    for s in smc_res:
        k = f"{s['T']:.4f}"
        smc_by_T.setdefault(k, []).append(s)
    smc_summary = {
        k: {
            "T": float(k), "n_runs": len(v), "n_sweeps": v[0]["n_sweeps"],
            "Q_self_mean": float(np.mean([x["Q_self"] for x in v])),
            "Q_self_sem": float(np.std([x["Q_self"] for x in v], ddof=1) / math.sqrt(len(v))) if len(v) > 1 else 0.0,
            "runs": v,
        }
        for k, v in smc_by_T.items()
    }

    # Strict convergence criteria INCLUDING explicit 1st-vs-2nd-half stationarity (|z_drift_eff| <= 2.5):
    # (1) |z_HC| <= 2.5, (2) |z_drift_eff| <= 2.5, (3) Q_slot_half < 0.20,
    # (4) Q_walk_full < 0.25, (5) Q6 < 0.40
    strict_mask = [bool(abs(z_HC[m]) <= 2.5 and abs(z_drift_eff[m]) <= 2.5
                        and q_slot_half[m] < 0.20 and q_walk_full[m] < 0.25 and q6_m[m] < 0.40)
                   for m in range(M)]
    T_strict_eq = None
    for m in range(M):
        if all(strict_mask[:m + 1]):
            T_strict_eq = float(T_lad[m])

    # Primary strict criterion additionally requiring half-lag walker decorrelation Q_walk_half < 0.20:
    strict_half_mask = [bool(abs(z_HC[m]) <= 2.5 and abs(z_drift_eff[m]) <= 2.5
                             and q_slot_half[m] < 0.20 and q_walk_half[m] < 0.20
                             and q_walk_full[m] < 0.25 and q6_m[m] < 0.40)
                        for m in range(M)]
    T_strict_half_eq = None
    for m in range(M):
        if all(strict_half_mask[:m + 1]):
            T_strict_half_eq = float(T_lad[m])

    # Also evaluate stricter 2.0-sigma stationarity bound |z_drift_eff| <= 2.0
    strict_half_20_mask = [bool(strict_half_mask[m] and abs(z_drift_eff[m]) <= 2.0) for m in range(M)]
    T_strict_half_20 = None
    for m in range(M):
        if all(strict_half_20_mask[:m + 1]):
            T_strict_half_20 = float(T_lad[m])

    return {
        "N": int(N), "L": float(N**(1.0 / 3.0)), "M": int(M),
        "T_ladder": [float(x) for x in T_lad],
        "n_eq_sweeps": int(n_eq_sw), "n_prod_sweeps": int(n_prod_sw), "sw_per_ex": int(sw_per_ex),
        "n_hot_runs": int(len(hot_runs)), "n_cold_runs": int(len(cold_runs)),
        "T_strict_converged": T_strict_eq,
        "T_strict_half_converged": T_strict_half_eq,
        "T_strict_half_stat20": T_strict_half_20,
        "strict_converged_mask": strict_mask,
        "strict_half_converged_mask": strict_half_mask,
        "strict_half_stat20_mask": strict_half_20_mask,
        "summary": {
            "e_mean": e_all_m.tolist(), "e_sem": e_all_sem.tolist(),
            "e_hot": e_hot_m.tolist(), "sem_hot": sem_hot_eff.tolist(),
            "e_cold": e_cold_m.tolist(), "sem_cold": sem_cold_eff.tolist(),
            "z_HC": z_HC.tolist(),
            "drift_2nd_minus_1st": drift_12.tolist(),
            "drift_hot": drift_hot.tolist(),
            "drift_cold": drift_cold.tolist(),
            "drift_sem_ir": drift_sem_ir.tolist(),
            "drift_sem_mb": drift_sem_mb.tolist(),
            "drift_sem_eff": drift_sem_eff.tolist(),
            "z_drift_ir": z_drift_ir.tolist(),
            "z_drift_eff": z_drift_eff.tolist(),
            "cV_mean": cV_all_m.tolist(),
            "cV_hot": hot_cV.mean(axis=0).tolist(),
            "cV_cold": cold_cV.mean(axis=0).tolist(),
            "cV_dEdT": cV_dEdT.tolist(),
            "pt_acc_mean": pt_acc_m.tolist(),
            "rt_totals": [r["rt_total"] for r in run_dicts],
            "rt_total_sum": int(sum(r["rt_total"] for r in run_dicts)),
            "rt_min_per_run": [r["rt_min_walker"] for r in run_dicts],
            "q_return_count": len(all_q_ret),
            "q_return_mean": float(np.mean(all_q_ret)) if all_q_ret else None,
            "q_return_max": float(np.max(all_q_ret)) if all_q_ret else None,
            "q_slot_half": q_slot_half.tolist(),
            "q_walk_half": q_walk_half.tolist(),
            "q_slot_full": q_slot_full.tolist(),
            "q_walk_full": q_walk_full.tolist(),
            "Q6": q6_m.tolist(),
            "Scc_max_end": scc_max.tolist(),
            "e_IS": eIS_m.tolist(), "e_IS_sem": eIS_sem.tolist(),
        },
        "smc_arrest_controls": smc_summary,
        "runs": run_dicts,
    }


def print_table(agg):
    s = agg["summary"]
    T_lad = agg["T_ladder"]
    print(f"\n=== SUMMARY N={agg['N']} (M={agg['M']}, {agg['n_hot_runs']} Hot + {agg['n_cold_runs']} Cold, "
          f"{agg['n_eq_sweeps']:,} eq + {agg['n_prod_sweeps']:,} prod sw/rep) ===")
    print(f"  Total strict full RT across runs: {s['rt_totals']} (sum={s['rt_total_sum']}), "
          f"Q_return={s['q_return_mean']} (n={s['q_return_count']}), "
          f"PT acc in [{min(s['pt_acc_mean']):.3f}, {max(s['pt_acc_mean']):.3f}]")
    print(f"  Strict T_eq (half-lag + stationarity <=2.5) = {agg['T_strict_half_converged']} | "
          f"(<=2.0) = {agg['T_strict_half_stat20']} | (full-lag) = {agg['T_strict_converged']}")
    print(f"  {'T':>7} {'<e>_Hot':>8} {'<e>_Cold':>8} {'z_HC':>6} {'drift':>8} {'SE_ir':>7} {'z_dr':>6} "
          f"{'cV_H':>5} {'cV_C':>5} {'dE/dT':>5} {'Qsl_h':>5} {'Qwk_h':>5} {'Qwk_f':>5} {'Q6':>5} {'<e_IS>':>8}")
    for m, T in enumerate(T_lad):
        print(f"  {T:7.4f} {s['e_hot'][m]:8.5f} {s['e_cold'][m]:8.5f} {s['z_HC'][m]:+6.2f} "
              f"{s['drift_2nd_minus_1st'][m]:+8.5f} {s['drift_sem_ir'][m]:7.5f} {s['z_drift_eff'][m]:+6.2f} "
              f"{s['cV_hot'][m]:5.2f} {s['cV_cold'][m]:5.2f} {s['cV_dEdT'][m]:5.2f} "
              f"{s['q_slot_half'][m]:5.3f} {s['q_walk_half'][m]:5.3f} {s['q_walk_full'][m]:5.3f} "
              f"{s['Q6'][m]:5.3f} {s['e_IS'][m]:8.5f}")
    for k, v in agg["smc_arrest_controls"].items():
        print(f"  Single-T SMC control T={k} ({v['n_sweeps']:,} sw, n={v['n_runs']}): "
              f"Q_self = {v['Q_self_mean']:.3f} +/- {v['Q_self_sem']:.3f}")


def _json_default(obj):
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    raise TypeError(f"Not JSON serializable: {type(obj)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--outdir", type=str,
                    default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"))
    ap.add_argument("--only", choices=["all", "n72", "n96"], default="all")
    ap.add_argument("--smoke", action="store_true", help="Fast smoke test of full pipeline & JSON/NPZ output")
    args = ap.parse_args()
    n_workers = min(32, max(1, args.workers), os.cpu_count() or 1)
    os.makedirs(args.outdir, exist_ok=True)
    t_all = time.time()
    print(f"PC-004478 Long-Time PT Equilibration (backend={'numba ' + numba.__version__ if HAS_NUMBA else 'pure-numpy'}, workers={n_workers})")

    T72 = make_cv_balanced_ladder(0.1800, 0.0380, 17)
    T96 = make_cv_balanced_ladder(0.1800, 0.0380, 19)

    if args.smoke:
        eq72, pr72, eq96, pr96, smc_sw = 200, 400, 200, 400, 200
    else:
        eq72, pr72, eq96, pr96, smc_sw = 1500000, 1500000, 400000, 800000, 150000

    tasks_72 = [
        ("N72-Hot-1",  72, T72, eq72, pr72, 4, False, 1101),
        ("N72-Cold-1", 72, T72, eq72, pr72, 4, True,  1201),
        ("N72-Hot-2",  72, T72, eq72, pr72, 4, False, 1102),
        ("N72-Cold-2", 72, T72, eq72, pr72, 4, True,  1202),
        ("N72-Hot-3",  72, T72, eq72, pr72, 4, False, 1103),
        ("N72-Cold-3", 72, T72, eq72, pr72, 4, True,  1203),
    ]
    tasks_96 = [
        ("N96-Hot-1",  96, T96, eq96, pr96, 4, False, 2101),
        ("N96-Cold-1", 96, T96, eq96, pr96, 4, True,  2201),
        ("N96-Hot-2",  96, T96, eq96, pr96, 4, False, 2102),
        ("N96-Cold-2", 96, T96, eq96, pr96, 4, True,  2202),
    ]

    all_tasks = []
    if args.only in ("all", "n72"):
        all_tasks.extend(tasks_72)
    if args.only in ("all", "n96"):
        all_tasks.extend(tasks_96)

    with mp.Pool(processes=min(n_workers, max(1, len(all_tasks)))) as pool:
        raw_pt = pool.map(_pt_worker, all_tasks)

        idx = 0
        if args.only in ("all", "n72"):
            res72 = raw_pt[idx:idx + len(tasks_72)]
            idx += len(tasks_72)
            dicts72 = [x[0] for x in res72]
            snaps72_pos = np.array([x[1] for x in res72])  # (6, 2, M, N, 3)
            snaps72_rk = np.array([x[2] for x in res72])   # (6, 2, M, N)

            smc_idx_72 = [len(T72) - 1, len(T72) - 2, len(T72) - 4, len(T72) - 6]
            smc_tasks_72 = []
            for mi in smc_idx_72:
                for ri in range(4):
                    smc_tasks_72.append((72, float(T72[mi]), snaps72_pos[ri, 1, mi], snaps72_rk[ri, 1, mi],
                                         smc_sw, 70000 + 100 * mi + ri))
            smc72 = pool.map(_smc_worker, smc_tasks_72)
            agg72 = aggregate_pt_runs(72, T72, eq72, pr72, 4, dicts72, smc72)
            agg72["metadata"] = {
                "script": "run_pt_equilibration.py",
                "backend": f"numba {numba.__version__}" if HAS_NUMBA else "pure-numpy",
                "python": platform.python_version(), "numpy": np.__version__,
                "wall_s": time.time() - t_all,
            }
            print_table(agg72)
            with open(os.path.join(args.outdir, "pt_n72.json"), "w") as f:
                json.dump(agg72, f, indent=2, default=_json_default)
            np.savez_compressed(os.path.join(args.outdir, "pt_n72_snaps.npz"),
                                T_ladder=T72, sig_sorted=make_diameters(72),
                                pos=snaps72_pos, rk=snaps72_rk)
            print(f"  Saved pt_n72.json and pt_n72_snaps.npz!")

        if args.only in ("all", "n96"):
            res96 = raw_pt[idx:idx + len(tasks_96)]
            dicts96 = [x[0] for x in res96]
            snaps96_pos = np.array([x[1] for x in res96])  # (4, 2, M, N, 3)
            snaps96_rk = np.array([x[2] for x in res96])   # (4, 2, M, N)

            smc_idx_96 = [len(T96) - 1, len(T96) - 3, len(T96) - 6]
            smc_tasks_96 = []
            for mi in smc_idx_96:
                for ri in range(4):
                    smc_tasks_96.append((96, float(T96[mi]), snaps96_pos[ri, 1, mi], snaps96_rk[ri, 1, mi],
                                         smc_sw, 80000 + 100 * mi + ri))
            smc96 = pool.map(_smc_worker, smc_tasks_96)
            agg96 = aggregate_pt_runs(96, T96, eq96, pr96, 4, dicts96, smc96)
            agg96["metadata"] = {
                "script": "run_pt_equilibration.py",
                "backend": f"numba {numba.__version__}" if HAS_NUMBA else "pure-numpy",
                "python": platform.python_version(), "numpy": np.__version__,
                "wall_s": time.time() - t_all,
            }
            print_table(agg96)
            with open(os.path.join(args.outdir, "pt_n96.json"), "w") as f:
                json.dump(agg96, f, indent=2, default=_json_default)
            np.savez_compressed(os.path.join(args.outdir, "pt_n96_snaps.npz"),
                                T_ladder=T96, sig_sorted=make_diameters(96),
                                pos=snaps96_pos, rk=snaps96_rk)
            print(f"  Saved pt_n96.json and pt_n96_snaps.npz!")

    print(f"\nALL PT PRODUCTION RUNS COMPLETE IN {time.time() - t_all:.1f}s!")


if __name__ == "__main__":
    main()
