#!/usr/bin/env python3
"""Offline verification suite for Physics Commons problem PC-004083 (PC-4083):
Population-size scaling of sensory information in cortex.

Uses ONLY Python standard library + numpy + scipy, ZERO network calls.
Loads the compact SHA-256-provenanced summary archive `cortical_summary.npz`
produced by `build_cortical_summary.py` in the same directory, verifies all
analytical identities/bounds in Theorems 1-3 (including the exact finite-N
k=1..N asymptotics for all beta_eta > 0 in Theorem 1), runs a live synthetic
Marchenko-Pastur / Hadamard finite-K bias audit, verifies finite-K-respecting
MI bounds on natimg2800 (strictly <= log2 K), compares Theorem 2 Gaussian-model
bounds against finite-trial decoder residuals on natimg32, verifies Theorem 3
on 12 primate V1 spiking sessions, and asserts all core claims in SOLUTION.md.
"""

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json
import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import curve_fit
from scipy.special import gamma as gamma_fn, hyp2f1, logsumexp
from scipy.stats import gamma as gamma_dist, norm, ortho_group


def r2_score(y, y_hat):
    y = np.asarray(y, dtype=np.float64)
    y_hat = np.asarray(y_hat, dtype=np.float64)
    return float(1.0 - np.sum((y - y_hat) ** 2) / np.sum((y - np.mean(y)) ** 2))


def tilc_fn(n, c, d_inf):
    return (c * n) / (1.0 + (c * n) / d_inf)


def plaw_fn(n, a, k):
    return a * (n ** k)


def h2_bits(p):
    p = np.clip(np.asarray(p, dtype=np.float64), 1e-15, 1.0 - 1e-15)
    return -(p * np.log2(p) + (1.0 - p) * np.log2(1.0 - p))


def fano_lower_bound(acc, K):
    """Distribution-free Fano's inequality lower bound on I(S; R) <= log2 K."""
    pe = np.clip(1.0 - np.asarray(acc, dtype=np.float64), 0.0, 1.0 - 1.0 / K)
    H_fano = np.where(pe <= 1e-15, 0.0, h2_bits(pe) + pe * np.log2(K - 1.0))
    return np.maximum(0.0, np.log2(K) - H_fano)


def phi_radau(x):
    """Exact Gauss-Radau remainder kernel (ln(1+x) - x + x^2/2) / x^2."""
    if x <= 1e-6:
        return x / 3.0 - (x ** 2) / 4.0
    return (np.log1p(x) - x + 0.5 * x * x) / (x * x)


def I_exact_sum(N_int, alpha2, beta_e, c2=0.10, ce=0.05, s0=1.0):
    """Exact finite-N co-aligned Gaussian-channel capacity sum over k = 1..N."""
    k = np.arange(1, int(N_int) + 1, dtype=np.float64)
    x = (N_int * c2 * (k ** (-alpha2))) / (s0 + N_int * ce * (k ** (-beta_e)))
    return float(np.sum(np.log1p(x)) / (2.0 * np.log(2.0)))


def I_bounded_em(N_val, alpha2, beta_e, c2=0.10, ce=0.05, s0=1.0, k_split=200):
    """Exact finite-N sum k=1..k_split plus bounded Euler-Maclaurin on [k_split, N].
    Strictly respects the rank-N cap k <= N for all beta_eta > 0.
    """
    if N_val <= k_split + 2:
        return I_exact_sum(int(round(N_val)), alpha2, beta_e, c2, ce, s0)
    k = np.arange(1, k_split + 1, dtype=np.float64)

    def g_k(kv):
        return np.log1p((N_val * c2 * (kv ** (-alpha2))) / (s0 + N_val * ce * (kv ** (-beta_e))))

    s_head = float(np.sum(g_k(k)))
    t0, t1 = np.log(float(k_split)), np.log(float(N_val))

    def ft(t):
        et = np.exp(t)
        return np.log1p((N_val * c2 * np.exp(-alpha2 * t)) / (s0 + N_val * ce * np.exp(-beta_e * t))) * et

    val_int, _ = quad(ft, t0, t1, limit=400, epsrel=1e-12, epsabs=1e-14)

    def dg_du(u):
        num = N_val * c2 * (u ** (-alpha2))
        den = s0 + N_val * ce * (u ** (-beta_e))
        x = num / den
        dx = x * (-alpha2 / u + (N_val * ce * beta_e * (u ** (-beta_e - 1.0))) / den)
        return dx / (1.0 + x)

    em = (
        val_int
        + 0.5 * (g_k(float(N_val)) - g_k(float(k_split)))
        + (dg_du(float(N_val)) - dg_du(float(k_split))) / 12.0
    )
    return float((s_head + em) / (2.0 * np.log(2.0)))


def hybrid_radau_ci_rich(X1, X2, rng, r_cap=20, scale=1.0):
    """Finite-K debiased CI Gaussian-channel capacity estimator:
    2-fold Richardson-debiased top-r full-matrix log-det + exact U-statistic
    eigenmoment (m1, m2, m3) Gauss-Radau tail.
    """
    K, N = X1.shape
    X1c = X1 - X1.mean(0, keepdims=True)
    X2c = X2 - X2.mean(0, keepdims=True)
    dE_all = 0.5 * np.sum((X1c - X2c) ** 2, axis=0) / (K - 1.0)
    inv_dE = 1.0 / np.sqrt(np.maximum(dE_all, 1e-12))
    W1 = X1c * inv_dE[None, :]
    W2 = X2c * inv_dE[None, :]
    perm = rng.permutation(K)
    halves = [(perm[:K // 2], perm[K // 2:]), (perm[K // 2:], perm[:K // 2])]
    res1 = []
    for idxA, idxB in halves:
        A1 = W1[idxA] - W1[idxA].mean(0, keepdims=True)
        A2 = W2[idxA] - W2[idxA].mean(0, keepdims=True)
        B1 = W1[idxB] - W1[idxB].mean(0, keepdims=True)
        B2 = W2[idxB] - W2[idxB].mean(0, keepdims=True)
        KA, KB = len(idxA), len(idxB)
        SSA = 0.5 * (A1.T @ A2 + A2.T @ A1) / (KA - 1.0)
        evA, VA = np.linalg.eigh(SSA)
        evA = evA[::-1]
        VA = VA[:, ::-1]
        thr = max(0.35, 1.5 * np.sqrt(N / float(KA)))
        r = int(min(r_cap, N, np.sum(evA > thr)))
        if r > 0:
            Vr = VA[:, :r]
            Y1 = B1 @ Vr
            Y2 = B2 @ Vr
            Z1 = B1 - Y1 @ Vr.T
            Z2 = B2 - Y2 @ Vr.T

            def par_ld(y1, y2):
                k = len(y1)
                y1c = y1 - y1.mean(0, keepdims=True)
                y2c = y2 - y2.mean(0, keepdims=True)
                M = 0.5 * (y1c.T @ y2c + y2c.T @ y1c) / (k - 1.0)
                ev = np.linalg.eigvalsh(M)
                return 0.5 / np.log(2.0) * float(np.sum(np.log(np.maximum(1.0 + scale * ev, 1e-4)))), M

            i1_f, M11 = par_ld(Y1, Y2)
            pb = rng.permutation(KB)
            hb = KB // 2
            i1_a, _ = par_ld(Y1[pb[:hb]], Y2[pb[:hb]])
            i1_b, _ = par_ld(Y1[pb[hb:]], Y2[pb[hb:]])
            I1_par = 2.0 * i1_f - 0.5 * (i1_a + i1_b)
            ev11, U11 = np.linalg.eigh(M11)
        else:
            Z1, Z2 = B1, B2
            I1_par = 0.0
        if r == N:
            res1.append(I1_par)
            continue
        G = Z1 @ Z2.T
        m1 = float(np.sum(np.diag(G))) / (KB - 1.0)
        GGt = G * G.T
        m2 = max(0.0, float(np.sum(GGt) - np.sum(np.diag(GGt))) / (KB * (KB - 1.0)))
        G0 = G.copy()
        np.fill_diagonal(G0, 0.0)
        m3 = max(0.0, float(np.sum((G0 @ G0) * G0.T)) / (KB * (KB - 1.0) * (KB - 2.0)))
        sch1 = 0.0
        if r > 0:
            W1m = (U11 * (1.0 / np.maximum(1.0 + scale * ev11, 0.2))[None, :]) @ U11.T
            GY1 = Y1 @ W1m @ Y2.T
            sch1 = float(np.sum(GY1 * G.T) - np.sum(np.diag(GY1 * G.T))) / (KB * (KB - 1.0))
        s_m1 = scale * (m1 - scale * sch1)
        s_m2 = (scale ** 2) * m2
        lbar = (scale * m3 / m2) if m2 > 1e-9 else 0.0
        tail1 = s_m1 - 0.5 * s_m2 + s_m2 * phi_radau(lbar)
        res1.append(I1_par + 0.5 / np.log(2.0) * tail1)
    return float(np.mean(res1))


def legacy_diagsum_estimator(X1, X2, rng):
    """Legacy split-half diagonal-sum estimator audited for Hadamard upward bias."""
    K, N = X1.shape
    perm = rng.permutation(K)
    A, B = perm[:K // 2], perm[K // 2:]
    KA, KB = len(A), len(B)
    X1A, X2A = X1[A] - X1[A].mean(0, keepdims=True), X2[A] - X2[A].mean(0, keepdims=True)
    X1B, X2B = X1[B] - X1[B].mean(0, keepdims=True), X2[B] - X2[B].mean(0, keepdims=True)
    DA = (X1A - X2A) / np.sqrt(2.0 * KA)
    DB = (X1B - X2B) / np.sqrt(2.0 * KB)
    SE_A, SE_B = DA.T @ DA, DB.T @ DB
    SS_A = 0.5 * (X1A.T @ X2A + X2A.T @ X1A) / KA
    SS_B = 0.5 * (X1B.T @ X2B + X2B.T @ X1B) / KB
    dE_A, dE_B = np.diag(SE_A).copy(), np.diag(SE_B).copy()
    lam = 0.05 + 0.15 * (N / KA)
    ev, V = np.linalg.eigh(SE_A + lam * np.diag(dE_A))
    W_wh = V * (1.0 / np.sqrt(np.maximum(ev, 1e-8)))[None, :]
    _, U_int = np.linalg.eigh(W_wh.T @ SS_A @ W_wh)
    W_int = W_wh @ U_int[:, ::-1]
    s_i = np.sum(W_int * (SS_B @ W_int), axis=0)
    n_i = np.sum(W_int * (SE_B @ W_int), axis=0)
    I_i = 0.5 * float(np.sum(np.log2(1.0 + np.clip(s_i / np.maximum(n_i, 1e-8), -0.95, 1e6))))
    W_wh_c = np.diag(1.0 / np.sqrt(np.maximum(dE_A, 1e-8)))
    _, U_ci = np.linalg.eigh(W_wh_c.T @ SS_A @ W_wh_c)
    W_ci = W_wh_c @ U_ci[:, ::-1]
    s_c = np.sum(W_ci * (SS_B @ W_ci), axis=0)
    n_c = np.sum((W_ci ** 2) * dE_B[:, None], axis=0)
    I_c = 0.5 * float(np.sum(np.log2(1.0 + np.clip(s_c / np.maximum(n_c, 1e-8), -0.95, 1e6))))
    return I_i, I_c


def main():
    t0 = time.time()
    here = os.path.dirname(os.path.abspath(__file__))
    npz_path = os.path.join(here, "cortical_summary.npz")
    build_path = os.path.join(here, "build_cortical_summary.py")
    assert os.path.exists(npz_path), f"Missing offline summary bundle: {npz_path}"
    assert os.path.exists(build_path), f"Missing preprocessing script: {build_path}"
    size_kb = os.path.getsize(npz_path) / 1024.0
    assert size_kb < 10240.0, f"Bundle too large: {size_kb:.1f} KB"

    D = np.load(npz_path, allow_pickle=False)
    hashes = json.loads(str(D["raw_file_sha256_json"]))
    assert len(hashes) == 21, f"Expected 21 raw SHA-256 hashes, got {len(hashes)}"
    print("=" * 80)
    print(f"PC-004083 VERIFICATION SUITE  |  bundle={size_kb:.1f} KB  |  arrays={len(D.files)}  |  raw_hashes={len(hashes)}")
    print("=" * 80)

    # =========================================================================
    # SECTION 1: THEOREM 1 — FINITE-N (k=1..N) GAUSSIAN-CHANNEL PHASE DIAGRAM
    # =========================================================================
    print("\n[SECTION 1] Theorem 1: Finite-N (k=1..N) Gaussian-channel capacity & phase diagram")

    # 1.1 Exact Euler-Beta reflection integral
    for alpha in [1.04, 1.20, 1.50, 2.00]:
        q_val, _ = quad(lambda u: np.log(1.0 + u ** (-alpha)), 0.0, np.inf, limit=250)
        exact = np.pi / np.sin(np.pi / alpha)
        rel_err = abs(q_val - exact) / exact
        pref_bits = exact / (2.0 * np.log(2.0))
        assert rel_err < 1e-8, f"Beta integral mismatch at alpha={alpha}: {rel_err}"
        print(f"  Beta integral alpha={alpha:.2f}: exact={exact:.6f}, bits_pref={pref_bits:.4f}, rel_err={rel_err:.2e}")

    # 1.2 Exact Fiedler determinant inequality across 200 Haar-random O(30) rotations
    rng = np.random.default_rng(123)
    N_f = 30
    a_spec = np.sort(rng.uniform(0.1, 10.0, size=N_f))[::-1]
    b_spec = np.sort(rng.uniform(0.5, 20.0, size=N_f))[::-1]
    f_lb = 0.5 * np.sum(np.log2(1.0 + a_spec / b_spec))
    f_ub = 0.5 * np.sum(np.log2(1.0 + a_spec / b_spec[::-1]))
    f_vals = []
    for _ in range(200):
        U = ortho_group.rvs(N_f, random_state=rng)
        B_mat = U @ np.diag(b_spec) @ U.T
        A_mat = np.diag(a_spec)
        _, ld1 = np.linalg.slogdet(A_mat + B_mat)
        _, ld2 = np.linalg.slogdet(B_mat)
        f_vals.append(0.5 * (ld1 - ld2) / np.log(2.0))
    assert min(f_vals) >= f_lb - 1e-10 and max(f_vals) <= f_ub + 1e-10
    print(f"  Fiedler sandwich (200 O(30) rotations): LB={f_lb:.4f} <= [{min(f_vals):.4f}, {max(f_vals):.4f}] <= UB={f_ub:.4f}")

    # 1.2b Model-free Markov + Fiedler no-saturation bound (non-power-law, non-commuting extensive-trace noise)
    rng_m = np.random.default_rng(7)
    N_m = 200
    ks_m = np.arange(1, N_m + 1, dtype=float)
    s_m = np.where(ks_m <= 10.0, (ks_m / 10.0) ** (-0.5), (ks_m / 10.0) ** (-1.20))
    a_m = N_m * 0.15 * s_m / np.sum(s_m)
    b_m = np.ones(N_m)
    b_m[:5] = 0.08 * N_m
    b_m[5:30] = 0.008 * N_m
    b_m = np.sort(b_m)[::-1]
    sig_bar2 = float(np.mean(b_m))
    assert np.all(b_m <= sig_bar2 * N_m / ks_m + 1e-12)
    Q_m, _ = np.linalg.qr(rng_m.normal(size=(N_m, N_m)))
    B_m = (Q_m * b_m[None, :]) @ Q_m.T
    _, ld_ab_m = np.linalg.slogdet(np.diag(a_m) + B_m)
    _, ld_b_m = np.linalg.slogdet(B_m)
    I_exact_m = 0.5 * (ld_ab_m - ld_b_m) / np.log(2.0)
    I_fied_m = 0.5 * float(np.sum(np.log2(1.0 + a_m / b_m)))
    I_mark_m = 0.5 * float(np.sum(np.log2(1.0 + a_m / (sig_bar2 * N_m / ks_m))))
    assert I_mark_m <= I_fied_m + 1e-12 and I_fied_m <= I_exact_m + 1e-10
    print(f"  Model-free extensive-trace Markov<=Fiedler<=Exact (N=200): {I_mark_m:.4f} <= {I_fied_m:.4f} <= {I_exact_m:.4f} bits")

    # 1.3 Exact Phase II differential-correlation ratio R(eps, alpha) = (1+eps)^(1/a) - eps^(1/a)
    for alpha in [1.04, 1.20, 1.50]:
        q_exp = alpha / (alpha - 1.0)
        w_hi = np.exp(-20.0 * (alpha - 1.0))
        for eps in [0.05, 0.25, 0.50, 1.00]:
            part1, _ = quad(
                lambda t: np.log1p(1.0 / (eps + np.exp(alpha * t))) * np.exp(t),
                -40.0, 20.0, limit=250, epsrel=1e-12
            )
            part2, _ = quad(
                lambda w: (1.0 / (alpha - 1.0)) * (np.log1p((w ** q_exp) / (1.0 + eps * (w ** q_exp))) / (w ** q_exp)) if w > 0.0 else 1.0 / (alpha - 1.0),
                0.0, w_hi, limit=250, epsrel=1e-12
            )
            num = part1 + part2
            den = np.pi / np.sin(np.pi / alpha)
            exact_r = (1.0 + eps) ** (1.0 / alpha) - eps ** (1.0 / alpha)
            assert abs(num / den - exact_r) < 1e-11
    print("  Phase II exact ratio (1+eps)^(1/a) - eps^(1/a) verified across 12 (alpha, eps) pairs (err < 1e-11)")

    # 1.4 Strictly finite-N (k=1..N) verification across ALL (alpha_2 > 1, beta_eta > 0) regimes
    c2, ce, s0 = 0.10, 0.05, 1.0
    max_em_err = 0.0
    for a_t, b_t, ce_t in [
        (1.2, 1.0, 0.0), (1.2, 2.0, ce), (1.2, 1.2, ce), (1.2, 1.0, ce),
        (1.2, 0.6, ce), (1.2, 0.2, ce), (1.2, 0.1, ce),
        (1.8, 1.2, ce), (2.5, 1.8, ce), (2.5, 1.5, ce), (2.5, 1.2, ce), (2.0, 1.0, ce),
    ]:
        ex = I_exact_sum(100000, a_t, b_t, c2=c2, ce=ce_t, s0=s0)
        em = I_bounded_em(100000, a_t, b_t, c2=c2, ce=ce_t, s0=s0)
        err = abs(ex - em) / ex
        max_em_err = max(max_em_err, err)
        assert err < 1e-10, f"Bounded EM vs exact sum mismatch at ({a_t},{b_t}): {err}"
    print(f"  Exact k=1..N sum vs bounded-[1,N] Euler-Maclaurin at N=100,000 (12 regimes): max_rel_err={max_em_err:.2e}")

    Ns_asym = np.array([1e6, 1e8, 1e10, 1e12])
    Ns_ext = np.array([1e8, 1e10, 1e12, 1e14])

    # (A) Extensive-trace regime (beta_eta > 1)
    # CI & Phase I & Phase II at alpha_2 = 1.20 (with exact 2-term finite-rank correction -c2/(2 ln 2 s0 (a2-1)) N^(2-a2))
    a2 = 1.20
    I_ci_12 = np.array([I_bounded_em(n, a2, 1.0, c2=c2, ce=0.0, s0=s0) for n in Ns_asym])
    lead_ci_12 = (np.pi / (2.0 * np.log(2.0) * np.sin(np.pi / a2))) * ((c2 / s0) ** (1.0 / a2)) * (Ns_asym ** (1.0 / a2))
    corr_12 = (c2 / (2.0 * np.log(2.0) * s0 * (a2 - 1.0))) * (Ns_asym ** (2.0 - a2))
    ci_2t_rat = float(I_ci_12[-1] / (lead_ci_12[-1] - corr_12[-1]))
    assert abs(ci_2t_rat - 1.0) < 1e-4

    # Check exact broken power-law head offset Delta_I_head = (a2-a1)/(2 ln 2) * (kb ln kb - ln(kb!))
    a1_h, kb_h = 0.5, 10
    k_h = np.arange(1, kb_h + 1, dtype=np.float64)
    A_h = 1e9
    dh_num = float(np.sum(np.log1p(A_h * (k_h ** (-a2))) - np.log1p(A_h * (kb_h ** (a1_h - a2)) * (k_h ** (-a1_h)))) / (2.0 * np.log(2.0)))
    dh_ex = float((a2 - a1_h) * (kb_h * np.log(kb_h) - float(np.sum(np.log(k_h)))) / (2.0 * np.log(2.0)))
    assert abs(dh_num - dh_ex) < 1e-6, f"Broken head offset mismatch: {dh_num} vs {dh_ex}"

    I_p1_12 = np.array([I_bounded_em(n, a2, 2.0, c2=c2, ce=ce, s0=s0) for n in Ns_asym])
    assert I_p1_12[-1] / I_ci_12[-1] > 0.999

    I_p2_12 = np.array([I_bounded_em(n, a2, a2, c2=c2, ce=ce, s0=s0) for n in Ns_asym])
    R2_12 = (1.0 + ce / c2) ** (1.0 / a2) - (ce / c2) ** (1.0 / a2)
    p2_2t_rat = float(I_p2_12[-1] / (R2_12 * lead_ci_12[-1] - corr_12[-1]))
    assert abs(p2_2t_rat - 1.0) < 1e-4

    # Also verify Phase II direct ratio convergence at alpha_2 = 1.50 (faster N^(-(a2-1)^2/a2) = N^(-1/6))
    a15 = 1.50
    I_ci_15 = I_bounded_em(1e12, a15, 1.0, c2=c2, ce=0.0, s0=s0)
    I_p2_15 = I_bounded_em(1e12, a15, a15, c2=c2, ce=ce, s0=s0)
    R2_15 = (1.0 + ce / c2) ** (1.0 / a15) - (ce / c2) ** (1.0 / a15)
    assert abs(I_p2_15 / I_ci_15 - R2_15) < 5e-3

    # Extensive-trace Phase IIIb (max(1, alpha2-1) < beta_eta < alpha2): (1.8, 1.2) and (2.5, 1.8)
    I_3b_ext1 = np.array([I_bounded_em(n, 1.8, 1.2, c2=c2, ce=ce, s0=s0) for n in Ns_asym])
    th_ext1 = 1.0 - (1.8 - 1.0) / 1.2
    pr_ext1 = (np.pi / (2.0 * np.log(2.0) * 1.2 * np.sin(np.pi * 0.8 / 1.2))) * (c2 / s0) * ((s0 / ce) ** (0.8 / 1.2))
    sl_ext1 = float(np.polyfit(np.log(Ns_asym[-3:]), np.log(I_3b_ext1[-3:]), 1)[0])
    rat_ext1 = float(I_3b_ext1[-1] / (pr_ext1 * (Ns_asym[-1] ** th_ext1)))
    assert abs(sl_ext1 - th_ext1) < 3e-3 and abs(rat_ext1 - 1.0) < 5e-3

    I_3b_ext2 = np.array([I_bounded_em(n, 2.5, 1.8, c2=c2, ce=ce, s0=s0) for n in Ns_ext])
    th_ext2 = 1.0 - (2.5 - 1.0) / 1.8
    pr_ext2 = (np.pi / (2.0 * np.log(2.0) * 1.8 * np.sin(np.pi * 1.5 / 1.8))) * (c2 / s0) * ((s0 / ce) ** (1.5 / 1.8))
    sl_ext2 = float((np.log(I_3b_ext2[-1]) - np.log(I_3b_ext2[-2])) / np.log(Ns_ext[-1] / Ns_ext[-2]))
    rat_ext2 = float(I_3b_ext2[-1] / (pr_ext2 * (Ns_ext[-1] ** th_ext2)))
    assert abs(sl_ext2 - th_ext2) < 5e-3 and abs(rat_ext2 - 1.0) < 2e-2

    # Extensive-trace Critical line (beta_eta = alpha2 - 1 > 1, requires alpha2 > 2): (2.5, 1.5)
    I_cr_ext = np.array([I_bounded_em(n, 2.5, 1.5, c2=c2, ce=ce, s0=s0) for n in Ns_asym])
    sl_cr_ext_ex = c2 / (2.0 * np.log(2.0) * ce * (2.5 - 1.0))
    sl_cr_ext = float((I_cr_ext[-1] - I_cr_ext[-2]) / np.log(Ns_asym[-1] / Ns_asym[-2]))
    assert abs(sl_cr_ext - sl_cr_ext_ex) < 1e-4

    # Extensive-trace Phase IIIa (1 < beta_eta < alpha2 - 1): (2.5, 1.2)
    I_3a_ext = I_bounded_em(1e12, 2.5, 1.2, c2=c2, ce=ce, s0=s0)
    k_inf = np.arange(1, 500001, dtype=np.float64)
    I_inf_ext = float(np.sum(np.log1p((c2 / ce) * (k_inf ** (-1.3)))) / (2.0 * np.log(2.0))) + (c2 / ce) / (2.0 * np.log(2.0) * 0.3) * (500000.5 ** (-0.3))
    assert abs(I_3a_ext - I_inf_ext) < 0.02

    # (B) Marginal boundary (beta_eta = 1)
    I_m_12 = np.array([I_bounded_em(n, 1.2, 1.0, c2=c2, ce=ce, s0=s0) for n in Ns_asym])
    pr_m_12 = c2 * float(hyp2f1(1.0, 0.8, 1.8, -s0 / ce)) / (2.0 * np.log(2.0) * ce * 0.8)
    sl_m_12 = float(np.polyfit(np.log(Ns_asym[-3:]), np.log(I_m_12[-3:]), 1)[0])
    rat_m_12 = float(I_m_12[-1] / (pr_m_12 * (Ns_asym[-1] ** 0.8)))
    assert abs(sl_m_12 - 0.80) < 3e-3 and abs(rat_m_12 - 1.0) < 5e-3

    I_tp = np.array([I_bounded_em(n, 2.0, 1.0, c2=c2, ce=ce, s0=s0) for n in Ns_asym])
    sl_tp_ex = c2 / (2.0 * np.log(2.0) * ce)
    sl_tp = float((I_tp[-1] - I_tp[-2]) / np.log(Ns_asym[-1] / Ns_asym[-2]))
    assert abs(sl_tp - sl_tp_ex) < 1e-4

    # (C) Rank-capped / super-extensive regime (0 < beta_eta < 1, where k_eta(N) >> N)
    # Rank-capped Phase IIIb: alpha2 = 1.20, beta_eta = 0.60 -> exponent = 1 + 0.6 - 1.2 = 0.4000 (NOT 0.667!)
    I_3b_rc = np.array([I_bounded_em(n, 1.2, 0.6, c2=c2, ce=ce, s0=s0) for n in Ns_asym])
    th_rc = 1.0 + 0.6 - 1.2
    pr_rc = c2 / (2.0 * np.log(2.0) * ce * th_rc)
    sl_rc = float((np.log(I_3b_rc[-1]) - np.log(I_3b_rc[-2])) / np.log(Ns_asym[-1] / Ns_asym[-2]))
    rat_rc = float(I_3b_rc[-1] / (pr_rc * (Ns_asym[-1] ** th_rc)))
    assert abs(sl_rc - 0.40) < 5e-4 and abs(rat_rc - 1.0) < 1e-3

    # Rank-capped Critical line: alpha2 = 1.20, beta_eta = 0.20 -> dI/dlnN = 1/ln 2 = 1.442695 bits (NOT 7.2135!)
    I_cr_rc = np.array([I_bounded_em(n, 1.2, 0.2, c2=c2, ce=ce, s0=s0) for n in Ns_asym])
    sl_cr_rc_ex = c2 / (2.0 * np.log(2.0) * ce)
    sl_cr_rc = float((I_cr_rc[-1] - I_cr_rc[-2]) / np.log(Ns_asym[-1] / Ns_asym[-2]))
    assert abs(sl_cr_rc - sl_cr_rc_ex) < 1e-4

    # Rank-capped Phase IIIa:
    #   (i) 1 < alpha2 - beta_eta < 2: (1.2, 0.1) -> tail-truncation N^(-(a2-be-1)) dominates
    I_3a_rc = I_bounded_em(1e12, 1.2, 0.1, c2=c2, ce=ce, s0=s0)
    I_inf_rc = float(np.sum(np.log1p((c2 / ce) * (k_inf ** (-1.1)))) / (2.0 * np.log(2.0))) + (c2 / ce) / (2.0 * np.log(2.0) * 0.1) * (500000.5 ** (-0.1))
    rem_rc = (c2 / (2.0 * np.log(2.0) * ce * 0.1)) * (1e12 ** (-0.1))
    assert abs((I_3a_rc + rem_rc) - I_inf_rc) < 1e-3
    #   (ii) alpha2 - beta_eta > 2: (3.0, 0.5) -> O(N^-1) private-noise shift C_priv / N dominates
    N_p3 = 100000
    I_3a_rc2 = I_exact_sum(N_p3, 3.0, 0.5, c2=c2, ce=ce, s0=s0)
    I_inf_rc2 = float(np.sum(np.log1p((c2 / ce) * (k_inf ** (-2.5)))) / (2.0 * np.log(2.0))) + (c2 / ce) / (2.0 * np.log(2.0) * 1.5) * (500000.5 ** (-1.5))
    c_priv_rc2 = (s0 / (2.0 * np.log(2.0) * ce)) * (
        float(np.sum((c2 / ce) * (k_inf ** (-2.0)) / (1.0 + (c2 / ce) * (k_inf ** (-2.5)))))
        + (c2 / ce) / 1.0 * (500000.5 ** (-1.0))
    )
    diff_rc2 = I_inf_rc2 - I_3a_rc2
    pred_rc2 = c_priv_rc2 / float(N_p3)
    assert abs(diff_rc2 / pred_rc2 - 1.0) < 1e-3, f"Rank-capped Phase IIIa N^-1 mismatch: {diff_rc2} vs {pred_rc2}"

    print(f"  [beta_eta > 1] CI(a2=1.2) 2-term rat={ci_2t_rat:.6f} (broken-head diff={dh_num:.5f} vs exact {dh_ex:.5f}) | P1(b=2.0) I/I_CI={I_p1_12[-1]/I_ci_12[-1]:.6f} | "
          f"P2(b=1.2) 2-term rat={p2_2t_rat:.6f} (P2 a2=1.5 direct rat={I_p2_15/I_ci_15:.5f} vs {R2_15:.5f})")
    print(f"  [beta_eta > 1] P3b(1.8,1.2): sl={sl_ext1:.5f} (exact {th_ext1:.5f}, pref_rat={rat_ext1:.5f}) | "
          f"P3b(2.5,1.8): sl={sl_ext2:.5f} (exact {th_ext2:.5f}, pref_rat={rat_ext2:.5f})")
    print(f"  [beta_eta > 1] Crit(2.5,1.5): dI/dlnN={sl_cr_ext:.6f} (exact {sl_cr_ext_ex:.6f}) | "
          f"P3a(2.5,1.2): I(1e12)={I_3a_ext:.5f} -> I_inf={I_inf_ext:.5f}")
    print(f"  [beta_eta = 1] Marginal(1.2,1.0): sl={sl_m_12:.5f} (exact 0.80000, 2F1 pref_rat={rat_m_12:.5f}) | "
          f"TriplePt(2.0,1.0): dI/dlnN={sl_tp:.6f} (exact {sl_tp_ex:.6f})")
    print(f"  [beta_eta < 1] Rank-capped P3b(1.2,0.6): sl={sl_rc:.5f} (exact {th_rc:.5f}, pref_rat={rat_rc:.6f})")
    print(f"  [beta_eta < 1] Rank-capped Crit(1.2,0.2): dI/dlnN={sl_cr_rc:.6f} (exact {sl_cr_rc_ex:.6f}) | "
          f"P3a(1.2,0.1): I(1e12)={I_3a_rc:.5f}, +rem={I_3a_rc+rem_rc:.5f} vs I_inf={I_inf_rc:.5f} | "
          f"P3a(3.0,0.5) N=1e5: I_inf-I={diff_rc2:.5e} vs C_priv/N={pred_rc2:.5e} (rat={diff_rc2/pred_rc2:.4f})")

    # Extensive-trace no-saturation corollary check (forces beta_eta > 1!)
    for b_m in [1.10, 1.18]:
        th_min = min(1.0 / 1.20, 1.0 - (1.20 - 1.0) / b_m)
        assert b_m > 1.0 and th_min > 2.0 - 1.20
    assert 1.18 < (3.43 - 1.0), "1D gratings alpha_S=3.43 allows extensive-trace Phase IIIa saturation"
    print(f"  No-saturation corollary (extensive trace => beta_eta > 1): alpha2=1.20, beta_eta in [1.10,1.18] -> "
          f"theta_min in [{1-0.2/1.10:.4f}, {1-0.2/1.18:.4f}] > 2-alpha2=0.8000 (vs 1D gratings alpha=3.43 -> Phase IIIa)")

    # =========================================================================
    # SECTION 1A-AUDIT: SYNTHETIC MARCHENKO-PASTUR & HADAMARD BIAS AUDIT
    # =========================================================================
    print("\n[SECTION 1A-AUDIT] Live synthetic finite-K Marchenko-Pastur & Hadamard bias audit")
    rng_b = np.random.default_rng(2026)
    for label, N_b, K_b, eps_b in [
        ("CI (N/K=0.29)", 400, 1400, 0.0),
        ("CI (N/K=0.45)", 400, 889, 0.0),
        ("Phase-II eps=0.5 (N/K=0.45)", 400, 889, 0.5),
    ]:
        k_b = np.arange(1, N_b + 1, dtype=float)
        w_b = np.where(k_b <= 10.0, (k_b / 10.0) ** (-0.5), (k_b / 10.0) ** (-1.20))
        w_b = w_b / np.sum(w_b) * (N_b * 0.15)
        Q_b, _ = np.linalg.qr(rng_b.normal(size=(N_b, N_b)))
        SigS_b = (Q_b * w_b[None, :]) @ Q_b.T
        SigE_b = np.eye(N_b) + eps_b * SigS_b
        LE_b = np.linalg.cholesky(SigE_b)
        F_b = rng_b.normal(size=(K_b, N_b)) @ (Q_b * np.sqrt(w_b)[None, :]).T
        X1_b = F_b + rng_b.normal(size=(K_b, N_b)) @ LE_b.T
        X2_b = F_b + rng_b.normal(size=(K_b, N_b)) @ LE_b.T
        ev_ib = np.maximum(np.linalg.eigvalsh(np.linalg.solve(SigE_b, SigS_b)), 0.0)
        dEb = np.diag(SigE_b)
        ev_cb = np.maximum(np.linalg.eigvalsh((SigS_b / np.sqrt(dEb)[:, None]) / np.sqrt(dEb)[None, :]), 0.0)
        t_ib = 0.5 * float(np.sum(np.log2(1.0 + ev_ib)))
        t_cb = 0.5 * float(np.sum(np.log2(1.0 + ev_cb)))
        nu_b = K_b - 1.0
        a1b = X1_b - X1_b.mean(0, keepdims=True)
        a2b = X2_b - X2_b.mean(0, keepdims=True)
        S1b = (a1b.T @ a1b) / nu_b
        S2b = (a2b.T @ a2b) / nu_b
        Db = (a1b - a2b) / np.sqrt(2.0)
        Sdb = (Db.T @ Db) / nu_b
        _, ld1b = np.linalg.slogdet(S1b)
        _, ld2b = np.linalg.slogdet(S2b)
        _, lddb = np.linalg.slogdet(Sdb)
        _, ldab = np.linalg.slogdet(0.5 * (S1b + S2b))
        plug_ib = (ldab - lddb) / (2.0 * np.log(2.0))
        bart_ib = (0.5 * (ld1b + ld2b) - lddb) / (2.0 * np.log(2.0))
        ci_deb = hybrid_radau_ci_rich(X1_b, X2_b, rng_b, r_cap=20, scale=1.0)
        leg_i, leg_c = legacy_diagsum_estimator(X1_b, X2_b, rng_b)
        assert plug_ib > 1.7 * t_ib, "Naive MP plug-in must show severe upward bias"
        if eps_b == 0.0:
            assert leg_c > 1.08 * t_cb and leg_i / leg_c < 0.90, "Legacy diag-sum must show Hadamard bias"
        assert abs(bart_ib / ci_deb - t_ib / t_cb) < 0.03, f"Debiased ratio err too large in {label}"
        print(f"  {label:28s}: true=({t_ib:5.2f}/{t_cb:5.2f}, r={t_ib/t_cb:.3f}) | "
              f"naive_MP={plug_ib:5.2f} ({(plug_ib/t_ib-1)*100:+.0f}%) | "
              f"diag_Hadamard=({leg_i:5.2f}/{leg_c:5.2f}, r={leg_i/leg_c:.3f}) | "
              f"debiased=({bart_ib:5.2f}/{ci_deb:5.2f}, r={bart_ib/ci_deb:.3f})")

    # =========================================================================
    # SECTION 1B: EMPIRICAL natimg2800 — GAUSSIAN MODEL VS FINITE-K BOUNDS
    # =========================================================================
    print("\n[SECTION 1B] Empirical natimg2800 (4 awake mouse V1 sessions): Gaussian-channel model capacity vs finite-K MI bounds")
    M_pool = 10000
    k_pp = np.arange(1, M_pool + 1, dtype=np.float64)
    w_pp = np.where(k_pp <= 10.0, (k_pp / 10.0) ** (-0.5), (k_pp / 10.0) ** (-1.20))
    w_pp /= np.sum(w_pp)
    pr_pp = float((np.sum(w_pp) ** 2) / np.sum(w_pp ** 2))
    print(f"  Pospisil-Pillow pool (M={M_pool}, a1=0.5, kb=10, a2=1.20): PR_S={pr_pp:.1f}, top10_frac={np.sum(w_pp[:10]):.3f}")

    for m in ["MP031", "MP032", "MP033", "MP034"]:
        K, N = [int(v) for v in D[f"nat2800_{m}_K_N"]]
        log2K = float(np.log2(K))
        trS, trE, PR = D[f"nat2800_{m}_trS_trE_PR"]
        trS_l, trE_l, PR_l = D[f"nat2800_{m}_trS_trE_PR_log1p"]
        snr = float(trS / trE)
        snr_l = float(trS_l / trE_l)
        med_v = float(D[f"nat2800_{m}_med_v1_v2"])
        lags = D[f"nat2800_{m}_lag_cov"]
        Ns_p = D[f"nat2800_{m}_Ns_primal"].astype(np.float64)

        # Continuous Gaussian-channel model capacity quantities (NOT finite-K MI!)
        IG_int = D[f"nat2800_{m}_I_G_int"]
        IG_CI = D[f"nat2800_{m}_I_G_CI"]
        I2_int = D[f"nat2800_{m}_I_2r_int"]
        I2_CI = D[f"nat2800_{m}_I_2r_CI"]
        null_2r = D[f"nat2800_{m}_I_G_null_2r"]
        Tr_i = D[f"nat2800_{m}_Tr_int"]
        Tr_c = D[f"nat2800_{m}_Tr_ci"]

        IG_int_l = D[f"nat2800_{m}_log1p_I_G_int"]
        IG_CI_l = D[f"nat2800_{m}_log1p_I_G_CI"]
        I2_int_l = D[f"nat2800_{m}_log1p_I_2r_int"]
        I2_CI_l = D[f"nat2800_{m}_log1p_I_2r_CI"]
        null_2r_l = D[f"nat2800_{m}_log1p_I_G_null_2r"]
        Tr_il = D[f"nat2800_{m}_log1p_Tr_int"]
        Tr_cl = D[f"nat2800_{m}_log1p_Tr_ci"]

        # Finite-K-respecting bounds (strictly <= log2 K!)
        I_gm_int = D[f"nat2800_{m}_I_GM_K_int"]
        I_gm_ci = D[f"nat2800_{m}_I_GM_K_CI"]
        I_gm_1s = D[f"nat2800_{m}_I_GM_1shot_int"]

        Ns_id = D[f"nat2800_{m}_Ns_id"].astype(np.float64)
        I_wh = D[f"nat2800_{m}_I_id_whiten"]
        I_iso = D[f"nat2800_{m}_I_id_iso"]
        acc_wh = D[f"nat2800_{m}_acc_whiten"]
        acc_iso = D[f"nat2800_{m}_acc_iso"]
        I_wh_l = D[f"nat2800_{m}_log1p_I_id_whiten"]
        I_iso_l = D[f"nat2800_{m}_log1p_I_id_iso"]
        acc_wh_l = D[f"nat2800_{m}_log1p_acc_whiten"]
        I_fano_wh = fano_lower_bound(acc_wh, K)
        I_fano_wh_l = fano_lower_bound(acc_wh_l, K)

        # Strict finite-K ceiling assertions on ALL finite-K bounds
        for arr_name, arr in [
            ("I_GM_K_int", I_gm_int), ("I_GM_K_CI", I_gm_ci), ("I_GM_1shot_int", I_gm_1s),
            ("I_id_whiten", I_wh), ("I_id_iso", I_iso), ("I_id_whiten_log1p", I_wh_l),
            ("I_fano_wh", I_fano_wh), ("I_fano_wh_l", I_fano_wh_l),
        ]:
            assert np.all((arr >= -1e-9) & (arr <= log2K + 1e-9)), f"{m} {arr_name} violated [0, log2 K]"
        assert np.all(I_gm_int <= IG_int + 1e-6) and np.all(I_gm_1s <= I_gm_int + 1e-6)
        assert np.all(I_fano_wh <= log2K + 1e-9)

        # Explicitly confirm that Gaussian-channel model capacity exceeds log2 K for N >= 160
        assert np.all(IG_int[Ns_p >= 160] > log2K), f"Expected I_Gauss(N>=160) > log2 K in {m}"

        # Drift & zero-kurtosis 2-repeat Bartlett null assertions
        assert lags[0] > 0.09 and np.max(np.abs(lags[1:])) < 0.015, f"Drift detected in {m}: {lags}"
        assert np.max(np.abs(null_2r)) < 1.0 and np.max(np.abs(null_2r_l)) < 1.0, f"2-rep null bias in {m}"
        assert IG_int[-1] > 50.0 and IG_CI[-1] > 55.0
        assert 0.88 < IG_int[-1] / IG_CI[-1] < 0.97 and 0.89 < I2_int[-1] / I2_CI[-1] < 0.98
        assert 0.83 < Tr_i[-1] / Tr_c[-1] < 0.92 and 0.74 < Tr_il[-1] / Tr_cl[-1] < 0.94

        # Power-law vs log fit on Gaussian-channel model capacity I_Gauss(N) (clearly labeled as model capacity!)
        mask = Ns_p >= 100
        p_int = np.polyfit(np.log(Ns_p[mask]), np.log(IG_int[mask]), 1)
        p_ci = np.polyfit(np.log(Ns_p[mask]), np.log(IG_CI[mask]), 1)
        r2_pl_int = r2_score(IG_int[mask], np.exp(np.polyval(p_int, np.log(Ns_p[mask]))))
        r2_lg_int = r2_score(IG_int[mask], np.polyval(np.polyfit(np.log(Ns_p[mask]), IG_int[mask], 1), np.log(Ns_p[mask])))
        p_int_l = np.polyfit(np.log(Ns_p[mask]), np.log(IG_int_l[mask]), 1)
        r2_pl_l = r2_score(IG_int_l[mask], np.exp(np.polyval(p_int_l, np.log(Ns_p[mask]))))
        r2_lg_l = r2_score(IG_int_l[mask], np.polyval(np.polyfit(np.log(Ns_p[mask]), IG_int_l[mask], 1), np.log(Ns_p[mask])))
        assert r2_pl_int > r2_lg_int and r2_pl_l > r2_lg_l

        # Strictly N-mode folded Pospisil-Pillow pool model (sum over k=1..N ONLY!)
        def pp_folded_ci(n_val):
            ni = int(round(n_val))
            tail_m = float(np.sum(w_pp[ni:]))
            lam_f = ni * snr * (w_pp[:ni] + tail_m / float(ni))
            return 0.5 / np.log(2.0) * float(np.sum(np.log1p(lam_f)))

        I_pp_CI = np.array([pp_folded_ci(n) for n in Ns_p])
        I_pp_10k = pp_folded_ci(M_pool)

        def pp_ratio(n_arr, eps_v):
            out_r = []
            for n_val, ci_v in zip(n_arr, I_pp_CI):
                ni = int(round(n_val))
                tail_m = float(np.sum(w_pp[ni:]))
                lam_f = ni * snr * (w_pp[:ni] + tail_m / float(ni))
                num_v = 0.5 / np.log(2.0) * float(np.sum(np.log1p(lam_f / (1.0 + eps_v * lam_f))))
                out_r.append(num_v / ci_v)
            return np.array(out_r)

        eps_fit = float(curve_fit(pp_ratio, Ns_p, IG_int / IG_CI, p0=[0.2], bounds=(0.0, 5.0))[0][0])
        max_rat_err = float(np.max(np.abs(pp_ratio(Ns_p, eps_fit) - IG_int / IG_CI)))
        asymp_R = (1.0 + eps_fit) ** (1.0 / 1.20) - eps_fit ** (1.0 / 1.20)
        assert max_rat_err < 0.025, f"Phase II ratio residual too large in {m}: {max_rat_err}"

        # Out-of-sample K-way identification decoder lower bound (explicitly describes the decoder bound ONLY!)
        m_pre = (Ns_id >= 40) & (Ns_id <= 1280)
        sl_wh = float(np.polyfit(np.log(Ns_id[m_pre]), np.log(I_wh[m_pre]), 1)[0])
        sl_wh_l = float(np.polyfit(np.log(Ns_id[m_pre]), np.log(I_wh_l[m_pre]), 1)[0])
        assert I_wh[-1] > I_iso[-1] + 0.7 and I_wh_l[-1] > I_iso_l[-1] + 0.5
        pct_gain = 100.0 * (I_wh[-1] - I_iso[-1]) / I_iso[-1]
        pct_gain_l = 100.0 * (I_wh_l[-1] - I_iso_l[-1]) / I_iso_l[-1]

        print(f"  {m} (K={K:4d}, log2K={log2K:.3f} bits, N={N:5d}, med_v1/v2={med_v:.2f}, SNR={snr:.4f}, PR_S={PR:5.1f}):")
        print(f"    [Gaussian-channel model capacity, NOT finite-K MI] N=20->800: "
              f"I_Gauss_int={IG_int[0]:.2f}->{IG_int[-1]:.2f} (slope={p_int[0]:.3f}, PL R2={r2_pl_int:.4f} > log {r2_lg_int:.4f}; >log2K for N>=160: {IG_int[3]:.2f} bits)")
        print(f"      I_Gauss_CI={IG_CI[0]:.2f}->{IG_CI[-1]:.2f} | int/CI 1r={IG_int[0]/IG_CI[0]:.3f}->{IG_int[-1]/IG_CI[-1]:.3f}, "
              f"2r={I2_int[-1]:.2f}/{I2_CI[-1]:.2f} (r2={I2_int[-1]/I2_CI[-1]:.3f}, max|n2|={np.max(np.abs(null_2r)):.2f}) | Tr_r={Tr_i[-1]/Tr_c[-1]:.3f}")
        print(f"      log1p model (N=800): int={IG_int_l[-1]:.2f}, CI={IG_CI_l[-1]:.2f} (r1={IG_int_l[-1]/IG_CI_l[-1]:.3f}, r2={I2_int_l[-1]/I2_CI_l[-1]:.3f}, "
              f"max|n2_l|={np.max(np.abs(null_2r_l)):.2f}, slope={p_int_l[0]:.3f}, PL R2={r2_pl_l:.4f} > log {r2_lg_l:.4f}, Tr_r={Tr_il[-1]/Tr_cl[-1]:.3f})")
        print(f"      Drift & N-mode PP_fold: lag0={lags[0]:.4f}, max|lag1..20|={np.max(np.abs(lags[1:])):.4f} | "
              f"PP_fold(800)={I_pp_CI[-1]:.2f}, PP_fold(10k)={I_pp_10k:.1f} | eps={eps_fit:.3f} (err={max_rat_err:.4f}, R_inf={asymp_R:.3f})")
        print(f"    [Finite-K bounds <= {log2K:.3f} bits] Matched finite-K GM I_GM(20,40,80,160,320,640,800)={[round(float(x),2) for x in I_gm_int]}")
        print(f"      Matched 1-shot GM I_GM_1shot(20..800)={[round(float(x),2) for x in I_gm_1s]} | Empirical I_wh(20..640)={[round(float(x),2) for x in I_wh[:6]]}")
        print(f"      Decoder LB (raw, Nmax): I_wh={I_wh[-1]:.3f} (acc={acc_wh[-1]*100:.1f}%, Fano>={I_fano_wh[-1]:.3f}), "
              f"I_iso={I_iso[-1]:.3f} (acc={acc_iso[-1]*100:.1f}%, gain={I_wh[-1]-I_iso[-1]:+.3f}, +{pct_gain:.1f}%), bound-only slope[40..1280]={sl_wh:.3f}")
        print(f"      Decoder LB (log1p, Nmax): I_wh={I_wh_l[-1]:.3f} (acc={acc_wh_l[-1]*100:.1f}%, Fano>={I_fano_wh_l[-1]:.3f}), "
              f"I_iso={I_iso_l[-1]:.3f} (gain={I_wh_l[-1]-I_iso_l[-1]:+.3f}, +{pct_gain_l:.1f}%), bound-only slope[40..1280]={sl_wh_l:.3f}")

    # =========================================================================
    # SECTION 2: THEOREM 2 — DISCRETE NATURALISTIC ENSEMBLE (K=32)
    # =========================================================================
    print("\n[SECTION 2] Theorem 2: Discrete naturalistic ensemble & shared variability")

    # 2.1 Non-asymptotic sandwich on correlated Gaussian K=32 mixture + sharp 1/8 exponent
    rng2 = np.random.default_rng(42)
    K_t, d_t = 32, 20
    M0 = rng2.normal(0.0, 1.0, size=(K_t, d_t))
    u = rng2.normal(0.0, 1.0, size=(d_t, 1))
    u /= np.linalg.norm(u)
    Sigma_t = np.eye(d_t) + 4.0 * (u @ u.T)
    Linv = np.linalg.inv(np.linalg.cholesky(Sigma_t))
    for sc in [0.5, 1.0, 1.5, 2.0]:
        Z = (Linv @ (sc * M0).T).T
        sqn = np.sum(Z * Z, axis=1)
        D2 = np.maximum(0.0, sqn[:, None] + sqn[None, :] - 2.0 * (Z @ Z.T))
        d2_min = float(np.min(D2[np.triu_indices(K_t, 1)]))
        lb = (4.0 / K_t) * float(norm.cdf(-np.sqrt(d2_min) / 2.0))
        ub_tight = float(np.mean([np.log2(1.0 + np.sum(np.exp(-np.delete(D2[s], s) / 8.0))) for s in range(K_t)]))
        ub_min = float(np.log2(1.0 + (K_t - 1) * np.exp(-d2_min / 8.0)))
        T_mc = 30000
        s_mc = rng2.integers(0, K_t, size=T_mc)
        z_mc = Z[s_mc] + rng2.normal(0.0, 1.0, size=(T_mc, d_t))
        ll = z_mc @ Z.T - 0.5 * sqn[None, :]
        H_mc = float(np.mean(logsumexp(ll, axis=1) - ll[np.arange(T_mc), s_mc]) / np.log(2.0))
        assert lb <= H_mc + 5e-4 and H_mc <= ub_tight + 5e-4 and ub_tight <= ub_min + 1e-9

    xs_gh, ws_gh = np.polynomial.hermite.hermgauss(80)
    z_gh = np.sqrt(2.0) * xs_gh
    w_gh = ws_gh / np.sqrt(np.pi)

    def h2_gauss(a_val):
        arg = -2.0 * a_val * (a_val + z_gh)
        val = np.where(arg > 30.0, arg, np.log1p(np.exp(np.minimum(arg, 30.0)))) / np.log(2.0)
        return float(np.sum(w_gh * val))

    for D_val in [1.0, 2.0, 4.0, 8.0, 12.0]:
        H2 = h2_gauss(D_val / 2.0)
        lb2 = 2.0 * float(norm.cdf(-D_val / 2.0))
        ub2 = float(np.log2(1.0 + np.exp(-D_val ** 2 / 8.0)))
        assert lb2 <= H2 + 1e-12 and H2 <= ub2 + 1e-12
    rate_12 = -np.log(h2_gauss(6.0)) / (12.0 ** 2)
    assert abs(rate_12 - 0.125) < 0.025
    print(f"  Correlated Gaussian sandwich (K=32 MC + exact binary) passed; -ln H_2(12)/12^2 = {rate_12:.4f} -> 0.1250")

    # 2.2 Multiplicative shared gain g ~ Gamma(nu, 1/nu) -> exact N^(-nu/2) Bayes decay + exact constant
    for nu_c in [0.5, 1.0, 1.5, 2.0, 3.0]:
        num_c, _ = quad(lambda u_v: (u_v ** (nu_c - 1.0)) * norm.cdf(-u_v / 2.0), 0.0, np.inf, limit=200)
        ex_c = (2.0 ** (1.5 * nu_c - 1.0)) / (nu_c * np.sqrt(np.pi)) * gamma_fn(0.5 * (nu_c + 1.0))
        assert abs(num_c - ex_c) / ex_c < 1e-10
    Ns_g = np.array([10.0, 40.0, 160.0, 640.0, 2560.0])
    for nu in [1.0, 1.5, 2.0]:
        Hg = np.array([
            quad(lambda u_v: gamma_dist.pdf(u_v / np.sqrt(n), a=nu, scale=1.0 / nu) / np.sqrt(n) * h2_gauss(u_v),
                 0.0, 30.0, limit=200)[0]
            for n in Ns_g
        ])
        sl_g = float(np.polyfit(np.log(Ns_g[-3:]), np.log(Hg[-3:]), 1)[0])
        assert abs(sl_g - (-nu / 2.0)) < 0.055, f"Gain decay mismatch for nu={nu}: {sl_g}"
        print(f"  Multiplicative gain Gamma(nu={nu:.1f}): H(S|R_N,g) slope={sl_g:.4f} (exact -nu/2={-nu/2.0:.4f}; closed-form const err < 1e-10)")

    # =========================================================================
    # SECTION 2B: EMPIRICAL natimg32 — GAUSSIAN BOUNDS VS DECODER RESIDUALS
    # =========================================================================
    print("\n[SECTION 2B] Empirical natimg32 (4 awake mouse V1 sessions): Theorem 2 Gaussian bounds vs decoder residuals")
    li_Ns = D["mp033_li_Ns"]
    li_mc = D["mp033_li_mc_mi"]
    li_mc_ex = D["mp033_li_mc_mi_extrap"]
    lam_min = float(D["mp033_li_lam_min"])
    lam_med = float(D["mp033_li_lam_med"])
    i_71 = float(li_mc[li_Ns == 71][0])
    i_513 = float(li_mc[li_Ns == 513][0])
    i_71_ex = float(li_mc_ex[li_Ns == 71][0])
    i_513_ex = float(li_mc_ex[li_Ns == 513][0])
    assert 2.25 < i_71 < 2.70 and 1.85 < i_71_ex < 2.65, f"Unexpected I(71): f1={i_71}, ex={i_71_ex}"
    assert abs(i_513 - 4.99) < 0.03 and abs(i_513_ex - 4.99) < 0.03, f"Expected ~4.99 bits at N=513, got {i_513}/{i_513_ex}"
    assert lam_min < 0.012 < lam_med
    print(f"  Li et al. (2610.22206) CI MC replication on MP033: I(71)={i_71:.3f} bits (1/f extrap {i_71_ex:.3f}), "
          f"I(513)={i_513:.3f} bits (extrap {i_513_ex:.3f}), Bhatt lam_min={lam_min:.5f}, lam_med={lam_med:.5f}")

    # MP033 finite-trial ridge-LDA decoder lower bounds & residuals (UPPER bounds on H(S|R_N) ONLY!)
    Ns_f = D["mp033_full_Ns"].astype(np.float64)
    mask_f = Ns_f >= 320
    print("  MP033 CV ridge-LDA decoder lower bounds I_dec(N) and residuals H_dec = 5 - I_dec >= H(S|R_N):")
    h_dec_2560 = {}
    for mode in ["binary_2sd", "zscore", "log1p", "log1p_l2"]:
        Ii = D[f"mp033_{mode}_I_int"]
        Is = D[f"mp033_{mode}_I_shf"]
        Id = D[f"mp033_{mode}_I_diag"]
        acc_i = D[f"mp033_{mode}_acc_int"]
        Hi = 5.0 - Ii
        Hs = 5.0 - Is
        assert np.all((Ii >= 0.0) & (Ii <= 5.0 + 1e-9)) and np.all((Is >= 0.0) & (Is <= 5.0 + 1e-9))
        assert Hs[-1] < 1e-3 and Hs[-3] < 1e-3, f"Shuffled decoder residual must saturate by N=2560 in {mode}"
        assert Hi[-1] > 0.010, f"Intact decoder residual positive in {mode}"
        pl = np.polyfit(np.log(Ns_f[mask_f]), np.log(Hi[mask_f]), 1)
        r2_pl = r2_score(np.log(Hi[mask_f]), np.polyval(pl, np.log(Ns_f[mask_f])))
        h_dec_2560[mode] = float(Hi[-3])
        print(f"    {mode:10s}: I_dec(Nmax)={Ii[-1]:.3f} (H_dec={Hi[-1]:.4f}, acc={acc_i[-1]*100:.1f}%) | "
              f"H_dec(2560)={Hi[-3]:.4f} vs shf={Hs[-3]:.4f} | I_diag(Nmax)={Id[-1]:.3f} | "
              f"decoder-residual slope={pl[0]:.3f} (log-R2={r2_pl:.4f})")
        print(f"      H_dec[320..11523]={[round(float(x), 4) for x in Hi[mask_f]]} | H_shf[320..2560]={[round(float(x), 4) for x in Hs[4:8]]}")

    assert D["mp033_log1p_l2_I_diag"][-1] > D["mp033_log1p_I_diag"][-1] + 0.15
    assert (5.0 - D["mp033_log1p_l2_I_int"][-1]) < 0.65 * (5.0 - D["mp033_log1p_I_int"][-1])

    # Explicit comparison on MP033: Theorem 2 Gaussian upper bound at N=2000 vs decoder residuals at N=2560!
    mp33_d2min = float(D["nat32_MP033_D2_min_int"][-1])
    mp33_h_thm2_min = float(D["nat32_MP033_H_thm2_min_int"][-1])
    mp33_h_thm2_pair = float(D["nat32_MP033_H_thm2_pair_int"][-1])
    mp33_h_thm2_lb = float(D["nat32_MP033_H_thm2_lb_int"][-1])
    min_dec_2560 = min(h_dec_2560.values())
    max_dec_2560 = max(h_dec_2560.values())
    mp33_h_at_mean = float(np.log2(1.0 + 31.0 * np.exp(-mp33_d2min / 8.0)))
    assert mp33_h_thm2_min < min_dec_2560, "MP033 Theorem 2 Gaussian UB at N=2000 must lie strictly below decoder residuals at N=2560"
    print(f"  [Request 2 check, MP033]: Gaussian Thm 2 UB at N=2000 (mean D2_min={mp33_d2min:.2f}) gives subset-avg H_Gauss <= {mp33_h_thm2_min:.4f} bits "
          f"(at mean D2_min: {mp33_h_at_mean:.4f}; tight pair UB={mp33_h_thm2_pair:.5f}, LB={mp33_h_thm2_lb:.2e}) << ridge-LDA H_dec(2560) in [{min_dec_2560:.4f}, {max_dec_2560:.4f}] bits "
          f"({min_dec_2560/mp33_h_thm2_min:.1f}x-{max_dec_2560/mp33_h_thm2_min:.1f}x larger) -> decoder residuals do NOT refute exponential saturation!")

    # All 4 natimg32 mice: Wishart D2, Theorem 2 Gaussian bounds, TILC vs power-law, geometry, binary_2sd decoder residuals
    Ns_w = D["natimg32_wishart_Ns"].astype(np.float64)
    print("  All 4 natimg32 mice (Wishart D2 N=40..2000, Theorem 2 Gaussian bounds at N=2000, geometry, binary_2sd H_dec):")
    for m in ["MP019", "MP031", "MP032", "MP033"]:
        T_tot, Nz, Nb = [int(v) for v in D[f"nat32_{m}_T_N"]]
        di = D[f"nat32_{m}_D2_mean_int"]
        ds = D[f"nat32_{m}_D2_mean_shf"]
        dmin_i = float(D[f"nat32_{m}_D2_min_int"][-1])
        dmin_s = float(D[f"nat32_{m}_D2_min_shf"][-1])
        hmin_i = float(D[f"nat32_{m}_H_thm2_min_int"][-1])
        hpair_i = float(D[f"nat32_{m}_H_thm2_pair_int"][-1])
        hlb_i = float(D[f"nat32_{m}_H_thm2_lb_int"][-1])
        hmin_s = float(D[f"nat32_{m}_H_thm2_min_shf"][-1])
        ev = D[f"nat32_{m}_noise_ev2000"].astype(np.float64)
        sv = D[f"nat32_{m}_sig_on_noise2000"].astype(np.float64)
        bi = D[f"nat32_{m}_bin_chk_I_int"]
        bs = D[f"nat32_{m}_bin_chk_I_shf"]
        pt, _ = curve_fit(tilc_fn, Ns_w, di, p0=[0.2, 300.0], bounds=(0.0, 1e6))
        pp, _ = curve_fit(plaw_fn, Ns_w, di, p0=[0.5, 0.7], bounds=(0.0, [1e4, 2.0]))
        r2_t = r2_score(di, tilc_fn(Ns_w, *pt))
        r2_p = r2_score(di, plaw_fn(Ns_w, *pp))
        r2_shf = r2_score(ds, np.polyval(np.polyfit(Ns_w, ds, 1), Ns_w))
        top10_n = float(np.sum(ev[:200]) / np.sum(np.maximum(ev, 0.0)))
        top10_s = float(np.sum(sv[:200]) / np.sum(sv))
        top50_s = float(np.sum(sv[:50]) / np.sum(sv))
        H_bin_int = 5.0 - float(bi[-1])
        H_bin_shf = 5.0 - float(bs[-1])
        assert r2_shf > 0.997
        assert r2_t > 0.997 and r2_t > r2_p, f"TILC must beat power law on {m}"
        assert 0.25 < di[-1] / ds[-1] < 0.72
        assert top10_s > 0.78
        assert H_bin_int > 0.04 and H_bin_shf < 1e-3
        print(f"    {m} (T={T_tot}, N={Nb}): D2_mean(2000)={di[-1]:6.2f} vs shf={ds[-1]:6.2f} (rat={di[-1]/ds[-1]:.3f}) | "
              f"TILC D_inf={pt[1]:5.1f} (R2={r2_t:.5f} > PL {r2_p:.5f}, k={pp[1]:.3f})")
        print(f"      D2_min(2000)={dmin_i:5.2f} (shf {dmin_s:6.2f}) -> Thm2 H_Gauss in [{hlb_i:.2e}, pair={hpair_i:.5f}, min={hmin_i:.4f}] (shf min={hmin_s:.4f}) | "
              f"top10%N={top10_n:.3f}, top10%S={top10_s:.3f}, top50S={top50_s:.3f} | bin H_dec(Nmax)={H_bin_int:.4f} (shf {H_bin_shf:.4f})")

    # =========================================================================
    # SECTION 3: THEOREM 3 — FINE RESPONSE TIMING & COLORED SHARED VARIABILITY
    # =========================================================================
    print("\n[SECTION 3] Theorem 3: Fine response timing & colored spatiotemporal noise")

    # 3.1 Analytical checks: Schur-complement non-stationary coupling + Woodbury-Schur cross-freq ceiling lift
    eps0, eps1 = 0.20, 0.05
    D_inf_count = 1.0 / eps0
    D_inf_joint = 1.0 / eps0 + 1.0 / eps1
    N_chk = 10000
    d2_0 = N_chk / (1.0 + eps0 * N_chk)
    d2_1 = N_chk / (1.0 + eps1 * N_chk)
    assert abs(d2_0 - D_inf_count) < 1e-2 and abs((d2_0 + d2_1) - D_inf_joint) < 5e-2
    assert D_inf_joint > D_inf_count

    C00 = np.array([[2.0, 0.4], [0.4, 2.0]])
    C11 = np.array([[1.5, 0.1], [0.1, 1.5]])
    C01 = np.array([[0.3, 0.05], [0.05, 0.2]])
    C_blk = np.block([[C00, C01], [C01.T, C11]])
    v0 = np.array([1.0, -0.5])
    v1 = np.array([0.8, 0.4])
    v_full = np.concatenate([v0, v1])
    d2_full = float(v_full @ np.linalg.solve(C_blk, v_full))
    S_schur = C11 - C01.T @ np.linalg.solve(C00, C01)
    v1_eff = v1 - C01.T @ np.linalg.solve(C00, v0)
    d2_schur = float(v0 @ np.linalg.solve(C00, v0) + v1_eff @ np.linalg.solve(S_schur, v1_eff))
    assert abs(d2_full - d2_schur) < 1e-12

    E_corr = np.array([[0.20, 0.06, 0.02], [0.06, 0.08, 0.01], [0.02, 0.01, 0.05]])
    ones3 = np.ones(3)
    D_wood = float(ones3 @ np.linalg.solve(E_corr, ones3))
    E00 = E_corr[0, 0]
    E01 = E_corr[0, 1:]
    E11 = E_corr[1:, 1:]
    SE = E11 - np.outer(E01, E01) / E00
    dv = np.ones(2) - E01 / E00
    D_wood_schur = 1.0 / E00 + float(dv @ np.linalg.solve(SE, dv))
    J0 = np.diag([1e5, 1e5, 1e5])
    D_static = float(ones3 @ np.linalg.solve(np.linalg.inv(J0) + 0.20 * np.outer(ones3, ones3), ones3))
    assert abs(D_wood - D_wood_schur) < 1e-12 and D_wood > 1.0 / E00 and abs(D_static - 5.0) < 1e-3
    print(f"  Analytical checks: Schur err={abs(d2_full-d2_schur):.2e}, diag lift {D_inf_count:.1f}->{D_inf_joint:.1f} | "
          f"Woodbury-Schur cross-freq {1/E00:.1f}->{D_wood:.4f} (err={abs(D_wood-D_wood_schur):.1e}; static rank-1={D_static:.4f})")

    # 3.2 Anesthetized macaque V1 (CRCNS pvc-8, 10 sessions, 1-ms rasters, K=270 natural images)
    print("\n[SECTION 3B] Anesthetized macaque V1 (CRCNS pvc-8, 10 sessions, K=270, 1-ms spikes)")
    freqs_pvc = D["pvc8_s1_freqs"]
    rhos_pvc = np.array([D[f"pvc8_s{s}_rho_sh"] for s in range(1, 11)])
    pspi_pvc = np.array([D[f"pvc8_s{s}_Psum_Pind"] for s in range(1, 11)])
    dmi_pvc = np.array([D[f"pvc8_s{s}_d2_mode_int"] for s in range(1, 11)])
    dms_pvc = np.array([D[f"pvc8_s{s}_d2_mode_shf"] for s in range(1, 11)])
    dji_pvc = np.array([D[f"pvc8_s{s}_d2_joint_int"] for s in range(1, 11)])
    djs_pvc = np.array([D[f"pvc8_s{s}_d2_joint_shf"] for s in range(1, 11)])
    Ns_pvc = np.array([int(D[f"pvc8_s{s}_N"]) for s in range(1, 11)])

    mask_f = freqs_pvc <= 50.0
    med_rho = np.median(rhos_pvc[:, mask_f], axis=0)
    popt_lor, _ = curve_fit(lambda f, r0, tau: r0 / (1.0 + (2.0 * np.pi * f * tau) ** 2),
                            freqs_pvc[mask_f], med_rho, p0=[0.1, 0.03], bounds=(0.0, 1.0))
    r2_lor = r2_score(med_rho, popt_lor[0] / (1.0 + (2.0 * np.pi * freqs_pvc[mask_f] * popt_lor[1]) ** 2))
    assert r2_lor > 0.995, f"PVC-8 Lorentzian R2 too low: {r2_lor}"
    assert med_rho[0] / med_rho[8] > 50.0, "PVC-8 shared corr must drop >50x from 0 to 50 Hz"

    med_mode_rat = np.median(dmi_pvc / dms_pvc, axis=0)
    assert med_mode_rat[0] < 0.78 and med_mode_rat[5] > 0.88 and med_mode_rat[8] > 0.93 and med_mode_rat[11] > 0.96

    gains_8_i = dji_pvc[:, 3] / dji_pvc[:, 0]
    gains_16_i = dji_pvc[:, 4] / dji_pvc[:, 0]
    gains_16_s = djs_pvc[:, 4] / djs_pvc[:, 0]
    assert np.median(gains_8_i) > 1.55 and np.min(gains_8_i) > 1.40
    assert np.max(gains_16_i) > 1.90
    for s_idx in [7, 8, 9]:
        r_b1 = dji_pvc[s_idx, 0] / djs_pvc[s_idx, 0]
        r_b16 = dji_pvc[s_idx, 4] / djs_pvc[s_idx, 4]
        assert r_b16 > r_b1, f"Largest PVC-8 session {s_idx+1} should show rising int/shf"

    print(f"  Lorentzian median rho_sh(f) [0..50 Hz]: rho0={popt_lor[0]:.4f}, tau_noise={popt_lor[1]*1000:.1f} ms "
          f"(fc={1/(2*np.pi*popt_lor[1]):.1f} Hz), R2={r2_lor:.4f}")
    print(f"  Median rho_sh: 0 Hz={med_rho[0]:.4f} (Psum/Pind={np.median(pspi_pvc[:,0]):.2f}), "
          f"12.5 Hz={med_rho[2]:.4f}, 25 Hz={med_rho[4]:.4f}, 50 Hz={med_rho[8]:.4f} ({med_rho[0]/med_rho[8]:.1f}x drop)")
    print(f"  Per-DCT-mode median int/shf: m0(0Hz)={med_mode_rat[0]:.3f}, m2(6.25Hz)={med_mode_rat[2]:.3f}, "
          f"m4(12.5Hz)={med_mode_rat[4]:.3f}, m5(15.6Hz)={med_mode_rat[5]:.3f}, m8(25Hz)={med_mode_rat[8]:.3f}, m11(34.4Hz)={med_mode_rat[11]:.3f}")
    print(f"  Joint timing gain across 10 sessions: B=8 (20ms) med={np.median(gains_8_i):.3f}x (range {np.min(gains_8_i):.2f}-{np.max(gains_8_i):.2f}x), "
          f"B=16 (10ms) med={np.median(gains_16_i):.3f}x (range {np.min(gains_16_i):.2f}-{np.max(gains_16_i):.2f}x; shf med={np.median(gains_16_s):.3f}x)")
    for s_idx in [7, 8, 9]:
        print(f"    Large session s{s_idx+1} (N={Ns_pvc[s_idx]}): D2_int(B1->B16)={dji_pvc[s_idx,0]:.2f}->{dji_pvc[s_idx,4]:.2f} "
              f"({gains_16_i[s_idx]:.2f}x), int/shf={dji_pvc[s_idx,0]/djs_pvc[s_idx,0]:.3f}->{dji_pvc[s_idx,4]/djs_pvc[s_idx,4]:.3f}")

    # 3.3 Awake macaque V1 (Festa 2021, cadetv1p292 & p293, sub-ms spikes, K=60 views)
    print("\n[SECTION 3C] Awake macaque V1 (Festa 2021, N=202-203, K=60, sub-ms spikes)")
    B_aw = D["awake_B_list"]
    for name in ["p292", "p293"]:
        N_a, K_a, R_a = [int(v) for v in D[f"awake_{name}_N_K_R"]]
        fr = D[f"awake_{name}_freqs"]
        rh = D[f"awake_{name}_rho_sh"]
        pp_a = D[f"awake_{name}_Psum_Pind"]
        Ns_a = D[f"awake_{name}_sweep_Ns"].astype(np.float64)
        Di = D[f"awake_{name}_sweep_D2_int"]
        Ds = D[f"awake_{name}_sweep_D2_shf"]
        Mi = D[f"awake_{name}_sweep_MI_int"]
        Ms = D[f"awake_{name}_sweep_MI_shf"]

        p_aw, _ = curve_fit(lambda f, r0, tau, rinf: r0 / (1.0 + (2.0 * np.pi * f * tau) ** 2) + rinf,
                            fr, rh, p0=[0.04, 0.015, 0.02], bounds=(0.0, 1.0))
        r2_aw = r2_score(rh, p_aw[0] / (1.0 + (2.0 * np.pi * fr * p_aw[1]) ** 2) + p_aw[2])
        assert r2_aw > 0.95 and p_aw[2] > 0.015

        g_int = float(Di[-1, -1] / Di[-1, 0])
        g_shf = float(Ds[-1, -1] / Ds[-1, 0])
        rat_1 = float(Di[-1, 0] / Ds[-1, 0])
        rat_12 = float(Di[-1, -1] / Ds[-1, -1])
        assert g_int > g_shf + 0.12, f"Intact timing gain must exceed shuffled in awake {name}"
        assert rat_1 < 0.34 and rat_12 > rat_1 + 0.03

        dinfs, r2s_tilc = [], []
        for ib in range(len(B_aw)):
            pt_a, _ = curve_fit(tilc_fn, Ns_a, Di[:, ib], p0=[0.5, 80.0], bounds=(0.0, 1e5))
            dinfs.append(float(pt_a[1]))
            r2s_tilc.append(r2_score(Di[:, ib], tilc_fn(Ns_a, *pt_a)))
        assert min(r2s_tilc) > 0.97
        assert dinfs[-1] / dinfs[0] > 1.75, f"Fine timing must lift TILC ceiling substantially in {name}"
        gap_b1 = float(Mi[-1, 0] - Ms[-1, 0])
        gap_b4 = float(Mi[-1, 2] - Ms[-1, 2])
        gap_b8 = float(Mi[-1, 3] - Ms[-1, 3])
        assert gap_b1 < -0.75 and abs(gap_b4) < abs(gap_b1) and abs(gap_b8) < abs(gap_b1)

        print(f"  {name} (N={N_a}, K={K_a}, R={R_a}, log2 K={np.log2(K_a):.3f}):")
        print(f"    Noise spectrum: rho_slow={p_aw[0]:.4f}, tau_noise={p_aw[1]*1000:.1f} ms (fc={1/(2*np.pi*p_aw[1]):.1f} Hz), "
              f"rho_fast_floor={p_aw[2]:.4f} (Psum/Pind 0->100Hz: {pp_a[0]:.2f}->{pp_a[-1]:.2f}), R2={r2_aw:.4f}")
        print(f"    Full-N D2 (B=1->12): int={Di[-1,0]:.2f}->{Di[-1,-1]:.2f} ({g_int:.3f}x) > shf={Ds[-1,0]:.2f}->{Ds[-1,-1]:.2f} ({g_shf:.3f}x), "
              f"int/shf={rat_1:.3f}->{rat_12:.3f} (+{(rat_12/rat_1-1)*100:.1f}% recovery)")
        print(f"    TILC D_inf(B=1,2,4,8,12) = {[round(x, 1) for x in dinfs]} (R2={min(r2s_tilc):.4f}..{max(r2s_tilc):.4f}, "
              f"lift={dinfs[-1]/dinfs[0]:.2f}x)")
        print(f"    OOF CV-LDA MI (N={N_a}): B=1 int={Mi[-1,0]:.3f} vs shf={Ms[-1,0]:.3f} (gap={gap_b1:+.3f} bits); "
              f"gap shrinks to {gap_b4:+.3f} (B=4), {gap_b8:+.3f} (B=8)")

    print("\n" + "=" * 80)
    print(f"ALL ASSERTIONS PASSED SUCCESSFULLY in {time.time() - t0:.2f}s (exit 0)")
    print("=" * 80)


if __name__ == "__main__":
    main()
