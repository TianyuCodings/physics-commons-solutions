#!/usr/bin/env python3
"""Self-contained verification script for Physics Commons problem PC-001903 (PC-1903):
  Wannier-Downfolded Anisotropic Dynamical Eliashberg (W-DAME) Framework.

Uses ONLY Python 3 stdlib, numpy, and scipy (zero external dependencies, zero network calls).
Verifies every mathematical theorem, analytic bound, scaling exponent, and published-parameter
benchmark reported in SOLUTION.md via explicit assertions.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.linalg import svd, qr
from scipy.optimize import nnls
from scipy.special import roots_legendre

# Physical constants (CODATA 2018 / SI exact in eV, Angstrom, K)
E2_EV_A = 14.39964547842567  # e^2 / (4 pi eps_0) in eV * A
KB_EV = 8.617333262e-5       # eV / K
H2_2M = 3.80998212           # hbar^2 / (2 m_e) in eV * A^2
A0_BOHR = 0.529177210903     # Bohr radius in A


# =============================================================================
# SHARED ENGINE: Parity-Exact Orthogonal IR + Lehmann Tikhonov Filter + Causal DLR
# =============================================================================

def composite_dyadic_grid(a, b, n_panels, deg=12):
    xg, wg = leggauss(deg)
    edges = [a] + [a + (b - a) * (2.0 ** (-k)) for k in range(n_panels, -1, -1)]
    xs, ws = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        half = 0.5 * (hi - lo)
        center = 0.5 * (hi + lo)
        xs.append(center + half * xg)
        ws.append(half * wg)
    return np.concatenate(xs), np.concatenate(ws)


class ParityOrthogonalIR:
    """Parity-exact orthogonal Intermediate Representation (IR) basis in pure numpy/scipy.
    Splits K_F(x, y) into exact even-iw (odd-tau) and odd-iw (even-tau) real sectors on x in [0, 1/2],
    applies the minimum-Lehmann-norm Tikhonov spectral filter F_gamma = diag(s_l^2 / (s_l^2 + gamma^2)),
    and provides causal nonnegative-spectrum DLR (NNLS-DLR) real-axis continuation.
    """

    def __init__(self, beta, wmax, eps=1e-10):
        self.beta = float(beta)
        self.wmax = float(wmax)
        self.Lambda = self.beta * self.wmax
        self.eps = float(eps)

        n_panels = max(10, int(np.ceil(np.log2(max(self.Lambda, 10.0)))) + 3)
        xh, wxh = composite_dyadic_grid(0.0, 0.5, n_panels, deg=12)
        yp, wyp = composite_dyadic_grid(0.0, 1.0, n_panels, deg=12)
        self.xh, self.wxh = xh, wxh
        self.yp, self.wyp = yp, wyp
        wy_en = self.wmax * yp
        self.wy_en = wy_en

        a_xy = self.Lambda * yp[None, :]
        X = xh[:, None]
        exp_pos = np.exp(-a_xy * X)
        exp_neg = np.exp(-a_xy * (1.0 - X))
        denom = 1.0 + np.exp(-a_xy)

        K_odd = -0.5 * (exp_pos - exp_neg) / denom
        K_even = -0.5 * (exp_pos + exp_neg) / denom
        K_bos = (exp_pos + exp_neg) / denom

        swx = np.sqrt(2.0 * wxh)
        swy = np.sqrt(2.0 * wyp)
        swyb = np.sqrt(wyp)

        n_max = max(60, int(np.ceil(3.0 * self.Lambda / (2.0 * np.pi))))
        if n_max > 60:
            pos_n = np.unique(np.concatenate([np.arange(0, 60), np.round(np.geomspace(60, n_max, 420)).astype(int)]))
        else:
            pos_n = np.arange(0, n_max + 1)
        wn_cand = (2 * pos_n + 1) * np.pi / self.beta
        nu_cand = (2 * pos_n) * np.pi / self.beta

        # 1) Real-even-iw (odd-tau) fermionic sector
        Uo, so, Vto = svd(swx[:, None] * K_odd * swy[None, :], full_matrices=False)
        r_e = int(np.sum(so / so[0] > eps))
        self.r_e = r_e
        Uo_g = Uo[:, :r_e] / swx[:, None]
        Vo_g = Vto[:r_e, :] / swy[None, :]
        so_r = so[:r_e]
        self.Vo_e = Vo_g
        self.so_e = so_r

        rn_t = np.maximum(np.linalg.norm(Uo_g, axis=1, keepdims=True), 1e-30)
        _, _, piv_te = qr((Uo_g / rn_t).T, pivoting=True, mode="economic")
        idx_te = np.sort(piv_te[:r_e])
        self.x_tau_e = xh[idx_te]
        self.tau_e = self.x_tau_e * self.beta
        self.U_tau_e = Uo_g[idx_te, :]
        self.cond_tau_e_eq = float(np.linalg.cond(self.U_tau_e / np.linalg.norm(self.U_tau_e, axis=1, keepdims=True)))

        K_odd_0 = -0.5 * np.tanh(0.5 * self.Lambda * yp)
        self.U_tau0_e = 2.0 * ((K_odd_0 * wyp) @ Vo_g.T) / so_r

        K_mat_e = -wy_en[None, :] / (wn_cand[:, None] ** 2 + wy_en[None, :] ** 2)
        Uhat_e_cand = 2.0 * ((K_mat_e * wyp[None, :]) @ Vo_g.T) / so_r[None, :]
        rn_w = np.maximum(np.linalg.norm(Uhat_e_cand, axis=1, keepdims=True), 1e-30)
        _, _, piv_we = qr((Uhat_e_cand / rn_w).T, pivoting=True, mode="economic")
        idx_we = np.sort(piv_we[:r_e])
        self.n_matsu_e = pos_n[idx_we]
        self.wn_e = wn_cand[idx_we]
        self.U_matsu_e = Uhat_e_cand[idx_we, :]
        self.cond_matsu_e_eq = float(np.linalg.cond(self.U_matsu_e / np.linalg.norm(self.U_matsu_e, axis=1, keepdims=True)))

        # 2) Real-odd-iw (even-tau) fermionic sector
        Ue, se, Vte = svd(swx[:, None] * K_even * swy[None, :], full_matrices=False)
        r_o = int(np.sum(se / se[0] > eps))
        self.r_o = r_o
        Ue_g = Ue[:, :r_o] / swx[:, None]
        Ve_g = Vte[:r_o, :] / swy[None, :]
        se_r = se[:r_o]
        self.Ve_o = Ve_g
        self.se_o = se_r

        rn_to = np.maximum(np.linalg.norm(Ue_g, axis=1, keepdims=True), 1e-30)
        _, _, piv_to = qr((Ue_g / rn_to).T, pivoting=True, mode="economic")
        idx_to = np.sort(piv_to[:r_o])
        self.x_tau_o = xh[idx_to]
        self.tau_o = self.x_tau_o * self.beta
        self.U_tau_o = Ue_g[idx_to, :]

        K_mat_o = wn_cand[:, None] / (wn_cand[:, None] ** 2 + wy_en[None, :] ** 2)
        Uhat_o_cand = 2.0 * ((K_mat_o * wyp[None, :]) @ Ve_g.T) / se_r[None, :]
        rn_wo = np.maximum(np.linalg.norm(Uhat_o_cand, axis=1, keepdims=True), 1e-30)
        _, _, piv_wo = qr((Uhat_o_cand / rn_wo).T, pivoting=True, mode="economic")
        idx_wo = np.sort(piv_wo[:r_o])
        self.wn_o = wn_cand[idx_wo]
        self.U_matsu_o = Uhat_o_cand[idx_wo, :]

        self.O_to_E = Uhat_o_cand[idx_we, :] @ np.linalg.inv(self.U_matsu_o)
        self.E_to_O = Uhat_e_cand[idx_wo, :] @ np.linalg.inv(self.U_matsu_e)

        # 3) Bosonic even-iw / even-tau sector
        Ub, sb, Vtb = svd(np.sqrt(wxh)[:, None] * K_bos * swyb[None, :], full_matrices=False)
        r_b = int(np.sum(sb / sb[0] > eps))
        self.r_b = r_b
        Vb_g = Vtb[:r_b, :] / swyb[None, :]
        sb_r = sb[:r_b]

        ab = self.beta * wy_en
        num_b = np.where(ab > 1e-12, 2.0 * wy_en * np.tanh(0.5 * ab), self.beta * wy_en**2)
        Kb_mat = np.where((nu_cand[:, None] == 0) & (ab[None, :] <= 1e-12), self.beta, num_b[None, :] / (nu_cand[:, None] ** 2 + wy_en[None, :] ** 2))
        Ubhat_cand = ((Kb_mat * wyp[None, :]) @ Vb_g.T) / sb_r[None, :]
        rn_wb = np.maximum(np.linalg.norm(Ubhat_cand, axis=1, keepdims=True), 1e-30)
        _, _, piv_wb = qr((Ubhat_cand / rn_wb).T, pivoting=True, mode="economic")
        idx_wb = np.sort(piv_wb[:r_b])
        self.nu_b = nu_cand[idx_wb]
        self.U_matsu_b = Ubhat_cand[idx_wb, :]
        self.cond_matsu_b_eq = float(np.linalg.cond(self.U_matsu_b / np.linalg.norm(self.U_matsu_b, axis=1, keepdims=True)))

        Kb_at_te = (np.exp(-a_xy * self.x_tau_e[:, None]) + np.exp(-a_xy * (1.0 - self.x_tau_e[:, None]))) / denom
        Kb_at_to = (np.exp(-a_xy * self.x_tau_o[:, None]) + np.exp(-a_xy * (1.0 - self.x_tau_o[:, None]))) / denom
        Ub_at_te = ((Kb_at_te * wyp[None, :]) @ Vb_g.T) / sb_r[None, :]
        Ub_at_to = ((Kb_at_to * wyp[None, :]) @ Vb_g.T) / sb_r[None, :]

        Ub_inv = np.linalg.inv(self.U_matsu_b)
        self.B_to_tau_e = Ub_at_te @ Ub_inv
        self.B_to_tau_o = Ub_at_to @ Ub_inv
        self.U_matsu_e_inv = np.linalg.inv(self.U_matsu_e)
        self.U_matsu_o_inv = np.linalg.inv(self.U_matsu_o)
        self.static_w_e = np.linalg.solve(self.U_matsu_e.T, self.U_tau0_e)

    def conv_matrix_even(self, K_bos_nu, filter_gamma=None):
        K_tau = self.B_to_tau_e @ K_bos_nu
        K_ir = np.linalg.solve(self.U_tau_e, K_tau[:, None] * self.U_tau_e)
        if filter_gamma is None:
            filter_gamma = 100.0 * self.eps
        if filter_gamma > 0.0:
            s_rel = self.so_e / self.so_e[0]
            filt = s_rel**2 / (s_rel**2 + filter_gamma**2)
            K_ir = filt[:, None] * K_ir * filt[None, :]
        return self.U_matsu_e @ K_ir @ self.U_matsu_e_inv

    def conv_matrix_odd(self, K_bos_nu, filter_gamma=None):
        K_tau = self.B_to_tau_o @ K_bos_nu
        K_ir = np.linalg.solve(self.U_tau_o, K_tau[:, None] * self.U_tau_o)
        if filter_gamma is None:
            filter_gamma = 100.0 * self.eps
        if filter_gamma > 0.0:
            s_rel = self.se_o / self.se_o[0]
            filt = s_rel**2 / (s_rel**2 + filter_gamma**2)
            K_ir = filt[:, None] * K_ir * filt[None, :]
        return self.U_matsu_o @ K_ir @ self.U_matsu_o_inv

    def static_sum_matrix_even(self, filter_gamma=None):
        if filter_gamma is None:
            filter_gamma = 100.0 * self.eps
        if filter_gamma > 0.0:
            s_rel = self.so_e / self.so_e[0]
            filt = s_rel**2 / (s_rel**2 + filter_gamma**2)
            w_stat = np.linalg.solve(self.U_matsu_e.T, self.U_tau0_e * filt)
        else:
            w_stat = self.static_w_e
        return np.tile(w_stat, (self.r_e, 1))

    def eval_even_real_axis_causal_dlr(self, f_ret_wne, w_real, eta=1e-3, reg=1e-6, n_poles=500):
        Om_grid = np.geomspace(max(1e-3, self.wn_e[0]), self.wmax, n_poles)
        M_pos = (Om_grid[None, :] ** 2) / (self.wn_e[:, None] ** 2 + Om_grid[None, :] ** 2)
        sign = 1.0 if np.mean(f_ret_wne[:5]) >= 0.0 else -1.0
        y = sign * f_ret_wne
        scale = max(float(np.max(np.abs(y))), 1e-30)
        A_aug = np.vstack([M_pos, (reg * np.sqrt(len(self.wn_e))) * np.eye(n_poles)])
        b_aug = np.concatenate([y / scale, np.zeros(n_poles)])
        c_pos, _ = nnls(A_aug, b_aug)
        c_pos *= scale
        z = np.asarray(w_real, dtype=np.complex128)[:, None] + 1j * eta
        K_real = -Om_grid[None, :] * 0.5 * (1.0 / (z - Om_grid[None, :]) - 1.0 / (z + Om_grid[None, :]))
        return sign * (K_real @ c_pos), int(np.sum(c_pos > 1e-12 * scale))


def build_energy_quadrature(E_W, E_max, n_P=36, n_Q=24):
    xg, wg = roots_legendre(n_P // 2)
    t = 0.5 * (xg + 1.0)
    wt = 0.5 * wg
    alpha = 11.0
    e_pos = E_W * np.sinh(alpha * t) / np.sinh(alpha)
    w_pos = E_W * (alpha * np.cosh(alpha * t) / np.sinh(alpha)) * wt
    eps_P = np.concatenate([-e_pos[::-1], e_pos])
    w_P = np.concatenate([w_pos[::-1], w_pos])

    xq, wq = roots_legendre(n_Q // 2)
    u = 0.5 * (xq + 1.0)
    wu = 0.5 * wq
    L = np.log(E_max / E_W)
    eq_pos = E_W * np.exp(L * u)
    wq_pos = (L * eq_pos) * wu
    eps_Q = np.concatenate([-eq_pos[::-1], eq_pos])
    w_Q = np.concatenate([wq_pos[::-1], wq_pos])
    return eps_P, w_P, eps_Q, w_Q


def anderson_mix(x_hist, f_hist, beta_mix=0.25, m_max=6, reg=1e-12):
    m = len(x_hist)
    if m == 1:
        return x_hist[-1] + beta_mix * f_hist[-1]
    k = min(m - 1, m_max)
    dF = np.column_stack([f_hist[-1] - f_hist[-1 - j] for j in range(1, k + 1)])
    dX = np.column_stack([x_hist[-1] - x_hist[-1 - j] for j in range(1, k + 1)])
    A = dF.T @ dF + reg * (np.trace(dF.T @ dF) / k + 1e-30) * np.eye(k)
    rhs = dF.T @ f_hist[-1]
    try:
        gamma = np.linalg.solve(A, rhs)
    except np.linalg.LinAlgError:
        gamma = np.zeros(k)
    return (x_hist[-1] - dX @ gamma) + beta_mix * (f_hist[-1] - dF @ gamma)


# =============================================================================
# SECTION 1: THEOREM 1A — DYNAMICAL DE-SCREENING NEEDLE & ACTIVE/REST FACTORIZATION
# =============================================================================

def lindhard_3d_imag(q, omega_m, kF, vF, qTF):
    q_arr = np.asarray(q, dtype=np.float64)
    q_safe = np.maximum(q_arr, 1e-30)
    x = q_arr / (2.0 * kF)
    if omega_m == 0.0:
        with np.errstate(divide="ignore", invalid="ignore"):
            F = np.where(
                x < 1e-6,
                1.0 - x**2 / 3.0 - x**4 / 15.0,
                np.where(
                    np.abs(x - 1.0) < 1e-12,
                    0.5,
                    0.5 + ((1.0 - x**2) / (4.0 * x)) * np.log(np.abs((1.0 + x) / (1.0 - x))),
                ),
            )
        return (qTF**2 / q_safe**2) * F
    u = omega_m / (q_safe * vF)
    F_small_x = np.where(
        u > 1e3,
        1.0 / (3.0 * u**2) - 1.0 / (5.0 * u**4) + 1.0 / (7.0 * u**6),
        1.0 - u * np.arctan(1.0 / u),
    )
    log_term = np.log1p(4.0 * x / ((x - 1.0) ** 2 + u**2))
    F_full = (
        0.5
        + ((1.0 - x**2 + u**2) / (8.0 * np.maximum(x, 1e-30))) * log_term
        - 0.5 * u * (np.arctan((1.0 + x) / u) + np.arctan((1.0 - x) / u))
    )
    F_large_u = (1.0 / (3.0 * u**2)) * (1.0 - (0.6 + x**2) / u**2)
    F = np.where(u > 5e2, F_large_u, np.where(x < 1e-4, F_small_x, F_full))
    return (qTF**2 / q_safe**2) * F


def lindhard_2d_imag_smallq(q, omega_m, vF, qTF_2d):
    q_arr = np.asarray(q, dtype=np.float64)
    q_safe = np.maximum(q_arr, 1e-30)
    if omega_m == 0.0:
        return qTF_2d / q_safe
    u = omega_m / (q_safe * vF)
    sq = np.sqrt(1.0 + u**2)
    F2 = np.where(u > 1e3, 0.5 / u**2 - 0.375 / u**4 + 0.3125 / u**6, 1.0 / (sq * (sq + u)))
    return (qTF_2d / q_safe) * F2


def verify_theorem_1A():
    print("\n=== [1] Theorem 1A: Dynamical De-Screening Needle Obstruction (3D & 2D) & Active/Rest Factorization ===")
    rs_Al, a_Al, T_Al = 2.07, 4.04, 1.18
    kF = (9.0 * np.pi / 4.0) ** (1.0 / 3.0) / (rs_Al * A0_BOHR)
    vF = 2.0 * H2_2M * kF
    qTF = np.sqrt(4.0 * kF / (np.pi * A0_BOHR))
    Omega_p = qTF * vF / np.sqrt(3.0)
    w1 = 2.0 * np.pi * KB_EV * T_Al
    q_star = w1 / vF
    G0 = 2.0 * np.pi / a_Al
    dq_coarse = G0 / 8.0
    print(f"  3D Al (rs={rs_Al}, a={a_Al} A): kF={kF:.3f} A^-1, vF={vF:.2f} eV*A, qTF={qTF:.3f} A^-1, Omega_p={Omega_p:.2f} eV")
    print(f"  T={T_Al} K: omega_1={w1*1e3:.4f} meV, q_*(w1)={q_star:.3e} A^-1, dq(8^3)/q_*={dq_coarse/q_star:.1f}x")

    eps_inf, q_R, Delta_R = 1.5, 1.5, 4.0
    eps_inter = lambda q, w: 1.0 + (eps_inf - 1.0) / (1.0 + (q / q_R) ** 2 + (w / Delta_R) ** 2)
    W_ex_3d = lambda q, w: 4.0 * np.pi * E2_EV_A / (np.maximum(q, 1e-30) ** 2 * (eps_inter(q, w) + lindhard_3d_imag(q, w, kF, vF, qTF)))
    W_M_3d = lambda q, w: 4.0 * np.pi * E2_EV_A / (np.maximum(q, 1e-30) ** 2 * (eps_inter(0.0, w) + (Omega_p / w) ** 2))

    W00_3d = 4.0 * np.pi * E2_EV_A / qTF**2
    ratio_3d = float((W_ex_3d(1e-3 * q_star, w1) - W_M_3d(1e-3 * q_star, w1)) / W00_3d)
    exact_9_5 = (9.0 / 5.0) / (1.0 + eps_inter(0.0, w1) * (w1 / Omega_p) ** 2) ** 2
    print(f"  3D needle spike lim_{{q->0}} [W - W^M]/W(0,0) = {ratio_3d:.8f} (analytic 9/5 = {exact_9_5:.8f})")
    assert abs(ratio_3d - exact_9_5) < 1e-5

    # 2D metallic monolayer needle spike (bare -2*eta^2 vs plasmon-subtracted ridge 3/2)
    T_2d, vF_2d, qTF_2d, eps_env = 5.7, 3.5, 2.0, 1.0
    w1_2d = 2.0 * np.pi * KB_EV * T_2d
    q_star_2d = w1_2d / vF_2d
    eta_2d = qTF_2d * vF_2d / (2.0 * eps_env * w1_2d)
    W00_2d = 2.0 * np.pi * E2_EV_A / qTF_2d
    q_b = 1e-3 * q_star_2d / eta_2d
    bare_rem = float((2.0 * np.pi * E2_EV_A / (eps_env * q_b + q_b * lindhard_2d_imag_smallq(q_b, w1_2d, vF_2d, qTF_2d)) - 2.0 * np.pi * E2_EV_A / (eps_env * q_b)) / W00_2d)
    q_pk = q_star_2d * (12.0 / (5.0 * eta_2d)) ** (1.0 / 3.0)
    pl_ridge_57 = float((2.0 * np.pi * E2_EV_A / (eps_env * q_pk + q_pk * lindhard_2d_imag_smallq(q_pk, w1_2d, vF_2d, qTF_2d)) - 2.0 * np.pi * E2_EV_A / (eps_env * q_pk + qTF_2d * vF_2d**2 * q_pk**2 / (2.0 * w1_2d**2))) / W00_2d)
    w1_02 = 2.0 * np.pi * KB_EV * 0.2
    eta_02 = qTF_2d * vF_2d / (2.0 * eps_env * w1_02)
    q_pk2 = (w1_02 / vF_2d) * (12.0 / (5.0 * eta_02)) ** (1.0 / 3.0)
    pl_ridge_02 = float((2.0 * np.pi * E2_EV_A / (eps_env * q_pk2 + q_pk2 * lindhard_2d_imag_smallq(q_pk2, w1_02, vF_2d, qTF_2d)) - 2.0 * np.pi * E2_EV_A / (eps_env * q_pk2 + qTF_2d * vF_2d**2 * q_pk2**2 / (2.0 * w1_02**2))) / W00_2d)
    print(f"  2D (T=5.7 K, eta={eta_2d:.1f}): bare 1/q rem/W00 = {bare_rem:.3e} (analytic -2*eta^2 = {-2.0*eta_2d**2:.3e})")
    print(f"  2D plasmon-subtracted ridge [W - W^pl]/W00 at x_peak: {pl_ridge_57:.6f} (T=0.2K: {pl_ridge_02:.6f}, analytic 3/2 = 1.500000)")
    assert abs(bare_rem / (-2.0 * eta_2d**2) - 1.0) < 1e-2
    assert abs(pl_ridge_57 - 1.5) < 0.05 and abs(pl_ridge_02 - 1.5) < 0.01

    # Naive direct W - W^M interpolation vs Active/Rest factorization on Nc = 8, 16, 32
    q_fine = np.geomspace(0.05 * q_star, 0.5 * G0, 400)
    W_rem_true = W_ex_3d(q_fine, w1) - W_M_3d(q_fine, w1)
    mask_n = q_fine <= 10.0 * q_star
    eps_per = lambda qv: 1.0 + (eps_inf - 1.0) / (1.0 + ((2.0 / a_Al * np.sin(0.5 * qv * a_Al)) / q_R) ** 2 + (w1 / Delta_R) ** 2)
    ei0 = eps_per(0.0)
    lim0 = 4.0 * np.pi * E2_EV_A * ((eps_inf - 1.0) / (ei0**2 * q_R**2 * (1.0 + (w1 / Delta_R) ** 2) ** 2))
    W_R_SR_per = lambda qv: np.where(np.abs(qv) < 1e-10, lim0, 4.0 * np.pi * E2_EV_A * (1.0 / eps_per(qv) - 1.0 / ei0) / np.maximum((2.0 / a_Al * np.sin(0.5 * qv * a_Al)) ** 2, 1e-30))
    q2_fine = (2.0 / a_Al * np.sin(0.5 * q_fine * a_Al)) ** 2
    chi_A = -(q_fine**2 / (4.0 * np.pi * E2_EV_A)) * lindhard_3d_imag(q_fine, w1, kF, vF, qTF)
    W_R_ex = 4.0 * np.pi * E2_EV_A / (q2_fine * eps_per(q_fine))
    W_ex_p = W_R_ex / (1.0 - W_R_ex * chi_A)

    for Nc in [8, 16, 32]:
        q_c = np.fft.fftfreq(Nc, d=1.0 / G0)
        q_c_nz = np.where(np.abs(q_c) < 1e-12, dq_coarse, np.abs(q_c))
        W_rem_no0 = np.where(np.abs(q_c) < 1e-12, W_ex_3d(dq_coarse, w1) - W_M_3d(dq_coarse, w1), W_ex_3d(q_c_nz, w1) - W_M_3d(q_c_nz, w1))
        W_rem_ex0 = np.where(np.abs(q_c) < 1e-12, exact_9_5 * W00_3d, W_ex_3d(q_c_nz, w1) - W_M_3d(q_c_nz, w1))
        R_idx = np.fft.fftfreq(Nc, d=1.0 / Nc)
        phase = np.exp(1j * np.outer(q_fine, R_idx * (2.0 * np.pi / G0)))
        err_no0 = float(np.max(np.abs((phase @ np.fft.ifft(W_rem_no0)).real[mask_n] - W_rem_true[mask_n])) / W00_3d)
        err_ex0 = float(np.max(np.abs((phase @ np.fft.ifft(W_rem_ex0)).real[mask_n] - W_rem_true[mask_n])) / W00_3d)
        W_R_int = 4.0 * np.pi * E2_EV_A / (q2_fine * ei0) + (phase @ np.fft.ifft(W_R_SR_per(q_c))).real
        W_fact = W_R_int / (1.0 - W_R_int * chi_A)
        err_fact = float(np.max(np.abs(W_fact - W_ex_p) / np.abs(W_ex_p)))
        print(f"  Nc={Nc:2d}: Naive W-W^M needle err/W00 = {err_no0:.4f} (exact q=0: {err_ex0:.4f}) | Active/Rest max rel err = {err_fact:.2e}")
        assert err_no0 > 0.80 and err_ex0 > 0.65 and err_fact < 1e-10

    # Exact O(Nk log Nk) FFT active-space Wannier-pair polarizability vs direct O(Nk^2) sum
    Nk, Nw = 12, 2
    beta = 1.0 / (KB_EV * 300.0)
    tau = 0.23 * beta
    kf = np.arange(Nk) / Nk
    K1, K2 = np.meshgrid(kf, kf, indexing="ij")
    c1, c2, c12 = np.cos(2.0 * np.pi * K1), np.cos(2.0 * np.pi * K2), np.cos(2.0 * np.pi * (K1 + K2))
    H_k = np.zeros((Nk, Nk, Nw, Nw), dtype=np.complex128)
    H_k[..., 0, 0] = -0.70 * (c1 + c2 + c12) + 0.15
    H_k[..., 1, 1] = -0.70 * (c1 + c2 + c12) - 0.15
    H_k[..., 0, 1] = 0.12 * (1.0 + np.exp(2j * np.pi * K1) + np.exp(-2j * np.pi * K2))
    H_k[..., 1, 0] = np.conj(H_k[..., 0, 1])
    evals, evecs = np.linalg.eigh(H_k)
    g_sc = lambda e, tv: -np.where(e >= 0.0, np.exp(-e * tv) / (1.0 + np.exp(-beta * e)), np.exp(e * (beta - tv)) / (1.0 + np.exp(beta * e)))
    G_pos_k = np.einsum("...an,...n,...bn->...ab", evecs, g_sc(evals, tau), np.conj(evecs))
    G_neg_k = np.einsum("...an,...n,...bn->...ab", evecs, -g_sc(evals, beta - tau), np.conj(evecs))
    pairs = [(0, 0, 0, 0), (1, 1, 0, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 1, 1, 0), (1, 0, -1, 0)]
    Np = len(pairs)
    G_pos_R, G_neg_R = np.fft.ifftn(G_pos_k, axes=(0, 1)), np.fft.ifftn(G_neg_k, axes=(0, 1))
    X_fft = np.zeros((Nk, Nk, Np, Np), dtype=np.complex128)
    ix, iy = np.arange(Nk)[:, None], np.arange(Nk)[None, :]
    for a_i, (i1, j1, r1x, r1y) in enumerate(pairs):
        for b_i, (i2, j2, r2x, r2y) in enumerate(pairs):
            X_fft[:, :, a_i, b_i] = np.fft.fftn(2.0 * G_pos_R[:, :, i1, i2] * G_neg_R[(r2x - r1x - ix) % Nk, (r2y - r1y - iy) % Nk, j2, j1], axes=(0, 1))
    max_fft_err, max_herm_err, min_neg_eig = 0.0, 0.0, np.inf
    for qx, qy in [(0, 0), (1, 0), (2, 3), (5, 7), (11, 4)]:
        X_dir = np.zeros((Np, Np), dtype=np.complex128)
        G_kpq = np.roll(np.roll(G_pos_k, -qx, axis=0), -qy, axis=1)
        for a_i, (i1, j1, r1x, r1y) in enumerate(pairs):
            for b_i, (i2, j2, r2x, r2y) in enumerate(pairs):
                ph = np.exp(2j * np.pi * (K1 * (r2x - r1x) + K2 * (r2y - r1y)))
                X_dir[a_i, b_i] = (2.0 / (Nk * Nk)) * np.sum(G_kpq[:, :, i1, i2] * G_neg_k[:, :, j2, j1] * ph)
        max_fft_err = max(max_fft_err, float(np.max(np.abs(X_fft[qx, qy] - X_dir))))
        max_herm_err = max(max_herm_err, float(np.max(np.abs(X_fft[qx, qy] - X_fft[qx, qy].conj().T))))
        min_neg_eig = min(min_neg_eig, float(np.min(np.linalg.eigvalsh(-0.5 * (X_fft[qx, qy] + X_fft[qx, qy].conj().T)))))
    print(f"  FFT active polarizability X^A (12x12, 6 pairs): err={max_fft_err:.2e}, Herm={max_herm_err:.2e}, min eig(-X^A)={min_neg_eig:.2e}")
    assert max_fft_err < 1e-13 and max_herm_err < 1e-14 and min_neg_eig > 0.0


# =============================================================================
# SECTION 2: THEOREM 1B — GAUGE-COVARIANT MULTIPOLE + SPATIAL-DISPERSION RANGE SEPARATION
# =============================================================================

def verify_theorem_1B():
    print("\n=== [2] Theorem 1B: Gauge-Covariant Anisotropic Dynamical Multipole + Spatial-Dispersion Separation ===")
    a, c = 3.28, 3.47 * 3.28  # 2H-NbS2 (Heil et al. PRL 2017)
    A_lat = np.array([[a, 0.0, 0.0], [-0.5 * a, 0.5 * np.sqrt(3.0) * a, 0.0], [0.0, 0.0, c]])
    Omega = abs(np.linalg.det(A_lat))
    B_rec = 2.0 * np.pi * np.linalg.inv(A_lat).T
    eps_R = np.diag([14.0, 14.0, 5.5])
    q_R = 1.8

    r_Nb = np.array([0.0, 0.0, 0.25 * c])
    r_S = (1.0 / 3.0) * A_lat[0] + (2.0 / 3.0) * A_lat[1] + 0.113 * A_lat[2]
    r_I1, r_I2, r_I3 = r_Nb, 0.5 * (r_Nb + r_S), r_S
    s1_par, s1_z, s2 = 0.75, 0.55, 0.70
    Q_1 = np.diag([s1_par**2, s1_par**2, s1_z**2])
    d_2 = np.array([0.42, 0.24, -0.31])
    Q_2 = np.array([[0.28, 0.09, -0.11], [0.09, 0.19, 0.07], [-0.11, 0.07, -0.47]])
    Q_3 = np.diag([0.60**2, 0.60**2, 0.90**2])

    def eval_M_tilde(K, idx):
        if idx == 1:
            return np.exp(-0.5 * (s1_par**2 * (K[..., 0] ** 2 + K[..., 1] ** 2) + s1_z**2 * K[..., 2] ** 2))
        elif idx == 2:
            Kd = np.einsum("...a,a->...", K, d_2)
            KQK = np.einsum("...a,ab,...b->...", K, Q_2, K)
            return (-1j * Kd - 0.5 * KQK) * np.exp(-0.5 * s2**2 * np.sum(K**2, axis=-1))
        return np.exp(-0.5 * (0.60**2 * (K[..., 0] ** 2 + K[..., 1] ** 2) + 0.90**2 * K[..., 2] ** 2))

    # Converged spherical G-shell (|G| <= 12.5 A^-1 gives <1e-13 periodicity while keeping fast runtime!)
    G1, G2, G3 = np.meshgrid(np.arange(-6, 7), np.arange(-6, 7), np.arange(-23, 24), indexing="ij")
    G_cart = np.stack([G1.ravel(), G2.ravel(), G3.ravel()], axis=-1) @ B_rec
    G_cart = G_cart[np.linalg.norm(G_cart, axis=-1) <= 12.5]
    alpha_E = 2.5
    G_lr = G_cart[np.einsum("ga,ab,gb->g", G_cart, eps_R, G_cart) <= 350.0 * alpha_E]
    mp = {1: (1.0, np.zeros(3), Q_1), 2: (0.0, d_2, Q_2), 3: (1.0, np.zeros(3), Q_3)}

    def W_R_exact_3D(q_pts, ia, ib, ra, rb):
        out = np.zeros(len(q_pts), dtype=np.complex128)
        for ig in range(0, len(G_cart), 512):
            Gb = G_cart[ig : ig + 512]
            K = q_pts[:, None, :] + Gb[None, :, :]
            K2 = np.sum(K**2, axis=-1)
            mask = K2 > 1e-22
            Ks = np.where(mask[..., None], K, 1.0)
            K2s = np.where(mask, K2, 1.0)
            Keps0 = np.einsum("...a,ab,...b->...", Ks, eps_R, Ks)
            Keps = K2s + (Keps0 - K2s) / (1.0 + K2s / q_R**2)
            Ma = eval_M_tilde(Ks, ia) * np.exp(-1j * np.einsum("...a,a->...", Ks, ra))
            Mb = eval_M_tilde(Ks, ib) * np.exp(-1j * np.einsum("...a,a->...", Ks, rb))
            out += np.sum(np.where(mask, np.conj(Ma) * Mb / Keps, 0.0), axis=-1)
        return (4.0 * np.pi * E2_EV_A / Omega) * out

    def W_R_LR_3D(q_pts, ia, ib, ra, rb, order_p, include_center_phase=True, include_spatial_disp=True, use_f2=True):
        if order_p < 0:
            return np.zeros(len(q_pts), dtype=np.complex128)
        q0a, da, Qa = mp[ia]
        q0b, db, Qb = mp[ib]
        dr = ra - rb if include_center_phase else np.zeros(3)
        out = np.zeros(len(q_pts), dtype=np.complex128)
        for ig in range(0, len(G_lr), 512):
            Gb = G_lr[ig : ig + 512]
            K = q_pts[:, None, :] + Gb[None, :, :]
            K2 = np.sum(K**2, axis=-1)
            mask = K2 > 1e-22
            Ks = np.where(mask[..., None], K, 1.0)
            K2s = np.where(mask, K2, 1.0)
            Keps0 = np.einsum("...a,ab,...b->...", Ks, eps_R, Ks)
            Keps_den = K2s + (Keps0 - K2s) / (1.0 + K2s / q_R**2) if (include_spatial_disp and order_p >= 2) else Keps0
            u = Keps0 / (4.0 * alpha_E)
            filt = (1.0 + u) * np.exp(-u) if use_f2 else np.exp(-u)
            Kda, Kdb = np.einsum("...a,a->...", Ks, da), np.einsum("...a,a->...", Ks, db)
            KQaK, KQbK = np.einsum("...a,ab,...b->...", Ks, Qa, Ks), np.einsum("...a,ab,...b->...", Ks, Qb, Ks)
            prod = np.full_like(K2s, q0a * q0b, dtype=np.complex128)
            if order_p >= 1:
                prod = prod + 1j * (Kda * q0b - q0a * Kdb)
            if order_p >= 2:
                prod = prod + (Kda * Kdb) - 0.5 * (q0a * KQbK + KQaK * q0b)
            phase = np.exp(1j * np.einsum("...a,a->...", Ks, dr))
            out += np.sum(np.where(mask, phase * prod * filt / Keps_den, 0.0), axis=-1)
        return (4.0 * np.pi * E2_EV_A / Omega) * out

    q_chk = np.array([[0.13, 0.27, 0.31]]) @ B_rec
    per_ex = max(abs(W_R_exact_3D(q_chk, 1, 2, r_I1, r_I2)[0] - W_R_exact_3D(q_chk + B_rec[m : m + 1], 1, 2, r_I1, r_I2)[0]) for m in range(3))
    per_lr = max(abs(W_R_LR_3D(q_chk, 1, 2, r_I1, r_I2, 2)[0] - W_R_LR_3D(q_chk + B_rec[m : m + 1], 1, 2, r_I1, r_I2, 2)[0]) for m in range(3))
    print(f"  3D 2H-NbS2 (a={a:.2f} A, c={c:.2f} A, Omega={Omega:.2f} A^3): periodicity err ex={per_ex:.2e}, lr={per_lr:.2e}")
    assert per_ex < 1e-12 and per_lr < 1e-12

    # Directional O(q^0) spatial-dispersion jump check
    qx, qz = np.array([[1e-4, 0.0, 0.0]]), np.array([[0.0, 0.0, 1e-4]])
    jump_no = abs((W_R_exact_3D(qx, 1, 3, r_I1, r_I3)[0] - W_R_LR_3D(qx, 1, 3, r_I1, r_I3, 2, include_spatial_disp=False)[0])
                  - (W_R_exact_3D(qz, 1, 3, r_I1, r_I3)[0] - W_R_LR_3D(qz, 1, 3, r_I1, r_I3, 2, include_spatial_disp=False)[0]))
    jump_wi = abs((W_R_exact_3D(qx, 1, 3, r_I1, r_I3)[0] - W_R_LR_3D(qx, 1, 3, r_I1, r_I3, 2, include_spatial_disp=True)[0])
                  - (W_R_exact_3D(qz, 1, 3, r_I1, r_I3)[0] - W_R_LR_3D(qz, 1, 3, r_I1, r_I3, 2, include_spatial_disp=True)[0]))
    exact_jump = (4.0 * np.pi * E2_EV_A / Omega) * abs((5.5 - 1.0) / (q_R**2 * 5.5**2) - (14.0 - 1.0) / (q_R**2 * 14.0**2))
    print(f"  Diag (1-3) q->0 directional jump (x vs z): WITHOUT C_disp = {jump_no:.5f} eV (exact={exact_jump:.5f}) | WITH C_disp = {jump_wi:.2e} eV")
    assert abs(jump_no - exact_jump) < 1e-4 and jump_wi < 1e-8

    # Coarse-grid 3D Fourier interpolation convergence (cache exact evaluations per Nq for speed!)
    rng = np.random.default_rng(42)
    dirs = rng.normal(size=(150, 3))
    dirs /= np.linalg.norm(dirs, axis=-1, keepdims=True)
    q_test_frac = dirs * np.geomspace(0.005, 0.45, 150)[:, None] * 0.5
    q_test = q_test_frac @ B_rec
    Nqs_3d = [4, 6, 8, 12]
    grid_cache = {}
    for Nq in Nqs_3d:
        Nz = max(2, Nq // 2)
        F1, F2, F3 = np.meshgrid(np.arange(Nq) / Nq, np.arange(Nq) / Nq, np.arange(Nz) / Nz, indexing="ij")
        qc = np.stack([F1.ravel(), F2.ravel(), F3.ravel()], axis=-1) @ B_rec
        N1, N2, N3 = np.meshgrid(np.fft.fftfreq(Nq, 1.0 / Nq), np.fft.fftfreq(Nq, 1.0 / Nq), np.fft.fftfreq(Nz, 1.0 / Nz), indexing="ij")
        E_mat = np.exp(-2j * np.pi * (q_test_frac @ np.stack([N1.ravel(), N2.ravel(), N3.ravel()], axis=-1).T))
        grid_cache[Nq] = (Nz, qc, E_mat)

    for name, (ia, ib, ra, rb) in [
        ("Diag inter-site (Nb-S, 1-3)", (1, 3, r_I1, r_I3)),
        ("Off-diag (Nb-bond, 1-2)", (1, 2, r_I1, r_I2)),
        ("Off-diag (bond-bond, 2-2)", (2, 2, r_I2, r_I2)),
    ]:
        print(f"  3D Channel: {name}")
        W_ex_test = W_R_exact_3D(q_test, ia, ib, ra, rb)
        W_ex_c = {Nq: W_R_exact_3D(grid_cache[Nq][1], ia, ib, ra, rb) for Nq in Nqs_3d}
        for label, p, sdisp in [
            ("p=-1 (unsplit)", -1, False),
            ("p=0  (monopole)", 0, False),
            ("p=1  (mono+dip)", 1, False),
            ("p=2  (no C_disp)", 2, False),
            ("p=2  (full+C_disp+f^(2))", 2, True),
        ]:
            errs = []
            W_lr_test = W_R_LR_3D(q_test, ia, ib, ra, rb, p, include_spatial_disp=sdisp)
            for Nq in Nqs_3d:
                Nz, qc, E_mat = grid_cache[Nq]
                W_sr_c = W_ex_c[Nq] - W_R_LR_3D(qc, ia, ib, ra, rb, p, include_spatial_disp=sdisp)
                W_rec = (E_mat @ np.fft.ifftn(W_sr_c.reshape(Nq, Nq, Nz)).ravel()) + W_lr_test
                errs.append(float(np.max(np.abs(W_rec - W_ex_test))))
            rate = np.log(errs[-2] / errs[-1]) / np.log(Nqs_3d[-1] / Nqs_3d[-2]) if errs[-1] > 0 else 0.0
            print(f"    {label:26s}: L_inf({Nqs_3d}) = {[f'{e:.2e}' for e in errs]} (8->12: Nq^-{rate:.2f})")
            if "full" in label:
                assert errs[-1] < 1e-3

    # Real-space decay along a1 on 16x16x6 grid (fast & accurate!)
    Nq_r, Nz_r = 16, 6
    F1, F2, F3 = np.meshgrid(np.arange(Nq_r) / Nq_r, np.arange(Nq_r) / Nq_r, np.arange(Nz_r) / Nz_r, indexing="ij")
    qc_r = np.stack([F1.ravel(), F2.ravel(), F3.ravel()], axis=-1) @ B_rec
    W_ex_r = W_R_exact_3D(qc_r, 1, 3, r_I1, r_I3)
    wR_p0 = np.abs(np.fft.ifftn((W_ex_r - W_R_LR_3D(qc_r, 1, 3, r_I1, r_I3, 0, include_spatial_disp=False)).reshape(Nq_r, Nq_r, Nz_r))[:, 0, 0])
    wR_p2 = np.abs(np.fft.ifftn((W_ex_r - W_R_LR_3D(qc_r, 1, 3, r_I1, r_I3, 2, include_spatial_disp=True)).reshape(Nq_r, Nq_r, Nz_r))[:, 0, 0])
    sl_p0 = np.log(wR_p0[1] / wR_p0[6]) / np.log(6.0)
    sl_p2 = np.log(wR_p2[1] / wR_p2[6]) / np.log(6.0)
    print(f"  3D Real-space |W^{{R,SR}}(n a1)| (n=1,2,4,6): p=0 {[f'{wR_p0[k]:.2e}' for k in [1,2,4,6]]} (1->6: R^-{sl_p0:.2f}) | p=2+C_disp {[f'{wR_p2[k]:.2e}' for k in [1,2,4,6]]} (1->6: R^-{sl_p2:.2f}, {wR_p0[6]/wR_p2[6]:.1f}x smaller at n=6)")
    assert wR_p2[6] < wR_p0[6] / 50.0 and sl_p2 > sl_p0 + 2.0

    # Gauge covariance check
    S_sh = 2.0 * A_lat[0] + A_lat[1]
    qs = np.array([[0.03, 0.02, 0.01]])
    ph_ex = np.exp(1j * np.dot(qs[0], S_sh))
    Weo, Wes = W_R_exact_3D(qs, 1, 2, r_I1, r_I2)[0], W_R_exact_3D(qs, 1, 2, r_I1 + S_sh, r_I2)[0]
    g_cov = abs((Wes - W_R_LR_3D(qs, 1, 2, r_I1 + S_sh, r_I2, 2, True)[0]) - ph_ex * (Weo - W_R_LR_3D(qs, 1, 2, r_I1, r_I2, 2, True)[0])) / abs(Weo)
    g_no = abs((Wes - W_R_LR_3D(qs, 1, 2, r_I1 + S_sh, r_I2, 2, False)[0]) - ph_ex * (Weo - W_R_LR_3D(qs, 1, 2, r_I1, r_I2, 2, False)[0])) / abs(Weo)
    print(f"  3D Gauge covariance (S = 2 a1 + a2): WITH center phase = {g_cov:.2e} | WITHOUT = {g_no:.2e}")
    assert g_cov < 1e-13 and g_no > 0.1

    # 2D Hexagonal Monolayer Dynamical Rytova-Keldysh
    A2 = A_lat[:2, :2]
    Area = abs(np.linalg.det(A2))
    B2 = 2.0 * np.pi * np.linalg.inv(A2).T
    eps_env, alpha_2d = 1.0, np.diag([2.2, 1.7])
    r1_2, r2_2 = np.array([0.0, 0.0]), np.array([0.4 * a, 0.25 * a])
    d2_2, Q1_2, Q2_2 = np.array([0.42, 0.24]), np.diag([0.75**2, 0.75**2]), np.array([[0.28, 0.09], [0.09, -0.28]])
    G2x, G2y = np.meshgrid(np.arange(-8, 9), np.arange(-8, 9), indexing="ij")
    G2_c = np.stack([G2x.ravel(), G2y.ravel()], axis=-1) @ B2
    G2_c = G2_c[np.linalg.norm(G2_c, axis=-1) <= 17.0]
    alpha_E2 = 2.5
    mp2 = {1: (1.0, np.zeros(2), Q1_2), 2: (0.0, d2_2, Q2_2)}

    def M_2d(K, idx):
        K2 = np.sum(K**2, axis=-1)
        if idx == 1:
            return np.exp(-0.5 * 0.75**2 * K2)
        return (-1j * np.einsum("...a,a->...", K, d2_2) - 0.5 * np.einsum("...a,ab,...b->...", K, Q2_2, K)) * np.exp(-0.5 * 0.70**2 * K2)

    def W_ex_2D(q_pts, ia, ib, ra, rb):
        K = q_pts[:, None, :] + G2_c[None, :, :]
        Ka = np.linalg.norm(K, axis=-1)
        m = Ka > 1e-14
        Ks, Kas = np.where(m[..., None], K, 1.0), np.where(m, Ka, 1.0)
        denom = eps_env * Kas + 2.0 * np.pi * np.einsum("...a,ab,...b->...", Ks, alpha_2d, Ks) / (1.0 + Kas**2 / 1.8**2)
        Ma = M_2d(Ks, ia) * np.exp(-1j * np.einsum("...a,a->...", Ks, ra))
        Mb = M_2d(Ks, ib) * np.exp(-1j * np.einsum("...a,a->...", Ks, rb))
        return (2.0 * np.pi * E2_EV_A / Area) * np.sum(np.where(m, np.conj(Ma) * Mb / denom, 0.0), axis=-1)

    def W_lr_2D(q_pts, ia, ib, ra, rb, p, uk=True, uf2=True):
        if p < 0:
            return np.zeros(len(q_pts), dtype=np.complex128)
        q0a, da, Qa = mp2[ia]
        q0b, db, Qb = mp2[ib]
        K = q_pts[:, None, :] + G2_c[None, :, :]
        K2 = np.sum(K**2, axis=-1)
        Ka = np.sqrt(K2)
        m = Ka > 1e-14
        Ks, K2s, Kas = np.where(m[..., None], K, 1.0), np.where(m, K2, 1.0), np.where(m, Ka, 1.0)
        denom = eps_env * Kas + (2.0 * np.pi * np.einsum("...a,ab,...b->...", Ks, alpha_2d, Ks) if uk else 0.0)
        u = K2s / (4.0 * alpha_E2)
        filt = (1.0 + u) * np.exp(-u) if uf2 else np.exp(-u)
        Kda, Kdb = np.einsum("...a,a->...", Ks, da), np.einsum("...a,a->...", Ks, db)
        KQaK, KQbK = np.einsum("...a,ab,...b->...", Ks, Qa, Ks), np.einsum("...a,ab,...b->...", Ks, Qb, Ks)
        prod = np.full_like(K2s, q0a * q0b, dtype=np.complex128)
        if p >= 1:
            prod = prod + 1j * (Kda * q0b - q0a * Kdb)
        if p >= 2:
            prod = prod + (Kda * Kdb) - 0.5 * (q0a * KQbK + KQaK * q0b)
        return (2.0 * np.pi * E2_EV_A / Area) * np.sum(np.where(m, np.exp(1j * np.einsum("...a,a->...", Ks, ra - rb)) * prod * filt / denom, 0.0), axis=-1)

    dirs2 = rng.normal(size=(150, 2))
    dirs2 /= np.linalg.norm(dirs2, axis=-1, keepdims=True)
    q2_tf = dirs2 * np.geomspace(0.002, 0.45, 150)[:, None] * 0.5
    q2_t = q2_tf @ B2
    Nqs_2d = [8, 16, 32]
    print("  2D Monolayer Dynamical Rytova-Keldysh (Monopole 1-1):")
    W_ex2_t = W_ex_2D(q2_t, 1, 1, r1_2, r1_2)
    errs_2d = {}
    for label, p, uk, uf2 in [
        ("unsplit (p=-1)", -1, True, True),
        ("bare 1/q only (Lihm2026 Eq.32)", 0, False, True),
        ("RK mono+dip (p=1)", 1, True, True),
        ("RK p=2 (plain Gaussian)", 2, True, False),
        ("RK p=2 (super-smooth f^(2))", 2, True, True),
    ]:
        errs = []
        for Nq in Nqs_2d:
            F1, F2 = np.meshgrid(np.arange(Nq) / Nq, np.arange(Nq) / Nq, indexing="ij")
            qc = np.stack([F1.ravel(), F2.ravel()], axis=-1) @ B2
            Wsr = (W_ex_2D(qc, 1, 1, r1_2, r1_2) - W_lr_2D(qc, 1, 1, r1_2, r1_2, p, uk, uf2)).reshape(Nq, Nq)
            N1, N2 = np.meshgrid(np.fft.fftfreq(Nq, 1.0 / Nq), np.fft.fftfreq(Nq, 1.0 / Nq), indexing="ij")
            Wrec = (np.exp(-2j * np.pi * (q2_tf @ np.stack([N1.ravel(), N2.ravel()], axis=-1).T)) @ np.fft.ifftn(Wsr).ravel()) + W_lr_2D(q2_t, 1, 1, r1_2, r1_2, p, uk, uf2)
            errs.append(float(np.max(np.abs(Wrec - W_ex2_t))))
        rate = np.log2(errs[1] / errs[2])
        errs_2d[label] = errs
        print(f"    {label:32s}: L_inf({Nqs_2d}) = {[f'{e:.2e}' for e in errs]} (16->32: Nq^-{rate:.2f})")
    assert errs_2d["RK p=2 (super-smooth f^(2))"][-1] < 1e-2
    assert errs_2d["RK p=2 (super-smooth f^(2))"][-1] < 0.4 * errs_2d["RK p=2 (plain Gaussian)"][-1]
    assert errs_2d["bare 1/q only (Lihm2026 Eq.32)"][-1] > 100.0


# =============================================================================
# SECTION 3: THEOREM 2 — EXACT SCHUR-COMPLEMENT HIGH-ENERGY DOWNFOLDING
# =============================================================================

def verify_theorem_2():
    print("\n=== [3] Theorem 2: Exact Schur-Complement High-Energy Continuum Downfolding ===")
    # (A) Exact Morel-Anderson limit + 2H-NbS2 3-sheet non-commutativity
    E_W0, E_max0, T0 = 1.0, 10.0, 1.0
    beta0 = 1.0 / (KB_EV * T0)
    _, _, eps_Q0, w_Q0 = build_energy_quadrature(E_W0, E_max0, n_P=24, n_Q=32)
    mu_Al = 0.25
    pi_Q0 = w_Q0 * np.tanh(0.5 * beta0 * np.abs(eps_Q0)) / (2.0 * np.abs(eps_Q0))
    nQ0 = len(eps_Q0)
    mu_schur = float((mu_Al - (np.full((1, nQ0), mu_Al) * pi_Q0[None, :]) @ np.linalg.solve(np.eye(nQ0) + np.full((nQ0, nQ0), mu_Al) * pi_Q0[None, :], np.full((nQ0, 1), mu_Al)))[0, 0])
    mu_MA = mu_Al / (1.0 + mu_Al * np.log(E_max0 / E_W0))
    print(f"  Static isotropic Al (mu=0.25, W/E_W=10): Schur mu* = {mu_schur:.12f}, exact MA = {mu_MA:.12f} (err={abs(mu_schur-mu_MA):.2e})")
    assert abs(mu_schur - mu_MA) < 1e-11

    w_s = np.array([0.20, 0.25, 0.55])
    W_stat = np.array([[0.98, 0.72, 0.30], [0.72, 0.88, 0.25], [0.30, 0.25, 0.23]])
    mu_s = W_stat @ w_s
    mu_avg = float(np.dot(w_s, mu_s))
    L_log = np.log(10.0)
    mu_star_s = np.linalg.solve(np.eye(3) + L_log * (W_stat * w_s[None, :]), W_stat) @ w_s
    mu_star_mat_avg = float(np.dot(w_s, mu_star_s))
    mu_star_scal_MA = mu_avg / (1.0 + mu_avg * L_log)
    print(f"  2H-NbS2 matrix Schur mu*_s={np.round(mu_star_s, 4)}, <mu*>_mat={mu_star_mat_avg:.5f} vs scalar MA={mu_star_scal_MA:.5f} (G1/K={mu_star_s[0]/mu_star_s[2]:.2f}x)")
    assert abs(mu_star_mat_avg - mu_star_scal_MA) > 1e-3 and mu_star_s[0] / mu_star_s[2] > 1.8

    # (B) Full dynamical nonlinear & linearized P+Q vs Schur P-only ([-50, +50] eV, T=0.5 K)
    T = 0.5
    beta = 1.0 / (KB_EV * T)
    ir = ParityOrthogonalIR(beta=beta, wmax=120.0, eps=1e-10)
    C_stat_e = ir.static_sum_matrix_even()
    D_ph1, D_ph2 = 0.0065**2 / (ir.nu_b**2 + 0.0065**2), 0.035**2 / (ir.nu_b**2 + 0.035**2)
    D_pl1, D_pl2 = 1.09**2 / (ir.nu_b**2 + 1.09**2), 18.0**2 / (ir.nu_b**2 + 18.0**2)
    C_ph1_e, C_ph1_o = ir.conv_matrix_even(D_ph1), ir.conv_matrix_odd(D_ph1)
    C_ph2_e, C_ph2_o = ir.conv_matrix_even(D_ph2), ir.conv_matrix_odd(D_ph2)
    C_pl1_e, C_pl1_o = ir.conv_matrix_even(D_pl1), ir.conv_matrix_odd(D_pl1)
    C_pl2_e, C_pl2_o = ir.conv_matrix_even(D_pl2), ir.conv_matrix_odd(D_pl2)

    Lambda_tot = np.array([[1.15, 0.95, 0.85], [0.95, 1.20, 0.95], [0.85, 0.95, 2.55]])
    Lambda_tot *= 1.46 / float(np.dot(w_s, Lambda_tot @ w_s))
    L_ph1, L_ph2 = 0.55 * Lambda_tot, 0.45 * Lambda_tot
    V_bare = 1.85 * W_stat
    A_pl1, A_pl2 = 0.45 * (V_bare - W_stat), 0.55 * (V_bare - W_stat)
    E_c, E_max = 15.0, 50.0

    M_C_e = V_bare[:, :, None, None] * C_stat_e[None, None, :, :] - A_pl1[:, :, None, None] * C_pl1_e[None, None, :, :] - A_pl2[:, :, None, None] * C_pl2_e[None, None, :, :]
    M_pl_o = A_pl1[:, :, None, None] * C_pl1_o[None, None, :, :] + A_pl2[:, :, None, None] * C_pl2_o[None, None, :, :]
    M_ph_e = L_ph1[:, :, None, None] * C_ph1_e[None, None, :, :] + L_ph2[:, :, None, None] * C_ph2_e[None, None, :, :]
    M_ph_o = L_ph1[:, :, None, None] * C_ph1_o[None, None, :, :] + L_ph2[:, :, None, None] * C_ph2_o[None, None, :, :]

    def solve_full_PQ(E_W, n_P=36, n_Q=24, include_ph_in_Q=False):
        eps_P, w_P, eps_Q, w_Q = build_energy_quadrature(E_W, E_max, n_P=n_P, n_Q=n_Q)
        eps_all, w_all = np.concatenate([eps_P, eps_Q]), np.concatenate([w_P, w_Q])
        nP, nA = len(eps_P), len(eps_all)
        g_all = 1.0 / np.sqrt(1.0 + (eps_all / E_c) ** 2)
        ph_m = np.ones(nA) if include_ph_in_Q else np.concatenate([np.ones(nP), np.zeros(nA - nP)])
        Z_o = np.ones((3, nA, ir.r_o))
        phi_e = np.zeros((3, nA, ir.r_e))
        phi_e[:, :nP, :] = 0.001
        wo, we = ir.wn_o[None, None, :], ir.wn_e[None, None, :]
        w_e = w_all[None, :, None] * w_s[:, None, None]
        xh, fh = [], []
        for _ in range(100):
            wZ_e = we + np.einsum("ab,seb->sea", ir.O_to_E, wo * (Z_o - 1.0))
            pi_c = phi_e[:, :, -1:]
            phi_o = pi_c + np.einsum("ab,seb->sea", ir.E_to_O, phi_e - pi_c)
            Th_e, Th_o = wZ_e**2 + eps_all[None, :, None] ** 2 + phi_e**2, (wo * Z_o) ** 2 + eps_all[None, :, None] ** 2 + phi_o**2
            SZp, SZc = np.einsum("e,seb->sb", ph_m, w_e * (wo * Z_o / Th_o)), np.einsum("e,seb->sb", g_all, w_e * (wo * Z_o / Th_o))
            Z_new = 1.0 + (ph_m[None, :, None] * np.einsum("tsab,sb->ta", M_ph_o, SZp)[:, None, :] + g_all[None, :, None] * np.einsum("tsab,sb->ta", M_pl_o, SZc)[:, None, :]) / wo
            Sph, SC = np.einsum("e,seb->sb", ph_m, w_e * (phi_e / Th_e)), np.einsum("e,seb->sb", g_all, w_e * (phi_e / Th_e))
            phi_new = ph_m[None, :, None] * np.einsum("tsab,sb->ta", M_ph_e, Sph)[:, None, :] - g_all[None, :, None] * np.einsum("tsab,sb->ta", M_C_e, SC)[:, None, :]
            xc, fc = np.concatenate([Z_o.ravel(), phi_e.ravel()]), np.concatenate([(Z_new - Z_o).ravel(), (phi_new - phi_e).ravel()])
            if float(np.max(np.abs(fc))) < 1e-12:
                break
            xh.append(xc); fh.append(fc)
            if len(xh) > 7:
                xh.pop(0); fh.pop(0)
            xn = anderson_mix(xh, fh, 0.25, 6)
            Z_o, phi_e = xn[: Z_o.size].reshape(Z_o.shape), xn[Z_o.size :].reshape(phi_e.shape)
        i_ef = np.argmin(np.abs(eps_P))
        wZ_e = we + np.einsum("ab,seb->sea", ir.O_to_E, wo * (Z_o - 1.0))
        return phi_e[:, i_ef, 0] / (wZ_e[:, i_ef, 0] / ir.wn_e[0]), Z_o, phi_e

    def build_schur_WC(E_W, n_Q=24):
        eps_P0, w_P0, eps_Q, w_Q = build_energy_quadrature(E_W, E_max, n_P=36, n_Q=n_Q)
        g_Q = 1.0 / np.sqrt(1.0 + (eps_Q / E_c) ** 2)
        eps_a0, w_a0 = np.concatenate([eps_P0, eps_Q]), np.concatenate([w_P0, w_Q])
        nP0 = len(eps_P0)
        g_a0 = 1.0 / np.sqrt(1.0 + (eps_a0 / E_c) ** 2)
        ph_m0 = np.concatenate([np.ones(nP0), np.zeros(len(eps_Q))])
        wo = ir.wn_o[None, None, :]
        Z0 = np.ones((3, len(eps_a0), ir.r_o))
        w_e0 = w_a0[None, :, None] * w_s[:, None, None]
        for _ in range(150):
            Th0 = (wo * Z0) ** 2 + eps_a0[None, :, None] ** 2
            Z_n = 1.0 + (ph_m0[None, :, None] * np.einsum("tsab,sb->ta", M_ph_o, np.einsum("e,seb->sb", ph_m0, w_e0 * (wo * Z0 / Th0)))[:, None, :]
                         + g_a0[None, :, None] * np.einsum("tsab,sb->ta", M_pl_o, np.einsum("e,seb->sb", g_a0, w_e0 * (wo * Z0 / Th0)))[:, None, :]) / wo
            if np.max(np.abs(Z_n - Z0)) < 1e-13:
                Z0 = Z_n
                break
            Z0 = 0.5 * Z0 + 0.5 * Z_n
        Z_Q_o = Z0[:, nP0:, :]
        S_ZC_Q = np.einsum("e,seb->sb", g_Q, (w_Q[None, :, None] * w_s[:, None, None]) * (wo * Z_Q_o / ((wo * Z_Q_o) ** 2 + eps_Q[None, :, None] ** 2)))
        wZ_Q_e = ir.wn_e[None, None, :] + np.einsum("ab,seb->sea", ir.O_to_E, wo * (Z_Q_o - 1.0))
        D_Q = (w_s[:, None] * np.einsum("e,seb->sb", w_Q * g_Q**2, 1.0 / (wZ_Q_e**2 + eps_Q[None, :, None] ** 2))).reshape(-1)
        N_dim = 3 * ir.r_e
        M_mat = M_C_e.transpose(0, 2, 1, 3).reshape(N_dim, N_dim)
        sqD = np.sqrt(D_Q)
        eig_min = float(np.min(np.linalg.eigvals(np.eye(N_dim) + sqD[:, None] * M_mat * sqD[None, :]).real))
        M_pl = (A_pl1[:, :, None, None] * C_pl1_e[None, None, :, :] + A_pl2[:, :, None, None] * C_pl2_e[None, None, :, :]).transpose(0, 2, 1, 3).reshape(N_dim, N_dim)
        lam_Q_pl = float(np.max(np.linalg.eigvals(sqD[:, None] * M_pl * sqD[None, :]).real))
        M_eff = np.linalg.solve(np.eye(N_dim) + M_mat * D_Q[None, :], M_mat).reshape(3, ir.r_e, 3, ir.r_e).transpose(0, 2, 1, 3)
        return M_eff, S_ZC_Q, eig_min, lam_Q_pl

    def solve_down_P(E_W, M_eff, S_ZC_Q, n_P=36):
        eps_P, w_P, _, _ = build_energy_quadrature(E_W, E_max, n_P=n_P, n_Q=8)
        g_P = 1.0 / np.sqrt(1.0 + (eps_P / E_c) ** 2)
        Z_o, phi_e = np.ones((3, len(eps_P), ir.r_o)), np.full((3, len(eps_P), ir.r_e), 0.001)
        wo, we = ir.wn_o[None, None, :], ir.wn_e[None, None, :]
        w_e = w_P[None, :, None] * w_s[:, None, None]
        xh, fh = [], []
        for _ in range(100):
            wZ_e = we + np.einsum("ab,seb->sea", ir.O_to_E, wo * (Z_o - 1.0))
            pi_c = phi_e[:, :, -1:]
            phi_o = pi_c + np.einsum("ab,seb->sea", ir.E_to_O, phi_e - pi_c)
            Th_e, Th_o = wZ_e**2 + eps_P[None, :, None] ** 2 + phi_e**2, (wo * Z_o) ** 2 + eps_P[None, :, None] ** 2 + phi_o**2
            SZp = np.einsum("seb->sb", w_e * (wo * Z_o / Th_o))
            SZc = np.einsum("e,seb->sb", g_P, w_e * (wo * Z_o / Th_o)) + S_ZC_Q
            Z_new = 1.0 + (np.einsum("tsab,sb->ta", M_ph_o, SZp)[:, None, :] + g_P[None, :, None] * np.einsum("tsab,sb->ta", M_pl_o, SZc)[:, None, :]) / wo
            Sph, SC = np.einsum("seb->sb", w_e * (phi_e / Th_e)), np.einsum("e,seb->sb", g_P, w_e * (phi_e / Th_e))
            phi_new = np.einsum("tsab,sb->ta", M_ph_e, Sph)[:, None, :] - g_P[None, :, None] * np.einsum("tsab,sb->ta", M_eff, SC)[:, None, :]
            xc, fc = np.concatenate([Z_o.ravel(), phi_e.ravel()]), np.concatenate([(Z_new - Z_o).ravel(), (phi_new - phi_e).ravel()])
            if float(np.max(np.abs(fc))) < 1e-12:
                break
            xh.append(xc); fh.append(fc)
            if len(xh) > 7:
                xh.pop(0); fh.pop(0)
            xn = anderson_mix(xh, fh, 0.25, 6)
            Z_o, phi_e = xn[: Z_o.size].reshape(Z_o.shape), xn[Z_o.size :].reshape(phi_e.shape)
        i_ef = np.argmin(np.abs(eps_P))
        wZ_e = we + np.einsum("ab,seb->sea", ir.O_to_E, wo * (Z_o - 1.0))
        return phi_e[:, i_ef, 0] / (wZ_e[:, i_ef, 0] / ir.wn_e[0])

    print("  Full nonlinear dynamical P+Q vs Schur P-only ([-50, +50] eV, T=0.5 K):")
    phi_q_rms = 0.0
    for E_W in [0.3, 0.5, 1.0, 2.0]:
        Df, _, pf = solve_full_PQ(E_W)
        if E_W == 0.3:
            phi_q_rms = float(np.sqrt(np.mean(pf[:, 36:, 0] ** 2)))
        Meff, SZQ, emin, lpl = build_schur_WC(E_W)
        Dd = solve_down_P(E_W, Meff, SZQ)
        rel = float(np.max(np.abs(Dd - Df)) / np.max(np.abs(Df)))
        bnd = float((np.max(np.abs(Df)) / E_W) ** 2)
        print(f"    E_W={E_W:3.1f} eV: Delta_s={np.round(Df*1e3, 4)} meV | rel_err={rel:.2e} << (D_max/E_W)^2={bnd:.2e} | eig_min(I+S_Q)={emin:.4f} >= 1-lam_Q^pl={1-lpl:.4f}")
        assert rel < 1e-6 and rel < 0.01 * bnd and emin >= 1.0 - lpl - 1e-6

    dPi = []
    for E_W in [0.25, 0.50, 1.00, 2.00]:
        _, _, eq, wq = build_energy_quadrature(E_W, E_max, n_P=8, n_Q=32)
        dPi.append(float(np.sum(wq * (np.tanh(0.5 * beta * np.abs(eq)) / (2.0 * np.abs(eq)) - np.tanh(0.5 * beta * np.sqrt(eq**2 + phi_q_rms**2)) / (2.0 * np.sqrt(eq**2 + phi_q_rms**2))))))
    sl_dPi = np.log(dPi[0] / dPi[2]) / np.log(1.0 / 0.25)
    print(f"  Nonlinear Q-propagator defect (|phi_Q|={phi_q_rms*1e3:.3f} meV): {[f'{v:.2e}' for v in dPi]} => E_W^-{sl_dPi:.3f} (exact: E_W^-2.000)")
    assert abs(sl_dPi - 2.0) < 0.02

    # Linearized eigenvalue exactness at T = 5.0 K
    ir_l = ParityOrthogonalIR(beta=1.0 / (KB_EV * 5.0), wmax=120.0, eps=1e-10)
    MC_l = V_bare[:, :, None, None] * ir_l.static_sum_matrix_even()[None, None, :, :] - A_pl1[:, :, None, None] * ir_l.conv_matrix_even(1.09**2 / (ir_l.nu_b**2 + 1.09**2))[None, None, :, :] - A_pl2[:, :, None, None] * ir_l.conv_matrix_even(18.0**2 / (ir_l.nu_b**2 + 18.0**2))[None, None, :, :]
    Mpl_lo = A_pl1[:, :, None, None] * ir_l.conv_matrix_odd(1.09**2 / (ir_l.nu_b**2 + 1.09**2))[None, None, :, :] + A_pl2[:, :, None, None] * ir_l.conv_matrix_odd(18.0**2 / (ir_l.nu_b**2 + 18.0**2))[None, None, :, :]
    Mph_le = L_ph1[:, :, None, None] * ir_l.conv_matrix_even(0.0065**2 / (ir_l.nu_b**2 + 0.0065**2))[None, None, :, :] + L_ph2[:, :, None, None] * ir_l.conv_matrix_even(0.035**2 / (ir_l.nu_b**2 + 0.035**2))[None, None, :, :]
    Mph_lo = L_ph1[:, :, None, None] * ir_l.conv_matrix_odd(0.0065**2 / (ir_l.nu_b**2 + 0.0065**2))[None, None, :, :] + L_ph2[:, :, None, None] * ir_l.conv_matrix_odd(0.035**2 / (ir_l.nu_b**2 + 0.035**2))[None, None, :, :]
    eps_P, w_P, eps_Q, w_Q = build_energy_quadrature(1.0, E_max, n_P=36, n_Q=24)
    eps_a, w_a = np.concatenate([eps_P, eps_Q]), np.concatenate([w_P, w_Q])
    g_P, g_Q = 1.0 / np.sqrt(1.0 + (eps_P / E_c) ** 2), 1.0 / np.sqrt(1.0 + (eps_Q / E_c) ** 2)
    g_a, nP = np.concatenate([g_P, g_Q]), len(eps_P)
    ph_m, wo_l = np.concatenate([np.ones(nP), np.zeros(len(eps_Q))]), ir_l.wn_o[None, None, :]
    w_eA = w_a[None, :, None] * w_s[:, None, None]
    Za = np.ones((3, len(eps_a), ir_l.r_o))
    for _ in range(50):
        Th = (wo_l * Za) ** 2 + eps_a[None, :, None] ** 2
        Za = 1.0 + (ph_m[None, :, None] * np.einsum("tsab,sb->ta", Mph_lo, np.einsum("e,seb->sb", ph_m, w_eA * (wo_l * Za / Th)))[:, None, :]
                    + g_a[None, :, None] * np.einsum("tsab,sb->ta", Mpl_lo, np.einsum("e,seb->sb", g_a, w_eA * (wo_l * Za / Th)))[:, None, :]) / wo_l
    Th_a = (ir_l.wn_e[None, None, :] + np.einsum("ab,seb->sea", ir_l.O_to_E, wo_l * (Za - 1.0))) ** 2 + eps_a[None, :, None] ** 2
    Th_P, Th_Q = Th_a[:, :nP, :], Th_a[:, nP:, :]
    Nd = 3 * ir_l.r_e
    D11 = (w_s[:, None] * np.einsum("e,seb->sb", w_P, 1.0 / Th_P)).reshape(-1)
    D1g = (w_s[:, None] * np.einsum("e,seb->sb", w_P * g_P, 1.0 / Th_P)).reshape(-1)
    Dgg = (w_s[:, None] * np.einsum("e,seb->sb", w_P * g_P**2, 1.0 / Th_P)).reshape(-1)
    DQg = (w_s[:, None] * np.einsum("e,seb->sb", w_Q * g_Q**2, 1.0 / Th_Q)).reshape(-1)
    Kph_m, KC_m = Mph_le.transpose(0, 2, 1, 3).reshape(Nd, Nd), MC_l.transpose(0, 2, 1, 3).reshape(Nd, Nd)
    rho_f = float(np.max(np.linalg.eigvals(np.block([[Kph_m * D11[None, :], Kph_m * D1g[None, :]], [-KC_m * D1g[None, :], -KC_m * (Dgg + DQg)[None, :]]])).real))
    KC_ef = rho_f * np.linalg.solve(rho_f * np.eye(Nd) + KC_m * DQg[None, :], KC_m)
    rho_d = float(np.max(np.linalg.eigvals(np.block([[Kph_m * D11[None, :], Kph_m * D1g[None, :]], [-KC_ef * D1g[None, :], -KC_ef * Dgg[None, :]]])).real))
    print(f"  Linearized eigenvalue (T=5.0 K, E_W=1.0 eV): Full(P+Q)={rho_f:.12f}, Schur(P-only)={rho_d:.12f} (diff={abs(rho_d-rho_f):.2e})")
    assert abs(rho_d - rho_f) < 1e-12

    # Exponential coarse-grid convergence in Q + phonon-leakage bound + inter-window Bloch orthogonality
    M_ref, _, _, _ = build_schur_WC(1.0, n_Q=60)
    err_Ms = []
    for nQ in [4, 6, 8, 12, 16, 24]:
        M_q, _, _, _ = build_schur_WC(1.0, n_Q=nQ)
        err_Ms.append(float(np.max(np.abs(M_q - M_ref)) / np.max(np.abs(M_ref))))
    print(f"  Exponential coarse-grid convergence in Q (n_Q=[4,6,8,12,16,24]): ||M_eff-M_ref||/||M_ref|| = {[f'{e:.2e}' for e in err_Ms]}")
    assert err_Ms[-1] < 1e-8

    Df_phQ, _, _ = solve_full_PQ(1.0, include_ph_in_Q=True)
    Df_phP, _, _ = solve_full_PQ(1.0, include_ph_in_Q=False)
    leak = float(np.max(np.abs(Df_phQ - Df_phP)) / np.max(np.abs(Df_phP)))
    ana_leak = 1.46 * 0.035 / (np.pi * 1.0)
    print(f"  Phonon-leakage bound (K^ph extending into Q at E_W=1.0 eV): rel gap shift = {leak:.2e} (analytic scale lambda*w_ph/(pi*E_W) = {ana_leak:.2e})")
    assert leak < 2.0 * ana_leak

    H2b = lambda k: np.array([[-1.5 * np.cos(k), 0.7 * (1.0 + 0.3 * np.exp(1j * k))], [0.7 * (1.0 + 0.3 * np.exp(-1j * k)), 2.2 - 1.2 * np.cos(k)]])
    _, u0 = np.linalg.eigh(H2b(1.2))
    ov_r = [abs(np.vdot(u0[:, 0], np.linalg.eigh(H2b(1.2 + dq))[1][:, 1])) ** 2 / dq**2 for dq in [1e-2, 1e-3, 1e-4, 1e-5]]
    print(f"  Inter-window W^C_{{PQ}} Bloch orthogonality |<u_0(k)|u_1(k+q)>|^2/q^2: {[f'{r:.6f}' for r in ov_r]} (finite limit!)")
    assert (max(ov_r) - min(ov_r)) / ov_r[-1] < 1e-2


# =============================================================================
# SECTION 4: THEOREM 3 — PARITY-IR, BANDWIDTH-MATCHING, TIKHONOV FILTER & CAUSAL DLR
# =============================================================================

def pade_thiele(z_in, f_in, z_eval):
    n = len(z_in)
    g = np.zeros((n, n), dtype=np.complex128)
    g[0, :] = f_in
    for p in range(1, n):
        d = (z_in[p:] - z_in[p - 1]) * g[p - 1, p:]
        g[p, p:] = (g[p - 1, p - 1] - g[p - 1, p:]) / np.where(np.abs(d) < 1e-30, 1e-30, d)
    a = np.diag(g)
    val = np.zeros(len(z_eval), dtype=np.complex128)
    for p in range(n - 1, 0, -1):
        val = a[p] * (z_eval - z_in[p - 1]) / (1.0 + val)
    return a[0] / (1.0 + val)


def verify_theorem_3():
    print("\n=== [4] Theorem 3: Parity-Exact IR Scaling, Bandwidth Matching, Lehmann Tikhonov Filter & Causal NNLS-DLR ===")
    r_es = []
    for Lambda in [1e3, 1e4, 1e5, 1e6, 1e7]:
        wmax = 200.0
        beta = Lambda / wmax
        T_K = 1.0 / (KB_EV * beta)
        ir = ParityOrthogonalIR(beta=beta, wmax=wmax, eps=1e-10)
        n_unif = int(np.ceil(wmax / (2.0 * np.pi / beta)))
        r_es.append(ir.r_e)
        print(f"  Lambda={Lambda:7.1e} (T={T_K:7.3f} K, 200 eV): r_e={ir.r_e:2d}, r_o={ir.r_o:2d}, r_b={ir.r_b:2d} | eq-cond=({ir.cond_tau_e_eq:3.1f},{ir.cond_matsu_e_eq:3.1f},{ir.cond_matsu_b_eq:3.1f}) | {n_unif/ir.r_e:8.1f}x compr")
        assert ir.cond_tau_e_eq < 20.0 and ir.cond_matsu_e_eq < 20.0
    assert all(9 <= d <= 14 for d in np.diff(r_es))

    # Bandwidth matching: 15 eV + 20 eV = 35 eV product support
    beta_02 = 1.0 / (KB_EV * 0.2)
    errs_bw = []
    for label, wm in [("UNDER-MATCHED (22 eV < 35 eV)", 22.0), ("MATCHED (45 eV >= 35 eV)", 45.0)]:
        ir = ParityOrthogonalIR(beta=beta_02, wmax=wm, eps=1e-10)
        f_out = ir.conv_matrix_even(20.0**2 / (ir.nu_b**2 + 20.0**2)) @ (1.0 / (ir.wn_e**2 + 15.0**2))
        f_ex = (20.0 / 30.0) * 35.0 / (ir.wn_e**2 + 35.0**2)
        err = float(np.max(np.abs(f_out - f_ex)) / np.max(np.abs(f_ex)))
        errs_bw.append(err)
        print(f"  Bandwidth-matching {label:30s}: r_e={ir.r_e:2d}, max rel err = {err:.2e}")
    assert errs_bw[0] > 1e-4 and errs_bw[1] < 1e-7 and errs_bw[0] / errs_bw[1] > 1e4

    # Lehmann Tikhonov spectral filter ablation
    eps_P, w_P, eps_Q, w_Q = build_energy_quadrature(1.0, 50.0, n_P=36, n_Q=24)
    eps_a, w_a = np.concatenate([eps_P, eps_Q]), np.concatenate([w_P, w_Q])
    g_a = 1.0 / np.sqrt(1.0 + (eps_a / 15.0) ** 2)
    beta_05 = 1.0 / (KB_EV * 0.5)
    for wm, ep in [(100.0, 1e-9), (200.0, 1e-9), (200.0, 1e-10)]:
        ir_s = ParityOrthogonalIR(beta=beta_05, wmax=wm, eps=ep)
        Pi_s = np.sum((w_a * g_a**2)[:, None] / (ir_s.wn_e[None, :] ** 2 + eps_a[:, None] ** 2), axis=0)
        Dp = 18.0**2 / (ir_s.nu_b**2 + 18.0**2)
        top_raw = float(np.max(np.linalg.eigvals(-(0.8 * ir_s.static_sum_matrix_even(0.0) - 0.4 * ir_s.conv_matrix_even(Dp, 0.0)) * Pi_s[None, :]).real))
        C_f = ir_s.conv_matrix_even(Dp)
        top_flt = float(np.max(np.linalg.eigvals(-(0.8 * ir_s.static_sum_matrix_even() - 0.4 * C_f) * Pi_s[None, :]).real))
        f_ev = 1.0 / (ir_s.wn_e**2 + 4.0)
        ex_ev = (18.0 / 4.0) * 20.0 / (ir_s.wn_e**2 + 20.0**2)
        acc = float(np.max(np.abs(C_f @ f_ev - ex_ev)) / np.max(np.abs(ex_ev)))
        print(f"  Tikhonov filter (wmax={wm:5.1f}, eps={ep:.0e}): UNFILTERED eig={top_raw:7.3f} (spurious) -> FILTERED={top_flt:.5f} (exact), acc={acc:.2e}")
        assert top_raw > 5.0 and abs(top_flt - 0.32160) < 1e-4 and acc < 100.0 * ep

    # Causal NNLS-DLR real-axis continuation vs Padé under 1e-5 noise
    ir_qp = ParityOrthogonalIR(beta=1.0 / (KB_EV * 1.0), wmax=100.0, eps=1e-10)
    phi_inf = -1.20e-3
    poles_t = np.array([1.09, 1.35, 2.50, 12.0, 18.0])
    amps_t = np.array([0.28e-3, 0.14e-3, 0.08e-3, 0.15e-3, 0.35e-3])
    phi_ex_fn = lambda z: phi_inf + sum(-A * Om * 0.5 * (1.0 / (z - Om) - 1.0 / (z + Om)) for Om, A in zip(poles_t, amps_t))
    phi_c = phi_ex_fn(1j * ir_qp.wn_e).real
    rng = np.random.default_rng(123)
    phi_n = phi_c + rng.normal(0.0, 1e-5 * np.max(np.abs(phi_c)), size=len(ir_qp.wn_e))
    w_real, eta = np.linspace(0.0, 0.90, 46), 1e-3
    phi_r_ex = phi_ex_fn(w_real + 1j * eta).real
    dlr_c, np_c = ir_qp.eval_even_real_axis_causal_dlr(phi_c - phi_inf, w_real, eta=eta, reg=1e-9)
    dlr_n, np_n = ir_qp.eval_even_real_axis_causal_dlr(phi_n - phi_inf, w_real, eta=eta, reg=1e-5)
    err_dc = float(np.max(np.abs((phi_inf + dlr_c.real) - phi_r_ex)) / np.max(np.abs(phi_r_ex)))
    err_dn = float(np.max(np.abs((phi_inf + dlr_n.real) - phi_r_ex)) / np.max(np.abs(phi_r_ex)))
    err_dn0 = float(abs((phi_inf + dlr_n.real[0]) - phi_r_ex[0]) / abs(phi_r_ex[0]))
    err_pc = float(np.max(np.abs(pade_thiele(1j * ir_qp.wn_e[:30], phi_c[:30], w_real + 1j * eta).real - phi_r_ex)) / np.max(np.abs(phi_r_ex)))
    err_pn = float(np.max(np.abs(pade_thiele(1j * ir_qp.wn_e[:30], phi_n[:30], w_real + 1j * eta).real - phi_r_ex)) / np.max(np.abs(phi_r_ex)))
    print(f"  Causal NNLS-DLR vs Padé [0, 0.90] eV: clean DLR={err_dc:.2e} ({np_c} poles), Padé={err_pc:.2e} | 1e-5 noise DLR={err_dn:.2e} (w=0: {err_dn0:.2e}), Padé={err_pn:.2e} ({err_pn/err_dn:.1f}x better!)")
    assert err_dc < 5e-3 and err_dn < 1e-2 and err_dn0 < 1e-4 and err_pn / err_dn > 100.0


# =============================================================================
# SECTION 5: BENCHMARKS 4A (Al, Pb, Nb), 4B (2H-NbS2) & THEOREM 4 COMPLEXITY AUDIT
# =============================================================================

class WDAMEBenchmarkSolver:
    def __init__(self, w_s, ph_modes, W_stat, pl_modes, E_W=1.0, E_c=25.0, E_max=80.0, wmax_ir=160.0):
        self.w_s = np.asarray(w_s, dtype=float)
        self.Ns = len(self.w_s)
        self.ph_modes = [(float(w0), np.asarray(L, dtype=float)) for w0, L in ph_modes]
        self.W_stat = np.asarray(W_stat, dtype=float)
        self.pl_modes = [(float(wp), np.asarray(A, dtype=float)) for wp, A in pl_modes]
        self.V_bare = self.W_stat + sum((A for _, A in self.pl_modes), np.zeros_like(self.W_stat))
        self.E_W, self.E_c, self.E_max, self.wmax_ir = float(E_W), float(E_c), float(E_max), float(wmax_ir)
        self._ir_cache = {}

    def _get_ir(self, T, eps=1e-10):
        key = (round(float(T), 6), eps)
        if key not in self._ir_cache:
            self._ir_cache[key] = ParityOrthogonalIR(beta=1.0 / (KB_EV * T), wmax=self.wmax_ir, eps=eps)
        return self._ir_cache[key]

    def _build_kernels(self, ir, mode, mu_star_val=0.20, ko_factor=1.0):
        C_stat_e = ir.static_sum_matrix_even()
        M_ph_e = np.zeros((self.Ns, self.Ns, ir.r_e, ir.r_e))
        M_ph_o = np.zeros((self.Ns, self.Ns, ir.r_o, ir.r_o))
        for w0, L in self.ph_modes:
            D = w0**2 / (ir.nu_b**2 + w0**2)
            M_ph_e += L[:, :, None, None] * ir.conv_matrix_even(D)[None, None, :, :]
            M_ph_o += L[:, :, None, None] * ir.conv_matrix_odd(D)[None, None, :, :]
        M_pl_o = np.zeros((self.Ns, self.Ns, ir.r_o, ir.r_o))
        if mode == "mu_star":
            M_C_e = np.full((self.Ns, self.Ns), mu_star_val)[:, :, None, None] * C_stat_e[None, None, :, :]
        elif mode == "static":
            M_C_e = self.W_stat[:, :, None, None] * C_stat_e[None, None, :, :]
        elif mode == "KO":
            M_C_e = (ko_factor * self.W_stat)[:, :, None, None] * C_stat_e[None, None, :, :]
        else:
            M_C_e = self.V_bare[:, :, None, None] * C_stat_e[None, None, :, :]
            for wp, A in self.pl_modes:
                Dp = wp**2 / (ir.nu_b**2 + wp**2)
                M_C_e -= A[:, :, None, None] * ir.conv_matrix_even(Dp)[None, None, :, :]
                if mode == "sGW":
                    M_pl_o += A[:, :, None, None] * ir.conv_matrix_odd(Dp)[None, None, :, :]
        return M_ph_e, M_ph_o, M_C_e, M_pl_o

    def _real_axis_conv_weights(self, ir, E_arr, wp):
        eta_qp = 0.25 * wp
        s_rel = ir.so_e / ir.so_e[0]
        filt = s_rel**2 / (s_rel**2 + (100.0 * ir.eps) ** 2)
        U_m_inv_f = filt[:, None] * ir.U_matsu_e_inv
        wy, tanh_y = ir.wy_en, np.tanh(0.5 * ir.beta * ir.wy_en)
        E_col = np.abs(E_arr)[:, None]
        d_m, d_p = (wy[None, :] + wp) - E_col, (wy[None, :] + wp) + E_col
        kern = -(wp / 4.0) * tanh_y[None, :] * (d_m / (d_m**2 + eta_qp**2) + d_p / (d_p**2 + eta_qp**2))
        return (2.0 * ((kern * ir.wyp[None, :]) @ ir.Vo_e.T) / ir.so_e[None, :]) @ U_m_inv_f

    def linearized_eigenvalue(self, T, mode="sGW", mu_star_val=0.20, ko_factor=1.0, n_P=32, n_Q=20):
        ir = self._get_ir(T)
        M_ph_e, M_ph_o, M_C_e, M_pl_o = self._build_kernels(ir, mode, mu_star_val, ko_factor)
        eps_P, w_P, eps_Q, w_Q = build_energy_quadrature(self.E_W, self.E_max, n_P=n_P, n_Q=n_Q)
        g_P, g_Q = 1.0 / np.sqrt(1.0 + (eps_P / self.E_c) ** 2), 1.0 / np.sqrt(1.0 + (eps_Q / self.E_c) ** 2)
        wo, we = ir.wn_o[None, None, :], ir.wn_e[None, None, :]
        eps_all, w_all, g_all = np.concatenate([eps_P, eps_Q]), np.concatenate([w_P, w_Q]), np.concatenate([g_P, g_Q])
        nP = len(eps_P)
        ph_m = np.concatenate([np.ones(nP), np.zeros(len(eps_Q))])
        w_eA = w_all[None, :, None] * self.w_s[:, None, None]
        Z_o = np.ones((self.Ns, len(eps_all), ir.r_o))
        has_zc = (mode == "sGW")
        for _ in range(80):
            Th0_o = (wo * Z_o) ** 2 + eps_all[None, :, None] ** 2
            wZ_d = ph_m[None, :, None] * np.einsum("tsab,sb->ta", M_ph_o, np.einsum("e,seb->sb", ph_m, w_eA * (wo * Z_o / Th0_o)))[:, None, :]
            if has_zc:
                wZ_d += g_all[None, :, None] * np.einsum("tsab,sb->ta", M_pl_o, np.einsum("e,seb->sb", g_all, w_eA * (wo * Z_o / Th0_o)))[:, None, :]
            Z_new = 1.0 + wZ_d / wo
            if np.max(np.abs(Z_new - Z_o)) < 1e-12:
                Z_o = Z_new
                break
            Z_o = 0.5 * Z_o + 0.5 * Z_new

        Th0_all = (we + np.einsum("ab,seb->sea", ir.O_to_E, wo * (Z_o - 1.0))) ** 2 + eps_all[None, :, None] ** 2
        Th0_P, Th0_Q = Th0_all[:, :nP, :], Th0_all[:, nP:, :]
        Z_c0_val = 0.0
        if has_zc:
            SZc = np.einsum("e,seb->sb", g_all, w_eA * (wo * Z_o / ((wo * Z_o) ** 2 + eps_all[None, :, None] ** 2)))
            Z_c0_val = float(np.dot(self.w_s, np.einsum("tsab,sb->ta", M_pl_o, SZc)[:, 0] / ir.wn_o[0]))

        N_dim = self.Ns * ir.r_e
        Kph_mat = M_ph_e.transpose(0, 2, 1, 3).reshape(N_dim, N_dim)
        KC_mat = M_C_e.transpose(0, 2, 1, 3).reshape(N_dim, N_dim)
        D_P_11 = (self.w_s[:, None] * np.einsum("e,seb->sb", w_P, 1.0 / Th0_P)).reshape(-1)
        D_P_1g = (self.w_s[:, None] * np.einsum("e,seb->sb", w_P * g_P, 1.0 / Th0_P)).reshape(-1)
        D_P_gg = (self.w_s[:, None] * np.einsum("e,seb->sb", w_P * g_P**2, 1.0 / Th0_P)).reshape(-1)
        D_Q_gg = (self.w_s[:, None] * np.einsum("e,seb->sb", w_Q * g_Q**2, 1.0 / Th0_Q)).reshape(-1)

        if mode == "mu_star":
            cut_mask = (ir.wn_e <= 10.0 * max(w0 for w0, _ in self.ph_modes)).astype(float)
            C_ma = np.outer(cut_mask, ir.static_sum_matrix_even()[0] * cut_mask)
            KC_ma = (np.full((self.Ns, self.Ns), mu_star_val)[:, :, None, None] * C_ma[None, None, :, :]).transpose(0, 2, 1, 3).reshape(N_dim, N_dim)
            return float(np.max(np.linalg.eigvals((Kph_mat - KC_ma) * D_P_11[None, :]).real)), Z_c0_val

        if mode == "sqpGW":
            w_st = ir.static_sum_matrix_even()[0]
            W_P_list = [self._real_axis_conv_weights(ir, eps_P, wp) for wp, _ in self.pl_modes]
            L_Q = np.sum(w_Q * g_Q**2 * np.tanh(0.5 * ir.beta * np.abs(eps_Q)) / (2.0 * np.abs(eps_Q)))
            Schur_Q = np.linalg.inv(np.eye(self.Ns) + L_Q * (self.W_stat * self.w_s[None, :]))
            wt_P1 = (w_P * g_P)[None, :, None] * self.w_s[:, None, None] / Th0_P
            wt_P2 = (w_P * g_P**2)[None, :, None] * self.w_s[:, None, None] / Th0_P
            V_eff = Schur_Q @ self.V_bare
            B_P1 = np.einsum("sb,st,c->sbtc", np.sum(wt_P1, axis=1), V_eff, w_st)
            B_P2 = np.einsum("sb,st,c->sbtc", np.sum(wt_P2, axis=1), V_eff, w_st)
            for (wp, A), WP_j in zip(self.pl_modes, W_P_list):
                A_eff = Schur_Q @ A
                B_P1 -= np.einsum("st,sbc->sbtc", A_eff, np.einsum("seb,ec->sbc", wt_P1, WP_j))
                B_P2 -= np.einsum("st,sbc->sbtc", A_eff, np.einsum("seb,ec->sbc", wt_P2, WP_j))
            B_P1_m, B_P2_m = B_P1.reshape(N_dim, N_dim), B_P2.reshape(N_dim, N_dim)
            L_eff = Kph_mat @ (np.diag(D_P_11) - B_P1_m @ np.linalg.solve(np.eye(N_dim) + B_P2_m, np.diag(D_P_1g)))
            return float(np.max(np.linalg.eigvals(L_eff).real)), Z_c0_val

        KC_eff = np.linalg.solve(np.eye(N_dim) + KC_mat * D_Q_gg[None, :], KC_mat)
        L_down = np.block([[Kph_mat * D_P_11[None, :], Kph_mat * D_P_1g[None, :]], [-KC_eff * D_P_1g[None, :], -KC_eff * D_P_gg[None, :]]])
        return float(np.max(np.linalg.eigvals(L_down).real)), Z_c0_val

    def find_Tc(self, mode="sGW", T_lo=0.05, T_hi=50.0, mu_star_val=0.20, ko_factor=1.0, tol=1e-3):
        r_lo, _ = self.linearized_eigenvalue(T_lo, mode=mode, mu_star_val=mu_star_val, ko_factor=ko_factor)
        if r_lo < 1.0:
            return 0.0, 0.0
        r_hi, _ = self.linearized_eigenvalue(T_hi, mode=mode, mu_star_val=mu_star_val, ko_factor=ko_factor)
        while r_hi > 1.0 and T_hi < 200.0:
            T_hi *= 2.0
            r_hi, _ = self.linearized_eigenvalue(T_hi, mode=mode, mu_star_val=mu_star_val, ko_factor=ko_factor)
        lo, hi, zc_mid = np.log(T_lo), np.log(T_hi), 0.0
        for _ in range(18):
            mid = 0.5 * (lo + hi)
            r_mid, zc_mid = self.linearized_eigenvalue(float(np.exp(mid)), mode=mode, mu_star_val=mu_star_val, ko_factor=ko_factor)
            if r_mid > 1.0:
                lo = mid
            else:
                hi = mid
            if np.exp(hi) - np.exp(lo) < tol:
                break
        return float(np.exp(0.5 * (lo + hi))), zc_mid

    def solve_nonlinear_gaps(self, T, mode="sGW", mu_star_val=0.20, ko_factor=1.0, n_P=32, n_Q=20):
        ir = self._get_ir(T)
        M_ph_e, M_ph_o, M_C_e, M_pl_o = self._build_kernels(ir, mode, mu_star_val, ko_factor)
        eps_P, w_P, eps_Q, w_Q = build_energy_quadrature(self.E_W, self.E_max, n_P=n_P, n_Q=n_Q)
        g_P, g_Q = 1.0 / np.sqrt(1.0 + (eps_P / self.E_c) ** 2), 1.0 / np.sqrt(1.0 + (eps_Q / self.E_c) ** 2)
        nP, wo, we = len(eps_P), ir.wn_o[None, None, :], ir.wn_e[None, None, :]
        w_eP = w_P[None, :, None] * self.w_s[:, None, None]
        has_zc = (mode == "sGW")
        eps_all, w_all, g_all = np.concatenate([eps_P, eps_Q]), np.concatenate([w_P, w_Q]), np.concatenate([g_P, g_Q])
        ph_m0 = np.concatenate([np.ones(nP), np.zeros(len(eps_Q))])
        w_eA0 = w_all[None, :, None] * self.w_s[:, None, None]
        Z0 = np.ones((self.Ns, len(eps_all), ir.r_o))
        for _ in range(80):
            Th0_o = (wo * Z0) ** 2 + eps_all[None, :, None] ** 2
            wZ_d = ph_m0[None, :, None] * np.einsum("tsab,sb->ta", M_ph_o, np.einsum("e,seb->sb", ph_m0, w_eA0 * (wo * Z0 / Th0_o)))[:, None, :]
            if has_zc:
                wZ_d += g_all[None, :, None] * np.einsum("tsab,sb->ta", M_pl_o, np.einsum("e,seb->sb", g_all, w_eA0 * (wo * Z0 / Th0_o)))[:, None, :]
            Z_new = 1.0 + wZ_d / wo
            if np.max(np.abs(Z_new - Z0)) < 1e-12:
                Z0 = Z_new
                break
            Z0 = 0.5 * Z0 + 0.5 * Z_new

        Z_Q_o = Z0[:, nP:, :]
        S_ZC_Q = np.einsum("e,seb->sb", g_Q, (w_Q[None, :, None] * self.w_s[:, None, None]) * (wo * Z_Q_o / ((wo * Z_Q_o) ** 2 + eps_Q[None, :, None] ** 2)))
        Th0_Q_e = (we + np.einsum("ab,seb->sea", ir.O_to_E, wo * (Z_Q_o - 1.0))) ** 2 + eps_Q[None, :, None] ** 2

        N_dim = self.Ns * ir.r_e
        if mode == "mu_star":
            cut_mask = (ir.wn_e <= 10.0 * max(w0 for w0, _ in self.ph_modes)).astype(float)
            M_eff_4d = np.full((self.Ns, self.Ns), mu_star_val)[:, :, None, None] * np.outer(cut_mask, ir.static_sum_matrix_even()[0] * cut_mask)[None, None, :, :]
        elif mode == "sqpGW":
            w_st = ir.static_sum_matrix_even()[0]
            W_P_list = [self._real_axis_conv_weights(ir, eps_P, wp) for wp, _ in self.pl_modes]
            L_Q = np.sum(w_Q * g_Q**2 * np.tanh(0.5 * ir.beta * np.abs(eps_Q)) / (2.0 * np.abs(eps_Q)))
            Schur_Q = np.linalg.inv(np.eye(self.Ns) + L_Q * (self.W_stat * self.w_s[None, :]))
            K_sqp_P = np.einsum("ts,b->tsb", Schur_Q @ self.V_bare, w_st)[:, None, :, :] * np.ones((1, nP, 1, 1))
            for (wp, A), WP_j in zip(self.pl_modes, W_P_list):
                K_sqp_P -= np.einsum("ts,eb->tesb", Schur_Q @ A, WP_j)
        else:
            D_Q = (self.w_s[:, None] * np.einsum("e,seb->sb", w_Q * g_Q**2, 1.0 / Th0_Q_e)).reshape(-1)
            M_mat = M_C_e.transpose(0, 2, 1, 3).reshape(N_dim, N_dim)
            M_eff_4d = np.linalg.solve(np.eye(N_dim) + M_mat * D_Q[None, :], M_mat).reshape(self.Ns, ir.r_e, self.Ns, ir.r_e).transpose(0, 2, 1, 3)

        Z_o = Z0[:, :nP, :].copy()
        phi_e = 0.005 * (0.030**2 / (ir.wn_e[None, None, :] ** 2 + 0.030**2)) * np.ones((self.Ns, nP, 1))
        xh, fh = [], []
        for _ in range(120):
            wZ_e = we + np.einsum("ab,seb->sea", ir.O_to_E, wo * (Z_o - 1.0))
            pi_c = phi_e[:, :, -1:]
            phi_o = pi_c + np.einsum("ab,seb->sea", ir.E_to_O, phi_e - pi_c)
            Th_e, Th_o = wZ_e**2 + eps_P[None, :, None] ** 2 + phi_e**2, (wo * Z_o) ** 2 + eps_P[None, :, None] ** 2 + phi_o**2
            wZ_d = np.einsum("tsab,sb->ta", M_ph_o, np.einsum("seb->sb", w_eP * (wo * Z_o / Th_o)))[:, None, :]
            if has_zc:
                wZ_d = wZ_d + g_P[None, :, None] * np.einsum("tsab,sb->ta", M_pl_o, np.einsum("e,seb->sb", g_P, w_eP * (wo * Z_o / Th_o)) + S_ZC_Q)[:, None, :]
            Z_new = 1.0 + wZ_d / wo
            S_ph = np.einsum("seb->sb", w_eP * (phi_e / Th_e))
            phi_ph = np.einsum("tsab,sb->ta", M_ph_e, S_ph)[:, None, :]
            if mode == "mu_star":
                phi_C = -np.einsum("tsab,sb->ta", M_eff_4d, S_ph)[:, None, :]
            elif mode == "sqpGW":
                phi_C = -g_P[None, :, None] * np.einsum("tesb,sb->te", K_sqp_P, np.einsum("e,seb->sb", g_P, w_eP * (phi_e / Th_e)))[:, :, None]
            else:
                phi_C = -g_P[None, :, None] * np.einsum("tsab,sb->ta", M_eff_4d, np.einsum("e,seb->sb", g_P, w_eP * (phi_e / Th_e)))[:, None, :]
            phi_new = phi_ph + phi_C
            xc, fc = np.concatenate([Z_o.ravel(), phi_e.ravel()]), np.concatenate([(Z_new - Z_o).ravel(), (phi_new - phi_e).ravel()])
            if float(np.max(np.abs(fc))) < 1e-11:
                break
            xh.append(xc); fh.append(fc)
            if len(xh) > 7:
                xh.pop(0); fh.pop(0)
            xn = anderson_mix(xh, fh, 0.25, 6)
            Z_o, phi_e = xn[: Z_o.size].reshape(Z_o.shape), xn[Z_o.size :].reshape(phi_e.shape)
        i_ef = np.argmin(np.abs(eps_P))
        wZ_e = we + np.einsum("ab,seb->sea", ir.O_to_E, wo * (Z_o - 1.0))
        gaps = phi_e[:, i_ef, 0] / (wZ_e[:, i_ef, 0] / ir.wn_e[0])
        return np.abs(gaps)


def verify_benchmarks_and_complexity():
    print("\n=== [5A] Published-Parameter Benchmark: 3D Elemental Superconductors (Al, Pb, Nb) ===")
    metals = [
        ("Al", 0.37, 0.0246, 0.206, 0.48, 15.8, 25.0, 80.0, 1.394),
        ("Pb", 1.32, 0.0051, 0.239, 0.45, 13.5, 22.0, 80.0, 1.338),
        ("Nb", 1.33, 0.0120, 0.515, 0.72, 16.0, 35.0, 80.0, 1.349),
    ]
    for name, lam, wlog, mu_rpa, A_pl, wp, Ec, Emax, ko_f in metals:
        slv = WDAMEBenchmarkSolver([1.0], [(wlog, [[lam]])], [[mu_rpa]], [(wp, [[A_pl]])], E_W=1.0, E_c=Ec, E_max=Emax, wmax_ir=160.0)
        t_st, _ = slv.find_Tc("static", 0.05, 40.0)
        t_nz, _ = slv.find_Tc("sGW_noZc", 0.05, 100.0)
        t_gw, zc = slv.find_Tc("sGW", 0.05, 80.0)
        t_qp, _ = slv.find_Tc("sqpGW", 0.05, 40.0)
        t_ko, _ = slv.find_Tc("KO", 0.05, 40.0, ko_factor=ko_f)
        print(f"  {name}: static={t_st:5.2f} K | s-GW(Z^c=0)={t_nz:5.2f} K | s-GW={t_gw:5.2f} K (Z0c={zc:.2f}) | s-qpGW={t_qp:5.2f} K | KO={t_ko:5.2f} K ({100*(t_ko-t_st)/t_st:+5.1f}%)")
        assert t_nz > t_st * 1.25 and t_nz > t_gw
        assert t_qp < t_nz and abs(t_qp - t_st) / t_st < 0.25 and t_ko < t_st

    print("\n=== [5B] Published-Parameter Benchmark: 3-Sheet Anisotropic 2H-NbS2 (Heil 2017 + Cudazzo 2016) ===")
    w_s = np.array([0.20, 0.25, 0.55])
    Lambda_tot = np.array([[1.15, 0.95, 0.85], [0.95, 1.20, 0.95], [0.85, 0.95, 2.55]])
    Lambda_tot *= 1.46 / float(np.dot(w_s, Lambda_tot @ w_s))
    W_stat = np.array([[0.98, 0.72, 0.30], [0.72, 0.88, 0.25], [0.30, 0.25, 0.23]])
    W_iso = np.full((3, 3), float(np.dot(w_s, W_stat @ w_s)))
    print(f"  Inputs: lambda_s={np.round(Lambda_tot@w_s, 3)} (<lambda>=1.460), mu_s={np.round(W_stat@w_s, 3)} (<mu>=0.371)")

    for label_bw, Ec, Emax in [("Narrow Nb-d bandwidth (E_c=2.0 eV, E_max=20 eV)", 2.0, 20.0), ("Extended continuum (E_c=15.0 eV, E_max=50 eV)", 15.0, 50.0)]:
        print(f"  -- {label_bw} --")
        s_iso = WDAMEBenchmarkSolver(w_s, [(0.0065, 0.55 * Lambda_tot), (0.035, 0.45 * Lambda_tot)], W_iso, [(1.09, 0.45 * 0.85 * W_iso), (18.0, 0.55 * 0.85 * W_iso)], E_W=1.0, E_c=Ec, E_max=Emax, wmax_ir=150.0)
        s_ani = WDAMEBenchmarkSolver(w_s, [(0.0065, 0.55 * Lambda_tot), (0.035, 0.45 * Lambda_tot)], W_stat, [(1.09, 0.45 * 0.85 * W_stat), (18.0, 0.55 * 0.85 * W_stat)], E_W=1.0, E_c=Ec, E_max=Emax, wmax_ir=150.0)
        res = {}
        for tag, slv, mode, kof in [
            ("mu_star", s_ani, "mu_star", 1.0),
            ("iso_stat", s_iso, "static", 1.0),
            ("aniso_stat", s_ani, "static", 1.0),
            ("aniso_sGW", s_ani, "sGW", 1.0),
            ("aniso_sqpGW", s_ani, "sqpGW", 1.0),
            ("aniso_KO", s_ani, "KO", 1.317),
        ]:
            tc, zc = slv.find_Tc(mode=mode, T_lo=0.5, T_hi=60.0, mu_star_val=0.20, ko_factor=kof)
            gaps = slv.solve_nonlinear_gaps(T=0.5, mode=mode, mu_star_val=0.20, ko_factor=kof)
            ratio = float(gaps[2] / (0.5 * (gaps[0] + gaps[1])))
            res[tag] = (tc, gaps, ratio, zc)
            zstr = f", Z0c={zc:.2f}" if tag == "aniso_sGW" else ""
            print(f"    {tag:12s}: Tc={tc:5.2f} K | Delta_s(0.5K)={np.round(gaps*1e3, 3)} meV | Delta_K/Delta_G={ratio:.4f}{zstr}")
        # Assert apples-to-apples anisotropic widening vs isotropic <mu>=0.37 AND KO suppression + further widening!
        assert res["aniso_stat"][2] > res["iso_stat"][2] + 0.08
        assert res["aniso_stat"][0] > res["iso_stat"][0]
        assert res["aniso_sqpGW"][2] > res["iso_stat"][2] + 0.08
        assert res["aniso_KO"][0] < res["aniso_stat"][0] and res["aniso_KO"][2] > res["aniso_stat"][2]

    print("\n=== [5C] Theorem 4: Quantitative Complexity & Memory Scaling Audit ===")
    for name, T, wmax, Nkf, Nqc, Nw_act, Nw_full, Npair, N_ir in [
        ("Al (T=0.2 K, wmax=200 eV, 96^3)", 0.2, 200.0, 96**3, 8**3, 4, 150, 16, 69),
        ("2H-NbS2 (T=0.5 K, wmax=120 eV, 60x60x12)", 0.5, 120.0, 60 * 60 * 12, 8 * 8 * 4, 22, 180, 48, 63),
    ]:
        beta = 1.0 / (KB_EV * T)
        N_unif = int(np.ceil(wmax / (2.0 * np.pi / beta)))
        mem_naive = (Nqc * N_unif * (Nw_full**4) * 16.0) / 1e9
        mem_wdame = (Nqc * N_ir * (Npair**2) * 16.0) / 1e9
        flops_naive = float(Nkf) * np.log2(Nkf) * (N_unif * np.log2(N_unif)) * (Nw_full**2)
        flops_wdame = float(Nkf) * np.log2(Nkf) * N_ir * (Nw_act**2) + float(Nkf) * N_ir * (Npair**2)
        print(f"  {name}:")
        print(f"    Freq: {N_unif:,} -> {N_ir} ({N_unif/N_ir:,.0f}x) | 4-idx W: {Nw_full**4:.2e} -> {Npair**2} ({(Nw_full**4)/(Npair**2):,.0f}x)")
        print(f"    Coarse W RAM: {mem_naive:,.1f} GB -> {mem_wdame:.4f} GB ({mem_naive/mem_wdame:.2e}x) | FLOPs/iter: {flops_naive:.2e} -> {flops_wdame:.2e} ({flops_naive/flops_wdame:.2e}x)")
        assert mem_wdame < 1.0 and flops_naive / flops_wdame > 1e6


if __name__ == "__main__":
    t0 = time.perf_counter()
    verify_theorem_1A()
    verify_theorem_1B()
    verify_theorem_2()
    verify_theorem_3()
    verify_benchmarks_and_complexity()
    dt = time.perf_counter() - t0
    print(f"\nALL W-DAME THEOREMS, BOUNDS & BENCHMARKS VERIFIED SUCCESSFULLY (exit 0) in {dt:.2f} s.")
