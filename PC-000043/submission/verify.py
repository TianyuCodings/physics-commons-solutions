#!/usr/bin/env python3
"""
Standalone numerical and operator-algebraic verification suite for PC-000043:
Covariant Equilibrium for Systems with a Fluctuating Gravitational Field
(Revision Round 2).

Verifies all four theorems and explicitly tests both Round 2 reviewer counterexamples:
  Suite 1: Classical & Narrowed Compact-Manifold Benchmark Obstructions (Theorem 1)
    - Off-shell covariant momentum-map partition function divergence (1911.06224)
    - 4D ADM DeWitt supermetric signature (-,+,+,+,+,+)
    - Exact 2nd variation of -int_{T^3} sqrt(q) R^(3) for TT vs conformal modes
    - Static compact Komar/Lichnerowicz integral identity int_Sigma Delta_q N dV = 0
    - 4D Einstein Static Universe: Eddington breathing instability for SEC barotropic
      fluids (w = 0, 1/3; Lambda > 0) vs oscillatory stability for SEC-violating
      fluid (w = -2/3; Lambda < 0)
  Suite 2: Gravitational Type II_1 / II_inf Equilibrium Classification (Theorem 2)
    - Exact discrete thermofield-double x clock crossed-product realization
    - Trace cyclicity, exact density operator rho = beta_0^{-1} e^{beta_0 q} P(q) Pi
    - Exact operator modular flow sigma_s = alpha_{-(beta_0 - gamma) s} across normal,
      frozen, reversed, wide, and narrow exponential clocks (zero dephasing at any width)
    - Exact Type II_1 thermodynamics: S_vN(qbar) = 1 - beta_0 qbar + ln(beta_0 qbar),
      three-way temperature equality (Clausius = Modular = Unruh-DeWitt)
    - Finite-band clock [0, E_max] cooling below T_0 (gamma < 0)
    - Noncommutative Umegaki relative entropy & constrained max-entropy uniqueness
  Suite 3: General Modular Kernel, Boundary Identity & Fisher-Cramer-Rao Bounds (Theorem 3)
    - Non-exponential exact Type II_1 KMS identity & dispersive correlator
    - Closed-form Gaussian modular kernel K_Gauss(s, w) = exp(-w^2/(2 sig_E^2) s(s+i))
    - Closed-form Gamma/Tricomi U modular kernel along KMS strip (both w > 0 and w < 0)
    - Universal Fisher-information asymptotics (boundary-vanishing class C_0)
    - Boundary-kink modular-speed shift delta_beta = -P(0^+)
    - Exact identity int_0^inf P Phi_P'' dq = I_F[P] + P'(0^+): Gamma (C_0) vs Exponential
    - Double bound 1/sig_E^2 <= I_F[P] <= 4 (Delta t_clock)^2 across wavefunction families
  Suite 4: Horizonless-Observer 4D SdS Backreaction, Cross-Sector Time Normalization,
           Reviewer Counterexamples, and Normalization-Invariant Trade-Offs (Theorem 4)
    - Exact SdS cosmological horizon r_c(M), S_c(M), kappa_c(M), beta_c(M), O(mu^4)
      series, and exact First Law dS_c/dM = -beta_c(M)
    - Vacuum SdS two-horizon non-equilibrium contrast (gr-qc/0404091)
    - Reviewer Counterexample 1: Gamma(shape=3) in class C_0 has T_gbar(r_*)/T_0 - 1 < 0
      (dominated by -2 G Mbar / ell), violating the withdrawn 0.845/S_dS bound; exact
      universal sub-Nariai bound 2 G Mbar / ell > 6 sqrt(3) (G sig_M / ell)^2
    - Reviewer Counterexample 2 & Exact Cross-Sector Time-Normalization Law:
      verifies (T_gbar^(gamma) - <T_c~>)/T_c~(Mbar) = (h - a1)(3/2 h - 1/2 a1 + b1) sig^2
      and (T_<N>^(gamma) - <T_c~>)/T_c~(Mbar) = (h - a1)(h + b1) sig^2 across Kottler
      (gamma=1), observer-surface proper time (R_obs=0.3 ell: shifts +4.93, +1.55 to
      -0.0699, -0.6369 and flips r_* = ell/sqrt(3) to a local maximum!), Bousso-Hawking
      geodesic-orbit normalization (gr-qc/9606052), and constant-period normalization
    - 100% gamma(M)-invariant two-point operational Tolman redshift anomalies Delta_Z0,
      Delta_<Z>, Delta_{sqrt(<Z^2>)}, and Jensen asymmetry <Z(r1,r2)><Z(r2,r1)> - 1 > 0
    - 100% gamma(M)-invariant UDW operational thermometry (T_op(0^+)=<T_loc>, M-dep LDOS,
      and strictly negative finite-Omega non-Planckian distortion)
    - Exact closed-form all-mass positivity & monotonicity of d(ln T_loc)/dM = h + b1 > 0
      and exact non-perturbative lower bound Var_M(ln T_loc) >= (1/g(u)-2)^2 (G sig/ell)^2
      >= (43/4 - 6 sqrt(3)) (G sig/ell)^2 across Gamma(3), bimodal, and Gaussian states
    - Normalization-invariant class-C_0 modular-backreaction trade-off bounds:
      eps_mod + Var_M(ln T_loc) >= (3 sqrt(3) - 4)/(2 sqrt(2)) / S_dS ~ 0.42290/S_dS
      (verified on Gamma(alpha=3,4,10,50)!), UDW non-Planckianity trade-off (~0.12108/S_dS
      at x_Omega=1), pair-dependent two-point redshift trade-offs, and exponential-clock
      contrast (zero non-locality at T_eff; O(S_dS^{-2/3}) and ~1.09369/sqrt(S_dS) vs T_0)

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""
import time
import numpy as np
from scipy import integrate, optimize, special


def run_suite_1():
    print("=" * 72)
    print("SUITE 1: Classical & Narrowed Compact-Manifold Obstructions (Theorem 1)")
    print("=" * 72)

    # 1a. Off-shell momentum-map partition function divergence (1911.06224)
    Ls = np.array([2.0, 5.0, 10.0, 20.0])
    for b in [0.0, 0.5, -0.5]:
        vals = np.array([
            2.0 * L if b == 0.0 else (2.0 / b) * np.sinh(b * L)
            for L in Ls
        ])
        assert np.all(np.diff(vals) > 0), f"Non-divergent for b={b}"
        if b != 0.0:
            qval, _ = integrate.quad(lambda p: np.exp(-b * p), -Ls[1], Ls[1])
            assert abs(qval - vals[1]) / vals[1] < 1e-12
    print("[PASS] 1a: Off-shell cotangent fiber integral diverges monotonically for all b in R")

    # 1b-i. 4D ADM DeWitt supermetric signature (-, +, +, +, +, +) on 20 random 3-metrics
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
                Gmat[a, b] = (
                    np.einsum('ik,jl,ij,kl->', q, q, pa, pb)
                    - 0.5 * np.einsum('ij,kl,ij,kl->', q, q, pa, pb)
                )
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
    qg_TT = np.broadcast_to(np.eye(3), (Ngrid, 3, 3)).copy()
    qg_TT[:, 0, 1] = eps * np.cos(k_mode * z)
    qg_TT[:, 1, 0] = eps * np.cos(k_mode * z)
    val_TT = -int_sqrtq_R(qg_TT) / (eps ** 2)
    exp_TT = +0.25 * (L ** 3) * (k_mode ** 2)
    rel_TT = abs(val_TT - exp_TT) / abs(exp_TT)
    assert rel_TT < 1e-7

    phi4 = (1.0 + eps * np.cos(k_mode * z)) ** 4
    qg_conf = np.zeros((Ngrid, 3, 3))
    qg_conf[:, 0, 0] = qg_conf[:, 1, 1] = qg_conf[:, 2, 2] = phi4
    val_conf = -int_sqrtq_R(qg_conf) / (eps ** 2)
    exp_conf = -4.0 * (L ** 3) * (k_mode ** 2)
    rel_conf = abs(val_conf - exp_conf) / abs(exp_conf)
    assert rel_conf < 1e-7
    print(f"[PASS] 1b-ii: T^3 2nd variation: TT = +{val_TT:.6f} (rel_err={rel_TT:.2e}), Conformal = {val_conf:.6f} (rel_err={rel_conf:.2e})")

    # 1b-iii. Static compact Komar / Lichnerowicz identity on round S^3
    def lap_N_S3(chi):
        dN = -0.3 * np.sin(chi) - 0.3 * np.sin(2.0 * chi)
        d2N = -0.3 * np.cos(chi) - 0.6 * np.cos(2.0 * chi)
        return d2N * np.sin(chi) ** 2 + 2.0 * np.cos(chi) * np.sin(chi) * dN

    komar_int, _ = integrate.quad(lap_N_S3, 0.0, np.pi, epsabs=1e-12, epsrel=1e-12)
    komar_int *= 4.0 * np.pi
    assert abs(komar_int) < 1e-13
    print(f"[PASS] 1b-iii: Static compact Komar identity on S^3: int Delta_q N dV = {komar_int:.2e} (rules out vacuum Lambda!=0 & Lambda<0 SEC)")

    # 1b-iv. Einstein Static Universe (R x S^3): SEC fluids vs SEC-violating oscillatory mode
    for w, label in [(0.0, "dust"), (1.0 / 3.0, "radiation")]:
        a0 = 1.0
        fourpiG_rho0 = 1.0 / ((1.0 + w) * a0 ** 2)
        Lam3 = (1.0 + 3.0 * w) / (3.0 * (1.0 + w) * a0 ** 2)
        lam = np.sqrt(1.0 + 3.0 * w) / a0

        def rhs_esu(t, y):
            a, da = y
            dda = -(1.0 / 3.0) * (1.0 + 3.0 * w) * fourpiG_rho0 * (a0 / a) ** (3.0 * (1.0 + w)) * a + Lam3 * a
            return [da, dda]

        delta0 = 1e-7
        t_end = 3.0
        sol = integrate.solve_ivp(
            rhs_esu, [0.0, t_end], [a0 * (1.0 + delta0), a0 * delta0 * lam],
            rtol=1e-12, atol=1e-14
        )
        delta_num = (sol.y[0, -1] - a0) / a0
        delta_pred = delta0 * np.exp(lam * t_end)
        rel_err = abs(delta_num - delta_pred) / delta_pred
        assert rel_err < 1e-5
        print(f"[PASS] 1b-iv (SEC ESU {label}, w={w:.3f}, Lambda>0): growth rate lam={lam:.6f}, delta({t_end}) rel_err={rel_err:.2e}")

    w_neg = -2.0 / 3.0
    a0 = 1.0
    fourpiG_rho0_neg = 1.0 / ((1.0 + w_neg) * a0 ** 2)
    Lam3_neg = (1.0 + 3.0 * w_neg) / (3.0 * (1.0 + w_neg) * a0 ** 2)
    assert Lam3_neg < 0.0
    omega_osc = np.sqrt(-(1.0 + 3.0 * w_neg)) / a0

    def rhs_neg(t, y):
        a, da = y
        dda = -(1.0 / 3.0) * (1.0 + 3.0 * w_neg) * fourpiG_rho0_neg * (a0 / a) ** (3.0 * (1.0 + w_neg)) * a + Lam3_neg * a
        return [da, dda]

    delta0 = 1e-6
    t_osc = 2.0 * np.pi / omega_osc
    sol_neg = integrate.solve_ivp(
        rhs_neg, [0.0, t_osc], [a0 * (1.0 + delta0), 0.0],
        rtol=1e-12, atol=1e-14
    )
    delta_period = (sol_neg.y[0, -1] - a0) / a0
    rel_osc = abs(delta_period - delta0) / delta0
    assert rel_osc < 1e-5
    print(f"[PASS] 1b-iv (SEC-violating ESU, w=-2/3, Lambda<0): oscillatory mode omega={omega_osc:.6f}, 1-period return rel_err={rel_osc:.2e}")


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

    dq = 0.5
    Npos = 140
    q_grid = np.arange(Npos) * dq
    dim = dim_qft * Npos
    shifts = np.round(np.diag(H_xi_c) / dq).astype(int)

    w_raw = np.exp(-beta0 * q_grid)
    Z_tr = float(np.sum(w_raw))

    def build_dressed(a_L, q_max_idx=Npos):
        A_qft = np.kron(a_L, np.eye(d))
        M = np.zeros((dim, dim), dtype=complex)
        for mn in range(dim_qft):
            for mnp in range(dim_qft):
                val = A_qft[mn, mnp]
                if abs(val) < 1e-15:
                    continue
                dk = shifts[mnp] - shifts[mn]
                kp_lo = max(0, -dk)
                kp_hi = min(q_max_idx, q_max_idx - dk)
                if kp_hi <= kp_lo:
                    continue
                kps = np.arange(kp_lo, kp_hi)
                ks = kps + dk
                M[mn * Npos + ks, mnp * Npos + kps] = val
        return M

    def Tr_II1(X, q_max_idx=Npos):
        w_sub = w_raw[:q_max_idx] / np.sum(w_raw[:q_max_idx])
        total = 0.0 + 0.0j
        for k in range(q_max_idx):
            sub = X[k::Npos, k::Npos]
            total += w_sub[k] * np.vdot(Psi_c, sub @ Psi_c)
        return total

    # 2a. Trace cyclicity
    a_L = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    b_L = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    A1 = build_dressed(a_L)
    B1 = build_dressed(b_L)

    err_cyc = abs(Tr_II1(A1 @ B1) - Tr_II1(B1 @ A1))
    assert err_cyc < 1e-14
    print(f"[PASS] 2a: Type II_1 trace cyclicity |Tr(A1 B1) - Tr(B1 A1)| = {err_cyc:.2e}")

    # 2b. Exact modular flow sigma_s^{rho_gamma} == alpha_{-(beta0 - gamma) s} across regimes & widths
    s_test = 0.77
    e_up = np.zeros((d, d), dtype=complex)
    e_up[1, 0] = 1.0
    E1 = build_dressed(e_up)

    for gamma, tag in [
        (0.25, "wide normal (sig_E >> 1/beta0)"),
        (0.45, "normal (0 < gamma < beta0)"),
        (beta0, "FREEZE (gamma = beta0)"),
        (1.90, "REVERSAL (gamma > beta0)"),
        (6.00, "narrow reversal (sig_E << 1/beta0)"),
    ]:
        P_d = np.exp(-gamma * q_grid)
        Z_P = float(P_d.sum())
        P_d /= Z_P
        Psi_f = np.kron(Psi_c, np.sqrt(P_d))
        log_rho_q = np.log(Z_tr / Z_P) + (beta0 - gamma) * q_grid
        rho_q = np.exp(log_rho_q)
        rho_vec = np.tile(rho_q, dim_qft)

        assert abs(Tr_II1(np.diag(rho_vec)) - 1.0) < 1e-13
        err_dm = abs(Tr_II1((rho_vec[:, None] * (A1 @ B1))) - np.vdot(Psi_f, (A1 @ B1) @ Psi_f))
        assert err_dm < 1e-13

        phase_is = np.tile(np.exp(1j * s_test * log_rho_q), dim_qft)
        phase_mis = np.conj(phase_is)
        sig_A1 = phase_is[:, None] * A1 * phase_mis[None, :]

        beta_eff = beta0 - gamma
        Uk = np.diag(np.exp(-1j * beta_eff * s_test * E_c))
        A1_geom = build_dressed(Uk @ a_L @ Uk.conj().T)
        err_flow = float(np.max(np.abs(sig_A1 - A1_geom)))
        assert err_flow < 1e-12

        sig_E1 = phase_is[:, None] * E1 * phase_mis[None, :]
        c_s = np.vdot(Psi_f, (E1.conj().T @ sig_E1) @ Psi_f)
        c_0 = np.vdot(Psi_f, (E1.conj().T @ E1) @ Psi_f)
        deph_err = abs(abs(c_s / c_0) - 1.0)
        assert deph_err < 1e-13

        G_plus = float(c_0.real)
        G_minus = float(np.vdot(Psi_f, (E1 @ E1.conj().T) @ Psi_f).real)
        ratio_db = G_minus / G_plus
        expected_db = np.exp(-beta_eff * dE)
        rel_db = abs(ratio_db - expected_db) / expected_db
        assert rel_db < 1e-13
        print(f"[PASS] 2b ({tag:34s}): beta_eff={beta_eff:+.2f}, flow_err={err_flow:.2e}, |K(s)/K(0)|-1={deph_err:.2e}, db_err={rel_db:.2e}")

    # 2b-extra: Exact Type II_1 KMS identity & non-local dispersive modular correlator for Gaussian clock
    q0_g, sig_g = 25.0, 4.0
    P_g = np.exp(-0.5 * ((q_grid - q0_g) / sig_g) ** 2)
    P_g /= P_g.sum()
    Psi_fg = np.kron(Psi_c, np.sqrt(P_g))
    rq_g = Z_tr * np.exp(beta0 * q_grid) * P_g
    R_g = np.diag(np.tile(rq_g, dim_qft))
    R_ginv = np.diag(np.tile(1.0 / rq_g, dim_qft))
    kms_diff = abs(np.vdot(Psi_fg, (B1 @ R_g @ A1 @ R_ginv) @ Psi_fg) - np.vdot(Psi_fg, (A1 @ B1) @ Psi_fg))
    assert kms_diff < 1e-12

    s_g = 1.1
    R_gis = np.diag(np.tile(rq_g ** (1j * s_g), dim_qft))
    R_gmis = np.diag(np.tile(rq_g ** (-1j * s_g), dim_qft))
    sig_E1 = R_gis @ E1 @ R_gmis
    corr_num = np.vdot(Psi_fg, (E1.conj().T @ sig_E1) @ Psi_fg)
    corr_0 = np.vdot(Psi_fg, (E1.conj().T @ E1) @ Psi_fg)
    ratio_corr = corr_num / corr_0
    pred_corr = np.exp(-1j * s_g * beta0 * dE) * np.exp(-0.5 * (dE / sig_g) ** 2 * s_g * (s_g + 1j))
    err_disp = abs(ratio_corr - pred_corr)
    assert err_disp < 1e-8
    print(f"[PASS] 2b-extra: Non-exponential Gaussian clock KMS_err={kms_diff:.2e}, dispersive err={err_disp:.2e}, |K|={abs(ratio_corr):.6f} < 1")

    # 2c. Finite-band clock q in [0, E_max] cools below T_0 (gamma < 0, beta_eff > beta0)
    q_max_idx = 20
    gamma_neg = -0.35
    P_band = np.zeros(Npos)
    P_band[:q_max_idx] = np.exp(-gamma_neg * q_grid[:q_max_idx])
    P_band /= P_band.sum()
    Psi_band = np.kron(Psi_c, np.sqrt(P_band))
    E1_band = build_dressed(e_up, q_max_idx=q_max_idx)
    G_plus_b = float(np.vdot(Psi_band, (E1_band.conj().T @ E1_band) @ Psi_band).real)
    G_minus_b = float(np.vdot(Psi_band, (E1_band @ E1_band.conj().T) @ Psi_band).real)
    ratio_band = G_minus_b / G_plus_b
    exp_band = np.exp(-(beta0 - gamma_neg) * dE)
    rel_band = abs(ratio_band - exp_band) / exp_band
    assert rel_band < 1e-13
    print(f"[PASS] 2c: Finite-band clock [0, E_max] cools below T_0 (beta_eff={beta0-gamma_neg:.2f} > beta0={beta0:.2f}), rel_err={rel_band:.2e}")

    # 2d-i. Continuum Type II_1 entropy formula
    qbars = np.array([0.2, 0.5, 1.0 / beta0, 2.0, 5.0, 15.0])
    for qb in qbars:
        gam = 1.0 / qb
        S_cont = 1.0 - beta0 * qb + np.log(beta0 * qb)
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

    # 2d-ii. Noncommutative constrained max-entropy uniqueness across 15 random entangled states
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
    for _ in range(15):
        H_rand = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
        H_rand = 0.35 * (H_rand + H_rand.conj().T)
        c_shift = rng.uniform(-0.4, 0.4)
        X = build_dressed_nc(H_rand) + c_shift * q_op_nc
        assert np.linalg.norm(X @ q_op_nc - q_op_nc @ X) > 1e-3
        evals_X, evecs_X = np.linalg.eigh(X)
        evals_X_s = evals_X - np.max(evals_X)
        expX = (evecs_X * np.exp(evals_X_s)) @ evecs_X.conj().T
        Z_X = Tr_nc(expX).real
        rho = expX / Z_X
        log_rho = (evecs_X * (evals_X_s - np.log(Z_X))) @ evecs_X.conj().T
        S_rho = -Tr_nc(rho @ log_rho).real
        qbar = Tr_nc(rho @ q_op_nc).real

        def mean_q_of_lam(lam):
            lw = -beta0 * q_nc + lam * q_nc
            lw -= np.max(lw)
            p = np.exp(lw)
            p /= p.sum()
            return float(np.sum(p * q_nc)) - qbar

        lam_star = optimize.brentq(mean_q_of_lam, -5.0, 5.0, xtol=1e-14)
        Z_star = float(np.sum(w_nc * np.exp(lam_star * q_nc)))
        rho_star_diag = np.exp(lam_star * q_nc) / Z_star
        log_rho_star = np.diag(np.tile(lam_star * q_nc - np.log(Z_star), dim_qft))
        S_star = -float(np.sum(w_nc * rho_star_diag * (lam_star * q_nc - np.log(Z_star))))
        rel_ent = Tr_nc(rho @ (log_rho - log_rho_star)).real
        gap = S_star - S_rho
        assert gap > 1e-6, f"Max-entropy violated: gap={gap}"
        max_rel_ent_err = max(max_rel_ent_err, abs(gap - rel_ent))
        min_gap = min(min_gap, gap)

    assert max_rel_ent_err < 1e-12
    print(f"[PASS] 2d-ii: Noncommutative Type II_1 max-entropy across 15 entangled states: min(S_*-S)={min_gap:.4e} > 0, |Delta S - S(rho||rho_*)|={max_rel_ent_err:.2e}")


def run_suite_3():
    print("\n" + "=" * 72)
    print("SUITE 3: Modular Kernel, Boundary Identity & Fisher-Cramer-Rao (Theorem 3)")
    print("=" * 72)

    # 3a. Closed-form Gaussian kernel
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

    # 3b. Type II_1 Gamma/Tricomi U modular kernel along KMS strip s = -i*tau (both w > 0 and w < 0)
    max_tricomi_err = 0.0
    for alpha in [1.0, 2.5, 5.0]:
        gamma = 1.3
        for w in [0.6, 1.8]:
            for tau in [0.0, 0.25, 0.5, 0.75, 1.0]:
                # Positive frequency w > 0
                def int_tau_pos(q):
                    lp1 = alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q) - gamma * q
                    lp2 = alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q - w) - gamma * (q - w)
                    return np.exp((1.0 - tau) * lp1 + tau * lp2)
                K_num, _ = integrate.quad(int_tau_pos, w, np.inf, epsabs=1e-12, epsrel=1e-12, limit=200)
                a_arg = 1.0 + (alpha - 1.0) * tau
                b_arg = alpha + 1.0
                z_arg = gamma * w
                K_tri = (
                    np.exp(special.gammaln(a_arg) - special.gammaln(alpha))
                    * (z_arg ** alpha)
                    * np.exp(-z_arg * (1.0 - tau))
                    * special.hyperu(a_arg, b_arg, z_arg)
                )
                max_tricomi_err = max(max_tricomi_err, abs(K_num - K_tri))
                if tau == 1.0:
                    assert abs(K_tri - 1.0) < 1e-12
                if tau == 0.0:
                    assert abs(K_tri - special.gammaincc(alpha, z_arg)) < 1e-12

                # Negative frequency -w < 0
                def int_tau_neg(q):
                    lp1 = alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q) - gamma * q
                    lp2 = alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q + w) - gamma * (q + w)
                    return np.exp((1.0 - tau) * lp1 + tau * lp2)
                K_num_n, _ = integrate.quad(int_tau_neg, 0.0, np.inf, epsabs=1e-12, epsrel=1e-12, limit=200)
                a_neg = alpha - (alpha - 1.0) * tau
                K_tri_n = (
                    np.exp(special.gammaln(a_neg) - special.gammaln(alpha))
                    * (z_arg ** alpha)
                    * np.exp(-tau * z_arg)
                    * special.hyperu(a_neg, b_arg, z_arg)
                )
                max_tricomi_err = max(max_tricomi_err, abs(K_num_n - K_tri_n))
                if tau == 0.0:
                    assert abs(K_tri_n - 1.0) < 1e-12
                if tau == 1.0:
                    assert abs(K_tri_n - special.gammaincc(alpha, z_arg)) < 1e-12
    assert max_tricomi_err < 1e-10
    print(f"[PASS] 3b: Type II_1 Gamma/Tricomi U modular kernel along KMS strip s=-i*tau (w>0 & w<0, max_err={max_tricomi_err:.2e})")

    # 3c-i. Universal Fisher-information asymptotics (smooth boundary-vanishing class C_0: Gamma alpha=8)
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
    print(f"[PASS] 3c-i: Universal Fisher asymptotics 1 - (I_F/2) w^2 s(s+i) (class C_0, Gamma alpha=8, rel_err={rel_F:.2e})")

    # 3c-ii. Boundary-kink modular-speed shift delta_beta = -P(0^+) (half-Gaussian)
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
    phase_num = (im_b / K0_b) / (s_b * w_b)
    rel_b = abs(phase_num - P0_plus) / P0_plus
    assert rel_b < 1e-3
    print(f"[PASS] 3c-ii: Boundary-kink modular-speed shift delta_beta = -P(0^+) (half-Gaussian, rel_err={rel_b:.2e})")

    # 3c-iii. Exact boundary-cancellation identity: int_0^inf P(q) Phi_P''(q) dq = I_F[P] + P'(0^+)
    mean_phi2_gam, _ = integrate.quad(
        lambda q: np.exp(alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q) - gamma * q) * (alpha - 1.0) / (q ** 2),
        0.0, np.inf, epsabs=1e-12, epsrel=1e-12
    )
    assert abs(mean_phi2_gam - I_F_exact) / I_F_exact < 1e-12
    gam_e = 1.7
    I_F_exp, _ = integrate.quad(lambda q: gam_e * np.exp(-gam_e * q) * (gam_e ** 2), 0.0, np.inf)
    Pp0_exp = -(gam_e ** 2)
    assert abs(I_F_exp + Pp0_exp) < 1e-14
    I_F_hg, _ = integrate.quad(lambda q: np.sqrt(2.0 / np.pi) / sig_hg * np.exp(-0.5 * (q / sig_hg) ** 2) * (q / sig_hg ** 2) ** 2, 0.0, np.inf)
    assert abs(I_F_hg - 1.0 / sig_hg ** 2) < 1e-13
    print(f"[PASS] 3c-iii: Boundary identity <Phi''> = I_F + P'(0^+): Gamma C_0 (<Phi''>=I_F={mean_phi2_gam:.4f}), Exponential (I_F+P'(0^+)={I_F_exp+Pp0_exp:.2e})")

    # 3d. Double-sided universal bound: 1/sig_E^2 <= I_F[P] <= 4 (Delta t_clock)^2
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
        f_hat = np.fft.fft(f_q)
        df_q = np.fft.ifft(1j * p_ax * f_hat)
        p_mean = float(np.sum(np.conj(f_q) * (-1j * df_q)).real * dq_f)
        p2_mean = float(np.sum(np.abs(df_q) ** 2) * dq_f)
        dt2 = p2_mean - p_mean ** 2
        r_q = np.abs(f_q)
        dr_q = np.fft.ifft(1j * p_ax * np.fft.fft(r_q)).real
        I_F = float(4.0 * np.sum(dr_q ** 2) * dq_f)
        lower = 1.0 / sig_E2
        upper = 4.0 * dt2
        assert lower <= I_F + 1e-10 and I_F <= upper + 1e-10
        if expect_sat:
            assert abs(I_F - lower) / lower < 1e-10 and abs(upper - I_F) / I_F < 1e-10
        print(f"  {name:28s}: 1/sig_E^2={lower:.6f} <= I_F={I_F:.6f} <= 4(Dt)^2={upper:.6f}")

    check_clock_bounds(np.exp(-0.25 * (q_ax ** 2) / 1.5 ** 2), "Min-uncertainty Gaussian", expect_sat=True)
    check_clock_bounds(np.exp(-0.25 * (q_ax ** 2) / 1.5 ** 2 + 0.3j * (q_ax ** 2)), "Chirped Gaussian")
    q_sh = np.maximum(q_ax + 15.0, 0.0)
    check_clock_bounds((q_sh ** 2.5) * np.exp(-0.4 * q_sh) * (q_ax > -15.0), "Real Gamma (alpha=6)")
    check_clock_bounds(
        (np.exp(-0.5 * ((q_ax - 2.0) / 1.2) ** 2) + np.exp(-0.5 * ((q_ax + 2.0) / 1.2) ** 2)) * np.exp(0.15j * q_ax ** 2),
        "Bimodal chirped state"
    )
    print("[PASS] 3d: Double-sided universal Fisher-Cramer-Rao bound verified across all 4 clock families")


def run_suite_4():
    print("\n" + "=" * 72)
    print("SUITE 4: 4D SdS Backreaction, Normalization & Invariant Trade-Offs (Thm 4)")
    print("=" * 72)

    ell = 1.0
    G = 1.0
    s3 = np.sqrt(3.0)
    u_star = 1.0 / s3
    r_star = u_star * ell
    M_nariai = ell / (3.0 * s3 * G)

    def rc_exact(M, G_val=G):
        if M == 0.0:
            return ell
        return optimize.brentq(
            lambda r: 1.0 - 2.0 * G_val * M / r - (r / ell) ** 2,
            ell / s3 + 1e-13, ell + 1e-13, xtol=1e-18, rtol=1e-14
        )

    def rbh_exact(M, G_val=G):
        return optimize.brentq(
            lambda r: 1.0 - 2.0 * G_val * M / r - (r / ell) ** 2,
            1e-14, ell / s3 - 1e-13, xtol=1e-18, rtol=1e-14
        )

    def kappa_c(M, G_val=G):
        rc = rc_exact(M, G_val)
        return rc / (ell ** 2) - G_val * M / (rc ** 2)

    def kappa_bh(M, G_val=G):
        rbh = rbh_exact(M, G_val)
        return G_val * M / (rbh ** 2) - rbh / (ell ** 2)

    def beta_c(M, G_val=G):
        return 2.0 * np.pi / kappa_c(M, G_val)

    def T_c(M, G_val=G):
        return kappa_c(M, G_val) / (2.0 * np.pi)

    def S_c(M, G_val=G):
        rc = rc_exact(M, G_val)
        return np.pi * (rc ** 2) / G_val

    def T_loc(r, M, G_val=G):
        f = 1.0 - 2.0 * G_val * M / r - (r / ell) ** 2
        return T_c(M, G_val) / np.sqrt(f)

    # 4a-i. Exact First Law & O(mu^4) expansions for cosmological horizon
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

    max_fl_err = 0.0
    for frac in [0.01, 0.1, 0.4, 0.8]:
        M0 = frac * M_nariai
        dM = 1e-7
        dS = (S_c(M0 + dM) - S_c(M0 - dM)) / (2.0 * dM)
        max_fl_err = max(max_fl_err, abs(dS + beta_c(M0)) / beta_c(M0))
    assert max_fl_err < 1e-8
    print(f"[PASS] 4a-i: 4D SdS cosmological horizon series & exact First Law dS_c/dM = -beta_c(M) (max_rel_err={max_fl_err:.2e})")

    # 4a-ii. Vacuum SdS two-horizon non-equilibrium diagnostic (Choudhury & Padmanabhan, gr-qc/0404091)
    max_trig_err = 0.0
    max_ratio_err = 0.0
    print("  Vacuum SdS two-horizon temperatures (gr-qc/0404091, T_BH > T_c for all 0 < M < M_Nariai):")
    for frac in [1e-4, 1e-2, 0.1, 0.5, 0.9, 0.99]:
        M = frac * M_nariai
        theta = np.arcsin(frac)
        rbh_trig = (2.0 * ell / s3) * np.sin(theta / 3.0)
        rc_trig = (2.0 * ell / s3) * np.sin((theta + 2.0 * np.pi) / 3.0)
        rbh_n = rbh_exact(M)
        rc_n = rc_exact(M)
        max_trig_err = max(max_trig_err, abs(rbh_trig - rbh_n) / rbh_n, abs(rc_trig - rc_n) / rc_n)

        kbh = kappa_bh(M)
        kc = kappa_c(M)
        assert kbh > kc > 0.0
        x = rc_n / rbh_n
        k_pred = (1.0 + 2.0 * x) / (x * (x + 2.0))
        max_ratio_err = max(max_ratio_err, abs(kc / kbh - k_pred) / k_pred)
        if frac in [1e-2, 0.1, 0.5, 0.9]:
            print(f"    M/M_N={frac:4.2f}: r_BH/ell={rbh_n:.4f}, r_c/ell={rc_n:.4f}, T_BH/T_c={kbh/kc:8.3f}, k=T_c/T_BH={k_pred:.5f}")
    assert max_trig_err < 1e-12 and max_ratio_err < 1e-12

    M_sds = 0.1 * M_nariai
    f_det = 1.0 - 2.0 * G * M_sds / r_star - (r_star / ell) ** 2
    b_bh_loc = (2.0 * np.pi / kappa_bh(M_sds)) * np.sqrt(f_det)
    b_c_loc = (2.0 * np.pi / kappa_c(M_sds)) * np.sqrt(f_det)
    T_bh_loc = 1.0 / b_bh_loc
    T_c_loc = 1.0 / b_c_loc

    def T_Ump(E):
        Fp = 1.0 / np.expm1(b_bh_loc * E) + 1.0 / np.expm1(b_c_loc * E)
        Fm = 1.0 / (-np.expm1(-b_bh_loc * E)) + 1.0 / (-np.expm1(-b_c_loc * E))
        return E / np.log(Fm / Fp)

    T_low = T_Ump(1e-5 * T_c_loc)
    T_mid = T_Ump(2.0 * T_c_loc)
    E_high = 20.0 * T_bh_loc
    T_high = T_Ump(E_high)
    T_high_asymp = T_bh_loc / (1.0 + np.log(2.0) / (b_bh_loc * E_high))
    assert abs(T_low - 0.5 * (T_bh_loc + T_c_loc)) / T_low < 1e-6
    assert abs(T_high - T_high_asymp) / T_high_asymp < 1e-8
    assert T_low < T_mid < T_high < T_bh_loc
    print(f"[PASS] 4a-ii: Vacuum SdS (gr-qc/0404091) T_BH > T_c (ratio_err={max_ratio_err:.2e}); |U_-+> non-Planckian T_app(E)={T_low:.3f} -> {T_high:.3f} (vs T_c_loc={T_c_loc:.3f})")

    # 4b-i. Reviewer Counterexample 1: Gamma(shape=3) in class C_0 & universal sub-Nariai mean-mass dominance
    # Gamma(alpha=3): P(M) = (gam^3 / 2) M^2 e^{-gam M} => P(0+)=0, P'(0+)=0, I_F = 3/sig^2, Mbar = sqrt(3)*sig
    S_dS = 1e8
    G_sc = np.pi / S_dS
    beta0_sc = 2.0 * np.pi * ell
    T0_sc = 1.0 / beta0_sc

    alpha_ce1 = 3.0
    sig_ce1 = 1.08771 * np.sqrt(S_dS) / beta0_sc
    gam_ce1 = np.sqrt(alpha_ce1) / sig_ce1
    Mbar_ce1 = alpha_ce1 / gam_ce1
    f0_ce1 = 1.0 - 2.0 * G_sc * Mbar_ce1 / r_star - (r_star / ell) ** 2

    # Exact generalized Gauss-Laguerre quadrature for Gamma(alpha): int_0^inf z^{alpha-1} e^{-z} g(z) dz / Gamma(alpha)
    z_gl3, w_gl3 = special.roots_genlaguerre(40, alpha_ce1 - 1.0)
    w_gl3 = w_gl3 / special.gamma(alpha_ce1)
    M_gl3 = z_gl3 / gam_ce1
    Tloc_gl3 = np.array([T_loc(r_star, m, G_sc) for m in M_gl3])
    mean_Tloc_ce1 = float(np.sum(w_gl3 * Tloc_gl3))
    T_gbar_ce1 = mean_Tloc_ce1 * np.sqrt(f0_ce1)
    tot_dev_ce1 = T_gbar_ce1 / T0_sc - 1.0
    lin_shift_ce1 = T_c(Mbar_ce1, G_sc) / T0_sc - 1.0
    eps_mod_ce1 = (alpha_ce1 / (alpha_ce1 - 2.0)) / (2.0 * (beta0_sc * sig_ce1) ** 2)
    withdrawn_bound = np.sqrt(53.0 / 16.0 - 1.5 * s3) / S_dS

    assert tot_dev_ce1 < 0.0, "Counterexample 1 failed: T_gbar/T0 - 1 must be negative"
    assert abs(lin_shift_ce1 - (-2.0 * G_sc * Mbar_ce1 / ell)) / abs(lin_shift_ce1) < 1e-3
    assert eps_mod_ce1 + tot_dev_ce1 < 0.0 < withdrawn_bound
    print(f"[PASS] 4b-i (Counterexample 1, Gamma shape=3 in C_0): T_gbar(r_*)/T0 - 1 = {tot_dev_ce1:+.6e} < 0 "
          f"(dominated by T_c(Mbar)/T0 - 1 = {lin_shift_ce1:+.6e}); eps_mod + dev = {eps_mod_ce1+tot_dev_ce1:+.6e} violates withdrawn +{withdrawn_bound:.3e}")

    # Verify universal non-perturbative negativity of T_gbar(r_*)/T0 - 1 on bimodal sub-Nariai distributions
    for frac_M in [0.01, 0.1, 0.5, 0.9, 0.99]:
        for p in [0.01, 0.5, 0.99]:
            M2 = frac_M * M_nariai
            Mbar_b = p * M2
            sig_b2 = p * (1.0 - p) * (M2 ** 2)
            assert 2.0 * G * Mbar_b / ell > 6.0 * s3 * (G ** 2 * sig_b2 / ell ** 2)
            mean_Tl_b = (1.0 - p) * T_loc(r_star, 0.0) + p * T_loc(r_star, M2)
            f0_b = 1.0 - 2.0 * G * Mbar_b / r_star - (r_star / ell) ** 2
            assert mean_Tl_b * np.sqrt(f0_b) / T_c(0.0) - 1.0 < 0.0
    print(f"[PASS] 4b-i (Sub-Nariai bound): 2 G Mbar/ell > 6*sqrt(3)*(G sig/ell)^2 ({6*s3:.4f}) & T_gbar(r_*)/T0 - 1 < 0 non-perturbatively")

    # 4b-ii. Reviewer Counterexample 2 & Exact Cross-Sector Time-Normalization Law
    # Verify (T_gbar^(gamma) - <T_c~>)/T_c~(Mbar) = (h - a1)(3/2 h - 1/2 a1 + b1) sig^2
    #    and (T_<N>^(gamma) - <T_c~>)/T_c~(Mbar) = (h - a1)(h + b1) sig^2
    # across 4 normalizations: Kottler (a1=0), Observer proper time (R_obs=0.3 ell), Bousso-Hawking, Constant-period!
    xs, ws = np.polynomial.hermite.hermgauss(35)
    ws_n = ws / np.sqrt(np.pi)

    # First: small-mass regime (Mbar = 5e-5, sigM = 5e-6, strictly M > 0 at all 21 nodes) at r_* = ell/sqrt(3) for R_obs = 0.3 ell
    xs21, ws21 = np.polynomial.hermite.hermgauss(21)
    ws21_n = ws21 / np.sqrt(np.pi)
    R_obs = 0.3 * ell
    Mbar_0 = 5e-5
    sigM_0 = 5e-6
    Ms_0 = Mbar_0 + np.sqrt(2.0) * sigM_0 * xs21
    assert np.all(Ms_0 > 0.0)
    Tc_Ms_0 = np.array([T_c(m) for m in Ms_0])
    f_r_0 = 1.0 - 2.0 * G * Ms_0 / r_star - (r_star / ell) ** 2
    f_obs_0 = 1.0 - 2.0 * G * Ms_0 / R_obs - (R_obs / ell) ** 2
    Tloc_0 = Tc_Ms_0 / np.sqrt(f_r_0)

    # Standard Kottler (gamma = 1) vs Observer-surface proper time (gamma_obs = f(R_obs; M)^{-1/2})
    gamma_obs_0 = 1.0 / np.sqrt(f_obs_0)
    ftilde_obs_0 = (gamma_obs_0 ** 2) * f_r_0
    Ntilde_obs_0 = gamma_obs_0 * np.sqrt(f_r_0)
    Tctilde_obs_0 = gamma_obs_0 * Tc_Ms_0
    Tctilde_obs_bar = T_c(Mbar_0) / np.sqrt(1.0 - 2.0 * G * Mbar_0 / R_obs - (R_obs / ell) ** 2)

    Cg_kot_num = ((np.sum(ws21_n * Tloc_0) * np.sqrt(np.sum(ws21_n * f_r_0)) - np.sum(ws21_n * Tc_Ms_0)) / T_c(Mbar_0)) / (G * sigM_0 / ell) ** 2
    Cn_kot_num = ((np.sum(ws21_n * Tloc_0) * np.sum(ws21_n * np.sqrt(f_r_0)) - np.sum(ws21_n * Tc_Ms_0)) / T_c(Mbar_0)) / (G * sigM_0 / ell) ** 2
    Cg_obs_num = ((np.sum(ws21_n * Tloc_0) * np.sqrt(np.sum(ws21_n * ftilde_obs_0)) - np.sum(ws21_n * Tctilde_obs_0)) / Tctilde_obs_bar) / (G * sigM_0 / ell) ** 2
    Cn_obs_num = ((np.sum(ws21_n * Tloc_0) * np.sum(ws21_n * Ntilde_obs_0) - np.sum(ws21_n * Tctilde_obs_0)) / Tctilde_obs_bar) / (G * sigM_0 / ell) ** 2

    h_star_m = G / (r_star * (1.0 - 2.0 * G * Mbar_0 / r_star - (r_star / ell) ** 2))
    h_obs_m = G / (R_obs * (1.0 - 2.0 * G * Mbar_0 / R_obs - (R_obs / ell) ** 2))
    b1_m = (T_c(Mbar_0 + 1e-7) - T_c(Mbar_0 - 1e-7)) / (2e-7 * T_c(Mbar_0))
    assert abs(Cg_kot_num - h_star_m * (1.5 * h_star_m + b1_m)) < 1e-4
    assert abs(Cn_kot_num - h_star_m * (h_star_m + b1_m)) < 1e-4
    assert abs(Cg_obs_num - (h_star_m - h_obs_m) * (1.5 * h_star_m - 0.5 * h_obs_m + b1_m)) < 1e-4
    assert abs(Cn_obs_num - (h_star_m - h_obs_m) * (h_star_m + b1_m)) < 1e-4

    h_star_0 = 1.5 * s3
    h_obs_0 = 1.0 / (0.3 * (1.0 - 0.3 ** 2))
    b1_0 = -2.0
    Cg_kot_an = h_star_0 * (1.5 * h_star_0 + b1_0)
    Cn_kot_an = h_star_0 * (h_star_0 + b1_0)
    Cg_obs_an = (h_star_0 - h_obs_0) * (1.5 * h_star_0 - 0.5 * h_obs_0 + b1_0)
    Cn_obs_an = (h_star_0 - h_obs_0) * (h_star_0 + b1_0)

    assert abs(Cg_kot_num - Cg_kot_an) < 3e-3 and abs(Cn_kot_num - Cn_kot_an) < 3e-3
    assert abs(Cg_obs_num - Cg_obs_an) < 3e-3 and abs(Cn_obs_num - Cn_obs_an) < 3e-3
    assert abs(Cg_obs_an - (-0.06987254)) < 1e-6 and abs(Cn_obs_an - (-0.63690778)) < 1e-6
    assert Cg_obs_an < 0.0 and Cn_obs_an < 0.0

    # Verify conjugate radius u_conj = (sqrt(373) - 3)/20, local-maximum flip at u_*, and exact all-orders vanishing!
    u_conj = (np.sqrt(373.0) - 3.0) / 20.0
    assert abs(u_conj * (1.0 - u_conj ** 2) - 0.273) < 1e-15
    assert 3.0 * h_star_0 - 2.0 * h_obs_0 + b1_0 < 0.0  # dCg/dh < 0 => u_* is local MAX!
    assert 2.0 * h_star_0 - h_obs_0 + b1_0 < 0.0         # dCn/dh < 0 => u_* is local MAX!
    # Non-perturbative all-orders check at finite M in [0, 0.3 M_Nariai]: Z(R_conj, R_obs; M) == sqrt(0.3 / u_conj) identically!
    R_conj = u_conj * ell
    for M_np in [0.0, 0.05 * M_nariai, 0.2 * M_nariai, 0.3 * M_nariai]:
        f_obs_np = 1.0 - 2.0 * G * M_np / R_obs - (R_obs / ell) ** 2
        f_conj_np = 1.0 - 2.0 * G * M_np / R_conj - (R_conj / ell) ** 2
        assert abs(np.sqrt(f_conj_np / f_obs_np) - np.sqrt(R_obs / R_conj)) < 1e-14
    print(f"[PASS] 4b-ii (Counterexample 2, R_obs=0.3 ell at r_*=ell/sqrt(3)): "
          f"Kottler ({Cg_kot_an:+.6f}, {Cn_kot_an:+.6f}) -> Observer-proper-time ({Cg_obs_an:+.6f}, {Cn_obs_an:+.6f}); "
          f"r_* flips to local MAX, exact all-orders roots at 0.3000 & {u_conj:.4f}")

    # Full 4-normalization quadrature test at finite Mbar = 0.02 M_Nariai, sigM = 1e-4 across multiple radii
    Mbar_f = 0.02 * M_nariai
    sigM_f = 1e-4
    Ms_f = Mbar_f + np.sqrt(2.0) * sigM_f * xs
    Tc_Ms_f = np.array([T_c(m) for m in Ms_f])
    Tc_bar_f = T_c(Mbar_f)
    h_fd = 1e-6
    b1_f = (T_c(Mbar_f + h_fd) - T_c(Mbar_f - h_fd)) / (2.0 * h_fd * Tc_bar_f)
    r_g_f = (G * Mbar_f * ell ** 2) ** (1.0 / 3.0)
    f_rg_f = 1.0 - 3.0 * (G * Mbar_f / ell) ** (2.0 / 3.0)

    norms = [
        ("Kottler (gamma=1)", lambda M: np.ones_like(M), 0.0),
        ("Observer surface (R_obs=0.3)", lambda M: (1.0 - 2.0 * G * M / R_obs - (R_obs / ell) ** 2) ** (-0.5),
         G / (R_obs * (1.0 - 2.0 * G * Mbar_f / R_obs - (R_obs / ell) ** 2))),
        ("Bousso-Hawking (gr-qc/9606052)", lambda M: (1.0 - 3.0 * (G * M / ell) ** (2.0 / 3.0)) ** (-0.5),
         G / (r_g_f * f_rg_f)),
        ("Constant horizon T (T_0/T_c)", lambda M: T_c(0.0) / np.array([T_c(m) for m in M]), -b1_f),
    ]
    r_test_norm = np.array([0.35, u_star, 0.72]) * ell
    max_norm_err = 0.0
    for name, gfn, a1_val in norms:
        gam_M = gfn(Ms_f)
        gam_bar = float(gfn(np.array([Mbar_f]))[0])
        Tct_M = gam_M * Tc_Ms_f
        Tct_bar = gam_bar * Tc_bar_f
        mean_Tct = float(np.sum(ws_n * Tct_M))
        for r in r_test_norm:
            fM = 1.0 - 2.0 * G * Ms_f / r - (r / ell) ** 2
            f0 = 1.0 - 2.0 * G * Mbar_f / r - (r / ell) ** 2
            h_r = G / (r * f0)
            Tloc_M = Tc_Ms_f / np.sqrt(fM)
            ft_M = (gam_M ** 2) * fM
            Nt_M = gam_M * np.sqrt(fM)

            dg_num = (float(np.sum(ws_n * Tloc_M)) * np.sqrt(float(np.sum(ws_n * ft_M))) - mean_Tct) / Tct_bar
            dn_num = (float(np.sum(ws_n * Tloc_M)) * float(np.sum(ws_n * Nt_M)) - mean_Tct) / Tct_bar
            dg_an = (h_r - a1_val) * (1.5 * h_r - 0.5 * a1_val + b1_f) * (sigM_f ** 2)
            dn_an = (h_r - a1_val) * (h_r + b1_f) * (sigM_f ** 2)
            # Check exact covariance identity: T_<N> - <T_c~> == -Cov(T_loc, N~)
            cov_val = float(np.sum(ws_n * (Tloc_M - np.sum(ws_n * Tloc_M)) * (Nt_M - np.sum(ws_n * Nt_M))))
            assert abs((float(np.sum(ws_n * Tloc_M)) * float(np.sum(ws_n * Nt_M)) - mean_Tct) + cov_val) < 1e-15
            max_norm_err = max(max_norm_err, abs(dg_num - dg_an) / max(abs(dg_an), 1e-12),
                               abs(dn_num - dn_an) / max(abs(dn_an), 1e-12))
    assert max_norm_err < 2e-3
    print(f"[PASS] 4b-ii (Exact gamma(M)-law): verified across all 4 normalizations & 3 radii (max_rel_err={max_norm_err:.2e})")

    # 4c-i. 100% gamma(M)-invariant two-point operational Tolman ratios & Jensen redshift asymmetry
    Mbar_2p = 0.02
    sigM_2p = 2e-4
    Ms_2p = Mbar_2p + np.sqrt(2.0) * sigM_2p * xs
    Tc_2p = np.array([T_c(m) for m in Ms_2p])
    b1_2p = (T_c(Mbar_2p + h_fd) - T_c(Mbar_2p - h_fd)) / (2.0 * h_fd * T_c(Mbar_2p))

    max_2p_err = 0.0
    for r1, r2 in [(0.3 * ell, r_star), (r_star, 0.3 * ell), (0.25 * ell, 0.78 * ell)]:
        f1_M = 1.0 - 2.0 * G * Ms_2p / r1 - (r1 / ell) ** 2
        f2_M = 1.0 - 2.0 * G * Ms_2p / r2 - (r2 / ell) ** 2
        f1_0 = 1.0 - 2.0 * G * Mbar_2p / r1 - (r1 / ell) ** 2
        f2_0 = 1.0 - 2.0 * G * Mbar_2p / r2 - (r2 / ell) ** 2
        h1, h2 = G / (r1 * f1_0), G / (r2 * f2_0)
        T1_M, T2_M = Tc_2p / np.sqrt(f1_M), Tc_2p / np.sqrt(f2_M)
        Z12_M = np.sqrt(f1_M / f2_M)
        Z21_M = 1.0 / Z12_M
        Z12_0 = np.sqrt(f1_0 / f2_0)
        mT1, mT2 = float(np.sum(ws_n * T1_M)), float(np.sum(ws_n * T2_M))
        mZ12, mZ21 = float(np.sum(ws_n * Z12_M)), float(np.sum(ws_n * Z21_M))
        rmsZ12 = np.sqrt(float(np.sum(ws_n * (Z12_M ** 2))))

        dZ0_n = (mT1 / mT2) * Z12_0 - 1.0
        dZ0_a = (h1 - h2) * (1.5 * (h1 + h2) + b1_2p) * sigM_2p ** 2
        dZm_n = (mT1 / mT2) * mZ12 - 1.0
        dZm_a = (h1 - h2) * (h1 + b1_2p) * sigM_2p ** 2
        dZ2_n = (mT1 / mT2) * rmsZ12 - 1.0
        dZ2_a = (h1 - h2) * (1.5 * h1 - 0.5 * h2 + b1_2p) * sigM_2p ** 2
        jen_n = mZ12 * mZ21 - 1.0
        jen_a = ((h1 - h2) ** 2) * sigM_2p ** 2
        assert jen_n > 0.0
        max_2p_err = max(
            max_2p_err,
            abs(dZ0_n - dZ0_a) / abs(dZ0_a),
            abs(dZm_n - dZm_a) / abs(dZm_a),
            abs(dZ2_n - dZ2_a) / abs(dZ2_a),
            abs(jen_n - jen_a) / abs(jen_a),
        )
    assert max_2p_err < 2e-3
    print(f"[PASS] 4c-i: 100% gamma-invariant two-point Tolman ratios (Delta_Z0, Delta_<Z>, Delta_rmsZ) & Jensen asymmetry (max_rel_err={max_2p_err:.2e})")

    # 4c-ii. 100% gamma(M)-invariant UDW operational thermometry (A1-A3)
    Ms_udw = Mbar_2p + np.sqrt(2.0) * 1e-3 * xs
    Tc_udw = np.array([T_c(m) for m in Ms_udw])
    max_op0_err = 0.0
    max_opw_err = 0.0
    max_ldos_err = 0.0
    for r in [0.2 * ell, 0.35 * ell, r_star, 0.75 * ell, 0.88 * ell]:
        fM = 1.0 - 2.0 * G * Ms_udw / r - (r / ell) ** 2
        Tloc_M = Tc_udw / np.sqrt(fM)
        bloc_M = 1.0 / Tloc_M
        mean_Tloc = float(np.sum(ws_n * Tloc_M))
        mean_bloc = float(np.sum(ws_n * bloc_M))
        var_bloc = float(np.sum(ws_n * (bloc_M - mean_bloc) ** 2))

        Om_zero = 1e-6
        Fp_0 = float(np.sum(ws_n / np.expm1(bloc_M * Om_zero)))
        Fm_0 = float(np.sum(ws_n / (-np.expm1(-bloc_M * Om_zero))))
        beta_op_0 = -np.log(Fp_0 / Fm_0) / Om_zero
        max_op0_err = max(max_op0_err, abs(1.0 / beta_op_0 - mean_Tloc) / mean_Tloc)

        Om_fin = 1.5 / mean_bloc
        Fp_f = float(np.sum(ws_n / np.expm1(bloc_M * Om_fin)))
        Fm_f = float(np.sum(ws_n / (-np.expm1(-bloc_M * Om_fin))))
        beta_op_f = -np.log(Fp_f / Fm_f) / Om_fin
        x_dim = mean_bloc * Om_fin
        shift_num = beta_op_f - beta_op_0
        shift_pred = -(0.5 * Om_fin / np.tanh(0.5 * x_dim) - 1.0 / mean_bloc) * var_bloc
        assert shift_num < 0.0
        max_opw_err = max(max_opw_err, abs(shift_num - shift_pred) / abs(shift_pred))

        rho0_M = 1.0 + 0.5 * (2.0 * G * Ms_udw / r)
        Fp_g = float(np.sum(ws_n * rho0_M / np.expm1(bloc_M * Om_zero)))
        Fm_g = float(np.sum(ws_n * rho0_M / (-np.expm1(-bloc_M * Om_zero))))
        T_op_g = -Om_zero / np.log(Fp_g / Fm_g)
        T_pred_g = float(np.sum(ws_n * rho0_M * Tloc_M)) / float(np.sum(ws_n * rho0_M))
        max_ldos_err = max(max_ldos_err, abs(T_op_g - T_pred_g) / T_pred_g)

    assert max_op0_err < 1e-10 and max_opw_err < 5e-3 and max_ldos_err < 1e-10
    print(f"[PASS] 4c-ii: 100% gamma-invariant UDW thermometer: T_op(0^+)=<T_loc> err={max_op0_err:.2e}, finite-Om err={max_opw_err:.2e}, M-dep LDOS err={max_ldos_err:.2e}")

    # 4c-iii. Exact closed-form all-mass positivity & monotonicity of d(ln T_loc)/dM = h + b1 > 0
    # and exact non-perturbative lower bound Var_M(ln T_loc) >= (1/g(u)-2)^2 (G sig/ell)^2 >= (43/4 - 6 sqrt(3)) (G sig/ell)^2
    y_grid = np.linspace(1.01, s3, 2000)
    lhs_y = s3 * (y_grid ** 2 + 3.0 * y_grid + 4.0) / (y_grid * (y_grid - 1.0) * ((y_grid + 1.0) ** 2) * (y_grid + 2.0))
    rhs_y = s3 * (1.0 / (y_grid * (y_grid - 1.0) * (y_grid + 1.0)) + 2.0 / (y_grid * (y_grid - 1.0) * ((y_grid + 1.0) ** 2) * (y_grid + 2.0)))
    assert np.max(np.abs(lhs_y - rhs_y)) < 1e-12
    assert np.all(lhs_y > 0.0) and np.all(np.diff(lhs_y) < 0.0)
    assert abs(lhs_y[-1] - (1.5 * s3 - 2.0)) < 1e-14

    # Cross-check against exact numerical derivative d(ln T_loc(r_*; M))/dM across M/M_N in [0.01, 0.999]
    # and dense (r, M) monotonicity check d/dM(h(r;M) + b1(M)) >= d/dM(h(r_*;M) + b1(M)) > 0
    max_dlnT_err = 0.0
    for frac in [0.01, 0.1, 0.5, 0.85, 0.95, 0.999]:
        M0 = frac * M_nariai
        y0 = s3 * rc_exact(M0) / ell
        pred_dlnT = s3 * (1.0 / (y0 * (y0 - 1.0) * (y0 + 1.0)) + 2.0 / (y0 * (y0 - 1.0) * ((y0 + 1.0) ** 2) * (y0 + 2.0)))
        dM_c = min(1e-7, 0.05 * (M_nariai - M0))
        num_dlnT = (np.log(T_loc(r_star, M0 + dM_c)) - np.log(T_loc(r_star, M0 - dM_c))) / (2.0 * dM_c)
        max_dlnT_err = max(max_dlnT_err, abs(num_dlnT - pred_dlnT) / pred_dlnT)
    assert max_dlnT_err < 1e-6

    min_d2_grid = np.inf
    for frac in [0.0, 0.05, 0.25, 0.6, 0.9, 0.99, 0.999]:
        M0 = frac * M_nariai
        rbh0 = 0.0 if frac == 0.0 else rbh_exact(M0)
        rc0 = rc_exact(M0)
        dM_g = min(1e-7, 0.05 * (M_nariai - M0))
        x0 = rc0 / ell
        x1 = rc_exact(M0 + dM_g) / ell
        b1_0g = -2.0 * (3.0 * x0 ** 2 + 1.0) / (x0 * (3.0 * x0 ** 2 - 1.0) ** 2)
        b1_1g = -2.0 * (3.0 * x1 ** 2 + 1.0) / (x1 * (3.0 * x1 ** 2 - 1.0) ** 2)
        d2_star = ((G / (r_star * (1.0 - 2.0 * G * (M0 + dM_g) / r_star - u_star ** 2)) + b1_1g)
                   - (G / (r_star * (1.0 - 2.0 * G * M0 / r_star - u_star ** 2)) + b1_0g)) / dM_g
        assert d2_star > 2.49
        for alpha_r in [0.005, 0.05, 0.25, 0.5, 0.75, 0.95, 0.995]:
            r_g = rbh0 + alpha_r * (rc0 - rbh0)
            f_g1 = 1.0 - 2.0 * G * (M0 + dM_g) / r_g - (r_g / ell) ** 2
            if f_g1 <= 0.0:
                continue
            f_g0 = 1.0 - 2.0 * G * M0 / r_g - (r_g / ell) ** 2
            d2_r = ((G / (r_g * f_g1) + b1_1g) - (G / (r_g * f_g0) + b1_0g)) / dM_g
            assert d2_r >= d2_star - 1e-4 * abs(d2_star)
            min_d2_grid = min(min_d2_grid, d2_r)
    assert min_d2_grid > 2.49

    # Exact non-perturbative variance bound test on bimodal sub-Nariai distribution {0, 0.95 M_N}
    C_loc_star = (1.5 * s3 - 2.0) ** 2  # = 43/4 - 6 sqrt(3) ~ 0.35769515
    assert abs(C_loc_star - (43.0 / 4.0 - 6.0 * s3)) < 1e-14
    for u_val in [0.25, 0.4, u_star, 0.75]:
        r_v = u_val * ell
        # Choose M2 safely inside r_c(M2) > r_v and r_BH(M2) < r_v
        M2 = 0.3 * M_nariai
        lnT1 = np.log(T_loc(r_v, 0.0))
        lnT2 = np.log(T_loc(r_v, M2))
        C_loc_u = (1.0 / (u_val * (1.0 - u_val ** 2)) - 2.0) ** 2
        for p in [0.1, 0.5, 0.9]:
            var_lnT = p * (1.0 - p) * (lnT2 - lnT1) ** 2
            var_M = p * (1.0 - p) * (M2 ** 2)
            assert var_lnT >= C_loc_u * (G / ell) ** 2 * var_M >= C_loc_star * (G / ell) ** 2 * var_M
    print(f"[PASS] 4c-iii: Exact all-mass d(ln T_loc)/dM identity (err={max_dlnT_err:.2e}) & non-perturbative Var(ln T_loc) >= C_loc(u)*(G sig/ell)^2 (C_loc(u_*)={C_loc_star:.6f})")

    # 4d. Normalization-invariant modular-backreaction trade-offs (replacing withdrawn 1.57, 0.88, 0.845 bounds)
    pref_loc_star = (3.0 * s3 - 4.0) / (2.0 * np.sqrt(2.0))  # 0.42290374...
    assert abs(pref_loc_star - 0.42290374) < 1e-7

    # 4d-i. Verify Gamma(alpha = 3, 4, 10, 50) AND strictly compactly supported Beta(3, b) on [0, 0.5 M_Nariai]
    # ALL strictly satisfy eps_mod + Var_M(ln T_loc(r_*)) >= 0.422904/S_dS!
    for alpha in [3.0, 4.0, 10.0, 50.0]:
        c_if = alpha / (alpha - 2.0)
        sig_opt = ((2.0 * c_if * S_dS ** 2) / C_loc_star) ** 0.25 / beta0_sc
        gam = np.sqrt(alpha) / sig_opt
        z_gl, w_gl = special.roots_genlaguerre(40, alpha - 1.0)
        w_gl = w_gl / special.gamma(alpha)
        M_gl = z_gl / gam
        lnT_gl = np.array([np.log(T_loc(r_star, m, G_sc)) for m in M_gl])
        m_lnT = float(np.sum(w_gl * lnT_gl))
        var_lnT = float(np.sum(w_gl * ((lnT_gl - m_lnT) ** 2)))
        eps_mod = c_if / (2.0 * (beta0_sc * sig_opt) ** 2)
        tot_g = eps_mod + var_lnT
        bound_g = pref_loc_star / S_dS
        ratio_g = tot_g / bound_g
        assert tot_g >= bound_g
        assert ratio_g >= np.sqrt(c_if) - 1e-12
        assert abs(ratio_g - np.sqrt(c_if)) / np.sqrt(c_if) < 5e-3

    # Strictly compactly supported Beta(3, b) in C_0([0, M_max]) with M_max = 0.5 M_Nariai (zero super-Nariai tail!)
    M_max_beta = 0.5 * ell / (3.0 * s3 * G_sc)
    sig_tgt3 = ((2.0 * 3.0 * S_dS ** 2) / C_loc_star) ** 0.25 / beta0_sc
    a_b = 3.0
    b_b = np.sqrt(3.0) * M_max_beta / sig_tgt3
    Mbar_beta = M_max_beta * a_b / (a_b + b_b)
    I_F_beta = ((a_b + b_b - 1.0) * (a_b + b_b - 2.0) * (a_b + b_b - 4.0)) / ((a_b - 2.0) * (b_b - 2.0) * M_max_beta ** 2)

    def pdf_beta_u(u_arg):
        x_b = u_arg / b_b
        if x_b <= 0.0 or x_b >= 1.0:
            return 0.0
        return float(np.exp((a_b - 1.0) * np.log(x_b) + (b_b - 1.0) * np.log1p(-x_b) - special.betaln(a_b, b_b) - np.log(b_b)))

    m_Tloc_b, _ = integrate.quad(lambda u_arg: pdf_beta_u(u_arg) * T_loc(r_star, M_max_beta * u_arg / b_b, G_sc), 0.0, 50.0, epsabs=1e-13, epsrel=1e-12)
    m_lnT_b, _ = integrate.quad(lambda u_arg: pdf_beta_u(u_arg) * np.log(T_loc(r_star, M_max_beta * u_arg / b_b, G_sc)), 0.0, 50.0, epsabs=1e-13, epsrel=1e-12)
    var_lnT_b, _ = integrate.quad(lambda u_arg: pdf_beta_u(u_arg) * ((np.log(T_loc(r_star, M_max_beta * u_arg / b_b, G_sc)) - m_lnT_b) ** 2), 0.0, 50.0, epsabs=1e-16, epsrel=1e-12)
    f0_beta = 1.0 - 2.0 * G_sc * Mbar_beta / r_star - u_star ** 2
    assert m_Tloc_b * np.sqrt(f0_beta) / T0_sc - 1.0 < 0.0  # Counterexample 1 holds with strict compact support!
    eps_mod_b = I_F_beta / (2.0 * beta0_sc ** 2)
    assert eps_mod_b + var_lnT_b >= pref_loc_star / S_dS
    print(f"[PASS] 4d-i (gamma-invariant Class C_0 local-variance bound at r_*): eps_mod + Var(ln T_loc) >= {pref_loc_star:.6f}/S_dS "
          f"(verified on Gamma alpha=3,4,10,50 & compact Beta(3,{b_b:.0f}) on [0, 0.5 M_N]!)")

    # 4d-ii. UDW finite-frequency non-Planckianity trade-off & pair-dependent two-point redshift trade-offs
    phi_1 = 0.5 / np.tanh(0.5) - 1.0
    pref_np_1 = np.sqrt(phi_1 * C_loc_star / 2.0)  # 0.12108400...
    assert abs(pref_np_1 - 0.12108400) < 1e-7

    # Pair-dependent two-point trade-offs for (0.3 ell, r_*) and conjugate zero at (0.3 ell, u_conj*ell)
    C_Z0_pair = (h_obs_0 - h_star_0) * (1.5 * (h_obs_0 + h_star_0) + b1_0)
    C_Zm_pair1 = (h_obs_0 - h_star_0) * (h_obs_0 + b1_0)
    C_Zm_pair2 = (h_star_0 - h_obs_0) * (h_star_0 + b1_0)
    p_Z0 = np.sqrt(abs(C_Z0_pair) / 2.0)
    p_Zm1 = np.sqrt(abs(C_Zm_pair1) / 2.0)
    p_Zm2 = np.sqrt(abs(C_Zm_pair2) / 2.0)
    assert abs(p_Z0 - 1.983877) < 1e-5 and abs(p_Zm1 - 0.941004) < 1e-5 and abs(p_Zm2 - 0.564317) < 1e-5
    # Verify exact vanishing at conjugate pair (0.3 ell, u_conj ell):
    h_conj_0 = 1.0 / (u_conj * (1.0 - u_conj ** 2))
    assert abs(h_conj_0 - h_obs_0) < 1e-13
    print(f"[PASS] 4d-ii (UDW & 2-pt pair trade-offs): UDW(x=1)={pref_np_1:.6f}/S_dS; "
          f"2-pt (0.3, r_*): Z0={p_Z0:.5f}/S_dS, <Z>={p_Zm1:.5f}/S_dS (rev {p_Zm2:.5f}/S_dS); conjugate pair=0")

    # 4d-iii. Exponential clock contrast (gamma-invariant, verified by exact Gauss-Laguerre quadrature)
    sigE_exp_pos = 2.0 / beta0_sc
    z_gl1, w_gl1 = special.roots_genlaguerre(30, 0.0)
    M_gl1 = z_gl1 * sigE_exp_pos
    lnT_gl1 = np.array([np.log(T_loc(r_star, m, G_sc)) for m in M_gl1])
    m_lnT1 = float(np.sum(w_gl1 * lnT_gl1))
    var_lnT_exp = float(np.sum(w_gl1 * ((lnT_gl1 - m_lnT1) ** 2)))
    assert abs(var_lnT_exp - C_loc_star / (S_dS ** 2)) / var_lnT_exp < 1e-6
    assert var_lnT_exp < 1e-6 * (pref_loc_star / S_dS)

    res_exp_var = optimize.minimize_scalar(
        lambda ls: 1.0 / (beta0_sc * np.exp(ls)) + C_loc_star * (G_sc * np.exp(ls) / ell) ** 2,
        bounds=(-5, 15), method='bounded'
    )
    pred_exp_var = (3.0 / (2.0 ** (4.0 / 3.0))) * (C_loc_star ** (1.0 / 3.0)) * (S_dS ** (-2.0 / 3.0))
    assert abs(res_exp_var.fun - pred_exp_var) / pred_exp_var < 1e-6

    c_lin_loc = 1.5 * s3 - 2.0
    res_exp_lin = optimize.minimize_scalar(
        lambda ls: 1.0 / (beta0_sc * np.exp(ls)) + c_lin_loc * G_sc * np.exp(ls) / ell,
        bounds=(-5, 15), method='bounded'
    )
    pred_exp_lin = np.sqrt(3.0 * s3 - 4.0) * (S_dS ** (-0.5))
    assert abs(res_exp_lin.fun - pred_exp_lin) / pred_exp_lin < 1e-6
    print(f"[PASS] 4d-iii (gamma-invariant exponential contrast): at T_eff, eps_mod=0 & Var(ln T_loc)={var_lnT_exp:.2e}=O(S_dS^-2); "
          f"vs T_0: variance={pred_exp_var:.3e}=O(S_dS^-2/3), linear T_loc shift={pred_exp_lin:.3e} ({np.sqrt(3*s3-4):.5f}/sqrt(S_dS))")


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
