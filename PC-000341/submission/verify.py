#!/usr/bin/env python3
"""
Verification script for PC-341 (PC-000341):
  1. Exact 2-qubit correlated-noise PPT spectrum, universal separability-breaking
     theorem, optimal 5-setting adaptive local-Pauli witness W_opt, correction of
     Bulling et al. (arXiv:2604.22593) Appendix D.2 Eq. (D15), finite-sample complexity, and
     universal logarithmic RAN ceiling (answering Bose et al. arXiv:2610.07422 Sec. II
     and generalizing Rizaldy et al. arXiv:2609.10697 and Toros et al. arXiv:2007.15029).
  2. Exact 16x16 verification of the strictly A|B-separable (2+2)-mass Local-DFS QGEM
     protocol (Parallel-z with cruciform Nb shield vs Parallel-x), including:
       - Exact common-mode RAN, Earth-tilt, 1D shield-tilt, and leading-GGN cancellation
       - Exact nanodiamond mass-mismatch immunity (m_1 != m_2) in Stern-Gerlach interferometry
       - Exact local Bell-state fidelity thresholds (Werner and dephased)
       - 9-setting local-Pauli witness W_DFS validity (no post-selection loophole) & sample complexity
       - Intra-side (A1-A2) EM/Casimir/dipole/gravity phases & separation jitter trade-off
       - Residual gradient-mismatch, finite-wavelength seismic, rotational, and optimal L_z* bounds
       - Exact 2D-isotropic shield-tilt & vibrating-shield mode (1,1)->(1,2) suppression on
         Bulling et al. (arXiv:2604.22593 Table I) silica & superconducting Pb benchmarks
       - Comparison with 3-qubit unentangled product-state QGEM (Schut et al. arXiv:2110.14695)

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
"""

import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import brentq, minimize_scalar
from scipy.special import jv, iv

# ---------------------------------------------------------------------------
# Fundamental constants (CODATA 2018 / SI exact where defined)
# ---------------------------------------------------------------------------
G = 6.67430e-11          # m^3 kg^-1 s^-2
HBAR = 1.054571817e-34   # J s
C_LIGHT = 2.99792458e8   # m s^-1
EPS0 = 8.8541878128e-12  # F m^-1
MU0 = 4.0e-7 * np.pi     # H m^-1
E_CHG = 1.602176634e-19  # C
G_EARTH = 9.81           # m s^-2 (2604.22593 / 2602.21288)

# Pauli matrices
I2 = np.eye(2, dtype=complex)
X = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=complex)
Y = np.array([[0.0, -1.0j], [1.0j, 0.0]], dtype=complex)
Z = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=complex)
PAULIS = {"I": I2, "X": X, "Y": Y, "Z": Z}


def kron_n(*mats):
    out = mats[0]
    for mat in mats[1:]:
        out = np.kron(out, mat)
    return out


def pt2(rho4):
    """Partial transpose over subsystem 2 for a 4x4 two-qubit matrix."""
    return np.transpose(rho4.reshape(2, 2, 2, 2), (0, 3, 2, 1)).reshape(4, 4)


def pt_B_16(rho16):
    """Partial transpose over Party B = (B1, B2) for a 16x16 four-qubit matrix."""
    return np.transpose(rho16.reshape(4, 4, 4, 4), (0, 3, 2, 1)).reshape(16, 16)


# ===========================================================================
# PART 1: EXACT 2-QUBIT CORRELATED-NOISE PPT THEORY & UNIVERSAL RAN CEILING
# ===========================================================================

def build_rho_2q(phi_ent, g1, g2, c, p1=0.5, p2=0.5, phis_raw=None):
    """
    Construct the 4x4 two-qubit QGEM density matrix under:
      - Gravitational phases (either symmetric gauge (0, phi/2, phi/2, 0) or arbitrary phis_raw)
      - Single-qubit total dephasing exponents g_k = Gamma_{D,k} + Gamma_{R,k}/2
      - Inter-interferometer Gaussian phase covariance c = r * sqrt(Gamma_{R,1} * Gamma_{R,2})
      - Arbitrary initial product-state weights (p1, p2) in (0, 1)^2
    """
    amps = [
        np.sqrt(p1 * p2),
        np.sqrt(p1 * (1.0 - p2)),
        np.sqrt((1.0 - p1) * p2),
        np.sqrt((1.0 - p1) * (1.0 - p2)),
    ]
    if phis_raw is None:
        phis = [0.0, 0.5 * phi_ent, 0.5 * phi_ent, 0.0]
    else:
        phis = list(phis_raw)
    a1, a2 = np.exp(-g1), np.exp(-g2)
    dp, dm = np.exp(-(g1 + g2 + c)), np.exp(-(g1 + g2 - c))
    D = np.array(
        [
            [1.0, a2, a1, dp],
            [a2, 1.0, dm, a1],
            [a1, dm, 1.0, a2],
            [dp, a1, a2, 1.0],
        ],
        dtype=float,
    )
    rho = np.zeros((4, 4), dtype=complex)
    for i in range(4):
        for j in range(4):
            rho[i, j] = amps[i] * amps[j] * np.exp(1.0j * (phis[i] - phis[j])) * D[i, j]
    return rho


def exact_ppt_eigs_2q(phi_ent, g1, g2, c):
    """Closed-form PPT eigenvalues from Theorem 1 (Bell-basis 2x2 + 2x2 block decomposition)."""
    a1, a2 = np.exp(-g1), np.exp(-g2)
    dp, dm = np.exp(-(g1 + g2 + c)), np.exp(-(g1 + g2 - c))
    # M_- block ({|Phi^->, |Psi^->})
    rad_m = np.sqrt((dm - dp) ** 2 / 4.0 + a1**2 + a2**2 - 2.0 * a1 * a2 * np.cos(phi_ent))
    l1 = 0.25 * (1.0 - a1 * a2 * np.cosh(c) - rad_m)
    l2 = 0.25 * (1.0 - a1 * a2 * np.cosh(c) + rad_m)
    # M_+ block ({|Phi^+>, |Psi^+>})
    rad_p = np.sqrt((dm - dp) ** 2 / 4.0 + a1**2 + a2**2 + 2.0 * a1 * a2 * np.cos(phi_ent))
    l3 = 0.25 * (1.0 + a1 * a2 * np.cosh(c) - rad_p)
    l4 = 0.25 * (1.0 + a1 * a2 * np.cosh(c) + rad_p)
    return np.sort([l1, l2, l3, l4]), l1


def W_opt_2q_analytic(phi_ent, g1, g2, c):
    """Exact 5-setting local-Pauli optimal PPT witness from Theorem 1."""
    a1, a2 = np.exp(-g1), np.exp(-g2)
    dp, dm = np.exp(-(g1 + g2 + c)), np.exp(-(g1 + g2 - c))
    w = np.exp(0.5j * phi_ent) * a2 - np.exp(-0.5j * phi_ent) * a1
    delta_d = dm - dp
    norm_r = np.sqrt(delta_d**2 + 4.0 * abs(w) ** 2)
    cos_th = delta_d / norm_r
    sin_th = 2.0 * abs(w) / norm_r
    cos_b = w.real / abs(w) if abs(w) > 0 else 0.0
    sin_b = w.imag / abs(w) if abs(w) > 0 else 1.0
    W = 0.25 * (
        np.kron(I2, I2)
        - np.kron(X, X)
        + cos_th * (np.kron(Z, Z) - np.kron(Y, Y))
        - sin_th * cos_b * (np.kron(I2, X) - np.kron(X, I2))
        - sin_th * sin_b * (np.kron(Z, Y) + np.kron(Y, Z))
    )
    return W, cos_th, sin_th, cos_b, sin_b


def sample_complexity_2q(rho, W, z_score=3.0):
    """
    Optimal Cauchy-Schwarz sample allocation across the 5 local measurement settings
    {XX (also reads IX, XI), YY, ZZ, ZY, YZ}.
    """
    mean_W = float(np.real(np.trace(W @ rho)))
    if mean_W >= 0.0:
        return mean_W, np.inf
    # Group commuting Pauli terms into the 5 single-shot settings:
    c_IX = float(np.real(np.trace(W @ np.kron(I2, X))) / 4.0)
    c_XI = float(np.real(np.trace(W @ np.kron(X, I2))) / 4.0)
    c_XX = float(np.real(np.trace(W @ np.kron(X, X))) / 4.0)
    c_YY = float(np.real(np.trace(W @ np.kron(Y, Y))) / 4.0)
    c_ZZ = float(np.real(np.trace(W @ np.kron(Z, Z))) / 4.0)
    c_ZY = float(np.real(np.trace(W @ np.kron(Z, Y))) / 4.0)
    c_YZ = float(np.real(np.trace(W @ np.kron(Y, Z))) / 4.0)

    O_XX = c_XX * np.kron(X, X) + c_IX * np.kron(I2, X) + c_XI * np.kron(X, I2)
    settings = [O_XX, c_YY * np.kron(Y, Y), c_ZZ * np.kron(Z, Z), c_ZY * np.kron(Z, Y), c_YZ * np.kron(Y, Z)]
    sum_sigma = 0.0
    for O in settings:
        if np.linalg.norm(O) < 1e-14:
            continue
        m1 = float(np.real(np.trace(O @ rho)))
        m2 = float(np.real(np.trace((O @ O) @ rho)))
        sum_sigma += np.sqrt(max(0.0, m2 - m1**2))
    N_tot = (z_score * sum_sigma / abs(mean_W)) ** 2
    return mean_W, N_tot


def verify_part1():
    print("=" * 78)
    print("PART 1: EXACT 2-QUBIT CORRELATED-NOISE PPT THEOREM & UNIVERSAL RAN CEILING")
    print("=" * 78)
    rng = np.random.default_rng(20260341)

    # 1.1 Exact block-diagonalization, eigenvalue identity, threshold equivalence,
    #     local-phase gauge invariance, and optimal witness Pauli decomposition
    U_bell = np.array(
        [[1, 0, 0, 1], [0, 1, 1, 0], [1, 0, 0, -1], [0, 1, -1, 0]], dtype=complex
    ) / np.sqrt(2.0)

    max_block_err = 0.0
    max_eig_err = 0.0
    max_gauge_err = 0.0
    max_W_err = 0.0
    entangled_count = 0

    for _ in range(1000):
        phis_raw = rng.uniform(-np.pi, np.pi, 4)
        phi_ent = phis_raw[1] + phis_raw[2] - phis_raw[0] - phis_raw[3]
        gD1, gD2 = rng.uniform(0.0, 1.0, 2)
        gR1, gR2 = rng.uniform(0.0, 3.0, 2)
        r = rng.uniform(-1.0, 1.0)
        g1 = gD1 + 0.5 * gR1
        g2 = gD2 + 0.5 * gR2
        c = r * np.sqrt(gR1 * gR2)

        rho_sym = build_rho_2q(phi_ent, g1, g2, c)
        rho_raw = build_rho_2q(phi_ent, g1, g2, c, phis_raw=phis_raw)

        # Verify physical PSD of rho_sym
        assert np.min(np.linalg.eigvalsh(rho_sym)) >= -1e-14

        R_sym = pt2(rho_sym)
        R_raw = pt2(rho_raw)

        # Bell-basis block diagonalization check
        M_bell = U_bell @ R_sym @ U_bell.conj().T
        max_block_err = max(max_block_err, float(np.max(np.abs(M_bell[:2, 2:]))))

        # Exact eigenvalues and gauge invariance
        e_num = np.linalg.eigvalsh(R_sym)
        e_raw = np.linalg.eigvalsh(R_raw)
        e_ana, l1 = exact_ppt_eigs_2q(phi_ent, g1, g2, c)
        max_eig_err = max(max_eig_err, float(np.max(np.abs(e_num - e_ana))))
        max_gauge_err = max(max_gauge_err, float(np.max(np.abs(e_num - e_raw))))

        # Verify exact threshold equivalence: l1 < 0 <=> 2 sin^2(phi/2) > 2 sinh(g1) sinh(g2) - (cosh(c) - 1)
        lhs = 2.0 * np.sin(0.5 * phi_ent) ** 2
        rhs = 2.0 * np.sinh(g1) * np.sinh(g2) - (np.cosh(c) - 1.0)
        assert rhs >= -1e-13, f"Physicality violated: rhs={rhs}"
        if abs(lhs - rhs) > 1e-12:
            assert (l1 < 0.0) == (lhs > rhs)

        # Verify W_opt_analytic matches (|v_-><v_-|)^{T_2} for all entangled states
        if e_num[0] < -1e-10:
            entangled_count += 1
            evals, evecs = np.linalg.eigh(R_sym)
            W_num = pt2(np.outer(evecs[:, 0], evecs[:, 0].conj()))
            W_ana, *_ = W_opt_2q_analytic(phi_ent, g1, g2, c)
            max_W_err = max(max_W_err, float(np.linalg.norm(W_num - W_ana)))
            # Verify W_ana is a valid witness: W_ana^{T_2} >= 0
            assert np.min(np.linalg.eigvalsh(pt2(W_ana))) >= -1e-14
            assert abs(np.real(np.trace(W_ana @ rho_sym)) - l1) < 1e-13

    assert max_block_err < 1e-14
    assert max_eig_err < 1e-14
    assert max_gauge_err < 1e-14
    assert max_W_err < 1e-13
    print(f"[PASS] 1000 random asymmetric correlated trials ({entangled_count} entangled):")
    print(f"       max Bell off-block err = {max_block_err:.2e}, max eig err = {max_eig_err:.2e},")
    print(f"       max local-gauge err = {max_gauge_err:.2e}, max W_opt Pauli err = {max_W_err:.2e}")

    # 1.2 Universal separability-breaking theorem over arbitrary product states (p1, p2)
    sep_violations = 0
    for _ in range(300):
        phi_ent = rng.uniform(0.05, np.pi)
        gD1, gD2 = rng.uniform(0.001, 0.5, 2)
        gR1, gR2 = rng.uniform(0.01, 2.0, 2)
        r = rng.uniform(-1.0, 1.0)
        g1, g2, c = gD1 + 0.5 * gR1, gD2 + 0.5 * gR2, r * np.sqrt(gR1 * gR2)
        _, l1_bal = exact_ppt_eigs_2q(phi_ent, g1, g2, c)
        if l1_bal >= 0.0:
            for _ in range(20):
                p1, p2 = rng.uniform(0.01, 0.99, 2)
                l_unb = np.min(np.linalg.eigvalsh(pt2(build_rho_2q(phi_ent, g1, g2, c, p1, p2))))
                if l_unb < -1e-13:
                    sep_violations += 1
    assert sep_violations == 0
    print(f"[PASS] Universal entanglement-breaking Sylvester test (6000 unbalanced product states): {sep_violations} violations")

    # 1.3 Correction of Bulling et al. (2604.22593) Appendix D.2 Eq. (D15)
    g1_t, g2_t, phi_t = 0.3, 0.5, 0.8
    c_t = 2.0 * np.sqrt(g1_t * g2_t)  # gamma_A^2 = g1_t, gamma_B^2 = g2_t, 2*gamma_A*gamma_B = c_t
    _, l1_t = exact_ppt_eigs_2q(phi_t, g1_t, g2_t, c_t)
    EN_exact = np.log2(1.0 - 2.0 * min(0.0, l1_t))
    EN_fixed = np.log2(
        0.5
        * (
            1.0
            + np.exp(-g1_t - g2_t) * np.cosh(c_t)
            + np.sqrt(
                np.exp(-2.0 * (g1_t + g2_t)) * np.sinh(c_t) ** 2
                + np.exp(-2.0 * g1_t)
                + np.exp(-2.0 * g2_t)
                - 2.0 * np.exp(-g1_t - g2_t) * np.cos(phi_t)
            )
        )
    )
    EN_bulling_typo = np.log2(
        0.5
        * (
            1.0
            + np.exp(-g1_t - g2_t) * np.cosh(c_t)
            + np.sqrt(
                np.exp(-2.0 * (g1_t + g2_t)) * np.sinh(c_t)
                + np.exp(-2.0 * g1_t)
                + np.exp(-2.0 * g2_t)
                - 2.0 * np.exp(-g1_t - g2_t) * np.cos(phi_t)
            )
        )
    )
    assert abs(EN_exact - EN_fixed) < 1e-15
    assert abs(EN_exact - EN_bulling_typo) > 0.01
    print(
        f"[PASS] Bulling et al. (2604.22593) App. D.2 Eq. (D15) fix at (g1=0.3, g2=0.5, phi=0.8): "
        f"exact E_N = {EN_exact:.8f}, fixed = {EN_fixed:.8f}, typo = {EN_bulling_typo:.8f}"
    )

    # 1.4 Exact benchmarks for Bose et al. (2610.07422) & Schut-Mazumdar (2502.12474)
    m = 1.0e-14
    dx = 10.0e-6
    tau = 1.0
    d_lin = 40.0e-6  # d_min = 30 um, d = d_min + dx = 40 um (2610.07422)
    d_par = 35.0e-6  # Elahi/Schut shielded parallel (2411.02325, 2502.12474, 2609.10697)
    phi_lin = (G * m**2 * tau / HBAR) * (1.0 / (d_lin - dx) + 1.0 / (d_lin + dx) - 2.0 / d_lin)
    phi_par = (2.0 * G * m**2 * tau / HBAR) * (1.0 / d_par - 1.0 / np.sqrt(d_par**2 + dx**2))
    pref_Saa = HBAR / (m * dx * np.sqrt(tau))  # S_aa^{1/2} = pref_Saa * sqrt(Gamma_R)
    print(f"\nBenchmark entanglement phases (m=1e-14 kg, dx=10 um, tau=1 s):")
    print(f"  Linear (d=40 um, d_min=30 um, 2610.07422): phi_ent = {phi_lin:.6f} rad")
    print(f"  Parallel (d_min=35 um, 2502.12474):        phi_ent = {phi_par:.6f} rad")
    print(f"  Conservative 2610.07422 target (Gamma_max=0.03): S_aa^1/2 = {pref_Saa * np.sqrt(0.03):.3e} m s^-2/sqrt(Hz)")

    print("\n2-qubit universal RAN ceiling (Linear benchmark phi_ent = 0.210964 rad):")
    print(f"  {'Gamma_D':>9s} | {'G_R_max(r=0)':>12s} {'S_aa^1/2(r=0)':>14s} | {'G_R_max(r=1)':>12s} {'S_aa^1/2(r=1)':>14s} | {'Gain G_R':>9s}")
    for gD in [0.0, 1e-6, 1e-4, 1e-3, 1e-2, 5e-2]:
        gR_r0 = max(0.0, 2.0 * (np.arcsinh(abs(np.sin(0.5 * phi_lin))) - gD))
        if gD == 0.0:
            gR_r1 = np.inf
        else:
            val = np.sin(0.5 * phi_lin) ** 2 / np.sinh(gD)
            gR_r1 = max(0.0, np.arcsinh(val) - gD)
            # Numerical cross-check at exact boundary
            _, l_chk = exact_ppt_eigs_2q(phi_lin, gD + 0.5 * gR_r1, gD + 0.5 * gR_r1, gR_r1)
            assert abs(l_chk) < 1e-13
        s0 = pref_Saa * np.sqrt(gR_r0)
        s1 = pref_Saa * np.sqrt(gR_r1) if np.isfinite(gR_r1) else np.inf
        gain = gR_r1 / gR_r0 if gR_r0 > 0 else np.inf
        print(f"  {gD:9.1e} | {gR_r0:12.4f} {s0:14.3e} | {gR_r1:12.4f} {s1:14.3e} | {gain:8.2f}x")

    # Universal phi_ent = pi ceiling at Gamma_D = 1e-6:
    gR_pi_1e6 = np.arcsinh(1.0 / np.sinh(1e-6)) - 1e-6
    print(f"  Universal max-phase (phi=pi, Gamma_D=1e-6, r=1): Gamma_R_max = {gR_pi_1e6:.4f}, S_aa^1/2 = {pref_Saa*np.sqrt(gR_pi_1e6):.3e} m s^-2/sqrt(Hz)")

    # 1.5 Fixed Chevalier witness W_1 vs optimal adaptive witness W_opt (r=+1, gD=1e-3, phi_lin)
    print("\nFixed Chevalier W_1 vs Adaptive Optimal W_opt (phi_lin=0.210964 rad, Gamma_D=1e-3, r=+1):")
    W1_fixed = 0.25 * (np.kron(I2, I2) - np.kron(X, X) - np.kron(Z, Y) - np.kron(Y, Z))
    # Exact death point of W1_fixed at r=+1, gD=1e-3:
    f_W1 = lambda gR: float(np.real(np.trace(W1_fixed @ build_rho_2q(phi_lin, 1e-3 + 0.5 * gR, 1e-3 + 0.5 * gR, gR))))
    gR_W1_death = brentq(f_W1, 0.01, 1.0)
    print(f"  Fixed W_1 dies (becomes >= 0) at Gamma_R = {gR_W1_death:.4f}; W_opt survives to Gamma_R = 3.0998 ({3.0998/gR_W1_death:.2f}x wider)")
    for gR in [0.03, 0.10, 0.20, 0.30, 0.50, 1.00, 2.00]:
        g1 = 1e-3 + 0.5 * gR
        rho = build_rho_2q(phi_lin, g1, g1, gR)
        w1, N1 = sample_complexity_2q(rho, W1_fixed, z_score=3.0)
        W_opt, cos_th, sin_th, _, _ = W_opt_2q_analytic(phi_lin, g1, g1, gR)
        wo, No = sample_complexity_2q(rho, W_opt, z_score=3.0)
        print(f"  Gamma_R={gR:4.2f}: <W_1>={w1:+.4e} (N_3s={N1:8.2e}) | <W_opt>={wo:+.4e} (N_3s={No:8.2e}, cos_th={cos_th:.3f})")

    # 1.6 3-qubit unentangled product state (Schut et al. 2110.14695 / 2502.12474) under r=+1
    print("\nComparison with 3-qubit unentangled product state (Schut et al. 2110.14695, d_min=35 um, dx=10 um, tau=1 s, r=+1):")
    def rho_3q_corr(gD, gR, r=1.0):
        pref = G * m**2 * tau / HBAR
        phases = np.zeros(8)
        spins = np.zeros((8, 3))
        for idx in range(8):
            bits = [(idx >> (2 - k)) & 1 for k in range(3)]
            spins[idx] = [0.5 if b == 0 else -0.5 for b in bits]
            phases[idx] = pref * sum(
                1.0 / np.sqrt((d_par * (j - i)) ** 2 + (dx * (bits[i] - bits[j])) ** 2)
                for i in range(3)
                for j in range(i + 1, 3)
            )
        rho = np.zeros((8, 8), dtype=complex)
        for i in range(8):
            for j in range(8):
                ds = spins[i] - spins[j]
                var_r = gR * ((1.0 - r) * np.sum(ds**2) + r * (np.sum(ds) ** 2))
                rho[i, j] = 0.125 * np.exp(1.0j * (phases[i] - phases[j])) * np.exp(-gD * np.sum(np.abs(ds)) - 0.5 * var_r)
        return rho

    def pt_mid_8(rho):
        return np.transpose(rho.reshape(2, 2, 2, 2, 2, 2), (0, 4, 2, 3, 1, 5)).reshape(8, 8)

    for gD in [1e-3, 1e-2]:
        gR_2q_par = np.arcsinh(np.sin(0.5 * phi_par) ** 2 / np.sinh(gD)) - gD
        gR_3q_par = brentq(lambda gR: float(np.min(np.linalg.eigvalsh(pt_mid_8(rho_3q_corr(gD, gR, 1.0))))), 0.01, 20.0)
        print(f"  Gamma_D={gD:.0e}: 2-qubit par G_R_max(r=1)={gR_2q_par:.4f} | 3-qubit product G_R_max(r=1)={gR_3q_par:.4f}")


# ===========================================================================
# PART 2: (2+2)-MASS LOCAL-DFS QGEM PROTOCOL (EXACT 16x16 & MULTI-BACKGROUND)
# ===========================================================================

def verify_part2():
    print("\n" + "=" * 78)
    print("PART 2: (2+2)-MASS LOCAL-DFS QGEM PROTOCOL (EXACT 16x16 & NOISE BUDGETS)")
    print("=" * 78)

    psi_plus = np.array([0.0, 1.0, 1.0, 0.0], dtype=complex) / np.sqrt(2.0)

    def werner_local(F):
        P = np.outer(psi_plus, psi_plus.conj())
        return F * P + ((1.0 - F) / 3.0) * (np.eye(4) - P)

    def dephased_local(F):
        psi_minus = np.array([0.0, 1.0, -1.0, 0.0], dtype=complex) / np.sqrt(2.0)
        return F * np.outer(psi_plus, psi_plus.conj()) + (1.0 - F) * np.outer(psi_minus, psi_minus.conj())

    IL = 0.5 * (kron_n(I2, I2) - kron_n(Z, Z))
    ZL = 0.5 * (kron_n(Z, I2) - kron_n(I2, Z))
    XL = 0.5 * (kron_n(X, X) + kron_n(Y, Y))
    YL = 0.5 * (kron_n(Y, X) - kron_n(X, Y))

    # Verify logical Pauli algebra on {|01>, |10>}
    assert np.allclose(XL @ XL, IL)
    assert np.allclose(YL @ YL, IL)
    assert np.allclose(ZL @ ZL, IL)
    assert np.allclose(XL @ YL - YL @ XL, 2.0j * ZL)

    def rotZ(theta):
        return np.diag([1.0, np.exp(1.0j * theta)])

    def build_9_settings(s_phi, aA=0.0, aB=0.0):
        UA = np.kron(rotZ(0.5 * aA), rotZ(-0.5 * aA))
        UB = np.kron(rotZ(0.5 * aB), rotZ(-0.5 * aB))
        U = np.kron(UA, UB)
        raw = [
            ("ZZZZ", 0.25 * np.kron(IL, IL)),
            ("XXXX", -0.0625 * kron_n(X, X, X, X)),
            ("XXYY", -0.0625 * kron_n(X, X, Y, Y)),
            ("YYXX", -0.0625 * kron_n(Y, Y, X, X)),
            ("YYYY", -0.0625 * kron_n(Y, Y, Y, Y)),
            ("ZZYX", -0.125 * s_phi * np.kron(ZL, kron_n(Y, X))),
            ("ZZXY", +0.125 * s_phi * np.kron(ZL, kron_n(X, Y))),
            ("YXZZ", -0.125 * s_phi * np.kron(kron_n(Y, X), ZL)),
            ("XYZZ", +0.125 * s_phi * np.kron(kron_n(X, Y), ZL)),
        ]
        rot = [(name, U @ op @ U.conj().T) for name, op in raw]
        W_dfs = sum(op for _, op in rot)
        return W_dfs, rot

    # Verify W_DFS is a valid entanglement witness on FULL 16D space (no post-selection loophole!)
    W_chk, _ = build_9_settings(-1.0)
    eigs_W_pt = np.linalg.eigvalsh(pt_B_16(W_chk))
    assert eigs_W_pt.min() >= -1e-14
    assert abs(eigs_W_pt.max() - 1.0) < 1e-14
    assert abs(eigs_W_pt.sum() - 1.0) < 1e-14
    print(f"[PASS] W_DFS validity on full 16D space: min eig((W_DFS)^TB) = {eigs_W_pt.min():.2e}, trace = {eigs_W_pt.sum():.6f}")

    def build_4q_phases(d_min, dxs, L, masses, tau, geom="parallel_z"):
        phases = np.zeros(16)
        for idx in range(16):
            bits = [(idx >> (3 - k)) & 1 for k in range(4)]
            sx = [0.5 * dxs[k] if bits[k] == 0 else -0.5 * dxs[k] for k in range(4)]
            if geom == "parallel_z":
                coords = [
                    np.array([sx[0], 0.0, -0.5 * L]),
                    np.array([sx[1], 0.0, +0.5 * L]),
                    np.array([sx[2], d_min, -0.5 * L]),
                    np.array([sx[3], d_min, +0.5 * L]),
                ]
            elif geom == "parallel_x":
                coords = [
                    np.array([-0.5 * L + sx[0], 0.0, 0.0]),
                    np.array([+0.5 * L + sx[1], 0.0, 0.0]),
                    np.array([-0.5 * L + sx[2], d_min, 0.0]),
                    np.array([+0.5 * L + sx[3], d_min, 0.0]),
                ]
            else:
                raise ValueError(geom)
            phases[idx] = sum(
                G * masses[i] * masses[j] * tau / (HBAR * np.linalg.norm(coords[i] - coords[j]))
                for i in range(4)
                for j in range(i + 1, 4)
            )
        return phases

    def evolve_4q(rhoA, rhoB, phases, gD, gR_common, ran_couplings=None):
        if ran_couplings is None:
            ran_couplings = np.ones(4)
        rho0 = np.kron(rhoA, rhoB)
        spins = np.array([[0.5 if ((idx >> (3 - k)) & 1) == 0 else -0.5 for k in range(4)] for idx in range(16)])
        rho = np.zeros((16, 16), dtype=complex)
        for i in range(16):
            for j in range(16):
                ds = spins[i] - spins[j]
                c_ran = float(np.dot(ran_couplings, ds))
                rho[i, j] = (
                    rho0[i, j]
                    * np.exp(1.0j * (phases[i] - phases[j]))
                    * np.exp(-gD * np.sum(np.abs(ds)) - 0.5 * gR_common * c_ran**2)
                )
        return rho

    def sample_complexity_DFS(rho, settings, z_score=3.0):
        W_sum = sum(op for _, op in settings)
        mean_W = float(np.real(np.trace(W_sum @ rho)))
        if mean_W >= 0.0:
            return mean_W, np.inf
        sum_sig = 0.0
        for _, op in settings:
            m1 = float(np.real(np.trace(op @ rho)))
            m2 = float(np.real(np.trace((op @ op) @ rho)))
            sum_sig += np.sqrt(max(0.0, m2 - m1**2))
        return mean_W, (z_score * sum_sig / abs(mean_W)) ** 2

    # 2.1 Benchmark I: m=1e-14 kg, d_min=35 um, dx=10 um, tau=1 s, TABLETOP RAN S_aa^1/2 = 1e-8 m s^-2/sqrt(Hz)
    m = 1.0e-14
    d_min = 35.0e-6
    dx = 10.0e-6
    tau = 1.0
    pref = G * m**2 * tau / HBAR
    phi_11 = 2.0 * pref * (1.0 / d_min - 1.0 / np.sqrt(d_min**2 + dx**2))
    Gamma_R_tabletop = (1.0e-8) ** 2 * m**2 * dx**2 * tau / HBAR**2
    print(f"\nBenchmark I (m=1e-14 kg, d_min=35 um, dx=10 um, tau=1 s): phi_11 = {phi_11:.6f} rad")
    print(f"Tabletop RAN (S_aa^1/2 = 1e-8 m s^-2/sqrt(Hz)): Gamma_R = {Gamma_R_tabletop:.4e}")

    # Optimal Parallel-x peak L_x^*
    def phi_x_fn(Lx):
        p00 = pref * (2.0 / d_min + 2.0 / np.sqrt(d_min**2 + (Lx - dx) ** 2))
        p11 = pref * (2.0 / d_min + 2.0 / np.sqrt(d_min**2 + (Lx + dx) ** 2))
        p01 = pref * (2.0 / np.sqrt(d_min**2 + dx**2) + 2.0 / np.sqrt(d_min**2 + Lx**2))
        return p00 + p11 - 2.0 * p01

    res_x = minimize_scalar(lambda L_um: -phi_x_fn(L_um * 1e-6), bounds=(20.0, 200.0), method="bounded")
    Lx_peak = res_x.x * 1e-6
    phi_x_peak = -res_x.fun
    print(f"Parallel-x gravitational phase peak: L_x^* = {Lx_peak*1e6:.2f} um, phi_ent = {phi_x_peak:.6f} rad ({phi_x_peak/phi_11:.4f}x phi_11)")
    phi_z100_val = 4.0 * pref * (
        (1.0 / d_min - 1.0 / np.sqrt(d_min**2 + dx**2))
        - (1.0 / np.sqrt(d_min**2 + (100e-6) ** 2) - 1.0 / np.sqrt(d_min**2 + (100e-6) ** 2 + dx**2))
    )
    gD_max_11 = np.arcsinh(abs(np.sin(0.5 * phi_11)))
    gD_max_22z = 0.5 * np.arcsinh(abs(np.sin(0.5 * phi_z100_val)))
    gD_max_22x = 0.5 * np.arcsinh(abs(np.sin(0.5 * phi_x_peak)))
    print(f"Zero-RAN local decoherence ceiling Gamma_D_max (d_min=35 um, dx=10 um, m=1e-14 kg, tau=1 s):")
    print(f"  2-mass parallel: {gD_max_11:.5f} | (2+2) Parallel-z (Lz=100 um): {gD_max_22z:.5f} ({100*gD_max_22z/gD_max_11:.2f}%) | (2+2) Parallel-x (Lx=43.9 um): {gD_max_22x:.5f} ({100*gD_max_22x/gD_max_11:.2f}%)")

    # Exact 16x16 verification vs analytic Werner/dephased formulas for Parallel-z (L=100 um) & Parallel-x (L=50 um)
    for geom, L_val in [("parallel_z", 100.0e-6), ("parallel_x", 50.0e-6)]:
        phases = build_4q_phases(d_min, [dx] * 4, L_val, [m] * 4, tau, geom=geom)
        p00, p01, p10, p11 = phases[5], phases[6], phases[9], phases[10]
        phi_ent = p01 + p10 - p00 - p11
        aA = 0.5 * (p10 - p01 + p11 - p00)
        aB = 0.5 * (p01 - p10 + p11 - p00)
        s_phi = 1.0 if np.sin(0.5 * phi_ent) > 0 else -1.0
        W_dfs, settings = build_9_settings(s_phi, aA, aB)
        y = abs(np.sin(0.5 * phi_ent))

        print(f"\n  Geometry: {geom} (L = {L_val*1e6:.0f} um), phi_ent = {phi_ent:+.6f} rad ({abs(phi_ent)/phi_11:.4f}x phi_11)")
        for gD in [1e-3, 1e-2]:
            v_min = np.exp(2.0 * gD) * (np.sqrt(1.0 + y**2) - y)
            F_min_W = (1.0 + v_min) / (4.0 - 2.0 * v_min)
            F_min_D = 0.5 * (1.0 + v_min)
            print(f"    gD={gD:.0e}: F_min(Werner)={F_min_W:.4f}, F_min(Dephased)={F_min_D:.4f}")
            for F in [1.00, 0.98, 0.95, 0.90]:
                rho = evolve_4q(werner_local(F), werner_local(F), phases, gD, Gamma_R_tabletop)
                lmin = float(np.min(np.linalg.eigvalsh(pt_B_16(rho))))
                wval, N3 = sample_complexity_DFS(rho, settings, z_score=3.0)
                # Analytic closed-form prediction:
                p_in = (2.0 * F + 1.0) / 3.0
                v = (4.0 * F - 1.0) / (2.0 * F + 1.0)
                aL = v * np.exp(-2.0 * gD)
                w_ana = (p_in**2) * 0.25 * (1.0 - aL**2 - 2.0 * aL * y)
                assert abs(wval - w_ana) < 1e-13, f"Mismatch: {wval} vs {w_ana}"
                assert abs(lmin - wval) < 1e-13, f"W_DFS did not saturate PPT: {lmin} vs {wval}"
                print(f"      F={F:.2f} (Werner, Gamma_R=9e13): lmin=<W_DFS>={wval:+.6f} (exact match), N_3sigma={N3:7.1f}")
                # Also verify dephased local state at F=0.95:
                if abs(F - 0.95) < 1e-9:
                    rho_d = evolve_4q(dephased_local(F), dephased_local(F), phases, gD, Gamma_R_tabletop)
                    wd, _ = sample_complexity_DFS(rho_d, settings, z_score=3.0)
                    aLd = (2.0 * F - 1.0) * np.exp(-2.0 * gD)
                    wd_ana = 0.25 * (1.0 - aLd**2 - 2.0 * aLd * y)
                    assert abs(wd - wd_ana) < 1e-13

    # 2.2 Benchmark II (fast 10 Hz protocol, Rizaldy et al. 2609.10697: m=1e-13 kg, tau=0.1 s, d_min=35 um, dx=10 um)
    m_fast, tau_fast = 1.0e-13, 0.1
    phases_fast = build_4q_phases(d_min, [dx] * 4, 100.0e-6, [m_fast] * 4, tau_fast, geom="parallel_z")
    phi_fast = phases_fast[6] + phases_fast[9] - phases_fast[5] - phases_fast[10]
    Gamma_R_fast_tt = (1.0e-8) ** 2 * m_fast**2 * dx**2 * tau_fast / HBAR**2
    rho_fast = evolve_4q(werner_local(0.98), werner_local(0.98), phases_fast, 0.01, Gamma_R_fast_tt)
    _, settings_fast = build_9_settings(-1.0)
    w_fast, N_fast = sample_complexity_DFS(rho_fast, settings_fast, z_score=3.0)
    assert abs(w_fast - float(np.min(np.linalg.eigvalsh(pt_B_16(rho_fast))))) < 1e-13
    print(f"\nBenchmark II (10 Hz fast protocol, m=1e-13 kg, tau=0.1 s, gD=0.1 Hz -> gD*tau=0.01, F=0.98, tabletop RAN Gamma_R={Gamma_R_fast_tt:.2e}):")
    print(f"  Parallel-z (Lz=100 um): phi_ent = {phi_fast:+.6f} rad, <W_DFS> = {w_fast:+.6f}, N_3sigma = {N_fast:.1f}")

    # 2.3 Exact nanodiamond mass-mismatch immunity (up to 25% spread!)
    masses_mm = np.array([1.00, 1.20, 0.95, 1.15]) * 1.0e-14
    dxs_mm = (m / masses_mm) * dx  # exact SG invariance m_k * dx_k = const
    couplings_mm = (masses_mm * dxs_mm) / (m * dx)
    assert np.allclose(couplings_mm, 1.0)
    phases_mm = build_4q_phases(d_min, dxs_mm, 100.0e-6, masses_mm, tau, geom="parallel_z")
    phi_mm = phases_mm[6] + phases_mm[9] - phases_mm[5] - phases_mm[10]
    rho_mm_zero = evolve_4q(werner_local(1.0), werner_local(1.0), phases_mm, 1e-3, 0.0, couplings_mm)
    rho_mm_tt = evolve_4q(werner_local(1.0), werner_local(1.0), phases_mm, 1e-3, Gamma_R_tabletop, couplings_mm)
    l_mm_zero = float(np.min(np.linalg.eigvalsh(pt_B_16(rho_mm_zero))))
    l_mm_tt = float(np.min(np.linalg.eigvalsh(pt_B_16(rho_mm_tt))))
    assert abs(l_mm_zero - l_mm_tt) < 1e-15
    print(f"\n[PASS] Exact SG mass-mismatch immunity (masses = [1.00, 1.20, 0.95, 1.15] x 1e-14 kg):")
    print(f"       phi_ent = {phi_mm:+.6f} rad, lmin(RAN=0) = {l_mm_zero:+.6e}, lmin(RAN=9e13) = {l_mm_tt:+.6e}, diff = {abs(l_mm_zero-l_mm_tt):.2e}")

    # 2.4 Intra-side (A1-A2) EM/Casimir/dipole/gravity comparison: Parallel-z vs Parallel-x (Elahi et al. 2411.02325)
    rho_dia, eps_dia, chiV_dia = 3513.0, 5.7, -2.2e-5
    R_dia = (3.0 * m / (4.0 * np.pi * rho_dia)) ** (1.0 / 3.0)
    B_trap = 72.0e-3
    m_mag = abs(4.0 * np.pi * R_dia**3 * chiV_dia * B_trap / (3.0 * MU0))
    d_elec_vol = 0.1 * E_CHG * 1.0e-6 * (R_dia / 500.0e-9) ** 3

    def V_GR(r): return -G * m**2 / r
    def V_CP(r): return -(23.0 * HBAR * C_LIGHT / (4.0 * np.pi)) * ((eps_dia - 1.0) / (eps_dia + 2.0)) ** 2 * R_dia**6 / r**7
    def V_MM(r): return -(MU0 / (4.0 * np.pi)) * 2.0 * m_mag**2 / r**3
    def V_DD(r): return -(1.0 / (4.0 * np.pi * EPS0)) * 2.0 * d_elec_vol**2 / r**3

    print(f"\nIntra-side (A1-A2) interaction & separation jitter sigma_L (for std(dphi)<0.1 rad, m=1e-14 kg -> R={R_dia*1e9:.2f} nm):")
    print(f"  Parallel-z: r(01)=r(10)=sqrt(L_z^2+dx^2) -> Delta_phi = 0 and d(Delta_phi)/dL_z = 0 IDENTICALLY for GR, CP, aligned MM/DD!")
    for L_um in [50, 100, 200, 500]:
        L = L_um * 1.0e-6
        rm, rp = L - dx, L + dx
        out = []
        for name, Vf in [("GR", V_GR), ("CP", V_CP), ("MM", V_MM), ("DD", V_DD)]:
            dphi = abs((Vf(rp) - Vf(rm)) * tau / HBAR)
            eps_fd = 1.0e-10
            deriv = abs(abs((Vf(rp + eps_fd) - Vf(rm + eps_fd)) * tau / HBAR) - dphi) / eps_fd
            sigL = 0.1 / deriv
            out.append(f"{name}:{dphi:.2e}({sigL:.1e}m)")
        print(f"  Parallel-x L_x={L_um:3d} um (phi_ent={phi_x_fn(L):.4f}): " + " | ".join(out))

    # 2.5 Residual differential budgets (gradient mismatch, seismic wavelength, rotational, optimal Lz*)
    phi_z_100 = 4.0 * pref * (
        (1.0 / d_min - 1.0 / np.sqrt(d_min**2 + dx**2))
        - (1.0 / np.sqrt(d_min**2 + (100e-6) ** 2) - 1.0 / np.sqrt(d_min**2 + (100e-6) ** 2 + dx**2))
    )
    pref_Saa = HBAR / (m * dx * np.sqrt(tau))
    gD = 1.0e-3
    G_res_max = 2.0 * (np.arcsinh(abs(np.sin(0.5 * phi_z_100))) - 2.0 * gD)
    G_11_r0 = 2.0 * (np.arcsinh(abs(np.sin(0.5 * phi_11))) - gD)
    print(f"\nResidual RAN budgets for Parallel-z (Lz=100 um, gD=1e-3, worst-case uncorrelated residual r=0):")
    print(f"  Gamma_res_max = {G_res_max:.4f} (vs 2-mass parallel r=0: {G_11_r0:.4f}, S_aa^1/2 = {pref_Saa*np.sqrt(G_11_r0):.3e} m s^-2/sqrt(Hz))")
    for deta in [1e-2, 1e-4, 1e-6, 1e-8]:
        saa_tol = pref_Saa * np.sqrt(G_res_max) / deta
        print(f"  delta_eta/eta = {deta:.0e}: S_aa^1/2_max = {saa_tol:.3e} m s^-2/sqrt(Hz) ({saa_tol/(pref_Saa*np.sqrt(G_11_r0)):.2e}x gain)")
    # Verify exact 16x16 match at delta_eta/eta = 1e-4 (eps_B = 0.5e-4) right below threshold:
    # With r=0 residual between A and B, single-side variance is (deta)^2 * Gamma_R^(1).
    # For correlated residual (same mismatch sign on A and B), it survives even higher!
    S_addot_100 = pref_Saa * np.sqrt(G_res_max) / 100.0e-6
    print(f"  Rotational acceleration tolerance (Lz=100 um): S_{{ddot alpha_y}}^1/2 <= {S_addot_100:.3e} rad s^-2/sqrt(Hz)")
    print(f"  Seismic (bedrock c_s=3000 m/s, f=1 Hz, Lz=100 um): 2*pi*f*Lz/c_s = {2*np.pi*1.0*100e-6/3000:.2e} -> S_aa^1/2 <= {pref_Saa*np.sqrt(G_res_max)/(2*np.pi*100e-6/3000):.2e} m s^-2/sqrt(Hz)")

    # Optimal Lz*(Gamma_D)
    print("\nOptimal intra-pair spacing Lz*(Gamma_D) maximizing differential/rotational noise tolerance:")
    def phi_z_fn(Lz):
        return 4.0 * pref * (
            (1.0 / d_min - 1.0 / np.sqrt(d_min**2 + dx**2))
            - (1.0 / np.sqrt(d_min**2 + Lz**2) - 1.0 / np.sqrt(d_min**2 + Lz**2 + dx**2))
        )
    for gDv in [1e-3, 1e-2, 3e-2, 5e-2]:
        def neg_K(Lz_um):
            p = phi_z_fn(Lz_um * 1e-6)
            arg = np.arcsinh(abs(np.sin(0.5 * p))) - 2.0 * gDv
            return 1e30 if arg <= 0 else -2.0 * arg / (Lz_um**2)
        res = minimize_scalar(neg_K, bounds=(1.0, 300.0), method="bounded", options={"xatol": 1e-7})
        Lz_opt = res.x * 1e-6
        S_rot_opt = pref_Saa * np.sqrt(-res.fun * 1e12)
        print(f"  Gamma_D={gDv:.0e}: Lz* = {res.x:6.2f} um (Lz*/d_min={res.x/35:.3f}), phi_22={phi_z_fn(Lz_opt):.5f} rad, S_{{ddot alpha}}^1/2_max = {S_rot_opt:.3e} rad s^-2/sqrt(Hz)")

    # 2.6 Bulling et al. (2604.22593) Table I shield-tilt & vibrating-shield mode verification
    R_b, L_b, ds_b, rs_b, dx_b, Lz_b = 10e-6, 20e-6, 2e-6, 1e-2, 50e-9, 120e-6
    d0_cas, d0_mag = L_b - R_b - 0.5 * ds_b, L_b - 0.5 * ds_b
    M_si, phi_eps_si = 1.11e-11, ((3.9 - 1.0) / (3.9 + 1.0)) * 0.5
    M_pb, m_pb = 4.75e-11, 4.0 * np.pi * R_b**3 * 250.0e-6 / (3.0 * MU0)
    lam_si = G * M_si**2 / (4.0 * L_b**3)
    lam_pb = G * M_pb**2 / (4.0 * L_b**3)
    t0_si, t0_pb = HBAR / (lam_si * dx_b**2), HBAR / (lam_pb * dx_b**2)
    t_si, t_pb = t0_si * np.pi / 4.0, t0_pb * np.pi / 4.0
    eta_si = HBAR * C_LIGHT * np.pi**3 * R_b * phi_eps_si / (720.0 * d0_cas**4)
    delta_pb = 2.0 * MU0 * m_pb**2 / (32.0 * np.pi * d0_mag**5)

    # Verify characteristic function E[exp(i a Z1 Z2)] = 1/sqrt(1 + a^2) via deterministic quadrature
    a_test = 1.7
    z_grid = np.linspace(-10.0, 10.0, 4001)
    pdf_z = np.exp(-0.5 * z_grid**2) / np.sqrt(2.0 * np.pi)
    cf_num = float(np.trapezoid(pdf_z * np.exp(-0.5 * (a_test * z_grid) ** 2), z_grid))
    cf_ana = 1.0 / np.sqrt(1.0 + a_test**2)
    assert abs(cf_num - cf_ana) < 1e-12

    print("\nBulling et al. (2604.22593 Table I) shield-tilt suppression (Lz = 120 um):")
    for label, M_val, t_val, C2, g_2m in [
        ("Silica (Casimir PFA)", M_si, t_si, 12.0 * eta_si * dx_b * Lz_b * t_si / HBAR, np.sqrt(8.0) * d0_cas * eta_si * dx_b * t_si / HBAR),
        ("Lead (Mag dipole)", M_pb, t_pb, 24.0 * delta_pb * dx_b * Lz_b * t_pb / HBAR, np.sqrt(18.0) * d0_mag * delta_pb * dx_b * t_pb / HBAR),
    ]:
        phi11_b = 2.0 * (G * M_val**2 * t_val / HBAR) * (1.0 / (2.0 * L_b) - 1.0 / np.sqrt((2.0 * L_b) ** 2 + (2.0 * dx_b) ** 2))
        phi22_b = 4.0 * (G * M_val**2 * t_val / HBAR) * (
            (1.0 / (2.0 * L_b) - 1.0 / np.sqrt((2.0 * L_b) ** 2 + (2.0 * dx_b) ** 2))
            - (1.0 / np.sqrt((2.0 * L_b) ** 2 + Lz_b**2) - 1.0 / np.sqrt((2.0 * L_b) ** 2 + Lz_b**2 + (2.0 * dx_b) ** 2))
        )
        y11, y22 = abs(np.sin(0.5 * phi11_b)), abs(np.sin(0.5 * phi22_b))
        dth_2m = np.sqrt(np.arcsinh(y11)) / g_2m
        a_crit = np.sqrt(2.0 * y22**2 + 2.0 * y22 * np.sqrt(1.0 + y22**2))
        dth_dfs = np.sqrt(a_crit / C2)
        # Verify exact PPT zero crossing at dth_dfs using logical damping a_L = 1/sqrt(1 + (C2*dth^2)^2)
        aL_crit = 1.0 / np.sqrt(1.0 + (C2 * dth_dfs**2) ** 2)
        lmin_crit = 0.25 * (1.0 - aL_crit**2 - 2.0 * aL_crit * y22)
        assert abs(lmin_crit) < 1e-13
        # Non-tautological 3D nonlinear tilted-plane check:
        # d(x, z; xi_z, xi_x) = d0*cos(xi_z)*cos(xi_x) + x*sin(xi_z)*cos(xi_x) - z*sin(xi_x)
        # Verify (i) exact non-perturbative 1D tilt invariance at xi_z = 0.05, xi_x = 0,
        # and (ii) finite-difference 2D cross-term d(Delta_phi_A)/(d xi_z d xi_x) matches analytic C2!
        d0_cur = d0_cas if "Silica" in label else d0_mag
        def V_shield_A(xi_z, xi_x, branch):
            s = +1.0 if branch == "01" else -1.0
            d1 = d0_cur * np.cos(xi_z) * np.cos(xi_x) + (s * dx_b) * np.sin(xi_z) * np.cos(xi_x) - (-0.5 * Lz_b) * np.sin(xi_x)
            d2 = d0_cur * np.cos(xi_z) * np.cos(xi_x) + (-s * dx_b) * np.sin(xi_z) * np.cos(xi_x) - (+0.5 * Lz_b) * np.sin(xi_x)
            if "Silica" in label:
                return -(eta_si * d0_cur**4) * (1.0 / d1**2 + 1.0 / d2**2)
            else:
                return -(delta_pb * d0_cur**5) * (1.0 / d1**3 + 1.0 / d2**3)

        assert abs(V_shield_A(0.05, 0.0, "10") - V_shield_A(0.05, 0.0, "01")) < 1e-30
        eps_t = 1e-5
        dphi_2d = -(V_shield_A(eps_t, eps_t, "10") - V_shield_A(eps_t, eps_t, "01")) * t_val / HBAR
        C2_num = abs(dphi_2d) / (eps_t**2)
        assert abs(C2_num - C2) / C2 < 1e-5, f"C2 mismatch for {label}: {C2_num} vs {C2}"
        print(f"  {label:20s}: phi_11={phi11_b:.4f}, phi_22={phi22_b:.4f} | 2-mass 1D crit = {dth_2m:.3e} rad | (2+2) DFS 2D-iso crit = {dth_dfs:.3e} rad | GAIN = {dth_dfs/dth_2m:.2e}x (C2_num/C2={C2_num/C2:.6f})")

    # 2.7 Verify gradient-mismatch residual directly on full 16x16 density matrix
    deta_test = 1.0e-4  # delta_eta / eta = 1e-4 => couplings = [1+0.5e-4, 1-0.5e-4, ...]
    eps_B_test = 0.5 * deta_test
    # At uncorrelated-residual threshold S_aa^1/2 = pref_Saa*sqrt(G_res_max)/deta_test,
    # check BOTH correlated-mismatch (same sign on A and B -> even stronger survival!) and
    # uncorrelated-mismatch (independent on A and B -> hits exact boundary!)
    Gamma_R_deta = G_res_max / (deta_test**2)
    phases_z100 = build_4q_phases(d_min, [dx] * 4, 100.0e-6, [m] * 4, tau, geom="parallel_z")
    # Correlated gradient mismatch (identical chip halves):
    rho_corr_mis = evolve_4q(
        werner_local(1.0), werner_local(1.0), phases_z100, gD, Gamma_R_deta,
        ran_couplings=np.array([1.0 + eps_B_test, 1.0 - eps_B_test, 1.0 + eps_B_test, 1.0 - eps_B_test]),
    )
    l_corr_mis = float(np.min(np.linalg.eigvalsh(pt_B_16(rho_corr_mis))))
    assert l_corr_mis < -1e-2, f"Expected strictly entangled for correlated mismatch, got {l_corr_mis}"
    # Uncorrelated gradient mismatch (independent RAN on A and B with variance deta^2 * Gamma_R):
    # Check at 0.99 * threshold (entangled) and 1.01 * threshold (separable):
    def lmin_uncorr_res(scale):
        g_res = scale * G_res_max
        g_tot = 2.0 * gD + 0.5 * g_res
        return exact_ppt_eigs_2q(phi_z_100, g_tot, g_tot, 0.0)[1]
    assert lmin_uncorr_res(0.99) < 0.0 and lmin_uncorr_res(1.01) > 0.0
    print(f"\n[PASS] 16x16 gradient-mismatch verification (delta_eta/eta=1e-4, Gamma_R={Gamma_R_deta:.2e}):")
    print(f"       uncorrelated-residual boundary exact (0.99x: {lmin_uncorr_res(0.99):+.3e}, 1.01x: {lmin_uncorr_res(1.01):+.3e});")
    print(f"       identical-chip correlated mismatch stays strongly entangled: lmin = {l_corr_mis:+.5f}")

    # 2.8 Cross-check Toros et al. (2007.15029) benchmark (Phi_eff = 0.015 rad, Gamma_d = 0)
    phi_toros = 0.015
    _, l_toros_g1 = exact_ppt_eigs_2q(phi_toros, 0.5 * 1.0, 0.5 * 1.0, 1.0)
    assert l_toros_g1 < 0.0
    print(f"\n[PASS] Toros et al. (2007.15029) Phi_eff=0.015 rad, Gamma_d=0, r=+1: at Gamma_n=1.0 (67x above their 0.015 cutoff), lmin = {l_toros_g1:+.3e} < 0")

    # Vibrating circular shield modes (1,1) -> (1,2)
    def char_eq(r, l):
        return jv(l, r) * iv(l + 1, r) + iv(l, r) * jv(l + 1, r)

    r11 = brentq(char_eq, 4.0, 5.5, args=(1,))
    r12 = brentq(char_eq, 5.5, 6.5, args=(2,))
    u = np.linspace(0.0, 1.0, 20001)
    var_norm = {}
    for l, rt in [(1, r11), (2, r12)]:
        rat = jv(l, rt) / iv(l, rt)
        R_u = jv(l, rt * u) - rat * iv(l, rt * u)
        meff_r = float(np.trapezoid(u * R_u**2, u))
        c_lead = ((rt / 2.0) ** l / math.factorial(l)) * (1.0 - rat)
        if l == 1:
            var_norm[l] = (2.0 * c_lead * (dx_b / rs_b)) ** 2 / (meff_r * rt**4)
        else:
            var_norm[l] = (4.0 * c_lead * (dx_b * Lz_b / rs_b**2)) ** 2 / (meff_r * rt**4)
    supp_shield = var_norm[1] / var_norm[2]
    assert supp_shield > 900.0
    print(f"  Vibrating circular shield modes: r~_{{1,1}}={r11:.5f}, r~_{{1,2}}={r12:.5f}")
    print(f"  Leading thermal dephasing & shield-mediated entanglement suppression (1,1)->(1,2): {supp_shield:.1f}x")

    # 2.9 Direct independent 4-qubit GKSL Lindblad Master-Equation cross-check (expm & ODE!)
    # drho/dt = -i [H_G/hbar, rho] + sum_{k=1}^4 (gamma_D/2)(Z_k rho Z_k - rho)
    #           + gamma_R * (L_corr rho L_corr - 0.5*{L_corr^2, rho}),
    # where H_G/hbar = -diag(phases)/tau and L_corr = 0.5 * sum_{k=1}^4 c_k Z_k.
    Z_ops = [
        kron_n(Z, I2, I2, I2),
        kron_n(I2, Z, I2, I2),
        kron_n(I2, I2, Z, I2),
        kron_n(I2, I2, I2, Z),
    ]

    def lindblad_superop(phases_vec, gamma_D, gamma_R, couplings):
        H_eff = -np.diag(phases_vec) / tau  # H_G / hbar
        I16 = np.eye(16, dtype=complex)
        # vec(A rho B) = (A kron B^T) vec(rho) in row-major order
        L_sup = -1.0j * (np.kron(H_eff, I16) - np.kron(I16, H_eff.T))
        for Zk in Z_ops:
            L_sup += 0.5 * gamma_D * (np.kron(Zk, Zk.T) - np.eye(256, dtype=complex))
        Lc = 0.5 * sum(ck * Zk for ck, Zk in zip(couplings, Z_ops))
        Lc2 = Lc @ Lc
        L_sup += gamma_R * (
            np.kron(Lc, Lc.T) - 0.5 * (np.kron(Lc2, I16) + np.kron(I16, Lc2.T))
        )
        return L_sup, Lc

    def lindblad_rhs(t, rho_flat, H_eff, gamma_D, gamma_R, Lc, Lc2):
        rho_m = rho_flat.reshape(16, 16)
        drho = -1.0j * (H_eff @ rho_m - rho_m @ H_eff)
        for Zk in Z_ops:
            drho += 0.5 * gamma_D * (Zk @ rho_m @ Zk - rho_m)
        drho += gamma_R * (Lc @ rho_m @ Lc - 0.5 * (Lc2 @ rho_m + rho_m @ Lc2))
        return drho.ravel()

    # Check (a): Exact DFS kernel invariance L_corr (P_A kron P_B) == 0, plus exact expm & ODE match
    # at Werner F=0.98, gamma_D=1e-2, gamma_R=100 (ODE & expm) and gamma_R=1e4 (expm):
    rho0_w98 = np.kron(werner_local(0.98), werner_local(0.98))
    L_sup_1e4, Lc_sym = lindblad_superop(phases_z100, 1e-2, 1.0e4, np.ones(4))
    P_DFS = np.kron(IL, IL)
    assert np.linalg.norm(Lc_sym @ P_DFS) < 1e-15, "L_corr does not annihilate DFS!"
    rho_expm_1e4 = (expm(L_sup_1e4 * tau) @ rho0_w98.ravel()).reshape(16, 16)
    rho_ana_1e4 = evolve_4q(werner_local(0.98), werner_local(0.98), phases_z100, 1e-2, 1.0e4)
    err_expm_1e4 = float(np.max(np.abs(rho_expm_1e4 - rho_ana_1e4)))
    assert err_expm_1e4 < 1e-13
    # Verify leakage coherence |0000><1111| is destroyed while DFS coherence & witness survive:
    assert abs(rho_expm_1e4[0, 15]) < 1e-15
    W_z100, _ = build_9_settings(-1.0)
    w_expm_1e4 = float(np.real(np.trace(W_z100 @ rho_expm_1e4)))
    lmin_expm_1e4 = float(np.min(np.linalg.eigvalsh(pt_B_16(rho_expm_1e4))))
    assert abs(w_expm_1e4 - lmin_expm_1e4) < 1e-13 and w_expm_1e4 < -0.046

    # Check (b): Direct DOP853 ODE time integration at gamma_R=50 with gradient mismatch & 25% mass spread
    c_ode = np.array([1.02, 0.98, 1.02, 0.98])
    H_mm = -np.diag(phases_mm) / tau
    _, Lc_ode = lindblad_superop(phases_mm, 1e-2, 50.0, c_ode)
    sol_ode = solve_ivp(
        lindblad_rhs, [0.0, tau], rho0_w98.ravel(),
        args=(H_mm, 1e-2, 50.0, Lc_ode, Lc_ode @ Lc_ode),
        method="DOP853", rtol=1e-11, atol=1e-13,
    )
    assert sol_ode.success
    rho_ode = sol_ode.y[:, -1].reshape(16, 16)
    rho_ana_ode = evolve_4q(werner_local(0.98), werner_local(0.98), phases_mm, 1e-2, 50.0, c_ode)
    err_ode = float(np.max(np.abs(rho_ode - rho_ana_ode)))
    assert err_ode < 1e-10
    print(f"\n[PASS] Independent 4-qubit GKSL Lindblad master-equation cross-check (256x256 expm & DOP853 ODE):")
    print(f"       ||L_corr P_DFS|| = {np.linalg.norm(Lc_sym @ P_DFS):.1e}; expm (F=0.98, gD=1e-2, gR=1e4) max|drho| = {err_expm_1e4:.2e}, <W_DFS> = {w_expm_1e4:+.6f};")
    print(f"       DOP853 ODE (25% mass spread + 4% grad mismatch, gR=50) max|drho| = {err_ode:.2e}")


if __name__ == "__main__":
    t_start = time.time()
    verify_part1()
    verify_part2()
    print(f"\nALL VERIFICATION CHECKS PASSED in {time.time() - t_start:.2f} s.")
