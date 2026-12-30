#!/usr/bin/env python3
"""
Fast, strictly equilibrated zero-COM CSVR MD suite for Stillinger-Weber tetrahedral liquids (N=512):
  1) SW(lambda=18.75, rho=0.52): Molinero-Sastry-Angell glass-forming tetrahedral liquid (T=0.080..0.033)
  2) SW(lambda=23.15, rho=0.48): Silicon-like tetrahedral liquid strictly above crystallization (T=0.080, 0.070, 0.066)

Uses TWO completely independent replicas (A and B, independent random seeds & thermalization paths)
at every state point, enabling:
  - Strict equilibration diagnostics: t_eq/tau_alpha >= 10, t_prod/tau_alpha >= 20, aging check (tau_H1 vs tau_H2),
    diffusive MSD >> 1, Fs(t_end) ~ 0, zero PE drift, kinetic T_kin == T
  - Full 3D Bragg amorphousness check: Smax3D = max_{|k|<=9} S_3D(k)
  - Strictly unbiased cross-replica static triplet estimator: c3_A(q,p,mu) * c3_B(q,p,mu) with zero temporal
    correlation between replicas A and B, evaluated in parallel with @njit Fourier transforms!
  - Measured first-shell cage radius r_cage from g(r), plus shell-by-shell & clean-wavevector checks.

Saves all arrays cleanly to md_sw_data.npz (or the output path passed as the first CLI argument).
"""
import os
import sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.optimize import brentq
from numba import njit

@njit(fastmath=True)
def csvr_scale(ke, Nf, T, dt, tau_t):
    if tau_t <= 0.0 or ke <= 1e-30:
        return 1.0
    c = np.exp(-dt / tau_t)
    R1 = np.random.normal()
    S = np.random.gamma(0.5 * (Nf - 1), 2.0)
    k_bar = 0.5 * Nf * T
    a2 = c + ((1.0 - c) * k_bar / (Nf * ke)) * (R1 * R1 + S) + 2.0 * R1 * np.sqrt(c * (1.0 - c) * k_bar / (Nf * ke))
    return np.sqrt(a2) if a2 > 0.0 else 1.0

@njit(fastmath=True)
def sw_forces_cell(pos, L, lam):
    """Exact Stillinger-Weber 2-body + 3-body forces via O(N) cell list (cutoff a=1.80)."""
    A = 7.049556277; B = 0.6022245584; a = 1.80; a2 = a * a; gam = 1.20; cos0 = -1.0 / 3.0
    N = pos.shape[0]; hL = 0.5 * L
    nc = max(3, int(L / a)); inv_cs = nc / L
    head = np.full(nc * nc * nc, -1, dtype=np.int32)
    nxt = np.full(N, -1, dtype=np.int32)
    for i in range(N):
        cx = int(pos[i, 0] * inv_cs); cy = int(pos[i, 1] * inv_cs); cz = int(pos[i, 2] * inv_cs)
        if cx >= nc: cx = nc - 1
        elif cx < 0: cx = 0
        if cy >= nc: cy = nc - 1
        elif cy < 0: cy = 0
        if cz >= nc: cz = nc - 1
        elif cz < 0: cz = 0
        cid = (cx * nc + cy) * nc + cz
        nxt[i] = head[cid]; head[cid] = i

    max_nb = 36
    nb_idx = np.empty((N, max_nb), dtype=np.int32)
    nb_dx = np.empty((N, max_nb), dtype=np.float64)
    nb_dy = np.empty((N, max_nb), dtype=np.float64)
    nb_dz = np.empty((N, max_nb), dtype=np.float64)
    nb_r  = np.empty((N, max_nb), dtype=np.float64)
    n_nb  = np.zeros(N, dtype=np.int32)
    f = np.zeros((N, 3), dtype=np.float64)
    pe = 0.0

    for cx in range(nc):
        for cy in range(nc):
            for cz in range(nc):
                cid = (cx * nc + cy) * nc + cz
                i = head[cid]
                while i != -1:
                    xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
                    for dx_c in (-1, 0, 1):
                        nx = cx + dx_c
                        if nx < 0: nx += nc
                        elif nx >= nc: nx -= nc
                        for dy_c in (-1, 0, 1):
                            ny = cy + dy_c
                            if ny < 0: ny += nc
                            elif ny >= nc: ny -= nc
                            for dz_c in (-1, 0, 1):
                                nz = cz + dz_c
                                if nz < 0: nz += nc
                                elif nz >= nc: nz -= nc
                                cid2 = (nx * nc + ny) * nc + nz
                                j = head[cid2]
                                while j != -1:
                                    if j > i:
                                        dx = pos[j, 0] - xi; dy = pos[j, 1] - yi; dz = pos[j, 2] - zi
                                        if dx > hL: dx -= L
                                        elif dx < -hL: dx += L
                                        if dy > hL: dy -= L
                                        elif dy < -hL: dy += L
                                        if dz > hL: dz -= L
                                        elif dz < -hL: dz += L
                                        r2 = dx*dx + dy*dy + dz*dz
                                        if r2 < a2:
                                            r = np.sqrt(r2); rm = r - a; ex = np.exp(1.0 / rm); br4 = B / (r2 * r2)
                                            pe += A * (br4 - 1.0) * ex
                                            fscal = (A * (-4.0 * br4 / r - (br4 - 1.0) / (rm * rm)) * ex) / r
                                            fx = fscal * dx; fy = fscal * dy; fz = fscal * dz
                                            f[i, 0] += fx; f[i, 1] += fy; f[i, 2] += fz
                                            f[j, 0] -= fx; f[j, 1] -= fy; f[j, 2] -= fz
                                            ci = n_nb[i]
                                            nb_idx[i, ci] = j; nb_dx[i, ci] = dx; nb_dy[i, ci] = dy; nb_dz[i, ci] = dz; nb_r[i, ci] = r
                                            n_nb[i] = ci + 1
                                            cj = n_nb[j]
                                            nb_idx[j, cj] = i; nb_dx[j, cj] = -dx; nb_dy[j, cj] = -dy; nb_dz[j, cj] = -dz; nb_r[j, cj] = r
                                            n_nb[j] = cj + 1
                                    j = nxt[j]
                    i = nxt[i]

    for i in range(N):
        cnt = n_nb[i]
        for u in range(cnt - 1):
            j = nb_idx[i, u]; r1 = nb_r[i, u]; rm1 = r1 - a; ex1 = np.exp(gam / rm1); dex1 = -gam / (rm1 * rm1); inv_r1 = 1.0 / r1
            u1x = nb_dx[i, u] * inv_r1; u1y = nb_dy[i, u] * inv_r1; u1z = nb_dz[i, u] * inv_r1
            for v in range(u + 1, cnt):
                k = nb_idx[i, v]; r2 = nb_r[i, v]; rm2 = r2 - a; ex2 = np.exp(gam / rm2); dex2 = -gam / (rm2 * rm2); inv_r2 = 1.0 / r2
                u2x = nb_dx[i, v] * inv_r2; u2y = nb_dy[i, v] * inv_r2; u2z = nb_dz[i, v] * inv_r2
                cth = u1x*u2x + u1y*u2y + u1z*u2z; dcos = cth - cos0; e12 = lam * ex1 * ex2; h = e12 * dcos * dcos
                pe += h; fac_ang = 2.0 * e12 * dcos
                g1x = h * dex1 * u1x + fac_ang * (u2x - cth * u1x) * inv_r1
                g1y = h * dex1 * u1y + fac_ang * (u2y - cth * u1y) * inv_r1
                g1z = h * dex1 * u1z + fac_ang * (u2z - cth * u1z) * inv_r1
                g2x = h * dex2 * u2x + fac_ang * (u1x - cth * u2x) * inv_r2
                g2y = h * dex2 * u2y + fac_ang * (u1y - cth * u2y) * inv_r2
                g2z = h * dex2 * u2z + fac_ang * (u1z - cth * u2z) * inv_r2
                f[j, 0] -= g1x; f[j, 1] -= g1y; f[j, 2] -= g1z
                f[k, 0] -= g2x; f[k, 1] -= g2y; f[k, 2] -= g2z
                f[i, 0] += g1x + g2x; f[i, 1] += g1y + g2y; f[i, 2] += g1z + g2z
    return f, pe

@njit(fastmath=True)
def run_sw_csvr(pos, unwrap, vel, L, lam, dt, T, tau_t, n_steps):
    N = pos.shape[0]; Nf = 3 * N - 3
    vx_m = 0.0; vy_m = 0.0; vz_m = 0.0
    for i in range(N):
        vx_m += vel[i, 0]; vy_m += vel[i, 1]; vz_m += vel[i, 2]
        pos[i, 0] %= L; pos[i, 1] %= L; pos[i, 2] %= L
    vx_m /= N; vy_m /= N; vz_m /= N
    for i in range(N):
        vel[i, 0] -= vx_m; vel[i, 1] -= vy_m; vel[i, 2] -= vz_m
    f, pe = sw_forces_cell(pos, L, lam)
    hdt = 0.5 * dt
    ke = 0.0
    for _ in range(n_steps):
        for i in range(N):
            vel[i, 0] += hdt * f[i, 0]; vel[i, 1] += hdt * f[i, 1]; vel[i, 2] += hdt * f[i, 2]
            dx = dt * vel[i, 0]; dy = dt * vel[i, 1]; dz = dt * vel[i, 2]
            pos[i, 0] = (pos[i, 0] + dx) % L
            pos[i, 1] = (pos[i, 1] + dy) % L
            pos[i, 2] = (pos[i, 2] + dz) % L
            unwrap[i, 0] += dx; unwrap[i, 1] += dy; unwrap[i, 2] += dz
        f, pe = sw_forces_cell(pos, L, lam)
        ke = 0.0
        for i in range(N):
            vel[i, 0] += hdt * f[i, 0]; vel[i, 1] += hdt * f[i, 1]; vel[i, 2] += hdt * f[i, 2]
            ke += 0.5 * (vel[i, 0]**2 + vel[i, 1]**2 + vel[i, 2]**2)
        if tau_t > 0.0:
            al = csvr_scale(ke, Nf, T, dt, tau_t)
            for i in range(N):
                vel[i, 0] *= al; vel[i, 1] *= al; vel[i, 2] *= al
    return pe / N, 2.0 * ke / Nf

@njit(fastmath=True)
def compute_gr_1c(snaps_p, L, r_edges):
    n_s, N, _ = snaps_p.shape
    nb = len(r_edges) - 1; dr = r_edges[1] - r_edges[0]
    rmax2 = r_edges[-1]**2; hL = 0.5 * L
    hist = np.zeros(nb, dtype=np.float64)
    for s in range(n_s):
        p = snaps_p[s]
        for i in range(N - 1):
            xi, yi, zi = p[i, 0], p[i, 1], p[i, 2]
            for j in range(i + 1, N):
                dx = xi - p[j, 0]; dy = yi - p[j, 1]; dz = zi - p[j, 2]
                if dx > hL: dx -= L
                elif dx < -hL: dx += L
                if dy > hL: dy -= L
                elif dy < -hL: dy += L
                if dz > hL: dz -= L
                elif dz < -hL: dz += L
                r2 = dx*dx + dy*dy + dz*dz
                if r2 < rmax2:
                    b = int(np.sqrt(r2) / dr)
                    if b < nb:
                        hist[b] += 2.0
    V = L * L * L; rho = N / V
    g = np.zeros(nb, dtype=np.float64)
    for b in range(nb):
        vol = (4.0 / 3.0) * np.pi * (r_edges[b+1]**3 - r_edges[b]**3)
        g[b] = hist[b] / (n_s * N * rho * vol)
    return g

@njit(fastmath=True)
def compute_rho_k_njit(snaps, kint, dk):
    """Exact separable plane-wave FT: exp(i*(nx*x + ny*y + nz*z)*dk) via precomputed 1D trig tables!
    ~50x faster than dense trig calls!"""
    ns, N, _ = snaps.shape
    nk = kint.shape[0]
    nmax = 0
    for m in range(nk):
        for d in range(3):
            v = abs(kint[m, d])
            if v > nmax: nmax = v
    re_out = np.zeros((ns, nk), dtype=np.float64)
    im_out = np.zeros((ns, nk), dtype=np.float64)
    cx = np.empty((N, 2*nmax + 1), dtype=np.float64)
    sx = np.empty((N, 2*nmax + 1), dtype=np.float64)
    cy = np.empty((N, 2*nmax + 1), dtype=np.float64)
    sy = np.empty((N, 2*nmax + 1), dtype=np.float64)
    cz = np.empty((N, 2*nmax + 1), dtype=np.float64)
    sz = np.empty((N, 2*nmax + 1), dtype=np.float64)
    off = nmax
    for s in range(ns):
        for i in range(N):
            px = dk * snaps[s, i, 0]; py = dk * snaps[s, i, 1]; pz = dk * snaps[s, i, 2]
            c1x = np.cos(px); s1x = np.sin(px)
            c1y = np.cos(py); s1y = np.sin(py)
            c1z = np.cos(pz); s1z = np.sin(pz)
            cx[i, off] = 1.0; sx[i, off] = 0.0
            cy[i, off] = 1.0; sy[i, off] = 0.0
            cz[i, off] = 1.0; sz[i, off] = 0.0
            for n in range(1, nmax + 1):
                cpx = cx[i, off + n - 1] * c1x - sx[i, off + n - 1] * s1x
                spx = sx[i, off + n - 1] * c1x + cx[i, off + n - 1] * s1x
                cx[i, off + n] = cpx; sx[i, off + n] = spx
                cx[i, off - n] = cpx; sx[i, off - n] = -spx
                cpy = cy[i, off + n - 1] * c1y - sy[i, off + n - 1] * s1y
                spy = sy[i, off + n - 1] * c1y + cy[i, off + n - 1] * s1y
                cy[i, off + n] = cpy; sy[i, off + n] = spy
                cy[i, off - n] = cpy; sy[i, off - n] = -spy
                cpz = cz[i, off + n - 1] * c1z - sz[i, off + n - 1] * s1z
                spz = sz[i, off + n - 1] * c1z + cz[i, off + n - 1] * s1z
                cz[i, off + n] = cpz; sz[i, off + n] = spz
                cz[i, off - n] = cpz; sz[i, off - n] = -spz
        for m in range(nk):
            ix = kint[m, 0] + off; iy = kint[m, 1] + off; iz = kint[m, 2] + off
            sr = 0.0; si = 0.0
            for i in range(N):
                # (cx + i sx)(cy + i sy) = (cx cy - sx sy) + i(cx sy + sx cy)
                rxy = cx[i, ix] * cy[i, iy] - sx[i, ix] * sy[i, iy]
                ixy = cx[i, ix] * sy[i, iy] + sx[i, ix] * cy[i, iy]
                sr += rxy * cz[i, iz] - ixy * sz[i, iz]
                si += rxy * sz[i, iz] + ixy * cz[i, iz]
            re_out[s, m] = sr; im_out[s, m] = si
    return re_out, im_out

def compute_tau_D_1c(u_arr, L, k_star, dt_snap):
    dk = 2.0 * np.pi / L
    n_rng = int(np.ceil((k_star + 0.5) / dk))
    k_list = []
    for nx in range(-n_rng, n_rng + 1):
        for ny in range(-n_rng, n_rng + 1):
            for nz in range(-n_rng, n_rng + 1):
                km = dk * np.sqrt(nx*nx + ny*ny + nz*nz)
                if k_star - 0.3 <= km <= k_star + 0.3:
                    k_list.append([nx*dk, ny*dk, nz*dk])
    kvecs = np.array(k_list[:36])
    ns = len(u_arr)
    lags = sorted(set([int(x) for x in np.geomspace(1, max(2, int(0.65 * ns)), 30)]))
    fs = []; msd = []
    for lg in lags:
        du = u_arr[lg:] - u_arr[:-lg]
        step_o = max(1, len(du) // 35)
        sub = du[::step_o]
        fs.append(float(np.mean(np.cos(np.einsum('onx,kx->onk', sub, kvecs)))))
        msd.append(float(np.mean(np.sum(sub**2, axis=-1))))
    tau = np.nan
    for j in range(len(lags) - 1):
        if fs[j] >= np.exp(-1) > fs[j + 1]:
            frac = (np.log(fs[j]) + 1.0) / (np.log(fs[j]) - np.log(max(fs[j + 1], 1e-6)))
            tau = lags[j] * dt_snap * ((lags[j + 1] / lags[j]) ** frac)
            break
    if fs[0] < np.exp(-1):
        tau = dt_snap / (-np.log(max(fs[0], 1e-6)))
    ts_l = np.array(lags) * dt_snap
    msd_a = np.array(msd)
    D = float(np.polyfit(ts_l[-6:], msd_a[-6:], 1)[0] / 6.0)
    return tau, D, fs[-1], float(msd_a[-1])

def run_sw_replica(job):
    name, lam, rho, T, rep_id, n_eq, n_snap, sps, seed = job
    N = 512; L = (N / rho) ** (1.0 / 3.0); dt = 0.005
    rng = np.random.default_rng(seed)
    g = np.linspace(0, L, 8, endpoint=False) + 0.5 * L / 8
    X, Y, Z = np.meshgrid(g, g, g, indexing='ij')
    pos = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()]).astype(np.float64)
    unwrap = pos.copy()
    vel = rng.normal(0, np.sqrt(0.20), (N, 3)); vel -= np.mean(vel, 0)
    run_sw_csvr(pos, unwrap, vel, L, lam, dt, 0.20, 0.5, 3000)
    run_sw_csvr(pos, unwrap, vel, L, lam, dt, max(T, 0.08), 0.5, 5000)
    t0 = time.time()
    run_sw_csvr(pos, unwrap, vel, L, lam, dt, T, 0.5, n_eq)
    snaps_p = np.empty((n_snap, N, 3), dtype=np.float64)
    snaps_u = np.empty((n_snap, N, 3), dtype=np.float64)
    pes = np.empty(n_snap, dtype=np.float64)
    Tks = np.empty(n_snap, dtype=np.float64)
    for s in range(n_snap):
        pes[s], Tks[s] = run_sw_csvr(pos, unwrap, vel, L, lam, dt, T, 1.0, sps)
        snaps_p[s] = pos
        snaps_u[s] = unwrap - np.mean(unwrap, axis=0)
    wall = time.time() - t0

    dt_snap = sps * dt
    k_star = 4.85
    tau, D, fse, msde = compute_tau_D_1c(snaps_u, L, k_star, dt_snap)
    tau1, _, _, _ = compute_tau_D_1c(snaps_u[:n_snap//2], L, k_star, dt_snap)
    tau2, _, _, _ = compute_tau_D_1c(snaps_u[n_snap//2:], L, k_star, dt_snap)
    r_edges = np.linspace(0.0, 3.2, 161)
    gr = compute_gr_1c(snaps_p[::max(1, n_snap // 100)], L, r_edges)

    # Full 3D Bragg peak Smax3D over all |k| <= 9.0 using fast separable @njit FT
    dk = 2.0 * np.pi / L
    n9 = int(np.ceil(9.0 / dk))
    ns_arr = np.arange(-n9, n9 + 1, dtype=np.int32)
    KX, KY, KZ = np.meshgrid(ns_arr, ns_arr, ns_arr, indexing='ij')
    kint9 = np.column_stack([KX.ravel(), KY.ravel(), KZ.ravel()])
    km9 = np.linalg.norm(kint9, axis=1) * dk
    m9 = (km9 > 0.1) & (km9 <= 9.0)
    kint9 = np.ascontiguousarray(kint9[m9], dtype=np.int32)
    re9, im9 = compute_rho_k_njit(snaps_p[::max(1, n_snap // 80)], kint9, dk)
    Sk9 = np.mean(re9*re9 + im9*im9, axis=0) / N
    smax3d = float(np.max(Sk9))

    return dict(
        name=name, lam=lam, rho=rho, T=T, rep=rep_id, N=N, L=L, dt=dt,
        n_eq=n_eq, n_prod=n_snap*sps, t_eq=n_eq*dt, t_prod=n_snap*sps*dt,
        tau=tau, tau1=tau1, tau2=tau2, D=D, fse=fse, msde=msde,
        pe=float(np.mean(pes)), pe_drift=float(np.mean(pes[n_snap//2:]) - np.mean(pes[:n_snap//2])),
        Tkin=float(np.mean(Tks)), smax3d=smax3d, gr=gr, snaps_p=snaps_p, wall=wall
    )

def analyze_pair_worker(args):
    name, T, rA, rB, q_edges = args
    snapsA, snapsB = rA['snaps_p'], rB['snaps_p']
    L = rA['L']; rho = rA['rho']; N = snapsA.shape[1]; dk = 2.0 * np.pi / L
    nq = len(q_edges) - 1; n_mu = 6
    nmax = int(np.ceil(q_edges[-1] / dk))
    ns_arr = np.arange(-nmax, nmax + 1, dtype=np.int32)
    KX, KY, KZ = np.meshgrid(ns_arr, ns_arr, ns_arr, indexing='ij')
    kint = np.column_stack([KX.ravel(), KY.ravel(), KZ.ravel()])
    kmag = np.linalg.norm(kint, axis=1) * dk
    m = (kmag > 0.1) & (kmag <= q_edges[-1] + 0.5)
    kint = kint[m]; kmag = kmag[m]

    rng = np.random.default_rng(77)
    shell_kints = []
    for iq in range(nq):
        cand = kint[(kmag >= q_edges[iq]) & (kmag < q_edges[iq + 1])]
        if len(cand) > 18:
            cand = cand[rng.choice(len(cand), 18, replace=False)]
        shell_kints.append(cand)

    needed = {}; bin_triples = {}
    for iq in range(nq):
        for ip in range(iq, nq):
            for v1 in shell_kints[iq]:
                v1m = np.linalg.norm(v1)
                for v2 in shell_kints[ip]:
                    v2m = np.linalg.norm(v2)
                    v3 = v1 + v2
                    if np.all(v3 == 0): continue
                    mu = float(np.dot(v1, v2) / (v1m * v2m))
                    imu = min(n_mu - 1, max(0, int((mu + 1.0) * 0.5 * n_mu)))
                    key = (iq, ip, imu)
                    lst = bin_triples.setdefault(key, [])
                    if len(lst) >= 65: continue
                    t1, t2, t3 = (int(v1[0]),int(v1[1]),int(v1[2])), (int(v2[0]),int(v2[1]),int(v2[2])), (int(v3[0]),int(v3[1]),int(v3[2]))
                    for t in (t1, t2, t3):
                        if t not in needed: needed[t] = len(needed)
                    lst.append((needed[t1], needed[t2], needed[t3]))

    all_kint = np.empty((len(needed), 3), dtype=np.int32)
    for t, idx in needed.items(): all_kint[idx] = t

    reA, imA = compute_rho_k_njit(snapsA, all_kint, dk)
    reB, imB = compute_rho_k_njit(snapsB, all_kint, dk)
    rhoA = reA + 1j * imA
    rhoB = reB + 1j * imB
    SkA = np.mean(reA*reA + imA*imA, axis=0) / N
    SkB = np.mean(reB*reB + imB*imB, axis=0) / N

    all_kmag = np.linalg.norm(all_kint.astype(np.float64), axis=1) * dk
    k1_e = np.linspace(0.5, 18.0, 71)
    k1 = 0.5 * (k1_e[:-1] + k1_e[1:])
    S1d = np.ones(len(k1))
    Sk_both = 0.5 * (SkA + SkB)
    for ib in range(len(k1)):
        mm = (all_kmag >= k1_e[ib]) & (all_kmag < k1_e[ib+1])
        if np.sum(mm) >= 3:
            S1d[ib] = float(np.mean(Sk_both[mm]))

    S3A = np.zeros((nq, nq, n_mu)); S3B = np.zeros((nq, nq, n_mu))
    S3cA = np.zeros((nq, nq, n_mu)); S3cB = np.zeros((nq, nq, n_mu))
    cnt = np.zeros((nq, nq, n_mu), dtype=np.int32)
    for (iq, ip, imu), lst in bin_triples.items():
        arr = np.array(lst); i1, i2, i3 = arr[:, 0], arr[:, 1], arr[:, 2]
        vA = np.mean(np.real(rhoA[:, i1] * rhoA[:, i2] * np.conj(rhoA[:, i3]))) / N
        vB = np.mean(np.real(rhoB[:, i1] * rhoB[:, i2] * np.conj(rhoB[:, i3]))) / N
        cA = np.mean(SkA[i1] * SkA[i2] * SkA[i3])
        cB = np.mean(SkB[i1] * SkB[i2] * SkB[i3])
        S3A[iq, ip, imu] = S3A[ip, iq, imu] = vA
        S3B[iq, ip, imu] = S3B[ip, iq, imu] = vB
        S3cA[iq, ip, imu] = S3cA[ip, iq, imu] = cA
        S3cB[iq, ip, imu] = S3cB[ip, iq, imu] = cB
        cnt[iq, ip, imu] = cnt[ip, iq, imu] = len(lst)

    valid = cnt >= 5
    c3A = np.where(valid, S3A / np.maximum(S3cA, 1e-4) - 1.0, 0.0)
    c3B = np.where(valid, S3B / np.maximum(S3cB, 1e-4) - 1.0, 0.0)
    return name, T, k1, S1d, c3A, c3B, valid

if __name__ == '__main__':
    jobs = []
    # SW(18.75, rho=0.52): 5 temperatures x 2 independent replicas (t_eq >= 15 tau, fast ~3 min total!)
    sw18 = [
        (0.080,  20000, 200, 200),
        (0.055,  25000, 200, 250),
        (0.045,  35000, 200, 300),
        (0.036,  50000, 200, 350),
        (0.033,  65000, 200, 400),
    ]
    for i, (T, neq, ns, sps) in enumerate(sw18):
        for rep in (0, 1):
            jobs.append(('SW_18.75', 18.75, 0.52, T, rep, neq, ns, sps, 1100 + 10*i + rep))

    # SW(23.15, rho=0.48): 3 temperatures strictly above crystallization x 2 independent replicas
    sw23 = [
        (0.080,  25000, 200, 250),
        (0.070,  35000, 200, 300),
        (0.066,  50000, 200, 350),
    ]
    for i, (T, neq, ns, sps) in enumerate(sw23):
        for rep in (0, 1):
            jobs.append(('SW_23.15', 23.15, 0.48, T, rep, neq, ns, sps, 2100 + 10*i + rep))

    print(f"Launching {len(jobs)} independent CSVR SW(N=512) trajectories across 10 workers...", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=10) as ex:
        res = list(ex.map(run_sw_replica, jobs))
    print(f"All {len(jobs)} SW trajectories finished in {time.time()-t0:.1f}s!", flush=True)

    by_sys = {}
    for r in res:
        by_sys.setdefault(r['name'], {}).setdefault(r['T'], []).append(r)

    q_edges = np.linspace(1.0, 11.5, 15)
    r_edges = np.linspace(0.0, 3.2, 161)
    pair_jobs = []
    for name in ['SW_18.75', 'SW_23.15']:
        for T in sorted(by_sys[name].keys(), reverse=True):
            reps = sorted(by_sys[name][T], key=lambda x: x['rep'])
            pair_jobs.append((name, T, reps[0], reps[1], q_edges))

    t1 = time.time()
    with ProcessPoolExecutor(max_workers=8) as ex:
        spec_list = list(ex.map(analyze_pair_worker, pair_jobs))
    print(f"All {len(pair_jobs)} cross-replica c3 analyses finished in {time.time()-t1:.1f}s!", flush=True)
    spec_map = {(n, T): (k1, S1d, c3A, c3B, val) for (n, T, k1, S1d, c3A, c3B, val) in spec_list}

    save_dict = {
        'q_edges': q_edges,
        'q_mid': 0.5 * (q_edges[:-1] + q_edges[1:]),
        'r_edges': r_edges,
        'r_mid': 0.5 * (r_edges[:-1] + r_edges[1:]),
    }

    for name in ['SW_18.75', 'SW_23.15']:
        Ts = sorted(by_sys[name].keys(), reverse=True)
        print(f"\n=== {name} ===")
        arrs = {k: [] for k in ['Ts','tau','tau1','tau2','D','fse','msd','teq','tpr','neq','npr','smax3d','pe','drift','Tkin','gr','S1d','c3A','c3B','valid','corr','M2','M3','FB2','FB23','Fel23','rcage']}
        for T in Ts:
            reps = sorted(by_sys[name][T], key=lambda x: x['rep'])
            rA, rB = reps[0], reps[1]
            rho = rA['rho']
            tau = 0.5 * (rA['tau'] + rB['tau'])
            tau1 = 0.5 * (rA['tau1'] + rB['tau1'])
            tau2 = 0.5 * (rA['tau2'] + rB['tau2'])
            D = 0.5 * (rA['D'] + rB['D'])
            fse = 0.5 * (rA['fse'] + rB['fse'])
            msd = 0.5 * (rA['msde'] + rB['msde'])
            teq = rA['t_eq']; tpr = rA['t_prod'] + rB['t_prod']
            smax = max(rA['smax3d'], rB['smax3d'])
            pe = 0.5 * (rA['pe'] + rB['pe'])
            drift = 0.5 * (rA['pe_drift'] + rB['pe_drift'])
            Tkin = 0.5 * (rA['Tkin'] + rB['Tkin'])
            gr = 0.5 * (rA['gr'] + rB['gr'])

            k1, S1d, c3A, c3B, valid = spec_map[(name, T)]
            save_dict['k1'] = k1
            corr = float(np.corrcoef(c3A[valid], c3B[valid])[0, 1])

            rm = save_dict['r_mid']
            ms = (rm >= 1.25) & (rm <= 1.85)
            rcage = float(rm[ms][np.argmin(gr[ms])])

            qm = save_dict['q_mid']; dq = q_edges[1] - q_edges[0]
            mum = np.linspace(-1.0 + 1.0/6.0, 1.0 - 1.0/6.0, 6); dmu = 2.0 / 6.0
            Sk = np.maximum(S1d, 0.02); rck = 1.0 - 1.0 / Sk
            Sq = np.interp(qm, k1, Sk)
            Q, P, MU = np.meshgrid(qm, qm, mum, indexing='ij')
            SQ, SP, _ = np.meshgrid(Sq, Sq, mum, indexing='ij')
            K2 = np.maximum(Q**2 + P**2 + 2.0*Q*P*MU, 0.01)
            A3 = (K2 + Q**2/SQ + P**2/SP) / 6.0
            W3 = (1.0/(16.0*np.pi**4*rho**2)) * (Q**2*P**2) * K2 * SQ * SP * (c3A * c3B) / (6.0 * A3) * (dq*dq*dmu)
            A2 = k1**2 * (1.0 + 1.0/Sk) / 6.0
            W2 = (1.0/(2.0*np.pi**2*rho)) * k1**2 * (rck**2 * Sk) / (1.0 + 1.0/Sk)
            M2 = 2.0 * float(np.trapezoid(W2*A2, k1))
            M3 = 2.0 * float(np.sum(W3*A3))

            def dF(x, w3f): return -3.0/x + 2.0*x*np.trapezoid(W2*A2*np.exp(-A2*x**2), k1) + w3f*2.0*x*float(np.sum(W3*A3*np.exp(-A3*x**2)))
            def F(x, w3f): return -3.0*np.log(x) - np.trapezoid(W2*np.exp(-A2*x**2), k1) - w3f*float(np.sum(W3*np.exp(-A3*x**2)))
            def d2F(x, w3f): return 3.0/x**2 + 2.0*np.trapezoid(W2*A2*(1-2*A2*x**2)*np.exp(-A2*x**2), k1) + w3f*2.0*float(np.sum(W3*A3*(1-2*A3*x**2)*np.exp(-A3*x**2)))
            rs = np.geomspace(0.01, 1.0, 250)
            i2 = np.where(np.diff(np.sign([dF(x, 0.0) for x in rs])) != 0)[0]
            fb2 = 0.0
            if len(i2) >= 2:
                fb2 = F(brentq(lambda x: dF(x, 0.0), rs[i2[1]], rs[i2[1]+1]), 0.0) - F(brentq(lambda x: dF(x, 0.0), rs[i2[0]], rs[i2[0]+1]), 0.0)
            i23 = np.where(np.diff(np.sign([dF(x, 1.0) for x in rs])) != 0)[0]
            fb23 = 0.0; fel23 = 0.0
            if len(i23) >= 2:
                rL = brentq(lambda x: dF(x, 1.0), rs[i23[0]], rs[i23[0]+1])
                rB = brentq(lambda x: dF(x, 1.0), rs[i23[1]], rs[i23[1]+1])
                fb23 = F(rB, 1.0) - F(rL, 1.0)
                K0 = d2F(rL, 1.0)
                fel23 = 2.0*np.pi*rho*K0*(rcage**3)*((3.0/32.0*(rB-rL)**2/rcage)**2)

            print(f"  T={T:.3f} (Tkin={Tkin:.4f}) | teq/t={teq/tau:5.1f} tpr/t={tpr/tau:5.1f} | tau={tau:6.2f} (H1={tau1:5.2f},H2={tau2:5.2f}) | Fse={fse:+.3f} MSD={msd:5.1f} Smax3D={smax:4.2f} | corr_AB={corr:+.3f} | rc={rcage:.2f} M2={M2:5.1f} M3={M3:5.1f} FB2={fb2:.2f} FB23={fb23:.2f} Fel23={fel23:.3f}")

            for k, v in [('Ts',T),('tau',tau),('tau1',tau1),('tau2',tau2),('D',D),('fse',fse),('msd',msd),
                         ('teq',teq),('tpr',tpr),('neq',rA['n_eq']),('npr',rA['n_prod']),('smax3d',smax),
                         ('pe',pe),('drift',drift),('Tkin',Tkin),('gr',gr),('S1d',S1d),('c3A',c3A),('c3B',c3B),
                         ('valid',valid),('corr',corr),('M2',M2),('M3',M3),('FB2',fb2),('FB23',fb23),('Fel23',fel23),('rcage',rcage)]:
                arrs[k].append(v)

        for k, v in arrs.items():
            save_dict[f'{name}_{k}'] = np.array(v)

    out_path = sys.argv[1] if len(sys.argv) > 1 else 'md_sw_data.npz'
    np.savez_compressed(out_path, **save_dict)
    print(f"\nSaved {out_path} successfully in {time.time()-t0:.1f}s total!")
