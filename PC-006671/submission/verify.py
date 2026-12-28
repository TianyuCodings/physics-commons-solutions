#!/usr/bin/env python3
"""
Verification script for Physics Commons PC-006671 (PC-6671):
  Relative roles of phonon-mediated and plasmon-mediated pairing in
  superconducting few-layer and moire graphene.

Dependencies: Python 3 stdlib, numpy, scipy ONLY. No network access.
Reproduces and verifies every theorem, analytical identity, benchmark, and
quantitative table reported in SOLUTION.md, and exits 0 iff all assertions pass.
"""

import time
import numpy as np
from scipy.linalg import eigvals, eigvalsh, eigh
from scipy.optimize import nnls

# Physical constants (eV, nm, K)
kB = 8.617333262e-5                 # eV/K
e2_2pi = 2.0 * np.pi * 1.4399645    # 2*pi*e^2 = 9.04756 eV*nm (vacuum)
hbar_vs = 0.6582119569 * 0.02       # v_s = 2e6 cm/s -> hbar*v_s = 0.013164 eV*nm
g0_ac = 0.474                       # eV*nm^2 (Chou et al. 2106.13231 / 2204.09811)


# ==============================================================================
# MODULE 1: EXACT REAL-AXIS s-qpGW IDENTITIES, ANTI-ADIABATIC PURE-PLASMON
#           THEOREM, 2605.21700 BENCHMARK, AND SCREENING-INVERSION THEOREM
# ==============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: EXACT REAL-AXIS s-qpGW, ANTI-ADIABATIC THEOREM & 2605.21700 BENCHMARK")
    print("=" * 78)

    # 1A. Machine-precision verification of exact finite-T Matsubara continuation
    #     kernels S_T(z; E', Om) and R_T(z; E', Om) (both on i*w_n and via Pade).
    T_chk = 0.02
    Ep_chk = 0.35
    Om_chk = 0.55

    def S_T_exact(z, Ep, Om, T):
        fE = 1.0 / (np.exp(Ep / T) + 1.0)
        nB = 1.0 / (np.exp(Om / T) - 1.0)
        A = 1.0 - fE + nB
        B = fE + nB
        return (1.0 / (2.0 * Ep)) * (
            2.0 * (Ep + Om) * A / ((Ep + Om)**2 - z**2)
            + 2.0 * (Ep - Om) * B / ((Ep - Om)**2 - z**2)
        )

    def R_T_exact(z, Ep, Om, T):
        fE = 1.0 / (np.exp(Ep / T) + 1.0)
        nB = 1.0 / (np.exp(Om / T) - 1.0)
        A = 1.0 - fE + nB
        B = fE + nB
        return A / ((Ep + Om)**2 - z**2) + B / ((Ep - Om)**2 - z**2)

    # Direct Matsubara sum over n' in [-N_sum, N_sum-1]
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

    # Vidberg-Serene Pade analytic continuation check on real axis z = w + i*eta
    def pade_coeffs(z, f):
        n = len(z)
        g = np.zeros((n, n), dtype=np.complex128)
        g[0, :] = f
        for i in range(1, n):
            g[i, i:] = (g[i - 1, i - 1] - g[i - 1, i:]) / ((z[i:] - z[i - 1]) * g[i - 1, i:])
        return np.diag(g)

    def pade_eval(z_eval, z, a):
        val = np.zeros_like(z_eval, dtype=np.complex128)
        for i in range(len(z) - 1, 0, -1):
            val = a[i] * (z_eval - z[i - 1]) / (1.0 + val)
        return a[0] / (1.0 + val)

    # Vidberg-Serene Pade in z^2 (exploiting exact even parity of S_T, R_T)
    z_in = 1j * w_test[:4]
    z2_in = z_in**2
    a_S = pade_coeffs(z2_in, S_T_exact(z_in, Ep_chk, Om_chk, T_chk))
    a_R = pade_coeffs(z2_in, R_T_exact(z_in, Ep_chk, Om_chk, T_chk))
    z_real = np.linspace(0.05, 1.20, 20) + 0.05j
    err_S_pade = np.max(np.abs(pade_eval(z_real**2, z2_in, a_S) - S_T_exact(z_real, Ep_chk, Om_chk, T_chk)))
    err_R_pade = np.max(np.abs(pade_eval(z_real**2, z2_in, a_R) - R_T_exact(z_real, Ep_chk, Om_chk, T_chk)))
    print(f"  [1A] Exact continuation checks: imag err S={err_S_imag:.2e}, R={err_R_imag:.2e}; "
          f"Pade real-axis err S={err_S_pade:.2e}, R={err_R_pade:.2e}")
    assert err_S_imag < 1e-12 and err_R_imag < 1e-12
    assert err_S_pade < 1e-11 and err_R_pade < 1e-11

    # 1B. Anti-adiabatic suppression of pure-plasmon s-wave pairing on Peng et al. (2309.14767)
    #     Lorentzian plasmon model: mu_C(i*nu) = mu * [1 - alpha * Om^2 / (Om^2 + nu^2)], E_cut = E_F = 1.
    def eval_lorentzian_plasmon(mu_val, alpha_val, Om_val, T_val=0.01):
        # Unprojected s-GW(noZ) and s-GW(Z) on Matsubara axis
        Nm = 200
        m = np.arange(Nm)
        w = (2 * m + 1) * np.pi * T_val
        dm = np.abs(w[:, None] - w[None, :])
        sm = w[:, None] + w[None, :]
        K_d = mu_val * (1.0 - alpha_val * Om_val**2 / (Om_val**2 + dm**2))
        K_s = mu_val * (1.0 - alpha_val * Om_val**2 / (Om_val**2 + sm**2))
        K_p = K_d + K_s
        K_m = K_d - K_s
        I_E0 = (2.0 / w) * np.arctan(1.0 / w)
        Z_m = 1.0 - (T_val / w) * (K_m @ (w * I_E0))
        I_EZ = (2.0 / (Z_m * w)) * np.arctan(1.0 / (Z_m * w))
        ev_noZ = np.max(np.real(eigvals(-T_val * K_p * I_E0[None, :])))
        ev_Z = np.max(np.real(eigvals(-T_val * K_p * I_EZ[None, :])))

        # Exact real-axis s-qpGW flavor (i) and flavor (ii) on eps in (0, 1]
        Ne = 120
        u_max = np.arcsinh(1.0 / T_val)
        du = u_max / Ne
        u = (np.arange(Ne) + 0.5) * du
        eps = T_val * np.sinh(u)
        deps = T_val * np.cosh(u) * du
        th = np.tanh(eps / (2.0 * T_val))
        x = Om_val / (2.0 * T_val)
        cth = 1.0 if x > 30.0 else 1.0 / np.tanh(x)
        A = 0.5 * (th + cth)
        B = 0.5 * (cth - th)
        eta = 0.02
        z2 = (eps + 1j * eta)**2
        Ep_p = eps + Om_val
        Ep_m = eps - Om_val
        wp = mu_val * alpha_val
        S_dyn = (wp * Om_val) * np.real(
            A[None, :] * 2.0 * Ep_p[None, :] / (Ep_p[None, :]**2 - z2[:, None])
            + B[None, :] * 2.0 * Ep_m[None, :] / (Ep_m[None, :]**2 - z2[:, None])
        ) / (2.0 * eps[None, :])
        ReZC = (wp * Om_val) * np.real(
            A[None, :] / (Ep_p[None, :]**2 - z2[:, None])
            + B[None, :] / (Ep_m[None, :]**2 - z2[:, None])
        ) @ deps
        K_qp = mu_val * (th / eps)[None, :] - S_dyn
        M1 = -K_qp * deps[None, :]
        M2 = M1 / (1.0 + ReZC)[:, None]
        ev_qp1 = np.max(np.real(eigvals(M1)))
        ev_qp2 = np.max(np.real(eigvals(M2)))
        return ev_noZ, ev_Z, ev_qp1, ev_qp2

    print("\n  [1B] Peng (2309.14767) Lorentzian Plasmon Model (mu=2.0, E_cut=E_F=1, T/E_F=0.01):")
    print("       alpha  Om/EF | s-GW(noZ)  s-GW(Z) |  qpGW-i   qpGW-ii | ratio s-GW(Z)/qpGW-ii")
    res_lor = {}
    for alpha_v in [0.70, 0.85]:
        for Om_v in [0.2, 0.5, 1.0, 1.5, 2.5]:
            e0, eZ, q1, q2 = eval_lorentzian_plasmon(2.0, alpha_v, Om_v, T_val=0.01)
            res_lor[(alpha_v, Om_v)] = (e0, eZ, q1, q2)
            print(f"        {alpha_v:4.2f}   {Om_v:4.1f} |   {e0:7.4f}  {eZ:7.4f} | {q1:7.4f}   {q2:7.4f} | {eZ / max(q2, 1e-12):10.1f}x")
    # Adiabatic quantitative match at Om/EF=0.2, alpha=0.70 (within 10%):
    assert abs(res_lor[(0.70, 0.2)][0] - res_lor[(0.70, 0.2)][2]) / res_lor[(0.70, 0.2)][0] < 0.10
    assert abs(res_lor[(0.70, 0.2)][1] - res_lor[(0.70, 0.2)][3]) / res_lor[(0.70, 0.2)][1] < 0.10
    # Anti-adiabatic collapse at Om/EF=1.5, alpha=0.85 (>200x suppression) and Om/EF=2.5 (>2000x):
    assert res_lor[(0.85, 1.5)][1] > 0.65
    assert res_lor[(0.85, 1.5)][2] < 0.01 and res_lor[(0.85, 1.5)][3] < 0.005
    assert res_lor[(0.85, 2.5)][1] / res_lor[(0.85, 2.5)][3] > 2000.0

    # 1C. Hwang-Das Sarma 2D monolayer graphene benchmark vs Spataru et al. (2605.21700 Fig. 7)
    #     Parameters verbatim from 2605.21700: n = 9.5e13 cm^-2, a = 0.2455 nm, hvF = 0.65 eV*nm,
    #     Fermi window +-0.5 eV, 20x artificially enhanced DOS, T = 10 K.
    n_gr = 0.95
    kF_gr = np.sqrt(np.pi * n_gr)
    hvF_gr = 0.65
    EF_gr = hvF_gr * kF_gr
    D0_gr = 2.0 * EF_gr / (np.pi * hvF_gr**2)
    NF_1 = D0_gr / 4.0

    def neg_Pi_hds(q, nu):
        x = q / kF_gr
        y = nu / EF_gr
        r = np.sqrt(x**2 + y**2)
        t = (2.0 + 1j * y) / x
        s = np.sqrt(1.0 - t) * np.sqrt(1.0 + t)
        asin_t = -1j * np.log(1j * t + s)
        return D0_gr * (1.0 + (x**2 / (4.0 * r)) * (0.5 * np.pi - np.real(t * s + asin_t)))

    # Kramers-Kronig check for HDS dielectric function at q = 0.5*kF
    q_kk = 0.5 * kF_gr
    v_kk = e2_2pi / q_kk
    eps_stat_kk = 1.0 + v_kk * neg_Pi_hds(q_kk, 1e-12)
    nu_kk = np.geomspace(1e-4, 40.0, 400)
    # Exact check: 1/eps(q,0) = 1 - (2/pi) int_0^inf (dw/w) (-Im 1/eps(q,w)) via imaginary-axis pole fit
    y_kk = 1.0 - 1.0 / (1.0 + v_kk * neg_Pi_hds(q_kk, nu_kk))
    Om_kk = np.geomspace(5e-3, 25.0, 28)
    w_kk, _ = nnls((Om_kk[None, :]**2 / (Om_kk[None, :]**2 + nu_kk[:, None]**2)), y_kk)
    kk_rel_err = abs(np.sum(w_kk) - (1.0 - 1.0 / eps_stat_kk)) / (1.0 - 1.0 / eps_stat_kk)
    assert kk_rel_err < 1e-3

    # 2D shell-averaged intravalley W^C(q, i*nu) excluding EPW q=0 cell
    a_gr = 0.2455
    A_BZ = 8.0 * np.pi**2 / (np.sqrt(3.0) * a_gr**2)
    q_min_cell = np.sqrt(A_BZ / (120.0 * 120.0 * np.pi))
    n_k, n_th = 12, 80
    k1 = (EF_gr + np.linspace(-0.5, 0.5, n_k)) / hvF_gr
    th_arr = np.linspace(0.5 * np.pi / n_th, np.pi - 0.5 * np.pi / n_th, n_th)
    q_list, w_list = [], []
    w_tot = 0.0
    for ka in k1:
        for kb in k1:
            q_ab = np.sqrt(ka**2 + kb**2 - 2.0 * ka * kb * np.cos(th_arr))
            ff = 0.5 * (1.0 + np.cos(th_arr))
            mask = q_ab > q_min_cell
            w_ab = (ka / kF_gr) * (kb / kF_gr) / (n_k * n_k * n_th)
            w_tot += n_th * w_ab
            q_list.append(q_ab[mask])
            w_list.append(w_ab * ff[mask])
    q_arr = np.concatenate(q_list)
    w_arr = np.concatenate(w_list) / w_tot
    q_edges = np.linspace(q_min_cell, np.max(q_arr) + 1e-6, 61)
    q_c = 0.5 * (q_edges[:-1] + q_edges[1:])
    w_c = np.zeros(60)
    np.add.at(w_c, np.clip(np.digitize(q_arr, q_edges) - 1, 0, 59), w_arr)
    v_c = e2_2pi / q_c

    def mu_C_gr(nu_a):
        nu_a = np.atleast_1d(np.abs(nu_a))
        Pi_i = neg_Pi_hds(q_c[:, None], np.maximum(nu_a[None, :], 1e-12))
        return NF_1 * np.sum(w_c[:, None] * (v_c[:, None] / (1.0 + v_c[:, None] * Pi_i)), axis=0)

    mu_stat_1x = mu_C_gr(0.0)[0]
    mu_bare_1x = NF_1 * np.sum(w_c * v_c)

    # Solve nonlinear isotropic Eliashberg gap Delta_0 at T=10 K for 20x-DOS graphene
    # Phonon modes from 2605.21700 Fig. 2a (total lambda_1x = 0.065 -> lambda_20x = 1.30)
    ph_modes = [(0.025, 0.007), (0.168, 0.033), (0.195, 0.025)]
    T_10 = 10.0 * kB
    Nm_g = 220
    wm_g = (2 * np.arange(Nm_g) + 1) * np.pi * T_10
    dm_g = wm_g[:, None] - wm_g[None, :]
    sm_g = wm_g[:, None] + wm_g[None, :]
    Lp_g = np.zeros((Nm_g, Nm_g))
    Lm_g = np.zeros((Nm_g, Nm_g))
    for w0, l0 in ph_modes:
        Lp_g += (20.0 * l0) * (w0**2 / (dm_g**2 + w0**2) + w0**2 / (sm_g**2 + w0**2))
        Lm_g += (20.0 * l0) * (w0**2 / (dm_g**2 + w0**2) - w0**2 / (sm_g**2 + w0**2))

    def solve_gap_20x(mu_eff_val, E_win=0.50):
        Z = np.ones(Nm_g)
        phi = np.full(Nm_g, 0.03)
        for _ in range(180):
            D = np.sqrt((wm_g * Z)**2 + phi**2)
            # Exact finite-band weight: T * int_{-E_win}^{E_win} dE/(D^2+E^2) = (2*T/D)*arctan(E_win/D)
            # -> equals (pi*T/D) as E_win -> inf!
            wt = (2.0 * T_10 / D) * np.arctan(E_win / D)
            Z_new = 1.0 + (1.0 / wm_g) * (Lm_g @ (wm_g * Z * wt))
            phi_new = (Lp_g - 2.0 * mu_eff_val) @ (phi * wt)
            if np.max(np.abs(phi_new - phi)) < 1e-8:
                Z, phi = Z_new, phi_new
                break
            Z = 0.6 * Z_new + 0.4 * Z
            phi = 0.6 * phi_new + 0.4 * phi
        return (phi[0] / Z[0]) * 1e3  # meV

    D_mu01 = solve_gap_20x(0.10)
    D_mu02 = solve_gap_20x(0.20)
    D_mu031 = solve_gap_20x(0.31)
    # 20x-DOS graphene (2605.21700 Fig. 7: W^C fixed at 1x graphene RPA, N(E_F) enhanced 20x, window +-0.5 eV)
    # Identical implicit nonlinear Eliashberg solver for BOTH s-GW_static and s-qpGW (always stable for large mu!):
    mu_stat_20 = 20.0 * mu_stat_1x
    w_max_g = wm_g[-1] + np.pi * T_10
    w_tail_g = np.geomspace(w_max_g, 25.0, 120)

    def solve_nonlinear_20x(is_dynamic):
        mu_wm = (20.0 * mu_C_gr(wm_g)) if is_dynamic else np.full_like(wm_g, mu_stat_20)
        mu_tl = (20.0 * mu_C_gr(w_tail_g)) if is_dynamic else np.full_like(w_tail_g, mu_stat_20)
        I_hi = (2.0 / np.pi) * np.sum(mu_tl * (np.arctan(0.50 / w_tail_g) / w_tail_g) * np.gradient(w_tail_g))
        Z = np.ones(Nm_g)
        phi_ph = np.full(Nm_g, 0.03)
        phi_C = -0.01
        for _ in range(250):
            phi_tot = phi_ph + phi_C
            D = np.sqrt((wm_g * Z)**2 + phi_tot**2)
            wt = (2.0 * T_10 / D) * np.arctan(0.50 / D)
            Z_new = 1.0 + (1.0 / wm_g) * (Lm_g @ (wm_g * Z * wt))
            phi_ph_new = Lp_g @ (phi_tot * wt)
            denom_C = 1.0 + I_hi + np.sum(2.0 * mu_wm * wt)
            phi_C_new = -np.sum(2.0 * mu_wm * wt * phi_ph_new) / denom_C
            if np.max(np.abs(phi_ph_new - phi_ph)) < 1e-8 and abs(phi_C_new - phi_C) < 1e-8:
                Z, phi_ph, phi_C = Z_new, phi_ph_new, phi_C_new
                break
            Z = 0.6 * Z_new + 0.4 * Z
            phi_ph = 0.6 * phi_ph_new + 0.4 * phi_ph
            phi_C = 0.6 * phi_C_new + 0.4 * phi_C
        return ((phi_ph[0] + phi_C) / Z[0]) * 1e3

    D_stat_20 = solve_nonlinear_20x(is_dynamic=False)
    D_qp_20 = solve_nonlinear_20x(is_dynamic=True)
    # Closed-form effective mu*_qpGW at w_ph = 0.168 eV for comparison with 2605.21700's fitted mu*_2D = 0.31:
    w_q20 = np.geomspace(0.168, 25.0, 160)
    I_qp_20 = (2.0 / np.pi) * np.sum(20.0 * mu_C_gr(w_q20) * (np.arctan(0.50 / w_q20) / w_q20) * np.gradient(w_q20))
    mu_star_qp_20 = mu_stat_20 / (1.0 + I_qp_20)
    print(f"\n  [1C] 2605.21700 Fig. 7 Benchmark (20x-DOS graphene, T=10 K, KK err={kk_rel_err:.2e}):")
    print(f"       1x HDS graphene: mu_stat={mu_stat_1x:.4f}, mu_bare={mu_bare_1x:.4f}")
    print(f"       Delta_0(mu*=0.10)={D_mu01:.2f} meV (pub 40.7), Delta_0(0.20)={D_mu02:.2f} (pub 31.5), Delta_0(0.31)={D_mu031:.2f} (pub 24.0)")
    print(f"       s-GW_static: Delta_0={D_stat_20:.2f} meV (pub 3.0); s-qpGW (mu*_qp={mu_star_qp_20:.3f}): Delta_0={D_qp_20:.2f} meV (pub 24.0)")
    assert 35.0 < D_mu01 < 44.0 and 27.0 < D_mu02 < 35.0 and 19.0 < D_mu031 < 27.0
    assert D_stat_20 < 5.0 and D_qp_20 > 4.0 * D_stat_20

    # 1D. Analytical verification of Non-Monotonic Screening Inversion Theorem:
    #     mu*_qpGW(eps) = N1*V1 / [(eps + Pi*V1)*(1 + I_stat + c*V1/eps)]
    #     peaks at eps_* = V1*sqrt(Pi*c / (1 + I_stat))!
    N1_t, V1_t, Pi_t, c_t = 0.64, 39.0, 2.5, 0.35
    for I_st_t in [0.0, 0.35]:
        eps_star_exact = V1_t * np.sqrt(Pi_t * c_t / (1.0 + I_st_t))

        def mu_star_analytic(eps, Ist=I_st_t):
            return (N1_t * V1_t) / ((eps + Pi_t * V1_t) * (1.0 + Ist + c_t * V1_t / eps))

        eps_scan = np.linspace(0.5 * eps_star_exact, 1.5 * eps_star_exact, 20001)
        eps_peak_num = eps_scan[np.argmax(mu_star_analytic(eps_scan))]
        h = 1e-3
        d1 = (mu_star_analytic(eps_star_exact + h) - mu_star_analytic(eps_star_exact - h)) / (2 * h)
        d2 = (mu_star_analytic(eps_star_exact + h) - 2 * mu_star_analytic(eps_star_exact) + mu_star_analytic(eps_star_exact - h)) / h**2
        # Analytical second derivative at eps_*:
        D_star = (1.0 + I_st_t) * eps_star_exact + (Pi_t * (1.0 + I_st_t) + c_t) * V1_t + Pi_t * c_t * V1_t**2 / eps_star_exact
        d2_exact = -2.0 * N1_t * Pi_t * c_t * V1_t**3 / (eps_star_exact**3 * D_star**2)
        print(f"  [1D] Screening Inversion Theorem (I_stat={I_st_t:.2f}): eps_*={eps_star_exact:.4f}, "
              f"num peak={eps_peak_num:.4f}, d(mu*)/deps={d1:.2e}, d2(mu*)/deps2={d2:.2e} (analytic {d2_exact:.2e})")
        assert abs(eps_peak_num - eps_star_exact) / eps_star_exact < 1e-4
        assert abs(d1) < 1e-10 and d2 < 0 and abs(d2 - d2_exact) / abs(d2_exact) < 1e-5


# ==============================================================================
# MODULE 2: EXACT 6-BAND RTG (SC1 & SC2) — PLASMONS, EXACT MOMENTUM/OVERLAP mu*,
#           CONVERGED FULL LINEARIZED ELIASHBERG Tc(eps, d), & STATIC RPA KL
# ==============================================================================
a_gr_rtg = 0.246
v0_r = (np.sqrt(3.0) / 2.0) * a_gr_rtg * 3.1
v3_r = (np.sqrt(3.0) / 2.0) * a_gr_rtg * (-0.29)
v4_r = (np.sqrt(3.0) / 2.0) * a_gr_rtg * (-0.141)
g1_r, g2_r, dlt_r, D2_r = 0.38, -0.015, -0.0105, -0.0023


def H_rtg_6band(kx, ky, Delta1, tau=1):
    """Exact 6x6 RTG Hamiltonian (Ghazaryan 2109.00011 Eq. S1 / Chou 2106.13231 Eq. S1)."""
    pi_k = tau * kx + 1j * ky
    pic = np.conj(pi_k)
    H = np.zeros(np.shape(kx) + (6, 6), dtype=np.complex128)
    H[..., 0, 0] = dlt_r + Delta1 + D2_r
    H[..., 1, 1] = Delta1 + D2_r
    H[..., 2, 2] = -2.0 * D2_r
    H[..., 3, 3] = -2.0 * D2_r
    H[..., 4, 4] = -Delta1 + D2_r
    H[..., 5, 5] = dlt_r - Delta1 + D2_r
    H[..., 0, 1] = v0_r * pic; H[..., 0, 2] = v4_r * pic; H[..., 0, 3] = v3_r * pi_k; H[..., 0, 5] = 0.5 * g2_r
    H[..., 1, 2] = g1_r;       H[..., 1, 3] = v4_r * pic
    H[..., 2, 3] = v0_r * pic; H[..., 2, 4] = v4_r * pic; H[..., 2, 5] = v3_r * pi_k
    H[..., 3, 4] = g1_r;       H[..., 3, 5] = v4_r * pic
    H[..., 4, 5] = v0_r * pic
    for i in range(6):
        for j in range(i + 1, 6):
            H[..., j, i] = np.conj(H[..., i, j])
    return H


def run_module_2():
    print("\n" + "=" * 78)
    print("MODULE 2: EXACT 6-BAND RTG (SC1 & SC2) — PLASMONS, ELIASHBERG Tc & KL")
    print("=" * 78)

    def analyze_rtg_state(label, D1, n_e_12, gamma_fl, do_full_eliashberg=False):
        Nk_fs = 180
        kmax_fs = 0.50
        k1 = np.linspace(-kmax_fs, kmax_fs, Nk_fs)
        dk = k1[1] - k1[0]
        KX, KY = np.meshgrid(k1, k1, indexing='ij')
        E_fs, U_fs = np.linalg.eigh(H_rtg_6band(KX, KY, D1, tau=1))
        Ev = E_fs[:, :, 2]
        Uv = U_fs[:, :, :, 2]
        Ev_sorted = np.sort(Ev.ravel())[::-1]
        wt_fs2 = (dk / (2.0 * np.pi))**2
        idx_mu = min(len(Ev_sorted) - 1, max(1, int(round((abs(n_e_12) * 0.01 / gamma_fl) / wt_fs2))))
        mu = Ev_sorted[idx_mu]
        EF = Ev_sorted[0] - mu

        eta_fs = 0.00035
        w_fs = np.exp(-0.5 * ((Ev - mu) / eta_fs)**2) / (np.sqrt(2.0 * np.pi) * eta_fs)
        N1_EF = np.sum(w_fs) * wt_fs2
        m_fs = w_fs > 0.05 * np.max(w_fs)
        kx_f, ky_f, U_f, w_f = KX[m_fs], KY[m_fs], Uv[m_fs], w_fs[m_fs]
        w_f = w_f / np.sum(w_f)
        k_rad = np.hypot(kx_f, ky_f)
        k_min, k_max_r, k_rms = np.min(k_rad), np.max(k_rad), np.sqrt(np.sum(w_f * k_rad**2))
        sub_wt = np.sum(w_f[:, None] * np.abs(U_f)**2, axis=0)
        # Layer-diagonal polarization sum_{l=1..3} (w_{lA} + w_{lB})^2 (Chou 2106.13231)
        lay_pol = sum((sub_wt[2*l] + sub_wt[2*l + 1])**2 for l in range(3))
        lam_ac = g0_ac * N1_EF * lay_pol
        w_ac = 2.0 * hbar_vs * k_rms

        print(f"\n  [{label}] D1={D1*1e3:.0f} meV, n_e={n_e_12:.2f}e12 cm^-2, gamma={gamma_fl}:")
        print(f"    EF={EF*1e3:.2f} meV (TF={EF/kB:.1f} K), k_FS in [{k_min:.3f}, {k_max_r:.3f}] nm^-1, "
              f"N1(EF)={N1_EF:.3f} eV^-1 nm^-2, B3={sub_wt[5]:.3f}")
        print(f"    Acoustic phonon: lay_pol={lay_pol:.3f}, lam_ac={lam_ac:.3f}, w_ac(2kF)={w_ac*1e3:.2f} meV (w_ac/EF={w_ac/EF:.2f})")

        # Subsample FS states deterministically
        rng = np.random.default_rng(42)
        idx_sub = rng.choice(len(kx_f), size=min(240, len(kx_f)), replace=False, p=w_f)
        kx_s, ky_s, U_s = kx_f[idx_sub], ky_f[idx_sub], U_f[idx_sub]
        ov_fs = np.abs(U_s @ U_s.conj().T)**2
        q_fs = np.hypot(kx_s[:, None] - kx_s[None, :], ky_s[:, None] - ky_s[None, :])
        mask_neq = q_fs > 0.01
        ov_fs_avg = np.mean(ov_fs[mask_neq])
        q_p_edges = np.linspace(0.01, np.max(q_fs[mask_neq]) + 1e-4, 17)
        q_p_c = 0.5 * (q_p_edges[:-1] + q_p_edges[1:])
        w_qp, _ = np.histogram(q_fs[mask_neq], bins=q_p_edges, weights=ov_fs[mask_neq])
        w_qp /= np.sum(w_qp)

        # Wide-band exact 6-band overlap-weighted DOS Nov(E) & typical q(E) up to 1.2 eV
        Nk_w = 130
        kmax_w = 1.65
        kw1 = np.linspace(-kmax_w, kmax_w, Nk_w)
        dkw = kw1[1] - kw1[0]
        KWX, KWY = np.meshgrid(kw1, kw1, indexing='ij')
        E_w, U_w = np.linalg.eigh(H_rtg_6band(KWX, KWY, D1, tau=1))
        wt_w = (dkw / (2.0 * np.pi))**2
        E_edges = np.concatenate([[0.0], np.geomspace(0.001, 1.20, 28)])
        E_lo, E_hi = E_edges[:-1], E_edges[1:]
        dE_bin = E_hi - E_lo
        nb = len(E_lo)
        Nov_bin = np.zeros(nb)
        q_bin = np.zeros(nb)
        for b in range(6):
            absE = np.abs(E_w[:, :, b] - mu).ravel()
            kx_b, ky_b = KWX.ravel(), KWY.ravel()
            U_b = U_w[:, :, :, b].reshape(-1, 6)
            bin_idx = np.digitize(absE, E_edges) - 1
            for ib in range(nb):
                sel = np.where(bin_idx == ib)[0]
                if len(sel) == 0:
                    continue
                sub = rng.choice(sel, size=120, replace=False) if len(sel) > 120 else sel
                scale = len(sel) / len(sub)
                ov = np.abs(U_b[sub] @ U_s.conj().T)**2
                q_mat = np.hypot(kx_b[sub, None] - kx_s[None, :], ky_b[sub, None] - ky_s[None, :])
                ov_m = np.mean(ov, axis=1)
                q_r = np.sum(ov * q_mat, axis=1) / np.maximum(np.sum(ov, axis=1), 1e-12)
                Nov_bin[ib] += np.sum(ov_m) * scale * wt_w / dE_bin[ib]
                q_bin[ib] += np.sum(ov_m * q_r) * scale * wt_w / dE_bin[ib]
        q_bin = np.where(Nov_bin > 1e-12, q_bin / np.maximum(Nov_bin, 1e-12), 0.25)

        # Exact 6-band dynamical RPA polarizability -Pi(q, i*nu)
        q_rpa = np.array([0.05, 0.10, 0.16, 0.22, 0.30, 0.40, 0.52, 0.68, 0.88, 1.15, 1.50, 2.00])
        nu_rpa = np.concatenate([[0.0], np.geomspace(1e-3, 4.00, 32)])
        neg_Pi_rpa = np.zeros((len(q_rpa), len(nu_rpa)))
        Nk_p = 76
        kmax_p = 1.45
        kp1 = np.linspace(-kmax_p, kmax_p, Nk_p)
        dkp = kp1[1] - kp1[0]
        KPX, KPY = np.meshgrid(kp1, kp1, indexing='ij')
        E_p1, U_p1 = np.linalg.eigh(H_rtg_6band(KPX, KPY, D1, tau=1))
        T_rpa = 0.0005
        f1 = 1.0 / (np.exp(np.clip((E_p1 - mu) / T_rpa, -100, 100)) + 1.0)
        wtp = (dkp / (2.0 * np.pi))**2
        for iq, qv in enumerate(q_rpa):
            E_p2, U_p2 = np.linalg.eigh(H_rtg_6band(KPX + qv, KPY, D1, tau=1))
            f2 = 1.0 / (np.exp(np.clip((E_p2 - mu) / T_rpa, -100, 100)) + 1.0)
            ov = np.abs(np.einsum('ijam,ijan->ijmn', np.conj(U_p1), U_p2))**2
            dE = E_p1[:, :, :, None] - E_p2[:, :, None, :]
            df = f1[:, :, :, None] - f2[:, :, None, :]
            num = -gamma_fl * ov * df * dE
            dE2 = dE**2
            mask0 = np.abs(dE) < 1e-7
            df_lim = np.zeros_like(dE)
            for b in range(6):
                df_lim[:, :, b, b] = gamma_fl * ov[:, :, b, b] * f1[:, :, b] * (1.0 - f1[:, :, b]) / T_rpa
            for inu, nu in enumerate(nu_rpa):
                term = np.where(mask0, df_lim, num / np.where(mask0, 1.0, dE2)) if nu == 0.0 else num / (dE2 + nu**2)
                neg_Pi_rpa[iq, inu] = np.sum(term) * wtp

        def interp_Pi(qv, nu_arr):
            iq = np.clip(np.searchsorted(q_rpa, qv) - 1, 0, len(q_rpa) - 2)
            t = np.clip((qv - q_rpa[iq]) / (q_rpa[iq + 1] - q_rpa[iq]), 0.0, 1.0)
            return np.interp(nu_arr, nu_rpa, (1.0 - t) * neg_Pi_rpa[iq, :] + t * neg_Pi_rpa[iq + 1, :])

        # Real-axis 6-band RTG loss function -Im(1/eps(q, w)) for intraband plasmon pole w_pl^intra(q)
        w_rl = np.linspace(0.002, 0.080, 160)
        eta_rl = 0.0015
        q_pl_list = [0.10, 0.16, 0.22] if do_full_eliashberg else [0.10, 0.16]
        for q_chk in q_pl_list:
            E_p2, U_p2 = np.linalg.eigh(H_rtg_6band(KPX + q_chk, KPY, D1, tau=1))
            f2 = 1.0 / (np.exp(np.clip((E_p2 - mu) / T_rpa, -100, 100)) + 1.0)
            ov_r = np.abs(np.einsum('ijam,ijan->ijmn', np.conj(U_p1), U_p2))**2
            dE_r = E_p1[:, :, :, None] - E_p2[:, :, None, :]
            df_r = f1[:, :, :, None] - f2[:, :, None, :]
            nz = np.abs(df_r) > 1e-8
            ov_nz, dE_nz, df_nz = ov_r[nz], dE_r[nz], df_r[nz]
            Pi_R = np.array([np.sum(gamma_fl * wtp * ov_nz * df_nz / (w + 1j * eta_rl + dE_nz)) for w in w_rl])
            V0_c = (e2_2pi / (4.0 * q_chk)) * np.tanh(q_chk * 20.0)
            loss_r = -np.imag(1.0 / (1.0 - V0_c * Pi_R))
            w_pl_pk = w_rl[np.argmax(loss_r)]
            print(f"    6-band real-axis plasmon pole at q={q_chk:.2f} nm^-1 (eps=4, d=20nm): "
                  f"w_pl={w_pl_pk*1e3:.1f} meV (w_pl/EF={w_pl_pk/EF:.1f})")
            assert 15.0 <= w_pl_pk * 1e3 <= 48.0 and w_pl_pk / EF > 4.5

        # Closed-form mu*_stat, mu*_qpGW, naive 2610.18286 mu* (E_cut=9.3 eV), and full Eliashberg Tc
        def eval_mu_and_Tc(eps_bg, d_nm, w_ph_eV, lam_ph=None, w_cut=0.50, do_stat=True):
            def Vb(q):
                return (e2_2pi / (eps_bg * q)) * np.tanh(q * d_nm)
            W_fs_nu = np.zeros(len(nu_rpa))
            inv_eps2 = 0.0
            for qv, wq in zip(q_p_c, w_qp):
                if wq <= 0:
                    continue
                V0 = Vb(qv)
                Pi_v = interp_Pi(qv, nu_rpa)
                W_fs_nu += wq * (V0 / (1.0 + V0 * Pi_v))
                inv_eps2 += wq / (1.0 + V0 * Pi_v[0])**2
            mu_stat = N1_EF * ov_fs_avg * W_fs_nu[0]
            mu_2610 = mu_stat / (1.0 + mu_stat * np.log(9.3 / w_ph_eV))

            W_bin_nu = np.zeros((nb, len(nu_rpa)))
            W_bin_nu[0, :] = W_fs_nu
            Nov_clean = Nov_bin.copy()
            Nov_clean[0] = 2.0 * ov_fs_avg * N1_EF
            for ib in range(1, nb):
                V0 = Vb(q_bin[ib])
                W_bin_nu[ib, :] = V0 / (1.0 + V0 * interp_Pi(q_bin[ib], nu_rpa))

            def FC(w_arr, Z_arr, mode):
                wZ = w_arr * Z_arr
                da = (np.arctan(E_hi[:, None] / wZ[None, :]) - np.arctan(E_lo[:, None] / wZ[None, :])) / wZ[None, :]
                W_mat = (
                    W_bin_nu[:, 0:1] * np.ones((1, len(w_arr)))
                    if mode == "stat"
                    else np.array([np.interp(w_arr, nu_rpa, W_bin_nu[ib, :]) for ib in range(nb)])
                )
                return np.sum(Nov_clean[:, None] * W_mat * da, axis=0)

            w_tph = np.geomspace(w_ph_eV, 40.0, 200)
            dw_tph = np.gradient(w_tph)
            I_ph_st = (1.0 / np.pi) * np.sum(FC(w_tph, np.ones_like(w_tph), "stat") * dw_tph)
            I_ph_qp = (1.0 / np.pi) * np.sum(FC(w_tph, np.ones_like(w_tph), "qpGW") * dw_tph)
            ms_st = mu_stat / (1.0 + I_ph_st)
            ms_qp = mu_stat / (1.0 + I_ph_qp)

            if lam_ph is None:
                return mu_stat, mu_2610, ms_st, ms_qp, inv_eps2

            def max_eig(T_K, mode):
                T = T_K * kB
                m_ex = np.arange(45)
                w_ex = (2 * m_ex + 1) * np.pi * T
                m_max = max(50, int(w_cut / (2.0 * np.pi * T)))
                edges = np.unique(np.round(np.geomspace(45, m_max, 55)).astype(int))
                wg, mg = [], []
                for a, b in zip(edges[:-1], edges[1:]):
                    if b <= a:
                        continue
                    wg.append((2 * (0.5 * (a + b - 1)) + 1) * np.pi * T)
                    mg.append(float(b - a))
                wm = np.concatenate([w_ex, wg])
                mult = np.concatenate([np.ones(len(m_ex)), mg])
                wc_act = (2 * edges[-1]) * np.pi * T
                wt_a = np.geomspace(wc_act, 40.0, 160)
                I_hi = (1.0 / np.pi) * np.sum(FC(wt_a, np.ones_like(wt_a), mode) * np.gradient(wt_a))
                dm = wm[:, None] - wm[None, :]
                sm = wm[:, None] + wm[None, :]
                L_p = lam_ph * (w_ph_eV**2 / (dm**2 + w_ph_eV**2) + w_ph_eV**2 / (sm**2 + w_ph_eV**2))
                L_m = lam_ph * (w_ph_eV**2 / (dm**2 + w_ph_eV**2) - w_ph_eV**2 / (sm**2 + w_ph_eV**2))
                Z_m = 1.0 + (np.pi * T / wm) * (L_m @ mult)
                wt_ph = mult * (np.pi * T) / (wm * Z_m)
                c_wt = 2.0 * T * mult * FC(wm, Z_m, mode)
                N = len(wm)
                M = np.zeros((N + 1, N + 1))
                M[:N, :N] = L_p * wt_ph[None, :]
                M[:N, N] = L_p @ wt_ph
                M[N, :N] = -c_wt / (1.0 + I_hi)
                M[N, N] = -np.sum(c_wt) / (1.0 + I_hi)
                return np.max(np.real(eigvals(M)))

            def solve_Tc(mode):
                if max_eig(1e-4, mode) < 1.0:
                    return 0.0
                lo, hi = np.log(1e-4), np.log(20.0)
                for _ in range(23):
                    mid = 0.5 * (lo + hi)
                    if max_eig(np.exp(mid), mode) > 1.0:
                        lo = mid
                    else:
                        hi = mid
                return np.exp(0.5 * (lo + hi)) * 1e3

            Tc_st_val = solve_Tc("stat") if do_stat else 0.0
            return mu_stat, mu_2610, ms_st, ms_qp, Tc_st_val, solve_Tc("qpGW"), inv_eps2

        # Audit mu* at acoustic scale w_ac
        ms0, m26, mst0, mqp0, ie2_0 = eval_mu_and_Tc(4.0, 20.0, w_ac)
        print(f"    6-band mu* audit (eps=4, d=20nm, w_ph=w_ac): mu_stat={ms0:.4f}, mu*_2610(9.3eV)={m26:.4f}, "
              f"mu*_stat(6b)={mst0:.4f}, mu*_qpGW(6b)={mqp0:.4f}, <1/eps_el^2>={ie2_0:.4f}")
        assert m26 < 0.65 * mst0  # 2610.18286 severely underestimates static mu*
        assert mqp0 < mst0        # dynamical plasmon screening reduces mu* below static

        out = {"EF": EF, "N1": N1_EF, "lam_ac": lam_ac, "w_ac": w_ac, "mu_2610": m26, "mu_st": mst0, "mu_qp": mqp0, "ie2": ie2_0}

        if do_full_eliashberg:
            # 1) Pure acoustic phonon Eliashberg check: fails (< 0.1 mK) even with s-qpGW!
            _, _, _, _, Tst_ac, Tqp_ac, _ = eval_mu_and_Tc(4.0, 20.0, w_ac, lam_ph=lam_ac, w_cut=0.40)
            print(f"    Full Eliashberg (pure acoustic lam={lam_ac:.3f}, w_ac={w_ac*1e3:.2f}meV): Tc_stat={Tst_ac:.3f} mK, Tc_qpGW={Tqp_ac:.3f} mK")
            assert Tst_ac < 0.1 and Tqp_ac < 0.1

            # 2) Convergence check w_cut = 400 vs 800 meV at lam=0.35, w_ph=20 meV
            _, _, _, _, _, Tqp_400, _ = eval_mu_and_Tc(4.0, 20.0, 0.020, lam_ph=0.35, w_cut=0.40, do_stat=False)
            _, _, _, _, _, Tqp_800, _ = eval_mu_and_Tc(4.0, 20.0, 0.020, lam_ph=0.35, w_cut=0.80, do_stat=False)
            conv_err = abs(Tqp_800 - Tqp_400) / Tqp_800
            print(f"    Cutoff convergence (lam=0.35, w_ph=20meV): w_cut=400meV -> {Tqp_400:.2f} mK, "
                  f"800meV -> {Tqp_800:.2f} mK (rel diff {conv_err*100:.2f}%)")
            assert conv_err < 0.015

            # 3) Full converged (w_cut=0.50 eV) screening sweeps at DFPT lam=0.36, w_ph=20 meV
            print("    Converged full Eliashberg RTG SC1 (lam_tot=0.36, w_ph=20 meV, w_cut=500 meV):")
            print("      eps (d=20nm) | mu*_st  mu*_qp | Tc_stat(mK)  Tc_qpGW(mK) | qp/st")
            Tc_qp_eps, Tc_st_eps = [], []
            for eps_v in [2.0, 4.0, 6.0, 10.0, 16.0, 30.0, 60.0]:
                _, _, mst, mqp, tst, tqp, _ = eval_mu_and_Tc(eps_v, 20.0, 0.020, lam_ph=0.36, w_cut=0.50)
                Tc_qp_eps.append(tqp)
                Tc_st_eps.append(tst)
                print(f"        {eps_v:6.1f}     | {mst:6.4f}  {mqp:6.4f} |   {tst:8.2f}     {tqp:8.2f} | {tqp/tst:5.2f}x")
            # Static is strictly increasing; s-qpGW has a true interior minimum!
            assert all(Tc_st_eps[i] < Tc_st_eps[i + 1] for i in range(len(Tc_st_eps) - 1))
            assert Tc_qp_eps[2] < Tc_qp_eps[0] and Tc_qp_eps[2] < Tc_qp_eps[-1]
            assert Tc_qp_eps[0] > Tc_st_eps[0] and Tc_qp_eps[3] < Tc_st_eps[3]

            print("      d(nm) (eps=4)| mu*_st  mu*_qp | Tc_stat(mK)  Tc_qpGW(mK) | qp/st")
            Tc_qp_d, Tc_st_d = [], []
            for d_v in [40.0, 20.0, 10.0, 5.0, 3.0, 2.0, 1.0, 0.5]:
                _, _, mst, mqp, tst, tqp, _ = eval_mu_and_Tc(4.0, d_v, 0.020, lam_ph=0.36, w_cut=0.50)
                Tc_qp_d.append(tqp)
                Tc_st_d.append(tst)
                print(f"        {d_v:6.1f}     | {mst:6.4f}  {mqp:6.4f} |   {tst:8.2f}     {tqp:8.2f} | {tqp/tst:5.2f}x")
            assert all(Tc_st_d[i] < Tc_st_d[i + 1] for i in range(len(Tc_st_d) - 1))
            assert Tc_qp_d[2] < Tc_qp_d[0] and Tc_qp_d[2] < Tc_qp_d[-1]
            assert Tc_qp_d[0] > Tc_st_d[0] and Tc_qp_d[-1] < Tc_st_d[-1]

            # 4) Referee stress-test: robustness of non-monotonic inversion across w_ph in [5.43, 30] meV
            #    and Matsubara cutoff w_cut = 500 -> 1000 meV
            print("    Inversion robustness stress-test (lam_tot=0.36, d=20 nm, eps=[2, 6, 10, 60]):")
            eps_st_list = [2.0, 6.0, 10.0, 60.0]
            for w_meV, wc_eV in [(5.43, 0.50), (10.0, 0.50), (20.0, 1.00), (30.0, 0.50)]:
                r_st = [eval_mu_and_Tc(ev, 20.0, w_meV * 1e-3, lam_ph=0.36, w_cut=wc_eV, do_stat=False) for ev in eps_st_list]
                mq_s = [r[3] for r in r_st]
                tc_s = [r[5] for r in r_st]
                tc_min = min(tc_s[1], tc_s[2])
                eps_min_s = eps_st_list[1] if tc_s[1] <= tc_s[2] else eps_st_list[2]
                print(f"      w_ph={w_meV:5.2f} meV, w_cut={wc_eV*1e3:4.0f} meV: "
                      f"Tc_qp(eps=2,6,10,60)=[{tc_s[0]:.2f}, {tc_s[1]:.2f}, {tc_s[2]:.2f}, {tc_s[3]:.2f}] mK "
                      f"(min {tc_min:.2f} at eps={eps_min_s:.0f}; mu*_qp peak={max(mq_s):.4f})")
                assert tc_min < tc_s[0] and tc_min < tc_s[-1]
                assert max(mq_s[1], mq_s[2]) > mq_s[0] and max(mq_s[1], mq_s[2]) > mq_s[-1]
                if abs(w_meV - 20.0) < 1e-6 and abs(wc_eV - 1.00) < 1e-6:
                    rel_500_1000 = abs(tc_s[1] - Tc_qp_eps[2]) / Tc_qp_eps[2]
                    print(f"      Cutoff check w_cut=500 -> 1000 meV at eps=6: {Tc_qp_eps[2]:.2f} -> {tc_s[1]:.2f} mK ({rel_500_1000*100:.2f}%)")
                    assert rel_500_1000 < 0.01

        # 4) Exact 2D static RPA Kohn-Luttinger on this 6-band RTG Fermi surface!
        Nk_kl = 56
        ks_kl = np.linspace(-0.48, 0.48, Nk_kl, endpoint=False)
        dk_kl = ks_kl[1] - ks_kl[0]
        KXk, KYk = np.meshgrid(ks_kl, ks_kl, indexing='ij')
        Ek, Uk = np.linalg.eigh(H_rtg_6band(KXk, KYk, D1, tau=1))
        Evk, Uvk = Ek[:, :, 2], Uk[:, :, :, 2]
        dk2_k = (dk_kl / (2.0 * np.pi))**2
        T_kl = 0.5 * kB
        fk = 1.0 / (np.exp(np.clip((Evk - mu) / T_kl, -100, 100)) + 1.0)
        # Extract FS points on the KL grid
        wk_2d = np.exp(-0.5 * ((Evk - mu) / 0.00045)**2) / (np.sqrt(2.0 * np.pi) * 0.00045)
        ix, iy = np.where(wk_2d > 0.12 * np.max(wk_2d))
        if len(ix) > 220:
            st = len(ix) // 200 + 1
            ix, iy = ix[::st], iy[::st]
        kx_c, ky_c = KXk[ix, iy], KYk[ix, iy]
        u_c = Uvk[ix, iy, :]
        w_c_fs = wk_2d[ix, iy]
        w_c_fs = w_c_fs * (N1_EF / np.sum(w_c_fs))
        sq_w = np.sqrt(w_c_fs)
        qx_m = kx_c[:, None] - kx_c[None, :]
        qy_m = ky_c[:, None] - ky_c[None, :]
        q_m = np.hypot(qx_m, qy_m)
        ov_kl = np.abs(u_c.conj() @ u_c.T)**2
        sx_m = np.round(qx_m / dk_kl).astype(int)
        sy_m = np.round(qy_m / dk_kl).astype(int)
        canon = {}
        ush = []
        for sxi, syi in zip(sx_m.ravel(), sy_m.ravel()):
            if sxi < 0 or (sxi == 0 and syi < 0):
                sxi, syi = -sxi, -syi
            if (sxi, syi) not in canon:
                canon[(sxi, syi)] = len(ush)
                ush.append((sxi, syi))
        Pi_u = np.zeros(len(ush))
        for iu, (sx, sy) in enumerate(ush):
            if sx == 0 and sy == 0:
                Pi_u[iu] = gamma_fl * np.sum(fk * (1.0 - fk) / T_kl) * dk2_k
                continue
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
                if sxi < 0 or (sxi == 0 and syi < 0):
                    sxi, syi = -sxi, -syi
                Pi_mat[i, j] = Pi_u[canon[(sxi, syi)]]

        def solve_kl(eps_bg, d_nm):
            V0 = np.where(q_m < 1e-6, e2_2pi * d_nm / eps_bg, (e2_2pi / (eps_bg * np.maximum(q_m, 1e-9))) * np.tanh(q_m * d_nm))
            W = V0 / (1.0 + V0 * Pi_mat)
            K = -(sq_w[:, None] * sq_w[None, :]) * ov_kl * W
            K = 0.5 * (K + K.T)
            lam = eigvalsh(K)[-1]
            tc = (EF / kB) * np.exp(-1.0 / lam) * 1e3 if lam > 0.02 else 0.0
            return lam, tc

        kl_4_20 = solve_kl(4.0, 20.0)
        kl_16_20 = solve_kl(16.0, 20.0)
        kl_4_05 = solve_kl(4.0, 0.5)
        print(f"    Static RPA KL: (eps=4,d=20nm) lam={kl_4_20[0]:.4f} (Tc~{kl_4_20[1]:.1f}mK); "
              f"(eps=16,d=20nm) lam={kl_16_20[0]:.4f}; (eps=4,d=0.5nm) lam={kl_4_05[0]:.4f}")
        assert kl_16_20[0] < kl_4_20[0] and kl_4_05[0] < kl_4_20[0]
        out["lam_KL"] = kl_4_20[0]
        return out

    sc1 = analyze_rtg_state("RTG SC1 (gamma=4)", 0.030, -1.85, 4, do_full_eliashberg=True)
    sc2 = analyze_rtg_state("RTG SC2 (gamma=2)", 0.020, -0.55, 2, do_full_eliashberg=False)
    # Key comparative assertions:
    assert abs(sc1["EF"] / kB - 49.7) < 3.0  # Matches Zhou et al. Nature 2021 T_F ~ 50 K
    assert sc2["mu_qp"] > 1.7 * sc1["mu_qp"]  # Halved screening in gamma=2 boosts mu*_qpGW sharply
    assert sc2["lam_KL"] > 1.8 * sc1["lam_KL"]  # Halved screening in gamma=2 boosts KL strongly!


# ==============================================================================
# MODULE 3: EXACT 8-BAND R4G QUARTER METAL (gamma=1) — AUDIT OF 2610.18286 &
#           THE 1/N INTERLAYER-BERRY-CURVATURE ACOUSTIC-PHONON THEOREM
# ==============================================================================
def H_r4g_8band(kx, ky, Delta1, tau=1):
    """Exact 8x8 ABCA tetralayer Hamiltonian (Chou et al. 2204.09811 Eq. A2)."""
    pi_k = tau * kx + 1j * ky
    pic = np.conj(pi_k)
    H = np.zeros(np.shape(kx) + (8, 8), dtype=np.complex128)
    H[..., 0, 0] = dlt_r - Delta1 + D2_r
    H[..., 1, 1] = D2_r - Delta1
    H[..., 2, 2] = -Delta1 / 3.0 - 2.0 * D2_r
    H[..., 3, 3] = -Delta1 / 3.0 - 2.0 * D2_r
    H[..., 4, 4] = +Delta1 / 3.0 - 2.0 * D2_r
    H[..., 5, 5] = +Delta1 / 3.0 - 2.0 * D2_r
    H[..., 6, 6] = Delta1 + D2_r
    H[..., 7, 7] = dlt_r + Delta1 + D2_r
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


def run_module_3():
    print("\n" + "=" * 78)
    print("MODULE 3: EXACT 8-BAND R4G QUARTER METAL (gamma=1) & 1/N INTERLAYER THEOREM")
    print("=" * 78)
    Delta1, n_e_target = 0.065, 0.52
    Nk = 96
    k_max = 0.55
    ks = np.linspace(-k_max, k_max, Nk, endpoint=False)
    dk = ks[1] - ks[0]
    KX, KY = np.meshgrid(ks, ks, indexing='ij')
    evals, evecs = np.linalg.eigh(H_r4g_8band(KX, KY, Delta1, tau=1))
    dk2 = (dk / (2.0 * np.pi))**2

    Ec = evals[:, :, 4]
    uc = evecs[:, :, :, 4]
    mu = np.sort(Ec.ravel())[int(round(n_e_target * 0.01 / dk2))]
    EF = mu - np.min(Ec)

    w_2d = np.exp(-0.5 * ((Ec - mu) / 0.0005)**2) / (np.sqrt(2.0 * np.pi) * 0.0005)
    N1_EF = np.sum(w_2d) * dk2
    ix, iy = np.where(w_2d > 0.15 * np.max(w_2d))
    if len(ix) > 260:
        st = len(ix) // 250 + 1
        ix, iy = ix[::st], iy[::st]
    kx_fs, ky_fs = KX[ix, iy], KY[ix, iy]
    u_fs = uc[ix, iy, :]
    w_fs = w_2d[ix, iy] * (N1_EF / np.sum(w_2d[ix, iy]))
    sq_w = np.sqrt(w_fs)
    sub_w = np.sum((w_fs / N1_EF)[:, None] * np.abs(u_fs)**2, axis=0)
    k_rms = np.sqrt(np.sum((w_fs / N1_EF) * (kx_fs**2 + ky_fs**2)))
    w_ac = 2.0 * hbar_vs * k_rms

    # Exact Fukui-Hatsugai-Suzuki Berry curvature on the 96x96 grid
    U00, U10, U11, U01 = uc[:-1, :-1], uc[1:, :-1], uc[1:, 1:], uc[:-1, 1:]
    L1 = np.sum(np.conj(U00) * U10, axis=-1)
    L2 = np.sum(np.conj(U10) * U11, axis=-1)
    L3 = np.sum(np.conj(U11) * U01, axis=-1)
    L4 = np.sum(np.conj(U01) * U00, axis=-1)
    Om_B = np.angle(L1 * L2 * L3 * L4) / (dk**2)
    Phi_B = np.sum(Om_B[Ec[:-1, :-1] < mu]) * dk**2
    Om_fs = np.array([Om_B[min(i, Nk - 2), min(j, Nk - 2)] for i, j in zip(ix, iy)])
    Bk2_avg = np.sum(w_fs * np.abs(Om_fs) * (kx_fs**2 + ky_fs**2)) / N1_EF

    # Evaluate u(-k) explicitly on FS
    _, uv_mk = np.linalg.eigh(H_r4g_8band(-kx_fs, -ky_fs, Delta1, tau=1))
    u_mk = uv_mk[:, :, 4]

    # (1) Pauli-forbidden s-wave (audit of 2610.18286)
    M_s = g0_ac * (np.abs(u_fs)**2 @ (np.abs(u_fs)**2).T)
    lam_s_forb = eigvalsh((sq_w[:, None] * sq_w[None, :]) * M_s)[-1]
    Tc_s_forb = (w_ac / kB) * np.exp(-1.0 / lam_s_forb)
    Delta_s_forb = 1.764 * kB * Tc_s_forb * 1e3

    # (2) Exact chiral p-wave (L=1) acoustic phonon:
    #     (a) Independent-layer LA modes (Chou 2106.13231 Eq. 3): sum_{l=1..4} F_l(k,k') F_l(-k,-k')
    F_tot = u_fs.conj() @ u_fs.T
    F_m = u_mk.conj() @ u_mk.T
    F_km = u_fs.conj() @ u_mk.T
    F_mk = u_mk.conj() @ u_fs.T
    V_p_indep = np.zeros((len(ix), len(ix)), dtype=np.complex128)
    for l in range(4):
        sl = slice(2 * l, 2 * l + 2)
        V_p_indep += 0.5 * g0_ac * (
            (u_fs[:, sl].conj() @ u_fs[:, sl].T) * (u_mk[:, sl].conj() @ u_mk[:, sl].T)
            - (u_fs[:, sl].conj() @ u_mk[:, sl].T) * (u_mk[:, sl].conj() @ u_fs[:, sl].T)
        )
    K_p_indep = (sq_w[:, None] * sq_w[None, :]) * V_p_indep
    lam_p_indep = eigvalsh(0.5 * (K_p_indep + K_p_indep.conj().T))[-1]

    #     (b) Total-density (in-phase center-of-mass LA mode across N=4 layers):
    #         Orthonormal mode Q_1 = (1/sqrt(N)) sum_l u_l has linear vertex M_COM = M_0/sqrt(N)
    #         (equivalently average displacement u_COM = (1/N) sum_l u_l has mass density N*rho_m)
    #         -> static 4-fermion interaction g_COM = D^2/(N*rho_m*v_s^2) = g_0/N (N=4)!
    V_p_tot_un = 0.5 * g0_ac * (F_tot * F_m - F_km * F_mk)
    K_p_tot_un = (sq_w[:, None] * sq_w[None, :]) * V_p_tot_un
    lam_p_tot_un = eigvalsh(0.5 * (K_p_tot_un + K_p_tot_un.conj().T))[-1]
    lam_p_com_bound = lam_p_tot_un / 4.0  # 1/N mass-dilution ceiling for N=4 layers

    #     (c) Uniform nearest-neighbor ABCA shear-stiffness sweep (K_{l,l+1} = -w_s0^2):
    #         Verifies lam_p^LA(w_s0) <= lam_p_com_bound for all w_s0 >= 0, and < 1e-4 at physical w_s0 ~ 2.8 meV!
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
        ws0 = ws0_meV * 1e-3
        V_sh = np.zeros((len(ix), len(ix)), dtype=np.complex128)
        for a in range(4):
            w0sq = w2_sh_norm[a] * ws0**2
            cd = np.ones_like(q_d_sh) if (a == 0 or w0sq == 0.0) else (hbar_vs * q_d_sh)**2 / (w0sq + (hbar_vs * q_d_sh)**2)
            ce = np.ones_like(q_e_sh) if (a == 0 or w0sq == 0.0) else (hbar_vs * q_e_sh)**2 / (w0sq + (hbar_vs * q_e_sh)**2)
            V_sh += 0.5 * g0_ac * (cd * Fa_d[a] * Fa_m[a] - ce * Fa_km[a] * Fa_mk[a])
        K_sh = (sq_w[:, None] * sq_w[None, :]) * V_sh
        shear_sweep.append((ws0_meV, eigvalsh(0.5 * (K_sh + K_sh.conj().T))[-1]))

    #     (d) 8-band real-axis RPA intraband plasmon scale at eps=10, d=20 nm
    Nk_r4p = 64
    k_r4p = np.linspace(-0.65, 0.65, Nk_r4p, endpoint=False)
    dk_r4p = k_r4p[1] - k_r4p[0]
    K4X, K4Y = np.meshgrid(k_r4p, k_r4p, indexing='ij')
    E41, U41 = np.linalg.eigh(H_r4g_8band(K4X, K4Y, Delta1, tau=1))
    dk42 = (dk_r4p / (2.0 * np.pi))**2
    f41 = 1.0 / (np.exp(np.clip((E41 - mu) / 0.0003, -100, 100)) + 1.0)
    w_rl4 = np.linspace(0.002, 0.040, 77)
    r4g_wpl = []
    for q_chk in [0.10, 0.16, 0.22]:
        E42, U42 = np.linalg.eigh(H_r4g_8band(K4X + q_chk, K4Y, Delta1, tau=1))
        f42 = 1.0 / (np.exp(np.clip((E42 - mu) / 0.0003, -100, 100)) + 1.0)
        ov_r = np.abs(np.einsum('ijam,ijan->ijmn', np.conj(U41), U42))**2
        dE_r = E41[:, :, :, None] - E42[:, :, None, :]
        df_r = f41[:, :, :, None] - f42[:, :, None, :]
        nz = np.abs(df_r) > 1e-8
        wt_nz = dk42 * ov_r[nz] * df_r[nz]
        dE_nz = dE_r[nz]
        Pi_R = np.sum(wt_nz[None, :] / (w_rl4[:, None] + 1j * 0.001 + dE_nz[None, :]), axis=1)
        V0_c = (e2_2pi / (10.0 * q_chk)) * np.tanh(q_chk * 20.0)
        loss_r = -np.imag(1.0 / (1.0 - V0_c * Pi_R))
        r4g_wpl.append((q_chk, w_rl4[np.argmax(loss_r)] * 1e3))

    # (3) Exact L=1 static RPA Kohn-Luttinger (couples to total density with NO 1/N dilution!)
    Nk_p = 56
    ks_p = np.linspace(-k_max, k_max, Nk_p, endpoint=False)
    dk_p = ks_p[1] - ks_p[0]
    KXp, KYp = np.meshgrid(ks_p, ks_p, indexing='ij')
    ev_p, uv_p = np.linalg.eigh(H_r4g_8band(KXp, KYp, Delta1, tau=1))
    Ec_p, U_p = ev_p[:, :, 4], uv_p[:, :, :, 4]
    dk2_p = (dk_p / (2.0 * np.pi))**2
    T_p = 0.5 * kB
    f_p = 1.0 / (np.exp(np.clip((Ec_p - mu) / T_p, -100, 100)) + 1.0)
    qx_d, qy_d = kx_fs[:, None] - kx_fs[None, :], ky_fs[:, None] - ky_fs[None, :]
    qx_e, qy_e = kx_fs[:, None] + kx_fs[None, :], ky_fs[:, None] + ky_fs[None, :]
    q_d, q_e = np.hypot(qx_d, qy_d), np.hypot(qx_e, qy_e)
    all_sx = np.concatenate([np.round(qx_d / dk_p).astype(int).ravel(), np.round(qx_e / dk_p).astype(int).ravel()])
    all_sy = np.concatenate([np.round(qy_d / dk_p).astype(int).ravel(), np.round(qy_e / dk_p).astype(int).ravel()])
    canon, ush = {}, []
    for sxi, syi in zip(all_sx, all_sy):
        if sxi < 0 or (sxi == 0 and syi < 0):
            sxi, syi = -sxi, -syi
        if (sxi, syi) not in canon:
            canon[(sxi, syi)] = len(ush)
            ush.append((sxi, syi))
    Pi_u = np.zeros(len(ush))
    for iu, (sx, sy) in enumerate(ush):
        if sx == 0 and sy == 0:
            Pi_u[iu] = np.sum(f_p * (1.0 - f_p) / T_p) * dk2_p
            continue
        x1, x2 = slice(max(0, -sx), min(Nk_p, Nk_p - sx)), slice(max(0, sx), min(Nk_p, Nk_p + sx))
        y1, y2 = slice(max(0, -sy), min(Nk_p, Nk_p - sy)), slice(max(0, sy), min(Nk_p, Nk_p + sy))
        dEp = Ec_p[x1, y1] - Ec_p[x2, y2]
        ovp = np.abs(np.sum(np.conj(U_p[x1, y1, :]) * U_p[x2, y2, :], axis=-1))**2
        m0 = np.abs(dEp) < 1e-7
        tm = np.where(m0, f_p[x1, y1] * (1.0 - f_p[x1, y1]) / T_p, -(f_p[x1, y1] - f_p[x2, y2]) / np.where(m0, 1.0, dEp))
        Pi_u[iu] = np.sum(ovp * tm) * dk2_p

    def map_Pi(qxm, qym):
        sxm, sym = np.round(qxm / dk_p).astype(int), np.round(qym / dk_p).astype(int)
        out = np.zeros_like(qxm)
        for i in range(len(ix)):
            for j in range(len(ix)):
                a, b = sxm[i, j], sym[i, j]
                if a < 0 or (a == 0 and b < 0):
                    a, b = -a, -b
                out[i, j] = Pi_u[canon[(a, b)]]
        return out

    Pi_d, Pi_e = map_Pi(qx_d, qy_d), map_Pi(qx_e, qy_e)

    def r4g_kl(eps_bg, d_nm):
        V0d = np.where(q_d < 1e-6, e2_2pi * d_nm / eps_bg, (e2_2pi / (eps_bg * np.maximum(q_d, 1e-9))) * np.tanh(q_d * d_nm))
        V0e = np.where(q_e < 1e-6, e2_2pi * d_nm / eps_bg, (e2_2pi / (eps_bg * np.maximum(q_e, 1e-9))) * np.tanh(q_e * d_nm))
        Wd = V0d / (1.0 + V0d * Pi_d)
        We = V0e / (1.0 + V0e * Pi_e)
        Vkl = -0.5 * (Wd * F_tot * F_m - We * F_km * F_mk)
        Kkl = (sq_w[:, None] * sq_w[None, :]) * Vkl
        lam = eigvalsh(0.5 * (Kkl + Kkl.conj().T))[-1]
        tc = (EF / kB) * np.exp(-1.0 / lam) * 1e3 if lam > 0.02 else 0.0
        return lam, tc

    print(f"  Electron-doped R4G QM (D1=65 meV, n_e=0.52e12 cm^-2, gamma=1):")
    print(f"    EF={EF*1e3:.2f} meV (TF={EF/kB:.1f} K), N1(EF)={N1_EF:.2f} eV^-1 nm^-2, k_rms={k_rms:.3f} nm^-1, w_ac={w_ac*1e3:.2f} meV")
    print(f"    FS sublattice weights: 4B={sub_w[7]:.4f}, 3B={sub_w[5]:.4f}, 2B={sub_w[3]:.4f}, 4A={sub_w[6]:.4f}, 3A={sub_w[4]:.4f}")
    print(f"    Berry flux = {Phi_B/np.pi:.3f} pi, <B*k^2>_FS = {Bk2_avg:.3f} (interlayer 4B-3B winding!)")
    print(f"    [Audit 2610.18286]: Pauli-forbidden s-wave lam_s={lam_s_forb:.3f} -> Tc~{Tc_s_forb:.1f} K (Delta~{Delta_s_forb:.2f} meV vs exp 0.2-0.3 K)")
    print(f"    [1/N Theorem]: lam_p^indep={lam_p_indep:.5f}; unnormalized tot={lam_p_tot_un:.4f}; 1/4 COM ceiling={lam_p_com_bound:.4f} (Tc<<1 mK!)")
    sh_str = ", ".join(f"ws0={w:g}->{l:.5f}" for w, l in shear_sweep)
    print(f"    [Uniform ABCA shear sweep (meV)]: {sh_str}")
    pl_str = ", ".join(f"q={q:.2f}:{wp:.1f}meV({wp/(EF*1e3):.1f}EF)" for q, wp in r4g_wpl)
    print(f"    [8-band real-axis RPA plasmon (eps=10, d=20nm)]: {pl_str}")
    kl_4 = r4g_kl(4.0, 20.0)
    kl_10 = r4g_kl(10.0, 20.0)
    kl_16 = r4g_kl(16.0, 20.0)
    kl_10_1 = r4g_kl(10.0, 1.0)
    print(f"    [L=1 RPA KL]: (eps=4,d=20) lam={kl_4[0]:.4f} (Tc~{kl_4[1]:.0f}mK); "
          f"(eps=10,d=20) lam={kl_10[0]:.4f} (Tc~{kl_10[1]:.1f}mK); "
          f"(eps=16,d=20) lam={kl_16[0]:.4f} (Tc~{kl_16[1]:.1f}mK); "
          f"(eps=10,d=1) lam={kl_10_1[0]:.4f}")
    # Key assertions:
    assert sub_w[7] > 0.80 and sub_w[5] > 0.08 and sub_w[6] < 0.005  # Interlayer 4B-3B polarization!
    assert lam_p_indep < 1e-3                                      # >1000x suppression for independent-layer LA
    assert lam_p_com_bound < 0.07                                  # 1/4 mass-diluted ceiling yields Tc << 1 mK
    assert all(l <= lam_p_com_bound + 1e-5 for _, l in shear_sweep)  # Uniform ABCA shear stays <= 1/4 ceiling everywhere
    assert shear_sweep[1][1] < 1e-4                                # Physical graphene shear ws0=2.8 meV strongly suppressed
    assert 0.15 < kl_10[0] < 0.26 and kl_10_1[0] < kl_10[0] < kl_4[0]


# ==============================================================================
# MODULE 4: EXACT 12-BAND BM MATBG — DUAL PLASMONS, 2-BLOCK s-qpGW vs s-GW,
#           EXACT-REMOTE PHONON mu*_qpGW(l), & 5-EXPERIMENT ELECTROSTATIC AUDIT
# ==============================================================================
def build_bm_model(theta_deg=1.05, n_shell=3):
    """Exact Bistritzer-MacDonald / Koshino continuum model (2309.14767 App. B / 2403.00903 Table I)."""
    a_gr = 0.246
    hv_bm = 0.5250
    wAA, wAB = 0.0797, 0.0975
    theta = np.deg2rad(theta_deg)
    L_M = a_gr / (2.0 * np.sin(theta / 2.0))
    A_M = (np.sqrt(3.0) / 2.0) * L_M**2
    G_M = 4.0 * np.pi / (np.sqrt(3.0) * L_M)
    k_th = G_M / np.sqrt(3.0)
    q1 = k_th * np.array([0.0, -1.0])
    q2 = k_th * np.array([np.sqrt(3.0) / 2.0, 0.5])
    q3 = k_th * np.array([-np.sqrt(3.0) / 2.0, 0.5])
    G1, G2 = q2 - q1, q3 - q1
    G_list, G_idx = [], {}
    for m1 in range(-n_shell - 1, n_shell + 2):
        for m2 in range(-n_shell - 1, n_shell + 2):
            G = m1 * G1 + m2 * G2
            if np.linalg.norm(G) <= (n_shell + 0.1) * G_M:
                G_idx[(m1, m2)] = len(G_list)
                G_list.append((m1, m2, G))
    N_G = len(G_list)
    om = np.exp(2j * np.pi / 3.0)
    T1 = np.array([[wAA, wAB], [wAB, wAA]], dtype=np.complex128)
    T2 = np.array([[wAA, wAB * np.conj(om)], [wAB * om, wAA]], dtype=np.complex128)
    T3 = np.array([[wAA, wAB * om], [wAB * np.conj(om), wAA]], dtype=np.complex128)
    c, s = np.cos(theta / 2.0), np.sin(theta / 2.0)
    Rp, Rm = np.array([[c, -s], [s, c]]), np.array([[c, s], [-s, c]])
    K1, K2 = 0.5 * q1, -0.5 * q1
    dim = 4 * N_G
    U_blk = np.zeros((2 * N_G, 2 * N_G), dtype=np.complex128)
    for m1, m2, _ in G_list:
        i1 = G_idx[(m1, m2)]
        U_blk[2*i1:2*i1+2, 2*i1:2*i1+2] += T1
        if (m1 + 1, m2) in G_idx:
            i2 = G_idx[(m1 + 1, m2)]
            U_blk[2*i1:2*i1+2, 2*i2:2*i2+2] += T2
        if (m1, m2 + 1) in G_idx:
            i2 = G_idx[(m1, m2 + 1)]
            U_blk[2*i1:2*i1+2, 2*i2:2*i2+2] += T3
    G_arr = np.array([g[2] for g in G_list])

    def diag_k(kv):
        H = np.zeros((dim, dim), dtype=np.complex128)
        p1 = (kv[None, :] + G_arr - K1[None, :]) @ Rm.T
        p2 = (kv[None, :] + G_arr - K2[None, :]) @ Rp.T
        for i in range(N_G):
            z1 = -hv_bm * (p1[i, 0] - 1j * p1[i, 1])
            H[2*i, 2*i+1] = z1; H[2*i+1, 2*i] = np.conj(z1)
            j = N_G + i
            z2 = -hv_bm * (p2[i, 0] - 1j * p2[i, 1])
            H[2*j, 2*j+1] = z2; H[2*j+1, 2*j] = np.conj(z2)
        H[:2*N_G, 2*N_G:] = U_blk
        H[2*N_G:, :2*N_G] = U_blk.conj().T
        return eigh(H)

    return {"L_M": L_M, "A_M": A_M, "G_M": G_M, "G1": G1, "G2": G2, "N_G": N_G, "dim": dim,
            "G_list": G_list, "G_idx": G_idx, "diag_k": diag_k}


def run_module_4():
    print("\n" + "=" * 78)
    print("MODULE 4: EXACT 12-BAND BM MATBG — DUAL PLASMONS, 2-BLOCK s-qpGW & 5 EXPS")
    print("=" * 78)

    def analyze_matbg(theta_deg, nu_fill, Nk=12, check_real_loss=False):
        bm = build_bm_model(theta_deg, n_shell=3)
        dim = bm["dim"]
        mid = dim // 2
        n_bands = 12
        b_slice = slice(mid - 6, mid + 6)
        evals = np.zeros((Nk, Nk, n_bands))
        evecs = np.zeros((Nk, Nk, dim, n_bands), dtype=np.complex128)
        s_grid = (np.arange(Nk) + 0.5) / Nk
        for i in range(Nk):
            for j in range(Nk):
                ev, uv = bm["diag_k"](s_grid[i] * bm["G1"] + s_grid[j] * bm["G2"])
                evals[i, j, :] = ev[b_slice]
                evecs[i, j, :, :] = uv[:, b_slice]
        b_act = 5 if nu_fill < 0 else 6
        E_act = evals[:, :, b_act]
        W_tot = np.max(evals[:, :, 6]) - np.min(evals[:, :, 5])
        gap_rem = min(np.min(evals[:, :, 7]) - np.max(evals[:, :, 6]), np.min(evals[:, :, 5]) - np.max(evals[:, :, 4]))
        frac = (1.0 + nu_fill / 4.0) if nu_fill < 0 else (nu_fill / 4.0)
        mu = np.sort(E_act.ravel())[min(E_act.size - 1, int(round(frac * E_act.size)))]
        eta_dos = max(0.0005, W_tot / 16.0)
        w_fs = np.exp(-0.5 * ((E_act - mu) / eta_dos)**2) / (np.sqrt(2.0 * np.pi) * eta_dos)
        N1_EF = np.mean(w_fs) / bm["A_M"]
        w_fs_norm = w_fs / np.sum(w_fs)

        shift_G1 = np.full(bm["N_G"], -1, dtype=int)
        for m1, m2, _ in bm["G_list"]:
            io = bm["G_idx"][(m1, m2)]
            if (m1 + 1, m2) in bm["G_idx"]:
                shift_G1[io] = bm["G_idx"][(m1 + 1, m2)]

        def sh(step):
            E2 = np.roll(evals, -step, axis=0)
            U2 = np.roll(evecs, -step, axis=0).copy()
            if step > 0:
                Uw = U2[Nk - step:, :, :, :].copy()
                Un = np.zeros_like(Uw)
                v = shift_G1 >= 0
                io, inw = np.where(v)[0], shift_G1[v]
                for lo in [0, 2 * bm["N_G"]]:
                    for s in [0, 1]:
                        Un[:, :, lo + 2 * io + s, :] = Uw[:, :, lo + 2 * inw + s, :]
                U2[Nk - step:, :, :, :] = Un
            return E2, U2

        nu_grid = np.concatenate([[0.0], np.geomspace(2e-4, 0.50, 36)])
        T_rpa = 0.5 * kB
        f1 = 1.0 / (np.exp(np.clip((evals - mu) / T_rpa, -100, 100)) + 1.0)
        wt_k = 1.0 / (Nk * Nk * bm["A_M"])
        q_steps = list(range(1, Nk // 2 + 1))
        q_vals = np.array(q_steps) * (bm["G_M"] / Nk)
        neg_Pi_tot = np.zeros((len(q_steps), len(nu_grid)))
        ff_act = np.zeros(len(q_steps))
        ff_rem_flat = np.zeros(len(q_steps))
        E_rem_bins = np.linspace(0.0, 0.25, 26)
        E_rem_c = 0.5 * (E_rem_bins[:-1] + E_rem_bins[1:])
        dE_rem = E_rem_bins[1] - E_rem_bins[0]
        Nov_rem_q = np.zeros((len(q_steps), len(E_rem_c)))
        rem_bands = [0, 1, 2, 3, 4, 7, 8, 9, 10, 11]

        if check_real_loss:
            print(f"\n  [4A] 12-band real-axis loss function -Im(1/eps(q,w)) at theta={theta_deg:.2f} deg, nu={nu_fill:+.1f}:")
            w_loss = np.linspace(0.0005, 0.25, 360)
            eta_l = 0.0012
            m_fl = np.zeros((n_bands, n_bands), dtype=bool)
            m_fl[5:7, 5:7] = True
        else:
            w_loss_lo = np.linspace(0.001, 0.040 if theta_deg < 1.3 else 0.090, 90)
            eta_l_lo = 0.0015
            w_intra_list = []

        for iq, step in enumerate(q_steps):
            E2, U2 = sh(step)
            f2 = 1.0 / (np.exp(np.clip((E2 - mu) / T_rpa, -100, 100)) + 1.0)
            ov = np.abs(np.einsum("ijam,ijan->ijmn", np.conj(evecs), U2))**2
            dE = evals[:, :, :, None] - E2[:, :, None, :]
            df = f1[:, :, :, None] - f2[:, :, None, :]
            num = -4.0 * ov * df * dE
            dE2 = dE**2
            mask0 = np.abs(dE) < 1e-7
            df_lim = np.zeros_like(dE)
            for b in range(n_bands):
                df_lim[:, :, b, b] = 4.0 * ov[:, :, b, b] * f1[:, :, b] * (1.0 - f1[:, :, b]) / T_rpa
            for inu, nu in enumerate(nu_grid):
                term = np.where(mask0, df_lim, num / np.where(mask0, 1.0, dE2)) if nu == 0.0 else num / (dE2 + nu**2)
                neg_Pi_tot[iq, inu] = np.sum(term) * wt_k
            ff_act[iq] = np.sum(w_fs_norm * ov[:, :, b_act, b_act])
            ff_rem_flat[iq] = 0.5 * np.mean(ov[:, :, 4, b_act] + ov[:, :, 7, b_act])
            for b in rem_bands:
                abs_eps = np.abs(E2[:, :, b] - mu)
                wt_ov = w_fs_norm * ov[:, :, b_act, b] / bm["A_M"]
                h_ov, _ = np.histogram(abs_eps.ravel(), bins=E_rem_bins, weights=wt_ov.ravel())
                Nov_rem_q[iq, :] += h_ov / dE_rem

            if check_real_loss and step in [1, 3, 5]:
                qv = q_vals[iq]
                V0_l = e2_2pi / (3.03 * qv)
                nz = np.abs(df) > 1e-8
                ov_nz, dE_nz, df_nz = ov[nz], dE[nz], df[nz]
                fl_nz = np.broadcast_to(m_fl, ov.shape)[nz]
                Pi_t = np.array([np.sum(4.0 * wt_k * ov_nz * df_nz / (w + 1j * eta_l + dE_nz)) for w in w_loss])
                Pi_f = np.array([np.sum(4.0 * wt_k * ov_nz[fl_nz] * df_nz[fl_nz] / (w + 1j * eta_l + dE_nz[fl_nz])) for w in w_loss])
                loss_t = -np.imag(1.0 / (1.0 - V0_l * Pi_t))
                m_lo, m_hi = w_loss < 0.025, w_loss >= 0.025
                w_intra = w_loss[m_lo][np.argmax(loss_t[m_lo])] * 1e3
                w_inter = w_loss[m_hi][np.argmax(loss_t[m_hi])] * 1e3
                eps_int0 = 1.0 - V0_l * np.real(Pi_t[0] - Pi_f[0])
                sw_lo = np.trapezoid(loss_t[m_lo] / w_loss[m_lo], w_loss[m_lo])
                sw_tot = np.trapezoid(loss_t / w_loss, w_loss)
                print(f"    q={qv:.3f} nm^-1 (q/GM={qv/bm['G_M']:.2f}): w_pl^intra={w_intra:4.1f} meV, "
                      f"w_pl^inter={w_inter:5.1f} meV, eps_inter(0)={eps_int0:.2f}, low-E weight={sw_lo/sw_tot*100:.1f}%")
                assert 3.5 <= w_intra <= 8.0 and w_inter >= 70.0 and sw_lo / sw_tot < 0.30
            elif (not check_real_loss) and step in [1, 3, 5]:
                qv = q_vals[iq]
                V0_l = e2_2pi / (3.03 * qv)
                nz = np.abs(df) > 1e-8
                wt_nz = 4.0 * wt_k * ov[nz] * df[nz]
                dE_nz = dE[nz]
                Pi_t = np.sum(wt_nz[None, :] / (w_loss_lo[:, None] + 1j * eta_l_lo + dE_nz[None, :]), axis=1)
                loss_t = -np.imag(1.0 / (1.0 - V0_l * Pi_t))
                w_intra_list.append((qv, w_loss_lo[np.argmax(loss_t)] * 1e3))

        wq_geom = q_vals / np.sum(q_vals)
        wq_act = (q_vals * ff_act) / np.sum(q_vals * ff_act)
        Nov_rem_avg = np.sum(wq_geom[:, None] * Nov_rem_q, axis=0)
        rem_dos_ratio = Nov_rem_avg / (2.0 * N1_EF)
        ratio_rf = np.sum(wq_geom * ff_rem_flat) / np.sum(wq_geom * ff_act)

        print(f"\n  [4B] MATBG theta={theta_deg:.2f} deg (nu={nu_fill:+.1f}, W={W_tot*1e3:.2f} meV, "
              f"gap={gap_rem*1e3:.1f} meV, N1={N1_EF:.2f}, ov_rf={ratio_rf:.4f}):")
        if not check_real_loss:
            pl_m = ", ".join(f"q={qv:.3f}:{wp:.1f}meV" for qv, wp in w_intra_list)
            print(f"       Real-axis intraband plasmon poles: {pl_m}")
        print("       l(nm) |  s-GW(Z) | qp1(fl)  qp2(fl) | qp1(2blk) qp2(2blk) | mu*_st  mu*_qp(+rem)")
        w_ph_u = 0.0043  # 1G umklapp phonon (Lewandowski 2007.15002 Eq. 12)
        res_l = {}
        for l_nm in [np.inf, 7.0, 3.0, 1.5, 0.35]:
            V0 = (e2_2pi / (3.03 * q_vals)) * (1.0 if np.isinf(l_nm) else (1.0 - np.exp(-2.0 * q_vals * l_nm)))
            W_q_nu = V0[:, None] / (1.0 + V0[:, None] * neg_Pi_tot)
            mu_nu = N1_EF * np.sum(wq_act[:, None] * W_q_nu, axis=0)
            mu_bare = N1_EF * np.sum(wq_act * V0)
            T = 1.0 * kB
            E_fl = 0.5 * W_tot
            # Unprojected s-GW(Z)
            Nm = 240
            w = (2 * np.arange(Nm) + 1) * np.pi * T
            diff, summ = np.abs(w[:, None] - w[None, :]), w[:, None] + w[None, :]
            Kp = np.interp(diff, nu_grid, mu_nu) + np.interp(summ, nu_grid, mu_nu)
            Km = np.interp(diff, nu_grid, mu_nu) - np.interp(summ, nu_grid, mu_nu)
            IE0 = (2.0 / w) * np.arctan(E_fl / w)
            Zm = 1.0 - (T / w) * (Km @ (w * IE0))
            IEZ = (2.0 / (Zm * w)) * np.arctan(E_fl / (Zm * w))
            ev_sGW = np.max(np.real(eigvals(-T * Kp * IEZ[None, :])))

            # 24-pole NNLS fit -> exact real-axis 2-block s-qpGW
            Om_p = np.geomspace(5e-4, 0.45, 24)
            wt_f = 1.0 / (0.005 + nu_grid)
            w_p, _ = nnls((Om_p[None, :]**2 / (Om_p[None, :]**2 + nu_grid[:, None]**2)) * wt_f[:, None], (mu_bare - mu_nu) * wt_f)
            Ne = 100
            u_max = np.arcsinh(E_fl / T)
            du = u_max / Ne
            u = (np.arange(Ne) + 0.5) * du
            eps_fl, deps_fl = T * np.sinh(u), T * np.cosh(u) * du
            m_rem = (E_rem_c > E_fl + 0.5 * gap_rem) & (rem_dos_ratio > 1e-6)
            eps_rm, deps_rm, wt_rm = E_rem_c[m_rem], np.full(np.sum(m_rem), dE_rem), rem_dos_ratio[m_rem]
            eps = np.concatenate([eps_fl, eps_rm])
            deps = np.concatenate([deps_fl, deps_rm])
            dos_wt = np.concatenate([np.ones_like(eps_fl), wt_rm])

            def solve_qp(ev_e, ev_de, ev_w, n_fl):
                th = np.tanh(ev_e / (2.0 * T))
                eta = max(0.001, 0.1 * W_tot)
                z2 = (ev_e + 1j * eta)**2
                Sd = np.zeros((len(ev_e), len(ev_e)))
                RZ = np.zeros(len(ev_e))
                for om, wp in zip(Om_p, w_p):
                    if wp < 1e-12:
                        continue
                    cth = 1.0 if om / (2.0 * T) > 30.0 else 1.0 / np.tanh(om / (2.0 * T))
                    A, B = 0.5 * (th + cth), 0.5 * (cth - th)
                    Ep_p, Ep_m = ev_e + om, ev_e - om
                    Sd += (wp * om) * np.real(
                        A[None, :] * 2.0 * Ep_p[None, :] / (Ep_p[None, :]**2 - z2[:, None])
                        + B[None, :] * 2.0 * Ep_m[None, :] / (Ep_m[None, :]**2 - z2[:, None])
                    ) / (2.0 * ev_e[None, :])
                    RZ += (wp * om) * np.real(
                        A[None, :] / (Ep_p[None, :]**2 - z2[:, None])
                        + B[None, :] / (Ep_m[None, :]**2 - z2[:, None])
                    ) @ (ev_de * ev_w)
                Kqp = mu_bare * (th / ev_e)[None, :] - Sd
                if n_fl < len(ev_e):
                    Kqp[n_fl:, :n_fl] *= ratio_rf
                    RZ[n_fl:] *= ratio_rf
                M1 = -Kqp * (ev_de * ev_w)[None, :]
                M2 = M1 / (1.0 + RZ)[:, None]
                return np.max(np.real(eigvals(M1))), np.max(np.real(eigvals(M2)))

            q1f, q2f = solve_qp(eps_fl, deps_fl, np.ones_like(eps_fl), Ne)
            q1r, q2r = solve_qp(eps, deps, dos_wt, Ne)

            # Exact phonon + dynamical Coulomb mu*_qpGW(+rem) using EXACT BM remote-band overlap Nov_rem_avg!
            mu_st = mu_nu[0]
            # Exact static and dynamical integrals above w_ph_u = 4.3 meV across flat + exact remote bands:
            w_q = np.geomspace(w_ph_u, 2.0, 120)
            dw_q = np.gradient(w_q)
            # Flat band [0, E_fl] + exact remote bins [eps_rm - dE/2, eps_rm + dE/2] weighted by rem_dos_ratio
            da_fl = np.arctan(E_fl / w_q) / w_q
            da_rm = np.sum(
                wt_rm[:, None] * (np.arctan((eps_rm + 0.5 * dE_rem)[:, None] / w_q[None, :])
                                  - np.arctan((eps_rm - 0.5 * dE_rem)[:, None] / w_q[None, :])) / w_q[None, :],
                axis=0
            )
            mu_wq = np.interp(w_q, nu_grid, mu_nu)
            I_st_all = (2.0 / np.pi) * np.sum(mu_st * (da_fl + da_rm) * dw_q)
            I_qp_all = (2.0 / np.pi) * np.sum(mu_wq * (da_fl + da_rm) * dw_q)
            # Phonon-window numerator average over [0, w_ph_u]
            w_lo = np.geomspace(2e-4, w_ph_u, 30)
            wt_lo = (w_ph_u**2 / (w_ph_u**2 + w_lo**2)) * np.gradient(np.log(w_lo))
            wt_lo /= np.sum(wt_lo)
            mu_num = np.sum(np.interp(w_lo, nu_grid, mu_nu) * wt_lo)
            ms_st = mu_st / (1.0 + I_st_all)
            ms_qp = mu_num / (1.0 + I_qp_all)

            res_l[l_nm] = (ev_sGW, q1f, q2f, q1r, q2r, ms_st, ms_qp)
            ls = "inf" if np.isinf(l_nm) else f"{l_nm:.2f}"
            print(f"       {ls:>5s} |  {ev_sGW:7.4f} | {q1f:7.5f}  {q2f:7.5f} |   {q1r:7.5f}   {q2r:7.5f} | {ms_st:6.4f}  {ms_qp:8.4f}")
        # Referee stress-test: check mu*_qpGW(+rem) inversion l=inf -> 0.35 nm across w_ph in [2.1, 4.3, 6.4, 20] meV
        wph_check = []
        for wph_meV in [2.1, 4.3, 6.4, 20.0]:
            wph_e = wph_meV * 1e-3
            pair = []
            for l_chk in [np.inf, 0.35]:
                V0_c = (e2_2pi / (3.03 * q_vals)) * (1.0 if np.isinf(l_chk) else (1.0 - np.exp(-2.0 * q_vals * l_chk)))
                mu_nu_c = N1_EF * np.sum(wq_act[:, None] * (V0_c[:, None] / (1.0 + V0_c[:, None] * neg_Pi_tot)), axis=0)
                wq_c = np.geomspace(wph_e, 2.0, 120)
                dwq_c = np.gradient(wq_c)
                da_f = np.arctan(E_fl / wq_c) / wq_c
                da_r = np.sum(wt_rm[:, None] * (np.arctan((eps_rm + 0.5 * dE_rem)[:, None] / wq_c[None, :])
                                                - np.arctan((eps_rm - 0.5 * dE_rem)[:, None] / wq_c[None, :])) / wq_c[None, :], axis=0)
                Iq_c = (2.0 / np.pi) * np.sum(np.interp(wq_c, nu_grid, mu_nu_c) * (da_f + da_r) * dwq_c)
                wlo_c = np.geomspace(2e-4, wph_e, 30)
                wtlo_c = (wph_e**2 / (wph_e**2 + wlo_c**2)) * np.gradient(np.log(wlo_c))
                wtlo_c /= np.sum(wtlo_c)
                pair.append(np.sum(np.interp(wlo_c, nu_grid, mu_nu_c) * wtlo_c) / (1.0 + Iq_c))
            assert pair[1] > pair[0]
            wph_check.append(f"{wph_meV:g}meV:{pair[0]:.4f}->{pair[1]:.4f}({(pair[1]/pair[0]-1)*100:+.0f}%)")
        print(f"       mu*_qpGW(inf->0.35nm) across w_ph: {', '.join(wph_check)}")
        return res_l

    r105 = analyze_matbg(1.05, -2.0, Nk=12, check_real_loss=True)
    r115 = analyze_matbg(1.15, -2.0, Nk=12, check_real_loss=False)
    r140 = analyze_matbg(1.40, -2.5, Nk=12, check_real_loss=False)

    # Core MATBG assertions:
    # 1) At theta=1.05 deg, l=inf: s-GW > 1.3 (SC), while s-qpGW(fl) and s-qpGW(2blk) are suppressed >100x!
    assert r105[np.inf][0] > 1.3 and r105[np.inf][3] < 0.02 and r105[np.inf][4] < 0.02
    # 2) At theta=1.15 deg: s-GW > 1.4, while s-qpGW(2blk) < 0.10 at all l!
    assert r115[np.inf][0] > 1.4 and r115[np.inf][3] < 0.10 and r115[np.inf][4] < 0.05
    # 3) At theta=1.40 deg: still no pure-plasmon SC (all s-qpGW < 1.0 at T=1 K)
    assert all(r140[l][3] < 1.0 and r140[l][4] < 0.50 for l in [np.inf, 7.0, 3.0, 1.5, 0.35])
    # 4) At theta=1.15 and 1.40 deg: bringing gate l: inf -> 0.35 nm INCREASES mu*_qpGW(+rem) (anti-conventional sign!)
    assert r115[0.35][6] > r115[np.inf][6] and r140[0.35][6] > r140[np.inf][6]

    # 4C. Exact electrostatic audit of all 5 MATBG screening experiments at q_F = 0.15 nm^-1
    print("\n  [4C] Exact Electrostatic Audit of All 5 MATBG External-Screening Experiments (q_F = 0.15 nm^-1):")
    qF = 0.15
    kap = 4.0
    alpha_hbn = np.sqrt(6.9 / 3.7)
    S_step_7 = 1.0 - np.exp(-2.0 * qF * 7.0)
    S_step_125 = 1.0 - np.exp(-2.0 * qF * 12.5)
    V22 = e2_2pi / (kap * qF)
    frac_blg = (V22 * 0.28) / (1.0 + V22 * 0.28)  # 4-flavor BLG metallic DOS ~ 0.28 eV^-1 nm^-2
    S_liu = 1.0 - np.exp(-2.0 * qF * 3.0) * frac_blg
    S_bar = 1.0 - np.exp(-2.0 * qF * 0.35)
    beta_8k = (8000.0 - kap) / (8000.0 + kap)
    beta_19k = (19000.0 - kap) / (19000.0 + kap)
    S_sto_8k = 1.0 - beta_8k * np.exp(-2.0 * qF * 3.0)
    S_sto_19k = 1.0 - beta_19k * np.exp(-2.0 * qF * 3.0)
    S_sto_8k_ani = 1.0 - beta_8k * np.exp(-2.0 * qF * alpha_hbn * 3.0)
    S_sto_19k_ani = 1.0 - beta_19k * np.exp(-2.0 * qF * alpha_hbn * 3.0)
    dS_sto_pct = (S_sto_19k - S_sto_8k) / S_sto_8k * 100.0
    dS_sto_ani_pct = (S_sto_19k_ani - S_sto_8k_ani) / S_sto_8k_ani * 100.0
    q_sto = kap / (8000.0 * 3.0)
    print(f"    Stepanov 2020 (w=7.0..12.5 nm):   S_ext = {S_step_7:.4f} .. {S_step_125:.4f}")
    print(f"    Liu 2021 (BLG at d=3.0 nm):       S_ext = {S_liu:.4f}")
    print(f"    Barrier 2026 (tTBG at l=0.35 nm): S_ext = {S_bar:.4f} ({(1.0-S_bar)*100:.1f}% bare V suppressed)")
    print(f"    Gao 2026 (STO d=3nm, 8k->19k):    beta = {beta_8k:.6f}->{beta_19k:.6f}, "
          f"S_iso={S_sto_8k:.5f}->{S_sto_19k:.5f} (dS/S = {dS_sto_pct:+.4f}%, aniso {dS_sto_ani_pct:+.4f}%)")
    print(f"    Static STO crossover momentum:    q_STO = kappa/(eps_STO*d) = {q_sto:.2e} nm^-1 (lambda_STO = {2*np.pi/q_sto/1e3:.1f} um)")
    assert abs(dS_sto_pct) < 0.05 and q_sto < 2e-4 and S_bar < 0.12

    # 4D. Dynamical SrTiO3 soft-mode Lyddane-Sachs-Teller (LST) permittivity epsilon_STO(omega)
    #     Low-T bulk STO 3-mode F1u factorized LST parameters (eps_inf=5.2; LO1=171, TO2/LO2=175/474, TO3/LO3=545/795 cm^-1)
    cm2meV = 0.1239842
    eps_inf_sto = 5.2
    wLO1_sto = 171.0 * cm2meV
    wTO2_sto, wLO2_sto = 175.0 * cm2meV, 474.0 * cm2meV
    wTO3_sto, wLO3_sto = 545.0 * cm2meV, 795.0 * cm2meV
    P_hard_sto = eps_inf_sto * (wLO2_sto / wTO2_sto)**2 * (wLO3_sto / wTO3_sto)**2
    wTO1_8k = wLO1_sto * np.sqrt(P_hard_sto / 8000.0)
    wTO1_19k = wLO1_sto * np.sqrt(P_hard_sto / 19000.0)
    wTO1_25k = wLO1_sto * np.sqrt(P_hard_sto / 25000.0)

    def eps_sto_iw(w_meV, wTO1):
        return (eps_inf_sto
                * ((wLO1_sto**2 + w_meV**2) / (wTO1**2 + w_meV**2))
                * ((wLO2_sto**2 + w_meV**2) / (wTO2_sto**2 + w_meV**2))
                * ((wLO3_sto**2 + w_meV**2) / (wTO3_sto**2 + w_meV**2)))

    w_probe = [0.0, 1.5, 4.3, 10.0, 20.0, 50.0, 100.0]
    e19_vals = [eps_sto_iw(w, wTO1_19k) for w in w_probe]
    e8_vals = [eps_sto_iw(w, wTO1_8k) for w in w_probe]
    # Fixed-oscillator-strength Matsubara S_ext change at w=4.3 meV (1G umklapp / intraband plasmon scale)
    b8_43 = (e8_vals[2] - kap) / (e8_vals[2] + kap)
    b19_43 = (e19_vals[2] - kap) / (e19_vals[2] + kap)
    S8_43 = 1.0 - b8_43 * np.exp(-2.0 * qF * 3.0)
    S19_43 = 1.0 - b19_43 * np.exp(-2.0 * qF * 3.0)
    dS_iw43_pct = (S19_43 - S8_43) / S8_43 * 100.0
    # Image factor and S_ext at interband plasmon scale w=100 meV
    b19_100 = (e19_vals[6] - kap) / (e19_vals[6] + kap)
    S19_100 = 1.0 - b19_100 * np.exp(-2.0 * qF * 3.0)
    w_FK_19k = np.sqrt((wLO1_sto**2 * P_hard_sto + kap * wTO1_19k**2) / (P_hard_sto + kap))
    print("\n  [4D] Dynamical SrTiO3 Soft-Mode LST Permittivity (3-mode F1u, P_hard={:.2f}):".format(P_hard_sto))
    print(f"    Soft-mode frequency w_TO1(E): {wTO1_8k:.2f} meV (eps0=8k) -> {wTO1_19k:.2f} meV (19k) -> {wTO1_25k:.2f} meV (25k)")
    print(f"    eps_STO(iw) at eps0=19k: " + ", ".join(f"{w:g}meV:{e:.1f}" for w, e in zip(w_probe, e19_vals)))
    print(f"    Reststrahlen band Re(eps_STO)<0: [{wTO1_19k:.2f}..{wTO1_8k:.2f}, {wLO1_sto:.2f}] meV; FK polariton pole: {w_FK_19k:.2f} meV")
    print(f"    At iw=100 meV (interband plasmon): eps_STO={e19_vals[6]:.2f}, beta={b19_100:.3f}, S_ext={S19_100:.3f} (vs static 0.594)")
    print(f"    Fixed-oscillator Matsubara shift (8k->19k) at iw=4.3 meV: dS/S = {dS_iw43_pct:+.4f}%")
    assert 1.0 < wTO1_19k < 1.8 and 1.8 < wTO1_8k < 2.5
    assert e19_vals[0] > 1e4 and e19_vals[5] < 30.0 and e19_vals[6] < 12.0
    assert abs(dS_iw43_pct) < 0.05


if __name__ == "__main__":
    t0 = time.time()
    run_module_1()
    run_module_2()
    run_module_3()
    run_module_4()
    print("\n" + "=" * 78)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.1f} s.")
    print("=" * 78)
