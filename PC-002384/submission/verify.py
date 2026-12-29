#!/usr/bin/env python3
"""
Verification script for PC-002384 submission.

Verifies all algebraic identities, operator inequalities, scalar inequalities,
explicit state constructions, and numerical bound comparisons in SOLUTION.md:
  1. Proposition 1: Bell-disentangling non-Schmidt twisting realizes arbitrary
     bipartite states; explicit 8x8 twisted state with the 4x4 Hadamard PPT
     positive-key state tau_0 has E_D = 0 and K_D >= 1 - h2(2 - sqrt(2)) > 0.0213.
     Also verifies the full-rank support-inclusion mixture decomposition.
  2. Theorem 1: Privacy-test bucketing identities (exact permutation averaging,
     pinching identity, projector dominance, purification entropy identity
     H(X|E) = S(Z(xi)) - S(xi) = D(xi || Z(xi)), single-copy positive K_D lower
     bound, scalar inequalities, and r-copy witness for the 1/sqrt(M) ceiling).
  3. Theorem 2 & Theorem 3: Explicit separable reference state construction
     D(gamma_+ || tau_sep) <= log2(d) (including rank-deficient states), exact
     relative entropy identity, linear mixture bound K_D((1-lam)sigma+lam*tau)
     <= 2*lam*log2(d), monotonicity of Winter's g(x), and numerical comparisons
     against arXiv:2611.37775v2 and arXiv:2610.35722 (both vs delta and vs iota).
  4. Theorem 4: Pure-shield dimension-free bound Delta K_D <= min(S(a), I(a:BB'|A'')),
     explicit CMI separation I(a:BB'|A'') = 0 vs I(a:BB'E|A'') = 2, and sharpened
     Uhlmann+Winter bound for irreducible Schmidt-twisted pure states vs
     arXiv:2107.10737 Proposition 3.

Dependencies: Python 3 stdlib + numpy only (no network).
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "2")

import itertools
import math
import numpy as np

np.random.seed(20261228)


def h2(x: float) -> float:
    if x <= 0.0 or x >= 1.0:
        return 0.0
    return -x * math.log2(x) - (1.0 - x) * math.log2(1.0 - x)


def g_winter(x: float) -> float:
    if x <= 0.0:
        return 0.0
    return (1.0 + x) * h2(x / (1.0 + x))


def D2(x: float, y: float) -> float:
    val = 0.0
    if x > 0.0:
        if y <= 0.0:
            return float("inf")
        val += x * math.log2(x / y)
    if x < 1.0:
        if y >= 1.0:
            return float("inf")
        val += (1.0 - x) * math.log2((1.0 - x) / (1.0 - y))
    return val


def vn_entropy(rho: np.ndarray) -> float:
    H = (rho + rho.conj().T) / 2.0
    evals = np.linalg.eigvalsh(H)
    evals = evals[evals > 1e-15]
    return float(-np.sum(evals * np.log2(evals)))


def q_rel_ent(rho: np.ndarray, sigma: np.ndarray) -> float:
    r = (rho + rho.conj().T) / 2.0
    s = (sigma + sigma.conj().T) / 2.0
    er, vr = np.linalg.eigh(r)
    es, vs = np.linalg.eigh(s)
    ker_mask = es <= 1e-13
    if np.any(ker_mask):
        P_ker = vs[:, ker_mask] @ vs[:, ker_mask].conj().T
        if float(np.real(np.trace(r @ P_ker))) > 1e-10:
            return float("inf")
    tr_r_log_r = sum(float(e) * math.log2(float(e)) for e in er if e > 1e-15)
    log_es = np.array([math.log2(float(e)) if e > 1e-13 else 0.0 for e in es])
    log_s = (vs * log_es) @ vs.conj().T
    tr_r_log_s = float(np.real(np.trace(r @ log_s)))
    return tr_r_log_r - tr_r_log_s


def partial_trace(rho: np.ndarray, dims: list, keep: list) -> np.ndarray:
    n = len(dims)
    keep = list(keep)
    trace_out = [i for i in range(n) if i not in keep]
    R = rho.reshape(dims + dims)
    for idx in sorted(trace_out, reverse=True):
        m = len(R.shape) // 2
        R = np.trace(R, axis1=idx, axis2=idx + m)
    d_keep = int(np.prod([dims[i] for i in keep])) if keep else 1
    return R.reshape(d_keep, d_keep)


def partial_transpose_B(rho: np.ndarray, dA: int, dB: int) -> np.ndarray:
    R = rho.reshape(dA, dB, dA, dB)
    return R.transpose(0, 3, 2, 1).reshape(dA * dB, dA * dB)


def random_unitary(d: int) -> np.ndarray:
    X = (np.random.randn(d, d) + 1j * np.random.randn(d, d)) / math.sqrt(2.0)
    Q, R = np.linalg.qr(X)
    ph = np.diag(R) / np.abs(np.diag(R))
    return Q * ph


def random_state(d: int, rank: int = None) -> np.ndarray:
    if rank is None:
        rank = d
    X = np.random.randn(d, rank) + 1j * np.random.randn(d, rank)
    rho = X @ X.conj().T
    return rho / np.trace(rho)


def kappa_SS(delta: float, d: int) -> float:
    """Schmitt-Sutter (arXiv:2610.35722, Eqs. (9)-(10)) ebit conversion rate."""
    if delta <= 0.0:
        return 0.0
    x = delta / (1.0 + delta)
    c_x = (
        math.pi * math.sqrt(x) * math.log2(4.0 * math.e * d / math.sqrt(x))
        + 1.5 * x * math.log2(d)
        - 0.75 * x * math.log2(16.0 * math.e / x)
    )
    return delta * math.log2(d) + (1.0 + delta) * c_x


def delta_recovery(iota: float) -> float:
    if iota <= 0.0:
        return 0.0
    return min(1.0, math.sqrt((math.log(2.0) / 2.0) * iota), math.sqrt(1.0 - 2.0 ** (-iota)))


def schmidt_dephase_separable(state: np.ndarray, dA: int, dB: int) -> np.ndarray:
    """Explicit separable state tau_sep with D(state || tau_sep) <= log2(min(dA, dB))."""
    evals, evecs = np.linalg.eigh((state + state.conj().T) / 2.0)
    tau_sep = np.zeros_like(state)
    for lam, vec in zip(evals, evecs.T):
        if lam > 1e-14:
            M_mat = vec.reshape(dA, dB)
            U_s, s_vals, Vh_s = np.linalg.svd(M_mat, full_matrices=False)
            for k in range(len(s_vals)):
                if s_vals[k] > 1e-14:
                    prod = np.kron(U_s[:, k], Vh_s[k, :])
                    tau_sep += lam * (s_vals[k] ** 2) * np.outer(prod, prod.conj())
    return tau_sep


# ==============================================================================
# TEST 1: Proposition 1 -- Bell-disentangling twisting, 4x4 Hadamard PPT state,
#                          and full-rank support-inclusion reduction
# ==============================================================================
def test_proposition_1():
    print("[Test 1] Proposition 1: Bell-disentangling twisting, 4x4 PPT key state & full-rank reduction")
    ket0 = np.array([1.0, 0.0], dtype=complex)
    ket1 = np.array([0.0, 1.0], dtype=complex)
    ketp = (ket0 + ket1) / math.sqrt(2.0)
    ketm = (ket0 - ket1) / math.sqrt(2.0)
    phi2 = (np.kron(ket0, ket0) + np.kron(ket1, ket1)) / math.sqrt(2.0)
    Phi2 = np.outer(phi2, phi2.conj())

    P_0p = np.outer(np.kron(ket0, ketp), np.kron(ket0, ketp).conj())
    P_0m = np.outer(np.kron(ket0, ketm), np.kron(ket0, ketm).conj())
    P_1p = np.outer(np.kron(ket1, ketp), np.kron(ket1, ketp).conj())
    P_1m = np.outer(np.kron(ket1, ketm), np.kron(ket1, ketm).conj())
    assert np.linalg.norm(P_0p + P_0m + P_1p + P_1m - np.eye(4)) < 1e-14

    # 4x4 Hadamard PPT positive-key state tau_0 (HPHH08; arXiv:2612.02372 SM tau_0 construction)
    q0 = 2.0 - math.sqrt(2.0)
    P_diag = np.diag([1.0, 0.0, 0.0, 1.0]).astype(complex)
    V = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, -1]], dtype=complex)
    H_op = np.array([[1, 0, 0, 1], [0, 0, 0, 0], [0, 0, 0, 0], [1, 0, 0, -1]], dtype=complex) / math.sqrt(2.0)
    X_op, Y_op = V / 4.0, H_op / 2.0

    tau0_ks = np.zeros((16, 16), dtype=complex)
    for (r, c), blk in {
        (0, 0): 0.5 * q0 * np.eye(4) / 4.0,
        (3, 3): 0.5 * q0 * np.eye(4) / 4.0,
        (0, 3): 0.5 * q0 * X_op,
        (3, 0): 0.5 * q0 * X_op,
        (1, 1): 0.5 * (1.0 - q0) * P_diag / 2.0,
        (2, 2): 0.5 * (1.0 - q0) * P_diag / 2.0,
        (1, 2): 0.5 * (1.0 - q0) * Y_op,
        (2, 1): 0.5 * (1.0 - q0) * Y_op,
    }.items():
        tau0_ks[4 * r : 4 * (r + 1), 4 * c : 4 * (c + 1)] = blk

    tau0 = tau0_ks.reshape(2, 2, 2, 2, 2, 2, 2, 2).transpose(0, 2, 1, 3, 4, 6, 5, 7).reshape(16, 16)
    assert abs(np.trace(tau0) - 1.0) < 1e-14
    assert np.linalg.eigvalsh((tau0 + tau0.conj().T) / 2.0).min() > -1e-14
    tau0_pt = partial_transpose_B(tau0, 4, 4)
    pt_diff = np.linalg.norm(tau0_pt - tau0)
    assert pt_diff < 1e-14

    # Devetak-Winter lower bound on K_D(tau_0)
    Z_Ak = sum(
        np.kron(np.diag([1.0 if i == x else 0.0 for i in range(2)]), np.eye(8))
        @ tau0
        @ np.kron(np.diag([1.0 if i == x else 0.0 for i in range(2)]), np.eye(8))
        for x in range(2)
    )
    H_XE = vn_entropy(Z_Ak) - vn_entropy(tau0)
    rho_AkBk = partial_trace(tau0, [2, 2, 2, 2], [0, 2])
    pxy = np.real(np.diag(rho_AkBk)).reshape(2, 2)
    py = pxy.sum(axis=0)
    H_XY = sum(py[y] * h2(pxy[0, y] / py[y]) for y in range(2))
    k_dw = H_XE - H_XY
    k_exact = 1.0 - h2(q0)
    assert abs(k_dw - k_exact) < 1e-12 and k_dw > 0.0213

    # Embed into 8x8 twisted state with |Phi_2> and non-Schmidt twisting U
    I_sh = np.eye(16, dtype=complex)
    U_twist = np.kron(P_0p + P_0m + P_1p, I_sh) + np.kron(P_1m, -I_sh)
    assert np.linalg.norm(U_twist @ U_twist.conj().T - np.eye(64)) < 1e-13
    rho_AB_sh = U_twist @ np.kron(Phi2, tau0) @ U_twist.conj().T
    target = np.kron(np.outer(np.kron(ketp, ket0), np.kron(ketp, ket0).conj()), tau0)
    err = np.linalg.norm(rho_AB_sh - target, ord="nuc")
    assert err < 1e-13

    R8 = rho_AB_sh.reshape(2, 2, 4, 4, 2, 2, 4, 4).transpose(0, 2, 1, 3, 4, 6, 5, 7).reshape(64, 64)
    r8_pt_min = np.linalg.eigvalsh((partial_transpose_B(R8, 8, 8) + partial_transpose_B(R8, 8, 8).conj().T) / 2.0).min()
    assert r8_pt_min > -1e-14

    # Verify full-rank support-inclusion mixture decomposition:
    # For full-rank sigma with mu = lambda_min(sigma) and delta = 1/2 ||rho - sigma||_1,
    # sigma = (1 - lam) rho + lam tau with lam = delta / (mu + delta) and tau >= 0, tr(tau) = 1.
    sigma_fr = 0.8 * random_state(9) + 0.2 * (np.eye(9) / 9.0)
    rho_fr = 0.95 * sigma_fr + 0.05 * random_state(9)
    mu = float(np.linalg.eigvalsh((sigma_fr + sigma_fr.conj().T) / 2.0).min())
    delta_fr = 0.5 * float(np.linalg.norm(rho_fr - sigma_fr, ord="nuc"))
    lam = delta_fr / (mu + delta_fr)
    tau_rem = (sigma_fr - (1.0 - lam) * rho_fr) / lam
    tau_min_eig = float(np.linalg.eigvalsh((tau_rem + tau_rem.conj().T) / 2.0).min())
    assert abs(np.trace(tau_rem) - 1.0) < 1e-13 and tau_min_eig > -1e-13

    print(f"  PASS: twisting err={err:.2e}, tau0^PT==tau0 (diff={pt_diff:.2e}), "
          f"8x8 min PT eig={r8_pt_min:.2e}, K_D(tau0)>={k_dw:.6f}, full-rank tau min eig={tau_min_eig:.4e}")


# ==============================================================================
# TEST 2: Theorem 1 -- Privacy-Test Bucketing & Universal 1/sqrt(M) Ceiling
# ==============================================================================
def test_theorem_1():
    print("[Test 2] Theorem 1: Privacy-test bucketing identities, positive K_D witness & 1/sqrt(M) ceiling")

    # 2a. Explicit purification check of H(X|E)_{xi_z} = S(Z_z(xi_z)) - S(xi_z) = D(xi_z || Z_z(xi_z))
    # on a concrete mixed state xi_z on K_A(3) x K_B(3) x S(2)
    M2_test, dS_test = 3, 2
    dim_z = M2_test * M2_test * dS_test
    xi_z = random_state(dim_z, rank=5)
    # Build purification |Psi_z> on (K_A, K_B, S, E) with dim E = 5
    ez, vz = np.linalg.eigh((xi_z + xi_z.conj().T) / 2.0)
    keep_idx = np.where(ez > 1e-13)[0]
    dE = len(keep_idx)
    psi_z = np.zeros((dim_z, dE), dtype=complex)
    for j, idx in enumerate(keep_idx):
        psi_z[:, j] = math.sqrt(float(ez[idx])) * vz[:, idx]
    psi_vec = psi_z.reshape(-1)
    assert abs(np.linalg.norm(psi_vec) - 1.0) < 1e-13
    rho_full = np.outer(psi_vec, psi_vec.conj())
    # Measure K_A in computational basis -> cq state rho_{XE}
    rho_E = partial_trace(rho_full, [M2_test, M2_test * dS_test, dE], [2])
    S_E = vn_entropy(rho_E)
    S_XE = 0.0
    for x in range(M2_test):
        Px = np.kron(np.diag([1.0 if i == x else 0.0 for i in range(M2_test)]), np.eye(M2_test * dS_test * dE))
        branch = Px @ rho_full @ Px
        px = float(np.real(np.trace(branch)))
        if px > 1e-14:
            rho_E_x = partial_trace(branch / px, [M2_test, M2_test * dS_test, dE], [2])
            S_XE += -px * math.log2(px) + px * vn_entropy(rho_E_x)
    H_XE_direct = S_XE - S_E
    Z_xi = sum(
        np.kron(np.diag([1.0 if i == x else 0.0 for i in range(M2_test)]), np.eye(M2_test * dS_test))
        @ xi_z
        @ np.kron(np.diag([1.0 if i == x else 0.0 for i in range(M2_test)]), np.eye(M2_test * dS_test))
        for x in range(M2_test)
    )
    H_XE_pinch = vn_entropy(Z_xi) - vn_entropy(xi_z)
    H_XE_rel = q_rel_ent(xi_z, Z_xi)
    assert abs(H_XE_direct - H_XE_pinch) < 1e-11
    assert abs(H_XE_direct - H_XE_rel) < 1e-11
    print(f"  PASS purification identity: H(X|E)_direct={H_XE_direct:.6f} == S(Z)-S={H_XE_pinch:.6f} == D={H_XE_rel:.6f}")

    # 2b. Full permutation enumeration on random twisted states (both moderate and high-overlap states)
    configs = [
        (4, 2, 2, 2, 0.55, 0.25, 0.20),
        (6, 2, 3, 2, 0.88, 0.08, 0.04),
        (6, 3, 2, 2, 0.85, 0.10, 0.05),
    ]
    for M, M1, M2, dS, w_gam, w_cc, w_rand in configs:
        U_blocks = [random_unitary(dS) for _ in range(M)]
        dim_tot = M * M * dS
        Pi_M = np.zeros((dim_tot, dim_tot), dtype=complex)
        P_agree = np.zeros((dim_tot, dim_tot), dtype=complex)
        for x in range(M):
            idx_x = x * M + x
            P_agree[idx_x * dS : (idx_x + 1) * dS, idx_x * dS : (idx_x + 1) * dS] = np.eye(dS)
            for xp in range(M):
                idx_xp = xp * M + xp
                Pi_M[idx_x * dS : (idx_x + 1) * dS, idx_xp * dS : (idx_xp + 1) * dS] = (
                    (U_blocks[x] @ U_blocks[xp].conj().T) / M
                )

        psi_S = np.random.randn(dS) + 1j * np.random.randn(dS)
        psi_S /= np.linalg.norm(psi_S)
        gamma_vec = np.zeros(dim_tot, dtype=complex)
        for x in range(M):
            idx_x = x * M + x
            gamma_vec[idx_x * dS : (idx_x + 1) * dS] = (U_blocks[x] @ psi_S) / math.sqrt(M)
        gamma_state = np.outer(gamma_vec, gamma_vec.conj())
        xi = w_gam * gamma_state + w_cc * (P_agree / (M * dS)) + w_rand * random_state(dim_tot, rank=4)
        xi = (xi + xi.conj().T) / 2.0
        xi /= np.trace(xi)

        q = float(np.real(np.trace(Pi_M @ xi)))
        p_agree = float(np.real(np.trace(P_agree @ xi)))
        assert q * M2 >= p_agree

        perms = list(itertools.permutations(range(M)))
        avg_P_sum = np.zeros((dim_tot, dim_tot), dtype=complex)
        avg_dw, avg_d2f, avg_PA, avg_Q, avg_A = 0.0, 0.0, 0.0, 0.0, 0.0

        for pi in perms:
            buckets = [list(pi[z * M2 : (z + 1) * M2]) for z in range(M1)]
            Pi_z_sum = np.zeros((dim_tot, dim_tot), dtype=complex)
            for Sz in buckets:
                Pz = np.zeros((dim_tot, dim_tot), dtype=complex)
                P_ag_z = np.zeros((dim_tot, dim_tot), dtype=complex)
                Pi_z = np.zeros((dim_tot, dim_tot), dtype=complex)
                for x in Sz:
                    for y in Sz:
                        idx = x * M + y
                        Pz[idx * dS : (idx + 1) * dS, idx * dS : (idx + 1) * dS] = np.eye(dS)
                    idx_xx = x * M + x
                    P_ag_z[idx_xx * dS : (idx_xx + 1) * dS, idx_xx * dS : (idx_xx + 1) * dS] = np.eye(dS)
                    for xp in Sz:
                        idx_xp = xp * M + xp
                        Pi_z[idx_xx * dS : (idx_xx + 1) * dS, idx_xp * dS : (idx_xp + 1) * dS] = (
                            (U_blocks[x] @ U_blocks[xp].conj().T) / M2
                        )
                Pi_z_sum += Pi_z
                avg_P_sum += Pz / len(perms)
                assert np.linalg.norm(Pz @ Pi_z @ Pz - Pi_z) < 1e-13

                Z_Pi_z = np.zeros_like(Pi_z)
                for x in Sz:
                    Px_A = np.zeros((dim_tot, dim_tot), dtype=complex)
                    for y in range(M):
                        idx = x * M + y
                        Px_A[idx * dS : (idx + 1) * dS, idx * dS : (idx + 1) * dS] = np.eye(dS)
                    Z_Pi_z += Px_A @ Pi_z @ Px_A
                assert np.linalg.norm(Z_Pi_z - P_ag_z / M2) < 1e-13

                tilde_z = Pz @ xi @ Pz
                pz = float(np.real(np.trace(tilde_z)))
                if pz > 1e-14:
                    xi_z = tilde_z / pz
                    qz = float(np.real(np.trace(Pi_z @ xi_z)))
                    az = float(np.real(np.trace(P_ag_z @ xi_z)))
                    avg_PA += pz / len(perms)
                    avg_Q += pz * qz / len(perms)
                    avg_A += pz * az / len(perms)

                    Z_xi_z = np.zeros_like(xi_z)
                    for x in Sz:
                        Px_A = np.zeros((dim_tot, dim_tot), dtype=complex)
                        for y in Sz:
                            idx = x * M + y
                            Px_A[idx * dS : (idx + 1) * dS, idx * dS : (idx + 1) * dS] = np.eye(dS)
                        Z_xi_z += Px_A @ xi_z @ Px_A
                    H_XE = vn_entropy(Z_xi_z) - vn_entropy(xi_z)

                    pxy_z = np.zeros((M2, M2))
                    for ix, x in enumerate(Sz):
                        for iy, y in enumerate(Sz):
                            idx = x * M + y
                            pxy_z[ix, iy] = float(np.real(np.trace(xi_z[idx * dS : (idx + 1) * dS, idx * dS : (idx + 1) * dS])))
                    H_XY = 0.0
                    for iy in range(M2):
                        py_v = pxy_z[:, iy].sum()
                        if py_v > 1e-14:
                            pr = pxy_z[:, iy] / py_v
                            pr = pr[pr > 1e-15]
                            H_XY += py_v * float(-np.sum(pr * np.log2(pr)))

                    fano_ub = h2(1.0 - az) + (1.0 - az) * math.log2(M2 - 1)
                    d2_lb = D2(qz, az / M2)
                    assert H_XE + 1e-10 >= d2_lb
                    assert H_XY <= fano_ub + 1e-10
                    avg_dw += pz * (H_XE - H_XY) / len(perms)
                    avg_d2f += pz * (d2_lb - fano_ub) / len(perms)

            diff_op = (Pi_z_sum - Pi_M + (Pi_z_sum - Pi_M).conj().T) / 2.0
            assert np.linalg.eigvalsh(diff_op).min() > -1e-13

        expected_P_sum = P_agree + ((M2 - 1) / (M - 1)) * (np.eye(dim_tot) - P_agree)
        assert np.linalg.norm(avg_P_sum - expected_P_sum) < 1e-12
        bar_Delta = ((M2 - 1) / (M - 1)) * (1.0 - p_agree)
        bar_PA = p_agree + bar_Delta
        assert abs(avg_PA - bar_PA) < 1e-12 and abs(avg_A - p_agree) < 1e-12 and avg_Q + 1e-12 >= q

        thm1_rhs = bar_PA * (
            D2(q / bar_PA, p_agree / (bar_PA * M2))
            - h2(bar_Delta / bar_PA)
            - (bar_Delta / bar_PA) * math.log2(M2 - 1)
        )
        assert avg_dw + 1e-10 >= avg_d2f and avg_d2f + 1e-10 >= thm1_rhs
        if w_gam > 0.8:
            assert thm1_rhs > 0.0
        print(f"  PASS (M={M}, M1={M1}, M2={M2}, dS={dS}): q={q:.4f}, p_ag={p_agree:.4f}, "
              f"E[DW]={avg_dw:.4f} >= E[D2-Fano]={avg_d2f:.4f} >= Thm1_RHS={thm1_rhs:.4f}")

    # 2c. Verify scalar inequalities on dense grid
    inv_ln2 = 1.0 / math.log(2.0)
    for x in np.linspace(1e-6, 1.0, 250):
        for y in np.linspace(1e-6, float(x) * 0.9999, 25):
            assert D2(float(x), float(y)) + 1e-12 >= float(x) * math.log2(float(x) / float(y)) - float(x) * inv_ln2
    for P in np.linspace(1e-4, 1.0, 200):
        for frac in np.linspace(1e-4, 1.0, 100):
            Delta = float(P * frac)
            assert float(P) * h2(Delta / float(P)) <= Delta * math.log2(1.0 / Delta) + Delta * inv_ln2 + 1e-12

    # 2d. Verify r-copy witness K_D(xi^{ox r}) > 0 whenever q > sqrt(p_agree / M)
    for M, p_ag, q in [(2, 0.8, 0.65), (3, 0.7, 0.50), (5, 0.5, 0.33), (6, 0.9, 0.40)]:
        gamma = (q * q * M) / p_ag
        assert gamma > 1.0
        found_r = None
        for r in range(1, 2000):
            qr, par = q ** r, p_ag ** r
            if qr <= 0.0:
                break
            a_r = math.ceil(math.log((4.0 * r * math.log2(M)) / qr, M))
            if a_r >= r:
                continue
            M1, M2 = M ** a_r, M ** (r - a_r)
            if qr * M2 < par or (1.0 / M1) >= (1.0 / math.e):
                continue
            pos = qr * (math.log2((qr * M2) / par) - inv_ln2)
            neg = (1.0 / M1) * (r * math.log2(M) + inv_ln2)
            if pos > neg:
                found_r = r
                break
        assert found_r is not None
        print(f"  PASS r-copy witness (M={M}, p_ag={p_ag}, q={q}, gamma={gamma:.3f}): K_D(xi^ox r)>0 at r={found_r}")


# ==============================================================================
# TEST 3: Theorems 2 & 3 -- Winter continuity of E_Z, linear mixture bound,
#                           and PC-2384 zero-key bound vs published bounds
# ==============================================================================
def test_theorems_2_and_3():
    print("[Test 3] Theorems 2 & 3: Winter continuity of E_Z, linear mixture bound & PC-2384 zero-key bound")

    # 3a. Verify monotonicity of g_winter(x) on [0, 2]
    xs = np.linspace(0.0, 2.0, 500)
    gs = [g_winter(float(x)) for x in xs]
    assert all(gs[i + 1] > gs[i] for i in range(len(gs) - 1))

    # 3b. Test both full-rank and rank-deficient (rho, sigma, tau_0)
    cases = [
        (2, 2, 4, 4),  # full rank
        (2, 3, 3, 2),  # rank-deficient
        (3, 3, 4, 3),  # rank-deficient
        (3, 4, 5, 4),  # rank-deficient
    ]
    for dA, dB, r_rho, r_sig in cases:
        d = min(dA, dB)
        sigma = random_state(dA * dB, rank=r_sig)
        rho = 0.85 * sigma + 0.15 * random_state(dA * dB, rank=r_rho)
        diff = (rho - sigma + (rho - sigma).conj().T) / 2.0
        evals, evecs = np.linalg.eigh(diff)
        pos_part = (evecs * np.maximum(evals, 0.0)) @ evecs.conj().T
        neg_part = (evecs * np.maximum(-evals, 0.0)) @ evecs.conj().T
        delta = float(np.real(np.trace(pos_part)))
        gamma_p = pos_part / delta
        gamma_m = neg_part / delta
        p = delta / (1.0 + delta)
        omega = (1.0 - p) * rho + p * gamma_m
        assert np.linalg.norm(omega - ((1.0 - p) * sigma + p * gamma_p)) < 1e-13

        tau_sep = schmidt_dephase_separable(gamma_p, dA, dB)
        D_gp = q_rel_ent(gamma_p, tau_sep)
        assert D_gp <= math.log2(d) + 1e-10

        # Rank-deficient reference tau_0 = sigma itself (simulating sigma in Z, so D(sigma||tau_0)=0)
        omega_0_zero = (1.0 - p) * sigma + p * tau_sep
        D_rho_w0_zero = q_rel_ent(rho, omega_0_zero)
        winter_ub = delta * math.log2(d) + g_winter(delta)
        assert D_rho_w0_zero <= winter_ub + 1e-9

        # General reference tau_0 with supp(sigma) subset supp(tau_0)
        tau_0 = 0.9 * sigma + 0.1 * (np.eye(dA * dB) / (dA * dB))
        omega_0 = (1.0 - p) * tau_0 + p * tau_sep
        lhs_id = (1.0 - p) * q_rel_ent(rho, omega_0) + p * q_rel_ent(gamma_m, omega_0) - q_rel_ent(omega, omega_0)
        rhs_id = vn_entropy(omega) - (1.0 - p) * vn_entropy(rho) - p * vn_entropy(gamma_m)
        assert abs(lhs_id - rhs_id) < 1e-9 and rhs_id <= h2(p) + 1e-10
        assert q_rel_ent(rho, omega_0) - q_rel_ent(sigma, tau_0) <= winter_ub + 1e-9

        # Linear mixture bound check: rho_mix = (1-lam)*sigma + lam*tau
        tau_mix = random_state(dA * dB, rank=2)
        tau_mix_sep = schmidt_dephase_separable(tau_mix, dA, dB)
        lam = 0.08
        rho_mix = (1.0 - lam) * sigma + lam * tau_mix
        w0_mix = (1.0 - lam) * sigma + lam * tau_mix_sep
        D_mix = q_rel_ent(rho_mix, w0_mix)
        assert D_mix <= lam * math.log2(d) + 1e-10

        print(f"  PASS ({dA}x{dB}, ranks {r_rho}/{r_sig}, delta={delta:.4f}): "
              f"D(rho||w0)={D_rho_w0_zero:.4f} <= Winter_UB={winter_ub:.4f}, D_mix={D_mix:.4f} <= lam*log d={lam*math.log2(d):.4f}")

    # 3c. Numerical comparison of zero-key continuity bounds vs delta
    print("  Comparison of zero-key bounds on K_D(rho) when K_D(sigma)=0 (vs trace distance delta):")
    print("    (d,  delta)     | Ours: 2*(d*log d+g(d)) | 2*Blakaj(N=d^2) | 2*kappa_SS | 8*sqrt(d)log d+8h2")
    for d in [4, 16]:
        N = d * d
        for delta in [1e-4, 1e-3, 1e-2, 5e-2]:
            b_ours = 2.0 * (delta * math.log2(d) + g_winter(delta))
            b_blakaj = 2.0 * (delta * math.log2(N - 1) + h2(delta) + delta * math.log2(N / delta) - math.log2(1.0 - delta))
            b_ss = 2.0 * kappa_SS(delta, d)
            b_ss_s = 8.0 * math.sqrt(delta) * math.log2(d) + 8.0 * h2(math.sqrt(delta))
            assert b_ours < b_blakaj and b_ours < b_ss and b_ours < b_ss_s
            print(f"    ({d:2d}, {delta:7.4f})   | {b_ours:22.6f} | {b_blakaj:15.6f} | {b_ss:10.6f} | {b_ss_s:18.6f}")

    # 3d. Numerical comparison for PC-2384 zero-key bound vs CMI iota = I(a:BB'|A'')
    print("  Comparison for PC-2384 when K_D(A'':BB')=0 (vs CMI iota in bits, d=8):")
    print("    iota     | delta(iota) | Ours B_zero(iota, 8) | 2*kappa_SS(delta(iota), 8)")
    for iota in [1e-6, 1e-4, 1e-2, 1e-1]:
        d_rec = delta_recovery(iota)
        d_fr = math.sqrt(1.0 - 2.0 ** (-iota))
        assert d_rec <= d_fr + 1e-15
        b_ours = min(math.log2(8), 2.0 * (d_rec * math.log2(8) + g_winter(d_rec)))
        b_ss_str = f"{2.0 * kappa_SS(d_rec, 8):.6f}" if d_rec < 1.0 / 16.0 else "N/A (delta>=1/16)"
        if d_rec < 1.0 / 16.0:
            assert b_ours < 2.0 * kappa_SS(d_rec, 8)
        print(f"    {iota:8.6f} | {d_rec:11.6f} | {b_ours:20.6f} | {b_ss_str}")


# ==============================================================================
# TEST 4: Theorem 4 -- Pure-shield bound, CMI separation & irreducible sharpening
# ==============================================================================
def test_theorem_4():
    print("[Test 4] Theorem 4: Pure-shield bound, CMI separation & irreducible Schmidt-twisted sharpening")

    dA, dB, dAp, dBp = 2, 2, 2, 2
    da, dApp = 2, 2
    for _ in range(10):
        phi = np.random.randn(dA * dB) + 1j * np.random.randn(dA * dB)
        phi /= np.linalg.norm(phi)
        chi = np.random.randn(dAp * dBp) + 1j * np.random.randn(dAp * dBp)
        chi /= np.linalg.norm(chi)
        UA, UB = random_unitary(dA), random_unitary(dB)
        U_twist = np.zeros((16, 16), dtype=complex)
        for i in range(dA):
            for j in range(dB):
                ket_ij = np.kron(UA[:, i], UB[:, j])
                U_twist += np.kron(np.outer(ket_ij, ket_ij.conj()), random_unitary(4))
        psi_ABApBp = U_twist @ np.kron(phi, chi)
        psi_AApBBp = psi_ABApBp.reshape(2, 2, 2, 2).transpose(0, 2, 1, 3).reshape(4, 4)
        psi_aAppBBp = (random_unitary(4) @ psi_AApBBp).reshape(-1)
        rho_full = np.outer(psi_aAppBBp, psi_aAppBBp.conj())

        dims = [da, dApp, 4]
        S_a = vn_entropy(partial_trace(rho_full, dims, [0]))
        S_App = vn_entropy(partial_trace(rho_full, dims, [1]))
        S_BBp = vn_entropy(partial_trace(rho_full, dims, [2]))
        S_aApp = vn_entropy(partial_trace(rho_full, dims, [0, 1]))
        S_AppBBp = vn_entropy(partial_trace(rho_full, dims, [1, 2]))
        I_cmi = S_aApp + S_AppBBp - S_App - vn_entropy(rho_full)
        loss_ub = S_BBp - max(0.0, S_BBp - S_AppBBp, S_App - S_AppBBp)
        assert loss_ub <= min(S_a, I_cmi) + 1e-11
    print("  PASS: 10 random pure-shield non-Schmidt twisted states satisfy Delta K_D <= min(S(a), I(a:BB'|A''))")

    # CMI separation on irreducible private bit: I(a:BB'|A'') = 0 vs I(a:BB'E|A'') = 2
    phi2 = np.array([1, 0, 0, 1], dtype=complex) / math.sqrt(2.0)
    psi_aABE = np.einsum("ij,kl->iklj", phi2.reshape(2, 2), phi2.reshape(2, 2)).reshape(16)
    rho_aABE = np.outer(psi_aABE, psi_aABE.conj())
    d4 = [2, 2, 2, 2]
    I_no_E = (
        vn_entropy(partial_trace(rho_aABE, d4, [0, 1]))
        + vn_entropy(partial_trace(rho_aABE, d4, [1, 2]))
        - vn_entropy(partial_trace(rho_aABE, d4, [1]))
        - vn_entropy(partial_trace(rho_aABE, d4, [0, 1, 2]))
    )
    I_with_E = (
        vn_entropy(partial_trace(rho_aABE, d4, [0, 1]))
        + vn_entropy(partial_trace(rho_aABE, d4, [1, 2, 3]))
        - vn_entropy(partial_trace(rho_aABE, d4, [1]))
        - vn_entropy(rho_aABE)
    )
    assert abs(I_no_E) < 1e-12 and abs(I_with_E - 2.0) < 1e-12
    print(f"  PASS: Irreducible private-bit separation: I(a:BB'|A'')={I_no_E:.2e}, I(a:BB'E|A'')={I_with_E:.6f}")

    # Sharpened Uhlmann+Winter bound vs arXiv:2107.10737 Prop. 3 (d_A = 2)
    print("  Irreducible Schmidt-twisted comparison (d_A = 2):")
    for iota in [1e-4, 1e-3, 1e-2, 5e-2]:
        d_fr = math.sqrt(1.0 - 2.0 ** (-iota))
        d_rec = delta_recovery(iota)
        b_2107 = 8.0 * d_fr * math.log2(2) + 4.0 * h2(d_fr)
        b_sharp = (d_rec + d_fr) * math.log2(2) + g_winter(d_rec) + g_winter(d_fr)
        assert b_sharp < b_2107
        print(f"    iota={iota:7.4f} | 2107.10737 Prop.3: {b_2107:.6f} | Sharpened Uhlmann+Winter: {b_sharp:.6f}")


if __name__ == "__main__":
    test_proposition_1()
    test_theorem_1()
    test_theorems_2_and_3()
    test_theorem_4()
    print("\nALL VERIFICATION TESTS PASSED.")
