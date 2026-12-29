#!/usr/bin/env python3
"""
Verification script for PC-001539:
Extending macroscopic-loop and Gibbs-measure theorems for the hexagonal loop O(1)
model / triangular-lattice antiferromagnetic Ising model from x in (1, sqrt(3)]
strictly to x in (1, x_*), where x_* = sqrt(((3 - t_*)(1 + t_*)) / (3 (1 - t_*)^2))
approx 1.813630896864 and t_* = 1 / sqrt(3 + 2 sqrt(3)) approx 0.393319893190.

Uses only the Python standard library, numpy, and scipy. No network access.
"""

from collections import deque
import itertools
import math
import sys
import numpy as np
from scipy import linalg as sp_linalg


OMEGA = np.exp(1j * np.pi / 3.0)
TRI_NBRS = ((1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1))


def tri_dist(u, v=(0, 0)):
    di = u[0] - v[0]
    dj = u[1] - v[1]
    return max(abs(di), abs(dj), abs(di + dj))


def tri_pos(v):
    return v[0] + v[1] * OMEGA


def tri_ball(r):
    return {
        (i, j)
        for i in range(-r, r + 1)
        for j in range(-r, r + 1)
        if tri_dist((i, j)) <= r
    }


def turning_angle(z1, z2):
    return float(np.angle(z2 / z1))


def seg_cross_interior(p1, p2, q1, q2):
    """Return True iff closed segments [p1, p2] and [q1, q2] intersect strictly inside both."""
    def cross(a, b):
        return a.real * b.imag - a.imag * b.real

    d1 = p2 - p1
    d2 = q2 - q1
    denom = cross(d1, d2)
    if abs(denom) < 1e-12:
        return False
    t = cross(q1 - p1, d2) / denom
    u = cross(q1 - p1, d1) / denom
    return (1e-10 < t < 1.0 - 1e-10) and (1e-10 < u < 1.0 - 1e-10)


def graph_dist(verts, edges, u, v):
    adj = {x: [] for x in verts}
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    dq = deque([(u, 0)])
    seen = {u}
    while dq:
        x, d = dq.popleft()
        if x == v:
            return d
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                dq.append((y, d + 1))
    return None


def check_1_algebraic_constants():
    print("[Check 1] Exact algebraic constants and strict improvement over x = sqrt(3)")
    t_star = 1.0 / math.sqrt(3.0 + 2.0 * math.sqrt(3.0))
    t_star_alt = math.sqrt(2.0 / math.sqrt(3.0) - 1.0)
    assert abs(t_star - t_star_alt) < 1e-15

    z_star = 2.0 * t_star / (1.0 - t_star)
    z_star_alt = (math.sqrt(3.0 + 2.0 * math.sqrt(3.0)) + 1.0) / (1.0 + math.sqrt(3.0))
    assert abs(z_star - z_star_alt) < 1e-15

    x_star = math.sqrt(((3.0 - t_star) * (1.0 + t_star)) / (3.0 * (1.0 - t_star) ** 2))
    x_star_alt = math.sqrt(((z_star + 2.0) ** 2 - 1.0) / 3.0)
    assert abs(x_star - x_star_alt) < 1e-15

    # Inverse relations at x_*
    z_from_x = math.sqrt(3.0 * x_star ** 2 + 1.0) - 2.0
    t_from_x = 1.0 - 2.0 / math.sqrt(3.0 * x_star ** 2 + 1.0)
    assert abs(z_from_x - z_star) < 1e-14
    assert abs(t_from_x - t_star) < 1e-14
    assert abs((1.0 + z_star) * (3.0 + z_star) / 3.0 - x_star ** 2) < 1e-14

    beta_star = math.log(x_star)
    beta_cghp = 0.5 * math.log(3.0)
    k_af_star = 0.5 * beta_star
    k_af_cghp = 0.25 * math.log(3.0)
    assert x_star > math.sqrt(3.0) + 0.0815
    assert beta_star > beta_cghp + 0.0460

    # Apex-leaf Kac-Ward factorization identities
    alpha = (2.0 * math.sqrt(3.0) - 3.0) ** 0.25
    assert abs(t_star * alpha ** 2 - (2.0 - math.sqrt(3.0))) < 1e-15
    assert abs(t_star * alpha ** 2 - math.tan(math.pi / 12.0)) < 1e-15
    assert abs(t_star / (alpha ** 2) - (1.0 / math.sqrt(3.0))) < 1e-15
    assert abs(t_star / (alpha ** 2) - math.tan(math.pi / 6.0)) < 1e-15

    for a in range(4):
        b = 3 - a
        angle_sum = 2 * a * math.atan(t_star * alpha ** 2) + b * math.atan(t_star / (alpha ** 2))
        assert abs(angle_sum - math.pi / 2.0) < 1e-15
        g_a = 2 * a * (2.0 - math.sqrt(3.0)) + b / math.sqrt(3.0)
        assert g_a <= math.sqrt(3.0) + 1e-15
    assert abs(3.0 / math.sqrt(3.0) - math.sqrt(3.0)) < 1e-15

    print(f"  t_*    = {t_star:.12f}")
    print(f"  z_*    = {z_star:.12f}")
    print(f"  x_*    = {x_star:.12f}  (CGHP25: sqrt(3) = {math.sqrt(3.0):.12f}, gain = +{x_star - math.sqrt(3.0):.12f})")
    print(f"  beta_* = {beta_star:.12f}  (CGHP25: 0.5*ln(3) = {beta_cghp:.12f}, gain = +{(beta_star/beta_cghp - 1)*100:.2f}%)")
    print(f"  K_AF,* = {k_af_star:.12f}  (CGHP25: 0.25*ln(3) = {k_af_cghp:.12f})")
    print("  PASS")
    return t_star, z_star, x_star, alpha


def check_2_thinned_triangle_edwards_sokal():
    print("[Check 2] Thinned-Triangle Edwards-Sokal identity, FK-Ising marginal, FKG, and XOR")
    # Part 2A: Single upward triangle identity for all 2^3 spin configs
    for x in (1.2, math.sqrt(3.0), 1.75, 1.80, 1.81):
        z = math.sqrt(3.0 * x * x + 1.0) - 2.0
        for s0, s1, s2 in itertools.product((-1, 1), repeat=3):
            edges = ((s0, s1), (s1, s2), (s2, s0))
            n_neq = sum(1 for a, b in edges if a != b)
            lhs = x ** n_neq
            rhs = 0.0
            for del_idx in range(3):
                prod = 1.0
                for idx, (a, b) in enumerate(edges):
                    if idx != del_idx:
                        prod *= (1.0 + z * (1.0 if a != b else 0.0))
                rhs += prod / 3.0
            assert abs(lhs - rhs) < 1e-14

    # Part 2B: Full exhaustive joint distribution on a 3-vertex interior domain S
    # S = {(0,0), (1,0), (0,1)} (one upward triangle); touching upward triangles = 6
    S = [(0, 0), (1, 0), (0, 1)]
    S_set = set(S)
    up_tris = []
    for i in range(-2, 3):
        for j in range(-2, 3):
            tri = ((i, j), (i + 1, j), (i, j + 1))
            if any(v in S_set for v in tri):
                up_tris.append(tri)
    assert len(up_tris) == 7
    all_verts = sorted({v for tri in up_tris for v in tri})
    ext_verts = [v for v in all_verts if v not in S_set]

    # Non-trivial boundary spin configuration tau on V_ext
    tau = {v: (1 if (v[0] + 2 * v[1]) % 2 == 0 else -1) for v in ext_verts}

    x = 1.80
    z = math.sqrt(3.0 * x * x + 1.0) - 2.0

    # Exact AF Ising weights on S with boundary tau (including constant ext-ext factors of up_tris)
    ising_wt = {}
    for bits in itertools.product((-1, 1), repeat=len(S)):
        sigma = dict(tau)
        for v, val in zip(S, bits):
            sigma[v] = val
        wt = 1.0
        for tri in up_tris:
            for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
                if sigma[a] != sigma[b]:
                    wt *= x
        ising_wt[bits] = wt
    Z_tilde = sum(ising_wt.values())
    ising_prob = {bits: w / Z_tilde for bits, w in ising_wt.items()}

    # Exhaustively sum over all 3^7 = 2187 thinnings d for the sigma marginal,
    # and exhaustively enumerate all 2^14 = 16384 edge configs eta on 49 representative thinnings
    # to check: (1) P(sigma) == Ising(sigma); (2) P(eta | d) == phi^1_{G(d), z}(eta | Bip_tau);
    # (3) FKG domination on decreasing event A_dec = {(0,0) disconnected from V_ext in eta};
    # (4) XOR invariance for flipping S inside an eta-free cut.
    sigma_marg = {bits: 0.0 for bits in ising_wt}
    max_cond_err = 0.0
    max_xor_err = 0.0
    min_fkg_diff = float("inf")

    all_sigma_bits = list(itertools.product((-1, 1), repeat=len(S)))
    sigma_dicts = []
    for bits in all_sigma_bits:
        sd = dict(tau)
        for v, val in zip(S, bits):
            sd[v] = val
        sigma_dicts.append(sd)

    m = 2 * len(up_tris)
    assert m == 14
    eta_arr = np.arange(1 << m, dtype=np.uint32)
    popcnt = np.zeros(1 << m, dtype=np.int32)
    for ei in range(m):
        popcnt += ((eta_arr >> ei) & 1).astype(np.int32)
    z_pow = z ** popcnt
    full_mask = (1 << m) - 1

    for d_idx, d_tuple in enumerate(itertools.product((0, 1, 2), repeat=len(up_tris))):
        G_edges = []
        for tri, del_idx in zip(up_tris, d_tuple):
            te = ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0]))
            for idx, e in enumerate(te):
                if idx != del_idx:
                    G_edges.append(e)

        opp_masks = []
        for bits, sd in zip(all_sigma_bits, sigma_dicts):
            mask = 0
            n_opp = 0
            for ei, (a, b) in enumerate(G_edges):
                if sd[a] != sd[b]:
                    mask |= (1 << ei)
                    n_opp += 1
            opp_masks.append(mask)
            sigma_marg[bits] += ((1.0 + z) ** n_opp) / (3.0 ** len(up_tris) * Z_tilde)

        if d_idx % 45 == 0:
            compat_cnt = np.zeros(1 << m, dtype=np.int32)
            for omask in opp_masks:
                compat = (eta_arr & (~omask & full_mask)) == 0
                compat_cnt += compat.astype(np.int32)
            bip_mask = compat_cnt > 0
            eta_joint_wt = z_pow * compat_cnt

            # Map vertices: S -> 0, 1, 2; all V_ext -> 3 (wired ghost)
            vmap = {v: i for i, v in enumerate(S)}
            end_a = [vmap.get(a, 3) for a, _ in G_edges]
            end_b = [vmap.get(b, 3) for _, b in G_edges]
            adj = np.zeros((1 << m, 4, 4), dtype=bool)
            for v_i in range(4):
                adj[:, v_i, v_i] = True
            for ei in range(m):
                a, b = end_a[ei], end_b[ei]
                present = ((eta_arr >> ei) & 1) != 0
                adj[present, a, b] = True
                adj[present, b, a] = True
            reach = np.einsum("nij,njk->nik", adj, adj)
            reach = np.einsum("nij,njk->nik", reach, reach)
            comp_sizes = reach.sum(axis=2)
            k1 = np.rint((1.0 / comp_sizes).sum(axis=1)).astype(np.int32)
            fk_wt = z_pow * (2.0 ** (k1 - 1))

            expected_cnt = np.where(bip_mask, 2 ** (k1 - 1), 0)
            assert np.array_equal(compat_cnt, expected_cnt)

            p_cond = eta_joint_wt / eta_joint_wt.sum()
            fk_cond = np.where(bip_mask, fk_wt, 0.0)
            fk_cond /= fk_cond.sum()
            max_cond_err = max(max_cond_err, float(np.max(np.abs(p_cond - fk_cond))))

            dec_mask = ~reach[:, 0, 3]
            p_dec_antifer = p_cond[dec_mask].sum()
            p_dec_fk = (fk_wt[dec_mask].sum()) / (fk_wt.sum())
            min_fkg_diff = min(min_fkg_diff, float(p_dec_antifer - p_dec_fk))

            s_disconn = (~reach[:, 0, 3]) & (~reach[:, 1, 3]) & (~reach[:, 2, 3])
            for si, bits in enumerate(all_sigma_bits):
                flip_bits = tuple(-b for b in bits)
                si_flip = all_sigma_bits.index(flip_bits)
                om1, om2 = opp_masks[si], opp_masks[si_flip]
                c1 = ((eta_arr & (~om1 & full_mask)) == 0) & s_disconn
                c2 = ((eta_arr & (~om2 & full_mask)) == 0) & s_disconn
                max_xor_err = max(max_xor_err, float(np.max(np.abs(c1.astype(float) - c2.astype(float)))))

    max_marg_err = max(abs(sigma_marg[b] - ising_prob[b]) for b in ising_prob)
    assert max_marg_err < 1e-13, f"Marginal mismatch: {max_marg_err}"
    assert max_cond_err < 1e-14, f"Conditional FK-Ising mismatch: {max_cond_err}"
    assert min_fkg_diff >= -1e-14, f"FKG violation: {min_fkg_diff}"
    assert max_xor_err == 0.0, f"XOR invariance failed: {max_xor_err}"

    print(f"  Single-triangle identity verified across all 8 spin configs & 5 values of x.")
    print(f"  3-vertex domain (all 2187 thinnings; 49 thinnings x 16384 edge configs):")
    print(f"    max |P(sigma) - Ising(sigma)|          = {max_marg_err:.3e}")
    print(f"    max |P(eta|d) - phi^1(eta|Bip_tau)|    = {max_cond_err:.3e}")
    print(f"    min [P(A_dec|d) - phi^1(A_dec)] (FKG)  = {min_fkg_diff:+.6f} (>= 0)")
    print(f"    max XOR-involution discrepancy         = {max_xor_err:.1e}")
    print("  PASS")


def check_3_vertex_kac_ward_blocks(t_star, alpha):
    print("[Check 3] Exhaustive vertex-block Kac-Ward norm check (all 64 local configurations)")
    # The 3 upward triangles incident to vertex v = (0, 0):
    # T0: {(0,0), (1,0), (0,1)}  -> incident rays from (0,0): +1 (0 deg), +omega (60 deg)
    # T1: {(-1,0), (0,0), (-1,1)} -> incident rays from (0,0): -1 (180 deg), -1+omega (120 deg)
    # T2: {(0,-1), (1,-1), (0,0)} -> incident rays from (0,0): -omega (-120 deg), 1-omega (-60 deg)
    tri_rays = [
        (1.0 + 0j, OMEGA),
        (-1.0 + 0j, -1.0 + OMEGA),
        (-OMEGA, 1.0 - OMEGA),
    ]
    # In each upward triangle at v, 4 possible local states in a subgraph H <= G(d):
    #   state 0: triangle absent from H (0 outgoing edges)
    #   state 1: v is apex in triangle (2 outgoing apex-edges)
    #   state 2: v is leaf, ray 0 kept (1 outgoing leaf-edge)
    #   state 3: v is leaf, ray 1 kept (1 outgoing leaf-edge)
    x_val = 1.80
    t_val = 1.0 - 2.0 / math.sqrt(3.0 * x_val * x_val + 1.0)
    theta = t_val / t_star

    max_charpoly_err = 0.0
    max_norm_over_theta = 0.0
    interior_diffs = []

    for states in itertools.product((0, 1, 2, 3), repeat=3):
        rays = []
        weights = []  # |x_vec(e)|
        for ti, st in enumerate(states):
            r0, r1 = tri_rays[ti]
            if st == 1:
                rays.extend([r0, r1])
                weights.extend([math.sqrt(t_val) * alpha, math.sqrt(t_val) * alpha])
            elif st == 2:
                rays.append(r0)
                weights.append(math.sqrt(t_val) / alpha)
            elif st == 3:
                rays.append(r1)
                weights.append(math.sqrt(t_val) / alpha)
        deg = len(rays)
        if deg == 0:
            continue
        # Build Hermitian block B^v_{e,g} = |x_e x_g| exp(i/2 * angle(-e, g)) for e != g
        B = np.zeros((deg, deg), dtype=np.complex128)
        for i in range(deg):
            for j in range(deg):
                if i != j:
                    ang = turning_angle(-rays[i], rays[j])
                    B[i, j] = weights[i] * weights[j] * np.exp(0.5j * ang)
        assert np.max(np.abs(B - B.conj().T)) < 1e-14
        # Check Lis Lemma 2.2 characteristic polynomial at test s values
        for s_test in (0.5, 1.0, -0.7):
            det_lhs = np.linalg.det(s_test * np.eye(deg) - B)
            prod = 1.0 + 0j
            for w in weights:
                prod *= (s_test + 1j * (w * w))
            max_charpoly_err = max(max_charpoly_err, abs(det_lhs - prod.real))

        eigvals = np.linalg.eigvalsh(B)
        rho_v = float(np.max(np.abs(eigvals)))
        max_norm_over_theta = max(max_norm_over_theta, rho_v / theta)
        if all(st != 0 for st in states):
            interior_diffs.append(abs(rho_v - theta))

    assert max_charpoly_err < 1e-13
    assert max_norm_over_theta <= 1.0 + 1e-14
    assert len(interior_diffs) == 27
    assert max(interior_diffs) < 1e-14

    print(f"  Checked all 64 local boundary/interior vertex configs (27 interior configs):")
    print(f"    max |det(sI - B^v) - Re prod(s + i|x_e|^2)| = {max_charpoly_err:.3e}")
    print(f"    max ||B^v||_2 / theta (all 64 configs)      = {max_norm_over_theta:.12f}")
    print(f"    max | ||B^v||_2 - theta | (all 27 interior) = {max(interior_diffs):.3e}")
    print("  PASS")


def build_random_thinned_patch(rng, drop_prob=0.0):
    up_tris = []
    for i in range(-1, 2):
        for j in range(-1, 2):
            if -1 <= i + j <= 1:
                up_tris.append(((i, j), (i + 1, j), (i, j + 1)))
    edges = set()
    edge_role = {}
    for tri in up_tris:
        del_idx = int(rng.integers(0, 3))
        tri_edges = ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0]))
        apex = tri[(del_idx + 2) % 3]
        for idx, (a, b) in enumerate(tri_edges):
            if idx == del_idx:
                continue
            if drop_prob > 0.0 and rng.random() < drop_prob:
                continue
            e = (a, b) if a < b else (b, a)
            edges.add(e)
            if a == apex:
                edge_role[(a, b)] = "apex"
                edge_role[(b, a)] = "leaf"
            else:
                edge_role[(b, a)] = "apex"
                edge_role[(a, b)] = "leaf"
    verts = sorted({v for e in edges for v in e})
    pos = {v: tri_pos(v) for v in verts}
    return verts, sorted(edges), pos, edge_role


def brute_free_ising(verts, edges, t_val):
    n = len(verts)
    vidx = {v: i for i, v in enumerate(verts)}
    eidx = [(vidx[a], vidx[b]) for a, b in edges]
    N = 1 << n
    idx_arr = np.arange(N, dtype=np.uint32)
    spins = np.empty((n, N), dtype=np.int8)
    for i in range(n):
        spins[i] = 1 - 2 * ((idx_arr >> i) & 1).astype(np.int8)
    weights = np.ones(N, dtype=np.float64)
    for a, b in eidx:
        weights *= (1.0 + t_val * (spins[a] * spins[b]))
    Z_spin = float(weights.sum())
    Z_high = Z_spin / (2.0 ** n)
    corr = (spins * weights) @ spins.T / Z_spin
    return Z_high, corr


def check_4_finite_graph_kac_ward_2pt(t_star, alpha):
    print("[Check 4] Finite-graph Kac-Ward determinant, Jacobi 2pt formula, rank-2, and exp bound")
    rng = np.random.default_rng(2026)

    max_err_Z = 0.0
    max_err_Z_s = 0.0
    max_err_2pt = 0.0
    max_norm_ratio = 0.0
    max_sv3 = 0.0
    max_ratio_bound = 0.0
    total_pairs = 0

    for x_val in (1.75, 1.78, 1.80):
        t_val = 1.0 - 2.0 / math.sqrt(3.0 * x_val * x_val + 1.0)
        theta = t_val / t_star

        for trial in range(6):
            drop_prob = 0.0 if trial < 4 else 0.15
            verts, edges, pos, edge_role = build_random_thinned_patch(rng, drop_prob=drop_prob)
            if len(verts) < 4:
                continue
            Z_high, corr = brute_free_ising(verts, edges, t_val)

            dir_edges = []
            for a, b in edges:
                dir_edges.append((a, b))
                dir_edges.append((b, a))
            m = len(dir_edges)

            Lam = np.zeros((m, m), dtype=np.complex128)
            for i, (a1, b1) in enumerate(dir_edges):
                for j, (a2, b2) in enumerate(dir_edges):
                    if b1 == a2 and b2 != a1:
                        ang = turning_angle(pos[b1] - pos[a1], pos[b2] - pos[a2])
                        Lam[i, j] = t_val * np.exp(0.5j * ang)
            det_val = np.linalg.det(np.eye(m) - Lam)
            max_err_Z = max(max_err_Z, abs(det_val - Z_high ** 2))

            for _ in range(10):
                u_i, v_i = rng.choice(len(verts), size=2, replace=False)
                u, v = verts[u_i], verts[v_i]
                d_uv = graph_dist(verts, edges, u, v)
                if d_uv is None:
                    assert abs(corr[u_i, v_i]) < 1e-14
                    continue

                # General-position auxiliary vertex w
                w = (rng.uniform(-4.5, 4.5) + 0.17321) + 1j * (rng.uniform(-4.5, 4.5) + 0.31416)

                edge_sign = {}
                for a, b in edges:
                    c = int(seg_cross_interior(pos[a], pos[b], pos[u], w)) + int(
                        seg_cross_interior(pos[a], pos[b], w, pos[v])
                    )
                    edge_sign[(a, b)] = (-1) ** c
                    edge_sign[(b, a)] = (-1) ** c

                Lam_p = np.zeros((m, m), dtype=np.complex128)
                D_diag = np.zeros(m, dtype=np.complex128)
                for i, (a1, b1) in enumerate(dir_edges):
                    s = edge_sign[(a1, b1)]
                    if edge_role[(a1, b1)] == "apex":
                        D_diag[i] = s * math.sqrt(t_val) * alpha
                    else:
                        D_diag[i] = math.sqrt(t_val) / alpha
                    for j, (a2, b2) in enumerate(dir_edges):
                        if b1 == a2 and b2 != a1:
                            ang = turning_angle(pos[b1] - pos[a1], pos[b2] - pos[a2])
                            Lam_p[i, j] = (s * t_val) * np.exp(0.5j * ang)

                Lam_conj = (1.0 / D_diag)[:, None] * Lam_p * D_diag[None, :]
                op_norm = float(sp_linalg.svdvals(Lam_conj)[0])
                max_norm_ratio = max(max_norm_ratio, op_norm / theta)

                Delta = np.zeros((m, m), dtype=np.complex128)
                v_uw = w - pos[u]
                v_wv = pos[v] - w
                v_vw = w - pos[v]
                v_wu = pos[u] - w
                ang_uwv = turning_angle(v_uw, v_wv)
                ang_vwu = turning_angle(v_vw, v_wu)
                for i, (a1, b1) in enumerate(dir_edges):
                    s = edge_sign[(a1, b1)]
                    for j, (a2, b2) in enumerate(dir_edges):
                        if b1 == u and a2 == v:
                            ang = (
                                turning_angle(pos[b1] - pos[a1], v_uw)
                                + ang_uwv
                                + turning_angle(v_wv, pos[b2] - pos[a2])
                            )
                            Delta[i, j] = (s * t_val) * np.exp(0.5j * ang)
                        elif b1 == v and a2 == u:
                            ang = (
                                turning_angle(pos[b1] - pos[a1], v_vw)
                                + ang_vwu
                                + turning_angle(v_wu, pos[b2] - pos[a2])
                            )
                            Delta[i, j] = (s * t_val) * np.exp(0.5j * ang)

                det_p = np.linalg.det(np.eye(m) - Lam_p)
                assert det_p.real > 0.0 and abs(det_p.imag) < 1e-11
                Z_p = math.sqrt(det_p.real)

                # Check KLM Theorem 1.9 identity at nonzero s = 0.01
                s_val = 0.01
                Z_gamma_s = Z_p + s_val * Z_high * corr[u_i, v_i]
                det_s = np.linalg.det(np.eye(m) - Lam_p - s_val * Delta)
                max_err_Z_s = max(max_err_Z_s, abs(det_s - Z_gamma_s ** 2))

                # Exact Jacobi formula
                inv_T = np.linalg.inv(np.eye(m) - Lam_p)
                corr_kw = -0.5 * (Z_p / Z_high) * np.trace(inv_T @ Delta)
                corr_exact = float(corr[u_i, v_i])
                max_err_2pt = max(max_err_2pt, abs(corr_kw - corr_exact))

                # Rank <= 2 of M = D^{-1} Delta D
                M = (1.0 / D_diag)[:, None] * Delta * D_diag[None, :]
                sv = sp_linalg.svdvals(M)
                if len(sv) > 2:
                    max_sv3 = max(max_sv3, float(sv[2]))

                # Exact closed-form bound
                bound = (math.sqrt(3.0) / (1.0 - theta)) * (theta ** d_uv)
                max_ratio_bound = max(max_ratio_bound, corr_exact / bound)
                total_pairs += 1

    assert max_err_Z < 1e-12
    assert max_err_Z_s < 1e-12
    assert max_err_2pt < 1e-12
    assert max_norm_ratio <= 1.0 + 1e-13
    assert max_sv3 < 1e-13
    assert max_ratio_bound <= 1.0 + 1e-12

    print(f"  Verified {total_pairs} random (H, u, v, w) tuples at x in {{1.75, 1.78, 1.80}}:")
    print(f"    max |det(I - Lam_H(t)) - Z_H(t)^2|           = {max_err_Z:.3e}")
    print(f"    max |det(I - Lam_Hgamma(s)) - Z_Hgamma(s)^2| = {max_err_Z_s:.3e}")
    print(f"    max |corr_Jacobi - corr_exact|               = {max_err_2pt:.3e}")
    print(f"    max ||Lam_H(x_vec')||_2 / theta              = {max_norm_ratio:.12f}")
    print(f"    max 3rd singular value of M = D^-1 Delta D   = {max_sv3:.3e}")
    print(f"    max corr_exact / [sqrt(3)/(1-theta)*theta^d] = {max_ratio_bound:.6f}")
    print("  PASS")


def check_5_simon_lieb_and_domain_fkg():
    print("[Check 5] Simon-Lieb wired-to-free inequality & augmented-graph FKG domain monotonicity")
    rng = np.random.default_rng(777)
    t_val = 0.38915278
    K_val = math.atanh(t_val)
    z_val = 2.0 * t_val / (1.0 - t_val)

    # Part 5A: Simon-Lieb on S = B_1^T(0) (7 vertices) with parallel edges to wired ghost g
    S = sorted(tri_ball(1))
    S_set = set(S)
    up_tris = []
    for i in range(-3, 4):
        for j in range(-3, 4):
            tri = ((i, j), (i + 1, j), (i, j + 1))
            if any(v in S_set for v in tri):
                up_tris.append(tri)

    max_sl_ratio = 0.0
    for _ in range(25):
        edges_S = set()
        bdry_edges = []
        for tri in up_tris:
            del_idx = int(rng.integers(0, 3))
            te = ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0]))
            for idx, (a, b) in enumerate(te):
                if idx == del_idx:
                    continue
                if a in S_set and b in S_set:
                    edges_S.add((a, b) if a < b else (b, a))
                elif a in S_set:
                    bdry_edges.append(a)
                elif b in S_set:
                    bdry_edges.append(b)
        n = len(S)
        vidx = {v: i for i, v in enumerate(S)}
        N = 1 << n
        idx_arr = np.arange(N, dtype=np.uint32)
        spins = np.empty((n, N), dtype=np.int8)
        for i in range(n):
            spins[i] = 1 - 2 * ((idx_arr >> i) & 1).astype(np.int8)
        w_free = np.ones(N)
        for a, b in edges_S:
            w_free *= np.exp(K_val * spins[vidx[a]] * spins[vidx[b]])
        corr_free = (spins * w_free) @ spins.T / w_free.sum()

        w_wired = w_free.copy()
        for a in bdry_edges:
            w_wired *= np.exp(K_val * spins[vidx[a]])
        mag_wired = (spins @ w_wired) / w_wired.sum()

        # Check Simon-Lieb for EVERY vertex u in S
        for u in S:
            ui = vidx[u]
            lhs = float(mag_wired[ui])
            rhs = t_val * sum(float(corr_free[ui, vidx[a]]) for a in bdry_edges)
            assert lhs <= rhs + 1e-13, f"Simon-Lieb failed: {lhs} > {rhs}"
            if rhs > 1e-12:
                max_sl_ratio = max(max_sl_ratio, lhs / rhs)

    # Part 5B: Augmented-graph FKG domain monotonicity:
    # Inner domain S0 = {(0,0)}, outer domain S1 = B_1^T(0) (7 vertices),
    # compare phi^1_{G_S1(d), z}((0,0) <-> V \ S0) <= phi^1_{G_S0(d), z}((0,0) <-> V \ S0)
    # Note: in Ising language, phi^1_G(0 <-> B) = <sigma_0>_{sigma_B = +1} by Edwards-Sokal,
    # Wait: for S0 = {(0,0)}, {(0,0) not connected to V \ S0} is decreasing on E(G_S0).
    # Verify directly via wired random-cluster / Ising on a 4-vertex outer S1 vs 1-vertex S0!
    S1 = [(0, 0), (1, 0), (0, 1), (-1, 1)]
    S1_set = set(S1)
    S0_set = {(0, 0)}
    tris_S1 = [
        ((i, j), (i + 1, j), (i, j + 1))
        for i in range(-2, 3)
        for j in range(-2, 3)
        if any(v in S1_set for v in ((i, j), (i + 1, j), (i, j + 1)))
    ]
    min_dom_diff = float("inf")
    for _ in range(15):
        e_in_S1 = set()
        e_to_ext1 = []
        e_from_0_out = []
        for tri in tris_S1:
            del_idx = int(rng.integers(0, 3))
            te = ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0]))
            for idx, (a, b) in enumerate(te):
                if idx == del_idx:
                    continue
                if a in S0_set or b in S0_set:
                    e_from_0_out.append((a, b))
                if a in S1_set and b in S1_set:
                    e_in_S1.add((a, b) if a < b else (b, a))
                elif a in S1_set:
                    e_to_ext1.append(a)
                elif b in S1_set:
                    e_to_ext1.append(b)
        # On smaller wired domain S0 = {(0,0)}, event {(0,0) disconnected from V\S0}
        # means all d0 edges incident to (0,0) are closed: prob = 2 / (2 + (1+z)^d0 - 1) = 2 / (1 + (1+z)^d0)
        # Wait: check exact wired FK on star with d0 edges:
        # empty set has k^1 = 2 (weight 2); any nonempty subset has k^1 = 1 (weight z^{|eta|} * 1).
        # Total weight = 1 + (1+z)^d0; prob(empty) = 2 / (1 + (1+z)^d0).
        d0 = len(e_from_0_out)
        p_small = 2.0 / (1.0 + (1.0 + z_val) ** d0)

        # On larger wired domain S1, compute exact FK-Ising probability of the same event
        # (all d0 edges incident to (0,0) are closed) via sum over all 2^{|E|} edge states?
        # Even simpler: by Edwards-Sokal, under wired FK on S1, edge (0,b) is open with weight z
        # only when sigma_0 == sigma_b; wait: P_FK(all edges at 0 closed) = Z_{S1 \ {0}}(wired) * 2 / Z_{S1}(wired)
        # Wait: YES! Since 0 becomes an isolated vertex (contributes factor 2), and each edge (0,b) is closed (factor 1)!
        # Check exact Ising partition functions Z_{S1}^+(K) = sum_{sigma in {+-1}^S1} prod e^{K sigma_a sigma_b}
        # Recall Z_FK^1(G) = (1/2) * e^{-K|E|} * Z_Ising^+(G) * 2? Let's compute directly via Ising ratio:
        # Z_FK^1(G) = sum_eta z^{|eta|} 2^{k^1(eta)-1} = e^{-K|E|} sum_{sigma_S1} prod e^{K sigma_a sigma_b} (with ghost=+1)!
        # WAIT: check! prod_{e} (1 + z 1_{sigma_a = sigma_b}) = prod_e (e^K e^{K sigma_a sigma_b}) = e^{K|E|} prod e^{K sigma_a sigma_b}!
        # So Z_FK^1(G) = (1/2) * e^{-K|E|} * Z_Ising^+(G) * 2 = e^{-K|E|} Z_Ising^+(G) (wait: sigma_g=+1 fixed -> factor 1, not 2!).
        # Removing the d0 edges incident to 0 multiplies e^{K|E|} by e^{-K d0}, and isolated 0 adds factor 2 in Z_Ising^+,
        # hence P_FK^1(all d0 edges at 0 closed) = 2 * e^{-K d0} * Z_Ising^+(S1 \ {0}) / Z_Ising^+(S1)!
        vidx = {v: i for i, v in enumerate(S1)}
        Z_full = 0.0
        Z_minus0 = 0.0
        for bits in itertools.product((-1, 1), repeat=len(S1)):
            w_all = 1.0
            for a, b in e_in_S1:
                w_all *= math.exp(K_val * bits[vidx[a]] * bits[vidx[b]])
            for a in e_to_ext1:
                w_all *= math.exp(K_val * bits[vidx[a]])
            Z_full += w_all
            if bits[0] == 1:
                # sum over S1 \ {0} without edges incident to 0
                w_m0 = 1.0
                for a, b in e_in_S1:
                    if a != (0, 0) and b != (0, 0):
                        w_m0 *= math.exp(K_val * bits[vidx[a]] * bits[vidx[b]])
                for a in e_to_ext1:
                    if a != (0, 0):
                        w_m0 *= math.exp(K_val * bits[vidx[a]])
                Z_minus0 += w_m0
        p_large = 2.0 * math.exp(-K_val * d0) * Z_minus0 / Z_full
        min_dom_diff = min(min_dom_diff, p_large - p_small)

    assert min_dom_diff >= -1e-14
    print(f"  Simon-Lieb verified on 25 random thinned B_1 domains (175 checks): max LHS/RHS = {max_sl_ratio:.6f} (<= 1)")
    print(f"  Augmented-graph FKG domain monotonicity (15 checks): min (P_large - P_small) = {min_dom_diff:+.6f} (>= 0)")
    print("  PASS")


def check_6_lattice_geometry_and_benchmarks(t_star):
    print("[Check 6] Triangular-lattice ball/boundary counts, Euclidean equivalence, & benchmark table")
    for r in range(1, 13):
        B = tri_ball(r)
        shell = {v for v in B if tri_dist(v) == r}
        bdry_edges = sum(
            1 for u in B for di, dj in TRI_NBRS if (u[0] + di, u[1] + dj) not in B
        )
        assert len(B) == 1 + 3 * r * (r + 1)
        assert len(shell) == 6 * r
        assert bdry_edges == 6 * (2 * r + 1)

    # Check Euclidean-to-graph metric equivalence on B_6^T(0)
    B6 = list(tri_ball(6))
    min_ratio = float("inf")
    max_ratio = 0.0
    for i in range(len(B6)):
        for j in range(i + 1, len(B6)):
            u, v = B6[i], B6[j]
            dg = tri_dist(u, v)
            de = abs(tri_pos(u) - tri_pos(v))
            min_ratio = min(min_ratio, de / dg)
            max_ratio = max(max_ratio, de / dg)
    assert abs(min_ratio - math.sqrt(3.0) / 2.0) < 1e-14
    assert abs(max_ratio - 1.0) < 1e-14

    print("  Metric equivalence verified: (sqrt(3)/2) * dist_T(u,v) <= |u - v| <= dist_T(u,v).")
    print("  Benchmark quantitative table for x in [sqrt(3), x_*):")
    print("    x         beta     K_AF     z        t        theta     k_0(eps<=1/2)  eps(k_0)")
    for label, x_val in (
        ("sqrt(3)", math.sqrt(3.0)),
        ("1.74", 1.74),
        ("1.75", 1.75),
        ("1.78", 1.78),
        ("1.80", 1.80),
        ("1.81", 1.81),
    ):
        beta = math.log(x_val)
        k_af = 0.5 * beta
        z_val = math.sqrt(3.0 * x_val * x_val + 1.0) - 2.0
        t_val = 1.0 - 2.0 / math.sqrt(3.0 * x_val * x_val + 1.0)
        theta = t_val / t_star
        C0 = 36.0 * math.sqrt(3.0) * t_star / (1.0 - theta)
        # Find exact smallest k >= 3 such that eps(k') <= 0.5 for all k' >= k
        k_peak = max(3, int(math.ceil(2.0 / (-math.log(theta)))))
        k0 = k_peak
        while C0 * (k0 + 1) * (4 * k0 + 1) * (theta ** k0) > 0.5:
            k0 += 1
        # Verify monotonicity for k >= k0: ratio eps(k+1)/eps(k) < 1
        ratio_next = ((k0 + 2) * (4 * k0 + 5)) / ((k0 + 1) * (4 * k0 + 1)) * theta
        assert ratio_next < 1.0
        eps_k0 = C0 * (k0 + 1) * (4 * k0 + 1) * (theta ** k0)
        assert eps_k0 <= 0.5
        assert C0 * k0 * (4 * (k0 - 1) + 1) * (theta ** (k0 - 1)) > 0.5
        print(
            f"    {label:8s}  {beta:7.5f}  {k_af:7.5f}  {z_val:7.5f}  {t_val:8.6f}  "
            f"{theta:8.6f}  {k0:13d}  {eps_k0:8.5f}"
        )
    print("  PASS")


def check_7_dice_lattice_sharpness(t_star):
    print("[Check 7] Sharpness: Dice (rhombille) lattice thinning and exact star-triangle criticality")
    # Proper 3-coloring of T: c(i, j) = (i - j) mod 3.
    # For upward triangle {(i,j), (i+1,j), (i,j+1)}, colors are c, c+1, c-1 (mod 3): all 3 distinct.
    # Delete the edge opposite the color-0 vertex in every upward triangle.
    R = 4
    edges = set()
    for i in range(-R, R + 1):
        for j in range(-R, R + 1):
            tri = ((i, j), (i + 1, j), (i, j + 1))
            cols = [(v[0] - v[1]) % 3 for v in tri]
            assert set(cols) == {0, 1, 2}
            apex = tri[cols.index(0)]
            for v in tri:
                if v != apex:
                    e = (apex, v) if apex < v else (v, apex)
                    edges.add(e)

    adj = {}
    for a, b in edges:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    # Check interior vertices (B_2^T(0)): color 0 has degree 6, colors 1 & 2 have degree 3, bipartite!
    for v in tri_ball(2):
        col = (v[0] - v[1]) % 3
        if col == 0:
            assert len(adj[v]) == 6
            assert all((u[0] - u[1]) % 3 != 0 for u in adj[v])
        else:
            assert len(adj[v]) == 3
            assert all((u[0] - u[1]) % 3 == 0 for u in adj[v])

    # Star-triangle identity at a degree-3 vertex with coupling K_*:
    # sum_{s0=+-1} exp(K_* s0 (s1+s2+s3)) == C * exp(K_tri (s1 s2 + s2 s3 + s3 s1))
    K_star = math.atanh(t_star)
    K_tri = 0.25 * math.log((1.0 + 3.0 * t_star ** 2) / (1.0 - t_star ** 2))
    # Effective coupling on triangular lattice T_A (two 3-stars share each edge of T_A) is 2 * K_tri
    K_c_tri = 0.25 * math.log(3.0)
    assert abs(2.0 * K_tri - K_c_tri) < 1e-15

    # Verify star-triangle weight ratio across all 2^3 boundary spin configs
    ratios = []
    for s1, s2, s3 in itertools.product((-1, 1), repeat=3):
        lhs = 2.0 * math.cosh(K_star * (s1 + s2 + s3))
        rhs = math.exp(K_tri * (s1 * s2 + s2 * s3 + s3 * s1))
        ratios.append(lhs / rhs)
    assert max(ratios) - min(ratios) < 1e-14

    print(f"  Dice thinning G(d_dice) verified bipartite (3,6)-regular on B_2^T(0).")
    print(f"  Star-triangle identity verified: 2*K_tri(t_*) = {2*K_tri:.12f} == K_c(T) = {K_c_tri:.12f}.")
    print("  PASS")


def main():
    t_star, z_star, x_star, alpha = check_1_algebraic_constants()
    check_2_thinned_triangle_edwards_sokal()
    check_3_vertex_kac_ward_blocks(t_star, alpha)
    check_4_finite_graph_kac_ward_2pt(t_star, alpha)
    check_5_simon_lieb_and_domain_fkg()
    check_6_lattice_geometry_and_benchmarks(t_star)
    check_7_dice_lattice_sharpness(t_star)
    print("\nALL 7 VERIFICATION SUITES PASSED.")


if __name__ == "__main__":
    main()
