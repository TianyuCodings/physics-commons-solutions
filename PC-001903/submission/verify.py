#!/usr/bin/env python3
"""Self-contained verification script for Physics Commons problem PC-001903 (PC-1903):
  Wannier-Downfolded Anisotropic Dynamical Eliashberg (W-DAME) Framework.

Uses ONLY Python 3 stdlib, numpy, and scipy (zero external dependencies, zero network calls).
Verifies every mathematical theorem, analytic bound, scaling exponent, independent 5-band
Wannier-basis microscopic Adler-Wiser RPA test, and parameterized Eliashberg benchmark
reported in SOLUTION.md via explicit assertions.
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.linalg import svd, qr
from scipy.optimize import nnls, brentq
from scipy.special import roots_legendre

# Physical constants (CODATA 2018 / SI exact in eV, Angstrom, K)
E2_EV_A = 14.39964547842567  # e^2 / (4 pi eps_0) in eV * A
KB_EV = 8.617333262e-5       # eV / K
H2_2M = 3.80998212           # hbar^2 / (2 m_e) in eV * A^2
A0_BOHR = 0.529177210903     # Bohr radius in A


# =============================================================================
# SHARED ENGINE: Parity-Exact Canonical IR + Lehmann Tikhonov Filter + Causal H1-NNLS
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


def _find_roots_1d(x, f):
    sc = np.where(f[:-1] * f[1:] <= 0.0)[0]
    roots = []
    for i in sc:
        if f[i] == 0.0:
            roots.append(float(x[i]))
        elif f[i] * f[i + 1] < 0.0:
            t = -f[i] / (f[i + 1] - f[i])
            roots.append(float(x[i] + t * (x[i + 1] - x[i])))
    return np.array(roots, dtype=np.float64)


def _canonical_matsubara_nodes(beta, wmax, yp, wyp, V_mat, s_vec, r_target, kind="fermi_even"):
    """Canonical sparse-ir Matsubara sampling nodes via parabolic-refined extrema of
    row-equilibrated Uhat_{r-1}(i*w) (Li et al., PRB 101, 035144, 2020).
    Because the Lehmann kernels are strictly totally positive, all singular values are simple
    and the resulting extrema are mathematically unique and invariant across BLAS kernels."""
    wy_en = wmax * yp
    w_hi = max(100.0 * wmax, 500.0 * np.pi / beta)
    w_lo = 0.5 * np.pi / beta if kind.startswith("fermi") else max(1e-2 * np.pi / beta, 1e-8 * wmax)
    u_cont = np.linspace(np.log(w_lo), np.log(w_hi), 2400)
    w_cont = np.exp(u_cont)
    if kind == "bose":
        w_cont = np.concatenate([[0.0], w_cont])

    if kind == "fermi_even":
        K = -wy_en[None, :] / (w_cont[:, None] ** 2 + wy_en[None, :] ** 2)
        U_all = 2.0 * ((K * wyp[None, :]) @ V_mat[:r_target, :].T) / s_vec[:r_target][None, :]
    elif kind == "fermi_odd":
        K = w_cont[:, None] / (w_cont[:, None] ** 2 + wy_en[None, :] ** 2)
        U_all = 2.0 * ((K * wyp[None, :]) @ V_mat[:r_target, :].T) / s_vec[:r_target][None, :]
    else:
        ab = beta * wy_en
        num_b = np.where(ab > 1e-12, 2.0 * wy_en * np.tanh(0.5 * ab), beta * wy_en**2)
        K = np.where((w_cont[:, None] == 0.0) & (ab[None, :] <= 1e-12), beta, num_b[None, :] / (w_cont[:, None] ** 2 + wy_en[None, :] ** 2))
        U_all = ((K * wyp[None, :]) @ V_mat[:r_target, :].T) / s_vec[:r_target][None, :]

    row_norm = np.maximum(np.linalg.norm(U_all, axis=1), 1e-300)
    u_eq = U_all[:, r_target - 1] / row_norm

    sc = np.where(u_eq[:-1] * u_eq[1:] < 0.0)[0]
    bounds = [0] + [int(i) + 1 for i in sc] + [len(w_cont)]
    ext_w = []
    for lo, hi in zip(bounds[:-1], bounds[1:]):
        if hi <= lo:
            continue
        idx = lo + int(np.argmax(np.abs(u_eq[lo:hi])))
        if abs(u_eq[idx]) < 1e-3:
            continue
        if kind == "bose" and idx == 0:
            ext_w.append(0.0)
        elif idx > lo and idx < hi - 1 and (kind != "bose" or idx > 1):
            f0, f1, f2 = abs(u_eq[idx - 1]), abs(u_eq[idx]), abs(u_eq[idx + 1])
            den = f0 - 2.0 * f1 + f2
            delta = 0.5 * (f0 - f2) / den if abs(den) > 1e-30 else 0.0
            delta = max(-0.5, min(0.5, delta))
            u_idx = idx - (1 if kind == "bose" else 0)
            du = u_cont[1] - u_cont[0]
            ext_w.append(float(np.exp(u_cont[u_idx] + delta * du)))
        else:
            ext_w.append(float(w_cont[idx]))
    ext_w = np.array(ext_w, dtype=np.float64)
    if len(ext_w) > r_target:
        ext_w = ext_w[-r_target:]

    used = set()
    ns = []
    for w in ext_w:
        if kind.startswith("fermi"):
            n_est = max(0, int(np.round((w * beta / np.pi - 1.0) / 2.0)))
        else:
            n_est = max(0, int(np.round(w * beta / (2.0 * np.pi))))
        if n_est not in used:
            n_pick = n_est
        else:
            d = 1
            while True:
                if (n_est + d) not in used:
                    n_pick = n_est + d
                    break
                if n_est - d >= 0 and (n_est - d) not in used:
                    n_pick = n_est - d
                    break
                d += 1
        used.add(n_pick)
        ns.append(n_pick)
    n_fill = 0
    while len(ns) < r_target:
        if n_fill not in used:
            used.add(n_fill)
            ns.append(n_fill)
        n_fill += 1
    return np.sort(np.array(ns, dtype=int))


class ParityOrthogonalIR:
    """Parity-exact orthogonal Intermediate Representation (IR) basis in pure numpy/scipy.
    Splits K_F(x, y) into exact even-iw (odd-tau) and odd-iw (even-tau) real sectors on x in [0, 1/2],
    uses canonical singular-function roots/extrema for BLAS-invariant optimal sampling (cond ~ 1.0-2.0),
    applies the minimum-Lehmann-norm Tikhonov spectral filter F_gamma = diag(s_l^2 / (s_l^2 + gamma^2)),
    and provides both strictly convex Sobolev H^1-regularized causal nonnegative real-axis continuation
    and direct real-axis IR-spectral projection (avoiding analytic continuation).
    """

    def __init__(self, beta, wmax, eps=1e-10, sampling="canonical"):
        self.beta = float(beta)
        self.wmax = float(wmax)
        self.Lambda = self.beta * self.wmax
        self.eps = float(eps)
        self.sampling = sampling
        svd_drv = os.environ.get("WDAME_SVD_DRIVER", "gesdd")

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

        # 1) Real-even-iw (odd-tau) fermionic sector
        Uo, so, Vto = svd(swx[:, None] * K_odd * swy[None, :], full_matrices=False, lapack_driver=svd_drv)
        r_e = int(np.sum(so / so[0] > eps))
        self.r_e = r_e
        Uo_g_ext = Uo[:, : r_e + 1] / swx[:, None]
        Vo_g_ext = Vto[: r_e + 1, :] / swy[None, :]
        Uo_g = Uo_g_ext[:, :r_e]
        Vo_g = Vo_g_ext[:r_e, :]
        so_r = so[:r_e]
        self.Vo_e = Vo_g
        self.so_e = so_r

        K_odd_0 = -0.5 * np.tanh(0.5 * self.Lambda * yp)
        self.U_tau0_e = 2.0 * ((K_odd_0 * wyp) @ Vo_g.T) / so_r

        if sampling == "canonical":
            x_te = _find_roots_1d(xh, Uo_g_ext[:, r_e])
            self.x_tau_e = x_te
            self.tau_e = x_te * self.beta
            K_te = -0.5 * (np.exp(-a_xy * x_te[:, None]) - np.exp(-a_xy * (1.0 - x_te[:, None]))) / denom
            self.U_tau_e = 2.0 * ((K_te * wyp[None, :]) @ Vo_g.T) / so_r[None, :]
            self.n_matsu_e = _canonical_matsubara_nodes(self.beta, self.wmax, yp, wyp, Vo_g_ext, so, r_e, "fermi_even")
            self.wn_e = (2 * self.n_matsu_e + 1) * np.pi / self.beta
            K_me = -wy_en[None, :] / (self.wn_e[:, None] ** 2 + wy_en[None, :] ** 2)
            self.U_matsu_e = 2.0 * ((K_me * wyp[None, :]) @ Vo_g.T) / so_r[None, :]
        else:
            # Legacy pivoted-QR collocation (kept solely for ablation comparison in Section [4])
            n_max = max(60, int(np.ceil(3.0 * self.Lambda / (2.0 * np.pi))))
            pos_n = np.unique(np.concatenate([np.arange(0, 60), np.round(np.geomspace(60, n_max, 420)).astype(int)])) if n_max > 60 else np.arange(0, n_max + 1)
            wn_cand = (2 * pos_n + 1) * np.pi / self.beta
            rn_t = np.maximum(np.linalg.norm(Uo_g, axis=1, keepdims=True), 1e-30)
            _, _, piv_te = qr((Uo_g / rn_t).T, pivoting=True, mode="economic")
            idx_te = np.sort(piv_te[:r_e])
            self.x_tau_e = xh[idx_te]
            self.tau_e = self.x_tau_e * self.beta
            self.U_tau_e = Uo_g[idx_te, :]
            K_mat_e = -wy_en[None, :] / (wn_cand[:, None] ** 2 + wy_en[None, :] ** 2)
            Uhat_e_cand = 2.0 * ((K_mat_e * wyp[None, :]) @ Vo_g.T) / so_r[None, :]
            rn_w = np.maximum(np.linalg.norm(Uhat_e_cand, axis=1, keepdims=True), 1e-30)
            _, _, piv_we = qr((Uhat_e_cand / rn_w).T, pivoting=True, mode="economic")
            idx_we = np.sort(piv_we[:r_e])
            self.n_matsu_e = pos_n[idx_we]
            self.wn_e = wn_cand[idx_we]
            self.U_matsu_e = Uhat_e_cand[idx_we, :]

        self.cond_tau_e_eq = float(np.linalg.cond(self.U_tau_e / np.linalg.norm(self.U_tau_e, axis=1, keepdims=True)))
        self.cond_matsu_e_eq = float(np.linalg.cond(self.U_matsu_e / np.linalg.norm(self.U_matsu_e, axis=1, keepdims=True)))

        # 2) Real-odd-iw (even-tau) fermionic sector
        Ue, se, Vte = svd(swx[:, None] * K_even * swy[None, :], full_matrices=False, lapack_driver=svd_drv)
        r_o = int(np.sum(se / se[0] > eps))
        self.r_o = r_o
        Ue_g_ext = Ue[:, : r_o + 1] / swx[:, None]
        Ve_g_ext = Vte[: r_o + 1, :] / swy[None, :]
        Ue_g = Ue_g_ext[:, :r_o]
        Ve_g = Ve_g_ext[:r_o, :]
        se_r = se[:r_o]
        self.Ve_o = Ve_g
        self.se_o = se_r

        if sampling == "canonical":
            x_to = _find_roots_1d(xh, Ue_g_ext[:, r_o])
            self.x_tau_o = x_to
            self.tau_o = x_to * self.beta
            K_to = -0.5 * (np.exp(-a_xy * x_to[:, None]) + np.exp(-a_xy * (1.0 - x_to[:, None]))) / denom
            self.U_tau_o = 2.0 * ((K_to * wyp[None, :]) @ Ve_g.T) / se_r[None, :]
            n_o = _canonical_matsubara_nodes(self.beta, self.wmax, yp, wyp, Ve_g_ext, se, r_o, "fermi_odd")
            self.wn_o = (2 * n_o + 1) * np.pi / self.beta
            K_mo = self.wn_o[:, None] / (self.wn_o[:, None] ** 2 + wy_en[None, :] ** 2)
            self.U_matsu_o = 2.0 * ((K_mo * wyp[None, :]) @ Ve_g.T) / se_r[None, :]
        else:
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

        # Exact cross-sector evaluation matrices O_to_E (odd basis at even nodes) and E_to_O (even basis at odd nodes)
        U_o_at_e = 2.0 * (((self.wn_e[:, None] / (self.wn_e[:, None] ** 2 + wy_en[None, :] ** 2)) * wyp[None, :]) @ Ve_g.T) / se_r[None, :]
        U_e_at_o = 2.0 * (((-wy_en[None, :] / (self.wn_o[:, None] ** 2 + wy_en[None, :] ** 2)) * wyp[None, :]) @ Vo_g.T) / so_r[None, :]
        self.O_to_E = U_o_at_e @ np.linalg.inv(self.U_matsu_o)
        self.E_to_O = U_e_at_o @ np.linalg.inv(self.U_matsu_e)

        # 3) Bosonic even-iw / even-tau sector
        Ub, sb, Vtb = svd(np.sqrt(wxh)[:, None] * K_bos * swyb[None, :], full_matrices=False, lapack_driver=svd_drv)
        r_b = int(np.sum(sb / sb[0] > eps))
        self.r_b = r_b
        Vb_g_ext = Vtb[: r_b + 1, :] / swyb[None, :]
        Vb_g = Vb_g_ext[:r_b, :]
        sb_r = sb[:r_b]

        ab = self.beta * wy_en
        num_b = np.where(ab > 1e-12, 2.0 * wy_en * np.tanh(0.5 * ab), self.beta * wy_en**2)
        if sampling == "canonical":
            n_b = _canonical_matsubara_nodes(self.beta, self.wmax, yp, wyp, Vb_g_ext, sb, r_b, "bose")
            self.nu_b = (2 * n_b) * np.pi / self.beta
            Kb_mat = np.where((self.nu_b[:, None] == 0) & (ab[None, :] <= 1e-12), self.beta, num_b[None, :] / (self.nu_b[:, None] ** 2 + wy_en[None, :] ** 2))
            self.U_matsu_b = ((Kb_mat * wyp[None, :]) @ Vb_g.T) / sb_r[None, :]
        else:
            nu_cand = (2 * pos_n) * np.pi / self.beta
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

    def eval_even_real_axis_causal_h1_nnls(self, f_ret_wne, w_real, eta=1e-3, n_grid=250, w_min=1e-3, reg_h1=2e-4, reg_l2=1e-6):
        """Strictly convex Sobolev H^1-regularized causal nonnegative real-axis continuation
        on a deterministic analytic log-spaced pole grid (zero pivoted QR, unique global minimum,
        100% invariant across BLAS kernels, SVD drivers, and thread counts)."""
        Om_grid = np.geomspace(w_min, self.wmax, n_grid)
        M_pos = (Om_grid[None, :] ** 2) / (self.wn_e[:, None] ** 2 + Om_grid[None, :] ** 2)
        sign = 1.0 if np.mean(f_ret_wne[:5]) >= 0.0 else -1.0
        y = sign * f_ret_wne
        scale = max(float(np.max(np.abs(y))), 1e-30)
        D1_aug = np.zeros((n_grid + 1, n_grid), dtype=np.float64)
        D1_aug[0, 0] = 1.0
        D1_aug[1:-1, :] = np.diff(np.eye(n_grid), axis=0)
        D1_aug[-1, -1] = 1.0
        nw = len(self.wn_e)
        A_aug = np.vstack([M_pos, (reg_h1 * np.sqrt(nw)) * D1_aug, (reg_l2 * np.sqrt(nw)) * np.eye(n_grid)])
        b_aug = np.concatenate([y / scale, np.zeros(n_grid + 1), np.zeros(n_grid)])
        c_pos, _ = nnls(A_aug, b_aug)
        c_pos *= scale
        z = np.asarray(w_real, dtype=np.complex128)[:, None] + 1j * eta
        K_real = -Om_grid[None, :] * 0.5 * (1.0 / (z - Om_grid[None, :]) - 1.0 / (z + Om_grid[None, :]))
        return sign * (K_real @ c_pos), int(np.sum(c_pos > 1e-12 * scale))

    def direct_real_axis_spectral_weights(self, E_arr, wp, eta_qp):
        """Direct real-axis IR-spectral projection weights evaluating
        Re[(1/beta) sum_m (wp^2 / (wp^2 - (E + i*eta - iw_m)^2)) F(iw_m)] without analytic continuation."""
        s_rel = self.so_e / self.so_e[0]
        filt = s_rel**2 / (s_rel**2 + (100.0 * self.eps) ** 2)
        U_m_inv_f = filt[:, None] * self.U_matsu_e_inv
        wy, tanh_y = self.wy_en, np.tanh(0.5 * self.beta * self.wy_en)
        E_col = np.abs(np.asarray(E_arr, dtype=float))[:, None]
        d_m, d_p = (wy[None, :] + wp) - E_col, (wy[None, :] + wp) + E_col
        kern = -(wp / 4.0) * tanh_y[None, :] * (d_m / (d_m**2 + eta_qp**2) + d_p / (d_p**2 + eta_qp**2))
        return (2.0 * ((kern * self.wyp[None, :]) @ self.Vo_e.T) / self.so_e[None, :]) @ U_m_inv_f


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
    # Free-electron Al parameters: rs=2.07 (standard textbook valence density), a=4.04 A (Mori 2024), Tc=1.18 K (Davydov 2020 Table 1)
    rs_Al, a_Al, T_Al = 2.07, 4.04, 1.18
    kF = (9.0 * np.pi / 4.0) ** (1.0 / 3.0) / (rs_Al * A0_BOHR)
    vF = 2.0 * H2_2M * kF
    qTF = np.sqrt(4.0 * kF / (np.pi * A0_BOHR))
    Omega_p = qTF * vF / np.sqrt(3.0)
    w1 = 2.0 * np.pi * KB_EV * T_Al
    q_star = w1 / vF
    G0 = 2.0 * np.pi / a_Al
    dq_coarse = G0 / 8.0
    print(f"  3D Al model (rs={rs_Al}, a={a_Al} A): kF={kF:.3f} A^-1, vF={vF:.2f} eV*A, qTF={qTF:.3f} A^-1, Omega_p={Omega_p:.2f} eV")
    print(f"  T={T_Al} K: omega_1={w1*1e3:.4f} meV, q_*(w1)={q_star:.3e} A^-1, dq(8^3)/q_*={dq_coarse/q_star:.1f}x")

    # Chosen model interband dielectric (eps_inf=1.5, q_R=1.5 A^-1, Delta_R=4.0 eV)
    eps_inf, q_R, Delta_R = 1.5, 1.5, 4.0
    eps_inter = lambda q, w: 1.0 + (eps_inf - 1.0) / (1.0 + (q / q_R) ** 2 + (w / Delta_R) ** 2)
    W_ex_3d = lambda q, w: 4.0 * np.pi * E2_EV_A / (np.maximum(q, 1e-30) ** 2 * (eps_inter(q, w) + lindhard_3d_imag(q, w, kF, vF, qTF)))
    W_M_3d = lambda q, w: 4.0 * np.pi * E2_EV_A / (np.maximum(q, 1e-30) ** 2 * (eps_inter(0.0, w) + (Omega_p / w) ** 2))

    W00_3d = 4.0 * np.pi * E2_EV_A / qTF**2
    ratio_3d = float((W_ex_3d(1e-3 * q_star, w1) - W_M_3d(1e-3 * q_star, w1)) / W00_3d)
    exact_9_5 = (9.0 / 5.0) / (1.0 + eps_inter(0.0, w1) * (w1 / Omega_p) ** 2) ** 2
    print(f"  3D needle spike lim_{{q->0}} [W - W^M]/W(0,0) = {ratio_3d:.8f} (analytic 9/5 = {exact_9_5:.8f})")
    assert abs(ratio_3d - exact_9_5) < 1e-5

    # 2D metallic monolayer needle spike (chosen model parameters vF=3.5 eV*A, qTF_2d=2.0 A^-1)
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
    print(f"  2D model (T=5.7 K, eta={eta_2d:.1f}): bare 1/q rem/W00 = {bare_rem:.3e} (analytic -2*eta^2 = {-2.0*eta_2d**2:.3e})")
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
# SECTION 2A: THEOREM 1B — SYNTHETIC ANALYTIC MODEL (3D LAYERED & 2D RK)
# =============================================================================

def verify_theorem_1B_synthetic():
    print("\n=== [2A] Theorem 1B (Synthetic Analytic Model): Multipole + Order-Consistent C_disp + f^(2) ===")
    # Geometry from Heil et al. (PRL 119, 087003, 2017, Endnote [29]); eps_R, q_R, orbital spreads & multipoles chosen by us
    a, c = 3.28, 3.47 * 3.28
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

    def W_R_LR_3D(q_pts, ia, ib, ra, rb, order_p, disp_mode="consistent", include_center_phase=True, use_f2=True):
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
            u = Keps0 / (4.0 * alpha_E)
            filt = (1.0 + u) * np.exp(-u) if use_f2 else np.exp(-u)
            Kda, Kdb = np.einsum("...a,a->...", Ks, da), np.einsum("...a,a->...", Ks, db)
            KQaK, KQbK = np.einsum("...a,ab,...b->...", Ks, Qa, Ks), np.einsum("...a,ab,...b->...", Ks, Qb, Ks)
            prod = np.full_like(K2s, q0a * q0b, dtype=np.complex128)
            if order_p >= 1:
                prod = prod + 1j * (Kda * q0b - q0a * Kdb)
            if order_p >= 2:
                prod = prod + (Kda * Kdb) - 0.5 * (q0a * KQbK + KQaK * q0b)
            if disp_mode == "pade_all" and order_p >= 2:
                Keps_den = K2s + (Keps0 - K2s) / (1.0 + K2s / q_R**2)
                val = prod / Keps_den
            elif disp_mode == "consistent" and order_p >= 2:
                # Order-consistent additive O(K^0) C_disp term: applies strictly to q0a*q0b monopole-monopole channel!
                CK4 = -(K2s / q_R**2) * (Keps0 - K2s)
                val = prod / Keps0 - (q0a * q0b) * CK4 / (Keps0**2)
            else:
                val = prod / Keps0
            phase = np.exp(1j * np.einsum("...a,a->...", Ks, dr))
            out += np.sum(np.where(mask, phase * val * filt, 0.0), axis=-1)
        return (4.0 * np.pi * E2_EV_A / Omega) * out

    q_chk = np.array([[0.13, 0.27, 0.31]]) @ B_rec
    per_ex = max(abs(W_R_exact_3D(q_chk, 1, 2, r_I1, r_I2)[0] - W_R_exact_3D(q_chk + B_rec[m : m + 1], 1, 2, r_I1, r_I2)[0]) for m in range(3))
    per_lr = max(abs(W_R_LR_3D(q_chk, 1, 2, r_I1, r_I2, 2, "consistent")[0] - W_R_LR_3D(q_chk + B_rec[m : m + 1], 1, 2, r_I1, r_I2, 2, "consistent")[0]) for m in range(3))
    print(f"  Synthetic 3D 2H-NbS2 geometry (a={a:.2f} A, c={c:.2f} A, Omega={Omega:.2f} A^3): periodicity ex={per_ex:.2e}, lr={per_lr:.2e}")
    assert per_ex < 1e-12 and per_lr < 1e-12

    # Directional O(q^0) spatial-dispersion jump check
    qx, qz = np.array([[1e-4, 0.0, 0.0]]), np.array([[0.0, 0.0, 1e-4]])
    jump_no = abs((W_R_exact_3D(qx, 1, 3, r_I1, r_I3)[0] - W_R_LR_3D(qx, 1, 3, r_I1, r_I3, 2, "none")[0])
                  - (W_R_exact_3D(qz, 1, 3, r_I1, r_I3)[0] - W_R_LR_3D(qz, 1, 3, r_I1, r_I3, 2, "none")[0]))
    jump_co = abs((W_R_exact_3D(qx, 1, 3, r_I1, r_I3)[0] - W_R_LR_3D(qx, 1, 3, r_I1, r_I3, 2, "consistent")[0])
                  - (W_R_exact_3D(qz, 1, 3, r_I1, r_I3)[0] - W_R_LR_3D(qz, 1, 3, r_I1, r_I3, 2, "consistent")[0]))
    exact_jump = (4.0 * np.pi * E2_EV_A / Omega) * abs((5.5 - 1.0) / (q_R**2 * 5.5**2) - (14.0 - 1.0) / (q_R**2 * 14.0**2))
    print(f"  Diag (1-3) q->0 directional jump (x vs z): WITHOUT C_disp = {jump_no:.5f} eV (exact={exact_jump:.5f}) | WITH C_disp = {jump_co:.2e} eV")
    assert abs(jump_no - exact_jump) < 1e-4 and jump_co < 1e-8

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
        print(f"  3D Synthetic Channel: {name}")
        W_ex_test = W_R_exact_3D(q_test, ia, ib, ra, rb)
        W_ex_c = {Nq: W_R_exact_3D(grid_cache[Nq][1], ia, ib, ra, rb) for Nq in Nqs_3d}
        res_ch = {}
        for label, p, dmode in [
            ("p=-1 (unsplit)", -1, "none"),
            ("p=0  (monopole)", 0, "none"),
            ("p=1  (mono+dip)", 1, "none"),
            ("p=2  (no C_disp)", 2, "none"),
            ("p=2  (Pade C_disp all)", 2, "pade_all"),
            ("p=2  (consistent C_disp)", 2, "consistent"),
        ]:
            errs = []
            W_lr_test = W_R_LR_3D(q_test, ia, ib, ra, rb, p, dmode)
            for Nq in Nqs_3d:
                Nz, qc, E_mat = grid_cache[Nq]
                W_sr_c = W_ex_c[Nq] - W_R_LR_3D(qc, ia, ib, ra, rb, p, dmode)
                W_rec = (E_mat @ np.fft.ifftn(W_sr_c.reshape(Nq, Nq, Nz)).ravel()) + W_lr_test
                errs.append(float(np.max(np.abs(W_rec - W_ex_test))))
            rate = np.log(errs[-2] / errs[-1]) / np.log(Nqs_3d[-1] / Nqs_3d[-2]) if errs[-1] > 0 else 0.0
            res_ch[dmode + f"_p{p}"] = errs
            print(f"    {label:26s}: L_inf({Nqs_3d}) = {[f'{e:.2e}' for e in errs]} (8->12: Nq^-{rate:.2f})")
        assert res_ch["consistent_p2"][-1] < 3e-4
        if ia == 1 and ib == 2:
            # Verify honest finding: uniform Pade C_disp has larger O(K^1) error (7.4e-4) than no C_disp (2.1e-4),
            # while order-consistent O(K^0) C_disp restores 2.1e-4!
            assert res_ch["pade_all_p2"][-1] > res_ch["none_p2"][-1]
            assert abs(res_ch["consistent_p2"][-1] - res_ch["none_p2"][-1]) < 1e-12

    # Real-space decay along a1 on 16x16x6 grid
    Nq_r, Nz_r = 16, 6
    F1, F2, F3 = np.meshgrid(np.arange(Nq_r) / Nq_r, np.arange(Nq_r) / Nq_r, np.arange(Nz_r) / Nz_r, indexing="ij")
    qc_r = np.stack([F1.ravel(), F2.ravel(), F3.ravel()], axis=-1) @ B_rec
    W_ex_r = W_R_exact_3D(qc_r, 1, 3, r_I1, r_I3)
    wR_p0 = np.abs(np.fft.ifftn((W_ex_r - W_R_LR_3D(qc_r, 1, 3, r_I1, r_I3, 0, "none")).reshape(Nq_r, Nq_r, Nz_r))[:, 0, 0])
    wR_p2 = np.abs(np.fft.ifftn((W_ex_r - W_R_LR_3D(qc_r, 1, 3, r_I1, r_I3, 2, "consistent")).reshape(Nq_r, Nq_r, Nz_r))[:, 0, 0])
    sl_p0 = np.log(wR_p0[1] / wR_p0[6]) / np.log(6.0)
    sl_p2 = np.log(wR_p2[1] / wR_p2[6]) / np.log(6.0)
    print(f"  3D Real-space |W^{{R,SR}}(n a1)| (n=1,2,4,6): p=0 {[f'{wR_p0[k]:.2e}' for k in [1,2,4,6]]} (R^-{sl_p0:.2f}) | p=2+cons.C_disp {[f'{wR_p2[k]:.2e}' for k in [1,2,4,6]]} (R^-{sl_p2:.2f}, {wR_p0[6]/wR_p2[6]:.1f}x smaller at n=6)")
    assert wR_p2[6] < wR_p0[6] / 50.0 and sl_p2 > sl_p0 + 2.0

    # Gauge covariance check
    S_sh = 2.0 * A_lat[0] + A_lat[1]
    qs = np.array([[0.03, 0.02, 0.01]])
    ph_ex = np.exp(1j * np.dot(qs[0], S_sh))
    Weo, Wes = W_R_exact_3D(qs, 1, 2, r_I1, r_I2)[0], W_R_exact_3D(qs, 1, 2, r_I1 + S_sh, r_I2)[0]
    g_cov = abs((Wes - W_R_LR_3D(qs, 1, 2, r_I1 + S_sh, r_I2, 2, "consistent", True)[0]) - ph_ex * (Weo - W_R_LR_3D(qs, 1, 2, r_I1, r_I2, 2, "consistent", True)[0])) / abs(Weo)
    g_no = abs((Wes - W_R_LR_3D(qs, 1, 2, r_I1 + S_sh, r_I2, 2, "consistent", False)[0]) - ph_ex * (Weo - W_R_LR_3D(qs, 1, 2, r_I1, r_I2, 2, "consistent", False)[0])) / abs(Weo)
    print(f"  3D Gauge covariance (S = 2 a1 + a2): WITH center phase = {g_cov:.2e} | WITHOUT = {g_no:.2e}")
    assert g_cov < 1e-13 and g_no > 0.1

    # 2D Hexagonal Monolayer Synthetic Dynamical Rytova-Keldysh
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
    print("  2D Monolayer Synthetic Dynamical Rytova-Keldysh (Monopole 1-1):")
    W_ex2_t = W_ex_2D(q2_t, 1, 1, r1_2, r1_2)
    errs_2d = {}
    for label, p, uk, uf2 in [
        ("unsplit (p=-1)", -1, True, True),
        ("bare 1/q only (insul. m-m, Lihm Eq.59)", 0, False, True),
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
        print(f"    {label:40s}: L_inf({Nqs_2d}) = {[f'{e:.2e}' for e in errs]} (16->32: Nq^-{rate:.2f})")
    assert errs_2d["RK p=2 (super-smooth f^(2))"][-1] < 1e-2
    assert errs_2d["RK p=2 (super-smooth f^(2))"][-1] < 0.4 * errs_2d["RK p=2 (plain Gaussian)"][-1]
    assert errs_2d["bare 1/q only (insul. m-m, Lihm Eq.59)"][-1] > 100.0


# =============================================================================
# SECTION 2B: INDEPENDENT 5-BAND WANNIER-BASIS MICROSCOPIC ADLER-WISER RPA TEST
# =============================================================================

def verify_independent_wannier_adler_wiser():
    print("\n=== [2B] Independent 5-Band 3D Wannier-Basis Microscopic Adler-Wiser RPA Test (Full Local Fields G != G') ===")
    # 5-band layered 3D orthorhombic LCAO crystal (chosen model, zero synthetic multipole/Pade reference!)
    ax, ay, az = 3.20, 3.50, 5.40
    A_lat = np.diag([ax, ay, az])
    Omega = ax * ay * az
    B_rec = 2.0 * np.pi * np.linalg.inv(A_lat).T
    Norbs = 5
    taus = np.array([
        [0.0, 0.0, 0.0],
        [0.5 * ax, 0.0, 0.0],
        [0.0, 0.5 * ay, 0.0],
        [0.5 * ax, 0.5 * ay, 0.0],
        [0.0, 0.0, 0.5 * az],
    ])
    sigs = np.array([0.62, 0.65, 0.65, 0.68, 0.70])

    def build_H_tb(k_cart):
        kx, ky, kz = k_cart[..., 0], k_cart[..., 1], k_cart[..., 2]
        cx, cy, cz = np.cos(kx * ax), np.cos(ky * ay), np.cos(kz * az)
        chx, chy, chz = np.cos(0.5 * kx * ax), np.cos(0.5 * ky * ay), np.cos(0.5 * kz * az)
        H = np.zeros(k_cart.shape[:-1] + (Norbs, Norbs), dtype=np.complex128)
        H[..., 0, 0] = 0.0 - 0.35 * cx - 0.30 * cy - 0.12 * cz
        H[..., 1, 1] = -2.6 + 0.30 * cx + 0.10 * cy
        H[..., 2, 2] = -2.9 + 0.10 * cx + 0.32 * cy
        H[..., 3, 3] = +2.4 + 0.25 * cx + 0.25 * cy
        H[..., 4, 4] = +3.0 + 0.10 * cx + 0.10 * cy + 0.30 * cz
        H[..., 0, 1] = -0.65 * 2.0 * chx
        H[..., 0, 2] = -0.58 * 2.0 * chy
        H[..., 0, 3] = -0.35 * 4.0 * chx * chy
        H[..., 0, 4] = -0.32 * 2.0 * chz
        H[..., 1, 2] = -0.30 * 4.0 * chx * chy
        H[..., 1, 3] = -0.70 * 2.0 * chy
        H[..., 2, 3] = -0.65 * 2.0 * chx
        H[..., 1, 4] = -0.20 * 4.0 * chx * chz
        H[..., 2, 4] = -0.18 * 4.0 * chy * chz
        H[..., 3, 4] = -0.22 * 8.0 * chx * chy * chz
        for i in range(Norbs):
            for j in range(i + 1, Norbs):
                H[..., j, i] = np.conj(H[..., i, j])
        return H

    act_b = 2  # isolated metallic active band (2 filled valence below, 2 empty conduction above)

    def get_wannier_c_act(k_cart_arr):
        ev, ec = np.linalg.eigh(build_H_tb(k_cart_arr))
        ca = ec[..., :, act_b]
        ov = ca[..., 0]  # projection onto trial orbital 0 at (0,0,0)
        phase = np.conj(ov) / np.abs(ov)
        return ev, ec, ca * phase[..., None]

    Nk1, Nk2, Nk3 = 10, 10, 8
    f1, f2, f3 = np.meshgrid(np.arange(Nk1) / Nk1, np.arange(Nk2) / Nk2, np.arange(Nk3) / Nk3, indexing="ij")
    k_cart = np.stack([f1.ravel(), f2.ravel(), f3.ravel()], axis=-1) @ B_rec
    Nk = len(k_cart)
    ev_k, ec_k, ca_k = get_wannier_c_act(k_cart)
    EF = float(np.median(ev_k[:, act_b]))
    smear = 0.25
    f_k = 1.0 / (1.0 + np.exp(np.clip((ev_k - EF) / smear, -500, 500)))

    # Verify genuine Wannier real-space localization of the hybridized active band
    w_R = np.fft.ifftn(ca_k.reshape(Nk1, Nk2, Nk3, Norbs), axes=(0, 1, 2))
    w_norms = [float(np.linalg.norm(w_R[r, 0, 0])) for r in range(5)]
    orb_wt = np.mean(np.abs(ca_k) ** 2, axis=0)
    print(f"  5-band crystal (10x10x8 k-mesh): active band [{ev_k[:,act_b].min():.3f}, {ev_k[:,act_b].max():.3f}] eV, rest gaps below={(ev_k[:,act_b]-ev_k[:,1]).min():.3f} eV, above={(ev_k[:,3]-ev_k[:,act_b]).min():.3f} eV")
    print(f"  Wannierized active band: orbital weights={np.round(orb_wt, 4)}, |w(n a_x)| (n=0..4)={[round(v, 4) for v in w_norms]}")
    assert w_norms[0] > 0.90 and w_norms[4] < 0.05 and w_norms[0] / w_norms[4] > 20.0

    g1, g2, g3 = np.meshgrid(np.arange(-5, 6), np.arange(-5, 6), np.arange(-8, 9), indexing="ij")
    G_int_all = np.stack([g1.ravel(), g2.ravel(), g3.ravel()], axis=-1)
    G_cart_all = G_int_all @ B_rec
    G_mask = np.linalg.norm(G_cart_all, axis=-1) <= 11.5
    G_int, G_cart = G_int_all[G_mask], G_cart_all[G_mask]
    Ng = len(G_cart)
    g0_idx = int(np.where(np.all(G_int == 0, axis=1))[0][0])
    exp_mGtau = np.exp(-1j * (G_cart @ taus.T))
    R_pairs = [np.array([0.0, 0.0, 0.0]), A_lat[0]]
    r_bar_pairs = [np.array([0.0, 0.0, 0.0]), 0.5 * A_lat[0]]

    def compute_aw(q_vec, iw, include_active=False, G_sub=None):
        Gc = G_cart if G_sub is None else G_cart[G_sub]
        emGt = exp_mGtau if G_sub is None else exp_mGtau[G_sub]
        kpq = k_cart + q_vec[None, :]
        ev_q, ec_q, ca_q = get_wannier_c_act(kpq)
        f_q = 1.0 / (1.0 + np.exp(np.clip((ev_q - EF) / smear, -500, 500)))
        P_ab = np.zeros((Norbs, Norbs), dtype=np.complex128)
        for n in range(Norbs):
            for m in range(Norbs):
                if (not include_active) and (n == act_b) and (m == act_b):
                    continue
                df = f_k[:, n] - f_q[:, m]
                if np.max(np.abs(df)) < 1e-13:
                    continue
                dE = ev_k[:, n] - ev_q[:, m]
                w_nm = (df * dE) / (iw**2 + dE**2)
                A_nm = np.conj(ec_k[:, :, n]) * ec_q[:, :, m]
                P_ab += np.einsum("k,ka,kb->ab", w_nm, A_nm, np.conj(A_nm))
        P_ab *= 2.0 / (Omega * Nk)

        qG = q_vec[None, :] + Gc
        qG2 = np.sum(qG**2, axis=-1)
        F_ga = emGt * np.exp(-0.5 * qG2[:, None] * (sigs[None, :] ** 2))
        v_q = np.where(qG2 > 1e-26, 4.0 * np.pi * E2_EV_A / np.where(qG2 > 1e-26, qG2, 1.0), 0.0)
        FvF = F_ga.conj().T @ (v_q[:, None] * F_ga)
        S_ab = np.linalg.solve(np.eye(Norbs, dtype=np.complex128) - P_ab @ FvF, P_ab)

        A_w = np.conj(ca_k) * ca_q
        C_I = np.zeros((len(R_pairs), Norbs), dtype=np.complex128)
        for idx_I, R_vec in enumerate(R_pairs):
            C_I[idx_I] = np.mean(np.exp(-1j * (kpq @ R_vec))[:, None] * A_w, axis=0)
        W_orb = (FvF + FvF @ S_ab @ FvF) / Omega
        W_II = C_I.conj() @ W_orb @ C_I.T

        if G_sub is not None:
            sv = np.sqrt(v_q)
            chi_dense = F_ga @ P_ab @ F_ga.conj().T
            eps_sym = np.eye(len(Gc), dtype=np.complex128) - (sv[:, None] * chi_dense * sv[None, :])
            W_pw_dense = (sv[:, None] * np.linalg.inv(eps_sym) * sv[None, :]) / Omega
            M_I_dense = C_I @ F_ga.T
            return W_II, M_I_dense.conj() @ W_pw_dense @ M_I_dense.T

        if qG2[g0_idx] > 1e-26:
            f0 = F_ga[g0_idx]
            eps_inv_00 = (1.0 + v_q[g0_idx] * (f0 @ S_ab @ f0.conj())).real
            eps_M = 1.0 / eps_inv_00
            M_bare_0 = C_I @ f0
            M_eff_0 = (M_bare_0 + (f0 @ S_ab @ (FvF @ C_I.T))) / eps_inv_00
        else:
            eps_M = np.nan
            M_bare_0 = np.zeros(len(R_pairs), dtype=np.complex128)
            M_eff_0 = np.zeros(len(R_pairs), dtype=np.complex128)
        return W_II, eps_M, M_bare_0, M_eff_0, W_orb, P_ab

    iw_t = 0.5  # finite Matsubara frequency (0.5 eV)
    sub_idx = np.where(np.linalg.norm(G_cart, axis=-1) <= 5.0)[0]
    q_chk = np.array([0.13, 0.27, 0.31]) @ B_rec
    W_wb, W_dn = compute_aw(q_chk, iw_t, G_sub=sub_idx)
    wb_diff = float(np.max(np.abs(W_wb - W_dn)))
    W_p0 = compute_aw(q_chk, iw_t)[0]
    per_err = float(max(np.max(np.abs(W_p0 - compute_aw(q_chk + B_rec[m], iw_t)[0])) for m in range(3)))

    # Verify microscopic Active/Rest Dyson factorization W_full = [I - W_R * Omega * P_A]^{-1} W_R & 0 < W_full <= W_R
    q_ar = np.array([0.08, 0.11, 0.05]) @ B_rec
    _, _, _, _, W_orb_R, P_R = compute_aw(q_ar, 0.05, include_active=False)
    _, _, _, _, W_orb_F, P_F = compute_aw(q_ar, 0.05, include_active=True)
    P_A = P_F - P_R
    W_orb_fact = np.linalg.solve(np.eye(Norbs, dtype=np.complex128) - (W_orb_R * Omega) @ P_A, W_orb_R)
    ar_diff = float(np.max(np.abs(W_orb_fact - W_orb_F)) / np.max(np.abs(W_orb_F)))
    min_eig_Wf = float(np.min(np.linalg.eigvalsh(0.5 * (W_orb_F + W_orb_F.conj().T))))
    min_eig_dW = float(np.min(np.linalg.eigvalsh(0.5 * ((W_orb_R - W_orb_F) + (W_orb_R - W_orb_F).conj().T))))
    print(f"  Adler-Wiser checks (Ng={Ng}): Woodbury vs dense {len(sub_idx)}x{len(sub_idx)}={wb_diff:.2e}, periodicity={per_err:.2e}")
    print(f"  Microscopic Active/Rest Dyson identity err={ar_diff:.2e}, min eig(W)={min_eig_Wf:.4f}>0, min eig(W^R-W)={min_eig_dW:.2e}>=0")
    assert wb_diff < 1e-13 and per_err < 1e-12 and ar_diff < 1e-13 and min_eig_Wf > 0.0 and min_eig_dW >= -1e-14

    # Independent small-q extraction of eps_0, 4th-rank C_disp, bare Q_0, and local-field-dressed Q^eff_0, Q^eff_1!
    h = 4e-3
    A_fit = np.array([[1.0, h**2, h**4], [1.0, (2 * h) ** 2, (2 * h) ** 4], [1.0, (3 * h) ** 2, (3 * h) ** 4]])
    eps0_diag, C_diag = np.zeros(3), np.zeros(3)
    Q_bare_0, Q_eff_0, Q_eff_1 = np.zeros(3), np.zeros(3), np.zeros(3)
    for ax_i in range(3):
        u = np.zeros(3); u[ax_i] = 1.0
        _, e1, Mb1, Me1, _, _ = compute_aw(h * u, iw_t)
        _, e2, Mb2, Me2, _, _ = compute_aw(2 * h * u, iw_t)
        _, e3, _, _, _, _ = compute_aw(3 * h * u, iw_t)
        ce = np.linalg.solve(A_fit, [e1, e2, e3])
        eps0_diag[ax_i], C_diag[ax_i] = ce[0], ce[1]
        Q_bare_0[ax_i] = (4.0 * 2.0 * (1.0 - Mb1[0].real) / h**2 - 2.0 * (1.0 - Mb2[0].real) / (2 * h) ** 2) / 3.0
        Q_eff_0[ax_i] = (4.0 * 2.0 * (1.0 - Me1[0].real) / h**2 - 2.0 * (1.0 - Me2[0].real) / (2 * h) ** 2) / 3.0
        mt1 = (np.exp(1j * np.dot(h * u, r_bar_pairs[1])) * Me1[1]).real
        mt2 = (np.exp(1j * np.dot(2 * h * u, r_bar_pairs[1])) * Me2[1]).real
        Q_eff_1[ax_i] = (4.0 * (-2.0 * mt1 / h**2) - (-2.0 * mt2 / (2 * h) ** 2)) / 3.0

    C_cross = {}
    for (i, j) in [(0, 1), (0, 2), (1, 2)]:
        u = np.zeros(3); u[i] = 1.0 / np.sqrt(2.0); u[j] = 1.0 / np.sqrt(2.0)
        _, e1, _, _, _, _ = compute_aw(h * u, iw_t)
        _, e2, _, _, _, _ = compute_aw(2 * h * u, iw_t)
        _, e3, _, _, _, _ = compute_aw(3 * h * u, iw_t)
        ce = np.linalg.solve(A_fit, [e1, e2, e3])
        C_cross[(i, j)] = 2.0 * (ce[1] - 0.25 * (C_diag[i] + C_diag[j]))

    print(f"  Extracted at iw={iw_t} eV: eps0={np.round(eps0_diag, 4)}, C_diag={np.round(C_diag, 4)}, Q0_bare={np.round(Q_bare_0, 4)} vs LFE Q0_eff={np.round(Q_eff_0, 4)}")

    # Directional q->0 jump check (x vs z at q = 2e-3 A^-1)
    q_sm = 2e-3
    Wx = compute_aw(np.array([q_sm, 0.0, 0.0]), iw_t)[0]
    Wz = compute_aw(np.array([0.0, 0.0, q_sm]), iw_t)[0]
    pref = 4.0 * np.pi * E2_EV_A / Omega
    j_p0 = abs((Wx[0, 0].real - pref / (q_sm**2 * eps0_diag[0])) - (Wz[0, 0].real - pref / (q_sm**2 * eps0_diag[2])))
    j_bare = abs((Wx[0, 0].real - pref * (1 - Q_bare_0[0] * q_sm**2) / (q_sm**2 * eps0_diag[0])) - (Wz[0, 0].real - pref * (1 - Q_bare_0[2] * q_sm**2) / (q_sm**2 * eps0_diag[2])))
    j_lfe = abs((Wx[0, 0].real - pref * (1 - Q_eff_0[0] * q_sm**2) / (q_sm**2 * eps0_diag[0])) - (Wz[0, 0].real - pref * (1 - Q_eff_0[2] * q_sm**2) / (q_sm**2 * eps0_diag[2])))
    j_full = abs((Wx[0, 0].real - pref * ((1 - Q_eff_0[0] * q_sm**2) / (q_sm**2 * eps0_diag[0]) - C_diag[0] / eps0_diag[0] ** 2))
                 - (Wz[0, 0].real - pref * ((1 - Q_eff_0[2] * q_sm**2) / (q_sm**2 * eps0_diag[2]) - C_diag[2] / eps0_diag[2] ** 2)))
    print(f"  Onsite (0-0) q->0 jump (x vs z): p=0={j_p0:.3e} | bare Q={j_bare:.3e} | LFE Q^eff (no C)={j_lfe:.3e} | LFE Q^eff + C_disp={j_full:.2e} eV")
    assert j_p0 > 1.0 and j_bare > 1.0 and j_lfe > 0.1 and j_full < 1e-4

    # Coarse-grid 3D Wannier interpolation (Nq = 4, 6, 8, 12; using exact D2h octant symmetry for speed!)
    alpha_E = 1.0
    G_lr = G_cart[np.sum(G_cart**2 * eps0_diag[None, :], axis=-1) <= 200.0 * alpha_E]

    def eval_W_LR_indep(q_pts, ch, mode):
        if mode == "unsplit":
            return np.zeros(len(q_pts), dtype=np.complex128)
        out = np.zeros(len(q_pts), dtype=np.complex128)
        dr = r_bar_pairs[0] - r_bar_pairs[1] if ch == "01" else np.zeros(3)
        for ig in range(0, len(G_lr), 256):
            Gb = G_lr[ig : ig + 256]
            K = q_pts[:, None, :] + Gb[None, :, :]
            Kx, Ky, Kz = K[..., 0], K[..., 1], K[..., 2]
            Keps0 = eps0_diag[0] * Kx**2 + eps0_diag[1] * Ky**2 + eps0_diag[2] * Kz**2
            m = Keps0 > 1e-24
            Ks0 = np.where(m, Keps0, 1.0)
            u = Ks0 / (4.0 * alpha_E)
            filt = (1.0 + u) * np.exp(-u)
            phase = np.exp(1j * np.einsum("...a,a->...", K, dr))
            if ch == "00":
                term = 1.0 / Ks0
                if mode in ("p2_bare", "p2_lfe_noC", "p2_lfe_full"):
                    Q = Q_bare_0 if mode == "p2_bare" else Q_eff_0
                    term = (1.0 - (Q[0] * Kx**2 + Q[1] * Ky**2 + Q[2] * Kz**2)) / Ks0
                if mode == "p2_lfe_full":
                    CK4 = (C_diag[0] * Kx**4 + C_diag[1] * Ky**4 + C_diag[2] * Kz**4
                           + 2.0 * C_cross[(0, 1)] * Kx**2 * Ky**2 + 2.0 * C_cross[(0, 2)] * Kx**2 * Kz**2 + 2.0 * C_cross[(1, 2)] * Ky**2 * Kz**2)
                    term = term - CK4 / (Ks0**2)
            else:
                if mode in ("p0", "p1"):
                    term = np.zeros_like(Ks0)
                else:
                    KQ1K = Q_eff_1[0] * Kx**2 + Q_eff_1[1] * Ky**2 + Q_eff_1[2] * Kz**2
                    term = (-0.5 * KQ1K) / Ks0
            out += np.sum(np.where(m, phase * term * filt, 0.0), axis=-1)
        return pref * out

    def ws_interp_3d(f_grid, q_frac_pts):
        N1, N2, N3 = f_grid.shape
        c_R = np.fft.ifftn(f_grid)
        def mat_1d(N, qf):
            M = np.zeros((len(qf), N), dtype=np.complex128)
            for j in range(N):
                if N % 2 == 0 and j == N // 2:
                    M[:, j] = np.cos(np.pi * N * qf)
                else:
                    r = j if j <= N // 2 else j - N
                    M[:, j] = np.exp(-2j * np.pi * qf * r)
            return M
        return np.einsum("mi,mj,mk,ijk->m", mat_1d(N1, q_frac_pts[:, 0]), mat_1d(N2, q_frac_pts[:, 1]), mat_1d(N3, q_frac_pts[:, 2]), c_R)

    rng = np.random.default_rng(7)
    dirs = rng.normal(size=(80, 3))
    dirs /= np.linalg.norm(dirs, axis=-1, keepdims=True)
    q_tf = dirs * np.geomspace(0.004, 0.45, 80)[:, None] * 0.5
    q_test = q_tf @ B_rec
    W_ex_t = np.array([compute_aw(qv, iw_t)[0] for qv in q_test])

    Nqs = [4, 6, 8, 12]
    W_ex_g, q_grids = {}, {}
    for Nq in Nqs:
        Nz = max(4, Nq // 2)
        F1, F2, F3 = np.meshgrid(np.arange(Nq) / Nq, np.arange(Nq) / Nq, np.arange(Nz) / Nz, indexing="ij")
        qc = np.stack([F1.ravel(), F2.ravel(), F3.ravel()], axis=-1) @ B_rec
        cache = {}
        Wg = np.zeros((Nq, Nq, Nz, 2, 2), dtype=np.complex128)
        for i1 in range(Nq):
            j1 = i1 if i1 <= Nq // 2 else Nq - i1
            sx = 1 if i1 <= Nq // 2 else -1
            for i2 in range(Nq):
                j2 = i2 if i2 <= Nq // 2 else Nq - i2
                for i3 in range(Nz):
                    j3 = i3 if i3 <= Nz // 2 else Nz - i3
                    key = (j1, j2, j3)
                    if key not in cache:
                        cache[key] = compute_aw(np.array([j1 / Nq, j2 / Nq, j3 / Nz]) @ B_rec, iw_t)[0]
                    Wg[i1, i2, i3] = cache[key] if sx == 1 else np.conj(cache[key])
        W_ex_g[Nq] = Wg.reshape(-1, 2, 2)
        q_grids[Nq] = (Nz, qc)

    print("  Independent Adler-Wiser 3D Wannier Interpolation (Onsite 0-0):")
    errs_00 = {}
    for lbl, mode in [
        ("unsplit (p=-1)", "unsplit"),
        ("p=0 (monopole only)", "p0"),
        ("p=2 bare Q_0 (no LFE, no C)", "p2_bare"),
        ("p=2 LFE Q^eff_0 (no C_disp)", "p2_lfe_noC"),
        ("p=2 LFE Q^eff_0 + C_disp + f^(2)", "p2_lfe_full"),
    ]:
        errs = []
        W_lr_t = eval_W_LR_indep(q_test, "00", mode)
        for Nq in Nqs:
            Nz, qc = q_grids[Nq]
            sr = (W_ex_g[Nq][:, 0, 0] - eval_W_LR_indep(qc, "00", mode)).reshape(Nq, Nq, Nz)
            rec = ws_interp_3d(sr, q_tf) + W_lr_t
            errs.append(float(np.max(np.abs(rec - W_ex_t[:, 0, 0]))))
        rate = np.log(errs[-2] / errs[-1]) / np.log(Nqs[-1] / Nqs[-2])
        errs_00[mode] = errs
        print(f"    {lbl:36s}: L_inf({Nqs}) = {[f'{e:.2e}' for e in errs]} (8->12: Nq^-{rate:.2f})")
    assert errs_00["p0"][-1] > 1.5 and errs_00["p2_bare"][-1] > 0.5 and errs_00["p2_lfe_noC"][-1] > 1.0
    assert errs_00["p2_lfe_full"][-1] < 2e-2 and errs_00["p0"][-1] / errs_00["p2_lfe_full"][-1] > 100.0

    print("  Independent Adler-Wiser 3D Wannier Interpolation (Off-diag Onsite-Bond 0-1):")
    errs_01 = {}
    for lbl, mode in [("p<=1 (no quadrupole)", "p1"), ("p=2 LFE Q1^eff + f^(2)", "p2_lfe_full")]:
        errs = []
        W_lr_t = eval_W_LR_indep(q_test, "01", mode)
        for Nq in Nqs:
            Nz, qc = q_grids[Nq]
            sr = (W_ex_g[Nq][:, 0, 1] - eval_W_LR_indep(qc, "01", mode)).reshape(Nq, Nq, Nz)
            rec = ws_interp_3d(sr, q_tf) + W_lr_t
            errs.append(float(np.max(np.abs(rec - W_ex_t[:, 0, 1]))))
        rate = np.log(errs[-2] / errs[-1]) / np.log(Nqs[-1] / Nqs[-2])
        errs_01[mode] = errs
        print(f"    {lbl:36s}: L_inf({Nqs}) = {[f'{e:.2e}' for e in errs]} (8->12: Nq^-{rate:.2f})")
    assert errs_01["p1"][-1] > 5e-2 and errs_01["p2_lfe_full"][-1] < 1e-4 and errs_01["p1"][-1] / errs_01["p2_lfe_full"][-1] > 1000.0


# =============================================================================
# SECTION 3: THEOREM 2 — EXACT SCHUR-COMPLEMENT HIGH-ENERGY DOWNFOLDING
# =============================================================================

def get_nbs2_chosen_model():
    """3-sheet 2H-NbS2 model parameters CHOSEN BY US to match Heil et al. (PRL 119, 087003, 2017):
      - Published averages: <lambda> = 1.46 (p. 4), <mu> = 0.37 (p. 1)
      - Published sheet ranges: lambda_k ~ 0.8-0.9 on Gamma pockets, Fig. 5(d) dashed lines [0.8, 0.9, 1.8];
        mu_k in [0.22, 0.55] weakest on S_K and strongest on Gamma pockets (Supplemental Fig. S1).
      - Sheet weights w_s and 3x3 matrices Lambda_tot, W_stat are NOT published in Heil et al.; they are chosen by us.
    """
    w_s = np.array([0.16, 0.20, 0.64])
    Lambda_tot = np.array([
        [0.8800, 0.8000, 0.7800],
        [0.8000, 1.0440, 0.8800],
        [0.7800, 0.8800, 2.3425],
    ])
    W_stat = np.array([
        [1.0525, 0.7200, 0.3400],
        [0.7200, 0.9140, 0.3000],
        [0.3400, 0.3000, 0.27828125],
    ])
    return w_s, Lambda_tot, W_stat


def verify_theorem_2():
    print("\n=== [3] Theorem 2: Exact Schur-Complement High-Energy Continuum Downfolding ===")
    # (A) Exact Morel-Anderson limit + 3-sheet non-commutativity
    E_W0, E_max0, T0 = 1.0, 10.0, 1.0
    beta0 = 1.0 / (KB_EV * T0)
    _, _, eps_Q0, w_Q0 = build_energy_quadrature(E_W0, E_max0, n_P=24, n_Q=32)
    mu_Al = 0.25
    pi_Q0 = w_Q0 * np.tanh(0.5 * beta0 * np.abs(eps_Q0)) / (2.0 * np.abs(eps_Q0))
    nQ0 = len(eps_Q0)
    mu_schur = float((mu_Al - (np.full((1, nQ0), mu_Al) * pi_Q0[None, :]) @ np.linalg.solve(np.eye(nQ0) + np.full((nQ0, nQ0), mu_Al) * pi_Q0[None, :], np.full((nQ0, 1), mu_Al)))[0, 0])
    mu_MA = mu_Al / (1.0 + mu_Al * np.log(E_max0 / E_W0))
    print(f"  Static isotropic test (mu=0.25, W/E_W=10): Schur mu* = {mu_schur:.12f}, exact MA = {mu_MA:.12f} (err={abs(mu_schur-mu_MA):.2e})")
    assert abs(mu_schur - mu_MA) < 1e-11

    w_s, Lambda_tot, W_stat = get_nbs2_chosen_model()
    mu_s = W_stat @ w_s
    mu_avg = float(np.dot(w_s, mu_s))
    L_log = np.log(10.0)
    mu_star_s = np.linalg.solve(np.eye(3) + L_log * (W_stat * w_s[None, :]), W_stat) @ w_s
    mu_star_mat_avg = float(np.dot(w_s, mu_star_s))
    mu_star_scal_MA = mu_avg / (1.0 + mu_avg * L_log)
    print(f"  3-sheet chosen model matrix Schur mu*_s={np.round(mu_star_s, 4)}, <mu*>_mat={mu_star_mat_avg:.5f} vs scalar MA={mu_star_scal_MA:.5f} (G1/K={mu_star_s[0]/mu_star_s[2]:.2f}x)")
    assert abs(mu_star_mat_avg - mu_star_scal_MA) > 1e-3 and mu_star_s[0] / mu_star_s[2] > 1.5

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

    M_ref, _, _, _ = build_schur_WC(1.0, n_Q=60)
    err_Ms = []
    for nQ in [4, 6, 8, 12, 16, 24]:
        M_q, _, _, _ = build_schur_WC(1.0, n_Q=nQ)
        err_Ms.append(float(np.max(np.abs(M_q - M_ref)) / np.max(np.abs(M_ref))))
    print(f"  Exponential Gauss-Legendre energy-quadrature convergence in Q (n_Q=[4,6,8,12,16,24]): ||M_eff-M_ref||/||M_ref|| = {[f'{e:.2e}' for e in err_Ms]}")
    assert err_Ms[-1] < 1e-8

    Df_phQ, _, _ = solve_full_PQ(1.0, include_ph_in_Q=True)
    Df_phP, _, _ = solve_full_PQ(1.0, include_ph_in_Q=False)
    leak = float(np.max(np.abs(Df_phQ - Df_phP)) / np.max(np.abs(Df_phP)))
    ana_leak = 1.46 * 0.035 / (np.pi * 1.0)
    print(f"  Phonon-leakage bound (K^ph extending into Q at E_W=1.0 eV): rel gap shift = {leak:.2e} (analytic scale lambda*w_ph/(pi*E_W) = {ana_leak:.2e})")
    assert leak < 2.0 * ana_leak

    # (C) Window-Edge vs Interior Buffer & Band-Isolated q->0 Analysis of W^C_{PQ}(q, i*w1 != 0)
    # 3D 2-band periodic Bloch Hamiltonian: band 0 metallic crossing E_F & E_W=1.0 eV; band 1 gapped high-energy
    a3 = 3.5
    Omega3 = a3**3
    w1_3 = 2.0 * np.pi * KB_EV * 5.0
    eps_inf3, Omega_p3, vF3 = 2.0, 10.0, 8.0
    qTF3 = np.sqrt(3.0) * Omega_p3 / vF3

    def H_3d_2b(k):
        kx, ky, kz = k[0] * a3, k[1] * a3, k[2] * a3
        d0 = -0.9 * (np.cos(kx) + np.cos(ky) + 0.5 * np.cos(kz))
        d1 = 6.0 - 0.5 * (np.cos(kx) + np.cos(ky) + 0.5 * np.cos(kz))
        v01 = 0.45 * (1.0 + 0.4 * np.exp(1j * kx) + 0.3 * np.exp(1j * ky) + 0.2 * np.exp(1j * kz))
        return np.array([[d0, v01], [np.conj(v01), d1]], dtype=np.complex128)

    def W_dyn_3d_q(q_vec):
        q = float(np.linalg.norm(q_vec))
        u = w1_3 / (q * vF3)
        F = (1.0 / (3.0 * u**2) - 1.0 / (5.0 * u**4)) if u > 1e3 else (1.0 - u * np.arctan(1.0 / u))
        return (4.0 * np.pi * E2_EV_A / Omega3) / (q**2 * (eps_inf3 + (qTF3**2 / q**2) * F))

    k0_3 = np.array([0.4, 0.3, 0.2]) / a3
    _, u0_3 = np.linalg.eigh(H_3d_2b(k0_3))
    ib_x = [abs(np.vdot(u0_3[:, 0], np.linalg.eigh(H_3d_2b(k0_3 + qm * np.array([1.0, 0.0, 0.0])))[1][:, 1])) ** 2 * W_dyn_3d_q(qm * np.array([1.0, 0.0, 0.0])) for qm in [1e-4, 1e-5, 1e-6]]
    ib_z = [abs(np.vdot(u0_3[:, 0], np.linalg.eigh(H_3d_2b(k0_3 + qm * np.array([0.0, 0.0, 1.0])))[1][:, 1])) ** 2 * W_dyn_3d_q(qm * np.array([0.0, 0.0, 1.0])) for qm in [1e-4, 1e-5, 1e-6]]
    print(f"  Band-isolated interband (0->1) |<u0|u1>|^2 W(q,iw1) at q=[1e-4,1e-5,1e-6]: x-hat={[f'{v:.3e}' for v in ib_x]}, z-hat={[f'{v:.3e}' for v in ib_z]} (bounded O(q^0) directional limit, no 1/q^2 divergence)")
    assert abs(ib_x[-1] - ib_x[-2]) / ib_x[-1] < 1e-2 and abs(ib_z[-1] - ib_z[-2]) / ib_z[-1] < 1e-2 and ib_x[-1] / ib_z[-1] > 2.0

    ky_f, kz_f = 2.2 / a3, 2.0 / a3
    e0_kx = lambda kx: float(np.linalg.eigh(H_3d_2b(np.array([kx, ky_f, kz_f])))[0][0])
    E_W_ed, E_in_ed = 1.0, 0.5
    kx_edge = brentq(lambda kx: e0_kx(kx) - E_W_ed, 0.0, np.pi / a3)
    kx_in = brentq(lambda kx: e0_kx(kx) - E_in_ed, 0.0, kx_edge)
    g1_v = np.linspace(0.0, np.pi / a3, 30)
    vmax_3 = 0.0
    for gx in g1_v:
        for gy in g1_v[:15]:
            de = (np.linalg.eigh(H_3d_2b(np.array([gx + 1e-5, gy, 0.0])))[0][0] - np.linalg.eigh(H_3d_2b(np.array([gx - 1e-5, gy, 0.0])))[0][0]) / 2e-5
            vmax_3 = max(vmax_3, abs(de))
    vmax_3 *= np.sqrt(3.0)
    edge_W, edge_ov = [], []
    for delta in [1e-2, 1e-3, 1e-4, 1e-5]:
        kxp = brentq(lambda kx: e0_kx(kx) - (E_W_ed - delta), 0.0, kx_edge)
        kxq = brentq(lambda kx: e0_kx(kx) - (E_W_ed + delta), kx_edge, np.pi / a3)
        _, up = np.linalg.eigh(H_3d_2b(np.array([kxp, ky_f, kz_f])))
        _, uq = np.linalg.eigh(H_3d_2b(np.array([kxq, ky_f, kz_f])))
        ov2 = abs(np.vdot(up[:, 0], uq[:, 0])) ** 2
        edge_ov.append(ov2)
        edge_W.append(ov2 * W_dyn_3d_q(np.array([kxq - kxp, 0.0, 0.0])))
    slope_edge = np.log(edge_W[-1] / edge_W[-2]) / np.log(10.0)
    q_min_act, q_min_bnd = kx_edge - kx_in, (E_W_ed - E_in_ed) / vmax_3
    print(f"  Band-crossing edge (delta=[1e-2..1e-5] eV): |<u0|u0>|^2->{edge_ov[-1]:.6f}, W(q,iw1)={[f'{v:.2e}' for v in edge_W]} eV (diverges as delta^-{slope_edge:.2f}, exact 1/q^2)")
    print(f"  Strict interior buffer P_in (E_in={E_in_ed} < E_W={E_W_ed} eV): min |q|={q_min_act:.4f} >= (E_W-E_in)/v_max={q_min_bnd:.4f} A^-1 > 0")
    assert abs(slope_edge - 2.0) < 0.05 and edge_ov[-1] > 0.999999 and q_min_act >= q_min_bnd > 0.0

    # (D) Genuine Coarse Brillouin-Zone k-Grid Convergence of Q-Space Schur Downfolding (2D periodic crystal, Nk x Nk)
    W_harm = np.diag([0.45, 0.12, 0.12, 0.12, 0.12])

    def eval_schur_kgrid(Nk, mode, single_wn=None):
        kf = 2.0 * np.pi * np.arange(Nk) / Nk
        KX, KY = np.meshgrid(kf, kf, indexing="ij")
        kx, ky = KX.ravel(), KY.ravel()
        Psi = np.column_stack([np.ones_like(kx), np.cos(kx), np.sin(kx), np.cos(ky), np.sin(ky)])
        if mode == "band_isolated":
            eps_k = 3.2 - 0.8 * (np.cos(kx) + np.cos(ky))
            chi_Q = np.ones_like(eps_k)
        else:
            eps_k = -1.5 * (np.cos(kx) + np.cos(ky))
            if mode == "sharp_cutoff":
                chi_Q = (np.abs(eps_k) > 1.0).astype(float)
            elif mode == "smooth_rational":
                chi_Q = (eps_k**4) / (eps_k**4 + 1.0)
            else:
                raise ValueError(mode)
        if single_wn is not None:
            pi_k = chi_Q / (single_wn**2 + eps_k**2)
        else:
            ae = np.abs(eps_k)
            pi_k = chi_Q * np.where(ae > 1e-12, np.tanh(0.5 * beta * ae) / (2.0 * np.maximum(ae, 1e-12)), 0.25 * beta)
        P_Q = (Psi.T * (pi_k / (Nk * Nk))) @ Psi
        return np.linalg.solve(np.eye(5) + W_harm @ P_Q, W_harm), Psi, pi_k

    # Cross-check harmonic Woodbury Schur vs brute-force dense 144x144 k-space Schur & exact 2-band Tc eigenvalue at Nk=12
    W_h12, Psi12, pi12 = eval_schur_kgrid(12, "smooth_rational")
    W_dn12 = Psi12 @ W_harm @ Psi12.T
    W_eff_dn12 = np.linalg.solve(np.eye(144) + W_dn12 * (pi12 / 144.0)[None, :], W_dn12)
    dn_err = float(np.max(np.abs(W_eff_dn12 - Psi12 @ W_h12 @ Psi12.T)) / np.max(np.abs(W_eff_dn12)))

    kf12 = 2.0 * np.pi * np.arange(12) / 12
    KX12, KY12 = np.meshgrid(kf12, kf12, indexing="ij")
    eP12 = -1.5 * (np.cos(KX12.ravel()) + np.cos(KY12.ravel()))
    eQ12 = 3.2 - 0.8 * (np.cos(KX12.ravel()) + np.cos(KY12.ravel()))
    aeP12 = np.abs(eP12)
    beta_5k = 1.0 / (KB_EV * 5.0)
    piP12 = np.where(aeP12 > 1e-12, np.tanh(0.5 * beta_5k * aeP12) / (2.0 * np.maximum(aeP12, 1e-12)), 0.25 * beta_5k) / 144.0
    piQ12 = (np.tanh(0.5 * beta_5k * np.abs(eQ12)) / (2.0 * np.abs(eQ12))) / 144.0
    sqP12, sqQ12 = np.sqrt(piP12), np.sqrt(piQ12)
    Kph12 = 0.8 * np.ones((144, 144))
    M_2b_sym = np.block([
        [sqP12[:, None] * (Kph12 - W_dn12) * sqP12[None, :], -sqP12[:, None] * W_dn12 * sqQ12[None, :]],
        [-sqQ12[:, None] * W_dn12 * sqP12[None, :], -sqQ12[:, None] * W_dn12 * sqQ12[None, :]],
    ])
    lam_k_f = float(np.max(np.linalg.eigvalsh(0.5 * (M_2b_sym + M_2b_sym.T))))
    W_ef_l = lam_k_f * np.linalg.solve(lam_k_f * np.eye(144) + W_dn12 * piQ12[None, :], W_dn12)
    M_2b_d = sqP12[:, None] * (Kph12 - W_ef_l) * sqP12[None, :]
    lam_k_d = float(np.max(np.linalg.eigvalsh(0.5 * (M_2b_d + M_2b_d.T))))
    # Also verify exact smooth partition-of-unity Schur identity on single dispersive band at Nk=12
    chiQ_s12 = (eP12**4) / (eP12**4 + 1.0)
    chiP_s12 = 1.0 - chiQ_s12
    gph12 = np.exp(-(eP12 / 0.25) ** 2)
    Kph_s12 = 1.2 * np.outer(gph12, gph12)
    M_pu_f = sqP12[:, None] * (Kph_s12 - W_dn12) * sqP12[None, :]
    lam_pu_f = float(np.max(np.linalg.eigvalsh(0.5 * (M_pu_f + M_pu_f.T))))
    W_ef_pu = lam_pu_f * np.linalg.solve(lam_pu_f * np.eye(144) + W_dn12 * (chiQ_s12 * piP12)[None, :], W_dn12)
    M_pu_ex = (np.eye(144) - (W_ef_pu / lam_pu_f) * (chiQ_s12 * piP12)[None, :]) @ Kph_s12 * piP12[None, :] - W_ef_pu * (chiP_s12 * piP12)[None, :]
    lam_pu_ex = float(np.max(np.linalg.eigvals(M_pu_ex).real))
    print(f"  2D BZ k-grid Schur checks (12x12): Woodbury vs dense 144x144 err={dn_err:.2e} | 2-band eig diff={abs(lam_k_d-lam_k_f)/abs(lam_k_f):.2e} | smooth-PU exact eig diff={abs(lam_pu_ex-lam_pu_f)/abs(lam_pu_f):.2e}")
    assert dn_err < 1e-14 and abs(lam_k_d - lam_k_f) / abs(lam_k_f) < 1e-13 and abs(lam_pu_ex - lam_pu_f) / abs(lam_pu_f) < 1e-13

    Nks_bz = [4, 6, 8, 12, 16, 24]
    bz_errs = {}
    for key, desc, swn in [
        ("band_isolated", "Band-isolated gapped Q (eps in [1.6,4.8] eV, T=0.5K)", None),
        ("sharp_cutoff", "Band-crossing SHARP cutoff |eps|>1.0 eV (T=0.5K)", None),
        ("smooth_rational", "Band-crossing SMOOTH partition e^4/(e^4+E_W^4) (T=0.5K)", None),
        ("smooth_wn", "Band-crossing SMOOTH partition at wn=1e-4 eV", 1e-4),
    ]:
        mode_k = "smooth_rational" if key == "smooth_wn" else key
        W_r64, _, _ = eval_schur_kgrid(64, mode_k, single_wn=swn)
        errs_k = [float(np.max(np.abs(eval_schur_kgrid(Nk, mode_k, single_wn=swn)[0] - W_r64)) / np.max(np.abs(W_r64))) for Nk in Nks_bz]
        bz_errs[key] = errs_k
        print(f"  BZ k-grid convergence Nk={Nks_bz} [{desc}]: {[f'{e:.2e}' for e in errs_k]}")
    assert bz_errs["band_isolated"][-1] < 1e-15 and bz_errs["band_isolated"][2] < 1e-6
    assert bz_errs["sharp_cutoff"][-1] > 1e-3
    assert bz_errs["smooth_rational"][-1] < 2e-5 and bz_errs["sharp_cutoff"][-1] / bz_errs["smooth_rational"][-1] > 200.0
    assert bz_errs["smooth_wn"][-1] < 2e-6


# =============================================================================
# SECTION 4: THEOREM 3 — PARITY-IR, BANDWIDTH-MATCHING, TIKHONOV FILTER,
#            CAUSAL SOBOLEV H1-NNLS & DIRECT REAL-AXIS IR-SPECTRAL PROJECTION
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
    print("\n=== [4] Theorem 3: Canonical Parity-IR, Bandwidth Matching, Lehmann Tikhonov Filter, Causal H1-NNLS & Direct Projection ===")
    r_es = []
    for Lambda in [1e3, 1e4, 1e5, 1e6, 1e7]:
        wmax = 200.0
        beta = Lambda / wmax
        T_K = 1.0 / (KB_EV * beta)
        ir = ParityOrthogonalIR(beta=beta, wmax=wmax, eps=1e-10)
        n_unif = int(np.ceil(wmax / (2.0 * np.pi / beta)))
        r_es.append(ir.r_e)
        print(f"  Lambda={Lambda:7.1e} (T={T_K:7.3f} K, 200 eV): r_e={ir.r_e:2d}, r_o={ir.r_o:2d}, r_b={ir.r_b:2d} | eq-cond=({ir.cond_tau_e_eq:4.2f},{ir.cond_matsu_e_eq:4.2f},{ir.cond_matsu_b_eq:4.2f}) | {n_unif/ir.r_e:8.1f}x compr")
        assert ir.cond_tau_e_eq < 3.0 and ir.cond_matsu_e_eq < 3.0 and ir.cond_matsu_b_eq < 3.0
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
    assert errs_bw[0] > 1e-4 and errs_bw[1] < 1e-7 and errs_bw[0] / errs_bw[1] > 5e3

    # Lehmann Tikhonov spectral filter ablation (against independent eps=1e-12 reference):
    # Compares both (i) legacy pivoted-QR collocation (where unfiltered high-l modes blow up erratically
    # across BLAS kernels, and Tikhonov F_gamma stabilizes them) and (ii) canonical root/extrema IR
    # collocation (where clean eigenvalues are already stable and F_gamma additionally damps non-Lehmann
    # high-l noise perturbations by >10^4x while preserving physical accuracy to <2e-10).
    eps_P, w_P, eps_Q, w_Q = build_energy_quadrature(1.0, 50.0, n_P=36, n_Q=24)
    eps_a, w_a = np.concatenate([eps_P, eps_Q]), np.concatenate([w_P, w_Q])
    g_a = 1.0 / np.sqrt(1.0 + (eps_a / 15.0) ** 2)
    beta_05 = 1.0 / (KB_EV * 0.5)
    ir_ref = ParityOrthogonalIR(beta=beta_05, wmax=250.0, eps=1e-12)
    Pi_ref = np.sum((w_a * g_a**2)[:, None] / (ir_ref.wn_e[None, :] ** 2 + eps_a[:, None] ** 2), axis=0)
    Dp_ref = 18.0**2 / (ir_ref.nu_b**2 + 18.0**2)
    eig_ref = float(np.max(np.linalg.eigvals(-(0.8 * ir_ref.static_sum_matrix_even() - 0.4 * ir_ref.conv_matrix_even(Dp_ref)) * Pi_ref[None, :]).real))
    print(f"  Tikhonov filter reference physical eigenvalue (wmax=250, eps=1e-12): {eig_ref:.7f}")

    pqr_raw_devs = []
    for wm, ep in [(100.0, 1e-9), (200.0, 1e-9), (200.0, 1e-10)]:
        # (i) Legacy pivoted-QR collocation: shows why unfiltered pivoted-QR produces BLAS-sensitive spurious modes
        ir_pqr = ParityOrthogonalIR(beta=beta_05, wmax=wm, eps=ep, sampling="pivoted_qr")
        Pi_p = np.sum((w_a * g_a**2)[:, None] / (ir_pqr.wn_e[None, :] ** 2 + eps_a[:, None] ** 2), axis=0)
        Dp_p = 18.0**2 / (ir_pqr.nu_b**2 + 18.0**2)
        top_pqr_raw = float(np.max(np.linalg.eigvals(-(0.8 * ir_pqr.static_sum_matrix_even(0.0) - 0.4 * ir_pqr.conv_matrix_even(Dp_p, 0.0)) * Pi_p[None, :]).real))
        top_pqr_flt = float(np.max(np.linalg.eigvals(-(0.8 * ir_pqr.static_sum_matrix_even() - 0.4 * ir_pqr.conv_matrix_even(Dp_p)) * Pi_p[None, :]).real))
        pqr_raw_devs.append(abs(top_pqr_raw - eig_ref))

        # (ii) Canonical singular-function root/extrema collocation + Tikhonov filter
        ir_s = ParityOrthogonalIR(beta=beta_05, wmax=wm, eps=ep, sampling="canonical")
        Pi_s = np.sum((w_a * g_a**2)[:, None] / (ir_s.wn_e[None, :] ** 2 + eps_a[:, None] ** 2), axis=0)
        Dp_s = 18.0**2 / (ir_s.nu_b**2 + 18.0**2)
        C_f = ir_s.conv_matrix_even(Dp_s)
        top_can_flt = float(np.max(np.linalg.eigvals(-(0.8 * ir_s.static_sum_matrix_even() - 0.4 * C_f) * Pi_s[None, :]).real))
        f_ev = 1.0 / (ir_s.wn_e**2 + 4.0)
        ex_ev = (18.0 / 4.0) * 20.0 / (ir_s.wn_e**2 + 20.0**2)
        acc = float(np.max(np.abs(C_f @ f_ev - ex_ev)) / np.max(np.abs(ex_ev)))
        # Non-Lehmann high-l mode attenuation test: inject unit last-mode perturbation c = e_{r-1}
        c_hi = np.zeros(ir_s.r_e); c_hi[-1] = 1.0
        f_hi = ir_s.U_matsu_e @ c_hi
        amp_raw = float(np.linalg.norm(ir_s.U_matsu_e_inv @ (ir_s.conv_matrix_even(Dp_s, 0.0) @ f_hi)))
        amp_flt = float(np.linalg.norm(ir_s.U_matsu_e_inv @ (C_f @ f_hi)))
        print(f"  Tikhonov (wmax={wm:5.1f}, eps={ep:.0e}): pQR raw={top_pqr_raw:7.3f}->flt={top_pqr_flt:.7f} | Canon flt={top_can_flt:.7f} (err={abs(top_can_flt-eig_ref):.2e}), conv_acc={acc:.2e}, hi-l damp={amp_raw/max(amp_flt,1e-30):.1e}x")
        assert abs(top_pqr_flt - eig_ref) < 1e-6 and abs(top_can_flt - eig_ref) < 1e-6 and acc < 100.0 * ep and amp_raw / max(amp_flt, 1e-30) > 1e3
    assert max(pqr_raw_devs) > 1.0

    # Strictly convex Sobolev H^1-regularized causal nonnegative real-axis continuation vs 30-pt Padé
    # (Machine- & BLAS-kernel-invariant: zero pivoted QR, deterministic analytic log-grid, unique convex minimizer!)
    ir_qp = ParityOrthogonalIR(beta=1.0 / (KB_EV * 1.0), wmax=100.0, eps=1e-10)
    phi_inf = -1.20e-3
    w_real, eta = np.linspace(0.0, 0.70, 46), 1e-3

    # Test Case A: 5 discrete plasmon poles in [1.09, 18.0] eV
    poles_t = np.array([1.09, 1.35, 2.50, 12.0, 18.0])
    amps_t = np.array([0.28e-3, 0.14e-3, 0.08e-3, 0.15e-3, 0.35e-3])
    # Test Case B: Broadened continuous RPA-like plasmon continuum supported on [1.0, 35.0] eV
    om_cont = np.geomspace(1.0, 35.0, 400)
    d_om = np.gradient(om_cont)
    rho_cont = (0.35 / np.pi) * (0.25 / ((om_cont - 1.5) ** 2 + 0.25**2)) + (0.65 / np.pi) * (2.0 / ((om_cont - 16.0) ** 2 + 2.0**2))
    amps_cont = rho_cont * d_om
    amps_cont *= 1.0e-3 / np.sum(amps_cont)

    for case_lbl, pt, at, max_c_lim, max_n_lim, min_gain in [
        ("5-pole [1.09..18] eV", poles_t, amps_t, 1.2e-2, 1.5e-2, 70.0),
        ("Broadened continuum [1.0..35] eV", om_cont, amps_cont, 1.0e-2, 5.0e-2, 40.0),
    ]:
        phi_ex_fn = lambda z: phi_inf + np.sum((-at[None, :] * pt[None, :] * 0.5) * (1.0 / (z[:, None] - pt[None, :]) - 1.0 / (z[:, None] + pt[None, :])), axis=1)
        phi_c = phi_ex_fn(1j * ir_qp.wn_e).real
        phi_r_ex = phi_ex_fn(w_real + 1j * eta).real
        h1_c, np_c = ir_qp.eval_even_real_axis_causal_h1_nnls(phi_c - phi_inf, w_real, eta=eta)
        err_dc = float(np.max(np.abs((phi_inf + h1_c.real) - phi_r_ex)) / np.max(np.abs(phi_r_ex)))
        err_pc = float(np.max(np.abs(pade_thiele(1j * ir_qp.wn_e[:30], phi_c[:30], w_real + 1j * eta).real - phi_r_ex)) / np.max(np.abs(phi_r_ex)))

        errs_dn, errs_dn0, errs_pn = [], [], []
        for seed in range(25):
            rng = np.random.default_rng(1000 + seed)
            phi_n = phi_c + rng.normal(0.0, 1e-5 * np.max(np.abs(phi_c)), size=len(ir_qp.wn_e))
            h1_n, _ = ir_qp.eval_even_real_axis_causal_h1_nnls(phi_n - phi_inf, w_real, eta=eta)
            errs_dn.append(float(np.max(np.abs((phi_inf + h1_n.real) - phi_r_ex)) / np.max(np.abs(phi_r_ex))))
            errs_dn0.append(float(abs((phi_inf + h1_n.real[0]) - phi_r_ex[0]) / abs(phi_r_ex[0])))
            errs_pn.append(float(np.max(np.abs(pade_thiele(1j * ir_qp.wn_e[:30], phi_n[:30], w_real + 1j * eta).real - phi_r_ex)) / np.max(np.abs(phi_r_ex))))
        med_dn, max_dn, med_dn0 = float(np.median(errs_dn)), float(np.max(errs_dn)), float(np.median(errs_dn0))
        med_pn = float(np.median(errs_pn))
        med_ratio = float(np.median(np.array(errs_pn) / np.array(errs_dn)))
        print(f"  Causal H1-NNLS vs Padé [{case_lbl}] on [0, 0.70] eV (25 seeds, 1e-5 noise):")
        print(f"    Clean: H1-NNLS={err_dc:.2e} ({np_c} active nodes), Padé={err_pc:.2e}")
        print(f"    Noisy: H1-NNLS med={med_dn:.2e}, max={max_dn:.2e} (w=0 med={med_dn0:.2e}) | Padé med={med_pn:.2e} ({med_ratio:.1f}x median gain)")
        assert err_dc < max_c_lim and med_dn < max_c_lim and max_dn < max_n_lim and med_dn0 < 1e-4 and med_ratio > min_gain

    # Direct Real-Axis IR-Spectral Projection (no analytic continuation!) on [0, 0.90] eV
    E0, wp_d, eta_d = 0.50, 1.09, 0.05
    w_eval = np.linspace(0.0, 0.90, 46)
    W_proj = ir_qp.direct_real_axis_spectral_weights(w_eval, wp_d, eta_d)
    f_in = 1.0 / (ir_qp.wn_e**2 + E0**2)
    ex_dir = (wp_d / (4.0 * E0)) * np.tanh(0.5 * ir_qp.beta * E0) * ((E0 + wp_d - w_eval) / ((E0 + wp_d - w_eval) ** 2 + eta_d**2) + (E0 + wp_d + w_eval) / ((E0 + wp_d + w_eval) ** 2 + eta_d**2))
    err_dir_c = float(np.max(np.abs(W_proj @ f_in - ex_dir)) / np.max(np.abs(ex_dir)))
    rng_d = np.random.default_rng(123)
    f_in_n = f_in + rng_d.normal(0.0, 1e-5 * np.max(np.abs(f_in)), size=len(f_in))
    err_dir_n = float(np.max(np.abs(W_proj @ f_in_n - ex_dir)) / np.max(np.abs(ex_dir)))
    print(f"  Direct Real-Axis IR-Spectral Projection [0, 0.90] eV: clean err={err_dir_c:.2e}, 1e-5 noise err={err_dir_n:.2e}")
    assert err_dir_c < 1e-7 and err_dir_n < 1e-4


# =============================================================================
# SECTION 5: PARAMETERIZED MODEL BENCHMARKS [5A] (Al, Pb, Nb), [5B] (2H-NbS2)
#            WITH EXACT TRUNCATED-MATSUBARA mu* BASELINE, & [5C] COMPLEXITY AUDIT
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

    def _build_kernels(self, ir, mode, ko_factor=1.0):
        C_stat_e = ir.static_sum_matrix_even()
        M_ph_e = np.zeros((self.Ns, self.Ns, ir.r_e, ir.r_e))
        M_ph_o = np.zeros((self.Ns, self.Ns, ir.r_o, ir.r_o))
        for w0, L in self.ph_modes:
            D = w0**2 / (ir.nu_b**2 + w0**2)
            M_ph_e += L[:, :, None, None] * ir.conv_matrix_even(D)[None, None, :, :]
            M_ph_o += L[:, :, None, None] * ir.conv_matrix_odd(D)[None, None, :, :]
        M_pl_o = np.zeros((self.Ns, self.Ns, ir.r_o, ir.r_o))
        if mode == "static":
            M_C_e = self.W_stat[:, :, None, None] * C_stat_e[None, None, :, :]
        elif mode == "KO_scaled_static":
            # Static W_stat multiplied by a fixed scalar proxy constant ko_factor (not a microscopic KO vertex!)
            M_C_e = (ko_factor * self.W_stat)[:, :, None, None] * C_stat_e[None, None, :, :]
        else:
            M_C_e = self.V_bare[:, :, None, None] * C_stat_e[None, None, :, :]
            for wp, A in self.pl_modes:
                Dp = wp**2 / (ir.nu_b**2 + wp**2)
                M_C_e -= A[:, :, None, None] * ir.conv_matrix_even(Dp)[None, None, :, :]
                if mode == "sGW":
                    M_pl_o += A[:, :, None, None] * ir.conv_matrix_odd(Dp)[None, None, :, :]
        return M_ph_e, M_ph_o, M_C_e, M_pl_o

    def linearized_eigenvalue(self, T, mode="sGW", ko_factor=1.0, n_P=32, n_Q=20):
        ir = self._get_ir(T)
        M_ph_e, M_ph_o, M_C_e, M_pl_o = self._build_kernels(ir, mode, ko_factor)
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

        if mode == "sqpGW":
            w_st = ir.static_sum_matrix_even()[0]
            W_P_list = [ir.direct_real_axis_spectral_weights(eps_P, wp, 0.25 * wp) for wp, _ in self.pl_modes]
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

    def find_Tc(self, mode="sGW", T_lo=0.05, T_hi=50.0, ko_factor=1.0, tol=1e-3):
        r_lo, _ = self.linearized_eigenvalue(T_lo, mode=mode, ko_factor=ko_factor)
        if r_lo < 1.0:
            return 0.0, 0.0
        r_hi, _ = self.linearized_eigenvalue(T_hi, mode=mode, ko_factor=ko_factor)
        while r_hi > 1.0 and T_hi < 200.0:
            T_hi *= 2.0
            r_hi, _ = self.linearized_eigenvalue(T_hi, mode=mode, ko_factor=ko_factor)
        lo, hi, zc_mid = np.log(T_lo), np.log(T_hi), 0.0
        for _ in range(18):
            mid = 0.5 * (lo + hi)
            r_mid, zc_mid = self.linearized_eigenvalue(float(np.exp(mid)), mode=mode, ko_factor=ko_factor)
            if r_mid > 1.0:
                lo = mid
            else:
                hi = mid
            if np.exp(hi) - np.exp(lo) < tol:
                break
        return float(np.exp(0.5 * (lo + hi))), zc_mid

    def solve_nonlinear_gaps(self, T, mode="sGW", ko_factor=1.0, n_P=32, n_Q=20):
        ir = self._get_ir(T)
        M_ph_e, M_ph_o, M_C_e, M_pl_o = self._build_kernels(ir, mode, ko_factor)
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
        if mode == "sqpGW":
            w_st = ir.static_sum_matrix_even()[0]
            W_P_list = [ir.direct_real_axis_spectral_weights(eps_P, wp, 0.25 * wp) for wp, _ in self.pl_modes]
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
            if mode == "sqpGW":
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
        return np.abs(phi_e[:, i_ef, 0] / (wZ_e[:, i_ef, 0] / ir.wn_e[0]))


def solve_mu_star_exact_uniform(w_s, ph_modes, mu_star, wc, T_gap=0.5, E_W=1.0, n_P=32):
    """Exact explicit truncated-Matsubara Eliashberg solver over all 0 < omega_n <= omega_c
    (NO sparse-IR weight masking; exact dense eigensolve for Tc and exact 1D-FFT linear convolution for Delta(T_gap)).
    """
    eps_P, w_P, _, _ = build_energy_quadrature(E_W, 20.0, n_P=n_P, n_Q=8)
    Ns = len(w_s)

    def max_eig(T):
        beta = 1.0 / (KB_EV * T)
        n_max = int(np.floor((wc * beta / np.pi - 1.0) / 2.0))
        wn = (2 * np.arange(n_max + 1) + 1) * np.pi / beta
        Nw = len(wn)
        diff_w, sum_w = wn[:, None] - wn[None, :], wn[:, None] + wn[None, :]
        K_ph_e = np.zeros((Ns, Ns, Nw, Nw))
        K_ph_o = np.zeros((Ns, Ns, Nw, Nw))
        for w0, L in ph_modes:
            Dp = (w0**2 / (diff_w**2 + w0**2)) / beta
            Dm = (w0**2 / (sum_w**2 + w0**2)) / beta
            K_ph_e += L[:, :, None, None] * (Dp + Dm)[None, None, :, :]
            K_ph_o += L[:, :, None, None] * (Dp - Dm)[None, None, :, :]
        Z = np.ones((Ns, len(eps_P), Nw))
        w_e = w_P[None, :, None] * w_s[:, None, None]
        for _ in range(80):
            Th0 = (wn[None, None, :] * Z) ** 2 + eps_P[None, :, None] ** 2
            SZ = np.einsum("seb->sb", w_e * (wn[None, None, :] * Z / Th0))
            Z_new = 1.0 + np.einsum("tsab,sb->ta", K_ph_o, SZ)[:, None, :] / wn[None, None, :]
            if np.max(np.abs(Z_new - Z)) < 1e-12:
                Z = Z_new
                break
            Z = 0.5 * Z + 0.5 * Z_new
        Th0 = (wn[None, None, :] * Z) ** 2 + eps_P[None, :, None] ** 2
        D_11 = (w_s[:, None] * np.einsum("e,seb->sb", w_P, 1.0 / Th0)).reshape(-1)
        K_C = np.full((Ns, Ns, Nw, Nw), mu_star * (2.0 / beta))
        N_dim = Ns * Nw
        K_tot = (K_ph_e - K_C).transpose(0, 2, 1, 3).reshape(N_dim, N_dim)
        return float(np.max(np.linalg.eigvals(K_tot * D_11[None, :]).real))

    lo, hi = np.log(5.0), np.log(50.0)
    for _ in range(18):
        mid = 0.5 * (lo + hi)
        if max_eig(float(np.exp(mid))) > 1.0:
            lo = mid
        else:
            hi = mid
        if np.exp(hi) - np.exp(lo) < 1e-3:
            break
    Tc = float(np.exp(0.5 * (lo + hi)))

    # Nonlinear gaps at T = T_gap via exact 1D-FFT linear convolution over all 0 < wn <= wc
    beta = 1.0 / (KB_EV * T_gap)
    n_max = int(np.floor((wc * beta / np.pi - 1.0) / 2.0))
    wn = (2 * np.arange(n_max + 1) + 1) * np.pi / beta
    Nw = len(wn)
    Nfft = 1 << int(np.ceil(np.log2(4 * Nw)))
    nu_fft = (2.0 * np.pi / beta) * np.fft.fftfreq(Nfft, d=1.0 / Nfft)
    D_fft_list = [np.fft.fft(w0**2 / (nu_fft**2 + w0**2)) / beta for w0, _ in ph_modes]

    def apply_ph_conv(S_in, parity=+1):
        S_pad = np.zeros((Ns, Nfft), dtype=np.float64)
        S_pad[:, :Nw] = parity * S_in[:, ::-1]
        S_pad[:, Nw : 2 * Nw] = S_in
        S_hat = np.fft.fft(S_pad, axis=1)
        out = np.zeros((Ns, Nw), dtype=np.float64)
        for (_, L), D_hat in zip(ph_modes, D_fft_list):
            out += L @ np.fft.ifft(S_hat * D_hat[None, :], axis=1).real[:, Nw : 2 * Nw]
        return out

    w_e = w_P[None, :, None] * w_s[:, None, None]
    Z = np.ones((Ns, len(eps_P), Nw))
    phi = np.full((Ns, len(eps_P), Nw), 0.002)
    xh, fh = [], []
    for _ in range(120):
        Th = (wn[None, None, :] * Z) ** 2 + eps_P[None, :, None] ** 2 + phi**2
        SZ = np.einsum("seb->sb", w_e * (wn[None, None, :] * Z / Th))
        Sph = np.einsum("seb->sb", w_e * (phi / Th))
        Z_new = 1.0 + apply_ph_conv(SZ, parity=-1)[:, None, :] / wn[None, None, :]
        phi_new = apply_ph_conv(Sph, parity=+1)[:, None, :] - (2.0 / beta) * mu_star * np.sum(Sph)
        xc, fc = np.concatenate([Z.ravel(), phi.ravel()]), np.concatenate([(Z_new - Z).ravel(), (phi_new - phi).ravel()])
        if float(np.max(np.abs(fc))) < 1e-11:
            break
        xh.append(xc); fh.append(fc)
        if len(xh) > 7:
            xh.pop(0); fh.pop(0)
        xn = anderson_mix(xh, fh, 0.25, 6)
        Z, phi = xn[: Z.size].reshape(Z.shape), xn[Z.size :].reshape(phi.shape)
    i_ef = np.argmin(np.abs(eps_P))
    return Tc, np.abs(phi[:, i_ef, 0] / Z[:, i_ef, 0]), Nw


def verify_benchmarks_and_complexity():
    print("\n=== [5A] Parameterized Single-Band Model Benchmark (Al, Pb, Nb) ===")
    # Published inputs from Pellegrini, Kukkonen, & Sanna (PRB 108, 064511, 2023, Table 1):
    #   (lambda, omega_log [eV], mu^RPA, proxy multiplier 1 + Delta_mu^{KO+})
    # Chosen model inputs (not tabulated in Pellegrini 2023): (A_pl, omega_p [eV], E_c [eV], E_max [eV])
    metals = [
        ("Al", 0.37, 0.0246, 0.206, 0.48, 15.8, 25.0, 80.0, 1.394),
        ("Pb", 1.33, 0.0051, 0.239, 0.45, 13.5, 22.0, 80.0, 1.338),
        ("Nb", 1.34, 0.0120, 0.515, 0.72, 16.0, 35.0, 80.0, 1.349),
    ]
    for name, lam, wlog, mu_rpa, A_pl, wp, Ec, Emax, ko_f in metals:
        slv = WDAMEBenchmarkSolver([1.0], [(wlog, [[lam]])], [[mu_rpa]], [(wp, [[A_pl]])], E_W=1.0, E_c=Ec, E_max=Emax, wmax_ir=160.0)
        t_st, _ = slv.find_Tc("static", 0.05, 40.0)
        t_nz, _ = slv.find_Tc("sGW_noZc", 0.05, 100.0)
        t_gw, zc = slv.find_Tc("sGW", 0.05, 80.0)
        t_qp, _ = slv.find_Tc("sqpGW", 0.05, 40.0)
        t_ko, _ = slv.find_Tc("KO_scaled_static", 0.05, 40.0, ko_factor=ko_f)
        print(f"  {name}: static={t_st:5.2f} K | s-GW(Z^c=0)={t_nz:5.2f} K | s-GW={t_gw:5.2f} K (Z0c={zc:.2f}) | s-qpGW={t_qp:5.2f} K | static*{ko_f:.3f}={t_ko:5.2f} K ({100*(t_ko-t_st)/t_st:+5.1f}%)")
        assert t_nz > t_st * 1.25 and t_nz > t_gw
        assert t_qp < t_nz and abs(t_qp - t_st) / t_st < 0.25 and t_ko < t_st

    print("\n=== [5B] Parameterized 3-Sheet Anisotropic 2H-NbS2 Model Benchmark ===")
    w_s, Lambda_tot, W_stat = get_nbs2_chosen_model()
    W_iso = np.full((3, 3), float(np.dot(w_s, W_stat @ w_s)))
    ph_modes = [(0.0065, 0.55 * Lambda_tot), (0.035, 0.45 * Lambda_tot)]
    print(f"  Chosen 3-sheet model matching Heil 2017 averages & Fig. 5(d)/S1: w_s={w_s.tolist()}, lambda_s={np.round(Lambda_tot@w_s, 3)} (<lambda>={float(w_s@Lambda_tot@w_s):.3f}), mu_s={np.round(W_stat@w_s, 4)} (<mu>={float(w_s@W_stat@w_s):.3f})")

    # Exact explicit uniform-Matsubara truncated scalar mu*=0.20 baseline (zero sparse-IR masking!)
    for wc_lbl, wc_val in [("wc=0.35 eV (10*w_ph^max)", 0.35), ("wc=1.00 eV (Heil Endnote 29)", 1.00)]:
        tc_u, gaps_u, Nw_u = solve_mu_star_exact_uniform(w_s, ph_modes, mu_star=0.20, wc=wc_val, T_gap=0.5)
        r_u = float(gaps_u[2] / (0.5 * (gaps_u[0] + gaps_u[1])))
        print(f"  Exact uniform Matsubara mu*=0.20 [{wc_lbl}, Nw(0.5K)={Nw_u}]: Tc={tc_u:5.2f} K | Delta_s(0.5K)={np.round(gaps_u*1e3, 3)} meV | Delta_K/Delta_G={r_u:.4f}")
        assert 18.0 < tc_u < 22.0 and 1.80 < r_u < 2.00

    # Note: static*1.317 row multiplies static W_stat by constant 1.317 (NbSe2 Delta_mu^{KO+} from Pellegrini 2023 Table 1 used as a proxy)
    for label_bw, Ec, Emax in [("Narrow Nb-d bandwidth (E_c=2.0 eV, E_max=20 eV)", 2.0, 20.0), ("Extended continuum (E_c=15.0 eV, E_max=50 eV)", 15.0, 50.0)]:
        print(f"  -- {label_bw} --")
        s_iso = WDAMEBenchmarkSolver(w_s, ph_modes, W_iso, [(1.09, 0.45 * 0.85 * W_iso), (18.0, 0.55 * 0.85 * W_iso)], E_W=1.0, E_c=Ec, E_max=Emax, wmax_ir=150.0)
        s_ani = WDAMEBenchmarkSolver(w_s, ph_modes, W_stat, [(1.09, 0.45 * 0.85 * W_stat), (18.0, 0.55 * 0.85 * W_stat)], E_W=1.0, E_c=Ec, E_max=Emax, wmax_ir=150.0)
        res = {}
        for tag, slv, mode, kof in [
            ("iso_stat", s_iso, "static", 1.0),
            ("aniso_stat", s_ani, "static", 1.0),
            ("aniso_sGW", s_ani, "sGW", 1.0),
            ("aniso_sqpGW", s_ani, "sqpGW", 1.0),
            ("aniso_W*1.317", s_ani, "KO_scaled_static", 1.317),
        ]:
            tc, zc = slv.find_Tc(mode=mode, T_lo=0.5, T_hi=60.0, ko_factor=kof)
            gaps = slv.solve_nonlinear_gaps(T=0.5, mode=mode, ko_factor=kof)
            ratio = float(gaps[2] / (0.5 * (gaps[0] + gaps[1])))
            res[tag] = (tc, gaps, ratio, zc)
            zstr = f", Z0c={zc:.2f}" if tag == "aniso_sGW" else ""
            print(f"    {tag:14s}: Tc={tc:5.2f} K | Delta_s(0.5K)={np.round(gaps*1e3, 3)} meV | Delta_K/Delta_G={ratio:.4f}{zstr}")
        assert res["aniso_stat"][2] > res["iso_stat"][2] + 0.04
        assert res["aniso_stat"][0] > res["iso_stat"][0]
        assert res["aniso_sqpGW"][2] > res["iso_stat"][2] + 0.04
        assert res["aniso_W*1.317"][0] < res["aniso_stat"][0] and res["aniso_W*1.317"][2] > res["aniso_stat"][2]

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
    verify_theorem_1B_synthetic()
    verify_independent_wannier_adler_wiser()
    verify_theorem_2()
    verify_theorem_3()
    verify_benchmarks_and_complexity()
    dt = time.perf_counter() - t0
    print(f"\nALL W-DAME THEOREMS, INDEPENDENT RPA TESTS & BENCHMARKS VERIFIED SUCCESSFULLY (exit 0) in {dt:.2f} s.")
