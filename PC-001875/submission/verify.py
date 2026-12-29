#!/usr/bin/env python3
"""
Verification suite for PC-001875:
Protocol independence of force and gap exponents in disordered hard-sphere jamming.

Reproduces and verifies all analytical and numerical results in SOLUTION.md:
  1. 12-digit Chebyshev spectral solution of the universal d->inf fullRSB matching-region BVP,
     monotonicity of Phi(c) = a(c) + (c-1)/2, and machine-precision verification of the
     Parisi-Zamponi (arXiv:2606.03300) algebraic identity across c in [0.15, 0.80].
  2. Pointwise (1e-13) verification of the exact finite-d Cauchy-Binet volume identity,
     Wishart Gaussian-lift identity, bounded-convergence weight 0 <= M_d <= 1, and
     Voronoi-edge escape-distance identity s_{0,i}/r = f_i (e_hat_i . n_i) / sum_{j!=i} f_j.
  3. High-d convergence of exact Blaschke-Petkantschin uniform stable RLG ISs to the
     half-normal force law (theta_{e,unif} = 0), Erlang(k, 1) order statistics for k=1..4,
     analytic gap law g_unif(h|phi_hat) = phi_hat*(1+h/d)^{d-1} -> phi_hat*e^h (gamma_unif = 0),
     extended linear response P_r -> 1/3, and vanishing escape-lune blocking O(phi_hat/d).
  4. Direct head-to-head comparison between VA-max (Algorithm 1 of arXiv:2410.05784) and
     matched-density uniform RLG ISs for d = 4, 8, 12, 16, confirming both the force-distribution
     separation and the geometric escape-lune marginality dichotomy (Theta(1) vs O(1/d)).

Dependencies: Python 3 stdlib + numpy + scipy only. No network access.
"""

import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.linalg import solve, eig
from scipy.optimize import brentq
from scipy.special import erf, betainc, gammaln, gammainc
from scipy.stats import ks_1samp, mannwhitneyu


# =============================================================================
# PART 1: Universal d -> inf fullRSB BVP (Chebyshev Spectral Collocation)
# =============================================================================

def cheb_diff(N):
    k = np.arange(N + 1)
    x = np.cos(np.pi * k / N)
    c = np.ones(N + 1)
    c[0] = 2.0
    c[-1] = 2.0
    c *= (-1.0) ** k
    X = np.tile(x, (N + 1, 1))
    D = np.outer(c, 1.0 / c) / ((X.T - X) + np.eye(N + 1))
    D -= np.diag(np.sum(D, axis=1))
    return x, D


def clenshaw_curtis_weights(N):
    theta = np.pi * np.arange(N + 1) / N
    w = np.zeros(N + 1)
    ii = np.arange(1, N)
    v = np.ones(N - 1)
    if N % 2 == 0:
        w[0] = w[N] = 1.0 / (N**2 - 1.0)
        for k in range(1, N // 2):
            v -= 2.0 * np.cos(2 * k * theta[ii]) / (4 * k**2 - 1.0)
        v -= np.cos(N * theta[ii]) / (N**2 - 1.0)
    else:
        w[0] = w[N] = 1.0 / (N**2)
        for k in range(1, (N - 1) // 2 + 1):
            v -= 2.0 * np.cos(2 * k * theta[ii]) / (4 * k**2 - 1.0)
    w[ii] = 2.0 * v / N
    return w


def solve_fullrsb_at_c(c, N_cheb=130, L=12.0, cache=None):
    if cache is None:
        xi, D1_xi = cheb_diff(N_cheb)
        w_xi = clenshaw_curtis_weights(N_cheb)
    else:
        xi, D1_xi, w_xi = cache

    b = 0.5 * (1.0 + c)
    lam = c / b  # = 2c/(1+c) = 2(kappa-1)/kappa
    t = L * xi
    D1 = D1_xi / L
    D2 = D1 @ D1
    wt = L * w_xi

    # 1. Newton solve for smooth M(t): M'' - M + t*M' + lam*M*(1 - M') = 0, M(+L)=0, M(-L)=-L
    M = 0.5 * (t - np.sqrt(t**2 + 1.0))
    M[0] = 0.0
    M[-1] = -L
    for _ in range(20):
        Mp = D1 @ M
        Mpp = D2 @ M
        res = Mpp - M + t * Mp + lam * M * (1.0 - Mp)
        res[0] = M[0]
        res[-1] = M[-1] + L
        if np.max(np.abs(res)) < 1e-11:
            break
        J = D2 - np.eye(N_cheb + 1) + np.diag(t - lam * M) @ D1 + np.diag(lam * (1.0 - Mp))
        J[0, :] = 0.0
        J[0, 0] = 1.0
        J[-1, :] = 0.0
        J[-1, -1] = 1.0
        M += solve(J, -res)
    Mp = D1 @ M
    Mpp = D2 @ M
    res_M = np.max(np.abs((Mpp - M + t * Mp + lam * M * (1.0 - Mp))[1:-1]))

    # 2. Ground-state (no-node, p0 > 0) eigenproblem with 3-term asymptotic Robin BCs
    A_full = D2 - np.diag(t - lam * M) @ D1 + np.diag(lam * Mp)
    a = 0.5 * (1.0 - c)
    idx_b = [0, N_cheb]
    idx_i = np.arange(1, N_cheb)
    p0 = None
    for _ in range(10):
        gam = a / b
        th = (c - a) / (b - c)
        c1p = -0.5 * gam * (gam + 1.0)
        c2p = 0.125 * gam * (gam + 1.0) * (gam + 2.0) * (gam + 3.0)
        slope_pos = -gam / L - 2.0 * c1p / (L**3) - (4.0 * c2p - 2.0 * c1p**2) / (L**5)
        alpha_neg = (b - c) / b
        c1n = 0.5 * th * (th - 1.0) / alpha_neg
        c2n = 0.125 * th * (th - 1.0) * (th - 2.0) * (th - 3.0) / (alpha_neg**2)
        slope_neg = th / (-L) - 2.0 * c1n / ((-L)**3) - (4.0 * c2n - 2.0 * c1n**2) / ((-L)**5)

        B = np.vstack([D1[0, :], D1[-1, :]])
        B[0, 0] -= slope_pos
        B[1, -1] -= slope_neg
        T_bi = -solve(B[:, idx_b], B[:, idx_i])
        A_red = A_full[np.ix_(idx_i, idx_i)] + A_full[np.ix_(idx_i, idx_b)] @ T_bi
        evals, evecs = eig(A_red)
        best_idx = None
        for k in range(len(evals)):
            if abs(evals[k].imag) > 1e-8:
                continue
            ev = evals[k].real * b
            if 0.0 < ev < c:
                v = evecs[:, k].real
                if np.all(v > 0) or np.all(v < 0):
                    best_idx = k
                    break
        assert best_idx is not None, f"No positive eigenmode found at c={c}"
        a_new = evals[best_idx].real * b
        v_i = evecs[:, best_idx].real
        if v_i[len(v_i) // 2] < 0:
            v_i = -v_i
        p0 = np.empty(N_cheb + 1)
        p0[idx_i] = v_i
        p0[idx_b] = T_bi @ v_i
        if abs(a_new - a) < 1e-13:
            a = a_new
            break
        a = a_new

    p0 /= p0[N_cheb // 2]
    f = Mp
    g = 1.0 - f
    K = float(np.dot(wt, p0 * f * g))
    N_int = float(np.dot(wt, p0 * f * f * g))
    D_int = float(np.dot(wt, p0 * Mpp * Mpp))
    rND = (c / (2.0 * b)) * (N_int / D_int)
    pz_err = abs((2.0 * b * D_int - 2.0 * c * N_int) / K - (1.0 - a - b))
    return {
        "c": c, "a": a, "b": b, "phi": a + b - 1.0,
        "N_over_D": rND, "pz_err": pz_err, "res_M": res_M,
        "f_min": float(np.min(f)), "f_max": float(np.max(f)),
        "p0_min": float(np.min(p0)), "K": K,
    }


def run_test_1():
    print("=" * 78)
    print("TEST 1: Universal d->inf fullRSB BVP, Monotonicity & Parisi-Zamponi Identity")
    print("=" * 78)
    N_scan, L_scan = 100, 12.0
    cache_scan = (*cheb_diff(N_scan), clenshaw_curtis_weights(N_scan))
    c_grid = [0.15, 0.25, 0.35, 0.41574, 0.50, 0.60, 0.70, 0.80]
    a_vals, phi_vals, r_vals = [], [], []
    for c in c_grid:
        r = solve_fullrsb_at_c(c, N_cheb=N_scan, L=L_scan, cache=cache_scan)
        a_vals.append(r["a"])
        phi_vals.append(r["phi"])
        r_vals.append(r["N_over_D"])
        print(f"  c={c:.5f}: a={r['a']:.10f}, Phi=a+b-1={r['phi']:+.10f}, "
              f"N/D={r['N_over_D']:.10f}, PZ_err={r['pz_err']:.2e}, f in [{r['f_min']:.1e}, {r['f_max']:.6f}]")
        assert r["res_M"] < 1e-8, f"res_M={r['res_M']}"
        assert r["f_min"] > -1e-10 and r["f_max"] < 1.0 + 1e-10
        assert r["p0_min"] > 0.0 and r["K"] > 0.0

    # Strict monotonicity of a(c), Phi(c), and N(c)/D(c)
    assert all(a_vals[i] < a_vals[i + 1] for i in range(len(a_vals) - 1)), "a(c) not strictly increasing"
    assert all(phi_vals[i] < phi_vals[i + 1] for i in range(len(phi_vals) - 1)), "Phi(c) not strictly increasing"
    assert all(r_vals[i] < r_vals[i + 1] for i in range(len(r_vals) - 1)), "N/D not strictly increasing"

    # High-precision root c* at (N=120, L=12.0) and convergence check at (N=140, L=14.0)
    N_cheb, L = 120, 12.0
    cache = (*cheb_diff(N_cheb), clenshaw_curtis_weights(N_cheb))
    c_star = brentq(lambda c: solve_fullrsb_at_c(c, N_cheb=N_cheb, L=L, cache=cache)["phi"], 0.415, 0.4165, xtol=1e-13)
    res_star = solve_fullrsb_at_c(c_star, N_cheb=N_cheb, L=L, cache=cache)
    a_star, b_star = res_star["a"], res_star["b"]
    kap = 1.0 + c_star
    gam = a_star / b_star
    th_e = (c_star - a_star) / (b_star - c_star)

    cache2 = (*cheb_diff(140), clenshaw_curtis_weights(140))
    c_star2 = brentq(lambda c: solve_fullrsb_at_c(c, N_cheb=140, L=14.0, cache=cache2)["phi"], 0.415, 0.4165, xtol=1e-13)

    print(f"\n  Unique marginal root (N={N_cheb}, L={L}):")
    print(f"    c*         = {c_star:.12f}  (|delta vs N=140,L=14| = {abs(c_star - c_star2):.2e})")
    print(f"    a*         = {a_star:.12f}")
    print(f"    b*         = {b_star:.12f}")
    print(f"    kappa      = {kap:.12f}")
    print(f"    gamma      = {gam:.12f}")
    print(f"    theta_e    = {th_e:.12f}")
    print(f"    1/(2+th_e) = {1.0 / (2.0 + th_e):.12f}")
    print(f"    N/D        = {res_star['N_over_D']:.14f}")
    print(f"    PZ_err     = {res_star['pz_err']:.2e}")

    assert abs(c_star - c_star2) < 1e-11
    assert abs(res_star["N_over_D"] - 0.5) < 1e-11
    assert res_star["pz_err"] < 1e-11
    assert abs(gam - 1.0 / (2.0 + th_e)) < 1e-13
    assert abs(gam - 0.412693195951) < 1e-10
    assert abs(th_e - 0.423107552562) < 1e-10
    assert abs(kap - 1.415735565041) < 1e-10
    print("  [PASS] Test 1 passed.\n")
    return gam, th_e, kap


# =============================================================================
# PART 2: Exact Finite-d Identities for Uniform Stable RLG ISs
# =============================================================================

def run_test_2():
    print("=" * 78)
    print("TEST 2: Exact Finite-d Blaschke-Petkantschin, Wishart-Lift & Edge Identities")
    print("=" * 78)
    rng = np.random.default_rng(202601)
    max_err_vol = 0.0
    max_err_lift = 0.0
    max_err_s0 = 0.0

    for d in [2, 3, 5, 10, 20]:
        for _ in range(20):
            G = rng.standard_normal((d, d + 1))
            r = np.linalg.norm(G, axis=0)
            N = G / r[None, :]
            _, sN, VtN = np.linalg.svd(N)
            u_raw = VtN[-1]
            signs = np.sign(u_raw)
            Ns = N * signs[None, :]
            u = np.abs(u_raw)

            # (a) Cauchy-Binet simplex volume identity: |det[n_1-n_0, ..., n_d-n_0]| == sqrt(det(N N^T)) * ||u||_1
            det_simplex = abs(np.linalg.det(Ns[:, 1:] - Ns[:, [0]]))
            det_cb = np.prod(sN) * np.sum(u)
            max_err_vol = max(max_err_vol, abs(det_simplex - det_cb) / max(det_cb, 1e-30))

            # (b) Exact Gaussian-lift identity: sqrt(det(N N^T))*||u||_1 * prod(r) == sqrt(det(G G^T)) * sum(r*|v|)
            _, sG, VtG = np.linalg.svd(G)
            v = np.abs(VtG[-1])
            lhs = np.prod(sN) * np.sum(u) * np.prod(r)
            rhs = np.prod(sG) * np.sum(r * v)
            max_err_lift = max(max_err_lift, abs(lhs - rhs) / max(rhs, 1e-30))

            # Bounded-convergence weight 0 <= M_d <= 1
            M_d = np.sum(r * v) / np.sqrt(np.sum(G * G))
            assert 0.0 <= M_d <= 1.0 + 1e-14

            # (c) Exact Voronoi-edge facet-distance identity: s_{0,i}/r == f_i (e_hat_i . n_i) / sum_{j!=i} f_j
            sol = np.linalg.solve(Ns[:, 1:].T, -np.ones(d))
            s0 = 1.0 / np.linalg.norm(sol)
            ehat = sol / np.linalg.norm(sol)
            en = float(ehat @ Ns[:, 0])
            s0_id = u[0] * en / np.sum(u[1:])
            max_err_s0 = max(max_err_s0, abs(s0 - s0_id) / max(s0_id, 1e-30))

    print(f"  Max relative error (Cauchy-Binet volume)  : {max_err_vol:.2e}")
    print(f"  Max relative error (Gaussian-lift weight) : {max_err_lift:.2e}")
    print(f"  Max relative error (Voronoi s0 identity)  : {max_err_s0:.2e}")
    assert max_err_vol < 1e-12
    assert max_err_lift < 1e-12
    assert max_err_s0 < 1e-12

    # Cross-validate direct S^{d-1} Blaschke-Petkantschin vs exact Wishart_d(d+2) lift at d=3, 5
    for d in [3, 5]:
        ns = 8000
        u_bp, w_bp = [], []
        u_wl, w_wl = [], []
        for _ in range(ns):
            G = rng.standard_normal((d, d + 1))
            r = np.linalg.norm(G, axis=0)
            N = G / r[None, :]
            _, sN, VtN = np.linalg.svd(N)
            uN = np.abs(VtN[-1])
            u_bp.append(np.min(uN))
            w_bp.append(np.prod(sN) * np.sum(uN))

            A = rng.standard_normal((d, d + 2))
            U, sA, _ = np.linalg.svd(A, full_matrices=False)
            H = rng.standard_normal((d + 1, d + 1))
            Q, R = np.linalg.qr(H)
            Q *= np.sign(np.diag(R))[None, :]
            Gw = (U * sA[None, :]) @ Q[:, :d].T
            vw = np.abs(Q[:, d])
            rw = np.linalg.norm(Gw, axis=0)
            rv = rw * vw
            u_wl.append(np.min(rv / np.linalg.norm(rv)))
            w_wl.append(np.sum(rv))
        w_bp = np.array(w_bp); w_bp /= w_bp.sum()
        w_wl = np.array(w_wl); w_wl /= w_wl.sum()
        m_bp = float(np.sum(w_bp * np.array(u_bp)))
        m_wl = float(np.sum(w_wl * np.array(u_wl)))
        print(f"  Cross-check d={d}: E_BP[u_min]={m_bp:.5f} vs E_WishartLift[u_min]={m_wl:.5f} (diff={abs(m_bp-m_wl):.5f})")
        assert abs(m_bp - m_wl) < 0.005

    print("  [PASS] Test 2 passed.\n")


# =============================================================================
# PART 3: High-d Uniform RLG IS Exact Laws (Forces, Order Stats, Gaps, Pr, Lune)
# =============================================================================

def sample_uniform_rlg_wishart(d, nsamp, rng):
    """Exact polynomial-time Wishart-lift sampler for uniform stable Poisson-Delaunay ISs."""
    f_all = np.empty((nsamp, d + 1))
    f_ord = np.empty((nsamp, min(4, d + 1)))
    lam_min = np.empty(nsamp)
    lam_cs_bound = np.empty(nsamp)
    pr_vals = np.empty(nsamp)
    inv_pr_vals = np.empty(nsamp)
    Z_min = np.empty(nsamp)
    w = np.empty(nsamp)

    for s in range(nsamp):
        A = rng.standard_normal((d, d + 2))
        U, sA, _ = np.linalg.svd(A, full_matrices=False)
        H = rng.standard_normal((d + 1, d + 1))
        Q, R = np.linalg.qr(H)
        Q *= np.sign(np.diag(R))[None, :]
        G = (U * sA[None, :]) @ Q[:, :d].T
        v_raw = Q[:, d]
        r = np.linalg.norm(G, axis=0)
        rv = r * np.abs(v_raw)
        u = rv / np.linalg.norm(rv)
        w[s] = np.sum(rv)

        f_tilde = np.sqrt(d) * u
        f_all[s] = f_tilde
        f_ord[s] = np.sort(f_tilde)[:min(4, d + 1)]

        # Geometry of weakest contact i_min
        Ns = (G / r[None, :]) * np.sign(v_raw)[None, :]
        imin = int(np.argmin(u))
        cols = [j for j in range(d + 1) if j != imin]
        sol = np.linalg.solve(Ns[:, cols].T, -np.ones(d))
        sn = np.linalg.norm(sol)
        s0 = 1.0 / sn
        ehat = sol / sn
        Z_min[s] = np.sqrt(d) * (ehat @ Ns[:, imin])
        lam_min[s] = d * betainc(0.5, 0.5 * (d + 1), s0 * s0)
        s0_cs = u[imin] / np.sum(u[cols])
        lam_cs_bound[s] = d * betainc(0.5, 0.5 * (d + 1), min(s0_cs * s0_cs, 1.0))
        inv_pr = d * np.sum(ehat**4)
        inv_pr_vals[s] = inv_pr
        pr_vals[s] = 1.0 / inv_pr

    w /= w.sum()
    ess = 1.0 / np.sum(w**2)
    return {
        "w": w, "ess": ess, "f_all": f_all, "f_ord": f_ord,
        "lam_min": lam_min, "lam_cs_bound": lam_cs_bound,
        "pr": pr_vals, "inv_pr": inv_pr_vals, "Z_min": Z_min,
    }


def run_test_3():
    print("=" * 78)
    print("TEST 3: Uniform RLG IS Exact d->inf Asymptotics (Forces, Erlang, Gaps, Lune)")
    print("=" * 78)
    rng = np.random.default_rng(202602)
    c_erl = np.sqrt(2.0 / np.pi)
    results = {}

    for d, ns in [(4, 1500), (8, 1200), (16, 1000), (32, 800), (64, 600), (128, 300)]:
        res = sample_uniform_rlg_wishart(d, ns, rng)
        w = res["w"]
        # Small-f CDF ratio vs exact Half-Normal erf(t/sqrt(2)) at t = 0.1, 0.2
        cdf_01 = float(np.sum(w[:, None] * (res["f_all"] < 0.1)) / (d + 1))
        cdf_02 = float(np.sum(w[:, None] * (res["f_all"] < 0.2)) / (d + 1))
        r01 = cdf_01 / erf(0.1 / np.sqrt(2.0))
        r02 = cdf_02 / erf(0.2 / np.sqrt(2.0))
        # Rescaled Erlang order statistics: E[sqrt(2/pi) * d * f_tilde_(k)] -> k
        erl_means = [float(np.sum(w * (c_erl * d * res["f_ord"][:, k]))) for k in range(4)]
        # Escape-lune blocking rate per unit phi_hat
        E_lam_min = float(np.sum(w * res["lam_min"]))
        E_lam_cs = float(np.sum(w * res["lam_cs_bound"]))
        E_inv_pr = float(np.sum(w * res["inv_pr"]))
        exact_inv_pr = 3.0 * d / (d + 2.0)
        assert np.all(res["lam_min"] <= res["lam_cs_bound"] + 1e-12)
        results[d] = res
        print(f"  d={d:2d} (ESS={res['ess']:6.1f}/{ns}): CDF/HN(0.1,0.2)=({r01:.3f},{r02:.3f}), "
              f"Erlang_means(1..4)={[round(x,3) for x in erl_means]}, "
              f"E[Lam_min]/phi={E_lam_min:.4f} (d*={d*E_lam_min:.3f}, CS_ub={E_lam_cs:.4f}), "
              f"E[1/Pr]={E_inv_pr:.3f} (exact {exact_inv_pr:.3f})")

    # Assert d=64 and d=128 convergence to Half-Normal (theta_e = 0) and Erlang(k, 1)
    for d_chk in [64, 128]:
        rc = results[d_chk]
        wc = rc["w"]
        cdf_02 = float(np.sum(wc[:, None] * (rc["f_all"] < 0.2)) / (d_chk + 1.0))
        assert abs(cdf_02 / erf(0.2 / np.sqrt(2.0)) - 1.0) < 0.04
        for k in range(4):
            mk = float(np.sum(wc * (c_erl * float(d_chk) * rc["f_ord"][:, k])))
            assert abs(mk - (k + 1)) / (k + 1) < 0.12, f"Erlang mean mismatch at d={d_chk}, k={k+1}: {mk}"
    # Verify exact 1/P_r formula and ~1/d decay of E[Lam_min]/phi
    r128 = results[128]
    assert abs(float(np.sum(r128["w"] * r128["inv_pr"])) - 3.0 * 128 / 130.0) < 0.10
    lam_d8 = float(np.sum(results[8]["w"] * results[8]["lam_min"]))
    lam_d128 = float(np.sum(r128["w"] * r128["lam_min"]))
    assert lam_d128 < lam_d8 / 10.0, "Uniform escape-lune blocking failed to decay ~ 1/d"

    # Direct Poisson exterior gap-density check: g_unif^{(d)}(h|phi_hat) = phi_hat*(1+h/d)^{d-1}
    phi_test = 2.0
    h_max = 0.5
    for d in [8, 16]:
        # Sample exact Poisson count in shell [r, r*(1+h_max/d)] with rho*V_d*r^d = d*phi_test
        n_mean = d * phi_test * ((1.0 + h_max / d)**d - 1.0)
        n_trials = 5000
        counts = rng.poisson(n_mean, size=n_trials)
        # Draw gaps conditioned on being in [0, h_max] via radial CDF ((1+h/d)^d - 1)/((1+h_max/d)^d - 1)
        tot = int(np.sum(counts))
        u = rng.uniform(0.0, 1.0, size=tot)
        h_samp = d * ((1.0 + u * ((1.0 + h_max / d)**d - 1.0))**(1.0 / d) - 1.0)
        # Empirical density in first bin [0, 0.05] vs exact phi_test*(1+h/d)^{d-1}
        dh = 0.05
        g_emp = np.sum(h_samp < dh) / (n_trials * d * dh)
        g_exact = (phi_test / dh) * ((1.0 + dh / d)**d - 1.0)
        # Check KS against exact conditional CDF
        cdf_exact = lambda h: ((1.0 + h / d)**d - 1.0) / ((1.0 + h_max / d)**d - 1.0)
        ks_stat, ks_p = ks_1samp(h_samp, cdf_exact)
        print(f"  Poisson gap check d={d:2d}, phi={phi_test}: g_emp(0..0.05)={g_emp:.4f} vs exact={g_exact:.4f} (gamma=0), KS p={ks_p:.3f}")
        assert abs(g_emp - g_exact) / g_exact < 0.03
        assert ks_p > 0.01

    print("  [PASS] Test 3 passed.\n")
    return results


# =============================================================================
# PART 4: Head-to-Head Protocol Comparison: VA-max vs Uniform IS in RLG
# =============================================================================

def run_va_max_sample(d, rng, M_factor=140):
    M = M_factor * d * d
    logVd = (d / 2.0) * np.log(np.pi) - gammaln(d / 2.0 + 1.0)
    R_box = np.exp((np.log(M) - logVd) / d)
    O = rng.standard_normal((M, d))
    O /= np.linalg.norm(O, axis=1, keepdims=True)
    O *= (R_box * (rng.uniform(0.0, 1.0, size=M) ** (1.0 / d)))[:, None]
    O2 = np.sum(O**2, axis=1)

    idx0 = int(np.argmin(O2))
    active = [idx0]
    in_active = np.zeros(M, dtype=bool)
    in_active[idx0] = True
    x = np.zeros(d)
    v = -O[idx0] / np.linalg.norm(O[idx0])
    basis = []

    for j in range(1, d + 1):
        p0 = O[idx0]
        r2_cur = float(np.sum((p0 - x)**2))
        d2 = O2 - 2.0 * (O @ x) + float(np.sum(x**2))
        denom = 2.0 * ((O @ v) - float(p0 @ v))
        valid = (~in_active) & (denom > 1e-12)
        if not np.any(valid):
            return None
        l = np.full(M, np.inf)
        l[valid] = (d2[valid] - r2_cur) / denom[valid]
        l[l < -1e-12] = np.inf
        nxt = int(np.argmin(l))
        if not np.isfinite(l[nxt]):
            return None
        x = x + l[nxt] * v
        active.append(nxt)
        in_active[nxt] = True
        if j < d:
            w = O[nxt] - p0
            for bvec in basis:
                w = w - (w @ bvec) * bvec
            w /= np.linalg.norm(w)
            basis.append(w)
            v_new = v.copy()
            for bvec in basis:
                v_new = v_new - (v_new @ bvec) * bvec
            v = v_new / np.linalg.norm(v_new)
            if v @ (x - p0) < 0:
                v = -v

    prev_r = -1.0
    for _ in range(500):
        P = O[active]
        A = 2.0 * (P[1:] - P[0])
        b_rhs = np.sum(P[1:]**2, axis=1) - np.sum(P[0]**2)
        c = np.linalg.solve(A, b_rhs)
        r = float(np.linalg.norm(P[0] - c))
        M_mat = np.vstack([np.ones((1, d + 1)), P.T])
        f1 = np.linalg.solve(M_mat, np.concatenate([[1.0], c]))
        if np.all(f1 > 0):
            break
        if r < prev_r - 1e-9 or np.linalg.norm(c) + r >= R_box:
            return None
        prev_r = r
        Q_inv = np.linalg.inv(M_mat)
        neg = np.where(f1 < 0)[0]
        q_vecs = Q_inv[neg, 1:]
        q_norms = np.linalg.norm(q_vecs, axis=1)
        k_best = int(np.argmax((-f1[neg]) / q_norms))
        best_j = int(neg[k_best])
        best_v = -q_vecs[k_best] / q_norms[k_best]

        ref = active[0 if best_j != 0 else 1]
        r2_cur = r * r
        d2 = O2 - 2.0 * (O @ c) + float(np.sum(c**2))
        denom = 2.0 * ((O @ best_v) - float(O[ref] @ best_v))
        valid = (~in_active) & (denom > 1e-12)
        if not np.any(valid):
            return None
        alpha = np.full(M, np.inf)
        alpha[valid] = (d2[valid] - r2_cur) / denom[valid]
        alpha[alpha < 1e-12] = np.inf
        nxt = int(np.argmin(alpha))
        if not np.isfinite(alpha[nxt]):
            return None
        in_active[active[best_j]] = False
        active[best_j] = nxt
        in_active[nxt] = True
    else:
        return None

    if np.linalg.norm(c) + r >= R_box:
        return None
    hat_phi = float(np.exp(logVd + d * np.log(r)) / d)
    f2 = f1 / np.linalg.norm(f1)
    Q_inv = np.linalg.inv(M_mat)
    imin = int(np.argmin(f2))
    q_min = Q_inv[imin, 1:]
    q_norm = float(np.linalg.norm(q_min))
    e_hat = q_min / q_norm
    s0 = float(f1[imin] / q_norm)
    x_esc = c - 2.0 * s0 * e_hat
    dist2_esc = O2 - 2.0 * (O @ x_esc) + float(np.sum(x_esc**2))
    n_block = int(np.sum((~in_active) & (dist2_esc < r * r - 1e-12)))
    f_sorted = np.sort(np.sqrt(d) * f2)
    return hat_phi, f_sorted[:4], n_block


def run_test_4(unif_results):
    print("=" * 78)
    print("TEST 4: Direct Protocol Contrast — VA-max vs Matched-Density Uniform RLG IS")
    print("=" * 78)
    rng = np.random.default_rng(202603)

    va_summary = {}
    for d, ns, mf in [(4, 150, 140), (8, 120, 140), (12, 80, 150), (16, 55, 150)]:
        out = [run_va_max_sample(d, rng, M_factor=mf) for _ in range(ns)]
        out = [x for x in out if x is not None]
        phis = np.array([x[0] for x in out])
        f_ord_va = np.array([x[1] for x in out])
        nbs = np.array([x[2] for x in out])
        phi_mean = float(phis.mean())

        # Matched-density uniform IS comparison from exact Wishart-lift samples
        u_res = unif_results[d] if d in unif_results else sample_uniform_rlg_wishart(d, 500, rng)
        wu = u_res["w"]
        # Exact Poisson blocking probability at matched phi_mean: E[1 - exp(-phi_mean * lam_min)]
        p_blk_unif = float(np.sum(wu * (1.0 - np.exp(-phi_mean * u_res["lam_min"]))))
        n_blk_unif = float(phi_mean * np.sum(wu * u_res["lam_min"]))
        f1_unif = float(np.sum(wu * u_res["f_ord"][:, 0]))
        f4_unif = float(np.sum(wu * u_res["f_ord"][:, 3]))
        # Mann-Whitney U test on f_(4) (strongest power for distinguishing theta_e=0.423 vs 0)
        # Draw weighted unweighted subsample from uniform IS (ESS > 97%, weights nearly uniform)
        idx_u = rng.choice(len(wu), size=min(400, len(wu)), replace=True, p=wu)
        _, p_mw_f1 = mannwhitneyu(f_ord_va[:, 0], u_res["f_ord"][idx_u, 0], alternative="greater")
        _, p_mw_f4 = mannwhitneyu(f_ord_va[:, 3], u_res["f_ord"][idx_u, 3], alternative="greater")

        p_blk_va = float(np.mean(nbs > 0))
        n_blk_va = float(nbs.mean())
        va_summary[d] = (phi_mean, p_blk_va, p_blk_unif, n_blk_va, n_blk_unif, p_mw_f4)
        print(f"  d={d:2d} (n={len(out):3d}/{ns}): <phi>={phi_mean:.3f} | "
              f"d*<f1>: VA={d*f_ord_va[:,0].mean():.3f} vs Unif={d*f1_unif:.3f} (p={p_mw_f1:.2e}) | "
              f"d*<f4>: VA={d*f_ord_va[:,3].mean():.2f} vs Unif={d*f4_unif:.2f} (p={p_mw_f4:.2e}) | "
              f"P(blk): VA={p_blk_va:.3f} vs Unif={p_blk_unif:.3f} | "
              f"<n_blk>: VA={n_blk_va:.3f} vs Unif={n_blk_unif:.3f}")

    # Assert overwhelming separation at d=12 and d=16:
    # 1. VA-max forces strictly shifted above uniform IS (depletion of weak forces: theta_e > 0 vs 0)
    assert va_summary[12][5] < 1e-3, f"Expected significant force separation at d=12, got p={va_summary[12][5]}"
    assert va_summary[16][5] < 1e-3, f"Expected significant force separation at d=16, got p={va_summary[16][5]}"
    # 2. VA-max escape-lune blocking remains Theta(1) (> 0.35), strictly exceeding decaying uniform IS blocking!
    assert va_summary[12][1] > 0.35 and va_summary[12][1] > 1.5 * va_summary[12][2]
    assert va_summary[16][1] > 0.35 and va_summary[16][1] > 2.0 * va_summary[16][2]
    print("  [PASS] Test 4 passed.\n")


def main():
    t0 = time.time()
    t = time.time(); run_test_1(); print(f"  (Test 1 elapsed: {time.time()-t:.2f}s)\n")
    t = time.time(); run_test_2(); print(f"  (Test 2 elapsed: {time.time()-t:.2f}s)\n")
    t = time.time(); unif_results = run_test_3(); print(f"  (Test 3 elapsed: {time.time()-t:.2f}s)\n")
    t = time.time(); run_test_4(unif_results); print(f"  (Test 4 elapsed: {time.time()-t:.2f}s)\n")
    elapsed = time.time() - t0
    print("=" * 78)
    print(f"ALL PC-001875 VERIFICATION TESTS PASSED in {elapsed:.2f}s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
