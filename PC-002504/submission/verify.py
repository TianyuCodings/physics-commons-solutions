#!/usr/bin/env python3
"""
Verification suite for Physics Commons problem PC-2504 (Revision):
"Non-Perturbative Mori-Zwanzig Bottleneck Criterion and Conditional
KMS-Kramers-Kronig Pinching Window for Planckian Timescales in Metals"

Verifies with strict assertions:
  1. Theorem 1:
     - Conjugate-ensemble steady-state entropy-production sign reversal.
     - Exact finite-N (N=12) time-reversal-invariant quantum many-body
       Mori-Zwanzig identity and exact multi-mode eigenbasis lower bound
       tau_tr >= sum_a theta_a^2 / Gamma_a^mem (with equality on full S).
     - Exact Mazur Drude-weight lower bound recovery when [H, Q] = 0.
     - Two-channel counterexample to "any slow mode prevents saturation":
       weights 99% and 1% with rates 1/tau_Pl and 0.1/tau_Pl yield
       tau_tr = 1.09 * tau_Pl (and Drude tau_tr^* = 1.8257 * tau_Pl),
       plus explicit quantum block-diagonal realization and contrast with
       strong-overlap bottleneck (theta^2 / (Gamma * tau_Pl) >> 1).
     - Direct comparison with Jung & Rosch (PRB 75, 245104, 2007;
       arXiv:0704.0886, Eqs. 16-17, 21): monotonic perturbative hierarchy and
       g -> 0 convergence of M_S(i*eta)/g^2 to the unit-g perturbative
       matrix Mtilde^(1)(i*eta), versus breakdown of both the unregularized
       1/g^2 and eta-regularized perturbative formulas at O(1) coupling where
       Theorem 1 remains exact.
  2. Theorems 2 & 3:
     - Exact unconditional KMS + Kramers-Kronig universal lower bounds
       for DC-peaked current noise: tau_tr^* >= (7*zeta(3)/pi^3)*tau_Pl,
       tau_opt >= (2*x_{1/2}^*)^{-1}*tau_Pl, tau_F >= 0.5*tau_Pl.
     - Explicit slow-relaxation Lorentzian counterexample proving
       conditionality of the upper end of the Planckian window:
       Gamma_0 * tau_Pl = 0.01 (strictly DC-peaked) yields
       tau_C = 100.0000, tau_tr^* = 100.0008, tau_opt = 100.0008,
       tau_tr = 100.2713, tau_F = 100.3714 (all ~ 100 * tau_Pl),
       contrasted with conditional compression for Gamma_0 * tau_Pl >= 1.
     - Exact Lorentzian closed forms, quadratic bottleneck collapse,
       Hardy-Littlewood Bathtub two-sided brackets on Gaussian, sech, and
       boxcar spectra, sharp Drude DC-peaked threshold alpha <= 2*sqrt(3),
       elastic-impurity violation at alpha = 10, and multi-band interband
       remainder theorem.
  3. Theorem 4:
     - Exact conformal SYK_q lattice metal via Barnes' first lemma
       (DC-peaked iff q >= 4, simultaneous saturation of all three
       universal floors at q = 4).
     - Exact causal 2D Marginal Fermi Liquid Kubo bubble (weak-coupling
       slow relaxation at g = 0.1 vs. strong-coupling saturation as
       g -> inf, bare rate M_2(0)/(g*T) = 2*pi^2/(7*zeta(3)), and audit
       against published experimental benchmarks).
"""

import numpy as np
from scipy import integrate, linalg, optimize, special


def T_func(a):
    """Exact integral T(a) = int_0^a (tanh(x)/x) dx."""
    if a <= 0.0:
        return 0.0
    val, _ = integrate.quad(
        lambda x: np.tanh(x) / x if x > 1e-12 else 1.0, 0.0, a, limit=300
    )
    return val


def gd_func(a):
    """Gudermannian function gd(a) = int_0^a sech(x) dx = 2*arctan(tanh(a/2))."""
    return 2.0 * np.arctan(np.tanh(0.5 * a))


def bkm_setup(H_mat, beta):
    """Diagonalize real symmetric H_mat and build BKM inner-product representation."""
    E, U = linalg.eigh(H_mat)
    p = np.exp(-beta * (E - E[0]))
    p /= np.sum(p)
    dE = E[None, :] - E[:, None]  # dE[n, m] = E_m - E_n
    safe_dE = np.where(np.abs(dE) < 1e-12, 1.0, beta * dE)
    W_bkm = np.where(np.abs(dE) < 1e-12, p[:, None], (p[:, None] - p[None, :]) / safe_dE)
    L_diag = (-dE).ravel()
    sqrtW = np.sqrt(W_bkm).ravel()

    def to_vec(A):
        A_eig = U.conj().T @ A @ U
        return sqrtW * A_eig.ravel()

    return E, U, L_diag, to_vec


def exact_mz_matrices(ops, L_diag, to_vec, eta):
    """Compute exact BKM susceptibility chi and projected memory matrix M(i*eta)."""
    N2 = L_diag.shape[0]
    V_S = np.column_stack([to_vec(op) for op in ops])
    Omega = V_S.conj().T @ ((1j * L_diag)[:, None] * V_S)
    assert np.max(np.abs(Omega)) < 1e-12, f"Non-zero Omega: {np.max(np.abs(Omega))}"
    chi_c = V_S.conj().T @ V_S
    assert np.max(np.abs(np.imag(chi_c))) < 1e-12
    chi = np.real(chi_c)
    assert np.min(linalg.eigvalsh(chi)) > 0.0

    P_mat = V_S @ linalg.inv(chi) @ V_S.conj().T
    Q_mat = np.eye(N2) - P_mat
    QLQ = Q_mat @ np.diag(L_diag) @ Q_mat
    Q_dot_V = Q_mat @ ((1j * L_diag)[:, None] * V_S)

    res_Q = linalg.inv(eta * np.eye(N2) + 1j * QLQ)
    M_full = Q_dot_V.conj().T @ res_Q @ Q_dot_V
    assert np.max(np.abs(np.imag(M_full))) < 1e-11 * max(1.0, float(np.max(np.abs(M_full))))
    M_eta = np.real(M_full)
    assert np.min(linalg.eigvalsh(M_eta)) >= -1e-12 * max(1.0, float(np.max(np.abs(M_eta))))
    return V_S, chi, M_eta


def verify_theorem_1():
    print("=" * 74)
    print("1. THEOREM 1: NON-PERTURBATIVE MORI-ZWANZIG, OBSTRUCTION CRITERION & JR07")
    print("=" * 74)

    # 1A. Conjugate-ensemble sign reversal check
    W, E_field, J_curr, T_temp = 2.5, 1.3, 0.8, 1.0
    taus = np.array([0.3, 1.0, 5.0, 20.0])
    sdot_E = (W * E_field**2 / T_temp) * taus
    sdot_J = (J_curr**2 / (W * T_temp)) / taus
    assert np.all(np.diff(sdot_E) > 0), "Fixed-E entropy production must increase with tau_tr"
    assert np.all(np.diff(sdot_J) < 0), "Fixed-J entropy production must decrease with tau_tr"
    print("  [PASS] Conjugate-ensemble sign reversal: d(sdot_E)/d(tau_tr) > 0, d(sdot_J)/d(tau_tr) < 0.")

    # 1B. Exact finite-N (N=12) T-invariant Mori-Zwanzig identity + multi-mode eigenbasis bound
    rng = np.random.default_rng(42)
    N = 12
    M_rand = rng.standard_normal((N, N))
    H = 0.5 * (M_rand + M_rand.T)
    beta = 1.7
    E, U, L_diag, to_vec = bkm_setup(H, beta)
    dE = E[None, :] - E[:, None]

    def rand_t_odd(n=N):
        R = rng.standard_normal((n, n))
        return 1j * (R - R.T)

    # Build operators in H-eigenbasis to preserve exact comparison with previous seed
    J_eig = rand_t_odd()
    Q1_eig = 0.6 * J_eig + rand_t_odd() / (1.0 + 20.0 * dE**2)
    Q2_eig = rand_t_odd()
    # Transform back to original real basis (U is real orthogonal)
    J = U @ J_eig @ U.T
    Q1 = U @ Q1_eig @ U.T
    Q2 = U @ Q2_eig @ U.T
    ops = [J, Q1, Q2]

    for eta in [0.05, 0.2, 1.0]:
        V_S, chi, M_eta = exact_mz_matrices(ops, L_diag, to_vec, eta)
        j_v = V_S[:, 0]
        sigma_exact = beta * np.real(np.vdot(j_v, (eta / (L_diag**2 + eta**2)) * j_v))
        A_mat = eta * chi + M_eta
        Sigma_MZ = beta * chi @ linalg.inv(A_mat) @ chi
        sigma_mz = Sigma_MZ[0, 0]
        rel_err = abs(sigma_exact - sigma_mz) / sigma_exact
        assert rel_err < 1e-12, f"MZ mismatch: {rel_err}"

        tau_exact = sigma_exact / (beta * chi[0, 0])
        theta_JQ1_sq = chi[0, 1]**2 / (chi[0, 0] * chi[1, 1])
        tau_lb_Q1 = theta_JQ1_sq / (A_mat[1, 1] / chi[1, 1])
        tau_lb_J = 1.0 / (A_mat[0, 0] / chi[0, 0])
        assert tau_exact >= tau_lb_Q1 - 1e-12
        assert tau_exact >= tau_lb_J - 1e-12

        # Verify exact multi-mode eigenbasis identity sum_a theta_a^2 / Gamma_a^mem
        # on proper subspace V = {Q1, Q2} (lower bound) and full S = {J, Q1, Q2} (exact equality)
        for idx, expect_equal in [([1, 2], False), ([0, 1, 2], True)]:
            chi_V = chi[np.ix_(idx, idx)]
            A_V = A_mat[np.ix_(idx, idx)]
            chi_VJ = chi[idx, 0]
            chi_V_invsqrt = linalg.inv(linalg.sqrtm(chi_V)).real
            Atilde = chi_V_invsqrt @ A_V @ chi_V_invsqrt
            gammas, Ueig = linalg.eigh(Atilde)
            thetas_sq = (Ueig.T @ chi_V_invsqrt @ chi_VJ)**2 / chi[0, 0]
            sum_bound = float(np.sum(thetas_sq / gammas))
            mat_bound = float((chi_VJ @ linalg.inv(A_V) @ chi_VJ) / chi[0, 0])
            assert abs(sum_bound - mat_bound) < 1e-12
            if expect_equal:
                assert abs(np.sum(thetas_sq) - 1.0) < 1e-12
                assert abs(sum_bound - tau_exact) / tau_exact < 1e-12
            else:
                assert np.sum(thetas_sq) <= 1.0 + 1e-12
                assert sum_bound <= tau_exact + 1e-12
                tau_lb_V12 = sum_bound

        print(
            f"  eta={eta:4.2f}: sigma_exact={sigma_exact:.10f}, rel_err={rel_err:.2e}, "
            f"tau_tr={tau_exact:.5f} >= lb(V12)={tau_lb_V12:.5f} >= lb(Q1)={tau_lb_Q1:.5f}, lb(J)={tau_lb_J:.5f}"
        )

    # 1C. Exact Mazur-inequality recovery when [H, Q] = 0
    sigma_y = np.array([[0.0, -1j], [1j, 0.0]])
    H_maz = np.diag([-1.0, -1.0, 0.5, 0.5, 1.5, 1.5])
    R4 = rng.standard_normal((4, 4))
    H_maz[:4, :4] += 0.4 * (R4 + R4.T)
    Q_cons = np.zeros((6, 6), dtype=complex)
    Q_cons[4:6, 4:6] = sigma_y
    assert np.max(np.abs(H_maz @ Q_cons - Q_cons @ H_maz)) < 1e-14
    R6 = rng.standard_normal((6, 6))
    J_maz = 1j * (R6 - R6.T) + 0.8 * Q_cons
    _, _, L_maz, to_vec_maz = bkm_setup(H_maz, 1.0)
    eta_m = 1e-3
    V_m, chi_m, M_m = exact_mz_matrices([J_maz, Q_cons], L_maz, to_vec_maz, eta_m)
    assert abs(M_m[1, 1]) < 1e-14, f"Conserved Q must have M_QQ=0, got {M_m[1, 1]}"
    sigma_maz = 1.0 * np.real(np.vdot(V_m[:, 0], (eta_m / (L_maz**2 + eta_m**2)) * V_m[:, 0]))
    mazur_lb = 1.0 * chi_m[0, 1]**2 / chi_m[1, 1]
    assert eta_m * sigma_maz >= mazur_lb - 1e-12
    print(
        f"  [PASS] Exact Mazur recovery ([H,Q]=0): M_QQ={abs(M_m[1,1]):.2e}, "
        f"eta*sigma={eta_m*sigma_maz:.6f} >= beta*chi_JQ^2/chi_QQ={mazur_lb:.6f}."
    )

    # 1D. Reviewer Request 2: Two-channel counterexample to "any slow mode prevents saturation"
    # Two independent (orthogonal, uncoupled) channels: w1=0.99 (Gamma1=1/tau_Pl), w2=0.01 (Gamma2=0.1/tau_Pl)
    w1, w2 = 0.99, 0.01
    G1, G2 = 1.0, 0.1
    chi_2ch = np.diag([w1, w2])
    M_2ch = np.diag([w1 * G1, w2 * G2])
    chi_J_2ch = np.array([w1, w2])  # J = J1 + J2
    tau_tr_2ch = float(chi_J_2ch @ linalg.inv(M_2ch) @ chi_J_2ch / (w1 + w2))
    obs_1 = w1 / G1
    obs_2 = w2 / G2
    tau_star_drude_2ch = (w1 / G1**2 + w2 / G2**2) / tau_tr_2ch
    assert abs(tau_tr_2ch - 1.09) < 1e-14
    assert abs(obs_1 - 0.99) < 1e-14
    assert abs(obs_2 - 0.10) < 1e-14
    assert tau_tr_2ch >= max(obs_1, obs_2)
    assert abs(tau_star_drude_2ch - 1.99 / 1.09) < 1e-14
    print(
        f"  [PASS] Two-channel counterexample (w=[0.99, 0.01], Gamma=[1.0, 0.1]/tau_Pl): "
        f"obstruction theta_2^2/(Gamma_2*tau_Pl)={obs_2:.2f}, tau_tr={tau_tr_2ch:.4f}*tau_Pl "
        f"(Drude tau_tr^*={tau_star_drude_2ch:.4f}*tau_Pl)."
    )

    # Verify exact additivity tau_tr = w1*tau_1 + w2*tau_2 on a block-diagonal quantum H = H_1 (+) H_2
    R_a = rng.standard_normal((6, 6))
    H_a = 0.5 * (R_a + R_a.T)
    R_b = rng.standard_normal((6, 6))
    H_b = 0.25 * (R_b + R_b.T)
    H_blk = linalg.block_diag(H_a, H_b)
    J_a_raw = 1j * (rng.standard_normal((6, 6)))
    J_a_raw = 0.5 * (J_a_raw + J_a_raw.conj().T)
    J_b_raw = 1j * (rng.standard_normal((6, 6)))
    J_b_raw = 0.5 * (J_b_raw + J_b_raw.conj().T)
    J_1_full = linalg.block_diag(J_a_raw, np.zeros((6, 6), dtype=complex))
    J_2_full = linalg.block_diag(np.zeros((6, 6), dtype=complex), J_b_raw)
    _, _, L_blk, to_vec_blk = bkm_setup(H_blk, 1.0)
    # Rescale J_1, J_2 to carry exactly 99% and 1% of BKM current weight chi_JJ
    v1 = to_vec_blk(J_1_full)
    v2 = to_vec_blk(J_2_full)
    J_1_scaled = J_1_full * np.sqrt(0.99 / np.real(np.vdot(v1, v1)))
    J_2_scaled = J_2_full * np.sqrt(0.01 / np.real(np.vdot(v2, v2)))
    J_tot = J_1_scaled + J_2_scaled
    eta_blk = 0.15
    V_blk, chi_blk, M_blk = exact_mz_matrices([J_1_scaled, J_2_scaled], L_blk, to_vec_blk, eta_blk)
    assert abs(chi_blk[0, 1]) < 1e-14 and abs(M_blk[0, 1]) < 1e-14
    assert abs(chi_blk[0, 0] - 0.99) < 1e-13 and abs(chi_blk[1, 1] - 0.01) < 1e-13
    tau_1_blk = chi_blk[0, 0] / (eta_blk * chi_blk[0, 0] + M_blk[0, 0])
    tau_2_blk = chi_blk[1, 1] / (eta_blk * chi_blk[1, 1] + M_blk[1, 1])
    v_tot = to_vec_blk(J_tot)
    tau_tot_blk = float(np.real(np.vdot(v_tot, (eta_blk / (L_blk**2 + eta_blk**2)) * v_tot)))
    assert abs(tau_tot_blk - (0.99 * tau_1_blk + 0.01 * tau_2_blk)) < 1e-13
    print(
        f"  [PASS] Quantum block-diagonal 99%/1% realization: tau_1={tau_1_blk:.5f}, tau_2={tau_2_blk:.5f}, "
        f"tau_tot={tau_tot_blk:.5f} == 0.99*tau_1 + 0.01*tau_2 (err={abs(tau_tot_blk-(0.99*tau_1_blk+0.01*tau_2_blk)):.1e})."
    )

    # Contrast: strong-overlap slow mode in the same independent two-channel model
    # (w = [0.5, 0.5], Gamma_1 = 1/tau_Pl, Gamma_2 = eps/tau_Pl) forces bottleneck dominance
    eps_list = [1.0, 0.1, 0.01]
    taus_bottleneck = []
    for eps in eps_list:
        chi2 = np.diag([0.5, 0.5])
        M2 = np.diag([0.5 * 1.0, 0.5 * eps])
        e_J2 = np.array([1.0, 1.0])  # J = J_1 + J_2 in {J_1, J_2} basis
        chi_JJ2 = float(e_J2 @ chi2 @ e_J2)
        chi_J2 = chi2 @ e_J2
        tau_2 = float((chi_J2 @ linalg.inv(M2) @ chi_J2) / chi_JJ2)
        lb_2 = 0.5 / eps
        assert abs(tau_2 - (0.5 / 1.0 + 0.5 / eps)) < 1e-12
        assert tau_2 >= lb_2 - 1e-12
        taus_bottleneck.append(tau_2)
    assert abs(taus_bottleneck[-1] - 50.5) < 1e-12
    print(
        f"  [PASS] Strong-overlap two-channel bottleneck (w=[0.5, 0.5], Gamma_1=1/tau_Pl, Gamma_2={eps_list}/tau_Pl): "
        f"theta_2^2/(Gamma_2*tau_Pl)={[round(0.5/e,1) for e in eps_list]} -> tau_tr={[round(x, 3) for x in taus_bottleneck]} * tau_Pl."
    )

    # 1E. Reviewer Request 3: Direct comparison with Jung & Rosch (arXiv:0704.0886, Eqs. 16-17)
    # Part (i): Weak-perturbation H = H0 + g*H1 (K=4 degenerate +/-k pairs, N=8)
    rng_jr = np.random.default_rng(7)
    K = 4
    N_jr = 2 * K
    pair_E = np.array([-2.0, -0.7, 0.9, 2.3])
    H0 = np.diag(np.repeat(pair_E, 2))
    R_jr = rng_jr.standard_normal((N_jr, N_jr))
    H1 = 0.5 * (R_jr + R_jr.T)

    def make_conserved_op(coeffs):
        n_loc = 2 * len(coeffs)
        mat = np.zeros((n_loc, n_loc), dtype=complex)
        for k, c in enumerate(coeffs):
            mat[2 * k : 2 * k + 2, 2 * k : 2 * k + 2] = c * sigma_y
        return mat

    C_all = [
        make_conserved_op([1.0, 0.7, 0.5, 0.3]),
        make_conserved_op([1.0, 1.0, 1.0, 1.0]),
        make_conserved_op([1.0, -1.0, 1.0, -1.0]),
        make_conserved_op([1.0, 1.0, -1.0, -1.0]),
    ]
    for op in C_all:
        assert np.max(np.abs(H0 @ op - op @ H0)) < 1e-14

    beta_jr = 1.0
    eta_jr = 0.3
    _, _, L0_diag, to_vec0 = bkm_setup(H0, beta_jr)
    V0 = np.column_stack([to_vec0(op) for op in C_all])
    chi0 = np.real(V0.conj().T @ V0)
    dotC_unit = [1j * (H1 @ op - op @ H1) for op in C_all]
    Vdot0 = np.column_stack([to_vec0(op) for op in dotC_unit])
    Mtilde_unit = np.real(
        Vdot0.conj().T @ ((eta_jr / (L0_diag**2 + eta_jr**2))[:, None] * Vdot0)
    )

    # Verify Jung & Rosch Eq. (16) monotonic nested hierarchy on Mtilde_n (n=1..4)
    jr_hier = []
    for n in range(1, K + 1):
        c_vec = chi0[:n, 0]
        jr_hier.append(float(beta_jr * (c_vec @ linalg.inv(Mtilde_unit[:n, :n]) @ c_vec)))
    assert all(jr_hier[i] < jr_hier[i + 1] for i in range(K - 1))

    # Verify g -> 0 convergence of Theorem 1's exact M_S(i*eta)/g^2 to unit-g Mtilde^(1)(i*eta)
    rel_diffs = []
    for g in [1e-1, 1e-2, 1e-3, 1e-4]:
        _, _, L_g, to_vec_g = bkm_setup(H0 + g * H1, beta_jr)
        _, _, M_g = exact_mz_matrices(C_all, L_g, to_vec_g, eta_jr)
        rd = float(linalg.norm(M_g / (g**2) - Mtilde_unit) / linalg.norm(Mtilde_unit))
        rel_diffs.append(rd)
    assert rel_diffs[-1] < 1e-4 and all(rel_diffs[i] > rel_diffs[i + 1] for i in range(len(rel_diffs) - 1))
    print(
        f"  [PASS] Jung-Rosch (0704.0886, Eqs. 15-16) weak-g limit (eta={eta_jr}): "
        f"monotonic hierarchy={[round(x, 4) for x in jr_hier]}; "
        f"||M_S(i*eta)/g^2 - Mtilde^(1)(i*eta)||/||Mtilde^(1)(i*eta)|| at g=1e-1..1e-4 = {[f'{x:.2e}' for x in rel_diffs]}."
    )

    # Part (ii): Strong perturbation g = O(1) on gapped H0 + interband H1 (N=12)
    rng_str = np.random.default_rng(7)
    K_s = 6
    N_s = 2 * K_s
    H0_s = np.diag(np.repeat([-3.0, -2.9, -2.8, 2.8, 2.9, 3.0], 2))
    H1_s = np.zeros((N_s, N_s))
    B_s = rng_str.standard_normal((K_s, K_s))
    H1_s[:K_s, K_s:] = B_s
    H1_s[K_s:, :K_s] = B_s.T
    C_s = [
        make_conserved_op([1.0, 0.8, 0.6, 0.4, 0.3, 0.2]),
        make_conserved_op([1.0, 1.0, 1.0, 1.0, 1.0, 1.0]),
        make_conserved_op([1.0, -0.5, 0.5, -0.5, 0.5, -1.0]),
    ]
    eta_s = 0.2
    _, _, L0_s, to_vec0_s = bkm_setup(H0_s, 1.0)
    V0_s = np.column_stack([to_vec0_s(op) for op in C_s])
    chi0_s = np.real(V0_s.conj().T @ V0_s)
    Vdot0_s = np.column_stack([to_vec0_s(1j * (H1_s @ op - op @ H1_s)) for op in C_s])
    Mtilde_s = np.real(Vdot0_s.conj().T @ ((eta_s / (L0_s**2 + eta_s**2))[:, None] * Vdot0_s))

    print("  Strong-coupling comparison (gapped H0 + g*H1, N=12, eta=0.2):")
    for g in [0.5, 1.0, 2.0]:
        _, _, L_s, to_vec_s = bkm_setup(H0_s + g * H1_s, 1.0)
        V_s, chi_s, M_s = exact_mz_matrices(C_s, L_s, to_vec_s, eta_s)
        sigma_ex = float(np.real(np.vdot(V_s[:, 0], (eta_s / (L_s**2 + eta_s**2)) * V_s[:, 0])))
        A_s = eta_s * chi_s + M_s
        sigma_mz = float((chi_s @ linalg.inv(A_s) @ chi_s)[0, 0])
        lb_thm1_2 = float(chi_s[0, :2] @ linalg.inv(A_s[:2, :2]) @ chi_s[:2, 0])
        At_jr = eta_s * chi0_s + (g**2) * Mtilde_s
        sigma_jr_reg = float(chi0_s[0, :] @ linalg.inv(At_jr) @ chi0_s[:, 0])
        sigma_jr_1og2 = float(chi0_s[0, :] @ linalg.inv((g**2) * Mtilde_s) @ chi0_s[:, 0])
        assert abs(sigma_ex - sigma_mz) / sigma_ex < 1e-12
        assert lb_thm1_2 <= sigma_ex + 1e-12
        # At O(1) coupling, both the unregularized 1/g^2 and eta-regularized perturbative
        # estimates exceed sigma_exact (outside the g -> 0 regime)
        assert sigma_jr_1og2 > sigma_ex and sigma_jr_reg > sigma_ex
        print(
            f"    g={g:3.1f}: sigma_exact={sigma_ex:.6f} (Thm1 MZ err={abs(sigma_ex-sigma_mz)/sigma_ex:.1e}), "
            f"Thm1 lb(2-mode)={lb_thm1_2:.6f} <= sigma_exact, while pert. JR_1/g^2={sigma_jr_1og2:.3f} "
            f"and JR_reg={sigma_jr_reg:.6f} > sigma_exact"
        )


def verify_theorem_2_and_3():
    print("\n" + "=" * 74)
    print("2. THEOREMS 2 & 3: UNCONDITIONAL FLOORS, SLOW-NOISE COUNTEREXAMPLE & CONDITIONAL WINDOW")
    print("=" * 74)

    # Universal constants
    I_kk, _ = integrate.quad(
        lambda x: (1.0 - np.tanh(x) / x) / x**2 if x > 1e-8 else 1.0 / 3.0,
        0.0,
        np.inf,
        limit=400,
    )
    I_exact = 7.0 * special.zeta(3) / np.pi**2
    assert abs(I_kk - I_exact) < 1e-12
    tau_star_floor = I_exact / np.pi
    alpha_star_ceil = 1.0 / tau_star_floor

    # Exact IBP identity int_0^inf sinh(x)/(x*cosh^3(x)) dx = 7*zeta(3)/pi^2
    I_mfl, _ = integrate.quad(
        lambda x: np.sinh(x) / (x * np.cosh(x)**3) if x > 1e-8 else 1.0,
        0.0,
        50.0,
        limit=300,
    )
    assert abs(I_mfl - I_exact) < 1e-12

    x_half = optimize.brentq(lambda x: np.tanh(x) / x - 0.5, 0.1, 10.0, xtol=1e-14)
    w_opt_ceil = 2.0 * x_half
    tau_opt_floor = 1.0 / w_opt_ceil

    x_34 = optimize.brentq(lambda x: np.tanh(x) / x - 2.0 / 3.0, 0.1, 10.0, xtol=1e-14)
    w_opt_34 = 2.0 * x_34
    tau_opt_34 = 1.0 / w_opt_34

    print(f"  tau_tr^* floor  = 7*zeta(3)/pi^3 = {tau_star_floor:.10f} * tau_Pl")
    print(f"  alpha_tr^* ceil = pi^3/(7*zeta(3))= {alpha_star_ceil:.10f}")
    print(f"  tau_opt floor   = 1/(2*x_1/2*)   = {tau_opt_floor:.10f} * tau_Pl (w_1/2 ceil = {w_opt_ceil:.10f} T)")
    print(f"  tau_opt (3/4)   = 1/(2*x_3/4)    = {tau_opt_34:.10f} * tau_Pl (w_3/4 thr  = {w_opt_34:.10f} T)")
    print(f"  tau_F floor     = 1/2            = 0.5000000000 * tau_Pl")

    # Verify T(a) asymptotic formula T(a) ~ ln(4*exp(gamma_E)*a/pi)
    for a in [5.0, 10.0, 50.0]:
        Ta = T_func(a)
        asymp = np.log(4.0 * np.exp(np.euler_gamma) * a / np.pi)
        assert abs(Ta - asymp) < 1e-4
    print(
        f"  [PASS] T(50) = {T_func(50.0):.8f} vs ln(4*e^gamma*50/pi) = "
        f"{np.log(4.0 * np.exp(np.euler_gamma) * 50.0 / np.pi):.8f}"
    )

    # Lorentzian noise across BOTH slow-relaxation regime (bG = 0.001, 0.01, 0.1)
    # and conditional Planckian-compression regime (bG = 1 .. 1000)
    print("\n  Lorentzian noise table (in units of tau_Pl = hbar/(k_B T)):")
    print(
        f"  {'bG':>8} | {'tau_C':>9} | {'tau_tr':>9} | {'tau_tr*':>9} | "
        f"{'tau_opt':>9} | {'tau_F':>9} | {'a_tr':>6} | {'a_tr*':>6} | {'1+lam':>6}"
    )
    lor_results = {}
    for bG in [0.001, 0.01, 0.1, 0.5, 1.0, 2.0, np.pi, 2.0 * np.pi, 10.0, 50.0, 100.0, 1000.0]:
        tau_C = 1.0 / bG
        w_half_C = bG
        alpha_tr_exact = (4.0 / np.pi) * (
            special.digamma(0.5 + bG / (2.0 * np.pi)) - special.digamma(0.5)
        )
        tau_tr = 1.0 / alpha_tr_exact
        # Check against direct numerical integral using w = bG * tan(t) (exact for all bG)
        t_split = [np.arctan(2.0 / bG)]
        sig_int, _ = integrate.quad(
            lambda t: bG
            * (
                np.tanh(0.5 * bG * np.tan(t)) / (0.5 * bG * np.tan(t))
                if bG * np.tan(t) > 1e-8
                else 1.0
            ),
            0.0,
            0.5 * np.pi,
            points=t_split,
            limit=400,
            epsrel=1e-12,
        )
        assert abs(alpha_tr_exact - (2.0 / np.pi) * sig_int) / alpha_tr_exact < 1e-9

        # Exact closed-form Delta_tau_noise = alpha_tr / bG^2
        d_tau_exact = alpha_tr_exact / bG**2
        d_tau_num, _ = integrate.quad(
            lambda t: (2.0 / (np.pi * bG))
            * (
                np.tanh(0.5 * bG * np.tan(t)) / (0.5 * bG * np.tan(t))
                if bG * np.tan(t) > 1e-8
                else 1.0
            ),
            0.0,
            0.5 * np.pi,
            points=t_split,
            limit=400,
            epsrel=1e-12,
        )
        assert abs(d_tau_exact - d_tau_num) / d_tau_exact < 1e-9
        tau_star = tau_star_floor + d_tau_exact
        alpha_star = 1.0 / tau_star

        # Optical half-width
        w_opt = optimize.brentq(
            lambda w: (np.tanh(0.5 * w) / (0.5 * w) if w > 1e-10 else 1.0)
            / (1.0 + (w / bG)**2)
            - 0.5,
            1e-9,
            10.0,
            xtol=1e-14,
        )
        tau_opt = 1.0 / w_opt

        # Wightman tau_F via w = bG * tan(t)
        F0, _ = integrate.quad(
            lambda t: (bG / np.pi) / np.cosh(0.5 * bG * np.tan(t))
            if 0.5 * bG * np.tan(t) < 700.0
            else 0.0,
            0.0,
            0.5 * np.pi,
            points=t_split,
            limit=400,
            epsrel=1e-12,
        )
        tau_F = 0.5 / F0

        # Verify ALL strict inequalities & two-sided Bathtub brackets
        assert tau_C <= tau_tr <= tau_F
        assert tau_star >= tau_star_floor - 1e-12
        assert tau_star <= tau_star_floor + tau_C + 1e-12
        d_tau_cur_ub = (4.0 / np.pi) * (T_func(0.5 * bG) + 0.5) / bG**2
        assert d_tau_exact <= d_tau_cur_ub + 1e-12
        tau_F_lb = np.pi / (4.0 * gd_func(np.pi / (4.0 * tau_C)))
        tau_F_ub = np.pi / (2.0 * gd_func(0.5 * w_half_C))
        assert tau_F_lb - 1e-10 <= tau_F <= tau_F_ub + 1e-10
        alpha_tr_lb = (2.0 / np.pi) * T_func(0.5 * w_half_C)
        alpha_tr_ub = (4.0 / np.pi) * T_func(np.pi / (4.0 * tau_C))
        assert alpha_tr_lb - 1e-10 <= alpha_tr_exact <= alpha_tr_ub + 1e-10
        w_34_C = bG / np.sqrt(3.0)
        tau_opt_ub = max(1.0 / w_34_C, tau_opt_34)
        assert tau_opt_floor - 1e-10 <= tau_opt <= tau_opt_ub + 1e-10

        lor_results[bG] = (tau_C, tau_tr, tau_star, tau_opt, tau_F, alpha_tr_exact, alpha_star)
        print(
            f"  {bG:8.3f} | {tau_C:9.4f} | {tau_tr:9.4f} | {tau_star:9.4f} | {tau_opt:9.4f} | "
            f"{tau_F:9.4f} | {alpha_tr_exact:6.3f} | {alpha_star:6.3f} | {tau_star/tau_tr:6.3f}"
        )

    # Explicit assertion for Reviewer Request 1 counterexample (bG = 0.01)
    tau_C_01, tau_tr_01, tau_star_01, tau_opt_01, tau_F_01, _, _ = lor_results[0.01]
    assert 99.9 < tau_star_01 < 100.1
    assert 100.2 < tau_tr_01 < 100.3
    assert 100.3 < tau_F_01 < 100.4
    assert abs(tau_tr_01 - (100.0 + tau_star_floor)) < 1e-3
    assert abs(tau_star_01 - 100.0) < 1e-3
    print(
        f"  [PASS] Reviewer Request 1 slow-relaxation counterexample (Gamma_0*tau_Pl = 0.01, DC-peaked): "
        f"tau_tr*={tau_star_01:.4f}, tau_opt={tau_opt_01:.4f}, tau_tr={tau_tr_01:.4f}, tau_F={tau_F_01:.4f} * tau_Pl "
        f"(all ~ 100 * tau_Pl; DC-peaked noise alone gives no upper Planckian bound)."
    )

    # Explicit assertion for conditional compression window (bG in [1, 1000])
    assert lor_results[1.0][2] < 1.07 and lor_results[1000.0][2] > tau_star_floor
    print(
        f"  [PASS] Conditional Planckian compression (Gamma_0*tau_Pl in [1, 1000]): "
        f"tau_tr* in [{lor_results[1000.0][2]:.4f}, {lor_results[1.0][2]:.4f}] * tau_Pl, "
        f"tau_opt in [{lor_results[1000.0][3]:.4f}, {lor_results[1.0][3]:.4f}] * tau_Pl, "
        f"tau_F in [{lor_results[1000.0][4]:.4f}, {lor_results[1.0][4]:.4f}] * tau_Pl."
    )

    # Test non-Lorentzian DC-peaked noise shapes (Gaussian, sech, boxcar)
    print("\n  Testing Bathtub & KK two-sided brackets on non-Lorentzian DC-peaked spectra:")
    test_shapes = {
        "Gaussian (G=5)": (lambda w: np.exp(-0.5 * (w / 5.0)**2), 5.0 * np.sqrt(2.0 * np.log(2.0))),
        "Gaussian (G=20)": (lambda w: np.exp(-0.5 * (w / 20.0)**2), 20.0 * np.sqrt(2.0 * np.log(2.0))),
        "Sech (G=10)": (lambda w: 1.0 / np.cosh(w / 10.0), 10.0 * np.arccosh(2.0)),
        "Boxcar (L=10)": (lambda w: 1.0 if w <= 10.0 else 0.0, 10.0),
    }
    for name, (cfunc, w_half_C) in test_shapes.items():
        C0_int, _ = integrate.quad(cfunc, 0.0, 200.0, limit=300)
        tau_C = 0.5 * np.pi / C0_int
        sig_int, _ = integrate.quad(
            lambda w: (np.tanh(0.5 * w) / (0.5 * w) if w > 1e-8 else 1.0) * cfunc(w),
            0.0,
            200.0,
            limit=300,
        )
        alpha_tr = (2.0 / np.pi) * sig_int
        tau_tr = 1.0 / alpha_tr
        F0, _ = integrate.quad(
            lambda w: (1.0 / np.pi) * cfunc(w) / np.cosh(0.5 * w),
            0.0,
            80.0,
            limit=300,
        )
        tau_F = 0.5 / F0
        tau_star, _ = integrate.quad(
            lambda w: (2.0 / np.pi)
            * (1.0 - (np.tanh(0.5 * w) / (0.5 * w) if w > 1e-8 else 1.0) * cfunc(w))
            / w**2,
            1e-5,
            200.0,
            limit=400,
        )
        tau_star += 2.0 / (np.pi * 200.0)
        tau_F_lb = np.pi / (4.0 * gd_func(np.pi / (4.0 * tau_C)))
        tau_F_ub = np.pi / (2.0 * gd_func(0.5 * w_half_C))
        alpha_tr_lb = (2.0 / np.pi) * T_func(0.5 * w_half_C)
        alpha_tr_ub = (4.0 / np.pi) * T_func(np.pi / (4.0 * tau_C))
        assert tau_F_lb - 1e-7 <= tau_F <= tau_F_ub + 1e-7
        assert alpha_tr_lb - 1e-7 <= alpha_tr <= alpha_tr_ub + 1e-7
        assert tau_star >= tau_star_floor - 1e-6
        print(
            f"  [PASS] {name:18s}: tau_F={tau_F:.4f} in [{tau_F_lb:.4f}, {tau_F_ub:.4f}], "
            f"a_tr={alpha_tr:.3f} in [{alpha_tr_lb:.3f}, {alpha_tr_ub:.3f}], tau_tr*={tau_star:.4f} >= {tau_star_floor:.4f}"
        )

    # Exact Drude DC-peaked threshold alpha_Drude <= 2*sqrt(3)
    alpha_drude_crit = 2.0 * np.sqrt(3.0)
    xs = np.linspace(1e-3, 30.0, 20000)
    ratio_drude = (xs / np.tanh(xs) - 1.0) / xs**2
    assert np.all(np.diff(ratio_drude) < 0)
    assert abs(ratio_drude[0] - (1.0 / 3.0 - xs[0]**2 / 45.0)) < 1e-9
    for a_ok in [0.7, 1.2, 2.8, alpha_drude_crit]:
        c_drude = (xs / np.tanh(xs)) / (1.0 + (2.0 * xs / a_ok)**2)
        assert np.max(c_drude) <= 1.0 + 1e-10
    c_imp = (xs / np.tanh(xs)) / (1.0 + (2.0 * xs / 10.0)**2)
    assert np.max(c_imp) > 1.5
    print(
        f"  [PASS] Sharp Drude DC-peaked threshold: alpha <= 2*sqrt(3) = {alpha_drude_crit:.6f}; "
        f"elastic impurity (alpha=10) has max(C_hat/C_hat0) = {np.max(c_imp):.3f} > 1."
    )

    # Multi-band interband remainder verification
    Om_cut = 50.0
    bG_intra = 20.0

    def sig_intra(w):
        return (np.tanh(0.5 * w) / (0.5 * w) if w > 1e-8 else 1.0) / (1.0 + (w / bG_intra)**2)

    def sig_inter(w):
        if w <= Om_cut:
            return 0.0
        return (
            0.5
            * ((w - Om_cut) / 10.0)**2
            / (1.0 + ((w - 80.0) / 10.0)**2)
            * np.exp(-((w - 80.0) / 40.0)**2)
        )

    def sig_total(w):
        return sig_intra(w) + sig_inter(w)

    tau_star_tot, _ = integrate.quad(
        lambda w: (2.0 / np.pi) * (1.0 - sig_total(w)) / w**2, 1e-5, 400.0, limit=400
    )
    tau_star_tot += 2.0 / (np.pi * 400.0)
    tau_inter, _ = integrate.quad(
        lambda w: (2.0 / np.pi) * sig_total(w) / w**2, Om_cut, 400.0, limit=400
    )
    W_inter, _ = integrate.quad(
        lambda w: (2.0 / np.pi) * sig_total(w), Om_cut, 400.0, limit=400
    )
    tail_pos, _ = integrate.quad(
        lambda w: (2.0 / np.pi) * (np.tanh(0.5 * w) / (0.5 * w)) / w**2,
        Om_cut,
        np.inf,
        limit=200,
    )
    assert tau_inter <= W_inter / Om_cut**2 + 1e-12
    assert tau_star_tot + tau_inter >= tau_star_floor + tail_pos - 1e-6
    assert tau_star_tot >= tau_star_floor - W_inter / Om_cut**2 - 1e-6
    d_inv_tauF_inter, _ = integrate.quad(
        lambda w: (2.0 / np.pi) * (0.5 * w / np.sinh(0.5 * w)) * sig_total(w),
        Om_cut,
        400.0,
        limit=400,
    )
    d_inv_tauF_ub = (0.5 * Om_cut / np.sinh(0.5 * Om_cut)) * W_inter
    assert d_inv_tauF_inter <= d_inv_tauF_ub + 1e-15
    assert d_inv_tauF_ub < 1e-6
    eps0 = 8.8541878128e-12
    hbar = 1.054571817e-34
    kB = 1.380649e-23
    tau_Pl_100K = hbar / (kB * 100.0)
    tau_inter_SI = eps0 * (6.0 - 1.0) * 1.0e-6
    ratio_inter = tau_inter_SI / tau_Pl_100K
    assert ratio_inter < 1e-3
    print(
        f"  [PASS] Multi-band remainder theorem: tau_tr^*_tot={tau_star_tot:.5f}, tau_inter={tau_inter:.5f} "
        f"<= W_inter/Om_cut^2={W_inter/Om_cut**2:.5f}; SI metal (100 K): tau_inter/tau_Pl = {ratio_inter:.2e}."
    )


def verify_theorem_4():
    print("\n" + "=" * 74)
    print("3. THEOREM 4: EXACT CONFORMAL SYK_q & CAUSAL 2D MARGINAL FERMI LIQUID")
    print("=" * 74)

    tau_star_floor = 7.0 * special.zeta(3) / np.pi**3
    x_half = optimize.brentq(lambda x: np.tanh(x) / x - 0.5, 0.1, 10.0, xtol=1e-14)
    tau_opt_floor = 1.0 / (2.0 * x_half)

    # 3A. Exact conformal SYK_q lattice metal (Barnes' first lemma)
    def log_abs_gamma_sq(z):
        return 2.0 * np.real(special.loggamma(z))

    def syk_sigma1(w, Delta):
        if w < 1e-8:
            return 1.0
        u = w / (2.0 * np.pi)
        val = (
            0.5 * w
            + np.log(-np.expm1(-w))
            - np.log(w)
            + log_abs_gamma_sq(2.0 * Delta + 1j * u)
            - 2.0 * special.gammaln(2.0 * Delta)
        )
        return 0.0 if val < -700 else np.exp(val)

    def syk_chat(w, Delta):
        if w < 1e-8:
            return 1.0
        u = w / (2.0 * np.pi)
        val = (
            0.5 * w
            + np.log1p(np.exp(-w))
            - np.log(2.0)
            + log_abs_gamma_sq(2.0 * Delta + 1j * u)
            - 2.0 * special.gammaln(2.0 * Delta)
        )
        return 0.0 if val < -700 else np.exp(val)

    u_test = 2.0 / (2.0 * np.pi)
    num_barnes, _ = integrate.quad(
        lambda x: np.abs(special.gamma(0.25 + 1j * x))**2
        * np.abs(special.gamma(0.25 + 1j * (x + u_test)))**2,
        -25.0,
        25.0,
        limit=300,
    )
    exact_barnes = (
        2.0
        * np.pi
        * special.gamma(0.5)**2
        * np.abs(special.gamma(0.5 + 1j * u_test))**2
        / special.gamma(1.0)
    )
    assert abs(num_barnes - exact_barnes) / exact_barnes < 1e-8

    print("  Exact Conformal SYK_q Lattice Metal (Delta = 1/q):")
    print(
        f"  {'Delta':>6} | {'q':>4} | {'DC-pk':>6} | {'tau_tr':>8} | "
        f"{'tau_tr*':>8} | {'alpha*':>7} | {'tau_opt':>8} | {'tau_F':>8}"
    )
    ws_scan = np.linspace(0.0, 40.0, 800)
    for Delta in [0.05, 0.1, 0.125, 1.0 / 6.0, 0.2, 0.25, 1.0 / 3.0]:
        q = 1.0 / Delta
        cmax = max(syk_chat(w, Delta) for w in ws_scan)
        dc_pk = cmax <= 1.0 + 1e-10
        assert dc_pk == (Delta <= 0.25 + 1e-12), f"DC-pk failed at Delta={Delta}"

        tau_star, _ = integrate.quad(
            lambda w: (2.0 / np.pi) * (1.0 - syk_sigma1(w, Delta)) / w**2 if w > 1e-7 else 0.0,
            0.0,
            np.inf,
            limit=400,
        )
        w_opt = optimize.brentq(lambda w: syk_sigma1(w, Delta) - 0.5, 1e-5, 100.0, xtol=1e-12)
        tau_opt = 1.0 / w_opt
        F0, _ = integrate.quad(
            lambda w: (1.0 / np.pi)
            * np.exp(
                log_abs_gamma_sq(2.0 * Delta + 1j * w / (2.0 * np.pi))
                - 2.0 * special.gammaln(2.0 * Delta)
            ),
            0.0,
            120.0,
            limit=400,
        )
        tau_F = 0.5 / F0
        tau_F_exact = special.gamma(2.0 * Delta) / (
            2.0 * np.sqrt(np.pi) * special.gamma(2.0 * Delta + 0.5)
        )
        assert abs(tau_F - tau_F_exact) < 1e-8

        if Delta < 0.25:
            sig_int, _ = integrate.quad(lambda w: syk_sigma1(w, Delta), 0.0, np.inf, limit=400)
            tau_tr = np.pi / (2.0 * sig_int)
            tau_tr_exact = 0.5 / np.tan(2.0 * np.pi * Delta)
            assert abs(tau_tr - tau_tr_exact) < 1e-7
            ttr_str = f"{tau_tr:8.5f}"
        else:
            ttr_str = "0 (log)" if abs(Delta - 0.25) < 1e-12 else "0 (UV)"

        if abs(Delta - 0.25) < 1e-12:
            assert abs(tau_star - tau_star_floor) < 1e-9
            assert abs(tau_opt - tau_opt_floor) < 1e-9
            assert abs(tau_F - 0.5) < 1e-9
        elif Delta < 0.25:
            assert tau_star > tau_star_floor
            assert tau_opt > tau_opt_floor
            assert tau_F > 0.5
        else:
            assert tau_star < tau_star_floor
            assert tau_opt < tau_opt_floor
            assert tau_F < 0.5

        print(
            f"  {Delta:6.4f} | {q:4.1f} | {'YES' if dc_pk else 'NO':>6} | {ttr_str:>8} | "
            f"{tau_star:8.5f} | {1.0/tau_star:7.4f} | {tau_opt:8.5f} | {tau_F:8.5f}"
        )
    print("  [PASS] SYK_4 (Delta=1/4) simultaneously saturates tau_tr^*, tau_opt, and tau_F floors!")

    # 3B. Exact Causal 2D Marginal Fermi Liquid (Planckian boson bath chi''(Om) = tanh(beta*Om/2))
    for E_t in [0.0, 1.0, 5.0]:
        lhs, _ = integrate.quad(
            lambda Om: (1.0 + np.cosh(E_t)) / (np.cosh(Om) + np.cosh(E_t)),
            0.0,
            50.0,
            limit=200,
        )
        rhs = 2.0 if E_t == 0.0 else E_t / np.tanh(0.5 * E_t)
        assert abs(lhs - rhs) < 1e-10

    def mfl_sigma_R(E, g, L):
        t1 = L / (E + 1j * L)
        t2 = -(L**2 * E / (np.pi * (E**2 + L**2))) * (
            special.digamma(1.0 + L / (2.0 * np.pi))
            - special.digamma(1.0 - 1j * E / (2.0 * np.pi))
        )
        return g * (t1 + t2)

    for E_t in [0.0, 1.5, 10.0]:
        s = mfl_sigma_R(E_t, 1.0, 100.0)
        im_ex = -(100.0**2 / (E_t**2 + 100.0**2)) * (
            1.0 if E_t == 0.0 else 0.5 * E_t / np.tanh(0.5 * E_t)
        )
        assert abs(np.imag(s) - im_ex) < 1e-12
    dE_chk = 1e-6
    lam_num_chk = -(
        np.real(mfl_sigma_R(dE_chk, 1.0, 100.0)) - np.real(mfl_sigma_R(-dE_chk, 1.0, 100.0))
    ) / (2.0 * dE_chk)
    lam_an_chk = -1.0 / 100.0 + (1.0 / np.pi) * (
        special.digamma(1.0 + 100.0 / (2.0 * np.pi)) + np.euler_gamma
    )
    assert abs(lam_num_chk - lam_an_chk) < 1e-9

    def mfl_sigma1(w, g, L):
        def integrand(u):
            s1 = mfl_sigma_R(u - 0.5 * w, g, L)
            s2 = mfl_sigma_R(u + 0.5 * w, g, L)
            Gsum = -np.imag(s1) - np.imag(s2)
            dRe = w - np.real(s2) + np.real(s1)
            m = max(abs(u), 0.5 * w)
            dt = (
                np.exp(abs(u) - m)
                + np.exp(-abs(u) - m)
                + np.exp(0.5 * w - m)
                + np.exp(-0.5 * w - m)
            )
            wt = (
                -np.expm1(-w) / (w * np.exp(m - 0.5 * w) * dt)
                if w > 1e-8
                else 0.5 / (np.cosh(u) + 1.0)
            )
            return 2.0 * wt * Gsum / (dRe**2 + Gsum**2)

        val, _ = integrate.quad(
            integrand,
            0.0,
            0.5 * w + 25.0,
            points=[0.5 * w] if w > 0.1 else None,
            limit=200,
        )
        return val

    M2_exact = 2.0 * np.pi**2 / (7.0 * special.zeta(3))
    sig0_lim = mfl_sigma1(0.0, 1.0, 1e5)
    assert abs(1.0 / sig0_lim - M2_exact) / M2_exact < 1e-5

    print(f"\n  Causal 2D MFL (L/T = 100; M_2(0)/(g*T) -> 2*pi^2/(7*zeta(3)) = {M2_exact:.6f}):")
    print(
        f"  {'g':>6} | {'1+lam_qp':>8} | {'tau_tr':>7} | {'tau_tr*':>7} | "
        f"{'alpha*':>6} | {'tau_opt':>7} | {'tau_F':>7} | {'1+lam_opt':>9}"
    )
    L_val = 100.0
    for g in [0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0]:
        lam_qp = 1.0 + g * (
            -1.0 / L_val
            + (1.0 / np.pi) * (special.digamma(1.0 + L_val / (2.0 * np.pi)) + np.euler_gamma)
        )
        sig0 = mfl_sigma1(0.0, g, L_val)
        tau_star, _ = integrate.quad(
            lambda w: (2.0 / np.pi) * (1.0 - mfl_sigma1(w, g, L_val) / sig0) / w**2,
            1e-4,
            300.0,
            limit=120,
            epsrel=1e-3,
        )
        tau_star += 2.0 / (np.pi * 300.0)
        w_opt = optimize.brentq(
            lambda w: mfl_sigma1(w, g, L_val) / sig0 - 0.5, 1e-4, 40.0, xtol=1e-4
        )
        F0, _ = integrate.quad(
            lambda w: (1.0 / np.pi)
            * (1.0 if w < 1e-6 else 0.5 * w / np.sinh(0.5 * w))
            * (mfl_sigma1(w, g, L_val) / sig0),
            0.0,
            35.0,
            limit=120,
            epsrel=1e-3,
        )
        tau_F = 0.5 / F0
        tau_tr = sig0
        assert tau_star > tau_star_floor
        assert 1.0 / w_opt > tau_opt_floor
        assert tau_F > 0.5
        print(
            f"  {g:6.2f} | {lam_qp:8.3f} | {tau_tr:7.4f} | {tau_star:7.4f} | {1.0/tau_star:6.3f} | "
            f"{1.0/w_opt:7.4f} | {tau_F:7.4f} | {tau_star/tau_tr:9.4f}"
        )

    print("\n  Strong-coupling (g -> inf) MFL renormalized Planckian coefficient alpha_qp(L/T):")
    for L_ratio in [50.0, 100.0, 500.0, 2000.0]:
        lam_over_g = -1.0 / L_ratio + (1.0 / np.pi) * (
            special.digamma(1.0 + L_ratio / (2.0 * np.pi)) + np.euler_gamma
        )
        alpha_qp = M2_exact / lam_over_g
        assert 1.0 < alpha_qp < 3.0
        print(
            f"    L/T = {L_ratio:6.1f}: alpha_qp(g->inf) = {alpha_qp:.4f} "
            f"(below ceiling {1.0/tau_star_floor:.4f})"
        )

    alpha_ceil = 1.0 / tau_star_floor
    alpha_drude_crit = 2.0 * np.sqrt(3.0)
    expt_ranges = {
        "Bruin et al. (2013) correlated (Sr3Ru2O7, CeCoIn5, Bi2212)": (0.7, 1.1),
        "Bruin et al. (2013) conventional metals (Cu, Au, Al, Pb, Nb)": (0.7, 2.8),
        "Legros et al. (2019) overdoped cuprates (Bi2201, LSCO, Nd-LSCO)": (0.7, 1.2),
        "Grissonnanche et al. (2021) Nd-LSCO ADMR (1.2 +/- 0.4)": (0.8, 1.6),
    }
    print("\n  Experimental benchmark audit:")
    for label, (lo, hi) in expt_ranges.items():
        assert hi < alpha_drude_crit < alpha_ceil
        print(
            f"    [PASS] {label}: alpha in [{lo:.1f}, {hi:.1f}] < "
            f"2*sqrt(3)={alpha_drude_crit:.3f} < pi^3/(7*zeta(3))={alpha_ceil:.3f}"
        )


if __name__ == "__main__":
    verify_theorem_1()
    verify_theorem_2_and_3()
    verify_theorem_4()
    print("\nALL VERIFICATIONS PASSED (EXIT 0).")
