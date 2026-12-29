#!/usr/bin/env python3
"""
Self-contained numerical verification script for Physics Commons PC-000546 (PC-546):
  "When do like-charged surfaces and colloids attract in water?"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network calls.
No external file dependencies (100% self-contained). Expected runtime: ~60-90 s.
"""

import math
import time
import numpy as np
from scipy.integrate import quad, solve_bvp
from scipy.linalg import solve, solve_banded
from scipy.optimize import brentq, minimize_scalar
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.special import erfcx, j0, jn_zeros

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

    # Sign-asymmetry & control checks (positive colloid charge +0.8, no regulation, linear gam=0):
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

    # Corollary 1a: Exact Transverse-Curl Stiffness Breakdown (Becker et al. PRL 2025 water)
    # Free energy for parallel polarization P_x(z) with P_x(0)=P_x(h)=P_par0:
    #   Omega_perp(h) = (1/(2 eps0)) int_0^h [ K P_x^2 + kappa_t (P_x')^2 ] dz
    #   Euler-Lagrange: P_x'' = P_x / lambda_t^2, lambda_t = sqrt(kappa_t / K)
    #   Solution: P_x(z) = P_par0 * cosh((z - h/2)/lambda_t) / cosh(h/(2 lambda_t))
    #   Exact energy: Omega_perp(h) = (K lambda_t / eps0) P_par0^2 tanh(h/(2 lambda_t))
    #   Exact disjoining pressure: Pi_perp(h) = -dOmega_perp/dh = -(K/(2 eps0)) P_par0^2 sech^2(h/(2 lambda_t)) < 0!
    K_w = 1.0 / 76.0
    kappa_t_A2 = 0.013  # Becker et al. PRL 2025 Fig. 1 caption
    lam_t_A = np.sqrt(kappa_t_A2 / K_w)
    P_par0_SI = 0.10 * E_SI * 1e18  # 0.10 e/nm^2 in C/m^2
    Pi_contact_MPa = -(K_w / (2.0 * EPS0_SI)) * (P_par0_SI**2) * 1e-6

    # Independent finite-difference variational verification of Pi_perp(h) at h=3 A:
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
# PILLAR 2: Theorem 2a (3D Multipole & Surface-Halo Exterior Bound),
# Theorem 2b (Nonlinear Screening-Shortening Comparison Principle),
# Corollary 2c (Local & Nonlocal Quartz-Substrate Bound)
# ==============================================================================
def run_pillar2():
    print("\n" + "=" * 78)
    print("PILLAR 2: Exterior Decay Bounds, Nonlinear Screening Shortening & Quartz Wall")
    print("=" * 78)
    # 2a: Exact 3D spherical multipole decay inequality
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
    print("  [2a] 3D spherical multipole kap_eff/kap and planar-DA upper bound (R=2.4 um, lam_D=96 nm):")
    for x_nm in [500.0, 1000.0, 2000.0, 4000.0]:
        r_nm = 2.0 * R_nm + x_nm
        kr = kap * r_nm
        ratios = [mult_ratio(ell, kr) for ell in [0, 1, 2, 5, 10]]
        assert ratios[0] == 1.0 and all(ratios[i] > 1.0 for i in range(1, len(ratios)))
        lam_da = 1.0 / (kap - 1.0 / r_nm)
        assert lam_da < 98.0
        print(f"    x={x_nm:4.0f} nm (r={r_nm:4.0f} nm): l=[0,1,2,5,10] -> "
              + ", ".join(f"{v:.6f}" for v in ratios) + f" | DA max lam_2 = {lam_da:.2f} nm")

    # 2b: Pointwise Nonlinear Screening-Shortening Comparison Principle (3D spherical BVP)
    eps_inf = 0.1; chi0 = 0.9; K_d = 1.0 / chi0
    def solve_sph_nl(R_val, model, sat_param, phi0=4.0, kap_val=1.0):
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

        R_max = R_val + 12.0 / kap_val
        r_g = np.linspace(R_val, R_max, 300)
        def ode(r, y):
            ph, E = y
            D, dD = D_dD(E)
            return np.vstack([-E, -(kap_val**2 * np.sinh(ph) + (2.0 / r) * D) / dD])
        def bc(ya, yb):
            return np.array([ya[0] - phi0, yb[1] - (kap_val + 1.0 / R_max) * yb[0]])
        y0 = np.vstack([phi0*(R_val/r_g)*np.exp(-kap_val*(r_g-R_val)),
                        phi0*(R_val/r_g)*(kap_val+1.0/r_g)*np.exp(-kap_val*(r_g-R_val))])
        sol = solve_bvp(ode, bc, r_g, y0, tol=1e-10, max_nodes=20000)
        assert sol.success
        k_eff = sol.y[1] / sol.y[0] - 1.0 / sol.x
        return float(np.min(k_eff)), float(k_eff[0]), float(k_eff[-1])

    print("  [2b] Pointwise 3D spherical nonlinear screening-shortening (phi_0=4, kap=1):")
    for model, sp in [('linear_pb', 0.0), ('becker', 2.0), ('langevin', 2.0)]:
        row = []
        for R_val in [0.2, 1.0, 10.0]:
            kmin, kR, kfar = solve_sph_nl(R_val, model, sp)
            assert kmin >= 1.0 - 1e-7 and kR > 1.3
            row.append(f"R={R_val:4.1f}: min={kmin:.8f}, at_R={kR:.4f}")
        print(f"    {model:9s}: " + " | ".join(row))

    # 2c: Exact local & nonlocal Lorentzian quartz-substrate reflection integral
    # Parameters from opened sources:
    #   eps_w = 77.0 (Becker PRL 2025), eps_sub = 3.8 (fused silica, PMC12943498 / doi:10.3390/mi17020219),
    #   rho_SiO2 = 1960 kg/m^3 (Bangs Laboratories TechNote 101, p. 2), R = 2.4 um, lam_D = 96 nm (Wang RoPP 2026)
    kBT_298, lB_vac_298, _, _, _ = thermal_units(298.15)
    eps_w = 77.0; eps_inf_w = 5.0; eps_sub = 3.8
    lB_nm = (lB_vac_298 / eps_w) / 10.0  # ~0.727 nm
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
        U_nl10, E10 = U_sub_nonlocal(1000.0, hw, 10.0)
        assert U_loc > 0.0 and U_nl05 > 0.0 and U_nl10 > 0.0  # Strictly repulsive!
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
        # Wall z=0 (idx 0): -phi'+p = sig_s, p = -sigp_s, p'=0 (clamped)
        R1[0] = -phi1[0] + p[0] - sig_s; J[0, :] = 0.0; J[0, :M] = -D1[0, :]; J[0, M] = 1.0
        R2[0] = p[0] + sigp_s;           J[M, :] = 0.0; J[M, M] = 1.0
        R3[0] = p1[0];                   J[2*M, :] = 0.0; J[2*M, M:2*M] = D1[0, :]
        # Midplane z=L (idx N): phi'=0, p=0, q=0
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
    # Exact Ostrogradsky-Beltrami midplane stress at z=L (idx N: p=0, phi'=0, q=0):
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

    # 3A: Bulk overscreening band, mode-switching jump a_*, negative bare self-energy & spinodal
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

    a_star = brentq(lambda a: min_branches(a)[1] - min_branches(a)[3], 0.9, 1.3, xtol=1e-12)
    qL_s, fL_s, qH_s, _ = min_branches(a_star)
    c11_star = (eps0_A * fL_s) / (2.0 * NA_A3)
    assert abs(a_star - 1.089620) < 1e-5 and qH_s / qL_s > 3.8
    print(f"  [3A] Overscreening band: q in ({q_lo:.6f}, {q_hi:.6f}) A^-1, q_0={q0:.6f} A^-1 (lam_0={lam0:.4f} A)")
    print(f"       EXACT mode-switching radius: a_* = {a_star:.6f} A (q_low={qL_s:.5f} <-> q_high={qH_s:.5f} A^-1, c_cryst(1:1)={c11_star:.5f} M)")

    # Bulk MGRFT spinodal & negative bare self-energy G_os(0) in overscreening water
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
            # Find spinodal where d(mu_salt)/d(ln c) = 0 below c_cryst!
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

    # 3B: Confined 2-plate nonlinear Becker PRL 2025 water (thermo vs Ostrogradsky-Beltrami + crystallization)
    h_chk = 10.0; dh_chk = 1e-4
    r0 = solve_becker_2plate(h_chk, 1e-3, -0.02, -0.05, P0_e_nm2=0.5, N=80)
    rp = solve_becker_2plate(h_chk + dh_chk, 1e-3, -0.02, -0.05, P0_e_nm2=0.5, N=80, init=r0['u'])
    rm = solve_becker_2plate(h_chk - dh_chk, 1e-3, -0.02, -0.05, P0_e_nm2=0.5, N=80, init=r0['u'])
    Pi_th_b = -(rp['Omega'] - rm['Omega']) / (2.0 * dh_chk) * to_MPa
    rel_ob = abs(Pi_th_b - r0['Pi_OB']) / abs(r0['Pi_OB'])
    print(f"  [3B] Confined Becker PRL 2025 water (h=10A, 1mM, sig=-0.02, sig_p=-0.05, P0=0.5):")
    print(f"       Pi_thermo={Pi_th_b:+.8f} MPa, Pi_OB={r0['Pi_OB']:+.8f} MPa, rel={rel_ob:.2e}, res={r0['res']:.1e}")
    assert rel_ob < 1e-7 and r0['res'] < 1e-9
    # Interfacial crystallization continuation at h=20 A, 1 mM, sig_p=0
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
    # Neutral vs charged free-energy minimum at 1 mM, sig_p=-0.05 e/nm^2:
    r_n30 = solve_becker_2plate(30.0, 1e-3, 0.0, -0.05, P0_e_nm2=0.5, N=80)
    r_n52 = solve_becker_2plate(5.2,  1e-3, 0.0, -0.05, P0_e_nm2=0.5, N=80)
    dOm_n = (r_n52['Omega'] - r_n30['Omega']) * 100.0  # kBT/nm^2
    assert dOm_n < -0.003
    print(f"       Neutral polarized plates (sig=0, sig_p=-0.05, 1mM): dOmega(5.2A - 30A) = {dOm_n:+.5f} kBT/nm^2")

    # 3C: Stabilized Real-Water (eps_w=77) Becker Dielectric-Decrement MGRFT
    print("  [3C] Stabilized Real-Water (eps_w=77, T=300K) Becker Dielectric-Decrement MGRFT (dK_c=0.0028 M^-1):")
    # 1) Bulk spinodal-free proof up to 2.0 M (using exact variational chemical potential!)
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

    # 2) Agrawal-Wang 2306.10137 Fig. 2a benchmark (eps=78.5, T=298.15K, a=2.0A, sig=-0.15 C/m^2, c_b=0.1M)
    aw_11, _ = mgrft_P_MPa(8.0, sigma_Cm2=-0.15, cb_M=0.1, zp=1, zm=1, a_A=2.0, eps_w=78.5, dK_c=0.0, T=298.15)
    aw_21, _ = mgrft_P_MPa(10.0, sigma_Cm2=-0.15, cb_M=0.1, zp=2, zm=1, a_A=2.0, eps_w=78.5, dK_c=0.0, T=298.15)
    aw_31, _ = mgrft_P_MPa(7.0, sigma_Cm2=-0.15, cb_M=0.1, zp=3, zm=1, a_A=2.0, eps_w=78.5, dK_c=0.0, T=298.15)
    assert aw_11 > 10.0 and aw_21 < -0.8 and aw_31 < -4.0
    print(f"       Agrawal-Wang Fig2a benchmark (eps=78.5): 1:1(8A)={aw_11:+.3f}, 2:1(10A)={aw_21:+.3f}, 3:1(7A)={aw_31:+.3f} MPa")

    # 3) Zero-charge bulk check & grid convergence for Becker-dec
    P_zero, _ = mgrft_P_MPa(20.0, sigma_Cm2=0.0, cb_M=0.1, zp=2, zm=1, a_A=2.0, eps_w=77.0, dK_c=dK_c, T=300.0)
    assert abs(P_zero) < 1e-2
    P_g1, _ = mgrft_P_MPa(6.0, sigma_Cm2=-0.15, cb_M=0.1, zp=2, zm=1, a_A=2.0, eps_w=77.0, dK_c=dK_c, T=300.0, N_s=10, N_m=64)
    P_g2, _ = mgrft_P_MPa(6.0, sigma_Cm2=-0.15, cb_M=0.1, zp=2, zm=1, a_A=2.0, eps_w=77.0, dK_c=dK_c, T=300.0, N_s=14, N_m=96)
    assert abs(P_g2 - P_g1) / abs(P_g2) < 0.02
    print(f"       Controls: P(sig=0,20A)={P_zero:+.5f} MPa | Grid conv (2:1,6A): (10,64)={P_g1:+.4f} vs (14,96)={P_g2:+.4f} MPa")

    # 4) Full Real-Water (eps_w=77, T=300K) Const-77 vs Becker-dec table (a=2.0A, sig=-0.15 C/m^2, c_b=0.1M)
    for zp in [1, 2, 3]:
        print(f"       --- Real-Water {zp}:1 (eps_w=77, a=2.0A, sig=-0.15 C/m^2, c_b=0.1M) ---")
        for h in [6.0, 7.0, 8.0, 10.0, 12.0]:
            Pc, ic = mgrft_P_MPa(h, sigma_Cm2=-0.15, cb_M=0.1, zp=zp, zm=1, a_A=2.0, eps_w=77.0, dK_c=0.0, T=300.0)
            Pd, id_ = mgrft_P_MPa(h, sigma_Cm2=-0.15, cb_M=0.1, zp=zp, zm=1, a_A=2.0, eps_w=77.0, dK_c=dK_c, T=300.0)
            assert ic['conv_err'] < 1e-8 and id_['conv_err'] < 1e-7
            if zp == 1:
                assert Pc > 0.0 and Pd > 0.0  # 1:1 strictly repulsive!
            if zp == 2 and h == 6.0:
                assert Pc > 5.0 and Pd < -3.0  # Dramatic sign flip & ~3.8x amplification!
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

def solve_bent_spce(H_A, c_M, sig_e_nm2, N_wall=32, N_mid=64, Nth=16, Ng=8,
                    incompressible=True, invert_charges=False):
    """
    Breakpoint-aligned, exact-angular-bound planar DFT of rigid bent 3-site SPC/E water
    (r_OH=1.0 A, theta_HOH=109.47 deg, q_O=-0.8476e, q_H=+0.4238e, n_w=0.03333 A^-3)
    with local steric incompressibility and mobile 1:1 ions.
    """
    _, _, eps0_A, to_MPa, mV_per_kBT = thermal_units(300.0)
    r_OH = 1.0
    c_a = 1.0 / np.sqrt(3.0)     # cos(109.4712 deg / 2) = 1/sqrt(3)
    s_a = np.sqrt(2.0 / 3.0)     # sin(109.4712 deg / 2) = sqrt(2/3)
    q_O = +0.8476 if invert_charges else -0.8476
    q_H = -0.4238 if invert_charges else +0.4238
    n_w0 = 0.03333; v0 = 1.0 / n_w0

    z = np.concatenate([
        np.linspace(0.0, r_OH, N_wall + 1)[:-1],
        np.linspace(r_OH, H_A - r_OH, N_mid + 1)[:-1],
        np.linspace(H_A - r_OH, H_A, N_wall + 1),
    ])
    Nz = len(z) - 1; dz = np.diff(z); zc = 0.5 * (z[:-1] + z[1:])
    g_raw, gw_raw = np.polynomial.legendre.leggauss(Ng)
    C_nodes = np.cos(0.25 * np.pi * (g_raw + 1.0))
    g_w = 0.5 * gw_raw
    th_raw, thw_raw = np.polynomial.legendre.leggauss(Nth)

    cell_dzH1, cell_dzH2, cell_W = [], [], []
    cell_i1, cell_f10, cell_f11 = [], [], []
    cell_i2, cell_f20, cell_f21 = [], [], []
    for c_idx in range(Nz):
        z0 = zc[c_idx]; dL = z0 / r_OH; dR = (H_A - z0) / r_OH
        h1s, h2s, ws = [], [], []
        for ig in range(Ng):
            Cg, wg = C_nodes[ig], g_w[ig]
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
                # Build linear charge-operator vector a_k = d(D)/d(phi_k) / D
                a = np.zeros(Nz + 1)
                a[c] += 0.5 * (-q_O * w_w * Iw + 2.0 * x_ion * sh) / D
                a[c+1] += 0.5 * (-q_O * w_w * Iw + 2.0 * x_ion * sh) / D
                np.add.at(a, i1, (-q_H * w_w / D) * eU * f10)
                np.add.at(a, i1 + 1, (-q_H * w_w / D) * eU * f11)
                np.add.at(a, i2, (-q_H * w_w / D) * eU * f20)
                np.add.at(a, i2 + 1, (-q_H * w_w / D) * eU * f21)
                g -= (dz[c] / v0) * a
                # Second derivative: -(dz/v0) * [ (d2D/dphi dphi)/D - outer(a, a) ]
                H_mat += (dz[c] / v0) * np.outer(a, a)
                # Ion diagonal second derivative:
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

            # Molecular second-moment Hessian contribution -sum_m w_m * outer(s_m, s_m):
            # Vectorized scatter over the 6 sparse stencil entries per orientation (O: c,c+1; H1: i1,i1+1; H2: i2,i2+1)
            idx6 = np.column_stack([np.full(len(W), c), np.full(len(W), c+1), i1, i1+1, i2, i2+1])
            val6 = np.column_stack([np.full(len(W), 0.5*q_O), np.full(len(W), 0.5*q_O),
                                    q_H*f10, q_H*f11, q_H*f20, q_H*f21])
            # Accumulate -sum_m w_m * val6[m,a] * val6[m,b] into H_mat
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

    # Exact Irving-Kirkwood midplane mechanical stress at zm = H_A / 2:
    zm = 0.5 * H_A; dphi_dz = np.diff(phi) / dz; phi_O = 0.5 * (phi[:-1] + phi[1:])
    cm_idx = Nz // 2
    z1m = zm + cell_dzH1[cm_idx]; z2m = zm + cell_dzH2[cm_idx]; Wm = cell_W[cm_idx]
    i1m = np.clip(np.searchsorted(z, z1m, side='right') - 1, 0, Nz - 1)
    f11m = (z1m - z[i1m]) / dz[i1m]
    i2m = np.clip(np.searchsorted(z, z2m, side='right') - 1, 0, Nz - 1)
    f21m = (z2m - z[i2m]) / dz[i2m]
    phi_m = phi[cm_idx]
    Um = q_O * phi_m + q_H * ((1 - f11m)*phi[i1m] + f11m*phi[i1m+1]) + q_H * ((1 - f21m)*phi[i2m] + f21m*phi[i2m+1])
    Iwm = float(np.sum(np.exp(-Um) * Wm))
    Pi_id = (1.0 / v0) * np.log(w_w * Iwm + 2.0 * x_ion * np.cosh(phi_m)) if incompressible else (n_w0*(Iwm - 1.0) + 2.0*c_b*(np.cosh(phi_m) - 1.0))
    Pi_bond = 0.0
    for c in range(Nz):
        if abs(zc[c] - zm) > r_OH + dz[c]:
            continue
        i1, f10, f11 = cell_i1[c], cell_f10[c], cell_f11[c]
        i2, f20, f21 = cell_i2[c], cell_f20[c], cell_f21[c]
        W = cell_W[c]
        U = q_O * phi_O[c] + q_H * (f10*phi[i1] + f11*phi[i1+1]) + q_H * (f20*phi[i2] + f21*phi[i2+1])
        eU = np.exp(-U) * W
        w_dens = (w_w / (v0 * (w_w * np.sum(eU) + 2.0 * x_ion * np.cosh(phi_O[c])))) * eU if incompressible else n_w0 * eU
        z1c = zc[c] + cell_dzH1[c]; z2c = zc[c] + cell_dzH2[c]
        c1 = (zc[c] - zm) * (z1c - zm) < 0.0
        c2 = (zc[c] - zm) * (z2c - zm) < 0.0
        if np.any(c1):
            Pi_bond += dz[c] * float(np.sum(w_dens[c1] * np.sign(z1c[c1] - zc[c]) * q_H * dphi_dz[i1[c1]]))
        if np.any(c2):
            Pi_bond += dz[c] * float(np.sum(w_dens[c2] * np.sign(z2c[c2] - zc[c]) * q_H * dphi_dz[i2[c2]]))
    return dict(Omega=Om, Pi_IK=float((Pi_id + Pi_bond) * to_MPa), res=float(np.max(np.abs(g))),
                phi_w_mV=float(phi[0] * mV_per_kBT), phi_m_mV=float(phi_m * mV_per_kBT), to_MPa=to_MPa)

def run_pillar4():
    print("\n" + "=" * 78)
    print("PILLAR 4: Microscopic Incompressible Bent 3-Site SPC/E Water + Mobile Ions DFT")
    print("=" * 78)
    # 1) Steric-incompressibility neutral-wall potential sign flip (zero ad-hoc wall potential!)
    print("  [4a] Neutral-wall potential drop (phi_wall - phi_mid) at H=12 A, sig=0 (ZERO ad-hoc wall potential):")
    for inc in [False, True]:
        vals = []
        for cb in [1e-4, 1e-2, 0.1]:
            r = solve_bent_spce(12.0, cb, 0.0, N_wall=32, N_mid=96, Nth=16, Ng=8, incompressible=inc)
            assert r['res'] < 1e-11
            dphi = r['phi_w_mV'] - r['phi_m_mV']
            if not inc:
                assert dphi > +25.0   # Ideal gas gives WRONG sign (> +25 mV)!
            else:
                assert dphi < -16.0   # Incompressibility FLIPS sign to real-water negative!
            vals.append(f"c={cb:6.4f}M:{dphi:+.3f} mV")
        print(f"    incompressible={str(inc):5s}: " + " | ".join(vals))

    # 2) Thermo vs Irving-Kirkwood stress check + grid convergence
    print("  [4b] Grid convergence & thermodynamic vs Irving-Kirkwood stress check (H=3.0A, sig=-0.10, c=0.1M):")
    diffs = []
    for (nw, nm, nth, ng) in [(20, 40, 12, 6), (32, 64, 16, 8), (48, 96, 20, 10)]:
        r0 = solve_bent_spce(3.0, 0.1, -0.10, N_wall=nw, N_mid=nm, Nth=nth, Ng=ng)
        rp = solve_bent_spce(3.002, 0.1, -0.10, N_wall=nw, N_mid=nm, Nth=nth, Ng=ng)
        rm = solve_bent_spce(2.998, 0.1, -0.10, N_wall=nw, N_mid=nm, Nth=nth, Ng=ng)
        P_th = -(rp['Omega'] - rm['Omega']) / 0.004 * r0['to_MPa']
        diff = abs(P_th - r0['Pi_IK']); diffs.append(diff)
        print(f"    (nw={nw:2d},nm={nm:2d},Nth={nth:2d}): Pi_th={P_th:+.4f}, Pi_IK={r0['Pi_IK']:+.4f} MPa, diff={diff:.2e}, res={r0['res']:.1e}")
    assert diffs[-1] < 0.02

    # 3) Exact alcohol-inverted dipole antisymmetry control
    r_wm = solve_bent_spce(2.5, 0.1, -0.10, N_wall=32, N_mid=48, Nth=16, Ng=8, invert_charges=False)
    r_wp = solve_bent_spce(2.5, 0.1, +0.10, N_wall=32, N_mid=48, Nth=16, Ng=8, invert_charges=False)
    r_ip = solve_bent_spce(2.5, 0.1, +0.10, N_wall=32, N_mid=48, Nth=16, Ng=8, invert_charges=True)
    r_im = solve_bent_spce(2.5, 0.1, -0.10, N_wall=32, N_mid=48, Nth=16, Ng=8, invert_charges=True)
    anti_err = max(abs(r_wm['Pi_IK'] - r_ip['Pi_IK']), abs(r_wp['Pi_IK'] - r_im['Pi_IK']))
    assert r_wm['Pi_IK'] < -0.3 and r_wp['Pi_IK'] > +0.6 and anti_err < 1e-12
    print(f"  [4c] Alcohol-inverted dipole control (H=2.5A, c=0.1M):")
    print(f"    Water:    Pi(-0.10)={r_wm['Pi_IK']:+.4f} MPa, Pi(+0.10)={r_wp['Pi_IK']:+.4f} MPa")
    print(f"    Inverted: Pi(+0.10)={r_ip['Pi_IK']:+.4f} MPa, Pi(-0.10)={r_im['Pi_IK']:+.4f} MPa | antisym err={anti_err:.2e}")

    # 4) Full separation scan Pi_IK(H) & dOmega(H) (kBT/nm^2) at c_b = 0.1 M
    print("  [4d] Separation scan Pi_IK(H) [MPa] & dOmega(H) [kBT/nm^2 vs H=12A] at c_b=0.1M (incompressible SPC/E):")
    Hs = [2.1, 2.25, 2.5, 2.75, 3.0, 3.5, 4.0, 5.0, 7.0, 10.0]
    barriers = {}
    for sig in [0.0, -0.10, +0.10, -0.30, +0.30]:
        r_ref = solve_bent_spce(12.0, 0.1, sig, N_wall=32, N_mid=96, Nth=16, Ng=8)
        rows = []; dOms = []; Ps = []
        for H in Hs:
            nm = max(40, int(round(8 * (H - 2.0))) * 2)
            r = solve_bent_spce(H, 0.1, sig, N_wall=32, N_mid=nm, Nth=16, Ng=8)
            dOm = (r['Omega'] - r_ref['Omega']) * 100.0
            dOms.append(dOm); Ps.append(r['Pi_IK'])
            rows.append(f"{H:4.1f}A:{r['Pi_IK']:+6.2f}({dOm:+.3f})")
        barriers[sig] = max(dOms)
        if sig == 0.0:
            assert min(Ps) < -3.0 and min(dOms) < -0.01
        if abs(sig) == 0.30:
            assert all(p > 0.0 for p in Ps)  # Strictly repulsive for |sig| >= 0.30 e/nm^2!
        print(f"    sig={sig:+.2f}: " + " | ".join(rows[:5]))
        print(f"              " + " | ".join(rows[5:]))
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
