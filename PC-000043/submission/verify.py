#!/usr/bin/env python3
"""
Standalone numerical and operator-algebraic verification suite for PC-000043:
Covariant Equilibrium for Systems with a Fluctuating Gravitational Field.

Verifies all four theorems:
  Suite 1: Classical & Narrowed Compact-Manifold Benchmark Obstructions (Theorem 1)
    - Off-shell covariant momentum-map partition function divergence (1911.06224)
    - 4D ADM DeWitt supermetric signature (-,+,+,+,+,+)
    - Exact 2nd variation of -int_{T^3} sqrt(q) R^(3) for TT vs conformal modes
    - Static compact Komar/Lichnerowicz integral identity int_Sigma Delta_q N dV = 0
    - 4D Einstein Static Universe: Eddington breathing instability for SEC barotropic
      fluids (w = 0, 1/3; Lambda > 0) vs oscillatory stability for SEC-violating
      fluid (w = -2/3; Lambda < 0), illustrating the narrowed scope of Theorem 1(b)
  Suite 2: Gravitational Type II_1 / II_inf Equilibrium Classification (Theorem 2)
    - Exact discrete thermofield-double x clock crossed-product realization
    - Trace cyclicity, exact density operator rho = beta_0^{-1} e^{beta_0 q} P(q) Pi
    - Exact operator modular flow sigma_s = alpha_{-(beta_0 - gamma) s} across normal,
      frozen, and reversed regimes AND across narrow/intermediate/wide clock widths
      (confirming exact geometric flow at any width for exponential states!)
    - Exact Type II_1 thermodynamics: S_vN(qbar) = 1 - beta_0 qbar + ln(beta_0 qbar),
      three-way temperature equality (Clausius = Modular = Unruh-DeWitt)
    - Finite-band clock [0, E_max] cooling below T_0 (gamma < 0)
    - Noncommutative Umegaki relative entropy & constrained max-entropy uniqueness
  Suite 3: General Modular Kernel, Boundary Identity & Fisher-Cramer-Rao Bounds (Theorem 3)
    - Non-exponential exact Type II_1 KMS identity & dispersive correlator
    - Closed-form Gaussian modular kernel K_Gauss(s, w) = exp(-w^2/(2 sig_E^2) s(s+i))
    - Closed-form Gamma/Tricomi U modular kernel along KMS strip & real thermal time
    - Universal Fisher-information asymptotics (boundary-vanishing class C_0)
    - Boundary-kink modular-speed shift delta_beta = -P(0^+)
    - Exact identity int_0^inf P Phi_P'' dq = I_F[P] + P'(0^+): Gamma (C_0) vs Exponential
    - Double bound 1/sig_E^2 <= I_F[P] <= 4 (Delta t_clock)^2 across wavefunction families
  Suite 4: Horizonless-Observer 4D SdS Backreaction, Vacuum Two-Horizon Contrast,
           and Corrected State-Class-Specific Modular-Backreaction Trade-Offs (Theorem 4)
    - Exact SdS cosmological horizon r_c(M), S_c(M), kappa_c(M), beta_c(M), O(mu^4)
      series, and exact First Law dS_c/dM = -beta_c(M)
    - Vacuum SdS two-horizon non-equilibrium diagnostic (Choudhury & Padmanabhan,
      gr-qc/0404091): exact r_BH < r_c, T_BH > T_c, k = T_c/T_BH = (1+2x)/(x(x+2)) < 1,
      and non-Planckian two-temperature |U_{-+}> detector response
    - Mean-geometry T_gbar(r), mean-lapse T_<N>(r), exact covariance identity
    - Operational UDW thermometer under Planckian-LDOS ansatz: exact zero-frequency
      reconciliation T_op(r; 0^+) = <T_loc(r; M)>, finite-Omega shift, and generalized
      M-dependent LDOS identity T_op(r; 0^+) = <rho_0 T_loc>/<rho_0>
    - Spatial Tolman violation profiles across u = r/ell in (0, 1): strict positivity
      and minimum at u_* = 1/sqrt(3) for C_gbar^var, C_<N>^var, C_gbar^tot vs sign
      change of C_<N>^tot
    - Corrected two-term trade-off minimization INCLUDING cross term for class C_0
      (reference T_0 = 1/beta_0, thermal probe omega = T_0): exact minima ~1.57/S_dS
      (mean-geometry spatial), ~0.88/S_dS (mean-lapse spatial), ~0.845/S_dS (total
      mean-geometry) at r_* = ell/sqrt(3), plus radial profile check and explicit
      contrast with Theorem 2 exponential clock states (zero non-locality at T_eff,
      O(S_dS^{-2}) backreaction; O(S_dS^{-2/3}) and O(S_dS^{-1/2}) vs fixed T_0)

Dependencies: Python 3 stdlib, numpy, scipy only.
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

    # 1b-iii. Static compact Komar / Lichnerowicz identity on round S^3:
    # For any smooth positive lapse N(chi) on S^3 (ds^2 = dchi^2 + sin^2(chi) dOmega^2),
    # Delta_{S^3} N = sin^{-2}(chi) d/dchi (sin^2(chi) dN/dchi), so int_{S^3} Delta_{S^3} N dV = 0.
    # Verify on non-constant N(chi) = 1 + 0.3 cos(chi) + 0.15 cos(2 chi).
    def lap_N_S3(chi):
        # dN/dchi = -0.3 sin(chi) - 0.3 sin(2 chi)
        # d^2N/dchi^2 = -0.3 cos(chi) - 0.6 cos(2 chi)
        # Delta N = d^2N/dchi^2 + 2 cot(chi) dN/dchi
        dN = -0.3 * np.sin(chi) - 0.3 * np.sin(2.0 * chi)
        d2N = -0.3 * np.cos(chi) - 0.6 * np.cos(2.0 * chi)
        return (d2N * np.sin(chi) ** 2 + 2.0 * np.cos(chi) * np.sin(chi) * dN)  # = (Delta N) * sin^2(chi)

    komar_int, _ = integrate.quad(lap_N_S3, 0.0, np.pi, epsabs=1e-12, epsrel=1e-12)
    komar_int *= 4.0 * np.pi
    assert abs(komar_int) < 1e-13
    print(f"[PASS] 1b-iii: Static compact Komar identity on S^3: int Delta_q N dV = {komar_int:.2e} (rules out vacuum Lambda!=0 & Lambda<0 SEC)")

    # 1b-iv. Einstein Static Universe (R x S^3):
    # (a) SEC barotropic fluids (w = 0 dust, w = 1/3 radiation, Lambda > 0): tachyonic Eddington growth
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

    # (b) Narrowed-scope contrast: SEC-violating barotropic fluid (-1 < w < -1/3, Lambda < 0)
    # e.g., w = -2/3 => 1 + 3w = -1 < 0, Lambda < 0: homogeneous mode oscillates at omega = 1/a0!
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
    t_osc = 2.0 * np.pi / omega_osc  # one full period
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
    # Includes narrow (gamma = 6.0, sig_E << 1/beta0), intermediate (gamma = beta0), and wide (gamma = 0.25)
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

        # Zero dephasing check: |<E1^dag sigma_s(E1)> / <E1^dag E1>| == 1 identically at ANY width!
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

    # 3b. Type II_1 Gamma/Tricomi U modular kernel along KMS strip s = -i*tau
    max_tricomi_err = 0.0
    for alpha in [1.0, 2.5, 5.0]:
        gamma = 1.3
        for w in [0.6, 1.8]:
            for tau in [0.0, 0.25, 0.5, 0.75, 1.0]:
                def int_tau(q):
                    lp1 = alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q) - gamma * q
                    lp2 = alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q - w) - gamma * (q - w)
                    return np.exp((1.0 - tau) * lp1 + tau * lp2)
                K_num, _ = integrate.quad(int_tau, w, np.inf, epsabs=1e-12, epsrel=1e-12, limit=200)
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
    assert max_tricomi_err < 1e-10
    print(f"[PASS] 3b: Type II_1 Gamma/Tricomi U modular kernel along KMS strip s=-i*tau (max_err={max_tricomi_err:.2e})")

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
    # Explains why Fisher-Cramer-Rao lower bound applies to C_0 (P'(0^+)=0) but NOT to exponential P_gamma!
    # (1) Gamma(alpha=8, gamma=1.5) in C_0: Phi''(q) = (alpha-1)/q^2, P'(0^+)=0 => <Phi''> = I_F = gamma^2/(alpha-2)
    mean_phi2_gam, _ = integrate.quad(
        lambda q: np.exp(alpha * np.log(gamma) - special.gammaln(alpha) + (alpha - 1.0) * np.log(q) - gamma * q) * (alpha - 1.0) / (q ** 2),
        0.0, np.inf, epsabs=1e-12, epsrel=1e-12
    )
    assert abs(mean_phi2_gam - I_F_exact) / I_F_exact < 1e-12
    # (2) Exponential P_gamma(q) = gamma e^{-gamma q}: Phi''(q) = 0, I_F = gamma^2, P'(0^+) = -gamma^2 => I_F + P'(0^+) = 0
    gam_e = 1.7
    I_F_exp, _ = integrate.quad(lambda q: gam_e * np.exp(-gam_e * q) * (gam_e ** 2), 0.0, np.inf)
    Pp0_exp = -(gam_e ** 2)
    assert abs(I_F_exp + Pp0_exp) < 1e-14
    # (3) Half-Gaussian: Phi''(q) = 1/sig^2, P'(0^+) = 0 => <Phi''> = I_F = 1/sig^2 (still non-local!)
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
    print("SUITE 4: 4D SdS Backreaction, Two-Horizon Contrast & Trade-Offs (Thm 4)")
    print("=" * 72)

    ell = 1.0
    G = 1.0
    M_nariai = ell / (3.0 * np.sqrt(3.0) * G)

    def rc_exact(M):
        if M == 0.0:
            return ell
        return optimize.brentq(
            lambda r: 1.0 - 2.0 * G * M / r - (r / ell) ** 2,
            ell / np.sqrt(3.0) + 1e-13, ell + 1e-13, xtol=1e-18, rtol=1e-14
        )

    def rbh_exact(M):
        return optimize.brentq(
            lambda r: 1.0 - 2.0 * G * M / r - (r / ell) ** 2,
            1e-14, ell / np.sqrt(3.0) - 1e-13, xtol=1e-18, rtol=1e-14
        )

    def kappa_c(M):
        rc = rc_exact(M)
        return rc / (ell ** 2) - G * M / (rc ** 2)

    def kappa_bh(M):
        rbh = rbh_exact(M)
        return G * M / (rbh ** 2) - rbh / (ell ** 2)

    def beta_c(M):
        return 2.0 * np.pi / kappa_c(M)

    def T_c(M):
        return kappa_c(M) / (2.0 * np.pi)

    def S_c(M):
        rc = rc_exact(M)
        return np.pi * (rc ** 2) / G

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
        rbh_trig = (2.0 * ell / np.sqrt(3.0)) * np.sin(theta / 3.0)
        rc_trig = (2.0 * ell / np.sqrt(3.0)) * np.sin((theta + 2.0 * np.pi) / 3.0)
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

    # Verify non-Planckian two-temperature detector response in vacuum SdS state |U_{-+}> (gr-qc/0404091 Sec III.B)
    M_sds = 0.1 * M_nariai
    r_det = ell / np.sqrt(3.0)
    f_det = 1.0 - 2.0 * G * M_sds / r_det - (r_det / ell) ** 2
    b_bh_loc = (2.0 * np.pi / kappa_bh(M_sds)) * np.sqrt(f_det)
    b_c_loc = (2.0 * np.pi / kappa_c(M_sds)) * np.sqrt(f_det)
    T_bh_loc = 1.0 / b_bh_loc
    T_c_loc = 1.0 / b_c_loc
    # 1+1D U_{-+} response F_+(E) = (1/(e^{b_bh E}-1) + 1/(e^{b_c E}-1))/E, F_-(E) = (1/(1-e^{-b_bh E}) + 1/(1-e^{-b_c E}))/E
    # Effective detailed-balance temperature T_eff(E) = E / ln(F_-(E)/F_+(E)) varies with E!
    def T_Ump(E):
        Fp = 1.0 / np.expm1(b_bh_loc * E) + 1.0 / np.expm1(b_c_loc * E)
        Fm = 1.0 / (-np.expm1(-b_bh_loc * E)) + 1.0 / (-np.expm1(-b_c_loc * E))
        return E / np.log(Fm / Fp)

    T_low = T_Ump(1e-5 * T_c_loc)
    T_mid = T_Ump(2.0 * T_c_loc)
    E_high = 20.0 * T_bh_loc
    T_high = T_Ump(E_high)
    # At E -> 0^+, (Fp, Fm) -> (T_bh+T_c)/E +/- 1 => T_Ump(0^+) = (T_bh_loc + T_c_loc)/2!
    # At E >> T_bh_loc, Fm -> 2 (both channels emit spontaneously) while Fp -> exp(-b_bh_loc E),
    # giving T_Ump(E) = T_bh_loc / (1 + ln(2)/(b_bh_loc E)) -> T_bh_loc as E -> inf!
    T_high_asymp = T_bh_loc / (1.0 + np.log(2.0) / (b_bh_loc * E_high))
    assert abs(T_low - 0.5 * (T_bh_loc + T_c_loc)) / T_low < 1e-6
    assert abs(T_high - T_high_asymp) / T_high_asymp < 1e-8
    assert T_low < T_mid < T_high < T_bh_loc
    print(f"[PASS] 4a-ii: Vacuum SdS (gr-qc/0404091) T_BH > T_c (ratio_err={max_ratio_err:.2e}); |U_-+> non-Planckian T_app(E)={T_low:.3f} -> {T_high:.3f} (vs T_c_loc={T_c_loc:.3f})")

    # 4b. Horizonless compact-observer SdS ensemble Tolman products & operational UDW thermometer
    Mbar = 0.02
    sigM = 1e-3
    xs, ws = np.polynomial.hermite.hermgauss(35)
    ws_n = ws / np.sqrt(np.pi)
    Ms = Mbar + np.sqrt(2.0) * sigM * xs
    # Confirm observer radius R_obs > r_BH(M_max) lies well inside all test radii r_vals
    r_bh_max = rbh_exact(float(np.max(Ms)))
    assert r_bh_max < 0.07 * ell

    h = 1e-5
    Tc0 = T_c(Mbar)
    Tc1 = (T_c(Mbar + h) - T_c(Mbar - h)) / (2.0 * h)
    Tc2 = (T_c(Mbar + h) - 2.0 * Tc0 + T_c(Mbar - h)) / (h ** 2)

    r_vals = np.array([0.2, 0.35, 1.0 / np.sqrt(3.0), 0.75, 0.88]) * ell
    max_Tg_err = 0.0
    max_TN_err = 0.0
    max_cov_err = 0.0
    max_op0_err = 0.0
    max_opw_err = 0.0
    max_ldos_err = 0.0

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

        # (i) Mean-geometry Tolman product
        dTg_num = (mean_Tloc * np.sqrt(f0)) / Tc0 - 1.0
        dTg_pred = (Tc2 / (2.0 * Tc0) + (Tc1 / Tc0) * G / (r * f0) + 1.5 * (G / (r * f0)) ** 2) * sigM ** 2
        assert dTg_num > 0.0
        max_Tg_err = max(max_Tg_err, abs(dTg_num - dTg_pred) / abs(dTg_pred))

        # (ii) Mean-lapse Tolman product
        dTN_num = (mean_Tloc * mean_N - mean_Tc) / Tc0
        dTN_pred = ((Tc1 / Tc0) * G / (r * f0) + 1.0 * (G / (r * f0)) ** 2) * sigM ** 2
        assert dTN_num > 0.0
        max_TN_err = max(max_TN_err, abs(dTN_num - dTN_pred) / abs(dTN_pred))

        # (iii) Exact covariance identity
        cov_TN = float(np.sum(ws_n * (Tloc_M - mean_Tloc) * (N_M - mean_N)))
        max_cov_err = max(max_cov_err, abs((mean_Tloc * mean_N - mean_Tc) + cov_TN))
        assert cov_TN < 0.0

        # (iv) Operational UDW thermometer under Planckian-LDOS ansatz
        Om_zero = 1e-6
        Fp_0 = float(np.sum(ws_n / np.expm1(bloc_M * Om_zero)))
        Fm_0 = float(np.sum(ws_n / (-np.expm1(-bloc_M * Om_zero))))
        beta_op_0 = -np.log(Fp_0 / Fm_0) / Om_zero
        T_op_0 = 1.0 / beta_op_0
        max_op0_err = max(max_op0_err, abs(T_op_0 - mean_Tloc) / mean_Tloc)

        Om_fin = 1.5 / mean_bloc
        Fp_f = float(np.sum(ws_n / np.expm1(bloc_M * Om_fin)))
        Fm_f = float(np.sum(ws_n / (-np.expm1(-bloc_M * Om_fin))))
        beta_op_f = -np.log(Fp_f / Fm_f) / Om_fin
        x_dim = mean_bloc * Om_fin
        shift_num = beta_op_f - beta_op_0
        shift_pred = -(0.5 * Om_fin / np.tanh(0.5 * x_dim) - 1.0 / mean_bloc) * var_bloc
        assert shift_num < 0.0
        max_opw_err = max(max_opw_err, abs(shift_num - shift_pred) / abs(shift_pred))

        # (v) Generalized M-dependent LDOS check: rho_0(r; M) = 1 + 0.5 * (2 G M / r)
        rho0_M = 1.0 + 0.5 * (2.0 * G * Ms / r)
        Fp_g = float(np.sum(ws_n * rho0_M / np.expm1(bloc_M * Om_zero)))
        Fm_g = float(np.sum(ws_n * rho0_M / (-np.expm1(-bloc_M * Om_zero))))
        T_op_g = -Om_zero / np.log(Fp_g / Fm_g)
        T_pred_g = float(np.sum(ws_n * rho0_M * Tloc_M)) / float(np.sum(ws_n * rho0_M))
        max_ldos_err = max(max_ldos_err, abs(T_op_g - T_pred_g) / T_pred_g)

    assert max_Tg_err < 2e-3 and max_TN_err < 2e-3 and max_cov_err < 1e-15
    assert max_op0_err < 1e-10 and max_opw_err < 5e-3 and max_ldos_err < 1e-10
    print(f"[PASS] 4b-i: Horizonless-observer SdS Tolman deviations: T_gbar rel_err={max_Tg_err:.2e}, T_<N> rel_err={max_TN_err:.2e}, cov_err={max_cov_err:.2e}")
    print(f"[PASS] 4b-ii: UDW thermometer: T_op(0^+)=<T_loc> err={max_op0_err:.2e}, finite-Om err={max_opw_err:.2e}, M-dep LDOS err={max_ldos_err:.2e}")

    # 4c. Spatial profiles at Mbar = 0 across u = r/ell in (0, 1)
    u_grid = np.linspace(0.05, 0.95, 901)
    g_u = u_grid * (1.0 - u_grid ** 2)
    C_gbar_var = 1.5 / (g_u ** 2) - 2.0 / g_u
    C_N_var = 1.0 / (g_u ** 2) - 2.0 / g_u
    C_gbar_tot = C_gbar_var - 3.5
    C_N_tot = C_N_var - 3.5

    u_star = 1.0 / np.sqrt(3.0)
    assert np.all(C_gbar_var > 0.0) and np.all(C_N_var > 0.0) and np.all(C_gbar_tot > 0.0)
    assert np.min(C_N_tot) < 0.0 and np.max(C_N_tot) > 0.0  # Total mean-lapse deviation changes sign!
    for arr in [C_gbar_var, C_N_var, C_gbar_tot]:
        assert abs(u_grid[np.argmin(arr)] - u_star) < 1e-3

    C_gbar_var_star = 81.0 / 8.0 - 3.0 * np.sqrt(3.0)
    C_N_var_star = 27.0 / 4.0 - 3.0 * np.sqrt(3.0)
    C_gbar_tot_star = 53.0 / 8.0 - 3.0 * np.sqrt(3.0)
    C_N_tot_star = 13.0 / 4.0 - 3.0 * np.sqrt(3.0)
    assert abs(np.min(C_gbar_var) - C_gbar_var_star) < 1e-5
    assert abs(np.min(C_N_var) - C_N_var_star) < 1e-5
    assert abs(np.min(C_gbar_tot) - C_gbar_tot_star) < 1e-5
    assert abs(np.min(C_N_tot) - C_N_tot_star) < 1e-5
    print(f"[PASS] 4c: Spatial profiles at u_*=1/sqrt(3): C_gbar^var={C_gbar_var_star:.6f}, C_<N>^var={C_N_var_star:.6f}, C_gbar^tot={C_gbar_tot_star:.6f}, C_<N>^tot={C_N_tot_star:.6f} (sign-changing)")

    # 4d. CORRECTED state-class-specific modular-backreaction trade-off bounds (INCLUDING cross term!)
    # Applies to smooth boundary-vanishing clock class C_0 (P(0^+)=P'(0^+)=0, reference T_0=1/beta_0, probe omega=T_0).
    S_dS = 1e8
    G_sc = np.pi / S_dS
    beta0_sc = 2.0 * np.pi * ell

    # Verify across multiple radii u and specifically at u_* = 1/sqrt(3)
    for u_val in [0.25, 0.4, u_star, 0.75, 0.85]:
        gu = u_val * (1.0 - u_val ** 2)
        c_g = (3.0 - 4.0 * gu) / (2.0 * gu ** 2)
        c_n = (1.0 - 2.0 * gu) / (gu ** 2)
        c_gt = c_g - 3.5

        for cname, cval, exact_pref in [
            ("gbar_var", c_g, np.sqrt(3.0 - 4.0 * gu) / (2.0 * gu)),
            ("N_var", c_n, np.sqrt(1.0 - 2.0 * gu) / (np.sqrt(2.0) * gu)),
            ("gbar_tot", c_gt, np.sqrt(c_gt / 2.0)),
        ]:
            def obj(log_s):
                s = np.exp(log_s)
                return 0.5 / ((beta0_sc * s) ** 2) + cval * ((G_sc * s / ell) ** 2)

            res = optimize.minimize_scalar(obj, bounds=(-5, 15), method='bounded')
            err_an = exact_pref / S_dS
            assert abs(res.fun - err_an) / err_an < 1e-6

    # Report exact global minima at r_* = ell/sqrt(3)
    pref_gbar_var = np.sqrt(81.0 / 16.0 - 1.5 * np.sqrt(3.0))  # 1.56984834...
    pref_N_var = np.sqrt(27.0 / 8.0 - 1.5 * np.sqrt(3.0))      # 0.88143282...
    pref_gbar_tot = np.sqrt(53.0 / 16.0 - 1.5 * np.sqrt(3.0))  # 0.84523595...
    assert abs(pref_gbar_var - 1.56984834) < 1e-7
    assert abs(pref_N_var - 0.88143282) < 1e-7
    assert abs(pref_gbar_tot - 0.84523595) < 1e-7
    print(f"[PASS] 4d-i (Class C_0 at r_*=ell/sqrt(3), incl. cross term): "
          f"mean-geom spatial = {pref_gbar_var:.5f}/S_dS (~1.57/S_dS), "
          f"mean-lapse spatial = {pref_N_var:.5f}/S_dS (~0.88/S_dS), "
          f"mean-geom total = {pref_gbar_tot:.5f}/S_dS (~0.845/S_dS)")

    # 4d-ii. Explicit contrast with Theorem 2 exponential clock states P_gamma(q) = gamma e^{-gamma q} Theta(q):
    # (a) Relative to shifted modular temperature T_eff = 1/(beta_0 - gamma): eps_mod^nonloc == 0 identically!
    #     For positive T_eff (e.g. gamma = beta_0/2 => sig_E = 2/beta_0), spatial backreaction is O(S_dS^{-2}) << O(S_dS^{-1})!
    sigE_exp_pos = 2.0 / beta0_sc
    eps_back_exp = C_gbar_var_star * (G_sc * sigE_exp_pos / ell) ** 2
    assert abs(eps_back_exp - C_gbar_var_star / (S_dS ** 2)) / eps_back_exp < 1e-12
    assert eps_back_exp < 1e-6 * (pref_gbar_var / S_dS)

    # (b) Relative to fixed unperturbed reference T_0 = 1/beta_0: linear shift 1/(beta_0 sig_E) competes with backreaction:
    #     vs O(sig_E^2) spatial non-constancy -> (3 / 2^{4/3}) C^{1/3} S_dS^{-2/3}
    #     vs O(sig_E) linear mean-mass horizon shift 2 G_N Mbar / ell = 2 G_N sig_E / ell -> 2 S_dS^{-1/2}
    res_exp_var = optimize.minimize_scalar(
        lambda ls: 1.0 / (beta0_sc * np.exp(ls)) + C_gbar_var_star * (G_sc * np.exp(ls) / ell) ** 2,
        bounds=(-5, 15), method='bounded'
    )
    pred_exp_var = (3.0 / (2.0 ** (4.0 / 3.0))) * (C_gbar_var_star ** (1.0 / 3.0)) * (S_dS ** (-2.0 / 3.0))
    assert abs(res_exp_var.fun - pred_exp_var) / pred_exp_var < 1e-6

    res_exp_lin = optimize.minimize_scalar(
        lambda ls: 1.0 / (beta0_sc * np.exp(ls)) + 2.0 * G_sc * np.exp(ls) / ell,
        bounds=(-5, 15), method='bounded'
    )
    pred_exp_lin = 2.0 * (S_dS ** (-0.5))
    assert abs(res_exp_lin.fun - pred_exp_lin) / pred_exp_lin < 1e-6
    print(f"[PASS] 4d-ii (Exponential clock contrast): at T_eff, eps_mod=0 & eps_back={eps_back_exp:.2e}=O(S_dS^-2); "
          f"vs fixed T_0: spatial trade-off={pred_exp_var:.3e}=O(S_dS^-2/3), mean-mass shift={pred_exp_lin:.3e}=2/sqrt(S_dS)")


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
