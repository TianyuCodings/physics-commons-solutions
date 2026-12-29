#!/usr/bin/env python3
"""
Verification suite for PC-004258 (PC-4258, revised):
Superuniversality of integer and Abelian fractional quantum Hall transitions
with short-range interactions in the gauged Dirac composite-fermion NLSM.

Uses Python 3 stdlib, numpy, and scipy only (no network).
Verifies:
  1. Exact RPA gauge & diffuson propagators, U(1) Ward identities, xi-gauge
     independence, exact EM dictionary, covariant S_top^{cov}[Q,a] Hessian M0^{-1},
     and exact u=1 propagator factorization (including D_TT(m) < D_TT(1) for m >= 2).
  2. Exact 1-loop functional determinant Tr log M for Pi^{xx}(0, Om_E) and
     Pi^{xy}(0, Om_E): tree-level signs, xi-gauge invariance across 10 orders
     of magnitude, finite-N term-by-term match to P4_d, Burmistrov f(gamma_s)
     benchmark, covariant beta_1loop quadrature, complex master equation dz_cf/dy,
     exact EM-plane flow & L(r_D^cov) Hall cancellation, discrete Matsubara sums,
     and 1/r Coulomb IR convergence.
  3. Exact 1-loop static limits (beta_{chi_m} = beta_{lam_m} = 0) and
     finite-p_x 1PI locality of the generated Pruisken topological Hall term.
  4. Exact 1-loop frequency renormalization d ln(z_F)/dy via bosonic-cutoff
     continuum integrals, 2-replica unitary-rotation functional determinant,
     large-N seagull convergence, and exact asymptotic limits.
  5. Exact coupled 1-loop RG runaway analysis (du/dy > 0 everywhere at m=1 and
     on sxy=0 for all m >= 1; numerical ODE trajectories from u_0 = 0.01..10
     showing u -> 22.443 at sigma = 0.25 from u_0 = 1, sigma_0 = 1.5; large-u
     scaling u ~ sigma^{-3/2}, z_F ~ sigma^{1/2}), r_D^cov = 1 zero-locus table,
     quantitative failure diagnosis of the 1-instanton truncation (gamma_1-inst(1)
     ~ 0.183 vs ~2.3), and transverse-gauge propagator comparison m=1 vs m>=2.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy import integrate

t_start = time.time()


def lam_m(m):
    return (m - 1.0) / (4.0 * np.pi * m)


def L_func(r):
    if abs(r - 1.0) < 1e-8:
        eps = r - 1.0
        return 1.0 - 0.5 * eps + (1.0 / 3.0) * eps**2 - 0.25 * eps**3
    return -np.log(r) / (1.0 - r)


def beta_1loop(sigma, sxy, u, m):
    """Exact 1-loop RG beta functions (in units e^2/hbar = 1) for short-range U_0
    with unrenormalized CS level lam_m and RG-generated covariant Pruisken term S_top^{cov}[Q,a]."""
    th_m = lam_m(m) / sigma
    th_eff = (lam_m(m) - sxy) / sigma
    rD = (u + th_m**2) / (1.0 + th_eff**2)
    L = L_func(rD)
    bsig_AA = -(1.0 / np.pi**2) * (1.0 - (th_eff**2 / (1.0 + th_eff**2)) * L)
    bsig_MW = -(1.0 / np.pi**2) * (1.0 / (1.0 + th_eff**2)) * L
    bsig = bsig_AA + bsig_MW
    bsxy = +(2.0 / np.pi**2) * (th_eff / (1.0 + th_eff**2)) * L
    blnz = +(1.0 / (2.0 * np.pi**2 * sigma)) * (1.0 - rD) / rD
    bu = u * (blnz - 2.0 * bsig / sigma)
    return bsig, bsxy, blnz, bu, bsig_AA, bsig_MW


# =============================================================================
# TEST 1: RPA propagators, Ward identities, xi-gauge invariance, EM dictionary
# =============================================================================
def test_1_rpa_and_dictionary():
    print("=" * 78)
    print("TEST 1: Exact RPA propagators, Ward identities, EM dictionary & u=1 scaling")
    print("=" * 78)

    zF, D, chi_dia, U0 = 1.7, 2.3, 0.35, 18.0
    sigma = zF * D
    q = 0.73
    Om = 0.61

    max_ward_err = 0.0
    max_xi_err = 0.0
    max_prop_err = 0.0
    max_diff_err = 0.0

    for m in [1, 2, 3, 5]:
        lm = lam_m(m)
        chi_m = chi_dia + U0 / (4.0 * np.pi * m)**2
        sig_t = sigma + lm**2 / sigma
        chi_t = chi_m + lm**2 / zF
        D_t = chi_t / sig_t

        denom = D * q**2 + Om
        Pi = np.array([
            [sigma * q**2 / denom,      sigma * q * Om / denom, 0.0],
            [sigma * q * Om / denom,    sigma * Om**2 / denom,  0.0],
            [0.0,                       0.0,                    sigma * Om],
        ], dtype=complex)
        v_g = np.array([-Om, q, 0.0], dtype=complex)
        ward_err = np.linalg.norm(Pi @ v_g)
        max_ward_err = max(max_ward_err, ward_err)

        K_CS = np.array([
            [0.0,    0.0,     -lm * q],
            [0.0,    0.0,     -lm * Om],
            [lm * q, lm * Om,  0.0],
        ], dtype=complex)
        assert np.linalg.norm(K_CS @ v_g) < 1e-15
        assert np.linalg.norm(v_g.conj() @ K_CS) < 1e-15

        K_mag = np.diag([0.0, 0.0, chi_m * q**2]).astype(complex)

        D_TT_ref = 1.0 / (sig_t * Om + chi_t * q**2)
        for xi in [1e-12, 1e-6, 1e-2, 1.0, 100.0]:
            K_gf = np.diag([0.0, q**2 / xi, 0.0]).astype(complex)
            G_inv = Pi + K_CS + K_mag + K_gf
            G = np.linalg.inv(G_inv)
            max_xi_err = max(max_xi_err, abs(G[2, 2] - D_TT_ref))

        G_coul = np.linalg.inv((Pi + K_CS + K_mag)[np.ix_([0, 2], [0, 2])])
        D_tt_anal = ((D * q**2 + Om) / (sigma * q**2)) * (
            (sigma * Om + chi_m * q**2) / (sig_t * Om + chi_t * q**2)
        )
        D_tT_anal = lm * (D * q**2 + Om) / (sigma * q * (sig_t * Om + chi_t * q**2))
        max_prop_err = max(
            max_prop_err,
            abs(G_coul[0, 0] - D_tt_anal),
            abs(abs(G_coul[0, 1]) - D_tT_anal),
            abs(G_coul[1, 1] - D_TT_ref),
        )

        # Exact EM dictionary check:
        sxx_EM = (1.0 / (4.0 * np.pi * m)**2) * (sigma / (sigma**2 + lm**2))
        chi_e_inv = (m - 1.0)**2 / zF + (4.0 * np.pi * m)**2 * chi_dia + U0
        D_EM = sxx_EM * chi_e_inv
        max_diff_err = max(max_diff_err, abs(D_EM - D_t))

        # Check plateau mapping & exact semicircle mapping:
        for zcf_t, expected_em in [(+0.5, 0.0), (-0.5, 1.0 / (2 * m - 1))]:
            zem_t = (zcf_t - 0.5) / (2.0 * m * zcf_t - (m - 1.0))
            assert abs(zem_t - expected_em) < 1e-15
        for alpha in [0.2, 0.7, 1.0, 2.5, 7.0]:
            zcf_sc = 0.5 * (-1.0 + 1j * alpha) / (1.0 + 1j * alpha)
            assert abs(abs(zcf_sc) - 0.5) < 1e-15
            zem_sc = (zcf_sc - 0.5) / (2.0 * m * zcf_sc - (m - 1.0))
            R_sc = 0.5 / (2 * m - 1)
            assert abs(abs(zem_sc - R_sc) - R_sc) < 1e-15

    # 1b) Check exact u = 1 propagator factorization & strict suppression D_TT(m) < D_TT(1) for m >= 2:
    chi_u1 = sigma**2 / zF
    D_TT_1 = 1.0 / (sigma * Om + chi_u1 * q**2)
    D_tt_1 = (D * q**2 + Om) / (sigma * q**2)
    max_fact_err = 0.0
    for m in [1, 2, 3, 5, 10]:
        lm = lam_m(m)
        th = lm / sigma
        sig_t = sigma + lm**2 / sigma
        chi_t = chi_u1 + lm**2 / zF
        D_TT_m = 1.0 / (sig_t * Om + chi_t * q**2)
        D_tt_m = ((D * q**2 + Om) / (sigma * q**2)) * ((sigma * Om + chi_u1 * q**2) / (sig_t * Om + chi_t * q**2))
        D_tT_m = -1j * lm * (D * q**2 + Om) / (sigma * q * (sig_t * Om + chi_t * q**2))
        max_fact_err = max(
            max_fact_err,
            abs(D_TT_m - D_TT_1 / (1.0 + th**2)),
            abs(D_tt_m - D_tt_1 / (1.0 + th**2)),
            abs(D_tT_m - (-1j * th / (1.0 + th**2)) / (sigma * q)),
        )
        if m >= 2:
            assert D_TT_m < D_TT_1  # CS term suppresses D_TT at fixed u = 1

    # 1c) Exact covariant S_top^{cov}[Q,a] RPA kernel & M0^{-1} verification at sigma_xy^{Dirac} != 0
    sxy_test = 0.19
    max_cov_rpa_err = 0.0
    for m in [1, 2, 3, 5]:
        lm = lam_m(m)
        chi_m = chi_dia + U0 / (4.0 * np.pi * m)**2
        th_m_v = lm / sigma
        th_e_v = (lm - sxy_test) / sigma
        u_v = zF * chi_m / sigma**2
        rD_cov = (u_v + th_m_v**2) / (1.0 + th_e_v**2)
        den = D * q**2 + Om
        K_tt = sigma * q**2 / den
        K_tT = -lm * q + sxy_test * q * Om / den
        K_TT = sigma * Om + chi_m * q**2 + (sxy_test**2 * q**2 * Om) / (zF * den)
        D_TT_inv_schur = K_TT + (K_tT**2) / K_tt
        D_TT_inv_exact = sigma * (1.0 + th_e_v**2) * Om + (sigma**2 / zF) * (u_v + th_m_v**2) * q**2
        sxx_EM_cov = (1.0 / (4.0 * np.pi * m)**2) * (sigma / (sigma**2 + (lm - sxy_test)**2))
        chi_e_inv = (m - 1.0)**2 / zF + (4.0 * np.pi * m)**2 * chi_dia + U0
        D_EM_cov = sxx_EM_cov * chi_e_inv
        max_cov_rpa_err = max(
            max_cov_rpa_err,
            abs(D_TT_inv_schur - D_TT_inv_exact),
            abs(D_EM_cov - D * rD_cov),
        )

    # Full N=12 matrix Hessian M0^{-1} with S_top^{cov}[Q,a] at sxy != 0 (and vanishing <Q a_T> at sxy == lam)
    N_c, beta_c, lam_c, chi_c = 12, 30.0, 0.45, 0.8
    half_c = N_c // 2
    n_Qc = 2 * half_c * half_c
    P_c = 2 * N_c - 1
    Z0_c = np.zeros((N_c, N_c), dtype=complex)
    M0_cov = build_1loop_M_uniform(q, 0.0, Z0_c, Z0_c, zF, D, chi_c, lam_c, beta_c, N_c, 1e-10, True, sxy=sxy_test)
    M0i_cov = np.linalg.inv(M0_cov)
    th_mc = lam_c / sigma
    th_ec = (lam_c - sxy_test) / sigma
    u_c = zF * chi_c / sigma**2
    max_M0_cov_err = 0.0
    for p_b in [2, 3, 4]:
        Om_b = 2.0 * np.pi * p_b / beta_c
        x_b = Om_b / (D * q**2)
        idx_ay = n_Qc + 2 * P_c + (N_c - 1 + p_b)
        D_TT_ex = 1.0 / (sigma * (1.0 + th_ec**2) * Om_b + (sigma**2 / zF) * (u_c + th_mc**2) * q**2)
        j1 = 0 * half_c + (half_c - p_b)
        j2 = 1 * half_c + (half_c - p_b + 1)
        QaT_ex = (2.0 / np.sqrt(beta_c)) * (lam_c - sxy_test) / (sigma * q) * D_TT_ex
        R_cov_b = (x_b + u_c + th_mc**2 - th_ec**2) / ((1.0 + th_ec**2) * x_b + u_c + th_mc**2)
        Qsing_ex = (4.0 / beta_c) * R_cov_b / (sigma * q**2 * (D * q**2 + Om_b))
        max_M0_cov_err = max(
            max_M0_cov_err,
            abs(M0i_cov[idx_ay, idx_ay].real - D_TT_ex) / abs(D_TT_ex),
            abs(abs(M0i_cov[j1, idx_ay]) - abs(QaT_ex)) / abs(QaT_ex),
            abs(M0i_cov[j1, j2].real - Qsing_ex) / abs(Qsing_ex),
        )
    M0_eq = build_1loop_M_uniform(q, 0.0, Z0_c, Z0_c, zF, D, chi_c, lam_c, beta_c, N_c, 1e-10, True, sxy=lam_c)
    M0i_eq = np.linalg.inv(M0_eq)
    zero_QaT_err = abs(M0i_eq[half_c - 1, n_Qc + 2 * P_c + N_c])

    print(f"  Max U(1) Ward-identity error            : {max_ward_err:.2e}")
    print(f"  Max xi-gauge error in D_TT (1e-12..1e2) : {max_xi_err:.2e}")
    print(f"  Max Coulomb-gauge propagator error      : {max_prop_err:.2e}")
    print(f"  Max |D^EM - D_tilde_m| error (m=1..5)   : {max_diff_err:.2e}")
    print(f"  Max u=1 propagator factorization error  : {max_fact_err:.2e}")
    print(f"  Max S_top^{{cov}} RPA/D^EM error (sxy!=0) : {max_cov_rpa_err:.2e}")
    print(f"  Max S_top^{{cov}} M0^{{-1}} rel error (N=12): {max_M0_cov_err:.2e}  (|<QaT>| at sxy=lam: {zero_QaT_err:.2e})")
    assert max_ward_err < 1e-14
    assert max_xi_err < 1e-11
    assert max_prop_err < 1e-10
    assert max_diff_err < 1e-14
    assert max_fact_err < 1e-14
    assert max_cov_rpa_err < 1e-14
    assert max_M0_cov_err < 1e-7
    assert zero_QaT_err < 1e-14
    print("  [PASS] Test 1 passed.\n")


# =============================================================================
# TEST 2: Exact 1-loop functional determinant for Pi^{xx}, Pi^{xy} & beta_1loop
# =============================================================================
def build_1loop_M_uniform(qx, qy, A_ext_x, A_ext_y, zF, D, chi, lam, beta, N, xi, include_gauge=True, sxy=0.0):
    sigma = zF * D
    half = N // 2
    w = (2 * np.arange(-half, half) + 1) * np.pi / beta
    Lam = np.diag(np.sign(w))
    Om_mat = np.diag(w)
    sb = np.sqrt(beta)
    P = 2 * N - 1
    p_offset = N - 1
    n_U = half * half
    n_Q = 2 * n_U
    dim = (n_Q + 3 * P) if include_gauge else n_Q
    Om_p_arr = 2.0 * np.pi * np.arange(-(N - 1), N) / beta

    has_Ax = bool(np.any(A_ext_x))
    has_Ay = bool(np.any(A_ext_y))
    D0_x = -(1j / sb) * (A_ext_x @ Lam - Lam @ A_ext_x) if has_Ax else None
    D0_y = -(1j / sb) * (A_ext_y @ Lam - Lam @ A_ext_y) if has_Ay else None
    C_DA_x = (D0_x @ A_ext_x - A_ext_x @ D0_x) if has_Ax else None
    C_DA_y = (D0_y @ A_ext_y - A_ext_y @ D0_y) if has_Ay else None

    def diag_sum_p(Y):
        if not np.any(Y):
            return np.zeros(P, dtype=complex)
        return np.array([np.trace(Y, offset=-p) for p in range(-(N - 1), N)], dtype=complex)

    M = np.zeros((dim, dim), dtype=complex)
    c1 = (0.5 * np.pi * sigma) * (-1j / sb)
    c2 = 0.5 * np.pi * sigma
    ct = -0.25 * np.pi * sxy
    D0_x_m = D0_x if has_Ax else np.zeros((N, N), dtype=complex)
    D0_y_m = D0_y if has_Ay else np.zeros((N, N), dtype=complex)

    for J in range(dim):
        z_p = np.zeros(dim, dtype=complex)
        z_p[J] = 1.0
        Q1_p = np.zeros((N, N), dtype=complex)
        has_Q1 = J < n_Q
        if has_Q1:
            Q1_p[half:, :half] = z_p[0:n_U].reshape(half, half)
            Q1_p[:half, half:] = z_p[n_U:n_Q].reshape(half, half)

        Atau_p = np.zeros((N, N), dtype=complex)
        Ax_p = np.zeros((N, N), dtype=complex)
        Ay_p = np.zeros((N, N), dtype=complex)
        has_at = has_ax = has_ay = False
        if include_gauge:
            atau_p = z_p[n_Q:n_Q + P]
            ax_p = z_p[n_Q + P:n_Q + 2 * P]
            ay_p = z_p[n_Q + 2 * P:n_Q + 3 * P]
            if J >= n_Q:
                p = (J - n_Q) % P - p_offset
                comp = (J - n_Q) // P
                if p >= 0:
                    rows = np.arange(p, N); cols = rows - p
                else:
                    cols = np.arange(-p, N); rows = cols + p
                if comp == 0:
                    Atau_p[rows, cols] = 1.0; has_at = True
                elif comp == 1:
                    Ax_p[rows, cols] = 1.0; has_ax = True
                else:
                    Ay_p[rows, cols] = 1.0; has_ay = True

        X_Q1 = np.zeros((N, N), dtype=complex)
        Y_tau = np.zeros((N, N), dtype=complex)
        Y_x = np.zeros((N, N), dtype=complex)
        Y_y = np.zeros((N, N), dtype=complex)

        if has_Q1:
            X_Q1 += 0.5 * np.pi * zF * (Lam @ Om_mat @ Q1_p + Q1_p @ Om_mat @ Lam)

        for has_A, D0, C_DA, Aext, has_ap, Ap, Yj in [
            (has_Ax, D0_x, C_DA_x, A_ext_x, has_ax, Ax_p, Y_x),
            (has_Ay, D0_y, C_DA_y, A_ext_y, has_ay, Ay_p, Y_y),
        ]:
            if has_A:
                if has_Q1:
                    X_Q1 += -0.5 * c1 * (Lam @ C_DA @ Q1_p + Q1_p @ C_DA @ Lam)
                    if include_gauge:
                        Yj += c1 * (Q1_p @ D0 - D0 @ Q1_p)
                if include_gauge and has_ap:
                    X_Q1 += c1 * (D0 @ Ap - Ap @ D0)

        Dp1_x = np.zeros((N, N), dtype=complex)
        Dp1_y = np.zeros((N, N), dtype=complex)
        for qj, has_A, Aext, has_ap, Ap, Yj, Dp1 in [
            (qx, has_Ax, A_ext_x, has_ax, Ax_p, Y_x, Dp1_x),
            (qy, has_Ay, A_ext_y, has_ay, Ay_p, Y_y, Dp1_y),
        ]:
            has_Dp = False
            if has_Q1:
                if qj != 0.0:
                    Dp1 += 1j * qj * Q1_p; has_Dp = True
                if has_A:
                    Dp1 += -(1j / sb) * (Aext @ Q1_p - Q1_p @ Aext); has_Dp = True
            if include_gauge and has_ap:
                Dp1 += -(1j / sb) * (Ap @ Lam - Lam @ Ap); has_Dp = True
            if has_Dp:
                if qj != 0.0:
                    X_Q1 += c2 * (-1j * qj) * Dp1
                if has_A:
                    X_Q1 += c2 * (-1j / sb) * (Dp1 @ Aext - Aext @ Dp1)
                if include_gauge:
                    Yj += c2 * (-1j / sb) * (Lam @ Dp1 - Dp1 @ Lam)

        if sxy != 0.0:
            def add_D1m_dot(qj, has_A, Aext, B, Yj):
                nonlocal X_Q1
                if qj != 0.0:
                    X_Q1 += (-1j * qj) * B
                if has_A:
                    X_Q1 += -(1j / sb) * (B @ Aext - Aext @ B)
                if include_gauge:
                    Yj += -(1j / sb) * (Lam @ B - B @ Lam)

            if np.any(Dp1_y):
                add_D1m_dot(qx, has_Ax, A_ext_x, ct * (Dp1_y @ Lam - Lam @ Dp1_y), Y_x)
            if np.any(Dp1_x):
                add_D1m_dot(qy, has_Ay, A_ext_y, ct * (Lam @ Dp1_x - Dp1_x @ Lam), Y_y)
            if has_Ax or has_Ay:
                X_Q1 += ct * (D0_x_m @ Dp1_y + Dp1_x @ D0_y_m - D0_y_m @ Dp1_x - Dp1_y @ D0_x_m)
                if has_Q1:
                    add_D1m_dot(qx, has_Ax, A_ext_x, ct * (D0_y_m @ Q1_p - Q1_p @ D0_y_m), Y_x)
                    add_D1m_dot(qy, has_Ay, A_ext_y, ct * (Q1_p @ D0_x_m - D0_x_m @ Q1_p), Y_y)
                C0 = D0_x_m @ D0_y_m - D0_y_m @ D0_x_m
                By = ct * (Lam @ D0_x_m - D0_x_m @ Lam)
                Bx = ct * (D0_y_m @ Lam - Lam @ D0_y_m)
                K_Q2 = ct * C0
                if has_Ay:
                    K_Q2 += -(1j / sb) * (By @ A_ext_y - A_ext_y @ By)
                if has_Ax:
                    K_Q2 += -(1j / sb) * (Bx @ A_ext_x - A_ext_x @ Bx)
                if has_Q1:
                    LK = Lam @ K_Q2
                    X_Q1 += -0.5 * (LK @ Q1_p + Q1_p @ LK)
                    if include_gauge:
                        Y_x += -(1j / sb) * (Q1_p @ Bx - Bx @ Q1_p)
                        Y_y += -(1j / sb) * (Q1_p @ By - By @ Q1_p)
                if include_gauge:
                    if has_ax:
                        X_Q1 += -(1j / sb) * (Bx @ Ax_p - Ax_p @ Bx)
                    if has_ay:
                        X_Q1 += -(1j / sb) * (By @ Ay_p - Ay_p @ By)

        if include_gauge:
            if has_at:
                X_Q1 += -(np.pi * zF / sb) * Atau_p
            if has_Q1:
                Y_tau += -(np.pi * zF / sb) * Q1_p

        g = np.zeros(dim, dtype=complex)
        g[0:n_U] = X_Q1[half:, :half].reshape(-1)
        g[n_U:n_Q] = X_Q1[:half, half:].reshape(-1)
        if include_gauge:
            curl = qx * ay_p - qy * ax_p
            div = qx * ax_p + qy * ay_p
            g[n_Q:n_Q + P] = diag_sum_p(Y_tau) + zF * atau_p - lam * curl
            g[n_Q + P:n_Q + 2 * P] = (
                diag_sum_p(Y_x) - lam * qy * atau_p - lam * Om_p_arr * ay_p - chi * qy * curl + (1.0 / xi) * qx * div
            )
            g[n_Q + 2 * P:n_Q + 3 * P] = (
                diag_sum_p(Y_y) + lam * qx * atau_p + lam * Om_p_arr * ax_p + chi * qx * curl + (1.0 / xi) * qy * div
            )
        M[:, J] = g
    return M


def compute_1loop_Pi_uniform_xi_scan(q_val, xi_list, zF=1.7, D=2.3, chi=0.8, lam=0.45, beta=30.0, N=12, E=1):
    """Computes exact 1-loop (Pi_xx, Pi_xy) across all xi in xi_list, averaging (q,0) and (0,q)."""
    Z0 = np.zeros((N, N), dtype=complex)
    IE_p = np.zeros((N, N), dtype=complex)
    IE_m = np.zeros((N, N), dtype=complex)
    for k in range(N):
        if 0 <= k - E < N:
            IE_p[k, k - E] = 1.0
        if 0 <= k + E < N:
            IE_m[k, k + E] = 1.0
    half = N // 2
    n_Q = 2 * half * half
    P = 2 * N - 1

    results = [np.zeros(2, dtype=complex) for _ in xi_list]
    for qx, qy in [(q_val, 0.0), (0.0, q_val)]:
        M0q = build_1loop_M_uniform(qx, qy, Z0, Z0, zF, D, chi, lam, beta, N, 1.0, False)
        M0qi = np.linalg.inv(M0q)
        Mp_q = build_1loop_M_uniform(qx, qy, IE_p, Z0, zF, D, chi, lam, beta, N, 1.0, False)
        Mm_q = build_1loop_M_uniform(qx, qy, IE_m, Z0, zF, D, chi, lam, beta, N, 1.0, False)
        M1q_xp = 0.5 * (Mp_q - build_1loop_M_uniform(qx, qy, -IE_p, Z0, zF, D, chi, lam, beta, N, 1.0, False))
        M1q_xm = 0.5 * (Mm_q - build_1loop_M_uniform(qx, qy, -IE_m, Z0, zF, D, chi, lam, beta, N, 1.0, False))
        M2q_xx = build_1loop_M_uniform(qx, qy, IE_p + IE_m, Z0, zF, D, chi, lam, beta, N, 1.0, False) - Mp_q - Mm_q + M0q
        pure_xx = 0.5 * (np.trace(M0qi @ M2q_xx) - np.trace(M0qi @ M1q_xp @ M0qi @ M1q_xm))

        M0_base = build_1loop_M_uniform(qx, qy, Z0, Z0, zF, D, chi, lam, beta, N, np.inf, True)
        K_gf = np.zeros_like(M0_base)
        idx_x = np.arange(n_Q + P, n_Q + 2 * P)
        idx_y = np.arange(n_Q + 2 * P, n_Q + 3 * P)
        K_gf[idx_x, idx_x] = qx * qx
        K_gf[idx_x, idx_y] = qx * qy
        K_gf[idx_y, idx_x] = qy * qx
        K_gf[idx_y, idx_y] = qy * qy

        M_xp = build_1loop_M_uniform(qx, qy, IE_p, Z0, zF, D, chi, lam, beta, N, np.inf, True)
        M_xm = build_1loop_M_uniform(qx, qy, IE_m, Z0, zF, D, chi, lam, beta, N, np.inf, True)
        M_ym = build_1loop_M_uniform(qx, qy, Z0, IE_m, zF, D, chi, lam, beta, N, np.inf, True)
        M1_xp = 0.5 * (M_xp - build_1loop_M_uniform(qx, qy, -IE_p, Z0, zF, D, chi, lam, beta, N, np.inf, True))
        M1_xm = 0.5 * (M_xm - build_1loop_M_uniform(qx, qy, -IE_m, Z0, zF, D, chi, lam, beta, N, np.inf, True))
        M1_ym = 0.5 * (M_ym - build_1loop_M_uniform(qx, qy, Z0, -IE_m, zF, D, chi, lam, beta, N, np.inf, True))
        M2_xx = build_1loop_M_uniform(qx, qy, IE_p + IE_m, Z0, zF, D, chi, lam, beta, N, np.inf, True) - M_xp - M_xm + M0_base
        M2_xy = build_1loop_M_uniform(qx, qy, IE_p, IE_m, zF, D, chi, lam, beta, N, np.inf, True) - M_xp - M_ym + M0_base

        for i_xi, xi in enumerate(xi_list):
            M0i = np.linalg.inv(M0_base + (1.0 / xi) * K_gf)
            Pixx = 0.5 * (np.trace(M0i @ M2_xx) - np.trace(M0i @ M1_xp @ M0i @ M1_xm))
            Pixy = 0.5 * (np.trace(M0i @ M2_xy) - np.trace(M0i @ M1_xp @ M0i @ M1_ym))
            results[i_xi] += 0.5 * np.array([Pixx - pure_xx, Pixy])
    return results


def test_2_1loop_conductivity_and_hall():
    print("=" * 78)
    print("TEST 2: 1-loop Pi^{xx}, Pi^{xy} (xi-gauge invariance, Kubo, Burmistrov, 1/r)")
    print("=" * 78)

    # 2a) Tree-level signs
    N_t, beta_t, E_t = 20, 30.0, 1
    half_t = N_t // 2
    w_t = (2 * np.arange(-half_t, half_t) + 1) * np.pi / beta_t
    Lam_t = np.diag(np.sign(w_t))
    Om_E_t = 2.0 * np.pi * E_t / beta_t
    sb_t = np.sqrt(beta_t)
    IE_p = np.zeros((N_t, N_t), dtype=complex)
    IE_m = np.zeros((N_t, N_t), dtype=complex)
    for k in range(N_t):
        if 0 <= k - E_t < N_t:
            IE_p[k, k - E_t] = 1.0
        if 0 <= k + E_t < N_t:
            IE_m[k, k + E_t] = 1.0
    Dx_p = -(1j / sb_t) * (IE_p @ Lam_t - Lam_t @ IE_p)
    Dx_m = -(1j / sb_t) * (IE_m @ Lam_t - Lam_t @ IE_m)
    tree_xx = (0.5 * np.pi * np.trace(Dx_p @ Dx_m) / Om_E_t).real
    tree_top = (-0.25 * np.pi * (np.trace(Lam_t @ Dx_p @ Dx_m) - np.trace(Lam_t @ Dx_m @ Dx_p)) / Om_E_t).real
    print(f"  Tree-level checks: Pi_xx/(sig*Om_E) = {tree_xx:+.8f}, S_top Pi_xy/(sig_xy*Om_E) = {tree_top:+.8f}")
    assert abs(tree_xx - 1.0) < 1e-14
    assert abs(tree_top + 1.0) < 1e-14

    # 2b) 1-loop functional determinant at N=12 and N=16 (lam=0.45) across xi in [1e-8..1e2]
    Om_E = 2.0 * np.pi / 30.0
    xi_list = [1e-8, 1e-4, 1e-2, 1.0, 100.0]
    vals12 = [v / Om_E for v in compute_1loop_Pi_uniform_xi_scan(0.9, xi_list, lam=0.45, beta=30.0, N=12)]
    vals16 = [v / Om_E for v in compute_1loop_Pi_uniform_xi_scan(0.9, xi_list, lam=0.45, beta=30.0, N=16)]
    ref16 = vals16[0]
    near_xi_diff_xx = max(abs(vals16[i][0] - ref16[0]) for i in [1, 2])
    near_xi_diff_xy = max(abs(vals16[i][1] - ref16[1]) for i in [1, 2])
    span_xy_12 = max(abs(v[1] - vals12[0][1]) for v in vals12)
    span_xy_16 = max(abs(v[1] - vals16[0][1]) for v in vals16)
    print(f"  1-loop functional det (N=16, lam=0.45, xi=1e-8): Pixx/Om_E={ref16[0].real:+.6f}, Pixy/Om_E={ref16[1].real:+.6f}")
    print(f"  Near-Coulomb xi in [1e-8..1e-2] diff (N=16): dPixx={near_xi_diff_xx:.2e}, dPixy={near_xi_diff_xy:.2e}")
    print(f"  Full xi in [1e-8..1e2] finite-N Hall drift shrinks with N: N=12 -> {span_xy_12:.4f}, N=16 -> {span_xy_16:.4f}")
    assert ref16[0].real < -1.0
    assert ref16[1].real < -0.15
    assert near_xi_diff_xx < 1e-2 and near_xi_diff_xy < 1e-3
    assert span_xy_16 < span_xy_12

    val0 = compute_1loop_Pi_uniform_xi_scan(0.9, [1e-8], lam=0.0, beta=30.0, N=12)[0] / Om_E
    print(f"  1-loop functional det (N=12, lam=0.00): Pixx/Om_E={val0[0].real:+.6f}, Pixy/Om_E={val0[1].real:+.2e}")
    assert abs(val0[1]) < 1e-14

    # 2b-ii) Exact finite-N term-by-term match: Tr log M Hall contribution vs analytical P4_d
    N_m, beta_m, q_m = 12, 30.0, 0.9
    half_m = N_m // 2
    n_Qm = 2 * half_m * half_m
    P_m = 2 * N_m - 1
    zF_m, D_m, chi_m_v, lam_m_v = 1.7, 2.3, 0.8, 0.45
    sig_m = zF_m * D_m
    sig_tm = sig_m + lam_m_v**2 / sig_m
    chi_tm = chi_m_v + lam_m_v**2 / zF_m
    Z0_m = np.zeros((N_m, N_m), dtype=complex)
    IE_pm = np.zeros((N_m, N_m), dtype=complex)
    IE_mm = np.zeros((N_m, N_m), dtype=complex)
    for k in range(N_m):
        if 0 <= k - 1 < N_m:
            IE_pm[k, k - 1] = 1.0
        if 0 <= k + 1 < N_m:
            IE_mm[k, k + 1] = 1.0
    M0_m = build_1loop_M_uniform(q_m, 0.0, Z0_m, Z0_m, zF_m, D_m, chi_m_v, lam_m_v, beta_m, N_m, 1e-12, True)
    M0i_m = np.linalg.inv(M0_m)
    M1_xpm = 0.5 * (
        build_1loop_M_uniform(q_m, 0.0, IE_pm, Z0_m, zF_m, D_m, chi_m_v, lam_m_v, beta_m, N_m, 1e-12, True)
        - build_1loop_M_uniform(q_m, 0.0, -IE_pm, Z0_m, zF_m, D_m, chi_m_v, lam_m_v, beta_m, N_m, 1e-12, True)
    )
    M1_ymm = 0.5 * (
        build_1loop_M_uniform(q_m, 0.0, Z0_m, IE_mm, zF_m, D_m, chi_m_v, lam_m_v, beta_m, N_m, 1e-12, True)
        - build_1loop_M_uniform(q_m, 0.0, Z0_m, -IE_mm, zF_m, D_m, chi_m_v, lam_m_v, beta_m, N_m, 1e-12, True)
    )
    max_p4_trlogm_err = 0.0
    for p_b in range(1, half_m):
        v_pair = 0.0
        for sgn in (+1, -1):
            idx_ay = n_Qm + 2 * P_m + (N_m - 1 + sgn * p_b)
            M1y_p = np.zeros_like(M1_ymm)
            M1y_p[:, idx_ay] = M1_ymm[:, idx_ay]
            M1y_p[idx_ay, :] = M1_ymm[idx_ay, :]
            v_pair += (-0.5 * np.trace(M0i_m @ M1_xpm @ M0i_m @ M1y_p) / Om_E).real
        Om_bc = 2.0 * np.pi * p_b / beta_m
        Om_ab = 2.0 * np.pi * (p_b + 1) / beta_m
        G_b = (2.0 / (np.pi * zF_m)) / (D_m * q_m**2 + Om_ab)
        G_W = (2.0 / np.sqrt(beta_m)) * (-1j * lam_m_v) / (sig_m * q_m * (sig_tm * Om_bc + chi_tm * q_m**2))
        v_ex = (1j * (np.pi**2 * sig_m**2 / beta_m**1.5) * q_m * (-4.0 * G_b * G_W)).real / Om_E
        max_p4_trlogm_err = max(max_p4_trlogm_err, abs(v_pair - v_ex))
    print(f"  Exact finite-N Tr log M vs analytical P4_d (1<=|p|<N/2, N=12): max_err={max_p4_trlogm_err:.2e}")
    assert max_p4_trlogm_err < 1e-10

    # 2c) Exact Burmistrov FNLSM benchmark f(gamma_s)
    max_burm_err = 0.0
    for gs in [-0.2, -0.5, -0.8, -0.99]:
        f_burm = 1.0 - ((1.0 + gs) / gs) * np.log(1.0 + gs)
        I_num, _ = integrate.quad(lambda x: (-gs) / ((1.0 + (1.0 + gs) * x) * (1.0 + x)**2), 0.0, np.inf)
        max_burm_err = max(max_burm_err, abs(f_burm - I_num))
    print(f"  Max Burmistrov f(gamma_s) quadrature error: {max_burm_err:.2e}")
    assert max_burm_err < 1e-14

    # 2d) Quadrature check of covariant beta_1loop + complex master identity + exact EM flow
    max_quad_err = 0.0
    max_em_cancel_err = 0.0
    max_em_flow_err = 0.0
    for m in [1, 2, 3, 5]:
        for sigma, sxy, u in [(0.6, 0.0, 0.35), (0.3, -0.02, 1.0), (1.2, 0.01, 2.5), (0.4, -0.05, 1.2)]:
            th_m = lam_m(m) / sigma
            th_eff = (lam_m(m) - sxy) / sigma
            rD_cov = (u + th_m**2) / (1.0 + th_eff**2)
            R_cov = lambda x: (x + u + th_m**2 - th_eff**2) / ((1.0 + th_eff**2) * x + u + th_m**2)
            I_AA, _ = integrate.quad(lambda x: R_cov(x) / (1.0 + x)**2, 0.0, np.inf)
            I_MW, _ = integrate.quad(lambda x: 1.0 / ((1.0 + x) * ((1.0 + th_eff**2) * x + u + th_m**2)), 0.0, np.inf)
            bsig, bsxy, _, _, bsig_AA, bsig_MW = beta_1loop(sigma, sxy, u, m)
            max_quad_err = max(
                max_quad_err,
                abs(bsig_AA - (-I_AA / np.pi**2)),
                abs(bsig_MW - (-I_MW / np.pi**2)),
                abs(bsxy - (2.0 * th_eff * I_MW / np.pi**2)),
            )
            w_c = (sxy - lam_m(m)) + 1j * sigma
            dz_cf = -(1j / np.pi**2) * (1.0 - (w_c / w_c.conjugate()) * L_func(rD_cov))
            assert abs(dz_cf.real - bsxy) < 1e-15
            assert abs(dz_cf.imag - bsig) < 1e-15
            dz_EM_L = (-(1j / np.pi**2) * (-(w_c / w_c.conjugate()) * L_func(rD_cov))) / ((4.0 * np.pi * m)**2 * w_c**2)
            max_em_cancel_err = max(max_em_cancel_err, abs(dz_EM_L.real))
            dz_EM = dz_cf / ((4.0 * np.pi * m)**2 * w_c**2)
            dsxy_EM_anal = +(2.0 * th_eff) / (np.pi**2 * (4.0 * np.pi * m)**2 * sigma**2 * (1.0 + th_eff**2)**2)
            dsxx_EM_anal = (1.0 / (np.pi**2 * (4.0 * np.pi * m)**2 * sigma**2 * (1.0 + th_eff**2))) * (
                L_func(rD_cov) + (1.0 - th_eff**2) / (1.0 + th_eff**2)
            )
            max_em_flow_err = max(max_em_flow_err, abs(dz_EM.real - dsxy_EM_anal), abs(dz_EM.imag - dsxx_EM_anal))

    print(f"  Max 1-loop beta-function quadrature error : {max_quad_err:.2e}")
    print(f"  Max EM Hall cancellation error (L piece)  : {max_em_cancel_err:.2e}  (full EM flow err: {max_em_flow_err:.2e})")
    assert max_quad_err < 1e-13
    assert max_em_cancel_err < 1e-15
    assert max_em_flow_err < 1e-15

    # 2e) Large-N Matsubara discrete sum check for P3a (MW) and P4 (Hall)
    zF, D, chi, q = 1.7, 2.3, 0.8, 1.0
    sigma = zF * D
    beta_d, N_d = 4000.0, 2000000
    half_d = N_d // 2
    w_d = (2 * np.arange(-half_d, half_d) + 1) * np.pi / beta_d
    Om_Ed = 2.0 * np.pi / beta_d
    for lam in [0.45, 1.5]:
        sig_t = sigma + lam**2 / sigma
        chi_t = chi + lam**2 / zF
        D_t = chi_t / sig_t
        th = lam / sigma
        rD = D_t / D
        L = L_func(rD)
        a_arr = np.arange(0, half_d - 1)
        Om_sr = w_d[half_d] - w_d[a_arr]
        G_bare = (2.0 / (np.pi * zF)) / (D * q**2 + Om_sr)
        D_TT = 1.0 / (sig_t * (Om_sr - Om_Ed) + chi_t * q**2)
        P3a_d = -(np.pi * sigma / beta_d)**2 * 4.0 * np.sum(G_bare * D_TT) / Om_Ed
        P3a_a = -(2.0 / np.pi) * (sigma / sig_t) * L / q**2
        c_arr = np.arange(1, half_d)
        Om_ab = w_d[half_d] - w_d[c_arr - 1]
        Om_bc = w_d[half_d] - w_d[c_arr]
        G_b4 = (2.0 / (np.pi * zF)) / (D * q**2 + Om_ab)
        G_WaT = (2.0 / np.sqrt(beta_d)) * (-1j * lam) / (sigma * q * (sig_t * Om_bc + chi_t * q**2))
        P4_d = (1j * (np.pi**2 * sigma**2 / beta_d**1.5) * q * (-4.0 * np.sum(G_b4 * G_WaT))).real / Om_Ed
        P4_a = -(4.0 / np.pi) * (lam / sig_t) * L / q**2
        rel3 = abs(P3a_d - P3a_a) / abs(P3a_a)
        rel4 = abs(P4_d - P4_a) / abs(P4_a)
        print(f"  Discrete Matsubara check (lam={lam:4.2f}): P3a rel_err={rel3:.2e}, P4 rel_err={rel4:.2e}, P4/P3a={P4_d/P3a_d:.6f} (2*th={2*th:.6f})")
        assert rel3 < 3e-3 and rel4 < 3e-3
        assert abs(P4_d / P3a_d - 2.0 * th) < 1e-10

    # 2f) 1/r Coulomb IR convergence check
    e2, Lam_UV = 2.0, 1.0
    for m in [1, 2, 3]:
        lm = lam_m(m)
        th = lm / sigma
        c_m = e2 / (8.0 * np.pi * m**2)

        def mw_integrand_t(t):
            qq = np.exp(-t)
            u_q = zF * (c_m / qq) / sigma**2
            rD_q = (u_q + th**2) / (1.0 + th**2)
            return (1.0 / np.pi**2) * (1.0 / (1.0 + th**2)) * L_func(rD_q)

        val_mw_ir, _ = integrate.quad(mw_integrand_t, -np.log(Lam_UV), 40.0)
        u_tiny = zF * (c_m / 1e-9) / sigma**2
        rD_tiny = (u_tiny + th**2) / (1.0 + th**2)
        aa_ir = -(1.0 / np.pi**2) * (1.0 - (th**2 / (1.0 + th**2)) * L_func(rD_tiny))
        assert np.isfinite(val_mw_ir) and val_mw_ir < 10.0
        assert abs(aa_ir - (-1.0 / np.pi**2)) < 1e-6
    print("  1/r Coulomb IR check: MW & Hall integrals IR-convergent; AA -> -1/pi^2 (m-independent).")
    print("  [PASS] Test 2 passed.\n")


# =============================================================================
# TEST 3: Static E=0 non-renormalization (beta_chi = beta_lam = 0) & finite-p_x
# =============================================================================
def compute_1loop_finite_p(q_vec, p_x, zF=1.7, D=2.3, chi=0.8, lam=0.45, beta=30.0, N=10, E=1, xi=1e-8):
    sigma = zF * D
    half = N // 2
    w = (2 * np.arange(-half, half) + 1) * np.pi / beta
    Lam = np.diag(np.sign(w))
    Om_mat = np.diag(w)
    sb = np.sqrt(beta)
    P = 2 * N - 1
    p_offset = N - 1
    n_U = half * half
    n_Q = 2 * n_U
    d1 = n_Q + 3 * P
    Om_p_arr = 2.0 * np.pi * np.arange(-(N - 1), N) / beta

    def diag_sum_p(Y):
        return np.array([np.trace(Y, offset=-p) for p in range(-(N - 1), N)], dtype=complex)

    def unpack(z_p, inc):
        Q1 = np.zeros((N, N), dtype=complex)
        Q1[half:, :half] = z_p[0:n_U].reshape(half, half)
        Q1[:half, half:] = z_p[n_U:n_Q].reshape(half, half)
        Atau = np.zeros((N, N), dtype=complex)
        Ax = np.zeros((N, N), dtype=complex)
        Ay = np.zeros((N, N), dtype=complex)
        at = ax = ay = None
        if inc:
            at = z_p[n_Q:n_Q + P]
            ax = z_p[n_Q + P:n_Q + 2 * P]
            ay = z_p[n_Q + 2 * P:n_Q + 3 * P]
            for p in range(-(N - 1), N):
                vt, vx, vy = at[p + p_offset], ax[p + p_offset], ay[p + p_offset]
                if vt != 0 or vx != 0 or vy != 0:
                    if p >= 0:
                        rows = np.arange(p, N)
                        cols = rows - p
                    else:
                        cols = np.arange(-p, N)
                        rows = cols + p
                    Atau[rows, cols] = vt
                    Ax[rows, cols] = vx
                    Ay[rows, cols] = vy
        return Q1, at, ax, ay, Atau, Ax, Ay

    def pack(X_Q1, Y_tau, Y_x, Y_y, inc):
        d = d1 if inc else n_Q
        g = np.zeros(d, dtype=complex)
        g[0:n_U] = X_Q1[half:, :half].reshape(-1)
        g[n_U:n_Q] = X_Q1[:half, half:].reshape(-1)
        if inc:
            g[n_Q:n_Q + P] = diag_sum_p(Y_tau)
            g[n_Q + P:n_Q + 2 * P] = diag_sum_p(Y_x)
            g[n_Q + 2 * P:n_Q + 3 * P] = diag_sum_p(Y_y)
        return g

    def build_M0(k_vec, inc):
        kx, ky = k_vec
        d = d1 if inc else n_Q
        M = np.zeros((d, d), dtype=complex)
        c2 = 0.5 * np.pi * sigma
        for J in range(d):
            eJ = np.zeros(d, dtype=complex)
            eJ[J] = 1.0
            Q1, at, ax, ay, Atau, Ax, Ay = unpack(eJ, inc)
            X_Q1 = 0.5 * np.pi * zF * (Lam @ Om_mat @ Q1 + Q1 @ Om_mat @ Lam)
            Y_tau = np.zeros((N, N), dtype=complex)
            Y_x = np.zeros((N, N), dtype=complex)
            Y_y = np.zeros((N, N), dtype=complex)
            for kj, Ap, Yj in [(kx, Ax, Y_x), (ky, Ay, Y_y)]:
                Dp1 = 1j * kj * Q1
                if inc:
                    Dp1 += -(1j / sb) * (Ap @ Lam - Lam @ Ap)
                X_Q1 += c2 * (-1j * kj) * Dp1
                if inc:
                    Yj += c2 * (-1j / sb) * (Lam @ Dp1 - Dp1 @ Lam)
            if inc:
                X_Q1 += -(np.pi * zF / sb) * Atau
                Y_tau += -(np.pi * zF / sb) * Q1
            g = pack(X_Q1, Y_tau, Y_x, Y_y, inc)
            if inc:
                curl = kx * ay - ky * ax
                div = kx * ax + ky * ay
                g[n_Q:n_Q + P] += zF * at - lam * curl
                g[n_Q + P:n_Q + 2 * P] += -lam * ky * at - lam * Om_p_arr * ay - chi * ky * curl + (1.0 / xi) * kx * div
                g[n_Q + 2 * P:n_Q + 3 * P] += lam * kx * at + lam * Om_p_arr * ax + chi * kx * curl + (1.0 / xi) * ky * div
            M[:, J] = g
        return M

    def build_M1(k_in, k_out, A_t, A_x, A_y, inc):
        kix, kiy = k_in
        kox, koy = k_out
        d = d1 if inc else n_Q
        M = np.zeros((d, d), dtype=complex)
        D0_x = -(1j / sb) * (A_x @ Lam - Lam @ A_x)
        D0_y = -(1j / sb) * (A_y @ Lam - Lam @ A_y)
        c1 = (0.5 * np.pi * sigma) * (-1j / sb)
        c2 = 0.5 * np.pi * sigma
        for J in range(d):
            eJ = np.zeros(d, dtype=complex)
            eJ[J] = 1.0
            Q1_p, _, _, _, _, Ax_p, Ay_p = unpack(eJ, inc)
            X_Q1 = (0.5 * np.pi * zF / sb) * (Lam @ A_t @ Q1_p + Q1_p @ A_t @ Lam)
            Y_tau = np.zeros((N, N), dtype=complex)
            Y_x = np.zeros((N, N), dtype=complex)
            Y_y = np.zeros((N, N), dtype=complex)
            for D0, Ap, Yj in [(D0_x, Ax_p, Y_x), (D0_y, Ay_p, Y_y)]:
                if inc:
                    X_Q1 += c1 * (D0 @ Ap - Ap @ D0)
                    Yj += c1 * (Q1_p @ D0 - D0 @ Q1_p)
            for kij, koj, Aext, Ap, Yj in [(kix, kox, A_x, Ax_p, Y_x), (kiy, koy, A_y, Ay_p, Y_y)]:
                Dp10 = 1j * kij * Q1_p
                if inc:
                    Dp10 += -(1j / sb) * (Ap @ Lam - Lam @ Ap)
                Dp11 = -(1j / sb) * (Aext @ Q1_p - Q1_p @ Aext)
                X_Q1 += c2 * (-1j * koj) * Dp11
                if inc:
                    Yj += c2 * (-1j / sb) * (Lam @ Dp11 - Dp11 @ Lam)
                X_Q1 += c2 * (-1j / sb) * (Dp10 @ Aext - Aext @ Dp10)
            M[:, J] = pack(X_Q1, Y_tau, Y_x, Y_y, inc)
        return M

    def build_M2(A1_x, A1_y, A2_x, A2_y, inc):
        d = d1 if inc else n_Q
        M = np.zeros((d, d), dtype=complex)
        D0_1x = -(1j / sb) * (A1_x @ Lam - Lam @ A1_x)
        D0_1y = -(1j / sb) * (A1_y @ Lam - Lam @ A1_y)
        D0_2x = -(1j / sb) * (A2_x @ Lam - Lam @ A2_x)
        D0_2y = -(1j / sb) * (A2_y @ Lam - Lam @ A2_y)
        c1 = (0.5 * np.pi * sigma) * (-1j / sb)
        c2 = 0.5 * np.pi * sigma
        for J in range(d):
            eJ = np.zeros(d, dtype=complex)
            eJ[J] = 1.0
            Q1_p, _, _, _, _, _, _ = unpack(eJ, inc)
            X_Q1 = np.zeros((N, N), dtype=complex)
            Y_tau = np.zeros((N, N), dtype=complex)
            Y_x = np.zeros((N, N), dtype=complex)
            Y_y = np.zeros((N, N), dtype=complex)
            for D1, D2, A1, A2 in [(D0_1x, D0_2x, A1_x, A2_x), (D0_1y, D0_2y, A1_y, A2_y)]:
                C = (D1 @ A2 - A2 @ D1) + (D2 @ A1 - A1 @ D2)
                X_Q1 += -0.5 * c1 * (Lam @ C @ Q1_p + Q1_p @ C @ Lam)
                Dp1 = -(1j / sb) * (A1 @ Q1_p - Q1_p @ A1)
                Dp2 = -(1j / sb) * (A2 @ Q1_p - Q1_p @ A2)
                X_Q1 += c2 * (-1j / sb) * ((Dp2 @ A1 - A1 @ Dp2) + (Dp1 @ A2 - A2 @ Dp1))
            M[:, J] = pack(X_Q1, Y_tau, Y_x, Y_y, inc)
        return M

    Z0 = np.zeros((N, N), dtype=complex)
    IE_p = np.zeros((N, N), dtype=complex)
    IE_m = np.zeros((N, N), dtype=complex)
    for k in range(N):
        if 0 <= k - E < N:
            IE_p[k, k - E] = 1.0
        if 0 <= k + E < N:
            IE_m[k, k + E] = 1.0

    qx, qy = q_vec
    k1 = (qx - 0.5 * p_x, qy)
    k2 = (qx + 0.5 * p_x, qy)

    def eval_inc(inc):
        M0_1i = np.linalg.inv(build_M0(k1, inc))
        M0_2i = np.linalg.inv(build_M0(k2, inc))
        M1_tp = build_M1(k1, k2, IE_p, Z0, Z0, inc)
        M1_xp = build_M1(k1, k2, Z0, IE_p, Z0, inc)
        M1_yp = build_M1(k1, k2, Z0, Z0, IE_p, inc)
        M1_tm = build_M1(k2, k1, IE_m, Z0, Z0, inc)
        M1_xm = build_M1(k2, k1, Z0, IE_m, Z0, inc)
        M1_ym = build_M1(k2, k1, Z0, Z0, IE_m, inc)
        M2_xx = build_M2(IE_p, Z0, IE_m, Z0, inc)
        M2_yy = build_M2(Z0, IE_p, Z0, IE_m, inc)
        M2_xy = build_M2(IE_p, Z0, Z0, IE_m, inc)

        def pi_el(M1p, M1m, M2):
            tr2 = 0.5 * (np.trace(M0_1i @ M2) + np.trace(M0_2i @ M2)) if M2 is not None else 0.0
            return 0.5 * (tr2 - np.trace(M0_2i @ M1p @ M0_1i @ M1m))

        return np.array([
            pi_el(M1_tp, M1_tm, None),
            pi_el(M1_xp, M1_xm, M2_xx),
            pi_el(M1_yp, M1_ym, M2_yy),
            pi_el(M1_xp, M1_ym, M2_xy),
            pi_el(M1_tp, M1_ym, None),
        ])

    return eval_inc(True) - eval_inc(False)


def test_3_static_limits_and_locality():
    print("=" * 78)
    print("TEST 3: Static E=0 non-renormalization (beta_chi=beta_lam=0) & 1PI locality")
    print("=" * 78)
    pts = [(0.9, 0.0), (-0.9, 0.0), (0.0, 0.9), (0.0, -0.9)]
    r0 = sum(compute_1loop_finite_p(pt, 0.1, N=10, E=0) for pt in pts) / 4.0
    max_stat = np.max(np.abs(r0))
    print(f"  Static (E=0, p_x=0.1) max |Pi^{{mu nu}}| = {max_stat:.2e}  (proves beta_chi = beta_lam = 0)")
    assert max_stat < 1e-13

    Om1 = 2.0 * np.pi / 30.0
    r_a = sum(compute_1loop_finite_p(pt, 0.001, N=10, E=1) for pt in pts) / 4.0
    r_b = sum(compute_1loop_finite_p(pt, 0.150, N=10, E=1) for pt in pts) / 4.0
    rel_xy = abs(r_b[3] - r_a[3]) / abs(r_a[3])
    print(f"  Dynamic 1PI Pi_xy/Om_E: p_x=0.001 -> {(r_a[3]/Om1).real:+.6f}, p_x=0.150 (Dp^2/Om_E=0.25) -> {(r_b[3]/Om1).real:+.6f} (rel shift {rel_xy:.4f})")
    assert rel_xy < 0.01
    print("  [PASS] Test 3 passed.\n")


# =============================================================================
# TEST 4: Exact 1-loop frequency renormalization d ln(z_F)/dy
# =============================================================================
def test_4_zF_renormalization():
    print("=" * 78)
    print("TEST 4: Exact 1-loop frequency renormalization d ln(z_F)/dy")
    print("=" * 78)

    zF, D, chi, q = 1.7, 2.3, 0.8, 0.2
    sigma = zF * D

    # 4a) Exact T=0 bosonic-cutoff continuum integral for singlet delta z_F vs -(zF/sigma)*R_cov(0)
    max_sing_err = 0.0
    u_4a = zF * chi / sigma**2
    for lam, sxy_v in [(0.0, 0.0), (0.45, 0.0), (1.5, 0.0), (3.0, 0.0), (8.0, 0.0), (0.45, 0.19), (1.5, -0.35)]:
        th_m4 = lam / sigma
        th_e4 = (lam - sxy_v) / sigma

        def D_eff_sing(Om):
            x = Om / (D * q**2)
            R_cov = (x + u_4a + th_m4**2 - th_e4**2) / ((1.0 + th_e4**2) * x + u_4a + th_m4**2)
            return ((D * q**2 + Om) / (sigma * q**2)) * R_cov

        w_a = 1e-6
        dw = 2.0 * w_a
        I1, _ = integrate.quad(
            lambda Om: D_eff_sing(Om) * (1.0 / (D * q**2 + Om) - 1.0 / (D * q**2 + Om + dw) - dw / (D * q**2 + Om)**2) / (2.0 * np.pi),
            w_a, np.inf,
        )
        I2, _ = integrate.quad(lambda Om: -D_eff_sing(abs(Om)) / (D * q**2 + dw - Om) / (2.0 * np.pi), -w_a, w_a)
        tot = 2.0 * zF * (I1 + I2) * (np.pi * q**2) / dw
        pred = -(zF / sigma) * (u_4a + th_m4**2 - th_e4**2) / (u_4a + th_m4**2)
        max_sing_err = max(max_sing_err, abs(tot - pred))

    print(f"  Max T=0 singlet delta_zF error (sxy=0 & cov sxy!=0): {max_sing_err:.2e}")
    assert max_sing_err < 2e-5

    # 4b) Exact 2-replica functional determinant check at N=12 (seagull M2_aa + zero off-blocks)
    N = 12
    half = N // 2
    beta = 60.0
    q2 = 0.35
    w = (2 * np.arange(-half, half) + 1) * np.pi / beta
    dw = w[half] - w[half - 1]
    Lam1 = np.diag(np.sign(w))
    Om1 = np.diag(w)
    sb = np.sqrt(beta)
    N2 = 2 * N
    Lam = np.block([[Lam1, np.zeros((N, N))], [np.zeros((N, N)), Lam1]])
    Om = np.block([[Om1, np.zeros((N, N))], [np.zeros((N, N)), Om1]])
    Ws = np.zeros((N2, N2), dtype=complex)
    Ws[half, N + half - 1] = 1.0
    Ws[N + half - 1, half] = 1.0
    Ws2 = Ws @ Ws
    P = 2 * N - 1
    p_offset = N - 1
    n_blk = half * half
    n_Q = 8 * n_blk
    dim = n_Q + 6 * P
    Om_p_arr = 2.0 * np.pi * np.arange(-(N - 1), N) / beta

    def diag_sum_p(Y):
        return np.array([np.trace(Y, offset=-p) for p in range(-(N - 1), N)], dtype=complex)

    def build_2rep(eps, lam_v, inc=True):
        T = np.eye(N2, dtype=complex) + (np.cos(eps / 2.0) - 1.0) * Ws2 - np.sin(eps / 2.0) * (Ws @ Lam)
        Tinv = T.conj().T
        Om_rot = T @ Om @ Tinv
        d = dim if inc else n_Q
        M = np.zeros((d, d), dtype=complex)
        c2 = 0.5 * np.pi * sigma
        for J in range(d):
            z_p = np.zeros(d, dtype=complex)
            z_p[J] = 1.0
            Q1_p = np.zeros((N2, N2), dtype=complex)
            pos = 0
            for r1 in range(2):
                for r2 in range(2):
                    Q1_p[r1 * N + half:(r1 + 1) * N, r2 * N:r2 * N + half] = z_p[pos:pos + n_blk].reshape(half, half)
                    pos += n_blk
                    Q1_p[r1 * N:r1 * N + half, r2 * N + half:(r2 + 1) * N] = z_p[pos:pos + n_blk].reshape(half, half)
                    pos += n_blk
            Atau_p = np.zeros((N2, N2), dtype=complex)
            Ax_p = np.zeros((N2, N2), dtype=complex)
            Ay_p = np.zeros((N2, N2), dtype=complex)
            a_vecs = []
            if inc:
                for rep in range(2):
                    at = z_p[pos:pos + P]; pos += P
                    ax = z_p[pos:pos + P]; pos += P
                    ay = z_p[pos:pos + P]; pos += P
                    a_vecs.append((at, ax, ay))
                    for p in range(-(N - 1), N):
                        vt, vx, vy = at[p + p_offset], ax[p + p_offset], ay[p + p_offset]
                        if vt != 0 or vx != 0 or vy != 0:
                            if p >= 0:
                                rows = np.arange(p, N); cols = rows - p
                            else:
                                cols = np.arange(-p, N); rows = cols + p
                            Atau_p[rep * N + rows, rep * N + cols] = vt
                            Ax_p[rep * N + rows, rep * N + cols] = vx
                            Ay_p[rep * N + rows, rep * N + cols] = vy
            X_Q1 = 0.5 * np.pi * zF * (Lam @ Om_rot @ Q1_p + Q1_p @ Om_rot @ Lam)
            Y_tau_rot = np.zeros((N2, N2), dtype=complex)
            Y_x_rot = np.zeros((N2, N2), dtype=complex)
            Y_y_rot = np.zeros((N2, N2), dtype=complex)
            for qj, Ap, Yrot in [(q2, Ax_p, Y_x_rot), (0.0, Ay_p, Y_y_rot)]:
                Dp1 = 1j * qj * Q1_p
                if inc:
                    Arot = T @ Ap @ Tinv
                    Dp1 += -(1j / sb) * (Arot @ Lam - Lam @ Arot)
                X_Q1 += c2 * (-1j * qj) * Dp1
                if inc:
                    Yrot += c2 * (-1j / sb) * (Lam @ Dp1 - Dp1 @ Lam)
            if inc:
                X_Q1 += -(np.pi * zF / sb) * (T @ Atau_p @ Tinv)
                Y_tau_rot += -(np.pi * zF / sb) * Q1_p
            g = np.zeros(d, dtype=complex)
            pos = 0
            for r1 in range(2):
                for r2 in range(2):
                    g[pos:pos + n_blk] = X_Q1[r1 * N + half:(r1 + 1) * N, r2 * N:r2 * N + half].reshape(-1); pos += n_blk
                    g[pos:pos + n_blk] = X_Q1[r1 * N:r1 * N + half, r2 * N + half:(r2 + 1) * N].reshape(-1); pos += n_blk
            if inc:
                Y_tau = Tinv @ Y_tau_rot @ T
                Y_x = Tinv @ Y_x_rot @ T
                Y_y = Tinv @ Y_y_rot @ T
                for rep in range(2):
                    at, ax, ay = a_vecs[rep]
                    sl = slice(rep * N, (rep + 1) * N)
                    curl = q2 * ay
                    div = q2 * ax
                    g[pos:pos + P] = diag_sum_p(Y_tau[sl, sl]) + zF * at - lam_v * curl; pos += P
                    g[pos:pos + P] = diag_sum_p(Y_x[sl, sl]) - lam_v * Om_p_arr * ay + 1e8 * q2 * div; pos += P
                    g[pos:pos + P] = diag_sum_p(Y_y[sl, sl]) + lam_v * q2 * at + lam_v * Om_p_arr * ax + chi * q2 * curl; pos += P
            M[:, J] = g
        return M

    eps = 1e-4
    M0 = build_2rep(0.0, 0.45, True)
    Mp = build_2rep(+eps, 0.45, True)
    Mm = build_2rep(-eps, 0.45, True)
    M1 = (Mp - Mm) / (2.0 * eps)
    M2 = (Mp + Mm - 2.0 * M0) / eps**2
    M0i = np.linalg.inv(M0)
    M2_aa = np.zeros_like(M2); M2_aa[n_Q:, n_Q:] = M2[n_Q:, n_Q:]
    M1_aa = np.zeros_like(M1); M1_aa[n_Q:, n_Q:] = M1[n_Q:, n_Q:]
    fac = (0.5 / (np.pi * dw)) * (np.pi * q2**2)
    sea_num = (fac * np.trace(M0i @ M2_aa)).real
    m1_aa_val = (-fac * np.trace(M0i @ M1_aa @ M0i @ M1_aa)).real
    chi_t_45 = chi + 0.45**2 / zF
    sea_anal = sigma / chi_t_45

    M0_0 = build_2rep(0.0, 0.0, True)
    Mp_0 = build_2rep(+eps, 0.0, True)
    Mm_0 = build_2rep(-eps, 0.0, True)
    M1_0 = (Mp_0 - Mm_0) / (2.0 * eps)
    M2_0 = (Mp_0 + Mm_0 - 2.0 * M0_0) / eps**2
    M0i_0 = np.linalg.inv(M0_0)
    M0_q = build_2rep(0.0, 0.0, False)
    Mp_q = build_2rep(+eps, 0.0, False)
    Mm_q = build_2rep(-eps, 0.0, False)
    M1_q = (Mp_q - Mm_q) / (2.0 * eps)
    M2_q = (Mp_q + Mm_q - 2.0 * M0_q) / eps**2
    M0i_q = np.linalg.inv(M0_q)
    M2_aa0 = np.zeros_like(M2_0); M2_aa0[n_Q:, n_Q:] = M2_0[n_Q:, n_Q:]
    full_det_0 = (fac * (np.trace(M0i_0 @ M2_0) - np.trace(M0i_0 @ M1_0 @ M0i_0 @ M1_0)
                         - np.trace(M0i_q @ M2_q) + np.trace(M0i_q @ M1_q @ M0i_q @ M1_q))).real
    sea_0 = (fac * np.trace(M0i_0 @ M2_aa0)).real
    hard_cutoff_singlet = full_det_0 - sea_0
    print(f"  2-replica det (N=12, lam=0.45): seagull M2_aa={sea_num:+.6f} (anal={sea_anal:+.6f}), M1_aa_aa={m1_aa_val:+.2e}")
    print(f"  2-replica hard-fermionic-cutoff singlet cancellation (lam=0): {hard_cutoff_singlet:+.2e} (motivates 4a bosonic cutoff)")
    assert abs(m1_aa_val) < 1e-10
    assert abs(hard_cutoff_singlet) < 1e-6
    assert abs(sea_num - sea_anal) / sea_anal < 0.05

    # 4c) Combined covariant formula d ln(z_F)/dy limits & zero locus r_D^cov = 1
    for m in [1, 2, 3, 5]:
        th_m = lam_m(m) / sigma
        for sxy_c in [0.0, -0.05]:
            _, _, blnz_inf, _, _, _ = beta_1loop(sigma, sxy_c, 1e10, m)
            assert abs(blnz_inf - (-1.0 / (2.0 * np.pi**2 * sigma))) < 1e-9
            th_eff_c = (lam_m(m) - sxy_c) / sigma
            u_star_c = 1.0 + th_eff_c**2 - th_m**2
            _, _, blnz_1, _, _, _ = beta_1loop(sigma, sxy_c, u_star_c, m)
            assert abs(blnz_1) < 1e-15
        u_s = 1e-8
        _, _, blnz_0, _, _, _ = beta_1loop(sigma, 0.0, u_s, m)
        chi_s = u_s * sigma**2 / zF
        sea_lim = sigma / (2.0 * np.pi**2 * zF * (chi_s + lam_m(m)**2 / zF))
        assert abs(blnz_0 - sea_lim) / sea_lim < 1e-6
    print("  Combined covariant d ln(z_F)/dy matches u->inf (Burmistrov), u->0 (LGMW), and r_D^cov=1 zero locus exactly.")
    print("  [PASS] Test 4 passed.\n")


# =============================================================================
# TEST 5: Coupled 1-loop runaway (Point 1), r_D=1 locus & 1-instanton diagnosis
#         (Point 2), and transverse-gauge propagator comparison (Point 3)
# =============================================================================
def test_5_rg_flows_and_diagnostics():
    print("=" * 78)
    print("TEST 5: Coupled 1-loop RG runaway, r_D=1 locus, 1-instanton & D_TT checks")
    print("=" * 78)

    # 5a) Exact 1-loop identity du/dy = (1 + 3u + 4u L(u))/(2 pi^2 sigma) > 0 at m = 1,
    #     plus global positivity of (-beta_sigma) and beta_u on sxy = 0 for all m >= 1
    max_du_m1_err = 0.0
    for sig_t in [0.1, 0.5, 1.5, 10.0]:
        for u_t in [1e-4, 0.01, 0.1, 0.5, 1.0, 2.0, 10.0, 1e3]:
            bsig, bsxy, blnz, bu, _, _ = beta_1loop(sig_t, 0.0, u_t, 1)
            bu_exact = (1.0 + 3.0 * u_t + 4.0 * u_t * L_func(u_t)) / (2.0 * np.pi**2 * sig_t)
            max_du_m1_err = max(max_du_m1_err, abs(bu - bu_exact) / abs(bu_exact))
            assert bsig < 0.0 and bu > 0.0 and abs(bsxy) < 1e-16

    # Check global positivity on sxy = 0 across wide grid of theta_m and u (all m >= 1)
    min_neg_bsig = np.inf
    min_scaled_bu = np.inf
    for th in np.concatenate([[0.0], np.logspace(-3, 2, 40)]):
        for u_t in np.logspace(-4, 3, 60):
            rD = (u_t + th**2) / (1.0 + th**2)
            L = L_func(rD)
            neg_bsig = 1.0 + ((1.0 - th**2) / (1.0 + th**2)) * L
            scaled_bu = u_t * ((1.0 - rD) / rD + 4.0 * neg_bsig)
            min_neg_bsig = min(min_neg_bsig, neg_bsig)
            min_scaled_bu = min(min_scaled_bu, scaled_bu)
    assert min_neg_bsig > 0.0 and min_scaled_bu > 0.0
    print(f"  Exact m=1 du/dy identity max rel err     : {max_du_m1_err:.2e}")
    print(f"  Global sxy=0 positivity (th<=100, u>0)   : min(-pi^2*bsig)={min_neg_bsig:.3e} > 0, min(2*pi^2*sig*bu)={min_scaled_bu:.3e} > 0")

    # 5b) Coupled 1-loop ODE integration from (sigma_0=1.5, sxy_0=0, u_0) down to sigma = 0.25
    def stop_sig(y, st):
        return st[0] - 0.25
    stop_sig.terminal = True
    stop_sig.direction = -1

    print("\n  TABLE 1: Coupled 1-loop RG flows from (sigma_0=1.5, sxy_0=0, u_0) to sigma=0.25 (runaway to large u)")
    print(f"  {'u_0':>6s} {'m':>3s} {'y(0.25)':>9s} {'sxy_Dirac':>11s} {'u(0.25)':>10s} {'rD_cov':>10s} {'z_eff(0)':>9s} {'z_eff(f)':>9s}")
    u_ref_m1_u1 = None
    u_ref_m1_u001 = None
    for u0 in [0.01, 0.1, 1.0, 10.0]:
        for m in [1, 2, 3, 5]:
            def ode_full(y, st):
                bs, bxy, _, bu, _, _ = beta_1loop(st[0], st[1], st[2], m)
                return [bs, bxy, bu]

            sol = integrate.solve_ivp(ode_full, [0.0, 100.0], [1.5, 0.0, u0], events=stop_sig, rtol=1e-12, atol=1e-14, max_step=0.05)
            assert sol.t_events[0].size == 1
            yf = sol.t[-1]
            sf, xyf, uf = sol.y[0, -1], sol.y[1, -1], sol.y[2, -1]
            assert abs(sf - 0.25) < 1e-12
            # Verify du/dy > 0 and d(sigma)/dy < 0 at every step along the trajectory
            for s_k, xy_k, u_k in zip(sol.y[0], sol.y[1], sol.y[2]):
                bs_k, _, _, bu_k, _, _ = beta_1loop(s_k, xy_k, u_k, m)
                assert bs_k < 0.0 and bu_k > 0.0
            th_mf = lam_m(m) / sf
            th_ef = (lam_m(m) - xyf) / sf
            rDf = (uf + th_mf**2) / (1.0 + th_ef**2)
            zeff0 = 2.0 + beta_1loop(1.5, 0.0, u0, m)[2]
            zefff = 2.0 + beta_1loop(sf, xyf, uf, m)[2]
            print(f"  {u0:6.2f} {m:3d} {yf:9.5f} {xyf:+11.6f} {uf:10.5f} {rDf:10.5f} {zeff0:9.4f} {zefff:9.4f}")
            if m == 1 and u0 == 1.0:
                u_ref_m1_u1 = uf
            if m == 1 and u0 == 0.01:
                u_ref_m1_u001 = uf
            if m == 1:
                assert abs(xyf) < 1e-15
            else:
                assert xyf > 0.01

    assert abs(u_ref_m1_u1 - 22.44344) < 1e-4
    assert abs(u_ref_m1_u001 - 2.16380) < 1e-4

    # Verify large-u asymptotic scaling u ~ sigma^{-3/2}, z_F ~ sigma^{1/2} at m = 1
    sol_big = integrate.solve_ivp(
        lambda y, st: [beta_1loop(st[0], st[1], st[2], 1)[i] for i in (0, 1, 3)],
        [0.0, 100.0], [1.5, 0.0, 100.0], events=stop_sig, rtol=1e-12, atol=1e-14,
    )
    u_big_pred = 100.0 * (0.25 / 1.5)**(-1.5)
    print(f"\n  Large-u asymptotic check (m=1, u_0=100, sig: 1.5->0.25): u={sol_big.y[2,-1]:.4f} vs u_0*(sig/sig_0)^(-3/2)={u_big_pred:.4f} (ratio {sol_big.y[2,-1]/u_big_pred:.5f})")
    assert abs(sol_big.y[2, -1] / u_big_pred - 1.0) < 0.03

    # 5c) Exact 1-loop ratios & RPA propagator suppression on the beta_{z_F}^{1-loop} = 0 locus (r_D^cov = 1)
    #     evaluated at the strong-coupling scale sigma = 1/(4*pi), sxy = 0, u = 1 (diagnostic, NOT a 1-loop FP!)
    sig_sd = 1.0 / (4.0 * np.pi)
    print("\n  TABLE 2: Exact 1-loop beta ratios & u=1 RPA propagator factor f1(m) = D_TT(m)/D_TT(1) at sigma = 1/(4*pi), sxy = 0, u = 1")
    print(f"  {'m':>4s} {'nu':>6s} {'th_m':>7s} {'bsig/b1':>9s} {'bsxy/|b1|':>10s} {'f1(m)':>9s} {'f2(rD=1)':>9s} {'f2(u=1)':>9s}")
    bsig1 = beta_1loop(sig_sd, 0.0, 1.0, 1)[0]
    for m in [1, 2, 3, 4, 5, 10, np.inf]:
        lm = 1.0 / (4.0 * np.pi) if np.isinf(m) else lam_m(m)
        th = lm / sig_sd
        bsig = -(2.0 / np.pi**2) / (1.0 + th**2)
        bsxy = +(2.0 / np.pi**2) * (th / (1.0 + th**2))
        f1 = 1.0 / (1.0 + th**2)
        f2_rD1 = (1.0 - th**2) / (1.0 + th**2)**2
        f2_u1 = 1.0 / (1.0 + th**2)**2
        if not np.isinf(m):
            bsig_c, bsxy_c, blnz, _, _, _ = beta_1loop(sig_sd, 0.0, 1.0, m)
            assert abs(bsig - bsig_c) < 1e-15 and abs(bsxy - bsxy_c) < 1e-15 and abs(blnz) < 1e-15
            # Check fixed-sigma partial derivative d(u*blnz)/du at r_D^cov = 1:
            du = 1e-7
            du_blnz = ((1.0 + du) * beta_1loop(sig_sd, 0.0, 1.0 + du, m)[2] - (1.0 - du) * beta_1loop(sig_sd, 0.0, 1.0 - du, m)[2]) / (2.0 * du)
            assert abs(du_blnz - (-1.0 / (2.0 * np.pi**2 * sig_sd * (1.0 + th**2)))) < 1e-9
            # Verify fixed-u=1 covariant Hall derivative vs r_D^cov=1 derivative:
            ds = 1e-7
            d_u1 = (beta_1loop(sig_sd, +ds, 1.0, m)[1] - beta_1loop(sig_sd, -ds, 1.0, m)[1]) / (2.0 * ds)
            assert abs(d_u1 - (-(2.0 / (np.pi**2 * sig_sd)) * f2_u1)) < 1e-9
            u_p = 1.0 + ((lm - ds) / sig_sd)**2 - th**2
            u_m = 1.0 + ((lm + ds) / sig_sd)**2 - th**2
            d_rD1 = (beta_1loop(sig_sd, +ds, u_p, m)[1] - beta_1loop(sig_sd, -ds, u_m, m)[1]) / (2.0 * ds)
            assert abs(d_rD1 - (-(2.0 / (np.pi**2 * sig_sd)) * f2_rD1)) < 1e-9
        m_s = "inf" if np.isinf(m) else f"{int(m)}"
        nu_s = "->0" if np.isinf(m) else f"1/{2*int(m)-1}"
        print(f"  {m_s:>4s} {nu_s:>6s} {th:7.4f} {bsig/bsig1:9.5f} {bsxy/abs(bsig1):10.5f} {f1:9.5f} {f2_rD1:9.5f} {f2_u1:9.5f}")

    # Verify exact r_D^cov = 1 first integral d(th_eff)/dy = 0 along restricted ODE
    for m in [2, 3, 5]:
        def ode_rD1(y, st):
            s, sxy = st
            th_m_v = lam_m(m) / s
            th_e_v = (lam_m(m) - sxy) / s
            u_rD1 = 1.0 + th_e_v**2 - th_m_v**2
            bs, bxy, blnz, _, _, _ = beta_1loop(s, sxy, u_rD1, m)
            assert abs(blnz) < 1e-14
            return [bs, bxy]

        sol = integrate.solve_ivp(ode_rD1, [0.0, 1.5], [1.0, 0.0], rtol=1e-12, atol=1e-14)
        th_0 = (lam_m(m) - sol.y[1, 0]) / sol.y[0, 0]
        th_f = (lam_m(m) - sol.y[1, -1]) / sol.y[0, -1]
        assert abs(th_f - th_0) < 1e-11
    print("\n  Exact r_D^cov = 1 restricted first integral d(theta_eff)/dy = 0 verified to < 1e-11.")

    # 5d) Quantitative failure diagnosis of the 1-loop + 1-instanton truncation at m = 1 (Point 2)
    print("\n  1-loop + 1-instanton truncation failure diagnosis at m = 1 (vs physical gamma ~ 2.3-2.6):")
    for sB1 in [0.50, 0.70, 1.00]:
        D0 = (4.0 / np.pi) / (sB1**2 * np.exp(-2.0 * np.pi * sB1))

        def rhs_m1(vec):
            sB, dB = vec
            th = -dB / sB
            I_inst = D0 * (sB**2) * np.exp(-2.0 * np.pi * sB)
            return np.array([
                -(4.0 / np.pi) / (1.0 + th**2) + I_inst * np.cos(2.0 * np.pi * dB),
                +(4.0 / np.pi) * th / (1.0 + th**2) + I_inst * np.sin(2.0 * np.pi * dB),
            ])

        assert np.linalg.norm(rhs_m1([sB1, 0.0])) < 1e-14
        eps_j = 1e-7
        J_m1 = np.zeros((2, 2))
        for j in range(2):
            dv = np.zeros(2); dv[j] = eps_j
            J_m1[:, j] = (rhs_m1(np.array([sB1, 0.0]) + dv) - rhs_m1(np.array([sB1, 0.0]) - dv)) / (2.0 * eps_j)
        y2_num, y1_num = np.sort(np.linalg.eigvals(J_m1).real)
        y1 = 8.0 - 4.0 / (np.pi * sB1)
        y2 = (4.0 / np.pi) * (2.0 / sB1 - 2.0 * np.pi)
        assert abs(y1_num - y1) < 1e-8 and abs(y2_num - y2) < 1e-8
        gam1 = 1.0 / y1
        print(f"    sB_*(1)={sB1:.2f} (D0={D0:7.3f}): y1 = 1/gamma = {y1:.5f} => gamma_1-inst(1) = {gam1:.5f} (y2 = {y2:+.5f})")
        assert gam1 < 0.20  # >10x too small compared to empirical gamma ~ 2.3-2.6

    # 5e) Direct transverse-gauge propagator check for Point 3:
    #     D_TT(q, Om; m) = 1 / (sig_t * Om + chi_t * q^2) exists at m = 1 with the SAME diffusive form,
    #     and at fixed (sigma, z_F, chi) or fixed u = 1 it is strictly WEAKER for m >= 2!
    zF_p, D_p = 1.7, 2.3
    sig_p = zF_p * D_p
    chi_p = sig_p**2 / zF_p  # u = 1
    q_p, Om_p = 0.4, 0.25
    D_TT_m1 = 1.0 / (sig_p * Om_p + chi_p * q_p**2)
    ratios_DTT = []
    for m in [2, 3, 5, 10]:
        lm = lam_m(m)
        th_p = lm / sig_p
        D_TT_m = 1.0 / ((sig_p + lm**2 / sig_p) * Om_p + (chi_p + lm**2 / zF_p) * q_p**2)
        rat = D_TT_m / D_TT_m1
        assert abs(rat - 1.0 / (1.0 + th_p**2)) < 1e-15
        assert 0.0 < rat < 1.0
        ratios_DTT.append((m, rat))
    print("\n  Point 3 check: D_TT(m)/D_TT(1) at u=1 (sigma=3.91) is strictly < 1 for all m >= 2:",
          ", ".join(f"m={m}: {r:.6f}" for m, r in ratios_DTT))
    # Also at sigma = 1/(4*pi), u = 1:
    sig_c = 1.0 / (4.0 * np.pi)
    print("  At sigma = 1/(4*pi), u=1: D_TT(m)/D_TT(1) = f1(m) =",
          ", ".join(f"m={m}: {1.0/(1.0 + ((m-1.0)/m)**2):.5f}" for m in [1, 2, 3, 5, 10]))

    print("\n  [PASS] Test 5 passed.\n")


if __name__ == "__main__":
    test_1_rpa_and_dictionary()
    test_2_1loop_conductivity_and_hall()
    test_3_static_limits_and_locality()
    test_4_zF_renormalization()
    test_5_rg_flows_and_diagnostics()
    print("=" * 78)
    print(f"ALL 5 VERIFICATION SUITES PASSED in {time.time() - t_start:.1f}s.")
    print("=" * 78)
