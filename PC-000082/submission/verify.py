#!/usr/bin/env python3
"""
Verification script for PC-000082 (Revision Round 2):
"Origin of the Magnetic Flux in Magnetically Arrested Black-Hole Accretion:
2D/3D Finite-Thickness Flux-Transport Bounds, In-Situ MRI Dynamo Closures,
and Radiation-Battery Limits"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no network access).
Reproduces every analytical identity, 2D wedge Sturm-Liouville eigenvalue,
3D finite-thickness slab and zero-thickness thin-sheet Biot-Savart BVP solution,
unclipped wind-BVP audit, 3-run arXiv:2610.37758 dynamo calibration,
consistent-f_vert timescale, PR battery bound, and astrophysical benchmark number
reported in SOLUTION.md, asserting all quantitative claims. Exits 0 on success.
"""

import time
import numpy as np
from scipy.special import gamma, hyp2f1, ellipk, ellipe, erf, j0, j1, jv, jn_zeros
from scipy.optimize import brentq, root
from scipy.integrate import quad, solve_ivp

# ---------------------------------------------------------------------------
# Fundamental constants (Gaussian cgs, CODATA 2018; sigma_T derived from r_e)
# ---------------------------------------------------------------------------
G_CGS = 6.67430e-8
C_CGS = 2.99792458e10
M_SUN = 1.98847e33
M_P = 1.67262192369e-24
M_E = 9.1093837015e-28
E_ESU = 4.80320471257e-10
R_E = E_ESU**2 / (M_E * C_CGS**2)
SIGMA_T = (8.0 * np.pi / 3.0) * R_E**2
YR_SEC = 365.25 * 86400.0
T_SALPETER = 4.5e7 * YR_SEC
T_HUBBLE = 13.8e9 * YR_SEC

PHI_MAD = 50.0        # Thick-disk MAD saturation (Gaussian units; Narayan et al. 2022)
PHI_MAD_THIN = 20.0   # Thin-disk MAD saturation adopted in arXiv:2610.37758 at h/r=0.1
PM_MAD = 3.0          # Turbulent magnetic Prandtl number nu/eta (Jacquemin-Ide+2025/26, arXiv:2510.25842)
ETA_RAD = 0.1         # Standard radiative efficiency convention for Mdot_Edd


# ---------------------------------------------------------------------------
# Core mathematical operators
# ---------------------------------------------------------------------------
def K_hankel(q):
    """Exact zero-thickness vacuum ratio (2*pi/c)*K_phi/B_z = B_R^vac(0+)/B_z for B_z ~ R^{-q}."""
    return (gamma(0.5 * (q + 1.0)) * gamma(1.0 - 0.5 * q)) / (
        gamma(0.5 * q) * gamma(0.5 * (3.0 - q))
    )


def solve_q_thin(R_eff):
    """Solve zero-thickness sheet dispersion relation K(q) = R_eff for q in (0, 2)."""
    if R_eff <= 0.0:
        return 0.0
    return brentq(lambda q: K_hankel(q) - R_eff, 1e-12, 2.0 - 1e-12, xtol=1e-14, rtol=1e-14)


def g_ext_and_deriv(q, x):
    """
    Exact exterior vacuum self-similar solution of (1-x^2) g'' + (2-q)(1-q) g = 0
    satisfying g(1) = 0, smooth for all q in (0, 2) including q = 1:
        g_ext(x)  = (1 - x^2) * 2F1(q, 3-q; 2; (1-x)/2)
        g_ext'(x) = -2 * 2F1(q-1, 2-q; 1; (1-x)/2).
    """
    z = 0.5 * (1.0 - x)
    g = (1.0 - x**2) * hyp2f1(q, 3.0 - q, 2.0, z)
    gp = -2.0 * hyp2f1(q - 1.0, 2.0 - q, 1.0, z)
    return g, gp


def ellip_comb(m):
    """
    Evaluate [(2/m - 1)*K(m) - (2/m)*E(m)] stably for all m in (0, 1),
    using the exact hypergeometric small-m series (pi/16)*m * 2F1(3/2, 3/2; 3; m)
    for m < 1e-3 to avoid catastrophic cancellation in K(m) - E(m).
    """
    m = np.asarray(m, dtype=float)
    out = np.empty_like(m)
    small = m < 1e-3
    if np.any(small):
        ms = m[small]
        out[small] = (np.pi / 16.0) * ms * (
            1.0 + 0.75 * ms + (75.0 / 128.0) * ms**2 + (245.0 / 512.0) * ms**3
        )
    big = ~small
    if np.any(big):
        mb = m[big]
        out[big] = (2.0 / mb - 1.0) * ellipk(mb) - (2.0 / mb) * ellipe(mb)
    return out


def K_thick_BS(q, h, mode="midplane"):
    """
    Self-similar dispersion ratio R = (2*pi/c)*K_phi / B_z for a 3D
    finite-thickness uniform-slab current layer |z'| <= h*R' (Cao 2011; Ma+2026),
    evaluated either at the midplane z=0 ('midplane', O(h) slope (1/2)*(2-q)*K^2)
    or vertically averaged over |z| <= h*R ('z_avg', O(h) slope (2/3)*(2-q)*K^2).
    Uses singularity-splitting quadrature around z' = z/x for 'z_avg'.
    """
    if h == 0.0:
        return K_hankel(q)
    ug, wg = np.polynomial.legendre.leggauss(20)
    u_pts, u_wts = 0.5 * (ug + 1.0), 0.5 * wg
    if mode == "z_avg":
        ug_z, wg_z = np.polynomial.legendre.leggauss(16)
        zg12, zw12 = np.polynomial.legendre.leggauss(12)
        z_pos, wz_pos = 0.5 * (zg12 + 1.0), 0.5 * zw12

    def integrand_t(t):
        x = np.exp(t)
        if mode == "midplane":
            z_rels = h * x * u_pts
            s2 = (1.0 + x)**2 + z_rels**2
            m = np.minimum(4.0 * x / s2, 1.0 - 1e-15)
            g_avg = np.sum((2.0 / np.pi) * (x / np.sqrt(s2)) * ellip_comb(m) * u_wts)
        else:
            zc = np.clip(z_pos / x, -1.0, 1.0)[:, None]
            z1 = 0.5 * (zc + 1.0) * ug_z[None, :] + 0.5 * (zc - 1.0)
            w1 = 0.25 * (zc + 1.0) * wg_z[None, :]
            z2 = 0.5 * (1.0 - zc) * ug_z[None, :] + 0.5 * (1.0 + zc)
            w2 = 0.25 * (1.0 - zc) * wg_z[None, :]
            zpr = np.concatenate([z1, z2], axis=1)
            wzp = np.concatenate([w1, w2], axis=1)
            diff = h * (z_pos[:, None] - zpr * x)
            s2 = (1.0 + x)**2 + diff**2
            m = np.minimum(4.0 * x / s2, 1.0 - 1e-15)
            g_avg = np.sum((2.0 / np.pi) * (x / np.sqrt(s2)) * ellip_comb(m) * (wz_pos[:, None] * wzp))
        return np.exp((1.0 - q) * t) * g_avg

    pts = sorted(list(set([-28.0, -5.0, -1.0, -min(0.8, 5.0 * h), 0.0, min(0.8, 5.0 * h), 1.0, 5.0, 28.0])))
    C_tot = sum(
        quad(integrand_t, a, b, epsabs=1e-10, epsrel=1e-10, limit=150)[0]
        for a, b in zip(pts[:-1], pts[1:])
        if b - a > 1e-12
    )
    C_tot += 0.5 / (q * np.sqrt(1.0 + h**2)) * np.exp(-28.0 * q)
    return 1.0 / ((2.0 - q) * C_tot)


def solve_q_3d(R_eff, h, mode="midplane"):
    """Solve K_thick_BS(q, h, mode) = R_eff for q in (0, 2)."""
    if h == 0.0 or mode == "thin":
        return solve_q_thin(R_eff)
    return brentq(lambda q: K_thick_BS(q, h, mode) - R_eff, 1e-4, 2.0 - 1e-4, xtol=1e-10, rtol=1e-10)


def R_int_2d_wedge(q, h, profile="slab"):
    """
    Solve the exact 2D axisymmetric self-similar wedge induction ODE
        (1-x^2) g'' + [(2-q)(1-q) + (2-q)*R_int*p(x)] g = 0,  g(0)=1, g'(0)=0
    matching g and g' smoothly to the exact exterior vacuum potential solution
    g_ext(x) = (1-x^2)*2F1(q, 3-q; 2; (1-x)/2).
    Returns R_int = int_0^1 Rm_r(x) dx (fundamental mode g > 0 on [0, 1)).
    """
    x0 = h / np.sqrt(1.0 + h**2)
    if profile == "surface":
        # Delta-function current sheet at x = x0: vacuum inside (0, x0) and jump at x0
        g_e, gp_e = g_ext_and_deriv(q, x0)
        sol = solve_ivp(
            lambda x, y: [y[1], -(2.0 - q) * (1.0 - q) * y[0] / (1.0 - x**2)],
            [0.0, x0], [1.0, 0.0], rtol=1e-13, atol=1e-15, method="DOP853"
        )
        g_i, gp_i = sol.y[0, -1], sol.y[1, -1]
        return -(1.0 - x0**2) / (2.0 - q) * (gp_e / g_e - gp_i / g_i)

    if profile == "gauss":
        x_cut = min(1.0 - 1e-7, 8.0 * h)
        norm = erf(x_cut / (np.sqrt(2.0) * h))
        p_func = lambda x: (np.sqrt(2.0 / np.pi) / (h * norm)) * np.exp(-0.5 * (x / h)**2)
    elif profile == "parabolic":
        x_cut = x0
        p_func = lambda x: 1.5 * (1.0 - (x / x0)**2) / x0
    else:  # uniform slab
        x_cut = x0
        p_func = lambda x: 1.0 / x0

    g_e, gp_e = g_ext_and_deriv(q, x_cut)

    def wronskian(R_int):
        def rhs(x, y):
            return [y[1], -((2.0 - q) * (1.0 - q) + (2.0 - q) * R_int * p_func(x)) * y[0] / (1.0 - x**2)]
        sol = solve_ivp(rhs, [0.0, x_cut], [1.0, 0.0], rtol=1e-13, atol=1e-15, method="DOP853")
        return sol.y[0, -1] * gp_e - sol.y[1, -1] * g_e

    R_lo, w_lo = 0.0, wronskian(0.0)
    step = max(0.35 * K_hankel(q), 0.15)
    R_hi = step
    while wronskian(R_hi) * w_lo > 0.0:
        R_lo, R_hi = R_hi, R_hi + step
    return brentq(wronskian, R_lo, R_hi, xtol=1e-12, rtol=1e-12)


def Rm_2d_slab(q, h):
    """Uniform-cone radial magnetic Reynolds number Rm_r = |v_r| r / eta for |z| <= h*R."""
    x0 = h / np.sqrt(1.0 + h**2)
    return R_int_2d_wedge(q, h, "slab") / x0


def Rm_2d_gauss(q, h):
    """
    Peak midplane radial magnetic Reynolds number Rm_0 = sup_theta Rm_r(theta) for an
    equivalent-width Gaussian profile Rm_r(x) = Rm_0 * exp(-pi * x^2 / (4 * h^2)),
    which satisfies int_0^inf exp(-pi u^2 / 4) du = 1 (matching R = Rm_0 * h at small h
    with c_struct = 2*sqrt(2)/pi) and converges to the exact spherical floor q(3-q)/(2-q)
    as h -> inf.
    """
    x_cut = min(1.0 - 1e-7, 6.0 * h)
    g_e, gp_e = g_ext_and_deriv(q, x_cut)
    c_exp = np.pi / (4.0 * h**2)

    def wronskian(Rm0):
        def rhs(x, y):
            return [y[1], -((2.0 - q) * (1.0 - q) + (2.0 - q) * Rm0 * np.exp(-c_exp * x * x)) * y[0] / (1.0 - x**2)]
        sol = solve_ivp(rhs, [0.0, x_cut], [1.0, 0.0], rtol=1e-13, atol=1e-15, method="DOP853")
        return sol.y[0, -1] * gp_e - sol.y[1, -1] * g_e

    Rm_lo, w_lo = 0.0, wronskian(0.0)
    step = max(0.5, 0.35 * K_hankel(q) / max(h, 0.05))
    Rm_hi = step
    while wronskian(Rm_hi) * w_lo > 0.0:
        Rm_lo, Rm_hi = Rm_hi, Rm_hi + step
    return brentq(wronskian, Rm_lo, Rm_hi, xtol=1e-12, rtol=1e-12)


def build_grid_and_diffs(r_in, r_out, N=180):
    """Build logarithmic radial grid and 1st-order upwind / 2nd-order centered D1 operators."""
    x_edges = np.linspace(np.log(r_in), np.log(r_out), N + 1)
    R_edges = np.exp(x_edges)
    R = np.sqrt(R_edges[:-1] * R_edges[1:])
    dR = np.diff(R_edges)
    dx = x_edges[1] - x_edges[0]

    D1_c = np.zeros((N, N))
    for i in range(1, N - 1):
        D1_c[i, i + 1] = 0.5 / dx
        D1_c[i, i - 1] = -0.5 / dx
    D1_c[0, 0], D1_c[0, 1], D1_c[0, 2] = -1.5 / dx, 2.0 / dx, -0.5 / dx
    D1_c[-1, -1], D1_c[-1, -2], D1_c[-1, -3] = 1.5 / dx, -2.0 / dx, 0.5 / dx

    D1_up = np.zeros((N, N))
    for i in range(N - 1):
        D1_up[i, i + 1] = 1.0 / dx
        D1_up[i, i] = -1.0 / dx
    D1_up[-1, -1] = 1.0 / dx
    D1_up[-1, -2] = -1.0 / dx

    return R, R_edges, dR, dx, D1_c, D1_up


def build_M_thin(R, dR):
    """Zero-thickness current-sheet Biot-Savart matrix M mapping (2*pi/c)*K_phi -> psi_d(R, 0)."""
    N = len(R)
    Ri = R[:, None]
    Rj = R[None, :]
    m = np.minimum(4.0 * Ri * Rj / (Ri + Rj)**2, 1.0 - 1e-15)
    M = (2.0 / np.pi) * (Ri * Rj / (Ri + Rj)) * ellip_comb(m) * dR[None, :]
    xg, wg = np.polynomial.legendre.leggauss(8)
    for i in range(N):
        ri, dri = R[i], dR[i]
        half = 0.5 * dri
        val = (ri * dri / np.pi) * (np.log(16.0 * ri / dri) - 1.0)
        for sign in (-1.0, 1.0):
            u = 0.5 * half * (xg + 1.0)
            wu = 0.5 * half * wg
            rp = ri + sign * u
            md = 4.0 * ri * rp / (ri + rp)**2
            G_ex = (2.0 / np.pi) * (ri * rp / (ri + rp)) * ellip_comb(md)
            G_sg = (ri / np.pi) * (np.log(8.0 * ri / u) - 2.0)
            val += np.sum((G_ex - G_sg) * wu)
        M[i, i] = val
    return M


def build_M_3d(R, R_edges, h, mode="midplane"):
    """
    3D finite-thickness uniform-slab Biot-Savart matrix M_3D mapping (2*pi/c)*K_phi
    to either midplane psi_d(R, 0) ('midplane', Cao 2011 / Ma+2026) or vertically averaged
    <psi_d(R, z)>_{|z|<=h*R} ('z_avg'), using singularity-splitting quadrature on the
    diagonal (r' split at R_i) and near-diagonal z' split at clip(z*R_i/r', -1, 1).
    """
    if h == 0.0 or mode == "thin":
        return build_M_thin(R, np.diff(R_edges))
    N = len(R)
    mid_r = 0.5 * (R_edges[:-1] + R_edges[1:])
    half_r = 0.5 * (R_edges[1:] - R_edges[:-1])
    M = np.zeros((N, N))

    if mode == "midplane":
        rg, wg = np.polynomial.legendre.leggauss(4)
        ug, wu = np.polynomial.legendre.leggauss(8)
        u_p, w_u = 0.5 * (ug + 1.0), 0.5 * wu
        rp_flat = (mid_r[:, None] + half_r[:, None] * rg[None, :]).ravel()
        wr_flat = (half_r[:, None] * wg[None, :]).ravel()
        zp_flat = h * rp_flat[:, None] * u_p[None, :]
        wt_flat = wr_flat[:, None] * w_u[None, :]
        for i in range(N):
            Ri = R[i]
            s2 = (Ri + rp_flat[:, None])**2 + zp_flat**2
            m = np.minimum(4.0 * Ri * rp_flat[:, None] / s2, 1.0 - 1e-15)
            G = (2.0 / np.pi) * (Ri * rp_flat[:, None] / np.sqrt(s2)) * ellip_comb(m)
            M[i, :] = np.sum(G * wt_flat, axis=1).reshape(N, 4).sum(axis=1)
        # Near-diagonal high-order refinement (splitting r' at R_i for i == j)
        rg2, wg2 = np.polynomial.legendre.leggauss(8)
        ug2, wu2 = np.polynomial.legendre.leggauss(16)
        u2, wu2 = 0.5 * (ug2 + 1.0), 0.5 * wu2
        for i in range(N):
            Ri = R[i]
            for j in range(max(0, i - 4), min(N, i + 5)):
                if i == j:
                    rp1 = 0.5 * (Ri - R_edges[j]) * rg2 + 0.5 * (Ri + R_edges[j])
                    wr1 = 0.5 * (Ri - R_edges[j]) * wg2
                    rp2 = 0.5 * (R_edges[j + 1] - Ri) * rg2 + 0.5 * (R_edges[j + 1] + Ri)
                    wr2 = 0.5 * (R_edges[j + 1] - Ri) * wg2
                    rp = np.concatenate([rp1, rp2])
                    wr = np.concatenate([wr1, wr2])
                else:
                    rp = mid_r[j] + half_r[j] * rg2
                    wr = half_r[j] * wg2
                zp = h * rp[:, None] * u2[None, :]
                s2 = (Ri + rp[:, None])**2 + zp**2
                m = np.minimum(4.0 * Ri * rp[:, None] / s2, 1.0 - 1e-15)
                G = (2.0 / np.pi) * (Ri * rp[:, None] / np.sqrt(s2)) * ellip_comb(m)
                M[i, j] = np.sum(G * wr[:, None] * wu2[None, :])
    else:
        # z_avg: by reflection symmetry (z, z') -> (-z, -z'), average z in [0,1], z' in [-1,1]
        zg_f, zw_f = np.polynomial.legendre.leggauss(3)
        z_f, wz_f = 0.5 * (zg_f + 1.0), 0.5 * zw_f
        zp_f, wzp_f = np.polynomial.legendre.leggauss(6)
        wzp_f = 0.5 * wzp_f
        rg_f, wg_f = np.polynomial.legendre.leggauss(2)
        rp_f = (mid_r[:, None] + half_r[:, None] * rg_f[None, :]).ravel()
        wr_f = (half_r[:, None] * wg_f[None, :]).ravel()
        for i in range(N):
            Ri = R[i]
            diff = h * (Ri * z_f[None, :, None] - rp_f[:, None, None] * zp_f[None, None, :])
            s2 = (Ri + rp_f[:, None, None])**2 + diff**2
            m = np.minimum(4.0 * Ri * rp_f[:, None, None] / s2, 1.0 - 1e-15)
            G = (2.0 / np.pi) * (Ri * rp_f[:, None, None] / np.sqrt(s2)) * ellip_comb(m)
            wt = wr_f[:, None, None] * wz_f[None, :, None] * wzp_f[None, None, :]
            M[i, :] = np.sum(G * wt, axis=(1, 2)).reshape(N, 2).sum(axis=1)
        # Near-diagonal refinement splitting r' at R_i (for i == j) and z' at clip(z*R_i/r', -1, 1)
        rg2, wg2 = np.polynomial.legendre.leggauss(6)
        zg2, zw2 = np.polynomial.legendre.leggauss(8)
        z2, wz2 = 0.5 * (zg2 + 1.0), 0.5 * zw2
        ug2, wu2 = np.polynomial.legendre.leggauss(10)
        for i in range(N):
            Ri = R[i]
            for j in range(max(0, i - 6), min(N, i + 7)):
                if i == j:
                    rp1 = 0.5 * (Ri - R_edges[j]) * rg2 + 0.5 * (Ri + R_edges[j])
                    wr1 = 0.5 * (Ri - R_edges[j]) * wg2
                    rp2 = 0.5 * (R_edges[j + 1] - Ri) * rg2 + 0.5 * (R_edges[j + 1] + Ri)
                    wr2 = 0.5 * (R_edges[j + 1] - Ri) * wg2
                    rp = np.concatenate([rp1, rp2])
                    wr = np.concatenate([wr1, wr2])
                else:
                    rp = mid_r[j] + half_r[j] * rg2
                    wr = half_r[j] * wg2
                zc = np.clip((Ri / rp[:, None]) * z2[None, :], -1.0, 1.0)[:, :, None]
                z1 = 0.5 * (zc + 1.0) * ug2[None, None, :] + 0.5 * (zc - 1.0)
                w1 = 0.25 * (zc + 1.0) * wu2[None, None, :]
                z2p = 0.5 * (1.0 - zc) * ug2[None, None, :] + 0.5 * (1.0 + zc)
                w2p = 0.25 * (1.0 - zc) * wu2[None, None, :]
                zpr = np.concatenate([z1, z2p], axis=2)
                wzp = np.concatenate([w1, w2p], axis=2)
                diff = h * (Ri * z2[None, :, None] - rp[:, None, None] * zpr)
                s2 = (Ri + rp[:, None, None])**2 + diff**2
                m = np.minimum(4.0 * Ri * rp[:, None, None] / s2, 1.0 - 1e-15)
                G = (2.0 / np.pi) * (Ri * rp[:, None, None] / np.sqrt(s2)) * ellip_comb(m)
                wt = wr[:, None, None] * wz2[None, :, None] * wzp
                M[i, j] = np.sum(G * wt)
    return M


def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-000082 VERIFICATION SUITE (REVISION ROUND 2)")
    print("=" * 78)

    # -----------------------------------------------------------------------
    # BLOCK 1: Thin-Sheet Cancellation, Exact 2D/3D Finite-Thickness Theorems,
    #          Universal Spherical Rm Floor & Non-Circular 3D Biot-Savart BVP
    # -----------------------------------------------------------------------
    print("\n[BLOCK 1] HANKEL DUALITY, 2D/3D FINITE-THICKNESS THEORY & 3D BVP")
    for q_val in [0.25, 0.50, 0.75, 1.00, 1.25, 1.50]:
        prod = K_hankel(q_val) * K_hankel(2.0 - q_val)
        assert abs(prod - 1.0) < 1e-14
    K_1 = K_hankel(1.0)
    K_54 = K_hankel(1.25)
    assert abs(K_1 - 1.0) < 1e-15 and abs(K_54 - 1.42812529) < 1e-7
    print("  Duality K(q)*K(2-q) = 1 verified to < 1e-14 on q in [0.25, 1.50].")
    print(f"  K(1) = {K_1:.8f}, K(5/4) = {K_54:.8f}")

    # 1a. Verify cancellation of -H*dB_z/dR in exterior vacuum potential field:
    #     B_R^vac(R, H) / B_z(R, 0) = K(q) - q*h + O(h^2)  [Okuzumi+14 Eqs. 6, 12, 16]
    #     In spherical coords (r, x): B_R(R, z) = B_r*sin(theta) + B_theta*cos(theta)
    #     with r = R/sin(theta), x = cos(theta) = h/sqrt(1+h^2).
    #     Using psi = r^{2-q} g_ext(x):
    #       B_r = -r^{-q} g_ext'(x),  B_theta = -(2-q) r^{-q} g_ext(x)/sin(theta),
    #       B_z(R, 0) = (2-q) R^{-q} g_ext(0).
    #     Hence B_R^vac(R, hR) / B_z(R, 0) = (sin(theta))^q * [ -g_ext'(x)*sin(theta) - (2-q)*x*g_ext(x)/sin(theta) ] / ((2-q)*g_ext(0))
    h_chk = 1e-4
    x_chk = h_chk / np.sqrt(1.0 + h_chk**2)
    s_chk = 1.0 / np.sqrt(1.0 + h_chk**2)
    for q_val in [0.75, 1.00, 1.25, 1.50]:
        g0, _ = g_ext_and_deriv(q_val, 0.0)
        gx, gpx = g_ext_and_deriv(q_val, x_chk)
        BR_over_Bz = (s_chk**q_val) * (-gpx * s_chk - (2.0 - q_val) * x_chk * gx / s_chk) / ((2.0 - q_val) * g0)
        slope_vac = (BR_over_Bz - K_hankel(q_val)) / h_chk
        assert abs(slope_vac + q_val) < 1e-3, f"Vacuum slope mismatch at q={q_val}: {slope_vac}"
    print("  Exterior vacuum check B_R^vac(R, H)/B_z(R, 0) = K(q) - q*h + O(h^2) verified (cancels +q*h).")

    # 1b. Verify first-order finite-thickness flux-bowing theorem:
    #     R(q, h; p) = K(q) + c_struct[p] * (2-q) * K(q)^2 * h + O(h^2)
    #     across parabolic (18/35), uniform slab (2/3), eq-width Gaussian (2*sqrt(2)/pi),
    #     surface sheet (1), unit-variance Gaussian (2/sqrt(pi)), and 3D Biot-Savart (1/2, 2/3);
    #     plus verify strictly horizontal cylindrical flow (v_z = 0) gives c_struct*(3/2 - q)*K^2!
    q_t = 1.25
    K_t = K_hankel(q_t)
    h_sm = 1e-3
    denom_t = (2.0 - q_t) * (K_t**2) * h_sm
    c_para = (R_int_2d_wedge(q_t, h_sm, "parabolic") - K_t) / denom_t
    c_slab = (R_int_2d_wedge(q_t, h_sm, "slab") - K_t) / denom_t
    c_geqw = (Rm_2d_gauss(q_t, h_sm) * h_sm - K_t) / denom_t
    c_surf = (R_int_2d_wedge(q_t, h_sm, "surface") - K_t) / denom_t
    c_gaus = (R_int_2d_wedge(q_t, h_sm, "gauss") - K_t) / denom_t
    c_bsm = (K_thick_BS(q_t, 0.005, "midplane") - K_t) / ((2.0 - q_t) * (K_t**2) * 0.005)
    c_bsa = (K_thick_BS(q_t, 0.005, "z_avg") - K_t) / ((2.0 - q_t) * (K_t**2) * 0.005)
    # Strictly horizontal cylindrical flow (v_z = 0) uniform slab check
    x_c = h_sm / np.sqrt(1.0 + h_sm**2)
    g_ec, gp_ec = g_ext_and_deriv(q_t, x_c)
    fac_c = (1.0 + h_sm**2)**(0.5 * (2.0 - q_t))
    F_ec = fac_c * g_ec
    Fp_ec = (2.0 - q_t) * h_sm * (1.0 + h_sm**2)**(0.5 * (2.0 - q_t) - 1.0) * g_ec + fac_c * gp_ec * (1.0 + h_sm**2)**(-1.5)
    def w_cyl_vz0(R_eff):
        Rm_c = R_eff / h_sm
        sol_c = solve_ivp(
            lambda z, y: [y[1], (q_t * (2.0 - q_t) * y[0] - (2.0 * q_t - 1.0) * z * y[1] - Rm_c * ((2.0 - q_t) * y[0] - z * y[1])) / (1.0 + z**2)],
            [0.0, h_sm], [1.0, 0.0], rtol=1e-13, atol=1e-15, method="DOP853"
        )
        return sol_c.y[0, -1] * Fp_ec - sol_c.y[1, -1] * F_ec
    R_cyl_vz0 = brentq(w_cyl_vz0, 0.5 * K_t, 2.0 * K_t, xtol=1e-13)
    s_cyl_vz0 = (R_cyl_vz0 - K_t) / ((K_t**2) * h_sm)
    assert abs(c_para - 18.0 / 35.0) < 2e-4
    assert abs(c_slab - 2.0 / 3.0) < 2e-4
    assert abs(c_geqw - 2.0 * np.sqrt(2.0) / np.pi) < 3e-4
    assert abs(c_surf - 1.0) < 2e-4
    assert abs(c_gaus - 2.0 / np.sqrt(np.pi)) < 3e-4
    assert abs(c_bsm - 0.5) < 2e-3 and abs(c_bsa - 2.0 / 3.0) < 2e-3
    assert abs(s_cyl_vz0 - (2.0 / 3.0) * (1.5 - q_t)) < 5e-4
    print("  First-order finite-thickness theorem R = K(q) + c_struct[p]*(2-q)*K(q)^2*h verified (q=1.25):")
    print(f"    2D wedge parabolic       : c={c_para:.5f} (exact 18/35={18/35:.5f})")
    print(f"    2D wedge slab            : c={c_slab:.5f} (exact 2/3  ={2/3:.5f})")
    print(f"    2D wedge eq-width Gauss  : c={c_geqw:.5f} (exact 2*sqrt(2)/pi={2*np.sqrt(2)/np.pi:.5f})")
    print(f"    2D wedge surface         : c={c_surf:.5f} (exact 1    =1.00000)")
    print(f"    2D wedge unit-var Gauss  : c={c_gaus:.5f} (exact 2/sqrt(pi)={2/np.sqrt(np.pi):.5f})")
    print(f"    3D Biot-Savart (uniform) : c_mid={c_bsm:.5f} (exact 1/2=0.50000), c_avg={c_bsa:.5f} (exact 2/3=0.66667)")
    print(f"    Cylindrical v_z=0 check  : (R-K)/(K^2 h)={s_cyl_vz0:.5f} (exact (2/3)*(3/2-q)={(2/3)*(1.5-q_t):.5f})")

    # 1c. Verify universal spherical Rm_r floor: sup Rm_r(theta) >= q*(3-q)/(2-q)
    #     (verified for BOTH uniform-cone and equivalent-width Gaussian profiles as h -> inf!)
    print("  Universal spherical magnetic-Reynolds floor Rm_r(q, h->inf) = q*(3-q)/(2-q):")
    for q_v, s_lbl in [(1.00, "s=0.5"), (1.10, "s=0.3"), (1.25, "s=0.0")]:
        Rm_exact = q_v * (3.0 - q_v) / (2.0 - q_v)
        Rm_num_s = Rm_2d_slab(q_v, 1e3)
        Rm_num_g = Rm_2d_gauss(q_v, 1e3)
        Pm_floor = (2.0 / 3.0) * Rm_exact
        assert abs(Rm_num_s - Rm_exact) < 1e-10 and abs(Rm_num_g - Rm_exact) < 2e-6
        print(f"    {s_lbl} (q_c={q_v:.2f}): slab={Rm_num_s:.8f}, gauss={Rm_num_g:.8f} (exact={Rm_exact:.8f}) => Pm*f_vert > {Pm_floor:.4f}")

    # 1d. Compare h_crit(Pm=3, f_vert, s) across ALL models
    print("  Critical aspect ratio h_crit(Pm=3, f_vert, s) across thin-sheet, 3D slab & 2D wedge:")
    for fv in [1.0, 2.0]:
        for s in [0.0, 0.3, 0.5]:
            qc = 1.25 - 0.5 * s
            Rm_d = 1.5 * PM_MAD * fv
            hc_th = K_hankel(qc) / Rm_d
            hc_3m = brentq(lambda h: K_thick_BS(qc, h, "midplane") - Rm_d * h, 0.01, 2.0, xtol=1e-10)
            hc_3a = brentq(lambda h: K_thick_BS(qc, h, "z_avg") - Rm_d * h, 0.01, 2.0, xtol=1e-10)
            hc_2s = brentq(lambda h: Rm_2d_slab(qc, h) - Rm_d, 0.01, 20.0, xtol=1e-10)
            hc_2g = brentq(lambda h: Rm_2d_gauss(qc, h) - Rm_d, 0.01, 2.0, xtol=1e-10)
            assert hc_th < hc_3m < hc_3a < hc_2s < hc_2g
            print(f"    fv={fv:.0f}, s={s:.1f} (q_c={qc:.2f}): thin={hc_th:.4f} | 3D_mid={hc_3m:.4f} | "
                  f"3D_avg={hc_3a:.4f} | 2D_slab={hc_2s:.4f} | 2D_gauss={hc_2g:.4f}")

    # 1e. Non-circular finite-domain BVP verification on [1, 1e4] (thin-sheet, 3D_mid, 3D_avg)
    R4, Re4, dR4, _, D1c4, _ = build_grid_and_diffs(1.0, 1e4, N=180)
    invR4 = 1.0 / R4
    mask4 = (R4 > 15.0) & (R4 < 700.0)
    M4_th = build_M_thin(R4, dR4)
    print("  Non-circular BVP verification on [1, 1e4] (N=180; thin-sheet, 3D_mid, 3D_avg):")
    bvp_cases = [
        (0.30, 0.0, "thin"), (0.70, 0.0, "thin"), (1.00, 0.0, "thin"),
        (1.50, 0.0, "thin"), (2.00, 0.0, "thin"),
        (0.45, 0.1, "midplane"), (1.35, 0.3, "midplane"), (1.80, 0.4, "midplane"),
        (1.35, 0.3, "z_avg"), (1.80, 0.4, "z_avg"),
    ]
    for R_eff, h_v, mode in bvp_cases:
        Mmat = M4_th if mode == "thin" else build_M_3d(R4, Re4, h_v, mode)
        q_ex = solve_q_3d(R_eff, h_v, mode)
        L = R_eff * (invR4[:, None] * D1c4)
        A = np.diag(R4) - L @ Mmat
        Ks = np.linalg.solve(A, R_eff * R4)
        assert np.linalg.norm(A @ Ks - R_eff * R4) / np.linalg.norm(R_eff * R4) < 1e-12
        psi = 0.5 * R4**2 + Mmat @ Ks
        Bz = (invR4**2) * (D1c4 @ psi)
        q_num = -np.polyfit(np.log(R4[mask4]), np.log(np.abs(Bz[mask4])), 1)[0]
        rat_mid = np.median(Ks[mask4] / Bz[mask4])
        f_cap = 2.0 * psi[0] / (1e4**2)
        C_bvp = f_cap / ((1.0 / 1e4)**(2.0 - q_ex))
        assert abs(q_num - q_ex) < 1.5e-3, f"q mismatch: {q_num} vs {q_ex}"
        assert abs(rat_mid - R_eff) < 1e-3
        print(f"    [{mode:8s}] R={R_eff:4.2f}, h={h_v:3.1f}: q_ex={q_ex:.4f}, q_BVP={q_num:.4f} "
              f"(err={abs(q_num-q_ex):.4f}), (2pi/c)K/Bz={rat_mid:.4f}, C_BVP={C_bvp:.3f}")

    # Monotone grid convergence for BOTH 3D_mid and 3D_avg at R=1.80, h=0.40
    for mode in ["midplane", "z_avg"]:
        q_ref = solve_q_3d(1.80, 0.40, mode)
        errs = []
        for Ng in [80, 140, 220]:
            Rg, Reg, _, _, D1g, _ = build_grid_and_diffs(1.0, 1e4, N=Ng)
            Mg = build_M_3d(Rg, Reg, 0.40, mode)
            invRg = 1.0 / Rg
            Lg = 1.80 * (invRg[:, None] * D1g)
            Ksg = np.linalg.solve(np.diag(Rg) - Lg @ Mg, 1.80 * Rg)
            Bzg = (invRg**2) * (D1g @ (0.5 * Rg**2 + Mg @ Ksg))
            mg = (Rg > 15.0) & (Rg < 700.0)
            qn = -np.polyfit(np.log(Rg[mg]), np.log(np.abs(Bzg[mg])), 1)[0]
            errs.append(abs(qn - q_ref))
        assert errs[2] < errs[1] < errs[0] < 2e-3
        print(f"  Grid convergence 3D [{mode:8s}] (N=80,140,220) |q_BVP - q_ex|: "
              f"{errs[0]:.2e} -> {errs[1]:.2e} -> {errs[2]:.2e}")

    # -----------------------------------------------------------------------
    # BLOCK 2: Solenoidal (div B = 0) Flux Coherence Theorem
    # -----------------------------------------------------------------------
    print("\n[BLOCK 2] SOLENOIDAL (div B = 0) FLUX COHERENCE THEOREM")
    for x in [0.01, 0.1, 1.0, 5.0, 20.0, 100.0]:
        lhs, _ = quad(lambda th: np.sin(th) * j1(x * np.sin(th))**2, 0.0, np.pi, limit=300)
        rhs_j2, _ = quad(lambda t: jv(2, t), 0.0, 2.0 * x, limit=300)
        rhs_j2 /= x
        int_j0, _ = quad(j0, 0.0, 2.0 * x, limit=300)
        rhs_j0 = (int_j0 - 2.0 * j1(2.0 * x)) / x
        assert abs(lhs - rhs_j2) / lhs < 1e-10 and abs(lhs - rhs_j0) / lhs < 1e-10
    j2_1 = jn_zeros(2, 1)[0]
    M_2, _ = quad(lambda t: jv(2, t), 0.0, j2_1, limit=200)
    sqrt_M2 = np.sqrt(M_2)
    for u in np.linspace(0.05, 40.0, 160):
        val_u, _ = quad(lambda t: jv(2, t), 0.0, u, limit=200)
        assert val_u <= M_2 + 1e-9
    for x in np.logspace(-3, 2, 100):
        val_x, _ = quad(lambda t: jv(2, t), 0.0, 2.0 * x, limit=200)
        assert (val_x / x) <= (x**2 / 3.0) * (1.0 + 1e-9)
    print("  Bessel reduction verified to < 1e-10 for x in [0.01, 100].")
    print(f"  j_(2,1) = {j2_1:.10f}, M_2 = {M_2:.10f}, sqrt(M_2) = {sqrt_M2:.10f}")

    for k0R in [0.1, 1.0, 5.0, 20.0, 100.0]:
        def integrand_kolm(u):
            xv = u * k0R
            Ith = (quad(lambda t: jv(2, t), 0.0, 2.0 * xv, limit=200)[0] / xv) if xv < 80.0 else (1.0 / xv)
            return 2.0 * u**(-5.0 / 3.0) * Ith / (xv**2)
        f2, _ = quad(integrand_kolm, 1.0, np.inf, limit=200)
        f_ex = np.sqrt(f2)
        ell_over_R = (6.0 / 11.0)**(1.0 / 3.0) / k0R
        f_asymp = ell_over_R**1.5
        assert f_ex <= min(1.0, sqrt_M2 * f_asymp) * (1.0 + 1e-9)
        if k0R >= 20.0:
            assert abs(f_ex / f_asymp - 1.0) < 2e-3
        print(f"  Kolmogorov k0*R={k0R:5.1f}: f_coh={f_ex:.5e}, (ell_Phi/R)^(3/2)={f_asymp:.5e}, ratio={f_ex/f_asymp:.4f}")

    # -----------------------------------------------------------------------
    # BLOCK 3: Unclipped Audit of Constant-Mdot Wind-Coupled Thin-Disk BVP
    #          (Corrected Thin-Sheet Operator, Confirming Withdrawal)
    # -----------------------------------------------------------------------
    print("\n[BLOCK 3] UNCLIPPED AUDIT OF WIND-COUPLED THIN-DISK BVP (EQ. 22 BREAKDOWN)")
    c_alpha_w, alpha_0_w, kp_w, h_thin = 2.0, 0.02, 1.0, 0.03
    tani_c = 1.0 / np.sqrt(3.0)
    beta_wind_crit = (4.0 * kp_w * PM_MAD / (c_alpha_w * K_54))**2
    assert abs(beta_wind_crit - 17.650) < 0.01
    print(f"  Local wind-ignition scale beta_(z,crit)^wind = {beta_wind_crit:.2f} (local scaling only)")

    R_nl, Re_nl, dR_nl, _, _, D1_nl = build_grid_and_diffs(1.0, 1e3, N=100)
    M_nl = build_M_thin(R_nl, dR_nl)
    N_nl = len(R_nl)

    def solve_unclipped_2N(R_g, M_g, D1_g, beta_visc, y0):
        Ng = len(R_g)
        invRg = 1.0 / R_g
        RHS_R = (1.5 * h_thin * alpha_0_w * beta_visc) * (R_g / R_g[-1])**(-2.5)

        def res_2N(y):
            R_loc = np.exp(np.clip(y[:Ng], -30.0, 30.0))
            bz = np.exp(np.clip(y[Ng:], -40.0, 40.0))
            L_psi = R_loc[:, None] * (invRg[:, None] * D1_g)
            K_s = np.linalg.solve(np.diag(R_g) - L_psi @ M_g, R_loc * R_g)
            psi_tot = 0.5 * R_g**2 + M_g @ K_s
            Bz = (invRg**2) * (D1_g @ psi_tot)
            if np.any(Bz <= 0.0):
                return np.full(2 * Ng, 1e6)
            tani = np.maximum(K_s / Bz, 0.0)
            kp_eff = kp_w * (tani / tani_c)**4 / (1.0 + (tani / tani_c)**4)
            al = alpha_0_w + c_alpha_w / np.sqrt(bz)
            R_rhs = PM_MAD * (1.5 * h_thin + 4.0 * kp_eff / (al * bz))
            LHS_22 = (Bz**2) * (1.5 * h_thin * (alpha_0_w * bz + c_alpha_w * np.sqrt(bz)) + 4.0 * kp_eff)
            return np.concatenate([np.log(R_loc / R_rhs), np.log(LHS_22 / RHS_R)])

        sol = root(res_2N, y0, method="lm", options={"maxiter": 50000})
        if np.max(np.abs(res_2N(sol.x))) > 1e-7:
            sol = root(res_2N, sol.x, method="hybr", options={"maxfev": 80000})
        R_loc = np.exp(sol.x[:Ng])
        bz = np.exp(sol.x[Ng:])
        L_psi = R_loc[:, None] * (invRg[:, None] * D1_g)
        K_s = np.linalg.solve(np.diag(R_g) - L_psi @ M_g, R_loc * R_g)
        psi_tot = 0.5 * R_g**2 + M_g @ K_s
        Bz = (invRg**2) * (D1_g @ psi_tot)
        tani = np.maximum(K_s / Bz, 0.0)
        kp_eff = kp_w * (tani / tani_c)**4 / (1.0 + (tani / tani_c)**4)
        al = alpha_0_w + c_alpha_w / np.sqrt(bz)
        LHS_22 = (Bz**2) * (1.5 * h_thin * (alpha_0_w * bz + c_alpha_w * np.sqrt(bz)) + 4.0 * kp_eff)
        eq22_err = np.max(np.abs(LHS_22 - RHS_R) / RHS_R)
        assert np.all(4.0 * kp_eff * (Bz**2) < RHS_R * (1.0 + 1e-6))
        vr_vk_max = np.max(1.5 * al * h_thin**2 + 4.0 * kp_eff * h_thin / bz)
        denom = np.sqrt(0.5 * RHS_R[0]) * (R_g[0]**2) * (2.0**(-0.75))
        phi_BH = (2.0 * np.pi * psi_tot[0]) / denom
        return sol.x, eq22_err, phi_BH, R_loc, bz, al, vr_vk_max

    print("  Genuine UNCLIPPED 2N thin-sheet solve (NO +h*L_rd; max |LHS_22 - RHS_22|/RHS_22 < 1e-11):")
    y_lo = np.concatenate([np.log(np.full(N_nl, 0.14)), np.log(np.full(N_nl, 1000.0))])
    for b_val in [1000.0, 500.0, 300.0]:
        y_lo, eq22_e, phi_lo, R_lo, bz_lo, al_lo, vr_lo = solve_unclipped_2N(R_nl, M_nl, D1_nl, b_val, y_lo)
        assert eq22_e < 1e-11 and phi_lo < 0.01 and bz_lo.min() > 5.0 and vr_lo < 2e-3
        print(f"    SANE  beta_visc={b_val:4.0f}: phi={phi_lo:.5f}, bz_min={bz_lo.min():6.2f}, "
              f"max(vr/vk)={vr_lo:.2e}, eq22_err={eq22_e:.1e} [VALID]")

    bz_init = np.full(N_nl, 1.0)
    al_init = alpha_0_w + c_alpha_w / np.sqrt(bz_init)
    R_init = PM_MAD * (1.5 * h_thin + 4.0 * kp_w / (al_init * bz_init))
    y_hi = np.concatenate([np.log(R_init), np.log(bz_init)])
    upper_100 = {}
    for b_val in [200.0, 300.0, 500.0, 1000.0]:
        y_hi, eq22_e, phi_hi, R_hi, bz_hi, al_hi, vr_hi = solve_unclipped_2N(R_nl, M_nl, D1_nl, b_val, y_hi)
        assert eq22_e < 1e-11 and bz_hi.min() < 1e-3 and al_hi.max() > 100.0 and vr_hi > 300.0
        upper_100[b_val] = (phi_hi, R_hi.max(), bz_hi.min(), vr_hi)
        print(f"    UPPER beta_visc={b_val:4.0f}: phi={phi_hi:7.1f}, bz_min={bz_hi.min():.2e}, alpha_max={al_hi.max():5.1f}, "
              f"max(vr/vk)={vr_hi:.2e}, eq22_err={eq22_e:.1e} [UNPHYSICAL]")

    # Grid-non-convergence check at N=140, beta_visc=300 (both thin-sheet and 3D_mid)
    R140, Re140, dR140, _, _, D1_140 = build_grid_and_diffs(1.0, 1e3, N=140)
    M140_th = build_M_thin(R140, dR140)
    M140_3d = build_M_3d(R140, Re140, h_thin, "midplane")
    bz_i140 = np.full(140, 1.0)
    al_i140 = alpha_0_w + c_alpha_w / np.sqrt(bz_i140)
    R_i140 = PM_MAD * (1.5 * h_thin + 4.0 * kp_w / (al_i140 * bz_i140))
    y_i140 = np.concatenate([np.log(R_i140), np.log(bz_i140)])
    _, e140_th, _, R140_th, bz140_th, _, vr140_th = solve_unclipped_2N(R140, M140_th, D1_140, 300.0, y_i140)
    _, e140_3d, _, R140_3d, bz140_3d, _, vr140_3d = solve_unclipped_2N(R140, M140_3d, D1_140, 300.0, y_i140)
    assert e140_th < 1e-11 and e140_3d < 1e-11
    assert abs(R140_th.max() / upper_100[300.0][1] - 1.0) > 0.50 and bz140_3d.min() < 2e-3 and vr140_3d > 50.0
    print(f"    Grid sensitivity (beta_visc=300): thin N=100 R_max={upper_100[300.0][1]:.1f} (vr/vk={upper_100[300.0][3]:.2e}) "
          f"vs N=140 R_max={R140_th.max():.1f} (vr/vk={vr140_th:.2e}); 3D_mid N=140 R_max={R140_3d.max():.1f} "
          f"(bz_min={bz140_3d.min():.2e}, vr/vk={vr140_3d:.2e}) -> wind-locked MAD WITHDRAWN.")

    # -----------------------------------------------------------------------
    # BLOCK 4: In-Situ MRI Dynamo Closure (All 3 Runs of arXiv:2610.37758),
    #          3D-Regularized Strictly Positive Green's Function, Ceilings,
    #          Consistent-f_vert Timescales & Cyclic-Wave Attenuation
    # -----------------------------------------------------------------------
    print("\n[BLOCK 4] IN-SITU MRI DYNAMO (ALL 3 RUNS OF arXiv:2610.37758), GREEN'S FUNCTION & WAVE DAMPING")
    C_03 = (300.0**(-0.5)) / (np.sqrt(PM_MAD * 0.13) * 0.3)
    C_02_a02 = (7000.0**(-0.5)) / (np.sqrt(PM_MAD * 0.02) * 0.2)
    C_02_a03 = (7000.0**(-0.5)) / (np.sqrt(PM_MAD * 0.03) * 0.2)
    C_02_sec6 = (10000.0**(-0.5)) / (np.sqrt(PM_MAD * 0.03) * 0.2)
    C_01 = (40000.0**(-0.5)) / (np.sqrt(PM_MAD * 0.008) * 0.1)
    assert abs(C_03 - 0.3082) < 5e-4 and abs(C_01 - 0.3227) < 5e-4
    assert abs(C_02_a02 - 0.2440) < 5e-4 and abs(C_02_a03 - 0.1992) < 5e-4
    print(f"  C_dyn(h=0.3, a=0.13,  bp=300)   = {C_03:.4f}")
    print(f"  C_dyn(h=0.2, a=0.02,  bp=7e3)   = {C_02_a02:.4f}  [Sec 3.2/3.3]")
    print(f"  C_dyn(h=0.2, a=0.03,  bp=7e3)   = {C_02_a03:.4f}  [Sec 6.1 alpha=0.03, Sec 3.2 bp=7e3]")
    print(f"  C_dyn(h=0.2, a=0.03,  bp=1e4)   = {C_02_sec6:.4f}  [Sec 6.1 rounded bp^-1=1e-4]")
    print(f"  C_dyn(h=0.1, a=0.008, bp=4e4)   = {C_01:.4f}")

    # 4a. Out-of-sample test of 2-run fit at h=0.2
    C_2fit = 0.5 * (C_03 + C_01)
    ca_2fit_050 = 0.5 * (0.13 * np.sqrt(300.0) + 0.008 * np.sqrt(40000.0))
    ca_2fit_053 = ca_2fit_050 * (300.0**0.03)
    bp02_pred_050 = (C_2fit * np.sqrt(PM_MAD * ca_2fit_050) * 0.2)**(-4.0)
    bp02_pred_053 = (C_2fit * np.sqrt(PM_MAD * ca_2fit_053) * 0.2)**(-2.0 / 0.47)
    assert 3.5 < 7000.0 / bp02_pred_050 < 3.9 and 3.1 < 7000.0 / bp02_pred_053 < 3.5
    print(f"  2-run fit out-of-sample at h=0.2: pred beta_p={bp02_pred_050:.1f} (g=0.50, {7000/bp02_pred_050:.2f}x low), "
          f"{bp02_pred_053:.1f} (g=0.53, {7000/bp02_pred_053:.2f}x low)")

    # 4b. Full 3-run log-mean empirical calibration
    C_3arr = np.array([C_03, C_02_a02, C_01])
    ca_3arr_050 = np.array([0.13 * np.sqrt(300.0), 0.02 * np.sqrt(7000.0), 0.008 * np.sqrt(40000.0)])
    ca_3arr_053 = np.array([0.13 * (300.0**0.53), 0.02 * (7000.0**0.53), 0.008 * (40000.0**0.53)])
    C_dyn_3g = np.exp(np.mean(np.log(C_3arr)))
    c_alpha_3g_050 = np.exp(np.mean(np.log(ca_3arr_050)))
    c_alpha_3g_053 = np.exp(np.mean(np.log(ca_3arr_053)))
    spread_3_a02 = (C_3arr.max() - C_3arr.min()) / np.mean(C_3arr) * 100.0
    C_3arr_a03 = np.array([C_03, C_02_a03, C_01])
    spread_3_a03 = (C_3arr_a03.max() - C_3arr_a03.min()) / np.mean(C_3arr_a03) * 100.0
    assert 25.0 < spread_3_a02 < 30.0 and 42.0 < spread_3_a03 < 47.0
    print(f"  3-run calibration: C_dyn_geom={C_dyn_3g:.4f} (spread={spread_3_a02:.1f}% [a02=0.02] / {spread_3_a03:.1f}% [a02=0.03]), "
          f"c_alpha(0.50/0.53)={c_alpha_3g_050:.4f}/{c_alpha_3g_053:.4f}")

    # 4c. Consistent-f_vert timescale comparison across thin-sheet, 3D_mid, 3D_avg
    sim_runs = [
        (0.3, 0.130,   300.0, 50.0, 2.0e4, "measured MAD (phi=50)"),
        (0.2, 0.020,  7000.0, 50.0, 7.0e5, "extrapolated (phi=50)"),
        (0.1, 0.008, 40000.0, 20.0, 1.0e8, "extrapolated (phi=20)"),
    ]
    R0_d, r_in_d = 20.0, 2.0
    for label, ga, ca_fit in [
        ("gamma_alpha=0.50 [3-run log-fit]", 0.50, c_alpha_3g_050),
        ("gamma_alpha=0.53 [3-run log-fit]", 0.53, c_alpha_3g_053),
    ]:
        print(f"  3-run closure [{label}] (thin / 3D_mid / 3D_avg):")
        for h_v, a_s, bp_s, phi_tgt, t_ref, status in sim_runs:
            bp_p = (C_dyn_3g * np.sqrt(PM_MAD * ca_fit) * h_v)**(-2.0 / (1.0 - ga))
            a_p = ca_fit * (bp_p**(-ga))
            assert 0.40 < bp_p / bp_s < 2.5
            vals = {}
            for fv in [1.0, 2.0]:
                Re = 1.5 * PM_MAD * fv * h_v
                base = (phi_tgt / (2.0 * np.pi * np.sqrt(3.0) * fv)) * (np.sqrt(bp_p) / (np.sqrt(a_p) * h_v**1.5)) * (R0_d**0.75)
                q_th = solve_q_thin(Re)
                q_3m = solve_q_3d(Re, h_v, "midplane")
                q_3a = solve_q_3d(Re, h_v, "z_avg")
                vals[fv] = (base * (R0_d / r_in_d)**(2.0 - q_th), base * (R0_d / r_in_d)**(2.0 - q_3m), base * (R0_d / r_in_d)**(2.0 - q_3a))
            Gw_f1 = (4.0 / 9.0) * 0.1 / (PM_MAD * 1.0 * a_p * h_v**3)
            Gw_f2 = (4.0 / 9.0) * 0.1 / (PM_MAD * 4.0 * a_p * h_v**3)
            print(f"    h={h_v:.1f}: a={a_p:.4f} (sim={a_s:.3f}), bp={bp_p:7.1f} (sim={bp_s:7.1f}, rat={bp_p/bp_s:.2f}) | "
                  f"t(f=1)={vals[1.0][0]:.2e}/{vals[1.0][1]:.2e}/{vals[1.0][2]:.2e} | "
                  f"t(f=2)={vals[2.0][0]:.2e}/{vals[2.0][1]:.2e}/{vals[2.0][2]:.2e} vs {t_ref:.1e} [{status}] | "
                  f"Gw={Gw_f1:.1f}/{Gw_f2:.1f}")

    # 4d. Strict positivity of 3D finite-thickness slab upwind Green's function G_psi(r_in; R_0) > 0
    Rd, Red, dRd, _, D1cd, D1upd = build_grid_and_diffs(2.0, 2000.0, N=150)
    Md_th = build_M_thin(Rd, dRd)
    invRd = 1.0 / Rd
    M3d_m_cache = {hv: build_M_3d(Rd, Red, hv, "midplane") for hv in [0.03, 0.10, 0.20, 0.30, 0.35, 0.40]}
    M3d_a_cache = {hv: build_M_3d(Rd, Red, hv, "z_avg") for hv in [0.03, 0.10, 0.20, 0.30, 0.35, 0.40]}
    for R_eff, h_v in [(0.135, 0.03), (0.45, 0.10), (1.35, 0.30), (2.70, 0.30), (1.80, 0.40)]:
        L_up = R_eff * (invRd[:, None] * D1upd)
        for m_lbl, Mm in [("3D_mid", M3d_m_cache[h_v]), ("3D_avg", M3d_a_cache[h_v])]:
            A_up = np.diag(Rd) - L_up @ Mm
            G_row0 = np.linalg.solve(A_up.T, Mm[0, :])
            assert np.all(G_row0 > 0.0), f"Non-positive Green's fn in {m_lbl} at R={R_eff}, h={h_v}"
    print("  Strict positivity of 3D finite-thickness upwind Green's function G_psi(r_in; R_0) > 0 verified (midplane & z_avg).")

    # 4e. Localized ring capture test at R0 = 30 r_in (thin-sheet and 3D_mid)
    Rr, Rer, dRr, _, D1cr, _ = build_grid_and_diffs(1.0, 1e3, N=160)
    invRr = 1.0 / Rr
    Mr_th = build_M_thin(Rr, dRr)
    R0_r = 30.0
    idx0_r = np.argmin(np.abs(Rr - R0_r))
    rhs_ring = np.exp(-0.5 * ((np.log(Rr) - np.log(R0_r)) / 0.15)**2)
    for R_eff, h_v, mode in [(0.45, 0.1, "thin"), (1.35, 0.3, "thin"), (1.35, 0.3, "midplane"), (2.00, 0.3, "midplane")]:
        Mr = Mr_th if mode == "thin" else build_M_3d(Rr, Rer, h_v, mode)
        q_ex = solve_q_3d(R_eff, h_v, mode)
        Lr = R_eff * (invRr[:, None] * D1cr)
        psi_ring = Mr @ np.linalg.solve(np.diag(Rr) - Lr @ Mr, rhs_ring)
        T_num = psi_ring[0] / psi_ring[idx0_r]
        T_pow = (Rr[0] / Rr[idx0_r])**(2.0 - q_ex)
        ratio = T_num / T_pow
        assert 0.5 < ratio < 1.15
        print(f"  Ring capture [{mode:8s}] (R={R_eff:4.2f}, h={h_v:3.1f}, q={q_ex:.3f}): "
              f"psi(r_in)/psi(R0)={T_num:.4e}, (r_in/R0)^(2-q)={T_pow:.4e}, ratio={ratio:.3f}")

    # 4f. Distributed coherent dynamo ceiling phi_BH^dyn,max(h) on [2, 2000] r_g
    print("  Distributed coherent dynamo ceiling phi_BH^dyn,max(h) on [2, 2000] r_g (3-run C_dyn=0.2895):")
    for fv, sv in [(1.0, 0.0), (1.0, 0.3), (1.0, 0.5), (2.0, 0.0), (2.0, 0.5)]:
        row_th, row_3m, row_3a = [], [], []
        for h_v in [0.03, 0.10, 0.20, 0.30, 0.35]:
            pref = 2.0 * C_dyn_3g * np.sqrt(PM_MAD * h_v / 3.0)
            R_eff = 1.5 * PM_MAD * fv * h_v
            Lc = R_eff * (invRd[:, None] * D1cd)
            Lu = R_eff * (invRd[:, None] * D1upd)
            rhs_d = pref * (Rd**(-0.25)) * ((Rd / Rd[0])**(0.5 * sv))
            p_th = 2.0 * np.pi * (Md_th @ np.linalg.solve(np.diag(Rd) - Lc @ Md_th, rhs_d))[0]
            p_3m_c = 2.0 * np.pi * (M3d_m_cache[h_v] @ np.linalg.solve(np.diag(Rd) - Lc @ M3d_m_cache[h_v], rhs_d))[0]
            p_3m_u = 2.0 * np.pi * (M3d_m_cache[h_v] @ np.linalg.solve(np.diag(Rd) - Lu @ M3d_m_cache[h_v], rhs_d))[0]
            p_3a_u = 2.0 * np.pi * (M3d_a_cache[h_v] @ np.linalg.solve(np.diag(Rd) - Lu @ M3d_a_cache[h_v], rhs_d))[0]
            assert abs(p_3m_c / p_3m_u - 1.0) < 0.05  # Centered & upwind agree closely without bogus +h*L_rd!
            if h_v <= 0.10:
                assert p_th < 7.0 and p_3m_u < 6.0 and p_3a_u < 6.0
            row_th.append(f"h={h_v:.2f}:{p_th:6.2f}")
            row_3m.append(f"h={h_v:.2f}:{p_3m_u:6.2f}")
            row_3a.append(f"h={h_v:.2f}:{p_3a_u:6.2f}")
        print(f"    (fv={fv:.0f}, s={sv:.1f}) thin  : " + ", ".join(row_th))
        print(f"    (fv={fv:.0f}, s={sv:.1f}) 3D_mid: " + ", ".join(row_3m))
        print(f"    (fv={fv:.0f}, s={sv:.1f}) 3D_avg: " + ", ".join(row_3a))

    # 4g. Complex frequency-domain Biot-Savart BVP for cyclic dynamo waves (thin & 3D_mid)
    Rw, Rew, dRw, _, D1cw, _ = build_grid_and_diffs(2.0, 200.0, N=140)
    invRw = 1.0 / Rw
    Mw_th = build_M_thin(Rw, dRw)
    Mw_3d_cache = {hv: build_M_3d(Rw, Rew, hv, "midplane") for hv in [0.1, 0.2, 0.3]}
    R0_w = 20.0
    idx0_w = np.argmin(np.abs(Rw - R0_w))
    rhs_w = np.exp(-0.5 * ((np.log(Rw) - np.log(R0_w)) / 0.15)**2)
    print("  Cyclic dynamo-wave BVP (R0=20 r_g, P_dyn=10 P_orb [omega=0.1 Omega_K]; plus 1.6 P_orb at h=0.3):")
    for fv in [1.0, 2.0]:
        r_th_d, r_3d_d = {}, {}
        for h_v, a_v, om_r, tag in [
            (0.3, 0.130, 0.100, "h=0.3,a=0.13,10Porb"),
            (0.3, 0.130, 0.625, "h=0.3,a=0.13,1.6Porb"),
            (0.2, 0.020, 0.100, "h=0.2,a=0.02,10Porb"),
            (0.2, 0.030, 0.100, "h=0.2,a=0.03,10Porb"),
            (0.1, 0.008, 0.100, "h=0.1,a=0.008,10Porb"),
        ]:
            R_eff = 1.5 * PM_MAD * fv * h_v
            omega_val = om_r * (R0_w**(-1.5))
            coeff_freq = -1j * omega_val * PM_MAD / (a_v * h_v * Rw * (Rw**(-1.5)))
            Lw = R_eff * (invRw[:, None] * D1cw)
            p_dc_t = Mw_th @ np.linalg.solve(np.diag(Rw) - Lw @ Mw_th, rhs_w)
            p_ac_t = Mw_th @ np.linalg.solve(np.diag(Rw) + (np.diag(coeff_freq) - Lw) @ Mw_th, rhs_w)
            rt = abs(p_ac_t[0] / p_ac_t[idx0_w]) / abs(p_dc_t[0] / p_dc_t[idx0_w])
            M3 = Mw_3d_cache[h_v]
            p_dc_3 = M3 @ np.linalg.solve(np.diag(Rw) - Lw @ M3, rhs_w)
            p_ac_3 = M3 @ np.linalg.solve(np.diag(Rw) + (np.diag(coeff_freq) - Lw) @ M3, rhs_w)
            r3 = abs(p_ac_3[0] / p_ac_3[idx0_w]) / abs(p_dc_3[0] / p_dc_3[idx0_w])
            r_th_d[tag], r_3d_d[tag] = rt, r3
            print(f"    fv={fv:.0f} [{tag:20s}]: thin AC/DC={rt:.3e} | 3D_mid AC/DC={r3:.3e}")
        assert r_th_d["h=0.3,a=0.13,10Porb"] / r_th_d["h=0.1,a=0.008,10Porb"] > 150.0
        assert r_3d_d["h=0.3,a=0.13,10Porb"] / r_3d_d["h=0.1,a=0.008,10Porb"] > 150.0

    # -----------------------------------------------------------------------
    # BLOCK 5: Radiation-Driven (Poynting-Robertson) Battery Poloidal Bounds
    # -----------------------------------------------------------------------
    print("\n[BLOCK 5] RADIATION-DRIVEN (POYNTING-ROBERTSON) BATTERY POLOIDAL MAD BOUNDS")
    Phi_dot_0 = 2.0 * np.pi * M_P * C_CGS**3 / E_ESU
    print(f"  Universal PR flux rate Phi_dot_0 = 2*pi*m_p*c^3/e = {Phi_dot_0:.4e} G cm^2 s^-1")

    r_bat = 6.0
    pref_pr = (PHI_MAD / np.pi) * np.sqrt(3.0 / (8.0 * ETA_RAD)) * np.sqrt(M_E / M_P) * (r_bat**1.5) / (np.sqrt(R_E) * C_CGS)
    M_crit_salp = ((T_SALPETER / pref_pr)**(2.0 / 3.0) * C_CGS**2 / G_CGS) / M_SUN
    M_crit_hubb = ((T_HUBBLE / pref_pr)**(2.0 / 3.0) * C_CGS**2 / G_CGS) / M_SUN
    assert 1.10e7 < M_crit_salp < 1.15e7 and 5.05e8 < M_crit_hubb < 5.20e8
    print(f"  Ideal zero-diffusion Eddington mass cutoffs (r_bat=6 r_g): Salpeter={M_crit_salp:.3e} M_sun, Hubble={M_crit_hubb:.3e} M_sun")

    M10 = 10.0 * M_SUN
    rg10 = G_CGS * M10 / C_CGS**2
    L_edd10 = 4.0 * np.pi * G_CGS * M10 * M_P * C_CGS / SIGMA_T
    Phi_1s_vp = Phi_dot_0 * (3.0**(-1.5)) * 1.0
    Bp_1s_vp = Phi_1s_vp / (np.pi * (3.0 * rg10)**2)
    Phi_MAD_vp01 = PHI_MAD * np.sqrt((0.1 * L_edd10 / (ETA_RAD * C_CGS**2)) * rg10**2 * C_CGS)
    assert 1e3 < Bp_1s_vp < 3e3 and Phi_1s_vp / Phi_MAD_vp01 < 1e-5
    print(f"  Vyas & Pe'er (2026) check (10 Msun, l_Edd=1, r=3 r_g, t=1 s): "
          f"<B_p>={Bp_1s_vp:.2e} G, Phi(1s)/Phi_MAD(mdot=0.1)={Phi_1s_vp/Phi_MAD_vp01:.2e}")

    R_pr, Re_pr, dR_pr, _, D1c_pr, _ = build_grid_and_diffs(2.0, 2000.0, N=160)
    invR_pr = 1.0 / R_pr
    M_pr_th = build_M_thin(R_pr, dR_pr)
    M_pr_3d_cache = {}
    pr_cases = [
        ("BHXRB (10 Msun, Edd thin)", 0.05, 0.05, 10.0,  1.0,    1.0),
        ("GX 339-4 Soft (8 Msun)",    0.03, 0.03,  8.0,  0.20,   0.20),
        ("GX 339-4 Hard (8 Msun)",    0.35, 0.10,  8.0,  0.02,   0.02),
        ("Quasar (1e8 Msun, 0.3Edd)", 0.03, 0.03, 1e8,   0.30,   0.30),
        ("Quasar (1e8 Msun, Edd)",    0.03, 0.05, 1e8,   1.0,    1.0),
        ("Sgr A* (4e6 Msun)",         0.40, 0.10, 4e6,   3.4e-8, 1e-9),
        ("M87* (6.5e9 Msun)",         0.40, 0.10, 6.5e9, 3.5e-6, 1e-6),
    ]
    for name, h_v, a_v, M_msun, mdot, l_edd in pr_cases:
        M_g = M_msun * M_SUN
        rg = G_CGS * M_g / C_CGS**2
        tg = rg / C_CGS
        L_edd = 4.0 * np.pi * G_CGS * M_g * M_P * C_CGS / SIGMA_T
        Mdot = mdot * (L_edd / (ETA_RAD * C_CGS**2))
        Phi_MAD = PHI_MAD * np.sqrt(Mdot * rg**2 * C_CGS)
        t_min_s = Phi_MAD / (Phi_dot_0 * l_edd * r_bat**(-1.5))
        t_min_cf = tg * (PHI_MAD / np.pi) * np.sqrt(3.0 / (8.0 * ETA_RAD)) * np.sqrt(M_E / M_P) * np.sqrt(rg / R_E) * (np.sqrt(mdot) / l_edd) * r_bat**1.5
        assert abs(t_min_s / t_min_cf - 1.0) < 1e-12
        if h_v not in M_pr_3d_cache:
            M_pr_3d_cache[h_v] = build_M_3d(R_pr, Re_pr, h_v, "midplane")
        M_pr_3d = M_pr_3d_cache[h_v]
        out = {}
        for fv in [1.0, 2.0]:
            Re = 1.5 * PM_MAD * fv * h_v
            L_pr = Re * (invR_pr[:, None] * D1c_pr)
            p_th = (M_pr_th @ np.linalg.solve(np.diag(R_pr) - L_pr @ M_pr_th, 1.0 / R_pr))[0]
            p_3d = (M_pr_3d @ np.linalg.solve(np.diag(R_pr) - L_pr @ M_pr_3d, 1.0 / R_pr))[0]
            fac = (PM_MAD * l_edd / (a_v * h_v)) * Phi_dot_0 * tg / Phi_MAD
            out[fv] = (p_th, p_th * fac, p_3d, p_3d * fac)
            assert p_th * fac < 1e-6 and p_3d * fac < 1e-6
        print(f"  {name:26s}: thin psi={out[1.0][0]:.3f}/{out[2.0][0]:.3f} (phi/MAD={out[1.0][1]:.2e}/{out[2.0][1]:.2e}) | "
              f"3Dm psi={out[1.0][2]:.3f}/{out[2.0][2]:.3f} (phi/MAD={out[1.0][3]:.2e}/{out[2.0][3]:.2e}) | t_min={t_min_s/YR_SEC:.2e} yr")

    # -----------------------------------------------------------------------
    # BLOCK 6: Unified Self-Consistent Astrophysical Benchmarks
    #          Comparing Thin-Sheet, 3D-Midplane & 3D-z-Avg (f_vert=1 & 2)
    # -----------------------------------------------------------------------
    print("\n[BLOCK 6] UNIFIED ASTROPHYSICAL BENCHMARKS (THIN-SHEET vs 3D MIDPLANE vs 3D Z-AVG)")

    # 6a. M87* and Sgr A* full-range BVP (N=200)
    for name, rout_rg, h_v, s_v, M_msun, Mdot_yr, B_obs, ell_rat in [
        ("M87*",   5.5e5, 0.40, 0.5, 6.5e9, 5.0e-4, 1.0e-4, 0.3),
        ("Sgr A*", 3.7e5, 0.40, 0.5, 4.0e6, 3.0e-9, 2.0e-3, 0.3),
    ]:
        r_in_rg = 2.0
        Rb, Reb, dRb, _, D1cb, D1upb = build_grid_and_diffs(r_in_rg, rout_rg, N=200)
        invRb = 1.0 / Rb
        Mb_th = build_M_thin(Rb, dRb)
        Mb_3m = build_M_3d(Rb, Reb, h_v, "midplane")
        Mb_3a = build_M_3d(Rb, Reb, h_v, "z_avg")
        M_g = M_msun * M_SUN
        rg = G_CGS * M_g / C_CGS**2
        tg = rg / C_CGS
        Mdot_BH = Mdot_yr * M_SUN / YR_SEC
        Phi_MAD = PHI_MAD * np.sqrt(Mdot_BH * rg**2 * C_CGS)
        f_coh = ell_rat**1.5
        bp_d = (C_dyn_3g * np.sqrt(PM_MAD * c_alpha_3g_050) * h_v)**(-4.0)
        a_d = c_alpha_3g_050 / np.sqrt(bp_d)
        pref_d = 2.0 * C_dyn_3g * np.sqrt(PM_MAD * h_v / 3.0)
        rhs_d = pref_d * (Rb**(-0.25)) * ((Rb / Rb[0])**(0.5 * s_v))
        print(f"  {name} (Phi_MAD={Phi_MAD:.2e} G cm^2, B_obs={B_obs:.1e} G, ell_Phi={ell_rat}*r_B, r_B={rout_rg:.1e} r_g):")
        for fv in [1.0, 2.0]:
            R_eff = 1.5 * PM_MAD * fv * h_v
            Lc = R_eff * (invRb[:, None] * D1cb)
            Lu = R_eff * (invRb[:, None] * D1upb)
            Gw = (4.0 / 9.0) * 0.1 / (PM_MAD * (fv**2) * a_d * h_v**3)
            tag = "BASE" if fv == 1.0 else "SENS"
            for mname, mode_key, Mmat in [("thin  ", "thin", Mb_th), ("3D_mid", "midplane", Mb_3m), ("3D_avg", "z_avg", Mb_3a)]:
                q_ex = solve_q_3d(R_eff, h_v, mode_key)
                Delta = q_ex - (1.25 - 0.5 * s_v)
                pe = 0.5 * Rb**2 + Mmat @ np.linalg.solve(np.diag(Rb) - Lc @ Mmat, R_eff * Rb)
                fc = 2.0 * pe[0] / (rout_rg**2)
                C_bvp = fc / ((r_in_rg / rout_rg)**(2.0 - q_ex))
                Bu = Phi_MAD / (np.pi * (rout_rg * rg)**2 * fc)
                Bt = Bu / f_coh
                pd_c = 2.0 * np.pi * (Mmat @ np.linalg.solve(np.diag(Rb) - Lc @ Mmat, rhs_d))[0]
                pd_u = 2.0 * np.pi * (Mmat @ np.linalg.solve(np.diag(Rb) - Lu @ Mmat, rhs_d))[0]
                t_dyn_yr = ((PHI_MAD / (2.0 * np.pi * np.sqrt(3.0) * fv)) * (np.sqrt(bp_d) / (np.sqrt(a_d) * h_v**1.5)) * (20.0**0.75) * ((20.0 / r_in_rg)**(2.0 - q_ex - 0.5 * s_v))) * tg / YR_SEC
                assert Delta > 0.20 and pd_c > PHI_MAD and pd_u > PHI_MAD
                assert abs(pd_c - pd_u) / max(pd_c, pd_u) < 0.10
                if name == "M87*" and fv == 1.0:
                    if mode_key == "thin":
                        assert 12.0e-6 < Bt < 14.5e-6  # Matches reviewer ~13 uG!
                    elif mode_key == "midplane":
                        assert 70.0e-6 < Bt < 85.0e-6  # < 100 uG (passes!)
                    else:
                        assert 130.0e-6 < Bt < 145.0e-6  # > 100 uG (marginal exceedance!)
                if name == "M87*" and fv == 2.0:
                    assert Bt < 2.0e-6
                if name == "Sgr A*":
                    assert Bt < B_obs  # All three models pass well below 2.0 mG!
                print(f"    [{tag} f={fv:.0f} {mname}]: q={q_ex:.3f}, Delta={Delta:+.3f}, C={C_bvp:.3f} | "
                      f"B_u={Bu:.2e} G, B_t={Bt:.2e} G | phi_dyn(c/u)={pd_c:6.1f}/{pd_u:6.1f}, t_dyn={t_dyn_yr:.2e} yr, Gw={Gw:.2f}")
        if name == "M87*":
            # Thresholds for 3D_avg at B_obs = 100 uG
            def Bt_m87_3a(fv_try):
                Re = 1.5 * PM_MAD * fv_try * h_v
                Lb = Re * (invRb[:, None] * D1cb)
                pe = 0.5 * Rb**2 + Mb_3a @ np.linalg.solve(np.diag(Rb) - Lb @ Mb_3a, Re * Rb)
                fc = 2.0 * pe[0] / (rout_rg**2)
                return (Phi_MAD / (np.pi * (rout_rg * rg)**2 * fc)) / f_coh
            fv_req_3a = brentq(lambda x: Bt_m87_3a(x) - B_obs, 1.0, 1.2)
            # Compute ell_crit for 3D_avg at f_vert = 1.0
            Re1 = 1.5 * PM_MAD * 1.0 * h_v
            pe1 = 0.5 * Rb**2 + Mb_3a @ np.linalg.solve(np.diag(Rb) - (Re1 * (invRb[:, None] * D1cb)) @ Mb_3a, Re1 * Rb)
            Bu_3a = Phi_MAD / (np.pi * (rout_rg * rg)**2 * (2.0 * pe1[0] / rout_rg**2))
            ell_req_3a = (Bu_3a / B_obs)**(2.0 / 3.0)
            assert 1.02 < fv_req_3a < 1.06 and 0.35 < ell_req_3a < 0.40
            q_2d_sl = brentq(lambda q: Rm_2d_slab(q, h_v) - 1.5 * PM_MAD, 0.05, 1.95)
            q_2d_ga = brentq(lambda q: Rm_2d_gauss(q, h_v) - 1.5 * PM_MAD, 0.05, 1.95)
            assert 1.18 < q_2d_sl < 1.20 and 1.16 < q_2d_ga < 1.18
            print(f"    M87* 3D_avg marginal threshold at 100 uG: needs f_vert >= {fv_req_3a:.3f} (at ell=0.3 r_B) or ell_Phi >= {ell_req_3a:.3f} r_B (at f_vert=1.0).")
            print(f"    M87* 2D wedge-ODE exponents at Rm_r=4.5, h=0.40: q_2D_slab={q_2d_sl:.3f}, q_2D_gauss={q_2d_ga:.3f}.")

    # 6b. GX 339-4 Hard, GX 339-4 Soft, Luminous Thin-Disk Quasar
    other_cases = [
        ("GX 339-4 Hard (inner)", 8.0,   0.02, 0.35, 0.3, 50.0,  0.10),
        ("GX 339-4 Soft (thin)",  8.0,   0.20, 0.03, 0.0, 1e5,   0.03),
        ("Luminous Quasar",       1e8,   0.30, 0.03, 0.0, 1e4,   0.03),
    ]
    for name, M_msun, mdot, h_v, s_v, rout_rg, a_std in other_cases:
        r_in_rg = 2.0
        Rb, Reb, dRb, _, D1cb, D1upb = build_grid_and_diffs(r_in_rg, rout_rg, N=180)
        invRb = 1.0 / Rb
        Mb_th = build_M_thin(Rb, dRb)
        Mb_3m = build_M_3d(Rb, Reb, h_v, "midplane")
        Mb_3a = build_M_3d(Rb, Reb, h_v, "z_avg")
        M_g = M_msun * M_SUN
        rg = G_CGS * M_g / C_CGS**2
        tg = rg / C_CGS
        L_edd = 4.0 * np.pi * G_CGS * M_g * M_P * C_CGS / SIGMA_T
        Mdot_BH = mdot * (L_edd / (ETA_RAD * C_CGS**2))
        Phi_MAD = PHI_MAD * np.sqrt(Mdot_BH * rg**2 * C_CGS)
        Mdot_out = Mdot_BH * (rout_rg / r_in_rg)**s_v
        eps_v = min(1.5 * a_std * h_v**2, 0.3)
        P_out = Mdot_out * h_v * (C_CGS * rout_rg**(-0.5)) / (4.0 * np.pi * eps_v * (rout_rg * rg)**2)
        bp_d = (C_dyn_3g * np.sqrt(PM_MAD * c_alpha_3g_050) * h_v)**(-4.0)
        a_d = c_alpha_3g_050 / np.sqrt(bp_d)
        pref_d = 2.0 * C_dyn_3g * np.sqrt(PM_MAD * h_v / 3.0)
        rhs_d = pref_d * (Rb**(-0.25)) * ((Rb / Rb[0])**(0.5 * s_v))
        qc = 1.25 - 0.5 * s_v
        fv_c_th = K_hankel(qc) / (1.5 * PM_MAD * h_v)
        fv_c_3m = K_thick_BS(qc, h_v, "midplane") / (1.5 * PM_MAD * h_v)
        fv_c_3a = K_thick_BS(qc, h_v, "z_avg") / (1.5 * PM_MAD * h_v)
        print(f"  {name} (Phi_MAD={Phi_MAD:.2e} G cm^2, h={h_v}, s={s_v}, r_out={rout_rg:.1e} r_g, "
              f"fv_crit[th/3m/3a]={fv_c_th:.2f}/{fv_c_3m:.2f}/{fv_c_3a:.2f}):")
        for fv in [1.0, 2.0]:
            R_eff = 1.5 * PM_MAD * fv * h_v
            Lc = R_eff * (invRb[:, None] * D1cb)
            Lu = R_eff * (invRb[:, None] * D1upb)
            Gw = (4.0 / 9.0) * 0.1 / (PM_MAD * (fv**2) * a_d * h_v**3)
            R0_loc = min(20.0, 0.5 * rout_rg)
            tag = "BASE" if fv == 1.0 else "SENS"
            for mname, mode_key, Mmat in [("thin  ", "thin", Mb_th), ("3D_mid", "midplane", Mb_3m), ("3D_avg", "z_avg", Mb_3a)]:
                q_ex = solve_q_3d(R_eff, h_v, mode_key)
                Delta = q_ex - qc
                pe = 0.5 * Rb**2 + Mmat @ np.linalg.solve(np.diag(Rb) - Lc @ Mmat, R_eff * Rb)
                fc = 2.0 * pe[0] / (rout_rg**2)
                Bu = Phi_MAD / (np.pi * (rout_rg * rg)**2 * fc)
                betac = 8.0 * np.pi * P_out / (Bu**2)
                pd_c = 2.0 * np.pi * (Mmat @ np.linalg.solve(np.diag(Rb) - Lc @ Mmat, rhs_d))[0]
                pd_u = 2.0 * np.pi * (Mmat @ np.linalg.solve(np.diag(Rb) - Lu @ Mmat, rhs_d))[0]
                t_dyn_s = ((PHI_MAD / (2.0 * np.pi * np.sqrt(3.0) * fv)) * (np.sqrt(bp_d) / (np.sqrt(a_d) * h_v**1.5)) * (R0_loc**0.75) * ((R0_loc / r_in_rg)**(2.0 - q_ex - 0.5 * s_v))) * tg
                if "Hard" in name:
                    assert Delta > 0.0 and pd_c < 15.0 and pd_u < 15.0
                else:
                    assert Delta < -0.95 and betac < 1e-5 and pd_c < 1.0 and pd_u < 1.0 and Gw > 1e5
                assert abs(pd_c - pd_u) / max(pd_c, pd_u) < 0.03
                print(f"    [{tag} f={fv:.0f} {mname}]: q={q_ex:.3f}, Delta={Delta:+.3f}, B_u={Bu:.2e} G (beta_c={betac:.2e}) | "
                      f"phi_dyn(c/u)={pd_c:5.2f}/{pd_u:5.2f}, t_dyn={t_dyn_s:.2e} s, Gw={Gw:.2e}")

    # 6c. Minimum radial extent r_tr^min for GX 339-4 Hard dynamo ceiling to reach phi_MAD = 50
    h_gx, s_gx = 0.35, 0.3
    pref_gx = 2.0 * C_dyn_3g * np.sqrt(PM_MAD * h_gx / 3.0)

    def gx_ceil(rout_try, fv, mode_key):
        Rx, Rex, dRx, _, D1cx, _ = build_grid_and_diffs(2.0, rout_try, N=160)
        Mx = build_M_thin(Rx, dRx) if mode_key == "thin" else build_M_3d(Rx, Rex, h_gx, mode_key)
        invRx = 1.0 / Rx
        Re = 1.5 * PM_MAD * fv * h_gx
        rhsx = pref_gx * (Rx**(-0.25)) * ((Rx / Rx[0])**(0.5 * s_gx))
        Lx = Re * (invRx[:, None] * D1cx)
        return 2.0 * np.pi * (Mx @ np.linalg.solve(np.diag(Rx) - Lx @ Mx, rhsx))[0]

    print("  GX 339-4 Hard radial-extent requirement for phi_dyn = 50 (h=0.35, s=0.3):")
    rtr_th_f1 = brentq(lambda r: gx_ceil(r, 1.0, "thin") - PHI_MAD, 50.0, 5e5, rtol=1e-3)
    p3m_5e5_f1 = gx_ceil(5e5, 1.0, "midplane")
    p3a_5e5_f1 = gx_ceil(5e5, 1.0, "z_avg")
    rtr_th_f2 = brentq(lambda r: gx_ceil(r, 2.0, "thin") - PHI_MAD, 50.0, 5e4, rtol=1e-3)
    rtr_3m_f2 = brentq(lambda r: gx_ceil(r, 2.0, "midplane") - PHI_MAD, 50.0, 5e4, rtol=1e-3)
    rtr_3a_f2 = brentq(lambda r: gx_ceil(r, 2.0, "z_avg") - PHI_MAD, 50.0, 5e4, rtol=1e-3)
    assert 1e4 < rtr_th_f1 < 2e4 and p3m_5e5_f1 < PHI_MAD and p3a_5e5_f1 < PHI_MAD
    assert 400.0 < rtr_th_f2 < 800.0 and 900.0 < rtr_3m_f2 < 1400.0 and 1300.0 < rtr_3a_f2 < 2000.0
    print(f"    f_vert=1.0: thin needs r_tr >= {rtr_th_f1:.0f} r_g; 3D_mid/3D_avg reach only {p3m_5e5_f1:.1f}/{p3a_5e5_f1:.1f} < 50 even at r_tr=5e5 r_g.")
    print(f"    f_vert=2.0: requires r_tr >= {rtr_th_f2:.0f} r_g (thin), {rtr_3m_f2:.0f} r_g (3D_mid), {rtr_3a_f2:.0f} r_g (3D_avg).")

    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {dt:.2f} s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
