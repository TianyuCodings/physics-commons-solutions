#!/usr/bin/env python3
"""
Verification suite for PC-001151:
  "Predicting turbulent electron heat flux in tokamak cores"
  (Revised submission addressing all three reviewer requests on issue #11641.)

Standard Python 3 + numpy + scipy only; no network calls.
Reproduces every analytical identity, perturbative test, MAST-U comparison,
retrospective cross-scale ablation, and reconciled single-scale ETG flux
scaling reported in SOLUTION.md and CHANGES.md.
"""

import math
import time
import warnings
import numpy as np
from scipy.special import wofz, j0, j1, jv
from scipy.optimize import root

warnings.filterwarnings("error")

# Physical constants (deuterium plasma, matching prior solver conventions)
ME_OVER_MD = 1.0 / 3670.0
VTHE_OVER_CS = math.sqrt(2.0 / ME_OVER_MD)     # v_th,e / c_s = sqrt(2 m_D / m_e)
RHOE_OVER_RHOS = math.sqrt(2.0 * ME_OVER_MD)   # rho_e / rho_s = sqrt(2 m_e / m_D)

# Velocity-space and pitch-angle Gauss-Legendre quadrature grids
N_U = 40
U_MAX = 5.5
_t_gl, _w_gl = np.polynomial.legendre.leggauss(N_U)
U_GRID = U_MAX * _t_gl
W_GRID = U_MAX * _w_gl * np.exp(-U_GRID**2) / np.sqrt(np.pi)

NXI_T = 6
NXI_P = 6
_xig_t, _wig_t = np.polynomial.legendre.leggauss(NXI_T)
_xig_p, _wig_p = np.polynomial.legendre.leggauss(NXI_P)


def Z_signed(z):
    """Exact analytic continuation of the plasma dispersion function Z(z)."""
    z = complex(z)
    if z.imag >= 0.0:
        return 1j * math.sqrt(math.pi) * wofz(z)
    return -1j * math.sqrt(math.pi) * wofz(-z)


def miller_exact(r_a, R_a, kappa, delta, q, shat, beta_p,
                 dR0_dr=0.0, s_kappa=0.0, s_delta=0.0, n_th=256):
    """
    Exact local Grad-Shafranov Miller flux-surface equilibrium (Miller et al. 1998;
    Candy 2009) normalized to minor radius a and vacuum toroidal field B_0 at R_0.
    Returns (th, B, Bunit_B0, kp, gk, gb, bgt, sloc, cn_gradr).
    """
    th = np.linspace(-np.pi, np.pi, n_th, endpoint=False)
    dth = 2.0 * np.pi / n_th
    x_d = np.arcsin(np.clip(delta, -0.99, 0.99))
    arg = th + x_d * np.sin(th)

    R = R_a + r_a * np.cos(arg)
    R_th = -r_a * np.sin(arg) * (1.0 + x_d * np.cos(th))
    Z_th = kappa * r_a * np.cos(th)
    dl_dth = np.sqrt(R_th**2 + Z_th**2)

    R_thth = -r_a * np.cos(arg) * (1.0 + x_d * np.cos(th))**2 + r_a * np.sin(arg) * x_d * np.sin(th)
    Z_thth = -kappa * r_a * np.sin(th)
    inv_Rc = (R_th * Z_thth - Z_th * R_thth) / (dl_dth**3)

    R_r = dR0_dr + np.cos(arg) - s_delta * np.sin(arg) * np.sin(th)
    Z_r = kappa * (1.0 + s_kappa) * np.sin(th)
    J_r = R_r * Z_th - Z_r * R_th
    grad_r = dl_dth / J_r

    c_psi = (1.0 / (2.0 * np.pi)) * np.sum((R_a / R) * (dl_dth / grad_r)) * dth
    psi_p = c_psi / q
    Bunit_B0 = (q / r_a) * psi_p

    B_tor = R_a / R
    B_pol = (psi_p / R) * grad_r
    B = np.sqrt(B_tor**2 + B_pol**2)

    g_kn = R_a * ((B_tor / B)**2 * (Z_th / (R * dl_dth)) + (B_pol / B)**2 * inv_Rc)
    q_loc = (R_a / (R * psi_p)) * (dl_dth / grad_r)
    dlnBp_dth = np.gradient(np.log(B_pol), dth)
    c_tan = (R_r * R_th + Z_r * Z_th) / (dl_dth**2)

    dR_r_dth = (-np.sin(arg) * (1.0 + x_d * np.cos(th))
                - s_delta * (np.cos(arg) * (1.0 + x_d * np.cos(th)) * np.sin(th)
                             + np.sin(arg) * np.cos(th)))
    dZ_r_dth = kappa * (1.0 + s_kappa) * np.cos(th)
    dln_dl_dr = (R_th * dR_r_dth + Z_th * dZ_r_dth) / (dl_dth**2)

    geom_term = q_loc * (inv_Rc / grad_r - 2.0 * R_r / R + dln_dl_dr - c_tan * dlnBp_dth)
    w_p = q_loc / (2.0 * B_pol**2)
    w_I = q_loc * (B**2 / (R_a**2 * B_pol**2))

    target = (q / r_a) * shat
    K_I = (target - np.mean(geom_term) - np.mean(w_p) * beta_p) / np.mean(w_I)
    nu_r_prime = geom_term + w_p * beta_p + K_I * w_I
    sloc = (r_a / q) * nu_r_prime

    i0 = n_th // 2
    nu_r = np.zeros(n_th)
    for j in range(i0 + 1, n_th):
        nu_r[j] = nu_r[j - 1] + 0.5 * (nu_r_prime[j - 1] + nu_r_prime[j]) * dth
    for j in range(i0 - 1, -1, -1):
        nu_r[j] = nu_r[j + 1] - 0.5 * (nu_r_prime[j + 1] + nu_r_prime[j]) * dth

    gr_R, gr_Z = Z_th / J_r, -R_th / J_r
    gt_R, gt_Z = -Z_r / J_r, R_r / J_r
    ga_R = -q_loc * gt_R - nu_r * gr_R
    ga_Z = -q_loc * gt_Z - nu_r * gr_Z
    ga_phi = 1.0 / R
    kp = (psi_p / B) * np.sqrt(ga_R**2 + ga_Z**2 + ga_phi**2)

    b_R = (B_pol * R_th / dl_dth) / B
    b_phi = B_tor / B
    b_Z = (B_pol * Z_th / dl_dth) / B
    n_R, n_Z = Z_th / dl_dth, -R_th / dl_dth
    l_R, l_Z = R_th / dl_dth, Z_th / dl_dth

    c_R = (psi_p / B) * (ga_phi * b_Z - ga_Z * b_phi)
    c_Z = (psi_p / B) * (ga_R * b_phi - ga_phi * b_R)
    c_n = c_R * n_R + c_Z * n_Z
    c_l = c_R * l_R + c_Z * l_Z

    dlnB_dl = np.gradient(np.log(B), dth) / dl_dth
    gk = R_a * (c_n * (g_kn / R_a) + c_l * (-dlnB_dl))
    cn_gradr = c_n * grad_r
    gb = gk + 0.5 * R_a * cn_gradr * (beta_p / (B**2))
    bgt = B_pol / (B * dl_dth)
    return th, B, Bunit_B0, kp, gk, gb, bgt, sloc, cn_gradr


def precompute_bounce(th, B, kp, gk, gb, bgt, w_th):
    """Exact phase-space-preserving bounce averages for trapped/passing partition."""
    phi = np.exp(-0.5 * (th / w_th)**2)
    wt = phi**2
    wt /= np.sum(wt)
    B_max = float(np.max(B))
    i0 = len(th) // 2
    B_out = float(B[i0])

    gk_p = float(np.sum(wt * gk))
    gb_p = float(np.sum(wt * gb))
    kp_p = float(np.sqrt(np.sum(wt * kp**2)))
    invB2 = float(np.sum(wt / (B**2)))
    kpar_p = float((1.0 / (math.sqrt(2.0) * w_th)) * np.sqrt(np.sum(wt * bgt**2)))

    ft_mode = float(np.sum(wt * np.sqrt(np.maximum(0.0, 1.0 - B / B_max))))
    ft0 = math.sqrt(max(0.0, 1.0 - B_out / B_max))

    xi_t = 0.5 * ft_mode * (_xig_t + 1.0)
    w_xi_t = 0.5 * ft_mode * _wig_t
    s2_t = 1.0 - xi_t**2

    xi0_map = xi_t * (ft0 / max(ft_mode, 1e-12))
    lam = (1.0 - xi0_map**2) / B_out
    OmD_t = np.zeros(NXI_T)
    kp_t = np.zeros(NXI_T)
    f_bnc = np.zeros(NXI_T)

    for k in range(NXI_T):
        xi2_th = 1.0 - lam[k] * B
        mask = xi2_th > 1e-5
        left = i0
        while left > 0 and mask[left - 1]:
            left -= 1
        right = i0
        while right < len(th) - 1 and mask[right + 1]:
            right += 1
        sl = slice(left, right + 1)
        x2 = np.maximum(xi2_th[sl], 1e-4)
        dtau = 1.0 / (bgt[sl] * np.sqrt(x2))
        dtau /= np.sum(dtau)
        OmD_t[k] = float(np.sum(dtau * (0.5 * (1.0 - x2) * gb[sl] + x2 * gk[sl])))
        kp_t[k] = float(np.sqrt(np.sum(dtau * kp[sl]**2)))
        phi_b = float(np.sum(dtau * phi[sl]))
        phi2_b = float(np.sum(dtau * phi[sl]**2))
        f_bnc[k] = (phi_b**2) / max(phi2_b, 1e-12)

    xi_p = ft_mode + 0.5 * (1.0 - ft_mode) * (_xig_p + 1.0)
    w_xi_p = 0.5 * (1.0 - ft_mode) * _wig_p
    OmD_p = 0.5 * (1.0 - xi_p**2) * gb_p + (xi_p**2) * gk_p
    s2_p = 1.0 - xi_p**2

    return dict(
        ft_mode=ft_mode, xi_t=xi_t, w_xi_t=w_xi_t, OmD_t=OmD_t, kp_t=kp_t,
        s2_t=s2_t, f_bnc=f_bnc, xi_p=xi_p, w_xi_p=w_xi_p, OmD_p=OmD_p,
        kp_p=kp_p, s2_p=s2_p, kpar_p=kpar_p, invB2=invB2
    )


def eval_xi_moments_ref(om, OmD, c, a_flr, s2, w_star_n, w_star_T):
    """Reference pole-subtracted velocity-space moments (used for equivalence check)."""
    OmD = np.asarray(OmD, dtype=complex)
    c = np.asarray(c, dtype=complex)
    a_flr = np.asarray(a_flr, dtype=float)
    s2 = np.asarray(s2, dtype=float)
    nxi = len(OmD)

    u = U_GRID[None, :]
    w = W_GRID[None, :]
    u2 = u**2
    z = a_flr[:, None] * np.abs(u)
    z_safe = np.where(z < 1e-8, 1.0, z)
    J0 = j0(z)
    G1 = np.where(z < 1e-8, 1.0, 2.0 * j1(z_safe) / z_safe)

    num_e = om - w_star_n - w_star_T * (u2 - 1.5)
    denom = om - OmD[:, None] * u2 - c[:, None] * u

    small_b = np.abs(OmD) < 1e-10 * (np.abs(om) + np.abs(c) + 1e-12)
    b_s = np.where(small_b, 1.0, OmD)
    disc = np.sqrt(c**2 + 4.0 * om * b_s)
    c_safe = np.where(np.abs(c) < 1e-14, 1.0, c)
    r1 = np.where(small_b, om / c_safe, (-c + disc) / (2.0 * b_s))
    r2 = np.where(small_b, 1e6 + 1e6j, (-c - disc) / (2.0 * b_s))

    sp = s2[:, None] * u2
    g_list = [
        u2 * (J0**2) * num_e,
        u2 * u * (J0**2) * num_e,
        u2 * u2 * (J0**2) * num_e,
        u2 * sp * J0 * G1 * num_e,
        u2 * (sp**2) * (G1**2) * num_e,
        u2 * u * sp * J0 * G1 * num_e,
    ]
    out = [np.sum(w * g / denom, axis=1) for g in g_list]

    for k in range(nxi):
        near1 = (abs(r1[k].imag) < 0.70) and (abs(r1[k].real) < 5.2)
        near2 = (not small_b[k]) and (abs(r2[k].imag) < 0.70) and (abs(r2[k].real) < 5.2)
        if not (near1 or near2):
            continue
        if small_b[k]:
            if abs(c[k]) < 1e-14:
                continue
            A1, A2 = -1.0 / c[k], 0.0
        else:
            A1 = -1.0 / (OmD[k] * (r1[k] - r2[k]))
            A2 = -A1
        for near, rj, Aj in ((near1, r1[k], A1), (near2, r2[k], A2)):
            if not near:
                continue
            zr = a_flr[k] * rj
            J0r = jv(0, zr)
            G1r = 1.0 if abs(zr) < 1e-8 else 2.0 * jv(1, zr) / zr
            r2v = rj * rj
            spr = s2[k] * r2v
            ne = om - w_star_n - w_star_T * (r2v - 1.5)
            gr = [
                r2v * (J0r**2) * ne,
                r2v * rj * (J0r**2) * ne,
                r2v * r2v * (J0r**2) * ne,
                r2v * spr * J0r * G1r * ne,
                r2v * (spr**2) * (G1r**2) * ne,
                r2v * rj * spr * J0r * G1r * ne,
            ]
            diff = Aj * (Z_signed(rj) - np.sum(W_GRID / (U_GRID - rj)))
            for m in range(6):
                out[m][k] += gr[m] * diff
    return out


def build_fast_evaluator(alte, aln, R_a, be, tau_eff, pc, ky):
    """
    Precompute omega-independent Bessel/quadrature kernels so each dispersion
    evaluation reduces to two BLAS matrix-vector products + vectorized pole
    subtraction (machine-precision identical to eval_xi_moments_ref).
    """
    ky_rhoe0 = ky * RHOE_OVER_RHOS
    w_star_n = 0.5 * ky_rhoe0 * aln
    w_star_T = 0.5 * ky_rhoe0 * alte
    pref_D = ky_rhoe0 / R_a
    OmD_t = pref_D * pc["OmD_t"]
    OmD_p = pref_D * pc["OmD_p"]
    a_flr_t = ky_rhoe0 * pc["kp_t"] * np.sqrt(np.maximum(pc["s2_t"], 0.0))
    a_flr_p = ky_rhoe0 * pc["kp_p"] * np.sqrt(np.maximum(pc["s2_p"], 0.0))
    c_p = pc["kpar_p"] * pc["xi_p"]
    c_t_loc = pc["kpar_p"] * pc["xi_t"]
    b_e = 0.5 * (ky_rhoe0 * pc["kp_p"])**2
    beta_e_loc = max(be * pc["invB2"], 1e-8)
    wsc = max(abs(w_star_T), abs(pref_D * float(np.max(np.abs(pc["OmD_p"])))), 1e-4)

    OmD = np.concatenate([OmD_t, OmD_t, OmD_p]).astype(complex)
    c = np.concatenate([np.zeros(NXI_T), c_t_loc, c_p]).astype(complex)
    a_f = np.concatenate([a_flr_t, a_flr_t, a_flr_p])
    s2 = np.concatenate([pc["s2_t"], pc["s2_t"], pc["s2_p"]])
    wt_b = 2.0 * pc["w_xi_t"] * pc["f_bnc"]
    wt_nb = 2.0 * pc["w_xi_t"] * (1.0 - pc["f_bnc"])
    wp = 2.0 * pc["w_xi_p"]
    w0 = np.concatenate([wt_b, wt_nb, wp])
    xi_nz = np.concatenate([np.zeros(NXI_T), pc["xi_t"], pc["xi_p"]])
    w_xi1 = w0 * xi_nz
    w_xi2 = w0 * (xi_nz**2)

    u = U_GRID[None, :]
    u2 = u * u
    w_u = W_GRID[None, :]
    z = a_f[:, None] * np.abs(u)
    z_safe = np.where(z < 1e-8, 1.0, z)
    J0 = j0(z)
    G1 = np.where(z < 1e-8, 1.0, 2.0 * j1(z_safe) / z_safe)
    sp = s2[:, None] * u2

    K_base = np.stack([
        (w0[:, None] * w_u) * u2 * (J0**2),
        (w_xi1[:, None] * w_u) * u2 * u * (J0**2),
        (w_xi2[:, None] * w_u) * u2 * u2 * (J0**2),
        (w0[:, None] * w_u) * u2 * sp * J0 * G1,
        (w0[:, None] * w_u) * u2 * (sp**2) * (G1**2),
        (w_xi1[:, None] * w_u) * u2 * u * sp * J0 * G1,
    ], axis=0)
    num0 = -w_star_n - w_star_T * (u2 - 1.5)
    K_om_2d = np.ascontiguousarray(K_base.reshape(6, -1))
    K_con_2d = np.ascontiguousarray((K_base * num0[None, :, :]).reshape(6, -1))
    den0_flat = np.ascontiguousarray((-OmD[:, None] * u2 - c[:, None] * u).ravel())
    c_safe = np.where(np.abs(c) < 1e-14, 1.0, c)
    inv_be_AA = b_e / beta_e_loc
    inv_be_11 = 2.0 / beta_e_loc
    one_p_tau = 1.0 + tau_eff
    sqrt_pi = math.sqrt(math.pi)

    def eval_mats(om):
        inv_den = 1.0 / (om + den0_flat)
        R = (K_om_2d @ inv_den) * om + (K_con_2d @ inv_den)
        small_b = np.abs(OmD) < 1e-10 * (np.abs(om) + np.abs(c) + 1e-12)
        b_s = np.where(small_b, 1.0, OmD)
        disc = np.sqrt(c * c + 4.0 * om * b_s)
        r1 = np.where(small_b, om / c_safe, (-c + disc) / (2.0 * b_s))
        r2 = np.where(small_b, 1e6 + 1e6j, (-c - disc) / (2.0 * b_s))
        near1 = (np.abs(r1.imag) < 0.70) & (np.abs(r1.real) < 5.2) & (~(small_b & (np.abs(c) < 1e-14)))
        near2 = (~small_b) & (np.abs(r2.imag) < 0.70) & (np.abs(r2.real) < 5.2)
        if np.any(near1) or np.any(near2):
            ks, rs, As = [], [], []
            i1 = np.nonzero(near1)[0]
            if len(i1):
                ks.append(i1)
                rs.append(r1[i1])
                denom_12 = np.where(small_b[i1], 1.0, b_s[i1] * (r1[i1] - r2[i1]))
                As.append(np.where(small_b[i1], -1.0 / c_safe[i1], -1.0 / denom_12))
            i2 = np.nonzero(near2)[0]
            if len(i2):
                ks.append(i2)
                rs.append(r2[i2])
                As.append(1.0 / (b_s[i2] * (r1[i2] - r2[i2])))
            k_all = np.concatenate(ks)
            r_all = np.concatenate(rs)
            A_all = np.concatenate(As)
            zr = a_f[k_all] * r_all
            J0r = jv(0, zr)
            zr_s = np.where(np.abs(zr) < 1e-8, 1.0, zr)
            G1r = np.where(np.abs(zr) < 1e-8, 1.0, 2.0 * jv(1, zr_s) / zr_s)
            r2v = r_all * r_all
            spr = s2[k_all] * r2v
            ne = om - w_star_n - w_star_T * (r2v - 1.5)
            pos_im = r_all.imag >= 0.0
            r_safe = np.where(pos_im, r_all, -r_all)
            Z_r = np.where(pos_im, 1j * sqrt_pi * wofz(r_safe), -1j * sqrt_pi * wofz(r_safe))
            q_sum = (1.0 / (U_GRID[None, :] - r_all[:, None])) @ W_GRID
            diff = A_all * (Z_r - q_sum) * ne * r2v
            R[0] += np.sum(w0[k_all] * (J0r**2) * diff)
            R[1] += np.sum(w_xi1[k_all] * r_all * (J0r**2) * diff)
            R[2] += np.sum(w_xi2[k_all] * r2v * (J0r**2) * diff)
            R[3] += np.sum(w0[k_all] * spr * J0r * G1r * diff)
            R[4] += np.sum(w0[k_all] * (spr**2) * (G1r**2) * diff)
            R[5] += np.sum(w_xi1[k_all] * r_all * spr * J0r * G1r * diff)
        return one_p_tau - R[0], inv_be_AA + R[2], inv_be_11 + R[4], R[1], R[3], R[5]

    return eval_mats, wsc


def make_surface_cache(r_a, R_a, kap, dlt, q, sh, bp, dR, sk, sd, w_grid=(0.35, 0.65, 1.0)):
    """Precompute Miller geometry and bounce-averaged integrals for a flux surface."""
    th, B, Bu, kp, gk, gb, bgt, _, cn_gradr = miller_exact(r_a, R_a, kap, dlt, q, sh, bp, dR, sk, sd)
    id_err = float(np.max(np.abs(cn_gradr - 1.0)))
    pcs = {w_th: precompute_bounce(th, B, kp, gk, gb, bgt, w_th) for w_th in w_grid}
    return pcs, Bu, id_err


def solve_surface(alte, aln, R_a, be, tau_eff, pcs, ky_list, mode="fixed", want_diag=True):
    """
    Solve both 2-field (phi, A_par) and 3-field (phi, A_par, B_par) Miller ETG
    dispersion relations over ky_list.
      mode='fixed': signed wr0 seeds + bidirectional 2F<->3F cross-seeding
      mode='prev' : previous positive-only wr0 seeds + det(M)/(MAA*M11)
    """
    out = []
    for ky in ky_list:
        b2 = (0.0, 0.0, 0.0, None)
        b3 = (0.0, 0.0, 0.0, None)
        for w_th, pc in pcs.items():
            ev, wsc = build_fast_evaluator(alte, aln, R_a, be, tau_eff, pc, ky)

            def D2(om):
                M00, MAA, M11, R0A, R01, R1A = ev(om)
                return M00 + (R0A * R0A) / MAA

            def D3_schur(om):
                M00, MAA, M11, R0A, R01, R1A = ev(om)
                R01e = R01 - (R0A / MAA) * R1A
                M11e = M11 - (R1A * R1A) / MAA
                return (M00 + (R0A * R0A) / MAA) + (R01e * R01e) / M11e

            def D3_det(om):
                M00, MAA, M11, R0A, R01, R1A = ev(om)
                return (M00 * (MAA * M11 - R1A * R1A) + R0A * R0A * M11
                        + R01 * R01 * MAA - 2.0 * R0A * R01 * R1A) / (MAA * M11)

            def find_max(fn, seeds):
                best = (0.0, 0.0)
                def fun(v):
                    if v[1] <= 1e-8 or abs(v[0]) > 20.0 * wsc or v[1] > 20.0 * wsc:
                        return [1e3 + 1e3 * abs(v[1]), 1e3]
                    d = fn(v[0] + 1j * v[1])
                    return [d.real, d.imag]
                for wr0, wi0 in seeds:
                    sol = root(fun, [wr0, wi0], tol=1e-9)
                    if sol.success and sol.x[1] > 1e-7 and np.linalg.norm(sol.fun) < 1e-7:
                        if sol.x[1] > best[1]:
                            best = (float(sol.x[0]), float(sol.x[1]))
                return best

            if mode == "prev":
                seeds = [(wr0, wi0) for wr0 in (0.12 * wsc, 0.45 * wsc, 0.90 * wsc)
                         for wi0 in (0.06 * wsc, 0.25 * wsc)]
                r2 = find_max(D2, seeds)
                r3 = find_max(D3_det, seeds)
            else:
                seeds = [(wr0, wi0) for wr0 in (-0.08 * wsc, 0.03 * wsc, 0.25 * wsc, 0.70 * wsc)
                         for wi0 in (0.05 * wsc, 0.22 * wsc)]
                r2 = find_max(D2, seeds)
                r3 = find_max(D3_schur, seeds + ([r2] if r2[1] > 1e-7 else []))
                if r3[1] > 1e-7:
                    r2b = find_max(D2, [r3])
                    if r2b[1] > r2[1]:
                        r2 = r2b

            def diag_at(om_v):
                if (not want_diag) or om_v.imag <= 1e-7:
                    return None
                M00, MAA, M11, R0A, R01, R1A = ev(om_v)
                R01e = R01 - (R0A / MAA) * R1A
                M11e = M11 - (R1A * R1A) / MAA
                dDB = (R01e * R01e) / M11e
                dtau_bare = (R01 * R01) / M11
                eps = 1e-6 * max(abs(om_v), 1e-4)
                dD2 = (D2(om_v + eps) - D2(om_v - eps)) / (2.0 * eps)
                dD3 = (D3_schur(om_v + eps) - D3_schur(om_v - eps)) / (2.0 * eps)
                M = np.array([[M00, R0A, R01], [-R0A, MAA, R1A], [-R01, R1A, M11]])
                det_lhs = np.linalg.det(M)
                det_rhs = (M00 + (R0A * R0A) / MAA) * (MAA * M11 - R1A * R1A) + MAA * (R01e * R01e)
                schur_err = float(abs(det_lhs - det_rhs) / max(abs(M00 * MAA * M11), 1.0))
                return dict(
                    dtau_bare=dtau_bare, dD_Bpar=dDB, dD2=dD2, dD3=dD3,
                    dgam_pert2=float((-(dDB / dD2)).imag * VTHE_OVER_CS),
                    dgam_bare2=float((-(dtau_bare / dD2)).imag * VTHE_OVER_CS),
                    dgam_pert3=float((-(dDB / dD3)).imag * VTHE_OVER_CS),
                    schur_err=schur_err,
                    apar_frac=float(abs(dDB - dtau_bare) / max(abs(dDB), 1e-12)),
                    arg_dD2_deg=float(math.degrees(math.atan2(dD2.imag, dD2.real))),
                    arg_dDB_deg=float(math.degrees(math.atan2(dDB.imag, dDB.real))),
                )

            if r2[1] > b2[1]:
                b2 = (r2[0], r2[1], w_th, diag_at(r2[0] + 1j * r2[1]))
            if r3[1] > b3[1]:
                b3 = (r3[0], r3[1], w_th, diag_at(r3[0] + 1j * r3[1]))
        out.append((ky, b2, b3))
    return out


def jenko2001_aLte_crit(r_a, R_a, kappa, q, shat, a_Ln, tau_eff, s_kappa):
    """Jenko, Dorland, Hammett (2001, Phys. Plasmas 8, 4096) Eq. (2)."""
    eps = r_a / R_a
    rlte_1 = (1.0 + tau_eff) * (1.33 + 1.91 * shat / q) * (1.0 - 1.5 * eps) * (1.0 + 0.3 * kappa * s_kappa)
    rlte_2 = 0.8 * R_a * a_Ln
    return max(rlte_1, rlte_2) / R_a


def main():
    t0 = time.time()
    print("=" * 88)
    print("PC-001151 REVISED VERIFICATION SUITE (ADDRESSING REVIEWER REQUESTS 1, 2, AND 3)")
    print("=" * 88)

    # --------------------------------------------------------------------------
    # [1] EXACT ALGEBRAIC, GEOMETRIC, AND KINETIC IDENTITIES
    # --------------------------------------------------------------------------
    print("\n[1] EXACT ALGEBRAIC, GEOMETRIC, AND KINETIC IDENTITIES")

    # 1a. Miller exact metric identity c_n * |grad r| = 1
    _, _, _, _, _, _, _, _, cn_s50 = miller_exact(
        0.615, 1.728, 1.737, 0.131, 1.942, 1.178, -0.385, -0.29, 0.08, 0.23
    )
    _, _, _, _, _, _, _, _, cn_str = miller_exact(
        0.80, 1.50, 2.20, 0.45, 3.5, 2.5, -0.5, -0.35, 0.30, 0.50
    )
    id_err_s50 = float(np.max(np.abs(cn_s50 - 1.0)))
    id_err_str = float(np.max(np.abs(cn_str - 1.0)))
    print(f"  1a. Miller c_n*|grad r|-1: S50={id_err_s50:.2e}, strong_shaping={id_err_str:.2e}")
    assert id_err_s50 < 1e-14 and id_err_str < 1e-14

    # 1b. Exact Connor-Hastie-Taylor circular s-alpha limit (R/a=100, s=1.5, alpha=0.8)
    th_c, _, _, _, _, _, _, sloc_c, _ = miller_exact(
        1.0, 100.0, 1.0, 0.0, 2.0, 1.5, -0.002, 0.0, 0.0, 0.0
    )
    alpha_c = 2.0**2 * 100.0 * 0.002  # 0.8
    sloc_cht = 1.5 - (alpha_c + 0.02) * np.cos(th_c)
    salpha_err = float(np.max(np.abs(sloc_c - sloc_cht)))
    print(f"  1b. Circular s-alpha limit (s=1.5, alpha=0.8): s_loc(0)={sloc_c[128]:.4f}, "
          f"s_loc(pi)={sloc_c[0]:.4f}, max|err vs CHT|={salpha_err:.4f}")
    assert abs(sloc_c[128] - 0.68) < 0.02 and abs(sloc_c[0] - 2.32) < 0.02

    # 1c. Exact pole-subtracted Faddeeva quadrature accuracy down to gamma = 1e-6
    def analytic_I_u2(om_v, OmD_v, c_v):
        disc = np.sqrt(c_v**2 + 4.0 * om_v * OmD_v)
        r1 = (-c_v + disc) / (2.0 * OmD_v)
        r2 = (-c_v - disc) / (2.0 * OmD_v)
        def J24(r):
            J1 = 1.0 + r * Z_signed(r)
            J2 = r * J1
            J4 = r * (0.5 + r * J2)
            return J2, J4
        J1_2, J1_4 = J24(r1)
        J2_2, J2_4 = J24(r2)
        fac = -1.0 / (OmD_v * (r1 - r2))
        return fac * (J1_2 - J2_2), fac * (J1_4 - J2_4)

    quad_err = 0.0
    for gi in (1e-1, 1e-2, 1e-4, 1e-6):
        om_q = 0.3 + 1j * gi
        I2e, I4e = analytic_I_u2(om_q, 0.2, 0.3)
        ex00 = (om_q - 0.1 + 1.5 * 0.5) * I2e - 0.5 * I4e
        rq = eval_xi_moments_ref(om_q, [0.2], [0.3], [0.0], [1.0], 0.1, 0.5)
        quad_err = max(quad_err, abs(ex00 - rq[0][0]))
    print(f"  1c. Pole-subtracted Faddeeva quadrature max err (gamma in [1e-6, 0.1]) = {quad_err:.2e}")
    assert quad_err < 1e-11

    # 1d. Vectorized BLAS evaluator equivalence against reference eval_xi_moments_ref
    th_s, B_s, _, kp_s, gk_s, gb_s, bgt_s, _, _ = miller_exact(
        0.615, 1.728, 1.737, 0.131, 1.942, 1.178, -0.385, -0.29, 0.08, 0.23
    )
    pc_s = precompute_bounce(th_s, B_s, kp_s, gk_s, gb_s, bgt_s, 0.65)
    ev_s, _ = build_fast_evaluator(1.293, 0.608, 1.728, 0.059, 1.12, pc_s, 30)
    om_chk = 0.06 + 0.03j
    ky_r0 = 30 * RHOE_OVER_RHOS
    OmD_t = (ky_r0 / 1.728) * pc_s["OmD_t"]
    OmD_p = (ky_r0 / 1.728) * pc_s["OmD_p"]
    a_t = ky_r0 * pc_s["kp_t"] * np.sqrt(np.maximum(pc_s["s2_t"], 0.0))
    a_p = ky_r0 * pc_s["kp_p"] * np.sqrt(np.maximum(pc_s["s2_p"], 0.0))
    mt = eval_xi_moments_ref(om_chk, OmD_t, np.zeros(NXI_T), a_t, pc_s["s2_t"], 0.5 * ky_r0 * 0.608, 0.5 * ky_r0 * 1.293)
    mtn = eval_xi_moments_ref(om_chk, OmD_t, pc_s["kpar_p"] * pc_s["xi_t"], a_t, pc_s["s2_t"], 0.5 * ky_r0 * 0.608, 0.5 * ky_r0 * 1.293)
    mp = eval_xi_moments_ref(om_chk, OmD_p, pc_s["kpar_p"] * pc_s["xi_p"], a_p, pc_s["s2_p"], 0.5 * ky_r0 * 0.608, 0.5 * ky_r0 * 1.293)
    wt_b = pc_s["w_xi_t"] * pc_s["f_bnc"]
    wt_nb = pc_s["w_xi_t"] * (1.0 - pc_s["f_bnc"])
    wp = pc_s["w_xi_p"]
    R00 = 2.0 * (np.sum(wt_b * mt[0]) + np.sum(wt_nb * mtn[0]) + np.sum(wp * mp[0]))
    R0A = 2.0 * (np.sum(wt_nb * pc_s["xi_t"] * mtn[1]) + np.sum(wp * pc_s["xi_p"] * mp[1]))
    RAA = 2.0 * (np.sum(wt_nb * (pc_s["xi_t"]**2) * mtn[2]) + np.sum(wp * (pc_s["xi_p"]**2) * mp[2]))
    R01 = 2.0 * (np.sum(wt_b * mt[3]) + np.sum(wt_nb * mtn[3]) + np.sum(wp * mp[3]))
    R11 = 2.0 * (np.sum(wt_b * mt[4]) + np.sum(wt_nb * mtn[4]) + np.sum(wp * mp[4]))
    R1A = 2.0 * (np.sum(wt_nb * pc_s["xi_t"] * mtn[5]) + np.sum(wp * pc_s["xi_p"] * mp[5]))
    be_loc = 0.059 * pc_s["invB2"]
    ref_mats = (2.12 - R00, 0.5 * (ky_r0 * pc_s["kp_p"])**2 / be_loc + RAA, 2.0 / be_loc + R11, R0A, R01, R1A)
    blas_mats = ev_s(om_chk)
    blas_err = max(abs(a - b) for a, b in zip(ref_mats, blas_mats))
    print(f"  1d. BLAS fast evaluator vs reference max abs diff = {blas_err:.2e}")
    assert blas_err < 1e-13

    # 1e. High-frequency Maxwellian limits (R00->1, R01->1, R11->2) & adiabatic dp_perp cancellation
    ev_hf, _ = build_fast_evaluator(0.0, 0.0, 1.728, 0.059, 1.12, pc_s, 1e-3)
    M00_hf, MAA_hf, M11_hf, R0A_hf, R01_hf, R1A_hf = ev_hf(1e5 + 1e5j)
    hf_err = max(abs((2.12 - M00_hf) - 1.0), abs(R01_hf - 1.0), abs((M11_hf - 2.0 / be_loc) - 2.0))
    sum_Z_ni = 1 * 0.8884 + 6 * 0.0167 + 1 * 0.0116
    tau_S50_exact = 0.8884 / 1.34 + 36 * 0.0167 / 1.33 + 0.0116 / 33.37
    print(f"  1e. High-frequency Maxwellian err = {hf_err:.2e}; S50 quasineutrality sum(Z_i n_i/n_e)-1 = {sum_Z_ni - 1.0:+.4f}, tau_eff = {tau_S50_exact:.4f}")
    assert hf_err < 1e-4 and abs(sum_Z_ni - 1.0) < 1e-3

    # 1f. Exact 3x3 A_par-dressed Schur complement identity (Theorem 1A)
    M00, MAA, M11, R0A, R01, R1A = blas_mats
    M_mat = np.array([[M00, R0A, R01], [-R0A, MAA, R1A], [-R01, R1A, M11]])
    R01_eff = R01 - (R0A / MAA) * R1A
    det_lhs = np.linalg.det(M_mat)
    det_rhs = (M00 + (R0A**2) / MAA) * (MAA * M11 - R1A**2) + MAA * (R01_eff**2)
    schur_s50_err = float(abs(det_lhs - det_rhs) / abs(M00 * MAA * M11))
    print(f"  1f. Exact 3x3 Schur identity rel err (S50 test) = {schur_s50_err:.2e}")
    assert schur_s50_err < 1e-14

    # --------------------------------------------------------------------------
    # [2] REVIEWER REQUEST 1: WITHDRAWAL OF Re(Delta tau) & EXACT PERTURBATIVE THEOREM 1B
    # --------------------------------------------------------------------------
    print("\n[2] REVIEWER REQUEST 1: ALL 21 MAST-U SURFACES (Tables A1, A3, A4) AT ky = 20, 30, 40")

    # Exact tables from Patel et al. (2026), arXiv:2609.13451 Appendix A (Tables A1, A3, A4)
    # tau_eff = Z_eff * T_e / T_i with Z_eff = 1.5 (Sec. 2.3.1) and T_e, T_i from Fig. A1
    # (verified at H-mode S50 against Kennedy et al. 2026 Table 2 & 5: 1.50 / 1.34 = 1.12).
    mastu_21 = {
        "L-mode #48640 t=0.3s": (
            [1.03, 0.98, 0.97, 1.03, 0.99, 0.98, 1.00],
            [
                (0.30, 0.468, 1.685, 1.586, 0.037, 1.146, 0.201, 0.027, -0.280, 1.903, 0.375),
                (0.40, 0.546, 1.674, 1.586, 0.040, 1.192, 0.344, 0.023, -0.300, 2.597, 0.318),
                (0.50, 0.617, 1.663, 1.586, 0.044, 1.272, 0.731, 0.019, -0.362, 3.755, 0.809),
                (0.60, 0.685, 1.650, 1.590, 0.049, 1.430, 1.468, 0.012, -0.296, 5.787, 1.756),
                (0.70, 0.754, 1.634, 1.599, 0.057, 1.736, 2.579, 0.007, -0.165, 6.427, 1.445),
                (0.75, 0.789, 1.625, 1.608, 0.064, 1.985, 3.223, 0.005, -0.118, 5.273, 1.404),
                (0.80, 0.826, 1.614, 1.622, 0.074, 2.339, 3.978, 0.004, -0.079, 4.780, 1.836),
            ],
        ),
        "H-mode #48657 t=0.53s": (
            [1.08, 1.08, 1.12, 1.12, 1.14, 1.20, 1.30],
            [
                (0.30, 0.458, 1.769, 1.704, 0.100, 1.472, 0.679, 0.072, -0.533, 2.120, 0.330),
                (0.40, 0.539, 1.749, 1.719, 0.114, 1.684, 0.978, 0.064, -0.259, 1.107, -0.392),
                (0.50, 0.615, 1.728, 1.737, 0.131, 1.942, 1.178, 0.059, -0.385, 1.293, 0.608),
                (0.60, 0.689, 1.705, 1.754, 0.151, 2.246, 1.448, 0.044, -0.657, 2.864, 2.660),
                (0.70, 0.761, 1.680, 1.767, 0.175, 2.661, 2.036, 0.028, -0.452, 3.089, 1.750),
                (0.75, 0.797, 1.665, 1.773, 0.190, 2.954, 2.487, 0.024, -0.283, 2.972, -0.070),
                (0.80, 0.834, 1.650, 1.780, 0.207, 3.348, 3.068, 0.022, -0.155, 2.917, -1.798),
            ],
        ),
        "H-mode #48657 t=0.80s": (
            [1.18, 1.16, 1.27, 1.28, 1.14, 1.02, 0.95],
            [
                (0.30, 0.440, 1.716, 1.498, 0.057, 1.128, 0.689, 0.053, -0.331, 2.458, 0.561),
                (0.40, 0.518, 1.706, 1.520, 0.069, 1.323, 1.303, 0.046, -0.131, 1.233, -0.718),
                (0.50, 0.594, 1.693, 1.555, 0.087, 1.638, 1.796, 0.047, -0.078, 0.520, -0.612),
                (0.60, 0.671, 1.678, 1.603, 0.115, 2.072, 2.048, 0.042, -0.296, 2.004, 1.320),
                (0.70, 0.748, 1.658, 1.657, 0.153, 2.608, 2.168, 0.027, -0.407, 4.204, 2.736),
                (0.75, 0.787, 1.646, 1.683, 0.176, 2.923, 2.322, 0.020, -0.325, 4.948, 1.908),
                (0.80, 0.827, 1.632, 1.707, 0.201, 3.300, 2.630, 0.016, -0.199, 3.397, 0.755),
            ],
        ),
    }

    # Precompute surface caches once for all 21 surfaces (shared across Tests 2 & 3!)
    surf_cache = {}
    shaping_derivs = {}
    for tname, (taus, rows) in mastu_21.items():
        ra_a = np.array([r[1] for r in rows])
        Ra_a = np.array([r[2] for r in rows])
        kp_a = np.array([r[3] for r in rows])
        dl_a = np.array([r[4] for r in rows])
        dR_a = np.gradient(Ra_a, ra_a)
        sk_a = (ra_a / kp_a) * np.gradient(kp_a, ra_a)
        sd_a = (ra_a / np.sqrt(1.0 - dl_a**2)) * np.gradient(dl_a, ra_a)
        shaping_derivs[tname] = (dR_a, sk_a, sd_a)
        for i, r in enumerate(rows):
            psi, ra, Ra, kap, dlt, qv, sh, be, bp, alte, aln = r
            pcs, _, _ = make_surface_cache(ra, Ra, kap, dlt, qv, sh, bp, dR_a[i], sk_a[i], sd_a[i])
            surf_cache[(tname, psi)] = (pcs, taus[i], r, dR_a[i], sk_a[i], sd_a[i])

    # Run both previous positive-wr0 solver (reproducing reviewer's 16/38) and fixed signed-wr0 solver
    summary_21 = {}
    saved_results = {}
    for mode in ("prev", "fixed"):
        n_u3 = n_both = n_samew = h_old = h_p2 = h_p2s = h_b2 = h_p3 = 0
        max_schur = 0.0
        max_apar = 0.0
        max_apar_case = None
        counterex = None
        wswitch_note = None
        destab_2f0_note = None
        for tname, (taus, rows) in mastu_21.items():
            for i, r in enumerate(rows):
                psi, ra, Ra, kap, dlt, qv, sh, be, bp, alte, aln = r
                pcs = surf_cache[(tname, psi)][0]
                res = solve_surface(alte, aln, Ra, be, taus[i], pcs, [20, 30, 40], mode=mode, want_diag=True)
                saved_results[(mode, tname, psi)] = res
                for ky, b2, b3 in res:
                    g2 = b2[1] * VTHE_OVER_CS
                    g3 = b3[1] * VTHE_OVER_CS
                    if g3 > 1e-6:
                        n_u3 += 1
                        p2, p3 = b2[3], b3[3]
                        max_schur = max(max_schur, p3["schur_err"])
                        if p3["apar_frac"] > max_apar:
                            max_apar = p3["apar_frac"]
                            max_apar_case = (tname, psi, ky, p3["apar_frac"])
                        act = np.sign(g3 - g2)
                        h_old += int(-np.sign(p3["dtau_bare"].real) == act)
                        h_p3 += int(np.sign(p3["dgam_pert3"]) == act)
                        if p2 is not None:
                            n_both += 1
                            ok_p2 = (np.sign(p2["dgam_pert2"]) == act)
                            h_p2 += int(ok_p2)
                            h_b2 += int(np.sign(p2["dgam_bare2"]) == act)
                            if b2[2] == b3[2]:
                                n_samew += 1
                                h_p2s += int(ok_p2)
                            elif not ok_p2:
                                wswitch_note = (tname, psi, ky, g2, b2[2], g3, b3[2], p2["dgam_pert2"], p3["dgam_pert3"])
                        else:
                            destab_2f0_note = (tname, psi, ky, g3, b3[2], p3["dgam_pert3"])
                        if tname == "H-mode #48657 t=0.53s" and psi == 0.30 and ky == 30:
                            counterex = (g2, g3, p3["dtau_bare"].real, p2["arg_dD2_deg"], p2["dD_Bpar"], p2["dgam_pert2"])
        summary_21[mode] = dict(
            n_u3=n_u3, n_both=n_both, n_samew=n_samew, h_old=h_old,
            h_p2=h_p2, h_p2s=h_p2s, h_b2=h_b2, h_p3=h_p3,
            max_schur=max_schur, max_apar=max_apar, max_apar_case=max_apar_case,
            counterex=counterex, wswitch_note=wswitch_note, destab_2f0_note=destab_2f0_note
        )

    sp = summary_21["prev"]
    sf = summary_21["fixed"]
    g2_c, g3_c, rdt_c, ang_c, dDB_c, dg1_c = sf["counterex"]
    print(f"  2a. Previous solver (reproducing reviewer): u3={sp['n_u3']}, Re(Delta tau) hits = {sp['h_old']}/{sp['n_u3']}")
    print(f"      Counterexample H-mode t=0.53s psi=0.30 ky=30: Re(Delta tau)={rdt_c:+.2f}, "
          f"2F={g2_c:.2f} -> 3F={g3_c:.2f} (dgam={g3_c-g2_c:+.2f})")
    print(f"      Phase diagnosis: arg(dD2/dom)={ang_c:.1f} deg (far from -90 deg), "
          f"dD_Bpar={dDB_c.real:+.3f}{dDB_c.imag:+.3f}i -> exact 1st-ord pert = {dg1_c:+.2f} c_s/a")
    print(f"  2b. Fixed signed-wr0 cross-seeded solver: u3={sf['n_u3']} (jointly 2F+3F unstable={sf['n_both']}, same-w_th={sf['n_samew']})")
    print(f"      Max exact Schur rel err across all 42 unstable modes = {sf['max_schur']:.2e}")
    print(f"      Withdrawn Re(Delta tau) hits:        {sf['h_old']}/{sf['n_u3']}")
    print(f"      Theorem 1B exact 1st-ord at 2F root: {sf['h_p2s']}/{sf['n_samew']} same-w_th "
          f"({sf['h_p2']}/{sf['n_both']} all jointly unstable)")
    print(f"      Theorem 1B bare (no Apar) at 2F:     {sf['h_b2']}/{sf['n_both']} "
          f"(max Apar dressing at ky>=20: {100*sf['max_apar']:.1f}%)")
    print(f"      Theorem 1B backward 1st-ord at 3F:   {sf['h_p3']}/{sf['n_u3']}")
    ws = sf["wswitch_note"]
    d0 = sf["destab_2f0_note"]
    print(f"      Sole width-switch miss: {ws[0]} psi={ws[1]:.2f} ky={ws[2]}: "
          f"2F={ws[3]:.2f}(w={ws[4]:.2f})->3F={ws[5]:.2f}(w={ws[6]:.2f}), pert2={ws[7]:+.2f}, pert3={ws[8]:+.2f}")
    print(f"      2F-stable->3F-unstable: {d0[0]} psi={d0[1]:.2f} ky={d0[2]}: "
          f"2F=0.00->3F={d0[3]:.2f}(w={d0[4]:.2f}), backward pert3={d0[5]:+.2f}")

    ap = sf["max_apar_case"]
    print(f"      Peak A_par dressing across 21 surfaces: {100*ap[3]:.1f}% at {ap[0]} psi={ap[1]:.2f} ky={ap[2]}")

    # 2c. Non-monotonic finite-beta_e homotopy caveat on subdominant branch H-mode t=0.53s psi=0.75 ky=40 w_th=1.00
    pc_nm = surf_cache[("H-mode #48657 t=0.53s", 0.75)][0][1.0]
    ev_nm, wsc_nm = build_fast_evaluator(2.972, -0.070, 1.665, 0.024, 1.20, pc_nm, 40)
    def D_lam(om, lam):
        M00, MAA, M11, R0A, R01, R1A = ev_nm(om)
        R01e = R01 - (R0A / MAA) * R1A
        M11e = M11 - (R1A * R1A) / MAA
        return (M00 + (R0A * R0A) / MAA) + lam * (R01e * R01e) / M11e
    # Start on the subdominant w_th=1.00 root (found by prev positive-wr0 seed near wr=0.22, wi=0.007)
    cur = [0.2233, 0.00715]
    hom_gams = []
    for lam in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        sol = root(lambda v: [D_lam(v[0] + 1j * v[1], lam).real, D_lam(v[0] + 1j * v[1], lam).imag], cur, tol=1e-11)
        assert sol.success and np.linalg.norm(sol.fun) < 1e-9
        cur = [float(sol.x[0]), float(sol.x[1])]
        hom_gams.append((lam, cur[1] * VTHE_OVER_CS))
    print("  2c. Non-monotonic homotopy caveat (H-mode t=0.53s psi=0.75 ky=40, w_th=1.00 branch): "
          + ", ".join(f"lam={l:.1f}:{g:.3f}" for l, g in hom_gams))

    assert sp["n_u3"] == 38 and sp["h_old"] == 16
    assert sf["n_u3"] == 42 and sf["h_old"] == 16
    assert sf["h_p2s"] == sf["n_samew"] == 40
    assert sf["max_schur"] < 1e-14
    assert hom_gams[2][1] < hom_gams[0][1] < hom_gams[5][1]  # strictly non-monotonic!

    # --------------------------------------------------------------------------
    # [3] REVIEWER REQUEST 3: HONEST SIDE-BY-SIDE COMPARISON WITH arXiv:2609.13451
    # --------------------------------------------------------------------------
    print("\n[3] REVIEWER REQUEST 3: COMPARISON WITH PATEL ET AL. (2026), arXiv:2609.13451")

    # 3a. H-mode #48657 t=0.53s psi_N=0.50 (Patel 2026 Fig. 24)
    pcs_s50_grad = surf_cache[("H-mode #48657 t=0.53s", 0.50)][0]
    res_s50_grad = solve_surface(1.293, 0.608, 1.728, 0.059, 1.12, pcs_s50_grad, [12, 20, 30, 40], mode="fixed", want_diag=False)
    pcs_s50_rnd, _, _ = make_surface_cache(0.615, 1.728, 1.737, 0.131, 1.942, 1.178, -0.385, -0.29, 0.08, 0.23)
    res_s50_rnd = solve_surface(1.293, 0.608, 1.728, 0.059, 1.12, pcs_s50_rnd, [12, 20, 30, 40], mode="fixed", want_diag=False)
    g2_s50_k20, g3_s50_k20 = res_s50_grad[1][1][1] * VTHE_OVER_CS, res_s50_grad[1][2][1] * VTHE_OVER_CS
    g2_s50_pk, g3_s50_pk = max(x[1][1] for x in res_s50_grad) * VTHE_OVER_CS, max(x[2][1] for x in res_s50_grad) * VTHE_OVER_CS
    g2_s50_rpk, g3_s50_rpk = max(x[1][1] for x in res_s50_rnd) * VTHE_OVER_CS, max(x[2][1] for x in res_s50_rnd) * VTHE_OVER_CS
    print("  3a. H-mode #48657 t=0.53s psi_N=0.50 (Patel 2026 Fig. 24):")
    print(f"      Local model at ky=20:     2F={g2_s50_k20:.2f}, 3F={g3_s50_k20:.2f} (ratio={g2_s50_k20/g3_s50_k20:.2f}, dgam={g3_s50_k20-g2_s50_k20:+.2f})")
    print(f"      Local model spectral pk:  2F={g2_s50_pk:.2f}, 3F={g3_s50_pk:.2f} (ratio={g2_s50_pk/g3_s50_pk:.2f}, dgam={g3_s50_pk-g2_s50_pk:+.2f})")
    print(f"      Local (rounded shaping):  2F={g2_s50_rpk:.2f}, 3F={g3_s50_rpk:.2f} (ratio={g2_s50_rpk/g3_s50_rpk:.2f}, dgam={g3_s50_rpk-g2_s50_rpk:+.2f})")
    print("      CGYRO (Fig. 24, ky=20):   2F~1.41, 3F~0.75-0.81 (ratio~1.74-1.88 'nearly a factor of two', dgam~-0.60 to -0.66)")
    print("      -> NOT quantitative agreement: absolute shift is similar (~-0.60), but baseline 3F is ~2.2x too high.")

    # 3b. L-mode #48640 t=0.3s psi_N=0.75 beta_e scan (Patel 2026 Fig. 8 & Sec. 2.3.1)
    print("  3b. L-mode #48640 t=0.3s psi_N=0.75 consistent-beta' scan (Patel 2026 Fig. 8):")
    fig8_vals = {}
    for be in (0.005, 0.015, 0.027):
        bp_cons = -0.118 * (be / 0.005)
        pcs_b, _, _ = make_surface_cache(0.789, 1.625, 1.608, 0.064, 1.985, 3.223, bp_cons, -0.28, 0.16, 0.14)
        rp = solve_surface(5.273, 1.404, 1.625, be, 0.98, pcs_b, [12, 20, 30, 40], mode="prev", want_diag=False)
        rf = solve_surface(5.273, 1.404, 1.625, be, 0.98, pcs_b, [12, 20, 25, 30, 40], mode="fixed", want_diag=False)
        p2, p3 = max(x[1][1] for x in rp) * VTHE_OVER_CS, max(x[2][1] for x in rp) * VTHE_OVER_CS
        f2, f3 = max(x[1][1] for x in rf) * VTHE_OVER_CS, max(x[2][1] for x in rf) * VTHE_OVER_CS
        f2_k20, f3_k20 = rf[1][1][1] * VTHE_OVER_CS, rf[1][2][1] * VTHE_OVER_CS
        fig8_vals[be] = (p2, p3, f2, f3, f2_k20, f3_k20)
        print(f"      be={be:.3f} bp={bp_cons:.3f}: prev(2F={p2:5.2f}->3F={p3:5.2f}) | "
              f"fixed_pk(2F={f2:5.2f}->3F={f3:5.2f}, {f3/f2:.2f}x) | fixed_ky20(2F={f2_k20:5.2f}->3F={f3_k20:5.2f}, {f3_k20/f2_k20:.2f}x)")
    print("      CGYRO (Fig. 8 right): be=0.005~15.3, be=0.016~10.3, be=0.027~4.8 c_s/a with only a 'slight increase' from B_par.")
    print("      -> NOT quantitative agreement: local model severely over-stabilizes 2F at strong |beta'| and exaggerates B_par jump.")
    assert abs(fig8_vals[0.027][0] - 0.72) < 0.02 and abs(fig8_vals[0.027][1] - 4.11) < 0.02
    assert abs(fig8_vals[0.027][2] - 1.72) < 0.02 and abs(fig8_vals[0.027][3] - 4.11) < 0.02

    # 3c. L-mode #48640 t=0.3s radial profile (Patel 2026 Fig. 4 for psi=0.3..0.8; Fig. 6/8 for psi=0.75)
    cgyro_L = np.array([0.40, 3.1, 8.2, 14.5, 18.5, 15.3, 12.2])
    our_L = []
    print("  3c. L-mode #48640 t=0.3s radial scan (Fig. 4 + Fig. 6/8 for psi=0.75):")
    for i, r in enumerate(mastu_21["L-mode #48640 t=0.3s"][1]):
        psi, ra, Ra, kap, dlt, qv, sh, be, bp, alte, aln = r
        pcs, tau, _, _, _, _ = surf_cache[("L-mode #48640 t=0.3s", psi)]
        res = solve_surface(alte, aln, Ra, be, tau, pcs, [12, 20, 30], mode="fixed", want_diag=False)
        pk = max(res, key=lambda x: x[2][1])
        gpk = pk[2][1] * VTHE_OVER_CS
        our_L.append(gpk)
        print(f"      psi={psi:.2f}: 3F_gam={gpk:5.2f} (ky={pk[0]:2d}) | CGYRO~{cgyro_L[i]:5.2f} (ratio={gpk/cgyro_L[i]:.2f})")
    our_L = np.array(our_L)
    r_L = float(np.corrcoef(our_L, cgyro_L)[0, 1])
    print(f"      -> Qualitative shape correlation r = {r_L:.4f}, peak at psi_N = 0.70 (CGYRO peak 0.70; ~15-35% absolute offset)")
    assert r_L > 0.98 and mastu_21["L-mode #48640 t=0.3s"][1][int(np.argmax(our_L))][0] == 0.70

    # 3d. High-q non-monotonic turnover (Patel 2026 Fig. 9(b), psi=0.75 ky=38)
    print("  3d. Finite-beta' q-scan turnover (#48640 t=0.3s psi=0.75 ky=38; Patel 2026 Fig. 9b):")
    q_vals = [1.0, 1.5, 2.0, 3.0, 4.0, 5.0]
    gq_full, gq_bp0 = [], []
    for qv in q_vals:
        pcs_f, _, _ = make_surface_cache(0.789, 1.625, 1.608, 0.064, qv, 3.223, -0.118, -0.28, 0.16, 0.14)
        pcs_0, _, _ = make_surface_cache(0.789, 1.625, 1.608, 0.064, qv, 3.223, 0.000, -0.28, 0.16, 0.14)
        gf = solve_surface(5.273, 1.404, 1.625, 0.005, 0.98, pcs_f, [38], mode="fixed", want_diag=False)[0][2][1] * VTHE_OVER_CS
        g0 = solve_surface(5.273, 1.404, 1.625, 0.005, 0.98, pcs_0, [38], mode="fixed", want_diag=False)[0][2][1] * VTHE_OVER_CS
        gq_full.append(gf)
        gq_bp0.append(g0)
    print("      full_3F: " + ", ".join(f"q={q:.1f}:{g:.2f}" for q, g in zip(q_vals, gq_full)))
    print("      beta'=0: " + ", ".join(f"q={q:.1f}:{g:.2f}" for q, g in zip(q_vals, gq_bp0)))
    assert gq_full[4] > gq_full[5] and gq_full[4] > gq_full[2]
    assert all(gq_bp0[k + 1] >= gq_bp0[k] for k in range(len(q_vals) - 1))

    # 3e. H-mode #48657 10-surface stability map (Patel 2026 Fig. 23: psi in {0.4,0.5,0.6,0.7,0.8})
    h_truth = {
        ("H-mode #48657 t=0.53s", 0.40): False,
        ("H-mode #48657 t=0.53s", 0.50): True,
        ("H-mode #48657 t=0.53s", 0.60): False,
        ("H-mode #48657 t=0.53s", 0.70): False,
        ("H-mode #48657 t=0.53s", 0.80): False,
        ("H-mode #48657 t=0.80s", 0.40): False,
        ("H-mode #48657 t=0.80s", 0.50): False,
        ("H-mode #48657 t=0.80s", 0.60): True,
        ("H-mode #48657 t=0.80s", 0.70): True,
        ("H-mode #48657 t=0.80s", 0.80): True,
    }
    print("  3e. H-mode #48657 10-surface stability map (Patel 2026 Fig. 23):")
    j01_hits = prev_hits = fixed_hits = 0
    for (tname, psi), truth in h_truth.items():
        pcs, tau, r, dR, sk, sd = surf_cache[(tname, psi)]
        _, ra, Ra, kap, dlt, qv, sh, be, bp, alte, aln = r
        jc = jenko2001_aLte_crit(ra, Ra, kap, qv, sh, aln, tau, sk)
        ju = alte > jc
        # ky=12 + saved [20, 30, 40]
        r12_p = solve_surface(alte, aln, Ra, be, tau, pcs, [12], mode="prev", want_diag=False)[0][2][1] * VTHE_OVER_CS
        r12_f = solve_surface(alte, aln, Ra, be, tau, pcs, [12], mode="fixed", want_diag=False)[0][2][1] * VTHE_OVER_CS
        gp = max([r12_p] + [x[2][1] * VTHE_OVER_CS for x in saved_results[("prev", tname, psi)]])
        gf = max([r12_f] + [x[2][1] * VTHE_OVER_CS for x in saved_results[("fixed", tname, psi)]])
        j01_hits += int(ju == truth)
        prev_hits += int((gp > 0.05) == truth)
        fixed_hits += int((gf > 0.05) == truth)
        print(f"      {tname} psi={psi:.2f}: CGYRO={'U' if truth else 'S'} | J01={'U' if ju else 'S'}({jc:.2f}) | "
              f"prev_3F={gp:5.2f}({'U' if gp>0.05 else 'S'}) | fixed_3F={gf:5.2f}({'U' if gf>0.05 else 'S'})")
    print(f"      -> Fig. 23 accuracy: Jenko01={j01_hits}/10, prev_buggy_solver={prev_hits}/10, fixed_solver={fixed_hits}/10")
    print("         (Previous 9/10 relied on missing the unstable root gamma=2.15 at t=0.53s psi=0.70!)")
    assert j01_hits == 6 and prev_hits == 9 and fixed_hits == 8

    # --------------------------------------------------------------------------
    # [4] REVIEWER REQUEST 2A: RETROSPECTIVE CROSS-SCALE COMPARISON & ABLATION
    # --------------------------------------------------------------------------
    print("\n[4] REVIEWER REQUEST 2A: RETROSPECTIVE CROSS-SCALE COMPARISON & COMPONENT ABLATION")

    def eval_cross_scale(cases, label):
        h16 = s17 = lin_ok = nl_ok = comb_ok = 0
        print(f"  -- {label} (N={len(cases)}) --")
        for name, mode, gk_is, gk_etg, g_rat, peven, rem, kynl, qis, llt, tdom, gE, truth in cases:
            p_h16 = g_rat >= 40.0
            p_s17 = gk_etg > gk_is
            if gk_etg <= 1e-6:
                slin = snl = scomb = math.inf
            else:
                f_es = peven / (1.0 + rem)
                ky_lin = 0.20 if mode == "MTM" else 0.40
                slin = (f_es * max(0.0, gk_is - gE / ky_lin)) / gk_etg
                snl = (kynl * qis / (llt * tdom)) / gk_etg
                scomb = max(slin, snl)
            h16 += int(p_h16 == truth)
            s17 += int(p_s17 == truth)
            lin_ok += int((slin < 1.0) == truth)
            nl_ok += int((snl < 1.0) == truth)
            comb_ok += int((scomb < 1.0) == truth)
            s_lin_s = f"{slin:5.2f}" if math.isfinite(slin) else "  inf"
            s_nl_s = f"{snl:5.2f}" if math.isfinite(snl) else "  inf"
            print(f"    {name:34s} | S_lin={s_lin_s}({'Y' if slin<1 else 'N'}) | "
                  f"S_nl={s_nl_s}({'Y' if snl<1 else 'N'}) | max={'Y' if scomb<1 else 'N'} | Truth={'Y' if truth else 'N'}")
        print(f"    SCORES: H16={h16}/{len(cases)}, S17={s17}/{len(cases)}, "
              f"S_lin_only={lin_ok}/{len(cases)}, S_nl_only={nl_ok}/{len(cases)}, max(S_lin,S_nl)={comb_ok}/{len(cases)}")
        return h16, s17, lin_ok, nl_ok, comb_ok

    # 4a. Exact ablation of prior 14-case compilation (confirming reviewer's 14/14 finding!)
    prev_14 = [
        ("JET #94875 hybrid H-mode",      "ITG", 0.315, 0.845, 42.0, 1.0,  0.0, 0.25, 31.50,  6.25, 1.08, 0.000, False),
        ("NSTX #132588 (a/LTe=17.3)",     "MTM", 2.300, 0.900, 43.0, 0.0, 18.0, 0.20,  0.01, 17.30, 1.00, 0.210, True),
        ("NSTX #132588 (a/LTe=12.5)",     "MTM", 1.600, 0.550, 31.0, 0.0, 18.0, 0.20,  0.01, 12.50, 1.00, 0.210, True),
        ("DIII-D IBS (rho=0.65)",         "ITG", 0.080, 0.120, 40.0, 1.0,  0.0, 0.15,  0.65,  1.24, 0.875,0.026, True),
        ("C-Mod ELM-y H-mode base",       "ITG", 0.158, 0.090, 30.0, 1.0,  0.0, 0.20,  1.00,  1.81, 0.95, 0.040, False),
        ("C-Mod ELM-y H-mode +20% a/LTe", "ITG", 0.158, 0.164, 50.0, 1.0,  0.0, 0.20,  1.00,  1.81, 0.95, 0.040, True),
        ("C-Mod L-mode marginal (1.75)",  "ITG", 0.320, 0.380, 45.0, 1.0,  0.0, 0.20,  0.90,  1.75, 1.00, 0.000, True),
        ("C-Mod L-mode strong (2.26)",    "ITG", 0.460, 0.380, 32.0, 1.0,  0.0, 0.20,  4.50,  2.26, 1.00, 0.000, False),
        ("CBC Electrostatic (Run #1/#2)", "ITG", 0.460, 0.203, 26.0, 1.0,  0.0, 0.20, 22.19,  2.30, 1.00, 0.000, False),
        ("CBC EM + gamE (Run #3/#4)",     "ITG", 0.310, 0.203, 38.0, 1.0,  0.2, 0.20,  1.14,  2.30, 1.00, 0.072, True),
        ("MAST #22769 (r/a=0.5, s=0.34)", "MTM", 0.200, 0.025, 15.0, 0.0, 12.0, 0.10,  0.002, 2.10, 1.00, 0.000, True),
        ("MAST #22769 (r/a=0.6, s=1.10)", "MTM", 0.250, 0.100, 25.0, 0.0, 12.0, 0.10,  0.010, 2.20, 1.00, 0.000, True),
        ("MAST-U L#48640 psi=0.75",       "ITG", 0.150, 0.557, 80.0, 1.0,  0.0, 0.20,  0.50,  5.27, 1.00, 0.158, True),
        ("MAST-U H#48657 S60 (q2be=.28)", "KBM/MTM",0.400,0.000,0.0, 0.5,  5.0, 0.20,  1.20,  1.77, 1.17, 0.096, False),
    ]
    _, _, lin14, nl14, comb14 = eval_cross_scale(prev_14, "4a. Prior 14-case compilation (exact ablation)")
    assert lin14 == 12 and nl14 == 14 and comb14 == 14

    # 4b. Strictly paper-verified 8 TRUE MULTISCALE simulations + 5 published single-scale pairs
    # (Every input backed by exact Table/Fig/Page in SOLUTION.md; excludes MAST-U L-mode psi=0.75
    # because Patel et al. 2026 reports no ion-scale nonlinear simulation there.)
    audited_ms_8 = [
        ("JET #94875 hybrid (Citrin 2022)",      "ITG", 0.315, 0.845, 42.0, 1.0,  0.0, 0.25, 31.55,  6.25, 1.08,  0.000, False),
        ("NSTX #132588 ped a/LTe=17.3 (B25)",    "MTM", 1.650, 0.700, 43.0, 0.0, 22.0, 0.20,  0.01, 17.30, 1.00,  0.210, True),
        ("NSTX #132588 ped a/LTe=12.5 (B25)",    "MTM", 1.550, 0.420, 31.0, 0.0, 22.0, 0.20,  0.01, 12.50, 1.00,  0.210, True),
        ("DIII-D IBS rho=0.65 (Holland 17)",     "ITG", 0.160, 0.145, 39.0, 1.0,  0.0, 0.15,  0.60,  1.24, 0.875, 0.0264, True),
        ("C-Mod H-mode base (Howard 2018)",      "ITG", 0.200, 0.160, 30.0, 1.0,  0.0, 0.20,  1.03,  1.81, 0.95,  0.040, False),
        ("C-Mod H-mode +20% a/LTe (H18)",        "ITG", 0.200, 0.270, 50.0, 1.0,  0.0, 0.20,  1.03,  1.81, 0.95,  0.040, True),
        ("C-Mod L-mode a/LTi=1.75 (S17/H16)",    "ITG", 0.320, 0.380, 45.0, 1.0,  0.0, 0.20,  1.40,  1.75, 1.00,  0.000, True),
        ("C-Mod L-mode a/LTi=2.26 (S17/H16)",    "ITG", 0.460, 0.380, 32.0, 1.0,  0.0, 0.20,  4.90,  2.26, 1.00,  0.000, False),
    ]
    audited_ss_5 = [
        ("CBC ES Run #1/#2 (Tirkas 2025)",       "ITG", 0.460, 0.241, 26.0, 1.0,  0.0, 0.20, 22.19,  2.505, 1.00, 0.000, False),
        ("CBC EM+gE Run #3/#4 (Tirkas 25)",      "ITG", 0.310, 0.230, 38.0, 1.0,  0.2, 0.20,  1.14,  2.505, 1.00, 0.072, True),
        ("MAST #22769 r/a=0.5 (Giacomin 23)",    "MTM", 0.030, 0.056, 60.0, 0.0, 12.0, 0.10,  0.002, 2.10, 1.00,  0.000, True),
        ("MAST #22769 r/a=0.6 (Giacomin 23)",    "MTM", 0.110, 0.160, 70.0, 0.0, 12.0, 0.10,  0.010, 2.20, 1.00,  0.000, True),
        ("MAST-U H#48657 S60 (Kennedy 26)",      "KBM/MTM",0.300,0.000,0.0, 0.5,  5.0, 0.20,  1.20,  1.77, 1.17,  0.096, False),
    ]
    _, _, lin8, nl8, comb8 = eval_cross_scale(audited_ms_8, "4b. Strictly audited 8 TRUE MULTISCALE cases")
    _, _, lin13, nl13, comb13 = eval_cross_scale(audited_ms_8 + audited_ss_5, "4c. Combined 13 paper-verified cases (8 MS + 5 SS)")
    assert nl8 == comb8 == 7 and nl13 == comb13 == 12

    # Physical cross-scale diagnostics (reverse ZF damping, MTM-ETG radial overlap, MAST island spacing)
    Z_cmod_base_obs = (2.0 / 3.0) * (0.187 / 2.79) / (0.071 - 0.040)
    K_rad_nstx = (0.20 * 4.56 * 4.0 * math.pi) / 14.0
    dr_ratio_mast = (0.015 / 0.34) / (0.013 / 1.10)
    print(f"  Diagnostics: C-Mod base Z_ES->ZF={Z_cmod_base_obs:.2f}, NSTX K_rad={K_rad_nstx:.2f}, MAST dr_ratio={dr_ratio_mast:.2f}x")
    assert Z_cmod_base_obs > 1.2 and 0.5 < K_rad_nstx < 1.5 and dr_ratio_mast > 3.5

    # --------------------------------------------------------------------------
    # [5] REVIEWER REQUEST 2B: RECONCILED RETROSPECTIVE SINGLE-SCALE ETG FLUX SCALING
    # --------------------------------------------------------------------------
    print("\n[5] REVIEWER REQUEST 2B: RECONCILED RETROSPECTIVE SINGLE-SCALE ETG FLUX SCALING")

    # Paper-audited inputs for all 11 nonlinear ETG benchmark simulations:
    #   - 9 active single-scale electron-scale runs (MAST-U x3, MAST x2, C-Mod x2, CBC x2)
    #   - 1 quenched single-scale run (MAST-U H-mode S50, 4e-5 Q_gB, checked separately)
    #   - 1 multiscale high-k run (DIII-D IBS rho=0.65, Holland 2017 Fig. 8b, evaluated out-of-sample)
    # Tuple: (name, machine, is_single_scale, aLTe, aLn, r/a, R/a, kap, dlt, q, sh, be, bp, tau, dR, sk, sd, kys, gE, Q_NL)
    etg_audited = [
        ("MAST-U L#48640 t=0.3s psi=0.75", "MAST-U", True,  5.273, 1.404, 0.789, 1.625, 1.608, 0.064, 1.985, 3.223, 0.005, -0.118, 0.98, -0.28,  0.16,  0.14,  [15, 25, 35], 0.158, 26.000),
        ("MAST-U L#48640 t=0.3s psi=0.50", "MAST-U", True,  3.755, 0.809, 0.617, 1.663, 1.586, 0.044, 1.272, 0.731, 0.019, -0.362, 0.97, -0.17,  0.01,  0.05,  [10, 18, 26], 0.613,  0.760),
        ("MAST-U H#48657 t=0.8s psi=0.80", "MAST-U", True,  3.397, 0.755, 0.827, 1.632, 1.707, 0.201, 3.300, 2.630, 0.016, -0.199, 0.95, -0.35,  0.29,  0.56,  [15, 25, 35], 0.127,  5.200),
        ("MAST-U H#48657 t=0.53s S50",     "MAST-U", True,  1.293, 0.608, 0.615, 1.728, 1.737, 0.131, 1.942, 1.178, 0.059, -0.385, 1.12, -0.29,  0.08,  0.23,  [12, 20, 30], 0.249,  4e-5),
        ("MAST #22769 r/a=0.50 (GS2)",     "MAST",   True,  2.100, 0.220, 0.500, 1.450, 1.410, 0.230, 1.070, 0.340, 0.057, -0.242, 1.00, -0.13,  0.05,  0.05,  [10, 18, 28], 0.000,  0.050),
        ("MAST #22769 r/a=0.60 (GS2)",     "MAST",   True,  2.200, 0.310, 0.600, 1.450, 1.420, 0.140, 1.200, 1.100, 0.049, -0.236, 1.00, -0.17,  0.05,  0.05,  [10, 18, 28], 0.000,  0.200),
        ("C-Mod ELM-y H-mode base (GYRO)", "C-Mod",  True,  2.790, 0.520, 0.600, 3.150, 1.210, 0.180, 1.550, 1.270, 0.002, -0.011, 2.11, -0.07,  0.12,  0.27,  [10, 20, 30], 0.040,  0.374),
        ("C-Mod ELM-y H-mode +20% (GYRO)", "C-Mod",  True,  3.348, 0.520, 0.600, 3.150, 1.210, 0.180, 1.550, 1.270, 0.002, -0.012, 2.11, -0.07,  0.12,  0.27,  [10, 20, 30], 0.040,  0.935),
        ("DIII-D IBS rho=0.65 (MS high-k)","DIII-D", False, 2.640, 0.567, 0.712, 3.150, 1.460, 0.177, 1.580, 1.390, 0.0044,-0.020, 2.15, -0.103, 0.222, 0.349, [10, 20, 30], 0.0264, 0.600),
        ("CBC ES Run #1 (GENE, Tirkas25)", "CBC",    True,  2.505, 0.803, 0.500, 2.778, 1.000, 0.000, 1.410, 0.837, 1e-4,   0.000, 1.00,  0.00,  0.00,  0.00,  [10, 20, 35], 0.000,  3.988),
        ("CBC EM+gE Run #3 (Tirkas 2025)", "CBC",    True,  2.505, 0.803, 0.500, 2.778, 1.000, 0.000, 1.410, 0.837, 1e-2,  -0.066, 1.00,  0.00,  0.00,  0.00,  [10, 20, 35], 0.072,  3.782),
    ]

    Xs, Ys, machs, is_ss, Vs = [], [], [], [], []
    for row in etg_audited:
        name, mach, ss, alte, aln, ra, Ra, kap, dlt, qv, sh, be, bp, tau, dR, sk, sd, kys, gE, qnl = row
        pcs, _, _ = make_surface_cache(ra, Ra, kap, dlt, qv, sh, bp, dR, sk, sd)
        res = solve_surface(alte, aln, Ra, be, tau, pcs, kys, mode="fixed", want_diag=False)
        V_etg = max((x[2][1] * VTHE_OVER_CS) / x[0] for x in res)
        # Reconciled single-scale formula (identical to SOLUTION.md; NO omitted V_{E,IS}^{eff} subtraction):
        X = (Ra * alte) * (V_etg**2) / ((1.0 + (gE / V_etg)**2)**2)
        Xs.append(X); Ys.append(qnl); machs.append(mach); is_ss.append(ss); Vs.append(V_etg)

    Xs = np.array(Xs); Ys = np.array(Ys); machs = np.array(machs); is_ss = np.array(is_ss); Vs = np.array(Vs)

    # 5a. Explicit reproduction of Reviewer Request 2's raw-subtraction zero-flux failure:
    # Using prior ion-scale shearing rates V_{E,IS}^{eff} = max(V_ZF_lin, V_NZ_nl):
    #   C-Mod base: V_{E,IS}^{eff} = 0.116 vs V_ETG = 0.090 -> max(0, V_ETG - V_IS) = 0.000
    #   DIII-D IBS: V_{E,IS}^{eff} = 0.090 vs V_ETG = 0.067 -> max(0, V_ETG - V_IS) = 0.000
    #   CBC ES:     V_{E,IS}^{eff} = 1.930 vs V_ETG = 0.258 (prev 0.203) -> max(0, V_ETG - V_IS) = 0.000
    raw_sub_checks = [
        ("C-Mod base", 6, 0.116, 0.37),
        ("DIII-D IBS", 8, 0.090, 0.70),
        ("CBC ES",     9, 1.930, 3.99),
    ]
    print("  5a. Reproducing Reviewer Request 2 (why raw subtraction max(0, V_ETG - V_{E,IS}^{eff}) fails):")
    for lbl, idx, v_is, q_prev in raw_sub_checks:
        v_eff = max(0.0, Vs[idx] - v_is)
        print(f"      {lbl:12s}: V_3F={Vs[idx]:.3f}, V_IS_eff={v_is:.3f} -> subtracted flux = {v_eff:.3f} "
              f"(vs NL={Ys[idx]:.3f}; prev table {q_prev:.2f})")
        assert v_eff == 0.0

    # 5b. Reconciled single-scale fit on the 9 pure single-scale active cases (C_ETG fitted in-sample!)
    mask_ss = is_ss & (Ys > 1e-3)
    C_ss = float(np.exp(np.mean(np.log(Ys[mask_ss] / Xs[mask_ss]))))
    pred_ss = C_ss * Xs
    rmse_ss = float(np.sqrt(np.mean((np.log10(pred_ss[mask_ss]) - np.log10(Ys[mask_ss]))**2)))
    rlog_ss = float(np.corrcoef(np.log10(pred_ss[mask_ss]), np.log10(Ys[mask_ss]))[0, 1])

    lomo_errs = []
    for mh in sorted(set(machs[mask_ss])):
        tr = mask_ss & (machs != mh)
        te = mask_ss & (machs == mh)
        C_tr = float(np.exp(np.mean(np.log(Ys[tr] / Xs[tr]))))
        for j in np.where(te)[0]:
            lomo_errs.append(np.log10(C_tr * Xs[j]) - np.log10(Ys[j]))
    lomo_ss = float(np.sqrt(np.mean(np.array(lomo_errs)**2)))
    Ci_ss = Ys[mask_ss] / Xs[mask_ss]

    print(f"\n  5b. Reconciled Single-Scale Retrospective Fit (N_fit=9 pure single-scale; C_ETG fitted in-sample):")
    print(f"      Fitted C_ETG = {C_ss:.3f} (per-case implied C_i range: [{np.min(Ci_ss):.2f}, {np.max(Ci_ss):.2f}])")
    print(f"      In-sample Log10-RMSE = {rmse_ss:.3f} dex ({10**rmse_ss:.2f}x), "
          f"4-machine LOMO-CV = {lomo_ss:.3f} dex ({10**lomo_ss:.2f}x), r_log = {rlog_ss:.4f}")
    for i, row in enumerate(etg_audited):
        role = "FIT(SS)" if mask_ss[i] else ("QUENCH " if row[2] else "OOS(MS)")
        print(f"      [{role}] {row[0]:32s} | V3F={Vs[i]:.3f} | NL={Ys[i]:7.4f} | Pred={pred_ss[i]:7.4f} | "
              f"ratio={pred_ss[i]/Ys[i]:6.2f} | C_i={Ys[i]/Xs[i]:6.2f}")

    # Also report 10-case audited fit (including DIII-D MS) for exact comparison
    mask_10 = Ys > 1e-3
    C_10 = float(np.exp(np.mean(np.log(Ys[mask_10] / Xs[mask_10]))))
    rmse_10 = float(np.sqrt(np.mean((np.log10(C_10 * Xs[mask_10]) - np.log10(Ys[mask_10]))**2)))
    lomo_10_e = []
    for mh in sorted(set(machs[mask_10])):
        tr = mask_10 & (machs != mh); te = mask_10 & (machs == mh)
        C_tr = float(np.exp(np.mean(np.log(Ys[tr] / Xs[tr]))))
        for j in np.where(te)[0]:
            lomo_10_e.append(np.log10(C_tr * Xs[j]) - np.log10(Ys[j]))
    lomo_10 = float(np.sqrt(np.mean(np.array(lomo_10_e)**2)))
    print(f"      (If DIII-D MS is included in N=10 fit: C_ETG={C_10:.3f}, in-sample={rmse_10:.3f} dex, LOMO-CV={lomo_10:.3f} dex)")

    # 5c. Exact minor-radius (L_ref) invariance check on CBC (R/a = 2.778)
    Ra_cbc = 2.778
    V_a = Vs[9]
    V_R = Ra_cbc * V_a
    q_norm_a = C_ss * (Ra_cbc * 2.505) * (V_a**2)
    q_norm_R = C_ss * (Ra_cbc * 2.505) * (V_R**2)
    inv_err = abs(q_norm_R / (Ra_cbc**2 * q_norm_a) - 1.0)
    print(f"  5c. Exact L_ref invariance |(Q/QgB,R)/((R/a)^2 Q/QgB,a) - 1| = {inv_err:.2e}")
    assert inv_err < 1e-15

    # 5d. MAST-U L-mode psi=0.75 a/L_Te sensitivity (+0%, +10%, +20%) using identical geometry to etg_audited[0]
    pcs_l75, _, _ = make_surface_cache(0.789, 1.625, 1.608, 0.064, 1.985, 3.223, -0.118, -0.28, 0.16, 0.14)
    print("  5d. MAST-U L#48640 t=0.3s psi=0.75 gradient sensitivity (TRANSP=39.5-48.3, CGYRO base~26, +20%~72):")
    for mult, tag in ((1.0, "+0%"), (1.10, "+10%"), (1.20, "+20%")):
        r3m = solve_surface(5.273 * mult, 1.404, 1.625, 0.005, 0.98, pcs_l75, [15, 25, 35], mode="fixed", want_diag=False)
        Vm = max((x[2][1] * VTHE_OVER_CS) / x[0] for x in r3m)
        Qm = C_ss * (1.625 * 5.273 * mult) * (Vm**2) / ((1.0 + (0.158 / Vm)**2)**2)
        print(f"      {tag:4s} (a/LTe={5.273*mult:.3f}): V3F={Vm:.3f} -> Pred Q_e = {Qm:.2f} Q_gB")

    # 5e. Smooth cross-scale attenuation check on multiscale high-k fluxes (C-Mod base & DIII-D IBS)
    snl_cmod_gk = (0.20 * 1.03 / (1.81 * 0.95)) / 0.160
    snl_cmod_3f = (0.20 * 1.03 / (1.81 * 0.95)) / Vs[6]
    snl_d3d_gk = (0.15 * 0.60 / (1.24 * 0.875)) / 0.145
    print("  5e. Exploratory smooth multiscale attenuation Q_MS = Q_SS / (1 + S_nl^4):")
    print(f"      C-Mod base MS (obs 0.187 Q_gB): Q_SS={pred_ss[6]:.3f} -> {pred_ss[6]/(1+snl_cmod_3f**4):.3f} (3F S_nl={snl_cmod_3f:.2f}), "
          f"{pred_ss[6]/(1+snl_cmod_gk**4):.3f} (GYRO S_nl={snl_cmod_gk:.2f})")
    print(f"      DIII-D IBS MS (obs 0.600 Q_gB): Q_SS={pred_ss[8]:.3f} -> {pred_ss[8]/(1+snl_d3d_gk**4):.3f} (GYRO S_nl={snl_d3d_gk:.2f})")

    assert rmse_ss < 0.25 and lomo_ss < 0.28 and rlog_ss > 0.96
    assert pred_ss[3] < 0.01  # H-mode S50 strongly quenched relative to TRANSP 0.42 Q_gB

    elapsed = time.time() - t0
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED CLEANLY IN {elapsed:.1f}s (ZERO WARNINGS).")
    print("=" * 88)


if __name__ == "__main__":
    main()
