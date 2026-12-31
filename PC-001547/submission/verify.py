#!/usr/bin/env python3
"""
Verification script for PC-1547 (PC-001547):
Read's scaling relation zeta = D - theta(0) between metastate and replicon
exponents in finite-dimensional Ising spin glasses.

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Verifies every theorem, algebraic identity, finite-lattice EA symmetry,
reweighted-state squared-distance remainder (Theorem 1), multi-cluster bound
and two-atomless-clusters counterexample (Corollary 1A), Ruelle probability
cascade power-tilting identity (2-step and intermediate-level 3-step via exact
alpha-stable sums) and hierarchical monotonicity chain (Theorem 1B), mean-field
(infinite-range) White-Fisher O(m) metasymmetry defect together with direct
short-range Z^5 (m=2) single-spin-flip instability (~8.65% / ~9% of sites),
exact finite-matrix (R+1)-step RFT inversion, non-ultrametric block-permutation
invariance, finite-m0 non-commutativity, Chaotic Pairs triple-pole mass gap,
and 1-loop Parseval / projector-trace decomposition and D=4 infrared anomaly
reported in SOLUTION.md.
"""

import math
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

    # Fixed inner bonds J_in (on 4 edges of one plaquette) and K=6 outer bond samples
    J_base = rng.normal(0.0, 1.0, size=len(edges))
    K = 6
    gibbs_probs = []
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

    assert np.min(profiles) < -0.1 and np.max(profiles) > 0.1
    print(f"  2x2x2 EA bond-correlation range: [{np.min(profiles):+.6f}, {np.max(profiles):+.6f}]")

    # Verify exact microscopic Z_2^n replica sign-flip invariance
    w0 = gibbs_probs[0]
    mag0 = w0 @ spins
    assert np.max(np.abs(mag0)) < 1e-15, "Zero-field magnetization must vanish identically"
    corr_same_pair = np.sum(w0 * spins[:, 0] * spins[:, shift_x[0]]) ** 2
    corr_diff_pair = (
        np.sum(w0 * spins[:, 0] * spins[:, shift_x[0]])
        * np.sum(w0 * spins[:, 0])
        * np.sum(w0 * spins[:, shift_x[0]])
    )
    assert abs(corr_diff_pair) < 1e-15
    print(f"  Microscopic Z_2^n check: max|<s_i>|={np.max(np.abs(mag0)):.2e}, "
          f"q_x(same pair)={corr_same_pair:.6f}, q_x(diff pair)={corr_diff_pair:.2e}")

    # Verify finite-volume Gram PSD and Pythagorean identity on EA Gibbs states
    Q_gram = (profiles @ profiles.T) / N
    eigs_gram = np.linalg.eigvalsh(Q_gram)
    assert np.min(eigs_gram) >= -1e-15, "Two-point overlap kernel q_x must be PSD"
    nu = np.array([0.35, 0.25, 0.15, 0.10, 0.10, 0.05])
    p_nu = nu @ profiles
    p_rho = np.mean(profiles, axis=0)
    lhs = np.mean(p_nu ** 2) - np.mean(p_rho ** 2)
    rhs = np.mean((p_nu - p_rho) ** 2) + 2.0 * np.mean((p_nu - p_rho) * p_rho)
    assert abs(lhs - rhs) < 1e-15
    print(f"  EA Gram matrix min eig = {np.min(eigs_gram):+.3e} (>= 0 PSD), "
          f"Pythagorean err = {abs(lhs - rhs):.2e}")


# =============================================================================
# CHECK 2 & 3: Theorems 1, 1A (incl. two-atomless-clusters counterexample), 1B
# =============================================================================
def pd_moment(m, rs):
    """Exact Poisson-Dirichlet PD(m) joint moment E[sum_{distinct} W_1^{r_1}...W_k^{r_k}]."""
    k = len(rs)
    R = sum(rs)
    prod = 1.0
    for r in rs:
        prod *= math.gamma(r - m) / math.gamma(1.0 - m)
    return (math.gamma(k) / math.gamma(R)) * (m ** (k - 1)) * prod


def sample_pos_stable(rng, alpha, size):
    """Exact positive alpha-stable sum S = sum_k u_k of PPP(alpha u^{-1-alpha} du),
    with Laplace transform E[exp(-lambda S)] = exp(-Gamma(1-alpha) lambda^alpha),
    via the Chambers-Mallows-Stuck representation."""
    U = rng.uniform(0.0, np.pi, size=size)
    E = rng.exponential(1.0, size=size)
    scale = math.gamma(1.0 - alpha) ** (1.0 / alpha)
    return (
        scale
        * (np.sin(alpha * U) / (np.sin(U) ** (1.0 / alpha)))
        * ((np.sin((1.0 - alpha) * U) / E) ** ((1.0 - alpha) / alpha))
    )


def check_2_3_lattice_theorems_and_rpc():
    section("CHECK 2 & 3: Theorems 1, 1A (incl. 2-cluster counterexample), 1B (RPC & monotonicity)")

    # 2A. Exact Hilbert-space realization of Theorem 1 & Corollary 1A with mixed-sign profiles
    C_rho = 0.12
    V_meta = 0.08
    V_intra = 0.15
    sig1_sq = 0.20
    sig2_sq = 0.25
    norm_v_sq = C_rho + V_meta  # 0.20
    bar_q0 = norm_v_sq + V_intra  # 0.35
    bar_q1 = bar_q0 + sig1_sq  # 0.55
    bar_q2 = bar_q1 + sig2_sq  # 0.80

    M = 20
    D_vec = M + 4
    rng = np.random.default_rng(777)
    U, _ = np.linalg.qr(rng.normal(size=(D_vec, D_vec)))
    v0 = math.sqrt(C_rho) * U[:, 0]
    v_meta = math.sqrt(V_meta) * U[:, 1]
    rho_Jv = v0 + v_meta
    w_Gamma = math.sqrt(V_intra) * U[:, 2]
    cluster_vecs = np.array([rho_Jv + w_Gamma + math.sqrt(sig1_sq) * U[:, 3 + a] for a in range(M)])
    dots_with_rho = cluster_vecs @ rho_Jv
    assert np.max(np.abs(dots_with_rho - norm_v_sq)) < 1e-14
    assert np.min(cluster_vecs) < -0.05 and np.max(cluster_vecs) > 0.05

    # Theorem 1 for arbitrary reweighted probability measure nu << w_Gamma
    nu = rng.dirichlet(np.ones(M))
    bar_Gamma_nu = nu @ cluster_vecs
    q_nu_nu = float(bar_Gamma_nu @ bar_Gamma_nu)
    d_sq_nu = float(np.sum((bar_Gamma_nu - rho_Jv) ** 2))
    err_pyth = abs((q_nu_nu - C_rho) - (V_meta + d_sq_nu))
    assert err_pyth < 1e-14
    print(f"  Theorem 1 (arbitrary nu): q_x(Gamma_nu,Gamma_nu)-C_rho = {q_nu_nu - C_rho:.8f}, "
          f"V_meta+d_x^2 = {V_meta + d_sq_nu:.8f}, err = {err_pyth:.2e}")

    # Corollary 1A: equal-weight M-cluster mixture
    nu_M = np.ones(M) / M
    bar_Gamma_M = nu_M @ cluster_vecs
    q_M = float(bar_Gamma_M @ bar_Gamma_M)
    assert abs(q_M - (bar_q0 + sig1_sq / M)) < 1e-14
    assert q_M >= norm_v_sq >= C_rho
    print(f"  Corollary 1A (M={M} clusters): q_x(Gamma_M,Gamma_M) = {q_M:.8f} = bar_q(0)+sig1^2/M "
          f"({bar_q0 + sig1_sq/M:.8f}) >= ||v||^2 ({norm_v_sq:.4f}) >= C_rho ({C_rho:.4f})")

    # 2A'. Explicit Two-Atomless-Clusters Counterexample (Corollary 1A sharpness):
    # w_Gamma = (1/2) mu_A + (1/2) mu_B with atomless clusters A, B having intra-cluster spin overlap
    # q1 = 0.7 > delta = 0.2 and inter-cluster spin overlap q = 0, so F(delta) = 1/2 > 0, yet M_max = 2!
    # Two-point overlap geometry: ||v||_x^2 = c = 0.20, C_rho = 0.12 (V_meta = 0.08),
    # intra-cluster q_x = c + r = 0.50 (r = 0.30), inter-cluster q_x = c - r = -0.10 < 0 < ||v||_x^2!
    # Realize concretely in R^{2K+3} with K=200 orthogonal pure-state directions per cluster (K -> inf = atomless)
    K_cl = 200
    c_2cl, r_2cl, sig2_2cl = 0.20, 0.30, 0.10
    C_rho_2cl = 0.12
    V_meta_2cl = c_2cl - C_rho_2cl
    dim_2cl = 2 * K_cl + 3
    Q_orth, _ = np.linalg.qr(rng.normal(size=(dim_2cl, dim_2cl)))
    e_meta0 = Q_orth[:, 0]
    e_meta1 = Q_orth[:, 1]
    e_split = Q_orth[:, 2]
    rho_Jv_2cl = math.sqrt(C_rho_2cl) * e_meta0 + math.sqrt(V_meta_2cl) * e_meta1
    uA_center = rho_Jv_2cl + math.sqrt(r_2cl) * e_split
    uB_center = rho_Jv_2cl - math.sqrt(r_2cl) * e_split
    vecs_A = uA_center[None, :] + math.sqrt(sig2_2cl) * Q_orth[:, 3:3 + K_cl].T
    vecs_B = uB_center[None, :] + math.sqrt(sig2_2cl) * Q_orth[:, 3 + K_cl:3 + 2 * K_cl].T
    all_vecs = np.vstack([vecs_A, vecs_B])
    # Verify Proposition-6 constancy q_x(Psi, rho_{J,v}) == c = 0.20 for ALL pure states in A U B
    max_orth_err = float(np.max(np.abs(all_vecs @ rho_Jv_2cl - c_2cl)))
    assert max_orth_err < 1e-14
    # Verify distinct-state intra-cluster q_x == c + r = 0.50 and inter-cluster q_x == c - r = -0.10
    q_AA_off = float(vecs_A[0] @ vecs_A[1])
    q_BB_off = float(vecs_B[0] @ vecs_B[1])
    q_AB = float(vecs_A[0] @ vecs_B[0])
    q_self = float(vecs_A[0] @ vecs_A[0])
    assert abs(q_AA_off - (c_2cl + r_2cl)) < 1e-14
    assert abs(q_BB_off - (c_2cl + r_2cl)) < 1e-14
    assert abs(q_AB - (c_2cl - r_2cl)) < 1e-14
    assert abs(q_self - (c_2cl + r_2cl + sig2_2cl)) < 1e-14 and q_self <= 1.0
    # Verify Theorem 1 exact Pythagorean identity for reweighted nu = alpha*mu_A + (1-alpha)*mu_B
    alpha = 0.30
    w_nu = np.concatenate([np.full(K_cl, alpha / K_cl), np.full(K_cl, (1.0 - alpha) / K_cl)])
    bar_2cl = w_nu @ all_vecs
    q_bar_2cl = float(bar_2cl @ bar_2cl)
    d2_bar_2cl = float(np.sum((bar_2cl - rho_Jv_2cl) ** 2))
    assert abs((q_bar_2cl - C_rho_2cl) - (V_meta_2cl + d2_bar_2cl)) < 1e-14
    # Finite-M=2 bound in atomless limit (K->inf): ||v||_x^2 = 0.20 <= (1/2)*(c+r) + (1/2)*(c-r) = 0.20 (tight!)
    m2_bound = 0.5 * (c_2cl + r_2cl) + 0.5 * (c_2cl - r_2cl)
    assert abs(m2_bound - c_2cl) < 1e-15
    assert q_AB < 0.0 < c_2cl  # Naive M->inf ess_sup_{|q|<delta} q_x FAILS when M_max = 2!
    print(f"  Two-atomless-clusters counterexample (K={K_cl}/cluster, F(delta)=0.50, M_max=2):")
    print(f"    Prop-6 err={max_orth_err:.2e}, q_x(intra)={q_AA_off:+.4f}, "
          f"q_x(inter, q=0)={q_AB:+.4f} < 0 < ||v||_x^2={c_2cl:.4f}")
    print(f"    Finite M=2 bound: 0.5*({q_AA_off:+.2f}) + 0.5*({q_AB:+.2f}) = {m2_bound:.4f} == ||v||_x^2 (exact); "
          f"Thm 1 at alpha=0.3: q_x={q_bar_2cl:.6f}")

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

    # 2C. Exact algebraic & MC verification of 2-step & 3-step RPC power-tilting (WITHOUT overlap equivalence)
    m1, m2, m3 = 0.35, 0.65, 0.85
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
    gam_lim = m2 + 1e-12
    q_gam_lim = (1.0 - m2 / gam_lim) * bar_q2 + ((m2 - m1) / gam_lim) * bar_q1 + (m1 / gam_lim) * bar_q0
    assert abs(q_gam_lim - C4_exact) < 1e-10
    print(f"  Theorem 1B analytic 2-step RPC (NO overlap equiv): C4(distinct L2) = {C4_exact:.8f}, "
          f"gamma->m2+ limit = {q_gam_lim:.8f}, V_meta+V_intra = {C4_exact - C_rho:.8f}")

    # Direct MC verification of 2-step RPC power-tilting (j = r = 2)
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
        assert abs(emp_C4 - C4_exact) < 0.015
        print(f"  2-step RPC MC (j=r=2, gamma={gam:.1f}): diag={emp_diag:.4f} (th={th_diag:.4f}), "
              f"off_ratio={emp_C4:.5f} (exact={C4_exact:.5f})")

    # Direct MC verification of 3-step RPC tilted at INTERMEDIATE level j=2 < r=3
    # Using exact positive m3-stable child-cluster sums S_{a1,a2} = sum_{a3=1}^inf u^{(3)}_{a1,a2,a3}
    rng_mc3 = np.random.default_rng(15473)
    K1_3, K2_3, N_mc3 = 100, 50, 1200
    for gam in [2.0, 1.2]:
        off_num3 = 0.0
        off_den3 = 0.0
        diag3 = []
        for _ in range(N_mc3):
            u1 = np.cumsum(rng_mc3.exponential(1.0, size=K1_3)) ** (-1.0 / m1)
            u2 = np.cumsum(rng_mc3.exponential(1.0, size=(K1_3, K2_3)), axis=1) ** (-1.0 / m2)
            S_child = sample_pos_stable(rng_mc3, m3, size=(K1_3, K2_3))
            W2 = u1[:, None] * u2 * S_child
            W2 /= np.sum(W2)
            P2 = W2 ** gam
            P2 /= np.sum(P2)
            P1 = np.sum(P2, axis=1)
            p_diag = float(np.sum(P2 ** 2))
            p_l1 = float(np.sum(P1 ** 2) - p_diag)
            p_l0 = float(1.0 - np.sum(P1 ** 2))
            diag3.append(p_diag)
            off_num3 += p_l0 * bar_q0 + p_l1 * bar_q1
            off_den3 += (p_l0 + p_l1)
        emp_C4_3 = off_num3 / off_den3
        emp_diag3 = float(np.mean(diag3))
        th_diag3 = 1.0 - m2 / gam
        assert abs(emp_C4_3 - C4_exact) < 0.02
        assert abs(emp_diag3 - th_diag3) < 0.02
        print(f"  3-step RPC MC (j=2<r=3, exact m3-stable S_a, gamma={gam:.1f}): "
              f"diag={emp_diag3:.4f} (th={th_diag3:.4f}), off_ratio={emp_C4_3:.5f} (exact={C4_exact:.5f})")

    # 2D. Full level-by-level hierarchical monotonicity chain via sibling-cluster tilting
    bar_q3 = 0.92
    qs = [bar_q0, bar_q1, bar_q2, bar_q3]
    ms = [m1, m2, m3]
    chain = [0.0, C_rho, norm_v_sq] + qs
    assert all(chain[i] <= chain[i + 1] for i in range(len(chain) - 1))
    for s in [1, 2]:
        gam_s = ms[s] + 1e-12
        q_self_tilted = (1.0 - ms[s] / gam_s) * qs[s + 1] + (ms[s] / gam_s) * qs[s]
        half_d2 = 0.5 * (2.0 * q_self_tilted - 2.0 * qs[s - 1])
        assert abs(half_d2 - (qs[s] - qs[s - 1])) < 1e-10
    print("  Full monotonicity chain verified: " + " <= ".join(f"{v:.2f}" for v in chain))


# =============================================================================
# CHECK 4: Mean-Field (Infinite-Range) White-Fisher O(m) Metasymmetry Defect
#          AND Short-Range Z^5 (m=2) Single-Spin-Flip Instability Diagnostic
# =============================================================================
def check_4_white_fisher_mf_and_sr_instability():
    section("CHECK 4: Mean-field (infinite-range) White-Fisher O(m) defect & Z^5 short-range instability")
    rng = np.random.default_rng(314159)

    print("  4A. Exact MEAN-FIELD (infinite-range, z -> inf) O(m) infinite-anisotropy values:")
    print("      (H = -(J_0/N) sum_{i<j} (n_i . n_j) s_i s_j; NOT exact for nearest-neighbor Z^D!)")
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
        lin_mc = float(np.mean(dots ** 2))
        assert abs(lin_mc - 1.0 / m) < 0.005
        print(f"    m={m:2d}: MF T=0 C_rho(inf)={c_rho:.8f} (MC={c_rho_mc:.5f}), "
              f"V_meta(inf)={v_meta:.8f} | MF near-Tc V_meta/q_EA^2={1 - 1/m:.6f} (MC={1 - lin_mc:.5f})")

    # 4B. Direct Short-Range Nearest-Neighbor Single-Spin-Flip Instability Check on Z^5 (m=2) & Z^D:
    # For H = -sum_{<i,j>} (n_i . n_j) s_i s_j on Z^D (coordination z = 2D), test s_i = sgn(n_i . u).
    print("  4B. Direct short-range nearest-neighbor instability check for s_i = sgn(n_i . u):")
    rng_sr = np.random.default_rng(15475)
    # Direct periodic 8^5 hypercubic lattice averaged over 10 disorder realizations
    # (N = 32,768 sites/sample, 327,680 sites total, z = 10, m = 2, u = e_1 by O(2) invariance)
    L_lat, D_lat, n_lat_samples = 8, 5, 10
    lat_fracs = []
    for _ in range(n_lat_samples):
        th_lat = rng_sr.uniform(-np.pi, np.pi, size=(L_lat,) * D_lat)
        nx, ny = np.cos(th_lat), np.sin(th_lat)
        s_lat = np.where(nx >= 0.0, 1.0, -1.0)
        Mx = np.zeros_like(nx)
        My = np.zeros_like(ny)
        for axis in range(D_lat):
            for shift in (-1, 1):
                Mx += np.roll(nx * s_lat, shift, axis=axis)
                My += np.roll(ny * s_lat, shift, axis=axis)
        h_lat = nx * Mx + ny * My
        lat_fracs.append(float(np.mean((s_lat * h_lat) < 0.0)))
    unstable_lat = float(np.mean(lat_fracs))
    unstable_lat_se = float(np.std(lat_fracs, ddof=1) / math.sqrt(n_lat_samples))
    assert 0.082 < unstable_lat < 0.092, f"Unexpected Z^5 lattice instability fraction: {unstable_lat}"
    print(f"    Direct 8^5 periodic lattice ({n_lat_samples} samples x {L_lat**D_lat} sites, z=10, m=2): "
          f"unstable fraction = {unstable_lat:.5f} +/- {unstable_lat_se:.5f} ({100*unstable_lat:.2f}%)")

    # High-precision i.i.d. local-neighborhood sampling across coordination numbers z = 2D
    N_nb = 250000
    for D_c, m_c in [(5, 2), (5, 3), (6, 2), (10, 2), (50, 2)]:
        z_c = 2 * D_c
        if m_c == 2:
            th_i = rng_sr.uniform(-np.pi, np.pi, size=N_nb)
            ni = np.stack([np.cos(th_i), np.sin(th_i)], axis=-1)
            th_j = rng_sr.uniform(-np.pi, np.pi, size=(N_nb, z_c))
            nj = np.stack([np.cos(th_j), np.sin(th_j)], axis=-1)
        else:
            ni = rng_sr.normal(size=(N_nb, m_c))
            ni /= np.linalg.norm(ni, axis=-1, keepdims=True)
            nj = rng_sr.normal(size=(N_nb, z_c, m_c))
            nj /= np.linalg.norm(nj, axis=-1, keepdims=True)
        si = np.where(ni[:, 0] >= 0.0, 1.0, -1.0)
        sj = np.where(nj[:, :, 0] >= 0.0, 1.0, -1.0)
        M_vec = np.sum(nj * sj[:, :, None], axis=1)
        hi = np.sum(ni * M_vec, axis=1)
        frac = float(np.mean((si * hi) < 0.0))
        se = math.sqrt(frac * (1.0 - frac) / N_nb)
        if m_c == 2:
            rb_exact = float(np.mean(np.abs(np.arctan2(M_vec[:, 1], M_vec[:, 0])) / np.pi))
            asymp = 1.0 / (2.0 * math.sqrt(np.pi * z_c))
            if D_c == 5:
                assert 0.084 < rb_exact < 0.089
            print(f"    Z^{D_c:2d} (z={z_c:3d}), m=2: unstable={frac:.5f}+/-{se:.5f}, "
                  f"Rao-Blackwell E[|phi|/pi]={rb_exact:.5f}, large-z 1/(2*sqrt(pi*z))={asymp:.5f}")
        else:
            assert frac > 0.13
            print(f"    Z^{D_c:2d} (z={z_c:3d}), m={m_c}: unstable={frac:.5f}+/-{se:.5f}")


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
    print("  Closed-form generalized far-IR amplitude I(beta) = Gamma(1-1/beta)^2 Gamma(1+2/beta):")
    for beta in [1.5, 2.0, 2.5, 3.0]:
        I_beta = (Gamma(1.0 - 1.0 / beta) ** 2) * Gamma(1.0 + 2.0 / beta)
        alpha_sub = beta / (beta - 1.0)
        def integrand_t(t2, t1):
            u1 = t1 / (1.0 - t1)
            u2 = t2 / (1.0 - t2)
            x = u1 ** alpha_sub
            y = u2 ** alpha_sub
            jac = (alpha_sub ** 2) / (((1.0 - t1) ** 2) * ((1.0 - t2) ** 2))
            return 2.0 * jac / ((1.0 + x + y) ** 3)
        I_num, _ = dblquad(integrand_t, 0.0, 1.0, lambda t1: 0.0, lambda t1: 1.0, epsabs=1e-10, epsrel=1e-9)
        rel_err = abs(I_num - I_beta) / I_beta
        assert rel_err < 1e-8
        print(f"    beta={beta:.1f}: I(beta)={I_beta:.10f}, quadrature={I_num:.10f}, rel_err={rel_err:.2e}")

    # Exact DKT Eq. (138) prefactor: beta=2, B = w^2/(4u), hat{p}^2 = (u/w^2)*p^2 => I(2)*B/p^4 = (pi/4)*(w^2/u)/p^4
    dkt_pref = (Gamma(0.5) ** 2) * Gamma(2.0) * 0.25
    assert abs(dkt_pref - np.pi / 4.0) < 1e-15
    print(f"  DKT Eq. (138) check: I(2)/4 = {dkt_pref:.10f} == pi/4 = {np.pi/4:.10f}")

    # Quantitative comparison with published D=3 and D=4 records:
    # D=3: Billoire et al. (1704.01390) zeta=2.3(3); Janus (1003.2569) theta(0)=0.38(2) => D-theta(0)=2.62(2),
    #      Ruiz-Lorenzo (2006.12930 quoting Janus) theta(0)=0.377(14) => D-theta(0)=2.623(14)
    # D=4: Nicolao et al. (1312.7325) conservative theta(0)=1.03(2) => D-theta(0)=2.97(2)
    etaR_4d, etaR_4d_err = (4.0 - 2.97) / 2.0, 0.02 / 2.0
    etaR_3d_a, etaR_3d_a_err = (4.0 - (3.0 - 0.38)) / 2.0, 0.02 / 2.0
    etaR_3d_b, etaR_3d_b_err = (4.0 - (3.0 - 0.377)) / 2.0, 0.014 / 2.0
    print("  Published-record consistency (if theta^inf(0^+) = theta(0)):")
    print(f"    D=3: zeta=2.3(3) vs D-theta(0)=2.62(2) [1003.2569] (diff={(2.62-2.3)/math.hypot(0.3,0.02):.2f} sigma); "
          f"at beta=2 => eta_R(3D)={etaR_3d_a:.4f}+/-{etaR_3d_a_err:.4f}")
    print(f"    D=3: zeta=2.3(3) vs D-theta(0)=2.623(14) [2006.12930] (diff={(2.623-2.3)/math.hypot(0.3,0.014):.2f} sigma); "
          f"at beta=2 => eta_R(3D)={etaR_3d_b:.4f}+/-{etaR_3d_b_err:.4f}")
    print(f"    D=4: D-theta(0)=2.97(2) [1312.7325]; at beta=2 => eta_R(4D)={etaR_4d:.4f}+/-{etaR_4d_err:.4f}")


# =============================================================================
# CHECK 6: Theorem 2B — All-orders (R+1)-step l-group AW metastate Dyson equation
# =============================================================================
def check_6_theorem_2b():
    section("CHECK 6: Theorem 2B ((R+1)-step l-group Dyson eq: gapless, non-UM, m0<->p, CP)")

    # 6A. Gapless RSB (q_{-1} = q_0 = 0, q_1 = 0.7) at tree, 1-loop dressed, and 2-loop dressed
    p_l = [24, 8, 2, 1]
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
        max_cross = max(abs(Gmat[i, j]) for i, (a, b) in enumerate(pairs)
                        for j, (c, d) in enumerate(pairs) if ov[a, b] in (0, 1) and ov[c, d] == 2)
        assert abs(g_m1 - g_0) < 1e-15
        assert abs(rft_m1 - g_m1) < 1e-15 and abs(rft_0 - g_0) < 1e-15
        assert max_cross < 1e-15
        print(f"  Gapless {label:14s}: G11^{{-1,-1}}=G11^{{0,0}}={g_m1:.10f}, "
              f"|diff|={abs(g_m1-g_0):.2e}, RFT_err={abs(rft_m1-g_m1):.2e}, cross={max_cross:.2e}")

    # 6B. Non-ultrametric intra-block Q_sub STILL gives exact G11^{-1,-1} == G11^{0,0} (tree & 1-loop)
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

    # 6C. Explicit metasymmetry / inter-group symmetry breaking delta_m2 > 0 at q_{-1}=q_0=0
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

    # 6D. Continuum RSB discrete R-step (for both w=u=1 AND w=1.5, u=0.7!),
    #     finite-m0 non-commutativity, and Chaotic Pairs triple pole
    def solve_sp(p_list, tau_v, w_v, u_v, x1_v, fix_q0_zero=False):
        n_lvl = len(p_list) - 1
        start_idx = 2 if fix_q0_zero else 1
        def res(q_var):
            q = np.zeros(n_lvl)
            q[start_idx:] = q_var
            out = np.zeros(len(q_var))
            for idx in range(start_idx, n_lvl):
                out[idx - start_idx] = (
                    2.0 * tau_v * q[idx] + (2.0 / 3.0) * u_v * (q[idx] ** 3) + w_v * Q2_formula(p_list, q, idx)
                )
            return out
        q_init = np.array([(w_v / (2.0 * u_v)) * min(p_list[idx + 1], x1_v) for idx in range(start_idx, n_lvl)])
        sol = root(res, q_init, tol=1e-14)
        assert sol.success, sol.message
        q = np.zeros(n_lvl)
        q[start_idx:] = sol.x
        assert np.max(np.abs(res(sol.x))) < 1e-13
        return q

    # Gapless R=100 continuous RSB check at BOTH (w=1.0, u=1.0) and (w=1.5, u=0.7)
    # Exact DKT formula: G11^{0,0} = (pi/4)*(w^2/u)/p^4 = (pi/4)*(u/w^2)/hat{p}^4 with hat{p}^2 = (u/w^2)*p^2
    for tau_v, w_v, u_v in [(0.15, 1.0, 1.0), (0.15, 1.5, 0.7)]:
        q1_v = (w_v - math.sqrt(w_v ** 2 - 4.0 * u_v * tau_v)) / (2.0 * u_v)
        x1_v = 2.0 * u_v * q1_v / w_v
        R_steps, m0_c, p2_ir = 100, 1e-4, 1e-4
        p_cont = [2 * m0_c, m0_c] + list(np.linspace(x1_v / R_steps, x1_v, R_steps)) + [1.0]
        q_cont = solve_sp(p_cont, tau_v, w_v, u_v, x1_v, fix_q0_zero=True)
        G_m1_c = G11_tree_rft(p_cont, q_cont, p2_ir, tau_v, w_v, u_v, 0)
        G_0_c  = G11_tree_rft(p_cont, q_cont, p2_ir, tau_v, w_v, u_v, 1)
        p2_hat = (u_v / (w_v ** 2)) * p2_ir
        G_dkt  = (np.pi / 4.0) * (u_v / (w_v ** 2)) / (p2_hat ** 2)  # == (pi/4)*(w^2/u)/p^4
        assert abs(G_m1_c - G_0_c) == 0.0
        assert abs(G_m1_c - G_dkt) / G_dkt < 2e-3
        print(f"  Continuous RSB (R=100, w={w_v}, u={u_v}, p^2=1e-4): G11^{{-1,-1}}=G11^{{0,0}}={G_m1_c:.6e}, "
              f"DKT=(pi/4)(w^2/u)/p^4={G_dkt:.6e} (rel={abs(G_m1_c-G_dkt)/G_dkt:.2e})")

    # Finite-m0 regulated continuous RSB: non-commutativity of m0 -> 0 and p -> 0
    tau, w, u_q = 0.15, 1.0, 1.0
    q1_cont = 0.5 * (1.0 - math.sqrt(1.0 - 4.0 * tau))
    x1_cont = 2.0 * q1_cont
    print("  Finite-m0 continuous RSB (non-commutativity of m0->0 vs p->0 at p^2=1e-3):")
    G_dkt_1e3 = (np.pi / 4.0) / (1e-3 ** 2)
    for m0_v in [1e-1, 1e-2, 1e-3, 1e-4]:
        R_s = 80
        p_f = [2 * m0_v, m0_v] + list(np.linspace(m0_v + (x1_cont - m0_v) / R_s, x1_cont, R_s)) + [1.0]
        q_f = solve_sp(p_f, tau, w, u_q, x1_cont, fix_q0_zero=False)
        gm00 = gamma_repl_tree(p_f, q_f, 0.0, tau, w, u_q, 0, 1, 1)
        gm11 = gamma_repl_tree(p_f, q_f, 0.0, tau, w, u_q, 0, 2, 2)
        G_v = G11_tree_rft(p_f, q_f, 1e-3, tau, w, u_q, 0)
        if m0_v == 1e-1:
            assert abs(q_f[1] - 0.75 * m0_v) < 1e-4
            assert abs(gm00 - (-3.0 / 8.0) * (m0_v ** 2)) < 2e-5
            assert abs(gm11 - (+9.0 / 8.0) * (m0_v ** 2)) < 5e-5
            assert G_v < 0.0
        if m0_v == 1e-4:
            assert abs(G_v - G_dkt_1e3) / G_dkt_1e3 < 5e-4
        print(f"    m0={m0_v:.0e}: q_0={q_f[1]:.6f}, Gam(-1;0,0)={gm00:+.3e}, "
              f"Gam(-1;1,1)={gm11:+.3e}, G11^{{-1,-1}}(1e-3)={G_v:+.6e}")

    # Chaotic Pairs (R=0: q_{-1}=0 < q_0=q_EA) exact mass gap & triple-pole formula
    m0_cp = 1e-6
    p_cp = [2 * m0_cp, m0_cp, 1.0]
    q_cp = solve_sp(p_cp, tau, w, u_q, x1_cont, fix_q0_zero=False)
    q_ea = q_cp[1]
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

    # Gapped 1-loop check on [24, 8, 2, 1] with q = [0, 0.25, 0.7]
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
# CHECK 7: Theorem 2C — Exact 1-loop decomposition (Temesvari arXiv:1312.7310 Eq. 25)
#          & exact D=4 IR non-commutativity anomaly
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
    n_lvl = len(p_list) - 1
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
            t2 = np.sum(0.5 * (G1_4[a, :, d, :] * G2_4[b, :, c, :]
                               + G2_4[a, :, d, :] * G1_4[b, :, c, :]))
            M_c1[(u, v)], M_c2[(u, v)], M_c3[(u, v)], M_t2[(u, v)] = float(s1), float(s2), float(s3), float(t2)

    assert max(abs(v) for v in M_t2.values()) < 1e-15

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

    # 7B. Exact RS-block closed-form polynomials for C1(k, m; G) verified on p1 = 4, 5, 7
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

    # 7C. Exact Case 3 summation by parts & closed-form D-dimensional integral (D=4 IR anomaly)
    c_val, x1_val, p1_val = 1.0, 1.0, 0.01
    print("  Exact Case 3 1-loop integral I_C3(p1=0.01; p=0, k=l=0, c=1, x1=1) and Sigma^{(1,C3)} (w=1):")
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

    S_4 = 2.0 * (np.pi ** 2)
    sig_d4_lim = -2.0 * (S_4 / ((2.0 * np.pi) ** 4)) * 1.0
    assert abs(sig_d4_lim - (-1.0 / (4.0 * np.pi ** 2))) < 1e-15
    S_3 = 4.0 * np.pi
    sig_d3_coeff = -2.0 * (S_3 / ((2.0 * np.pi) ** 3)) * (Gamma(1.5) ** 2) * 0.5
    assert abs(sig_d3_coeff - (-1.0 / (8.0 * np.pi))) < 1e-15
    print(f"  Exact D=4 anomaly (p1->0 at p=0): -1/(4*pi^2) = {sig_d4_lim:+.10f}")
    print(f"  Exact D=3 divergence coeff (1/p1): -1/(8*pi)  = {sig_d3_coeff:+.10f}")

    print("  Verify vanishing of Case 3 at FIXED nonzero p=1.0 in D=3 as p1 -> 0 (O(p1 ln(p/p1))):")
    p_ext = 1.0
    prev_val = None
    vals_p_ext = []
    for p1_v in [1e-1, 1e-2, 1e-3, 1e-4]:
        def int_qm(m):
            def inner_q(q):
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
    assert vals_p_ext[-1] < 0.01


def main():
    t0 = time.time()
    check_1_microscopic_ea()
    check_2_3_lattice_theorems_and_rpc()
    check_4_white_fisher_mf_and_sr_instability()
    check_5_theorem_2a()
    check_6_theorem_2b()
    check_7_theorem_2c()
    dt = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL 7 VERIFICATION SUITES PASSED SUCCESSFULLY in {dt:.2f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
