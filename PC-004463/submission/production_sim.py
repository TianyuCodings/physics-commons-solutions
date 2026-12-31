#!/usr/bin/env python3
"""
Production simulation engine for Physics Commons problem PC-004463:
  "Logarithmic finite-size scaling exponent for jammed interparticle gap distributions in two dimensions"

Generates exact machine-precision, strictly isostatic (N_c = 2*N_s - 1, p = 0+,
max|h_contact| < 1e-13, all f_e > 0, force-balance error < 1e-9, all non-contact h > 0)
2D frictionless disk packings via the over-compressed (phi_0 = 1.02) harmonic FIRE 2.0
quench-and-decompress protocol of Charbonneau et al. (PRE 104, 014102, 2021) followed
by an exact sparse (2*N_s - 1) x (2*N_s - 1) Newton-Raphson jump to phi = phi_J.

Outputs per-configuration compressed .npz archives containing:
  - exact RNG seeds and convergence flags for every attempted configuration,
  - per-configuration structural metadata (N_s, n_buck, phi_J, max|h_c|, force-balance err, min f),
  - per-configuration 10 smallest stable-stable gaps h_(1)..h_(10) and 5 smallest bulk/buckler gaps,
  - per-configuration 0.025-dex gap histograms (hist_ss; plus hist_bulk & hist_buck for primary),
  - per-configuration 0.05-dex contact-force histograms (hist_fe & hist_fl for primary),
  - per-configuration exact contact-opening floppy-mode IPR and median displacement diagnostics
    from J w^(e) = e_e (for primary).

Dependencies:
  - Core simulation (backend="numpy"): Python 3 stdlib + numpy + scipy ONLY.
  - Accelerated production (backend="numba", default for N >= 128): optional numba.
"""

import argparse
import hashlib
import json
import math
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _env in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env, "1")

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

try:
    from numba import njit
    HAS_NUMBA = True
except ImportError:
    HAS_NUMBA = False

# ==============================================================================
# UNIFIED HISTOGRAM GRIDS & DETERMINISTIC CAMPAIGN SPECIFICATION
# ==============================================================================
# Gap log10(h) grid: 360 interior bins of width 0.025 dex on [-9.0, 0.0]
# plus bin 0 for underflow (0 < h < 10^-9) => 361 bins total.
# cumsum(hist)[:, k] gives the EXACT cumulative count with log10(h) <= GAP_LH_EDGES[k].
GAP_LH_EDGES = np.round(np.linspace(-9.0, 0.0, 361), 6)
N_GAP_BINS = len(GAP_LH_EDGES)  # 361

# Force log10(f/<f>) grid: 160 interior bins of width 0.05 dex on [-7.0, 1.0]
# plus bin 0 (underflow < 10^-7) and bin 161 (overflow >= 10^1) => 162 bins total.
FORCE_LF_EDGES = np.round(np.linspace(-7.0, 1.0, 161), 6)
N_FORCE_BINS = len(FORCE_LF_EDGES) + 1  # 162

MAX_IPR_MODES = 32

# Deterministic campaign specification:
# (ensemble, N) -> (n_tot, seed_base, default_backend, record_micro)
# N <= 64 defaults to pure-NumPy so verify.py (which uses NO numba) reproduces
# saved N=32 and N=64 configurations to machine precision from the exact same seeds.
CAMPAIGN_SPEC = {
    # Primary 20% log-normal polydisperse ensemble (7 system sizes)
    ("lognormal20", 32):   (4000,  1000000, "numpy", True),
    ("lognormal20", 64):   (4000,  2000000, "numpy", True),
    ("lognormal20", 128):  (2500,  3000000, "numba", True),
    ("lognormal20", 256):  (1600,  4000000, "numba", True),
    ("lognormal20", 512):  (800,   5000000, "numba", True),
    ("lognormal20", 1024): (360,   6000000, "numba", True),
    ("lognormal20", 2048): (128,   7000000, "numba", True),
    # Control 1: 10% log-normal polydispersity
    ("lognormal10", 64):   (1000, 11000000, "numpy", False),
    ("lognormal10", 128):  (600,  12000000, "numba", False),
    ("lognormal10", 256):  (400,  13000000, "numba", False),
    ("lognormal10", 512):  (200,  14000000, "numba", False),
    # Control 2: 30% log-normal polydispersity
    ("lognormal30", 64):   (1000, 21000000, "numpy", False),
    ("lognormal30", 128):  (600,  22000000, "numba", False),
    ("lognormal30", 256):  (400,  23000000, "numba", False),
    ("lognormal30", 512):  (200,  24000000, "numba", False),
    # Control 3: 50:50 bidisperse 1.4:1 diameter ratio
    ("bidisperse14", 64):  (1000, 31000000, "numpy", False),
    ("bidisperse14", 128): (600,  32000000, "numba", False),
    ("bidisperse14", 256): (400,  33000000, "numba", False),
    ("bidisperse14", 512): (200,  34000000, "numba", False),
}


def dataset_filename(ensemble: str, N: int) -> str:
    prefix = "primary" if ensemble == "lognormal20" else "ctrl"
    return f"{prefix}_{ensemble}_N{N:04d}.npz"


# ==============================================================================
# PARTICLE RADII GENERATION
# ==============================================================================
def draw_initial_state(ensemble: str, N: int, seed: int):
    rng = np.random.default_rng(int(seed))
    if ensemble == "lognormal20":
        sig = math.sqrt(math.log(1.0 + 0.20 * 0.20))
        rad = np.exp(rng.normal(0.0, sig, size=N))
    elif ensemble == "lognormal10":
        sig = math.sqrt(math.log(1.0 + 0.10 * 0.10))
        rad = np.exp(rng.normal(0.0, sig, size=N))
    elif ensemble == "lognormal30":
        sig = math.sqrt(math.log(1.0 + 0.30 * 0.30))
        rad = np.exp(rng.normal(0.0, sig, size=N))
    elif ensemble == "bidisperse14":
        assert N % 2 == 0, "bidisperse14 requires even N"
        rad = np.empty(N, dtype=np.float64)
        rad[: N // 2] = 1.0
        rad[N // 2 :] = 1.4
    else:
        raise ValueError(f"Unknown ensemble: {ensemble}")
    rad /= np.mean(rad)
    L = math.sqrt(float(np.sum(math.pi * rad * rad)) / 1.02)
    x = rng.uniform(0.0, L, size=N)
    y = rng.uniform(0.0, L, size=N)
    return x, y, rad, L


# ==============================================================================
# PURE-NUMPY FORCE & FIRE 2.0 BACKEND (ZERO NUMBA DEPENDENCY)
# ==============================================================================
def _forces_numpy(x, y, rad, L):
    dx = x[None, :] - x[:, None]
    dx -= L * np.round(dx / L)
    dy = y[None, :] - y[:, None]
    dy -= L * np.round(dy / L)
    sij = rad[:, None] + rad[None, :]
    r2 = dx * dx + dy * dy
    np.fill_diagonal(r2, 1e30)
    mask = r2 < (sij * sij)
    if not np.any(mask):
        return np.zeros_like(x), np.zeros_like(y), 0.0, 0.0
    r = np.sqrt(np.where(mask, r2, 1.0))
    ov = np.where(mask, sij - r, 0.0)
    U = 0.25 * float(np.sum(ov * ov))
    dU = 0.5 * float(np.sum(ov * sij))
    fac = np.where(mask & (r > 1e-15), ov / r, 0.0)
    fx = -np.sum(fac * dx, axis=1)
    fy = -np.sum(fac * dy, axis=1)
    return fx, fy, U, dU


def _fire_numpy(x, y, rad, L, f_tol, max_steps, dt0=0.08, dt_max=0.5):
    vx = np.zeros_like(x)
    vy = np.zeros_like(y)
    fx, fy, U, dU = _forces_numpy(x, y, rad, L)
    fmax = float(np.max(np.hypot(fx, fy)))
    if fmax <= f_tol:
        return U, dU, fmax, True
    dt = dt0
    alpha = 0.25
    n_pos = 0
    for step in range(1, max_steps + 1):
        P = float(np.dot(vx, fx) + np.dot(vy, fy))
        if P > 0.0:
            n_pos += 1
            if n_pos > 5:
                dt = min(dt * 1.1, dt_max)
                alpha *= 0.99
            ff = float(np.dot(fx, fx) + np.dot(fy, fy))
            if ff > 0.0:
                vv = float(np.dot(vx, vx) + np.dot(vy, vy))
                c2 = alpha * math.sqrt(vv / ff)
                vx = (1.0 - alpha) * vx + c2 * fx
                vy = (1.0 - alpha) * vy + c2 * fy
        else:
            n_pos = 0
            x[:] = (x - 0.5 * dt * vx) % L
            y[:] = (y - 0.5 * dt * vy) % L
            vx.fill(0.0)
            vy.fill(0.0)
            dt = max(dt * 0.5, 1e-4)
            alpha = 0.25
        vx += dt * fx
        vy += dt * fy
        x[:] = (x + dt * vx) % L
        y[:] = (y + dt * vy) % L
        fx, fy, U, dU = _forces_numpy(x, y, rad, L)
        if step % 20 == 0 or step == max_steps:
            fmax = float(np.max(np.hypot(fx, fy)))
            if fmax <= f_tol or U == 0.0:
                return U, dU, fmax, True
    return U, dU, fmax, False


def _find_pairs_numpy(x, y, rad, L, max_h):
    N = len(x)
    dx = x[None, :] - x[:, None]
    dx -= L * np.round(dx / L)
    dy = y[None, :] - y[:, None]
    dy -= L * np.round(dy / L)
    sij = rad[:, None] + rad[None, :]
    r2 = dx * dx + dy * dy
    iu, ju = np.triu_indices(N, k=1)
    s_u = sij[iu, ju]
    lim = s_u * (1.0 + max_h)
    r2_u = r2[iu, ju]
    mask = r2_u <= (lim * lim)
    pi = iu[mask].astype(np.int32)
    pj = ju[mask].astype(np.int32)
    ph = np.sqrt(r2_u[mask]) / s_u[mask] - 1.0
    return pi, pj, ph


# ==============================================================================
# OPTIONAL NUMBA O(N) CELL-LIST BACKEND (IDENTICAL PHYSICS & PARAMETERS)
# ==============================================================================
if HAS_NUMBA:
    @njit(cache=False)
    def _forces_cell_nb(x, y, rad, L, fx, fy, head, nxt, nc_side):
        N = x.shape[0]
        for i in range(N):
            fx[i] = 0.0
            fy[i] = 0.0
        ncell = nc_side * nc_side
        for c in range(ncell):
            head[c] = -1
        inv_cell = nc_side / L
        for i in range(N):
            cx = int(x[i] * inv_cell)
            if cx >= nc_side:
                cx = nc_side - 1
            elif cx < 0:
                cx = 0
            cy = int(y[i] * inv_cell)
            if cy >= nc_side:
                cy = nc_side - 1
            elif cy < 0:
                cy = 0
            c = cx * nc_side + cy
            nxt[i] = head[c]
            head[c] = i

        U = 0.0
        dU = 0.0
        half_L = 0.5 * L
        for cx in range(nc_side):
            for cy in range(nc_side):
                c1 = cx * nc_side + cy
                i = head[c1]
                while i != -1:
                    xi = x[i]
                    yi = y[i]
                    ri = rad[i]
                    j = nxt[i]
                    while j != -1:
                        dx = x[j] - xi
                        if dx > half_L:
                            dx -= L
                        elif dx < -half_L:
                            dx += L
                        dy = y[j] - yi
                        if dy > half_L:
                            dy -= L
                        elif dy < -half_L:
                            dy += L
                        sij = ri + rad[j]
                        r2 = dx * dx + dy * dy
                        if r2 < sij * sij:
                            r = math.sqrt(r2)
                            ov = sij - r
                            U += 0.5 * ov * ov
                            dU += ov * sij
                            if r > 1e-15:
                                fac = ov / r
                                fxi = fac * dx
                                fyi = fac * dy
                                fx[i] -= fxi
                                fy[i] -= fyi
                                fx[j] += fxi
                                fy[j] += fyi
                        j = nxt[j]
                    for k in range(4):
                        if k == 0:
                            nx_c = (cx + 1) % nc_side
                            ny_c = cy
                        elif k == 1:
                            nx_c = (cx + 1) % nc_side
                            ny_c = (cy + 1) % nc_side
                        elif k == 2:
                            nx_c = cx
                            ny_c = (cy + 1) % nc_side
                        else:
                            nx_c = (cx - 1 + nc_side) % nc_side
                            ny_c = (cy + 1) % nc_side
                        c2 = nx_c * nc_side + ny_c
                        j = head[c2]
                        while j != -1:
                            dx = x[j] - xi
                            if dx > half_L:
                                dx -= L
                            elif dx < -half_L:
                                dx += L
                            dy = y[j] - yi
                            if dy > half_L:
                                dy -= L
                            elif dy < -half_L:
                                dy += L
                            sij = ri + rad[j]
                            r2 = dx * dx + dy * dy
                            if r2 < sij * sij:
                                r = math.sqrt(r2)
                                ov = sij - r
                                U += 0.5 * ov * ov
                                dU += ov * sij
                                if r > 1e-15:
                                    fac = ov / r
                                    fxi = fac * dx
                                    fyi = fac * dy
                                    fx[i] -= fxi
                                    fy[i] -= fyi
                                    fx[j] += fxi
                                    fy[j] += fyi
                            j = nxt[j]
                    i = nxt[i]
        return U, dU

    @njit(cache=False)
    def _forces_dense_nb(x, y, rad, L, fx, fy):
        N = x.shape[0]
        for i in range(N):
            fx[i] = 0.0
            fy[i] = 0.0
        U = 0.0
        dU = 0.0
        half_L = 0.5 * L
        for i in range(N - 1):
            xi = x[i]
            yi = y[i]
            ri = rad[i]
            for j in range(i + 1, N):
                dx = x[j] - xi
                if dx > half_L:
                    dx -= L
                elif dx < -half_L:
                    dx += L
                dy = y[j] - yi
                if dy > half_L:
                    dy -= L
                elif dy < -half_L:
                    dy += L
                sij = ri + rad[j]
                r2 = dx * dx + dy * dy
                if r2 < sij * sij:
                    r = math.sqrt(r2)
                    ov = sij - r
                    U += 0.5 * ov * ov
                    dU += ov * sij
                    if r > 1e-15:
                        fac = ov / r
                        fxi = fac * dx
                        fyi = fac * dy
                        fx[i] -= fxi
                        fy[i] -= fyi
                        fx[j] += fxi
                        fy[j] += fyi
        return U, dU

    @njit(cache=False)
    def _fire_nb(x, y, rad, L, f_tol, max_steps, dt0=0.08, dt_max=0.5):
        N = x.shape[0]
        vx = np.zeros(N)
        vy = np.zeros(N)
        fx = np.zeros(N)
        fy = np.zeros(N)
        max_d = 2.0 * np.max(rad)
        nc_side = int(L / (max_d * 1.05))
        use_cell = nc_side >= 4
        head = np.empty(max(1, nc_side * nc_side), dtype=np.int32)
        nxt = np.empty(N, dtype=np.int32)

        if use_cell:
            U, dU = _forces_cell_nb(x, y, rad, L, fx, fy, head, nxt, nc_side)
        else:
            U, dU = _forces_dense_nb(x, y, rad, L, fx, fy)

        fmax = 0.0
        for i in range(N):
            fm = math.hypot(fx[i], fy[i])
            if fm > fmax:
                fmax = fm
        if fmax <= f_tol:
            return U, dU, fmax, True

        dt = dt0
        alpha = 0.25
        n_pos = 0
        for step in range(1, max_steps + 1):
            P = 0.0
            for i in range(N):
                P += vx[i] * fx[i] + vy[i] * fy[i]
            if P > 0.0:
                n_pos += 1
                if n_pos > 5:
                    dt = dt * 1.1
                    if dt > dt_max:
                        dt = dt_max
                    alpha *= 0.99
                ff = 0.0
                vv = 0.0
                for i in range(N):
                    ff += fx[i] * fx[i] + fy[i] * fy[i]
                    vv += vx[i] * vx[i] + vy[i] * vy[i]
                if ff > 0.0:
                    c1 = 1.0 - alpha
                    c2 = alpha * math.sqrt(vv / ff)
                    for i in range(N):
                        vx[i] = c1 * vx[i] + c2 * fx[i]
                        vy[i] = c1 * vy[i] + c2 * fy[i]
            else:
                n_pos = 0
                for i in range(N):
                    xi = (x[i] - 0.5 * dt * vx[i]) % L
                    if xi >= L:
                        xi -= L
                    yi = (y[i] - 0.5 * dt * vy[i]) % L
                    if yi >= L:
                        yi -= L
                    x[i] = xi
                    y[i] = yi
                    vx[i] = 0.0
                    vy[i] = 0.0
                dt = dt * 0.5
                if dt < 1e-4:
                    dt = 1e-4
                alpha = 0.25

            for i in range(N):
                vx[i] += dt * fx[i]
                vy[i] += dt * fy[i]
                xi = (x[i] + dt * vx[i]) % L
                if xi >= L:
                    xi -= L
                yi = (y[i] + dt * vy[i]) % L
                if yi >= L:
                    yi -= L
                x[i] = xi
                y[i] = yi

            if use_cell:
                U, dU = _forces_cell_nb(x, y, rad, L, fx, fy, head, nxt, nc_side)
            else:
                U, dU = _forces_dense_nb(x, y, rad, L, fx, fy)

            if step % 20 == 0 or step == max_steps:
                fmax = 0.0
                for i in range(N):
                    fm = math.hypot(fx[i], fy[i])
                    if fm > fmax:
                        fmax = fm
                if fmax <= f_tol or U == 0.0:
                    return U, dU, fmax, True
        return U, dU, fmax, False

    @njit(cache=False)
    def _find_pairs_nb(x, y, rad, L, max_h):
        N = x.shape[0]
        cutoff = 2.0 * np.max(rad) * (1.0 + max_h)
        nc_side = int(L / (cutoff * 1.02))
        out_i = []
        out_j = []
        out_h = []
        half_L = 0.5 * L
        if nc_side < 4:
            for i in range(N - 1):
                xi = x[i]
                yi = y[i]
                ri = rad[i]
                for j in range(i + 1, N):
                    dx = x[j] - xi
                    if dx > half_L:
                        dx -= L
                    elif dx < -half_L:
                        dx += L
                    dy = y[j] - yi
                    if dy > half_L:
                        dy -= L
                    elif dy < -half_L:
                        dy += L
                    sij = ri + rad[j]
                    lim = sij * (1.0 + max_h)
                    r2 = dx * dx + dy * dy
                    if r2 <= lim * lim:
                        r = math.sqrt(r2)
                        out_i.append(i)
                        out_j.append(j)
                        out_h.append(r / sij - 1.0)
            return (
                np.array(out_i, dtype=np.int32),
                np.array(out_j, dtype=np.int32),
                np.array(out_h, dtype=np.float64),
            )

        ncell = nc_side * nc_side
        head = np.full(ncell, -1, dtype=np.int32)
        nxt = np.empty(N, dtype=np.int32)
        inv_cell = nc_side / L
        for i in range(N):
            cx = int(x[i] * inv_cell)
            if cx >= nc_side:
                cx = nc_side - 1
            elif cx < 0:
                cx = 0
            cy = int(y[i] * inv_cell)
            if cy >= nc_side:
                cy = nc_side - 1
            elif cy < 0:
                cy = 0
            c = cx * nc_side + cy
            nxt[i] = head[c]
            head[c] = i

        for cx in range(nc_side):
            for cy in range(nc_side):
                c1 = cx * nc_side + cy
                i = head[c1]
                while i != -1:
                    xi = x[i]
                    yi = y[i]
                    ri = rad[i]
                    j = nxt[i]
                    while j != -1:
                        dx = x[j] - xi
                        if dx > half_L:
                            dx -= L
                        elif dx < -half_L:
                            dx += L
                        dy = y[j] - yi
                        if dy > half_L:
                            dy -= L
                        elif dy < -half_L:
                            dy += L
                        sij = ri + rad[j]
                        lim = sij * (1.0 + max_h)
                        r2 = dx * dx + dy * dy
                        if r2 <= lim * lim:
                            r = math.sqrt(r2)
                            a, b = (i, j) if i < j else (j, i)
                            out_i.append(a)
                            out_j.append(b)
                            out_h.append(r / sij - 1.0)
                        j = nxt[j]
                    for k in range(4):
                        if k == 0:
                            nx_c = (cx + 1) % nc_side
                            ny_c = cy
                        elif k == 1:
                            nx_c = (cx + 1) % nc_side
                            ny_c = (cy + 1) % nc_side
                        elif k == 2:
                            nx_c = cx
                            ny_c = (cy + 1) % nc_side
                        else:
                            nx_c = (cx - 1 + nc_side) % nc_side
                            ny_c = (cy + 1) % nc_side
                        c2 = nx_c * nc_side + ny_c
                        j = head[c2]
                        while j != -1:
                            dx = x[j] - xi
                            if dx > half_L:
                                dx -= L
                            elif dx < -half_L:
                                dx += L
                            dy = y[j] - yi
                            if dy > half_L:
                                dy -= L
                            elif dy < -half_L:
                                dy += L
                            sij = ri + rad[j]
                            lim = sij * (1.0 + max_h)
                            r2 = dx * dx + dy * dy
                            if r2 <= lim * lim:
                                r = math.sqrt(r2)
                                a, b = (i, j) if i < j else (j, i)
                                out_i.append(a)
                                out_j.append(b)
                                out_h.append(r / sij - 1.0)
                            j = nxt[j]
                    i = nxt[i]
        return (
            np.array(out_i, dtype=np.int32),
            np.array(out_j, dtype=np.int32),
            np.array(out_h, dtype=np.float64),
        )


# ==============================================================================
# RATTLER STRIPPING, EXACT PHI=PHI_J SOLVER, GAP/FORCE/IPR MEASUREMENT
# ==============================================================================
def strip_rattlers(N, ci, cj, x, y, L):
    alive = np.ones(N, dtype=bool)
    while True:
        changed = False
        m_e = alive[ci] & alive[cj]
        aci, acj = ci[m_e], cj[m_e]
        adj = [[] for _ in range(N)]
        if len(aci) > 0:
            dx = x[acj] - x[aci]
            dx -= L * np.round(dx / L)
            dy = y[acj] - y[aci]
            dy -= L * np.round(dy / L)
            ang_ij = np.arctan2(dy, dx)
            ang_ji = np.arctan2(-dy, -dx)
            for k in range(len(aci)):
                adj[aci[k]].append(float(ang_ij[k]))
                adj[acj[k]].append(float(ang_ji[k]))
        for i in range(N):
            if not alive[i]:
                continue
            angs = adj[i]
            if len(angs) < 3:
                alive[i] = False
                changed = True
                continue
            angs.sort()
            mgap = 2.0 * math.pi - (angs[-1] - angs[0])
            for k in range(len(angs) - 1):
                g = angs[k + 1] - angs[k]
                if g > mgap:
                    mgap = g
            if mgap >= math.pi - 1e-12:
                alive[i] = False
                changed = True
        if not changed:
            break
    m_e = alive[ci] & alive[cj]
    sci = ci[m_e]
    scj = cj[m_e]
    # Canonical ascending order on (sci, scj) for deterministic LU / contact indexing
    if len(sci) > 0:
        order = np.lexsort((scj, sci))
        sci = sci[order]
        scj = scj[order]
    deg = np.zeros(N, dtype=np.int32)
    np.add.at(deg, sci, 1)
    np.add.at(deg, scj, 1)
    return alive, sci, scj, deg


def _bin_gaps(h_arr):
    hist = np.zeros(N_GAP_BINS, dtype=np.uint16)
    if len(h_arr) == 0:
        return hist
    lh = np.log10(h_arr)
    idx = np.searchsorted(GAP_LH_EDGES, lh, side="right")
    idx = np.minimum(idx, N_GAP_BINS - 1)
    counts = np.bincount(idx, minlength=N_GAP_BINS)
    hist[:] = counts[:N_GAP_BINS].astype(np.uint16)
    return hist


def _bin_forces(f_arr):
    hist = np.zeros(N_FORCE_BINS, dtype=np.uint16)
    if len(f_arr) == 0:
        return hist
    lf = np.log10(f_arr)
    idx = np.searchsorted(FORCE_LF_EDGES, lf, side="right")
    idx = np.minimum(idx, N_FORCE_BINS - 1)
    counts = np.bincount(idx, minlength=N_FORCE_BINS)
    hist[:] = counts[:N_FORCE_BINS].astype(np.uint16)
    return hist


def _top_k(arr, k):
    out = np.full(k, np.nan, dtype=np.float64)
    n = len(arr)
    if n == 0:
        return out
    m = min(n, k)
    if n > k:
        part = np.partition(arr, m - 1)[:m]
        part.sort()
    else:
        part = np.sort(arr)
    out[:m] = part
    return out


def _exact_root_and_measure(x, y, rad, L, alive, ci, cj, deg, find_pairs_fn, record_micro):
    N = len(x)
    alive_ids = np.flatnonzero(alive)
    Ns = len(alive_ids)
    nc = len(ci)
    if nc != 2 * Ns - 1:
        return False, None

    alive_idx = np.full(N, -1, dtype=np.int32)
    alive_idx[alive_ids] = np.arange(Ns, dtype=np.int32)
    xw, yw, rw = x.copy(), y.copy(), rad.copy()

    for it in range(12):
        dx = xw[cj] - xw[ci]
        dx -= L * np.round(dx / L)
        dy = yw[cj] - yw[ci]
        dy -= L * np.round(dy / L)
        r = np.hypot(dx, dy)
        sij = rw[ci] + rw[cj]
        res = r - sij
        cerr = float(np.max(np.abs(res / sij)))
        nx, ny = dx / r, dy / r
        ai, aj = alive_idx[ci], alive_idx[cj]
        e_idx = np.arange(nc, dtype=np.int32)
        rl = [e_idx]
        cl = [np.full(nc, nc - 1, dtype=np.int32)]
        vl = [-sij]
        mi = ai > 0
        if np.any(mi):
            ei = e_idx[mi]
            cix = 2 * (ai[mi] - 1)
            rl.extend([ei, ei])
            cl.extend([cix, cix + 1])
            vl.extend([-nx[mi], -ny[mi]])
        mj = aj > 0
        if np.any(mj):
            ej = e_idx[mj]
            cjx = 2 * (aj[mj] - 1)
            rl.extend([ej, ej])
            cl.extend([cjx, cjx + 1])
            vl.extend([nx[mj], ny[mj]])
        J = sp.csc_matrix(
            (np.concatenate(vl), (np.concatenate(rl), np.concatenate(cl))),
            shape=(nc, nc),
        )

        if cerr < 1e-13 and it > 0:
            try:
                lu = spla.splu(J)
            except RuntimeError:
                return False, None
            rhs = np.zeros(nc, dtype=np.float64)
            rhs[-1] = -1.0
            f = lu.solve(rhs, trans="T")
            if not np.all(np.isfinite(f)):
                return False, None
            f = f / np.mean(np.abs(f))
            fxc = np.zeros(Ns, dtype=np.float64)
            fyc = np.zeros(Ns, dtype=np.float64)
            np.add.at(fxc, ai, -f * nx)
            np.add.at(fyc, ai, -f * ny)
            np.add.at(fxc, aj, f * nx)
            np.add.at(fyc, aj, f * ny)
            fberr = float(max(np.max(np.abs(fxc)), np.max(np.abs(fyc))))
            min_f = float(np.min(f))
            if min_f <= 0.0 or fberr > 1e-9:
                return False, None

            # Find all pairs with h <= 1.0 and certify zero non-contact overlaps
            pi, pj, ph = find_pairs_fn(xw, yw, rw, L, 1.0)
            # Vectorized contact exclusion via sorted 64-bit pair keys
            c_keys = ci.astype(np.int64) * N + cj.astype(np.int64)
            p_keys = pi.astype(np.int64) * N + pj.astype(np.int64)
            # c_keys is already sorted because strip_rattlers lexsorted (ci, cj)
            pos = np.searchsorted(c_keys, p_keys)
            in_c = (pos < nc) & (c_keys[np.minimum(pos, nc - 1)] == p_keys)
            ss_nc = alive[pi] & alive[pj] & (~in_c)
            if not np.any(ss_nc):
                return False, None
            h_ss = ph[ss_nc]
            if float(np.min(h_ss)) <= 0.0:
                return False, None

            pi_nc = pi[ss_nc]
            pj_nc = pj[ss_nc]
            in_range = h_ss <= 1.0
            h_ss = h_ss[in_range]
            pi_nc = pi_nc[in_range]
            pj_nc = pj_nc[in_range]
            if len(h_ss) < 5:
                return False, None

            is_buck_gap = (deg[pi_nc] == 3) | (deg[pj_nc] == 3)
            h_buck = h_ss[is_buck_gap]
            h_bulk = h_ss[~is_buck_gap]

            rec = {
                "Ns": int(Ns),
                "n_buck": int(np.sum(deg == 3)),
                "phi_J": float(np.sum(math.pi * rw * rw)) / (L * L),
                "max_cerr": cerr,
                "max_fberr": fberr,
                "min_f": min_f,
                "n_gaps_ss": int(len(h_ss)),
                "n_gaps_bulk": int(len(h_bulk)),
                "n_gaps_buck": int(len(h_buck)),
                "h_top_ss": _top_k(h_ss, 10),
                "h_top_bulk": _top_k(h_bulk, 5),
                "h_top_buck": _top_k(h_buck, 5),
                "hist_ss": _bin_gaps(h_ss),
            }

            if record_micro:
                rec["hist_bulk"] = _bin_gaps(h_bulk)
                rec["hist_buck"] = _bin_gaps(h_buck)
                # Force decomposition: localized f_l (buckler-adjacent) vs extended f_e
                is_fl = (deg[ci] == 3) | (deg[cj] == 3)
                f_l = f[is_fl]
                f_e = f[~is_fl]
                rec["n_fe"] = int(len(f_e))
                rec["n_fl"] = int(len(f_l))
                rec["min_fe"] = float(np.min(f_e)) if len(f_e) > 0 else math.nan
                rec["min_fl"] = float(np.min(f_l)) if len(f_l) > 0 else math.nan
                rec["hist_fe"] = _bin_forces(f_e)
                rec["hist_fl"] = _bin_forces(f_l)

                # Exact contact-opening floppy modes from J w^(e) = e_e
                # Solve for deterministically strided extended contacts and all contacts
                ext_idx = np.flatnonzero(~is_fl)
                ipr_ext, raw_ext, rms_ext = [], [], []
                if len(ext_idx) > 0:
                    stride = max(1, len(ext_idx) // MAX_IPR_MODES)
                    for e in ext_idx[::stride][:MAX_IPR_MODES]:
                        rhs_e = np.zeros(nc, dtype=np.float64)
                        rhs_e[e] = 1.0
                        w = lu.solve(rhs_e)
                        ux = np.zeros(Ns, dtype=np.float64)
                        uy = np.zeros(Ns, dtype=np.float64)
                        ux[1:] = w[0:-1:2]
                        uy[1:] = w[1:-1:2]
                        ux -= np.mean(ux)
                        uy -= np.mean(uy)
                        u = np.hypot(ux, uy)
                        u2 = u * u
                        s2 = float(np.sum(u2))
                        if s2 > 0.0:
                            p = u2 / s2
                            ipr_ext.append(Ns * float(np.sum(p * p)))
                            raw_ext.append(float(np.median(u)))
                            rms_ext.append(float(np.median(u / math.sqrt(s2 / Ns))))

                ipr_all, raw_all, rms_all = [], [], []
                stride_a = max(1, nc // MAX_IPR_MODES)
                for e in range(0, nc, stride_a)[:MAX_IPR_MODES]:
                    rhs_e = np.zeros(nc, dtype=np.float64)
                    rhs_e[e] = 1.0
                    w = lu.solve(rhs_e)
                    ux = np.zeros(Ns, dtype=np.float64)
                    uy = np.zeros(Ns, dtype=np.float64)
                    ux[1:] = w[0:-1:2]
                    uy[1:] = w[1:-1:2]
                    ux -= np.mean(ux)
                    uy -= np.mean(uy)
                    u = np.hypot(ux, uy)
                    u2 = u * u
                    s2 = float(np.sum(u2))
                    if s2 > 0.0:
                        p = u2 / s2
                        ipr_all.append(Ns * float(np.sum(p * p)))
                        raw_all.append(float(np.median(u)))
                        rms_all.append(float(np.median(u / math.sqrt(s2 / Ns))))

                rec["n_ipr_ext"] = int(len(ipr_ext))
                rec["n_ipr_all"] = int(len(ipr_all))
                rec["ipr_ext_med"] = float(np.median(ipr_ext)) if ipr_ext else math.nan
                rec["ipr_ext_mean"] = float(np.mean(ipr_ext)) if ipr_ext else math.nan
                rec["medu_raw_ext_med"] = float(np.median(raw_ext)) if raw_ext else math.nan
                rec["medu_rms_ext_med"] = float(np.median(rms_ext)) if rms_ext else math.nan
                rec["ipr_all_med"] = float(np.median(ipr_all)) if ipr_all else math.nan
                rec["ipr_all_mean"] = float(np.mean(ipr_all)) if ipr_all else math.nan
                rec["medu_raw_all_med"] = float(np.median(raw_all)) if raw_all else math.nan
                rec["medu_rms_all_med"] = float(np.median(rms_all)) if rms_all else math.nan

            x[:] = xw
            y[:] = yw
            rad[:] = rw
            return True, rec

        try:
            delta = spla.spsolve(J, -res)
        except RuntimeError:
            return False, None
        if not np.all(np.isfinite(delta)) or abs(float(delta[-1])) > 0.02:
            return False, None
        xw[alive_ids[1:]] = (xw[alive_ids[1:]] + delta[0:-1:2]) % L
        yw[alive_ids[1:]] = (yw[alive_ids[1:]] + delta[1:-1:2]) % L
        rw *= 1.0 + float(delta[-1])
    return False, None


def jam_single_config(ensemble: str, N: int, seed: int, backend: str = "numpy", record_micro: bool = True):
    """Generate and measure a single exact p = 0+ isostatic 2D disk packing."""
    if backend == "numba":
        if not HAS_NUMBA:
            raise RuntimeError("numba backend requested but numba is not installed")
        fire_fn = _fire_nb
        find_pairs_fn = _find_pairs_nb
    elif backend == "numpy":
        fire_fn = _fire_numpy
        find_pairs_fn = _find_pairs_numpy
    else:
        raise ValueError(f"Unknown backend: {backend}")

    x, y, rad, L = draw_initial_state(ensemble, N, seed)
    large_N = N >= 1024
    max_init = 12000 if N <= 512 else 22000
    max_step = 10000 if N <= 256 else (20000 if N <= 512 else 30000)
    max_outer = 75 if N <= 512 else 52
    ft_low_coeff = 3e-5 if not large_N else 1e-5
    ft_floor = 1e-13 if not large_N else 1e-14
    u_unjam = 1e-28 if not large_N else 1e-25

    U, dU, _, _ = fire_fn(x, y, rad, L, 1e-8, max_init)
    if U <= 0.0 or dU <= 0.0:
        return None

    xl, yl, rl, Ul, dUl = x.copy(), y.copy(), rad.copy(), U, dU
    sf = 0.5
    for _ in range(max_outer):
        if U <= 0.0 or dU <= 0.0:
            x[:], y[:], rad[:], U, dU = xl, yl, rl, Ul, dUl
            sf *= 0.5
            if sf < 1e-4:
                return None
            continue

        if U / N < 1e-7:
            pi, pj, ph = find_pairs_fn(x, y, rad, L, 0.0)
            m = ph < 0.0
            alive, ci, cj, deg = strip_rattlers(N, pi[m], pj[m], x, y, L)
            Ns = int(np.sum(alive))
            dz = len(ci) - (2 * Ns - 1)
            if Ns >= max(3, N // 2) and dz == 0:
                ok, rec = _exact_root_and_measure(
                    x, y, rad, L, alive, ci, cj, deg, find_pairs_fn, record_micro
                )
                if ok:
                    rec["seed"] = int(seed)
                    return rec
            if (not large_N) and (Ns < max(3, N // 2) or dz < 0):
                # For N <= 512, backtrack immediately on hypostaticity;
                # for N >= 1024, avoid premature finite-pressure z=2 buckler-chain
                # rattler-stripping cascades by backtracking only on true unjamming.
                x[:], y[:], rad[:], U, dU = xl, yl, rl, Ul, dUl
                sf *= 0.5
                if sf < 1e-4:
                    return None
                continue

        deps = min(sf * 2.0 * U / dU, 0.05)
        xl[:], yl[:], rl[:], Ul, dUl = x, y, rad, U, dU
        rad *= 1.0 - deps
        ft = max(ft_floor, (3e-4 if U / N > 1e-7 else ft_low_coeff) * math.sqrt(max(U / N, 1e-28)))
        U2, dU2, _, _ = fire_fn(x, y, rad, L, ft, max_step)
        if U2 <= u_unjam or dU2 <= 0.0:
            x[:], y[:], rad[:], U, dU = xl, yl, rl, Ul, dUl
            sf *= 0.5
            if sf < 1e-4:
                return None
            continue
        U, dU = U2, dU2
        if sf < 0.5:
            sf = min(0.5, sf * 1.25)
    return None


# ==============================================================================
# PARALLEL WORKER CHUNK EXECUTION & .NPZ ARCHIVING
# ==============================================================================
def _worker_run_chunk(args):
    ensemble, N, seeds, backend, record_micro = args
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    results = []
    for s in seeds:
        rec = jam_single_config(ensemble, N, int(s), backend=backend, record_micro=record_micro)
        results.append((int(s), rec))
    return results


def pack_dataset(ensemble: str, N: int, seed_base: int, n_tot: int, backend: str, record_micro: bool, all_results):
    seeds_all = np.array([r[0] for r in all_results], dtype=np.int64)
    ok_mask = np.array([r[1] is not None for r in all_results], dtype=bool)
    ok_recs = [r[1] for r in all_results if r[1] is not None]
    n_ok = len(ok_recs)

    arrays = {
        "ensemble": np.array(ensemble),
        "N": np.array(N, dtype=np.int32),
        "n_tot": np.array(n_tot, dtype=np.int32),
        "n_ok": np.array(n_ok, dtype=np.int32),
        "seed_base": np.array(seed_base, dtype=np.int64),
        "backend": np.array(backend),
        "record_micro": np.array(record_micro, dtype=bool),
        "gap_lh_edges": GAP_LH_EDGES,
        "seeds_all": seeds_all,
        "ok_mask": ok_mask,
        "seed_ok": np.array([r["seed"] for r in ok_recs], dtype=np.int64),
        "Ns": np.array([r["Ns"] for r in ok_recs], dtype=np.int32),
        "n_buck": np.array([r["n_buck"] for r in ok_recs], dtype=np.int32),
        "phi_J": np.array([r["phi_J"] for r in ok_recs], dtype=np.float64),
        "max_cerr": np.array([r["max_cerr"] for r in ok_recs], dtype=np.float64),
        "max_fberr": np.array([r["max_fberr"] for r in ok_recs], dtype=np.float64),
        "min_f": np.array([r["min_f"] for r in ok_recs], dtype=np.float64),
        "n_gaps_ss": np.array([r["n_gaps_ss"] for r in ok_recs], dtype=np.int32),
        "n_gaps_bulk": np.array([r["n_gaps_bulk"] for r in ok_recs], dtype=np.int32),
        "n_gaps_buck": np.array([r["n_gaps_buck"] for r in ok_recs], dtype=np.int32),
        "h_top_ss": np.stack([r["h_top_ss"] for r in ok_recs]) if n_ok else np.empty((0, 10)),
        "h_top_bulk": np.stack([r["h_top_bulk"] for r in ok_recs]) if n_ok else np.empty((0, 5)),
        "h_top_buck": np.stack([r["h_top_buck"] for r in ok_recs]) if n_ok else np.empty((0, 5)),
        "hist_ss": np.stack([r["hist_ss"] for r in ok_recs]) if n_ok else np.empty((0, N_GAP_BINS), dtype=np.uint16),
    }

    if record_micro:
        arrays.update({
            "force_lf_edges": FORCE_LF_EDGES,
            "hist_bulk": np.stack([r["hist_bulk"] for r in ok_recs]) if n_ok else np.empty((0, N_GAP_BINS), dtype=np.uint16),
            "hist_buck": np.stack([r["hist_buck"] for r in ok_recs]) if n_ok else np.empty((0, N_GAP_BINS), dtype=np.uint16),
            "n_fe": np.array([r["n_fe"] for r in ok_recs], dtype=np.int32),
            "n_fl": np.array([r["n_fl"] for r in ok_recs], dtype=np.int32),
            "min_fe": np.array([r["min_fe"] for r in ok_recs], dtype=np.float64),
            "min_fl": np.array([r["min_fl"] for r in ok_recs], dtype=np.float64),
            "hist_fe": np.stack([r["hist_fe"] for r in ok_recs]) if n_ok else np.empty((0, N_FORCE_BINS), dtype=np.uint16),
            "hist_fl": np.stack([r["hist_fl"] for r in ok_recs]) if n_ok else np.empty((0, N_FORCE_BINS), dtype=np.uint16),
            "n_ipr_ext": np.array([r["n_ipr_ext"] for r in ok_recs], dtype=np.int32),
            "n_ipr_all": np.array([r["n_ipr_all"] for r in ok_recs], dtype=np.int32),
            "ipr_ext_med": np.array([r["ipr_ext_med"] for r in ok_recs], dtype=np.float64),
            "ipr_ext_mean": np.array([r["ipr_ext_mean"] for r in ok_recs], dtype=np.float64),
            "medu_raw_ext_med": np.array([r["medu_raw_ext_med"] for r in ok_recs], dtype=np.float64),
            "medu_rms_ext_med": np.array([r["medu_rms_ext_med"] for r in ok_recs], dtype=np.float64),
            "ipr_all_med": np.array([r["ipr_all_med"] for r in ok_recs], dtype=np.float64),
            "ipr_all_mean": np.array([r["ipr_all_mean"] for r in ok_recs], dtype=np.float64),
            "medu_raw_all_med": np.array([r["medu_raw_all_med"] for r in ok_recs], dtype=np.float64),
            "medu_rms_all_med": np.array([r["medu_rms_all_med"] for r in ok_recs], dtype=np.float64),
        })
    return arrays


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_target(ensemble: str, N: int, n_tot: int, seed_base: int, backend: str, record_micro: bool, out_dir: Path, workers: int):
    t0 = time.time()
    seeds = [seed_base + i for i in range(n_tot)]
    n_chunks = n_tot if N >= 1024 else min(n_tot, max(1, workers * 4))
    chunks = [seeds[i::n_chunks] for i in range(n_chunks)]
    tasks = [(ensemble, N, ch, backend, record_micro) for ch in chunks]

    all_res = []
    if workers <= 1:
        for t in tasks:
            all_res.extend(_worker_run_chunk(t))
    else:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            for chunk_res in ex.map(_worker_run_chunk, tasks):
                all_res.extend(chunk_res)
    all_res.sort(key=lambda pair: pair[0])

    arrays = pack_dataset(ensemble, N, seed_base, n_tot, backend, record_micro, all_res)
    out_path = out_dir / dataset_filename(ensemble, N)
    np.savez_compressed(out_path, **arrays)
    dt = time.time() - t0
    n_ok = int(arrays["n_ok"])
    phi_m = float(np.mean(arrays["phi_J"])) if n_ok else math.nan
    med_h1 = float(np.median(arrays["h_top_ss"][:, 0])) if n_ok else math.nan
    fsize_kb = out_path.stat().st_size / 1024.0
    print(
        f"[{ensemble:12s} N={N:4d} ({backend:5s})] ok={n_ok:4d}/{n_tot:4d} ({100.0*n_ok/n_tot:5.1f}%) | "
        f"phi_J={phi_m:.5f} | med_h1={med_h1:.3e} | {fsize_kb:6.1f} KB | {dt:6.1f}s",
        flush=True,
    )
    return {
        "file": out_path.name,
        "ensemble": ensemble,
        "N": N,
        "n_tot": n_tot,
        "n_ok": n_ok,
        "seed_base": seed_base,
        "seed_last": seed_base + n_tot - 1,
        "backend": backend,
        "record_micro": record_micro,
        "bytes": out_path.stat().st_size,
        "sha256": sha256_file(out_path),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent / "data")
    ap.add_argument("--workers", type=int, default=40, help="Parallel worker processes (cap <= 48)")
    ap.add_argument("--only-ensemble", type=str, default=None)
    ap.add_argument("--only-N", type=int, default=None)
    ap.add_argument("--force-backend", type=str, choices=["numpy", "numba"], default=None)
    ap.add_argument("--override-ntot", type=int, default=None, help="Override n_tot for dry-run testing")
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args()

    workers = min(args.workers, 48)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    # Pre-compile numba kernels once in parent if any target uses numba
    if HAS_NUMBA:
        jam_single_config("lognormal20", 32, 1, backend="numba", record_micro=True)

    manifest_entries = []
    t_all = time.time()
    for (ens, N), (n_tot, seed_base, def_backend, rec_micro) in CAMPAIGN_SPEC.items():
        if args.only_ensemble and ens != args.only_ensemble:
            continue
        if args.only_N and N != args.only_N:
            continue
        nt = args.override_ntot if args.override_ntot is not None else n_tot
        be = args.force_backend if args.force_backend is not None else def_backend
        out_path = args.out_dir / dataset_filename(ens, N)
        if args.skip_existing and out_path.exists():
            d = np.load(out_path)
            manifest_entries.append({
                "file": out_path.name,
                "ensemble": ens,
                "N": N,
                "n_tot": int(d["n_tot"]),
                "n_ok": int(d["n_ok"]),
                "seed_base": int(d["seed_base"]),
                "seed_last": int(d["seed_base"]) + int(d["n_tot"]) - 1,
                "backend": str(d["backend"]),
                "record_micro": bool(d["record_micro"]),
                "bytes": out_path.stat().st_size,
                "sha256": sha256_file(out_path),
            })
            print(f"[SKIP existing] {out_path.name} (ok={int(d['n_ok'])}/{int(d['n_tot'])})", flush=True)
            continue
        entry = run_target(ens, N, nt, seed_base, be, rec_micro, args.out_dir, workers)
        manifest_entries.append(entry)

    # Write manifest only if running full campaign (no filters/overrides)
    if args.only_ensemble is None and args.only_N is None and args.override_ntot is None:
        total_ok = sum(e["n_ok"] for e in manifest_entries)
        total_tot = sum(e["n_tot"] for e in manifest_entries)
        total_bytes = sum(e["bytes"] for e in manifest_entries)
        manifest = {
            "total_ok": total_ok,
            "total_attempted": total_tot,
            "total_npz_bytes": total_bytes,
            "datasets": manifest_entries,
        }
        mpath = args.out_dir / "manifest.json"
        mpath.write_text(json.dumps(manifest, indent=2) + "\n")
        print(
            f"\nCAMPAIGN COMPLETE in {time.time() - t_all:.1f}s: "
            f"{total_ok}/{total_tot} exact packings saved ({total_bytes / (1024*1024):.2f} MB) -> {mpath}",
            flush=True,
        )


if __name__ == "__main__":
    main()
