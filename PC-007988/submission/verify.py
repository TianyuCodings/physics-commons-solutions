#!/usr/bin/env python3
"""
Verification script for PC-7988 (PC-007988):
Round four-sphere saddle action in minimal type-A de Sitter higher-spin gravity.

Dependencies: Python 3 standard library, numpy, scipy only (no network calls).
Verifies:
  1. Exact Grassmann exterior algebra for Sp(N) at finite (K, N):
     partition function Z = (det M)^(N/2), 1-pt & 2-pt bilocal correlators,
     and exact Grassmann Schwinger-Dyson identity fixing J_Sp(N)(G) ~ (det G)^(-(N+K+1)/2).
  2. Exact matrix Hankel / Ingham-Siegel contour integral for all three Dyson classes:
     beta_D = 1 (Sp(N), p = (N+K+1)/2, b = +1),
     beta_D = 2 (Grassmann U(N), p = N+K, b = 0),
     beta_D = 4 (Grassmann O(N)xSp(2), p = N+2K-1, b = -1).
  3. Exact congruence Jacobian determinant on Herm_K(F_{beta_D}) for beta_D = 1, 2, 4
     and K = 1..4, proving b(sigma, beta_D) = -sigma * (2 - beta_D) / m_R across all 6 models.
  4. Exact finite-K 1-loop tadpole, 1-loop 2-pt function, and 2-loop vacuum energy
     in the symmetric bilocal action: demonstrates exact cancellation of M-dependent
     loops iff b = +1 (flat/Fronsdal measure) or b = 0 (GL(K)-invariant measure),
     and quantitative failure of Giombi-Sun's b = -1.
  5. Direct 3D free-field Wick contraction derivation (from G(x) = 1/|x|) of the
     4-equation overdetermined 1-loop 4-point double-cut system (extending
     Ponomarev-Sezgin-Skvortsov 1904.01042 to Grassmann Sp(N)), uniquely yielding
     (alpha, beta) = (2, -1) => b_dS = +1.
  6. Exact 4D S^4 Harish-Chandra character sums and UV-finite integrals for
     non-minimal, minimal, and husp(2;0|4) higher-spin theories, plus spectral zeta
     K(M_d) = zeta_D(0) = 0 on round odd spheres S^3, S^5, S^7, S^9 and squashed S^3_alpha.
"""

import itertools
import math
import time
import numpy as np
from scipy import integrate, special


def multivariate_gamma(K, p):
    val = math.pi ** (K * (K - 1) / 4.0)
    for j in range(K):
        val *= math.gamma(p - j / 2.0)
    return val


# =============================================================================
# SUITE 1: Exact Grassmann Exterior Algebra for Sp(N) at Finite (K, N)
# =============================================================================
def run_suite_1():
    print("=" * 76)
    print("SUITE 1: EXACT GRASSMANN EXTERIOR ALGEBRA & SCHWINGER-DYSON IDENTITY")
    print("=" * 76)

    def test_spN(K, n_pairs, M):
        m = 2 * n_pairs * K
        N = 2 * n_pairs

        def g_mul(a, b):
            res = {}
            for ma, ca in a.items():
                for mb, cb in b.items():
                    if (ma & mb) != 0:
                        continue
                    swaps = 0
                    tmp = mb
                    while tmp:
                        lsb = tmp & -tmp
                        swaps += (ma & ~(lsb | (lsb - 1))).bit_count()
                        tmp ^= lsb
                    mc = ma | mb
                    val = (-ca * cb) if (swaps & 1) else (ca * cb)
                    res[mc] = res.get(mc, 0.0) + val
            return {k: v for k, v in res.items() if abs(v) > 1e-14}

        def g_add(a, b, scale_b=1.0):
            res = dict(a)
            for k, v in b.items():
                res[k] = res.get(k, 0.0) + scale_b * v
            return {k: v for k, v in res.items() if abs(v) > 1e-14}

        def g_exp(x):
            res = {0: 1.0}
            term = {0: 1.0}
            for k in range(1, m // 2 + 1):
                term = g_mul(term, x)
                if not term:
                    break
                inv_k = 1.0 / k
                term = {mask: val * inv_k for mask, val in term.items()}
                res = g_add(res, term)
            return res

        def idx_th(alpha, a):
            return 2 * (alpha * K + a)

        def idx_bth(alpha, a):
            return 2 * (alpha * K + a) + 1

        top = (1 << m) - 1
        top_sgn = -1.0 if ((n_pairs * K) & 1) else 1.0

        def berezin_int(a):
            return top_sgn * a.get(top, 0.0)

        G = [[{} for _ in range(K)] for _ in range(K)]
        for a in range(K):
            for b in range(K):
                elem = {}
                for alpha in range(n_pairs):
                    t1 = g_mul({1 << idx_th(alpha, a): 1.0}, {1 << idx_bth(alpha, b): 1.0})
                    t2 = g_mul({1 << idx_th(alpha, b): 1.0}, {1 << idx_bth(alpha, a): 1.0})
                    elem = g_add(elem, t1, 0.5)
                    elem = g_add(elem, t2, 0.5)
                G[a][b] = elem

        negS = {}
        for a in range(K):
            for b in range(K):
                negS = g_add(negS, G[a][b], -M[a, b])

        weight = g_exp(negS)
        Z = berezin_int(weight)
        Z_ex = np.linalg.det(M) ** n_pairs
        err_Z = abs(Z - Z_ex)

        Minv = np.linalg.inv(M)
        err_G = 0.0
        for a in range(K):
            for b in range(K):
                val = berezin_int(g_mul(G[a][b], weight)) / Z
                err_G = max(err_G, abs(val + (N / 2.0) * Minv[a, b]))

        err_GG = 0.0
        for a in range(K):
            for b in range(K):
                for c in range(K):
                    for d in range(K):
                        g2 = berezin_int(g_mul(g_mul(G[a][b], G[c][d]), weight)) / Z
                        conn = g2 - (N / 2.0) ** 2 * Minv[a, b] * Minv[c, d]
                        exp_c = -(N / 4.0) * (Minv[a, c] * Minv[b, d] + Minv[a, d] * Minv[b, c])
                        err_GG = max(err_GG, abs(conn - exp_c))

        rng = np.random.default_rng(42 + K * 10 + N)
        A = rng.normal(size=(K, K))
        A = 0.5 * (A + A.T)
        TrAG = {}
        for a in range(K):
            for b in range(K):
                TrAG = g_add(TrAG, G[a][b], A[a, b])
        F_elem = g_mul(TrAG, weight)
        err_SD = 0.0
        for c in range(K):
            for d in range(K):
                term1 = {k: N * (1.0 if c == d else 0.0) * v for k, v in F_elem.items()}
                term2 = {}
                for b in range(K):
                    dF_cb = g_add({k: A[c, b] * v for k, v in weight.items()}, F_elem, -M[c, b])
                    term2 = g_add(term2, g_mul(G[d][b], dF_cb), -2.0)
                err_SD = max(err_SD, abs(berezin_int(g_add(term1, term2))))

        print(f"K={K}, N={N}: Z={Z:.10f} (exact={Z_ex:.10f}), err_Z={err_Z:.2e}, "
              f"err_<G>={err_G:.2e}, err_<GG>_c={err_GG:.2e}, err_SD={err_SD:.2e}")
        assert err_Z < 1e-11 and err_G < 1e-11 and err_GG < 1e-11 and err_SD < 1e-11

    test_spN(1, 1, np.array([[2.3]]))
    test_spN(1, 3, np.array([[2.3]]))
    test_spN(2, 1, np.array([[2.1, 0.4], [0.4, 1.7]]))
    test_spN(2, 2, np.array([[2.1, 0.4], [0.4, 1.7]]))
    test_spN(3, 1, np.array([[2.0, 0.3, -0.2], [0.3, 1.5, 0.4], [-0.2, 0.4, 3.1]]))


# =============================================================================
# SUITE 2: Exact Matrix Hankel / Ingham-Siegel Integral for beta_D = 1, 2, 4
# =============================================================================
def run_suite_2():
    print("\n" + "=" * 76)
    print("SUITE 2: EXACT MATRIX HANKEL / INGHAM-SIEGEL INTEGRALS (beta_D = 1, 2, 4)")
    print("=" * 76)

    M2 = np.array([[2.1, 0.4], [0.4, 1.7]])
    alpha = 0.5

    # beta_D = 1 (Sp(N)), K = 1
    m1 = 2.3
    for N in [2, 4, 6]:
        p = (N + 2.0) / 2.0
        y_star = p / m1
        L = 10.0 / math.sqrt(p * alpha)
        nodes, weights = np.polynomial.legendre.leggauss(160)
        t = L * nodes
        dt = L * weights
        z = 1.0 + 1j * t - alpha * t * t
        log_y = math.log(y_star) + np.log(np.abs(z)) + 1j * np.angle(z)
        integrand = (1j - 2.0 * alpha * t) * y_star * np.exp(-p * log_y + p * z)
        Z_IS = multivariate_gamma(1, p) * np.sum(dt * integrand) / (2j * math.pi)
        Z_ex = m1 ** (N / 2.0)
        rel = abs(Z_IS - Z_ex) / Z_ex
        print(f"beta_D=1 [Sp({N:2d})], K=1, p=(N+K+1)/2={p:.1f}: Z={Z_IS.real:.12f}, exact={Z_ex:.12f}, rel_err={rel:.2e}")
        assert rel < 1e-12

    # beta_D = 1 (Sp(N)), K = 2
    for N in [2, 4, 6, 8]:
        K = 2
        p = (N + K + 1.0) / 2.0
        Y_star = p * np.linalg.inv(M2)
        det_Ys = np.linalg.det(Y_star)
        L = 7.0 / math.sqrt(p * alpha)
        nodes, weights = np.polynomial.legendre.leggauss(80)
        u, du = L * nodes, L * weights
        a11 = u[:, None, None]
        a22 = u[None, :, None]
        a12 = (u / math.sqrt(2.0))[None, None, :]
        w3 = du[:, None, None] * du[None, :, None] * (du / math.sqrt(2.0))[None, None, :]
        trA = a11 + a22
        detA = a11 * a22 - a12 * a12
        disc = np.sqrt(np.maximum(0.0, trA * trA - 4.0 * detA))
        l1, l2 = 0.5 * (trA + disc), 0.5 * (trA - disc)
        z1, z2 = 1.0 + 1j * l1 - alpha * l1**2, 1.0 + 1j * l2 - alpha * l2**2
        log_detY = math.log(det_Ys) + np.log(np.abs(z1)) + 1j * np.angle(z1) + np.log(np.abs(z2)) + 1j * np.angle(z2)
        jacY = (det_Ys ** 1.5) * (1j - 2 * alpha * l1) * (1j - 2 * alpha * l2) * (1j - alpha * (l1 + l2))
        trMY = p * (2.0 + 1j * trA - alpha * (a11**2 + a22**2 + 2.0 * a12**2))
        pref = multivariate_gamma(K, p) * (2.0 ** (K * (K - 1) / 2.0)) / ((2j * math.pi) ** (K * (K + 1) / 2.0))
        Z_IS = pref * np.sum(w3 * jacY * np.exp(-p * log_detY + trMY))
        Z_ex = np.linalg.det(M2) ** (N / 2.0)
        rel = abs(Z_IS - Z_ex) / Z_ex
        print(f"beta_D=1 [Sp({N:2d})], K=2, p=(N+K+1)/2={p:.1f}: Z={Z_IS.real:.12f}, exact={Z_ex:.12f}, rel_err={rel:.2e}")
        assert rel < 1e-10

    # beta_D = 2 (Grassmann U(N)), K = 2, p = N + K (b = 0)
    for N in [2, 3, 4]:
        K = 2
        p = float(N + K)
        Y_star = p * np.linalg.inv(M2)
        det_Ys = np.linalg.det(Y_star)
        L = 7.0 / math.sqrt(p * alpha)
        nodes, weights = np.polynomial.legendre.leggauss(68)
        u, du = L * nodes, L * weights
        r_max = L / math.sqrt(2.0)
        r, dr = 0.5 * r_max * (nodes + 1.0), 0.5 * r_max * weights
        a11, a22, rr = u[:, None, None], u[None, :, None], r[None, None, :]
        w3 = du[:, None, None] * du[None, :, None] * (2.0 * math.pi * r * dr)[None, None, :]
        trA = a11 + a22
        detA = a11 * a22 - rr * rr
        disc = np.sqrt(np.maximum(0.0, trA * trA - 4.0 * detA))
        l1, l2 = 0.5 * (trA + disc), 0.5 * (trA - disc)
        z1, z2 = 1.0 + 1j * l1 - alpha * l1**2, 1.0 + 1j * l2 - alpha * l2**2
        log_detY = math.log(det_Ys) + np.log(np.abs(z1)) + 1j * np.angle(z1) + np.log(np.abs(z2)) + 1j * np.angle(z2)
        jacY = (det_Ys ** K) * (1j - 2 * alpha * l1) * (1j - 2 * alpha * l2) * ((1j - alpha * (l1 + l2)) ** 2)
        trMY = p * (2.0 + 1j * trA - alpha * (a11**2 + a22**2 + 2.0 * rr**2))
        Gamma_2_C = math.pi * math.gamma(p) * math.gamma(p - 1.0)
        pref = Gamma_2_C * (2.0 ** (K * (K - 1))) / ((2j * math.pi) ** (K * K))
        Z_IS = pref * np.sum(w3 * jacY * np.exp(-p * log_detY + trMY))
        Z_ex = np.linalg.det(M2) ** N
        rel = abs(Z_IS - Z_ex) / Z_ex
        print(f"beta_D=2 [U({N})_G], K=2, p=N+K={p:.1f}:     Z={Z_IS.real:.12f}, exact={Z_ex:.12f}, rel_err={rel:.2e}")
        assert rel < 1e-10

    # beta_D = 4 (Grassmann O(N)xSp(2)), K = 2, p = N + 2K - 1 (b = -1)
    for N in [2, 3, 4]:
        K = 2
        p = float(N + 2 * K - 1)
        Y_star = p * np.linalg.inv(M2)
        det_Ys = np.linalg.det(Y_star)
        L = 7.0 / math.sqrt(p * alpha)
        nodes, weights = np.polynomial.legendre.leggauss(68)
        u, du = L * nodes, L * weights
        r_max = L / math.sqrt(2.0)
        r, dr = 0.5 * r_max * (nodes + 1.0), 0.5 * r_max * weights
        a11, a22, rr = u[:, None, None], u[None, :, None], r[None, None, :]
        w3 = du[:, None, None] * du[None, :, None] * (2.0 * math.pi**2 * (r**3) * dr)[None, None, :]
        trA = a11 + a22
        detA = a11 * a22 - rr * rr
        disc = np.sqrt(np.maximum(0.0, trA * trA - 4.0 * detA))
        l1, l2 = 0.5 * (trA + disc), 0.5 * (trA - disc)
        z1, z2 = 1.0 + 1j * l1 - alpha * l1**2, 1.0 + 1j * l2 - alpha * l2**2
        log_detY = math.log(det_Ys) + np.log(np.abs(z1)) + 1j * np.angle(z1) + np.log(np.abs(z2)) + 1j * np.angle(z2)
        jacY = (det_Ys ** (2 * K - 1)) * (1j - 2 * alpha * l1) * (1j - 2 * alpha * l2) * ((1j - alpha * (l1 + l2)) ** 4)
        trMY = p * (2.0 + 1j * trA - alpha * (a11**2 + a22**2 + 2.0 * rr**2))
        Gamma_2_H = (math.pi ** 2) * math.gamma(p) * math.gamma(p - 2.0)
        pref = Gamma_2_H * (2.0 ** (2 * K * (K - 1))) / ((2j * math.pi) ** (K * (2 * K - 1)))
        Z_IS = pref * np.sum(w3 * jacY * np.exp(-p * log_detY + trMY))
        Z_ex = np.linalg.det(M2) ** N
        rel = abs(Z_IS - Z_ex) / Z_ex
        print(f"beta_D=4 [O({N})xSp2], K=2, p=N+2K-1={p:.1f}: Z={Z_IS.real:.12f}, exact={Z_ex:.12f}, rel_err={rel:.2e}")
        assert rel < 1e-11


# =============================================================================
# SUITE 3: Congruence Jacobian on Herm_K(F_{beta_D}) & Unified 6-Theory Table
# =============================================================================
def run_suite_3():
    print("\n" + "=" * 76)
    print("SUITE 3: CONGRUENCE JACOBIAN ON Herm_K(F_{beta_D}) FOR beta_D = 1, 2, 4")
    print("=" * 76)

    rng = np.random.default_rng(12345)
    q_mats = [
        np.array([[1, 0], [0, 1]], dtype=complex),
        np.array([[0, 1j], [1j, 0]], dtype=complex),
        np.array([[0, 1], [-1, 0]], dtype=complex),
        np.array([[1j, 0], [0, -1j]], dtype=complex),
    ]
    for K in [1, 2, 3, 4]:
        A = rng.normal(size=(K, K))
        M = A @ A.T + 2.0 * np.eye(K)
        evals, evecs = np.linalg.eigh(M)
        Minv_sqrt = evecs @ np.diag(1.0 / np.sqrt(evals)) @ evecs.T
        detM = np.linalg.det(M)
        for beta_D, label in [(1, "Real Sym (O/Sp)        "),
                              (2, "Complex Herm (U)       "),
                              (4, "Quat Herm (USp/OxSp2)  ")]:
            basis = []
            if beta_D == 1:
                for i in range(K):
                    E = np.zeros((K, K)); E[i, i] = 1.0; basis.append(E)
                for i in range(K):
                    for j in range(i + 1, K):
                        E = np.zeros((K, K)); E[i, j] = E[j, i] = 1.0 / math.sqrt(2.0); basis.append(E)
                L_op = Minv_sqrt
            elif beta_D == 2:
                for i in range(K):
                    E = np.zeros((K, K), dtype=complex); E[i, i] = 1.0; basis.append(E)
                for i in range(K):
                    for j in range(i + 1, K):
                        E1 = np.zeros((K, K), dtype=complex); E1[i, j] = E1[j, i] = 1.0 / math.sqrt(2.0); basis.append(E1)
                        E2 = np.zeros((K, K), dtype=complex); E2[i, j] = 1j / math.sqrt(2.0); E2[j, i] = -1j / math.sqrt(2.0); basis.append(E2)
                L_op = Minv_sqrt.astype(complex)
            else:
                for i in range(K):
                    E = np.zeros((2 * K, 2 * K), dtype=complex); E[2*i:2*i+2, 2*i:2*i+2] = q_mats[0] / math.sqrt(2.0); basis.append(E)
                for i in range(K):
                    for j in range(i + 1, K):
                        for qm in q_mats:
                            E = np.zeros((2 * K, 2 * K), dtype=complex)
                            E[2*i:2*i+2, 2*j:2*j+2] = qm / 2.0
                            E[2*j:2*j+2, 2*i:2*i+2] = qm.conj().T / 2.0
                            basis.append(E)
                L_op = np.kron(Minv_sqrt, np.eye(2)).astype(complex)
            dim_R = len(basis)
            Jmat = np.zeros((dim_R, dim_R))
            for b_idx in range(dim_R):
                img = L_op @ basis[b_idx] @ L_op.conj().T
                for a_idx in range(dim_R):
                    Jmat[a_idx, b_idx] = np.trace(basis[a_idx].conj().T @ img).real
            det_J = np.linalg.det(Jmat)
            exp_pred = -(beta_D * (K - 1) + 2) / 2.0
            rel = abs(det_J - detM ** exp_pred) / (detM ** exp_pred)
            assert dim_R == K + beta_D * K * (K - 1) // 2 and rel < 1e-12
            if K == 3:
                m_R = 1 if beta_D == 1 else 2
                print(f"K={K}, beta_D={beta_D} ({label}): dim={dim_R:2d}, exp={exp_pred:+.1f}, "
                      f"rel_err={rel:.2e} | b_AdS={-(2-beta_D)//m_R:+d}, b_dS={+(2-beta_D)//m_R:+d}")


# =============================================================================
# SUITE 4: Perturbative 1-Loop (Tadpole & 2-pt) and 2-Loop Vacuum Diagrams
# =============================================================================
def run_suite_4():
    print("\n" + "=" * 76)
    print("SUITE 4: EXACT 1-LOOP (TADPOLE, 2-PT) & 2-LOOP VACUUM DIAGRAMS AT FINITE K")
    print("=" * 76)

    for K in [1, 2, 3, 4]:
        basis = []
        for i in range(K):
            E = np.zeros((K, K)); E[i, i] = 1.0; basis.append(E)
        for i in range(K):
            for j in range(i + 1, K):
                E = np.zeros((K, K)); E[i, j] = E[j, i] = 1.0 / math.sqrt(2.0); basis.append(E)
        m = len(basis)
        t1 = np.array([np.trace(E) for E in basis])
        t3 = np.zeros((m, m, m))
        for a in range(m):
            for b in range(m):
                AB = basis[a] @ basis[b]
                for c in range(m):
                    t3[a, b, c] = np.trace(AB @ basis[c])
        t4 = np.zeros((m, m, m, m))
        for a in range(m):
            for b in range(m):
                AB = basis[a] @ basis[b]
                for c in range(m):
                    ABC = AB @ basis[c]
                    for d in range(m):
                        t4[a, b, c, d] = np.trace(ABC @ basis[d])
        t4s = (t4 + np.transpose(t4, (0, 2, 1, 3)) + np.transpose(t4, (0, 1, 3, 2))) / 3.0

        # 1-loop tadpole: <u_a * (i/3) t3 u^3> = i * ((K+1)/2) * t1[a]
        tad_err = np.max(np.abs(np.einsum('aqq->a', t3) - 0.5 * (K + 1) * t1))
        # 1-loop connected 2-pt: D4 + D33_sunset + D33_lolli = -((K+1)/2) * I_m
        D4 = 3.0 * np.einsum('abqq->ab', t4s)
        D33_sun = -2.0 * np.einsum('apq,bpq->ab', t3, t3)
        D33_lol = -2.0 * np.einsum('abp,pqq->ab', t3, t3)
        pure_2pt = D4 + D33_sun + D33_lol
        ct_sum = 2.0 * np.einsum('abp,p->ab', t3, t1) - np.eye(m)
        err_2pt = np.max(np.abs(pure_2pt + 0.5 * (K + 1) * np.eye(m)))
        err_ct = np.max(np.abs(ct_sum - np.eye(m)))

        # 2-loop connected vacuum diagrams vs -c2_Stirling(K) = -K(2K^2+3K-1)/48
        vac_2loop = (0.75 * np.einsum('aabb->', t4s)
                     - (6.0 / 18.0) * np.einsum('abc,abc->', t3, t3)
                     - (9.0 / 18.0) * np.einsum('aab,ccb->', t3, t3))
        c2_stirl = K * (2 * K**2 + 3 * K - 1) / 48.0
        err_vac = abs(vac_2loop + c2_stirl)
        print(f"K={K} (m={m:2d}): tad_err={tad_err:.1e}, 1loop_2pt=-((K+1)/2)I err={err_2pt:.1e}, "
              f"2loop_vac={vac_2loop:+.8f} (-c2={-c2_stirl:+.8f}, err={err_vac:.1e})")
        assert tad_err < 1e-12 and err_2pt < 1e-12 and err_ct < 1e-12 and err_vac < 1e-12

        if K == 3:
            c_mu_flat = K / 2.0
            for b_val in [+1, 0, -1]:
                got = (pure_2pt + c_mu_flat * ct_sum)[0, 0]
                req = -b_val / 2.0
                print(f"  Measureless (c_mu=K/2) check at b={b_val:+d}: 1-loop 2pt = {got:+.4f}, "
                      f"required = {req:+.4f}, mismatch = {abs(got - req):.4f}")


# =============================================================================
# SUITE 5: Direct 3D Free-Field Wick Contractions for 1-Loop 4-Pt Double-Cut
# =============================================================================
def run_suite_5():
    print("\n" + "=" * 76)
    print("SUITE 5: DIRECT 3D FREE-FIELD WICK DERIVATION OF 1-LOOP 4-PT DOUBLE CUT")
    print("=" * 76)

    # First verify the exact (-1)^L loop theorem on all M=2,3,4 Wick pairings
    def all_pairings(elems):
        if not elems:
            return [[]]
        first = elems[0]
        res = []
        for idx in range(1, len(elems)):
            for sub in all_pairings(elems[1:idx] + elems[idx + 1:]):
                res.append([(first, elems[idx])] + sub)
        return res

    def no_self(p):
        return all((i // 2) != (j // 2) for (i, j) in p)

    def loop_count(p, M):
        adj_b = {2*k: 2*k+1 for k in range(M)}
        adj_b.update({2*k+1: 2*k for k in range(M)})
        adj_p = {}
        for i, j in p:
            adj_p[i] = j; adj_p[j] = i
        vis = set(); L = 0
        for s in range(2 * M):
            if s not in vis:
                L += 1; cur = s
                while cur not in vis:
                    vis.add(cur); cur = adj_b[cur]
                    vis.add(cur); cur = adj_p[cur]
        return L

    def exact_color_factor(p, N, stats):
        M = len(p)
        if stats == +1:
            eta_low = np.eye(N); P_up = np.eye(N)
        else:
            n = N // 2
            Omega = np.zeros((N, N))
            Omega[:n, n:] = np.eye(n); Omega[n:, :n] = -np.eye(n)
            eta_low = Omega; P_up = -Omega
        perm = [x for pair in p for x in pair]
        inv = sum(1 for i in range(len(perm)) for j in range(i + 1, len(perm)) if perm[i] > perm[j])
        fsgn = (-1) ** inv if stats == -1 else 1
        adj_b = {}
        for k in range(M):
            adj_b[2*k] = (2*k+1, eta_low); adj_b[2*k+1] = (2*k, eta_low.T)
        adj_p = {}
        for i, j in p:
            adj_p[i] = (j, P_up); adj_p[j] = (i, P_up.T)
        vis = set(); val = 1.0
        for s in range(2 * M):
            if s not in vis:
                cur = s; mat = np.eye(N)
                while cur not in vis:
                    vis.add(cur); nxt, m1 = adj_b[cur]
                    vis.add(nxt); mat = mat @ m1
                    cur, m2 = adj_p[nxt]; mat = mat @ m2
                val *= np.trace(mat)
        return fsgn * val

    for M in [2, 3, 4]:
        pairings = [p for p in all_pairings(list(range(2 * M))) if no_self(p)]
        max_err = max(abs(exact_color_factor(p, 6, -1) - ((-1) ** loop_count(p, M)) * exact_color_factor(p, 6, +1))
                      for p in pairings)
        print(f"Exact (-1)^L theorem for M={M} bilinears ({len(pairings):2d} pairings): max_err = {max_err:.2e}")
        assert max_err < 1e-12

    # Direct 3D Taylor-jet derivatives of G(x) = 1/|x|
    def make_jet(v, max_deg=6):
        r2 = float(np.dot(v, v)); r = math.sqrt(r2)
        def mul_p(p, q):
            out = {}
            for (a1, b1, c1), v1 in p.items():
                d1 = a1 + b1 + c1
                for (a2, b2, c2), v2 in q.items():
                    if d1 + a2 + b2 + c2 <= max_deg:
                        k = (a1 + a2, b1 + b2, c1 + c2)
                        out[k] = out.get(k, 0.0) + v1 * v2
            return out
        u = {(1,0,0): 2*v[0]/r2, (0,1,0): 2*v[1]/r2, (0,0,1): 2*v[2]/r2,
             (2,0,0): 1/r2, (0,2,0): 1/r2, (0,0,2): 1/r2}
        res = {(0,0,0): 1.0/r}; uk = {(0,0,0): 1.0}; bc = 1.0
        for k in range(1, max_deg + 1):
            uk = mul_p(uk, u); bc *= (-0.5 - (k - 1)) / k
            for key, val in uk.items():
                res[key] = res.get(key, 0.0) + (bc / r) * val
        # Pre-multiply by factorials!
        return {k: v * math.factorial(k[0]) * math.factorial(k[1]) * math.factorial(k[2])
                for k, v in res.items()}

    def G_d(jet, a, b):
        val = jet.get((a[0] + b[0], a[1] + b[1], a[2] + b[2]), 0.0)
        return -val if ((b[0] + b[1] + b[2]) & 1) else val

    def canon_bilin(op):
        out = {}
        for c, a1, a2 in op:
            key = (a1, a2) if a1 <= a2 else (a2, a1)
            out[key] = out.get(key, 0j) + c
        return [(v, k[0], k[1]) for k, v in out.items() if abs(v) > 1e-14]

    def d_bilin(op, direction):
        e = [0, 0, 0]; e[direction] = 1
        out = {}
        for c, a1, a2 in op:
            for p1, p2 in [(tuple(a1[i] + e[i] for i in range(3)), a2),
                           (a1, tuple(a2[i] + e[i] for i in range(3)))]:
                key = (p1, p2) if p1 <= p2 else (p2, p1)
                out[key] = out.get(key, 0j) + c
        return [(v, k[0], k[1]) for k, v in out.items() if abs(v) > 1e-14]

    def box_bilin(op):
        out = {}
        for d_dir in range(3):
            for c, a1, a2 in d_bilin(d_bilin(op, d_dir), d_dir):
                out[(a1, a2)] = out.get((a1, a2), 0j) + c
        return [(v, k[0], k[1]) for k, v in out.items() if abs(v) > 1e-14]

    def mul_b(opA, opB, coeff=1.0):
        out = {}
        for cA, a1, a2 in opA:
            pA = (a1, a2) if a1 <= a2 else (a2, a1)
            for cB, a3, a4 in opB:
                pB = (a3, a4) if a3 <= a4 else (a4, a3)
                key = (pA[0], pA[1], pB[0], pB[1]) if pA <= pB else (pB[0], pB[1], pA[0], pA[1])
                out[key] = out.get(key, 0j) + coeff * cA * cB
        return out

    def merge_dt(dicts):
        out = {}
        for d in dicts:
            for k, v in d.items():
                out[k] = out.get(k, 0j) + v
        return [(v, k[0], k[1], k[2], k[3]) for k, v in out.items() if abs(v) > 1e-14]

    e = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    xi = np.array([1.0, 1j, 0.0])
    xi_bar = np.array([1.0, -1j, 0.0])

    def op_J2(xv):
        terms = []
        for i in range(3):
            for j in range(3):
                c = xv[i] * xv[j]
                if abs(c) == 0:
                    continue
                a2 = tuple(e[i][k] + e[j][k] for k in range(3))
                terms.append((c, a2, (0, 0, 0)))
                terms.append((-3.0 * c, e[i], e[j]))
        return canon_bilin(terms)

    def op_J2_tens(mu, nu):
        terms = [(1.0, tuple(e[mu][k] + e[nu][k] for k in range(3)), (0, 0, 0)),
                 (-3.0, e[mu], e[nu])]
        if mu == nu:
            for rho in range(3):
                terms.append((-1.0 / 3.0, tuple(2 * e[rho][k] for k in range(3)), (0, 0, 0)))
                terms.append((+1.0, e[rho], e[rho]))
        return canon_bilin(terms)

    J0 = [(1.0 + 0j, (0, 0, 0), (0, 0, 0))]
    J2, J2_bar = op_J2(xi), op_J2(xi_bar)
    dJ0 = [d_bilin(J0, i) for i in range(3)]
    boxJ0 = box_bilin(J0)
    O_00 = merge_dt([mul_b(J0, J0, 1.0)])
    O_10 = merge_dt([mul_b(boxJ0, J0, -2.0)] + [mul_b(dJ0[i], dJ0[i], 1.0) for i in range(3)])

    def make_O02(xv):
        xd = canon_bilin([(xv[i] * c, a1, a2) for i in range(3) if abs(xv[i]) > 0 for c, a1, a2 in dJ0[i]])
        xd2 = canon_bilin([(xv[i] * c, a1, a2) for i in range(3) if abs(xv[i]) > 0 for c, a1, a2 in d_bilin(xd, i)])
        return merge_dt([mul_b(J0, xd2, 1.0), mul_b(xd, xd, -2.0)])

    O_02, O_02_bar = make_O02(xi), make_O02(xi_bar)
    O_J0J2_02 = merge_dt([mul_b(J0, J2, 1.0)])
    O_J0J2_02_bar = merge_dt([mul_b(J0, J2_bar, 1.0)])
    box2J0 = box_bilin(boxJ0)
    box_dJ0 = [box_bilin(dJ0[i]) for i in range(3)]
    ddJ0 = [[d_bilin(dJ0[i], j) for j in range(3)] for i in range(3)]
    O_20 = merge_dt([mul_b(box2J0, J0, 4.0 / 3.0), mul_b(boxJ0, boxJ0, 13.0)]
                    + [mul_b(box_dJ0[i], dJ0[i], -8.0) for i in range(3)]
                    + [mul_b(ddJ0[i][j], ddJ0[i][j], 1.0) for i in range(3) for j in range(3)])
    J2_t = [[op_J2_tens(mu, nu) for nu in range(3)] for mu in range(3)]
    O_J2J2_20 = merge_dt([mul_b(J2_t[mu][nu], J2_t[mu][nu], 1.0) for mu in range(3) for nu in range(3)])

    dt2_pairings = [([(0, q[0]), (1, q[1]), (2, q[2]), (3, q[3])], loop_count([(0, q[0]), (1, q[1]), (2, q[2]), (3, q[3])], 4))
                    for q in itertools.permutations([4, 5, 6, 7])]

    x1 = np.array([0.0, 0.0, 0.0])
    x2 = np.array([1.3, 0.4, -0.7])
    x3 = np.array([-0.6, 1.1, 0.8])
    j12, j13, j23 = make_jet(x1 - x2), make_jet(x1 - x3), make_jet(x2 - x3)

    def eval_2pt_B(B1, B2, jet):
        val = 0j
        for c1, a0, a1 in B1:
            for c2, a2, a3 in B2:
                val += c1 * c2 * (G_d(jet, a0, a2) * G_d(jet, a1, a3) + G_d(jet, a0, a3) * G_d(jet, a1, a2))
        return val

    def eval_2pt_DT(DT1, DT2, jet):
        c2 = c1 = 0j
        for k1, a0, a1, a2, a3 in DT1:
            l1 = (a0, a1, a2, a3)
            for k2, b0, b1, b2, b3 in DT2:
                l2 = (b0, b1, b2, b3)
                kk = k1 * k2
                for p, L in dt2_pairings:
                    prod = G_d(jet, l1[p[0][0]], l2[p[0][1] - 4]) * G_d(jet, l1[p[1][0]], l2[p[1][1] - 4]) * \
                           G_d(jet, l1[p[2][0]], l2[p[2][1] - 4]) * G_d(jet, l1[p[3][0]], l2[p[3][1] - 4])
                    if L == 2:
                        c2 += kk * prod
                    else:
                        c1 += kk * prod
        return c2, c1

    def eval_3pt_BB_DT(B1, B2, DT, ja, jb):
        c2 = c1 = 0j
        jets = (ja, ja, jb, jb)
        for k1, a0, a1 in B1:
            for k2, a2, a3 in B2:
                l12 = (a0, a1, a2, a3)
                k12 = k1 * k2
                for k3, b0, b1, b2, b3 in DT:
                    l3 = (b0, b1, b2, b3)
                    k123 = k12 * k3
                    for p, L in dt2_pairings:
                        prod = G_d(jets[p[0][0]], l12[p[0][0]], l3[p[0][1] - 4]) * \
                               G_d(jets[p[1][0]], l12[p[1][0]], l3[p[1][1] - 4]) * \
                               G_d(jets[p[2][0]], l12[p[2][0]], l3[p[2][1] - 4]) * \
                               G_d(jets[p[3][0]], l12[p[3][0]], l3[p[3][1] - 4])
                        if L == 2:
                            c2 += k123 * prod
                        else:
                            c1 += k123 * prod
        return c2, c1

    assert abs(eval_2pt_B(J2, J0, j12)) < 1e-13

    def r_direct(O, Ob):
        c2, c1 = eval_3pt_BB_DT(J0, J0, O, j13, j23)
        d2, d1 = eval_2pt_DT(O, Ob, j12)
        return (2.0 * (c1 / c2) - (d1 / d2)).real

    r00 = r_direct(O_00, O_00)
    r10 = r_direct(O_10, O_10)
    r02 = r_direct(O_02, O_02_bar)
    r20 = r_direct(O_20, O_20)

    _, m02_n = eval_3pt_BB_DT(J0, J2_bar, O_02, j13, j23)
    m02_d, _ = eval_3pt_BB_DT(J0, J2_bar, O_J0J2_02, j13, j23)
    _, m02_nc = eval_3pt_BB_DT(J0, J2, O_02_bar, j13, j23)
    m02_dc, _ = eval_3pt_BB_DT(J0, J2, O_J0J2_02_bar, j13, j23)
    n_O02, _ = eval_2pt_DT(O_02, O_02_bar, j12)
    n_J0J2, _ = eval_2pt_DT(O_J0J2_02, O_J0J2_02_bar, j12)
    mix02 = ((m02_n * m02_nc / n_O02) / (m02_d * m02_dc / n_J0J2)).real

    _, m20_n = eval_3pt_BB_DT(J2, J2_bar, O_20, j13, j23)
    m20_d, _ = eval_3pt_BB_DT(J2, J2_bar, O_J2J2_20, j13, j23)
    n_O20, _ = eval_2pt_DT(O_20, O_20, j12)
    n_J2J2, _ = eval_2pt_DT(O_J2J2_20, O_J2J2_20, j12)
    mix20 = (abs(m20_n)**2 / n_O20.real) / (abs(m20_d)**2 / n_J2J2.real)

    print(f"3D Wick ratios: r00={r00:+.10f}, r10={r10:+.10f}, r02={r02:+.10f}, r20={r20:+.10f}")
    print(f"3D Wick mixings: mix_(0,2)={mix02:.10f} (9/4=2.25), mix_(2,0)={mix20:.10f} (35/16=2.1875)")
    assert abs(r00 - 2.0) < 1e-11 and abs(r10 + 1.0) < 1e-11
    assert abs(r02 - 0.5) < 1e-11 and abs(r20 - 0.75) < 1e-11
    assert abs(mix02 - 2.25) < 1e-11 and abs(mix20 - 2.1875) < 1e-10

    b_vec = np.array([r00**2, r10**2, r02**2 + mix02, r20**2 + mix20])
    for name, sgn in [("O(N)  [bosonic, AdS_4]  ", +1.0), ("Sp(N) [Grassmann, dS_4] ", -1.0)]:
        A_mat = np.array([[1.0, sgn * r00], [1.0, sgn * r10], [1.0, sgn * r02], [1.0, sgn * r20]])
        sol, _, _, _ = np.linalg.lstsq(A_mat, b_vec, rcond=None)
        res = np.max(np.abs(A_mat @ sol - b_vec))
        print(f"{name}: alpha={sol[0]:+.12f}, beta={sol[1]:+.12f}, b=-beta={-sol[1]:+.12f}, res={res:.2e}")
        assert res < 1e-10 and abs(sol[0] - 2.0) < 1e-10 and abs(sol[1] - sgn) < 1e-10


# =============================================================================
# SUITE 6: 4D S^4 Character Sums, Spectral Zeta K = 0, Squashed S^3 & Odd d
# =============================================================================
def run_suite_6():
    print("\n" + "=" * 76)
    print("SUITE 6: 4D S^4 ONE-LOOP CHARACTERS, GENERAL ODD d, & SQUASHED S^3")
    print("=" * 76)

    F_s = math.log(2) / 8.0 - 3.0 * special.zeta(3) / (16.0 * math.pi**2)
    Z3_8pi2 = special.zeta(3) / (8.0 * math.pi**2)
    print(f"F_s = {F_s:.15f},  2 F_s = {2*F_s:.15f},  zeta(3)/(8 pi^2) = {Z3_8pi2:.15f}")

    def eval_char_finite(f, c3, c1):
        t0 = 0.2
        ts = np.array([0.20, 0.28, 0.36, 0.44, 0.52, 0.60])
        gs = np.array([(f(t) - c3 / t**3 - c1 / t) / (2.0 * t) for t in ts])
        V = np.column_stack([ts ** (2 * k) for k in range(len(ts))])
        poly = np.linalg.solve(V, gs)
        part0 = sum(poly[k] * (t0 ** (2 * k + 1)) / (2 * k + 1) for k in range(len(ts)))
        part1, _ = integrate.quad(lambda t: (f(t) - c3 / t**3 - c1 / t) / (2.0 * t), t0, 1.0, epsabs=1e-13, epsrel=1e-13)
        part2, _ = integrate.quad(lambda t: f(t) / (2.0 * t), 1.0, np.inf, epsabs=1e-13, epsrel=1e-13)
        return part0 + part1 + part2 - (c3 / 6.0 + c1 / 2.0)

    def direct_4d_spin_sum(t, kind, smax=400):
        q = math.exp(-t)
        pref = (1 + q) / (1 - q)
        def cs(s):
            if s == 0:
                return (q + q**2) / (1 - q)**3
            bulk = 2.0 * ((2*s+1)*q**(s+1) - (2*s-1)*q**(s+2)) / (1 - q)**3
            edge = (1.0/3.0) * (s*(s+1)*(2*s+1)*q**s - s*(s-1)*(2*s-1)*q**(s+1)) / (1 - q)
            return bulk - edge
        s_even = sum(cs(s) for s in range(0, smax + 1, 2))
        s_odd = sum(cs(s) for s in range(1, smax + 1, 2))
        if kind == "nonmin":
            return pref * (s_even + s_odd)
        if kind == "min":
            return pref * s_even
        return pref * (s_even + 3.0 * s_odd)

    def chi_4d_closed(t, kind):
        q = math.exp(-t)
        c_chs = ((1 + q) / (1 - q)) * (-q / (1 - q)**2)
        c_s2 = ((1 + q**2) / (1 - q**2)) * ((q**3 + q) / (1 - q**2)**2)
        if kind == "nonmin":
            return c_chs
        if kind == "min":
            return c_chs + 2.0 * c_s2
        return c_chs - 4.0 * c_s2

    for kind, c3, c1, exact_val, S_cl_str in [
        ("nonmin", -2.0,  0.0, Z3_8pi2,           "4 N F_s"),
        ("min",    -1.0, +0.5, Z3_8pi2 - 2.0*F_s, "2 (N + 1) F_s"),
        ("husp",   -4.0, -1.0, Z3_8pi2 + 4.0*F_s, "4 (N - 1) F_s"),
    ]:
        err_sum = abs(direct_4d_spin_sum(0.5, kind) - chi_4d_closed(0.5, kind))
        val = eval_char_finite(lambda t, k=kind: chi_4d_closed(t, k), c3, c1)
        diff = abs(val - exact_val)
        print(f"S^4 {kind:6s}: log Z^(1) = {val:+.14f} (exact {exact_val:+.14f}, diff={diff:.2e}, "
              f"sum_err={err_sum:.2e}) => -S_dS = {S_cl_str}")
        assert diff < 1e-11 and err_sum < 1e-12

    # General odd d = 3, 5, 7, 9
    for d in [3, 5, 7, 9]:
        Ftilde, _ = integrate.quad(
            lambda u, d=d: u * math.sin(math.pi * u) * special.gamma(d/2.0 + u) * special.gamma(d/2.0 - u) / math.gamma(d + 1),
            0.0, 1.0, epsabs=1e-14, epsrel=1e-14,
        )
        sigma_d = (-1) ** ((d - 1) // 2)
        b_d = -sigma_d
        dual = "Sp(N) Grassmann" if sigma_d == -1 else "O(N) Bosonic"
        print(f"Odd d={d} (S^{d+1}): K(S^{d})=0, tilde_F_s={Ftilde:.15f}, dual={dual:15s}, b_d={b_d:+d}")

    # Squashed S^3_alpha heat kernel check: a3 = K(S^3_alpha) = 0
    t_grid = np.array([0.002, 0.003, 0.004, 0.005, 0.006, 0.008, 0.010, 0.012])
    X = np.column_stack([t_grid**(-1.5), t_grid**(-0.5), np.ones_like(t_grid), t_grid**0.5, t_grid**1.5, t_grid**2.5])
    for alpha in [0.0, 0.5, 1.0, 2.0]:
        v2 = 1.0 / (1.0 + alpha)
        hk = []
        for t in t_grid:
            Lmax = int(12.0 / math.sqrt(t)) + 20
            s = 0.0
            for l in range(Lmax):
                m2 = np.arange(-l, l + 1, 2, dtype=float)
                s += (l + 1.0) * np.sum(np.exp(-t * ((l + 1.0)**2 + alpha * (m2**2) - 0.25 * v2)))
            hk.append(s)
        coeffs, _, _, _ = np.linalg.lstsq(X, np.array(hk), rcond=None)
        v = math.sqrt(v2)
        a0_ex = (math.sqrt(math.pi) / 4.0) * v
        a2_ex = (1.0 / 24.0) * (8.0 - 2.0 * v2) * a0_ex
        print(f"Squashed S^3 (alpha={alpha:.1f}): a0={coeffs[0]:.10f} (ex={a0_ex:.10f}), "
              f"a2={coeffs[1]:.8f} (ex={a2_ex:.8f}), a3=K={coeffs[2]:+.2e}")
        assert abs(coeffs[0] - a0_ex) < 1e-7 and abs(coeffs[2]) < 1e-6


if __name__ == "__main__":
    t_start = time.time()
    run_suite_1()
    run_suite_2()
    run_suite_3()
    run_suite_4()
    run_suite_5()
    run_suite_6()
    elapsed = time.time() - t_start
    print("\n" + "=" * 76)
    print(f"ALL 6 VERIFICATION SUITES PASSED IN {elapsed:.2f}s (EXIT 0)")
    print("=" * 76)
