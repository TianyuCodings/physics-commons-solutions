#!/usr/bin/env python3
"""
Backward-Euler stabilized unequal-sphere Lubrication-Flow Discrete Element Method
(LF-DEM) in 2D monolayers and 3D suspensions.

Supports both:
  - Fast Numba-JIT full-step kernel + warm-started block-Jacobi PCG (when numba is installed)
  - Pure-NumPy/SciPy reference solver using LAPACK Cholesky (zero numba dependency)

Both paths implement the exact same equations of motion and overlap-free FIRE
staged-inflation initialization, agreeing per step to < 1e-7 (PCG tol=1e-8).
"""
import math
import os
import numpy as np
from scipy import linalg

if os.environ.get('PC7923_DISABLE_NUMBA', '0') == '1':
    HAS_NUMBA = False
else:
    try:
        import numba as nb
        HAS_NUMBA = True
    except ImportError:
        HAS_NUMBA = False


# =============================================================================
# 1. Pure-NumPy Pair Finding & FIRE Staged-Inflation Overlap Relaxation
# =============================================================================

def _find_pairs_le_vec(pos, rad, L, gamma_shift, h_cut, r_rep_cut, dim):
    dx = pos[None, :, 0] - pos[:, None, 0]
    dy = pos[None, :, 1] - pos[:, None, 1]
    sy = np.round(dy / L[1])
    dy -= sy * L[1]
    dx -= sy * (gamma_shift * L[1])
    dx -= L[0] * np.round(dx / L[0])
    d2 = dx * dx + dy * dy
    if dim == 3:
        dz = pos[None, :, 2] - pos[:, None, 2]
        dz -= L[2] * np.round(dz / L[2])
        d2 += dz * dz
    s = rad[:, None] + rad[None, :]
    rc = np.maximum(s * (1.0 + 0.5 * h_cut), s + r_rep_cut)
    mask = np.triu(d2 < rc * rc, k=1)
    pi, pj = np.nonzero(mask)
    if dim == 2:
        dr = np.column_stack((dx[pi, pj], dy[pi, pj]))
    else:
        dr = np.column_stack((dx[pi, pj], dy[pi, pj], dz[pi, pj]))
    return pi.astype(np.int64), pj.astype(np.int64), dr


def _fire_relax_np(pos, rad, L, dim, max_iter=1500, tol_ov=1e-4):
    N = len(pos)
    vel = np.zeros_like(pos)
    dt = 0.08
    dt_max = 0.35
    alpha = 0.1
    n_pos = 0
    max_rel = 1.0
    for _ in range(max_iter):
        pi, pj, dr = _find_pairs_le_vec(pos, rad, L, 0.0, 0.0, 0.0, dim)
        if len(pi) == 0:
            max_rel = 0.0
            break
        dist = np.maximum(np.linalg.norm(dr, axis=1), 1e-12)
        s = rad[pi] + rad[pj]
        ov = s - dist
        m = ov > 0.0
        if not np.any(m):
            max_rel = 0.0
            break
        pi, pj, dr, dist, s, ov = pi[m], pj[m], dr[m], dist[m], s[m], ov[m]
        rel = 2.0 * ov / s
        max_rel = float(np.max(rel))
        if max_rel < tol_ov:
            break
        fvec = (rel / dist)[:, None] * dr
        F = np.zeros_like(pos)
        for d in range(dim):
            np.add.at(F[:, d], pi, -fvec[:, d])
            np.add.at(F[:, d], pj, fvec[:, d])
        vel += dt * F
        P = float(np.sum(vel * F))
        vn2 = float(np.sum(vel * vel))
        fn2 = float(np.sum(F * F))
        if fn2 > 1e-30:
            vel = (1.0 - alpha) * vel + alpha * math.sqrt(vn2 / fn2) * F
        if P > 0.0:
            n_pos += 1
            if n_pos > 5:
                dt = min(dt * 1.1, dt_max)
                alpha *= 0.99
        else:
            n_pos = 0
            dt = max(dt * 0.5, 1e-3)
            alpha = 0.1
            vel[:] = 0.0
        pos = (pos + dt * vel) % L[None, :]
    return pos, max_rel


# =============================================================================
# 2. Numba-JIT Kernels (FIRE, Full-Step Assembly + Block-Jacobi PCG)
# =============================================================================

if HAS_NUMBA:
    @nb.njit(cache=True)
    def _fire_relax_2d_nb(pos, rad, Lx, Ly, max_iter=3500, tol_ov=1e-4):
        N = pos.shape[0]
        vel = np.zeros((N, 2), dtype=np.float64)
        F = np.zeros((N, 2), dtype=np.float64)
        dt = 0.08; dt_max = 0.35; alpha = 0.1; n_pos = 0
        inv_Lx = 1.0 / Lx; inv_Ly = 1.0 / Ly
        max_rel = 1.0
        for _ in range(max_iter):
            for i in range(N):
                F[i, 0] = 0.0; F[i, 1] = 0.0
            max_rel = 0.0
            for i in range(N - 1):
                xi = pos[i, 0]; yi = pos[i, 1]; ai = rad[i]
                for j in range(i + 1, N):
                    dx = pos[j, 0] - xi; dy = pos[j, 1] - yi
                    dx -= Lx * math.floor(dx * inv_Lx + 0.5)
                    dy -= Ly * math.floor(dy * inv_Ly + 0.5)
                    s = ai + rad[j]
                    d2 = dx * dx + dy * dy
                    if d2 < s * s:
                        d = math.sqrt(d2) if d2 > 1e-24 else 1e-12
                        rel = 2.0 * (s - d) / s
                        if rel > max_rel:
                            max_rel = rel
                        fac = rel / d
                        fx = fac * dx; fy = fac * dy
                        F[i, 0] -= fx; F[i, 1] -= fy
                        F[j, 0] += fx; F[j, 1] += fy
            if max_rel < tol_ov:
                break
            P = 0.0; vn2 = 0.0; fn2 = 0.0
            for i in range(N):
                vel[i, 0] += dt * F[i, 0]; vel[i, 1] += dt * F[i, 1]
                P += vel[i, 0] * F[i, 0] + vel[i, 1] * F[i, 1]
                vn2 += vel[i, 0] * vel[i, 0] + vel[i, 1] * vel[i, 1]
                fn2 += F[i, 0] * F[i, 0] + F[i, 1] * F[i, 1]
            if fn2 > 1e-30:
                sc = alpha * math.sqrt(vn2 / fn2); oma = 1.0 - alpha
                for i in range(N):
                    vel[i, 0] = oma * vel[i, 0] + sc * F[i, 0]
                    vel[i, 1] = oma * vel[i, 1] + sc * F[i, 1]
            if P > 0.0:
                n_pos += 1
                if n_pos > 5:
                    dt = min(dt * 1.1, dt_max); alpha *= 0.99
            else:
                n_pos = 0; dt = max(dt * 0.5, 1e-3); alpha = 0.1
                for i in range(N):
                    vel[i, 0] = 0.0; vel[i, 1] = 0.0
            for i in range(N):
                nx = (pos[i, 0] + dt * vel[i, 0]) % Lx
                ny = (pos[i, 1] + dt * vel[i, 1]) % Ly
                pos[i, 0] = nx if nx >= 0.0 else nx + Lx
                pos[i, 1] = ny if ny >= 0.0 else ny + Ly
        return pos, max_rel

    @nb.njit(cache=True)
    def _fire_relax_3d_nb(pos, rad, Lx, Ly, Lz, max_iter=3500, tol_ov=1e-4):
        N = pos.shape[0]
        vel = np.zeros((N, 3), dtype=np.float64)
        F = np.zeros((N, 3), dtype=np.float64)
        dt = 0.08; dt_max = 0.35; alpha = 0.1; n_pos = 0
        inv_Lx = 1.0 / Lx; inv_Ly = 1.0 / Ly; inv_Lz = 1.0 / Lz
        max_rel = 1.0
        for _ in range(max_iter):
            for i in range(N):
                F[i, 0] = 0.0; F[i, 1] = 0.0; F[i, 2] = 0.0
            max_rel = 0.0
            for i in range(N - 1):
                xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]; ai = rad[i]
                for j in range(i + 1, N):
                    dx = pos[j, 0] - xi; dy = pos[j, 1] - yi; dz = pos[j, 2] - zi
                    dx -= Lx * math.floor(dx * inv_Lx + 0.5)
                    dy -= Ly * math.floor(dy * inv_Ly + 0.5)
                    dz -= Lz * math.floor(dz * inv_Lz + 0.5)
                    s = ai + rad[j]
                    d2 = dx * dx + dy * dy + dz * dz
                    if d2 < s * s:
                        d = math.sqrt(d2) if d2 > 1e-24 else 1e-12
                        rel = 2.0 * (s - d) / s
                        if rel > max_rel:
                            max_rel = rel
                        fac = rel / d
                        fx = fac * dx; fy = fac * dy; fz = fac * dz
                        F[i, 0] -= fx; F[i, 1] -= fy; F[i, 2] -= fz
                        F[j, 0] += fx; F[j, 1] += fy; F[j, 2] += fz
            if max_rel < tol_ov:
                break
            P = 0.0; vn2 = 0.0; fn2 = 0.0
            for i in range(N):
                vel[i, 0] += dt * F[i, 0]; vel[i, 1] += dt * F[i, 1]; vel[i, 2] += dt * F[i, 2]
                P += vel[i, 0] * F[i, 0] + vel[i, 1] * F[i, 1] + vel[i, 2] * F[i, 2]
                vn2 += vel[i, 0] * vel[i, 0] + vel[i, 1] * vel[i, 1] + vel[i, 2] * vel[i, 2]
                fn2 += F[i, 0] * F[i, 0] + F[i, 1] * F[i, 1] + F[i, 2] * F[i, 2]
            if fn2 > 1e-30:
                sc = alpha * math.sqrt(vn2 / fn2); oma = 1.0 - alpha
                for i in range(N):
                    vel[i, 0] = oma * vel[i, 0] + sc * F[i, 0]
                    vel[i, 1] = oma * vel[i, 1] + sc * F[i, 1]
                    vel[i, 2] = oma * vel[i, 2] + sc * F[i, 2]
            if P > 0.0:
                n_pos += 1
                if n_pos > 5:
                    dt = min(dt * 1.1, dt_max); alpha *= 0.99
            else:
                n_pos = 0; dt = max(dt * 0.5, 1e-3); alpha = 0.1
                for i in range(N):
                    vel[i, 0] = 0.0; vel[i, 1] = 0.0; vel[i, 2] = 0.0
            for i in range(N):
                nx = (pos[i, 0] + dt * vel[i, 0]) % Lx
                ny = (pos[i, 1] + dt * vel[i, 1]) % Ly
                nz = (pos[i, 2] + dt * vel[i, 2]) % Lz
                pos[i, 0] = nx if nx >= 0.0 else nx + Lx
                pos[i, 1] = ny if ny >= 0.0 else ny + Ly
                pos[i, 2] = nz if nz >= 0.0 else nz + Lz
        return pos, max_rel

    @nb.njit(cache=True)
    def _matvec_2d_nb(N, rad, ia, ja, nx, ny, XA, YA, bi, bj, YCii, YCjj, YCij, x, y):
        for i in range(N):
            a = rad[i]
            y[3 * i] = a * x[3 * i]
            y[3 * i + 1] = a * x[3 * i + 1]
            y[3 * i + 2] = (4.0 / 3.0) * a * a * a * x[3 * i + 2]
        Ma = len(ia)
        for k in range(Ma):
            i = ia[k]; j = ja[k]
            i0 = 3 * i; j0 = 3 * j
            nxk = nx[k]; nyk = ny[k]; txk = -nyk; tyk = nxk
            dux = x[i0] - x[j0]; duy = x[i0 + 1] - x[j0 + 1]
            omi = x[i0 + 2]; omj = x[j0 + 2]
            un = nxk * dux + nyk * duy
            ut = txk * dux + tyk * duy
            fn = XA[k] * un
            ft = YA[k] * ut + bi[k] * omi + bj[k] * omj
            fx = fn * nxk + ft * txk; fy = fn * nyk + ft * tyk
            y[i0] += fx; y[i0 + 1] += fy
            y[j0] -= fx; y[j0 + 1] -= fy
            y[i0 + 2] += bi[k] * ut + YCii[k] * omi + YCij[k] * omj
            y[j0 + 2] += bj[k] * ut + YCij[k] * omi + YCjj[k] * omj

    @nb.njit(cache=True)
    def _pcg_2d_nb(N, rad, ia, ja, nx, ny, XA, YA, bi, bj, YCii, YCjj, YCij, Dinv, b, x, tol=1e-8, max_iter=2500):
        n = 3 * N
        bnorm2 = 0.0
        for idx in range(n):
            bnorm2 += b[idx] * b[idx]
        if bnorm2 < 1e-60:
            for idx in range(n):
                x[idx] = 0.0
            return 0
        thresh = (tol * tol) * bnorm2
        Ap = np.empty(n, dtype=np.float64)
        _matvec_2d_nb(N, rad, ia, ja, nx, ny, XA, YA, bi, bj, YCii, YCjj, YCij, x, Ap)
        r = np.empty(n, dtype=np.float64)
        z = np.empty(n, dtype=np.float64)
        p = np.empty(n, dtype=np.float64)
        rnorm2 = 0.0
        for idx in range(n):
            rv = b[idx] - Ap[idx]; r[idx] = rv; rnorm2 += rv * rv
        if rnorm2 <= thresh:
            return 0
        rz = 0.0
        for i in range(N):
            i0 = 3 * i
            r0 = r[i0]; r1 = r[i0 + 1]; r2 = r[i0 + 2]
            z0 = Dinv[i, 0, 0] * r0 + Dinv[i, 0, 1] * r1 + Dinv[i, 0, 2] * r2
            z1 = Dinv[i, 1, 0] * r0 + Dinv[i, 1, 1] * r1 + Dinv[i, 1, 2] * r2
            z2 = Dinv[i, 2, 0] * r0 + Dinv[i, 2, 1] * r1 + Dinv[i, 2, 2] * r2
            z[i0] = z0; z[i0 + 1] = z1; z[i0 + 2] = z2
            p[i0] = z0; p[i0 + 1] = z1; p[i0 + 2] = z2
            rz += r0 * z0 + r1 * z1 + r2 * z2
        for it in range(1, max_iter + 1):
            _matvec_2d_nb(N, rad, ia, ja, nx, ny, XA, YA, bi, bj, YCii, YCjj, YCij, p, Ap)
            pAp = 0.0
            for idx in range(n):
                pAp += p[idx] * Ap[idx]
            if pAp <= 1e-30:
                return it
            alpha = rz / pAp
            rnorm2 = 0.0
            for idx in range(n):
                x[idx] += alpha * p[idx]
                rv = r[idx] - alpha * Ap[idx]
                r[idx] = rv; rnorm2 += rv * rv
            if rnorm2 <= thresh:
                return it
            rz_new = 0.0
            for i in range(N):
                i0 = 3 * i
                r0 = r[i0]; r1 = r[i0 + 1]; r2 = r[i0 + 2]
                z0 = Dinv[i, 0, 0] * r0 + Dinv[i, 0, 1] * r1 + Dinv[i, 0, 2] * r2
                z1 = Dinv[i, 1, 0] * r0 + Dinv[i, 1, 1] * r1 + Dinv[i, 1, 2] * r2
                z2 = Dinv[i, 2, 0] * r0 + Dinv[i, 2, 1] * r1 + Dinv[i, 2, 2] * r2
                z[i0] = z0; z[i0 + 1] = z1; z[i0 + 2] = z2
                rz_new += r0 * z0 + r1 * z1 + r2 * z2
            beta = rz_new / rz
            for idx in range(n):
                p[idx] = z[idx] + beta * p[idx]
            rz = rz_new
        return max_iter

    @nb.njit(cache=True)
    def _step_2d_nb(pos, rad, Lx, Ly, Lz_mono, phi, mu, sigma_tilde, k_n, k_t, F0,
                    lam_rep, r_rep_cut, delta_lub, h_lub_cut, gamma_shift, dt,
                    old_keys, old_xi, u_E, u_CR):
        N = pos.shape[0]
        inv_Lx = 1.0 / Lx; inv_Ly = 1.0 / Ly; gLy = gamma_shift * Ly
        # Pass 1: count active interaction pairs & contacts
        M = 0
        for i in range(N - 1):
            xi = pos[i, 0]; yi = pos[i, 1]; ai = rad[i]
            for j in range(i + 1, N):
                dx = pos[j, 0] - xi; dy = pos[j, 1] - yi
                sy = math.floor(dy * inv_Ly + 0.5)
                dy -= sy * Ly; dx -= sy * gLy
                dx -= Lx * math.floor(dx * inv_Lx + 0.5)
                s = ai + rad[j]
                rc = s * (1.0 + 0.5 * h_lub_cut)
                rc2 = s + r_rep_cut
                if rc2 > rc:
                    rc = rc2
                if dx * dx + dy * dy < rc * rc:
                    M += 1

        pi = np.empty(M, dtype=np.int64); pj = np.empty(M, dtype=np.int64)
        nx = np.empty(M, dtype=np.float64); ny = np.empty(M, dtype=np.float64)
        drx = np.empty(M, dtype=np.float64); dry = np.empty(M, dtype=np.float64)
        XA = np.zeros(M, dtype=np.float64); YA = np.zeros(M, dtype=np.float64)
        bi = np.zeros(M, dtype=np.float64); bj = np.zeros(M, dtype=np.float64)
        YCii = np.zeros(M, dtype=np.float64); YCjj = np.zeros(M, dtype=np.float64)
        YCij = np.zeros(M, dtype=np.float64)
        c_map = np.empty(M, dtype=np.int64)
        c_fn_buf = np.empty(M, dtype=np.float64)
        c_xi_buf = np.empty(M, dtype=np.float64)
        c_sl_buf = np.empty(M, dtype=np.uint8)
        c_ft_buf = np.empty(M, dtype=np.float64)

        f_cr = np.zeros(3 * N, dtype=np.float64)
        sig_xy = 0.0
        max_ov = 0.0
        k = 0; nc = 0
        old_ptr = 0; n_old = len(old_keys)
        inv_hcut = 1.0 / (h_lub_cut + delta_lub)
        hcut_d = h_lub_cut + delta_lub

        for i in range(N - 1):
            xi = pos[i, 0]; yi = pos[i, 1]; ai = rad[i]
            for j in range(i + 1, N):
                dx = pos[j, 0] - xi; dy = pos[j, 1] - yi
                sy = math.floor(dy * inv_Ly + 0.5)
                dy -= sy * Ly; dx -= sy * gLy
                dx -= Lx * math.floor(dx * inv_Lx + 0.5)
                aj = rad[j]; s = ai + aj
                rc = s * (1.0 + 0.5 * h_lub_cut)
                rc2 = s + r_rep_cut
                if rc2 > rc:
                    rc = rc2
                d2 = dx * dx + dy * dy
                if d2 < rc * rc:
                    dist = math.sqrt(d2) if d2 > 1e-24 else 1e-12
                    nxk = dx / dist; nyk = dy / dist
                    txk = -nyk; tyk = nxk
                    pi[k] = i; pj[k] = j
                    drx[k] = dx; dry[k] = dy
                    nx[k] = nxk; ny[k] = nyk
                    gap = dist - s; h = 2.0 * gap / s
                    if h < h_lub_cut:
                        he = h if h > 0.0 else 0.0
                        invh = 1.0 / (he + delta_lub) - inv_hcut
                        if invh < 0.0: invh = 0.0
                        logh = math.log(hcut_d / (he + delta_lub))
                        if logh < 0.0: logh = 0.0
                        lam = aj / ai; ip1 = 1.0 + lam
                        ip1_2 = ip1 * ip1; ip1_3 = ip1_2 * ip1; ip1_4 = ip1_2 * ip1_2
                        XA[k] = (2.0 * ai * lam * lam / ip1_3) * invh
                        YA[k] = ((4.0 * ai / 15.0) * lam * (2.0 + lam + 2.0 * lam * lam) / ip1_3) * logh
                        bi[k] = ((2.0 * ai * ai / 15.0) * lam * (4.0 + lam) / ip1_2) * logh
                        bj[k] = ((2.0 * ai * ai / 15.0) * lam * lam * (4.0 * lam + 1.0) / ip1_2) * logh
                        YCii[k] = ((8.0 * ai * ai * ai / 15.0) * lam / ip1) * logh
                        YCjj[k] = ((8.0 * aj * aj * aj / 15.0) / ip1) * logh
                        YCij[k] = ((2.0 * s * s * s / 15.0) * lam * lam / ip1_4) * logh
                    if F0 > 0.0 and gap < r_rep_cut:
                        ah = 2.0 * ai * aj / s
                        fr = F0 * ah * (math.exp(-gap / lam_rep) if gap >= 0.0 else 1.0)
                        fxr = -fr * nxk; fyr = -fr * nyk
                        f_cr[3 * i] += fxr; f_cr[3 * i + 1] += fyr
                        f_cr[3 * j] -= fxr; f_cr[3 * j + 1] -= fyr
                        sig_xy += 0.5 * (dx * fyr + dy * fxr)
                    if gap < 0.0:
                        ov_h = -h
                        if ov_h > max_ov:
                            max_ov = ov_h
                        fn = k_n * ov_h
                        kt_eff = 2.0 * k_t / s
                        key = (i << 20) | j
                        while old_ptr < n_old and old_keys[old_ptr] < key:
                            old_ptr += 1
                        xik = old_xi[old_ptr] if (old_ptr < n_old and old_keys[old_ptr] == key) else 0.0
                        ft = kt_eff * xik
                        ft_max = mu * fn
                        sl = abs(ft) >= ft_max * (1.0 - 1e-10)
                        if sl:
                            if ft > 0.0: ft = ft_max
                            elif ft < 0.0: ft = -ft_max
                            else: ft = 0.0
                            xik = ft / kt_eff
                        fxc = -fn * nxk + ft * txk; fyc = -fn * nyk + ft * tyk
                        f_cr[3 * i] += fxc; f_cr[3 * i + 1] += fyc
                        f_cr[3 * j] -= fxc; f_cr[3 * j + 1] -= fyc
                        f_cr[3 * i + 2] += ai * ft; f_cr[3 * j + 2] += aj * ft
                        sig_xy += 0.5 * (dx * fyc + dy * fxc)
                        if not sl:
                            dya = dt * kt_eff
                            YA[k] += dya
                            bi[k] += ai * dya; bj[k] += aj * dya
                            YCii[k] += ai * ai * dya; YCjj[k] += aj * aj * dya; YCij[k] += ai * aj * dya
                        c_map[nc] = k; c_fn_buf[nc] = fn; c_xi_buf[nc] = xik
                        nc += 1
                    k += 1

        # Build active list, b_E, se_sum, and 3x3 block-Jacobi Dinv
        Ma = 0
        for p in range(M):
            if XA[p] > 0.0 or YA[p] > 0.0:
                Ma += 1
        ia = np.empty(Ma, dtype=np.int64); ja = np.empty(Ma, dtype=np.int64)
        nxa = np.empty(Ma, dtype=np.float64); nya = np.empty(Ma, dtype=np.float64)
        xaa = np.empty(Ma, dtype=np.float64); yaa = np.empty(Ma, dtype=np.float64)
        bia = np.empty(Ma, dtype=np.float64); bja = np.empty(Ma, dtype=np.float64)
        ycii = np.empty(Ma, dtype=np.float64); ycjj = np.empty(Ma, dtype=np.float64)
        ycij = np.empty(Ma, dtype=np.float64)

        b_E = np.zeros(3 * N, dtype=np.float64)
        se_sum = 0.0
        D = np.zeros((N, 3, 3), dtype=np.float64)
        for i in range(N):
            a = rad[i]
            D[i, 0, 0] = a; D[i, 1, 1] = a; D[i, 2, 2] = (4.0 / 3.0) * a * a * a

        q = 0
        for p in range(M):
            if XA[p] > 0.0 or YA[p] > 0.0:
                i = pi[p]; j = pj[p]
                nxk = nx[p]; nyk = ny[p]; txk = -nyk; tyk = nxk
                xak = XA[p]; yak = YA[p]; bik = bi[p]; bjk = bj[p]
                ia[q] = i; ja[q] = j; nxa[q] = nxk; nya[q] = nyk
                xaa[q] = xak; yaa[q] = yak; bia[q] = bik; bja[q] = bjk
                ycii[q] = YCii[p]; ycjj[q] = YCjj[p]; ycij[q] = YCij[p]
                q += 1

                sa = rad[i] + rad[j]
                un_aff = sa * nxk * nyk
                ut_aff = 0.5 * sa * (nxk * nxk - nyk * nyk)
                fx = xak * un_aff * nxk + yak * ut_aff * txk
                fy = xak * un_aff * nyk + yak * ut_aff * tyk
                b_E[3 * i] += fx; b_E[3 * i + 1] += fy
                b_E[3 * j] -= fx; b_E[3 * j + 1] -= fy
                b_E[3 * i + 2] += bik * ut_aff; b_E[3 * j + 2] += bjk * ut_aff
                se_sum += xak * un_aff * un_aff + yak * ut_aff * ut_aff

                axx = xak * nxk * nxk + yak * txk * txk
                axy = xak * nxk * nyk + yak * txk * tyk
                ayy = xak * nyk * nyk + yak * tyk * tyk
                bix = bik * txk; biy = bik * tyk; bjx = bjk * txk; bjy = bjk * tyk
                D[i, 0, 0] += axx; D[i, 0, 1] += axy; D[i, 1, 0] += axy; D[i, 1, 1] += ayy
                D[i, 0, 2] += bix; D[i, 2, 0] += bix; D[i, 1, 2] += biy; D[i, 2, 1] += biy
                D[i, 2, 2] += YCii[p]
                D[j, 0, 0] += axx; D[j, 0, 1] += axy; D[j, 1, 0] += axy; D[j, 1, 1] += ayy
                D[j, 0, 2] -= bjx; D[j, 2, 0] -= bjx; D[j, 1, 2] -= bjy; D[j, 2, 1] -= bjy
                D[j, 2, 2] += YCjj[p]

        Dinv = np.empty((N, 3, 3), dtype=np.float64)
        for i in range(N):
            a00 = D[i, 0, 0]; a01 = D[i, 0, 1]; a02 = D[i, 0, 2]
            a11 = D[i, 1, 1]; a12 = D[i, 1, 2]; a22 = D[i, 2, 2]
            c00 = a11 * a22 - a12 * a12
            c01 = -(a01 * a22 - a12 * a02)
            c02 = a01 * a12 - a11 * a02
            c11 = a00 * a22 - a02 * a02
            c12 = -(a00 * a12 - a01 * a02)
            c22 = a00 * a11 - a01 * a01
            inv_det = 1.0 / (a00 * c00 + a01 * c01 + a02 * c02)
            Dinv[i, 0, 0] = c00 * inv_det; Dinv[i, 0, 1] = c01 * inv_det; Dinv[i, 0, 2] = c02 * inv_det
            Dinv[i, 1, 0] = c01 * inv_det; Dinv[i, 1, 1] = c11 * inv_det; Dinv[i, 1, 2] = c12 * inv_det
            Dinv[i, 2, 0] = c02 * inv_det; Dinv[i, 2, 1] = c12 * inv_det; Dinv[i, 2, 2] = c22 * inv_det

        _pcg_2d_nb(N, rad, ia, ja, nxa, nya, xaa, yaa, bia, bja, ycii, ycjj, ycij, Dinv, b_E, u_E)
        _pcg_2d_nb(N, rad, ia, ja, nxa, nya, xaa, yaa, bia, bja, ycii, ycjj, ycij, Dinv, f_cr, u_CR)

        dot_buE = 0.0; dot_buCR = 0.0
        for idx in range(3 * N):
            dot_buE += b_E[idx] * u_E[idx]
            dot_buCR += b_E[idx] * u_CR[idx]
        pref = 6.0 * math.pi / (Lx * Ly * Lz_mono)
        eta_H = pref * (se_sum - dot_buE)
        if eta_H < 0.0: eta_H = 0.0
        sigma_cr = pref * sig_xy - pref * dot_buCR
        dot_gamma = (sigma_tilde - sigma_cr) / ((1.0 + 2.5 * phi) + eta_H)

        du = np.empty(3 * N, dtype=np.float64)
        for idx in range(3 * N):
            du[idx] = dot_gamma * u_E[idx] + u_CR[idx]

        # Update springs & build contact arrays
        new_keys = np.empty(nc, dtype=np.int64)
        new_xi = np.empty(nc, dtype=np.float64)
        ci_out = np.empty(nc, dtype=np.int64)
        cj_out = np.empty(nc, dtype=np.int64)
        c_sl = np.empty(nc, dtype=np.uint8)
        c_fn = np.empty(nc, dtype=np.float64)
        c_ft = np.empty(nc, dtype=np.float64)
        for c in range(nc):
            p = c_map[c]
            i = pi[p]; j = pj[p]
            ai = rad[i]; aj = rad[j]; s = ai + aj
            txk = -ny[p]; tyk = nx[p]
            dux = (du[3 * j] - du[3 * i]) + dot_gamma * dry[p]
            duy = du[3 * j + 1] - du[3 * i + 1]
            omi = du[3 * i + 2] - 0.5 * dot_gamma
            omj = du[3 * j + 2] - 0.5 * dot_gamma
            ut = txk * dux + tyk * duy - (ai * omi + aj * omj)
            xik = c_xi_buf[c] + ut * dt
            kt_eff = 2.0 * k_t / s
            ft = kt_eff * xik
            fn = c_fn_buf[c]
            ft_max = mu * fn
            if abs(ft) >= ft_max:
                c_sl[c] = 1
                if ft > 0.0: ft = ft_max
                elif ft < 0.0: ft = -ft_max
                else: ft = 0.0
                xik = ft / kt_eff
            else:
                c_sl[c] = 0
            new_keys[c] = (i << 20) | j
            new_xi[c] = xik
            ci_out[c] = i; cj_out[c] = j
            c_fn[c] = fn; c_ft[c] = ft

        dg = dot_gamma * dt
        gshift = ((gamma_shift + dg + 0.5) % 1.0) - 0.5
        for i in range(N):
            xnew = pos[i, 0] + (du[3 * i] + dot_gamma * pos[i, 1]) * dt
            ynew = pos[i, 1] + du[3 * i + 1] * dt
            nyw = math.floor(ynew * inv_Ly)
            ynew -= nyw * Ly
            xnew = (xnew - nyw * (gshift * Ly)) % Lx
            if xnew < 0.0: xnew += Lx
            pos[i, 0] = xnew; pos[i, 1] = ynew

        return dot_gamma, gshift, max_ov, new_keys, new_xi, ci_out, cj_out, c_sl, c_fn, c_ft

    @nb.njit(cache=True)
    def _matvec_3d_nb(N, rad, ia, ja, na, XA, YA, bi, bj, YCii, YCjj, YCij, x, y):
        for i in range(N):
            a = rad[i]; a3 = (4.0 / 3.0) * a * a * a; i0 = 6 * i
            y[i0] = a * x[i0]; y[i0 + 1] = a * x[i0 + 1]; y[i0 + 2] = a * x[i0 + 2]
            y[i0 + 3] = a3 * x[i0 + 3]; y[i0 + 4] = a3 * x[i0 + 4]; y[i0 + 5] = a3 * x[i0 + 5]
        Ma = len(ia)
        for k in range(Ma):
            i = ia[k]; j = ja[k]; i0 = 6 * i; j0 = 6 * j
            nx = na[k, 0]; ny = na[k, 1]; nz = na[k, 2]
            dux = x[i0] - x[j0]; duy = x[i0 + 1] - x[j0 + 1]; duz = x[i0 + 2] - x[j0 + 2]
            wix = x[i0 + 3]; wiy = x[i0 + 4]; wiz = x[i0 + 5]
            wjx = x[j0 + 3]; wjy = x[j0 + 4]; wjz = x[j0 + 5]
            un = nx * dux + ny * duy + nz * duz
            utx = dux - un * nx; uty = duy - un * ny; utz = duz - un * nz
            nxwi_x = ny * wiz - nz * wiy; nxwi_y = nz * wix - nx * wiz; nxwi_z = nx * wiy - ny * wix
            nxwj_x = ny * wjz - nz * wjy; nxwj_y = nz * wjx - nx * wjz; nxwj_z = nx * wjy - ny * wjx
            xak = XA[k]; yak = YA[k]; bik = bi[k]; bjk = bj[k]
            fx = xak * un * nx + yak * utx - bik * nxwi_x - bjk * nxwj_x
            fy = xak * un * ny + yak * uty - bik * nxwi_y - bjk * nxwj_y
            fz = xak * un * nz + yak * utz - bik * nxwi_z - bjk * nxwj_z
            y[i0] += fx; y[i0 + 1] += fy; y[i0 + 2] += fz
            y[j0] -= fx; y[j0 + 1] -= fy; y[j0 + 2] -= fz
            nxdu_x = ny * duz - nz * duy; nxdu_y = nz * dux - nx * duz; nxdu_z = nx * duy - ny * dux
            nwi = nx * wix + ny * wiy + nz * wiz; nwj = nx * wjx + ny * wjy + nz * wjz
            pwix = wix - nwi * nx; pwiy = wiy - nwi * ny; pwiz = wiz - nwi * nz
            pwjx = wjx - nwj * nx; pwjy = wjy - nwj * ny; pwjz = wjz - nwj * nz
            ycii = YCii[k]; ycjj = YCjj[k]; ycij = YCij[k]
            y[i0 + 3] += bik * nxdu_x + ycii * pwix + ycij * pwjx
            y[i0 + 4] += bik * nxdu_y + ycii * pwiy + ycij * pwjy
            y[i0 + 5] += bik * nxdu_z + ycii * pwiz + ycij * pwjz
            y[j0 + 3] += bjk * nxdu_x + ycij * pwix + ycjj * pwjx
            y[j0 + 4] += bjk * nxdu_y + ycij * pwiy + ycjj * pwjy
            y[j0 + 5] += bjk * nxdu_z + ycij * pwiz + ycjj * pwjz

    @nb.njit(cache=True)
    def _inv6x6_spd(A):
        L = np.zeros((6, 6), dtype=np.float64)
        for i in range(6):
            for j in range(i + 1):
                s = A[i, j]
                for k in range(j):
                    s -= L[i, k] * L[j, k]
                L[i, j] = math.sqrt(s if s > 1e-30 else 1e-30) if i == j else s / L[j, j]
        Linv = np.zeros((6, 6), dtype=np.float64)
        for i in range(6):
            Linv[i, i] = 1.0 / L[i, i]
            for j in range(i):
                s = 0.0
                for k in range(j, i):
                    s += L[i, k] * Linv[k, j]
                Linv[i, j] = -s / L[i, i]
        Ainv = np.zeros((6, 6), dtype=np.float64)
        for i in range(6):
            for j in range(i, 6):
                s = 0.0
                for k in range(j, 6):
                    s += Linv[k, i] * Linv[k, j]
                Ainv[i, j] = s; Ainv[j, i] = s
        return Ainv

    @nb.njit(cache=True)
    def _pcg_3d_nb(N, rad, ia, ja, na, XA, YA, bi, bj, YCii, YCjj, YCij, Dinv, b, x, tol=1e-8, max_iter=3500):
        n = 6 * N
        bnorm2 = 0.0
        for idx in range(n):
            bnorm2 += b[idx] * b[idx]
        if bnorm2 < 1e-60:
            for idx in range(n):
                x[idx] = 0.0
            return 0
        thresh = (tol * tol) * bnorm2
        Ap = np.empty(n, dtype=np.float64)
        _matvec_3d_nb(N, rad, ia, ja, na, XA, YA, bi, bj, YCii, YCjj, YCij, x, Ap)
        r = np.empty(n, dtype=np.float64)
        z = np.empty(n, dtype=np.float64)
        p = np.empty(n, dtype=np.float64)
        rnorm2 = 0.0
        for idx in range(n):
            rv = b[idx] - Ap[idx]; r[idx] = rv; rnorm2 += rv * rv
        if rnorm2 <= thresh:
            return 0
        rz = 0.0
        for i in range(N):
            i0 = 6 * i
            for r_i in range(6):
                sv = 0.0
                for c_i in range(6):
                    sv += Dinv[i, r_i, c_i] * r[i0 + c_i]
                z[i0 + r_i] = sv; p[i0 + r_i] = sv; rz += r[i0 + r_i] * sv
        for it in range(1, max_iter + 1):
            _matvec_3d_nb(N, rad, ia, ja, na, XA, YA, bi, bj, YCii, YCjj, YCij, p, Ap)
            pAp = 0.0
            for idx in range(n):
                pAp += p[idx] * Ap[idx]
            if pAp <= 1e-30:
                return it
            alpha = rz / pAp
            rnorm2 = 0.0
            for idx in range(n):
                x[idx] += alpha * p[idx]
                rv = r[idx] - alpha * Ap[idx]
                r[idx] = rv; rnorm2 += rv * rv
            if rnorm2 <= thresh:
                return it
            rz_new = 0.0
            for i in range(N):
                i0 = 6 * i
                for r_i in range(6):
                    sv = 0.0
                    for c_i in range(6):
                        sv += Dinv[i, r_i, c_i] * r[i0 + c_i]
                    z[i0 + r_i] = sv; rz_new += r[i0 + r_i] * sv
            beta = rz_new / rz
            for idx in range(n):
                p[idx] = z[idx] + beta * p[idx]
            rz = rz_new
        return max_iter

    @nb.njit(cache=True)
    def _step_3d_nb(pos, rad, Lx, Ly, Lz, phi, mu, sigma_tilde, k_n, k_t, F0,
                    lam_rep, r_rep_cut, delta_lub, h_lub_cut, gamma_shift, dt,
                    old_keys, old_xi, u_E, u_CR):
        N = pos.shape[0]
        inv_Lx = 1.0 / Lx; inv_Ly = 1.0 / Ly; inv_Lz = 1.0 / Lz; gLy = gamma_shift * Ly
        M = 0
        for i in range(N - 1):
            xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]; ai = rad[i]
            for j in range(i + 1, N):
                dx = pos[j, 0] - xi; dy = pos[j, 1] - yi; dz = pos[j, 2] - zi
                sy = math.floor(dy * inv_Ly + 0.5)
                dy -= sy * Ly; dx -= sy * gLy
                dx -= Lx * math.floor(dx * inv_Lx + 0.5)
                dz -= Lz * math.floor(dz * inv_Lz + 0.5)
                s = ai + rad[j]
                rc = s * (1.0 + 0.5 * h_lub_cut)
                rc2 = s + r_rep_cut
                if rc2 > rc:
                    rc = rc2
                if dx * dx + dy * dy + dz * dz < rc * rc:
                    M += 1

        pi = np.empty(M, dtype=np.int64); pj = np.empty(M, dtype=np.int64)
        nv = np.empty((M, 3), dtype=np.float64)
        dr = np.empty((M, 3), dtype=np.float64)
        XA = np.zeros(M, dtype=np.float64); YA = np.zeros(M, dtype=np.float64)
        bi = np.zeros(M, dtype=np.float64); bj = np.zeros(M, dtype=np.float64)
        YCii = np.zeros(M, dtype=np.float64); YCjj = np.zeros(M, dtype=np.float64)
        YCij = np.zeros(M, dtype=np.float64)
        c_map = np.empty(M, dtype=np.int64)
        c_fn_buf = np.empty(M, dtype=np.float64)
        c_xi_buf = np.zeros((M, 3), dtype=np.float64)

        f_cr = np.zeros(6 * N, dtype=np.float64)
        sig_xy = 0.0; max_ov = 0.0
        k = 0; nc = 0
        old_ptr = 0; n_old = len(old_keys)
        inv_hcut = 1.0 / (h_lub_cut + delta_lub)
        hcut_d = h_lub_cut + delta_lub

        for i in range(N - 1):
            xi = pos[i, 0]; yi = pos[i, 1]; zi = pos[i, 2]; ai = rad[i]
            for j in range(i + 1, N):
                dx = pos[j, 0] - xi; dy = pos[j, 1] - yi; dz = pos[j, 2] - zi
                sy = math.floor(dy * inv_Ly + 0.5)
                dy -= sy * Ly; dx -= sy * gLy
                dx -= Lx * math.floor(dx * inv_Lx + 0.5)
                dz -= Lz * math.floor(dz * inv_Lz + 0.5)
                aj = rad[j]; s = ai + aj
                rc = s * (1.0 + 0.5 * h_lub_cut)
                rc2 = s + r_rep_cut
                if rc2 > rc:
                    rc = rc2
                d2 = dx * dx + dy * dy + dz * dz
                if d2 < rc * rc:
                    dist = math.sqrt(d2) if d2 > 1e-24 else 1e-12
                    nxk = dx / dist; nyk = dy / dist; nzk = dz / dist
                    pi[k] = i; pj[k] = j
                    dr[k, 0] = dx; dr[k, 1] = dy; dr[k, 2] = dz
                    nv[k, 0] = nxk; nv[k, 1] = nyk; nv[k, 2] = nzk
                    gap = dist - s; h = 2.0 * gap / s
                    if h < h_lub_cut:
                        he = h if h > 0.0 else 0.0
                        invh = 1.0 / (he + delta_lub) - inv_hcut
                        if invh < 0.0: invh = 0.0
                        logh = math.log(hcut_d / (he + delta_lub))
                        if logh < 0.0: logh = 0.0
                        lam = aj / ai; ip1 = 1.0 + lam
                        ip1_2 = ip1 * ip1; ip1_3 = ip1_2 * ip1; ip1_4 = ip1_2 * ip1_2
                        XA[k] = (2.0 * ai * lam * lam / ip1_3) * invh
                        YA[k] = ((4.0 * ai / 15.0) * lam * (2.0 + lam + 2.0 * lam * lam) / ip1_3) * logh
                        bi[k] = ((2.0 * ai * ai / 15.0) * lam * (4.0 + lam) / ip1_2) * logh
                        bj[k] = ((2.0 * ai * ai / 15.0) * lam * lam * (4.0 * lam + 1.0) / ip1_2) * logh
                        YCii[k] = ((8.0 * ai * ai * ai / 15.0) * lam / ip1) * logh
                        YCjj[k] = ((8.0 * aj * aj * aj / 15.0) / ip1) * logh
                        YCij[k] = ((2.0 * s * s * s / 15.0) * lam * lam / ip1_4) * logh
                    if F0 > 0.0 and gap < r_rep_cut:
                        ah = 2.0 * ai * aj / s
                        fr = F0 * ah * (math.exp(-gap / lam_rep) if gap >= 0.0 else 1.0)
                        fxr = -fr * nxk; fyr = -fr * nyk; fzr = -fr * nzk
                        f_cr[6 * i] += fxr; f_cr[6 * i + 1] += fyr; f_cr[6 * i + 2] += fzr
                        f_cr[6 * j] -= fxr; f_cr[6 * j + 1] -= fyr; f_cr[6 * j + 2] -= fzr
                        sig_xy += 0.5 * (dx * fyr + dy * fxr)
                    if gap < 0.0:
                        ov_h = -h
                        if ov_h > max_ov:
                            max_ov = ov_h
                        fn = k_n * ov_h
                        kt_eff = 2.0 * k_t / s
                        key = (i << 20) | j
                        while old_ptr < n_old and old_keys[old_ptr] < key:
                            old_ptr += 1
                        x0 = 0.0; x1 = 0.0; x2 = 0.0
                        if old_ptr < n_old and old_keys[old_ptr] == key:
                            ox0 = old_xi[old_ptr, 0]; ox1 = old_xi[old_ptr, 1]; ox2 = old_xi[old_ptr, 2]
                            on2 = ox0 * ox0 + ox1 * ox1 + ox2 * ox2
                            if on2 > 1e-28:
                                dp = ox0 * nxk + ox1 * nyk + ox2 * nzk
                                v0 = ox0 - dp * nxk; v1 = ox1 - dp * nyk; v2 = ox2 - dp * nzk
                                vn2 = v0 * v0 + v1 * v1 + v2 * v2
                                if vn2 > 1e-28:
                                    sc = math.sqrt(on2 / vn2)
                                    x0 = v0 * sc; x1 = v1 * sc; x2 = v2 * sc
                        ft0 = kt_eff * x0; ft1 = kt_eff * x1; ft2 = kt_eff * x2
                        ft_mag = math.sqrt(ft0 * ft0 + ft1 * ft1 + ft2 * ft2)
                        ft_max = mu * fn
                        sl = (ft_mag >= ft_max * (1.0 - 1e-10)) and (ft_mag > 1e-20)
                        if sl:
                            sc = ft_max / ft_mag
                            ft0 *= sc; ft1 *= sc; ft2 *= sc
                            x0 = ft0 / kt_eff; x1 = ft1 / kt_eff; x2 = ft2 / kt_eff
                        fc0 = -fn * nxk + ft0; fc1 = -fn * nyk + ft1; fc2 = -fn * nzk + ft2
                        tc0 = nyk * ft2 - nzk * ft1
                        tc1 = nzk * ft0 - nxk * ft2
                        tc2 = nxk * ft1 - nyk * ft0
                        f_cr[6 * i] += fc0; f_cr[6 * i + 1] += fc1; f_cr[6 * i + 2] += fc2
                        f_cr[6 * j] -= fc0; f_cr[6 * j + 1] -= fc1; f_cr[6 * j + 2] -= fc2
                        f_cr[6 * i + 3] += ai * tc0; f_cr[6 * i + 4] += ai * tc1; f_cr[6 * i + 5] += ai * tc2
                        f_cr[6 * j + 3] += aj * tc0; f_cr[6 * j + 4] += aj * tc1; f_cr[6 * j + 5] += aj * tc2
                        sig_xy += 0.5 * (dx * fc1 + dy * fc0)
                        if not sl:
                            dya = dt * kt_eff
                            YA[k] += dya
                            bi[k] += ai * dya; bj[k] += aj * dya
                            YCii[k] += ai * ai * dya; YCjj[k] += aj * aj * dya; YCij[k] += ai * aj * dya
                        c_map[nc] = k; c_fn_buf[nc] = fn
                        c_xi_buf[nc, 0] = x0; c_xi_buf[nc, 1] = x1; c_xi_buf[nc, 2] = x2
                        nc += 1
                    k += 1

        Ma = 0
        for p in range(M):
            if XA[p] > 0.0 or YA[p] > 0.0:
                Ma += 1
        ia = np.empty(Ma, dtype=np.int64); ja = np.empty(Ma, dtype=np.int64)
        na = np.empty((Ma, 3), dtype=np.float64)
        xaa = np.empty(Ma, dtype=np.float64); yaa = np.empty(Ma, dtype=np.float64)
        bia = np.empty(Ma, dtype=np.float64); bja = np.empty(Ma, dtype=np.float64)
        ycii = np.empty(Ma, dtype=np.float64); ycjj = np.empty(Ma, dtype=np.float64)
        ycij = np.empty(Ma, dtype=np.float64)

        b_E = np.zeros(6 * N, dtype=np.float64)
        se_sum = 0.0
        D = np.zeros((N, 6, 6), dtype=np.float64)
        for i in range(N):
            a = rad[i]; a3 = (4.0 / 3.0) * a * a * a
            D[i, 0, 0] = a; D[i, 1, 1] = a; D[i, 2, 2] = a
            D[i, 3, 3] = a3; D[i, 4, 4] = a3; D[i, 5, 5] = a3

        q = 0
        for p in range(M):
            if XA[p] > 0.0 or YA[p] > 0.0:
                i = pi[p]; j = pj[p]
                nxk = nv[p, 0]; nyk = nv[p, 1]; nzk = nv[p, 2]
                xak = XA[p]; yak = YA[p]; bik = bi[p]; bjk = bj[p]
                ia[q] = i; ja[q] = j; na[q, 0] = nxk; na[q, 1] = nyk; na[q, 2] = nzk
                xaa[q] = xak; yaa[q] = yak; bia[q] = bik; bja[q] = bjk
                ycii[q] = YCii[p]; ycjj[q] = YCjj[p]; ycij[q] = YCij[p]
                q += 1

                sa = rad[i] + rad[j]
                ux = 0.5 * sa * nyk; uy = 0.5 * sa * nxk
                un = ux * nxk + uy * nyk
                utx = ux - un * nxk; uty = uy - un * nyk; utz = -un * nzk
                fex = xak * un * nxk + yak * utx
                fey = xak * un * nyk + yak * uty
                fez = xak * un * nzk + yak * utz
                nxux = -nzk * uy; nxuy = nzk * ux; nxuz = nxk * uy - nyk * ux
                b_E[6 * i] += fex; b_E[6 * i + 1] += fey; b_E[6 * i + 2] += fez
                b_E[6 * j] -= fex; b_E[6 * j + 1] -= fey; b_E[6 * j + 2] -= fez
                b_E[6 * i + 3] += bik * nxux; b_E[6 * i + 4] += bik * nxuy; b_E[6 * i + 5] += bik * nxuz
                b_E[6 * j + 3] += bjk * nxux; b_E[6 * j + 4] += bjk * nxuy; b_E[6 * j + 5] += bjk * nxuz
                se_sum += xak * un * un + yak * (utx * utx + uty * uty + utz * utz)

                n3 = (nxk, nyk, nzk)
                for r_i in range(3):
                    for c_i in range(3):
                        pn = n3[r_i] * n3[c_i]
                        pt = (1.0 if r_i == c_i else 0.0) - pn
                        av = xak * pn + yak * pt
                        D[i, r_i, c_i] += av; D[j, r_i, c_i] += av
                        D[i, 3 + r_i, 3 + c_i] += YCii[p] * pt
                        D[j, 3 + r_i, 3 + c_i] += YCjj[p] * pt
                D[i, 0, 4] += bik * nzk; D[i, 4, 0] += bik * nzk
                D[i, 0, 5] -= bik * nyk; D[i, 5, 0] -= bik * nyk
                D[i, 1, 3] -= bik * nzk; D[i, 3, 1] -= bik * nzk
                D[i, 1, 5] += bik * nxk; D[i, 5, 1] += bik * nxk
                D[i, 2, 3] += bik * nyk; D[i, 3, 2] += bik * nyk
                D[i, 2, 4] -= bik * nxk; D[i, 4, 2] -= bik * nxk
                D[j, 0, 4] -= bjk * nzk; D[j, 4, 0] -= bjk * nzk
                D[j, 0, 5] += bjk * nyk; D[j, 5, 0] += bjk * nyk
                D[j, 1, 3] += bjk * nzk; D[j, 3, 1] += bjk * nzk
                D[j, 1, 5] -= bjk * nxk; D[j, 5, 1] -= bjk * nxk
                D[j, 2, 3] -= bjk * nyk; D[j, 3, 2] -= bjk * nyk
                D[j, 2, 4] += bjk * nxk; D[j, 4, 2] += bjk * nxk

        Dinv = np.empty((N, 6, 6), dtype=np.float64)
        for i in range(N):
            Dinv[i] = _inv6x6_spd(D[i])

        _pcg_3d_nb(N, rad, ia, ja, na, xaa, yaa, bia, bja, ycii, ycjj, ycij, Dinv, b_E, u_E)
        _pcg_3d_nb(N, rad, ia, ja, na, xaa, yaa, bia, bja, ycii, ycjj, ycij, Dinv, f_cr, u_CR)

        dot_buE = 0.0; dot_buCR = 0.0
        for idx in range(6 * N):
            dot_buE += b_E[idx] * u_E[idx]
            dot_buCR += b_E[idx] * u_CR[idx]
        pref = 6.0 * math.pi / (Lx * Ly * Lz)
        eta_H = pref * (se_sum - dot_buE)
        if eta_H < 0.0: eta_H = 0.0
        sigma_cr = pref * sig_xy - pref * dot_buCR
        dot_gamma = (sigma_tilde - sigma_cr) / ((1.0 + 2.5 * phi) + eta_H)

        du = np.empty(6 * N, dtype=np.float64)
        for idx in range(6 * N):
            du[idx] = dot_gamma * u_E[idx] + u_CR[idx]

        new_keys = np.empty(nc, dtype=np.int64)
        new_xi = np.empty((nc, 3), dtype=np.float64)
        ci_out = np.empty(nc, dtype=np.int64)
        cj_out = np.empty(nc, dtype=np.int64)
        c_sl = np.empty(nc, dtype=np.uint8)
        c_fn = np.empty(nc, dtype=np.float64)
        c_ft_neg = np.empty((nc, 3), dtype=np.float64)
        for c in range(nc):
            p = c_map[c]
            i = pi[p]; j = pj[p]
            ai = rad[i]; aj = rad[j]; s = ai + aj
            nxk = nv[p, 0]; nyk = nv[p, 1]; nzk = nv[p, 2]
            dux = du[6 * j] - du[6 * i] + dot_gamma * dr[p, 1]
            duy = du[6 * j + 1] - du[6 * i + 1]
            duz = du[6 * j + 2] - du[6 * i + 2]
            awx = ai * du[6 * i + 3] + aj * du[6 * j + 3]
            awy = ai * du[6 * i + 4] + aj * du[6 * j + 4]
            awz = ai * (du[6 * i + 5] - 0.5 * dot_gamma) + aj * (du[6 * j + 5] - 0.5 * dot_gamma)
            vrx = dux - (awy * nzk - awz * nyk)
            vry = duy - (awz * nxk - awx * nzk)
            vrz = duz - (awx * nyk - awy * nxk)
            vrn = vrx * nxk + vry * nyk + vrz * nzk
            x0 = c_xi_buf[c, 0] + (vrx - vrn * nxk) * dt
            x1 = c_xi_buf[c, 1] + (vry - vrn * nyk) * dt
            x2 = c_xi_buf[c, 2] + (vrz - vrn * nzk) * dt
            kt_eff = 2.0 * k_t / s
            ft0 = kt_eff * x0; ft1 = kt_eff * x1; ft2 = kt_eff * x2
            ft_mag = math.sqrt(ft0 * ft0 + ft1 * ft1 + ft2 * ft2)
            fn = c_fn_buf[c]; ft_max = mu * fn
            if ft_mag >= ft_max and ft_mag > 1e-20:
                c_sl[c] = 1
                sc = ft_max / ft_mag
                ft0 *= sc; ft1 *= sc; ft2 *= sc
                x0 = ft0 / kt_eff; x1 = ft1 / kt_eff; x2 = ft2 / kt_eff
            else:
                c_sl[c] = 0
            new_keys[c] = (i << 20) | j
            new_xi[c, 0] = x0; new_xi[c, 1] = x1; new_xi[c, 2] = x2
            ci_out[c] = i; cj_out[c] = j
            c_fn[c] = fn
            c_ft_neg[c, 0] = -ft0; c_ft_neg[c, 1] = -ft1; c_ft_neg[c, 2] = -ft2

        dg = dot_gamma * dt
        gshift = ((gamma_shift + dg + 0.5) % 1.0) - 0.5
        for i in range(N):
            xnew = pos[i, 0] + (du[6 * i] + dot_gamma * pos[i, 1]) * dt
            ynew = pos[i, 1] + du[6 * i + 1] * dt
            znew = pos[i, 2] + du[6 * i + 2] * dt
            nyw = math.floor(ynew * inv_Ly)
            ynew -= nyw * Ly
            xnew = (xnew - nyw * (gshift * Ly)) % Lx
            znew = znew % Lz
            if xnew < 0.0: xnew += Lx
            if znew < 0.0: znew += Lz
            pos[i, 0] = xnew; pos[i, 1] = ynew; pos[i, 2] = znew

        return dot_gamma, gshift, max_ov, new_keys, new_xi, ci_out, cj_out, c_sl, c_fn, c_ft_neg


# =============================================================================
# 3. Unified 2D & 3D Backward-Euler LF-DEM Simulators
# =============================================================================

def init_positions_fire(rad, phi, dim, seed=42, use_numba=True):
    """Overlap-free initial configuration via staged FIRE inflation."""
    rng = np.random.default_rng(seed)
    N = len(rad)
    use_nb = bool(use_numba and HAS_NUMBA)
    if dim == 2:
        L = math.sqrt(float(np.sum(np.pi * rad ** 2)) / phi)
        pos = rng.uniform(0.0, L, size=(N, 2))
        Larr = np.array([L, L], dtype=np.float64)
        for sc, iters in ((0.70, 600), (0.82, 800), (0.90, 900), (0.95, 1000), (0.98, 1200), (1.00, 4000)):
            if use_nb:
                pos, mr = _fire_relax_2d_nb(pos, rad * sc, L, L, iters, 1e-4)
            else:
                pos, mr = _fire_relax_np(pos, rad * sc, Larr, 2, min(iters, 1200), 1e-4)
        return pos, Larr, mr
    else:
        L = (float(np.sum((4.0 / 3.0) * np.pi * rad ** 3)) / phi) ** (1.0 / 3.0)
        pos = rng.uniform(0.0, L, size=(N, 3))
        Larr = np.array([L, L, L], dtype=np.float64)
        for sc, iters in ((0.70, 600), (0.82, 800), (0.90, 900), (0.95, 1000), (0.98, 1200), (1.00, 4000)):
            if use_nb:
                pos, mr = _fire_relax_3d_nb(pos, rad * sc, L, L, L, iters, 1e-4)
            else:
                pos, mr = _fire_relax_np(pos, rad * sc, Larr, 3, min(iters, 1200), 1e-4)
        return pos, Larr, mr


class LFDEM2D:
    """Backward-Euler stabilized 2D monolayer LF-DEM simulator."""

    def __init__(self, rad, phi, mu=0.5, sigma_tilde=25.0, k_n=2000.0, k_t=1400.0,
                 F0=0.25, delta_lub=1e-3, h_lub_cut=0.35, seed=42, use_numba=True, init_pos=None):
        self.rad = np.asarray(rad, dtype=np.float64)
        self.N = len(rad)
        self.phi = float(phi)
        self.mu = float(mu)
        self.sigma_tilde = float(sigma_tilde)
        self.k_n = float(k_n)
        self.k_t = float(k_t)
        self.F0 = float(F0)
        self.lam_rep = 0.05 * float(np.min(self.rad))
        self.r_rep_cut = 6.0 * self.lam_rep
        self.delta_lub = float(delta_lub)
        self.h_lub_cut = float(h_lub_cut)
        self.Lz_mono = 2.0 * math.sqrt(float(np.mean(self.rad ** 2)))
        self.use_numba = bool(use_numba and HAS_NUMBA)
        if init_pos is not None:
            L = math.sqrt(float(np.sum(np.pi * self.rad ** 2)) / self.phi)
            self.L = np.array([L, L], dtype=np.float64)
            self.pos = np.array(init_pos, dtype=np.float64, copy=True)
            self.init_max_ov = 0.0
        else:
            self.pos, self.L, self.init_max_ov = init_positions_fire(self.rad, self.phi, 2, seed=seed, use_numba=self.use_numba)
        self.gamma = 0.0
        self.gamma_shift = 0.0
        self.springs = {}
        self._skeys = np.zeros(0, dtype=np.int64)
        self._sxi = np.zeros(0, dtype=np.float64)
        self.last_contacts = None
        self.last_max_ov = 0.0
        self.u_E_prev = np.zeros(3 * self.N, dtype=np.float64)
        self.u_CR_prev = np.zeros(3 * self.N, dtype=np.float64)

    def step(self, dt):
        if self.use_numba:
            dg, gs, mov, nk, nxi, ci, cj, csl, cfn, cft = _step_2d_nb(
                self.pos, self.rad, self.L[0], self.L[1], self.Lz_mono, self.phi,
                self.mu, self.sigma_tilde, self.k_n, self.k_t, self.F0,
                self.lam_rep, self.r_rep_cut, self.delta_lub, self.h_lub_cut,
                self.gamma_shift, dt, self._skeys, self._sxi, self.u_E_prev, self.u_CR_prev
            )
            self.gamma += dg * dt
            self.gamma_shift = gs
            self.last_max_ov = mov
            self._skeys = nk; self._sxi = nxi
            self.last_contacts = (ci, cj, csl, cfn, cft)
            return dg

        # Pure-NumPy/SciPy exact LAPACK Cholesky reference path
        N = self.N
        pi, pj, dr = _find_pairs_le_vec(self.pos, self.rad, self.L, self.gamma_shift,
                                        self.h_lub_cut, self.r_rep_cut, 2)
        M = len(pi)
        dist = np.maximum(np.linalg.norm(dr, axis=1), 1e-12)
        nx = dr[:, 0] / dist; ny = dr[:, 1] / dist
        tx = -ny; ty = nx
        ai = self.rad[pi]; aj = self.rad[pj]; s = ai + aj
        gap = dist - s; h = 2.0 * gap / s
        mlub = h < self.h_lub_cut
        XA = np.zeros(M); YA = np.zeros(M); bi = np.zeros(M); bj = np.zeros(M)
        YCii = np.zeros(M); YCjj = np.zeros(M); YCij = np.zeros(M)
        if np.any(mlub):
            he = np.maximum(h[mlub], 0.0)
            invh = np.maximum(1.0 / (he + self.delta_lub) - 1.0 / (self.h_lub_cut + self.delta_lub), 0.0)
            logh = np.maximum(np.log((self.h_lub_cut + self.delta_lub) / (he + self.delta_lub)), 0.0)
            a_i = ai[mlub]; a_j = aj[mlub]; s_l = s[mlub]
            lam = a_j / a_i; ip1 = 1.0 + lam
            XA[mlub] = (2.0 * a_i * lam * lam / (ip1 ** 3)) * invh
            YA[mlub] = ((4.0 * a_i / 15.0) * lam * (2.0 + lam + 2.0 * lam * lam) / (ip1 ** 3)) * logh
            bi[mlub] = ((2.0 * a_i * a_i / 15.0) * lam * (4.0 + lam) / (ip1 ** 2)) * logh
            bj[mlub] = ((2.0 * a_i * a_i / 15.0) * lam * lam * (4.0 * lam + 1.0) / (ip1 ** 2)) * logh
            YCii[mlub] = ((8.0 * a_i ** 3 / 15.0) * lam / ip1) * logh
            YCjj[mlub] = ((8.0 * a_j ** 3 / 15.0) / ip1) * logh
            YCij[mlub] = ((2.0 * s_l ** 3 / 15.0) * lam * lam / (ip1 ** 4)) * logh
        f_cr = np.zeros(3 * N, dtype=np.float64)
        sig_xy = 0.0
        mrep = (self.F0 > 0.0) & (gap < self.r_rep_cut)
        if np.any(mrep):
            ah = 2.0 * ai[mrep] * aj[mrep] / s[mrep]
            fr = self.F0 * ah * np.where(gap[mrep] >= 0.0, np.exp(-gap[mrep] / self.lam_rep), 1.0)
            fxr = -fr * nx[mrep]; fyr = -fr * ny[mrep]
            np.add.at(f_cr, 3 * pi[mrep], fxr); np.add.at(f_cr, 3 * pi[mrep] + 1, fyr)
            np.add.at(f_cr, 3 * pj[mrep], -fxr); np.add.at(f_cr, 3 * pj[mrep] + 1, -fyr)
            sig_xy += float(np.sum(0.5 * (dr[mrep, 0] * fyr + dr[mrep, 1] * fxr)))
        c_idx = np.nonzero(gap < 0.0)[0]
        nc = len(c_idx)
        c_xi = np.zeros(nc); c_fn = np.zeros(nc); c_ft = np.zeros(nc); c_slid = np.zeros(nc, dtype=np.uint8)
        if nc > 0:
            ci = pi[c_idx]; cj = pj[c_idx]
            self.last_max_ov = float(np.max(-h[c_idx]))
            c_fn = self.k_n * (-h[c_idx])
            kt_eff = 2.0 * self.k_t / s[c_idx]
            for k in range(nc):
                c_xi[k] = self.springs.get((int(ci[k]), int(cj[k])), 0.0)
            c_ft = kt_eff * c_xi
            ft_max = self.mu * c_fn
            sl = np.abs(c_ft) >= ft_max * (1.0 - 1e-10)
            c_slid[sl] = 1
            c_ft[sl] = np.sign(c_ft[sl]) * ft_max[sl]
            c_xi[sl] = c_ft[sl] / kt_eff[sl]
            fxc = -c_fn * nx[c_idx] + c_ft * tx[c_idx]
            fyc = -c_fn * ny[c_idx] + c_ft * ty[c_idx]
            np.add.at(f_cr, 3 * ci, fxc); np.add.at(f_cr, 3 * ci + 1, fyc)
            np.add.at(f_cr, 3 * cj, -fxc); np.add.at(f_cr, 3 * cj + 1, -fyc)
            np.add.at(f_cr, 3 * ci + 2, ai[c_idx] * c_ft)
            np.add.at(f_cr, 3 * cj + 2, aj[c_idx] * c_ft)
            sig_xy += float(np.sum(0.5 * (dr[c_idx, 0] * fyc + dr[c_idx, 1] * fxc)))
            stk = ~sl
            if np.any(stk):
                ps = c_idx[stk]; dya = dt * kt_eff[stk]; asi = ai[ps]; asj = aj[ps]
                YA[ps] += dya; bi[ps] += asi * dya; bj[ps] += asj * dya
                YCii[ps] += asi * asi * dya; YCjj[ps] += asj * asj * dya; YCij[ps] += asi * asj * dya
        else:
            self.last_max_ov = 0.0
        R_mat = np.zeros((3 * N, 3 * N), dtype=np.float64)
        idx = np.arange(N)
        R_mat[3 * idx, 3 * idx] = self.rad
        R_mat[3 * idx + 1, 3 * idx + 1] = self.rad
        R_mat[3 * idx + 2, 3 * idx + 2] = (4.0 / 3.0) * (self.rad ** 3)
        act = (XA > 0.0) | (YA > 0.0)
        ia = pi[act]; ja = pj[act]
        nxa, nya = nx[act], ny[act]; txa, tya = tx[act], ty[act]
        xaa, yaa = XA[act], YA[act]; bia, bja = bi[act], bj[act]
        ycii, ycjj, ycij = YCii[act], YCjj[act], YCij[act]
        b_E = np.zeros(3 * N, dtype=np.float64)
        se_sum = 0.0
        if len(ia) > 0:
            axx = xaa * nxa * nxa + yaa * txa * txa
            axy = xaa * nxa * nya + yaa * txa * tya
            ayy = xaa * nya * nya + yaa * tya * tya
            bix, biy = bia * txa, bia * tya; bjx, bjy = bja * txa, bja * tya
            i0, i1, i2 = 3 * ia, 3 * ia + 1, 3 * ia + 2
            j0, j1, j2 = 3 * ja, 3 * ja + 1, 3 * ja + 2
            np.add.at(R_mat, (i0, i0), axx); np.add.at(R_mat, (i1, i1), ayy); np.add.at(R_mat, (i2, i2), ycii)
            np.add.at(R_mat, (i0, i1), axy); np.add.at(R_mat, (i1, i0), axy)
            np.add.at(R_mat, (i0, i2), bix); np.add.at(R_mat, (i2, i0), bix)
            np.add.at(R_mat, (i1, i2), biy); np.add.at(R_mat, (i2, i1), biy)
            np.add.at(R_mat, (j0, j0), axx); np.add.at(R_mat, (j1, j1), ayy); np.add.at(R_mat, (j2, j2), ycjj)
            np.add.at(R_mat, (j0, j1), axy); np.add.at(R_mat, (j1, j0), axy)
            np.add.at(R_mat, (j0, j2), -bjx); np.add.at(R_mat, (j2, j0), -bjx)
            np.add.at(R_mat, (j1, j2), -bjy); np.add.at(R_mat, (j2, j1), -bjy)
            np.add.at(R_mat, (i0, j0), -axx); np.add.at(R_mat, (j0, i0), -axx)
            np.add.at(R_mat, (i0, j1), -axy); np.add.at(R_mat, (j1, i0), -axy)
            np.add.at(R_mat, (i0, j2), bjx);  np.add.at(R_mat, (j2, i0), bjx)
            np.add.at(R_mat, (i1, j0), -axy); np.add.at(R_mat, (j0, i1), -axy)
            np.add.at(R_mat, (i1, j1), -ayy); np.add.at(R_mat, (j1, i1), -ayy)
            np.add.at(R_mat, (i1, j2), bjy);  np.add.at(R_mat, (j2, i1), bjy)
            np.add.at(R_mat, (i2, j0), -bix); np.add.at(R_mat, (j0, i2), -bix)
            np.add.at(R_mat, (i2, j1), -biy); np.add.at(R_mat, (j1, i2), -biy)
            np.add.at(R_mat, (i2, j2), ycij); np.add.at(R_mat, (j2, i2), ycij)
            sa = s[act]; un_aff = sa * nxa * nya; ut_aff = 0.5 * sa * (nxa * nxa - nya * nya)
            fx = xaa * un_aff * nxa + yaa * ut_aff * txa
            fy = xaa * un_aff * nya + yaa * ut_aff * tya
            np.add.at(b_E, i0, fx); np.add.at(b_E, i1, fy)
            np.add.at(b_E, j0, -fx); np.add.at(b_E, j1, -fy)
            np.add.at(b_E, i2, bia * ut_aff); np.add.at(b_E, j2, bja * ut_aff)
            se_sum = float(np.sum(xaa * un_aff * un_aff + yaa * ut_aff * ut_aff))
        cfac = linalg.cho_factor(R_mat, check_finite=False)
        sol = linalg.cho_solve(cfac, np.column_stack((b_E, f_cr)), check_finite=False)
        u_E, u_CR = sol[:, 0], sol[:, 1]
        pref = 6.0 * math.pi / (self.L[0] * self.L[1] * self.Lz_mono)
        eta_H = max(0.0, pref * (se_sum - float(np.dot(b_E, u_E))))
        sigma_cr = pref * sig_xy - pref * float(np.dot(b_E, u_CR))
        dot_gamma = (self.sigma_tilde - sigma_cr) / ((1.0 + 2.5 * self.phi) + eta_H)
        du = dot_gamma * u_E + u_CR
        new_springs = {}
        if nc > 0:
            ci = pi[c_idx]; cj = pj[c_idx]
            dux = (du[3 * cj] - du[3 * ci]) + dot_gamma * dr[c_idx, 1]
            duy = du[3 * cj + 1] - du[3 * ci + 1]
            omi = du[3 * ci + 2] - 0.5 * dot_gamma; omj = du[3 * cj + 2] - 0.5 * dot_gamma
            ut = tx[c_idx] * dux + ty[c_idx] * duy - (ai[c_idx] * omi + aj[c_idx] * omj)
            c_xi = c_xi + ut * dt; kt_eff = 2.0 * self.k_t / s[c_idx]
            c_ft = kt_eff * c_xi; ft_max = self.mu * c_fn
            c_slid = (np.abs(c_ft) >= ft_max).astype(np.uint8)
            sl = c_slid.astype(bool)
            c_ft[sl] = np.sign(c_ft[sl]) * ft_max[sl]; c_xi[sl] = c_ft[sl] / kt_eff[sl]
            for k in range(nc):
                new_springs[(int(ci[k]), int(cj[k]))] = float(c_xi[k])
            self.last_contacts = (ci, cj, c_slid, c_fn, c_ft)
        else:
            self.last_contacts = (np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64),
                                  np.zeros(0, dtype=np.uint8), np.zeros(0), np.zeros(0))
        self.springs = new_springs
        dg = dot_gamma * dt
        self.gamma += dg
        self.gamma_shift = ((self.gamma_shift + dg + 0.5) % 1.0) - 0.5
        self.pos[:, 0] += (du[0::3] + dot_gamma * self.pos[:, 1]) * dt
        self.pos[:, 1] += du[1::3] * dt
        nyw = np.floor(self.pos[:, 1] / self.L[1])
        self.pos[:, 1] -= nyw * self.L[1]
        self.pos[:, 0] = (self.pos[:, 0] - nyw * (self.gamma_shift * self.L[1])) % self.L[0]
        return dot_gamma


class LFDEM3D:
    """Backward-Euler stabilized 3D unequal-sphere LF-DEM simulator."""

    def __init__(self, rad, phi, mu=0.5, sigma_tilde=25.0, k_n=2000.0, k_t=1400.0,
                 F0=0.10, delta_lub=1e-3, h_lub_cut=0.35, seed=42, use_numba=True, init_pos=None):
        self.rad = np.asarray(rad, dtype=np.float64)
        self.N = len(rad)
        self.phi = float(phi)
        self.mu = float(mu)
        self.sigma_tilde = float(sigma_tilde)
        self.k_n = float(k_n)
        self.k_t = float(k_t)
        self.F0 = float(F0)
        self.lam_rep = 0.05 * float(np.min(self.rad))
        self.r_rep_cut = 6.0 * self.lam_rep
        self.delta_lub = float(delta_lub)
        self.h_lub_cut = float(h_lub_cut)
        self.use_numba = bool(use_numba and HAS_NUMBA)
        if init_pos is not None:
            L = (float(np.sum((4.0 / 3.0) * np.pi * (self.rad ** 3))) / self.phi) ** (1.0 / 3.0)
            self.L = np.array([L, L, L], dtype=np.float64)
            self.pos = np.array(init_pos, dtype=np.float64, copy=True)
            self.init_max_ov = 0.0
        else:
            self.pos, self.L, self.init_max_ov = init_positions_fire(self.rad, self.phi, 3, seed=seed, use_numba=self.use_numba)
        self.gamma = 0.0
        self.gamma_shift = 0.0
        self.springs = {}
        self._skeys = np.zeros(0, dtype=np.int64)
        self._sxi = np.zeros((0, 3), dtype=np.float64)
        self.last_contacts = None
        self.last_max_ov = 0.0
        self.u_E_prev = np.zeros(6 * self.N, dtype=np.float64)
        self.u_CR_prev = np.zeros(6 * self.N, dtype=np.float64)

    def step(self, dt):
        if self.use_numba:
            dg, gs, mov, nk, nxi, ci, cj, csl, cfn, cft = _step_3d_nb(
                self.pos, self.rad, self.L[0], self.L[1], self.L[2], self.phi,
                self.mu, self.sigma_tilde, self.k_n, self.k_t, self.F0,
                self.lam_rep, self.r_rep_cut, self.delta_lub, self.h_lub_cut,
                self.gamma_shift, dt, self._skeys, self._sxi, self.u_E_prev, self.u_CR_prev
            )
            self.gamma += dg * dt
            self.gamma_shift = gs
            self.last_max_ov = mov
            self._skeys = nk; self._sxi = nxi
            self.last_contacts = (ci, cj, csl, cfn, cft)
            return dg

        # Pure-NumPy/SciPy exact LAPACK Cholesky reference path
        N = self.N
        pi, pj, dr = _find_pairs_le_vec(self.pos, self.rad, self.L, self.gamma_shift,
                                        self.h_lub_cut, self.r_rep_cut, 3)
        M = len(pi)
        dist = np.maximum(np.linalg.norm(dr, axis=1), 1e-12)
        nvec = dr / dist[:, None]
        ai = self.rad[pi]; aj = self.rad[pj]; s = ai + aj
        gap = dist - s; h = 2.0 * gap / s
        mlub = h < self.h_lub_cut
        XA = np.zeros(M); YA = np.zeros(M); bi = np.zeros(M); bj = np.zeros(M)
        YCii = np.zeros(M); YCjj = np.zeros(M); YCij = np.zeros(M)
        if np.any(mlub):
            he = np.maximum(h[mlub], 0.0)
            invh = np.maximum(1.0 / (he + self.delta_lub) - 1.0 / (self.h_lub_cut + self.delta_lub), 0.0)
            logh = np.maximum(np.log((self.h_lub_cut + self.delta_lub) / (he + self.delta_lub)), 0.0)
            a_i = ai[mlub]; a_j = aj[mlub]; s_l = s[mlub]
            lam = a_j / a_i; ip1 = 1.0 + lam
            XA[mlub] = (2.0 * a_i * lam * lam / (ip1 ** 3)) * invh
            YA[mlub] = ((4.0 * a_i / 15.0) * lam * (2.0 + lam + 2.0 * lam * lam) / (ip1 ** 3)) * logh
            bi[mlub] = ((2.0 * a_i * a_i / 15.0) * lam * (4.0 + lam) / (ip1 ** 2)) * logh
            bj[mlub] = ((2.0 * a_i * a_i / 15.0) * lam * lam * (4.0 * lam + 1.0) / (ip1 ** 2)) * logh
            YCii[mlub] = ((8.0 * a_i ** 3 / 15.0) * lam / ip1) * logh
            YCjj[mlub] = ((8.0 * a_j ** 3 / 15.0) / ip1) * logh
            YCij[mlub] = ((2.0 * s_l ** 3 / 15.0) * lam * lam / (ip1 ** 4)) * logh
        f_cr = np.zeros(6 * N, dtype=np.float64)
        sig_xy = 0.0
        mrep = (self.F0 > 0.0) & (gap < self.r_rep_cut)
        if np.any(mrep):
            ah = 2.0 * ai[mrep] * aj[mrep] / s[mrep]
            fr = self.F0 * ah * np.where(gap[mrep] >= 0.0, np.exp(-gap[mrep] / self.lam_rep), 1.0)
            fvec = -fr[:, None] * nvec[mrep]
            for d in range(3):
                np.add.at(f_cr, 6 * pi[mrep] + d, fvec[:, d])
                np.add.at(f_cr, 6 * pj[mrep] + d, -fvec[:, d])
            sig_xy += float(np.sum(0.5 * (dr[mrep, 0] * fvec[:, 1] + dr[mrep, 1] * fvec[:, 0])))
        c_idx = np.nonzero(gap < 0.0)[0]
        nc = len(c_idx)
        c_xi = np.zeros((nc, 3)); c_fn = np.zeros(nc); c_slid = np.zeros(nc, dtype=np.uint8)
        if nc > 0:
            ci = pi[c_idx]; cj = pj[c_idx]; nc_n = nvec[c_idx]
            self.last_max_ov = float(np.max(-h[c_idx]))
            c_fn = self.k_n * (-h[c_idx])
            kt_eff = 2.0 * self.k_t / s[c_idx]
            for k in range(nc):
                old = self.springs.get((int(ci[k]), int(cj[k])), None)
                if old is not None:
                    on2 = float(np.dot(old, old))
                    if on2 > 1e-28:
                        v = old - float(np.dot(old, nc_n[k])) * nc_n[k]
                        vn2 = float(np.dot(v, v))
                        if vn2 > 1e-28:
                            c_xi[k] = v * math.sqrt(on2 / vn2)
            ft = kt_eff[:, None] * c_xi
            ft_mag = np.linalg.norm(ft, axis=1)
            ft_max = self.mu * c_fn
            sl = (ft_mag >= ft_max * (1.0 - 1e-10)) & (ft_mag > 1e-20)
            c_slid[sl] = 1
            if np.any(sl):
                sc = ft_max[sl] / ft_mag[sl]
                ft[sl] *= sc[:, None]
                c_xi[sl] = ft[sl] / kt_eff[sl, None]
            fc = -c_fn[:, None] * nc_n + ft
            tc = np.cross(nc_n, ft)
            for d in range(3):
                np.add.at(f_cr, 6 * ci + d, fc[:, d])
                np.add.at(f_cr, 6 * cj + d, -fc[:, d])
                np.add.at(f_cr, 6 * ci + 3 + d, ai[c_idx] * tc[:, d])
                np.add.at(f_cr, 6 * cj + 3 + d, aj[c_idx] * tc[:, d])
            sig_xy += float(np.sum(0.5 * (dr[c_idx, 0] * fc[:, 1] + dr[c_idx, 1] * fc[:, 0])))
            stk = ~sl
            if np.any(stk):
                ps = c_idx[stk]; dya = dt * kt_eff[stk]; asi = ai[ps]; asj = aj[ps]
                YA[ps] += dya; bi[ps] += asi * dya; bj[ps] += asj * dya
                YCii[ps] += asi * asi * dya; YCjj[ps] += asj * asj * dya; YCij[ps] += asi * asj * dya
        else:
            self.last_max_ov = 0.0
        R_mat = np.zeros((6 * N, 6 * N), dtype=np.float64)
        idx = np.arange(N)
        for d in range(3):
            R_mat[6 * idx + d, 6 * idx + d] = self.rad
            R_mat[6 * idx + 3 + d, 6 * idx + 3 + d] = (4.0 / 3.0) * (self.rad ** 3)
        act = (XA > 0.0) | (YA > 0.0)
        ia = pi[act]; ja = pj[act]; na = nvec[act]
        xaa, yaa = XA[act], YA[act]; bia, bja = bi[act], bj[act]
        ycii, ycjj, ycij = YCii[act], YCjj[act], YCij[act]
        Ma = len(ia)
        b_E = np.zeros(6 * N, dtype=np.float64)
        se_sum = 0.0
        if Ma > 0:
            I3 = np.eye(3)[None, :, :]
            Pn = na[:, :, None] * na[:, None, :]
            Pt = I3 - Pn
            Nx = np.zeros((Ma, 3, 3))
            Nx[:, 0, 1] = -na[:, 2]; Nx[:, 0, 2] = na[:, 1]
            Nx[:, 1, 0] = na[:, 2];  Nx[:, 1, 2] = -na[:, 0]
            Nx[:, 2, 0] = -na[:, 1]; Nx[:, 2, 1] = na[:, 0]
            A = xaa[:, None, None] * Pn + yaa[:, None, None] * Pt
            B_i = -bia[:, None, None] * Nx; B_j = -bja[:, None, None] * Nx
            Cii = ycii[:, None, None] * Pt; Cjj = ycjj[:, None, None] * Pt; Cij = ycij[:, None, None] * Pt
            blk = np.zeros((Ma, 12, 12))
            blk[:, 0:3, 0:3] = A; blk[:, 0:3, 3:6] = B_i; blk[:, 0:3, 6:9] = -A; blk[:, 0:3, 9:12] = B_j
            blk[:, 3:6, 0:3] = B_i.transpose(0, 2, 1); blk[:, 3:6, 3:6] = Cii
            blk[:, 3:6, 6:9] = -B_i.transpose(0, 2, 1); blk[:, 3:6, 9:12] = Cij
            blk[:, 6:9, 0:3] = -A; blk[:, 6:9, 3:6] = -B_i; blk[:, 6:9, 6:9] = A; blk[:, 6:9, 9:12] = -B_j
            blk[:, 9:12, 0:3] = B_j.transpose(0, 2, 1); blk[:, 9:12, 3:6] = Cij
            blk[:, 9:12, 6:9] = -B_j.transpose(0, 2, 1); blk[:, 9:12, 9:12] = Cjj
            dofs = np.column_stack([6 * ia + d for d in range(6)] + [6 * ja + d for d in range(6)])
            rr = np.repeat(dofs, 12, axis=1).ravel(); cc = np.tile(dofs, (1, 12)).ravel()
            np.add.at(R_mat, (rr, cc), blk.ravel())
            sa = s[act]
            uaff = np.column_stack((0.5 * sa * na[:, 1], 0.5 * sa * na[:, 0], np.zeros(Ma)))
            un = np.sum(uaff * na, axis=1); ut = uaff - un[:, None] * na
            f_e = (xaa * un)[:, None] * na + yaa[:, None] * ut
            nxu = np.cross(na, uaff)
            for d in range(3):
                np.add.at(b_E, 6 * ia + d, f_e[:, d]); np.add.at(b_E, 6 * ja + d, -f_e[:, d])
                np.add.at(b_E, 6 * ia + 3 + d, bia * nxu[:, d]); np.add.at(b_E, 6 * ja + 3 + d, bja * nxu[:, d])
            se_sum = float(np.sum(xaa * un * un + yaa * np.sum(ut * ut, axis=1)))
        cfac = linalg.cho_factor(R_mat, check_finite=False)
        sol = linalg.cho_solve(cfac, np.column_stack((b_E, f_cr)), check_finite=False)
        u_E, u_CR = sol[:, 0], sol[:, 1]
        pref = 6.0 * math.pi / float(self.L[0] * self.L[1] * self.L[2])
        eta_H = max(0.0, pref * (se_sum - float(np.dot(b_E, u_E))))
        sigma_cr = pref * sig_xy - pref * float(np.dot(b_E, u_CR))
        dot_gamma = (self.sigma_tilde - sigma_cr) / ((1.0 + 2.5 * self.phi) + eta_H)
        du = dot_gamma * u_E + u_CR
        new_springs = {}
        if nc > 0:
            ci = pi[c_idx]; cj = pj[c_idx]; nc_n = nvec[c_idx]
            du_rel = np.column_stack((
                du[6 * cj] - du[6 * ci] + dot_gamma * dr[c_idx, 1],
                du[6 * cj + 1] - du[6 * ci + 1],
                du[6 * cj + 2] - du[6 * ci + 2],
            ))
            aw = np.column_stack((
                ai[c_idx] * du[6 * ci + 3] + aj[c_idx] * du[6 * cj + 3],
                ai[c_idx] * du[6 * ci + 4] + aj[c_idx] * du[6 * cj + 4],
                ai[c_idx] * (du[6 * ci + 5] - 0.5 * dot_gamma) + aj[c_idx] * (du[6 * cj + 5] - 0.5 * dot_gamma),
            ))
            vr = du_rel - np.cross(aw, nc_n)
            ut = vr - np.sum(vr * nc_n, axis=1)[:, None] * nc_n
            c_xi = c_xi + ut * dt; kt_eff = 2.0 * self.k_t / s[c_idx]
            ft = kt_eff[:, None] * c_xi; ft_mag = np.linalg.norm(ft, axis=1)
            ft_max = self.mu * c_fn
            c_slid = ((ft_mag >= ft_max) & (ft_mag > 1e-20)).astype(np.uint8)
            sl = c_slid.astype(bool)
            if np.any(sl):
                sc = ft_max[sl] / ft_mag[sl]
                ft[sl] *= sc[:, None]; c_xi[sl] = ft[sl] / kt_eff[sl, None]
            for k in range(nc):
                new_springs[(int(ci[k]), int(cj[k]))] = c_xi[k].copy()
            self.last_contacts = (ci, cj, c_slid, c_fn, -ft)
        else:
            self.last_contacts = (np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64),
                                  np.zeros(0, dtype=np.uint8), np.zeros(0), np.zeros((0, 3)))
        self.springs = new_springs
        dg = dot_gamma * dt
        self.gamma += dg
        self.gamma_shift = ((self.gamma_shift + dg + 0.5) % 1.0) - 0.5
        self.pos[:, 0] += (du[0::6] + dot_gamma * self.pos[:, 1]) * dt
        self.pos[:, 1] += du[1::6] * dt
        self.pos[:, 2] += du[2::6] * dt
        nyw = np.floor(self.pos[:, 1] / self.L[1])
        self.pos[:, 1] -= nyw * self.L[1]
        self.pos[:, 0] = (self.pos[:, 0] - nyw * (self.gamma_shift * self.L[1])) % self.L[0]
        self.pos[:, 2] = self.pos[:, 2] % self.L[2]
        return dot_gamma
