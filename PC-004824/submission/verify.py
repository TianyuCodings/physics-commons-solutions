#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-004824 (PC-4824):
Selection of current-sheet sites in complex three-dimensional magnetic fields.

Uses ONLY Python 3 standard library, numpy, and scipy (no numba, no network, no external files).
Reproduces every analytical identity, benchmark table, resolution-independence check,
and representative coronal ensemble fraction reported in SOLUTION.md.
"""
import time
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import label as cc_label
from scipy.stats import pearsonr, spearmanr


# ==============================================================================
# Core Exact Continuous Coronal Magnetic Field & Topology Engine
# ==============================================================================
class MCTField:
    """Exact analytic current-free coronal magnetic field above z=0 (submerged monopoles + B_ext):
       B(x) = sum_a (q_a / 2pi) (x - r_a) / |x - r_a|^3 + B_ext, with r_{a,z} < 0.
    Satisfies div B = 0 and curl B = 0 identically everywhere in z >= 0.
    """
    def __init__(self, charges, B_ext=(0.0, 0.0, 0.0)):
        self.q = np.array([c[0] for c in charges], dtype=float)
        self.pos = np.array([[c[1], c[2], c[3]] for c in charges], dtype=float)
        self.B_ext = np.array(B_ext, dtype=float)
        self.c = self.q / (2.0 * np.pi)

    def chi(self, pts):
        pts = np.asarray(pts, dtype=float)
        orig = pts.shape[:-1]
        P = pts.reshape(-1, 3)
        d = P[:, None, :] - self.pos[None, :, :]
        r = np.sqrt(np.sum(d * d, axis=-1))
        out = P @ self.B_ext - np.sum(self.c[None, :] / r, axis=-1)
        return out.reshape(orig)

    def B(self, pts):
        pts = np.asarray(pts, dtype=float)
        orig = pts.shape
        P = pts.reshape(-1, 3)
        d = P[:, None, :] - self.pos[None, :, :]
        r2 = np.sum(d * d, axis=-1, keepdims=True)
        inv_r3 = 1.0 / (r2 * np.sqrt(r2))
        out = self.B_ext[None, :] + np.sum(self.c[None, :, None] * d * inv_r3, axis=1)
        return out.reshape(orig)

    def B_and_gradB_batch(self, pts):
        P = np.asarray(pts, dtype=float).reshape(-1, 3)
        d = P[:, None, :] - self.pos[None, :, :]
        r2 = np.sum(d * d, axis=-1)
        r = np.sqrt(r2)
        inv_r3 = self.c[None, :] / (r2 * r)
        inv_r5 = inv_r3 / r2
        B = self.B_ext[None, :] + np.einsum('nm,nmi->ni', inv_r3, d)
        sum_r3 = np.sum(inv_r3, axis=1)
        G = sum_r3[:, None, None] * np.eye(3)[None, :, :] - 3.0 * np.einsum('nm,nmi,nmj->nij', inv_r5, d, d)
        return B, G


def find_nulls_grid_poincare(field, bounds, Nx, Ny, Nz):
    """Exact discrete Poincare-Hopf topological degree null finder on an Nx x Ny x Nz grid."""
    xs = np.linspace(bounds[0][0], bounds[0][1], Nx + 1)
    ys = np.linspace(bounds[1][0], bounds[1][1], Ny + 1)
    zs = np.linspace(bounds[2][0], bounds[2][1], Nz + 1)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij')
    B = field.B(np.stack([X, Y, Z], axis=-1))
    Bhat = B / np.maximum(np.linalg.norm(B, axis=-1, keepdims=True), 1e-18)

    def tri_omega(a, b, c):
        num = np.sum(a * np.cross(b, c), axis=-1)
        den = 1.0 + np.sum(a * b, axis=-1) + np.sum(b * c, axis=-1) + np.sum(c * a, axis=-1)
        return 2.0 * np.arctan2(num, den)

    c000 = Bhat[:-1, :-1, :-1]; c100 = Bhat[1:, :-1, :-1]
    c010 = Bhat[:-1, 1:, :-1];  c110 = Bhat[1:, 1:, :-1]
    c001 = Bhat[:-1, :-1, 1:];  c101 = Bhat[1:, :-1, 1:]
    c011 = Bhat[:-1, 1:, 1:];   c111 = Bhat[1:, 1:, 1:]

    omega = (
        tri_omega(c000, c010, c110) + tri_omega(c000, c110, c100) +
        tri_omega(c001, c101, c111) + tri_omega(c001, c111, c011) +
        tri_omega(c000, c100, c101) + tri_omega(c000, c101, c001) +
        tri_omega(c010, c011, c111) + tri_omega(c010, c111, c110) +
        tri_omega(c000, c001, c011) + tri_omega(c000, c011, c010) +
        tri_omega(c100, c110, c111) + tri_omega(c100, c111, c101)
    )
    deg = np.rint(omega / (4.0 * np.pi)).astype(int)
    ii, jj, kk = np.where(deg != 0)
    xc = 0.5 * (xs[:-1] + xs[1:]); yc = 0.5 * (ys[:-1] + ys[1:]); zc = 0.5 * (zs[:-1] + zs[1:])
    return [(np.array([xc[i], yc[j], zc[k]]), int(deg[i, j, k])) for i, j, k in zip(ii, jj, kk)]


def find_nulls_exact(field, bounds, n_grid=11, tol=1e-11, extra_seeds=None):
    """Vectorized multi-start damped Newton-Raphson continuous null finder (|B| < tol)."""
    xs = np.linspace(bounds[0][0], bounds[0][1], n_grid)
    ys = np.linspace(bounds[1][0], bounds[1][1], n_grid)
    zs = np.linspace(bounds[2][0], bounds[2][1], n_grid)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij')
    pts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=-1)
    if extra_seeds is not None and len(extra_seeds) > 0:
        pts = np.vstack([pts, np.asarray(extra_seeds, dtype=float)])
    active = np.ones(len(pts), dtype=bool)
    for _ in range(35):
        idx = np.where(active)[0]
        if len(idx) == 0:
            break
        B, G = field.B_and_gradB_batch(pts[idx])
        bn = np.linalg.norm(B, axis=-1)
        still = bn >= tol
        idx = idx[still]
        if len(idx) == 0:
            break
        B = B[still]; G = G[still]
        reg = 1e-14 * np.eye(3)[None, :, :]
        dx = -np.linalg.solve(G + reg, B[..., None])[..., 0]
        sn = np.linalg.norm(dx, axis=-1, keepdims=True)
        pts[idx] += dx * np.minimum(1.0, 0.25 / np.maximum(sn, 1e-15))
        oob = (
            (pts[idx, 0] < bounds[0][0] - 0.4) | (pts[idx, 0] > bounds[0][1] + 0.4) |
            (pts[idx, 1] < bounds[1][0] - 0.4) | (pts[idx, 1] > bounds[1][1] + 0.4) |
            (pts[idx, 2] < bounds[2][0] - 0.1) | (pts[idx, 2] > bounds[2][1] + 0.4)
        )
        active[idx[oob]] = False

    B_fin, G_fin = field.B_and_gradB_batch(pts)
    bn_fin = np.linalg.norm(B_fin, axis=-1)
    in_box = (
        (bn_fin < tol) &
        (pts[:, 0] >= bounds[0][0]) & (pts[:, 0] <= bounds[0][1]) &
        (pts[:, 1] >= bounds[1][0]) & (pts[:, 1] <= bounds[1][1]) &
        (pts[:, 2] >= bounds[2][0]) & (pts[:, 2] <= bounds[2][1])
    )
    nulls = []
    for x, G in zip(pts[in_box], G_fin[in_box]):
        if all(np.linalg.norm(x - n['pos']) > 1e-4 for n in nulls):
            vals, vecs = np.linalg.eigh(G)
            pos_i = np.where(vals > 0)[0]
            neg_i = np.where(vals < 0)[0]
            if len(pos_i) == 2 and len(neg_i) == 1:
                sign = +1; sp_i = neg_i[0]; fan_i = pos_i
            elif len(neg_i) == 2 and len(pos_i) == 1:
                sign = -1; sp_i = pos_i[0]; fan_i = neg_i
            else:
                continue
            nulls.append({
                'pos': x.copy(), 'sign': sign, 'eigvals': vals.copy(),
                'spine_dir': vecs[:, sp_i].copy(), 'fan_dirs': vecs[:, fan_i].copy(),
                'spectral_radius': float(np.max(np.abs(vals)))
            })
    nulls.sort(key=lambda n: (round(n['pos'][0], 4), round(n['pos'][1], 4), round(n['pos'][2], 4)))
    return nulls


def trace_lines_batch(field, x0_arr, directions, ds=0.02, max_steps=340,
                      bounds=((-3.0, 3.0), (-3.0, 3.0), (0.0, 3.0)), store_traj=False):
    x = np.array(x0_arr, dtype=float).copy()
    N = len(x)
    dirs = np.broadcast_to(np.asarray(directions, dtype=float), (N,)).copy()
    active = np.ones(N, dtype=bool)
    status = np.zeros(N, dtype=int)
    traj = [x.copy()] if store_traj else None
    for _ in range(max_steps):
        idx = np.where(active)[0]
        if len(idx) == 0:
            break
        px = x[idx]
        b1 = field.B(px)
        bn1 = np.linalg.norm(b1, axis=-1)
        is_null = bn1 < 1e-8
        if np.any(is_null):
            status[idx[is_null]] = 4; active[idx[is_null]] = False
            idx = idx[~is_null]; px = px[~is_null]; b1 = b1[~is_null]; bn1 = bn1[~is_null]
            if len(idx) == 0:
                break
        k1 = (dirs[idx] / bn1)[:, None] * b1
        xm = px + 0.5 * ds * k1
        b2 = field.B(xm)
        bn2 = np.linalg.norm(b2, axis=-1)
        k2 = (dirs[idx] / np.maximum(bn2, 1e-12))[:, None] * b2
        x_new = px + ds * k2
        hit_bot = (x_new[:, 2] <= 0.0) & (px[:, 2] > 0.0)
        hit_top = (x_new[:, 2] >= bounds[2][1]) & (~hit_bot)
        hit_side = (
            (x_new[:, 0] < bounds[0][0]) | (x_new[:, 0] > bounds[0][1]) |
            (x_new[:, 1] < bounds[1][0]) | (x_new[:, 1] > bounds[1][1])
        ) & (~hit_bot) & (~hit_top)
        if np.any(hit_bot):
            f = px[hit_bot, 2] / np.maximum(px[hit_bot, 2] - x_new[hit_bot, 2], 1e-15)
            x_new[hit_bot] = px[hit_bot] + f[:, None] * (x_new[hit_bot] - px[hit_bot])
            x_new[hit_bot, 2] = 0.0
            status[idx[hit_bot]] = 1; active[idx[hit_bot]] = False
        if np.any(hit_top):
            f = (bounds[2][1] - px[hit_top, 2]) / np.maximum(x_new[hit_top, 2] - px[hit_top, 2], 1e-15)
            x_new[hit_top] = px[hit_top] + f[:, None] * (x_new[hit_top] - px[hit_top])
            status[idx[hit_top]] = 2; active[idx[hit_top]] = False
        if np.any(hit_side):
            status[idx[hit_side]] = 3; active[idx[hit_side]] = False
        x[idx] = x_new
        if store_traj:
            traj.append(x.copy())
    return x, status, (np.stack(traj, axis=0) if store_traj else None)


def find_separators_exact(field, nulls, bounds=((-2.8, 2.8), (-2.8, 2.8), (0.0, 2.8)), n_angles=120):
    pos_nulls = [(i, n) for i, n in enumerate(nulls) if n['sign'] == +1]
    neg_nulls = [(i, n) for i, n in enumerate(nulls) if n['sign'] == -1]
    if not pos_nulls or not neg_nulls:
        return []
    separators = []
    eps_r = 0.015
    thetas = np.linspace(0.0, 2.0 * np.pi, n_angles, endpoint=False)
    for ip, np_info in pos_nulls:
        e1 = np_info['fan_dirs'][:, 0]; e2 = np_info['fan_dirs'][:, 1]
        seeds = np_info['pos'][None, :] + eps_r * (np.cos(thetas)[:, None] * e1[None, :] + np.sin(thetas)[:, None] * e2[None, :])
        _, _, traj = trace_lines_batch(field, seeds, +1.0, ds=0.02, max_steps=340, bounds=bounds, store_traj=True)
        for ineg, nn_info in neg_nulls:
            dists = np.linalg.norm(traj - nn_info['pos'][None, None, :], axis=-1)
            min_d = np.min(dists, axis=0)
            min_d[seeds[:, 2] < 1e-4] = 1e9
            for k in range(n_angles):
                km = (k - 1) % n_angles; kp = (k + 1) % n_angles
                if min_d[k] <= min_d[km] and min_d[k] <= min_d[kp] and min_d[k] < 0.50:
                    a = thetas[k] - 2.0 * np.pi / n_angles
                    b = thetas[k] + 2.0 * np.pi / n_angles
                    def eval_th(th):
                        s0 = np_info['pos'] + eps_r * (np.cos(th) * e1 + np.sin(th) * e2)
                        if s0[2] < 1e-4:
                            return 1e9, None
                        _, _, tr = trace_lines_batch(field, s0[None, :], +1.0, ds=0.016, max_steps=380, bounds=bounds, store_traj=True)
                        pts = tr[:, 0, :]
                        dd = np.linalg.norm(pts - nn_info['pos'][None, :], axis=-1)
                        km_i = int(np.argmin(dd))
                        return float(dd[km_i]), pts[:km_i + 1]
                    gr = (np.sqrt(5.0) - 1.0) / 2.0
                    c = b - gr * (b - a); d = a + gr * (b - a)
                    fc, _ = eval_th(c); fd, _ = eval_th(d)
                    for _ in range(26):
                        if fc < fd:
                            b = d; d = c; fd = fc; c = b - gr * (b - a); fc, _ = eval_th(c)
                        else:
                            a = c; c = d; fc = fd; d = a + gr * (b - a); fd, _ = eval_th(d)
                    th_opt = 0.5 * (a + b)
                    d_opt, pts_opt = eval_th(th_opt)
                    if d_opt < 0.035 and pts_opt is not None:
                        curve = np.vstack([np_info['pos'][None, :], pts_opt, nn_info['pos'][None, :]])
                        length = float(np.sum(np.linalg.norm(np.diff(curve, axis=0), axis=1)))
                        if all(not (s['pos_idx'] == ip and s['neg_idx'] == ineg and abs((s['theta'] - th_opt + np.pi) % (2 * np.pi) - np.pi) < 0.12) for s in separators):
                            separators.append({
                                'pos_idx': ip, 'neg_idx': ineg, 'theta': float(th_opt % (2 * np.pi)),
                                'min_dist': d_opt, 'length': length, 'curve': curve
                            })
    return separators


def certified_skeleton(field, bounds=((-2.0, 2.0), (-2.0, 2.0), (0.02, 2.2)), n_grid=11, find_seps=True):
    extra = []
    for r0 in field.pos:
        for dz in [0.05, 0.14, 0.28, 0.52, 0.85]:
            if bounds[0][0] <= r0[0] <= bounds[0][1] and bounds[1][0] <= r0[1] <= bounds[1][1]:
                extra.append([r0[0], r0[1], dz])
    for pos_c, _ in find_nulls_grid_poincare(field, bounds, 24, 24, 20):
        extra.append(pos_c)
    nulls = find_nulls_exact(field, bounds, n_grid=n_grid, tol=1e-11, extra_seeds=extra)
    seps = find_separators_exact(field, nulls) if find_seps else []
    return nulls, seps


def trace_jacobi_compliance_batch(field, x0_xy_arr, ds=0.025, max_steps=260,
                                  bounds=((-2.0, 2.0), (-2.0, 2.0), (0.0, 2.4)),
                                  track_nulls=None, track_seps=None):
    """Exact Fermi-Walker Jacobi M(s), Compliance K, Q_perp, and min distance to nulls/separators."""
    N = len(x0_xy_arr)
    x = np.zeros((N, 3), dtype=float); x[:, :2] = x0_xy_arr
    B0, _ = field.B_and_gradB_batch(x)
    bm0 = np.linalg.norm(B0, axis=-1)
    valid = (bm0 > 1e-8) & (np.abs(B0[:, 2]) > 1e-6)
    sgn = np.where(B0[:, 2] >= 0.0, 1.0, -1.0)
    bh = (sgn / np.maximum(bm0, 1e-12))[:, None] * B0

    ref = np.where(np.abs(bh[:, 0:1]) < 0.8,
                   np.array([[1.0, 0.0, 0.0]]), np.array([[0.0, 1.0, 0.0]]))
    e1 = ref - np.sum(ref * bh, axis=-1, keepdims=True) * bh
    e1 /= np.maximum(np.linalg.norm(e1, axis=-1, keepdims=True), 1e-12)
    e2 = np.cross(bh, e1)
    E0 = np.stack([e1, e2], axis=1)

    M = np.broadcast_to(np.eye(2), (N, 2, 2)).copy()
    K = np.zeros((N, 2, 2), dtype=float)
    L_arc = np.zeros(N, dtype=float)
    active = valid.copy()
    status = np.zeros(N, dtype=int)

    n_nulls = len(track_nulls) if track_nulls else 0
    null_pos = np.array([n['pos'] for n in track_nulls], dtype=float) if n_nulls > 0 else None
    min_d_null = np.full((N, n_nulls), 1e9, dtype=float) if n_nulls > 0 else None

    n_seps = len(track_seps) if track_seps else 0
    sep_pts_list = [s['curve'][np.linspace(0, len(s['curve']) - 1, min(len(s['curve']), 25)).astype(int)] for s in (track_seps or [])]
    min_d_sep = np.full((N, n_seps), 1e9, dtype=float) if n_seps > 0 else None

    def eval_derivs(pos, e1v, e2v, Mmat, sg):
        B, G = field.B_and_gradB_batch(pos)
        bm = np.linalg.norm(B, axis=-1)
        safe_bm = np.maximum(bm, 1e-10)
        bhat = (sg / safe_bm)[:, None] * B
        Gbh = (sg / safe_bm)[:, None] * np.einsum('nij,nj->ni', G, bhat)
        kap = Gbh - np.sum(Gbh * bhat, axis=-1, keepdims=True) * bhat
        de1 = -np.sum(e1v * kap, axis=-1, keepdims=True) * bhat
        de2 = -np.sum(e2v * kap, axis=-1, keepdims=True) * bhat
        E = np.stack([e1v, e2v], axis=1)
        G_perp = (sg / safe_bm)[:, None, None] * np.einsum('nai,nij,nbj->nab', E, G, E)
        dM = np.einsum('nab,nbc->nac', G_perp, Mmat)
        MtM = np.einsum('nba,nbc->nac', Mmat, Mmat)
        det = MtM[:, 0, 0] * MtM[:, 1, 1] - MtM[:, 0, 1] * MtM[:, 1, 0]
        inv_det = np.where(det > 1e-24, 1.0 / np.maximum(det, 1e-24), 0.0)
        inv_MtM = np.empty_like(MtM)
        inv_MtM[:, 0, 0] = MtM[:, 1, 1] * inv_det; inv_MtM[:, 1, 1] = MtM[:, 0, 0] * inv_det
        inv_MtM[:, 0, 1] = -MtM[:, 0, 1] * inv_det; inv_MtM[:, 1, 0] = -MtM[:, 1, 0] * inv_det
        return bhat, de1, de2, dM, inv_MtM / safe_bm[:, None, None], bm

    for _ in range(max_steps):
        idx = np.where(active)[0]
        if len(idx) == 0:
            break
        px = x[idx]; pe1 = e1[idx]; pe2 = e2[idx]; pM = M[idx]; psg = sgn[idx]
        if n_nulls > 0:
            min_d_null[idx] = np.minimum(min_d_null[idx], np.linalg.norm(px[:, None, :] - null_pos[None, :, :], axis=-1))
        if n_seps > 0:
            for si, sp in enumerate(sep_pts_list):
                min_d_sep[idx, si] = np.minimum(min_d_sep[idx, si], np.min(np.linalg.norm(px[:, None, :] - sp[None, :, :], axis=-1), axis=-1))

        dx1, de11, de21, dM1, dK1, bm1 = eval_derivs(px, pe1, pe2, pM, psg)
        near_null = bm1 < 5e-4
        if np.any(near_null):
            status[idx[near_null]] = 4; active[idx[near_null]] = False
            keep = ~near_null
            idx = idx[keep]; px = px[keep]; pe1 = pe1[keep]; pe2 = pe2[keep]; pM = pM[keep]; psg = psg[keep]
            dx1 = dx1[keep]; de11 = de11[keep]; de21 = de21[keep]; dM1 = dM1[keep]
            if len(idx) == 0:
                break

        h = ds
        xm = px + 0.5 * h * dx1
        dx2, de12, de22, dM2, dK2, _ = eval_derivs(xm, pe1 + 0.5 * h * de11, pe2 + 0.5 * h * de21, pM + 0.5 * h * dM1, psg)
        x_new = px + h * dx2

        hit_bot = (x_new[:, 2] <= 0.0) & (L_arc[idx] > 0.03)
        hit_top = (x_new[:, 2] >= bounds[2][1]) & (~hit_bot)
        hit_side = (
            (x_new[:, 0] < bounds[0][0]) | (x_new[:, 0] > bounds[0][1]) |
            (x_new[:, 1] < bounds[1][0]) | (x_new[:, 1] > bounds[1][1])
        ) & (~hit_bot) & (~hit_top)

        frac = np.ones(len(idx), dtype=float)
        if np.any(hit_bot):
            frac[hit_bot] = px[hit_bot, 2] / np.maximum(px[hit_bot, 2] - x_new[hit_bot, 2], 1e-15)
            status[idx[hit_bot]] = 1; active[idx[hit_bot]] = False
        if np.any(hit_top):
            frac[hit_top] = (bounds[2][1] - px[hit_top, 2]) / np.maximum(x_new[hit_top, 2] - px[hit_top, 2], 1e-15)
            status[idx[hit_top]] = 2; active[idx[hit_top]] = False
        if np.any(hit_side):
            status[idx[hit_side]] = 3; active[idx[hit_side]] = False

        fh = frac * h
        x_upd = px + fh[:, None] * dx2
        x_upd[hit_bot, 2] = 0.0
        e1_upd = pe1 + fh[:, None] * de12
        Bn = field.B(x_upd)
        bmn = np.maximum(np.linalg.norm(Bn, axis=-1), 1e-12)
        bhn = (psg / bmn)[:, None] * Bn
        e1_upd -= np.sum(e1_upd * bhn, axis=-1, keepdims=True) * bhn
        e1_upd /= np.maximum(np.linalg.norm(e1_upd, axis=-1, keepdims=True), 1e-12)
        e2_upd = np.cross(bhn, e1_upd)

        x[idx] = x_upd; e1[idx] = e1_upd; e2[idx] = e2_upd
        M[idx] = pM + fh[:, None, None] * dM2
        K[idx] += fh[:, None, None] * dK2
        L_arc[idx] += fh

    E1 = np.stack([e1, e2], axis=1)
    detM = np.abs(M[:, 0, 0] * M[:, 1, 1] - M[:, 0, 1] * M[:, 1, 0])
    Q = np.sum(M * M, axis=(1, 2)) / np.maximum(detM, 1e-14)
    x0_3 = np.zeros((N, 3)); x0_3[:, :2] = x0_xy_arr
    dchi = np.abs(field.chi(x) - field.chi(x0_3))
    return {
        'x0': x0_3, 'x1': x, 'sgn': sgn, 'status': status,
        'M': M, 'K': K, 'Q': Q, 'E0': E0, 'E1': E1,
        'L': L_arc, 'B0z': B0[:, 2], 'dchi': dchi,
        'min_d_null': min_d_null, 'min_d_sep': min_d_sep
    }


def eval_1form_batch(tr, v_b_func):
    N = len(tr['x0'])
    vx0, vy0 = v_b_func(tr['x0'][:, 0], tr['x0'][:, 1])
    v0_3 = np.stack([np.asarray(vx0, float), np.asarray(vy0, float), np.zeros(N)], axis=-1)
    v0_perp = np.einsum('nai,ni->na', tr['E0'], v0_3)

    vx1, vy1 = v_b_func(tr['x1'][:, 0], tr['x1'][:, 1])
    v1_3 = np.stack([np.asarray(vx1, float), np.asarray(vy1, float), np.zeros(N)], axis=-1)
    v1_perp = np.einsum('nai,ni->na', tr['E1'], v1_3)
    v1_perp[tr['status'] != 1] = 0.0

    M = tr['M']; K = tr['K']
    detM = M[:, 0, 0] * M[:, 1, 1] - M[:, 0, 1] * M[:, 1, 0]
    okM = np.abs(detM) > 1e-12
    inv_dM = np.where(okM, 1.0 / np.where(okM, detM, 1.0), 0.0)
    Minv_v1 = np.empty((N, 2))
    Minv_v1[:, 0] = (M[:, 1, 1] * v1_perp[:, 0] - M[:, 0, 1] * v1_perp[:, 1]) * inv_dM
    Minv_v1[:, 1] = (-M[:, 1, 0] * v1_perp[:, 0] + M[:, 0, 0] * v1_perp[:, 1]) * inv_dM
    dq = Minv_v1 - v0_perp

    detK = K[:, 0, 0] * K[:, 1, 1] - K[:, 0, 1] * K[:, 1, 0]
    okK = (detK > 1e-14) & okM & (tr['status'] > 0) & (tr['status'] != 4)
    inv_dK = np.where(okK, 1.0 / np.where(okK, detK, 1.0), 0.0)
    c_vec = np.empty((N, 2))
    c_vec[:, 0] = (K[:, 1, 1] * dq[:, 0] - K[:, 0, 1] * dq[:, 1]) * inv_dK
    c_vec[:, 1] = (-K[:, 1, 0] * dq[:, 0] + K[:, 0, 0] * dq[:, 1]) * inv_dK

    c_phot = np.einsum('nai,na->ni', tr['E0'][:, :, :2], c_vec)
    w_perp = 0.5 * np.sum(dq * c_vec, axis=-1)
    w_perp[~okK] = 0.0; c_phot[~okK] = 0.0
    return c_phot, w_perp, okK


def run_mf3d_anom(field, v_b_func, Lx=4.0, Ly=4.0, Lz=2.4,
                  Nx=22, Ny=22, Nz=14,
                  T_drive=0.60, T_relax=0.35,
                  eta_drive=1.5e-4, eta_bg=1.0e-4, eta_cs=4.5e-3,
                  j_crit_quantile=88.0, nu_mf=0.45, dt_safety=0.24):
    """Exact div(B)=0 perturbation-form Yee-grid 3D resistive magnetofrictional MHD."""
    ts = time.time()
    dx = Lx / Nx; dy = Ly / Ny; dz = Lz / Nz
    hmin = min(dx, dy, dz)
    x_n = np.linspace(-Lx / 2, Lx / 2, Nx + 1); x_c = 0.5 * (x_n[:-1] + x_n[1:])
    y_n = np.linspace(-Ly / 2, Ly / 2, Ny + 1); y_c = 0.5 * (y_n[:-1] + y_n[1:])
    z_n = np.linspace(0.0, Lz, Nz + 1)

    Xn, Yn, Zn = np.meshgrid(x_n[1:-1], y_n[1:-1], z_n[1:-1], indexing='ij')
    B0_node = field.B(np.stack([Xn, Yn, Zn], axis=-1))
    B0nx, B0ny, B0nz = B0_node[..., 0], B0_node[..., 1], B0_node[..., 2]
    B_scale = np.sqrt(np.mean(B0nx**2 + B0ny**2 + B0nz**2))
    B_reg2 = (0.04 * B_scale)**2

    dAx = np.zeros((Nx, Ny + 1, Nz + 1), dtype=float)
    dAy = np.zeros((Nx + 1, Ny, Nz + 1), dtype=float)
    dAz = np.zeros((Nx + 1, Ny + 1, Nz), dtype=float)

    X_ax, Y_ax = np.meshgrid(x_c, y_n, indexing='ij')
    B0z_ax = field.B(np.stack([X_ax, Y_ax, np.zeros_like(X_ax)], axis=-1))[..., 2]
    _, vby_ax = v_b_func(X_ax, Y_ax)
    dAx_bot = vby_ax * B0z_ax

    X_ay, Y_ay = np.meshgrid(x_n, y_c, indexing='ij')
    B0z_ay = field.B(np.stack([X_ay, Y_ay, np.zeros_like(X_ay)], axis=-1))[..., 2]
    vbx_ay, _ = v_b_func(X_ay, Y_ay)
    dAy_bot = -vbx_ay * B0z_ay
    dV = dx * dy * dz

    def compute_dB(Ax, Ay, Az):
        dBx = (Az[:, 1:, :] - Az[:, :-1, :]) / dy - (Ay[:, :, 1:] - Ay[:, :, :-1]) / dz
        dBy = (Ax[:, :, 1:] - Ax[:, :, :-1]) / dz - (Az[1:, :, :] - Az[:-1, :, :]) / dx
        dBz = (Ay[1:, :, :] - Ay[:-1, :, :]) / dx - (Ax[:, 1:, :] - Ax[:, :-1, :]) / dy
        return dBx, dBy, dBz

    def rhs(Ax, Ay, Az, eta_b, eta_c, Jc, driving):
        dBx, dBy, dBz = compute_dB(Ax, Ay, Az)
        Jx = (dBz[:, 1:, 1:-1] - dBz[:, :-1, 1:-1]) / dy - (dBy[:, 1:-1, 1:] - dBy[:, 1:-1, :-1]) / dz
        Jy = (dBx[1:-1, :, 1:] - dBx[1:-1, :, :-1]) / dz - (dBz[1:, :, 1:-1] - dBz[:-1, :, 1:-1]) / dx
        Jz = (dBy[1:, 1:-1, :] - dBy[:-1, 1:-1, :]) / dx - (dBx[1:-1, 1:, :] - dBx[1:-1, :-1, :]) / dy

        Bnx = B0nx + 0.25 * (dBx[1:-1, :-1, :-1] + dBx[1:-1, 1:, :-1] + dBx[1:-1, :-1, 1:] + dBx[1:-1, 1:, 1:])
        Bny = B0ny + 0.25 * (dBy[:-1, 1:-1, :-1] + dBy[1:, 1:-1, :-1] + dBy[:-1, 1:-1, 1:] + dBy[1:, 1:-1, 1:])
        Bnz = B0nz + 0.25 * (dBz[:-1, :-1, 1:-1] + dBz[1:, :-1, 1:-1] + dBz[:-1, 1:, 1:-1] + dBz[1:, 1:, 1:-1])

        Jnx = 0.5 * (Jx[:-1, :, :] + Jx[1:, :, :])
        Jny = 0.5 * (Jy[:, :-1, :] + Jy[:, 1:, :])
        Jnz = 0.5 * (Jz[:, :, :-1] + Jz[:, :, 1:])

        J2n = Jnx * Jnx + Jny * Jny + Jnz * Jnz
        if eta_c > 0.0 and Jc > 1e-12:
            r4 = (J2n / (Jc * Jc))**2
            eta_n = eta_b + eta_c * (r4 / (1.0 + r4))
        else:
            eta_n = np.full_like(J2n, eta_b)

        B2n = Bnx * Bnx + Bny * Bny + Bnz * Bnz + B_reg2
        vx = (Jny * Bnz - Jnz * Bny) / (nu_mf * B2n)
        vy = (Jnz * Bnx - Jnx * Bnz) / (nu_mf * B2n)
        vz = (Jnx * Bny - Jny * Bnx) / (nu_mf * B2n)

        Emx = vy * Bnz - vz * Bny
        Emy = vz * Bnx - vx * Bnz
        Emz = vx * Bny - vy * Bnx

        kAx = np.zeros_like(Ax); kAy = np.zeros_like(Ay); kAz = np.zeros_like(Az)
        Emx_p = np.pad(Emx, ((1, 1), (0, 0), (0, 0)), mode='constant')
        Emy_p = np.pad(Emy, ((0, 0), (1, 1), (0, 0)), mode='constant')
        Emz_p = np.pad(Emz, ((0, 0), (0, 0), (1, 1)), mode='constant')
        eta_x = np.pad(eta_n, ((1, 1), (0, 0), (0, 0)), mode='edge')
        eta_y = np.pad(eta_n, ((0, 0), (1, 1), (0, 0)), mode='edge')
        eta_z = np.pad(eta_n, ((0, 0), (0, 0), (1, 1)), mode='edge')

        kAx[:, 1:-1, 1:-1] = 0.5 * (Emx_p[:-1, :, :] + Emx_p[1:, :, :]) - 0.5 * (eta_x[:-1, :, :] + eta_x[1:, :, :]) * Jx
        kAy[1:-1, :, 1:-1] = 0.5 * (Emy_p[:, :-1, :] + Emy_p[:, 1:, :]) - 0.5 * (eta_y[:, :-1, :] + eta_y[:, 1:, :]) * Jy
        kAz[1:-1, 1:-1, :] = 0.5 * (Emz_p[:, :, :-1] + Emz_p[:, :, 1:]) - 0.5 * (eta_z[:, :, :-1] + eta_z[:, :, 1:]) * Jz

        if driving:
            kAx[:, :, 0] = dAx_bot
            kAy[:, :, 0] = dAy_bot

        p_ohm = eta_n * J2n
        p_kin = nu_mf * B2n * (vx * vx + vy * vy + vz * vz)
        Bmag = np.sqrt(Bnx * Bnx + Bny * Bny + Bnz * Bnz + 1e-24)
        Epar = eta_n * (Jnx * Bnx + Jny * Bny + Jnz * Bnz) / Bmag
        return kAx, kAy, kAz, p_ohm, p_kin, Epar, (Jnx, Jny, Jnz)

    def evolve(Ax, Ay, Az, T, eta_b, eta_c, Jc, driving):
        D_eff = 1.0 / nu_mf + eta_b + eta_c
        dt = dt_safety * (hmin * hmin) / (6.0 * D_eff)
        nsteps = max(1, int(np.ceil(T / dt)))
        dt = T / nsteps
        e_ohm_3d = np.zeros_like(B0nx)
        e_tot_3d = np.zeros_like(B0nx)
        epar_int_3d = np.zeros_like(B0nx)
        for _ in range(nsteps):
            k1x, k1y, k1z, po1, pk1, ep1, _ = rhs(Ax, Ay, Az, eta_b, eta_c, Jc, driving)
            Ax1 = Ax + dt * k1x; Ay1 = Ay + dt * k1y; Az1 = Az + dt * k1z
            k2x, k2y, k2z, po2, pk2, ep2, _ = rhs(Ax1, Ay1, Az1, eta_b, eta_c, Jc, driving)
            Ax += 0.5 * dt * (k1x + k2x); Ay += 0.5 * dt * (k1y + k2y); Az += 0.5 * dt * (k1z + k2z)
            e_ohm_3d += 0.5 * dt * (po1 + po2)
            e_tot_3d += 0.5 * dt * (po1 + pk1 + po2 + pk2)
            epar_int_3d += 0.5 * dt * (ep1 + ep2)
        return Ax, Ay, Az, e_ohm_3d, e_tot_3d, epar_int_3d, nsteps

    dAx, dAy, dAz, _, _, _, ns1 = evolve(dAx, dAy, dAz, T_drive, eta_drive, 0.0, 1.0, True)
    _, _, _, _, _, _, Jn_d = rhs(dAx, dAy, dAz, eta_drive, 0.0, 1.0, False)
    Jmag_d = np.sqrt(Jn_d[0]**2 + Jn_d[1]**2 + Jn_d[2]**2)
    kc_ref = np.where(z_n[1:-1] >= 0.25)[0]
    Jc = max(float(np.percentile(Jmag_d[:, :, kc_ref], j_crit_quantile)), 1e-6)
    dAx, dAy, dAz, eo2, et2, ep2, ns2 = evolve(dAx, dAy, dAz, T_relax, eta_bg, eta_cs, Jc, False)
    dBx1, dBy1, dBz1 = compute_dB(dAx, dAy, dAz)
    div_dB = float(np.max(np.abs((dBx1[1:, :, :] - dBx1[:-1, :, :]) / dx +
                                 (dBy1[:, 1:, :] - dBy1[:, :-1, :]) / dy +
                                 (dBz1[:, :, 1:] - dBz1[:, :, :-1]) / dz)))
    return {
        'Jmag_drive': Jmag_d, 'Jmax_drive': float(np.max(Jmag_d)), 'Jc': Jc,
        'E_ohm_relax_3d': eo2, 'E_tot_relax_3d': et2,
        'E_ohm_total': float(np.sum(eo2) * dV), 'E_tot_total': float(np.sum(et2) * dV),
        'Epar_signed_3d': ep2, 'nodes': (x_n[1:-1], y_n[1:-1], z_n[1:-1]),
        'dV': dV, 'max_divB': div_dB, 'nsteps': (ns1, ns2), 'elapsed': time.time() - ts
    }


def make_convective_flow(seed=42, amp=0.35):
    rng = np.random.default_rng(seed)
    kx = rng.uniform(0.8, 2.2, 6); ky = rng.uniform(0.8, 2.2, 6)
    ph = rng.uniform(0, 2 * np.pi, 6); wt = rng.normal(0, 1, 6)
    wt /= np.sqrt(np.sum(wt**2))
    sh_ang = rng.uniform(0, np.pi)
    def vf(x, y):
        env_xy = np.exp(-(x * x + y * y) / 1.8)
        vx = np.zeros_like(x, dtype=float); vy = np.zeros_like(y, dtype=float)
        for a, b, p, w in zip(kx, ky, ph, wt):
            c = w * np.cos(a * x + b * y + p)
            vx += b * c; vy -= a * c
        u_rot = x * np.cos(sh_ang) + y * np.sin(sh_ang)
        vx += 0.7 * np.tanh(u_rot / 0.6) * (-np.sin(sh_ang))
        vy += 0.7 * np.tanh(u_rot / 0.6) * (np.cos(sh_ang))
        return amp * vx * env_xy, amp * vy * env_xy
    return vf


def trace_null_fan_footprints(field, nulls, bounds=((-2.0, 2.0), (-2.0, 2.0), (0.0, 2.4)), n_ang=108):
    footprints = []
    thetas = np.linspace(0.0, 2.0 * np.pi, n_ang, endpoint=False)
    eps = 0.018
    for n in nulls:
        e1 = n['fan_dirs'][:, 0]; e2 = n['fan_dirs'][:, 1]
        seeds = n['pos'][None, :] + eps * (np.cos(thetas)[:, None] * e1[None, :] + np.sin(thetas)[:, None] * e2[None, :])
        seeds = seeds[seeds[:, 2] > 1e-4]
        direction = +1.0 if n['sign'] == +1 else -1.0
        x_end, st, _ = trace_lines_batch(field, seeds, direction, ds=0.025, max_steps=300, bounds=bounds)
        pts_bot = x_end[st == 1, :2]
        sp_seeds = np.vstack([n['pos'] + eps * n['spine_dir'], n['pos'] - eps * n['spine_dir']])
        sp_seeds = sp_seeds[sp_seeds[:, 2] > 1e-4]
        sp_dir = -1.0 if n['sign'] == +1 else +1.0
        if len(sp_seeds) > 0:
            xs_end, st_s, _ = trace_lines_batch(field, sp_seeds, sp_dir, ds=0.025, max_steps=300, bounds=bounds)
            sp_bot = xs_end[st_s == 1, :2]
            if len(sp_bot) > 0:
                pts_bot = np.vstack([pts_bot, sp_bot]) if len(pts_bot) > 0 else sp_bot
        footprints.append(pts_bot)
    return footprints


def classify_exact_all_rules(field, nulls, seps, v_b_func, mhd_res,
                             Lx=4.0, Ly=4.0, Lz=2.4, Np=32,
                             r_sep=0.22, r_null=0.22, r_fan_fp=0.14, Q_th=8.0, z_bl=0.22):
    bounds_box = ((-Lx / 2, Lx / 2), (-Ly / 2, Ly / 2), (0.0, Lz))
    xs = np.linspace(-Lx / 2 + 0.14, Lx / 2 - 0.14, Np)
    ys = np.linspace(-Ly / 2 + 0.14, Ly / 2 - 0.14, Np)
    dxp = xs[1] - xs[0]; dyp = ys[1] - ys[0]
    X, Y = np.meshgrid(xs, ys, indexing='ij')
    pts_xy = np.stack([X.ravel(), Y.ravel()], axis=-1)
    n_pts = len(pts_xy)

    tr = trace_jacobi_compliance_batch(
        field, pts_xy, ds=0.025, max_steps=260, bounds=bounds_box,
        track_nulls=nulls, track_seps=seps
    )
    c_phot, _, ok = eval_1form_batch(tr, v_b_func)
    cx = c_phot[:, 0].reshape(Np, Np); cy = c_phot[:, 1].reshape(Np, Np)
    Bz = tr['B0z'].reshape(Np, Np); dchi = tr['dchi'].reshape(Np, Np)
    ok2 = ok.reshape(Np, Np); st2 = tr['status'].reshape(Np, Np)

    I_cell = (
        0.5 * (cx[:-1, :-1] + cx[1:, :-1]) * dxp + 0.5 * (cy[1:, :-1] + cy[1:, 1:]) * dyp
        - 0.5 * (cx[:-1, 1:] + cx[1:, 1:]) * dxp - 0.5 * (cy[:-1, :-1] + cy[:-1, 1:]) * dyp
    )
    Bz_c = 0.25 * (Bz[:-1, :-1] + Bz[1:, :-1] + Bz[:-1, 1:] + Bz[1:, 1:])
    Phi_c = np.abs(Bz_c) * dxp * dyp
    ok_c = ok2[:-1, :-1] & ok2[1:, :-1] & ok2[:-1, 1:] & ok2[1:, 1:] & (np.abs(Bz_c) > 0.04)
    alpha_c = np.where(ok_c, I_cell / np.maximum(Phi_c, 1e-12), 0.0)
    dchi_c = 0.25 * (dchi[:-1, :-1] + dchi[1:, :-1] + dchi[:-1, 1:] + dchi[1:, 1:])
    Vpred_c = np.abs(alpha_c) * dchi_c
    Vpred_n = np.zeros((Np, Np)); cnt_n = np.zeros((Np, Np))
    for di in (0, 1):
        for dj in (0, 1):
            Vpred_n[di:Np - 1 + di, dj:Np - 1 + dj] += Vpred_c
            cnt_n[di:Np - 1 + di, dj:Np - 1 + dj] += 1.0
    Vpred_n /= np.maximum(cnt_n, 1.0)
    Vpred_fl = Vpred_n.ravel()
    Ppred_fl = (Vpred_fl**2) / np.maximum(dchi.ravel(), 0.1)

    xn, yn, zn = mhd_res['nodes']
    epar_itp = RegularGridInterpolator((xn, yn, zn), mhd_res['Epar_signed_3d'], bounds_error=False, fill_value=0.0)
    eohm_itp = RegularGridInterpolator((xn, yn, zn), mhd_res['E_ohm_relax_3d'], bounds_error=False, fill_value=0.0)
    etot_itp = RegularGridInterpolator((xn, yn, zn), mhd_res['E_tot_relax_3d'], bounds_error=False, fill_value=0.0)

    _, _, traj = trace_lines_batch(field, tr['x0'], tr['sgn'], ds=0.028, max_steps=220,
                                   bounds=bounds_box, store_traj=True)
    T_tr = traj.shape[0]
    seg = np.linalg.norm(np.diff(traj, axis=0), axis=-1)
    mid = 0.5 * (traj[:-1] + traj[1:])
    mflat = mid.reshape(-1, 3)
    Bmid = np.linalg.norm(field.B(mflat), axis=-1).reshape(T_tr - 1, n_pts)
    ep_m = epar_itp(mflat).reshape(T_tr - 1, n_pts)
    eo_m = eohm_itp(mflat).reshape(T_tr - 1, n_pts)
    et_m = etot_itp(mflat).reshape(T_tr - 1, n_pts)
    in_cor = (mid[:, :, 2] >= z_bl) & (seg > 1e-6)
    B_safe = np.maximum(Bmid, 0.05)

    Psi_par_fl = np.abs(np.sum(np.where(in_cor, ep_m * seg, 0.0), axis=0))
    Eohm_per_Phi = np.sum(np.where(in_cor, (eo_m / B_safe) * seg, 0.0), axis=0)
    Etot_per_Phi = np.sum(np.where(in_cor, (et_m / B_safe) * seg, 0.0), axis=0)

    fl_wt = np.where(st2 == 1, 0.5, 1.0)
    dPhi = (fl_wt * np.abs(Bz)).ravel() * dxp * dyp

    fan_fps = trace_null_fan_footprints(field, nulls, bounds=bounds_box, n_ang=108)
    sep_null_ids = set()
    for s in seps:
        sep_null_ids.add(s['pos_idx']); sep_null_ids.add(s['neg_idx'])

    d_sep_min = np.min(tr['min_d_sep'], axis=1) if len(seps) > 0 else np.full(n_pts, 1e9)
    iso_idx = [i for i in range(len(nulls)) if i not in sep_null_ids]
    sep_n_idx = [i for i in range(len(nulls)) if i in sep_null_ids]
    d_null_iso = np.min(tr['min_d_null'][:, iso_idx], axis=1) if iso_idx else np.full(n_pts, 1e9)
    d_null_sepend = np.min(tr['min_d_null'][:, sep_n_idx], axis=1) if sep_n_idx else np.full(n_pts, 1e9)

    d_fan_sepend = np.full(n_pts, 1e9)
    d_fan_iso = np.full(n_pts, 1e9)
    x0_xy = tr['x0'][:, :2]; x1_xy = tr['x1'][:, :2]; is_closed = (tr['status'] == 1)
    for ni, fp in enumerate(fan_fps):
        if len(fp) == 0:
            continue
        d0 = np.min(np.linalg.norm(x0_xy[:, None, :] - fp[None, :, :], axis=-1), axis=1)
        d1 = np.where(is_closed, np.min(np.linalg.norm(x1_xy[:, None, :] - fp[None, :, :], axis=-1), axis=1), 1e9)
        df = np.minimum(d0, d1)
        if ni in sep_null_ids:
            d_fan_sepend = np.minimum(d_fan_sepend, df)
        else:
            d_fan_iso = np.minimum(d_fan_iso, df)

    is_highQ = (tr['Q'] >= Q_th)
    core_sep = (d_sep_min <= r_sep)
    core_n_sepend = (d_null_sepend <= r_null)
    core_n_iso = (d_null_iso <= r_null)
    fan_sepend = (d_fan_sepend <= r_fan_fp)
    fan_iso = (d_fan_iso <= r_fan_fp)

    def make_masks(rule):
        if rule == 'I':
            ms = core_sep | core_n_sepend | fan_sepend
            mn = (~ms) & (core_n_iso | fan_iso)
            mq = (~ms) & (~mn) & is_highQ
            mb = (~ms) & (~mn) & (~mq)
        elif rule == 'II':
            ms = core_sep | core_n_sepend
            mn = (~ms) & core_n_iso
            mq = (~ms) & (~mn) & is_highQ
            mb = (~ms) & (~mn) & (~mq)
        else:  # Rule III: Null-fan priority
            mn = core_n_sepend | core_n_iso | fan_sepend | fan_iso
            ms = (~mn) & core_sep
            mq = (~mn) & (~ms) & is_highQ
            mb = (~mn) & (~ms) & (~mq)
        return {'SEP': ms.astype(float), 'NULL': mn.astype(float), 'QSL': mq.astype(float), 'BG': mb.astype(float)}

    def norm3(d):
        s3 = d['SEP'] + d['NULL'] + d['QSL']; st = s3 + d['BG']
        return {
            'SEP': d['SEP'] / s3 if s3 > 0 else 0.0,
            'NULL': d['NULL'] / s3 if s3 > 0 else 0.0,
            'QSL': d['QSL'] / s3 if s3 > 0 else 0.0,
            'BG_share': d['BG'] / st if st > 0 else 0.0,
        }

    rules_out = {}
    for rule in ('I', 'II', 'III'):
        w = make_masks(rule)
        e_ohm = {k: float(np.sum(w[k] * Eohm_per_Phi * dPhi)) for k in ('SEP', 'NULL', 'QSL', 'BG')}
        e_tot = {k: float(np.sum(w[k] * Etot_per_Phi * dPhi)) for k in ('SEP', 'NULL', 'QSL', 'BG')}
        phi_sl = {k: float(np.sum(w[k] * Psi_par_fl * dPhi)) for k in ('SEP', 'NULL', 'QSL', 'BG')}
        phi_pr = {k: float(np.sum(w[k] * Vpred_fl * dPhi)) for k in ('SEP', 'NULL', 'QSL', 'BG')}
        e_pr = {k: float(np.sum(w[k] * Ppred_fl * dPhi)) for k in ('SEP', 'NULL', 'QSL', 'BG')}
        g_sep = float(np.max(Psi_par_fl[w['SEP'] > 0.5])) if np.any(w['SEP'] > 0.5) else 0.0
        g_null = float(np.max(Psi_par_fl[w['NULL'] > 0.5])) if np.any(w['NULL'] > 0.5) else 0.0
        g_qsl = float(np.max(Psi_par_fl[w['QSL'] > 0.5])) if np.any(w['QSL'] > 0.5) else 0.0
        if rule in ('I', 'II') and len(seps) > 0:
            g_sep_sum = sum(float(np.max(Psi_par_fl[tr['min_d_sep'][:, si] <= r_sep]))
                            if np.any(tr['min_d_sep'][:, si] <= r_sep) else 0.0 for si in range(len(seps)))
            g_sep = max(g_sep, g_sep_sum)
        if rule in ('I', 'II') and len(iso_idx) > 0:
            g_null_sum = sum(float(np.max(Psi_par_fl[tr['min_d_null'][:, ni] <= r_null]))
                             if np.any(tr['min_d_null'][:, ni] <= r_null) else 0.0 for ni in iso_idx)
            g_null = max(g_null, g_null_sum)
        rules_out[rule] = {
            'f_E_ohm': norm3(e_ohm), 'f_E_tot': norm3(e_tot),
            'f_Phi_slip': norm3(phi_sl), 'f_Phi_GMR': norm3({'SEP': g_sep, 'NULL': g_null, 'QSL': g_qsl, 'BG': 0.0}),
            'f_Phi_pred': norm3(phi_pr), 'f_E_pred': norm3(e_pr),
        }
    return {'n_nulls': len(nulls), 'n_seps': len(seps), 'n_iso': len(iso_idx),
            'open_frac': float(np.mean(st2 == 2)), 'rules': rules_out}


# ==============================================================================
# PART 1: Exact Analytical Titov HFT Identity + 12-Run Canonical Benchmark
# ==============================================================================
def run_part1():
    print("=" * 78)
    print("PART 1: EXACT VARIATIONAL 1-FORM THEOREM & 12-RUN CANONICAL MHD VALIDATION")
    print("=" * 78)
    # 1A. Exact Titov (2007) straight HFT: B0 = (h*x, -h*y, Bz), z in [-L, L]
    h = 1.0; L = 1.5; Bz = 1.0
    kappa = 2.0 * h * L / Bz  # 3.0
    Q_exact = 2.0 * np.cosh(2.0 * kappa)
    eps = 1e-5
    def eval_titov_mode(fn0, fn1):
        def dB_at(xm, ym, s):
            x0 = xm * np.exp(-h * s / Bz); y0 = ym * np.exp(+h * s / Bz)
            x1 = xm * np.exp(+h * (2 * L - s) / Bz); y1 = ym * np.exp(-h * (2 * L - s) / Bz)
            v0x, v0y = fn0(x0, y0); v1x, v1y = fn1(x1, y1)
            dqx = np.exp(-kappa) * v1x - v0x; dqy = np.exp(+kappa) * v1y - v0y
            cx = (2.0 * h / (1.0 - np.exp(-2.0 * kappa))) * dqx
            cy = (2.0 * h / (np.exp(2.0 * kappa) - 1.0)) * dqy
            return np.exp(-h * s / Bz) * cx, np.exp(+h * s / Bz) * cy
        out = {}
        for lbl, s in (("z=-L", 0.0), ("z=0", L), ("z=+L", 2.0 * L)):
            bxp, byp = dB_at(eps, 0.0, s); bxm, bym = dB_at(-eps, 0.0, s)
            bxpy, bypy = dB_at(0.0, eps, s); bxmy, bymy = dB_at(0.0, -eps, s)
            out[lbl] = ((byp - bym) / (2 * eps) - (bxpy - bxmy) / (2 * eps),
                        (bxp - bxm) / (2 * eps) + (bypy - bymy) / (2 * eps))
        return out

    m_pinch = eval_titov_mode(lambda x, y: (np.tanh(y), 0 * x), lambda x, y: (0 * x, np.tanh(x)))
    m_rot   = eval_titov_mode(lambda x, y: (np.tanh(y), -np.tanh(x)), lambda x, y: (np.tanh(y), -np.tanh(x)))
    m_exp   = eval_titov_mode(lambda x, y: (np.tanh(y), 0 * x), lambda x, y: (0 * x, 0 * x))
    m_comp  = eval_titov_mode(lambda x, y: (0 * x, np.tanh(x)), lambda x, y: (0 * x, 0 * x))
    pol_ratio = abs(m_exp["z=0"][0] / m_comp["z=0"][0])
    analytic_pinch = 2.0 * h * (1.0 + 1.0 / np.tanh(kappa))
    print(f"1A. Titov Straight HFT (kappa={kappa:.1f}, Q={Q_exact:.3f}):")
    print(f"    Pinching shear: Jz(z=-L,0,+L) = ({m_pinch['z=-L'][0]:+.5f}, {m_pinch['z=0'][0]:+.5f}, {m_pinch['z=+L'][0]:+.5f}) [analytic {analytic_pinch:+.5f}], divB={m_pinch['z=0'][1]:.1e}")
    print(f"    Rigid rotation: Jz(z=-L,0,+L) = ({m_rot['z=-L'][0]:+.5f}, {m_rot['z=0'][0]:+.5f}, {m_rot['z=+L'][0]:+.5f}) [identically 0 despite Q={Q_exact:.1f}!]")
    print(f"    Shear polarization selectivity (expanding v1 vs compressing v2): {pol_ratio:.3f} vs e^(2*kappa)={np.exp(2*kappa):.3f}")
    assert abs(m_pinch['z=0'][0] - analytic_pinch) < 1e-4
    assert abs(m_pinch['z=-L'][0] - m_pinch['z=+L'][0]) < 1e-6
    assert abs(m_rot['z=0'][0]) < 1e-8
    assert abs(pol_ratio - np.exp(2 * kappa)) < 1e-2

    # 1B. Zero-flow perturbation exactness & 12-run canonical benchmark
    env = lambda x, y: np.exp(-(x * x + y * y) / 1.44)
    env_far = lambda x, y: np.exp(-((x - 1.5)**2 + (y - 1.5)**2) / 0.25)

    f_null = MCTField([(-3.0, 0.0, 0.0, -0.5)], B_ext=(0.0, 0.0, 0.4))
    f_hft = MCTField([
        (+8.0, -1.2, -0.15, -0.55), (-8.0, +1.2, +0.15, -0.55),
        (-3.5, -0.35, +0.20, -0.35), (+3.5, +0.35, -0.20, -0.35),
    ], B_ext=(0.0, 0.15, 0.0))
    f_sep = MCTField([
        (+10.0, -1.1, 0.0, -0.90), (-10.0, +1.1, 0.0, -0.90),
        (-4.0, -1.0, +0.2, -0.22), (+4.0, +1.0, -0.2, -0.22),
    ], B_ext=(0.0, 0.0, 0.0))

    # Zero-flow sanity check
    r0 = run_mf3d_anom(f_sep, lambda x, y: (0 * x, 0 * y), Nx=20, Ny=20, Nz=14, T_drive=0.3, T_relax=0.2)
    assert r0['Jmax_drive'] == 0.0 and r0['E_ohm_total'] == 0.0 and r0['max_divB'] == 0.0
    print(f"\n1B. Zero-flow perturbation check: Jmax={r0['Jmax_drive']:.1e}, E_ohm={r0['E_ohm_total']:.1e}, divB={r0['max_divB']:.1e}")

    # Jacobi det(M) == B(0)/B(L) verification
    tr_chk = trace_jacobi_compliance_batch(f_sep, np.array([[-0.35, 0.15], [0.40, -0.25]]), ds=0.015, max_steps=450)
    B0_c = np.linalg.norm(f_sep.B(tr_chk['x0']), axis=-1)
    B1_c = np.linalg.norm(f_sep.B(tr_chk['x1']), axis=-1)
    det_err = float(np.max(np.abs(np.linalg.det(tr_chk['M']) - B0_c / B1_c) / (B0_c / B1_c)))
    print(f"    Jacobi Liouville flux identity max rel err |det(M) - B(0)/B(L)|: {det_err:.3e}")
    assert det_err < 2e-3

    canonical = [
        ("ISOLATED 3D NULL DOME", f_null, [
            ("spine-fan shear",    lambda x, y: (0.4 * env(x, y), 0 * x)),
            ("cross-dome shear",   lambda x, y: (0.4 * np.tanh(y / 0.5) * env(x, y), 0 * x)),
            ("torsional rotation", lambda x, y: (-0.4 * y * env(x, y), 0.4 * x * env(x, y))),
            ("far-field passive",  lambda x, y: (0.4 * env_far(x, y), 0 * x)),
        ]),
        ("PURE HIGH-Q HFT/QSL (0 nulls)", f_hft, [
            ("pinching shear y->x",  lambda x, y: (0.4 * np.tanh(y / 0.5) * env(x, y), 0 * x)),
            ("cross-PIL shear x->y", lambda x, y: (0 * x, 0.4 * np.tanh(x / 0.5) * env(x, y))),
            ("rigid rotation",       lambda x, y: (-0.4 * y * env(x, y), 0.4 * x * env(x, y))),
            ("far-field passive",    lambda x, y: (0.4 * env_far(x, y), 0 * x)),
        ]),
        ("2-NULL CORONAL SEPARATOR", f_sep, [
            ("rotational twist",     lambda x, y: (-0.4 * y * env(x, y), 0.4 * x * env(x, y))),
            ("antisym shear x->y",   lambda x, y: (0 * x, 0.4 * np.tanh(x / 0.5) * env(x, y))),
            ("cross-domain y->x",    lambda x, y: (0.4 * np.tanh(y / 0.5) * env(x, y), 0 * x)),
            ("far-field passive",    lambda x, y: (0.4 * env_far(x, y), 0 * x)),
        ]),
    ]

    xs = np.linspace(-1.82, 1.82, 34); ys = np.linspace(-1.82, 1.82, 34)
    dxp = xs[1] - xs[0]; X, Y = np.meshgrid(xs, ys, indexing='ij')
    pts_xy = np.stack([X.ravel(), Y.ravel()], axis=-1)

    all_vpred, all_iabs, all_ecor, all_jcor = [], [], [], []
    for tname, fld, flist in canonical:
        ns, ss = certified_skeleton(fld)
        tr = trace_jacobi_compliance_batch(fld, pts_xy, ds=0.028, max_steps=240)
        qmax = float(np.max(tr['Q'][tr['status'] > 0]))
        print(f"\n  [{tname}] (nulls={len(ns)}, seps={len(ss)}, Qmax={qmax:.0f})")
        v_loc, i_loc, e_loc = [], [], []
        for fname, vf in flist:
            cp, _, ok = eval_1form_batch(tr, vf)
            cx = cp[:, 0].reshape(34, 34); cy = cp[:, 1].reshape(34, 34)
            Ic = (0.5 * (cx[:-1, :-1] + cx[1:, :-1]) + 0.5 * (cy[1:, :-1] + cy[1:, 1:])
                  - 0.5 * (cx[:-1, 1:] + cx[1:, 1:]) - 0.5 * (cy[:-1, :-1] + cy[:-1, 1:])) * dxp
            Bz = tr['B0z'].reshape(34, 34)
            Bzc = 0.25 * (Bz[:-1, :-1] + Bz[1:, :-1] + Bz[:-1, 1:] + Bz[1:, 1:])
            okc = ok.reshape(34, 34)[:-1, :-1] & ok.reshape(34, 34)[1:, 1:] & (np.abs(Bzc) > 0.05)
            dchic = tr['dchi'].reshape(34, 34)[:-1, :-1]
            Vp = np.abs(np.where(okc, Ic / (np.abs(Bzc) * dxp * dxp + 1e-12), 0.0)) * dchic
            V99 = float(np.percentile(Vp[okc], 99))
            Iabs = float(np.sum(np.abs(Ic[okc])))

            mhd = run_mf3d_anom(fld, vf, Nx=22, Ny=22, Nz=14, T_drive=0.60, T_relax=0.35)
            assert mhd['max_divB'] < 1e-13
            kc = np.where(mhd['nodes'][2] >= 0.22)[0]
            Ecor = float(np.sum(mhd['E_ohm_relax_3d'][:, :, kc]) * mhd['dV'])
            Jcor = float(np.max(mhd['Jmag_drive'][:, :, kc]))
            v_loc.append(V99); i_loc.append(Iabs); e_loc.append(Ecor)
            all_vpred.append(V99); all_iabs.append(Iabs); all_ecor.append(Ecor); all_jcor.append(Jcor)
            print(f"    {fname:22s} | PRED Iabs={Iabs:5.2f}, V99={V99:6.3f} | MHD Jcor={Jcor:.3f}, E_cor={Ecor:.3e}, divB={mhd['max_divB']:.1e}")
        rho_i = spearmanr(i_loc, e_loc)[0]
        rho_v = spearmanr(v_loc, e_loc)[0]
        print(f"    -> Within-topology Spearman(Iabs, E_cor) = {rho_i:.3f}, Spearman(V99, E_cor) = {rho_v:.3f}")
        assert rho_i >= 0.99 and rho_v >= 0.79

    rho_pool_ie = spearmanr(all_iabs, all_ecor)[0]
    rho_pool_ve = spearmanr(all_vpred, all_ecor)[0]
    rho_pool_ij = spearmanr(all_iabs, all_jcor)[0]
    print(f"\n  Pooled 12-run canonical benchmark: Spearman(Iabs, E_cor) = {rho_pool_ie:.3f}, "
          f"Spearman(V99, E_cor) = {rho_pool_ve:.3f}, Spearman(Iabs, J_cor) = {rho_pool_ij:.3f}")
    assert rho_pool_ie > 0.90 and rho_pool_ve > 0.85 and rho_pool_ij > 0.85


# ==============================================================================
# PART 2: Resolution-Independence Proof & Dual-Pathology Verification
# ==============================================================================
def run_part2():
    print("\n" + "=" * 78)
    print("PART 2: RESOLUTION INDEPENDENCE (POINCARE FAILURE, GRID CONVERGENCE, SOLAR CYCLE)")
    print("=" * 78)

    # 2A. Close opposite-sign null pair missed by coarse Poincare grid (Barnes & Dissauer 2026)
    f_pair = MCTField([(-1.2, -0.04, 0.0, -0.25), (+4.8, +0.04, 0.0, -0.55)], B_ext=(0.0, 0.0, -0.405))
    ns_p, _ = certified_skeleton(f_pair, bounds=((-1.5, 1.5), (-1.5, 1.5), (0.02, 2.0)), n_grid=12, find_seps=False)
    g_p = {N: len(find_nulls_grid_poincare(f_pair, [(-1.5, 1.5), (-1.5, 1.5), (0.02, 2.0)], N, N, N)) for N in (10, 14, 18, 24, 32, 48)}
    print(f"2A. Opposite-sign pair (exact={len(ns_p)}, signs={[n['sign'] for n in ns_p]}): grid Poincare counts = {g_p}")
    assert len(ns_p) == 2 and g_p[10] == 0 and g_p[48] == 2

    # Cluster + Intercluster combined field (Parnell et al. 2024 + Barnes & Dissauer 2026)
    f_ci = MCTField([
        (+10.0, -1.1, 0.0, -0.90), (-10.0, +1.1, 0.0, -0.90),
        (-4.0, -1.0, +0.2, -0.22), (+4.0, +1.0, -0.2, -0.22),
        (-0.22, -0.02, +1.25, -0.14), (+0.85, +0.02, +1.25, -0.32),
    ], B_ext=(0.0, 0.0, -0.06))
    ns_ci, ss_ci = certified_skeleton(f_ci, bounds=((-2, 2), (-2, 2), (0.02, 2.2)), n_grid=12)
    g_ci = {N: len(find_nulls_grid_poincare(f_ci, [(-2, 2), (-2, 2), (0.02, 2.2)], N, N, max(8, int(N * 0.6)))) for N in (10, 14, 18, 24, 32, 48)}
    print(f"    Cluster+Intercluster (exact nulls={len(ns_ci)}, seps={len(ss_ci)}): grid Poincare counts = {g_ci}")
    assert len(ns_ci) == 3 and g_ci[24] == 2 and g_ci[48] == 3

    # 2B. Grid-resolution convergence of Rule I & Rule II fractions on SWEB-1 (5 nulls, 3 separators!)
    print("\n2B. 3D MF MHD Grid-Resolution Convergence on Multi-Site S-Web (5 nulls, 3 separators):")
    f_sw = MCTField([
        (+9.5, -1.15, -0.30, -0.85), (-9.5, +1.15, -0.30, -0.85),
        (-3.8, -1.05, -0.10, -0.22), (+3.8, +1.05, -0.50, -0.22),
        (-2.5, -1.10, +1.10, -0.32), (-2.2, +0.80, +1.15, -0.32),
        (+4.0, -0.10, +1.00, -0.45),
    ], B_ext=(0.0, 0.0, 0.26))
    ns_sw, ss_sw = certified_skeleton(f_sw)
    vf_sw = make_convective_flow(seed=810, amp=0.35)
    print(f"    Continuous exact skeleton: {len(ns_sw)} nulls, {len(ss_sw)} separators (lens={[round(s['length'],3) for s in ss_sw]})")
    conv_r1_e, conv_r1_p = [], []
    for (Nx, Ny, Nz) in ((16, 16, 12), (20, 20, 14), (24, 24, 16), (28, 28, 18)):
        m = run_mf3d_anom(f_sw, vf_sw, Nx=Nx, Ny=Ny, Nz=Nz, T_drive=0.60, T_relax=0.35)
        p = classify_exact_all_rules(f_sw, ns_sw, ss_sw, vf_sw, m, Np=40)
        r1 = p['rules']['I']
        conv_r1_e.append((r1['f_E_ohm']['SEP'], r1['f_E_ohm']['NULL'], r1['f_E_ohm']['QSL']))
        conv_r1_p.append((r1['f_Phi_slip']['SEP'], r1['f_Phi_slip']['NULL'], r1['f_Phi_slip']['QSL']))
        print(f"    Grid {Nx}x{Ny}x{Nz} (Np=40, t={m['elapsed']:.2f}s) | "
              f"R1_E=(S:{r1['f_E_ohm']['SEP']:.3f}, N:{r1['f_E_ohm']['NULL']:.3f}, Q:{r1['f_E_ohm']['QSL']:.3f}) | "
              f"R1_Phi=(S:{r1['f_Phi_slip']['SEP']:.3f}, N:{r1['f_Phi_slip']['NULL']:.3f}, Q:{r1['f_Phi_slip']['QSL']:.3f}) | "
              f"PRED=(S:{r1['f_Phi_pred']['SEP']:.3f}, N:{r1['f_Phi_pred']['NULL']:.3f}, Q:{r1['f_Phi_pred']['QSL']:.3f})")
    max_diff_e = max(abs(a - b) for a, b in zip(conv_r1_e[-2], conv_r1_e[-1]))
    max_diff_p = max(abs(a - b) for a, b in zip(conv_r1_p[-2], conv_r1_p[-1]))
    print(f"    Finest-pair max fraction shift (24->28): Delta_f_E = {max_diff_e:.3f}, Delta_f_Phi = {max_diff_p:.3f}")
    assert max_diff_e < 0.05 and max_diff_p < 0.05

    # 2C. Solar-Max vs Solar-Min Magnetic-Carpet Trend Reversal (Freed 2015 vs Platten 2014)
    print("\n2C. Solar-Max vs Solar-Min Magnetic-Carpet Resolution Trend Reversal:")
    def build_cycle(n_carpet, q_c=0.055, a_c=0.05, d_c=0.038, seed=101):
        rng = np.random.default_rng(seed)
        ch_max = [
            (+10.0, -1.1, -0.4, -0.80), (-10.0, +1.1, -0.4, -0.80),
            (-3.8, -1.0, -0.2, -0.22), (+3.8, +1.0, -0.6, -0.22),
            (+6.0, -0.7, +0.9, -0.55), (-6.0, +0.7, +0.9, -0.55),
            (-2.2, -0.6, +1.0, -0.25), (+2.2, +0.6, +0.8, -0.25),
        ]
        ch_min = [(+3.0, -1.0, 0.0, -0.75), (-3.0, +1.0, 0.0, -0.75), (-1.2, -0.8, +0.5, -0.35)]
        for k in range(n_carpet):
            xc = rng.uniform(-1.5, 1.5); yc = rng.uniform(-1.5, 1.5); ang = rng.uniform(0, 2 * np.pi)
            dx_c = a_c * np.cos(ang); dy_c = a_c * np.sin(ang)
            ch_min.append((+q_c, xc - dx_c, yc - dy_c, -d_c)); ch_min.append((-q_c, xc + dx_c, yc + dy_c, -d_c))
            if k < n_carpet // 3:
                ch_max.append((+q_c, xc - dx_c, yc - dy_c, -d_c)); ch_max.append((-q_c, xc + dx_c, yc + dy_c, -d_c))
        return MCTField(ch_max, B_ext=(0.0, 0.0, 0.18)), MCTField(ch_min, B_ext=(0.0, 0.0, 0.18))

    vf_cyc = make_convective_flow(seed=19, amp=0.35)
    cyc_rows = []
    for nc in (0, 8, 16, 24):
        fmax, fmin = build_cycle(nc)
        n_max, _ = certified_skeleton(fmax, bounds=((-1.9, 1.9), (-1.9, 1.9), (0.01, 2.2)), n_grid=12, find_seps=False)
        n_min, _ = certified_skeleton(fmin, bounds=((-1.9, 1.9), (-1.9, 1.9), (0.01, 2.2)), n_grid=12, find_seps=False)
        m_max = run_mf3d_anom(fmax, vf_cyc, Nx=20, Ny=20, Nz=14, T_drive=0.50, T_relax=0.30)
        m_min = run_mf3d_anom(fmin, vf_cyc, Nx=20, Ny=20, Nz=14, T_drive=0.50, T_relax=0.30)
        kc = np.where(m_max['nodes'][2] >= 0.25)[0]
        Emax = float(np.sum(m_max['E_ohm_relax_3d'][:, :, kc]) * m_max['dV'])
        Emin = float(np.sum(m_min['E_ohm_relax_3d'][:, :, kc]) * m_min['dV'])
        nh_max = sum(1 for n in n_max if n['pos'][2] > 0.20)
        nh_min = sum(1 for n in n_min if n['pos'][2] > 0.20)
        trend = "MAX>MIN" if len(n_max) > len(n_min) else "MIN>MAX"
        cyc_rows.append((nc, len(n_max), len(n_min), nh_max, nh_min, Emax, Emin))
        print(f"    N_carpet={nc:2d} | TOTAL NULLS: Max={len(n_max):2d} vs Min={len(n_min):2d} ({trend}) | "
              f"HIGH(z>0.2): Max={nh_max} vs Min={nh_min} | E_cor(z>=0.25): Max={Emax:.3e}, Min={Emin:.3e}")
    assert cyc_rows[0][1] > cyc_rows[0][2]   # coarse magnetogram: Max > Min (Freed et al. 2015)
    assert cyc_rows[-1][2] > cyc_rows[-1][1] # resolved carpet: Min > Max (Platten et al. 2014 reversal!)
    assert all(r[3] == 2 and r[4] == 1 for r in cyc_rows)  # high-altitude nulls strictly invariant!
    assert abs(cyc_rows[2][5] - cyc_rows[0][5]) / cyc_rows[0][5] < 0.02  # E_max invariant within 2% up to N_carpet=16!


# ==============================================================================
# PART 3: 16-Member Representative Complex Coronal Ensemble Census
# ==============================================================================
def run_part3():
    print("\n" + "=" * 78)
    print("PART 3: 16-MEMBER REPRESENTATIVE CORONAL ENSEMBLE CENSUS (RULES I, II, III)")
    print("=" * 78)

    ens = []
    # 8 Closed Multipolar Active Regions (AR-1..AR-8)
    for k in range(8):
        rng = np.random.default_rng(900 + k)
        ang = rng.uniform(0, 2 * np.pi); ca, sa = np.cos(ang), np.sin(ang)
        def rot(x, y, c=ca, s=sa): return (x * c - y * s, x * s + y * c)
        Q0 = rng.uniform(9.6, 10.6)
        charges = []
        if k < 4:
            sx = rng.uniform(1.095, 1.105); qp = Q0 * rng.uniform(0.399, 0.405); yo = rng.uniform(0.195, 0.205)
            charges += [
                (+Q0, *rot(-sx, 0.0), -0.90), (-Q0, *rot(+sx, 0.0), -0.90),
                (-qp, *rot(-sx + 0.10, +yo), -0.22), (+qp, *rot(+sx - 0.10, -yo), -0.22),
            ]
            if k in (2, 3):
                charges += [(+2.2, *rot(-0.5, +1.40), -0.40), (-2.2, *rot(+0.5, +1.40), -0.40)]
            bext = (0.0, 0.0, 0.0)
        elif k < 6:
            sx = 1.12; qp = Q0 * rng.uniform(0.26, 0.30)
            charges += [
                (+Q0, *rot(-sx, 0.0), -0.90), (-Q0, *rot(+sx, 0.0), -0.90),
                (-qp, *rot(-sx + 0.10, +0.20), -0.22), (+qp, *rot(+sx - 0.10, -0.20), -0.22),
            ]
            bext = (0.0, 0.0, rng.uniform(-0.02, 0.02))
        else:
            qi = Q0 * rng.uniform(0.38, 0.45)
            charges += [
                (+Q0, *rot(-1.2, -0.15), -0.55), (-Q0, *rot(+1.2, +0.15), -0.55),
                (-qi, *rot(-0.35, +0.20), -0.35), (+qi, *rot(+0.35, -0.20), -0.35),
            ]
            bgx, bgy = rot(0.0, rng.uniform(0.15, 0.23))
            bext = (bgx, bgy, 0.0)
        ens.append((f"AR-{k + 1}", "AR", MCTField(charges, B_ext=bext), make_convective_flow(seed=610 + k, amp=0.35)))

    # 8 Open-Closed S-Web Coronas (SW-1..SW-8)
    for k in range(8):
        rng = np.random.default_rng(950 + k)
        ang = rng.uniform(0, 2 * np.pi); ca, sa = np.cos(ang), np.sin(ang)
        def rot(x, y, c=ca, s=sa): return (x * c - y * s, x * s + y * c)
        if k < 5:
            sc = rng.uniform(0.97, 1.03); Q0 = 9.5 * sc
            qp = 3.8 * sc * rng.uniform(0.99, 1.01); bz_open = 0.26 * sc * rng.uniform(0.98, 1.02)
            charges = [
                (+Q0, *rot(-1.15, -0.30), -0.85), (-Q0, *rot(+1.15, -0.30), -0.85),
                (-qp, *rot(-1.05, -0.10), -0.22), (+qp, *rot(+1.05, -0.50), -0.22),
                (-2.5 * sc, *rot(-1.10, +1.10), -0.32), (-2.2 * sc, *rot(+0.80, +1.15), -0.32),
                (+4.0 * sc, *rot(-0.10, +1.00), -0.45),
            ]
        else:
            Q0 = rng.uniform(7.5, 9.5); bz_open = rng.uniform(0.24, 0.30)
            charges = [
                (+Q0, *rot(-1.05, -0.45), -0.75), (-Q0, *rot(+1.05, -0.45), -0.75),
                (-rng.uniform(2.4, 3.0), *rot(-0.90, +1.05), -0.34),
                (+rng.uniform(3.4, 4.2), *rot(+0.45, +0.95), -0.42),
                (-rng.uniform(2.2, 2.8), *rot(+1.25, +0.85), -0.34),
            ]
        ens.append((f"SW-{k + 1}", "SWEB", MCTField(charges, B_ext=(0.0, 0.0, bz_open)), make_convective_flow(seed=810 + k, amp=0.35)))

    rows = []
    tot_n = 0; tot_s = 0; tot_iso = 0
    for name, reg, fld, vf in ens:
        ns, ss = certified_skeleton(fld, bounds=((-2, 2), (-2, 2), (0.02, 2.2)), n_grid=11)
        sn = set()
        for s in ss:
            sn.add(s['pos_idx']); sn.add(s['neg_idx'])
        tot_n += len(ns); tot_s += len(ss); tot_iso += (len(ns) - len(sn))
        mhd = run_mf3d_anom(fld, vf, Nx=22, Ny=22, Nz=14, T_drive=0.60, T_relax=0.35)
        assert mhd['max_divB'] < 1e-13
        part = classify_exact_all_rules(fld, ns, ss, vf, mhd, Np=32)
        r1 = part['rules']['I']
        rows.append((name, reg, part))
        print(f"  {name:5s} ({reg:4s}) | N={len(ns):2d} (iso={len(ns)-len(sn)}), S={len(ss):2d}, Open={part['open_frac']:.2f} | "
              f"R1_E=(S:{r1['f_E_ohm']['SEP']:.2f}, N:{r1['f_E_ohm']['NULL']:.2f}, Q:{r1['f_E_ohm']['QSL']:.2f}) | "
              f"R1_Phi=(S:{r1['f_Phi_slip']['SEP']:.2f}, N:{r1['f_Phi_slip']['NULL']:.2f}, Q:{r1['f_Phi_slip']['QSL']:.2f}) | "
              f"R1_GMR=(S:{r1['f_Phi_GMR']['SEP']:.2f}, N:{r1['f_Phi_GMR']['NULL']:.2f}, Q:{r1['f_Phi_GMR']['QSL']:.2f}) | "
              f"PRED=(S:{r1['f_Phi_pred']['SEP']:.2f}, N:{r1['f_Phi_pred']['NULL']:.2f}, Q:{r1['f_Phi_pred']['QSL']:.2f})")

    print(f"\nTOPOLOGY CENSUS (16 fields): total_nulls={tot_n} ({tot_iso} isolated), total_separators={tot_s}, seps/null={tot_s / tot_n:.2f}")
    assert tot_n >= 40 and tot_s >= 15

    for sub_lbl, flt in (("AR (8)", lambda r: r[1] == "AR"),
                         ("SWEB (8)", lambda r: r[1] == "SWEB"),
                         ("ALL (16)", lambda r: True)):
        sub = [r[2] for r in rows if flt(r)]
        print(f"\n--- {sub_lbl} ---")
        for rule in ('I', 'II', 'III'):
            for key in ('f_Phi_slip', 'f_Phi_GMR', 'f_Phi_pred', 'f_E_ohm', 'f_E_tot', 'f_E_pred'):
                vals = [[x['rules'][rule][key][c] for x in sub] for c in ('SEP', 'NULL', 'QSL')]
                means = [np.mean(v) * 100 for v in vals]
                ses = [np.std(v, ddof=1) / np.sqrt(len(sub)) * 100 for v in vals]
                assert abs(sum(means) - 100.0) < 1e-6
                print(f"  Rule {rule:3s} {key:10s}: SEP={means[0]:5.1f}+/-{ses[0]:4.1f}%, NULL={means[1]:5.1f}+/-{ses[1]:4.1f}%, QSL={means[2]:5.1f}+/-{ses[2]:4.1f}%")

    print("\nA Priori 1-Form Criterion vs 3D Resistive MF MHD Correlations (N=48 class shares):")
    for rule in ('I', 'II', 'III'):
        pp, mp, pe, me = [], [], [], []
        for _, _, p in rows:
            for c in ('SEP', 'NULL', 'QSL'):
                pp.append(p['rules'][rule]['f_Phi_pred'][c]); mp.append(p['rules'][rule]['f_Phi_slip'][c])
                pe.append(p['rules'][rule]['f_E_pred'][c]);   me.append(p['rules'][rule]['f_E_ohm'][c])
        rp, _ = pearsonr(pp, mp); rsp, _ = spearmanr(pp, mp)
        re, _ = pearsonr(pe, me); rse, _ = spearmanr(pe, me)
        print(f"  Rule {rule:3s}: Flux r={rp:.3f} (rho_S={rsp:.3f}) | Energy r={re:.3f} (rho_S={rse:.3f})")
        assert rp > 0.95 and re > 0.85


if __name__ == "__main__":
    t_all = time.time()
    run_part1()
    run_part2()
    run_part3()
    elapsed = time.time() - t_all
    print("\n" + "=" * 78)
    print(f"ALL PC-004824 VERIFICATIONS PASSED! Total runtime: {elapsed:.2f} s")
    print("=" * 78)
