#!/usr/bin/env python3
"""
Independent numerical & algebraic verification for PC-000006 (PC-6):
Firewall paradox for an old evaporating black hole.

Verifies to machine precision (using only stdlib, numpy, scipy; no network):
  - Theorem 1: Refutation of the derivation of sector-wise maximality Eq. (4) in
    arXiv:2605.14794 (Kumar 2026) (without disproving Eq. (12) itself):
      * Type I factor + cyclic vector + boundary-generated dynamics (both nontrivial
        U(t) in A and scalar fixed-energy Q in C*I for Eq. (7)) with nontrivial commutant
      * Tomita-Takesaki modular conjugation J M J = M' for cyclic-separating vectors
  - Theorem 2 (2A, 2B & Hawking-Unruh Corollary — conditional lower bounds):
      * Exact zero-commutation operator identity for L_+^dag L_+ + L_-^dag L_-
      * Halmos-dilated non-commuting Toner-CHSH monogamy for arbitrary contractions & mixed states
      * Exact saturation at commuting (8 = 8) and non-commuting C = R (16 = 16) limits
        + adversarial BFGS audit
      * Direct two-basis AMPS commutator lower bound & AM-GM Horodecki threshold corollary
      * Exact verification of Chen-Pan-Hou-Zhang (PRL 88, 040406; arXiv:quant-ph/0103051)
        Eqs. (3), (4), (11), and (16): parity-pseudospin operators (opposite sign for s_z),
        spin-1/2 commutators, and exact identity tanh(2r) = sech(beta*omega/2),
        2*sqrt(1 + tanh^2(2r)) = 2*sqrt(1 + sech^2(beta*omega/2)) under tanh r = exp(-beta*omega/2)
      * Bosonic (truncated Fock N=40) & fermionic Hawking modes compared to Raju
        (arXiv:1809.10154, Eqs. (4)-(5)), plus exact greybody transmission tables
  - Theorem 3 (3A, 3B, 3C — Non-Isometric Codes):
      * 3A: Dimension-free depth-1 Pauli-string no-go & spectral L1-spread bound (strengthening
        AEHPV 2207.06536 Thm 5.1 Eq. (5.11) / App. H Thm H.1 Eq. (H.2)) with nontrivial
        radiation space H_A and joint U(B x A)
      * 3B: Tightened single-site Pauli bound (eliminating log|A| and tightening by 8/sqrt(3))
      * 3C: Exact normalization audit of Antonini et al. (2411.07296) and universal master
        sandwich unifying 2411.07296 with Wang-Xu-Liu (2606.13559, Thm 1 Eq. (13)) F_Choi(V)
  - Theorem 4: Conditional forced remote excitation of fixed horizon diagnostic under
    unitary kick and non-selective measurement:
      * Zero-commutation trials, exact Hawking-mode saturation, and AEHPV non-isometric code
        check (explicitly realizing a non-commuting subalgebra C_0, R_1 in A_{R_early})
"""

import sys
import time
import numpy as np
from scipy.linalg import expm, svdvals
from scipy.optimize import minimize
from scipy.special import comb
from scipy.stats import unitary_group

t0_global = time.perf_counter()
rng = np.random.default_rng(20261228)

I2 = np.eye(2, dtype=complex)
X2 = np.array([[0, 1], [1, 0]], dtype=complex)
Y2 = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z2 = np.array([[1, 0], [0, -1]], dtype=complex)
PAULIS1 = [I2, X2, Y2, Z2]


def rand_unitary(d):
    return unitary_group.rvs(d, random_state=rng)


def rand_herm_contraction(d):
    A = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    H = 0.5 * (A + A.conj().T)
    nrm = np.linalg.norm(H, 2)
    return H / max(nrm, 1.0) * rng.uniform(0.35, 1.0)


def rand_equal_sq_pair(d):
    """Random self-adjoint contractions B0, B1 satisfying B0^2 = B1^2 <= I."""
    U = rand_unitary(d)
    r = int(rng.integers(2, d + 1))
    U1, U2 = rand_unitary(r), rand_unitary(r)
    s = np.array([1.0] * (r // 2) + [-1.0] * (r - r // 2))
    b0_sub = U1 @ np.diag(s) @ U1.conj().T
    b1_sub = U2 @ np.diag(s) @ U2.conj().T
    scale = rng.uniform(0.5, 1.0)
    B0 = np.zeros((d, d), dtype=complex)
    B1 = np.zeros((d, d), dtype=complex)
    B0[:r, :r] = scale * b0_sub
    B1[:r, :r] = scale * b1_sub
    return U @ B0 @ U.conj().T, U @ B1 @ U.conj().T


def all_pauli_strings(n):
    if n == 1:
        return PAULIS1
    prev = all_pauli_strings(n - 1)
    return [np.kron(p, q) for p in PAULIS1 for q in prev]


def weyl_heisenberg_basis(d):
    """Exact orthonormal unitary operator basis {X^p Z^q} on C^d (generalized Pauli group)."""
    omega = np.exp(2j * np.pi / d)
    X = np.roll(np.eye(d, dtype=complex), 1, axis=0)
    Z = np.diag([omega ** k for k in range(d)])
    ops = []
    Xp = np.eye(d, dtype=complex)
    for p in range(d):
        Zq = np.eye(d, dtype=complex)
        for q in range(d):
            ops.append(Xp @ Zq)
            Zq = Zq @ Z
        Xp = Xp @ X
    return ops


# ==============================================================================
# SUITE 1: THEOREM 1 — REFUTATION OF THE EQ. (4) DERIVATION IN arXiv:2605.14794
# ==============================================================================
print("=" * 78)
print("SUITE 1: Theorem 1 — Refutation of Eq. (4) Derivation in arXiv:2605.14794")
print("=" * 78)

for d1, d2 in [(2, 2), (3, 2), (4, 3)]:
    # H = C^{d1} x C^{d2}, A = M_{d1}(C) x I_{d2}, A' = I_{d1} x M_{d2}(C)
    # Schmidt-full cyclic vector |Omega> = sum_{j=0}^{d2-1} c_j |j> |j>
    coeffs = np.arange(1, d2 + 1, dtype=float)
    coeffs /= np.linalg.norm(coeffs)
    Omega = np.zeros(d1 * d2, dtype=complex)
    for j in range(d2):
        Omega[j * d2 + j] = coeffs[j]

    # Basis of A = M_{d1}(C) x I_{d2}
    basis_A = []
    for a in range(d1):
        for b in range(d1):
            E = np.zeros((d1, d1), dtype=complex)
            E[a, b] = 1.0
            basis_A.append(np.kron(E, np.eye(d2, dtype=complex)))

    # 1. Verify cyclicity: span{A |Omega>} = C^{d1*d2}
    orbit = np.column_stack([M @ Omega for M in basis_A])
    rank_orbit = np.linalg.matrix_rank(orbit, tol=1e-12)
    assert rank_orbit == d1 * d2, f"Not cyclic: {rank_orbit} != {d1*d2}"

    # 2. Verify boundary-generated dynamics H = H1 x I_{d2} in A (and fixed-energy scalar Q = E0 * I)
    #    both commute with all X in A' (Kumar Eq. (7))
    H1 = rand_herm_contraction(d1)
    H = np.kron(H1, np.eye(d2, dtype=complex))
    U_t = expm(-1j * 0.73 * H)
    Q_fixed = 1.25 * np.eye(d1 * d2, dtype=complex)
    basis_Ap = []
    for a in range(d2):
        for b in range(d2):
            E = np.zeros((d2, d2), dtype=complex)
            E[a, b] = 1.0
            X = np.kron(np.eye(d1, dtype=complex), E)
            basis_Ap.append(X)
            assert np.max(np.abs(X @ H - H @ X)) < 1e-14
            assert np.max(np.abs(X @ U_t - U_t @ X)) < 1e-14
            assert np.max(np.abs(X @ Q_fixed - Q_fixed @ X)) < 1e-14
            # Check X commutes with all generators of A
            for M in basis_A:
                assert np.max(np.abs(X @ M - M @ X)) < 1e-14

    # 3. Verify factor condition: center A cap A' has dimension 1 (C * I)
    mat_A = np.column_stack([M.ravel() for M in basis_A])
    mat_Ap = np.column_stack([X.ravel() for X in basis_Ap])
    rank_union = np.linalg.matrix_rank(np.hstack([mat_A, mat_Ap]), tol=1e-12)
    dim_center = (d1 ** 2) + (d2 ** 2) - rank_union
    assert dim_center == 1, f"Not a factor: dim(Z) = {dim_center}"
    assert len(basis_Ap) == d2 ** 2 > 1

    print(
        f"  [PASS] Type I counterexample (d1={d1}, d2={d2}): "
        f"dim(A|Omega>)={rank_orbit}={d1*d2} (cyclic), dim(center)={dim_center} (factor), "
        f"[A', U(t)]=[A', Q_fixed]=0, yet dim(A')={len(basis_Ap)} > 1."
    )

# Tomita-Takesaki check for cyclic & separating vector |Omega> on M = M_d(C) x I_d
d = 3
p_eigs = np.array([0.6, 0.3, 0.1])
Omega_cs = np.zeros(d * d, dtype=complex)
for j in range(d):
    Omega_cs[j * d + j] = np.sqrt(p_eigs[j])
# Modular operator Delta = rho x rho^{-1}, modular conjugation J(sum c_{ij} |i,j>) = sum c_{ij}^* |j,i>
rho_1 = np.diag(p_eigs)
Delta = np.kron(rho_1, np.diag(1.0 / p_eigs))
# Verify S(A |Omega>) = A^dag |Omega> where S = J Delta^{1/2}
Delta_half = np.kron(np.diag(np.sqrt(p_eigs)), np.diag(1.0 / np.sqrt(p_eigs)))
SWAP_d = np.zeros((d * d, d * d), dtype=complex)
for i in range(d):
    for j in range(d):
        SWAP_d[j * d + i, i * d + j] = 1.0

max_TT_err = 0.0
max_JMJ_err = 0.0
for _ in range(20):
    A1 = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
    M_op = np.kron(A1, np.eye(d, dtype=complex))
    # S M |Omega> = J Delta^{1/2} M |Omega> = SWAP * conj(Delta^{1/2} M |Omega>)
    lhs = SWAP_d @ np.conj(Delta_half @ (M_op @ Omega_cs))
    rhs = M_op.conj().T @ Omega_cs
    max_TT_err = max(max_TT_err, np.linalg.norm(lhs - rhs))
    # J M J(v) = SWAP conj(M SWAP conj(v)) = (SWAP M^* SWAP) v = (I x A1^*) v in M'
    JMJ = SWAP_d @ np.conj(M_op) @ SWAP_d
    expected = np.kron(np.eye(d, dtype=complex), np.conj(A1))
    max_JMJ_err = max(max_JMJ_err, np.max(np.abs(JMJ - expected)))
assert max_TT_err < 1e-14 and max_JMJ_err < 1e-14
print(
    f"  [PASS] Tomita-Takesaki (d={d}, cyclic+separating): "
    f"||S M|Omega> - M^dag|Omega>|| <= {max_TT_err:.2e}, "
    f"||J M J - (I x M^*)|| <= {max_JMJ_err:.2e} => dim(M')={d*d} != 1."
)

# ==============================================================================
# SUITE 2: THEOREM 2 (2A, 2B & HAWKING-UNRUH COROLLARY)
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 2: Theorem 2 — Conditional Non-Commuting Monogamy & Hawking Modes")
print("=" * 78)

# 2.1 Exact zero-commutation operator identity (100 random trials on C^8)
d_nc = 8
max_id_err = 0.0
max_ineq_2A_nc = -1e9
for _ in range(100):
    B0, B1 = rand_equal_sq_pair(d_nc)
    R0, R1 = rand_herm_contraction(d_nc), rand_herm_contraction(d_nc)
    C0, C1 = rand_herm_contraction(d_nc), rand_herm_contraction(d_nc)
    psi = rng.normal(size=d_nc) + 1j * rng.normal(size=d_nc)
    psi /= np.linalg.norm(psi)
    Bp, Bm = B0 + B1, B0 - B1
    K = B0 @ B1 - B1 @ B0

    th = rng.uniform(0, 2 * np.pi)
    c, s = np.cos(th), np.sin(th)
    Z0, Z1 = c * R0 + s * C0, c * R1 + s * C1
    W0, W1 = c * R0 - s * C0, c * R1 - s * C1
    Lp = Bp @ Z0 + Bm @ Z1
    Lm = Bp @ W0 - Bm @ W1
    lhs = Lp.conj().T @ Lp + Lm.conj().T @ Lm
    rhs = (
        2 * c * c * (R0 @ Bp @ Bp @ R0 + R1 @ Bm @ Bm @ R1)
        + 2 * s * s * (C0 @ Bp @ Bp @ C0 + C1 @ Bm @ Bm @ C1)
        - np.sin(2 * th) * (R0 @ K @ C1 - C1 @ K @ R0 + C0 @ K @ R1 - R1 @ K @ C0)
    )
    max_id_err = max(max_id_err, np.max(np.abs(lhs - rhs)))

    B_BR = 0.5 * (B0 @ (R0 + R1) + (R0 + R1) @ B0 + B1 @ (R0 - R1) + (R0 - R1) @ B1)
    B_BC = 0.5 * (B0 @ (C0 + C1) + (C0 + C1) @ B0 + B1 @ (C0 - C1) + (C0 - C1) @ B1)
    vBR = np.real(psi.conj() @ B_BR @ psi)
    vBC = np.real(psi.conj() @ B_BC @ psi)
    S2 = vBR ** 2 + vBC ** 2
    if S2 < 1e-12:
        continue
    co, so = vBR / np.sqrt(S2), vBC / np.sqrt(S2)
    dBR = np.sqrt(
        np.linalg.norm((Bp @ R0 - R0 @ Bp) @ psi) ** 2
        + np.linalg.norm((Bm @ R1 - R1 @ Bm) @ psi) ** 2
    )
    dBC = np.sqrt(
        np.linalg.norm((Bp @ C0 - C0 @ Bp) @ psi) ** 2
        + np.linalg.norm((Bm @ C1 - C1 @ Bm) @ psi) ** 2
    )
    diag_b = 2 * co ** 2 * (2 + dBR) ** 2 + 2 * so ** 2 * (2 + dBC) ** 2
    nK = np.linalg.norm(K @ psi)
    comm_RC = (R0 @ C1 - C1 @ R0) + (C0 @ R1 - R1 @ C0)
    cross_b = abs(2 * co * so) * (
        nK * np.linalg.norm(comm_RC @ psi)
        + np.linalg.norm((K @ R0 - R0 @ K) @ psi)
        + np.linalg.norm((K @ C1 - C1 @ K) @ psi)
        + np.linalg.norm((K @ C0 - C0 @ K) @ psi)
        + np.linalg.norm((K @ R1 - R1 @ K) @ psi)
    )
    max_ineq_2A_nc = max(max_ineq_2A_nc, S2 - (diag_b + cross_b))

assert max_id_err < 1e-13 and max_ineq_2A_nc <= 1e-12
print(
    f"  [PASS] Thm 2A exact zero-commutation identity (d={d_nc}, 100 trials): "
    f"max_id_err={max_id_err:.2e}, max_ineq_viol={max_ineq_2A_nc:.4f} (<=0)."
)

# 2.2 Halmos-dilated Theorem 2A for arbitrary contractions (B0^2 != B1^2) & mixed states rho
dB, dRC = 4, 5
IB, IRC = np.eye(dB, dtype=complex), np.eye(dRC, dtype=complex)
max_viol_halmos = -1e9
for _ in range(300):
    B0, B1 = np.kron(rand_herm_contraction(dB), IRC), np.kron(rand_herm_contraction(dB), IRC)
    R0, R1 = np.kron(IB, rand_herm_contraction(dRC)), np.kron(IB, rand_herm_contraction(dRC))
    C0, C1 = np.kron(IB, rand_herm_contraction(dRC)), np.kron(IB, rand_herm_contraction(dRC))
    A_r = rng.normal(size=(dB * dRC, 3)) + 1j * rng.normal(size=(dB * dRC, 3))
    rho = A_r @ A_r.conj().T
    rho /= np.trace(rho)

    B_BR = B0 @ (R0 + R1) + B1 @ (R0 - R1)
    B_BC = B0 @ (C0 + C1) + B1 @ (C0 - C1)
    vBR = np.real(np.trace(rho @ B_BR))
    vBC = np.real(np.trace(rho @ B_BC))
    S2 = vBR ** 2 + vBC ** 2
    if S2 < 1e-12:
        continue
    K = B0 @ B1 - B1 @ B0
    comm_RC = (R0 @ C1 - C1 @ R0) + (C0 @ R1 - R1 @ C0)
    rhs_ex = 8.0 + (2 * abs(vBR * vBC) / S2) * abs(np.trace(rho @ K @ comm_RC))
    nK = np.sqrt(max(0.0, np.real(np.trace(rho @ K.conj().T @ K))))
    nRC = np.sqrt(max(0.0, np.real(np.trace(rho @ comm_RC.conj().T @ comm_RC))))
    rhs_nrm = 8.0 + (2 * abs(vBR * vBC) / S2) * nK * nRC
    max_viol_halmos = max(max_viol_halmos, S2 - rhs_ex, S2 - rhs_nrm)

assert max_viol_halmos <= 1e-12
print(
    f"  [PASS] Thm 2A Halmos-dilated arbitrary contractions (B0^2!=B1^2) + mixed rho "
    f"(300 trials): max_viol={max_viol_halmos:.4f} (<=0)."
)

# 2.3 Exact saturation at commuting (8=8) and non-commuting subalgebra C=R (16=16) + SWAP interpolation
SWAP2 = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]], dtype=complex)
I4 = np.eye(4, dtype=complex)
B0_3, B1_3 = np.kron(Z2, I4), np.kron(X2, I4)
R0_3 = np.kron(I2, np.kron((Z2 + X2) / np.sqrt(2), I2))
R1_3 = np.kron(I2, np.kron((Z2 - X2) / np.sqrt(2), I2))
C0_base = np.kron(I2, np.kron(I2, (Z2 + X2) / np.sqrt(2)))
C1_base = np.kron(I2, np.kron(I2, (Z2 - X2) / np.sqrt(2)))
psi_bell = np.array([1, 0, 0, 1], dtype=complex) / np.sqrt(2)
psi3 = np.kron(psi_bell, np.array([1, 0], dtype=complex))

print("  Saturation & SWAP interpolation (alpha=0 commuting -> alpha=pi/2 non-commuting C=R):")
for a in [0.0, np.pi / 4, np.pi / 2]:
    U = np.kron(I2, np.cos(a) * I4 + 1j * np.sin(a) * SWAP2)
    C0_a = U @ C0_base @ U.conj().T
    C1_a = U @ C1_base @ U.conj().T
    vBR = np.real(psi3.conj() @ (B0_3 @ (R0_3 + R1_3) + B1_3 @ (R0_3 - R1_3)) @ psi3)
    vBC = np.real(psi3.conj() @ (B0_3 @ (C0_a + C1_a) + B1_3 @ (C0_a - C1_a)) @ psi3)
    nRC = np.linalg.norm(((R0_3 @ C1_a - C1_a @ R0_3) + (C0_a @ R1_3 - R1_3 @ C0_a)) @ psi3)
    lhs_val = vBR ** 2 + vBC ** 2
    rhs_val = 8.0 + 2.0 * nRC
    assert lhs_val <= rhs_val + 1e-12
    print(f"    alpha={a:.4f}: <B_BR>^2+<B_BC>^2 = {lhs_val:9.6f} <= 8+2||[R0,C1]+[C0,R1]|| = {rhs_val:9.6f}")
    if a == 0.0:
        assert abs(lhs_val - 8.0) < 1e-13 and abs(rhs_val - 8.0) < 1e-13
    if abs(a - np.pi / 2) < 1e-12:
        assert abs(lhs_val - 16.0) < 1e-13 and abs(rhs_val - 16.0) < 1e-13

# 2.4 Fast adversarial BFGS search for violations of zero-commutation Thm 2A on d=3
def unpack_herm(v, d):
    M = np.zeros((d, d), dtype=complex)
    idx = 0
    for i in range(d):
        M[i, i] = v[idx]
        idx += 1
        for j in range(i + 1, d):
            M[i, j] = v[idx] + 1j * v[idx + 1]
            idx += 2
            M[j, i] = np.conj(M[i, j])
    return M


def norm_invol_d(H):
    _, ev = np.linalg.eigh(H)
    d = H.shape[0]
    s = np.array([1.0] * (d // 2) + [-1.0] * (d - d // 2))
    return ev @ np.diag(s) @ ev.conj().T


def norm_contr_d(H):
    w, ev = np.linalg.eigh(H)
    return ev @ np.diag(np.tanh(w)) @ ev.conj().T


d_adv = 3
nh = d_adv * d_adv


def adv_gap(params):
    p = 0
    B0 = norm_invol_d(unpack_herm(params[p:p + nh], d_adv)); p += nh
    B1 = norm_invol_d(unpack_herm(params[p:p + nh], d_adv)); p += nh
    R0 = norm_contr_d(unpack_herm(params[p:p + nh], d_adv)); p += nh
    R1 = norm_contr_d(unpack_herm(params[p:p + nh], d_adv)); p += nh
    C0 = norm_contr_d(unpack_herm(params[p:p + nh], d_adv)); p += nh
    C1 = norm_contr_d(unpack_herm(params[p:p + nh], d_adv)); p += nh
    psi = params[p:p + d_adv] + 1j * params[p + d_adv:p + 2 * d_adv]
    psi /= np.linalg.norm(psi) + 1e-15
    Bp, Bm = B0 + B1, B0 - B1
    K = B0 @ B1 - B1 @ B0
    B_BR = 0.5 * (B0 @ (R0 + R1) + (R0 + R1) @ B0 + B1 @ (R0 - R1) + (R0 - R1) @ B1)
    B_BC = 0.5 * (B0 @ (C0 + C1) + (C0 + C1) @ B0 + B1 @ (C0 - C1) + (C0 - C1) @ B1)
    vBR = np.real(psi.conj() @ B_BR @ psi)
    vBC = np.real(psi.conj() @ B_BC @ psi)
    S2 = vBR ** 2 + vBC ** 2
    if S2 < 1e-12:
        return 8.0
    co, so = vBR / np.sqrt(S2), vBC / np.sqrt(S2)
    dBR = np.sqrt(
        np.linalg.norm((Bp @ R0 - R0 @ Bp) @ psi) ** 2
        + np.linalg.norm((Bm @ R1 - R1 @ Bm) @ psi) ** 2
    )
    dBC = np.sqrt(
        np.linalg.norm((Bp @ C0 - C0 @ Bp) @ psi) ** 2
        + np.linalg.norm((Bm @ C1 - C1 @ Bm) @ psi) ** 2
    )
    diag_b = 2 * co ** 2 * (2 + dBR) ** 2 + 2 * so ** 2 * (2 + dBC) ** 2
    nK = np.linalg.norm(K @ psi)
    comm_RC = (R0 @ C1 - C1 @ R0) + (C0 @ R1 - R1 @ C0)
    cross_b = abs(2 * co * so) * (
        nK * np.linalg.norm(comm_RC @ psi)
        + np.linalg.norm((K @ R0 - R0 @ K) @ psi)
        + np.linalg.norm((K @ C1 - C1 @ K) @ psi)
        + np.linalg.norm((K @ C0 - C0 @ K) @ psi)
        + np.linalg.norm((K @ R1 - R1 @ K) @ psi)
    )
    return (diag_b + cross_b) - S2


min_adv_gap = 1e9
for _ in range(5):
    x0 = rng.normal(size=6 * nh + 2 * d_adv)
    res = minimize(adv_gap, x0, method="BFGS", options={"maxiter": 40})
    min_adv_gap = min(min_adv_gap, res.fun)
assert min_adv_gap >= -1e-9
print(f"  [PASS] Adversarial BFGS search (d={d_adv}, 5 starts): min(RHS - LHS) = {min_adv_gap:.6f} (>=0).")

# 2.5 Theorem 2B (Direct two-basis bound) & AM-GM Corollary (300 random zero-commutation trials)
max_viol_2B = -1e9
max_viol_amgm = -1e9
for _ in range(300):
    U = rand_unitary(8)
    B0 = U @ np.kron(Z2, I4) @ U.conj().T
    B1 = U @ np.kron(X2, I4) @ U.conj().T
    R1 = rand_herm_contraction(8)
    C0 = rand_herm_contraction(8)
    psi = rng.normal(size=8) + 1j * rng.normal(size=8)
    psi /= np.linalg.norm(psi)
    lhs_2B = np.linalg.norm((C0 @ R1 - R1 @ C0) @ psi)
    rhs_2B = (
        2 * abs(np.real(psi.conj() @ (0.5 * (B1 @ R1 + R1 @ B1)) @ psi))
        - 2 * np.linalg.norm((C0 - B0) @ psi)
        - np.linalg.norm((C0 @ (B0 @ B1) - (B0 @ B1) @ C0) @ psi)
        - np.linalg.norm((R1 @ (B0 @ B1) - (B0 @ B1) @ R1) @ psi)
    )
    max_viol_2B = max(max_viol_2B, rhs_2B - lhs_2B)

# AM-GM Corollary check: [B, R] = [B, C] = 0, {ZR, XR} = {ZC, XC} = 0
for _ in range(200):
    B0, B1 = np.kron(Z2, I4), np.kron(X2, I4)
    U_R, U_C = rand_unitary(4), rand_unitary(4)
    ZR = np.kron(I2, U_R @ np.kron(Z2, I2) @ U_R.conj().T)
    XR = np.kron(I2, U_R @ np.kron(X2, I2) @ U_R.conj().T)
    ZC = np.kron(I2, U_C @ np.kron(Z2, I2) @ U_C.conj().T)
    XC = np.kron(I2, U_C @ np.kron(X2, I2) @ U_C.conj().T)
    psi = rng.normal(size=8) + 1j * rng.normal(size=8)
    psi /= np.linalg.norm(psi)
    cZR = np.real(psi.conj() @ (B0 @ ZR) @ psi)
    cXR = np.real(psi.conj() @ (B1 @ XR) @ psi)
    cZC = np.real(psi.conj() @ (B0 @ ZC) @ psi)
    cXC = np.real(psi.conj() @ (B1 @ XC) @ psi)
    lhs_amgm = 0.5 * (np.linalg.norm((XR @ ZC - ZC @ XR) @ psi) + np.linalg.norm((ZR @ XC - XC @ ZR) @ psi))
    rhs_amgm = abs(cZR * cXR) + abs(cZC * cXC) - np.sqrt(
        max(0.0, (2.0 - cZR ** 2 - cZC ** 2) * (2.0 - cXR ** 2 - cXC ** 2))
    )
    max_viol_amgm = max(max_viol_amgm, rhs_amgm - lhs_amgm)

assert max_viol_2B <= 1e-12 and max_viol_amgm <= 1e-12
print(
    f"  [PASS] Thm 2B (300 trials) max_viol={max_viol_2B:.4f}; "
    f"AM-GM Cor. (200 trials) max_viol={max_viol_amgm:.4f}."
)

# 2.6 Chen-Pan-Hou-Zhang (PRL 88, 040406; quant-ph/0103051) Eqs. (3), (4), (11), (16)
#     & Bosonic (N=40) / Fermionic Hawking-Unruh modes + Greybody tables
N_fock = 40
sz_b = np.diag([(-1.0) ** n for n in range(N_fock)])
# Chen-Pan-Hou-Zhang Eq. (3): s_z^{CPHZ} = sum (|2n+1><2n+1| - |2n><2n|) = -(-1)^N = -sz_b
sz_cphz = np.diag([-((-1.0) ** n) for n in range(N_fock)])
s_minus = np.zeros((N_fock, N_fock), dtype=complex)
for k in range(N_fock // 2):
    s_minus[2 * k, 2 * k + 1] = 1.0
s_plus = s_minus.conj().T
sx_b = s_plus + s_minus

# Verify exact CPHZ sign relation, involution, and Eq. (4) spin-1/2 commutation relations
assert np.allclose(sz_b, -sz_cphz)
assert np.allclose(sz_b @ sz_b, np.eye(N_fock))
assert np.allclose(sx_b @ sx_b, np.eye(N_fock))
assert np.allclose(sz_b @ sx_b + sx_b @ sz_b, 0.0)
assert np.allclose(sz_cphz @ s_plus - s_plus @ sz_cphz, 2.0 * s_plus)
assert np.allclose(sz_cphz @ s_minus - s_minus @ sz_cphz, -2.0 * s_minus)
assert np.allclose(s_plus @ s_minus - s_minus @ s_plus, sz_cphz)
print(
    f"  [PASS] Chen-Pan-Hou-Zhang (quant-ph/0103051) Eqs. (3)-(4) verified on N={N_fock}: "
    f"s_z = -s_z^CPHZ, s_x = s_+ + s_-, [s_z^CPHZ, s_+/-]=+/-2 s_+/-, [s_+, s_-]=s_z^CPHZ."
)

print("  Near-horizon (G=1) Bosonic (N=40) & Fermionic Hawking-Unruh modes vs CPHZ Eq. (16) & Raju Eqs. (4)-(5):")
max_cphz_id_err = 0.0
for bw in [0.2, 0.5, 1.0, 2.0, 4.0]:
    x = np.exp(-bw / 2.0)
    r_sqz = np.arctanh(x)  # tanh(r) = exp(-beta*omega/2)
    tanh_2r = np.tanh(2.0 * r_sqz)
    tanh_2r_alg = 2.0 * np.tanh(r_sqz) / (1.0 + np.tanh(r_sqz) ** 2)
    sech = 1.0 / np.cosh(bw / 2.0)
    chsh_cphz = 2.0 * np.sqrt(1.0 + tanh_2r ** 2)
    chsh_ex = 2.0 * np.sqrt(1.0 + sech ** 2)
    max_cphz_id_err = max(
        max_cphz_id_err,
        abs(tanh_2r - sech),
        abs(tanh_2r_alg - sech),
        abs(chsh_cphz - chsh_ex),
    )

    # Verify NOPA Eq. (11) amplitudes (tanh r)^n / cosh r == sqrt(1 - x^2) x^n
    c_nopa = np.array([(np.tanh(r_sqz) ** n) / np.cosh(r_sqz) for n in range(N_fock)], dtype=complex)
    c_vec = np.array([x ** n for n in range(N_fock)], dtype=complex)
    c_vec /= np.linalg.norm(c_vec)
    # Normalization on finite truncation N=40 matches infinite NOPA to < 1e-14 except bw=0.2 (x^40 ~ 0.018)
    # Verify exact single-term relation before truncation:
    assert np.max(np.abs(c_nopa - np.sqrt(1.0 - x ** 2) * np.array([x ** n for n in range(N_fock)]))) < 1e-15

    # Exact parity-pseudospin expectations on even truncation N=40 (both s_z and s_z^CPHZ give +1)
    cz_num = float(np.sum(np.abs(c_vec) ** 2 * (np.diag(sz_b) ** 2)))
    cz_cphz = float(np.sum(np.abs(c_vec) ** 2 * (np.diag(sz_cphz) ** 2)))
    cx_num = float(sum(2.0 * np.real(np.conj(c_vec[2 * k]) * c_vec[2 * k + 1]) for k in range(N_fock // 2)))
    chsh_b = 2.0 * np.sqrt(cz_num ** 2 + cx_num ** 2)
    # Fermionic check
    c_f = np.array([1.0, x]) / np.sqrt(1.0 + x ** 2)
    cx_f = 2.0 * c_f[0] * c_f[1]
    assert abs(cz_num - 1.0) < 1e-15 and abs(cz_cphz - 1.0) < 1e-15
    assert abs(cx_num - sech) < 1e-14 and abs(cx_f - sech) < 1e-14
    assert abs(chsh_b - chsh_cphz) < 1e-14 and abs(chsh_b - chsh_ex) < 1e-14
    raju_val = np.sqrt(2.0) * (1.0 - x) * (1.0 + x) ** 3  # Raju 1809.10154 Eq. (5)
    print(
        f"    beta*w={bw:4.1f} (x={x:.4f}, r={r_sqz:.4f}): CHSH={chsh_b:.6f} "
        f"(CPHZ Eq.16={chsh_cphz:.6f}, Raju Eq.5={raju_val:.4f}), "
        f"2*sech^2={2*sech**2:.6f}, 2*sech={2*sech:.6f}"
    )
assert max_cphz_id_err < 1e-15
print(
    f"  [PASS] Exact identity tanh(2r) = sech(beta*w/2) & CPHZ Eq. (16) match: "
    f"max_err={max_cphz_id_err:.2e}."
)

# Exact greybody tables at beta*w = 1.0 (N_fock = 60 for high accuracy)
print("  Greybody transmission at beta*w = 1.0 (Bosonic N=60 & Fermionic exact):")
bw_gb = 1.0
x_gb = np.exp(-bw_gb / 2.0)
for G in [1.0, 0.9, 0.8, 0.7, 0.6, 0.55]:
    # Fermionic exact
    Tzz_f = (1.0 + x_gb ** 2 * (2.0 * G - 1.0)) / (1.0 + x_gb ** 2)
    Txx_f = 2.0 * x_gb * np.sqrt(G) / (1.0 + x_gb ** 2)
    lb_f = max(0.0, 2.0 * Tzz_f * Txx_f - 2.0 * np.sqrt(max(0.0, (1.0 - Tzz_f ** 2) * (1.0 - Txx_f ** 2))))
    # Bosonic (N=60)
    cz_b_ex = (1.0 - x_gb ** 2) / (1.0 - x_gb ** 2 * (2.0 * G - 1.0))
    cx_b_num = 0.0
    for k in range(30):
        n1, n2 = 2 * k, 2 * k + 1
        w = (1.0 - x_gb ** 2) * (x_gb ** (n1 + n2))
        for j in range(k + 1):
            m1, m2 = 2 * j, 2 * j + 1
            r_ref = n1 - m1
            cx_b_num += 2.0 * w * np.sqrt(comb(n1, m1) * comb(n2, m2)) * (G ** ((m1 + m2) / 2.0)) * ((1.0 - G) ** r_ref)
    lb_b = max(0.0, 2.0 * cz_b_ex * cx_b_num - 2.0 * np.sqrt(max(0.0, (1.0 - cz_b_ex ** 2) * (1.0 - cx_b_num ** 2))))
    print(
        f"    G={G:.2f} | Fermion: cZ={Tzz_f:.4f}, cX={Txx_f:.4f}, comm_lb={lb_f:.4f} "
        f"| Boson: cZ={cz_b_ex:.4f}, cX={cx_b_num:.4f}, comm_lb={lb_b:.4f}"
    )

# ==============================================================================
# SUITE 3: THEOREM 3 (3A, 3B, 3C) — NON-ISOMETRIC CODES & STATE-DEPENDENCE
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 3: Theorem 3 — Strengthened Non-Isometric Code & State-Dependence Bounds")
print("=" * 78)

# 3.1 Verify Theorem 3A WITH nontrivial radiation Hilbert space H_A and joint unitaries U(B x A)
print("  Thm 3A (depth-1 Pauli strings on H_a, arbitrary joint unitaries on H_B x H_A):")
for n_a, dB, dA in [(2, 2, 2), (2, 3, 2), (3, 2, 2), (3, 4, 2)]:
    da = 2 ** n_a
    # Random Gaussian non-isometric map V: H_a -> H_B normalized to Tr(V^dag V) = da
    V = rng.normal(size=(dB, da)) + 1j * rng.normal(size=(dB, da))
    V *= np.sqrt(da / np.sum(np.abs(V) ** 2))
    r_norm = np.sqrt(np.sum(np.abs(V) ** 2) / da)  # 1 + delta = 1.0
    svals = svdvals(V)
    eigs_full = np.zeros(da)
    eigs_full[:len(svals)] = svals ** 2
    alpha_V = 0.5 * np.mean(np.abs(eigs_full - r_norm ** 2)) / (r_norm ** 2)
    rank_V = int(np.sum(svals > 1e-12))

    paulis = all_pauli_strings(n_a)
    ket0_A = np.zeros((dA, 1), dtype=complex)
    ket0_A[0, 0] = 1.0
    V_on_0 = np.kron(V, ket0_A)  # (dB*dA) x da
    sq_errs = []
    for idx, P in enumerate(paulis):
        if idx == 0:
            continue
        # Optimal joint unitary U in U(dB*dA) minimizing ||U V_on_0 - V_on_0 P||_F^2 via SVD of M = V_on_0 P V_on_0^dag
        M = V_on_0 @ P @ V_on_0.conj().T
        Um, _, Vmh = np.linalg.svd(M)
        P_tilde = Um @ Vmh  # exact unitary in U(dB * dA)
        assert np.allclose(P_tilde.conj().T @ P_tilde, np.eye(dB * dA))
        err_sq = np.sum(np.abs(P_tilde @ V_on_0 - V_on_0 @ P) ** 2) / da
        sq_errs.append(err_sq)

    eps_rms = float(np.sqrt(np.mean(sq_errs)))
    Delta = eps_rms * np.sqrt(1.0 - 1.0 / (da ** 2))
    lb_quad = np.sqrt(2.0 * (1.0 - np.sqrt(max(0.0, 1.0 - alpha_V ** 2))))
    lb_rank_only = np.sqrt(2.0 * (1.0 - np.sqrt(max(0.0, 1.0 - max(0.0, 1.0 - rank_V / da) ** 2))))
    assert Delta / r_norm >= lb_quad - 1e-12
    assert alpha_V >= 1.0 - rank_V / da - 1e-12
    # Compare with AEHPV Eq. (5.11) / (H.2): |a|(1 - 4*eps*log2(|a||A|)/(1+delta))
    rank_lb_3A = da * (1.0 - (Delta / r_norm) * np.sqrt(max(0.0, 1.0 - (Delta / (2.0 * r_norm)) ** 2))) if Delta <= np.sqrt(2) * r_norm else 0.0
    rank_lb_aehpv = da * (1.0 - 4.0 * eps_rms * np.log2(da * dA) / r_norm)
    assert rank_V >= rank_lb_3A - 1e-10
    print(
        f"    |a|={da}, |B|={dB}, |A|={dA}: eps_rms={eps_rms:.4f}, Delta/r={Delta/r_norm:.4f} >= "
        f"quad_LB={lb_quad:.4f} (rank_LB={lb_rank_only:.4f}); |B|={dB} >= {rank_lb_3A:.3f} (AEHPV Eq.H.2: {rank_lb_aehpv:.2f})"
    )

# Verify exact rank-2 trace-norm identity || |u><u| - |v><v| ||_1 = 2 sqrt(r^4 - |<u|v>|^2) <= 2 r Delta sqrt(1 - Delta^2/(4r^2))
max_r2_err = 0.0
for _ in range(100):
    r_val = rng.uniform(0.5, 2.0)
    u = rng.normal(size=10) + 1j * rng.normal(size=10); u *= r_val / np.linalg.norm(u)
    v = rng.normal(size=10) + 1j * rng.normal(size=10); v *= r_val / np.linalg.norm(v)
    tn = np.sum(svdvals(np.outer(u, u.conj()) - np.outer(v, v.conj())))
    exact = 2.0 * np.sqrt(max(0.0, r_val ** 4 - abs(np.vdot(u, v)) ** 2))
    max_r2_err = max(max_r2_err, abs(tn - exact))
    Delta_uv = np.linalg.norm(u - v)
    if Delta_uv <= np.sqrt(2.0) * r_val:
        assert tn <= 2.0 * r_val * Delta_uv * np.sqrt(max(0.0, 1.0 - Delta_uv ** 2 / (4.0 * r_val ** 2))) + 1e-12
assert max_r2_err < 1e-13
print(f"  [PASS] Exact equal-norm rank-2 trace-norm identity: max_err={max_r2_err:.2e}.")

# 3.2 Verify Theorem 3B (single-site Pauli bound) explicitly on n_a = 2, 3 (both strongly & near-isometric)
for n_a, dB, dA, mode in [(2, 2, 4, "strong"), (3, 4, 8, "strong"), (3, 7, 16, "near-iso")]:
    da = 2 ** n_a
    if mode == "near-iso":
        V = np.zeros((dB, da), dtype=complex)
        V[:dB, :dB] = np.eye(dB, dtype=complex)
        V = rand_unitary(dB) @ V @ rand_unitary(da)
    else:
        V = rng.normal(size=(dB, da)) + 1j * rng.normal(size=(dB, da))
    V *= np.sqrt(da / np.sum(np.abs(V) ** 2))
    r_norm = 1.0
    ket0_A = np.zeros((dA, 1), dtype=complex); ket0_A[0, 0] = 1.0
    V_on_0 = np.kron(V, ket0_A)

    worst_eps = 0.0
    for site in range(n_a):
        for p_idx in [1, 2, 3]:
            ops = [I2] * n_a
            ops[site] = PAULIS1[p_idx]
            P = ops[0]
            for op in ops[1:]:
                P = np.kron(P, op)
            M = V_on_0 @ P @ V_on_0.conj().T
            Um, _, Vmh = np.linalg.svd(M)
            P_tilde = Um @ Vmh
            col_errs = np.linalg.norm(P_tilde @ V_on_0 - V_on_0 @ P, axis=0)
            worst_eps = max(worst_eps, float(np.max(col_errs)))
    lb_3B = da * (1.0 - (np.sqrt(3.0) / 2.0) * (worst_eps / r_norm) * n_a)
    lb_aehpv = da * (1.0 - 4.0 * (worst_eps / r_norm) * (n_a + np.log2(dA)))
    assert dB >= lb_3B - 1e-10
    print(
        f"  [PASS] Thm 3B single-site ({mode:8s}, n_a={n_a}, |B|={dB}, |A|={dA}): "
        f"eps_1site={worst_eps:.4f}, |B|={dB} >= {lb_3B:.3f} (AEHPV Eq.H.2: {lb_aehpv:.2f})."
    )

# Parametric comparison of Thm 3B vs AEHPV Eq. (5.11)/(H.2) for old BH (n_a=10, log2|A|=40, eps=0.02)
n_a_ex, n_A_ex, eps_ex = 10, 40, 0.02
frac_3B = 1.0 - (np.sqrt(3.0) / 2.0) * eps_ex * n_a_ex
frac_aehpv = 1.0 - 4.0 * eps_ex * (n_a_ex + n_A_ex)
assert frac_3B > 0.82 and frac_aehpv < -2.9
print(
    f"  [PASS] Thm 3B vs AEHPV regime (n_a={n_a_ex}, log2|A|={n_A_ex}, eps={eps_ex}): "
    f"|B|/|a| >= {frac_3B:.4f} (Thm 3B) vs {frac_aehpv:.4f} (AEHPV Eq.H.2, vacuous)."
)

# 3.3 Verify Theorem 3C (normalization audit of 2411.07296 & universal master sandwich with F_Choi)
print("  Thm 3C (universal master sandwich unifying 2411.07296 & Wang-Xu-Liu 2606.13559):")
spectra_3C = [
    ("co-iso 4->3", np.array([np.sqrt(4.0 / 3.0)] * 3 + [0.0])),
    ("co-iso 8->2", np.array([2.0, 2.0] + [0.0] * 6)),
    ("weak 4->4", np.array([2.0, 1.5, 1.0, 0.5])),
    ("mixed 6->3", np.array([3.0, 1.0, 0.2, 0.0, 0.0, 0.0])),
    ("isometry 4->4", np.array([1.0, 1.0, 1.0, 1.0])),
]
for label, raw_sig in spectra_3C:
    da = len(raw_sig)
    sig = raw_sig * np.sqrt(da / np.sum(raw_sig ** 2))  # normalize Tr(V^dag V) = da
    S_mat = np.diag(sig)
    trV2 = float(np.sum(sig ** 2))
    F_choi = float(np.sum(sig) / (np.sqrt(da) * np.sqrt(trV2)))

    # 1. Exact brute-force evaluation of d1(V, chi_0) by summing over ALL da^2 generalized Paulis
    wh_ops = weyl_heisenberg_basis(da)
    d1_bruteforce = 0.0
    for O in wh_ops:
        trnorm = float(np.sum(svdvals(S_mat @ O @ S_mat)))
        d1_bruteforce += (2.0 / da) * (trV2 - trnorm)
    d1_bruteforce /= len(wh_ops)

    d1_formula = (2.0 * trV2 / da) * (1.0 - F_choi ** 2)
    d1_pair = float(np.sum((sig[:, None] - sig[None, :]) ** 2)) / (da ** 2)
    assert abs(d1_bruteforce - d1_formula) < 1e-13
    assert abs(d1_bruteforce - d1_pair) < 1e-13

    # 2. Monte Carlo Haar average d_nu(V) (500 Haar unitaries)
    trnorms = [float(np.sum(svdvals(S_mat @ rand_unitary(da) @ S_mat))) for _ in range(500)]
    d_nu_mc = (2.0 / da) * (trV2 - float(np.mean(trnorms)))
    se_mc = (2.0 / da) * float(np.std(trnorms, ddof=1)) / np.sqrt(len(trnorms))

    lb_3C = (2.0 * trV2 / da) * (1.0 - F_choi)
    ub_3C = d1_formula
    assert lb_3C <= d_nu_mc + 4 * se_mc + 1e-12
    assert d_nu_mc <= ub_3C + 4 * se_mc + 1e-12
    assert d1_formula <= (1.0 + F_choi) * d_nu_mc + 8 * se_mc + 1e-12

    # 3. Check D(V) two-sided control by d_nu(V)
    DV = float(np.sum((sig ** 2 - 1.0) ** 2)) / (da ** 2)
    nz = sig[sig > 1e-12]
    lmin, lmax = float(np.min(nz) ** 2), float(np.max(nz) ** 2)
    DV_lb = (lmin / (2.0 * da)) * d_nu_mc
    DV_ub = (2.0 * lmax * (1.0 + F_choi) / da) * d_nu_mc
    assert DV_lb <= DV + 4 * se_mc + 1e-12 and DV <= DV_ub + 8 * se_mc + 1e-12
    print(
        f"    {label:14s}: F_Choi={F_choi:.4f} | LB={lb_3C:.4f} <= d_nu={d_nu_mc:.4f}+/-{se_mc:.4f} <= d1={ub_3C:.4f} "
        f"| D(V)={DV:.4f} in [{DV_lb:.4f}, {DV_ub:.4f}]"
    )

# Also check Marchenko-Pastur Wishart random code (d_L = 16, d_P = 4, c = 4)
V_mp = (rng.normal(size=(4, 16)) + 1j * rng.normal(size=(4, 16))) / np.sqrt(8.0)
V_mp *= np.sqrt(16.0 / np.sum(np.abs(V_mp) ** 2))
s_mp = np.zeros(16)
s_mp[:4] = svdvals(V_mp)
F_mp = float(np.sum(s_mp) / (4.0 * np.sqrt(np.sum(s_mp ** 2))))
tr_mp = [float(np.sum(svdvals(np.diag(s_mp) @ rand_unitary(16) @ np.diag(s_mp)))) for _ in range(200)]
d_nu_mp = (2.0 / 16.0) * (16.0 - float(np.mean(tr_mp)))
assert 2.0 * (1.0 - F_mp) <= d_nu_mp + 0.02 and d_nu_mp <= 2.0 * (1.0 - F_mp ** 2) + 0.02
print(
    f"    Wishart 16->4 : F_Choi={F_mp:.4f} | LB={2*(1-F_mp):.4f} <= d_nu={d_nu_mp:.4f} <= d1={2*(1-F_mp**2):.4f}"
)

# ==============================================================================
# SUITE 4: THEOREM 4 — CONDITIONAL REMOTE HORIZON EXCITATION & AEHPV CODE CHECK
# ==============================================================================
print("\n" + "=" * 78)
print("SUITE 4: Theorem 4 — Conditional Remote Horizon Excitation & AEHPV Code Check")
print("=" * 78)

# 4.1 Zero-commutation random trials (300 trials on d=8)
max_viol_T4_kick = -1e9
max_viol_T4_meas = -1e9
for _ in range(300):
    U = rand_unitary(8)
    B0 = U @ np.kron(Z2, I4) @ U.conj().T
    B1 = U @ np.kron(X2, I4) @ U.conj().T
    Ur, Uc = rand_unitary(8), rand_unitary(8)
    s8 = np.array([1.0, 1.0, 1.0, 1.0, -1.0, -1.0, -1.0, -1.0])
    R1 = Ur @ np.diag(s8) @ Ur.conj().T
    C0 = Uc @ np.diag(s8) @ Uc.conj().T
    psi = rng.normal(size=8) + 1j * rng.normal(size=8)
    psi /= np.linalg.norm(psi)

    phi_kick = R1 @ psi
    p_kick = 0.25 * np.linalg.norm((B0 - C0) @ phi_kick) ** 2
    p_kick_alt = 0.5 * (1.0 - np.real(phi_kick.conj() @ (0.5 * (B0 @ C0 + C0 @ B0)) @ phi_kick))
    assert abs(p_kick - p_kick_alt) < 1e-14

    p_orig = 0.25 * np.linalg.norm((B0 - C0) @ psi) ** 2
    p_meas = 0.5 * p_orig + 0.5 * p_kick

    eps_H = np.linalg.norm((C0 - B0) @ psi)
    dB_err = (
        np.linalg.norm((C0 @ (B0 @ B1) - (B0 @ B1) @ C0) @ psi)
        + np.linalg.norm((R1 @ (B0 @ B1) - (B0 @ B1) @ R1) @ psi)
        + np.linalg.norm((B0 @ R1 - R1 @ B0) @ psi)
    )
    rhs_sqrt = max(0.0, abs(np.real(psi.conj() @ (0.5 * (B1 @ R1 + R1 @ B1)) @ psi)) - 1.5 * eps_H - 0.5 * dB_err)
    max_viol_T4_kick = max(max_viol_T4_kick, rhs_sqrt - np.sqrt(p_kick))
    max_viol_T4_meas = max(max_viol_T4_meas, 0.5 * rhs_sqrt ** 2 - p_meas)

assert max_viol_T4_kick <= 1e-12 and max_viol_T4_meas <= 1e-12
print(
    f"  [PASS] Thm 4 zero-commutation trials (300 trials): "
    f"kick_viol={max_viol_T4_kick:.4f}, meas_viol={max_viol_T4_meas:.4f} (both <=0)."
)

# 4.2 Exact Hawking-mode saturation check (bosonic N=20 & fermionic, non-commuting C = R)
print("  Thm 4 exact Hawking-mode check (non-commuting C = R, smooth undisturbed horizon eps_H = 0):")
N_sat = 20
sz_s = np.diag([(-1.0) ** n for n in range(N_sat)])
sx_s = np.zeros((N_sat, N_sat), dtype=complex)
for k in range(N_sat // 2):
    sx_s[2 * k, 2 * k + 1] = 1.0
    sx_s[2 * k + 1, 2 * k] = 1.0
for bw in [0.5, 1.0, 2.0]:
    x = np.exp(-bw / 2.0)
    sech = 1.0 / np.cosh(bw / 2.0)
    c_v = np.array([x ** n for n in range(N_sat)], dtype=complex)
    c_v /= np.linalg.norm(c_v)
    psi_tfd = np.zeros(N_sat * N_sat, dtype=complex)
    for n in range(N_sat):
        psi_tfd[n * N_sat + n] = c_v[n]
    B0_t = np.kron(sz_s, np.eye(N_sat))
    C0_t = np.kron(np.eye(N_sat), sz_s)
    R1_t = np.kron(np.eye(N_sat), sx_s)
    p0 = 0.25 * np.linalg.norm((B0_t - C0_t) @ psi_tfd) ** 2
    pk = 0.25 * np.linalg.norm((B0_t - C0_t) @ (R1_t @ psi_tfd)) ** 2
    pm = 0.5 * p0 + 0.5 * pk
    assert p0 < 1e-15 and abs(pk - 1.0) < 1e-14 and pk >= sech ** 2 - 1e-14
    assert pm >= 0.5 * sech ** 2 - 1e-14
    print(
        f"    beta*w={bw:3.1f}: p_exc(|Psi>)={p0:.1e}, "
        f"p_exc(R1|Psi>)={pk:.4f} >= sech^2={sech**2:.4f}, "
        f"p_exc(rho_meas)={pm:.4f} >= 0.5*sech^2={0.5*sech**2:.4f}"
    )

# 4.3 AEHPV non-isometric code (V = sqrt(|P|) <0|_P U) test:
#     Explicit realization of a non-commuting subalgebra C_0, R_1 in A_{R_early}
d_bt, d_re, d_B_code, d_P_code = 2, 32, 2, 32
U_code = rand_unitary(d_bt * d_re)
V_code = np.sqrt(d_P_code) * U_code[:d_B_code, :]  # (2 x 64) exact rescaled co-isometry
assert np.allclose(V_code @ V_code.conj().T, d_P_code * np.eye(d_B_code))

# Hawking state |psi_H> = |Phi+>_{b_tilde, b} x |MAX>_{r_early, R_early}
Psi_enc = np.zeros((d_B_code, 2, d_re), dtype=complex)
for i_b in range(2):
    for j_r in range(d_re):
        idx_a = i_b * d_re + j_r
        Psi_enc[:, i_b, j_r] = V_code[:, idx_a] / np.sqrt(2 * d_re)
Psi_enc_vec = Psi_enc.reshape(-1)
norm_Psi = np.linalg.norm(Psi_enc_vec)
Psi_enc_vec /= norm_Psi


def build_encoded_acted(W_bt):
    mat = np.zeros((d_B_code, 2, d_re), dtype=complex)
    for i_b in range(2):
        for i_bt in range(2):
            amp = W_bt[i_bt, i_b]
            if amp == 0:
                continue
            for j_r in range(d_re):
                idx_a = i_bt * d_re + j_r
                mat[:, i_b, j_r] += amp * V_code[:, idx_a] / np.sqrt(2 * d_re)
    v = mat.reshape(-1)
    return v / np.linalg.norm(v)


Psi_Z = build_encoded_acted(Z2)
Psi_X = build_encoded_acted(X2)


def opt_R_recon(Psi_target):
    T_enc = Psi_enc_vec.reshape(d_B_code * 2, d_re)
    T_tgt = Psi_target.reshape(d_B_code * 2, d_re)
    M = T_tgt.conj().T @ T_enc  # (d_re x d_re)
    Us, _, Vsh = np.linalg.svd(M)
    W_T = Vsh.conj().T @ Us.conj().T
    W = W_T.T
    assert np.allclose(W.conj().T @ W, np.eye(d_re))
    fid = abs(np.vdot(Psi_target, (T_enc @ W.T).reshape(-1)))
    return W, fid


CZ_R, fid_Z = opt_R_recon(Psi_Z)
CX_R, fid_X = opt_R_recon(Psi_X)


def to_herm_invol(W):
    H = 0.5 * (W + W.conj().T)
    w, ev = np.linalg.eigh(H)
    s = np.where(w >= 0, 1.0, -1.0)
    return ev @ np.diag(s) @ ev.conj().T


C0_aehpv = np.kron(np.eye(d_B_code * 2), to_herm_invol(CZ_R))
R1_aehpv = np.kron(np.eye(d_B_code * 2), to_herm_invol(CX_R))
B0_aehpv = np.kron(np.kron(np.eye(d_B_code), Z2), np.eye(d_re))
B1_aehpv = np.kron(np.kron(np.eye(d_B_code), X2), np.eye(d_re))

# Simple single-qubit Pauli on R_early (acts on 1st qubit of R_early)
R_simple = np.kron(np.eye(d_B_code * 2), np.kron(Z2, np.eye(d_re // 2)))

eps_H_code = np.linalg.norm((B0_aehpv - C0_aehpv) @ Psi_enc_vec)
c_B1R1_code = np.real(Psi_enc_vec.conj() @ (B1_aehpv @ R1_aehpv) @ Psi_enc_vec)
comm_decoded = np.linalg.norm((C0_aehpv @ R1_aehpv - R1_aehpv @ C0_aehpv) @ Psi_enc_vec)
comm_simple = np.linalg.norm((C0_aehpv @ R_simple - R_simple @ C0_aehpv) @ Psi_enc_vec)
p_exc_orig = 0.25 * eps_H_code ** 2
p_exc_decoded = 0.25 * np.linalg.norm((B0_aehpv - C0_aehpv) @ (R1_aehpv @ Psi_enc_vec)) ** 2
p_exc_simple_fixed = 0.25 * np.linalg.norm((B0_aehpv - C0_aehpv) @ (R_simple @ Psi_enc_vec)) ** 2
C0_simple_ss = R_simple @ C0_aehpv @ R_simple
p_exc_simple_ss = 0.25 * np.linalg.norm((B0_aehpv - C0_simple_ss) @ (R_simple @ Psi_enc_vec)) ** 2
overlap_decoded_with_Xbt = abs(np.vdot(Psi_X, R1_aehpv @ Psi_enc_vec)) ** 2

lb_2B_code = max(0.0, 2.0 * abs(c_B1R1_code) - 2.0 * eps_H_code)
lb_4_code = max(0.0, abs(c_B1R1_code) - 1.5 * eps_H_code) ** 2
assert comm_decoded >= lb_2B_code - 1e-12
assert p_exc_decoded >= lb_4_code - 1e-12
assert p_exc_decoded > 0.7 and p_exc_orig < 0.05 and lb_4_code > 0.2
assert abs(p_exc_simple_ss - p_exc_orig) < 1e-13 and overlap_decoded_with_Xbt > 0.9
print(
    f"  [PASS] AEHPV non-isometric code (|a|=64 -> |B|=2, |R_early|=32; C0, R1 in A_{{R_early}}):\n"
    f"         state-specific R-reconstruction fidelities: F(Z)={fid_Z:.4f}, F(X)={fid_X:.4f}\n"
    f"         <B1 R1>={c_B1R1_code:.4f}, eps_H={eps_H_code:.4f}, ||[C0, R1]|Psi>||={comm_decoded:.4f} "
    f"(Thm 2B LB={lb_2B_code:.4f}), ||[C0, Z_simple]|Psi>||={comm_simple:.4f}\n"
    f"         p_exc(undisturbed)={p_exc_orig:.4f}, p_exc(decoded R1, fixed C0)={p_exc_decoded:.4f} "
    f"(Thm 4 LB={lb_4_code:.4f}, |<V X_b~ psi_H | R1 Psi>|^2={overlap_decoded_with_Xbt:.4f})\n"
    f"         p_exc(simple Z_R1, fixed C0)={p_exc_simple_fixed:.4f} vs state-specific C0'={p_exc_simple_ss:.4f}"
)

elapsed = time.perf_counter() - t0_global
print("\n" + "=" * 78)
print(f"ALL VERIFICATION SUITES PASSED IN {elapsed:.2f}s (exit code 0).")
print("=" * 78)
sys.exit(0)
