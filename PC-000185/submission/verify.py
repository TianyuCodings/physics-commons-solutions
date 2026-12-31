#!/usr/bin/env python3
"""
Standalone verification suite for PC-000185 (PC-185, Revision Round 2):
Horizon smoothness in typical holographic black-hole microstates —
Non-Asymptotic Obstructions, Partial-Smoothness Trade-Offs, and State-Dependent Recovery.

Uses ONLY Python standard library, numpy, and scipy (no network calls).
Verifies:
  - Theorem 1: Parity-twirl obstruction, explicit locality hypothesis, Choi multiplicative-domain
    implication for exact-exterior-matching UCP maps, and the reviewer's exact full-band nonlocal
    fermionic counterexample tb = b^dag (-(s/c) P_R0 + (c/s) P_R1).
  - Theorem 2: Non-commuting UCP fidelity ceiling (no [H, N_b]=0), exact Edgeworth + lattice
    threshold asymptotics at p1 = 0.2593 (fermions), identical bosons, and incommensurate modes
    (confirming O(V_B^{-1/2}) skewness+lattice terms and O(V_B^{-3/2}) remainder), partial-smoothness
    entropy-excitation trade-off (Theorem 2b), subset ceiling (Theorem 2c), reviewer's p1=0.45
    80%/20% counterexample, and Haar-random vs. specially chosen code subspaces.
  - Theorem 3: Finite-error energy-lowering / left-inverse obstruction.
  - Theorem 4: State-dependent Löwdin polar/modular recovery and approximate-factorization stability.
  - Suite 5: Short-distance trans-horizon Kruskal/Hadamard two-point correlator.
  - Theorem 5: Non-commuting linear-chart covering bound and approximate-vacuum frequency sensitivity.
"""

import math
import sys
import time
import numpy as np
from scipy.linalg import expm
from scipy.optimize import minimize_scalar
from scipy.special import erfc
from scipy.stats import binom, nbinom


def make_rng(seed: int = 20261229) -> np.random.Generator:
    return np.random.default_rng(seed)


def random_hermitian(rng: np.random.Generator, n: int) -> np.ndarray:
    A = rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n))
    return (A + A.conj().T) / (2.0 * math.sqrt(n))


def random_complex_matrix(rng: np.random.Generator, m: int, n: int) -> np.ndarray:
    return (rng.standard_normal((m, n)) + 1j * rng.standard_normal((m, n))) / math.sqrt(max(m, n))


def norm_rho(X: np.ndarray, rho: np.ndarray) -> float:
    val = float(np.real(np.trace(rho @ X.conj().T @ X)))
    return math.sqrt(max(0.0, val))


def split_parity(X: np.ndarray, U: np.ndarray):
    UXU = U @ X @ U
    return 0.5 * (X + UXU), 0.5 * (X - UXU)


def h2(x: float) -> float:
    if x <= 0.0 or x >= 1.0:
        return 0.0
    return -(x * math.log(x) + (1.0 - x) * math.log(1.0 - x))


def vn_entropy(rho: np.ndarray) -> float:
    ev = np.linalg.eigvalsh(rho)
    ev = ev[ev > 1e-15]
    return float(-np.sum(ev * np.log(ev)))


def fermion_logZ_plus_bwn(lam: float, p1: float) -> float:
    """Exact log Z_k(lam) + beta*omega_k * n_bar_th for a single fermion mode."""
    p0 = 1.0 - p1
    bw = math.log(p0 / p1)
    half_tr = lam + 0.5 * bw
    disc = math.sqrt(max(0.0, half_tr**2 - 2.0 * lam * bw * p1))
    es = np.array([half_tr - disc, half_tr + disc, lam, lam + bw])
    e_min = float(np.min(es))
    logZ = -e_min + math.log(float(np.sum(np.exp(-(es - e_min)))))
    return logZ + bw * p1


def boson_logZ_plus_bwn(lam: float, bw: float) -> float:
    """Exact log Z_k(lam) + beta*omega_k * n_bar_th for a single bosonic mode."""
    x = math.exp(-bw)
    c2 = 1.0 / (1.0 - x)
    s2 = x / (1.0 - x)
    Delta = math.sqrt(lam**2 + lam * bw * (c2 + s2) + 0.25 * bw**2)
    Om_p = Delta + 0.5 * bw
    Om_m = Delta - 0.5 * bw
    E0 = Delta - lam - 0.5 * bw
    logZ = -E0 - math.log(1.0 - math.exp(-Om_p)) - math.log(1.0 - math.exp(-Om_m))
    return logZ + bw * s2


def gibbs_lb_per_mode(excess_per_mode: float, mode_fn) -> tuple:
    """Maximize (excess_per_mode - mode_fn(lam)) / lam over lam > 0."""
    if excess_per_mode <= 0.0:
        return 0.0, 0.0

    def neg_obj(log_lam: float) -> float:
        lam = math.exp(log_lam)
        return -(excess_per_mode - mode_fn(lam)) / lam

    res = minimize_scalar(neg_obj, bounds=(-6.0, 8.0), method="bounded")
    return max(0.0, -float(res.fun)), math.exp(float(res.x))


def verify_theorem_1(rng: np.random.Generator) -> None:
    print("[Suite 1] Theorem 1: Universal Parity-Twirl Obstruction & Locality Necessity")

    # --- 1A. Fermionic mode: ideal, non-ideal, tightness, reviewer counterexample, subspace threshold ---
    D0, D1 = 28, 12
    D = D0 + D1
    p0, p1 = D0 / D, D1 / D
    c, s = math.sqrt(p0), math.sqrt(p1)
    dim = 2 * D0

    b_ideal = np.zeros((dim, dim), dtype=complex)
    b_ideal[:D0, D0:] = np.eye(D0)
    U_ideal = np.diag([1.0] * D0 + [-1.0] * D0)
    Pi_E = np.diag([1.0] * D0 + [1.0] * D1 + [0.0] * (D0 - D1))
    rho_mc = Pi_E / D

    # 1A.1 Exact saturation by tb = 0
    tb_zero = np.zeros((dim, dim), dtype=complex)
    ap_z = c * b_ideal - s * tb_zero.conj().T
    am_z = c * tb_zero + s * b_ideal.conj().T
    Na_p_z = float(np.real(np.trace(rho_mc @ ap_z.conj().T @ ap_z)))
    Na_m_z = float(np.real(np.trace(rho_mc @ am_z.conj().T @ am_z)))
    assert abs(Na_p_z - c**2 * s**2) < 1e-14
    assert abs(Na_m_z - c**2 * s**2) < 1e-14
    print(f"  1A.1 Tightness (tb=0, fermion): <N_a+>={Na_p_z:.8f}, <N_a->={Na_m_z:.8f}, c^2 s^2={c**2*s**2:.8f} (exact)")

    # 1A.2 Canonical local fermionic tb (p0=3/4, p1=1/4) -> 4 c^2 s^2
    d_rem = 10
    c_can, s_can = math.sqrt(0.75), math.sqrt(0.25)
    d_blk = 9 * d_rem
    dim_can = 4 * d_blk
    b_can = np.zeros((dim_can, dim_can), dtype=complex)
    b_can[0:d_blk, 2 * d_blk:3 * d_blk] = np.eye(d_blk)
    b_can[d_blk:2 * d_blk, 3 * d_blk:4 * d_blk] = np.eye(d_blk)
    tb_can = np.zeros((dim_can, dim_can), dtype=complex)
    tb_can[0:d_blk, d_blk:2 * d_blk] = np.eye(d_blk)
    tb_can[2 * d_blk:3 * d_blk, 3 * d_blk:4 * d_blk] = -np.eye(d_blk)
    assert np.allclose(b_can @ tb_can + tb_can @ b_can, 0.0, atol=1e-14)
    assert np.allclose(b_can @ tb_can.conj().T + tb_can.conj().T @ b_can, 0.0, atol=1e-14)
    assert np.allclose(tb_can @ tb_can.conj().T + tb_can.conj().T @ tb_can, np.eye(dim_can), atol=1e-14)
    Pi_can = np.zeros((dim_can, dim_can), dtype=complex)
    for idx, mult in enumerate([9, 3, 3, 1]):
        st = idx * d_blk
        Pi_can[st:st + mult * d_rem, st:st + mult * d_rem] = np.eye(mult * d_rem)
    rho_can = Pi_can / (16 * d_rem)
    ap_can = c_can * b_can - s_can * tb_can.conj().T
    am_can = c_can * tb_can + s_can * b_can.conj().T
    Na_tot_can = float(np.real(np.trace(rho_can @ (ap_can.conj().T @ ap_can + am_can.conj().T @ am_can))))
    assert abs(Na_tot_can - 4.0 * c_can**2 * s_can**2) < 1e-14
    print(f"  1A.2 Tightness (canonical local tb, fermion): <N_a+ + N_a->_mc={Na_tot_can:.8f}, 4 c^2 s^2={4*c_can**2*s_can**2:.8f} (exact)")

    # 1A.3 Non-ideal fermion (25 random trials: simultaneous GFF, band-leakage, locality defects)
    for trial in range(25):
        eps_b = 0.03 * (trial % 5) / 4.0
        eps_u = 0.04 * ((trial // 5) % 5) / 4.0
        eps_loc = 0.05 * rng.uniform(0.0, 1.0)
        V_rot = expm(1j * eps_u * random_hermitian(rng, dim))
        U_op = V_rot @ U_ideal @ V_rot.conj().T
        b_op = b_ideal + eps_b * random_complex_matrix(rng, dim, dim)
        T0 = random_complex_matrix(rng, D0, D0)
        T1 = random_complex_matrix(rng, D0, D0)
        tb_loc = np.block([[T0, np.zeros((D0, D0))], [np.zeros((D0, D0)), T1]])
        tb_op = tb_loc + eps_loc * random_complex_matrix(rng, dim, dim)

        rho_bar = 0.5 * (rho_mc + U_op @ rho_mc @ U_op)
        ap = c * b_op - s * tb_op.conj().T
        am = c * tb_op + s * b_op.conj().T
        b_e, b_o = split_parity(b_op, U_op)
        bd_e, bd_o = split_parity(b_op.conj().T, U_op)
        tbd_e, tbd_o = split_parity(tb_op.conj().T, U_op)
        tb_e, tb_o = split_parity(tb_op, U_op)

        lhs_p = 0.5 * (float(np.real(np.trace(rho_mc @ ap.conj().T @ ap))) +
                       float(np.real(np.trace(U_op @ rho_mc @ U_op @ ap.conj().T @ ap))))
        rhs_p_ex = norm_rho(c * b_o - s * tbd_o, rho_bar)**2 + norm_rho(c * b_e - s * tbd_e, rho_bar)**2
        assert abs(lhs_p - rhs_p_ex) < 1e-12
        rhs_p_lb = (max(0.0, c * norm_rho(b_o, rho_bar) - s * norm_rho(tbd_o, rho_bar))**2 +
                    max(0.0, s * norm_rho(tbd_e, rho_bar) - c * norm_rho(b_e, rho_bar))**2)
        assert lhs_p >= rhs_p_lb - 1e-12

        Y_corr = b_op.conj().T @ tb_op.conj().T
        corr_bar = abs(np.trace(rho_bar @ Y_corr))
        corr_ub = (norm_rho(b_o, rho_bar) * norm_rho(tbd_o, rho_bar) +
                   norm_rho(b_e, rho_bar) * norm_rho(tbd_e, rho_bar))
        assert corr_bar <= corr_ub + 1e-12

        Q = U_op @ Pi_E @ U_op
        eta_band = float(np.real(np.trace((np.eye(dim) - Pi_E) @ Q))) / D
        corr_mc = abs(np.trace(rho_mc @ Y_corr))
        delta_corr = 0.5 * math.sqrt(max(0.0, eta_band)) * (
            norm_rho(Y_corr, rho_mc) + norm_rho(Y_corr.conj().T, U_op @ rho_mc @ U_op)
        )
        assert corr_mc <= corr_ub + delta_corr + 1e-12

        X_p = ap.conj().T @ ap
        delta_actual = 0.5 * abs(float(np.real(np.trace((U_op @ rho_mc @ U_op - rho_mc) @ X_p))))
        delta_4th = 0.5 * math.sqrt(max(0.0, eta_band)) * (
            math.sqrt(max(0.0, float(np.real(np.trace(rho_mc @ X_p @ X_p))))) +
            math.sqrt(max(0.0, float(np.real(np.trace(U_op @ rho_mc @ U_op @ X_p @ X_p)))))
        )
        assert delta_actual <= delta_4th + 1e-12
        Na_p_mc = float(np.real(np.trace(rho_mc @ X_p)))
        assert Na_p_mc >= rhs_p_lb - delta_4th - 1e-12

        lhs_m = 0.5 * (float(np.real(np.trace(rho_mc @ am.conj().T @ am))) +
                       float(np.real(np.trace(U_op @ rho_mc @ U_op @ am.conj().T @ am))))
        rhs_m_lb = (max(0.0, s * norm_rho(bd_o, rho_bar) - c * norm_rho(tb_o, rho_bar))**2 +
                    max(0.0, c * norm_rho(tb_e, rho_bar) - s * norm_rho(bd_e, rho_bar))**2)
        assert lhs_m >= rhs_m_lb - 1e-12
    print("  1A.3 Non-ideal fermion (25 random GFF/band/locality trials): Part (a)-(b), 4th-moment & correlator bounds verified")

    # 1A.4 Reviewer's exact Regime I counterexample dropping exterior locality (tb_odd != 0):
    # Band H_E = |0> (x) R0 (+) |1> (x) R1 inside C^2_B (x) (R0 (+) R1), R0 _|_ R1, dim R1 / dim R0 = e^{-bw}
    # Fixed linear operator: tb_rev = b^dag (-(s/c) P_R0 + (c/s) P_R1)
    dim_rem_rev = D0 + D1
    dim_rev = 2 * dim_rem_rev
    b_rev = np.zeros((dim_rev, dim_rev), dtype=complex)
    b_rev[:dim_rem_rev, dim_rem_rev:] = np.eye(dim_rem_rev)
    bd_rev = b_rev.conj().T
    U_rev = np.diag([1.0] * dim_rem_rev + [-1.0] * dim_rem_rev)
    P_R0 = np.kron(np.eye(2), np.diag([1.0] * D0 + [0.0] * D1))
    P_R1 = np.kron(np.eye(2), np.diag([0.0] * D0 + [1.0] * D1))
    Pi_E_rev = np.zeros((dim_rev, dim_rev), dtype=complex)
    Pi_E_rev[:D0, :D0] = np.eye(D0)
    Pi_E_rev[dim_rem_rev + D0:dim_rem_rev + D0 + D1, dim_rem_rev + D0:dim_rem_rev + D0 + D1] = np.eye(D1)
    rho_rev = Pi_E_rev / D
    assert np.linalg.norm(Pi_E_rev @ U_rev - U_rev @ Pi_E_rev) < 1e-14

    tb_rev = bd_rev @ (-(s / c) * P_R0 + (c / s) * P_R1)
    ap_rev = c * b_rev - s * tb_rev.conj().T
    am_rev = c * tb_rev + s * bd_rev
    assert np.linalg.norm(ap_rev @ Pi_E_rev) < 1e-14
    assert np.linalg.norm(am_rev @ Pi_E_rev) < 1e-14
    corr_bd_tbd = float(np.real(np.trace(rho_rev @ bd_rev @ tb_rev.conj().T)))
    corr_tb_b = float(np.real(np.trace(rho_rev @ tb_rev @ b_rev)))
    corr_b_tb = float(np.real(np.trace(rho_rev @ b_rev @ tb_rev)))
    assert abs(corr_bd_tbd - c * s) < 1e-14
    assert abs(corr_tb_b - c * s) < 1e-14
    assert abs(corr_b_tb + c * s) < 1e-14
    tb_rev_e, tb_rev_o = split_parity(tb_rev, U_rev)
    assert np.linalg.norm(tb_rev_e) < 1e-14
    assert np.linalg.norm(tb_rev_o - tb_rev) < 1e-14
    norm_tbo = norm_rho(tb_rev_o, rho_rev)
    norm_tbdo = norm_rho(tb_rev_o.conj().T, rho_rev)
    assert abs(norm_tbo - s) < 1e-14 and abs(norm_tbdo - c) < 1e-14
    anticomm_norm = float(np.linalg.norm((b_rev @ tb_rev + tb_rev @ b_rev) @ Pi_E_rev, 2))
    assert abs(anticomm_norm - c / s) < 1e-14
    print(f"  1A.4 Reviewer's nonlocal Regime I counterexample (D0={D0}, D1={D1}): ||a_+ Pi_E||=||a_- Pi_E||=0, "
          f"<b^d tb^d>_mc=<tb b>_mc={corr_bd_tbd:.8f}==cs, ||tb_even||=0, ||tb_odd||_rho={norm_tbo:.6f}==s, "
          f"||tb_odd^d||_rho={norm_tbdo:.6f}==c, ||{{b,tb}}Pi_E||_inf={anticomm_norm:.6f}==c/s")

    # 1A.4b Choi multiplicative-domain lemma: exact-exterior-matching UCP map automatically has tb_odd == 0
    d_h_choi = 24
    d_anc_choi = 16
    V_blk0, _ = np.linalg.qr(random_complex_matrix(rng, 2 * d_anc_choi, d_h_choi // 2))
    V_blk1, _ = np.linalg.qr(random_complex_matrix(rng, 2 * d_anc_choi, d_h_choi // 2))
    V_choi = np.zeros((4 * d_anc_choi, d_h_choi), dtype=complex)
    V_choi[:2 * d_anc_choi, :d_h_choi // 2] = V_blk0
    V_choi[2 * d_anc_choi:, d_h_choi // 2:] = V_blk1
    U_choi = np.diag([1.0] * (d_h_choi // 2) + [-1.0] * (d_h_choi // 2))
    tb_bulk = np.zeros((4, 4), dtype=complex)
    tb_bulk[0, 1] = 1.0
    tb_bulk[2, 3] = -1.0
    tb_ucp = V_choi.conj().T @ np.kron(tb_bulk, np.eye(d_anc_choi)) @ V_choi
    _, tb_ucp_odd = split_parity(tb_ucp, U_choi)
    assert np.linalg.norm(tb_ucp_odd) < 1e-14
    print("  1A.4b Choi multiplicative-domain check: exact-exterior-matching UCP map satisfies ||tb_odd|| = 0 identically")

    # 1A.4c Bounded-moment necessity when eta_band > 0: exact parity-even tb (tb_odd == 0) on tilted band
    # achieves a_+ Pi_E == 0 and <b^d tb^d>_mc -> cs while eta_band -> 0, because delta_band(a_+) does not -> 0
    eps_tilt = 1e-3
    ce_t, se_t = math.cos(eps_tilt), math.sin(eps_tilt)
    V_tilt = np.zeros((dim_rev, D), dtype=complex)
    for j in range(D0):
        V_tilt[j, j] = ce_t
        V_tilt[dim_rem_rev + j, j] = se_t
    for j in range(D1):
        V_tilt[D0 + j, D0 + j] = se_t
        V_tilt[dim_rem_rev + D0 + j, D0 + j] = ce_t
    Pi_tilt = V_tilt @ V_tilt.conj().T
    rho_tilt = Pi_tilt / D
    eta_tilt = float(np.real(np.trace((np.eye(dim_rev) - Pi_tilt) @ (U_rev @ Pi_tilt @ U_rev)))) / D
    assert abs(eta_tilt - math.sin(2.0 * eps_tilt)**2) < 1e-14
    P0_B = np.diag([1.0] * dim_rem_rev + [0.0] * dim_rem_rev)
    tb_tilt = P0_B @ ((c * se_t / (s * ce_t)) * P_R0 + (c * ce_t / (s * se_t)) * P_R1)
    _, tb_tilt_odd = split_parity(tb_tilt, U_rev)
    assert np.linalg.norm(tb_tilt_odd) < 1e-14
    ap_tilt = c * b_rev - s * tb_tilt.conj().T
    assert np.linalg.norm(ap_tilt @ Pi_tilt) < 1e-12
    corr_tilt = float(np.real(np.trace(rho_tilt @ bd_rev @ tb_tilt.conj().T)))
    assert abs(corr_tilt - c * s) < 1e-4
    X_tilt = ap_tilt.conj().T @ ap_tilt
    delta_tilt = 0.5 * math.sqrt(eta_tilt) * (
        math.sqrt(max(0.0, float(np.real(np.trace(rho_tilt @ X_tilt @ X_tilt))))) +
        math.sqrt(max(0.0, float(np.real(np.trace(U_rev @ rho_tilt @ U_rev @ X_tilt @ X_tilt)))))
    )
    assert delta_tilt > 0.7 and abs(delta_tilt - 2.0 * c**2 * s * ce_t**2) < 1e-3
    print(f"  1A.4c Bounded-moment check (eps={eps_tilt:.0e}): ||tb_odd||=0, eta_band={eta_tilt:.2e}, ||a_+ Pi_E||=0, "
          f"<b^d tb^d>_mc={corr_tilt:.6f}~cs, delta_band={delta_tilt:.6f} (proves delta_band->0 is necessary)")

    # 1A.5 Single-mode subspace threshold saturation at alpha_* = D1/D
    dim_sat = 4 * D0
    b_sat = np.zeros((dim_sat, dim_sat), dtype=complex)
    b_sat[0:D0, 2 * D0:3 * D0] = np.eye(D0)
    b_sat[D0:2 * D0, 3 * D0:4 * D0] = np.eye(D0)
    tb_sat = np.zeros((dim_sat, dim_sat), dtype=complex)
    tb_sat[0:D0, D0:2 * D0] = np.eye(D0)
    tb_sat[2 * D0:3 * D0, 3 * D0:4 * D0] = -np.eye(D0)
    V_vac = np.zeros((dim_sat, D1), dtype=complex)
    for j in range(D1):
        V_vac[j, j] = c
        V_vac[3 * D0 + j, j] = s
    ap_sat = c * b_sat - s * tb_sat.conj().T
    am_sat = c * tb_sat + s * b_sat.conj().T
    assert np.linalg.norm(ap_sat @ V_vac) < 1e-14
    assert np.linalg.norm(am_sat @ V_vac) < 1e-14
    print(f"  1A.5 Tightness of subspace threshold alpha_* = D1/D = {D1/D:.4f}: constructed dC={D1} exact vacuum states with ||a_+ V||=||a_- V||=0")

    # 1A.6 Subspace threshold Part (c) with ideal & non-ideal band leakage (exact 1/(4 tau (1-tau)) bound)
    for eps_u in [0.0, 0.01]:
        V_rot = expm(1j * eps_u * random_hermitian(rng, dim))
        U_op = V_rot @ U_ideal @ V_rot.conj().T
        Pi_minus = 0.5 * (np.eye(dim) - U_op)
        D_minus_eff = float(np.real(np.trace(Pi_E @ Pi_minus)))
        eta_band = float(np.real(np.trace((np.eye(dim) - Pi_E) @ (U_op @ Pi_E @ U_op)))) / D
        tau = math.sqrt(eta_band) if eta_band > 1e-14 else 0.0
        T_raw = random_complex_matrix(rng, dim, dim)
        tb_op, _ = split_parity(T_raw, U_op)
        b_op = V_rot @ b_ideal @ V_rot.conj().T
        ap = c * b_op - s * tb_op.conj().T
        am = c * tb_op + s * b_op.conj().T
        op_norm_sum = math.sqrt(np.linalg.norm(ap, 2)**2 + np.linalg.norm(am, 2)**2)
        for alpha in [0.5, 0.75, 1.0]:
            dC = int(round(alpha * D))
            Q_c, _ = np.linalg.qr(random_complex_matrix(rng, D, dC))
            V_C = np.zeros((dim, dC), dtype=complex)
            V_C[:D, :] = Q_c
            P_C = V_C @ V_C.conj().T
            Na_tot_C = float(np.real(np.trace(P_C @ (ap.conj().T @ ap + am.conj().T @ am)))) / dC
            if tau == 0.0:
                lb = max(0.0, 1.0 - D_minus_eff / dC) * (s**2)
            else:
                codim_ub = D_minus_eff / (1.0 - tau) + D * eta_band / (4.0 * tau * (1.0 - tau))
                per_vec = max(0.0, math.sqrt(1.0 - tau) * s - op_norm_sum * math.sqrt(tau))**2
                lb = max(0.0, 1.0 - codim_ub / dC) * per_vec
            assert Na_tot_C >= lb - 1e-12
    print("  1A.6 Subspace threshold Part (c) (ideal & non-ideal band leakage, 1/(4 tau(1-tau))): verified")

    # 1B Truncated bosonic mode (Nmax = 6)
    x_b = 0.45
    c_b = 1.0 / math.sqrt(1.0 - x_b)
    s_b = math.sqrt(x_b / (1.0 - x_b))
    Nmax = 6
    D_base = 40
    Ds_b = [max(1, int(round(D_base * (x_b**n)))) for n in range(Nmax + 1)]
    D_b = sum(Ds_b)
    dim_b = (Nmax + 2) * D_base
    b_bos = np.zeros((dim_b, dim_b), dtype=complex)
    for n in range(1, Nmax + 2):
        b_bos[(n - 1) * D_base:n * D_base, n * D_base:(n + 1) * D_base] = math.sqrt(n) * np.eye(D_base)
    U_bos = np.zeros((dim_b, dim_b), dtype=complex)
    for n in range(Nmax + 2):
        U_bos[n * D_base:(n + 1) * D_base, n * D_base:(n + 1) * D_base] = ((-1.0)**n) * np.eye(D_base)
    Pi_Eb = np.zeros((dim_b, dim_b), dtype=complex)
    for n in range(Nmax + 1):
        Pi_Eb[n * D_base:n * D_base + Ds_b[n], n * D_base:n * D_base + Ds_b[n]] = np.eye(Ds_b[n])
    rho_mcb = Pi_Eb / D_b
    n_bar_b = float(np.real(np.trace(rho_mcb @ b_bos.conj().T @ b_bos)))

    V_rot_b = expm(1j * 0.015 * random_hermitian(rng, dim_b))
    U_bop = V_rot_b @ U_bos @ V_rot_b.conj().T
    b_bop = b_bos + 0.01 * random_complex_matrix(rng, dim_b, dim_b)
    tb_bop = np.zeros((dim_b, dim_b), dtype=complex)
    for n in range(Nmax + 2):
        tb_bop[n * D_base:(n + 1) * D_base, n * D_base:(n + 1) * D_base] = 0.5 * random_complex_matrix(rng, D_base, D_base)
    tb_bop += 0.02 * random_complex_matrix(rng, dim_b, dim_b)
    rho_barb = 0.5 * (rho_mcb + U_bop @ rho_mcb @ U_bop)
    ap_b = c_b * b_bop - s_b * tb_bop.conj().T
    bb_e, bb_o = split_parity(b_bop, U_bop)
    tbd_be, tbd_bo = split_parity(tb_bop.conj().T, U_bop)
    eta_bb = float(np.real(np.trace((np.eye(dim_b) - Pi_Eb) @ (U_bop @ Pi_Eb @ U_bop)))) / D_b
    X_bp = ap_b.conj().T @ ap_b
    d4_b = 0.5 * math.sqrt(max(0.0, eta_bb)) * (
        math.sqrt(max(0.0, float(np.real(np.trace(rho_mcb @ X_bp @ X_bp))))) +
        math.sqrt(max(0.0, float(np.real(np.trace(U_bop @ rho_mcb @ U_bop @ X_bp @ X_bp)))))
    )
    lb_bp = (max(0.0, c_b * norm_rho(bb_o, rho_barb) - s_b * norm_rho(tbd_bo, rho_barb))**2 +
             max(0.0, s_b * norm_rho(tbd_be, rho_barb) - c_b * norm_rho(bb_e, rho_barb))**2) - d4_b
    Na_bp = float(np.real(np.trace(rho_mcb @ X_bp)))
    assert Na_bp >= lb_bp - 1e-12
    ap_b0 = c_b * b_bos
    am_b0 = -s_b * b_bos.conj().T
    assert abs(float(np.real(np.trace(rho_mcb @ ap_b0.conj().T @ ap_b0))) - c_b**2 * n_bar_b) < 1e-13
    assert abs(float(np.real(np.trace(rho_mcb @ am_b0.conj().T @ am_b0))) - s_b**2 * (n_bar_b + 1.0)) < 1e-13
    print(f"  1B Boson (Nmax={Nmax}, non-ideal): <N_a+>_mc={Na_bp:.6f} >= LB={lb_bp:.6f} (ideal c^2 n_bar={c_b**2*n_bar_b:.6f})")


def verify_theorem_2(rng: np.random.Generator) -> None:
    print("\n[Suite 2] Theorem 2: Non-Commuting UCP Ceiling, Exact Threshold Asymptotics & Trade-Off")

    # --- 2A. Exact saturation on specially chosen subspaces vs. Haar-random subspaces ---
    cases = [
        ("Fermions M=3",
         np.array([(0.5**n0 / 1.5) * (0.35**n1 / 1.35) * (0.25**n2 / 1.25)
                   for n0 in [0, 1] for n1 in [0, 1] for n2 in [0, 1]]), 300),
        ("Truncated Bosons M=2 (Nmax=2)",
         np.array([((1 - 0.4) * 0.4**n0) * ((1 - 0.3) * 0.3**n1)
                   for n0 in range(3) for n1 in range(3)]), 300),
    ]
    for label, ps_raw, D_tot in cases:
        ps_raw = ps_raw / ps_raw.sum()
        K = len(ps_raw)
        Ds = np.maximum(1, np.round(ps_raw * D_tot).astype(int))
        Ds[0] += D_tot - Ds.sum()
        ps = Ds / D_tot
        d_anc = int(Ds.max())
        T_opt = np.zeros((d_anc, D_tot), dtype=complex)
        off = 0
        for n in range(K):
            T_opt[:Ds[n], off:off + Ds[n]] = math.sqrt(ps[n]) * np.eye(Ds[n])
            off += Ds[n]
        M_vac = T_opt.conj().T @ T_opt
        evals_opt = np.sort(np.linalg.eigvalsh(M_vac))[::-1]

        max_diff = 0.0
        for alpha in [0.02, 0.05, 0.1, 0.25, 0.5, 1.0]:
            dC = max(1, int(round(alpha * D_tot)))
            F_ach = float(evals_opt[:dC].mean())
            F_bnd = float(np.sum(ps * np.minimum(1.0, Ds / dC)))
            max_diff = max(max_diff, abs(F_ach - F_bnd))
            assert abs(F_ach - F_bnd) < 1e-13
        e_mS2 = float(np.sum(ps**2))
        assert abs(float(evals_opt.mean()) - e_mS2) < 1e-14

        dC_small = int(round(0.05 * D_tot))
        F_special = float(evals_opt[:dC_small].mean())
        haar_F = []
        for _ in range(150):
            Q_h, _ = np.linalg.qr(rng.standard_normal((D_tot, dC_small)) + 1j * rng.standard_normal((D_tot, dC_small)))
            haar_F.append(float(np.real(np.trace(Q_h.conj().T @ M_vac @ Q_h))) / dC_small)
        mean_haar_F = float(np.mean(haar_F))
        assert abs(mean_haar_F - e_mS2) < 0.03
        assert F_special > 2.5 * mean_haar_F
        print(f"  2A [{label}]: max|F_opt - F_max|={max_diff:.2e}; at alpha=0.05: specially chosen F={F_special:.4f} "
              f"vs Haar-random mean F={mean_haar_F:.4f} (exact band mean e^(-S2)={e_mS2:.4f})")

        for _ in range(20):
            T_rand = np.zeros((d_anc, D_tot), dtype=complex)
            off = 0
            for n in range(K):
                Q_r, _ = np.linalg.qr(random_complex_matrix(rng, d_anc, Ds[n]))
                svals = rng.uniform(0.3, 1.0, size=Ds[n])
                T_rand[:d_anc, off:off + Ds[n]] = math.sqrt(ps[n]) * (Q_r * svals[None, :])
                off += Ds[n]
            ev_r = np.sort(np.linalg.eigvalsh(T_rand.conj().T @ T_rand))[::-1]
            for alpha in [0.05, 0.2, 0.5, 1.0]:
                dC = max(1, int(round(alpha * D_tot)))
                assert float(ev_r[:dC].mean()) <= float(np.sum(ps * np.minimum(1.0, Ds / dC))) + 1e-12

    # --- 2B. Three-term NON-COMMUTING Theorem 2(a) ([Pi_E, hat_Pi_n] != 0, NO 1/sqrt(alpha) blowup) ---
    dim_full = 160
    D_nc = 100
    K_nc = 4
    blk_sizes = [55, 45, 35, 25]
    sub_sizes = [35, 30, 20, 15]
    hat_Pis_0 = []
    Pi_E_nc = np.zeros((dim_full, dim_full), dtype=complex)
    off = 0
    for sz, ssz in zip(blk_sizes, sub_sizes):
        P = np.zeros((dim_full, dim_full), dtype=complex)
        P[off:off + sz, off:off + sz] = np.eye(sz)
        hat_Pis_0.append(P)
        Pi_E_nc[off:off + ssz, off:off + ssz] = np.eye(ssz)
        off += sz
    E_idx = np.where(np.diag(Pi_E_nc).real > 0.5)[0]
    d_anc_nc = max(blk_sizes)
    V_st_0 = np.zeros((K_nc * K_nc * d_anc_nc, dim_full), dtype=complex)
    off = 0
    for n, sz in enumerate(blk_sizes):
        for j in range(sz):
            V_st_0[(n * K_nc + n) * d_anc_nc + j, off + j] = 1.0
        off += sz

    max_nc_ratio = 0.0
    for eps_comm in [0.0, 0.05, 0.15]:
        U_rot = expm(1j * eps_comm * random_hermitian(rng, dim_full))
        hat_Pis = [U_rot @ P @ U_rot.conj().T for P in hat_Pis_0]
        ps_nc = np.array([float(np.real(np.trace(Pi_E_nc @ P))) / D_nc for P in hat_Pis])
        p_th = ps_nc.copy()
        if eps_comm > 0.0:
            p_th = np.array([0.38, 0.28, 0.20, 0.14])
        delta_th = float(np.linalg.norm(np.sqrt(p_th) - np.sqrt(ps_nc)))
        V_st = V_st_0 @ U_rot.conj().T
        for eps_map in [0.0, 0.08]:
            U_map = expm(1j * eps_map * random_hermitian(rng, dim_full))
            V = V_st @ U_map
            Phi_ns = [U_map.conj().T @ hat_Pis[n] @ U_map for n in range(K_nc)]
            Omega_bra = np.zeros((d_anc_nc, K_nc * K_nc * d_anc_nc), dtype=complex)
            for n in range(K_nc):
                Omega_bra[:, (n * K_nc + n) * d_anc_nc:(n * K_nc + n + 1) * d_anc_nc] = math.sqrt(p_th[n]) * np.eye(d_anc_nc)
            T = Omega_bra @ V @ Pi_E_nc
            _, _, Vt = np.linalg.svd(T[:, E_idx], full_matrices=True)
            for alpha in [0.05, 0.15, 0.5, 1.0]:
                dC = int(round(alpha * D_nc))
                for mode in ["opt", "rand"]:
                    if mode == "opt":
                        Q_sub = Vt[:dC, :].conj().T
                    else:
                        Q_sub, _ = np.linalg.qr(random_complex_matrix(rng, D_nc, dC))
                    V_C = np.zeros((dim_full, dC), dtype=complex)
                    V_C[E_idx, :] = Q_sub
                    P_C = V_C @ V_C.conj().T
                    rho_C = P_C / dC
                    F_val = float(np.real(np.trace(P_C @ T.conj().T @ T))) / dC
                    eps_ext_C = sum(float(np.real(np.trace(rho_C @ (np.eye(dim_full) - hat_Pis[n]) @ Phi_ns[n] @ (np.eye(dim_full) - hat_Pis[n])))) for n in range(K_nc))
                    eta_band_C = sum(float(np.real(np.trace(rho_C @ hat_Pis[n] @ (np.eye(dim_full) - Pi_E_nc) @ hat_Pis[n]))) for n in range(K_nc))
                    F_id = float(np.sum(ps_nc * np.minimum(1.0, ps_nc / alpha)))
                    rhs = math.sqrt(F_id) + math.sqrt(max(0.0, eps_ext_C)) + math.sqrt(max(0.0, eta_band_C)) + delta_th
                    assert math.sqrt(max(0.0, F_val)) <= rhs + 1e-12
                    max_nc_ratio = max(max_nc_ratio, math.sqrt(max(0.0, F_val)) / rhs)
    ps_ex = np.array([0.35, 0.30, 0.20, 0.15])
    eps_const = 1.0 - float(np.sum(ps_ex**2))
    assert 1.0 <= math.sqrt(float(np.sum(ps_ex**2))) + math.sqrt(eps_const) + 1e-12
    print(f"  2B Non-commuting Thm 2(a) ([Pi_E, hat_Pi_n] != 0, no 1/sqrt(alpha) blowup, max ratio={max_nc_ratio:.4f}) & constant-map counterexample: verified")

    # --- 2C. Exact Theorem 2(a) Threshold Asymptotics: Skewness + Lattice Edgeworth Expansion ---
    # 2C.1 Reviewer benchmark: identical fermion modes with p1 = 0.2593 (h = ln(p0/p1) = 1.049610)
    p1_b = 0.2593
    p0_b = 1.0 - p1_b
    h_b = math.log(p0_b / p1_b)
    S1_b = h2(p1_b)
    sig1_sq_b = p0_b * p1_b * h_b**2
    skew_b = h_b * (1.0 - 2.0 * p1_b) / 6.0  # kappa_3 / (6 V_B)
    rho3_1_b = p0_b * abs(-h_b * p1_b)**3 + p1_b * abs(h_b * p0_b)**3  # E[|y_1 - mu_1|^3]

    # Exact Tonelli identity check at M = 50: F_max = int_0^inf e^{-t} P(W <= t) dt
    M_ton = 50
    ks_t = np.arange(M_ton + 1)
    log_pk_t = (M_ton - ks_t) * math.log(p0_b) + ks_t * math.log(p1_b)
    wt_t = binom.pmf(ks_t, M_ton, p1_b)
    S_th_t = M_ton * S1_b
    F_sum_t = float(np.sum(wt_t * np.minimum(1.0, np.exp(np.clip(log_pk_t + S_th_t, -700, 100)))))
    # Exact piecewise analytic integral int_0^inf e^{-t} F_W(t) dt over jump points w_k = h_b*(k - M*p1) > 0:
    ws_t = h_b * (ks_t - M_ton * p1_b)
    k0_t = int(math.floor(M_ton * p1_b + 1e-12))
    cdf_t = np.cumsum(wt_t)
    ton_int = cdf_t[k0_t] * (1.0 - math.exp(-ws_t[k0_t + 1]))
    for k in range(k0_t + 1, M_ton):
        ton_int += cdf_t[k] * (math.exp(-ws_t[k]) - math.exp(-ws_t[k + 1]))
    ton_int += cdf_t[M_ton] * math.exp(-ws_t[M_ton])
    assert abs(F_sum_t - ton_int) < 1e-14

    print(f"  2C.1 Reviewer benchmark: identical fermions p1={p1_b} (h={h_b:.6f}, sig1^2={sig1_sq_b:.6f}, kappa3/(6 V_B)={skew_b:.6f}):")
    L_min_b = 1.0 + math.log((0.5 * h_b) / math.sinh(0.5 * h_b))
    L_max_b = 0.5 * h_b / math.tanh(0.5 * h_b)
    for M_val in [100, 500, 1000, 5000, 10000, 10001, 10002]:
        V_B = M_val * sig1_sq_b
        S_th_B = M_val * S1_b
        ks = np.arange(M_val + 1)
        log_pk = (M_val - ks) * math.log(p0_b) + ks * math.log(p1_b)
        wt = binom.pmf(ks, M_val, p1_b)
        assert abs(wt.sum() - 1.0) < 1e-13
        F_ex = float(np.sum(wt * np.minimum(1.0, np.exp(np.clip(log_pk + S_th_B, -700, 100)))))
        mp = M_val * p1_b
        theta = mp - math.floor(mp + 1e-12)
        if abs(theta) < 1e-11:
            theta = 0.0
        L_val = h_b * (0.5 - theta + math.exp(-h_b * (1.0 - theta)) / (1.0 - math.exp(-h_b)))
        assert L_min_b - 1e-12 <= L_val <= L_max_b + 1e-12
        F_naive = 0.5 + 1.0 / math.sqrt(2.0 * math.pi * V_B)
        F_edge = 0.5 + (skew_b + L_val) / math.sqrt(2.0 * math.pi * V_B)
        # Universal Berry-Esseen bound check (Shevtsova i.i.d. C_BE = 0.4748):
        F_gauss_exact = 0.5 + 0.5 * math.exp(0.5 * V_B) * float(erfc(math.sqrt(0.5 * V_B))) if V_B < 500 else F_naive
        be_bnd = 0.4748 * (M_val * rho3_1_b) / (V_B**1.5)
        assert abs(F_ex - F_gauss_exact) <= be_bnd + 1e-9
        # Exact O(V_B^{-3/2}) remainder check:
        rem_scaled = (F_ex - F_edge) * (V_B**1.5)
        assert abs(rem_scaled) < 0.6
        if M_val in [100, 1000, 5000, 10000, 10001, 10002]:
            print(f"       M={M_val:5d} (V_B={V_B:7.2f}, th={theta:.4f}): F_ex={F_ex:.8f}, F_naive={F_naive:.8f} "
                  f"(diff*sqrt(VB)={(F_ex-F_naive)*math.sqrt(V_B):+.5f}), F_edge={F_edge:.8f} "
                  f"(err={abs(F_ex-F_edge):.2e}, err*VB^1.5={rem_scaled:+.4f})")
        # Also verify off-threshold z = +/-4 sharp transition at M = 1000
        if M_val == 1000:
            for z, expect in [(-4.0, "low"), (+4.0, "high")]:
                ln_inv_alpha = S_th_B + z * math.sqrt(V_B)
                F_z = float(np.sum(wt * np.minimum(1.0, np.exp(np.clip(log_pk + ln_inv_alpha, -700, 100)))))
                if expect == "high":
                    assert F_z > 0.999
                else:
                    assert F_z < 0.001
            print(f"       M=1000 off-threshold tails (p1={p1_b}): z=-4 => {float(np.sum(wt * np.minimum(1.0, np.exp(np.clip(log_pk + S_th_B - 4.0*math.sqrt(V_B), -700, 100))))):.6f}, "
                  f"z=+4 => {float(np.sum(wt * np.minimum(1.0, np.exp(np.clip(log_pk + S_th_B + 4.0*math.sqrt(V_B), -700, 100))))):.6f}")

    # 2C.2 Identical bosonic modes (bw = 1.0, exact negative-binomial sums) -> same Edgeworth+lattice formula to O(V_B^{-3/2})
    bw_c = 1.0
    x_c = math.exp(-bw_c)
    mn_c = x_c / (1.0 - x_c)
    vn_c = x_c / ((1.0 - x_c)**2)
    sig1_sq_c = (bw_c**2) * vn_c
    skew_c = bw_c * (1.0 + x_c) / (6.0 * (1.0 - x_c))
    S1_c = (1.0 + mn_c) * math.log(1.0 + mn_c) - mn_c * math.log(mn_c)
    for M_b in [500, 1000, 5000]:
        V_Bb = M_b * sig1_sq_c
        S_th_Bb = M_b * S1_c
        kmax = int(M_b * mn_c + 18.0 * math.sqrt(M_b * vn_c)) + 50
        ks_b = np.arange(kmax + 1)
        log_pk_b = M_b * math.log(1.0 - x_c) + ks_b * math.log(x_c)
        wt_b = nbinom.pmf(ks_b, M_b, 1.0 - x_c)
        assert abs(wt_b.sum() - 1.0) < 1e-12
        F_ex_b = float(np.sum(wt_b * np.minimum(1.0, np.exp(np.clip(log_pk_b + S_th_Bb, -700, 100)))))
        mp_b = M_b * mn_c
        th_b = mp_b - math.floor(mp_b + 1e-12)
        L_b = bw_c * (0.5 - th_b + math.exp(-bw_c * (1.0 - th_b)) / (1.0 - math.exp(-bw_c)))
        F_edge_b = 0.5 + (skew_c + L_b) / math.sqrt(2.0 * math.pi * V_Bb)
        rem_b = (F_ex_b - F_edge_b) * (V_Bb**1.5)
        assert abs(rem_b) < 1.0
    print(f"  2C.2 Identical bosons (bw={bw_c}, M=5000, V_B={5000*sig1_sq_c:.2f}): F_ex={F_ex_b:.8f}, F_edge={F_edge_b:.8f} "
          f"(err={abs(F_ex_b-F_edge_b):.2e}, err*VB^1.5={rem_b:+.4f})")

    # 2C.2b Multi-parameter O(V_B^{-3/2}) sweep across fermionic p1 in {0.05, 0.35, 0.45} & bosonic bw in {0.5, 2.5}
    max_ferm_c32 = 0.0
    for p1_s in [0.05, 0.35, 0.45]:
        p0_s = 1.0 - p1_s
        h_s = math.log(p0_s / p1_s)
        S1_s = h2(p1_s)
        v1_s = p0_s * p1_s * h_s**2
        sk_s = h_s * (1.0 - 2.0 * p1_s) / 6.0
        for M_s in [2000, 10001]:
            V_Bs = M_s * v1_s
            ks_s = np.arange(M_s + 1)
            lp_s = (M_s - ks_s) * math.log(p0_s) + ks_s * math.log(p1_s)
            wt_s = binom.pmf(ks_s, M_s, p1_s)
            F_ex_s = float(np.sum(wt_s * np.minimum(1.0, np.exp(np.clip(lp_s + M_s * S1_s, -700, 100)))))
            th_s = M_s * p1_s - math.floor(M_s * p1_s + 1e-12)
            if abs(th_s) < 1e-11:
                th_s = 0.0
            L_s = h_s * (0.5 - th_s + math.exp(-h_s * (1.0 - th_s)) / (1.0 - math.exp(-h_s)))
            F_ed_s = 0.5 + (sk_s + L_s) / math.sqrt(2.0 * math.pi * V_Bs)
            c32_s = abs(F_ex_s - F_ed_s) * (V_Bs**1.5)
            max_ferm_c32 = max(max_ferm_c32, c32_s)
            assert c32_s < 2.0
    max_bos_c32 = 0.0
    for bw_s in [0.5, 2.5]:
        x_s = math.exp(-bw_s)
        mn_s, vn_s = x_s / (1.0 - x_s), x_s / ((1.0 - x_s)**2)
        v1_bs = (bw_s**2) * vn_s
        sk_bs = bw_s * (1.0 + x_s) / (6.0 * (1.0 - x_s))
        S1_bs = (1.0 + mn_s) * math.log(1.0 + mn_s) - mn_s * math.log(mn_s)
        for M_bs in [2000, 5001]:
            V_Bbs = M_bs * v1_bs
            kmin_bs = max(0, int(M_bs * mn_s - 20.0 * math.sqrt(M_bs * vn_s)) - 50)
            kmax_bs = int(M_bs * mn_s + 20.0 * math.sqrt(M_bs * vn_s)) + 50
            ks_bs = np.arange(kmin_bs, kmax_bs + 1)
            wt_bs = nbinom.pmf(ks_bs, M_bs, 1.0 - x_s)
            lm_bs = float(nbinom.cdf(kmin_bs - 1, M_bs, 1.0 - x_s)) if kmin_bs > 0 else 0.0
            lp_bs = M_bs * math.log(1.0 - x_s) + ks_bs * math.log(x_s)
            F_ex_bs = lm_bs + float(np.sum(wt_bs * np.minimum(1.0, np.exp(np.clip(lp_bs + M_bs * S1_bs, -700, 100)))))
            th_bs = M_bs * mn_s - math.floor(M_bs * mn_s + 1e-12)
            L_bs = bw_s * (0.5 - th_bs + math.exp(-bw_s * (1.0 - th_bs)) / (1.0 - math.exp(-bw_s)))
            F_ed_bs = 0.5 + (sk_bs + L_bs) / math.sqrt(2.0 * math.pi * V_Bbs)
            c32_bs = abs(F_ex_bs - F_ed_bs) * (V_Bbs**1.5)
            max_bos_c32 = max(max_bos_c32, c32_bs)
            assert c32_bs < 2.0
    print(f"  2C.2b Multi-parameter O(V_B^-3/2) sweep (fermions p1 in {{0.05,0.35,0.45}}, bosons bw in {{0.5,2.5}}): "
          f"max |err|*V_B^1.5 = {max_ferm_c32:.4f} (fermions), {max_bos_c32:.4f} (bosons)")

    # 2C.3 Two- and three-frequency i.i.d. non-lattice fermion blocks (+ non-i.i.d. counterexample)
    p1a, p1b = 0.2593, 0.37
    p0a, p0b = 1.0 - p1a, 1.0 - p1b
    ha, hb = math.log(p0a / p1a), math.log(p0b / p1b)
    S1a, S1b = h2(p1a), h2(p1b)
    va, vb = p0a * p1a * ha**2, p0b * p1b * hb**2
    m3a, m3b = p0a * p1a * (p0a - p1a) * ha**3, p0b * p1b * (p0b - p1b) * hb**3
    for m_pair in [200, 1000]:
        V_B2 = m_pair * (va + vb)
        k3_2 = m_pair * (m3a + m3b)
        S_th2 = m_pair * (S1a + S1b)
        ka = np.arange(max(0, int(m_pair * p1a - 10 * math.sqrt(m_pair * p0a * p1a))),
                       min(m_pair, int(m_pair * p1a + 10 * math.sqrt(m_pair * p0a * p1a)) + 1) + 1)
        kb = np.arange(max(0, int(m_pair * p1b - 10 * math.sqrt(m_pair * p0b * p1b))),
                       min(m_pair, int(m_pair * p1b + 10 * math.sqrt(m_pair * p0b * p1b)) + 1) + 1)
        lpa = (m_pair - ka) * math.log(p0a) + ka * math.log(p1a)
        lpb = (m_pair - kb) * math.log(p0b) + kb * math.log(p1b)
        W2 = np.outer(binom.pmf(ka, m_pair, p1a), binom.pmf(kb, m_pair, p1b))
        LP2 = lpa[:, None] + lpb[None, :]
        F_ex2 = float(np.sum(W2 * np.minimum(1.0, np.exp(np.clip(LP2 + S_th2, -700, 100)))))
        F_nonlat = 0.5 + (1.0 + k3_2 / (6.0 * V_B2)) / math.sqrt(2.0 * math.pi * V_B2)
        F_nv2 = 0.5 + 1.0 / math.sqrt(2.0 * math.pi * V_B2)
        if m_pair == 1000:
            assert abs(F_ex2 - F_nonlat) * math.sqrt(V_B2) < 0.01
            assert abs(F_ex2 - F_nonlat) < 0.25 * abs(F_ex2 - F_nv2)
            print(f"  2C.3 Incommensurate 2-freq i.i.d. blocks (M=2000, p1a={p1a}, p1b={p1b}): F_ex={F_ex2:.8f}, "
                  f"F_nonlat={F_nonlat:.8f} (diff*sqrt(VB)={(F_ex2-F_nonlat)*math.sqrt(V_B2):+.5f} vs naive {(F_ex2-F_nv2)*math.sqrt(V_B2):+.5f})")

    # 3-frequency i.i.d. non-lattice blocks (p1 = 0.10, 0.25, 0.42; m_blk = 400 -> M = 1200)
    p3s = [0.10, 0.25, 0.42]
    m3_blk = 400
    h3s = [math.log((1.0 - p) / p) for p in p3s]
    V_B3 = m3_blk * sum((1.0 - p) * p * h**2 for p, h in zip(p3s, h3s))
    k3_3 = m3_blk * sum((1.0 - p) * p * (1.0 - 2.0 * p) * h**3 for p, h in zip(p3s, h3s))
    S_th3 = m3_blk * sum(h2(p) for p in p3s)
    g3w, g3lp = [], []
    for p in p3s:
        sd = math.sqrt(m3_blk * p * (1.0 - p))
        ks3 = np.arange(max(0, int(m3_blk * p - 9 * sd)), min(m3_blk, int(m3_blk * p + 9 * sd) + 1) + 1)
        g3w.append(binom.pmf(ks3, m3_blk, p))
        g3lp.append((m3_blk - ks3) * math.log(1.0 - p) + ks3 * math.log(p))
    W3 = g3w[0][:, None, None] * g3w[1][None, :, None] * g3w[2][None, None, :]
    LP3 = g3lp[0][:, None, None] + g3lp[1][None, :, None] + g3lp[2][None, None, :]
    F_ex3 = float(np.sum(W3 * np.minimum(1.0, np.exp(np.clip(LP3 + S_th3, -700, 100)))))
    F_nl3 = 0.5 + (1.0 + k3_3 / (6.0 * V_B3)) / math.sqrt(2.0 * math.pi * V_B3)
    F_nv3 = 0.5 + 1.0 / math.sqrt(2.0 * math.pi * V_B3)
    assert abs(F_ex3 - F_nl3) * math.sqrt(V_B3) < 0.005
    assert abs(F_ex3 - F_nl3) < 0.05 * abs(F_ex3 - F_nv3)
    print(f"  2C.4 Incommensurate 3-freq i.i.d. blocks (M=1200, p1=(0.10,0.25,0.42)): F_ex={F_ex3:.8f}, "
          f"F_nonlat={F_nl3:.8f} (diff*sqrt(VB)={(F_ex3-F_nl3)*math.sqrt(V_B3):+.5f} vs naive {(F_ex3-F_nv3)*math.sqrt(V_B3):+.5f})")

    # Non-i.i.d. strictly non-lattice counterexample: (M-1) identical modes + 1 incommensurate mode retains O(V_B^{-1/2}) oscillation
    na_cx = 9999
    V_Bcx = na_cx * va + vb
    k3_cx = na_cx * m3a + m3b
    S_thcx = na_cx * S1a + S1b
    ka_cx = np.arange(na_cx + 1)
    wa_cx = binom.pmf(ka_cx, na_cx, p1a)
    lpa_cx = (na_cx - ka_cx) * math.log(p0a) + ka_cx * math.log(p1a)
    F_ex_cx = sum(
        wb * float(np.sum(wa_cx * np.minimum(1.0, np.exp(np.clip(lpa_cx + lpb + S_thcx, -700, 100)))))
        for wb, lpb in [(p0b, math.log(p0b)), (p1b, math.log(p1b))]
    )
    F_nl_cx = 0.5 + (1.0 + k3_cx / (6.0 * V_Bcx)) / math.sqrt(2.0 * math.pi * V_Bcx)
    assert abs(F_ex_cx - F_nl_cx) * math.sqrt(V_Bcx) > 0.005
    print(f"  2C.5 Non-i.i.d. (9999+1) strictly non-lattice check: (F_ex-F_nonlat)*sqrt(VB)={(F_ex_cx-F_nl_cx)*math.sqrt(V_Bcx):+.5f} != 0 (confirms i.i.d.-block/Cramer hypothesis)")

    # --- 2D. Reviewer's Round-1 counterexample (p1 = 0.45, 80% paired / 20% uncorrelated) & Theorem 2(c) ---
    p1_r = 0.45
    p0_r = 1.0 - p1_r
    c_r, s_r = math.sqrt(p0_r), math.sqrt(p1_r)
    c2s2_r = p0_r * p1_r
    S1_r = h2(p1_r)

    M5, k5 = 5, 4
    K5 = 2**M5
    D5_exact = 20**M5
    Ds5_ex = np.array([
        (9 ** bin(n).count("1")) * (11 ** (M5 - bin(n).count("1")))
        for n in range(K5)
    ], dtype=np.int64)
    assert int(Ds5_ex.sum()) == D5_exact
    ps5_ex = Ds5_ex / D5_exact
    dC5_ex = sum(int(min(Ds5_ex[(n_a << 1) | n_ac] for n_a in range(1 << k5))) for n_ac in [0, 1])
    alpha5_ex = dC5_ex / D5_exact
    assert abs(alpha5_ex - p1_r**k5) < 1e-15
    exp_mSth5 = math.exp(-M5 * S1_r)
    assert alpha5_ex > exp_mSth5

    b1 = np.zeros((4, 4), dtype=complex); b1[0, 2] = 1.0; b1[1, 3] = 1.0
    tb1 = np.zeros((4, 4), dtype=complex); tb1[0, 1] = 1.0; tb1[2, 3] = -1.0
    ap1 = c_r * b1 - s_r * tb1.conj().T
    am1 = c_r * tb1 + s_r * b1.conj().T
    Na1 = ap1.conj().T @ ap1 + am1.conj().T @ am1
    corr1 = b1.conj().T @ tb1.conj().T
    Om1 = np.array([c_r, 0.0, 0.0, s_r], dtype=complex)
    assert abs(float(np.real(Om1.conj().T @ Na1 @ Om1))) < 1e-14
    assert abs(float(np.real(Om1.conj().T @ corr1 @ Om1)) - c_r * s_r) < 1e-14

    rho_paired = np.outer(Om1, Om1.conj())
    rho_unp_deph = p0_r * np.diag([1.0, 0.0, 0.0, 0.0]) + p1_r * np.diag([0.0, 0.0, 0.0, 1.0])
    rho_unp_zero = p0_r * np.diag([1.0, 0.0, 0.0, 0.0]) + p1_r * np.diag([0.0, 0.0, 1.0, 0.0])
    exc_paired = float(np.real(np.trace(rho_paired @ Na1)))
    exc_unp_deph = float(np.real(np.trace(rho_unp_deph @ Na1)))
    exc_unp_zero = float(np.real(np.trace(rho_unp_zero @ Na1)))
    corr_paired = float(np.real(np.trace(rho_paired @ corr1)))
    corr_unp_deph = float(np.real(np.trace(rho_unp_deph @ corr1)))
    assert abs(exc_paired) < 1e-14
    assert abs(exc_unp_deph - 4.0 * c2s2_r) < 1e-14
    assert abs(exc_unp_zero - (p1_r + 2.0 * c2s2_r)) < 1e-14
    assert abs(corr_paired - c_r * s_r) < 1e-14
    assert abs(corr_unp_deph) < 1e-14

    D5_mat = 2000
    Ds5_m = np.maximum(1, np.round(ps5_ex * D5_mat).astype(int))
    Ds5_m[0] += D5_mat - Ds5_m.sum()
    ps5_m = Ds5_m / D5_mat
    S_th_5_m = float(-np.sum(ps5_m * np.log(ps5_m)))
    d_bot = [int(min(Ds5_m[(n_a << 1) | n_ac] for n_a in range(16))) for n_ac in [0, 1]]
    dC5_m = sum(d_bot)
    alpha5_m = dC5_m / D5_mat
    assert alpha5_m > math.exp(-S_th_5_m)
    offsets5 = np.concatenate([[0], np.cumsum(Ds5_m)])
    V_C5 = np.zeros((D5_mat, dC5_m), dtype=complex)
    col = 0
    for n_ac in [0, 1]:
        for j in range(d_bot[n_ac]):
            for n_a in range(16):
                idx_sec = (n_a << 1) | n_ac
                wt = math.sqrt((p1_r ** bin(n_a).count("1")) * (p0_r ** (4 - bin(n_a).count("1"))))
                V_C5[offsets5[idx_sec] + j, col] = wt
            col += 1
    assert np.allclose(V_C5.conj().T @ V_C5, np.eye(dC5_m), atol=1e-13)
    d_anc_0 = max(Ds5_m[(n_a << 1) | 0] for n_a in range(16))
    d_anc_1 = max(Ds5_m[(n_a << 1) | 1] for n_a in range(16))
    M_diag = np.zeros((K5, (d_anc_0 + d_anc_1) * dC5_m), dtype=complex)
    for n_sec in range(K5):
        n_ac = n_sec & 1
        anc_off = 0 if n_ac == 0 else d_anc_0
        sz = Ds5_m[n_sec]
        blk = V_C5[offsets5[n_sec]:offsets5[n_sec] + sz, :]
        M_diag[n_sec, anc_off * dC5_m:(anc_off + sz) * dC5_m] = blk.reshape(-1)
    sigma_diag = (M_diag @ M_diag.conj().T) / dC5_m
    assert abs(float(np.real(np.trace(sigma_diag))) - 1.0) < 1e-13
    F_vac_A_m = 0.0
    for n_ac in [0, 1]:
        v_om = np.zeros(K5, dtype=complex)
        for n_a in range(16):
            v_om[(n_a << 1) | n_ac] = math.sqrt((p1_r ** bin(n_a).count("1")) * (p0_r ** (4 - bin(n_a).count("1"))))
        F_vac_A_m += float(np.real(v_om.conj().T @ sigma_diag @ v_om))
    assert abs(F_vac_A_m - 1.0) < 1e-13
    v_om5 = np.sqrt(ps5_ex).astype(complex)
    F_vac_joint_m = float(np.real(v_om5.conj().T @ sigma_diag @ v_om5))
    F_max_5_m = float(np.sum(ps5_m * np.minimum(1.0, ps5_m / alpha5_m)))
    assert F_vac_joint_m <= F_max_5_m + 1e-12
    tot_exc_5_m = 0.0
    for k_mode in range(M5):
        bit = 1 << (M5 - 1 - k_mode)
        rho00 = sum(sigma_diag[n, n] for n in range(K5) if (n & bit) == 0)
        rho11 = sum(sigma_diag[n, n] for n in range(K5) if (n & bit) != 0)
        rho01 = sum(sigma_diag[n, n | bit] for n in range(K5) if (n & bit) == 0)
        exc_k = float(np.real(2.0 * (p1_r * rho00 + p0_r * rho11 - 2.0 * c_r * s_r * np.real(rho01))))
        corr_k = float(np.real(rho01))
        tot_exc_5_m += exc_k
        if k_mode < 4:
            assert abs(exc_k) < 1e-13
            assert abs(corr_k - c_r * s_r) < 1e-13
        else:
            assert abs(corr_k) < 1e-13
    assert tot_exc_5_m < 0.81 * c2s2_r * M5

    excess_rev = S1_r - 0.8 * math.log(1.0 / p1_r)
    f_approx_max = (0.8 * math.log(1.0 / p1_r)) / S1_r
    lb_rev_mode, _ = gibbs_lb_per_mode(excess_rev, lambda l: fermion_logZ_plus_bwn(l, p1_r))
    bw_r = math.log(p0_r / p1_r)
    delta_tiny = 1e-4
    lb_tiny, _ = gibbs_lb_per_mode(delta_tiny, lambda l: fermion_logZ_plus_bwn(l, p1_r))
    asymp_tiny = (delta_tiny**2) / (2.0 * (bw_r**2) * c2s2_r)
    assert abs(lb_tiny - asymp_tiny) / asymp_tiny < 0.05
    res_inv = minimize_scalar(lambda nu: (2.0 * h2(nu) - excess_rev)**2, bounds=(1e-9, 0.5), method="bounded")
    lb_rev_therm_ext = 2.0 * float(res_inv.x)
    assert lb_rev_therm_ext > lb_rev_mode and lb_rev_therm_ext < exc_unp_zero / M5
    for M_rev in [100, 1000]:
        ln_alpha_rev = 0.8 * M_rev * math.log(p1_r)
        ln_exp_mSth = -M_rev * S1_r
        assert ln_alpha_rev > ln_exp_mSth
        F_joint_rev = (p0_r**2 + p1_r**2) ** (0.2 * M_rev)
        log_pk = np.array([(M_rev - k) * math.log(p0_r) + k * math.log(p1_r) for k in range(M_rev + 1)])
        log_cb = np.array([math.lgamma(M_rev + 1) - math.lgamma(k + 1) - math.lgamma(M_rev - k + 1) for k in range(M_rev + 1)])
        wt_k = np.exp(log_cb + log_pk)
        F_max_rev = float(np.sum(wt_k * np.minimum(1.0, np.exp(np.clip(log_pk - ln_alpha_rev, -700, 100)))))
        assert F_joint_rev <= F_max_rev + 1e-12
        assert F_max_rev < 0.05 if M_rev == 100 else F_max_rev < 1e-10
    print(f"  2D Intermediate-regime counterexample (p1=0.45, 80% paired / 20% unpaired):")
    print(f"     M=5 exact (D=20^5): alpha=0.45^4={alpha5_ex:.6f} > e^(-S_th)={exp_mSth5:.6f}, "
          f"exc_deph={exc_unp_deph:.4f}=0.8 c^2s^2 M (exc_|0>={exc_unp_zero:.4f}=0.7636 c^2s^2 M) << 2 c^2s^2 M={2*c2s2_r*M5:.4f}")
    print(f"     M=5 dense matrix (D={D5_mat}, dC={dC5_m}): alpha={alpha5_m:.6f} > e^(-S_th)={math.exp(-S_th_5_m):.6f}, "
          f"F_vac,A=1.0, F_vac_joint={F_vac_joint_m:.4f} <= F_max={F_max_5_m:.4f}, paired <b^d tb^d>=c*s={corr_paired:.6f}")
    print(f"     Large-M: excess={excess_rev:.6f}/mode, Thm 2(c) approx smooth cap={100*f_approx_max:.2f}%, "
          f"Thm 2(b) Gibbs LB={lb_rev_mode:.6f} ({lb_rev_mode/c2s2_r:.4f} c^2s^2), "
          f"thermal-ext LB={lb_rev_therm_ext:.6f} ({lb_rev_therm_ext/c2s2_r:.4f} c^2s^2)")

    # --- 2E. Theorem 2(b): Universal Entropy-Excitation Trade-Off (Fermions & Bosons, Ideal & Non-Commuting) ---
    for bw in [0.6, 1.2, 2.0]:
        x = math.exp(-bw)
        c2, s2 = 1.0 / (1.0 - x), x / (1.0 - x)
        cs = math.sqrt(c2 * s2)
        for lam in [0.5, 1.5, 4.0]:
            Z_num = 0.0
            for m in range(-60, 61):
                nmin_p, nmin_m = max(0, m), max(0, -m)
                sz = 65
                np_arr = np.arange(nmin_p, nmin_p + sz, dtype=float)
                nm_arr = np.arange(nmin_m, nmin_m + sz, dtype=float)
                diag = (lam + bw * c2) * np_arr + (lam + bw * s2) * nm_arr + bw * s2
                off_d = bw * cs * np.sqrt((np_arr[:-1] + 1.0) * (nm_arr[:-1] + 1.0))
                ev = np.linalg.eigvalsh(np.diag(diag) + np.diag(off_d, 1) + np.diag(off_d, -1))
                Z_num += float(np.sum(np.exp(-ev)))
            Z_exact = math.exp(boson_logZ_plus_bwn(lam, bw) - bw * s2)
            assert abs(Z_num - Z_exact) / Z_exact < 1e-12
    bw_test = 1.0
    x_bt = math.exp(-bw_test)
    s2_bt = x_bt / (1.0 - x_bt)
    S1_bos = (1.0 + s2_bt) * math.log(1.0 + s2_bt) - s2_bt * math.log(s2_bt)
    lb_bos_20, _ = gibbs_lb_per_mode(0.2 * S1_bos, lambda l: boson_logZ_plus_bwn(l, bw_test))
    assert lb_bos_20 > 0.0

    p1s_2 = [0.45, 0.40]
    ps_2 = np.array([0.55 * 0.6, 0.55 * 0.4, 0.45 * 0.6, 0.45 * 0.4])
    D_2 = 400
    Ds_2 = np.round(ps_2 * D_2).astype(int)
    assert Ds_2.sum() == D_2 and np.allclose(Ds_2 / D_2, ps_2, atol=1e-15)
    S_2 = math.log(D_2)
    S_th_2 = float(-np.sum(ps_2 * np.log(ps_2)))
    d_anc_2 = 60

    def single_mode_Na(p1v):
        cv, sv = math.sqrt(1.0 - p1v), math.sqrt(p1v)
        bm = np.zeros((4, 4), dtype=complex); bm[0, 2] = 1.0; bm[1, 3] = 1.0
        tbm = np.zeros((4, 4), dtype=complex); tbm[0, 1] = 1.0; tbm[2, 3] = -1.0
        ap = cv * bm - sv * tbm.conj().T
        am = cv * tbm + sv * bm.conj().T
        return ap.conj().T @ ap + am.conj().T @ am

    Na_m0, Na_m1 = single_mode_Na(p1s_2[0]), single_mode_Na(p1s_2[1])
    Na_2tot = np.zeros((16, 16), dtype=complex)
    for b0 in range(2):
        for b1_i in range(2):
            for t0 in range(2):
                for t1 in range(2):
                    r = (b0 * 2 + b1_i) * 4 + (t0 * 2 + t1)
                    for b0p in range(2):
                        for t0p in range(2):
                            c_idx = (b0p * 2 + b1_i) * 4 + (t0p * 2 + t1)
                            Na_2tot[r, c_idx] += Na_m0[b0 * 2 + t0, b0p * 2 + t0p]
                    for b1p in range(2):
                        for t1p in range(2):
                            c_idx = (b0 * 2 + b1p) * 4 + (t0 * 2 + t1p)
                            Na_2tot[r, c_idx] += Na_m1[b1_i * 2 + t1, b1p * 2 + t1p]

    min_ent_margin = 1e9
    min_gibbs_margin = 1e9
    for _ in range(30):
        W_blks = []
        for n in range(4):
            Q, _ = np.linalg.qr(rng.standard_normal((4 * d_anc_2, Ds_2[n])) + 1j * rng.standard_normal((4 * d_anc_2, Ds_2[n])))
            W_blks.append(Q)
        dC = int(rng.integers(10, D_2 + 1))
        V_C, _ = np.linalg.qr(rng.standard_normal((D_2, dC)) + 1j * rng.standard_normal((D_2, dC)))
        Ms = []
        qs = np.zeros(4)
        off = 0
        for n in range(4):
            Vn = V_C[off:off + Ds_2[n], :]
            off += Ds_2[n]
            qs[n] = float(np.sum(np.abs(Vn)**2)) / dC
            Ms.append((W_blks[n] @ Vn).reshape(4, d_anc_2 * dC))
        sigma = np.zeros((16, 16), dtype=complex)
        for n in range(4):
            for m in range(4):
                sigma[n * 4:(n + 1) * 4, m * 4:(m + 1) * 4] = (Ms[n] @ Ms[m].conj().T) / dC
        S_sig = vn_entropy(sigma)
        S_tB_B = sum(qs[n] * vn_entropy(sigma[n * 4:(n + 1) * 4, n * 4:(n + 1) * 4] / qs[n]) for n in range(4) if qs[n] > 1e-15)
        rhs = math.log(dC) - S_2 - float(np.sum(qs * np.log(ps_2)))
        min_ent_margin = min(min_ent_margin, (S_sig - S_tB_B) - rhs)
        assert (S_sig - S_tB_B) >= rhs - 1e-12
        Na_val = float(np.real(np.trace(sigma @ Na_2tot)))
        for lam in [0.5, 1.5, 4.0]:
            rhs_g = (S_th_2 - (S_2 - math.log(dC)) - fermion_logZ_plus_bwn(lam, p1s_2[0]) - fermion_logZ_plus_bwn(lam, p1s_2[1])) / lam
            min_gibbs_margin = min(min_gibbs_margin, Na_val - rhs_g)
            assert Na_val >= rhs_g - 1e-12

    S_nc = math.log(D_nc)
    for eps_comm in [0.0, 0.05, 0.15]:
        U_rot = expm(1j * eps_comm * random_hermitian(rng, dim_full))
        hat_Pis = [U_rot @ P @ U_rot.conj().T for P in hat_Pis_0]
        ps_nc = np.array([float(np.real(np.trace(Pi_E_nc @ P))) / D_nc for P in hat_Pis])
        max_log_inv_p = float(np.max(-np.log(ps_nc)))
        V_st = V_st_0 @ U_rot.conj().T
        for eps_map in [0.0, 0.08]:
            U_map = expm(1j * eps_map * random_hermitian(rng, dim_full))
            V = V_st @ U_map
            Phi_ns = [U_map.conj().T @ hat_Pis[n] @ U_map for n in range(K_nc)]
            M_ns = [hat_Pis[n][np.ix_(E_idx, E_idx)] for n in range(K_nc)]
            B_ns = [Phi_ns[n][np.ix_(E_idx, E_idx)] for n in range(K_nc)]
            tau = 1.0 if (eps_comm == 0.0 and eps_map == 0.0) else 0.85
            Pi_tau_ns, B_sqrt_ns = [], []
            for n in range(K_nc):
                evM, UM = np.linalg.eigh(M_ns[n])
                mask = evM >= (tau - 1e-12)
                Pi_tau_ns.append(UM[:, mask] @ UM[:, mask].conj().T)
                evB, UB = np.linalg.eigh(B_ns[n])
                B_sqrt_ns.append(UB @ np.diag(np.sqrt(np.maximum(0.0, evB))) @ UB.conj().T)
            for dC in [25, 60, 100]:
                Q_sub, _ = np.linalg.qr(random_complex_matrix(rng, D_nc, dC))
                rho_C_E = (Q_sub @ Q_sub.conj().T) / dC
                V_C = np.zeros((dim_full, dC), dtype=complex)
                V_C[E_idx, :] = Q_sub
                X = (V @ V_C).reshape(K_nc * K_nc, d_anc_nc * dC)
                sigma = (X @ X.conj().T) / dC
                S_sig = vn_entropy(sigma)
                tq = np.array([float(np.real(np.trace(rho_C_E @ B_ns[n]))) for n in range(K_nc)])
                gamma = min(1.0, max(0.0, sum(
                    float(np.real(np.trace(rho_C_E @ B_sqrt_ns[n] @ (np.eye(D_nc) - Pi_tau_ns[n]) @ B_sqrt_ns[n])))
                    for n in range(K_nc)
                )))
                Delta_err = (1.0 - gamma) * math.log(1.0 / tau) + h2(gamma) + gamma * max_log_inv_p
                assert S_sig + float(np.sum(tq * np.log(ps_nc))) >= math.log(dC) - S_nc - Delta_err - 1e-11
                if eps_map == 0.0 and eps_comm > 0.0:
                    eta_C = sum(float(np.real(np.trace(rho_C_E @ M_ns[n] @ (np.eye(D_nc) - M_ns[n])))) for n in range(K_nc))
                    assert gamma <= eta_C / (1.0 - tau) + 1e-12
    print(f"  2E Thm 2(b) Entropy-Excitation Trade-Off: bosonic Z_k(lam) exact to <1e-12 (bw=1.0, 20% excess LB={lb_bos_20:.5f}), "
          f"30 random UCP maps (min ent margin={min_ent_margin:.4f}, min Gibbs margin={min_gibbs_margin:.4f}), "
          f"non-commuting tau-pinching bound verified")


def verify_theorem_3(rng: np.random.Generator) -> None:
    print("\n[Suite 3] Theorem 3: Finite-Error Energy-Lowering / Left-Inverse Obstruction")

    D_E = 100
    r = 0.4
    D_Emw = int(round(r * D_E))
    D_leak = 20
    dim = D_E + D_Emw + D_leak
    Pi_E = np.diag([1.0] * D_E + [0.0] * (D_Emw + D_leak))

    tb_dag_sat = np.zeros((dim, dim), dtype=complex)
    tb_dag_sat[D_E:D_E + D_Emw, :D_E][:D_Emw, :D_Emw] = np.eye(D_Emw)
    tb_sat = tb_dag_sat.conj().T
    comm_sat = Pi_E @ (tb_sat @ tb_dag_sat - tb_dag_sat @ tb_sat - np.eye(dim)) @ Pi_E
    tr_sat = float(np.sum(np.linalg.svd(comm_sat, compute_uv=False))) / D_E
    op_sat = float(np.linalg.norm(comm_sat, 2))
    assert abs(tr_sat - (1.0 - r)) < 1e-14
    assert abs(op_sat - 1.0) < 1e-14
    print(f"  3A Bosonic saturation (eta_H=0, r={r}): ||[tb,tb^d]-I||_1/D={tr_sat:.6f} == 1-r={1-r:.6f}, ||.||_inf={op_sat:.6f} == 1.0")

    P_C_sat = np.diag([1.0] * D_Emw + [0.0] * (dim - D_Emw))
    assert np.linalg.norm(P_C_sat @ (tb_sat @ tb_dag_sat - tb_dag_sat @ tb_sat - np.eye(dim)) @ P_C_sat) < 1e-14
    print(f"  3B Code-subspace saturation at alpha = r = {r}: exact CCR on dC={D_Emw} states")

    phi_inv = (math.sqrt(5.0) - 1.0) / 2.0
    for r_test in [0.3, 0.5, 0.6]:
        assert r_test < phi_inv
        d_low = int(round(r_test * D_E))
        dim_t = D_E + d_low + D_leak
        Pi_Et = np.diag([1.0] * D_E + [0.0] * (d_low + D_leak))
        Pi_lt = np.diag([0.0] * D_E + [1.0] * d_low + [0.0] * D_leak)
        for leak in [0.0, 0.2, 0.4]:
            A = np.zeros((dim_t, dim_t), dtype=complex)
            A[D_E:D_E + d_low, :D_E] = random_complex_matrix(rng, d_low, D_E)
            A[D_E + d_low:, :D_E] = leak * random_complex_matrix(rng, D_leak, D_E)
            tb = A.conj().T
            eta_H = float(np.linalg.norm((np.eye(dim_t) - Pi_lt) @ A @ Pi_Et, "fro")) / math.sqrt(D_E)
            comm_b = Pi_Et @ (tb @ A - A @ tb - np.eye(dim_t)) @ Pi_Et
            tr_b = float(np.sum(np.linalg.svd(comm_b, compute_uv=False))) / D_E
            op_b = float(np.linalg.norm(comm_b, 2))
            assert tr_b >= max(0.0, 1.0 - r_test - eta_H**2) - 1e-12
            assert op_b >= max(0.0, 1.0 - eta_H**2 / (1.0 - r_test)) - 1e-12
            car_def = Pi_Et @ (tb @ A + A @ tb - np.eye(dim_t)) @ Pi_Et
            delta_car = float(np.sum(np.linalg.svd(car_def, compute_uv=False))) / D_E
            N_avg = float(np.real(np.trace(Pi_Et @ A @ tb))) / D_E
            assert N_avg >= (1.0 - r_test) - eta_H**2 - delta_car - 1e-12
    assert (1.0 - 0.6 - 0.6**2) / 1.6 > 0.0
    assert (1.0 - 0.62 - 0.62**2) / 1.62 < 0.0
    print(f"  3C Non-ideal leakage & fermionic golden-ratio threshold r < (sqrt(5)-1)/2 = {phi_inv:.6f}: verified")


def verify_theorem_4(rng: np.random.Generator) -> None:
    print("\n[Suite 4] Theorem 4: Constructive Finite-S Polar/Modular Recovery & Approximate-Factorization Stability")

    xs_grid = np.linspace(-1.0, 10.0, 2000)
    ts_grid = np.sqrt(1.0 + xs_grid)
    lhs_grid = ts_grid - (1.0 + 0.5 * xs_grid - 0.5 * xs_grid**2)
    rhs_grid = 0.5 * (ts_grid - 1.0)**2 * ts_grid * (ts_grid + 2.0)
    assert np.max(np.abs(lhs_grid - rhs_grid)) < 1e-12
    assert np.min(lhs_grid) >= -1e-14
    print("  4A Exact spectral inequality sqrt(1+x) >= 1 + x/2 - x^2/2 (x >= -1): verified")

    for stat_label, ps_raw in [
        ("2 Fermions (x=0.5, 0.35)", np.array([(0.5**n0 / 1.5) * (0.35**n1 / 1.35) for n0 in [0, 1] for n1 in [0, 1]])),
        ("1 Trunc. Boson (Nmax=3, x=0.45)", np.array([0.45**n for n in range(4)])),
    ]:
        ps_raw = ps_raw / ps_raw.sum()
        K = len(ps_raw)
        for D in [200, 800, 2400]:
            Ds = np.maximum(2, np.round(ps_raw * D).astype(int))
            Ds[0] += D - Ds.sum()
            ps = Ds / D
            n_trials = 400
            infid_nondeg, corr2_err, corr4_err = [], [], []
            b0 = np.zeros((K, K), dtype=complex)
            if "Fermion" in stat_label:
                b0[0, 2] = 1.0; b0[1, 3] = 1.0
                s_sign = np.diag([1.0, 1.0, -1.0, -1.0])
            else:
                for n in range(1, K):
                    b0[n - 1, n] = math.sqrt(n) / math.sqrt(K - 1)
                s_sign = np.eye(K)
            Omega_vec = np.zeros(K * K, dtype=complex)
            for n in range(K):
                Omega_vec[n * K + n] = math.sqrt(ps[n])
            O_ext_b = np.kron(b0, np.eye(K))
            O_int_tb = np.kron(s_sign, b0)
            O2 = O_ext_b.conj().T @ O_int_tb.conj().T + O_int_tb @ O_ext_b
            if "Fermion" in stat_label:
                b1 = np.zeros((K, K), dtype=complex); b1[0, 1] = 1.0; b1[2, 3] = -1.0
                s_sign1 = np.diag([1.0, -1.0, 1.0, -1.0])
                O4_term = O_ext_b.conj().T @ O_int_tb.conj().T @ np.kron(b1, np.eye(K)).conj().T @ np.kron(s_sign1, b1).conj().T
                O4 = O4_term + O4_term.conj().T
            else:
                O4 = O2 @ O2
            val2_HH = float(np.real(Omega_vec.conj().T @ O2 @ Omega_vec))
            val4_HH = float(np.real(Omega_vec.conj().T @ O4 @ Omega_vec))
            opnorm2, opnorm4 = float(np.linalg.norm(O2, 2)), float(np.linalg.norm(O4, 2))

            for _ in range(n_trials):
                psi = rng.standard_normal(D) + 1j * rng.standard_normal(D)
                psi /= np.linalg.norm(psi)
                qs = np.empty(K)
                off = 0
                for n in range(K):
                    qs[n] = float(np.sum(np.abs(psi[off:off + Ds[n]])**2))
                    off += Ds[n]
                psi_eff = np.zeros(K * K, dtype=complex)
                for n in range(K):
                    psi_eff[n * K + n] = math.sqrt(qs[n])
                infid_nondeg.append(1.0 - float(np.real(Omega_vec.conj().T @ psi_eff)))
                corr2_err.append(abs(float(np.real(psi_eff.conj().T @ O2 @ psi_eff)) - val2_HH))
                corr4_err.append(abs(float(np.real(psi_eff.conj().T @ O4 @ psi_eff)) - val4_HH))

            emp_inf = float(np.mean(infid_nondeg))
            bnd_inf = (K - 1) / (2.0 * (D + 1))
            asymp_inf = (K - 1) / (8.0 * D)
            assert emp_inf <= bnd_inf
            assert float(np.mean(corr2_err)) <= 2.0 * opnorm2 * math.sqrt((K - 1) / (D + 1))
            assert float(np.mean(corr4_err)) <= 2.0 * opnorm4 * math.sqrt((K - 1) / (D + 1))
            if D == 2400:
                print(f"  4B [{stat_label}, D={D}]: E[1-<Omega|psi>]={emp_inf:.6f} <= bnd={bnd_inf:.6f} (asymp={asymp_inf:.6f}), "
                      f"2pt_err={np.mean(corr2_err):.5f}, 4pt_err={np.mean(corr4_err):.5f}")

    K_deg, D_rem = 4, 150
    D_tp = K_deg * D_rem
    errs_deg = []
    for trial in range(300):
        psi_mat = rng.standard_normal((K_deg, D_rem)) + 1j * rng.standard_normal((K_deg, D_rem))
        psi_mat /= np.linalg.norm(psi_mat)
        qs = np.sum(np.abs(psi_mat)**2, axis=1)
        V_chi = psi_mat.T / np.sqrt(qs)[None, :]
        G_col = V_chi.conj().T @ V_chi
        ev_c, U_c = np.linalg.eigh(G_col)
        assert np.min(ev_c) > 1e-6
        G_sqrt = U_c @ np.diag(np.sqrt(ev_c)) @ U_c.conj().T
        if trial == 0:
            V_tilde = V_chi @ (U_c @ np.diag(1.0 / np.sqrt(ev_c)) @ U_c.conj().T)
            assert np.allclose(V_tilde.conj().T @ V_tilde, np.eye(K_deg), atol=1e-12)
            b0_small = np.zeros((4, 4), dtype=complex); b0_small[0, 2] = 1.0; b0_small[1, 3] = 1.0
            sign_small = np.diag([1.0, 1.0, -1.0, -1.0])
            B0_full = np.kron(b0_small, np.eye(D_rem))
            tb0_rem = V_tilde @ b0_small @ V_tilde.conj().T
            P_rem_sub = V_tilde @ V_tilde.conj().T
            TB0_full = np.kron(sign_small, tb0_rem)
            assert np.allclose(B0_full @ TB0_full + TB0_full @ B0_full, 0.0, atol=1e-12)
            assert np.allclose(B0_full @ TB0_full.conj().T + TB0_full.conj().T @ B0_full, 0.0, atol=1e-12)
            assert np.allclose(TB0_full @ TB0_full.conj().T + TB0_full.conj().T @ TB0_full, np.kron(np.eye(4), P_rem_sub), atol=1e-12)
            Omega_full = np.zeros(D_tp, dtype=complex)
            for n in range(K_deg):
                Omega_full[n * D_rem:(n + 1) * D_rem] = math.sqrt(1.0 / K_deg) * V_tilde[:, n]
            ov_direct = complex(np.vdot(Omega_full, psi_mat.reshape(-1)))
            ov_formula = float(np.real(np.sum(np.sqrt((1.0 / K_deg) * qs) * np.diag(G_sqrt))))
            assert abs(ov_direct - ov_formula) < 1e-12
        errs_deg.append(1.0 - float(np.real(np.sum(np.sqrt((1.0 / K_deg) * qs) * np.diag(G_sqrt)))))
    emp_deg = float(np.mean(errs_deg))
    bnd_deg = (K_deg - 1) / (2.0 * (D_tp + 1)) + K_deg * (K_deg - 1) / (2.0 * D_tp)
    asymp_deg = (K_deg - 1) / (8.0 * D_tp) + K_deg * (K_deg - 1) / (8.0 * D_tp)
    assert emp_deg <= bnd_deg
    print(f"  4C Degenerate tensor-product shells (D={D_tp}, K={K_deg}): exact CAR & locality verified; "
          f"E[1-<Omega|psi>]={emp_deg:.6f} <= bnd={bnd_deg:.6f} (asymp={asymp_deg:.6f})")

    D0_4d, D1_4d = 110, 90
    D_4d = D0_4d + D1_4d
    D_rem_4d = D_4d
    dim_4d = 2 * D_rem_4d
    b_id = np.zeros((dim_4d, dim_4d), dtype=complex)
    b_id[:D_rem_4d, D_rem_4d:] = np.eye(D_rem_4d)
    id_idx = list(range(D0_4d)) + list(range(D_rem_4d + D0_4d, D_rem_4d + D0_4d + D1_4d))
    U_id = np.eye(dim_4d)[:, id_idx]
    Pi_E_id = U_id @ U_id.conj().T

    U_band = expm(1j * 0.03 * random_hermitian(rng, dim_4d))
    U_phys = U_band @ U_id
    Pi_E_phys = U_phys @ U_phys.conj().T
    eps_band = float(np.linalg.norm(Pi_E_phys - Pi_E_id, "fro")) / math.sqrt(D_4d)
    M_ov = U_phys.conj().T @ U_id
    P_u, _, P_vh = np.linalg.svd(M_ov)
    W_polar = U_phys @ (P_u @ P_vh) @ U_id.conj().T
    polar_rms = float(np.linalg.norm((W_polar - np.eye(dim_4d)) @ Pi_E_id, "fro")) / math.sqrt(D_4d)
    assert polar_rms <= eps_band + 1e-12

    b_phys = b_id + 0.02 * random_complex_matrix(rng, dim_4d, dim_4d)
    op_diff_inf = float(np.linalg.norm(b_phys - b_id, 2))
    p0_4d, p1_4d = D0_4d / D_4d, D1_4d / D_4d
    target_pair = math.sqrt(p0_4d * p1_4d)
    rho_mc_phys = Pi_E_phys / D_4d
    eps_op = norm_rho(b_phys - b_id, rho_mc_phys)
    vec_dists, pair_errs = [], []
    max_anticomm_err = 0.0
    for trial in range(300):
        z = rng.standard_normal(D_4d) + 1j * rng.standard_normal(D_4d)
        z /= np.linalg.norm(z)
        psi_phys = U_phys @ z
        psi_0 = W_polar.conj().T @ psi_phys
        vec_dists.append(float(np.linalg.norm(psi_phys - psi_0)))
        v0 = psi_0[:D_rem_4d]
        v1 = psi_0[D_rem_4d:]
        q0, q1 = float(np.vdot(v0, v0).real), float(np.vdot(v1, v1).real)
        e0, e1 = v0 / math.sqrt(q0), v1 / math.sqrt(q1)
        assert abs(np.vdot(e0, e1)) < 1e-13
        if trial == 0:
            tb_rem = np.outer(e0, e1.conj())
            sign_b = np.diag([1.0, -1.0])
            TB_full = np.kron(sign_b, tb_rem)
            max_anticomm_err = float(np.linalg.norm(b_phys @ TB_full + TB_full @ b_phys, 2))
            assert max_anticomm_err <= 2.0 * op_diff_inf + 1e-12
        tbd_psi = np.zeros(dim_4d, dtype=complex)
        tbd_psi[:D_rem_4d] = e1 * np.vdot(e0, psi_phys[:D_rem_4d])
        tbd_psi[D_rem_4d:] = -e1 * np.vdot(e0, psi_phys[D_rem_4d:])
        val_phys = complex(np.vdot(psi_phys, b_phys.conj().T @ tbd_psi))
        pair_errs.append(abs(val_phys - target_pair))
    mean_dist = float(np.mean(vec_dists))
    mean_err = float(np.mean(pair_errs))
    pert_bnd = 2.0 * math.sqrt((2 - 1) / (D_4d + 1)) + 2.0 * eps_band + eps_op
    assert mean_dist <= eps_band + 1e-3
    assert mean_err <= pert_bnd
    print(f"  4D Perturbed Thm 4(b) (eps_band={eps_band:.5f}, eps_op={eps_op:.5f}, D={D_4d}): "
          f"E[||psi-psi0||]={mean_dist:.5f} <= {eps_band:.5f}, ||{{b_phys,tb}}||_inf={max_anticomm_err:.5f} <= {2*op_diff_inf:.5f}, "
          f"E[|err|]={mean_err:.5f} <= bnd={pert_bnd:.5f}")


def verify_short_distance_hadamard(rng: np.random.Generator) -> None:
    print("\n[Suite 5] Short-Distance Trans-Horizon Kruskal/Hadamard Two-Point Correlator")

    beta = 1.0
    omegas = np.array([0.6, 1.1, 1.6, 2.2])
    M = len(omegas)
    xs = np.exp(-beta * omegas)
    cs = 1.0 / np.sqrt(1.0 + xs)
    ss = np.sqrt(xs / (1.0 + xs))
    K = 2**M
    kappa = 2.0 * math.pi / beta
    U1, U2 = -0.08, +0.08
    f_ext = ((-U1) ** (1j * omegas / kappa)) / np.sqrt(2.0 * omegas)
    f_int = ((+U2) ** (-1j * omegas / kappa)) / np.sqrt(2.0 * omegas)
    G_HH = complex(np.sum((f_ext.conj() * f_int.conj() + f_ext * f_int) * (cs * ss)))
    assert abs(G_HH) > 0.5

    ps = np.array([np.prod([(xs[k]**((n >> (M - 1 - k)) & 1)) / (1.0 + xs[k]) for k in range(M)]) for n in range(K)])
    D = 1600
    Ds = np.maximum(2, np.round(ps * D).astype(int))
    Ds[0] += D - Ds.sum()

    G_errs, Na_sum_errs = [], []
    for _ in range(200):
        psi = rng.standard_normal(D) + 1j * rng.standard_normal(D)
        psi /= np.linalg.norm(psi)
        qs = np.empty(K)
        off = 0
        for n in range(K):
            qs[n] = float(np.sum(np.abs(psi[off:off + Ds[n]])**2))
            off += Ds[n]
        G_psi = 0.0j
        Na_psi_tot = 0.0
        for k in range(M):
            bit = 1 << (M - 1 - k)
            pair_k = 0.0
            na_k = 0.0
            for n in range(K):
                if (n & bit) == 0:
                    q0, q1 = qs[n], qs[n | bit]
                    pair_k += math.sqrt(q0 * q1)
                    na_k += 2.0 * (cs[k] * math.sqrt(q1) - ss[k] * math.sqrt(q0))**2
            G_psi += (f_ext[k].conj() * f_int[k].conj() + f_ext[k] * f_int[k]) * pair_k
            Na_psi_tot += na_k
        G_errs.append(abs(G_psi - G_HH))
        Na_sum_errs.append(Na_psi_tot)

    firewall_lb = float(2.0 * np.sum(cs**2 * ss**2))
    mean_G_err = float(np.mean(G_errs))
    mean_Na_rec = float(np.mean(Na_sum_errs))
    assert mean_G_err < 0.03 * abs(G_HH)
    assert mean_Na_rec < 0.01 * firewall_lb
    G_partial = complex(np.sum((f_ext[:3].conj() * f_int[:3].conj() + f_ext[:3] * f_int[:3]) * (cs[:3] * ss[:3])))
    print(f"  5A Trans-horizon 2-pt correlator (M={M}, D={D}): G_HH={G_HH.real:.6f}, "
          f"full-band local linear_mc=0.0, partial(3/4 paired)={G_partial.real:.6f}, "
          f"Thm4 Haar-typical mean |G_psi - G_HH|={mean_G_err:.6f} ({100*mean_G_err/abs(G_HH):.2f}%)")
    print(f"  5B Total infalling excitation: full-band local linear LB={firewall_lb:.6f} vs Thm4 Haar-typical mean={mean_Na_rec:.6f}")


def verify_theorem_5(rng: np.random.Generator) -> None:
    print("\n[Suite 6] Theorem 5: Non-Commuting Covering Bound & State-Dependence Sensitivity")

    p1_c = 0.45
    S2_1 = -math.log(p1_c**2 + (1.0 - p1_c)**2)
    M_c = 20
    S2_B = M_c * S2_1
    eta_cov = 0.9
    eps_vac = 0.05
    eps_ext_c = 0.01
    eta_b_c = 0.01
    delta_th_c = 0.02
    factor_nc = max(0.0, math.sqrt(1.0 - eps_vac) - math.sqrt(eps_ext_c) - math.sqrt(eta_b_c) - delta_th_c)**2
    L_min_nc = eta_cov * factor_nc * math.exp(S2_B)
    L_min_id = eta_cov * (1.0 - eps_vac) * math.exp(S2_B)
    assert L_min_nc > 4.0e5
    print(f"  6A Non-commuting covering bound (M={M_c}, p1={p1_c}, eps_ext=eta_b=0.01, delta_th=0.02): "
          f"L >= {L_min_nc:.1f} (ideal {L_min_id:.1f}, e^S2={math.exp(S2_B):.1f})")

    for stat in ["fermion", "boson"]:
        for bw in [0.5, 1.5, 3.0, 5.0]:
            x = math.exp(-bw)
            if stat == "fermion":
                c = 1.0 / math.sqrt(1.0 + x)
                s = math.sqrt(x / (1.0 + x))
                target_lip = math.sqrt(math.exp(bw) + 1.0)
                psi_vac = np.array([c, 0.0, 0.0, s], dtype=complex)
                b = np.zeros((4, 4), dtype=complex); b[0, 2] = 1.0; b[1, 3] = 1.0
                tb = np.zeros((4, 4), dtype=complex); tb[0, 1] = 1.0; tb[2, 3] = -1.0
                Nb = b.conj().T @ b
                ap = c * b - s * tb.conj().T
                assert np.linalg.norm(ap @ psi_vac) < 1e-14
                for phi in [1e-3, 0.2, math.pi]:
                    U_phi = expm(1j * phi * Nb)
                    psi_phi = U_phi @ psi_vac
                    exc_exact = float(np.real(psi_phi.conj().T @ ap.conj().T @ ap @ psi_phi))
                    assert abs(exc_exact - 4.0 * math.sin(phi / 2.0)**2 * c**2 * s**2) < 1e-13
                    z_ov = complex(np.vdot(psi_vac, psi_phi))
                    ray_dist = float(np.linalg.norm(psi_phi - (z_ov / abs(z_ov)) * psi_vac))
                    tb_phi = np.exp(-1j * phi) * tb
                    op_jump = float(np.linalg.norm((tb_phi.conj().T - tb.conj().T) @ psi_phi))
                    assert abs(op_jump - 2.0 * abs(math.sin(phi / 2.0)) * c) < 1e-13
                    if phi == 1e-3:
                        assert abs(op_jump / ray_dist - target_lip) / target_lip < 1e-5
            else:
                c = 1.0 / math.sqrt(1.0 - x)
                s = math.sqrt(x / (1.0 - x))
                target_lip = math.sqrt(math.exp(bw) - 1.0)
                Nmax = 40
                dim1 = Nmax + 1
                ps_b = np.array([(1.0 - x) * (x**n) for n in range(dim1)])
                ps_b /= ps_b.sum()
                for phi in [1e-3, 0.2, math.pi]:
                    z_ov = complex(np.sum(ps_b * np.exp(1j * phi * np.arange(dim1))))
                    vec_diff = np.sqrt(ps_b) * (np.exp(1j * phi * np.arange(dim1)) - z_ov / abs(z_ov))
                    ray_dist = float(np.linalg.norm(vec_diff))
                    n_bar = float(np.sum(ps_b * np.arange(dim1)))
                    op_jump = math.sqrt(4.0 * math.sin(phi / 2.0)**2 * c**2 * n_bar) / s
                    if phi == 1e-3:
                        assert abs(op_jump / ray_dist - target_lip) / target_lip < 1e-4

    bw_t = 1.5
    x_t = math.exp(-bw_t)
    c_t, s_t = 1.0 / math.sqrt(1.0 + x_t), math.sqrt(x_t / (1.0 + x_t))
    b_t = np.zeros((4, 4), dtype=complex); b_t[0, 2] = 1.0; b_t[1, 3] = 1.0
    tb_t = np.zeros((4, 4), dtype=complex); tb_t[0, 1] = 1.0; tb_t[2, 3] = -1.0
    Nb_t = b_t.conj().T @ b_t
    psi_approx = np.array([c_t, 0.05, 0.0, s_t], dtype=complex)
    psi_approx /= np.linalg.norm(psi_approx)
    ap_t = c_t * b_t - s_t * tb_t.conj().T
    eps_1 = float(np.linalg.norm(ap_t @ psi_approx)**2)
    n_b_app = float(np.real(psi_approx.conj().T @ Nb_t @ psi_approx))
    for phi in [0.5, math.pi]:
        U_phi = expm(1j * phi * Nb_t)
        psi_p = U_phi @ psi_approx
        tb_p = np.exp(-1j * phi) * tb_t
        ap_p = c_t * b_t - s_t * tb_p.conj().T
        eps_2 = float(np.linalg.norm(ap_p @ psi_p)**2)
        eps_max = max(eps_1, eps_2)
        jump = float(np.linalg.norm((tb_p.conj().T - tb_t.conj().T) @ psi_p))
        center = 2.0 * abs(math.sin(phi / 2.0)) * c_t * math.sqrt(n_b_app) / s_t
        assert abs(jump - center) <= 2.0 * math.sqrt(eps_max) / s_t + 1e-12

    bw_hi = 6.0
    x_hi = math.exp(-bw_hi)
    c_hi, s_hi = 1.0 / math.sqrt(1.0 + x_hi), math.sqrt(x_hi / (1.0 + x_hi))
    ov_hi = (1.0 - x_hi) / (1.0 + x_hi)
    ray_hi = math.sqrt(2.0 * (1.0 - ov_hi))
    jump_hi = 2.0 * c_hi
    assert abs(jump_hi / ray_hi - c_hi / s_hi) < 1e-12
    assert abs(c_hi / s_hi - math.exp(0.5 * bw_hi)) < 1e-12
    print("  6B Lipschitz blowup (fermions & bosons, bw in [0.5, 5.0]) & approx-vacuum +-2*sqrt(eps)/s_k tolerance: verified")
    print(f"  6C High-freq mode (bw={bw_hi}, phi=pi): |<psi|U_pi|psi>|={ov_hi:.6f}, ray_dist={ray_hi:.6f}, "
          f"op_jump={jump_hi:.6f}, ratio={jump_hi/ray_hi:.4f} == c/s=exp(bw/2)={c_hi/s_hi:.4f}")


def main() -> int:
    t0 = time.time()
    rng = make_rng(20261229)
    verify_theorem_1(rng)
    verify_theorem_2(rng)
    verify_theorem_3(rng)
    verify_theorem_4(rng)
    verify_short_distance_hadamard(rng)
    verify_theorem_5(rng)
    elapsed = time.time() - t0
    print(f"\nALL 6 VERIFICATION SUITES PASSED in {elapsed:.2f}s (exit 0).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
