#!/usr/bin/env python3
"""
Production script for Physics Commons PC-009635:
Generates the complete 32-type mouse RGC active-subspace census, held-out
RBF Kernel Ridge Regression (KRR) readout vs direct-projection R^2(k) and
gradient-alignment benchmarks, and continuous 31-frame spatio-temporal
natural-movie analysis, saving all per-cell outputs to `census_results.npz`.

Dependencies: Python stdlib, numpy, scipy only (no PyTorch/sklearn required).

Public inputs (OpenRetina / Hoefling et al. 2024 on Hugging Face):
  - Checkpoint: https://huggingface.co/datasets/open-retina/open-retina/resolve/main/model_checkpoints/2026-03-09/hoefling_2024_cnn_low_res.ckpt
  - Stimuli:    https://huggingface.co/datasets/open-retina/open-retina/resolve/main/euler_lab/hoefling_2024/stimuli/rgc_natstim_18x16_joint_normalized_2024-01-11.zip

Standalone regeneration from scratch:
  python3 run_census.py --download
(Downloads both public files into the script directory if absent and rebuilds
`census_results.npz` in the script directory; override paths via --ckpt/--stim/--out.)
"""
import os

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import argparse
import sys
import time
import urllib.request
from concurrent.futures import ProcessPoolExecutor
import numpy as np

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from hoefling_cnn import (
    MOVIE_ARCHETYPE_GROUPS,
    eval_flash_responses,
    fit_krr_cv,
    forward_and_jac_flash,
    forward_flash_batch,
    forward_movie_sequence,
    load_hoefling_model,
    load_stimuli,
    movie_forward_and_grad,
    precompute_flash,
    r2_score,
)

CKPT_URL = (
    "https://huggingface.co/datasets/open-retina/open-retina/resolve/main/"
    "model_checkpoints/2026-03-09/hoefling_2024_cnn_low_res.ckpt"
)
STIM_URL = (
    "https://huggingface.co/datasets/open-retina/open-retina/resolve/main/"
    "euler_lab/hoefling_2024/stimuli/rgc_natstim_18x16_joint_normalized_2024-01-11.zip"
)

K_GRID = np.array([1, 2, 3, 4, 5, 6, 8, 10, 12, 16], dtype=np.int32)
MOVIE_K_GRID = np.array([1, 2, 4, 8, 12, 16, 24, 32], dtype=np.int32)
MAX_E_K = 64

# Globals shared via copy-on-write fork for worker pools
_G_MODEL = None
_G_FK = None
_G_X_TR3000_F = None
_G_X_TE90_F = None
_G_X_MEAN3000 = None
_G_CV_IDX = None
_G_CV_FOLDS = None
_G_Y_TR3000 = None
_G_Y_TE90 = None
_G_G_TR_SEL = None
_G_G_TE_SEL = None
_G_A_SEL = None
_G_B_SEL = None
_G_MOVIE_Z_TR = None
_G_MOVIE_Z_TE = None
_G_MOVIE_Y_TR = None
_G_MOVIE_Y_TE = None
_G_MOVIE_CV_IDX = None
_G_MOVIE_CV_FOLDS = None


def _ensure_file(path, url, allow_download):
    if os.path.exists(path):
        return path
    if not allow_download:
        raise FileNotFoundError(
            f"Required input file not found: {path}.\n"
            f"Run `python3 {os.path.basename(__file__)} --download` to fetch from Hugging Face ({url}), "
            f"or pass --ckpt/--stim pointing to local copies."
        )
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    print(f"Downloading {url} -> {path} ...")
    urllib.request.urlretrieve(url, path)
    return path


def _svd_batch_worker(args):
    """Compute active-subspace spectrum and out-of-sample E_k for a batch of neurons."""
    G_tr_b, G_te_b = args  # float64 (B, 180, 576), (B, 90, 576)
    B = G_tr_b.shape[0]
    E_tr = np.empty((B, MAX_E_K), dtype=np.float32)
    E_te = np.empty((B, MAX_E_K), dtype=np.float32)
    V2_cent = np.empty(B, dtype=np.float32)
    V2_cent_te = np.empty(B, dtype=np.float32)
    d_PR = np.empty(B, dtype=np.float32)
    d_90 = np.empty(B, dtype=np.int16)
    d_95 = np.empty(B, dtype=np.int16)
    d_97 = np.empty(B, dtype=np.int16)
    d_99 = np.empty(B, dtype=np.int16)
    d_90_te = np.empty(B, dtype=np.int16)
    d_95_te = np.empty(B, dtype=np.int16)
    d_97_te = np.empty(B, dtype=np.int16)
    mean_frac = np.empty(B, dtype=np.float32)
    eigvals_top32 = np.empty((B, 32), dtype=np.float32)

    for i in range(B):
        gtr = G_tr_b[i]
        gte = G_te_b[i]
        _, svals, Vt = np.linalg.svd(gtr, full_matrices=False)
        lam = svals ** 2
        tot_tr = float(np.sum(lam)) + 1e-30
        cum_tr = np.cumsum(lam) / tot_tr
        E_tr[i] = cum_tr[:MAX_E_K].astype(np.float32)
        eigvals_top32[i] = (lam[:32] / tot_tr).astype(np.float32)

        d_PR[i] = float((tot_tr ** 2) / (float(np.sum(lam ** 2)) + 1e-30))
        d_90[i] = int(np.searchsorted(cum_tr, 0.90) + 1)
        d_95[i] = int(np.searchsorted(cum_tr, 0.95) + 1)
        d_97[i] = int(np.searchsorted(cum_tr, 0.97) + 1)
        d_99[i] = int(np.searchsorted(cum_tr, 0.99) + 1)

        # Out-of-sample active-subspace energy for k = 1..MAX_E_K
        proj_te = gte @ Vt[:MAX_E_K].T  # (90, MAX_E_K)
        e_per_mode_te = np.sum(proj_te ** 2, axis=0)
        tot_te = float(np.sum(gte ** 2)) + 1e-30
        cum_te = np.cumsum(e_per_mode_te) / tot_te
        E_te[i] = cum_te.astype(np.float32)
        d_90_te[i] = int(np.searchsorted(cum_te, 0.90) + 1) if cum_te[-1] >= 0.90 else MAX_E_K + 1
        d_95_te[i] = int(np.searchsorted(cum_te, 0.95) + 1) if cum_te[-1] >= 0.95 else MAX_E_K + 1
        d_97_te[i] = int(np.searchsorted(cum_te, 0.97) + 1) if cum_te[-1] >= 0.97 else MAX_E_K + 1

        # Centered LSTA PCA (Goldin et al. 2022 comparison)
        gbar = gtr.mean(axis=0)
        mean_frac[i] = float(np.sum(gbar ** 2) / (tot_tr / gtr.shape[0]))
        gtr_c = gtr - gbar[None, :]
        _, sc, Vtc = np.linalg.svd(gtr_c, full_matrices=False)
        lc = sc ** 2
        V2_cent[i] = float((lc[0] + lc[1]) / (float(np.sum(lc)) + 1e-30))
        gte_c = gte - gbar[None, :]
        V2_cent_te[i] = float(np.sum((gte_c @ Vtc[:2].T) ** 2) / (float(np.sum(gte_c ** 2)) + 1e-30))

    return (
        E_tr,
        E_te,
        V2_cent,
        V2_cent_te,
        d_PR,
        d_90,
        d_95,
        d_97,
        d_99,
        d_90_te,
        d_95_te,
        d_97_te,
        mean_frac,
        eigvals_top32,
    )


def _readout_cell_worker(i):
    """Evaluate RBF KRR readout, KRR gradient alignment, Matern-3/2 k=4 check, and direct projection for cell i."""
    G_tr_i = _G_G_TR_SEL[i]
    G_te_i = _G_G_TE_SEL[i]
    y_tr_i = _G_Y_TR3000[:, i]
    y_te_i = _G_Y_TE90[:, i]
    a_i = _G_A_SEL[i].astype(np.float32)
    b_i = np.float32(_G_B_SEL[i])

    _, _, Vt = np.linalg.svd(G_tr_i, full_matrices=False)
    tot_g_te = float(np.sum(G_te_i ** 2)) + 1e-30
    g_te_norms = np.linalg.norm(G_te_i, axis=1) + 1e-30
    Xc_te = _G_X_TE90_F - _G_X_MEAN3000[None, :]

    n_k = len(K_GRID)
    r2_krr = np.empty(n_k, dtype=np.float32)
    r2_proj = np.empty(n_k, dtype=np.float32)
    grad_nrmse2 = np.empty(n_k, dtype=np.float32)
    grad_cos_krr = np.empty(n_k, dtype=np.float32)
    grad_cos_sub = np.empty(n_k, dtype=np.float32)
    e_te_sel = np.empty(n_k, dtype=np.float32)
    best_g = np.empty(n_k, dtype=np.float32)
    best_a = np.empty(n_k, dtype=np.float32)
    r2_matern_k4 = np.float32(np.nan)

    for ki, k in enumerate(K_GRID):
        k = int(k)
        Uk = Vt[:k].T  # (576, k)
        # Out-of-sample subspace energy & subspace-projection cosine
        G_te_proj_coords = G_te_i @ Uk  # (90, k)
        e_te_sel[ki] = float(np.sum(G_te_proj_coords ** 2) / tot_g_te)
        grad_cos_sub[ki] = float(np.mean(np.linalg.norm(G_te_proj_coords, axis=1) / g_te_norms))

        # Direct zero-retraining projection x^{(k)} = x_mean + U_k U_k^T (x - x_mean)
        X_proj = (_G_X_MEAN3000[None, :] + (Xc_te @ Uk) @ Uk.T).reshape(90, 2, 18, 16)
        H_p = forward_flash_batch(_G_MODEL, _G_FK, X_proj)
        pre_p = np.einsum("blc,c->bl", H_p, a_i) + b_i
        y_proj = np.where(pre_p > 30.0, pre_p, np.log1p(np.exp(np.minimum(pre_p, 30.0)))).mean(axis=1)
        r2_proj[ki] = r2_score(y_te_i, y_proj)

        # Fitted RBF KRR readout on 3,000 training frames (clip-blocked 3-fold CV)
        Z_tr = _G_X_TR3000_F @ Uk
        Z_te = _G_X_TE90_F @ Uk
        y_pred, g_opt, a_opt, grad_z = fit_krr_cv(
            Z_tr, y_tr_i, Z_te, _G_CV_IDX, _G_CV_FOLDS, kernel="rbf", return_model=True
        )
        r2_krr[ki] = r2_score(y_te_i, y_pred)
        best_g[ki] = g_opt
        best_a[ki] = a_opt

        # Analytic gradient of fitted KRR readout in input pixel space: G_hat = grad_z @ Uk^T
        # Exact Pythagorean decomposition: ||G_te - G_hat||^2 = ||G_te @ Uk - grad_z||^2 + ||Q_k G_te||^2
        G_hat = grad_z @ Uk.T  # (90, 576)
        err2 = float(np.sum((G_te_i - G_hat) ** 2))
        grad_nrmse2[ki] = err2 / tot_g_te
        ghat_norms = np.linalg.norm(G_hat, axis=1) + 1e-30
        grad_cos_krr[ki] = float(np.mean(np.sum(G_te_i * G_hat, axis=1) / (g_te_norms * ghat_norms)))

        # Kernel robustness cross-check at k=4 (Matern-3/2)
        if k == 4:
            y_pred_m, _, _ = fit_krr_cv(
                Z_tr, y_tr_i, Z_te, _G_CV_IDX, _G_CV_FOLDS, kernel="matern32", return_model=False
            )
            r2_matern_k4 = np.float32(r2_score(y_te_i, y_pred_m))

    return i, r2_krr, r2_proj, grad_nrmse2, grad_cos_krr, grad_cos_sub, e_te_sel, best_g, best_a, r2_matern_k4


def _movie_krr_worker(args):
    """Evaluate movie RBF KRR readout for one archetype cell and one k."""
    arch_i, ki, k = args
    Z_tr = _G_MOVIE_Z_TR[arch_i, :, :k]
    Z_te = _G_MOVIE_Z_TE[arch_i, :, :k]
    y_tr = _G_MOVIE_Y_TR[:, arch_i]
    y_te = _G_MOVIE_Y_TE[:, arch_i]
    y_pred, g_opt, a_opt = fit_krr_cv(
        Z_tr, y_tr, Z_te, _G_MOVIE_CV_IDX, _G_MOVIE_CV_FOLDS, kernel="rbf", return_model=False
    )
    return arch_i, ki, r2_score(y_te, y_pred), g_opt, a_opt


def _jacobian_chunk_worker(X_chunk):
    """Compute core forward + Jacobian for a chunk of static images."""
    n = X_chunk.shape[0]
    h_arr = np.empty((n, 12, 128), dtype=np.float32)
    J_arr = np.empty((n, 12, 128, 576), dtype=np.float32)
    for idx in range(n):
        hs, Js = forward_and_jac_flash(_G_MODEL, _G_FK, X_chunk[idx])
        h_arr[idx] = hs.astype(np.float32)
        J_arr[idx] = Js.astype(np.float32)
    return h_arr, J_arr


def _movie_grad_chunk_worker(args):
    """Compute reverse-mode 3D movie gradients for a chunk of 31-frame snippets."""
    snippets, A_arch, b_arch = args
    n_c = len(b_arch)
    n_s = len(snippets)
    G_chunk = np.empty((n_c, n_s, 17856), dtype=np.float32)
    for s in range(n_s):
        _, Gs = movie_forward_and_grad(_G_MODEL, _G_FK, snippets[s], A_arch, b_arch)
        G_chunk[:, s, :] = Gs.reshape(n_c, -1).astype(np.float32)
    return G_chunk


def compute_neuron_grads(h_arr, J_arr, A_sub, b_sub):
    """Contract per-frame core Jacobians with per-neuron readout weights."""
    S = h_arr.shape[0]
    N_c = len(b_sub)
    A32 = A_sub.astype(np.float32)
    b32 = b_sub.astype(np.float32)
    pre = np.einsum("stc,nc->stn", h_arr, A32) + b32[None, None, :]
    sig = (1.0 / (1.0 + np.exp(-np.clip(pre, -30.0, 30.0)))) / 12.0
    G = np.empty((N_c, S, 576), dtype=np.float64)
    for s in range(S):
        W_tc = (sig[s].T[:, :, None] * A32[:, None, :]).reshape(N_c, 12 * 128)
        G[:, s, :] = (W_tc @ J_arr[s].reshape(12 * 128, 576)).astype(np.float64)
    return G


def main():
    global _G_MODEL, _G_FK, _G_X_TR3000_F, _G_X_TE90_F, _G_X_MEAN3000
    global _G_CV_IDX, _G_CV_FOLDS, _G_Y_TR3000, _G_Y_TE90
    global _G_G_TR_SEL, _G_G_TE_SEL, _G_A_SEL, _G_B_SEL
    global _G_MOVIE_Z_TR, _G_MOVIE_Z_TE, _G_MOVIE_Y_TR, _G_MOVIE_Y_TE
    global _G_MOVIE_CV_IDX, _G_MOVIE_CV_FOLDS

    default_workers = min(4, os.cpu_count() or 1)
    parser = argparse.ArgumentParser(
        description="Run full PC-009635 32-type RGC census, KRR readout, and movie analysis."
    )
    parser.add_argument(
        "--ckpt",
        default=os.path.join(SCRIPT_DIR, "hoefling_low_res.ckpt"),
        help="Path to Hoefling 2024 OpenRetina checkpoint (default: <script_dir>/hoefling_low_res.ckpt).",
    )
    parser.add_argument(
        "--stim",
        default=os.path.join(SCRIPT_DIR, "hoefling_stim_18x16.zip"),
        help="Path to 18x16 natural movie zip archive (default: <script_dir>/hoefling_stim_18x16.zip).",
    )
    parser.add_argument(
        "--out",
        default=os.path.join(SCRIPT_DIR, "census_results.npz"),
        help="Output .npz archive path (default: <script_dir>/census_results.npz).",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=default_workers,
        help=f"Worker processes (default: {default_workers}, capped at <=32).",
    )
    parser.add_argument(
        "--download",
        action="store_true",
        help="Download public OpenRetina checkpoint & stimuli from Hugging Face if absent.",
    )
    args = parser.parse_args()

    workers = max(1, min(args.workers, 32))
    t_start = time.time()

    ckpt_path = _ensure_file(args.ckpt, CKPT_URL, args.download)
    stim_path = _ensure_file(args.stim, STIM_URL, args.download)

    print(f"[1/4] Loading Hoefling 2024 CNN & natural stimuli (workers={workers})...")
    model = load_hoefling_model(ckpt_path)
    fk = precompute_flash(model, L_flash=12)
    train_all, test_all = load_stimuli(stim_path)
    _G_MODEL = model
    _G_FK = fk

    groups = model["groups"].astype(np.int32)
    perf = model["perf"].astype(np.float32)
    A = model["A"]
    b = model["b"]
    n_cells = len(b)
    print(f"  Loaded {n_cells} RGCs across {len(np.unique(groups))} Baden types; train={train_all.shape}, test={test_all.shape}.")

    # -----------------------------------------------------------------------
    # PART A: Full 3,144-neuron static-flash active-subspace gradient census
    # -----------------------------------------------------------------------
    print("[2/4] Running full 3,144-neuron static-flash active-subspace census (180 train / 90 test frames)...")
    t_a = time.time()
    idx_tr180 = np.linspace(0, train_all.shape[1] - 1, 180, dtype=int)
    idx_te90 = np.linspace(0, test_all.shape[1] - 1, 90, dtype=int)
    X_tr180 = train_all[:, idx_tr180].transpose(1, 0, 2, 3)
    X_te90 = test_all[:, idx_te90].transpose(1, 0, 2, 3)

    # Parallelize core Jacobians across chunks
    tr_chunks = np.array_split(X_tr180, min(workers, 18))
    te_chunks = np.array_split(X_te90, min(workers, 9))
    with ProcessPoolExecutor(max_workers=workers) as ex:
        tr_res = list(ex.map(_jacobian_chunk_worker, tr_chunks))
        te_res = list(ex.map(_jacobian_chunk_worker, te_chunks))
    h_tr180 = np.concatenate([r[0] for r in tr_res], axis=0)
    J_tr180 = np.concatenate([r[1] for r in tr_res], axis=0)
    h_te90 = np.concatenate([r[0] for r in te_res], axis=0)
    J_te90 = np.concatenate([r[1] for r in te_res], axis=0)
    print(f"  Computed core Jacobians for 180+90 frames in {time.time() - t_a:.2f}s.")

    # Select top-5 highest-r cells per Baden type (155 cells across 32 types; G6 has 4, G16 has 1)
    sel_cells = []
    for g in range(1, 33):
        mg = np.where(groups == g)[0]
        order = mg[np.argsort(-np.nan_to_num(perf[mg], nan=-1.0))]
        sel_cells.extend(order[:5].tolist())
    sel_cells = np.array(sel_cells, dtype=np.int32)
    sel_pos = {int(ci): idx for idx, ci in enumerate(sel_cells)}

    G_tr_sel = np.empty((len(sel_cells), 180, 576), dtype=np.float64)
    G_te_sel = np.empty((len(sel_cells), 90, 576), dtype=np.float64)

    E_tr = np.empty((n_cells, MAX_E_K), dtype=np.float32)
    E_te = np.empty((n_cells, MAX_E_K), dtype=np.float32)
    V2_cent = np.empty(n_cells, dtype=np.float32)
    V2_cent_te = np.empty(n_cells, dtype=np.float32)
    d_PR = np.empty(n_cells, dtype=np.float32)
    d_90 = np.empty(n_cells, dtype=np.int16)
    d_95 = np.empty(n_cells, dtype=np.int16)
    d_97 = np.empty(n_cells, dtype=np.int16)
    d_99 = np.empty(n_cells, dtype=np.int16)
    d_90_te = np.empty(n_cells, dtype=np.int16)
    d_95_te = np.empty(n_cells, dtype=np.int16)
    d_97_te = np.empty(n_cells, dtype=np.int16)
    mean_frac = np.empty(n_cells, dtype=np.float32)
    eigvals_top32 = np.empty((n_cells, 32), dtype=np.float32)

    # Process all 3,144 neurons in batches to keep peak RAM < 2 GB
    batch_size = 512
    for start in range(0, n_cells, batch_size):
        end = min(start + batch_size, n_cells)
        G_tr_b = compute_neuron_grads(h_tr180, J_tr180, A[start:end], b[start:end])
        G_te_b = compute_neuron_grads(h_te90, J_te90, A[start:end], b[start:end])
        for local_i, global_i in enumerate(range(start, end)):
            if global_i in sel_pos:
                pos = sel_pos[global_i]
                G_tr_sel[pos] = G_tr_b[local_i]
                G_te_sel[pos] = G_te_b[local_i]
        # Parallel SVD across workers
        n_sub = min(workers, end - start)
        splits_idx = np.array_split(np.arange(end - start), n_sub)
        svd_tasks = [(G_tr_b[si], G_te_b[si]) for si in splits_idx]
        with ProcessPoolExecutor(max_workers=n_sub) as ex:
            outs = list(ex.map(_svd_batch_worker, svd_tasks))
        offset = start
        for out in outs:
            m = out[0].shape[0]
            E_tr[offset : offset + m] = out[0]
            E_te[offset : offset + m] = out[1]
            V2_cent[offset : offset + m] = out[2]
            V2_cent_te[offset : offset + m] = out[3]
            d_PR[offset : offset + m] = out[4]
            d_90[offset : offset + m] = out[5]
            d_95[offset : offset + m] = out[6]
            d_97[offset : offset + m] = out[7]
            d_99[offset : offset + m] = out[8]
            d_90_te[offset : offset + m] = out[9]
            d_95_te[offset : offset + m] = out[10]
            d_97_te[offset : offset + m] = out[11]
            mean_frac[offset : offset + m] = out[12]
            eigvals_top32[offset : offset + m] = out[13]
            offset += m
    print(f"  Completed 3,144-neuron gradient census in {time.time() - t_a:.2f}s.")

    # Free large Jacobian arrays before Part B
    del h_tr180, J_tr180, h_te90, J_te90

    # -----------------------------------------------------------------------
    # PART B: Held-out RBF KRR Readout, KRR Gradient Alignment & Direct Projection
    # -----------------------------------------------------------------------
    print(f"[3/4] Running held-out RBF KRR readout & direct projection across {len(sel_cells)} cells x {len(K_GRID)} k values...")
    t_b = time.time()
    idx_tr3000 = np.linspace(0, train_all.shape[1] - 1, 3000, dtype=int)
    X_tr3000 = train_all[:, idx_tr3000].transpose(1, 0, 2, 3)

    A_sel = A[sel_cells].astype(np.float64)
    b_sel = b[sel_cells].astype(np.float64)
    Y_tr3000 = eval_flash_responses(model, fk, X_tr3000, A_sel, b_sel)
    Y_te90 = eval_flash_responses(model, fk, X_te90, A_sel, b_sel)

    X_tr3000_f = X_tr3000.reshape(3000, 576).astype(np.float64)
    X_te90_f = X_te90.reshape(90, 576).astype(np.float64)
    x_mean3000 = X_tr3000_f.mean(axis=0)

    # Clip-blocked 3-fold CV inside 3,000 training frames (108 clips of 150 frames each)
    cv_idx = np.linspace(0, 2999, 900, dtype=int)
    cv_folds = ((idx_tr3000[cv_idx] // 150) % 3).astype(np.int32)

    _G_X_TR3000_F = X_tr3000_f
    _G_X_TE90_F = X_te90_f
    _G_X_MEAN3000 = x_mean3000
    _G_CV_IDX = cv_idx
    _G_CV_FOLDS = cv_folds
    _G_Y_TR3000 = Y_tr3000
    _G_Y_TE90 = Y_te90
    _G_G_TR_SEL = G_tr_sel
    _G_G_TE_SEL = G_te_sel
    _G_A_SEL = A_sel
    _G_B_SEL = b_sel

    n_sel = len(sel_cells)
    n_k = len(K_GRID)
    R2_krr = np.empty((n_sel, n_k), dtype=np.float32)
    R2_proj = np.empty((n_sel, n_k), dtype=np.float32)
    grad_nrmse2_krr = np.empty((n_sel, n_k), dtype=np.float32)
    grad_cos_krr = np.empty((n_sel, n_k), dtype=np.float32)
    grad_cos_sub = np.empty((n_sel, n_k), dtype=np.float32)
    E_te_sel = np.empty((n_sel, n_k), dtype=np.float32)
    krr_gamma = np.empty((n_sel, n_k), dtype=np.float32)
    krr_alpha = np.empty((n_sel, n_k), dtype=np.float32)
    R2_matern_k4 = np.empty(n_sel, dtype=np.float32)

    with ProcessPoolExecutor(max_workers=workers) as ex:
        for (
            i,
            r_krr,
            r_proj,
            g_nrmse2,
            g_cos_k,
            g_cos_s,
            e_sel,
            bg,
            ba,
            r_mat4,
        ) in ex.map(_readout_cell_worker, range(n_sel)):
            R2_krr[i] = r_krr
            R2_proj[i] = r_proj
            grad_nrmse2_krr[i] = g_nrmse2
            grad_cos_krr[i] = g_cos_k
            grad_cos_sub[i] = g_cos_s
            E_te_sel[i] = e_sel
            krr_gamma[i] = bg
            krr_alpha[i] = ba
            R2_matern_k4[i] = r_mat4

    g1_14_mask = groups[sel_cells] <= 14
    k4_idx = int(np.where(K_GRID == 4)[0][0])
    print(
        f"  Completed 155-cell KRR & projection suite in {time.time() - t_b:.2f}s. "
        f"G1-G14 (n={int(g1_14_mask.sum())}) k=4: RBF KRR med={np.median(R2_krr[g1_14_mask, k4_idx]):.4f}, "
        f"Matern3/2 med={np.median(R2_matern_k4[g1_14_mask]):.4f}, Proj med={np.median(R2_proj[g1_14_mask, k4_idx]):.4f}."
    )

    # -----------------------------------------------------------------------
    # PART C: Continuous 31-frame Spatio-Temporal Natural-Movie Analysis
    # -----------------------------------------------------------------------
    print("[4/4] Running continuous 31-frame spatio-temporal natural-movie analysis (9 archetypes)...")
    t_c = time.time()
    arch_groups = np.array(MOVIE_ARCHETYPE_GROUPS, dtype=np.int32)
    arch_idx = np.array(
        [int(np.where(groups == g)[0][np.argmax(np.nan_to_num(perf[groups == g], nan=-1.0))]) for g in arch_groups],
        dtype=np.int32,
    )
    A_arch = A[arch_idx].astype(np.float64)
    b_arch = b[arch_idx].astype(np.float64)

    # Gradient subspace on 100 train + 40 test 31-frame snippets (exact Table 3 protocol)
    tr_starts = np.linspace(0, train_all.shape[1] - 32, 100, dtype=int)
    te_starts = np.linspace(0, test_all.shape[1] - 32, 40, dtype=int)
    tr_snips = [train_all[:, st : st + 31] for st in tr_starts]
    te_snips = [test_all[:, st : st + 31] for st in te_starts]

    tr_snip_chunks = [tr_snips[i::min(workers, 10)] for i in range(min(workers, 10))]
    te_snip_chunks = [te_snips[i::min(workers, 8)] for i in range(min(workers, 8))]
    with ProcessPoolExecutor(max_workers=min(workers, 10)) as ex:
        G_mtr_parts = list(ex.map(_movie_grad_chunk_worker, [(ch, A_arch, b_arch) for ch in tr_snip_chunks]))
        G_mte_parts = list(ex.map(_movie_grad_chunk_worker, [(ch, A_arch, b_arch) for ch in te_snip_chunks]))
    G_mtr = np.concatenate(G_mtr_parts, axis=1).astype(np.float64)  # (9, 100, 17856)
    G_mte = np.concatenate(G_mte_parts, axis=1).astype(np.float64)  # (9, 40, 17856)

    n_arch = len(arch_groups)
    movie_E_tr = np.empty((n_arch, 32), dtype=np.float32)
    movie_E_te = np.empty((n_arch, 32), dtype=np.float32)
    movie_d_PR = np.empty(n_arch, dtype=np.float32)
    movie_d_90 = np.empty(n_arch, dtype=np.int16)
    movie_d_95 = np.empty(n_arch, dtype=np.int16)
    movie_d_90_te = np.empty(n_arch, dtype=np.int16)
    movie_d_95_te = np.empty(n_arch, dtype=np.int16)
    Vt_movie = np.empty((n_arch, 32, 17856), dtype=np.float64)

    for i in range(n_arch):
        _, svals, Vt = np.linalg.svd(G_mtr[i], full_matrices=False)
        lam = svals ** 2
        tot = float(np.sum(lam)) + 1e-30
        cum = np.cumsum(lam) / tot
        movie_E_tr[i] = cum[:32].astype(np.float32)
        movie_d_PR[i] = float((tot ** 2) / (float(np.sum(lam ** 2)) + 1e-30))
        movie_d_90[i] = int(np.searchsorted(cum, 0.90) + 1)
        movie_d_95[i] = int(np.searchsorted(cum, 0.95) + 1)
        Vt_movie[i] = Vt[:32]
        tot_te = float(np.sum(G_mte[i] ** 2)) + 1e-30
        cum_te = np.cumsum(np.sum((G_mte[i] @ Vt[:32].T) ** 2, axis=0)) / tot_te
        movie_E_te[i] = cum_te.astype(np.float32)
        movie_d_90_te[i] = int(np.searchsorted(cum_te, 0.90) + 1) if cum_te[-1] >= 0.90 else 33
        movie_d_95_te[i] = int(np.searchsorted(cum_te, 0.95) + 1) if cum_te[-1] >= 0.95 else 33

    # Movie RBF KRR readout on 3,000 valid in-clip training snippets -> 90 valid in-clip test snippets
    # Train has 108 clips x 150 frames -> 108 x 120 = 12,960 valid 31-frame windows
    # Test has 5 clips x 150 frames -> 5 x 120 = 600 valid 31-frame windows
    n_tr_clips = train_all.shape[1] // 150
    n_te_clips = test_all.shape[1] // 150
    valid_tr_starts = np.array([c * 150 + off for c in range(n_tr_clips) for off in range(120)], dtype=int)
    valid_te_starts = np.array([c * 150 + off for c in range(n_te_clips) for off in range(120)], dtype=int)
    sel_mtr = valid_tr_starts[np.linspace(0, len(valid_tr_starts) - 1, 3000, dtype=int)]
    sel_mte = valid_te_starts[np.linspace(0, len(valid_te_starts) - 1, 90, dtype=int)]

    # Fast exact responses via clip-wise continuous convolution
    H_tr_all = np.empty((n_tr_clips, 120, 128), dtype=np.float64)
    for c in range(n_tr_clips):
        H_tr_all[c] = forward_movie_sequence(model, fk, train_all[:, c * 150 : (c + 1) * 150])
    H_te_all = np.empty((n_te_clips, 120, 128), dtype=np.float64)
    for c in range(n_te_clips):
        H_te_all[c] = forward_movie_sequence(model, fk, test_all[:, c * 150 : (c + 1) * 150])

    H_mtr_3000 = np.array([H_tr_all[st // 150, st % 150] for st in sel_mtr])  # (3000, 128)
    H_mte_90 = np.array([H_te_all[st // 150, st % 150] for st in sel_mte])    # (90, 128)
    pre_mtr = H_mtr_3000 @ A_arch.T + b_arch[None, :]
    pre_mte = H_mte_90 @ A_arch.T + b_arch[None, :]
    Y_mtr = np.where(pre_mtr > 30.0, pre_mtr, np.log1p(np.exp(np.minimum(pre_mtr, 30.0))))
    Y_mte = np.where(pre_mte > 30.0, pre_mte, np.log1p(np.exp(np.minimum(pre_mte, 30.0))))

    # Project 3000 train + 90 test 31-frame snippets onto each archetype's top-32 movie subspace
    Z_mtr = np.empty((n_arch, len(sel_mtr), 32), dtype=np.float64)
    for s, st in enumerate(sel_mtr):
        xv = train_all[:, st : st + 31].reshape(17856)
        Z_mtr[:, s, :] = np.einsum("akd,d->ak", Vt_movie, xv)
    Z_mte = np.empty((n_arch, len(sel_mte), 32), dtype=np.float64)
    for s, st in enumerate(sel_mte):
        xv = test_all[:, st : st + 31].reshape(17856)
        Z_mte[:, s, :] = np.einsum("akd,d->ak", Vt_movie, xv)

    m_cv_idx = np.linspace(0, len(sel_mtr) - 1, 900, dtype=int)
    m_cv_folds = ((sel_mtr[m_cv_idx] // 150) % 3).astype(np.int32)
    _G_MOVIE_Z_TR = Z_mtr
    _G_MOVIE_Z_TE = Z_mte
    _G_MOVIE_Y_TR = Y_mtr
    _G_MOVIE_Y_TE = Y_mte
    _G_MOVIE_CV_IDX = m_cv_idx
    _G_MOVIE_CV_FOLDS = m_cv_folds

    movie_R2_krr = np.empty((n_arch, len(MOVIE_K_GRID)), dtype=np.float32)
    movie_krr_gamma = np.empty((n_arch, len(MOVIE_K_GRID)), dtype=np.float32)
    movie_krr_alpha = np.empty((n_arch, len(MOVIE_K_GRID)), dtype=np.float32)
    m_tasks = [(ai, ki, int(k)) for ai in range(n_arch) for ki, k in enumerate(MOVIE_K_GRID)]
    with ProcessPoolExecutor(max_workers=min(workers, 16)) as ex:
        for ai, ki, r2v, gv, av in ex.map(_movie_krr_worker, m_tasks):
            movie_R2_krr[ai, ki] = r2v
            movie_krr_gamma[ai, ki] = gv
            movie_krr_alpha[ai, ki] = av
    print(f"  Completed spatio-temporal movie gradient & KRR analysis in {time.time() - t_c:.2f}s.")

    # Save complete compact archive
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    np.savez_compressed(
        args.out,
        # Full 3,144-neuron static census
        groups=groups,
        perf=perf,
        E_tr=E_tr,
        E_te=E_te,
        V2_cent=V2_cent,
        V2_cent_te=V2_cent_te,
        d_PR=d_PR,
        d_90=d_90,
        d_95=d_95,
        d_97=d_97,
        d_99=d_99,
        d_90_te=d_90_te,
        d_95_te=d_95_te,
        d_97_te=d_97_te,
        mean_frac=mean_frac,
        eigvals_top32=eigvals_top32,
        # 155-cell (top-5 per type) readout & projection suite
        sel_cells=sel_cells,
        K_grid=K_GRID,
        R2_krr=R2_krr,
        R2_proj=R2_proj,
        R2_matern_k4=R2_matern_k4,
        grad_nrmse2_krr=grad_nrmse2_krr,
        grad_cos_krr=grad_cos_krr,
        grad_cos_sub=grad_cos_sub,
        E_te_sel=E_te_sel,
        krr_gamma=krr_gamma,
        krr_alpha=krr_alpha,
        # 9-archetype continuous 31-frame natural movie suite
        movie_groups=arch_groups,
        movie_cell_idx=arch_idx,
        movie_perf=perf[arch_idx],
        movie_E_tr=movie_E_tr,
        movie_E_te=movie_E_te,
        movie_d_PR=movie_d_PR,
        movie_d_90=movie_d_90,
        movie_d_95=movie_d_95,
        movie_d_90_te=movie_d_90_te,
        movie_d_95_te=movie_d_95_te,
        movie_K_grid=MOVIE_K_GRID,
        movie_R2_krr=movie_R2_krr,
        movie_krr_gamma=movie_krr_gamma,
        movie_krr_alpha=movie_krr_alpha,
    )
    sz_mb = os.path.getsize(args.out) / (1024 * 1024)
    print(f"Saved {args.out} ({sz_mb:.2f} MB) in {time.time() - t_start:.2f}s total.")


if __name__ == "__main__":
    main()
