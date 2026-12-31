#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons PC-009635:
"Does ganglion-cell selectivity to natural images admit a low-dimensional description?"

Clean system Python 3 (stdlib + numpy + scipy only), zero network calls,
100% deterministic, runtime < 30s, exits 0 on pass.

Executes 4 suites:
  Suite 1: Exact mathematical theorems (Theorem 1: infinitesimal metamer-violation law,
           Ky Fan optimality, Pythagorean gradient-field error lower bound on a fitted
           nonlinear readout, Poincare L2 ridge-error upper bound, Weyl interlacing;
           Theorem 2: M=16 rectified subunit rank & 1/f^2 subspace trap;
           Proposition 3: high-frequency ripple counterexample proving high E_2 is NOT
           necessary for response R^2 while remaining necessary for local gradient/metamers).
  Suite 2: Pure-NumPy/SciPy kernel ridge gradient check + Hoefling et al. (2024) 3D
           separable CNN forward/backprop accuracy (vectorized vs naive 3D conv & central
           finite differences for both static flashes and 31-frame spatio-temporal movies)
           when checkpoint/stimuli are present locally.
  Suite 3: Direct empirical verification of Theorem 1 (isotropic vs Q_k-orthogonal
           infinitesimal metamer leakage) on the real Hoefling CNN for G10 ON-OFF W3
           and G24 ON alpha across k in {2, 4, 8, 16}.
  Suite 4: Full 32-type mouse RGC census, fitted RBF KRR readout vs direct projection,
           Pythagorean gradient-error lower bound across all 1,550 (cell, k) fits,
           programmatic uniform-rule regime classification, statistical separations,
           and spatio-temporal movie analysis -- all computed directly from the shipped
           `census_results.npz` (no hardcoded tables).
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import argparse
import sys
import time
import numpy as np
from scipy.stats import kruskal, mannwhitneyu

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import hoefling_cnn as hc


# ---------------------------------------------------------------------------
# SUITE 1: Exact Mathematical Theorems (Theorems 1, 2 & Proposition 3)
# ---------------------------------------------------------------------------
def run_suite1_theorems():
    print(
        "[Suite 1] Verifying Theorems 1 & 2 (Metamer Law, Ky Fan, Pythagorean Floor, "
        "Weyl, Poincare, M=16 Subunit Trap) and Proposition 3 (Counterexample)..."
    )
    rng = np.random.default_rng(2026)
    D, M, N = 64, 16, 4000

    # 16 localized Gaussian bipolar subunits tiling an 8x8 receptive field
    yy, xx = np.mgrid[0:8, 0:8]
    centers = [(1 + 2 * i, 1 + 2 * j) for i in range(4) for j in range(4)]
    W = np.zeros((D, M), dtype=np.float64)
    for m, (cy, cx) in enumerate(centers):
        g = np.exp(-0.5 * ((yy - cy) ** 2 + (xx - cx) ** 2) / (0.85 ** 2))
        W[:, m] = (g / np.linalg.norm(g)).ravel()

    # 1/f^2 natural spatial correlations
    fy = np.fft.fftfreq(8)[:, None]
    fx = np.fft.fftfreq(8)[None, :]
    psd = 1.0 / (fy ** 2 + fx ** 2 + 0.02)
    psd[0, 0] = 2.0 * psd[0, 1]
    Z = rng.standard_normal((N, 8, 8))
    X = np.fft.ifft2(np.fft.fft2(Z) * np.sqrt(psd)[None]).real.reshape(N, D)
    X /= np.std(X)

    c = np.ones(M) / np.sqrt(M)
    b_m, b_0 = np.full(M, -0.3), -0.5

    def F_sub(Xa):
        u = Xa @ W + b_m
        s = np.log1p(np.exp(np.clip(u, -30, 30)))
        z = s @ c + b_0
        return np.log1p(np.exp(np.clip(z, -30, 30)))

    def grad_F_sub(Xa):
        u = Xa @ W + b_m
        ds = 1.0 / (1.0 + np.exp(-np.clip(u, -30, 30)))
        s = np.log1p(np.exp(np.clip(u, -30, 30)))
        z = s @ c + b_0
        dz = 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))
        return (dz[:, None] * (ds * c[None, :])) @ W.T

    G = grad_F_sub(X)
    C = (G.T @ G) / N
    eigvals, eigvecs = np.linalg.eigh(C)
    eigvals = np.maximum(eigvals[::-1], 0.0)
    eigvecs = eigvecs[:, ::-1]

    # Theorem 2(a): Exact rank == M = 16
    rank_C = int(np.sum(eigvals > 1e-10 * eigvals[0]))
    assert rank_C == M, f"Expected rank {M}, got {rank_C}"

    # Theorem 2(b): Subspace Trap under 1/f^2 natural scenes (E2 > 0.90 yet rank = 16)
    E_k = np.cumsum(eigvals) / np.sum(eigvals)
    assert 0.89 <= E_k[1] <= 0.92, f"Unexpected E2={E_k[1]}"
    assert 1.0 - E_k[1] > 0.08, "Expected >8% residual metamer leakage at k=2"
    assert abs(1.0 - E_k[M - 1]) < 1e-10, "Expected zero residual at k=M"

    # Theorem 1(d): Exact Weyl Interlacing between C and centered Sigma_g = C - gbar gbar^T
    gbar = G.mean(axis=0)
    Sigma_g = C - np.outer(gbar, gbar)
    ev_c = np.maximum(np.linalg.eigvalsh(Sigma_g)[::-1], 0.0)
    for j in range(D - 1):
        assert eigvals[j] + 1e-12 >= ev_c[j] and ev_c[j] + 1e-12 >= eigvals[j + 1], f"Weyl failed at j={j}"

    # Theorem 1(a): Exact Infinitesimal Metamer-Violation Law + Ky Fan optimality
    eps = 1e-4
    Delta = rng.standard_normal((N, D)) * eps
    f0 = F_sub(X)
    var_iso = np.mean((F_sub(X + Delta) - f0) ** 2)
    max_taylor_err = 0.0
    for k in [1, 2, 4, 8, 12, 16]:
        Uk = eigvecs[:, :k]
        Delta_perp = Delta - (Delta @ Uk) @ Uk.T
        var_perp = np.mean((F_sub(X + Delta_perp) - f0) ** 2)
        exact_perp = np.mean(((G * Delta_perp).sum(axis=1)) ** 2)
        exact_iso = np.mean(((G * Delta).sum(axis=1)) ** 2)
        rel_taylor = abs(var_perp - exact_perp) / (exact_iso + 1e-30)
        max_taylor_err = max(max_taylor_err, rel_taylor)
        assert abs(var_perp / var_iso - (1.0 - E_k[k - 1])) < 0.008, f"Metamer ratio mismatch at k={k}"
        if k < M:
            Qr, _ = np.linalg.qr(rng.standard_normal((D, k)))
            leak_rand = np.trace((np.eye(D) - Qr @ Qr.T) @ C) / np.trace(C)
            assert leak_rand > (1.0 - E_k[k - 1]) + 1e-6, "Ky Fan optimality violated"
    assert max_taylor_err < 1e-5, f"Taylor error too large: {max_taylor_err}"

    # Theorem 1(b): Exact Pythagorean lower bound on gradient error for fitted RBF KRR readout
    U2 = eigvecs[:, :2]
    Z_tr, y_tr = X[:800] @ U2, f0[:800]
    Z_te, y_te, G_te = X[800:1000] @ U2, f0[800:1000], G[800:1000]
    cv_idx = np.arange(450)
    cv_folds = np.arange(450) % 3
    yp_sub, _, _, grad_z_sub = hc.fit_krr_cv(
        Z_tr, y_tr, Z_te, cv_idx, cv_folds, kernel="rbf", gammas=(0.05, 0.2, 0.8), alphas=(1e-5, 1e-3), return_model=True
    )
    G_hat_sub = grad_z_sub @ U2.T
    tot_gte = float(np.sum(G_te ** 2))
    nrmse2_sub = float(np.sum((G_te - G_hat_sub) ** 2)) / tot_gte
    in_sub_err2 = float(np.sum(((G_te @ U2) - grad_z_sub) ** 2)) / tot_gte
    orth_leak2 = 1.0 - float(np.sum((G_te @ U2) ** 2)) / tot_gte
    assert abs(nrmse2_sub - (in_sub_err2 + orth_leak2)) < 1e-12, "Pythagorean decomposition identity failed"
    assert nrmse2_sub >= orth_leak2 - 1e-12, "Pythagorean lower bound violated"

    # Theorem 1(c): Poincare upper bound on Gaussian conditional fibers
    Sigma_x = np.cov(X, rowvar=False)
    for k in [2, 4, 8]:
        Uk = eigvecs[:, :k]
        S_pp = Uk.T @ Sigma_x @ Uk
        S_xp = Sigma_x @ Uk
        Sigma_cond = 0.5 * ((Sigma_x - S_xp @ np.linalg.solve(S_pp, S_xp.T)) + (Sigma_x - S_xp @ np.linalg.solve(S_pp, S_xp.T)).T)
        ev_sc, evec_sc = np.linalg.eigh(Sigma_cond)
        ev_sc = np.maximum(ev_sc, 0.0)
        C_P = float(ev_sc[-1])
        L_cond = evec_sc * np.sqrt(ev_sc)[None, :]
        n_fib, m_fib = 400, 32
        X_mean_fib = (X[:n_fib] @ Uk) @ np.linalg.solve(S_pp, S_xp.T)
        Z_fib = rng.standard_normal((n_fib, m_fib, D)) @ L_cond.T
        F_fib = F_sub(X_mean_fib[:, None, :] + Z_fib)
        cond_var = float(np.mean(np.var(F_fib, axis=1, ddof=1)))
        poincare_ub = C_P * float(np.sum(eigvals[k:]))
        assert cond_var <= poincare_ub * 1.05, f"Poincare bound check failed at k={k}: {cond_var} vs {poincare_ub}"

    print(
        f"  PASS (Thm 1 & 2): rank(C)={rank_C}, E2={E_k[1]:.4f}, 1-E2={1 - E_k[1]:.4f}, "
        f"max_Taylor_err={max_taylor_err:.2e}, KRR_sub_R2(2)={hc.r2_score(y_te, yp_sub):.4f}, "
        f"Pythagorean nrmse2={nrmse2_sub:.4f} >= leak={orth_leak2:.4f}; Weyl, Ky Fan, Poincare verified."
    )

    # -----------------------------------------------------------------------
    # Proposition 3 (Counterexample to necessity of high E_2 for response R^2):
    # F(x) = x_1 + 0.01 * sum_{j=2..21} sin(1000 x_j),  x ~ N(0, I_21)
    # -----------------------------------------------------------------------
    rng_ce = np.random.default_rng(2026)
    N_ce, D_ce = 100000, 21
    eps_amp, omega = 0.01, 1000.0
    X_ce = rng_ce.standard_normal((N_ce, D_ce))
    F_ce = X_ce[:, 0] + eps_amp * np.sum(np.sin(omega * X_ce[:, 1:]), axis=1)
    # Exact analytic values (up to O(exp(-omega^2/2)) ~ 0):
    r2_1d_exact = 1.0 / (1.0 + 20.0 * (eps_amp ** 2) / 2.0)  # 1000 / 1001 = 0.999000999...
    e2_exact = (2.0 * 50.0) / (1.0 + 20.0 * 50.0)            # 100 / 1001 = 0.0999000999...
    v2_cent_exact = (2.0 * 50.0) / (20.0 * 50.0)             # 100 / 1000 = 0.1000
    leak_x1_exact = (20.0 * 50.0) / (1.0 + 20.0 * 50.0)      # 1000 / 1001 = 0.999000999...

    r2_1d_emp = hc.r2_score(F_ce, X_ce[:, 0])
    G_ce = np.empty_like(X_ce)
    G_ce[:, 0] = 1.0
    G_ce[:, 1:] = (eps_amp * omega) * np.cos(omega * X_ce[:, 1:])
    C_ce = (G_ce.T @ G_ce) / N_ce
    ev_ce, evec_ce = np.linalg.eigh(C_ce)
    ev_ce = ev_ce[::-1]
    evec_ce = evec_ce[:, ::-1]
    e2_emp = float((ev_ce[0] + ev_ce[1]) / np.sum(ev_ce))
    gbar_ce = G_ce.mean(axis=0)
    ev_ce_c = np.linalg.eigvalsh(C_ce - np.outer(gbar_ce, gbar_ce))[::-1]
    v2_cent_emp = float((ev_ce_c[0] + ev_ce_c[1]) / np.sum(ev_ce_c))

    # Check that e_1 aligns with the SMALLEST eigenvector of C_ce
    e1_align_smallest = abs(float(evec_ce[0, -1]))
    # Check infinitesimal metamer leakage of the 1D predictor F_hat(x) = x_1
    leak_x1_emp = float(np.sum(G_ce[:, 1:] ** 2) / np.sum(G_ce ** 2))
    # Poincare upper bound (C_P = 1 for standard Gaussian) holds loosely: MSE = 0.001 <= 1000
    mse_1d_emp = float(np.mean((F_ce - X_ce[:, 0]) ** 2))
    poincare_ub_ce = float(np.sum(np.mean(G_ce[:, 1:] ** 2, axis=0)))

    assert abs(r2_1d_emp - r2_1d_exact) < 5e-4, f"Counterexample R^2 mismatch: {r2_1d_emp} vs {r2_1d_exact}"
    # Note: 20-fold degenerate eigenvalues lambda_1=...=lambda_20=50 exhibit O(sqrt(20/N)) Marchenko-Pastur
    # upward spread on the top-2 empirical eigenvalues (~+0.0024 at N=1e5); verify both E_2 and entrywise C_ce.
    assert abs(e2_emp - e2_exact) < 5e-3, f"Counterexample E_2 mismatch: {e2_emp} vs {e2_exact}"
    assert abs(v2_cent_emp - v2_cent_exact) < 5e-3, f"Counterexample V_2 mismatch: {v2_cent_emp} vs {v2_cent_exact}"
    C_ce_exact = np.diag([1.0] + [50.0] * 20)
    assert np.max(np.abs(C_ce - C_ce_exact)) / 50.0 < 0.02, "Counterexample matrix C_ce mismatch"
    assert e1_align_smallest > 0.999, f"Expected e_1 to be smallest eigenvector, got |<e_1, u_21>|={e1_align_smallest}"
    assert abs(leak_x1_emp - leak_x1_exact) < 5e-4, f"Counterexample metamer leakage mismatch: {leak_x1_emp}"
    assert mse_1d_emp <= poincare_ub_ce and poincare_ub_ce / mse_1d_emp > 5e5
    print(
        f"  PASS (Prop 3 Counterexample): 1D R^2={r2_1d_emp:.6f} (exact {r2_1d_exact:.6f}), "
        f"E_2(C)={e2_emp:.4f} (exact {e2_exact:.4f}), V_2(Sigma_g)={v2_cent_emp:.4f}, "
        f"|<e_1, u_21>|={e1_align_smallest:.6f}, 1D metamer leakage={leak_x1_emp:.6f}, "
        f"Poincare MSE={mse_1d_emp:.4e} <= UB={poincare_ub_ce:.1f}."
    )


# ---------------------------------------------------------------------------
# SUITES 2 & 3: Pure-NumPy Hoefling CNN Checks + Real-CNN Theorem 1 Check
# ---------------------------------------------------------------------------
def _find_input_file(cli_path, candidates):
    if cli_path is not None:
        return cli_path if os.path.exists(cli_path) else None
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


def run_suites2_and_3(ckpt_arg, stim_arg):
    # Always verify pure-SciPy KRR analytic gradient against central FD (offline, no external files)
    rng_k = np.random.default_rng(1)
    Z_tr = rng_k.standard_normal((200, 4))
    y_tr = np.sin(Z_tr[:, 0]) + 0.5 * Z_tr[:, 1] ** 2 - 0.3 * Z_tr[:, 2] * Z_tr[:, 3]
    Z_te = rng_k.standard_normal((5, 4))
    cv_idx = np.arange(150)
    cv_folds = np.arange(150) % 3
    _, _, _, grad_z = hc.fit_krr_cv(
        Z_tr, y_tr, Z_te, cv_idx, cv_folds, kernel="rbf", gammas=(0.3,), alphas=(1e-3,), return_model=True
    )
    fd_g = np.zeros_like(grad_z)
    eps_k = 1e-6
    for d_i in range(4):
        Zp = Z_te.copy()
        Zp[:, d_i] += eps_k
        Zm = Z_te.copy()
        Zm[:, d_i] -= eps_k
        pp, _, _ = hc.fit_krr_cv(Z_tr, y_tr, Zp, cv_idx, cv_folds, kernel="rbf", gammas=(0.3,), alphas=(1e-3,))
        pm, _, _ = hc.fit_krr_cv(Z_tr, y_tr, Zm, cv_idx, cv_folds, kernel="rbf", gammas=(0.3,), alphas=(1e-3,))
        fd_g[:, d_i] = (pp - pm) / (2.0 * eps_k)
    krr_fd_err = float(np.max(np.abs(grad_z - fd_g)))
    assert krr_fd_err < 1e-6, f"KRR analytic gradient FD check failed: {krr_fd_err}"

    ckpt = _find_input_file(
        ckpt_arg,
        [
            os.path.join(SCRIPT_DIR, "hoefling_low_res.ckpt"),
            os.path.join(SCRIPT_DIR, "hoefling_2024_cnn_low_res.ckpt"),
            "/workspace/work/PC-009635/hoefling_low_res.ckpt",
        ],
    )
    stim = _find_input_file(
        stim_arg,
        [
            os.path.join(SCRIPT_DIR, "hoefling_stim_18x16.zip"),
            os.path.join(SCRIPT_DIR, "rgc_natstim_18x16_joint_normalized_2024-01-11.zip"),
            "/workspace/work/PC-009635/hoefling_stim_18x16.zip",
        ],
    )
    if not (ckpt and stim):
        print(
            f"[Suites 2-3] Pure-SciPy KRR gradient FD err={krr_fd_err:.2e}. "
            "Checkpoint/stimulus files not present locally; skipping live CNN reload "
            "(Suites 1 & 4 still enforce all mathematical and census invariants).\n"
            "  To download the public OpenRetina checkpoint and natural stimuli from Hugging Face\n"
            "  (open-retina/open-retina) and rebuild census_results.npz from scratch (also enabling\n"
            "  live CNN Suites 2-3), run: python3 run_census.py --download"
        )
        return

    print("[Suite 2] Verifying pure-NumPy Hoefling 2024 CNN (naive 3D conv, static flash & 31-frame movie backprop)...")
    model = hc.load_hoefling_model(ckpt)
    assert len(model["b"]) == 3144, f"Expected 3144 neurons, got {len(model['b'])}"
    assert len(np.unique(model["groups"])) == 32, "Expected all 32 Baden RGC types"
    mean_perf = float(np.nanmean(model["perf"]))
    assert abs(mean_perf - 0.4916) < 0.002

    train_all, test_all = hc.load_stimuli(stim)
    fk = hc.precompute_flash(model, L_flash=12)

    # (a) Vectorized static flash vs naive direct 3D convolution
    x0 = train_all[:, 100, :, :].copy()
    h_naive = hc.forward_flash_naive_3d(model, x0, L_flash=12)
    h_seq, J_seq = hc.forward_and_jac_flash(model, fk, x0)
    naive_diff = float(np.max(np.abs(h_naive - h_seq)))
    assert naive_diff < 1e-13, f"Naive 3D conv mismatch: {naive_diff}"

    # (b) Static flash analytic Jacobian vs central FD
    idx_c = [0, 500, 1500, 2500]
    A_s, b_s = model["A"][idx_c], model["b"][idx_c]
    pre = h_seq @ A_s.T + b_s[None, :]
    sig = 1.0 / (1.0 + np.exp(-np.clip(pre, -30, 30)))
    g_an = np.einsum("tn,nc,tcd->nd", sig, A_s, J_seq) / 12.0
    rng = np.random.default_rng(0)
    v = rng.standard_normal((2, 18, 16))
    v /= np.linalg.norm(v)
    hp64, _ = hc.forward_and_jac_flash(model, fk, x0 + 1e-6 * v)
    hm64, _ = hc.forward_and_jac_flash(model, fk, x0 - 1e-6 * v)
    fp = np.log1p(np.exp(np.clip(hp64 @ A_s.T + b_s, -30, 30))).mean(axis=0)
    fm = np.log1p(np.exp(np.clip(hm64 @ A_s.T + b_s, -30, 30))).mean(axis=0)
    fd_flash = (fp - fm) / 2e-6
    an_flash = g_an @ v.ravel()
    flash_fd_err = float(np.max(np.abs(fd_flash - an_flash) / (np.abs(an_flash) + 1e-12)))
    assert flash_fd_err < 1e-5, f"Flash FD check failed: {flash_fd_err}"

    # (c) Continuous movie sequence conv vs single snippet & 31-frame reverse-mode 3D backprop vs central FD
    H_clip0 = hc.forward_movie_sequence(model, fk, train_all[:, 0:150])
    y_seq = np.log1p(np.exp(np.clip(H_clip0[50] @ A_s.T + b_s, -30, 30)))
    x_st = train_all[:, 50:81].copy()
    y_st, G_st = hc.movie_forward_and_grad(model, fk, x_st, A_s, b_s)
    movie_seq_diff = float(np.max(np.abs(y_seq - y_st)))
    assert movie_seq_diff < 1e-13, f"Movie sequence conv mismatch: {movie_seq_diff}"

    v_st = rng.standard_normal(x_st.shape)
    v_st /= np.linalg.norm(v_st)
    yp_st, _ = hc.movie_forward_and_grad(model, fk, x_st + 1e-6 * v_st, A_s, b_s)
    ym_st, _ = hc.movie_forward_and_grad(model, fk, x_st - 1e-6 * v_st, A_s, b_s)
    fd_movie = (yp_st - ym_st) / 2e-6
    an_movie = G_st.reshape(len(idx_c), -1) @ v_st.ravel()
    movie_fd_err = float(np.max(np.abs(fd_movie - an_movie) / (np.abs(an_movie) + 1e-12)))
    assert movie_fd_err < 1e-4, f"Movie backprop FD check failed: {movie_fd_err}"

    print(
        f"  PASS: 3,144 neurons across 32 Baden types loaded (mean r={mean_perf:.4f}); "
        f"naive-3D diff={naive_diff:.2e}, flash FD err={flash_fd_err:.2e}, "
        f"movie-seq diff={movie_seq_diff:.2e}, movie FD err={movie_fd_err:.2e}, KRR grad FD err={krr_fd_err:.2e}."
    )

    # Suite 3: Direct empirical verification of Theorem 1 on real CNN (G10 ON-OFF W3 & G24 ON alpha)
    # Using M_draws=16 isotropic draws chunked in batches of 100 for tight Monte Carlo convergence (~8s)
    print(
        "[Suite 3] Verifying Theorem 1 metamer-violation law directly on real Hoefling CNN "
        "(G10 ON-OFF W3 & G24 ON alpha, 40 train / 25 test frames, 16 isotropic draws)..."
    )
    groups, perf = model["groups"], model["perf"]
    ci_g10 = int(np.where(groups == 10)[0][np.argmax(np.nan_to_num(perf[groups == 10], nan=-1))])
    ci_g24 = int(np.where(groups == 24)[0][np.argmax(np.nan_to_num(perf[groups == 24], nan=-1))])
    A2 = model["A"][[ci_g10, ci_g24]].astype(np.float64)
    b2 = model["b"][[ci_g10, ci_g24]].astype(np.float64)

    idx_tr = np.linspace(0, train_all.shape[1] - 1, 40, dtype=int)
    idx_te = np.linspace(0, test_all.shape[1] - 1, 25, dtype=int)
    X_tr = train_all[:, idx_tr].transpose(1, 0, 2, 3)
    X_te = test_all[:, idx_te].transpose(1, 0, 2, 3)

    G_tr = np.zeros((2, 40, 576), dtype=np.float64)
    for s in range(40):
        hs, Js = hc.forward_and_jac_flash(model, fk, X_tr[s])
        sig_s = 1.0 / (1.0 + np.exp(-np.clip(hs @ A2.T + b2[None, :], -30, 30))) / 12.0
        G_tr[:, s, :] = np.einsum("tn,nc,tcd->nd", sig_s, A2, Js)

    G_te = np.zeros((2, 25, 576), dtype=np.float64)
    F_te = np.zeros((2, 25), dtype=np.float64)
    for s in range(25):
        hs, Js = hc.forward_and_jac_flash(model, fk, X_te[s])
        pre_s = hs @ A2.T + b2[None, :]
        F_te[:, s] = np.log1p(np.exp(np.clip(pre_s, -30, 30))).mean(axis=0)
        sig_s = 1.0 / (1.0 + np.exp(-np.clip(pre_s, -30, 30))) / 12.0
        G_te[:, s, :] = np.einsum("tn,nc,tcd->nd", sig_s, A2, Js)

    def _eval_batch_one(X_in, a_ci, b_ci, bs=100):
        out = np.empty(len(X_in), dtype=np.float64)
        for s0 in range(0, len(X_in), bs):
            H = hc.forward_flash_batch(model, fk, X_in[s0 : s0 + bs])
            p = np.einsum("blc,c->bl", H, a_ci) + b_ci
            out[s0 : s0 + len(H)] = np.where(p > 30, p, np.log1p(np.exp(np.minimum(p, 30)))).mean(axis=1)
        return out

    rng2 = np.random.default_rng(42)
    M_draws = 16
    deltas = rng2.standard_normal((M_draws, 25, 576)).astype(np.float32) * 1e-3
    X_iso = (X_te[None] + deltas.reshape(M_draws, 25, 2, 18, 16)).reshape(M_draws * 25, 2, 18, 16)
    # Forward X_iso ONCE and share across both cells!
    H_iso = np.concatenate(
        [hc.forward_flash_batch(model, fk, X_iso[s0 : s0 + 100]) for s0 in range(0, len(X_iso), 100)],
        axis=0,
    )

    max_diff = 0.0
    for j, name in enumerate(["G10 ON-OFF W3", "G24 ON alpha"]):
        _, _, Vt = np.linalg.svd(G_tr[j], full_matrices=False)
        a_ci, b_ci = A2[j].astype(np.float32), np.float32(b2[j])
        f0 = F_te[j]
        p_iso = np.einsum("blc,c->bl", H_iso, a_ci) + b_ci
        fp_iso = np.where(p_iso > 30, p_iso, np.log1p(np.exp(np.minimum(p_iso, 30)))).mean(axis=1).reshape(M_draws, 25)
        v_iso = float(np.mean((fp_iso - f0[None, :]) ** 2))
        for k in [2, 4, 8, 16]:
            Uk = Vt[:k].T.astype(np.float32)
            dp = deltas - (deltas @ Uk) @ Uk.T
            X_p = (X_te[None] + dp.reshape(M_draws, 25, 2, 18, 16)).reshape(M_draws * 25, 2, 18, 16)
            fp_p = _eval_batch_one(X_p, a_ci, b_ci, bs=100).reshape(M_draws, 25)
            emp = float(np.mean((fp_p - f0[None, :]) ** 2)) / (v_iso + 1e-30)
            th = 1.0 - float(np.sum((G_te[j] @ Uk.astype(np.float64)) ** 2) / (np.sum(G_te[j] ** 2) + 1e-30))
            diff = abs(emp - th)
            max_diff = max(max_diff, diff)
            assert diff < 0.015, f"Theorem 1 real-CNN mismatch for {name} k={k}: emp={emp:.4f} vs th={th:.4f}"
            print(f"  {name:<15} k={k:2d}: empirical={emp:.4f} vs theory (1-E_k)={th:.4f} (|diff|={diff:.4f})")
    print(f"  PASS: Theorem 1 real-CNN metamer-violation law verified across k in {{2,4,8,16}} (max |diff|={max_diff:.4f}).")


# ---------------------------------------------------------------------------
# SUITE 4: Full 32-Type Census, KRR Readout, Regimes & Movies from census_results.npz
# ---------------------------------------------------------------------------
def classify_regime(kr95, kg05):
    """
    Single uniform regime classification rule applied identically to all 32 types
    at the primary 5% tolerance (R^2_KRR >= 0.95 and gradient leakage 1 - E_{k,te} <= 0.05):
      - Regime A: k*_resp == 1 and k*_grad <= 2  (ultra-low-dimensional in BOTH response & gradient; k* = 2)
      - Regime B: k*_resp == 1 and k*_grad >= 3  (1D response, moderate gradient tail; k* = 3..5)
      - Regime C: k*_resp >= 2                   (multi-dimensional in BOTH response & gradient; k* = 4..6)
    """
    if kr95 == 1 and kg05 <= 2:
        return "A"
    if kr95 == 1 and kg05 >= 3:
        return "B"
    return "C"


def run_suite4_census(npz_arg):
    npz_path = _find_input_file(
        npz_arg,
        [
            os.path.join(SCRIPT_DIR, "census_results.npz"),
        ],
    )
    assert npz_path is not None, (
        "census_results.npz not found! Ship census_results.npz alongside verify.py or run `python3 run_census.py --download`."
    )
    print(f"[Suite 4] Reproducing Tables 1-3, KRR vs projection, regimes & tests from {npz_path}...")
    with np.load(npz_path) as d:
        groups = d["groups"]
        perf = d["perf"]
        E_te = d["E_te"]
        V2_cent = d["V2_cent"]
        d_PR = d["d_PR"]
        d_90 = d["d_90"]
        d_95 = d["d_95"]
        d_99 = d["d_99"]
        d_95_te = d["d_95_te"]
        d_97_te = d["d_97_te"]
        mean_frac = d["mean_frac"]

        sel_cells = d["sel_cells"]
        K_grid = d["K_grid"]
        R2_krr = d["R2_krr"]
        R2_proj = d["R2_proj"]
        R2_matern_k4 = d["R2_matern_k4"]
        grad_nrmse2_krr = d["grad_nrmse2_krr"]
        grad_cos_krr = d["grad_cos_krr"]
        grad_cos_sub = d["grad_cos_sub"]
        E_te_sel = d["E_te_sel"]

        m_groups = d["movie_groups"]
        m_cell_idx = d["movie_cell_idx"]
        m_perf = d["movie_perf"]
        m_E_te = d["movie_E_te"]
        m_dPR = d["movie_d_PR"]
        m_d90 = d["movie_d_90"]
        m_d95 = d["movie_d_95"]
        m_d95_te = d["movie_d_95_te"]
        m_R2 = d["movie_R2_krr"]
        m_K = d["movie_K_grid"]

    # Basic integrity checks
    assert len(groups) == 3144, f"Expected 3144 neurons, got {len(groups)}"
    assert len(np.unique(groups)) == 32, "Expected all 32 Baden types"
    m50 = perf >= 0.5
    assert int(np.sum(m50)) == 1654, f"Expected 1654 cells with r>=0.5, got {int(np.sum(m50))}"
    assert len(sel_cells) == 155, f"Expected 155 top-5/type cells, got {len(sel_cells)}"
    assert list(K_grid) == [1, 2, 3, 4, 5, 6, 8, 10, 12, 16]
    k_idx = {int(k): i for i, k in enumerate(K_grid)}

    # Check exact consistency between E_te_sel and E_te[sel_cells]
    for ki, k in enumerate(K_grid):
        assert np.max(np.abs(E_te_sel[:, ki] - E_te[sel_cells, int(k) - 1])) < 1e-5

    # Check Pythagorean gradient-error lower bound across ALL 1,550 (cell, k) fits!
    pyth_gap = grad_nrmse2_krr - (1.0 - E_te_sel)
    assert float(pyth_gap.min()) > -1e-6, f"Pythagorean bound violated: min gap={pyth_gap.min()}"
    print(
        f"  Pythagorean floor NRMSE^2_grad(KRR) >= 1 - E_{{k,te}} verified on all 1,550 (cell,k) fits "
        f"(min gap=+{pyth_gap.min():.4f}, median excess=+{np.median(pyth_gap):.4f})."
    )

    # Check G1-G14 (69 cells) benchmark against reviewer's independent check
    sel_g = groups[sel_cells]
    m_g14 = sel_g <= 14
    m_g15 = sel_g >= 15
    assert int(m_g14.sum()) == 69 and int(m_g15.sum()) == 86
    k4i = k_idx[4]
    g14_krr4 = float(np.median(R2_krr[m_g14, k4i]))
    g14_mat4 = float(np.median(R2_matern_k4[m_g14]))
    g14_proj4 = float(np.median(R2_proj[m_g14, k4i]))
    g14_mat4_min = min(float(np.median(R2_matern_k4[sel_g == g])) for g in range(1, 15))
    g14_krr4_min = min(float(np.median(R2_krr[sel_g == g, k4i])) for g in range(1, 15))
    assert g14_krr4 > 0.970 and g14_mat4 > 0.970 and g14_mat4_min >= 0.950
    assert abs(g14_proj4 - 0.859) < 0.005
    print(
        f"  G1-G14 (n=69) k=4 benchmark: RBF KRR med={g14_krr4:.4f} (min type={g14_krr4_min:.4f}), "
        f"Matern-3/2 KRR med={g14_mat4:.4f} (min type={g14_mat4_min:.4f}), "
        f"Proj med={g14_proj4:.4f}, 1-E_4 med={np.median(1 - E_te_sel[m_g14, k4i]):.4f}."
    )

    # Programmatic Table 1 (5 super-classes)
    g_cls = np.array([hc.SUPERCLASS_MAP[int(g)] for g in groups])
    sel_cls = np.array([hc.SUPERCLASS_MAP[int(g)] for g in sel_g])
    print("  Table 1 (Super-class medians [IQR]; gradient census on r>=0.5, readouts on top-5/type):")
    for c in hc.SUPERCLASS_ORDER:
        mc50 = (g_cls == c) & m50
        ms = sel_cls == c
        dpr_q25, dpr_q50, dpr_q75 = np.percentile(d_PR[mc50], [25, 50, 75])
        d95_q25, d95_q50, d95_q75 = np.percentile(d_95_te[mc50], [25, 50, 75])
        print(
            f"    {c:<17} N={int((g_cls==c).sum()):3d}({int(mc50.sum()):3d}) | "
            f"1-E1={np.median(1-E_te[mc50,0]):.3f} 1-E2={np.median(1-E_te[mc50,1]):.3f} "
            f"1-E4={np.median(1-E_te[mc50,3]):.3f} 1-E8={np.median(1-E_te[mc50,7]):.3f} "
            f"V2={np.median(V2_cent[mc50]):.3f} dPR={dpr_q50:.2f}[{dpr_q25:.2f}-{dpr_q75:.2f}] "
            f"d95te={d95_q50:.1f}[{d95_q25:.0f}-{d95_q75:.0f}] gbar2={np.median(mean_frac[mc50]):.2f} | "
            f"KRR(1,2,4,8)=({np.median(R2_krr[ms,k_idx[1]]):.3f},{np.median(R2_krr[ms,k_idx[2]]):.3f},"
            f"{np.median(R2_krr[ms,k_idx[4]]):.3f},{np.median(R2_krr[ms,k_idx[8]]):.3f}) | "
            f"Proj(2,4,8)=({np.median(R2_proj[ms,k_idx[2]]):.3f},{np.median(R2_proj[ms,k_idx[4]]):.3f},"
            f"{np.median(R2_proj[ms,k_idx[8]]):.3f})"
        )

    # Programmatic Table 2 & uniform regime classification across ALL 32 types
    print("  Table 2 (All 32 Baden types; uniform 95%/5% and 97%/3% rules):")
    regime_counts = {"A": [], "B": [], "C": []}
    for g in range(1, 33):
        mg = groups == g
        mg50 = mg & m50
        use = mg50 if int(mg50.sum()) >= 3 else mg
        ms = sel_g == g
        med_krr = np.median(R2_krr[ms], axis=0)
        med_proj = np.median(R2_proj[ms], axis=0)
        med_leak = 1.0 - np.median(E_te[use], axis=0)

        kr95 = int(K_grid[np.where(med_krr >= 0.95)[0][0]])
        kg05 = int(np.where(med_leak <= 0.05)[0][0] + 1)
        kstar95 = max(kr95, kg05)

        kr97 = int(K_grid[np.where(med_krr >= 0.97)[0][0]])
        kg03 = int(np.where(med_leak <= 0.03)[0][0] + 1)
        kstar97 = max(kr97, kg03)

        reg = classify_regime(kr95, kg05)
        regime_counts[reg].append((g, kr95, kg05, kstar95, kr97, kg03, kstar97))
        print(
            f"    G{g:2d} {hc.BADEN_NAMES[g]:<20} N={int(mg.sum()):3d}({int(mg50.sum()):3d}) "
            f"r={float(np.nanmedian(perf[mg])):.2f} | "
            f"L2={med_leak[1]:.3f} L4={med_leak[3]:.3f} L8={med_leak[7]:.3f} "
            f"V2={np.median(V2_cent[use]):.3f} dPR={np.median(d_PR[use]):.2f} | "
            f"KRR(1,2,4,8)=({med_krr[k_idx[1]]:.3f},{med_krr[k_idx[2]]:.3f},{med_krr[k_idx[4]]:.3f},{med_krr[k_idx[8]]:.3f}) "
            f"Proj(2,4,8)=({med_proj[k_idx[2]]:.3f},{med_proj[k_idx[4]]:.3f},{med_proj[k_idx[8]]:.3f}) | "
            f"95/05=({kr95},{kg05}->{kstar95}) 97/03=({kr97},{kg03}->{kstar97}) Reg={reg}"
        )

    assert len(regime_counts["A"]) == 12
    assert len(regime_counts["B"]) == 7
    assert len(regime_counts["C"]) == 13
    assert all(r[3] == 2 for r in regime_counts["A"])
    assert all(3 <= r[3] <= 5 for r in regime_counts["B"])
    assert all(4 <= r[3] <= 6 for r in regime_counts["C"])
    print(
        f"  Uniform 95%/5% regime partition across 32 types: "
        f"Regime A={len(regime_counts['A'])} types (k*=2), "
        f"Regime B={len(regime_counts['B'])} types (k*=3..5), "
        f"Regime C={len(regime_counts['C'])} types (k*=4..6; k*_97/03=6..8)."
    )

    # Statistical separations
    kw_h, kw_p = kruskal(*[d_PR[(g_cls == c) & m50] for c in hc.SUPERCLASS_ORDER])
    m_off = np.isin(g_cls, ["OFF", "ON-OFF"]) & m50
    m_on = np.isin(g_cls, ["Fast ON", "Slow ON", "Uncertain/Suppr."]) & m50
    _, p_dpr = mannwhitneyu(d_PR[m_off], d_PR[m_on], alternative="greater")
    _, p_d95 = mannwhitneyu(d_95[m_off], d_95[m_on], alternative="greater")
    _, p_l2 = mannwhitneyu(1.0 - E_te[m_off, 1], 1.0 - E_te[m_on, 1], alternative="greater")
    _, p_l4 = mannwhitneyu(1.0 - E_te[m_off, 3], 1.0 - E_te[m_on, 3], alternative="greater")
    _, p_krr1 = mannwhitneyu(R2_krr[m_g15, k_idx[1]], R2_krr[m_g14, k_idx[1]], alternative="greater")
    _, p_krr2 = mannwhitneyu(R2_krr[m_g15, k_idx[2]], R2_krr[m_g14, k_idx[2]], alternative="greater")
    _, p_krr4 = mannwhitneyu(R2_krr[m_g15, k_idx[4]], R2_krr[m_g14, k_idx[4]], alternative="greater")
    _, p_prj4 = mannwhitneyu(R2_proj[m_g15, k_idx[4]], R2_proj[m_g14, k_idx[4]], alternative="greater")

    assert kw_h > 485.0 and kw_p < 1e-100
    assert p_dpr < 1e-70 and p_l2 < 1e-100 and p_l4 < 1e-80
    assert p_krr1 < 1e-23 and p_krr2 < 1e-21 and p_krr4 < 1e-19
    print(
        f"  Statistical separations: KW d_PR H={kw_h:.2f} (p={kw_p:.2e}); "
        f"MWU OFF/ON-OFF vs ON/Suppr: 1-E2 p={p_l2:.2e}, 1-E4 p={p_l4:.2e}, "
        f"KRR(1) p={p_krr1:.2e}, KRR(2) p={p_krr2:.2e}, KRR(4) p={p_krr4:.2e}, Proj(4) p={p_prj4:.2e}."
    )

    # Table 3 Spatio-temporal movies
    mk_idx = {int(k): i for i, k in enumerate(m_K)}
    assert len(m_groups) == 9
    print("  Table 3 (9 spatio-temporal movie archetypes, D_ST=17,856 vs static D=576):")
    for i, g in enumerate(m_groups):
        ci = int(m_cell_idx[i])
        if int(g) in (24, 28, 32):
            assert m_E_te[i, 1] > 0.87 and m_R2[i, mk_idx[4]] > 0.96
        if int(g) in (5, 10, 12, 18):
            assert m_E_te[i, 1] < 0.70 and m_d95[i] >= 25
        d95te_str = f"{int(m_d95_te[i]):2d}" if int(m_d95_te[i]) <= 32 else ">32"
        print(
            f"    G{int(g):2d} {hc.BADEN_NAMES[int(g)]:<20} (r={m_perf[i]:.2f}) | "
            f"Stat: 1-E2={1-E_te[ci,1]:.3f} dPR={d_PR[ci]:.2f} d95={d_95[ci]:2d} | "
            f"Mov: 1-E2={1-m_E_te[i,1]:.3f} 1-E8={1-m_E_te[i,7]:.3f} 1-E16={1-m_E_te[i,15]:.3f} "
            f"dPR={m_dPR[i]:.2f} d90={m_d90[i]:2d} d95={m_d95[i]:2d} d95te={d95te_str} | "
            f"KRR(4,8,16,32)=({m_R2[i,mk_idx[4]]:.3f},{m_R2[i,mk_idx[8]]:.3f},"
            f"{m_R2[i,mk_idx[16]]:.3f},{m_R2[i,mk_idx[32]]:.3f})"
        )
    print("  PASS: Full 32-type census, KRR vs projection, uniform regimes, and movie invariants verified.")


def main():
    parser = argparse.ArgumentParser(description="Verify all PC-009635 theorems, CNN gradients, and 32-type census.")
    parser.add_argument("--ckpt", default=None, help="Optional path to hoefling_low_res.ckpt")
    parser.add_argument("--stim", default=None, help="Optional path to hoefling_stim_18x16.zip")
    parser.add_argument("--npz", default=None, help="Optional path to census_results.npz")
    args = parser.parse_args()

    t0 = time.time()
    run_suite1_theorems()
    run_suites2_and_3(args.ckpt, args.stim)
    run_suite4_census(args.npz)
    print(f"\nALL PC-009635 VERIFICATION SUITES PASSED in {time.time() - t0:.2f}s.")


if __name__ == "__main__":
    main()
