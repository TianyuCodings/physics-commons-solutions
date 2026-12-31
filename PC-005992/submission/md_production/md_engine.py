#!/usr/bin/env python3
"""
High-precision Numba-accelerated Newtonian (NVE) & Canonical CSVR (NVT)
Molecular Dynamics engine for 80:20 Kob-Andersen binary LJ and WCA mixtures.

Particles 0..nA-1 are species A (x_A = 0.8), particles nA..N-1 are species B (x_B = 0.2),
initialized by randomly shuffling FCC lattice coordinates across species.
Species-partitioned CSR half-Verlet neighbor lists eliminate all per-pair type
branching and table lookups while maintaining exact IEEE-754 double-precision forces.
"""

import math
import time
import numpy as np
from numba import njit

SIGMA_MAT = np.array([[1.0, 0.8], [0.8, 0.88]], dtype=np.float64)
EPS_MAT = np.array([[1.0, 1.5], [1.5, 0.5]], dtype=np.float64)
X_SPEC = np.array([0.8, 0.2], dtype=np.float64)


def make_potential_params(model, skin=None):
    """Return tuple of scalar pair parameters (AA, AB, BB) for zero-overhead Numba kernels."""
    rmin_aa = (2.0 ** (1.0 / 6.0)) * 1.0
    rmin_ab = (2.0 ** (1.0 / 6.0)) * 0.8
    rmin_bb = (2.0 ** (1.0 / 6.0)) * 0.88
    if model == "LJ":
        rc_aa, rc_ab, rc_bb = 2.5 * 1.0, 2.5 * 0.8, 2.5 * 0.88
        sk = 0.42 if skin is None else skin
    else:
        rc_aa, rc_ab, rc_bb = rmin_aa, rmin_ab, rmin_bb
        sk = 0.38 if skin is None else skin

    def vsh(s, e, rc):
        sr6 = (s / rc) ** 6
        return 4.0 * e * (sr6 * sr6 - sr6)

    return (
        1.0, 0.64, 0.7744,                             # sig2_aa, sig2_ab, sig2_bb
        1.0, 1.5, 0.5,                                 # eps_aa, eps_ab, eps_bb
        rmin_aa * rmin_aa, rmin_ab * rmin_ab, rmin_bb * rmin_bb,
        rc_aa * rc_aa, rc_ab * rc_ab, rc_bb * rc_bb,   # rcut2
        vsh(1.0, 1.0, rc_aa), vsh(0.8, 1.5, rc_ab), vsh(0.88, 0.5, rc_bb),
        (rc_aa + sk) ** 2, (rc_ab + sk) ** 2, (rc_bb + sk) ** 2,
        rc_aa + sk, sk
    )


@njit(cache=True, boundscheck=False)
def wrap_pos_soa(px, py, pz, ix, iy, iz, L):
    N = px.shape[0]
    invL = 1.0 / L
    for i in range(N):
        x = px[i]
        if x >= L or x < 0.0:
            s = int(math.floor(x * invL))
            px[i] = x - s * L
            ix[i] += s
        y = py[i]
        if y >= L or y < 0.0:
            s = int(math.floor(y * invL))
            py[i] = y - s * L
            iy[i] += s
        z = pz[i]
        if z >= L or z < 0.0:
            s = int(math.floor(z * invL))
            pz[i] = z - s * L
            iz[i] += s


@njit(cache=True, boundscheck=False, error_model='numpy')
def build_csr_nbl(px, py, pz, nA, L, rl2_aa, rl2_ab, rl2_bb):
    """Build species-partitioned CSR half-neighbor lists: AA, AB, BB (O(N) cell list when nc >= 3)."""
    N = px.shape[0]
    nB = N - nA
    halfL = 0.5 * L
    invL = 1.0 / L
    rlist_max = math.sqrt(max(rl2_aa, max(rl2_ab, rl2_bb)))
    nc = int(L / rlist_max)

    if nc < 3:
        off_aa = np.empty(nA + 1, dtype=np.int32)
        off_ab = np.empty(nA + 1, dtype=np.int32)
        off_bb = np.empty(nB + 1, dtype=np.int32)
        cap_aa = max(nA * 120, 1024)
        cap_ab = max(nA * 48, 512)
        cap_bb = max(nB * 48, 512)
        nb_aa = np.empty(cap_aa, dtype=np.int32)
        nb_ab = np.empty(cap_ab, dtype=np.int32)
        nb_bb = np.empty(cap_bb, dtype=np.int32)
        r2_buf = np.empty(N, dtype=np.float64)
        caa = 0; cab = 0
        for i in range(nA):
            off_aa[i] = caa; off_ab[i] = cab
            xi, yi, zi = px[i], py[i], pz[i]
            for j in range(i + 1, N):
                dx = xi - px[j]
                dy = yi - py[j]
                dz = zi - pz[j]
                dx -= L * np.rint(dx * invL)
                dy -= L * np.rint(dy * invL)
                dz -= L * np.rint(dz * invL)
                r2_buf[j] = dx * dx + dy * dy + dz * dz
            for j in range(i + 1, nA):
                if r2_buf[j] < rl2_aa:
                    if caa >= nb_aa.shape[0]:
                        tmp = np.empty(nb_aa.shape[0] * 2, dtype=np.int32); tmp[:caa] = nb_aa[:caa]; nb_aa = tmp
                    nb_aa[caa] = j; caa += 1
            for j in range(nA, N):
                if r2_buf[j] < rl2_ab:
                    if cab >= nb_ab.shape[0]:
                        tmp = np.empty(nb_ab.shape[0] * 2, dtype=np.int32); tmp[:cab] = nb_ab[:cab]; nb_ab = tmp
                    nb_ab[cab] = j; cab += 1
        off_aa[nA] = caa; off_ab[nA] = cab
        cbb = 0
        for ii in range(nB):
            i = nA + ii
            off_bb[ii] = cbb
            xi, yi, zi = px[i], py[i], pz[i]
            for j in range(i + 1, N):
                dx = xi - px[j]
                dy = yi - py[j]
                dz = zi - pz[j]
                dx -= L * np.rint(dx * invL)
                dy -= L * np.rint(dy * invL)
                dz -= L * np.rint(dz * invL)
                r2_buf[j] = dx * dx + dy * dy + dz * dz
            for j in range(i + 1, N):
                if r2_buf[j] < rl2_bb:
                    if cbb >= nb_bb.shape[0]:
                        tmp = np.empty(nb_bb.shape[0] * 2, dtype=np.int32); tmp[:cbb] = nb_bb[:cbb]; nb_bb = tmp
                    nb_bb[cbb] = j; cbb += 1
        off_bb[nB] = cbb
        return off_aa, nb_aa[:caa], off_ab, nb_ab[:cab], off_bb, nb_bb[:cbb]

    # O(N) cell-list path (nc >= 3, used by WCA & large-N LJ)
    nc3 = nc * nc * nc
    head = np.full(nc3, -1, dtype=np.int32)
    nxt = np.empty(N, dtype=np.int32)
    c_of = np.empty((N, 3), dtype=np.int32)
    inv_cell = nc / L
    for i in range(N):
        cx = int(px[i] * inv_cell)
        cy = int(py[i] * inv_cell)
        cz = int(pz[i] * inv_cell)
        if cx >= nc: cx = nc - 1
        elif cx < 0: cx = 0
        if cy >= nc: cy = nc - 1
        elif cy < 0: cy = 0
        if cz >= nc: cz = nc - 1
        elif cz < 0: cz = 0
        c_of[i, 0] = cx; c_of[i, 1] = cy; c_of[i, 2] = cz
        cid = (cx * nc + cy) * nc + cz
        nxt[i] = head[cid]
        head[cid] = i

    off_aa = np.empty(nA + 1, dtype=np.int32)
    off_ab = np.empty(nA + 1, dtype=np.int32)
    off_bb = np.empty(nB + 1, dtype=np.int32)
    nb_aa = np.empty(max(nA * 32, 512), dtype=np.int32)
    nb_ab = np.empty(max(nA * 16, 256), dtype=np.int32)
    nb_bb = np.empty(max(nB * 16, 256), dtype=np.int32)
    caa = 0; cab = 0; cbb = 0

    for i in range(nA):
        off_aa[i] = caa; off_ab[i] = cab
        xi, yi, zi = px[i], py[i], pz[i]
        cx0, cy0, cz0 = c_of[i, 0], c_of[i, 1], c_of[i, 2]
        for ox in (-1, 0, 1):
            nx = cx0 + ox
            if nx < 0: nx += nc
            elif nx >= nc: nx -= nc
            for oy in (-1, 0, 1):
                ny = cy0 + oy
                if ny < 0: ny += nc
                elif ny >= nc: ny -= nc
                for oz in (-1, 0, 1):
                    nz = cz0 + oz
                    if nz < 0: nz += nc
                    elif nz >= nc: nz -= nc
                    j = head[(nx * nc + ny) * nc + nz]
                    while j != -1:
                        if j > i:
                            dx = xi - px[j]
                            if dx > halfL: dx -= L
                            elif dx < -halfL: dx += L
                            dy = yi - py[j]
                            if dy > halfL: dy -= L
                            elif dy < -halfL: dy += L
                            dz = zi - pz[j]
                            if dz > halfL: dz -= L
                            elif dz < -halfL: dz += L
                            r2 = dx * dx + dy * dy + dz * dz
                            if j < nA:
                                if r2 < rl2_aa:
                                    if caa >= nb_aa.shape[0]:
                                        tmp = np.empty(nb_aa.shape[0] * 2, dtype=np.int32); tmp[:caa] = nb_aa[:caa]; nb_aa = tmp
                                    nb_aa[caa] = j; caa += 1
                            else:
                                if r2 < rl2_ab:
                                    if cab >= nb_ab.shape[0]:
                                        tmp = np.empty(nb_ab.shape[0] * 2, dtype=np.int32); tmp[:cab] = nb_ab[:cab]; nb_ab = tmp
                                    nb_ab[cab] = j; cab += 1
                        j = nxt[j]
    off_aa[nA] = caa; off_ab[nA] = cab

    for ii in range(nB):
        i = nA + ii
        off_bb[ii] = cbb
        xi, yi, zi = px[i], py[i], pz[i]
        cx0, cy0, cz0 = c_of[i, 0], c_of[i, 1], c_of[i, 2]
        for ox in (-1, 0, 1):
            nx = cx0 + ox
            if nx < 0: nx += nc
            elif nx >= nc: nx -= nc
            for oy in (-1, 0, 1):
                ny = cy0 + oy
                if ny < 0: ny += nc
                elif ny >= nc: ny -= nc
                for oz in (-1, 0, 1):
                    nz = cz0 + oz
                    if nz < 0: nz += nc
                    elif nz >= nc: nz -= nc
                    j = head[(nx * nc + ny) * nc + nz]
                    while j != -1:
                        if j > i:
                            dx = xi - px[j]
                            if dx > halfL: dx -= L
                            elif dx < -halfL: dx += L
                            dy = yi - py[j]
                            if dy > halfL: dy -= L
                            elif dy < -halfL: dy += L
                            dz = zi - pz[j]
                            if dz > halfL: dz -= L
                            elif dz < -halfL: dz += L
                            if dx * dx + dy * dy + dz * dz < rl2_bb:
                                if cbb >= nb_bb.shape[0]:
                                    tmp = np.empty(nb_bb.shape[0] * 2, dtype=np.int32); tmp[:cbb] = nb_bb[:cbb]; nb_bb = tmp
                                nb_bb[cbb] = j; cbb += 1
                        j = nxt[j]
    off_bb[nB] = cbb
    return off_aa, nb_aa[:caa], off_ab, nb_ab[:cab], off_bb, nb_bb[:cbb]


@njit(cache=True, boundscheck=False)
def max_disp_sq_soa(px, py, pz, rx, ry, rz):
    m = 0.0
    for i in range(px.shape[0]):
        dx = px[i] - rx[i]
        dy = py[i] - ry[i]
        dz = pz[i] - rz[i]
        d2 = dx * dx + dy * dy + dz * dz
        if d2 > m:
            m = d2
    return m


@njit(cache=True, boundscheck=False)
def compute_forces_csr(px, py, pz, fx, fy, fz, nA, L,
                       off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                       sig2_aa, sig2_ab, sig2_bb, eps_aa, eps_ab, eps_bb,
                       rc2_aa, rc2_ab, rc2_bb, vsh_aa, vsh_ab, vsh_bb):
    """Exact IEEE-754 double-precision forces, U, and virial W over species-partitioned CSR lists."""
    N = px.shape[0]
    for i in range(N):
        fx[i] = 0.0
        fy[i] = 0.0
        fz[i] = 0.0
    U = 0.0
    W = 0.0
    halfL = 0.5 * L

    # A-A pairs (register-accumulated i-force, constant pair params)
    c4_aa = 4.0 * eps_aa
    c24_aa = 24.0 * eps_aa
    for i in range(nA):
        xi = px[i]; yi = py[i]; zi = pz[i]
        fxi = fx[i]; fyi = fy[i]; fzi = fz[i]
        s0 = off_aa[i]; s1 = off_aa[i + 1]
        for k in range(s0, s1):
            j = nb_aa[k]
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rc2_aa:
                inv_r2 = 1.0 / r2
                sr2 = sig2_aa * inv_r2
                sr6 = sr2 * sr2 * sr2
                sr12 = sr6 * sr6
                U += c4_aa * (sr12 - sr6) - vsh_aa
                fac = c24_aa * (2.0 * sr12 - sr6) * inv_r2
                W += fac * r2
                dfx = fac * dx; dfy = fac * dy; dfz = fac * dz
                fxi += dfx; fyi += dfy; fzi += dfz
                fx[j] -= dfx; fy[j] -= dfy; fz[j] -= dfz
        fx[i] = fxi; fy[i] = fyi; fz[i] = fzi

    # A-B pairs
    c4_ab = 4.0 * eps_ab
    c24_ab = 24.0 * eps_ab
    for i in range(nA):
        xi = px[i]; yi = py[i]; zi = pz[i]
        fxi = fx[i]; fyi = fy[i]; fzi = fz[i]
        s0 = off_ab[i]; s1 = off_ab[i + 1]
        for k in range(s0, s1):
            j = nb_ab[k]
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rc2_ab:
                inv_r2 = 1.0 / r2
                sr2 = sig2_ab * inv_r2
                sr6 = sr2 * sr2 * sr2
                sr12 = sr6 * sr6
                U += c4_ab * (sr12 - sr6) - vsh_ab
                fac = c24_ab * (2.0 * sr12 - sr6) * inv_r2
                W += fac * r2
                dfx = fac * dx; dfy = fac * dy; dfz = fac * dz
                fxi += dfx; fyi += dfy; fzi += dfz
                fx[j] -= dfx; fy[j] -= dfy; fz[j] -= dfz
        fx[i] = fxi; fy[i] = fyi; fz[i] = fzi

    # B-B pairs
    c4_bb = 4.0 * eps_bb
    c24_bb = 24.0 * eps_bb
    nB = N - nA
    for ii in range(nB):
        i = nA + ii
        xi = px[i]; yi = py[i]; zi = pz[i]
        fxi = fx[i]; fyi = fy[i]; fzi = fz[i]
        s0 = off_bb[ii]; s1 = off_bb[ii + 1]
        for k in range(s0, s1):
            j = nb_bb[k]
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rc2_bb:
                inv_r2 = 1.0 / r2
                sr2 = sig2_bb * inv_r2
                sr6 = sr2 * sr2 * sr2
                sr12 = sr6 * sr6
                U += c4_bb * (sr12 - sr6) - vsh_bb
                fac = c24_bb * (2.0 * sr12 - sr6) * inv_r2
                W += fac * r2
                dfx = fac * dx; dfy = fac * dy; dfz = fac * dz
                fxi += dfx; fyi += dfy; fzi += dfz
                fx[j] -= dfx; fy[j] -= dfy; fz[j] -= dfz
        fx[i] = fxi; fy[i] = fyi; fz[i] = fzi

    return U, W / 3.0


@njit(cache=True, boundscheck=False)
def _rng_u01(rng_state):
    st = rng_state[0]
    st ^= st >> np.uint64(12)
    st ^= st << np.uint64(25)
    st ^= st >> np.uint64(27)
    rng_state[0] = st
    return (float(st * np.uint64(2685821657736338717)) + 0.5) / 18446744073709551616.0


@njit(cache=True, boundscheck=False)
def _rng_normal(rng_state):
    u1 = _rng_u01(rng_state)
    u2 = _rng_u01(rng_state)
    return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)


@njit(cache=True, boundscheck=False)
def _rng_gamma_mt(shape, rng_state):
    """Exact Marsaglia-Tsang Gamma(shape, 1) draw for shape >= 1."""
    d = shape - 1.0 / 3.0
    c = 1.0 / math.sqrt(9.0 * d)
    while True:
        x = _rng_normal(rng_state)
        v = 1.0 + c * x
        if v <= 0.0:
            continue
        v3 = v * v * v
        u = _rng_u01(rng_state)
        if u < 1.0 - 0.0331 * (x * x) * (x * x):
            return d * v3
        if math.log(u) < 0.5 * x * x + d * (1.0 - v3 + math.log(v3)):
            return d * v3


@njit(cache=True, boundscheck=False, error_model='numpy')
def compute_forces_only_csr(px, py, pz, fx, fy, fz, nA, L,
                            off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                            sig2_aa, sig2_ab, sig2_bb, eps_aa, eps_ab, eps_bb,
                            rc2_aa, rc2_ab, rc2_bb,
                            bx, by, bz, dfx_b, dfy_b, dfz_b):
    """Exact IEEE-754 double-precision forces (split gather/SIMD/scatter, no U/W overhead)."""
    N = px.shape[0]
    invL = 1.0 / L
    for i in range(N):
        fx[i] = 0.0
        fy[i] = 0.0
        fz[i] = 0.0

    # A-A pairs
    c24 = 24.0 * eps_aa
    for i in range(nA):
        s0 = off_aa[i]
        m = off_aa[i + 1] - s0
        if m == 0:
            continue
        xi = px[i]; yi = py[i]; zi = pz[i]
        for u in range(m):
            j = nb_aa[s0 + u]
            bx[u] = xi - px[j]; by[u] = yi - py[j]; bz[u] = zi - pz[j]
        for u in range(m):
            dx = bx[u]; dy = by[u]; dz = bz[u]
            dx -= L * np.rint(dx * invL)
            dy -= L * np.rint(dy * invL)
            dz -= L * np.rint(dz * invL)
            r2 = dx * dx + dy * dy + dz * dz
            inv_r2 = (1.0 / r2) if r2 < rc2_aa else 0.0
            sr2 = sig2_aa * inv_r2
            sr6 = sr2 * sr2 * sr2
            fac = c24 * sr6 * (2.0 * sr6 - 1.0) * inv_r2
            dfx_b[u] = fac * dx; dfy_b[u] = fac * dy; dfz_b[u] = fac * dz
        fxi = fx[i]; fyi = fy[i]; fzi = fz[i]
        for u in range(m):
            j = nb_aa[s0 + u]
            tx = dfx_b[u]; ty = dfy_b[u]; tz = dfz_b[u]
            fxi += tx; fyi += ty; fzi += tz
            fx[j] -= tx; fy[j] -= ty; fz[j] -= tz
        fx[i] = fxi; fy[i] = fyi; fz[i] = fzi

    # A-B pairs
    c24 = 24.0 * eps_ab
    for i in range(nA):
        s0 = off_ab[i]
        m = off_ab[i + 1] - s0
        if m == 0:
            continue
        xi = px[i]; yi = py[i]; zi = pz[i]
        for u in range(m):
            j = nb_ab[s0 + u]
            bx[u] = xi - px[j]; by[u] = yi - py[j]; bz[u] = zi - pz[j]
        for u in range(m):
            dx = bx[u]; dy = by[u]; dz = bz[u]
            dx -= L * np.rint(dx * invL)
            dy -= L * np.rint(dy * invL)
            dz -= L * np.rint(dz * invL)
            r2 = dx * dx + dy * dy + dz * dz
            inv_r2 = (1.0 / r2) if r2 < rc2_ab else 0.0
            sr2 = sig2_ab * inv_r2
            sr6 = sr2 * sr2 * sr2
            fac = c24 * sr6 * (2.0 * sr6 - 1.0) * inv_r2
            dfx_b[u] = fac * dx; dfy_b[u] = fac * dy; dfz_b[u] = fac * dz
        fxi = fx[i]; fyi = fy[i]; fzi = fz[i]
        for u in range(m):
            j = nb_ab[s0 + u]
            tx = dfx_b[u]; ty = dfy_b[u]; tz = dfz_b[u]
            fxi += tx; fyi += ty; fzi += tz
            fx[j] -= tx; fy[j] -= ty; fz[j] -= tz
        fx[i] = fxi; fy[i] = fyi; fz[i] = fzi

    # B-B pairs
    c24 = 24.0 * eps_bb
    nB = N - nA
    for ii in range(nB):
        i = nA + ii
        s0 = off_bb[ii]
        m = off_bb[ii + 1] - s0
        if m == 0:
            continue
        xi = px[i]; yi = py[i]; zi = pz[i]
        for u in range(m):
            j = nb_bb[s0 + u]
            bx[u] = xi - px[j]; by[u] = yi - py[j]; bz[u] = zi - pz[j]
        for u in range(m):
            dx = bx[u]; dy = by[u]; dz = bz[u]
            dx -= L * np.rint(dx * invL)
            dy -= L * np.rint(dy * invL)
            dz -= L * np.rint(dz * invL)
            r2 = dx * dx + dy * dy + dz * dz
            inv_r2 = (1.0 / r2) if r2 < rc2_bb else 0.0
            sr2 = sig2_bb * inv_r2
            sr6 = sr2 * sr2 * sr2
            fac = c24 * sr6 * (2.0 * sr6 - 1.0) * inv_r2
            dfx_b[u] = fac * dx; dfy_b[u] = fac * dy; dfz_b[u] = fac * dz
        fxi = fx[i]; fyi = fy[i]; fzi = fz[i]
        for u in range(m):
            j = nb_bb[s0 + u]
            tx = dfx_b[u]; ty = dfy_b[u]; tz = dfz_b[u]
            fxi += tx; fyi += ty; fzi += tz
            fx[j] -= tx; fy[j] -= ty; fz[j] -= tz
        fx[i] = fxi; fy[i] = fyi; fz[i] = fzi


@njit(cache=True, boundscheck=False)
def run_csvr_nvt_steps(px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz,
                       rx, ry, rz, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                       nA, L, dt, n_steps, T_start, T_end, tau_T,
                       sig2_aa, sig2_ab, sig2_bb, eps_aa, eps_ab, eps_bb,
                       rc2_aa, rc2_ab, rc2_bb, vsh_aa, vsh_ab, vsh_bb,
                       rl2_aa, rl2_ab, rl2_bb, skin, rng_state):
    """Exact canonical Bussi-Donadio-Parrinello CSVR NVT thermostat with Velocity Verlet."""
    N = px.shape[0]
    Nf = 3 * (N - 1)
    half_skin2 = (0.5 * skin) ** 2
    c_csvr = math.exp(-dt / tau_T)
    inv_nm1 = 1.0 / max(1, n_steps - 1)
    U = 0.0
    W = 0.0
    bx = np.empty(N, dtype=np.float64)
    by = np.empty(N, dtype=np.float64)
    bz = np.empty(N, dtype=np.float64)
    dfx_b = np.empty(N, dtype=np.float64)
    dfy_b = np.empty(N, dtype=np.float64)
    dfz_b = np.empty(N, dtype=np.float64)

    for step in range(n_steps):
        Tc = T_start + (T_end - T_start) * (step * inv_nm1)
        # Velocity-Verlet half-kick + drift
        for i in range(N):
            vx[i] += 0.5 * dt * fx[i]
            vy[i] += 0.5 * dt * fy[i]
            vz[i] += 0.5 * dt * fz[i]
            px[i] += dt * vx[i]
            py[i] += dt * vy[i]
            pz[i] += dt * vz[i]
        if max_disp_sq_soa(px, py, pz, rx, ry, rz) > half_skin2:
            wrap_pos_soa(px, py, pz, ix, iy, iz, L)
            for i in range(N):
                rx[i] = px[i]; ry[i] = py[i]; rz[i] = pz[i]
            off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = build_csr_nbl(
                px, py, pz, nA, L, rl2_aa, rl2_ab, rl2_bb
            )
        if step == n_steps - 1:
            U, W = compute_forces_csr(
                px, py, pz, fx, fy, fz, nA, L,
                off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                sig2_aa, sig2_ab, sig2_bb, eps_aa, eps_ab, eps_bb,
                rc2_aa, rc2_ab, rc2_bb, vsh_aa, vsh_ab, vsh_bb
            )
        else:
            compute_forces_only_csr(
                px, py, pz, fx, fy, fz, nA, L,
                off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                sig2_aa, sig2_ab, sig2_bb, eps_aa, eps_ab, eps_bb,
                rc2_aa, rc2_ab, rc2_bb,
                bx, by, bz, dfx_b, dfy_b, dfz_b
            )
        # Half-kick + compute K
        K = 0.0
        for i in range(N):
            vx[i] += 0.5 * dt * fx[i]
            vy[i] += 0.5 * dt * fy[i]
            vz[i] += 0.5 * dt * fz[i]
            K += vx[i] * vx[i] + vy[i] * vy[i] + vz[i] * vz[i]
        K *= 0.5
        # Exact CSVR stochastic kinetic-energy rescaling (preserves COM momentum = 0)
        if K > 1e-18:
            K_bar = 0.5 * Nf * Tc
            R1 = _rng_normal(rng_state)
            S_chi = 2.0 * _rng_gamma_mt(0.5 * (Nf - 1), rng_state)
            K_new = (K + (1.0 - c_csvr) * ((K_bar / Nf) * (R1 * R1 + S_chi) - K)
                     + 2.0 * R1 * math.sqrt(c_csvr * (1.0 - c_csvr) * K_bar * K / Nf))
            if K_new < 1e-18:
                K_new = 1e-18
            alpha = math.sqrt(K_new / K)
            for i in range(N):
                vx[i] *= alpha
                vy[i] *= alpha
                vz[i] *= alpha
    K = 0.0
    for i in range(N):
        K += vx[i] * vx[i] + vy[i] * vy[i] + vz[i] * vz[i]
    K *= 0.5
    return U, W, K, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb


@njit(cache=True, boundscheck=False)
def run_nve_csr_steps(px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz,
                      rx, ry, rz, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                      nA, L, dt, n_steps,
                      sig2_aa, sig2_ab, sig2_bb, eps_aa, eps_ab, eps_bb,
                      rc2_aa, rc2_ab, rc2_bb, vsh_aa, vsh_ab, vsh_bb,
                      rl2_aa, rl2_ab, rl2_bb, skin):
    """Exact pure Newtonian Velocity-Verlet NVE integration."""
    N = px.shape[0]
    half_skin2 = (0.5 * skin) ** 2
    U = 0.0
    W = 0.0
    bx = np.empty(N, dtype=np.float64)
    by = np.empty(N, dtype=np.float64)
    bz = np.empty(N, dtype=np.float64)
    dfx_b = np.empty(N, dtype=np.float64)
    dfy_b = np.empty(N, dtype=np.float64)
    dfz_b = np.empty(N, dtype=np.float64)
    for step in range(n_steps):
        for i in range(N):
            vx[i] += 0.5 * dt * fx[i]
            vy[i] += 0.5 * dt * fy[i]
            vz[i] += 0.5 * dt * fz[i]
            px[i] += dt * vx[i]
            py[i] += dt * vy[i]
            pz[i] += dt * vz[i]
        if max_disp_sq_soa(px, py, pz, rx, ry, rz) > half_skin2:
            wrap_pos_soa(px, py, pz, ix, iy, iz, L)
            for i in range(N):
                rx[i] = px[i]; ry[i] = py[i]; rz[i] = pz[i]
            off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = build_csr_nbl(
                px, py, pz, nA, L, rl2_aa, rl2_ab, rl2_bb
            )
        if step == n_steps - 1:
            U, W = compute_forces_csr(
                px, py, pz, fx, fy, fz, nA, L,
                off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                sig2_aa, sig2_ab, sig2_bb, eps_aa, eps_ab, eps_bb,
                rc2_aa, rc2_ab, rc2_bb, vsh_aa, vsh_ab, vsh_bb
            )
        else:
            compute_forces_only_csr(
                px, py, pz, fx, fy, fz, nA, L,
                off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                sig2_aa, sig2_ab, sig2_bb, eps_aa, eps_ab, eps_bb,
                rc2_aa, rc2_ab, rc2_bb,
                bx, by, bz, dfx_b, dfy_b, dfz_b
            )
        for i in range(N):
            vx[i] += 0.5 * dt * fx[i]
            vy[i] += 0.5 * dt * fy[i]
            vz[i] += 0.5 * dt * fz[i]
    K = 0.0
    for i in range(N):
        K += vx[i] * vx[i] + vy[i] * vy[i] + vz[i] * vz[i]
    K *= 0.5
    return U, W, K, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb


@njit(cache=True, boundscheck=False)
def compute_force_decomp_csr(px, py, pz, nA, L,
                             off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                             sig2_aa, sig2_ab, sig2_bb, eps_aa, eps_ab, eps_bb,
                             rm2_aa, rm2_ab, rm2_bb, rc2_aa, rc2_ab, rc2_bb):
    """Exact repulsive/attractive force decomposition & Laplacian (Omega0^2, T_conf, K_rep, K_att, K_crs)."""
    N = px.shape[0]
    nB = N - nA
    frx = np.zeros(N, dtype=np.float64); fry = np.zeros(N, dtype=np.float64); frz = np.zeros(N, dtype=np.float64)
    fax = np.zeros(N, dtype=np.float64); fay = np.zeros(N, dtype=np.float64); faz = np.zeros(N, dtype=np.float64)
    lap = np.zeros(N, dtype=np.float64)
    halfL = 0.5 * L

    # Helper macro unrolled for AA, AB, BB
    for i in range(nA):
        xi, yi, zi = px[i], py[i], pz[i]
        for k in range(off_aa[i], off_aa[i + 1]):
            j = nb_aa[k]
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rc2_aa:
                inv_r2 = 1.0 / r2
                sr2 = sig2_aa * inv_r2
                sr6 = sr2 * sr2 * sr2
                sr12 = sr6 * sr6
                fac = 24.0 * eps_aa * (2.0 * sr12 - sr6) * inv_r2
                lp = 4.0 * eps_aa * (132.0 * sr12 - 30.0 * sr6) * inv_r2
                lap[i] += lp; lap[j] += lp
                dfx = fac * dx; dfy = fac * dy; dfz = fac * dz
                if r2 <= rm2_aa:
                    frx[i] += dfx; fry[i] += dfy; frz[i] += dfz
                    frx[j] -= dfx; fry[j] -= dfy; frz[j] -= dfz
                else:
                    fax[i] += dfx; fay[i] += dfy; faz[i] += dfz
                    fax[j] -= dfx; fay[j] -= dfy; faz[j] -= dfz
        for k in range(off_ab[i], off_ab[i + 1]):
            j = nb_ab[k]
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rc2_ab:
                inv_r2 = 1.0 / r2
                sr2 = sig2_ab * inv_r2
                sr6 = sr2 * sr2 * sr2
                sr12 = sr6 * sr6
                fac = 24.0 * eps_ab * (2.0 * sr12 - sr6) * inv_r2
                lp = 4.0 * eps_ab * (132.0 * sr12 - 30.0 * sr6) * inv_r2
                lap[i] += lp; lap[j] += lp
                dfx = fac * dx; dfy = fac * dy; dfz = fac * dz
                if r2 <= rm2_ab:
                    frx[i] += dfx; fry[i] += dfy; frz[i] += dfz
                    frx[j] -= dfx; fry[j] -= dfy; frz[j] -= dfz
                else:
                    fax[i] += dfx; fay[i] += dfy; faz[i] += dfz
                    fax[j] -= dfx; fay[j] -= dfy; faz[j] -= dfz

    for ii in range(nB):
        i = nA + ii
        xi, yi, zi = px[i], py[i], pz[i]
        for k in range(off_bb[ii], off_bb[ii + 1]):
            j = nb_bb[k]
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rc2_bb:
                inv_r2 = 1.0 / r2
                sr2 = sig2_bb * inv_r2
                sr6 = sr2 * sr2 * sr2
                sr12 = sr6 * sr6
                fac = 24.0 * eps_bb * (2.0 * sr12 - sr6) * inv_r2
                lp = 4.0 * eps_bb * (132.0 * sr12 - 30.0 * sr6) * inv_r2
                lap[i] += lp; lap[j] += lp
                dfx = fac * dx; dfy = fac * dy; dfz = fac * dz
                if r2 <= rm2_bb:
                    frx[i] += dfx; fry[i] += dfy; frz[i] += dfz
                    frx[j] -= dfx; fry[j] -= dfy; frz[j] -= dfz
                else:
                    fax[i] += dfx; fay[i] += dfy; faz[i] += dfz
                    fax[j] -= dfx; fay[j] -= dfy; faz[j] -= dfz

    lapA = 0.0; lapB = 0.0; f2A = 0.0; f2B = 0.0
    frep2A = 0.0; fatt2A = 0.0; fcrsA = 0.0; fatt2B = 0.0
    for i in range(nA):
        ftx = frx[i] + fax[i]; fty = fry[i] + fay[i]; ftz = frz[i] + faz[i]
        lapA += lap[i]
        f2A += ftx * ftx + fty * fty + ftz * ftz
        frep2A += frx[i] * frx[i] + fry[i] * fry[i] + frz[i] * frz[i]
        fatt2A += fax[i] * fax[i] + fay[i] * fay[i] + faz[i] * faz[i]
        fcrsA += 2.0 * (frx[i] * fax[i] + fry[i] * fay[i] + frz[i] * faz[i])
    for i in range(nA, N):
        ftx = frx[i] + fax[i]; fty = fry[i] + fay[i]; ftz = frz[i] + faz[i]
        lapB += lap[i]
        f2B += ftx * ftx + fty * fty + ftz * ftz
        fatt2B += fax[i] * fax[i] + fay[i] * fay[i] + faz[i] * faz[i]
    return (lapA / nA, lapB / nB, f2A / nA, f2B / nB,
            frep2A / nA, fatt2A / nA, fcrsA / nA, fatt2B / nB)


@njit(cache=True, boundscheck=False)
def accumulate_rdf_soa(px, py, pz, nA, L, dr, histAA, histAB, histBB):
    N = px.shape[0]
    nbins = histAA.shape[0]
    rmax = nbins * dr
    rmax2 = rmax * rmax
    inv_dr = 1.0 / dr
    halfL = 0.5 * L
    for i in range(nA):
        xi, yi, zi = px[i], py[i], pz[i]
        for j in range(i + 1, nA):
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rmax2:
                b = int(math.sqrt(r2) * inv_dr)
                if b < nbins:
                    histAA[b] += 2
        for j in range(nA, N):
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rmax2:
                b = int(math.sqrt(r2) * inv_dr)
                if b < nbins:
                    histAB[b] += 1
    for i in range(nA, N - 1):
        xi, yi, zi = px[i], py[i], pz[i]
        for j in range(i + 1, N):
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rmax2:
                b = int(math.sqrt(r2) * inv_dr)
                if b < nbins:
                    histBB[b] += 2


@njit(cache=True, boundscheck=False)
def compute_structure_soa(px, py, pz, nA, qvecs, shell_id, sAA_acc, sAB_acc, sBB_acc, q_smax_cut):
    """Exact 3D partial static structure factors & single-snapshot max S(q) Bragg check."""
    N = px.shape[0]
    nQ = qvecs.shape[0]
    smax = 0.0
    qcut2 = q_smax_cut * q_smax_cut
    for k in range(nQ):
        qx, qy, qz = qvecs[k, 0], qvecs[k, 1], qvecs[k, 2]
        cA = 0.0; sA = 0.0
        for i in range(nA):
            ph = qx * px[i] + qy * py[i] + qz * pz[i]
            cA += math.cos(ph); sA += math.sin(ph)
        cB = 0.0; sB = 0.0
        for i in range(nA, N):
            ph = qx * px[i] + qy * py[i] + qz * pz[i]
            cB += math.cos(ph); sB += math.sin(ph)
        sh = shell_id[k]
        sAA_acc[sh] += (cA * cA + sA * sA) / N
        sAB_acc[sh] += (cA * cB + sA * sB) / N
        sBB_acc[sh] += (cB * cB + sB * sB) / N
        if qx * qx + qy * qy + qz * qz <= qcut2:
            ct = cA + cB; st = sA + sB
            stot = (ct * ct + st * st) / N
            if stot > smax:
                smax = stot
    return smax


@njit(cache=True, boundscheck=False)
def compute_diagnostics_soa(px, py, pz, nA, L, rho):
    """Compute Steinhardt Q6 (species A), chemical short-range order f_AB, and slab segregation b_slab."""
    N = px.shape[0]
    halfL = 0.5 * L
    rc_q6 = 1.4 * ((rho / 1.2) ** (-1.0 / 3.0))
    rc_q6_2 = rc_q6 * rc_q6
    rc_ab = 1.25 * ((rho / 1.2) ** (-1.0 / 3.0))
    rc_ab_2 = rc_ab * rc_ab

    n_bonds_A = 0
    re_sum = np.zeros(7, dtype=np.float64)
    im_sum = np.zeros(7, dtype=np.float64)

    for i in range(nA):
        xi, yi, zi = px[i], py[i], pz[i]
        for j in range(nA):
            if i == j:
                continue
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rc_q6_2 and r2 > 1e-12:
                n_bonds_A += 1
                inv_r = 1.0 / math.sqrt(r2)
                x = dz * inv_r
                s2 = max(0.0, 1.0 - x * x)
                s = math.sqrt(s2)
                phi = math.atan2(dy, dx)
                x2 = x * x; x4 = x2 * x2; x6 = x4 * x2
                s4 = s2 * s2; s6 = s4 * s2
                re_sum[0] += (231.0 * x6 - 315.0 * x4 + 105.0 * x2 - 5.0) / 16.0
                p1 = (21.0 / 8.0) * s * x * (33.0 * x4 - 30.0 * x2 + 5.0) / math.sqrt(42.0)
                p2 = (105.0 / 16.0) * s2 * (33.0 * x4 - 18.0 * x2 + 1.0) / math.sqrt(1680.0)
                p3 = (315.0 / 8.0) * s2 * s * x * (11.0 * x2 - 3.0) / math.sqrt(60480.0)
                p4 = (945.0 / 16.0) * s4 * (11.0 * x2 - 1.0) / math.sqrt(1814400.0)
                p5 = (10395.0 / 8.0) * s4 * s * x / math.sqrt(39916800.0)
                p6 = (10395.0 / 16.0) * s6 / math.sqrt(479001600.0)
                ps = (p1, p2, p3, p4, p5, p6)
                for m in range(1, 7):
                    pm = ps[m - 1]
                    re_sum[m] += pm * math.cos(m * phi)
                    im_sum[m] += pm * math.sin(m * phi)

    q6 = 0.0
    if n_bonds_A > 0:
        inv_nb = 1.0 / n_bonds_A
        acc = (re_sum[0] * inv_nb) ** 2
        for m in range(1, 7):
            acc += 2.0 * ((re_sum[m] * inv_nb) ** 2 + (im_sum[m] * inv_nb) ** 2)
        q6 = math.sqrt(acc)

    nB_nb_A = 0
    nB_nb_tot = 0
    for i in range(nA, N):
        xi, yi, zi = px[i], py[i], pz[i]
        for j in range(N):
            if i == j:
                continue
            dx = xi - px[j]
            if dx > halfL: dx -= L
            elif dx < -halfL: dx += L
            dy = yi - py[j]
            if dy > halfL: dy -= L
            elif dy < -halfL: dy += L
            dz = zi - pz[j]
            if dz > halfL: dz -= L
            elif dz < -halfL: dz += L
            r2 = dx * dx + dy * dy + dz * dz
            if r2 < rc_ab_2 and r2 > 1e-12:
                nB_nb_tot += 1
                if j < nA:
                    nB_nb_A += 1
    f_AB = (nB_nb_A / nB_nb_tot) if nB_nb_tot > 0 else 0.0

    # Slab segregation b_slab: 4 equal slabs along x, y, z -> max |f_B_slab - 0.2|
    n_slabs = 4
    b_slab = 0.0
    coords = (px, py, pz)
    for ax in range(3):
        arr = coords[ax]
        c_tot = np.zeros(n_slabs, dtype=np.int32)
        c_B = np.zeros(n_slabs, dtype=np.int32)
        for i in range(N):
            u = (arr[i] % L) / L
            s_idx = int(u * n_slabs)
            if s_idx >= n_slabs:
                s_idx = n_slabs - 1
            c_tot[s_idx] += 1
            if i >= nA:
                c_B[s_idx] += 1
        for s_idx in range(n_slabs):
            if c_tot[s_idx] > 0:
                dev = abs(c_B[s_idx] / c_tot[s_idx] - 0.2)
                if dev > b_slab:
                    b_slab = dev
    return q6, f_AB, b_slab


@njit(cache=True, boundscheck=False)
def compute_Fs_soa(tx, ty, tz, qvecs, lag_indices):
    """Exact self-intermediate scattering function F_s^A(q_peak, t)."""
    M = tx.shape[0]
    nA = tx.shape[1]
    nQ = qvecs.shape[0]
    nL = lag_indices.shape[0]
    Fs = np.zeros(nL, dtype=np.float64)
    for li in range(nL):
        lag = lag_indices[li]
        n_orig = M - lag
        if n_orig <= 0:
            Fs[li] = 0.0
            continue
        stride = max(1, n_orig // 200)
        acc = 0.0
        cnt = 0
        for o in range(0, n_orig, stride):
            t2 = o + lag
            for i in range(nA):
                dx = tx[t2, i] - tx[o, i]
                dy = ty[t2, i] - ty[o, i]
                dz = tz[t2, i] - tz[o, i]
                for k in range(nQ):
                    acc += math.cos(qvecs[k, 0] * dx + qvecs[k, 1] * dy + qvecs[k, 2] * dz)
            cnt += 1
        Fs[li] = acc / (cnt * nA * nQ)
    return Fs


def build_q_shells(L, q_max=18.0):
    dk = 2.0 * math.pi / L
    n_max = int(math.floor(q_max / dk))
    n2_map = {}
    for nx in range(-n_max, n_max + 1):
        for ny in range(-n_max, n_max + 1):
            for nz in range(-n_max, n_max + 1):
                n2 = nx * nx + ny * ny + nz * nz
                if n2 == 0:
                    continue
                if nx < 0 or (nx == 0 and ny < 0) or (nx == 0 and ny == 0 and nz < 0):
                    continue
                qm = dk * math.sqrt(n2)
                if qm <= q_max:
                    if n2 not in n2_map:
                        n2_map[n2] = []
                    n2_map[n2].append((nx * dk, ny * dk, nz * dk))
    rng = np.random.default_rng(12345)
    q_shells = []
    qvecs_list = []
    shell_ids = []
    shell_mult = []
    for s_idx, n2 in enumerate(sorted(n2_map.keys())):
        vecs = n2_map[n2]
        qm = dk * math.sqrt(n2)
        if qm > 12.0 and len(vecs) > 24:
            idx = rng.choice(len(vecs), size=24, replace=False)
            vecs = [vecs[ii] for ii in idx]
        q_shells.append(qm)
        shell_mult.append(len(vecs))
        for v in vecs:
            qvecs_list.append(v)
            shell_ids.append(s_idx)
    return (np.array(q_shells, dtype=np.float64),
            np.array(qvecs_list, dtype=np.float64),
            np.array(shell_ids, dtype=np.int32),
            np.array(shell_mult, dtype=np.float64))


def build_qpeak_vecs(L, rho):
    q_tgt = 7.25 * ((rho / 1.2) ** (1.0 / 3.0))
    dk = 2.0 * math.pi / L
    n_max = int(math.ceil((q_tgt + 0.5) / dk))
    vecs = []
    for dq_tol in (0.12, 0.20, 0.35):
        vecs = []
        for nx in range(-n_max, n_max + 1):
            for ny in range(-n_max, n_max + 1):
                for nz in range(-n_max, n_max + 1):
                    if nx < 0 or (nx == 0 and ny < 0) or (nx == 0 and ny == 0 and nz <= 0):
                        continue
                    qm = dk * math.sqrt(nx * nx + ny * ny + nz * nz)
                    if abs(qm - q_tgt) <= dq_tol:
                        vecs.append((nx * dk, ny * dk, nz * dk))
        if len(vecs) >= 24:
            break
    vecs = np.array(vecs, dtype=np.float64)
    if len(vecs) > 48:
        rng = np.random.default_rng(777)
        vecs = vecs[rng.choice(len(vecs), size=48, replace=False)]
    q_actual = float(np.mean(np.linalg.norm(vecs, axis=1)))
    return vecs, q_actual


def init_fcc_soa(N, rho, seed):
    """Initialize FCC coordinates shuffled randomly so 0..nA-1 are species A and nA..N-1 are B."""
    L = (N / rho) ** (1.0 / 3.0)
    rng = np.random.default_rng(seed)
    m_side = int(math.ceil((N / 4.0) ** (1.0 / 3.0)))
    basis = np.array([[0.0, 0.0, 0.0], [0.5, 0.5, 0.0], [0.5, 0.0, 0.5], [0.0, 0.5, 0.5]])
    pts = []
    for ix in range(m_side):
        for iy in range(m_side):
            for iz in range(m_side):
                for b in basis:
                    pts.append((np.array([ix, iy, iz]) + b) * (L / m_side))
    pos = np.array(pts[:N], dtype=np.float64)
    rng.shuffle(pos, axis=0)
    nA = int(round(0.8 * N))
    return (np.ascontiguousarray(pos[:, 0]),
            np.ascontiguousarray(pos[:, 1]),
            np.ascontiguousarray(pos[:, 2]),
            nA, L)


def build_log_lags(n_frames):
    lags = list(range(0, min(n_frames, 32)))
    cur = 32.0
    while int(cur) < n_frames:
        iv = int(round(cur))
        if iv > lags[-1] and iv < n_frames:
            lags.append(iv)
        cur *= 1.08
    if n_frames - 1 not in lags and n_frames > 1:
        lags.append(n_frames - 1)
    return np.array(lags, dtype=np.int32)


def extract_tau_alpha(t_lags, Fs):
    tgt = math.exp(-1.0)
    for k in range(len(Fs) - 1):
        if Fs[k] >= tgt and Fs[k + 1] < tgt:
            y0 = math.log(max(Fs[k], 1e-12))
            y1 = math.log(max(Fs[k + 1], 1e-12))
            return float(t_lags[k] + (t_lags[k + 1] - t_lags[k]) * ((y0 + 1.0) / (y0 - y1)))
    return float("nan")


if __name__ == "__main__":
    N, rho, T, dt = 600, 1.20, 0.50, 0.005
    for model in ("LJ", "WCA"):
        px, py, pz, nA, L = init_fcc_soa(N, rho, 42)
        ix = np.zeros(N, dtype=np.int64); iy = np.zeros(N, dtype=np.int64); iz = np.zeros(N, dtype=np.int64)
        rng = np.random.default_rng(1)
        vx = rng.normal(0.0, math.sqrt(2.0), N); vx -= np.mean(vx)
        vy = rng.normal(0.0, math.sqrt(2.0), N); vy -= np.mean(vy)
        vz = rng.normal(0.0, math.sqrt(2.0), N); vz -= np.mean(vz)
        fx = np.zeros(N); fy = np.zeros(N); fz = np.zeros(N)
        (s2aa, s2ab, s2bb, eaa, eab, ebb, rm2aa, rm2ab, rm2bb,
         rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, _, skin) = make_potential_params(model)
        wrap_pos_soa(px, py, pz, ix, iy, iz, L)
        rx, ry, rz = px.copy(), py.copy(), pz.copy()
        off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = build_csr_nbl(px, py, pz, nA, L, rl2aa, rl2ab, rl2bb)
        compute_forces_csr(px, py, pz, fx, fy, fz, nA, L,
                           off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                           s2aa, s2ab, s2bb, eaa, eab, ebb, rc2aa, rc2ab, rc2bb, vaa, vab, vbb)
        st = np.array([987654321], dtype=np.uint64)
        # Warmup NVT + NVE
        U, W, K, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_csvr_nvt_steps(
            px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
            off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, 2000, 3.0, T, 0.5,
            s2aa, s2ab, s2bb, eaa, eab, ebb, rc2aa, rc2ab, rc2bb, vaa, vab, vbb,
            rl2aa, rl2ab, rl2bb, skin, st
        )
        # Brute-force check
        pos_m = np.column_stack([px, py, pz])
        types_m = np.zeros(N, dtype=np.int32); types_m[nA:] = 1
        diff = pos_m[:, None, :] - pos_m[None, :, :]
        diff -= L * np.round(diff / L)
        r2 = np.sum(diff ** 2, axis=-1); np.fill_diagonal(r2, 1e9)
        s2_m = (SIGMA_MAT ** 2)[types_m[:, None], types_m[None, :]]
        e_m = EPS_MAT[types_m[:, None], types_m[None, :]]
        rc_mat = (2.5 * SIGMA_MAT) if model == "LJ" else ((2.0 ** (1.0 / 6.0)) * SIGMA_MAT)
        rc2_m = (rc_mat ** 2)[types_m[:, None], types_m[None, :]]
        src6 = (SIGMA_MAT / rc_mat) ** 6
        vs_m = (4.0 * EPS_MAT * (src6 * src6 - src6))[types_m[:, None], types_m[None, :]]
        mk = r2 < rc2_m; ir2 = np.where(mk, 1.0 / r2, 0.0)
        sr6 = (s2_m * ir2) ** 3; sr12 = sr6 * sr6
        U_bf = 0.5 * float(np.sum(np.where(mk, 4.0 * e_m * (sr12 - sr6) - vs_m, 0.0)))
        F_bf = np.sum(np.where(mk, 24.0 * e_m * (2.0 * sr12 - sr6) * ir2, 0.0)[:, :, None] * diff, axis=1)
        f_err = float(np.max(np.abs(np.column_stack([fx, fy, fz]) - F_bf)))
        assert abs(U - U_bf) < 1e-10 * max(1.0, abs(U_bf)) and f_err < 1e-11

        # Timed benchmark: 10,000 CSVR NVT steps and 10,000 NVE steps
        t0 = time.time()
        U, W, K, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_csvr_nvt_steps(
            px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
            off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, 10000, T, T, 0.5,
            s2aa, s2ab, s2bb, eaa, eab, ebb, rc2aa, rc2ab, rc2bb, vaa, vab, vbb,
            rl2aa, rl2ab, rl2bb, skin, st
        )
        t_nvt = time.time() - t0
        # Launch NVE
        vx -= np.mean(vx); vy -= np.mean(vy); vz -= np.mean(vz)
        K0 = 0.5 * float(np.sum(vx*vx + vy*vy + vz*vz))
        sc = math.sqrt(1.5 * (N - 1) * T / K0)
        vx *= sc; vy *= sc; vz *= sc
        U0, _ = compute_forces_csr(px, py, pz, fx, fy, fz, nA, L,
                                   off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                                   s2aa, s2ab, s2bb, eaa, eab, ebb, rc2aa, rc2ab, rc2bb, vaa, vab, vbb)
        E0 = U0 + 0.5 * float(np.sum(vx*vx + vy*vy + vz*vz))
        # Warmup NVE compile
        run_nve_csr_steps(px.copy(), py.copy(), pz.copy(), ix.copy(), iy.copy(), iz.copy(),
                          vx.copy(), vy.copy(), vz.copy(), fx.copy(), fy.copy(), fz.copy(),
                          rx.copy(), ry.copy(), rz.copy(), off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb,
                          nA, L, dt, 10, s2aa, s2ab, s2bb, eaa, eab, ebb,
                          rc2aa, rc2ab, rc2bb, vaa, vab, vbb, rl2aa, rl2ab, rl2bb, skin)
        t0 = time.time()
        U1, W1, K1, off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb = run_nve_csr_steps(
            px, py, pz, ix, iy, iz, vx, vy, vz, fx, fy, fz, rx, ry, rz,
            off_aa, nb_aa, off_ab, nb_ab, off_bb, nb_bb, nA, L, dt, 10000,
            s2aa, s2ab, s2bb, eaa, eab, ebb, rc2aa, rc2ab, rc2bb, vaa, vab, vbb,
            rl2aa, rl2ab, rl2bb, skin
        )
        t_nve = time.time() - t0
        E1 = U1 + K1
        print(f"{model:3s} N={N}: 10k NVT={t_nvt:.3f}s ({10000/t_nvt:.0f}/s) | "
              f"10k NVE={t_nve:.3f}s ({10000/t_nve:.0f}/s) | F_err={f_err:.1e} | E_drift={abs(E1-E0)/abs(E0):.2e}")
