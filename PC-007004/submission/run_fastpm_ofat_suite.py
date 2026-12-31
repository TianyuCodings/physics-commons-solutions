#!/usr/bin/env python3
"""
High-statistics 3D FastPM N-body Controlled OFAT Simulation Suite for PC-007004.

Runs 22 independent 3D FastPM N-body realizations (WMAP7 cosmology, 12 exact-linear-growth
FastPM steps from 2LPT ICs at z=19 to z=0) + 24 independent 3D Poisson-Voronoi boxes:
  - Set 1 (12 boxes, L=130 Mpc/h, 128^3 particles): Dense regime n = 2e-2, 8e-3, 3e-3
    with BOTH ZOBOV/VIDE and Spherical Underdensity (delta_th = -0.5, -0.8) finders.
  - Set 2 (10 boxes, L=320 Mpc/h, 160^3 particles): Medium/Sparse density sweep
    (n = 1e-3, 3e-4, 1e-4), controlled Lagrangian bias sweep at fixed n = 1e-3
    (b ~ 1.0, 1.3, 1.6, 2.0), and real density-peak halo bias test at fixed n = 4e-4
    (DM vs low-mass halos vs high-mass halos), all with ZOBOV + Spherical finders.
  - Set 3 (24 Poisson boxes, L=120 Mpc/h, n=1e-2): Exact 3D Poisson-Voronoi baseline
    Sigma_Pois^2(Np), W2_ZOBOV(x), kappa_r, u_R, and Poisson spherical-void check.

All three shape tensors (M-tensor, K-tensor, uncompressed 1-c/a) and volume-weighted shapes
are measured on the exact same voids for every catalog.

Saves complete raw void catalogs and measured tracer power spectra P_tr(k) to:
  os.path.join(os.path.dirname(os.path.abspath(__file__)), "ofat_fastpm_results.npz")
"""
import os
os.environ["OMP_NUM_THREADS"] = "2"
os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["NUMBA_NUM_THREADS"] = "2"

import time
from collections import defaultdict
from multiprocessing import Pool
import numpy as np
from scipy.special import spherical_jn
from scipy.spatial import Voronoi, cKDTree
from numba import njit

OM_W7, OB_W7, H_W7, NS_W7, S8_W7 = 0.272, 0.0455, 0.704, 0.967, 0.810


def T_EH98_bao(k, Om=OM_W7, Ob=OB_W7, h=H_W7, Tcmb=2.7255):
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


def make_Pk_lin(k_arr, Om=OM_W7, Ob=OB_W7, h=H_W7, ns=NS_W7, sigma8=S8_W7):
    Pk_u = (k_arr**ns) * T_EH98_bao(k_arr, Om, Ob, h)**2
    s8_sq = np.trapezoid(Pk_u * W_TH(k_arr * 8.0)**2 * k_arr**3 / (2.0 * np.pi**2), np.log(k_arr))
    return Pk_u * (sigma8**2 / s8_sq)


# Precompute exact LCDM growth factor table
_AA = np.linspace(1e-4, 1.0, 5000)
_EE = np.sqrt(OM_W7 / _AA**3 + (1.0 - OM_W7))
_INTEG = np.cumsum(np.concatenate([[0.0], 0.5 * (1.0/(_AA[:-1]*_EE[:-1])**3 + 1.0/(_AA[1:]*_EE[1:])**3) * np.diff(_AA)]))
_DD = _EE * _INTEG
_DD /= _DD[-1]
_FF = np.gradient(np.log(np.maximum(_DD, 1e-30)), np.log(_AA))


def get_DfE(a):
    return float(np.interp(a, _AA, _DD)), float(np.interp(a, _AA, _FF)), float(np.sqrt(OM_W7 / a**3 + (1.0 - OM_W7)))


@njit
def cic_deposit(pos, Ng, L):
    grid = np.zeros((Ng, Ng, Ng), dtype=np.float64)
    inv_dx = Ng / L
    N = pos.shape[0]
    for i in range(N):
        ux = (pos[i, 0] * inv_dx) % Ng
        uy = (pos[i, 1] * inv_dx) % Ng
        uz = (pos[i, 2] * inv_dx) % Ng
        ix, iy, iz = int(ux), int(uy), int(uz)
        fx, fy, fz = ux - ix, uy - iy, uz - iz
        ix1, iy1, iz1 = (ix + 1) % Ng, (iy + 1) % Ng, (iz + 1) % Ng
        wx0, wx1 = 1.0 - fx, fx
        wy0, wy1 = 1.0 - fy, fy
        wz0, wz1 = 1.0 - fz, fz
        grid[ix,  iy,  iz ] += wx0 * wy0 * wz0
        grid[ix1, iy,  iz ] += wx1 * wy0 * wz0
        grid[ix,  iy1, iz ] += wx0 * wy1 * wz0
        grid[ix1, iy1, iz ] += wx1 * wy1 * wz0
        grid[ix,  iy,  iz1] += wx0 * wy0 * wz1
        grid[ix1, iy,  iz1] += wx1 * wy0 * wz1
        grid[ix,  iy1, iz1] += wx0 * wy1 * wz1
        grid[ix1, iy1, iz1] += wx1 * wy1 * wz1
    return grid


@njit
def cic_interp_vec(gx, gy, gz, pos, Ng, L):
    N = pos.shape[0]
    out = np.empty((N, 3), dtype=np.float64)
    inv_dx = Ng / L
    for i in range(N):
        ux = (pos[i, 0] * inv_dx) % Ng
        uy = (pos[i, 1] * inv_dx) % Ng
        uz = (pos[i, 2] * inv_dx) % Ng
        ix, iy, iz = int(ux), int(uy), int(uz)
        fx, fy, fz = ux - ix, uy - iy, uz - iz
        ix1, iy1, iz1 = (ix + 1) % Ng, (iy + 1) % Ng, (iz + 1) % Ng
        wx0, wx1 = 1.0 - fx, fx
        wy0, wy1 = 1.0 - fy, fy
        wz0, wz1 = 1.0 - fz, fz
        w000, w100 = wx0 * wy0 * wz0, wx1 * wy0 * wz0
        w010, w110 = wx0 * wy1 * wz0, wx1 * wy1 * wz0
        w001, w101 = wx0 * wy0 * wz1, wx1 * wy0 * wz1
        w011, w111 = wx0 * wy1 * wz1, wx1 * wy1 * wz1
        out[i, 0] = (gx[ix, iy, iz]*w000 + gx[ix1, iy, iz]*w100 + gx[ix, iy1, iz]*w010 + gx[ix1, iy1, iz]*w110 +
                     gx[ix, iy, iz1]*w001 + gx[ix1, iy, iz1]*w101 + gx[ix, iy1, iz1]*w011 + gx[ix1, iy1, iz1]*w111)
        out[i, 1] = (gy[ix, iy, iz]*w000 + gy[ix1, iy, iz]*w100 + gy[ix, iy1, iz]*w010 + gy[ix1, iy1, iz]*w110 +
                     gy[ix, iy, iz1]*w001 + gy[ix1, iy, iz1]*w101 + gy[ix, iy1, iz1]*w011 + gy[ix1, iy1, iz1]*w111)
        out[i, 2] = (gz[ix, iy, iz]*w000 + gz[ix1, iy, iz]*w100 + gz[ix, iy1, iz]*w010 + gz[ix1, iy1, iz]*w110 +
                     gz[ix, iy, iz1]*w001 + gz[ix1, iy, iz1]*w101 + gz[ix, iy1, iz1]*w011 + gz[ix1, iy1, iz1]*w111)
    return out


@njit
def cic_interp_scalar(g, pos, Ng, L):
    N = pos.shape[0]
    out = np.empty(N, dtype=np.float64)
    inv_dx = Ng / L
    for i in range(N):
        ux = (pos[i, 0] * inv_dx) % Ng
        uy = (pos[i, 1] * inv_dx) % Ng
        uz = (pos[i, 2] * inv_dx) % Ng
        ix, iy, iz = int(ux), int(uy), int(uz)
        fx, fy, fz = ux - ix, uy - iy, uz - iz
        ix1, iy1, iz1 = (ix + 1) % Ng, (iy + 1) % Ng, (iz + 1) % Ng
        wx0, wx1 = 1.0 - fx, fx
        wy0, wy1 = 1.0 - fy, fy
        wz0, wz1 = 1.0 - fz, fz
        out[i] = (g[ix, iy, iz]*wx0*wy0*wz0 + g[ix1, iy, iz]*wx1*wy0*wz0 +
                  g[ix, iy1, iz]*wx0*wy1*wz0 + g[ix1, iy1, iz]*wx1*wy1*wz0 +
                  g[ix, iy, iz1]*wx0*wy0*wz1 + g[ix1, iy, iz1]*wx1*wy0*wz1 +
                  g[ix, iy1, iz1]*wx0*wy1*wz1 + g[ix1, iy1, iz1]*wx1*wy1*wz1)
    return out


def run_fastpm(L_box, Np1d=128, Ng=128, n_steps=12, a_ini=0.05, seed=42):
    rng = np.random.default_rng(seed)
    dx = L_box / Ng
    wn = rng.standard_normal((Ng, Ng, Ng))
    dk = np.fft.rfftn(wn)
    kx = np.fft.fftfreq(Ng, d=dx) * 2.0 * np.pi
    ky = np.fft.fftfreq(Ng, d=dx) * 2.0 * np.pi
    kz = np.fft.rfftfreq(Ng, d=dx) * 2.0 * np.pi
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    K2 = KX**2 + KY**2 + KZ**2
    K = np.sqrt(K2)
    k_tab = np.logspace(-4, 2, 4000)
    Pk_tab = make_Pk_lin(k_tab)
    Pk_grid = np.where(K > 0, np.interp(K, k_tab, Pk_tab, left=0.0, right=0.0), 0.0)
    delta_k = dk * np.sqrt(Pk_grid / (dx**3))
    delta_k[0, 0, 0] = 0.0
    s8_r = np.fft.irfftn(delta_k * W_TH(K * 8.0), s=(Ng, Ng, Ng), axes=(0, 1, 2)).std()
    delta_k *= (S8_W7 / s8_r)

    invK2 = np.zeros_like(K2)
    invK2[K2 > 0] = 1.0 / K2[K2 > 0]

    psi1_g = [np.fft.irfftn(1j * ki * invK2 * delta_k, s=(Ng, Ng, Ng), axes=(0, 1, 2)) for ki in (KX, KY, KZ)]
    p11 = np.fft.irfftn((KX*KX * invK2) * delta_k, s=(Ng, Ng, Ng), axes=(0, 1, 2))
    p22 = np.fft.irfftn((KY*KY * invK2) * delta_k, s=(Ng, Ng, Ng), axes=(0, 1, 2))
    p33 = np.fft.irfftn((KZ*KZ * invK2) * delta_k, s=(Ng, Ng, Ng), axes=(0, 1, 2))
    p12 = np.fft.irfftn((KX*KY * invK2) * delta_k, s=(Ng, Ng, Ng), axes=(0, 1, 2))
    p13 = np.fft.irfftn((KX*KZ * invK2) * delta_k, s=(Ng, Ng, Ng), axes=(0, 1, 2))
    p23 = np.fft.irfftn((KY*KZ * invK2) * delta_k, s=(Ng, Ng, Ng), axes=(0, 1, 2))
    src2 = p11*p22 + p22*p33 + p33*p11 - p12**2 - p13**2 - p23**2
    src2 -= src2.mean()
    src2_k = np.fft.rfftn(src2)
    psi2_g = [-(3.0/7.0) * np.fft.irfftn(1j * ki * invK2 * src2_k, s=(Ng, Ng, Ng), axes=(0, 1, 2)) for ki in (KX, KY, KZ)]

    r_b = max(3.5, 1.5 * dx)
    delta_L_smooth = np.fft.irfftn(delta_k * np.exp(-0.5 * K2 * r_b**2), s=(Ng, Ng, Ng), axes=(0, 1, 2))

    g1d = (np.arange(Np1d) + 0.5) * (L_box / Np1d)
    qx, qy, qz = np.meshgrid(g1d, g1d, g1d, indexing='ij')
    q = np.column_stack([qx.ravel(), qy.ravel(), qz.ravel()])
    dL_p = cic_interp_scalar(delta_L_smooth, q, Ng, L_box)

    D0, f0, E0 = get_DfE(a_ini)
    s0 = a_ini**2 * E0 * D0 * f0
    p1 = cic_interp_vec(psi1_g[0], psi1_g[1], psi1_g[2], q, Ng, L_box)
    p2 = cic_interp_vec(psi2_g[0], psi2_g[1], psi2_g[2], q, Ng, L_box)
    pos = (q + D0 * p1 + (D0**2) * p2) % L_box
    mom = s0 * (p1 + 2.0 * D0 * p2)

    a_edges = np.linspace(a_ini, 1.0, n_steps + 1)
    mean_n = (Np1d / Ng)**3
    for st in range(n_steps):
        a0, a1 = a_edges[st], a_edges[st + 1]
        am = np.sqrt(a0 * a1)
        D_a0, f_a0, E_a0 = get_DfE(a0)
        D_am, f_am, E_am = get_DfE(am)
        D_a1, f_a1, E_a1 = get_DfE(a1)
        s_a0 = a0**2 * E_a0 * D_a0 * f_a0
        s_a1 = a1**2 * E_a1 * D_a1 * f_a1
        pos = (pos + mom * ((D_am - D_a0) / s_a0)) % L_box
        rho = cic_deposit(pos, Ng, L_box) / mean_n - 1.0
        rhok = np.fft.rfftn(rho)
        ax_g = np.fft.irfftn(1j * KX * invK2 * rhok, s=(Ng, Ng, Ng), axes=(0, 1, 2))
        ay_g = np.fft.irfftn(1j * KY * invK2 * rhok, s=(Ng, Ng, Ng), axes=(0, 1, 2))
        az_g = np.fft.irfftn(1j * KZ * invK2 * rhok, s=(Ng, Ng, Ng), axes=(0, 1, 2))
        acc = cic_interp_vec(ax_g, ay_g, az_g, pos, Ng, L_box)
        mom += acc * ((s_a1 - s_a0) / D_am)
        pos = (pos + mom * ((D_a1 - D_am) / s_a1)) % L_box

    return pos, dL_p


def find_halos_grid(pos_dm, L_box, Ng=192, thresh=1.5):
    rho = cic_deposit(pos_dm, Ng, L_box)
    mean_c = len(pos_dm) / (Ng**3)
    is_peak = rho > thresh * mean_c
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if dx == 0 and dy == 0 and dz == 0:
                    continue
                is_peak &= (rho >= np.roll(np.roll(np.roll(rho, dx, 0), dy, 1), dz, 2))
    ix, iy, iz = np.where(is_peak)
    mass_proxy = np.zeros(len(ix))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                mass_proxy += rho[(ix + dx) % Ng, (iy + dy) % Ng, (iz + dz) % Ng]
    order = np.argsort(mass_proxy)[::-1]
    dx_cell = L_box / Ng
    coords = np.column_stack([(ix[order] + 0.5) * dx_cell,
                              (iy[order] + 0.5) * dx_cell,
                              (iz[order] + 0.5) * dx_cell]) % L_box
    return coords, mass_proxy[order]


def measure_Pk_bias(pos, pos_dm, L_box, Ng=128):
    rho_t = cic_deposit(pos, Ng, L_box)
    rho_t = rho_t / rho_t.mean() - 1.0
    dk_t = np.fft.rfftn(rho_t) / (Ng**3)
    rho_m = cic_deposit(pos_dm, Ng, L_box)
    rho_m = rho_m / rho_m.mean() - 1.0
    dk_m = np.fft.rfftn(rho_m) / (Ng**3)
    dx = L_box / Ng
    kx = np.fft.fftfreq(Ng, d=dx) * 2.0 * np.pi
    ky = np.fft.fftfreq(Ng, d=dx) * 2.0 * np.pi
    kz = np.fft.rfftfreq(Ng, d=dx) * 2.0 * np.pi
    KX, KY, KZ = np.meshgrid(kx, ky, kz, indexing='ij')
    K = np.sqrt(KX**2 + KY**2 + KZ**2)
    wcic = (np.sinc(KX * dx / (2*np.pi)) * np.sinc(KY * dx / (2*np.pi)) * np.sinc(KZ * dx / (2*np.pi)))**2
    wcic2 = np.maximum(wcic**2, 1e-4)
    Ptt = ((np.abs(dk_t)**2) * (L_box**3) - (L_box**3)/len(pos)) / wcic2
    Pmm = ((np.abs(dk_m)**2) * (L_box**3) - (L_box**3)/len(pos_dm)) / wcic2
    Ptm = (np.real(dk_t * np.conj(dk_m)) * (L_box**3)) / wcic2
    kbins = np.geomspace(2*np.pi/L_box * 1.5, np.pi/dx * 0.8, 22)
    ks, Pt, Pm, Pxm = [], [], [], []
    for a, b in zip(kbins[:-1], kbins[1:]):
        m = (K >= a) & (K < b)
        if m.sum() >= 5:
            ks.append(K[m].mean())
            Pt.append(Ptt[m].mean())
            Pm.append(Pmm[m].mean())
            Pxm.append(Ptm[m].mean())
    ks, Pt, Pm, Pxm = map(np.array, (ks, Pt, Pm, Pxm))
    ml = (ks < 0.14) & (Pm > 0)
    b_lin = float(np.median(Pxm[ml] / Pm[ml])) if ml.sum() >= 2 else 1.0
    return ks, Pt, Pm, b_lin


def fast_voronoi_volumes(vor, pts):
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


def find_voids(x, L_box, sph_thresholds=(), collect_u=False):
    """Run periodic 3D VIDE/ZOBOV (saddle merge < 0.2 nbar) + optional Spherical finders."""
    N = len(x)
    nbar = N / (L_box**3)
    r_tr = nbar**(-1.0 / 3.0)
    margin = 2.6 * r_tr
    all_pts, orig_idx = [x], [np.arange(N)]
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

    adj = [set() for _ in range(N)]
    for a, b in vor.ridge_points:
        if a < N or b < N:
            oa, ob = int(idx_map[a]), int(idx_map[b])
            if oa != ob:
                adj[oa].add(ob)
                adj[ob].add(oa)

    parent = np.arange(N)
    for i in range(N):
        best, bd = i, dens[i]
        for nb in adj[i]:
            if dens[nb] < bd:
                bd, best = dens[nb], nb
        parent[i] = best

    zone = np.arange(N)
    for _ in range(200):
        nxt = parent[zone]
        if np.array_equal(nxt, zone):
            break
        zone = nxt

    # VIDE root-void watershed merging across saddles < 0.2 nbar
    z_ids = np.unique(zone)
    uf = {int(z): int(z) for z in z_ids}
    def find_r(u):
        while uf[u] != u:
            uf[u] = uf[uf[u]]
            u = uf[u]
        return u
    for i in range(N):
        zi, di = int(zone[i]), dens[i]
        if di >= 0.2:
            continue
        for j in adj[i]:
            if j > i and dens[j] < 0.2:
                zj = int(zone[j])
                if zi != zj:
                    ri, rj = find_r(zi), find_r(zj)
                    if ri != rj:
                        if dens[ri] <= dens[rj]:
                            uf[rj] = ri
                        else:
                            uf[ri] = rj
    for i in range(N):
        zone[i] = find_r(int(zone[i]))

    zones = defaultdict(list)
    for i in range(N):
        zones[int(zone[i])].append(i)

    tree = cKDTree(x, boxsize=L_box)
    zob_rows, u_all = [], []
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
        n_c = len(tree.query_ball_point(c_pos, 0.25 * R))
        if n_c / ((4.0 / 3.0) * np.pi * (0.25 * R)**3 * nbar) >= 0.2:
            continue
        Q = (dx_m.T @ dx_m) / len(mem)
        ev = np.sort(np.linalg.eigvalsh(Q))
        if ev[0] <= 0:
            continue
        M = np.sort(ev.sum() - ev)
        eM = 1.0 - (M[0]/M[2])**0.25
        eK = 1.0 - (ev[0]/ev[2])**0.25
        eA = 1.0 - (ev[0]/ev[2])**0.5
        tr3 = ev.sum() / 3.0
        sig = np.sqrt(3.0 / 8.0 * np.sum(((ev - tr3) / tr3)**2))
        r2 = np.sum(dx_m**2, axis=1)
        kap = np.mean(r2**2) / (np.mean(r2)**2)
        QV = (dx_m.T * w) @ dx_m / w.sum()
        evV = np.sort(np.linalg.eigvalsh(QV))
        MV = np.sort(evV.sum() - evV)
        eMv = 1.0 - (MV[0]/MV[2])**0.25 if evV[0] > 0 else np.nan
        zob_rows.append((len(mem), R, eM, eK, eA, sig, kap, eMv))
        if collect_u:
            u_all.append(np.sqrt(r2) / R)

    sph_out = {}
    if sph_thresholds:
        minima = [i for i in range(N) if parent[i] == i and dens[i] < 0.45]
        minima.sort(key=lambda i: dens[i])
        for dth in sph_thresholds:
            rho_max = 1.0 + dth
            R_scan = np.linspace(1.5 * r_tr, 6.0 * r_tr, 55)
            used_c, used_R, s_rows = [], [], []
            for m_idx in minima:
                pos = x[m_idx]
                if used_c:
                    dc = np.array(used_c) - pos
                    dc -= L_box * np.round(dc / L_box)
                    if np.any(np.linalg.norm(dc, axis=1) < np.array(used_R)):
                        continue
                pts_max = tree.query_ball_point(pos, R_scan[-1])
                rel = x[pts_max] - pos
                rel -= L_box * np.round(rel / L_box)
                dists = np.linalg.norm(rel, axis=1)
                R_found = None
                for R_try in R_scan[::-1]:
                    cnt = int(np.sum(dists <= R_try))
                    if cnt >= 12 and cnt / ((4.0 / 3.0) * np.pi * R_try**3 * nbar) <= rho_max:
                        R_found = R_try
                        break
                if R_found is None:
                    continue
                if used_c:
                    dc = np.array(used_c) - pos
                    dc -= L_box * np.round(dc / L_box)
                    if np.any(np.linalg.norm(dc, axis=1) < 0.8 * (np.array(used_R) + R_found)):
                        continue
                used_c.append(pos)
                used_R.append(R_found)
                dx_s = rel[dists <= R_found]
                dx_s = dx_s - dx_s.mean(axis=0)
                QS = (dx_s.T @ dx_s) / len(dx_s)
                ev = np.sort(np.linalg.eigvalsh(QS))
                if ev[0] <= 0:
                    continue
                M = np.sort(ev.sum() - ev)
                eM = 1.0 - (M[0]/M[2])**0.25
                eK = 1.0 - (ev[0]/ev[2])**0.25
                eA = 1.0 - (ev[0]/ev[2])**0.5
                tr3 = ev.sum() / 3.0
                sig = np.sqrt(3.0 / 8.0 * np.sum(((ev - tr3) / tr3)**2))
                r2 = np.sum(dx_s**2, axis=1)
                kap = np.mean(r2**2) / (np.mean(r2)**2)
                s_rows.append((len(dx_s), R_found, eM, eK, eA, sig, kap))
            sph_out[dth] = np.array(s_rows) if s_rows else np.zeros((0, 7))

    return (np.array(zob_rows) if zob_rows else np.zeros((0, 8)),
            sph_out,
            np.concatenate(u_all) if (collect_u and u_all) else None)


def worker_poisson(seed):
    rng = np.random.default_rng(seed)
    L, nbar = 120.0, 1.0e-2
    N = int(round(nbar * L**3))
    pts = rng.uniform(0.0, L, size=(N, 3))
    zob, sph, u_all = find_voids(pts, L, sph_thresholds=(-0.5,) if seed < 9006 else (), collect_u=(seed < 9004))
    return zob, sph.get(-0.5, np.zeros((0, 7))), u_all


def worker_dense_box(seed):
    L = 130.0
    pos_dm, _ = run_fastpm(L, Np1d=128, Ng=128, n_steps=12, a_ini=0.05, seed=seed)
    rng = np.random.default_rng(seed + 50000)
    out = {}
    for name, nbar, sphs in [
        ("dens_2e-2", 2.0e-2, (-0.5, -0.8)),
        ("dens_8e-3", 8.0e-3, (-0.5, -0.8)),
        ("dens_3e-3", 3.0e-3, (-0.5,)),
    ]:
        N_sub = int(round(nbar * L**3))
        pts = pos_dm[rng.choice(len(pos_dm), size=N_sub, replace=False)]
        ks, Pt, Pm, b_lin = measure_Pk_bias(pts, pos_dm, L, Ng=128)
        zob, sph, _ = find_voids(pts, L, sph_thresholds=sphs)
        out[name] = (zob, sph, ks, Pt, Pm, b_lin, nbar)
    return out


def worker_large_box(seed):
    L = 320.0
    pos_dm, dL_p = run_fastpm(L, Np1d=160, Ng=160, n_steps=12, a_ini=0.05, seed=seed)
    halos, _ = find_halos_grid(pos_dm, L, Ng=192, thresh=1.5)
    rng = np.random.default_rng(seed + 70000)
    out = {}
    # 1. Density sweep continuation (random subsampling of SAME DM snapshot)
    for name, nbar, sphs in [
        ("dens_1e-3", 1.0e-3, (-0.5,)),
        ("dens_3e-4", 3.0e-4, (-0.5,)),
        ("dens_1e-4", 1.0e-4, ()),
    ]:
        N_sub = int(round(nbar * L**3))
        pts = pos_dm[rng.choice(len(pos_dm), size=N_sub, replace=False)]
        ks, Pt, Pm, b_lin = measure_Pk_bias(pts, pos_dm, L, Ng=128)
        zob, sph, _ = find_voids(pts, L, sph_thresholds=sphs)
        out[name] = (zob, sph, ks, Pt, Pm, b_lin, nbar)

    # 2. Controlled Bias sweep ONLY at strictly fixed nbar = 1.0e-3
    nbar_b = 1.0e-3
    N_b = int(round(nbar_b * L**3))
    for name, beta, sphs in [
        ("bias_b1.3", 0.28, (-0.5,)),
        ("bias_b1.6", 0.56, (-0.5, -0.8)),
        ("bias_b2.0", 0.85, (-0.5, -0.8)),
    ]:
        lw = beta * dL_p
        lw -= lw.max()
        w = np.exp(lw)
        w /= w.sum()
        pts = pos_dm[rng.choice(len(pos_dm), size=N_b, replace=False, p=w)]
        ks, Pt, Pm, b_lin = measure_Pk_bias(pts, pos_dm, L, Ng=128)
        zob, sph, _ = find_voids(pts, L, sph_thresholds=sphs)
        out[name] = (zob, sph, ks, Pt, Pm, b_lin, nbar_b)

    # 3. Real Density-Peak Halos bias check at strictly fixed nbar = 4.0e-4 (same nbar for DM, Halo_low, Halo_high!)
    nbar_h = 4.0e-4
    N_h = int(round(nbar_h * L**3))
    # DM baseline at 4e-4
    pts_dm_h = pos_dm[rng.choice(len(pos_dm), size=N_h, replace=False)]
    ks, Pt, Pm, b_lin = measure_Pk_bias(pts_dm_h, pos_dm, L, Ng=128)
    zob, sph, _ = find_voids(pts_dm_h, L, sph_thresholds=(-0.5,))
    out["hcmp_DM_4e-4"] = (zob, sph, ks, Pt, Pm, b_lin, nbar_h)

    # Low-mass halos: sample N_h randomly from top 3*N_h peaks (guaranteed len(halos) >= 3*N_h)
    n_pool_low = min(3 * N_h, len(halos))
    pts_hl = halos[:n_pool_low][rng.choice(n_pool_low, size=N_h, replace=False)]
    ks, Pt, Pm, b_lin = measure_Pk_bias(pts_hl, pos_dm, L, Ng=128)
    zob, sph, _ = find_voids(pts_hl, L, sph_thresholds=(-0.5,))
    out["hcmp_HaloLow_4e-4"] = (zob, sph, ks, Pt, Pm, b_lin, nbar_h)

    # High-mass halos: top N_h most massive peaks (strictly same N_h!)
    assert len(halos) >= N_h, f"Not enough halos: {len(halos)} < {N_h}"
    pts_hh = halos[:N_h]
    ks, Pt, Pm, b_lin = measure_Pk_bias(pts_hh, pos_dm, L, Ng=128)
    zob, sph, _ = find_voids(pts_hh, L, sph_thresholds=(-0.5,))
    out["hcmp_HaloHigh_4e-4"] = (zob, sph, ks, Pt, Pm, b_lin, nbar_h)

    return out


if __name__ == "__main__":
    t0 = time.time()
    print("=== STEP 1: 24 Live 3D Poisson-Voronoi Boxes (n=1e-2, L=120) ===", flush=True)
    with Pool(24) as pool:
        p_out = pool.map(worker_poisson, range(9000, 9024))
    pois_zob = np.vstack([x[0] for x in p_out if len(x[0]) > 0])
    pois_sph5 = np.vstack([x[1] for x in p_out if len(x[1]) > 0])
    u_pois = np.concatenate([x[2] for x in p_out if x[2] is not None])
    print(f"  Poisson done in {time.time()-t0:.1f}s: ZOBOV Nv={len(pois_zob)}, SPH(-0.5) Nv={len(pois_sph5)}, u_samples={len(u_pois)}", flush=True)

    t1 = time.time()
    print("=== STEP 2: 12 Dense 3D FastPM N-Body Boxes (L=130, 128^3) ===", flush=True)
    with Pool(12) as pool:
        d_out = pool.map(worker_dense_box, range(1000, 1012))
    print(f"  12 Dense boxes done in {time.time()-t1:.1f}s!", flush=True)

    t2 = time.time()
    print("=== STEP 3: 10 Large 3D FastPM N-Body Boxes (L=320, 160^3) ===", flush=True)
    with Pool(10) as pool:
        l_out = pool.map(worker_large_box, range(2000, 2010))
    print(f"  10 Large boxes done in {time.time()-t2:.1f}s!", flush=True)

    # Save everything cleanly into a single compressed .npz archive
    save_dict = {
        "pois_zob": pois_zob.astype(np.float64),
        "pois_sph5": pois_sph5.astype(np.float64),
        "u_pois": u_pois[::max(1, len(u_pois)//30000)].astype(np.float64),
    }

    all_runs = d_out + l_out
    by_name = defaultdict(list)
    for d in all_runs:
        for k, v in d.items():
            by_name[k].append(v)

    print("\n=== PRODUCTION SUMMARY ===")
    for name in sorted(by_name.keys()):
        items = by_name[name]
        zob = np.vstack([x[0] for x in items if len(x[0]) > 0])
        ks = items[0][2]
        Pt = np.mean([x[3] for x in items], axis=0)
        Pm = np.mean([x[4] for x in items], axis=0)
        b_lin = float(np.mean([x[5] for x in items]))
        b_err = float(np.std([x[5] for x in items]) / np.sqrt(len(items)))
        nbar = float(items[0][6])
        save_dict[f"{name}__zob"] = zob
        save_dict[f"{name}__ks"] = ks
        save_dict[f"{name}__Pt"] = Pt
        save_dict[f"{name}__Pm"] = Pm
        save_dict[f"{name}__meta"] = np.array([nbar, b_lin, b_err, len(items)])
        msg = f"  {name:18s}: n={nbar:.1e} b={b_lin:.3f}+/-{b_err:.3f} | ZOB Nv={len(zob):4d} <eM>={zob[:,2].mean():.4f} <eK>={zob[:,3].mean():.4f}"
        for dth, tag in [(-0.5, "sph5"), (-0.8, "sph8")]:
            s_list = [x[1][dth] for x in items if dth in x[1] and len(x[1][dth]) > 0]
            if s_list:
                sr = np.vstack(s_list)
                save_dict[f"{name}__{tag}"] = sr
                msg += f" | {tag.upper()} Nv={len(sr):4d} <eM>={sr[:,2].mean():.4f} <eK>={sr[:,3].mean():.4f}"
        print(msg, flush=True)

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ofat_fastpm_results.npz")
    np.savez_compressed(out_path, **save_dict)
    print(f"\nSaved {out_path} ({os.path.getsize(out_path)/1e6:.2f} MB). Total wall time: {time.time()-t0:.1f}s")
