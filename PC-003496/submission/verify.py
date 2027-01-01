#!/usr/bin/env python3
"""
Verification script for PC-003496 (Revised):
Latent information and Zipf scaling under spatial subsampling.

Dependencies: Python 3 stdlib, numpy, scipy only (no network).
Reproduces all numerical tables, exact identities, rigorous lower/upper bounds,
and scaling assertions reported in SOLUTION.md and CHANGES.md.
"""

import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import time
import numpy as np
from scipy import integrate, linalg, sparse, special
from scipy.sparse.linalg import cg, LinearOperator, splu


# ==============================================================================
# Core utilities
# ==============================================================================

def sigmoid(x):
    return np.where(x >= 0.0, 1.0 / (1.0 + np.exp(-x)), np.exp(x) / (1.0 + np.exp(x)))


def softplus(x):
    return np.where(x >= 0.0, x + np.log1p(np.exp(-x)), np.log1p(np.exp(x)))


def laplacian_eigs(L):
    k = np.arange(L)
    lam1d = 4.0 * np.sin(np.pi * k / L) ** 2
    lam2d = lam1d[:, None] + lam1d[None, :]
    v_q = 1.0 / (lam2d + 1.0 / (L * L))
    return lam2d, v_q


def green_function_2d(L):
    _, v_q = laplacian_eigs(L)
    return np.fft.ifft2(v_q).real


def single_site_stats(sigma2):
    """Exact bar_w = E[p'(Z)] and h_L = E[h2(p(Z))] (nats) for Z ~ N(0, sigma2)."""
    s = np.sqrt(sigma2)
    xs, ws = np.polynomial.hermite.hermgauss(120)
    z = np.sqrt(2.0) * s * xs
    az = np.abs(z)
    pprime = np.exp(-az) / (1.0 + np.exp(-az)) ** 2
    bar_w = float(np.sum(ws * pprime) / np.sqrt(np.pi))
    h2 = np.log1p(np.exp(-az)) + az * np.exp(-az) / (1.0 + np.exp(-az))
    h_nat = float(np.sum(ws * h2) / np.sqrt(np.pi))
    return bar_w, h_nat


def build_neg_laplacian_2d(L):
    N = L * L
    idx = np.arange(N).reshape(L, L)
    rows = [idx.ravel()]
    cols = [idx.ravel()]
    vals = [np.full(N, 4.0 + 1.0 / N)]
    for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nbr = np.roll(np.roll(idx, -dx, axis=0), -dy, axis=1)
        rows.append(idx.ravel())
        cols.append(nbr.ravel())
        vals.append(np.full(N, -1.0))
    return sparse.csr_matrix(
        (np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
        shape=(N, N),
    )


def get_Sigma_S(G, L, coords):
    dx = (coords[:, 0][:, None] - coords[:, 0][None, :]) % L
    dy = (coords[:, 1][:, None] - coords[:, 1][None, :]) % L
    return G[dx, dy]


def newton_map(Q_S, sigma, max_iter=25, tol=1e-11):
    K = len(sigma)
    phi = np.zeros(K)
    for _ in range(max_iter):
        p = sigmoid(phi)
        w = p * (1.0 - p)
        g = -Q_S @ phi + (sigma - p)
        H = Q_S + np.diag(w)
        step = linalg.solve(H, g, assume_a="pos")
        phi += step
        if np.max(np.abs(step)) < tol:
            break
    p = sigmoid(phi)
    w = p * (1.0 - p)
    H = Q_S + np.diag(w)
    return phi, H


def posterior_is(Q_S, logdet_Q, sigma, rng, n_is=800, need_cov=False):
    """Laplace-preconditioned Importance Sampling for log P(sigma) and Cov(phi_S | sigma)."""
    K = len(sigma)
    phi_hat, H = newton_map(Q_S, sigma)
    L_H = linalg.cholesky(H, lower=True)
    logdet_L = float(np.sum(np.log(np.diag(L_H))))
    log_p_lap = (
        0.5 * logdet_Q
        - logdet_L
        - 0.5 * float(phi_hat @ (Q_S @ phi_hat))
        + float(phi_hat @ sigma)
        - float(np.sum(softplus(phi_hat)))
    )
    if n_is <= 0:
        return log_p_lap, log_p_lap, 0.0, None
    s_prop = 1.05
    Z = rng.standard_normal((n_is, K))
    D = linalg.solve_triangular(L_H.T, (s_prop * Z).T, lower=False).T
    phis = phi_hat[None, :] + D
    Qphis = phis @ Q_S
    log_target = (
        -0.5 * np.sum(phis * Qphis, axis=1)
        + phis @ sigma
        - np.sum(softplus(phis), axis=1)
    )
    log_prop = logdet_L - K * np.log(s_prop) - 0.5 * np.sum(Z * Z, axis=1)
    log_w = log_target - log_prop
    m = float(np.max(log_w))
    w = np.exp(log_w - m)
    w_sum = float(np.sum(w))
    w_norm = w / w_sum
    ess = 1.0 / float(np.sum(w_norm * w_norm))
    log_p_is = 0.5 * logdet_Q + m + float(np.log(w_sum / n_is))
    if not need_cov:
        return log_p_is, log_p_lap, ess, None
    mean_phi = w_norm @ phis
    diff = phis - mean_phi[None, :]
    cov_phi = (diff.T * w_norm[None, :]) @ diff
    return log_p_is, log_p_lap, ess, cov_phi


def build_cov_sigma_lookup(G0, n_grid=400):
    xs, ws = np.polynomial.hermite.hermgauss(60)
    w_norm = ws / np.sqrt(np.pi)
    z = np.sqrt(2.0) * xs
    s0 = np.sqrt(G0)
    z0 = s0 * z
    p_z0 = sigmoid(z0)
    rho_grid = np.linspace(0.0, 1.0, n_grid)
    cov_grid = np.zeros_like(rho_grid)
    for i, r in enumerate(rho_grid):
        if r >= 1.0 - 1e-12:
            cov_grid[i] = float(np.sum(w_norm * p_z0 * p_z0)) - 0.25
        else:
            sd = s0 * np.sqrt(1.0 - r * r)
            arg = r * z0[:, None] + sd * z[None, :]
            cov_grid[i] = float(np.sum(w_norm * p_z0 * (sigmoid(arg) @ w_norm))) - 0.25
    return rho_grid, cov_grid


def real_fourier_modes_on_S(L, coords, lam_cutoff=None):
    N = L * L
    lam2d, v_q_2d = laplacian_eigs(L)
    q_prec = lam2d + 1.0 / N
    x, y = coords[:, 0], coords[:, 1]
    cols, vs = [], []
    visited = np.zeros((L, L), dtype=bool)
    for n1 in range(L):
        for n2 in range(L):
            if visited[n1, n2]:
                continue
            m1, m2 = (-n1) % L, (-n2) % L
            visited[n1, n2] = True
            visited[m1, m2] = True
            if lam_cutoff is not None and q_prec[n1, n2] > lam_cutoff:
                continue
            vq = float(v_q_2d[n1, n2])
            phase = 2.0 * np.pi * (n1 * x + n2 * y) / L
            if (n1, n2) == (m1, m2):
                cols.append(np.cos(phase) / L)
                vs.append(vq)
            else:
                cols.append(np.sqrt(2.0) * np.cos(phase) / L)
                vs.append(vq)
                cols.append(np.sqrt(2.0) * np.sin(phase) / L)
                vs.append(vq)
    return np.column_stack(cols), np.array(vs)


def quantile_rank_profile(Es, B=12, q_lo=0.03, q_hi=0.97):
    """Estimate cumulative log-rank log r(E) and Zipf slope dE/d(log r) from energy samples."""
    qs = np.linspace(q_lo, q_hi, B + 1)
    edges = np.quantile(Es, qs)
    p_bin = qs[1] - qs[0]
    widths = np.maximum(edges[1:] - edges[:-1], 1e-6)
    e0 = float(np.min(Es))
    w0 = max(edges[0] - e0, 1e-6)
    log_r0 = edges[0] + np.log(q_lo / w0) + np.log(-np.expm1(-w0))
    log_dr = edges[1:] + np.log(p_bin / widths) + np.log(-np.expm1(-widths))
    log_r = np.zeros(B)
    cur = log_r0
    for j in range(B):
        cur = np.logaddexp(cur, log_dr[j])
        log_r[j] = cur
    slope = float(np.polyfit(log_r[1:-1], edges[2:-1], 1)[0])
    span_logr = float(log_r[-2] - log_r[1])
    return slope, span_logr, log_r, edges


# ==============================================================================
# BLOCK 1: Green's function, single-site stats, universal constants
# ==============================================================================

def block1_foundations():
    print("\n" + "=" * 78)
    print("BLOCK 1: Lattice Green's Function, Single-Site Stats & Universal Constants")
    print("=" * 78)
    c_gff_vals = []
    for L in [8, 16, 32, 64, 128, 256, 512, 1024]:
        G = green_function_2d(L)
        G0 = float(G[0, 0])
        G1 = float(G[0, 1])
        Ganti = float(G[L // 2, L // 2])
        c_gff = G0 - 1.0 - np.log(L) / (2.0 * np.pi)
        c_gff_vals.append(c_gff)
        bw, hn = single_site_stats(G0)
        print(
            f"L={L:4d} N={L*L:7d} | G0={G0:.6f} c_GFF={c_gff:.6f} "
            f"G0-G1={G0-G1:.6f} G_anti={Ganti:.6f} | bar_w={bw:.6f} h_L={hn:.6f}"
        )
    assert abs(c_gff_vals[-1] - 0.044973) < 1e-5
    assert abs((green_function_2d(512)[0, 0] - green_function_2d(512)[0, 1]) - 0.25) < 1e-5

    # Exact infinite-lattice 2D GFF half-plane conditional variance via Helson-Lowdenslager / Szego:
    # v_hp = exp(-4*G/pi), where G is Catalan's constant, confirmed by finite-patch convergence.
    # Catalan's constant G = int_0^1 arctan(x)/x dx via Gauss-Legendre on [0,1] (machine precision, no warning)
    gl_x, gl_w = np.polynomial.legendre.leggauss(64)
    t_gl = 0.5 * (gl_x + 1.0)
    G_catalan = float(0.5 * np.sum(gl_w * np.arctan(t_gl) / t_gl))
    v_hp = float(np.exp(-4.0 * G_catalan / np.pi))

    G128 = green_function_2d(128)
    v_patches = {}
    for m_patch in [17, 25]:
        bx, by = np.meshgrid(np.arange(m_patch), np.arange(m_patch), indexing="ij")
        cm = np.column_stack([bx.ravel(), by.ravel()])
        Sm = get_Sigma_S(G128, 128, cm)
        ctr = (m_patch * m_patch) // 2
        past = np.arange(ctr)
        v_patches[m_patch] = float(
            Sm[ctr, ctr] - Sm[ctr, past] @ linalg.solve(Sm[np.ix_(past, past)], Sm[past, ctr], assume_a="pos")
        )

    def lower_bound_const(v_cond):
        xs, ws = np.polynomial.hermite.hermgauss(60)
        w_n = ws / np.sqrt(np.pi)
        z = np.sqrt(2.0 * v_cond) * xs
        us = np.linspace(-15.0, 15.0, 3001)
        du = us[1] - us[0]
        arg = us[:, None] + z[None, :]
        p_bar = np.clip(sigmoid(arg) @ w_n, 1e-15, 1.0 - 1e-15)
        az = np.abs(arg)
        Eh2 = (np.log1p(np.exp(-az)) + az * np.exp(-az) / (1.0 + np.exp(-az))) @ w_n
        h2_bar = -p_bar * np.log(p_bar) - (1.0 - p_bar) * np.log(1.0 - p_bar)
        return float(np.sum(h2_bar - Eh2) * du)

    C_quarter = lower_bound_const(0.25)
    C_hp = lower_bound_const(v_hp)
    print(
        f"\nHalf-plane conditional variance: exact Szego v_hp = exp(-4G/pi) = {v_hp:.6f} "
        f"(patches L=128: 17x17={v_patches[17]:.6f}, 25x25={v_patches[25]:.6f}; > 1/4 exact)"
    )
    print(f"Lower-bound integrals: C(1/4) = {C_quarter:.6f}, C(v_hp) = {C_hp:.6f}, pi^2/3 = {np.pi**2/3:.6f}")
    assert abs(v_hp - 0.311535) < 1e-5 and v_patches[25] > v_hp and v_patches[25] < v_patches[17]
    assert 0.151 < C_hp < 0.153

    # Universal functions f_uni(alpha), rigorous Fourier-linear constant c_FL(alpha),
    # quenched probit tilde_kappa(alpha), annealed probit kappa(alpha), and identity I_Phi
    def g_probit(u):
        lv = -u * u - np.log(2.0 * np.pi) - special.log_ndtr(u) - special.log_ndtr(-u)
        return np.exp(lv)

    def f_uni_quad(alpha):
        if alpha <= 0.0:
            return float(np.log(2.0))
        s = np.sqrt(alpha / (1.0 - alpha))
        def f(z):
            u = s * z
            lp, lq = special.log_ndtr(u), special.log_ndtr(-u)
            return -(np.exp(lp) * lp + np.exp(lq) * lq) * np.exp(-0.5 * z * z) / np.sqrt(2.0 * np.pi)
        return float(integrate.quad(f, -12.0, 12.0, epsabs=1e-12, epsrel=1e-12)[0])

    def kappa_annealed(alpha):
        if alpha <= 0.0:
            return float(2.0 / np.pi)
        s = np.sqrt(alpha / (1.0 - alpha))
        lim = 12.0 / max(1.0, s / 2.0)
        return float(integrate.quad(
            lambda z: g_probit(s * z) * np.exp(-0.5 * z * z) / np.sqrt(2.0 * np.pi),
            -lim, lim, epsabs=1e-12, epsrel=1e-12
        )[0])

    # Fast Gauss-Hermite for quenched probit tilde_kappa(alpha)
    xs_gh, ws_gh = np.polynomial.hermite.hermgauss(160)
    z_gh = np.sqrt(2.0) * xs_gh
    w_gh = ws_gh / np.sqrt(np.pi)

    def tilde_kappa_quenched(alpha):
        if alpha <= 0.0:
            return float(2.0 / np.pi)
        s = np.sqrt(alpha / (1.0 - alpha))
        g_vals = g_probit(s * z_gh)
        lo, hi = 1e-15, 2.0 / np.pi
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if float(np.sum(w_gh * (g_vals / (mid + g_vals)))) > 0.5:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    I_Phi_ent = float(integrate.quad(
        lambda u: -(np.exp(special.log_ndtr(u)) * special.log_ndtr(u)
                    + np.exp(special.log_ndtr(-u)) * special.log_ndtr(-u)),
        -15.0, 15.0, epsabs=1e-12, epsrel=1e-12
    )[0])
    I_Phi_fish = float(integrate.quad(g_probit, -15.0, 15.0, epsabs=1e-12, epsrel=1e-12)[0])
    print(f"\nUniversal constant I_Phi: entropy={I_Phi_ent:.10f}, Fisher={I_Phi_fish:.10f}")
    assert abs(I_Phi_ent - I_Phi_fish) < 1e-10
    assert abs(f_uni_quad(0.5) - 0.5) < 1e-10

    print("\nUniversal uniform-sampling constants across alpha (multiplying K / ln(N/K) for M_1/2):")
    for a in [0.0, 0.25, 0.5, 0.75, 0.85, 0.866, 0.90, 0.95]:
        fu = f_uni_quad(a)
        ka = kappa_annealed(a)
        tk = tilde_kappa_quenched(a)
        c_fl = max(0.0, (2.0 / np.pi) * (2.0 - 1.0 / np.sqrt(1.0 - a * a)) * (1.0 - a))
        print(
            f"  alpha={a:.3f}: f_uni={fu:.6f} nats | "
            f"c_FL(rigorous lin)={c_fl:.6f} | tilde_kappa(quenched)={tk:.6f} | kappa(annealed)={ka:.6f}"
        )
        assert tk <= ka + 1e-10
        assert c_fl <= tk + 1e-10


# ==============================================================================
# BLOCK 2: Part (a) -- Mutual information I(phi; sigma_S) & bulk integral C(K)
# ==============================================================================

def block2_mutual_information():
    print("\n" + "=" * 78)
    print("BLOCK 2: Part (a) -- Learned Information I(phi; sigma_S): Contiguous vs Uniform")
    print("=" * 78)
    rng = np.random.default_rng(202601)
    configs = [(32, 4), (32, 8), (64, 4), (64, 8), (64, 12), (256, 4), (256, 8), (256, 12)]
    ratio_k64 = {}
    for L, ell in configs:
        K = ell * ell
        N = L * L
        G = green_function_2d(L)
        G0 = float(G[0, 0])
        bar_w, _ = single_site_stats(G0)
        bx, by = np.meshgrid(np.arange(ell), np.arange(ell), indexing="ij")
        coords_blk = np.column_stack([bx.ravel(), by.ravel()])
        idx_uni = rng.choice(N, size=K, replace=False)
        coords_uni = np.column_stack([idx_uni // L, idx_uni % L])

        n_samp = 300 if K <= 64 else 160
        n_is = 600
        I_pair = {}
        for nm, coords in [("blk", coords_blk), ("uni", coords_uni)]:
            Sigma_S = get_Sigma_S(G, L, coords)
            L_Sig = linalg.cholesky(Sigma_S, lower=True)
            Q_S = linalg.cho_solve((L_Sig, True), np.eye(K))
            logdet_Q = -2.0 * float(np.sum(np.log(np.diag(L_Sig))))
            Is = np.zeros(n_samp)
            for i in range(n_samp):
                phi = L_Sig @ rng.standard_normal(K)
                sig = (rng.random(K) < sigmoid(phi)).astype(float)
                lp_c = float(np.sum(sig * phi - softplus(phi)))
                lp_m, _, _, _ = posterior_is(Q_S, logdet_Q, sig, rng, n_is=n_is)
                Is[i] = lp_c - lp_m
            I_m = float(np.mean(Is))
            I_se = float(np.std(Is, ddof=1) / np.sqrt(n_samp))
            eigs = linalg.eigvalsh(Sigma_S)
            I_vtg = 0.5 * float(np.sum(np.log1p(bar_w * eigs)))
            I_pair[nm] = (I_m, I_se, I_vtg)
        assert I_pair["uni"][0] > I_pair["blk"][0], f"Expected I_uni > I_blk at L={L}, K={K}"
        if K == 64:
            ratio_k64[L] = I_pair["uni"][0] / I_pair["blk"][0]
        print(
            f"L={L:3d} ell={ell:2d} (K={K:3d}) | "
            f"blk: I={I_pair['blk'][0]:6.3f}+/-{I_pair['blk'][1]:.3f} (VTg={I_pair['blk'][2]:6.3f}) | "
            f"uni: I={I_pair['uni'][0]:6.3f}+/-{I_pair['uni'][1]:.3f} (VTg={I_pair['uni'][2]:6.3f}) | "
            f"I_uni/I_blk={I_pair['uni'][0]/I_pair['blk'][0]:.3f}"
        )
    assert ratio_k64[256] > ratio_k64[32], "I_uni/I_blk at fixed K=64 must grow with L"

    # Bulk integral C(K) = (1/K) int I_K(u) du for contiguous blocks ell = 2, 4, 6, 8
    print("\nContiguous-block bulk integral C(K) = (1/K) * int I_K(u) du (L -> inf kernel):")
    G512 = green_function_2d(512)
    a_kern = G512[0, 0] - G512[:16, :16]
    u_grid = np.array([0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0])
    trap_w = np.zeros_like(u_grid)
    for i in range(len(u_grid)):
        if i == 0:
            trap_w[i] = u_grid[1] - u_grid[0]
        elif i == len(u_grid) - 1:
            trap_w[i] = u_grid[i] - u_grid[i - 1]
        else:
            trap_w[i] = u_grid[i + 1] - u_grid[i - 1]

    for ell in [2, 4, 6, 8]:
        K = ell * ell
        bx, by = np.meshgrid(np.arange(ell), np.arange(ell), indexing="ij")
        coords = np.column_stack([bx.ravel(), by.ravel()])
        A = a_kern[np.abs(coords[:, 0][:, None] - coords[:, 0][None, :]),
                   np.abs(coords[:, 1][:, None] - coords[:, 1][None, :])]
        H_proj = np.eye(K) - np.ones((K, K)) / K
        M = 0.5 * (-H_proj @ A @ H_proj + (-H_proj @ A @ H_proj).T)
        evals, evecs = linalg.eigh(M)
        B = evecs[:, 1:]
        lam = evals[1:]
        inv_lam = 1.0 / lam
        sqrt_lam = np.sqrt(lam)
        logdet_Q = float(np.sum(np.log(inv_lam)))
        d = K - 1
        n_samp = 200 if ell <= 6 else 140
        n_is = 400
        vals = np.zeros(len(u_grid))
        ses = np.zeros(len(u_grid))
        for iu, u in enumerate(u_grid):
            Is = np.zeros(n_samp)
            for s in range(n_samp):
                th = sqrt_lam * rng.standard_normal(d)
                phi = u + B @ th
                sig = (rng.random(K) < sigmoid(phi)).astype(float)
                lp_c = float(np.sum(sig * phi - softplus(phi)))
                th_m = np.zeros(d)
                for _ in range(20):
                    ph = u + B @ th_m
                    p = sigmoid(ph)
                    w = p * (1.0 - p)
                    H = np.diag(inv_lam) + (B.T * w[None, :]) @ B
                    step = linalg.solve(H, -inv_lam * th_m + B.T @ (sig - p), assume_a="pos")
                    th_m += step
                    if np.max(np.abs(step)) < 1e-10:
                        break
                ph = u + B @ th_m
                p = sigmoid(ph)
                L_H = linalg.cholesky(np.diag(inv_lam) + (B.T * (p * (1.0 - p))[None, :]) @ B, lower=True)
                logdet_L = float(np.sum(np.log(np.diag(L_H))))
                Z = rng.standard_normal((n_is, d))
                D = linalg.solve_triangular(L_H.T, (1.05 * Z).T, lower=False).T
                ths = th_m[None, :] + D
                phs = u + ths @ B.T
                lt = -0.5 * np.sum((ths * ths) * inv_lam[None, :], axis=1) + phs @ sig - np.sum(softplus(phs), axis=1)
                lp_pr = logdet_L - d * np.log(1.05) - 0.5 * np.sum(Z * Z, axis=1)
                lw = lt - lp_pr
                m_w = float(np.max(lw))
                lp_m = 0.5 * logdet_Q + m_w + float(np.log(np.mean(np.exp(lw - m_w))))
                Is[s] = lp_c - lp_m
            vals[iu] = float(np.mean(Is)) / K
            ses[iu] = float(np.std(Is, ddof=1) / np.sqrt(n_samp)) / K
        C_K = float(np.sum(trap_w * vals))
        C_se = float(np.sqrt(np.sum((trap_w * ses) ** 2)))
        print(f"  ell={ell:2d} (K={K:2d}): I_K(0)/K={vals[0]:.5f} | C(K)={C_K:.5f} +/- {C_se:.5f}")
        if ell >= 4:
            assert C_K > 0.15195, "C(K) must exceed exact half-plane lower bound C(v_hp) = 0.151954"


# ==============================================================================
# BLOCK 3: Part (b) -- Contiguous small-K / f=1/4 LMMSE, Uniform Fourier-Linear
#                      & Discrete-Laplacian Arcsine Spectrum Verification
# ==============================================================================

def block3_modes_sublinear():
    print("\n" + "=" * 78)
    print("BLOCK 3: Part (b) -- Contiguous Small-K, Matrix Sandwich & Uniform M_1/2")
    print("=" * 78)
    rng = np.random.default_rng(202602)

    # 3A: Contiguous square zero-mode exact K=1 identity & small-K failure of M_1/2=1
    print("Contiguous square zero-mode reduction 1 - R_0(S_blk) across small K (Request 1):")
    for L in [4, 16, 64, 256]:
        G = green_function_2d(L)
        G0 = float(G[0, 0])
        bw, _ = single_site_stats(G0)
        rg, cg = build_cov_sigma_lookup(G0)
        for ell in [1, 2, 3, 4, 8]:
            if ell > L:
                continue
            K = ell * ell
            bx, by = np.meshgrid(np.arange(ell), np.arange(ell), indexing="ij")
            coords = np.column_stack([bx.ravel(), by.ravel()])
            Sig = get_Sigma_S(G, L, coords)
            ones = np.ones(K)
            red_nl = float(ones @ linalg.solve(Sig, ones, assume_a="pos"))
            red_vt = float(ones @ linalg.solve(Sig + (1.0 / bw) * np.eye(K), ones, assume_a="pos"))
            Csig = np.interp(np.clip(Sig / G0, 0.0, 1.0), rg, cg)
            np.fill_diagonal(Csig, 0.25)
            red_lm = float(ones @ linalg.solve(Csig / (bw * bw), ones, assume_a="pos"))
            if K == 1:
                U_all, vs_all = real_fourier_modes_on_S(L, coords)
                red_all = 4.0 * (bw * bw) * vs_all * (U_all[0] ** 2)
                assert abs(red_lm - 4.0 * bw * bw) < 1e-12
                assert abs(float(np.max(red_all)) - 4.0 * bw * bw) < 1e-12
                assert float(np.max(red_all)) < 0.25 and red_vt < 0.25
            if K == 4:
                assert red_vt < 0.5, f"Expected M_1/2=0 at K=4, L={L}"
            if K == 9 and L >= 64:
                assert red_vt < 0.5, f"Expected M_1/2=0 at K=9, L={L}"
            if ell in [2, 3, 4] or (L == 256 and ell == 8):
                # Certify all nonzero modes q != 0 satisfy 1 - R_q^VT < 0.5 as well
                U_nz, vs_nz = real_fourier_modes_on_S(L, coords, lam_cutoff=bw * 1.01)
                if U_nz.shape[1] > 1:
                    L_vt_nz = linalg.cholesky(Sig + (1.0 / bw) * np.eye(K), lower=True)
                    Y_nz = linalg.solve_triangular(L_vt_nz, U_nz[:, 1:], lower=True)
                    max_nz_vt = float(np.max(vs_nz[1:] * np.sum(Y_nz * Y_nz, axis=0)))
                    assert max_nz_vt < 0.5, f"Unexpected nonzero mode >= 0.5 at L={L}, K={K}: {max_nz_vt}"
            if ell in [1, 2, 3, 4] or (L == 256 and ell == 8):
                print(
                    f"  L={L:3d} ell={ell} (K={K:2d}, ln(N/K)={np.log(L*L/K):5.2f}) | "
                    f"LM={red_lm:.5f} VT={red_vt:.5f} NL={red_nl:.5f} | 4*bar_w^2={4*bw*bw:.5f}"
                )

    # 3B: Exact trace identity and exact IS vs LMMSE/VT/NL sandwich
    print("\nExact trace identity & IS vs LMMSE/VT/NL sandwich:")
    for L, ell, n_mc in [(16, 4, 300), (32, 8, 160)]:
        K = ell * ell
        N = L * L
        G = green_function_2d(L)
        G0 = float(G[0, 0])
        bar_w, _ = single_site_stats(G0)
        rho_g, cov_g = build_cov_sigma_lookup(G0)
        bx, by = np.meshgrid(np.arange(ell), np.arange(ell), indexing="ij")
        coords_blk = np.column_stack([bx.ravel(), by.ravel()])
        idx_uni = rng.choice(N, size=K, replace=False)
        coords_uni = np.column_stack([idx_uni // L, idx_uni % L])

        for nm, coords in [("blk", coords_blk), ("uni", coords_uni)]:
            Sigma_S = get_Sigma_S(G, L, coords)
            L_Sig = linalg.cholesky(Sigma_S, lower=True)
            Q_S = linalg.cho_solve((L_Sig, True), np.eye(K))
            logdet_Q = -2.0 * float(np.sum(np.log(np.diag(L_Sig))))
            U_S, vs = real_fourier_modes_on_S(L, coords)

            def calc_red(A):
                Lc = linalg.cholesky(A, lower=True)
                Y = linalg.solve_triangular(Lc, U_S, lower=True)
                return vs * np.sum(Y * Y, axis=0)

            red_nl = calc_red(Sigma_S)
            red_vt = calc_red(Sigma_S + (1.0 / bar_w) * np.eye(K))
            C_sig = np.interp(np.clip(Sigma_S / G0, 0.0, 1.0), rho_g, cov_g)
            np.fill_diagonal(C_sig, 0.25)
            red_lm = calc_red((1.0 / (bar_w * bar_w)) * C_sig)

            assert abs(float(np.sum(red_nl)) - K) < 1e-8
            assert np.all(red_lm <= red_vt + 1e-6)
            assert np.all(red_vt <= red_nl + 1e-10)

            V_is = np.zeros((K, K))
            for _ in range(n_mc):
                phi = L_Sig @ rng.standard_normal(K)
                sig = (rng.random(K) < sigmoid(phi)).astype(float)
                _, _, _, cov_p = posterior_is(Q_S, logdet_Q, sig, rng, n_is=800, need_cov=True)
                V_is += cov_p
            V_is /= n_mc
            B_S = Q_S - Q_S @ V_is @ Q_S
            red_is = vs * np.sum(U_S * (B_S @ U_S), axis=0)

            print(
                f"  Sandwich L={L:2d} K={K:2d} {nm}: "
                f"red0(LM/IS/VT/NL)={red_lm[0]:.4f}/{red_is[0]:.4f}/{red_vt[0]:.4f}/{red_nl[0]:.4f} | "
                f"M(LM/IS/VT/NL)={int(np.sum(red_lm>=0.5))}/{int(np.sum(red_is>=0.5))}/"
                f"{int(np.sum(red_vt>=0.5))}/{int(np.sum(red_nl>=0.5))}"
            )

    # 3C: Macroscopic f=1/4 centered-mode LMMSE lower bound converging to M_cont(1/4)=3
    print("\nMacroscopic contiguous f=1/4 LMMSE lower bound (centered modes, L=16, 32, 64):")
    for L in [16, 32, 64]:
        ell = L // 2
        K = ell * ell
        lam2d, v_q = laplacian_eigs(L)
        G = np.fft.ifft2(v_q).real
        G0 = float(G[0, 0])
        bw, _ = single_site_stats(G0)
        rg, cg = build_cov_sigma_lookup(G0)
        bx, by = np.meshgrid(np.arange(ell), np.arange(ell), indexing="ij")
        coords = np.column_stack([bx.ravel(), by.ravel()])
        Sig = get_Sigma_S(G, L, coords)
        C_S = np.interp(np.clip(Sig / G0, 0.0, 1.0), rg, cg)
        np.fill_diagonal(C_S, 0.25)
        x = coords[:, 0]
        u0 = np.ones(K) / L
        ph = 2.0 * np.pi * (x - 0.5 * (ell - 1)) / L
        uc = np.sqrt(2.0) * np.cos(ph) / L
        us = np.sqrt(2.0) * np.sin(ph) / L
        M_vt = Sig + (1.0 / bw) * np.eye(K)
        M_lm = C_S / (bw * bw)
        r0_lm = float(v_q[0, 0]) * float(u0 @ linalg.solve(M_lm, u0, assume_a="pos"))
        r1a_lm = float(v_q[1, 0]) * float(us @ linalg.solve(M_lm, us, assume_a="pos"))
        r1a_vt = float(v_q[1, 0]) * float(us @ linalg.solve(M_vt, us, assume_a="pos"))
        r1a_nl = float(v_q[1, 0]) * float(us @ linalg.solve(Sig, us, assume_a="pos"))
        print(
            f"  L={L:2d} (K={K:4d}): mode(0,0) LM={r0_lm:.5f} | "
            f"mode(1,0)_anti LM={r1a_lm:.5f} VT={r1a_vt:.5f} NL={r1a_nl:.5f}"
        )
        if L == 64:
            assert r0_lm > 0.94 and r1a_lm > 0.52, "At L=64 f=1/4, LMMSE lower bound must prove M_1/2 >= 3"

    # 3D: Exact discrete-Laplacian identity for C_hat(q) & level-set flux bound (Request 2)
    print("\nExact discrete-Laplacian identity for logistic C_hat(q) (L=128):")
    L = 128
    lam2d, v_q = laplacian_eigs(L)
    G = np.fft.ifft2(v_q).real
    G0 = float(G[0, 0])
    bw, _ = single_site_stats(G0)
    rg, cg = build_cov_sigma_lookup(G0, n_grid=500)
    F = np.interp(np.clip(G / G0, 0.0, 1.0), rg, cg)
    Delta_F = np.roll(F, 1, 0) + np.roll(F, -1, 0) + np.roll(F, 1, 1) + np.roll(F, -1, 1) - 4.0 * F
    Delta_F_off0 = Delta_F.copy()
    Delta_F_off0[0, 0] = 0.0
    min_dF = float(np.min(Delta_F_off0))
    assert min_dF >= -1e-12, f"Delta(g o G_L)(r) must be >= 0 for r!=0, got {min_dF}"
    C_sig_full = F.copy()
    C_sig_full[0, 0] = 0.25
    C_hat = np.fft.fft2(C_sig_full).real
    rx = np.arange(L)[:, None]
    max_err = 0.0
    for n1 in [1, 2, 4, 8, 16]:
        q1 = 2.0 * np.pi * n1 / L
        rhs = bw + float(np.sum(Delta_F_off0 * (1.0 - np.cos(q1 * rx)))) / float(lam2d[n1, 0])
        err = abs(float(C_hat[n1, 0]) - rhs)
        max_err = max(max_err, err)
        print(f"  n=({n1:2d},0): C_hat={C_hat[n1,0]:.6f}, Laplacian_id={rhs:.6f}, diff={err:.2e}")
    assert max_err < 1e-11
    # Check high-q Van Trees cutoff outside [-pi/2, pi/2]^2 (where lambda(q) >= 2)
    q_mask_high = (lam2d >= 2.0 - 1e-12)
    max_high_q_vt = float(np.max(bw / (lam2d[q_mask_high] + 1.0 / (L * L) + bw)))
    assert max_high_q_vt < 1.0 / 9.0, f"High-q VT bound must be < 1/9, got {max_high_q_vt}"

    # 3E: Sublinear uniform M_1/2: exact design-averaged Fourier-linear lower bound vs empirical LMMSE/VT
    print("\nSublinear uniform M_1/2: exact Fourier-linear lower bound vs empirical LMMSE & VT (5 draws):")
    for L in [64, 128, 256]:
        N = L * L
        lam2d, v_q = laplacian_eigs(L)
        G = np.fft.ifft2(v_q).real
        G0 = float(G[0, 0])
        bar_w, _ = single_site_stats(G0)
        rho_g, cov_g = build_cov_sigma_lookup(G0)
        C_r = np.interp(np.clip(G / G0, 0.0, 1.0), rho_g, cov_g)
        C_r[0, 0] = 0.25
        C_hat_L = np.fft.fft2(C_r).real

        for ell in [16, 24, 32]:
            K = ell * ell
            if K >= N:
                continue
            lam_cut = min(bar_w * 1.01, max(0.05, 4.0 * (K / N) * bar_w))
            # Contiguous block LMMSE & VT
            bx, by = np.meshgrid(np.arange(ell), np.arange(ell), indexing="ij")
            c_blk = np.column_stack([bx.ravel(), by.ravel()])
            Sig_b = get_Sigma_S(G, L, c_blk)
            U_b, vs_b = real_fourier_modes_on_S(L, c_blk, lam_cutoff=bar_w * 1.01)
            Lb_vt = linalg.cholesky(Sig_b + (1.0 / bar_w) * np.eye(K), lower=True)
            red_b_vt = vs_b * np.sum(linalg.solve_triangular(Lb_vt, U_b, lower=True) ** 2, axis=0)
            C_b = np.interp(np.clip(Sig_b / G0, 0.0, 1.0), rho_g, cov_g)
            np.fill_diagonal(C_b, 0.25)
            Lb_lm = linalg.cholesky((1.0 / (bar_w * bar_w)) * C_b, lower=True)
            red_b_lm = vs_b * np.sum(linalg.solve_triangular(Lb_lm, U_b, lower=True) ** 2, axis=0)
            M_blk_vt = int(np.sum(red_b_vt >= 0.5))
            M_blk_lm = int(np.sum(red_b_lm >= 0.5))

            # Exact design-averaged Fourier-linear lower bound
            red_fl_exact = 1.0 / (
                N * (N - K) / (4.0 * K * (N - 1) * bar_w * bar_w * v_q)
                + (N * (K - 1) / (K * (N - 1))) * (C_hat_L / (bar_w * bar_w * v_q))
            )
            M_u_fl_exact = int(np.sum(red_fl_exact >= 0.5))

            M_u_vts, M_u_lms, M_u_fls = [], [], []
            for _ in range(5):
                idx = rng.choice(N, size=K, replace=False)
                c_u = np.column_stack([idx // L, idx % L])
                Sig_u = get_Sigma_S(G, L, c_u)
                U_u, vs_u = real_fourier_modes_on_S(L, c_u, lam_cutoff=lam_cut)
                Lu_vt = linalg.cholesky(Sig_u + (1.0 / bar_w) * np.eye(K), lower=True)
                red_u_vt = vs_u * np.sum(linalg.solve_triangular(Lu_vt, U_u, lower=True) ** 2, axis=0)
                C_u = np.interp(np.clip(Sig_u / G0, 0.0, 1.0), rho_g, cov_g)
                np.fill_diagonal(C_u, 0.25)
                Lu_lm = linalg.cholesky((1.0 / (bar_w * bar_w)) * C_u, lower=True)
                red_u_lm = vs_u * np.sum(linalg.solve_triangular(Lu_lm, U_u, lower=True) ** 2, axis=0)
                norms2 = np.sum(U_u * U_u, axis=0)
                quads = np.sum(U_u * (C_u @ U_u), axis=0)
                red_u_fl = (bar_w * bar_w) * vs_u * (norms2 ** 2) / quads
                M_u_vts.append(int(np.sum(red_u_vt >= 0.5)))
                M_u_lms.append(int(np.sum(red_u_lm >= 0.5)))
                M_u_fls.append(int(np.sum(red_u_fl >= 0.5)))
            print(
                f"  L={L:3d} K={K:4d} (f={K/N:.4f}) | blk: LM={M_blk_lm}/VT={M_blk_vt} | "
                f"uni: FL_ex={M_u_fl_exact:2d}, FL_emp={np.mean(M_u_fls):4.1f}, "
                f"LM={np.mean(M_u_lms):4.1f}+/-{np.std(M_u_lms):.1f}, "
                f"VT={np.mean(M_u_vts):4.1f}+/-{np.std(M_u_vts):.1f}"
            )
            if K / N <= 0.15:
                assert M_blk_lm == 1 and M_blk_vt == 1
            if K >= 576:
                assert np.mean(M_u_lms) >= 9.0

    # 3F: Nonlinear clipped-probit-inversion beating linear ceiling at alpha > sqrt(3)/2 (Request 2)
    print("\nHigh-alpha (> sqrt(3)/2) probit-channel test: nonlinear clipped-probit vs linear ceiling:")
    L_box = 64
    _, v_box = laplacian_eigs(L_box)
    G_box = np.fft.ifft2(v_box).real
    V_R_base = float(G_box[0, 0])
    sqrt_v = np.sqrt(v_box)
    for alpha, m_spins, T in [(0.96, 5000, 3.2), (0.98, 20000, 3.6)]:
        v_fast = (1.0 - alpha) / alpha * V_R_base
        G_tot0 = V_R_base + v_fast
        C_bar_inf = np.arcsin(np.clip(G_box / G_tot0, -1.0, 1.0)) / (2.0 * np.pi)
        C_bar_hat = np.fft.fft2(C_bar_inf).real
        bw_p = 1.0 / np.sqrt(2.0 * np.pi * G_tot0)
        red_lin_inf = (bw_p ** 2) * v_box / C_bar_hat
        eps_clip = float(special.ndtr(-T))
        sqrt_vf = np.sqrt(v_fast)
        nm = (16, 0)
        tv, lv, nv = [], [], []
        for _ in range(800):
            z = rng.standard_normal((L_box, L_box))
            M_fft = np.fft.fft2(z) * sqrt_v
            M = np.fft.ifft2(M_fft).real
            bar_sig = rng.binomial(m_spins, special.ndtr(M / sqrt_vf)) / m_spins
            hat_M = sqrt_vf * special.ndtri(np.clip(bar_sig, eps_clip, 1.0 - eps_clip))
            tv.append(M_fft[nm].real)
            lv.append(np.fft.fft2(bar_sig - 0.5)[nm].real)
            nv.append(np.fft.fft2(hat_M)[nm].real)
        r2_lin = float(np.corrcoef(tv, lv)[0, 1] ** 2)
        r2_nl = float(np.corrcoef(tv, nv)[0, 1] ** 2)
        print(
            f"  alpha={alpha:.2f} (V_R/v_fast={V_R_base/v_fast:4.1f}, m={m_spins:5d}) mode n=(16,0): "
            f"exact_lin_ceiling={red_lin_inf[nm]:.4f} | MC_lin={r2_lin:.4f} | MC_clipped_probit={r2_nl:.4f}"
        )
        assert red_lin_inf[nm] < 0.5 and r2_nl > 0.53

    # 3G: Contiguous block zero-mode capacity scaling
    print("\nContiguous zero-mode capacity Cap_L(S_blk) = 1 - R_0^nl (upper bound only):")
    for L, ell in [(32, 4), (64, 8), (128, 8), (128, 16)]:
        G = green_function_2d(L)
        bx, by = np.meshgrid(np.arange(ell), np.arange(ell), indexing="ij")
        c_blk = np.column_stack([bx.ravel(), by.ravel()])
        Sig = get_Sigma_S(G, L, c_blk)
        ones = np.ones(ell * ell)
        cap = float(ones @ linalg.solve(Sig, ones, assume_a="pos"))
        c_cap = (1.0 / cap) - 1.0 - np.log(L / ell) / (2.0 * np.pi)
        print(f"  L={L:3d} ell={ell:2d} (L/ell={L/ell:4.1f}): Cap={cap:.5f} | c_cap={c_cap:.5f}")
        assert -0.15 < c_cap < -0.05


# ==============================================================================
# BLOCK 4: Part (b) -- f_c = 1/2 phase transition, boundary layer & nodal freezing
# ==============================================================================

def block4_phase_transition_and_freezing():
    print("\n" + "=" * 78)
    print("BLOCK 4: Part (b) -- f_c = 1/2 Transition, Boundary Layer & Nodal Freezing")
    print("=" * 78)

    def count_blk_vt(L, ell):
        N = L * L
        lam2d, v_q = laplacian_eigs(L)
        G0 = float(np.fft.ifft2(v_q).real[0, 0])
        bar_w, _ = single_site_stats(G0)
        Q = build_neg_laplacian_2d(L)
        mask = np.zeros((L, L))
        mask[:ell, :ell] = 1.0
        f = (ell * ell) / N
        W_vec = bar_w * mask.ravel()
        inv_diag = 1.0 / (lam2d + 1.0 / N + f * bar_w)
        op = LinearOperator((N, N), matvec=lambda v: Q @ v + W_vec * v)
        M_op = LinearOperator(
            (N, N),
            matvec=lambda v: np.fft.ifft2(np.fft.fft2(v.reshape(L, L)) * inv_diag).real.ravel(),
        )
        xs_g = np.repeat(np.arange(L), L)
        ys_g = np.tile(np.arange(L), L)
        visited = np.zeros((L, L), dtype=bool)
        cnt, cnt_inv = 0, 0
        for n1 in range(L):
            for n2 in range(L):
                if visited[n1, n2]:
                    continue
                m1, m2 = (-n1) % L, (-n2) % L
                visited[n1, n2] = True
                visited[m1, m2] = True
                lam = lam2d[n1, n2] + 1.0 / N
                if lam > bar_w * 1.01:
                    continue
                vq = 1.0 / lam
                ph = 2.0 * np.pi * (n1 * xs_g + n2 * ys_g) / L
                if (n1, n2) == (m1, m2):
                    u = np.cos(ph) / L
                    sol, _ = cg(op, u, M=M_op, rtol=1e-7, maxiter=300)
                    r = 1.0 - float(u @ sol) / vq
                    cnt += int(r >= 0.5)
                    cnt_inv += int(r >= 0.5)
                else:
                    uc = np.sqrt(2.0) * np.cos(ph) / L
                    us = np.sqrt(2.0) * np.sin(ph) / L
                    sc, _ = cg(op, uc, M=M_op, rtol=1e-7, maxiter=300)
                    ss, _ = cg(op, us, M=M_op, rtol=1e-7, maxiter=300)
                    cnt += int(1.0 - float(uc @ sc) / vq >= 0.5) + int(1.0 - float(us @ ss) / vq >= 0.5)
                    M2 = np.array([[float(uc @ sc), float(uc @ ss)],
                                   [float(us @ sc), float(us @ ss)]]) / vq
                    e2 = 1.0 - linalg.eigvalsh(M2)
                    cnt_inv += int(e2[0] >= 0.5) + int(e2[1] >= 0.5)
        return cnt, cnt_inv, bar_w

    print("Contiguous block M_1/2^VT across f_c = 1/2 (L = 16, 32, 64, 128):")
    for f_tgt, lbl in [(0.25, "f=1/4 (<1/2)"), (0.390625, "f=25/64 (<1/2)"),
                       (0.5625, "f=9/16 (>1/2)"), (0.765625, "f=49/64 (>1/2)"), (1.0, "f=1 (full)")]:
        parts = []
        vals = {}
        for L in [16, 32, 64, 128]:
            ell = min(L, int(round(L * np.sqrt(f_tgt))))
            c, ci, bw = count_blk_vt(L, ell)
            vals[L] = ci
            f_act = (ell * ell) / (L * L)
            pred = max(0.0, (2.0 * f_act - 1.0) * (L * L) * bw / (4.0 * np.pi))
            parts.append(f"L={L:3d}: {c:3d}(inv {ci:3d}, pred {pred:5.1f})")
        print(f"  {lbl:15s} | " + " | ".join(parts))
        if f_tgt == 0.25:
            assert vals[64] == 3 and vals[128] == 3
        if f_tgt > 0.5:
            assert vals[128] >= 3 * vals[64]

    # Exact noiseless boundary-layer verification at f = 1/4 via Richardson extrapolation L=64 -> L=128
    print("\nDirichlet boundary-layer verification 1 - R_n^nl = f + (sqrt(f)/pi)(|n1|+|n2|)/|n|^2:")
    r_data = {}
    for L in [64, 128]:
        ell = L // 2
        _, v_q = laplacian_eigs(L)
        Q = build_neg_laplacian_2d(L)
        mask = np.zeros((L, L), dtype=bool)
        mask[:ell, :ell] = True
        sc = np.where(~mask.ravel())[0]
        lu = splu(Q[sc, :][:, sc].tocsc())
        xs_g = np.repeat(np.arange(L), L)
        ys_g = np.tile(np.arange(L), L)
        for n1, n2 in [(4, 0), (6, 0), (8, 0), (4, 4), (6, 6)]:
            ph = 2.0 * np.pi * (n1 * xs_g + n2 * ys_g) / L
            uc = np.sqrt(2.0) * np.cos(ph) / L
            us = np.sqrt(2.0) * np.sin(ph) / L
            r_avg = 1.0 - 0.5 * (float(uc[sc] @ lu.solve(uc[sc])) + float(us[sc] @ lu.solve(us[sc]))) / float(v_q[n1, n2])
            r_data[(L, n1, n2)] = r_avg - 0.25
    for n1, n2 in [(4, 0), (6, 0), (8, 0), (4, 4), (6, 6)]:
        d64, d128 = r_data[(64, n1, n2)], r_data[(128, n1, n2)]
        rich = 2.0 * d128 - d64
        pred = 0.5 * (abs(n1) + abs(n2)) / (np.pi * (n1 * n1 + n2 * n2))
        print(f"  n=({n1},{n2}): L=64:{d64:.5f} L=128:{d128:.5f} Rich:{rich:.5f} vs exact pred:{pred:.5f} (ratio={rich/pred:.4f})")
        assert abs(rich / pred - 1.0) < 0.05

    # Full-lattice K=N LMMSE vs VT (L = 32..512) and sign-field arcsin law
    print("\nFull lattice K=N exact VT vs LMMSE:")
    for L in [32, 64, 128, 256, 512]:
        N = L * L
        lam2d, v_q = laplacian_eigs(L)
        G = np.fft.ifft2(v_q).real
        G0 = float(G[0, 0])
        bar_w, _ = single_site_stats(G0)
        rho_g, cov_g = build_cov_sigma_lookup(G0, n_grid=300)
        C_r = np.interp(np.clip(G / G0, 0.0, 1.0), rho_g, cov_g)
        C_r[0, 0] = 0.25
        C_hat = np.fft.fft2(C_r).real
        red_vt = bar_w / (lam2d + 1.0 / N + bar_w)
        red_lm = (bar_w ** 2) * v_q / C_hat
        M_vt = int(np.sum(red_vt >= 0.5))
        M_lm = int(np.sum(red_lm >= 0.5))
        print(f"  L={L:3d} N={N:6d}: M_vt={M_vt:4d} M_lm={M_lm:4d} (M_lm/M_vt={M_lm/M_vt:.4f}, M_vt/(N*bar_w/4pi)={M_vt/(N*bar_w/(4*np.pi)):.3f})")
        assert M_lm <= M_vt and M_lm >= 0.85 * M_vt

    # Sign-field arcsin LMMSE verification on L=256
    L = 256
    _, v_q = laplacian_eigs(L)
    G = np.fft.ifft2(v_q).real
    G0 = float(G[0, 0])
    C_sign = np.arcsin(np.clip(G / G0, -1.0, 1.0)) / (2.0 * np.pi)
    red_sign = (1.0 / (2.0 * np.pi * G0)) * v_q / np.fft.fft2(C_sign).real
    print("\nSign-field LMMSE arcsin law check (L=256):")
    for n1 in [1, 2, 4, 8]:
        q_mag = 2.0 * np.pi * n1 / L
        r_idx = max(1, int(round(1.0 / q_mag)))
        t_eff = 1.0 - float(G[r_idx, 0]) / G0
        pred = np.sqrt(t_eff * (2.0 - t_eff))
        val = float(red_sign[n1, 0])
        print(f"  n=({n1},0): red_sign_LMMSE={val:.4f} vs sqrt(t(2-t))={pred:.4f}")
        assert abs(val - pred) < 0.015

    # Direct quenched Hessian nodal-freezing check (L=32, mode n=(1,0) with lam1=0.0394 << 1/4)
    print("\nNodal-freezing suppression: quenched E[(Q + W(phi))^-1] vs annealed VT at L=32, mode n=(1,0):")
    L = 32
    N = L * L
    lam2d, v_q = laplacian_eigs(L)
    Q = build_neg_laplacian_2d(L)
    G0_base = float(np.fft.ifft2(v_q).real[0, 0])
    xs_g = np.repeat(np.arange(L), L)
    u1 = np.sqrt(2.0) * np.cos(2.0 * np.pi * xs_g / L) / L
    v1 = float(v_q[1, 0])
    lam1 = float(lam2d[1, 0] + 1.0 / N)
    rng = np.random.default_rng(202604)
    ratios = []
    for extra_G0 in [0.0, 4.0, 16.0, 64.0, 256.0]:
        G0_tot = G0_base + extra_G0
        bar_w, _ = single_site_stats(G0_tot)
        red_vt = bar_w / (lam1 + bar_w)
        q_var = 0.0
        n_tr = 200
        for _ in range(n_tr):
            z = rng.standard_normal((L, L))
            phi = np.fft.ifft2(np.fft.fft2(z) * np.sqrt(v_q)).real.ravel()
            if extra_G0 > 0:
                phi = phi + np.sqrt(extra_G0) * rng.standard_normal()
            az = np.abs(phi)
            W_vec = np.exp(-az) / (1.0 + np.exp(-az)) ** 2
            mw = max(float(np.mean(W_vec)), 1e-8)
            inv_d = 1.0 / (lam2d + 1.0 / N + mw)
            op = LinearOperator((N, N), matvec=lambda v: Q @ v + W_vec * v)
            M_op = LinearOperator((N, N), matvec=lambda v: np.fft.ifft2(np.fft.fft2(v.reshape(L, L)) * inv_d).real.ravel())
            sol, _ = cg(op, u1, M=M_op, rtol=1e-7, maxiter=200)
            q_var += float(u1 @ sol)
        red_q = 1.0 - (q_var / n_tr) / v1
        ratios.append(red_q / red_vt)
        print(f"  G0={G0_tot:6.2f} (bar_w={bar_w:.5f}): red_VT={red_vt:.4f}, red_quenched={red_q:.4f}, ratio={red_q/red_vt:.4f}")
    assert ratios[-1] < 0.55 and ratios[-2] < 0.65, "Quenched reduction must drop well below annealed VT as G0 grows"


# ==============================================================================
# BLOCK 5: Part (c) -- Exact enumeration (K=9, K=16), large-K Zipf & ultra-sparse
# ==============================================================================

def block5_zipf():
    print("\n" + "=" * 78)
    print("BLOCK 5: Part (c) -- Exact Enumeration & Zipf / Energy-Entropy Scaling")
    print("=" * 78)
    rng = np.random.default_rng(202605)

    # 5A: Exact enumeration for K = 9 (512 patterns) at L = 16, 64, 256
    print("Exact enumeration of all 2^9 = 512 patterns (K = 9):")
    varE_blk_9, varE_uni_9 = {}, {}
    for L in [16, 64, 256]:
        G = green_function_2d(L)
        bx, by = np.meshgrid(np.arange(3), np.arange(3), indexing="ij")
        c_blk = np.column_stack([bx.ravel(), by.ravel()])
        idx_u = rng.choice(L * L, size=9, replace=False)
        c_uni = np.column_stack([idx_u // L, idx_u % L])
        for nm, coords in [("blk", c_blk), ("uni", c_uni)]:
            Sig = get_Sigma_S(G, L, coords)
            L_Sig = linalg.cholesky(Sig, lower=True)
            Q_S = linalg.cho_solve((L_Sig, True), np.eye(9))
            logdet_Q = -2.0 * float(np.sum(np.log(np.diag(L_Sig))))
            probs = np.zeros(512)
            for s_int in range(256):
                sig = np.array([(s_int >> b) & 1 for b in range(9)], dtype=float)
                lp, _, _, _ = posterior_is(Q_S, logdet_Q, sig, rng, n_is=1200)
                pv = np.exp(lp)
                probs[s_int] = pv
                probs[511 - s_int] = pv
            tot_p = float(np.sum(probs))
            assert abs(tot_p - 1.0) < 0.01
            probs /= tot_p
            ps = np.sort(probs)[::-1]
            Es = -np.log(ps)
            H_ex = float(np.sum(ps * Es))
            VarE = float(np.sum(ps * (Es - H_ex) ** 2))
            ranks = np.arange(1, 513, dtype=float)
            m = (ranks >= 5) & (ranks <= 250)
            sl = float(np.polyfit(np.log(ranks[m]), np.log(ps[m]), 1)[0])
            if nm == "blk":
                varE_blk_9[L] = VarE
            else:
                varE_uni_9[L] = VarE
            print(f"  L={L:3d} {nm}: sumP={tot_p:.5f} H={H_ex:.4f} VarE={VarE:.4f} P(1)={ps[0]:.5f} slope[5..250]={sl:.3f}")
    assert varE_blk_9[256] > varE_blk_9[16], "K=9 blk Var(E) grows with L"
    assert varE_uni_9[256] < varE_uni_9[16], "K=9 uni Var(E) shrinks with L"

    # 5B: Exact D4 x Z2 enumeration of all 2^16 = 65,536 patterns (K=16 blk) at L = 16, 64, 256
    print("\nExact D4 x Z2 enumeration of all 2^16 = 65,536 patterns (4x4 blk, 4,324 orbits):")
    base = np.arange(16).reshape(4, 4)
    perms = []
    for r in range(4):
        rot = np.rot90(base, r)
        perms.append(rot.ravel())
        perms.append(np.fliplr(rot).ravel())
    all_ints = np.arange(65536, dtype=np.int32)
    bits = ((all_ints[:, None] >> np.arange(16)[None, :]) & 1).astype(np.uint8)
    pow2 = (1 << np.arange(16)).astype(np.int32)
    mc = np.full(65536, 65536, dtype=np.int32)
    for p in perms:
        bp = bits[:, p]
        mc = np.minimum(mc, np.minimum(bp @ pow2, (1 - bp) @ pow2))
    reps, counts = np.unique(mc, return_counts=True)
    assert len(reps) == 4324 and int(np.sum(counts)) == 65536

    bx, by = np.meshgrid(np.arange(4), np.arange(4), indexing="ij")
    c_blk16 = np.column_stack([bx.ravel(), by.ravel()])
    for L in [16, 64, 256]:
        G = green_function_2d(L)
        Sig = get_Sigma_S(G, L, c_blk16)
        L_Sig = linalg.cholesky(Sig, lower=True)
        Q_S = linalg.cho_solve((L_Sig, True), np.eye(16))
        logdet_Q = -2.0 * float(np.sum(np.log(np.diag(L_Sig))))
        lps = np.array([posterior_is(Q_S, logdet_Q, bits[r].astype(float), rng, n_is=200)[0] for r in reps])
        ps_orb = np.exp(lps)
        tot_p = float(np.sum(ps_orb * counts))
        assert abs(tot_p - 1.0) < 0.015
        ps_orb /= tot_p
        order = np.argsort(ps_orb)[::-1]
        ps_all = np.repeat(ps_orb[order], counts[order])
        Es_all = -np.log(ps_all)
        ranks = np.arange(1, 65537, dtype=float)
        H_ex = float(np.sum(ps_all * Es_all))
        VarE = float(np.sum(ps_all * (Es_all - H_ex) ** 2))
        w = (ranks >= 100) & (ranks <= 10000)
        sl = float(np.polyfit(np.log(ranks[w]), np.log(ps_all[w]), 1)[0])
        print(f"  L={L:3d} blk(K=16): sumP={tot_p:.5f} H={H_ex:.4f} VarE={VarE:.4f} (VarE/K^2={VarE/256:.5f}) P(1)={ps_all[0]:.5f} slope[1e2..1e4]={sl:.3f}")

    # 5C: Large-K Zipf convergence (K = 16, 64, 256 at L = 32, 64, 256)
    print("\nLarge-K Zipf convergence (E_min, Var(E)/K^2, log-rank span, slope dE/dlogr):")
    slopes_L256 = {}
    for L, ell, n_samp in [(32, 4, 800), (32, 8, 800), (32, 16, 600),
                           (64, 8, 500), (256, 8, 600), (256, 16, 500)]:
        K = ell * ell
        N = L * L
        G = green_function_2d(L)
        bx, by = np.meshgrid(np.arange(ell), np.arange(ell), indexing="ij")
        c_blk = np.column_stack([bx.ravel(), by.ravel()])
        idx_u = rng.choice(N, size=K, replace=False)
        c_uni = np.column_stack([idx_u // L, idx_u % L])

        for nm, coords in [("blk", c_blk), ("uni", c_uni)]:
            Sig = get_Sigma_S(G, L, coords)
            L_Sig = linalg.cholesky(Sig, lower=True)
            Q_S = linalg.cho_solve((L_Sig, True), np.eye(K))
            logdet_Q = -2.0 * float(np.sum(np.log(np.diag(L_Sig))))

            lp_all1, _, _, _ = posterior_is(Q_S, logdet_Q, np.ones(K), rng, n_is=1200)
            E_all1 = -lp_all1

            Es_lap = np.zeros(n_samp)
            Es_is_sub = []
            Es_lap_sub = []
            do_full_is = (L == 64 and K == 64)
            for i in range(n_samp):
                phi = L_Sig @ rng.standard_normal(K)
                sig = (rng.random(K) < sigmoid(phi)).astype(float)
                if do_full_is or i < 30:
                    lp_i, lp_l, _, _ = posterior_is(Q_S, logdet_Q, sig, rng, n_is=400)
                    Es_lap[i] = -lp_l
                    Es_is_sub.append(-lp_i)
                    Es_lap_sub.append(-lp_l)
                else:
                    _, lp_l, _, _ = posterior_is(Q_S, logdet_Q, sig, rng, n_is=0)
                    Es_lap[i] = -lp_l

            bias = float(np.mean(np.array(Es_is_sub) - np.array(Es_lap_sub)))
            Es = np.array(Es_is_sub) if do_full_is else (Es_lap + bias)
            sl, span, _, _ = quantile_rank_profile(Es)
            varE_K2 = float(np.var(Es, ddof=1)) / (K * K)
            extra = ""
            if do_full_is:
                sl_lap, _, _, _ = quantile_rank_profile(Es_lap + bias)
                assert abs(sl - sl_lap) < 0.015, f"IS vs Laplace slope mismatch: {sl} vs {sl_lap}"
                extra = f" [Lap={sl_lap:.4f}]"
            if L == 256:
                slopes_L256[(K, nm)] = (sl, span)
            print(
                f"  L={L:3d} K={K:3d} {nm} | E_all1={E_all1:5.2f} ({E_all1/K:.4f}K) | "
                f"VarE/K^2={varE_K2:.5f} (VarE/K={varE_K2*K:.3f}) | "
                f"span_logr={span:5.2f} ({span/K:.3f}K) | dE/dlogr={sl:.4f}{extra}"
            )
    assert slopes_L256[(256, "blk")][0] > 0.93 and slopes_L256[(256, "blk")][0] > slopes_L256[(64, "blk")][0]
    assert slopes_L256[(256, "uni")][0] > 0.91 and slopes_L256[(256, "uni")][0] > slopes_L256[(64, "uni")][0]
    assert slopes_L256[(256, "blk")][1] > slopes_L256[(256, "uni")][1]

    # 5D: Ultra-sparse contrast (1 << K << ln N) at G0 = 20, K = 64
    print("\nUltra-sparse regime contrast (G0 = 20, simulating ln N ~ 250 >> K = 64):")
    G0_us = 20.0
    K = 64
    xs_gh, ws_gh = np.polynomial.hermite.hermgauss(80)
    w_n = ws_gh / np.sqrt(np.pi)
    u_nodes = np.sqrt(2.0) * xs_gh
    eta_nodes = np.sqrt(2.0 * (G0_us - 1.0)) * xs_gh
    p_u = sigmoid(u_nodes[:, None] + eta_nodes[None, :]) @ w_n
    n_us = 2000
    u_draws = rng.standard_normal(n_us)
    p_draws = sigmoid(u_draws[:, None] + eta_nodes[None, :]) @ w_n
    k_ones = rng.binomial(K, p_draws)
    log_pu = np.log(p_u)
    log_qu = np.log(1.0 - p_u)
    log_terms = k_ones[:, None] * log_pu[None, :] + (K - k_ones[:, None]) * log_qu[None, :]
    m_t = np.max(log_terms, axis=1, keepdims=True)
    Es_uni_ex = -(m_t[:, 0] + np.log(np.sum(w_n[None, :] * np.exp(log_terms - m_t), axis=1)))
    ks = np.arange(K + 1)
    lt_all = ks[:, None] * log_pu[None, :] + (K - ks[:, None]) * log_qu[None, :]
    mt_all = np.max(lt_all, axis=1, keepdims=True)
    log_p_k = mt_all[:, 0] + np.log(np.sum(w_n[None, :] * np.exp(lt_all - mt_all), axis=1))
    log_binom = special.gammaln(K + 1) - special.gammaln(ks + 1) - special.gammaln(K - ks + 1)
    P_k = np.exp(log_binom + log_p_k)
    H_uni_ex = float(-np.sum(P_k * log_p_k))
    VarE_uni_ex = float(np.sum(P_k * (-log_p_k - H_uni_ex) ** 2))
    Dkl_unif = K * np.log(2.0) - H_uni_ex

    G512 = green_function_2d(512)
    a_kern = G512[0, 0] - G512[:8, :8]
    bx, by = np.meshgrid(np.arange(8), np.arange(8), indexing="ij")
    c8 = np.column_stack([bx.ravel(), by.ravel()])
    Sig_blk_us = G0_us - a_kern[np.abs(c8[:, 0][:, None] - c8[:, 0][None, :]),
                                np.abs(c8[:, 1][:, None] - c8[:, 1][None, :])]
    L_b = linalg.cholesky(Sig_blk_us, lower=True)
    Q_b = linalg.cho_solve((L_b, True), np.eye(K))
    ld_b = -2.0 * float(np.sum(np.log(np.diag(L_b))))
    n_b_us = 300
    Es_blk_us = np.zeros(n_b_us)
    n_froz = 0
    for i in range(n_b_us):
        phi = L_b @ rng.standard_normal(K)
        sig = (rng.random(K) < sigmoid(phi)).astype(float)
        if np.sum(sig) == 0 or np.sum(sig) == K:
            n_froz += 1
        _, lp_l, _, _ = posterior_is(Q_b, ld_b, sig, rng, n_is=0)
        Es_blk_us[i] = -lp_l

    print(
        f"  G0=20 K=64 uni (EXACT): H={H_uni_ex:.4f} (K*ln2={K*np.log(2):.4f}, D_KL_unif={Dkl_unif:.4f}) | "
        f"VarE={VarE_uni_ex:.4f} (VarE/K={VarE_uni_ex/K:.5f}) | E[10,50,90]={np.round(np.percentile(Es_uni_ex,[10,50,90]),2)}"
    )
    print(
        f"  G0=20 K=64 blk (Lap):   frac_frozen={n_froz/n_b_us:.3f} | meanE={np.mean(Es_blk_us):.2f} | "
        f"VarE={np.var(Es_blk_us, ddof=1):.2f} (VarE/K={np.var(Es_blk_us, ddof=1)/K:.3f}) | "
        f"E[10,50,90]={np.round(np.percentile(Es_blk_us,[10,50,90]),2)}"
    )
    assert VarE_uni_ex / K < 0.1, "Ultra-sparse uni must be sub-extensive (near uniform)"
    assert np.var(Es_blk_us, ddof=1) / K > 2.5, "Ultra-sparse blk retains huge energy spread"


def main():
    t0 = time.time()
    block1_foundations()
    block2_mutual_information()
    block3_modes_sublinear()
    block4_phase_transition_and_freezing()
    block5_zipf()
    elapsed = time.time() - t0
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION ASSERTIONS PASSED in {elapsed:.1f}s.")
    print("=" * 78)


if __name__ == "__main__":
    main()
