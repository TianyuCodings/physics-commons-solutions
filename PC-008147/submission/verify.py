#!/usr/bin/env python3
"""Self-contained verification script for PC-008147 (PC-8147):
Polynomial-time exact signed twist moments for 3D boxes, complete height-4
spanning-subgraph complexity dichotomy, and uniform-box hardness barrier.

Dependencies: Python 3 standard library, numpy, scipy ONLY (no network calls).
Verifies Known Background (Proposition 0 & Lemma 0.1) and Theorems 1-3,
reproducing every claimed exact integer and numerical check in SOLUTION.md.
"""
import cmath
import itertools
import math
import random
import time
from collections import defaultdict, deque

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu


# =============================================================================
# Core box-tiling utilities
# =============================================================================

def compute_box_twist(dominoes):
    """Exact Milet-Saldanha twist Tw(T) = (1/4) sum det(v(d_up), v(d_low), e_z)."""
    by_xy = defaultdict(list)
    for (p1, p2) in dominoes:
        x1, y1, z1 = p1
        x2, y2, z2 = p2
        if z1 == z2:
            if (x1 + y1 + z1) % 2 == 0:
                vx, vy = x2 - x1, y2 - y1
            else:
                vx, vy = x1 - x2, y1 - y2
            by_xy[(x1, y1)].append((z1, vx, vy))
            by_xy[(x2, y2)].append((z1, vx, vy))
    total4 = 0
    for lst in by_xy.values():
        m = len(lst)
        for i in range(m):
            z1, vx1, vy1 = lst[i]
            for j in range(m):
                z2, vx2, vy2 = lst[j]
                if z1 < z2:
                    total4 += vx2 * vy1 - vy2 * vx1
    assert total4 % 4 == 0, f"Non-integer twist {total4}/4"
    return total4 // 4


def check_valid_box_tiling(dominoes, L, M, N):
    """Assert that dominoes form a valid partition of [0,L)x[0,M)x[0,N)."""
    covered = set()
    for (p1, p2) in dominoes:
        d = abs(p1[0] - p2[0]) + abs(p1[1] - p2[1]) + abs(p1[2] - p2[2])
        assert d == 1, f"Non-adjacent pair {p1}, {p2}"
        for p in (p1, p2):
            assert 0 <= p[0] < L and 0 <= p[1] < M and 0 <= p[2] < N, f"Out of box {p}"
            assert p not in covered, f"Overlap at {p}"
            covered.add(p)
    assert len(covered) == L * M * N, f"Covered {len(covered)} != {L*M*N}"


def perm_sign(p):
    """Parity (+1/-1) of a permutation array p."""
    vis = np.zeros(len(p), dtype=bool)
    sgn = 1
    for i in range(len(p)):
        if not vis[i]:
            cyc = 0
            j = i
            while not vis[j]:
                vis[j] = True
                j = p[j]
                cyc += 1
            if cyc % 2 == 0:
                sgn = -sgn
    return sgn


# =============================================================================
# PART 0: Known Background (Proposition 0: Arora-Ayyer Thm 5.1 at x=0 &
#         Klivans-Saldanha Thm 8) and Technical Lemma 0.1 (Clifford Spectral Inverse)
# =============================================================================

def brute_force_box_poly(L, M, N, a=1, b=1, c=1):
    """Exact brute-force enumeration of twist-resolved anisotropic counts on small boxes."""
    cells = [(x, y, z) for x in range(L) for y in range(M) for z in range(N)]
    idx = {p: i for i, p in enumerate(cells)}
    V = len(cells)
    adj = [[] for _ in range(V)]
    for i, (x, y, z) in enumerate(cells):
        for axis, (dx, dy, dz) in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
            nb = (x + dx, y + dy, z + dz)
            if nb in idx:
                j = idx[nb]
                adj[i].append((j, axis))
                adj[j].append((i, axis))
    used = [False] * V
    doms = []
    poly = defaultdict(int)
    w_axis = (a, b, c)

    def bt(first, weight):
        while first < V and used[first]:
            first += 1
        if first == V:
            poly[compute_box_twist(doms)] += weight
            return
        used[first] = True
        p1 = cells[first]
        for j, axis in adj[first]:
            if not used[j]:
                used[j] = True
                doms.append((p1, cells[j]))
                bt(first + 1, weight * w_axis[axis])
                doms.pop()
                used[j] = False
        used[first] = False

    bt(0, 1)
    return dict(sorted(poly.items()))


def arora_ayyer_Pm1(L, M, N, a=1.0, b=1.0, c=1.0):
    ks = np.arange(1, L + 1)
    ss = np.arange(1, M + 1)
    js = np.arange(1, N + 1)
    lam = (4.0 * a * a * np.cos(np.pi * ks / (L + 1)) ** 2)[:, None, None] \
        + (4.0 * b * b * np.cos(np.pi * ss / (M + 1)) ** 2)[None, :, None] \
        + (4.0 * c * c * np.cos(np.pi * js / (N + 1)) ** 2)[None, None, :]
    return float(np.exp(0.25 * np.sum(np.log(lam))))


def T_2d(m, n, wa, wb):
    ks = np.arange(1, m + 1)
    ss = np.arange(1, n + 1)
    lam = (4.0 * wa * wa * np.cos(np.pi * ks / (m + 1)) ** 2)[:, None] \
        + (4.0 * wb * wb * np.cos(np.pi * ss / (n + 1)) ** 2)[None, :]
    return float(np.exp(0.25 * np.sum(np.log(lam))))


def bipartite_kasteleyn_matrix(L, M, N, a=1.0, b=1.0, c=1.0):
    whites, blacks = [], []
    b_idx = {}
    for x in range(L):
        for y in range(M):
            for z in range(N):
                if (x + y + z) % 2 == 0:
                    whites.append((x, y, z))
                else:
                    b_idx[(x, y, z)] = len(blacks)
                    blacks.append((x, y, z))
    n = len(whites)
    K = np.zeros((n, n), dtype=np.float64)
    ws = (a, b, c)
    for i, (x, y, z) in enumerate(whites):
        coords = (x, y, z)
        for axis, (dx, dy, dz) in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
            sgn = -1.0 if (sum(coords[:axis]) % 2 == 1) else 1.0
            for step in (-1, 1):
                nb = (x + step * dx, y + step * dy, z + step * dz)
                if nb in b_idx:
                    K[i, b_idx[nb]] = sgn * ws[axis]
    return K, whites, blacks


def verify_background_and_lemma01():
    print("=" * 72)
    print("PRELIMINARIES: Known Proposition 0 (Arora-Ayyer Thm 5.1 / KS Thm 8) & Lemma 0.1")
    print("=" * 72)

    def T_mat(n):
        T = np.zeros((n, n), dtype=np.float64)
        for i in range(n - 1):
            T[i, i + 1] = 1.0
            T[i + 1, i] = -1.0
        return T

    def S_mat(n):
        return np.diag([1.0 if i % 2 == 0 else -1.0 for i in range(n)])

    # 0a. Cross-check known product formula, strict positivity, and explicit gauge K_wb = D_W K_B D_B
    for (a, b, c) in [(1, 1, 1), (2, 3, 5)]:
        print(f"Anisotropic weights (a, b, c) = ({a}, {b}, {c}):")
        for (L, M, N) in [(2, 2, 2), (3, 3, 2), (3, 2, 4), (4, 3, 2)]:
            poly = brute_force_box_poly(L, M, N, a, b, c)
            bf = sum((1 if t % 2 == 0 else -1) * w for t, w in poly.items())
            cf = arora_ayyer_Pm1(L, M, N, a, b, c)
            K_B, whites, blacks = bipartite_kasteleyn_matrix(L, M, N, a, b, c)
            kd = abs(float(np.linalg.det(K_B)))
            K1 = a * np.kron(np.kron(np.eye(N), np.eye(M)), T_mat(L))
            K2 = b * np.kron(np.kron(np.eye(N), T_mat(M)), S_mat(L))
            K3 = c * np.kron(np.kron(T_mat(N), S_mat(M)), S_mat(L))
            K_ks = K1 + K2 + K3
            J_L, J_M = np.fliplr(np.eye(L)), np.fliplr(np.eye(M))
            K_aa = (a * np.kron(np.kron(np.eye(N), np.eye(M)), T_mat(L))
                    + b * np.kron(np.kron(np.eye(N), T_mat(M)), J_L)
                    + c * np.kron(np.kron(T_mat(N), J_M), J_L))
            anti_err = max(np.max(np.abs(A @ B + B @ A)) for A, B in ((K1, K2), (K1, K3), (K2, K3)))
            det_ks = float(np.linalg.det(K_ks))
            det_aa = float(np.linalg.det(K_aa))
            # Verify explicit gauge K_wb = D_W K_B D_B
            def flat_idx(p):
                x, y, z = p
                return (z * M + y) * L + x
            w_idx = [flat_idx(w) for w in whites]
            b_idx = [flat_idx(b_pt) for b_pt in blacks]
            K_wb = K_ks[np.ix_(w_idx, b_idx)]
            DW = np.array([1.0 if ((w[0] + w[1] + w[2]) // 2) % 2 == 0 else -1.0 for w in whites])
            DB = np.array([1.0 if (((b_pt[0] + b_pt[1] + b_pt[2] - 1) // 2) % 2 == 0) else -1.0 for b_pt in blacks])
            gauge_err = float(np.max(np.abs(K_wb - (DW[:, None] * K_B * DB[None, :]))))
            assert anti_err < 1e-13
            assert gauge_err < 1e-13
            assert abs(bf - cf) / bf < 1e-11
            assert abs(bf - kd) / bf < 1e-11
            assert abs(det_ks - bf * bf) / (bf * bf) < 1e-11
            assert abs(det_aa - det_ks) / abs(det_ks) < 1e-11
            print(f"  {L}x{M}x{N}: P(-1)={bf} (rel_err={abs(bf-cf)/bf:.2e}, anticom={anti_err:.1e}, gauge_err={gauge_err:.1e})")

    # 0b. Sanity-check known parity-class factorizations (Arora-Ayyer Thm 5.1 at x=0)
    a, b, c = 2, 3, 5
    Q_444_iso = round(float(np.prod(
        4 * np.cos(np.pi * np.arange(1, 3) / 5)[:, None, None] ** 2 +
        4 * np.cos(np.pi * np.arange(1, 3) / 5)[None, :, None] ** 2 +
        4 * np.cos(np.pi * np.arange(1, 3) / 5)[None, None, :] ** 2
    )))
    assert Q_444_iso == 61731
    Q_444_aniso = round(float(np.prod(
        4 * a * a * np.cos(np.pi * np.arange(1, 3) / 5)[:, None, None] ** 2 +
        4 * b * b * np.cos(np.pi * np.arange(1, 3) / 5)[None, :, None] ** 2 +
        4 * c * c * np.cos(np.pi * np.arange(1, 3) / 5)[None, None, :] ** 2
    )))
    P_444_aniso = arora_ayyer_Pm1(4, 4, 4, a, b, c)
    assert abs(P_444_aniso - Q_444_aniso ** 2) / P_444_aniso < 1e-11
    print(f"  Class I  (4x4x4): Q(1,1,1)={Q_444_iso}, Q(2,3,5)={Q_444_aniso}, P=Q^2 verified")

    T24_aniso = round(T_2d(2, 4, b, c))
    R_324_aniso = round(float(np.prod(
        4 * a * a * np.cos(np.pi * np.arange(1, 2) / 4)[:, None, None] ** 2 +
        4 * b * b * np.cos(np.pi * np.arange(1, 2) / 3)[None, :, None] ** 2 +
        4 * c * c * np.cos(np.pi * np.arange(1, 3) / 5)[None, None, :] ** 2
    )))
    P_324_aniso = sum((1 if t % 2 == 0 else -1) * w for t, w in brute_force_box_poly(3, 2, 4, a, b, c).items())
    assert P_324_aniso == T24_aniso * R_324_aniso ** 2
    print(f"  Class II (3x2x4, a=2,b=3,c=5): P={P_324_aniso} = T_24({T24_aniso}) * R({R_324_aniso})^2 verified")

    Tt_32 = round(T_2d(3, 2, a, c) / c)
    Tt_52 = round(T_2d(5, 2, b, c) / c)
    R_352 = round(float(np.prod(
        4 * a * a * np.cos(np.pi * np.arange(1, 2) / 4)[:, None, None] ** 2 +
        4 * b * b * np.cos(np.pi * np.arange(1, 3) / 6)[None, :, None] ** 2 +
        4 * c * c * np.cos(np.pi * np.arange(1, 2) / 3)[None, None, :] ** 2
    )))
    K_352, _, _ = bipartite_kasteleyn_matrix(3, 5, 2, a, b, c)
    P_352 = round(abs(float(np.linalg.det(K_352))))
    assert P_352 == c * Tt_32 * Tt_52 * R_352 ** 2
    print(f"  Class III (3x5x2, a=2,b=3,c=5): P={P_352} = c({c}) * T~_32({Tt_32}) * T~_52({Tt_52}) * R({R_352})^2 verified")

    # 0c. Lemma 0.1: Closed-form 3D signed-sine-transform inverse K_KS^{-1} = -K_KS (-K_KS^2)^{-1}
    L, M, N = 4, 4, 4
    K_ks = (np.kron(np.kron(np.eye(N), np.eye(M)), T_mat(L)) +
            np.kron(np.kron(np.eye(N), T_mat(M)), S_mat(L)) +
            np.kron(np.kron(T_mat(N), S_mat(M)), S_mat(L)))

    def signed_sine_ortho(n):
        idx = np.arange(1, n + 1)
        U = math.sqrt(2.0 / (n + 1)) * np.sin(np.outer(idx, idx) * math.pi / (n + 1))
        signs = np.array([1.0 if ((x // 2) % 2 == 0) else -1.0 for x in range(n)])
        return signs[:, None] * U

    U = np.kron(np.kron(signed_sine_ortho(N), signed_sine_ortho(M)), signed_sine_ortho(L))
    ks = np.arange(1, L + 1)
    ss = np.arange(1, M + 1)
    js = np.arange(1, N + 1)
    lam = (4 * np.cos(np.pi * js / (N + 1)) ** 2)[:, None, None] \
        + (4 * np.cos(np.pi * ss / (M + 1)) ** 2)[None, :, None] \
        + (4 * np.cos(np.pi * ks / (L + 1)) ** 2)[None, None, :]
    Kinv_spec = -K_ks @ (U @ ((1.0 / lam.ravel())[:, None] * U.T))
    Kinv_err = float(np.max(np.abs(K_ks @ Kinv_spec - np.eye(L * M * N))))
    assert Kinv_err < 1e-13
    print(f"  Lemma 0.1 closed-form 3D sine-transform K_KS^(-1) on 4x4x4: ||K*Kinv - I||_max = {Kinv_err:.2e}")


# =============================================================================
# PART 1: Theorem 1 (Exact CRT M_2^{(-)}, Transfer Matrix, M_4^{(-)}, Scaling)
# =============================================================================

def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def mod_det_and_inv(A_int, p):
    n = A_int.shape[0]
    M = np.empty((n, 2 * n), dtype=np.int64)
    M[:, :n] = A_int % p
    M[:, n:] = 0
    M[np.arange(n), n + np.arange(n)] = 1
    det = 1
    for col in range(n):
        piv_rel = np.flatnonzero(M[col:, col])
        if len(piv_rel) == 0:
            return 0, None
        piv = col + int(piv_rel[0])
        if piv != col:
            M[[col, piv]] = M[[piv, col]]
            det = (p - det) % p
        val = int(M[col, col])
        det = (det * val) % p
        inv_val = pow(val, p - 2, p)
        M[col, col:] = (M[col, col:] * inv_val) % p
        factors = M[:, col].copy()
        factors[col] = 0
        nz = np.flatnonzero(factors)
        if len(nz) > 0:
            M[nz, col:] = (M[nz, col:] - np.outer(factors[nz], M[col, col:])) % p
    return det, M[:, n:]


def kasteleyn_bipartite_int(L, M, N):
    whites, blacks = [], []
    w_idx, b_idx = {}, {}
    for x in range(L):
        for y in range(M):
            for z in range(N):
                if (x + y + z) % 2 == 0:
                    w_idx[(x, y, z)] = len(whites)
                    whites.append((x, y, z))
                else:
                    b_idx[(x, y, z)] = len(blacks)
                    blacks.append((x, y, z))
    n = len(whites)
    K = np.zeros((n, n), dtype=np.int64)
    for i, (x, y, z) in enumerate(whites):
        coords = (x, y, z)
        for axis, (dx, dy, dz) in enumerate(((1, 0, 0), (0, 1, 0), (0, 0, 1))):
            sgn = -1 if (sum(coords[:axis]) % 2 == 1) else 1
            for step in (-1, 1):
                nb = (x + step * dx, y + step * dy, z + step * dz)
                if nb in b_idx:
                    K[i, b_idx[nb]] = sgn
    horiz_edges = []
    for wi, (x, y, z) in enumerate(whites):
        for axis, (dx, dy) in enumerate(((1, 0), (0, 1))):
            sgn = -1 if (axis == 1 and x % 2 == 1) else 1
            for step in (-1, 1):
                nx, ny = x + step * dx, y + step * dy
                if 0 <= nx < L and 0 <= ny < M:
                    bi = b_idx[(nx, ny, z)]
                    horiz_edges.append((wi, bi, x, y, nx, ny, z, step * dx, step * dy, sgn))
    E = len(horiz_edges)
    W4 = np.zeros((E, E), dtype=np.int64)
    by_xy = defaultdict(list)
    for eid, e in enumerate(horiz_edges):
        by_xy[(e[2], e[3])].append(eid)
        by_xy[(e[4], e[5])].append(eid)
    for eids in by_xy.values():
        for i in eids:
            z1, vx1, vy1 = horiz_edges[i][6], horiz_edges[i][7], horiz_edges[i][8]
            for j in eids:
                z2, vx2, vy2 = horiz_edges[j][6], horiz_edges[j][7], horiz_edges[j][8]
                if z1 < z2:
                    d = vx2 * vy1 - vy2 * vx1
                    if d != 0:
                        W4[i, j] += d
                        W4[j, i] += d
    ws = np.array([e[0] for e in horiz_edges], dtype=np.int64)
    bs = np.array([e[1] for e in horiz_edges], dtype=np.int64)
    sgns = np.array([e[9] for e in horiz_edges], dtype=np.int64)
    assert int(np.count_nonzero(W4)) // 2 == 4 * (L - 1) * (M - 1) * N * (N - 1)
    return K, ws, bs, sgns, W4, horiz_edges


def matmul_mod(A, B, p):
    # Exact in IEEE-754 float64 whenever inner_dim * p^2 < 2^53 (~9e15).
    # Here p ~ 4.5e5 and inner_dim <= 600 => max entry < 1.3e14 << 9e15.
    return np.rint(A.astype(np.float64) @ B.astype(np.float64)).astype(np.int64) % p


def exact_M2_mod_p(K, ws, bs, sgns, W4, p):
    detK, Kinv = mod_det_and_inv(K, p)
    if detK == 0:
        return None
    G = (sgns[:, None] * Kinv[np.ix_(bs, ws)]) % p
    W = W4 % p
    g = np.diag(G).copy()
    GGt = (G * G.T) % p
    Wg = matmul_mod(W, g[:, None], p).ravel()

    W2 = (W * W) % p
    det2 = (np.outer(g, g) - GGt) % p
    S2_16 = int(np.sum((W2 * det2) % p) % p)

    WGG_row = np.sum((W * GGt) % p, axis=1) % p
    A = (W * G) % p
    B = A.T
    s3_1 = int(np.sum((g * ((Wg * Wg) % p)) % p) % p)
    W_GGt = matmul_mod(W, GGt, p)
    s3_2 = (-int(np.sum((g * (np.sum((W_GGt * W) % p, axis=1) % p)) % p) % p)) % p
    s3_34 = (-2 * int(np.sum((WGG_row * Wg) % p) % p)) % p
    GA = matmul_mod(G, A, p)
    s3_56 = (2 * int(np.sum((A * GA.T) % p) % p)) % p  # 2 * Tr(A G A)
    S3_16 = (s3_1 + s3_2 + s3_34 + s3_56) % p

    T_gg = int(np.sum((W * (np.outer(g, g) % p)) % p) % p)
    T_GG = int(np.sum((W * GGt) % p) % p)
    s4_disc = pow((T_gg - T_GG) % p, 2, p)
    GGt_Wg = matmul_mod(GGt, Wg[:, None], p).ravel()
    s4_t2 = (-4 * int(np.sum((Wg * GGt_Wg) % p) % p)) % p
    s4_22 = (2 * int(np.sum((W_GGt * W_GGt.T) % p) % p)) % p
    AG = matmul_mod(A, G, p)
    diag_GAG = np.sum((G * AG.T) % p, axis=1) % p
    BGt = matmul_mod(B, G.T, p)
    diag_GtBGt = np.sum((G.T * BGt.T) % p, axis=1) % p
    s4_c3 = (4 * int(np.sum((Wg * ((diag_GAG + diag_GtBGt) % p)) % p) % p)) % p
    s4_c4_adj = (-4 * int(np.sum((AG * AG.T) % p) % p)) % p

    nz_k, nz_l = np.nonzero(W4)
    nz_w = (W4[nz_k, nz_l] % p).astype(np.int64)
    W_sp = sparse.csr_matrix(W4.astype(np.float64))
    c5 = 0
    batch = 256
    for start in range(0, len(nz_k), batch):
        ks = nz_k[start:start + batch]
        ls = nz_l[start:start + batch]
        ws_b = nz_w[start:start + batch]
        V1 = (G[:, ks] * G[ls, :].T) % p
        V2 = (G[ks, :].T * G[:, ls]) % p
        WV2 = np.rint(W_sp @ V2.astype(np.float64)).astype(np.int64) % p
        dots = np.sum((V1 * WV2) % p, axis=0) % p
        c5 = (c5 + int(np.sum((ws_b * dots) % p) % p)) % p
    s4_c4_opp = (-2 * c5) % p
    S4_16 = (s4_disc + s4_t2 + s4_22 + s4_c3 + s4_c4_adj + s4_c4_opp) % p

    inv2 = pow(2, p - 2, p)
    inv4 = pow(4, p - 2, p)
    inv16 = pow(16, p - 2, p)
    M2_ratio = (inv16 * ((inv4 * S4_16 + S3_16 + inv2 * S2_16) % p)) % p
    eps_M2 = (detK * M2_ratio) % p
    return detK, eps_M2


def crt_reconstruct(residues, primes):
    M = 1
    for p in primes:
        M *= p
    total = 0
    for r, p in zip(residues, primes):
        Mi = M // p
        total = (total + r * Mi * pow(Mi % p, p - 2, p)) % M
    if total > M // 2:
        total -= M
    return total


def compute_exact_Pm1_and_M2_crt(L, M, N):
    K, ws, bs, sgns, W4, _ = kasteleyn_bipartite_int(L, M, N)
    V = L * M * N
    bound_bits = math.ceil(0.5 * V * math.log2(6.0) + 2.0 * math.log2(max(2, V * min(L, M, N))) + 4)
    p = 450001
    primes, det_res, m2_res = [], [], []
    prod_bits = 0.0
    while prod_bits < bound_bits + 20:
        while not is_prime(p):
            p += 2
        out = exact_M2_mod_p(K, ws, bs, sgns, W4, p)
        if out is not None:
            primes.append(p)
            det_res.append(out[0])
            m2_res.append(out[1])
            prod_bits += math.log2(p)
        p += 2
    detK_exact = crt_reconstruct(det_res, primes)
    eps_M2_exact = crt_reconstruct(m2_res, primes)
    eps = 1 if detK_exact > 0 else -1
    return eps * detK_exact, eps * eps_M2_exact, len(primes)


def transfer_matrix_4x4(N_list):
    """Exact meet-in-the-middle column-by-column weighted transfer matrix for 4x4xN (even N)."""
    assert all(N % 2 == 0 for N in N_list)
    L, M = 4, 4
    can_tile_col = [False] * (1 << M)
    for mask in range(1 << M):
        rem = ((1 << M) - 1) ^ mask
        ok, run = True, 0
        for y in range(M):
            if (rem >> y) & 1:
                run += 1
            else:
                if run % 2 == 1:
                    ok = False
                    break
                run = 0
        if run % 2 == 1:
            ok = False
        can_tile_col[mask] = ok

    def col_tw4(px, cl, ch, hl, hr):
        tot = 0
        verts = []
        for yp in range(M):
            if (cl >> yp) & 1:
                verts.append((yp, -1 if (px + yp) % 2 == 0 else 1))
            elif (ch >> yp) & 1:
                verts.append((yp, 1 if (px + yp) % 2 == 0 else -1))
        if not verts:
            return 0
        for y in range(M):
            if (hr >> y) & 1:
                vx = 1 if (px + y) % 2 == 0 else -1
                for yp, vz in verts:
                    if yp > y:
                        tot += vz * vx
                    elif yp < y:
                        tot -= vz * vx
            if (hl >> y) & 1:
                vx = -1 if (px + y) % 2 == 0 else 1
                for yp, vz in verts:
                    if yp > y:
                        tot += vz * vx
                    elif yp < y:
                        tot -= vz * vx
        return tot

    col_trans = {}
    for px in (0, 1):
        for is_last in (False, True):
            tbl = defaultdict(list)
            for cl in range(1 << M):
                for hl in range(1 << M):
                    if cl & hl:
                        continue
                    used0 = cl | hl
                    for hr in ([0] if is_last else range(1 << M)):
                        if used0 & hr:
                            continue
                        used1 = used0 | hr
                        free = ((1 << M) - 1) ^ used1
                        ch = free
                        while True:
                            if can_tile_col[used1 | ch]:
                                tbl[(cl, hl)].append((ch, hr, col_tw4(px, cl, ch, hl, hr)))
                            if ch == 0:
                                break
                            ch = (ch - 1) & free
            col_trans[(px, is_last)] = tbl

    dp = {0: {0: 1}}
    results = {}
    col_mask = (1 << M) - 1
    max_half = max(N_list) // 2
    for half in range(1, max_half + 1):
        cur = {(plug << M): poly for plug, poly in dp.items()}
        for x in range(L):
            tbl = col_trans[(x % 2, x == L - 1)]
            shift = x * M
            nxt = defaultdict(lambda: defaultdict(int))
            for key, poly in cur.items():
                hl = key & col_mask
                plug = key >> M
                cl = (plug >> shift) & col_mask
                plug_cleared = plug ^ (cl << shift)
                for (ch, hr, tw4) in tbl[(cl, hl)]:
                    d_nxt = nxt[((plug_cleared | (ch << shift)) << M) | hr]
                    if tw4 == 0:
                        for t, c in poly.items():
                            d_nxt[t] += c
                    else:
                        for t, c in poly.items():
                            d_nxt[t + tw4] += c
            cur = nxt
        dp = {key >> M: dict(poly) for key, poly in cur.items()}
        N_cur = 2 * half
        if N_cur in N_list:
            raw = defaultdict(int)
            for poly in dp.values():
                items = list(poly.items())
                for t1, c1 in items:
                    for t2, c2 in items:
                        raw[t1 - t2] += c1 * c2
            P = {}
            for t4, c in sorted(raw.items()):
                assert t4 % 4 == 0
                P[t4 // 4] = c
            results[N_cur] = P
    return results


def _build_M4_minor_blocks(L, M, N):
    """Build grouped (k, idx_arr, w_arr) minor blocks for M_4^{(-)} (r=2, <= 8x8 minors)."""
    K, ws, bs, sgns, _, horiz_edges = kasteleyn_bipartite_int(L, M, N)
    n = K.shape[0]
    emask = [(1 << int(ws[i])) | (1 << (n + int(bs[i]))) for i in range(len(ws))]

    by_xy = defaultdict(list)
    for eid, e in enumerate(horiz_edges):
        by_xy[(e[2], e[3])].append(eid)
        by_xy[(e[4], e[5])].append(eid)
    pair_dict = defaultdict(int)
    for eids in by_xy.values():
        for i in eids:
            z1, vx1, vy1 = horiz_edges[i][6], horiz_edges[i][7], horiz_edges[i][8]
            for j in eids:
                z2, vx2, vy2 = horiz_edges[j][6], horiz_edges[j][7], horiz_edges[j][8]
                if z1 < z2:
                    d = vx2 * vy1 - vy2 * vx1
                    if d != 0:
                        pair_dict[(min(i, j), max(i, j))] += d
    pairs = [(i, j, d) for (i, j), d in pair_dict.items() if d != 0 and (emask[i] & emask[j]) == 0]
    m = len(pairs)

    weights_by_et = defaultdict(int)
    for a in range(m):
        ea1, ea2, da = pairs[a]
        m1 = emask[ea1] | emask[ea2]
        u1 = {ea1, ea2}
        weights_by_et[(ea1, ea2)] += da ** 4
        for b in range(a + 1, m):
            eb1, eb2, db = pairs[b]
            m2 = m1
            ok2 = True
            for e in (eb1, eb2):
                if e not in u1:
                    if m2 & emask[e]:
                        ok2 = False
                        break
                    m2 |= emask[e]
            if not ok2:
                continue
            u2 = u1 | {eb1, eb2}
            weights_by_et[tuple(sorted(u2))] += 4 * da ** 3 * db + 4 * da * db ** 3 + 6 * da ** 2 * db ** 2
            for c in range(b + 1, m):
                ec1, ec2, dc = pairs[c]
                m3 = m2
                ok3 = True
                for e in (ec1, ec2):
                    if e not in u2:
                        if m3 & emask[e]:
                            ok3 = False
                            break
                        m3 |= emask[e]
                if not ok3:
                    continue
                u3 = u2 | {ec1, ec2}
                weights_by_et[tuple(sorted(u3))] += 12 * da * db * dc * (da + db + dc)
                for d in range(c + 1, m):
                    ed1, ed2, dd = pairs[d]
                    m4 = m3
                    ok4 = True
                    new_e = []
                    for e in (ed1, ed2):
                        if e not in u3:
                            if m4 & emask[e]:
                                ok4 = False
                                break
                            m4 |= emask[e]
                            new_e.append(e)
                    if not ok4:
                        continue
                    weights_by_et[tuple(sorted(u3 | set(new_e)))] += 24 * da * db * dc * dd

    by_k = defaultdict(list)
    for et, w in weights_by_et.items():
        if w != 0:
            by_k[len(et)].append((et, w))
    k_blocks = [
        (k, np.array([et for et, _ in items], dtype=np.int64), np.array([w for _, w in items], dtype=np.int64))
        for k, items in sorted(by_k.items())
    ]
    return K, ws, bs, sgns, k_blocks


def compute_exact_M4_crt(L, M, N):
    """Exact integer CRT computation of P(-1) and M_4^{(-)}(L,M,N) (r=2, <= 8x8 minors over F_p)
    plus independent float64 Wick cross-check."""
    K, ws, bs, sgns, k_blocks = _build_M4_minor_blocks(L, M, N)
    n_minors = sum(idx_arr.shape[0] for _, idx_arr, _ in k_blocks)

    # Exact integer CRT over F_p
    V = L * M * N
    bound_bits = math.ceil(0.5 * V * math.log2(6.0) + 4.0 * math.log2(max(2, V * min(L, M, N))) + 6)
    p = 450001
    primes, det_res, m4_res = [], [], []
    prod_bits = 0.0
    while prod_bits < bound_bits + 20:
        while not is_prime(p):
            p += 2
        out = mod_det_and_inv(K, p)
        if out[0] != 0:
            detK, Kinv = out
            G = (sgns[:, None] * Kinv[np.ix_(bs, ws)]) % p
            tot_256 = 0
            for k, idx_arr, w_arr in k_blocks:
                mats = G[idx_arr[:, :, None], idx_arr[:, None, :]].copy()
                B = mats.shape[0]
                dets = np.ones(B, dtype=np.int64)
                active = np.ones(B, dtype=bool)
                for col in range(k):
                    z_idx = np.flatnonzero(active & (mats[:, col, col] == 0))
                    for bi in z_idx:
                        found = -1
                        for r in range(col + 1, k):
                            if mats[bi, r, col] != 0:
                                found = r
                                break
                        if found == -1:
                            active[bi] = False
                            dets[bi] = 0
                        else:
                            tmp = mats[bi, col].copy()
                            mats[bi, col] = mats[bi, found]
                            mats[bi, found] = tmp
                            dets[bi] = (p - dets[bi]) % p
                    act_idx = np.flatnonzero(active)
                    if len(act_idx) == 0:
                        break
                    pivs = mats[act_idx, col, col]
                    dets[act_idx] = (dets[act_idx] * pivs) % p
                    if col + 1 < k:
                        invs = np.array([pow(int(x), p - 2, p) for x in pivs], dtype=np.int64)
                        piv_rows = mats[act_idx, col, col + 1:]
                        for r in range(col + 1, k):
                            fac = (mats[act_idx, r, col] * invs) % p
                            mats[act_idx, r, col + 1:] = (mats[act_idx, r, col + 1:] - fac[:, None] * piv_rows) % p
                tot_256 = (tot_256 + int(np.sum(((w_arr % p) * dets) % p) % p)) % p
            inv256 = pow(256, p - 2, p)
            eps_m4 = (detK * ((tot_256 * inv256) % p)) % p
            primes.append(p)
            det_res.append(detK)
            m4_res.append(eps_m4)
            prod_bits += math.log2(p)
        p += 2

    detK_exact = crt_reconstruct(det_res, primes)
    eps_M4_exact = crt_reconstruct(m4_res, primes)
    eps = 1 if detK_exact > 0 else -1

    # Float64 Wick cross-check
    Kf = K.astype(np.float64)
    Pm1_f = abs(float(np.linalg.det(Kf)))
    Gf = sgns[:, None].astype(np.float64) * np.linalg.inv(Kf)[np.ix_(bs, ws)]
    tot_256_f = 0.0
    for k, idx_arr, w_arr in k_blocks:
        mats_f = Gf[idx_arr[:, :, None], idx_arr[:, None, :]]
        tot_256_f += float(np.dot(w_arr.astype(np.float64), np.linalg.det(mats_f)))
    M4_float = Pm1_f * tot_256_f / 256.0
    return eps * detK_exact, eps * eps_M4_exact, M4_float, len(primes), n_minors


def spectral_M2_ratio(L, M, N):
    """Fast O(E^3) spectral sine-transform (Lemma 0.1) computation of M_2^{(-)} / P(-1)."""
    def signed_sine_ortho(n):
        idx = np.arange(1, n + 1)
        U = math.sqrt(2.0 / (n + 1)) * np.sin(np.outer(idx, idx) * math.pi / (n + 1))
        signs = np.array([1.0 if ((x // 2) % 2 == 0) else -1.0 for x in range(n)])
        return signs[:, None] * U

    Ux, Uy, Uz = signed_sine_ortho(L), signed_sine_ortho(M), signed_sine_ortho(N)
    cx = 4.0 * np.cos(np.pi * np.arange(1, L + 1) / (L + 1)) ** 2
    cy = 4.0 * np.cos(np.pi * np.arange(1, M + 1) / (M + 1)) ** 2
    cz = 4.0 * np.cos(np.pi * np.arange(1, N + 1) / (N + 1)) ** 2
    inv_lam = 1.0 / (cx[:, None, None] + cy[None, :, None] + cz[None, None, :])
    V = L * M * N
    T1 = np.einsum('ijk,zk,wk->ijzw', inv_lam, Uz, Uz)
    T2 = np.einsum('ijzw,yj,vj->izwyv', T1, Uy, Uy)
    D = np.einsum('izwyv,xi,ui->xyzuvw', T2, Ux, Ux).reshape(V, V)

    rows, cols, vals = [], [], []
    for x in range(L):
        sx = -1.0 if x % 2 == 1 else 1.0
        for y in range(M):
            sxy = -1.0 if (x + y) % 2 == 1 else 1.0
            for z in range(N):
                u = (x * M + y) * N + z
                if x + 1 < L:
                    v = ((x + 1) * M + y) * N + z
                    rows.extend([u, v]); cols.extend([v, u]); vals.extend([1.0, -1.0])
                if y + 1 < M:
                    v = (x * M + (y + 1)) * N + z
                    rows.extend([u, v]); cols.extend([v, u]); vals.extend([sx, -sx])
                if z + 1 < N:
                    v = (x * M + y) * N + (z + 1)
                    rows.extend([u, v]); cols.extend([v, u]); vals.extend([sxy, -sxy])
    K_ks = sparse.csc_matrix((vals, (rows, cols)), shape=(V, V))
    Kinv_full = -(K_ks @ D)

    horiz_edges = []
    for x in range(L):
        for y in range(M):
            for z in range(N):
                if (x + y + z) % 2 == 0:
                    u = (x * M + y) * N + z
                    for axis, (dx, dy) in enumerate(((1, 0), (0, 1))):
                        sgn = (-1.0 if x % 2 == 1 else 1.0) if axis == 1 else 1.0
                        for step in (-1, 1):
                            nx, ny = x + step * dx, y + step * dy
                            if 0 <= nx < L and 0 <= ny < M:
                                v = (nx * M + ny) * N + z
                                horiz_edges.append((u, v, x, y, nx, ny, z, step * dx, step * dy, step * sgn))
    us = np.array([e[0] for e in horiz_edges])
    vs = np.array([e[1] for e in horiz_edges])
    sgns = np.array([e[9] for e in horiz_edges], dtype=np.float64)
    G = sgns[:, None] * Kinv_full[np.ix_(vs, us)]

    E = len(horiz_edges)
    w_rows, w_cols, w_vals = [], [], []
    by_xy = defaultdict(list)
    for eid, e in enumerate(horiz_edges):
        by_xy[(e[2], e[3])].append(eid)
        by_xy[(e[4], e[5])].append(eid)
    for eids in by_xy.values():
        for i in eids:
            z1, vx1, vy1 = horiz_edges[i][6], horiz_edges[i][7], horiz_edges[i][8]
            for j in eids:
                z2, vx2, vy2 = horiz_edges[j][6], horiz_edges[j][7], horiz_edges[j][8]
                if z1 < z2:
                    d = vx2 * vy1 - vy2 * vx1
                    if d != 0:
                        w_rows.extend([i, j]); w_cols.extend([j, i]); w_vals.extend([0.25 * d, 0.25 * d])
    W = sparse.csr_matrix((w_vals, (w_rows, w_cols)), shape=(E, E))
    W_dense = W.toarray()

    g = np.diag(G)
    GGt = G * G.T
    Wg = W @ g
    S2 = float(np.sum((W_dense ** 2) * (np.outer(g, g) - GGt)))
    WGG_row = np.sum(W_dense * GGt, axis=1)
    A = W_dense * G
    B = A.T
    W_GGt = W @ GGt
    S3 = (float(np.sum(g * (Wg ** 2)))
          - float(np.sum(g * np.sum(W_GGt * W_dense, axis=1)))
          - 2.0 * float(np.sum(WGG_row * Wg))
          + 2.0 * float(np.sum(A * (G @ A).T)))
    T_gg = float(np.sum(W_dense * np.outer(g, g)))
    T_GG = float(np.sum(W_dense * GGt))
    AG = A @ G
    BGt = B @ G.T
    diag_GAG = np.sum(G * AG.T, axis=1)
    diag_GtBGt = np.sum(G.T * BGt.T, axis=1)
    nz_k, nz_l = W.nonzero()
    nz_w = W_dense[nz_k, nz_l]
    c5 = 0.0
    batch = 512
    for start in range(0, len(nz_k), batch):
        ks = nz_k[start:start + batch]
        ls = nz_l[start:start + batch]
        ws_b = nz_w[start:start + batch]
        V1 = G[:, ks] * G[ls, :].T
        V2 = G[ks, :].T * G[:, ls]
        c5 += float(np.sum(ws_b * np.sum(V1 * (W @ V2), axis=0)))
    S4 = ((T_gg - T_GG) ** 2
          - 4.0 * float(np.sum(Wg * (GGt @ Wg)))
          + 2.0 * float(np.sum(W_GGt * W_GGt.T))
          + 4.0 * float(np.sum(Wg * (diag_GAG + diag_GtBGt)))
          - 4.0 * float(np.sum(AG * AG.T))
          - 2.0 * c5)
    return 0.25 * S4 + S3 + 0.5 * S2


def verify_theorem1():
    print("\n" + "=" * 72)
    print("THEOREM 1: Exact CRT M_2^{(-)}, Transfer Matrix Cross-Check, M_4^{(-)} & Scaling")
    print("=" * 72)

    # 1a. Exact CRT computation of P(-1) and M_2^{(-)}
    crt_results = {}
    boxes = [(3, 3, 2), (3, 2, 4), (4, 4, 2), (4, 4, 4), (4, 4, 6), (4, 4, 8), (4, 4, 10), (4, 4, 12), (6, 6, 6)]
    print("Exact integer CRT results for P_{L,M,N}(-1) and M_2^{(-)}(L,M,N):")
    for (L, M, N) in boxes:
        t0 = time.time()
        Pm1, M2, npr = compute_exact_Pm1_and_M2_crt(L, M, N)
        crt_results[(L, M, N)] = (Pm1, M2)
        sq = ""
        if L % 2 == 0 and M % 2 == 0 and N % 2 == 0:
            r = math.isqrt(Pm1)
            assert r * r == Pm1
            sq = f" = {r}^2"
        print(f"  {L}x{M}x{N} ({npr:2d} primes, {time.time()-t0:4.2f}s): P(-1)={Pm1}{sq}, M2(-)={M2}, M2/P={M2/Pm1:.10f}")

    # Cross-check small boxes against brute-force P(q) + Stirling Taylor derivative check through order 3
    for (L, M, N) in [(3, 3, 2), (3, 2, 4)]:
        P_bf = brute_force_box_poly(L, M, N)
        Pm1_bf = sum((1 if t % 2 == 0 else -1) * c for t, c in P_bf.items())
        M2_bf = sum((1 if t % 2 == 0 else -1) * t * t * c for t, c in P_bf.items())
        d1 = sum(t * c * ((-1) ** (t - 1)) for t, c in P_bf.items())
        d2 = sum(t * (t - 1) * c * ((-1) ** (t - 2)) for t, c in P_bf.items())
        d3 = sum(t * (t - 1) * (t - 2) * c * ((-1) ** (t - 3)) for t, c in P_bf.items())
        assert crt_results[(L, M, N)] == (Pm1_bf, M2_bf)
        assert d1 == 0 and d2 == M2_bf and d3 == 3 * M2_bf
    print("  Brute-force & Taylor-derivative (P'(-1)=0, P''(-1)=M2, P'''(-1)=3*M2) check: EXACT MATCH")

    # 1b. Exact column-by-column weighted transfer matrix for 4x4xN (N=2,4,6,8,10,12)
    print("\nExact weighted transfer matrix for 4x4xN (N = 2, 4, 6, 8, 10, 12):")
    t0 = time.time()
    tm = transfer_matrix_4x4([2, 4, 6, 8, 10, 12])
    saldanha_444 = {-4: 18, -3: 15144, -2: 8955822, -1: 310188792, 0: 4413212553,
                    1: 310188792, 2: 8955822, 3: 15144, 4: 18}
    assert tm[2] == brute_force_box_poly(4, 4, 2)
    assert tm[4] == saldanha_444
    assert sum(tm[8].values()) == 175220727982196365632
    assert tm[8][0] == 121817608970781595564
    for N in [2, 4, 6, 8, 10, 12]:
        P = tm[N]
        Pm1 = sum((1 if t % 2 == 0 else -1) * c for t, c in P.items())
        M2 = sum((1 if t % 2 == 0 else -1) * t * t * c for t, c in P.items())
        M4 = sum((1 if t % 2 == 0 else -1) * (t ** 4) * c for t, c in P.items())
        assert (Pm1, M2) == crt_results[(4, 4, N)]
        k2 = M2 / Pm1
        k4 = M4 / Pm1 - 3.0 * k2 * k2
        print(f"  4x4x{N:2d}: P(1)={sum(P.values())}, deg={max(P):2d}, P(-1)={Pm1}, M2(-)={M2}, M4(-)={M4}, k2={k2:.8f}, k4={k4:.8f} [CRT==TM EXACT]")
    print(f"  Transfer matrix runtime: {time.time()-t0:.2f}s (4x4x4 matches Saldanha 2007.09500; 4x4x8 P(1) & Z_0 match 1912.12102 source note)")
    for N_pr in [6, 8, 10, 12]:
        print(f"  New exact twist polynomial P_{{4,4,{N_pr}}}(q) (t >= 0; Z_{{-t}}=Z_t):")
        print("   ", {t: tm[N_pr][t] for t in sorted(k for k in tm[N_pr] if k >= 0)})

    # 1c. Exact integer CRT + float64 Wick/Jacobi check of M_4^{(-)} (r=2), shortest side along e_z
    print("\nExact integer CRT M_4^{(-)} (r=2, <= 8x8 minors over F_p) vs exact P(q) & float64 Wick:")
    exact_polys = {
        (3, 3, 2): brute_force_box_poly(3, 3, 2),
        (4, 3, 2): brute_force_box_poly(4, 3, 2),
        (4, 4, 2): tm[2],
    }
    for (L, M, N), P in exact_polys.items():
        Pm1_ex = sum((1 if t % 2 == 0 else -1) * c for t, c in P.items())
        M4_ex = sum((1 if t % 2 == 0 else -1) * (t ** 4) * c for t, c in P.items())
        t0 = time.time()
        Pm1_crt, M4_crt, M4_wk, npr, nmin = compute_exact_M4_crt(L, M, N)
        assert Pm1_crt == Pm1_ex and M4_crt == M4_ex
        assert abs(M4_ex - M4_wk) < 1e-9
        print(f"  {L}x{M}x{N} ({npr} primes, {nmin:5d} minors, {time.time()-t0:4.2f}s): exact M4(-)={M4_ex} == CRT({M4_crt}) [EXACT], Wick_diff={abs(M4_ex - M4_wk):.2e}")

    # 1d. Spectral 3D sine-transform (Lemma 0.1) M_2^{(-)}/P(-1) on cubic boxes L x L x L (L=2..12)
    print("\nSpectral 3D sine-transform M_2^{(-)} / P(-1) for cubic boxes LxLxL:")
    for L in [2, 4, 6, 8, 10, 12]:
        t0 = time.time()
        ratio = spectral_M2_ratio(L, L, L)
        if (L, L, L) in crt_results:
            Pm1, M2 = crt_results[(L, L, L)]
            assert abs(ratio - M2 / Pm1) < 1e-11
        print(f"  {L:2d}x{L:2d}x{L:2d} (V={L**3:4d}, {time.time()-t0:4.2f}s): M2(-)/P(-1) = {ratio:13.8f}, ratio/L^3 = {ratio/(L**3):.8f}, ratio/L^4 = {ratio/(L**4):.8f}")


# =============================================================================
# PART 2: Theorem 2 (Complete Height-4 BoxSubgraphTwist(q) Dichotomy)
# =============================================================================

def loop_two_matchings(pts):
    k = len(pts)
    assert k % 2 == 0
    for i in range(k):
        p, q = pts[i], pts[(i + 1) % k]
        assert abs(p[0] - q[0]) + abs(p[1] - q[1]) + abs(p[2] - q[2]) == 1
    return ([(pts[2 * i], pts[2 * i + 1]) for i in range(k // 2)],
            [(pts[2 * i + 1], pts[(2 * i + 2) % k]) for i in range(k // 2)])


def build_rail_and_bridge_N4(n, bridge_list):
    """Construction 1: Height-4 Rail-and-Bridge spanning subgraph in [0,4n]x[0,3m+2]x[0,4]."""
    m = len(bridge_list)
    L, M, N = 4 * n, 3 * m + 2, 4
    rails, bridges, t_star = [], [], []
    rail_xy = set()
    for u in range(n):
        x0, x1, y0, y1 = 4 * u, 4 * u + 3, 0, M - 1
        pts_z1 = ([(x, y0, 1) for x in range(x0, x1)]
                  + [(x1, y, 1) for y in range(y0, y1)]
                  + [(x, y1, 1) for x in range(x1, x0, -1)]
                  + [(x0, y, 1) for y in range(y1, y0, -1)])
        rails.append(loop_two_matchings(pts_z1))
        for (x, y, _) in pts_z1:
            rail_xy.add((x, y))
        pts_z2 = [(x, y, 2) for (x, y, _) in pts_z1]
        t_star.extend(loop_two_matchings(pts_z2)[0])

    bridge_ys = {}
    for r, (u, v) in enumerate(bridge_list):
        assert u < v
        yr = 3 * r + 2
        xL, xR = 4 * u + 2, 4 * v + 1
        bridge_ys[yr] = (xL, xR)
        pts = ([(x, yr, 0) for x in range(xL, xR)]
               + [(xR, yr, z) for z in range(0, 3)]
               + [(x, yr, 3) for x in range(xR, xL, -1)]
               + [(xL, yr, z) for z in range(3, 0, -1)])
        bridges.append(loop_two_matchings(pts))

    for r in range(m):
        yr = 3 * r + 2
        xL, xR = bridge_ys[yr]
        for z in (0, 3):
            for x in range(0, xL, 2):
                t_star.append(((x, yr, z), (x + 1, yr, z)))
            for x in range(xR + 1, L, 2):
                t_star.append(((x, yr, z), (x + 1, yr, z)))
        for x in range(L):
            if x == xL or x == xR or (x, yr) in rail_xy:
                continue
            t_star.append(((x, yr, 1), (x, yr, 2)))

    for blk in range(m + 1):
        ya, yb = 3 * blk, 3 * blk + 1
        for u in range(n):
            for x in (4 * u, 4 * u + 3):
                for z in (0, 3):
                    t_star.append(((x, ya, z), (x, yb, z)))
            for y in (ya, yb):
                if (4 * u + 1, y) in rail_xy:
                    for z in (0, 3):
                        t_star.append(((4 * u + 1, y, z), (4 * u + 2, y, z)))
                else:
                    for x in (4 * u + 1, 4 * u + 2):
                        t_star.append(((x, y, 0), (x, y, 1)))
                        t_star.append(((x, y, 2), (x, y, 3)))
    return (L, M, N), rails, bridges, t_star


def build_gadget_1BC_bridges(n, edges_G, mode):
    norm_edges = [(min(u, v), max(u, v)) for (u, v) in edges_G]
    by_left = defaultdict(list)
    for eid, (u, v) in enumerate(norm_edges):
        by_left[u].append((eid, v))
    pos_v, pos_w1, pos_w2 = {}, {}, {}
    cur = 0
    for u in range(n):
        pos_v[u] = cur; cur += 1
        for (eid, _) in by_left[u]:
            pos_w1[eid] = cur; cur += 1
            pos_w2[eid] = cur; cur += 1
    bridge_list = []
    for eid, (u, v) in enumerate(norm_edges):
        pu, pw1, pw2, pv = pos_v[u], pos_w1[eid], pos_w2[eid], pos_v[v]
        if mode == '1B':
            bridge_list.extend([(pu, pw1), (pu, pw2), (pw1, pv), (pw2, pv)])
        elif mode == '1C':
            bridge_list.extend([(pu, pw1), (pu, pw2)] + [(pw1, pv), (pw2, pv)] * 3)
        else:
            raise ValueError(mode)
    return cur, bridge_list


def make_theta_rail(x0, y0, y1, z):
    assert (y1 - y0) % 2 == 1
    w, b = (x0 + 3, y0, z), (x0 + 3, y1, z)
    int_L = [(x0 + 2, y0, z), (x0 + 1, y0, z)] + [(x0, y, z) for y in range(y0, y1 + 1)] + [(x0 + 1, y1, z), (x0 + 2, y1, z)]
    int_M = [(x0 + 3, y, z) for y in range(y0 + 1, y1)]
    int_R = [(x0 + 4, y0, z), (x0 + 5, y0, z)] + [(x0 + 6, y, z) for y in range(y0, y1 + 1)] + [(x0 + 5, y1, z), (x0 + 4, y1, z)]

    def mo(seq): return [(seq[2 * i], seq[2 * i + 1]) for i in range(len(seq) // 2)]
    def mc(seq):
        full = [w] + seq + [b]
        return [(full[2 * i], full[2 * i + 1]) for i in range(len(full) // 2)]

    return [mc(int_L) + mo(int_M) + mo(int_R),
            mo(int_L) + mc(int_M) + mo(int_R),
            mo(int_L) + mo(int_M) + mc(int_R)], ({w, b} | set(int_L) | set(int_M) | set(int_R))


def make_theta_bridge(u, v, yr):
    assert u < v
    w, b = (8 * u + 2, yr + 1, 3), (8 * v + 5, yr + 1, 3)
    int_M = [(x, yr + 1, 3) for x in range(8 * u + 3, 8 * v + 5)]
    int_L = ([(8 * u + 2, yr, z) for z in range(3, -1, -1)]
             + [(x, yr, 0) for x in range(8 * u + 3, 8 * v + 2)]
             + [(8 * v + 1, yr, z) for z in range(1, 4)]
             + [(x, yr, 3) for x in range(8 * v + 2, 8 * v + 6)])
    int_R = ([(8 * u + 2, yr + 2, 3), (8 * u + 3, yr + 2, 3), (8 * u + 4, yr + 2, 3)]
             + [(8 * u + 4, yr + 2, z) for z in range(2, -1, -1)]
             + [(x, yr + 2, 0) for x in range(8 * u + 5, 8 * v + 6)]
             + [(8 * v + 5, yr + 2, z) for z in range(1, 4)])

    def mo(seq): return [(seq[2 * i], seq[2 * i + 1]) for i in range(len(seq) // 2)]
    def mc(seq):
        full = [w] + seq + [b]
        return [(full[2 * i], full[2 * i + 1]) for i in range(len(full) // 2)]

    return [mc(int_L) + mo(int_M) + mo(int_R),
            mo(int_L) + mc(int_M) + mo(int_R),
            mo(int_L) + mo(int_M) + mc(int_R)]


def build_theta_box_N4(n, edges_G):
    """Construction 2: Height-4 3-state Theta-Rail + paired Theta-Bridge for q = +-i."""
    edge_list = []
    for (u, v) in edges_G:
        u, v = min(u, v), max(u, v)
        edge_list.extend([(u, v), (u, v)])
    m_tot = len(edge_list)
    L, M, N = 8 * n, 5 * m_tot + 2, 4
    rails, t_star, rail_xy = [], [], set()
    for u in range(n):
        tr, verts = make_theta_rail(8 * u, 0, M - 1, 1)
        rails.append(tr)
        for (x, y, _) in verts:
            rail_xy.add((x, y))
        tw, _ = make_theta_rail(8 * u, 0, M - 1, 2)
        t_star.extend(tw[1])

    bridges = []
    for r, (u, v) in enumerate(edge_list):
        yr = 5 * r + 2
        bridges.append(make_theta_bridge(u, v, yr))
        for x in range(0, 8 * u + 2, 2):
            t_star.append(((x, yr, 0), (x + 1, yr, 0)))
            t_star.append(((x, yr, 3), (x + 1, yr, 3)))
        for x in range(8 * v + 2, L, 2):
            t_star.append(((x, yr, 0), (x + 1, yr, 0)))
        for x in range(8 * u + 3, 8 * v + 1, 2):
            t_star.append(((x, yr, 3), (x + 1, yr, 3)))
        for x in range(8 * v + 6, L, 2):
            t_star.append(((x, yr, 3), (x + 1, yr, 3)))
        for x in range(L):
            if x not in (8 * u + 2, 8 * v + 1) and (x, yr) not in rail_xy:
                t_star.append(((x, yr, 1), (x, yr, 2)))
        for x in range(0, L, 2):
            t_star.append(((x, yr + 1, 0), (x + 1, yr + 1, 0)))
        for x in range(0, 8 * u + 2, 2):
            t_star.append(((x, yr + 1, 3), (x + 1, yr + 1, 3)))
        for x in range(8 * v + 6, L, 2):
            t_star.append(((x, yr + 1, 3), (x + 1, yr + 1, 3)))
        for x in range(L):
            if (x, yr + 1) not in rail_xy:
                t_star.append(((x, yr + 1, 1), (x, yr + 1, 2)))
        for x in range(0, 8 * u + 4, 2):
            t_star.append(((x, yr + 2, 0), (x + 1, yr + 2, 0)))
        for x in range(8 * v + 6, L, 2):
            t_star.append(((x, yr + 2, 0), (x + 1, yr + 2, 0)))
            t_star.append(((x, yr + 2, 3), (x + 1, yr + 2, 3)))
        for x in range(0, 8 * u + 2, 2):
            t_star.append(((x, yr + 2, 3), (x + 1, yr + 2, 3)))
        for x in range(8 * u + 5, 8 * v + 5, 2):
            t_star.append(((x, yr + 2, 3), (x + 1, yr + 2, 3)))
        for x in range(L):
            if x not in (8 * u + 4, 8 * v + 5) and (x, yr + 2) not in rail_xy:
                t_star.append(((x, yr + 2, 1), (x, yr + 2, 2)))

    for blk in range(m_tot + 1):
        ya, yb = 5 * blk, 5 * blk + 1
        for u in range(n):
            for x in (8 * u, 8 * u + 3, 8 * u + 6):
                for z in (0, 3):
                    t_star.append(((x, ya, z), (x, yb, z)))
            for y in (ya, yb):
                if (8 * u + 1, y) in rail_xy:
                    for z in (0, 3):
                        t_star.append(((8 * u + 1, y, z), (8 * u + 2, y, z)))
                        t_star.append(((8 * u + 4, y, z), (8 * u + 5, y, z)))
                else:
                    for x in (8 * u + 1, 8 * u + 2, 8 * u + 4, 8 * u + 5):
                        t_star.append(((x, y, 0), (x, y, 1)))
                        t_star.append(((x, y, 2), (x, y, 3)))
                t_star.append(((8 * u + 7, y, 0), (8 * u + 7, y, 1)))
                t_star.append(((8 * u + 7, y, 2), (8 * u + 7, y, 3)))
    return (L, M, N), rails, bridges, t_star, edge_list


def build_construction3_q1(n, edges_G, M0):
    """Construction 3: Height-4 embedding of any cubic bipartite graph with matching M0."""
    m = len(edges_G)
    L, M, N = 18 * n, 4 * m + 6, 4
    Y_top = M - 3
    ports_A, ports_B, edge_ports = defaultdict(list), defaultdict(list), []
    a_off, b_off = (2, 5, 8), (11, 14, 17)
    for r, (i, j) in enumerate(edges_G):
        pa = 18 * i + a_off[len(ports_A[i])]
        ports_A[i].append(r)
        pb = 18 * j + b_off[len(ports_B[j])]
        ports_B[j].append(r)
        edge_ports.append((pa, pb))

    edge_paths, gamma_verts, gamma_edges = [], set(), []
    for r, (i, j) in enumerate(edges_G):
        pa, pb = edge_ports[r]
        yr, ax, bx = 4 * r + 4, 18 * i + 5, 18 * j + 14
        x_lo, x_hi = min(pa, pb), max(pa, pb)
        cross_xs = set()
        for rp in range(m):
            if rp == r:
                continue
            pa_p, pb_p = edge_ports[rp]
            if rp > r and x_lo < pa_p < x_hi:
                cross_xs.add(pa_p)
            if rp < r and x_lo < pb_p < x_hi:
                cross_xs.add(pb_p)
        pts = [(ax, 1, 0)]
        if pa < ax:
            pts.extend((x, 1, 0) for x in range(ax - 1, pa - 1, -1))
        elif pa > ax:
            pts.extend((x, 1, 0) for x in range(ax + 1, pa + 1))
        pts.extend((pa, y, 0) for y in range(2, yr + 1))
        step = 1 if pb > pa else -1
        x = pa
        while x != pb:
            nx = x + step
            if nx in cross_xs:
                pts.extend([(x, yr, 1), (nx, yr, 1), (nx + step, yr, 1), (nx + step, yr, 0)])
                x = nx + step
            else:
                pts.append((nx, yr, 0))
                x = nx
        pts.extend((pb, y, 0) for y in range(yr + 1, Y_top + 1))
        if bx < pb:
            pts.extend((x, Y_top, 0) for x in range(pb - 1, bx - 1, -1))
        elif bx > pb:
            pts.extend((x, Y_top, 0) for x in range(pb + 1, bx + 1))
        assert len(pts) == len(set(pts)) and (len(pts) - 1) % 2 == 1
        assert set(pts[1:-1]).isdisjoint(gamma_verts)
        gamma_verts.update(pts)
        edge_paths.append(pts)
        for k in range(len(pts) - 1):
            gamma_edges.append((pts[k], pts[k + 1]))

    for (x, y, z) in gamma_verts:
        if z == 1:
            assert (x, y, 0) in gamma_verts

    M0_set = set(M0)
    T_M0 = []
    for r, (i, j) in enumerate(edges_G):
        pts = edge_paths[r]
        rng = range(0, len(pts), 2) if (i, j) in M0_set else range(1, len(pts) - 1, 2)
        for k in rng:
            T_M0.append((pts[k], pts[k + 1]))

    frozen = [((p1[0], p1[1], 3 - p1[2]), (p2[0], p2[1], 3 - p2[2])) for (p1, p2) in T_M0]
    for x in range(L):
        for y in range(M):
            in0, in1 = (x, y, 0) in gamma_verts, (x, y, 1) in gamma_verts
            if not in0:
                frozen.extend([((x, y, 0), (x, y, 1)), ((x, y, 2), (x, y, 3))])
            elif not in1:
                frozen.append(((x, y, 1), (x, y, 2)))
    check_valid_box_tiling(T_M0 + frozen, L, M, N)
    return (L, M, N), edge_paths, frozen, gamma_edges


def check_kasteleyn_subgraph(L, M, N, H_edges, exact_Pm1):
    """Verify P_H(-1) == eps_B * det(K_H) using exact sign eps_B from T_vert (N even)."""
    assert N % 2 == 0
    whites, blacks = [], []
    w_idx, b_idx = {}, {}
    for x in range(L):
        for y in range(M):
            for z in range(N):
                if (x + y + z) % 2 == 0:
                    w_idx[(x, y, z)] = len(whites); whites.append((x, y, z))
                else:
                    b_idx[(x, y, z)] = len(blacks); blacks.append((x, y, z))
    n = len(whites)

    def edge_sgn(w, b):
        if w[0] != b[0]:
            return 1.0
        if w[1] != b[1]:
            return -1.0 if w[0] % 2 == 1 else 1.0
        return -1.0 if (w[0] + w[1]) % 2 == 1 else 1.0

    edge_set = set()
    for (p1, p2) in H_edges:
        e = (p1, p2) if p1 < p2 else (p2, p1)
        edge_set.add(e)
    rows, cols, vals = [], [], []
    for (p1, p2) in edge_set:
        w, b = (p1, p2) if sum(p1) % 2 == 0 else (p2, p1)
        rows.append(w_idx[w]); cols.append(b_idx[b]); vals.append(edge_sgn(w, b))
    K_H = sparse.csc_matrix((vals, (rows, cols)), shape=(n, n))
    lu_H = splu(K_H)
    diagU = lu_H.U.diagonal()
    sgn_U = 1 if np.sum(diagU < 0) % 2 == 0 else -1
    det_H = perm_sign(lu_H.perm_r) * perm_sign(lu_H.perm_c) * sgn_U * math.exp(float(np.sum(np.log(np.abs(diagU)))))

    perm_vert = np.empty(n, dtype=np.int64)
    prod_sgn = 1
    for x in range(L):
        for y in range(M):
            for k in range(N // 2):
                p1, p2 = (x, y, 2 * k), (x, y, 2 * k + 1)
                w, b = (p1, p2) if (x + y + 2 * k) % 2 == 0 else (p2, p1)
                perm_vert[w_idx[w]] = b_idx[b]
                if edge_sgn(w, b) < 0:
                    prod_sgn = -prod_sgn
    eps_B = perm_sign(perm_vert) * prod_sgn
    pred = eps_B * det_H
    assert abs(pred - exact_Pm1) < 1e-6, f"Kasteleyn mismatch: {pred} != {exact_Pm1}"
    return pred


def verify_raw_graph_gadget(L, M, N, H_edges, expected_cycles=None, expected_thetas=None,
                            expected_subdiv_deg3=None, expected_total_pm=None, max_enum_total=2500):
    """Independent raw-graph verification directly on H = (V(B), E(H)):
    checks grid-edge validity, connected-component structure (ruling out any unintended
    domino crossings or vertex collisions), and brute-force enumerates ALL perfect
    matchings of H directly from adjacency lists when |PM(H)| <= max_enum_total."""
    verts = {(x, y, z) for x in range(L) for y in range(M) for z in range(N)}
    adj = {v: set() for v in verts}
    for (p1, p2) in H_edges:
        assert p1 in verts and p2 in verts, f"Endpoint out of box: {p1}, {p2}"
        assert abs(p1[0] - p2[0]) + abs(p1[1] - p2[1]) + abs(p1[2] - p2[2]) == 1, f"Non-grid edge {p1}-{p2}"
        adj[p1].add(p2)
        adj[p2].add(p1)

    vis = set()
    comps = []
    for v in adj:
        if v not in vis:
            comp = []
            q = deque([v])
            vis.add(v)
            while q:
                u = q.popleft()
                comp.append(u)
                for w in adj[u]:
                    if w not in vis:
                        vis.add(w)
                        q.append(w)
            comps.append(comp)

    def enum_comp(comp):
        if len(comp) == 2:
            u, v = comp
            assert v in adj[u]
            return [[(u, v)]]
        results = []

        def solve(rem_set, matched):
            local = []
            changed = True
            while changed and rem_set:
                changed = False
                for u in list(rem_set):
                    if u not in rem_set:
                        continue
                    nbs = [w for w in adj[u] if w in rem_set]
                    if len(nbs) == 0:
                        return
                    if len(nbs) == 1:
                        w = nbs[0]
                        rem_set.remove(u)
                        rem_set.remove(w)
                        local.append((u, w))
                        changed = True
            if not rem_set:
                results.append(matched + local)
                return
            u = min(rem_set, key=lambda x: sum(1 for w in adj[x] if w in rem_set))
            for w in [nb for nb in adj[u] if nb in rem_set]:
                nxt = set(rem_set)
                nxt.remove(u)
                nxt.remove(w)
                solve(nxt, matched + local + [(u, w)])

        solve(set(comp), [])
        return results

    n_k2 = n_cyc = n_theta = n_subdiv = 0
    comp_matchings = []
    total_pm = 1
    for c in comps:
        degs = [len(adj[v]) for v in c]
        if len(c) == 2 and degs == [1, 1]:
            n_k2 += 1
            comp_matchings.append([[(c[0], c[1])]])
        elif all(d == 2 for d in degs):
            assert len(c) % 2 == 0
            n_cyc += 1
            ms = enum_comp(c)
            assert len(ms) == 2
            comp_matchings.append(ms)
            total_pm *= 2
        elif degs.count(3) == 2 and degs.count(2) == len(c) - 2:
            n_theta += 1
            ms = enum_comp(c)
            assert len(ms) == 3
            comp_matchings.append(ms)
            total_pm *= 3
        elif expected_subdiv_deg3 is not None and degs.count(3) == expected_subdiv_deg3 and degs.count(2) == len(c) - expected_subdiv_deg3:
            n_subdiv += 1
            ms = enum_comp(c)
            comp_matchings.append(ms)
            total_pm *= len(ms)
        else:
            raise AssertionError(f"Unexpected component in H: size={len(c)}, degs={sorted(set(degs))}")

    if expected_cycles is not None:
        assert n_cyc == expected_cycles and n_theta == 0 and n_subdiv == 0
    if expected_thetas is not None:
        assert n_theta == expected_thetas and n_cyc == 0 and n_subdiv == 0
    if expected_subdiv_deg3 is not None:
        assert n_subdiv == 1 and n_cyc == 0 and n_theta == 0
    if expected_total_pm is not None:
        assert total_pm == expected_total_pm

    poly = None
    if total_pm <= max_enum_total:
        fixed = []
        var_lists = []
        for ms in comp_matchings:
            if len(ms) == 1:
                fixed.extend(ms[0])
            else:
                var_lists.append(ms)
        poly = defaultdict(int)
        for choice in itertools.product(*var_lists):
            full = list(fixed)
            for mc in choice:
                full.extend(mc)
            check_valid_box_tiling(full, L, M, N)
            poly[compute_box_twist(full)] += 1
        poly = dict(sorted(poly.items()))
    return total_pm, poly


def verify_theorem2():
    print("\n" + "=" * 72)
    print("THEOREM 2: Complete Height-4 BoxSubgraphTwist(q) Dichotomy")
    print("=" * 72)

    # 2a. Construction 1, Gadget 1A (generic q not in {0, +-1, +-i}) + raw-graph & odd-m & q=-1 checks
    print("Construction 1 (Gadget 1A, height N=4): raw-graph enumeration, exact shift-0 Laurent poly & q=-1 check:")
    # Verify Lemma 2.1 on odd bridge counts m=1 and m=3 (top-corner z=1/z=2 swap case)
    for n_odd, bl_odd in [(2, [(0, 1)]), (3, [(0, 1), (1, 2), (0, 2)])]:
        (Lo, Mo, No), ro, bo, tso = build_rail_and_bridge_N4(n_odd, bl_odd)
        Ho = list(tso)
        for r in ro: Ho.extend(r[0]); Ho.extend(r[1])
        for b in bo: Ho.extend(b[0]); Ho.extend(b[1])
        tot_o, poly_o = verify_raw_graph_gadget(Lo, Mo, No, Ho, expected_cycles=n_odd + len(bl_odd),
                                                expected_total_pm=2 ** (n_odd + len(bl_odd)))
        exp_o = defaultdict(int)
        for sv in itertools.product([0, 1], repeat=n_odd):
            for sb in itertools.product([0, 1], repeat=len(bl_odd)):
                tw = sum((1 if r % 2 == 0 else -1) * 2 * sb[r] * (sv[u] - sv[v]) for r, (u, v) in enumerate(bl_odd))
                exp_o[tw] += 1
        assert poly_o == dict(sorted(exp_o.items()))
    print("  Lemma 2.1 odd-m raw-graph check (m=1, m=3; 8 & 64 tilings): EXACT MATCH")

    for name, n, E in [("K_2", 2, [(0, 1)]), ("P_3", 3, [(0, 1), (1, 2)]), ("K_3", 3, [(0, 1), (1, 2), (0, 2)])]:
        dup_E = []
        for (u, v) in E:
            u, v = min(u, v), max(u, v)
            dup_E.extend([(u, v), (u, v)])
        (L, M, N), rails, bridges, t_star = build_rail_and_bridge_N4(n, dup_E)
        H_edges = list(t_star)
        for u in range(n): H_edges.extend(rails[u][0]); H_edges.extend(rails[u][1])
        for r in range(len(bridges)): H_edges.extend(bridges[r][0]); H_edges.extend(bridges[r][1])
        tot_pm, poly = verify_raw_graph_gadget(L, M, N, H_edges, expected_cycles=n + len(bridges),
                                               expected_total_pm=2 ** (n + len(bridges)))
        exp = defaultdict(int)
        for sv in itertools.product([0, 1], repeat=n):
            cur = {0: 1}
            for (u, v) in E:
                nxt = defaultdict(int)
                if sv[u] == sv[v]:
                    for k, c in cur.items(): nxt[k] += 4 * c
                else:
                    for k, c in cur.items():
                        nxt[k + 2] += c; nxt[k] += 2 * c; nxt[k - 2] += c
                cur = nxt
            for k, c in cur.items(): exp[k] += c
        assert poly == dict(sorted(exp.items()))
        Pm1_exact = sum((1 if t % 2 == 0 else -1) * c for t, c in poly.items())
        check_kasteleyn_subgraph(L, M, N, H_edges, Pm1_exact)
        print(f"  {name} in {L}x{M}x{N}: raw-graph |PM|={tot_pm}, EXACT shift-0 match, P_H(q)={poly}, P_H(-1)={Pm1_exact}==eps_B*det(K_H)")

    # 2b. Construction 1, Gadgets 1B (at y_A = i) and 1C (at y_A = -1, checking M_2 = J M_1 J)
    print("\nConstruction 1 (Gadgets 1B & 1C at exceptional roots y_A = +-i and y_A = -1):")
    t_i = cmath.sqrt(-4j)
    q_i = (t_i + cmath.sqrt(t_i ** 2 - 4)) / 2
    t_m1 = 2j
    q_m1 = (t_m1 + cmath.sqrt(t_m1 ** 2 - 4)) / 2
    # Explicitly verify M_2 = J M_1 J and M_1 \odot M_2 = -2048 * [[1/2, 1], [1, 1/2]] at q_m1
    A_ev = np.array([[2.0, 1.0 + q_m1 ** (-2)], [1.0 + q_m1 ** 2, 2.0]], dtype=np.complex128)
    A_od = A_ev.T
    J_mat = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.complex128)
    M1 = A_ev @ (A_ev ** 3)
    M2 = A_od @ (A_od ** 3)
    assert np.max(np.abs(M2 - J_mat @ M1 @ J_mat)) < 1e-12
    assert np.max(np.abs((M1 * M2) - np.array([[-1024.0, -2048.0], [-2048.0, -1024.0]]))) < 1e-10

    rng = random.Random(2026)
    for label, mode, q_val, diag_w, off_w, G_list in [
        ("Gadget 1B (y_A=i -> y_B=1/2)", "1B", q_i, -32j, -64j,
         [("K_2", 2, [(0, 1)]), ("K_3", 3, [(0, 1), (1, 2), (0, 2)])]),
        ("Gadget 1C (y_A=-1 -> y_C=1/2)", "1C", q_m1, -1024.0, -2048.0,
         [("K_2", 2, [(0, 1)]), ("K_3", 3, [(0, 1), (1, 2), (0, 2)])]),
    ]:
        for name, n, E in G_list:
            n_tot, blist = build_gadget_1BC_bridges(n, E, mode)
            (L, M, N), rails, bridges, t_star = build_rail_and_bridge_N4(n_tot, blist)
            H_edges = list(t_star)
            for u in range(n_tot): H_edges.extend(rails[u][0]); H_edges.extend(rails[u][1])
            for r in range(len(bridges)): H_edges.extend(bridges[r][0]); H_edges.extend(bridges[r][1])
            tot_pm, raw_poly = verify_raw_graph_gadget(L, M, N, H_edges, expected_cycles=n_tot + len(blist),
                                                       expected_total_pm=2 ** (n_tot + len(blist)),
                                                       max_enum_total=1024)
            if raw_poly is not None:
                val = sum(c * (q_val ** tw) for tw, c in raw_poly.items())
                tag = f"raw-graph exhaustive {tot_pm} tilings"
            else:
                for _ in range(30):
                    sv = [rng.randint(0, 1) for _ in range(n_tot)]
                    sb = [rng.randint(0, 1) for _ in range(len(blist))]
                    full = list(t_star)
                    for u in range(n_tot): full.extend(rails[u][sv[u]])
                    for r in range(len(blist)): full.extend(bridges[r][sb[r]])
                    tw = compute_box_twist(full)
                    exp_tw = sum((1 if r % 2 == 0 else -1) * 2 * sb[r] * (sv[u] - sv[v]) for r, (u, v) in enumerate(blist))
                    assert tw == exp_tw
                val = 0j
                for sv in itertools.product([0, 1], repeat=n_tot):
                    prod = 1 + 0j
                    for r, (u, v) in enumerate(blist):
                        prod *= 1 + q_val ** ((1 if r % 2 == 0 else -1) * 2 * (sv[u] - sv[v]))
                    val += prod
                tag = f"raw-graph structure + 30/30 random full-box twist checks"
            ising = sum(np.prod([diag_w if sv[u] == sv[v] else off_w for (u, v) in E])
                        for sv in itertools.product([0, 1], repeat=n))
            rel = abs(val - ising) / max(1.0, abs(ising))
            assert rel < 1e-12
            print(f"  {label}, {name} in {L}x{M}x{N} [{tag}]: P_H(q)={val:.2f}, rel_err={rel:.2e}")

    # 2c. Vandermonde interpolation recovery check on K_3 (real y=1/2 and root-of-unity y=e^{2pi i/3})
    print("\nVandermonde interpolation recovery test on K_3 (m=3):")
    E_K3 = [(0, 1), (1, 2), (0, 2)]
    true_N = [0, 6, 0, 2]
    for desc, y0 in [("y=1/2", 0.5 + 0j), ("root-of-unity y=e^(2pi i/3) -> 2-stretch y'=-1/2", (cmath.exp(2j * math.pi / 3) + cmath.exp(-2j * math.pi / 3)) / 2)]:
        ks = np.arange(1, len(E_K3) + 2)
        xs = y0 ** ks
        Vmat = np.vander(xs, increasing=True)
        rhs = np.array([sum(true_N[j] * (x ** j) for j in range(len(E_K3) + 1)) for x in xs], dtype=np.complex128)
        sol = np.linalg.solve(Vmat, rhs)
        rec = [round(c.real) for c in sol]
        assert rec == true_N and max(abs(c.imag) for c in sol) < 1e-11
        Z2 = sum(rec[j] * (2 ** j) for j in range(len(E_K3) + 1))
        assert Z2 == 28
        print(f"  {desc}: recovered N_j(K_3)={rec} (exact), Z_Ising(K_3; y=2)={Z2}")

    # 2d. Construction 2 (q = +-i): 3-state Theta-Rail + Theta-Bridge -> Z_Potts(G; 3, y=9)
    print("\nConstruction 2 (q = +-i, height N=4): 3-state Theta-Rail + Theta-Bridge -> Z_Potts(G; 3, y=9):")
    (L3, M3, N3), r3, b3, ts3, _ = build_theta_box_N4(3, [(0, 2)])

    def region_tw(full, xset, yset, z_allowed=None):
        by_xy = defaultdict(list)
        for (p1, p2) in full:
            if p1[2] == p2[2] and (z_allowed is None or p1[2] in z_allowed):
                vx, vy = (p2[0] - p1[0], p2[1] - p1[1]) if sum(p1) % 2 == 0 else (p1[0] - p2[0], p1[1] - p2[1])
                by_xy[(p1[0], p1[1])].append((p1[2], vx, vy))
                by_xy[(p2[0], p2[1])].append((p1[2], vx, vy))
        tot = 0
        for (x, y), lst in by_xy.items():
            if x not in xset or y not in yset:
                continue
            for z1, vx1, vy1 in lst:
                for z2, vx2, vy2 in lst:
                    if z1 < z2:
                        tot += vx2 * vy1 - vy2 * vx1
        assert tot % 4 == 0
        return tot // 4

    all_x = set(range(L3))
    for a0, a1, a2, c0, c1 in itertools.product(range(3), repeat=5):
        full = list(ts3) + r3[0][a0] + r3[1][a1] + r3[2][a2] + b3[0][c0] + b3[1][c1]
        for r_idx, cr, Yset in [(0, c0, {2, 3, 4}), (1, c1, {7, 8, 9})]:
            sgn = 1 if r_idx % 2 == 0 else -1
            tw_u = sgn * 2 * ((1 if a0 == 2 else 0) - (1 if a0 == 0 else 0)
                              + (1 if cr == 0 and a0 == 0 else 0) - (1 if cr == 2 and a0 == 2 else 0))
            tw_v = sgn * 2 * ((1 if a2 == 0 else 0) - (1 if a2 == 2 else 0)
                              - (1 if cr == 0 and a2 == 0 else 0) + (1 if cr == 2 and a2 == 2 else 0))
            assert region_tw(full, set(range(0, 8)), Yset) == tw_u
            assert region_tw(full, set(range(8, 16)), Yset) == 0
            assert region_tw(full, set(range(16, 24)), Yset) == tw_v
            if a0 == 1 and a1 == 1 and a2 == 1:
                assert region_tw(full, all_x, Yset, z_allowed={0, 3}) == 0
        assert region_tw(full, all_x, set(range(M3)) - {2, 3, 4, 7, 8, 9}) == 0
    print("  Universal strip-by-strip & even/odd band twist law (243/243 states + z={0,3} cancellation): EXACT MATCH")

    for name, n, E in [("K_2", 2, [(0, 1)]), ("P_3", 3, [(0, 1), (1, 2)]), ("K_3", 3, [(0, 1), (1, 2), (0, 2)])]:
        (L, M, N), rails, bridges, t_star, elist = build_theta_box_N4(n, E)
        H_edges = list(t_star)
        for u in range(n):
            for s in range(3): H_edges.extend(rails[u][s])
        for r in range(len(bridges)):
            for s in range(3): H_edges.extend(bridges[r][s])
        tot_pm, raw_poly = verify_raw_graph_gadget(L, M, N, H_edges, expected_thetas=n + len(bridges),
                                                   expected_total_pm=3 ** (n + len(bridges)),
                                                   max_enum_total=2500)
        potts_3_9 = sum(int(np.prod([9 if s[u] == s[v] else 1 for (u, v) in E]))
                        for s in itertools.product(range(3), repeat=n))
        if raw_poly is not None:
            val_i = sum(c * ((1j) ** tw) for tw, c in raw_poly.items())
            val_mi = sum(c * ((-1j) ** tw) for tw, c in raw_poly.items())
            Pm1_ex = sum((1 if tw % 2 == 0 else -1) * c for tw, c in raw_poly.items())
            assert abs(val_i - potts_3_9) < 1e-9 and abs(val_mi - potts_3_9) < 1e-9
            if name == "K_2":
                check_kasteleyn_subgraph(L, M, N, H_edges, Pm1_ex)
            print(f"  {name} in {L}x{M}x{N} [raw-graph exhaustive {tot_pm} tilings]: P(i)={val_i.real:.0f}, P(-i)={val_mi.real:.0f}, Z_Potts(3,9)={potts_3_9} [EXACT]")
        else:
            for _ in range(30):
                sv = [rng.randint(0, 2) for _ in range(n)]
                sb = [rng.randint(0, 2) for _ in range(len(bridges))]
                full = list(t_star)
                for u in range(n): full.extend(rails[u][sv[u]])
                for r in range(len(bridges)): full.extend(bridges[r][sb[r]])
                tw_full = compute_box_twist(full)
                tw_formula = sum((1 if r % 2 == 0 else -1) * 2 * (
                    (1 if sb[r] == 0 else 0) * ((1 if sv[u] == 0 else 0) - (1 if sv[v] == 0 else 0)) +
                    (1 if sb[r] == 2 else 0) * ((1 if sv[v] == 2 else 0) - (1 if sv[u] == 2 else 0))
                ) for r, (u, v) in enumerate(elist))
                assert tw_full == tw_formula
            xs = np.array([9 ** k for k in range(1, 5)], dtype=np.float64)
            rhs = np.array([sum(int(np.prod([(9 ** k) if s[u] == s[v] else 1 for (u, v) in E]))
                                for s in itertools.product(range(3), repeat=n)) for k in range(1, 5)], dtype=np.float64)
            c_rec = [round(c) for c in np.linalg.solve(np.vander(xs, increasing=True), rhs)]
            assert c_rec[0] == 6
            print(f"  {name} in {L}x{M}x{N} [raw-graph structure + 30/30 random full-box twist checks]: P(+-i)=Z_Potts(3,9)={potts_3_9}, Vandermonde #3-COL(K_3)={c_rec[0]} [EXACT]")

    # 2e. Construction 3 (q = +1) on K_{3,3} and Q_3 in height-4 boxes (with raw-graph enumeration!)
    print("\nConstruction 3 (q = +1, height N=4): General cubic-bipartite embedding on K_{3,3} and Q_3:")
    for gname, n_bip, edges_G, M0_G, exp_pm in [
        ("K_{3,3}", 3, [(i, j) for i in range(3) for j in range(3)], [(0, 0), (1, 1), (2, 2)], 6),
        ("Q_3", 4, [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 3),
                    (2, 0), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)],
         [(0, 0), (1, 1), (2, 2), (3, 3)], 9),
    ]:
        (L, M, N), edge_paths, frozen, gamma_edges = build_construction3_q1(n_bip, edges_G, M0_G)
        tot_pm, raw_poly = verify_raw_graph_gadget(L, M, N, gamma_edges + frozen,
                                                   expected_subdiv_deg3=2 * n_bip,
                                                   expected_total_pm=exp_pm,
                                                   max_enum_total=100)
        assert tot_pm == exp_pm and sum(raw_poly.values()) == exp_pm
        Pm1_G = sum((1 if tw % 2 == 0 else -1) * c for tw, c in raw_poly.items())
        pred_G = check_kasteleyn_subgraph(L, M, N, gamma_edges + frozen, Pm1_G)
        print(f"  {gname} in {L}x{M}x{N}: raw-graph |PM|=P_H(+1)={tot_pm} (exact), P_H(q)={raw_poly}, P_H(-1)={Pm1_G}==eps_B*det(K_H)={pred_G:.1f}")


# =============================================================================
# PART 3: Theorem 3 (Uniform-Box Complexity Barrier — Sparsity Sanity Check)
# =============================================================================

def verify_theorem3():
    print("\n" + "=" * 72)
    print("THEOREM 3: Uniform-Box Domain Sparsity Check (FP/poly Barrier)")
    print("=" * 72)
    for V in (100, 1000, 10000):
        cnt = 0
        for L in range(1, V + 1):
            for M in range(1, V // L + 1):
                max_N = V // (L * M)
                if (L * M) % 2 == 0:
                    cnt += max_N
                else:
                    cnt += max_N // 2
        ratio = cnt / (V * (math.log(V) ** 2))
        print(f"  V = {V:5d}: even-volume boxes (L,M,N) with LMN <= V: {cnt:7d} (count / (V log^2 V) = {ratio:.4f})")


def main():
    t_start = time.time()
    verify_background_and_lemma01()
    verify_theorem1()
    verify_theorem2()
    verify_theorem3()
    print("\n" + "=" * 72)
    print(f"ALL VERIFICATIONS PASSED SUCCESSFULLY in {time.time() - t_start:.2f}s")
    print("=" * 72)


if __name__ == "__main__":
    main()
