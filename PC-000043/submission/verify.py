#!/usr/bin/env python3
"""
Standalone numerical and operator-algebraic verification suite for PC-000043:
Covariant Equilibrium for Systems with a Fluctuating Gravitational Field.

Verifies all four theorems:
  Suite 1: Classical & Compact-Manifold Obstructions (Theorem 1)
    - Off-shell covariant momentum-map partition function divergence (1911.06224)
    - 4D ADM DeWitt supermetric signature (-,+,+,+,+,+)
    - Exact 2nd variation of -int_{T^3} sqrt(q) R^(3) for TT vs conformal modes
    - 4D Einstein Static Universe Eddington breathing instability (w = 0, 1/3)
  Suite 2: Gravitational Type II_1 / II_inf Equilibrium Classification (Theorem 2)
    - Exact discrete thermofield-double x clock crossed-product realization
    - Trace cyclicity, exact density operator rho = beta_0^{-1} e^{beta_0 q} P(q) Pi
    - Exact operator modular flow sigma_s = alpha_{-(beta_0 - gamma) s}
    - Thermal-time freezing (gamma = beta_0) and reversal (gamma > beta_0)
    - Exact Type II_1 thermodynamics: S_vN(qbar) = 1 - beta_0 qbar + ln(beta_0 qbar),
      three-way temperature equality (Clausius = Modular = Unruh-DeWitt)
    - Finite-band clock [0, E_max] cooling below T_0 (gamma < 0)
    - Noncommutative Umegaki relative entropy & constrained max-entropy uniqueness
    - Type II_inf non-normalizability and QRF spectral convergence condition
  Suite 3: General Modular Kernel, Non-Locality & Fisher-Cramer-Rao Bounds (Theorem 3)
    - Non-exponential exact Type II_1 KMS identity
    - Closed-form Gaussian modular kernel K_Gauss(s, w) = exp(-w^2/(2 sig_E^2) s(s+i))
    - Closed-form Gamma/Tricomi U modular kernel along KMS strip & real thermal time
    - Universal Fisher-information asymptotics & boundary shift delta_beta = -P(0^+)
    - Double bound 1/sig_E^2 <= I_F[P] <= 4 (Delta t_clock)^2 across wavefunction families
  Suite 4: 4D Schwarzschild-de Sitter Backreaction & Semiclassical Tolman Window (Theorem 4)
    - Exact SdS horizon r_c(M), S_c(M), kappa_c(M), beta_c(M), O(mu^3) expansions, First Law
    - Mean-geometry T_gbar(r), mean-lapse T_<N>(r), exact covariance identity
    - Operational Unruh-DeWitt thermometer: exact zero-frequency reconciliation
      T_op(r; 0^+) = <T_loc(r; M)> and finite-frequency non-Planckian distortion
    - Spatial Tolman violation profile, strict positivity for M << M_Nariai, minimum at r = ell/sqrt(3)
    - Semiclassical Tolman window & irreducible O(S_dS^{-1}) quantum-gravitational floor

Dependencies: Python 3 stdlib, numpy, scipy only.
"""
import time
import numpy as np
from scipy import integrate, optimize, special


def run_suite_1():
    print("=" * 72)
    print("SUITE 1: Classical & 4D ADM Compact-Manifold Obstructions (Theorem 1)")
    print("=" * 72)

    # 1a. Off-shell momentum-map partition function divergence (1911.06224)
    # Single-mode cotangent fiber integral int_{-L}^{L} dp_t exp(-b p_t)
    Ls = np.array([2.0, 5.0, 10.0, 20.0])
    for b in [0.0, 0.5, -0.5]:
        vals = np.array([
            2.0 * L if b == 0.0 else (2.0 / b) * np.sinh(b * L)
            for L in Ls
        ])
        assert np.all(np.diff(vals) > 0), f"Non-divergent for b={b}"
        if b != 0.0:
            # Verify numerical quadrature matches analytic (2/b) sinh(b L)
            qval, _ = integrate.quad(lambda p: np.exp(-b * p), -Ls[1], Ls[1])
            assert abs(qval - vals[1]) / vals[1] < 1e-12
    print("[PASS] 1a: Off-shell cotangent fiber integral diverges monotonically for all b in R")

    # 1b. 4D ADM DeWitt supermetric signature (-, +, +, +, +, +) on 20 random 3-metrics
    rng = np.random.default_rng(2026)
    pairs = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]
    basis = []
    for i, j in pairs:
        m = np.zeros((3, 3))
        if i == j:
            m[i, i] = 1.0
        else:
            m[i, j] = m[j, i] = 1.0 / np.sqrt(2.0)
        basis.append(m)

    neg_counts = []
    pos_counts = []
    for _ in range(20):
        A = rng.normal(size=(3, 3))
        q = A.T @ A + 0.5 * np.eye(3)
        Gmat = np.zeros((6, 6))
        for a in range(6):
            for b in range(6):
                pa, pb = basis[a], basis[b]
                Gmat[a, b] = np.einsum('ik,jl,ij,kl->', q, q, pa, pb) - 0.5 * np.einsum('ij,kl,ij,kl->', q, q, pa, pb)
        ev = np.linalg.eigvalsh(Gmat)
        neg_counts.append(int(np.sum(ev < 0)))
        pos_counts.append(int(np.sum(ev > 0)))
    assert all(n == 1 for n in neg_counts) and all(p == 5 for p in pos_counts)
    print("[PASS] 1b-i: 4D ADM DeWitt supermetric G_{ijkl} has exact signature (-,+,+,+,+,+) across 20 random 3-metrics")

    # 1b-ii. Exact 2nd variation of -int_{T^3} sqrt(q) R^(3) d^3x on periodic Fourier grid
    Ngrid = 128
    L = 2.0 * np.pi
    z = np.linspace(0.0, L, Ngrid, endpoint=False)
    dz = L / Ngrid
    k_freqs = np.fft.fftfreq(Ngrid, d=dz) * 2.0 * np.pi

    def d_dz(arr):
        shape = (len(k_freqs),) + (1,) * (arr.ndim - 1)
        return np.fft.ifft(1j * k_freqs.reshape(shape) * np.fft.fft(arr, axis=0), axis=0).real

    def int_sqrtq_R(qg):
        qinv = np.linalg.inv(qg)
        sqrtq = np.sqrt(np.linalg.det(qg))
        dq = np.zeros((Ngrid, 3, 3, 3))
        dq[:, 2, :, :] = d_dz(qg)
        Gamma = 0.5 * (
            np.einsum('nad,nbdc->nabc', qinv, dq)
            + np.einsum('nad,ncbd->nabc', qinv, dq)
            - np.einsum('nad,ndbc->nabc', qinv, dq)
        )
        dGamma = np.zeros((Ngrid, 3, 3, 3, 3))
        dGamma[:, 2, :, :, :] = d_dz(Gamma)
        Ric = (
            np.einsum('naabd->nbd', dGamma)
            - np.einsum('ndaba->nbd', dGamma)
            + np.einsum('naae,nebd->nbd', Gamma, Gamma)
            - np.einsum('nade,neba->nbd', Gamma, Gamma)
        )
        R = np.einsum('nbd,nbd->n', qinv, Ric)
        return float(np.sum(sqrtq * R) * dz * (L ** 2))

    eps = 1e-4
    k_mode = 2.0
    # TT mode: gamma_{01} = gamma_{10} = eps cos(k z)
    qg_TT = np.broadcast_to(np.eye(3), (Ngrid, 3, 3)).copy()
    qg_TT[:, 0, 1] = eps * np.cos(k_mode * z)
    qg_TT[:, 1, 0] = eps * np.cos(k_mode * z)
    val_TT = -int_sqrtq_R(qg_TT) / (eps ** 2)
    exp_TT = +0.25 * (L ** 3) * (k_mode ** 2)
    rel_TT = abs(val_TT - exp_TT) / abs(exp_TT)
    assert rel_TT < 1e-7

    # Conformal mode: q_{ij} = (1 + eps cos(k z))^4 delta_{ij}
    phi4 = (1.0 + eps * np.cos(k_mode * z)) ** 4
    qg_conf = np.zeros((Ngrid, 3, 3))
    qg_conf[:, 0, 0] = qg_conf[:, 1, 1] = qg_conf[:, 2, 2] = phi4
    val_conf = -int_sqrtq_R(qg_conf) / (eps ** 2)
    exp_conf = -4.0 * (L ** 3) * (k_mode ** 2)
    rel_conf = abs(val_conf - exp_conf) / abs(exp_conf)
    assert rel_conf < 1e-7
    print(f"[PASS] 1b-ii: T^3 2nd variation: TT = +{val_TT:.6f} (rel_err={rel_TT:.2e}), Conformal = {val_conf:.6f} (rel_err={rel_conf:.2e})")

    # 1b-iii. Einstein Static Universe (R x S^3) Eddington instability for dust (w=0) and radiation (w=1/3)
    for w, label in [(0.0, "dust"), (1.0 / 3.0, "radiation")]:
        a0 = 1.0
        fourpiG_rho0 = 1.0 / ((1.0 + w) * a0 ** 2)
        Lam3 = (1.0 + 3.0 * w) / (3.0 * (1.0 + w) * a0 ** 2)
        lam = np.sqrt(1.0 + 3.0 * w) / a0

        def rhs(t, y):
            a, da = y
            dda = -(1.0 / 3.0) * (1.0 + 3.0 * w) * fourpiG_rho0 * (a0 / a) ** (3.0 * (1.0 + w)) * a + Lam3 * a
            return [da, dda]

        delta0 = 1e-7
        t_end = 3.0
        sol = integrate.solve_ivp(
            rhs, [0.0, t_end], [a0 * (1.0 + delta0), a0 * delta0 * lam],
            rtol=1e-12, atol=1e-14
        )
        delta_num = (sol.y[0, -1] - a0) / a0
        delta_pred = delta0 * np.exp(lam * t_end)
        rel_err = abs(delta_num - delta_pred) / delta_pred
        assert rel_err < 1e-5
        print(f"[PASS] 1b-iii: ESU ({label}, w={w:.3f}) growth rate lam={lam:.6f}, delta({t_end}) rel_err={rel_err:.2e}")


def run_suite_2():
    print("\n" + "=" * 72)
    print("SUITE 2: Type II_1 / II_inf Equilibrium Classification (Theorem 2)")
    print("=" * 72)

    rng = np.random.default_rng(137)
    beta0 = 1.2
    dE = 1.0
    E_c = np.array([0.0, 1.0, 2.0]) * dE
    d = len(E_c)
    p_c = np.exp(-beta0 * E_c)
    p_c /= p_c.sum()
    dim_qft = d * d
    Psi_c = np.zeros(dim_qft, dtype=complex)
    for n in range(d):
        Psi_c[n * d + n] = np.sqrt(p_c[n])
    H_xi_c = np.kron(np.diag(E_c), np.eye(d)) - np.kron(np.eye(d), np.diag(E_c))
    assert np.linalg.norm(H_xi_c @ Psi_c) < 1e-15

    # Uniform clock grid q_k = k * dq with k in [0, Npos - 1], dq = 0.5 => dE/dq = 2 (exact integer shifts!)
    # Work directly on the compressed Type II_1 subspace Pi H (q >= 0) of dimension dim_qft * Npos.
    dq = 0.5
    Npos = 140  # Q_max = 69.5 => exp(-beta0 * Q_max) ~ 6e-37, exp(-0.5 * Q_max) ~ 8e-16
    q_grid = np.arange(Npos) * dq
    dim = dim_qft * Npos
    shifts = np.round(np.diag(H_xi_c) / dq).astype(int)

    # Exact discrete normalized Type II_1 trace on Pi H
    w_raw = np.exp(-beta0 * q_grid)
    Z_tr = float(np.sum(w_raw))
    w_tr = w_raw / Z_tr

    def build_dressed(a_L, q_max_idx=Npos):
        A_qft = np.kron(a_L, np.eye(d))
        M = np.zeros((dim, dim), dtype=complex)
        for mn in range(dim_qft):
            for mnp in range(dim_qft):
                val = A_qft[mn, mnp]
                if abs(val) < 1e-15:
                    continue
                dk = shifts[mnp] - shifts[mn]  # k = k' + dk
                kp_lo = max(0, -dk)
                kp_hi = min(q_max_idx, q_max_idx - dk)
                if kp_hi <= kp_lo:
                    continue
                kps = np.arange(kp_lo, kp_hi)
                ks = kps + dk
                M[mn * Npos + ks, mnp * Npos + kps] = val
        return M

    def Tr_II1(X, q_max_idx=Npos):
        # Normalized trace on Pi_{[0, q_max]}
        w_sub = w_raw[:q_max_idx] / np.sum(w_raw[:q_max_idx])
        total = 0.0 + 0.0j
        for k in range(q_max_idx):
            sub = X[k::Npos, k::Npos]
            total += w_sub[k] * np.vdot(Psi_c, sub @ Psi_c)
        return total

    # 2a. Trace cyclicity and density operator exactness
    a_L = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    b_L = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    A1 = build_dressed(a_L)
    B1 = build_dressed(b_L)

    tr_AB = Tr_II1(A1 @ B1)
    tr_BA = Tr_II1(B1 @ A1)
    err_cyc = abs(tr_AB - tr_BA)
    assert err_cyc < 1e-14
    print(f"[PASS] 2a: Type II_1 trace cyclicity |Tr(A1 B1) - Tr(B1 A1)| = {err_cyc:.2e}")

    # 2b. Exact modular flow sigma_s^{rho_gamma} == alpha_{-(beta0 - gamma) s} (normal, freeze, reversal)
    s_test = 0.77
    for gamma, tag in [(0.45, "normal (0 < gamma < beta0)"),
                       (beta0, "FREEZE (gamma = beta0)"),
                       (1.90, "REVERSAL (gamma > beta0)")]:
        P_d = np.exp(-gamma * q_grid)
        P_d /= P_d.sum()
        Psi_f = np.kron(Psi_c, np.sqrt(P_d))
        rho_q = Z_tr * np.exp(beta0 * q_grid) * P_d
        rho_mat = np.diag(np.tile(rho_q, dim_qft))

        assert abs(Tr_II1(rho_mat) - 1.0) < 1e-13
        err_dm = abs(Tr_II1(rho_mat @ A1 @ B1) - np.vdot(Psi_f, (A1 @ B1) @ Psi_f))
        assert err_dm < 1e-13

        R_is = np.diag(np.tile(rho_q ** (1j * s_test), dim_qft))
        R_mis = np.diag(np.tile(rho_q ** (-1j * s_test), dim_qft))
        sig_A1 = R_is @ A1 @ R_mis

        beta_eff = beta0 - gamma
        Uk = np.diag(np.exp(-1j * beta_eff * s_test * E_c))
        A1_geom = build_dressed(Uk @ a_L @ Uk.conj().T)
        err_flow = float(np.max(np.abs(sig_A1 - A1_geom)))
        assert err_flow < 1e-13

        # Operational detailed-balance check for ladder operator E_{10} (omega = +dE = 1.0)
        # <Psi,f| a1^dag alpha_t(a1) |Psi,f> vs <Psi,f| alpha_t(a1) a1^dag |Psi,f>
        e_up = np.zeros((d, d), dtype=complex)
        e_up[1, 0] = 1.0  # H_L e_up = (e_up H_L + dE e_up) => omega = +dE
        E1 = build_dressed(e_up)
        G_plus = float(np.vdot(Psi_f, (E1.conj().T @ E1) @ Psi_f).real)
        G_minus = float(np.vdot(Psi_f, (E1 @ E1.conj().T) @ Psi_f).real)
        ratio_db = G_minus / G_plus
        expected_db = np.exp(-beta_eff * dE)
        rel_db = abs(ratio_db - expected_db) / expected_db
        assert rel_db < 1e-13
        print(f"[PASS] 2b ({tag}): beta_eff={beta_eff:+.2f}, flow_err={err_flow:.2e}, detailed_balance_err={rel_db:.2e}")

    # 2b-extra: Exact Type II_1 KMS identity & non-local dispersive modular correlator for a non-exponential state!
    # Use a discrete Gaussian clock centered at q0 = 25.0, sig_E = 4.0 (strictly > 0 on grid, negligible tail at q=0)
    q0_g, sig_g = 25.0, 4.0
    P_g = np.exp(-0.5 * ((q_grid - q0_g) / sig_g) ** 2)
    P_g /= P_g.sum()
    Psi_fg = np.kron(Psi_c, np.sqrt(P_g))
    rq_g = Z_tr * np.exp(beta0 * q_grid) * P_g
    # Check exact KMS <Psi,f| B1 rho A1 rho^{-1} |Psi,f> == <Psi,f| A1 B1 |Psi,f>
    R_g = np.diag(np.tile(rq_g, dim_qft))
    R_ginv = np.diag(np.tile(1.0 / rq_g, dim_qft))
    kms_diff = abs(np.vdot(Psi_fg, (B1 @ R_g @ A1 @ R_ginv) @ Psi_fg) - np.vdot(Psi_fg, (A1 @ B1) @ Psi_fg))
    assert kms_diff < 1e-12
    # Check exact modular 2-point function for creation mode E_{10} (omega = +dE = 1.0) vs K_Gauss(s, +dE)!
    e_up = np.zeros((d, d), dtype=complex)
    e_up[1, 0] = 1.0
    E1_g = build_dressed(e_up)
    s_g = 1.1
    R_gis = np.diag(np.tile(rq_g ** (1j * s_g), dim_qft))
    R_gmis = np.diag(np.tile(rq_g ** (-1j * s_g), dim_qft))
    sig_E1 = R_gis @ E1_g @ R_gmis
    corr_num = np.vdot(Psi_fg, (E1_g.conj().T @ sig_E1) @ Psi_fg)
    corr_0 = np.vdot(Psi_fg, (E1_g.conj().T @ E1_g) @ Psi_fg)
    # Spectral eigenvalue of H_xi on e_up |Psi> is +dE, so correlator / corr_0 = exp(-i*s*beta0*dE) * K_Gauss(s, dE)
    ratio_corr = corr_num / corr_0
    pred_corr = np.exp(-1j * s_g * beta0 * dE) * np.exp(-0.5 * (dE / sig_g) ** 2 * s_g * (s_g + 1j))
    err_disp = abs(ratio_corr - pred_corr)
    assert err_disp < 1e-8
    print(f"[PASS] 2b-extra: Non-exponential Gaussian clock KMS_err={kms_diff:.2e}, dispersive correlator err={err_disp:.2e}, |K|={abs(ratio_corr):.6f} < 1")

    # 2c. Finite-band clock q in [0, E_max] allows cooling below T_0 (gamma < 0, beta_eff > beta0)!
    q_max_idx = 20  # E_max = 19 * 0.5 = 9.5
    gamma_neg = -0.35  # inverted clock => beta_eff = beta0 - (-0.35) = 1.55 > beta0!
    P_band = np.zeros(Npos)
    P_band[:q_max_idx] = np.exp(-gamma_neg * q_grid[:q_max_idx])
    P_band /= P_band.sum()
    Psi_band = np.kron(Psi_c, np.sqrt(P_band))
    e_up = np.zeros((d, d), dtype=complex)
    e_up[1, 0] = 1.0
    E1_band = build_dressed(e_up, q_max_idx=q_max_idx)
    G_plus_b = float(np.vdot(Psi_band, (E1_band.conj().T @ E1_band) @ Psi_band).real)
    G_minus_b = float(np.vdot(Psi_band, (E1_band @ E1_band.conj().T) @ Psi_band).real)
    ratio_band = G_minus_b / G_plus_b
    exp_band = np.exp(-(beta0 - gamma_neg) * dE)
    rel_band = abs(ratio_band - exp_band) / exp_band
    assert rel_band < 1e-13
    print(f"[PASS] 2c: Finite-band clock [0, E_max] cools below T_0 (beta_eff={beta0-gamma_neg:.2f} > beta0={beta0:.2f}), rel_err={rel_band:.2e}")

    # 2d. Exact Type II_1 entropy formula & noncommutative constrained max-entropy uniqueness!
    # Continuum identity S_vN(qbar) = 1 - beta0 * qbar + ln(beta0 * qbar) <= 0, dS/d(-qbar) = beta0 - 1/qbar
    qbars = np.array([0.2, 0.5, 1.0 / beta0, 2.0, 5.0, 15.0])
    for qb in qbars:
        gam = 1.0 / qb
        S_cont = 1.0 - beta0 * qb + np.log(beta0 * qb)
        # Direct quadrature of -beta0 int_0^inf e^{-beta0 q} rho(q) ln rho(q) dq
        # where beta0 e^{-beta0 q} rho(q) = gam e^{-gam q} and ln rho(q) = ln(gam/beta0) + (beta0 - gam) q
        S_quad, _ = integrate.quad(
            lambda q: -gam * np.exp(-gam * q) * (np.log(gam / beta0) + (beta0 - gam) * q),
            0.0, np.inf, epsabs=1e-12, epsrel=1e-12
        )
        assert abs(S_cont - S_quad) < 1e-11
        if abs(qb - 1.0 / beta0) < 1e-12:
            assert abs(S_cont) < 1e-14
        else:
            assert S_cont < 0.0
    print("[PASS] 2d-i: Continuum Type II_1 entropy S_vN(qbar) = 1 - beta0*qbar + ln(beta0*qbar) <= 0 verified")

    # Noncommutative matrix check of constrained max-entropy S_vN(rho) <= S_vN(rho_*) on compressed algebra!
    # Use smaller Npos_nc = 24 so dense matrix exp/eig is instant (~0.1 s total for 15 random non-diagonal states)
    Nnc = 24
    q_nc = np.arange(Nnc) * dq
    dim_nc = dim_qft * Nnc
    w_nc = np.exp(-beta0 * q_nc)
    w_nc /= np.sum(w_nc)
    q_op_nc = np.diag(np.tile(q_nc, dim_qft))

    def build_dressed_nc(a_L):
        A_qft = np.kron(a_L, np.eye(d))
        M = np.zeros((dim_nc, dim_nc), dtype=complex)
        for mn in range(dim_qft):
            for mnp in range(dim_qft):
                val = A_qft[mn, mnp]
                if abs(val) < 1e-15:
                    continue
                dk = shifts[mnp] - shifts[mn]
                kp_lo = max(0, -dk)
                kp_hi = min(Nnc, Nnc - dk)
                if kp_hi <= kp_lo:
                    continue
                kps = np.arange(kp_lo, kp_hi)
                ks = kps + dk
                M[mn * Nnc + ks, mnp * Nnc + kps] = val
        return M

    def Tr_nc(X):
        tot = 0.0 + 0.0j
        for k in range(Nnc):
            sub = X[k::Nnc, k::Nnc]
            tot += w_nc[k] * np.vdot(Psi_c, sub @ Psi_c)
        return tot

    min_gap = np.inf
    max_rel_ent_err = 0.0
    for trial in range(15):
        # Construct non-commuting Hermitian generator X in the Type II_1 algebra:
        # X = hat(H_rand) + c * q_op_nc
        H_rand = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
        H_rand = 0.35 * (H_rand + H_rand.conj().T)
        c_shift = rng.uniform(-0.4, 0.4)
        X = build_dressed_nc(H_rand) + c_shift * q_op_nc
        # Verify X is strictly non-diagonal (non-commuting with q_op_nc)
        assert np.linalg.norm(X @ q_op_nc - q_op_nc @ X) > 1e-3
        evals_X, evecs_X = np.linalg.eigh(X)
        # Shift eigenvalues to avoid overflow
        evals_X_s = evals_X - np.max(evals_X)
        expX = (evecs_X * np.exp(evals_X_s)) @ evecs_X.conj().T
        Z_X = Tr_nc(expX).real
        rho = expX / Z_X
        log_rho = (evecs_X * (evals_X_s - np.log(Z_X))) @ evecs_X.conj().T
        S_rho = -Tr_nc(rho @ log_rho).real
        qbar = Tr_nc(rho @ q_op_nc).real

        # Find unique discrete Gibbs maximizer rho_* = Z_*^{-1} e^{lam * q} matching qbar
        def mean_q_of_lam(lam):
            lw = -beta0 * q_nc + lam * q_nc
            lw -= np.max(lw)
            p = np.exp(lw)
            p /= p.sum()
            return float(np.sum(p * q_nc)) - qbar

        lam_star = optimize.brentq(mean_q_of_lam, -5.0, 5.0, xtol=1e-14)
        lw = (-beta0 + lam_star) * q_nc
        lw_max = np.max(lw)
        Z_star = float(np.sum(w_nc * np.exp(lam_star * q_nc)))
        rho_star_diag = np.exp(lam_star * q_nc) / Z_star
        log_rho_star = np.diag(np.tile(lam_star * q_nc - np.log(Z_star), dim_qft))
        S_star = -float(np.sum(w_nc * rho_star_diag * (lam_star * q_nc - np.log(Z_star))))
        rel_ent = Tr_nc(rho @ (log_rho - log_rho_star)).real
        gap = S_star - S_rho
        assert gap > 1e-6, f"Max-entropy violated: gap={gap}"
        err_id = abs(gap - rel_ent)
        max_rel_ent_err = max(max_rel_ent_err, err_id)
        min_gap = min(min_gap, gap)

    assert max_rel_ent_err < 1e-12
    print(f"[PASS] 2d-ii: Noncommutative Type II_1 max-entropy across 15 entangled states: min(S_*-S)={min_gap:.4e} > 0, |Delta S - S(rho||rho_*)|={max_rel_ent_err:.2e}")


def run_suite_3():
    print("\n" + "=" * 72)
    print("SUITE 3: Modular Kernel, Non-Locality & Fisher-Cramer-Rao Bounds (Theorem 3)")
    print("=" * 72)

    # 3a. Closed-form Gaussian kernel K_Gauss(s, w) = exp(-w^2/(2 sig_E^2) s(s+i))
    sig_E = 1.4
    q0 = 3.2
    for w in [-1.5, 0.7, 2.3]:
        for s in [0.0, 0.9, -1.4]:
            def integrand(q):
                lp1 = -0.5 * ((q - q0) / sig_E) ** 2 - 0.5 * np.log(2.0 * np.pi * sig_E ** 2)
                lp2 = -0.5 * ((q - w - q0) / sig_E) ** 2 - 0.5 * np.log(2.0 * np.pi * sig_E ** 2)
                return np.exp((1.0 - 1j * s) * lp1 + 1j * s * lp2)
            re_v, _ = integrate.quad(lambda q: integrand(q).real, -np.inf, np.inf, epsabs=1e-12, epsrel=1e-12)
            im_v, _ = integrate.quad(lambda q: integrand(q).imag, -np.inf, np.inf, epsabs=1e-12, epsrel=1e-12)
            K_num = re_v + 1j * im_v
            K_exact = np.exp(-0.5 * (w / sig_E) ** 2 * s * (s + 1j))
            assert abs(K_num - K_exact) < 1e-11
    print("[PASS] 3a: Exact Gaussian modular kernel K_Gauss(s, w) = exp(-w^2/(2 sig_E^2) s(s+i)) verified to <1e-11")

    # 3b. Type II_1 Gamma distribution P_{alpha, gamma}(q): Tricomi U along KMS strip s = -i*tau, tau in [0, 1]
    # and exact KMS boundary values at tau = 0 and tau = 1
    max_tricomi_err = 0.0
    for alpha in [1.0, 2.5, 5.0]:
        gamma = 1.3
        for w in [0.6, 1.8]:
            for tau in [0.0, 0.25, 0.5, 0.75, 1.0]:
                # Direct integral for s = -i*tau (so 1-is = 1-tau, is = tau)
                def int_tau(q):
                    lp1 = alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q) - gamma * q
                    lp2 = alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q - w) - gamma * (q - w)
                    return np.exp((1.0 - tau) * lp1 + tau * lp2)
                K_num, _ = integrate.quad(int_tau, w, np.inf, epsabs=1e-12, epsrel=1e-12, limit=200)
                # Closed-form Tricomi U:
                a_arg = 1.0 + (alpha - 1.0) * tau
                b_arg = alpha + 1.0
                z_arg = gamma * w
                K_tri = np.exp(special.gammaln(a_arg) - special.gammaln(alpha)) * (z_arg ** alpha) * np.exp(-z_arg * (1.0 - tau)) * special.hyperu(a_arg, b_arg, z_arg)
                max_tricomi_err = max(max_tricomi_err, abs(K_num - K_tri))
                if tau == 1.0:
                    assert abs(K_tri - 1.0) < 1e-12  # Exact Type II_1 KMS at s = -i!
                if tau == 0.0:
                    assert abs(K_tri - special.gammaincc(alpha, z_arg)) < 1e-12
    assert max_tricomi_err < 1e-10
    print(f"[PASS] 3b: Type II_1 Gamma/Tricomi U modular kernel along KMS strip s=-i*tau (max_err={max_tricomi_err:.2e})")

    # 3c. Universal Fisher-information asymptotics & boundary-kink linear shift delta_beta = -P(0^+)
    # (i) Smooth vanishing at boundary: Gamma(alpha=8, gamma=1.5), I_F = gamma^2/(alpha-2)
    alpha, gamma = 8.0, 1.5
    I_F_exact = (gamma ** 2) / (alpha - 2.0)
    w_s = 1e-3
    s_t = 1.15
    def int_g(q):
        lp1 = alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q) - gamma * q
        lp2 = alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q - w_s) - gamma * (q - w_s)
        return np.exp((1.0 - 1j * s_t) * lp1 + 1j * s_t * lp2)
    re_v, _ = integrate.quad(lambda q: int_g(q).real, w_s, np.inf, epsabs=1e-13, epsrel=1e-13, limit=200)
    im_v, _ = integrate.quad(lambda q: int_g(q).imag, w_s, np.inf, epsabs=1e-13, epsrel=1e-13, limit=200)
    K_num = re_v + 1j * im_v
    K_pred = 1.0 - 0.5 * I_F_exact * (w_s ** 2) * s_t * (s_t + 1j)
    rel_F = abs((K_num - 1.0) - (K_pred - 1.0)) / abs(K_pred - 1.0)
    assert rel_F < 1e-3
    print(f"[PASS] 3c-i: Universal Fisher asymptotics 1 - (I_F/2) w^2 s(s+i) (Gamma alpha=8, rel_err={rel_F:.2e})")

    # (ii) Nonzero boundary value P(0^+) > 0: half-Gaussian P(q) = sqrt(2/(pi sig^2)) exp(-q^2/(2 sig^2)) Theta(q)
    # P(0^+) = sqrt(2/pi) / sig => leading O(w) imaginary phase of K_P(s, w)/K_P(0, w) is +i*s*P(0^+)*w!
    sig_hg = 2.0
    P0_plus = np.sqrt(2.0 / np.pi) / sig_hg
    w_b = 1e-4
    s_b = 0.8
    def int_hg(q):
        lp1 = 0.5 * np.log(2.0 / (np.pi * sig_hg ** 2)) - 0.5 * (q / sig_hg) ** 2
        lp2 = 0.5 * np.log(2.0 / (np.pi * sig_hg ** 2)) - 0.5 * ((q - w_b) / sig_hg) ** 2
        return np.exp((1.0 - 1j * s_b) * lp1 + 1j * s_b * lp2)
    re_b, _ = integrate.quad(lambda q: int_hg(q).real, w_b, np.inf, epsabs=1e-12, epsrel=1e-12)
    im_b, _ = integrate.quad(lambda q: int_hg(q).imag, w_b, np.inf, epsabs=1e-12, epsrel=1e-12)
    K0_b = special.erfc(w_b / (np.sqrt(2.0) * sig_hg))
    # Linear phase slope d/dw [Im(K(s,w)/K(0,w))] = s * P(0^+)
    phase_num = (im_b / K0_b) / (s_b * w_b)
    rel_b = abs(phase_num - P0_plus) / P0_plus
    assert rel_b < 1e-3
    print(f"[PASS] 3c-ii: Boundary-kink modular-speed shift delta_beta = -P(0^+) (half-Gaussian, rel_err={rel_b:.2e})")

    # 3d. Double-sided universal bound: 1/sig_E^2 <= I_F[P] <= 4 (Delta t_clock)^2
    # Test on 4 clock wavefunctions f(q) on a fine FFT grid
    N_f = 4096
    Lq = 60.0
    q_ax = np.linspace(-Lq / 2.0, Lq / 2.0, N_f, endpoint=False)
    dq_f = Lq / N_f
    p_ax = np.fft.fftfreq(N_f, d=dq_f) * 2.0 * np.pi

    def check_clock_bounds(f_q, name, expect_sat=False):
        norm = np.sqrt(np.sum(np.abs(f_q) ** 2) * dq_f)
        f_q = f_q / norm
        P_q = np.abs(f_q) ** 2
        q_mean = float(np.sum(q_ax * P_q) * dq_f)
        sig_E2 = float(np.sum(((q_ax - q_mean) ** 2) * P_q) * dq_f)
        # Derivative via FFT
        f_hat = np.fft.fft(f_q)
        df_q = np.fft.ifft(1j * p_ax * f_hat)
        # p_mean = <f | -i d/dq | f>, p2_mean = <f | -d^2/dq^2 | f> = int |f'|^2 dq
        p_mean = float(np.sum(np.conj(f_q) * (-1j * df_q)).real * dq_f)
        p2_mean = float(np.sum(np.abs(df_q) ** 2) * dq_f)
        dt2 = p2_mean - p_mean ** 2
        # Fisher information I_F[P] = 4 int (d/dq sqrt(P))^2 dq
        r_q = np.abs(f_q)
        dr_q = np.fft.ifft(1j * p_ax * np.fft.fft(r_q)).real
        I_F = float(4.0 * np.sum(dr_q ** 2) * dq_f)
        lower = 1.0 / sig_E2
        upper = 4.0 * dt2
        assert lower <= I_F + 1e-10 and I_F <= upper + 1e-10
        if expect_sat:
            assert abs(I_F - lower) / lower < 1e-10 and abs(upper - I_F) / I_F < 1e-10
        print(f"  {name:28s}: 1/sig_E^2={lower:.6f} <= I_F={I_F:.6f} <= 4(Dt)^2={upper:.6f}")

    # (1) Minimum-uncertainty Gaussian (saturates both!)
    check_clock_bounds(np.exp(-0.25 * (q_ax ** 2) / 1.5 ** 2), "Min-uncertainty Gaussian", expect_sat=True)
    # (2) Chirped Gaussian (saturates lower, strictly below upper!)
    check_clock_bounds(np.exp(-0.25 * (q_ax ** 2) / 1.5 ** 2 + 0.3j * (q_ax ** 2)), "Chirped Gaussian")
    # (3) Shifted smooth Gamma-like (alpha=6) (strictly above lower, saturates upper since real!)
    q_sh = np.maximum(q_ax + 15.0, 0.0)
    check_clock_bounds((q_sh ** 2.5) * np.exp(-0.4 * q_sh) * (q_ax > -15.0), "Real Gamma (alpha=6)")
    # (4) Bimodal complex superposition (strictly inside both!)
    check_clock_bounds(
        (np.exp(-0.5 * ((q_ax - 2.0) / 1.2) ** 2) + np.exp(-0.5 * ((q_ax + 2.0) / 1.2) ** 2)) * np.exp(0.15j * q_ax ** 2),
        "Bimodal chirped state"
    )
    print("[PASS] 3d: Double-sided universal Fisher-Cramer-Rao bound verified across all 4 clock families")


def run_suite_4():
    print("\n" + "=" * 72)
    print("SUITE 4: 4D Schwarzschild-de Sitter Backreaction & Tolman Window (Theorem 4)")
    print("=" * 72)

    ell = 1.0
    G = 1.0
    M_nariai = ell / (3.0 * np.sqrt(3.0) * G)

    def rc_exact(M):
        if M == 0.0:
            return ell
        return optimize.brentq(
            lambda r: 1.0 - 2.0 * G * M / r - (r / ell) ** 2,
            ell / np.sqrt(3.0) + 1e-13, ell + 1e-13, xtol=1e-15
        )

    def kappa_c(M):
        rc = rc_exact(M)
        return rc / (ell ** 2) - G * M / (rc ** 2)

    def beta_c(M):
        return 2.0 * np.pi / kappa_c(M)

    def T_c(M):
        return kappa_c(M) / (2.0 * np.pi)

    def S_c(M):
        rc = rc_exact(M)
        return np.pi * (rc ** 2) / G

    # 4a. Exact First Law & O(mu^4) expansions for r_c, S_c, kappa_c, beta_c
    mu_test = 1e-3
    M_test = mu_test * ell / G
    rc_num = rc_exact(M_test)
    rc_ser = ell * (1.0 - mu_test - 1.5 * mu_test ** 2 - 4.0 * mu_test ** 3 - (105.0 / 8.0) * mu_test ** 4)
    assert abs(rc_num - rc_ser) < 1e-13

    Sc_num = S_c(M_test)
    Sc_ser = (np.pi * ell ** 2 / G) * (1.0 - 2.0 * mu_test - 2.0 * mu_test ** 2 - 5.0 * mu_test ** 3 - 16.0 * mu_test ** 4)
    assert abs(Sc_num - Sc_ser) < 1e-12

    bc_num = beta_c(M_test)
    bc_ser = 2.0 * np.pi * ell * (1.0 + 2.0 * mu_test + 7.5 * mu_test ** 2 + 32.0 * mu_test ** 3)
    assert abs(bc_num - bc_ser) / bc_num < 1e-9

    # First law dS_c/dM = -beta_c(M) across M up to 0.8 * M_nariai
    max_fl_err = 0.0
    for frac in [0.01, 0.1, 0.4, 0.8]:
        M0 = frac * M_nariai
        dM = 1e-7
        dS = (S_c(M0 + dM) - S_c(M0 - dM)) / (2.0 * dM)
        max_fl_err = max(max_fl_err, abs(dS + beta_c(M0)) / beta_c(M0))
    assert max_fl_err < 1e-8
    print(f"[PASS] 4a: 4D SdS series expansions & exact First Law dS_c/dM = -beta_c(M) (max_rel_err={max_fl_err:.2e})")

    # 4b. Mean-geometry T_gbar(r), mean-lapse T_<N>(r), covariance identity & operational UDW thermometer
    Mbar = 0.02
    sigM = 1e-3
    xs, ws = np.polynomial.hermite.hermgauss(35)
    ws_n = ws / np.sqrt(np.pi)
    Ms = Mbar + np.sqrt(2.0) * sigM * xs

    h = 1e-5
    Tc0 = T_c(Mbar)
    Tc1 = (T_c(Mbar + h) - T_c(Mbar - h)) / (2.0 * h)
    Tc2 = (T_c(Mbar + h) - 2.0 * Tc0 + T_c(Mbar - h)) / (h ** 2)
    bc0 = beta_c(Mbar)
    bc1 = (beta_c(Mbar + h) - beta_c(Mbar - h)) / (2.0 * h)
    bc2 = (beta_c(Mbar + h) - 2.0 * bc0 + beta_c(Mbar - h)) / (h ** 2)

    r_vals = np.array([0.2, 0.35, 1.0 / np.sqrt(3.0), 0.75, 0.88]) * ell
    max_Tg_err = 0.0
    max_TN_err = 0.0
    max_cov_err = 0.0
    max_op0_err = 0.0
    max_opw_err = 0.0

    for r in r_vals:
        f0 = 1.0 - 2.0 * G * Mbar / r - (r / ell) ** 2
        fM = 1.0 - 2.0 * G * Ms / r - (r / ell) ** 2
        N_M = np.sqrt(fM)
        Tc_M = np.array([T_c(m) for m in Ms])
        Tloc_M = Tc_M / N_M
        bloc_M = 1.0 / Tloc_M

        mean_Tloc = float(np.sum(ws_n * Tloc_M))
        mean_N = float(np.sum(ws_n * N_M))
        mean_Tc = float(np.sum(ws_n * Tc_M))
        mean_bloc = float(np.sum(ws_n * bloc_M))
        var_bloc = float(np.sum(ws_n * (bloc_M - mean_bloc) ** 2))

        # (i) Mean-geometry Tolman product T_gbar(r) = <T_loc> sqrt(f0) relative to T_c(Mbar)
        dTg_num = (mean_Tloc * np.sqrt(f0)) / Tc0 - 1.0
        dTg_pred = (Tc2 / (2.0 * Tc0) + (Tc1 / Tc0) * G / (r * f0) + 1.5 * (G / (r * f0)) ** 2) * sigM ** 2
        assert dTg_num > 0.0  # Strictly > T_c(Mbar) everywhere in static patch!
        max_Tg_err = max(max_Tg_err, abs(dTg_num - dTg_pred) / abs(dTg_pred))

        # (ii) Mean-lapse Tolman product T_<N>(r) = <T_loc> <sqrt(f)> relative to <T_c(M)>
        # Exact r-dependent deviation (T_<N> - <T_c>)/T_c(Mbar) == -Cov(T_loc, sqrt(f))/T_c(Mbar) > 0!
        dTN_num = (mean_Tloc * mean_N - mean_Tc) / Tc0
        dTN_pred = ((Tc1 / Tc0) * G / (r * f0) + 1.0 * (G / (r * f0)) ** 2) * sigM ** 2
        assert dTN_num > 0.0  # Strictly > <T_c(M)> everywhere in static patch!
        max_TN_err = max(max_TN_err, abs(dTN_num - dTN_pred) / abs(dTN_pred))

        # (iii) Exact covariance identity: <T_loc><N> - <T_c> == -Cov(T_loc, N)
        cov_TN = float(np.sum(ws_n * (Tloc_M - mean_Tloc) * (N_M - mean_N)))
        max_cov_err = max(max_cov_err, abs((mean_Tloc * mean_N - mean_Tc) + cov_TN))
        assert cov_TN < 0.0  # Strict negative covariance => <T_loc><N> > <T_c>!

        # (iv) Exact operational UDW thermometer at Omega -> 0^+ and finite Omega
        # Planckian conformal scalar response: F_+ = 1/(exp(b*Om)-1), F_- = 1/(1-exp(-b*Om))
        Om_zero = 1e-6
        Fp_0 = float(np.sum(ws_n / np.expm1(bloc_M * Om_zero)))
        Fm_0 = float(np.sum(ws_n / (-np.expm1(-bloc_M * Om_zero))))
        beta_op_0 = -np.log(Fp_0 / Fm_0) / Om_zero
        T_op_0 = 1.0 / beta_op_0
        max_op0_err = max(max_op0_err, abs(T_op_0 - mean_Tloc) / mean_Tloc)

        # Finite probe frequency Om_loc = 1.5 / mean_bloc
        Om_fin = 1.5 / mean_bloc
        Fp_f = float(np.sum(ws_n / np.expm1(bloc_M * Om_fin)))
        Fm_f = float(np.sum(ws_n / (-np.expm1(-bloc_M * Om_fin))))
        beta_op_f = -np.log(Fp_f / Fm_f) / Om_fin
        x_dim = mean_bloc * Om_fin
        # Exact O(sigM^2) frequency shift beta_op(Om) - beta_op(0^+)
        shift_num = beta_op_f - beta_op_0
        shift_pred = -(0.5 * Om_fin / np.tanh(0.5 * x_dim) - 1.0 / mean_bloc) * var_bloc
        assert shift_num < 0.0  # Apparent temperature strictly increases with frequency!
        max_opw_err = max(max_opw_err, abs(shift_num - shift_pred) / abs(shift_pred))

    assert max_Tg_err < 2e-3 and max_TN_err < 2e-3 and max_cov_err < 1e-15
    assert max_op0_err < 1e-10 and max_opw_err < 5e-3
    print(f"[PASS] 4b-i: SdS Tolman deviations: T_gbar rel_err={max_Tg_err:.2e}, T_<N> rel_err={max_TN_err:.2e}, cov_err={max_cov_err:.2e}")
    print(f"[PASS] 4b-ii: Operational UDW thermometer: T_op(0^+)=<T_loc> err={max_op0_err:.2e}, finite-Om shift err={max_opw_err:.2e}")

    # 4c. Spatial profile at Mbar = 0: strictly positive everywhere on (0, ell), unique minimum at u_* = 1/sqrt(3)
    u_grid = np.linspace(0.05, 0.95, 901)
    # Dimensionless r-dependent coefficient of (G*sigM/ell)^2 in T_gbar/T0 - 1:
    # C_r(u) = (3 - 4 u(1-u^2)) / (2 u^2 (1-u^2)^2)
    C_r = (3.0 - 4.0 * u_grid * (1.0 - u_grid ** 2)) / (2.0 * (u_grid ** 2) * ((1.0 - u_grid ** 2) ** 2))
    assert np.all(C_r > 0.0)
    u_min = u_grid[np.argmin(C_r)]
    u_star = 1.0 / np.sqrt(3.0)
    assert abs(u_min - u_star) < 1e-3
    C_min_exact = (3.0 - 8.0 / (3.0 * np.sqrt(3.0))) / (2.0 * (4.0 / 27.0))
    C_total_min = C_min_exact - 3.5  # = 53/8 - 3*sqrt(3)
    assert abs(C_total_min - (53.0 / 8.0 - 3.0 * np.sqrt(3.0))) < 1e-13
    print(f"[PASS] 4c: Spatial Tolman violation strictly positive on (0, ell), min at u={u_min:.4f} (1/sqrt(3)={u_star:.4f}), C_r,min={C_min_exact:.4f}, C_tot,min={C_total_min:.4f}")

    # 4d. Semiclassical Tolman window & irreducible O(S_dS^{-1}) floor
    # Test S_dS = pi * ell^2 / (G * hbar) = 1e8 (ell = 1, hbar = 1, G = pi * 1e-8)
    S_dS = 1e8
    G_sc = np.pi / S_dS
    beta0_sc = 2.0 * np.pi * ell
    u_0 = 1.0 / np.sqrt(3.0)
    r_0 = u_0 * ell
    f_0 = 1.0 - u_0 ** 2
    # Total fractional Tolman error: eps_mod(sigE) + eps_back(sigE)
    # eps_mod = 1 / (2 (beta0 sigE)^2), eps_back = 1.5 (G sigE / (r0 f0))^2
    def total_err(sigE):
        return 0.5 / ((beta0_sc * sigE) ** 2) + 1.5 * ((G_sc * sigE) / (r_0 * f_0)) ** 2

    res = optimize.minimize_scalar(lambda log_s: total_err(np.exp(log_s)), bounds=(-5, 15), method='bounded')
    sigE_opt_num = np.exp(res.x)
    # Analytic optimum: d/ds [A/s^2 + B s^2] = 0 => s_opt = (A/B)^{1/4}, err_min = 2 sqrt(A B)
    A = 0.5 / (beta0_sc ** 2)
    B = 1.5 * (G_sc / (r_0 * f_0)) ** 2
    sigE_opt_an = (A / B) ** 0.25
    err_min_an = 2.0 * np.sqrt(A * B)
    # Check err_min_an = sqrt(3)/(2 * u_0 * f_0) * (1 / S_dS) = (9/4) / S_dS
    err_min_exact = (9.0 / 4.0) / S_dS
    assert abs(sigE_opt_num - sigE_opt_an) / sigE_opt_an < 1e-6
    assert abs(res.fun - err_min_exact) / err_min_exact < 1e-6
    print(f"[PASS] 4d: Semiclassical Tolman window at r=ell/sqrt(3), S_dS={S_dS:.0e}: sigE_opt={sigE_opt_an:.3f}, eps_min={res.fun:.4e} == (9/4)/S_dS")


def main():
    t0 = time.perf_counter()
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 72)
    print(f"ALL 4 VERIFICATION SUITES PASSED IN {dt:.2f} s")
    print("=" * 72)


if __name__ == "__main__":
    main()
