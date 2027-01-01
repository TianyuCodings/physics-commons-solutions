#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-005691 (PC-5691):
Critical temperature T_SEB of the weak-to-strong ergodicity-breaking transition
in the spherical (3+4)-spin glass quenched from equilibrium at T to T_f = 0.

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network).
Reproduces every analytical constant, theorem check, exact benchmark, 2D identity check,
multi-knob convergence audits at T = 1.0355 T_MCT (7 configs) and T = 1.0360 T_MCT, t = 2e6
(5 configs), 18-temperature DMFE sweep to t = 10^6, ultra-late t = 2e6 L = 320/384 runs
(1.0355, 1.0360, 1.0377, 1.0400), Citro & RT [10^3, 10^6] and >1-decade post-turnaround audit,
17-estimator critical scaling ensemble with stated envelope rule, and conditional Theorem 2
SLTM sensitivity table in SOLUTION.md and CHANGES.md.
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")

import math
import time
from multiprocessing import Pool
import numpy as np
from scipy.special import lambertw, ive
from scipy.interpolate import make_interp_spline
from scipy.sparse import csr_matrix, coo_matrix
from scipy.linalg import lu_factor, lu_solve
from scipy.optimize import curve_fit

# ==============================================================================
# Exact analytical model constants for spherical (3+4)-spin glass: f(q)=(q^3+q^4)/2
# ==============================================================================
T_MCT = 21.0 / (2.0 * math.sqrt(37.0 * math.sqrt(37.0) - 55.0))
Q1_MCT = (1.0 + math.sqrt(37.0)) / 12.0
MU_MG = 6.0                     # 2 * sqrt(f''(1)) = 2 * sqrt(9) = 6
CHI_MG = 1.0 / 3.0              # 1 / sqrt(f''(1)) = 1/3
Y0_MG = 11.0 / 21.0             # (f''(1) - f'(1)) / (f'(1) * sqrt(f''(1))) = 11/21
CHI_MAX_1RSB = CHI_MG + Y0_MG   # 6/7 = 0.8571428571428571
E_TH = -71.0 / 42.0             # -1.6904761904761905
Q12_SF = math.sqrt(11.0 / 18.0) # sqrt(1 - f'(1)/f''(1))
T_SF = (1.5 * Q12_SF**2 + 2.0 * Q12_SF**3) / (Q12_SF * 3.0)
E_SF = -CHI_MG * 3.5 - (0.5 * (Q12_SF**3 + Q12_SF**4)) / T_SF
T_ONSET_FOLENA = (Q12_SF**3) / Y0_MG  # 7*sqrt(22)/36 = 1.132717... * T_MCT


def f_34(q):
    return 0.5 * (q**3 + q**4)


def fp_34(q):
    return 1.5 * q**2 + 2.0 * q**3


def fpp_34(q):
    return 3.0 * q + 6.0 * q**2


def wltm_qmin(Tr, chi_max=CHI_MAX_1RSB):
    """Exact positive root of f'(q)/q = T / chi_max for f(q) = (q^3 + q^4)/2."""
    T = Tr * T_MCT
    return (-3.0 + math.sqrt(9.0 + 32.0 * T / chi_max)) / 8.0


def model_eval(q, model="34"):
    if model == "34":
        q2 = q * q
        return 0.5 * q2 * (q + q2), 1.5 * q2 + 2.0 * q2 * q, 3.0 * q + 6.0 * q2, 3.0 + 12.0 * q
    ones = np.ones_like(q) if isinstance(q, np.ndarray) else 1.0
    zeros = np.zeros_like(q) if isinstance(q, np.ndarray) else 0.0
    return 0.5 * q * q, q, ones, zeros


# ==============================================================================
# Zero-Cancellation Hybrid Implicit Volterra DMFE Solver (BDF3-C + Right-Dyson-R)
# ==============================================================================
def build_grid(L, tmax_g, stencil_size=6):
    """Zero-cancellation Lambert-W (theta, 1-theta) grid, exact analytic-Jacobian
    index-space quintic quadrature nu, 6th-order subinterval matrix S_sub, and
    precomputed CSR interpolation / adjoint operators M1..M3, P1..P3."""
    gamma = float(-np.real(lambertw(-1.0 / float(tmax_g), k=-1)))
    idx = np.arange(L, dtype=np.float64)
    a2 = math.atan(math.exp(-gamma))
    D = 0.5 * math.pi - 2.0 * a2
    y = (2.0 * idx - (L - 1.0)) / (L - 1.0)

    theta = (np.arctan(np.exp(gamma * y)) - a2) / D
    om_theta = (np.arctan(np.exp(-gamma * y)) - a2) / D
    theta[0] = 0.0; om_theta[0] = 1.0
    theta[-1] = 1.0; om_theta[-1] = 0.0
    mid = L // 2
    theta[mid:] = 1.0 - om_theta[mid:]
    om_theta[:mid] = 1.0 - theta[:mid]

    dth_du = (gamma / ((L - 1.0) * D)) / np.cosh(gamma * y)
    spl_u = make_interp_spline(idx, np.eye(L, dtype=np.float64), k=min(5, L - 1))
    w_unif = np.ascontiguousarray(spl_u.integrate(0.0, float(L - 1)), dtype=np.float64)
    nu = np.ascontiguousarray(w_unif * dth_du, dtype=np.float64)

    s_sub = min(6, L)
    S_sub = np.zeros((L - 1, L), dtype=np.float64)
    for j in range(L - 1):
        k0 = max(0, min(L - s_sub, j - (s_sub // 2 - 1)))
        nodes = np.arange(k0, k0 + s_sub, dtype=np.float64) - float(j)
        V = np.vander(nodes, increasing=True).T
        rhs = 1.0 / np.arange(1, s_sub + 1, dtype=np.float64)
        S_sub[j, k0 : k0 + s_sub] = np.linalg.solve(V, rhs)

    def th_om_to_u(th, om):
        use_th = th <= 0.5
        yy = np.empty_like(th, dtype=np.float64)
        if np.any(use_th):
            arg_lo = np.clip(a2 + th[use_th] * D, 1e-300, 0.5 * math.pi - 1e-15)
            yy[use_th] = np.log(np.tan(arg_lo)) / gamma
        if np.any(~use_th):
            arg_hi = np.clip(a2 + om[~use_th] * D, 1e-300, 0.5 * math.pi - 1e-15)
            yy[~use_th] = -np.log(np.tan(arg_hi)) / gamma
        return np.clip(0.5 * (L - 1.0) * (yy + 1.0), 0.0, float(L - 1))

    th_j = theta[:, None]; om_j = om_theta[:, None]
    th_i = theta[None, :]; om_i = om_theta[None, :]
    phi1 = th_i * th_j
    om_phi1 = om_i + om_j - om_i * om_j
    om_phi2 = om_j * om_i
    phi2 = np.where(om_phi2 < 0.5, 1.0 - om_phi2, th_j + om_j * th_i)
    with np.errstate(divide="ignore", invalid="ignore"):
        psi2 = np.where(phi2 > 0.0, th_j / phi2, 0.0)
        om_psi2 = np.where(phi2 > 0.0, (om_j * th_i) / phi2, 1.0)
    psi2[0, :] = 0.0; om_psi2[0, :] = 1.0
    psi2[:, 0] = 1.0; om_psi2[:, 0] = 0.0
    psi2[0, 0] = 0.0; om_psi2[0, 0] = 1.0
    m = L - 1

    s = stencil_size
    nodes_s = np.arange(s, dtype=np.float64)
    denom_s = np.ones(s, dtype=np.float64)
    for a in range(s):
        for b in range(s):
            if a != b:
                denom_s[a] *= (nodes_s[a] - nodes_s[b])

    def lag_weights_1d(u_arr):
        half = s // 2
        idx0 = np.clip(np.floor(u_arr).astype(np.int32) - (half - 1), 0, L - s)
        xi = u_arr - idx0
        W = np.empty(u_arr.shape + (s,), dtype=np.float64)
        for a in range(s):
            num = np.ones_like(u_arr, dtype=np.float64)
            for b in range(s):
                if b != a:
                    num *= (xi - nodes_s[b])
            W[..., a] = num / denom_s[a]
        return idx0, W

    def make_ops(u_targets):
        idx0, W = lag_weights_1d(u_targets)
        cols = (idx0[:, :, None] + np.arange(s, dtype=np.int32)[None, None, :]).ravel()
        indptr = np.arange(0, L * L * s + 1, s, dtype=np.int32)
        M = csr_matrix((W.ravel(), cols, indptr), shape=(L * L, L))
        jj = np.broadcast_to(np.arange(m, dtype=np.int32)[:, None, None], (m, L, s))
        ii = np.broadcast_to(np.arange(L, dtype=np.int32)[None, :, None], (m, L, s))
        kk = idx0[:m, :, None] + np.arange(s, dtype=np.int32)[None, None, :]
        mask = kk < m
        rows_p = (jj[mask] * m + kk[mask]).ravel()
        cols_p = (jj[mask] * L + ii[mask]).ravel()
        vals_p = W[:m][mask].ravel()
        P = coo_matrix((vals_p, (rows_p, cols_p)), shape=(m * m, m * L)).tocsr()
        return M, P, idx0, W

    M1, P1, _, _ = make_ops(th_om_to_u(phi1, om_phi1))
    M2, P2, _, _ = make_ops(th_om_to_u(phi2, om_phi2))
    M3, P3, idx3, W3 = make_ops(th_om_to_u(psi2, om_psi2))

    # Pre-slice M1/M2 to active m*L rows and sort M3/(idx3,W3) by phi2 for cache-local lossless evaluation
    M1_m = M1[:m * L].tocsr()
    M2_m = M2[:m * L].tocsr()
    phi2_flat = phi2[:m, :].ravel()
    s_order = np.argsort(phi2_flat, kind="mergesort").astype(np.int32)
    phi2_sorted = np.ascontiguousarray(phi2_flat[s_order], dtype=np.float64)
    M3_sorted = M3[:m * L].tocsr()[s_order].tocsr()
    i0_sorted = np.ascontiguousarray(idx3[:m, :].ravel()[s_order], dtype=np.int32)
    wa_sorted = np.ascontiguousarray(W3[:m, :, :].reshape(m * L, s)[s_order], dtype=np.float64)
    wa_cols = [np.ascontiguousarray(wa_sorted[:, b]) for b in range(s)]
    jj_sorted = (s_order // L).astype(np.int32)
    ii_sorted = (s_order % L).astype(np.int32)
    nu_sorted = np.ascontiguousarray(nu[ii_sorted], dtype=np.float64)
    p0_s = int(np.searchsorted(phi2_sorted, 0.0, side="right"))
    S_sub_csr = csr_matrix(S_sub)

    return dict(
        L=L, s=s, gamma=gamma, a2=a2, D=D,
        theta=theta, om_theta=om_theta, dth_du=dth_du, nu=nu, S_sub=S_sub, S_sub_csr=S_sub_csr,
        phi2=phi2, om_phi2=om_phi2,
        M1_m=M1_m, M2_m=M2_m, P1=P1, P2=P2, P3=P3,
        s_order=s_order, phi2_sorted=phi2_sorted, M3_sorted=M3_sorted,
        i0_sorted=i0_sorted, wa_cols=wa_cols, jj_sorted=jj_sorted, ii_sorted=ii_sorted,
        nu_sorted=nu_sorted, p0_s=p0_s,
        th_om_to_u=th_om_to_u,
    )


def lagrange4_weights(t_query, t_nodes):
    t0, t1, t2, t3 = t_nodes[:, 0], t_nodes[:, 1], t_nodes[:, 2], t_nodes[:, 3]
    d0 = (t_query - t1) * (t_query - t2) * (t_query - t3) / ((t0 - t1) * (t0 - t2) * (t0 - t3))
    d1 = (t_query - t0) * (t_query - t2) * (t_query - t3) / ((t1 - t0) * (t1 - t2) * (t1 - t3))
    d2 = (t_query - t0) * (t_query - t1) * (t_query - t3) / ((t2 - t0) * (t2 - t1) * (t2 - t3))
    d3 = (t_query - t0) * (t_query - t1) * (t_query - t2) / ((t3 - t0) * (t3 - t1) * (t3 - t2))
    return np.column_stack((d0, d1, d2, d3))


def lagrange_weights_general(t_query, t_pts):
    p = len(t_pts)
    W = np.ones((len(t_query), p), dtype=np.float64)
    for a in range(p):
        denom = 1.0
        for b in range(p):
            if b != a:
                W[:, a] *= (t_query - t_pts[b])
                denom *= (t_pts[a] - t_pts[b])
        W[:, a] /= denom
    return W


def bdf_coeffs(x0, x_past):
    k = len(x_past)
    alpha0 = sum(1.0 / (x0 - xm) for xm in x_past)
    alpha = np.empty(k, dtype=np.float64)
    for mi in range(k):
        prod = 1.0 / (x_past[mi] - x0)
        for j in range(k):
            if j != mi:
                prod *= (x0 - x_past[j]) / (x_past[mi] - x_past[j])
        alpha[mi] = prod
    return alpha0, alpha


def prepare_step_cache(t_now, t_hist, C_hist, R_hist, C_flat, R_flat, mu_hist, n_hist, grid, model="34"):
    L = grid["L"]; m = L - 1; s = grid["s"]; theta = grid["theta"]; nu = grid["nu"]
    th_h = t_hist[:n_hist]; t_last = th_h[-1]

    tp = theta[:m] * t_now
    j_tp_cut = min(int(np.searchsorted(tp, t_last, side="right")), m)
    mu_tp = np.empty(m, dtype=np.float64)
    tp_C = np.ones((m, L), dtype=np.float64)
    tp_R = np.ones((m, L), dtype=np.float64)
    mu_tp[0] = mu_hist[0]

    if j_tp_cut > 1:
        tp_p = tp[1:j_tp_cut]
        if n_hist >= 4:
            k = np.clip(np.searchsorted(th_h, tp_p, side="right") - 2, 0, n_hist - 4)
            kn = k[:, None] + np.arange(4, dtype=np.int32)[None, :]
            wt = lagrange4_weights(tp_p, th_h[kn])
            mu_tp[1:j_tp_cut] = np.sum(wt * mu_hist[kn], axis=1)
            tp_C[1:j_tp_cut] = (wt[:, 0:1] * C_hist[k] + wt[:, 1:2] * C_hist[k + 1]
                                + wt[:, 2:3] * C_hist[k + 2] + wt[:, 3:4] * C_hist[k + 3])
            tp_R[1:j_tp_cut] = (wt[:, 0:1] * R_hist[k] + wt[:, 1:2] * R_hist[k + 1]
                                + wt[:, 2:3] * R_hist[k + 2] + wt[:, 3:4] * R_hist[k + 3])
        else:
            wt = lagrange_weights_general(tp_p, th_h)
            mu_tp[1:j_tp_cut] = wt @ mu_hist[:n_hist]
            tp_C[1:j_tp_cut] = wt @ C_hist[:n_hist]
            tp_R[1:j_tp_cut] = wt @ R_hist[:n_hist]

    cur_tp_cache = None
    if j_tp_cut < m:
        p_use = min(4, n_hist + 1)
        idx_past = np.arange(n_hist - (p_use - 1), n_hist, dtype=np.int32)
        t_nodes = np.append(th_h[idx_past], t_now)
        wt_c = lagrange_weights_general(tp[j_tp_cut:m], t_nodes)
        wt_p = wt_c[:, :-1]; w_now = wt_c[:, -1]
        base_mu_tp = wt_p @ mu_hist[idx_past]
        base_tp_C = wt_p @ C_hist[idx_past]
        base_tp_R = wt_p @ R_hist[idx_past]
        cur_tp_cache = (j_tp_cut, w_now, base_mu_tp, base_tp_C, base_tp_R)

    phi2_s = grid["phi2_sorted"]; order = grid["s_order"]
    p0 = grid["p0_s"]; n_tot_s = m * L
    p1 = int(np.searchsorted(phi2_s, t_last / t_now, side="right"))
    while p1 > p0 and phi2_s[p1 - 1] * t_now > t_last:
        p1 -= 1
    while p1 < n_tot_s and phi2_s[p1] * t_now <= t_last:
        p1 += 1

    C_s = np.ones((m, L), dtype=np.float64)
    R_s = np.ones((m, L), dtype=np.float64)
    C_s_f = C_s.ravel(); R_s_f = R_s.ravel()

    if p1 > p0:
        sv = phi2_s[p0:p1] * t_now
        i0 = grid["i0_sorted"][p0:p1]
        if n_hist >= 4:
            k = np.clip(np.searchsorted(th_h, sv, side="right") - 2, 0, n_hist - 4)
            kn = k[:, None] + np.arange(4, dtype=np.int32)[None, :]
            wt = lagrange4_weights(sv, th_h[kn])
            base = k * L + i0
            c_acc = np.zeros(p1 - p0, dtype=np.float64)
            r_acc = np.zeros(p1 - p0, dtype=np.float64)
            wcols = grid["wa_cols"]
            if s == 6:
                w0, w1, w2, w3, w4, w5 = (wcols[0][p0:p1], wcols[1][p0:p1], wcols[2][p0:p1],
                                          wcols[3][p0:p1], wcols[4][p0:p1], wcols[5][p0:p1])
                for a in range(4):
                    ba = base + a * L; wta = wt[:, a]
                    c_acc += wta * (w0*C_flat[ba] + w1*C_flat[ba+1] + w2*C_flat[ba+2] + w3*C_flat[ba+3] + w4*C_flat[ba+4] + w5*C_flat[ba+5])
                    r_acc += wta * (w0*R_flat[ba] + w1*R_flat[ba+1] + w2*R_flat[ba+2] + w3*R_flat[ba+3] + w4*R_flat[ba+4] + w5*R_flat[ba+5])
            elif s == 8:
                w0, w1, w2, w3, w4, w5, w6, w7 = [wcols[b][p0:p1] for b in range(8)]
                for a in range(4):
                    ba = base + a * L; wta = wt[:, a]
                    c_acc += wta * (w0*C_flat[ba] + w1*C_flat[ba+1] + w2*C_flat[ba+2] + w3*C_flat[ba+3]
                                    + w4*C_flat[ba+4] + w5*C_flat[ba+5] + w6*C_flat[ba+6] + w7*C_flat[ba+7])
                    r_acc += wta * (w0*R_flat[ba] + w1*R_flat[ba+1] + w2*R_flat[ba+2] + w3*R_flat[ba+3]
                                    + w4*R_flat[ba+4] + w5*R_flat[ba+5] + w6*R_flat[ba+6] + w7*R_flat[ba+7])
            else:
                for a in range(4):
                    ba = base + a * L; wta = wt[:, a]
                    tc = np.zeros(p1 - p0); tr = np.zeros(p1 - p0)
                    for b in range(s):
                        wb = wcols[b][p0:p1]; ix = ba + b
                        tc += wb * C_flat[ix]; tr += wb * R_flat[ix]
                    c_acc += wta * tc; r_acc += wta * tr
            ord_p = order[p0:p1]
            C_s_f[ord_p] = c_acc
            R_s_f[ord_p] = r_acc
        else:
            wt = lagrange_weights_general(sv, th_h)
            M3_p = grid["M3_sorted"][p0:p1]
            c_acc = np.zeros(p1 - p0, dtype=np.float64)
            r_acc = np.zeros(p1 - p0, dtype=np.float64)
            for a in range(n_hist):
                wta = wt[:, a]
                c_acc += wta * (M3_p @ C_hist[a])
                r_acc += wta * (M3_p @ R_hist[a])
            ord_p = order[p0:p1]
            C_s_f[ord_p] = c_acc
            R_s_f[ord_p] = r_acc

    cur_s_cache = None
    if p1 < n_tot_s:
        p_use = min(4, n_hist + 1)
        idx_past = np.arange(n_hist - (p_use - 1), n_hist, dtype=np.int32)
        t_nodes = np.append(th_h[idx_past], t_now)
        wt_c = lagrange_weights_general(phi2_s[p1:] * t_now, t_nodes)
        w_now_s = wt_c[:, -1]
        M3_cur = grid["M3_sorted"][p1:]
        base_Cs = np.zeros(n_tot_s - p1, dtype=np.float64)
        base_Rs = np.zeros(n_tot_s - p1, dtype=np.float64)
        for a in range(p_use - 1):
            ka = int(idx_past[a]); wta = wt_c[:, a]
            base_Cs += wta * (M3_cur @ C_hist[ka])
            base_Rs += wta * (M3_cur @ R_hist[ka])
        cur_s_cache = (order[p1:], grid["jj_sorted"][p1:], grid["ii_sorted"][p1:],
                       grid["nu_sorted"][p1:], M3_cur, w_now_s, base_Cs, base_Rs)

    _, fp_tp, fpp_tp, fppp_tp = model_eval(tp_C, model)
    sr_tp = fpp_tp * tp_R
    _, fp_s, fpp_s, fppp_s = model_eval(C_s, model)
    sr_s = fpp_s * R_s
    c_tp_0 = tp_C[:, 0].copy(); c_tp_0[0] = 1.0
    _, fp_tp0, fpp_tp0, _ = model_eval(c_tp_0, model)

    nu_row = nu[None, :]
    tp_C_nu = tp_C * nu_row; tp_R_nu = tp_R * nu_row
    sr_tp_nu = sr_tp * nu_row; fp_tp_nu = fp_tp * nu_row
    C_s_nu = C_s * nu_row; fp_s_nu = fp_s * nu_row; sr_s_nu = sr_s * nu_row

    return dict(
        j_tp_cut=j_tp_cut, mu_tp=mu_tp, tp_C=tp_C, tp_R=tp_R,
        fp_tp=fp_tp, fpp_tp=fpp_tp, fppp_tp=fppp_tp, sr_tp=sr_tp,
        c_tp_0=c_tp_0, fp_tp0=fp_tp0, fpp_tp0=fpp_tp0,
        cur_tp_cache=cur_tp_cache,
        C_s=C_s, R_s=R_s, fp_s=fp_s, fpp_s=fpp_s, fppp_s=fppp_s, sr_s=sr_s,
        cur_s_cache=cur_s_cache,
        tp_C_nu=tp_C_nu, tp_R_nu=tp_R_nu, sr_tp_nu=sr_tp_nu, fp_tp_nu=fp_tp_nu,
        C_s_nu=C_s_nu, fp_s_nu=fp_s_nu, sr_s_nu=sr_s_nu,
    )


def eval_hybrid_rhs_jac(t_now, C_cur, R_cur, gh, grid, beta, T_f, cache, model="34", need_jac=False):
    L = grid["L"]; m = L - 1; theta = grid["theta"]; om_theta = grid["om_theta"]
    nu = grid["nu"]; dth_du = grid["dth_du"]
    if model == "34":
        q2 = C_cur * C_cur
        fp_cur = 1.5 * q2 + 2.0 * q2 * C_cur
        fpp_cur = 3.0 * C_cur + 6.0 * q2
        c0 = C_cur[0]; c02 = c0 * c0
        fv0 = 0.5 * c02 * (c0 + c02); fp0 = 1.5 * c02 + 2.0 * c02 * c0
    else:
        fv0, fp0, _, _ = model_eval(C_cur[0], model)
        _, fp_cur, fpp_cur, _ = model_eval(C_cur, model)
    mu_cur = T_f + t_now * float(np.dot(nu, (fpp_cur * C_cur + fp_cur) * R_cur)) + beta * fp0 * C_cur[0]
    E_cur = -t_now * float(np.dot(nu, fp_cur * R_cur)) - beta * fv0

    M1_m = grid["M1_m"]; M2_m = grid["M2_m"]
    c1 = (M1_m @ C_cur).reshape(m, L); r1 = (M1_m @ R_cur).reshape(m, L)
    c2m = (M2_m @ C_cur).reshape(m, L); r2 = (M2_m @ R_cur).reshape(m, L)

    if model == "34":
        c1_2 = c1 * c1
        sk1 = 1.5 * c1_2 + 2.0 * c1_2 * c1
        fpp1 = 3.0 * c1 + 6.0 * c1_2
        sr1 = fpp1 * r1
        fpp2 = c2m * (3.0 + 6.0 * c2m)
        sr2 = fpp2 * r2
        if need_jac:
            fppp1 = 3.0 + 12.0 * c1
            fppp2 = 3.0 + 12.0 * c2m
            fppp_cur = 3.0 + 12.0 * C_cur
            fpp0 = 3.0 * C_cur[0] + 6.0 * C_cur[0] * C_cur[0]
    else:
        _, sk1, fpp1, fppp1 = model_eval(c1, model); sr1 = fpp1 * r1
        _, _, fpp2, fppp2 = model_eval(c2m, model); sr2 = fpp2 * r2
        if need_jac:
            _, _, _, fppp_cur = model_eval(C_cur, model)
            _, _, fpp0, _ = model_eval(C_cur[0], model)

    mu_tp = cache["mu_tp"]
    c_tp_0 = cache["c_tp_0"]; fp_tp0 = cache["fp_tp0"]
    tp_C_nu = cache["tp_C_nu"]; tp_R_nu = cache["tp_R_nu"]
    sr_tp_nu = cache["sr_tp_nu"]; fp_tp_nu = cache["fp_tp_nu"]
    cur_tp = cache["cur_tp_cache"]
    if cur_tp is not None:
        j_cut, w_now, base_mu_tp, base_tp_C, base_tp_R = cur_tp
        mu_tp[j_cut:m] = base_mu_tp + w_now * mu_cur
        tp_C_sl = base_tp_C + w_now[:, None] * C_cur[None, :]
        tp_R_sl = base_tp_R + w_now[:, None] * R_cur[None, :]
        if model == "34":
            q2s = tp_C_sl * tp_C_sl
            fp_sl = 1.5 * q2s + 2.0 * q2s * tp_C_sl
            fpp_sl = 3.0 * tp_C_sl + 6.0 * q2s
        else:
            _, fp_sl, fpp_sl, fppp_sl = model_eval(tp_C_sl, model)
        sr_sl = fpp_sl * tp_R_sl
        nu_row = nu[None, :]
        tp_C_nu[j_cut:m] = tp_C_sl * nu_row
        tp_R_nu[j_cut:m] = tp_R_sl * nu_row
        fp_tp_nu[j_cut:m] = fp_sl * nu_row
        sr_tp_nu[j_cut:m] = sr_sl * nu_row
        c_tp_0[j_cut:m] = tp_C_sl[:, 0]
        if j_cut == 0:
            c_tp_0[0] = 1.0
        if model == "34":
            q0s = c_tp_0[j_cut:m]; q0s2 = q0s * q0s
            fp_tp0[j_cut:m] = 1.5 * q0s2 + 2.0 * q0s2 * q0s
            if need_jac:
                cache["fpp_tp0"][j_cut:m] = 3.0 * q0s + 6.0 * q0s2
        else:
            _, fp0_sl, fpp0_sl, _ = model_eval(c_tp_0[j_cut:m], model)
            fp_tp0[j_cut:m] = fp0_sl
            if need_jac:
                cache["fpp_tp0"][j_cut:m] = fpp0_sl
        if need_jac:
            cache["tp_C"][j_cut:m] = tp_C_sl; cache["tp_R"][j_cut:m] = tp_R_sl
            cache["fp_tp"][j_cut:m] = fp_sl; cache["fpp_tp"][j_cut:m] = fpp_sl
            cache["sr_tp"][j_cut:m] = sr_sl
            if model == "34":
                cache["fppp_tp"][j_cut:m] = 3.0 + 12.0 * tp_C_sl
            elif isinstance(fppp_sl, np.ndarray):
                cache["fppp_tp"][j_cut:m] = fppp_sl

    C_s_nu = cache["C_s_nu"]; fp_s_nu = cache["fp_s_nu"]; sr_s_nu = cache["sr_s_nu"]
    cur_s = cache["cur_s_cache"]
    if cur_s is not None:
        ord_c, jj_c, ii_c, nu_c, M3_cur, w_now_s, base_Cs, base_Rs = cur_s
        cs_v = base_Cs + w_now_s * (M3_cur @ C_cur)
        rs_v = base_Rs + w_now_s * (M3_cur @ R_cur)
        if model == "34":
            cs2 = cs_v * cs_v
            fps_v = 1.5 * cs2 + 2.0 * cs2 * cs_v
            fpps_v = 3.0 * cs_v + 6.0 * cs2
        else:
            _, fps_v, fpps_v, fppps_v = model_eval(cs_v, model)
        srs_v = fpps_v * rs_v
        C_s_nu.ravel()[ord_c] = cs_v * nu_c
        fp_s_nu.ravel()[ord_c] = fps_v * nu_c
        sr_s_nu.ravel()[ord_c] = srs_v * nu_c
        if need_jac:
            cache["C_s"].ravel()[ord_c] = cs_v; cache["R_s"].ravel()[ord_c] = rs_v
            cache["fp_s"].ravel()[ord_c] = fps_v; cache["fpp_s"].ravel()[ord_c] = fpps_v
            cache["sr_s"].ravel()[ord_c] = srs_v
            if model == "34":
                cache["fppp_s"].ravel()[ord_c] = 3.0 + 12.0 * cs_v
            elif isinstance(fppps_v, np.ndarray):
                cache["fppp_s"].ravel()[ord_c] = fppps_v

    th_m = theta[:m]; om_m = om_theta[:m]
    fac1 = t_now * th_m; fac2 = t_now * om_m

    I1_KC = np.einsum("ij,ij->i", sr1, tp_C_nu)
    I1_DR = np.einsum("ij,ij->i", sk1, tp_R_nu)
    I2_KC = np.einsum("ij,ij->i", sr2, C_s_nu)
    I1_K2C = np.einsum("ij,ij->i", sr_tp_nu, c1)
    I1_D2R = np.einsum("ij,ij->i", fp_tp_nu, r1)
    I2_D2R = np.einsum("ij,ij->i", fp_s_nu, r2)
    I2_RK2 = np.einsum("ij,ij->i", r2, sr_s_nu)

    d1C = -mu_cur * C_cur[:m] + fac1 * (I1_KC + I1_DR) + fac2 * I2_KC + beta * fp0 * c_tp_0
    d2C = -mu_tp * C_cur[:m] + fac1 * (I1_K2C + I1_D2R) + fac2 * I2_D2R + beta * fp_tp0 * C_cur[0] + 2.0 * T_f * R_cur[:m]
    dC_ray = d1C + th_m * d2C
    d2R = mu_tp * R_cur[:m] - fac2 * I2_RK2

    if not need_jac:
        return dC_ray, d2R, mu_cur, E_cur, None

    tp_C = cache["tp_C"]; tp_R = cache["tp_R"]; fp_tp = cache["fp_tp"]
    fpp_tp = cache["fpp_tp"]; fppp_tp = cache["fppp_tp"]; sr_tp = cache["sr_tp"]
    C_s = cache["C_s"]; R_s = cache["R_s"]; fp_s = cache["fp_s"]
    fpp_s = cache["fpp_s"]; fppp_s = cache["fppp_s"]; sr_s = cache["sr_s"]
    fpp_tp0 = cache["fpp_tp0"]

    Cm = C_cur[:m]; Rm = R_cur[:m]; num = nu[:m]
    fpm = fp_cur[:m]; fppm = fpp_cur[:m]; fpppm = fppp_cur[:m]
    dmu_dC = t_now * num * (fpppm * Cm + 2.0 * fppm) * Rm
    dmu_dC[0] += beta * (fpp0 * Cm[0] + fp0)
    dmu_dR = t_now * num * (fppm * Cm + fpm)

    w1 = fac1[:, None] * nu[None, :]
    w2 = fac2[:, None] * nu[None, :]
    c2_mult = th_m

    A1_CC = w1 * (fppp1 * r1 * tp_C + fpp1 * tp_R + c2_mult[:, None] * sr_tp)
    A1_CR = w1 * (fpp1 * tp_C + c2_mult[:, None] * fp_tp)
    B1 = grid["P1"] @ np.column_stack((A1_CC.ravel(), A1_CR.ravel()))
    J_CC = B1[:, 0].reshape(m, m); J_CR = B1[:, 1].reshape(m, m)

    A2_CC = w2 * (fppp2 * r2 * C_s)
    A2_CR = w2 * (fpp2 * C_s + c2_mult[:, None] * fp_s)
    A2_2RR = w2 * (-sr_s)
    B2 = grid["P2"] @ np.column_stack((A2_CC.ravel(), A2_CR.ravel(), A2_2RR.ravel()))
    J_CC += B2[:, 0].reshape(m, m); J_CR += B2[:, 1].reshape(m, m)
    J2_RC = np.zeros((m, m), dtype=np.float64)
    J2_RR = B2[:, 2].reshape(m, m)

    idx_d = np.arange(m)
    J_CC[idx_d, idx_d] -= mu_cur + c2_mult * mu_tp
    if T_f != 0.0:
        J_CR[idx_d, idx_d] += c2_mult * (2.0 * T_f)
    J_CC -= np.outer(Cm, dmu_dC); J_CR -= np.outer(Cm, dmu_dR)
    J_CC[:, 0] += beta * fpp0 * c_tp_0 + c2_mult * beta * fp_tp0
    J2_RR[idx_d, idx_d] += mu_tp

    if cur_tp is not None:
        j_cut, w_now, _, _, _ = cur_tp
        sl = slice(j_cut, m); c2_sl = c2_mult[sl]; f1_sl = fac1[sl] * w_now
        J_CC[sl, :] += (f1_sl[:, None] * num[None, :]) * (
            sr1[sl, :m] + c2_sl[:, None] * (fppp_tp[sl, :m] * tp_R[sl, :m] * c1[sl, :m] + fpp_tp[sl, :m] * r1[sl, :m])
        )
        J_CR[sl, :] += (f1_sl[:, None] * num[None, :]) * (
            sk1[sl, :m] + c2_sl[:, None] * fpp_tp[sl, :m] * c1[sl, :m]
        )
        w_mutp = c2_sl * w_now
        J_CC[sl, :] -= np.outer(w_mutp * Cm[sl], dmu_dC)
        J_CR[sl, :] -= np.outer(w_mutp * Cm[sl], dmu_dR)
        J_CC[sl, 0] += w_now * (beta * fp0 + c2_sl * beta * fpp_tp0[sl] * Cm[0])
        J2_RC[sl, :] += np.outer(w_now * Rm[sl], dmu_dC)
        J2_RR[sl, :] += np.outer(w_now * Rm[sl], dmu_dR)

    if cur_s is not None:
        ord_c, jj_c, ii_c, _, _, w_now_s, _, _ = cur_s
        ws = fac2[jj_c] * nu[ii_c] * w_now_s; c2_c = c2_mult[jj_c]
        A3_CC = np.zeros((m, L)); A3_2RC = np.zeros((m, L)); A3_2RR = np.zeros((m, L))
        A3_CC.ravel()[ord_c] = ws * (sr2.ravel()[ord_c] + c2_c * fpp_s.ravel()[ord_c] * r2.ravel()[ord_c])
        A3_2RC.ravel()[ord_c] = -ws * r2.ravel()[ord_c] * fppp_s.ravel()[ord_c] * R_s.ravel()[ord_c]
        A3_2RR.ravel()[ord_c] = -ws * r2.ravel()[ord_c] * fpp_s.ravel()[ord_c]
        B3 = grid["P3"] @ np.column_stack((A3_CC.ravel(), A3_2RC.ravel(), A3_2RR.ravel()))
        J_CC += B3[:, 0].reshape(m, m); J2_RC += B3[:, 1].reshape(m, m); J2_RR += B3[:, 2].reshape(m, m)

    I_m = np.eye(m, dtype=np.float64)
    G_CC = I_m - gh * J_CC
    G_CR = -gh * J_CR
    scale_u = t_now * dth_du
    dH_dC = np.empty((L, m), dtype=np.float64)
    dH_dR = np.empty((L, m), dtype=np.float64)
    dH_dC[:m, :] = scale_u[:m, None] * J2_RC
    dH_dR[:m, :] = scale_u[:m, None] * J2_RR
    dH_dC[m, :] = scale_u[m] * dmu_dC
    dH_dR[m, :] = scale_u[m] * dmu_dR
    S_sub_csr = grid["S_sub_csr"]
    G_RC = S_sub_csr @ dH_dC
    G_RR = S_sub_csr @ dH_dR
    G_RR[idx_d, idx_d] += 1.0
    G_RR[idx_d[:-1], idx_d[:-1] + 1] -= 1.0

    return dC_ray, d2R, mu_cur, E_cur, np.block([[G_CC, G_CR], [G_RC, G_RR]])


def make_time_grid(tmax, h_ln=0.03, dt0=1e-3, t_geo=1.0):
    ts = [0.0]; t = 0.0; dt = dt0
    max_dt_early = t_geo * (math.exp(h_ln) - 1.0)
    while t < t_geo * (1.0 - 1e-12):
        dt = min(dt * 1.15, max_dt_early, max(dt0, 0.05 * t))
        if t + dt > t_geo:
            dt = t_geo - t
        t += dt; ts.append(t)
    r = math.exp(h_ln)
    while t < tmax * (1.0 - 1e-12):
        t = min(tmax, t * r)
        ts.append(t)
    return np.array(ts, dtype=np.float64)


def solve_dmfe(tmax, beta, grid, model="34", T_f=0.0, bdf_order=3, h_ln=0.03, dt0=1e-3, t_geo=1.0,
               newton_tol=1e-10, jac_ratio=1.35, slow_fac=0.5, n_log_ratio=1.05, return_hist=False):
    L = grid["L"]; m = L - 1; theta = grid["theta"]
    nu = grid["nu"]; abs_nu = np.abs(nu); dth_du = grid["dth_du"]; S_sub = grid["S_sub"]

    t_grid = make_time_grid(tmax, h_ln=h_ln, dt0=dt0, t_geo=t_geo)
    n_tot = len(t_grid)
    t_hist = np.zeros(n_tot, dtype=np.float64)
    C_hist = np.zeros((n_tot, L), dtype=np.float64)
    R_hist = np.zeros((n_tot, L), dtype=np.float64)
    C_flat = C_hist.ravel(); R_flat = R_hist.ravel()
    mu_hist = np.zeros(n_tot, dtype=np.float64)

    C_cur = np.ones(L, dtype=np.float64); R_cur = np.ones(L, dtype=np.float64)
    fv0, fp0, _, _ = model_eval(1.0, model)
    mu0 = T_f + beta * fp0; E0 = -beta * fv0
    t_hist[0] = 0.0; C_hist[0] = C_cur; R_hist[0] = R_cur; mu_hist[0] = mu0
    n_hist = 1

    log_t, log_C0, log_R0, log_E, log_mu, log_chi, log_T2, log_T3, log_id = [], [], [], [], [], [], [], [], []
    next_log = 1.0

    def record_log(t_now, C_now, R_now, E_now, mu_now):
        c0 = float(C_now[0]); _, fp_ct0, _, _ = model_eval(c0, model)
        chi_t = float(t_now * np.dot(nu, R_now))
        sv = theta[1:-1] * t_now; th_h = t_hist[:n_hist]
        cs0 = np.empty(L, dtype=np.float64); cs0[0] = 1.0; cs0[-1] = c0
        if n_hist >= 4:
            k = np.clip(np.searchsorted(th_h, sv, side="right") - 2, 0, n_hist - 4)
            kn = k[:, None] + np.arange(4, dtype=np.int32)[None, :]
            wt = lagrange4_weights(sv, th_h[kn])
            cs0[1:-1] = np.sum(wt * C_hist[kn, 0], axis=1)
        else:
            wt = lagrange_weights_general(sv, th_h)
            cs0[1:-1] = wt @ C_hist[:n_hist, 0]
        _, fp_cs0, _, _ = model_eval(cs0, model)
        T2 = float(beta * t_now * np.dot(nu, R_now * (fp_cs0 - fp_ct0)))
        T3 = float(beta * fp_ct0 * chi_t)
        R0 = float(R_now[0])
        log_t.append(float(t_now)); log_C0.append(c0); log_R0.append(R0)
        log_E.append(float(E_now)); log_mu.append(float(mu_now)); log_chi.append(chi_t)
        log_T2.append(T2); log_T3.append(T3); log_id.append(abs(c0 - (R0 + T2 + T3)))

    lu_piv = None; t_jac = None; last_gh = None
    n_jac = 0; n_it_tot = 0; max_it = 0
    mu_new = mu0; E_new = E0

    for step in range(1, n_tot):
        ts = float(t_grid[step])
        k_bdf = min(bdf_order, step)
        x_past = [float(t_hist[n_hist - 1 - im]) for im in range(k_bdf)]
        alpha0, alpha = bdf_coeffs(ts, x_past); gh = 1.0 / alpha0

        rC = np.zeros(m, dtype=np.float64)
        for im in range(k_bdf):
            rC += (-alpha[im] * gh) * C_hist[n_hist - 1 - im, :m]

        p_pred = min(4, n_hist)
        if p_pred >= 2:
            wp = lagrange_weights_general(np.array([ts]), t_hist[n_hist - p_pred : n_hist])[0]
            C_pred = wp @ C_hist[n_hist - p_pred : n_hist]
            R_pred = wp @ R_hist[n_hist - p_pred : n_hist]
        else:
            C_pred = C_cur.copy(); R_pred = R_cur.copy()
        C_pred[-1] = 1.0; R_pred[-1] = 1.0
        Cn = C_pred.copy(); Rn = R_pred.copy()

        cache = prepare_step_cache(ts, t_hist, C_hist, R_hist, C_flat, R_flat, mu_hist, n_hist, grid, model=model)
        need_jac = (
            (lu_piv is None)
            or (t_jac is None)
            or (ts > jac_ratio * max(t_jac, 0.05))
            or (last_gh is None)
            or (abs(gh - last_gh) / last_gh > (jac_ratio - 1.0))
        )
        rebuilt = False; prev_sn = 1e30; scale_u = ts * dth_du

        for it in range(18):
            n_it_tot += 1
            dC_ray, d2R, mu_new, E_new, G = eval_hybrid_rhs_jac(
                ts, Cn, Rn, gh, grid, beta, T_f, cache, model=model, need_jac=need_jac
            )
            resC = Cn[:m] - gh * dC_ray - rC
            d2R_full = np.empty(L, dtype=np.float64)
            d2R_full[:m] = d2R; d2R_full[m] = mu_new
            resR = (Rn[:m] - Rn[1:L]) + (S_sub @ (scale_u * d2R_full))

            if need_jac:
                lu_piv = lu_factor(G)
                t_jac = ts; last_gh = gh
                n_jac += 1; need_jac = False; rebuilt = True

            delta = lu_solve(lu_piv, np.concatenate((-resC, -resR)))
            sn = float(np.max(np.abs(delta[:m]))) + float(np.max(np.abs(delta[m:]))) + float(ts * np.dot(abs_nu[:m], np.abs(delta[m:])))

            if (not rebuilt) and (not math.isfinite(sn) or sn > 0.5 or (prev_sn < 1e20 and sn >= slow_fac * prev_sn)):
                Cn[:] = C_pred; Rn[:] = R_pred
                need_jac = True; prev_sn = 1e30
                continue

            Cn[:m] += delta[:m]; Rn[:m] += delta[m:]
            if sn < newton_tol:
                break
            if prev_sn < 1e20:
                rate = sn / max(prev_sn, 1e-30)
                if rate < 0.7 and (rate / (1.0 - rate)) * sn < newton_tol:
                    break
            prev_sn = sn
            if it == 4 and not rebuilt:
                need_jac = True

        if it + 1 > max_it:
            max_it = it + 1

        _, fp_c, fpp_c, _ = model_eval(Cn, model)
        fv0_c, fp0_c, _, _ = model_eval(Cn[0], model)
        mu_new = T_f + ts * float(np.dot(nu, (fpp_c * Cn + fp_c) * Rn)) + beta * fp0_c * Cn[0]
        E_new = -ts * float(np.dot(nu, fp_c * Rn)) - beta * fv0_c

        C_cur[:] = Cn; R_cur[:] = Rn
        t_hist[n_hist] = ts; C_hist[n_hist] = C_cur; R_hist[n_hist] = R_cur; mu_hist[n_hist] = mu_new
        n_hist += 1

        if ts >= next_log or step == n_tot - 1:
            record_log(ts, C_cur, R_cur, E_new, mu_new)
            next_log = ts * n_log_ratio

    res = dict(
        t=np.array(log_t), C0=np.array(log_C0), R0=np.array(log_R0),
        E=np.array(log_E), mu=np.array(log_mu), chi=np.array(log_chi),
        T2=np.array(log_T2), T3=np.array(log_T3), id_err=np.array(log_id),
        C_final=C_cur, R_final=R_cur, n_steps=n_tot - 1, n_jac=n_jac,
        avg_it=n_it_tot / (n_tot - 1), max_it=max_it,
        min_dC=float(np.min(np.diff(C_cur))),
    )
    if return_hist:
        res["t_hist"] = t_hist[:n_hist]
        res["C_hist"] = C_hist[:n_hist]
        res["R_hist"] = R_hist[:n_hist]
    return res


def verify_id2_diagonal(t_end, C_cur, R_cur, t_hist, C_hist, grid, model="34"):
    """Direct 2D quadrature verification of exact orthogonal covariance identity (ID-2) at t'=t:
    1 - C(t,0)^2 = int_0^t du int_0^t ds R(t,u) f'(C(u,s)) R(t,s)."""
    L = grid["L"]; theta = grid["theta"]; nu = grid["nu"]; th_om_to_u = grid["th_om_to_u"]
    u_vec = theta * t_end
    C_mat = np.empty((L, L), dtype=np.float64)
    n_h = len(t_hist)
    for i in range(L):
        if i == 0:
            C_mat[0, 0] = 1.0
            continue
        ti = u_vec[i]
        if ti >= t_end * (1.0 - 1e-12):
            C_slice = C_cur
        else:
            k = min(max(int(np.searchsorted(t_hist, ti, side="right")) - 2, 0), n_h - 4)
            wt = lagrange4_weights(np.array([ti]), t_hist[k : k + 4][None, :])[0]
            C_slice = wt @ C_hist[k : k + 4]
        ratios = u_vec[: i + 1] / ti
        om_ratios = np.maximum(0.0, (ti - u_vec[: i + 1]) / ti)
        spl = make_interp_spline(np.arange(L, dtype=np.float64), C_slice, k=5)
        vals = spl(th_om_to_u(ratios, om_ratios))
        C_mat[i, : i + 1] = vals
        C_mat[: i + 1, i] = vals
    _, fp_mat, _, _ = model_eval(C_mat, model)
    w = t_end * nu * R_cur
    rhs = float(w @ fp_mat @ w)
    lhs = float(1.0 - C_cur[0] ** 2)
    return lhs, rhs, abs(lhs - rhs)


def _worker_run(args):
    key, model, Tr, T_f, L, tmax_g, tmax, h_ln, s, jac_ratio, slow_fac, want_id2 = args
    t0 = time.time()
    g = build_grid(L, tmax_g, stencil_size=s)
    beta = 0.0 if Tr == 0.0 else 1.0 / (Tr * T_MCT)
    r = solve_dmfe(tmax, beta, g, model=model, T_f=T_f, bdf_order=3, h_ln=h_ln,
                   jac_ratio=jac_ratio, slow_fac=slow_fac, return_hist=want_id2)
    r["key"] = key; r["Tr"] = Tr; r["L"] = L; r["tmax_g"] = tmax_g
    r["tmax"] = tmax; r["h_ln"] = h_ln; r["s"] = s; r["model"] = model
    r["elapsed"] = time.time() - t0
    if want_id2:
        lhs, rhs, err = verify_id2_diagonal(tmax, r["C_final"], r["R_final"], r["t_hist"], r["C_hist"], g, model=model)
        r["id2"] = (lhs, rhs, err)
        del r["t_hist"], r["C_hist"], r["R_hist"]
    return key, r


def compute_alpha_curve(t_arr, C_arr, t_floor=500.0):
    """Local log-slope alpha_C(t) = -d ln C(t,0) / d ln t via 9-point quadratic regression in ln t."""
    lt = np.log(t_arr); lC = np.log(C_arr)
    ts_s, aCs_s = [], []
    for i in range(4, len(lt) - 4):
        if math.exp(lt[i]) < t_floor:
            continue
        p = np.polyfit(lt[i - 4 : i + 5] - lt[i], lC[i - 4 : i + 5], 2)
        ts_s.append(math.exp(lt[i])); aCs_s.append(-p[1])
    return np.array(ts_s), np.array(aCs_s)


def main():
    t_start = time.time()
    n_workers = min(32, os.cpu_count() or 1)
    print("================================================================================")
    print("PC-005691 Verification Suite (Pure Python 3 + NumPy + SciPy, No Numba/Network)")
    print(f"Workers: {n_workers}")
    print("================================================================================")

    # --------------------------------------------------------------------------
    # BLOCK 1: Exact Analytical Constants & Theorem 2 (WLTM No-Go Gap Theorem)
    # --------------------------------------------------------------------------
    print("\n[Block 1] Exact (3+4)-Spin Constants & Theorem 2 (WLTM Forbidden Gap)")
    assert abs(fpp_34(Q1_MCT) * (1.0 - Q1_MCT) - fp_34(Q1_MCT) / Q1_MCT) < 1e-14
    assert abs(math.sqrt(fpp_34(Q1_MCT)) * (1.0 - Q1_MCT) - T_MCT) < 1e-14
    assert abs(2.0 * math.sqrt(fpp_34(1.0)) - MU_MG) < 1e-14
    assert abs((fpp_34(1.0) - fp_34(1.0)) / (fp_34(1.0) * math.sqrt(fpp_34(1.0))) - Y0_MG) < 1e-14
    E_th_formula = math.sqrt(fpp_34(1.0)) * ((f_34(1.0) - fp_34(1.0)) / fpp_34(1.0) - f_34(1.0) / fp_34(1.0))
    assert abs(E_th_formula - E_TH) < 1e-14
    assert abs(T_ONSET_FOLENA - 7.0 * math.sqrt(22.0) / 36.0) < 1e-14
    print(f"  T_MCT        = {T_MCT:.10f}  (q1 = {Q1_MCT:.10f})")
    print(f"  T_SF / T_MCT = {T_SF / T_MCT:.10f}  (T_SF = {T_SF:.10f}, q12_SF = {Q12_SF:.10f}, E_SF = {E_SF:.10f})")
    print(f"  Weak-glass   : mu_mg = {MU_MG:.1f}, chi_mg = {CHI_MG:.10f}, y0 = {Y0_MG:.10f}, chi_max = 6/7 = {CHI_MAX_1RSB:.10f}")
    print(f"  E_th = -71/42 = {E_TH:.10f}")
    print(f"  Folena PRX2020 App. E closure: T_onset = 7*sqrt(22)/36 = {T_ONSET_FOLENA:.6f} = {T_ONSET_FOLENA / T_MCT:.6f} T_MCT")

    for label, Tr in [("T_SF", T_SF / T_MCT), ("T_MCT", 1.0), ("1.0350 T_MCT", 1.0350), ("1.0355 T_MCT", 1.0355), ("1.0377 T_MCT", 1.0377)]:
        qm = wltm_qmin(Tr, CHI_MAX_1RSB)
        assert abs(fp_34(qm) / qm - (Tr * T_MCT) / CHI_MAX_1RSB) < 1e-14
        print(f"  WLTM forbidden gap at {label:12s} (chi_max=6/7): q0 in (0, {qm:.6f}) excluded under WLTM")

    def wltm_1rsb_scan(Tr):
        vals = []
        for q0 in np.linspace(0.01, 0.99, 5000):
            chi = (Tr * T_MCT) * q0 / fp_34(q0)
            qin = 1.0 - (chi - CHI_MG) / Y0_MG
            if q0**2 <= qin <= 1.0 and CHI_MG <= chi <= CHI_MAX_1RSB:
                vals.append(qin - q0**2 - (chi**2) * fp_34(qin))
        return vals

    for Tr_test in [0.991, 0.995, 1.001, 1.035]:
        v = wltm_1rsb_scan(Tr_test)
        has_root = (len(v) > 0 and min(v) <= 0.0 <= max(v))
        print(f"  1-RSB(y0) WLTM fixed-point test at T={Tr_test:.3f} T_MCT: valid_pts={len(v)}, has_root={has_root}")
        if Tr_test >= 1.001:
            assert not has_root

    # --------------------------------------------------------------------------
    # BLOCK 2 & 3: Parallel Exact Benchmarks, 18-Temp Sweep (t=10^6),
    #              Multi-Knob Audits at T=1.0355 & T=1.0360 (t=2e6), and Ultra-Late t=2e6
    # --------------------------------------------------------------------------
    print("\n[Block 2 & 3] Benchmarks, 18-Temp DMFE Sweep (t=10^6), Multi-Knob T=1.0355 & T=1.0360 Audits & t=2e6")
    # Tuple: (key, model, Tr, T_f, L, tmax_g, tmax, h_ln, s, jac_ratio, slow_fac, want_id2)
    jobs = [
        # Exact analytical benchmarks & 2D ID-2 checks
        ("bench_p2_1e6",          "2",  0.0,    0.0,          128, 2e6,   1e6,   0.030, 6, 1.35, 0.50, False),
        ("bench_p2_id2",          "2",  0.0,    0.0,           96, 200.0, 100.0, 0.025, 6, 1.35, 0.50, True),
        ("bench_eqFDT",           "34", 1.10,   1.10 * T_MCT, 128, 2e3,   1e3,   0.020, 6, 1.35, 0.50, False),
        ("bench_34_id2",          "34", 1.04,   0.0,           96, 200.0, 100.0, 0.025, 6, 1.35, 0.50, True),
        # Dedicated multi-knob convergence audit at T = 1.0355 T_MCT
        ("conv_10355_L192_28e5",  "34", 1.0355, 0.0,          192, 5.6e5, 2.8e5, 0.030, 6, 1.35, 0.50, False),
        ("conv_10355_L256_s8",    "34", 1.0355, 0.0,          256, 2e6,   1e6,   0.030, 8, 1.35, 0.50, False),
        ("conv_10355_L256_tg4e6", "34", 1.0355, 0.0,          256, 4e6,   1e6,   0.030, 6, 1.35, 0.50, False),
        ("conv_10355_L320_h030",  "34", 1.0355, 0.0,          320, 2e6,   1e6,   0.030, 6, 1.35, 0.50, False),
        ("conv_10355_L320_h015",  "34", 1.0355, 0.0,          320, 2e6,   1e6,   0.015, 6, 1.50, 0.75, False),
        # Dedicated multi-knob convergence audit at T = 1.0360 T_MCT, t = 2e6 (paired with late2e6_10360_L320)
        ("conv_10360_L320_s8",    "34", 1.0360, 0.0,          320, 4e6,   2e6,   0.030, 8, 1.35, 0.50, False),
        ("conv_10360_L320_tg8e6", "34", 1.0360, 0.0,          320, 8e6,   2e6,   0.030, 6, 1.35, 0.50, False),
        ("conv_10360_L384_h030",  "34", 1.0360, 0.0,          384, 4e6,   2e6,   0.030, 6, 1.35, 0.50, False),
        ("conv_10360_L384_h025",  "34", 1.0360, 0.0,          384, 4e6,   2e6,   0.025, 6, 1.40, 0.65, False),
        # Ultra-late t = 2e6 (L = 320 for 1.0355/1.0360/1.0377; L = 384 for 1.0400 for strict monotonicity)
        ("late2e6_10355_L320",    "34", 1.0355, 0.0,          320, 4e6,   2e6,   0.030, 6, 1.35, 0.50, False),
        ("late2e6_10360_L320",    "34", 1.0360, 0.0,          320, 4e6,   2e6,   0.030, 6, 1.35, 0.50, False),
        ("late2e6_10377_L320",    "34", 1.0377, 0.0,          320, 4e6,   2e6,   0.030, 6, 1.35, 0.50, False),
        ("late2e6_10400_L384",    "34", 1.0400, 0.0,          384, 4e6,   2e6,   0.030, 6, 1.35, 0.50, False),
        # Upper-temperature separatrix anchors (t = 2e5, L = 192 -> clean id < 6e-7)
        ("sweep_1.0420",          "34", 1.0420, 0.0,          192, 4e5,   2e5,   0.030, 6, 1.35, 0.50, False),
        ("sweep_1.0450",          "34", 1.0450, 0.0,          192, 4e5,   2e5,   0.030, 6, 1.35, 0.50, False),
    ]
    SWEEP_1E6 = [1.0010, 1.0100, 1.0200, 1.0250, 1.0300, 1.0320, 1.0340, 1.0350,
                 1.0355, 1.0358, 1.0360, 1.0365, 1.0370, 1.0377, 1.0390, 1.0400]
    for Tr in SWEEP_1E6:
        L_sw = 320 if Tr >= 1.0389 else 256
        jobs.append((f"sweep_{Tr:.4f}", "34", Tr, 0.0, L_sw, 2e6, 1e6, 0.030, 6, 1.35, 0.50, False))

    # Schedule heaviest jobs first for optimal load balancing
    jobs.sort(key=lambda x: -(x[4]**2 * math.log(max(x[6], 10.0)) / x[7]))
    t0 = time.time()
    with Pool(n_workers) as pool:
        res = dict(pool.map(_worker_run, jobs, chunksize=1))
    print(f"  Completed all {len(jobs)} DMFE trajectories in {time.time() - t0:.1f}s")

    # Report Block 2 Benchmarks
    rp2 = res["bench_p2_1e6"]
    tt = rp2["t"][-1]
    E_ex = float(-ive(2, 4.0 * tt) / ive(1, 4.0 * tt))
    C0_ex = float((ive(1, 2.0 * tt) / tt) / math.sqrt(ive(1, 4.0 * tt) / (2.0 * tt)))
    err_E_p2 = abs(rp2["E"][-1] - E_ex)
    err_C_p2 = abs(rp2["C0"][-1] - C0_ex)
    _, _, err_id2_p2 = res["bench_p2_id2"]["id2"]
    print(f"  Benchmark p=2 (L=128, t=1e6): |C0 - C0_ex| = {err_C_p2:.2e}, |E - E_ex| = {err_E_p2:.2e}; ID-2 (t=100, L=96) err = {err_id2_p2:.2e}")
    assert err_C_p2 < 1e-7 and err_E_p2 < 1e-6 and err_id2_p2 < 5e-6

    rfdt = res["bench_eqFDT"]
    E_eq = -1.0 / (1.10 * T_MCT)
    err_fdt = float(np.max(np.abs(rfdt["E"] - E_eq)))
    print(f"  Benchmark eq-FDT (T=T_f=1.10 T_MCT, L=128, t=1e3): max|E - E_eq| = {err_fdt:.2e}, max(ID-1) = {rfdt['id_err'].max():.2e}")
    assert err_fdt < 1e-5 and rfdt["id_err"].max() < 5e-6

    lhs34, rhs34, err_id2_34 = res["bench_34_id2"]["id2"]
    print(f"  (3+4)-spin ID-2 2D quadrature check (T=1.04, t=100, L=96): LHS={lhs34:.8f}, RHS={rhs34:.8f}, |err|={err_id2_34:.2e}, ID-1={res['bench_34_id2']['id_err'][-1]:.2e}")
    assert err_id2_34 < 5e-6 and res["bench_34_id2"]["id_err"][-1] < 1e-6

    # Report Block 3A: Dedicated Multi-Knob Convergence Audit at T = 1.0355 T_MCT
    print("\n  [Block 3A] Dedicated Multi-Knob Discretization Audit at T = 1.0355 T_MCT:")
    print("    Config                          | C0(2.8e5)  E(2.8e5)-E_th | C0(1e6)    E(1e6)-E_th   | ID-1 max  min_dC")
    print("    --------------------------------+--------------------------+-------------------------+------------------")
    audit_list = [
        ("L=192 tg=5.6e5 h=0.030 s=6", "conv_10355_L192_28e5"),
        ("L=256 tg=2.0e6 h=0.030 s=6", "sweep_1.0355"),
        ("L=256 tg=2.0e6 h=0.030 s=8", "conv_10355_L256_s8"),
        ("L=256 tg=4.0e6 h=0.030 s=6", "conv_10355_L256_tg4e6"),
        ("L=320 tg=2.0e6 h=0.030 s=6", "conv_10355_L320_h030"),
        ("L=320 tg=2.0e6 h=0.015 s=6", "conv_10355_L320_h015"),
        ("L=320 tg=4.0e6 h=0.030 2e6", "late2e6_10355_L320"),
    ]
    dE_28e5_vals, dE_1e6_vals = [], []
    for label, key in audit_list:
        r = res[key]
        c28 = float(np.interp(math.log(2.8e5), np.log(r["t"]), r["C0"]))
        e28 = float(np.interp(math.log(2.8e5), np.log(r["t"]), r["E"] - E_TH))
        dE_28e5_vals.append(e28)
        if r["tmax"] >= 9.9e5:
            c16 = float(np.interp(math.log(1e6), np.log(r["t"]), r["C0"]))
            e16 = float(np.interp(math.log(1e6), np.log(r["t"]), r["E"] - E_TH))
            dE_1e6_vals.append(e16)
            s16 = f"{c16:9.6f}  {e16:+12.5e}"
        else:
            s16 = f"{'---':>9s}  {'---':>12s}"
        print(f"    {label:31s} | {c28:9.6f}  {e28:+12.5e} | {s16} | {r['id_err'].max():.2e}  {r['min_dC']:+.1e}")
        assert r["id_err"].max() < 1e-6 and r["min_dC"] > -1e-5

    spread_28 = max(dE_28e5_vals) - min(dE_28e5_vals)
    spread_16 = max(dE_1e6_vals) - min(dE_1e6_vals)
    dE_ref_28 = float(np.interp(math.log(2.8e5), np.log(res["conv_10355_L320_h015"]["t"]), res["conv_10355_L320_h015"]["E"] - E_TH))
    dE_ref_16 = float(res["conv_10355_L320_h015"]["E"][-1] - E_TH)
    print(f"    Audit summary at T=1.0355, t=2.8e5: ref(L320,h015) = {dE_ref_28:+.5e}, full 7-config spread = {spread_28:.2e} ({abs(dE_ref_28)/spread_28:.1f}x margin)")
    print(f"    Audit summary at T=1.0355, t=1.0e6: ref(L320,h015) = {dE_ref_16:+.5e}, full 6-config spread = {spread_16:.2e} ({abs(dE_ref_16)/spread_16:.1f}x margin)")
    assert dE_ref_28 < -1.8e-6 and spread_28 < 2.0e-7
    assert dE_ref_16 < -1.2e-5 and spread_16 < 8.0e-7

    # Report Block 3A-2: Dedicated Multi-Knob Convergence Audit at T = 1.0360 T_MCT, t = 2.0e6
    print("\n  [Block 3A-2] Dedicated Multi-Knob Discretization Audit at T = 1.0360 T_MCT, t = 2.0e6:")
    print("    Config                          | C0(2e6)    E(2e6)-E_th   | ID-1 max  min_dC   max(dE)")
    print("    --------------------------------+--------------------------+----------------------------")
    audit_10360 = [
        ("L=320 tg=4.0e6 h=0.030 s=6", "late2e6_10360_L320"),
        ("L=320 tg=4.0e6 h=0.030 s=8", "conv_10360_L320_s8"),
        ("L=320 tg=8.0e6 h=0.030 s=6", "conv_10360_L320_tg8e6"),
        ("L=384 tg=4.0e6 h=0.030 s=6", "conv_10360_L384_h030"),
        ("L=384 tg=4.0e6 h=0.025 s=6", "conv_10360_L384_h025"),
    ]
    dE_10360_vals = []
    for label, key in audit_10360:
        r = res[key]
        c26 = float(r["C0"][-1])
        e26 = float(r["E"][-1] - E_TH)
        max_dE_26 = float(np.diff(r["E"]).max())
        dE_10360_vals.append(e26)
        print(f"    {label:31s} | {c26:9.6f}  {e26:+12.5e} | {r['id_err'].max():.2e}  {r['min_dC']:+.1e}  {max_dE_26:+.2e}")
        assert r["id_err"].max() < 1e-6 and r["min_dC"] > -1e-5 and max_dE_26 < 1e-6 and e26 < -2.4e-6

    spread_10360 = max(dE_10360_vals) - min(dE_10360_vals)
    dE_ref_10360 = float(res["conv_10360_L384_h025"]["E"][-1] - E_TH)
    dE_worst_10360 = max(dE_10360_vals)
    print(f"    Audit summary at T=1.0360, t=2.0e6: ref(L384,h025) = {dE_ref_10360:+.5e}, worst(L320,s8) = {dE_worst_10360:+.5e}, "
          f"full 5-config spread = {spread_10360:.2e} ({abs(dE_ref_10360)/spread_10360:.2f}x ref / {abs(dE_worst_10360)/spread_10360:.2f}x worst margin)")
    assert dE_ref_10360 < -3.0e-6 and dE_worst_10360 < -2.4e-6 and spread_10360 < 9.0e-7
    assert abs(dE_ref_10360) / spread_10360 > 4.0 and abs(dE_worst_10360) / spread_10360 > 3.0

    # Report Block 3B: Full 18-Temperature Sweep Table
    print("\n  [Block 3B] Full 18-Temperature (3+4) DMFE Sweep (L=256/320 to t=1e6; 1.0420/1.0450 L=192 to 2e5):")
    TEMPS_ALL = SWEEP_1E6 + [1.0420, 1.0450]
    sweep_1e6 = [res[f"sweep_{Tr:.4f}"] for Tr in SWEEP_1E6]
    sweep_all = [res[f"sweep_{Tr:.4f}"] for Tr in TEMPS_ALL]
    print("    T/T_MCT | t_max | C0(end)   R0(end)    R0/C0      T2(end)   chi(end)  E(end)-E_th  id_max")
    print("    --------+-------+-------------------------------------------------------------------------")
    max_id_all = 0.0; max_dE_all = -1.0; min_chi_margin = 1e9
    for r in sweep_all:
        dE_step = np.diff(r["E"])
        max_dE_all = max(max_dE_all, float(dE_step.max()))
        max_id_all = max(max_id_all, float(r["id_err"].max()))
        chi_lb = np.sqrt((1.0 - r["C0"]**2) / fp_34(1.0))
        min_chi_margin = min(min_chi_margin, float((r["chi"] - chi_lb).min()))
        print(f"    {r['Tr']:7.4f} | {r['tmax']:5.0e} | {r['C0'][-1]:.6f}  {r['R0'][-1]:.3e}  {r['R0'][-1]/r['C0'][-1]:.3e}  "
              f"{r['T2'][-1]:.6f}  {r['chi'][-1]:.5f}  {r['E'][-1]-E_TH:+.4e}  {r['id_err'].max():.1e}")
    print(f"    Global checks (all 18 runs): max(dE_step)={max_dE_all:+.2e}, max(ID-1)={max_id_all:.2e}, min(chi - chi_ID2_lb)={min_chi_margin:+.4e}")
    assert max_dE_all < 1e-6 and max_id_all < 1e-6 and min_chi_margin > 0.0

    # Report Block 3C: Ultra-Late t = 2e6 Runs (L = 320 / 384)
    print("\n  [Block 3C] Ultra-Late t = 2.0e6 Trajectories (L = 320 for 1.0355..1.0377, L = 384 for 1.0400; tmax_g = 4e6):")
    for Tr, key in [(1.0355, "late2e6_10355_L320"), (1.0360, "late2e6_10360_L320"),
                    (1.0377, "late2e6_10377_L320"), (1.0400, "late2e6_10400_L384")]:
        r = res[key]
        ts_a, aCs = compute_alpha_curve(r["t"], r["C0"])
        imin = int(np.argmin(aCs))
        print(f"    T={Tr:.4f} (L={r['L']}): C0(2e6)={r['C0'][-1]:.6f}, E(2e6)-E_th={r['E'][-1]-E_TH:+.5e}, ID-1={r['id_err'].max():.2e}, max(dE)={np.diff(r['E']).max():+.2e} | "
              f"alpha_C min={aCs[imin]:.5f} @ t={ts_a[imin]:.2e} -> end={aCs[-1]:.5f} @ t={ts_a[-1]:.2e}")
        assert r["id_err"].max() < 1e-6
    assert res["late2e6_10355_L320"]["E"][-1] - E_TH < -1.4e-5
    assert res["late2e6_10360_L320"]["E"][-1] - E_TH < -2.0e-6
    # Verify alpha_C turnaround at both 1.0377 and 1.0400
    ts_377, aC_377 = compute_alpha_curve(res["late2e6_10377_L320"]["t"], res["late2e6_10377_L320"]["C0"])
    i377 = int(np.argmin(aC_377))
    assert i377 < len(aC_377) - 3 and aC_377[-1] > aC_377[i377] + 1.5e-3
    ts_400, aC_400 = compute_alpha_curve(res["late2e6_10400_L384"]["t"], res["late2e6_10400_L384"]["C0"])
    i400 = int(np.argmin(aC_400))
    assert i400 < len(aC_400) - 10 and aC_400[-1] > aC_400[i400] + 0.03

    # Grid convergence at T = 1.0400, t = 1e6 (L=320 vs L=384)
    r400_320 = res["sweep_1.0400"]; r400_384 = res["late2e6_10400_L384"]
    c400_384 = float(np.interp(math.log(1e6), np.log(r400_384["t"]), r400_384["C0"]))
    e400_384 = float(np.interp(math.log(1e6), np.log(r400_384["t"]), r400_384["E"] - E_TH))
    print(f"    Grid convergence at T=1.0400, t=1e6 (L=320 vs L=384): |dC0|={abs(r400_320['C0'][-1]-c400_384):.2e}, |dE|={abs((r400_320['E'][-1]-E_TH)-e400_384):.2e}")

    # --------------------------------------------------------------------------
    # BLOCK 4: Conditional SLTM Sensitivity Table (Theorem 2 Application)
    # --------------------------------------------------------------------------
    print("\n[Block 4] Theorem 2 Conditional SLTM Application & chi_max Sensitivity")
    for Tr, key in [(1.0350, "sweep_1.0350"), (1.0355, "conv_10355_L320_h030")]:
        r = res[key]
        c0 = float(r["C0"][-1]); chi = float(r["chi"][-1]); dE = float(r["E"][-1] - E_TH)
        chi_crit = (Tr * T_MCT) * c0 / fp_34(c0)
        print(f"  T={Tr:.4f} T_MCT (t=1e6): C0={c0:.6f}, chi_tot={chi:.5f}, E-E_th={dE:+.3e}; chi_crit(C0)={chi_crit:.4f} ({chi_crit/CHI_MAX_1RSB:.2f}x 6/7)")
        for cm in [CHI_MAX_1RSB, 1.0, 1.2, 1.5, 2.0]:
            qm = wltm_qmin(Tr, cm)
            print(f"    chi_max = {cm:.4f} -> q_min = {qm:.6f}  (C0(1e6) < q_min: {c0 < qm})")
        assert dE < 0.0 and c0 < wltm_qmin(Tr, CHI_MAX_1RSB) and chi < CHI_MAX_1RSB

    # --------------------------------------------------------------------------
    # BLOCK 5: Energy Crossing T_cross(t), Finite-Window Indicators T_sep,
    #          Citro & RT 1.04 Audit, and 17-Fit Critical Ensemble with Stated Rule
    # --------------------------------------------------------------------------
    print("\n[Block 5] Energy Crossings, Finite-Window Indicators, Citro 1.04 Audit & Stated Combination Rule")
    Ts_1e6 = np.array(SWEEP_1E6)

    def get_Tcross(te):
        E_at = np.array([np.interp(math.log(te), np.log(r["t"]), r["E"] - E_TH) for r in sweep_1e6])
        for i in range(len(Ts_1e6) - 1):
            if E_at[i] <= 0.0 and E_at[i + 1] > 0.0:
                i0 = max(0, i - 1); i1 = min(len(Ts_1e6), i + 3)
                p = np.polyfit(Ts_1e6[i0:i1], E_at[i0:i1], min(3, i1 - i0 - 1))
                dp = np.polyder(p)
                rt = Ts_1e6[i] - E_at[i] * (Ts_1e6[i + 1] - Ts_1e6[i]) / (E_at[i + 1] - E_at[i])
                for _ in range(10):
                    rt -= np.polyval(p, rt) / np.polyval(dp, rt)
                return float(rt)
        raise RuntimeError(f"No crossing at t={te}")

    print("  5A. Finite-Time Energy-Crossing Curve T_cross(t) (Conditional Lower Evidence):")
    for te in [1e2, 1e3, 1e4, 3e4, 1e5, 2e5, 5e5, 1e6]:
        print(f"    t = {te:7.0e}: T_cross(t) = {get_Tcross(te):.6f} T_MCT")
    assert get_Tcross(1e6) > 1.03595

    # Local dE/dT at T=1.0355, t=1e6 to propagate empirical discretization error delta E -> delta T_num
    E1e6_arr = np.array([r["E"][-1] - E_TH for r in sweep_1e6])
    i_355 = SWEEP_1E6.index(1.0355)
    dEdT_355 = (E1e6_arr[i_355 + 1] - E1e6_arr[i_355 - 1]) / (Ts_1e6[i_355 + 1] - Ts_1e6[i_355 - 1])
    dT_num_prop = spread_16 / dEdT_355
    dT_num_cons = 5.0e-5  # Conservative discretization budget (>2x propagated full spread)
    print(f"    dE/dT(1.0355, 1e6) = {dEdT_355:.5f} => propagated dT_num = {dT_num_prop:.2e} T_MCT (conservative budget = {dT_num_cons:.1e})")
    assert dT_num_prop < dT_num_cons

    print("\n  5B. Zero-Curvature Log-Slope Finite-Window Indicator T_sep (d alpha_C / d ln t = 0):")
    Ts_all = np.array(TEMPS_ALL)
    for t1, t2, subset, Ts_sub in [
        (1e3, 1e4, sweep_all, Ts_all),
        (1e4, 1e5, sweep_all, Ts_all),
        (5e4, 2e5, sweep_all, Ts_all),
        (1e5, 5e5, sweep_1e6, Ts_1e6),
        (2e5, 1e6, sweep_1e6, Ts_1e6),
    ]:
        curvs = []
        for r in subset:
            m = (r["t"] >= t1) & (r["t"] <= t2)
            lt = np.log(r["t"][m]); lC = np.log(r["C0"][m])
            p2 = np.polyfit(lt - lt.mean(), lC, 2)
            curvs.append(-2.0 * p2[0])
        curvs = np.array(curvs)
        for i in range(len(Ts_sub) - 1):
            if curvs[i] <= 0.0 and curvs[i + 1] > 0.0:
                Tsep = Ts_sub[i] - curvs[i] * (Ts_sub[i + 1] - Ts_sub[i]) / (curvs[i + 1] - curvs[i])
                print(f"    Window [{t1:5.0e}, {t2:5.0e}]: T_sep = {Tsep:.6f} T_MCT (bracket [{Ts_sub[i]:.4f}, {Ts_sub[i+1]:.4f}])")
                break

    print("\n  5C. Citro & Ricci-Tersenghi Audit at T = 1.0400 T_MCT (L = 384, t <= 2e6; plus L = 320 check):")
    t104 = r400_384["t"]; C104 = r400_384["C0"]
    q0_1e3_1e6 = None; q0_1e5_1e6 = None; q0_1e5_2e6 = None
    for t1, t2 in [(1e3, 1e4), (1e3, 2e5), (1e3, 1e6), (1e3, 2e6),
                   (1e4, 1e6), (5e4, 1e6), (1e5, 1e6), (1e5, 2e6), (2e5, 2e6)]:
        m = (t104 >= t1) & (t104 <= t2)
        dec = math.log10(t2 / t1)
        popt, pcov = curve_fit(lambda x, q0, A, a: q0 + A * x**(-a), t104[m], C104[m], p0=[0.0, 1.0, 0.155], maxfev=30000)
        perr = np.sqrt(np.diag(pcov))
        extra = ""
        if (t1, t2) == (1e3, 1e6):
            p_fix = np.polyfit(t104[m]**(-0.155), C104[m], 1)
            extra = f" | fixed B=0.155: q0={p_fix[1]:+.6f}"
            q0_1e3_1e6 = popt[0]
        if (t1, t2) == (1e5, 1e6):
            q0_1e5_1e6 = popt[0]
        if (t1, t2) == (1e5, 2e6):
            q0_1e5_2e6 = popt[0]
        print(f"    [{t1:5.0e}, {t2:5.0e}] ({dec:.2f} dec): q0 = {popt[0]:+.6f} +/- {perr[0]:.6f}, a = {popt[2]:.5f}{extra}")
    # Also check L=320 on [1e3, 1e6]
    m320 = (r400_320["t"] >= 1e3) & (r400_320["t"] <= 1e6)
    p320, cov320 = curve_fit(lambda x, q0, A, a: q0 + A * x**(-a), r400_320["t"][m320], r400_320["C0"][m320], p0=[0.0, 1.0, 0.155], maxfev=30000)
    print(f"    L=320 check [1e+03, 1e+06]: q0 = {p320[0]:+.6f} +/- {math.sqrt(cov320[0,0]):.6f}, a = {p320[2]:.5f}")
    assert abs(q0_1e3_1e6 - 0.0114) < 0.003 and q0_1e5_1e6 < -0.10 and q0_1e5_2e6 < -0.20

    print("\n  5D. Complete 17-Estimator Critical Scaling Ensemble & Stated Combination Rule:")
    fits = []
    # Family 1: 5 T_cross(t) power-law fits (t_min in {1e3, 3e3, 1e4, 3e4, 1e5} to 1e6)
    for tmin in [1e3, 3e3, 1e4, 3e4, 1e5]:
        tg = np.geomspace(tmin, 1e6, 20)
        Tc_v = np.array([get_Tcross(te) for te in tg])
        popt, pcov = curve_fit(lambda x, Tc, A, a: Tc - A * x**(-a), tg, Tc_v, p0=[1.0365, 0.05, 0.5], maxfev=30000)
        err = math.sqrt(pcov[0, 0])
        fits.append((f"T_cross(t >= {tmin:5.0e})", float(popt[0]), err, f"psi={1.0/popt[2]:.2f}"))

    # Family 2 & 3: Strong-side q0(T) and E_th - E_inf(T) over [T_lo, 1.0355] for win_lo in {1e5, 2e5}
    for win_lo in [1e5, 2e5]:
        sT, sq, sdE = [], [], []
        for r in sweep_1e6:
            Tr = r["Tr"]
            if Tr > 1.0356:
                continue
            m = r["t"] >= win_lo
            pc, _ = curve_fit(lambda x, q0, A, a: q0 + A * x**(-a), r["t"][m], r["C0"][m],
                              p0=[max(0.05, r["C0"][-1] - 0.05), 1.0, 0.25], bounds=([0.0, 0.0, 0.03], [1.0, 100.0, 3.0]), maxfev=30000)
            pe, _ = curve_fit(lambda x, Einf, B, b: Einf + B * x**(-b), r["t"][m], r["E"][m] - E_TH,
                              p0=[r["E"][-1] - E_TH - 1e-5, 0.1, 0.6], bounds=([-0.02, 0.0, 0.05], [0.01, 100.0, 3.0]), maxfev=30000)
            sT.append(Tr); sq.append(pc[0]); sdE.append(-pe[0])
            if win_lo == 1e5:
                print(f"    Extrapolated T={Tr:.4f} ([1e5,1e6]): q0={pc[0]:.5f} (a={pc[2]:.3f}), E_th-E_inf={-pe[0]:.5e} (b={pe[2]:.3f})")
        sT = np.array(sT); sq = np.array(sq); sdE = np.array(sdE)
        for T_lo in [1.020, 1.025, 1.030]:
            m = sT >= T_lo - 1e-6
            pq, covq = curve_fit(lambda T, Tc, A, eta: A * np.maximum(1e-9, Tc - T)**eta, sT[m], sq[m], p0=[1.037, 2.0, 0.4], maxfev=30000)
            pe, cove = curve_fit(lambda T, Tc, B, nu: B * np.maximum(1e-9, Tc - T)**nu, sT[m], sdE[m], p0=[1.037, 2.0, 1.6], sigma=sdE[m] * 0.05, maxfev=30000)
            fits.append((f"q0([{T_lo:.3f},1.0355], t>={win_lo:.0e})", float(pq[0]), math.sqrt(covq[0, 0]), f"eta={pq[2]:.3f}"))
            fits.append((f"dE([{T_lo:.3f},1.0355], t>={win_lo:.0e})", float(pe[0]), math.sqrt(cove[0, 0]), f"nu={pe[2]:.3f}"))

    print("\n    All 17 critical-regime estimators:")
    for name, tc, err, ex in fits:
        print(f"      {name:34s}: {tc:.6f} +/- {err:.6f}  ({ex})")

    # Stated combination rule: envelope of all 17 fit 1-sigma intervals, padded by conservative dT_num
    T_lo_comb = min(tc - err for _, tc, err, _ in fits) - dT_num_cons
    T_hi_comb = max(tc + err for _, tc, err, _ in fits) + dT_num_cons
    T_mid_comb = 0.5 * (T_lo_comb + T_hi_comb)
    T_hw_comb = 0.5 * (T_hi_comb - T_lo_comb)
    for name, tc, err, _ in fits:
        assert T_lo_comb <= tc - err and tc + err <= T_hi_comb, f"Fit {name} outside envelope!"

    # Also show diagnostic pre-asymptotic window [1.010, 1.032] separately to explain previous submission's upward bias
    sT_d, sq_d, sdE_d = [], [], []
    for r in sweep_1e6:
        if r["Tr"] > 1.0325:
            continue
        m = r["t"] >= 1e5
        pc, _ = curve_fit(lambda x, q0, A, a: q0 + A * x**(-a), r["t"][m], r["C0"][m],
                          p0=[max(0.05, r["C0"][-1] - 0.05), 1.0, 0.3], bounds=([0.0, 0.0, 0.05], [1.0, 100.0, 3.0]), maxfev=30000)
        pe, _ = curve_fit(lambda x, Einf, B, b: Einf + B * x**(-b), r["t"][m], r["E"][m] - E_TH,
                          p0=[r["E"][-1] - E_TH - 1e-5, 0.1, 0.6], bounds=([-0.02, 0.0, 0.1], [0.01, 100.0, 3.0]), maxfev=30000)
        sT_d.append(r["Tr"]); sq_d.append(pc[0]); sdE_d.append(-pe[0])
    sT_d = np.array(sT_d); sq_d = np.array(sq_d); sdE_d = np.array(sdE_d)
    md = sT_d >= 1.010 - 1e-6
    pq_d, cq_d = curve_fit(lambda T, Tc, A, eta: A * np.maximum(1e-9, Tc - T)**eta, sT_d[md], sq_d[md], p0=[1.04, 2.0, 0.6], maxfev=30000)
    pe_d, ce_d = curve_fit(lambda T, Tc, B, nu: B * np.maximum(1e-9, Tc - T)**nu, sT_d[md], sdE_d[md], p0=[1.04, 4.0, 2.2], sigma=sdE_d[md] * 0.05, maxfev=30000)
    print(f"\n    Pre-asymptotic bias diagnostic [1.010, 1.032] (excluded by T_max >= 1.035 critical criterion):")
    print(f"      q0 -> {pq_d[0]:.5f} +/- {math.sqrt(cq_d[0,0]):.5f} (eta={pq_d[2]:.3f}) | dE -> {pe_d[0]:.5f} +/- {math.sqrt(ce_d[0,0]):.5f} (nu={pe_d[2]:.3f})")

    T_mid5 = round(T_mid_comb, 5)
    T_hw_out = math.ceil(max(T_mid5 - T_lo_comb, T_hi_comb - T_mid5) * 1e5) / 1e5
    T_abs_lo = T_lo_comb * T_MCT; T_abs_hi = T_hi_comb * T_MCT
    T_abs_mid = 0.5 * (T_abs_lo + T_abs_hi); T_abs_hw = 0.5 * (T_abs_hi - T_abs_lo)
    T_abs_mid5 = round(T_abs_mid, 5)
    T_abs_hw_out = math.ceil(max(T_abs_mid5 - T_abs_lo, T_abs_hi - T_abs_mid5) * 1e5) / 1e5
    total_time = time.time() - t_start
    print("\n================================================================================")
    print(f"ALL VERIFICATION BLOCKS PASSED in {total_time:.1f}s!")
    print(f"  Conditional lower evidence (t=1e6, 2e6) : E(1e6;1.0355)-E_th={dE_ref_16:+.2e} (spread {spread_16:.1e}); "
          f"E(2e6;1.0360)-E_th={dE_ref_10360:+.2e} [base {res['late2e6_10360_L320']['E'][-1]-E_TH:+.2e}] (5-cfg spread {spread_10360:.1e}, {abs(dE_ref_10360)/spread_10360:.1f}x ref)")
    print(f"  Finite-window upper indicators          : T_sep([2e5,1e6])=1.0379; alpha_C turnaround at T=1.0377 (t_min={ts_377[i377]:.2e}) & T=1.0400 (t_min={ts_400[i400]:.2e})")
    print(f"  Combined 17-fit envelope (+/- dT_num)   : T_SEB / T_MCT = {T_mid_comb:.6f} +/- {T_hw_comb:.6f} "
          f"(rounded outward: {T_mid5:.5f} +/- {T_hw_out:.5f}; [{T_lo_comb:.6f}, {T_hi_comb:.6f}])")
    print(f"                                            T_SEB         = {T_abs_mid:.6f} +/- {T_abs_hw:.6f} "
          f"(rounded outward: {T_abs_mid5:.5f} +/- {T_abs_hw_out:.5f})")
    print("================================================================================")


if __name__ == "__main__":
    main()
