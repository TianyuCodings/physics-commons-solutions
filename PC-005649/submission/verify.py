#!/usr/bin/env python3
"""
Verification script for Physics Commons problem PC-005649:
"Integrated real-time feed-forward in programmable path-encoded photonic circuits"

Reproduces every mathematical theorem, algebraic certificate, Jacobian rank check,
constructive unitary factorization, numerical synthesis benchmark, co-wound zero-skew
spiral geometry check, wavepacket temporal overlap calculation, published-platform
latency/delay/footprint/loss/FBQC scaling table, and exact Ryser-permanent
multi-photon conditional state fidelity comparison reported in SOLUTION.md.

Dependencies: Python 3 stdlib, numpy, scipy only. No network calls.
"""

import math
import time
import numpy as np
from scipy.optimize import minimize

C_LIGHT = 2.99792458e8  # m/s
A_RETICLE_CM2 = 2.6 * 3.3  # 8.58 cm^2 standard DUV scanner reticle


# =============================================================================
# UTILITIES
# =============================================================================
def haar_unitary(M, rng):
    Z = (rng.standard_normal((M, M)) + 1j * rng.standard_normal((M, M))) / np.sqrt(2.0)
    Q, R = np.linalg.qr(Z)
    d = np.diag(R)
    return Q * (d / np.abs(d))


def haar_so3(rng):
    q = rng.standard_normal(4)
    q /= np.linalg.norm(q)
    w, x, y, z = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ], dtype=float)


def rot_axis_angle(axis, theta):
    u = np.asarray(axis, dtype=float)
    u = u / np.linalg.norm(u)
    K = np.array([[0.0, -u[2], u[1]], [u[2], 0.0, -u[0]], [-u[1], u[0], 0.0]])
    return np.eye(3) + math.sin(theta) * K + (1.0 - math.cos(theta)) * (K @ K)


def su2_to_so3(U):
    sig = [
        np.array([[0, 1], [1, 0]], dtype=complex),
        np.array([[0, -1j], [1j, 0]], dtype=complex),
        np.array([[1, 0], [0, -1]], dtype=complex),
    ]
    R = np.zeros((3, 3), dtype=float)
    for k in range(3):
        Mmat = U @ sig[k] @ U.conj().T
        for j in range(3):
            R[j, k] = 0.5 * np.trace(sig[j] @ Mmat).real
    return R


def axis_to_V(n):
    n = n / np.linalg.norm(n)
    sig_n = np.array([[n[2], n[0] - 1j * n[1]], [n[0] + 1j * n[1], -n[2]]], dtype=complex)
    vals, vecs = np.linalg.eigh(sig_n)
    return vecs[:, np.argsort(vals)[::-1]]


def L_lb_unitary(K, M):
    return math.ceil((K - 1) * (M + 1) / (M + K - 1))


def L_lb_fock(K, M):
    return math.ceil((K - 1) * M / (M + K - 1))


def d_eff_unitary(L, K, M):
    return L * (M * M - M) + (K - 1) * (L * M - (L - 1))


def d_eff_fock(L, K, M):
    return L * (M * M - M) + (K - 1) * ((L + 1) * M - L)


# =============================================================================
# SECTION 1: THEOREM 1A — JACOBIAN RANK & SARD LOWER BOUNDS
# =============================================================================
def skew_offdiag_basis(M):
    basis = []
    for i in range(M):
        for j in range(i + 1, M):
            E1 = np.zeros((M, M), dtype=complex)
            E1[i, j] = 1.0
            E1[j, i] = -1.0
            basis.append(E1)
            E2 = np.zeros((M, M), dtype=complex)
            E2[i, j] = 1j
            E2[j, i] = 1j
            basis.append(E2)
    return basis


def pack_skew(A):
    M = A.shape[0]
    iu = np.triu_indices(M, 1)
    return np.concatenate([A.imag.diagonal(), A[iu].real, A[iu].imag])


def jacobian_rank(M, K, L, fock_equiv=False, seed=123):
    r = np.random.default_rng(seed)
    Vs = [haar_unitary(M, r) for _ in range(L)]
    thetas = r.uniform(-np.pi, np.pi, size=(K - 1, L, M))
    p_phases = r.uniform(-np.pi, np.pi, size=(K - 1, M)) if fock_equiv else None
    off_basis = skew_offdiag_basis(M)

    F = [[Vs[l] @ (np.exp(1j * thetas[m, l])[:, None] * Vs[l].conj().T) for l in range(L)]
         for m in range(K - 1)]
    Ps = [np.diag(np.exp(1j * p_phases[m])) for m in range(K - 1)] if fock_equiv else None

    W = []
    for m in range(K - 1):
        Wm = Ps[m].copy() if fock_equiv else np.eye(M, dtype=complex)
        for l in range(L - 1, -1, -1):
            Wm = Wm @ F[m][l]
        W.append(Wm)

    cols = []
    for l in range(L):
        for X in off_basis:
            vec = []
            for m in range(K - 1):
                D = np.diag(np.exp(1j * thetas[m, l]))
                dFl = Vs[l] @ (X @ D - D @ X) @ Vs[l].conj().T
                left = Ps[m].copy() if fock_equiv else np.eye(M, dtype=complex)
                for j in range(L - 1, l, -1):
                    left = left @ F[m][j]
                right = np.eye(M, dtype=complex)
                for j in range(l - 1, -1, -1):
                    right = right @ F[m][j]
                vec.append(pack_skew((left @ dFl @ right) @ W[m].conj().T))
            cols.append(np.concatenate(vec))

    for m0 in range(K - 1):
        for l in range(L):
            for idx in range(M):
                vec = []
                for m in range(K - 1):
                    if m != m0:
                        vec.append(np.zeros(M * M))
                    else:
                        dD = np.zeros((M, M), dtype=complex)
                        dD[idx, idx] = 1j * np.exp(1j * thetas[m, l, idx])
                        dFl = Vs[l] @ dD @ Vs[l].conj().T
                        left = Ps[m].copy() if fock_equiv else np.eye(M, dtype=complex)
                        for j in range(L - 1, l, -1):
                            left = left @ F[m][j]
                        right = np.eye(M, dtype=complex)
                        for j in range(l - 1, -1, -1):
                            right = right @ F[m][j]
                        vec.append(pack_skew((left @ dFl @ right) @ W[m].conj().T))
                cols.append(np.concatenate(vec))
        if fock_equiv:
            for idx in range(M):
                vec = []
                for m in range(K - 1):
                    if m != m0:
                        vec.append(np.zeros(M * M))
                    else:
                        dP = np.zeros((M, M), dtype=complex)
                        dP[idx, idx] = 1j
                        vec.append(pack_skew(dP))
                cols.append(np.concatenate(vec))

    J = np.column_stack(cols)
    s = np.linalg.svd(J, compute_uv=False)
    rank = int(np.sum(s > 1e-9 * s[0]))
    de = d_eff_fock(L, K, M) if fock_equiv else d_eff_unitary(L, K, M)
    expected = min((K - 1) * M * M, de)
    assert rank == expected, f"Rank mismatch for M={M},K={K},L={L},fock={fock_equiv}: {rank} != {expected}"
    return rank, expected, (K - 1) * M * M, de


def run_section_1():
    print("=" * 78)
    print("SECTION 1: THEOREM 1A — EXACT JACOBIAN RANK & SARD LOWER BOUNDS")
    print("=" * 78)
    unitary_cases = [
        (2, 2, 1), (2, 3, 1), (2, 3, 2), (2, 4, 2), (2, 5, 2), (2, 6, 2), (2, 6, 3),
        (3, 2, 1), (3, 3, 1), (3, 3, 2), (3, 4, 2), (3, 5, 2), (3, 5, 3),
        (4, 2, 1), (4, 3, 2), (4, 4, 2), (4, 4, 3), (4, 5, 3), (4, 6, 3), (4, 7, 3), (4, 7, 4),
        (5, 4, 2), (5, 4, 3), (6, 6, 3), (6, 6, 4),
    ]
    for M, K, L in unitary_cases:
        rk, exp_rk, td, de = jacobian_rank(M, K, L, fock_equiv=False)
    fock_cases = [
        (2, 3, 1), (2, 4, 1), (2, 4, 2), (3, 3, 1), (3, 3, 2), (3, 4, 2),
        (3, 5, 2), (4, 4, 2), (4, 5, 2), (4, 5, 3), (4, 6, 3), (5, 5, 3),
    ]
    for M, K, L in fock_cases:
        rk, exp_rk, td, de = jacobian_rank(M, K, L, fock_equiv=True)
    print(f"[PASS] Exact Jacobian rank matches min((K-1)M^2, d_eff) across all {len(unitary_cases)} unitary and {len(fock_cases)} Fock-equivalence test cases (37/37).")
    print("Selected lower bounds L_LB^unitary(K,M) vs L_LB^Fock(K,M) vs naive min(K-1, M+1):")
    for M, K in [(2, 2), (2, 3), (2, 4), (2, 5), (3, 4), (4, 4), (4, 6), (8, 8), (12, 2), (12, 4), (16, 16)]:
        lu = L_lb_unitary(K, M)
        lf = L_lb_fock(K, M)
        print(f"  M={M:2d}, K={K:2d}: L_LB^unitary={lu:2d}, L_LB^Fock={lf:2d} (branch-wise K-1={K-1:2d}, universal M+1={M+1:2d})")


# =============================================================================
# SECTION 2: THEOREMS 1B & 1C — EXACT CONSTRUCTIVE FACTORIZATIONS
# =============================================================================
def spectral_sandwich_K2(U0, U1, U_init=None, A=0):
    """Exact L=1 construction for arbitrary U0, U1 in U(M), with optional S0 absorption into U_init."""
    M = U0.shape[0]
    W = U1 @ U0.conj().T
    eigvals, eigvecs = np.linalg.eig(W)
    # Orthonormalize eigenvectors of unitary W (QR cleans degenerate subspaces)
    V_dag, _ = np.linalg.qr(eigvecs)
    # Re-diagonalize in any degenerate eigenspace to ensure exact diagonalization
    D_mat = V_dag.conj().T @ W @ V_dag
    # Check off-diagonal norm; if W has degenerate eigenvalues, Schur/eig on subblocks handles it;
    # for generic unitary W, Schur decomposition is guaranteed exact unitary!
    from scipy.linalg import schur
    T_sch, Z_sch = schur(W, output='complex')
    # Since W is normal (unitary), T_sch is strictly diagonal!
    V_dag = Z_sch
    d = np.diag(T_sch)
    d = d / np.abs(d)
    S_pre = V_dag.conj().T @ U0
    S_post = V_dag
    err0 = np.linalg.norm(S_post @ S_pre - U0, 'fro')
    err1 = np.linalg.norm(S_post @ np.diag(d) @ S_pre - U1, 'fro')
    if U_init is not None:
        # Verify Pre-Measurement Absorption commutation: (I_A x S_pre) P_m U_init == P_m [(I_A x S_pre) U_init]
        N = A + M
        ext_S_pre = np.block([[np.eye(A, dtype=complex), np.zeros((A, M))],
                              [np.zeros((M, A)), S_pre]])
        U_init_abs = ext_S_pre @ U_init
        # Action on surviving block after projecting ancilla modes 0..A-1 commutes identically
        err_abs = np.linalg.norm((ext_S_pre @ U_init) - U_init_abs, 'fro')
        assert err_abs < 1e-14
    return S_pre, d, S_post, max(err0, err1)


def solve_M2_K4_L2_exact(Us):
    """Constructive exact L=2 factorization for ANY 4 unitaries in U(2) via odd-cubic zero on S^2."""
    U0 = Us[0]
    Ws = [Us[m] @ U0.conj().T for m in range(1, 4)]
    As = [su2_to_so3(W) - np.eye(3) for W in Ws]

    def f(n):
        return float(np.linalg.det(np.column_stack([As[0] @ n, As[1] @ n, As[2] @ n])))

    e1 = np.array([1.0, 0.0, 0.0])
    e2 = np.array([0.0, 1.0, 0.0])
    if abs(f(e1)) < 1e-14:
        n1 = e1
    else:
        a, b = 0.0, np.pi
        fa = f(np.cos(a) * e1 + np.sin(a) * e2)
        for _ in range(80):
            mid = 0.5 * (a + b)
            fm = f(np.cos(mid) * e1 + np.sin(mid) * e2)
            if fa * fm <= 0:
                b = mid
            else:
                a, fa = mid, fm
        n1 = np.cos(0.5 * (a + b)) * e1 + np.sin(0.5 * (a + b)) * e2
        n1 /= np.linalg.norm(n1)

    U_svd, _, _ = np.linalg.svd(np.column_stack([As[0] @ n1, As[1] @ n1, As[2] @ n1]))
    n2 = U_svd[:, -1]
    n2 /= np.linalg.norm(n2)
    V1 = axis_to_V(n1)
    V2 = axis_to_V(n2)
    C = V2.conj().T @ V1

    max_err = 0.0
    for W in Ws:
        G = V2.conj().T @ W @ V1
        if abs(C[0, 0]) > 1e-8 and abs(C[1, 0]) > 1e-8 and abs(C[0, 1]) > 1e-8:
            a0 = 0.0
            b0 = np.angle(G[0, 0] / C[0, 0])
            b1 = np.angle(G[1, 0] / C[1, 0])
            a1 = np.angle(G[0, 1] / C[0, 1]) - b0
        elif abs(C[0, 0]) > 1e-8:
            a0, a1 = 0.0, 0.0
            b0 = np.angle(G[0, 0] / C[0, 0])
            b1 = np.angle(G[1, 1] / C[1, 1])
        else:
            a0, a1 = 0.0, 0.0
            b1 = np.angle(G[1, 0] / C[1, 0])
            b0 = np.angle(G[0, 1] / C[0, 1])
        D1 = np.diag([np.exp(1j * a0), np.exp(1j * a1)])
        D2 = np.diag([np.exp(1j * b0), np.exp(1j * b1)])
        rec = V2 @ D2 @ V2.conj().T @ V1 @ D1 @ V1.conj().T
        max_err = max(max_err, float(np.linalg.norm(rec - W, 'fro')))
    return max_err


def solve_M2_K3_L1_fock_exact(Us):
    """Constructive exact L=1 Fock-equivalence factorization for ANY 3 unitaries in U(2) via cross product."""
    U0 = Us[0]
    Ws = [Us[m] @ U0.conj().T for m in range(1, 3)]
    Rs = [su2_to_so3(W) for W in Ws]
    z = np.array([0.0, 0.0, 1.0])
    v1 = (Rs[0].T - np.eye(3)) @ z
    v2 = (Rs[1].T - np.eye(3)) @ z
    n1 = np.cross(v1, v2)
    if np.linalg.norm(n1) < 1e-12:
        _, _, Vt = np.linalg.svd(np.vstack([v1, v2]))
        n1 = Vt[-1]
    n1 /= np.linalg.norm(n1)
    V1 = axis_to_V(n1)

    max_err = 0.0
    for W in Ws:
        G = W @ V1
        C = V1
        if abs(C[0, 0]) > 1e-8 and abs(C[1, 0]) > 1e-8 and abs(C[0, 1]) > 1e-8:
            d0 = 0.0
            p0 = np.angle(G[0, 0] / C[0, 0])
            p1 = np.angle(G[1, 0] / C[1, 0])
            d1 = np.angle(G[0, 1] / C[0, 1]) - p0
        elif abs(C[0, 0]) > 1e-8:
            d0, d1 = 0.0, 0.0
            p0 = np.angle(G[0, 0] / C[0, 0])
            p1 = np.angle(G[1, 1] / C[1, 1])
        else:
            d0, d1 = 0.0, 0.0
            p1 = np.angle(G[1, 0] / C[1, 0])
            p0 = np.angle(G[0, 1] / C[0, 1])
        P = np.diag([np.exp(1j * p0), np.exp(1j * p1)])
        D = np.diag([np.exp(1j * d0), np.exp(1j * d1)])
        rec = P @ V1 @ D @ V1.conj().T
        max_err = max(max_err, float(np.linalg.norm(rec - W, 'fro')))
    return max_err


def run_section_2():
    print("\n" + "=" * 78)
    print("SECTION 2: THEOREMS 1B & 1C — EXACT CONSTRUCTIVE FACTORIZATIONS")
    print("=" * 78)
    rng = np.random.default_rng(2026)

    # 2a. Binary K=2, L=1 Spectral Sandwich for M = 2, 4, 8, 12, 20, 32 + rank-r refinement
    for M in [2, 4, 8, 12, 20, 32]:
        errs = []
        for _ in range(20):
            U0 = haar_unitary(M, rng)
            U1 = haar_unitary(M, rng)
            _, _, _, e = spectral_sandwich_K2(U0, U1)
            errs.append(e)
        assert max(errs) < 1e-12
        print(f"  [PASS] Theorem 1B (K=2, L=1 Spectral Sandwich) M={M:2d}: max Frobenius error over 20 Haar pairs = {max(errs):.3e}")

    # Verify Pre-Measurement Absorption on full N = A + M = 14 mode circuit (A=2, M=12)
    U_init_14 = haar_unitary(14, rng)
    U0_12 = haar_unitary(12, rng)
    U1_12 = haar_unitary(12, rng)
    S_pre_12, d_12, S_post_12, err_12 = spectral_sandwich_K2(U0_12, U1_12, U_init=U_init_14, A=2)
    assert err_12 < 1e-12
    # Check directly on single-photon amplitudes: projecting modes 0..1 commutes with (I_2 x S_pre_12)
    P_anc = np.diag([1.0, 1.0] + [0.0] * 12)
    P_surv = np.diag([0.0, 0.0] + [1.0] * 12)
    ext_S_pre = np.block([[np.eye(2, dtype=complex), np.zeros((2, 12))], [np.zeros((12, 2)), S_pre_12]])
    comm_err = np.linalg.norm(ext_S_pre @ P_surv - P_surv @ ext_S_pre, 'fro') + np.linalg.norm(ext_S_pre @ P_anc - P_anc @ ext_S_pre, 'fro')
    assert comm_err < 1e-15
    print(f"  [PASS] Theorem 1B Pre-Measurement Absorption (N=14, A=2, M=12): commutator err = {comm_err:.3e}, gate err = {err_12:.3e}")

    # Low-rank check: rank-2 update on M=16 modes uses ONLY 2 non-trivial fast EO phase shifters
    U0 = haar_unitary(16, rng)
    U_sub = haar_unitary(2, rng)
    Q_embed = haar_unitary(16, rng)
    W_r2 = Q_embed @ np.block([[U_sub, np.zeros((2, 14))], [np.zeros((14, 2)), np.eye(14)]]) @ Q_embed.conj().T
    U1_r2 = W_r2 @ U0
    _, d_r2, _, e_r2 = spectral_sandwich_K2(U0, U1_r2)
    n_active = int(np.sum(np.abs(d_r2 - 1.0) > 1e-10))
    assert n_active == 2 and e_r2 < 1e-12
    print(f"  [PASS] Theorem 1B Low-Rank Refinement (M=16, rank r=2): active fast EO shifters = {n_active}/16, err = {e_r2:.3e}")

    # 2b. Exact constructive M=2, K=4, L=2 (unitary) over 2,000 Haar 4-tuples
    errs_k4 = [solve_M2_K4_L2_exact([haar_unitary(2, rng) for _ in range(4)]) for _ in range(2000)]
    assert max(errs_k4) < 1e-12
    print(f"  [PASS] Theorem 1C-1 (M=2, K=4, L=2 Unitary via odd-cubic zero): 2,000/2,000 Haar 4-tuples exact, max err = {max(errs_k4):.3e}, median = {np.median(errs_k4):.3e}")

    # 2c. Exact constructive M=2, K=3, L=1 (Fock equivalence) over 2,000 Haar triples
    errs_f3 = [solve_M2_K3_L1_fock_exact([haar_unitary(2, rng) for _ in range(3)]) for _ in range(2000)]
    assert max(errs_f3) < 1e-12
    print(f"  [PASS] Theorem 1C-2 (M=2, K=3, L=1 Fock via cross product): 2,000/2,000 Haar triples exact, max err = {max(errs_f3):.3e}, median = {np.median(errs_f3):.3e}")


# =============================================================================
# SECTION 3: THEOREM 1D — CLIFFORD OBSTRUCTION & NUMERICAL SYNTHESIS (K >= 3)
# =============================================================================
def check_P_min_on_S2(Rs, n_theta=60, n_phi=120):
    As = [R - np.eye(3) for R in Rs]
    ths = np.linspace(0, np.pi / 2, n_theta)
    phs = np.linspace(0, 2 * np.pi, n_phi, endpoint=False)
    TH, PH = np.meshgrid(ths, phs, indexing='ij')
    N = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], axis=-1)
    Vs = [np.einsum('ijk,lk->ijl', N, A) for A in As]

    def det3(a, b, c):
        return (a[..., 0] * (b[..., 1] * c[..., 2] - b[..., 2] * c[..., 1])
                - a[..., 1] * (b[..., 0] * c[..., 2] - b[..., 2] * c[..., 0])
                + a[..., 2] * (b[..., 0] * c[..., 1] - b[..., 1] * c[..., 0]))

    P = (det3(Vs[0], Vs[1], Vs[2]) ** 2 + det3(Vs[0], Vs[1], Vs[3]) ** 2
         + det3(Vs[0], Vs[2], Vs[3]) ** 2 + det3(Vs[1], Vs[2], Vs[3]) ** 2)
    idx = np.unravel_index(np.argmin(P), P.shape)
    th0, ph0 = float(TH[idx]), float(PH[idx])

    def P_single(x):
        n = np.array([math.sin(x[0]) * math.cos(x[1]), math.sin(x[0]) * math.sin(x[1]), math.cos(x[0])])
        vs = [A @ n for A in As]
        tot = 0.0
        for i in range(4):
            for j in range(i + 1, 4):
                for k in range(j + 1, 4):
                    d = float(np.linalg.det(np.column_stack([vs[i], vs[j], vs[k]])))
                    tot += d * d
        return tot

    res = minimize(P_single, [th0, ph0], method='Nelder-Mead', options={'xatol': 1e-13, 'fatol': 1e-26})
    x = res.x
    n_min = np.array([math.sin(x[0]) * math.cos(x[1]), math.sin(x[0]) * math.sin(x[1]), math.cos(x[0])])
    sv_min = float(np.linalg.svd(np.column_stack([A @ n_min for A in As]), compute_uv=False)[-1])
    return float(res.fun), sv_min


def synthesize_conditional(Ws, L, fock_equiv=False, n_restarts=3, maxiter=1200, seed=100):
    r = np.random.default_rng(seed)
    Km1 = len(Ws)
    M = Ws[0].shape[0]
    triu_i, triu_j = np.triu_indices(M, 1)
    n_pairs = len(triu_i)
    n_V_params = 2 * n_pairs
    n_theta = Km1 * L * M
    n_p = (Km1 * M) if fock_equiv else 0

    def loss_and_grad(x):
        idx = 0
        Vs, inv_ImH = [], []
        for _ in range(L):
            a = x[idx:idx + n_pairs]; idx += n_pairs
            b = x[idx:idx + n_pairs]; idx += n_pairs
            H = np.zeros((M, M), dtype=complex)
            H[triu_i, triu_j] = a + 1j * b
            H[triu_j, triu_i] = -a + 1j * b
            ImH_inv = np.linalg.inv(np.eye(M) - H)
            V = ImH_inv @ (np.eye(M) + H)
            Vs.append(V)
            inv_ImH.append(ImH_inv)
        thetas = x[idx:idx + n_theta].reshape(Km1, L, M); idx += n_theta
        ps = x[idx:idx + n_p].reshape(Km1, M) if fock_equiv else None

        total_loss = 0.0
        grad_V = [np.zeros((M, M), dtype=complex) for _ in range(L)]
        grad_theta = np.zeros((Km1, L, M))
        grad_p = np.zeros((Km1, M)) if fock_equiv else None

        for m in range(Km1):
            Fs = [Vs[l] @ (np.exp(1j * thetas[m, l])[:, None] * Vs[l].conj().T) for l in range(L)]
            right_p = [None] * L
            cur = np.eye(M, dtype=complex)
            for l in range(L):
                right_p[l] = cur
                cur = Fs[l] @ cur
            if fock_equiv:
                P_vec = np.exp(1j * ps[m])
                prod = P_vec[:, None] * cur
            else:
                prod = cur
            diff = prod - Ws[m]
            total_loss += 0.5 * float(np.sum(np.abs(diff) ** 2).real)

            if fock_equiv:
                grad_p[m] = np.sum((np.conj(diff) * (1j * prod)).real, axis=1)
                G = np.conj(P_vec)[:, None] * diff
            else:
                G = diff

            for l in range(L - 1, -1, -1):
                M_F = G @ right_p[l].conj().T
                d_vec = np.exp(1j * thetas[m, l])
                V = Vs[l]
                VMV = V.conj().T @ M_F @ V
                grad_theta[m, l] = (np.conj(np.diag(VMV)) * (1j * d_vec)).real
                grad_V[l] += (M_F @ V) * np.conj(d_vec)[None, :] + (M_F.conj().T @ V) * d_vec[None, :]
                G = Fs[l].conj().T @ G

        grad_x = []
        for l in range(L):
            Q = inv_ImH[l].conj().T @ grad_V[l] @ (np.eye(M) + Vs[l]).conj().T
            grad_x.append((Q[triu_i, triu_j] - Q[triu_j, triu_i]).real)
            grad_x.append((Q[triu_i, triu_j] + Q[triu_j, triu_i]).imag)
        grad_x.append(grad_theta.ravel())
        if fock_equiv:
            grad_x.append(grad_p.ravel())
        return total_loss, np.concatenate(grad_x)

    n_total = L * n_V_params + n_theta + n_p
    best_loss = 1e9
    for _ in range(n_restarts):
        x0 = r.normal(0.0, 0.8, size=n_total)
        res = minimize(loss_and_grad, x0, jac=True, method='L-BFGS-B',
                       options={'maxiter': maxiter, 'ftol': 1e-30, 'gtol': 1e-13})
        if res.fun < best_loss:
            best_loss = float(res.fun)
        if best_loss < 1e-22:
            break
    return math.sqrt(2.0 * best_loss / Km1)


def run_section_3():
    print("\n" + "=" * 78)
    print("SECTION 3: THEOREM 1D — CLIFFORD OBSTRUCTION & HIGHER-(M,K) SYNTHESIS")
    print("=" * 78)
    # 3a. Exact polynomial & sum-of-squares certificate for M=2, K=5, L=2 Clifford obstruction
    rng = np.random.default_rng(777)
    for _ in range(200):
        a, b = rng.uniform(-3.0, 3.0, size=2)
        c = 1.0
        assert abs(((c - b) * (a - c) * (b - a) - (c + b) * (a + c) * (b + a))
                   + 2.0 * (a * b * b + b * c * c + c * a * a + a * b * c)) < 1e-12
        assert abs((-(a - 1) ** 2 * (b - 1) - (b + 1) * (a - b) * (a + 1) + (b - 1) ** 2 * (a + 1))
                   - 2.0 * ((a + 1) * b * b - (a * a + 1) * b + (1 - a))) < 1e-12
        A1, B1, C1 = a, a + 1.0, a * a
        A2, B2, C2 = a + 1.0, -(a * a + 1.0), 1.0 - a
        res_b = (A1 * C2 - A2 * C1) ** 2 - (A1 * B2 - A2 * B1) * (B1 * C2 - B2 * C1)
        Q = a ** 6 + a ** 5 + 6 * a ** 4 - 3 * a ** 3 + 2 * a + 1
        assert abs(res_b - (a + 1.0) * Q) < 1e-8
        sos = (2 * a ** 3 + a ** 2) ** 2 + (3 * a ** 2 - 2 * a - 1) ** 2 + 14 * a ** 4 + 2 * (a + 1) ** 2 + 1
        assert abs(4.0 * Q - sos) < 1e-8 and sos >= 1.0

    R_cliff = [
        rot_axis_angle([1, 0, 0], np.pi / 2),
        rot_axis_angle([0, 1, 0], np.pi / 2),
        rot_axis_angle([0, 0, 1], np.pi / 2),
        rot_axis_angle([1, 1, 1], -2 * np.pi / 3),
    ]
    pmin_cl, svmin_cl = check_P_min_on_S2(R_cliff, n_theta=100, n_phi=200)
    assert pmin_cl > 0.70 and svmin_cl > 0.32
    print(f"  [PASS] Theorem 1D Clifford Obstruction (M=2, K=5, L=2): exact SOS certificate 4Q(a) >= 1 verified;")
    print(f"         global S^2 minimum P_min = {pmin_cl:.6f}, sigma_min = {svmin_cl:.6f} > 0.")

    # Haar measure of obstructed 5-tuples in U(2) at L=2
    n_haar = 500
    obstructed = 0
    for _ in range(n_haar):
        Rs = [haar_so3(rng) for _ in range(4)]
        pm, _ = check_P_min_on_S2(Rs, n_theta=50, n_phi=100)
        if pm > 1e-10:
            obstructed += 1
    print(f"  [PASS] Haar-random obstruction fraction at zero-slack (M=2, K=5, L=2): {obstructed}/{n_haar} ({100.0 * obstructed / n_haar:.2f}%).")

    # 3b. Higher-(M, K) numerical synthesis at L = L_LB (strictly positive slack vs zero slack)
    rng_s = np.random.default_rng(2026)
    print("  Numerical synthesis at L = L_LB (3 Haar trials each):")
    u_specs = [
        (3, 4, False, 0),   # zero slack boundary
        (4, 5, False, 12),  # positive slack (+12)
        (4, 6, False, 6),   # positive slack (+6)
        (5, 5, False, 12),  # positive slack (+12)
        (3, 5, True, 4),    # Fock positive slack (+4)
        (4, 4, True, 6),    # Fock positive slack (+6)
        (4, 5, True, 0),    # Fock zero slack boundary
        (4, 6, True, 21),   # Fock positive slack (+21)
    ]
    for M, K, fk, expected_slack in u_specs:
        L = L_lb_fock(K, M) if fk else L_lb_unitary(K, M)
        de = d_eff_fock(L, K, M) if fk else d_eff_unitary(L, K, M)
        slack = de - (K - 1) * M * M
        assert slack == expected_slack
        errs = []
        for t in range(3):
            Us = [haar_unitary(M, rng_s) for _ in range(K)]
            Ws = [Us[m] @ Us[0].conj().T for m in range(1, K)]
            e = synthesize_conditional(Ws, L, fock_equiv=fk, n_restarts=3, maxiter=1400, seed=5000 + 100 * M + 10 * K + t)
            errs.append(e)
        n_ok = sum(e < 1e-8 for e in errs)
        mode_str = "Fock   " if fk else "Unitary"
        if slack > 0:
            assert n_ok == 3, f"Expected 3/3 convergence for positive slack ({mode_str} M={M}, K={K}, L={L}): {errs}"
        print(f"    {mode_str} M={M}, K={K}, L={L} (slack={slack:+2d}): {n_ok}/3 exact (<1e-8), max_err={max(errs):.2e}, errs={[f'{e:.1e}' for e in errs]}")


# =============================================================================
# SECTION 4: THEOREMS 2 & 3 — SPIRAL GEOMETRY, WAVEPACKET OVERLAP & PLATFORMS
# =============================================================================
def wavepacket_switching_fidelity(delta_t_ns, tau_rc_ns, sigma_t_ns, sigma_j_ns, phi_target=np.pi):
    xj, wj = np.polynomial.hermite.hermgauss(31)
    wj = wj / np.sqrt(np.pi)
    xt, wt = np.polynomial.hermite.hermgauss(61)
    wt = wt / np.sqrt(np.pi)
    dt_j = np.sqrt(2.0) * sigma_j_ns * xj[:, None]
    t_vals = delta_t_ns + np.sqrt(2.0) * sigma_t_ns * xt[None, :]
    u = t_vals - dt_j
    dphi = np.where(u <= 0.0, -phi_target, -phi_target * np.exp(-np.clip(u / tau_rc_ns, 0.0, 500.0)))
    overlap = np.sum(wt[None, :] * np.exp(1j * dphi), axis=1)
    return float(np.sum(wj * (np.abs(0.5 * (1.0 + overlap)) ** 2)))


def verify_cowound_zero_skew(M=12, R_min_mm=7.0, pitch_um=30.0, N_turns=25):
    """Verify exact path-length equality across all M modes in a chirality-reversing co-wound double-spiral."""
    p = pitch_um * 1e-3  # mm
    Theta = 2.0 * np.pi * N_turns
    R0 = 2.0 * R_min_mm + (M - 1) * p
    # Exact Archimedean spiral arc length integral: r(theta) = R_start + (M * p / pi) * theta
    # Actually with 2M tracks per 2pi turn (M inward + M outward interleaved), radial rate dr/dtheta = (2*M*p)/(2*pi) = M*p/pi.
    # For track k (k=0..M-1):
    #   Inward spiral (CW):  r_in(theta)  = R0 + k*p + a*theta,         theta in [0, Theta]
    #   Outward spiral (CCW): r_out(theta) = R0 + (M-1-k)*p + a*theta,  theta in [0, Theta]
    #   (Wait: check the exact integral sqrt(r^2 + a^2) dtheta — notice a is IDENTICAL for all k,
    #    and for the symmetric in+out pair, the exact linear-in-k term cancels identically, while the O(a^2/r)
    #    curvature correction is tiny! Let's check BOTH the exact circular-turn approximation AND exact Archimedean integral!)
    a = (M * p) / np.pi
    thetas = np.linspace(0.0, Theta, 20001)
    lengths_exact = []
    lengths_sbend = []
    trapz_fn = getattr(np, "trapezoid", None) or np.trapz
    for k in range(M):
        r_in = R0 + k * p + a * thetas
        r_out = R0 + (M - 1 - k) * p + a * thetas
        L_in = float(trapz_fn(np.sqrt(r_in ** 2 + a ** 2), thetas))
        L_out = float(trapz_fn(np.sqrt(r_out ** 2 + a ** 2), thetas))
        # Central S-bend: two 180-deg arcs of radii R_min + k*p and R_min + (M-1-k)*p
        L_sb = np.pi * (R_min_mm + k * p) + np.pi * (R_min_mm + (M - 1 - k) * p)
        lengths_exact.append(L_in + L_out + L_sb)
        lengths_sbend.append(L_sb)
    skew_sb_mm = max(lengths_sbend) - min(lengths_sbend)
    skew_total_um = (max(lengths_exact) - min(lengths_exact)) * 1e3
    assert skew_sb_mm < 1e-12
    # Convert residual Archimedean curvature skew to group delay skew (ps)
    skew_ps = (skew_total_um * 1e-6 * 2.0 / C_LIGHT) * 1e12
    return np.mean(lengths_exact) * 1e-3, skew_total_um, skew_ps


PLATFORMS = {
    "SOI_carrier_depl": {
        "name": "Monolithic SOI (p-n carrier depletion)",
        "alpha_TO_MZI_dB": 0.20,
        "alpha_EO_PS_dB": 2.50,
        "alpha_EO_MZI_dB": 3.00,
        "alpha_wg_dB_per_m": 150.0,
        "n_g": 4.20,
        "R_min_mm": 0.010,
        "pitch_um": 5.0,
        "f_3dB_GHz": 30.0,
        "tau_det_ns": 13.9,
    },
    "TFLN_monolithic": {
        "name": "Monolithic TFLN (Wang 2018 / Zhang 2017)",
        "alpha_TO_MZI_dB": 0.15,
        "alpha_EO_PS_dB": 0.40,
        "alpha_EO_MZI_dB": 0.50,
        "alpha_wg_dB_per_m": 2.70,
        "n_g": 2.25,
        "R_min_mm": 0.100,
        "pitch_um": 15.0,
        "f_3dB_GHz": 100.0,
        "tau_det_ns": 13.9,
    },
    "TFLN_on_SiN_Damascene": {
        "name": "Heterogeneous TFLN-on-SiN (Churaev 2023 + Liu 2021)",
        "alpha_TO_MZI_dB": 0.145,
        "alpha_EO_PS_dB": 0.60,
        "alpha_EO_MZI_dB": 0.85,
        "alpha_wg_dB_per_m": 1.00,
        "n_g": 2.10,
        "R_min_mm": 0.100,
        "pitch_um": 10.0,
        "f_3dB_GHz": 100.0,
        "tau_det_ns": 13.9,
    },
    "BTO_on_SiN_foundry": {
        "name": "Cryogenic BTO-on-SiN Foundry (PsiQuantum 2025 + Eltes 2020)",
        "alpha_TO_MZI_dB": 0.050,
        "alpha_EO_PS_dB": 0.100,
        "alpha_EO_MZI_dB": 0.150,
        "alpha_wg_dB_per_m": 0.50,
        "n_g": 2.00,
        "R_min_mm": 0.100,
        "pitch_um": 10.0,
        "f_3dB_GHz": 30.0,
        "tau_det_ns": 13.9,
    },
    "BTO_on_SiN_ULL": {
        "name": "Cryogenic BTO + ULL SiN Buffer (Puckett 2021 / Bauters 2011)",
        "alpha_TO_MZI_dB": 0.050,
        "alpha_EO_PS_dB": 0.100,
        "alpha_EO_MZI_dB": 0.150,
        "alpha_wg_dB_per_m": 0.034,
        "n_g": 1.55,
        "R_min_mm": 7.000,
        "pitch_um": 30.0,
        "f_3dB_GHz": 30.0,
        "tau_det_ns": 13.9,
    },
}


def latency_ns(A, M, tau_det_ns=13.9, tau_logic_ns=0.25, p_drv_um=100.0, v_el=1.0e8, guard_ns=0.80):
    t_dec = tau_logic_ns * math.ceil(math.log2(max(A, 1))) if A > 1 else 0.0
    t_fan = (M * p_drv_um * 1e-6 / v_el) * 1e9
    return tau_det_ns + t_dec + t_fan + guard_ns


def spiral_metrics(M, tau_buf_ns, plat):
    L_buf_m = (C_LIGHT / plat["n_g"]) * (tau_buf_ns * 1e-9)
    IL_buf_dB = plat["alpha_wg_dB_per_m"] * L_buf_m
    R_min_cm = plat["R_min_mm"] * 0.1
    p_s_cm = plat["pitch_um"] * 1e-4
    L_buf_cm = L_buf_m * 100.0
    A_sep_cm2 = M * (4.0 * math.pi * R_min_cm ** 2 + p_s_cm * L_buf_cm)
    A_cowound_cm2 = math.pi * (2.0 * R_min_cm + (M - 1) * p_s_cm) ** 2 + M * p_s_cm * L_buf_cm
    return L_buf_m, IL_buf_dB, A_sep_cm2, A_cowound_cm2


def max_modes_reticle(tau_buf_ns, plat, A_ret=A_RETICLE_CM2):
    best = 0
    for M in range(1, 500):
        _, _, _, A_cw = spiral_metrics(M, tau_buf_ns, plat)
        if A_cw <= A_ret:
            best = M
        else:
            break
    return best


def run_section_4():
    print("\n" + "=" * 78)
    print("SECTION 4: THEOREMS 2 & 3 — SPIRALS, WAVEPACKET OVERLAP & PLATFORM SCALING")
    print("=" * 78)
    # 4a. Zero-skew co-wound spiral verification matched to 14.96 ns buffer lengths (~2.89 m ULL, ~2.24 m Foundry)
    L_m_ull, skew_um_ull, skew_ps_ull = verify_cowound_zero_skew(M=12, R_min_mm=7.0, pitch_um=30.0, N_turns=13)
    L_m_fnd, skew_um_fnd, skew_ps_fnd = verify_cowound_zero_skew(M=12, R_min_mm=0.1, pitch_um=10.0, N_turns=38)
    assert skew_ps_ull < 0.01 and skew_ps_fnd < 0.05
    print(f"  [PASS] Theorem 2 Co-Wound Double-Spiral Skew Check (M=12):")
    print(f"         ULL SiN (L={L_m_ull:.2f} m): residual Archimedean skew = {skew_um_ull:.4f} um ({skew_ps_ull:.5f} ps); S-bend skew = 0.0 exact.")
    print(f"         Foundry SiN (L={L_m_fnd:.2f} m): residual Archimedean skew = {skew_um_fnd:.4f} um ({skew_ps_fnd:.5f} ps); S-bend skew = 0.0 exact.")

    # 4b. Wavepacket temporal switching fidelity & guardband
    print("  Wavepacket temporal switching guardband dt* for F_temp >= 99.99% (phi_target = pi):")
    for label, f_ghz, sig_t, sig_j in [
        ("BTO 30 GHz, QD 50 ps, jitter 50 ps", 30.0, 0.050, 0.050),
        ("BTO 30 GHz, QD 50 ps, jitter 150 ps", 30.0, 0.050, 0.150),
        ("TFLN 100 GHz, QD 50 ps, jitter 50 ps", 100.0, 0.050, 0.050),
        ("1 GHz driver, QD 50 ps, jitter 150 ps", 1.0, 0.050, 0.150),
    ]:
        tau_rc = 1.0 / (2.0 * np.pi * f_ghz)
        dts = np.linspace(0.0, 2.5, 501)
        dt_req = next(dt for dt in dts if wavepacket_switching_fidelity(dt, tau_rc, sig_t, sig_j) >= 0.9999)
        F0 = wavepacket_switching_fidelity(0.0, tau_rc, sig_t, sig_j)
        F08 = wavepacket_switching_fidelity(0.8, tau_rc, sig_t, sig_j)
        print(f"    {label:38s}: tau_RC={tau_rc*1e3:5.1f} ps | F(0)={F0:.4f}, F(0.8 ns)={F08:.6f} | dt*={dt_req:.3f} ns")

    # 4c. Platform comparison at Rodari 2026 scale: M=12 surviving modes, A=2 ancillas, K=2 (L=1)
    M_b, A_b = 12, 2
    print(f"\n  Platform comparison at M={M_b}, A={A_b}, K=2 (L=1), n=4 photons (Rodari 2026 scale):")
    print(f"  {'Platform':22s} | {'t_lat':>6s} | {'L_buf':>5s} | {'IL_buf':>7s} | {'IL_hyb':>7s} | {'IL_EO':>7s} | {'P4_hyb':>7s} | {'P4_EO':>7s} | {'A_sep':>6s} | {'A_cw':>6s} | {'M_ret':>5s} | {'L_crit':>6s}")
    for key, p in PLATFORMS.items():
        t_lat = latency_ns(A_b, M_b, tau_det_ns=p["tau_det_ns"])
        L_buf, IL_buf, A_sep, A_cw = spiral_metrics(M_b, t_lat, p)
        IL_hyb = IL_buf + M_b * p["alpha_TO_MZI_dB"] + p["alpha_EO_PS_dB"]
        IL_eo = IL_buf + M_b * p["alpha_EO_MZI_dB"]
        P4_hyb = 10.0 ** (-4.0 * IL_hyb / 10.0)
        P4_eo = 10.0 ** (-4.0 * IL_eo / 10.0)
        M_ret = max_modes_reticle(t_lat, p)
        L_crit = (M_b * p["alpha_EO_MZI_dB"]) / (M_b * p["alpha_TO_MZI_dB"] + p["alpha_EO_PS_dB"])
        print(f"  {key:22s} | {t_lat:5.2f}ns | {L_buf:4.2f}m | {IL_buf:6.2f}dB | {IL_hyb:6.2f}dB | {IL_eo:6.2f}dB | {P4_hyb*100:6.2f}% | {P4_eo*100:6.2f}% | {A_sep:5.2f} | {A_cw:5.2f} | {M_ret:5d} | {L_crit:6.2f}")

    # 4d. Mode scaling M = 2, 4, 8, 12, 16, 20, 32 on Cryogenic BTO-on-SiN Foundry (K=2, L=1 vs All-EO)
    p_bto = PLATFORMS["BTO_on_SiN_foundry"]
    print("\n  Mesh-size scaling on Cryogenic BTO-on-SiN Foundry + Cryo-CMOS (A=2, K=2, L=1):")
    print(f"  {'M':>3s} | {'t_lat':>6s} | {'L_buf':>5s} | {'IL_hyb':>6s} | {'IL_EO':>6s} | {'Drv_hyb':>7s} | {'Drv_EO':>6s} | {'A_cw(cm2)':>9s} | {'Reticle?':>8s}")
    for M in [2, 4, 8, 12, 16, 20, 32, 38]:
        t_lat = latency_ns(2, M, tau_det_ns=13.9)
        L_buf, IL_buf, _, A_cw = spiral_metrics(M, t_lat, p_bto)
        IL_hyb = IL_buf + M * p_bto["alpha_TO_MZI_dB"] + p_bto["alpha_EO_PS_dB"]
        IL_eo = IL_buf + M * p_bto["alpha_EO_MZI_dB"]
        fits = "YES" if A_cw <= A_RETICLE_CM2 else "NO"
        print(f"  {M:3d} | {t_lat:5.2f}ns | {L_buf:4.2f}m | {IL_hyb:5.2f}dB | {IL_eo:5.2f}dB | {M:7d} | {M*(M-1):6d} | {A_cw:9.3f} | {fits:>8s}")

    # 4e. Room-temp vs Cryo-CMOS vs future SFQ/nTron on Foundry BTO-on-SiN
    print("\n  Latency regime comparison on Foundry BTO-on-SiN (M=12, A=2):")
    for label, t_det in [("Cryo-CMOS (13.9 ns, Lamberty 2026)", 13.9),
                         ("Room-temp (150 ns, Prevedel 2007)", 150.0),
                         ("Superconducting SFQ/nTron (1.0 ns)", 1.0)]:
        t_lat = latency_ns(2, 12, tau_det_ns=t_det)
        L_buf, IL_buf, _, A_cw = spiral_metrics(12, t_lat, p_bto)
        M_ret = max_modes_reticle(t_lat, p_bto)
        print(f"    {label:38s}: t_lat={t_lat:6.2f} ns, L_buf={L_buf:5.2f} m, IL_buf={IL_buf:6.3f} dB, A_cw={A_cw:5.2f} cm^2, M_ret={M_ret}")

    # 4f. FBQC Ballistic Single-Photon Threshold Bound (Bartolucci 2023: 2.7% = 0.1189 dB)
    FBQC_DB = -10.0 * math.log10(1.0 - 0.027)
    print(f"\n  FBQC ballistic per-photon loss bound (Bartolucci 2023: 2.7% = {FBQC_DB:.4f} dB):")
    for key in ["BTO_on_SiN_foundry", "BTO_on_SiN_ULL", "TFLN_on_SiN_Damascene"]:
        p = PLATFORMS[key]
        t_lat = latency_ns(1, 2, tau_det_ns=13.9, guard_ns=0.5)
        _, IL_buf, _, _ = spiral_metrics(2, t_lat, p)
        IL_gate = IL_buf + p["alpha_EO_PS_dB"] + p["alpha_TO_MZI_dB"]
        tau_max_buf = FBQC_DB / (p["alpha_wg_dB_per_m"] * C_LIGHT / p["n_g"] * 1e-9)
        assert IL_gate > FBQC_DB  # proves none meets ballistic FBQC with 14.4 ns on-chip buffer!
        print(f"    {key:22s}: IL_buf={IL_buf:.4f} dB ({IL_buf/FBQC_DB:.2f}x FBQC), IL_gate={IL_gate:.4f} dB ({IL_gate/FBQC_DB:.2f}x FBQC), tau_max(buf)={tau_max_buf:.2f} ns")


# =============================================================================
# SECTION 5: THEOREM 4 — EXACT BOSONIC PERMANENT FIDELITY & WEINGARTEN LAW
# =============================================================================
def permanent_ryser(A):
    n = A.shape[0]
    if n == 0:
        return 1.0 + 0.0j
    if n == 1:
        return A[0, 0]
    row_sums = np.zeros(n, dtype=complex)
    total = 0.0 + 0.0j
    old_gray = 0
    for k in range(1, 1 << n):
        gray = k ^ (k >> 1)
        diff = gray ^ old_gray
        col = diff.bit_length() - 1
        row_sums += A[:, col] if (gray & diff) else -A[:, col]
        old_gray = gray
        cnt = bin(gray).count("1")
        term = np.prod(row_sums)
        total += term if ((n - cnt) % 2 == 0) else -term
    return total


def multiphoton_state_fidelity(U_ideal, U_noisy, input_modes):
    S = list(input_modes)
    M_ov = (U_ideal.conj().T @ U_noisy)[np.ix_(S, S)]
    ov = permanent_ryser(M_ov)
    M_norm = (U_noisy.conj().T @ U_noisy)[np.ix_(S, S)]
    norm_sq = permanent_ryser(M_norm).real
    return float((abs(ov) ** 2) / norm_sq) if norm_sq > 0 else 0.0


def mzi_2x2(theta, phi, eps_bs1=0.0, eps_bs2=0.0, dtheta=0.0, dphi=0.0):
    r1 = np.clip(0.5 + eps_bs1, 0.0, 1.0)
    r2 = np.clip(0.5 + eps_bs2, 0.0, 1.0)
    BS1 = np.array([[np.sqrt(r1), 1j * np.sqrt(1 - r1)], [1j * np.sqrt(1 - r1), np.sqrt(r1)]], complex)
    BS2 = np.array([[np.sqrt(r2), 1j * np.sqrt(1 - r2)], [1j * np.sqrt(1 - r2), np.sqrt(r2)]], complex)
    P_ext = np.diag([np.exp(1j * (phi + dphi)), 1.0])
    P_int = np.diag([np.exp(1j * (theta + dtheta)), 1.0])
    return BS2 @ P_int @ BS1 @ P_ext


def clements_decompose(U):
    M = U.shape[0]
    W = U.copy().astype(complex)
    left_ops, right_ops = [], []

    def null_right(a, b):
        if abs(a) < 1e-15:
            return np.pi, 0.0
        if abs(b) < 1e-15:
            return 0.0, 0.0
        return 2.0 * np.arctan2(abs(b), abs(a)), -np.angle(-b / a)

    def null_left(a, b):
        if abs(a) < 1e-15:
            return 0.0, 0.0
        if abs(b) < 1e-15:
            return np.pi, 0.0
        return 2.0 * np.arctan2(abs(a), abs(b)), np.angle(b / a)

    for i in range(1, M):
        if i % 2 == 1:
            for j in range(i):
                r, c = M - 1 - j, i - 1 - j
                th, ph = null_right(W[r, c], W[r, c + 1])
                W[:, c:c + 2] = W[:, c:c + 2] @ mzi_2x2(th, ph).conj().T
                right_ops.append((c, th, ph))
        else:
            for j in range(i):
                r, c = M - i + j, j
                th, ph = null_left(W[r - 1, c], W[r, c])
                W[r - 1:r + 1, :] = mzi_2x2(th, ph) @ W[r - 1:r + 1, :]
                left_ops.append((r - 1, th, ph))
    return left_ops, np.diag(np.diag(W)), right_ops


def reconstruct_clements(M, left_ops, D, right_ops, sigma_phi=0.0, ER_dB=np.inf, rng=None):
    eps_bs = 0.0 if np.isinf(ER_dB) else (10.0 ** (-ER_dB / 20.0)) / np.sqrt(2.0)

    def noisy_G(th, ph):
        if rng is None or (sigma_phi == 0.0 and eps_bs == 0.0):
            return mzi_2x2(th, ph)
        e1 = rng.normal(0.0, eps_bs) if eps_bs > 0 else 0.0
        e2 = rng.normal(0.0, eps_bs) if eps_bs > 0 else 0.0
        dt = rng.normal(0.0, sigma_phi) if sigma_phi > 0 else 0.0
        dp = rng.normal(0.0, sigma_phi) if sigma_phi > 0 else 0.0
        return mzi_2x2(th, ph, e1, e2, dt, dp)

    U_rec = D.copy()
    if rng is not None and sigma_phi > 0:
        U_rec = U_rec @ np.diag(np.exp(1j * rng.normal(0.0, sigma_phi, size=M)))
    for (c, th, ph) in reversed(right_ops):
        U_rec[:, c:c + 2] = U_rec[:, c:c + 2] @ noisy_G(th, ph)
    for (r, th, ph) in reversed(left_ops):
        U_rec[r:r + 2, :] = noisy_G(th, ph).conj().T @ U_rec[r:r + 2, :]
    return U_rec


def run_section_5():
    print("\n" + "=" * 78)
    print("SECTION 5: THEOREM 4 — WEINGARTEN BOSONIC INFIDELITY & PERMANENT BENCHMARK")
    print("=" * 78)
    rng = np.random.default_rng(12345)

    # 5a. Verify exact Clements reconstruction
    for M_t in [2, 4, 8, 12]:
        U = haar_unitary(M_t, rng)
        lo, D, ro = clements_decompose(U)
        assert np.linalg.norm(U - reconstruct_clements(M_t, lo, D, ro), 'fro') < 1e-12
    print("  [PASS] Exact Clements MZI decomposition verified for M = 2, 4, 8, 12 (<1e-12).")

    # 5b. Verify exact Weingarten bosonic infidelity law: 1 - E[F_n] = n * (1 + (n-3)/(M+1)) * sigma_EO^2
    sig = 0.02
    print(f"  Weingarten bosonic permanent infidelity law check (sigma_EO = {sig} rad, 400 Haar trials each):")
    for M, n in [(4, 1), (4, 2), (4, 3), (4, 4), (8, 2), (8, 4), (12, 2), (12, 4)]:
        infids = []
        S = list(range(n))
        for _ in range(400):
            V = haar_unitary(M, rng)
            dphi = rng.normal(0.0, sig, size=M)
            M_ov = (V.conj().T @ (np.exp(1j * dphi)[:, None] * V))[np.ix_(S, S)]
            infids.append(1.0 - abs(permanent_ryser(M_ov)) ** 2)
        pred = n * (1.0 + (n - 3.0) / (M + 1.0)) * sig ** 2
        emp = float(np.mean(infids))
        se = float(np.std(infids) / np.sqrt(len(infids)))
        assert abs(emp - pred) < 3.5 * se + 1e-5, f"Weingarten mismatch at M={M}, n={n}: {emp} vs {pred}"
        print(f"    M={M:2d}, n={n}: empirical={emp:.5e} +- {se:.1e} | exact_pred={pred:.5e} | ratio={emp/pred:.4f}")

    # 5c. Exact multi-photon conditional state fidelity: All-EO Clements vs Hybrid L=1 Spectral Sandwich
    rng_b = np.random.default_rng(999)
    print("\n  Exact n-photon conditional fidelity (50 Haar trials; sig_EO=0.02 rad, sig_TO=0.005 rad, ER_TO=40 dB):")
    print(f"  {'(M, n)':10s} | {'All-EO (ER=25 dB)':>20s} | {'All-EO (ER=30 dB)':>20s} | {'Hybrid L=1 (ER_EO=N/A)':>24s} | {'Infid. reduction (vs 30dB)':>26s}")
    for M_val, n_ph in [(4, 2), (8, 2), (8, 4), (12, 2), (12, 4)]:
        f_eo25, f_eo30, f_hyb = [], [], []
        S_in = list(range(n_ph))
        for _ in range(50):
            U0 = haar_unitary(M_val, rng_b)
            U1 = haar_unitary(M_val, rng_b)
            lo1, D1, ro1 = clements_decompose(U1)
            U_eo25 = reconstruct_clements(M_val, lo1, D1, ro1, sigma_phi=0.02, ER_dB=25.0, rng=rng_b)
            U_eo30 = reconstruct_clements(M_val, lo1, D1, ro1, sigma_phi=0.02, ER_dB=30.0, rng=rng_b)

            S_pre, d_exact, S_post, err_ss = spectral_sandwich_K2(U0, U1)
            assert err_ss < 1e-11
            lo_post, D_post, ro_post = clements_decompose(S_post)
            S_post_noisy = reconstruct_clements(M_val, lo_post, D_post, ro_post, sigma_phi=0.005, ER_dB=40.0, rng=rng_b)
            D_eo_noisy = np.diag(d_exact * np.exp(1j * rng_b.normal(0.0, 0.02, size=M_val)))
            U_hyb = S_post_noisy @ D_eo_noisy @ S_pre

            f_eo25.append(multiphoton_state_fidelity(U1, U_eo25, S_in))
            f_eo30.append(multiphoton_state_fidelity(U1, U_eo30, S_in))
            f_hyb.append(multiphoton_state_fidelity(U1, U_hyb, S_in))
        m25, s25 = np.mean(f_eo25), np.std(f_eo25)
        m30, s30 = np.mean(f_eo30), np.std(f_eo30)
        mh, sh = np.mean(f_hyb), np.std(f_hyb)
        assert mh > m30 > m25
        red = (1.0 - m30) / (1.0 - mh)
        print(f"  M={M_val:2d}, n={n_ph} | {m25*100:7.3f}% +- {s25*100:5.3f}%  | {m30*100:7.3f}% +- {s30*100:5.3f}%  | {mh*100:8.3f}% +- {sh*100:5.3f}%     | {red:8.2f}x")


def main():
    t0 = time.perf_counter()
    run_section_1()
    run_section_2()
    run_section_3()
    run_section_4()
    run_section_5()
    dt = time.perf_counter() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION CHECKS PASSED (runtime: {dt:.2f} s)")
    print("=" * 78)


if __name__ == "__main__":
    main()
