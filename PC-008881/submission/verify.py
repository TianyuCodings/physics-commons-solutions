#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-008881 (PC-8881):
  "Crossover between the a^7 law and volume-like scaling of thermal recoil
   on a gold-silica Janus sphere"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
Runtime: ~2.5-3.5 minutes on a multi-core CPU (worker pool capped <= 32).

Implements a vacuum-buffered, gauge-stabilized axisymmetric Q2 Nedelec + H1
finite-element Maxwell solver with exact spherical-wave DtN boundary condition
via the Woodbury identity and overflow-free Hankel admittance recurrence, then:
  1. Verifies the exact VSW z-derivative matrix D_z against the far-field
     Maxwell stress tensor (proving |Phi_F(w)| <= (w/c) Phi_P(w) => |F_z| <= P/c)
     and reproduces Milton et al. (2024)'s exact 2nd-order Born kernel I_AB(u)
     in both small-u (-2*pi/27 u^8) and large-u (-0.927 u^4) limits.
  2. Validates the Maxwell solver against:
       (a) Exact analytic Mie T-matrices for homogeneous gold spheres (5 nm to 10 um);
       (b) Exact unitarity / passivity on a lossless high-contrast Janus sphere;
       (c) Weak-chi Born limit (Milton -1/54 X_AB k^8 a^7);
       (d) An independent pure electrostatic axisymmetric Laplace FEM solver at a = 10 nm;
       (e) An independent 3D Cartesian Lippmann-Schwinger VIE solver (zero shared code);
       (f) Triple-junction convergence (buffer ratio, L_dtn, mesh refinement) at 10 nm & 10 um.
  3. Computes the exact Kirchhoff-Fresnel geometric-optics limit (a >> lambda_T)
     and exact analytic Mie radiated power for homogeneous SiO2 spheres.
  4. Computes the non-perturbative thermal recoil curve F_z(a), multipole
     decomposition (F_NN, F_MN, F_MM), radiated power P_rad(a), recoil efficiency
     eta = -F_z/(P_rad/c), and local scaling exponent p(a) = d ln|F_z|/d ln a at
     T' = 300 K, T = 0 K for:
       - Model A: Realistic Drude Au + 3-Lorentz mid-IR SiO2 (a = 2 nm to 10 um);
       - Model B: Milton's dispersionless dielectric (eps_A = 3.633) + Drude Au (1 nm to 4 um);
       - Model C: Ideal lossless plasmonic metal (wp = 1.37e16, gamma = 0) + 3-Lorentz SiO2.
  5. Asserts every quantitative claim and literature comparison reported in SOLUTION.md.
"""

import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_var] = "1"

import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu
from scipy.special import lpmv, spherical_jn, spherical_yn

# ==============================================================================
# Physical constants & material permittivity models (Reid 2017 / buff-em; Milton 2024)
# ==============================================================================
HBAR = 1.054571817e-34
C0 = 2.99792458e8
KB = 1.380649e-23
SIGMA_SB = math.pi ** 2 * KB ** 4 / (60.0 * HBAR ** 3 * C0 ** 2)

WP_AU = 1.37e16
GAM_AU = 5.32e13


def eps_Au(w):
    return 1.0 - (WP_AU ** 2) / (w * (w + 1j * GAM_AU))


def eps_ideal_Au(w):
    return 1.0 - (WP_AU / w) ** 2 + 0j


def eps_SiO2(w):
    return (
        2.03843
        + (8.2736e13) ** 2 / (8.54484e13 ** 2 - w ** 2 - 1j * w * 8.46448e12)
        + (1.58004e14) ** 2 / (2.029e14 ** 2 - w ** 2 - 1j * w * 1.06449e13)
        + (3.39786e13) ** 2 / (1.51198e14 ** 2 - w ** 2 - 1j * w * 8.33205e12)
    )


# ==============================================================================
# Core Axisymmetric Vacuum-Buffered Q2 Nedelec + H1 Woodbury Maxwell Solver
# ==============================================================================
def spherical_hn1(l, z, derivative=False):
    return spherical_jn(l, z, derivative=derivative) + 1j * spherical_yn(l, z, derivative=derivative)


def hankel_dtn_admittances(L_dtn, x):
    """Overflow-free exact upward recurrence for Hankel DtN admittances l=1..L_dtn."""
    u = np.empty(L_dtn + 1, dtype=complex)
    u[1] = (x * x) / (1.0 - 1j * x)
    for l in range(2, L_dtn + 1):
        u[l] = (x * x) / ((2 * l - 1) - u[l - 1])
    ls = np.arange(1, L_dtn + 1, dtype=float)
    yM = ls - u[1:]
    yN_sc = -1.0 / yM
    return yM, yN_sc


def assoc_legendre_norm_and_deriv(l, m, theta):
    """Real normalized polar harmonic Theta_l^m(theta) = sqrt(2*pi) Y_l^m(theta, 0) & derivative."""
    ct = np.cos(theta)
    st = np.sin(theta)
    log_norm = 0.5 * (
        math.log(2 * l + 1) - math.log(2.0)
        + math.lgamma(l - m + 1) - math.lgamma(l + m + 1)
    )
    norm = math.exp(log_norm)
    P_lm = lpmv(m, l, ct)
    Theta = norm * P_lm
    if l == m:
        dP = (l * ct * P_lm) / st
    else:
        P_lm1 = lpmv(m, l - 1, ct)
        dP = (l * ct * P_lm - (l + m) * P_lm1) / st
    return Theta, norm * dP


def make_graded_grid(a, delta_A, delta_B, x=0.0, n_r_bulk=10, n_r_skin=10,
                     n_r_buf=6, n_t_A=12, n_t_B_bulk=8, n_t_B_skin=10,
                     buf_ratio=1.35):
    assert buf_ratio >= 1.0
    s_a = 1.0 / buf_ratio
    skin_B = delta_B / a if (delta_B is not None and np.isfinite(delta_B) and delta_B > 0) else 1.0
    skin_A = delta_A / a if (delta_A is not None and np.isfinite(delta_A) and delta_A > 0) else 1.0
    skin_min = min(skin_A, skin_B)

    if skin_min < 0.12:
        s_layer = min(0.45, max(12.0 * skin_min, 0.01))
        s_mid = 1.0 - s_layer
        u_b = np.linspace(0.0, 1.0, n_r_bulk + 1)
        s_bulk = s_mid * (1.0 - (1.0 - u_b) ** 1.25)
        u_s = np.linspace(0.0, 1.0, n_r_skin + 1)
        p_skin = 2.5 if skin_min < 0.02 else 2.0
        s_skin = 1.0 - s_layer * ((1.0 - u_s) ** p_skin)
        s_in = np.concatenate([s_bulk[:-1], s_skin]) * s_a
    else:
        n_r = n_r_bulk + n_r_skin
        u = np.linspace(0.0, 1.0, n_r + 1)
        s_in = (1.0 - (1.0 - u) ** 2.0) * s_a
    s_in[0] = 0.0
    s_in[-1] = s_a
    idx_a = len(s_in) - 1

    if buf_ratio > 1.0 + 1e-12 and n_r_buf > 0:
        u_buf = np.linspace(0.0, 1.0, n_r_buf + 1)
        s_out = s_a + (1.0 - s_a) * (u_buf ** 2.2)
        s_out[0] = s_a
        s_out[-1] = 1.0
        s_nodes = np.concatenate([s_in[:-1], s_out])
    else:
        s_nodes = s_in

    if skin_A < 0.12:
        t_layer_A = min(0.45 * 0.5 * np.pi, max(12.0 * skin_A, 0.015))
        n_As = max(5, n_t_A // 2)
        n_Ab = n_t_A - n_As
        u_Ab = np.linspace(0.0, 1.0, n_Ab + 1)
        t_Ab = (0.5 * np.pi - t_layer_A) * u_Ab
        u_As = np.linspace(0.0, 1.0, n_As + 1)
        p_tA = 2.5 if skin_A < 0.02 else 2.0
        t_As = 0.5 * np.pi - t_layer_A * ((1.0 - u_As) ** p_tA)
        tA = np.concatenate([t_Ab[:-1], t_As])
    else:
        uA = np.linspace(0.0, 1.0, n_t_A + 1)
        tA = 0.5 * np.pi * (1.0 - (1.0 - uA) ** 2.0)
    tA[0] = 0.0
    tA[-1] = 0.5 * np.pi

    if skin_B < 0.12:
        t_layer_B = min(0.45 * 0.5 * np.pi, max(12.0 * skin_B, 0.015))
        u_Bs = np.linspace(0.0, 1.0, n_t_B_skin + 1)
        p_tB = 2.5 if skin_B < 0.02 else 2.0
        t_Bs = 0.5 * np.pi + t_layer_B * (u_Bs ** p_tB)
        u_Bb = np.linspace(0.0, 1.0, n_t_B_bulk + 1)
        t_Bb = t_Bs[-1] + (np.pi - t_Bs[-1]) * (u_Bb ** 1.2)
        tB = np.concatenate([t_Bs[:-1], t_Bb])
    else:
        n_t_B = n_t_B_bulk + n_t_B_skin
        uB = np.linspace(0.0, 1.0, n_t_B + 1)
        tB = 0.5 * np.pi + 0.5 * np.pi * (uB ** 2.0)
    tB[0] = 0.5 * np.pi
    tB[-1] = np.pi

    t_nodes = np.concatenate([tA[:-1], tB])
    idx_eq = len(tA) - 1
    assert np.all(np.diff(s_nodes) > 0) and np.all(np.diff(t_nodes) > 0)
    return s_nodes, idx_a, t_nodes, idx_eq


def q2_shapes(xi):
    N0 = (1.0 - xi) * (1.0 - 2.0 * xi)
    N1 = 4.0 * xi * (1.0 - xi)
    N2 = xi * (2.0 * xi - 1.0)
    dN0 = 4.0 * xi - 3.0
    dN1 = 4.0 - 8.0 * xi
    dN2 = 4.0 * xi - 1.0
    return np.array([N0, N1, N2]), np.array([dN0, dN1, dN2])


def q1_shapes(xi):
    return np.array([1.0 - xi, xi]), np.array([-np.ones_like(xi), np.ones_like(xi)])


def _assemble_1d_sparse(elem_mats, g_rows, g_cols, n_row, n_col):
    Ne, nr, nc = elem_mats.shape
    if Ne == 0:
        return sparse.csc_matrix((n_row, n_col), dtype=elem_mats.dtype)
    rr = np.broadcast_to(g_rows[:, :, None], (Ne, nr, nc)).ravel()
    cc = np.broadcast_to(g_cols[:, None, :], (Ne, nr, nc)).ravel()
    return sparse.coo_matrix((elem_mats.ravel(), (rr, cc)), shape=(n_row, n_col)).tocsc()


def _precompute_radial_1d(s_nodes, idx_a, N2, dN2, L1, xi, wt, x=None, ls=None):
    Ns = len(s_nodes) - 1
    ns_dof = 2 * Ns + 1
    n_ur_s = 2 * Ns
    hs = np.diff(s_nodes)
    sq = s_nodes[:-1, None] + hs[:, None] * xi[None, :]
    ws = hs[:, None] * wt[None, :]
    inv_hs = 1.0 / hs
    g_N = np.stack([2 * np.arange(Ns), 2 * np.arange(Ns) + 1, 2 * np.arange(Ns) + 2], axis=1)
    g_L = np.stack([2 * np.arange(Ns), 2 * np.arange(Ns) + 1], axis=1)

    def gram(A, B, W):
        return np.einsum("aq,bq,eq->eab", A, B, W)

    out = {
        "Rs_inv2": _assemble_1d_sparse(gram(N2, N2, ws / (sq ** 2)), g_N, g_N, ns_dof, ns_dof),
        "Rs_d1":   _assemble_1d_sparse(gram(dN2, dN2, ws) * (inv_hs[:, None, None] ** 2), g_N, g_N, ns_dof, ns_dof),
        "Rs_rr_c": _assemble_1d_sparse(gram(L1, L1, ws), g_L, g_L, n_ur_s, n_ur_s),
        "Rs_rt_c": _assemble_1d_sparse(gram(L1, dN2, ws) * inv_hs[:, None, None], g_L, g_N, n_ur_s, ns_dof),
    }
    Em_m    = gram(N2, N2, ws)
    Em_s2d1 = gram(dN2, dN2, ws * (sq ** 2)) * (inv_hs[:, None, None] ** 2)
    Em_rrm  = gram(L1, L1, ws * (sq ** 2))
    Em_rpm  = gram(L1, dN2, ws * (sq ** 2)) * inv_hs[:, None, None]

    out["Rs_m_in"]      = _assemble_1d_sparse(Em_m[:idx_a],    g_N[:idx_a], g_N[:idx_a], ns_dof, ns_dof)
    out["Rs_m_out"]     = _assemble_1d_sparse(Em_m[idx_a:],    g_N[idx_a:], g_N[idx_a:], ns_dof, ns_dof)
    out["Rs_s2_d1_in"]  = _assemble_1d_sparse(Em_s2d1[:idx_a], g_N[:idx_a], g_N[:idx_a], ns_dof, ns_dof)
    out["Rs_s2_d1_out"] = _assemble_1d_sparse(Em_s2d1[idx_a:], g_N[idx_a:], g_N[idx_a:], ns_dof, ns_dof)
    out["Rs_rr_m_in"]   = _assemble_1d_sparse(Em_rrm[:idx_a],  g_L[:idx_a], g_L[:idx_a], n_ur_s, n_ur_s)
    out["Rs_rr_m_out"]  = _assemble_1d_sparse(Em_rrm[idx_a:],  g_L[idx_a:], g_L[idx_a:], n_ur_s, n_ur_s)
    out["Rs_rp_m_in"]   = _assemble_1d_sparse(Em_rpm[:idx_a],  g_L[:idx_a], g_N[:idx_a], n_ur_s, ns_dof)
    out["Rs_rp_m_out"]  = _assemble_1d_sparse(Em_rpm[idx_a:],  g_L[idx_a:], g_N[idx_a:], n_ur_s, ns_dof)

    if x is not None and ls is not None:
        nL = len(ls)
        sq_in = sq[:idx_a]; ws_in = ws[:idx_a]; inv_hs_in = inv_hs[:idx_a]
        z_q = x * sq_in
        j_q = np.empty((nL, idx_a, len(xi)))
        j_over_z = np.empty((nL, idx_a, len(xi)))
        psi_over_z = np.empty((nL, idx_a, len(xi)))
        for il, l in enumerate(ls):
            jl_q = spherical_jn(l, z_q)
            djl_q = spherical_jn(l, z_q, derivative=True)
            j_q[il] = jl_q
            j_over_z[il] = jl_q / z_q
            psi_over_z[il] = j_over_z[il] + djl_q
        sqrt_ll1 = np.sqrt(ls * (ls + 1.0))

        def assemble_1d_vec(elem_v, g_idx, n_dof):
            arr = np.zeros((n_dof, nL), dtype=float)
            np.add.at(arr, g_idx, elem_v)
            return arr

        out["v_M_s"] = assemble_1d_vec(np.einsum("aq,eq,leq->eal", N2, ws_in * sq_in, j_q), g_N[:idx_a], ns_dof)
        out["v_N_ut"] = assemble_1d_vec(np.einsum("aq,eq,leq->eal", N2, ws_in * sq_in, psi_over_z), g_N[:idx_a], ns_dof)
        out["v_N_phr"] = assemble_1d_vec(
            np.einsum("aq,eq,leq->eal", dN2, ws_in * (sq_in ** 2) * inv_hs_in[:, None], j_over_z * sqrt_ll1[:, None, None]),
            g_N[:idx_a], ns_dof,
        )
        out["v_N_ur"] = assemble_1d_vec(
            np.einsum("aq,eq,leq->eal", L1, ws_in * (sq_in ** 2), j_over_z * sqrt_ll1[:, None, None]),
            g_L[:idx_a], n_ur_s,
        )
        out["B_MM_r"] = np.einsum("eq,leq,keq->lk", ws_in * (sq_in ** 2), j_q, j_q)
        out["B_NN_r_rad"] = np.einsum("eq,leq,keq->lk", ws_in * (sq_in ** 2),
                                      j_over_z * sqrt_ll1[:, None, None],
                                      j_over_z * sqrt_ll1[:, None, None])
        out["B_NN_r_tan"] = np.einsum("eq,leq,keq->lk", ws_in * (sq_in ** 2), psi_over_z, psi_over_z)
        out["B_MN_r"] = np.einsum("eq,leq,keq->lk", ws_in * (sq_in ** 2), j_q, psi_over_z)
    return out


def _precompute_angular_1d(t_nodes, idx_eq, eps_A, eps_B, m, ls_dtn, N2, dN2, L1, xi, wt, need_vol_rhs=False):
    Nt = len(t_nodes) - 1
    nt_dof = 2 * Nt + 1
    n_ut_t = 2 * Nt
    nL = len(ls_dtn)
    ht = np.diff(t_nodes)
    tq = t_nodes[:-1, None] + ht[:, None] * xi[None, :]
    wt_q = ht[:, None] * wt[None, :]
    st = np.sin(tq)
    inv_ht = 1.0 / ht
    eps_e = np.where(np.arange(Nt) < idx_eq, complex(eps_A), complex(eps_B))
    eW = eps_e[:, None]
    g_N = np.stack([2 * np.arange(Nt), 2 * np.arange(Nt) + 1, 2 * np.arange(Nt) + 2], axis=1)
    g_L = np.stack([2 * np.arange(Nt), 2 * np.arange(Nt) + 1], axis=1)

    def gram(A, B, W):
        return np.einsum("aq,bq,eq->eab", A, B, W)

    Th = np.empty((nL, Nt, len(xi)))
    Th_norm = np.empty((nL, Nt, len(xi)))
    dTh_norm = np.empty((nL, Nt, len(xi)))
    Th_sll = np.empty((nL, Nt, len(xi)))
    for il, l in enumerate(ls_dtn):
        T_val, dT_val = assoc_legendre_norm_and_deriv(l, m, tq)
        sll = math.sqrt(l * (l + 1))
        Th[il] = T_val
        Th_norm[il] = T_val / sll
        dTh_norm[il] = dT_val / sll
        Th_sll[il] = sll * T_val

    def assemble_1d_vec(elem_v, g_idx, n_dof, dtype=complex):
        arr = np.zeros((n_dof, nL), dtype=dtype)
        np.add.at(arr, g_idx, elem_v)
        return arr

    out = {
        "Tt_N_inv":    _assemble_1d_sparse(gram(N2, N2, wt_q / st), g_N, g_N, nt_dof, nt_dof),
        "Tt_N_s":      _assemble_1d_sparse(gram(N2, N2, wt_q * st), g_N, g_N, nt_dof, nt_dof),
        "Tt_dN_inv":   _assemble_1d_sparse(gram(dN2, dN2, wt_q / st) * (inv_ht[:, None, None] ** 2), g_N, g_N, nt_dof, nt_dof),
        "Tt_dN_s":     _assemble_1d_sparse(gram(dN2, dN2, wt_q * st) * (inv_ht[:, None, None] ** 2), g_N, g_N, nt_dof, nt_dof),
        "Tt_dN_L_s":   _assemble_1d_sparse(gram(dN2, L1, wt_q * st) * inv_ht[:, None, None], g_N, g_L, nt_dof, n_ut_t),
        "Tt_L_inv":    _assemble_1d_sparse(gram(L1, L1, wt_q / st), g_L, g_L, n_ut_t, n_ut_t),
        "Tt_L_s":      _assemble_1d_sparse(gram(L1, L1, wt_q * st), g_L, g_L, n_ut_t, n_ut_t),
        "Tt_N_inv_e":  _assemble_1d_sparse(gram(N2, N2, eW * wt_q / st), g_N, g_N, nt_dof, nt_dof),
        "Tt_N_s_e":    _assemble_1d_sparse(gram(N2, N2, eW * wt_q * st), g_N, g_N, nt_dof, nt_dof),
        "Tt_dN_s_e":   _assemble_1d_sparse(gram(dN2, dN2, eW * wt_q * st) * (inv_ht[:, None, None] ** 2), g_N, g_N, nt_dof, nt_dof),
        "Tt_dN_L_s_e": _assemble_1d_sparse(gram(dN2, L1, eW * wt_q * st) * inv_ht[:, None, None], g_N, g_L, nt_dof, n_ut_t),
        "Tt_L_s_e":    _assemble_1d_sparse(gram(L1, L1, eW * wt_q * st), g_L, g_L, n_ut_t, n_ut_t),
        "V_M_te0":     assemble_1d_vec(np.einsum("aq,eq,leq->eal", N2, wt_q, -dTh_norm), g_N, nt_dof),
        "V_Mu":        assemble_1d_vec(np.einsum("aq,eq,leq->eal", L1, wt_q, 1j * m * Th_norm), g_L, n_ut_t),
        "V_Nu":        assemble_1d_vec(np.einsum("aq,eq,leq->eal", L1, wt_q * st, dTh_norm), g_L, n_ut_t),
        "V_Np":        assemble_1d_vec(np.einsum("aq,eq,leq->eal", N2, wt_q * st, Th_sll), g_N, nt_dof),
    }

    if need_vol_rhs:
        cW = (eps_e - 1.0)[:, None]
        out["t_M_te0"]  = assemble_1d_vec(np.einsum("aq,eq,leq->eal", N2, cW * wt_q, -dTh_norm), g_N, nt_dof)
        out["t_M_ut"]   = assemble_1d_vec(np.einsum("aq,eq,leq->eal", L1, cW * wt_q, 1j * m * Th_norm), g_L, n_ut_t)
        out["t_M_phi"]  = assemble_1d_vec(
            1j * m * (
                np.einsum("aq,eq,leq->eal", dN2, cW * wt_q * inv_ht[:, None], Th_norm)
                + np.einsum("aq,eq,leq->eal", N2, cW * wt_q, dTh_norm)
            ), g_N, nt_dof,
        )
        out["t_N_ur"]   = assemble_1d_vec(np.einsum("aq,eq,leq->eal", N2, cW * wt_q * st, Th), g_N, nt_dof)
        out["t_N_ut"]   = assemble_1d_vec(np.einsum("aq,eq,leq->eal", L1, cW * wt_q * st, dTh_norm), g_L, n_ut_t)
        out["t_N_phit"] = assemble_1d_vec(
            np.einsum("aq,eq,leq->eal", dN2, cW * wt_q * st * inv_ht[:, None], dTh_norm)
            + np.einsum("aq,eq,leq->eal", N2, cW * wt_q * (m ** 2) / st, Th_norm), g_N, nt_dof,
        )
        out["B_MM_t"] = (np.einsum("eq,leq,keq->lk", cW * wt_q * st, dTh_norm, dTh_norm)
                         + np.einsum("eq,leq,keq->lk", cW * wt_q * (m ** 2) / st, Th_norm, Th_norm))
        out["B_NN_t_rad"] = np.einsum("eq,leq,keq->lk", cW * wt_q * st, Th, Th)
        out["B_NN_t_tan"] = out["B_MM_t"]
        out["B_MN_t"] = -1j * m * (
            np.einsum("eq,leq,keq->lk", cW * wt_q, Th_norm, dTh_norm)
            + np.einsum("eq,leq,keq->lk", cW * wt_q, dTh_norm, Th_norm)
        )
    return out


def _woodbury_solve(lu_sp, V_free, y_diag, rhs_free=None):
    Z = lu_sp.solve(V_free)
    G = V_free.conj().T @ Z
    M_small = np.eye(len(y_diag), dtype=complex) + G * y_diag[None, :]
    if rhs_free is None:
        return np.linalg.solve(M_small, G)
    X0 = lu_sp.solve(rhs_free)
    proj0 = V_free.conj().T @ X0
    corr = np.linalg.solve(M_small, y_diag[:, None] * proj0)
    return X0 - Z @ corr


def _kron2(rad_in, ang_e, rad_out, ang_vac):
    M = sparse.kron(rad_in, ang_e, format="csc")
    if rad_out.nnz > 0:
        M = M + sparse.kron(rad_out, ang_vac, format="csc")
    return M


def solve_mode_m0(s_nodes, idx_a, t_nodes, idx_eq, x_ext, eps_A, eps_B, Lmax, L_dtn=None, mode="total"):
    if L_dtn is None:
        L_dtn = Lmax
    Ns = len(s_nodes) - 1
    Nt = len(t_nodes) - 1
    ns_dof = 2 * Ns + 1
    nt_dof = 2 * Nt + 1
    n_ut_t = 2 * Nt

    gq, gw = np.polynomial.legendre.leggauss(4)
    xi = 0.5 * (gq + 1.0); wt = 0.5 * gw
    N2, dN2 = q2_shapes(xi); L1, _ = q1_shapes(xi)

    ls_dtn = np.arange(1, L_dtn + 1)
    ls_out = np.arange(1, Lmax + 1)
    need_vol = (mode == "scattered")
    rad = _precompute_radial_1d(s_nodes, idx_a, N2, dN2, L1, xi, wt,
                                x=x_ext if need_vol else None, ls=ls_dtn if need_vol else None)
    ang = _precompute_angular_1d(t_nodes, idx_eq, eps_A, eps_B, 0, ls_dtn, N2, dN2, L1, xi, wt,
                                 need_vol_rhs=need_vol)
    yM, yN_scaled = hankel_dtn_admittances(L_dtn, x_ext)

    jl = np.array([spherical_jn(l, x_ext) for l in ls_out])
    djl = np.array([spherical_jn(l, x_ext, derivative=True) for l in ls_out])
    hl = np.array([spherical_hn1(l, x_ext) for l in ls_out])
    dhl = np.array([spherical_hn1(l, x_ext, derivative=True) for l in ls_out])
    psi = jl + x_ext * djl
    xi_h = hl + x_ext * dhl

    # TE
    A_te_sp = (
        sparse.kron(rad["Rs_inv2"], ang["Tt_dN_inv"], format="csc")
        + sparse.kron(rad["Rs_d1"], ang["Tt_N_inv"], format="csc")
        - (x_ext ** 2) * _kron2(rad["Rs_m_in"], ang["Tt_N_inv_e"], rad["Rs_m_out"], ang["Tt_N_inv"])
    ).astype(np.complex128)
    n_te = ns_dof * nt_dof
    V_te_full = np.zeros((n_te, L_dtn), dtype=complex)
    V_te_full[(ns_dof - 1) * nt_dof + np.arange(nt_dof), :] = ang["V_M_te0"]
    free_mask = np.ones(n_te, dtype=bool)
    free_mask[:nt_dof] = False; free_mask[0::nt_dof] = False; free_mask[nt_dof - 1::nt_dof] = False
    free_idx = np.where(free_mask)[0]
    lu_te = splu(A_te_sp[free_idx, :][:, free_idx])
    V_te_free = V_te_full[free_idx, :]

    if mode == "total":
        G_eff_M = _woodbury_solve(lu_te, V_te_free, yM)[:Lmax, :Lmax]
        T_M = G_eff_M * ((-1j / x_ext) / (hl[:, None] * hl[None, :])) - np.diag(jl / hl)
    else:
        rhs_te = (x_ext ** 2) * (rad["v_M_s"][:, None, :] * ang["t_M_te0"][None, :, :]).reshape(n_te, L_dtn)
        sol_te = np.zeros((n_te, L_dtn), dtype=complex)
        sol_te[free_idx, :] = _woodbury_solve(lu_te, V_te_free, yM, rhs_te[free_idx, :])
        T_M = (1j * (x_ext ** 3) * (rad["B_MM_r"] * ang["B_MM_t"] + (rhs_te.T @ sol_te) / (x_ext ** 2)))[:Lmax, :Lmax]

    # TM
    K_uu = (
        sparse.kron(rad["Rs_d1"], ang["Tt_L_s"], format="csc")
        - (x_ext ** 2) * _kron2(rad["Rs_m_in"], ang["Tt_L_s_e"], rad["Rs_m_out"], ang["Tt_L_s"])
    )
    K_up = -x_ext * _kron2(rad["Rs_m_in"], ang["Tt_dN_L_s_e"].T, rad["Rs_m_out"], ang["Tt_dN_L_s"].T)
    K_pp = -(
        _kron2(rad["Rs_s2_d1_in"], ang["Tt_N_s_e"], rad["Rs_s2_d1_out"], ang["Tt_N_s"])
        + _kron2(rad["Rs_m_in"], ang["Tt_dN_s_e"], rad["Rs_m_out"], ang["Tt_dN_s"])
    )
    A_tm_sp = sparse.bmat([[K_uu, K_up], [K_up.T, K_pp]], format="csc").astype(np.complex128)
    n_ut = ns_dof * n_ut_t; n_phi = ns_dof * nt_dof; n_tm = n_ut + n_phi
    V_tm_scaled = np.zeros((n_tm, L_dtn), dtype=complex)
    V_tm_scaled[(ns_dof - 1) * n_ut_t + np.arange(n_ut_t), :] = x_ext * ang["V_Nu"]
    V_tm_scaled[n_ut + (ns_dof - 1) * nt_dof + np.arange(nt_dof), :] = ang["V_Np"]
    free_mask = np.ones(n_tm, dtype=bool)
    free_mask[:n_ut_t] = False; free_mask[0:n_ut:n_ut_t] = False
    free_mask[(n_ut_t - 1):n_ut:n_ut_t] = False; free_mask[n_ut:n_ut + nt_dof] = False
    free_idx = np.where(free_mask)[0]
    lu_tm = splu(A_tm_sp[free_idx, :][:, free_idx])
    V_tm_free = V_tm_scaled[free_idx, :]

    if mode == "total":
        G_eff_N_sc = _woodbury_solve(lu_tm, V_tm_free, yN_scaled)[:Lmax, :Lmax]
        T_N = G_eff_N_sc * ((-1j / x_ext) / (xi_h[:, None] * xi_h[None, :])) - np.diag(psi / xi_h)
    else:
        rhs_ut = (x_ext ** 2) * (rad["v_N_ut"][:, None, :] * ang["t_N_ut"][None, :, :]).reshape(n_ut, L_dtn)
        rhs_ph = x_ext * (
            (rad["v_N_phr"][:, None, :] * ang["t_N_ur"][None, :, :])
            + (rad["v_N_ut"][:, None, :] * ang["t_N_phit"][None, :, :])
        ).reshape(n_phi, L_dtn)
        rhs_tm = np.vstack([rhs_ut, rhs_ph])
        sol_tm = np.zeros((n_tm, L_dtn), dtype=complex)
        sol_tm[free_idx, :] = _woodbury_solve(lu_tm, V_tm_free, yN_scaled, rhs_tm[free_idx, :])
        B_NN = rad["B_NN_r_rad"] * ang["B_NN_t_rad"] + rad["B_NN_r_tan"] * ang["B_NN_t_tan"]
        T_N = (1j * (x_ext ** 3) * (B_NN + (rhs_tm.T @ sol_tm) / (x_ext ** 2)))[:Lmax, :Lmax]
    return T_M, T_N


def solve_mode_m(s_nodes, idx_a, t_nodes, idx_eq, x_ext, eps_A, eps_B, m, Lmax, L_dtn=None, mode="total"):
    if L_dtn is None:
        L_dtn = Lmax
    Ns = len(s_nodes) - 1; Nt = len(t_nodes) - 1
    ns_dof = 2 * Ns + 1; nt_dof = 2 * Nt + 1
    n_ur_s = 2 * Ns; n_ut_t = 2 * Nt

    gq, gw = np.polynomial.legendre.leggauss(4)
    xi = 0.5 * (gq + 1.0); wt = 0.5 * gw
    N2, dN2 = q2_shapes(xi); L1, _ = q1_shapes(xi)

    ls_dtn = np.arange(m, L_dtn + 1); ls_out = np.arange(m, Lmax + 1)
    nL_dtn = len(ls_dtn); nL_out = len(ls_out)
    need_vol = (mode == "scattered")
    rad = _precompute_radial_1d(s_nodes, idx_a, N2, dN2, L1, xi, wt,
                                x=x_ext if need_vol else None, ls=ls_dtn if need_vol else None)
    ang = _precompute_angular_1d(t_nodes, idx_eq, eps_A, eps_B, m, ls_dtn, N2, dN2, L1, xi, wt,
                                 need_vol_rhs=need_vol)
    yM_all, yN_all = hankel_dtn_admittances(L_dtn, x_ext)
    yM = yM_all[m - 1:]; yN_scaled = yN_all[m - 1:]

    jl = np.array([spherical_jn(l, x_ext) for l in ls_out])
    djl = np.array([spherical_jn(l, x_ext, derivative=True) for l in ls_out])
    hl = np.array([spherical_hn1(l, x_ext) for l in ls_out])
    dhl = np.array([spherical_hn1(l, x_ext, derivative=True) for l in ls_out])
    psi = jl + x_ext * djl; xi_h = hl + x_ext * dhl

    K_rr = (
        sparse.kron(rad["Rs_rr_c"], (m ** 2) * ang["Tt_N_inv"] + ang["Tt_dN_s"], format="csc")
        - (x_ext ** 2) * _kron2(rad["Rs_rr_m_in"], ang["Tt_N_s_e"], rad["Rs_rr_m_out"], ang["Tt_N_s"])
    )
    K_rt = -sparse.kron(rad["Rs_rt_c"], ang["Tt_dN_L_s"], format="csc")
    K_tt = (
        (m ** 2) * sparse.kron(rad["Rs_inv2"], ang["Tt_L_inv"], format="csc")
        + sparse.kron(rad["Rs_d1"], ang["Tt_L_s"], format="csc")
        - (x_ext ** 2) * _kron2(rad["Rs_m_in"], ang["Tt_L_s_e"], rad["Rs_m_out"], ang["Tt_L_s"])
    )
    K_rp = -x_ext * _kron2(rad["Rs_rp_m_in"], ang["Tt_N_s_e"], rad["Rs_rp_m_out"], ang["Tt_N_s"])
    K_tp = -x_ext * _kron2(rad["Rs_m_in"], ang["Tt_dN_L_s_e"].T, rad["Rs_m_out"], ang["Tt_dN_L_s"].T)
    K_pp = -(
        _kron2(rad["Rs_s2_d1_in"], ang["Tt_N_s_e"], rad["Rs_s2_d1_out"], ang["Tt_N_s"])
        + _kron2(rad["Rs_m_in"], ang["Tt_dN_s_e"] + (m ** 2) * ang["Tt_N_inv_e"],
                 rad["Rs_m_out"], ang["Tt_dN_s"] + (m ** 2) * ang["Tt_N_inv"])
    )
    A_sp = sparse.bmat([[K_rr, K_rt, K_rp], [K_rt.T, K_tt, K_tp], [K_rp.T, K_tp.T, K_pp]], format="csc").astype(np.complex128)

    n_ur = n_ur_s * nt_dof; n_ut = ns_dof * n_ut_t; n_phi = ns_dof * nt_dof
    off_ut = n_ur; off_phi = n_ur + n_ut; n_tot = n_ur + n_ut + n_phi
    b_ut = off_ut + (ns_dof - 1) * n_ut_t + np.arange(n_ut_t)
    b_phi = off_phi + (ns_dof - 1) * nt_dof + np.arange(nt_dof)

    V_sc = np.zeros((n_tot, 2 * nL_dtn), dtype=complex)
    V_sc[b_ut, :nL_dtn] = ang["V_Mu"]
    V_sc[b_ut, nL_dtn:] = x_ext * ang["V_Nu"]
    V_sc[b_phi, nL_dtn:] = ang["V_Np"]
    y_sc = np.concatenate([yM, yN_scaled])

    free_mask = np.ones(n_tot, dtype=bool)
    free_mask[0:n_ur:nt_dof] = False; free_mask[(nt_dof - 1):n_ur:nt_dof] = False
    free_mask[off_ut:off_ut + n_ut_t] = False; free_mask[off_ut:off_phi:n_ut_t] = False
    free_mask[(off_ut + n_ut_t - 1):off_phi:n_ut_t] = False; free_mask[off_phi:off_phi + nt_dof] = False
    free_mask[off_phi:n_tot:nt_dof] = False; free_mask[(off_phi + nt_dof - 1):n_tot:nt_dof] = False
    free_idx = np.where(free_mask)[0]
    lu = splu(A_sp[free_idx, :][:, free_idx])
    V_free = V_sc[free_idx, :]

    keep = np.concatenate([np.arange(nL_out), nL_dtn + np.arange(nL_out)])
    if mode == "total":
        G_eff = _woodbury_solve(lu, V_free, y_sc)[np.ix_(keep, keep)]
        d_vec = np.concatenate([hl, xi_h])
        diag_sub = np.concatenate([jl / hl, psi / xi_h])
        return G_eff * ((-1j / x_ext) / (d_vec[:, None] * d_vec[None, :])) - np.diag(diag_sub)
    else:
        rhs = np.zeros((n_tot, 2 * nL_dtn), dtype=complex)
        rhs[off_ut:off_phi, :nL_dtn] = (x_ext ** 2) * (rad["v_M_s"][:, None, :] * ang["t_M_ut"][None, :, :]).reshape(n_ut, nL_dtn)
        rhs[off_phi:, :nL_dtn] = x_ext * (rad["v_M_s"][:, None, :] * ang["t_M_phi"][None, :, :]).reshape(n_phi, nL_dtn)
        rhs[:n_ur, nL_dtn:] = (x_ext ** 2) * (rad["v_N_ur"][:, None, :] * ang["t_N_ur"][None, :, :]).reshape(n_ur, nL_dtn)
        rhs[off_ut:off_phi, nL_dtn:] = (x_ext ** 2) * (rad["v_N_ut"][:, None, :] * ang["t_N_ut"][None, :, :]).reshape(n_ut, nL_dtn)
        rhs[off_phi:, nL_dtn:] = x_ext * (
            (rad["v_N_phr"][:, None, :] * ang["t_N_ur"][None, :, :])
            + (rad["v_N_ut"][:, None, :] * ang["t_N_phit"][None, :, :])
        ).reshape(n_phi, nL_dtn)
        sol = np.zeros((n_tot, 2 * nL_dtn), dtype=complex)
        sol[free_idx, :] = _woodbury_solve(lu, V_free, y_sc, rhs[free_idx, :])
        S_sgn = np.concatenate([-np.ones(nL_dtn), np.ones(nL_dtn)])
        B_mat = np.zeros((2 * nL_dtn, 2 * nL_dtn), dtype=complex)
        B_mat[:nL_dtn, :nL_dtn] = rad["B_MM_r"] * ang["B_MM_t"]
        B_mat[nL_dtn:, nL_dtn:] = rad["B_NN_r_rad"] * ang["B_NN_t_rad"] + rad["B_NN_r_tan"] * ang["B_NN_t_tan"]
        B_mat[:nL_dtn, nL_dtn:] = rad["B_MN_r"] * ang["B_MN_t"]
        B_mat[nL_dtn:, :nL_dtn] = -B_mat[:nL_dtn, nL_dtn:].T
        T_full = 1j * (x_ext ** 3) * (B_mat + (S_sgn[:, None] * (rhs.T @ sol)) / (x_ext ** 2))
        return T_full[np.ix_(keep, keep)]


def Dz_block(m, Lmax, k):
    if m == 0:
        ls = np.arange(1, Lmax + 1)
        D = np.zeros((Lmax, Lmax), dtype=complex)
        for i in range(Lmax - 1):
            l = ls[i]
            b = (1.0 / (l + 1.0)) * math.sqrt(l * (l + 2.0) * (l + 1.0) ** 2 / ((2 * l + 1.0) * (2 * l + 3.0)))
            D[i + 1, i] = -k * b
            D[i, i + 1] = +k * b
        return D, D
    else:
        ls = np.arange(m, Lmax + 1)
        nL = len(ls)
        D = np.zeros((2 * nL, 2 * nL), dtype=complex)
        for i, l in enumerate(ls):
            a_lm = m / (l * (l + 1.0))
            D[i, nL + i] = +1j * k * a_lm
            D[nL + i, i] = +1j * k * a_lm
        for i in range(nL - 1):
            l = ls[i]
            b_lm = (1.0 / (l + 1.0)) * math.sqrt(l * (l + 2.0) * (l - m + 1.0) * (l + m + 1.0) / ((2 * l + 1.0) * (2 * l + 3.0)))
            D[i + 1, i] = -k * b_lm; D[i, i + 1] = +k * b_lm
            D[nL + i + 1, nL + i] = -k * b_lm; D[nL + i, nL + i + 1] = +k * b_lm
        return D


def compute_flux(a, k, eps_A, eps_B, Lmax, m_max=None, L_dtn=None,
                 grid_params=None, mode="total", sub_vac=False):
    if m_max is None:
        m_max = Lmax
    if L_dtn is None:
        L_dtn = max(Lmax, 14)
    x = k * a

    def skin(eps):
        nc = np.sqrt(complex(eps))
        if nc.imag < 0:
            nc = -nc
        return 1.0 / (k * nc.imag) if (k * nc.imag > 0) else np.inf

    gp = dict(grid_params) if grid_params else {}
    buf_ratio = gp.get("buf_ratio", 1.35 if mode == "total" else 1.0)
    gp["buf_ratio"] = buf_ratio
    x_ext = x * buf_ratio
    s_nodes, idx_a, t_nodes, idx_eq = make_graded_grid(a, skin(eps_A), skin(eps_B), x=x, **gp)

    TM0, TN0 = solve_mode_m0(s_nodes, idx_a, t_nodes, idx_eq, x_ext, eps_A, eps_B, Lmax, L_dtn=L_dtn, mode=mode)
    if sub_vac and mode == "total":
        TM0v, TN0v = solve_mode_m0(s_nodes, idx_a, t_nodes, idx_eq, x_ext, 1.0, 1.0, Lmax, L_dtn=L_dtn, mode=mode)
        TM0 = TM0 - TM0v; TN0 = TN0 - TN0v
    DM0, DN0 = Dz_block(0, Lmax, k)
    RM0 = -0.5 * (TM0 + TM0.conj().T) - TM0 @ TM0.conj().T
    RN0 = -0.5 * (TN0 + TN0.conj().T) - TN0 @ TN0.conj().T
    f_MM = np.trace(DM0 @ (TM0 @ TM0.conj().T)).imag
    f_NN = np.trace(DN0 @ (TN0 @ TN0.conj().T)).imag
    f_MN = 0.0
    phi_F = f_MM + f_NN
    phi_FR = -(np.trace(DM0 @ RM0).imag + np.trace(DN0 @ RN0).imag)
    phi_P = np.trace(RM0).real + np.trace(RN0).real

    for m in range(1, m_max + 1):
        Tm = solve_mode_m(s_nodes, idx_a, t_nodes, idx_eq, x_ext, eps_A, eps_B, m, Lmax, L_dtn=L_dtn, mode=mode)
        if sub_vac and mode == "total":
            Tmv = solve_mode_m(s_nodes, idx_a, t_nodes, idx_eq, x_ext, 1.0, 1.0, m, Lmax, L_dtn=L_dtn, mode=mode)
            Tm = Tm - Tmv
        Dm = Dz_block(m, Lmax, k)
        TTd = Tm @ Tm.conj().T
        Rm = -0.5 * (Tm + Tm.conj().T) - TTd
        nL = Lmax - m + 1
        fm_MM = np.trace(Dm[:nL, :nL] @ TTd[:nL, :nL]).imag
        fm_NN = np.trace(Dm[nL:, nL:] @ TTd[nL:, nL:]).imag
        fm_MN = (np.trace(Dm[:nL, nL:] @ TTd[nL:, :nL]) + np.trace(Dm[nL:, :nL] @ TTd[:nL, nL:])).imag
        phi_F += 2.0 * (fm_MM + fm_NN + fm_MN)
        phi_FR += -2.0 * np.trace(Dm @ Rm).imag
        phi_P += 2.0 * np.trace(Rm).real
        f_MM += 2.0 * fm_MM; f_NN += 2.0 * fm_NN; f_MN += 2.0 * fm_MN

    return {"phi_F": phi_F, "phi_F_R": phi_FR, "phi_P": phi_P,
            "f_NN": f_NN, "f_MN": f_MN, "f_MM": f_MM}


# ==============================================================================
# Independent Cross-Checks: (1) Pure Electrostatic Laplace FEM, (2) 3D Cartesian VIE
# ==============================================================================
def laplace_electrostatic_fNN(a, k, eps_A, eps_B, buf_ratio=1.35, L_dtn=16):
    """Independent pure scalar Laplace FEM solver div(eps grad Phi)=0 for m=0,1 -> F_NN."""
    R_ext = a * buf_ratio
    s_nodes, idx_a, t_nodes, idx_eq = make_graded_grid(
        a, np.inf, np.inf, n_r_bulk=10, n_r_skin=10, n_r_buf=6,
        n_t_A=12, n_t_B_bulk=6, n_t_B_skin=10, buf_ratio=buf_ratio
    )
    Ns = len(s_nodes) - 1; Nt = len(t_nodes) - 1
    ns_dof = 2 * Ns + 1; nt_dof = 2 * Nt + 1
    gq, gw = np.polynomial.legendre.leggauss(4)
    xi = 0.5 * (gq + 1.0); wt = 0.5 * gw
    N2, dN2 = q2_shapes(xi)

    hs = np.diff(s_nodes); sq = s_nodes[:-1, None] + hs[:, None] * xi[None, :]
    ws = hs[:, None] * wt[None, :]; inv_hs = 1.0 / hs
    ht = np.diff(t_nodes); tq = t_nodes[:-1, None] + ht[:, None] * xi[None, :]
    wt_q = ht[:, None] * wt[None, :]; st = np.sin(tq); inv_ht = 1.0 / ht
    g_Ns = np.stack([2 * np.arange(Ns), 2 * np.arange(Ns) + 1, 2 * np.arange(Ns) + 2], axis=1)
    g_Nt = np.stack([2 * np.arange(Nt), 2 * np.arange(Nt) + 1, 2 * np.arange(Nt) + 2], axis=1)
    eps_e = np.where(np.arange(Nt) < idx_eq, complex(eps_A), complex(eps_B))[:, None]

    def gram(A, B, W):
        return np.einsum("aq,bq,eq->eab", A, B, W)

    Rs_m_in   = _assemble_1d_sparse(gram(N2, N2, ws)[:idx_a], g_Ns[:idx_a], g_Ns[:idx_a], ns_dof, ns_dof)
    Rs_m_out  = _assemble_1d_sparse(gram(N2, N2, ws)[idx_a:], g_Ns[idx_a:], g_Ns[idx_a:], ns_dof, ns_dof)
    Rs_s2_in  = _assemble_1d_sparse((gram(dN2, dN2, ws * sq**2) * inv_hs[:, None, None]**2)[:idx_a], g_Ns[:idx_a], g_Ns[:idx_a], ns_dof, ns_dof)
    Rs_s2_out = _assemble_1d_sparse((gram(dN2, dN2, ws * sq**2) * inv_hs[:, None, None]**2)[idx_a:], g_Ns[idx_a:], g_Ns[idx_a:], ns_dof, ns_dof)

    Tt_s     = _assemble_1d_sparse(gram(N2, N2, wt_q * st), g_Nt, g_Nt, nt_dof, nt_dof)
    Tt_s_e   = _assemble_1d_sparse(gram(N2, N2, eps_e * wt_q * st), g_Nt, g_Nt, nt_dof, nt_dof)
    Tt_ds    = _assemble_1d_sparse(gram(dN2, dN2, wt_q * st) * inv_ht[:, None, None]**2, g_Nt, g_Nt, nt_dof, nt_dof)
    Tt_ds_e  = _assemble_1d_sparse(gram(dN2, dN2, eps_e * wt_q * st) * inv_ht[:, None, None]**2, g_Nt, g_Nt, nt_dof, nt_dof)
    Tt_inv   = _assemble_1d_sparse(gram(N2, N2, wt_q / st), g_Nt, g_Nt, nt_dof, nt_dof)
    Tt_inv_e = _assemble_1d_sparse(gram(N2, N2, eps_e * wt_q / st), g_Nt, g_Nt, nt_dof, nt_dof)

    def double_fact(n):
        res = 1.0
        for v in range(n, 0, -2):
            res *= v
        return res

    f_NN = 0.0
    x_ext = k * R_ext
    for m in (0, 1):
        ls = np.arange(1, L_dtn + 1)
        V_ang = np.zeros((nt_dof, L_dtn), dtype=float)
        for il, l in enumerate(ls):
            Th, _ = assoc_legendre_norm_and_deriv(l, m, tq)
            np.add.at(V_ang[:, il], g_Nt, np.einsum("aq,eq,eq->ea", N2, wt_q * st, Th))
        A = (
            _kron2(Rs_s2_in, Tt_s_e, Rs_s2_out, Tt_s)
            + _kron2(Rs_m_in, Tt_ds_e + (m**2) * Tt_inv_e, Rs_m_out, Tt_ds + (m**2) * Tt_inv)
        ).astype(np.complex128)
        n_tot = ns_dof * nt_dof
        b_ids = (ns_dof - 1) * nt_dof + np.arange(nt_dof)
        V_full = np.zeros((n_tot, L_dtn), dtype=complex)
        V_full[b_ids, :] = V_ang
        free = np.ones(n_tot, dtype=bool)
        free[:nt_dof] = False
        if m >= 1:
            free[0::nt_dof] = False; free[nt_dof - 1::nt_dof] = False
        fidx = np.where(free)[0]
        lu = splu(A[fidx, :][:, fidx])
        y_lap = (ls + 1.0).astype(complex)
        G_eff = _woodbury_solve(lu, V_full[fidx, :], y_lap)
        # alpha_hat_{l', l} = (2l+1) * G_eff_{l', l} - delta_{l', l}
        alpha_hat = G_eff[:2, :2] * (2 * ls[:2] + 1)[None, :] - np.eye(2)
        TN = np.zeros((2, 2), dtype=complex)
        for i, lp in enumerate((1, 2)):
            for j, l in enumerate((1, 2)):
                TN[i, j] = (
                    -1j * math.sqrt((l + 1.0) * (lp + 1.0) / (l * lp))
                    * (x_ext ** (l + lp + 1)) / (double_fact(2 * l + 1) * double_fact(2 * lp - 1))
                    * alpha_hat[i, j]
                )
        D = Dz_block(0, 2, k)[1] if m == 0 else Dz_block(1, 2, k)[2:, 2:]
        wt_m = 1.0 if m == 0 else 2.0
        f_NN += wt_m * np.trace(D @ (TN @ TN.conj().T)).imag
    return f_NN


def vie_3d_cartesian(a, k, eps_A, eps_B, N=6):
    """Completely independent 3D Cartesian Lippmann-Schwinger VIE/DDA solver (zero shared code)."""
    h = 2.0 * a / N
    coords = (np.arange(N) + 0.5) * h - a
    X, Y, Z = np.meshgrid(coords, coords, coords, indexing="ij")
    mask = (X**2 + Y**2 + Z**2) <= a**2
    pts = np.stack([X[mask], Y[mask], Z[mask]], axis=1)
    M = len(pts)
    dV = (4.0 / 3.0) * math.pi * (a ** 3) / M
    a_eff = (3.0 * dV / (4.0 * math.pi)) ** (1.0 / 3.0)
    ze = k * a_eff
    g_self = (-1.0 / 3.0 + (2.0 / 3.0) * ((1.0 - 1j * ze) * np.exp(1j * ze) - 1.0)) / (k**2 * dV)
    diff = pts[:, None, :] - pts[None, :, :]
    dist = np.linalg.norm(diff, axis=2)
    np.fill_diagonal(dist, 1.0)
    u = k * dist
    rhat = diff / dist[:, :, None]
    pref = np.exp(1j * u) / (4.0 * math.pi * (k ** 2) * (dist ** 3))
    eye3 = np.eye(3)[None, None, :, :]
    rr = rhat[:, :, :, None] * rhat[:, :, None, :]
    G0 = (pref * (-1.0 + 1j * u + u**2))[:, :, None, None] * eye3 + (pref * (3.0 - 3j * u - u**2))[:, :, None, None] * rr
    idx = np.arange(M)
    G0[idx, idx, :, :] = g_self * np.eye(3)
    ImG0 = G0.imag.copy()
    ImG0[idx, idx, :, :] = (k / (6.0 * math.pi)) * np.eye(3)

    def eval_ImG0(dv):
        d = np.linalg.norm(dv, axis=2)
        zero = d < 1e-15 * a
        ds = np.where(zero, 1.0, d)
        uu = k * ds; rh = dv / ds[:, :, None]
        pf = np.exp(1j * uu) / (4.0 * math.pi * (k**2) * (ds**3))
        out = ((pf * (-1.0 + 1j * uu + uu**2)).imag[:, :, None, None] * eye3
               + (pf * (3.0 - 3j * uu - uu**2)).imag[:, :, None, None] * (rh[:, :, :, None] * rh[:, :, None, :]))
        out[zero] = (k / (6.0 * math.pi)) * np.eye(3)
        return out

    dz = 1e-6 * a
    ez = np.zeros_like(diff); ez[:, :, 2] = dz
    dImG0 = (eval_ImG0(diff + ez) - eval_ImG0(diff - ez)) / (2.0 * dz)
    G0_m = G0.transpose(0, 2, 1, 3).reshape(3 * M, 3 * M)
    ImG0_m = ImG0.transpose(0, 2, 1, 3).reshape(3 * M, 3 * M)
    dImG0_m = dImG0.transpose(0, 2, 1, 3).reshape(3 * M, 3 * M)
    eps_v = np.where(pts[:, 2] >= 0.0, eps_A, eps_B)
    V_d = np.repeat(k**2 * (eps_v - 1.0) * dV, 3)
    T_m = np.linalg.solve(np.eye(3 * M, dtype=complex) - V_d[:, None] * G0_m, np.diag(V_d))
    TT = T_m @ ImG0_m @ T_m.conj().T
    ImT = (T_m - T_m.conj().T) / (2j)
    return float(np.trace(dImG0_m @ TT).imag), float(np.trace(ImG0_m @ (ImT - TT)).real)


# ==============================================================================
# Exact Analytic Helpers: Mie Spheres, 1st-Born Milton Kernel, Kirchhoff-Fresnel
# ==============================================================================
def mie_exact_T(l, k, a, eps):
    x = k * a
    nin = np.sqrt(complex(eps))
    if nin.imag < 0:
        nin = -nin
    xin = nin * x
    jx = spherical_jn(l, x); psix = jx + x * spherical_jn(l, x, derivative=True)
    hx = spherical_hn1(l, x); xix = hx + x * spherical_hn1(l, x, derivative=True)
    ji = spherical_jn(l, xin); psii = ji + xin * spherical_jn(l, xin, derivative=True)
    TM = -(ji * psix - jx * psii) / (ji * xix - hx * psii)
    TN = -(eps * ji * psix - jx * psii) / (eps * ji * xix - hx * psii)
    return TM, TN


def born_I_AB(u):
    """Exact 1st-Born VSW calculation of Milton's dimensionless integral I_AB(u)."""
    Lmax = max(4, int(math.ceil(u + 4.0 * u**(1.0 / 3.0) + 4.0)))
    gq, gw = np.polynomial.legendre.leggauss(max(24, int(2 * u + 20)))
    s = 0.5 * (gq + 1.0); ws = 0.5 * gw
    gq_t, gw_t = np.polynomial.legendre.leggauss(max(24, Lmax + 12))
    tA = 0.25 * math.pi * (gq_t + 1.0); wtA = 0.25 * math.pi * gw_t
    tB = 0.5 * math.pi + 0.25 * math.pi * (gq_t + 1.0); wtB = 0.25 * math.pi * gw_t
    tq = np.concatenate([tA, tB]); wtq = np.concatenate([wtA, wtB])
    chi_t = np.concatenate([np.ones_like(tA), 1j * np.ones_like(tB)])
    st = np.sin(tq); z = u * s
    ls_all = np.arange(1, Lmax + 1)
    j_q = np.array([spherical_jn(l, z) for l in ls_all])
    dj_q = np.array([spherical_jn(l, z, derivative=True) for l in ls_all])
    j_oz = j_q / z[None, :]; psi_oz = j_oz + dj_q
    sll = np.sqrt(ls_all * (ls_all + 1.0))

    B_MM_r = np.einsum("q,lq,kq->lk", ws * s**2, j_q, j_q)
    B_NN_r_rad = np.einsum("q,lq,kq->lk", ws * s**2, j_oz * sll[:, None], j_oz * sll[:, None])
    B_NN_r_tan = np.einsum("q,lq,kq->lk", ws * s**2, psi_oz, psi_oz)
    B_MN_r = np.einsum("q,lq,kq->lk", ws * s**2, j_q, psi_oz)

    phi_F = 0.0
    for m in range(0, Lmax + 1):
        ls = np.arange(max(1, m), Lmax + 1)
        idx = ls - 1; nL = len(ls)
        Th = np.empty((nL, len(tq))); Th_n = np.empty((nL, len(tq))); dTh_n = np.empty((nL, len(tq)))
        for i, l in enumerate(ls):
            Tv, dTv = assoc_legendre_norm_and_deriv(l, m, tq)
            sl = math.sqrt(l * (l + 1))
            Th[i] = Tv; Th_n[i] = Tv / sl; dTh_n[i] = dTv / sl
        cW = chi_t * wtq
        B_MM_t = np.einsum("q,lq,kq->lk", cW * st, dTh_n, dTh_n) + np.einsum("q,lq,kq->lk", cW * (m**2) / st, Th_n, Th_n)
        B_NN_t_rad = np.einsum("q,lq,kq->lk", cW * st, Th, Th)
        B_MN_t = -1j * m * (np.einsum("q,lq,kq->lk", cW, Th_n, dTh_n) + np.einsum("q,lq,kq->lk", cW, dTh_n, Th_n))
        if m == 0:
            TM = 1j * (u**3) * (B_MM_r * B_MM_t)
            TN = 1j * (u**3) * (B_NN_r_rad * B_NN_t_rad + B_NN_r_tan * B_MM_t)
            DM, DN = Dz_block(0, Lmax, u)
            phi_F += np.trace(DM @ (TM @ TM.conj().T)).imag + np.trace(DN @ (TN @ TN.conj().T)).imag
        else:
            sl_r = np.ix_(idx, idx)
            B = np.zeros((2 * nL, 2 * nL), dtype=complex)
            B[:nL, :nL] = B_MM_r[sl_r] * B_MM_t
            B[nL:, nL:] = B_NN_r_rad[sl_r] * B_NN_t_rad + B_NN_r_tan[sl_r] * B_MM_t
            B[:nL, nL:] = B_MN_r[sl_r] * B_MN_t
            B[nL:, :nL] = -B[:nL, nL:].T
            T = 1j * (u**3) * B
            D = Dz_block(m, Lmax, u)
            phi_F += 2.0 * np.trace(D @ (T @ T.conj().T)).imag
    return 4.0 * math.pi * phi_F


def kirchhoff_fresnel_limit(T_hot=300.0):
    """Exact Kirchhoff-Fresnel geometric-optics recoil force & power for a=1 um Au-SiO2."""
    ws = np.linspace(1e11, 8e14, 8000); dw = ws[1] - ws[0]
    nb = 1.0 / np.expm1(HBAR * ws / (KB * T_hot))
    gq, gw = np.polynomial.legendre.leggauss(48)
    mu = 0.5 * (gq + 1.0); wmu = 0.5 * gw

    def emiss(eps):
        kz = np.sqrt(eps[:, None] - (1.0 - mu[None, :]**2) + 0j)
        kz = np.where(kz.imag < 0, -kz, kz)
        rs = (mu[None, :] - kz) / (mu[None, :] + kz)
        rp = (eps[:, None] * mu[None, :] - kz) / (eps[:, None] * mu[None, :] + kz)
        return 1.0 - 0.5 * (np.abs(rs)**2 + np.abs(rp)**2)

    eA = emiss(eps_SiO2(ws)); eB = emiss(eps_Au(ws))
    I_A = np.sum(dw * (HBAR * ws**3 / (4 * math.pi**2 * C0**2)) * nb * (eA @ (2 * mu * wmu)))
    I_B = np.sum(dw * (HBAR * ws**3 / (4 * math.pi**2 * C0**2)) * nb * (eB @ (2 * mu * wmu)))
    p_A = np.sum(dw * (HBAR * ws**3 / (4 * math.pi**2 * C0**3)) * nb * (eA @ (2 * mu**2 * wmu)))
    p_B = np.sum(dw * (HBAR * ws**3 / (4 * math.pi**2 * C0**3)) * nb * (eB @ (2 * mu**2 * wmu)))
    a1 = 1e-6
    F1 = -math.pi * a1**2 * (p_A - p_B)
    P1 = 2.0 * math.pi * a1**2 * (I_A + I_B)
    F_bb_hem1 = -(2.0 / 3.0) * math.pi * a1**2 * SIGMA_SB * T_hot**4 / C0
    return F1, P1, F_bb_hem1


def mie_sio2_power(a, T_hot=300.0):
    ws = np.linspace(2e12, 5.5e14, 240); dw = ws[1] - ws[0]
    nb = 1.0 / np.expm1(HBAR * ws / (KB * T_hot))
    P = 0.0
    for w, n in zip(ws, nb):
        k = w / C0; x = k * a; eps = eps_SiO2(w)
        Lmax = int(x + 4.0 * x**(1.0 / 3.0) + 6)
        phi_P = 0.0
        for l in range(1, Lmax + 1):
            TM, TN = mie_exact_T(l, k, a, eps)
            phi_P += (2 * l + 1) * ((-TM.real - abs(TM)**2) + (-TN.real - abs(TN)**2))
        P += dw * (2.0 * HBAR / math.pi) * w * n * phi_P
    return P


# ==============================================================================
# Parallel frequency-integration driver
# ==============================================================================
def build_wgrid_sio2(n_per_panel=5, w_max=5.5e14):
    if w_max <= 4.1e14:
        edges = [2e12, 3.5e13, 7.5e13, 9.2e13, 1.10e14, 1.55e14, 1.92e14, 2.15e14, 2.40e14, 3.0e14, w_max]
    else:
        edges = [2e12, 3e13, 7.2e13, 8.8e13, 1.05e14, 1.40e14, 1.65e14,
                 1.92e14, 2.12e14, 2.35e14, 2.65e14, 3.8e14, w_max]
    ws, wts = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        gq, gw = np.polynomial.legendre.leggauss(n_per_panel)
        ws.append(0.5 * (hi - lo) * gq + 0.5 * (hi + lo))
        wts.append(0.5 * (hi - lo) * gw)
    return np.concatenate(ws), np.concatenate(wts)


def build_wgrid_drude(n_per_panel=5):
    edges = [1e12, 1.5e13, 4e13, 8e13, 1.4e14, 2.2e14, 3.5e14, 5.5e14]
    ws, wts = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        gq, gw = np.polynomial.legendre.leggauss(n_per_panel)
        ws.append(0.5 * (hi - lo) * gq + 0.5 * (hi + lo))
        wts.append(0.5 * (hi - lo) * gw)
    return np.concatenate(ws), np.concatenate(wts)


def _worker_eval(args):
    model, a, w = args
    k = w / C0; x = k * a
    if model == "A":
        eA, eB = eps_SiO2(w), eps_Au(w)
    elif model == "B":
        eA, eB = 3.633 + 0j, eps_Au(w)
    elif model == "C_Au":
        eA, eB = eps_SiO2(w), eps_ideal_Au(w)
    else:
        raise ValueError(model)

    nA = abs(np.sqrt(eA).real)
    buf_ratio = 1.35 if x <= 1.5 else max(1.15, min(1.35, 1.0 + 1.5 / x))
    if x < 0.04:
        Lmax, m_max, L_dtn = 3, 2, 12
        gp = dict(n_r_bulk=6, n_r_skin=6, n_r_buf=4, n_t_A=8, n_t_B_bulk=5, n_t_B_skin=6, buf_ratio=buf_ratio)
    elif x < 0.20:
        Lmax, m_max, L_dtn = 5, 4, 12
        gp = dict(n_r_bulk=7, n_r_skin=7, n_r_buf=4, n_t_A=9, n_t_B_bulk=5, n_t_B_skin=7, buf_ratio=buf_ratio)
    else:
        Lmax = max(6, int(math.ceil(x + 3.2 * (x ** (1.0 / 3.0)) + 2.0)))
        m_max = min(Lmax, max(6, int(math.ceil(x + 2.8 * (x ** (1.0 / 3.0)) + 1.5))))
        L_dtn = max(Lmax + 2, 12)
        nr_b = max(8, min(18, int(math.ceil(x * max(1.4, nA) * 1.15))))
        nt_A = max(9, min(18, int(math.ceil(x * max(1.4, nA) * 1.15))))
        nr_buf = max(4, min(6, int(math.ceil((buf_ratio - 1.0) * x * 2.0 + 3))))
        gp = dict(n_r_bulk=nr_b, n_r_skin=7, n_r_buf=nr_buf, n_t_A=nt_A, n_t_B_bulk=5, n_t_B_skin=7, buf_ratio=buf_ratio)

    sub_vac = (x < 0.005) and (model == "B")
    r = compute_flux(a, k, eA, eB, Lmax=Lmax, m_max=m_max, L_dtn=L_dtn,
                     grid_params=gp, mode="total", sub_vac=sub_vac)
    return r["phi_F"], r["phi_P"], r["f_NN"], r["f_MN"], r["f_MM"], r["phi_F_R"]


def integrate_model_radius(ex, model, a_nm, ws, wts):
    a = a_nm * 1e-9
    arr = np.array(list(ex.map(_worker_eval, [(model, a, float(w)) for w in ws])))
    nb = 1.0 / np.expm1(HBAR * ws / (KB * 300.0))
    pref = (2.0 * HBAR / math.pi) * wts * nb
    Fz = float(np.sum(pref * arr[:, 0]))
    Pr = float(np.sum(pref * ws * arr[:, 1]))
    Fnn = float(np.sum(pref * arr[:, 2]))
    Fmn = float(np.sum(pref * arr[:, 3]))
    Fmm = float(np.sum(pref * arr[:, 4]))
    FzR = float(np.sum(pref * arr[:, 5]))
    return Fz, Pr, Fnn, Fmn, Fmm, FzR


def main():
    t0 = time.time()
    n_workers = min(32, os.cpu_count() or 1)
    print(f"PC-008881 Verification Suite (workers={n_workers})")
    print("=" * 78)

    # ------------------------------------------------------------------
    # 1. Exact VSW Operator Bound & 1st-Born Milton (2024) Verification
    # ------------------------------------------------------------------
    print("\n[1] Operator Identity, Energy-Momentum Bound & Exact 1st-Born Milton Kernel")
    # Verify M_cos = -i D_z / k has eigenvalues strictly in [-1, 1]
    max_eig = 0.0
    for m in (0, 1, 2):
        D = Dz_block(m, 8, 1.0)
        mats = list(D) if m == 0 else [D]
        for mat in mats:
            M_cos = -1j * mat
            assert np.allclose(M_cos, M_cos.conj().T, atol=1e-14), "M_cos must be Hermitian"
            max_eig = max(max_eig, float(np.max(np.abs(np.linalg.eigvalsh(M_cos)))))
    print(f"  Max |eig(M_cos)| = {max_eig:.6f} <= 1.0  (proves |Phi_F| <= (w/c)*Phi_P => |F_z| <= P/c)")
    assert max_eig < 1.0 + 1e-12

    I_small = born_I_AB(0.01)
    r_small = I_small / (-(2.0 * math.pi / 27.0) * (0.01 ** 8))
    I_large = born_I_AB(15.0)
    r_large = I_large / (-0.927 * (15.0 ** 4))
    print(f"  1st-Born I_AB(0.01) / (-2pi/27 u^8) = {r_small:.6f}")
    print(f"  1st-Born I_AB(15.0) / (-0.927 u^4)  = {r_large:.6f}")
    assert abs(r_small - 1.0) < 5e-4
    assert abs(r_large - 1.0) < 0.03

    # ------------------------------------------------------------------
    # 2. Rigorous Solver Validation Suite
    # ------------------------------------------------------------------
    print("\n[2] Non-Perturbative Maxwell Solver Validation")
    # 2a. Homogeneous gold Mie spheres (a = 5 nm to 10 um, a/delta up to 417)
    w_test = 1.0e14; k_test = w_test / C0; e_au = eps_Au(w_test)
    delta_au = 1.0 / (k_test * np.sqrt(e_au).imag)
    for a_nm in (5.0, 30.0, 1000.0, 10000.0):
        a_m = a_nm * 1e-9; x = k_test * a_m
        buf = 1.35 if x <= 1.5 else 1.15
        s_n, ia, t_n, ieq = make_graded_grid(a_m, delta_au, delta_au, x=x,
                                             n_r_bulk=8, n_r_skin=12, n_r_buf=5,
                                             n_t_A=8, n_t_B_bulk=6, n_t_B_skin=6, buf_ratio=buf)
        TM0, TN0 = solve_mode_m0(s_n, ia, t_n, ieq, x * buf, e_au, e_au, 3, L_dtn=10)
        if a_nm < 20.0:
            TM0v, TN0v = solve_mode_m0(s_n, ia, t_n, ieq, x * buf, 1.0, 1.0, 3, L_dtn=10)
            TM0 = TM0 - TM0v; TN0 = TN0 - TN0v
        tm_ex, tn_ex = mie_exact_T(1, k_test, a_m, e_au)
        err_M = abs(TM0[0, 0] - tm_ex) / abs(tm_ex)
        err_N = abs(TN0[0, 0] - tn_ex) / abs(tn_ex)
        print(f"  Homogeneous Au a={a_nm:7.1f}nm (a/delta={a_m/delta_au:5.1f}): err(T1^M)={err_M:.2e}, err(T1^N)={err_N:.2e}")
        assert err_N < 1e-4 and err_M < 1e-3

    # 2b. Lossless high-contrast Janus sphere unitarity/passivity
    r_ll = compute_flux(1.0, 1.2, 4.0, 9.0, Lmax=6, L_dtn=14)
    print(f"  Lossless Janus (eps=4,9, x=1.2): Phi_F={r_ll['phi_F']:.2e}, Phi_P={r_ll['phi_P']:.2e}")
    assert abs(r_ll["phi_F"]) < 1e-11 and abs(r_ll["phi_P"]) < 1e-11

    # 2c. Weak-chi Born limit
    r_b = compute_flux(0.01, 1.0, 1.0 + 1e-5, 1.0 + 1e-5j, Lmax=3, L_dtn=6, mode="scattered")
    exp_b = -(1.0 / 54.0) * 1e-10 * (0.01 ** 7)
    print(f"  Weak-chi Born ratio = {r_b['phi_F'] / exp_b:.6f}")
    assert abs(r_b["phi_F"] / exp_b - 1.0) < 2e-4

    # 2d. Independent electrostatic Laplace FEM cross-check at a = 10 nm
    for w_lap in (8.5e13, 2.25e14):
        k_l = w_lap / C0
        f_lap = laplace_electrostatic_fNN(10e-9, k_l, eps_SiO2(w_lap), eps_Au(w_lap))
        r_mx = compute_flux(10e-9, k_l, eps_SiO2(w_lap), eps_Au(w_lap), Lmax=3, m_max=2, L_dtn=16)
        rat = r_mx["f_NN"] / f_lap
        print(f"  Laplace vs Maxwell f_NN (a=10nm, w={w_lap:.2e}): Laplace={f_lap:+.5e}, Maxwell={r_mx['f_NN']:+.5e}, ratio={rat:.6f}")
        assert abs(rat - 1.0) < 2e-3 and f_lap > 0.0

    # 2e. Independent 3D Cartesian Lippmann-Schwinger VIE cross-check (zero shared code)
    pf_vie6, _ = vie_3d_cartesian(1.0, 0.8, 1.5 + 0j, 2.5 + 1.5j, N=6)
    pf_vie8, _ = vie_3d_cartesian(1.0, 0.8, 1.5 + 0j, 2.5 + 1.5j, N=8)
    r_mod = compute_flux(1.0, 0.8, 1.5 + 0j, 2.5 + 1.5j, Lmax=6, L_dtn=14)
    print(f"  3D Cartesian VIE vs Axi FEM (eps=1.5, 2.5+1.5i, x=0.8): N=6 -> {pf_vie6:+.5e} ({pf_vie6/r_mod['phi_F']:.3f}), "
          f"N=8 -> {pf_vie8:+.5e} ({pf_vie8/r_mod['phi_F']:.3f}), Axi FEM = {r_mod['phi_F']:+.5e}")
    assert abs(pf_vie8 / r_mod["phi_F"] - 1.0) < 0.08
    assert abs(pf_vie8 - r_mod["phi_F"]) < abs(pf_vie6 - r_mod["phi_F"])

    # 2f. Triple-junction convergence (buffer ratio, L_dtn, mesh refinement) at a=10nm, w=2.25e14
    w_spp = 2.25e14; k_spp = w_spp / C0
    r_l10 = compute_flux(10e-9, k_spp, eps_SiO2(w_spp), eps_Au(w_spp), Lmax=3, m_max=2, L_dtn=10)
    r_l16 = compute_flux(10e-9, k_spp, eps_SiO2(w_spp), eps_Au(w_spp), Lmax=3, m_max=2, L_dtn=16)
    gp_x2 = dict(n_r_bulk=14, n_r_skin=14, n_r_buf=9, n_t_A=18, n_t_B_bulk=12, n_t_B_skin=14, buf_ratio=1.25)
    r_x2 = compute_flux(10e-9, k_spp, eps_SiO2(w_spp), eps_Au(w_spp), Lmax=3, m_max=2, L_dtn=16, grid_params=gp_x2)
    err_dtn = abs(r_l10["phi_F"] - r_l16["phi_F"]) / abs(r_l16["phi_F"])
    err_msh = abs(r_l16["phi_F"] - r_x2["phi_F"]) / abs(r_x2["phi_F"])
    print(f"  Triple-junction conv (10nm, SPP): L_dtn 10 vs 16 = {err_dtn:.2e}; buf/mesh x1 vs x2 = {err_msh:.2e}")
    assert err_dtn < 1e-4 and err_msh < 2e-3

    # ------------------------------------------------------------------
    # 3. Exact Kirchhoff-Fresnel Limit & Homogeneous SiO2 Mie Power
    # ------------------------------------------------------------------
    print("\n[3] Exact Kirchhoff-Fresnel Limit & Homogeneous Mie SiO2 Power (T'=300K, T=0K)")
    F_kirch_1um, P_kirch_1um, F_bb_hem_1um = kirchhoff_fresnel_limit(300.0)
    P_mie_1um = 0.5 * mie_sio2_power(1e-6, 300.0)
    P_mie_10um = 0.5 * mie_sio2_power(10e-6, 300.0)
    print(f"  Kirchhoff-Fresnel (a=1 um): F_Kirch = {F_kirch_1um:+.6e} N, P_Kirch = {P_kirch_1um:.6e} W, eta = {-F_kirch_1um/(P_kirch_1um/C0):.5f}")
    print(f"  Ideal blackbody hemisphere (a=1 um): F_BB-hem = {F_bb_hem_1um:+.6e} N (10 um: {F_bb_hem_1um*100:+.4e} N)")
    print(f"  0.5 * P_Mie(SiO2): a=1 um -> {P_mie_1um:.4e} W ({P_mie_1um/P_kirch_1um:.3f}x P_Kirch); a=10 um -> {P_mie_10um:.4e} W ({P_mie_10um/(100*P_kirch_1um):.3f}x P_Kirch)")
    assert abs(F_kirch_1um - (-2.646525e-18)) / 2.646525e-18 < 1e-3

    # ------------------------------------------------------------------
    # 4. Full Non-Perturbative Radius Sweeps (Models A, B, C_Au)
    #    Submitted in a single LPT-sorted batch to eliminate straggler idle time!
    # ------------------------------------------------------------------
    ws_A6, wts_A6 = build_wgrid_sio2(n_per_panel=5, w_max=5.5e14)   # 60 pts (a <= 4 um)
    ws_A5, wts_A5 = build_wgrid_sio2(n_per_panel=4, w_max=4.0e14)   # 40 pts (a >= 6 um; >4.0e14 tail < 0.2%)
    ws_B, wts_B = build_wgrid_drude(n_per_panel=5)                  # 35 pts (smooth Drude integrand)

    nb_B = 1.0 / np.expm1(HBAR * ws_B / (KB * 300.0))
    C7_milton = float((2.0 * HBAR / math.pi) * np.sum(wts_B * nb_B * (-(1.0 / 54.0) * 2.633 * eps_Au(ws_B).imag * (ws_B / C0)**8)))
    print(f"\n  Milton 2nd-order Born small-a (chi_A=2.633, Drude Au): C7 = {C7_milton:+.5e} N/m^7 (F_Born(1um)={C7_milton*1e-42:+.4e} N)")

    radii_A = [2.0, 10.0, 20.0, 40.0, 80.0, 150.0, 300.0, 650.0,
               1000.0, 1150.0, 1300.0, 1350.0, 2000.0, 4000.0, 6000.0, 10000.0]
    radii_B = [1.0, 5.0, 10.0, 30.0, 50.0, 150.0, 1000.0, 2000.0, 4000.0]
    radii_C = [10.0, 80.0, 1000.0, 2000.0, 4000.0]

    # Build unified job list sorted by descending size parameter x = (w/C0)*a (LPT schedule)
    job_keys = []
    job_args = []
    grids = {}
    for a_nm in radii_A:
        ws_u, wts_u = (ws_A6, wts_A6) if a_nm <= 4000.0 else (ws_A5, wts_A5)
        grids[("A", a_nm)] = (ws_u, wts_u)
        for iw, w in enumerate(ws_u):
            job_keys.append(("A", a_nm, iw))
            job_args.append(("A", a_nm * 1e-9, float(w)))
    for a_nm in radii_B:
        grids[("B", a_nm)] = (ws_B, wts_B)
        for iw, w in enumerate(ws_B):
            job_keys.append(("B", a_nm, iw))
            job_args.append(("B", a_nm * 1e-9, float(w)))
    for a_nm in radii_C:
        ws_u, wts_u = (ws_A6, wts_A6) if a_nm <= 4000.0 else (ws_A5, wts_A5)
        grids[("C_Au", a_nm)] = (ws_u, wts_u)
        for iw, w in enumerate(ws_u):
            job_keys.append(("C_Au", a_nm, iw))
            job_args.append(("C_Au", a_nm * 1e-9, float(w)))

    order = sorted(range(len(job_args)), key=lambda i: job_args[i][1] * job_args[i][2], reverse=True)
    ordered_args = [job_args[i] for i in order]

    print(f"\n  Dispatching {len(ordered_args)} (model, a, w) solves in single LPT batch across {n_workers} workers...", flush=True)
    t_batch = time.time()
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        ordered_res = list(ex.map(_worker_eval, ordered_args, chunksize=1))
    print(f"  Batch completed in {time.time() - t_batch:.1f}s.", flush=True)

    # Reassemble frequency arrays per (model, a_nm)
    raw = {k: np.empty((len(v[0]), 6), dtype=float) for k, v in grids.items()}
    for pos, orig_idx in enumerate(order):
        mdl, a_nm, iw = job_keys[orig_idx]
        raw[(mdl, a_nm)][iw] = ordered_res[pos]

    def reduce_radius(mdl, a_nm):
        ws_u, wts_u = grids[(mdl, a_nm)]
        arr = raw[(mdl, a_nm)]
        nb = 1.0 / np.expm1(HBAR * ws_u / (KB * 300.0))
        pref = (2.0 * HBAR / math.pi) * wts_u * nb
        return (
            float(np.sum(pref * arr[:, 0])),
            float(np.sum(pref * ws_u * arr[:, 1])),
            float(np.sum(pref * arr[:, 2])),
            float(np.sum(pref * arr[:, 3])),
            float(np.sum(pref * arr[:, 4])),
            float(np.sum(pref * arr[:, 5])),
        )

    # --- Model A: Realistic Au-SiO2 ---
    print("\n[4] Model A: Realistic Drude Au + 3-Lorentz SiO2 (T'=300K, T=0K)")
    res_A = {}
    prev = None
    for a_nm in radii_A:
        Fz, Pr, Fnn, Fmn, Fmm, FzR = reduce_radius("A", a_nm)
        eta = -Fz / (Pr / C0)
        assert abs(Fz) <= Pr / C0, f"Photon momentum bound violated at {a_nm} nm!"
        p_loc = math.log(abs(Fz / prev[1])) / math.log(a_nm / prev[0]) if (prev and Fz * prev[1] > 0) else float("nan")
        res_A[a_nm] = (Fz, Pr, Fnn, Fmn, Fmm, eta, p_loc)
        print(f"  a={a_nm:7.1f}nm: Fz={Fz:+.4e} N (p={p_loc:5.2f}), NN={Fnn:+.2e}, MN={Fmn:+.2e}, MM={Fmm:+.2e}, P={Pr:.3e} W, eta={eta:+.4f}")
        prev = (a_nm, Fz)

    C7_2nm = res_A[2.0][0] / (2e-9 ** 7)
    C7_10nm = res_A[10.0][0] / (10e-9 ** 7)
    print(f"  Small-a a^7 prefactor: C7(2nm)={C7_2nm:+.4e}, C7(10nm)={C7_10nm:+.4e} N/m^7")
    assert 9.5e22 < C7_2nm < 1.02e23
    for a_chk in (10.0, 20.0, 40.0, 80.0, 150.0, 300.0):
        assert 6.90 <= res_A[a_chk][6] <= 7.03, f"Expected a^7 at {a_chk}nm, got p={res_A[a_chk][6]}"
    assert res_A[1000.0][0] > 0 and res_A[1300.0][0] > 0 and res_A[1350.0][0] < 0 and res_A[10000.0][0] < 0
    a_c_nm = 1300.0 + 50.0 * res_A[1300.0][0] / (res_A[1300.0][0] - res_A[1350.0][0])
    print(f"  Sign-reversal radius a_c = {a_c_nm:.1f} nm ({a_c_nm/1000.0:.3f} um)")
    assert 1280.0 <= a_c_nm <= 1340.0
    p_2_10 = math.log(abs(res_A[10000.0][0] / res_A[2000.0][0])) / math.log(10.0 / 2.0)
    p_6_10 = res_A[10000.0][6]
    kirch_frac_10 = res_A[10000.0][0] / (F_kirch_1um * 100.0)
    print(f"  Average exponent p(2..10 um) = {p_2_10:.2f}; local p(6..10 um) = {p_6_10:.2f}; Fz(10um)/F_Kirch = {kirch_frac_10:.3f}")
    assert 2.95 <= p_2_10 <= 3.20
    assert 2.20 <= p_6_10 <= 2.55
    assert 0.60 <= kirch_frac_10 <= 0.66
    P_over_c_1um = res_A[1000.0][1] / C0
    P_over_c_10um = res_A[10000.0][1] / C0
    print(f"  Photon-momentum bound P_rad/c: 1 um -> {P_over_c_1um:.3e} N (< Reid Fig.1 3.9e-18 N!); 10 um -> {P_over_c_10um:.3e} N (< Reid Fig.1 ideal 1.27e-15 N!)")
    assert P_over_c_1um < 3.9e-18 and P_over_c_10um < 1.27e-15

    # --- Model B: Milton's Dispersionless Dielectric (eps_A = 3.633) + Drude Au ---
    print("\n[5] Model B: Dispersionless Dielectric (eps_A=3.633) + Drude Au (T'=300K, T=0K)")
    res_B = {}
    prev = None
    for a_nm in radii_B:
        Fz, Pr, Fnn, Fmn, Fmm, _ = reduce_radius("B", a_nm)
        p_loc = math.log(abs(Fz / prev[1])) / math.log(a_nm / prev[0]) if prev else float("nan")
        rat_born = Fz / (C7_milton * (a_nm * 1e-9) ** 7)
        res_B[a_nm] = (Fz, Pr, p_loc, rat_born)
        print(f"  a={a_nm:7.1f}nm: Fz={Fz:+.4e} N (p={p_loc:5.2f}, F/F_Born={rat_born:.2e}), P={Pr:.3e} W")
        prev = (a_nm, Fz)
    assert res_B[1.0][3] < 5e-6 and res_B[1.0][0] < 0.0
    assert res_B[50.0][2] > 8.0 and res_B[150.0][2] < 7.6 and res_B[4000.0][2] < 2.6

    # --- Model C_Au: Ideal Lossless Metal (wp=1.37e16, gam=0) + 3-Lorentz SiO2 ---
    print("\n[6] Model C_Au: Ideal Lossless Metal (wp=1.37e16, gam=0) + 3-Lorentz SiO2")
    res_C = {}
    for a_nm in radii_C:
        Fz, Pr, _, _, _, _ = reduce_radius("C_Au", a_nm)
        diff_pct = 100.0 * (res_A[a_nm][0] - Fz) / abs(Fz)
        res_C[a_nm] = (Fz, Pr)
        print(f"  a={a_nm:7.1f}nm: Fz(ideal)={Fz:+.4e} N vs Fz(Drude Au)={res_A[a_nm][0]:+.4e} N (diff={diff_pct:+.2f}%)")
    assert abs(res_A[10.0][0] / res_C[10.0][0] - 1.0) < 0.02
    assert abs(res_A[4000.0][0] / res_C[4000.0][0] - 1.0) < 0.02
    assert 0.90 < res_A[80.0][0] / res_C[80.0][0] < 0.97

    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
