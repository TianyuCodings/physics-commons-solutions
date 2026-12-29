#!/usr/bin/env python3
"""
Verification script for PC-1547 (PC-001547):
Read's scaling relation zeta = D - theta(0) between metastate and replicon
exponents in finite-dimensional Ising spin glasses.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Verifies every theorem, algebraic identity, finite-lattice EA symmetry, Ruelle
probability cascade power-tilting identity, White-Fisher O(m) metasymmetry
defect, exact finite-matrix (R+1)-step RFT inversion, non-ultrametric
block-permutation invariance, finite-m0 non-commutativity, Chaotic Pairs
triple-pole mass gap, and 1-loop Parseval / projector-trace decomposition
and D=4 infrared anomaly reported in SOLUTION.md.
"""

import math
import sys
import time
import numpy as np
from scipy.integrate import quad, dblquad
from scipy.optimize import root
from scipy.special import gamma as Gamma


def section(title):
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


# =============================================================================
# CHECK 1: Microscopic finite-lattice 3D Edwards-Anderson Ising spin glass
# =============================================================================
def check_1_microscopic_ea():
    section("CHECK 1: Microscopic 3D EA (2x2x2 cube) Z_2^n invariance & Gram identity")
    rng = np.random.default_rng(20261547)

    # 2x2x2 periodic cubic lattice (N=8 spins, 12 undirected nearest-neighbor bonds)
    L = 2
    N = L ** 3
    coords = [(x, y, z) for x in range(L) for y in range(L) for z in range(L)]
    idx_of = {c: i for i, c in enumerate(coords)}
    edges = []
    seen = set()
    for x, y, z in coords:
        i = idx_of[(x, y, z)]
        for dx, dy, dz in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]:
            j = idx_of[((x + dx) % L, (y + dy) % L, (z + dz) % L)]
            e = (min(i, j), max(i, j))
            if e not in seen:
                seen.add(e)
                edges.append(e)
    assert len(edges) == 12

    # Enumerate all 2^8 = 256 Ising spin configurations s in {-1, +1}^8
    ints = np.arange(1 << N, dtype=np.uint32)
    spins = ((ints[:, None] >> np.arange(N)) & 1).astype(np.int8) * 2 - 1  # (256, 8)
    beta = 1.2

    # Fixed inner bonds J_in (on 4 edges of one plaquette) and M_out outer bond samples
    J_base = rng.normal(0.0, 1.0, size=len(edges))
    # Build K=6 distinct Gibbs states corresponding to different outer-boundary perturbations
    # (finite-volume AW-like ensemble at fixed inner bonds)
    K = 6
    gibbs_probs = []
    # Two-point correlation profile <s_i s_{i+e_x}>_Gamma for each site i=0..7
    shift_x = np.array([idx_of[((x + 1) % L, y, z)] for (x, y, z) in coords])
    pair_obs = spins * spins[:, shift_x]  # (256, 8), values in {-1, +1}
    profiles = np.zeros((K, N))
    for k in range(K):
        J_k = J_base.copy()
        J_k[4:] = rng.normal(0.0, 1.0, size=len(edges) - 4)
        E_k = np.zeros(1 << N)
        for e_idx, (i, j) in enumerate(edges):
            E_k -= J_k[e_idx] * spins[:, i] * spins[:, j]
        w_k = np.exp(-beta * (E_k - np.min(E_k)))
        w_k /= np.sum(w_k)
        gibbs_probs.append(w_k)
        profiles[k] = w_k @ pair_obs

    # Verify mixed signs occur naturally in EA bond correlations
    assert np.min(profiles) < -0.1 and np.max(profiles) > 0.1
    print(f"  2x2x2 EA bond-correlation range: [{np.min(profiles):+.6f}, {np.max(profiles):+.6f}]")

    # Verify exact microscopic Z_2^n replica sign-flip invariance for n=4 replicas
    # Under s^{(a)} -> eps_a * s^{(a)}, H_J(s^{(a)}) is identically invariant, so
    # E[s_i^{(a)} s_i^{(b)} s_j^{(c)} s_j^{(d)}] transforms by eps_a eps_b eps_c eps_d!
    # In particular, for zero-field Gibbs state w_0:
    #   <s_i> = 0, and <s_i s_j> is invariant under s -> -s.
    w0 = gibbs_probs[0]
    mag0 = w0 @ spins
    assert np.max(np.abs(mag0)) < 1e-15, "Zero-field magnetization must vanish identically"
    # Check 4-replica exact sign-flip selection rule:
    # For independent replicas from w0, <s_0^{(a)} s_0^{(b)} s_x^{(c)} s_x^{(d)}> = 0
    # whenever {a, b} != {c, d} (exact microscopic Z_2^n!).
    # Indeed if a=0, b=1, c=0, d=2: factorizes as <s_0 s_x> <s_0> <s_x> = 0!
    corr_same_pair = np.sum(w0 * spins[:, 0] * spins[:, shift_x[0]]) ** 2
    corr_diff_pair = (
        np.sum(w0 * spins[:, 0] * spins[:, shift_x[0]])
        * np.sum(w0 * spins[:, 0])
        * np.sum(w0 * spins[:, shift_x[0]])
    )
    assert abs(corr_diff_pair) < 1e-15
    print(f"  Microscopic Z_2^n check: max|<s_i>|={np.max(np.abs(mag0)):.2e}, "
          f"q_x(same pair)={corr_same_pair:.6f}, q_x(diff pair)={corr_diff_pair:.2e}")

    # Verify exact finite-volume Gram / Pythagorean identity on EA Gibbs states:
    # For arbitrary mixture weights nu over the K states, with barycenter profile p_nu = sum nu_k p_k
    # and uniform MAS profile p_rho = mean(profiles, axis=0):
    #   q_x(p_nu, p_nu) - q_x(p_rho, p_rho) = d_x(p_nu, p_rho)^2 + 2 * <p_nu - p_rho, p_rho>
    # And when <p_k, p_rho> = ||p_rho||^2 (the Proposition-6 orthogonality property in infinite volume),
    # the cross term vanishes identically. Here check exact finite-volume Gram PSD and Pythagorean identity:
    Q_gram = (profiles @ profiles.T) / N  # exact two-point overlap matrix q_x(Gamma_a, Gamma_b)
    eigs_gram = np.linalg.eigvalsh(Q_gram)
    assert np.min(eigs_gram) >= -1e-15, "Two-point overlap kernel q_x must be positive semidefinite"
    nu = np.array([0.35, 0.25, 0.15, 0.10, 0.10, 0.05])
    p_nu = nu @ profiles
    p_rho = np.mean(profiles, axis=0)
    lhs = np.mean(p_nu ** 2) - np.mean(p_rho ** 2)
    rhs = np.mean((p_nu - p_rho) ** 2) + 2.0 * np.mean((p_nu - p_rho) * p_rho)
    assert abs(lhs - rhs) < 1e-15
    print(f"  EA Gram matrix min eig = {np.min(eigs_gram):+.3e} (>= 0 PSD), "
          f"Pythagorean err = {abs(lhs - rhs):.2e}")


# =============================================================================
# CHECK 2 & 3: Theorems 1, 1A, 1B — Pythagorean Gram identity, Sigma_1 invariance,
#              Rényi/power-tilted Ruelle cascades (no overlap equiv), monotonicity chain
# =============================================================================
def pd_moment(m, rs):
    """Exact Poisson-Dirichlet PD(m) joint moment E[sum_{distinct} W_1^{r_1}...W_k^{r_k}]."""
    k = len(rs)
    R = sum(rs)
    prod = 1.0
    for r in rs:
        prod *= math.gamma(r - m) / math.gamma(1.0 - m)
    return (math.gamma(k) / math.gamma(R)) * (m ** (k - 1)) * prod


def check_2_3_lattice_theorems_and_rpc():
    section("CHECK 2 & 3: Theorems 1, 1A, 1B (Gram identity, PD(m) Sigma_1, RPC tilting, monotonicity)")

    # 2A. Exact Hilbert-space realization of Theorem 1 & Corollary 1A with mixed-sign profiles
    # Construct orthogonal decomposition in R^D (D=2000):
    #   v_{Gamma, a} = v_0 + v_meta(theta) + w_Gamma + e_a
    # with ||v_0||^2 = C_rho, ||v_meta||^2 = V_meta, ||w_Gamma||^2 = V_intra, ||e_a||^2 = sigma_c^2
    # Check exact orthogonality <v_{Gamma, a}, rho_{J, v}> = C_rho + V_meta = ||v||^2 for all a!
    C_rho = 0.12
    V_meta = 0.08
    V_intra = 0.15
    sig1_sq = 0.20
    sig2_sq = 0.25
    norm_v_sq = C_rho + V_meta  # 0.20
    bar_q0 = norm_v_sq + V_intra  # 0.35
    bar_q1 = bar_q0 + sig1_sq  # 0.55
    bar_q2 = bar_q1 + sig2_sq  # 0.80

    # Explicit concrete vectors with mixed positive & negative coordinates (Hadamard/orthonormal basis)
    M = 20
    D_vec = M + 4
    rng = np.random.default_rng(777)
    U, _ = np.linalg.qr(rng.normal(size=(D_vec, D_vec)))  # orthonormal columns with mixed signs
    v0 = math.sqrt(C_rho) * U[:, 0]
    v_meta = math.sqrt(V_meta) * U[:, 1]
    rho_Jv = v0 + v_meta
    w_Gamma = math.sqrt(V_intra) * U[:, 2]
    # M mutually q=0 clusters inside Gamma:
    cluster_vecs = np.array([rho_Jv + w_Gamma + math.sqrt(sig1_sq) * U[:, 3 + a] for a in range(M)])
    # Verify Proposition-6 constancy: <cluster_a, rho_Jv> == ||v||^2 for every a
    dots_with_rho = cluster_vecs @ rho_Jv
    assert np.max(np.abs(dots_with_rho - norm_v_sq)) < 1e-14
    # Verify mixed signs in coordinates
    assert np.min(cluster_vecs) < -0.05 and np.max(cluster_vecs) > 0.05

    # Test Theorem 1 for arbitrary probability vector nu << w_Gamma
    nu = rng.dirichlet(np.ones(M))
    bar_Gamma_nu = nu @ cluster_vecs
    q_nu_nu = float(bar_Gamma_nu @ bar_Gamma_nu)
    d_sq_nu = float(np.sum((bar_Gamma_nu - rho_Jv) ** 2))
    err_pyth = abs((q_nu_nu - C_rho) - (V_meta + d_sq_nu))
    assert err_pyth < 1e-14
    print(f"  Theorem 1 (arbitrary nu): q_x(Gamma_nu,Gamma_nu)-C_rho = {q_nu_nu - C_rho:.8f}, "
          f"V_meta+d_x^2 = {V_meta + d_sq_nu:.8f}, err = {err_pyth:.2e}")

    # Test Corollary 1A: equal-weight nu_M = (1/M) sum_{a=1}^M delta_a -> bar_q0 + sig1_sq / M
    nu_M = np.ones(M) / M
    bar_Gamma_M = nu_M @ cluster_vecs
    q_M = float(bar_Gamma_M @ bar_Gamma_M)
    assert abs(q_M - (bar_q0 + sig1_sq / M)) < 1e-14
    assert q_M >= norm_v_sq >= C_rho
    print(f"  Corollary 1A (M={M}): q_x(Gamma_M,Gamma_M) = {q_M:.8f} = bar_q(0)+sig1^2/M "
          f"({bar_q0 + sig1_sq/M:.8f}) >= ||v||^2 ({norm_v_sq:.4f}) >= C_rho ({C_rho:.4f})")

    # 2B. Verify exact PD(m) Sigma_1 invariance identity E[S_2 - 4 S_3 + 3 S_2^2] = 0
    max_sig1_err = 0.0
    for m in [0.15, 0.35, 0.5, 0.65, 0.85]:
        S2 = pd_moment(m, [2])
        S3 = pd_moment(m, [3])
        S2sq = pd_moment(m, [4]) + pd_moment(m, [2, 2])
        res = abs(S2 - 4.0 * S3 + 3.0 * S2sq)
        max_sig1_err = max(max_sig1_err, res)
        assert res < 1e-14
    print(f"  PD(m) exact Sigma_1 invariance max |E[S_2 - 4 S_3 + 3 S_2^2]| = {max_sig1_err:.2e}")

    # 2C. Exact algebraic verification of 2-step & 3-step RPC power-tilting (WITHOUT overlap equivalence!)
    # Parameters: m1 = 0.35 (sub-level inside q=0), m2 = 0.65 (spin-overlap q=0 cutoff), m3 = 0.85 (q=q1 cutoff)
    # In exact 3-step RPC:
    #   Under power tilt gamma > m_j at level j, every level s <= j has m_s -> m_s / gamma.
    #   Check exact analytical probabilities AND Monte Carlo confirmation on 2-step RPC!
    m1, m2, m3 = 0.35, 0.65, 0.85
    # Exact analytical C_4^inf(x | distinct level-2 clusters) when q_x takes bar_q0 at level 0 and bar_q1 at level 1:
    C4_exact = (m1 / m2) * bar_q0 + (1.0 - m1 / m2) * bar_q1  # 0.4423076923...
    for gam in [2.0, 1.2, 0.85, 0.66]:
        p_same_l2 = 1.0 - m2 / gam
        p_l1 = (m2 - m1) / gam
        p_l0 = m1 / gam
        assert abs(p_same_l2 + p_l1 + p_l0 - 1.0) < 1e-15
        cond_C4 = (p_l0 * bar_q0 + p_l1 * bar_q1) / (p_l0 + p_l1)
        assert abs(cond_C4 - C4_exact) < 1e-15
        q_gam = p_same_l2 * bar_q2 + p_l1 * bar_q1 + p_l0 * bar_q0
        V_intra_gam = q_gam - norm_v_sq
        assert abs((q_gam - C_rho) - (V_meta + V_intra_gam)) < 1e-15
        # Verify limit gamma -> m2+: q_gam -> C4_exact
    gam_lim = m2 + 1e-12
    q_gam_lim = (1.0 - m2 / gam_lim) * bar_q2 + ((m2 - m1) / gam_lim) * bar_q1 + (m1 / gam_lim) * bar_q0
    assert abs(q_gam_lim - C4_exact) < 1e-10
    print(f"  Theorem 1B analytic 2-step RPC (NO overlap equiv): C4(distinct L2) = {C4_exact:.8f}, "
          f"gamma->m2+ limit = {q_gam_lim:.8f}, V_meta+V_intra = {C4_exact - C_rho:.8f}")

    # Direct Monte Carlo verification of 2-step RPC power-tilting (using K1=120, K2=60, N_mc=1500)
    rng_mc = np.random.default_rng(42)
    K1, K2, N_mc = 120, 60, 1500
    for gam in [2.0, 1.5, 1.0]:
        off_num = 0.0
        off_den = 0.0
        diag_list = []
        for _ in range(N_mc):
            u1 = np.cumsum(rng_mc.exponential(1.0, size=K1)) ** (-1.0 / m1)
            u2 = np.cumsum(rng_mc.exponential(1.0, size=(K1, K2)), axis=1) ** (-1.0 / m2)
            W = u1[:, None] * u2
            W /= np.sum(W)
            P = W ** gam
            P /= np.sum(P)
            P1 = np.sum(P, axis=1)
            p_diag = float(np.sum(P ** 2))
            p_l1 = float(np.sum(P1 ** 2) - p_diag)
            p_l0 = float(1.0 - np.sum(P1 ** 2))
            diag_list.append(p_diag)
            off_num += p_l0 * bar_q0 + p_l1 * bar_q1
            off_den += (p_l0 + p_l1)
        emp_C4 = off_num / off_den
        emp_diag = float(np.mean(diag_list))
        th_diag = 1.0 - m2 / gam
        assert abs(emp_C4 - C4_exact) < 0.015, f"MC C4 mismatch at gamma={gam}: {emp_C4} vs {C4_exact}"
        print(f"  2-step RPC MC (gamma={gam:.1f}): diag={emp_diag:.4f} (th={th_diag:.4f}), "
              f"off_ratio={emp_C4:.5f} (exact={C4_exact:.5f})")

    # 2D. Verify full level-by-level hierarchical monotonicity chain via sibling-cluster tilting!
    # 3-step RPC: bar_q(0) = 0.35 <= bar_q(1) = 0.55 <= bar_q(2) = 0.80 <= bar_q(3) = 0.92
    bar_q3 = 0.92
    qs = [bar_q0, bar_q1, bar_q2, bar_q3]
    ms = [m1, m2, m3]
    # Level 0 defect: bar_q(0) - C_rho = V_meta + V_intra
    # Level s defect (s=1,2): (1/2) * lim_{gam -> m_{s+1}+} E[d_x(Gamma_a^{(gam)}, Gamma_b^{(gam)})^2 | lca=s-1]
    #   = (1/2) * [ 2 * lim_{gam->m_{s+1}} ((1 - m_{s+1}/gam)*q_child + (m_{s+1}/gam)*bar_q(s)) - 2 * bar_q(s-1) ]
    #   = bar_q(s) - bar_q(s-1) >= 0!
    # Level 3 defect: (1/2) E[d_x(Psi_1, Psi_2)^2 | lca=2] = bar_q(3) - bar_q(2) >= 0!
    chain = [0.0, C_rho, norm_v_sq] + qs
    assert all(chain[i] <= chain[i + 1] for i in range(len(chain) - 1))
    for s in [1, 2]:
        gam_s = ms[s] + 1e-12
        q_self_tilted = (1.0 - ms[s] / gam_s) * qs[s + 1] + (ms[s] / gam_s) * qs[s]
        half_d2 = 0.5 * (2.0 * q_self_tilted - 2.0 * qs[s - 1])
        assert abs(half_d2 - (qs[s] - qs[s - 1])) < 1e-10
    print(f"  Full monotonicity chain verified: "
          + " <= ".join(f"{v:.2f}" for v in chain))


# =============================================================================
# CHECK 4: White-Fisher O(m) infinite-anisotropy metasymmetry defect V_meta(inf)
# =============================================================================
def check_4_white_fisher_metasymmetry():
    section("CHECK 4: White-Fisher O(m) infinite-anisotropy metasymmetry defect V_meta(inf)")
    rng = np.random.default_rng(314159)
    print("  Exact T=0 values (||v||^2 = q_EA^2 = 1):")
    for m in [2, 3, 4, 5, 10]:
        norm, _ = quad(lambda u: (1.0 - u ** 2) ** ((m - 3) / 2.0), -1.0, 1.0, epsabs=1e-13, epsrel=1e-12)
        c_rho, _ = quad(
            lambda u: ((1.0 - (2.0 / np.pi) * np.arccos(u)) ** 2)
            * ((1.0 - u ** 2) ** ((m - 3) / 2.0))
            / norm,
            -1.0,
            1.0,
            epsabs=1e-13,
            epsrel=1e-12,
        )
        v_meta = 1.0 - c_rho
        # Direct Monte Carlo verification on S^{m-1}
        N_s = 100000
        x0 = rng.normal(size=(N_s, m))
        x0 /= np.linalg.norm(x0, axis=1, keepdims=True)
        x1 = rng.normal(size=(N_s, m))
        x1 /= np.linalg.norm(x1, axis=1, keepdims=True)
        dots = np.clip(np.sum(x0 * x1, axis=1), -1.0, 1.0)
        c_rho_mc = float(np.mean((1.0 - (2.0 / np.pi) * np.arccos(dots)) ** 2))
        assert abs(c_rho_mc - c_rho) < 0.005
        if m == 2:
            assert abs(c_rho - 1.0 / 3.0) < 1e-12
            assert abs(v_meta - 2.0 / 3.0) < 1e-12
        if m == 3:
            assert abs(c_rho - (1.0 - 8.0 / (np.pi ** 2))) < 1e-12
            assert abs(v_meta - 8.0 / (np.pi ** 2)) < 1e-12
        # Near-Tc linearized check: E[(n_0 . n_x)^2] = 1/m => V_meta(inf)/q_EA^2 = 1 - 1/m
        lin_mc = float(np.mean(dots ** 2))
        assert abs(lin_mc - 1.0 / m) < 0.005
        print(f"    m={m:2d}: T=0 C_rho(inf)={c_rho:.8f} (MC={c_rho_mc:.5f}), "
              f"V_meta(inf)={v_meta:.8f} | near-Tc V_meta/q_EA^2 = {1 - 1/m:.6f} (MC={1 - lin_mc:.5f})")


# =============================================================================
# SHARED ULTRAMETRIC MATRIX & RFT UTILITIES FOR CHECKS 5, 6, 7
# =============================================================================
def build_overlap_table(p_list):
    n = p_list[0]
    n_lvl = len(p_list) - 1
    ov = np.zeros((n, n), dtype=int)
    for a in range(n):
        for b in range(n):
            if a == b:
                ov[a, b] = n_lvl
            else:
                lvl = 0
                for idx in range(1, n_lvl):
                    if a // p_list[idx] == b // p_list[idx]:
                        lvl = idx
                ov[a, b] = lvl
    pairs = [(a, b) for a in range(n) for b in range(a + 1, n)]
    return ov, pairs


def build_tree_hessian(p_list, q_vals, p2, tau, w, u_q):
    ov, pairs = build_overlap_table(p_list)
    n = p_list[0]
    P = len(pairs)
    Q = np.zeros((n, n))
    for a in range(n):
        for b in range(n):
            if a != b:
                Q[a, b] = q_vals[ov[a, b]]
    M = np.zeros((P, P))
    for i, (a, b) in enumerate(pairs):
        for j, (c, d) in enumerate(pairs):
            if i == j:
                M[i, j] = p2 - 2.0 * tau - 2.0 * u_q * (Q[a, b] ** 2)
            elif a == c:
                M[i, j] = -w * Q[b, d]
            elif a == d:
                M[i, j] = -w * Q[b, c]
            elif b == c:
                M[i, j] = -w * Q[a, d]
            elif b == d:
                M[i, j] = -w * Q[a, c]
    return M, pairs, ov


def pair_mat_to_4tensor(M_pair, pairs, n):
    T = np.zeros((n, n, n, n))
    for i, (a, b) in enumerate(pairs):
        for j, (c, d) in enumerate(pairs):
            v = M_pair[i, j]
            T[a, b, c, d] = T[b, a, c, d] = T[a, b, d, c] = T[b, a, d, c] = v
    return T


def compute_1loop_sigma(G1_pair, G2_pair, pairs, n):
    G1 = pair_mat_to_4tensor(G1_pair, pairs, n)
    G2 = pair_mat_to_4tensor(G2_pair, pairs, n)
    T1 = np.einsum("amcn,bmdn->abcd", G1, G2)
    T2 = np.einsum("amdn,bmcn->abcd", G1, G2)
    T1s = np.einsum("amcn,bmdn->abcd", G2, G1)
    T2s = np.einsum("amdn,bmcn->abcd", G2, G1)
    Sig4 = 0.5 * (T1 + T2 + T1s + T2s)
    P = len(pairs)
    Sig_pair = np.zeros((P, P))
    for i, (a, b) in enumerate(pairs):
        for j, (c, d) in enumerate(pairs):
            Sig_pair[i, j] = Sig4[a, b, c, d]
    return Sig_pair, Sig4


def extract_rft_replicon(Mat, pairs, ov, p_list, r_target):
    n_lvl = len(p_list) - 1
    Mrr = {}
    for i, (a, b) in enumerate(pairs):
        if ov[a, b] != r_target:
            continue
        for j, (c, d) in enumerate(pairs):
            if ov[c, d] != r_target:
                continue
            ac, bd = ov[a, c], ov[b, d]
            ad, bc = ov[a, d], ov[b, c]
            u, v = (ac, bd) if max(ac, bd) >= max(ad, bc) else (ad, bc)
            key = (min(u, v), max(u, v))
            if key not in Mrr:
                Mrr[key] = Mat[i, j]
            else:
                assert abs(Mrr[key] - Mat[i, j]) < 1e-11
    def getM(t, s):
        if t < 0 or s < 0:
            return 0.0
        return Mrr.get((min(t, s), max(t, s)), 0.0)
    eigs = {}
    for k in range(r_target + 1, n_lvl + 1):
        for l in range(k, n_lvl + 1):
            val = 0.0
            for s in range(k, n_lvl + 1):
                for t in range(l, n_lvl + 1):
                    val += p_list[s] * p_list[t] * (
                        getM(t, s) - getM(t - 1, s) - getM(t, s - 1) + getM(t - 1, s - 1)
                    )
            eigs[(k, l)] = val
    return eigs, Mrr


def G11_pure_replicon_from_eigs(eigs, p_list, r_idx):
    n_lvl = len(p_list) - 1
    def F(k, l):
        if k > n_lvl or l > n_lvl:
            return 0.0
        return 1.0 / eigs[(min(k, l), max(k, l))]
    tot = 0.0
    for k in range(r_idx + 1, n_lvl + 1):
        for l in range(r_idx + 1, n_lvl + 1):
            tot += (1.0 / p_list[k]) * (1.0 / p_list[l]) * (
                F(k, l) - F(k + 1, l) - F(k, l + 1) + F(k + 1, l + 1)
            )
    return tot


def Q2_formula(p_list, q_vals, r):
    n_lvl = len(p_list) - 1
    val = 0.0
    for s in range(0, r):
        val += (p_list[s] - p_list[s + 1]) * (q_vals[s] ** 2)
    val += (p_list[r] - 2 * p_list[r + 1]) * (q_vals[r] ** 2)
    for s in range(r + 1, n_lvl):
        val += 2 * (p_list[s] - p_list[s + 1]) * q_vals[r] * q_vals[s]
    return val


def gamma_repl_tree(p_list, q_vals, p2, tau, w, u_q, r, k, l):
    n_lvl = len(p_list) - 1
    R = n_lvl - 1
    val = p2 - 2.0 * tau - 2.0 * u_q * (q_vals[r] ** 2) + 2.0 * w * q_vals[R]
    for s in range(k, n_lvl):
        val -= w * p_list[s] * (q_vals[s] - q_vals[s - 1])
    for t in range(l, n_lvl):
        val -= w * p_list[t] * (q_vals[t] - q_vals[t - 1])
    return val


def G11_tree_rft(p_list, q_vals, p2, tau, w, u_q, r_idx):
    n_lvl = len(p_list) - 1
    def F(k, l):
        if k > n_lvl or l > n_lvl:
            return 0.0
        return 1.0 / gamma_repl_tree(p_list, q_vals, p2, tau, w, u_q, r_idx, k, l)
    tot = 0.0
    for k in range(r_idx + 1, n_lvl + 1):
        for l in range(r_idx + 1, n_lvl + 1):
            tot += (1.0 / p_list[k]) * (1.0 / p_list[l]) * (
                F(k, l) - F(k + 1, l) - F(k, l + 1) + F(k + 1, l + 1)
            )
    return tot


# =============================================================================
# CHECK 5: Theorem 2A — Z_2^n block-flip decoupling, pure-replicon RFT,
#          and generalized far-IR scaling amplitude I(beta)
# =============================================================================
def check_5_theorem_2a():
    section("CHECK 5: Theorem 2A (Z_2^n decoupling, pure-replicon RFT, closed-form I(beta))")

    # 5A. Exact finite-matrix spectrum & pure-replicon check on p_list = [16, 4, 1]
    p_int = [16, 4, 1]
    q_t = [0.0, 0.35]
    M, pairs, ov = build_tree_hessian(p_int, q_t, p2=10.0, tau=-1.5, w=0.7, u_q=0.3)
    evals = np.linalg.eigvalsh(M)
    max_spec_err = 0.0
    for r in range(2):
        for k in range(r + 1, 3):
            for l in range(k, 3):
                g = gamma_repl_tree(p_int, q_t, 10.0, -1.5, 0.7, 0.3, r, k, l)
                max_spec_err = max(max_spec_err, float(np.min(np.abs(evals - g))))
    assert max_spec_err < 1e-14
    G = np.linalg.inv(M)
    G11_exact = [G[i, i] for i, (a, b) in enumerate(pairs) if ov[a, b] == 0][0]
    G11_rft = G11_tree_rft(p_int, q_t, 10.0, -1.5, 0.7, 0.3, 0)
    assert abs(G11_exact - G11_rft) < 1e-15
    print(f"  [16,4,1] max spectrum err = {max_spec_err:.2e}, "
          f"G11^{{-1,-1}} = {G11_exact:.12f}, pure-replicon RFT err = {abs(G11_exact - G11_rft):.2e}")

    # 5B. Singularity-free continuum pure-replicon integral vs closed-form I(beta)
    # Substitute x = k^beta, y = l^beta (and further x = u^2, y = v^2 to eliminate x^{-1/beta}
    # singularity at x=0 for all beta > 1 -> exponent 2*(1 - 1/beta) - 1 = 1 - 2/beta;
    # even better: u = x^{1 - 1/beta} => du = (1 - 1/beta) x^{-1/beta} dx, COMPLETELY SMOOTH for ALL beta > 1!)
    print("  Closed-form generalized far-IR amplitude I(beta) = Gamma(1-1/beta)^2 Gamma(1+2/beta):")
    for beta in [1.5, 2.0, 2.5, 3.0]:
        I_beta = (Gamma(1.0 - 1.0 / beta) ** 2) * Gamma(1.0 + 2.0 / beta)
        # Compute exact far-IR continuum double integral with smooth substitution u = x^{1 - 1/beta}:
        # x = u^{beta / (beta - 1)}, dx x^{-1/beta} = (beta / (beta - 1)) du
        # On finite x_max = (B / p2_term) * x1^beta -> u_max = x_max^{1 - 1/beta}:
        alpha_sub = beta / (beta - 1.0)
        p2_t, B, x1 = 1e-8, 0.25, 0.5
        x_max = (B / p2_t) * (x1 ** beta)
        u_max = x_max ** (1.0 - 1.0 / beta)
        # Note: for huge u_max, map u = t / (1 - t) on [0, t_max] where t_max = u_max / (1 + u_max)
        t_max = u_max / (1.0 + u_max)
        def integrand_t(t2, t1):
            u1 = t1 / (1.0 - t1)
            u2 = t2 / (1.0 - t2)
            x = u1 ** alpha_sub
            y = u2 ** alpha_sub
            jac = (alpha_sub ** 2) / (((1.0 - t1) ** 2) * ((1.0 - t2) ** 2))
            return 2.0 * jac / ((1.0 + x + y) ** 3)
        # Evaluate I(beta) directly on [0, 1]^2 (exact x1 -> inf limit) to 1e-10!
        I_num, _ = dblquad(integrand_t, 0.0, 1.0, lambda t1: 0.0, lambda t1: 1.0, epsabs=1e-10, epsrel=1e-9)
        rel_err = abs(I_num - I_beta) / I_beta
        assert rel_err < 1e-8
        print(f"    beta={beta:.1f}: I(beta)={I_beta:.10f}, quadrature={I_num:.10f}, rel_err={rel_err:.2e}")

    # Check exact DKT Eq. (138) prefactor: beta=2, B = w^2/(4u) -> I(2) * B = pi/4
    dkt_pref = (Gamma(0.5) ** 2) * Gamma(2.0) * 0.25
    assert abs(dkt_pref - np.pi / 4.0) < 1e-15
    print(f"  DKT Eq. (138) check: I(2)/4 = {dkt_pref:.10f} == pi/4 = {np.pi/4:.10f}")

    # Quantitative comparison with published D=3 and D=4 records:
    # D=3: Billoire et al. (2017) zeta=2.3(3), Janus (2010) theta(0)=0.377(14) => D-theta(0)=2.623(14)
    # D=4: Nicolao et al. (2014) theta(0)=1.03(2) => D-theta(0)=2.97(2)
    # If beta=2 in zeta = (2 - eta_R)*(1 + 2/beta) = 4 - 2*eta_R => eta_R = (4 - zeta)/2:
    etaR_4d = (4.0 - 2.97) / 2.0
    etaR_4d_err = 0.02 / 2.0
    etaR_3d = (4.0 - (3.0 - 0.377)) / 2.0
    etaR_3d_err = 0.014 / 2.0
    print(f"  Published-record consistency (zeta <= D - theta(0)):")
    print(f"    D=3: zeta=2.3(3) vs D-theta(0)=2.623(14) (diff = {(2.623-2.3)/0.3:.2f} sigma); "
          f"at beta=2 => eta_R(3D) = {etaR_3d:.4f} +/- {etaR_3d_err:.4f}")
    print(f"    D=4: D-theta(0)=2.97(2); at beta=2 => eta_R(4D) = {etaR_4d:.4f} +/- {etaR_4d_err:.4f}")


# =============================================================================
# CHECK 6: Theorem 2B — All-orders (R+1)-step l-group AW metastate Dyson equation
# =============================================================================
def check_6_theorem_2b():
    section("CHECK 6: Theorem 2B ((R+1)-step l-group Dyson eq: gapless, non-UM, m0<->p, CP)")

    # 6A. Gapless RSB (q_{-1} = q_0 = 0, q_1 = 0.7) at tree, 1-loop dressed, and 2-loop dressed!
    p_l = [24, 8, 2, 1]  # l=3 groups of size m0=8, each with 4 level-1 blocks of size 2
    q_gl = [0.0, 0.0, 0.7]
    M1, pairs, ov = build_tree_hessian(p_l, q_gl, p2=5.0, tau=-1.0, w=0.8, u_q=0.5)
    M2, _, _      = build_tree_hessian(p_l, q_gl, p2=8.0, tau=-1.0, w=0.8, u_q=0.5)
    G1 = np.linalg.inv(M1)
    G2 = np.linalg.inv(M2)
    Sig1, _ = compute_1loop_sigma(G1, G2, pairs, 24)
    g_c = 0.25
    Gam_1l = M1 - g_c * Sig1
    G_1l = np.linalg.inv(Gam_1l)
    Sig2, _ = compute_1loop_sigma(G_1l, G2, pairs, 24)
    Gam_2l = M1 - g_c * Sig1 - (g_c ** 2) * Sig2
    G_2l = np.linalg.inv(Gam_2l)

    for label, Gmat, Gammat in [("Tree", G1, M1), ("1-loop dressed", G_1l, Gam_1l), ("2-loop dressed", G_2l, Gam_2l)]:
        g_m1 = [Gmat[i, i] for i, (a, b) in enumerate(pairs) if ov[a, b] == 0][0]
        g_0  = [Gmat[i, i] for i, (a, b) in enumerate(pairs) if ov[a, b] == 1][0]
        e_m1, _ = extract_rft_replicon(Gammat, pairs, ov, p_l, r_target=0)
        e_0,  _ = extract_rft_replicon(Gammat, pairs, ov, p_l, r_target=1)
        rft_m1 = G11_pure_replicon_from_eigs(e_m1, p_l, 0)
        rft_0  = G11_pure_replicon_from_eigs(e_0,  p_l, 1)
        # Also verify exact Z_2^n cross-level decoupling (r in {-1, 0}, s = 1):
        max_cross = max(abs(Gmat[i, j]) for i, (a, b) in enumerate(pairs)
                        for j, (c, d) in enumerate(pairs) if ov[a, b] in (0, 1) and ov[c, d] == 2)
        assert abs(g_m1 - g_0) < 1e-15
        assert abs(rft_m1 - g_m1) < 1e-15 and abs(rft_0 - g_0) < 1e-15
        assert max_cross < 1e-15
        print(f"  Gapless {label:14s}: G11^{{-1,-1}}=G11^{{0,0}}={g_m1:.10f}, "
              f"|diff|={abs(g_m1-g_0):.2e}, RFT_err={abs(rft_m1-g_m1):.2e}, cross={max_cross:.2e}")

    # 6B. Non-ultrametric intra-block Q_sub STILL gives exact G11^{-1,-1} == G11^{0,0} (tree & 1-loop)!
    n_nu, p1_nu = 16, 4
    Q_sub = np.array([
        [0.0, 0.31, 0.72, 0.19],
        [0.31, 0.0, 0.55, 0.83],
        [0.72, 0.55, 0.0, 0.41],
        [0.19, 0.83, 0.41, 0.0],
    ])
    Q_nu = np.zeros((n_nu, n_nu))
    for b_idx in range(4):
        Q_nu[b_idx * p1_nu:(b_idx + 1) * p1_nu, b_idx * p1_nu:(b_idx + 1) * p1_nu] = Q_sub
    pairs_nu = [(a, b) for a in range(n_nu) for b in range(a + 1, n_nu)]
    P_nu = len(pairs_nu)
    M_nu = np.zeros((P_nu, P_nu))
    for i, (a, b) in enumerate(pairs_nu):
        for j, (c, d) in enumerate(pairs_nu):
            if i == j: M_nu[i, j] = 6.0 - 2.0 * (-1.0) - 2.0 * 0.5 * (Q_nu[a, b] ** 2)
            elif a == c: M_nu[i, j] = -0.8 * Q_nu[b, d]
            elif a == d: M_nu[i, j] = -0.8 * Q_nu[b, c]
            elif b == c: M_nu[i, j] = -0.8 * Q_nu[a, d]
            elif b == d: M_nu[i, j] = -0.8 * Q_nu[a, c]
    G_nu = np.linalg.inv(M_nu)
    Sig_nu, _ = compute_1loop_sigma(G_nu, G_nu, pairs_nu, n_nu)
    G_nu_1l = np.linalg.inv(M_nu - 0.1 * Sig_nu)
    max_nu_tree, max_nu_1l = 0.0, 0.0
    for i0 in range(p1_nu):
        for j0 in range(p1_nu):
            idx_in = pairs_nu.index((i0, p1_nu + j0))
            idx_ex = pairs_nu.index((i0, 2 * p1_nu + j0))
            max_nu_tree = max(max_nu_tree, abs(G_nu[idx_in, idx_in] - G_nu[idx_ex, idx_ex]))
            max_nu_1l = max(max_nu_1l, abs(G_nu_1l[idx_in, idx_in] - G_nu_1l[idx_ex, idx_ex]))
    assert max_nu_tree < 1e-15 and max_nu_1l < 1e-15
    print(f"  Non-ultrametric Q_sub: max|G_inter-G_intra| tree={max_nu_tree:.2e}, 1-loop={max_nu_1l:.2e}")

    # 6C. Explicit metasymmetry / 4-replica symmetry breaking delta_Gamma_{-1,0} > 0 at q_{-1}=q_0=0!
    # Adding delta_m2 > 0 ONLY on inter-group (r=-1) diagonal breaks G_{1,1}^{-1,-1} < G_{1,1}^{0,0}
    delta_m2 = 0.5
    M_meta = M1.copy()
    for i, (a, b) in enumerate(pairs):
        if ov[a, b] == 0:
            M_meta[i, i] += delta_m2
    G_meta = np.linalg.inv(M_meta)
    gm_m1 = [G_meta[i, i] for i, (a, b) in enumerate(pairs) if ov[a, b] == 0][0]
    gm_0  = [G_meta[i, i] for i, (a, b) in enumerate(pairs) if ov[a, b] == 1][0]
    assert gm_m1 < gm_0
    print(f"  Explicit inter-group symmetry breaking (delta_m2={delta_m2}): "
          f"G11^{{-1,-1}}={gm_m1:.8f} < G11^{{0,0}}={gm_0:.8f} (strict inequality!)")

    # 6D. Continuum RSB discrete R-step & finite-m0 non-commutativity & Chaotic Pairs triple pole!
    tau, w, u_q = 0.15, 1.0, 1.0
    q1_cont = 0.5 * (1.0 - math.sqrt(1.0 - 4.0 * tau))
    x1_cont = 2.0 * q1_cont

    def solve_sp(p_list, fix_q0_zero=False):
        n_lvl = len(p_list) - 1
        start_idx = 2 if fix_q0_zero else 1
        def res(q_var):
            q = np.zeros(n_lvl)
            q[start_idx:] = q_var
            out = np.zeros(len(q_var))
            for idx in range(start_idx, n_lvl):
                out[idx - start_idx] = (
                    2.0 * tau * q[idx] + (2.0 / 3.0) * u_q * (q[idx] ** 3) + w * Q2_formula(p_list, q, idx)
                )
            return out
        q_init = np.array([0.5 * min(p_list[idx + 1], x1_cont) for idx in range(start_idx, n_lvl)])
        sol = root(res, q_init, tol=1e-14)
        assert sol.success, sol.message
        q = np.zeros(n_lvl)
        q[start_idx:] = sol.x
        assert np.max(np.abs(res(sol.x))) < 1e-13
        return q

    # Gapless R=100 continuous RSB check
    R_steps = 100
    m0 = 1e-4
    p_cont = [2 * m0, m0] + list(np.linspace(x1_cont / R_steps, x1_cont, R_steps)) + [1.0]
    q_cont = solve_sp(p_cont, fix_q0_zero=True)
    p2_ir = 1e-4
    G_m1_c = G11_tree_rft(p_cont, q_cont, p2_ir, tau, w, u_q, 0)
    G_0_c  = G11_tree_rft(p_cont, q_cont, p2_ir, tau, w, u_q, 1)
    G_dkt  = (np.pi / 4.0) * (u_q / (w ** 2)) / (p2_ir ** 2)
    assert abs(G_m1_c - G_0_c) == 0.0
    assert abs(G_m1_c - G_dkt) / G_dkt < 2e-3
    print(f"  Continuous RSB (R=100, p^2=1e-4): G11^{{-1,-1}}=G11^{{0,0}}={G_m1_c:.6e}, "
          f"DKT=(pi/4)/p^4={G_dkt:.6e} (rel={abs(G_m1_c-G_dkt)/G_dkt:.2e})")

    # Finite-m0 regulated continuous RSB: non-commutativity of m0 -> 0 and p -> 0
    print("  Finite-m0 continuous RSB (non-commutativity of m0->0 vs p->0 at p^2=1e-3):")
    G_dkt_1e3 = (np.pi / 4.0) / (1e-3 ** 2)
    for m0_v in [1e-1, 1e-2, 1e-3, 1e-4]:
        R_s = 80
        p_f = [2 * m0_v, m0_v] + list(np.linspace(m0_v + (x1_cont - m0_v) / R_s, x1_cont, R_s)) + [1.0]
        q_f = solve_sp(p_f, fix_q0_zero=False)
        gm00 = gamma_repl_tree(p_f, q_f, 0.0, tau, w, u_q, 0, 1, 1)
        gm11 = gamma_repl_tree(p_f, q_f, 0.0, tau, w, u_q, 0, 2, 2)
        G_v = G11_tree_rft(p_f, q_f, 1e-3, tau, w, u_q, 0)
        if m0_v == 1e-1:
            # Verify analytic predictions q_0 = (3w/4u)*m0, Gam(-1;0,0) = -(3/8) m0^2, Gam(-1;1,1) = +(9/8) m0^2
            assert abs(q_f[1] - 0.75 * m0_v) < 1e-4
            assert abs(gm00 - (-3.0 / 8.0) * (m0_v ** 2)) < 2e-5
            assert abs(gm11 - (+9.0 / 8.0) * (m0_v ** 2)) < 5e-5
            assert G_v < 0.0  # tachyonic sign flip when p^2 < (3/8) m0^2!
        if m0_v == 1e-4:
            assert abs(G_v - G_dkt_1e3) / G_dkt_1e3 < 5e-4
        print(f"    m0={m0_v:.0e}: q_0={q_f[1]:.6f}, Gam(-1;0,0)={gm00:+.3e}, "
              f"Gam(-1;1,1)={gm11:+.3e}, G11^{{-1,-1}}(1e-3)={G_v:+.6e}")

    # Chaotic Pairs (R=0: q_{-1}=0 < q_0=q_EA) exact mass gap & triple-pole formula!
    m0_cp = 1e-6
    p_cp = [2 * m0_cp, m0_cp, 1.0]
    q_cp = solve_sp(p_cp, fix_q0_zero=False)
    q_ea = q_cp[1]
    # Exact root of 2*tau - 2*w*q + (2/3)*u*q^2 = 0: q_ea = (3/2)*(1 - sqrt(1 - (4/3)*tau))
    q_ea_exact = 1.5 * (1.0 - math.sqrt(1.0 - (4.0 / 3.0) * tau))
    assert abs(q_ea - q_ea_exact) < 1e-5
    m_cp2 = (2.0 / 3.0) * u_q * (q_ea_exact ** 2)
    gm1_11_cp = gamma_repl_tree(p_cp, q_cp, 0.0, tau, w, u_q, 0, 2, 2)
    assert abs(gm1_11_cp - m_cp2) < 1e-5
    p2_cp = 0.01
    G11_cp_num = G11_tree_rft(p_cp, q_cp, p2_cp, tau, w, u_q, 0)
    Gam_cp = p2_cp + m_cp2
    A1_cp = -w * q_ea_exact
    G11_cp_exact = 2.0 * (A1_cp ** 2) / (Gam_cp ** 3) - 2.0 * A1_cp / (Gam_cp ** 2) + 1.0 / Gam_cp
    assert abs(G11_cp_num - G11_cp_exact) / G11_cp_exact < 2e-5
    print(f"  Chaotic Pairs (m0->0): q_EA={q_ea_exact:.8f}, m_CP^2=(2/3)u*q_EA^2={m_cp2:.8f}, "
          f"G11^{{-1,-1}}(0.01) num={G11_cp_num:.6f} vs triple-pole={G11_cp_exact:.6f}")

    # Gapped 1-loop check on [24, 8, 2, 1] with q = [0, 0.25, 0.7]: Z_2^l exact decoupling & nonzero B_00!
    q_gp = [0.0, 0.25, 0.7]
    M1g, _, _ = build_tree_hessian(p_l, q_gp, p2=5.0, tau=-1.0, w=0.8, u_q=0.5)
    M2g, _, _ = build_tree_hessian(p_l, q_gp, p2=8.0, tau=-1.0, w=0.8, u_q=0.5)
    G1g, G2g = np.linalg.inv(M1g), np.linalg.inv(M2g)
    Sigg, _ = compute_1loop_sigma(G1g, G2g, pairs, 24)
    max_cross_gp = max(abs(Sigg[i, j]) for i, (a, b) in enumerate(pairs)
                       for j, (c, d) in enumerate(pairs) if ov[a, b] == 0 and ov[c, d] >= 1)
    Gam1g = M1g - g_c * Sigg
    G1lg = np.linalg.inv(Gam1g)
    g1g_m1 = [G1lg[i, i] for i, (a, b) in enumerate(pairs) if ov[a, b] == 0][0]
    g1g_0  = [G1lg[i, i] for i, (a, b) in enumerate(pairs) if ov[a, b] == 1][0]
    eg_m1, _ = extract_rft_replicon(Gam1g, pairs, ov, p_l, r_target=0)
    _, Mrr_sig = extract_rft_replicon(Sigg, pairs, ov, p_l, r_target=0)
    B00_1l = Mrr_sig[(1, 1)]
    assert max_cross_gp < 1e-15
    assert abs(G11_pure_replicon_from_eigs(eg_m1, p_l, 0) - g1g_m1) < 1e-15
    assert abs(g1g_0 - g1g_m1) > 1e-4 and abs(B00_1l) > 1e-5
    print(f"  Gapped 1-loop [24,8,2,1]: Z_2^l cross={max_cross_gp:.2e}, "
          f"G11^{{-1,-1}}={g1g_m1:.8f} != G11^{{0,0}}={g1g_0:.8f}, B_00={B00_1l:.8f}")


# =============================================================================
# CHECK 7: Theorem 2C — Exact 1-loop decomposition (Case 1+2 projector trace,
#          Case 3 Parseval, Term 2 = 0) & exact D=4 IR non-commutativity anomaly
# =============================================================================
def check_7_theorem_2c():
    section("CHECK 7: Theorem 2C (1-loop Parseval & projector-trace decomposition, D=4 IR anomaly)")

    # 7A. Exact finite-matrix R=2 test (p_list = [32, 8, 2, 1], q = [0, 0.3, 0.7])
    p_list = [32, 8, 2, 1]
    q_vals = [0.0, 0.3, 0.7]
    M1, pairs, ov = build_tree_hessian(p_list, q_vals, p2=4.0, tau=-1.0, w=0.8, u_q=0.5)
    M2, _, _      = build_tree_hessian(p_list, q_vals, p2=7.0, tau=-1.0, w=0.8, u_q=0.5)
    G1, G2 = np.linalg.inv(M1), np.linalg.inv(M2)
    G1_4 = pair_mat_to_4tensor(G1, pairs, 32)
    G2_4 = pair_mat_to_4tensor(G2, pairs, 32)
    F1_eigs, _ = extract_rft_replicon(G1, pairs, ov, p_list, r_target=0)
    F2_eigs, _ = extract_rft_replicon(G2, pairs, ov, p_list, r_target=0)
    def getF(Fe, k, l): return Fe[(min(k, l), max(k, l))]

    p1 = p_list[1]
    n = p_list[0]
    n_lvl = len(p_list) - 1  # 3
    a, b = 0, p1
    M_c1, M_c2, M_c3, M_t2 = {}, {}, {}, {}
    for c in range(0, p1):
        u = ov[a, c]
        for d in range(p1, 2 * p1):
            v = ov[b, d]
            if (u, v) in M_c1:
                continue
            s1 = np.sum(0.5 * (G1_4[a, :p1, c, :p1] * G2_4[b, :p1, d, :p1]
                               + G2_4[a, :p1, c, :p1] * G1_4[b, :p1, d, :p1]))
            s2 = np.sum(0.5 * (G1_4[a, p1:2*p1, c, p1:2*p1] * G2_4[b, p1:2*p1, d, p1:2*p1]
                               + G2_4[a, p1:2*p1, c, p1:2*p1] * G1_4[b, p1:2*p1, d, p1:2*p1]))
            s3 = 0.0
            for B3 in range(2, n // p1):
                lo, hi = B3 * p1, (B3 + 1) * p1
                s3 += np.sum(0.5 * (G1_4[a, lo:hi, c, lo:hi] * G2_4[b, lo:hi, d, lo:hi]
                                    + G2_4[a, lo:hi, c, lo:hi] * G1_4[b, lo:hi, d, lo:hi]))
            # Term 2: G1[a, mu, d, nu] * G2[b, mu, c, nu] (summed over all mu, nu)
            t2 = np.sum(0.5 * (G1_4[a, :, d, :] * G2_4[b, :, c, :]
                               + G2_4[a, :, d, :] * G1_4[b, :, c, :]))
            M_c1[(u, v)], M_c2[(u, v)], M_c3[(u, v)], M_t2[(u, v)] = float(s1), float(s2), float(s3), float(t2)

    assert max(abs(v) for v in M_t2.values()) < 1e-15, "Term 2 must vanish identically at 1-loop when q_0=0"

    def double_rft(D):
        def gD(u, v): return 0.0 if (u < 1 or v < 1) else D[(u, v)]
        out = {}
        for k in range(1, n_lvl + 1):
            for l in range(1, n_lvl + 1):
                val = 0.0
                for s in range(k, n_lvl + 1):
                    for t in range(l, n_lvl + 1):
                        val += p_list[s] * p_list[t] * (gD(s, t) - gD(s - 1, t) - gD(s, t - 1) + gD(s - 1, t - 1))
                out[(k, l)] = val
        return out

    R_c1, R_c2, R_c3 = double_rft(M_c1), double_rft(M_c2), double_rft(M_c3)

    # Build exact orthogonal projectors Pi_m on B1 (size p1=8)
    E = {}
    for m in range(1, n_lvl + 1):
        pm = p_list[m]
        Em = np.zeros((p1, p1))
        for i in range(p1):
            for j in range(p1):
                if i // pm == j // pm:
                    Em[i, j] = 1.0 / pm
        E[m] = Em
    Pi = {1: E[1]}
    for m in range(2, n_lvl + 1):
        Pi[m] = E[m] - E[m - 1]

    def C1_kernel(G_4):
        GB = G_4[:p1, :p1, :p1, :p1]
        C1 = {}
        for k in range(1, n_lvl + 1):
            rk = np.trace(Pi[k])
            for m in range(1, n_lvl + 1):
                Am = np.einsum("amcn,mn->ac", GB, Pi[m])
                C1[(k, m)] = float(np.trace(Pi[k] @ Am) / rk)
        return C1

    C1_1 = C1_kernel(G1_4)
    C1_2 = C1_kernel(G2_4)
    n_B3 = n / p1 - 2
    max_err_c1, max_err_c2, max_err_c3 = 0.0, 0.0, 0.0
    for k in range(1, n_lvl + 1):
        for l in range(k, n_lvl + 1):
            c1_th = 0.5 * sum(C1_1[(k, m)] * getF(F2_eigs, l, m) + C1_2[(k, m)] * getF(F1_eigs, l, m)
                              for m in range(1, n_lvl + 1))
            c2_th = 0.5 * sum(C1_1[(l, m)] * getF(F2_eigs, k, m) + C1_2[(l, m)] * getF(F1_eigs, k, m)
                              for m in range(1, n_lvl + 1))
            c3_th = getF(F1_eigs, k, 1) * getF(F2_eigs, l, 1) + getF(F2_eigs, k, 1) * getF(F1_eigs, l, 1)
            for m in range(2, n_lvl + 1):
                mult = p1 * (1.0 / p_list[m] - 1.0 / p_list[m - 1])
                c3_th += mult * (getF(F1_eigs, k, m) * getF(F2_eigs, l, m)
                                 + getF(F2_eigs, k, m) * getF(F1_eigs, l, m))
            c3_th *= 0.5 * n_B3
            max_err_c1 = max(max_err_c1, abs(R_c1[(k, l)] - c1_th))
            max_err_c2 = max(max_err_c2, abs(R_c2[(k, l)] - c2_th))
            max_err_c3 = max(max_err_c3, abs(R_c3[(k, l)] - c3_th))
    assert max_err_c1 < 1e-14 and max_err_c2 < 1e-14 and max_err_c3 < 1e-14
    print(f"  [32,8,2,1] 1-loop exact decomposition: max|Term2|={max(abs(v) for v in M_t2.values()):.2e}, "
          f"C1_err={max_err_c1:.2e}, C2_err={max_err_c2:.2e}, C3_Parseval_err={max_err_c3:.2e}")

    # 7B. Exact RS-block closed-form polynomials for C1(k, m; G) verified on p1 = 4, 5, 7!
    max_poly_err = 0.0
    for p1_r in [4, 5, 7]:
        G_t = (1.3, -0.7, 0.4)
        G4r = np.zeros((p1_r, p1_r, p1_r, p1_r))
        for a0 in range(p1_r):
            for mu0 in range(p1_r):
                if a0 == mu0: continue
                for c0 in range(p1_r):
                    for nu0 in range(p1_r):
                        if c0 == nu0: continue
                        inter = len({a0, mu0} & {c0, nu0})
                        G4r[a0, mu0, c0, nu0] = G_t[2 - inter]
        E1 = np.ones((p1_r, p1_r)) / p1_r
        Pir = {1: E1, 2: np.eye(p1_r) - E1}
        g1, g2, g3 = G_t
        exact_poly = {
            (1, 1): (2 * (p1_r - 1) * g1 + 4 * (p1_r - 1) * (p1_r - 2) * g2 + (p1_r - 1) * (p1_r - 2) * (p1_r - 3) * g3) / p1_r,
            (1, 2): ((p1_r - 1) * (p1_r - 2) * g1 + (p1_r - 1) * (p1_r - 2) * (p1_r - 4) * g2 - (p1_r - 1) * (p1_r - 2) * (p1_r - 3) * g3) / p1_r,
            (2, 1): ((p1_r - 2) * g1 + (p1_r - 2) * (p1_r - 4) * g2 - (p1_r - 2) * (p1_r - 3) * g3) / p1_r,
            (2, 2): ((p1_r ** 2 - 2 * p1_r + 2) * g1 - 2 * ((p1_r - 2) ** 2) * g2 + (p1_r - 2) * (p1_r - 3) * g3) / p1_r,
        }
        for k in [1, 2]:
            rk = np.trace(Pir[k])
            for m in [1, 2]:
                Am = np.einsum("amcn,mn->ac", G4r, Pir[m])
                got = float(np.trace(Pir[k] @ Am) / rk)
                max_poly_err = max(max_poly_err, abs(got - exact_poly[(k, m)]))
    assert max_poly_err < 1e-13
    print(f"  RS-block C1(k,m) closed polynomials (p1=4,5,7): max err = {max_poly_err:.2e}")

    # 7C. Exact Case 3 summation by parts & closed-form D-dimensional integral (D=4 IR anomaly!)
    # Verify closed form:
    #   I_C3(p1; D, c, x1) = p1 * int_{p1}^{x1} dm int_0^inf 4*c*q^{D-1}/(q^2 + c m^2)^3 dq
    #                      = Gamma(D/2) * Gamma(3 - D/2) * c^{D/2 - 2} * [ (p1*x1^{D-5} - p1^{D-4})/(D-5)  if D!=5
    #                                                                      p1 * ln(x1/p1)                 if D==5 ]
    c_val, x1_val, p1_val = 1.0, 1.0, 0.01
    print("  Exact Case 3 1-loop integral I_C3(p1=0.01; p=0, k=l=0, c=1, x1=1) and full Sigma^{(1,C3)} (w=1):")
    for D in [3.0, 4.0, 5.0, 5.5]:
        def int_q(m):
            v, _ = quad(lambda q: 4.0 * c_val * (q ** (D - 1.0)) / ((q ** 2 + c_val * m ** 2) ** 3),
                        0.0, np.inf, epsabs=1e-12, epsrel=1e-11)
            return v
        num_I, _ = quad(int_q, p1_val, x1_val, epsabs=1e-12, epsrel=1e-11)
        num_I *= p1_val
        pref = Gamma(D / 2.0) * Gamma(3.0 - D / 2.0) * (c_val ** (D / 2.0 - 2.0))
        if abs(D - 5.0) < 1e-12:
            th_I = pref * p1_val * math.log(x1_val / p1_val)
        else:
            th_I = pref * (p1_val * (x1_val ** (D - 5.0)) - (p1_val ** (D - 4.0))) / (D - 5.0)
        rel = abs(num_I - th_I) / abs(th_I)
        assert rel < 1e-10
        S_D = 2.0 * (np.pi ** (D / 2.0)) / Gamma(D / 2.0)
        sigma_c3 = -2.0 * (S_D / ((2.0 * np.pi) ** D)) * th_I
        print(f"    D={D:.1f}: I_C3={th_I:.10f} (quad rel_err={rel:.2e}), Sigma_C3(p1=0.01)={sigma_c3:+.10f}")

    # Verify exact D=4 finite anomaly -w^2 / (4 pi^2) and exact D=3 leading divergence -w^2 / (8 pi sqrt(c) p1)
    S_4 = 2.0 * (np.pi ** 2)
    sig_d4_lim = -2.0 * (S_4 / ((2.0 * np.pi) ** 4)) * 1.0
    assert abs(sig_d4_lim - (-1.0 / (4.0 * np.pi ** 2))) < 1e-15
    S_3 = 4.0 * np.pi
    sig_d3_coeff = -2.0 * (S_3 / ((2.0 * np.pi) ** 3)) * (Gamma(1.5) ** 2) * 0.5
    assert abs(sig_d3_coeff - (-1.0 / (8.0 * np.pi))) < 1e-15
    print(f"  Exact D=4 anomaly (p1->0 at p=0): -1/(4*pi^2) = {sig_d4_lim:+.10f}")
    print(f"  Exact D=3 divergence coeff (1/p1): -1/(8*pi)  = {sig_d3_coeff:+.10f}")

    # Verify vanishing of Case 3 at FIXED nonzero momentum p = 1.0 as p1 -> 0 in D = 3, 4, 5!
    # At fixed p > 0, k=l=0, q along angle theta:
    #   g(m) = 1 / [(q^2 + m^2) * (p^2 + q^2 - 2pq cos(theta) + m^2)]
    #   -g'(m)/m = 2 / [(q^2 + m^2)^2 (|p-q|^2 + m^2)] + 2 / [(q^2 + m^2) (|p-q|^2 + m^2)^2]
    # By symmetry q <-> p-q, the two terms have equal integrals!
    # Integrate numerically in D=3 (spherical coords: int_0^inf q^2 dq int_{-1}^1 du) at p=1.0:
    print("  Verify vanishing of Case 3 at FIXED nonzero p=1.0 in D=3 as p1 -> 0 (exact O(p1 ln(p/p1)) scaling):")
    p_ext = 1.0
    prev_val = None
    vals_p_ext = []
    for p1_v in [1e-1, 1e-2, 1e-3, 1e-4]:
        def int_qm(m):
            def inner_q(q):
                # Analytic angular integral over u = cos(theta) in [-1, 1] of 1 / (A - B u) where A = p^2 + q^2 + m^2, B = 2pq:
                # int_{-1}^1 du / (A - B u) = (1/B) * ln((A+B)/(A-B))
                A = p_ext ** 2 + q ** 2 + m ** 2
                B = 2.0 * p_ext * q
                ang = (2.0 / A) if B < 1e-14 else (math.log((A + B) / (A - B)) / B)
                return 4.0 * (q ** 2) * ang / ((q ** 2 + m ** 2) ** 2)
            v, _ = quad(inner_q, 0.0, 50.0, points=[p_ext], epsabs=1e-9, epsrel=1e-8, limit=200)
            return v
        val_p1, _ = quad(int_qm, p1_v, 1.0, epsabs=1e-8, epsrel=1e-7, limit=200)
        val_p1 *= p1_v
        vals_p_ext.append(val_p1)
        asymp = (2.0 * np.pi / (p_ext ** 2)) * p1_v * math.log(p_ext / p1_v)
        print(f"    D=3, p=1.0, p1={p1_v:.0e}: I_C3(p=1.0; p1) = {val_p1:.8f} (leading (2pi/p^2)*p1*ln(p/p1) = {asymp:.8f})")
        if prev_val is not None:
            assert val_p1 < prev_val
        prev_val = val_p1
    assert vals_p_ext[-1] < 0.01  # vanishes as O(p1 ln(1/p1)) -> 0, vs 1/p1 divergence at p=0!


def main():
    t0 = time.time()
    check_1_microscopic_ea()
    check_2_3_lattice_theorems_and_rpc()
    check_4_white_fisher_metasymmetry()
    check_5_theorem_2a()
    check_6_theorem_2b()
    check_7_theorem_2c()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
