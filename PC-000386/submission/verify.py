#!/usr/bin/env python3
"""
Verification script for PC-000386:
Platform-independent positioning of single colloidal quantum dots —
Exact Electro-Capillary No-Go Theorem, Biexciton-Purcell Purity Ceiling,
and Quantitative Yield / Cluster-Bias Audits.

Dependencies: Python 3 stdlib, numpy, scipy only (no network).
Run with: python3 -W error verify.py
"""

import math
import numpy as np
from scipy.special import ellipk, ellipe, zeta
from scipy.stats import binomtest

# ==============================================================================
# PHYSICAL CONSTANTS (SI, CODATA 2018)
# ==============================================================================
EPS0 = 8.8541878128e-12      # F/m
E_CHARGE = 1.602176634e-19   # C
KB = 1.380649e-23            # J/K
T_ROOM = 300.0               # K
G_ACCEL = 9.80665            # m/s^2


# ==============================================================================
# MODULE 1: EXACT 1D AXISYMMETRIC BOUNDARY ELEMENT SOLVER (INFINITE 3D SPACE)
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


def solve_bem_sphere_interface(z_c, eps_p=9.0, eps_m=2.0, n_sph=120, n_int=70, R_int=30.0):
    """
    Exact infinite-space axisymmetric BEM (2-point Gauss off-diagonal, split 8-point
    Gauss self-panel) for a neutral dielectric sphere (radius a = 1, permittivity eps_p)
    centered at height z_c crossing a planar liquid (z < 0, eps_m) / air (z > 0, 1.0)
    interface under unit normal air field E_air = +z_hat (E_m = 1/eps_m in liquid).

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
    r_cut = math.sqrt(max(0.0, 1.0 - z_c ** 2)) if abs(z_c) < 1.0 else 0.0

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
# TEST SUITE 1: CAPILLARY AUDIT & ELECTRO-CAPILLARY NO-GO THEOREM (arXiv:2501.04177)
# ==============================================================================
def verify_theorem_1():
    print("=" * 78)
    print("THEOREM 1: EXACT ELECTRO-CAPILLARY & IMAGE-DIPOLE NO-GO AUDIT (arXiv:2501.04177)")
    print("=" * 78)

    # Exact published experimental parameters from Guymon et al. (arXiv:2501.04177, pp. 9-14, 23-24)
    sigma_LG = 25.3e-3            # N/m (+/- 0.3 mN/m), 1:1 octane:hexadecane pendant drop
    sigma_SG = 30.8e-3            # N/m (+/- 1.0 mN/m), CdSe/CdS QD film sessile drop
    theta_deg = 18.5              # deg (+/- 2.9 deg), contact angle of 1:1 octane:hexadecane on QD film
    theta_rad = math.radians(theta_deg)
    eps_p = 9.0                   # Bulk CdS relative permittivity (p. 14, 17)
    eps_m = 2.0                   # Apolar alkane solvent relative permittivity (p. 14, 17)
    Re_k = 0.52                   # Clausius-Mossotti factor reported on p. 10
    R_noz = 2.5e-6                # Nozzle orifice radius (~5 um diameter, p. 13, 24)
    a_min_paper = 32.0e-9         # Paper's predicted threshold radius (p. 11)
    a_exp = 36.0e-9               # Synthesized CdSe/80CdS average radius (36 +- 3.1 nm, p. 12)

    # 1a. Young's equation & exact capillary detachment barrier vs Guymon Eq. (3)
    sigma_LS = sigma_SG - sigma_LG * math.cos(theta_rad)
    assert abs(sigma_LS * 1e3 - 6.807) < 0.01  # Paper rounds to 6.9 +- 1.0 mN/m
    # Guymon Eq. (3): (sigma_SG - sigma_LS - sigma_LG) * 2*pi*a = -2*pi*a*sigma_LG*(1 - cos theta)
    gamma_guymon_signed = sigma_SG - sigma_LS - sigma_LG
    assert gamma_guymon_signed < 0.0
    assert math.isclose(abs(gamma_guymon_signed), sigma_LG * (1.0 - math.cos(theta_rad)), rel_tol=1e-12)

    # Exact Pieranski flat-interface peak force at z = +a and Scheludko deformable-meniscus max force
    F_guymon_50 = 2.0 * math.pi * 50e-9 * abs(gamma_guymon_signed)
    F_ST_50 = 2.0 * math.pi * 50e-9 * sigma_LG
    F_detach_50 = math.pi * 50e-9 * sigma_LG * (1.0 + math.cos(theta_rad))
    F_flat_50 = 2.0 * math.pi * 50e-9 * sigma_LG * (1.0 + math.cos(theta_rad))

    ratio_meniscus = F_detach_50 / F_guymon_50
    ratio_meniscus_exact = 0.5 / (math.tan(0.5 * theta_rad) ** 2)
    assert math.isclose(ratio_meniscus, ratio_meniscus_exact, rel_tol=1e-12)
    assert abs(ratio_meniscus - 18.85) < 0.02

    ratio_flat = F_flat_50 / F_guymon_50
    assert math.isclose(ratio_flat, 2.0 * ratio_meniscus_exact, rel_tol=1e-12)
    assert abs(ratio_flat - 37.70) < 0.02

    # Energy barrier ratio: Delta E_{eq->air} / Delta E_{eq->liq} = cot^4(theta/2)
    dE_cap_exp = math.pi * a_exp ** 2 * sigma_LG * (1.0 + math.cos(theta_rad)) ** 2
    dE_entry_exp = math.pi * a_exp ** 2 * sigma_LG * (1.0 - math.cos(theta_rad)) ** 2
    dW_bulk_exp = 4.0 * math.pi * a_exp ** 2 * sigma_LG * math.cos(theta_rad)
    ratio_energy = dE_cap_exp / dE_entry_exp
    assert math.isclose(ratio_energy, 1.0 / (math.tan(0.5 * theta_rad) ** 4), rel_tol=1e-12)
    assert abs(ratio_energy - 1421.3) < 0.5

    # Propagate +/- 2.9 deg uncertainty on theta_CA
    ratio_lo = 0.5 / (math.tan(0.5 * math.radians(theta_deg + 2.9)) ** 2)
    ratio_hi = 0.5 / (math.tan(0.5 * math.radians(theta_deg - 2.9)) ** 2)

    # Reverse-engineer grad|E|^2 used in Guymon Fig. 2c (crossover at a=32 nm -> F_DEP(50nm)=1.00 nN)
    F_guymon_32 = 2.0 * math.pi * a_min_paper * abs(gamma_guymon_signed)
    grad_E2_fig2c = F_guymon_32 / (math.pi * (eps_m * EPS0) * (a_min_paper ** 3) * Re_k)
    F_dep_fig2c_50 = math.pi * (eps_m * EPS0) * (50e-9 ** 3) * Re_k * grad_E2_fig2c
    a_min_corrected_fig2c = a_min_paper * math.sqrt(ratio_meniscus)
    assert abs(F_guymon_50 * 1e9 - 0.4107) < 1e-3
    assert abs(F_dep_fig2c_50 * 1e9 - 1.003) < 0.005
    assert abs(a_min_corrected_fig2c * 1e9 - 138.9) < 0.2

    print(f"[1a] sigma_LS (Young Eq. 1)          = {sigma_LS*1e3:.3f} mN/m (paper: 6.9 +- 1.0 mN/m)")
    print(f"[1a] Guymon Eq. (3) at a=50 nm       = {F_guymon_50*1e9:.4f} nN (Fig. 2c blue: 0.41 nN)")
    print(f"[1a] True Scheludko F_detach (50 nm) = {F_detach_50*1e9:.4f} nN ({F_detach_50/F_ST_50*100:.2f}% of F_ST)")
    print(f"[1a] Underestimate ratio F_det/|Eq3| = {ratio_meniscus:.2f}x (range [{ratio_lo:.1f}x, {ratio_hi:.1f}x] for +-2.9 deg)")
    print(f"[1a] Flat-interface force ratio      = {ratio_flat:.2f}x; Energy barrier ratio = {ratio_energy:.1f}x")
    print(f"[1a] Fig. 2c implied grad|E|^2       = {grad_E2_fig2c:.3e} V^2/m^3 -> F_DEP(50nm) = {F_dep_fig2c_50*1e9:.3f} nN")
    print(f"[1a] Corrected a_min (even at Fig2c) = {a_min_corrected_fig2c*1e9:.1f} nm (diameter {2*a_min_corrected_fig2c*1e9:.1f} nm)")

    # 1b. Exact Algebraic Inequalities for Normal AND Tangential Fields (ALL x >= m > 1)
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
    # Exact tangential sign crossover for m = 2 is x* = 4
    K_tan_cdS = (eps_p - 1.0) / (eps_p + 2.0) - eps_m * (eps_p - eps_m) / (eps_p + 2.0 * eps_m)
    K_norm_cdS = (eps_p - 1.0) / (eps_p + 2.0) - (eps_p - eps_m) / (eps_m * (eps_p + 2.0 * eps_m))
    assert math.isclose(K_norm_cdS, 131.0 / 286.0, rel_tol=1e-12)
    assert math.isclose(K_tan_cdS, -50.0 / 143.0, rel_tol=1e-12)

    # Exact electro-capillary extraction thresholds vs meniscus instabilities
    E_meniscus = math.sqrt(4.0 * sigma_LG / (EPS0 * (1.0 - 1.0 / eps_m) * R_noz))
    E_Taylor = math.sqrt(4.0 * sigma_LG / (EPS0 * R_noz))
    E_ext_dielec = math.sqrt(dE_cap_exp / (2.0 * math.pi * EPS0 * a_exp ** 3 * K_norm_cdS))
    E_ext_cond_liq = math.sqrt(dE_cap_exp / (2.0 * math.pi * EPS0 * a_exp ** 3 * ((eps_p - 1.0) / (eps_p + 2.0))))
    E_ext_perfect_cond = math.sqrt(dE_cap_exp / (2.0 * math.pi * EPS0 * a_exp ** 3))

    univ_lower_bound = ((1.0 + math.cos(theta_rad)) / (2.0 * math.sqrt(2.0))) * math.sqrt(R_noz / a_exp)
    ratio_dielec = E_ext_dielec / E_meniscus
    ratio_cond = E_ext_cond_liq / E_Taylor
    ratio_perf = E_ext_perfect_cond / E_Taylor

    assert math.isclose(ratio_perf, univ_lower_bound, rel_tol=1e-12)
    assert ratio_dielec > univ_lower_bound
    assert ratio_cond > univ_lower_bound
    assert abs(univ_lower_bound - 5.740) < 0.01
    assert abs(ratio_dielec - 5.997) < 0.01
    assert abs(ratio_cond - 6.731) < 0.01

    print(f"[1b] K_norm(9, 2) = {K_norm_cdS:.6f} (< 0.5); K_tan(9, 2) = {K_tan_cdS:.6f} (< 0, opposes)")
    print(f"[1b] E_meniscus (dielectric) = {E_meniscus/1e6:.2f} MV/m | E_Taylor (conducting) = {E_Taylor/1e6:.2f} MV/m")
    print(f"[1b] E_extract (a=36 nm, dielec)   = {E_ext_dielec/1e6:.1f} MV/m = {ratio_dielec:.2f} x E_meniscus (stress {ratio_dielec**2:.1f}x)")
    print(f"[1b] E_extract (a=36 nm, cond liq) = {E_ext_cond_liq/1e6:.1f} MV/m = {ratio_cond:.2f} x E_Taylor")
    print(f"[1b] Universal lower bound         = {univ_lower_bound:.2f} x E_instab (even for eps_p -> inf)")

    # 1c. Exact Infinite-Space Axisymmetric BEM Verification (and Air-Side Image-Dipole Trap!)
    dF_air_an = -2.0 * math.pi * (eps_p - 1.0) / (eps_p + 2.0)
    dF_liq_an = -2.0 * math.pi * (eps_p - eps_m) / (eps_m * (eps_p + 2.0 * eps_m))
    dF_bench = solve_bem_sphere_interface(0.0, eps_p=eps_p, eps_m=1.0, n_sph=100)
    dF_far_liq = solve_bem_sphere_interface(-10.0, eps_p=eps_p, eps_m=eps_m, n_sph=100, n_int=60)
    dF_far_air = solve_bem_sphere_interface(+10.0, eps_p=eps_p, eps_m=eps_m, n_sph=100, n_int=60)
    err_bench = abs(dF_bench - dF_air_an) / abs(dF_air_an)
    err_liq = abs(dF_far_liq - dF_liq_an) / abs(dF_liq_an)
    err_air = abs(dF_far_air - dF_air_an) / abs(dF_air_an)
    assert err_bench < 1.5e-3
    assert err_liq < 1.5e-3
    assert err_air < 1.5e-3

    # Interface crossing sweep
    zs = np.array([-3.0, -1.5, -1.05, -0.95, -0.75, -0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 0.90, 0.95, 1.05, 1.25, 1.5, 3.0])
    dFs = np.array([solve_bem_sphere_interface(float(zc), eps_p=eps_p, eps_m=eps_m, n_sph=120, n_int=70, R_int=30.0) for zc in zs])
    F_mid = -np.diff(dFs) / np.diff(zs)
    z_mid = 0.5 * (zs[:-1] + zs[1:])

    F_peak_dimless = float(np.max(F_mid))
    z_peak = float(z_mid[int(np.argmax(F_mid))])
    idx_well = int(np.argmin(dFs))
    z_well = float(zs[idx_well])
    trap_depth_dimless = float(dF_air_an - dFs[idx_well])
    F_at_exit = float(F_mid[int(np.argmin(np.abs(z_mid - 1.0)))])

    assert 2.65 < F_peak_dimless < 2.85
    assert abs(z_peak - 0.125) < 0.05
    assert 0.85 <= z_well <= 0.96
    assert trap_depth_dimless > 0.35
    assert F_at_exit < -0.80  # Reverses sign to attractive pull-back into meniscus!

    # Peak-force matching threshold (even ignoring spatial mismatch between z_peak=0.12a and exit z=+a!)
    F_detach_exp = math.pi * a_exp * sigma_LG * (1.0 + math.cos(theta_rad))
    E_peak_force = math.sqrt(F_detach_exp / (F_peak_dimless * EPS0 * a_exp ** 2))
    U_trap_50MVm = trap_depth_dimless * EPS0 * a_exp ** 3 * (50e6) ** 2
    assert E_peak_force / E_meniscus > 4.3
    assert U_trap_50MVm / (KB * T_ROOM) > 90.0

    print(f"[1c] BEM benchmarks: air err={err_bench:.2e}, far-liq err={err_liq:.2e}, far-air err={err_air:.2e}")
    print(f"[1c] BEM peak extractive force = {F_peak_dimless:.3f} eps0*a^2*E_air^2 at z/a = {z_peak:+.2f}")
    print(f"[1c] BEM peak-force E threshold = {E_peak_force/1e6:.1f} MV/m = {E_peak_force/E_meniscus:.2f} x E_meniscus")
    print(f"[1c] BEM air-side image trap at z/a={z_well:+.2f}: depth={trap_depth_dimless:.4f} eps0*a^3*E_air^2 ({U_trap_50MVm/(KB*T_ROOM):.1f} kT at 50 MV/m)")
    print(f"[1c] BEM exit force at z/a=+1.00 = {F_at_exit:+.3f} eps0*a^2*E_air^2 (PULLS BACK INTO LIQUID!)")

    # 1d. Loophole closures: Permanent dipole, Lebedev-Skalskaya contact charging, In-flight drag & gravity
    # (i) Bandgap-voltage-screened permanent dipole of a uniformly polarized sphere in air:
    #     Pole-to-pole surface potential drop Delta V = 2 * mu_ext / (4*pi*eps0*a^2) <= E_g / e
    #     => mu_ext <= 2*pi*eps0*a^2*(E_g / e). Even taking full E_meniscus (upper bound on Delta E):
    Eg_CdS_V = 2.42
    mu_max_screened = 2.0 * math.pi * EPS0 * (a_exp ** 2) * Eg_CdS_V
    dU_perm_upper = mu_max_screened * E_meniscus
    assert dE_cap_exp / dU_perm_upper > 23.0

    # (ii) Lebedev-Skalskaya (1962) exact contact-charged conducting sphere lifting force
    c_LS = float(zeta(3)) + 1.0 / 6.0
    E_LS = math.sqrt(F_detach_exp / (c_LS * 4.0 * math.pi * EPS0 * a_exp ** 2))
    Q_LS_e = (math.pi ** 2 / 6.0) * 4.0 * math.pi * EPS0 * (a_exp ** 2) * E_LS / E_CHARGE
    assert E_LS / E_Taylor > 2.4

    # (iii) In-flight upward DEP vs gravity & Cunningham-Stokes stopping length (Richner arXiv:1609.07807 Eq. 2)
    eta_air = 1.983e-5  # Pa*s (Richner p. 8)
    lam_air = 68e-9     # m
    Kn = lam_air / a_exp
    Cc = 1.0 + Kn * (1.252 + 0.399 * math.exp(-1.1 / Kn))
    gamma_drag = 6.0 * math.pi * eta_air * a_exp / Cc
    rho_CdS = 4820.0    # kg/m^3
    m_qd = (4.0 / 3.0) * math.pi * (a_exp ** 3) * rho_CdS
    tau_p = m_qd / gamma_drag
    # Hyperboloidal/hemispherical nozzle tip field decay: grad(|E|^2) ~ -2 E^2 / R_noz near tip
    E_air_typ = 10e6    # 10 MV/m
    F_dep_up_air = 2.0 * math.pi * EPS0 * (a_exp ** 3) * ((eps_p - 1.0) / (eps_p + 2.0)) * (2.0 * E_air_typ ** 2 / R_noz)
    ratio_dep_grav = F_dep_up_air / (m_qd * G_ACCEL)
    # Hypothetical ballistic coasting if all neutral Delta U at E_Taylor became kinetic energy
    dU_at_Taylor = 2.0 * math.pi * EPS0 * (a_exp ** 3) * K_norm_cdS * (E_Taylor ** 2)
    v0_max = math.sqrt(2.0 * dU_at_Taylor / m_qd)
    L_stop = v0_max * tau_p
    assert ratio_dep_grav > 1e4
    assert L_stop < 1.0e-6

    print(f"[1d] Bandgap-screened perm. dipole work upper bound at E_meniscus = {dU_perm_upper:.2e} J ({dE_cap_exp/dU_perm_upper:.1f}x below dE_cap)")
    print(f"[1d] Lebedev-Skalskaya contact-charged E_LS = {E_LS/1e6:.1f} MV/m = {E_LS/E_Taylor:.2f} x E_Taylor (Q = {Q_LS_e:.0f} e)")
    print(f"[1d] In-flight upward DEP / gravity at 10 MV/m = {ratio_dep_grav:.1e}x")
    print(f"[1d] Cunningham-Stokes tau_p = {tau_p*1e9:.1f} ns; max neutral ballistic L_stop = {L_stop*1e9:.0f} nm << 10 um\n")


# ==============================================================================
# TEST SUITE 2: BIEXCITON-PURCELL PURITY CEILING & COLOSSAL-SHELL OBSTRUCTION
# ==============================================================================
def g2_single_purcell(g2_0, QY_0X, F_tot, rho=1.0):
    """Exact broadband single-CQD g^(2)(0) under total LDOS enhancement F_tot and signal fraction rho."""
    g2_pure = g2_0 * (1.0 + (F_tot - 1.0) * QY_0X) / (1.0 + (F_tot - 1.0) * g2_0 * QY_0X)
    return 1.0 - (rho ** 2) * (1.0 - g2_pure)


def F_tot_ceiling(g2_0, QY_0X, rho=1.0):
    """Exact critical total Purcell factor F_tot^* where g^(2)_1(0; F_tot, rho) = 0.5."""
    return 1.0 + (2.0 * (rho ** 2) * (1.0 - g2_0) - 1.0) / (QY_0X * g2_0)


def verify_theorem_2():
    print("=" * 78)
    print("THEOREM 2: BIEXCITON-PURCELL SINGLE-PHOTON PURITY CEILING")
    print("=" * 78)

    # Analytical identity check: g2_single_purcell(F_tot_ceiling) == 0.5 identically
    for g2_0 in (0.08, 0.25, 0.33, 0.38):
        for QY_0X in (0.28, 0.55, 0.60, 0.80):
            for rho in (1.0, 0.90):
                Fs = F_tot_ceiling(g2_0, QY_0X, rho=rho)
                if Fs > 1.0:
                    val = g2_single_purcell(g2_0, QY_0X, Fs, rho=rho)
                    assert math.isclose(val, 0.5, abs_tol=1e-12)

    # Benchmark 1: Guymon et al. (arXiv:2501.04177) colossal CdSe/80CdS QDs
    # Bare mean g^(2)(0) = 0.33 +- 0.10 (Fig. 3f, n=11); cavity-coupled g^(2)(0) = 0.44 (Fig. 4g)
    g2_guymon_bare = 0.33
    Fs_q4 = F_tot_ceiling(g2_guymon_bare, 0.40)
    Fs_q6 = F_tot_ceiling(g2_guymon_bare, 0.60)
    Fs_q8 = F_tot_ceiling(g2_guymon_bare, 0.80)
    g2_guymon_F2 = g2_single_purcell(g2_guymon_bare, 0.60, 2.0)
    g2_guymon_F10 = g2_single_purcell(g2_guymon_bare, 0.60, 10.0)
    g2_guymon_F20 = g2_single_purcell(g2_guymon_bare, 0.60, 20.0)
    assert abs(Fs_q6 - 2.717) < 0.01
    assert abs(g2_guymon_F2 - 0.441) < 0.005   # Matches Guymon Fig. 4g measured 0.44!
    assert g2_guymon_F10 > 0.75

    # Benchmark 2: Abudayyeh et al. (arXiv:2005.11548) giant CdSe/CdS QDs (17-19 nm)
    # Measured QY_0X = 0.55, QY_0XX = 0.21 -> g2_0 = 0.3818
    QY0X_giant, QY0XX_giant = 0.55, 0.21
    Fs_giant = F_tot_ceiling(QY0XX_giant / QY0X_giant, QY0X_giant)
    assert abs(Fs_giant - 2.126) < 0.01

    # Benchmark 3: Abudayyeh et al. (arXiv:2010.15016, Table 1) thin-shell 8 nm CdSe/ZnS QDs
    # Measured QY_0X = 0.28, QY_0XX = 0.023 -> g2_0 = 0.08214; tau_X: 20 ns -> 1.08 ns
    QY0X_thin, QY0XX_thin = 0.28, 0.023
    g2_0_thin = QY0XX_thin / QY0X_thin
    Fs_thin = F_tot_ceiling(g2_0_thin, QY0X_thin)
    # Measured QY_XX / QY_X in nanocone bullseye Table 1 = 0.097 / 0.25 = 0.388 (4.72x jump)
    # Infer F_tot from measured X lifetime shortening tau_0/tau = 20/1.08 = 18.52 -> F_tot = 1 + (18.52-1)/0.28 = 63.6
    F_tot_nanocone_X = 1.0 + (20.0 / 1.08 - 1.0) / QY0X_thin
    g2_nanocone_pred = g2_single_purcell(g2_0_thin, QY0X_thin, F_tot_nanocone_X)
    assert abs(Fs_thin - 37.33) < 0.05
    assert g2_nanocone_pred > 0.5  # Exceeds 0.5 at F_tot = 63.6, necessitating time-gating as done in 2010.15016!

    # Benchmark 4: Eich et al. (arXiv:2104.11830, p. 5 & Fig. S5) background SBR check
    # Raw g^(2)_1nb = 0.43 -> bg-corrected g^(2)_1b = 0.04 => rho^2 = (1-0.43)/(1-0.04)
    rho_eich = math.sqrt((1.0 - 0.43) / (1.0 - 0.04))
    assert abs(rho_eich - 0.7706) < 0.001
    assert math.isclose(g2_single_purcell(0.04, 0.50, 1.0, rho=rho_eich), 0.43, abs_tol=1e-12)

    # Steric/Polarizability trade-off ratio between Guymon colossal QD (a=36 nm) and plasmonic QDs (a=5.5-7.5 nm)
    pol_ratio_jiang = (36.0 / 5.5) ** 3
    pol_ratio_qin = (36.0 / 7.5) ** 3
    assert pol_ratio_jiang > 280.0
    assert pol_ratio_qin > 110.0

    print(f"[2] Guymon colossal QDs (g2_0=0.33): F_tot^* = {Fs_q6:.2f} (QY_0X=0.6; range [{Fs_q8:.2f}, {Fs_q4:.2f}] for QY 0.8..0.4)")
    print(f"[2]   At F_tot = 2.0 (dielectric bad-emitter): g2(0) = {g2_guymon_F2:.3f} (Guymon Fig. 4g measured: 0.44)")
    print(f"[2]   At F_tot = 10, 20 (plasmonic):           g2(0) = {g2_guymon_F10:.3f}, {g2_guymon_F20:.3f} (VIOLATES < 0.5!)")
    print(f"[2] Abudayyeh 2005.11548 giant QDs (g2_0=0.382, QY_0X=0.55): F_tot^* = {Fs_giant:.2f}")
    print(f"[2] Abudayyeh 2010.15016 thin QDs  (g2_0=0.082, QY_0X=0.28): F_tot^* = {Fs_thin:.2f} (at X-inferred F_tot={F_tot_nanocone_X:.1f}, g2={g2_nanocone_pred:.3f})")
    print(f"[2] Polarizability drop (36 nm -> 5.5 nm / 7.5 nm): {pol_ratio_jiang:.1f}x / {pol_ratio_qin:.1f}x\n")


# ==============================================================================
# TEST SUITE 3: QUANTITATIVE YIELD AUDIT (2501.04177) & DEP CLUSTER BIAS (2510.27531)
# ==============================================================================
def verify_theorem_3():
    print("=" * 78)
    print("THEOREM 3: YIELD AUDIT (2501.04177) & DEP CLUSTER-CAPTURE BIAS (2510.27531)")
    print("=" * 78)

    # 3a. Guymon et al. (arXiv:2501.04177) 10x10 ITO-glass array (900 V, 2 s):
    # Main text Fig. 3a: 69 FLM-detected prints out of 100 attempts
    # Main text p. 14: n = 7 non-emissive single particles revealed by SEM
    # Extended Data 1 (pp. 27-36): exact enumeration of uncircled (empty) panels per row:
    empty_per_row = [1, 2, 4, 1, 1, 1, 3, 4, 4, 3]
    N_total = 100
    N_empty = sum(empty_per_row)
    N_occ = N_total - N_empty
    N_flm = 69
    N_dark_single = 7
    assert N_empty == 24
    assert N_occ == 76
    assert N_flm + N_dark_single == N_occ  # Exact integer consistency!

    # Conditional single-particle yield in Fig. 3b ("slightly over 60%", bar at ~62%):
    # For N_occ = 76, 47/76 = 61.84% (46..48 -> 60.5%..63.2%)
    N_single_phys = 47
    Y1_cond = N_single_phys / N_occ
    Y1_uncond_phys = N_single_phys / N_total
    Y1_uncond_emissive = (N_single_phys - N_dark_single) / N_total
    assert 0.60 < Y1_cond < 0.64
    assert 0.45 < Y1_uncond_phys < 0.49
    assert 0.38 < Y1_uncond_emissive < 0.42

    # Exact Poisson comparison:
    # 1. Universal Poisson ceiling max_lambda (lambda e^{-lambda}) = 1/e = 36.79%
    pois_max = math.exp(-1.0)
    # 2. Matched to P(n=0) = 24/100 => lambda_0 = -ln(0.24) = 1.4271
    lam0 = -math.log(N_empty / N_total)
    P1_pois_uncond = lam0 * math.exp(-lam0)
    P1_pois_cond = P1_pois_uncond / (1.0 - math.exp(-lam0))
    P2_pois_cond = (0.5 * lam0 ** 2 * math.exp(-lam0)) / (1.0 - math.exp(-lam0))
    Pge4_pois_cond = (1.0 - math.exp(-lam0) * (1.0 + lam0 + 0.5 * lam0 ** 2 + lam0 ** 3 / 6.0)) / (1.0 - math.exp(-lam0))

    # One-sided exact binomial tests against zero-truncated Poisson (cond) and 1/e (uncond)
    p_cond_vs_ztp = binomtest(N_single_phys, N_occ, P1_pois_cond, alternative="greater").pvalue
    p_phys_vs_einv = binomtest(N_single_phys, N_total, pois_max, alternative="greater").pvalue
    p_emis_vs_einv = binomtest(N_single_phys - N_dark_single, N_total, pois_max, alternative="greater").pvalue
    assert p_cond_vs_ztp < 0.005     # Significant sub-Poissonian conditional suppression of n=2!
    assert p_phys_vs_einv < 0.025    # Unconditional physical yield exceeds 1/e
    assert p_emis_vs_einv > 0.20     # Unconditional emissive yield (~40%) is NOT significantly above 1/e!

    print(f"[3a] Extended Data 1 empty panels = {N_empty}/100 -> occupied = {N_occ}/100 (matches 69 FLM + 7 dark = 76!)")
    print(f"[3a] Conditional Y1 (Fig. 3b)     = {N_single_phys}/{N_occ} = {Y1_cond*100:.2f}% (vs ZTP {P1_pois_cond*100:.2f}%, p={p_cond_vs_ztp:.4f})")
    print(f"[3a] Unconditional physical Y1    = {Y1_uncond_phys*100:.1f}% (vs 1/e={pois_max*100:.2f}%, p={p_phys_vs_einv:.4f})")
    print(f"[3a] Unconditional emissive Y1    = {Y1_uncond_emissive*100:.1f}% (vs 1/e={pois_max*100:.2f}%, p={p_emis_vs_einv:.4f}, NOT > 1/e!)")
    print(f"[3a] ZTP expected P(n>=4|n>=1)    = {Pge4_pois_cond*100:.2f}% (heavy cluster tail in Fig. 3b is ~15%)")

    # 3b. Qin et al. (arXiv:2510.27531) AC DEP cluster-capture amplification
    # Solution spin-coated AFM counts (Fig. S4b, p. 32): N=1 -> 6, N=2 -> 8, N=3 -> 4 (total 18)
    counts_sol = np.array([6.0, 8.0, 4.0])
    Ns = np.array([1.0, 2.0, 3.0])
    p_sol = counts_sol / np.sum(counts_sol)

    # Compact cluster (R_N ~ N^{1/3}): F_DEP ~ R^3 ~ N (Eq. S2), Stokes drag gamma ~ R ~ N^{1/3} => v_DEP ~ N^{2/3}
    # Linear/chain cluster (hydrodynamic radius R_h ~ N^{1/2}): v_DEP ~ N^{1/2}
    w_compact = p_sol * (Ns ** (2.0 / 3.0))
    p_cap_compact = w_compact / np.sum(w_compact)
    w_chain = p_sol * (Ns ** 0.5)
    p_cap_chain = w_chain / np.sum(w_chain)

    # Equilibrium Boltzmann bias for weak single-QD trap depth U_1 = 3 kT
    w_boltz = p_sol * np.exp(3.0 * Ns)
    p_cap_boltz = w_boltz / np.sum(w_boltz)

    # Verify Tavis-Cummings sqrt(N) Rabi scaling from Qin et al. (p. 13-14):
    g1_meas, g2_meas, g3_meas = 72.4, 101.4, 123.0  # meV (Fig. 4a-c)
    assert abs(g2_meas / (g1_meas * math.sqrt(2.0)) - 1.0) < 0.02
    assert abs(g3_meas / (g1_meas * math.sqrt(3.0)) - 1.0) < 0.03
    assert abs(p_sol[0] - 1.0 / 3.0) < 1e-12
    assert abs(p_cap_compact[0] - 0.2221) < 0.001
    assert p_cap_compact[0] < p_cap_chain[0] < p_sol[0]

    print(f"[3b] Qin 2510.27531 Fig. S4b solution monomer fraction  = {p_sol[0]*100:.1f}% (multi-QD: {(1-p_sol[0])*100:.1f}%)")
    print(f"[3b] DEP kinetic drift-weighted (N^(2/3)) monomer frac  = {p_cap_compact[0]*100:.1f}% (multi-QD: {(1-p_cap_compact[0])*100:.1f}%)")
    print(f"[3b] DEP kinetic drift-weighted (N^(1/2)) monomer frac  = {p_cap_chain[0]*100:.1f}% (multi-QD: {(1-p_cap_chain[0])*100:.1f}%)")
    print(f"[3b] DEP Boltzmann-weighted (U_1=3 kT) monomer frac     = {p_cap_boltz[0]*100:.2f}% (clusters overwhelm >99.6%)")
    print(f"[3b] Tavis-Cummings check: g2/(g1*sqrt2)={g2_meas/(g1_meas*math.sqrt(2)):.3f}, g3/(g1*sqrt3)={g3_meas/(g1_meas*math.sqrt(3)):.3f}\n")

    # 3c. Spatial Alignment Penalty on Device Yield (2D isotropic Gaussian offset sigma_r)
    # P(||Delta r|| <= r_tol) = 1 - exp(-r_tol^2 / (2 * sigma_r^2))
    # Compare across PC-000386 target platforms using published tolerance radii r_tol:
    # - Dielectric Ta2O5 waveguide (Eich 2104.11830): w = 700 nm -> r_tol ~ 175 nm (top-surface coupling)
    # - SiN nanobeam PhC cavity (Guymon 2501.04177): half-period ~ 92 nm, hole minor radius 49 nm -> r_tol ~ 50 nm
    # - Au plasmonic slit/nanogap (Qin 2510.27531 / Jiang 2108.06508 / Li 2508.07965): r_tol ~ 10-15 nm
    print("[3c] Spatial alignment capture probability P(r <= r_tol) = 1 - exp(-r_tol^2/(2*sigma_r^2)):")
    for label, sig_nm in [("DPN (Abudayyeh 2005.11548)", 300.0), ("EHD stage step (Guymon 2501.04177)", 100.0), ("Required cross-platform target", 15.0)]:
        p_wg = 1.0 - math.exp(-(175.0 ** 2) / (2.0 * sig_nm ** 2))
        p_phc = 1.0 - math.exp(-(50.0 ** 2) / (2.0 * sig_nm ** 2))
        p_pl = 1.0 - math.exp(-(15.0 ** 2) / (2.0 * sig_nm ** 2))
        print(f"  sigma_r = {sig_nm:5.1f} nm ({label:34s}): WG(175nm)={p_wg*100:5.1f}% | PhC(50nm)={p_phc*100:5.1f}% | Plasmonic(15nm)={p_pl*100:5.1f}%")
    # Verify severe plasmonic yield collapse at sigma_r = 100 nm
    p_pl_100 = 1.0 - math.exp(-(15.0 ** 2) / (2.0 * 100.0 ** 2))
    assert p_pl_100 < 0.012  # Only 1.1% spatial hit rate on a plasmonic hotspot!
    # Combined emissive single-QD plasmonic device yield at Y1_emissive = 40% and sigma_r = 100 nm:
    assert Y1_uncond_emissive * p_pl_100 < 0.005  # < 0.5%!
    print(f"  -> Joint emissive single-QD plasmonic device yield at (Y1=40%, sigma_r=100nm): {Y1_uncond_emissive*p_pl_100*100:.2f}% (< 0.5%!)\n")


def main():
    verify_theorem_1()
    verify_theorem_2()
    verify_theorem_3()
    print("ALL VERIFICATIONS AND ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
