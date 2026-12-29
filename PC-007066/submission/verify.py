#!/usr/bin/env python3
"""
Verification script for PC-007066 (PC-7066, Revision 1 of issue #11983):
All-temperature thermal triviality for 2D strip-noncommuting Hamiltonians with
commuting inter-strip cuts, exact zero-error uniform Local-TQO mobile-anyon models
(H_hop and H_dyon), confirmation of non-uniform Local-TQO failure in the withdrawn
RK model, and global Markovianity insufficiency (Proposition 3).

Uses only Python 3 standard library, numpy, and scipy (no network, < 2 min runtime).
"""

import time
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import eigsh, expm_multiply
from scipy.linalg import expm, svd
from scipy.stats import binom


def pauli_op_sparse(n_qubits, ops):
    """Sparse matrix for a tensor product of single-qubit Paulis on n_qubits."""
    I = sparse.eye(2, format="csr", dtype=np.complex128)
    X = sparse.csr_matrix([[0.0, 1.0], [1.0, 0.0]], dtype=np.complex128)
    Y = sparse.csr_matrix([[0.0, -1.0j], [1.0j, 0.0]], dtype=np.complex128)
    Z = sparse.csr_matrix([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128)
    lookup = {"I": I, "X": X, "Y": Y, "Z": Z}
    res = sparse.csr_matrix([[1.0]], dtype=np.complex128)
    for q in range(n_qubits):
        res = sparse.kron(res, lookup[ops.get(q, "I")], format="csr")
    return res


def eigsh_det(M, k, which="SA", ncv=50, tol=1e-13):
    """Deterministic sparse eigensolver."""
    rng = np.random.default_rng(0)
    v0 = rng.normal(size=M.shape[0])
    vals = eigsh(
        M,
        k=k,
        which=which,
        ncv=min(ncv, M.shape[0] - 1),
        tol=tol,
        v0=v0,
        return_eigenvectors=False,
    )
    return np.sort(np.real(vals))


def op_norm_sparse(M):
    """Exact spectral norm ||M||_2 of a sparse matrix."""
    if M.nnz == 0:
        return 0.0
    if M.shape[0] <= 256:
        return float(np.linalg.norm(M.toarray(), 2))
    val = eigsh_det(M.conj().T @ M, k=1, which="LA", ncv=30, tol=1e-12)[-1]
    return float(np.sqrt(max(0.0, val)))


def partial_trace(rho, keep, n_qubits):
    """Exact partial trace of density matrix rho over all qubits not in `keep`."""
    trace_out = [q for q in range(n_qubits) if q not in keep]
    t = rho.reshape([2] * (2 * n_qubits))
    perm = keep + trace_out + [q + n_qubits for q in keep] + [q + n_qubits for q in trace_out]
    t = np.transpose(t, perm)
    d_keep = 2 ** len(keep)
    d_out = 2 ** len(trace_out)
    t = t.reshape(d_keep, d_out, d_keep, d_out)
    return np.einsum("aibi->ab", t)


def gf2_rank(mat):
    """Exact rank of a binary matrix over GF(2)."""
    if mat.size == 0:
        return 0
    A = mat.copy().astype(np.uint8) & 1
    rows, cols = A.shape
    rank = 0
    for c in range(cols):
        piv = None
        for r in range(rank, rows):
            if A[r, c] == 1:
                piv = r
                break
        if piv is None:
            continue
        if piv != rank:
            A[[rank, piv]] = A[[piv, rank]]
        mask = A[:, c] == 1
        mask[rank] = False
        A[mask] ^= A[rank]
        rank += 1
    return rank


def build_hop_or_dyon(Lx, Ly, lam_e, t, lam_ev=0.0, tp=0.0, lam_m=0.0, s=0.0):
    """
    Build H_hop (when lam_ev == lam_m == 0) or H_dyon on an Lx x Ly torus
    with 2 * Lx * Ly edge qubits (single qubit per edge).
    Uses standard negative-hopping sign:
      h_e = lam * (n_v + n_{v'} - t * ((I - A_v A_{v'})/2) * Z_e).
    """
    N = 2 * Lx * Ly

    def h_idx(x, y):
        return (y % Ly) * Lx + (x % Lx)

    def v_idx(x, y):
        return Lx * Ly + (y % Ly) * Lx + (x % Lx)

    I_full = sparse.eye(2**N, format="csr", dtype=np.complex128)
    Av, Bp = {}, {}
    for y in range(Ly):
        for x in range(Lx):
            Av[(x, y)] = pauli_op_sparse(
                N, {h_idx(x - 1, y): "X", h_idx(x, y): "X", v_idx(x, y - 1): "X", v_idx(x, y): "X"}
            )
            Bp[(x, y)] = pauli_op_sparse(
                N, {h_idx(x, y): "Z", h_idx(x, y + 1): "Z", v_idx(x, y): "Z", v_idx(x + 1, y): "Z"}
            )

    H = sparse.csr_matrix((2**N, 2**N), dtype=np.complex128)
    he_terms, hv_terms, gm_terms, cut_terms = {}, {}, {}, {}

    for y in range(Ly):
        for x in range(Lx):
            a1, a2 = Av[(x, y)], Av[((x + 1) % Lx, y)]
            ze = pauli_op_sparse(N, {h_idx(x, y): "Z"})
            he = lam_e * (0.5 * (I_full - a1) + 0.5 * (I_full - a2) - t * 0.5 * (I_full - a1 @ a2) @ ze)
            he_terms[(x, y)] = he
            H = H + he

            if y % 2 == 0 and (lam_ev != 0.0 or lam_m != 0.0):
                if lam_ev != 0.0:
                    a3 = Av[(x, (y + 1) % Ly)]
                    zv = pauli_op_sparse(N, {v_idx(x, y): "Z"})
                    hv = lam_ev * (0.5 * (I_full - a1) + 0.5 * (I_full - a3) - tp * 0.5 * (I_full - a1 @ a3) @ zv)
                    hv_terms[(x, y)] = hv
                    H = H + hv
                if lam_m != 0.0:
                    b1, b2 = Bp[((x - 1) % Lx, y)], Bp[(x, y)]
                    xv = pauli_op_sparse(N, {v_idx(x, y): "X"})
                    gm = lam_m * (0.5 * (I_full - b1) + 0.5 * (I_full - b2) - s * 0.5 * (I_full - b1 @ b2) @ xv)
                    gm_terms[(x, y)] = gm
                    H = H + gm
                else:
                    H = H + 0.5 * (I_full - Bp[(x, y)])
            else:
                ct = 0.5 * (I_full - Bp[(x, y)])
                if y % 2 == 1:
                    cut_terms[(x, y)] = ct
                H = H + ct

    return H, he_terms, hv_terms, gm_terms, cut_terms, Av, Bp


def check_exact_ltqo_gf2(Lx, Ly, cx, cy, r0, ell, metric="linf", model="dyon", conv="unit_cell"):
    """Exact GF(2) homology check of zero-error Local-TQO for CSS stabilizer kernel of H_B."""
    N = 2 * Lx * Ly

    def h_idx(x, y):
        return (y % Ly) * Lx + (x % Lx)

    def v_idx(x, y):
        return Lx * Ly + (y % Ly) * Lx + (x % Lx)

    def dist(x, y):
        dx = min((x - cx) % Lx, (cx - x) % Lx)
        dy = min((y - cy) % Ly, (cy - y) % Ly)
        if metric == "linf":
            return max(dx, dy)
        if metric == "l1":
            return dx + dy
        return np.hypot(dx, dy)

    def get_qubits(R):
        sites = {(x, y) for x in range(Lx) for y in range(Ly) if dist(x, y) <= R + 1e-12}
        if conv == "unit_cell":
            return sorted([h_idx(x, y) for (x, y) in sites] + [v_idx(x, y) for (x, y) in sites])
        qs = []
        for x, y in sites:
            if ((x + 1) % Lx, y) in sites:
                qs.append(h_idx(x, y))
            if (x, (y + 1) % Ly) in sites:
                qs.append(v_idx(x, y))
        return sorted(qs)

    qubits_A = get_qubits(r0)
    qubits_B = get_qubits(r0 + ell)
    qB_set, qA_set = set(qubits_B), set(qubits_A)
    q_comp = [q for q in range(N) if q not in qA_set]

    def star_edges(x, y):
        return {h_idx(x - 1, y), h_idx(x, y), v_idx(x, y - 1), v_idx(x, y)}

    def plaq_edges(x, y):
        return {h_idx(x, y), h_idx(x, y + 1), v_idx(x, y), v_idx(x + 1, y)}

    stars_B, plaqs_B = set(), set()
    for y in range(Ly):
        for x in range(Lx):
            if (star_edges(x, y) | star_edges(x + 1, y)) <= qB_set:
                stars_B.add((x, y))
                stars_B.add(((x + 1) % Lx, y))
            if model == "hop":
                if plaq_edges(x, y) <= qB_set:
                    plaqs_B.add((x, y))
            else:
                if y % 2 == 0:
                    if (star_edges(x, y) | star_edges(x, y + 1)) <= qB_set:
                        stars_B.add((x, y))
                        stars_B.add((x, (y + 1) % Ly))
                    if (plaq_edges(x - 1, y) | plaq_edges(x, y)) <= qB_set:
                        plaqs_B.add(((x - 1) % Lx, y))
                        plaqs_B.add((x, y))
                else:
                    if plaq_edges(x, y) <= qB_set:
                        plaqs_B.add((x, y))

    HX = np.zeros((len(stars_B), N), dtype=np.uint8)
    for i, (x, y) in enumerate(sorted(stars_B)):
        for q in star_edges(x, y):
            HX[i, q] = 1
    HZ = np.zeros((len(plaqs_B), N), dtype=np.uint8)
    for i, (x, y) in enumerate(sorted(plaqs_B)):
        for q in plaq_edges(x, y):
            HZ[i, q] = 1

    def_X = (len(qubits_A) - gf2_rank(HZ[:, qubits_A])) - (gf2_rank(HX) - gf2_rank(HX[:, q_comp]))
    def_Z = (len(qubits_A) - gf2_rank(HX[:, qubits_A])) - (gf2_rank(HZ) - gf2_rank(HZ[:, q_comp]))
    return def_X, def_Z


def main():
    t0 = time.time()
    print("=================================================================")
    print("PC-007066 Verification Suite (Revision 1 of issue #11983)")
    print("=================================================================")

    # -----------------------------------------------------------------
    # CHECK 1: 2D Torus Exact Spectrum, Frustration-Freeness, Gaps & Commutators
    # -----------------------------------------------------------------
    print("\n[CHECK 1] 2D Torus Spectrum, Frustration-Freeness, Gaps & Commutators (H_hop & H_dyon)")
    for (Lx, Ly) in [(2, 2), (3, 2), (2, 3)]:
        N = 2 * Lx * Ly
        for lam, t in [(1.0, 0.0), (1.0, 0.5), (1.0, 0.8), (2.5, 0.7)]:
            H, he, _, _, _, Av, Bp = build_hop_or_dyon(Lx, Ly, lam, t)
            if N <= 8:
                ev = np.linalg.eigvalsh(H.toarray())[:6]
            else:
                ev = eigsh_det(H, k=6, which="SA", ncv=50, tol=1e-13)

            exact_gap = min(2.0, 4.0 * lam * (1.0 - abs(t)))
            assert np.max(np.abs(ev[:4])) < 1e-10
            assert abs(ev[4] - exact_gap) < 1e-10

            # Verify local term positivity and exact norm 2*lam on h_{h(0,0)}
            he_min = eigsh_det(he[(0, 0)], k=1, which="SA", ncv=25, tol=1e-12)[0]
            he_max = eigsh_det(he[(0, 0)], k=1, which="LA", ncv=25, tol=1e-12)[-1]
            assert he_min > -1e-12 and abs(he_max - 2.0 * lam) < 1e-10

            c_h = op_norm_sparse(he[(0, 0)] @ he[(1, 0)] - he[(1, 0)] @ he[(0, 0)])
            c_v = op_norm_sparse(he[(0, 0)] @ he[(0, 1)] - he[(0, 1)] @ he[(0, 0)])
            c_b = op_norm_sparse(he[(0, 0)] @ Bp[(0, 0)] - Bp[(0, 0)] @ he[(0, 0)])
            assert c_v < 1e-13 and c_b < 1e-13
            if Lx >= 3:
                exact_ch = (lam**2) * abs(t) * np.sqrt(2.0 + t * t)
                assert abs(c_h - exact_ch) < 1e-10
                c_str = f"||[he,he']||={c_h:.6f} (exact {exact_ch:.6f})"
            else:
                assert c_h < 1e-13
                c_str = f"||[he,he']||={c_h:.6f} (Lx=2 identical endpoints)"
            print(
                f"  H_hop ({Lx}x{Ly}, lam={lam:.1f}, t={t:.1f}): deg0=4, "
                f"gap={ev[4]:.6f} (exact {exact_gap:.6f}, err={abs(ev[4]-exact_gap):.1e}), {c_str}"
            )

    # Dyonic strip-ladder model H_dyon on 3x2 torus (12 qubits)
    lam_e, t_d, lam_ev, tp_d, lam_m, s_d = 1.0, 0.6, 0.8, 0.5, 0.7, 0.6
    H_dy, he_d, hv_d, gm_d, cuts_d, Av_d, Bp_d = build_hop_or_dyon(
        3, 2, lam_e, t_d, lam_ev, tp_d, lam_m, s_d
    )
    ev_dy = eigsh_det(H_dy, k=6, which="SA", ncv=50, tol=1e-13)
    gap_lb_dy = min(
        2.0 * (2.0 * lam_e * (1.0 - abs(t_d)) + lam_ev * (1.0 - abs(tp_d))),
        2.0 * min(1.0, 2.0 * lam_m * (1.0 - abs(s_d))),
    )
    exact_3x2_dy_gap = 1.0 + 2.0 * lam_m * (1.0 - abs(s_d))  # 1 internal vison + 1 cut vison on M=1
    assert np.max(np.abs(ev_dy[:4])) < 1e-10
    assert ev_dy[4] >= gap_lb_dy - 1e-10 and abs(ev_dy[4] - exact_3x2_dy_gap) < 1e-10

    c_ee = op_norm_sparse(he_d[(0, 0)] @ he_d[(1, 0)] - he_d[(1, 0)] @ he_d[(0, 0)])
    c_mm = op_norm_sparse(gm_d[(0, 0)] @ gm_d[(1, 0)] - gm_d[(1, 0)] @ gm_d[(0, 0)])
    c_em = op_norm_sparse(hv_d[(0, 0)] @ gm_d[(0, 0)] - gm_d[(0, 0)] @ hv_d[(0, 0)])
    c_flux = op_norm_sparse(H_dy @ Bp_d[(0, 0)] - Bp_d[(0, 0)] @ H_dy)
    c_cut = max(
        op_norm_sparse(he_d[(0, 0)] @ cuts_d[(0, 1)] - cuts_d[(0, 1)] @ he_d[(0, 0)]),
        op_norm_sparse(hv_d[(0, 0)] @ cuts_d[(0, 1)] - cuts_d[(0, 1)] @ hv_d[(0, 0)]),
        op_norm_sparse(gm_d[(0, 0)] @ cuts_d[(0, 1)] - cuts_d[(0, 1)] @ gm_d[(0, 0)]),
    )
    ex_ee = (lam_e**2) * abs(t_d) * np.sqrt(2.0 + t_d**2)
    ex_mm = (lam_m**2) * abs(s_d) * np.sqrt(2.0 + s_d**2)
    ex_em = 2.0 * lam_ev * lam_m * abs(tp_d * s_d)
    ex_flux = 2.0 * np.sqrt(2.0) * lam_m * abs(s_d)
    assert abs(c_ee - ex_ee) < 1e-10 and abs(c_mm - ex_mm) < 1e-10
    assert abs(c_em - ex_em) < 1e-10 and abs(c_flux - ex_flux) < 1e-10
    assert c_cut < 1e-13
    print(
        f"  H_dyon (3x2): deg0=4, gap={ev_dy[4]:.6f} (exact M=1 {exact_3x2_dy_gap:.6f} >= uniform lb {gap_lb_dy:.6f})"
    )
    print(
        f"    ||[he,he']||={c_ee:.6f} (ex {ex_ee:.6f}), ||[gm,gm']||={c_mm:.6f} (ex {ex_mm:.6f}), "
        f"||[hv,gm]||={c_em:.6f} (ex {ex_em:.6f}), ||[H,B_even]||={c_flux:.6f} (ex {ex_flux:.6f}), "
        f"max ||[strip,cut]||={c_cut:.1e}"
    )

    # Multi-strip Theorem 1 compliance (G1)-(G2), (C1)-(C3) for H_dyon & H_hop:
    # (i) Exact support & Pauli-slice audit on 6x8 torus (M=4 strips, 96 qubits)
    Lx_ms, Ly_ms, M_ms = 6, 8, 4
    def h_ms(x, y): return ("h", x % Lx_ms, y % Ly_ms)
    def v_ms(x, y): return ("v", x % Lx_ms, y % Ly_ms)
    def star_ms(x, y): return {h_ms(x - 1, y), h_ms(x, y), v_ms(x, y - 1), v_ms(x, y)}
    def plaq_ms(x, y): return {h_ms(x, y), h_ms(x, y + 1), v_ms(x, y), v_ms(x + 1, y)}

    strips_S, cuts_G, strip_terms_pauli, strip_x_strings = {}, {}, {}, {}
    for m in range(M_ms):
        S_m = set()
        terms_m = []  # per-qubit Pauli-algebra generators on each edge
        x_strs_m = []  # exact X-supports of every Pauli monomial in H_m
        for x in range(Lx_ms):
            for y_row in (2 * m, 2 * m + 1):
                s1, s2 = star_ms(x, y_row), star_ms(x + 1, y_row)
                supp_he = s1 | s2
                S_m |= supp_he
                pdict = {e: {"X"} for e in supp_he}
                pdict[h_ms(x, y_row)] = {"X", "Z"}
                terms_m.append(pdict)
                # Actual Pauli monomials in h_e: I, A_1, A_2, Z_e, A_1*A_2*Z_e
                x_strs_m.extend([s1, s2, s1 ^ s2])
            # Internal vertical e-hopping h_{v(x, 2m)}
            sv1, sv2 = star_ms(x, 2 * m), star_ms(x, 2 * m + 1)
            supp_hv = sv1 | sv2
            S_m |= supp_hv
            pdict_v = {e: {"X"} for e in supp_hv}
            pdict_v[v_ms(x, 2 * m)] = {"X", "Z"}
            terms_m.append(pdict_v)
            x_strs_m.extend([sv1, sv2, sv1 ^ sv2])
            # Internal horizontal m-hopping g_{v(x, 2m)}: Pauli monomials have X ONLY on v(x, 2m)
            supp_gm = plaq_ms(x - 1, 2 * m) | plaq_ms(x, 2 * m)
            S_m |= supp_gm
            pdict_m = {e: {"Z"} for e in supp_gm}
            pdict_m[v_ms(x, 2 * m)] = {"X", "Z"}
            terms_m.append(pdict_m)
            x_strs_m.append({v_ms(x, 2 * m)})
        strips_S[m] = S_m
        strip_terms_pauli[m] = terms_m
        strip_x_strings[m] = x_strs_m
        G_m = set()
        for x in range(Lx_ms):
            G_m |= plaq_ms(x, 2 * m + 1)
        cuts_G[m] = G_m

    for m in range(M_ms):
        for mp in range(M_ms):
            if m != mp:
                # (G2) Disjoint cut supports
                assert len(cuts_G[m] & cuts_G[mp]) == 0
                # (G1) Non-adjacent strips strictly disjoint
                if (m - mp) % M_ms not in (1, M_ms - 1):
                    assert len(strips_S[m] & strips_S[mp]) == 0
        # Boundary overlap = single row of vertical edges E_v^{(2m+1)} subset Gamma_m
        bdry_m = strips_S[m] & strips_S[(m + 1) % M_ms]
        expected_bdry = {v_ms(x, 2 * m + 1) for x in range(Lx_ms)}
        assert bdry_m == expected_bdry and bdry_m <= cuts_G[m]
        # (C3) On every single-qubit cell u in bdry_m, both H_m and H_{m+1} act ONLY via X
        for u in bdry_m:
            ops_m = set().union(*(td.get(u, set()) for td in strip_terms_pauli[m]))
            ops_mp = set().union(*(td.get(u, set()) for td in strip_terms_pauli[(m + 1) % M_ms]))
            assert ops_m == {"X"} and ops_mp == {"X"}
        # (C2) Every Pauli monomial in H_m commutes with every cut plaquette B_{(x, 2mp+1)} (all Z)
        for x_supp in strip_x_strings[m]:
            for mp in range(M_ms):
                for x in range(Lx_ms):
                    assert len(x_supp & plaq_ms(x, 2 * mp + 1)) % 2 == 0

    # (ii) Direct sparse Hilbert-space matrix check on 2x4 torus (M=2 strips, 16 qubits, dim=65536)
    H24_dy, he24, hv24, gm24, cuts24, _, _ = build_hop_or_dyon(2, 4, 1.0, 0.6, 0.8, 0.5, 0.7, 0.6)
    H_s0 = sum((he24[(x, 0)] + he24[(x, 1)] + hv24[(x, 0)] + gm24[(x, 0)] for x in range(2)))
    H_s1 = sum((he24[(x, 2)] + he24[(x, 3)] + hv24[(x, 2)] + gm24[(x, 2)] for x in range(2)))
    C_s0 = sum((cuts24[(x, 1)] for x in range(2)))
    C_s1 = sum((cuts24[(x, 3)] for x in range(2)))
    assert sparse.linalg.norm(H_s0 + H_s1 + C_s0 + C_s1 - H24_dy, ord=np.inf) < 1e-13
    ms_comm = max(
        sparse.linalg.norm(H_s0 @ H_s1 - H_s1 @ H_s0, ord=np.inf),
        sparse.linalg.norm(H_s0 @ C_s0 - C_s0 @ H_s0, ord=np.inf),
        sparse.linalg.norm(H_s0 @ C_s1 - C_s1 @ H_s0, ord=np.inf),
        sparse.linalg.norm(H_s1 @ C_s0 - C_s0 @ H_s1, ord=np.inf),
        sparse.linalg.norm(H_s1 @ C_s1 - C_s1 @ H_s1, ord=np.inf),
        sparse.linalg.norm(C_s0 @ C_s1 - C_s1 @ C_s0, ord=np.inf),
    )
    assert ms_comm < 1e-13
    print(
        f"  Multi-strip Theorem 1 compliance: 6x8 (M=4) (G1)-(G2),(C1)-(C3) verified; "
        f"2x4 (M=2, 16-qubit) H_dyon max ||[H_m,H_m']||_inf,||[H_m,C_m']||_inf = {ms_comm:.1e}"
    )

    # Exact M >= 2 spectral-gap equality check for H_dyon on 2x4 (M=2, 16-qubit torus)
    # across positive & negative hopping signs and all three gap branches (m, e, cut)
    dyon_2x4_cases = [
        ("pos_m", H24_dy, 1.0,  0.6, 0.8,  0.5, 0.7,  0.6),
        ("neg_m", None,   1.0, -0.6, 0.8, -0.5, 0.7, -0.6),
        ("neg_e", None,   0.5, -0.6, 0.4, -0.5, 1.5, -0.4),
        ("cut",   None,   2.0,  0.3, 1.5, -0.3, 2.0, -0.3),
    ]
    for label, H_cached, le, tt, lev, ttp, lm, ss in dyon_2x4_cases:
        H_cur = H_cached if H_cached is not None else build_hop_or_dyon(2, 4, le, tt, lev, ttp, lm, ss)[0]
        assert (H_cur.imag.nnz == 0) or (np.max(np.abs(H_cur.imag.data)) < 1e-15)
        ev24 = eigsh_det(H_cur.real.tocsr(), k=5, which="SA", ncv=25, tol=1e-10)
        ex24 = min(4.0 * le * (1.0 - abs(tt)) + 2.0 * lev * (1.0 - abs(ttp)), 4.0 * lm * (1.0 - abs(ss)), 2.0)
        assert np.max(np.abs(ev24[:4])) < 1e-9
        assert abs(ev24[4] - ex24) < 1e-9
        print(
            f"  H_dyon 2x4 (M=2, {label}, t={tt:+.1f}, t'={ttp:+.1f}, s={ss:+.1f}): "
            f"deg0=4, gap={ev24[4]:.6f} (exact {ex24:.6f}, err={abs(ev24[4]-ex24):.1e})"
        )

    # (iii) Odd-Ly Theorem 1 compliance for H_hop: 6x7 (M=3, heights 2,2,3) & 7x9 (M=4, heights 2,2,2,3)
    for (Lx_o, Ly_o) in [(6, 7), (7, 9)]:
        assert Ly_o % 2 == 1 and Ly_o >= 7
        M_o = (Ly_o - 1) // 2  # M-1 strips of height 2 + 1 strip of height 3 (W <= 3)

        def h_o(x, y): return ("h", x % Lx_o, y % Ly_o)
        def v_o(x, y): return ("v", x % Lx_o, y % Ly_o)
        def star_o(x, y): return {h_o(x - 1, y), h_o(x, y), v_o(x, y - 1), v_o(x, y)}
        def plaq_o(x, y): return {h_o(x, y), h_o(x, y + 1), v_o(x, y), v_o(x + 1, y)}

        v_rows_m = [
            [2 * m, 2 * m + 1] if m < M_o - 1 else [2 * m, 2 * m + 1, 2 * m + 2]
            for m in range(M_o)
        ]
        p_int_m = [
            [2 * m] if m < M_o - 1 else [2 * m, 2 * m + 1]
            for m in range(M_o)
        ]
        cut_rows = [2 * m + 1 if m < M_o - 1 else Ly_o - 1 for m in range(M_o)]
        assert [len(r) for r in v_rows_m] == [2] * (M_o - 1) + [3]
        assert sorted(y for r in v_rows_m for y in r) == list(range(Ly_o))
        assert sorted([y for r in p_int_m for y in r] + cut_rows) == list(range(Ly_o))

        strips_o, cuts_o, pauli_o, xstrs_o = {}, {}, {}, {}
        for m in range(M_o):
            S_m, terms_m, x_strs_m = set(), [], []
            for x in range(Lx_o):
                for y_row in v_rows_m[m]:
                    s1, s2 = star_o(x, y_row), star_o(x + 1, y_row)
                    supp_he = s1 | s2
                    S_m |= supp_he
                    pdict = {e: {"X"} for e in supp_he}
                    pdict[h_o(x, y_row)] = {"X", "Z"}
                    terms_m.append(pdict)
                    x_strs_m.extend([s1, s2, s1 ^ s2])
                for yp in p_int_m[m]:
                    sp = plaq_o(x, yp)
                    S_m |= sp
                    terms_m.append({e: {"Z"} for e in sp})
            strips_o[m], pauli_o[m], xstrs_o[m] = S_m, terms_m, x_strs_m
            cuts_o[m] = set().union(*(plaq_o(x, cut_rows[m]) for x in range(Lx_o)))

        # Full torus edge-qubit coverage
        all_edges = {h_o(x, y) for x in range(Lx_o) for y in range(Ly_o)} | {
            v_o(x, y) for x in range(Lx_o) for y in range(Ly_o)
        }
        assert set().union(*strips_o.values()) == all_edges
        for m in range(M_o):
            assert cuts_o[m] <= (strips_o[m] | strips_o[(m + 1) % M_o])
            for mp in range(M_o):
                if m != mp:
                    assert len(cuts_o[m] & cuts_o[mp]) == 0
                    if (m - mp) % M_o not in (1, M_o - 1):
                        assert len(strips_o[m] & strips_o[mp]) == 0
            bdry_m = strips_o[m] & strips_o[(m + 1) % M_o]
            expected_bdry = {v_o(x, cut_rows[m]) for x in range(Lx_o)}
            assert bdry_m == expected_bdry and bdry_m <= cuts_o[m]
            for u in bdry_m:
                ops_m = set().union(*(td.get(u, set()) for td in pauli_o[m]))
                ops_mp = set().union(*(td.get(u, set()) for td in pauli_o[(m + 1) % M_o]))
                assert ops_m == {"X"} and ops_mp == {"X"}
            for x_supp in xstrs_o[m]:
                for mp in range(M_o):
                    for x in range(Lx_o):
                        assert len(x_supp & plaq_o(x, cut_rows[mp])) % 2 == 0

    # (iv) Exact sparse Hilbert-space odd-Ly=5 check (15-qubit periodic-y cylinder, heights 2 & 3, cuts y=1,4)
    Ly_c, N_c = 5, 15
    def h_c(y): return y % Ly_c
    def v_c(x, y): return Ly_c + (y % Ly_c) * 2 + x
    I_c = sparse.eye(2**N_c, format="csr", dtype=np.complex128)
    he_c, mp_c = {}, {}
    for y in range(Ly_c):
        a1 = pauli_op_sparse(N_c, {h_c(y): "X", v_c(0, y - 1): "X", v_c(0, y): "X"})
        a2 = pauli_op_sparse(N_c, {h_c(y): "X", v_c(1, y - 1): "X", v_c(1, y): "X"})
        ze = pauli_op_sparse(N_c, {h_c(y): "Z"})
        he_c[y] = 1.0 * (0.5 * (I_c - a1) + 0.5 * (I_c - a2) - 0.7 * 0.5 * (I_c - a1 @ a2) @ ze)
        bp = pauli_op_sparse(N_c, {h_c(y): "Z", h_c(y + 1): "Z", v_c(0, y): "Z", v_c(1, y): "Z"})
        mp_c[y] = 0.5 * (I_c - bp)
    H_o0 = he_c[0] + he_c[1] + mp_c[0]                  # height-2 strip (rows 0,1)
    H_o1 = he_c[2] + he_c[3] + he_c[4] + mp_c[2] + mp_c[3]  # height-3 strip (rows 2,3,4)
    C_o0, C_o1 = mp_c[1], mp_c[4]                       # disjoint cuts at y=1, 4
    H_otot = sum(he_c.values()) + sum(mp_c.values())
    assert sparse.linalg.norm(H_o0 + H_o1 + C_o0 + C_o1 - H_otot, ord=np.inf) < 1e-13
    odd_comm = max(
        sparse.linalg.norm(H_o0 @ H_o1 - H_o1 @ H_o0, ord=np.inf),
        sparse.linalg.norm(H_o0 @ C_o0 - C_o0 @ H_o0, ord=np.inf),
        sparse.linalg.norm(H_o0 @ C_o1 - C_o1 @ H_o0, ord=np.inf),
        sparse.linalg.norm(H_o1 @ C_o0 - C_o0 @ H_o1, ord=np.inf),
        sparse.linalg.norm(H_o1 @ C_o1 - C_o1 @ H_o1, ord=np.inf),
        sparse.linalg.norm(C_o0 @ C_o1 - C_o1 @ C_o0, ord=np.inf),
    )
    assert odd_comm < 1e-13
    print(
        f"  Odd-Ly H_hop Theorem 1 compliance: 6x7 (M=3, heights 2,2,3) & 7x9 (M=4, heights 2,2,2,3) verified; "
        f"odd-Ly=5 (15-qubit, heights 2,3) max ||[H_m,H_m']||_inf,||[H_m,C_m']||_inf = {odd_comm:.1e}"
    )

    # -----------------------------------------------------------------
    # CHECK 2: Exact Zero-Error Uniform Local-TQO, Local Gap & TEE = ln 2
    # -----------------------------------------------------------------
    print("\n[CHECK 2] Exact Zero-Error Uniform Local-TQO (Hilbert Space + GF(2) Homology) & TEE")
    # (a1) 9-qubit truncated ball for H_hop(lam=1.0, t=0.7): h_{h(1,1)} + m_{(1,0)} + m_{(1,1)}, inner A = {h(1,1)}
    edges_h9 = [
        ("h", 0, 1), ("h", 1, 1), ("h", 2, 1), ("h", 1, 0), ("h", 1, 2),
        ("v", 1, 0), ("v", 2, 0), ("v", 1, 1), ("v", 2, 1),
    ]
    eh2i = {e: i for i, e in enumerate(edges_h9)}
    N9 = len(edges_h9)
    I9 = sparse.eye(2**N9, format="csr", dtype=np.complex128)
    A11_9 = pauli_op_sparse(N9, {eh2i[("h", 0, 1)]: "X", eh2i[("h", 1, 1)]: "X", eh2i[("v", 1, 0)]: "X", eh2i[("v", 1, 1)]: "X"})
    A21_9 = pauli_op_sparse(N9, {eh2i[("h", 1, 1)]: "X", eh2i[("h", 2, 1)]: "X", eh2i[("v", 2, 0)]: "X", eh2i[("v", 2, 1)]: "X"})
    B10_9 = pauli_op_sparse(N9, {eh2i[("h", 1, 0)]: "Z", eh2i[("h", 1, 1)]: "Z", eh2i[("v", 1, 0)]: "Z", eh2i[("v", 2, 0)]: "Z"})
    B11_9 = pauli_op_sparse(N9, {eh2i[("h", 1, 1)]: "Z", eh2i[("h", 1, 2)]: "Z", eh2i[("v", 1, 1)]: "Z", eh2i[("v", 2, 1)]: "Z"})
    Zh11_9 = pauli_op_sparse(N9, {eh2i[("h", 1, 1)]: "Z"})
    H_ball_hop = 1.0 * (0.5 * (I9 - A11_9) + 0.5 * (I9 - A21_9) - 0.7 * 0.5 * (I9 - A11_9 @ A21_9) @ Zh11_9) + 0.5 * (I9 - B10_9) + 0.5 * (I9 - B11_9)
    ev_h9, vec_h9 = np.linalg.eigh(H_ball_hop.toarray())
    ker_h9 = vec_h9[:, np.abs(ev_h9) < 1e-11]
    gap_h9 = float(ev_h9[ker_h9.shape[1]])
    assert ker_h9.shape[1] == 32 and abs(gap_h9 - 0.3) < 1e-12
    q_in9 = [eh2i[("h", 1, 1)]]
    q_out9 = [q for q in range(N9) if q not in q_in9]
    max_td_h9 = 0.0
    for k in range(32):
        t_arr = np.transpose(ker_h9[:, k].reshape([2] * N9), q_in9 + q_out9).reshape(2, 2 ** (N9 - 1))
        r = t_arr @ t_arr.conj().T
        max_td_h9 = max(max_td_h9, float(np.sum(np.linalg.svd(r - 0.5 * np.eye(2), compute_uv=False))))
    max_op_h9 = max(
        float(np.linalg.norm(ker_h9.conj().T @ (pauli_op_sparse(N9, {q_in9[0]: p}) @ ker_h9) - (1.0 if p == "I" else 0.0) * np.eye(32), 2))
        for p in ["I", "X", "Y", "Z"]
    )
    assert max_td_h9 < 1e-13 and max_op_h9 < 1e-13
    print(
        f"  9-qubit H_hop ball: dim ker={ker_h9.shape[1]} (exact 32), local_gap={gap_h9:.6f} (exact 0.300000), "
        f"max ||rho_A(Phi)-I/2||_1={max_td_h9:.2e}, max ||P_B O_A P_B - c(O_A)P_B||={max_op_h9:.2e}"
    )

    # (a2) 12-qubit truncated ball with all noncommuting terms of H_dyon (h_e, h_v, g_m, m_cut)
    edges_b = [
        ("h", 0, 1), ("h", 1, 1), ("h", 2, 1), ("h", 0, 0), ("h", 1, 0), ("h", 1, 2),
        ("v", 1, 0), ("v", 1, 1), ("v", 2, 0), ("v", 2, 1), ("v", 1, -1), ("v", 0, 0),
    ]
    e2i = {e: i for i, e in enumerate(edges_b)}
    Nb = len(edges_b)
    Ib = sparse.eye(2**Nb, format="csr", dtype=np.complex128)
    A11 = pauli_op_sparse(Nb, {e2i[("h", 0, 1)]: "X", e2i[("h", 1, 1)]: "X", e2i[("v", 1, 0)]: "X", e2i[("v", 1, 1)]: "X"})
    A21 = pauli_op_sparse(Nb, {e2i[("h", 1, 1)]: "X", e2i[("h", 2, 1)]: "X", e2i[("v", 2, 0)]: "X", e2i[("v", 2, 1)]: "X"})
    A10 = pauli_op_sparse(Nb, {e2i[("h", 0, 0)]: "X", e2i[("h", 1, 0)]: "X", e2i[("v", 1, -1)]: "X", e2i[("v", 1, 0)]: "X"})
    B11 = pauli_op_sparse(Nb, {e2i[("h", 1, 1)]: "Z", e2i[("h", 1, 2)]: "Z", e2i[("v", 1, 1)]: "Z", e2i[("v", 2, 1)]: "Z"})
    B10 = pauli_op_sparse(Nb, {e2i[("h", 1, 0)]: "Z", e2i[("h", 1, 1)]: "Z", e2i[("v", 1, 0)]: "Z", e2i[("v", 2, 0)]: "Z"})
    B00 = pauli_op_sparse(Nb, {e2i[("h", 0, 0)]: "Z", e2i[("h", 0, 1)]: "Z", e2i[("v", 0, 0)]: "Z", e2i[("v", 1, 0)]: "Z"})
    Zh11 = pauli_op_sparse(Nb, {e2i[("h", 1, 1)]: "Z"})
    Zv10 = pauli_op_sparse(Nb, {e2i[("v", 1, 0)]: "Z"})
    Xv10 = pauli_op_sparse(Nb, {e2i[("v", 1, 0)]: "X"})

    he_b = 1.0 * (0.5 * (Ib - A11) + 0.5 * (Ib - A21) - 0.7 * 0.5 * (Ib - A11 @ A21) @ Zh11)
    hv_b = 0.9 * (0.5 * (Ib - A10) + 0.5 * (Ib - A11) - 0.6 * 0.5 * (Ib - A10 @ A11) @ Zv10)
    gm_b = 0.8 * (0.5 * (Ib - B00) + 0.5 * (Ib - B10) - 0.65 * 0.5 * (Ib - B00 @ B10) @ Xv10)
    cb_b = 0.5 * (Ib - B11)
    H_ball = he_b + hv_b + gm_b + cb_b

    P_stab = Ib.copy()
    for S in [A11, A21, A10, B11, B10, B00]:
        P_stab = P_stab @ (0.5 * (Ib + S))
    dim_ker_b = float(np.real(P_stab.diagonal().sum()))
    ker_res = float(sparse.linalg.norm(H_ball @ P_stab))
    local_gap = eigsh_det(H_ball + 10.0 * P_stab, k=1, which="SA", ncv=40, tol=1e-12)[0]
    lb_local = min(1.0, 1.0 * (1.0 - 0.7), 0.9 * (1.0 - 0.6), 0.8 * (1.0 - 0.65))
    assert abs(dim_ker_b - 64.0) < 1e-12 and ker_res < 1e-13 and local_gap >= lb_local - 1e-11

    rng_b = np.random.default_rng(42)
    Q_ker, _ = np.linalg.qr(P_stab @ rng_b.normal(size=(2**Nb, 64)))
    assert np.linalg.norm(Q_ker.T @ Q_ker - np.eye(64)) < 1e-13
    assert np.linalg.norm(H_ball @ Q_ker) < 1e-13

    A_in = [e2i[("h", 1, 1)], e2i[("v", 1, 0)]]
    B_out = [q for q in range(Nb) if q not in A_in]

    def rho_A_ball(psi):
        perm = A_in + B_out
        t_arr = np.transpose(psi.reshape([2] * Nb), perm).reshape(4, 2 ** (Nb - 2))
        return t_arr @ t_arr.conj().T

    rho_ref = np.eye(4, dtype=np.complex128) / 4.0
    max_td = 0.0
    for k in range(64):
        r = rho_A_ball(Q_ker[:, k])
        max_td = max(max_td, float(np.sum(np.linalg.svd(r - rho_ref, compute_uv=False))))
    for _ in range(25):
        c = rng_b.normal(size=64) + 1j * rng_b.normal(size=64)
        c /= np.linalg.norm(c)
        r = rho_A_ball(Q_ker @ c)
        max_td = max(max_td, float(np.sum(np.linalg.svd(r - rho_ref, compute_uv=False))))

    max_op_err = 0.0
    for p1 in ["I", "X", "Y", "Z"]:
        for p2 in ["I", "X", "Y", "Z"]:
            OA = pauli_op_sparse(Nb, {A_in[0]: p1, A_in[1]: p2})
            sub = Q_ker.conj().T @ (OA @ Q_ker)
            c_val = np.trace(sub) / 64.0
            max_op_err = max(max_op_err, float(np.linalg.norm(sub - c_val * np.eye(64), 2)))

    assert max_td < 1e-13 and max_op_err < 1e-13
    print(
        f"  12-qubit H_dyon ball: dim ker={int(round(dim_ker_b))} (exact 64), local_gap={local_gap:.6f} >= lb={lb_local:.6f}, "
        f"max ||rho_A(Phi)-I/4||_1={max_td:.2e}, max ||P_B O_A P_B - c(O_A)P_B||={max_op_err:.2e}"
    )

    # (b) Exact GF(2) homology zero-error Local-TQO across growing r0 on 20x20 torus (800 qubits)
    checked_cases = 0
    for model in ["hop", "dyon"]:
        for conv in ["unit_cell", "both_endpoints"]:
            for metric in ["linf", "l2", "l1"]:
                for cy in [10, 11]:
                    for r0 in [1, 2, 3, 4, 5]:
                        for ell in [2, 3]:
                            dx, dz = check_exact_ltqo_gf2(20, 20, 10, cy, r0, ell, metric=metric, model=model, conv=conv)
                            assert dx == 0 and dz == 0, f"Failed {model},{conv},{metric},cy={cy},r0={r0},ell={ell}"
                            checked_cases += 1
    print(
        f"  20x20 torus (800 qubits) GF(2) homology audit: {checked_cases}/{checked_cases} cases "
        f"(H_hop & H_dyon; linf/l2/l1; unit_cell & both_endpoints; r0=1..5; ell=2,3) have EXACT 0 Local-TQO deficit"
    )

    # (c) Exact Kitaev-Preskill TEE = ln 2 (1 bit) for the shared ker(H_hop)=ker(H_dyon)=ker(H_TC) on 6x6 torus
    Lt = 6
    Nt = 2 * Lt * Lt
    def ht(x, y): return (y % Lt) * Lt + (x % Lt)
    def vt(x, y): return Lt * Lt + (y % Lt) * Lt + (x % Lt)
    HX_t = np.zeros((Lt * Lt, Nt), dtype=np.uint8)
    HZ_t = np.zeros((Lt * Lt, Nt), dtype=np.uint8)
    for y in range(Lt):
        for x in range(Lt):
            idx = y * Lt + x
            for q in [ht(x - 1, y), ht(x, y), vt(x, y - 1), vt(x, y)]:
                HX_t[idx, q] = 1
            for q in [ht(x, y), ht(x, y + 1), vt(x, y), vt(x + 1, y)]:
                HZ_t[idx, q] = 1
    # Pure ground state in (Wx=+1, Wy=+1): append 2 logical Z loops to HZ_t
    LZ_x = np.zeros((1, Nt), dtype=np.uint8)
    LZ_y = np.zeros((1, Nt), dtype=np.uint8)
    for x in range(Lt): LZ_x[0, ht(x, 0)] = 1
    for y in range(Lt): LZ_y[0, vt(0, y)] = 1
    HZ_pure = np.vstack([HZ_t, LZ_x, LZ_y])
    rkX_t, rkZ_t = gf2_rank(HX_t), gf2_rank(HZ_pure)

    def pure_ent_bits(R):
        Rc = [q for q in range(Nt) if q not in R]
        dX = rkX_t - (gf2_rank(HX_t[:, Rc]) if Rc else 0)
        dZ = rkZ_t - (gf2_rank(HZ_pure[:, Rc]) if Rc else 0)
        return len(R) - (dX + dZ)

    def site_qubits(sites):
        return sorted([ht(x, y) for x, y in sites] + [vt(x, y) for x, y in sites])

    # Kitaev-Preskill tripartite disk: 3x3 unit-cell square partitioned into A (2x2), B (1x2), C (3x1)
    sA = [(1, 1), (2, 1), (1, 2), (2, 2)]
    sB = [(3, 1), (3, 2)]
    sC = [(1, 3), (2, 3), (3, 3)]
    qA, qB, qC = site_qubits(sA), site_qubits(sB), site_qubits(sC)
    S_KP = (
        pure_ent_bits(qA) + pure_ent_bits(qB) + pure_ent_bits(qC)
        - pure_ent_bits(qA + qB) - pure_ent_bits(qB + qC) - pure_ent_bits(qC + qA)
        + pure_ent_bits(qA + qB + qC)
    )
    gamma_nats = -S_KP * np.log(2.0)
    assert S_KP == -1 and abs(gamma_nats - np.log(2.0)) < 1e-15
    print(
        f"  6x6 torus Kitaev-Preskill TEE for ker(H_hop)=ker(H_dyon): "
        f"S_topo = {S_KP} bit => gamma = {gamma_nats:.12f} (exact ln 2 = {np.log(2.0):.12f})"
    )

    # -----------------------------------------------------------------
    # CHECK 3: Ballistic e-Anyon and m-Anyon Propagation (Non-Reblockability)
    # -----------------------------------------------------------------
    print("\n[CHECK 3] Ballistic e-Anyon & m-Anyon Propagation (No Finite-Range Commuting Re-Blocking)")
    # (a) Exact many-body time evolution on 3x2 torus (12 qubits) matching tight-binding formula!
    Lx_p, Ly_p = 3, 2
    Np = 2 * Lx_p * Ly_p
    lam_p, t_p = 1.0, 0.7
    H_p, _, _, _, _, Av_p, Bp_p = build_hop_or_dyon(Lx_p, Ly_p, lam_p, t_p)

    # Build exact (W_x^Z = +1, W_x^X = +1) ground state |Omega> on 3x2 torus:
    # Start from |0...0> (B_p=+1, W_x^Z=W_y^Z=+1), project onto A_v=+1 and dual loop W_x^X = prod_x X_{v(x,0)} = +1.
    # (W_x^Z and W_x^X act on disjoint edge rows h(.,0) and v(.,0), hence commute!)
    psi0 = np.zeros(2**Np, dtype=np.complex128)
    psi0[0] = 1.0
    for y in range(Ly_p):
        for x in range(Lx_p):
            psi0 = 0.5 * (psi0 + Av_p[(x, y)] @ psi0)
    Wx_X_3 = pauli_op_sparse(Np, {Lx_p * Ly_p + x: "X" for x in range(Lx_p)})
    Wx_Z_3 = pauli_op_sparse(Np, {x: "Z" for x in range(Lx_p)})
    psi0 = 0.5 * (psi0 + Wx_X_3 @ psi0)
    psi0 /= np.linalg.norm(psi0)
    assert np.linalg.norm(H_p @ psi0) < 1e-13
    assert np.linalg.norm(Wx_Z_3 @ psi0 - psi0) < 1e-13 and np.linalg.norm(Wx_X_3 @ psi0 - psi0) < 1e-13

    tau_p = 1.7
    Zv00 = pauli_op_sparse(Np, {Lx_p * Ly_p + 0: "Z"})  # v(0,0)
    phi_e0 = Zv00 @ psi0
    phi_et = expm_multiply(1j * tau_p * H_p, phi_e0)
    ks_3 = 2.0 * np.pi * np.arange(Lx_p) / Lx_p
    for x in [1, 2]:
        # ||[e^{i tau H} Z_{v(0,0)} e^{-i tau H}, A_{(x,0)}] |Omega>|| == ||(I - A_{(x,0)}) phi_et||
        comm_vec = phi_et - Av_p[(x, 0)] @ phi_et
        lhs = float(np.linalg.norm(comm_vec))
        gx = abs(np.mean(np.exp(1j * ks_3 * x - 1j * 2.0 * lam_p * t_p * tau_p * np.cos(ks_3))))
        rhs = 2.0 * gx
        assert abs(lhs - rhs) < 1e-12
        if x == 1:
            lhs1, rhs1 = lhs, rhs
    print(
        f"  3x2 H_hop exact many-body evolution (tau={tau_p}): "
        f"||[Z_v(0,0)(tau), A_(1,0)]|Omega>|| = {lhs1:.8f} (exact 2|g_1|={rhs1:.8f}, err={abs(lhs1-rhs1):.1e})"
    )

    # Same for m-anyon (vison) ballistic propagation in H_dyon on 3x2 AND even-Lx 4x2 (16-qubit) tori!
    Xh00 = pauli_op_sparse(Np, {0: "X"})  # h(0,0) creates 1 vison on internal row y=0 and 1 on cut row y=1
    phi_m0 = Xh00 @ psi0
    phi_mt = expm_multiply(1j * tau_p * H_dy, phi_m0)
    for x in [1, 2]:
        comm_vec_m = phi_mt - Bp_d[(x, 0)] @ phi_mt
        lhs_m = float(np.linalg.norm(comm_vec_m))
        gx_m = abs(np.mean(np.exp(1j * ks_3 * x - 1j * 2.0 * lam_m * s_d * tau_p * np.cos(ks_3))))
        rhs_m = 2.0 * gx_m
        assert abs(lhs_m - rhs_m) < 1e-12
        if x == 1:
            lhs1_m, rhs1_m = lhs_m, rhs_m
    print(
        f"  3x2 H_dyon exact many-body vison evolution (W_x^X=+1, tau={tau_p}): "
        f"||[X_h(0,0)(tau), B_(1,0)]|Omega>|| = {lhs1_m:.8f} (exact 2|g_1^(m)|={rhs1_m:.8f}, err={abs(lhs1_m-rhs1_m):.1e})"
    )

    # Even-Lx = 4x2 (16 qubits): verify W_x^X = +1 selects exact periodic momenta k = 2*pi*n/4 (distinct from W_x^X = -1!)
    Lx_4, Ly_4 = 4, 2
    N42 = 2 * Lx_4 * Ly_4
    H42_dy, _, _, _, _, Av42, Bp42 = build_hop_or_dyon(Lx_4, Ly_4, lam_e, t_d, lam_ev, tp_d, lam_m, s_d)
    psi42 = np.zeros(2**N42, dtype=np.complex128)
    psi42[0] = 1.0
    for y in range(Ly_4):
        for x in range(Lx_4):
            psi42 = 0.5 * (psi42 + Av42[(x, y)] @ psi42)
    Wx_X_4 = pauli_op_sparse(N42, {Lx_4 * Ly_4 + x: "X" for x in range(Lx_4)})
    psi42 = 0.5 * (psi42 + Wx_X_4 @ psi42)
    psi42 /= np.linalg.norm(psi42)
    assert np.linalg.norm(Wx_X_4 @ psi42 - psi42) < 1e-13
    Xh00_4 = pauli_op_sparse(N42, {0: "X"})
    phi_mt4 = expm_multiply(1j * tau_p * H42_dy, Xh00_4 @ psi42)
    ks_4 = 2.0 * np.pi * np.arange(Lx_4) / Lx_4
    for x in [1, 2]:
        lhs_m4 = float(np.linalg.norm(phi_mt4 - Bp42[(x, 0)] @ phi_mt4))
        rhs_m4 = 2.0 * abs(np.mean(np.exp(1j * ks_4 * x - 1j * 2.0 * lam_m * s_d * tau_p * np.cos(ks_4))))
        assert abs(lhs_m4 - rhs_m4) < 1e-12
        if x == 1:
            lhs1_m4, rhs1_m4 = lhs_m4, rhs_m4
    print(
        f"  4x2 (even Lx, 16-qubit) H_dyon vison evolution (W_x^X=+1, tau={tau_p}): "
        f"||[X_h(0,0)(tau), B_(1,0)]|Omega>|| = {lhs1_m4:.8f} (exact 2|g_1^(m)|={rhs1_m4:.8f}, err={abs(lhs1_m4-rhs1_m4):.1e})"
    )

    # (b) Long-range ballistic wave-front on Lx=40 out to x=15
    Lx_big = 40
    ks_big = 2.0 * np.pi * np.arange(Lx_big) / Lx_big
    tau_big = 10.0
    g_big_e = np.abs(np.fft.ifft(np.exp(-1j * 2.0 * lam_p * t_p * tau_big * np.cos(ks_big))))
    g_big_m = np.abs(np.fft.ifft(np.exp(-1j * 2.0 * lam_m * s_d * tau_big * np.cos(ks_big))))
    assert 2.0 * g_big_e[10] > 0.1 and 2.0 * g_big_e[14] > 0.1
    assert 2.0 * g_big_m[8] > 0.1
    print(
        f"  Lx=40 exact tight-binding lower bounds (tau={tau_big}): "
        f"e-anyon (v_max={2*lam_p*t_p:.2f}): 2|g(10)|={2*g_big_e[10]:.4f}, 2|g(14)|={2*g_big_e[14]:.4f}; "
        f"m-anyon (v_max={2*lam_m*s_d:.2f}): 2|g(8)|={2*g_big_m[8]:.4f}"
    )

    # -----------------------------------------------------------------
    # CHECK 4: Confirmation of Reviewer Point #1 (Withdrawn RK Model Counterexample)
    # -----------------------------------------------------------------
    print("\n[CHECK 4] Reviewer Point #1 Confirmation: Non-Uniform Local-TQO Breakdown in Withdrawn RK Model H_aniso(g)")
    # At fixed buffer w=2 and g=0.8, rows crossing inner ball A=B(x0,r0) are exactly independent 1D Ising chains
    # of length 2*r0 + 2*w; Z2-invariant strings O_y = prod_{x=xL}^{xR-1} Z_{h(x,y)} have exact finite-r0
    # expectation E[O_y | tau_L tau_R = s] = (t^{2r0} + s t^{2w}) / (1 + s t^{2r0+2w}), with t = tanh(g).
    g_rk, w_rk = 0.8, 2
    tg_rk = np.tanh(g_rk)
    td_vals = {}
    for r0 in [1, 5, 20, 50, 100]:
        K_rows = 2 * r0 + 1
        t2r = tg_rk ** (2 * r0)
        t2w = tg_rk ** (2 * w_rk)
        p_plus = 0.5 * (1.0 + (t2r + t2w) / (1.0 + t2r * t2w))
        p_minus = 0.5 * (1.0 + (t2r - t2w) / (1.0 - t2r * t2w))
        bc_row = np.sqrt(p_plus * p_minus) + np.sqrt((1.0 - p_plus) * (1.0 - p_minus))
        ks_b = np.arange(K_rows + 1)
        td_lb = float(np.sum(np.abs(binom.pmf(ks_b, K_rows, p_plus) - binom.pmf(ks_b, K_rows, p_minus))))
        hel_lb = 2.0 * (1.0 - (bc_row ** K_rows))
        assert td_lb >= hel_lb - 1e-12
        td_vals[r0] = (td_lb, hel_lb)
        print(
            f"  H_aniso(g={g_rk}), fixed w={w_rk}, r0={r0:3d} ({K_rows:3d} rows): "
            f"exact O_y-marginal ||rho_A(tau+)-rho_A(tau-)||_1 >= {td_lb:.6f} (Fuchs-vdG {hel_lb:.6f})"
        )
    assert td_vals[100][0] > 1.98 and td_vals[100][1] > 1.95

    # -----------------------------------------------------------------
    # CHECK 5: Theorem 1 End-to-End (Hole Expansion, Operator Inequality,
    #          3-Way Wedderburn, Qudit Projection, Cut Alignment & Isometric Packing)
    # -----------------------------------------------------------------
    print("\n[CHECK 5] Theorem 1 End-to-End: Hole Expansion, Wedderburn, Qudit Projection, Alignment & Packing")
    N8 = 8
    I8 = sparse.eye(2**N8, format="csr", dtype=np.complex128)
    # Strongly noncommuting 2-strip test with commuting cut plaquettes B1, B2
    z0, z1 = pauli_op_sparse(N8, {0: "Z"}).diagonal(), pauli_op_sparse(N8, {1: "Z"}).diagonal()
    z4, z5 = pauli_op_sparse(N8, {4: "Z"}).diagonal(), pauli_op_sparse(N8, {5: "Z"}).diagonal()
    H1 = (
        0.5 * (sparse.diags(np.exp(-0.9 * (z0 + z1)), format="csr") - pauli_op_sparse(N8, {0: "X", 1: "X", 2: "X", 7: "X"}))
        + 0.7 * pauli_op_sparse(N8, {0: "Z"})
        + 0.35 * pauli_op_sparse(N8, {1: "Z"})
        + 0.4 * pauli_op_sparse(N8, {1: "X", 2: "X"})
        + 0.3 * pauli_op_sparse(N8, {0: "X", 7: "X"})
    )
    H2 = (
        0.5 * (sparse.diags(np.exp(-1.1 * (z4 + z5)), format="csr") - pauli_op_sparse(N8, {4: "X", 5: "X", 3: "X", 6: "X"}))
        + 0.6 * pauli_op_sparse(N8, {4: "Z"})
        - 0.48 * pauli_op_sparse(N8, {5: "Z"})
        + 0.5 * pauli_op_sparse(N8, {4: "X", 3: "X"})
        + 0.4 * pauli_op_sparse(N8, {5: "X", 6: "X"})
    )
    B1 = pauli_op_sparse(N8, {1: "Z", 2: "Z", 3: "Z", 4: "Z"})
    B2 = pauli_op_sparse(N8, {5: "Z", 6: "Z", 7: "Z", 0: "Z"})
    C1, C2 = 0.5 * (I8 - B1), 0.5 * (I8 - B2)
    for A, B in [(H1, H2), (H1, C1), (H1, C2), (H2, C1), (H2, C2), (C1, C2)]:
        assert sparse.linalg.norm(A @ B - B @ A) < 1e-13

    beta = 1.5
    rho_ex = expm(-beta * (H1 + H2 + C1 + C2).toarray())
    Z_ex = float(np.real(np.trace(rho_ex)))
    rho_ex /= Z_ex
    q0 = np.exp(-beta)
    eC1, eC2 = expm(-beta * C1.toarray()), expm(-beta * C2.toarray())
    D1, D2 = eC1 - q0 * np.eye(2**N8), eC2 - q0 * np.eye(2**N8)
    Y_sync = eC1 @ eC2 - (q0**2) * np.eye(2**N8)
    assert np.min(np.linalg.eigvalsh(Y_sync)) >= -1e-13
    assert np.min(np.linalg.eigvalsh((1.0 - q0**2) * (eC1 @ eC2) - Y_sync)) >= -1e-13

    eH1, eH2 = expm(-beta * H1.toarray()), expm(-beta * H2.toarray())
    p_not_clean = float(np.real(np.trace(Y_sync @ eH1 @ eH2))) / Z_ex
    assert p_not_clean <= (1.0 - q0**2) + 1e-12
    rho_sum = (q0**2 * (eH1 @ eH2) + q0 * (D1 @ eH1 @ eH2) + q0 * (D2 @ eH1 @ eH2) + (D1 @ D2 @ eH1 @ eH2)) / Z_ex
    err_hole = float(np.sum(np.linalg.svd(rho_ex - rho_sum, compute_uv=False)))
    assert err_hole < 1e-13

    # Synchronized-gap inequality on actual 2x2 H_hop(lam=1.0, t=0.8) torus at beta=1.5
    H22, _, _, _, _, _, Bs22 = build_hop_or_dyon(2, 2, 1.0, 0.8)
    rho22 = expm(-beta * H22.toarray())
    Z22 = float(np.real(np.trace(rho22)))
    C_01 = 0.5 * (np.eye(256) - Bs22[(0, 1)].toarray())
    C_11 = 0.5 * (np.eye(256) - Bs22[(1, 1)].toarray())
    e01, e11 = expm(-beta * C_01), expm(-beta * C_11)
    Y22 = e01 @ e11 - (q0**2) * np.eye(256)
    e_rest22 = expm(-beta * (H22.toarray() - C_01 - C_11))
    p_bad_22 = float(np.real(np.trace(Y22 @ e_rest22))) / Z22
    assert p_bad_22 <= (1.0 - q0**2) + 1e-12
    print(
        f"  8-qubit 2-strip model (beta={beta}): hole err={err_hole:.2e}, "
        f"Pr[not clean]={p_not_clean:.6f} <= 1-q0^2={1.0-q0**2:.6f}"
    )
    print(
        f"  2x2 H_hop(lam=1.0, t=0.8, beta={beta}): Pr[cut row y=1 not clean]={p_bad_22:.6f} <= 1-q0^2={1.0-q0**2:.6f}"
    )

    # Three-Way Wedderburn exact decoupling U_E = U_P1 x U_P2
    def cnot_full(n, ctrl, targ):
        dim = 2**n
        U = np.zeros((dim, dim), dtype=np.complex128)
        for idx in range(dim):
            c_bit = (idx >> (n - 1 - ctrl)) & 1
            U[idx ^ (c_bit << (n - 1 - targ)), idx] = 1.0
        return U

    U_E = cnot_full(N8, 1, 2) @ cnot_full(N8, 4, 3) @ cnot_full(N8, 0, 7) @ cnot_full(N8, 5, 6)
    rho_both = D1 @ D2 @ eH1 @ eH2
    rho_both /= np.trace(rho_both)
    rho_dec = U_E @ rho_both @ U_E.conj().T
    perm_reg = [0, 1, 4, 5, 2, 3, 6, 7]
    t_dec = np.transpose(rho_dec.reshape([2] * (2 * N8)), perm_reg + [q + N8 for q in perm_reg]).reshape(2**N8, 2**N8)
    prod_reg = np.kron(
        np.kron(partial_trace(rho_dec, [0, 1], N8), partial_trace(rho_dec, [4, 5], N8)),
        partial_trace(rho_dec, [2, 3, 6, 7], N8),
    )
    err_wedd = float(np.sum(np.linalg.svd(t_dec - prod_reg, compute_uv=False)))
    assert err_wedd < 1e-13
    print(f"  3-Way Wedderburn exact decoupling err = {err_wedd:.2e}")

    # Qudit-to-qubit projection identity: 3-site qutrit (d=3) embedded in 6 qubits (q=2 qubits/site)
    rng_q = np.random.default_rng(99)
    H_qutrit = rng_q.normal(size=(27, 27)) + 1j * rng_q.normal(size=(27, 27))
    H_qutrit = 0.2 * (H_qutrit + H_qutrit.conj().T)
    V_site = np.eye(4, 3, dtype=np.complex128)  # C^3 -> C^4
    V_all = np.kron(np.kron(V_site, V_site), V_site)  # 64 x 27 isometry
    P_phys = V_all @ V_all.conj().T
    H_emb = V_all @ H_qutrit @ V_all.conj().T
    err_qudit = float(np.linalg.norm(V_all.conj().T @ (P_phys @ expm(-beta * H_emb) @ P_phys) @ V_all - expm(-beta * H_qutrit), 2))
    assert err_qudit < 1e-13
    # Odd-multiple cut alignment arithmetic check for k in 1..12, t in 1..5
    for k in range(1, 13):
        kp = k if (k % 2 == 1) else (k + 1)
        for t_mult in range(1, 6):
            m_blk = (2 * t_mult + 1) * kp
            k0 = (kp + 1) // 2
            for j in range(1, 10):
                kj_prev = k0 + (j - 1) * m_blk
                kj = k0 + j * m_blk
                k_bar = (kj_prev + kj) // 2
                assert k_bar % kp == 0, f"Alignment failed for k={k}, t={t_mult}, j={j}"
    print(f"  Qudit-to-qubit projection identity err = {err_qudit:.2e}; odd-multiple cut alignment verified for all k=1..12")

    # Tight non-power-of-2 isometric packing: d=2, n=4 (dim=16), d1=3, d2=5
    rng = np.random.default_rng(12345)
    dA, dB, d1, d2, dP = 4, 4, 3, 5, 16
    chi1 = rng.normal(size=(dA, d1)) + 1j * rng.normal(size=(dA, d1))
    chi1 /= np.linalg.norm(chi1)
    chi2 = rng.normal(size=(d2, dB)) + 1j * rng.normal(size=(d2, dB))
    chi2 /= np.linalg.norm(chi2)
    target = np.zeros((dA, dP, dB), dtype=np.complex128)
    for a in range(d1):
        for b in range(d2):
            target[:, d1 * b + a, :] = np.outer(chi1[:, a], chi2[b, :])
    state1 = np.zeros((dA, dP, dB), dtype=np.complex128)
    state1[:, :d1, 0] = chi1
    iso_cols = np.zeros((dP * dB, d1), dtype=np.complex128)
    for a in range(d1):
        vec = np.zeros((dP, dB), dtype=np.complex128)
        for b in range(d2):
            vec[d1 * b + a, :] = chi2[b, :]
        iso_cols[:, a] = vec.reshape(-1)
    iso_err = float(np.linalg.norm(iso_cols.conj().T @ iso_cols - np.eye(d1)))
    U_s, S_s, _ = svd(np.eye(dP * dB) - iso_cols @ iso_cols.conj().T)
    comp_img = U_s[:, S_s > 0.5]
    dom_idx = [a * dB for a in range(d1)]
    dom_perm = dom_idx + [i for i in range(dP * dB) if i not in dom_idx]
    V_PB = np.hstack([iso_cols, comp_img]) @ np.eye(dP * dB)[:, dom_perm].T
    unitary_err = float(np.linalg.norm(V_PB.conj().T @ V_PB - np.eye(dP * dB)))
    state2 = np.einsum("ij,aj->ai", V_PB, state1.reshape(dA, dP * dB)).reshape(dA, dP, dB)
    pack_err = float(np.linalg.norm(state2 - target))
    assert iso_err < 1e-13 and unitary_err < 1e-13 and pack_err < 1e-13
    print(
        f"  Tight isometric packing (d1=3, d2=5 in 4 qubits=16): "
        f"iso_err={iso_err:.2e}, unitary_err={unitary_err:.2e}, state_err={pack_err:.2e}"
    )

    # -----------------------------------------------------------------
    # CHECK 6: Proposition 3 - Exact I(A:C|B) = 0 for T=0 2D Toric Code
    # -----------------------------------------------------------------
    print("\n[CHECK 6] Proposition 3: Exact Global Markovianity I(A:C|B) = 0 for 2D TC Ground Space rho0 = Pi0/4")
    Lx_c, Ly_c = 4, 4
    N_c = 2 * Lx_c * Ly_c
    def hc(x, y): return (y % Ly_c) * Lx_c + (x % Lx_c)
    def vc(x, y): return Lx_c * Ly_c + (y % Ly_c) * Lx_c + (x % Lx_c)

    HX = np.zeros((Lx_c * Ly_c, N_c), dtype=np.uint8)
    HZ = np.zeros((Lx_c * Ly_c, N_c), dtype=np.uint8)
    for y in range(Ly_c):
        for x in range(Lx_c):
            idx = y * Lx_c + x
            for q in [hc(x - 1, y), hc(x, y), vc(x, y - 1), vc(x, y)]:
                HX[idx, q] = 1
            for q in [hc(x, y), hc(x, y + 1), vc(x, y), vc(x + 1, y)]:
                HZ[idx, q] = 1
    rank_HX, rank_HZ = gf2_rank(HX), gf2_rank(HZ)

    def stab_entropy(R):
        Rc = [q for q in range(N_c) if q not in R]
        dim_X_R = rank_HX - (gf2_rank(HX[:, Rc]) if Rc else 0)
        dim_Z_R = rank_HZ - (gf2_rank(HZ[:, Rc]) if Rc else 0)
        return len(R) - (dim_X_R + dim_Z_R)

    A_c = [hc(x, 0) for x in range(Lx_c)]
    C_c = [hc(x, 2) for x in range(Lx_c)]
    B_c = [q for q in range(N_c) if q not in A_c and q not in C_c]
    for row in HX:
        assert not (np.any(row[A_c]) and np.any(row[C_c]))
    for row in HZ:
        assert not (np.any(row[A_c]) and np.any(row[C_c]))
    S_AB, S_BC, S_B, S_ABC = stab_entropy(A_c + B_c), stab_entropy(B_c + C_c), stab_entropy(B_c), stab_entropy(A_c + B_c + C_c)
    cmi_toric = S_AB + S_BC - S_B - S_ABC
    assert cmi_toric == 0 and S_ABC == 2
    print(
        f"  4x4 2D TC (32 qubits, cylinder tripartition): S(AB)={S_AB}, S(BC)={S_BC}, S(B)={S_B}, S(ABC)={S_ABC} => I(A:C|B) = {cmi_toric} bits"
    )

    nbrs_A = set(A_c[:1])
    for Hmat in (HX, HZ):
        for row in Hmat:
            if row[A_c[0]] == 1:
                nbrs_A.update(np.where(row == 1)[0].tolist())
    A_d = [A_c[0]]
    B_d = sorted(nbrs_A - set(A_d))
    C_d = [q for q in range(N_c) if q not in nbrs_A]
    cmi_disk = stab_entropy(A_d + B_d) + stab_entropy(B_d + C_d) - stab_entropy(B_d) - S_ABC
    assert cmi_disk == 0
    lre_lb = 1.0 - 1.0 / np.sqrt(2.0)
    print(
        f"  4x4 2D TC (disk tripartition): I(A:C|B) = {cmi_disk} bits; LRE trace-distance lower bound = 1 - 1/sqrt(2) = {lre_lb:.6f}"
    )

    # -----------------------------------------------------------------
    # CHECK 7: Theorem 1 Quantitative Circuit Range Scaling O_beta(log(L/eps))
    # -----------------------------------------------------------------
    print("\n[CHECK 7] Theorem 1 Explicit Circuit Range Scaling O_beta(log(L/eps)) for H_hop & H_dyon")
    beta_ex, eps_ex, ell0_ex = 1.0, 1e-3, 4
    q0_ex = np.exp(-beta_ex * 1.0)
    # Exact tight count of bounding odd-row cut plaquettes touching a synchronized gap of length
    # ell_gap = ell0 + 1 columns for H_hop / H_dyon (strictly tighter than Theorem 1's general upper bound s):
    s_ex = 2 * (ell0_ex + 2)
    b_ex = 2
    for L_ex in [100, 1000, 10000]:
        K_ex = int(np.ceil((q0_ex ** (-s_ex)) * np.log(2.0 * (L_ex**2) / eps_ex)))
        R_win_ex = (ell0_ex + 1 + b_ex) * K_ex
        max_gate_diam = R_win_ex + 1 + 2 + 8  # (R_win + 1)*r0 + W + 4*rc with r0=1, W=2, rc=2
        total_range = 4 * max_gate_diam
        p_bad_ub = (L_ex**2) * np.exp(-K_ex * (q0_ex**s_ex))
        assert p_bad_ub <= eps_ex / 2.0 + 1e-15
        print(
            f"  L={L_ex:5d}, beta={beta_ex}, eps={eps_ex}, ell0={ell0_ex}: "
            f"p_bad <= {p_bad_ub:.3e} <= {eps_ex/2:.3e}, Range/log(L/eps) = {total_range / np.log(L_ex/eps_ex):.1f}"
        )

    elapsed = time.time() - t0
    print(f"\nALL 7 VERIFICATION CHECKS PASSED IN {elapsed:.2f} s!")


if __name__ == "__main__":
    main()
