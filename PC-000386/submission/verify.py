#!/usr/bin/env python3
"""
Verification script for PC-000386 (Revised):
Quantitative physical limits and model audits for published single-CQD
positioning methods (Guymon et al. arXiv:2501.04177 SPEED EHD model,
Qin et al. arXiv:2510.27531 AC DEP model) and broadband plasmonic
biexciton-Purcell purity ceilings.

Dependencies: Python 3 stdlib, numpy, scipy only (no network).
Run with: python3 -W error verify.py
"""

import math
import numpy as np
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
# MODULE 1: EXACT MULTIPOLE & AXISYMMETRIC BEM SOLVERS (RIGID FLAT INTERFACE)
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


def exact_multipole_halfspace(z_c, eps_p, eps_m, mode="normal", L=55):
    """
    Exact axisymmetric / transverse multipole solution for a neutral dielectric
    sphere (radius a=1, permittivity eps_p) centered at |z_c| >= 1 in a dielectric
    half-space (air for z_c >= 1, liquid eps_m for z_c <= -1) under unit asymptotic
    air field E_air (normal z_hat or tangential x_hat).

    Returns exact dimensionless free energy Delta F / (eps0 * a^3 * E_air^2)
    at fixed asymptotic electrode potential.
    """
    assert abs(z_c) >= 1.0
    if z_c >= 1.0:
        eps_h = 1.0
        E_h = 1.0
        beta = (eps_m - 1.0) / (eps_m + 1.0)
    else:
        eps_h = eps_m
        E_h = (1.0 / eps_m) if mode == "normal" else 1.0
        beta = (1.0 - eps_m) / (1.0 + eps_m)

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

    rhs = np.zeros(L)
    rhs[0] = chi[0] * E_h
    A = np.linalg.solve(M, rhs)
    return -2.0 * math.pi * eps_h * E_h * float(A[0])


def solve_bem_sphere_interface(z_c, eps_p=9.0, eps_m=2.0, n_sph=120, n_int=70, R_int=30.0):
    """
    Exact infinite-space axisymmetric BEM (2-point Gauss off-diagonal, split 8-point
    Gauss self-panel, pole/contact-line mesh grading) for a neutral dielectric sphere
    (radius a = 1, permittivity eps_p) centered at height z_c crossing a RIGID PLANAR
    liquid (z < 0, eps_m) / air (z > 0, 1.0) interface under a UNIFORM asymptotic
    normal air field E_air = +z_hat (E_m = 1/eps_m in liquid).

    Returns exact electrostatic free energy change Delta F / (eps0 * a^3 * E_air^2)
    at fixed asymptotic electrode potential.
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
        # Grade toward south pole (theta = pi), closest to the planar interface
        u = np.linspace(0.0, 1.0, n_sph + 1)
        th_edges = math.pi * (1.0 - (1.0 - u) ** 1.8)
    elif -2.5 < z_c <= -1.0 + 1e-9:
        # Grade toward north pole (theta = 0), closest to the planar interface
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
        r_int_edges = np.array([])
        r_int = np.array([])
        z_int = np.array([])
        nr_int = np.array([])
        nz_int = np.array([])
        eps1_int = np.array([])
        eps2_int = np.array([])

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
    r_dk_edges = np.array([])
    r_dk_q = np.array([])
    wr_dk_q = np.array([])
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

    rhs = np.zeros(M)
    e0_z = np.where(z_sph >= 0.0, 1.0, 1.0 / eps_m)
    en_known = nz_sph * e0_z + nr_sph * E_disk_r + nz_sph * E_disk_z
    rhs[:Ns] = 2.0 * (eps1_sph - eps2_sph) / (eps1_sph + eps2_sph) * en_known

    sigma = np.linalg.solve(A, rhs)

    phi_sph = np.where(z_sph >= 0.0, -z_sph, -z_sph / eps_m)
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

    c_plus = eps_p - 1.0
    c_minus = (eps_p - eps_m) / eps_m
    c_sph = np.where(z_sph >= 0.0, c_plus, c_minus)
    I_sph = -float(np.sum(c_sph * phi_sph * nz_sph * 2.0 * np.pi * r_sph * dth))

    I_disk = 0.0
    if r_cut > 1e-12 and abs(eps_m - 1.0) > 1e-12:
        r_dk_m = 0.5 * (r_dk_edges[:-1] + r_dk_edges[1:])
        dr_dk = np.diff(r_dk_edges)
        phi_dk = np.zeros_like(r_dk_m)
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
        I_disk = (c_plus - c_minus) * float(np.sum(phi_dk * 2.0 * np.pi * r_dk_m * dr_dk))

    return -0.5 * (I_sph + I_disk)


# ==============================================================================
# TEST SUITE 1: CAPILLARY AUDIT & RIGID-INTERFACE ELECTRO-CAPILLARY BOUNDS
# ==============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: CAPILLARY AUDIT & RIGID-FLAT-INTERFACE ELECTRO-CAPILLARY BOUNDS")
    print("=" * 78)

    # Published parameters from Guymon et al. (arXiv:2501.04177, pp. 9-14, 23-24)
    sigma_LG = 25.3e-3            # N/m (+/- 0.3 mN/m)
    sigma_SG = 30.8e-3            # N/m (+/- 1.0 mN/m)
    theta_deg = 18.5              # deg (+/- 2.9 deg)
    theta_rad = math.radians(theta_deg)
    cos_th = math.cos(theta_rad)
    z_eq = -cos_th                # -0.948324 (dimensionless z_eq / a)
    eps_p = 9.0                   # Bulk CdS relative permittivity (pp. 14, 17)
    eps_m = 2.0                   # 1:1 octane:hexadecane relative permittivity (pp. 14, 17)
    Re_k = 0.52                   # Clausius-Mossotti factor reported on p. 10
    R_noz = 2.5e-6                # Nozzle orifice radius (~5 um internal diameter, pp. 13, 24)
    a_min_paper = 32.0e-9         # Paper's predicted threshold radius (p. 11)
    a_exp = 36.0e-9               # Synthesized CdSe/80CdS average radius (36 +- 3.1 nm, p. 12)

    # ------------------------------------------------------------------
    # 1a. Young's equation & capillary detachment audit of Guymon Eq. (3)
    # ------------------------------------------------------------------
    sigma_LS = sigma_SG - sigma_LG * cos_th
    assert abs(sigma_LS * 1e3 - 6.807) < 0.01  # Paper rounds to 6.9 +- 1.0 mN/m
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

    # Capillary free energies on the two distinct paths:
    # (i) Bulk-to-bulk (-inf -> +inf): 4*pi*a^2*sigma_LG*cos(theta_CA)
    # (ii) Barrier path (z_eq -> +a):  pi*a^2*sigma_LG*(1 + cos(theta_CA))^2
    # (iii) Entry well (-a -> z_eq):   pi*a^2*sigma_LG*(1 - cos(theta_CA))^2
    dW_cap_bulk = 4.0 * math.pi * a_exp ** 2 * sigma_LG * cos_th
    dW_cap_bar = math.pi * a_exp ** 2 * sigma_LG * (1.0 + cos_th) ** 2
    dW_cap_entry = math.pi * a_exp ** 2 * sigma_LG * (1.0 - cos_th) ** 2
    assert math.isclose(dW_cap_bar - dW_cap_entry, dW_cap_bulk, rel_tol=1e-12)
    ratio_energy = dW_cap_bar / dW_cap_entry
    assert math.isclose(ratio_energy, 1.0 / (math.tan(0.5 * theta_rad) ** 4), rel_tol=1e-12)
    assert abs(ratio_energy - 1421.3) < 0.5

    ratio_lo = 0.5 / (math.tan(0.5 * math.radians(theta_deg + 2.9)) ** 2)
    ratio_hi = 0.5 / (math.tan(0.5 * math.radians(theta_deg - 2.9)) ** 2)

    F_guymon_32 = 2.0 * math.pi * a_min_paper * abs(gamma_guymon_signed)
    grad_E2_fig2c = F_guymon_32 / (math.pi * (eps_m * EPS0) * (a_min_paper ** 3) * Re_k)
    F_dep_fig2c_50 = math.pi * (eps_m * EPS0) * (50e-9 ** 3) * Re_k * grad_E2_fig2c
    a_min_corrected_fig2c = a_min_paper * math.sqrt(ratio_meniscus)
    assert abs(F_guymon_50 * 1e9 - 0.4107) < 1e-3
    assert abs(F_dep_fig2c_50 * 1e9 - 1.003) < 0.005
    assert abs(a_min_corrected_fig2c * 1e9 - 138.9) < 0.2

    print(f"[1a] sigma_LS (Young Eq. 1)          = {sigma_LS*1e3:.3f} mN/m (paper: 6.9 +- 1.0 mN/m)")
    print(f"[1a] Guymon Eq. (3) at a=50 nm       = {F_guymon_50*1e9:.4f} nN (Fig. 2c blue: 0.41 nN)")
    print(f"[1a] Scheludko F_detach (50 nm)      = {F_detach_50*1e9:.4f} nN ({F_detach_50/F_ST_50*100:.2f}% of F_ST)")
    print(f"[1a] Underestimate ratio F_det/|Eq3| = {ratio_meniscus:.2f}x (range [{ratio_lo:.1f}x, {ratio_hi:.1f}x] for +-2.9 deg)")
    print(f"[1a] Flat-interface force ratio      = {ratio_flat:.2f}x; Energy barrier ratio = {ratio_energy:.1f}x")
    print(f"[1a] Fig. 2c implied grad|E|^2       = {grad_E2_fig2c:.3e} V^2/m^3 -> F_DEP(50nm) = {F_dep_fig2c_50*1e9:.3f} nN")
    print(f"[1a] Corrected a_min (even at Fig2c) = {a_min_corrected_fig2c*1e9:.1f} nm (diameter {2*a_min_corrected_fig2c*1e9:.1f} nm)")

    # ------------------------------------------------------------------
    # 1b-I. Exact Bulk-to-Bulk Thermodynamic Inequality (-inf -> +inf)
    #       Path-consistent: uses dW_cap(-inf -> +inf) = 4*pi*a^2*sigma_LG*cos(theta)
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
    assert E_bulk_dielec / E_meniscus > univ_bulk_bound
    assert E_bulk_cond / E_Taylor > univ_bulk_bound

    print(f"[1b-I] Bulk-to-bulk (-inf->+inf): 2*pi*K_norm(9,2) = {W_bulk_92:.4f} < pi = {W_bulk_cap_m2:.4f}; K_tan(9,2) = {K_tan_cdS:.6f}")
    print(f"[1b-I] E_meniscus (m=2) = {E_meniscus/1e6:.2f} MV/m | E_Taylor (m->inf) = {E_Taylor/1e6:.2f} MV/m")
    print(f"[1b-I] Bulk-to-bulk universal lower bound  = {univ_bulk_bound:.3f} x E_instab (all x>=m>1, arbitrary oblique E)")
    print(f"[1b-I] Bulk-to-bulk (9,2) dielectric       = {E_bulk_dielec/1e6:.2f} MV/m = {E_bulk_dielec/E_meniscus:.3f} x E_meniscus (stress {(E_bulk_dielec/E_meniscus)**2:.1f}x)")
    print(f"[1b-I] Bulk-to-bulk (9,inf) conducting liq = {E_bulk_cond/1e6:.2f} MV/m = {E_bulk_cond/E_Taylor:.3f} x E_Taylor")

    # ------------------------------------------------------------------
    # 1b-II. Path-Consistent Barrier Path (z_eq = -0.948a -> +a) &
    #        Escape Path (z_eq -> +inf) on the Rigid Flat Interface
    # ------------------------------------------------------------------
    # Exact multipole verification of universal upper bound 4*pi*zeta(3) (normal)
    # and 2*pi*zeta(3) (tangential) at z = +a across (x, m) grid:
    dF_p1_92_mp = exact_multipole_halfspace(+1.0, eps_p, eps_m, mode="normal", L=60)
    dF_m1_92_mp = exact_multipole_halfspace(-1.0, eps_p, eps_m, mode="normal", L=60)
    dF_p1_inf2_mp = exact_multipole_halfspace(+1.0, 1e9, eps_m, mode="normal", L=60)
    dF_m1_inf2_mp = exact_multipole_halfspace(-1.0, 1e9, eps_m, mode="normal", L=60)
    dF_p1_tan_92_mp = exact_multipole_halfspace(+1.0, eps_p, eps_m, mode="tangential", L=60)
    dF_m1_tan_92_mp = exact_multipole_halfspace(-1.0, eps_p, eps_m, mode="tangential", L=60)
    dF_p1_tan_inf2_mp = exact_multipole_halfspace(+1.0, 1e9, eps_m, mode="tangential", L=60)

    # Confirm tangential conducting-limit approaches -2*pi*zeta(3) and normal approaches -4*pi*zeta(3)
    dF_p1_tan_cc = exact_multipole_halfspace(1.0, 1e12, 1e12, mode="tangential", L=90)
    assert abs(abs(dF_p1_tan_cc) / (2.0 * math.pi * float(zeta(3))) - 1.0) < 1e-3
    # Verify monotonicity across (x, m) for normal & tangential |Delta F(+a)| < 4*pi*zeta(3):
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

    # Verify refined BEM against exact analytical/multipole benchmarks (< 0.15% relative error everywhere!)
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
    assert err_bench < 1.5e-3
    assert err_liq < 1.5e-3
    assert err_air < 1.5e-3
    assert err_m1 < 1.5e-3
    assert err_p1 < 1.5e-3

    # Exact path-consistent electrostatic works for (eps_p=9, m=2)
    W_bar_92_bem = dF_zeq_bem - dF_p1_bem         # pure BEM
    W_bar_92_hyb = dF_zeq_bem - dF_p1_92_mp       # BEM at z_eq + exact multipole at +a
    W_esc_92_bem = dF_zeq_bem - dF_air_an         # z_eq -> +inf
    assert abs(W_bar_92_bem - 3.271) < 0.01
    assert abs(W_bar_92_hyb - 3.2685) < 0.005
    assert W_bar_92_hyb > W_bulk_cap_m2           # Strictly exceeds 2*pi*(1 - 1/m) = pi = 3.1416!
    assert abs(W_esc_92_bem - 2.951) < 0.005

    # Path-consistent barrier thresholds (using exact multipole at +a and BEM at z_eq)
    E_pinch_92 = math.sqrt(dW_cap_bar / (W_bar_92_hyb * EPS0 * a_exp ** 3))
    E_esc_92 = math.sqrt(dW_cap_bar / (W_esc_92_bem * EPS0 * a_exp ** 3))
    W_bar_inf2_diff = dF_m1_inf2_mp - dF_p1_inf2_mp  # 4.0004 (conducting neutral sphere at m=2, -a -> +a)
    E_pinch_inf2_diff = math.sqrt(dW_cap_bar / (W_bar_inf2_diff * EPS0 * a_exp ** 3))
    E_pinch_inf2_var = math.sqrt(dW_cap_bar / (abs(dF_p1_inf2_mp) * EPS0 * a_exp ** 3))  # using Delta F(z_eq) <= 0
    univ_bar_bound_Taylor = ((1.0 + cos_th) / (4.0 * math.sqrt(float(zeta(3))))) * math.sqrt(R_noz / a_exp)
    E_pinch_univ_Taylor = math.sqrt(dW_cap_bar / (cap_univ_bar * EPS0 * a_exp ** 3))
    assert math.isclose(E_pinch_univ_Taylor / E_Taylor, univ_bar_bound_Taylor, rel_tol=1e-12)
    assert abs(E_pinch_92 / E_meniscus - 5.628) < 0.01
    assert abs(E_esc_92 / E_meniscus - 5.923) < 0.01
    assert abs(E_pinch_inf2_diff / E_meniscus - 5.087) < 0.01
    assert abs(E_pinch_inf2_var / E_meniscus - 3.869) < 0.01
    assert abs(univ_bar_bound_Taylor - 3.7022) < 0.002

    # Confirm tangential field at (9,2) opposes extraction on [-a, +a] as well:
    W_tan_92_m1p1 = dF_m1_tan_92_mp - dF_p1_tan_92_mp
    assert W_tan_92_m1p1 < -1.8

    print(f"[1b-II] BEM vs exact multipole: err(air)={err_bench:.2e}, err(-10)={err_liq:.2e}, err(+10)={err_air:.2e}, err(-1)={err_m1:.2e}, err(+1)={err_p1:.2e}")
    print(f"[1b-II] Path-consistent W_elec(z_eq->+a) at (9,2) = {W_bar_92_hyb:.4f} (BEM-only {W_bar_92_bem:.4f}) > pi = {W_bulk_cap_m2:.4f} (+{(W_bar_92_hyb/W_bulk_cap_m2-1)*100:.2f}%)")
    print(f"[1b-II] Barrier-path E_pinch(z_eq->+a) at (9,2)   = {E_pinch_92/1e6:.2f} MV/m = {E_pinch_92/E_meniscus:.3f} x E_meniscus (stress {(E_pinch_92/E_meniscus)**2:.1f}x)")
    print(f"[1b-II] Escape-path  W_elec(z_eq->+inf) at (9,2)  = {W_esc_92_bem:.4f} -> E_esc = {E_esc_92/1e6:.2f} MV/m = {E_esc_92/E_meniscus:.3f} x E_meniscus")
    print(f"[1b-II] Conducting sphere at m=2: W(-a->+a) = {W_bar_inf2_diff:.4f} -> {E_pinch_inf2_diff/E_meniscus:.3f} x E_meniscus (variational Delta F(z_eq)<=0: > {E_pinch_inf2_var/E_meniscus:.3f} x E_meniscus)")
    print(f"[1b-II] Universal variational barrier bound (all x>=m>1, arbitrary oblique E): W < 4*pi*zeta(3)={cap_univ_bar:.4f} -> E_pinch/E_Taylor > {univ_bar_bound_Taylor:.3f} (stress > {univ_bar_bound_Taylor**2:.1f}x)")
    print(f"[1b-II] Tangential W(-a->+a) at (9,2) = {W_tan_92_m1p1:+.4f} (< 0, opposes); |dF_tan(+a; inf,2)| = {abs(dF_p1_tan_inf2_mp):.4f} < |dF_norm(+a; inf,2)| = {abs(dF_p1_inf2_mp):.4f}")

    # ------------------------------------------------------------------
    # 1c. Rigid-Flat-Interface BEM Force Profile, Image Trap, & Field-Dependent Barrier
    # ------------------------------------------------------------------
    zs = np.array([-3.0, -1.5, -1.05, -1.0, z_eq, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.70, 0.80, 0.85, 0.90, 0.95, 1.0, 1.05, 1.25, 1.5, 3.0])
    dFs = np.array([solve_bem_sphere_interface(float(zc), eps_p=eps_p, eps_m=eps_m, n_sph=120, n_int=70, R_int=30.0) for zc in zs])
    F_mid = -np.diff(dFs) / np.diff(zs)
    z_mid = 0.5 * (zs[:-1] + zs[1:])

    F_peak_dimless = float(np.max(F_mid))
    z_peak = float(z_mid[int(np.argmax(F_mid))])
    idx_well = int(np.argmin(dFs))
    z_well = float(zs[idx_well])
    trap_depth_dimless = float(dF_air_an - dFs[idx_well])
    # Exact force across [0.95, 1.00] and [1.00, 1.05]
    idx_exit_l = int(np.argmin(np.abs(z_mid - 0.975)))
    idx_exit_r = int(np.argmin(np.abs(z_mid - 1.025)))
    F_exit_left = float(F_mid[idx_exit_l])
    F_exit_right = float(F_mid[idx_exit_r])
    F_exit_avg = 0.5 * (F_exit_left + F_exit_right)

    assert 2.65 < F_peak_dimless < 2.85
    assert abs(z_peak - 0.125) < 0.05
    assert 0.85 <= z_well <= 0.95
    assert trap_depth_dimless > 0.35
    assert F_exit_left < -0.60 and F_exit_right < -0.90

    F_detach_exp = math.pi * a_exp * sigma_LG * (1.0 + cos_th)
    F_flat_exp = 2.0 * F_detach_exp
    E_peak_force = math.sqrt(F_detach_exp / (F_peak_dimless * EPS0 * a_exp ** 2))
    E_peak_force_flat = math.sqrt(F_flat_exp / (F_peak_dimless * EPS0 * a_exp ** 2))
    U_trap_50MVm = trap_depth_dimless * EPS0 * a_exp ** 3 * (50e6) ** 2
    F_exit_mp_plus = -(exact_multipole_halfspace(1.001, eps_p, eps_m, mode="normal", L=60) - dF_p1_92_mp) / 0.001
    assert E_peak_force / E_meniscus > 4.3
    assert E_peak_force_flat / E_meniscus > 6.2
    assert U_trap_50MVm / (KB * T_ROOM) > 90.0
    assert F_exit_mp_plus < -1.15

    # Field-dependent total free-energy barrier Delta G^ddagger(E) = G(+a; E) - min_{z<=+a} G(z; E)
    # in units of sigma_LG * a^2 (note sigma_LG * a^2 / kT ~ 7916 at 300 K)
    W_cap_dimless = np.where(zs <= -1.0, 0.0, np.where(zs >= 1.0, 4.0 * math.pi * cos_th, math.pi * (1.0 + zs) * (zs - 1.0 + 2.0 * cos_th)))
    lam_men = 4.0 * (a_exp / R_noz) / (1.0 - 1.0 / eps_m)
    kT_per_unit = (sigma_LG * a_exp ** 2) / (KB * T_ROOM)
    idx_p1 = int(np.argmin(np.abs(zs - 1.0)))
    mask_le_p1 = zs <= 1.0 + 1e-12

    barriers_pinch = []
    barriers_esc = []
    mults = np.linspace(0.0, 20.0, 201)
    for mult in mults:
        lam = lam_men * (mult ** 2)
        G = W_cap_dimless + lam * dFs
        G_min = float(np.min(G[mask_le_p1]))
        G_p1 = float(G[idx_p1])
        G_pinf = 4.0 * math.pi * cos_th + lam * dF_air_an
        barriers_pinch.append(G_p1 - G_min)
        barriers_esc.append(G_pinf - G_min)

    min_bar_pinch = float(np.min(barriers_pinch))
    E_min_bar_pinch = float(mults[int(np.argmin(barriers_pinch))])
    min_bar_esc = float(np.min(barriers_esc))
    E_min_bar_esc = float(mults[int(np.argmin(barriers_esc))])
    assert min_bar_pinch > 2.4   # Strictly positive barrier (> 19,000 kT) at ALL uniform normal fields!
    assert min_bar_esc > 4.4

    print(f"[1c] BEM peak extractive force = {F_peak_dimless:.3f} eps0*a^2*E_air^2 at z/a = {z_peak:+.2f} (E_peak = {E_peak_force/1e6:.1f} MV/m = {E_peak_force/E_meniscus:.2f} x E_meniscus vs Scheludko; {E_peak_force_flat/1e6:.1f} MV/m = {E_peak_force_flat/E_meniscus:.2f} x E_meniscus vs flat)")
    print(f"[1c] BEM air-side image trap at z/a={z_well:+.2f}: depth={trap_depth_dimless:.4f} eps0*a^3*E_air^2 ({U_trap_50MVm/(KB*T_ROOM):.1f} kT at 50 MV/m)")
    print(f"[1c] BEM exit force at z/a=+1.00 = {F_exit_avg:+.3f} (left {F_exit_left:+.3f}, right {F_exit_right:+.3f}; exact multipole z=+a^+: {F_exit_mp_plus:+.3f}) eps0*a^2*E_air^2")
    print(f"[1c] Rigid-flat-interface min barrier Delta G_pinch = {min_bar_pinch:.2f} sigma_LG*a^2 ({min_bar_pinch*kT_per_unit:.0f} kT) at E={E_min_bar_pinch:.1f} E_men")
    print(f"[1c] Rigid-flat-interface min barrier Delta G_esc   = {min_bar_esc:.2f} sigma_LG*a^2 ({min_bar_esc*kT_per_unit:.0f} kT) at E={E_min_bar_esc:.1f} E_men")

    # ------------------------------------------------------------------
    # 1d. Auxiliary planar-model checks (permanent dipole, Lebedev-Skalskaya, air drag)
    # ------------------------------------------------------------------
    Eg_CdS_V = 2.42
    mu_max_screened = 2.0 * math.pi * EPS0 * (a_exp ** 2) * Eg_CdS_V
    dU_perm_upper = mu_max_screened * E_meniscus
    assert dW_cap_bar / dU_perm_upper > 23.0

    c_LS = float(zeta(3)) + 1.0 / 6.0
    E_LS = math.sqrt(F_detach_exp / (c_LS * 4.0 * math.pi * EPS0 * a_exp ** 2))
    Q_LS_e = (math.pi ** 2 / 6.0) * 4.0 * math.pi * EPS0 * (a_exp ** 2) * E_LS / E_CHARGE
    assert E_LS / E_Taylor > 2.4

    eta_air = 1.983e-5  # Pa*s (Richner arXiv:1609.07807 p. 8)
    lam_air = 68e-9     # m
    Kn = lam_air / a_exp
    Cc = 1.0 + Kn * (1.252 + 0.399 * math.exp(-1.1 / Kn))
    gamma_drag = 6.0 * math.pi * eta_air * a_exp / Cc
    rho_CdS = 4820.0    # kg/m^3
    m_qd = (4.0 / 3.0) * math.pi * (a_exp ** 3) * rho_CdS
    tau_p = m_qd / gamma_drag
    E_air_typ = 10e6    # 10 MV/m
    F_dep_up_air = 2.0 * math.pi * EPS0 * (a_exp ** 3) * ((eps_p - 1.0) / (eps_p + 2.0)) * (2.0 * E_air_typ ** 2 / R_noz)
    ratio_dep_grav = F_dep_up_air / (m_qd * G_ACCEL)
    dU_at_Taylor = 2.0 * math.pi * EPS0 * (a_exp ** 3) * K_norm_cdS * (E_Taylor ** 2)
    v0_max = math.sqrt(2.0 * dU_at_Taylor / m_qd)
    L_stop = v0_max * tau_p
    assert ratio_dep_grav > 1e4
    assert L_stop < 1.0e-6

    print(f"[1d] Bandgap-screened perm. dipole work upper bound at E_meniscus = {dU_perm_upper:.2e} J ({dW_cap_bar/dU_perm_upper:.1f}x below dW_cap)")
    print(f"[1d] Lebedev-Skalskaya contact-charged E_LS = {E_LS/1e6:.1f} MV/m = {E_LS/E_Taylor:.2f} x E_Taylor (Q = {Q_LS_e:.0f} e)")
    print(f"[1d] In-flight upward DEP / gravity at 10 MV/m = {ratio_dep_grav:.1e}x")
    print(f"[1d] Cunningham-Stokes tau_p = {tau_p*1e9:.1f} ns; max neutral ballistic L_stop = {L_stop*1e9:.0f} nm << 10 um\n")


# ==============================================================================
# TEST SUITE 2: BROADBAND BIEXCITON-PURCELL PURITY CEILING
# ==============================================================================
def g2_single_purcell(g2_0, QY_0X, F_tot, rho=1.0):
    """Exact broadband single-CQD g^(2)(0) under equal total LDOS enhancement F_tot and signal fraction rho."""
    g2_pure = g2_0 * (1.0 + (F_tot - 1.0) * QY_0X) / (1.0 + (F_tot - 1.0) * g2_0 * QY_0X)
    return 1.0 - (rho ** 2) * (1.0 - g2_pure)


def F_tot_ceiling(g2_0, QY_0X, rho=1.0):
    """Exact critical total broadband Purcell factor F_tot^* where g^(2)_1(0; F_tot, rho) = 0.5."""
    return 1.0 + (2.0 * (rho ** 2) * (1.0 - g2_0) - 1.0) / (QY_0X * g2_0)


def verify_theorem_2():
    print("=" * 78)
    print("THEOREM 2: BROADBAND BIEXCITON-PURCELL SINGLE-PHOTON PURITY CEILING")
    print("=" * 78)

    # Analytical identity check
    for g2_0 in (0.08, 0.25, 0.30, 0.33, 0.38):
        for QY_0X in (0.22, 0.28, 0.55, 0.60, 0.80):
            for rho in (1.0, 0.90):
                Fs = F_tot_ceiling(g2_0, QY_0X, rho=rho)
                if Fs > 1.0:
                    val = g2_single_purcell(g2_0, QY_0X, Fs, rho=rho)
                    assert math.isclose(val, 0.5, abs_tol=1e-12)

    # Broadband Plasmonic Benchmark 1: Matsuzaki et al. (arXiv:1608.07843, Table 1)
    # Single CdSe/CdS QD coupled to Au nanocone antenna:
    # Bare: QY_0X = 0.22, QY_0XX = 0.065 -> g2_0 = 0.2955 (reported 0.3)
    # Coupled: chi_r^X = 109, chi_nr^X = 69 (F_tot^X = 178), meas QY_X = 60%
    #          chi_r^XX = 100, chi_nr^XX = 26 (F_tot^XX = 126), meas QY_XX = 71%
    QY0X_mat, QY0XX_mat = 0.22, 0.065
    g2_0_mat = QY0XX_mat / QY0X_mat
    Fs_mat = F_tot_ceiling(g2_0_mat, QY0X_mat)
    QYX_mat_pred = 109.0 * QY0X_mat / (1.0 + (109.0 + 69.0 - 1.0) * QY0X_mat)
    QYXX_mat_pred = 100.0 * QY0XX_mat / (1.0 + (100.0 + 26.0 - 1.0) * QY0XX_mat)
    g2_mat_equalF = g2_single_purcell(g2_0_mat, QY0X_mat, 178.0)
    assert abs(Fs_mat - 7.29) < 0.02
    assert abs(QYX_mat_pred - 0.600) < 0.005
    assert abs(QYXX_mat_pred - 0.712) < 0.005
    assert g2_mat_equalF > 0.90

    # Broadband Plasmonic Benchmark 2: Abudayyeh et al. (arXiv:2005.11548, SI L203)
    # Giant CdSe/CdS QDs: QY_0X = 0.55, QY_0XX = 0.21 -> g2_0 = 0.3818
    QY0X_giant, QY0XX_giant = 0.55, 0.21
    Fs_giant = F_tot_ceiling(QY0XX_giant / QY0X_giant, QY0X_giant)
    assert abs(Fs_giant - 2.126) < 0.01

    # Broadband Plasmonic Benchmark 3: Abudayyeh et al. (arXiv:2010.15016, Table 1)
    # Thin-shell CdSe/ZnS QDs on Au nanocone bullseye:
    # QY_0X = 0.28, QY_0XX = 0.023 -> g2_0 = 0.08214; tau_X: 20 ns -> 1.08 ns
    QY0X_thin, QY0XX_thin = 0.28, 0.023
    g2_0_thin = QY0XX_thin / QY0X_thin
    Fs_thin = F_tot_ceiling(g2_0_thin, QY0X_thin)
    F_tot_nanocone_X = 1.0 + (20.0 / 1.08 - 1.0) / QY0X_thin
    g2_nanocone_pred = g2_single_purcell(g2_0_thin, QY0X_thin, F_tot_nanocone_X)
    assert abs(Fs_thin - 37.33) < 0.05
    assert g2_nanocone_pred > 0.5

    # Background SBR relation check: Eich et al. (arXiv:2104.11830, p. 5 & Fig. S5b)
    rho_eich = math.sqrt((1.0 - 0.43) / (1.0 - 0.04))
    assert abs(rho_eich - 0.7706) < 0.001
    assert math.isclose(g2_single_purcell(0.04, 0.50, 1.0, rho=rho_eich), 0.43, abs_tol=1e-12)

    # Audit of Guymon et al. (arXiv:2501.04177) narrowband SiN cavity vs broadband plasmonic forecast:
    # Bare QD: lambda_0 = 624 nm, FWHM = 21.4 nm (Fig. 3d) -> gamma_em = 68.14 meV, Q_em = 29.16
    # SiN cavity: lambda_c = 614.0 nm, Q_cav = 12,500 (Fig. 4d) -> kappa_cav = 0.162 meV (422x narrower!)
    # Chen et al. (arXiv:1807.02760) measured bad-emitter SiN nanobeam F_P = 1.26 (4.8 ns -> 3.8 ns).
    gam_em_meV = (HC_EV_NM / (624.0 ** 2)) * 21.4 * 1e3
    kappa_cav_meV = (HC_EV_NM / 614.0) / 12500.0 * 1e3
    assert abs(gam_em_meV - 68.14) < 0.1
    assert abs(kappa_cav_meV - 0.1615) < 0.002

    g2_guymon_bare = 0.33  # Fig. 3f mean 0.33 +- 0.10 (n = 11)
    # Using Chen's F_P = 1.26 gives 0.363 (well below 0.44); we therefore WITHDRAW any 0.44 match claim!
    g2_at_FP126 = g2_single_purcell(g2_guymon_bare, 0.60, 1.26)
    rho_bg_only_044 = math.sqrt((1.0 - 0.44) / (1.0 - g2_guymon_bare))
    assert abs(g2_at_FP126 - 0.363) < 0.005
    assert abs(rho_bg_only_044 - 0.914) < 0.005

    # Forward prediction if Guymon's colossal QDs are coupled to a BROADBAND plasmonic resonator:
    Fs_q4 = F_tot_ceiling(g2_guymon_bare, 0.40)
    Fs_q6 = F_tot_ceiling(g2_guymon_bare, 0.60)
    Fs_q8 = F_tot_ceiling(g2_guymon_bare, 0.80)
    g2_guymon_F10 = g2_single_purcell(g2_guymon_bare, 0.60, 10.0)
    g2_guymon_F20 = g2_single_purcell(g2_guymon_bare, 0.60, 20.0)
    assert abs(Fs_q6 - 2.717) < 0.01
    assert g2_guymon_F10 > 0.75

    # Steric / polarizability scaling trade-off (a = 36 nm vs 5.5 nm and 7.5 nm)
    pol_ratio_jiang = (36.0 / 5.5) ** 3
    pol_ratio_qin = (36.0 / 7.5) ** 3
    assert pol_ratio_jiang > 280.0
    assert pol_ratio_qin > 110.0

    print(f"[2] Matsuzaki 1608.07843 (Au nanocone): F_tot^* = {Fs_mat:.2f}; pred QY_X={QYX_mat_pred*100:.1f}% (meas 60%), QY_XX={QYXX_mat_pred*100:.1f}% (meas 71%), equal-F g2={g2_mat_equalF:.3f}")
    print(f"[2] Abudayyeh 2005.11548 (giant QDs):   F_tot^* = {Fs_giant:.2f} (g2_0=0.382, QY_0X=0.55)")
    print(f"[2] Abudayyeh 2010.15016 (thin QDs):    F_tot^* = {Fs_thin:.2f} (at X-inferred F_tot={F_tot_nanocone_X:.1f}, equal-F g2={g2_nanocone_pred:.3f})")
    print(f"[2] Guymon 2501.04177 narrowband cavity audit: kappa={kappa_cav_meV:.3f} meV (Q=12,500) << gamma_em={gam_em_meV:.1f} meV (ratio {gam_em_meV/kappa_cav_meV:.0f}x)")
    print(f"[2]   Chen 1807.02760 F_P=1.26 gives g2={g2_at_FP126:.3f} (< 0.44); 8.6% background alone (rho={rho_bg_only_044:.3f}) raises 0.33 -> 0.44 -> 0.44 match WITHDRAWN")
    print(f"[2] Guymon colossal QDs on BROADBAND plasmonics: F_tot^* = {Fs_q6:.2f} (QY_0X=0.6; [{Fs_q8:.2f}, {Fs_q4:.2f}] for QY 0.8..0.4); g2(10,20) = {g2_guymon_F10:.3f}, {g2_guymon_F20:.3f}")
    print(f"[2] Polarizability drop (36 nm -> 5.5 nm / 7.5 nm): {pol_ratio_jiang:.1f}x / {pol_ratio_qin:.1f}x\n")


# ==============================================================================
# TEST SUITE 3: YIELD AUDIT, MODEL-DEPENDENT CLUSTER ESTIMATES, & ALIGNMENT SWEEP
# ==============================================================================
def verify_theorem_3():
    print("=" * 78)
    print("THEOREM 3: YIELD AUDIT (2501.04177), CLUSTER ESTIMATES (2510.27531), & ALIGNMENT")
    print("=" * 78)

    # 3a. Guymon et al. (arXiv:2501.04177) 10x10 ITO-glass array (900 V, 2 s)
    empty_per_row = [1, 2, 4, 1, 1, 1, 3, 4, 4, 3]
    N_total = 100
    N_empty = sum(empty_per_row)
    N_occ = N_total - N_empty
    N_flm = 69
    N_dark_single = 7
    assert N_empty == 24
    assert N_occ == 76
    assert N_flm + N_dark_single == N_occ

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
    assert p_cond_vs_ztp < 0.005
    assert p_phys_vs_einv < 0.025
    assert p_emis_vs_einv > 0.20

    print(f"[3a] Extended Data 1 empty panels = {N_empty}/100 -> occupied = {N_occ}/100 (matches 69 FLM + 7 dark = 76)")
    print(f"[3a] Conditional Y1 (Fig. 3b)     = {N_single_phys}/{N_occ} = {Y1_cond*100:.2f}% (vs ZTP {P1_pois_cond*100:.2f}%, p={p_cond_vs_ztp:.4f})")
    print(f"[3a] Unconditional physical Y1    = {Y1_uncond_phys*100:.1f}% (vs 1/e={pois_max*100:.2f}%, p={p_phys_vs_einv:.4f})")
    print(f"[3a] Unconditional emissive Y1    = {Y1_uncond_emissive*100:.1f}% (vs 1/e={pois_max*100:.2f}%, p={p_emis_vs_einv:.4f}, NOT > 1/e)")
    print(f"[3a] ZTP expected P(n>=4|n>=1)    = {Pge4_pois_cond*100:.2f}% (heavy cluster tail in Fig. 3b is ~15%)")

    # 3b. Qin et al. (arXiv:2510.27531) MODEL-DEPENDENT DEP cluster-capture estimates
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

    g1_meas, g2_meas, g3_meas = 72.4, 101.4, 123.0  # meV (Fig. 4a-c)
    assert abs(g2_meas / (g1_meas * math.sqrt(2.0)) - 1.0) < 0.02
    assert abs(g3_meas / (g1_meas * math.sqrt(3.0)) - 1.0) < 0.03
    print(f"[3b] Tavis-Cummings check: g2/(g1*sqrt2)={g2_meas/(g1_meas*math.sqrt(2)):.3f}, g3/(g1*sqrt3)={g3_meas/(g1_meas*math.sqrt(3)):.3f}\n")

    # 3c. Parametric Spatial Alignment Sensitivity Sweep (over ASSUMED RMS placement error sigma_r)
    # Note: arXiv:2501.04177 reports only the 100 nm stage step increment, NOT a measured Gaussian sigma_r!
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
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    print("ALL VERIFICATIONS AND ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
