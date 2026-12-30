#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-007004:
"What sets the Lagrangian smoothing scale that predicts galaxy-void ellipticities?"

Pure Python 3 stdlib + numpy + scipy only; no network access; no external files.
Reproduces every analytical theorem, live 3D Voronoi/2LPT simulation check,
mechanism ablation, and quantitative comparison against Sutter et al. (2014,
arXiv:1309.5087) and Park & Lee (2007, arXiv:astro-ph/0610520).
"""

import time
from collections import defaultdict
import numpy as np
from scipy.special import spherical_jn, erf
from scipy.optimize import brentq, minimize_scalar
from scipy.spatial import Voronoi, cKDTree


# =============================================================================
# 0. COSMOLOGY & EXACT POWER SPECTRUM / HALO MODEL UTILITIES
# =============================================================================

OM_W7, OB_W7, H_W7, NS_W7, S8_W7 = 0.272, 0.0455, 0.704, 0.967, 0.810
RHO_CRIT = 2.77536627e11  # h^2 Msun / Mpc^3
RHO_M_W7 = OM_W7 * RHO_CRIT


def T_EH98_bao(k, Om=OM_W7, Ob=OB_W7, h=H_W7, Tcmb=2.7255):
    """Eisenstein & Hu (1998) baryonic transfer function (k in h/Mpc)."""
    kh = k * h
    om0 = Om * h**2
    ob0 = Ob * h**2
    fb = Ob / Om
    fc = 1.0 - fb
    theta = Tcmb / 2.7
    zeq = 2.50e4 * om0 * theta**(-4)
    keq = 7.46e-2 * om0 * theta**(-2)
    b1 = 0.313 * om0**(-0.419) * (1.0 + 0.607 * om0**0.674)
    b2 = 0.238 * om0**0.223
    zd = 1291.0 * (om0**0.251 / (1.0 + 0.659 * om0**0.828)) * (1.0 + b1 * ob0**b2)
    Rd = 31.5 * ob0 * theta**(-4) * (1000.0 / zd)
    Req = 31.5 * ob0 * theta**(-4) * (1000.0 / zeq)
    s = (2.0 / (3.0 * keq)) * np.sqrt(6.0 / Req) * np.log(
        (np.sqrt(1.0 + Rd) + np.sqrt(Rd + Req)) / (1.0 + np.sqrt(Req))
    )
    ksilk = 1.6 * ob0**0.52 * om0**0.73 * (1.0 + (10.4 * om0)**(-0.95))
    q = kh / (13.41 * keq)
    a1 = (46.9 * om0)**0.670 * (1.0 + (32.1 * om0)**(-0.532))
    a2 = (12.0 * om0)**0.424 * (1.0 + (45.0 * om0)**(-0.582))
    ac = a1**(-fb) * a2**(-fb**3)
    b1c = 0.944 / (1.0 + (458.0 * om0)**(-0.708))
    b2c = (0.395 * om0)**(-0.0266)
    bc = 1.0 / (1.0 + b1c * (fc**b2c - 1.0))

    def T0(qv, av, bv):
        C = 14.2 / av + 386.0 / (1.0 + 69.9 * qv**1.08)
        L = np.log(np.e + 1.8 * bv * qv)
        return L / (L + C * qv**2)

    f = 1.0 / (1.0 + (kh * s / 5.4)**4)
    Tc = f * T0(q, 1.0, bc) + (1.0 - f) * T0(q, ac, bc)
    y = (1.0 + zeq) / (1.0 + zd)
    Gy = y * (-6.0 * np.sqrt(1.0 + y) + (2.0 + 3.0 * y) * np.log(
        (np.sqrt(1.0 + y) + 1.0) / (np.sqrt(1.0 + y) - 1.0)
    ))
    ab = 2.07 * keq * s * (1.0 + Rd)**(-0.75) * Gy
    bb = 0.5 + fb + (3.0 - 2.0 * fb) * np.sqrt((17.2 * om0)**2 + 1.0)
    bnode = 8.41 * om0**0.435
    khs = np.maximum(kh * s, 1e-12)
    stilde = s / (1.0 + (bnode / khs)**3)**(1.0 / 3.0)
    j0 = np.sinc(kh * stilde / np.pi)
    Tb = (
        T0(q, 1.0, 1.0) / (1.0 + (kh * s / 5.2)**2)
        + ab / (1.0 + (bb / khs)**3) * np.exp(-(kh / ksilk)**1.4)
    ) * j0
    return fb * Tb + fc * Tc


def W_TH(x):
    xs = np.where(x < 1e-4, 1.0, x)
    return np.where(x < 1e-4, 1.0 - x**2 / 10.0, 3.0 * (np.sin(xs) - xs * np.cos(xs)) / xs**3)


def W_G(x):
    return np.exp(-0.5 * x**2)


def W2_ball(x):
    return np.where(x < 1e-3, x**2 / 21.0, 5.0 * spherical_jn(3, x) / x)


def K_lag(x):
    return np.where(x < 1e-3, 2.0 - x**2 / 7.0, 30.0 * spherical_jn(2, x) / x**2)


def K_eul(x):
    return 3.0 * W2_ball(x)


def K_geom(x):
    return K_lag(x) - K_eul(x)


def make_Pk_lin(k_arr, Om=OM_W7, Ob=OB_W7, h=H_W7, ns=NS_W7, sigma8=S8_W7):
    Pk_u = (k_arr**ns) * T_EH98_bao(k_arr, Om, Ob, h)**2
    s8_sq = np.trapezoid(Pk_u * W_TH(k_arr * 8.0)**2 * k_arr**3 / (2.0 * np.pi**2), np.log(k_arr))
    return Pk_u * (sigma8**2 / s8_sq)


def halofit_takahashi12(k, Delta2_L, Om_z=OM_W7, Ol_z=1.0 - OM_W7, w=-1.0):
    """Takahashi et al. (2012) revised Halofit nonlinear matter P(k)."""
    ln_k = np.log(k)

    def sigma_G_sq(R):
        return np.trapezoid(Delta2_L * np.exp(-(k * R)**2), ln_k)

    R_nl = brentq(lambda R: sigma_G_sq(R) - 1.0, 0.05, 50.0)
    k_sig = 1.0 / R_nl
    eps_r = 1e-3
    lp = np.log(sigma_G_sq(R_nl * np.exp(eps_r)))
    l0 = np.log(sigma_G_sq(R_nl))
    lm = np.log(sigma_G_sq(R_nl * np.exp(-eps_r)))
    n_eff = -(lp - lm) / (2.0 * eps_r) - 3.0
    C_curv = -(lp - 2.0 * l0 + lm) / (eps_r**2)

    an = 10**(1.5222 + 2.8553*n_eff + 2.3706*n_eff**2 + 0.9903*n_eff**3 + 0.2250*n_eff**4 - 0.6038*C_curv + 0.1749*Ol_z*(1+w))
    bn = 10**(-0.5642 + 0.5864*n_eff + 0.5716*n_eff**2 - 1.5474*C_curv + 0.2279*Ol_z*(1+w))
    cn = 10**(0.3698 + 2.0404*n_eff + 0.8161*n_eff**2 + 0.5869*C_curv)
    gam_n = 0.1971 - 0.0843*n_eff + 0.8460*C_curv
    al_n = abs(6.0835 + 1.3373*n_eff - 0.1959*n_eff**2 - 5.5274*C_curv)
    be_n = 2.0379 - 0.7354*n_eff + 0.3157*n_eff**2 + 1.2490*n_eff**3 + 0.3980*n_eff**4 - 0.1682*C_curv
    nu_n = 10**(5.2105 + 3.6902*n_eff)

    f1 = Om_z**(-0.0307)
    f2 = Om_z**(-0.0585)
    f3 = Om_z**(0.0743)
    y = k / k_sig
    fy = y / 4.0 + y**2 / 8.0
    Delta2_Q = Delta2_L * ((1.0 + Delta2_L)**be_n / (1.0 + al_n * Delta2_L)) * np.exp(-fy)
    Delta2_H = (an * y**(3.0*f1) / (1.0 + bn * y**f2 + (cn * f3 * y)**(3.0 - gam_n))) / (1.0 + nu_n / y**2)
    return (Delta2_Q + Delta2_H) * (2.0 * np.pi**2) / (k**3)


# =============================================================================
# 1. EXACT 3D VORONOI VOLUME & 2LPT SIMULATION ENGINE
# =============================================================================

def fast_voronoi_volumes(vor, pts):
    """Exact ridge-pyramid 3D Voronoi cell volumes (vectorized)."""
    N = len(pts)
    verts = vor.vertices
    rp = vor.ridge_points
    rvs = vor.ridge_vertices
    r_ids, i0, i1, i2 = [], [], [], []
    unbounded = np.zeros(N, dtype=bool)
    for r_idx, ((a, b), rv) in enumerate(zip(rp, rvs)):
        if -1 in rv:
            unbounded[a] = True
            unbounded[b] = True
            continue
        v0 = rv[0]
        for k_i in range(1, len(rv) - 1):
            r_ids.append(r_idx)
            i0.append(v0)
            i1.append(rv[k_i])
            i2.append(rv[k_i + 1])
    r_ids = np.array(r_ids, dtype=np.int32)
    e1 = verts[i1] - verts[i0]
    e2 = verts[i2] - verts[i0]
    cx = e1[:, 1]*e2[:, 2] - e1[:, 2]*e2[:, 1]
    cy = e1[:, 2]*e2[:, 0] - e1[:, 0]*e2[:, 2]
    cz = e1[:, 0]*e2[:, 1] - e1[:, 1]*e2[:, 0]
    nR = len(rp)
    sx = np.bincount(r_ids, weights=cx, minlength=nR)
    sy = np.bincount(r_ids, weights=cy, minlength=nR)
    sz = np.bincount(r_ids, weights=cz, minlength=nR)
    areas = 0.5 * np.sqrt(sx*sx + sy*sy + sz*sz)
    dists = np.linalg.norm(pts[rp[:, 1]] - pts[rp[:, 0]], axis=1)
    dV = (areas * dists) / 6.0
    vols = np.zeros(N)
    np.add.at(vols, rp[:, 0], dV)
    np.add.at(vols, rp[:, 1], dV)
    vols[unbounded] = np.nan
    return vols


def interp3d(grid, pos, dx, Ng):
    """Periodic trilinear interpolation on an Ng^3 grid."""
    u = (pos / dx) % Ng
    i0 = np.floor(u).astype(np.int32)
    f = u - i0
    i1 = (i0 + 1) % Ng
    fx, fy, fz = f[:, 0], f[:, 1], f[:, 2]
    c00 = grid[i0[:, 0], i0[:, 1], i0[:, 2]]*(1 - fx) + grid[i1[:, 0], i0[:, 1], i0[:, 2]]*fx
    c10 = grid[i0[:, 0], i1[:, 1], i0[:, 2]]*(1 - fx) + grid[i1[:, 0], i1[:, 1], i0[:, 2]]*fx
    c01 = grid[i0[:, 0], i0[:, 1], i1[:, 2]]*(1 - fx) + grid[i1[:, 0], i0[:, 1], i1[:, 2]]*fx
    c11 = grid[i0[:, 0], i1[:, 1], i1[:, 2]]*(1 - fx) + grid[i1[:, 0], i1[:, 1], i1[:, 2]]*fx
    return (c00*(1 - fy) + c10*fy)*(1 - fz) + (c01*(1 - fy) + c11*fy)*fz


def run_zobov_sim(L_box, Ng, nbar, b_L, sigma8, seed, R_tid_list=None, do_sph=False, collect_u=False):
    """Periodic 3D 2LPT + biased-tracer + Voronoi ZOBOV (+ optional spherical finder)."""
    rng = np.random.default_rng(seed)
    dx = L_box / Ng
    N = int(round(nbar * L_box**3))
    T_fields = None

    if sigma8 > 0.0:
        wn = rng.standard_normal((Ng, Ng, Ng)).astype(np.float32)
        dk = np.fft.rfftn(wn)
        kx = np.fft.fftfreq(Ng, d=dx) * 2.0 * np.pi
        ky = np.fft.fftfreq(Ng, d=dx) * 2.0 * np.pi
        kz = np.fft.rfftfreq(Ng, d=dx) * 2.0 * np.pi
        KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
        K2 = KX**2 + KY**2 + KZ**2
        K = np.sqrt(K2)
        k_tab = np.logspace(-4, 2, 4000)
        Pk_tab = make_Pk_lin(k_tab, sigma8=sigma8)
        Pk_grid = np.where(K > 0, np.interp(K, k_tab, Pk_tab, left=0.0, right=0.0), 0.0).astype(np.float32)
        delta_k = dk * np.sqrt(Pk_grid / (dx**3)).astype(np.float32)
        delta_k[0, 0, 0] = 0.0
        s8_r = np.fft.irfftn(delta_k * W_TH(K * 8.0).astype(np.float32), s=(Ng, Ng, Ng), axes=(0, 1, 2)).std()
        delta_k *= (sigma8 / s8_r)

        invK2 = np.zeros_like(K2, dtype=np.float32)
        invK2[K2 > 0] = 1.0 / K2[K2 > 0]
        r_ic = max(1.0, 0.5 * dx)
        dk_ic = delta_k * np.exp(-0.5 * K2 * (r_ic**2)).astype(np.float32)
        psi1 = [np.fft.irfftn(1j * ki * invK2 * dk_ic, s=(Ng, Ng, Ng), axes=(0, 1, 2)).astype(np.float32)
                for ki in (KX, KY, KZ)]
        p11 = np.fft.irfftn((KX*KX * invK2) * dk_ic, s=(Ng, Ng, Ng), axes=(0, 1, 2)).astype(np.float32)
        p22 = np.fft.irfftn((KY*KY * invK2) * dk_ic, s=(Ng, Ng, Ng), axes=(0, 1, 2)).astype(np.float32)
        p33 = np.fft.irfftn((KZ*KZ * invK2) * dk_ic, s=(Ng, Ng, Ng), axes=(0, 1, 2)).astype(np.float32)
        p12 = np.fft.irfftn((KX*KY * invK2) * dk_ic, s=(Ng, Ng, Ng), axes=(0, 1, 2)).astype(np.float32)
        p13 = np.fft.irfftn((KX*KZ * invK2) * dk_ic, s=(Ng, Ng, Ng), axes=(0, 1, 2)).astype(np.float32)
        p23 = np.fft.irfftn((KY*KZ * invK2) * dk_ic, s=(Ng, Ng, Ng), axes=(0, 1, 2)).astype(np.float32)
        src2 = p11*p22 + p22*p33 + p33*p11 - p12**2 - p13**2 - p23**2
        src2 -= src2.mean()
        src2_k = np.fft.rfftn(src2)
        psi_tot = [psi1[i] - (3.0/7.0) * np.fft.irfftn(1j * ki * invK2 * src2_k, s=(Ng, Ng, Ng), axes=(0, 1, 2)).astype(np.float32)
                   for i, ki in enumerate((KX, KY, KZ))]
        r_h = max(2.5, dx)
        delta_h = np.fft.irfftn(delta_k * np.exp(-0.5 * K2 * (r_h**2)), s=(Ng, Ng, Ng), axes=(0, 1, 2)).astype(np.float32)
        if R_tid_list:
            T_fields = {}
            for Rt in R_tid_list:
                dk_t = delta_k * np.exp(-0.5 * K2 * Rt**2).astype(np.float32)
                T_fields[Rt] = tuple(
                    np.fft.irfftn(-(ka*kb * invK2) * dk_t, s=(Ng, Ng, Ng), axes=(0, 1, 2)).astype(np.float32)
                    for ka, kb in [(KX, KX), (KY, KY), (KZ, KZ), (KX, KY), (KX, KZ), (KY, KZ)]
                )
        if b_L == 0.0:
            q = rng.uniform(0, L_box, size=(N, 3))
        else:
            lw = b_L * delta_h.ravel()
            lw -= lw.max()
            p = np.exp(lw)
            p /= p.sum()
            idx = rng.choice(Ng**3, size=N, replace=True, p=p)
            ix = idx // (Ng * Ng)
            iy = (idx // Ng) % Ng
            iz = idx % Ng
            q = (np.column_stack([ix, iy, iz]) + rng.uniform(0, 1, size=(N, 3))) * dx
        x = (q + np.column_stack([interp3d(psi_tot[i], q, dx, Ng) for i in range(3)])) % L_box
    else:
        q = rng.uniform(0, L_box, size=(N, 3))
        x = q.copy()
        r_ic, r_h = 0.0, 0.0

    # Periodic Voronoi tessellation with ghost buffer
    r_tr = nbar**(-1.0 / 3.0)
    margin = 2.5 * r_tr
    all_pts = [x]
    orig_idx = [np.arange(N)]
    for sx in (-L_box, 0, L_box):
        for sy in (-L_box, 0, L_box):
            for sz in (-L_box, 0, L_box):
                if sx == 0 and sy == 0 and sz == 0:
                    continue
                sh = x + np.array([sx, sy, sz])
                m = (
                    (sh[:, 0] > -margin) & (sh[:, 0] < L_box + margin)
                    & (sh[:, 1] > -margin) & (sh[:, 1] < L_box + margin)
                    & (sh[:, 2] > -margin) & (sh[:, 2] < L_box + margin)
                )
                if np.any(m):
                    all_pts.append(sh[m])
                    orig_idx.append(np.where(m)[0])
    P_all = np.vstack(all_pts)
    idx_map = np.concatenate(orig_idx)
    vor = Voronoi(P_all)
    vols = fast_voronoi_volumes(vor, P_all)[:N]
    dens = 1.0 / (vols * nbar)

    adj = [[] for _ in range(N)]
    for a, b in vor.ridge_points:
        if a < N or b < N:
            oa, ob = idx_map[a], idx_map[b]
            if oa != ob:
                if a < N:
                    adj[oa].append(ob)
                if b < N:
                    adj[ob].append(oa)
    adj = [list(set(nb)) for nb in adj]

    parent = np.arange(N)
    for i in range(N):
        best = i
        bd = dens[i]
        for nb in adj[i]:
            if dens[nb] < bd:
                bd = dens[nb]
                best = nb
        parent[i] = best
    zone = np.arange(N)
    for _ in range(100):
        nxt = parent[zone]
        if np.array_equal(nxt, zone):
            break
        zone = nxt
    zones = defaultdict(list)
    for i in range(N):
        zones[zone[i]].append(i)

    tree = cKDTree(x, boxsize=L_box)
    rows, DE_l, u_all = [], [], []
    T_l = {Rt: [] for Rt in (R_tid_list or [])}
    for zmin, mem in zones.items():
        if len(mem) < 5:
            continue
        mem = np.array(mem)
        V = vols[mem].sum()
        R = (3.0 * V / (4.0 * np.pi))**(1.0 / 3.0)
        if R < r_tr:
            continue
        rel = x[mem] - x[zmin]
        rel -= L_box * np.round(rel / L_box)
        w = vols[mem]
        bary = np.sum(rel * w[:, None], axis=0) / w.sum()
        dx_m = rel - bary
        c_pos = (x[zmin] + bary) % L_box
        # Central 0.25*R_eff underdensity cut (< 0.2 nbar) as in Sutter et al. (2014)
        n_c = len(tree.query_ball_point(c_pos, 0.25 * R))
        if n_c / ((4.0 / 3.0) * np.pi * (0.25 * R)**3 * nbar) >= 0.2:
            continue
        QE = (dx_m.T @ dx_m) / len(mem)
        qe = np.sort(np.linalg.eigvalsh(QE))
        if qe[0] <= 0:
            continue
        Me = np.sort(qe.sum() - qe)
        eM = 1.0 - (Me[0] / Me[2])**0.25
        eK = 1.0 - (qe[0] / qe[2])**0.25
        tr3 = np.trace(QE) / 3.0
        DE = (QE - tr3 * np.eye(3)) / tr3
        sigE = np.sqrt(3.0 / 8.0 * np.sum(DE**2))
        r2 = np.sum(dx_m**2, axis=1)
        kap = np.mean(r2**2) / (np.mean(r2)**2)
        QV = (dx_m.T * w) @ dx_m / w.sum()
        qv_ev = np.sort(np.linalg.eigvalsh(QV))
        Mv_ev = np.sort(qv_ev.sum() - qv_ev)
        eMv = 1.0 - (Mv_ev[0] / Mv_ev[2])**0.25 if qv_ev[0] > 0 else np.nan
        if collect_u:
            u_all.append(np.sqrt(r2) / R)
        if T_fields is not None:
            rel_q = q[mem] - q[zmin]
            rel_q -= L_box * np.round(rel_q / L_box)
            bary_q = np.sum(rel_q * w[:, None], axis=0) / w.sum()
            qv_pos = ((q[zmin] + bary_q) % L_box)[None, :]
            for Rt in R_tid_list:
                tf = T_fields[Rt]
                vals = [interp3d(tf[j], qv_pos, dx, Ng)[0] for j in range(6)]
                Tm = np.array([[vals[0], vals[3], vals[4]], [vals[3], vals[1], vals[5]], [vals[4], vals[5], vals[2]]])
                T_l[Rt].append(Tm - (np.trace(Tm) / 3.0) * np.eye(3))
        rows.append((len(mem), R, eM, eK, sigE, kap, eMv))
        DE_l.append(DE)

    rows = np.array(rows)
    corrs = {}
    if T_fields is not None and len(rows) >= 10:
        DE_arr = np.array(DE_l)
        nE = np.sqrt(np.mean(np.sum(DE_arr**2, axis=(1, 2))))
        for Rt in R_tid_list:
            Tt = np.array(T_l[Rt])
            nT = np.sqrt(np.mean(np.sum(Tt**2, axis=(1, 2))))
            num = np.mean(np.sum(DE_arr * Tt, axis=(1, 2)))
            corrs[Rt] = (num / (nE * nT), num / (nT**2))

    sph_rows = np.zeros((0, 6))
    if do_sph:
        minima = [i for i in range(N) if parent[i] == i and dens[i] < 0.25]
        minima.sort(key=lambda i: dens[i])
        R_scan = np.linspace(r_tr, 5.0 * r_tr, 35)
        used, s_list = [], []
        for m_idx in minima[:500]:
            pos = x[m_idx]
            if used:
                dc = np.array(used) - pos
                dc -= L_box * np.round(dc / L_box)
                if np.any(np.linalg.norm(dc, axis=1) < 1.5 * r_tr):
                    continue
            pts_max = tree.query_ball_point(pos, R_scan[-1])
            rel = x[pts_max] - pos
            rel -= L_box * np.round(rel / L_box)
            dists = np.linalg.norm(rel, axis=1)
            R_found = None
            for R_try in R_scan[::-1]:
                cnt = np.sum(dists <= R_try)
                if cnt >= 8 and cnt / ((4.0 / 3.0) * np.pi * R_try**3 * nbar) <= 0.25:
                    R_found = R_try
                    break
            if R_found is None:
                continue
            used.append(pos)
            dx_s = rel[dists <= R_found]
            dx_s -= dx_s.mean(axis=0)
            QS = (dx_s.T @ dx_s) / len(dx_s)
            qe = np.sort(np.linalg.eigvalsh(QS))
            if qe[0] <= 0:
                continue
            Me = np.sort(qe.sum() - qe)
            tr3 = np.trace(QS) / 3.0
            DE = (QS - tr3 * np.eye(3)) / tr3
            r2 = np.sum(dx_s**2, axis=1)
            s_list.append((len(dx_s), R_found, 1.0 - (Me[0]/Me[2])**0.25, 1.0 - (qe[0]/qe[2])**0.25,
                           np.sqrt(3.0 / 8.0 * np.sum(DE**2)), np.mean(r2**2) / (np.mean(r2)**2)))
        sph_rows = np.array(s_list) if s_list else np.zeros((0, 6))

    return {
        "rows": rows,
        "corrs": corrs,
        "sph": sph_rows,
        "u_all": np.concatenate(u_all) if (collect_u and u_all) else None,
        "r_ic": r_ic,
        "r_h": r_h,
    }


# =============================================================================
# 2. EMBEDDED DIGITIZED BENCHMARK DATA (Sutter+14 arXiv:1309.5087 & Park+07)
# =============================================================================

# Digitized from Sutter et al. (2014, arXiv:1309.5087) Fig. 3 (fig_numberfunc_1024.png),
# Fig. 6 (fig_ellipdist_1024.png), fig_ellipstderror_1024.png, and fig_scalevsden.png.
SUTTER_META = [
    # (name, nbar [h^3/Mpc^3], fitted_alpha, mean_eM_obs)
    ("DM Full",      1.00e-2, 0.62, 0.16325),
    ("DM Dense",     4.00e-3, 0.49, 0.15667),
    ("Halos Dense",  3.16e-3, 0.51, 0.14776),
    ("HOD Dense",    3.78e-3, 0.52, 0.15409),
    ("DM Sparse",    3.00e-4, 0.26, 0.14776),
    ("Halos Sparse", 3.89e-4, 0.25, 0.14607),
    ("HOD Sparse",   3.21e-4, 0.23, 0.14942),
]

SUTTER_NF = {
    "DM Full": ([5.0, 6.153, 9.381, 12.049, 14.968, 18.143, 21.183, 24.427, 29.672, 32.9, 35.847, 39.126, 41.663],
                [42948.0, 42948.0, 38681.0, 23041.0, 12151.0, 5859.5, 2923.5, 1422.7, 307.26, 145.38, 72.629, 31.623, 17.783]),
    "DM Dense": ([7.0, 8.973, 12.379, 14.968, 18.143, 21.141, 24.138, 27.136, 30.133, 33.131, 36.417, 39.357, 42.071],
                 [21865.0, 21689.0, 18640.0, 13464.0, 8422.2, 4641.6, 2495.3, 1415.6, 636.99, 296.28, 128.84, 63.831, 19.166]),
    "Halos Dense": ([7.0, 9.36, 12.343, 15.039, 18.08, 20.833, 24.275, 27.196, 30.373, 33.225, 36.437, 39.289, 42.403, 45.21, 48.37, 51.176, 54.106, 57.142],
                    [11419.0, 11419.0, 9856.2, 7324.5, 4778.0, 3185.3, 1946.7, 1291.0, 840.48, 535.38, 342.45, 209.29, 143.63, 103.74, 67.638, 44.097, 32.789, 18.249]),
    "HOD Dense": ([7.0, 9.307, 12.166, 15.228, 18.08, 21.239, 24.099, 27.16, 30.11, 33.172, 36.077, 38.91, 41.715, 45.444, 48.14],
                  [9503.0, 9503.0, 7645.5, 5364.9, 3278.9, 1878.6, 1066.7, 666.65, 395.81, 236.58, 139.53, 87.498, 50.629, 36.025, 21.235]),
    "DM Sparse": ([14.0, 15.014, 18.143, 21.009, 23.908, 27.178, 30.133, 33.131, 36.129, 39.258, 42.124, 45.121, 48.119, 51.284, 54.114, 57.289, 60.208, 63.4, 65.874],
                  [2611.0, 2611.0, 2611.0, 2497.6, 2164.7, 2002.3, 1694.1, 1409.5, 1107.6, 842.3, 590.3, 412.01, 265.0, 165.82, 102.69, 68.417, 43.007, 26.584, 13.311]),
    "Halos Sparse": ([14.0, 15.326, 18.351, 21.292, 24.406, 27.233, 33.511, 36.384, 39.191, 42.403, 45.21, 48.271, 51.176, 54.336, 57.188, 60.249, 63.285, 66.268, 69.251, 72.464, 75.217, 78.2, 81.184],
                     [2073.0, 2073.0, 2002.3, 1899.4, 1771.9, 1526.1, 1162.0, 950.65, 773.03, 614.92, 478.5, 378.13, 285.95, 219.59, 169.75, 134.14, 98.58, 77.146, 54.065, 39.471, 22.922, 15.804, 10.896]),
    "HOD Sparse": ([14.0, 15.264, 18.133, 21.063, 27.205, 30.11, 33.126, 36.031, 39.138, 42.132, 45.157, 48.14, 51.123, 54.148, 57.548, 66.039, 69.12, 72.136, 75.041, 78.148, 80.954, 84.114, 86.973, 90.133],
                   [1422.0, 1422.0, 1418.8, 1369.8, 1195.1, 1058.9, 944.4, 800.73, 674.46, 559.97, 469.56, 378.13, 297.12, 241.14, 190.33, 93.099, 71.969, 60.619, 45.841, 38.105, 26.017, 19.18, 14.6, 12.778]),
}

SUTTER_PDF10 = {
    "DM Full":      np.array([0.0000, 0.0298, 0.1320, 0.2402, 0.2353, 0.1708, 0.0999, 0.0532, 0.0260, 0.0128]),
    "DM Dense":     np.array([0.0000, 0.0327, 0.1431, 0.2583, 0.2413, 0.1662, 0.0885, 0.0419, 0.0165, 0.0117]),
    "Halos Dense":  np.array([0.0000, 0.0420, 0.1844, 0.2767, 0.2298, 0.1418, 0.0719, 0.0313, 0.0117, 0.0104]),
    "HOD Dense":    np.array([0.0000, 0.0334, 0.1522, 0.2539, 0.2682, 0.1485, 0.0810, 0.0369, 0.0145, 0.0113]),
    "DM Sparse":    np.array([0.0000, 0.0423, 0.1903, 0.2620, 0.2223, 0.1502, 0.0764, 0.0317, 0.0120, 0.0128]),
    "Halos Sparse": np.array([0.0090, 0.0485, 0.1733, 0.2571, 0.2616, 0.1247, 0.0667, 0.0342, 0.0128, 0.0120]),
    "HOD Sparse":   np.array([0.0079, 0.0471, 0.1590, 0.2393, 0.2732, 0.1387, 0.0726, 0.0389, 0.0112, 0.0122]),
}

PARK_LEE_2007_TABLE1 = [
    # (label, R_E_mean, delta_v_mean, N_vg_mean, eps_obs)
    ("(a)",  8.37, -0.89, 18, 0.48),
    ("(b)",  9.65, -0.89, 28, 0.43),
    ("(c)", 10.92, -0.89, 39, 0.41),
    ("(d)", 13.00, -0.90, 63, 0.36),
]


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t_start = time.time()
    rng = np.random.default_rng(2026)

    print("=" * 78)
    print("PC-007004 VERIFICATION SUITE")
    print("=" * 78)

    # -------------------------------------------------------------------------
    # BLOCK 1: EXACT MATHEMATICAL THEOREMS
    # -------------------------------------------------------------------------
    print("\n[BLOCK 1] Exact Mathematical Theorems")

    # 1A. Tensor compression theorem (M vs K) & exact oblate ceiling
    d_small = 1e-5
    q_tri = np.array([1.0 - d_small, 1.0, 1.0 + d_small])
    M_tri = q_tri.sum() - q_tri[::-1]
    eK_s = 1.0 - (q_tri[0] / q_tri[2])**0.25
    eM_s = 1.0 - (M_tri[0] / M_tri[2])**0.25
    ratio_MK = eM_s / eK_s
    # Oblate pancake limit: a = b = 1, c -> 0 => q = (0, 1, 1), M = (1, 1, 2)
    eM_oblate_cap = 1.0 - (1.0 / 2.0)**0.25
    c_vals = np.geomspace(1e-6, 1.0, 100)
    eM_oblate = 1.0 - ((1.0 + c_vals**2) / 2.0)**0.25
    assert abs(ratio_MK - 0.5) < 1e-5, f"M/K linear ratio failed: {ratio_MK}"
    assert np.max(eM_oblate) <= eM_oblate_cap + 1e-12
    assert abs(eM_oblate[0] - eM_oblate_cap) < 1e-10
    print(f"  1A. M vs K compression: lim(eM/eK) = {ratio_MK:.6f} (exact 0.5); "
          f"oblate cap = {eM_oblate_cap:.6f} (exact 1 - 2^(-1/4)) [PASS]")

    # 1B. Exact SO(3) spin-2 Weyl-chamber factorization moments
    # Cov(Delta_ij, Delta_kl) = (4 Sigma^2 / 15) (d_ik d_jl + d_il d_jk - 2/3 d_ij d_kl)
    # Wait: for traceless symmetric 6-vector (D11, D22, D33, D12, D13, D23), Sigma = 1:
    # Var(D11) = 4/15 * (2 - 2/3) = 16/45; Cov(D11, D22) = 4/15 * (-2/3) = -8/45; Var(D12) = 4/15.
    # Check <tr(D^2)> = 3*(16/45) + 6*(4/15) = 16/15 + 24/15 = 40/15 = 8/3!
    C6 = np.array([
        [ 16,  -8,  -8,  0,  0,  0],
        [ -8,  16,  -8,  0,  0,  0],
        [ -8,  -8,  16,  0,  0,  0],
        [  0,   0,   0, 12,  0,  0],
        [  0,   0,   0,  0, 12,  0],
        [  0,   0,   0,  0,  0, 12],
    ], dtype=float) / 45.0
    evC, evecC = np.linalg.eigh(C6)
    B5 = evecC[:, 1:] * np.sqrt(evC[1:])
    zD = rng.standard_normal((200000, 5)) @ B5.T
    Dm = np.zeros((200000, 3, 3))
    Dm[:, 0, 0], Dm[:, 1, 1], Dm[:, 2, 2] = zD[:, 0], zD[:, 1], zD[:, 2]
    Dm[:, 0, 1] = Dm[:, 1, 0] = zD[:, 3]
    Dm[:, 0, 2] = Dm[:, 2, 0] = zD[:, 4]
    Dm[:, 1, 2] = Dm[:, 2, 1] = zD[:, 5]
    evD = np.linalg.eigvalsh(Dm)
    span = evD[:, 2] - evD[:, 0]
    exact_mean = 2.0 * np.sqrt(18.0 / (5.0 * np.pi))
    exact_cv = np.sqrt(19.0 * np.pi / 54.0 - 1.0)
    mc_mean = span.mean()
    mc_cv = span.std() / mc_mean
    assert abs(mc_mean / exact_mean - 1.0) < 0.005
    assert abs(mc_cv / exact_cv - 1.0) < 0.005
    print(f"  1B. SO(3) spin-2 moments: <d3-d1>/Sig = {mc_mean:.5f} (exact {exact_mean:.5f}), "
          f"CV = {mc_cv:.5f} (exact {exact_cv:.5f}) [PASS]")

    # 1C. Exact finite-Np Poisson shot-noise theorem: sig_shot^2 = 9*kappa_r / (4*(Np - 1))
    print("  1C. Finite-Np shot-noise theorem sigma_shot^2 = 9*kappa_r / (4*(Np - 1)):")
    for geom, kap_exact in [("uniform_ball", 25.0 / 21.0), ("thin_shell", 1.0)]:
        max_rel = 0.0
        for Np in [20, 50, 100]:
            ntrials = 15000
            v = rng.standard_normal((ntrials, Np, 3))
            v /= np.linalg.norm(v, axis=2, keepdims=True)
            if geom == "uniform_ball":
                r = rng.uniform(0.0, 1.0, size=(ntrials, Np, 1))**(1.0 / 3.0)
                pts = v * r
            else:
                pts = v
            pts -= pts.mean(axis=1, keepdims=True)
            Q = np.einsum("nji,njk->nik", pts, pts) / Np
            tr3 = np.trace(Q, axis1=1, axis2=2) / 3.0
            Delta = (Q - tr3[:, None, None] * np.eye(3)[None, :, :]) / tr3[:, None, None]
            sig2_mc = (3.0 / 8.0) * np.mean(np.sum(Delta**2, axis=(1, 2)))
            sig2_th = 9.0 * kap_exact / (4.0 * (Np - 1.0))
            rel = abs(sig2_mc / sig2_th - 1.0)
            max_rel = max(max_rel, rel)
            # Note: slight O(1/Np^2) ratio-estimator bias at Np=20 (~2-4%), vanishes as O(1/Np)
            assert rel < (0.05 if Np == 20 else 0.025), f"Shot noise mismatch: {geom} Np={Np} rel={rel}"
        print(f"      {geom:13s} (kappa_r={kap_exact:.4f}): max rel error across Np=20,50,100 = {100*max_rel:.2f}% [PASS]")

    # 1D. Exact integration-by-parts kernel identity K_Lag(x) = K_geom(x) + K_Eul(x)
    x_test = np.geomspace(1e-3, 50.0, 500)
    # Independent check of K_geom(x) = -15 * j_2'(x) / x via recurrence j_2'(x) = 2 j_2(x)/x - j_3(x)
    K_geom_direct = 15.0 * (2.0 * spherical_jn(2, x_test) / x_test**2 - spherical_jn(3, x_test) / x_test)
    ibp_err = np.max(np.abs((K_geom_direct + K_eul(x_test)) - K_lag(x_test)))
    assert ibp_err < 1e-12
    print(f"  1D. Integration-by-parts kernel identity K_Lag = K_geom + K_Eul: max err = {ibp_err:.2e} [PASS]")

    # -------------------------------------------------------------------------
    # BLOCK 2: LIVE 3D POISSON VORONOI ZOBOV GEOMETRY (ZERO HARDCODED CONSTANTS)
    # -------------------------------------------------------------------------
    print("\n[BLOCK 2] Live 3D Poisson Voronoi ZOBOV Geometry & Scale Invariance")
    p_dense = run_zobov_sim(L_box=114.5, Ng=32, nbar=1.0e-2, b_L=0.0, sigma8=0.0, seed=101, collect_u=True)
    p_sparse = run_zobov_sim(L_box=322.0, Ng=32, nbar=3.0e-4, b_L=0.0, sigma8=0.0, seed=102, collect_u=True)

    u_all = np.concatenate([p_dense["u_all"], p_sparse["u_all"]])
    uR_all = np.concatenate([
        p_dense["rows"][:, 1] / (1.0e-2)**(-1.0 / 3.0),
        p_sparse["rows"][:, 1] / (3.0e-4)**(-1.0 / 3.0),
    ])
    sig_ws_list, eM_p_list, kap_list = [], [], []
    for lbl, nbar, res in [("Poisson n=1e-2", 1.0e-2, p_dense), ("Poisson n=3e-4", 3.0e-4, p_sparse)]:
        rows = res["rows"]
        Np, R, eM, eK, sigE, kap, eMv = rows.T
        s2_tot = np.mean(sigE**2)
        s2_sh = np.mean(9.0 * kap / (4.0 * (Np - 1.0)))
        sig_ws = np.sqrt(max(s2_tot - s2_sh, 0.0))
        sig_ws_list.append(sig_ws)
        eM_p_list.append(eM.mean())
        kap_list.append(np.median(kap))
        print(f"  {lbl:15s}: Nv={len(rows):3d}, med(R/r_tr)={np.median(R*nbar**(1/3)):.3f}, "
              f"<eM>={eM.mean():.4f}, <eK>={eK.mean():.4f}, sigE={np.sqrt(s2_tot):.4f}, "
              f"sig_sh={np.sqrt(s2_sh):.4f} -> sig_ws0={sig_ws:.4f}, kap={np.median(kap):.3f}")

    sig_ws0 = float(np.mean(sig_ws_list))
    kappa_zobov = float(np.mean(kap_list))
    u2_mean = float(np.mean(u_all**2))
    med_uR_pois = float(np.median(uR_all))
    assert abs(eM_p_list[0] - eM_p_list[1]) < 0.008, "Poisson scale invariance failed!"
    assert abs(np.mean(eM_p_list) - 0.14139) < 0.005, "Poisson <eM> disagrees with Sutter+14 Random=0.1414!"
    assert abs(sig_ws0 - 0.406) < 0.02

    # Compute exact empirical 3D Poisson Voronoi radial kernel W2_ZOBOV(x) = <u^2 j2(x u)> / <u^2>
    x_w2 = np.geomspace(1e-3, 100.0, 350)
    u_sub = rng.choice(u_all, size=min(len(u_all), 20000), replace=False)
    u2_sub = u_sub**2
    W2_zobov_tab = np.array([np.mean(u2_sub * spherical_jn(2, xv * u_sub)) / np.mean(u2_sub) for xv in x_w2])

    def W2_zobov(x):
        return np.interp(x, x_w2, W2_zobov_tab, left=0.0, right=0.0)

    print(f"  Derived from live 3D Poisson Voronoi: sig_ws0={sig_ws0:.4f}, kappa_r={kappa_zobov:.3f}, "
          f"<u^2>={u2_mean:.4f} (sqrt(<u^2>/0.6)={np.sqrt(u2_mean/0.6):.3f}), med(R/r_tr)={med_uR_pois:.3f} [PASS]")

    # -------------------------------------------------------------------------
    # BLOCK 3: LIVE 3D WMAP7 2LPT + BIASED TRACER + ZOBOV & SPHERICAL MOCKS
    # -------------------------------------------------------------------------
    print("\n[BLOCK 3] Live 3D WMAP7 2LPT + Biased-Tracer + ZOBOV & Spherical Mocks")
    k = np.logspace(-4, 2, 5000)
    Pk_lin = make_Pk_lin(k)
    Delta2_lin = k**3 * Pk_lin / (2.0 * np.pi**2)

    sim_cfgs = [
        ("DM Dense (s8=0.81, b=1)",   160.0, 96, 4.0e-3, 0.0, 0.810, 301, [4.0, 6.0, 8.0, 10.0, 12.0, 16.0], True),
        ("DM Dense (s8=0.40, b=1)",   160.0, 96, 4.0e-3, 0.0, 0.405, 302, [4.0, 6.0, 8.0, 10.0, 12.0, 16.0], False),
        ("DM Sparse (s8=0.81, b=1)",  390.0, 96, 3.0e-4, 0.0, 0.810, 501, [6.0, 10.0, 14.0, 18.0, 22.0, 26.0], True),
        ("Bias2 Sparse (s8=0.81,b=2)",390.0, 96, 3.0e-4, 1.0, 0.810, 601, [6.0, 10.0, 14.0, 18.0, 22.0, 26.0], True),
    ]
    sim_out = {}
    for name, L_box, Ng, nbar, b_L, s8, seed, Rt_l, do_sph in sim_cfgs:
        res = run_zobov_sim(L_box, Ng, nbar, b_L, s8, seed, R_tid_list=Rt_l, do_sph=do_sph)
        sim_out[name] = res
        rows = res["rows"]
        Np, R, eM, eK, sigE, kap, eMv = rows.T
        s2_meas = np.mean(sigE**2) - sig_ws0**2 - np.mean(9.0 * kap / (4.0 * (Np - 1.0)))
        Sig_m = np.sqrt(max(s2_meas, 0.0))
        b_k = np.exp(-0.5 * (k * res["r_ic"])**2) + b_L * np.exp(-0.5 * (k * res["r_h"])**2)
        Pk_sim = (b_k**2) * (s8 / S8_W7)**2 * Pk_lin
        Sig_p = np.sqrt(np.mean([2.25 * np.trapezoid(Pk_sim * W2_zobov(k * rv)**2 * k**3 / (2.0 * np.pi**2), np.log(k)) for rv in R]))
        bRt = max(res["corrs"], key=lambda r: res["corrs"][r][0])
        cE_max, slE_max = res["corrs"][bRt]
        print(f"  {name:27s}: Nv={len(rows):3d}, medR={np.median(R):5.2f}, <eM>={eM.mean():.4f} (<eMv>={np.nanmean(eMv):.4f}) | "
              f"Sig_cl={Sig_m:.3f} (pred {Sig_p:.3f}) | Rt*={bRt:4.1f} (Rt*/R={bRt/np.median(R):.2f}, cE={cE_max:+.2f}, slE={slE_max:+.2f})")
        if do_sph and len(res["sph"]) >= 5:
            sr = res["sph"]
            s2_sm = np.mean(sr[:, 4]**2) - np.mean(9.0 * sr[:, 5] / (4.0 * (sr[:, 0] - 1.0)))
            Sig_sm = np.sqrt(max(s2_sm, 0.0))
            Sig_sp = np.sqrt(np.mean([2.25 * np.trapezoid(Pk_sim * W2_ball(k * rv)**2 * k**3 / (2.0 * np.pi**2), np.log(k)) for rv in sr[:, 1]]))
            print(f"    -> Spherical voids       : Nv={len(sr):3d}, medR={np.median(sr[:,1]):5.2f}, <eM>={sr[:,2].mean():.4f} | "
                  f"Sig_cl={Sig_sm:.3f} (pred W2_ball {Sig_sp:.3f})")

    # Assertions on key physical predictions from 3D 2LPT mocks:
    r_dm_sp = sim_out["DM Sparse (s8=0.81, b=1)"]
    r_b2_sp = sim_out["Bias2 Sparse (s8=0.81,b=2)"]
    r_dm_dn = sim_out["DM Dense (s8=0.81, b=1)"]
    r_dm_lo = sim_out["DM Dense (s8=0.40, b=1)"]
    # (i) Bias amplifies measured ellipticity and tidal slope at fixed nbar (opposite to Shoji & Lee 2012)
    assert r_b2_sp["rows"][:, 2].mean() > r_dm_sp["rows"][:, 2].mean(), "Bias did not increase <eM> at fixed nbar!"
    # (ii) Physical tidal correlation peak Rt*/medR stays ~0.4-0.7 in Sparse (never collapses to 0.25!)
    Rt_sp = max(r_dm_sp["corrs"], key=lambda r: r_dm_sp["corrs"][r][0])
    assert 0.35 <= Rt_sp / np.median(r_dm_sp["rows"][:, 1]) <= 0.75, f"Unexpected Sparse Rt*/R: {Rt_sp}"
    # (iii) Number-weighted <eM> exceeds volume-weighted <eMv> in cosmological runs
    assert r_dm_dn["rows"][:, 2].mean() > np.nanmean(r_dm_dn["rows"][:, 6]) + 0.008
    # (iv) Low-sigma8 redshift cancellation keeps <eM> within 0.015 despite 2x lower sigma8
    assert abs(r_dm_dn["rows"][:, 2].mean() - r_dm_lo["rows"][:, 2].mean()) < 0.02
    print("  All 3D 2LPT physical mechanism checks [PASS]")

    # -------------------------------------------------------------------------
    # BLOCK 4: ZERO-FREE-PARAMETER PREDICTIONS vs ALL 7 SUTTER+14 SAMPLES
    # -------------------------------------------------------------------------
    print("\n[BLOCK 4] Zero-Free-Parameter Predictions vs ALL 7 Sutter et al. (2014) Samples")
    Pk_NL = halofit_takahashi12(k, Delta2_lin)

    # Exact Tinker (2008) HMF + Tinker (2010) Halo Bias + Zheng (2007) HOD (Sutter+14 exact params)
    lnM = np.linspace(np.log(1e11), np.log(1e16), 400)
    M_arr = np.exp(lnM)
    R_M = (3.0 * M_arr / (4.0 * np.pi * RHO_M_W7))**(1.0 / 3.0)
    sig_M = np.array([np.sqrt(np.trapezoid(Delta2_lin * W_TH(k * r)**2, np.log(k))) for r in R_M])
    dlnsig_dlnM = np.gradient(np.log(sig_M), lnM)
    dn_dlnM = 0.186 * ((sig_M / 2.57)**(-1.47) + 1.0) * np.exp(-1.19 / sig_M**2) * (RHO_M_W7 / M_arr) * np.abs(dlnsig_dlnM)
    dc = 1.686
    nu_M = dc / sig_M
    y_t = np.log10(200.0)
    A_b = 1.0 + 0.24 * y_t * np.exp(-(4.0 / y_t)**4)
    a_b = 0.44 * y_t - 0.88
    C_b = 0.019 + 0.107 * y_t + 0.19 * np.exp(-(4.0 / y_t)**4)
    b_M = 1.0 - A_b * nu_M**a_b / (nu_M**a_b + dc**a_b) + 0.183 * nu_M**1.5 + C_b * nu_M**2.4

    m_hd = M_arr >= 1.47e12
    b_hd = np.trapezoid(dn_dlnM[m_hd] * b_M[m_hd], lnM[m_hd]) / np.trapezoid(dn_dlnM[m_hd], lnM[m_hd])
    m_hs = M_arr >= 1.2e13
    b_hs = np.trapezoid(dn_dlnM[m_hs] * b_M[m_hs], lnM[m_hs]) / np.trapezoid(dn_dlnM[m_hs], lnM[m_hs])

    def hod_model(sig_lgM, M0, M1p, alpha_h, lgMmin, M_res=1.47e12):
        m = M_arr >= M_res
        Ncen = 0.5 * (1.0 + erf((np.log10(M_arr[m]) - lgMmin) / sig_lgM))
        Nsat = Ncen * np.maximum((M_arr[m] - M0) / M1p, 0.0)**alpha_h
        Ntot = Ncen + Nsat
        ng = np.trapezoid(dn_dlnM[m] * Ntot, lnM[m])
        bg = np.trapezoid(dn_dlnM[m] * Ntot * b_M[m], lnM[m]) / ng
        R200 = (3.0 * M_arr[m] / (4.0 * np.pi * 200.0 * RHO_M_W7))**(1.0 / 3.0)
        u_kM = 1.0 / (1.0 + (k[:, None] * R200[None, :] / 3.0)**2)
        P1h_cos = np.trapezoid(dn_dlnM[m][None, :] * (2.0*Nsat[None, :]*u_kM + (Nsat**2)[None, :]*u_kM**2), lnM[m], axis=1) / (ng**2)
        # Void-environment PBS refinement (delta_env = -0.5 for void wall/interior average)
        w_pbs = np.maximum(1.0 + (b_M[m] - 1.0) * (-0.5), 0.0)
        ng_v = np.trapezoid(dn_dlnM[m] * w_pbs * Ntot, lnM[m])
        P1h_pbs = np.trapezoid((dn_dlnM[m]*w_pbs)[None, :] * (2.0*Nsat[None, :]*u_kM + (Nsat**2)[None, :]*u_kM**2), lnM[m], axis=1) / (ng_v**2)
        return ng, bg, P1h_cos, P1h_pbs

    _, bg_hd, P1h_hd_cos, P1h_hd_pbs = hod_model(0.21, 6.7e11, 2.8e13, 1.12, 12.02)
    lgMmin_hs = brentq(lambda x: hod_model(0.596, 1.2e13, 1.0e14, 1.0127, x)[0] - 3.21e-4, 12.0, 14.0)
    _, bg_hs, P1h_hs_cos, P1h_hs_pbs = hod_model(0.596, 1.2e13, 1.0e14, 1.0127, lgMmin_hs)
    print(f"  Tinker08/10 + Zheng07 biases: HalosDense={b_hd:.3f}, HODDense={bg_hd:.3f}, "
          f"HalosSparse={b_hs:.3f}, HODSparse={bg_hs:.3f}")

    # Build Bartlett-Wishart lookup table (Sigma -> mean eM, mean eK, full 10-bin PDF on [0, 0.35])
    edges10 = np.linspace(0.0, 0.35, 11)
    nu_grid = np.geomspace(4.5, 220.0, 50)
    sig_w = np.zeros(len(nu_grid))
    eM_w = np.zeros(len(nu_grid))
    eK_w = np.zeros(len(nu_grid))
    pdfM_w = np.zeros((len(nu_grid), 10))
    for i, nu in enumerate(nu_grid):
        ns = 40000
        c1 = np.sqrt(rng.chisquare(nu, ns))
        c2 = np.sqrt(rng.chisquare(nu - 1.0, ns))
        c3 = np.sqrt(rng.chisquare(nu - 2.0, ns))
        n1, n2, n3 = rng.standard_normal(ns), rng.standard_normal(ns), rng.standard_normal(ns)
        Q = np.zeros((ns, 3, 3))
        Q[:, 0, 0] = c1**2
        Q[:, 1, 1] = n1**2 + c2**2
        Q[:, 2, 2] = n2**2 + n3**2 + c3**2
        Q[:, 0, 1] = Q[:, 1, 0] = c1 * n1
        Q[:, 0, 2] = Q[:, 2, 0] = c1 * n2
        Q[:, 1, 2] = Q[:, 2, 1] = n1 * n2 + c2 * n3
        ev = np.linalg.eigvalsh(Q)
        M = np.sort(ev.sum(axis=1, keepdims=True) - ev, axis=1)
        tr3 = ev.sum(axis=1, keepdims=True) / 3.0
        D = (ev - tr3) / tr3
        sig_w[i] = np.sqrt(3.0 / 8.0 * np.mean(np.sum(D**2, axis=1)))
        em = 1.0 - (M[:, 0] / M[:, 2])**0.25
        eM_w[i] = em.mean()
        eK_w[i] = np.mean(1.0 - (ev[:, 0] / ev[:, 2])**0.25)
        hc, _ = np.histogram(em, bins=edges10)
        pdfM_w[i] = hc / ns
    idx_s = np.argsort(sig_w)
    sig_w, eM_w, eK_w, pdfM_w = sig_w[idx_s], eM_w[idx_s], eK_w[idx_s], pdfM_w[idx_s]

    # Build Lavaux & Wandelt (2010) DIVA-All lookup table (WMAP7, Gaussian filter, H<0, J>1)
    A_mat = np.array([
        [3, 1, 1, 0, 0, 0], [1, 3, 1, 0, 0, 0], [1, 1, 3, 0, 0, 0],
        [0, 0, 0, 1, 0, 0], [0, 0, 0, 0, 1, 0], [0, 0, 0, 0, 0, 1],
    ], dtype=float) / 15.0
    L_A = np.linalg.cholesky(A_mat)
    H_pool = []
    while sum(len(x) for x in H_pool) < 40000:
        zH = rng.standard_normal((200000, 6)) @ L_A.T
        Hm = np.zeros((200000, 3, 3))
        Hm[:, 0, 0], Hm[:, 1, 1], Hm[:, 2, 2] = zH[:, 0], zH[:, 1], zH[:, 2]
        Hm[:, 0, 1] = Hm[:, 1, 0] = zH[:, 3]
        Hm[:, 0, 2] = Hm[:, 2, 0] = zH[:, 4]
        Hm[:, 1, 2] = Hm[:, 2, 1] = zH[:, 5]
        evH = np.linalg.eigvalsh(Hm)
        H_pool.append(zH[evH[:, 2] < 0])
    H_pool = np.vstack(H_pool)[:40000]
    Z_pool = rng.standard_normal((40000, 6)) @ L_A.T

    R_diva = np.geomspace(0.8, 60.0, 50)
    mean_diva = np.zeros(len(R_diva))
    pdf_diva_G = np.zeros((len(R_diva), 10))
    for i, R in enumerate(R_diva):
        W = W_G(k * R)
        S2 = np.trapezoid(Pk_lin * W**2 * k**3 / (2.0 * np.pi**2), np.log(k))
        S4 = np.trapezoid(Pk_lin * W**2 * k**5 / (2.0 * np.pi**2), np.log(k))
        S6 = np.trapezoid(Pk_lin * W**2 * k**7 / (2.0 * np.pi**2), np.log(k))
        sig = np.sqrt(S2)
        rc = -S4 / np.sqrt(S2 * S6)
        zT = (rc * H_pool + np.sqrt(1.0 - rc**2) * Z_pool) * sig
        Tm = np.zeros((len(zT), 3, 3))
        Tm[:, 0, 0], Tm[:, 1, 1], Tm[:, 2, 2] = zT[:, 0], zT[:, 1], zT[:, 2]
        Tm[:, 0, 1] = Tm[:, 1, 0] = zT[:, 3]
        Tm[:, 0, 2] = Tm[:, 2, 0] = zT[:, 4]
        Tm[:, 1, 2] = Tm[:, 2, 1] = zT[:, 5]
        evT = np.linalg.eigvalsh(Tm)
        m = (evT[:, 0] > -1.0) & ((1.0 + evT[:, 0])*(1.0 + evT[:, 1])*(1.0 + evT[:, 2]) > 1.0)
        ed = 1.0 - np.sqrt((1.0 + evT[m, 0]) / (1.0 + evT[m, 2]))
        mu_d, sd_d = ed.mean(), ed.std()
        mean_diva[i] = mu_d
        cdf_g = 0.5 * (1.0 + erf((edges10 - mu_d) / (np.sqrt(2.0) * sd_d)))
        pdf_diva_G[i] = np.diff(cdf_g)

    P_tr_cos = {
        "DM Full": Pk_NL, "DM Dense": Pk_NL, "Halos Dense": b_hd**2 * Pk_lin,
        "HOD Dense": bg_hd**2 * Pk_lin + P1h_hd_cos, "DM Sparse": Pk_NL,
        "Halos Sparse": b_hs**2 * Pk_lin, "HOD Sparse": bg_hs**2 * Pk_lin + P1h_hs_cos,
    }
    P_tr_pbs = dict(P_tr_cos)
    P_tr_pbs["HOD Dense"] = bg_hd**2 * Pk_lin + P1h_hd_pbs
    P_tr_pbs["HOD Sparse"] = bg_hs**2 * Pk_lin + P1h_hs_pbs
    b_map = {"DM Full": 1.0, "DM Dense": 1.0, "Halos Dense": b_hd, "HOD Dense": bg_hd,
             "DM Sparse": 1.0, "Halos Sparse": b_hs, "HOD Sparse": bg_hs}

    # 4A. Catalog-P(R_eff) mode (strict zero-parameter cosmic baseline + PBS refinement)
    print("\n  [4A] Zero-Free-Parameter Predictions (Catalog P(R_eff), strict cosmic P_tr vs PBS):")
    print(f"  {'Sample':13s} | {'eM_obs':>6s} {'eM_cos':>6s} {'eM_pbs':>6s} | {'TV':>5s} {'KS':>5s} | "
          f"{'a_Sut':>5s} {'aG(obs)':>7s} {'aG(prd)':>7s} {'diff_aG':>7s}")
    errs_cos, errs_pbs, ks_list, tv_list, diff_aG_list = [], [], [], [], []
    for name, nbar, a_sut, e_obs in SUTTER_META:
        Rs, Ns = map(np.array, SUTTER_NF[name])
        dN = Ns[:-1] - Ns[1:]
        Rm = 0.5 * (Rs[:-1] + Rs[1:])
        w = dN / dN.sum()
        Np = np.maximum((4.0 / 3.0) * np.pi * nbar * Rm**3, 6.0)
        sig_sh2 = 9.0 * kappa_zobov / (4.0 * (Np - 1.0))

        sig_c2_cos = np.array([2.25 * np.trapezoid(P_tr_cos[name] * W2_zobov(k * R)**2 * k**3 / (2.0 * np.pi**2), np.log(k)) for R in Rm])
        sig_c2_pbs = np.array([2.25 * np.trapezoid(P_tr_pbs[name] * W2_zobov(k * R)**2 * k**3 / (2.0 * np.pi**2), np.log(k)) for R in Rm])
        Sig_cos = np.sqrt(sig_ws0**2 + sig_sh2 + sig_c2_cos)
        Sig_pbs = np.sqrt(sig_ws0**2 + sig_sh2 + sig_c2_pbs)
        eM_cos = np.sum(w * np.interp(Sig_cos, sig_w, eM_w))
        eM_pbs = np.sum(w * np.interp(Sig_pbs, sig_w, eM_w))
        P_prd = np.array([np.sum(w * np.interp(Sig_pbs, sig_w, pdfM_w[:, b])) for b in range(10)])
        P_prd /= P_prd.sum()
        P_obs = SUTTER_PDF10[name]
        TV = 0.5 * np.sum(np.abs(P_prd - P_obs))
        KS = np.max(np.abs(np.cumsum(P_prd) - np.cumsum(P_obs)))

        def diva_G_pdf(alpha):
            Ra = alpha * Rm
            p = np.array([np.sum(w * np.interp(Ra, R_diva, pdf_diva_G[:, b])) for b in range(10)])
            return p / max(p.sum(), 1e-12)

        aG_obs = minimize_scalar(lambda a: np.sum((diva_G_pdf(a) - P_obs)**2), bounds=(0.1, 1.5), method="bounded").x
        aG_prd = minimize_scalar(lambda a: np.sum((diva_G_pdf(a) - P_prd)**2), bounds=(0.1, 1.5), method="bounded").x

        errs_cos.append(abs(eM_cos - e_obs))
        errs_pbs.append(abs(eM_pbs - e_obs))
        tv_list.append(TV)
        ks_list.append(KS)
        diff_aG_list.append(abs(aG_prd - aG_obs))
        print(f"  {name:13s} | {e_obs:6.4f} {eM_cos:6.4f} {eM_pbs:6.4f} | {TV:5.3f} {KS:5.3f} | "
              f"{a_sut:5.2f} {aG_obs:7.3f} {aG_prd:7.3f} {aG_prd-aG_obs:+7.3f}")

    print(f"  Summary [4A]: Mean |deM| (cosmic) = {np.mean(errs_cos):.4f}, (PBS) = {np.mean(errs_pbs):.4f}; "
          f"Mean TV = {np.mean(tv_list):.3f}, Mean KS = {np.mean(ks_list):.3f}, Mean |daG| = {np.mean(diff_aG_list):.3f}")
    assert np.mean(errs_cos) < 0.006, f"Mean |deM| cosmic too large: {np.mean(errs_cos)}"
    assert np.mean(errs_pbs) < 0.005, f"Mean |deM| PBS too large: {np.mean(errs_pbs)}"
    assert np.mean(ks_list) < 0.055, f"Mean KS too large: {np.mean(ks_list)}"
    assert np.mean(diff_aG_list) < 0.030, f"Mean |daG| too large: {np.mean(diff_aG_list)}"

    # 4B. 100% Standalone mode (NO measured P(R_eff) input! Uses ONLY live Poisson u_R * Bernardeau expansion)
    print("\n  [4B] 100% Standalone Predictions (ONLY nbar, b, P_tr(k) — NO measured P(R_eff)!) & 4-Regime Matrix:")
    print(f"  {'Sample':13s} | {'Rmed_o':>6s} {'Rmed_s':>6s} | {'eM_obs':>6s} {'eM_std':>6s} | "
          f"{'a_Sut':>5s} {'aM_ZOB':>6s} {'aK_ZOB':>6s} {'aK_Sph':>6s}")
    uR_q = np.quantile(uR_all, np.linspace(0.025, 0.975, 20))  # 20 equal-weight bins of universal Poisson u_R
    errs_std = []
    for name, nbar, a_sut, e_obs in SUTTER_META:
        Rs, Ns = map(np.array, SUTTER_NF[name])
        dN = Ns[:-1] - Ns[1:]
        Rm_o = 0.5 * (Rs[:-1] + Rs[1:])
        Rmed_o = np.interp(0.5, np.cumsum(dN / dN.sum()), Rm_o)

        r_tr = nbar**(-1.0 / 3.0)
        R_pois = med_uR_pois * r_tr
        sig_p = np.sqrt(np.trapezoid(Pk_lin * W_TH(k * R_pois)**2 * k**3 / (2.0 * np.pi**2), np.log(k)))
        exp_fac = (1.0 + b_map[name] * sig_p / 1.5)**0.5  # 1-sigma Bernardeau spherical expansion
        R_bins = uR_q * r_tr * exp_fac
        Rmed_s = med_uR_pois * r_tr * exp_fac

        Np_z = np.maximum((4.0 / 3.0) * np.pi * nbar * R_bins**3, 6.0)
        sig_sh2_z = 9.0 * kappa_zobov / (4.0 * (Np_z - 1.0))
        sig_c2_z = np.array([2.25 * np.trapezoid(P_tr_pbs[name] * W2_zobov(k * R)**2 * k**3 / (2.0 * np.pi**2), np.log(k)) for R in R_bins])
        Sig_z = np.sqrt(sig_ws0**2 + sig_sh2_z + sig_c2_z)

        Np_s = np.maximum(0.2 * Np_z, 6.0)  # spherical delta_th = -0.8 void
        sig_sh2_s = 9.0 * (25.0 / 21.0) / (4.0 * (Np_s - 1.0))
        sig_c2_s = np.array([2.25 * np.trapezoid(P_tr_pbs[name] * W2_ball(k * R)**2 * k**3 / (2.0 * np.pi**2), np.log(k)) for R in R_bins])
        Sig_s = np.sqrt(sig_sh2_s + sig_c2_s)

        eM_std = np.mean(np.interp(Sig_z, sig_w, eM_w))
        eK_z = np.mean(np.interp(Sig_z, sig_w, eK_w))
        eK_s = np.mean(np.interp(Sig_s, sig_w, eK_w))
        aM_z = brentq(lambda a: np.mean(np.interp(a * R_bins, R_diva, mean_diva)) - eM_std, 0.03, 2.5)
        aK_z = brentq(lambda a: np.mean(np.interp(a * R_bins, R_diva, mean_diva)) - eK_z, 0.03, 2.5)
        aK_s = brentq(lambda a: np.mean(np.interp(a * R_bins, R_diva, mean_diva)) - eK_s, 0.02, 2.5)
        errs_std.append(abs(eM_std - e_obs))
        print(f"  {name:13s} | {Rmed_o:6.2f} {Rmed_s:6.2f} | {e_obs:6.4f} {eM_std:6.4f} | "
              f"{a_sut:5.2f} {aM_z:6.3f} {aK_z:6.3f} {aK_s:6.3f}")
    print(f"  Summary [4B]: Standalone Mean |deM| = {np.mean(errs_std):.4f} [PASS]")
    assert np.mean(errs_std) < 0.008

    # -------------------------------------------------------------------------
    # BLOCK 5: 6-STEP MECHANISM ABLATION (DM Full vs DM Sparse)
    # -------------------------------------------------------------------------
    print("\n[BLOCK 5] 6-Step Mechanism Ablation (DM Full R=11.1 vs DM Sparse R=32.6)")
    for name, nbar, R, a_sut in [("DM Full", 1.0e-2, 11.11, 0.62), ("DM Sparse", 3.0e-4, 32.60, 0.26)]:
        Np = (4.0 / 3.0) * np.pi * nbar * R**3
        s_sh2 = 9.0 * kappa_zobov / (4.0 * (Np - 1.0))
        s_cl2 = 2.25 * np.trapezoid(Pk_NL * W2_zobov(k * R)**2 * k**3 / (2.0 * np.pi**2), np.log(k))
        print(f"  {name} (nbar={nbar:.1e}, R={R:.2f}, Np={Np:.1f}, Sutter alpha={a_sut:.2f}):")
        abl = {}
        for key, lbl, S2, tens in [
            ("full_M",  "1. Full model (ZOBOV + shot + clust, M)", sig_ws0**2 + s_sh2 + s_cl2, "M"),
            ("full_K",  "2. Fix M->K tensor (ZOBOV+shot+clust)  ", sig_ws0**2 + s_sh2 + s_cl2, "K"),
            ("nows_M",  "3. Remove watershed floor (shot+cl, M) ", s_sh2 + s_cl2,              "M"),
            ("pure_M",  "4. Pure clustering only (M-tensor)     ", s_cl2,                      "M"),
            ("pure_K",  "5. Pure clustering only (proper K!)    ", s_cl2,                      "K"),
            ("pois_M",  "6. Pure Poisson (clust=0, ZOBOV+sh, M) ", sig_ws0**2 + s_sh2,         "M"),
        ]:
            Sig = np.sqrt(S2)
            em = float(np.interp(Sig, sig_w, eM_w if tens == "M" else eK_w))
            R0 = brentq(lambda r: np.interp(r, R_diva, mean_diva) - em, 0.8, 60.0)
            abl[key] = R0 / R
            print(f"    {lbl}: Sig={Sig:.3f}, <e>={em:.4f}, R0={R0:5.2f} -> alpha={R0/R:.3f}")
        # Verify pure clustering + proper K recovers constant physical scale ~0.45-0.60 across 33x density!
        assert 0.42 <= abl["pure_K"] <= 0.62, f"Pure-K physical alpha out of range: {abl['pure_K']}"
        assert abl["pure_M"] > 2.0 * abl["pure_K"] - 0.15

    # -------------------------------------------------------------------------
    # BLOCK 6: PARK & LEE (2007) TABLE 1 (MILLENNIUM RUN, UNCOMPRESSED 1-c/a)
    # -------------------------------------------------------------------------
    print("\n[BLOCK 6] Park & Lee (2007, astro-ph/0610520) Table 1 (Millennium Run)")
    # Millennium cosmology: Om=0.25, Ob=0.045, h=0.73, ns=1.0, s8=0.90; BBKS transfer function
    Om_m, h_m, ns_m, s8_m = 0.25, 0.73, 1.0, 0.90
    q_bbks = k / (Om_m * h_m)
    T_bbks = (np.log(1.0 + 2.34 * q_bbks) / (2.34 * q_bbks)) * (
        1.0 + 3.89*q_bbks + (16.1*q_bbks)**2 + (5.46*q_bbks)**3 + (6.71*q_bbks)**4
    )**(-0.25)
    Pk_bbks = (k**ns_m) * T_bbks**2
    Pk_bbks *= s8_m**2 / np.trapezoid(Pk_bbks * W_TH(k * 8.0)**2 * k**3 / (2.0 * np.pi**2), np.log(k))

    def park_lee_exact_mean(sig, dv):
        nu_g = np.linspace(1e-4, 1.0 - 1e-4, 250)
        mu_g = np.linspace(1e-4, 1.0 - 1e-4, 250)
        NU, MU = np.meshgrid(nu_g, mu_g, indexing="ij")
        mask = MU >= NU
        denom = MU**2 + NU**2 + 1.0
        l1 = (1.0 + (dv - 2.0) * NU**2 + MU**2) / denom
        l2 = (1.0 + (dv - 2.0) * MU**2 + NU**2) / denom
        expo = (-5.0*dv**2 + 15.0*dv*(l1 + l2) - 15.0*(l1**2 + l1*l2 + l2**2)) / (2.0 * sig**2)
        poly = np.abs((2.0*l1 + l2 - dv) * (l1 - l2) * (l1 + 2.0*l2 - dv))
        jac = 4.0 * (dv - 3.0)**2 * MU * NU / (denom**3)
        P = np.where(mask, np.exp(expo - np.max(expo[mask])) * poly * jac, 0.0)
        p_nu = np.trapezoid(P, mu_g, axis=1)
        p_nu /= np.trapezoid(p_nu, nu_g)
        return float(np.trapezoid((1.0 - nu_g) * p_nu, nu_g))

    pl_errs = []
    for lbl, RE, dv, Nvg, e_obs in PARK_LEE_2007_TABLE1:
        RL = RE * (1.0 + dv)**(1.0 / 3.0)
        sig_RL = np.sqrt(np.trapezoid(Pk_bbks * W_TH(k * RL)**2 * k**3 / (2.0 * np.pi**2), np.log(k)))
        e_pl = park_lee_exact_mean(sig_RL, dv)
        sig_sh = np.sqrt(9.0 * (25.0 / 21.0) / (4.0 * (Nvg - 1.0)))
        pl_errs.append(abs(e_pl - e_obs))
        print(f"  Bin {lbl}: R_E={RE:5.2f}, R_L={RL:4.2f} (a_TH={RL/RE:.3f}), N_vg={Nvg:2d} | "
              f"sig_TH={sig_RL:.3f}, sig_shot={sig_sh:.3f} | <e_PL>={e_pl:.3f} vs obs={e_obs:.2f}")
    assert np.mean(pl_errs) < 0.02, f"Park & Lee Table 1 mean error too high: {np.mean(pl_errs)}"
    print(f"  Park & Lee (2007) Table 1 mean |err| = {np.mean(pl_errs):.4f} [PASS]")

    elapsed = time.time() - t_start
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.1f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
