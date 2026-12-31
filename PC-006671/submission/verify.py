#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-006671 (PC-6671, Revision Round 2):
  Relative roles of phonon-mediated and plasmon-mediated pairing in
  superconducting few-layer and moire graphene.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Reproduces and verifies every theorem, analytical identity, benchmark,
exact energy-dependent Re phi^C(|eps|) s-qpGW calculation (with pure-Matsubara
+ Vidberg-Serene Pade cross-checks), faithful arXiv:2610.18286 SM Sec. 7
intervalley mu* calculation, parametric (lambda_tot, omega_ph) sweep, and
quantitative table reported in SOLUTION.md and CHANGES.md.
Exits 0 iff all assertions pass with zero warnings under `python3 -W error`.
"""

import os
import time
for _env_var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_env_var, "1")
import numpy as np
from scipy.linalg import eigvals, eigvalsh, eigh
from scipy.optimize import brentq

# Physical constants (eV, nm, K)
kB = 8.617333262e-5                 # eV/K
e2_2pi = 2.0 * np.pi * 1.4399645    # 2*pi*e^2 = 9.04756 eV*nm (vacuum)
hbar_vs = 0.6582119569 * 0.02       # v_s = 2e6 cm/s -> hbar*v_s = 0.013164 eV*nm
g0_ac = 0.474                       # eV*nm^2 (Chou et al. 2106.13231 / 2204.09811)
a_gr_rlg = 0.246                    # nm
q_KKp = 4.0 * np.pi / (3.0 * a_gr_rlg)  # |K - K'| = 17.0276 nm^-1

# Rhombohedral graphene SWMcC parameters (Ghazaryan 2109.00011 / Chou 2106.13231, 2204.09811)
v0_r = (np.sqrt(3.0) / 2.0) * a_gr_rlg * 3.1
v3_r = (np.sqrt(3.0) / 2.0) * a_gr_rlg * (-0.29)
v4_r = (np.sqrt(3.0) / 2.0) * a_gr_rlg * (-0.141)
g1_r, g2_r, dlt_r, D2_r = 0.38, -0.015, -0.0105, -0.0023


# ==============================================================================
# SHARED ANALYTIC KERNELS & VIDBERG-SERENE PADE UTILITIES
# ==============================================================================
def int_ST_zeroT_exact(z, a, b, Om):
    """
    Exact closed-form zero-T integral over eps' in [a, b] (0 < a < b):
      int_a^b (de' / (2*e')) * [ 1/(e' + Om - z) + 1/(e' + Om + z) ]
    Uses split logs ln(num) - ln(den) to guarantee zero branch-cut jumps for Im(z) > 0.
    """
    d_m = Om - z
    d_p = Om + z
    ln_ba = np.log(b / a)
    t_m = (ln_ba - (np.log(b + d_m) - np.log(a + d_m))) / (2.0 * d_m)
    t_p = (ln_ba - (np.log(b + d_p) - np.log(a + d_p))) / (2.0 * d_p)
    return t_m + t_p


def pade_coeffs(z, u):
    """Vidberg-Serene Pade continued-fraction coefficients."""
    n = len(z)
    g = np.zeros((n, n), dtype=np.complex128)
    g[0, :] = u
    for p in range(1, n):
        for j in range(p, n):
            denom = (z[j] - z[p - 1]) * g[p - 1, j]
            g[p, j] = 0.0 if abs(denom) < 1e-30 else (g[p - 1, p - 1] - g[p - 1, j]) / denom
    return np.diag(g)


def pade_eval(z_eval, z, a):
    """Evaluate Vidberg-Serene Pade approximant via forward recurrence."""
    n = len(z)
    A0 = np.zeros_like(z_eval, dtype=np.complex128)
    A1 = np.full_like(z_eval, a[0], dtype=np.complex128)
    B0 = np.ones_like(z_eval, dtype=np.complex128)
    B1 = np.ones_like(z_eval, dtype=np.complex128)
    for p in range(1, n):
        c = a[p] * (z_eval - z[p - 1])
        A0, A1 = A1, A1 + c * A0
        B0, B1 = B1, B1 + c * B0
    return A1 / B1


def build_P_real(w_r, w_q, is_odd=False):
    """Linear interpolation matrices (Re, Im) onto shifted real frequencies w_q."""
    Nw_r = len(w_r)
    P_rr = np.zeros((Nw_r, Nw_r))
    P_ii = np.zeros((Nw_r, Nw_r))
    for j, wv in enumerate(w_q):
        aq = abs(wv)
        if aq > w_r[-1]:
            continue
        idx = int(np.clip(np.searchsorted(w_r, aq) - 1, 0, Nw_r - 2))
        fr = float(np.clip((aq - w_r[idx]) / (w_r[idx + 1] - w_r[idx]), 0.0, 1.0))
        if wv >= 0:
            sr, si = 1.0, 1.0
        else:
            sr, si = (-1.0, 1.0) if is_odd else (1.0, -1.0)
        P_rr[j, idx] += sr * (1.0 - fr)
        P_rr[j, idx + 1] += sr * fr
        P_ii[j, idx] += si * (1.0 - fr)
        P_ii[j, idx + 1] += si * fr
    return P_rr, P_ii


def build_wprime_grid(E_fl, w_ph, w_max, eta_ph):
    """Fine positive w' grid resolving 0 (down to 0.1*eta_ph), E_fl, w_ph, up to w_max."""
    pts = [0.0, np.geomspace(max(1e-7, 0.1 * eta_ph), 1e-4, 20)]
    e1 = min(E_fl, w_ph)
    e2 = max(E_fl, w_ph)
    if 0.92 * e1 > 1.2e-4:
        pts.append(np.geomspace(1e-4, 0.92 * e1, 20))
    pts.append(np.linspace(0.92 * e1, 1.08 * e1, 11))
    if e2 > 1.15 * e1:
        pts.append(np.geomspace(1.08 * e1, 0.92 * e2, 14))
    pts.append(np.linspace(max(1.08 * e1, 0.92 * e2), 1.12 * e2, 11))
    pts.append(np.geomspace(1.12 * e2, max(2.5 * e2, 1.5 * e2), 14))
    if w_max > 2.5 * e2:
        pts.append(np.geomspace(2.5 * e2, w_max, 30))
    w_pos = np.unique(np.concatenate([np.atleast_1d(p) for p in pts]))
    return w_pos[w_pos <= w_max + 1e-12]


# ==============================================================================
# MODULE 1: EXACT REAL-AXIS s-qpGW IDENTITIES, ANTI-ADIABATIC PURE-PLASMON
#           THEOREM, 2605.21700 20x-DOS BENCHMARK (const vs Re phi^C), &
#           SCREENING-INVERSION THEOREM
# ==============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: EXACT REAL-AXIS s-qpGW, ANTI-ADIABATIC THEOREM & 2605.21700 BENCHMARK")
    print("=" * 78)

    # 1A. Machine-precision verification of finite-T continuation kernels S_T, R_T
    #     and exact zero-T bin-integrated int_ST_zeroT_exact.
    T_chk, Ep_chk, Om_chk = 0.02, 0.35, 0.55

    def S_T_exact(z, Ep, Om, T):
        fE = 1.0 / (np.exp(Ep / T) + 1.0)
        nB = 1.0 / (np.exp(Om / T) - 1.0)
        A, B = 1.0 - fE + nB, fE + nB
        return (1.0 / (2.0 * Ep)) * (
            2.0 * (Ep + Om) * A / ((Ep + Om)**2 - z**2)
            + 2.0 * (Ep - Om) * B / ((Ep - Om)**2 - z**2)
        )

    def R_T_exact(z, Ep, Om, T):
        fE = 1.0 / (np.exp(Ep / T) + 1.0)
        nB = 1.0 / (np.exp(Om / T) - 1.0)
        A, B = 1.0 - fE + nB, fE + nB
        return A / ((Ep + Om)**2 - z**2) + B / ((Ep - Om)**2 - z**2)

    N_sum = 120000
    np_idx = np.arange(-N_sum, N_sum)
    wp_arr = (2 * np_idx + 1) * np.pi * T_chk
    w_test = np.array([(2 * n + 1) * np.pi * T_chk for n in range(12)])
    S_mat = np.array([
        T_chk * np.sum((1.0 / (wp_arr**2 + Ep_chk**2)) * (2.0 * Om_chk / ((wn - wp_arr)**2 + Om_chk**2)))
        for wn in w_test
    ])
    R_mat = np.array([
        (T_chk / wn) * np.sum((wp_arr / (wp_arr**2 + Ep_chk**2)) * (2.0 * Om_chk / ((wn - wp_arr)**2 + Om_chk**2)))
        for wn in w_test
    ])
    err_S_imag = np.max(np.abs(S_mat - np.real(S_T_exact(1j * w_test, Ep_chk, Om_chk, T_chk))))
    err_R_imag = np.max(np.abs(R_mat - np.real(R_T_exact(1j * w_test, Ep_chk, Om_chk, T_chk))))

    z_in = 1j * w_test[:4]
    z2_in = z_in**2
    a_S = pade_coeffs(z2_in, S_T_exact(z_in, Ep_chk, Om_chk, T_chk))
    a_R = pade_coeffs(z2_in, R_T_exact(z_in, Ep_chk, Om_chk, T_chk))
    z_real = np.linspace(0.05, 1.20, 20) + 0.05j
    err_S_pade = np.max(np.abs(pade_eval(z_real**2, z2_in, a_S) - S_T_exact(z_real, Ep_chk, Om_chk, T_chk)))
    err_R_pade = np.max(np.abs(pade_eval(z_real**2, z2_in, a_R) - R_T_exact(z_real, Ep_chk, Om_chk, T_chk)))

    # Verify exact zero-T bin integral int_ST_zeroT_exact against 200-pt Gauss-Legendre
    gx, gw = np.polynomial.legendre.leggauss(200)
    ea_t, eb_t, Om_t = 0.02, 0.08, 0.035
    ep_gl = 0.5 * (ea_t + eb_t) + 0.5 * (eb_t - ea_t) * gx
    w_gl = 0.5 * (eb_t - ea_t) * gw
    z_t = np.array([0.005 + 1e-4j, 0.055 + 0.002j, 0.120 + 0.005j])
    st_num = np.array([np.sum(w_gl * (1.0 / (2.0 * ep_gl)) * (1.0 / (ep_gl + Om_t - zv) + 1.0 / (ep_gl + Om_t + zv))) for zv in z_t])
    st_an = int_ST_zeroT_exact(z_t, ea_t, eb_t, Om_t)
    err_bin = np.max(np.abs(st_num - st_an))
    print(f"  [1A] Exact continuation checks: imag err S={err_S_imag:.2e}, R={err_R_imag:.2e}; "
          f"Pade err S={err_S_pade:.2e}, R={err_R_pade:.2e}; zero-T bin err={err_bin:.2e}")
    assert err_S_imag < 1e-12 and err_R_imag < 1e-12
    assert err_S_pade < 1e-11 and err_R_pade < 1e-11 and err_bin < 1e-9

    # 1B. Peng et al. (2309.14767) Lorentzian plasmon model: adiabatic vs anti-adiabatic
    def eval_lorentzian_plasmon(mu_val, alpha_val, Om_val, T_val=0.01):
        Nm = 200
        w = (2 * np.arange(Nm) + 1) * np.pi * T_val
        dm, sm = np.abs(w[:, None] - w[None, :]), w[:, None] + w[None, :]
        K_d = mu_val * (1.0 - alpha_val * Om_val**2 / (Om_val**2 + dm**2))
        K_s = mu_val * (1.0 - alpha_val * Om_val**2 / (Om_val**2 + sm**2))
        K_p, K_m = K_d + K_s, K_d - K_s
        I_E0 = (2.0 / w) * np.arctan(1.0 / w)
        Z_m = 1.0 - (T_val / w) * (K_m @ (w * I_E0))
        I_EZ = (2.0 / (Z_m * w)) * np.arctan(1.0 / (Z_m * w))
        ev_noZ = np.max(np.real(eigvals(-T_val * K_p * I_E0[None, :])))
        ev_Z = np.max(np.real(eigvals(-T_val * K_p * I_EZ[None, :])))

        Ne = 120
        u_max = np.arcsinh(1.0 / T_val); du = u_max / Ne; u = (np.arange(Ne) + 0.5) * du
        eps, deps = T_val * np.sinh(u), T_val * np.cosh(u) * du
        th = np.tanh(eps / (2.0 * T_val))
        x = Om_val / (2.0 * T_val); cth = 1.0 if x > 30.0 else 1.0 / np.tanh(x)
        A, B = 0.5 * (th + cth), 0.5 * (cth - th)
        z2 = (eps + 0.02j)**2; Ep_p, Ep_m = eps + Om_val, eps - Om_val; wp = mu_val * alpha_val
        S_dyn = (wp * Om_val) * np.real(
            A[None, :] * 2.0 * Ep_p[None, :] / (Ep_p[None, :]**2 - z2[:, None])
            + B[None, :] * 2.0 * Ep_m[None, :] / (Ep_m[None, :]**2 - z2[:, None])
        ) / (2.0 * eps[None, :])
        ReZC = (wp * Om_val) * np.real(
            A[None, :] / (Ep_p[None, :]**2 - z2[:, None])
            + B[None, :] / (Ep_m[None, :]**2 - z2[:, None])
        ) @ deps
        M1 = -(mu_val * (th / eps)[None, :] - S_dyn) * deps[None, :]
        M2 = M1 / (1.0 + ReZC)[:, None]
        return ev_noZ, ev_Z, np.max(np.real(eigvals(M1))), np.max(np.real(eigvals(M2)))

    print("\n  [1B] Peng (2309.14767) Lorentzian Plasmon Model (mu=2.0, E_cut=E_F=1, T/E_F=0.01):")
    print("       alpha  Om/EF | s-GW(noZ)  s-GW(Z) |  qpGW-i   qpGW-ii | ratio s-GW(Z)/qpGW-ii")
    res_lor = {}
    for alpha_v in [0.70, 0.85]:
        for Om_v in [0.2, 0.5, 1.0, 1.5, 2.5]:
            e0, eZ, q1, q2 = eval_lorentzian_plasmon(2.0, alpha_v, Om_v, T_val=0.01)
            res_lor[(alpha_v, Om_v)] = (e0, eZ, q1, q2)
            print(f"        {alpha_v:4.2f}   {Om_v:4.1f} |   {e0:7.4f}  {eZ:7.4f} | {q1:7.4f}   {q2:7.4f} | {eZ / max(q2, 1e-12):10.1f}x")
    assert abs(res_lor[(0.70, 0.2)][0] - res_lor[(0.70, 0.2)][2]) / res_lor[(0.70, 0.2)][0] < 0.10
    assert abs(res_lor[(0.70, 0.2)][1] - res_lor[(0.70, 0.2)][3]) / res_lor[(0.70, 0.2)][1] < 0.10
    assert res_lor[(0.85, 1.5)][1] > 0.65 and res_lor[(0.85, 1.5)][2] < 0.01 and res_lor[(0.85, 1.5)][3] < 0.005
    assert res_lor[(0.85, 2.5)][1] / res_lor[(0.85, 2.5)][3] > 2000.0

    # 1C. 20x-DOS monolayer graphene benchmark (arXiv:2605.21700 Figs. 6 & 7):
    #     Direct comparison of s-GW_static, previous const-phi^C(0) approx, AND
    #     exact energy-dependent Re phi^C(|eps|) in continuous real-axis HDS +
    #     single-pole Om0/E_win regime scan (Point 1 target iv).
    n_gr = 0.95; kF_gr = np.sqrt(np.pi * n_gr); hvF_gr = 0.65; EF_gr = hvF_gr * kF_gr
    D0_gr = 2.0 * EF_gr / (np.pi * hvF_gr**2); NF_1 = D0_gr / 4.0

    def neg_Pi_hds(q, nu):
        x = q / kF_gr; y = nu / EF_gr; r = np.sqrt(x**2 + y**2); t = (2.0 + 1j * y) / x
        s = np.sqrt(1.0 - t) * np.sqrt(1.0 + t); asin_t = -1j * np.log(1j * t + s)
        return D0_gr * (1.0 + (x**2 / (4.0 * r)) * (0.5 * np.pi - np.real(t * s + asin_t)))

    def Pi_hds_retarded(q, z_om):
        x = q / kF_gr; y = (-1j * z_om) / EF_gr; r = np.sqrt(x**2 + y**2)
        t_p, t_m = (2.0 + 1j * y) / x, (2.0 - 1j * y) / x
        def G_fn(t):
            s = np.sqrt(1.0 - t + 0j) * np.sqrt(1.0 + t + 0j)
            return t * s - 1j * np.log(1j * t + s)
        return -D0_gr * (1.0 + (x**2 / (4.0 * r)) * (0.5 * np.pi - 0.5 * (G_fn(t_p) + G_fn(t_m))))

    # Verify exact real-axis HDS continuation against imaginary axis + Fig. 1a plasmon at q=0.1 nm^-1
    nu_chk = np.geomspace(1e-3, 10.0, 20)
    err_hds_im = np.max(np.abs(-Pi_hds_retarded(0.5 * kF_gr, 1j * nu_chk) - neg_Pi_hds(0.5 * kF_gr, nu_chk)))
    w_pl_scan = np.linspace(0.05, 1.5, 400)
    eps_01 = 1.0 - (e2_2pi / 0.1) * Pi_hds_retarded(0.1, w_pl_scan + 0.005j)
    w_pl_01 = w_pl_scan[np.argmax(-np.imag(1.0 / eps_01))]
    assert err_hds_im < 1e-12 and 0.50 < w_pl_01 < 0.65

    a_gr = 0.2455; A_BZ = 8.0 * np.pi**2 / (np.sqrt(3.0) * a_gr**2)
    q_min_cell = np.sqrt(A_BZ / (120.0 * 120.0 * np.pi))
    n_k, n_th = 12, 80; k1 = (EF_gr + np.linspace(-0.5, 0.5, n_k)) / hvF_gr
    th_arr = np.linspace(0.5 * np.pi / n_th, np.pi - 0.5 * np.pi / n_th, n_th)
    q_list, w_list = [], []; w_tot = 0.0
    for ka in k1:
        for kb in k1:
            q_ab = np.sqrt(ka**2 + kb**2 - 2.0 * ka * kb * np.cos(th_arr))
            ff = 0.5 * (1.0 + np.cos(th_arr)); mask = q_ab > q_min_cell
            w_ab = (ka / kF_gr) * (kb / kF_gr) / (n_k * n_k * n_th); w_tot += n_th * w_ab
            q_list.append(q_ab[mask]); w_list.append(w_ab * ff[mask])
    q_arr = np.concatenate(q_list); w_arr = np.concatenate(w_list) / w_tot
    q_edges = np.linspace(q_min_cell, np.max(q_arr) + 1e-6, 41)
    q_c = 0.5 * (q_edges[:-1] + q_edges[1:]); w_c = np.zeros(40)
    np.add.at(w_c, np.clip(np.digitize(q_arr, q_edges) - 1, 0, 39), w_arr)
    v_c = e2_2pi / q_c

    def mu_C_gr(nu_a, v_sc=1.0):
        nu_a = np.atleast_1d(np.abs(nu_a))
        vc = v_sc * v_c
        Pi_i = neg_Pi_hds(q_c[:, None], np.maximum(nu_a[None, :], 1e-12))
        return NF_1 * np.sum(w_c[:, None] * (vc[:, None] / (1.0 + vc[:, None] * Pi_i)), axis=0)

    mu_stat_1x = mu_C_gr(0.0)[0]; mu_bare_1x = NF_1 * np.sum(w_c * v_c)
    ph_modes = [(0.025, 0.007), (0.168, 0.033), (0.195, 0.025)]
    T_10 = 10.0 * kB; E_win = 0.50
    Nm_g = 200; wm_g = (2 * np.arange(Nm_g) + 1) * np.pi * T_10
    dm_g, sm_g = wm_g[:, None] - wm_g[None, :], wm_g[:, None] + wm_g[None, :]
    Lp_g = np.zeros((Nm_g, Nm_g)); Lm_g = np.zeros((Nm_g, Nm_g))
    for w0, l0 in ph_modes:
        Lp_g += (20.0 * l0) * (w0**2 / (dm_g**2 + w0**2) + w0**2 / (sm_g**2 + w0**2))
        Lm_g += (20.0 * l0) * (w0**2 / (dm_g**2 + w0**2) - w0**2 / (sm_g**2 + w0**2))

    def solve_gap_20x(mu_eff_val):
        Z, phi = np.ones(Nm_g), np.full(Nm_g, 0.03)
        for _ in range(180):
            D = np.sqrt((wm_g * Z)**2 + phi**2)
            wt = (2.0 * T_10 / D) * np.arctan(E_win / D)
            Z_new = 1.0 + (1.0 / wm_g) * (Lm_g @ (wm_g * Z * wt))
            phi_new = (Lp_g - 2.0 * mu_eff_val) @ (phi * wt)
            if np.max(np.abs(phi_new - phi)) < 1e-8:
                Z, phi = Z_new, phi_new; break
            Z = 0.6 * Z_new + 0.4 * Z; phi = 0.6 * phi_new + 0.4 * phi
        return (phi[0] / Z[0]) * 1e3

    D_mu01, D_mu02, D_mu031 = solve_gap_20x(0.10), solve_gap_20x(0.20), solve_gap_20x(0.31)
    w_max_g = wm_g[-1] + np.pi * T_10; w_tail_g = np.geomspace(w_max_g, 25.0, 120)

    def solve_const_20x(is_dynamic, v_sc=1.0):
        mu_st_20 = 20.0 * mu_C_gr(0.0, v_sc)[0]
        mu_wm = (20.0 * mu_C_gr(wm_g, v_sc)) if is_dynamic else np.full_like(wm_g, mu_st_20)
        mu_tl = (20.0 * mu_C_gr(w_tail_g, v_sc)) if is_dynamic else np.full_like(w_tail_g, mu_st_20)
        I_hi = (2.0 / np.pi) * np.sum(mu_tl * (np.arctan(E_win / w_tail_g) / w_tail_g) * np.gradient(w_tail_g))
        Z, phi_ph, phi_C = np.ones(Nm_g), np.full(Nm_g, 0.03), -0.01
        for _ in range(250):
            phi_tot = phi_ph + phi_C; D = np.sqrt((wm_g * Z)**2 + phi_tot**2)
            wt = (2.0 * T_10 / D) * np.arctan(E_win / D)
            Z_new = 1.0 + (1.0 / wm_g) * (Lm_g @ (wm_g * Z * wt))
            phi_ph_new = Lp_g @ (phi_tot * wt)
            phi_C_new = -np.sum(2.0 * mu_wm * wt * phi_ph_new) / (1.0 + I_hi + np.sum(2.0 * mu_wm * wt))
            if np.max(np.abs(phi_ph_new - phi_ph)) < 1e-8 and abs(phi_C_new - phi_C) < 1e-8:
                Z, phi_ph, phi_C = Z_new, phi_ph_new, phi_C_new; break
            Z = 0.6 * Z_new + 0.4 * Z; phi_ph = 0.6 * phi_ph_new + 0.4 * phi_ph; phi_C = 0.6 * phi_C_new + 0.4 * phi_C
        return ((phi_ph[0] + phi_C) / Z[0]) * 1e3

    D_stat_20 = solve_const_20x(False, 1.0)
    D_qp_const_20 = solve_const_20x(True, 1.0)
    D_stat_2pz = solve_const_20x(False, 0.52)
    w_q20 = np.geomspace(0.168, 25.0, 160)
    I_qp_20 = (2.0 / np.pi) * np.sum(20.0 * mu_C_gr(w_q20) * (np.arctan(E_win / w_q20) / w_q20) * np.gradient(w_q20))
    mu_star_const_20 = (20.0 * mu_stat_1x) / (1.0 + I_qp_20)

    # Exact continuous-spectrum real-axis Re phi^C(|eps|) linearized eigenvalue at T=10 K
    # using grouped Matsubara frequencies up to 20 eV AND exact zero-leakage MSC residue!
    Om_edges = np.concatenate([[0.005], np.geomspace(0.01, 2.0, 75), np.geomspace(2.05, 40.0, 40)])
    Om_lo, Om_hi = Om_edges[:-1], Om_edges[1:]; Om_c = 0.5 * (Om_lo + Om_hi); dOm = Om_hi - Om_lo
    eta_Om = np.maximum(0.005, 0.02 * Om_c); n_om = len(Om_c)
    m_ex_g = np.arange(80); w_ex_g = (2 * m_ex_g + 1) * np.pi * T_10
    m_max_g = int(20.0 / (2.0 * np.pi * T_10))
    ed_g = np.unique(np.round(np.geomspace(80, m_max_g, 80)).astype(int))
    wg_g, mg_g = [], []
    for a, b in zip(ed_g[:-1], ed_g[1:]):
        if b > a:
            wg_g.append((2 * (0.5 * (a + b - 1)) + 1) * np.pi * T_10); mg_g.append(float(b - a))
    wm_l = np.concatenate([w_ex_g, wg_g]); mult_l = np.concatenate([np.ones(len(m_ex_g)), mg_g]); Nm_l = len(wm_l)
    dm_l, sm_l = wm_l[:, None] - wm_l[None, :], wm_l[:, None] + wm_l[None, :]
    Lp_l = np.zeros((Nm_l, Nm_l)); Lm_l = np.zeros((Nm_l, Nm_l))
    for w0, l0 in ph_modes:
        Lp_l += (20.0 * l0) * (w0**2 / (dm_l**2 + w0**2) + w0**2 / (sm_l**2 + w0**2))
        Lm_l += (20.0 * l0) * (w0**2 / (dm_l**2 + w0**2) - w0**2 / (sm_l**2 + w0**2))
    Z_n = np.ones(Nm_l)
    for _ in range(30):
        wt_n = mult_l * (2.0 * T_10 / (wm_l * Z_n)) * np.arctan(E_win / (wm_l * Z_n))
        Z_n = 1.0 + (1.0 / wm_l) * (Lm_l @ (wm_l * Z_n * wt_n))
    wZ_g = wm_l * Z_n
    E_edges_g = np.concatenate([[0.0], np.geomspace(0.01, E_win, 18)])
    E_lo_g, E_hi_g = E_edges_g[:-1], E_edges_g[1:]; eps_g = 0.5 * (E_lo_g + E_hi_g); eps_g[0] = 0.0; nb_g = len(E_lo_g)
    da_Z_g = (np.arctan(E_hi_g[None, :] / wZ_g[:, None]) - np.arctan(E_lo_g[None, :] / wZ_g[:, None])) / wZ_g[:, None]
    da_0_g = (np.arctan(E_hi_g[None, :] / wm_l[:, None]) - np.arctan(E_lo_g[None, :] / wm_l[:, None])) / wm_l[:, None]
    dda_Z_g = da_Z_g - da_0_g; t_mult_l = 2.0 * T_10 * mult_l
    wt_ph_g = mult_l * (2.0 * T_10 / wZ_g) * np.arctan(E_win / wZ_g)
    A_pp_g = Lp_l * wt_ph_g[None, :]; A_pC_g = Lp_l @ (t_mult_l[:, None] * da_Z_g)
    Ne0 = 32; um0 = np.arcsinh(E_hi_g[0] / T_10); du0 = um0 / Ne0; u0 = (np.arange(Ne0) + 0.5) * du0
    e0_g = T_10 * np.sinh(u0); de0_g = T_10 * np.cosh(u0) * du0; th0_g = np.tanh(e0_g / (2.0 * T_10))
    int_th_g = np.sum(de0_g * th0_g / e0_g); ln_ba_g = np.log(E_hi_g[1:] / E_lo_g[1:])
    da_s_g = np.sum(da_Z_g, axis=1)

    # Prebuild exact zero-leakage real-axis MSC phonon auxiliary operator L_r_g for 3-mode ph_modes
    w_cut_g = min(0.8 * E_hi_g[0] / max(Z_n[0], 1.0), 0.5 * 0.025)
    eta_ph_g = min(0.02 * 0.025, 0.01 * w_cut_g)
    w_rg = np.unique(np.concatenate([[0.0], np.geomspace(max(1e-7, 0.1 * eta_ph_g), 0.01, 25),
                                     np.geomspace(0.01, 0.15, 25), np.linspace(0.15, 0.22, 20),
                                     np.geomspace(0.22, 0.55, 25), np.geomspace(0.55, 2.5, 25)]))
    Nw_rg = len(w_rg); z_rg = w_rg + 1j * eta_ph_g
    def f_real_g(x): return 1.0 / (np.exp(np.clip(x / T_10, -200.0, 200.0)) + 1.0)
    def bin_int_real_g(za):
        ze = za[:, None]
        return (0.5 / ze) * ((np.log(E_hi_g[None, :] - ze) - np.log(E_lo_g[None, :] - ze))
                             - (np.log(E_hi_g[None, :] + ze) - np.log(E_lo_g[None, :] + ze)))
    zZ_mat_g = z_rg.copy(); gZ_mg = 2.0 * np.arctan(E_win / wZ_g); mode_Pg = []
    for w0, l0 in ph_modes:
        l_eff = 20.0 * l0
        Km_rg = 1.0 / (w0**2 - (z_rg[:, None] - 1j * wm_l[None, :])**2) - 1.0 / (w0**2 - (z_rg[:, None] + 1j * wm_l[None, :])**2)
        Kp_rg = 1.0 / (w0**2 - (z_rg[:, None] - 1j * wm_l[None, :])**2) + 1.0 / (w0**2 - (z_rg[:, None] + 1j * wm_l[None, :])**2)
        zZ_mat_g += T_10 * l_eff * w0**2 * (Km_rg @ (1j * mult_l * gZ_mg))
        nB0 = 0.0 if w0 / T_10 > 200.0 else 1.0 / (np.exp(w0 / T_10) - 1.0)
        fm0 = 0.5 * l_eff * w0 * (nB0 + f_real_g(w0 - w_rg)); fp0 = 0.5 * l_eff * w0 * (nB0 + f_real_g(w0 + w_rg))
        Pm_rro, Pm_iio = build_P_real(w_rg, w_rg - w0, True); Pp_rro, Pp_iio = build_P_real(w_rg, w_rg + w0, True)
        Pm_rr, Pm_ii = build_P_real(w_rg, w_rg - w0, False); Pp_rr, Pp_ii = build_P_real(w_rg, w_rg + w0, False)
        mode_Pg.append((w0, l_eff, Kp_rg, fm0, fp0, Pm_rro, Pm_iio, Pp_rro, Pp_iio, Pm_rr, Pm_ii, Pp_rr, Pp_ii))
    zZ_rg = zZ_mat_g.copy()
    for _ in range(30):
        gZ_rg = 2.0 * zZ_rg * np.sum(bin_int_real_g(zZ_rg), axis=1); zZ_ng = zZ_mat_g.copy()
        for (w0, l_eff, Kp_rg, fm0, fp0, Pm_rro, Pm_iio, Pp_rro, Pp_iio, *_) in mode_Pg:
            zZ_ng += fm0 * (Pm_rro @ np.real(gZ_rg) + 1j * (Pm_iio @ np.imag(gZ_rg))) + fp0 * (Pp_rro @ np.real(gZ_rg) + 1j * (Pp_iio @ np.imag(gZ_rg)))
        if np.max(np.abs(zZ_ng - zZ_rg)) < 1e-7: zZ_rg = zZ_ng; break
        zZ_rg = 0.3 * zZ_ng + 0.7 * zZ_rg
    bin_Z_rg = bin_int_real_g(zZ_rg); bin_0_rg = bin_int_real_g(z_rg); g_fl_rg = 2.0 * np.sum(bin_Z_rg, axis=1)
    gr_g, gi_g = np.real(g_fl_rg), np.imag(g_fl_rg)
    W_rrg = np.zeros((Nw_rg, Nw_rg)); W_iig = np.zeros((Nw_rg, Nw_rg))
    C_rpg = np.zeros((Nw_rg, Nm_l), dtype=np.complex128); C_rCg = np.zeros((Nw_rg, nb_g), dtype=np.complex128)
    for (w0, l_eff, Kp_rg, fm0, fp0, _, _, _, _, Pm_rr, Pm_ii, Pp_rr, Pp_ii) in mode_Pg:
        W_rrg += fm0[:, None] * Pm_rr + fp0[:, None] * Pp_rr; W_iig += fm0[:, None] * Pm_ii + fp0[:, None] * Pp_ii
        C_rpg += l_eff * w0**2 * Kp_rg * wt_ph_g[None, :]; C_rCg += (l_eff * w0**2 * Kp_rg) @ (t_mult_l[:, None] * da_Z_g)
    M_rpg = np.vstack([np.real(C_rpg), np.imag(C_rpg)])
    M_rrg = np.zeros((2 * Nw_rg, 2 * Nw_rg))
    M_rrg[:Nw_rg, :Nw_rg] = W_rrg * gr_g[None, :]; M_rrg[:Nw_rg, Nw_rg:] = -W_rrg * gi_g[None, :]
    M_rrg[Nw_rg:, :Nw_rg] = W_iig * gi_g[None, :]; M_rrg[Nw_rg:, Nw_rg:] = W_iig * gr_g[None, :]
    gC_rg = 2.0 * bin_Z_rg
    M_rCg = np.vstack([np.real(C_rCg) + W_rrg @ np.real(gC_rg), np.imag(C_rCg) + W_iig @ np.imag(gC_rg)])
    L_r_g = np.linalg.solve(np.eye(2 * Nw_rg) - M_rrg, np.hstack([M_rpg, M_rCg]))
    pole_Z0_g = np.where(w_rg < w_cut_g, (0.5j * np.pi) / (Z_n[0] * z_rg), 0.0)
    pole_0_g = np.where(w_rg < w_cut_g, (0.5j * np.pi) / z_rg, 0.0)
    c_tot_g = np.sum(bin_Z_rg, axis=1); dbin_reg_g = (bin_Z_rg - bin_0_rg).copy(); dbin_reg_g[:, 0] -= (pole_Z0_g - pole_0_g)
    w_sym_g = np.concatenate([-w_rg[:0:-1], w_rg]); dw_trap_g = np.zeros_like(w_sym_g)
    dw_trap_g[0] = 0.5 * (w_sym_g[1] - w_sym_g[0]); dw_trap_g[-1] = 0.5 * (w_sym_g[-1] - w_sym_g[-2])
    dw_trap_g[1:-1] = 0.5 * (w_sym_g[2:] - w_sym_g[:-2])
    Om_ak_g = np.abs(eps_g[:, None] - w_sym_g[None, :]); idx_ak_g = np.searchsorted(Om_edges, Om_ak_g) - 1
    idx_ep_g = np.searchsorted(Om_edges, eps_g) - 1
    x_og = np.clip(Om_ak_g / T_10, 1e-8, 200.0)
    nBo_ak_g = np.where((Om_ak_g < Om_lo[0]) | (Om_ak_g / T_10 > 200.0), 0.0, 1.0 / (np.exp(x_og) - 1.0))
    occ_ak_g = np.where(w_sym_g[None, :] < eps_g[:, None], nBo_ak_g + f_real_g(-w_sym_g)[None, :], nBo_ak_g + f_real_g(w_sym_g)[None, :])
    x_ep_g = np.clip(np.where(eps_g == 0.0, 1.0, eps_g / T_10), 1e-8, 200.0)
    nB_ep_g = np.where((eps_g == 0.0) | (eps_g / T_10 > 200.0), 0.0, 1.0 / (np.exp(x_ep_g) - 1.0))
    o1sq_g, o2sq_g = Om_lo[:, None, None]**2, Om_hi[:, None, None]**2
    def build_Lojm_g(e_arr):
        zm = (e_arr[:, None] - 1j * wm_l[None, :])**2; zp = (e_arr[:, None] + 1j * wm_l[None, :])**2
        return 0.5 * np.real((np.log(o2sq_g - zm[None, :, :]) - np.log(o1sq_g - zm[None, :, :]))
                             + (np.log(o2sq_g - zp[None, :, :]) - np.log(o1sq_g - zp[None, :, :])))
    L_ojm_z0_g = build_Lojm_g(np.zeros(nb_g)); L_ojm_fu_g = build_Lojm_g(eps_g)
    z0_g = np.full(nb_g, 1e-10j); z_fu_g = eps_g + 1j * np.where(eps_g == 0.0, 1e-10, 0.01 * eps_g)

    def eval_20x_hds_eigs(v_sc):
        vc = v_sc * v_c
        Pi0_c = neg_Pi_hds(q_c, 1e-12)
        mu_st = 20.0 * NF_1 * np.sum(w_c * vc / (1.0 + vc * Pi0_c))
        mu_ba = 20.0 * NF_1 * np.sum(w_c * vc)
        B_gr = np.zeros(n_om)
        for iq in range(len(q_c)):
            PiR = Pi_hds_retarded(q_c[iq], Om_c + 1j * eta_Om)
            loss = np.maximum(-np.imag(1.0 / (1.0 - vc[iq] * PiR)), 0.0)
            Bq = 20.0 * NF_1 * (vc[iq] / np.pi) * loss
            dW_ex = 20.0 * NF_1 * (vc[iq] - vc[iq] / (1.0 + vc[iq] * Pi0_c[iq]))
            dW_kk = np.sum(Bq * 2.0 * np.log(Om_hi / Om_lo))
            if dW_kk > 1e-12: Bq *= (dW_ex / dW_kk)
            B_gr += w_c[iq] * Bq
        A_CC_st = np.zeros((nb_g, nb_g)); A_CC_st[:, 0] = -mu_st * int_th_g; A_CC_st[:, 1:] = -(mu_st * ln_ba_g)[None, :]
        A_CC_st -= (2.0 * mu_st * (t_mult_l @ dda_Z_g))[None, :]
        A_Cp_st = -(2.0 * mu_st * (t_mult_l * da_s_g))[None, :] * np.ones((nb_g, 1))
        ev_st = np.max(np.real(eigvals(np.block([[A_pp_g, A_pC_g], [A_Cp_st, A_CC_st]]))))
        ev_st_sc = np.max(np.real(eigvals(A_pp_g + A_pC_g @ np.linalg.solve(np.eye(nb_g) - A_CC_st, A_Cp_st))))
        out_e = {}
        x_om = Om_c / (2.0 * T_10); cth_om = np.where(x_om > 35.0, 1.0, 1.0 / np.tanh(np.minimum(x_om, 35.0)))
        for tag, use_z0 in [("z0", True), ("full", False)]:
            z_ev = z0_g if use_z0 else z_fu_g
            L_ojm = L_ojm_z0_g if use_z0 else L_ojm_fu_g
            K_hi = (mu_ba * ln_ba_g)[None, :] * np.ones((nb_g, nb_g - 1))
            col0 = np.full(nb_g, mu_ba * int_th_g)
            for io in range(n_om):
                K_hi -= (2.0 * B_gr[io] * dOm[io]) * np.real(int_ST_zeroT_exact(z_ev[:, None], E_lo_g[None, 1:], E_hi_g[None, 1:], Om_c[io]))
                o1, o2 = Om_lo[io], Om_hi[io]; A = 0.5 * (th0_g + cth_om[io]); B = 0.5 * (cth_om[io] - th0_g)
                Ip = ((np.log(e0_g[None, :] + o2 - z_ev[:, None]) - np.log(e0_g[None, :] + o1 - z_ev[:, None]))
                      + (np.log(e0_g[None, :] + o2 + z_ev[:, None]) - np.log(e0_g[None, :] + o1 + z_ev[:, None])))
                Im = -((np.log(e0_g[None, :] - o2 - z_ev[:, None]) - np.log(e0_g[None, :] - o1 - z_ev[:, None]))
                       + (np.log(e0_g[None, :] - o2 + z_ev[:, None]) - np.log(e0_g[None, :] - o1 + z_ev[:, None])))
                col0 -= (2.0 * B_gr[io]) * (np.real(A[None, :] * Ip + B[None, :] * Im) / (2.0 * e0_g[None, :]) @ de0_g)
            A_CC = np.zeros((nb_g, nb_g)); A_CC[:, 0] = -col0; A_CC[:, 1:] = -K_hi
            A_CC -= (2.0 * mu_ba * (t_mult_l @ dda_Z_g))[None, :]
            A_Cp = -(2.0 * mu_ba * (t_mult_l * da_s_g))[None, :] * np.ones((nb_g, 1))
            B_L = np.einsum('o,ojm->jm', 2.0 * B_gr, L_ojm)
            A_Cp += B_L * (t_mult_l * da_s_g)[None, :]
            A_CC += B_L @ (t_mult_l[:, None] * dda_Z_g)
            if not use_z0:
                # Exact zero-leakage continuous-spectrum MSC residue
                B_ak = np.where((idx_ak_g >= 0) & (idx_ak_g < n_om), B_gr[np.clip(idx_ak_g, 0, n_om - 1)], 0.0)
                B_at_ep = np.where((eps_g > Om_lo[0]) & (idx_ep_g >= 0) & (idx_ep_g < n_om), B_gr[np.clip(idx_ep_g, 0, n_om - 1)], 0.0)
                W_ak = 2.0 * B_ak * occ_ak_g * dw_trap_g[None, :]
                W_aj = np.zeros((nb_g, Nw_rg)); W_aj[:, 0] = W_ak[:, Nw_rg - 1]; W_aj[:, 1:] = W_ak[:, Nw_rg:] + W_ak[:, Nw_rg - 2::-1]
                delta_wt = (np.pi**2) * B_at_ep * (nB_ep_g + 0.5)
                A_Cr_re = W_aj * np.real(c_tot_g)[None, :]; A_Cr_im = -W_aj * np.imag(c_tot_g)[None, :]
                A_Cr_re[:, 0] -= W_aj @ np.real(pole_Z0_g); A_Cr_im[:, 0] += W_aj @ np.imag(pole_Z0_g)
                A_Cr_re[:, 0] += delta_wt / Z_n[0]; A_Cr = np.hstack([A_Cr_re, A_Cr_im])
                A_CC += W_aj @ np.real(dbin_reg_g); A_CC[:, 0] += delta_wt * (1.0 / Z_n[0] - 1.0)
                A_Cp = A_Cp + A_Cr @ L_r_g[:, :Nm_l]
                A_CC = A_CC + A_Cr @ L_r_g[:, Nm_l:]
            out_e[tag] = (np.max(np.real(eigvals(np.block([[A_pp_g, A_pC_g], [A_Cp, A_CC]])))),
                          np.max(np.real(eigvals(A_pp_g + A_pC_g @ np.linalg.solve(np.eye(nb_g) - A_CC, A_Cp)))))
        return mu_st, mu_ba, (ev_st, ev_st_sc), out_e["z0"], out_e["full"]

    ms_10, mb_10, ev_st_10, ev_z0_10, ev_fu_10 = eval_20x_hds_eigs(1.0)
    ms_05, mb_05, ev_st_05, ev_z0_05, ev_fu_05 = eval_20x_hds_eigs(0.52)

    print(f"\n  [1C] 2605.21700 Fig. 6-7 Benchmark (20x-DOS graphene, T=10 K, HDS imag err={err_hds_im:.2e}, w_pl(0.1)={w_pl_01:.3f} eV):")
    print(f"       1x HDS graphene: mu_stat={mu_stat_1x:.4f}, mu_bare={mu_bare_1x:.4f}")
    print(f"       Fixed-mu* gaps: Delta_0(0.10)={D_mu01:.2f} (pub 40.7), (0.20)={D_mu02:.2f} (31.5), (0.31)={D_mu031:.2f} meV (24.0)")
    print(f"       Const-phi^C(0) approx: s-GW_static={D_stat_20:.2f} meV (2p_z-scaled v=0.52: {D_stat_2pz:.2f} meV vs pub 3.0); "
          f"const-phi^C(0)={D_qp_const_20:.2f} meV (mu*_const={mu_star_const_20:.3f})")
    print(f"       Linearized eig (T=10K, exact MSC) Pure-2D HDS (v=1.0): static={ev_st_10[0]:.4f} (Schur {ev_st_10[1]:.4f}), "
          f"const-phi^C(0)={ev_z0_10[0]:.4f} ({ev_z0_10[1]:.4f}), FULL Re phi^C(|eps|)={ev_fu_10[0]:.4f} ({ev_fu_10[1]:.4f})")
    print(f"       Linearized eig (T=10K, exact MSC) 2p_z-scaled (v=0.52): static={ev_st_05[0]:.4f} (Schur {ev_st_05[1]:.4f}), "
          f"const-phi^C(0)={ev_z0_05[0]:.4f} ({ev_z0_05[1]:.4f}), FULL Re phi^C(|eps|)={ev_fu_05[0]:.4f} ({ev_fu_05[1]:.4f})")
    assert 35.0 < D_mu01 < 44.0 and 27.0 < D_mu02 < 35.0 and 19.0 < D_mu031 < 27.0
    assert ev_z0_10[0] > 1.5 and ev_fu_10[0] < ev_st_10[0] and ev_fu_10[1] < ev_st_10[1]

    # Single-pole regime transition Om0 / E_win in [0.2, 40] WITH exact MSC residue (proves Nb match & explains q-avg dip)
    mu_s_sp, mu_b_sp = 2.0, 10.0
    A_CC_sp = np.zeros((nb_g, nb_g)); A_CC_sp[:, 0] = -mu_s_sp * int_th_g; A_CC_sp[:, 1:] = -(mu_s_sp * ln_ba_g)[None, :]
    A_CC_sp -= (2.0 * mu_s_sp * (t_mult_l @ dda_Z_g))[None, :]
    A_Cp_sp = -(2.0 * mu_s_sp * (t_mult_l * da_s_g))[None, :] * np.ones((nb_g, 1))
    ev_st_sp = np.max(np.real(eigvals(np.block([[A_pp_g, A_pC_g], [A_Cp_sp, A_CC_sp]]))))
    def interp_even_g(wq):
        Prr = np.zeros((nb_g, Nw_rg))
        for j, wv in enumerate(wq):
            aq = abs(wv)
            if aq > w_rg[-1]: continue
            idx = int(np.clip(np.searchsorted(w_rg, aq) - 1, 0, Nw_rg - 2))
            fr = float(np.clip((aq - w_rg[idx]) / (w_rg[idx + 1] - w_rg[idx]), 0.0, 1.0))
            Prr[j, idx] += (1.0 - fr); Prr[j, idx + 1] += fr
        return Prr
    zm_fu_sq = (eps_g[:, None] - 1j * wm_l[None, :])**2; zp_fu_sq = (eps_g[:, None] + 1j * wm_l[None, :])**2
    zm_z0_sq = (-1j * wm_l[None, :])**2 * np.ones((nb_g, 1)); zp_z0_sq = (1j * wm_l[None, :])**2 * np.ones((nb_g, 1))
    print(f"       Single-pole regime scan (exact MSC, mu_st={mu_s_sp}, mu_bare={mu_b_sp}, E_win=0.50 eV, ev_static={ev_st_sp:.4f}):")
    print("         Om0/E_win | ev_const(z=0) | ev_FULL(Re phi^C)")
    sp_res = {}
    for Om0 in [0.10, 0.25, 0.60, 1.00, 2.00, 5.00, 20.0]:
        dmu = mu_b_sp - mu_s_sp; cth = 1.0 / np.tanh(min(Om0 / (2.0 * T_10), 40.0))
        pair_sp = {}
        for tag, use_z0 in [("z0", True), ("fu", False)]:
            z_ev = z0_g if use_z0 else z_fu_g
            zm_sq = zm_z0_sq if use_z0 else zm_fu_sq; zp_sq = zp_z0_sq if use_z0 else zp_fu_sq
            K_hi = (mu_b_sp * ln_ba_g)[None, :] - (dmu * Om0) * np.real(int_ST_zeroT_exact(z_ev[:, None], E_lo_g[None, 1:], E_hi_g[None, 1:], Om0))
            A, B = 0.5 * (th0_g + cth), 0.5 * (cth - th0_g)
            st0 = (A[None, :] * (1.0 / (e0_g[None, :] + Om0 - z_ev[:, None]) + 1.0 / (e0_g[None, :] + Om0 + z_ev[:, None]))
                   + B[None, :] * (1.0 / (e0_g[None, :] - Om0 - z_ev[:, None]) + 1.0 / (e0_g[None, :] - Om0 + z_ev[:, None]))) / (2.0 * e0_g[None, :])
            col0 = mu_b_sp * int_th_g - (dmu * Om0) * (np.real(st0) @ de0_g)
            A_CC = np.zeros((nb_g, nb_g)); A_CC[:, 0] = -col0; A_CC[:, 1:] = -K_hi
            A_CC -= (2.0 * mu_b_sp * (t_mult_l @ dda_Z_g))[None, :]
            A_Cp = -(2.0 * mu_b_sp * (t_mult_l * da_s_g))[None, :] * np.ones((nb_g, 1))
            K_jm = 0.5 * dmu * Om0**2 * np.real(1.0 / (Om0**2 - zm_sq) + 1.0 / (Om0**2 - zp_sq))
            A_Cp += (2.0 * K_jm) * (t_mult_l * da_s_g)[None, :]
            A_CC += (2.0 * K_jm) @ (t_mult_l[:, None] * dda_Z_g)
            if not use_z0:
                nB0 = 0.0 if Om0 / T_10 > 200.0 else 1.0 / (np.exp(Om0 / T_10) - 1.0)
                fm_o = dmu * Om0 * (nB0 + f_real_g(Om0 - eps_g)); fp_o = dmu * Om0 * (nB0 + f_real_g(Om0 + eps_g))
                W_sp = fm_o[:, None] * interp_even_g(eps_g - Om0) + fp_o[:, None] * interp_even_g(eps_g + Om0)
                A_Cr = np.hstack([W_sp * np.real(c_tot_g)[None, :], -W_sp * np.imag(c_tot_g)[None, :]])
                A_CC += W_sp @ np.real(bin_Z_rg - bin_0_rg)
                A_Cp = A_Cp + A_Cr @ L_r_g[:, :Nm_l]
                A_CC = A_CC + A_Cr @ L_r_g[:, Nm_l:]
            pair_sp[tag] = np.max(np.real(eigvals(np.block([[A_pp_g, A_pC_g], [A_Cp, A_CC]]))))
        sp_res[Om0] = pair_sp
        print(f"           {Om0/E_win:5.2f}   |    {pair_sp['z0']:8.4f}   |      {pair_sp['fu']:8.4f}")
    assert abs(sp_res[20.0]["fu"] - sp_res[20.0]["z0"]) / sp_res[20.0]["z0"] < 0.002  # Bulk Nb limit!
    assert sp_res[0.60]["fu"] < 0.5 * ev_st_sp and sp_res[2.00]["fu"] > ev_st_sp

    # 1D. Screening Inversion Theorem
    N1_t, V1_t, Pi_t, c_t = 0.64, 39.0, 2.5, 0.35
    for I_st_t in [0.0, 0.35]:
        eps_star_exact = V1_t * np.sqrt(Pi_t * c_t / (1.0 + I_st_t))
        def mu_star_an(eps, Ist=I_st_t):
            return (N1_t * V1_t) / ((eps + Pi_t * V1_t) * (1.0 + Ist + c_t * V1_t / eps))
        eps_scan = np.linspace(0.5 * eps_star_exact, 1.5 * eps_star_exact, 20001)
        eps_peak = eps_scan[np.argmax(mu_star_an(eps_scan))]
        h = 1e-3
        d1 = (mu_star_an(eps_star_exact + h) - mu_star_an(eps_star_exact - h)) / (2 * h)
        d2 = (mu_star_an(eps_star_exact + h) - 2 * mu_star_an(eps_star_exact) + mu_star_an(eps_star_exact - h)) / h**2
        D_s = (1.0 + I_st_t) * eps_star_exact + (Pi_t * (1.0 + I_st_t) + c_t) * V1_t + Pi_t * c_t * V1_t**2 / eps_star_exact
        d2_ex = -2.0 * N1_t * Pi_t * c_t * V1_t**3 / (eps_star_exact**3 * D_s**2)
        print(f"  [1D] Screening Inversion Theorem (I_stat={I_st_t:.2f}): eps_*={eps_star_exact:.4f}, "
              f"peak={eps_peak:.4f}, d1={d1:.2e}, d2={d2:.2e} (analytic {d2_ex:.2e})")
        assert abs(eps_peak - eps_star_exact) / eps_star_exact < 1e-4
        assert abs(d1) < 1e-10 and d2 < 0 and abs(d2 - d2_ex) / abs(d2_ex) < 1e-5


# ==============================================================================
# MODULE 2: 6-BAND RTG (SC1 & SC2) — EXACT Re phi^C(|eps|) ZERO-LEAKAGE MSC
#           s-qpGW + PADE AUDIT, FAITHFUL 2610.18286 SM SEC. 7 INTERVALLEY mu*,
#           PARAMETRIC (lambda, omega_ph) SWEEP, VIABILITY THRESHOLDS & KL
# ==============================================================================
def H_rtg_6band(kx, ky, Delta1, tau=1):
    pi_k = tau * kx + 1j * ky; pic = np.conj(pi_k)
    H = np.zeros(np.shape(kx) + (6, 6), dtype=np.complex128)
    H[..., 0, 0] = dlt_r + Delta1 + D2_r; H[..., 1, 1] = Delta1 + D2_r
    H[..., 2, 2] = -2.0 * D2_r;           H[..., 3, 3] = -2.0 * D2_r
    H[..., 4, 4] = -Delta1 + D2_r;        H[..., 5, 5] = dlt_r - Delta1 + D2_r
    H[..., 0, 1] = v0_r * pic; H[..., 0, 2] = v4_r * pic; H[..., 0, 3] = v3_r * pi_k; H[..., 0, 5] = 0.5 * g2_r
    H[..., 1, 2] = g1_r;       H[..., 1, 3] = v4_r * pic
    H[..., 2, 3] = v0_r * pic; H[..., 2, 4] = v4_r * pic; H[..., 2, 5] = v3_r * pi_k
    H[..., 3, 4] = g1_r;       H[..., 3, 5] = v4_r * pic
    H[..., 4, 5] = v0_r * pic
    for i in range(6):
        for j in range(i + 1, 6):
            H[..., j, i] = np.conj(H[..., i, j])
    return H


def H_r4g_8band(kx, ky, Delta1, tau=1):
    pi_k = tau * kx + 1j * ky; pic = np.conj(pi_k)
    H = np.zeros(np.shape(kx) + (8, 8), dtype=np.complex128)
    H[..., 0, 0] = dlt_r - Delta1 + D2_r;       H[..., 1, 1] = D2_r - Delta1
    H[..., 2, 2] = -Delta1 / 3.0 - 2.0 * D2_r;  H[..., 3, 3] = -Delta1 / 3.0 - 2.0 * D2_r
    H[..., 4, 4] = +Delta1 / 3.0 - 2.0 * D2_r;  H[..., 5, 5] = +Delta1 / 3.0 - 2.0 * D2_r
    H[..., 6, 6] = Delta1 + D2_r;               H[..., 7, 7] = dlt_r + Delta1 + D2_r
    H[..., 0, 1] = v0_r * pic; H[..., 0, 2] = v4_r * pic; H[..., 0, 3] = v3_r * pi_k; H[..., 0, 5] = 0.5 * g2_r
    H[..., 1, 2] = g1_r;       H[..., 1, 3] = v4_r * pic
    H[..., 2, 3] = v0_r * pic; H[..., 2, 4] = v4_r * pic; H[..., 2, 5] = v3_r * pi_k; H[..., 2, 7] = 0.5 * g2_r
    H[..., 3, 4] = g1_r;       H[..., 3, 5] = v4_r * pic
    H[..., 4, 5] = v0_r * pic; H[..., 4, 6] = v4_r * pic; H[..., 4, 7] = v3_r * pi_k
    H[..., 5, 6] = g1_r;       H[..., 5, 7] = v4_r * pic
    H[..., 6, 7] = v0_r * pic
    for i in range(8):
        for j in range(i + 1, 8):
            H[..., j, i] = np.conj(H[..., i, j])
    return H


def build_rtg_sym_data(D1, n_e_12, gamma_fl):
    """Build exact 6-band RTG FS, symmetric bin-pair (ov_ab, q_ab), and continuous real-axis RPA Pi^R."""
    Nk_fs = 180; k1 = np.linspace(-0.50, 0.50, Nk_fs); dk = k1[1] - k1[0]
    KX, KY = np.meshgrid(k1, k1, indexing='ij')
    E_fs, U_fs = np.linalg.eigh(H_rtg_6band(KX, KY, D1, tau=1))
    Ev, Uv = E_fs[:, :, 2], U_fs[:, :, :, 2]
    Ev_sorted = np.sort(Ev.ravel())[::-1]; wt_fs2 = (dk / (2.0 * np.pi))**2
    idx_mu = min(len(Ev_sorted) - 1, max(1, int(round((abs(n_e_12) * 0.01 / gamma_fl) / wt_fs2))))
    mu = Ev_sorted[idx_mu]; EF = Ev_sorted[0] - mu

    eta_fs = 0.00035
    w_fs = np.exp(-0.5 * ((Ev - mu) / eta_fs)**2) / (np.sqrt(2.0 * np.pi) * eta_fs)
    N1_EF = np.sum(w_fs) * wt_fs2
    m_fs = w_fs > 0.05 * np.max(w_fs)
    kx_f, ky_f, U_f, w_f = KX[m_fs], KY[m_fs], Uv[m_fs], w_fs[m_fs]; w_f /= np.sum(w_f)
    k_rad = np.hypot(kx_f, ky_f); k_min, k_max_r, k_rms = np.min(k_rad), np.max(k_rad), np.sqrt(np.sum(w_f * k_rad**2))
    sub_wt = np.sum(w_f[:, None] * np.abs(U_f)**2, axis=0)
    lay_pol = sum((sub_wt[2*l] + sub_wt[2*l + 1])**2 for l in range(3))
    lam_ac = g0_ac * N1_EF * lay_pol; w_ac = 2.0 * hbar_vs * k_rms

    rng = np.random.default_rng(42)
    idx_sub = rng.choice(len(kx_f), size=min(240, len(kx_f)), replace=False, p=w_f)
    kx_s, ky_s, U_s = kx_f[idx_sub], ky_f[idx_sub], U_f[idx_sub]
    ov_fs = np.abs(U_s @ U_s.conj().T)**2
    q_fs = np.hypot(kx_s[:, None] - kx_s[None, :], ky_s[:, None] - ky_s[None, :])
    mask_neq = q_fs > 0.01; ov_fs_avg = np.mean(ov_fs[mask_neq])
    q_p_edges = np.linspace(0.01, np.max(q_fs[mask_neq]) + 1e-4, 17)
    q_p_c = 0.5 * (q_p_edges[:-1] + q_p_edges[1:])
    w_qp, _ = np.histogram(q_fs[mask_neq], bins=q_p_edges, weights=ov_fs[mask_neq]); w_qp /= np.sum(w_qp)

    # Wide-band 6-band states up to 1.2 eV (28 bins) + symmetric bin-pair (ov_ab, q_ab)
    Nk_w = 130; kw1 = np.linspace(-1.65, 1.65, Nk_w); dkw = kw1[1] - kw1[0]
    KWX, KWY = np.meshgrid(kw1, kw1, indexing='ij')
    E_w, U_w = np.linalg.eigh(H_rtg_6band(KWX, KWY, D1, tau=1))
    wt_w = (dkw / (2.0 * np.pi))**2
    E_edges = np.concatenate([[0.0], np.geomspace(0.001, 1.20, 28)])
    E_lo, E_hi = E_edges[:-1], E_edges[1:]; dE_bin = E_hi - E_lo; nb = len(E_lo)
    all_absE = np.abs(E_w - mu).reshape(-1)
    all_kx = np.broadcast_to(KWX[:, :, None], E_w.shape).reshape(-1)
    all_ky = np.broadcast_to(KWY[:, :, None], E_w.shape).reshape(-1)
    all_U = np.transpose(U_w, (0, 1, 3, 2)).reshape(-1, 6)
    bin_idx_all = np.digitize(all_absE, E_edges) - 1

    Nraw_bin = np.zeros(nb); Nov_bin = np.zeros(nb); q_bin = np.zeros(nb)
    bin_samples = []
    for ib in range(nb):
        sel = np.where(bin_idx_all == ib)[0]
        if len(sel) == 0:
            bin_samples.append((kx_s[:1], ky_s[:1], U_s[:1]))
            continue
        Nraw_bin[ib] = len(sel) * wt_w / dE_bin[ib]
        sub = rng.choice(sel, size=100, replace=False) if len(sel) > 100 else sel
        bin_samples.append((all_kx[sub], all_ky[sub], all_U[sub]))
        ov = np.abs(all_U[sub] @ U_s.conj().T)**2
        q_mat = np.hypot(all_kx[sub, None] - kx_s[None, :], all_ky[sub, None] - ky_s[None, :])
        ov_m = np.mean(ov, axis=1)
        q_r = np.sum(ov * q_mat, axis=1) / np.maximum(np.sum(ov, axis=1), 1e-12)
        scale = len(sel) / len(sub)
        Nov_bin[ib] = np.sum(ov_m) * scale * wt_w / dE_bin[ib]
        q_bin[ib] = np.sum(ov_m * q_r) * scale * wt_w / dE_bin[ib]
    q_bin = np.where(Nov_bin > 1e-12, q_bin / np.maximum(Nov_bin, 1e-12), 0.25)
    Nov_clean = Nov_bin.copy(); Nov_clean[0] = 2.0 * ov_fs_avg * N1_EF
    Nraw_clean = Nraw_bin.copy(); Nraw_clean[0] = 2.0 * N1_EF
    bin_samples[0] = (kx_s[:120], ky_s[:120], U_s[:120])

    ov_ab = np.zeros((nb, nb)); q_ab = np.zeros((nb, nb))
    for a in range(nb):
        kxa, kya, Ua = bin_samples[a]
        for b in range(a, nb):
            kxb, kyb, Ub = bin_samples[b]
            ovm = np.abs(Ua @ Ub.conj().T)**2
            qm = np.hypot(kxa[:, None] - kxb[None, :], kya[:, None] - kyb[None, :])
            if a == b:
                ms = qm > 0.01
                om = np.mean(ovm[ms]) if np.any(ms) else np.mean(ovm)
                qr = np.sum(ovm[ms] * qm[ms]) / np.maximum(np.sum(ovm[ms]), 1e-12) if np.any(ms) else 0.20
            else:
                om = np.mean(ovm)
                qr = np.sum(ovm * qm) / np.maximum(np.sum(ovm), 1e-12)
            ov_ab[a, b] = ov_ab[b, a] = om; q_ab[a, b] = q_ab[b, a] = max(qr, 0.02)
    ov_ab[0, 0] = ov_fs_avg

    # Exact 6-band imaginary-axis AND continuous real-axis RPA polarizability
    q_rpa = np.array([0.05, 0.10, 0.16, 0.22, 0.30, 0.40, 0.52, 0.68, 0.88, 1.15, 1.50, 2.00, 2.60])
    nu_rpa = np.concatenate([[0.0], np.geomspace(1e-3, 6.00, 36)])
    Om_edges = np.concatenate([[0.0005], np.geomspace(0.001, 0.10, 60), np.geomspace(0.105, 3.50, 50)])
    Om_lo, Om_hi = Om_edges[:-1], Om_edges[1:]; Om_c = 0.5 * (Om_lo + Om_hi); dOm = Om_hi - Om_lo
    eta_Om = np.maximum(0.0015, 0.04 * Om_c)
    neg_Pi_rpa = np.zeros((len(q_rpa), len(nu_rpa)))
    Pi_R_rpa = np.zeros((len(q_rpa), len(Om_c)), dtype=np.complex128)
    Nk_p = 76; kp1 = np.linspace(-1.45, 1.45, Nk_p); dkp = kp1[1] - kp1[0]
    KPX, KPY = np.meshgrid(kp1, kp1, indexing='ij')
    E_p1, U_p1 = np.linalg.eigh(H_rtg_6band(KPX, KPY, D1, tau=1))
    T_rpa = 0.0005; f1 = 1.0 / (np.exp(np.clip((E_p1 - mu) / T_rpa, -100, 100)) + 1.0); wtp = (dkp / (2.0 * np.pi))**2
    for iq, qv in enumerate(q_rpa):
        E_p2, U_p2 = np.linalg.eigh(H_rtg_6band(KPX + qv, KPY, D1, tau=1))
        f2 = 1.0 / (np.exp(np.clip((E_p2 - mu) / T_rpa, -100, 100)) + 1.0)
        ov = np.abs(np.einsum('ijam,ijan->ijmn', np.conj(U_p1), U_p2))**2
        dE = E_p1[:, :, :, None] - E_p2[:, :, None, :]; df = f1[:, :, :, None] - f2[:, :, None, :]
        num = -gamma_fl * ov * df * dE; dE2 = dE**2; mask0 = np.abs(dE) < 1e-7
        df_lim = np.zeros_like(dE)
        for b in range(6): df_lim[:, :, b, b] = gamma_fl * ov[:, :, b, b] * f1[:, :, b] * (1.0 - f1[:, :, b]) / T_rpa
        for inu, nu in enumerate(nu_rpa):
            term = np.where(mask0, df_lim, num / np.where(mask0, 1.0, dE2)) if nu == 0.0 else num / (dE2 + nu**2)
            neg_Pi_rpa[iq, inu] = np.sum(term) * wtp
        nz = np.abs(df) > 1e-8; wt_nz = gamma_fl * wtp * ov[nz] * df[nz]; dE_nz = dE[nz]
        Pi_R_rpa[iq, :] = np.sum(wt_nz[None, :] / ((Om_c + 1j * eta_Om)[:, None] + dE_nz[None, :]), axis=1)

    # Real-axis plasmon poles at q = 0.10, 0.16, 0.22 nm^-1 (eps=4, d=20 nm)
    w_pl_dict = {}
    for iq_c, q_chk in [(1, 0.10), (2, 0.16), (3, 0.22)]:
        V0_c = (e2_2pi / (4.0 * q_chk)) * np.tanh(q_chk * 20.0)
        loss_r = -np.imag(1.0 / (1.0 - V0_c * Pi_R_rpa[iq_c, :]))
        m_lo = Om_c < 0.080
        w_pl_dict[q_chk] = Om_c[m_lo][np.argmax(loss_r[m_lo])]

    return dict(
        D1=D1, n_e_12=n_e_12, gamma_fl=gamma_fl, mu=mu, EF=EF, N1_EF=N1_EF,
        k_min=k_min, k_max_r=k_max_r, sub_wt=sub_wt, lay_pol=lay_pol, lam_ac=lam_ac, w_ac=w_ac,
        ov_fs_avg=ov_fs_avg, q_p_c=q_p_c, w_qp=w_qp,
        E_lo=E_lo, E_hi=E_hi, nb=nb, Nov_clean=Nov_clean, Nraw_clean=Nraw_clean, q_bin=q_bin,
        ov_ab=ov_ab, q_ab=q_ab, q_rpa=q_rpa, nu_rpa=nu_rpa, neg_Pi_rpa=neg_Pi_rpa,
        Om_lo=Om_lo, Om_hi=Om_hi, Om_c=Om_c, dOm=dOm, Pi_R_rpa=Pi_R_rpa, w_pl_dict=w_pl_dict,
    )


def build_rtg_coulomb_cache(data, eps_bg, d_nm, eta_z_frac=0.01):
    """Precompute symmetric bin-pair Coulomb matrices ONCE per (data, eps_bg, d_nm)."""
    q_rpa, nu_rpa, neg_Pi_rpa = data["q_rpa"], data["nu_rpa"], data["neg_Pi_rpa"]
    Om_lo, Om_hi, Om_c, dOm, Pi_R_rpa = data["Om_lo"], data["Om_hi"], data["Om_c"], data["dOm"], data["Pi_R_rpa"]
    E_lo, E_hi, nb = data["E_lo"], data["E_hi"], data["nb"]
    Nov_clean, Nraw_clean = data["Nov_clean"], data["Nraw_clean"]
    q_p_c, w_qp, q_bin = data["q_p_c"], data["w_qp"], data["q_bin"]
    ov_ab, q_ab = data["ov_ab"], data["q_ab"]; n_om = len(Om_c)

    def Vb(q): return (e2_2pi / (eps_bg * q)) * np.tanh(q * d_nm)
    def interp_Pi(qv, nu_arr):
        iq = np.clip(np.searchsorted(q_rpa, qv) - 1, 0, len(q_rpa) - 2)
        t = np.clip((qv - q_rpa[iq]) / (q_rpa[iq + 1] - q_rpa[iq]), 0.0, 1.0)
        return np.interp(nu_arr, nu_rpa, (1.0 - t) * neg_Pi_rpa[iq, :] + t * neg_Pi_rpa[iq + 1, :])

    V0_rpa = Vb(q_rpa); B_rpa = np.zeros((len(q_rpa), n_om))
    for iq in range(len(q_rpa)):
        V0 = V0_rpa[iq]; loss = np.maximum(-np.imag(1.0 / (1.0 - V0 * Pi_R_rpa[iq, :])), 0.0)
        B_q = (V0 / np.pi) * loss; dW_ex = V0 - V0 / (1.0 + V0 * neg_Pi_rpa[iq, 0])
        dW_kk = np.sum(B_q * 2.0 * np.log(Om_hi / Om_lo))
        if dW_kk > 1e-12: B_q *= (dW_ex / dW_kk)
        B_rpa[iq, :] = B_q

    def get_V_B(qv):
        iq = np.clip(np.searchsorted(q_rpa, qv) - 1, 0, len(q_rpa) - 2)
        t = np.clip((qv - q_rpa[iq]) / (q_rpa[iq + 1] - q_rpa[iq]), 0.0, 1.0)
        V0 = Vb(qv); B_q = (1.0 - t) * B_rpa[iq, :] + t * B_rpa[iq + 1, :]
        dW_ex = V0 - V0 / (1.0 + V0 * interp_Pi(qv, 0.0)); dW_kk = np.sum(B_q * 2.0 * np.log(Om_hi / Om_lo))
        if dW_kk > 1e-12: B_q = B_q * (dW_ex / dW_kk)
        return V0, B_q

    V_fs = 0.0; B_fs = np.zeros(n_om); W_fs_nu = np.zeros(len(nu_rpa)); inv_eps2 = 0.0
    for qv, wq in zip(q_p_c, w_qp):
        if wq <= 0: continue
        V0, Bq = get_V_B(qv); V_fs += wq * V0; B_fs += wq * Bq
        Pi_v = interp_Pi(qv, nu_rpa)
        W_fs_nu += wq * (V0 / (1.0 + V0 * Pi_v))
        inv_eps2 += wq / (1.0 + V0 * Pi_v[0])**2
    mu_stat = data["N1_EF"] * data["ov_fs_avg"] * W_fs_nu[0]

    V_ab = np.zeros((nb, nb)); W0_ab = np.zeros((nb, nb)); B_ab = np.zeros((nb, nb, n_om))
    W_bin_nu = np.zeros((nb, len(nu_rpa))); W_bin_nu[0, :] = W_fs_nu
    for a in range(nb):
        for b in range(a, nb):
            if a == 0 and b == 0:
                V_ab[0, 0] = V_fs; W0_ab[0, 0] = W_fs_nu[0]; B_ab[0, 0, :] = B_fs
            else:
                V0, Bq = get_V_B(q_ab[a, b]); W0 = V0 / (1.0 + V0 * interp_Pi(q_ab[a, b], 0.0))
                V_ab[a, b] = V_ab[b, a] = V0; W0_ab[a, b] = W0_ab[b, a] = W0
                B_ab[a, b, :] = B_ab[b, a, :] = Bq
        if a > 0:
            V0 = Vb(q_bin[a]); W_bin_nu[a, :] = V0 / (1.0 + V0 * interp_Pi(q_bin[a], nu_rpa))

    N_ab = Nraw_clean[None, :] * ov_ab; N_ab[0, 0] = Nov_clean[0]
    NB_ab = N_ab[:, :, None] * B_ab; NV_ab = N_ab * V_ab; NW0_ab = N_ab * W0_ab

    eps_b = 0.5 * (E_lo + E_hi); eps_b[0] = 0.0
    z_b = eps_b + 1j * np.where(eps_b == 0.0, 1e-10, eta_z_frac * eps_b)
    ln_ba = np.log(E_hi[1:] / E_lo[1:])
    K_hi_st = 0.5 * NW0_ab[:, 1:] * ln_ba[None, :]
    K_hi_qp = 0.5 * NV_ab[:, 1:] * ln_ba[None, :]
    for io in range(n_om):
        I_st = np.real(int_ST_zeroT_exact(z_b[:, None], E_lo[None, 1:], E_hi[None, 1:], Om_c[io]))
        K_hi_qp -= (NB_ab[:, 1:, io] * dOm[io]) * I_st
    NB_a0_at_eps = np.array([0.0 if eps_b[a] <= Om_lo[0] else np.interp(eps_b[a], Om_c, NB_ab[a, 0, :], left=0.0, right=0.0) for a in range(nb)])
    return dict(
        E_lo=E_lo, E_hi=E_hi, nb=nb, eps_b=eps_b, z_b=z_b, Nov_clean=Nov_clean, nu_rpa=nu_rpa,
        Om_lo=Om_lo, Om_hi=Om_hi, Om_c=Om_c, dOm=dOm, n_om=n_om,
        NB_ab=NB_ab, NV_ab=NV_ab, NW0_ab=NW0_ab, W_bin_nu=W_bin_nu,
        K_hi_st=K_hi_st, K_hi_qp=K_hi_qp, NB_a0_at_eps=NB_a0_at_eps,
        mu_stat=mu_stat, inv_eps2=inv_eps2,
    )


def eval_rtg_max_eig(cache, w_ph_eV, lam_ph, T_K, mode, return_vec=False):
    """Exact zero-leakage MSC Re phi^C(|eps|) (mode='full'), 2D static ('st2'), const-phi^C(0) ('co'), 1D static ('st1')."""
    E_lo, E_hi, nb = cache["E_lo"], cache["E_hi"], cache["nb"]
    eps_b, z_b = cache["eps_b"], cache["z_b"]
    Nov_clean, nu_rpa = cache["Nov_clean"], cache["nu_rpa"]
    Om_lo, Om_hi, Om_c, dOm, n_om = cache["Om_lo"], cache["Om_hi"], cache["Om_c"], cache["dOm"], cache["n_om"]
    NB_ab, NV_ab, NW0_ab, W_bin_nu = cache["NB_ab"], cache["NV_ab"], cache["NW0_ab"], cache["W_bin_nu"]
    K_hi_st, K_hi_qp, NB_a0_at_eps = cache["K_hi_st"], cache["K_hi_qp"], cache["NB_a0_at_eps"]

    T = T_K * kB; w_cut_use = max(0.50, 5.0 * w_ph_eV)
    m_ex = np.arange(45); w_ex = (2 * m_ex + 1) * np.pi * T
    m_max = max(50, int(w_cut_use / (2.0 * np.pi * T)))
    edges = np.unique(np.round(np.geomspace(45, m_max, 55)).astype(int))
    wg, mg = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        if b <= a: continue
        wg.append((2 * (0.5 * (a + b - 1)) + 1) * np.pi * T); mg.append(float(b - a))
    wm = np.concatenate([w_ex, wg]); mult = np.concatenate([np.ones(len(m_ex)), mg])
    dm = wm[:, None] - wm[None, :]; sm = wm[:, None] + wm[None, :]
    L_p = lam_ph * (w_ph_eV**2 / (dm**2 + w_ph_eV**2) + w_ph_eV**2 / (sm**2 + w_ph_eV**2))
    L_m = lam_ph * (w_ph_eV**2 / (dm**2 + w_ph_eV**2) - w_ph_eV**2 / (sm**2 + w_ph_eV**2))
    Z_m = 1.0 + (np.pi * T / wm) * (L_m @ mult)
    wt_ph = mult * (np.pi * T) / (wm * Z_m)

    if mode in ("st1", "co"):
        def FC(wa, Za):
            wZ = wa * Za
            da = (np.arctan(E_hi[:, None] / wZ[None, :]) - np.arctan(E_lo[:, None] / wZ[None, :])) / wZ[None, :]
            W_mat = (W_bin_nu[:, 0:1] * np.ones((1, len(wa))) if mode == "st1"
                     else np.array([np.interp(wa, nu_rpa, W_bin_nu[ib, :]) for ib in range(nb)]))
            return np.sum(Nov_clean[:, None] * W_mat * da, axis=0)
        wc_act = (2 * edges[-1]) * np.pi * T; wt_a = np.geomspace(wc_act, 40.0, 160)
        I_hi = (1.0 / np.pi) * np.sum(FC(wt_a, np.ones_like(wt_a)) * np.gradient(wt_a))
        c_wt = 2.0 * T * mult * FC(wm, Z_m)
        N = len(wm); M = np.zeros((N + 1, N + 1))
        M[:N, :N] = L_p * wt_ph[None, :]; M[:N, N] = L_p @ wt_ph
        M[N, :N] = -c_wt / (1.0 + I_hi); M[N, N] = -np.sum(c_wt) / (1.0 + I_hi)
        return np.max(np.real(eigvals(M)))

    wZ = wm * Z_m
    da_Z = (np.arctan(E_hi[None, :] / wZ[:, None]) - np.arctan(E_lo[None, :] / wZ[:, None])) / wZ[:, None]
    da_0 = (np.arctan(E_hi[None, :] / wm[:, None]) - np.arctan(E_lo[None, :] / wm[:, None])) / wm[:, None]
    dda_Z = da_Z - da_0
    da_Z_ph = da_Z.copy(); da_Z_ph[:, -1] += (0.5 * np.pi - np.arctan(E_hi[-1] / wZ)) / wZ
    w_ph_mk = (2.0 * T * mult)[:, None] * da_Z_ph
    A_pp = L_p * wt_ph[None, :]; A_pC = L_p @ w_ph_mk
    Ne0 = 32; um = np.arcsinh(E_hi[0] / T); du = um / Ne0; u = (np.arange(Ne0) + 0.5) * du
    e0 = T * np.sinh(u); de0 = T * np.cosh(u) * du; th0 = np.tanh(e0 / (2.0 * T)); int_th = np.sum(de0 * th0 / e0)

    if mode == "st2":
        A_CC = np.zeros((nb, nb)); A_CC[:, 0] = -0.5 * NW0_ab[:, 0] * int_th; A_CC[:, 1:] = -K_hi_st
        A_CC -= NW0_ab * (2.0 * T * (mult @ dda_Z))[None, :]
        A_Cp = -(NW0_ab @ da_Z.T) * (2.0 * T * mult)[None, :]
        return np.max(np.real(eigvals(np.block([[A_pp, A_pC], [A_Cp, A_CC]]))))

    col0_qp = 0.5 * NV_ab[:, 0] * int_th
    x_om = Om_c / (2.0 * T); cth_om = np.where(x_om > 35.0, 1.0, 1.0 / np.tanh(np.minimum(x_om, 35.0)))
    for io in range(n_om):
        bo_a = NB_ab[:, 0, io]
        if np.max(bo_a) < 1e-15: continue
        o1, o2 = Om_lo[io], Om_hi[io]; A = 0.5 * (th0 + cth_om[io]); B = 0.5 * (cth_om[io] - th0)
        Ip = ((np.log(e0[None, :] + o2 - z_b[:, None]) - np.log(e0[None, :] + o1 - z_b[:, None]))
              + (np.log(e0[None, :] + o2 + z_b[:, None]) - np.log(e0[None, :] + o1 + z_b[:, None])))
        Im = -((np.log(e0[None, :] - o2 - z_b[:, None]) - np.log(e0[None, :] - o1 - z_b[:, None]))
               + (np.log(e0[None, :] - o2 + z_b[:, None]) - np.log(e0[None, :] - o1 + z_b[:, None])))
        col0_qp -= bo_a * (np.real(A[None, :] * Ip + B[None, :] * Im) / (2.0 * e0[None, :]) @ de0)

    A_CC = np.zeros((nb, nb)); A_CC[:, 0] = -col0_qp; A_CC[:, 1:] = -K_hi_qp
    A_CC -= NV_ab * (2.0 * T * (mult @ dda_Z))[None, :]
    A_Cp = -(NV_ab @ da_Z.T) * (2.0 * T * mult)[None, :]

    zm_sq = (eps_b[:, None] - 1j * wm[None, :])**2; zp_sq = (eps_b[:, None] + 1j * wm[None, :])**2
    o1sq = Om_lo[:, None, None]**2; o2sq = Om_hi[:, None, None]**2
    L_ojm = 0.5 * np.real((np.log(o2sq - zm_sq[None, :, :]) - np.log(o1sq - zm_sq[None, :, :]))
                          + (np.log(o2sq - zp_sq[None, :, :]) - np.log(o1sq - zp_sq[None, :, :])))
    t_mult = 2.0 * T * mult
    NB_da = np.einsum('jko,mk->ojm', NB_ab, da_Z)
    A_Cp += np.einsum('ojm,ojm->jm', L_ojm, NB_da) * t_mult[None, :]
    L_dda = np.einsum('ojm,m,mk->ojk', L_ojm, t_mult, dda_Z)
    A_CC += np.einsum('jko,ojk->jk', NB_ab, L_dda)

    # Exact zero-leakage delta-subtracted continuous-spectrum MSC residue
    w_cut = min(0.8 * E_hi[0], 0.5 * w_ph_eV)
    eta_ph = min(0.02 * w_ph_eV, 0.01 * w_cut)
    w_r = np.unique(np.concatenate([[0.0], np.geomspace(max(1e-7, 0.1 * eta_ph), 1e-3, 25), np.geomspace(1e-3, 1.25, 75)]))
    Nw_r = len(w_r); z_r = w_r + 1j * eta_ph
    def f_real(x): return 1.0 / (np.exp(np.clip(x / T, -200.0, 200.0)) + 1.0)
    nB_ph = 0.0 if w_ph_eV / T > 200.0 else 1.0 / (np.exp(w_ph_eV / T) - 1.0)
    Km_r = 1.0 / (w_ph_eV**2 - (w_r[:, None] - 1j * wm[None, :])**2) - 1.0 / (w_ph_eV**2 - (w_r[:, None] + 1j * wm[None, :])**2)
    zZ_r = (z_r + T * lam_ph * w_ph_eV**2 * (1j * np.pi) * (Km_r @ mult)
            + 0.5 * lam_ph * w_ph_eV * (1j * np.pi) * ((nB_ph + f_real(w_ph_eV - w_r)) + (nB_ph + f_real(w_ph_eV + w_r))))
    Kp_r = 1.0 / (w_ph_eV**2 - (w_r[:, None] - 1j * wm[None, :])**2) + 1.0 / (w_ph_eV**2 - (w_r[:, None] + 1j * wm[None, :])**2)
    C_rp = lam_ph * w_ph_eV**2 * Kp_r * wt_ph[None, :]; C_rC = (lam_ph * w_ph_eV**2 * Kp_r) @ w_ph_mk
    def bin_int_real(za):
        ze = za[:, None]
        return (0.5 / ze) * ((np.log(E_hi[None, :] - ze) - np.log(E_lo[None, :] - ze))
                             - (np.log(E_hi[None, :] + ze) - np.log(E_lo[None, :] + ze)))
    g_coef_r = (1j * np.pi) / zZ_r; gC_mat_r = 2.0 * bin_int_real(zZ_r); gC_mat_r[:, -1] += g_coef_r - np.sum(gC_mat_r, axis=1)
    fm_ph = 0.5 * lam_ph * w_ph_eV * (nB_ph + f_real(w_ph_eV - w_r)); fp_ph = 0.5 * lam_ph * w_ph_eV * (nB_ph + f_real(w_ph_eV + w_r))
    def iem(wq, Mr):
        aq = np.abs(wq); idx = np.clip(np.searchsorted(w_r, aq) - 1, 0, Nw_r - 2)
        fr = np.clip((aq - w_r[idx]) / (w_r[idx + 1] - w_r[idx]), 0.0, 1.0); inr = (aq <= w_r[-1]).astype(float)
        v = (1.0 - fr[:, None]) * Mr[idx, :] + fr[:, None] * Mr[idx + 1, :]
        return np.where(wq[:, None] >= 0, v, np.conj(v)) * inr[:, None]
    L_rp, L_rC = C_rp.copy(), C_rC.copy()
    for _ in range(12):
        Gp = g_coef_r[:, None] * L_rp; GC = g_coef_r[:, None] * L_rC + gC_mat_r
        L_rp_n = C_rp + fm_ph[:, None] * iem(w_r - w_ph_eV, Gp) + fp_ph[:, None] * iem(w_r + w_ph_eV, Gp)
        L_rC_n = C_rC + fm_ph[:, None] * iem(w_r - w_ph_eV, GC) + fp_ph[:, None] * iem(w_r + w_ph_eV, GC)
        if np.max(np.abs(L_rp_n - L_rp)) < 1e-6 and np.max(np.abs(L_rC_n - L_rC)) < 1e-6:
            L_rp, L_rC = L_rp_n, L_rC_n; break
        L_rp, L_rC = 0.6 * L_rp_n + 0.4 * L_rp, 0.6 * L_rC_n + 0.4 * L_rC

    x_ep = np.clip(np.where(eps_b == 0.0, 1.0, eps_b / T), 1e-8, 200.0)
    nB_eps = np.where((eps_b == 0.0) | (eps_b / T > 200.0), 0.0, 1.0 / (np.exp(x_ep) - 1.0))
    delta_wt = 0.5 * (np.pi**2) * NB_a0_at_eps * (nB_eps + 0.5)
    A_Cp += (delta_wt / Z_m[0])[:, None] * np.real(L_rp[0:1, :])
    A_CC += (delta_wt / Z_m[0])[:, None] * np.real(L_rC[0:1, :])
    A_CC[:, 0] += delta_wt * (1.0 / Z_m[0] - 1.0)

    bin_Z_r = bin_int_real(zZ_r); bin_0_r = bin_int_real(z_r)
    pole_Z0 = np.where(w_r < w_cut, (0.5j * np.pi) / (Z_m[0] * z_r), 0.0)
    pole_0 = np.where(w_r < w_cut, (0.5j * np.pi) / z_r, 0.0)
    bin_Z_reg = bin_Z_r.copy(); bin_Z_reg[:, 0] -= pole_Z0
    dbin_reg = bin_Z_r - bin_0_r; dbin_reg[:, 0] -= (pole_Z0 - pole_0)
    dLrp_pole = (L_rp - L_rp[0:1, :]) * pole_Z0[:, None]; dLrC_pole = (L_rC - L_rC[0:1, :]) * pole_Z0[:, None]
    for io in range(n_om):
        om = Om_c[io]
        nBo = 0.0 if om / T > 200.0 else 1.0 / (np.exp(om / T) - 1.0)
        fm_o = dOm[io] * (nBo + f_real(om - eps_b)); fp_o = dOm[io] * (nBo + f_real(om + eps_b))
        if np.max(np.abs(fm_o)) < 1e-8 and np.max(np.abs(fp_o)) < 1e-8: continue
        NB_o = NB_ab[:, :, io]
        Lrp_m, Lrp_p = iem(eps_b - om, L_rp), iem(eps_b + om, L_rp)
        LrC_m, LrC_p = iem(eps_b - om, L_rC), iem(eps_b + om, L_rC)
        bz_m, bz_p = iem(eps_b - om, bin_Z_reg), iem(eps_b + om, bin_Z_reg)
        db_m, db_p = iem(eps_b - om, dbin_reg), iem(eps_b + om, dbin_reg)
        dLp_m, dLp_p = iem(eps_b - om, dLrp_pole), iem(eps_b + om, dLrp_pole)
        dLC_m, dLC_p = iem(eps_b - om, dLrC_pole), iem(eps_b + om, dLrC_pole)
        c_m, c_p = np.sum(NB_o * bz_m, axis=1), np.sum(NB_o * bz_p, axis=1)
        A_Cp += np.real((fm_o * c_m)[:, None] * Lrp_m + (fp_o * c_p)[:, None] * Lrp_p + (fm_o * NB_o[:, 0])[:, None] * dLp_m + (fp_o * NB_o[:, 0])[:, None] * dLp_p)
        A_CC += np.real((fm_o * c_m)[:, None] * LrC_m + (fp_o * c_p)[:, None] * LrC_p + (fm_o * NB_o[:, 0])[:, None] * dLC_m + (fp_o * NB_o[:, 0])[:, None] * dLC_p
                        + NB_o * (fm_o[:, None] * db_m + fp_o[:, None] * db_p))

    M = np.block([[A_pp, A_pC], [A_Cp, A_CC]])
    if return_vec:
        ev, vec = np.linalg.eig(M); idx = np.argmax(np.real(ev))
        v = np.real(vec[:, idx]); v /= v[0]
        return float(np.real(ev[idx])), v[:len(wm)], v[len(wm):], wm, Z_m, T
    return np.max(np.real(eigvals(M)))


def solve_rtg_Tc(cache, w_ph_eV, lam_ph, mode):
    if eval_rtg_max_eig(cache, w_ph_eV, lam_ph, 1e-4, mode) < 1.0:
        return 0.0
    if eval_rtg_max_eig(cache, w_ph_eV, lam_ph, 50.0, mode) > 1.0:
        return 50000.0
    return np.exp(brentq(lambda x: eval_rtg_max_eig(cache, w_ph_eV, lam_ph, np.exp(x), mode) - 1.0,
                         np.log(1e-4), np.log(50.0), xtol=2e-3)) * 1e3


def infer_rtg_mu_star(w_ph_eV, lam_ph, Tc_mK, use_25_cut=False):
    """Exact effective Morel-Anderson mu* at scale w_ph_eV matching Tc_mK."""
    if Tc_mK <= 0.15:
        return np.nan
    T = Tc_mK * 1e-3 * kB; w_cut_use = max(0.50, 5.0 * w_ph_eV)
    m_ex = np.arange(45); w_ex = (2 * m_ex + 1) * np.pi * T
    m_max = max(50, int(w_cut_use / (2.0 * np.pi * T)))
    edges = np.unique(np.round(np.geomspace(45, m_max, 55)).astype(int))
    wg, mg = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        if b <= a: continue
        wg.append((2 * (0.5 * (a + b - 1)) + 1) * np.pi * T); mg.append(float(b - a))
    wm = np.concatenate([w_ex, wg]); mult = np.concatenate([np.ones(len(m_ex)), mg])
    dm = wm[:, None] - wm[None, :]; sm = wm[:, None] + wm[None, :]
    L_p = lam_ph * (w_ph_eV**2 / (dm**2 + w_ph_eV**2) + w_ph_eV**2 / (sm**2 + w_ph_eV**2))
    L_m = lam_ph * (w_ph_eV**2 / (dm**2 + w_ph_eV**2) - w_ph_eV**2 / (sm**2 + w_ph_eV**2))
    Z_m = 1.0 + (np.pi * T / wm) * (L_m @ mult)
    wt_ph = mult * (np.pi * T) / (wm * Z_m)
    if use_25_cut:
        w_c_mu = 2.5 * w_ph_eV
        mask_c = (wm <= w_c_mu).astype(float)
        C_blk = mask_c[:, None] * mask_c[None, :]
        w_act = np.max(wm[wm <= w_c_mu]) + np.pi * T
    else:
        C_blk = np.ones((len(wm), len(wm)))
        w_act = (2 * edges[-1]) * np.pi * T
    def fm(mc): return np.max(np.real(eigvals((L_p - 2.0 * mc * C_blk) * wt_ph[None, :]))) - 1.0
    if fm(0.0) < 0: return -0.001
    hi = 1.0
    while fm(hi) > 0 and hi < 256.0: hi *= 2.0
    if fm(hi) > 0: return np.nan
    mc = brentq(fm, 0.0, hi, xtol=1e-5)
    return mc / (1.0 + mc * np.log(max(w_act / w_ph_eV, 1.0)))


def rtg_kl_check(data):
    """Exact 2D static RPA Kohn-Luttinger check on 6-band RTG FS."""
    D1, mu, gamma_fl, EF, N1_EF = data["D1"], data["mu"], data["gamma_fl"], data["EF"], data["N1_EF"]
    Nk_kl = 56; ks_kl = np.linspace(-0.48, 0.48, Nk_kl, endpoint=False); dk_kl = ks_kl[1] - ks_kl[0]
    KXk, KYk = np.meshgrid(ks_kl, ks_kl, indexing='ij')
    Ek, Uk = np.linalg.eigh(H_rtg_6band(KXk, KYk, D1, tau=1))
    Evk, Uvk = Ek[:, :, 2], Uk[:, :, :, 2]; dk2_k = (dk_kl / (2.0 * np.pi))**2
    T_kl = 0.5 * kB; fk = 1.0 / (np.exp(np.clip((Evk - mu) / T_kl, -100, 100)) + 1.0)
    wk_2d = np.exp(-0.5 * ((Evk - mu) / 0.00045)**2) / (np.sqrt(2.0 * np.pi) * 0.00045)
    ix, iy = np.where(wk_2d > 0.12 * np.max(wk_2d))
    if len(ix) > 220:
        st = len(ix) // 200 + 1; ix, iy = ix[::st], iy[::st]
    kx_c, ky_c, u_c = KXk[ix, iy], KYk[ix, iy], Uvk[ix, iy, :]
    w_c_fs = wk_2d[ix, iy] * (N1_EF / np.sum(wk_2d[ix, iy])); sq_w = np.sqrt(w_c_fs)
    qx_m, qy_m = kx_c[:, None] - kx_c[None, :], ky_c[:, None] - ky_c[None, :]
    q_m = np.hypot(qx_m, qy_m); ov_kl = np.abs(u_c.conj() @ u_c.T)**2
    sx_m, sy_m = np.round(qx_m / dk_kl).astype(int), np.round(qy_m / dk_kl).astype(int)
    canon, ush = {}, []
    for sxi, syi in zip(sx_m.ravel(), sy_m.ravel()):
        if sxi < 0 or (sxi == 0 and syi < 0): sxi, syi = -sxi, -syi
        if (sxi, syi) not in canon:
            canon[(sxi, syi)] = len(ush); ush.append((sxi, syi))
    Pi_u = np.zeros(len(ush))
    for iu, (sx, sy) in enumerate(ush):
        if sx == 0 and sy == 0:
            Pi_u[iu] = gamma_fl * np.sum(fk * (1.0 - fk) / T_kl) * dk2_k; continue
        x1, x2 = slice(max(0, -sx), min(Nk_kl, Nk_kl - sx)), slice(max(0, sx), min(Nk_kl, Nk_kl + sx))
        y1, y2 = slice(max(0, -sy), min(Nk_kl, Nk_kl - sy)), slice(max(0, sy), min(Nk_kl, Nk_kl + sy))
        dEk = Evk[x1, y1] - Evk[x2, y2]
        ovk = np.abs(np.sum(np.conj(Uvk[x1, y1, :]) * Uvk[x2, y2, :], axis=-1))**2
        m0 = np.abs(dEk) < 1e-7
        tm = np.where(m0, fk[x1, y1] * (1.0 - fk[x1, y1]) / T_kl, -(fk[x1, y1] - fk[x2, y2]) / np.where(m0, 1.0, dEk))
        Pi_u[iu] = gamma_fl * np.sum(ovk * tm) * dk2_k
    Pi_mat = np.zeros_like(q_m)
    for i in range(len(ix)):
        for j in range(len(ix)):
            sxi, syi = sx_m[i, j], sy_m[i, j]
            if sxi < 0 or (sxi == 0 and syi < 0): sxi, syi = -sxi, -syi
            Pi_mat[i, j] = Pi_u[canon[(sxi, syi)]]
    def solve_kl(eps_bg, d_nm):
        V0 = np.where(q_m < 1e-6, e2_2pi * d_nm / eps_bg, (e2_2pi / (eps_bg * np.maximum(q_m, 1e-9))) * np.tanh(q_m * d_nm))
        W = V0 / (1.0 + V0 * Pi_mat)
        K = -(sq_w[:, None] * sq_w[None, :]) * ov_kl * W; K = 0.5 * (K + K.T)
        lam = eigvalsh(K)[-1]
        return lam, ((EF / kB) * np.exp(-1.0 / lam) * 1e3 if lam > 0.02 else 0.0)
    return solve_kl(4.0, 20.0), solve_kl(16.0, 20.0), solve_kl(4.0, 0.5)


def run_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: 6-BAND RTG — EXACT Re phi^C(|eps|) s-qpGW, 2610.18286 SM7 mu*, & SWEEPS")
    print("=" * 78)

    # [2A] Build SC1 (gamma=4) & SC2 (gamma=2) 6-band datasets + plasmons + KL
    sc1 = build_rtg_sym_data(0.030, -1.85, 4)
    sc2 = build_rtg_sym_data(0.020, -0.55, 2)
    c_sc1_4_20 = build_rtg_coulomb_cache(sc1, 4.0, 20.0)
    c_sc2_4_20 = build_rtg_coulomb_cache(sc2, 4.0, 20.0)

    for lbl, d, c in [("RTG SC1 (gamma=4)", sc1, c_sc1_4_20), ("RTG SC2 (gamma=2)", sc2, c_sc2_4_20)]:
        pl_s = ", ".join(f"q={q:.2f}:{wp*1e3:.1f}meV({wp/d['EF']:.1f}EF)" for q, wp in d["w_pl_dict"].items())
        print(f"\n  [2A] {lbl}: EF={d['EF']*1e3:.2f} meV (TF={d['EF']/kB:.1f} K), N1={d['N1_EF']:.3f} eV^-1 nm^-2, "
              f"B3={d['sub_wt'][5]:.3f}, lam_ac={d['lam_ac']:.3f}, w_ac={d['w_ac']*1e3:.2f} meV")
        print(f"       6-band real-axis plasmons (eps=4, d=20nm): {pl_s}")
        print(f"       Intravalley mu_stat(eps=4, d=20nm)={c['mu_stat']:.4f}, <1/eps_el^2>={c['inv_eps2']:.4f}")
        kl4, kl16, kl05 = rtg_kl_check(d)
        print(f"       Static RPA KL: (eps=4,d=20) lam={kl4[0]:.4f} (Tc~{kl4[1]:.1f}mK); (eps=16) {kl16[0]:.4f}; (d=0.5nm) {kl05[0]:.4f}")
        assert kl16[0] < kl4[0] and kl05[0] < kl4[0]
        d["lam_KL"] = kl4[0]
    assert abs(sc1["EF"] / kB - 49.8) < 3.0 and sc2["lam_KL"] > 1.8 * sc1["lam_KL"]

    # [2B] POINT 2: Faithful computation of arXiv:2610.18286 SM Sec. 7 actual INTERVALLEY mu*
    #      (W(K-K'), eps=16 RTG, eps=20 R4G, d=20 nm, omega_log) — cleanly separated from
    #      comparing two static reductions of our own intravalley mu_stat at eps=4!
    print("\n  [2B] Point 2 — Faithful arXiv:2610.18286 SM Sec. 7 Actual Intervalley mu* (W(K-K'), d=20nm):")
    V0_rtg_16 = (e2_2pi / (16.0 * q_KKp)) * np.tanh(q_KKp * 20.0)
    V0_r4g_20 = (e2_2pi / (20.0 * q_KKp)) * np.tanh(q_KKp * 20.0)
    Nk_iv = 160; k1_iv = np.linspace(-0.50, 0.50, Nk_iv); dk_iv = k1_iv[1] - k1_iv[0]; wt_iv = (dk_iv / (2.0 * np.pi))**2
    KXi, KYi = np.meshgrid(k1_iv, k1_iv, indexing='ij')
    Ek, Uk = np.linalg.eigh(H_rtg_6band(KXi, KYi, 0.030, tau=1))
    Ekp, Ukp = np.linalg.eigh(H_rtg_6band(KXi, KYi, 0.030, tau=-1))
    Ev_K, Uv_K, Ev_Kp, Uv_Kp = Ek[:, :, 2], Uk[:, :, :, 2], Ekp[:, :, 2], Ukp[:, :, :, 2]
    Ev_s = np.sort(Ev_K.ravel())[::-1]; mu_iv = Ev_s[int(round((1.85 * 0.01 / 4.0) / wt_iv))]
    wK = np.exp(-0.5 * ((Ev_K - mu_iv) / 0.00035)**2) / (np.sqrt(2.0 * np.pi) * 0.00035)
    wKp = np.exp(-0.5 * ((Ev_Kp - mu_iv) / 0.00035)**2) / (np.sqrt(2.0 * np.pi) * 0.00035)
    N1_iv = np.sum(wK) * wt_iv
    mK, mKp = wK > 0.05 * np.max(wK), wKp > 0.05 * np.max(wKp)
    ov_KKp_rtg = np.sum((wK[mK] / np.sum(wK[mK]))[:, None] * (wKp[mKp] / np.sum(wKp[mKp]))[None, :] * np.abs(Uv_K[mK] @ Uv_Kp[mKp].conj().T)**2)
    fK = 1.0 / (np.exp(np.clip((Ev_K - mu_iv) / 0.0003, -100, 100)) + 1.0)
    fKp = 1.0 / (np.exp(np.clip((Ev_Kp - mu_iv) / 0.0003, -100, 100)) + 1.0)
    dEi = Ev_K - Ev_Kp; ov_kk = np.abs(np.sum(np.conj(Uv_K) * Uv_Kp, axis=-1))**2; m0i = np.abs(dEi) < 1e-7
    Pi1_KKp = np.sum(ov_kk * np.where(m0i, fK * (1.0 - fK) / 0.0003, -(fK - fKp) / np.where(m0i, 1.0, dEi))) * wt_iv
    W_KKp_rtg = V0_rtg_16 / (1.0 + 4.0 * Pi1_KKp * V0_rtg_16)
    mu_KKp_rtg = N1_iv * ov_KKp_rtg * W_KKp_rtg
    ms_2610_rtg_20 = mu_KKp_rtg / (1.0 + mu_KKp_rtg * np.log(9.3 / 0.020))
    ms_2610_rtg_165 = mu_KKp_rtg / (1.0 + mu_KKp_rtg * np.log(9.3 / 0.165))
    # Stoner-enhanced RTG HM SC1 peak from 2610.18286 Fig. 1a: rho~5.0 -> N(EF)=2.5 eV^-1 nm^-2
    # Evaluated strictly from the computed 6-band intervalley overlap ov_KKp_rtg and Pi1_KKp / N1_iv (zero ad-hoc constants)
    Pi1_over_N1_rtg = Pi1_KKp / N1_iv
    W_st_rtg = V0_rtg_16 / (1.0 + (2.0 * Pi1_over_N1_rtg * 2.5) * V0_rtg_16)
    mu_st_rtg = 2.5 * ov_KKp_rtg * W_st_rtg
    ms_st_rtg_150_3 = mu_st_rtg / (1.0 + mu_st_rtg * np.log(9.3 / 0.150))
    ms_st_rtg_150_6 = mu_st_rtg / (1.0 + mu_st_rtg * np.log(18.6 / 0.150))
    # R4G SM Sec. 7 intervalley mu* at eps=20, d=20 nm (8-band SWMcC, D1=65 meV, n=0.52e12, QM gamma=1 & Stoner HM N=2-3)
    E4k, U4k = np.linalg.eigh(H_r4g_8band(KXi, KYi, 0.065, tau=1))
    E4kp, U4kp = np.linalg.eigh(H_r4g_8band(KXi, KYi, 0.065, tau=-1))
    Ec4_K, Uc4_K, Ec4_Kp, Uc4_Kp = E4k[:, :, 4], U4k[:, :, :, 4], E4kp[:, :, 4], U4kp[:, :, :, 4]
    mu4_iv = np.sort(Ec4_K.ravel())[int(round(0.52 * 0.01 / wt_iv))]
    w4K = np.exp(-0.5 * ((Ec4_K - mu4_iv) / 0.0004)**2) / (np.sqrt(2.0 * np.pi) * 0.0004)
    w4Kp = np.exp(-0.5 * ((Ec4_Kp - mu4_iv) / 0.0004)**2) / (np.sqrt(2.0 * np.pi) * 0.0004)
    N1_4iv = np.sum(w4K) * wt_iv; m4K, m4Kp = w4K > 0.05 * np.max(w4K), w4Kp > 0.05 * np.max(w4Kp)
    ov_KKp_r4g = np.sum((w4K[m4K] / np.sum(w4K[m4K]))[:, None] * (w4Kp[m4Kp] / np.sum(w4Kp[m4Kp]))[None, :] * np.abs(Uc4_K[m4K] @ Uc4_Kp[m4Kp].conj().T)**2)
    f4K = 1.0 / (np.exp(np.clip((Ec4_K - mu4_iv) / 0.0003, -100, 100)) + 1.0)
    f4Kp = 1.0 / (np.exp(np.clip((Ec4_Kp - mu4_iv) / 0.0003, -100, 100)) + 1.0)
    dE4i = Ec4_K - Ec4_Kp; ov4_kk = np.abs(np.sum(np.conj(Uc4_K) * Uc4_Kp, axis=-1))**2; m40i = np.abs(dE4i) < 1e-7
    Pi1_4KKp = np.sum(ov4_kk * np.where(m40i, f4K * (1.0 - f4K) / 0.0003, -(f4K - f4Kp) / np.where(m40i, 1.0, dE4i))) * wt_iv
    W_KKp_r4g = V0_r4g_20 / (1.0 + Pi1_4KKp * V0_r4g_20)
    mu_KKp_r4g = N1_4iv * ov_KKp_r4g * W_KKp_r4g
    ms_2610_r4g_150 = mu_KKp_r4g / (1.0 + mu_KKp_r4g * np.log(9.3 / 0.150))
    # Two static reductions of OUR OWN intravalley mu_stat = 0.2062 (eps=4, d=20nm):
    def closed_form_mu_star_stat(cache_in, w_eV):
        wt = np.geomspace(w_eV, 40.0, 200)
        da = (np.arctan(cache_in["E_hi"][:, None] / wt[None, :]) - np.arctan(cache_in["E_lo"][:, None] / wt[None, :])) / wt[None, :]
        I_st = (1.0 / np.pi) * np.sum(np.sum(cache_in["Nov_clean"][:, None] * cache_in["W_bin_nu"][:, 0:1] * da, axis=0) * np.gradient(wt))
        W_dyn = np.array([np.interp(wt, cache_in["nu_rpa"], cache_in["W_bin_nu"][ib, :]) for ib in range(cache_in["nb"])])
        I_qp = (1.0 / np.pi) * np.sum(np.sum(cache_in["Nov_clean"][:, None] * W_dyn * da, axis=0) * np.gradient(wt))
        ms_log = cache_in["mu_stat"] / (1.0 + cache_in["mu_stat"] * np.log(9.3 / w_eV))
        return ms_log, cache_in["mu_stat"] / (1.0 + I_st), cache_in["mu_stat"] / (1.0 + I_qp)

    ms_log_ac, ms_6b_st_ac, ms_6b_co_ac = closed_form_mu_star_stat(c_sc1_4_20, sc1["w_ac"])
    ms_log_20, ms_6b_st_20, ms_6b_co_20 = closed_form_mu_star_stat(c_sc1_4_20, 0.020)
    print(f"       |K-K'|={q_KKp:.4f} nm^-1: V0_RTG(eps=16)={V0_rtg_16:.5f}, V0_R4G(eps=20)={V0_r4g_20:.5f} eV*nm^2")
    print(f"       RTG non-int SC1 (gamma=4, eps=16): <|Lam_KK'|^2>={ov_KKp_rtg:.4f}, W(K-K')={W_KKp_rtg:.5f}, "
          f"mu_KK'={mu_KKp_rtg:.5f} -> mu*(20..165 meV, 3g0)={ms_2610_rtg_20:.5f}..{ms_2610_rtg_165:.5f}")
    print(f"       RTG Stoner HM peak (2610 Fig.1a, N=2.5, eps=16): W={W_st_rtg:.5f}, mu={mu_st_rtg:.4f} -> "
          f"mu*(150meV, 3g0)={ms_st_rtg_150_3:.4f} (6g0: {ms_st_rtg_150_6:.4f}) [matches 2610 Fig.S6!]")
    print(f"       R4G QM (gamma=1, eps=20): <|Lam_KK'|^2>={ov_KKp_r4g:.4f}, W(K-K')={W_KKp_r4g:.5f}, "
          f"mu_KK'={mu_KKp_r4g:.5f} -> mu*(150meV, 3g0)={ms_2610_r4g_150:.5f}")
    print(f"       Separately — two static reductions of OUR intravalley mu_stat={c_sc1_4_20['mu_stat']:.4f} (eps=4, d=20nm):")
    print(f"         w_ac=5.43 meV: const-DOS log(9.3eV)={ms_log_ac:.4f} vs 6-band RPA={ms_6b_st_ac:.4f} ({ms_6b_st_ac/ms_log_ac:.2f}x); closed-form const-phiC(0)={ms_6b_co_ac:.4f}")
    print(f"         w_ph=20.0 meV: const-DOS log(9.3eV)={ms_log_20:.4f} vs 6-band RPA={ms_6b_st_20:.4f} ({ms_6b_st_20/ms_log_20:.2f}x); closed-form const-phiC(0)={ms_6b_co_20:.4f}")
    assert 0.011 < ms_2610_rtg_20 < 0.014 and 0.038 < ms_st_rtg_150_3 < 0.056 and 0.030 < ms_2610_r4g_150 < 0.045

    # [2C] POINT 1: Zero-leakage exact Re phi^C(|eps|) MSC solver + Pure-Matsubara Pade self-check
    print("\n  [2C] Point 1 — Zero-Leakage Exact Re phi^C(|eps|) s-qpGW vs Pure-Matsubara Pade Audit (RTG SC1, eps=4, d=20nm):")
    for w_meV, lam_t in [(5.43, 0.36), (20.0, 0.36), (165.0, 0.30)]:
        w_eV = w_meV * 1e-3
        Tc_fu = solve_rtg_Tc(c_sc1_4_20, w_eV, lam_t, "full")
        ev_chk, vph, pC, wm, Z_m, T_tc = eval_rtg_max_eig(c_sc1_4_20, w_eV, lam_t, Tc_fu * 1e-3, "full", return_vec=True)
        # Pure-Matsubara + Pade audit at bins 0, 2, 4, 7, 11
        m_ex2 = np.arange(80); w_ex2 = (2 * m_ex2 + 1) * np.pi * T_tc
        m_max2 = int(10.0 / (2.0 * np.pi * T_tc))
        ed2 = np.unique(np.round(np.geomspace(80, m_max2, 120)).astype(int))
        wg2, mg2 = [], []
        for a, b in zip(ed2[:-1], ed2[1:]):
            if b <= a: continue
            wg2.append((2 * (0.5 * (a + b - 1)) + 1) * np.pi * T_tc); mg2.append(float(b - a))
        wm2 = np.concatenate([w_ex2, wg2]); mult2 = np.concatenate([np.ones(len(m_ex2)), mg2])
        Z2 = np.interp(wm2, wm, Z_m, right=1.0); vph2 = np.interp(wm2, wm, vph, right=0.0); wZ2 = wm2 * Z2
        da_Z2 = (np.arctan(c_sc1_4_20["E_hi"][None, :] / wZ2[:, None]) - np.arctan(c_sc1_4_20["E_lo"][None, :] / wZ2[:, None])) / wZ2[:, None]
        k_pd = np.unique(np.concatenate([np.arange(20), np.round(np.geomspace(20, min(6000, m_max2 // 4), 25)).astype(int)]))
        w_kp = (2 * k_pd + 1) * np.pi * T_tc; z_kp = 1j * w_kp
        max_rel_pd = 0.0
        for a_b in [0, 2, 4, 7, 11]:
            mat_v = np.zeros(len(w_kp), dtype=np.complex128)
            for ik, wk in enumerate(w_kp):
                nm_a, np_a = np.abs(wk - wm2), np.abs(wk + wm2)
                sv = 0.0
                for b_b in range(c_sc1_4_20["nb"]):
                    Bo = c_sc1_4_20["NB_ab"][a_b, b_b, :]
                    Wm = c_sc1_4_20["NV_ab"][a_b, b_b] - np.sum(Bo[:, None] * np.log((c_sc1_4_20["Om_hi"][:, None]**2 + nm_a[None, :]**2) / (c_sc1_4_20["Om_lo"][:, None]**2 + nm_a[None, :]**2)), axis=0)
                    Wp = c_sc1_4_20["NV_ab"][a_b, b_b] - np.sum(Bo[:, None] * np.log((c_sc1_4_20["Om_hi"][:, None]**2 + np_a[None, :]**2) / (c_sc1_4_20["Om_lo"][:, None]**2 + np_a[None, :]**2)), axis=0)
                    sv -= np.sum((2.0 * T_tc * mult2) * 0.5 * (Wm + Wp) * da_Z2[:, b_b] * (vph2 + pC[b_b]))
                mat_v[ik] = sv
            ac = pade_coeffs(z_kp, mat_v)
            ea = c_sc1_4_20["eps_b"][a_b]
            pd = np.real(pade_eval(np.array([ea + 1j * max(1e-6, 0.01 * ea)]), z_kp, ac)[0])
            max_rel_pd = max(max_rel_pd, abs(pC[a_b] - pd) / max(abs(pd), 0.1))
        ms_fu = infer_rtg_mu_star(w_eV, lam_t, Tc_fu)
        print(f"       w_ph={w_meV:6.2f} meV, lam={lam_t:.2f}: Tc_FULL={Tc_fu:7.2f} mK (mu*_FULL={ms_fu:.4f}), "
              f"max |phi_MSC - phi_Pade|/|phi_Pade| = {max_rel_pd*100:.2f}%")
        assert max_rel_pd < 0.045

    # RTG SC1 screening sweeps (eps_bg and d) at assumed (lam_tot=0.36, w_ph=20 meV) comparing ALL 4 methods!
    print("\n  [2D] RTG SC1 Screening Sweeps at Assumed Reference (lam_tot=0.36, w_ph=20 meV):")
    print("       eps(d=20nm) | Tc_st1d  Tc_st2d  Tc_const  Tc_FULL (mK) | mu*_st2  mu*_const  mu*_FULL")
    Tc_fu_eps, Tc_st2_eps = [], []
    for eps_v in [2.0, 4.0, 6.0, 10.0, 16.0, 30.0, 60.0]:
        cc = c_sc1_4_20 if eps_v == 4.0 else build_rtg_coulomb_cache(sc1, eps_v, 20.0)
        t1 = solve_rtg_Tc(cc, 0.020, 0.36, "st1"); t2 = solve_rtg_Tc(cc, 0.020, 0.36, "st2")
        tc = solve_rtg_Tc(cc, 0.020, 0.36, "co");  tf = solve_rtg_Tc(cc, 0.020, 0.36, "full")
        m2 = infer_rtg_mu_star(0.020, 0.36, t2); mc = infer_rtg_mu_star(0.020, 0.36, tc); mf = infer_rtg_mu_star(0.020, 0.36, tf)
        Tc_fu_eps.append(tf); Tc_st2_eps.append(t2)
        print(f"          {eps_v:5.1f}    | {t1:7.2f}  {t2:7.2f}   {tc:7.2f}   {tf:7.2f}     |  {m2:6.4f}    {mc:6.4f}    {mf:6.4f}")
    assert all(Tc_st2_eps[i] < Tc_st2_eps[i + 1] for i in range(len(Tc_st2_eps) - 1))
    assert Tc_fu_eps[1] < Tc_fu_eps[0] and Tc_fu_eps[1] < Tc_fu_eps[-1]  # True interior minimum at eps_* ~ 4!

    print("       d(nm,eps=4) | Tc_st1d  Tc_st2d  Tc_const  Tc_FULL (mK) | mu*_st2  mu*_const  mu*_FULL")
    Tc_fu_d, Tc_st2_d = [], []
    for d_v in [40.0, 20.0, 10.0, 5.0, 3.0, 2.0, 1.0, 0.5]:
        cc = c_sc1_4_20 if d_v == 20.0 else build_rtg_coulomb_cache(sc1, 4.0, d_v)
        t1 = solve_rtg_Tc(cc, 0.020, 0.36, "st1"); t2 = solve_rtg_Tc(cc, 0.020, 0.36, "st2")
        tc = solve_rtg_Tc(cc, 0.020, 0.36, "co");  tf = solve_rtg_Tc(cc, 0.020, 0.36, "full")
        m2 = infer_rtg_mu_star(0.020, 0.36, t2); mc = infer_rtg_mu_star(0.020, 0.36, tc); mf = infer_rtg_mu_star(0.020, 0.36, tf)
        Tc_fu_d.append(tf); Tc_st2_d.append(t2)
        print(f"          {d_v:5.1f}    | {t1:7.2f}  {t2:7.2f}   {tc:7.2f}   {tf:7.2f}     |  {m2:6.4f}    {mc:6.4f}    {mf:6.4f}")
    assert all(Tc_st2_d[i] < Tc_st2_d[i + 1] for i in range(len(Tc_st2_d) - 1))
    assert Tc_fu_d[2] < Tc_fu_d[0] and Tc_fu_d[2] < Tc_fu_d[-1]  # True interior minimum at d_* ~ 10 nm!

    # [2E] POINT 3: Parametric (lambda_tot, omega_ph) sweep & exact viability thresholds for Tc = 100 mK + RTG SC2
    print("\n  [2E] Point 3 — Exact Viability Thresholds lambda_min for RTG SC1 Tc = 100 mK (eps=4, d=20nm):")
    for w_meV in [5.43, 20.0, 165.0]:
        w_eV = w_meV * 1e-3
        l_s2 = brentq(lambda l: eval_rtg_max_eig(c_sc1_4_20, w_eV, l, 0.100, "st2") - 1.0, 0.15, 0.65, xtol=1e-4)
        l_co = brentq(lambda l: eval_rtg_max_eig(c_sc1_4_20, w_eV, l, 0.100, "co")  - 1.0, 0.15, 0.65, xtol=1e-4)
        l_fu = brentq(lambda l: eval_rtg_max_eig(c_sc1_4_20, w_eV, l, 0.100, "full")- 1.0, 0.15, 0.65, xtol=1e-4)
        print(f"       w_ph={w_meV:6.2f} meV: lam_min(st2d)={l_s2:.4f} (mu*={infer_rtg_mu_star(w_eV,l_s2,100):.4f}), "
              f"lam_min(const)={l_co:.4f} (mu*={infer_rtg_mu_star(w_eV,l_co,100):.4f}), "
              f"lam_min(FULL_Re)={l_fu:.4f} (mu*={infer_rtg_mu_star(w_eV,l_fu,100):.4f})")
        if abs(w_meV - 5.43) < 0.1:
            assert l_co < l_fu < l_s2 and l_fu > 0.38  # Acoustic: FULL still beats static, pure acoustic (0.198/0.277) fails!
        elif abs(w_meV - 20.0) < 0.1:
            assert l_fu > l_s2 > l_co                 # 20 meV: real-axis unscreening reverses enhancement!

    print("\n       RTG SC1 Parametric (lambda_tot, omega_ph) Sweep (eps=4, d=20nm):")
    for w_meV, lam_list in [(5.43, [0.198, 0.277, 0.32, 0.36, 0.42, 0.50]),
                            (20.0, [0.198, 0.277, 0.30, 0.36, 0.42, 0.50]),
                            (165.0, [0.25, 0.30, 0.36])]:
        w_eV = w_meV * 1e-3
        print(f"       --- w_ph = {w_meV} meV ---")
        for lv in lam_list:
            t2 = solve_rtg_Tc(c_sc1_4_20, w_eV, lv, "st2")
            tc = solve_rtg_Tc(c_sc1_4_20, w_eV, lv, "co")
            tf = solve_rtg_Tc(c_sc1_4_20, w_eV, lv, "full")
            m2 = infer_rtg_mu_star(w_eV, lv, t2); mc = infer_rtg_mu_star(w_eV, lv, tc); mf = infer_rtg_mu_star(w_eV, lv, tf)
            print(f"         lam={lv:5.3f} | Tc_st2={t2:7.2f}, Tc_const={tc:7.2f}, Tc_FULL={tf:7.2f} mK "
                  f"| mu*_st2={m2:6.4f}, mu*_const={mc:6.4f}, mu*_FULL={mf:6.4f}")

    print("\n       RTG SC2 (gamma=2, D1=20meV, ne=-0.55e12, eps=4, d=20nm) Exact Re phi^C(|eps|) Comparison [mu* on 2.5*w_ph cutoff]:")
    sc1_25_ac = infer_rtg_mu_star(0.00543, 0.36, solve_rtg_Tc(c_sc1_4_20, 0.00543, 0.36, "full"), use_25_cut=True)
    for w_meV, lv in [(4.82, 0.274), (4.82, 0.50), (4.82, 0.60), (20.0, 0.36), (20.0, 0.50)]:
        w_eV = w_meV * 1e-3
        t2 = solve_rtg_Tc(c_sc2_4_20, w_eV, lv, "st2")
        tc = solve_rtg_Tc(c_sc2_4_20, w_eV, lv, "co")
        tf = solve_rtg_Tc(c_sc2_4_20, w_eV, lv, "full")
        m2 = infer_rtg_mu_star(w_eV, lv, t2, use_25_cut=True)
        mc = infer_rtg_mu_star(w_eV, lv, tc, use_25_cut=True)
        mf = infer_rtg_mu_star(w_eV, lv, tf, use_25_cut=True)
        print(f"         SC2 w={w_meV:5.2f}meV, lam={lv:.3f} | Tc_st2={t2:7.2f}, Tc_const={tc:7.2f}, Tc_FULL={tf:7.2f} mK "
              f"| mu*_st2={m2:6.4f}, mu*_const={mc:6.4f}, mu*_FULL={mf:6.4f}")
        if abs(w_meV - 4.82) < 0.1 and abs(lv - 0.60) < 0.01:
            print(f"         [Matched 2.5*w_ph cutoff ratio]: SC2 mu*_FULL={mf:.4f} vs SC1={sc1_25_ac:.4f} ({mf/sc1_25_ac:.2f}x)")
            assert mf > 0.25 and mf / sc1_25_ac > 1.9 and tf > t2 and tf < tc  # SC2 mu*_FULL ~ 2x SC1 on matched cutoff!


# ==============================================================================
# MODULE 3: EXACT 8-BAND R4G QUARTER METAL (gamma=1) & 1/N INTERLAYER THEOREM
# ==============================================================================
def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: EXACT 8-BAND R4G QUARTER METAL (gamma=1) & 1/N INTERLAYER THEOREM")
    print("=" * 78)
    Delta1, n_e_target = 0.065, 0.52
    Nk = 96; k_max = 0.55; ks = np.linspace(-k_max, k_max, Nk, endpoint=False); dk = ks[1] - ks[0]
    KX, KY = np.meshgrid(ks, ks, indexing='ij')
    evals, evecs = np.linalg.eigh(H_r4g_8band(KX, KY, Delta1, tau=1))
    dk2 = (dk / (2.0 * np.pi))**2; Ec, uc = evals[:, :, 4], evecs[:, :, :, 4]
    mu = np.sort(Ec.ravel())[int(round(n_e_target * 0.01 / dk2))]; EF = mu - np.min(Ec)
    w_2d = np.exp(-0.5 * ((Ec - mu) / 0.0005)**2) / (np.sqrt(2.0 * np.pi) * 0.0005); N1_EF = np.sum(w_2d) * dk2
    ix, iy = np.where(w_2d > 0.15 * np.max(w_2d))
    if len(ix) > 260:
        st = len(ix) // 250 + 1; ix, iy = ix[::st], iy[::st]
    kx_fs, ky_fs, u_fs = KX[ix, iy], KY[ix, iy], uc[ix, iy, :]
    w_fs = w_2d[ix, iy] * (N1_EF / np.sum(w_2d[ix, iy])); sq_w = np.sqrt(w_fs)
    sub_w = np.sum((w_fs / N1_EF)[:, None] * np.abs(u_fs)**2, axis=0)
    k_rms = np.sqrt(np.sum((w_fs / N1_EF) * (kx_fs**2 + ky_fs**2))); w_ac = 2.0 * hbar_vs * k_rms

    U00, U10, U11, U01 = uc[:-1, :-1], uc[1:, :-1], uc[1:, 1:], uc[:-1, 1:]
    Om_B = np.angle(np.sum(np.conj(U00) * U10, axis=-1) * np.sum(np.conj(U10) * U11, axis=-1)
                    * np.sum(np.conj(U11) * U01, axis=-1) * np.sum(np.conj(U01) * U00, axis=-1)) / (dk**2)
    Phi_B = np.sum(Om_B[Ec[:-1, :-1] < mu]) * dk**2
    Om_fs = np.array([Om_B[min(i, Nk - 2), min(j, Nk - 2)] for i, j in zip(ix, iy)])
    Bk2_avg = np.sum(w_fs * np.abs(Om_fs) * (kx_fs**2 + ky_fs**2)) / N1_EF

    _, uv_mk = np.linalg.eigh(H_r4g_8band(-kx_fs, -ky_fs, Delta1, tau=1)); u_mk = uv_mk[:, :, 4]
    lam_s_forb = eigvalsh((sq_w[:, None] * sq_w[None, :]) * (g0_ac * (np.abs(u_fs)**2 @ (np.abs(u_fs)**2).T)))[-1]
    Tc_s_forb = (w_ac / kB) * np.exp(-1.0 / lam_s_forb); Delta_s_forb = 1.764 * kB * Tc_s_forb * 1e3

    F_tot = u_fs.conj() @ u_fs.T; F_m = u_mk.conj() @ u_mk.T
    F_km = u_fs.conj() @ u_mk.T; F_mk = u_mk.conj() @ u_fs.T
    V_p_indep = np.zeros((len(ix), len(ix)), dtype=np.complex128)
    for l in range(4):
        sl = slice(2 * l, 2 * l + 2)
        V_p_indep += 0.5 * g0_ac * ((u_fs[:, sl].conj() @ u_fs[:, sl].T) * (u_mk[:, sl].conj() @ u_mk[:, sl].T)
                                    - (u_fs[:, sl].conj() @ u_mk[:, sl].T) * (u_mk[:, sl].conj() @ u_fs[:, sl].T))
    K_p_indep = (sq_w[:, None] * sq_w[None, :]) * V_p_indep
    lam_p_indep = eigvalsh(0.5 * (K_p_indep + K_p_indep.conj().T))[-1]

    K_p_tot_un = (sq_w[:, None] * sq_w[None, :]) * (0.5 * g0_ac * (F_tot * F_m - F_km * F_mk))
    lam_p_tot_un = eigvalsh(0.5 * (K_p_tot_un + K_p_tot_un.conj().T))[-1]
    lam_p_com_bound = lam_p_tot_un / 4.0

    K_shear_nn = np.array([[1, -1, 0, 0], [-1, 2, -1, 0], [0, -1, 2, -1], [0, 0, -1, 1]], dtype=float)
    w2_sh_norm, e_sh = eigh(K_shear_nn)
    Fl_d = [u_fs[:, 2*l:2*l+2].conj() @ u_fs[:, 2*l:2*l+2].T for l in range(4)]
    Fl_m = [u_mk[:, 2*l:2*l+2].conj() @ u_mk[:, 2*l:2*l+2].T for l in range(4)]
    Fl_km = [u_fs[:, 2*l:2*l+2].conj() @ u_mk[:, 2*l:2*l+2].T for l in range(4)]
    Fl_mk = [u_mk[:, 2*l:2*l+2].conj() @ u_fs[:, 2*l:2*l+2].T for l in range(4)]
    Fa_d = [sum(e_sh[l, a] * Fl_d[l] for l in range(4)) for a in range(4)]
    Fa_m = [sum(e_sh[l, a] * Fl_m[l] for l in range(4)) for a in range(4)]
    Fa_km = [sum(e_sh[l, a] * Fl_km[l] for l in range(4)) for a in range(4)]
    Fa_mk = [sum(e_sh[l, a] * Fl_mk[l] for l in range(4)) for a in range(4)]
    q_d_sh = np.hypot(kx_fs[:, None] - kx_fs[None, :], ky_fs[:, None] - ky_fs[None, :])
    q_e_sh = np.hypot(kx_fs[:, None] + kx_fs[None, :], ky_fs[:, None] + ky_fs[None, :])
    shear_sweep = []
    for ws0_meV in [0.0, 2.8, 4.0, 10.0, 20.0, 50.0, 1e4]:
        ws0 = ws0_meV * 1e-3; V_sh = np.zeros((len(ix), len(ix)), dtype=np.complex128)
        for a in range(4):
            w0sq = w2_sh_norm[a] * ws0**2
            cd = np.ones_like(q_d_sh) if (a == 0 or w0sq == 0.0) else (hbar_vs * q_d_sh)**2 / (w0sq + (hbar_vs * q_d_sh)**2)
            ce = np.ones_like(q_e_sh) if (a == 0 or w0sq == 0.0) else (hbar_vs * q_e_sh)**2 / (w0sq + (hbar_vs * q_e_sh)**2)
            V_sh += 0.5 * g0_ac * (cd * Fa_d[a] * Fa_m[a] - ce * Fa_km[a] * Fa_mk[a])
        K_sh = (sq_w[:, None] * sq_w[None, :]) * V_sh
        shear_sweep.append((ws0_meV, eigvalsh(0.5 * (K_sh + K_sh.conj().T))[-1]))

    Nk_r4p = 64; k_r4p = np.linspace(-0.65, 0.65, Nk_r4p, endpoint=False); dk_r4p = k_r4p[1] - k_r4p[0]
    K4X, K4Y = np.meshgrid(k_r4p, k_r4p, indexing='ij')
    E41, U41 = np.linalg.eigh(H_r4g_8band(K4X, K4Y, Delta1, tau=1)); dk42 = (dk_r4p / (2.0 * np.pi))**2
    f41 = 1.0 / (np.exp(np.clip((E41 - mu) / 0.0003, -100, 100)) + 1.0)
    w_rl4 = np.linspace(0.002, 0.040, 77); r4g_wpl = []
    for q_chk in [0.10, 0.16, 0.22]:
        E42, U42 = np.linalg.eigh(H_r4g_8band(K4X + q_chk, K4Y, Delta1, tau=1))
        f42 = 1.0 / (np.exp(np.clip((E42 - mu) / 0.0003, -100, 100)) + 1.0)
        ov_r = np.abs(np.einsum('ijam,ijan->ijmn', np.conj(U41), U42))**2
        dE_r = E41[:, :, :, None] - E42[:, :, None, :]; df_r = f41[:, :, :, None] - f42[:, :, None, :]
        nz = np.abs(df_r) > 1e-8; wt_nz = dk42 * ov_r[nz] * df_r[nz]; dE_nz = dE_r[nz]
        Pi_R = np.sum(wt_nz[None, :] / (w_rl4[:, None] + 1j * 0.001 + dE_nz[None, :]), axis=1)
        V0_c = (e2_2pi / (10.0 * q_chk)) * np.tanh(q_chk * 20.0)
        r4g_wpl.append((q_chk, w_rl4[np.argmax(-np.imag(1.0 / (1.0 - V0_c * Pi_R)))] * 1e3))

    Nk_p = 56; ks_p = np.linspace(-k_max, k_max, Nk_p, endpoint=False); dk_p = ks_p[1] - ks_p[0]
    KXp, KYp = np.meshgrid(ks_p, ks_p, indexing='ij')
    ev_p, uv_p = np.linalg.eigh(H_r4g_8band(KXp, KYp, Delta1, tau=1))
    Ec_p, U_p = ev_p[:, :, 4], uv_p[:, :, :, 4]; dk2_p = (dk_p / (2.0 * np.pi))**2; T_p = 0.5 * kB
    f_p = 1.0 / (np.exp(np.clip((Ec_p - mu) / T_p, -100, 100)) + 1.0)
    qx_d, qy_d = kx_fs[:, None] - kx_fs[None, :], ky_fs[:, None] - ky_fs[None, :]
    qx_e, qy_e = kx_fs[:, None] + kx_fs[None, :], ky_fs[:, None] + ky_fs[None, :]
    q_d, q_e = np.hypot(qx_d, qy_d), np.hypot(qx_e, qy_e)
    all_sx = np.concatenate([np.round(qx_d / dk_p).astype(int).ravel(), np.round(qx_e / dk_p).astype(int).ravel()])
    all_sy = np.concatenate([np.round(qy_d / dk_p).astype(int).ravel(), np.round(qy_e / dk_p).astype(int).ravel()])
    canon, ush = {}, []
    for sxi, syi in zip(all_sx, all_sy):
        if sxi < 0 or (sxi == 0 and syi < 0): sxi, syi = -sxi, -syi
        if (sxi, syi) not in canon: canon[(sxi, syi)] = len(ush); ush.append((sxi, syi))
    Pi_u = np.zeros(len(ush))
    for iu, (sx, sy) in enumerate(ush):
        if sx == 0 and sy == 0: Pi_u[iu] = np.sum(f_p * (1.0 - f_p) / T_p) * dk2_p; continue
        x1, x2 = slice(max(0, -sx), min(Nk_p, Nk_p - sx)), slice(max(0, sx), min(Nk_p, Nk_p + sx))
        y1, y2 = slice(max(0, -sy), min(Nk_p, Nk_p - sy)), slice(max(0, sy), min(Nk_p, Nk_p + sy))
        dEp = Ec_p[x1, y1] - Ec_p[x2, y2]
        ovp = np.abs(np.sum(np.conj(U_p[x1, y1, :]) * U_p[x2, y2, :], axis=-1))**2; m0 = np.abs(dEp) < 1e-7
        tm = np.where(m0, f_p[x1, y1] * (1.0 - f_p[x1, y1]) / T_p, -(f_p[x1, y1] - f_p[x2, y2]) / np.where(m0, 1.0, dEp))
        Pi_u[iu] = np.sum(ovp * tm) * dk2_p
    def map_Pi(qxm, qym):
        sxm, sym = np.round(qxm / dk_p).astype(int), np.round(qym / dk_p).astype(int)
        out = np.zeros_like(qxm)
        for i in range(len(ix)):
            for j in range(len(ix)):
                a, b = sxm[i, j], sym[i, j]
                if a < 0 or (a == 0 and b < 0): a, b = -a, -b
                out[i, j] = Pi_u[canon[(a, b)]]
        return out
    Pi_d, Pi_e = map_Pi(qx_d, qy_d), map_Pi(qx_e, qy_e)
    def r4g_kl(eps_bg, d_nm):
        V0d = np.where(q_d < 1e-6, e2_2pi * d_nm / eps_bg, (e2_2pi / (eps_bg * np.maximum(q_d, 1e-9))) * np.tanh(q_d * d_nm))
        V0e = np.where(q_e < 1e-6, e2_2pi * d_nm / eps_bg, (e2_2pi / (eps_bg * np.maximum(q_e, 1e-9))) * np.tanh(q_e * d_nm))
        Wd, We = V0d / (1.0 + V0d * Pi_d), V0e / (1.0 + V0e * Pi_e)
        Kkl = (sq_w[:, None] * sq_w[None, :]) * (-0.5 * (Wd * F_tot * F_m - We * F_km * F_mk))
        lam = eigvalsh(0.5 * (Kkl + Kkl.conj().T))[-1]
        return lam, ((EF / kB) * np.exp(-1.0 / lam) * 1e3 if lam > 0.02 else 0.0)

    print(f"  Electron-doped R4G QM (D1=65 meV, n_e=0.52e12 cm^-2, gamma=1):")
    print(f"    EF={EF*1e3:.2f} meV (TF={EF/kB:.1f} K), N1(EF)={N1_EF:.2f} eV^-1 nm^-2, k_rms={k_rms:.3f} nm^-1, w_ac={w_ac*1e3:.2f} meV")
    print(f"    FS sublattice weights: 4B={sub_w[7]:.4f}, 3B={sub_w[5]:.4f}, 2B={sub_w[3]:.4f}, 4A={sub_w[6]:.4f}, 3A={sub_w[4]:.4f}")
    print(f"    Berry flux = {Phi_B/np.pi:.3f} pi, <B*k^2>_FS = {Bk2_avg:.3f}")
    print(f"    [Audit 2610.18286]: Pauli-forbidden s-wave lam_s={lam_s_forb:.3f} -> Tc~{Tc_s_forb:.1f} K (Delta~{Delta_s_forb:.2f} meV)")
    print(f"    [1/N Theorem]: lam_p^indep={lam_p_indep:.5f}; unnormalized tot={lam_p_tot_un:.4f}; 1/4 COM ceiling={lam_p_com_bound:.4f}")
    print("    [Uniform ABCA shear sweep (meV)]: " + ", ".join(f"ws0={w:g}->{l:.5f}" for w, l in shear_sweep))
    print("    [8-band real-axis RPA plasmon (eps=10, d=20nm)]: " + ", ".join(f"q={q:.2f}:{wp:.1f}meV({wp/(EF*1e3):.1f}EF)" for q, wp in r4g_wpl))
    kl_4, kl_10, kl_16, kl_10_1 = r4g_kl(4.0, 20.0), r4g_kl(10.0, 20.0), r4g_kl(16.0, 20.0), r4g_kl(10.0, 1.0)
    print(f"    [L=1 RPA KL]: (eps=4,d=20) lam={kl_4[0]:.4f} (Tc~{kl_4[1]:.0f}mK); (eps=10,d=20) lam={kl_10[0]:.4f} (Tc~{kl_10[1]:.1f}mK); "
          f"(eps=16,d=20) lam={kl_16[0]:.4f} (Tc~{kl_16[1]:.1f}mK); (eps=10,d=1) lam={kl_10_1[0]:.4f}")
    assert sub_w[7] > 0.80 and sub_w[5] > 0.08 and sub_w[6] < 0.005
    assert lam_p_indep < 1e-3 and lam_p_com_bound < 0.07
    assert all(l <= lam_p_com_bound + 1e-5 for _, l in shear_sweep) and shear_sweep[1][1] < 1e-4
    assert 0.15 < kl_10[0] < 0.26 and kl_10_1[0] < kl_10[0] < kl_4[0]


# ==============================================================================
# MODULE 4: 12-BAND BM MATBG — DUAL PLASMONS, PURE-PLASMON COLLAPSE,
#           EXACT Re phi^C(|eps|) vs const-phi^C(0) COMBINED PHONON+COULOMB,
#           & 5-EXPERIMENT ELECTROSTATIC / DYNAMICAL STO LST AUDIT
# ==============================================================================
def build_bm_model(theta_deg=1.05, n_shell=3):
    a_gr = 0.246; hv_bm = 0.5250; wAA, wAB = 0.0797, 0.0975
    theta = np.deg2rad(theta_deg); L_M = a_gr / (2.0 * np.sin(theta / 2.0))
    A_M = (np.sqrt(3.0) / 2.0) * L_M**2; G_M = 4.0 * np.pi / (np.sqrt(3.0) * L_M); k_th = G_M / np.sqrt(3.0)
    q1 = k_th * np.array([0.0, -1.0]); q2 = k_th * np.array([np.sqrt(3.0) / 2.0, 0.5]); q3 = k_th * np.array([-np.sqrt(3.0) / 2.0, 0.5])
    G1, G2 = q2 - q1, q3 - q1
    G_list, G_idx = [], {}
    for m1 in range(-n_shell - 1, n_shell + 2):
        for m2 in range(-n_shell - 1, n_shell + 2):
            G = m1 * G1 + m2 * G2
            if np.linalg.norm(G) <= (n_shell + 0.1) * G_M:
                G_idx[(m1, m2)] = len(G_list); G_list.append((m1, m2, G))
    N_G = len(G_list); om = np.exp(2j * np.pi / 3.0)
    T1 = np.array([[wAA, wAB], [wAB, wAA]], dtype=np.complex128)
    T2 = np.array([[wAA, wAB * np.conj(om)], [wAB * om, wAA]], dtype=np.complex128)
    T3 = np.array([[wAA, wAB * om], [wAB * np.conj(om), wAA]], dtype=np.complex128)
    c, s = np.cos(theta / 2.0), np.sin(theta / 2.0)
    Rp, Rm = np.array([[c, -s], [s, c]]), np.array([[c, s], [-s, c]])
    K1, K2 = 0.5 * q1, -0.5 * q1; dim = 4 * N_G
    U_blk = np.zeros((2 * N_G, 2 * N_G), dtype=np.complex128)
    for m1, m2, _ in G_list:
        i1 = G_idx[(m1, m2)]; U_blk[2*i1:2*i1+2, 2*i1:2*i1+2] += T1
        if (m1 + 1, m2) in G_idx: i2 = G_idx[(m1 + 1, m2)]; U_blk[2*i1:2*i1+2, 2*i2:2*i2+2] += T2
        if (m1, m2 + 1) in G_idx: i2 = G_idx[(m1, m2 + 1)]; U_blk[2*i1:2*i1+2, 2*i2:2*i2+2] += T3
    G_arr = np.array([g[2] for g in G_list])
    def diag_k(kv):
        H = np.zeros((dim, dim), dtype=np.complex128)
        p1 = (kv[None, :] + G_arr - K1[None, :]) @ Rm.T; p2 = (kv[None, :] + G_arr - K2[None, :]) @ Rp.T
        for i in range(N_G):
            z1 = -hv_bm * (p1[i, 0] - 1j * p1[i, 1]); H[2*i, 2*i+1] = z1; H[2*i+1, 2*i] = np.conj(z1)
            j = N_G + i; z2 = -hv_bm * (p2[i, 0] - 1j * p2[i, 1]); H[2*j, 2*j+1] = z2; H[2*j+1, 2*j] = np.conj(z2)
        H[:2*N_G, 2*N_G:] = U_blk; H[2*N_G:, :2*N_G] = U_blk.conj().T
        return eigh(H)
    return dict(L_M=L_M, A_M=A_M, G_M=G_M, G1=G1, G2=G2, N_G=N_G, dim=dim, G_list=G_list, G_idx=G_idx, diag_k=diag_k)


def run_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: 12-BAND BM MATBG — DUAL PLASMONS, EXACT Re phi^C(|eps|) & 5 EXPS")
    print("=" * 78)

    def analyze_matbg(theta_deg, nu_fill, Nk=12, check_real_loss=False, do_full_Re=True):
        bm = build_bm_model(theta_deg, n_shell=3)
        dim = bm["dim"]; mid = dim // 2; n_bands = 12; b_slice = slice(mid - 6, mid + 6)
        evals = np.zeros((Nk, Nk, n_bands)); evecs = np.zeros((Nk, Nk, dim, n_bands), dtype=np.complex128)
        s_grid = (np.arange(Nk) + 0.5) / Nk
        for i in range(Nk):
            for j in range(Nk):
                ev, uv = bm["diag_k"](s_grid[i] * bm["G1"] + s_grid[j] * bm["G2"])
                evals[i, j, :] = ev[b_slice]; evecs[i, j, :, :] = uv[:, b_slice]
        b_act = 5 if nu_fill < 0 else 6; E_act = evals[:, :, b_act]
        W_tot = np.max(evals[:, :, 6]) - np.min(evals[:, :, 5])
        gap_rem = min(np.min(evals[:, :, 7]) - np.max(evals[:, :, 6]), np.min(evals[:, :, 5]) - np.max(evals[:, :, 4]))
        frac = (1.0 + nu_fill / 4.0) if nu_fill < 0 else (nu_fill / 4.0)
        mu = np.sort(E_act.ravel())[min(E_act.size - 1, int(round(frac * E_act.size)))]
        eta_dos = max(0.0005, W_tot / 16.0)
        w_fs = np.exp(-0.5 * ((E_act - mu) / eta_dos)**2) / (np.sqrt(2.0 * np.pi) * eta_dos)
        N1_EF = np.mean(w_fs) / bm["A_M"]; w_fs_norm = w_fs / np.sum(w_fs)

        shift_G1 = np.full(bm["N_G"], -1, dtype=int)
        for m1, m2, _ in bm["G_list"]:
            io = bm["G_idx"][(m1, m2)]
            if (m1 + 1, m2) in bm["G_idx"]: shift_G1[io] = bm["G_idx"][(m1 + 1, m2)]
        def sh(step):
            E2 = np.roll(evals, -step, axis=0); U2 = np.roll(evecs, -step, axis=0).copy()
            if step > 0:
                Uw = U2[Nk - step:, :, :, :].copy(); Un = np.zeros_like(Uw); v = shift_G1 >= 0
                io, inw = np.where(v)[0], shift_G1[v]
                for lo in [0, 2 * bm["N_G"]]:
                    for s in [0, 1]: Un[:, :, lo + 2 * io + s, :] = Uw[:, :, lo + 2 * inw + s, :]
                U2[Nk - step:, :, :, :] = Un
            return E2, U2

        nu_grid = np.concatenate([[0.0], np.geomspace(2e-4, 0.50, 36)])
        Om_edges = np.concatenate([[0.0002], np.geomspace(0.0005, 0.030, 45), np.geomspace(0.032, 0.40, 45)])
        Om_lo, Om_hi = Om_edges[:-1], Om_edges[1:]; Om_c = 0.5 * (Om_lo + Om_hi); dOm = Om_hi - Om_lo
        eta_Om = np.maximum(0.0006, 0.04 * Om_c); n_om = len(Om_c)
        T_rpa = 0.5 * kB; f1 = 1.0 / (np.exp(np.clip((evals - mu) / T_rpa, -100, 100)) + 1.0)
        wt_k = 1.0 / (Nk * Nk * bm["A_M"]); q_steps = list(range(1, Nk // 2 + 1))
        q_vals = np.array(q_steps) * (bm["G_M"] / Nk)
        neg_Pi_tot = np.zeros((len(q_steps), len(nu_grid)))
        Pi_R_tot = np.zeros((len(q_steps), n_om), dtype=np.complex128)
        ff_act = np.zeros(len(q_steps)); ff_rf = np.zeros(len(q_steps))
        E_rem_bins = np.linspace(0.0, 0.25, 26); E_rem_c = 0.5 * (E_rem_bins[:-1] + E_rem_bins[1:]); dE_rem = E_rem_bins[1] - E_rem_bins[0]
        Nov_rem_q = np.zeros((len(q_steps), len(E_rem_c))); rem_bands = [0, 1, 2, 3, 4, 7, 8, 9, 10, 11]

        if check_real_loss:
            print(f"\n  [4A] 12-band real-axis loss function -Im(1/eps(q,w)) at theta={theta_deg:.2f} deg, nu={nu_fill:+.1f}:")
            w_loss = np.linspace(0.0005, 0.25, 300); eta_l = 0.0012
            m_fl = np.zeros((n_bands, n_bands), dtype=bool); m_fl[5:7, 5:7] = True
        else:
            w_loss_lo = np.linspace(0.001, 0.040 if theta_deg < 1.3 else 0.090, 90); w_intra_list = []

        for iq, step in enumerate(q_steps):
            E2, U2 = sh(step); f2 = 1.0 / (np.exp(np.clip((E2 - mu) / T_rpa, -100, 100)) + 1.0)
            ov = np.abs(np.einsum("ijam,ijan->ijmn", np.conj(evecs), U2))**2
            dE = evals[:, :, :, None] - E2[:, :, None, :]; df = f1[:, :, :, None] - f2[:, :, None, :]
            num = -4.0 * ov * df * dE; dE2 = dE**2; mask0 = np.abs(dE) < 1e-7
            df_lim = np.zeros_like(dE)
            for b in range(n_bands): df_lim[:, :, b, b] = 4.0 * ov[:, :, b, b] * f1[:, :, b] * (1.0 - f1[:, :, b]) / T_rpa
            for inu, nu in enumerate(nu_grid):
                term = np.where(mask0, df_lim, num / np.where(mask0, 1.0, dE2)) if nu == 0.0 else num / (dE2 + nu**2)
                neg_Pi_tot[iq, inu] = np.sum(term) * wt_k
            nz = np.abs(df) > 1e-8; wt_nz = 4.0 * wt_k * ov[nz] * df[nz]; dE_nz = dE[nz]
            Pi_R_tot[iq, :] = np.sum(wt_nz[None, :] / ((Om_c + 1j * eta_Om)[:, None] + dE_nz[None, :]), axis=1)
            ff_act[iq] = np.sum(w_fs_norm * ov[:, :, b_act, b_act]); ff_rf[iq] = 0.5 * np.mean(ov[:, :, 4, b_act] + ov[:, :, 7, b_act])
            for b in rem_bands:
                h_ov, _ = np.histogram(np.abs(E2[:, :, b] - mu).ravel(), bins=E_rem_bins, weights=(w_fs_norm * ov[:, :, b_act, b] / bm["A_M"]).ravel())
                Nov_rem_q[iq, :] += h_ov / dE_rem
            if check_real_loss and step in [1, 3, 5]:
                qv = q_vals[iq]; V0_l = e2_2pi / (3.03 * qv)
                fl_nz = np.broadcast_to(m_fl, ov.shape)[nz]
                Pi_t = np.sum(wt_nz[None, :] / (w_loss[:, None] + 1j * eta_l + dE_nz[None, :]), axis=1)
                Pi_f = np.sum(wt_nz[fl_nz][None, :] / (w_loss[:, None] + 1j * eta_l + dE_nz[fl_nz][None, :]), axis=1)
                loss_t = -np.imag(1.0 / (1.0 - V0_l * Pi_t))
                m_lo, m_hi = w_loss < 0.025, w_loss >= 0.025
                w_intra = w_loss[m_lo][np.argmax(loss_t[m_lo])] * 1e3; w_inter = w_loss[m_hi][np.argmax(loss_t[m_hi])] * 1e3
                eps_int0 = 1.0 - V0_l * np.real(Pi_t[0] - Pi_f[0])
                sw_lo = np.trapezoid(loss_t[m_lo] / w_loss[m_lo], w_loss[m_lo]); sw_tot = np.trapezoid(loss_t / w_loss, w_loss)
                print(f"    q={qv:.3f} nm^-1 (q/GM={qv/bm['G_M']:.2f}): w_pl^intra={w_intra:4.1f} meV, "
                      f"w_pl^inter={w_inter:5.1f} meV, eps_inter(0)={eps_int0:.2f}, low-E weight={sw_lo/sw_tot*100:.1f}%")
                assert 3.5 <= w_intra <= 8.0 and w_inter >= 70.0 and sw_lo / sw_tot < 0.30
            elif (not check_real_loss) and step in [1, 3, 5]:
                qv = q_vals[iq]; V0_l = e2_2pi / (3.03 * qv)
                Pi_t = np.sum(wt_nz[None, :] / (w_loss_lo[:, None] + 1j * 0.0015 + dE_nz[None, :]), axis=1)
                w_intra_list.append((qv, w_loss_lo[np.argmax(-np.imag(1.0 / (1.0 - V0_l * Pi_t)))] * 1e3))

        wq_geom = q_vals / np.sum(q_vals); wq_act = (q_vals * ff_act) / np.sum(q_vals * ff_act)
        rem_dos_ratio = np.sum(wq_geom[:, None] * Nov_rem_q, axis=0) / (2.0 * N1_EF)
        ratio_rf = np.sum(wq_geom * ff_rf) / np.sum(wq_geom * ff_act); E_fl = 0.5 * W_tot
        m_rem = (E_rem_c > E_fl + 0.5 * gap_rem) & (rem_dos_ratio > 1e-6)
        E_rm_lo = E_rem_c[m_rem] - 0.5 * dE_rem; E_rm_hi = E_rem_c[m_rem] + 0.5 * dE_rem; wt_rm = rem_dos_ratio[m_rem]
        e_fl_edges = np.concatenate([[0.0], np.geomspace(min(0.0004, 0.1 * E_fl), E_fl, 8)])
        E_lo_all = np.concatenate([e_fl_edges[:-1], E_rm_lo]); E_hi_all = np.concatenate([e_fl_edges[1:], E_rm_hi])
        n_fl = len(e_fl_edges) - 1; nb = len(E_lo_all); dos_ratio = np.concatenate([np.ones(n_fl), wt_rm])
        eps_b = 0.5 * (E_lo_all + E_hi_all); eps_b[0] = 0.0
        row_scale = np.ones((nb, nb)); row_scale[n_fl:, :n_fl] = ratio_rf; w_ph_u = 0.0043

        w_cut = min(0.8 * E_hi_all[0], 0.5 * w_ph_u)
        eta_ph = min(0.02 * w_ph_u, 0.01 * w_cut)
        w_r = build_wprime_grid(E_fl, w_ph_u, 0.26, eta_ph); Nw_r = len(w_r); z_r = w_r + 1j * eta_ph
        Pm_rr_o, Pm_ii_o = build_P_real(w_r, w_r - w_ph_u, True); Pp_rr_o, Pp_ii_o = build_P_real(w_r, w_r + w_ph_u, True)
        Pm_rr, Pm_ii = build_P_real(w_r, w_r - w_ph_u, False); Pp_rr, Pp_ii = build_P_real(w_r, w_r + w_ph_u, False)
        w_sym = np.concatenate([-w_r[:0:-1], w_r]); dw_trap = np.zeros_like(w_sym)
        dw_trap[0] = 0.5 * (w_sym[1] - w_sym[0]); dw_trap[-1] = 0.5 * (w_sym[-1] - w_sym[-2]); dw_trap[1:-1] = 0.5 * (w_sym[2:] - w_sym[:-2])
        def bin_int_real(za):
            ze = za[:, None]
            return (0.5 / ze) * ((np.log(E_hi_all[None, :] - ze) - np.log(E_lo_all[None, :] - ze)) - (np.log(E_hi_all[None, :] + ze) - np.log(E_lo_all[None, :] + ze)))
        bin_0_r = bin_int_real(z_r)[:, :n_fl]; pole_0 = np.where(w_r < w_cut, (0.5j * np.pi) / z_r, 0.0)

        use_25_cut = (E_fl > 0.020)
        cut_note = " [mu* on 2.5*w_ph cutoff]" if use_25_cut else ""
        print(f"\n  [4B] MATBG theta={theta_deg:.2f} deg (nu={nu_fill:+.1f}, W={W_tot*1e3:.2f} meV, gap={gap_rem*1e3:.1f} meV, N1={N1_EF:.2f}, ov_rf={ratio_rf:.4f}){cut_note}:")
        if not check_real_loss:
            print("       Real-axis intraband plasmon poles: " + ", ".join(f"q={qv:.3f}:{wp:.1f}meV" for qv, wp in w_intra_list))
        print("       l(nm) | s-GW(Z)  A_CC(1K) | mu*_st  mu*_prev  mu*_z0  mu*_FULL(1K) | lam_c(1K)_st  lam_c_z0  lam_c_FULL")
        res_l = {}
        for l_nm in [np.inf, 7.0, 3.0, 1.5, 0.35]:
            V0 = (e2_2pi / (3.03 * q_vals)) * (1.0 if np.isinf(l_nm) else (1.0 - np.exp(-2.0 * q_vals * l_nm)))
            W_q_nu = V0[:, None] / (1.0 + V0[:, None] * neg_Pi_tot); mu_nu = N1_EF * np.sum(wq_act[:, None] * W_q_nu, axis=0)
            mu_bare = N1_EF * np.sum(wq_act * V0); mu_st = mu_nu[0]
            # Unprojected s-GW(Z) at T=1 K
            T = 1.0 * kB; w_s = (2 * np.arange(240) + 1) * np.pi * T
            diff_s, summ_s = np.abs(w_s[:, None] - w_s[None, :]), w_s[:, None] + w_s[None, :]
            Kp_s = np.interp(diff_s, nu_grid, mu_nu) + np.interp(summ_s, nu_grid, mu_nu)
            Km_s = np.interp(diff_s, nu_grid, mu_nu) - np.interp(summ_s, nu_grid, mu_nu)
            IE0_s = (2.0 / w_s) * np.arctan(E_fl / w_s); Zm_s = 1.0 - (T / w_s) * (Km_s @ (w_s * IE0_s))
            IEZ_s = (2.0 / (Zm_s * w_s)) * np.arctan(E_fl / (Zm_s * w_s))
            ev_sGW = np.max(np.real(eigvals(-T * Kp_s * IEZ_s[None, :])))

            # Continuous real-axis B_mu(Om)
            B_mu = np.zeros(n_om)
            for iq in range(len(q_vals)):
                loss = np.maximum(-np.imag(1.0 / (1.0 - V0[iq] * Pi_R_tot[iq, :])), 0.0); Bq = N1_EF * (V0[iq] / np.pi) * loss
                dW_ex = N1_EF * (V0[iq] - W_q_nu[iq, 0]); dW_kk = np.sum(Bq * 2.0 * np.log(Om_hi / Om_lo))
                if dW_kk > 1e-12: Bq *= (dW_ex / dW_kk)
                B_mu += wq_act[iq] * Bq
            B_mu *= ((mu_bare - mu_st) / np.sum(B_mu * 2.0 * np.log(Om_hi / Om_lo)))

            # Previous closed-form const-phi^C(0) mu*_prev
            w_q = np.geomspace(w_ph_u, 2.0, 120); dw_q = np.gradient(w_q)
            da_fl = np.arctan(E_fl / w_q) / w_q
            da_rm = np.sum(wt_rm[:, None] * (np.arctan(E_rm_hi[:, None] / w_q[None, :]) - np.arctan(E_rm_lo[:, None] / w_q[None, :])) / w_q[None, :], axis=0)
            I_qp_all = (2.0 / np.pi) * np.sum(np.interp(w_q, nu_grid, mu_nu) * (da_fl + da_rm) * dw_q)
            w_lo = np.geomspace(2e-4, w_ph_u, 30); wt_lo = (w_ph_u**2 / (w_ph_u**2 + w_lo**2)) * np.gradient(np.log(w_lo)); wt_lo /= np.sum(wt_lo)
            ms_prev = np.sum(np.interp(w_lo, nu_grid, mu_nu) * wt_lo) / (1.0 + I_qp_all)

            z_b = eps_b + 1j * np.where(eps_b == 0.0, 1e-10, np.where(eps_b <= E_fl, 1e-5, 0.01 * eps_b))
            z0_arr = np.full(nb, 1e-10j); ln_ba = np.log(E_hi_all[1:] / E_lo_all[1:])
            gl8_x, gl8_w = np.polynomial.legendre.leggauss(8)
            int_th_hi = ln_ba.copy()
            for kb in range(1, n_fl):
                ek = 0.5 * (E_lo_all[kb] + E_hi_all[kb]) + 0.5 * (E_hi_all[kb] - E_lo_all[kb]) * gl8_x
                wk = 0.5 * (E_hi_all[kb] - E_lo_all[kb]) * gl8_w
                int_th_hi[kb - 1] = np.sum(wk * np.tanh(ek / (2.0 * T)) / ek)
            K_hi_st = row_scale[:, 1:] * (mu_st * dos_ratio[1:] * int_th_hi)[None, :]
            K_hi_z0 = row_scale[:, 1:] * (mu_bare * dos_ratio[1:] * int_th_hi)[None, :]
            K_hi_qp = row_scale[:, 1:] * (mu_bare * dos_ratio[1:] * int_th_hi)[None, :]
            x_om_k = Om_c / (2.0 * T); cth_om_k = np.where(x_om_k > 35.0, 1.0, 1.0 / np.tanh(np.minimum(x_om_k, 35.0)))
            for io in range(n_om):
                if B_mu[io] < 1e-15: continue
                o1, o2 = Om_lo[io], Om_hi[io]
                K_hi_z0[:, n_fl - 1:] -= row_scale[:, n_fl:] * (2.0 * B_mu[io] * dOm[io] * dos_ratio[n_fl:])[None, :] * np.real(int_ST_zeroT_exact(z0_arr[:, None], E_lo_all[None, n_fl:], E_hi_all[None, n_fl:], Om_c[io]))
                K_hi_qp[:, n_fl - 1:] -= row_scale[:, n_fl:] * (2.0 * B_mu[io] * dOm[io] * dos_ratio[n_fl:])[None, :] * np.real(int_ST_zeroT_exact(z_b[:, None], E_lo_all[None, n_fl:], E_hi_all[None, n_fl:], Om_c[io]))
                for kb in range(1, n_fl):
                    ek = 0.5 * (E_lo_all[kb] + E_hi_all[kb]) + 0.5 * (E_hi_all[kb] - E_lo_all[kb]) * gl8_x
                    wk = 0.5 * (E_hi_all[kb] - E_lo_all[kb]) * gl8_w
                    thk = np.tanh(ek / (2.0 * T)); A = 0.5 * (thk + cth_om_k[io]); B = 0.5 * (cth_om_k[io] - thk)
                    for z_ev, K_tgt in [(z0_arr, K_hi_z0), (z_b, K_hi_qp)]:
                        Ip = ((np.log(ek[None, :] + o2 - z_ev[:, None]) - np.log(ek[None, :] + o1 - z_ev[:, None]))
                              + (np.log(ek[None, :] + o2 + z_ev[:, None]) - np.log(ek[None, :] + o1 + z_ev[:, None])))
                        Im = -((np.log(ek[None, :] - o2 - z_ev[:, None]) - np.log(ek[None, :] - o1 - z_ev[:, None]))
                               + (np.log(ek[None, :] - o2 + z_ev[:, None]) - np.log(ek[None, :] - o1 + z_ev[:, None])))
                        K_tgt[:, kb - 1] -= row_scale[:, kb] * (2.0 * B_mu[io] * dos_ratio[kb]) * (np.real(A[None, :] * Ip + B[None, :] * Im) / (2.0 * ek[None, :]) @ wk)

            Om_ak = np.abs(eps_b[:, None] - w_sym[None, :])
            idx_ak = np.searchsorted(Om_edges, Om_ak) - 1
            B_ak = np.where((idx_ak >= 0) & (idx_ak < n_om), B_mu[np.clip(idx_ak, 0, n_om - 1)], 0.0)
            idx_ep = np.searchsorted(Om_edges, eps_b) - 1
            B_at_eps = np.where((eps_b > Om_lo[0]) & (idx_ep >= 0) & (idx_ep < n_om), B_mu[np.clip(idx_ep, 0, n_om - 1)], 0.0)

            # Prebuild T=1K Matsubara grid and col0 ONCE per (theta, l)
            m_ex = np.arange(35); w_ex = (2 * m_ex + 1) * np.pi * T
            m_max = max(40, int(0.25 / (2.0 * np.pi * T)))
            edges = np.unique(np.round(np.geomspace(35, m_max, 45)).astype(int))
            wg, mg = [], []
            for a, b in zip(edges[:-1], edges[1:]):
                if b <= a: continue
                wg.append((2 * (0.5 * (a + b - 1)) + 1) * np.pi * T); mg.append(float(b - a))
            wm = np.concatenate([w_ex, wg]); mult = np.concatenate([np.ones(len(m_ex)), mg]); Nm = len(wm)
            dm_m, sm_m = wm[:, None] - wm[None, :], wm[:, None] + wm[None, :]
            Lp_unit = w_ph_u**2 / (dm_m**2 + w_ph_u**2) + w_ph_u**2 / (sm_m**2 + w_ph_u**2)
            Lm_unit = w_ph_u**2 / (dm_m**2 + w_ph_u**2) - w_ph_u**2 / (sm_m**2 + w_ph_u**2)
            da_0 = (np.arctan(E_hi_all[None, :] / wm[:, None]) - np.arctan(E_lo_all[None, :] / wm[:, None])) / wm[:, None]
            Ne0 = 32; um = np.arcsinh(E_hi_all[0] / T); du = um / Ne0; u = (np.arange(Ne0) + 0.5) * du
            e0 = T * np.sinh(u); de0 = T * np.cosh(u) * du; th0 = np.tanh(e0 / (2.0 * T)); int_th = np.sum(de0 * th0 / e0)
            x_om = Om_c / (2.0 * T); cth_om = np.where(x_om > 35.0, 1.0, 1.0 / np.tanh(np.minimum(x_om, 35.0)))
            def build_col0(z_ev):
                c0 = row_scale[:, 0] * mu_bare * int_th
                for io in range(n_om):
                    if B_mu[io] < 1e-15: continue
                    o1, o2 = Om_lo[io], Om_hi[io]; A = 0.5 * (th0 + cth_om[io]); B = 0.5 * (cth_om[io] - th0)
                    Ip = ((np.log(e0[None, :] + o2 - z_ev[:, None]) - np.log(e0[None, :] + o1 - z_ev[:, None]))
                          + (np.log(e0[None, :] + o2 + z_ev[:, None]) - np.log(e0[None, :] + o1 + z_ev[:, None])))
                    Im = -((np.log(e0[None, :] - o2 - z_ev[:, None]) - np.log(e0[None, :] - o1 - z_ev[:, None]))
                           + (np.log(e0[None, :] - o2 + z_ev[:, None]) - np.log(e0[None, :] - o1 + z_ev[:, None])))
                    c0 -= row_scale[:, 0] * (2.0 * B_mu[io]) * (np.real(A[None, :] * Ip + B[None, :] * Im) / (2.0 * e0[None, :]) @ de0)
                return c0
            col0_z0 = build_col0(z0_arr); col0_qp = build_col0(z_b)
            A_CC_pure = np.zeros((nb, nb)); A_CC_pure[:, 0] = -col0_qp; A_CC_pure[:, 1:] = -K_hi_qp
            eACC = np.max(np.real(eigvals(A_CC_pure)))

            # Prebuild L_ojm, W_aj, delta_wt for T=1K
            o1sq, o2sq = Om_lo[:, None, None]**2, Om_hi[:, None, None]**2
            def build_Lojm(eps_ev):
                zm_sq = (eps_ev[:, None] - 1j * wm[None, :])**2; zp_sq = (eps_ev[:, None] + 1j * wm[None, :])**2
                return 0.5 * np.real((np.log(o2sq - zm_sq[None, :, :]) - np.log(o1sq - zm_sq[None, :, :]))
                                     + (np.log(o2sq - zp_sq[None, :, :]) - np.log(o1sq - zp_sq[None, :, :])))
            Lojm_z0 = build_Lojm(np.zeros(nb)); Lojm_qp = build_Lojm(eps_b)
            B_L_z0 = np.einsum('o,ojm->jm', 2.0 * B_mu, Lojm_z0); B_L_qp = np.einsum('o,ojm->jm', 2.0 * B_mu, Lojm_qp)
            def f_real(x): return 1.0 / (np.exp(np.clip(x / T, -200.0, 200.0)) + 1.0)
            x_o = np.clip(Om_ak / T, 1e-8, 200.0); nBo = np.where((Om_ak < Om_lo[0]) | (Om_ak / T > 200.0), 0.0, 1.0 / (np.exp(x_o) - 1.0))
            occ = np.where(w_sym[None, :] < eps_b[:, None], nBo + f_real(-w_sym)[None, :], nBo + f_real(w_sym)[None, :])
            rs0 = row_scale[:, 0]; W_ak = (2.0 * rs0[:, None]) * B_ak * occ * dw_trap[None, :]
            W_aj = np.zeros((nb, Nw_r)); W_aj[:, 0] = W_ak[:, Nw_r - 1]; W_aj[:, 1:] = W_ak[:, Nw_r:] + W_ak[:, Nw_r - 2::-1]
            x_ep = np.clip(np.where(eps_b == 0.0, 1.0, eps_b / T), 1e-8, 200.0)
            nB_ep = np.where((eps_b == 0.0) | (eps_b / T > 200.0), 0.0, 1.0 / (np.exp(x_ep) - 1.0))
            delta_wt = (np.pi**2) * rs0 * B_at_eps * (nB_ep + 0.5)
            nB_ph = 0.0 if w_ph_u / T > 200.0 else 1.0 / (np.exp(w_ph_u / T) - 1.0)
            Km_r = 1.0 / (w_ph_u**2 - (z_r[:, None] - 1j * wm[None, :])**2) - 1.0 / (w_ph_u**2 - (z_r[:, None] + 1j * wm[None, :])**2)
            Kp_r = 1.0 / (w_ph_u**2 - (z_r[:, None] - 1j * wm[None, :])**2) + 1.0 / (w_ph_u**2 - (z_r[:, None] + 1j * wm[None, :])**2)
            fm_u = 0.5 * w_ph_u * (nB_ph + f_real(w_ph_u - w_r)); fp_u = 0.5 * w_ph_u * (nB_ph + f_real(w_ph_u + w_r))

            def eval_Keff_1K(lam_ph, mode, return_vec=False):
                L_p, L_m = lam_ph * Lp_unit, lam_ph * Lm_unit
                Z_m = np.ones(Nm)
                for _ in range(15):
                    wt_z = mult * (2.0 * T / (wm * Z_m)) * np.arctan(E_fl / (wm * Z_m))
                    Z_m = 1.0 + (1.0 / wm) * (L_m @ (wm * Z_m * wt_z))
                wt_ph = mult * (2.0 * T / (wm * Z_m)) * np.arctan(E_fl / (wm * Z_m)); wZ = wm * Z_m
                da_Z = (np.arctan(E_hi_all[None, :] / wZ[:, None]) - np.arctan(E_lo_all[None, :] / wZ[:, None])) / wZ[:, None]
                dda_Z = da_Z - da_0; w_ph_mk = np.zeros((Nm, nb)); w_ph_mk[:, :n_fl] = (2.0 * T * mult)[:, None] * da_Z[:, :n_fl]
                A_pp = L_p * wt_ph[None, :]; A_pC = L_p @ w_ph_mk
                da_Z_fl = da_Z.copy(); da_Z_fl[:, n_fl:] = 0.0; dda_Z_fl = dda_Z.copy(); dda_Z_fl[:, n_fl:] = 0.0
                t_mult = 2.0 * T * mult
                if mode == "stat":
                    A_CC = np.zeros((nb, nb)); A_CC[:, 0] = -rs0 * mu_st * int_th; A_CC[:, 1:] = -K_hi_st
                    A_CC -= row_scale * (mu_st * 2.0 * dos_ratio * (2.0 * T * (mult @ dda_Z_fl)))[None, :]
                    A_Cp = -(row_scale * (2.0 * mu_st * dos_ratio)[None, :]) @ (da_Z_fl.T * t_mult[None, :])
                    return np.max(np.real(eigvals(A_pp + A_pC @ np.linalg.solve(np.eye(nb) - A_CC, A_Cp))))
                use_z0 = (mode == "z0")
                A_CC = np.zeros((nb, nb)); A_CC[:, 0] = -(col0_z0 if use_z0 else col0_qp); A_CC[:, 1:] = -(K_hi_z0 if use_z0 else K_hi_qp)
                A_CC -= row_scale * (2.0 * mu_bare * dos_ratio * (2.0 * T * (mult @ dda_Z_fl)))[None, :]
                A_Cp = -(row_scale * (2.0 * mu_bare * dos_ratio)[None, :]) @ (da_Z_fl.T * t_mult[None, :])
                da_fl_sum = np.sum(da_Z_fl[:, :n_fl], axis=1)
                B_L = B_L_z0 if use_z0 else B_L_qp
                A_Cp += (rs0[:, None] * B_L) * (t_mult * da_fl_sum)[None, :]
                A_CC[:, :n_fl] += (rs0[:, None] * (B_L @ (t_mult[:, None] * dda_Z_fl[:, :n_fl])))
                if use_z0:
                    return np.max(np.real(eigvals(A_pp + A_pC @ np.linalg.solve(np.eye(nb) - A_CC, A_Cp))))
                fm_ph, fp_ph = lam_ph * fm_u, lam_ph * fp_u
                gZ_m = 2.0 * np.arctan(E_fl / (wm * Z_m))
                zZ_mat = z_r + T * lam_ph * w_ph_u**2 * (Km_r @ (1j * mult * gZ_m)); zZ_r = zZ_mat.copy()
                for _ in range(25):
                    gZ_r = 2.0 * zZ_r * np.sum(bin_int_real(zZ_r)[:, :n_fl], axis=1)
                    zZ_new = zZ_mat + fm_ph * (Pm_rr_o @ np.real(gZ_r) + 1j * (Pm_ii_o @ np.imag(gZ_r))) + fp_ph * (Pp_rr_o @ np.real(gZ_r) + 1j * (Pp_ii_o @ np.imag(gZ_r)))
                    if np.max(np.abs(zZ_new - zZ_r)) < 1e-7: zZ_r = zZ_new; break
                    zZ_r = 0.3 * zZ_new + 0.7 * zZ_r
                bin_Z_r = bin_int_real(zZ_r)[:, :n_fl]; g_fl_r = 2.0 * np.sum(bin_Z_r, axis=1); gr, gi = np.real(g_fl_r), np.imag(g_fl_r)
                W_rr = fm_ph[:, None] * Pm_rr + fp_ph[:, None] * Pp_rr; W_ii = fm_ph[:, None] * Pm_ii + fp_ph[:, None] * Pp_ii
                M_rp = np.vstack([np.real(lam_ph * w_ph_u**2 * Kp_r * wt_ph[None, :]), np.imag(lam_ph * w_ph_u**2 * Kp_r * wt_ph[None, :])])
                M_rr = np.zeros((2 * Nw_r, 2 * Nw_r)); M_rr[:Nw_r, :Nw_r] = W_rr * gr[None, :]; M_rr[:Nw_r, Nw_r:] = -W_rr * gi[None, :]
                M_rr[Nw_r:, :Nw_r] = W_ii * gi[None, :]; M_rr[Nw_r:, Nw_r:] = W_ii * gr[None, :]
                C_rC_mat = (lam_ph * w_ph_u**2 * Kp_r) @ w_ph_mk; gC_r = np.zeros((Nw_r, nb), dtype=np.complex128); gC_r[:, :n_fl] = 2.0 * bin_Z_r
                M_rC = np.vstack([np.real(C_rC_mat) + W_rr @ np.real(gC_r), np.imag(C_rC_mat) + W_ii @ np.imag(gC_r)])
                w_cut_Z = min(0.8 * E_hi_all[0] / max(Z_m[0], 1.0), 0.5 * w_ph_u)
                pole_Z0 = np.where(w_r < w_cut_Z, (0.5j * np.pi) / (Z_m[0] * z_r), 0.0); c_tot = np.sum(bin_Z_r, axis=1)
                A_Cr_re = W_aj * np.real(c_tot)[None, :]; A_Cr_im = -W_aj * np.imag(c_tot)[None, :]
                A_Cr_re[:, 0] -= W_aj @ np.real(pole_Z0); A_Cr_im[:, 0] += W_aj @ np.imag(pole_Z0)
                A_Cr_re[:, 0] += delta_wt / Z_m[0]; A_Cr = np.hstack([A_Cr_re, A_Cr_im])
                dbin_reg = (bin_Z_r - bin_0_r).copy(); dbin_reg[:, 0] -= (pole_Z0 - pole_0)
                A_CC_full = A_CC.copy(); A_CC_full[:, :n_fl] += W_aj @ np.real(dbin_reg); A_CC_full[:, 0] += delta_wt * (1.0 / Z_m[0] - 1.0)
                S_blk = np.block([[np.eye(2 * Nw_r) - M_rr, -M_rC], [-A_Cr, np.eye(nb) - A_CC_full]])
                sol = np.linalg.solve(S_blk, np.vstack([M_rp, A_Cp]))
                K_eff = A_pp + A_pC @ sol[2 * Nw_r:, :]
                if return_vec:
                    ew, ev = np.linalg.eig(K_eff); r_idx = np.where(np.abs(np.imag(ew)) < 1e-3)[0]
                    idx = r_idx[np.argmax(np.real(ew[r_idx]))] if len(r_idx) else np.argmax(np.real(ew))
                    vph = np.real(ev[:, idx]); vph /= vph[0]; pC = sol[2 * Nw_r:, :] @ vph
                    return float(np.real(ew[idx])), vph, pC, Z_m
                ew = eigvals(K_eff)
                r_ew = np.real(ew[np.abs(np.imag(ew)) < 1e-3])
                return float(np.max(r_ew)) if len(r_ew) else float(np.max(np.real(ew)))

            def solve_lc(mode):
                lo, hi = 0.15, 1.5
                while eval_Keff_1K(hi, mode) < 1.0 and hi < 12.0: hi *= 1.6
                if eval_Keff_1K(hi, mode) < 1.0: return np.nan
                return brentq(lambda l: eval_Keff_1K(l, mode) - 1.0, lo, hi, xtol=2e-3)

            def ms_from_lc(lc):
                if np.isnan(lc): return np.nan
                L_p, L_m = lc * Lp_unit, lc * Lm_unit; Z_m = np.ones(Nm)
                for _ in range(15):
                    wt_z = mult * (2.0 * T / (wm * Z_m)) * np.arctan(E_fl / (wm * Z_m))
                    Z_m = 1.0 + (1.0 / wm) * (L_m @ (wm * Z_m * wt_z))
                wt_ph = mult * (2.0 * T / (wm * Z_m)) * np.arctan(E_fl / (wm * Z_m))
                if use_25_cut:
                    w_c_m = 2.5 * w_ph_u; msk_c = (wm <= w_c_m).astype(float); Cb = msk_c[:, None] * msk_c[None, :]
                    w_hi_m = max(np.max(wm[wm <= w_c_m]) + np.pi * T, w_ph_u)
                else:
                    Cb = np.ones((Nm, Nm)); w_hi_m = (2 * edges[-1]) * np.pi * T
                def fm(mc): return np.max(np.real(eigvals((L_p - 2.0 * mc * Cb) * wt_ph[None, :]))) - 1.0
                if fm(0.0) < 0: return -0.001
                hi_m = 2.0
                while fm(hi_m) > 0 and hi_m < 256.0: hi_m *= 2.0
                if fm(hi_m) > 0: return np.nan
                mc = brentq(fm, 0.0, hi_m, xtol=1e-5)
                w_t = np.geomspace(w_ph_u, w_hi_m, 100)
                I_fl = (2.0 / np.pi) * np.sum((np.arctan(E_fl / w_t) / w_t) * np.gradient(w_t))
                return mc / (1.0 + mc * I_fl)

            lc_st = solve_lc("stat"); lc_z0 = solve_lc("z0")
            lc_fu = solve_lc("full") if do_full_Re else np.nan
            ms_st = ms_from_lc(lc_st); ms_z0 = ms_from_lc(lc_z0); ms_fu = ms_from_lc(lc_fu)
            res_l[l_nm] = (ev_sGW, eACC, ms_st, ms_prev, ms_z0, ms_fu, lc_st, lc_z0, lc_fu)
            ls = "inf" if np.isinf(l_nm) else f"{l_nm:.2f}"
            print(f"       {ls:>5s} | {ev_sGW:7.4f}   {eACC:7.4f} | {ms_st:6.4f}   {ms_prev:6.4f}   {ms_z0:6.4f}     {ms_fu:6.4f}   "
                  f"|    {lc_st:6.3f}     {lc_z0:6.3f}      {lc_fu:6.3f}")
            if check_real_loss and (np.isinf(l_nm) or abs(l_nm - 0.35) < 0.01):
                _, vph_p, pC_p, Zm_p = eval_Keff_1K(lc_fu, "full", return_vec=True)
                m_ex2 = np.arange(80); w_ex2 = (2 * m_ex2 + 1) * np.pi * T
                m_max2 = int(6.0 / (2.0 * np.pi * T))
                ed2 = np.unique(np.round(np.geomspace(80, m_max2, 110)).astype(int))
                wg2, mg2 = [], []
                for a, b in zip(ed2[:-1], ed2[1:]):
                    if b <= a: continue
                    wg2.append((2 * (0.5 * (a + b - 1)) + 1) * np.pi * T); mg2.append(float(b - a))
                wm2 = np.concatenate([w_ex2, wg2]); mult2 = np.concatenate([np.ones(len(m_ex2)), mg2])
                Z2 = np.interp(wm2, wm, Zm_p, right=1.0); vph2 = np.interp(wm2, wm, vph_p, right=0.0)
                wZ2 = wm2 * Z2
                da2_fl = (np.arctan(E_hi_all[None, :n_fl] / wZ2[:, None]) - np.arctan(E_lo_all[None, :n_fl] / wZ2[:, None])) / wZ2[:, None]
                da2_rm = (np.arctan(E_hi_all[None, n_fl:] / wm2[:, None]) - np.arctan(E_lo_all[None, n_fl:] / wm2[:, None])) / wm2[:, None]
                k_pd = np.unique(np.concatenate([np.arange(30), np.round(np.geomspace(30, 500, 35)).astype(int)]))
                w_kp = (2 * k_pd + 1) * np.pi * T; z_kp = 1j * w_kp
                mat_v = np.zeros(len(w_kp), dtype=np.complex128)
                s_fl = np.sum(da2_fl * (vph2[:, None] + pC_p[None, :n_fl]), axis=1)
                s_rm = np.sum(da2_rm * (dos_ratio[n_fl:] * pC_p[n_fl:])[None, :], axis=1)
                for ik, wk in enumerate(w_kp):
                    nm_a, np_a = np.abs(wk - wm2), np.abs(wk + wm2)
                    Wm = mu_bare - np.sum(B_mu[:, None] * np.log((Om_hi[:, None]**2 + nm_a[None, :]**2) / (Om_lo[:, None]**2 + nm_a[None, :]**2)), axis=0)
                    Wp = mu_bare - np.sum(B_mu[:, None] * np.log((Om_hi[:, None]**2 + np_a[None, :]**2) / (Om_lo[:, None]**2 + np_a[None, :]**2)), axis=0)
                    mat_v[ik] = -np.sum((2.0 * T * mult2) * (Wm + Wp) * (s_fl + s_rm))
                ac = pade_coeffs(z_kp, mat_v)
                pd_fl = np.real(pade_eval(eps_b[:6] + 5e-5j, z_kp, ac))
                rel_0 = abs(pC_p[0] - pd_fl[0]) / abs(pd_fl[0])
                max_rel_m = float(np.max(np.abs(pC_p[:6] - pd_fl)) / abs(pd_fl[0]))
                print(f"         [Pade Audit theta=1.05, l={ls:>3s}]: phi^C(0..E_fl)={pC_p[0]:+.3f}..{pC_p[n_fl-1]:+.3f}, "
                      f"bin0 err={rel_0*100:.2f}%, max|dphi|/|phi(0)| (bins 0..5)={max_rel_m*100:.2f}%")
                assert rel_0 < 0.01 and max_rel_m < 0.06
        return res_l

    r105 = analyze_matbg(1.05, -2.0, Nk=12, check_real_loss=True, do_full_Re=True)
    r115 = analyze_matbg(1.15, -2.0, Nk=12, check_real_loss=False, do_full_Re=True)
    r140 = analyze_matbg(1.40, -2.5, Nk=12, check_real_loss=False, do_full_Re=True)

    # Core MATBG assertions:
    # 1) Pure-plasmon s-wave collapses under s-qpGW (A_CC(1K) < 0.01 at 1.05 & 1.15 deg vs s-GW > 1.3!)
    assert r105[np.inf][0] > 1.3 and r105[np.inf][1] < 0.01 and r115[np.inf][0] > 1.4 and r115[np.inf][1] < 0.01
    assert all(r140[l][1] < 0.50 for l in [np.inf, 7.0, 3.0, 1.5, 0.35])
    # 2) Const-phi^C(0) predicts anti-conventional increase, whereas EXACT Re phi^C(|eps|)
    #    raises mu*_FULL above static AND reverses to conventional monotonic decrease across ALL 3 angles!
    assert r105[0.35][4] > r105[np.inf][4] and r115[0.35][4] > r115[np.inf][4] and r140[0.35][4] > r140[np.inf][4]
    assert r105[0.35][5] < r105[np.inf][5] and r115[0.35][5] < r115[np.inf][5] and r140[0.35][5] < r140[np.inf][5]
    assert r105[0.35][8] < r105[np.inf][8] and r115[0.35][8] < r115[np.inf][8] and r140[0.35][8] < r140[np.inf][8]
    assert r105[np.inf][5] > r105[np.inf][2] and r115[np.inf][5] > r115[np.inf][2] and r140[np.inf][5] > r140[np.inf][2]

    # [4C] Exact electrostatic audit of all 5 MATBG external-screening experiments (q_F = 0.15 nm^-1)
    print("\n  [4C] Exact Electrostatic Audit of All 5 MATBG External-Screening Experiments (q_F = 0.15 nm^-1):")
    qF, kap, alpha_hbn = 0.15, 4.0, np.sqrt(6.9 / 3.7)
    S_step_7 = 1.0 - np.exp(-2.0 * qF * 7.0); S_step_125 = 1.0 - np.exp(-2.0 * qF * 12.5)
    V22 = e2_2pi / (kap * qF); S_liu = 1.0 - np.exp(-2.0 * qF * 3.0) * (V22 * 0.28) / (1.0 + V22 * 0.28)
    S_bar = 1.0 - np.exp(-2.0 * qF * 0.35)
    beta_8k, beta_19k = (8000.0 - kap) / (8000.0 + kap), (19000.0 - kap) / (19000.0 + kap)
    S_sto_8k, S_sto_19k = 1.0 - beta_8k * np.exp(-2.0 * qF * 3.0), 1.0 - beta_19k * np.exp(-2.0 * qF * 3.0)
    S_sto_8k_a, S_sto_19k_a = 1.0 - beta_8k * np.exp(-2.0 * qF * alpha_hbn * 3.0), 1.0 - beta_19k * np.exp(-2.0 * qF * alpha_hbn * 3.0)
    dS_sto_pct = (S_sto_19k - S_sto_8k) / S_sto_8k * 100.0; dS_sto_ani_pct = (S_sto_19k_a - S_sto_8k_a) / S_sto_8k_a * 100.0
    q_sto = kap / (8000.0 * 3.0)
    print(f"    Stepanov 2020 & Saito 2020 (graphite gate w=7.0..12.5 nm): S_ext = {S_step_7:.4f} .. {S_step_125:.4f} (negligible V reduction)")
    print(f"    Liu 2021 (BLG at d=3.0 nm):       S_ext = {S_liu:.4f}")
    print(f"    Barrier 2026 (tTBG at l=0.35 nm): S_ext = {S_bar:.4f} ({(1.0-S_bar)*100:.1f}% bare V suppressed)")
    print(f"    Gao 2026 (STO d=3nm, 8k->19k):    beta = {beta_8k:.6f}->{beta_19k:.6f}, S_iso={S_sto_8k:.5f}->{S_sto_19k:.5f} (dS/S={dS_sto_pct:+.4f}%, aniso {dS_sto_ani_pct:+.4f}%)")
    print(f"    Static STO crossover momentum:    q_STO = {q_sto:.2e} nm^-1 (lambda_STO = {2*np.pi/q_sto/1e3:.1f} um)")
    assert abs(dS_sto_pct) < 0.05 and q_sto < 2e-4 and S_bar < 0.12

    # [4D] Dynamical SrTiO3 soft-mode LST permittivity
    cm2meV = 0.1239842; eps_inf_sto = 5.2; wLO1_sto = 171.0 * cm2meV
    wTO2_sto, wLO2_sto = 175.0 * cm2meV, 474.0 * cm2meV; wTO3_sto, wLO3_sto = 545.0 * cm2meV, 795.0 * cm2meV
    P_hard_sto = eps_inf_sto * (wLO2_sto / wTO2_sto)**2 * (wLO3_sto / wTO3_sto)**2
    wTO1_8k = wLO1_sto * np.sqrt(P_hard_sto / 8000.0); wTO1_19k = wLO1_sto * np.sqrt(P_hard_sto / 19000.0); wTO1_25k = wLO1_sto * np.sqrt(P_hard_sto / 25000.0)
    def eps_sto_iw(w_meV, wTO1):
        return (eps_inf_sto * ((wLO1_sto**2 + w_meV**2) / (wTO1**2 + w_meV**2))
                * ((wLO2_sto**2 + w_meV**2) / (wTO2_sto**2 + w_meV**2))
                * ((wLO3_sto**2 + w_meV**2) / (wTO3_sto**2 + w_meV**2)))
    w_probe = [0.0, 1.5, 4.3, 10.0, 20.0, 50.0, 100.0]
    e19_vals = [eps_sto_iw(w, wTO1_19k) for w in w_probe]; e8_vals = [eps_sto_iw(w, wTO1_8k) for w in w_probe]
    b8_43, b19_43 = (e8_vals[2] - kap) / (e8_vals[2] + kap), (e19_vals[2] - kap) / (e19_vals[2] + kap)
    S8_43, S19_43 = 1.0 - b8_43 * np.exp(-2.0 * qF * 3.0), 1.0 - b19_43 * np.exp(-2.0 * qF * 3.0)
    dS_iw43_pct = (S19_43 - S8_43) / S8_43 * 100.0
    b19_100 = (e19_vals[6] - kap) / (e19_vals[6] + kap); S19_100 = 1.0 - b19_100 * np.exp(-2.0 * qF * 3.0)
    w_FK_19k = np.sqrt((wLO1_sto**2 * P_hard_sto + kap * wTO1_19k**2) / (P_hard_sto + kap))
    print(f"\n  [4D] Dynamical SrTiO3 Soft-Mode LST Permittivity (3-mode F1u, P_hard={P_hard_sto:.2f}):")
    print(f"    w_TO1(E): {wTO1_8k:.2f} meV (8k) -> {wTO1_19k:.2f} meV (19k) -> {wTO1_25k:.2f} meV (25k)")
    print("    eps_STO(iw) at 19k: " + ", ".join(f"{w:g}meV:{e:.1f}" for w, e in zip(w_probe, e19_vals)))
    print(f"    Reststrahlen Re(eps)<0: [{wTO1_19k:.2f}..{wTO1_8k:.2f}, {wLO1_sto:.2f}] meV; FK pole: {w_FK_19k:.2f} meV")
    print(f"    At iw=100 meV: eps_STO={e19_vals[6]:.2f}, beta={b19_100:.3f}, S_ext={S19_100:.3f} (vs static 0.594); dS(iw=4.3meV)={dS_iw43_pct:+.4f}%")
    assert 1.0 < wTO1_19k < 1.8 and 1.8 < wTO1_8k < 2.5 and e19_vals[0] > 1e4 and e19_vals[6] < 12.0 and abs(dS_iw43_pct) < 0.05


if __name__ == "__main__":
    t0 = time.time()
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.1f} s.")
    print("=" * 78)
