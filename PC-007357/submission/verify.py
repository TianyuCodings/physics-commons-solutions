#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons PC-007357:
"Equilibrium weights of flip components in large slab-tiled cubes".

Uses ONLY Python 3 standard library, numpy, and scipy (no numba, no network).
Checks and reproduces EVERY claimed certificate, identity, exact count,
and rigorous integer-certified bound in SOLUTION.md.
"""

import math
import time
from collections import Counter, deque
from fractions import Fraction

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import eigs

T_START = time.time()

# =============================================================================
# Embedded compact word & slab certificates (lexicographic first-free encoding)
# =============================================================================

K24_BASE = [
    (0, (2, 0, 1)), (0, (2, 1, 4)), (0, (2, 3, 0)), (0, (2, 4, 3)),
    (0, (3, 0, 3)), (0, (3, 1, 0)), (0, (3, 3, 4)), (0, (3, 4, 1)),
    (1, (0, 2, 3)), (1, (0, 3, 1)), (1, (1, 2, 0)), (1, (1, 3, 4)),
    (1, (3, 2, 4)), (1, (3, 3, 0)), (1, (4, 2, 1)), (1, (4, 3, 3)),
    (2, (0, 1, 2)), (2, (0, 3, 3)), (2, (1, 0, 3)), (2, (1, 4, 2)),
    (2, (3, 0, 2)), (2, (3, 4, 3)), (2, (4, 1, 3)), (2, (4, 3, 2)),
]

T0_10_WORD = (
    "xxxzzxzxxzxxzxxxxzxxxxxxxxxxzyyzyzxzxxzxzyyyyyzxzzxxzzxzzxxzyyxyxzxzxzyzyz"
    "xzxxxyzzyxyzzxxxxxzxzxzxxzxxxzzyyxxyxzxxzxzxyzyxxxzzxxyxzzzyyyzyzzzzxxzzyy"
    "zzyyzxxzzzzzxxyyzzyzzyxzzxxyzzyzxzzzzxyyzzzzzyyzyzyxyyxyxzzzzzzyyyxxyzzyzz"
    "xxyxxyzzxxxxxxxxxxxxxxxxxxxx"
)

K10_EDGE = [
    (0, (0, 0, 0)), (0, (0, 1, 4)), (0, (1, 1, 0)), (0, (1, 2, 3)),
    (1, (1, 1, 4)), (1, (2, 0, 2)), (1, (2, 0, 4)), (1, (2, 1, 1)),
    (2, (1, 2, 2)), (2, (2, 1, 3)),
]

T_EDGE6_WORD = "xxyxxxxxxyyxxyzxzxxyyyyzyzzzzzyyyyyzzyyxyxxxxyxxxxxxxx"

CHESS_BRICKS = {
    (6, 6, 7): "xxyzxxyzxxxzyyyyzyyzzzzyzyyyyzyzzyyyyzyyzzzzyzyyyyzyzzyyxxxxxxx",
    (6, 8, 7): "xxyzxxxzxxxzxxxzyyyzxxzzxxzzxxzyyyzzxzzzxzzzxzzyyxzzxzzxzzxyyyzxxzxxzxxzyyxxxxxxxxxx",
    (6, 10, 7): "xxxzxxzxxxxzxyyzxxxzyyxyxxxyyyzxxzyzxxzyyzxyyzyyzzyzyyxzyzzxzyyzzxyzzyyzxzyyyzzzxzxyxxzyzxxzyxxxxxxxxxxxx",
    (8, 8, 7): "xyyzxxzzzxyyzyzzxzzzyyyyyyxxxyyyzxyyzzxxzzxyxzyyyzzyzzyyzyzzzyyyyzyyzzzzyzyyyxyzzxxxxyyyyzzzxzyyyxyzxxzyyyxxxxxx",
    (8, 10, 7): "xyxzxxxzyxxxzxxxzxxxzyyzyyzzyzzzxxzzxxzzyyyyyyzzxzzzxzzzyzzzzzxxzzyzxzzyzxxyyxzxyzxxzzzzxxzyyyyzyyzzzzyzyyyyyzxzzzyzzzyzzxxzzyxxxxxxxxxxxxxx",
}

STANDALONE_10X10_WORD = (
    "xyyzzxzxzzxzyzxyyxzzzyzxxxyxyxyyxyxzxzyyyzzyzyyzyyzyyzyzyzyyyyzyzzyyyyyzzy"
    "yyzzxzxzzzyzxyyxzyxzxyzxzyxxxyyxxxxyzzzxzyzzyzxxxzyxxxzyyxxyyxyzyyzzzzyzyy"
    "yzxxxzyyyxzyzyzxxxxxxxxxxxx"
)

STRIP4_BRICKS = {
    (4, 6, 6): "xyxxxxyzxxzxxyzyyzzzyyyxyxyzzxxxxxxx",
    (4, 10, 7): "xxxzxyzxxxxzxxxzyzxxxyyyzyyzzzzyzyyyyyzyyzzzyxyyzyzzzyzxxxxxxxxxxxxxxx",
}

# Four frozen box words from prior submission #12026 (independently verified below)
FROZEN_4X_WORDS = {
    (4, 8, 8, 0): "zyxyzxxzyzxzxzzzzxxzzzyyyyzyyzzzzzzzyyyzyyzzyzzzzzzzzzyyyxxxxxxx",
    (4, 8, 8, 1): "yyyyxxxxxzyxzxzxxzyyyyyzyyyzzyyzzzzyzyyyyyyyyzyzzzyyyyyxxxxxxxxx",
    (4, 6, 8, 0): "zxxxzxzyxzxzxxzyyyyzyyzzzzyzyyyyzzzyzzzyxxxxxxxx",
    (4, 6, 8, 1): "yxxyxxyyxxxxyyyyyyzyyyzzzzyyzyyyyyyyyyyyxxxxxxxx",
}

# =============================================================================
# Core slab geometry, word decoding, and triple-twist implementation
# =============================================================================

def slab_voxels(d, p):
    x, y, z = p
    if d == 0:
        return ((x, y, z), (x, y + 1, z), (x, y, z + 1), (x, y + 1, z + 1))
    elif d == 1:
        return ((x, y, z), (x + 1, y, z), (x, y, z + 1), (x + 1, y, z + 1))
    else:
        return ((x, y, z), (x + 1, y, z), (x, y + 1, z), (x + 1, y + 1, z))


def decode_word(dims, word):
    Lx, Ly, Lz = dims
    free = {(x, y, z) for x in range(Lx) for y in range(Ly) for z in range(Lz)}
    tiles = []
    for ch in word:
        d = "xyz".index(ch)
        p = min(free)
        cells = set(slab_voxels(d, p))
        assert cells <= free, f"Invalid slab placement {(d, p)} in {dims}"
        free -= cells
        tiles.append((d, p))
    assert not free, f"Uncovered voxels left in {dims}: {len(free)}"
    return tiles


def verify_lock(K, dims=None, hard_walls=frozenset()):
    """Verify K is pairwise disjoint, has zero internal flips, and every +/-d
    parallel partner not blocked by a hard wall intersects U(K)."""
    U = set()
    for s in K:
        vs = set(slab_voxels(*s))
        assert U.isdisjoint(vs), f"Overlapping slabs in K at {s}"
        U |= vs
    Kset = set(K)
    for d, p in K:
        for sgn in (+1, -1):
            if dims is not None:
                if sgn == -1 and p[d] == 0 and (d, 0) in hard_walls:
                    continue
                if sgn == +1 and p[d] == dims[d] - 1 and (d, 1) in hard_walls:
                    continue
            q = (
                p[0] + (sgn if d == 0 else 0),
                p[1] + (sgn if d == 1 else 0),
                p[2] + (sgn if d == 2 else 0),
            )
            assert (d, q) not in Kset, f"Internal flip {(d, p)} <-> {(d, q)}"
            assert not U.isdisjoint(slab_voxels(d, q)), f"Unblocked partner of {(d, p)} dir {sgn}"
    return U


def domino_twist_z(doms):
    hy = []
    vz_by_zy = {}
    for (x1, y1, z1), (x2, y2, z2) in doms:
        if x1 == x2 and z1 == z2 and y2 == y1 + 1:
            hy.append((x1, y1, z1))
        elif x1 == x2 and y1 == y2 and z2 == z1 + 1:
            vz_by_zy.setdefault((z1, y1), []).append((x1, +1))
            vz_by_zy.setdefault((z1 + 1, y1), []).append((x1, -1))
    total = 0
    for xh, yh, zh in hy:
        for yv, s2 in ((yh, -1), (yh + 1, +1)):
            for xv, s4 in vz_by_zy.get((zh, yv), ()):
                if xv == xh:
                    continue
                total += (1 if xv > xh else -1) * s2 * (1 if ((xv - xh) & 1) else -1) * s4
    assert total % 4 == 0
    return total // 4


def slab_to_domino_z(tiles):
    doms = []
    for d, p in tiles:
        good = [
            ((x + y) >> 1, (x - y) >> 1, z)
            for x, y, z in slab_voxels(d, p)
            if ((x + y) & 1) == 0
        ]
        doms.append((good[1], good[0]) if good[0] > good[1] else (good[0], good[1]))
    return doms


def permute_tiles(tiles, perm):
    inv = [0, 0, 0]
    for old_k, new_k in enumerate(perm):
        inv[new_k] = old_k
    return [(perm[d], (p[inv[0]], p[inv[1]], p[inv[2]])) for d, p in tiles]


def triple_twist(tiles):
    return (
        domino_twist_z(slab_to_domino_z(permute_tiles(tiles, (2, 0, 1)))),
        domino_twist_z(slab_to_domino_z(permute_tiles(tiles, (1, 2, 0)))),
        domino_twist_z(slab_to_domino_z(tiles)),
    )


# =============================================================================
# Exact Integer Collatz-Wielandt Certification & Strong Connectivity
# =============================================================================

def certify_left_cw(trans_list, v_float, scale=10**14, power_iters=20, bits=90):
    """Exact integer Collatz-Wielandt certification on M^T w.
    trans_list[u] = [(v, int_mult), ...] for M[v, u] = int_mult.
    Returns exact Fractions (lam_lo, lam_hi) and positive integer vector w such that
        lam_lo * w[u] <= (M^T w)[u] <= lam_hi * w[u]  for ALL u.
    For orbit-reduced matrices, lifting w_hat[A] = w[orbit(A)] preserves the exact
    same inequality on the FULL unreduced transfer matrix T^T.
    """
    v_pos = np.abs(v_float)
    v_pos = v_pos / np.max(v_pos)
    w = [max(1, int(round(val * scale))) for val in v_pos]
    for _ in range(power_iters):
        nw = [sum(mult * w[v] for v, mult in edges) for edges in trans_list]
        mx = max(nw)
        shift = max(0, mx.bit_length() - bits)
        w = [max(1, x >> shift) for x in nw]
    min_num = min_den = max_num = max_den = None
    for u, edges in enumerate(trans_list):
        s = sum(mult * w[v] for v, mult in edges)
        wu = w[u]
        if min_num is None or s * min_den < min_num * wu:
            min_num, min_den = s, wu
        if max_num is None or s * max_den > max_num * wu:
            max_num, max_den = s, wu
    return Fraction(min_num, min_den), Fraction(max_num, max_den), w


def certify_right_cw(trans_list, u_float, scale=10**14, power_iters=25, bits=90):
    """Exact integer Collatz-Wielandt certification on M u."""
    n = len(trans_list)
    u_pos = np.abs(u_float)
    u_pos = u_pos / np.max(u_pos)
    u_int = [max(1, int(round(val * scale))) for val in u_pos]
    for _ in range(power_iters):
        Mu = [0] * n
        for col, edges in enumerate(trans_list):
            uc = u_int[col]
            for row, mult in edges:
                Mu[row] += mult * uc
        mx = max(Mu)
        shift = max(0, mx.bit_length() - bits)
        u_int = [max(1, x >> shift) for x in Mu]
    Mu = [0] * n
    for col, edges in enumerate(trans_list):
        uc = u_int[col]
        for row, mult in edges:
            Mu[row] += mult * uc
    min_num = min_den = max_num = max_den = None
    for row in range(n):
        s, ur = Mu[row], u_int[row]
        if min_num is None or s * min_den < min_num * ur:
            min_num, min_den = s, ur
        if max_num is None or s * max_den > max_num * ur:
            max_num, max_den = s, ur
    return Fraction(min_num, min_den), Fraction(max_num, max_den), u_int


def check_strong_conn(trans_list, zero_idx):
    n = len(trans_list)
    rev = [[] for _ in range(n)]
    for u, edges in enumerate(trans_list):
        for v, mult in edges:
            if mult > 0:
                rev[v].append(u)
    dist = [-1] * n
    dist[zero_idx] = 0
    dq = deque([zero_idx])
    while dq:
        x = dq.popleft()
        for p in rev[x]:
            if dist[p] == -1:
                dist[p] = dist[x] + 1
                dq.append(p)
    assert all(d >= 0 for d in dist), "Transfer graph is not strongly connected!"
    return max(dist)


# =============================================================================
# SECTION 1: Bulk & Edge Self-Locking Cores (Theorems 1, 2, 3)
# =============================================================================

def verify_section_1():
    print("=" * 76)
    print("SECTION 1: Bulk & Edge Self-Locking Cores (Theorems 1, 2, 3)")
    print("=" * 76)

    # 1a. Exact MILP non-existence of bulk self-locking sets in [0,4]^3 and [0,5]^3
    for L in (4, 5):
        t0 = time.time()
        slabs = []
        slab_idx = {}
        vox_to_slabs = {}
        for d in range(3):
            for x in range(L - (d != 0)):
                for y in range(L - (d != 1)):
                    for z in range(L - (d != 2)):
                        idx = len(slabs)
                        slabs.append((d, (x, y, z)))
                        slab_idx[(d, (x, y, z))] = idx
                        for v in slab_voxels(d, (x, y, z)):
                            vox_to_slabs.setdefault(v, []).append(idx)
        n = len(slabs)
        rows = []
        lb = []
        ub = []
        rows.append([(i, 1.0) for i in range(n)])
        lb.append(1.0)
        ub.append(np.inf)
        for sids in vox_to_slabs.values():
            rows.append([(s, 1.0) for s in sids])
            lb.append(-np.inf)
            ub.append(1.0)
        for i, (d, p) in enumerate(slabs):
            for sgn in (+1, -1):
                q = (
                    p[0] + (sgn if d == 0 else 0),
                    p[1] + (sgn if d == 1 else 0),
                    p[2] + (sgn if d == 2 else 0),
                )
                if sgn == +1 and (d, q) in slab_idx:
                    rows.append([(i, 1.0), (slab_idx[(d, q)], 1.0)])
                    lb.append(-np.inf)
                    ub.append(1.0)
                blocking = set()
                for v in slab_voxels(d, q):
                    for sid in vox_to_slabs.get(v, []):
                        blocking.add(sid)
                blocking.discard(slab_idx.get((d, q), -1))
                rows.append([(i, -1.0)] + [(sid, 1.0) for sid in blocking])
                lb.append(0.0)
                ub.append(np.inf)
        A = lil_matrix((len(rows), n))
        for r, row in enumerate(rows):
            for c, val in row:
                A[r, c] = val
        res = milp(
            c=np.ones(n),
            integrality=np.ones(n),
            bounds=Bounds(0, 1),
            constraints=LinearConstraint(A.tocsc(), lb, ub),
        )
        assert res.status == 2, f"Expected infeasible for L={L}, got {res.status}"
        print(f"  [PASS] No bulk self-locking set exists in [0,{L}]^3 (HiGHS infeasible in {time.time()-t0:.3f}s)")

    # 1b. Verify K24 bulk self-locking core and its [0,10]^3 zero-twist embedding T0
    U24 = verify_lock(K24_BASE)
    bbox24 = [(min(v[i] for v in U24), max(v[i] for v in U24)) for i in range(3)]
    assert len(K24_BASE) == 24 and len(U24) == 96 and bbox24 == [(0, 5), (0, 5), (0, 5)]
    K24_shifted = [(d, (x + 1, y + 2, z + 2)) for d, (x, y, z) in K24_BASE]
    T0_10 = decode_word((10, 10, 10), T0_10_WORD)
    assert len(T0_10) == 250 and set(K24_shifted) <= set(T0_10)
    tt_T0 = triple_twist(T0_10)
    assert tt_T0 == (0, 0, 0), f"Expected TTw(T0)=(0,0,0), got {tt_T0}"
    print(f"  [PASS] Bulk core K24 verified: |K24|=24, |U|=96, bbox=[0,6)^3, embedded in [0,10]^3 at +(1,2,2) with TTw(T0)={tt_T0}")

    # 1c. Verify K10 edge self-locking core and its [0,6]^3 embedding
    U10 = verify_lock(K10_EDGE, dims=(6, 6, 6), hard_walls={(0, 0), (1, 0)})
    bbox10 = [(min(v[i] for v in U10), max(v[i] for v in U10)) for i in range(3)]
    assert len(K10_EDGE) == 10 and len(U10) == 40 and bbox10 == [(0, 3), (0, 3), (0, 5)]
    T_edge6 = decode_word((6, 6, 6), T_EDGE6_WORD)
    assert len(T_edge6) == 54 and set(K10_EDGE) <= set(T_edge6)
    tt_edge = triple_twist(T_edge6)
    assert tt_edge == (0, 0, 2)
    print(f"  [PASS] Edge core K10 verified: |K10|=10, |U|=40, bbox=[0,4)x[0,4)x[0,6), embedded in [0,6]^3 with TTw={tt_edge}")

    # 1d. Verify central-inversion negation and disjoint-box additivity of TTw (used in Theorem 2)
    def invert_box(tiles, dims):
        out = []
        for d, p in tiles:
            vs = [tuple(dims[k] - 1 - v[k] for k in range(3)) for v in slab_voxels(d, p)]
            out.append((d, tuple(min(v[k] for v in vs) for k in range(3))))
        return out

    t1 = decode_word((4, 6, 8), FROZEN_4X_WORDS[(4, 6, 8, 0)])
    t2 = decode_word((4, 6, 8), FROZEN_4X_WORDS[(4, 6, 8, 1)])
    t1_inv = invert_box(t1, (4, 6, 8))
    tt1, tt2, tt1_inv = triple_twist(t1), triple_twist(t2), triple_twist(t1_inv)
    assert tt1 == (0, 2, 2) and tt2 == (0, -4, 0) and tt1_inv == (0, -2, -2)
    for sh in ((4, 0, 0), (0, 6, 0), (0, 0, 8)):
        comb = t1 + [(d, (p[0] + sh[0], p[1] + sh[1], p[2] + sh[2])) for d, p in t2]
        assert triple_twist(comb) == tuple(a + b for a, b in zip(tt1, tt2))
    print(f"  [PASS] TTw central-inversion negation ({tt1} -> {tt1_inv}) and 3-axis disjoint-box additivity verified")


# =============================================================================
# SECTION 2: Universal Cylinder-Locked Full-Cross-Section Walls (Theorem 4 Lemma)
# =============================================================================

def verify_section_2():
    print("\n" + "=" * 76)
    print("SECTION 2: Universal Cylinder-Locked Walls for All Even (L,M) != (2,*),(4,4)")
    print("=" * 76)

    def reflect_z3(tiles):
        out = []
        for d, p in tiles:
            vs = [(x, y, 6 - z) for x, y, z in slab_voxels(d, p)]
            out.append((d, (min(v[0] for v in vs), min(v[1] for v in vs), min(v[2] for v in vs))))
        return out

    def shift_tiles(tiles, dx, dy, dz):
        return [(d, (p[0] + dx, p[1] + dy, p[2] + dz)) for d, p in tiles]

    def transpose_xy(tiles):
        return [(1 - d if d in (0, 1) else 2, (p[1], p[0], p[2])) for d, p in tiles]

    # 2a. Verify all 5 chessboard height-7 bricks + standalone 10x10x7
    chess_K = {}
    for dims, word in CHESS_BRICKS.items():
        W, Hy, Hz = dims
        T = decode_word(dims, word)
        K = [s for s in T if s[0] in (0, 1) and s[1][2] in (2, 3)]
        U = verify_lock(K, dims=dims, hard_walls={(0, 0), (0, 1), (1, 0), (1, 1)})
        assert {(x, y, 3) for x in range(W) for y in range(Hy)} <= U
        # Verify chessboard boundary rule: every face-normal slab on x=0,W-1 or y=0,Hy-1 has z_min == 2
        for d, (x, y, z) in K:
            if d == 0 and (x == 0 or x == W - 1):
                assert z == 2, f"Chess x-face violation in {dims}: {(d, (x, y, z))}"
            if d == 1 and (y == 0 or y == Hy - 1):
                assert z == 2, f"Chess y-face violation in {dims}: {(d, (x, y, z))}"
        chess_K[(W, Hy)] = K
        if W != Hy:
            chess_K[(Hy, W)] = transpose_xy(K)
    # Standalone 10x10x7
    T10 = decode_word((10, 10, 7), STANDALONE_10X10_WORD)
    K10s = [s for s in T10 if s[0] in (0, 1) and s[1][2] in (2, 3)]
    U10s = verify_lock(K10s, dims=(10, 10, 7), hard_walls={(0, 0), (0, 1), (1, 0), (1, 1)})
    assert {(x, y, 3) for x in range(10) for y in range(10)} <= U10s
    # Explicit composite chessboard assemblies (14x14, 16x18, 10x14)
    for xs, ys in (([6, 8], [6, 8]), ([8, 8], [6, 6, 6]), ([10], [6, 8])):
        K_asm = []
        xoff = 0
        for ix, wx in enumerate(xs):
            yoff = 0
            for iy, wy in enumerate(ys):
                blk = chess_K[(wx, wy)]
                if (ix + iy) % 2 == 1:
                    blk = reflect_z3(blk)
                K_asm.extend(shift_tiles(blk, xoff, yoff, 0))
                yoff += wy
            xoff += wx
        L, M = sum(xs), sum(ys)
        U_asm = verify_lock(K_asm, dims=(L, M, 7), hard_walls={(0, 0), (0, 1), (1, 0), (1, 1)})
        assert {(x, y, 3) for x in range(L) for y in range(M)} <= U_asm
    print("  [PASS] All 5 chessboard height-7 bricks + standalone (10,10,7) verified -> covers ALL even L>=6, M>=6")

    # 2b. Verify strip-4 bricks (4,6,6) and (4,10,7) for L=4, M=6b and M=6b+10
    strip4_K = {}
    for dims, word in STRIP4_BRICKS.items():
        W, Hy, Hz = dims
        T = decode_word(dims, word)
        K = [s for s in T if s[0] in (0, 1) and s[1][2] in (2, 3)]
        U = verify_lock(K, dims=dims, hard_walls={(0, 0), (0, 1), (1, 0), (1, 1)})
        assert {(x, y, 3) for x in range(W) for y in range(Hy)} <= U
        for d, (x, y, z) in K:
            if d == 1 and y == 0:
                assert z == 2, f"Strip4 y=0 violation in {dims}"
            if d == 1 and y == Hy - 1:
                assert z == 3, f"Strip4 y=Hy-1 violation in {dims}"
        strip4_K[Hy] = K
    for ys in ([6, 6], [6, 10], [6, 6, 10]):
        K_asm = []
        yoff = 0
        for wy in ys:
            K_asm.extend(shift_tiles(strip4_K[wy], 0, yoff, 0))
            yoff += wy
        M = sum(ys)
        U_asm = verify_lock(K_asm, dims=(4, M, 7), hard_walls={(0, 0), (0, 1), (1, 0), (1, 1)})
        assert {(x, y, 3) for x in range(4) for y in range(M)} <= U_asm
    print("  [PASS] Strip-4 bricks (4,6,6) [|K|=12] and (4,10,7) [|K|=20] verified -> covers ALL 4x(6b) & 4x(6b+10)")

    # 2c. Verify 3-module height-16 certificate (B0, B1, B2) for ALL 4 x (6b + 8) (b >= 0)
    dec4x = {k: decode_word(k[:3], w) for k, w in FROZEN_4X_WORDS.items()}
    # Independently verify every frozen box has 0 internal flips and pairwise y/z face compatibility
    def face_set(tiles, axis, side, L_ax):
        target = 0 if side == 0 else L_ax - 1
        return {
            tuple(p[k] for k in range(3) if k != axis)
            for d, p in tiles
            if d == axis and p[axis] == target
        }

    for k, tiles in dec4x.items():
        # Zero internal flips
        tset = set(tiles)
        for d, p in tiles:
            q = (p[0] + (d == 0), p[1] + (d == 1), p[2] + (d == 2))
            assert (d, q) not in tset, f"Internal flip in {k}"
    # Check all y-interfaces between opposite colors (8->6 and 6->6) and z-interfaces (8->8 and 6->6)
    for wy1, wy2 in ((8, 6), (6, 6)):
        for c in (0, 1):
            f_top = face_set(dec4x[(4, wy1, 8, c)], 1, 1, wy1)
            f_bot = face_set(dec4x[(4, wy2, 8, 1 - c)], 1, 0, wy2)
            assert f_top.isdisjoint(f_bot), f"y-interface flip {wy1}->{wy2} c={c}"
    for wy in (6, 8):
        for c in (0, 1):
            f_top = face_set(dec4x[(4, wy, 8, c)], 2, 1, 8)
            f_bot = face_set(dec4x[(4, wy, 8, 1 - c)], 2, 0, 8)
            assert f_top.isdisjoint(f_bot), f"z-interface flip wy={wy} c={c}"

    # Extract peeled core modules (B0, B1, B2) from 4x32x16 assembly
    def peel_cyl(tiles, Lx, Ly):
        rem = set(tiles)
        vox = {v: t for t in rem for v in slab_voxels(*t)}
        while True:
            rm = []
            for d, p in rem:
                bad = False
                for sgn in (+1, -1):
                    if d == 0 and ((sgn == -1 and p[0] == 0) or (sgn == +1 and p[0] == Lx - 1)):
                        continue
                    if d == 1 and ((sgn == -1 and p[1] == 0) or (sgn == +1 and p[1] == Ly - 1)):
                        continue
                    q = (
                        p[0] + (sgn if d == 0 else 0),
                        p[1] + (sgn if d == 1 else 0),
                        p[2] + (sgn if d == 2 else 0),
                    )
                    if (d, q) in rem or not any(v in vox for v in slab_voxels(d, q)):
                        bad = True
                        break
                if bad:
                    rm.append((d, p))
            if not rm:
                break
            for t in rm:
                rem.remove(t)
                for v in slab_voxels(*t):
                    del vox[v]
        return rem

    tiles_32 = []
    for iz in range(2):
        yoff = 0
        for iy, wy in enumerate([8, 6, 6, 6, 6]):
            for d, (x, y, z) in dec4x[(4, wy, 8, (iy + iz) % 2)]:
                tiles_32.append((d, (x, y + yoff, z + iz * 8)))
            yoff += wy
    core_32 = peel_cyl(tiles_32, 4, 32)
    blocks = []
    yoff = 0
    for wy in [8, 6, 6, 6, 6]:
        blk = sorted((d, (x, y - yoff, z)) for d, (x, y, z) in core_32 if yoff <= y < yoff + wy)
        blocks.append(blk)
        yoff += wy
    assert blocks[1] == blocks[3] and blocks[2] == blocks[4]
    B0, B1, B2 = blocks[0], blocks[1], blocks[2]
    assert (len(B0), len(B1), len(B2)) == (81, 26, 42)
    # Verify finite interface conditions: assembly [B0] + [B1,B2,...][:b] works for b=0..5
    # (Checking b=0,1,2,3 exhausts every possible local neighborhood: B0 alone, B0-B1, B0-B1-B2, B1-B2-B1!)
    for b_cnt in range(6):
        K_asm = list(B0)
        yoff = 8
        for i in range(b_cnt):
            K_asm.extend(shift_tiles(B1 if i % 2 == 0 else B2, 0, yoff, 0))
            yoff += 6
        M = 8 + 6 * b_cnt
        U_asm = verify_lock(K_asm, dims=(4, M, 16), hard_walls={(0, 0), (0, 1), (1, 0), (1, 1)})
        assert all((x, y, z) in U_asm for x in range(4) for y in range(M) for z in (11, 12))
    # Verify B0 has NO compatible vertical shift s in 1..12 (guarantees exact renewal separation >= 13!)
    U0_map = {v: s for s in B0 for v in slab_voxels(*s)}
    zs0 = [v[2] for v in U0_map]
    assert (min(zs0), max(zs0)) == (1, 15)
    compat_shifts = []
    for s in range(1, 16):
        ok = True
        for t in B0:
            ts = (t[0], (t[1][0], t[1][1], t[1][2] + s))
            for v in slab_voxels(*ts):
                if v in U0_map and U0_map[v] != ts:
                    ok = False
                    break
            if not ok:
                break
        if ok:
            compat_shifts.append(s)
    assert compat_shifts == [13, 15], f"Unexpected compatible shifts for B0: {compat_shifts}"
    print(f"  [PASS] 3-module height-16 wall (|B0|={len(B0)}, |B1|={len(B1)}, |B2|={len(B2)}) verified -> covers ALL 4x(6b+8)")
    print(f"         B0 z-range=[1,15], full planes z=11,12, compatible shifts in 1..15 = {compat_shifts} (min sep >= 13)")
    return strip4_K[6]


# =============================================================================
# SECTION 3: 4x4xN Connectivity Proof & Exact Free-Cylinder Transfer Matrices
# =============================================================================

def verify_section_3():
    print("\n" + "=" * 76)
    print("SECTION 3: 4x4xN Flip-Connectivity Proof & Free-Cylinder Transfer Matrices")
    print("=" * 76)

    # 3a. Base-case exact flip-connectivity check for 4x4x{1,2,3}
    for Lz, expected_Z in ((1, 1), (2, 165), (3, 1065)):
        Lx, Ly = 4, 4
        slabs = []
        for d in range(3):
            for x in range(Lx - (d != 0)):
                for y in range(Ly - (d != 1)):
                    for z in range(Lz - (d != 2)):
                        slabs.append((d, (x, y, z)))
        n_vox = Lx * Ly * Lz
        vid = {(x, y, z): (z * Ly + y) * Lx + x for z in range(Lz) for y in range(Ly) for x in range(Lx)}
        smask = []
        by_min = [[] for _ in range(n_vox)]
        for i, s in enumerate(slabs):
            m = 0
            for v in slab_voxels(*s):
                m |= 1 << vid[v]
            smask.append(m)
            by_min[(m & -m).bit_length() - 1].append(i)
        tilings = []

        def dfs_base(rem, cur):
            if rem == 0:
                tilings.append(frozenset(cur))
                return
            b = (rem & -rem).bit_length() - 1
            for i in by_min[b]:
                if (rem & smask[i]) == smask[i]:
                    dfs_base(rem ^ smask[i], cur + [i])

        dfs_base((1 << n_vox) - 1, [])
        assert len(tilings) == expected_Z
        s2i = {s: i for i, s in enumerate(slabs)}
        cube_pairs = [
            (
                (s2i[(0, (x, y, z))], s2i[(0, (x + 1, y, z))]),
                (s2i[(1, (x, y, z))], s2i[(1, (x, y + 1, z))]),
                (s2i[(2, (x, y, z))], s2i[(2, (x, y, z + 1))]),
            )
            for x in range(Lx - 1)
            for y in range(Ly - 1)
            for z in range(Lz - 1)
        ]
        tset = {t: i for i, t in enumerate(tilings)}
        seen = {0}
        dq = deque([0])
        while dq:
            u = dq.popleft()
            T = tilings[u]
            for triple in cube_pairs:
                for k, (a, b) in enumerate(triple):
                    if a in T and b in T:
                        base = T - {a, b}
                        for k2, (a2, b2) in enumerate(triple):
                            if k2 != k:
                                v = tset[base | {a2, b2}]
                                if v not in seen:
                                    seen.add(v)
                                    dq.append(v)
                        break
        assert len(seen) == expected_Z
    print("  [PASS] Base cases 4x4x1 (Z=1), 4x4x2 (Z=165), 4x4x3 (Z=1065): each has 1 flip component")

    # 3b. Self-contained 4-floor inductive proof for ALL 4x4xN (N >= 4)
    t0 = time.time()
    FULL16 = (1 << 16) - 1
    SQ4 = [0] * 16
    DX4 = [0] * 16
    DY4 = [0] * 16
    for i in range(16):
        x, y = i % 4, i // 4
        if x < 3 and y < 3:
            SQ4[i] = (1 << i) | (1 << (i + 1)) | (1 << (i + 4)) | (1 << (i + 5))
        if x < 3:
            DX4[i] = (1 << i) | (1 << (i + 1))
        if y < 3:
            DY4[i] = (1 << i) | (1 << (i + 4))

    def layer_opts4(A):
        rem = FULL16 ^ A
        out = []

        def dfs(r, B, cur):
            if r == 0:
                out.append((B, tuple(cur)))
                return
            i = (r & -r).bit_length() - 1
            x, y = i % 4, i // 4
            if SQ4[i] and (r & SQ4[i]) == SQ4[i]:
                dfs(r ^ SQ4[i], B, cur + [(2, x, y)])
            if DX4[i] and (r & DX4[i]) == DX4[i]:
                dfs(r ^ DX4[i], B | DX4[i], cur + [(1, x, y)])
            if DY4[i] and (r & DY4[i]) == DY4[i]:
                dfs(r ^ DY4[i], B | DY4[i], cur + [(0, x, y)])

        dfs(rem, 0, [])
        return out

    seen4 = {0}
    q4 = [0]
    opts4 = {}
    while q4:
        u = q4.pop()
        opts4[u] = layer_opts4(u)
        for B, _ in opts4[u]:
            if B not in seen4:
                seen4.add(B)
                q4.append(B)
    states4 = sorted(seen4)
    assert len(states4) == 70
    dist4 = {0: 0}
    for step in range(1, 6):
        for A in states4:
            if A not in dist4 and any(B in dist4 and dist4[B] == step - 1 for B, _ in opts4[A]):
                dist4[A] = step
    assert Counter(dist4.values()) == Counter({0: 1, 1: 34, 2: 29, 3: 6})

    def flip_nbrs(ts):
        nbrs = []
        for d, p in ts:
            q = (p[0] + (d == 0), p[1] + (d == 1), p[2] + (d == 2))
            if (d, q) in ts:
                base = ts - {(d, p), (d, q)}
                for nd in range(3):
                    if nd != d:
                        nq = (p[0] + (nd == 0), p[1] + (nd == 1), p[2] + (nd == 2))
                        nbrs.append(base | {(nd, p), (nd, nq)})
        return nbrs

    def plug_at4(ts, z_plane):
        m = 0
        for d, (x, y, z) in ts:
            if z == z_plane - 1 and d in (0, 1):
                i = y * 4 + x
                m |= DX4[i] if d == 1 else DY4[i]
        return m

    # Step (i): All 64 masks A with dist <= 2 reduce every 3-floor completion A->B->C->0 to C'=0
    for A in states4:
        if dist4[A] > 2:
            continue
        t3_list = []
        for B, s0 in opts4[A]:
            for C, s1 in opts4[B]:
                for D, s2 in opts4[C]:
                    if D == 0:
                        ts = frozenset(
                            [(d, (x, y, 0)) for d, x, y in s0]
                            + [(d, (x, y, 1)) for d, x, y in s1]
                            + [(d, (x, y, 2)) for d, x, y in s2]
                        )
                        t3_list.append(ts)
        # BFS backwards from all tilings with C == 0
        good = {ts for ts in t3_list if plug_at4(ts, 2) == 0}
        assert good, f"No C=0 completion for dist<=2 mask {A}"
        vis = set(good)
        dq = deque(good)
        t3_set = set(t3_list)
        while dq:
            u = dq.popleft()
            for v in flip_nbrs(u):
                if v in t3_set and v not in vis:
                    vis.add(v)
                    dq.append(v)
        assert len(vis) == len(t3_set), f"3-floor reduction failed for mask {A}"

    # Step (ii): Every 4-floor completion A->B->C->D->0 with dist(B)==3 flips inside those 4 floors
    # to reach B' with dist(B')<=2 (reducing to Step (i)) or D'==0 directly.
    dist3 = {A for A, d in dist4.items() if d == 3}
    pre_dist3 = [A for A in states4 if any(B in dist3 for B, _ in opts4[A])]
    n_bad_starts = 0
    for A in pre_dist3:
        for B, s0 in opts4[A]:
            if B not in dist3:
                continue
            for C, s1 in opts4[B]:
                for D, s2 in opts4[C]:
                    for E, s3 in opts4[D]:
                        if E == 0:
                            n_bad_starts += 1
                            ts0 = frozenset(
                                [(d, (x, y, 0)) for d, x, y in s0]
                                + [(d, (x, y, 1)) for d, x, y in s1]
                                + [(d, (x, y, 2)) for d, x, y in s2]
                                + [(d, (x, y, 3)) for d, x, y in s3]
                            )
                            vis = {ts0}
                            st = [ts0]
                            found = False
                            while st:
                                u = st.pop()
                                if plug_at4(u, 1) not in dist3 or plug_at4(u, 3) == 0:
                                    found = True
                                    break
                                for v in flip_nbrs(u):
                                    if v not in vis:
                                        vis.add(v)
                                        st.append(v)
                            assert found, f"4-floor escape failed for A={A}"
    print(f"  [PASS] Self-contained 4-floor inductive proof for ALL 4x4xN (70 plugs, {n_bad_starts} dist-3 cases, {time.time()-t0:.2f}s)")

    # 3c. Build exact free transfer matrices (4x4, 4x6, 6x6 with D4 symmetry) + integer CW bounds
    def build_free_tm(W, H, use_d4=False):
        t0 = time.time()
        n = W * H
        full = (1 << n) - 1
        SQ = [0] * n
        DX = [0] * n
        DY = [0] * n
        for i in range(n):
            x, y = i % W, i // W
            if x < W - 1 and y < H - 1:
                SQ[i] = (1 << i) | (1 << (i + 1)) | (1 << (i + W)) | (1 << (i + W + 1))
            if x < W - 1:
                DX[i] = (1 << i) | (1 << (i + 1))
            if y < H - 1:
                DY[i] = (1 << i) | (1 << (i + W))
        if use_d4:
            perms = []
            for fx in (0, 1):
                for fy in (0, 1):
                    for tr in (0, 1):
                        p = []
                        for i in range(n):
                            x, y = i % W, i // W
                            if fx:
                                x = W - 1 - x
                            if fy:
                                y = H - 1 - y
                            if tr:
                                x, y = y, x
                            p.append(y * W + x)
                        perms.append(tuple(p))
            tabs = []
            for p in perms:
                t = []
                for ch in range(n // 6):
                    arr = [0] * 64
                    base = ch * 6
                    for val in range(64):
                        o = 0
                        for b in range(6):
                            if (val >> b) & 1:
                                o |= 1 << p[base + b]
                        arr[val] = o
                    t.append(arr)
                tabs.append(t)

            def canon(m):
                c0 = m & 63
                c1 = (m >> 6) & 63
                c2 = (m >> 12) & 63
                c3 = (m >> 18) & 63
                c4 = (m >> 24) & 63
                c5 = (m >> 30) & 63
                best = m
                for t in tabs:
                    nm = t[0][c0] | t[1][c1] | t[2][c2] | t[3][c3] | t[4][c4] | t[5][c5]
                    if nm < best:
                        best = nm
                return best
        else:
            canon = lambda m: m

        def layer_trans(A):
            rem = full ^ A
            raw = Counter()

            def dfs(r, B):
                if r == 0:
                    raw[B] += 1
                    return
                i = (r & -r).bit_length() - 1
                if SQ[i] and (r & SQ[i]) == SQ[i]:
                    dfs(r ^ SQ[i], B)
                if DX[i] and (r & DX[i]) == DX[i]:
                    dfs(r ^ DX[i], B | DX[i])
                if DY[i] and (r & DY[i]) == DY[i]:
                    dfs(r ^ DY[i], B | DY[i])

            dfs(rem, 0)
            if not use_d4:
                return raw
            res = Counter()
            for B, c in raw.items():
                res[canon(B)] += c
            return res

        seen = {0}
        q = [0]
        trans = {}
        while q:
            u = q.pop()
            tr = layer_trans(u)
            trans[u] = tr
            for v in tr:
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        states = sorted(seen)
        idx = {s: i for i, s in enumerate(states)}
        Nst = len(states)
        trans_list = [[(idx[v], int(mult)) for v, mult in trans[u].items()] for u in states]
        Dmax = check_strong_conn(trans_list, idx[0])
        vec = [0] * Nst
        vec[idx[0]] = 1
        Zs = {}
        for k in range(1, 9):
            nxt = [0] * Nst
            for u, edges in enumerate(trans_list):
                vu = vec[u]
                if vu:
                    for v, mult in edges:
                        nxt[v] += mult * vu
            vec = nxt
            Zs[k] = vec[idx[0]]
        M = lil_matrix((Nst, Nst), dtype=float)
        for iu, edges in enumerate(trans_list):
            for iv, mult in edges:
                M[iv, iu] = mult
        _, vl = eigs(M.tocsc().T, k=1, which="LM")
        lam_lo, lam_hi, _ = certify_left_cw(trans_list, vl[:, 0].real, power_iters=20)
        print(f"  [PASS] Free {W}x{H} ({Nst} states, D_to_0={Dmax}, {time.time()-t0:.2f}s):")
        print(f"         Z(k=2,4,6,8) = {Zs[2]}, {Zs[4]}, {Zs[6]}, {Zs[8]}")
        print(f"         CW certified lam in [{float(lam_lo):.14f}, {float(lam_hi):.14f}]")
        print(f"         log(lam_lo)/{n} = {math.log(float(lam_lo))/n:.14f}")
        return states, idx, trans, trans_list, Zs, lam_lo, lam_hi, DX, DY

    _, _, _, _, Z44, l44_lo, l44_hi, _, _ = build_free_tm(4, 4, use_d4=False)
    st46, idx46, tr46, tl46, Z46, l46_lo, l46_hi, DX46, DY46 = build_free_tm(4, 6, use_d4=False)
    _, _, _, _, Z66, l66_lo, l66_hi, _, _ = build_free_tm(6, 6, use_d4=True)

    # Exact cross-checks across orthogonal dimensions!
    assert Z44[4] == 44_913
    assert Z44[6] == Z46[4] == 14_888_469
    assert Z46[6] == Z66[4] == 102_392_031_559
    assert Z66[6] == 70_099_470_938_794_461
    assert Z66[8] == 56_234_360_532_599_536_594_335
    print("  [PASS] Exact cross-checks: Z(4,4,4)=44913, Z(4,4,6)=Z(4,6,4)=14888469, Z(4,6,6)=Z(6,6,4)=102392031559")
    print(f"         Exact Z_6 = Z(6,6,6) = {Z66[6]}")
    return (l44_lo, l66_lo), (st46, idx46, tr46, tl46, l46_lo, l46_hi, DX46, DY46)


# =============================================================================
# SECTION 4: Symmetrized Torus Upper Bounds on s, I, and s_frozen (Theorem 5B-C)
# =============================================================================

def verify_section_4():
    print("\n" + "=" * 76)
    print("SECTION 4: Symmetrized Torus Upper Bounds on s, I, and s_frozen")
    print("=" * 76)

    # 4a. Independent brute-force cross-check of Z_per(4,4,2) vs Tr(T_torus(4,4)^2)
    def brute_torus_4x4x2_perz():
        vid = {(x, y, z): z * 16 + y * 4 + x for z in range(2) for y in range(4) for x in range(4)}
        by_min = [[] for _ in range(32)]
        for z in range(2):
            for y in range(4):
                for x in range(4):
                    x1 = (x + 1) % 4
                    y1 = (y + 1) % 4
                    z1 = (z + 1) % 2
                    for vs in (
                        ((x, y, z), (x1, y, z), (x, y1, z), (x1, y1, z)),
                        ((x, y, z), (x1, y, z), (x, y, z1), (x1, y, z1)),
                        ((x, y, z), (x, y1, z), (x, y, z1), (x, y1, z1)),
                    ):
                        m = 0
                        for v in vs:
                            m |= 1 << vid[v]
                        by_min[(m & -m).bit_length() - 1].append(m)
        by_min_cnt = [Counter(lst) for lst in by_min]
        memo = {0: 1}

        def count(rem):
            if rem in memo:
                return memo[rem]
            i = (rem & -rem).bit_length() - 1
            tot = 0
            for m, mult in by_min_cnt[i].items():
                if (rem & m) == m:
                    tot += mult * count(rem ^ m)
            memo[rem] = tot
            return tot

        return count((1 << 32) - 1)

    t0 = time.time()
    z_per_bf = brute_torus_4x4x2_perz()
    # Compute exact Tr(T_sym^2) directly from d(A) and S(A, B) on T_4 x T_4
    n16 = 16
    full16 = (1 << 16) - 1
    SQ16 = [[] for _ in range(16)]
    DM16 = [[] for _ in range(16)]
    sq_set16 = set()
    dm_set16 = set()
    for x in range(4):
        for y in range(4):
            x1 = (x + 1) % 4
            y1 = (y + 1) % 4
            sq_set16.add((1 << (y * 4 + x)) | (1 << (y * 4 + x1)) | (1 << (y1 * 4 + x)) | (1 << (y1 * 4 + x1)))
            dm_set16.add((1 << (y * 4 + x)) | (1 << (y * 4 + x1)))
            dm_set16.add((1 << (y * 4 + x)) | (1 << (y1 * 4 + x)))
    for sq in sq_set16:
        SQ16[(sq & -sq).bit_length() - 1].append(sq)
    for dm in dm_set16:
        DM16[(dm & -dm).bit_length() - 1].append(dm)
    dom_cnt = [0] * (1 << 16)
    dom_cnt[0] = 1
    for m in range(1, 1 << 16):
        if m.bit_count() & 1:
            continue
        i = (m & -m).bit_length() - 1
        dom_cnt[m] = sum(dom_cnt[m ^ dm] for dm in DM16[i] if (m & dm) == dm)
    sq_cnt = [0] * (1 << 16)
    sq_cnt[0] = 1
    for m in range(1, 1 << 16):
        if m.bit_count() & 3:
            continue
        i = (m & -m).bit_length() - 1
        sq_cnt[m] = sum(sq_cnt[m ^ sq] for sq in SQ16[i] if (m & sq) == sq)
    tr2 = 0
    for R in range(1 << 16):
        sR = sq_cnt[R]
        if not sR:
            continue
        comp = full16 ^ R
        sub = comp
        while True:
            A = sub
            B = comp ^ sub
            if dom_cnt[A] and dom_cnt[B]:
                tr2 += dom_cnt[A] * dom_cnt[B] * sR * sR
            if sub == 0:
                break
            sub = (sub - 1) & comp
    assert z_per_bf == tr2 == 111_376
    print(f"  [PASS] Brute-force cross-check Z_per(T_4xT_4xT_2) = Tr(T_sym^2) = {tr2} ({time.time()-t0:.2f}s)")

    # 4b. Torus T_W x T_H (0-reachable component) exact integer CW bounds
    def build_torus_tm(W, H):
        t0 = time.time()
        n = W * H
        full = (1 << n) - 1
        SQ = [[] for _ in range(n)]
        DM = [[] for _ in range(n)]
        sq_set = set()
        dm_set = set()
        for x in range(W):
            for y in range(H):
                x1 = (x + 1) % W
                y1 = (y + 1) % H
                sq_set.add((1 << (y * W + x)) | (1 << (y * W + x1)) | (1 << (y1 * W + x)) | (1 << (y1 * W + x1)))
                dm_set.add((1 << (y * W + x)) | (1 << (y * W + x1)))
                dm_set.add((1 << (y * W + x)) | (1 << (y1 * W + x)))
        for sq in sq_set:
            SQ[(sq & -sq).bit_length() - 1].append(sq)
        for dm in dm_set:
            DM[(dm & -dm).bit_length() - 1].append(dm)
        perms = []
        for dx in range(W):
            for dy in range(H):
                for fx in (1, -1):
                    for fy in (1, -1):
                        perms.append(tuple(((fy * y + dy) % H) * W + ((fx * x + dx) % W) for y in range(H) for x in range(W)))
                        if W == H:
                            perms.append(tuple(((fy * x + dy) % H) * W + ((fx * y + dx) % W) for y in range(H) for x in range(W)))
        perms = sorted(set(perms))
        nch = (n + 5) // 6
        tabs = []
        for p in perms:
            t = []
            for ch in range(nch):
                arr = [0] * 64
                base = ch * 6
                for val in range(64):
                    o = 0
                    for b in range(min(6, n - base)):
                        if (val >> b) & 1:
                            o |= 1 << p[base + b]
                    arr[val] = o
                t.append(arr)
            tabs.append(t)
        if nch == 3:
            def canon(m):
                c0, c1, c2 = m & 63, (m >> 6) & 63, (m >> 12) & 63
                best = m
                for t in tabs:
                    nm = t[0][c0] | t[1][c1] | t[2][c2]
                    if nm < best:
                        best = nm
                return best
        elif nch == 4:
            def canon(m):
                c0, c1, c2, c3 = m & 63, (m >> 6) & 63, (m >> 12) & 63, (m >> 18) & 63
                best = m
                for t in tabs:
                    nm = t[0][c0] | t[1][c1] | t[2][c2] | t[3][c3]
                    if nm < best:
                        best = nm
                return best
        else:
            def canon(m):
                c0, c1, c2 = m & 63, (m >> 6) & 63, (m >> 12) & 63
                c3, c4, c5 = (m >> 18) & 63, (m >> 24) & 63, (m >> 30) & 63
                best = m
                for t in tabs:
                    nm = t[0][c0] | t[1][c1] | t[2][c2] | t[3][c3] | t[4][c4] | t[5][c5]
                    if nm < best:
                        best = nm
                return best

        def layer_trans(A):
            rem = full ^ A
            raw = Counter()

            def dfs(r, B):
                if r == 0:
                    raw[B] += 1
                    return
                i = (r & -r).bit_length() - 1
                for sq in SQ[i]:
                    if (r & sq) == sq:
                        dfs(r ^ sq, B)
                for dm in DM[i]:
                    if (r & dm) == dm:
                        dfs(r ^ dm, B | dm)

            dfs(rem, 0)
            res = Counter()
            for B, c in raw.items():
                res[canon(B)] += c
            return res

        seen = {0}
        q = [0]
        trans = {}
        while q:
            u = q.pop()
            tr = layer_trans(u)
            trans[u] = tr
            for v in tr:
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        states = sorted(seen)
        idx = {s: i for i, s in enumerate(states)}
        Nst = len(states)
        trans_list = [[(idx[v], int(mult)) for v, mult in trans[u].items()] for u in states]
        M = lil_matrix((Nst, Nst), dtype=float)
        for iu, edges in enumerate(trans_list):
            for iv, mult in edges:
                M[iv, iu] = mult
        _, vl = eigs(M.tocsc().T, k=1, which="LM")
        lam_lo, lam_hi, _ = certify_left_cw(trans_list, vl[:, 0].real, power_iters=20)
        print(f"  [PASS] Torus T_{W}xT_{H} ({Nst} orbits, {time.time()-t0:.2f}s): CW lam in [{float(lam_lo):.14f}, {float(lam_hi):.14f}] -> s <= {math.log(float(lam_hi))/n:.14f}")
        return lam_lo, lam_hi

    build_torus_tm(4, 4)
    build_torus_tm(4, 6)
    _, t66_hi = build_torus_tm(6, 6)

    # 4c. Torus T_W x T_H no-z-flips + brute-force cross-check on T_4 x T_4 x [0,2]
    def build_torus_noz(W, H):
        t0 = time.time()
        n = W * H
        full = (1 << n) - 1
        SQ = [[] for _ in range(n)]
        DM = [[] for _ in range(n)]
        sq_list = []
        dm_set = set()
        for x in range(W):
            for y in range(H):
                x1 = (x + 1) % W
                y1 = (y + 1) % H
                sq = (1 << (y * W + x)) | (1 << (y * W + x1)) | (1 << (y1 * W + x)) | (1 << (y1 * W + x1))
                sq_list.append(sq)
                dm_set.add((1 << (y * W + x)) | (1 << (y * W + x1)))
                dm_set.add((1 << (y * W + x)) | (1 << (y1 * W + x)))
        sq_id = {sq: k for k, sq in enumerate(sq_list)}
        for sq in sq_list:
            SQ[(sq & -sq).bit_length() - 1].append(sq)
        for dm in dm_set:
            DM[(dm & -dm).bit_length() - 1].append(dm)
        perms = []
        for dx in range(W):
            for dy in range(H):
                for fx in (1, -1):
                    for fy in (1, -1):
                        perms.append(tuple(((fy * y + dy) % H) * W + ((fx * x + dx) % W) for y in range(H) for x in range(W)))
                        if W == H:
                            perms.append(tuple(((fy * x + dy) % H) * W + ((fx * y + dx) % W) for y in range(H) for x in range(W)))
        perms = sorted(set(perms))
        sq_perms = []
        for p in perms:
            sp = []
            for sq in sq_list:
                nsq = 0
                for b in range(n):
                    if (sq >> b) & 1:
                        nsq |= 1 << p[b]
                sp.append(sq_id[nsq])
            sq_perms.append(tuple(sp))
        nch = (n + 5) // 6
        a_tabs = []
        h_tabs = []
        for p, sp in zip(perms, sq_perms):
            at = []
            ht = []
            for ch in range(nch):
                aa = [0] * 64
                ha = [0] * 64
                base = ch * 6
                for val in range(64):
                    oa = oh = 0
                    for b in range(min(6, n - base)):
                        if (val >> b) & 1:
                            oa |= 1 << p[base + b]
                            oh |= 1 << sp[base + b]
                    aa[val] = oa
                    ha[val] = oh
                at.append(aa)
                ht.append(ha)
            a_tabs.append(at)
            h_tabs.append(ht)
        if nch == 3:
            def canon_pair(A, Hm):
                bestA, bestH = A, Hm
                a0, a1, a2 = A & 63, (A >> 6) & 63, (A >> 12) & 63
                h0, h1, h2 = Hm & 63, (Hm >> 6) & 63, (Hm >> 12) & 63
                for at, ht in zip(a_tabs, h_tabs):
                    na = at[0][a0] | at[1][a1] | at[2][a2]
                    if na < bestA:
                        bestA = na
                        bestH = ht[0][h0] | ht[1][h1] | ht[2][h2]
                    elif na == bestA:
                        nh = ht[0][h0] | ht[1][h1] | ht[2][h2]
                        if nh < bestH:
                            bestH = nh
                return (bestA, bestH)
        else:
            def canon_pair(A, Hm):
                bestA, bestH = A, Hm
                a0, a1, a2, a3 = A & 63, (A >> 6) & 63, (A >> 12) & 63, (A >> 18) & 63
                h0, h1, h2, h3 = Hm & 63, (Hm >> 6) & 63, (Hm >> 12) & 63, (Hm >> 18) & 63
                for at, ht in zip(a_tabs, h_tabs):
                    na = at[0][a0] | at[1][a1] | at[2][a2] | at[3][a3]
                    if na < bestA:
                        bestA = na
                        bestH = ht[0][h0] | ht[1][h1] | ht[2][h2] | ht[3][h3]
                    elif na == bestA:
                        nh = ht[0][h0] | ht[1][h1] | ht[2][h2] | ht[3][h3]
                        if nh < bestH:
                            bestH = nh
                return (bestA, bestH)

        def transitions(state):
            A, Hprev = state
            rem = full ^ A
            raw = Counter()

            def dfs(r, B, Hcur):
                if r == 0:
                    raw[(B, Hcur)] += 1
                    return
                i = (r & -r).bit_length() - 1
                for sq in SQ[i]:
                    if (r & sq) == sq:
                        sid = sq_id[sq]
                        if not ((Hprev >> sid) & 1):
                            dfs(r ^ sq, B, Hcur | (1 << sid))
                for dm in DM[i]:
                    if (r & dm) == dm:
                        dfs(r ^ dm, B | dm, Hcur)

            dfs(rem, 0, 0)
            res = Counter()
            for st, cnt in raw.items():
                res[canon_pair(*st)] += cnt
            return res

        start = (0, 0)
        seen = {start}
        q = [start]
        trans = {}
        while q:
            u = q.pop()
            tr = transitions(u)
            trans[u] = tr
            for v in tr:
                if v not in seen:
                    seen.add(v)
                    q.append(v)
        states = sorted(seen)
        idx = {s: i for i, s in enumerate(states)}
        Nst = len(states)
        trans_list = [[(idx[v], int(mult)) for v, mult in trans[u].items()] for u in states]
        vec = [0] * Nst
        vec[idx[start]] = 1
        for _ in range(2):
            nxt = [0] * Nst
            for u, edges in enumerate(trans_list):
                vu = vec[u]
                if vu:
                    for v, mult in edges:
                        nxt[v] += mult * vu
            vec = nxt
        f_z2 = sum(vec[i] for i, st in enumerate(states) if st[0] == 0)
        M = lil_matrix((Nst, Nst), dtype=float)
        for iu, edges in enumerate(trans_list):
            for iv, mult in edges:
                M[iv, iu] = mult
        _, vl = eigs(M.tocsc().T, k=1, which="LM")
        lam_lo, lam_hi, _ = certify_left_cw(trans_list, vl[:, 0].real, power_iters=20)
        print(f"  [PASS] Torus T_{W}xT_{H} no-z-flips ({Nst} states, F^(z)(2)={f_z2}, {time.time()-t0:.2f}s):")
        print(f"         CW lam in [{float(lam_lo):.14f}, {float(lam_hi):.14f}] -> s_frozen <= {math.log(float(lam_hi))/n:.14f}")
        return f_z2, lam_lo, lam_hi

    fz2_44, _, _ = build_torus_noz(4, 4)

    # Brute-force cross-check of F^(z)(T_4 x T_4 x [0,2])
    vid = {(x, y, z): z * 16 + y * 4 + x for z in range(2) for y in range(4) for x in range(4)}
    slabs_bf = []
    for z in range(2):
        for y in range(4):
            for x in range(4):
                x1, y1 = (x + 1) % 4, (y + 1) % 4
                m = (1 << vid[(x, y, z)]) | (1 << vid[(x1, y, z)]) | (1 << vid[(x, y1, z)]) | (1 << vid[(x1, y1, z)])
                slabs_bf.append((m, True, z, y * 4 + x))
    for y in range(4):
        for x in range(4):
            x1, y1 = (x + 1) % 4, (y + 1) % 4
            slabs_bf.append(((1 << vid[(x, y, 0)]) | (1 << vid[(x1, y, 0)]) | (1 << vid[(x, y, 1)]) | (1 << vid[(x1, y, 1)]), False, 0, -1))
            slabs_bf.append(((1 << vid[(x, y, 0)]) | (1 << vid[(x, y1, 0)]) | (1 << vid[(x, y, 1)]) | (1 << vid[(x, y1, 1)]), False, 0, -1))
    by_min_bf = [[] for _ in range(32)]
    for item in slabs_bf:
        by_min_bf[(item[0] & -item[0]).bit_length() - 1].append(item)
    memo_bf = {}

    def dfs_bf_noz(rem, z0_sqs):
        if rem == 0:
            return 1
        key = (rem, z0_sqs)
        if key in memo_bf:
            return memo_bf[key]
        b = (rem & -rem).bit_length() - 1
        tot = 0
        for m, isz, z, xy in by_min_bf[b]:
            if (rem & m) == m:
                if isz and z == 1 and ((z0_sqs >> xy) & 1):
                    continue
                nz = z0_sqs | ((1 << xy) if (isz and z == 0) else 0)
                tot += dfs_bf_noz(rem ^ m, nz)
        memo_bf[key] = tot
        return tot

    bf_fz2 = dfs_bf_noz((1 << 32) - 1, 0)
    assert bf_fz2 == fz2_44 == 548
    print(f"  [PASS] Brute-force cross-check F^(z)(T_4xT_4x[0,2]) = {bf_fz2} EXACT MATCH")

    _, _, fr46_hi = build_torus_noz(4, 6)
    return t66_hi, fr46_hi


# =============================================================================
# SECTION 5: Exact Certified Positive Lower Bound on I_{4,6} & Non-Degeneracy
# =============================================================================

def verify_section_5(K_wall46, data46):
    print("\n" + "=" * 76)
    print("SECTION 5: Certified Renewal Decay Rate I_{4,6} > 0 on 4x6xN Cylinder")
    print("=" * 76)
    t0 = time.time()
    states, idx, trans, trans_M, lam_lo, lam_hi, DX, DY = data46
    Nst = len(states)
    full = (1 << 24) - 1

    m_23 = 0
    m_34 = 0
    for s in K_wall46:
        for x, y, z in slab_voxels(*s):
            if s[1][2] == 2 and z == 2:
                m_23 |= 1 << (y * 4 + x)
            if s[1][2] == 3 and z == 3:
                m_34 |= 1 << (y * 4 + x)
    assert (m_23 | m_34) == full and (m_23 & m_34) == 0

    def count_doms(mask):
        if mask == 0:
            return 1
        i = (mask & -mask).bit_length() - 1
        tot = 0
        if DX[i] and (mask & DX[i]) == DX[i]:
            tot += count_doms(mask ^ DX[i])
        if DY[i] and (mask & DY[i]) == DY[i]:
            tot += count_doms(mask ^ DY[i])
        return tot

    d23 = count_doms(m_23)
    d34 = count_doms(m_34)
    assert d23 == 11 and d34 == 1
    i23, i34, i23_s = idx[m_23], idx[m_34], Nst

    # Stationary density p_K (informational)
    M = lil_matrix((Nst, Nst), dtype=float)
    for iu, edges in enumerate(trans_M):
        for iv, mult in edges:
            M[iv, iu] = mult
    M_csc = M.tocsc()
    _, vr = eigs(M_csc, k=1, which="LM")
    _, vl = eigs(M_csc.T, k=1, which="LM")
    vr = np.abs(vr[:, 0].real)
    vl = np.abs(vl[:, 0].real)
    p_K = (vl[i34] * vr[i23]) / (d23 * float(lam_lo) * np.dot(vl, vr))

    # Build exact 1005-state M_av avoiding K_wall46
    trans_av = [[] for _ in range(Nst + 1)]
    for u in states:
        iu = idx[u]
        for v, mult in trans[u].items():
            iv = idx[v]
            if v == m_23:
                assert mult % d23 == 0
                w_one = mult // d23
                trans_av[iu].append((i23_s, w_one))
                trans_av[iu].append((i23, mult - w_one))
            else:
                trans_av[iu].append((iv, int(mult)))
    for v, mult in trans[m_23].items():
        iv = idx[v]
        if v == m_34:
            if mult - 1 > 0:
                trans_av[i23_s].append((iv, int(mult - 1)))
        elif v == m_23:
            w_one = mult // d23
            trans_av[i23_s].append((i23_s, w_one))
            trans_av[i23_s].append((i23, mult - w_one))
        else:
            trans_av[i23_s].append((iv, int(mult)))

    M_av = lil_matrix((Nst + 1, Nst + 1), dtype=float)
    for iu, edges in enumerate(trans_av):
        for iv, mult in edges:
            M_av[iv, iu] = mult
    _, vr_av = eigs(M_av.tocsc(), k=1, which="LM")
    av_lo, av_hi, u_int = certify_right_cw(trans_av, vr_av[:, 0].real, power_iters=25)
    assert av_hi < lam_lo, "Spectral gap not certified!"

    # Exact integer excursion counts Z_ex(1..D) and exact Fraction tail bound on F_2(x^2)
    D = 30
    vec = [0] * (Nst + 1)
    vec[i34] = 1
    Z_ex = [0] * (D + 1)
    for k in range(D):
        Z_ex[k + 1] = vec[i23_s]
        nxt = [0] * (Nst + 1)
        for col, edges in enumerate(trans_av):
            vc = vec[col]
            if vc:
                for row, mult in edges:
                    nxt[row] += mult * vc
        vec = nxt

    assert Z_ex[2] == 1 and Z_ex[4] == 33 and Z_ex[7] == 17_197
    assert math.gcd(2, 7) == 1  # Aperiodicity witness

    B = max(Fraction(vec[j], u_int[j]) for j in range(Nst + 1))
    C_eff = B * u_int[i23_s] / (av_hi ** D)
    eps = Fraction(1, 10**14)
    x = (1 - eps) / av_hi
    assert x * lam_lo > 1
    head = sum((Fraction(Z_ex[d]) * (x ** d)) ** 2 for d in range(1, D + 1))
    r = x * av_hi
    tail = (C_eff * x) ** 2 * (r ** (2 * D)) / (1 - r * r)
    f2_ub = head + tail
    assert f2_ub < 1, f"F_2(x^2) bound failed: {float(f2_ub)}"
    I46_lo = 2.0 * math.log(float(x * lam_lo))
    # Also verify exact rational lower bound x * lam_lo > 1 + 8.8382e-10 (no float log error)
    assert x * lam_lo > Fraction(10**15 + 883820, 10**15)

    # Explicit non-degeneracy witness for sigma_{4,6}^2 > 0:
    # Delta=2 has Z_ex(2)=1 -> |C|=1 (log|C|/2 = 0);
    # Delta=4 has a valid K-avoiding excursion containing a flippable 2x2x2 cube -> |C|>=3 (log|C|/4 > 0).
    # Verify explicitly on domain D_4 (z in {4,5,6} minus top of lower K at z=4 and bottom of upper K at z=6):
    # Wait: lower K covers m_34 at z=4 (8 cells), upper K covers m_23 at z=6 (16 cells),
    # z=5 is completely free (24 cells)! Check directly whether D_4 admits a flippable 2x2x2 cube!
    D4_vox = (
        {(x, y, 4) for x in range(4) for y in range(6) if not ((m_34 >> (y * 4 + x)) & 1)}
        | {(x, y, 5) for x in range(4) for y in range(6)}
        | {(x, y, 6) for x in range(4) for y in range(6) if not ((m_23 >> (y * 4 + x)) & 1)}
    )
    # Enumerate all 33 tilings of D4_vox and count flip components
    vid4 = {v: i for i, v in enumerate(sorted(D4_vox))}
    slabs4 = []
    for d in range(3):
        for x in range(4 - (d != 0)):
            for y in range(6 - (d != 1)):
                for z in range(4, 7 - (d != 2)):
                    vs = set(slab_voxels(d, (x, y, z)))
                    if vs <= D4_vox:
                        slabs4.append((d, (x, y, z)))
    sm4 = []
    by_min4 = [[] for _ in range(len(D4_vox))]
    for i, s in enumerate(slabs4):
        m = 0
        for v in slab_voxels(*s):
            m |= 1 << vid4[v]
        sm4.append(m)
        by_min4[(m & -m).bit_length() - 1].append(i)
    tils4 = []

    def dfs4(rem, cur):
        if rem == 0:
            tils4.append(frozenset(slabs4[i] for i in cur))
            return
        b = (rem & -rem).bit_length() - 1
        for i in by_min4[b]:
            if (rem & sm4[i]) == sm4[i]:
                dfs4(rem ^ sm4[i], cur + [i])

    dfs4((1 << len(D4_vox)) - 1, [])
    K_mid = {(d, (x, y, z + 2)) for d, (x, y, z) in K_wall46}
    avoid4 = [T for T in tils4 if not (K_mid <= T)]
    assert len(tils4) == 34 and len(avoid4) == 33 == Z_ex[4]
    has_flip_in_D4 = any(
        any(
            (d, (p[0] + (d == 0), p[1] + (d == 1), p[2] + (d == 2))) in T
            for d, p in T
        )
        for T in avoid4
    )
    assert has_flip_in_D4, "Expected a flippable cube in K-avoiding D_4!"

    print(f"  [PASS] 4x6 M (1004 states):    CW lam in [{float(lam_lo):.15f}, {float(lam_hi):.15f}]")
    print(f"  [PASS] 4x6 M_av (1005 states): CW lam in [{float(av_lo):.15f}, {float(av_hi):.15f}]")
    print(f"  [PASS] Exact spectral gap:     lam_lo - av_hi = {float(lam_lo - av_hi):.12e} > 0 (p_K ~ {p_K:.6e})")
    print(f"  [PASS] Exact Z_ex(1..10):      {Z_ex[1:11]}")
    print(f"  [PASS] Exact Fraction bound:   F_2(x^2) <= {float(f2_ub):.6e} < 1 at x=(1-10^-14)/av_hi")
    print(f"  [PASS] CERTIFIED LOWER BOUND:  I_{{4,6}} >= {I46_lo:.12e} > 0 ({time.time()-t0:.2f}s)")
    print("  [PASS] Non-degeneracy witness: Delta=2 has |C|=1 (Z_ex=1), Delta=4 has Z_ex=33 with flippable cube (|C|>=3) -> sigma_{4,6}^2 > 0")
    return I46_lo


# =============================================================================
# Main driver
# =============================================================================

if __name__ == "__main__":
    verify_section_1()
    K_wall46 = verify_section_2()
    (l44_lo, l66_lo), data46 = verify_section_3()
    t66_hi, fr46_hi = verify_section_4()
    I46_lo = verify_section_5(K_wall46, data46)

    m_lo = math.log(float(l44_lo)) / 16.0
    s_lo = math.log(float(l66_lo)) / 36.0
    s_hi = math.log(float(t66_hi)) / 36.0
    I_hi = 2.0 * (s_hi - m_lo)
    sfr_hi = math.log(float(fr46_hi)) / 24.0

    # Strict rational-to-decimal safety checks (conservative rounding)
    assert m_lo > 0.186084143616
    assert s_lo > 0.191429757317
    assert s_hi < 0.218263902659
    assert I_hi < 0.064359518084
    assert sfr_hi < 0.207732671551
    assert I46_lo > 1.76764e-9

    print("\n" + "=" * 76)
    print("ALL VERIFICATIONS PASSED — SUMMARY OF CERTIFIED BOUNDS")
    print("=" * 76)
    print(f"  Cube B_N = [0,N]^3:")
    print(f"    Z_4 (exact)        = 44,913  (1 flip component)")
    print(f"    Z_6 (exact)        = 70,099,470,938,794,461")
    print(f"    m (largest comp)  >= {m_lo:.12f}  (prior #12026: 0.1673825401)")
    print(f"    s (total entropy) >= {s_lo:.12f}  (prior #12026: 0.1673825401)")
    print(f"    s (total entropy) <= {s_hi:.12f}  (prior #12026: 0.2734061868)")
    print(f"    I (collision rate)<= {I_hi:.12f}  (prior #12026: 0.2120472934 -> {0.2120472934/I_hi:.2f}x tighter)")
    print(f"    s_frozen (no-flip)<= {sfr_hi:.12f}  (strictly below full s upper bound)")
    print(f"  Cylinder 4x6xN:")
    print(f"    I_{{4,6}}           >= {I46_lo:.12e} > 0  (and s_{{4,6}}-m_{{4,6}} >= {I46_lo/48:.6e}/voxel)")
    print(f"  Total wall time      = {time.time() - T_START:.2f}s")
