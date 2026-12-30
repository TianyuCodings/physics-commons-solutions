#!/usr/bin/env python3
"""
Verification script for PC-341 (PC-000341):
  1. Exact 2-qubit correlated-noise PPT spectrum, entanglement-breaking condition
     over all separable initial two-qubit states (for the fixed unmonitored
     ensemble-averaged channel), optimal 5-setting adaptive local-Pauli witness
     W_opt, multi-source generalization of Toros et al. (arXiv:2007.15029,
     Sec. III Eqs. 53-57) and Bulling et al. (arXiv:2604.22593, Appendix D.2.2
     Eqs. 103-105, plus fix of missing square in Eq. 104), finite-sample
     complexity, logarithmic RAN ceiling at Gamma_D > 0 for the unmonitored
     ensemble-averaged state (working out the joint correlated-Gaussian-noise
     model noted in Bose et al. arXiv:2610.07422 Sec. II and generalizing
     Rizaldy et al. arXiv:2609.10697), and direct verification that shot-by-shot
     classical noise recording with local phase rotations (Toros et al.
     arXiv:2007.15029 Sec. III) bypasses the unmonitored ensemble-averaged ceiling.
  2. Exact 16x16 verification of the strictly A|B-separable (2+2)-mass Local-DFS QGEM
     protocol (Parallel-z with cruciform Nb shield vs Parallel-x), including:
       - Idealized common-mode RAN, Earth-tilt, 1D shield-tilt, and leading-GGN
         cancellation (explicitly noting exact magnetic-gradient matching
         delta_eta/eta = 0 and zero differential rotation)
       - Exact nanodiamond mass-mismatch immunity (m_1 != m_2) in Stern-Gerlach interferometry
       - Exact local Bell-state fidelity thresholds (Werner and dephased)
       - 9-setting local-Pauli witness W_DFS (and 13-setting adaptive logical witness
         W_DFS_opt for correlated residual mismatch) validity on full 16D space &
         finite-sample complexity
       - Exact gradient-mismatch cutoffs and entanglement survival (lambda_min, E_N)
         at tabletop S_aa^1/2 = 1e-8 m s^-2/sqrt(Hz) for both uncorrelated (r_res=0)
         and correlated (|r_res|=1) residual mismatch, demonstrating zero entanglement
         at delta_eta/eta in [1e-6, 1e-4] and quantifying max S_aa^1/2 vs delta_eta/eta
       - Intra-side (A1-A2) EM/Casimir/dipole/gravity phases & separation jitter trade-off
       - Finite-wavelength seismic, differential/rigid-body rotational, and optimal L_z* bounds
       - Exact 2D-isotropic shield-tilt & vibrating-shield mode (1,1)->(1,2) suppression on
         Bulling et al. (arXiv:2604.22593 Table I) silica & superconducting Pb benchmarks
       - Comparison with 3-qubit unentangled product-state QGEM (Schut et al. arXiv:2110.14695)
       - Independent 4-qubit GKSL Lindblad master-equation cross-check (expm & DOP853 ODE)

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


def log_negativity(rho_pt):
    """Exact logarithmic negativity E_N = log2(||rho^{T_B}||_1) from partial transpose."""
    eigs = np.linalg.eigvalsh(rho_pt)
    tr_norm = float(np.sum(np.abs(eigs)))
    return max(0.0, float(np.log2(max(1.0, tr_norm))))


# ===========================================================================
# PART 1: EXACT 2-QUBIT CORRELATED-NOISE PPT THEORY & UNMONITORED RAN CEILING
# ===========================================================================

def build_rho_2q(phi_ent, g1, g2, c, p1=0.5, p2=0.5, phis_raw=None):
    """
    Construct the ensemble-averaged 4x4 two-qubit QGEM density matrix under:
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
    print("PART 1: EXACT 2-QUBIT CORRELATED-NOISE PPT THEOREM & UNMONITORED RAN CEILING")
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

        assert np.min(np.linalg.eigvalsh(rho_sym)) >= -1e-14

        R_sym = pt2(rho_sym)
        R_raw = pt2(rho_raw)

        M_bell = U_bell @ R_sym @ U_bell.conj().T
        max_block_err = max(max_block_err, float(np.max(np.abs(M_bell[:2, 2:]))))

        e_num = np.linalg.eigvalsh(R_sym)
        e_raw = np.linalg.eigvalsh(R_raw)
        e_ana, l1 = exact_ppt_eigs_2q(phi_ent, g1, g2, c)
        max_eig_err = max(max_eig_err, float(np.max(np.abs(e_num - e_ana))))
        max_gauge_err = max(max_gauge_err, float(np.max(np.abs(e_num - e_raw))))

        lhs = 2.0 * np.sin(0.5 * phi_ent) ** 2
        rhs = 2.0 * np.sinh(g1) * np.sinh(g2) - (np.cosh(c) - 1.0)
        assert rhs >= -1e-13, f"Physicality violated: rhs={rhs}"
        if abs(lhs - rhs) > 1e-12:
            assert (l1 < 0.0) == (lhs > rhs)

        if e_num[0] < -1e-10:
            entangled_count += 1
            evals, evecs = np.linalg.eigh(R_sym)
            W_num = pt2(np.outer(evecs[:, 0], evecs[:, 0].conj()))
            W_ana, *_ = W_opt_2q_analytic(phi_ent, g1, g2, c)
            max_W_err = max(max_W_err, float(np.linalg.norm(W_num - W_ana)))
            assert np.min(np.linalg.eigvalsh(pt2(W_ana))) >= -1e-14
            assert abs(np.real(np.trace(W_ana @ rho_sym)) - l1) < 1e-13

    assert max_block_err < 1e-14
    assert max_eig_err < 1e-14
    assert max_gauge_err < 1e-14
    assert max_W_err < 1e-13
    print(f"[PASS] 1000 random asymmetric correlated trials ({entangled_count} entangled):")
    print(f"       max Bell off-block err = {max_block_err:.2e}, max eig err = {max_eig_err:.2e},")
    print(f"       max local-gauge err = {max_gauge_err:.2e}, max W_opt Pauli err = {max_W_err:.2e}")

    # 1.2 Entanglement-breaking Sylvester test over arbitrary separable product states (p1, p2)
    #     for the fixed unmonitored ensemble-averaged channel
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
    print(f"[PASS] Entanglement-breaking Sylvester test (6000 unbalanced product states, unmonitored channel): {sep_violations} violations")

    # 1.3 Relation to Bulling et al. (2604.22593) Appendix D.2.2 Eqs. (103)-(105):
    #     (a) Verify Eq. (105) (symmetric single perfectly correlated source, gamma_A=gamma_B=gamma)
    #     (b) Verify Eq. (104) (asymmetric single perfectly correlated source) & missing square fix
    #     (c) Verify Eq. (103) (multi-interaction correlated + local dephasing -> general |r| < 1)
    gamma_sym, phi_t = 0.4, 0.8
    _, l1_sym = exact_ppt_eigs_2q(phi_t, gamma_sym**2, gamma_sym**2, 2.0 * gamma_sym**2)
    EN_eq105_exact = max(0.0, float(np.log2(1.0 - 2.0 * min(0.0, l1_sym))))
    EN_eq105_bulling = max(
        0.0,
        float(
            np.log2(
                0.25
                * (
                    3.0
                    + np.exp(-4.0 * gamma_sym**2)
                    + 2.0
                    * np.exp(-2.0 * gamma_sym**2)
                    * np.sqrt(4.0 * np.exp(2.0 * gamma_sym**2) * np.sin(0.5 * phi_t) ** 2 + np.sinh(2.0 * gamma_sym**2) ** 2)
                )
            )
        ),
    )
    assert abs(EN_eq105_exact - EN_eq105_bulling) < 1e-15

    g1_t, g2_t = 0.3, 0.5
    c_t = 2.0 * np.sqrt(g1_t * g2_t)  # gamma_A^2 = g1_t, gamma_B^2 = g2_t, 2*gamma_A*gamma_B = c_t
    _, l1_t = exact_ppt_eigs_2q(phi_t, g1_t, g2_t, c_t)
    EN_exact = float(np.log2(1.0 - 2.0 * min(0.0, l1_t)))
    EN_fixed = float(
        np.log2(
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
    )
    EN_eq104_typo = float(
        np.log2(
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
    )
    assert abs(EN_exact - EN_fixed) < 1e-15
    assert abs(EN_exact - EN_eq104_typo) > 0.01

    # Multi-interaction Eq. (103): two correlated sources with different A/B signs/weights
    gamA_k = np.array([0.4, 0.3])
    gamB_k = np.array([0.5, -0.25])  # e.g. theta-tilt (+ sign) + L-displacement (- sign)
    g1_m = float(np.sum(gamA_k**2))
    g2_m = float(np.sum(gamB_k**2))
    c_m = float(2.0 * np.sum(gamA_k * gamB_k))  # |c_m| < 2*sqrt(g1_m*g2_m) => effective |r| < 1!
    rho_103 = build_rho_2q(phi_t, g1_m, g2_m, c_m)
    EN_103_num = log_negativity(pt2(rho_103))
    _, l1_103 = exact_ppt_eigs_2q(phi_t, g1_m, g2_m, c_m)
    EN_103_ana = max(0.0, float(np.log2(1.0 - 2.0 * min(0.0, l1_103))))
    assert abs(EN_103_num - EN_103_ana) < 1e-15
    print(f"[PASS] Bulling et al. (2604.22593) App. D.2.2 Eqs. (103)-(105) verification:")
    print(f"       Eq. (105) (symmetric r=1, Gamma_D=0): exact match E_N = {EN_eq105_bulling:.8f}")
    print(f"       Eq. (104) (asymmetric r=1, g1=0.3, g2=0.5, phi=0.8): exact/fixed = {EN_exact:.8f}, printed typo = {EN_eq104_typo:.8f}")
    print(f"       Eq. (103) (multi-source effective r={c_m/(2*np.sqrt(g1_m*g2_m)):.4f}): closed-form E_N = {EN_103_ana:.8f} (err={abs(EN_103_num-EN_103_ana):.1e})")

    # 1.4 Cross-check Toros et al. (2007.15029, Sec. III Eqs. 53-57) + nonzero local dephasing ceiling
    phi_toros = 0.015
    _, l_toros_g1 = exact_ppt_eigs_2q(phi_toros, 0.5 * 1.0, 0.5 * 1.0, 1.0)
    assert l_toros_g1 < 0.0
    gR_toros_gD1e3 = np.arcsinh(np.sin(0.5 * phi_toros) ** 2 / np.sinh(1e-3)) - 1e-3
    print(f"[PASS] Toros et al. (2007.15029, Sec. III Eqs. 53-57, Phi_eff=0.015 rad, r=+1):")
    print(f"       At Gamma_D=0, Gamma_n=1.0: lmin = {l_toros_g1:+.3e} < 0 (consistent with their Sec. III remark; fixed W_1 fails near 0.015);")
    print(f"       Adding local dephasing Gamma_D=1e-3 imposes a finite unmonitored ensemble-averaged PPT ceiling Gamma_n_max = {gR_toros_gD1e3:.4f}")

    # 1.5 Exact benchmarks for Bose et al. (2610.07422) & Schut-Mazumdar (2502.12474)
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

    print("\n2-qubit unmonitored ensemble-averaged RAN ceiling (no shot-by-shot noise record/correction; Linear benchmark phi_ent = 0.210964 rad):")
    print(f"  {'Gamma_D':>9s} | {'G_R_max(r=0)':>12s} {'S_aa^1/2(r=0)':>14s} | {'G_R_max(r=1)':>12s} {'S_aa^1/2(r=1)':>14s} | {'Gain G_R':>9s}")
    for gD in [0.0, 1e-6, 1e-4, 1e-3, 1e-2, 5e-2]:
        gR_r0 = max(0.0, 2.0 * (np.arcsinh(abs(np.sin(0.5 * phi_lin))) - gD))
        if gD == 0.0:
            gR_r1 = np.inf
        else:
            val = np.sin(0.5 * phi_lin) ** 2 / np.sinh(gD)
            gR_r1 = max(0.0, np.arcsinh(val) - gD)
            _, l_chk = exact_ppt_eigs_2q(phi_lin, gD + 0.5 * gR_r1, gD + 0.5 * gR_r1, gR_r1)
            assert abs(l_chk) < 1e-13
        s0 = pref_Saa * np.sqrt(gR_r0)
        s1 = pref_Saa * np.sqrt(gR_r1) if np.isfinite(gR_r1) else np.inf
        gain = gR_r1 / gR_r0 if gR_r0 > 0 else np.inf
        print(f"  {gD:9.1e} | {gR_r0:12.4f} {s0:14.3e} | {gR_r1:12.4f} {s1:14.3e} | {gain:8.2f}x")

    gR_pi_1e6 = np.arcsinh(1.0 / np.sinh(1e-6)) - 1e-6
    print(f"  Max-phase unmonitored ensemble-averaged bound (phi=pi, Gamma_D=1e-6, r=1): Gamma_R_max = {gR_pi_1e6:.4f}, S_aa^1/2 = {pref_Saa*np.sqrt(gR_pi_1e6):.3e} m s^-2/sqrt(Hz)")

    # 1.6 Fixed Chevalier witness W_1 vs optimal adaptive witness W_opt (r=+1, gD=1e-3, phi_lin)
    print("\nFixed Chevalier W_1 vs Adaptive Optimal W_opt (unmonitored ensemble average, phi_lin=0.210964 rad, Gamma_D=1e-3, r=+1):")
    W1_fixed = 0.25 * (np.kron(I2, I2) - np.kron(X, X) - np.kron(Z, Y) - np.kron(Y, Z))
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

    # 1.7 3-qubit unentangled product state (Schut et al. 2110.14695 / 2502.12474) under r=+1
    print("\nComparison with 3-qubit unentangled product state (unmonitored ensemble average, Schut et al. 2110.14695, d_min=35 um, dx=10 um, tau=1 s, r=+1):")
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
        print(f"  Gamma_D={gD:.0e}: 2-qubit par G_R_max(r=1)={gR_2q_par:.4f} (S_aa^1/2={pref_Saa*np.sqrt(gR_2q_par):.3e}) | 3-qubit product G_R_max(r=1)={gR_3q_par:.4f}")

    # 1.8 Scope of the logarithmic ceiling: bypass via shot-by-shot classical noise recording &
    #     local phase rotations (Toros et al. arXiv:2007.15029, Sec. III & Sec. V footnote)
    print("\n1.8 Scope verification: shot-by-shot classical noise record + local rotation bypass (Toros et al. 2007.15029 Sec. III):")
    gD_rec = 1.0e-3
    gR_large = 1.0e4  # >> unmonitored ceiling 3.0998 on linear benchmark (phi_lin = 0.210964 rad)
    rho_clean = build_rho_2q(phi_lin, gD_rec, gD_rec, 0.0)
    _, l1_clean = exact_ppt_eigs_2q(phi_lin, gD_rec, gD_rec, 0.0)
    EN_clean = log_negativity(pt2(rho_clean))

    # Unmonitored ensemble average at Gamma_R = 1e4, r=+1, Gamma_D = 1e-3 -> strictly separable (E_N = 0)
    rho_unmon = build_rho_2q(phi_lin, gD_rec + 0.5 * gR_large, gD_rec + 0.5 * gR_large, gR_large)
    assert log_negativity(pt2(rho_unmon)) == 0.0

    def local_z_rot(theta):
        return np.diag([np.exp(0.5j * theta), np.exp(-0.5j * theta)])

    # Check equivalence of active local undo U(-theta_hat) and post-analysis equatorial readout rotation:
    th_check = 0.73
    U_undo = local_z_rot(-th_check)
    X_rot = np.cos(th_check) * X - np.sin(th_check) * Y
    Y_rot = np.sin(th_check) * X + np.cos(th_check) * Y
    assert np.allclose(U_undo.conj().T @ X @ U_undo, X_rot, atol=1e-15)
    assert np.allclose(U_undo.conj().T @ Y @ U_undo, Y_rot, atol=1e-15)

    # Ideal shot-by-shot classical record (kappa = 1, theta_hat_k = delta_theta_k):
    # Average over 2000 random Gaussian realizations at Gamma_R = 1e4, r = +1
    thetas_mc = rng.normal(0.0, np.sqrt(gR_large), size=2000)
    rho_ideal_avg = np.zeros((4, 4), dtype=complex)
    for dth in thetas_mc:
        U_noise = np.kron(local_z_rot(dth), local_z_rot(dth))
        rho_shot = U_noise @ rho_clean @ U_noise.conj().T
        U_corr = np.kron(local_z_rot(-dth), local_z_rot(-dth))
        rho_ideal_avg += U_corr @ rho_shot @ U_corr.conj().T
    rho_ideal_avg /= len(thetas_mc)
    err_ideal = float(np.max(np.abs(rho_ideal_avg - rho_clean)))
    assert err_ideal < 1e-12, f"err_ideal={err_ideal}"
    assert abs(log_negativity(pt2(rho_ideal_avg)) - EN_clean) < 1e-12
    print(f"  [PASS] Linear benchmark (phi={phi_lin:.6f} rad, Gamma_D=1e-3, r=+1) at Gamma_R={gR_large:.0e}:")
    print(f"         Unmonitored ensemble average: E_N = 0.00000 (separable above ceiling Gamma_R_max = 3.0998)")
    print(f"         Ideal shot-by-shot classical record + local Z-rotation (2000 realizations): max|drho| = {err_ideal:.1e},")
    print(f"         restores exact Gamma_R=0 state (lmin = {l1_clean:+.6f}, E_N = {EN_clean:.5f}), bypassing the ceiling.")

    # Partial classical record with residual variance fraction eps_track^2 = 1 - kappa^2:
    # Exact trapezoidal quadrature over residual phase error e = sig_e * z, z ~ N(0, 1)
    z_q = np.linspace(-10.0, 10.0, 4001)
    dz_q = z_q[1] - z_q[0]
    w_q = (np.exp(-0.5 * z_q**2) / np.sqrt(2.0 * np.pi)) * dz_q
    print(f"  Partial classical record (Gamma_R = {gR_large:.0e}, correlated residual e_1 = e_2 ~ N(0, (1-kappa^2)*Gamma_R)):")
    print(f"    {'eps_track^2':>11s} | {'G_R_resid':>9s} | {'lmin(quad)':>12s} {'E_N(quad)':>10s} | {'max|drho-Thm1|':>14s}")
    for eps2 in [1.0e-2, 1.0e-3, 3.0e-4, 1.0e-4, 1.0e-5, 0.0]:
        gR_res = eps2 * gR_large
        sig_e = np.sqrt(gR_res)
        e_vals = sig_e * z_q
        phases_e = np.stack([np.exp(0.5j * e_vals), np.exp(-0.5j * e_vals)], axis=1)  # (N, 2)
        diag_U = (phases_e[:, :, None] * phases_e[:, None, :]).reshape(-1, 4)        # (N, 4)
        # E[U_e rho_clean U_e^dag] = rho_clean * E[diag_U_i conj(diag_U_j)]
        factor_mat = np.einsum("n,ni,nj->ij", w_q, diag_U, diag_U.conj())
        rho_quad = rho_clean * factor_mat
        rho_thm1 = build_rho_2q(phi_lin, gD_rec + 0.5 * gR_res, gD_rec + 0.5 * gR_res, gR_res)
        err_quad = float(np.max(np.abs(rho_quad - rho_thm1)))
        assert err_quad < 1e-13, f"err_quad={err_quad} at eps2={eps2}"
        pt_q = pt2(rho_quad)
        l_q = float(np.min(np.linalg.eigvalsh(pt_q)))
        e_q = log_negativity(pt_q)
        l_qd = 0.0 if abs(l_q) < 1e-15 else l_q
        print(f"    {eps2:11.1e} | {gR_res:9.2f} | {l_qd:+12.4e} {e_q:10.5f} | {err_quad:14.2e}")
    eps_track_tt_r1 = pref_Saa * np.sqrt(np.arcsinh(np.sin(0.5 * phi_lin) ** 2 / np.sinh(gD_rec)) - gD_rec) / 1.0e-8
    eps_track_tt_r0 = pref_Saa * np.sqrt(2.0 * (np.arcsinh(abs(np.sin(0.5 * phi_lin))) - gD_rec)) / 1.0e-8
    print(f"  At tabletop S_aa^1/2 = 1e-8 m s^-2/sqrt(Hz) (Gamma_D=1e-3), shot-by-shot classical feed-forward requires")
    print(f"  residual unmeasured ASD <= {eps_track_tt_r1*1e-8:.3e} m s^-2/sqrt(Hz) (eps_track <= {eps_track_tt_r1:.3e}, correlated residual)")
    print(f"  or <= {eps_track_tt_r0*1e-8:.3e} m s^-2/sqrt(Hz) (eps_track <= {eps_track_tt_r0:.3e}, uncorrelated residual).")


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

    def build_13_settings_adaptive(phi_ent, gD_eff, G_res, r_res=1.0):
        """
        Adaptive 13-setting local-Pauli witness inside the logical DFS saturating
        the full correlated-mismatch (|r_res| > 0) PPT eigenvalue.
        """
        g = gD_eff + 0.5 * G_res
        c = r_res * G_res
        s_phi = 1.0 if np.sin(0.5 * phi_ent) > 0 else -1.0
        _, cos_th, sin_th, _, _ = W_opt_2q_analytic(abs(phi_ent), g, g, c)
        W_opt_dfs = 0.25 * (
            np.kron(IL, IL)
            - np.kron(XL, XL)
            + cos_th * (np.kron(ZL, ZL) - np.kron(YL, YL))
            - sin_th * s_phi * (np.kron(ZL, YL) + np.kron(YL, ZL))
        )
        return W_opt_dfs, cos_th, sin_th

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

    def evolve_4q_mismatch(rhoA, rhoB, phases, gD, Gamma_R, deta_A, deta_B, r_res=1.0):
        """
        Exact 16x16 evolution with intra-pair magnetic-gradient mismatch
        deta_A = (eta_A1 - eta_A2)/eta, deta_B = (eta_B1 - eta_B2)/eta,
        and inter-side residual correlation r_res in [-1, 1].
        """
        rho0 = np.kron(rhoA, rhoB)
        spins = np.array([[0.5 if ((idx >> (3 - k)) & 1) == 0 else -0.5 for k in range(4)] for idx in range(16)])
        cA = np.array([1.0 + 0.5 * deta_A, 1.0 - 0.5 * deta_A, 0.0, 0.0])
        cB = np.array([0.0, 0.0, 1.0 + 0.5 * deta_B, 1.0 - 0.5 * deta_B])
        rho = np.zeros((16, 16), dtype=complex)
        for i in range(16):
            for j in range(16):
                ds = spins[i] - spins[j]
                uA = float(np.dot(cA, ds))
                uB = float(np.dot(cB, ds))
                var_ran = Gamma_R * (uA**2 + uB**2 + 2.0 * r_res * uA * uB)
                rho[i, j] = (
                    rho0[i, j]
                    * np.exp(1.0j * (phases[i] - phases[j]))
                    * np.exp(-gD * np.sum(np.abs(ds)) - 0.5 * var_ran)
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

    # 2.1 Benchmark I: m=1e-14 kg, d_min=35 um, dx=10 um, tau=1 s, idealized tabletop RAN
    #     (EXPLICIT ASSUMPTION: exact magnetic-gradient matching delta_eta/eta = 0 and zero differential rotation)
    m = 1.0e-14
    d_min = 35.0e-6
    dx = 10.0e-6
    tau = 1.0
    pref = G * m**2 * tau / HBAR
    phi_11 = 2.0 * pref * (1.0 / d_min - 1.0 / np.sqrt(d_min**2 + dx**2))
    Gamma_R_tabletop = (1.0e-8) ** 2 * m**2 * dx**2 * tau / HBAR**2
    print(f"\nBenchmark I (m=1e-14 kg, d_min=35 um, dx=10 um, tau=1 s): phi_11 = {phi_11:.6f} rad")
    print(f"Idealized tabletop RAN (S_aa^1/2 = 1e-8 m s^-2/sqrt(Hz), assuming exact delta_eta/eta=0 & zero diff. rotation): Gamma_R = {Gamma_R_tabletop:.4e}")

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

    for geom, L_val in [("parallel_z", 100.0e-6), ("parallel_x", 50.0e-6)]:
        phases = build_4q_phases(d_min, [dx] * 4, L_val, [m] * 4, tau, geom=geom)
        p00, p01, p10, p11 = phases[5], phases[6], phases[9], phases[10]
        phi_ent = p01 + p10 - p00 - p11
        aA = 0.5 * (p10 - p01 + p11 - p00)
        aB = 0.5 * (p01 - p10 + p11 - p00)
        s_phi = 1.0 if np.sin(0.5 * phi_ent) > 0 else -1.0
        W_dfs, settings = build_9_settings(s_phi, aA, aB)
        y = abs(np.sin(0.5 * phi_ent))

        print(f"\n  Geometry: {geom} (L = {L_val*1e6:.0f} um, ideal delta_eta/eta=0 & zero diff. rotation), phi_ent = {phi_ent:+.6f} rad ({abs(phi_ent)/phi_11:.4f}x phi_11)")
        for gD in [1e-3, 1e-2]:
            v_min = np.exp(2.0 * gD) * (np.sqrt(1.0 + y**2) - y)
            F_min_W = (1.0 + v_min) / (4.0 - 2.0 * v_min)
            F_min_D = 0.5 * (1.0 + v_min)
            print(f"    gD={gD:.0e}: F_min(Werner)={F_min_W:.4f}, F_min(Dephased)={F_min_D:.4f}")
            for F in [1.00, 0.98, 0.95, 0.90]:
                rho = evolve_4q(werner_local(F), werner_local(F), phases, gD, Gamma_R_tabletop)
                lmin = float(np.min(np.linalg.eigvalsh(pt_B_16(rho))))
                wval, N3 = sample_complexity_DFS(rho, settings, z_score=3.0)
                p_in = (2.0 * F + 1.0) / 3.0
                v = (4.0 * F - 1.0) / (2.0 * F + 1.0)
                aL = v * np.exp(-2.0 * gD)
                w_ana = (p_in**2) * 0.25 * (1.0 - aL**2 - 2.0 * aL * y)
                assert abs(wval - w_ana) < 1e-13, f"Mismatch: {wval} vs {w_ana}"
                assert abs(lmin - wval) < 1e-13, f"W_DFS did not saturate PPT: {lmin} vs {wval}"
                print(f"      F={F:.2f} (Werner, ideal Gamma_R=9e13, deta=0, rot=0): lmin=<W_DFS>={wval:+.6f}, N_3sigma={N3:7.1f}")
                if abs(F - 0.95) < 1e-9:
                    rho_d = evolve_4q(dephased_local(F), dephased_local(F), phases, gD, Gamma_R_tabletop)
                    wd, _ = sample_complexity_DFS(rho_d, settings, z_score=3.0)
                    aLd = (2.0 * F - 1.0) * np.exp(-2.0 * gD)
                    wd_ana = 0.25 * (1.0 - aLd**2 - 2.0 * aLd * y)
                    assert abs(wd - wd_ana) < 1e-13

    # 2.2 Benchmark II (fast 10 Hz protocol, Rizaldy et al. 2609.10697: m=1e-13 kg, tau=0.1 s, d_min=35 um, dx=10 um)
    #     EXPLICIT ASSUMPTION: exact magnetic-gradient matching delta_eta/eta = 0 and zero differential rotation
    m_fast, tau_fast = 1.0e-13, 0.1
    phases_fast = build_4q_phases(d_min, [dx] * 4, 100.0e-6, [m_fast] * 4, tau_fast, geom="parallel_z")
    phi_fast = phases_fast[6] + phases_fast[9] - phases_fast[5] - phases_fast[10]
    Gamma_R_fast_tt = (1.0e-8) ** 2 * m_fast**2 * dx**2 * tau_fast / HBAR**2
    rho_fast = evolve_4q(werner_local(0.98), werner_local(0.98), phases_fast, 0.01, Gamma_R_fast_tt)
    _, settings_fast = build_9_settings(-1.0)
    w_fast, N_fast = sample_complexity_DFS(rho_fast, settings_fast, z_score=3.0)
    assert abs(w_fast - float(np.min(np.linalg.eigvalsh(pt_B_16(rho_fast))))) < 1e-13
    print(f"\nBenchmark II (10 Hz fast protocol, m=1e-13 kg, tau=0.1 s, gD=0.1 Hz -> Gamma_D=0.01, F=0.98,")
    print(f"  idealized tabletop RAN Gamma_R={Gamma_R_fast_tt:.2e}, assuming exact delta_eta/eta=0 & zero diff. rotation):")
    print(f"  Parallel-z (Lz=100 um): phi_ent = {phi_fast:+.6f} rad, <W_DFS> = {w_fast:+.6f}, N_3sigma = {N_fast:.1f}")

    # 2.3 Exact nanodiamond mass-mismatch immunity (up to 25% spread, assuming matched gradients delta_eta/eta=0)
    masses_mm = np.array([1.00, 1.20, 0.95, 1.15]) * 1.0e-14
    dxs_mm = (m / masses_mm) * dx  # exact SG invariance m_k * dx_k = const when eta_k = eta
    couplings_mm = (masses_mm * dxs_mm) / (m * dx)
    assert np.allclose(couplings_mm, 1.0)
    phases_mm = build_4q_phases(d_min, dxs_mm, 100.0e-6, masses_mm, tau, geom="parallel_z")
    phi_mm = phases_mm[6] + phases_mm[9] - phases_mm[5] - phases_mm[10]
    rho_mm_zero = evolve_4q(werner_local(1.0), werner_local(1.0), phases_mm, 1e-3, 0.0, couplings_mm)
    rho_mm_tt = evolve_4q(werner_local(1.0), werner_local(1.0), phases_mm, 1e-3, Gamma_R_tabletop, couplings_mm)
    l_mm_zero = float(np.min(np.linalg.eigvalsh(pt_B_16(rho_mm_zero))))
    l_mm_tt = float(np.min(np.linalg.eigvalsh(pt_B_16(rho_mm_tt))))
    assert abs(l_mm_zero - l_mm_tt) < 1e-15
    print(f"\n[PASS] Exact SG mass-mismatch immunity (masses = [1.00, 1.20, 0.95, 1.15] x 1e-14 kg, delta_eta/eta=0):")
    print(f"       phi_ent = {phi_mm:+.6f} rad, lmin(RAN=0) = {l_mm_zero:+.6e}, lmin(RAN=9e13) = {l_mm_tt:+.6e}, diff = {abs(l_mm_zero-l_mm_tt):.2e}")

    # 2.4 Exact Gradient-Mismatch Cutoffs, Entanglement Survival Curves at 10^-8 m s^-2/sqrt(Hz),
    #     and Compatible Max S_aa^1/2 vs Realistic Gradient Matching
    print("\n" + "-" * 78)
    print("2.4 EXACT GRADIENT-MISMATCH TOLERANCES & SURVIVAL AT S_aa^1/2 = 1e-8 m s^-2/sqrt(Hz)")
    print("-" * 78)
    phases_z100 = build_4q_phases(d_min, [dx] * 4, 100.0e-6, [m] * 4, tau, geom="parallel_z")
    phi_z_100 = phases_z100[6] + phases_z100[9] - phases_z100[5] - phases_z100[10]
    pref_Saa = HBAR / (m * dx * np.sqrt(tau))
    pref_Saa_fast = HBAR / (m_fast * dx * np.sqrt(tau_fast))

    def mismatch_thresholds(phi_val, gD_phys, F_w, Gamma_R_target):
        v = (4.0 * F_w - 1.0) / (2.0 * F_w + 1.0)
        gD_eff = 2.0 * gD_phys - np.log(v)
        y = abs(np.sin(0.5 * phi_val))
        G_r0 = max(0.0, 2.0 * (np.arcsinh(y) - gD_eff))
        G_r1 = max(0.0, np.arcsinh(y**2 / np.sinh(gD_eff)) - gD_eff)
        # Fixed 9-setting witness W_DFS cutoff under correlated r_res = +1:
        f_fix = lambda gR: 1.0 - np.exp(-2.0 * gD_eff) * 0.5 * (1.0 + np.exp(-2.0 * gR)) - 2.0 * np.exp(-gD_eff - 0.5 * gR) * y
        G_fix_r1 = brentq(f_fix, 0.0, 20.0) if f_fix(0.0) < 0 else 0.0
        return (
            gD_eff,
            G_r0, np.sqrt(G_r0 / Gamma_R_target),
            G_r1, np.sqrt(G_r1 / Gamma_R_target),
            G_fix_r1, np.sqrt(G_fix_r1 / Gamma_R_target),
        )

    configs_mm = [
        ("Bench I (1 Hz, gD=1e-3, F=1.00)", phases_z100, phi_z_100, 1e-3, 1.00, Gamma_R_tabletop, pref_Saa),
        ("Bench I (1 Hz, gD=1e-2, F=0.98, N3s=1650 pt)", phases_z100, phi_z_100, 1e-2, 0.98, Gamma_R_tabletop, pref_Saa),
        ("Bench II (10 Hz, gD=1e-2, F=0.98)", phases_fast, phi_fast, 1e-2, 0.98, Gamma_R_fast_tt, pref_Saa_fast),
    ]
    for label, ph_vec, phi_val, gD_v, F_v, GR_tt, pSaa in configs_mm:
        gDe, G0, d0, G1, d1, Gfix, dfix = mismatch_thresholds(phi_val, gD_v, F_v, GR_tt)
        print(f"\n  [{label}] (gD_eff = {gDe:.5f}, Gamma_R(1e-8) = {GR_tt:.2e}):")
        print(f"    At S_aa^1/2 = 1e-8 m s^-2/sqrt(Hz):")
        print(f"      Uncorrelated mismatch (r_res=0):  G_res_max = {G0:.4f} -> delta_eta/eta <= {d0:.3e}")
        print(f"      Correlated mismatch (|r_res|=1):  G_res_max = {G1:.4f} -> delta_eta/eta <= {d1:.3e} (adaptive PPT)")
        print(f"      Correlated mismatch (fixed W_DFS):G_res_max = {Gfix:.4f} -> delta_eta/eta <= {dfix:.3e}")
        # Full 16x16 boundary verification (0.99x vs 1.01x):
        for r_val, d_cut in [(0.0, d0), (1.0, d1)]:
            rho_in = evolve_4q_mismatch(werner_local(F_v), werner_local(F_v), ph_vec, gD_v, GR_tt, 0.99 * d_cut, 0.99 * d_cut, r_res=r_val)
            rho_out = evolve_4q_mismatch(werner_local(F_v), werner_local(F_v), ph_vec, gD_v, GR_tt, 1.01 * d_cut, 1.01 * d_cut, r_res=r_val)
            l_in = float(np.min(np.linalg.eigvalsh(pt_B_16(rho_in))))
            l_out = float(np.min(np.linalg.eigvalsh(pt_B_16(rho_out))))
            assert l_in < -1e-6, f"Expected entangled at 0.99x cutoff for {label}, r={r_val}: {l_in}"
            assert l_out >= -1e-14, f"Expected separable at 1.01x cutoff for {label}, r={r_val}: {l_out}"
            assert log_negativity(pt_B_16(rho_out)) == 0.0
        # Verify adaptive 13-setting witness W_DFS_opt saturates 16x16 PPT under correlated mismatch at 0.8 * d1:
        d_test = 0.8 * d1
        rho_corr_80 = evolve_4q_mismatch(werner_local(F_v), werner_local(F_v), ph_vec, gD_v, GR_tt, d_test, d_test, r_res=1.0)
        W_adapt, cos_th_a, _ = build_13_settings_adaptive(phi_val, gDe, (d_test**2) * GR_tt, r_res=1.0)
        assert np.min(np.linalg.eigvalsh(pt_B_16(W_adapt))) >= -1e-14
        w_adapt_val = float(np.real(np.trace(W_adapt @ rho_corr_80)))
        l_corr_80 = float(np.min(np.linalg.eigvalsh(pt_B_16(rho_corr_80))))
        assert abs(w_adapt_val - l_corr_80) < 1e-13
        # Assert ZERO entanglement at 1e-8 m s^-2/sqrt(Hz) for delta_eta/eta in {1e-4, 1e-5, 1e-6}:
        for d_bad in [1e-4, 1e-5, 1e-6]:
            for r_val in [0.0, 1.0]:
                rho_bad = evolve_4q_mismatch(werner_local(F_v), werner_local(F_v), ph_vec, gD_v, GR_tt, d_bad, d_bad, r_res=r_val)
                assert log_negativity(pt_B_16(rho_bad)) == 0.0
        print(f"    [PASS] 16x16 verified: 0.99x/1.01x cutoffs exact, 13-setting adaptive W_DFS_opt saturates PPT (err<1e-13),")
        print(f"           and delta_eta/eta in {{1e-4, 1e-5, 1e-6}} leaves ZERO entanglement (E_N = 0) at 1e-8 m s^-2/sqrt(Hz).")
        print(f"    Compatible max S_aa^1/2 [m s^-2/sqrt(Hz)] vs delta_eta/eta:")
        for deta_r in [1e-4, 1e-5, 1e-6, 1e-7, 1e-8]:
            s_r0 = pSaa * np.sqrt(G0) / deta_r
            s_r1 = pSaa * np.sqrt(G1) / deta_r
            print(f"      delta_eta/eta = {deta_r:.0e}: S_aa^1/2(r=0) <= {s_r0:.3e} | S_aa^1/2(|r|=1) <= {s_r1:.3e}")

    # Full quantitative entanglement-survival sweep vs delta_eta/eta at S_aa^1/2 = 1e-8 (Bench I, gD=1e-3, F=1.00)
    print("\n  Exact 16x16 entanglement survival vs delta_eta/eta at S_aa^1/2 = 1e-8 m s^-2/sqrt(Hz) (Bench I, gD=1e-3, F=1.00):")
    print(f"    {'deta/eta':>9s} | {'lmin(r=0)':>12s} {'E_N(r=0)':>10s} | {'lmin(|r|=1)':>12s} {'E_N(|r|=1)':>10s}")
    for deta_sw in [1e-4, 1e-5, 1e-6, 2e-7, 1e-7, 5e-8, 2e-8, 1e-8, 0.0]:
        r0_m = evolve_4q_mismatch(werner_local(1.0), werner_local(1.0), phases_z100, 1e-3, Gamma_R_tabletop, deta_sw, deta_sw, r_res=0.0)
        r1_m = evolve_4q_mismatch(werner_local(1.0), werner_local(1.0), phases_z100, 1e-3, Gamma_R_tabletop, deta_sw, deta_sw, r_res=1.0)
        pt0, pt1 = pt_B_16(r0_m), pt_B_16(r1_m)
        l0, e0 = float(np.min(np.linalg.eigvalsh(pt0))), log_negativity(pt0)
        l1, e1 = float(np.min(np.linalg.eigvalsh(pt1))), log_negativity(pt1)
        l0_d = 0.0 if abs(l0) < 1e-15 else l0
        l1_d = 0.0 if abs(l1) < 1e-15 else l1
        print(f"    {deta_sw:9.1e} | {l0_d:+12.4e} {e0:10.5f} | {l1_d:+12.4e} {e1:10.5f}")

    # Harmonic-trap vs free-fall gradient-mismatch sensitivity check (Moorthy et al. 2602.21288, Sec. II Eqs. 4, 8-9):
    # In free-fall SG, m_k*dx_k(t) propto eta_k linearly -> exact unit prefactor kappa_ff = 1.
    # In a diamagnetic harmonic trap (tau = 2*pi/omega_0, omega_0 = sqrt(-chi_rho/mu_0)*eta_k),
    # m_k*dx_k(t) = -(2*hbar*gamma_e*mu_0/(chi_rho*eta_k))*(1 - cos(omega_0*t)) depends on eta_k
    # in both amplitude 1/eta_k and frequency omega_0(eta_k), plus non-closing boundary momentum term
    # [m*(xdot_R - xdot_L)*delta_x]_0^tau. Verify exact O(delta_eta/eta) prefactors directly!
    u_ht = np.linspace(0.0, 2.0 * np.pi, 20001)
    du_ht = u_ht[1] - u_ht[0]
    K0_ht = -2.0 * (1.0 - np.cos(u_ht))
    K_tot_p_ht = 2.0 * (1.0 - np.cos(u_ht)) + 2.0 * (2.0 * np.pi - u_ht) * np.sin(u_ht)
    var_ratio_ht = float(np.trapezoid(K_tot_p_ht**2, u_ht) / np.trapezoid(K0_ht**2, u_ht))
    var_ratio_ana = 4.0 * np.pi**2 / 9.0 + 11.0 / 6.0
    assert abs(var_ratio_ht - var_ratio_ana) < 1e-10
    kappa_harm = float(np.sqrt(var_ratio_ana))
    dc_ratio_ht = float(np.trapezoid(K_tot_p_ht, u_ht) / np.trapezoid(K0_ht, u_ht))
    assert abs(dc_ratio_ht - (-2.0)) < 1e-7
    # Direct finite-difference verification on exact forced-harmonic-oscillator quantum phase Phi_QM(eta)
    rng_ht = np.random.default_rng(260221288)
    a_test_ht = sum(rng_ht.normal() * np.cos(0.37 * k * u_ht + rng_ht.uniform(0.0, 2.0 * np.pi)) for k in range(1, 12))
    def phi_qm_harm(eta_v, a_v):
        c_u = np.cos(eta_v * u_ht) * a_v
        s_u = np.sin(eta_v * u_ht) * a_v
        Ic = np.concatenate([[0.0], np.cumsum(0.5 * (c_u[:-1] + c_u[1:]) * du_ht)])
        Is = np.concatenate([[0.0], np.cumsum(0.5 * (s_u[:-1] + s_u[1:]) * du_ht)])
        xa = (np.sin(eta_v * u_ht) * Ic - np.cos(eta_v * u_ht) * Is) / eta_v
        xdota = np.cos(eta_v * u_ht) * Ic + np.sin(eta_v * u_ht) * Is
        xR0, xL0 = -(1.0 / eta_v) * (1.0 - np.cos(eta_v * u_ht)), +(1.0 / eta_v) * (1.0 - np.cos(eta_v * u_ht))
        vR0, vL0 = -np.sin(eta_v * u_ht), +np.sin(eta_v * u_ht)
        xR, xL, vR, vL = xR0 + xa, xL0 + xa, vR0 + xdota, vL0 + xdota
        LR = 0.5 * vR**2 - 0.5 * eta_v**2 * xR**2 - eta_v * xR + a_v * xR
        LL = 0.5 * vL**2 - 0.5 * eta_v**2 * xL**2 + eta_v * xL + a_v * xL
        S_diff = float(np.trapezoid(LR - LL, u_ht))
        return S_diff - 0.5 * (xR[-1] - xL[-1]) * (vR[-1] + vL[-1])
    d_fd = 1.0e-5
    dphi_ht_fd = (phi_qm_harm(1.0 + d_fd, a_test_ht) - phi_qm_harm(1.0 - d_fd, a_test_ht)) / (2.0 * d_fd)
    dphi_ht_ker = float(np.trapezoid(K_tot_p_ht * a_test_ht, u_ht))
    assert abs(dphi_ht_fd - dphi_ht_ker) / abs(dphi_ht_fd) < 1e-6
    print(f"\n  [PASS] Harmonic-trap (2602.21288, tau=2*pi/w0) vs free-fall gradient-mismatch scaling:")
    print(f"         Free-fall SG: kappa_ff = 1.0000 (exact); Harmonic-trap SG (white RAN): kappa_harm = sqrt(4*pi^2/9 + 11/6) = {kappa_harm:.4f} (var {var_ratio_ana:.4f}x),")
    print(f"         Harmonic-trap DC/tilt factor = {dc_ratio_ht:+.6f} (exact FD/kernel rel err = {abs(dphi_ht_fd-dphi_ht_ker)/abs(dphi_ht_fd):.2e}); O(delta_eta/eta) intact.")

    # 2.5 Intra-side (A1-A2) EM/Casimir/dipole/gravity comparison: Parallel-z vs Parallel-x (Elahi et al. 2411.02325)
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

    # 2.6 Seismic wavelength, rotational acceleration (differential vs rigid-body), and optimal Lz*
    gD = 1.0e-3
    G_res_max = 2.0 * (np.arcsinh(abs(np.sin(0.5 * phi_z_100))) - 2.0 * gD)
    G_res_max_r1 = np.arcsinh(np.sin(0.5 * phi_z_100) ** 2 / np.sinh(2.0 * gD)) - 2.0 * gD
    G_11_r0 = 2.0 * (np.arcsinh(abs(np.sin(0.5 * phi_11))) - gD)
    G_11_r1 = np.arcsinh(np.sin(0.5 * phi_11) ** 2 / np.sinh(gD)) - gD
    print(f"\nSeismic & Rotational Residual Budgets (Parallel-z, Lz=100 um, gD=1e-3, F=1.00):")
    print(f"  2-mass parallel unmonitored ceiling: r=0 -> S_aa^1/2 <= {pref_Saa*np.sqrt(G_11_r0):.3e} | r=1 -> {pref_Saa*np.sqrt(G_11_r1):.3e} m s^-2/sqrt(Hz)")
    print(f"  Differential twist about y (r_rot=0):  S_{{ddot alpha_y}}^1/2 <= {pref_Saa*np.sqrt(G_res_max)/100e-6:.3e} rad s^-2/sqrt(Hz)")
    print(f"  Rigid-body chip rotation (r_rot=+1):   S_{{ddot alpha_y}}^1/2 <= {pref_Saa*np.sqrt(G_res_max_r1)/100e-6:.3e} rad s^-2/sqrt(Hz)")
    print(f"  Seismic (bedrock c_s=3000 m/s, f=1 Hz, Lz=100 um): 2*pi*f*Lz/c_s = {2*np.pi*1.0*100e-6/3000:.2e} -> S_aa^1/2 <= {pref_Saa*np.sqrt(G_res_max)/(2*np.pi*100e-6/3000):.2e} m s^-2/sqrt(Hz)")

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

    # 2.7 Bulling et al. (2604.22593) Table I shield-tilt & vibrating-shield mode verification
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
        aL_crit = 1.0 / np.sqrt(1.0 + (C2 * dth_dfs**2) ** 2)
        lmin_crit = 0.25 * (1.0 - aL_crit**2 - 2.0 * aL_crit * y22)
        assert abs(lmin_crit) < 1e-13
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

    # Vibrating circular shield modes (1,1) -> (1,2) (Bulling et al. 2604.22593, App. D.4 Eq. 118):
    # Distinguish coherent shield-mediated entanglement / static variance (~ 1/(m_eff*omega^2) ~ r~^-4),
    # T=0 vacuum dynamical dephasing envelope (~ 1/(m_eff*omega^3) ~ r~^-6), and high-T dynamical
    # thermal dephasing envelope (~ 1/(m_eff*omega^4) ~ r~^-8 for omega_{1,1}*t >> 1).
    def char_eq(r, l):
        return jv(l, r) * iv(l + 1, r) + iv(l, r) * jv(l + 1, r)

    r11 = brentq(char_eq, 4.0, 5.5, args=(1,))
    r12 = brentq(char_eq, 5.5, 6.5, args=(2,))
    u = np.linspace(0.0, 1.0, 20001)
    meff_r = {}
    var_r4 = {}
    for l, rt in [(1, r11), (2, r12)]:
        rat = jv(l, rt) / iv(l, rt)
        R_u = jv(l, rt * u) - rat * iv(l, rt * u)
        meff_r[l] = float(np.trapezoid(u * R_u**2, u))
        c_lead = ((rt / 2.0) ** l / math.factorial(l)) * (1.0 - rat)
        if l == 1:
            var_r4[l] = (2.0 * c_lead * (dx_b / rs_b)) ** 2 / (meff_r[l] * rt**4)
        else:
            var_r4[l] = (4.0 * c_lead * (dx_b * Lz_b / rs_b**2)) ** 2 / (meff_r[l] * rt**4)
    supp_coh_stat = var_r4[1] / var_r4[2]
    supp_vac_dyn = supp_coh_stat * (r12 / r11) ** 2
    supp_th_dyn = supp_coh_stat * (r12 / r11) ** 4
    # Direct exact finite-r Bessel coordinate verification (no Taylor expansion):
    R_fn = lambda l, rt, rr: jv(l, rt * rr) - (jv(l, rt) / iv(l, rt)) * iv(l, rt * rr)
    du11_ex = abs(R_fn(1, r11, dx_b / rs_b) * (np.cos(0.0) - np.cos(np.pi)))
    r_dfs = float(np.hypot(dx_b, 0.5 * Lz_b))
    th_01 = (np.arctan2(-0.5 * Lz_b, +dx_b), np.arctan2(+0.5 * Lz_b, -dx_b))
    th_10 = (np.arctan2(-0.5 * Lz_b, -dx_b), np.arctan2(+0.5 * Lz_b, +dx_b))
    # Verify exact cancellation of (1,1) and (1,2) cos(2*theta) modes in Parallel-z DFS:
    assert abs(R_fn(1, r11, r_dfs / rs_b) * ((np.cos(th_10[0]) + np.cos(th_10[1])) - (np.cos(th_01[0]) + np.cos(th_01[1])))) < 1e-15
    assert abs(R_fn(2, r12, r_dfs / rs_b) * ((np.cos(2 * th_10[0]) + np.cos(2 * th_10[1])) - (np.cos(2 * th_01[0]) + np.cos(2 * th_01[1])))) < 1e-15
    du12_ex = abs(R_fn(2, r12, r_dfs / rs_b) * ((np.sin(2 * th_10[0]) + np.sin(2 * th_10[1])) - (np.sin(2 * th_01[0]) + np.sin(2 * th_01[1]))))
    supp_coh_ex = (du11_ex**2 / (meff_r[1] * r11**4)) / (du12_ex**2 / (meff_r[2] * r12**4))
    supp_th_ex = supp_coh_ex * (r12 / r11) ** 4
    assert abs(supp_coh_ex / supp_coh_stat - 1.0) < 1e-3
    # Verify oscillating regime omega_{1,1}*t > pi on Bulling Table I Cu/Nb shields (App. A.4):
    w11_cu = r11**2 * (ds_b / rs_b**2) * np.sqrt(110e9 / (12.0 * 8960.0 * (1.0 - (1.0 / 3.0) ** 2)))
    w11_nb = r11**2 * (ds_b / rs_b**2) * np.sqrt(105e9 / (12.0 * 8582.0 * (1.0 - 0.40**2)))
    assert w11_cu * t_si > 50.0 and w11_nb * t_pb > np.pi
    assert supp_coh_stat > 900.0 and supp_th_dyn > 2600.0
    print(f"  Vibrating circular shield modes: r~_{{1,1}}={r11:.5f}, r~_{{1,2}}={r12:.5f} (w11*t = {w11_cu*t_si:.1f} Cu/silica, {w11_nb*t_pb:.2f} Nb/Pb > pi)")
    print(f"  Coherent shield-mediated entanglement & static thermal var suppression (r~^-4): {supp_coh_stat:.1f}x (exact Bessel: {supp_coh_ex:.1f}x)")
    print(f"  Dynamical dephasing envelope suppression (Eq. 118, w*t>pi): high-T (r~^-8) = {supp_th_dyn:.1f}x (exact: {supp_th_ex:.1f}x); T=0 (r~^-6) = {supp_vac_dyn:.1f}x")

    # 2.8 Direct independent 4-qubit GKSL Lindblad Master-Equation cross-check (expm & ODE)
    Z_ops = [
        kron_n(Z, I2, I2, I2),
        kron_n(I2, Z, I2, I2),
        kron_n(I2, I2, Z, I2),
        kron_n(I2, I2, I2, Z),
    ]

    def lindblad_superop(phases_vec, gamma_D, gamma_R, couplings):
        H_eff = -np.diag(phases_vec) / tau
        I16 = np.eye(16, dtype=complex)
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

    rho0_w98 = np.kron(werner_local(0.98), werner_local(0.98))
    L_sup_1e4, Lc_sym = lindblad_superop(phases_z100, 1e-2, 1.0e4, np.ones(4))
    P_DFS = np.kron(IL, IL)
    assert np.linalg.norm(Lc_sym @ P_DFS) < 1e-15, "L_corr does not annihilate DFS!"
    rho_expm_1e4 = (expm(L_sup_1e4 * tau) @ rho0_w98.ravel()).reshape(16, 16)
    rho_ana_1e4 = evolve_4q(werner_local(0.98), werner_local(0.98), phases_z100, 1e-2, 1.0e4)
    err_expm_1e4 = float(np.max(np.abs(rho_expm_1e4 - rho_ana_1e4)))
    assert err_expm_1e4 < 1e-13
    assert abs(rho_expm_1e4[0, 15]) < 1e-15
    W_z100, _ = build_9_settings(-1.0)
    w_expm_1e4 = float(np.real(np.trace(W_z100 @ rho_expm_1e4)))
    lmin_expm_1e4 = float(np.min(np.linalg.eigvalsh(pt_B_16(rho_expm_1e4))))
    assert abs(w_expm_1e4 - lmin_expm_1e4) < 1e-13 and w_expm_1e4 < -0.046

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
