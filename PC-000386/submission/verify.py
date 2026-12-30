#!/usr/bin/env python3
"""
Verification script for PC-000386 (Revision Round 2):
Quantitative physical limits and model audits for published single-CQD
positioning methods (Guymon et al. arXiv:2501.04177 flat-meniscus SPEED EHD
model, Qin et al. arXiv:2510.27531 AC DEP model) and broadband plasmonic
biexciton-Purcell purity ceilings.

Dependencies: Python 3 stdlib, numpy, scipy only (no network).
Run with: python3 -W error verify.py
"""

import math
import time
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import comb, ellipe, ellipk, zeta
from scipy.stats import binomtest

# ==============================================================================
# PHYSICAL CONSTANTS (SI, CODATA 2018)
# ==============================================================================
EPS0 = 8.8541878128e-12      # F/m
E_CHARGE = 1.602176634e-19   # C
KB = 1.380649e-23            # J/K
T_ROOM = 300.0               # K
G_ACCEL = 9.80665            # m/s^2
HC_EV_NM = 1239.841984       # eV * nm


# ==============================================================================
# MODULE 1: EXACT MULTIPOLE, AXISYMMETRIC BEM, & NOZZLE-SUBSTRATE PDE SOLVERS
# ==============================================================================
def _ring_G(r, z, rp, zp):
    """Azimuthally integrated 3D Laplace Green's function: int_0^{2pi} dphi'/(4*pi*R)."""
    D2 = (r + rp) ** 2 + (z - zp) ** 2
    D = np.sqrt(D2)
    m = 4.0 * r * rp / D2
    return ellipk(m) / (np.pi * D)


def _ring_dG(r, z, rp, zp):
    """Exact (dG/dr, dG/dz) of the azimuthally integrated ring Green's function."""
    dz = z - zp
    D2 = (r + rp) ** 2 + dz ** 2
    d2 = (r - rp) ** 2 + dz ** 2
    D = np.sqrt(D2)
    m = 4.0 * r * rp / D2
    K = ellipk(m)
    E = ellipe(m)
    dG_dr = (1.0 / (2.0 * np.pi * r * D)) * (((rp ** 2 - r ** 2 + dz ** 2) / d2) * E - K)
    dG_dz = -(dz / (np.pi * D * d2)) * E
    return dG_dr, dG_dz


def exact_multipole_halfspace(z_c, eps_p, eps_m, mode="normal", eta=0.0, L=60):
    """
    Exact axisymmetric (mode="normal") or transverse (mode="tangential") multipole
    solution for a neutral dielectric/conducting sphere (radius a=1, permittivity eps_p)
    centered at |z_c| >= 1 in a dielectric half-space (air for z_c >= 1, liquid eps_m
    for z_c <= -1).

    For mode="normal", supports a non-uniform axisymmetric harmonic background potential
      phi_0(r, z) = -z / eps_bg(z) - 0.5 * eta * (z^2 - 0.5 * r^2),
    whose axial field gradient dE_{0,z}/dz = eta is strictly continuous across z = 0.
    Returns exact dimensionless free energy Delta F / (eps0 * a^3 * E_air^2).
    """
    assert abs(z_c) >= 1.0
    if z_c >= 1.0:
        eps_h = 1.0
        E_h = 1.0
        beta = (eps_m - 1.0) / (eps_m + 1.0)
        s = +1.0
    else:
        eps_h = eps_m
        E_h = (1.0 / eps_m) if mode == "normal" else 1.0
        beta = (1.0 - eps_m) / (1.0 + eps_m)
        s = -1.0

    d = 2.0 * abs(z_c)
    chi = np.array([l * (eps_p - eps_h) / (l * eps_p + (l + 1.0) * eps_h) for l in range(1, L + 1)])
    M = np.eye(L)
    for l in range(1, L + 1):
        for k in range(1, L + 1):
            if mode == "normal":
                coeff = comb(l + k, l, exact=False)
            elif mode == "tangential":
                coeff = comb(l + k, k - 1, exact=False)
            else:
                raise ValueError(f"Unknown mode: {mode}")
            M[l - 1, k - 1] -= chi[l - 1] * beta * ((-1.0) ** (l + k)) * coeff / (d ** (l + k + 1))

    B_ext = np.zeros(L)
    if mode == "normal":
        # Local coordinate z_tilde = s*(z - z_c) points away from z = 0 interface
        B_ext[0] = -s * (E_h + eta * z_c)
        B_ext[1] = -0.5 * eta
    else:
        assert abs(eta) < 1e-15
        B_ext[0] = -E_h
    rhs = -chi * B_ext
    A = np.linalg.solve(M, rhs)
    return 2.0 * math.pi * eps_h * float(np.dot(B_ext, A))


def solve_bem_sphere_interface(z_c, eps_p=9.0, eps_m=2.0, eta=0.0, n_sph=120, n_int=70, R_int=30.0):
    """
    Exact infinite-space axisymmetric BEM (2-point Gauss off-diagonal, split 8-point
    Gauss self-panel, pole/contact-line mesh grading) for a neutral dielectric sphere
    (radius a = 1, permittivity eps_p) centered at height z_c crossing a RIGID PLANAR
    liquid (z < 0, eps_m) / air (z > 0, 1.0) interface under the axisymmetric harmonic
    background potential:
      phi_0(r, z) = -z / eps_bg(z) - 0.5 * eta * (z^2 - 0.5 * r^2),
    so E_{0,z} = 1/eps_bg(z) + eta*z and E_{0,r} = -0.5*eta*r (uniform field when eta=0).
    Returns exact electrostatic free energy change Delta F / (eps0 * a^3 * E_air^2)
    at fixed boundary potentials.
    """
    if abs(z_c) < 1.0 - 1e-9:
        th_cut = math.acos(-z_c)
        n_top = max(24, int(round(n_sph * th_cut / math.pi)))
        n_bot = max(24, n_sph - n_top)
        u1 = np.linspace(0.0, 1.0, n_top + 1)
        th1 = th_cut * (1.0 - (1.0 - u1) ** 1.6)
        u2 = np.linspace(0.0, 1.0, n_bot + 1)
        th2 = th_cut + (math.pi - th_cut) * (u2 ** 1.6)
        th_edges = np.concatenate([th1[:-1], th2])
    elif 1.0 - 1e-9 <= z_c < 2.5:
        u = np.linspace(0.0, 1.0, n_sph + 1)
        th_edges = math.pi * (1.0 - (1.0 - u) ** 1.8)
    elif -2.5 < z_c <= -1.0 + 1e-9:
        u = np.linspace(0.0, 1.0, n_sph + 1)
        th_edges = math.pi * (u ** 1.8)
    else:
        th_edges = np.linspace(0.0, math.pi, n_sph + 1)

    th_m = 0.5 * (th_edges[:-1] + th_edges[1:])
    dth = np.diff(th_edges)
    r_sph = np.sin(th_m)
    z_sph = z_c + np.cos(th_m)
    nr_sph = np.sin(th_m)
    nz_sph = np.cos(th_m)
    Ns = len(th_m)

    sigma_inf = (eps_m - 1.0) / eps_m
    r_cut = math.sqrt(max(0.0, 1.0 - z_c ** 2)) if abs(z_c) < 1.0 - 1e-9 else 0.0

    if abs(eps_m - 1.0) > 1e-12:
        u_int = np.linspace(0.0, 1.0, n_int + 1)
        r_int_edges = r_cut + (R_int - r_cut) * (u_int ** 2.6)
        r_int = 0.5 * (r_int_edges[:-1] + r_int_edges[1:])
        z_int = np.zeros_like(r_int)
        nr_int = np.zeros_like(r_int)
        nz_int = np.ones_like(r_int)
        eps1_int = np.full_like(r_int, eps_m)
        eps2_int = np.ones_like(r_int)
    else:
        r_int_edges = r_int = z_int = nr_int = nz_int = eps1_int = eps2_int = np.array([])

    eps1_sph = np.full(Ns, eps_p)
    eps2_sph = np.where(z_sph >= 0.0, 1.0, eps_m)

    r_all = np.concatenate([r_sph, r_int])
    z_all = np.concatenate([z_sph, z_int])
    nr_all = np.concatenate([nr_sph, nr_int])
    nz_all = np.concatenate([nz_sph, nz_int])
    eps1_all = np.concatenate([eps1_sph, eps1_int])
    eps2_all = np.concatenate([eps2_sph, eps2_int])
    M = len(r_all)

    gp2, gw2 = np.polynomial.legendre.leggauss(2)
    gp8, gw8 = np.polynomial.legendre.leggauss(8)

    th_a = th_edges[:-1, None]
    th_b = th_edges[1:, None]
    th_q = 0.5 * (th_a + th_b) + 0.5 * (th_b - th_a) * gp2[None, :]
    w_th_q = 0.5 * (th_b - th_a) * gw2[None, :]
    r_sph_q = np.sin(th_q)
    z_sph_q = z_c + np.cos(th_q)
    wr_sph_q = r_sph_q * w_th_q

    if len(r_int) > 0:
        ra = r_int_edges[:-1, None]
        rb = r_int_edges[1:, None]
        r_int_q = 0.5 * (ra + rb) + 0.5 * (rb - ra) * gp2[None, :]
        w_int_q = 0.5 * (rb - ra) * gw2[None, :]
        z_int_q = np.zeros_like(r_int_q)
        wr_int_q = r_int_q * w_int_q
        r_q = np.vstack([r_sph_q, r_int_q])
        z_q = np.vstack([z_sph_q, z_int_q])
        wr_q = np.vstack([wr_sph_q, wr_int_q])
    else:
        r_q, z_q, wr_q = r_sph_q, z_sph_q, wr_sph_q

    En_mat = np.zeros((M, M))
    RI = np.broadcast_to(r_all[:, None], (M, M))
    ZI = np.broadcast_to(z_all[:, None], (M, M))
    NRI = np.broadcast_to(nr_all[:, None], (M, M))
    NZI = np.broadcast_to(nz_all[:, None], (M, M))
    mask = ~np.eye(M, dtype=bool)
    for q in range(2):
        RJ = np.broadcast_to(r_q[None, :, q], (M, M))
        ZJ = np.broadcast_to(z_q[None, :, q], (M, M))
        WJ = np.broadcast_to(wr_q[None, :, q], (M, M))
        dGr = np.zeros((M, M))
        dGz = np.zeros((M, M))
        dGr[mask], dGz[mask] = _ring_dG(RI[mask], ZI[mask], RJ[mask], ZJ[mask])
        En_mat += -(NRI * dGr + NZI * dGz) * WJ

    for i in range(Ns):
        tha, thb, thm = th_edges[i], th_edges[i + 1], th_m[i]
        ri, zi, nri, nzi = r_sph[i], z_sph[i], nr_sph[i], nz_sph[i]
        pv = 0.0
        for a_s, b_s in ((tha, thm), (thm, thb)):
            ths = 0.5 * (a_s + b_s) + 0.5 * (b_s - a_s) * gp8
            ws = 0.5 * (b_s - a_s) * gw8
            rps = np.sin(ths)
            zps = z_c + np.cos(ths)
            gr, gz = _ring_dG(np.full_like(ths, ri), np.full_like(ths, zi), rps, zps)
            pv += float(np.sum(-(nri * gr + nzi * gz) * rps * ws))
        En_mat[i, i] = pv

    lam = (eps2_all - eps1_all) / (eps2_all + eps1_all)
    A = np.eye(M) + 2.0 * lam[:, None] * En_mat

    E_disk_r = np.zeros(Ns)
    E_disk_z = np.zeros(Ns)
    r_dk_edges = r_dk_q = wr_dk_q = np.array([])
    if r_cut > 1e-12 and abs(eps_m - 1.0) > 1e-12:
        n_dk = 60
        r_dk_edges = r_cut * (1.0 - (1.0 - np.linspace(0.0, 1.0, n_dk + 1)) ** 1.8)
        ra_d = r_dk_edges[:-1, None]
        rb_d = r_dk_edges[1:, None]
        r_dk_q = (0.5 * (ra_d + rb_d) + 0.5 * (rb_d - ra_d) * gp2[None, :]).ravel()
        wr_dk_q = r_dk_q * (0.5 * (rb_d - ra_d) * gw2[None, :]).ravel()
        for i in range(Ns):
            gr, gz = _ring_dG(
                np.full_like(r_dk_q, r_sph[i]),
                np.full_like(r_dk_q, z_sph[i]),
                r_dk_q,
                np.zeros_like(r_dk_q),
            )
            E_disk_r[i] = -float(np.sum(gr * wr_dk_q)) * (-sigma_inf)
            E_disk_z[i] = -float(np.sum(gz * wr_dk_q)) * (-sigma_inf)

    e0_z = np.where(z_sph >= 0.0, 1.0, 1.0 / eps_m) + eta * z_sph
    e0_r = -0.5 * eta * r_sph
    en_bg = nr_sph * e0_r + nz_sph * e0_z
    en_known = en_bg + nr_sph * E_disk_r + nz_sph * E_disk_z

    rhs = np.zeros(M)
    rhs[:Ns] = 2.0 * (eps1_sph - eps2_sph) / (eps1_sph + eps2_sph) * en_known
    sigma = np.linalg.solve(A, rhs)

    phi_sph = np.where(z_sph >= 0.0, -z_sph, -z_sph / eps_m) - 0.5 * eta * (z_sph ** 2 - 0.5 * r_sph ** 2)
    if r_cut > 1e-12 and abs(eps_m - 1.0) > 1e-12:
        for i in range(Ns):
            g = _ring_G(
                np.full_like(r_dk_q, r_sph[i]),
                np.full_like(r_dk_q, z_sph[i]),
                r_dk_q,
                np.zeros_like(r_dk_q),
            )
            phi_sph[i] += float(np.sum(g * wr_dk_q)) * (-sigma_inf)

    for i in range(Ns):
        idx_o = np.arange(M) != i
        val = 0.0
        for q in range(2):
            g = _ring_G(np.full(M - 1, r_sph[i]), np.full(M - 1, z_sph[i]), r_q[idx_o, q], z_q[idx_o, q])
            val += float(np.sum(g * wr_q[idx_o, q] * sigma[idx_o]))
        tha, thb, thm = th_edges[i], th_edges[i + 1], th_m[i]
        g_self = 0.0
        for a_s, b_s in ((tha, thm), (thm, thb)):
            ths = 0.5 * (a_s + b_s) + 0.5 * (b_s - a_s) * gp8
            ws = 0.5 * (b_s - a_s) * gw8
            rps = np.sin(ths)
            zps = z_c + np.cos(ths)
            g_self += float(np.sum(_ring_G(np.full_like(ths, r_sph[i]), np.full_like(ths, z_sph[i]), rps, zps) * rps * ws))
        phi_sph[i] += val + g_self * sigma[i]

    I_sph = float(np.sum((eps_p - eps2_sph) * phi_sph * en_bg * 2.0 * np.pi * r_sph * dth))

    I_disk = 0.0
    if r_cut > 1e-12 and abs(eps_m - 1.0) > 1e-12:
        r_dk_m = 0.5 * (r_dk_edges[:-1] + r_dk_edges[1:])
        dr_dk = np.diff(r_dk_edges)
        phi_dk = 0.25 * eta * (r_dk_m ** 2)
        for k in range(len(r_dk_m)):
            rk = r_dk_m[k]
            g_dk = 0.0
            for j in range(len(r_dk_m)):
                ra, rb = r_dk_edges[j], r_dk_edges[j + 1]
                if j == k:
                    for a_s, b_s in ((ra, rk), (rk, rb)):
                        rs = 0.5 * (a_s + b_s) + 0.5 * (b_s - a_s) * gp8
                        ws = 0.5 * (b_s - a_s) * gw8
                        g_dk += float(np.sum(_ring_G(np.full_like(rs, rk), np.zeros_like(rs), rs, np.zeros_like(rs)) * rs * ws))
                else:
                    rs = 0.5 * (ra + rb) + 0.5 * (rb - ra) * gp2
                    ws = 0.5 * (rb - ra) * gw2
                    g_dk += float(np.sum(_ring_G(np.full_like(rs, rk), np.zeros_like(rs), rs, np.zeros_like(rs)) * rs * ws))
            phi_dk[k] += g_dk * (-sigma_inf)
            for q in range(2):
                g = _ring_G(np.full(M, rk), np.zeros(M), r_q[:, q], z_q[:, q])
                phi_dk[k] += float(np.sum(g * wr_q[:, q] * sigma))
        c_jump = (eps_p - 1.0) - (eps_p - eps_m) / eps_m
        I_disk = c_jump * float(np.sum(phi_dk * 2.0 * np.pi * r_dk_m * dr_dk))

    return 0.5 * (I_sph - I_disk)


def _build_stretched_1d(segs):
    pts = []
    for i, (x0, x1, n, p) in enumerate(segs):
        u = np.linspace(0.0, 1.0, n + 1)
        x = x0 + (x1 - x0) * (u ** p) if p > 0 else x0 + (x1 - x0) * (1.0 - (1.0 - u) ** (-p))
        if i > 0:
            x = x[1:]
        pts.append(x)
    return np.concatenate(pts)


def solve_nozzle_axisymmetric(
    R_noz=2.5,
    w_tip=1.0,
    alpha_deg=15.0,
    H_gap=10.0,
    t_sub=0.0,
    eps_sub=4.6,
    d_el=20.0,
    r_el=1.5,
    V0=2000.0,
    eps_m=2.0,
    eps_glass=4.6,
    R_max=None,
    Z_top=None,
    refine=1,
):
    """
    Conservative 2D axisymmetric finite-volume solver for div(eps(r,z) grad phi) = 0
    modeling Guymon et al.'s pulled borosilicate capillary (5 um ID, R_noz = 2.5 um)
    with internal tungsten electrode (V0 = 2000 V), flat alkane meniscus (z = 0, eps_m=2),
    air gap (0 < z < H_gap), and substrate (H_gap < z < H_gap + t_sub) on grounded bed.
    Uses 4x4 Gauss-Legendre sub-cell permittivity averaging along the tapered capillary
    walls and auto-scaled outer boundaries (R_max, Z_top) larger than t_sub and d_el.
    Length units: um; potential: V -> E in V/um = MV/m; dE/dz in MV/m per um = 1e12 V/m^2.
    """
    if R_max is None:
        R_max = max(400.0, 3.0 * (H_gap + t_sub), 3.0 * d_el)
    if Z_top is None:
        Z_top = -max(200.0, 2.0 * d_el, 0.8 * t_sub)

    if 0.0 < r_el < R_noz * 0.9:
        r_segs = [
            (0.0, r_el, 18 * refine, 1.0),
            (r_el, R_noz, 24 * refine, -1.4),
            (R_noz, R_noz + w_tip, 16 * refine, 1.3),
            (R_noz + w_tip, 30.0, 26 * refine, 2.0),
            (30.0, R_max, 32 * refine, 2.6),
        ]
    else:
        r_segs = [
            (0.0, R_noz * 0.7, 25 * refine, 1.0),
            (R_noz * 0.7, R_noz, 20 * refine, -1.5),
            (R_noz, R_noz + w_tip, 16 * refine, 1.3),
            (R_noz + w_tip, 30.0, 26 * refine, 2.0),
            (30.0, R_max, 32 * refine, 2.6),
        ]
    r = _build_stretched_1d(r_segs)

    z_segs = []
    if d_el > 2.0:
        z_segs.append((Z_top, -d_el, 24 * refine, -2.0))
        if d_el > 40.0:
            z_segs.append((-d_el, -20.0, 20 * refine, 1.5))
            z_segs.append((-20.0, -2.0, 20 * refine, 1.3))
        else:
            z_segs.append((-d_el, -min(2.0, 0.5 * d_el), 22 * refine, 1.4))
        z_segs.append((-min(2.0, 0.5 * d_el), 0.0, 28 * refine, -1.6))
    elif d_el > 0.0:
        z_segs.append((Z_top, -d_el, 28 * refine, -2.0))
        z_segs.append((-d_el, 0.0, 24 * refine, 1.0))
    else:
        z_segs.append((Z_top, -2.0, 24 * refine, -2.0))
        z_segs.append((-2.0, 0.0, 20 * refine, -1.5))

    z_mid_gap = min(2.0, 0.4 * H_gap)
    z_segs.append((0.0, z_mid_gap, 28 * refine, 1.6))
    z_segs.append((z_mid_gap, H_gap, 26 * refine, 1.3))
    if t_sub > 0.0:
        z_segs.append((H_gap, H_gap + t_sub, 32 * refine, 2.4))
    z = _build_stretched_1d(z_segs)

    nr, nz = len(r), len(z)
    rc = 0.5 * (r[:-1] + r[1:])
    zc = 0.5 * (z[:-1] + z[1:])
    dr = np.diff(r)
    dz = np.diff(z)

    tan_a = math.tan(math.radians(alpha_deg))
    eps_cell = np.ones((nr - 1, nz - 1), dtype=np.float64)

    # 4x4 Gauss-Legendre sub-cell permittivity averaging along slanted capillary walls (z < 0)
    gq, gw = np.polynomial.legendre.leggauss(4)
    gq = 0.5 * (gq + 1.0)
    gw = 0.5 * gw
    R0 = r[:-1, None]
    DR = dr[:, None]
    j_neg = np.where(zc < 0.0)[0]
    eps_neg = np.zeros((nr - 1, len(j_neg)), dtype=np.float64)
    Z0n = z[None, j_neg]
    DZn = dz[None, j_neg]
    for iq in range(4):
        rq = R0 + gq[iq] * DR
        for jq in range(4):
            zq = Z0n + gq[jq] * DZn
            R_in_q = R_noz + (-zq) * tan_a
            R_out_q = R_in_q + w_tip + 0.15 * (-zq) * tan_a
            eq = np.where(rq < R_in_q, eps_m, np.where(rq < R_out_q, eps_glass, 1.0))
            eps_neg += gw[iq] * gw[jq] * eq
    eps_cell[:, j_neg] = eps_neg

    if t_sub > 0.0:
        eps_cell[:, zc > H_gap] = eps_sub

    N = nr * nz

    def idx(i, j):
        return i * nz + j

    R_grid, Z_grid = np.meshgrid(r, z, indexing="ij")
    is_dir = np.zeros((nr, nz), dtype=bool)
    val_dir = np.zeros((nr, nz), dtype=np.float64)
    is_dir[:, -1] = True
    val_dir[:, -1] = 0.0

    if d_el == 0.0:
        R_in_n = R_noz + np.maximum(0.0, -Z_grid) * tan_a
        el_mask = (Z_grid <= 1e-12) & (R_grid <= R_in_n + 1e-12)
    else:
        el_mask = (Z_grid <= -d_el + 1e-12) & (R_grid <= r_el + 1e-12)
    is_dir[el_mask] = True
    val_dir[el_mask] = V0

    II, JJ = np.meshgrid(np.arange(nr - 1), np.arange(nz - 1), indexing="ij")
    DZ = dz[None, :]
    RC_m = rc[:, None]
    R1 = r[1:, None]
    area_L = 0.5 * (RC_m ** 2 - R0 ** 2)
    area_R = 0.5 * (R1 ** 2 - RC_m ** 2)

    g_rad = eps_cell * RC_m * (0.5 * DZ) / DR
    g_ax_L = eps_cell * area_L / DZ
    g_ax_R = eps_cell * area_R / DZ

    rows, cols, vals = [], [], []

    def add_edges(n1, n2, g):
        n1 = n1.ravel()
        n2 = n2.ravel()
        g = g.ravel()
        rows.extend([n1, n2, n1, n2])
        cols.extend([n1, n2, n2, n1])
        vals.extend([g, g, -g, -g])

    n00 = idx(II, JJ)
    n10 = idx(II + 1, JJ)
    n01 = idx(II, JJ + 1)
    n11 = idx(II + 1, JJ + 1)
    add_edges(n00, n10, g_rad)
    add_edges(n01, n11, g_rad)
    add_edges(n00, n01, g_ax_L)
    add_edges(n10, n11, g_ax_R)

    A = csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N))
    dir_flat = is_dir.ravel()
    val_flat = val_dir.ravel()
    free_flat = ~dir_flat

    rhs = -A[:, dir_flat] @ val_flat[dir_flat]
    phi = np.zeros(N, dtype=np.float64)
    phi[dir_flat] = val_flat[dir_flat]
    phi[free_flat] = spsolve(A[free_flat][:, free_flat], rhs[free_flat])
    phi = phi.reshape(nr, nz)

    j0 = int(np.argmin(np.abs(z - 0.0)))
    assert abs(z[j0]) < 1e-12
    Ez_axis = -(phi[0, 1:] - phi[0, :-1]) / dz

    # Mesh-independent physical fitting window near z = 0
    win = min(0.25, 0.25 * H_gap)
    mp = (zc > 0.0) & (zc < win)
    cp = np.polyfit(zc[mp], Ez_axis[mp], 2)
    E_air_0 = float(cp[2])
    dEz_dz_p = float(cp[1])

    if d_el > 0.0:
        mm = (zc < 0.0) & (zc > -min(win, 0.4 * d_el))
        cm = np.polyfit(zc[mm], Ez_axis[mm], 2)
        E_liq_0 = float(cm[2])
        dEz_dz_m = float(cm[1])
        ratio_E = E_air_0 / E_liq_0
    else:
        E_liq_0 = 0.0
        dEz_dz_m = 0.0
        ratio_E = float("inf")

    Ez_men_air = -(phi[:, j0 + 1] - phi[:, j0]) / dz[j0]
    i_90 = int(np.argmin(np.abs(r - 0.90 * R_noz)))
    E_r90 = float(Ez_men_air[i_90])

    gradE2_air = 2.0 * (E_air_0 * 1e6) * (dEz_dz_p * 1e12)
    L_E = E_air_0 / abs(dEz_dz_p) if abs(dEz_dz_p) > 0.0 else float("inf")
    eta = 0.036 * dEz_dz_p / E_air_0

    return {
        "E_air_0": E_air_0,
        "E_liq_0": E_liq_0,
        "ratio_E": ratio_E,
        "dEz_dz_p": dEz_dz_p,
        "dEz_dz_m": dEz_dz_m,
        "L_E_um": L_E,
        "eta": eta,
        "gradE2_air": gradE2_air,
        "E_r90": E_r90,
        "r": r,
        "z": z,
        "phi": phi,
        "j0": j0,
    }


# ==============================================================================
# TEST SUITE 1: CAPILLARY AUDIT, RIGID-INTERFACE BOUNDS, & NON-UNIFORM NOZZLE PDE
# ==============================================================================
def verify_result_1():
    print("=" * 78)
    print("RESULT 1: CAPILLARY AUDIT, FLAT-MENISCUS BOUNDS, & NON-UNIFORM NOZZLE PDE")
    print("=" * 78)

    sigma_LG = 25.3e-3            # N/m (+/- 0.3 mN/m, Guymon p. 23)
    sigma_SG = 30.8e-3            # N/m (+/- 1.0 mN/m, p. 23)
    theta_deg = 18.5              # deg (+/- 2.9 deg, p. 23)
    theta_rad = math.radians(theta_deg)
    cos_th = math.cos(theta_rad)
    z_eq = -cos_th                # -0.948324
    eps_p = 9.0                   # Bulk CdS relative permittivity (pp. 14, 17)
    eps_m = 2.0                   # 1:1 octane:hexadecane (pp. 14, 17)
    Re_k = 0.52                   # Clausius-Mossotti factor reported on p. 10
    R_noz = 2.5e-6                # Nozzle orifice radius (~5 um ID, pp. 13, 24)
    a_min_paper = 32.0e-9         # Paper's predicted threshold radius (p. 11)
    a_exp = 36.0e-9               # Synthesized CdSe/80CdS average radius (p. 12)

    # ------------------------------------------------------------------
    # 1a. Young's equation & capillary detachment audit of Guymon Eq. (3)
    # ------------------------------------------------------------------
    sigma_LS = sigma_SG - sigma_LG * cos_th
    assert abs(sigma_LS * 1e3 - 6.807) < 0.01
    gamma_guymon_signed = sigma_SG - sigma_LS - sigma_LG
    assert gamma_guymon_signed < 0.0
    assert math.isclose(abs(gamma_guymon_signed), sigma_LG * (1.0 - cos_th), rel_tol=1e-12)

    F_guymon_50 = 2.0 * math.pi * 50e-9 * abs(gamma_guymon_signed)
    F_ST_50 = 2.0 * math.pi * 50e-9 * sigma_LG
    F_detach_50 = math.pi * 50e-9 * sigma_LG * (1.0 + cos_th)
    F_flat_50 = 2.0 * math.pi * 50e-9 * sigma_LG * (1.0 + cos_th)

    ratio_meniscus = F_detach_50 / F_guymon_50
    ratio_meniscus_exact = 0.5 / (math.tan(0.5 * theta_rad) ** 2)
    assert math.isclose(ratio_meniscus, ratio_meniscus_exact, rel_tol=1e-12)
    assert abs(ratio_meniscus - 18.85) < 0.02

    ratio_flat = F_flat_50 / F_guymon_50
    assert math.isclose(ratio_flat, 2.0 * ratio_meniscus_exact, rel_tol=1e-12)
    assert abs(ratio_flat - 37.70) < 0.02

    dW_cap_bulk = 4.0 * math.pi * a_exp ** 2 * sigma_LG * cos_th
    dW_cap_bar = math.pi * a_exp ** 2 * sigma_LG * (1.0 + cos_th) ** 2
    dW_cap_entry = math.pi * a_exp ** 2 * sigma_LG * (1.0 - cos_th) ** 2
    assert math.isclose(dW_cap_bar - dW_cap_entry, dW_cap_bulk, rel_tol=1e-12)
    ratio_energy = dW_cap_bar / dW_cap_entry
    assert math.isclose(ratio_energy, 1.0 / (math.tan(0.5 * theta_rad) ** 4), rel_tol=1e-12)
    assert abs(ratio_energy - 1421.5) < 0.5

    ratio_lo = 0.5 / (math.tan(0.5 * math.radians(theta_deg + 2.9)) ** 2)
    ratio_hi = 0.5 / (math.tan(0.5 * math.radians(theta_deg - 2.9)) ** 2)

    F_guymon_32 = 2.0 * math.pi * a_min_paper * abs(gamma_guymon_signed)
    grad_E2_fig2c = F_guymon_32 / (math.pi * (eps_m * EPS0) * (a_min_paper ** 3) * Re_k)
    F_dep_fig2c_50 = math.pi * (eps_m * EPS0) * (50e-9 ** 3) * Re_k * grad_E2_fig2c
    a_min_corrected_fig2c = a_min_paper * math.sqrt(ratio_meniscus)
    assert abs(F_guymon_50 * 1e9 - 0.4107) < 1e-3
    assert abs(F_dep_fig2c_50 * 1e9 - 1.003) < 0.005
    assert abs(a_min_corrected_fig2c * 1e9 - 138.9) < 0.2

    # Check COMSOL EC frequency ratio at f = 1 kHz: sigma_CdS = 1-10 S/m vs omega*eps0*eps_p
    omega_ac = 2.0 * math.pi * 1e3
    disp_CdS = omega_ac * EPS0 * eps_p
    disp_alk = omega_ac * EPS0 * eps_m
    assert disp_CdS < 6e-7  # 1-10 S/m exceeds omega*eps0*eps_p by > 10^6x!

    print(f"[1a] sigma_LS (Young Eq. 1)          = {sigma_LS*1e3:.3f} mN/m (paper: 6.9 +- 1.0 mN/m)")
    print(f"[1a] Guymon Eq. (3) at a=50 nm       = {F_guymon_50*1e9:.4f} nN (Fig. 2c blue: 0.41 nN)")
    print(f"[1a] Scheludko F_detach (50 nm)      = {F_detach_50*1e9:.4f} nN ({F_detach_50/F_ST_50*100:.2f}% of F_ST)")
    print(f"[1a] Underestimate ratio F_det/|Eq3| = {ratio_meniscus:.2f}x (range [{ratio_lo:.1f}x, {ratio_hi:.1f}x] for +-2.9 deg)")
    print(f"[1a] Flat-interface force ratio      = {ratio_flat:.2f}x; Energy barrier ratio = {ratio_energy:.1f}x")
    print(f"[1a] Fig. 2c implied grad|E|^2       = {grad_E2_fig2c:.3e} V^2/m^3 -> F_DEP(50nm) = {F_dep_fig2c_50*1e9:.3f} nN")
    print(f"[1a] Corrected a_min (even at Fig2c) = {a_min_corrected_fig2c*1e9:.1f} nm (diameter {2*a_min_corrected_fig2c*1e9:.1f} nm)")
    print(f"[1a] 1 kHz EC check: omega*eps0*eps_CdS = {disp_CdS:.2e} S/m << sigma_CdS=1..10 S/m -> conducting limit x_eff->inf; omega*eps0*eps_m = {disp_alk:.2e} S/m >> sigma_alk")

    # ------------------------------------------------------------------
    # 1b-I. Exact Bulk-to-Bulk Thermodynamic Inequality (-inf -> +inf)
    # ------------------------------------------------------------------
    for m in (1.5, 2.0, 2.5, 4.0, 10.0):
        for x in (m, m + 0.5, 4.0, 9.0, 20.0, 100.0, 1000.0):
            if x < m:
                continue
            K_norm = (x - 1.0) / (x + 2.0) - (x - m) / (m * (x + 2.0 * m))
            K_tan = (x - 1.0) / (x + 2.0) - m * (x - m) / (x + 2.0 * m)
            cap = 1.0 - 1.0 / m
            diff_n = 6.0 * (m - 1.0) / ((x + 2.0) * (x + 2.0 * m))
            diff_t = (m - 1.0) * (x - m) * ((m + 3.0) * x + 2.0 * m) / ((m + 2.0) * (x + 2.0) * (x + 2.0 * m))
            assert math.isclose(cap - K_norm, diff_n, rel_tol=1e-9, abs_tol=1e-14)
            assert math.isclose((m - 1.0) / (m + 2.0) - K_tan, diff_t, rel_tol=1e-9, abs_tol=1e-14)
            assert K_norm < cap
            assert K_tan <= (m - 1.0) / (m + 2.0) + 1e-14 < cap

    K_norm_cdS = (eps_p - 1.0) / (eps_p + 2.0) - (eps_p - eps_m) / (eps_m * (eps_p + 2.0 * eps_m))
    K_tan_cdS = (eps_p - 1.0) / (eps_p + 2.0) - eps_m * (eps_p - eps_m) / (eps_p + 2.0 * eps_m)
    assert math.isclose(K_norm_cdS, 131.0 / 286.0, rel_tol=1e-12)
    assert math.isclose(K_tan_cdS, -50.0 / 143.0, rel_tol=1e-12)
    W_bulk_92 = 2.0 * math.pi * K_norm_cdS
    W_bulk_cap_m2 = 2.0 * math.pi * (1.0 - 1.0 / eps_m)

    E_meniscus = math.sqrt(4.0 * sigma_LG / (EPS0 * (1.0 - 1.0 / eps_m) * R_noz))
    E_Taylor = math.sqrt(4.0 * sigma_LG / (EPS0 * R_noz))

    E_bulk_dielec = math.sqrt(dW_cap_bulk / (W_bulk_92 * EPS0 * a_exp ** 3))
    E_bulk_cond = math.sqrt(dW_cap_bulk / (2.0 * math.pi * ((eps_p - 1.0) / (eps_p + 2.0)) * EPS0 * a_exp ** 3))
    univ_bulk_bound = math.sqrt(0.5 * cos_th * (R_noz / a_exp))

    assert math.isclose(univ_bulk_bound, 5.7383, abs_tol=1e-3)
    assert math.isclose(E_bulk_dielec / E_meniscus, 5.9953, abs_tol=1e-3)
    assert math.isclose(E_bulk_cond / E_Taylor, 6.7287, abs_tol=1e-3)

    print(f"[1b-I] Bulk-to-bulk (-inf->+inf): 2*pi*K_norm(9,2) = {W_bulk_92:.4f} < pi = {W_bulk_cap_m2:.4f}; K_tan(9,2) = {K_tan_cdS:.6f}")
    print(f"[1b-I] E_meniscus (m=2) = {E_meniscus/1e6:.2f} MV/m | E_Taylor (m->inf) = {E_Taylor/1e6:.2f} MV/m")
    print(f"[1b-I] Bulk-to-bulk universal lower bound  = {univ_bulk_bound:.3f} x E_instab (all x>=m>1, arbitrary uniform E)")
    print(f"[1b-I] Bulk-to-bulk (9,2) dielectric       = {E_bulk_dielec/1e6:.2f} MV/m = {E_bulk_dielec/E_meniscus:.3f} x E_meniscus (stress {(E_bulk_dielec/E_meniscus)**2:.1f}x)")
    print(f"[1b-I] Bulk-to-bulk (9,inf) conducting liq = {E_bulk_cond/1e6:.2f} MV/m = {E_bulk_cond/E_Taylor:.3f} x E_Taylor")

    # ------------------------------------------------------------------
    # 1b-II. Path-Consistent Barrier Path (z_eq -> +a) & Escape (z_eq -> +inf)
    # ------------------------------------------------------------------
    dF_p1_92_mp = exact_multipole_halfspace(+1.0, eps_p, eps_m, mode="normal", L=60)
    dF_m1_92_mp = exact_multipole_halfspace(-1.0, eps_p, eps_m, mode="normal", L=60)
    dF_p1_inf2_mp = exact_multipole_halfspace(+1.0, 1e12, eps_m, mode="normal", L=75)
    dF_m1_inf2_mp = exact_multipole_halfspace(-1.0, 1e12, eps_m, mode="normal", L=75)
    dF_p1_tan_92_mp = exact_multipole_halfspace(+1.0, eps_p, eps_m, mode="tangential", L=60)
    dF_m1_tan_92_mp = exact_multipole_halfspace(-1.0, eps_p, eps_m, mode="tangential", L=60)
    dF_p1_tan_inf2_mp = exact_multipole_halfspace(+1.0, 1e12, eps_m, mode="tangential", L=75)

    dF_p1_tan_cc = exact_multipole_halfspace(1.0, 1e12, 1e12, mode="tangential", L=90)
    assert abs(abs(dF_p1_tan_cc) / (2.0 * math.pi * float(zeta(3))) - 1.0) < 1e-3

    cap_univ_bar = 4.0 * math.pi * float(zeta(3))
    for m_test in (1.5, 2.0, 4.0, 10.0, 100.0):
        for x_test in (m_test, 9.0, 50.0, 1e6):
            if x_test < m_test:
                continue
            fn = abs(exact_multipole_halfspace(+1.0, x_test, m_test, mode="normal", L=55))
            ft = abs(exact_multipole_halfspace(+1.0, x_test, m_test, mode="tangential", L=55))
            assert fn < cap_univ_bar
            assert ft < 0.5 * cap_univ_bar
            assert ft < fn

    dF_air_an = -2.0 * math.pi * (eps_p - 1.0) / (eps_p + 2.0)
    dF_liq_an = -2.0 * math.pi * (eps_p - eps_m) / (eps_m * (eps_p + 2.0 * eps_m))
    dF_bench = solve_bem_sphere_interface(0.0, eps_p=eps_p, eps_m=1.0, n_sph=100)
    dF_far_liq = solve_bem_sphere_interface(-10.0, eps_p=eps_p, eps_m=eps_m, n_sph=100, n_int=60)
    dF_far_air = solve_bem_sphere_interface(+10.0, eps_p=eps_p, eps_m=eps_m, n_sph=100, n_int=60)
    dF_m1_bem = solve_bem_sphere_interface(-1.0, eps_p=eps_p, eps_m=eps_m, n_sph=140, n_int=80)
    dF_p1_bem = solve_bem_sphere_interface(+1.0, eps_p=eps_p, eps_m=eps_m, n_sph=140, n_int=80)
    dF_zeq_bem = solve_bem_sphere_interface(z_eq, eps_p=eps_p, eps_m=eps_m, n_sph=140, n_int=80)

    err_bench = abs(dF_bench - dF_air_an) / abs(dF_air_an)
    err_liq = abs(dF_far_liq - dF_liq_an) / abs(dF_liq_an)
    err_air = abs(dF_far_air - dF_air_an) / abs(dF_air_an)
    err_m1 = abs(dF_m1_bem - dF_m1_92_mp) / abs(dF_m1_92_mp)
    err_p1 = abs(dF_p1_bem - dF_p1_92_mp) / abs(dF_p1_92_mp)
    assert max(err_bench, err_liq, err_air, err_m1, err_p1) < 1.5e-3

    W_bar_92_bem = dF_zeq_bem - dF_p1_bem
    W_bar_92_hyb = dF_zeq_bem - dF_p1_92_mp
    W_esc_92_bem = dF_zeq_bem - dF_air_an
    assert abs(W_bar_92_bem - 3.271) < 0.01
    assert abs(W_bar_92_hyb - 3.2685) < 0.005
    assert W_bar_92_hyb > W_bulk_cap_m2
    assert abs(W_esc_92_bem - 2.951) < 0.005

    E_pinch_92 = math.sqrt(dW_cap_bar / (W_bar_92_hyb * EPS0 * a_exp ** 3))
    E_esc_92 = math.sqrt(dW_cap_bar / (W_esc_92_bem * EPS0 * a_exp ** 3))
    W_bar_inf2_diff = dF_m1_inf2_mp - dF_p1_inf2_mp
    E_pinch_inf2_diff = math.sqrt(dW_cap_bar / (W_bar_inf2_diff * EPS0 * a_exp ** 3))
    E_pinch_inf2_var = math.sqrt(dW_cap_bar / (abs(dF_p1_inf2_mp) * EPS0 * a_exp ** 3))
    univ_bar_bound_Taylor = ((1.0 + cos_th) / (4.0 * math.sqrt(float(zeta(3))))) * math.sqrt(R_noz / a_exp)
    E_pinch_univ_Taylor = math.sqrt(dW_cap_bar / (cap_univ_bar * EPS0 * a_exp ** 3))
    assert math.isclose(E_pinch_univ_Taylor / E_Taylor, univ_bar_bound_Taylor, rel_tol=1e-12)
    assert abs(E_pinch_92 / E_meniscus - 5.628) < 0.01
    assert abs(E_esc_92 / E_meniscus - 5.923) < 0.01
    assert abs(E_pinch_inf2_diff / E_meniscus - 5.087) < 0.01
    assert abs(E_pinch_inf2_var / E_meniscus - 3.869) < 0.01
    assert abs(univ_bar_bound_Taylor - 3.7022) < 0.002

    W_tan_92_m1p1 = dF_m1_tan_92_mp - dF_p1_tan_92_mp
    assert W_tan_92_m1p1 < -1.8

    print(f"[1b-II] BEM vs exact multipole: err(air)={err_bench:.2e}, err(-10)={err_liq:.2e}, err(+10)={err_air:.2e}, err(-1)={err_m1:.2e}, err(+1)={err_p1:.2e}")
    print(f"[1b-II] Path-consistent W_elec(z_eq->+a) at (9,2) = {W_bar_92_hyb:.4f} (BEM-only {W_bar_92_bem:.4f}) > pi = {W_bulk_cap_m2:.4f} (+{(W_bar_92_hyb/W_bulk_cap_m2-1)*100:.2f}%)")
    print(f"[1b-II] Barrier-path E_pinch(z_eq->+a) at (9,2)   = {E_pinch_92/1e6:.2f} MV/m = {E_pinch_92/E_meniscus:.3f} x E_meniscus (stress {(E_pinch_92/E_meniscus)**2:.1f}x)")
    print(f"[1b-II] Escape-path  W_elec(z_eq->+inf) at (9,2)  = {W_esc_92_bem:.4f} -> E_esc = {E_esc_92/1e6:.2f} MV/m = {E_esc_92/E_meniscus:.3f} x E_meniscus")
    print(f"[1b-II] Conducting sphere (EC limit, m=2): W(-a->+a) = {W_bar_inf2_diff:.4f} -> {E_pinch_inf2_diff/E_meniscus:.3f} x E_meniscus (var. Delta F(z_eq)<=0: > {E_pinch_inf2_var/E_meniscus:.3f} x E_meniscus)")
    print(f"[1b-II] Universal variational barrier bound (all x>=m>1, arbitrary uniform E): W < 4*pi*zeta(3)={cap_univ_bar:.4f} -> E_pinch/E_Taylor > {univ_bar_bound_Taylor:.3f} (stress > {univ_bar_bound_Taylor**2:.1f}x)")
    print(f"[1b-II] Tangential W(-a->+a) at (9,2) = {W_tan_92_m1p1:+.4f} (< 0, opposes); |dF_tan(+a; inf,2)| = {abs(dF_p1_tan_inf2_mp):.4f} < |dF_norm(+a; inf,2)| = {abs(dF_p1_inf2_mp):.4f}")

    # ------------------------------------------------------------------
    # 1c. Local Uniform-Field BEM Force Profile, Image Trap, & Min Barrier
    # ------------------------------------------------------------------
    zs = np.array([
        -3.0, -1.5, -1.05, -1.0, z_eq, -0.75, -0.5, -0.25, 0.0, 0.25,
        0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95,
        1.00, 1.05, 1.25, 1.50, 3.0,
    ])
    dFs = np.array([solve_bem_sphere_interface(float(zc), eps_p=eps_p, eps_m=eps_m, eta=0.0, n_sph=120, n_int=70, R_int=30.0) for zc in zs])
    F_mid = -np.diff(dFs) / np.diff(zs)
    z_mid = 0.5 * (zs[:-1] + zs[1:])

    F_peak_dimless = float(np.max(F_mid))
    z_peak = float(z_mid[int(np.argmax(F_mid))])
    idx_well = int(np.argmin(dFs))
    z_well = float(zs[idx_well])
    trap_depth_dimless = float(dF_air_an - dFs[idx_well])
    idx_exit_l = int(np.argmin(np.abs(z_mid - 0.975)))
    idx_exit_r = int(np.argmin(np.abs(z_mid - 1.025)))
    F_exit_left = float(F_mid[idx_exit_l])
    F_exit_right = float(F_mid[idx_exit_r])
    F_exit_avg = 0.5 * (F_exit_left + F_exit_right)

    F_detach_exp = math.pi * a_exp * sigma_LG * (1.0 + cos_th)
    F_flat_exp = 2.0 * F_detach_exp
    E_peak_force = math.sqrt(F_detach_exp / (F_peak_dimless * EPS0 * a_exp ** 2))
    E_peak_force_flat = math.sqrt(F_flat_exp / (F_peak_dimless * EPS0 * a_exp ** 2))
    U_trap_50MVm = trap_depth_dimless * EPS0 * a_exp ** 3 * (50e6) ** 2
    F_exit_mp_plus = -(exact_multipole_halfspace(1.001, eps_p, eps_m, mode="normal", L=60) - dF_p1_92_mp) / 0.001
    F_exit_mp_inf2 = -(exact_multipole_halfspace(1.001, 1e12, eps_m, mode="normal", L=75) - dF_p1_inf2_mp) / 0.001
    assert F_exit_mp_plus < -1.15
    assert F_exit_mp_inf2 < -2.55

    # Smooth spline over [-1.0, +1.0] for exact barrier minimization without coarse-grid artifacts
    mask_bar = (zs >= -1.0 - 1e-12) & (zs <= 1.0 + 1e-12)
    cs_dF = CubicSpline(zs[mask_bar], dFs[mask_bar])
    z_fine = np.linspace(-1.0, 1.0, 2001)
    dF_fine = cs_dF(z_fine)
    W_cap_fine = math.pi * (1.0 + z_fine) * (z_fine - 1.0 + 2.0 * cos_th)
    lam_men = 4.0 * (a_exp / R_noz) / (1.0 - 1.0 / eps_m)
    kT_per_unit = (sigma_LG * a_exp ** 2) / (KB * T_ROOM)

    mults = np.linspace(0.0, 20.0, 401)
    barriers_pinch = []
    barriers_esc = []
    for mult in mults:
        lam = lam_men * (mult ** 2)
        G = W_cap_fine + lam * dF_fine
        G_min = float(np.min(G))
        G_p1 = float(G[-1])
        G_pinf = 4.0 * math.pi * cos_th + lam * dF_air_an
        barriers_pinch.append(G_p1 - G_min)
        barriers_esc.append(G_pinf - G_min)

    min_bar_pinch = float(np.min(barriers_pinch))
    E_min_bar_pinch = float(mults[int(np.argmin(barriers_pinch))])
    min_bar_esc = float(np.min(barriers_esc))
    E_min_bar_esc = float(mults[int(np.argmin(barriers_esc))])
    assert min_bar_pinch > 2.55
    assert min_bar_esc > 4.55

    print(f"[1c] BEM peak extractive force = {F_peak_dimless:.3f} eps0*a^2*E_air^2 at z/a = {z_peak:+.2f} (E_peak = {E_peak_force/1e6:.1f} MV/m = {E_peak_force/E_meniscus:.2f} x E_men vs Scheludko; {E_peak_force_flat/1e6:.1f} MV/m = {E_peak_force_flat/E_meniscus:.2f} x E_men vs flat)")
    print(f"[1c] BEM air-side image trap at z/a={z_well:+.2f}: depth={trap_depth_dimless:.4f} eps0*a^3*E_air^2 ({U_trap_50MVm/(KB*T_ROOM):.1f} kT at 50 MV/m)")
    print(f"[1c] BEM exit force at z/a=+1.00 = {F_exit_avg:+.3f} (left {F_exit_left:+.3f}, right {F_exit_right:+.3f}; exact multipole z=+a^+: (9,2)={F_exit_mp_plus:+.3f}, (inf,2)={F_exit_mp_inf2:+.3f}) eps0*a^2*E_air^2")
    print(f"[1c] Rigid-flat-interface min barrier Delta G_pinch = {min_bar_pinch:.2f} sigma_LG*a^2 ({min_bar_pinch*kT_per_unit:.0f} kT) at E={E_min_bar_pinch:.1f} E_men")
    print(f"[1c] Rigid-flat-interface min barrier Delta G_esc   = {min_bar_esc:.2f} sigma_LG*a^2 ({min_bar_esc*kT_per_unit:.0f} kT) at E={E_min_bar_esc:.1f} E_men")

    # Contact-angle sensitivity check on rigid-flat-interface minimum barrier
    ca_bars = {}
    for th_c in (theta_deg - 2.9, theta_deg + 2.9, 90.0):
        ct_c = math.cos(math.radians(th_c))
        Wc_f = math.pi * (1.0 + z_fine) * (z_fine - 1.0 + 2.0 * ct_c)
        ca_bars[th_c] = float(min((Wc_f[-1] + (lam_men * m ** 2) * dF_fine[-1]) - np.min(Wc_f + (lam_men * m ** 2) * dF_fine) for m in mults))
    assert ca_bars[theta_deg - 2.9] > 2.60 and ca_bars[theta_deg + 2.9] > 2.55 and ca_bars[90.0] > 1.25
    print(f"[1c] Contact-angle sensitivity of Delta G_pinch^min: [{ca_bars[theta_deg+2.9]:.2f}, {ca_bars[theta_deg-2.9]:.2f}] sigma_LG*a^2 over 18.5+-2.9 deg (still {ca_bars[90.0]:.2f} at theta_CA=90 deg)")

    # ------------------------------------------------------------------
    # 1d. 2D Axisymmetric Non-Uniform Nozzle-Meniscus-Substrate PDE &
    #     Non-Uniform BEM / Multipole Coupling (Guymon Methods, p. 24)
    # ------------------------------------------------------------------
    print("[1d] 2D Axisymmetric Nozzle-Meniscus-Substrate PDE (R_noz=2.5 um, V0=2000 V, eps_m=2, eps_glass=4.6):")
    pde_cases = [
        ("ITO grounded, H=10, d_el=20",       dict(H_gap=10.0, t_sub=0.0,    d_el=20.0)),
        ("ITO grounded, H=10, d_el=5",        dict(H_gap=10.0, t_sub=0.0,    d_el=5.0)),
        ("ITO grounded, H=10, d_el=0 (cond)", dict(H_gap=10.0, t_sub=0.0,    d_el=0.0)),
        ("ITO grounded, H=2,  d_el=20",       dict(H_gap=2.0,  t_sub=0.0,    d_el=20.0)),
        ("ITO grounded, H=1,  d_el=20",       dict(H_gap=1.0,  t_sub=0.0,    d_el=20.0)),
        ("ITO grounded, H=50, d_el=20",       dict(H_gap=50.0, t_sub=0.0,    d_el=20.0)),
        ("SiO2 2um/Si,  H=10, d_el=20",       dict(H_gap=10.0, t_sub=2.0,    eps_sub=3.9, d_el=20.0)),
        ("Glass 500um,  H=10, d_el=20",       dict(H_gap=10.0, t_sub=500.0,  d_el=20.0)),
        ("Glass 500um,  H=10, d_el=5",        dict(H_gap=10.0, t_sub=500.0,  d_el=5.0)),
        ("Glass 1000um, H=20, d_el=50",       dict(H_gap=20.0, t_sub=1000.0, d_el=50.0)),
        ("Glass 1000um, H=20, d_el=500",      dict(H_gap=20.0, t_sub=1000.0, d_el=500.0)),
        ("Wide taper 30deg w=2, H=10, d=20",  dict(H_gap=10.0, t_sub=0.0,    d_el=20.0, alpha_deg=30.0, w_tip=2.0)),
    ]
    etas_pde = []
    for name, kw in pde_cases:
        res = solve_nozzle_axisymmetric(**kw)
        etas_pde.append(res["eta"])
        if kw["d_el"] > 0.0:
            assert abs(res["ratio_E"] - 2.0) < 1e-3
            # Verify Maxwell continuity dEz/dz(0+) = dEz/dz(0-)
            assert abs(res["dEz_dz_p"] - res["dEz_dz_m"]) / max(abs(res["dEz_dz_p"]), 0.01) < 0.01
            print(
                f"     {name:34s}: E_air={res['E_air_0']:7.2f} MV/m | L_E={res['L_E_um']:6.1f} um | "
                f"eta={res['eta']:+.5f} | gradE2+={res['gradE2_air']:+.2e} V^2/m^3 | E(0.9R)={res['E_r90']:6.2f}"
            )
        else:
            # Flat equipotential meniscus has E_r(r,0+)=0 identically => dEz/dz(r,0+)=0 analytically!
            assert abs(res["eta"]) < 1e-4
            print(
                f"     {name:34s}: E_air={res['E_air_0']:7.2f} MV/m | L_E=   inf um | "
                f"eta= 0 (exact; num {res['eta']:+.1e}) | gradE2+= 0 (exact) | E(0.9R)={res['E_r90']:6.2f}"
            )

    assert max(abs(e) for e in etas_pde) < 0.005  # Local uniform-field approx holds to < 0.5% on axis!

    # Mesh refinement & domain-size convergence for representative Glass 500um, H=10, d_el=20
    r1 = solve_nozzle_axisymmetric(H_gap=10.0, t_sub=500.0, d_el=20.0, refine=1)
    r2 = solve_nozzle_axisymmetric(H_gap=10.0, t_sub=500.0, d_el=20.0, refine=2)
    r_big = solve_nozzle_axisymmetric(H_gap=10.0, t_sub=500.0, d_el=20.0, R_max=3060.0, Z_top=-800.0, refine=1)
    err_mesh_E = abs(r1["E_air_0"] - r2["E_air_0"]) / r2["E_air_0"]
    err_mesh_g = abs(r1["dEz_dz_p"] - r2["dEz_dz_p"]) / abs(r2["dEz_dz_p"])
    err_box_E = abs(r1["E_air_0"] - r_big["E_air_0"]) / r_big["E_air_0"]
    err_box_eta = abs(r1["eta"] - r_big["eta"]) / abs(r_big["eta"])
    assert err_mesh_E < 1e-2 and err_mesh_g < 1.5e-2
    assert err_box_E < 1e-2 and err_box_eta < 2e-2
    print(f"[1d] PDE mesh & box convergence (Glass 500um): ref1 vs ref2 E_air={r2['E_air_0']:.2f} (diff {err_mesh_E:.2e}), dE/dz+={r2['dEz_dz_p']:+.3f} (diff {err_mesh_g:.2e}); 2x-box diff E={err_box_E:.2e}, eta={err_box_eta:.2e}")

    # Off-axis radial profile across flat meniscus r in [0, 0.95*R_noz]
    r_g, z_g, phi_g, j0_g = r2["r"], r2["z"], r2["phi"], r2["j0"]
    dz0 = z_g[j0_g + 1] - z_g[j0_g]
    dz1 = z_g[j0_g + 2] - z_g[j0_g + 1]
    Ez0 = -(phi_g[:, j0_g + 1] - phi_g[:, j0_g]) / dz0
    Ez1 = -(phi_g[:, j0_g + 2] - phi_g[:, j0_g + 1]) / dz1
    dEz_r = (Ez1 - Ez0) / (0.5 * (dz0 + dz1))
    i85 = int(np.argmin(np.abs(r_g - 0.85 * 2.5)))
    i95 = int(np.argmin(np.abs(r_g - 0.95 * 2.5)))
    eta_r85 = 0.036 * dEz_r[i85] / Ez0[i85]
    eta_r95 = 0.036 * dEz_r[i95] / Ez0[i95]
    assert abs(eta_r85) < 0.006
    assert abs(eta_r95) < 0.025
    print(f"[1d] Off-axis radial check (Glass 500um, H=10, d_el=20): r/R=0.85 -> eta_z={eta_r85:+.5f}; r/R=0.95 (127 nm from wall) -> eta_z={eta_r95:+.5f}")

    # Benchmark non-uniform BEM against exact dipole+quadrupole analytical solution & exact non-uniform multipole
    bem_nu_air = solve_bem_sphere_interface(2.0, eps_p=eps_p, eps_m=1.0, eta=-0.05, n_sph=120)
    an_nu_air = -2.0 * math.pi * ((eps_p - 1.0) / (eps_p + 2.0)) * ((1.0 - 0.10) ** 2) - math.pi * ((eps_p - 1.0) / (2.0 * eps_p + 3.0)) * (0.05 ** 2)
    err_nu_air = abs(bem_nu_air - an_nu_air) / abs(an_nu_air)
    assert err_nu_air < 3e-3

    err_nu_p1_max = 0.0
    err_nu_m1_max = 0.0
    for eta_bm in (-0.05, +0.05, +0.15):
        bp = solve_bem_sphere_interface(+1.0, eps_p=eps_p, eps_m=eps_m, eta=eta_bm, n_sph=140, n_int=80)
        mp_p = exact_multipole_halfspace(+1.0, eps_p, eps_m, mode="normal", eta=eta_bm, L=65)
        bm = solve_bem_sphere_interface(-1.0, eps_p=eps_p, eps_m=eps_m, eta=eta_bm, n_sph=140, n_int=80)
        mp_m = exact_multipole_halfspace(-1.0, eps_p, eps_m, mode="normal", eta=eta_bm, L=65)
        ep = abs(bp - mp_p) / abs(mp_p)
        em = abs(bm - mp_m) / abs(mp_m)
        err_nu_p1_max = max(err_nu_p1_max, ep)
        err_nu_m1_max = max(err_nu_m1_max, em)
        if abs(eta_bm - (-0.05)) < 1e-9:
            err_nu_p1 = ep
            err_nu_m1 = em
    assert err_nu_p1_max < 1e-3 and err_nu_m1_max < 1e-3
    print(f"[1d] Non-uniform BEM benchmarks: homog air err={err_nu_air:.2e}; vs multipole over eta in [-0.05,+0.15]: z=-a max err={err_nu_m1_max:.2e} ({err_nu_m1:.2e} at -0.05), z=+a max err={err_nu_p1_max:.2e} ({err_nu_p1:.2e} at -0.05)")

    # Non-uniform BEM & conducting-limit multipole sweep across eta (same (140,80) mesh as 1b-II!)
    print("[1d] Non-uniform field impact on barrier work W_bar, exit force F(+a), and E_pinch/E_men:")
    W0_92 = dF_zeq_bem - dF_p1_92_mp
    for eta_t in (-0.05, -0.005, -0.001, 0.0, +0.005, +0.025, +0.05, +0.15):
        f_zeq_nu = dF_zeq_bem if eta_t == 0.0 else solve_bem_sphere_interface(z_eq, eps_p=eps_p, eps_m=eps_m, eta=eta_t, n_sph=140, n_int=80)
        f_p1_nu_mp = exact_multipole_halfspace(+1.0, eps_p, eps_m, mode="normal", eta=eta_t, L=65)
        f_p1p_nu_mp = exact_multipole_halfspace(+1.001, eps_p, eps_m, mode="normal", eta=eta_t, L=65)
        W_92 = f_zeq_nu - f_p1_nu_mp
        F_exit_92 = -(f_p1p_nu_mp - f_p1_nu_mp) / 0.001
        E_rat_92 = math.sqrt(dW_cap_bar / (W_92 * EPS0 * a_exp ** 3)) / E_meniscus

        fm1_c = exact_multipole_halfspace(-1.0, 1e12, eps_m, mode="normal", eta=eta_t, L=75)
        fp1_c = exact_multipole_halfspace(+1.0, 1e12, eps_m, mode="normal", eta=eta_t, L=75)
        fp1p_c = exact_multipole_halfspace(+1.001, 1e12, eps_m, mode="normal", eta=eta_t, L=75)
        W_c = fm1_c - fp1_c
        F_exit_c = -(fp1p_c - fp1_c) / 0.001
        E_rat_c = math.sqrt(dW_cap_bar / (W_c * EPS0 * a_exp ** 3)) / E_meniscus

        if abs(eta_t - (-0.005)) < 1e-9:
            assert abs((W_92 - W0_92) / W0_92) < 0.026
            assert F_exit_92 < -1.20 and F_exit_c < -2.60
        if abs(eta_t - 0.005) < 1e-9:
            assert abs((W_92 - W0_92) / W0_92) < 0.026
            assert F_exit_92 < -1.10 and F_exit_c < -2.50

        print(
            f"     eta={eta_t:+.4f}: (9,2) W={W_92:.4f} ({(W_92/W0_92-1)*100:+5.1f}%), F(+a+)={F_exit_92:+.3f}, E/E_men={E_rat_92:.3f} | "
            f"(inf,2) W={W_c:.4f}, F(+a+)={F_exit_c:+.3f}, E/E_men={E_rat_c:.3f}"
        )

    # Exact critical positive gradient eta_crit where F(+a+) = 0
    def _F_exit_mp(ep, e, L=65):
        return -(exact_multipole_halfspace(1.001, ep, eps_m, mode="normal", eta=e, L=L)
                 - exact_multipole_halfspace(1.0, ep, eps_m, mode="normal", eta=e, L=L)) / 0.001

    eta_crit_92 = brentq(lambda e: _F_exit_mp(eps_p, e, L=60), 0.0, 0.3)
    eta_crit_inf2 = brentq(lambda e: _F_exit_mp(1e12, e, L=75), 0.0, 0.4)
    assert abs(eta_crit_92 - 0.1211) < 0.002
    assert abs(eta_crit_inf2 - 0.1880) < 0.003
    print(f"[1d] Critical POSITIVE gradient to cancel image pull-back F(+a+)=0:")
    print(f"     Dielectric (9,2):   eta_crit = +{eta_crit_92:.4f} -> L_E <= {36.0/eta_crit_92:.1f} nm (vs R_noz = 2500 nm)")
    print(f"     Conducting (inf,2): eta_crit = +{eta_crit_inf2:.4f} -> L_E <= {36.0/eta_crit_inf2:.1f} nm (vs R_noz = 2500 nm)")

    # Confirm strictly positive min barrier Delta G_pinch at realistic PDE non-uniform gradients
    zs_nu = np.array([-1.0, z_eq, -0.5, 0.0, 0.50, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.00])
    for eta_check in (-0.0045, +0.0012):
        dFs_nu = np.array([solve_bem_sphere_interface(float(zc), eps_p=eps_p, eps_m=eps_m, eta=eta_check, n_sph=120, n_int=70) for zc in zs_nu])
        cs_nu = CubicSpline(zs_nu, dFs_nu)
        dF_nu_f = cs_nu(z_fine)
        bars_nu = [float((W_cap_fine[-1] + (lam_men * m ** 2) * dF_nu_f[-1]) - np.min(W_cap_fine + (lam_men * m ** 2) * dF_nu_f)) for m in mults]
        mb_nu = float(np.min(bars_nu))
        em_nu = float(mults[int(np.argmin(bars_nu))])
        assert mb_nu > 2.50
        print(f"[1d] Non-uniform BEM min barrier (eta={eta_check:+.4f}): Delta G_pinch^min = {mb_nu:.2f} sigma_LG*a^2 ({mb_nu*kT_per_unit:.0f} kT) at E={em_nu:.1f} E_men")

    # ------------------------------------------------------------------
    # 1e. Auxiliary planar-model checks (permanent dipole, Lebedev-Skalskaya, air drag)
    # ------------------------------------------------------------------
    Eg_CdS_V = 2.42
    mu_max_screened = 2.0 * math.pi * EPS0 * (a_exp ** 2) * Eg_CdS_V
    dU_perm_upper = mu_max_screened * E_meniscus
    assert dW_cap_bar / dU_perm_upper > 23.0

    c_LS = float(zeta(3)) + 1.0 / 6.0
    E_LS = math.sqrt(F_detach_exp / (c_LS * 4.0 * math.pi * EPS0 * a_exp ** 2))
    Q_LS_e = (math.pi ** 2 / 6.0) * 4.0 * math.pi * EPS0 * (a_exp ** 2) * E_LS / E_CHARGE
    assert E_LS / E_Taylor > 2.4

    eta_air = 1.983e-5
    lam_air = 68e-9
    Kn = lam_air / a_exp
    Cc = 1.0 + Kn * (1.252 + 0.399 * math.exp(-1.1 / Kn))
    gamma_drag = 6.0 * math.pi * eta_air * a_exp / Cc
    rho_CdS = 4820.0
    m_qd = (4.0 / 3.0) * math.pi * (a_exp ** 3) * rho_CdS
    tau_p = m_qd / gamma_drag
    E_air_typ = 10e6
    F_dep_up_air = 2.0 * math.pi * EPS0 * (a_exp ** 3) * ((eps_p - 1.0) / (eps_p + 2.0)) * (2.0 * E_air_typ ** 2 / R_noz)
    ratio_dep_grav = F_dep_up_air / (m_qd * G_ACCEL)
    dU_at_Taylor = 2.0 * math.pi * EPS0 * (a_exp ** 3) * K_norm_cdS * (E_Taylor ** 2)
    v0_max = math.sqrt(2.0 * dU_at_Taylor / m_qd)
    L_stop = v0_max * tau_p
    assert ratio_dep_grav > 1e4
    assert L_stop < 1.0e-6

    print(f"[1e] Bandgap-screened perm. dipole work upper bound at E_meniscus = {dU_perm_upper:.2e} J ({dW_cap_bar/dU_perm_upper:.1f}x below dW_cap)")
    print(f"[1e] Lebedev-Skalskaya contact-charged E_LS = {E_LS/1e6:.1f} MV/m = {E_LS/E_Taylor:.2f} x E_Taylor (Q = {Q_LS_e:.0f} e)")
    print(f"[1e] In-flight upward DEP / gravity at 10 MV/m = {ratio_dep_grav:.1e}x")
    print(f"[1e] Cunningham-Stokes tau_p = {tau_p*1e9:.1f} ns; max neutral ballistic L_stop = {L_stop*1e9:.0f} nm << 10 um\n")


# ==============================================================================
# TEST SUITE 2: BROADBAND BIEXCITON-PURCELL PURITY CEILING & INDEPENDENT TESTS
# ==============================================================================
def g2_single_purcell(g2_0, QY_0X, F_tot, rho=1.0):
    """Exact broadband equal-LDOS single-CQD g^(2)(0) under total LDOS F_tot and signal fraction rho."""
    g2_pure = g2_0 * (1.0 + (F_tot - 1.0) * QY_0X) / (1.0 + (F_tot - 1.0) * g2_0 * QY_0X)
    return 1.0 - (rho ** 2) * (1.0 - g2_pure)


def g2_from_rate_ratio(g2_0, R_X, rho=1.0):
    """QY_{0X}-free observable lifetime-ratio form under equal broadband LDOS (R_X = tau_{0X}/tau_X)."""
    g2_pure = g2_0 * R_X / (1.0 + (R_X - 1.0) * g2_0)
    return 1.0 - (rho ** 2) * (1.0 - g2_pure)


def g2_unequal_ldos(g2_0, QY_0X, F_r_X, F_tot_X, F_r_XX, F_tot_XX, rho=1.0):
    """Generalized unequal-LDOS broadband formula when X and XX see distinct (F_r, F_tot)."""
    g2_pure = (F_r_XX / F_r_X) * g2_0 * (1.0 + (F_tot_X - 1.0) * QY_0X) / (1.0 + (F_tot_XX - 1.0) * g2_0 * QY_0X)
    return 1.0 - (rho ** 2) * (1.0 - g2_pure)


def F_tot_ceiling(g2_0, QY_0X, rho=1.0):
    """Exact critical total broadband Purcell factor F_tot^* where g^(2)_1(0; F_tot, rho) = 0.5."""
    return 1.0 + (2.0 * (rho ** 2) * (1.0 - g2_0) - 1.0) / (QY_0X * g2_0)


def R_X_ceiling(g2_0, rho=1.0):
    """QY_{0X}-free critical exciton lifetime-shortening ratio R_X^* = tau_{0X}/tau_X where g^(2)_1(0) = 0.5."""
    return 1.0 + (2.0 * (rho ** 2) * (1.0 - g2_0) - 1.0) / g2_0


def verify_result_2():
    print("=" * 78)
    print("RESULT 2: BROADBAND BIEXCITON-PURCELL PURITY CEILING & INDEPENDENT TESTS")
    print("=" * 78)

    # 1. Exact analytical identities & two-environment group invariance
    for g2_0 in (0.04, 0.08, 0.20, 0.30, 0.33, 0.38):
        for QY_0X in (0.22, 0.28, 0.55, 0.60, 0.80):
            for rho in (1.0, 0.90):
                Fs = F_tot_ceiling(g2_0, QY_0X, rho=rho)
                Rs = R_X_ceiling(g2_0, rho=rho)
                assert math.isclose(1.0 + (Fs - 1.0) * QY_0X, Rs, rel_tol=1e-12)
                if Fs > 1.0:
                    assert math.isclose(g2_single_purcell(g2_0, QY_0X, Fs, rho=rho), 0.5, abs_tol=1e-12)
                    assert math.isclose(g2_from_rate_ratio(g2_0, Rs, rho=rho), 0.5, abs_tol=1e-12)

    # Group invariance & strong EM metal-quenching (F_nr >> F_r) QY_0X-cancellation check:
    # Exact when Gamma_i^r = F_r*Gamma_0i^r and Gamma_i^nr = F_nr*Gamma_0i^r + Gamma_0i^nr (intrinsic Gamma_0i^nr unchanged)
    QY0X_t, QY0XX_t = 0.35, 0.05
    F1r, F1nr, F2r, F2nr = 2.0, 1.5, 2.0, 100.0
    G1X = 1.0 + (F1r + F1nr - 1.0) * QY0X_t
    G1XX = 1.0 + (F1r + F1nr - 1.0) * QY0XX_t
    G2X = 1.0 + (F2r + F2nr - 1.0) * QY0X_t
    G2XX = 1.0 + (F2r + F2nr - 1.0) * QY0XX_t
    g1_env = (F1r * QY0XX_t / G1XX) / (F1r * QY0X_t / G1X)
    g2_env = (F2r * QY0XX_t / G2XX) / (F2r * QY0X_t / G2X)
    assert math.isclose(g2_env, g2_from_rate_ratio(g1_env, G2X / G1X), rel_tol=1e-13)
    # Contrast: non-LDOS quenching (multiplying intrinsic Gamma_0i^nr by c_nr != 1) breaks QY_0X cancellation!
    c_nr_nl = 5.0
    RX_nl = 10.0 * QY0X_t + c_nr_nl * (1.0 - QY0X_t)
    RXX_nl = 10.0 * QY0XX_t + c_nr_nl * (1.0 - QY0XX_t)
    g2_nl_exact = (QY0XX_t / QY0X_t) * (RX_nl / RXX_nl)
    assert abs(g2_nl_exact - g2_from_rate_ratio(QY0XX_t / QY0X_t, RX_nl)) > 0.25
    print(f"[2] Analytical identities, QY_0X-free R_X form (exact even at F_nr=100 >> F_r=2; broken by non-LDOS Gamma_0nr shift), & two-environment group invariance verified (1e-13)")

    # 2. Independent Test 1 (non-circular): Dhawan, Belacel et al. (arXiv:1811.11449, Fig. 4a-c)
    # Same single CdSe/CdS QD before vs after Au patch deposition (0.03 W/cm^2 pulsed 405 nm):
    # Reference (10 nm above bottom Au film): tau_X,ref = 36 ns, g2_ref(0) = 0.20 (Fig. 4b)
    # In patch antenna: tau_X,ref/tau_X,ant > 24 (1.5 ns slow IRF bound; ~120 for 0.3 ns fast IRF), g2_ant(0) = 1.0 (Fig. 4c)
    # Low-excitation check from Fig. 5c (0.8 W/cm^2, 2.5 MHz, ~1.1e5 s^-1 detected at 25% eff -> ~0.18 ph/pulse):
    # at Fig. 4c's 0.03 W/cm^2 (27x lower), antenna emits ~0.007 ph/pulse (<< 1, low-excitation regime).
    g2_ref_dh = 0.20
    RX_star_dh = R_X_ceiling(g2_ref_dh, rho=1.0)
    g2_pred_dh_24 = g2_from_rate_ratio(g2_ref_dh, 24.0)
    g2_pred_dh_120 = g2_from_rate_ratio(g2_ref_dh, 120.0)
    ppp_dh_4c = ((1.1e5 / 0.25) / 2.5e6) * (0.03 / 0.8)
    assert math.isclose(RX_star_dh, 4.0, abs_tol=1e-12)
    assert abs(g2_pred_dh_24 - 0.8571) < 1e-3
    assert abs(g2_pred_dh_120 - 0.9677) < 1e-3
    assert ppp_dh_4c < 0.01
    print(f"[2] Independent Test 1 — Dhawan et al. 1811.11449 (same single QD, patch antenna, ~{ppp_dh_4c:.3f} ph/pulse at 0.03 W/cm^2): g2_ref=0.20 -> R_X^*={RX_star_dh:.2f}; meas R_X>24 predicts g2>{g2_pred_dh_24:.3f} (0.968 at R_X=120), meas g2=1.0")

    # 3. Independent Test 2 (non-circular): Canneson et al. (arXiv:1111.3836, Table 1 & Fig. 3)
    # Thick-shell CdSe/CdS NCs on random Au film (10x below saturation, mu=0.105, verified NO excitation enhancement at 485 nm):
    # Reference on glass: tau_ref = 75 ns, strong antibunching
    # NC_SLOW: tau_b = 5.49 ns -> R_X = 13.66 (paper: F_P=14), antibunching 64% -> g2(0) = 0.36 (< 0.5)
    # NC_FAST: tau_b = 1.28 ns -> R_X = 58.59 (paper: F_P=60), zero-delay peak = side peaks -> g2(0) ~ 1.0 (> 0.5)
    RX_slow = 75.0 / 5.49
    RX_fast = 75.0 / 1.28
    g2_slow = 1.0 - 0.64
    g2_0_can = g2_slow / (RX_slow - (RX_slow - 1.0) * g2_slow)
    RX_star_can = R_X_ceiling(g2_0_can, rho=1.0)
    g2_fast_pred = g2_from_rate_ratio(g2_0_can, RX_fast)
    # Verify finite-mu (mu=0.105) pulsed Poisson correction is small (<= 0.015)
    mu_can = 0.105
    p_can = [math.exp(-mu_can) * (mu_can ** n) / math.factorial(n) for n in range(4)]
    g2_slow_pois = (2.0 * p_can[2] * g2_slow + 2.0 * p_can[3] * (2.0 * g2_slow + g2_slow ** 2)) / ((p_can[1] + p_can[2] * (1.0 + g2_slow) + p_can[3] * (1.0 + 2.0 * g2_slow)) ** 2)
    assert abs(g2_slow_pois - g2_slow) < 0.016
    assert abs(RX_slow - 13.66) < 0.02
    assert abs(RX_fast - 58.59) < 0.02
    assert RX_slow < RX_star_can < RX_fast
    assert abs(g2_0_can - 0.0395) < 0.001
    assert abs(RX_star_can - 24.29) < 0.05
    assert abs(g2_fast_pred - 0.707) < 0.005
    print(f"[2] Independent Test 2 — Canneson et al. 1111.3836 (random Au film, no exc. enh., finite-mu shift {g2_slow_pois-g2_slow:+.3f}): NC_SLOW R_X={RX_slow:.2f}, g2=0.36 -> implied g2_0={g2_0_can:.4f}, R_X^*={RX_star_can:.2f} < NC_FAST R_X={RX_fast:.2f} -> pred g2={g2_fast_pred:.3f} (>0.5; meas ~1.0)")

    # 4. Explicit Withdrawal & Audit of Matsuzaki et al. (arXiv:1608.07843, Table 1)
    # Table 1 extracted chi_r, chi_nr FROM measured QY_X=60% and QY_XX=71% (itself from g2(0)=1.18 in Fig. 3g),
    # so recovering 60% and 71% is circular; moreover F_tot^X = 178 != F_tot^XX = 126 violates equal-LDOS!
    QY0X_mat, QY0XX_mat = 0.22, 0.065
    g2_0_mat = QY0XX_mat / QY0X_mat
    g2_mat_eq = g2_single_purcell(g2_0_mat, QY0X_mat, 178.0)
    g2_mat_uneq = g2_unequal_ldos(g2_0_mat, QY0X_mat, 109.0, 178.0, 100.0, 126.0)
    assert g2_mat_eq < 1.0 and abs(g2_mat_eq - 0.944) < 0.005
    assert abs(g2_mat_uneq - 1.186) < 0.01  # Matches Fig. 3g's 1.18 ONLY tautologically via unequal F_tot^X=178 != F_tot^XX=126
    print(f"[2] Matsuzaki 1608.07843 Table 1 validation WITHDRAWN (circular + unequal F_tot^X=178 != F_tot^XX=126): equal-LDOS gives {g2_mat_eq:.3f} < 1 vs Fig. 3g meas g2(0)=1.18 (>1; tautological unequal-F gives {g2_mat_uneq:.3f})")

    # 5. Ceiling evaluations & unequal-LDOS audit on Abudayyeh benchmarks + Eich SBR
    QY0X_giant, QY0XX_giant = 0.55, 0.21
    g2_0_giant = QY0XX_giant / QY0X_giant
    Fs_giant = F_tot_ceiling(g2_0_giant, QY0X_giant)
    Rs_giant = R_X_ceiling(g2_0_giant)
    assert abs(Fs_giant - 2.126) < 0.01
    assert abs(Rs_giant - 1.619) < 0.01

    QY0X_thin, QY0XX_thin = 0.28, 0.023
    g2_0_thin = QY0XX_thin / QY0X_thin
    Fs_thin = F_tot_ceiling(g2_0_thin, QY0X_thin)
    Rs_thin = R_X_ceiling(g2_0_thin)
    RX_ab = 20.0 / 1.08
    RXX_ab_meas = 1.7 / 0.159
    RXX_ab_eq = 1.0 + (RX_ab - 1.0) * g2_0_thin
    g2_ab_eq = g2_from_rate_ratio(g2_0_thin, RX_ab)
    assert abs(Fs_thin - 37.34) < 0.05
    assert abs(Rs_thin - 11.17) < 0.05
    assert abs(RXX_ab_eq - 2.44) < 0.02
    assert abs(RXX_ab_meas - 10.69) < 0.02
    assert abs(g2_ab_eq - 0.624) < 0.005

    rho_eich = math.sqrt((1.0 - 0.43) / (1.0 - 0.04))
    assert abs(rho_eich - 0.7706) < 0.001
    assert math.isclose(g2_single_purcell(0.04, 0.50, 1.0, rho=rho_eich), 0.43, abs_tol=1e-12)

    print(f"[2] Abudayyeh 2005.11548 (giant QDs ceiling): F_tot^*={Fs_giant:.2f}, R_X^*={Rs_giant:.2f} (g2_0=0.382, QY_0X=0.55)")
    print(f"[2] Abudayyeh 2010.15016 (thin QDs ceiling & audit): F_tot^*={Fs_thin:.2f}, R_X^*={Rs_thin:.2f}; meas R_X={RX_ab:.2f} -> equal-LDOS R_XX={RXX_ab_eq:.2f} (vs meas {RXX_ab_meas:.2f}, unequal XX loss) & g2={g2_ab_eq:.3f} (vs Table 1 QY_XX/QY_X=0.388)")

    # 6. Guymon narrowband SiN cavity audit & forward broadband plasmonic forecast
    gam_em_meV = (HC_EV_NM / (624.0 ** 2)) * 21.4 * 1e3
    kappa_cav_meV = (HC_EV_NM / 614.0) / 12500.0 * 1e3
    assert abs(gam_em_meV - 68.14) < 0.1
    assert abs(kappa_cav_meV - 0.1615) < 0.002

    g2_guymon_bare = 0.33
    g2_at_FP126 = g2_single_purcell(g2_guymon_bare, 0.60, 1.26)
    rho_bg_only_044 = math.sqrt((1.0 - 0.44) / (1.0 - g2_guymon_bare))
    assert abs(g2_at_FP126 - 0.363) < 0.005
    assert abs(rho_bg_only_044 - 0.914) < 0.005

    Fs_q4 = F_tot_ceiling(g2_guymon_bare, 0.40)
    Fs_q6 = F_tot_ceiling(g2_guymon_bare, 0.60)
    Fs_q8 = F_tot_ceiling(g2_guymon_bare, 0.80)
    Rs_guymon = R_X_ceiling(g2_guymon_bare)
    g2_guymon_F10 = g2_single_purcell(g2_guymon_bare, 0.60, 10.0)
    g2_guymon_F20 = g2_single_purcell(g2_guymon_bare, 0.60, 20.0)
    assert abs(Fs_q6 - 2.717) < 0.01
    assert abs(Rs_guymon - 2.030) < 0.01

    pol_ratio_jiang = (36.0 / 5.5) ** 3
    pol_ratio_qin = (36.0 / 7.5) ** 3
    assert pol_ratio_jiang > 280.0 and pol_ratio_qin > 110.0

    print(f"[2] Guymon 2501.04177 narrowband SiN audit: kappa={kappa_cav_meV:.3f} meV (Q=12,500) << gamma_em={gam_em_meV:.1f} meV ({gam_em_meV/kappa_cav_meV:.0f}x); F_P=1.26 -> g2={g2_at_FP126:.3f}; 8.6% bg (rho={rho_bg_only_044:.3f}) gives 0.44")
    print(f"[2] Guymon colossal QDs on BROADBAND plasmonics (forward prediction): R_X^*={Rs_guymon:.2f}, F_tot^*={Fs_q6:.2f} (QY_0X=0.6; [{Fs_q8:.2f}, {Fs_q4:.2f}] for 0.8..0.4); g2(10,20)={g2_guymon_F10:.3f}, {g2_guymon_F20:.3f}")
    print(f"[2] Polarizability drop (36 nm -> 5.5 nm / 7.5 nm): {pol_ratio_jiang:.1f}x / {pol_ratio_qin:.1f}x\n")


# ==============================================================================
# TEST SUITE 3: YIELD AUDIT, MODEL-DEPENDENT CLUSTER ESTIMATES, & ALIGNMENT SWEEP
# ==============================================================================
def verify_result_3():
    print("=" * 78)
    print("RESULT 3: YIELD AUDIT (2501.04177), CLUSTER ESTIMATES (2510.27531), & ALIGNMENT")
    print("=" * 78)

    empty_per_row = [1, 2, 4, 1, 1, 1, 3, 4, 4, 3]
    N_total = 100
    N_empty = sum(empty_per_row)
    N_occ = N_total - N_empty
    N_flm = 69
    N_dark_single = 7
    assert N_empty == 24 and N_occ == 76 and N_flm + N_dark_single == N_occ

    N_single_phys = 47
    Y1_cond = N_single_phys / N_occ
    Y1_uncond_phys = N_single_phys / N_total
    Y1_uncond_emissive = (N_single_phys - N_dark_single) / N_total

    pois_max = math.exp(-1.0)
    lam0 = -math.log(N_empty / N_total)
    P1_pois_uncond = lam0 * math.exp(-lam0)
    P1_pois_cond = P1_pois_uncond / (1.0 - math.exp(-lam0))
    Pge4_pois_cond = (1.0 - math.exp(-lam0) * (1.0 + lam0 + 0.5 * lam0 ** 2 + lam0 ** 3 / 6.0)) / (1.0 - math.exp(-lam0))

    p_cond_vs_ztp = binomtest(N_single_phys, N_occ, P1_pois_cond, alternative="greater").pvalue
    p_phys_vs_einv = binomtest(N_single_phys, N_total, pois_max, alternative="greater").pvalue
    p_emis_vs_einv = binomtest(N_single_phys - N_dark_single, N_total, pois_max, alternative="greater").pvalue
    assert p_cond_vs_ztp < 0.005 and p_phys_vs_einv < 0.025 and p_emis_vs_einv > 0.20

    print(f"[3a] Extended Data 1 empty panels = {N_empty}/100 -> occupied = {N_occ}/100 (matches 69 FLM + 7 dark = 76)")
    print(f"[3a] Conditional Y1 (Fig. 3b)     = {N_single_phys}/{N_occ} = {Y1_cond*100:.2f}% (vs ZTP {P1_pois_cond*100:.2f}%, p={p_cond_vs_ztp:.4f})")
    print(f"[3a] Unconditional physical Y1    = {Y1_uncond_phys*100:.1f}% (vs 1/e={pois_max*100:.2f}%, p={p_phys_vs_einv:.4f})")
    print(f"[3a] Unconditional emissive Y1    = {Y1_uncond_emissive*100:.1f}% (vs 1/e={pois_max*100:.2f}%, p={p_emis_vs_einv:.4f}, NOT > 1/e)")
    print(f"[3a] ZTP expected P(n>=4|n>=1)    = {Pge4_pois_cond*100:.2f}% (heavy cluster tail in Fig. 3b is ~13%)")

    counts_sol = np.array([6.0, 8.0, 4.0])
    Ns = np.array([1.0, 2.0, 3.0])
    p_sol = counts_sol / np.sum(counts_sol)
    ci_sol = binomtest(6, 18).proportion_ci(confidence_level=0.95, method="exact")
    assert abs(p_sol[0] - 1.0 / 3.0) < 1e-12

    print(f"[3b] Qin 2510.27531 Fig. S4b solution monomer fraction = 6/18 = {p_sol[0]*100:.1f}% (95% exact CI [{ci_sol.low*100:.1f}%, {ci_sol.high*100:.1f}%])")
    print("[3b] Model-dependent kinetic flux estimates p_cap(1) ~ p_sol(N)*N^beta (depends on assumed transport law):")
    for label, beta_exp in [
        ("Pure Brownian diffusion (D ~ N^(-1/3))", -1.0 / 3.0),
        ("Concentration-only (beta = 0)", 0.0),
        ("Intermediate drift-diffusion (beta = 1/3)", 1.0 / 3.0),
        ("Drift-dominated chain cluster (beta = 1/2)", 0.5),
        ("Drift-dominated compact cluster (beta = 2/3)", 2.0 / 3.0),
    ]:
        w = p_sol * (Ns ** beta_exp)
        pc = w / np.sum(w)
        print(f"       {label:46s}: monomer = {pc[0]*100:5.1f}% (multi-QD = {(1-pc[0])*100:5.1f}%)")
        if math.isclose(beta_exp, 2.0 / 3.0):
            assert abs(pc[0] - 0.2221) < 0.001
        if math.isclose(beta_exp, 0.5):
            assert abs(pc[0] - 0.2478) < 0.001

    print("[3b] Model-dependent Boltzmann equilibrium estimates p_eq(1) ~ p_sol(N)*exp(N*U_1/kT) (depends on assumed U_1):")
    for U1 in (0.5, 1.0, 2.0, 3.0, 5.0):
        w = p_sol * np.exp(U1 * Ns)
        pc = w / np.sum(w)
        print(f"       U_1 = {U1:3.1f} kT: monomer = {pc[0]*100:6.2f}% (multi-QD = {(1-pc[0])*100:6.2f}%)")
        if math.isclose(U1, 3.0):
            assert abs(pc[0] - 0.00338) < 0.0002

    g1_meas, g2_meas, g3_meas = 72.4, 101.4, 123.0
    assert abs(g2_meas / (g1_meas * math.sqrt(2.0)) - 1.0) < 0.02
    assert abs(g3_meas / (g1_meas * math.sqrt(3.0)) - 1.0) < 0.03
    print(f"[3b] Tavis-Cummings check: g2/(g1*sqrt2)={g2_meas/(g1_meas*math.sqrt(2)):.3f}, g3/(g1*sqrt3)={g3_meas/(g1_meas*math.sqrt(3)):.3f}\n")

    print("[3c] Parametric spatial capture sensitivity P(||Delta r|| <= r_tol) = 1 - exp(-r_tol^2/(2*sigma_r^2)):")
    print("     (Swept over ASSUMED isotropic Gaussian RMS sigma_r; 100 nm is stage step size, NOT measured sigma_r)")
    for sig_nm, note in [
        (10.0, "High-precision target"),
        (15.0, "Plasmonic-compatible target"),
        (25.0, "Moderate placement RMS"),
        (50.0, "PhC-scale placement RMS"),
        (100.0, "Illustrative = Guymon stage step (NOT measured)"),
        (300.0, "Measured DPN radius (Abudayyeh 2005.11548)"),
    ]:
        p_wg = 1.0 - math.exp(-(175.0 ** 2) / (2.0 * sig_nm ** 2))
        p_phc = 1.0 - math.exp(-(50.0 ** 2) / (2.0 * sig_nm ** 2))
        p_pl = 1.0 - math.exp(-(15.0 ** 2) / (2.0 * sig_nm ** 2))
        print(f"  sigma_r = {sig_nm:5.1f} nm ({note:47s}): WG(175nm)={p_wg*100:5.1f}% | PhC(50nm)={p_phc*100:5.1f}% | Plasmonic(15nm)={p_pl*100:5.1f}%")

    sig_50pct_pl = 15.0 / math.sqrt(-2.0 * math.log(0.5))
    assert abs(sig_50pct_pl - 12.74) < 0.02
    print(f"  -> Exact RMS requirement for >= 50% spatial capture onto r_tol=15 nm hotspot: sigma_r <= {sig_50pct_pl:.2f} nm\n")


def main():
    t0 = time.time()
    verify_result_1()
    verify_result_2()
    verify_result_3()
    print(f"ALL VERIFICATIONS AND ASSERTIONS PASSED. (Runtime: {time.time() - t0:.2f} s)")


if __name__ == "__main__":
    main()
