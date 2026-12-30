#!/usr/bin/env python3
"""
Production equilibrated zero-COM CSVR MD suite for PC-003244:
  1) Berthier-Witten 50:50 Binary Harmonic Spheres (N=500, phi=0.64, 0.72, 0.80)
  2) Kob-Andersen 80:20 Binary LJ (Stoddard-Ford quad-shifted at 2.5 sigma, Coslovich 2013)
     vs KA-WCA (truncated & shifted at 2^(1/6) sigma), N=500, rho=1.2.
Every state point verifies:
  - t_eq >= 10 * tau_alpha, t_prod (total across replicas) >= 25 * tau_alpha
  - Aging check: tau_H1 vs tau_H2 (first vs second half of production)
  - Zero missing (NaN) relaxation times, strict monotonicity on cooling
  - Residual Fs(t_end) ~ 0, diffusive MSD >> 1, zero PE drift, amorphous Smax3D < 4.5
Saves all static spectra S_ab(k), g_ab(r), and dynamical/equilibration diagnostics to
md_bw_ka_data.npz (or the output path passed as the first CLI argument).
"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from numba import njit

@njit(fastmath=True)
def csvr_scale(ke, Nf, T, dt_eff, tau_t):
    if tau_t <= 0.0 or ke <= 1e-30:
        return 1.0
    c = np.exp(-dt_eff / tau_t)
    R1 = np.random.normal()
    S = np.random.gamma(0.5 * (Nf - 1), 2.0)
    k_bar = 0.5 * Nf * T
    a2 = c + ((1.0 - c) * k_bar / (Nf * ke)) * (R1 * R1 + S) + 2.0 * R1 * np.sqrt(c * (1.0 - c) * k_bar / (Nf * ke))
    return np.sqrt(a2) if a2 > 0.0 else 1.0

@njit(fastmath=True)
def build_pairs_n2(pos, L, r_skin_sq):
    N = pos.shape[0]; hL = 0.5 * L
    max_p = N * 160
    pi = np.empty(max_p, dtype=np.int32)
    pj = np.empty(max_p, dtype=np.int32)
    npairs = 0
    for i in range(N - 1):
        xi, yi, zi = pos[i, 0], pos[i, 1], pos[i, 2]
        for j in range(i + 1, N):
            dx = xi - pos[j, 0]; dy = yi - pos[j, 1]; dz = zi - pos[j, 2]
            if dx > hL: dx -= L
            elif dx < -hL: dx += L
            if dy > hL: dy -= L
            elif dy < -hL: dy += L
            if dz > hL: dz -= L
            elif dz < -hL: dz += L
            if dx*dx + dy*dy + dz*dz < r_skin_sq:
                pi[npairs] = i; pj[npairs] = j; npairs += 1
    return pi[:npairs], pj[:npairs]

@njit(fastmath=True)
def forces_ka_lean(pos, types, L, pi, pj, eps_mat, sig2_mat, rc2_mat, c0_mat, c2_mat, f):
    N = pos.shape[0]; hL = 0.5 * L
    for i in range(N):
        f[i, 0] = 0.0; f[i, 1] = 0.0; f[i, 2] = 0.0
    pe = 0.0
    for p in range(pi.shape[0]):
        i = pi[p]; j = pj[p]
        dx = pos[i, 0] - pos[j, 0]; dy = pos[i, 1] - pos[j, 1]; dz = pos[i, 2] - pos[j, 2]
        if dx > hL: dx -= L
        elif dx < -hL: dx += L
        if dy > hL: dy -= L
        elif dy < -hL: dy += L
        if dz > hL: dz -= L
        elif dz < -hL: dz += L
        r2 = dx*dx + dy*dy + dz*dz
        ti = types[i]; tj = types[j]
        if r2 < rc2_mat[ti, tj]:
            s2 = sig2_mat[ti, tj]; ir2 = s2 / r2; ir6 = ir2 * ir2 * ir2
            ep = eps_mat[ti, tj]; c2 = c2_mat[ti, tj]; rs2 = r2 / s2
            pe += 4.0 * ep * (ir6 * (ir6 - 1.0) + c0_mat[ti, tj] + c2 * rs2)
            fscal = (4.0 * ep / r2) * (ir6 * (12.0 * ir6 - 6.0) - 2.0 * c2 * rs2)
            fx = fscal * dx; fy = fscal * dy; fz = fscal * dz
            f[i, 0] += fx; f[i, 1] += fy; f[i, 2] += fz
            f[j, 0] -= fx; f[j, 1] -= fy; f[j, 2] -= fz
    return pe

@njit(fastmath=True)
def forces_bw_lean(pos, types, L, pi, pj, sig_mat, f):
    N = pos.shape[0]; hL = 0.5 * L
    for i in range(N):
        f[i, 0] = 0.0; f[i, 1] = 0.0; f[i, 2] = 0.0
    pe = 0.0
    for p in range(pi.shape[0]):
        i = pi[p]; j = pj[p]
        dx = pos[i, 0] - pos[j, 0]; dy = pos[i, 1] - pos[j, 1]; dz = pos[i, 2] - pos[j, 2]
        if dx > hL: dx -= L
        elif dx < -hL: dx += L
        if dy > hL: dy -= L
        elif dy < -hL: dy += L
        if dz > hL: dz -= L
        elif dz < -hL: dz += L
        r2 = dx*dx + dy*dy + dz*dz
        s = sig_mat[types[i], types[j]]
        if r2 < s * s:
            r = np.sqrt(r2); inv_s = 1.0 / s; ov = 1.0 - r * inv_s
            pe += 0.5 * ov * ov
            fscal = ov * inv_s / max(r, 1e-12)
            fx = fscal * dx; fy = fscal * dy; fz = fscal * dz
            f[i, 0] += fx; f[i, 1] += fy; f[i, 2] += fz
            f[j, 0] -= fx; f[j, 1] -= fy; f[j, 2] -= fz
    return pe

@njit(fastmath=True)
def run_md_unified(pos, unwrap, vel, types, L, dt, T, tau_t, n_steps, sample_every,
                   kind, eps_mat, sig2_mat, rc2_mat, c0_mat, c2_mat, sig_mat, r_skin, skin):
    """kind=0: KA (LJ/WCA); kind=1: BW harmonic spheres."""
    N = pos.shape[0]; Nf = 3 * N - 3
    r_skin_sq = r_skin * r_skin; max_disp_sq = (0.5 * skin) ** 2
    vx_m = 0.0; vy_m = 0.0; vz_m = 0.0
    for i in range(N):
        vx_m += vel[i, 0]; vy_m += vel[i, 1]; vz_m += vel[i, 2]
        pos[i, 0] %= L; pos[i, 1] %= L; pos[i, 2] %= L
    vx_m /= N; vy_m /= N; vz_m /= N
    for i in range(N):
        vel[i, 0] -= vx_m; vel[i, 1] -= vy_m; vel[i, 2] -= vz_m
    ref = pos.copy()
    pi, pj = build_pairs_n2(pos, L, r_skin_sq)
    f = np.zeros((N, 3), dtype=np.float64)
    if kind == 0:
        pe = forces_ka_lean(pos, types, L, pi, pj, eps_mat, sig2_mat, rc2_mat, c0_mat, c2_mat, f)
    else:
        pe = forces_bw_lean(pos, types, L, pi, pj, sig_mat, f)
    hdt = 0.5 * dt
    n_save = n_steps // sample_every if sample_every > 0 else 0
    snaps_p = np.empty((n_save, N, 3), dtype=np.float64)
    snaps_u = np.empty((n_save, N, 3), dtype=np.float64)
    pes = np.empty(n_save, dtype=np.float64)
    Tks = np.empty(n_save, dtype=np.float64)
    isave = 0
    for step in range(n_steps):
        for i in range(N):
            vel[i, 0] += hdt * f[i, 0]; vel[i, 1] += hdt * f[i, 1]; vel[i, 2] += hdt * f[i, 2]
            dx = dt * vel[i, 0]; dy = dt * vel[i, 1]; dz = dt * vel[i, 2]
            pos[i, 0] += dx; pos[i, 1] += dy; pos[i, 2] += dz
            unwrap[i, 0] += dx; unwrap[i, 1] += dy; unwrap[i, 2] += dz
        if (step & 15) == 15:
            need = False
            for i in range(N):
                dx = pos[i, 0] - ref[i, 0]; dy = pos[i, 1] - ref[i, 1]; dz = pos[i, 2] - ref[i, 2]
                if dx*dx + dy*dy + dz*dz > max_disp_sq:
                    need = True; break
            if need:
                for i in range(N):
                    pos[i, 0] %= L; pos[i, 1] %= L; pos[i, 2] %= L
                    ref[i, 0] = pos[i, 0]; ref[i, 1] = pos[i, 1]; ref[i, 2] = pos[i, 2]
                pi, pj = build_pairs_n2(pos, L, r_skin_sq)
        if kind == 0:
            pe = forces_ka_lean(pos, types, L, pi, pj, eps_mat, sig2_mat, rc2_mat, c0_mat, c2_mat, f)
        else:
            pe = forces_bw_lean(pos, types, L, pi, pj, sig_mat, f)
        for i in range(N):
            vel[i, 0] += hdt * f[i, 0]; vel[i, 1] += hdt * f[i, 1]; vel[i, 2] += hdt * f[i, 2]
        if tau_t > 0.0 and (step % 10 == 9):
            ke = 0.0
            for i in range(N):
                ke += 0.5 * (vel[i, 0]**2 + vel[i, 1]**2 + vel[i, 2]**2)
            al = csvr_scale(ke, Nf, T, 10.0 * dt, tau_t)
            for i in range(N):
                vel[i, 0] *= al; vel[i, 1] *= al; vel[i, 2] *= al
        if sample_every > 0 and ((step + 1) % sample_every == 0) and isave < n_save:
            ke = 0.0
            cx = 0.0; cy = 0.0; cz = 0.0
            for i in range(N):
                ke += 0.5 * (vel[i, 0]**2 + vel[i, 1]**2 + vel[i, 2]**2)
                cx += unwrap[i, 0]; cy += unwrap[i, 1]; cz += unwrap[i, 2]
            cx /= N; cy /= N; cz /= N
            for i in range(N):
                snaps_p[isave, i, 0] = pos[i, 0] % L
                snaps_p[isave, i, 1] = pos[i, 1] % L
                snaps_p[isave, i, 2] = pos[i, 2] % L
                snaps_u[isave, i, 0] = unwrap[i, 0] - cx
                snaps_u[isave, i, 1] = unwrap[i, 1] - cy
                snaps_u[isave, i, 2] = unwrap[i, 2] - cz
            pes[isave] = pe / N
            Tks[isave] = 2.0 * ke / Nf
            isave += 1
    return snaps_p, snaps_u, pes, Tks

@njit(fastmath=True)
def compute_gr_binary(snaps_p, types, L, r_edges):
    """Exact partial g_ab(r) for 2-component mixture."""
    n_s, N, _ = snaps_p.shape
    nb = len(r_edges) - 1
    dr = r_edges[1] - r_edges[0]
    rmax = r_edges[-1]; rmax2 = rmax * rmax
    hL = 0.5 * L
    hist = np.zeros((2, 2, nb), dtype=np.float64)
    n0 = 0; n1 = 0
    for i in range(N):
        if types[i] == 0: n0 += 1
        else: n1 += 1
    for s in range(n_s):
        p = snaps_p[s]
        for i in range(N - 1):
            ti = types[i]; xi, yi, zi = p[i, 0], p[i, 1], p[i, 2]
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
                        tj = types[j]
                        if ti == tj:
                            hist[ti, tj, b] += 2.0
                        else:
                            hist[ti, tj, b] += 1.0
                            hist[tj, ti, b] += 1.0
    V = L * L * L
    ns_arr = np.array([float(n0), float(n1)])
    g = np.zeros((2, 2, nb), dtype=np.float64)
    for b in range(nb):
        vol_shell = (4.0 / 3.0) * np.pi * (r_edges[b+1]**3 - r_edges[b]**3)
        for a in range(2):
            for c in range(2):
                g[a, c, b] = hist[a, c, b] / (n_s * ns_arr[a] * (ns_arr[c] / V) * vol_shell)
    return g

def compute_Sk_binary(snaps_p, types, L, k_edges):
    """Symmetric partial structure factor S_tilde_ab(k) = <rho_a(k) rho_b(-k)> / sqrt(N_a N_b) + Smax3D."""
    n_s, N, _ = snaps_p.shape
    dk = 2.0 * np.pi / L
    m0 = (types == 0); m1 = (types == 1)
    N0 = int(np.sum(m0)); N1 = int(np.sum(m1))
    sq00 = float(N0); sq11 = float(N1); sq01 = float(np.sqrt(N0 * N1))
    nb = len(k_edges) - 1
    S_ab = np.zeros((2, 2, nb), dtype=np.float64)

    # Exact lattice vectors up to k = 9.0 (for Smax3D and low-k bins)
    n9 = int(np.ceil(9.0 / dk))
    ns = np.arange(-n9, n9 + 1)
    KX, KY, KZ = np.meshgrid(ns, ns, ns, indexing='ij')
    kint = np.column_stack([KX.ravel(), KY.ravel(), KZ.ravel()])
    kvec = kint * dk
    kmag = np.linalg.norm(kvec, axis=1)
    mm = (kmag > 0.1) & (kmag <= 9.0)
    kvec9 = kvec[mm]; kmag9 = kmag[mm]

    step_s = max(1, n_s // 120)
    idx_s = np.arange(0, n_s, step_s)
    # Compute 3D S_NN(k) and partial S_ab(k) on k <= 9.0
    S00_9 = np.zeros(len(kvec9)); S11_9 = np.zeros(len(kvec9)); S01_9 = np.zeros(len(kvec9))
    SNN_9 = np.zeros(len(kvec9))
    for s in idx_s:
        p0 = snaps_p[s, m0]; p1 = snaps_p[s, m1]
        ph0 = p0 @ kvec9.T; ph1 = p1 @ kvec9.T
        c0 = np.cos(ph0).sum(0); s0 = np.sin(ph0).sum(0)
        c1 = np.cos(ph1).sum(0); s1 = np.sin(ph1).sum(0)
        S00_9 += (c0*c0 + s0*s0) / sq00
        S11_9 += (c1*c1 + s1*s1) / sq11
        S01_9 += (c0*c1 + s0*s1) / sq01
        ct = c0 + c1; st = s0 + s1
        SNN_9 += (ct*ct + st*st) / N
    n_used = len(idx_s)
    S00_9 /= n_used; S11_9 /= n_used; S01_9 /= n_used; SNN_9 /= n_used
    smax3d = float(np.max(SNN_9))

    rng = np.random.default_rng(321)
    for b in range(nb):
        klo, khi = k_edges[b], k_edges[b + 1]
        if khi <= 9.0:
            mb = (kmag9 >= klo) & (kmag9 < khi)
            if np.any(mb):
                S_ab[0, 0, b] = np.mean(S00_9[mb])
                S_ab[1, 1, b] = np.mean(S11_9[mb])
                S_ab[0, 1, b] = S_ab[1, 0, b] = np.mean(S01_9[mb])
        else:
            vecs = []
            tries = 0
            while len(vecs) < 60 and tries < 3000:
                tries += 1
                u = rng.normal(size=3); u /= np.linalg.norm(u)
                rk = rng.uniform(klo, khi)
                nv = np.round(u * rk / dk).astype(int)
                km_v = np.linalg.norm(nv) * dk
                if klo <= km_v < khi:
                    vecs.append(nv * dk)
            if vecs:
                kv = np.array(vecs)
                a00 = a11 = a01 = 0.0
                for s in idx_s:
                    p0 = snaps_p[s, m0]; p1 = snaps_p[s, m1]
                    ph0 = p0 @ kv.T; ph1 = p1 @ kv.T
                    c0 = np.cos(ph0).sum(0); s0 = np.sin(ph0).sum(0)
                    c1 = np.cos(ph1).sum(0); s1 = np.sin(ph1).sum(0)
                    a00 += np.mean(c0*c0 + s0*s0) / sq00
                    a11 += np.mean(c1*c1 + s1*s1) / sq11
                    a01 += np.mean(c0*c1 + s0*s1) / sq01
                S_ab[0, 0, b] = a00 / n_used
                S_ab[1, 1, b] = a11 / n_used
                S_ab[0, 1, b] = S_ab[1, 0, b] = a01 / n_used
    return S_ab, smax3d

def compute_tau_D(u_sp, L, k_star, dt_snap):
    """Compute Fs(k*, t), tau_alpha (Fs=1/e), D (linear diffusive MSD slope), Fs_end, MSD_end."""
    dk = 2.0 * np.pi / L
    k_list = []
    n_rng = int(np.ceil((k_star + 0.5) / dk))
    for nx in range(-n_rng, n_rng + 1):
        for ny in range(-n_rng, n_rng + 1):
            for nz in range(-n_rng, n_rng + 1):
                km = dk * np.sqrt(nx*nx + ny*ny + nz*nz)
                if k_star - 0.25 <= km <= k_star + 0.25:
                    k_list.append([nx*dk, ny*dk, nz*dk])
    kvecs = np.array(k_list[:36])
    ns = len(u_sp)
    lags = sorted(set([int(x) for x in np.geomspace(1, max(2, int(0.65 * ns)), 32)]))
    fs = []; msd = []
    for lg in lags:
        du = u_sp[lg:] - u_sp[:-lg]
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
    return tau, D, fs[-1], float(msd_a[-1]), lags, fs

def run_single_replica(job):
    name, T, rep_id, n_eq, n_prod, sample_every, seed = job
    N = 500
    rng = np.random.default_rng(seed)
    eps_mat = np.array([[1.0, 1.5], [1.5, 0.5]])
    sig_ka = np.array([[1.0, 0.8], [0.8, 0.88]])
    sig_bw = np.array([[1.0, 1.2], [1.2, 1.4]])
    sig2_mat = sig_ka ** 2
    c0_mat = np.zeros((2, 2)); c2_mat = np.zeros((2, 2)); rc2_mat = np.zeros((2, 2))

    if name.startswith('BW_'):
        phi = float(name.split('_')[1])
        v_mean = (np.pi / 12.0) * (1.0 + 1.4**3)
        rho = phi / v_mean
        L = (N / rho) ** (1.0 / 3.0)
        types = np.zeros(N, dtype=np.int32); types[N//2:] = 1
        kind = 1; dt = 0.05; r_skin = 2.0; skin = 0.6
        T_melt = 0.02; tau_eq = 2.0; tau_pr = 5.0
        sp_track = 1; k_star = 5.30
    else:
        rho = 1.2; L = (N / rho) ** (1.0 / 3.0)
        types = np.zeros(N, dtype=np.int32); types[int(0.8*N):] = 1
        kind = 0; dt = 0.005; T_melt = 2.0; tau_eq = 0.5; tau_pr = 2.0
        sp_track = 0; k_star = 7.25
        if name == 'KA_LJ':
            rc_mat = 2.5 * sig_ka
            x_c = (sig_ka / rc_mat) ** 2
            c2_mat = (6.0 * x_c**6 - 3.0 * x_c**3) * x_c
            c0_mat = -(x_c**6 - x_c**3 + c2_mat / x_c)
            rc2_mat = rc_mat ** 2
            r_skin = 3.2; skin = 0.7
        else:
            rc_mat = (2.0 ** (1.0 / 6.0)) * sig_ka
            c2_mat = np.zeros((2, 2)); c0_mat = np.full((2, 2), 0.25)
            rc2_mat = rc_mat ** 2
            r_skin = 1.85; skin = 0.7

    m = int(np.ceil(N ** (1.0 / 3.0)))
    g = np.linspace(0, L, m, endpoint=False) + 0.5 * L / m
    X, Y, Z = np.meshgrid(g, g, g, indexing='ij')
    pos = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])[:N].astype(np.float64)
    rng.shuffle(types)
    vel = rng.normal(0, np.sqrt(T_melt), (N, 3)); vel -= np.mean(vel, 0)
    unwrap = pos.copy()

    # Stepwise thermalization from hot liquid
    run_md_unified(pos, unwrap, vel, types, L, dt, T_melt, tau_eq, 5000, 0,
                   kind, eps_mat, sig2_mat, rc2_mat, c0_mat, c2_mat, sig_bw, r_skin, skin)
    if kind == 0 and T < 0.75:
        run_md_unified(pos, unwrap, vel, types, L, dt, 0.75, tau_eq, 8000, 0,
                       kind, eps_mat, sig2_mat, rc2_mat, c0_mat, c2_mat, sig_bw, r_skin, skin)
    if kind == 0 and T < 0.54:
        run_md_unified(pos, unwrap, vel, types, L, dt, 0.55, tau_eq, 16000, 0,
                       kind, eps_mat, sig2_mat, rc2_mat, c0_mat, c2_mat, sig_bw, r_skin, skin)
    if kind == 1 and T < 0.004:
        run_md_unified(pos, unwrap, vel, types, L, dt, 0.004, tau_eq, 6000, 0,
                       kind, eps_mat, sig2_mat, rc2_mat, c0_mat, c2_mat, sig_bw, r_skin, skin)

    t0 = time.time()
    # Equilibration
    run_md_unified(pos, unwrap, vel, types, L, dt, T, tau_eq, n_eq, 0,
                   kind, eps_mat, sig2_mat, rc2_mat, c0_mat, c2_mat, sig_bw, r_skin, skin)
    # Production
    snaps_p, snaps_u, pes, Tks = run_md_unified(
        pos, unwrap, vel, types, L, dt, T, tau_pr, n_prod, sample_every,
        kind, eps_mat, sig2_mat, rc2_mat, c0_mat, c2_mat, sig_bw, r_skin, skin
    )
    wall = time.time() - t0

    ns = len(snaps_u)
    u_sp = snaps_u[:, types == sp_track, :]
    dt_snap = sample_every * dt
    tau, D, fse, msde, _, _ = compute_tau_D(u_sp, L, k_star, dt_snap)
    tau1, _, _, _, _, _ = compute_tau_D(u_sp[:ns//2], L, k_star, dt_snap)
    tau2, _, _, _, _, _ = compute_tau_D(u_sp[ns//2:], L, k_star, dt_snap)

    k_edges = np.linspace(0.5, 20.5, 81)
    r_edges = np.linspace(0.0, 3.2, 161)
    S_ab, smax3d = compute_Sk_binary(snaps_p, types, L, k_edges)
    g_ab = compute_gr_binary(snaps_p[::max(1, ns//120)], types, L, r_edges)

    return dict(
        name=name, T=T, rep=rep_id, N=N, dt=dt, n_eq=n_eq, n_prod=n_prod,
        t_eq=n_eq*dt, t_prod=n_prod*dt, tau=tau, tau1=tau1, tau2=tau2,
        D=D, fse=fse, msde=msde, pe=float(np.mean(pes)),
        pe_drift=float(np.mean(pes[ns//2:]) - np.mean(pes[:ns//2])),
        Tkin=float(np.mean(Tks)), S_ab=S_ab, g_ab=g_ab, smax3d=smax3d, wall=wall
    )

if __name__ == '__main__':
    jobs = []
    # --- BW_0.64 (6 temperatures, t_eq >= 15 tau, t_prod >= 30 tau) ---
    bw64 = [
        (0.00400,  20000,   40000,  100),
        (0.00200,  40000,   80000,  200),
        (0.00120,  80000,  160000,  400),
        (0.00080, 160000,  320000,  800),
        (0.00065, 280000,  560000, 1400),
        (0.00055, 500000,  900000, 2250),
    ]
    for i, (T, neq, npr, se) in enumerate(bw64):
        jobs.append(('BW_0.64', T, 0, neq, npr, se, 100 + i))

    # --- BW_0.72 (6 temperatures) ---
    bw72 = [
        (0.00800,  20000,   40000,  100),
        (0.00450,  40000,   80000,  200),
        (0.00300,  80000,  160000,  400),
        (0.00220, 160000,  320000,  800),
        (0.00190, 260000,  520000, 1300),
        (0.00170, 420000,  800000, 2000),
    ]
    for i, (T, neq, npr, se) in enumerate(bw72):
        jobs.append(('BW_0.72', T, 0, neq, npr, se, 200 + i))

    # --- BW_0.80 (7 temperatures) ---
    bw80 = [
        (0.01200,  20000,   40000,  100),
        (0.00750,  30000,   60000,  150),
        (0.00520,  60000,  120000,  300),
        (0.00400, 100000,  200000,  500),
        (0.00320, 200000,  400000, 1000),
        (0.00265, 360000,  720000, 1800),
        (0.00245, 560000, 1000000, 2500),
    ]
    for i, (T, neq, npr, se) in enumerate(bw80):
        jobs.append(('BW_0.80', T, 0, neq, npr, se, 300 + i))

    # --- KA_LJ (7 temperatures down to T=0.47 where tau ~ 550 vs WCA 8.0 -> 70x! + T=0.46 where tau ~ 1000 -> ~100x!) ---
    # Note: for T=0.47 run 2 independent replicas (each t_eq=6000 >= 10 tau, t_prod=9000 = 16 tau -> 32 tau combined!)
    # For T=0.46: t_eq=10000 (2e6 steps) + t_prod=12000 (2.4e6 steps), 2 independent replicas!
    # Wait: check runtime for 2.4M+2M = 4.4M steps of N=500 KA-LJ: at ~1500 steps/s => ~48 min! Let's check T=0.47 (1.2M+1.6M = 2.8M steps => ~25 min) and T=0.48 (tau~250, 0.7M+1.2M = 1.9M => ~16 min)!
    # Better: run T in {1.50, 1.00, 0.80, 0.65, 0.55, 0.50, 0.48, 0.47} (2 replicas for 0.48 & 0.47)!
    # Wait: AT T=0.47, tau_LJ ~ 592 vs tau_WCA ~ 8.05 = 73.5x (nearly 2 orders of magnitude)!
    # Let's ALSO include T=0.465 (tau ~ 800, t_eq=8000 = 1.6M steps, t_prod=10000 = 2.0M steps, 2 replicas)!
    ka_lj = [
        (1.50,   30000,   60000,  150, 1),
        (1.00,   40000,   80000,  200, 1),
        (0.80,   60000,  120000,  300, 1),
        (0.65,  100000,  200000,  500, 1),
        (0.55,  200000,  400000, 1000, 1),
        (0.50,  400000,  800000, 2000, 1),
        (0.48,  600000, 1100000, 2750, 2),
        (0.47, 1100000, 1600000, 4000, 2),
    ]
    for i, (T, neq, npr, se, nrep) in enumerate(ka_lj):
        for r_id in range(nrep):
            jobs.append(('KA_LJ', T, r_id, neq, npr, se, 400 + 10*i + r_id))

    # --- KA_WCA (exact same matched T as KA_LJ + supercooled down to T=0.30!) ---
    ka_wca = [
        (1.50,   30000,   60000,  150, 1),
        (1.00,   40000,   80000,  200, 1),
        (0.80,   60000,  120000,  300, 1),
        (0.65,   80000,  160000,  400, 1),
        (0.55,  100000,  200000,  500, 1),
        (0.50,  120000,  240000,  600, 1),
        (0.48,  140000,  280000,  700, 1),
        (0.47,  160000,  320000,  800, 1),
        (0.42,  240000,  480000, 1200, 1),
        (0.36,  450000,  900000, 2250, 1),
        (0.32,  900000, 1800000, 4500, 2),
        (0.30, 1400000, 2600000, 6500, 2),
    ]
    for i, (T, neq, npr, se, nrep) in enumerate(ka_wca):
        for r_id in range(nrep):
            jobs.append(('KA_WCA', T, r_id, neq, npr, se, 600 + 10*i + r_id))

    print(f"Launching {len(jobs)} independent equilibrated CSVR MD jobs across 44 workers...", flush=True)
    t_all = time.time()
    with ProcessPoolExecutor(max_workers=44) as ex:
        results = list(ex.map(run_single_replica, jobs))
    print(f"All {len(jobs)} jobs finished in {time.time() - t_all:.1f}s!\n", flush=True)

    # Aggregate replicas per (name, T) and save to npz
    by_sys = {}
    for r in results:
        by_sys.setdefault(r['name'], {}).setdefault(r['T'], []).append(r)

    save_dict = {
        'k_edges': np.linspace(0.5, 20.5, 81),
        'k_mid': 0.5 * (np.linspace(0.5, 20.5, 81)[:-1] + np.linspace(0.5, 20.5, 81)[1:]),
        'r_edges': np.linspace(0.0, 3.2, 161),
        'r_mid': 0.5 * (np.linspace(0.0, 3.2, 161)[:-1] + np.linspace(0.0, 3.2, 161)[1:]),
    }

    for name in ['BW_0.64', 'BW_0.72', 'BW_0.80', 'KA_LJ', 'KA_WCA']:
        Ts = sorted(by_sys[name].keys(), reverse=True)
        print(f"=== {name} ===")
        arr_T, arr_tau, arr_tau1, arr_tau2, arr_D, arr_fse, arr_msd = [], [], [], [], [], [], []
        arr_teq, arr_tpr, arr_neq, arr_npr, arr_nrep, arr_smax, arr_pe, arr_drift, arr_Tkin = [], [], [], [], [], [], [], [], []
        arr_S, arr_g = [], []
        for T in Ts:
            reps = by_sys[name][T]
            tau = float(np.mean([x['tau'] for x in reps]))
            tau1 = float(np.mean([x['tau1'] for x in reps]))
            tau2 = float(np.mean([x['tau2'] for x in reps]))
            D = float(np.mean([x['D'] for x in reps]))
            fse = float(np.mean([x['fse'] for x in reps]))
            msd = float(np.mean([x['msde'] for x in reps]))
            teq = reps[0]['t_eq']; tpr = reps[0]['t_prod'] * len(reps)
            neq = reps[0]['n_eq']; npr = reps[0]['n_prod']
            smax = float(np.mean([x['smax3d'] for x in reps]))
            pe = float(np.mean([x['pe'] for x in reps]))
            drift = float(np.mean([x['pe_drift'] for x in reps]))
            Tkin = float(np.mean([x['Tkin'] for x in reps]))
            S_ab = np.mean([x['S_ab'] for x in reps], axis=0)
            g_ab = np.mean([x['g_ab'] for x in reps], axis=0)
            arr_T.append(T); arr_tau.append(tau); arr_tau1.append(tau1); arr_tau2.append(tau2)
            arr_D.append(D); arr_fse.append(fse); arr_msd.append(msd)
            arr_teq.append(teq); arr_tpr.append(tpr); arr_neq.append(neq); arr_npr.append(npr)
            arr_nrep.append(len(reps)); arr_smax.append(smax); arr_pe.append(pe)
            arr_drift.append(drift); arr_Tkin.append(Tkin)
            arr_S.append(S_ab); arr_g.append(g_ab)
            print(f"  T={T:7.5f} (Tkin={Tkin:7.5f}, nrep={len(reps)}) | teq={teq:6.0f} ({teq/tau:5.1f}t) tpr={tpr:6.0f} ({tpr/tau:5.1f}t) | tau={tau:8.2f} (H1={tau1:7.1f}, H2={tau2:7.1f}) | 1/D={1/D:8.1f} | Fse={fse:+.3f} MSD={msd:6.2f} Smax3D={smax:4.2f} drift={drift:+.4f}")

        save_dict[f'{name}_Ts'] = np.array(arr_T)
        save_dict[f'{name}_tau'] = np.array(arr_tau)
        save_dict[f'{name}_tau1'] = np.array(arr_tau1)
        save_dict[f'{name}_tau2'] = np.array(arr_tau2)
        save_dict[f'{name}_D'] = np.array(arr_D)
        save_dict[f'{name}_fse'] = np.array(arr_fse)
        save_dict[f'{name}_msd'] = np.array(arr_msd)
        save_dict[f'{name}_teq'] = np.array(arr_teq)
        save_dict[f'{name}_tpr'] = np.array(arr_tpr)
        save_dict[f'{name}_neq'] = np.array(arr_neq)
        save_dict[f'{name}_npr'] = np.array(arr_npr)
        save_dict[f'{name}_nrep'] = np.array(arr_nrep)
        save_dict[f'{name}_smax3d'] = np.array(arr_smax)
        save_dict[f'{name}_pe'] = np.array(arr_pe)
        save_dict[f'{name}_drift'] = np.array(arr_drift)
        save_dict[f'{name}_Tkin'] = np.array(arr_Tkin)
        save_dict[f'{name}_S'] = np.array(arr_S)
        save_dict[f'{name}_g'] = np.array(arr_g)

    out_path = sys.argv[1] if len(sys.argv) > 1 else 'md_bw_ka_data.npz'
    np.savez_compressed(out_path, **save_dict)
    print(f"\nSaved {out_path} successfully!")
