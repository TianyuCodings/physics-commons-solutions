#!/usr/bin/env python3
"""
Self-contained numerical verification script for Physics Commons PC-000546 (PC-546):
  "When do like-charged surfaces and colloids attract in water?"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network calls.
No external file dependencies (100% self-contained). Expected runtime: ~60-110 s.
"""

import math
import time
import numpy as np
from scipy.integrate import quad, solve_bvp
from scipy.linalg import solve, solve_banded
from scipy.optimize import brentq, minimize_scalar
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import erfcx, j0, jn_zeros, kv, lpmv, zeta

# ==============================================================================
# Global Physical Constants (SI exact CODATA 2018 values)
# ==============================================================================
E_SI = 1.602176634e-19       # C
EPS0_SI = 8.8541878128e-12   # F/m
KB_SI = 1.380649e-23         # J/K
NA_SI = 6.02214076e23        # mol^-1
NA_A3 = NA_SI * 1e-27        # (mol/L)^-1 A^-3 = 6.02214076e-4

def thermal_units(T_K):
    kBT = KB_SI * T_K
    lB_vac_A = E_SI**2 / (4.0 * np.pi * EPS0_SI * kBT) * 1e10
    eps0_A = 1.0 / (4.0 * np.pi * lB_vac_A)  # kBT * eps0_SI / e^2 in A^-1
    to_MPa = kBT * 1e24                       # (kBT / A^3) -> MPa
    mV_per_kBT = (kBT / E_SI) * 1e3           # mV
    return kBT, lB_vac_A, eps0_A, to_MPa, mV_per_kBT


# ==============================================================================
# PILLAR 1: Theorem 1 (Generalized 3D Nonlinear-Saturation & Regulated Dielectric
# Substrate Bregman No-Go Identity) + Corollary 1a (Transverse-Curl Breakdown)
# ==============================================================================
def _solve_cubic_F(g2, K, gam):
    if gam == 0.0:
        return np.full_like(g2, 1.0 / K, dtype=float), np.zeros_like(g2, dtype=float)
    c = (gam / K**3) * g2
    u = np.where(c < 1.0, 1.0 / (1.0 + c), (1.0 / np.maximum(c, 1e-30))**(1.0 / 3.0))
    for _ in range(10):
        u = u - (c * u**3 + u - 1.0) / (3.0 * c * u**2 + 1.0)
    F = u / K
    dF_dg2 = -gam * F**3 / (K + 3.0 * gam * g2 * F**2)
    return F, dF_dg2

def solve_2d_thm1_fem(h, scale=1, eps_inf=1.5, eps_sub=0.8, K=0.4, gam=0.5, kl=0.6, k02=2.0,
                      sig_c=-0.8, sigp_c=-0.5, sig_sub=-0.4, sigp_sub=-0.3, reg_sub=True,
                      Ly_sub=3.0, y1=1.0, y2=2.0, Ly_el=6.0, Wc=1.0, Lz=12.0, buf=0.3):
    """
    Q1 bilinear FEM solver for the two-scalar globally concave Legendre functional
    of Theorem 1 with convex saturation W(|P|)=(K/2)|P|^2+(gam/4)|P|^4, kl>0, and a
    charged, polarized, charge- & polarization-regulating dielectric substrate (y<=0).
    Uses a rigid mesh buffer of width `buf` around the colloid to eliminate corner
    Pulay mesh-stretching artifacts in F_thermo = -2 dOmega/dh.
    """
    ny_sub = 6 * scale; ny_1 = 8 * scale; ny_c = 6 * scale; ny_2 = 12 * scale
    nz_1a = 4 * scale; nz_1b = 6 * scale; nz_c = 8 * scale; nz_2a = 6 * scale; nz_2b = 20 * scale

    y = np.concatenate([
        np.linspace(-Ly_sub, 0.0, ny_sub + 1)[:-1],
        np.linspace(0.0, y1, ny_1 + 1)[:-1],
        np.linspace(y1, y2, ny_c + 1)[:-1],
        np.linspace(y2, Ly_el, ny_2 + 1),
    ])
    Ny = len(y)
    iy0 = ny_sub; iy_c0 = ny_sub + ny_1; iy_c1 = iy_c0 + ny_c

    z = np.concatenate([
        np.linspace(0.0, 0.5 * h - buf, nz_1a + 1)[:-1],
        np.linspace(0.5 * h - buf, 0.5 * h, nz_1b + 1)[:-1],
        np.linspace(0.5 * h, 0.5 * h + Wc, nz_c + 1)[:-1],
        np.linspace(0.5 * h + Wc, 0.5 * h + Wc + buf, nz_2a + 1)[:-1],
        np.linspace(0.5 * h + Wc + buf, Lz, nz_2b + 1),
    ])
    Nz = len(z)
    iz_c0 = nz_1a + nz_1b; iz_c1 = iz_c0 + nz_c

    elem_type = np.ones((Ny - 1, Nz - 1), dtype=int)
    elem_type[:iy0, :] = 0
    elem_type[iy_c0:iy_c1, iz_c0:iz_c1] = -1

    has_phi = np.zeros((Ny, Nz), dtype=bool)
    has_chi = np.zeros((Ny, Nz), dtype=bool)
    for iy in range(Ny - 1):
        for iz in range(Nz - 1):
            t = elem_type[iy, iz]
            if t >= 0:
                has_phi[iy:iy+2, iz:iz+2] = True
            if t == 1:
                has_chi[iy:iy+2, iz:iz+2] = True
    has_phi[Ny - 1, :] = False
    has_chi[Ny - 1, :] = False

    phi_id = np.full((Ny, Nz), -1, dtype=int)
    chi_id = np.full((Ny, Nz), -1, dtype=int)
    idx = 0
    for iy in range(Ny):
        for iz in range(Nz):
            if has_phi[iy, iz]:
                phi_id[iy, iz] = idx; idx += 1
    for iy in range(Ny):
        for iz in range(Nz):
            if has_chi[iy, iz]:
                chi_id[iy, iz] = idx; idx += 1
    n_tot = idx

    gp = np.array([-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)])
    N_gp = np.zeros((4, 4)); dN_dxi = np.zeros((4, 4)); dN_det = np.zeros((4, 4))
    g_idx = 0
    for xi in gp:
        for et in gp:
            N_gp[g_idx]   = 0.25 * np.array([(1-xi)*(1-et), (1+xi)*(1-et), (1-xi)*(1+et), (1+xi)*(1+et)])
            dN_dxi[g_idx] = 0.25 * np.array([-(1-et), +(1-et), -(1+et), +(1+et)])
            dN_det[g_idx] = 0.25 * np.array([-(1-xi), -(1+xi), +(1-xi), +(1+xi)])
            g_idx += 1

    sub_e, el_e = [], []
    for iy in range(Ny - 1):
        for iz in range(Nz - 1):
            t = elem_type[iy, iz]
            if t < 0:
                continue
            p_nodes = [phi_id[iy, iz], phi_id[iy+1, iz], phi_id[iy, iz+1], phi_id[iy+1, iz+1]]
            dy_e = y[iy+1] - y[iy]; dz_e = z[iz+1] - z[iz]
            if t == 0:
                sub_e.append((p_nodes, dy_e, dz_e))
            else:
                c_nodes = [chi_id[iy, iz], chi_id[iy+1, iz], chi_id[iy, iz+1], chi_id[iy+1, iz+1]]
                el_e.append((p_nodes, c_nodes, dy_e, dz_e))

    rows, cols, vals = [], [], []
    def add_lap(elist, eps_val, is_el):
        for item in elist:
            p_nodes = item[0]
            dy_e, dz_e = (item[2], item[3]) if is_el else (item[1], item[2])
            jac = 0.25 * dy_e * dz_e
            for g in range(4):
                gy = dN_dxi[g] * (2.0 / dy_e)
                gz = dN_det[g] * (2.0 / dz_e)
                Ke = jac * eps_val * (np.outer(gy, gy) + np.outer(gz, gz))
                for a in range(4):
                    ia = p_nodes[a]
                    if ia < 0: continue
                    for b in range(4):
                        ib = p_nodes[b]
                        if ib < 0: continue
                        rows.append(ia); cols.append(ib); vals.append(Ke[a, b])
    add_lap(sub_e, eps_sub, False)
    add_lap(el_e, eps_inf, True)
    K_phi = csr_matrix((vals, (rows, cols)), shape=(n_tot, n_tot))

    n_el = len(el_e)
    el_p = np.array([e[0] for e in el_e], dtype=int)
    el_c = np.array([e[1] for e in el_e], dtype=int)
    el_dy = np.array([e[2] for e in el_e])
    el_dz = np.array([e[3] for e in el_e])
    el_jac = 0.25 * el_dy * el_dz

    lin_vec = np.zeros(n_tot)
    for iy in [iy_c0, iy_c1]:
        for iz in range(iz_c0, iz_c1):
            le = z[iz+1] - z[iz]
            for jz in [iz, iz+1]:
                lin_vec[phi_id[iy, jz]] += 0.5 * le * (sig_c + sigp_c)
                lin_vec[chi_id[iy, jz]] += 0.5 * le * sigp_c
    for iz in [iz_c0, iz_c1]:
        for iy in range(iy_c0, iy_c1):
            le = y[iy+1] - y[iy]
            for jy in [iy, iy+1]:
                lin_vec[phi_id[jy, iz]] += 0.5 * le * (sig_c + sigp_c)
                lin_vec[chi_id[jy, iz]] += 0.5 * le * sigp_c

    M_g = np.array([[2.0, 0.3], [0.3, 1.5]])
    M_ginv = np.linalg.inv(M_g) if reg_sub else np.zeros((2, 2))
    s0_sub = np.array([sig_sub, -sigp_sub])
    sub_edge_p = np.array([[phi_id[iy0, iz], phi_id[iy0, iz+1]] for iz in range(Nz - 1)], dtype=int)
    sub_edge_c = np.array([[chi_id[iy0, iz], chi_id[iy0, iz+1]] for iz in range(Nz - 1)], dtype=int)
    sub_edge_dz = np.diff(z)
    N1_gp = np.array([[0.5*(1-gp[0]), 0.5*(1+gp[0])], [0.5*(1-gp[1]), 0.5*(1+gp[1])]])

    ia_p = np.broadcast_to(el_p[:, :, None], (n_el, 4, 4))
    ib_p = np.broadcast_to(el_p[:, None, :], (n_el, 4, 4))
    ia_c = np.broadcast_to(el_c[:, :, None], (n_el, 4, 4))
    ib_c = np.broadcast_to(el_c[:, None, :], (n_el, 4, 4))
    m_pp = (ia_p >= 0) & (ib_p >= 0)
    m_pc = (ia_p >= 0) & (ib_c >= 0)
    m_cc = (ia_c >= 0) & (ib_c >= 0)
    mp = el_p >= 0; mc = el_c >= 0

    def eval_sys(u):
        u_pad = np.append(u, 0.0)
        Om = -0.5 * (u @ (K_phi @ u)) + np.dot(lin_vec, u)
        grad = -(K_phi @ u) + lin_vec

        ph_e = u_pad[el_p]; ch_e = u_pad[el_c]
        ph_g = ph_e @ N_gp.T; ch_g = ch_e @ N_gp.T
        cp_g = ph_g + ch_g
        gy_g = (ch_e @ dN_dxi.T) * (2.0 / el_dy[:, None])
        gz_g = (ch_e @ dN_det.T) * (2.0 / el_dz[:, None])
        g2_g = gy_g**2 + gz_g**2
        F_g, dF_g = _solve_cubic_F(g2_g, K, gam)
        Wstar_g = F_g * g2_g - 0.5 * K * (F_g**2) * g2_g - 0.25 * gam * (F_g**4) * (g2_g**2)

        w_g = el_jac[:, None]
        Om -= np.sum(w_g * (k02 * (np.cosh(ph_g) - 1.0) + (0.5 / kl) * cp_g**2 + Wstar_g))

        r_ph = w_g * (k02 * np.sinh(ph_g) + cp_g / kl)
        r_ch = w_g * (cp_g / kl)
        g_ph_e = -(r_ph @ N_gp)
        g_ch_e = (-(r_ch @ N_gp)
                  - ((w_g * F_g * gy_g) @ dN_dxi) * (2.0 / el_dy[:, None])
                  - ((w_g * F_g * gz_g) @ dN_det) * (2.0 / el_dz[:, None]))
        np.add.at(grad, el_p[mp], g_ph_e[mp])
        np.add.at(grad, el_c[mc], g_ch_e[mc])

        c_pp = w_g * (k02 * np.cosh(ph_g) + 1.0 / kl)
        c_cc = w_g * (1.0 / kl)
        H_pp = -np.einsum('eg,ga,gb->eab', c_pp, N_gp, N_gp)
        H_pc = -np.einsum('eg,ga,gb->eab', c_cc, N_gp, N_gp)
        Hyy = w_g * (F_g + 2.0 * dF_g * gy_g**2) * (2.0 / el_dy[:, None])**2
        Hzz = w_g * (F_g + 2.0 * dF_g * gz_g**2) * (2.0 / el_dz[:, None])**2
        Hyz = w_g * (2.0 * dF_g * gy_g * gz_g) * (4.0 / (el_dy * el_dz)[:, None])
        H_cc = (H_pc
                - np.einsum('eg,ga,gb->eab', Hyy, dN_dxi, dN_dxi)
                - np.einsum('eg,ga,gb->eab', Hzz, dN_det, dN_det)
                - np.einsum('eg,ga,gb->eab', Hyz, dN_dxi, dN_det)
                - np.einsum('eg,ga,gb->eab', Hyz, dN_det, dN_dxi))

        r_all = [ia_p[m_pp], ia_p[m_pc], ib_c[m_pc], ia_c[m_cc]]
        c_all = [ib_p[m_pp], ib_c[m_pc], ia_p[m_pc], ib_c[m_cc]]
        v_all = [H_pp[m_pp], H_pc[m_pc], H_pc[m_pc], H_cc[m_cc]]

        ph_s = u[sub_edge_p] @ N1_gp.T
        ch_s = u[sub_edge_c] @ N1_gp.T
        v0 = ph_s; v1 = -(ph_s + ch_s)
        ws = 0.5 * sub_edge_dz[:, None]
        Om += np.sum(ws * (s0_sub[0]*v0 + s0_sub[1]*v1
                           - 0.5*(M_ginv[0,0]*v0**2 + 2*M_ginv[0,1]*v0*v1 + M_ginv[1,1]*v1**2)))
        d0 = ws * (s0_sub[0] - M_ginv[0,0]*v0 - M_ginv[0,1]*v1)
        d1 = ws * (s0_sub[1] - M_ginv[0,1]*v0 - M_ginv[1,1]*v1)
        np.add.at(grad, sub_edge_p, (d0 - d1) @ N1_gp)
        np.add.at(grad, sub_edge_c, (-d1) @ N1_gp)
        if reg_sub:
            hpp = -ws * (M_ginv[0,0] - 2*M_ginv[0,1] + M_ginv[1,1])
            hpc = -ws * (-M_ginv[0,1] + M_ginv[1,1])
            hcc = -ws * M_ginv[1,1]
            Spp = np.einsum('eg,ga,gb->eab', hpp, N1_gp, N1_gp)
            Spc = np.einsum('eg,ga,gb->eab', hpc, N1_gp, N1_gp)
            Scc = np.einsum('eg,ga,gb->eab', hcc, N1_gp, N1_gp)
            sp_a = np.broadcast_to(sub_edge_p[:, :, None], (Nz-1, 2, 2))
            sp_b = np.broadcast_to(sub_edge_p[:, None, :], (Nz-1, 2, 2))
            sc_a = np.broadcast_to(sub_edge_c[:, :, None], (Nz-1, 2, 2))
            sc_b = np.broadcast_to(sub_edge_c[:, None, :], (Nz-1, 2, 2))
            r_all.extend([sp_a.ravel(), sp_a.ravel(), sc_b.ravel(), sc_a.ravel()])
            c_all.extend([sp_b.ravel(), sc_b.ravel(), sp_a.ravel(), sc_b.ravel()])
            v_all.extend([Spp.ravel(), Spc.ravel(), Spc.ravel(), Scc.ravel()])

        H = -K_phi + csr_matrix((np.concatenate(v_all), (np.concatenate(r_all), np.concatenate(c_all))),
                                shape=(n_tot, n_tot))
        return Om, grad, H

    u = np.zeros(n_tot)
    for _ in range(30):
        Om, g, H = eval_sys(u)
        if np.max(np.abs(g)) < 1e-13:
            break
        du = spsolve(H, -g)
        step = 1.0
        while step > 1e-4:
            Om_n, _, _ = eval_sys(u + step * du)
            if Om_n >= Om - 1e-14:
                u = u + step * du
                break
            step *= 0.5
        else:
            u = u + step * du
    Om, g, _ = eval_sys(u)
    res = float(np.max(np.abs(g)))
    u_pad = np.append(u, 0.0)

    phi_m = np.array([u_pad[phi_id[iy, 0]] if phi_id[iy, 0] >= 0 else 0.0 for iy in range(Ny)])
    phi_0 = np.array([u_pad[phi_id[iy, Nz-1]] if phi_id[iy, Nz-1] >= 0 else 0.0 for iy in range(Ny)])
    chi_m = np.array([u_pad[chi_id[iy, 0]] if chi_id[iy, 0] >= 0 else 0.0 for iy in range(Ny)])
    chi_0 = np.array([u_pad[chi_id[iy, Nz-1]] if chi_id[iy, Nz-1] >= 0 else 0.0 for iy in range(Ny)])

    F_ion = F_E_el = F_W = F_kl = F_sub = 0.0
    W_fn = lambda p: 0.5 * K * p**2 + 0.25 * gam * p**4
    Wg_fn = lambda p: (K + gam * p**2) * p
    for iy in range(Ny - 1):
        dy_e = y[iy+1] - y[iy]
        if iy < iy0:
            dphi_m = (phi_m[iy+1] - phi_m[iy]) / dy_e
            F_sub += 0.5 * eps_sub * (dphi_m**2) * dy_e
        else:
            dphi_diff = ((phi_m[iy+1] - phi_0[iy+1]) - (phi_m[iy] - phi_0[iy])) / dy_e
            F_E_el += 0.5 * eps_inf * (dphi_diff**2) * dy_e
            gym = (chi_m[iy+1] - chi_m[iy]) / dy_e
            gy0 = (chi_0[iy+1] - chi_0[iy]) / dy_e
            Pm = _solve_cubic_F(np.array([gym**2]), K, gam)[0][0] * gym
            P0 = _solve_cubic_F(np.array([gy0**2]), K, gam)[0][0] * gy0
            F_W += dy_e * ((Pm - P0) * Wg_fn(Pm) - (W_fn(Pm) - W_fn(P0)))
            for g_i in range(2):
                w1 = 0.5 * dy_e
                pm_g = N1_gp[g_i, 0]*phi_m[iy] + N1_gp[g_i, 1]*phi_m[iy+1]
                p0_g = N1_gp[g_i, 0]*phi_0[iy] + N1_gp[g_i, 1]*phi_0[iy+1]
                cm_g = N1_gp[g_i, 0]*chi_m[iy] + N1_gp[g_i, 1]*chi_m[iy+1]
                c0_g = N1_gp[g_i, 0]*chi_0[iy] + N1_gp[g_i, 1]*chi_0[iy+1]
                F_ion += w1 * k02 * (np.cosh(pm_g) - np.cosh(p0_g) - np.sinh(p0_g)*(pm_g - p0_g))
                F_kl  += w1 * (0.5 / kl) * ((cm_g + pm_g) - (c0_g + p0_g))**2
    dv = np.array([phi_m[iy0] - phi_0[iy0], -((chi_m[iy0] + phi_m[iy0]) - (chi_0[iy0] + phi_0[iy0]))])
    F_line = float(0.5 * (dv @ (M_ginv @ dv)))
    F_Br = float(F_ion + F_E_el + F_W + F_kl + F_sub + F_line)
    return dict(Om=Om, F_Br=F_Br, parts=(F_ion, F_E_el, F_W, F_kl, F_sub, F_line), res=res)

def run_pillar1():
    print("=" * 78)
    print("PILLAR 1: Theorem 1 (6-Term Bregman No-Go) & Corollary 1a (Transverse Curl)")
    print("=" * 78)
    h0 = 1.2; dh = 1e-4
    rels = []
    for s in [1, 2, 3]:
        r0 = solve_2d_thm1_fem(h0, scale=s)
        rp = solve_2d_thm1_fem(h0 + dh, scale=s)
        rm = solve_2d_thm1_fem(h0 - dh, scale=s)
        F_th = -2.0 * (rp['Om'] - rm['Om']) / (2.0 * dh)
        F_Br = r0['F_Br']
        rel = abs(F_th - F_Br) / abs(F_Br)
        rels.append(rel)
        p = r0['parts']
        assert r0['res'] < 1e-13, f"Newton residual too large: {r0['res']}"
        assert all(term > 0.0 for term in p), f"Non-positive Bregman term: {p}"
        assert F_th > 0.0 and F_Br > 0.0
        print(f"  2D Q1-FEM scale={s}x: F_thermo={F_th:+.8f}, F_Bregman={F_Br:+.8f}, rel={rel:.2e}, res={r0['res']:.1e}")
        print(f"    6 Bregman terms [ion, E_el, W_sat, kl, E_sub, line_reg] = [{', '.join(f'{x:.5f}' for x in p)}]")
    assert rels[2] < rels[1] < rels[0] and rels[2] < 1.0e-3

    for label, kw in [
        ("cationic sig_c=+0.8 (reg, gam=0.5)", dict(sig_c=+0.8, reg_sub=True, gam=0.5)),
        ("anionic  sig_c=-0.8 (no reg, gam=0)", dict(sig_c=-0.8, reg_sub=False, gam=0.0)),
    ]:
        r0 = solve_2d_thm1_fem(h0, scale=2, **kw)
        rp = solve_2d_thm1_fem(h0 + dh, scale=2, **kw)
        rm = solve_2d_thm1_fem(h0 - dh, scale=2, **kw)
        F_th = -2.0 * (rp['Om'] - rm['Om']) / (2.0 * dh)
        rel = abs(F_th - r0['F_Br']) / abs(r0['F_Br'])
        print(f"  Control [{label:35s}]: F_th={F_th:+.6f}, F_Br={r0['F_Br']:+.6f}, rel={rel:.2e}")
        assert F_th > 0.0 and r0['F_Br'] > 0.0 and rel < 1.0e-2

    # Corollary 1a: Exact Transverse-Curl Stiffness Breakdown (Becker et al. PRL 2025 Eq. 2)
    K_w = 1.0 / 76.0
    kappa_t_A2 = 0.013  # Becker et al. PRL 2025 Fig. 1 caption
    lam_t_A = np.sqrt(kappa_t_A2 / K_w)
    P_par0_SI = 0.10 * E_SI * 1e18  # 0.10 e/nm^2 in C/m^2
    Pi_contact_MPa = -(K_w / (2.0 * EPS0_SI)) * (P_par0_SI**2) * 1e-6

    def omega_perp_MPa_A(h_A):
        return (K_w * lam_t_A / EPS0_SI) * (P_par0_SI**2) * np.tanh(h_A / (2.0 * lam_t_A)) * 1e-6
    dh_t = 1e-5
    Pi_fd_3A = -(omega_perp_MPa_A(3.0 + dh_t) - omega_perp_MPa_A(3.0 - dh_t)) / (2.0 * dh_t)
    Pi_ex_3A = Pi_contact_MPa / (np.cosh(3.0 / (2.0 * lam_t_A))**2)
    Pi_ex_10A = Pi_contact_MPa / (np.cosh(10.0 / (2.0 * lam_t_A))**2)
    assert abs(Pi_fd_3A - Pi_ex_3A) / abs(Pi_ex_3A) < 1e-9
    assert Pi_contact_MPa < 0.0 and abs(Pi_contact_MPa / Pi_ex_10A) > 5800.0
    print(f"  Corollary 1a (Becker TIP4P/eps transverse curl): lambda_t = {lam_t_A:.5f} A")
    print(f"    For |P_par0|=0.10 e/nm^2: Pi_perp(0)={Pi_contact_MPa:+.5f} MPa, Pi_perp(3A)={Pi_ex_3A:+.5f} MPa (FD err={abs(Pi_fd_3A-Pi_ex_3A)/abs(Pi_ex_3A):.1e}), Pi_perp(10A)={Pi_ex_10A:+.3e} MPa (atten={Pi_contact_MPa/Pi_ex_10A:.0f}x)")


# ==============================================================================
# PILLAR 2:
#   - Theorem 2a-i (Single/Same-Sign 3D Multipole Inequality + Mixed-Sign Counterexample)
#   - Theorem 2a-ii (All-Multipole Slab-Parseval & Maximum-Principle Exterior Envelope + L_s_min)
#   - Corollary 2a-iii (Exact Nonlinear Symmetric-PB Extension: Zero-Penalty + psi_max=inf Ceiling)
#   - Theorem 2b (Qualified Nonlinear Screening-Shortening Comparison + Asymmetric PB Counterexample)
#   - Corollary 2c (Local & Nonlocal Lorentzian Quartz-Substrate Bound)
# ==============================================================================
def _sph_k(ell, z):
    return np.sqrt(np.pi / (2.0 * z)) * kv(ell + 0.5, z)

def _sph_kp(ell, z):
    return -_sph_k(ell + 1, z) + (ell / z) * _sph_k(ell, z)

def _legP(ell, c):
    if ell == 0: return np.ones_like(c)
    if ell == 1: return c
    if ell == 2: return 0.5 * (3.0 * c**2 - 1.0)
    if ell == 3: return 0.5 * (5.0 * c**3 - 3.0 * c)
    raise ValueError(f"Unsupported Legendre order ell={ell}")

def _legPp(ell, c):
    if ell == 0: return np.zeros_like(c)
    if ell == 1: return np.ones_like(c)
    if ell == 2: return 3.0 * c
    if ell == 3: return 0.5 * (15.0 * c**2 - 3.0)
    raise ValueError(f"Unsupported Legendre order ell={ell}")

def _eval_two_sphere_field(rho, z, R, delta, a_coeffs, b_coeffs, kap=1.0):
    """Exact axisymmetric solution of (nabla^2 - kap^2) phi = 0 outside two spheres of radius R."""
    z1 = -(R + 0.5 * delta)
    z2 = +(R + 0.5 * delta)
    dz1 = z - z1; r1 = np.sqrt(rho**2 + dz1**2); c1 = dz1 / r1
    dz2 = z2 - z; r2 = np.sqrt(rho**2 + dz2**2); c2 = dz2 / r2
    phi = np.zeros_like(r1, dtype=float)
    drho = np.zeros_like(r1, dtype=float)
    dz = np.zeros_like(r1, dtype=float)
    for ell, al in enumerate(a_coeffs):
        if al == 0.0: continue
        kl = _sph_k(ell, kap * r1); klp = kap * _sph_kp(ell, kap * r1)
        Pl = _legP(ell, c1); Plp = _legPp(ell, c1)
        phi += al * kl * Pl
        drho += al * (klp * (rho / r1) * Pl + kl * Plp * (-c1 * rho / r1**2))
        dz   += al * (klp * (dz1 / r1) * Pl + kl * Plp * (rho**2 / r1**3))
    for ell, bl in enumerate(b_coeffs):
        if bl == 0.0: continue
        kl = _sph_k(ell, kap * r2); klp = kap * _sph_kp(ell, kap * r2)
        Pl = _legP(ell, c2); Plp = _legPp(ell, c2)
        phi += bl * kl * Pl
        drho += bl * (klp * (rho / r2) * Pl + kl * Plp * (-c2 * rho / r2**2))
        dz   += bl * (klp * (-c2) * Pl + kl * Plp * (-rho**2 / r2**3))
    return phi, drho, dz

def run_pillar2():
    print("\n" + "=" * 78)
    print("PILLAR 2: Exterior Multipole/Envelope Bounds, Nonlinear Screening & Quartz Wall")
    print("=" * 78)

    # ------------------------------------------------------------------
    # [2a-i] Single/Same-Sign 3D Multipole Inequality & Mixed-Sign Counterexample
    # ------------------------------------------------------------------
    def mult_ratio(ell, kr):
        num = den = 0.0
        for j in range(ell + 1):
            c = math.factorial(ell + j) / (2**j * math.factorial(j) * math.factorial(ell - j))
            term = c * (kr ** (-j))
            den += term
            if j >= 1:
                num += j * term
        return 1.0 + (num / den) / kr

    R_nm = 2400.0; lam_D = 96.0; kap = 1.0 / lam_D  # Wang et al. RoPP 2026 SiO2 10 uM
    print("  [2a-i] Single-multipole / same-sign kap_eff/kap and single-mode DA bound (R=2.4 um, lam_D=96 nm):")
    for x_nm in [500.0, 1000.0, 2000.0, 4000.0]:
        r_nm = 2.0 * R_nm + x_nm
        kr = kap * r_nm
        ratios = [mult_ratio(ell, kr) for ell in [0, 1, 2, 5, 10]]
        assert ratios[0] == 1.0 and all(ratios[i] > 1.0 for i in range(1, len(ratios)))
        # Same-sign superposition check: phi = k0(x) + 0.6 k1(x) + 0.4 k2(x) at theta=0
        dx_s = 1e-5
        def rphi_same(xv):
            return xv * (_sph_k(0, xv) + 0.6 * _sph_k(1, xv) + 0.4 * _sph_k(2, xv))
        k_same = -(np.log(rphi_same(kr + dx_s)) - np.log(rphi_same(kr - dx_s))) / (2.0 * dx_s)
        assert k_same > 1.0
        lam_da = 1.0 / (kap - 1.0 / r_nm)
        assert lam_da < 98.0
        print(f"    x={x_nm:4.0f} nm (r={r_nm:4.0f} nm): l=[0,1,2,5,10] -> "
              + ", ".join(f"{v:.6f}" for v in ratios) + f" | same-sign={k_same:.6f} | single-mode DA lam_2={lam_da:.2f} nm")

    # Reviewer counterexample for mixed-sign superpositions:
    # phi(r, theta) = k_0(kap r) - 0.6 k_1(kap r) cos(theta) at theta = 0, x = kap r:
    # r*phi proportional to exp(-x)*(0.4 - 0.6/x), local decay rate = kap*[1 - 0.6/(x*(0.4x - 0.6))] < kap for all x > 1.5!
    print("  [2a-i counterexample] Mixed-sign phi = k0(x) - 0.6 k1(x) cos(theta) at theta=0:")
    def rphi_ce(x):
        return x * (_sph_k(0, x) - 0.6 * _sph_k(1, x))
    def k_ce_analytic(x):
        return 1.0 - 0.6 / (x * (0.4 * x - 0.6))
    ce_parts = []
    for x_val in [1.6, 2.0, 2.5, 3.0, 5.0, 10.0]:
        dx_c = 1e-6
        k_fd = -(np.log(rphi_ce(x_val + dx_c)) - np.log(rphi_ce(x_val - dx_c))) / (2.0 * dx_c)
        k_an = k_ce_analytic(x_val)
        assert abs(k_fd - k_an) < 1e-8 and k_an < 1.0
        if x_val == 3.0:
            assert abs(k_an - 2.0 / 3.0) < 1e-12
        ce_parts.append(f"x={x_val:4.1f}:{k_an:+.4f}")
    print("    k_loc/kap (< 1 for all x > 1.5; exact 2/3=0.6667 at x=3): " + " | ".join(ce_parts))

    # ------------------------------------------------------------------
    # [2a-ii] NEW Theorem 2a-ii: All-Multipole Slab-Parseval & Maximum-Principle Envelope
    # ------------------------------------------------------------------
    print("  [2a-ii] Adversarial 3D two-sphere verification of All-Multipole Slab-Parseval Envelope:")
    def check_2sphere(label, R, delta, a_c, b_c):
        th = np.linspace(0.0, np.pi, 400)
        z1 = -(R + 0.5 * delta); z2 = +(R + 0.5 * delta)
        p1, _, _ = _eval_two_sphere_field(R * np.sin(th), z1 + R * np.cos(th), R, delta, a_c, b_c, 1.0)
        p2, _, _ = _eval_two_sphere_field(R * np.sin(th), z2 - R * np.cos(th), R, delta, a_c, b_c, 1.0)
        Phi_max = float(max(np.max(np.abs(p1)), np.max(np.abs(p2))))
        def ig(rho):
            p, pr, pz = _eval_two_sphere_field(np.array([rho]), np.array([0.0]), R, delta, a_c, b_c, 1.0)
            return np.pi * rho * (pr[0]**2 + p[0]**2 - pz[0]**2)
        Fz, _ = quad(ig, 0.0, np.inf, epsabs=1e-14, epsrel=1e-10, limit=200)
        q = np.exp(-delta)
        F_bound = 2.0 * np.pi * R * (Phi_max**2) * q * ((1.0 + q)**2) / ((1.0 - q)**2)
        assert abs(Fz) < F_bound, f"Envelope violated: |Fz|={abs(Fz)} >= {F_bound}"
        return Fz, F_bound, abs(Fz) / F_bound

    for label, R, delta, a_c, b_c in [
        ("Opposite monopoles (R=25, d=5; sharp limit)", 25.0, 5.0, [1.0], [-1.0]),
        ("Identical monopoles (R=25, d=5; repulsive)",  25.0, 5.0, [1.0], [+1.0]),
        ("Reviewer mixed-sign [1,-0.6] opp (R=25,d=5)", 25.0, 5.0, [1.0, -0.6], [-1.0, +0.6]),
        ("Multi-mode patchy [1,-0.9,0.5,-0.3] opp",     10.0, 2.0, [1.0, -0.9, 0.5, -0.3], [-1.0, 0.9, -0.5, 0.3]),
        ("Facing pure dipoles [0,1]&[0,-1] (R=25,d=5)", 25.0, 5.0, [0.0, 1.0], [0.0, -1.0]),
    ]:
        Fz, Fb, rat = check_2sphere(label, R, delta, a_c, b_c)
        if "sharp limit" in label:
            assert 0.89 < rat < 0.92
        print(f"    {label:45s}: Fz={Fz:+.4e}, bound={Fb:.4e}, |Fz|/bound={rat:.5f}")

    # Adversarial sign-flipping attractive-well patchy pair where -d/dd ln|Fz| < kap!
    R_w = 0.5; a_w = [-1.0, +0.8]; b_w = [+1.0, +0.8]
    dd_w = 1e-4
    Fz_4, Fb_4, rat_4 = check_2sphere("well d=4", R_w, 4.0, a_w, b_w)
    Fz_5, Fb_5, rat_5 = check_2sphere("well d=5", R_w, 5.0, a_w, b_w)
    Fz_5p, _, _ = check_2sphere("well d=5+", R_w, 5.0 + dd_w, a_w, b_w)
    Fz_5m, _, _ = check_2sphere("well d=5-", R_w, 5.0 - dd_w, a_w, b_w)
    k_loc_well5 = -(np.log(abs(Fz_5p)) - np.log(abs(Fz_5m))) / (2.0 * dd_w)
    assert Fz_4 > 0.0 and Fz_5 < 0.0 and 0.0 < k_loc_well5 < 0.4 and rat_5 < 0.01
    print(f"    Adversarial well pair [-1,+0.8]/[+1,+0.8] (R=0.5): Fz(4)={Fz_4:+.3e}>0 -> Fz(5)={Fz_5:+.3e}<0, "
          f"-d/dd ln|Fz(5)|={k_loc_well5:.4f}<1, |Fz|/bound={rat_5:.5f}")

    # Full 3D non-axisymmetric (m != 0) mixed-sign multipole & direct 2D FFT Slab-Parseval identity check
    def _eval_3d_nonaxisym(x, y, z, z0, modes, kap=1.0):
        dz = z - z0; r = np.sqrt(x**2 + y**2 + dz**2)
        c = np.clip(dz / r, -1.0, 1.0); az = np.arctan2(y, x)
        val = np.zeros_like(r, dtype=float)
        for (ell, m, cc, cs) in modes:
            val += _sph_k(ell, kap * r) * lpmv(m, ell, c) * (cc * np.cos(m * az) + cs * np.sin(m * az))
        return val
    R_3d, d_3d = 3.0, 1.5
    z1_3d, z2_3d = -(R_3d + 0.5 * d_3d), +(R_3d + 0.5 * d_3d)
    m1_3d = [(0,0,1.0,0.0), (1,0,-0.7,0.0), (1,1,0.8,-0.4), (2,1,-0.5,0.6), (2,2,0.3,-0.2), (3,2,-0.15,0.1)]
    m2_3d = [(0,0,-0.9,0.0), (1,0,0.5,0.0), (1,1,-0.7,0.5), (2,1,0.4,-0.3), (2,2,-0.25,0.15), (3,3,0.1,-0.05)]
    def _phi_3d(x, y, z):
        return _eval_3d_nonaxisym(x, y, z, z1_3d, m1_3d) + _eval_3d_nonaxisym(x, y, z, z2_3d, m2_3d)
    th3 = np.linspace(1e-4, np.pi - 1e-4, 60); az3 = np.linspace(0.0, 2.0 * np.pi, 60, endpoint=False)
    TH3, AZ3 = np.meshgrid(th3, az3)
    p1_3d = _phi_3d(R_3d*np.sin(TH3)*np.cos(AZ3), R_3d*np.sin(TH3)*np.sin(AZ3), z1_3d + R_3d*np.cos(TH3))
    p2_3d = _phi_3d(R_3d*np.sin(TH3)*np.cos(AZ3), R_3d*np.sin(TH3)*np.sin(AZ3), z2_3d + R_3d*np.cos(TH3))
    Pmax_3d = float(max(np.max(np.abs(p1_3d)), np.max(np.abs(p2_3d))))
    L_fft, N_fft = 24.0, 192; dx_f = L_fft / N_fft
    xf = (np.arange(N_fft) - N_fft // 2) * dx_f
    Xf, Yf = np.meshgrid(xf, xf, indexing='ij')
    ef = 1e-5
    p0f = _phi_3d(Xf, Yf, 0.0)
    pxf = (_phi_3d(Xf + ef, Yf, 0.0) - _phi_3d(Xf - ef, Yf, 0.0)) / (2.0 * ef)
    pyf = (_phi_3d(Xf, Yf + ef, 0.0) - _phi_3d(Xf, Yf - ef, 0.0)) / (2.0 * ef)
    pzf = (_phi_3d(Xf, Yf, +ef) - _phi_3d(Xf, Yf, -ef)) / (2.0 * ef)
    Fz_3d_real = float(0.5 * np.sum(pxf**2 + pyf**2 + p0f**2 - pzf**2) * dx_f**2)
    hpf = np.fft.fft2(_phi_3d(Xf, Yf, +0.5 * d_3d)) * dx_f**2
    hmf = np.fft.fft2(_phi_3d(Xf, Yf, -0.5 * d_3d)) * dx_f**2
    kf = 2.0 * np.pi * np.fft.fftfreq(N_fft, d=dx_f)
    KXf, KYf = np.meshgrid(kf, kf, indexing='ij')
    gamf = np.sqrt(KXf**2 + KYf**2 + 1.0); sf = 0.5 * gamf * d_3d; dkf = 2.0 * np.pi / L_fft
    Fz_3d_pars = float((1.0 / 8.0) * np.sum(gamf**2 * (np.abs(hpf + hmf)**2 / np.cosh(sf)**2 - np.abs(hpf - hmf)**2 / np.sinh(sf)**2)) * (dkf / (2.0 * np.pi))**2)
    q3d = np.exp(-d_3d)
    Fb_3d = 2.0 * np.pi * R_3d * (Pmax_3d**2) * q3d * ((1.0 + q3d)**2) / ((1.0 - q3d)**2)
    rel_pars_3d = abs(Fz_3d_real - Fz_3d_pars) / abs(Fz_3d_real)
    assert rel_pars_3d < 1e-6 and abs(Fz_3d_real) < Fb_3d
    print(f"    3D non-axisym (m!=0) slab-Parseval check (R=3,d=1.5): Fz_real={Fz_3d_real:+.5e}, "
          f"Parseval rel={rel_pars_3d:.2e}, |Fz|/bound={abs(Fz_3d_real)/Fb_3d:.5f}")

    # Maximum-principle two-monopole check: identical +1/+1 spheres reach |phi|/max(f1,f2) -> 2 at midplane, proving sum (f1+f2) is required!
    R_mp, d_mp = 25.0, 5.0
    z1_mp, z2_mp = -(R_mp + 0.5 * d_mp), +(R_mp + 0.5 * d_mp)
    p_s1, _, _ = _eval_two_sphere_field(np.array([0.0]), np.array([z1_mp + R_mp]), R_mp, d_mp, [1.0], [1.0], 1.0)
    p_mid, _, _ = _eval_two_sphere_field(np.array([0.0]), np.array([0.0]), R_mp, d_mp, [1.0], [1.0], 1.0)
    f1_mid = (R_mp / (R_mp + 0.5 * d_mp)) * np.exp(-0.5 * d_mp)
    ratio_1mono = float(abs(p_mid[0]) / (abs(p_s1[0]) * f1_mid))
    ratio_2mono = float(abs(p_mid[0]) / (abs(p_s1[0]) * 2.0 * f1_mid))
    assert ratio_1mono > 1.98 and ratio_2mono <= 1.0
    print(f"    Maximum-principle sum-of-2-monopoles check (+1/+1, R=25,d=5): |phi(0)|/(Phi_max f1)={ratio_1mono:.4f} > 1, "
          f"|phi(0)|/(Phi_max(f1+f2))={ratio_2mono:.4f} <= 1")

    # Quantitative Wang et al. RoPP 2026 all-multipole amplitude ceiling & rigorous L_s_min table
    kBT_298, lB_vac_298, _, _, _ = thermal_units(298.15)
    eps_w = 77.0; eps_inf_w = 5.0; eps_sub = 3.8
    lB_nm = (lB_vac_298 / eps_w) / 10.0  # 0.72787 nm

    def G_env(q):
        """Cancellation-free evaluation of G_env(q) = q + 4q/(1-q) + 4 ln(1-q) = q + sum_{n>=2} 4(n-1)/n q^n."""
        if q < 1e-3:
            s = q
            qn = q * q
            for n in range(2, 12):
                s += (4.0 * (n - 1.0) / n) * qn
                qn *= q
            return s
        return q + 4.0 * q / (1.0 - q) + 4.0 * np.log1p(-q)

    # Verify G_env cancellation-free accuracy against asymptotic q + 2 q^2 at small q
    assert abs(G_env(1e-26) / 1e-26 - 1.0) < 1e-15

    def U_env_kBT(x_nm, Ls_nm, R_val_nm, lamD_nm, psi_max):
        R_halo = R_val_nm + Ls_nm
        delta = x_nm - 2.0 * Ls_nm
        if delta <= 0.0:
            return np.inf
        q = np.exp(-delta / lamD_nm)
        return (R_halo / (2.0 * lB_nm)) * (psi_max**2) * G_env(q)

    print("  [2a-ii halo bound] Wang et al. RoPP 2026 Fig. 2A (R=2.4 um, eps_w=77) all-multipole ceiling & L_s_min:")
    for label, lamD_c, x_min, w_kBT, lam2 in [
        ("10 uM  (lamD=96 nm)", 96.0, 700.0, 5.2, 1021.0),
        ("50 uM  (lamD=43 nm)", 43.0, 400.0, 4.7,  889.0),
        ("110 uM (lamD=29 nm)", 29.0, 300.0, 3.9,  766.0),
    ]:
        print(f"    {label} [|w|={w_kBT} kBT at x_min={x_min:.0f} nm, kap_2^-1={lam2:.0f} nm]:")
        for x_nm in [2000.0, 3000.0, 4000.0]:
            U_fit = w_kBT * ((4800.0 + x_min) / (4800.0 + x_nm)) * np.exp(-(x_nm - x_min) / lam2)
            parts = []
            for pm in [1.0, 2.0, 4.0, 6.0, 10.0]:
                U0 = U_env_kBT(x_nm, 0.0, 2400.0, lamD_c, pm)
                assert U0 < U_fit
                Ls_min = brentq(lambda Ls: U_env_kBT(x_nm, Ls, 2400.0, lamD_c, pm) - U_fit,
                                0.0, 0.5 * x_nm - 1e-6, xtol=1e-6)
                parts.append(f"psi={pm:2.0f}:U0={U0:.2e},Ls>={Ls_min:4.0f}nm")
            print(f"      x={x_nm/1000:.1f} um (|U_fit|={U_fit:.3f} kBT): " + " | ".join(parts))

    # ------------------------------------------------------------------
    # [2a-iii] Corollary 2a-iii: Exact Nonlinear Symmetric-PB Extension of Theorem 2a-ii
    #          (Zero-Penalty Finite-psi_max Envelope + Universal psi_max=inf Gouy-Chapman Ceiling)
    # ------------------------------------------------------------------
    print("  [2a-iii] Corollary 2a-iii: Exact Nonlinear Symmetric-1:1 PB Extension (nabla^2 psi = kap^2 sinh(psi)):")
    t_star = brentq(lambda t: t * np.tanh(t) - 1.0, 0.5, 2.0, xtol=1e-14)
    s_grid = np.geomspace(1e-4, 12.0, 300)
    t_opt = np.maximum(s_grid, t_star)
    max_diff_ts = float(np.max(t_opt / np.cosh(t_opt) - s_grid / np.sinh(s_grid)))
    assert max_diff_ts < 0.0
    I0_gc_q, _ = quad(lambda u: 8.0 * (np.log(u)**2) / (1.0 - u**2), 0.0, 1.0, epsrel=1e-13, epsabs=1e-15)
    I1_gc, _ = quad(lambda u: 8.0 * np.log((1.0 + u) / (1.0 - u)) * (np.log(u)**2) / (1.0 - u**2),
                    0.0, 1.0, epsrel=1e-13, epsabs=1e-15)
    I0_gc = float(14.0 * zeta(3))
    assert abs(I0_gc_q - I0_gc) < 1e-12
    print(f"    Scalar ingredients: t_*={t_star:.8f}, max_{{t>=s}}(t/cosh t - s/sinh s)={max_diff_ts:.3e} < 0 | "
          f"I0=14*zeta(3)={I0_gc:.8f} (quad err={abs(I0_gc_q-I0_gc):.1e}), I1={I1_gc:.8f}")

    # Direct 1D nonlinear-PB BVP check of the three slab differential inequalities (Case 1, Case 2A, Case 2B)
    for label, pL, pR, d1 in [
        ("1D opp -6/+6 (d=1, Case 1)",     -6.0, +6.0, 1.0),
        ("1D sym +6/+6 (d=1, Case 2A)",    +6.0, +6.0, 1.0),
        ("1D asym +4/+3 (d=0.3, Case 2B)", +4.0, +3.0, 0.3),
    ]:
        zg = np.linspace(-0.5 * d1, 0.5 * d1, 200)
        y0 = np.vstack([pL + (pR - pL) * (zg + 0.5 * d1) / d1, np.full_like(zg, (pR - pL) / d1)])
        sol = solve_bvp(lambda z, y: np.vstack([y[1], np.sinh(y[0])]),
                        lambda ya, yb: np.array([ya[0] - pL, yb[0] - pR]), zg, y0, tol=1e-9, max_nodes=10000)
        assert sol.success
        ps = sol.y[0]; dp = sol.y[1]
        F1 = (np.cosh(ps) - 1.0) - 0.5 * dp**2
        Fv = float(np.mean(F1))
        assert float(np.max(F1) - np.min(F1)) / max(1.0, abs(Fv)) < 1e-8
        g_v = ps**2; g2_v = 2.0 * (dp**2 + ps * np.sinh(ps))
        F_bnd1 = (pL**2 + pR**2) / (4.0 * np.sinh(0.5 * d1)**2)
        if Fv <= 0.0:
            margin = float(np.min(g2_v - 4.0 * g_v - 4.0 * abs(Fv)))
            assert margin >= -1e-7 and abs(Fv) < F_bnd1
            print(f"    1D BVP {label:32s}: F={Fv:+9.4f}, min(g''-4g-4|F|)={margin:+.2e}>=0, |F|/bnd={abs(Fv)/F_bnd1:.5f}")
        else:
            y_v = np.abs(ps); yp_v = np.sign(ps) * dp; y2_v = np.abs(np.sinh(ps))
            m1 = float(np.min(y2_v - y_v))
            m2 = float(np.min(y_v * y2_v - yp_v**2 - 2.0 * Fv))
            assert m1 >= -1e-7 and m2 >= -1e-7 and Fv < F_bnd1
            is_mono = bool(np.all(yp_v <= 1e-9) or np.all(yp_v >= -1e-9))
            if "2B" in label: assert is_mono
            if "2A" in label: assert not is_mono
            print(f"    1D BVP {label:32s}: F={Fv:+9.4f}, min(y''-y)={m1:+.2e}, min(yy''-y'^2-2F)={m2:+.2e}, F/bnd={Fv/F_bnd1:.5f}")

    # Bispherical 2D axisymmetric Q1-FEM solver for 3D two-sphere nonlinear symmetric PB
    def solve_bisph_pb(R_s, d_s, bc1_fn, bc2_fn, nonlinear=True, N_eta=48, N_xi=64, kap_s=1.0, beta_eta=2.0, u_init=None):
        dc = R_s + 0.5 * d_s
        a_f = np.sqrt(dc**2 - R_s**2)
        eta0 = np.arccosh(dc / R_s)
        Nh = N_eta // 2
        s_e = np.linspace(0.0, 1.0, Nh + 1)
        eta_pos = eta0 * (np.tanh(beta_eta * s_e) / np.tanh(beta_eta)) if beta_eta > 0.0 else eta0 * s_e
        eta = np.concatenate([-eta_pos[:0:-1], eta_pos])
        s_x = np.linspace(0.0, 1.0, N_xi + 1)
        xi_min = 1e-4
        xi = xi_min + (np.pi - xi_min) * (0.5 * (1.0 - np.cos(np.pi * s_x)))

        Ne = len(eta); Nx = len(xi); ie_mid = Nh
        is_dir = np.zeros((Ne, Nx), dtype=bool)
        is_dir[0, :] = True; is_dir[Ne - 1, :] = True; is_dir[ie_mid, 0] = True

        z_s1 = a_f * np.sinh(-eta0) / (np.cosh(eta0) - np.cos(xi))
        cos_th1 = np.clip((z_s1 + dc) / R_s, -1.0, 1.0)
        z_s2 = a_f * np.sinh(+eta0) / (np.cosh(eta0) - np.cos(xi))
        cos_th2 = np.clip((dc - z_s2) / R_s, -1.0, 1.0)

        psi_full = np.zeros((Ne, Nx))
        psi_full[0, :] = bc1_fn(cos_th1)
        psi_full[Ne - 1, :] = bc2_fn(cos_th2)

        dof = np.full((Ne, Nx), -1, dtype=int)
        mask_free = ~is_dir
        n_dof = int(np.sum(mask_free))
        dof[mask_free] = np.arange(n_dof)

        gp = np.array([-1.0 / np.sqrt(3.0), 1.0 / np.sqrt(3.0)])
        N_gp = np.zeros((4, 4)); dN_e = np.zeros((4, 4)); dN_x = np.zeros((4, 4))
        ge_arr = np.zeros(4); gx_arr = np.zeros(4); gi = 0
        for ge in gp:
            for gx in gp:
                ge_arr[gi] = ge; gx_arr[gi] = gx
                N_gp[gi] = 0.25 * np.array([(1-ge)*(1-gx), (1+ge)*(1-gx), (1-ge)*(1+gx), (1+ge)*(1+gx)])
                dN_e[gi] = 0.25 * np.array([-(1-gx), +(1-gx), -(1+gx), +(1+gx)])
                dN_x[gi] = 0.25 * np.array([-(1-ge), -(1+ge), +(1-ge), +(1+ge)])
                gi += 1

        IE, IX = np.meshgrid(np.arange(Ne - 1), np.arange(Nx - 1), indexing='ij')
        IE = IE.ravel(); IX = IX.ravel(); n_el = len(IE)
        de = eta[IE + 1] - eta[IE]; dx = xi[IX + 1] - xi[IX]
        em = 0.5 * (eta[IE] + eta[IE + 1]); xm = 0.5 * (xi[IX] + xi[IX + 1])

        el_flat = np.column_stack([IE*Nx+IX, (IE+1)*Nx+IX, IE*Nx+(IX+1), (IE+1)*Nx+(IX+1)])
        dof_flat = dof.ravel(); el_dof = dof_flat[el_flat]

        eta_g = em[:, None] + 0.5 * de[:, None] * ge_arr[None, :]
        xi_g  = xm[:, None] + 0.5 * dx[:, None] * gx_arr[None, :]
        denom_g = np.cosh(eta_g) - np.cos(xi_g); sin_g = np.sin(xi_g)
        jac = 0.25 * de[:, None] * dx[:, None]
        w_grad = jac * (a_f * sin_g / denom_g)
        w_mass = jac * (kap_s**2 * a_f**3 * sin_g / (denom_g**3))

        K_el = (np.einsum('eg,ga,gb->eab', w_grad * (2.0 / de[:, None])**2, dN_e, dN_e) +
                np.einsum('eg,ga,gb->eab', w_grad * (2.0 / dx[:, None])**2, dN_x, dN_x))
        ia = np.broadcast_to(el_dof[:, :, None], (n_el, 4, 4))
        ib = np.broadcast_to(el_dof[:, None, :], (n_el, 4, 4))
        m_ab = (ia >= 0) & (ib >= 0); rows_sp = ia[m_ab]; cols_sp = ib[m_ab]
        m_a = el_dof >= 0; dof_a = el_dof[m_a]

        psi_vec = psi_full.ravel().copy()
        u = np.zeros(n_dof) if u_init is None else u_init.copy()

        def eval_sys(u_cur):
            pv = psi_vec.copy()
            pv[dof_flat >= 0] = u_cur
            pe = pv[el_flat]; pg = pe @ N_gp.T
            g_lin = np.einsum('eab,eb->ea', K_el, pe)
            E_lin = 0.5 * float(np.sum(pe * g_lin))
            if nonlinear:
                pg_c = np.clip(pg, -30.0, 30.0)
                E_ion = float(np.sum(w_mass * (np.cosh(pg_c) - 1.0)))
                r_ion = w_mass * np.sinh(pg_c)
                c_ion = w_mass * np.cosh(pg_c)
            else:
                E_ion = float(np.sum(w_mass * 0.5 * pg**2))
                r_ion = w_mass * pg
                c_ion = w_mass
            g_el = g_lin + (r_ion @ N_gp)
            grad = np.zeros(n_dof); np.add.at(grad, dof_a, g_el[m_a])
            H_el = K_el + np.einsum('eg,ga,gb->eab', c_ion, N_gp, N_gp)
            H = csr_matrix((H_el[m_ab], (rows_sp, cols_sp)), shape=(n_dof, n_dof))
            return E_lin + E_ion, grad, H, pv

        for _ in range(30):
            E_val, g, H, pv = eval_sys(u)
            if np.max(np.abs(g)) < 1e-12:
                break
            du = spsolve(H, -g)
            m_du = float(np.max(np.abs(du)))
            step = min(1.0, 4.0 / m_du) if m_du > 4.0 else 1.0
            while step > 1e-4:
                En, _, _, _ = eval_sys(u + step * du)
                if En <= E_val + 1e-14:
                    u = u + step * du
                    break
                step *= 0.5
            else:
                u = u + step * du
        E_val, g, _, pv = eval_sys(u)
        psi_2d = pv.reshape((Ne, Nx))

        ETA, XI = np.meshgrid(eta, xi, indexing='ij')
        denom_n = np.cosh(ETA) - np.cos(XI)
        rho_n = a_f * np.sin(XI) / denom_n; z_n = a_f * np.sinh(ETA) / denom_n
        r1_n = np.sqrt(rho_n**2 + (z_n + dc)**2); r2_n = np.sqrt(rho_n**2 + (z_n - dc)**2)
        c_test = np.linspace(-1.0, 1.0, 500)
        pmax = float(max(np.max(np.abs(bc1_fn(c_test))), np.max(np.abs(bc2_fn(c_test)))))
        u_lin = pmax * ((R_s / r1_n) * np.exp(-kap_s * (r1_n - R_s)) + (R_s / r2_n) * np.exp(-kap_s * (r2_n - R_s)))
        gam_bc = np.tanh(0.25 * pmax)
        v_gc = (4.0 * np.arctanh(np.clip(gam_bc * np.exp(-kap_s * (r1_n - R_s)), 0.0, 1.0 - 1e-15)) +
                4.0 * np.arctanh(np.clip(gam_bc * np.exp(-kap_s * (r2_n - R_s)), 0.0, 1.0 - 1e-15)))
        m_lin = u_lin[1:-1, :] > 1e-5; m_gc = v_gc[1:-1, :] > 1e-5
        max_rat_lin = float(np.max(np.abs(psi_2d[1:-1, :])[m_lin] / u_lin[1:-1, :][m_lin]))
        max_rat_gc  = float(np.max(np.abs(psi_2d[1:-1, :])[m_gc]  / v_gc[1:-1, :][m_gc]))

        deta = eta[ie_mid + 1] - eta[ie_mid]
        p0 = psi_2d[ie_mid, :]
        p_eta = (psi_2d[ie_mid + 1, :] - psi_2d[ie_mid - 1, :]) / (2.0 * deta)
        Fz_C0 = 0.0
        for ix in range(Nx - 1):
            dxi = xi[ix + 1] - xi[ix]
            dp_dxi = (p0[ix + 1] - p0[ix]) / dxi
            for xg in gp:
                t = 0.5 * (1.0 + xg)
                x_q = xi[ix] + t * dxi
                p_q = (1.0 - t) * p0[ix] + t * p0[ix + 1]
                pe_q = (1.0 - t) * p_eta[ix] + t * p_eta[ix + 1]
                omc = 1.0 - np.cos(x_q); s_q = np.sin(x_q)
                ion_q = (np.cosh(p_q) - 1.0) if nonlinear else 0.5 * p_q**2
                ig = s_q * (dp_dxi**2 - pe_q**2) + 2.0 * (kap_s**2) * (a_f**2) * (s_q / (omc**2)) * ion_q
                Fz_C0 += np.pi * 0.5 * dxi * ig
        psi_mid_max = float(np.max(np.abs(p0)))
        Xi_mid = (2.0 * (np.cosh(psi_mid_max) - 1.0) / (psi_mid_max**2)) if psi_mid_max > 1e-10 else 1.0
        return dict(Fz_C0=float(Fz_C0), E=float(2.0 * np.pi * E_val), res=float(np.max(np.abs(g))),
                    psi_mid_max=psi_mid_max, Xi_mid=Xi_mid, max_rat_lin=max_rat_lin, max_rat_gc=max_rat_gc,
                    pmax=pmax, u=u)

    # Linear-PB bispherical benchmark vs exact multipole solutions (+3.46327 and -4.28770 at R=5, d=2)
    r_lp_r = solve_bisph_pb(5.0, 2.0, lambda c: np.ones_like(c), lambda c: +np.ones_like(c),
                            nonlinear=False, N_eta=56, N_xi=72, beta_eta=0.0)
    r_lp_a = solve_bisph_pb(5.0, 2.0, lambda c: np.ones_like(c), lambda c: -np.ones_like(c),
                            nonlinear=False, N_eta=56, N_xi=72, beta_eta=0.0)
    assert abs(r_lp_r['Fz_C0'] - 3.46327) / 3.46327 < 2e-3 and abs(r_lp_a['Fz_C0'] + 4.28770) / 4.28770 < 2e-3
    print(f"    Bispherical LPB benchmark (R=5,d=2): +1/+1={r_lp_r['Fz_C0']:+.5f} (ex +3.46327) | "
          f"+1/-1={r_lp_a['Fz_C0']:+.5f} (ex -4.28770)")

    # Grid convergence & thermodynamic-vs-midplane force consistency on NLPB +4/+4 and +4/-4
    for label, s2 in [("+4/+4 (rep)", +1.0), ("+4/-4 (att)", -1.0)]:
        b1 = lambda c: 4.0 * np.ones_like(c); b2 = lambda c, s=s2: s * 4.0 * np.ones_like(c)
        rels = []
        for ne, nx in [(32, 48), (48, 64), (64, 88)]:
            r0 = solve_bisph_pb(5.0, 2.0, b1, b2, nonlinear=True, N_eta=ne, N_xi=nx, beta_eta=2.5)
            rp = solve_bisph_pb(5.0, 2.002, b1, b2, nonlinear=True, N_eta=ne, N_xi=nx, beta_eta=2.5, u_init=r0['u'])
            rm = solve_bisph_pb(5.0, 1.998, b1, b2, nonlinear=True, N_eta=ne, N_xi=nx, beta_eta=2.5, u_init=r0['u'])
            Fth = (rp['E'] - rm['E']) / 0.004
            rels.append(abs(Fth - r0['Fz_C0']) / abs(r0['Fz_C0']))
        assert rels[2] < rels[1] < rels[0] and rels[2] < 1.2e-2
        print(f"    Bispherical NLPB conv {label}: F_th vs F_mid rel err {rels[0]:.2e} -> {rels[1]:.2e} -> {rels[2]:.2e} "
              f"(F_mid={r0['Fz_C0']:+.4f})")

    # Suite of 8 nonlinear-PB 3D two-sphere tests (uniform, strongly nonlinear short-gap, asymmetric, patchy)
    nlpb_cases = [
        ("NLPB +2/+2 (R=5, d=2, bare SiO2)",    5.0, 2.0, lambda c: 2.0*np.ones_like(c),  lambda c: +2.0*np.ones_like(c), 1.5),
        ("NLPB +2/-2 (R=5, d=2, opp SiO2)",     5.0, 2.0, lambda c: 2.0*np.ones_like(c),  lambda c: -2.0*np.ones_like(c), 1.5),
        ("NLPB +8/+8 (R=5, d=0.4, strong NL)",  5.0, 0.4, lambda c: 8.0*np.ones_like(c),  lambda c: +8.0*np.ones_like(c), 3.0),
        ("NLPB +8/-8 (R=5, d=0.4, strong att)", 5.0, 0.4, lambda c: 8.0*np.ones_like(c),  lambda c: -8.0*np.ones_like(c), 3.0),
        ("NLPB +8/-8 (R=5, d=2, high-psi sat)", 5.0, 2.0, lambda c: 8.0*np.ones_like(c),  lambda c: -8.0*np.ones_like(c), 3.0),
        ("NLPB +8/+1 (R=5, d=2, asym)",         5.0, 2.0, lambda c: 8.0*np.ones_like(c),  lambda c: +1.0*np.ones_like(c), 3.0),
        ("NLPB patchy opp (psi=6, R=5, d=2)",   5.0, 2.0, lambda c: 6.0*(0.3-0.7*c+0.4*(3.0*c**2-1.0)/2.0),
                                                          lambda c: -6.0*(0.3-0.7*c+0.4*(3.0*c**2-1.0)/2.0), 2.5),
        ("NLPB patchy mix (psi=6, R=5, d=2)",   5.0, 2.0, lambda c: 6.0*(-0.4+0.6*c),     lambda c: 6.0*(0.2+0.8*c), 2.5),
    ]
    for label, R_c, d_c, b1, b2, beta in nlpb_cases:
        r = solve_bisph_pb(R_c, d_c, b1, b2, nonlinear=True, N_eta=48, N_xi=64, beta_eta=beta)
        q_c = np.exp(-d_c)
        F_2aii = 2.0 * np.pi * R_c * (r['pmax']**2) * q_c * ((1.0 + q_c)**2) / ((1.0 - q_c)**2)
        n1_c = np.sqrt(2.0 * I0_gc + 2.0 * I1_gc / R_c)
        n2_c = 4.0 * np.arctanh(q_c) * np.sqrt(1.0 + d_c / R_c + 0.5 / R_c)
        F_GC = 2.0 * np.pi * R_c * (q_c / ((1.0 - q_c)**2)) * ((n1_c + n2_c)**2)
        assert r['res'] < 1e-11
        assert r['max_rat_lin'] < 1.0 and r['max_rat_gc'] < 1.0
        assert abs(r['Fz_C0']) < F_2aii and abs(r['Fz_C0']) < F_GC
        print(f"    {label:36s}: Fz/C0={r['Fz_C0']:+10.3e} | psi_m={r['psi_mid_max']:.2f}(Xi={r['Xi_mid']:4.2f}) | "
              f"max|psi|/u={r['max_rat_lin']:.4f},/v={r['max_rat_gc']:.4f} | /2aii={abs(r['Fz_C0'])/F_2aii:.4f}, /GC={abs(r['Fz_C0'])/F_GC:.4f}")

    # Universal psi_max = inf nonlinear-PB ceiling & L_s_min table for Wang et al. RoPP 2026 Fig. 2A
    gl32_x, gl32_w = np.polynomial.legendre.leggauss(32)
    gl32_t = 0.5 * (gl32_x + 1.0); gl32_wt = 0.5 * gl32_w
    gl32_u = gl32_t**2; gl32_du = 2.0 * gl32_t * gl32_wt; gl32_mlogu = -2.0 * np.log(gl32_t)

    def U_GC_inf_kBT(x_nm, Ls_nm, R_val_nm, lamD_nm):
        R_halo = R_val_nm + Ls_nm
        delta = x_nm - 2.0 * Ls_nm
        if delta <= 0.0:
            return np.inf
        kap_v = 1.0 / lamD_nm; kd = kap_v * delta; kR = kap_v * R_halo; q_v = np.exp(-kd)
        qu = q_v * gl32_u
        A0 = np.sqrt(2.0 * I0_gc + 2.0 * I1_gc / kR)
        bracket = A0 + 4.0 * np.arctanh(qu) * np.sqrt(1.0 + (kd + gl32_mlogu + 0.5) / kR)
        integ = float(np.sum(gl32_du * (bracket**2) / ((1.0 - qu)**2)))
        return (R_halo / (2.0 * lB_nm)) * q_v * integ

    # Cross-check 32-pt Gauss-Legendre U_GC_inf against adaptive scipy.integrate.quad
    u_gl_chk = U_GC_inf_kBT(2000.0, 400.0, 2400.0, 96.0)
    R_chk, d_chk, kap_chk = 2800.0, 1200.0, 1.0 / 96.0
    q_chk = np.exp(-kap_chk * d_chk); A0_chk = np.sqrt(2.0 * I0_gc + 2.0 * I1_gc / (kap_chk * R_chk))
    val_q_chk, _ = quad(lambda t: 2.0*t*((A0_chk + 4.0*np.arctanh(q_chk*t*t)*np.sqrt(1.0+(kap_chk*d_chk - 2.0*np.log(t) + 0.5)/(kap_chk*R_chk)))**2)/((1.0 - q_chk*t*t)**2),
                        0.0, 1.0, epsrel=1e-13, epsabs=1e-15)
    assert abs(u_gl_chk - (R_chk / (2.0 * lB_nm)) * q_chk * val_q_chk) / u_gl_chk < 1e-12

    print("  [2a-iii halo bound] Wang et al. RoPP 2026: midplane Xi-1 (L_s=0, psi=2) & universal NLPB (psi_max=inf) ceiling & L_s_min:")
    for label, lamD_c, x_min, w_kBT, lam2 in [
        ("10 uM  (lamD=96 nm)", 96.0, 700.0, 5.2, 1021.0),
        ("50 uM  (lamD=43 nm)", 43.0, 400.0, 4.7,  889.0),
        ("110 uM (lamD=29 nm)", 29.0, 300.0, 3.9,  766.0),
    ]:
        pm_2um = 2.0 * 2.0 * (2400.0 / (2400.0 + 1000.0)) * np.exp(-1000.0 / lamD_c)
        xi_m1_2um = (pm_2um**2) / 12.0 + (pm_2um**4) / 360.0
        row_gc = []
        for x_nm in [2000.0, 3000.0, 4000.0]:
            U_fit = w_kBT * ((4800.0 + x_min) / (4800.0 + x_nm)) * np.exp(-(x_nm - x_min) / lam2)
            U0_gc = U_GC_inf_kBT(x_nm, 0.0, 2400.0, lamD_c)
            Ls_gc = brentq(lambda Ls: U_GC_inf_kBT(x_nm, Ls, 2400.0, lamD_c) - U_fit, 0.0, 0.5 * x_nm - 1e-4, xtol=1e-6)
            Ls_lpb6 = brentq(lambda Ls: U_env_kBT(x_nm, Ls, 2400.0, lamD_c, 6.0) - U_fit, 0.0, 0.5 * x_nm - 1e-6, xtol=1e-6)
            assert U0_gc < U_fit and Ls_gc > Ls_lpb6
            row_gc.append(f"x={x_nm/1000:.0f}um:U0(inf)={U0_gc:.2e},Ls>={Ls_gc:4.0f}nm")
        print(f"    {label} [mid(2um): psi<={pm_2um:.2e}, Xi-1={xi_m1_2um:.2e}]: " + " | ".join(row_gc))

    # ------------------------------------------------------------------
    # [2b] Qualified Nonlinear Screening-Shortening Comparison + Asymmetric PB Counterexample
    # ------------------------------------------------------------------
    eps_inf = 0.1; chi0 = 0.9; K_d = 1.0 / chi0
    def solve_sph_nl(R_val, model, sat_param, zp=1, zm=1, phi0=4.0, kap_val=1.0):
        """
        Solve 3D spherical nonlinear PB with concave dielectric saturation for binary zp:zm salt
        at phi > 0 (so zm is counterion valence, zp is co-ion valence; kap_D = kap_val).
        """
        def D_dD(E):
            Ea = np.abs(E)
            if model == 'becker':
                c = (sat_param / K_d**3) * Ea**2
                u = np.where(c < 1.0, 1.0 / (1.0 + c), (1.0 / np.maximum(c, 1e-30))**(1.0 / 3.0))
                for _ in range(10):
                    u = u - (c*u**3 + u - 1.0) / (3.0*c*u**2 + 1.0)
                P = (u / K_d) * E
                dP = 1.0 / (K_d + 3.0 * sat_param * P**2)
                return eps_inf * E + P, eps_inf + dP
            elif model == 'langevin':
                x = sat_param * Ea
                L = np.where(x < 1e-4, x/3.0 - x**3/45.0 + 2*x**5/945.0, 1.0/np.tanh(x) - 1.0/x)
                dL = np.where(x < 1e-4, 1.0/3.0 - x**2/15.0 + 2*x**4/189.0, 1.0/x**2 - 1.0/np.sinh(x)**2)
                return eps_inf * E + chi0 * (3.0 / sat_param) * L * np.sign(E), eps_inf + chi0 * 3.0 * dL
            return E, np.ones_like(E)

        R_max = R_val + 14.0 / kap_val
        r_g = np.linspace(R_val, R_max, 400)
        def ode(r, y):
            ph, E = y
            D, dD = D_dD(E)
            f_val = kap_val**2 * (np.exp(zm * ph) - np.exp(-zp * ph)) / (zp + zm)
            return np.vstack([-E, -(f_val + (2.0 / r) * D) / dD])
        def bc(ya, yb):
            return np.array([ya[0] - phi0, yb[1] - (kap_val + 1.0 / R_max) * yb[0]])
        y0 = np.vstack([phi0*(R_val/r_g)*np.exp(-kap_val*(r_g-R_val)),
                        phi0*(R_val/r_g)*(kap_val+1.0/r_g)*np.exp(-kap_val*(r_g-R_val))])
        sol = solve_bvp(ode, bc, r_g, y0, tol=1e-10, max_nodes=20000)
        assert sol.success
        k_eff = sol.y[1] / sol.y[0] - 1.0 / sol.x
        return float(np.min(k_eff)), float(k_eff[0]), float(k_eff[-1])

    print("  [2b-valid] Pointwise 3D spherical screening-shortening where sgn(phi)*sum(z_i^3 c_i) <= 0 (phi_0=4, kap_D=1):")
    for label, model, sp, zp, zm in [
        ("1:1 linear_pb", 'linear_pb', 0.0, 1, 1),
        ("1:1 becker",    'becker',    2.0, 1, 1),
        ("1:1 langevin",  'langevin',  2.0, 1, 1),
        ("1:2 ctr-div pb",'linear_pb', 0.0, 1, 2),
        ("1:2 ctr-div bk",'becker',    2.0, 1, 2),
    ]:
        row = []
        for R_val in [0.2, 1.0, 10.0]:
            kmin, kR, _ = solve_sph_nl(R_val, model, sp, zp=zp, zm=zm, phi0=4.0)
            assert kmin >= 1.0 - 1e-7 and kR > 1.3
            row.append(f"R={R_val:4.1f}: min={kmin:.8f}, at_R={kR:.4f}")
        print(f"    {label:15s}: " + " | ".join(row))

    # Reviewer counterexample & exact universal Riccati lower bound for co-ion-dominant asymmetric salts:
    print("  [2b-asym counterexample] Co-ion-dominant asymmetric salts (z_co > z_ctr, phi > 0):")
    def k_pl_ratio(psi, zp, zm):
        val = (2.0 / (zp + zm)) * ((np.exp(zm * psi) - 1.0) / zm + (np.exp(-zp * psi) - 1.0) / zp)
        return np.sqrt(val) / psi
    def f_ratio(psi, zp, zm):
        return (np.exp(zm * psi) - np.exp(-zp * psi)) / ((zp + zm) * psi)

    for (zp, zm, name) in [(2, 1, "2:1 (div co-ion)"), (3, 1, "3:1 (triv co-ion)")]:
        rf = minimize_scalar(lambda p: f_ratio(p, zp, zm), bounds=(1e-4, 5.0), method='bounded', options={'xatol': 1e-12})
        rp = minimize_scalar(lambda p: k_pl_ratio(p, zp, zm), bounds=(1e-4, 5.0), method='bounded', options={'xatol': 1e-12})
        alpha_min = float(rf.fun); sq_a = np.sqrt(alpha_min)
        psi_f0 = brentq(lambda p: f_ratio(p, zp, zm) - 1.0, 0.1, 10.0, xtol=1e-12)
        psi_p0 = brentq(lambda p: k_pl_ratio(p, zp, zm) - 1.0, 0.1, 10.0, xtol=1e-12)
        kpl_1 = k_pl_ratio(1.0, zp, zm)
        if zp == 2:
            assert abs(kpl_1 - 0.925905) < 1e-5
        print(f"    {name}: f/(eps kD^2 phi) min alpha_min={alpha_min:.6f} (at psi={rf.x:.4f}, <1 on (0,{psi_f0:.4f})), "
              f"sqrt(alpha_min)={sq_a:.6f}")
        print(f"      Planar first integral: k_pl(psi=1)/kD={kpl_1:.6f}, min={rp.fun:.6f} (at psi={rp.x:.4f}, "
              f"max lam_eff/lam_D={1.0/rp.fun:.5f}, <1 on (0,{psi_p0:.4f}))")
        sph_parts = []
        for phi0 in [1.0, 4.0]:
            for R_val in [0.5, 2.0, 10.0]:
                wmin, wR, _ = solve_sph_nl(R_val, 'linear_pb', 0.0, zp=zp, zm=zm, phi0=phi0)
                assert sq_a - 1e-6 <= wmin < 1.0, f"Expected sqrt(alpha_min) <= wmin < 1, got {wmin}"
                sph_parts.append(f"(phi0={phi0:.0f},R={R_val:4.1f}):{wmin:.5f}")
        print("      3D spherical linear-diel min w/kD (all < 1 and >= sqrt(alpha_min)): " + " | ".join(sph_parts[:3]))
        print("                                                                         " + " | ".join(sph_parts[3:]))
        if zp == 2:
            wmin_bk, wR_bk, _ = solve_sph_nl(2.0, 'becker', 2.0, zp=2, zm=1, phi0=4.0)
            assert sq_a <= wmin_bk < 1.0
            print(f"      3D spherical Becker sat (gam=2, phi0=4, R=2.0): min w/kD={wmin_bk:.6f} < 1 (at_R={wR_bk:.4f})")

    # Adversarial multi-component mixed-salt check of the global PB Lemma (h'''(psi) > 0 beats higher odd moments!):
    # z = [+3, +1, -1, -2], c = [1, 6, 1, 4] has sum z_i c_i = 0, sum z_i^3 c_i = 0 EXACTLY, yet sum z_i^5 c_i = +120 != 0!
    psis_mc = np.geomspace(1e-6, 10.0, 1000)
    zs_mc = np.array([+3.0, +1.0, -1.0, -2.0]); cs_mc = np.array([1.0, 6.0, 1.0, 4.0])
    m2_mc = float(np.sum(zs_mc**2 * cs_mc))
    m3_mc = float(np.sum(zs_mc**3 * cs_mc))
    m5_mc = float(np.sum(zs_mc**5 * cs_mc))
    r_mc_p = -np.sum(zs_mc[:, None] * cs_mc[:, None] * np.exp(-zs_mc[:, None] * psis_mc[None, :]), axis=0) / (m2_mc * psis_mc)
    r_mc_m = -np.sum(zs_mc[:, None] * cs_mc[:, None] * np.exp(+zs_mc[:, None] * psis_mc[None, :]), axis=0) / (-m2_mc * psis_mc)
    assert abs(m3_mc) < 1e-12 and abs(m5_mc - 120.0) < 1e-12 and np.min(r_mc_p) >= 1.0 - 1e-10 and np.min(r_mc_m) >= 1.0 - 1e-10
    print(f"    [2b-lemma multi-salt] z=[+3,+1,-1,-2], c=[1,6,1,4]: sum(z^3 c)={m3_mc:.1f}, sum(z^5 c)={m5_mc:+.1f} => "
          f"min f/(eps kD^2 phi) = {np.min(r_mc_p):.6f} (psi>0), {np.min(r_mc_m):.6f} (psi<0) >= 1 globally")

    # ------------------------------------------------------------------
    # [2c] Exact local & nonlocal Lorentzian quartz-substrate reflection integral
    # ------------------------------------------------------------------
    psi_s = 2.0  # |zeta| ~ 51 mV (Wang et al. RoPP 2026 Fig. 2 caption: ~ -50 mV)
    rho_SiO2 = 1960.0; rho_w = 997.0; g_acc = 9.81
    R_m = 2.4e-6
    F_grav = (4.0 / 3.0) * np.pi * (R_m**3) * (rho_SiO2 - rho_w) * g_acc
    F_el_0 = (1.0 / 96e-9) * (R_nm / lB_nm) * (psi_s**2) * kBT_298
    h_lev_nm = lam_D * np.log(F_el_0 / F_grav)

    def U_sub_local(x_nm, hw_nm):
        r = 2.0 * R_nm + x_nm
        U_asymp = (R_nm**2 / lB_nm) * (psi_s**2) * (2.0 * eps_sub / (eps_w * kap**2)) * np.exp(-2.0 * kap * hw_nm) / (r**3)
        R_img = np.sqrt(r**2 + 4.0 * (R_nm + hw_nm)**2)
        I_img = np.exp(2.0 * kap * R_nm - kap * R_img) / R_img
        def g_loc(k):
            gam = np.sqrt(k**2 + kap**2)
            return (k / gam) * (2.0 * eps_sub * k / (eps_w * gam + eps_sub * k)) * np.exp(-2.0*(gam - kap)*R_nm - 2.0*gam*hw_nm)
        pts = np.concatenate([[0.0], jn_zeros(0, 100) / r])
        I_alg = 0.0
        for i in range(len(pts) - 1):
            val, _ = quad(lambda k: -g_loc(k) * j0(k * r), pts[i], pts[i+1], epsabs=1e-18, epsrel=1e-10)
            I_alg += val
            if i > 10 and abs(val) < 1e-14 * abs(I_alg):
                break
        pref = (R_nm**2 / lB_nm) * (psi_s**2)
        return pref * (I_img + I_alg), U_asymp

    def U_sub_nonlocal(x_nm, hw_nm, xi_nm):
        r = 2.0 * R_nm + x_nm
        A_q = eps_inf_w * xi_nm**2
        B_q = eps_w * (1.0 + kap**2 * xi_nm**2)
        C_q = eps_w * kap**2
        disc = np.sqrt(B_q**2 - 4.0 * A_q * C_q)
        s1 = (B_q - disc) / (2.0 * A_q); s2 = (B_q + disc) / (2.0 * A_q)
        kap1 = np.sqrt(s1)
        chi1 = (eps_w - eps_inf_w) / (1.0 - xi_nm**2 * s1)
        chi2 = (eps_w - eps_inf_w) / (1.0 - xi_nm**2 * s2)
        E_eff = eps_inf_w * (1.0 - chi1 / chi2)
        def g_nl(k):
            q1 = np.sqrt(k**2 + s1); q2 = np.sqrt(k**2 + s2)
            alpha = (chi1 * q1) / (chi2 * q2)
            one_m_r1 = (2.0 * eps_sub * k) / (E_eff * q1 + eps_sub * k * (1.0 - alpha))
            return (k / q1) * one_m_r1 * np.exp(-2.0*(q1 - kap1)*R_nm - 2.0*q1*hw_nm)
        R_img = np.sqrt(r**2 + 4.0 * (R_nm + hw_nm)**2)
        I_img = np.exp(2.0 * kap1 * R_nm - kap1 * R_img) / R_img
        pts = np.concatenate([[0.0], jn_zeros(0, 100) / r])
        I_alg = 0.0
        for i in range(len(pts) - 1):
            val, _ = quad(lambda k: -g_nl(k) * j0(k * r), pts[i], pts[i+1], epsabs=1e-18, epsrel=1e-10)
            I_alg += val
            if i > 10 and abs(val) < 1e-14 * abs(I_alg):
                break
        res_fac = eps_w * (1.0 - xi_nm**2 * s1) / (eps_inf_w * xi_nm**2 * (s2 - s1))
        pref = (R_nm**2 / lB_nm) * (psi_s**2) * res_fac
        return pref * (I_img + I_alg), E_eff

    print(f"  [2c] Quartz-substrate (eps_sub=3.8) bound at x=1.0 um (R=2.4 um, rho_SiO2=1960 kg/m^3, |psi_s|=2):")
    print(f"    F_grav={F_grav*1e12:.4f} pN, F_el(0)={F_el_0*1e12:.2f} pN => equilibrium levitation h_lev={h_lev_nm:.1f} nm")
    for hw in [50.0, 100.0, 200.0, h_lev_nm]:
        U_loc, U_as = U_sub_local(1000.0, hw)
        U_nl05, _ = U_sub_nonlocal(1000.0, hw, 0.5)
        U_nl10, _ = U_sub_nonlocal(1000.0, hw, 10.0)
        assert U_loc > 0.0 and U_nl05 > 0.0 and U_nl10 > 0.0
        if hw == 50.0:
            assert U_loc < 0.06
        if hw > 600.0:
            assert U_loc < 1e-6 and U_nl10 < 1e-6
        print(f"    h_w={hw:5.1f} nm: U_loc={U_loc:.3e} kBT (asymp={U_as:.3e}, ratio={U_loc/U_as:.4f}), "
              f"U_NL(0.5nm)={U_nl05:.3e}, U_NL(10nm)={U_nl10:.3e}")


# ==============================================================================
# PILLAR 3: Real Overscreening Water (Becker PRL 2025) + MGRFT Failure Anatomy
# & Stabilized Real-Water (eps_w=77) Inhomogeneous Dielectric-Decrement MGRFT
# ==============================================================================
def _cheb(N, L):
    j = np.arange(N + 1)
    xr = -np.cos(np.pi * j / N)
    z = 0.5 * L * (xr + 1.0)
    c = np.ones(N + 1); c[0] = 2.0; c[N] = 2.0
    c = c * ((-1.0) ** j)
    X = np.tile(xr, (N + 1, 1)).T
    dX = X - X.T
    D = (np.outer(c, 1.0 / c)) / (dX + np.eye(N + 1))
    D = D - np.diag(np.sum(D, axis=1))
    D1 = (2.0 / L) * D
    theta = np.pi * j / N
    w = np.zeros(N + 1); ii = np.arange(1, N); v = np.ones(N - 1)
    if N % 2 == 0:
        w[0] = 1.0 / (N**2 - 1.0); w[N] = w[0]
        for k in range(1, N // 2):
            v -= 2.0 * np.cos(2.0 * k * theta[ii]) / (4.0 * k**2 - 1.0)
        v -= np.cos(N * theta[ii]) / (N**2 - 1.0)
    else:
        w[0] = 1.0 / (N**2); w[N] = w[0]
        for k in range(1, (N - 1) // 2 + 1):
            v -= 2.0 * np.cos(2.0 * k * theta[ii]) / (4.0 * k**2 - 1.0)
    w[ii] = 2.0 * v / N
    w = 0.5 * L * w
    return z, D1, w

def solve_becker_2plate(h_A, c_M, sig_e_nm2, sigp_e_nm2, P0_e_nm2=0.5, N=80, init=None):
    """Chebyshev collocation solver for 1D confined Becker-Netz-Berthoumieux PRL 2025 water."""
    _, _, eps0_A, to_MPa, _ = thermal_units(300.0)
    K_w = 1.0 / 76.0; kl_w = -0.218; al_w = 0.012
    L = 0.5 * h_A
    z, D1, w = _cheb(N, L)
    D2 = D1 @ D1
    M = N + 1
    sig_s = (sig_e_nm2 / 100.0) / eps0_A
    sigp_s = (sigp_e_nm2 / 100.0) / eps0_A
    k02 = 2.0 * c_M * NA_A3 / eps0_A
    gam_s = 0.0 if (P0_e_nm2 is None or P0_e_nm2 <= 0) else K_w / (2.0 * ((P0_e_nm2 / 100.0) / eps0_A)**2)

    if init is None:
        phi_g = np.arcsinh(-sig_s / (k02 * L)) if k02 > 0 else 0.0
        u = np.concatenate([np.full(M, phi_g), -sigp_s * (1.0 - z / L), np.zeros(M)])
    else:
        u = init.copy()

    def res_jac(u_vec):
        phi = u_vec[:M]; p = u_vec[M:2*M]; q = u_vec[2*M:3*M]
        phi1 = D1 @ phi; phi2 = D2 @ phi
        p1 = D1 @ p; p2 = D2 @ p; q2 = D2 @ q
        phi_c = np.clip(phi, -30.0, 30.0)
        sp = np.sinh(phi_c); cp = np.cosh(phi_c)
        R1 = phi2 - p1 - k02 * sp
        R2 = phi1 + K_w * p + 2.0 * gam_s * p**3 - kl_w * q + al_w * q2
        R3 = q - p2
        J = np.zeros((3*M, 3*M))
        J[:M, :M] = D2 - np.diag(k02 * cp); J[:M, M:2*M] = -D1
        J[M:2*M, :M] = D1; J[M:2*M, M:2*M] = np.diag(K_w + 6.0 * gam_s * p**2)
        J[M:2*M, 2*M:] = -kl_w * np.eye(M) + al_w * D2
        J[2*M:, M:2*M] = -D2; J[2*M:, 2*M:] = np.eye(M)
        R1[0] = -phi1[0] + p[0] - sig_s; J[0, :] = 0.0; J[0, :M] = -D1[0, :]; J[0, M] = 1.0
        R2[0] = p[0] + sigp_s;           J[M, :] = 0.0; J[M, M] = 1.0
        R3[0] = p1[0];                   J[2*M, :] = 0.0; J[2*M, M:2*M] = D1[0, :]
        R1[N] = phi1[N]; J[N, :] = 0.0; J[N, :M] = D1[N, :]
        R2[N] = p[N];    J[2*M-1, :] = 0.0; J[2*M-1, 2*M-1] = 1.0
        R3[N] = q[N];    J[3*M-1, :] = 0.0; J[3*M-1, 3*M-1] = 1.0
        return np.concatenate([R1, R2, R3]), J

    for _ in range(100):
        R, J = res_jac(u)
        nr = float(np.max(np.abs(R)))
        if nr < 1e-11:
            break
        try:
            du = solve(J, -R)
        except np.linalg.LinAlgError:
            break
        m_phi = float(np.max(np.abs(du[:M])))
        step = min(1.0, 2.0 / m_phi) if m_phi > 2.0 else 1.0
        for _ in range(12):
            Rn, _ = res_jac(u + step * du)
            if np.max(np.abs(Rn)) < nr or step < 1e-3:
                u = u + step * du
                break
            step *= 0.5
        else:
            u = u + step * du
    R, _ = res_jac(u)
    res = float(np.max(np.abs(R)))
    phi = u[:M]; p = u[M:2*M]; q = u[2*M:3*M]
    phi1 = D1 @ phi; p1 = D1 @ p; q1 = D1 @ q
    integrand = (-0.5 * phi1**2 + p * phi1 - k02 * (np.cosh(phi) - 1.0)
                 + 0.5 * (K_w * p**2 + gam_s * p**4 + kl_w * p1**2 + al_w * q**2))
    Omega = 2.0 * eps0_A * (np.dot(w, integrand) + sig_s * phi[0])  # kBT / A^2
    Pi_OB_MPa = eps0_A * (k02 * (np.cosh(phi[N]) - 1.0) + 0.5 * kl_w * p1[N]**2 - al_w * p1[N] * q1[N]) * to_MPa
    I_max_M = c_M * float(np.max(np.cosh(phi)))
    return dict(Omega=Omega, Pi_OB=Pi_OB_MPa, res=res, c_max_M=I_max_M, u=u, z=z, phi=phi, P=p*eps0_A*100.0)

_GL16_X, _GL16_W = np.polynomial.legendre.leggauss(16)
_GL16_T = 0.5 * (_GL16_X + 1.0); _GL16_WT = 0.5 * _GL16_W

def _G_S(twoI, eps_arr, a):
    kap = np.sqrt(np.maximum(twoI, 0.0) / eps_arr)
    return (1.0 / (4.0 * np.pi * eps_arr)) * (1.0 / a - kap * erfcx(a * kap / np.sqrt(np.pi)))

def _f_S(I_arr, eps_arr, a):
    kap = np.sqrt(np.maximum(2.0 * I_arr, 0.0) / eps_arr)
    x = a * kap / np.sqrt(np.pi)
    t = np.outer(x, _GL16_T)
    integ = x * np.sum(_GL16_WT[None, :] * (t**2) * erfcx(t), axis=1)
    return I_arr / (4.0 * np.pi * eps_arr * a) - (np.sqrt(np.pi) / (4.0 * a**3)) * integ

def solve_mgrft_slit(h_A, sigma_Cm2, cb_M, zp, zm, a_A, eps_w=77.0, dK_c=0.0, T=300.0,
                     N_s=12, N_m=96, n_k=40, n_tau=8, use_var_diel=True):
    """Pulay-free, Anderson-accelerated confined 2-plate MGRFT with Becker eps(c_loc) decrement."""
    _, _, eps0_A, to_MPa, _ = thermal_units(T)
    sig_A2 = sigma_Cm2 / (E_SI * 1e20)
    v = (4.0 / 3.0) * np.pi * (a_A**3)
    K_w = 1.0 / (eps_w - 1.0)
    wp, wm = 0.5, 0.5

    def eps_deps(cp_a, cm_a):
        if dK_c == 0.0:
            return np.full_like(cp_a, eps0_A * eps_w, dtype=float), np.zeros_like(cp_a, dtype=float)
        ceff_M = (wp * cp_a + wm * cm_a) / NA_A3
        denom = K_w + dK_c * ceff_M
        return eps0_A * (1.0 + 1.0 / denom), eps0_A * (-dK_c / (denom**2) / NA_A3)

    cp_b = cb_M * NA_A3; cm_b = (zp / zm) * cp_b
    I_b = 0.5 * (zp**2 * cp_b + zm**2 * cm_b)
    eps_b, deps_b = [x[0] for x in eps_deps(np.array([cp_b]), np.array([cm_b]))]
    phi_b = (cp_b + cm_b) * v
    eta_b = -np.log(1.0 - phi_b) / v
    G_Sb = _G_S(2.0 * I_b, eps_b, a_A)
    f_Sb = _f_S(np.array([I_b]), np.array([eps_b]), a_A)[0]
    dfS_deps_b = -(I_b / eps_b) * G_Sb if use_var_diel else 0.0
    up_b = 0.5 * (zp**2) * G_Sb + dfS_deps_b * (wp * deps_b)
    um_b = 0.5 * (zm**2) * G_Sb + dfS_deps_b * (wm * deps_b)
    mup = np.log(cp_b * v) + up_b + v * eta_b
    mum = np.log(cm_b * v) + um_b + v * eta_b
    omega_b = -cp_b - cm_b - (1.0 - phi_b)/v + np.log(1.0 - phi_b)/v + f_Sb - cp_b * up_b - cm_b * um_b

    buf = 1.5 if h_A >= 2.0 * a_A + 3.5 else 0.45 * (h_A - 2.0 * a_A)
    N_b = max(16, N_m // 4); N_c = max(24, N_m - 2 * N_b)
    edges = np.concatenate([
        np.linspace(0.0, a_A, N_s + 1)[:-1],
        np.linspace(a_A, a_A + buf, N_b + 1)[:-1],
        np.linspace(a_A + buf, h_A - a_A - buf, N_c + 1)[:-1],
        np.linspace(h_A - a_A - buf, h_A - a_A, N_b + 1)[:-1],
        np.linspace(h_A - a_A, h_A, N_s + 1),
    ])
    dz = np.diff(edges); N = len(dz)
    ion_mask = np.zeros(N, dtype=bool); ion_mask[N_s:N - N_s] = True

    tk, wk = np.polynomial.legendre.leggauss(n_k)
    k_nodes = 0.35 * (1.0 + tk) / (1.0 - tk)
    k_weights = 0.35 * 2.0 / ((1.0 - tk)**2) * wk
    k_int_w = (k_nodes * np.exp(-(a_A**2) * (k_nodes**2) / np.pi) * k_weights) / (2.0 * np.pi)
    eps_w_ext = eps0_A * eps_w

    def calc_GL(eps_z, twoI_z):
        k2 = k_nodes**2
        o = -1.0 / (0.5 * dz[:-1] / eps_z[:-1] + 0.5 * dz[1:] / eps_z[1:])
        o_sum = np.zeros(N); o_sum[:-1] -= o; o_sum[1:] -= o
        z_L = 1.0 / (1.0 / (eps_w_ext * k_nodes) + 0.5 * dz[0] / eps_z[0])
        z_R = 1.0 / (1.0 / (eps_w_ext * k_nodes) + 0.5 * dz[-1] / eps_z[-1])
        d = o_sum[:, None] + dz[:, None] * (eps_z[:, None] * k2[None, :] + twoI_z[:, None])
        d[0, :] += z_L; d[-1, :] += z_R
        p = np.empty((N, n_k)); q = np.empty((N, n_k))
        p[0, :] = d[0, :]
        for i in range(1, N):
            p[i, :] = d[i, :] - (o[i-1]**2) / p[i-1, :]
        q[N-1, :] = d[N-1, :]
        for i in range(N-2, -1, -1):
            q[i, :] = d[i, :] - (o[i]**2) / q[i+1, :]
        G_diag = 1.0 / (p + q - d)
        d_u = 2.0 * eps_z[:, None] / dz[:, None] + dz[:, None] * (eps_z[:, None] * k2[None, :] + twoI_z[:, None])
        o_u = eps_z[:, None] / dz[:, None]
        G_S_k = 1.0 / np.sqrt(d_u**2 - 4.0 * o_u**2)
        return (G_diag - G_S_k) @ k_int_w

    def conc_log(psi_a, up_a, um_a):
        lp = mup - zp * psi_a - up_a; lm = mum + zm * psi_a - um_a
        ld = np.logaddexp(0.0, np.logaddexp(lp, lm))
        cp_v = np.where(ion_mask, np.exp(lp - ld), 0.0)
        cm_v = np.where(ion_mask, np.exp(lm - ld), 0.0)
        phis = np.where(ion_mask, np.exp(-ld), 1.0)
        lphis = np.where(ion_mask, -ld, 0.0)
        return cp_v / v, cm_v / v, phis, lphis, lp - ld, lm - ld

    def solve_pois(p0, eps_a, up_a, um_a):
        pc = p0.copy()
        gf = 1.0 / (0.5 * dz[:-1] / eps_a[:-1] + 0.5 * dz[1:] / eps_a[1:])
        gs = np.zeros(N); gs[:-1] += gf; gs[1:] += gf
        rhs = np.zeros(N); rhs[0] = sig_A2; rhs[-1] = sig_A2
        for _ in range(25):
            cpc, cmc, _, _, _, _ = conc_log(pc, up_a, um_a)
            rho = zp * cpc - zm * cmc
            drho = -(zp**2 * cpc * (1.0 - cpc*v) + zm**2 * cmc * (1.0 - cmc*v) + 2.0*zp*zm*cpc*cmc*v)
            res = gs * pc - dz * rho - rhs
            res[:-1] -= gf * pc[1:]; res[1:] -= gf * pc[:-1]
            if np.max(np.abs(res)) < 1e-13:
                break
            ab = np.zeros((3, N)); ab[0, 1:] = -gf; ab[1, :] = gs - dz * drho; ab[2, :-1] = -gf
            dp = solve_banded((1, 1), ab, -res)
            m = np.max(np.abs(dp))
            if m > 2.0:
                dp *= 2.0 / m
            pc += dp
        return pc

    psi = np.zeros(N)
    eps_z = np.full(N, eps0_A * eps_w)
    up_ex = np.full(N, up_b); um_ex = np.full(N, um_b)
    beta_mix = 0.15 if zp >= 3 else 0.25
    X_hist, F_hist = [], []
    conv_err = 1.0
    for it in range(250):
        psi_n = solve_pois(psi, eps_z, up_ex, um_ex)
        cp_n, cm_n, _, _, _, _ = conc_log(psi_n, up_ex, um_ex)
        I_n = 0.5 * (zp**2 * cp_n + zm**2 * cm_n)
        eps_n, deps_n = eps_deps(cp_n, cm_n)
        GL_n = calc_GL(eps_n, 2.0 * I_n)
        GS_n = _G_S(2.0 * I_n, eps_n, a_A)
        gf = 1.0 / (0.5 * dz[:-1] / eps_n[:-1] + 0.5 * dz[1:] / eps_n[1:])
        Ef = gf * (psi_n[1:] - psi_n[:-1]) / (0.5 * (eps_n[:-1] + eps_n[1:]))
        E2 = np.zeros(N)
        E2[1:-1] = 0.5 * (Ef[:-1]**2 + Ef[1:]**2)
        E2[0] = 0.5 * ((sig_A2 / eps_n[0])**2 + Ef[0]**2)
        E2[-1] = 0.5 * ((sig_A2 / eps_n[-1])**2 + Ef[-1]**2)
        u_eps = (-(I_n / eps_n) * GS_n - 0.5 * E2) * deps_n if (use_var_diel and dK_c > 0.0) else 0.0
        up_t = 0.5 * (zp**2) * (GS_n + GL_n) + wp * u_eps
        um_t = 0.5 * (zm**2) * (GS_n + GL_n) + wm * u_eps
        err = float(max(np.max(np.abs(up_t[ion_mask] - up_ex[ion_mask])),
                        np.max(np.abs(eps_n - eps_z)) / eps0_A))
        psi = psi_n
        if err < 1e-10:
            conv_err = err; up_ex, um_ex, eps_z = up_t, um_t, eps_n
            break
        xc = np.concatenate([up_ex, um_ex, eps_z / eps0_A])
        gc = np.concatenate([up_t, um_t, eps_n / eps0_A])
        fc = gc - xc
        X_hist.append(xc); F_hist.append(fc)
        if len(X_hist) > 6:
            X_hist.pop(0); F_hist.pop(0)
        if len(X_hist) >= 2 and it >= 3:
            dF = np.column_stack([F_hist[j+1] - F_hist[j] for j in range(len(F_hist)-1)])
            dX = np.column_stack([X_hist[j+1] - X_hist[j] for j in range(len(X_hist)-1)])
            try:
                gam_a = np.linalg.solve(dF.T @ dF + 1e-12 * np.eye(dF.shape[1]), dF.T @ fc)
                xn = (xc - dX @ gam_a) + beta_mix * (fc - dF @ gam_a)
            except np.linalg.LinAlgError:
                xn = xc + beta_mix * fc
        else:
            xn = xc + beta_mix * fc
        up_ex = xn[:N]; um_ex = xn[N:2*N]; eps_z = np.maximum(xn[2*N:], 1.5) * eps0_A
    else:
        conv_err = err

    cp, cm, phis, lphis, lcpv, lcmv = conc_log(psi, up_ex, um_ex)
    I_z = 0.5 * (zp**2 * cp + zm**2 * cm)
    eps_z, _ = eps_deps(cp, cm)
    gf = 1.0 / (0.5 * dz[:-1] / eps_z[:-1] + 0.5 * dz[1:] / eps_z[1:])
    rho = zp * cp - zm * cm
    W_el = -0.5 * np.sum(gf * (psi[1:] - psi[:-1])**2) + np.sum(dz * psi * rho) + sig_A2 * (psi[0] + psi[-1])
    ent = np.full(N, -1.0 / v)
    im = ion_mask
    ent[im] = cp[im]*(lcpv[im] - 1.0 - mup) + cm[im]*(lcmv[im] - 1.0 - mum) + (phis[im]/v)*(lphis[im] - 1.0)
    W_ent = np.sum(dz * ent)
    W_fS = np.sum(dz * _f_S(I_z, eps_z, a_A))
    tx, tw = np.polynomial.legendre.leggauss(n_tau)
    W_fL = sum(0.5 * wv * np.sum(dz * I_z * calc_GL(eps_z, (xv + 1.0) * I_z)) for xv, wv in zip(tx, tw))
    Om_ex = (W_el + W_ent + W_fS + W_fL) - h_A * omega_b
    return dict(Om_ex=Om_ex, conv_err=conv_err, eps_min=float(np.min(eps_z) / eps0_A),
                cp_max=float(np.max(cp) / NA_A3), to_MPa=to_MPa)

def mgrft_P_MPa(h_A, dh=0.05, **kw):
    rp = solve_mgrft_slit(h_A + dh, **kw)
    rm = solve_mgrft_slit(h_A - dh, **kw)
    return float(-(rp['Om_ex'] - rm['Om_ex']) / (2.0 * dh) * rp['to_MPa']), rp

def run_pillar3():
    print("\n" + "=" * 78)
    print("PILLAR 3: Becker PRL 2025 Overscreening Failure Anatomy & Real-Water MGRFT")
    print("=" * 78)
    _, _, eps0_A, to_MPa, _ = thermal_units(300.0)
    K_w = 1.0 / 76.0; kl_w = -0.218; al_w = 0.012; dK_c = 0.0028

    # 3A: Bulk overscreening band, point-ion c_cryst(0), mode-switching jump a_*, negative bare self-energy & spinodal
    r_p = (-kl_w + np.sqrt(kl_w**2 - 4*al_w*K_w)) / (2*al_w)
    r_m = (-kl_w - np.sqrt(kl_w**2 - 4*al_w*K_w)) / (2*al_w)
    q_lo, q_hi = np.sqrt(r_m), np.sqrt(r_p)
    q0 = np.sqrt(-kl_w / (2.0 * al_w))
    lam0 = 2.0 * np.pi / q0
    def f_cryst(q, a):
        eps_l = 1.0 + 1.0 / (K_w + kl_w * q**2 + al_w * q**4)
        return -eps_l * (q**2) * np.exp((a**2) * (q**2) / np.pi)
    def min_branches(a):
        rL = minimize_scalar(f_cryst, bounds=(q_lo + 1e-4, 1.8), args=(a,), method='bounded', options={'xatol': 1e-12})
        rH = minimize_scalar(f_cryst, bounds=(1.8, q_hi - 1e-4), args=(a,), method='bounded', options={'xatol': 1e-12})
        return rL.x, rL.fun, rH.x, rH.fun

    res0 = minimize_scalar(f_cryst, bounds=(q_lo + 1e-4, q_hi - 1e-4), args=(0.0,), method='bounded', options={'xatol': 1e-12})
    c_cryst_0 = (eps0_A * res0.fun) / (2.0 * NA_A3)
    assert abs(c_cryst_0 - 0.02530) < 1e-4

    a_star = brentq(lambda a: min_branches(a)[1] - min_branches(a)[3], 0.9, 1.3, xtol=1e-12)
    qL_s, fL_s, qH_s, _ = min_branches(a_star)
    c11_star = (eps0_A * fL_s) / (2.0 * NA_A3)
    assert abs(a_star - 1.089620) < 1e-5 and qH_s / qL_s > 3.8
    print(f"  [3A] Overscreening band: q in ({q_lo:.6f}, {q_hi:.6f}) A^-1, q_0={q0:.6f} A^-1 (lam_0={lam0:.4f} A), point-ion c_cryst(0)={c_cryst_0:.5f} M")
    print(f"       EXACT mode-switching radius: a_* = {a_star:.6f} A (q_low={qL_s:.5f} <-> q_high={qH_s:.5f} A^-1, c_cryst(1:1)={c11_star:.5f} M)")

    def G_os_bulk(twoI, a_A):
        def integ(q):
            el = 1.0 + 1.0 / (K_w + kl_w * q**2 + al_w * q**4)
            h2 = np.exp(-(a_A**2) * (q**2) / np.pi)
            return (q**2 * h2) / (eps0_A * el * q**2 + twoI * h2)
        val, _ = quad(integ, 0.0, max(12.0 / max(a_A, 0.5), 10.0), points=[q_lo, q0, q_hi], limit=200, epsrel=1e-9)
        return val / (2.0 * np.pi**2)

    print("       Bulk overscreening MGRFT crystallization c_cryst & thermodynamic spinodal c_spin:")
    for a_A in [1.5, 2.0, 2.5]:
        ql, fl, qh, fh = min_branches(a_A)
        fmin = min(fl, fh); qmin = ql if fl < fh else qh
        twoI_cryst = eps0_A * fmin
        G0 = G_os_bulk(0.0, a_A)
        assert G0 < 0.0
        v = (4.0 / 3.0) * np.pi * (a_A**3)
        spin_str = []
        for (zc, za) in [(1,1), (2,1), (3,1)]:
            c_cryst = twoI_cryst / (zc * (zc + za) * NA_A3)
            nu_p, nu_m = 1.0, zc / za
            efac = 0.5 * (nu_p * zc**2 + nu_m * za**2)
            def dmu_dlnc(c_M):
                dc = c_M * 1e-4
                out = []
                for c in [c_M - dc, c_M + dc]:
                    ctot = (nu_p + nu_m) * c * NA_A3
                    twoI = zc * (zc + za) * c * NA_A3
                    ent = nu_p*np.log(c*NA_A3*v) + nu_m*np.log(nu_m*c*NA_A3*v) - (nu_p+nu_m)*np.log(1.0 - ctot*v)
                    out.append(ent + efac * G_os_bulk(twoI, a_A))
                return (out[1] - out[0]) / (2.0 * 1e-4)
            cs_scan = np.geomspace(1e-4, 0.90 * c_cryst, 30)
            c_spin = None
            for i in range(len(cs_scan) - 1):
                if dmu_dlnc(cs_scan[i]) > 0.0 and dmu_dlnc(cs_scan[i+1]) < 0.0:
                    c_spin = brentq(dmu_dlnc, cs_scan[i], cs_scan[i+1], xtol=1e-7)
                    break
            assert c_spin is not None and c_spin < c_cryst
            spin_str.append(f"{zc}:{za} c_spin={c_spin:.5f}M < c_cryst={c_cryst:.4f}M")
        print(f"         a={a_A:.1f}A (q_c={qmin:.4f}, G_os(0)={G0:+.3f}<0): " + " | ".join(spin_str))

    # 3B: Confined 2-plate nonlinear Becker PRL 2025 water
    h_chk = 10.0; dh_chk = 1e-4
    r0 = solve_becker_2plate(h_chk, 1e-3, -0.02, -0.05, P0_e_nm2=0.5, N=80)
    rp = solve_becker_2plate(h_chk + dh_chk, 1e-3, -0.02, -0.05, P0_e_nm2=0.5, N=80, init=r0['u'])
    rm = solve_becker_2plate(h_chk - dh_chk, 1e-3, -0.02, -0.05, P0_e_nm2=0.5, N=80, init=r0['u'])
    Pi_th_b = -(rp['Omega'] - rm['Omega']) / (2.0 * dh_chk) * to_MPa
    rel_ob = abs(Pi_th_b - r0['Pi_OB']) / abs(r0['Pi_OB'])
    print(f"  [3B] Confined Becker PRL 2025 water (h=10A, 1mM, sig=-0.02, sig_p=-0.05, P0=0.5):")
    print(f"       Pi_thermo={Pi_th_b:+.8f} MPa, Pi_OB={r0['Pi_OB']:+.8f} MPa, rel={rel_ob:.2e}, res={r0['res']:.1e}")
    assert rel_ob < 1e-7 and r0['res'] < 1e-9

    init_u = None
    cryst_rows = []
    for sig in [-0.010, -0.020, -0.030, -0.040, -0.045, -0.050]:
        rb = solve_becker_2plate(20.0, 1e-3, sig, 0.0, P0_e_nm2=0.5, N=80, init=init_u)
        assert rb['res'] < 1e-9
        init_u = rb['u']
        cryst_rows.append(f"sig={sig:+.3f}:cmax={rb['c_max_M']:.4f}M,Pi={rb['Pi_OB']:+.4f}")
        if sig == -0.050:
            assert rb['Pi_OB'] < -0.05 and rb['c_max_M'] > 0.18
    print("       Interfacial crystallization (h=20A, 1mM, sig_p=0): " + " | ".join(cryst_rows[:3]))
    print("                                                         " + " | ".join(cryst_rows[3:]))

    r_n30 = solve_becker_2plate(30.0, 1e-3, 0.0, -0.05, P0_e_nm2=0.5, N=80)
    r_n52 = solve_becker_2plate(5.2,  1e-3, 0.0, -0.05, P0_e_nm2=0.5, N=80)
    dOm_n = (r_n52['Omega'] - r_n30['Omega']) * 100.0
    assert dOm_n < -0.003
    print(f"       Neutral polarized plates (sig=0, sig_p=-0.05, 1mM): dOmega(5.2A - 30A) = {dOm_n:+.5f} kBT/nm^2")

    # 3C: Stabilized Real-Water (eps_w=77) Becker Dielectric-Decrement MGRFT
    print("  [3C] Stabilized Real-Water (eps_w=77, T=300K) Becker Dielectric-Decrement MGRFT (dK_c=0.0028 M^-1):")
    for (zc, za, a_A) in [(1,1,1.5), (1,1,2.0), (2,1,1.5), (2,1,2.0), (3,1,2.0)]:
        v = (4.0 / 3.0) * np.pi * (a_A**3)
        nu_p, nu_m = 1.0, zc / za
        cs = np.geomspace(1e-4, 2.0, 60)
        mus = []; vcs = []
        for c in cs:
            ct = (nu_p + nu_m) * c * NA_A3
            if ct * v >= 0.85: break
            ceff = 0.5 * (nu_p + nu_m) * c
            denom = K_w + dK_c * ceff
            eps_c = eps0_A * (1.0 + 1.0 / denom)
            deps_c = eps0_A * (-dK_c / (denom**2) / NA_A3)
            I_c = 0.5 * zc * (zc + za) * c * NA_A3
            GS_c = _G_S(2.0 * I_c, eps_c, a_A)
            dfS_deps = -(I_c / eps_c) * GS_c
            up_c = 0.5 * zc**2 * GS_c + 0.5 * dfS_deps * deps_c
            um_c = 0.5 * za**2 * GS_c + 0.5 * dfS_deps * deps_c
            ent = nu_p*np.log(c*NA_A3*v) + nu_m*np.log(nu_m*c*NA_A3*v) - (nu_p+nu_m)*np.log(1.0 - ct*v)
            mus.append(ent + nu_p * up_c + nu_m * um_c)
            vcs.append(c)
        min_d = float(np.min(np.diff(mus) / np.diff(np.log(vcs))))
        assert min_d > 0.0, f"Bulk instability for {zc}:{za} a={a_A}"
    print("       Bulk stability check: ALL (1:1, 2:1 at a>=1.5A; 3:1 at a=2.0A) strictly spinodal-free up to 2.0 M at eps_w=77!")

    aw_11, _ = mgrft_P_MPa(8.0, sigma_Cm2=-0.15, cb_M=0.1, zp=1, zm=1, a_A=2.0, eps_w=78.5, dK_c=0.0, T=298.15)
    aw_21, _ = mgrft_P_MPa(10.0, sigma_Cm2=-0.15, cb_M=0.1, zp=2, zm=1, a_A=2.0, eps_w=78.5, dK_c=0.0, T=298.15)
    aw_31, _ = mgrft_P_MPa(7.0, sigma_Cm2=-0.15, cb_M=0.1, zp=3, zm=1, a_A=2.0, eps_w=78.5, dK_c=0.0, T=298.15)
    assert aw_11 > 10.0 and aw_21 < -0.8 and aw_31 < -4.0
    print(f"       Agrawal-Wang Fig2a benchmark (eps=78.5): 1:1(8A)={aw_11:+.3f}, 2:1(10A)={aw_21:+.3f}, 3:1(7A)={aw_31:+.3f} MPa")

    P_zero, _ = mgrft_P_MPa(20.0, sigma_Cm2=0.0, cb_M=0.1, zp=2, zm=1, a_A=2.0, eps_w=77.0, dK_c=dK_c, T=300.0)
    assert abs(P_zero) < 1e-2
    P_g1, _ = mgrft_P_MPa(6.0, sigma_Cm2=-0.15, cb_M=0.1, zp=2, zm=1, a_A=2.0, eps_w=77.0, dK_c=dK_c, T=300.0, N_s=10, N_m=64)
    P_g2, _ = mgrft_P_MPa(6.0, sigma_Cm2=-0.15, cb_M=0.1, zp=2, zm=1, a_A=2.0, eps_w=77.0, dK_c=dK_c, T=300.0, N_s=14, N_m=96)
    assert abs(P_g2 - P_g1) / abs(P_g2) < 0.02
    print(f"       Controls: P(sig=0,20A)={P_zero:+.5f} MPa | Grid conv (2:1,6A): (10,64)={P_g1:+.4f} vs (14,96)={P_g2:+.4f} MPa")

    for zp in [1, 2, 3]:
        print(f"       --- Real-Water {zp}:1 (eps_w=77, a=2.0A, sig=-0.15 C/m^2, c_b=0.1M) ---")
        for h in [6.0, 7.0, 8.0, 10.0, 12.0]:
            Pc, ic = mgrft_P_MPa(h, sigma_Cm2=-0.15, cb_M=0.1, zp=zp, zm=1, a_A=2.0, eps_w=77.0, dK_c=0.0, T=300.0)
            Pd, id_ = mgrft_P_MPa(h, sigma_Cm2=-0.15, cb_M=0.1, zp=zp, zm=1, a_A=2.0, eps_w=77.0, dK_c=dK_c, T=300.0)
            assert ic['conv_err'] < 1e-8 and id_['conv_err'] < 1e-7
            if zp == 1:
                assert Pc > 0.0 and Pd > 0.0
            if zp == 2 and h == 6.0:
                assert Pc > 5.0 and Pd < -3.0
            if zp == 3 and h == 6.0:
                assert Pd < -12.0 and Pd < 3.0 * Pc
            print(f"         h={h:4.1f}A | const-77: {Pc:+8.3f} MPa | Becker-dec: {Pd:+8.3f} MPa (eps_min={id_['eps_min']:4.1f}, err={id_['conv_err']:.0e})")


# ==============================================================================
# PILLAR 4: Microscopic Incompressible Bent 3-Site SPC/E Water + Mobile Ions DFT
# ==============================================================================
def _allowed_theta_left(d_L, C, c_a, s_a):
    B = s_a * C
    R = np.sqrt(c_a**2 + B**2)
    phi0 = np.arctan2(B, c_a)
    if d_L >= R:
        return [(0.0, np.pi)]
    al = np.arccos(-d_L / R)
    ints = []
    t1 = min(np.pi, al - phi0)
    if t1 > 0.0:
        ints.append((0.0, t1))
    t2 = 2.0 * np.pi - al - phi0
    if t2 < np.pi:
        ints.append((max(0.0, t2), np.pi))
    return ints

def solve_bent_spce(H_A, c_M, sig_e_nm2, N_wall=32, N_mid=64, Nth=20, Ng=8,
                    incompressible=True, invert_charges=False):
    """
    Breakpoint-aligned, branch-point-resolved planar DFT of rigid bent 3-site SPC/E water
    (r_OH=1.0 A, theta_HOH=109.47 deg, q_O=-0.8476e, q_H=+0.4238e, n_w=0.03333 A^-3)
    with local steric incompressibility and mobile 1:1 ions.
    Resolves BOTH the spatial breakpoint z = c_a*r_OH and the sqrt(gamma_* - gamma)
    branch point at R(gamma_*) = d_L for c_a < d_L < 1 via gamma = gamma_* - t^2.
    """
    _, _, eps0_A, to_MPa, mV_per_kBT = thermal_units(300.0)
    r_OH = 1.0
    c_a = 1.0 / np.sqrt(3.0)
    s_a = np.sqrt(2.0 / 3.0)
    q_O = +0.8476 if invert_charges else -0.8476
    q_H = -0.4238 if invert_charges else +0.4238
    n_w0 = 0.03333; v0 = 1.0 / n_w0

    n1 = N_wall // 2; n2 = N_wall - n1
    z = np.concatenate([
        np.linspace(0.0, c_a * r_OH, n1 + 1)[:-1],
        np.linspace(c_a * r_OH, r_OH, n2 + 1)[:-1],
        np.linspace(r_OH, H_A - r_OH, N_mid + 1)[:-1],
        np.linspace(H_A - r_OH, H_A - c_a * r_OH, n2 + 1)[:-1],
        np.linspace(H_A - c_a * r_OH, H_A, n1 + 1),
    ])
    Nz = len(z) - 1; dz = np.diff(z); zc = 0.5 * (z[:-1] + z[1:])
    g_raw, gw_raw = np.polynomial.legendre.leggauss(Ng)
    th_raw, thw_raw = np.polynomial.legendre.leggauss(Nth)

    def _gamma_quad(d_near):
        if c_a < d_near < 1.0:
            C_star = np.sqrt((d_near**2 - c_a**2) / (s_a**2))
            g_star = np.arccos(np.clip(C_star, 0.0, 1.0))
            t_max = np.sqrt(g_star)
            t_nodes = 0.5 * t_max * (g_raw + 1.0)
            g1 = g_star - t_nodes**2
            w1 = (2.0 / np.pi) * (2.0 * t_nodes) * (0.5 * t_max * gw_raw)
            g2 = 0.5 * (0.5 * np.pi - g_star) * (g_raw + 1.0) + g_star
            w2 = (2.0 / np.pi) * 0.5 * (0.5 * np.pi - g_star) * gw_raw
            return np.cos(np.concatenate([g1, g2])), np.concatenate([w1, w2])
        return np.cos(0.25 * np.pi * (g_raw + 1.0)), 0.5 * gw_raw

    cell_dzH1, cell_dzH2, cell_W = [], [], []
    cell_i1, cell_f10, cell_f11 = [], [], []
    cell_i2, cell_f20, cell_f21 = [], [], []
    for c_idx in range(Nz):
        z0 = zc[c_idx]; dL = z0 / r_OH; dR = (H_A - z0) / r_OH
        d_near = dL if dL < 1.0 + 1e-12 else (dR if dR < 1.0 + 1e-12 else 2.0)
        Cs, Wgs = _gamma_quad(d_near)
        h1s, h2s, ws = [], [], []
        for Cg, wg in zip(Cs, Wgs):
            if dL < 1.0 + 1e-12:
                ints = _allowed_theta_left(dL, Cg, c_a, s_a)
            elif dR < 1.0 + 1e-12:
                ints = [(np.pi - b, np.pi - a) for (a, b) in reversed(_allowed_theta_left(dR, Cg, c_a, s_a))]
            else:
                ints = [(0.0, np.pi)]
            for (ta, tb) in ints:
                half = 0.5 * (tb - ta); mid = 0.5 * (ta + tb)
                ths = mid + half * th_raw
                w_th = 0.5 * np.sin(ths) * half * thw_raw * wg
                u_c, s_t = np.cos(ths), np.sin(ths)
                h1s.append(r_OH * (c_a * u_c + s_a * s_t * Cg))
                h2s.append(r_OH * (c_a * u_c - s_a * s_t * Cg))
                ws.append(w_th)
        h1 = np.concatenate(h1s); h2 = np.concatenate(h2s); W = np.concatenate(ws)
        z1 = np.clip(z0 + h1, 0.0, H_A); z2 = np.clip(z0 + h2, 0.0, H_A)
        i1 = np.clip(np.searchsorted(z, z1, side='right') - 1, 0, Nz - 1)
        f11 = (z1 - z[i1]) / dz[i1]
        i2 = np.clip(np.searchsorted(z, z2, side='right') - 1, 0, Nz - 1)
        f21 = (z2 - z[i2]) / dz[i2]
        cell_dzH1.append(h1); cell_dzH2.append(h2); cell_W.append(W)
        cell_i1.append(i1); cell_f10.append(1.0 - f11); cell_f11.append(f11)
        cell_i2.append(i2); cell_f20.append(1.0 - f21); cell_f21.append(f21)

    c_b = c_M * NA_A3
    x_ion = c_b * v0; w_w = 1.0 - 2.0 * x_ion
    sig_A2 = sig_e_nm2 / 100.0
    K_lap = np.zeros((Nz + 1, Nz + 1))
    for i in range(Nz):
        ke = eps0_A / dz[i]
        K_lap[i, i] += ke; K_lap[i+1, i+1] += ke
        K_lap[i, i+1] -= ke; K_lap[i+1, i] -= ke

    def eval_all(phi):
        Om = -0.5 * (phi @ (K_lap @ phi)) + sig_A2 * (phi[0] + phi[Nz])
        g = -(K_lap @ phi)
        g[0] += sig_A2; g[Nz] += sig_A2
        H_mat = -K_lap.copy()
        phi_O = 0.5 * (phi[:-1] + phi[1:])
        for c in range(Nz):
            i1, f10, f11 = cell_i1[c], cell_f10[c], cell_f11[c]
            i2, f20, f21 = cell_i2[c], cell_f20[c], cell_f21[c]
            W = cell_W[c]
            p1 = f10 * phi[i1] + f11 * phi[i1 + 1]
            p2 = f20 * phi[i2] + f21 * phi[i2 + 1]
            U = q_O * phi_O[c] + q_H * p1 + q_H * p2
            eU = np.exp(-U) * W
            Iw = float(np.sum(eU))
            if incompressible:
                ch = np.cosh(phi_O[c]); sh = np.sinh(phi_O[c])
                D = w_w * Iw + 2.0 * x_ion * ch
                Om -= (dz[c] / v0) * np.log(D)
                fac_w = (dz[c] / v0) * (w_w / D)
                fac_i = (dz[c] / v0) * (2.0 * x_ion / D)
                a = np.zeros(Nz + 1)
                a[c] += 0.5 * (-q_O * w_w * Iw + 2.0 * x_ion * sh) / D
                a[c+1] += 0.5 * (-q_O * w_w * Iw + 2.0 * x_ion * sh) / D
                np.add.at(a, i1, (-q_H * w_w / D) * eU * f10)
                np.add.at(a, i1 + 1, (-q_H * w_w / D) * eU * f11)
                np.add.at(a, i2, (-q_H * w_w / D) * eU * f20)
                np.add.at(a, i2 + 1, (-q_H * w_w / D) * eU * f21)
                g -= (dz[c] / v0) * a
                H_mat += (dz[c] / v0) * np.outer(a, a)
                ion2 = fac_i * ch * 0.25
                H_mat[c, c] -= ion2; H_mat[c, c+1] -= ion2
                H_mat[c+1, c] -= ion2; H_mat[c+1, c+1] -= ion2
                w_m = fac_w * eU
            else:
                Om -= dz[c] * (n_w0 * (Iw - 1.0) + 2.0 * c_b * (np.cosh(phi_O[c]) - 1.0))
                sh_i = dz[c] * 2.0 * c_b * np.sinh(phi_O[c])
                ch_i = dz[c] * 2.0 * c_b * np.cosh(phi_O[c])
                g[c] -= 0.5 * sh_i; g[c+1] -= 0.5 * sh_i
                H_mat[c, c] -= 0.25 * ch_i; H_mat[c, c+1] -= 0.25 * ch_i
                H_mat[c+1, c] -= 0.25 * ch_i; H_mat[c+1, c+1] -= 0.25 * ch_i
                w_m = dz[c] * n_w0 * eU
                g[c] += 0.5 * q_O * np.sum(w_m); g[c+1] += 0.5 * q_O * np.sum(w_m)
                np.add.at(g, i1, q_H * w_m * f10); np.add.at(g, i1 + 1, q_H * w_m * f11)
                np.add.at(g, i2, q_H * w_m * f20); np.add.at(g, i2 + 1, q_H * w_m * f21)

            idx6 = np.column_stack([np.full(len(W), c), np.full(len(W), c+1), i1, i1+1, i2, i2+1])
            val6 = np.column_stack([np.full(len(W), 0.5*q_O), np.full(len(W), 0.5*q_O),
                                    q_H*f10, q_H*f11, q_H*f20, q_H*f21])
            for a_i in range(6):
                ia = idx6[:, a_i]; wa = w_m * val6[:, a_i]
                for b_i in range(6):
                    np.add.at(H_mat, (ia, idx6[:, b_i]), -(wa * val6[:, b_i]))
        return Om, g, H_mat

    phi = np.zeros(Nz + 1)
    for _ in range(30):
        Om, g, Hm = eval_all(phi)
        if np.max(np.abs(g)) < 1e-13:
            break
        dp = solve(Hm, -g)
        step = 1.0
        while step > 1e-4:
            Om_n, _, _ = eval_all(phi + step * dp)
            if Om_n >= Om - 1e-14:
                phi = phi + step * dp
                break
            step *= 0.5
        else:
            phi = phi + step * dp
    Om, g, _ = eval_all(phi)

    zm = 0.5 * H_A; dphi_dz = np.diff(phi) / dz; phi_O = 0.5 * (phi[:-1] + phi[1:])
    cm_idx = Nz // 2; phi_m = phi[cm_idx]
    # Fine vectorized post-processing angular grid to suppress step-function aliasing in Pi_bond
    Nu_ik, Ng_ik = 96, 48
    u_ik = np.linspace(-1.0 + 1.0 / Nu_ik, 1.0 - 1.0 / Nu_ik, Nu_ik)
    s_ik = np.sqrt(1.0 - u_ik**2)
    C_ik = np.cos(np.linspace(0.5 / Ng_ik, 1.0 - 0.5 / Ng_ik, Ng_ik) * (0.5 * np.pi))
    H1_ik = r_OH * (c_a * u_ik[:, None] + s_a * s_ik[:, None] * C_ik[None, :])
    H2_ik = r_OH * (c_a * u_ik[:, None] - s_a * s_ik[:, None] * C_ik[None, :])
    w_ik = 1.0 / (Nu_ik * Ng_ik)
    p1m = np.interp(zm + H1_ik, z, phi); p2m = np.interp(zm + H2_ik, z, phi)
    Iwm = float(np.sum(np.exp(-(q_O * phi_m + q_H * p1m + q_H * p2m))) * w_ik)
    Pi_id = (1.0 / v0) * np.log(w_w * Iwm + 2.0 * x_ion * np.cosh(phi_m)) if incompressible else (n_w0*(Iwm - 1.0) + 2.0*c_b*(np.cosh(phi_m) - 1.0))
    Pi_bond = 0.0
    for c in range(Nz):
        z0 = zc[c]
        if abs(z0 - zm) >= r_OH:
            continue
        z1c = z0 + H1_ik; z2c = z0 + H2_ik
        alw = (z1c >= 0.0) & (z1c <= H_A) & (z2c >= 0.0) & (z2c <= H_A)
        z1a = z1c[alw]; z2a = z2c[alw]
        p1 = np.interp(z1a, z, phi); p2 = np.interp(z2a, z, phi)
        eU = np.exp(-(q_O * phi_O[c] + q_H * p1 + q_H * p2)) * w_ik
        w_dens = (w_w / (v0 * (w_w * float(np.sum(eU)) + 2.0 * x_ion * np.cosh(phi_O[c])))) * eU if incompressible else n_w0 * eU
        c1 = (z0 - zm) * (z1a - zm) < 0.0
        c2 = (z0 - zm) * (z2a - zm) < 0.0
        if np.any(c1):
            i1 = np.clip(np.searchsorted(z, z1a[c1], side='right') - 1, 0, Nz - 1)
            Pi_bond += dz[c] * float(np.sum(w_dens[c1] * np.sign(z1a[c1] - z0) * q_H * dphi_dz[i1]))
        if np.any(c2):
            i2 = np.clip(np.searchsorted(z, z2a[c2], side='right') - 1, 0, Nz - 1)
            Pi_bond += dz[c] * float(np.sum(w_dens[c2] * np.sign(z2a[c2] - z0) * q_H * dphi_dz[i2]))
    return dict(Omega=Om, Pi_IK=float((Pi_id + Pi_bond) * to_MPa), res=float(np.max(np.abs(g))),
                phi_w_mV=float(phi[0] * mV_per_kBT), phi_m_mV=float(phi_m * mV_per_kBT), to_MPa=to_MPa)

def run_pillar4():
    print("\n" + "=" * 78)
    print("PILLAR 4: Microscopic Incompressible Bent 3-Site SPC/E Water + Mobile Ions DFT")
    print("=" * 78)
    print("  [4a] Neutral-wall potential drop (phi_wall - phi_mid) at H=12 A, sig=0 (ZERO ad-hoc wall potential):")
    for inc in [False, True]:
        vals = []
        for cb in [1e-4, 1e-2, 0.1]:
            r = solve_bent_spce(12.0, cb, 0.0, N_wall=32, N_mid=96, Nth=20, Ng=8, incompressible=inc)
            assert r['res'] < 1e-11
            dphi = r['phi_w_mV'] - r['phi_m_mV']
            if not inc:
                assert dphi > +25.0
            else:
                assert dphi < -16.0
            vals.append(f"c={cb:6.4f}M:{dphi:+.3f} mV")
        print(f"    incompressible={str(inc):5s}: " + " | ".join(vals))

    print("  [4b] Grid convergence & thermodynamic vs Irving-Kirkwood stress check (H=3.0A, sig=-0.10, c=0.1M):")
    diffs = []
    for (nw, nm, nth, ng) in [(20, 40, 16, 6), (32, 64, 20, 8), (48, 96, 24, 10)]:
        r0 = solve_bent_spce(3.0, 0.1, -0.10, N_wall=nw, N_mid=nm, Nth=nth, Ng=ng)
        rp = solve_bent_spce(3.002, 0.1, -0.10, N_wall=nw, N_mid=nm, Nth=nth, Ng=ng)
        rm = solve_bent_spce(2.998, 0.1, -0.10, N_wall=nw, N_mid=nm, Nth=nth, Ng=ng)
        P_th = -(rp['Omega'] - rm['Omega']) / 0.004 * r0['to_MPa']
        diff = abs(P_th - r0['Pi_IK']); diffs.append(diff)
        print(f"    (nw={nw:2d},nm={nm:2d},Nth={nth:2d},Ng={ng:2d}): Pi_th={P_th:+.4f}, Pi_IK={r0['Pi_IK']:+.4f} MPa, diff={diff:.2e}, res={r0['res']:.1e}")
    assert diffs[-1] < 0.01 and diffs[-1] < diffs[1] < diffs[0]

    r_wm = solve_bent_spce(2.5, 0.1, -0.10, N_wall=32, N_mid=48, Nth=20, Ng=8, invert_charges=False)
    r_wp = solve_bent_spce(2.5, 0.1, +0.10, N_wall=32, N_mid=48, Nth=20, Ng=8, invert_charges=False)
    r_ip = solve_bent_spce(2.5, 0.1, +0.10, N_wall=32, N_mid=48, Nth=20, Ng=8, invert_charges=True)
    r_im = solve_bent_spce(2.5, 0.1, -0.10, N_wall=32, N_mid=48, Nth=20, Ng=8, invert_charges=True)
    anti_err = max(abs(r_wm['Pi_IK'] - r_ip['Pi_IK']), abs(r_wp['Pi_IK'] - r_im['Pi_IK']))
    assert r_wm['Pi_IK'] < -0.3 and r_wp['Pi_IK'] > +0.6 and anti_err < 1e-12
    print("  [4c] Alcohol-inverted dipole control (H=2.5A, c=0.1M):")
    print(f"    Water:    Pi(-0.10)={r_wm['Pi_IK']:+.4f} MPa, Pi(+0.10)={r_wp['Pi_IK']:+.4f} MPa")
    print(f"    Inverted: Pi(+0.10)={r_ip['Pi_IK']:+.4f} MPa, Pi(-0.10)={r_im['Pi_IK']:+.4f} MPa | antisym err={anti_err:.2e}")

    print("  [4d] Separation scan Pi_IK(H) [MPa] & dOmega(H) [kBT/nm^2 vs H=12A] at c_b=0.1M (incompressible SPC/E):")
    Hs = [2.1, 2.25, 2.5, 2.75, 3.0, 3.5, 4.0, 5.0, 7.0, 10.0]
    barriers = {}
    for sig in [0.0, -0.10, +0.10, -0.30, +0.30]:
        r_ref = solve_bent_spce(12.0, 0.1, sig, N_wall=32, N_mid=96, Nth=20, Ng=8)
        rows = []; dOms = []; Ps = []
        for H in Hs:
            nm = max(48, int(round(8 * (H - 2.0))) * 2)
            r = solve_bent_spce(H, 0.1, sig, N_wall=32, N_mid=nm, Nth=20, Ng=8)
            dOm = (r['Omega'] - r_ref['Omega']) * 100.0
            dOms.append(dOm); Ps.append(r['Pi_IK'])
            rows.append(f"{H:4.1f}A:{r['Pi_IK']:+6.2f}({dOm:+.3f})")
        barriers[sig] = max(dOms)
        if sig == 0.0:
            assert min(Ps) < -3.0 and min(dOms) < -0.01
        if abs(sig) == 0.30:
            assert all(p > 0.0 for p in Ps)
        print(f"    sig={sig:+.2f}: " + " | ".join(rows[:5]))
        print("              " + " | ".join(rows[5:]))
    assert barriers[+0.10] / barriers[-0.10] > 3.5
    print(f"    Peak barrier ratio (+0.10 vs -0.10 e/nm^2): {barriers[+0.10]:.4f} / {barriers[-0.10]:.4f} = {barriers[+0.10]/barriers[-0.10]:.2f}x")


if __name__ == "__main__":
    t0 = time.time()
    run_pillar1()
    run_pillar2()
    run_pillar3()
    run_pillar4()
    print("\n" + "=" * 78)
    print(f"ALL PC-000546 VERIFICATION CHECKS & ASSERTIONS PASSED in {time.time() - t0:.2f} s")
    print("=" * 78)
