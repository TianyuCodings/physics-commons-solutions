#!/usr/bin/env python3
"""
Verification script for PC-007036 (PC-7036):
Boundary locality of the real-space entanglement Hamiltonian for short-range-correlated
(2+1)D topological ground states.

Dependencies: Python 3 stdlib, numpy, scipy only. No network access.
Runs in ~5 seconds and exits 0 iff all assertions pass.

Checks performed:
  1. Theorem 1 (2D translation-invariant, 2D-connected, xi=0 toric-code + n-strand
     cluster-helix counterexample, n=4, 5):
     (1A) 2D connectivity (BFS), pairwise stabilizer commutation over GF(2), exact
          full-lattice stabilizer rank vs crossing biadjacency rank = L - gcd(L, n),
          and exact dense-matrix SVD on reduced 2L-qubit helix (L=5..8).
     (1B) Kitaev toric code on finite cylinders in all 4 anyonic sectors {1,e,m,psi}:
          exact stabilizer rank = L - 1, combined multiplicity D_n(L) = 2^{2L-1-gcd(L,n)},
          strict drops D_4(8)=2^11 < 2^12=D_4(7) and D_5(10)=2^14 < 2^16=D_5(9).
     (1C) Direct finite-volume matrix checks of Lemmas 1-4:
          - Z_3-symmetric non-commuting chain with NO single-site neutral state (charges {1,2}),
            periodic and twisted boundary conditions, explicit Z_3-equivariant isometry
            V: C^2 -> C^4, sector energy spread, adjacent-size shift, uniform gap bound.
          - Non-Abelian S_3-symmetric non-commuting chain: explicit regular-representation
            character channel E_rho across all 9 (sigma -> rho) pairs (including 2D irrep std2)
            and S_3-invariant block unitary U_b for the 2D irrep std2.
          - Coarse-grained scalar-subgroup edge case (a=1/2, M(L)=2L, G=Z_2 with U_g = -I_2).
          - Arbitrary lattice spacings a > 0 (1, 1/2, 2, 4, pi, sqrt(2)) under floor/ceil/round.
  2. Theorem 2 (2D translation-invariant, non-flat, unique-entanglement-ground-state
     construction: Castelnovo-Chamon string-tension toric code at lambda=0.70 x 3-state
     Potts RK ladder at a=1, g=exp(-2)):
     (2A) Exact physical-qubit partial trace vs Ising transfer-matrix formula v_0(s)^2
          on a 4-column cylinder (L=3, diff < 1e-14), and infinite-cylinder gap check
          against the analytical Griffiths lower bound 4 ln(1/lambda) = 1.426700 > ln 2.
     (2B) 3-local frustration-free Glauber RK parent Hamiltonian uniform spectral gap
          for L=3..7, bulk correlation length xi_ladder, and exact ES levels (0, ln 2, 4-ln 2).
     (2C) 1D paramagnetic TFIM (g=2.0, L=6,8,10) illustrating Theorem 2(a)-(b) and 2(e):
          O(1/L^2) band closure, O(1) local quasiparticle weight, O(1) wave-packet norm,
          exponential convergence of E_0(L) - L e_inf, and shrinking local trace distance.
     (2D) Theorem 2(d)-(e) mechanism check: exact 1D cluster SPT disentangler T_L,
          exact energy-defect identity K_L = 2 N_L and pigeonhole-FvdG local trace bound
          on L=4,6,8, plus Gaussian energy-filter Parseval bound on (0, ln 2, >= 4 ln(1/0.70)).
"""

import itertools
import math
import numpy as np
from scipy.integrate import quad
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import eigsh


def gf2_rank(M):
    """Exact rank of a binary matrix over GF(2)."""
    A = (M.copy().astype(np.uint8)) & 1
    rows, cols = A.shape
    r = 0
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if A[i, c]:
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            A[[r, piv]] = A[[piv, r]]
        mask = A[:, c].astype(bool)
        mask[r] = False
        A[mask] ^= A[r]
        r += 1
    return r


def symplectic_commute(X_mat, Z_mat):
    """Verify all Pauli stabilizer generators pairwise commute over GF(2)."""
    comm = (X_mat.astype(np.int64) @ Z_mat.T.astype(np.int64)
            + Z_mat.astype(np.int64) @ X_mat.T.astype(np.int64)) % 2
    return int(np.max(comm)) == 0


def stabilizer_entanglement_rank_log2(X_mat, Z_mat, A_idx, B_idx):
    """Compute log2(rank(rho_A)) = |A| - log2(|G_A|) for an n_q-generator stabilizer state."""
    n_gen, n_q = X_mat.shape
    assert n_gen == n_q and len(A_idx) + len(B_idx) == n_q
    M_B = np.hstack([X_mat[:, B_idx], Z_mat[:, B_idx]])
    rk_B = gf2_rank(M_B)
    log2_GA = n_gen - rk_B
    return len(A_idx) - log2_GA


def zero_diag_unitary(m):
    """Explicit m x m permutation unitary with zero diagonal (for all m >= 2)."""
    assert m >= 2
    W = np.zeros((m, m), dtype=complex)
    i = 0
    while i + 2 <= m and (m - i != 3):
        W[i, i + 1] = 1.0
        W[i + 1, i] = 1.0
        i += 2
    if m - i == 3:
        W[i, i + 1] = 1.0
        W[i + 1, i + 2] = 1.0
        W[i + 2, i] = 1.0
    assert np.linalg.norm(W.conj().T @ W - np.eye(m)) < 1e-14
    assert np.max(np.abs(np.diag(W))) == 0.0
    return W


# ==============================================================================
# CHECK 1A: 2D-CONNECTED n-STRAND CLUSTER HELIX
# ==============================================================================
def verify_cluster_helix():
    print("=" * 72)
    print("CHECK 1A: 2D-connected n-strand cluster-helix stabilizers & exact rank")
    print("=" * 72)
    for n in (4, 5):
        Lx = 4
        print(f"\n--- Step n = {n} (2D cylinder x in {{0..{Lx-1}}}, y in Z_L; cut A={{0,1}}, B={{2,3}}) ---")
        for L in range(n + 1, n + 7):
            def qidx(x, y, t):
                return (x * L + (y % L)) * 2 + t

            n_q = 2 * Lx * L
            adj = [[] for _ in range(n_q)]
            for x in range(Lx):
                for y in range(L):
                    u_a = qidx(x, y, 0)
                    u_b = qidx(x, y, 1)
                    # Intra-site CZ: a_{x,y} -- b_{x,y}
                    adj[u_a].append(u_b)
                    adj[u_b].append(u_a)
                    # Intra-column vertical CZ: a_{x,y} -- a_{x,y+1}
                    u_a_up = qidx(x, (y + 1) % L, 0)
                    adj[u_a].append(u_a_up)
                    adj[u_a_up].append(u_a)
                    # Inter-column helix CZ: a_{x,y} -- b_{x+1,y} and a_{x,y} -- b_{x+1,y-n}
                    if x + 1 < Lx:
                        v1 = qidx(x + 1, y, 1)
                        v2 = qidx(x + 1, (y - n) % L, 1)
                        adj[u_a].extend([v1, v2])
                        adj[v1].append(u_a)
                        adj[v2].append(u_a)

            # Verify 2D graph connectivity via BFS
            visited = {0}
            queue = [0]
            while queue:
                cur = queue.pop()
                for nb in adj[cur]:
                    if nb not in visited:
                        visited.add(nb)
                        queue.append(nb)
            assert len(visited) == n_q, f"Graph not connected for n={n}, L={L}"

            # Build full stabilizer check matrix K_u = X_u prod_{v ~ u} Z_v
            X_mat = np.eye(n_q, dtype=np.uint8)
            Z_mat = np.zeros((n_q, n_q), dtype=np.uint8)
            for u in range(n_q):
                for v in adj[u]:
                    Z_mat[u, v] ^= 1
            assert symplectic_commute(X_mat, Z_mat)

            A_idx = [qidx(x, y, t) for x in (0, 1) for y in range(L) for t in (0, 1)]
            B_idx = [qidx(x, y, t) for x in (2, 3) for y in range(L) for t in (0, 1)]
            rk_full = stabilizer_entanglement_rank_log2(X_mat, Z_mat, A_idx, B_idx)

            M_AB = np.zeros((L, L), dtype=np.uint8)
            for y in range(L):
                M_AB[y, y] ^= 1
                M_AB[y, (y - n) % L] ^= 1
            rk_biadj = gf2_rank(M_AB)
            expected = L - math.gcd(L, n)
            assert rk_full == expected and rk_biadj == expected
            print(f"  L={L:2d}: 2D_connected=True, full_stab_log2_rank={rk_full:2d}, "
                  f"biadj_rank={rk_biadj:2d}, L-gcd(L,{n})={expected:2d}")

    print("\n--- Direct dense-matrix SVD verification for n=4 helix (L=5,6,7,8) ---")
    n = 4
    for L in (5, 6, 7, 8):
        N = 1 << L
        a_bits = np.array([[(i >> y) & 1 for y in range(L)] for i in range(N)], dtype=np.uint8)
        b_shifted = a_bits ^ np.roll(a_bits, n, axis=1)
        phases = (a_bits.astype(np.int32) @ b_shifted.T.astype(np.int32)) & 1
        Psi = (1.0 - 2.0 * phases) / float(N)
        assert abs(np.sum(Psi**2) - 1.0) < 1e-12
        sv = np.linalg.svd(Psi, compute_uv=False)
        evals = sv**2
        nz = evals[evals > 1e-12]
        expected_rank = 2**(L - math.gcd(L, n))
        assert len(nz) == expected_rank
        assert np.max(np.abs(nz - 1.0 / expected_rank)) < 1e-12
        if len(nz) < N:
            assert np.max(evals[evals <= 1e-12]) < 1e-14
        print(f"  L={L}: exact dense rank = {len(nz):3d} (2^{L-math.gcd(L,n)}), "
              f"max |lambda - 1/rank| = {np.max(np.abs(nz - 1.0/expected_rank)):.2e}")


# ==============================================================================
# CHECK 1B: TORIC CODE ON CYLINDER IN ALL 4 ANYONIC SECTORS
# ==============================================================================
def verify_toric_code_4sectors():
    print("\n" + "=" * 72)
    print("CHECK 1B: Kitaev Toric Code cylinder exact rank in all 4 anyon sectors")
    print("=" * 72)
    Lx = 4
    for L in (4, 5, 6, 7, 8, 9, 10):
        n_v = Lx * L
        n_h = (Lx - 1) * L
        n_q = n_v + n_h

        def vidx(x, y):
            return x * L + (y % L)

        def hidx(x, y):
            return n_v + x * L + (y % L)

        X_rows, Z_rows = [], []
        for x in range(Lx):
            for y in range(L):
                if x == Lx - 1 and y == L - 1:
                    continue
                rowX = np.zeros(n_q, dtype=np.uint8)
                rowZ = np.zeros(n_q, dtype=np.uint8)
                rowX[vidx(x, y)] ^= 1
                rowX[vidx(x, (y - 1) % L)] ^= 1
                if x < Lx - 1:
                    rowX[hidx(x, y)] ^= 1
                if x > 0:
                    rowX[hidx(x - 1, y)] ^= 1
                X_rows.append(rowX)
                Z_rows.append(rowZ)

        for x in range(Lx - 1):
            for y in range(L):
                rowX = np.zeros(n_q, dtype=np.uint8)
                rowZ = np.zeros(n_q, dtype=np.uint8)
                rowZ[vidx(x, y)] ^= 1
                rowZ[vidx(x + 1, y)] ^= 1
                rowZ[hidx(x, y)] ^= 1
                rowZ[hidx(x, (y + 1) % L)] ^= 1
                X_rows.append(rowX)
                Z_rows.append(rowZ)

        # Non-contractible Z-loop W_Z along column x=1 (fixes magnetic flux sector m_a = +-1).
        # Note: on this open smooth-boundary cylinder, the dual X-loop W_X = prod_y A_{0,y}
        # is already generated by the star stabilizers; flipping signs of W_Z and/or W_X yields
        # all 4 minimally entangled sectors (1, e, m, psi), which share the exact same GF(2)
        # check matrix and hence identical entanglement rank L - 1 by sign-invariance of Pauli ranks.
        rowX = np.zeros(n_q, dtype=np.uint8)
        rowZ = np.zeros(n_q, dtype=np.uint8)
        for y in range(L):
            rowZ[vidx(1, y)] ^= 1
        X_rows.append(rowX)
        Z_rows.append(rowZ)

        X_mat = np.array(X_rows, dtype=np.uint8)
        Z_mat = np.array(Z_rows, dtype=np.uint8)
        assert X_mat.shape == (n_q, n_q)
        assert gf2_rank(np.hstack([X_mat, Z_mat])) == n_q
        assert symplectic_commute(X_mat, Z_mat)

        A_idx = [vidx(x, y) for x in (0, 1) for y in range(L)] + [hidx(0, y) for y in range(L)]
        B_idx = [vidx(x, y) for x in (2, 3) for y in range(L)] + [hidx(x, y) for x in (1, 2) for y in range(L)]
        rk_tc = stabilizer_entanglement_rank_log2(X_mat, Z_mat, A_idx, B_idx)
        assert rk_tc == L - 1

        extra = ""
        if L >= 5:
            tot4 = rk_tc + (L - math.gcd(L, 4))
            assert tot4 == 2 * L - 1 - math.gcd(L, 4)
            extra = f" | TC+(n=4) log2_D = {tot4:2d}"
            if L >= 6:
                tot5 = rk_tc + (L - math.gcd(L, 5))
                assert tot5 == 2 * L - 1 - math.gcd(L, 5)
                extra += f" | TC+(n=5) log2_D = {tot5:2d}"
        print(f"  L={L:2d}: n_q={n_q:2d}, all 4 sectors TC log2_rk={rk_tc}{extra}")

    assert (2 * 8 - 1 - math.gcd(8, 4)) == 11 < 12 == (2 * 7 - 1 - math.gcd(7, 4))
    assert (2 * 10 - 1 - math.gcd(10, 5)) == 14 < 16 == (2 * 9 - 1 - math.gcd(9, 5))
    print("  Confirmed strict drops: n=4: D(8)=2^11 < 2^12=D(7) (factor 2); "
          "n=5: D(10)=2^14 < 2^16=D(9) (factor 4).")


# ==============================================================================
# CHECK 1C: G-EQUIVARIANT SEAM INSERTION, E_rho CHANNEL & UNIFORM GAP BOUND
# ==============================================================================
def verify_G_equivariant_seam_and_gap():
    print("\n" + "=" * 72)
    print("CHECK 1C: G-equivariant seam insertion, E_rho channel & uniform gap bound")
    print("=" * 72)

    # 1) Abelian G = Z_3 acting on C^2 with charges {1, 2} (NO single-site neutral state!)
    w = np.exp(2j * np.pi / 3)
    U1 = np.diag([w, w**2])
    h = np.zeros((4, 4), dtype=complex)
    h[0, 0] = 0.7
    h[3, 3] = -0.4
    h[1, 1] = 0.2
    h[2, 2] = -0.1
    h[1, 2] = 0.6 + 0.2j
    h[2, 1] = 0.6 - 0.2j
    U2 = np.kron(U1, U1)
    assert np.linalg.norm(h @ U2 - U2 @ h) < 1e-13
    h_norm = np.linalg.norm(h, 2)

    V = np.zeros((4, 2), dtype=complex)
    V[3, 0] = 1.0  # |charge 1> -> |charge 2, charge 2>
    V[0, 1] = 1.0  # |charge 2> -> |charge 1, charge 1>
    assert np.linalg.norm(V.conj().T @ V - np.eye(2)) < 1e-14
    assert np.linalg.norm(U2 @ V - V @ U1) < 1e-14

    def build_ring_Z3(L, twist_power=0):
        dim = 2**L
        H = np.zeros((dim, dim), dtype=complex)
        U_tw = np.linalg.matrix_power(U1, twist_power)
        h_tw = np.kron(np.eye(2), U_tw) @ h @ np.kron(np.eye(2), U_tw.conj().T)
        for i in range(L):
            hi = h_tw if (i == L - 1) else h
            order = [i, (i + 1) % L] + [k for k in range(L) if k not in (i, (i + 1) % L)]
            inv = np.argsort(order)
            blk = np.kron(hi, np.eye(2**(L - 2))).reshape((2,) * (2 * L))
            H += blk.transpose(list(inv) + [L + x for x in inv]).reshape((dim, dim))
        return H

    def sector_evals_Z3(H, L, q):
        dim = 2**L
        idx = [s for s in range(dim) if sum(1 + ((s >> (L - 1 - k)) & 1) for k in range(L)) % 3 == q]
        return np.linalg.eigvalsh(H[np.ix_(idx, idx)])

    print("\n--- Z_3 symmetric chain (NO single-site neutral state, charges {1,2}) ---")
    for twist in (0, 1):
        print(f"  Twist g_0 = g^{twist}:")
        for L in (4, 5, 6, 7):
            HL = build_ring_Z3(L, twist)
            HL1 = build_ring_Z3(L + 1, twist)
            E0s = [sector_evals_Z3(HL, L, q)[0] for q in (0, 1, 2)]
            max_sec_diff = max(E0s) - min(E0s)
            assert max_sec_diff <= 6.0 * h_norm + 1e-10
            C_tot = 14.0 * h_norm
            worst_shift = -1e9
            worst_gap = 0.0
            for q in (0, 1, 2):
                evL = sector_evals_Z3(HL, L, q)
                evL1 = sector_evals_Z3(HL1, L + 1, q)
                relL = evL - evL[0]
                relL1 = evL1 - evL1[0]
                worst_shift = max(worst_shift, float(np.max(relL1[:len(relL)] - relL)))
                worst_gap = max(worst_gap, float(relL[1]))
            assert worst_shift <= C_tot + 1e-10
            assert worst_gap <= 8.0 * h_norm + 1e-10
            print(f"    L={L}->{L+1}: max_sec_E0_diff={max_sec_diff:.4f} (<={6*h_norm:.4f}), "
                  f"max_rel_shift={worst_shift:.4f} (<={C_tot:.4f}), max_gap={worst_gap:.4f} (<={8*h_norm:.4f})")

    # 2) Non-Abelian G = S_3 acting on C^3 (including 2D irrep std2!)
    print("\n--- Non-Abelian G = S_3: explicit E_rho channel & U_b gap bound ---")
    perms = list(itertools.permutations([0, 1, 2]))
    G_mats = []
    for p in perms:
        M = np.zeros((3, 3), dtype=complex)
        for j, pj in enumerate(p):
            M[pj, j] = 1.0
        G_mats.append(M)

    def perm_sign(p):
        inv = sum(1 for i in range(3) for j in range(i + 1, 3) if p[i] > p[j])
        return -1.0 if inv % 2 else 1.0

    chars = {
        "triv": [1.0 for p in perms],
        "sign": [perm_sign(p) for p in perms],
        "std2": [float(np.trace(M).real) - 1.0 for M in G_mats],
    }
    dims_irrep = {"triv": 1, "sign": 1, "std2": 2}

    for b in range(1, 5):
        mults = {name: int(round(sum(chi[gi] * (np.trace(G_mats[gi]).real ** b) for gi in range(6)) / 6.0))
                 for name, chi in chars.items()}
        has_reg = all(mults[k] >= dims_irrep[k] for k in dims_irrep)
        print(f"  b={b}: S_3 irrep multiplicities = {mults}, contains C[S_3] = {has_reg}")
        if b >= 2:
            assert has_reg

    reg_basis = np.zeros((9, 6), dtype=complex)
    for gi, p in enumerate(perms):
        reg_basis[p[0] * 3 + p[1], gi] = 1.0
    assert np.linalg.norm(reg_basis.conj().T @ reg_basis - np.eye(6)) < 1e-14

    rng = np.random.default_rng(42)
    A_rand = rng.normal(size=(9, 9)) + 1j * rng.normal(size=(9, 9))
    A_rand = 0.5 * (A_rand + A_rand.conj().T)
    h_S3 = sum(np.kron(M, M) @ A_rand @ np.kron(M, M).conj().T for M in G_mats) / 6.0
    h_S3 /= np.linalg.norm(h_S3, 2)

    L = 4
    dim = 3**L
    H = np.zeros((dim, dim), dtype=complex)
    for i in range(L):
        order = [i, (i + 1) % L] + [k for k in range(L) if k not in (i, (i + 1) % L)]
        inv = np.argsort(order)
        blk = np.kron(h_S3, np.eye(3**(L - 2))).reshape((3,) * (2 * L))
        H += blk.transpose(list(inv) + [L + x for x in inv]).reshape((dim, dim))
    H_R = h_S3.copy()
    G_B = [np.kron(M, M) for M in G_mats]
    G_R = G_B
    G_L = [np.kron(G_B[gi], G_R[gi]) for gi in range(6)]

    Pi_sec, E0_sec, gs_sec = {}, {}, {}
    for name, chi in chars.items():
        Pi = sum(chi[gi] * G_L[gi] for gi in range(6)) * (dims_irrep[name] / 6.0)
        Pi_sec[name] = Pi
        ev_p, vec_p = np.linalg.eigh(Pi)
        Q = vec_p[:, ev_p > 0.5]
        ev_h, vec_h = np.linalg.eigh(Q.conj().T @ H @ Q)
        E0_sec[name] = float(ev_h[0])
        gs_sec[name] = Q @ vec_h[:, 0]

    for sigma in ("triv", "sign", "std2"):
        psi_sig = gs_sec[sigma].reshape(9, 9)
        rho_R = psi_sig.conj().T @ psi_sig
        E_HR_orig = float(np.real(np.trace(rho_R @ H_R)))
        for rho in ("triv", "sign", "std2"):
            chi_rho = chars[rho]
            omega = np.zeros((81, 81), dtype=complex)
            for g in range(6):
                vg = reg_basis[:, g:g + 1]
                for gp in range(6):
                    vgp = reg_basis[:, gp:gp + 1]
                    B_blk = np.conj(chi_rho[g]) * chi_rho[gp] * (vg @ vgp.conj().T)
                    R_blk = G_R[g] @ rho_R @ G_R[gp].conj().T
                    omega += np.kron(B_blk, R_blk)
            omega /= 6.0
            assert np.linalg.eigvalsh(omega)[0] > -1e-13
            assert abs(np.trace(omega) - 1.0) < 1e-13
            assert np.linalg.norm(Pi_sec[rho] @ omega @ Pi_sec[rho] - omega) < 1e-12
            E_HR_new = float(np.real(np.trace(omega @ np.kron(np.eye(9), H_R))))
            assert abs(E_HR_new - E_HR_orig) < 1e-13
            E_tot_new = float(np.real(np.trace(omega @ H)))
            assert E0_sec[rho] <= E_tot_new + 1e-12
            assert E_tot_new <= E0_sec[sigma] + 6.0 + 1e-10
    print("  Verified E_rho channel across ALL 9 (sigma -> rho) pairs of S_3 (incl. 2D irrep std2): "
          "trace=1, exact Pi_rho support, H_R energy diff < 1e-13.")

    # Verify S_3-invariant zero-diagonal block unitary U_B on std2 (2D irrep) using b = 3 on L = 5
    # (at b = 3, m_triv = 5, m_sign = 4, m_std2 = 9, so ALL m_sigma(3) >= 2 as required by Lemma 4!).
    L5 = 5
    dim5 = 3**L5  # 243
    H5 = np.zeros((dim5, dim5), dtype=complex)
    for i in range(L5):
        order = [i, (i + 1) % L5] + [k for k in range(L5) if k not in (i, (i + 1) % L5)]
        inv = np.argsort(order)
        blk = np.kron(h_S3, np.eye(3**(L5 - 2))).reshape((3,) * (2 * L5))
        H5 += blk.transpose(list(inv) + [L5 + x for x in inv]).reshape((dim5, dim5))
    G_B3 = [np.kron(np.kron(M, M), M) for M in G_mats]
    G_R2 = [np.kron(M, M) for M in G_mats]
    G_L5 = [np.kron(G_B3[gi], G_R2[gi]) for gi in range(6)]
    Pi_std2_5 = sum(chars["std2"][gi] * G_L5[gi] for gi in range(6)) * (2.0 / 6.0)
    ev_p5, vec_p5 = np.linalg.eigh(Pi_std2_5)
    Q_std2_5 = vec_p5[:, ev_p5 > 0.5]
    ev_h5, vec_h5 = np.linalg.eigh(Q_std2_5.conj().T @ H5 @ Q_std2_5)
    E0_std2_5 = float(ev_h5[0])
    # Exact 2D ground multiplet V_std2 (and first excited multiplicity-space level E1_mult)
    assert abs(ev_h5[1] - ev_h5[0]) < 1e-12  # 2D irrep degeneracy
    V_std2 = Q_std2_5 @ vec_h5[:, :2]        # 243 x 2 orthonormal basis of ground multiplet
    gs_std2_5 = V_std2[:, 0]
    E1_mult_5 = float(ev_h5[2])              # first excited std2 multiplet

    U_b_3 = np.zeros((27, 27), dtype=complex)
    psi_std2_5 = gs_std2_5.reshape(27, 9)
    rho_B_std2_5 = psi_std2_5 @ psi_std2_5.conj().T
    idx_swap = perms.index((0, 2, 1))
    idx_cyc = perms.index((1, 2, 0))
    for name, chi in chars.items():
        d_ir = dims_irrep[name]
        Pi_B = sum(chi[gi] * G_B3[gi] for gi in range(6)) * (d_ir / 6.0)
        ev_p, vec_p = np.linalg.eigh(Pi_B)
        Q_iso = vec_p[:, ev_p > 0.5]
        m_ir = Q_iso.shape[1] // d_ir
        assert m_ir >= 2  # Lemma 4 hypothesis strictly satisfied for every irrep at b = 3
        if d_ir == 1:
            tau = Q_iso.conj().T @ rho_B_std2_5 @ Q_iso
            _, e_tau = np.linalg.eigh(tau)
            W_loc = e_tau @ zero_diag_unitary(m_ir) @ e_tau.conj().T
            U_b_3 += Q_iso @ W_loc @ Q_iso.conj().T
        else:
            T_swap = Q_iso.conj().T @ G_B3[idx_swap] @ Q_iso
            T_cyc = Q_iso.conj().T @ G_B3[idx_cyc] @ Q_iso
            ev_s, vec_s = np.linalg.eigh(T_swap)
            B_plus = vec_s[:, ev_s > 0]
            B_minus = (2.0 / math.sqrt(3.0)) * ((T_cyc + 0.5 * np.eye(2 * m_ir)) @ B_plus)
            assert np.linalg.norm(B_minus.conj().T @ B_minus - np.eye(m_ir)) < 1e-13
            assert np.linalg.norm(B_plus.conj().T @ B_minus) < 1e-13
            rho_iso = Q_iso.conj().T @ rho_B_std2_5 @ Q_iso
            tau = B_plus.conj().T @ rho_iso @ B_plus + B_minus.conj().T @ rho_iso @ B_minus
            _, e_tau = np.linalg.eigh(tau)
            W_loc = e_tau @ zero_diag_unitary(m_ir) @ e_tau.conj().T
            U_iso = B_plus @ W_loc @ B_plus.conj().T + B_minus @ W_loc @ B_minus.conj().T
            U_b_3 += Q_iso @ U_iso @ Q_iso.conj().T
    assert np.linalg.norm(U_b_3.conj().T @ U_b_3 - np.eye(27)) < 1e-13
    for M3 in G_B3:
        assert np.linalg.norm(U_b_3 @ M3 - M3 @ U_b_3) < 1e-12
    phi_exc = np.kron(U_b_3, np.eye(9)) @ gs_std2_5
    assert np.linalg.norm(Pi_std2_5 @ phi_exc - phi_exc) < 1e-12
    # Schur's lemma: phi_exc must be orthogonal to the ENTIRE 2D ground multiplet V_std2!
    orth_err = float(np.linalg.norm(V_std2.conj().T @ phi_exc))
    assert orth_err < 1e-12
    E_exc = float(np.real(phi_exc.conj().T @ H5 @ phi_exc))
    gap_mult = E1_mult_5 - E0_std2_5
    dE_var = E_exc - E0_std2_5
    assert gap_mult <= dE_var + 1e-12 <= 8.0 + 1e-10  # 4 bonds intersect B={0,1,2} => 2*4*||h|| = 8.0
    print(f"  S_3 std2 (2D irrep, b=3 on L=5) block unitary U_B: exact S_3-invariance (<1e-12), "
          f"||P_{{V_std2}} phi_exc|| = {orth_err:.2e}, gap_mult = {gap_mult:.4f} <= dE = {dE_var:.4f} <= 8.0")

    # 3) Coarse-grained scalar-subgroup edge case: a = 1/2 (M(L) = 2L), G = Z_2 with U_g = -I_2
    #    Here lambda(g) = -1 has order p = 2, and p | Delta_L = 2 for all L, so coarse-graining
    #    into 2-site cells yields U_g^{otimes 2} = +I_4 (trivial action) and standard seam insertion!
    print("\n--- Scalar-subgroup coarse-graining edge case (a=1/2, M(L)=2L, U_g = -I_2) ---")
    X2 = np.array([[0.0, 1.0], [1.0, 0.0]])
    Z2 = np.diag([1.0, -1.0])
    h_sc = 0.5 * np.kron(X2, X2) + 0.3 * np.kron(Z2, np.eye(2)) + 0.2 * np.kron(X2, Z2)
    h_sc_norm = np.linalg.norm(h_sc, 2)
    for L in (2, 3):
        M1, M2 = 2 * L, 2 * (L + 1)
        def ring_sc(M):
            dM = 2**M
            out = np.zeros((dM, dM))
            for i in range(M):
                order = [i, (i + 1) % M] + [k for k in range(M) if k not in (i, (i + 1) % M)]
                inv = np.argsort(order)
                blk = np.kron(h_sc, np.eye(2**(M - 2))).reshape((2,) * (2 * M))
                out += blk.transpose(list(inv) + [M + x for x in inv]).reshape((dM, dM))
            return out
        H1, H2 = ring_sc(M1), ring_sc(M2)
        seam = np.linalg.norm(H2 - np.kron(H1, np.eye(4)), 2)
        ev1 = np.linalg.eigvalsh(H1)
        ev2 = np.linalg.eigvalsh(H2)
        shift = float(np.max((ev2[:len(ev1)] - ev2[0]) - (ev1 - ev1[0])))
        assert shift <= 2.0 * seam + 1e-10 and seam <= 4.0 * h_sc_norm + 1e-10
        print(f"  L={L}->{L+1} (M={M1}->{M2}): seam={seam:.4f} (<={4*h_sc_norm:.4f}), "
              f"max_rel_shift={shift:.4f} (<={2*seam:.4f})")

    # 4) Arbitrary lattice spacing a > 0
    print("\n--- Arbitrary lattice spacing a > 0 nondecreasing bounded-step check ---")
    for name, a in [("a=1", 1.0), ("a=1/2", 0.5), ("a=2", 2.0), ("a=4", 4.0),
                    ("a=pi", math.pi), ("a=sqrt(2)", math.sqrt(2.0))]:
        for fn in (math.floor, math.ceil, round):
            Ms = [fn(L / a) for L in range(5, 100)]
            steps = [Ms[i + 1] - Ms[i] for i in range(len(Ms) - 1)]
            assert min(steps) >= 0 and max(steps) <= math.ceil(1.0 / a) + 1
        print(f"  {name:10s}: floor/ceil/round all nondecreasing with step in [0, {math.ceil(1.0/a)+1}]")


# ==============================================================================
# CHECK 2: NON-FLAT, UNIQUE-GS 2D TI MODEL (CASTELNOVO-CHAMON TC x RK LADDER)
# ==============================================================================
def verify_theorem2_model():
    print("\n" + "=" * 72)
    print("CHECK 2: Non-flat, unique-GS 2D TI model (CC-TC x 3-state Potts RK ladder)")
    print("=" * 72)

    lam = 0.70
    lam_c = 1.0 / math.sqrt(1.0 + math.sqrt(2.0))
    J = -math.log(lam)
    griffiths_lb = 4.0 * J
    assert lam > lam_c and griffiths_lb > math.log(2.0)

    # 2A-i: Exact physical-qubit partial trace vs Ising transfer-matrix formula (L=3, 4 cols)
    def spin_arr(idx, n):
        return np.array([1 if (idx >> k) & 1 else -1 for k in range(n)], dtype=int)

    L3 = 3
    N3 = 1 << L3
    A_states, B_states, entries = {}, {}, []
    for i0 in range(N3):
        s0 = spin_arr(i0, L3)
        for i1 in range(N3 // 2):
            s1 = spin_arr(i1, L3)
            for i2 in range(N3):
                s2 = spin_arr(i2, L3)
                for i3 in range(N3):
                    s3 = spin_arr(i3, L3)
                    eA = tuple(list(s0 * np.roll(s0, -1)) + list(s1 * np.roll(s1, -1)) + list(s0 * s1))
                    eB = tuple(list(s2 * np.roll(s2, -1)) + list(s3 * np.roll(s3, -1))
                               + list(s2 * s3) + list(s1 * s2))
                    amp = math.exp(0.5 * J * (sum(eA) + sum(eB)))
                    if eA not in A_states:
                        A_states[eA] = len(A_states)
                    if eB not in B_states:
                        B_states[eB] = len(B_states)
                    entries.append((A_states[eA], B_states[eB], amp))
    M3 = np.zeros((len(A_states), len(B_states)))
    for a_i, b_i, amp in entries:
        M3[a_i, b_i] += amp
    M3 /= np.linalg.norm(M3)
    p_phys = np.sort(np.linalg.svd(M3, compute_uv=False)**2)[::-1]
    p_phys = p_phys[p_phys > 1e-14]
    xi_phys = -np.log(p_phys)
    xi_phys -= xi_phys[0]

    spins3 = np.array([spin_arr(i, L3) for i in range(N3)], dtype=float)
    E_col3 = np.sum(spins3 * np.roll(spins3, -1, axis=1), axis=1)
    ZA = np.exp(J * E_col3) * (np.exp(J * (spins3 @ spins3.T)) @ np.exp(J * E_col3))
    ZB = np.exp(J * (spins3 @ spins3.T)) @ ZA
    p_pred = (ZA * ZB)[:N3 // 2]
    p_pred /= p_pred.sum()
    xi_pred = np.sort(-np.log(p_pred))
    xi_pred -= xi_pred[0]
    assert np.max(np.abs(xi_phys - xi_pred)) < 1e-14
    print("\n--- 2A: CC-TC physical-qubit exact partial trace vs transfer matrix (L=3, 4 cols) ---")
    print(f"  levels = {np.round(xi_phys, 6)}, max diff = {np.max(np.abs(xi_phys - xi_pred)):.2e}")

    print(f"--- Infinite-cylinder CC-TC (lambda={lam} > lambda_c={lam_c:.6f}, 4J={griffiths_lb:.6f} > ln 2) ---")
    tc_gaps = {}
    for L in (4, 6, 8, 10):
        N = 1 << L
        spins = np.array([[(1 if (i >> b) & 1 else -1) for b in range(L)] for i in range(N)], dtype=float)
        E_col = np.sum(spins * np.roll(spins, -1, axis=1), axis=1)
        T = np.exp(J * (spins @ spins.T) + 0.5 * J * (E_col[:, None] + E_col[None, :]))
        if N <= 256:
            _, evecs = np.linalg.eigh(T)
            v = np.abs(evecs[:, -1])
        else:
            _, evecs = eigsh(T, k=1, which="LA")
            v = np.abs(evecs[:, 0])
        p = v[:N // 2]**2
        p /= p.sum()
        xi = np.sort(-np.log(p))
        xi -= xi[0]
        assert abs(xi[0]) < 1e-14 and xi[1] >= griffiths_lb - 1e-12
        tc_gaps[L] = xi[1]
        print(f"  L={L:2d}: unique GS (0.0), exact gap = {xi[1]:.6f} >= 4J = {griffiths_lb:.6f}")

    # 2B: 3-state Potts RK ladder
    print("\n--- 2B: 3-state Potts RK ladder (a=1, g=exp(-2)) ---")
    a_val, g_val = 1.0, math.exp(-2.0)
    W = np.array([[a_val, g_val, g_val],
                  [g_val, a_val, g_val],
                  [g_val, g_val, a_val]])
    evW = np.sort(np.linalg.eigvalsh(W))
    xi_corr = 1.0 / math.log(evW[-1] / evW[-2])
    print(f"  Bulk correlation length xi_ladder = {xi_corr:.6f}")

    phi = {}
    for l in range(3):
        for r in range(3):
            wts = np.array([W[l, u] * W[u, r] for u in range(3)])
            phi[(l, r)] = np.sqrt(wts / np.sum(wts))

    for L in (3, 4, 5, 6, 7):
        dim = 3**L
        H_rk = lil_matrix((dim, dim), dtype=float)
        pow3 = [3**(L - 1 - k) for k in range(L)]
        for s in range(dim):
            digits = [(s // pow3[k]) % 3 for k in range(L)]
            for x in range(L):
                l = digits[(x - 1) % L]
                u = digits[x]
                r = digits[(x + 1) % L]
                v_lr = phi[(l, r)]
                H_rk[s, s] += 1.0 - v_lr[u]**2
                for up in range(3):
                    if up != u:
                        sp = s + (up - u) * pow3[x]
                        H_rk[s, sp] -= v_lr[u] * v_lr[up]
        H_csr = csr_matrix(H_rk)
        if dim <= 243:
            evals = np.linalg.eigvalsh(H_csr.toarray())[:4]
        else:
            evals = np.sort(eigsh(H_csr, k=4, which="SA", return_eigenvectors=False))
        assert abs(evals[0]) < 1e-11 and evals[1] > 0.05
        print(f"  RK parent H on L={L} (dim={dim:4d}): E0={evals[0]:.2e}, spectral gap={evals[1]:.6f}")

    M_mat = {
        "0": a_val * np.diag([1.0, 1.0, 0.0]),
        "c": a_val * np.diag([0.0, 0.0, 1.0]),
        "2": g_val * (np.ones((3, 3)) - np.eye(3)),
    }
    print("  Exact ladder ES levels (and combined CC-TC x ladder low spectrum):")
    for L in (2, 4, 6, 8):
        p = []
        for s in itertools.product(("0", "c", "2"), repeat=L):
            X = np.eye(3)
            for ch in s:
                X = X @ M_mat[ch]
            tr = float(np.trace(X))
            if tr > 1e-300:
                p.append(tr)
        p = np.array(p)
        p /= p.sum()
        lev = np.sort(-np.log(p))
        lev -= lev[0]
        expected_l2 = (4.0 - math.log(3.0)) if L == 2 else (4.0 - math.log(2.0))
        assert abs(lev[0]) < 1e-13
        assert abs(lev[1] - math.log(2.0)) < 1e-13
        assert abs(lev[2] - expected_l2) < 1e-12
        if L in tc_gaps:
            comb = sorted([0.0, math.log(2.0), tc_gaps[L], lev[2]])
            print(f"    L={L}: ladder=[0, {lev[1]:.6f}, {lev[2]:.6f}], "
                  f"combined lowest 3 distinct=[0, {comb[1]:.6f}, {comb[2]:.6f}]")
        else:
            print(f"    L={L}: ladder=[0, {lev[1]:.6f}, {lev[2]:.6f}] (4 - ln 3 = {4.0 - math.log(3.0):.6f})")

    # 2C: Illustration of Theorem 2(a)-(b) & 2(e) on 1D paramagnetic TFIM (g=2.0)
    print("\n--- 2C: 1D paramagnetic TFIM (g=2.0) wave-packet, energy convergence & trace distance ---")
    g_tf = 2.0
    e_inf_tf, _ = quad(lambda k: -math.sqrt((g_tf - math.cos(k))**2 + math.sin(k)**2) / math.pi,
                       0.0, math.pi)
    print(f"  Exact infinite-volume energy density e_inf = {e_inf_tf:.12f}")
    prev_e_err = None
    for L in (6, 8, 10):
        dim = 1 << L
        rows, cols, data = [], [], []
        h_csr_list = []
        for x in range(L):
            rx, cx, dx = [], [], []
            bx = 1 << (L - 1 - x)
            bx1 = 1 << (L - 1 - ((x + 1) % L))
            for s in range(dim):
                zz = 1.0 if (bool(s & bx) == bool(s & bx1)) else -1.0
                rx.append(s); cx.append(s); dx.append(-zz)
                rx.append(s ^ bx); cx.append(s); dx.append(-g_tf)
            h_csr_list.append(csr_matrix((dx, (rx, cx)), shape=(dim, dim)))
            rows.extend(rx); cols.extend(cx); data.extend(dx)
        H_csr = csr_matrix((data, (rows, cols)), shape=(dim, dim))
        Z0 = np.array([1.0 if (s & (1 << (L - 1))) else -1.0 for s in range(dim)], dtype=float)
        evals, evecs = eigsh(H_csr, k=3, which="SA")
        order = np.argsort(evals)
        evals, evecs = evals[order], evecs[:, order]
        psi0, psi1 = evecs[:, 0], evecs[:, 1]
        e0_dens = evals[0] / L
        e_err = abs(evals[0] - L * e_inf_tf)
        dE1 = evals[1] - evals[0]
        dE21 = evals[2] - evals[1]
        exact_dE21 = (2.0 * math.sqrt(1.0 + g_tf**2 - 2.0 * g_tf * math.cos(2.0 * math.pi / L))
                      - 2.0 * (g_tf - 1.0))
        L_amp2 = L * (float(np.dot(psi1, Z0 * psi0))**2)
        q = 2.0 * math.pi / L
        Hq_psi1 = np.zeros(dim, dtype=complex)
        for x in range(L):
            Hq_psi1 += np.exp(1j * q * x) * (h_csr_list[x] @ psi1 - e0_dens * psi1)
        norm_Hq_psi1 = float(np.linalg.norm(Hq_psi1)**2)
        r0 = psi0.reshape(4, 1 << (L - 2))
        r1 = psi1.reshape(4, 1 << (L - 2))
        td2 = float(np.sum(np.linalg.svd(r1 @ r1.T - r0 @ r0.T, compute_uv=False)))
        print(f"  L={L:2d}: E1-E0={dE1:.5f}, E2-E1={dE21:.5f} (exact 1-magnon={exact_dE21:.5f}), "
              f"|E0-L*e_inf|={e_err:.3e}, ||rho1(I2)-rho0(I2)||_1={td2:.6f}, "
              f"L|<1|Z0|0>|^2={L_amp2:.4f}, ||H(2pi/L)|1>||^2={norm_Hq_psi1:.4f}")
        assert dE21 <= 8.0 * (math.pi**2) / (L**2) + 0.05
        assert L_amp2 > 0.5
        assert norm_Hq_psi1 > 1.0
        if prev_e_err is not None:
            assert e_err < prev_e_err
        prev_e_err = e_err

    # 2D: Theorem 2(d)-(e) mechanism checks (1D cluster SPT disentangler + Gaussian filter Parseval)
    print("\n--- 2D: Theorem 2(d)-(e) energy-defect disentangler & Gaussian filter Parseval check ---")
    H1 = np.array([[1.0, 1.0], [1.0, -1.0]]) / math.sqrt(2.0)
    for L in (4, 6, 8):
        dim = 1 << L
        H_cl = np.zeros((dim, dim), dtype=float)
        cz_diag = np.ones(dim, dtype=float)
        for s in range(dim):
            parity = 0
            for x in range(L):
                xm, xp = (x - 1) % L, (x + 1) % L
                z_sign = (1.0 if ((s >> xm) & 1) == 0 else -1.0) * (1.0 if ((s >> xp) & 1) == 0 else -1.0)
                H_cl[s ^ (1 << x), s] -= z_sign
                if ((s >> x) & 1) and ((s >> xp) & 1):
                    parity ^= 1
            if parity:
                cz_diag[s] = -1.0
        H_all = H1
        for _ in range(L - 1):
            H_all = np.kron(H_all, H1)
        T_L = H_all * cz_diag[None, :]
        ev_cl, vec_cl = np.linalg.eigh(H_cl)
        psi0_cl = vec_cl[:, 0]
        assert abs(abs((T_L @ psi0_cl)[0]) - 1.0) < 1e-12
        K_L = T_L @ (H_cl - ev_cl[0] * np.eye(dim)) @ T_L.T
        N_diag = np.array([bin(s).count("1") for s in range(dim)], dtype=float)
        err_K = float(np.max(np.abs(K_L - np.diag(2.0 * N_diag))))
        assert err_K < 1e-12
        v1_tilde = np.zeros(dim, dtype=float)
        for x in range(L):
            v1_tilde[1 << x] = 1.0 / math.sqrt(L)
        psi1_cl = T_L.T @ v1_tilde
        assert abs(float(psi1_cl @ (H_cl @ psi1_cl)) - ev_cl[0] - 2.0) < 1e-12
        r0 = psi0_cl.reshape(4, 1 << (L - 2))
        r1 = psi1_cl.reshape(4, 1 << (L - 2))
        td_cl = float(np.sum(np.linalg.svd(r1 @ r1.T - r0 @ r0.T, compute_uv=False)))
        W = min(L, 4)
        ub_cl = 2.0 * math.sqrt(W * 2.0 / (2.0 * L))
        assert td_cl <= ub_cl + 1e-12
        print(f"  1D cluster SPT L={L}: ||K_L - 2N_L||_max={err_K:.2e}, "
              f"||rho1(I2)-rho0(I2)||_1={td_cl:.6f} <= pigeonhole-FvdG UB={ub_cl:.6f}")

    rng = np.random.default_rng(42)
    N_toy = 40
    c_val = math.log(2.0)
    delta_val = griffiths_lb - c_val
    gamma_val = min(c_val / 2.0, delta_val)
    spec = np.zeros(N_toy)
    spec[1] = c_val
    spec[2:] = c_val + delta_val + np.linspace(0.0, 5.0, N_toy - 2)
    L_eff = 200
    M_rand = rng.standard_normal((N_toy, N_toy))
    M_rand = 0.5 * (M_rand + M_rand.T)
    M_rand /= np.linalg.norm(M_rand, 2)
    M_rand[0, 0] = 0.0
    M_rand[1, 1] = c_val / L_eff
    tau = (3.0 / gamma_val) * math.sqrt(math.log(L_eff))
    diff_E = spec[:, None] - spec[None, :]
    h_bar = np.exp(-0.5 * (tau**2) * (diff_E**2)) * M_rand
    n0 = float(np.linalg.norm(h_bar[:, 0]))
    v1 = h_bar[:, 1].copy()
    v1[1] -= c_val / L_eff
    n1 = float(np.linalg.norm(v1))
    b_val = float(np.linalg.norm(M_rand, 2)) * (L_eff ** (-4.5))
    assert n0 <= b_val + 1e-15 and n1 <= b_val + 1e-15
    print(f"  Gaussian filter Parseval (L_eff={L_eff}): "
          f"||h_bar|0>||={n0:.3e}, ||(h_bar-c/L)|1>||={n1:.3e} <= {b_val:.3e}")

    print("\nALL CHECKS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    verify_cluster_helix()
    verify_toric_code_4sectors()
    verify_G_equivariant_seam_and_gap()
    verify_theorem2_model()
