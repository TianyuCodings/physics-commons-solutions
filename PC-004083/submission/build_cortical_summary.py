#!/usr/bin/env python3
"""Reproducible preprocessing and extraction script for Physics Commons PC-004083.

Builds the compact offline verification bundle `cortical_summary.npz` directly
from the 21 raw public cortical recordings across 4 datasets (20 V1 sessions):
  1. Stringer et al. (2019), Nature 571:361 -- `natimg2800` (4 awake mouse V1
     two-photon sessions: MP031, MP032, MP033, MP034; Figshare 6845348,
     doi:10.25378/janelia.6845348).
  2. Stringer et al. (2019), Nature 571:361 -- `natimg32` (4 awake mouse V1
     two-photon sessions: MP019, MP031, MP032, MP033; Figshare 6845348).
  3. Coen-Cagli, Kohn & Schwartz (2015), Nat. Neurosci. 18:1648 -- `CRCNS pvc-8`
     (10 anesthetized macaque V1 1-ms spiking sessions: 1.mat..10.mat;
     doi:10.6080/K0SB43P8, bundled inside Zenodo 4710066 `festa-et-al-2021-data.zip`).
  4. Festa et al. (2021), Nat. Commun. 12:3635 -- awake macaque V1 sub-ms
     spiking sessions (`cadetv1p292_spikes.mat`, `cadetv1p293_spikes.mat`;
     Zenodo 4710066, doi:10.5281/zenodo.4710066).

Usage:
  # Download missing raw files (optional) and build cortical_summary.npz:
  python3 build_cortical_summary.py --raw-dir ./raw_data --out ./cortical_summary.npz --download

  # Build offline from an existing directory containing the 21 verified files:
  python3 build_cortical_summary.py --raw-dir ./raw_data --out ./cortical_summary.npz

Dependencies: Python 3 standard library + numpy + scipy only.
"""

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import concurrent.futures
import hashlib
import json
import time
import urllib.request
import zipfile
import numpy as np
import scipy.io as sio
from scipy.fft import dct
from scipy.linalg import cho_factor, cho_solve
from scipy.optimize import minimize_scalar
from scipy.special import logsumexp
from scipy.stats import norm

# ---------------------------------------------------------------------------
# Public download URLs & SHA-256 provenance of all 21 raw files
# ---------------------------------------------------------------------------

DOWNLOAD_URLS = {
    "natimg2800_MP031.mat": "https://ndownloader.figshare.com/files/12462686",  # natimg2800_M170604_MP031_2017-06-28.mat
    "natimg2800_MP032.mat": "https://ndownloader.figshare.com/files/12462689",  # natimg2800_M170714_MP032_2017-08-07.mat
    "natimg2800_MP033.mat": "https://ndownloader.figshare.com/files/12462701",  # natimg2800_M170717_MP033_2017-08-20.mat
    "natimg2800_MP034.mat": "https://ndownloader.figshare.com/files/12462704",  # natimg2800_M170717_MP034_2017-09-11.mat
    "natimg32_MP019.mat": "https://ndownloader.figshare.com/files/12462569",    # natimg32_M150824_MP019_2016-03-23.mat
    "natimg32_MP031.mat": "https://ndownloader.figshare.com/files/12462572",    # natimg32_M170604_MP031_2017-06-27.mat
    "natimg32_MP032.mat": "https://ndownloader.figshare.com/files/12462578",    # natimg32_M170714_MP032_2017-08-01.mat
    "natimg32_MP033.mat": "https://ndownloader.figshare.com/files/12462584",    # natimg32_M170717_MP033_2017-08-25.mat
    "festa2021.zip": "https://zenodo.org/api/records/4710066/files/festa-et-al-2021-data.zip/content",
}

EXPECTED_SHA256 = {
    "cadetv1p292_spikes.mat": "81d91bb62e5822a027ae6115c8ddd844ff0a50f2658b3735076d689bf41b766b",
    "cadetv1p293_spikes.mat": "5d733955ac6448198643feef1099c574e87110132385fbeb0248515af25b1e33",
    "festa2021.zip": "07509ade00014bec98dfd3aa88f12811f58b0066a6c52e76e410a9515033cef9",
    "natimg2800_MP031.mat": "b3a5b0aa256a980168928d094282363ac9836e0695673e87de0e6393a50c2510",
    "natimg2800_MP032.mat": "8966876d7b8546a134cba0927853ebb3759244bd21bf754500b0f8adcca222d6",
    "natimg2800_MP033.mat": "efb8f340e9e0c83e8659af6481fb544332ff85ed4bf863fd362f182690e084b4",
    "natimg2800_MP034.mat": "4f797265d318aa321a40e8c5b393fc74184c6ffb757b02fb15e3f1a58e10f7ae",
    "natimg32_MP019.mat": "1e5777f82b8503e36f30761b603cc4a28a821891c44f6a018983ddd676272d88",
    "natimg32_MP031.mat": "c0e0d83405b2c8019a1d28b9041d814c5b423f1d084097412800eb0d4db35bb8",
    "natimg32_MP032.mat": "ff8c50aa8e46dffc43c37c5cee24801168c838fa2b9024fd73e9ae918bffe3f3",
    "natimg32_MP033.mat": "5c49e2ed02414800f7e8e703509d134c91bf961b0ee41215c1daab6107b0f13c",
    "pvc8_1.mat": "1cb883edf2377dc8f9c8de1798c934ba5a63ca788367722285f1c33ca59993af",
    "pvc8_2.mat": "33682fe220aaa71e6953a1df60b90cef9607f789db59ce8d149851cfa862a555",
    "pvc8_3.mat": "84bfc78618ff5320ebcad94c9e0542c19f396b8ffe4c2f4aa30166b7ff20370c",
    "pvc8_4.mat": "3998532436f7ddd84e3c38fad9a0c0c4e22ef544725f6b6e507e9ee867fe5233",
    "pvc8_5.mat": "faf34ab43fe8af1f66c4378e10ef339590e919bc8b47f2abc6041add3159f855",
    "pvc8_6.mat": "f42d6a6b014ebad9d5cbfe45921b6a8eff50b1bd25a32d0283aad90330b982a2",
    "pvc8_7.mat": "40f0a8c382904479c37f6cf9e6ffc0833288c84fbf8e8d852b7616416d4fd11f",
    "pvc8_8.mat": "6d06582c2bdfca6208ea3eed2cb46badb5f26f2f7ce8f266bbdd108d7339e55f",
    "pvc8_9.mat": "1159b8283e1228e2aa4f8eb5db236700daf27db02764960e54b61e1530c1636c",
    "pvc8_10.mat": "b9caee759ac24628c875ea262df91cbecae91eae3b11f70446af52baeafdc1f6",
}


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_raw_files(raw_dir, download=False):
    os.makedirs(raw_dir, exist_ok=True)
    if download:
        for fname, url in DOWNLOAD_URLS.items():
            dst = os.path.join(raw_dir, fname)
            if not os.path.exists(dst):
                print(f"[download] {fname} <- {url}", flush=True)
                urllib.request.urlretrieve(url, dst)

    zip_path = os.path.join(raw_dir, "festa2021.zip")
    if os.path.exists(zip_path):
        need_extract = any(
            not os.path.exists(os.path.join(raw_dir, fn))
            for fn in (
                [f"pvc8_{s}.mat" for s in range(1, 11)]
                + ["cadetv1p292_spikes.mat", "cadetv1p293_spikes.mat"]
            )
        )
        if need_extract:
            print("[extract] Unpacking pvc8_1..10.mat and cadetv1p292/p293 from festa2021.zip", flush=True)
            with zipfile.ZipFile(zip_path) as zf:
                for s in range(1, 11):
                    with open(os.path.join(raw_dir, f"pvc8_{s}.mat"), "wb") as f:
                        f.write(zf.read(f"experiments/crcns_pvc8/{s}.mat"))
                for fn in ("cadetv1p292_spikes.mat", "cadetv1p293_spikes.mat"):
                    with open(os.path.join(raw_dir, fn), "wb") as f:
                        f.write(zf.read(f"experiments/natural_sizetuning/{fn}"))

    hashes = {}
    for fname, exp_h in sorted(EXPECTED_SHA256.items()):
        p = os.path.join(raw_dir, fname)
        if not os.path.exists(p):
            raise FileNotFoundError(f"Missing raw file {p}. Re-run with --download or place files in {raw_dir}.")
        h = sha256_file(p)
        if h != exp_h:
            raise ValueError(f"SHA-256 mismatch for {fname}: got {h}, expected {exp_h}")
        hashes[fname] = h
    print(f"[provenance] Verified SHA-256 for all {len(hashes)} raw source files.", flush=True)
    return hashes


# ---------------------------------------------------------------------------
# Shared statistical estimators (Gaussian-channel, variational MI, Wishart D2)
# ---------------------------------------------------------------------------

def phi_radau(x):
    """Exact Gauss-Radau remainder kernel (ln(1+x) - x + x^2/2) / x^2."""
    if x <= 1e-6:
        return x / 3.0 - (x ** 2) / 4.0
    return (np.log1p(x) - x + 0.5 * x * x) / (x * x)


def hybrid_radau_ci_rich_pair(X1, X2, rng, r_cap=25):
    """Finite-K debiased CI Gaussian-channel capacity estimator returning BOTH
    (I_1r_CI, I_2r_CI) in a single eigendecomposition & U-statistic pass:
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
    res1, res2 = [], []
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

            def par_ld_pair(y1, y2):
                k = len(y1)
                y1c = y1 - y1.mean(0, keepdims=True)
                y2c = y2 - y2.mean(0, keepdims=True)
                M = 0.5 * (y1c.T @ y2c + y2c.T @ y1c) / (k - 1.0)
                ev = np.linalg.eigvalsh(M)
                v1 = 0.5 / np.log(2.0) * float(np.sum(np.log(np.maximum(1.0 + ev, 1e-4))))
                v2 = 0.5 / np.log(2.0) * float(np.sum(np.log(np.maximum(1.0 + 2.0 * ev, 1e-4))))
                return v1, v2, M

            i1_f, i2_f, M11 = par_ld_pair(Y1, Y2)
            pb = rng.permutation(KB)
            hb = KB // 2
            i1_a, i2_a, _ = par_ld_pair(Y1[pb[:hb]], Y2[pb[:hb]])
            i1_b, i2_b, _ = par_ld_pair(Y1[pb[hb:]], Y2[pb[hb:]])
            I1_par = 2.0 * i1_f - 0.5 * (i1_a + i1_b)
            I2_par = 2.0 * i2_f - 0.5 * (i2_a + i2_b)
            ev11, U11 = np.linalg.eigh(M11)
        else:
            Z1, Z2 = B1, B2
            I1_par, I2_par = 0.0, 0.0
        if r == N:
            res1.append(I1_par)
            res2.append(I2_par)
            continue
        G = Z1 @ Z2.T
        m1 = float(np.sum(np.diag(G))) / (KB - 1.0)
        GGt = G * G.T
        m2 = max(0.0, float(np.sum(GGt) - np.sum(np.diag(GGt))) / (KB * (KB - 1.0)))
        G0 = G.copy()
        np.fill_diagonal(G0, 0.0)
        m3 = max(0.0, float(np.sum((G0 @ G0) * G0.T)) / (KB * (KB - 1.0) * (KB - 2.0)))
        sch1, sch2 = 0.0, 0.0
        if r > 0:
            W1m = (U11 * (1.0 / np.maximum(1.0 + ev11, 0.2))[None, :]) @ U11.T
            GY1 = Y1 @ W1m @ Y2.T
            sch1 = float(np.sum(GY1 * G.T) - np.sum(np.diag(GY1 * G.T))) / (KB * (KB - 1.0))
            W2m = (U11 * (1.0 / np.maximum(1.0 + 2.0 * ev11, 0.2))[None, :]) @ U11.T
            GY2 = Y1 @ W2m @ Y2.T
            sch2 = float(np.sum(GY2 * G.T) - np.sum(np.diag(GY2 * G.T))) / (KB * (KB - 1.0))
        lbar1 = (m3 / m2) if m2 > 1e-9 else 0.0
        tail1 = (m1 - sch1) - 0.5 * m2 + m2 * phi_radau(lbar1)
        res1.append(I1_par + 0.5 / np.log(2.0) * tail1)
        s_m1 = 2.0 * (m1 - 2.0 * sch2)
        s_m2 = 4.0 * m2
        lbar2 = (2.0 * m3 / m2) if m2 > 1e-9 else 0.0
        tail2 = s_m1 - 0.5 * s_m2 + s_m2 * phi_radau(lbar2)
        res2.append(I2_par + 0.5 / np.log(2.0) * tail2)
    return float(np.mean(res1)), float(np.mean(res2))


def bartlett_gaussian_quantities(X1, X2, rng):
    """Compute exact Bartlett/Wishart Gaussian-channel model quantities
    (1-repeat intact, 2-repeat intact, permuted-label nulls, Wishart SNR traces,
    and Richardson-Radau CI counterparts) for a (K, N) pair of repeats.
    """
    K, N = X1.shape
    nu = K - 1.0
    a1 = X1 - X1.mean(0, keepdims=True)
    a2 = X2 - X2.mean(0, keepdims=True)
    S1 = (a1.T @ a1) / nu
    S2 = (a2.T @ a2) / nu
    Su = ((a1 + a2).T @ (a1 + a2)) / (2.0 * nu)
    Sd = ((a1 - a2).T @ (a1 - a2)) / (2.0 * nu)
    SS = 0.5 * (a1.T @ a2 + a2.T @ a1) / nu

    _, ld1 = np.linalg.slogdet(S1)
    _, ld2 = np.linalg.slogdet(S2)
    _, ldu = np.linalg.slogdet(Su)
    _, ldd = np.linalg.slogdet(Sd)
    I_1r_raw = (0.5 * (ld1 + ld2) - ldd) / (2.0 * np.log(2.0))
    I_2r_int = (ldu - ldd) / (2.0 * np.log(2.0))

    # Permuted-label null (average of 3 independent permutations)
    n1_list, n2_list = [], []
    for _ in range(3):
        p = rng.permutation(K)
        a2p = a2[p]
        Sup = ((a1 + a2p).T @ (a1 + a2p)) / (2.0 * nu)
        Sdp = ((a1 - a2p).T @ (a1 - a2p)) / (2.0 * nu)
        _, ldup = np.linalg.slogdet(Sup)
        _, lddp = np.linalg.slogdet(Sdp)
        n1_list.append((0.5 * (ld1 + ld2) - lddp) / (2.0 * np.log(2.0)))
        n2_list.append((ldup - lddp) / (2.0 * np.log(2.0)))
    null_1r = float(np.mean(n1_list))
    null_2r = float(np.mean(n2_list))
    I_1r_int = float(I_1r_raw - null_1r)

    # Exact Wishart-unbiased linear SNR traces using independent (Su, Sd):
    # E[Su] = 2 Sigma_S + Sigma_eta, E[Sd] = Sigma_eta => E[((nu-N-1)/nu) Tr(Sd^{-1} Su)] = 2 Tr(Sigma_eta^{-1} Sigma_S) + N
    Tr_int = float(0.5 * (((nu - N - 1.0) / nu) * np.trace(cho_solve(cho_factor(Sd), Su)) - N))
    Tr_ci = float(0.5 * (((nu - 2.0) / nu) * np.sum(np.diag(Su) / np.maximum(np.diag(Sd), 1e-12)) - N))

    # Unbiased participation ratio of Sigma_S via U-statistics
    G = a1 @ a2.T
    m1 = float(np.sum(np.diag(G))) / nu
    GGt = G * G.T
    m2 = max(1e-12, float(np.sum(GGt) - np.sum(np.diag(GGt))) / (K * nu))
    PR = float((m1 ** 2) / m2) if m1 > 0 else 0.0

    # Debiased CI capacities (1-repeat and 2-repeat) in a single pass
    I_1r_ci, I_2r_ci = hybrid_radau_ci_rich_pair(X1, X2, rng, r_cap=25)

    return {
        "I_G_int": I_1r_int,
        "I_G_int_raw": float(I_1r_raw),
        "I_G_CI": I_1r_ci,
        "I_G_null_1r": null_1r,
        "I_2r_int": float(I_2r_int),
        "I_2r_CI": I_2r_ci,
        "I_G_null_2r": null_2r,
        "Tr_int": Tr_int,
        "Tr_ci": Tr_ci,
        "PR": PR,
    }


def finite_K_gauss_mixture_mc(target_IG_bits, N, K, w_rel, n_trials=2500, seed=0):
    """Exact Monte Carlo mutual information of a finite-K Gaussian channel
    whose continuous-stimulus capacity 0.5*sum_k log2(1 + lam_k) equals
    `target_IG_bits`, with relative spectrum shape `w_rel` (length N).
    Returns (I_GM_K, I_GM_1shot), both strictly <= min(log2 K, target_IG_bits).
    """
    rng = np.random.default_rng(seed)
    w = np.asarray(w_rel[:N], dtype=np.float64)
    w = w / np.sum(w)

    # Solve for scalar c > 0 such that 0.5 * sum log2(1 + c * w_k) = target_IG_bits
    lo, hi = 0.0, 1.0
    while 0.5 * float(np.sum(np.log2(1.0 + hi * w))) < target_IG_bits:
        hi *= 2.0
    for _ in range(50):
        mid = 0.5 * (lo + hi)
        if 0.5 * float(np.sum(np.log2(1.0 + mid * w))) < target_IG_bits:
            lo = mid
        else:
            hi = mid
    lam = 0.5 * (lo + hi) * w
    sd = np.sqrt(np.maximum(lam, 0.0))

    Z = rng.normal(size=(K, N)) * sd[None, :]
    Z -= Z.mean(axis=0, keepdims=True)
    Z *= sd[None, :] / np.maximum(Z.std(axis=0, keepdims=True), 1e-12)
    sqn = np.sum(Z * Z, axis=1)
    s_idx = rng.integers(0, K, size=n_trials)
    R = Z[s_idx] + rng.normal(size=(n_trials, N))

    ll = R @ Z.T - 0.5 * sqn[None, :]
    H_cond = float(np.mean(logsumexp(ll, axis=1) - ll[np.arange(n_trials), s_idx]) / np.log(2.0))
    I_gm = float(np.clip(np.log2(K) - H_cond, 0.0, min(np.log2(K), target_IG_bits)))

    # 1-shot noisy-template Bayes MI: R1_s = Z_s + xi1_s, R2 = Z_S + xi2
    R1 = Z + rng.normal(size=(K, N))
    a = lam / (1.0 + lam)
    v = 1.0 + a
    M_eff = R1 * (a / np.sqrt(v))[None, :]
    sqn_eff = np.sum(M_eff * M_eff, axis=1)
    R2_w = R / np.sqrt(v)[None, :]
    ll_1s = R2_w @ M_eff.T - 0.5 * sqn_eff[None, :]
    H_1s = float(np.mean(logsumexp(ll_1s, axis=1) - ll_1s[np.arange(n_trials), s_idx]) / np.log(2.0))
    I_1s = float(np.clip(np.log2(K) - H_1s, 0.0, I_gm))
    return I_gm, I_1s


def kway_id_var_mi(A1, A2, rng, lambdas=(0.03, 0.1, 0.25, 0.5, 0.8, 1.0)):
    """Strictly non-leaky 2-fold K-way identification variational MI lower bound
    (Barber-Agakov) respecting 0 <= I_var <= log2 K.
    In each fold (tr, te), noise covariance Dw is estimated strictly on tr_cov
    (75% of tr), while shrinkage lambda and softmax temperature b_opt are tuned
    strictly on tr_val (remaining 25% of tr, disjoint from tr_cov) so in-sample
    whitening cannot distort validation or temperature calibration near N ~ K/2.
    Uses dual Woodbury Gram whitening when N > |tr_cov|.
    """
    Km, Nm = A1.shape
    perm = rng.permutation(Km)
    h = Km // 2
    folds = [(perm[:h], perm[h:]), (perm[h:], perm[:h])]

    def fit_eval_temp(S_mat, val_idx, te_idx):
        S_val = S_mat[val_idx]
        diag_val = S_val[np.arange(len(val_idx)), val_idx]

        def nll(lb):
            b = np.exp(lb)
            return float(np.mean(logsumexp(b * S_val, axis=1) - b * diag_val))

        res = minimize_scalar(nll, bounds=(-4.0, 9.5), method="bounded")
        b_opt = float(np.exp(res.x))
        val_mi = float(np.clip(np.log2(Km) - res.fun / np.log(2.0), 0.0, np.log2(Km)))
        S_te = S_mat[te_idx]
        diag_te = S_te[np.arange(len(te_idx)), te_idx]
        ce_bits = float(np.mean(logsumexp(b_opt * S_te, axis=1) - b_opt * diag_te) / np.log(2.0))
        acc = float(np.mean(np.argmax(S_te, axis=1) == te_idx))
        return val_mi, float(np.clip(np.log2(Km) - ce_bits, 0.0, np.log2(Km))), acc

    # Correlation-blind isotropic cosine decoder
    n1 = A1 / np.maximum(np.linalg.norm(A1, axis=1, keepdims=True), 1e-12)
    n2 = A2 / np.maximum(np.linalg.norm(A2, axis=1, keepdims=True), 1e-12)
    S_iso = n2 @ n1.T
    iso_mi, iso_acc = [], []
    for tr, te in folds:
        _, m1, a1 = fit_eval_temp(S_iso, tr, te)
        _, m2, a2 = fit_eval_temp(S_iso.T, tr, te)
        iso_mi.append(0.5 * (m1 + m2))
        iso_acc.append(0.5 * (a1 + a2))

    # Correlation-aware shrinkage-whitened decoder (covariance strictly on tr_cov, lambda & temp strictly on tr_val)
    wh_mi, wh_acc = [], []
    for tr, te in folds:
        n_cov = (3 * len(tr)) // 4
        tr_cov, tr_val = tr[:n_cov], tr[n_cov:]
        D_tr = (A1[tr_cov] - A2[tr_cov]) / np.sqrt(2.0)
        D_tr -= D_tr.mean(0, keepdims=True)
        d_var = np.sum(D_tr ** 2, axis=0) / (len(tr_cov) - 1.0)
        inv_sd = 1.0 / np.sqrt(np.maximum(d_var, 1e-8))
        Dw = (D_tr * inv_sd[None, :]) / np.sqrt(len(tr_cov) - 1.0)
        W1 = A1 * inv_sd[None, :]
        W2 = A2 * inv_sd[None, :]

        if Nm <= len(tr_cov):
            Cw = Dw.T @ Dw
            ev, V = np.linalg.eigh(Cw)
            pos = ev > 1e-8
            s2 = ev[pos]
            Vp = V[:, pos]
            P1 = W1 @ Vp
            P2 = W2 @ Vp
        else:
            GD = Dw @ Dw.T
            ev, U = np.linalg.eigh(GD)
            pos = ev > 1e-8
            s2 = ev[pos]
            Up = U[:, pos]
            P1 = (W1 @ Dw.T) @ Up / np.sqrt(s2)[None, :]
            P2 = (W2 @ Dw.T) @ Up / np.sqrt(s2)[None, :]

        G12_0 = W2 @ W1.T
        n1_0 = np.sum(W1 * W1, axis=1)
        n2_0 = np.sum(W2 * W2, axis=1)

        best_val, best_m, best_a = -1e9, 0.0, 0.0
        for lam in lambdas:
            if lam >= 1.0 - 1e-12:
                S_w = G12_0 / (
                    np.sqrt(np.maximum(n2_0, 1e-12))[:, None]
                    * np.sqrt(np.maximum(n1_0, 1e-12))[None, :]
                )
            else:
                c0 = 1.0 / lam
                dc = 1.0 / ((1.0 - lam) * s2 + lam) - c0
                G12 = c0 * G12_0 + (P2 * dc[None, :]) @ P1.T
                nn1 = np.sqrt(np.maximum(c0 * n1_0 + np.sum((P1 * P1) * dc[None, :], axis=1), 1e-12))
                nn2 = np.sqrt(np.maximum(c0 * n2_0 + np.sum((P2 * P2) * dc[None, :], axis=1), 1e-12))
                S_w = G12 / (nn2[:, None] * nn1[None, :])
            v1, m1, a1 = fit_eval_temp(S_w, tr_val, te)
            v2, m2, a2 = fit_eval_temp(S_w.T, tr_val, te)
            if 0.5 * (v1 + v2) > best_val:
                best_val = 0.5 * (v1 + v2)
                best_m = 0.5 * (m1 + m2)
                best_a = 0.5 * (a1 + a2)
        wh_mi.append(best_m)
        wh_acc.append(best_a)

    return float(np.mean(wh_mi)), float(np.mean(wh_acc)), float(np.mean(iso_mi)), float(np.mean(iso_acc))


def cv_ridge_lda_mi(X, y, K, rng, n_folds=5, lambdas=(0.01, 0.05, 0.15, 0.35, 0.7, 1.0)):
    """Stratified k-fold cross-validated temperature-calibrated ridge-LDA
    variational MI lower bound (Barber-Agakov) respecting 0 <= I <= log2 K.
    Returns (I_ridge, acc_ridge, I_diag).
    Uses exact dual Woodbury Cholesky inversion when N > T_train and scale-
    normalized inner temperature fitting with tiny smoothing (eps=1e-4) strictly
    inside inner CV so zero-error validation folds do not diverge beta -> +inf;
    outer test cross-entropy is exact and unsmoothed.
    """
    T, N = X.shape
    fold_ids = np.zeros(T, dtype=np.int64)
    for s in range(K):
        idx = rng.permutation(np.where(y == s)[0])
        for i, ii in enumerate(idx):
            fold_ids[ii] = i % n_folds

    oof_scores_r = np.zeros((T, K), dtype=np.float64)
    oof_scores_d = np.zeros((T, K), dtype=np.float64)

    def fit_inner_temp(sc, y_v, eps=1e-4):
        n_v = len(y_v)
        sc_scale = float(np.std(sc)) + 1e-12
        sc_n = sc / sc_scale
        st = sc_n[np.arange(n_v), y_v]
        sc_mean = np.mean(sc_n, axis=1)

        def obj(lb):
            b = np.exp(lb)
            lse = logsumexp(b * sc_n, axis=1)
            return float(np.mean((1.0 - eps) * (lse - b * st) + eps * (lse - b * sc_mean)))

        res = minimize_scalar(obj, bounds=(-6.0, 5.0), method="bounded")
        return float(np.exp(res.x) / sc_scale), float(res.fun)

    for f in range(n_folds):
        te = fold_ids == f
        tr = ~te
        Xtr, ytr = X[tr], y[tr]
        Xte = X[te]
        Ttr = len(Xtr)

        means = np.zeros((K, N), dtype=np.float64)
        for s in range(K):
            means[s] = Xtr[ytr == s].mean(axis=0)
        Rtr = Xtr - means[ytr]
        nu = float(Ttr - K)
        d_var = np.sum(Rtr ** 2, axis=0) / nu
        mean_v = float(np.mean(d_var[d_var > 1e-12])) if np.any(d_var > 1e-12) else 1.0
        inv_sd = 1.0 / np.sqrt(np.maximum(d_var, 1e-4 * mean_v))

        Mw = means * inv_sd[None, :]
        Xte_w = Xte * inv_sd[None, :]
        sc_d_te = Xte_w @ Mw.T - 0.5 * np.sum(Mw * Mw, axis=1)[None, :]

        # Stratified 80/20 inner split on tr to pick lambda and temperatures without leakage
        in_te = np.zeros(Ttr, dtype=bool)
        for s in range(K):
            ix = np.where(ytr == s)[0]
            in_te[ix[::5]] = True
        in_tr = ~in_te

        K_in = np.zeros((K, N), dtype=np.float64)
        for s in range(K):
            K_in[s] = Xtr[in_tr][ytr[in_tr] == s].mean(axis=0)
        Rf_in = Xtr[in_tr] - K_in[ytr[in_tr]]
        nuf_in = float(np.sum(in_tr) - K)
        dv_in = np.sum(Rf_in ** 2, axis=0) / nuf_in
        mv_in = float(np.mean(dv_in[dv_in > 1e-12])) if np.any(dv_in > 1e-12) else 1.0
        isd_in = 1.0 / np.sqrt(np.maximum(dv_in, 1e-4 * mv_in))
        Rw_in = (Rf_in * isd_in[None, :]) / np.sqrt(nuf_in)
        Mf_in = K_in * isd_in[None, :]
        Xe_in = Xtr[in_te] * isd_in[None, :]
        y_in_te = ytr[in_te]

        if N <= Rw_in.shape[0]:
            ev_in, V_in = np.linalg.eigh(Rw_in.T @ Rw_in)
            pos_in = ev_in > 1e-10
            s2_in = ev_in[pos_in]
            Vp_in = V_in[:, pos_in]
            PM_in = Mf_in @ Vp_in
            PX_in = Xe_in @ Vp_in
        else:
            ev_in, U_in = np.linalg.eigh(Rw_in @ Rw_in.T)
            pos_in = ev_in > 1e-10
            s2_in = ev_in[pos_in]
            Up_in = U_in[:, pos_in]
            PM_in = (Mf_in @ Rw_in.T) @ Up_in / np.sqrt(s2_in)[None, :]
            PX_in = (Xe_in @ Rw_in.T) @ Up_in / np.sqrt(s2_in)[None, :]

        XM_in0 = Xe_in @ Mf_in.T
        MM_in0 = np.sum(Mf_in * Mf_in, axis=1)

        # Diagonal LDA temperature calibration on inner validation split
        bd_opt, _ = fit_inner_temp(XM_in0 - 0.5 * MM_in0[None, :], y_in_te)
        oof_scores_d[te] = bd_opt * sc_d_te

        best_lam, best_beta, best_loss = 1.0, bd_opt, 1e9
        for lam in lambdas:
            if lam >= 1.0 - 1e-12:
                sc = XM_in0 - 0.5 * MM_in0[None, :]
            else:
                c0 = 1.0 / lam
                dc = 1.0 / ((1.0 - lam) * s2_in + lam) - c0
                sc = c0 * XM_in0 + (PX_in * dc[None, :]) @ PM_in.T - 0.5 * (
                    c0 * MM_in0 + np.sum((PM_in ** 2) * dc[None, :], axis=1)
                )[None, :]
            b_try, l_try = fit_inner_temp(sc, y_in_te)
            if l_try < best_loss:
                best_loss = l_try
                best_lam = lam
                best_beta = b_try

        if best_lam >= 1.0 - 1e-12:
            sc_te = sc_d_te
        else:
            Rw = (Rtr * inv_sd[None, :]) / np.sqrt(nu)
            if N <= Ttr:
                C = (1.0 - best_lam) * (Rw.T @ Rw) + best_lam * np.eye(N)
                W = cho_solve(cho_factor(C), Mw.T).T
            else:
                G = (1.0 - best_lam) * (Rw @ Rw.T) + best_lam * np.eye(Ttr)
                Z = cho_solve(cho_factor(G), Rw @ Mw.T)
                W = (Mw - (1.0 - best_lam) * (Z.T @ Rw)) / best_lam
            b_off = -0.5 * np.sum(W * Mw, axis=1)
            sc_te = Xte_w @ W.T + b_off[None, :]
        oof_scores_r[te] = best_beta * sc_te

    ce_r = float(np.mean(logsumexp(oof_scores_r, axis=1) - oof_scores_r[np.arange(T), y]) / np.log(2.0))
    ce_d = float(np.mean(logsumexp(oof_scores_d, axis=1) - oof_scores_d[np.arange(T), y]) / np.log(2.0))
    I_r = float(np.clip(np.log2(K) - ce_r, 0.0, np.log2(K)))
    I_d = float(np.clip(np.log2(K) - ce_d, 0.0, np.log2(K)))
    acc_r = float(np.mean(np.argmax(oof_scores_r, axis=1) == y))
    return I_r, acc_r, I_d


def trial_shuffle_trials(X, y, K, rng):
    """Shuffle trial indices independently per neuron within each stimulus class."""
    Xs = X.copy()
    for s in range(K):
        idx = np.where(y == s)[0]
        for j in range(X.shape[1]):
            Xs[idx, j] = X[idx[rng.permutation(len(idx))], j]
    return Xs


# ---------------------------------------------------------------------------
# Dataset 1 worker: Stringer et al. (2019) natimg2800
# ---------------------------------------------------------------------------

def process_natimg2800_session(args):
    mouse, raw_dir, seed = args
    t0 = time.time()
    rng = np.random.default_rng(seed)
    path = os.path.join(raw_dir, f"natimg2800_{mouse}.mat")
    st = sio.loadmat(path, variable_names=["stim"])["stim"][0, 0]
    resp = st["resp"].astype(np.float64)
    istim = st["istim"].ravel()

    u, c = np.unique(istim, return_counts=True)
    valid = set(u[(u <= 2800) & (c == 2)].tolist())
    idx_map, order = {}, []
    for i, s in enumerate(istim):
        si = int(s)
        if si in valid:
            if si not in idx_map:
                idx_map[si] = [i]
                order.append(si)
            else:
                idx_map[si].append(i)

    r1 = np.array([resp[idx_map[s][0]] for s in order], dtype=np.float64)
    r2 = np.array([resp[idx_map[s][1]] for s in order], dtype=np.float64)
    del st, resp
    v1 = np.var(r1, axis=0, ddof=1)
    v2 = np.var(r2, axis=0, ddof=1)
    good = (v1 > 1e-12) & (v2 > 1e-12)
    med_v1_v2 = float(np.median(v1[good] / v2[good]))
    r1, r2 = r1[:, good], r2[:, good]
    K, N = r1.shape

    def zscore_pair(a1, a2):
        return (a1 - a1.mean(0)) / a1.std(0, ddof=1), (a2 - a2.mean(0)) / a2.std(0, ddof=1)

    X1, X2 = zscore_pair(r1, r2)
    X1_l, X2_l = zscore_pair(np.log1p(np.maximum(r1, 0.0)), np.log1p(np.maximum(r2, 0.0)))
    del r1, r2

    def global_stats(A1, A2):
        trS = float(np.mean(np.sum(A1 * A2, axis=0) / (K - 1.0)))
        trE = float(np.mean(0.5 * np.sum((A1 - A2) ** 2, axis=0) / (K - 1.0)))
        G = A1 @ A2.T
        m1 = float(np.sum(np.diag(G))) / (K - 1.0)
        GGt = G * G.T
        m2 = max(1e-12, float(np.sum(GGt) - np.sum(np.diag(GGt))) / (K * (K - 1.0)))
        return np.array([trS, trE, (m1 ** 2) / m2], dtype=np.float64)

    stats_raw = global_stats(X1, X2)
    stats_log1p = global_stats(X1_l, X2_l)

    # Temporal lag-covariance drift check
    lag_cov = []
    for lag in (0, 1, 2, 5, 20):
        if lag == 0:
            lag_cov.append(stats_raw[0])
        else:
            lag_cov.append(float(np.mean(np.sum(X1[:-lag] * X2[lag:], axis=0) / (K - lag - 1.0))))
    lag_cov = np.array(lag_cov, dtype=np.float64)

    # Top-1000 cvPCA signal spectrum & raw noise eigenspectrum via dual Gram matrix
    G11 = (X1 @ X1.T) / (K - 1.0)
    _, U1_all = np.linalg.eigh(G11)
    U1_top = U1_all[:, ::-1][:, :1000]
    G12 = (X1 @ X2.T) / (K - 1.0)
    sig_cvpca = np.sum(U1_top * (G12 @ U1_top), axis=0).astype(np.float32)
    del G11, U1_all, U1_top, G12
    D_all = (X1 - X2) / np.sqrt(2.0 * (K - 1.0))
    ev_n = np.linalg.eigvalsh(D_all @ D_all.T)[::-1][:1000].astype(np.float32)
    del D_all

    # Gaussian-channel model sweep over Ns_primal (raw & log1p, 5 random subsets)
    Ns_primal = np.array([20, 40, 80, 160, 320, 640, 800], dtype=np.int64)
    n_sub = 5
    keys_g = ["I_G_int", "I_G_int_raw", "I_G_CI", "I_G_null_1r", "I_2r_int", "I_2r_CI", "I_G_null_2r", "Tr_int", "Tr_ci", "PR"]
    res_raw = {k: np.zeros(len(Ns_primal), dtype=np.float64) for k in keys_g}
    res_l1p = {k: np.zeros(len(Ns_primal), dtype=np.float64) for k in keys_g}

    for idx_n, n_val in enumerate(Ns_primal):
        acc_r = {k: [] for k in keys_g}
        acc_l = {k: [] for k in keys_g}
        for _ in range(n_sub):
            cols = rng.choice(N, size=int(n_val), replace=False)
            gr = bartlett_gaussian_quantities(X1[:, cols], X2[:, cols], rng)
            gl = bartlett_gaussian_quantities(X1_l[:, cols], X2_l[:, cols], rng)
            for k in keys_g:
                acc_r[k].append(gr[k])
                acc_l[k].append(gl[k])
        for k in keys_g:
            res_raw[k][idx_n] = float(np.mean(acc_r[k]))
            res_l1p[k][idx_n] = float(np.mean(acc_l[k]))

    # Finite-K Gaussian-channel mixture MI matched to debiased empirical I_Gauss(N)
    k_pp = np.arange(1, 1001, dtype=np.float64)
    w_pp = np.where(k_pp <= 10.0, (k_pp / 10.0) ** (-0.5), (k_pp / 10.0) ** (-1.20))
    I_GM_int = np.zeros(len(Ns_primal), dtype=np.float64)
    I_GM_ci = np.zeros(len(Ns_primal), dtype=np.float64)
    I_GM_1s_int = np.zeros(len(Ns_primal), dtype=np.float64)
    I_GM_1s_ci = np.zeros(len(Ns_primal), dtype=np.float64)
    for idx_n, n_val in enumerate(Ns_primal):
        I_GM_int[idx_n], I_GM_1s_int[idx_n] = finite_K_gauss_mixture_mc(
            res_raw["I_G_int"][idx_n], int(n_val), K, w_pp, n_trials=2500, seed=seed * 100 + idx_n
        )
        I_GM_ci[idx_n], I_GM_1s_ci[idx_n] = finite_K_gauss_mixture_mc(
            res_raw["I_G_CI"][idx_n], int(n_val), K, w_pp, n_trials=2500, seed=seed * 100 + 50 + idx_n
        )

    # Strictly out-of-sample K-way identification variational MI lower bounds (raw & log1p)
    Ns_id = np.array([20, 40, 80, 160, 320, 640, 1280, 2560, 5120, N], dtype=np.int64)
    I_id_wh = np.zeros(len(Ns_id), dtype=np.float64)
    I_id_iso = np.zeros(len(Ns_id), dtype=np.float64)
    acc_wh = np.zeros(len(Ns_id), dtype=np.float64)
    acc_iso = np.zeros(len(Ns_id), dtype=np.float64)
    I_id_wh_l = np.zeros(len(Ns_id), dtype=np.float64)
    I_id_iso_l = np.zeros(len(Ns_id), dtype=np.float64)
    acc_wh_l = np.zeros(len(Ns_id), dtype=np.float64)
    acc_iso_l = np.zeros(len(Ns_id), dtype=np.float64)

    for idx_n, n_val in enumerate(Ns_id):
        n_rep = 1 if n_val == N else 2
        w_m, w_a, i_m, i_a = [], [], [], []
        wl_m, wl_a, il_m, il_a = [], [], [], []
        for _ in range(n_rep):
            cols = np.arange(N) if n_val == N else rng.choice(N, size=int(n_val), replace=False)
            wm, wa, im, ia = kway_id_var_mi(X1[:, cols], X2[:, cols], rng)
            w_m.append(wm); w_a.append(wa); i_m.append(im); i_a.append(ia)
            wm, wa, im, ia = kway_id_var_mi(X1_l[:, cols], X2_l[:, cols], rng)
            wl_m.append(wm); wl_a.append(wa); il_m.append(im); il_a.append(ia)
        I_id_wh[idx_n] = float(np.mean(w_m)); acc_wh[idx_n] = float(np.mean(w_a))
        I_id_iso[idx_n] = float(np.mean(i_m)); acc_iso[idx_n] = float(np.mean(i_a))
        I_id_wh_l[idx_n] = float(np.mean(wl_m)); acc_wh_l[idx_n] = float(np.mean(wl_a))
        I_id_iso_l[idx_n] = float(np.mean(il_m)); acc_iso_l[idx_n] = float(np.mean(il_a))

    pref = f"nat2800_{mouse}_"
    out = {
        pref + "K_N": np.array([K, N], dtype=np.int64),
        pref + "med_v1_v2": np.array(med_v1_v2, dtype=np.float64),
        pref + "trS_trE_PR": stats_raw,
        pref + "trS_trE_PR_log1p": stats_log1p,
        pref + "lag_cov": lag_cov,
        pref + "sig_cvpca": sig_cvpca,
        pref + "noise_ev_raw": ev_n,
        pref + "Ns_primal": Ns_primal,
        pref + "PR_primal": res_raw["PR"],
        pref + "log1p_PR_primal": res_l1p["PR"],
        pref + "I_GM_K_int": I_GM_int,
        pref + "I_GM_K_CI": I_GM_ci,
        pref + "I_GM_1shot_int": I_GM_1s_int,
        pref + "I_GM_1shot_CI": I_GM_1s_ci,
        pref + "Ns_id": Ns_id,
        pref + "I_id_whiten": I_id_wh,
        pref + "I_id_iso": I_id_iso,
        pref + "acc_whiten": acc_wh,
        pref + "acc_iso": acc_iso,
        pref + "log1p_I_id_whiten": I_id_wh_l,
        pref + "log1p_I_id_iso": I_id_iso_l,
        pref + "log1p_acc_whiten": acc_wh_l,
        pref + "log1p_acc_iso": acc_iso_l,
    }
    for k in keys_g:
        if k == "PR":
            continue
        out[pref + k] = res_raw[k]
        out[pref + "log1p_" + k] = res_l1p[k]

    print(f"[natimg2800 {mouse}] done in {time.time()-t0:.1f}s | I_G_int(800)={res_raw['I_G_int'][-1]:.2f} "
          f"| I_GM_K(800)={I_GM_int[-1]:.3f} | I_wh(Nmax)={I_id_wh[-1]:.3f} (log1p {I_id_wh_l[-1]:.3f})", flush=True)
    return out


# ---------------------------------------------------------------------------
# Dataset 2 worker: Stringer et al. (2019) natimg32
# ---------------------------------------------------------------------------

def li_ci_mc_estimate(B, y, K, Ns_li, rng):
    """Replicate Li et al. (arXiv:2610.22206) conditionally independent binary
    Monte Carlo MI estimator, returning BOTH full-data (f=1) MC MI and 1/f
    finite-data extrapolated MC MI, plus exact pairwise Bhattacharyya rates.
    """
    T, N_tot = B.shape
    P_full = np.array([B[y == s].mean(axis=0) for s in range(K)], dtype=np.float64)
    lams = []
    for s1 in range(K):
        for s2 in range(s1 + 1, K):
            aff = np.sqrt(P_full[s1] * P_full[s2]) + np.sqrt((1.0 - P_full[s1]) * (1.0 - P_full[s2]))
            lams.append(float(-np.log(np.mean(aff))))
    lam_min = float(min(lams))
    lam_med = float(np.median(lams))

    cls_idx = [np.where(y == s)[0] for s in range(K)]
    fracs = np.array([0.25, 0.5, 0.75, 1.0], dtype=np.float64)
    inv_f = 1.0 / fracs
    T_mc = 3000
    n_groups = 15

    mc_mi_f1 = np.zeros(len(Ns_li), dtype=np.float64)
    mc_mi_ex = np.zeros(len(Ns_li), dtype=np.float64)
    for idx_n, n_val in enumerate(Ns_li):
        f1_vals, ex_vals = [], []
        for _ in range(n_groups):
            cols = rng.choice(N_tot, size=int(n_val), replace=False)
            vals_f = []
            for f in fracs:
                P_f = np.zeros((K, int(n_val)), dtype=np.float64)
                for s in range(K):
                    m_s = max(2, int(round(f * len(cls_idx[s]))))
                    sub = rng.choice(cls_idx[s], size=m_s, replace=False) if f < 1.0 else cls_idx[s]
                    P_f[s] = B[sub][:, cols].mean(axis=0)
                s_mc = rng.integers(0, K, size=T_mc)
                X_mc = (rng.random((T_mc, int(n_val))) < P_f[s_mc]).astype(np.float64)
                logP = np.where(P_f > 0.0, np.log(np.maximum(P_f, 1e-300)), 0.0)
                logQ = np.where(P_f < 1.0, np.log(np.maximum(1.0 - P_f, 1e-300)), 0.0)
                zeroP = (P_f == 0.0).astype(np.float64)
                zeroQ = (P_f == 1.0).astype(np.float64)
                ll = X_mc @ logP.T + (1.0 - X_mc) @ logQ.T
                imposs = (X_mc @ zeroP.T + (1.0 - X_mc) @ zeroQ.T) > 0.5
                ll = np.where(imposs, -np.inf, ll)
                H_c = float(np.mean(logsumexp(ll, axis=1) - ll[np.arange(T_mc), s_mc]) / np.log(2.0))
                vals_f.append(np.log2(K) - H_c)
            f1_vals.append(float(np.clip(vals_f[-1], 0.0, np.log2(K))))
            _, intercept = np.polyfit(inv_f, vals_f, 1)
            ex_vals.append(float(np.clip(intercept, 0.0, np.log2(K))))
        mc_mi_f1[idx_n] = float(np.mean(f1_vals))
        mc_mi_ex[idx_n] = float(np.mean(ex_vals))
    return mc_mi_f1, mc_mi_ex, lam_min, lam_med


def wishart_pairwise_d2_stats(X, y, K, Ns_w, rng, n_sub=4):
    """Compute exact Wishart-unbiased pairwise squared Mahalanobis distances
    (mean, q10, min) and Theorem 2 Gaussian-channel bounds across population sizes.
    """
    T, N_tot = X.shape
    nu = float(T - K)
    counts = np.array([np.sum(y == s) for s in range(K)], dtype=np.float64)
    inv_c_pair = (1.0 / counts)[:, None] + (1.0 / counts)[None, :]
    triu = np.triu_indices(K, 1)

    keys = ["D2_mean", "D2_q10", "D2_min", "H_thm2_min", "H_thm2_pair", "H_thm2_lb"]
    res_int = {k: np.zeros(len(Ns_w), dtype=np.float64) for k in keys}
    res_shf = {k: np.zeros(len(Ns_w), dtype=np.float64) for k in keys}

    def eval_one(Z):
        N_cur = Z.shape[1]
        means = np.array([Z[y == s].mean(axis=0) for s in range(K)], dtype=np.float64)
        R = Z - means[y]
        S = (R.T @ R) / nu
        # Add negligible jitter only if rank-deficient
        W = np.linalg.solve(S + 1e-10 * np.eye(N_cur), means.T).T  # (K, N_cur)
        # Pairwise squared Mahalanobis distances: (m_i - m_j)^T S^{-1} (m_i - m_j)
        q = np.sum(means * W, axis=1)
        D2_nv = np.maximum(0.0, q[:, None] + q[None, :] - 2.0 * (means @ W.T))
        D2_bc = ((nu - N_cur - 1.0) / nu) * D2_nv - N_cur * inv_c_pair
        np.fill_diagonal(D2_bc, 0.0)
        vals = D2_bc[triu]
        d_mean = float(np.mean(vals))
        d_q10 = float(np.percentile(vals, 10))
        d_min = float(np.min(vals))
        d_min_pos = max(0.0, d_min)
        h_min = float(np.log2(1.0 + (K - 1.0) * np.exp(-d_min_pos / 8.0)))
        h_lb = float((4.0 / K) * norm.cdf(-np.sqrt(d_min_pos) / 2.0))
        # Tight pairwise Theorem 2 upper bound using positive-clipped unbiased D2_bc
        D2_pos = np.maximum(0.0, D2_bc)
        h_pair = float(np.mean([
            np.log2(1.0 + np.sum(np.exp(-np.delete(D2_pos[s], s) / 8.0)))
            for s in range(K)
        ]))
        return d_mean, d_q10, d_min, h_min, h_pair, h_lb

    for idx_n, n_val in enumerate(Ns_w):
        acc_i = {k: [] for k in keys}
        acc_s = {k: [] for k in keys}
        for _ in range(n_sub):
            cols = rng.choice(N_tot, size=int(n_val), replace=False)
            Xi = X[:, cols]
            Xs = trial_shuffle_trials(Xi, y, K, rng)
            for k, v in zip(keys, eval_one(Xi)):
                acc_i[k].append(v)
            for k, v in zip(keys, eval_one(Xs)):
                acc_s[k].append(v)
        for k in keys:
            res_int[k][idx_n] = float(np.mean(acc_i[k]))
            res_shf[k][idx_n] = float(np.mean(acc_s[k]))
    return res_int, res_shf


def process_natimg32_session(args):
    mouse, raw_dir, seed = args
    t0 = time.time()
    rng = np.random.default_rng(seed)
    path = os.path.join(raw_dir, f"natimg32_{mouse}.mat")
    st = sio.loadmat(path, variable_names=["stim"])["stim"][0, 0]
    resp = st["resp"].astype(np.float64)
    spont = st["spont"].astype(np.float64)
    istim = st["istim"].ravel()

    keep = (istim >= 1) & (istim <= 32)
    R_raw = resp[keep]
    y = (istim[keep] - 1).astype(np.int64)
    T_tot, N_bin = R_raw.shape
    K = 32

    # 4 representations
    mu_sp = spont.mean(axis=0)
    sd_sp = spont.std(axis=0, ddof=0)
    del st, resp, spont
    X_bin = (R_raw > (mu_sp + 2.0 * sd_sp)).astype(np.float64)

    sd_all = R_raw.std(axis=0, ddof=1)
    good = (sd_all > 1e-12) & (sd_sp > 1e-12)
    N_z = int(np.sum(good))
    X_z = (R_raw[:, good] - R_raw[:, good].mean(0)) / sd_all[good]
    X_spz = (R_raw[:, good] - mu_sp[good]) / sd_sp[good]

    L_raw = np.log1p(np.maximum(R_raw[:, good], 0.0))
    del R_raw
    X_log1p = (L_raw - L_raw.mean(0)) / np.maximum(L_raw.std(0, ddof=1), 1e-12)
    L_l2 = L_raw / np.maximum(np.linalg.norm(L_raw, axis=1, keepdims=True), 1e-12)
    del L_raw
    X_l2 = (L_l2 - L_l2.mean(0)) / np.maximum(L_l2.std(0, ddof=1), 1e-12)
    del L_l2

    out = {}
    pref = f"nat32_{mouse}_"
    out[pref + "T_N"] = np.array([T_tot, N_z, N_bin], dtype=np.int64)

    # Wishart pairwise Mahalanobis distances & Theorem 2 Gaussian bounds (N=40..2000)
    Ns_w = np.array([40, 80, 160, 320, 640, 1000, 1500, 2000], dtype=np.int64)
    wi, ws = wishart_pairwise_d2_stats(X_z, y, K, Ns_w, rng, n_sub=4)
    for k in wi:
        out[pref + k + "_int"] = wi[k]
        out[pref + k + "_shf"] = ws[k]

    # Split-half cross-validated noise eigenspectrum & signal projection at N=2000 (spontaneous-standardized)
    rng_g = np.random.default_rng(seed + 777)
    cols2k = rng_g.choice(N_z, size=2000, replace=False)
    Z2k = X_spz[:, cols2k]
    del X_spz
    tr_m = np.zeros(T_tot, dtype=bool)
    for s in range(K):
        ix = rng_g.permutation(np.where(y == s)[0])
        tr_m[ix[:len(ix) // 2]] = True
    te_m = ~tr_m
    m_tr = np.array([Z2k[tr_m][y[tr_m] == s].mean(0) for s in range(K)])
    m_te = np.array([Z2k[te_m][y[te_m] == s].mean(0) for s in range(K)])
    R_tr = Z2k[tr_m] - m_tr[y[tr_m]]
    R_te = Z2k[te_m] - m_te[y[te_m]]
    C_tr = (R_tr.T @ R_tr) / float(np.sum(tr_m) - K)
    _, Vn = np.linalg.eigh(C_tr)
    Vn = Vn[:, ::-1]
    noise_ev = np.sum((R_te @ Vn) ** 2, axis=0) / float(np.sum(te_m) - K)
    # Cross-validated signal variance along each noise eigenvector (unbiased split-half)
    mc_tr = m_tr - m_tr.mean(0, keepdims=True)
    mc_te = m_te - m_te.mean(0, keepdims=True)
    sig_on_n = np.sum((mc_tr @ Vn) * (mc_te @ Vn), axis=0) / float(K - 1)
    out[pref + "noise_ev2000"] = noise_ev.astype(np.float32)
    out[pref + "sig_on_noise2000"] = np.maximum(sig_on_n, 0.0).astype(np.float32)

    # Full-N binary_2sd check on all 4 mice
    bin_chk_Ns = np.array([640, 2560, N_bin], dtype=np.int64)
    bi_chk = np.zeros(3, dtype=np.float64)
    bs_chk = np.zeros(3, dtype=np.float64)
    for ii, n_val in enumerate(bin_chk_Ns):
        cols = np.arange(N_bin) if n_val == N_bin else rng.choice(N_bin, size=int(n_val), replace=False)
        Xi = X_bin[:, cols]
        Xs = trial_shuffle_trials(Xi, y, K, rng)
        bi_chk[ii], _, _ = cv_ridge_lda_mi(Xi, y, K, rng)
        bs_chk[ii], _, _ = cv_ridge_lda_mi(Xs, y, K, rng)
    out[pref + "bin_chk_Ns"] = bin_chk_Ns
    out[pref + "bin_chk_I_int"] = bi_chk
    out[pref + "bin_chk_I_shf"] = bs_chk

    # Extra MP033 suite: Li et al. CI replication + full-N 4-representation sweep
    if mouse == "MP033":
        li_Ns = np.array([10, 20, 40, 71, 100, 200, 320, 513, 640, 1000], dtype=np.int64)
        li_mc_f1, li_mc_ex, lam_min, lam_med = li_ci_mc_estimate(X_bin, y, K, li_Ns, rng)
        out["mp033_li_Ns"] = li_Ns
        out["mp033_li_mc_mi"] = li_mc_f1
        out["mp033_li_mc_mi_extrap"] = li_mc_ex
        out["mp033_li_lam_min"] = np.array(lam_min, dtype=np.float64)
        out["mp033_li_lam_med"] = np.array(lam_med, dtype=np.float64)

        full_Ns = np.array([20, 40, 80, 160, 320, 640, 1280, 2560, 5120, N_bin], dtype=np.int64)
        out["mp033_full_Ns"] = full_Ns
        for mode, X_m in [("binary_2sd", X_bin), ("zscore", X_z), ("log1p", X_log1p), ("log1p_l2", X_l2)]:
            Nm = X_m.shape[1]
            I_i = np.zeros(len(full_Ns), dtype=np.float64)
            I_s = np.zeros(len(full_Ns), dtype=np.float64)
            I_d = np.zeros(len(full_Ns), dtype=np.float64)
            a_i = np.zeros(len(full_Ns), dtype=np.float64)
            a_s = np.zeros(len(full_Ns), dtype=np.float64)
            for idx_n, n_val in enumerate(full_Ns):
                n_cur = min(int(n_val), Nm)
                n_rep = 1 if n_cur == Nm else 2
                ii_l, is_l, id_l, ai_l, as_l = [], [], [], [], []
                for _ in range(n_rep):
                    cols = np.arange(Nm) if n_cur == Nm else rng.choice(Nm, size=n_cur, replace=False)
                    Xi = X_m[:, cols]
                    Xs = trial_shuffle_trials(Xi, y, K, rng)
                    ir, ar, idg = cv_ridge_lda_mi(Xi, y, K, rng)
                    isr, asr, _ = cv_ridge_lda_mi(Xs, y, K, rng)
                    ii_l.append(ir); ai_l.append(ar); id_l.append(idg)
                    is_l.append(isr); as_l.append(asr)
                I_i[idx_n] = float(np.mean(ii_l)); a_i[idx_n] = float(np.mean(ai_l))
                I_d[idx_n] = float(np.mean(id_l))
                I_s[idx_n] = float(np.mean(is_l)); a_s[idx_n] = float(np.mean(as_l))
            out[f"mp033_{mode}_I_int"] = I_i
            out[f"mp033_{mode}_I_shf"] = I_s
            out[f"mp033_{mode}_I_diag"] = I_d
            out[f"mp033_{mode}_acc_int"] = a_i
            out[f"mp033_{mode}_acc_shf"] = a_s

    print(f"[natimg32 {mouse}] done in {time.time()-t0:.1f}s | D2_int(2000)={wi['D2_mean'][-1]:.2f} "
          f"(D2_min={wi['D2_min'][-1]:.2f}, H_thm2_min={wi['H_thm2_min'][-1]:.4f}, pair={wi['H_thm2_pair'][-1]:.4f})", flush=True)
    return out


# ---------------------------------------------------------------------------
# Dataset 3 worker: CRCNS pvc-8 (anesthetized macaque V1, 10 sessions)
# ---------------------------------------------------------------------------

def wishart_d2_mean_3d(Y, var_floor=1e-6):
    """Exact Wishart-unbiased mean pairwise squared Mahalanobis distance for
    Y of shape (D, K, R), filtering near-silent dimensions (var <= var_floor).
    """
    Dm, Km, Rm = Y.shape
    num = float(Km * (Rm - 1))
    mu = Y.mean(axis=2)
    res = Y - mu[:, :, None]
    v = np.sum(res * res, axis=(1, 2)) / num
    act = v > var_floor
    Da = int(np.sum(act))
    if Da == 0:
        return 0.0
    mu_a = mu[act]
    res_a = res[act].reshape(Da, -1)
    S = (res_a @ res_a.T) / num
    # Negligible diagonal jitter strictly for numerical invertibility
    tr_scale = float(np.trace(S)) / Da
    S_reg = S + (1e-8 * tr_scale) * np.eye(Da)
    mu_c = mu_a - mu_a.mean(axis=1, keepdims=True)
    B_cov = (mu_c @ mu_c.T) / float(Km - 1)
    d2_nv = 2.0 * float(np.trace(np.linalg.solve(S_reg, B_cov)))
    return float(((num - Da - 1.0) / num) * d2_nv - 2.0 * Da / float(Rm))


def shuffle_spiketrains_4d(Y, rng):
    """Trial-shuffle repeats independently per neuron within each stimulus,
    preserving each neuron's within-trial temporal autocorrelation.
    """
    Ys = Y.copy()  # (N, K, R, B)
    Nm, Km, Rm = Y.shape[:3]
    for n in range(Nm):
        for k in range(Km):
            Ys[n, k] = Y[n, k, rng.permutation(Rm)]
    return Ys


def process_pvc8_session(args):
    sess_id, raw_dir, seed = args
    t0 = time.time()
    rng = np.random.default_rng(seed)
    path = os.path.join(raw_dir, f"pvc8_{sess_id}.mat")
    m = sio.loadmat(path, variable_names=["resp_train", "resp_train_blk"])
    full = np.concatenate([m["resp_train"], m["resp_train_blk"]], axis=3)
    # 270 large natural images (odd indices 1..539), evoked window [40, 200) ms
    X = full[:, 1:540:2, :, 40:200].astype(np.float64)
    N, K, R, _ = X.shape
    nu = float(K * (R - 1))

    # Spectral PSD in 5 ms bins (32 bins -> 17 freqs: 0, 6.25, ..., 100 Hz)
    X5 = X.reshape(N, K, R, 32, 5).sum(axis=-1)
    F = np.fft.rfft(X5, axis=-1)
    Fm = F.mean(axis=2)
    Fr = F - Fm[:, :, None, :]
    Pn = np.mean(np.sum(np.abs(Fr) ** 2, axis=(1, 2)) / nu, axis=0)
    Fm_c = Fm - Fm.mean(axis=1, keepdims=True)
    Ps_raw = np.mean(np.sum(np.abs(Fm_c) ** 2, axis=1) / float(K - 1), axis=0)
    Ps = np.maximum(0.0, Ps_raw - Pn / float(R))
    Psum = np.sum(np.abs(Fr.sum(axis=0)) ** 2, axis=(0, 1)) / nu
    Pind = np.sum(np.sum(np.abs(Fr) ** 2, axis=(1, 2)) / nu, axis=0)
    Psum_Pind = Psum / np.maximum(Pind, 1e-12)
    rho_sh = (Psum_Pind - 1.0) / float(N - 1)
    freqs = np.fft.rfftfreq(32, d=0.005)

    # Per-DCT-mode Wishart D2 (16 bins of 10 ms, modes m=0..11)
    X16 = X.reshape(N, K, R, 16, 10).sum(axis=-1)
    X16_shf = shuffle_spiketrains_4d(X16, rng)
    X16_dct = dct(X16, type=2, norm="ortho", axis=-1)
    X16_shf_dct = dct(X16_shf, type=2, norm="ortho", axis=-1)
    d2_mode_int = np.array([wishart_d2_mean_3d(X16_dct[:, :, :, m_i]) for m_i in range(12)], dtype=np.float64)
    d2_mode_shf = np.array([wishart_d2_mean_3d(X16_shf_dct[:, :, :, m_i]) for m_i in range(12)], dtype=np.float64)

    # Joint spatiotemporal Wishart D2 across B in [1, 2, 4, 8, 16] equal time bins
    B_list = (1, 2, 4, 8, 16)
    d2_joint_int = np.zeros(len(B_list), dtype=np.float64)
    d2_joint_shf = np.zeros(len(B_list), dtype=np.float64)
    for ib, B in enumerate(B_list):
        Xb = X.reshape(N, K, R, B, 160 // B).sum(axis=-1)
        Xb_s = shuffle_spiketrains_4d(Xb, rng)
        d2_joint_int[ib] = wishart_d2_mean_3d(Xb.transpose(0, 3, 1, 2).reshape(N * B, K, R))
        d2_joint_shf[ib] = wishart_d2_mean_3d(Xb_s.transpose(0, 3, 1, 2).reshape(N * B, K, R))

    pref = f"pvc8_s{sess_id}_"
    print(f"[pvc8 s{sess_id:2d}] N={N:3d} done in {time.time()-t0:.1f}s | D2_int(B=1->16)={d2_joint_int[0]:.2f}->{d2_joint_int[-1]:.2f} "
          f"({d2_joint_int[-1]/d2_joint_int[0]:.2f}x)", flush=True)
    return {
        pref + "N": np.array(N, dtype=np.int64),
        pref + "freqs": freqs,
        pref + "Pn": Pn,
        pref + "Ps": Ps,
        pref + "Psum_Pind": Psum_Pind,
        pref + "rho_sh": rho_sh,
        pref + "d2_mode_int": d2_mode_int,
        pref + "d2_mode_shf": d2_mode_shf,
        pref + "d2_joint_int": d2_joint_int,
        pref + "d2_joint_shf": d2_joint_shf,
    }


# ---------------------------------------------------------------------------
# Dataset 4 worker: Festa et al. (2021) awake macaque V1 (p292 & p293)
# ---------------------------------------------------------------------------

def process_awake_session(args):
    name, raw_dir, seed = args
    t0 = time.time()
    rng = np.random.default_rng(seed)
    path = os.path.join(raw_dir, f"cadetv1{name}_spikes.mat")
    sp = sio.loadmat(path, variable_names=["spikesNstuff"])["spikesNstuff"]
    t_id = sp[:, 0].astype(np.int64)
    s_id = sp[:, 1].astype(np.int64)
    ch = sp[:, 2].astype(np.int64)
    neu = sp[:, 3].astype(np.int64)
    ts = sp[:, 4]

    stims = np.unique(s_id)
    K = len(stims)
    st_pairs = np.unique(s_id * 100000 + t_id)
    st_s = st_pairs // 100000
    counts_per_s = np.bincount(np.searchsorted(stims, st_s))
    R = int(counts_per_s.min())

    trial_idx_pair = np.full(len(st_pairs), -1, dtype=np.int64)
    pos = 0
    for c in counts_per_s:
        trial_idx_pair[pos:pos + R] = np.arange(R)
        pos += c

    # Sorted single units (neuronID > 0), evoked window [40, 240) ms (200 ms)
    u_code = ch * 100 + neu
    u_all = np.unique(u_code)
    u_pos = u_all[(u_all % 100) > 0]
    in_win = (ts >= 0.04) & (ts < 0.24) & (neu > 0)
    idx_p = np.searchsorted(st_pairs, s_id[in_win] * 100000 + t_id[in_win])
    ti = trial_idx_pair[idx_p]
    valid = ti >= 0
    ui = np.searchsorted(u_pos, u_code[in_win][valid])
    si = np.searchsorted(stims, s_id[in_win][valid])
    ti = ti[valid]
    ts_v = ts[in_win][valid] - 0.04

    # High-resolution 240-bin grid (200 ms / 240 = 0.833 ms) evenly divisible by B in {1, 2, 4, 8, 12, 40}
    n_fine = 240
    bi = np.clip((ts_v / (0.20 / n_fine)).astype(np.int64), 0, n_fine - 1)
    X_fine = np.zeros((len(u_pos), K, R, n_fine), dtype=np.float64)
    np.add.at(X_fine, (ui, si, ti, bi), 1.0)

    # Filter units with mean evoked firing rate >= 1.0 Hz
    rates_hz = X_fine.sum(axis=(1, 2, 3)) / (K * R * 0.20)
    X_fine = X_fine[rates_hz >= 1.0]
    N = X_fine.shape[0]
    nu = float(K * (R - 1))

    # Spectral PSD in 5 ms bins (40 bins -> 21 freqs: 0, 5, ..., 100 Hz)
    X5 = X_fine.reshape(N, K, R, 40, n_fine // 40).sum(axis=-1)
    F = np.fft.rfft(X5, axis=-1)
    Fm = F.mean(axis=2)
    Fr = F - Fm[:, :, None, :]
    Pn = np.mean(np.sum(np.abs(Fr) ** 2, axis=(1, 2)) / nu, axis=0)
    Fm_c = Fm - Fm.mean(axis=1, keepdims=True)
    Ps = np.maximum(0.0, np.mean(np.sum(np.abs(Fm_c) ** 2, axis=1) / float(K - 1), axis=0) - Pn / float(R))
    Psum = np.sum(np.abs(Fr.sum(axis=0)) ** 2, axis=(0, 1)) / nu
    Pind = np.sum(np.sum(np.abs(Fr) ** 2, axis=(1, 2)) / nu, axis=0)
    Psum_Pind = Psum / np.maximum(Pind, 1e-12)
    rho_sh = (Psum_Pind - 1.0) / float(N - 1)
    freqs = np.fft.rfftfreq(40, d=0.005)

    B_list = np.array([1, 2, 4, 8, 12], dtype=np.int64)
    Ns_sw = np.array([10, 20, 40, 80, 140, N], dtype=np.int64)
    D2_int = np.zeros((len(Ns_sw), len(B_list)), dtype=np.float64)
    D2_shf = np.zeros((len(Ns_sw), len(B_list)), dtype=np.float64)
    MI_int = np.zeros((len(Ns_sw), 4), dtype=np.float64)
    MI_shf = np.zeros((len(Ns_sw), 4), dtype=np.float64)

    y_flat = np.repeat(np.arange(K, dtype=np.int64), R)

    for ib, B in enumerate(B_list):
        Xb = X_fine.reshape(N, K, R, int(B), n_fine // int(B)).sum(axis=-1)
        Xb_s = shuffle_spiketrains_4d(Xb, rng)
        for in_i, n_val in enumerate(Ns_sw):
            n_rep = 1 if n_val == N else 5
            di_l, ds_l, mi_l, ms_l = [], [], [], []
            for r_i in range(n_rep):
                cols = np.arange(N) if n_val == N else rng.choice(N, size=int(n_val), replace=False)
                Yi = Xb[cols].transpose(0, 3, 1, 2).reshape(int(n_val) * int(B), K, R)
                Ys = Xb_s[cols].transpose(0, 3, 1, 2).reshape(int(n_val) * int(B), K, R)
                di_l.append(wishart_d2_mean_3d(Yi))
                ds_l.append(wishart_d2_mean_3d(Ys))
                if ib < 4 and r_i < (1 if n_val == N else 2):
                    Fi = Yi.reshape(int(n_val) * int(B), K * R).T
                    Fs = Ys.reshape(int(n_val) * int(B), K * R).T
                    mi_v, _, _ = cv_ridge_lda_mi(Fi, y_flat, K, rng)
                    ms_v, _, _ = cv_ridge_lda_mi(Fs, y_flat, K, rng)
                    mi_l.append(mi_v)
                    ms_l.append(ms_v)
            D2_int[in_i, ib] = float(np.mean(di_l))
            D2_shf[in_i, ib] = float(np.mean(ds_l))
            if ib < 4:
                MI_int[in_i, ib] = float(np.mean(mi_l))
                MI_shf[in_i, ib] = float(np.mean(ms_l))

    pref = f"awake_{name}_"
    print(f"[awake {name}] N={N}, K={K}, R={R} done in {time.time()-t0:.1f}s | "
          f"D2_int(B=1->12)={D2_int[-1,0]:.2f}->{D2_int[-1,-1]:.2f} ({D2_int[-1,-1]/D2_int[-1,0]:.3f}x)", flush=True)
    return {
        pref + "N_K_R": np.array([N, K, R], dtype=np.int64),
        pref + "freqs": freqs,
        pref + "Pn": Pn,
        pref + "Ps": Ps,
        pref + "Psum_Pind": Psum_Pind,
        pref + "rho_sh": rho_sh,
        pref + "sweep_Ns": Ns_sw,
        pref + "sweep_D2_int": D2_int,
        pref + "sweep_D2_shf": D2_shf,
        pref + "sweep_MI_int": MI_int,
        pref + "sweep_MI_shf": MI_shf,
    }


def main():
    parser = argparse.ArgumentParser(description="Build cortical_summary.npz from raw recordings.")
    parser.add_argument("--raw-dir", required=True, help="Directory for raw .mat / .zip files")
    parser.add_argument("--out", default="cortical_summary.npz", help="Output .npz path")
    parser.add_argument("--download", action="store_true", help="Download missing files from Figshare/Zenodo")
    parser.add_argument("--workers", type=int, default=min(6, os.cpu_count() or 1), help="Parallel worker processes")
    args = parser.parse_args()

    t0 = time.time()
    hashes = ensure_raw_files(args.raw_dir, download=args.download)

    bundle = {
        "raw_file_sha256_json": np.array(json.dumps(hashes, sort_keys=True)),
        "natimg32_wishart_Ns": np.array([40, 80, 160, 320, 640, 1000, 1500, 2000], dtype=np.int64),
        "pvc8_sessions": np.arange(1, 11, dtype=np.int64),
        "awake_B_list": np.array([1, 2, 4, 8, 12], dtype=np.int64),
    }

    jobs = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
        # Schedule longest jobs first (MP033 natimg32 + 4 natimg2800 sessions) for balanced parallel execution
        jobs.append(ex.submit(process_natimg32_session, ("MP033", args.raw_dir, 2003)))
        for i, m in enumerate(("MP031", "MP032", "MP033", "MP034")):
            jobs.append(ex.submit(process_natimg2800_session, (m, args.raw_dir, 1000 + i)))
        for i, m in enumerate(("MP019", "MP031", "MP032")):
            jobs.append(ex.submit(process_natimg32_session, (m, args.raw_dir, 2000 + i)))
        for i, name in enumerate(("p292", "p293")):
            jobs.append(ex.submit(process_awake_session, (name, args.raw_dir, 4000 + i)))
        for s in range(1, 11):
            jobs.append(ex.submit(process_pvc8_session, (s, args.raw_dir, 3000 + s)))

        for fut in concurrent.futures.as_completed(jobs):
            bundle.update(fut.result())

    np.savez_compressed(args.out, **bundle)
    sz_kb = os.path.getsize(args.out) / 1024.0
    print(f"\n[DONE] Wrote {args.out} ({sz_kb:.1f} KB, {len(bundle)} arrays) in {time.time()-t0:.1f}s.", flush=True)


if __name__ == "__main__":
    main()
