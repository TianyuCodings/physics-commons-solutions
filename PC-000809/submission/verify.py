#!/usr/bin/env python3
"""
Offline Verification Script for Physics Commons Problem PC-000809 (PC-809):
"Physical controls on geomagnetic reversal rates and superchrons"

Dependencies: Python 3 standard library, numpy, scipy ONLY. No network access.
Deterministic PRNG seed: 20260809.

Embedded Observational Datasets (with exact provenance):
1. GPTS2020_BOUNDS (300 boundary ages, 299 continuous chrons, 298 reversals,
   C1n through M29n.2n, 0.000-156.905 Ma):
   Source: Ogg (2020), "Geomagnetic Polarity Time Scale", Geologic Time Scale
   2020 (Gradstein et al., eds., Elsevier), Ch. 5, extracted from GPTS_v2.xlsx
   (Ahanin, Gilder et al. 2026, Zenodo DOI: 10.5281/zenodo.18449643,
   SHA256: f886f9c5a1f9ec064ab3206884912465720360d7fb496be48d33f7344a093953),
   rows 1-300 annotated "Ogg 2020", merging split rows "C33r" (79.900-82.875)
   and "C33r extension" (82.875-83.650) into the single continuous reverse
   chron C33r (79.900-83.650 Ma). Cross-verified against PmagPy get_ts('gts20')
   with 0.000000 Myr difference across all 188 shared C-sequence boundaries
   (0.000-79.900 Ma; C33r base 82.875 Ma also matches exactly).
2. CK95_BOUNDS (185 boundary ages, 184 chrons, 0-83.000 Ma, Cande & Kent 1995)
   and GTS12_BOUNDS (189 boundary ages, 188 chrons, 0-83.640 Ma, Ogg 2012):
   Extracted verbatim from PmagPy (pmagpy/pmag.py, get_ts('ck95') & get_ts('gts12')).
"""

import math
import time
from collections import deque
import numpy as np
from scipy import stats, optimize, linalg, special

T_START_ALL = time.time()

# ==============================================================================
# EMBEDDED VERIFIED GPTS BOUNDARY ARRAYS (Ma)
# ==============================================================================
GPTS2020_BOUNDS = np.array([
    0.0, 0.773, 0.99, 1.07, 1.18, 1.215, 1.775, 1.934, 2.116, 2.14,
    2.595, 3.032, 3.116, 3.207, 3.33, 3.596, 4.187, 4.3, 4.493, 4.631,
    4.799, 4.896, 4.997, 5.235, 6.023, 6.272, 6.386, 6.727, 7.104, 7.214,
    7.262, 7.305, 7.456, 7.499, 7.537, 7.65, 7.701, 8.125, 8.257, 8.3,
    8.771, 9.105, 9.311, 9.426, 9.647, 9.721, 9.786, 9.937, 9.984, 11.056,
    11.146, 11.188, 11.592, 11.657, 12.049, 12.174, 12.272, 12.474, 12.735, 12.77,
    12.829, 12.887, 13.032, 13.183, 13.363, 13.608, 13.739, 14.07, 14.163, 14.609,
    14.775, 14.87, 15.032, 15.16, 15.974, 16.268, 16.303, 16.472, 16.543, 16.721,
    17.235, 17.533, 17.717, 17.74, 18.007, 18.497, 18.636, 19.535, 19.979, 20.182,
    20.448, 20.765, 21.13, 21.204, 21.441, 21.519, 21.691, 21.722, 21.806, 21.985,
    22.042, 22.342, 22.621, 22.792, 22.973, 23.04, 23.212, 23.318, 24.025, 24.061,
    24.124, 24.459, 24.654, 24.766, 25.099, 25.264, 25.304, 25.987, 26.42, 27.439,
    27.859, 28.087, 28.141, 28.278, 29.183, 29.477, 29.527, 29.97, 30.591, 30.977,
    33.214, 33.726, 35.102, 35.336, 35.58, 35.718, 35.774, 36.351, 36.573, 37.385,
    37.53, 37.781, 37.858, 38.081, 38.398, 39.582, 39.666, 40.073, 41.03, 41.18,
    42.196, 43.45, 46.235, 47.76, 48.878, 49.666, 50.767, 50.996, 51.047, 51.724,
    52.54, 52.93, 53.02, 53.12, 53.25, 53.9, 57.101, 57.656, 58.959, 59.237,
    62.278, 62.53, 63.537, 64.645, 64.862, 65.7, 66.38, 68.178, 68.351, 69.271,
    71.451, 71.691, 71.851, 73.651, 73.951, 74.051, 74.201, 79.9, 83.65, 120.964,
    121.4, 123.783, 124.169, 124.717, 126.514, 127.526, 127.92, 128.145, 128.294, 128.593,
    128.951, 129.282, 129.601, 129.926, 130.297, 130.683, 131.125, 131.462, 131.509, 131.829,
    131.852, 132.139, 132.552, 133.323, 133.565, 133.588, 133.785, 134.294, 134.348, 134.426,
    134.515, 134.74, 135.586, 135.668, 135.828, 136.104, 136.198, 136.391, 136.657, 136.936,
    137.658, 138.02, 138.482, 139.649, 140.186, 140.492, 141.752, 142.305, 142.626, 142.74,
    142.778, 143.741, 143.968, 144.295, 144.351, 145.046, 145.716, 146.58, 147.009, 148.294,
    148.337, 148.38, 148.424, 148.486, 149.1, 149.237, 149.431, 149.828, 150.136, 150.164,
    150.853, 151.118, 151.632, 151.661, 151.891, 152.035, 152.333, 152.736, 152.91, 153.237,
    153.442, 153.574, 153.642, 153.723, 153.826, 153.86, 154.016, 154.16, 154.228, 154.259,
    154.32, 154.434, 154.541, 154.564, 154.778, 154.943, 155.128, 155.467, 155.637, 155.75,
    156.016, 156.074, 156.173, 156.295, 156.398, 156.49, 156.616, 156.795, 156.829, 156.905,
], dtype=float)

CK95_BOUNDS = np.array([
    0, 0.78, 0.99, 1.07, 1.77, 1.95, 2.14, 2.15, 2.581, 3.04,
    3.11, 3.22, 3.33, 3.58, 4.18, 4.29, 4.48, 4.62, 4.8, 4.89,
    4.98, 5.23, 5.894, 6.137, 6.269, 6.567, 6.935, 7.091, 7.135, 7.17,
    7.341, 7.375, 7.432, 7.562, 7.65, 8.072, 8.225, 8.257, 8.699, 9.025,
    9.23, 9.308, 9.58, 9.642, 9.74, 9.88, 9.92, 10.949, 11.052, 11.099,
    11.476, 11.531, 11.935, 12.078, 12.184, 12.401, 12.678, 12.708, 12.775, 12.819,
    12.991, 13.139, 13.302, 13.51, 13.703, 14.076, 14.178, 14.612, 14.8, 14.888,
    15.034, 15.155, 16.014, 16.293, 16.327, 16.488, 16.556, 16.726, 17.277, 17.615,
    18.281, 18.781, 19.048, 20.131, 20.518, 20.725, 20.996, 21.32, 21.768, 21.859,
    22.151, 22.248, 22.459, 22.493, 22.588, 22.75, 22.804, 23.069, 23.353, 23.535,
    23.677, 23.8, 23.999, 24.118, 24.73, 24.781, 24.835, 25.183, 25.496, 25.648,
    25.823, 25.951, 25.992, 26.554, 27.027, 27.972, 28.283, 28.512, 28.578, 28.745,
    29.401, 29.662, 29.765, 30.098, 30.479, 30.939, 33.058, 33.545, 34.655, 34.94,
    35.343, 35.526, 35.685, 36.341, 36.618, 37.473, 37.604, 37.848, 37.92, 38.113,
    38.426, 39.552, 39.631, 40.13, 41.257, 41.521, 42.536, 43.789, 46.264, 47.906,
    49.037, 49.714, 50.778, 50.946, 51.047, 51.743, 52.364, 52.663, 52.757, 52.801,
    52.903, 53.347, 55.904, 56.391, 57.554, 57.911, 60.92, 61.276, 62.499, 63.634,
    63.976, 64.745, 65.578, 67.61, 67.735, 68.737, 71.071, 71.338, 71.587, 73.004,
    73.291, 73.374, 73.619, 79.075, 83.0,
], dtype=float)

GTS12_BOUNDS = np.array([
    0, 0.781, 0.988, 1.072, 1.173, 1.185, 1.778, 1.945, 2.128, 2.148,
    2.581, 3.032, 3.116, 3.207, 3.33, 3.596, 4.187, 4.3, 4.493, 4.631,
    4.799, 4.896, 4.997, 5.235, 6.033, 6.252, 6.436, 6.733, 7.14, 7.212,
    7.251, 7.285, 7.454, 7.489, 7.528, 7.642, 7.695, 8.108, 8.254, 8.3,
    8.771, 9.105, 9.311, 9.426, 9.647, 9.721, 9.786, 9.937, 9.984, 11.056,
    11.146, 11.188, 11.592, 11.657, 12.049, 12.174, 12.272, 12.474, 12.735, 12.77,
    12.829, 12.887, 13.032, 13.183, 13.363, 13.608, 13.739, 14.07, 14.163, 14.609,
    14.775, 14.87, 15.032, 15.16, 15.974, 16.268, 16.303, 16.472, 16.543, 16.721,
    17.235, 17.533, 17.717, 17.74, 18.056, 18.524, 18.748, 19.722, 20.04, 20.213,
    20.439, 20.709, 21.083, 21.159, 21.403, 21.483, 21.659, 21.688, 21.767, 21.936,
    21.992, 22.268, 22.564, 22.754, 22.902, 23.03, 23.233, 23.295, 23.962, 24.0,
    24.109, 24.474, 24.761, 24.984, 25.099, 25.264, 25.304, 25.987, 26.42, 27.439,
    27.859, 28.087, 28.141, 28.278, 29.183, 29.477, 29.527, 29.97, 30.591, 31.034,
    33.157, 33.705, 34.999, 35.294, 35.706, 35.892, 36.051, 36.7, 36.969, 37.753,
    37.872, 38.093, 38.159, 38.333, 38.615, 39.627, 39.698, 40.145, 41.154, 41.39,
    42.301, 43.432, 45.724, 47.349, 48.566, 49.344, 50.628, 50.835, 50.961, 51.833,
    52.62, 53.074, 53.199, 53.274, 53.416, 53.983, 57.101, 57.656, 58.959, 59.237,
    62.221, 62.517, 63.494, 64.667, 64.958, 65.688, 66.398, 68.196, 68.369, 69.269,
    71.449, 71.689, 71.939, 73.649, 73.949, 74.049, 74.309, 79.9, 83.64,
], dtype=float)

rng = np.random.default_rng(20260809)

# ==============================================================================
# SECTION 0: DATASET INTEGRITY & MARGINAL RENEWAL FITS
# ==============================================================================
print("=" * 78)
print("SECTION 0: GPTS2020 DATASET INTEGRITY & MARGINAL DISTRIBUTION AUDIT")
print("=" * 78)

durs = np.diff(GPTS2020_BOUNDS)
durs_int = durs[1:-1]               # 297 complete uncensored interior chrons
rev_times = GPTS2020_BOUNDS[1:-1]   # 298 polarity reversals
T_obs = GPTS2020_BOUNDS[-1]         # 156.905 Ma
L_cns = durs.max()                  # 37.314 Myr (C34n: 83.650-120.964 Ma)
idx_cns = int(np.argmax(durs))
lam_bar = len(rev_times) / T_obs

assert len(GPTS2020_BOUNDS) == 300
assert np.all(durs > 0.0)
assert len(durs) == 299 and len(durs_int) == 297 and len(rev_times) == 298
assert abs(T_obs - 156.905) < 1e-9
assert abs(GPTS2020_BOUNDS[idx_cns] - 83.650) < 1e-9
assert abs(GPTS2020_BOUNDS[idx_cns + 1] - 120.964) < 1e-9
assert abs(L_cns - 37.314) < 1e-9
assert abs(durs.min() - 0.023) < 1e-9
assert np.all(np.diff(CK95_BOUNDS) > 0) and len(CK95_BOUNDS) == 185
assert np.all(np.diff(GTS12_BOUNDS) > 0) and len(GTS12_BOUNDS) == 189

print(f"GPTS2020: {len(durs)} chrons ({len(durs_int)} interior), {len(rev_times)} reversals, T_obs={T_obs:.3f} Ma")
print(f"  Mean rate lam_bar = {lam_bar:.4f} Myr^-1; min={durs.min()*1e3:.1f} kyr, median={np.median(durs):.3f} Myr, "
      f"mean={durs.mean():.4f} Myr, max(C34n)={L_cns:.3f} Myr, CV={durs.std(ddof=1)/durs.mean():.3f}")

# Marginal fits on complete interior chrons (incl & excl CNS):
durs_int_nocns = np.delete(durs_int, np.argmax(durs_int))
for lbl, arr in [("All interior (n=297, incl CNS)", durs_int), ("Interior excl CNS (n=296)", durs_int_nocns)]:
    print(f"\n  Marginal fits [{lbl}]:")
    lam_e = 1.0 / arr.mean()
    ll_e = np.sum(stats.expon.logpdf(arr, scale=1.0 / lam_e))
    ks_e = stats.kstest(arr, 'expon', args=(0.0, 1.0 / lam_e))
    ag, _, sg = stats.gamma.fit(arr, floc=0.0)
    ll_g = np.sum(stats.gamma.logpdf(arr, ag, scale=sg))
    ks_g = stats.kstest(arr, 'gamma', args=(ag, 0.0, sg))
    bw, _, sw = stats.weibull_min.fit(arr, floc=0.0)
    ll_w = np.sum(stats.weibull_min.logpdf(arr, bw, scale=sw))
    ks_w = stats.kstest(arr, 'weibull_min', args=(bw, 0.0, sw))
    sl, _, scl = stats.lognorm.fit(arr, floc=0.0)
    ll_l = np.sum(stats.lognorm.logpdf(arr, sl, scale=scl))
    ks_l = stats.kstest(arr, 'lognorm', args=(sl, 0.0, scl))
    al, _, slx = stats.lomax.fit(arr, floc=0.0)
    ll_p = np.sum(stats.lomax.logpdf(arr, al, scale=slx))
    ks_p = stats.kstest(arr, 'lomax', args=(al, 0.0, slx))
    print(f"    Exponential      (lam={lam_e:.3f}):          logL={ll_e:7.2f}, AIC={2-2*ll_e:6.2f}, KS D={ks_e.statistic:.4f} (p={ks_e.pvalue:.4f})")
    print(f"    Gamma            (k={ag:.3f}):            logL={ll_g:7.2f}, AIC={4-2*ll_g:6.2f}, KS D={ks_g.statistic:.4f} (p={ks_g.pvalue:.4f})")
    print(f"    Weibull          (beta={bw:.3f}):         logL={ll_w:7.2f}, AIC={4-2*ll_w:6.2f}, KS D={ks_w.statistic:.4f} (p={ks_w.pvalue:.4f})")
    print(f"    Lognormal (RS07) (sig={sl:.3f}, med={scl:.3f}): logL={ll_l:7.2f}, AIC={4-2*ll_l:6.2f}, KS D={ks_l.statistic:.4f} (p={ks_l.pvalue:.4f})")
    print(f"    Lomax/Pareto-II  (alpha={al:.3f}):        logL={ll_p:7.2f}, AIC={4-2*ll_p:6.2f}, KS D={ks_p.statistic:.4f} (p={ks_p.pvalue:.4f})")
    assert ks_l.pvalue > 0.70, "Lognormal marginally fits GPTS2020 cleanly!"

# ==============================================================================
# SECTION 1: THEOREM 1 — EXACT DISTRIBUTION-FREE REJECTION OF STATIONARY RENEWALS
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 1: THEOREM 1 — EXACT EXCHANGEABILITY TESTS (ALL STATIONARY RENEWALS)")
print("=" * 78)

def rank_stats(x, max_lag=10):
    n = len(x)
    r = stats.rankdata(x)
    z = (r - r.mean()) / r.std(ddof=0)
    ac = np.array([np.dot(z[:-k], z[k:]) / n for k in range(1, max_lag + 1)])
    ks = np.arange(1, max_lag + 1)
    Q = n * (n + 2) * np.sum((ac ** 2) / (n - ks))
    cusum = np.max(np.abs(np.cumsum(z))) / math.sqrt(n)
    idx = np.arange(n, dtype=float)
    z_idx = (idx - idx.mean()) / idx.std(ddof=0)
    rho_tr = float(np.dot(z_idx, z) / n)
    return ac[0], Q, cusum, rho_tr

def exact_perm_test(x, n_perm=50000, max_lag=10):
    """Exact finite-sample distribution-free permutation test (Phipson & Smyth)
    alongside clearly separated asymptotic approximations (chi2_10 for Q, t for rho)."""
    n = len(x)
    r = stats.rankdata(x)
    z = (r - r.mean()) / r.std(ddof=0)
    idx_vec = np.arange(n, dtype=float)
    z_idx = (idx_vec - idx_vec.mean()) / idx_vec.std(ddof=0)
    r1_obs, Q_obs, C_obs, rho_obs = rank_stats(x, max_lag)
    cnt_r1 = cnt_Q = cnt_C = cnt_rho = 0
    batch = 2500
    for _ in range(n_perm // batch):
        idx = np.argsort(rng.random((batch, n)), axis=1)
        Z = z[idx]
        ac1 = np.sum(Z[:, :-1] * Z[:, 1:], axis=1) / n
        Q_p = np.zeros(batch)
        for k in range(1, max_lag + 1):
            ack = np.sum(Z[:, :-k] * Z[:, k:], axis=1) / n
            Q_p += (ack ** 2) / (n - k)
        Q_p *= n * (n + 2)
        C_p = np.max(np.abs(np.cumsum(Z, axis=1)), axis=1) / math.sqrt(n)
        rho_p = (Z @ z_idx) / n
        cnt_r1 += int(np.sum(np.abs(ac1) >= abs(r1_obs)))
        cnt_Q += int(np.sum(Q_p >= Q_obs))
        cnt_C += int(np.sum(C_p >= C_obs))
        cnt_rho += int(np.sum(np.abs(rho_p) >= abs(rho_obs)))
    # Strictly finite-sample exact distribution-free Monte Carlo permutation p-values:
    p_r1 = (cnt_r1 + 1) / (n_perm + 1)
    p_Q = (cnt_Q + 1) / (n_perm + 1)
    p_C = (cnt_C + 1) / (n_perm + 1)
    p_rho_perm = (cnt_rho + 1) / (n_perm + 1)
    # Asymptotic reference p-values (NOT finite-sample distribution-free):
    p_Q_asy = float(stats.chi2.sf(Q_obs, max_lag))
    p_rho_asy = float(stats.spearmanr(np.arange(n), x).pvalue)
    return r1_obs, p_r1, Q_obs, p_Q, p_Q_asy, C_obs, p_C, rho_obs, p_rho_perm, p_rho_asy

# Define exact sub-sequences (all complete uncensored interior chrons!)
durs_c_int = durs[1:idx_cns]            # C1r.1r .. C33r (n=187, 0.773-83.650 Ma)
durs_c_no33 = durs[1:idx_cns - 2]       # C1r.1r .. C32r.2r (n=185, excl C33n & C33r)
durs_m_int = durs[idx_cns + 1:-1]       # M0r .. M29n.1r (n=109, 120.964-156.829 Ma)
durs_ck95_int = np.diff(CK95_BOUNDS)[1:-1]
durs_gts12_int = np.diff(GTS12_BOUNDS)[1:-1]

assert len(durs_c_int) == 187 and len(durs_c_no33) == 185 and len(durs_m_int) == 109
assert len(durs_ck95_int) == 182 and len(durs_gts12_int) == 186

# Comparison of raw (Pearson, cf. Naidu 1975) vs rank (Spearman) lag-1..5 autocorrelations:
print("1A. Raw (Pearson, cf. Naidu 1975) vs Rank Autocorrelations (lags 1-5):")
for lbl, arr in [
    ("GPTS2020 full interior (incl CNS, n=297)", durs_int),
    ("GPTS2020 interior (CNS deleted,   n=296)", durs_int_nocns),
    ("GPTS2020 C-seq (0.77-83.65 Ma,    n=187)", durs_c_int),
    ("GPTS2020 M-seq (120.96-156.83 Ma, n=109)", durs_m_int),
]:
    xc = arr - arr.mean()
    ac_raw = [float(np.dot(xc[:-k], xc[k:]) / np.dot(xc, xc)) for k in range(1, 6)]
    r = stats.rankdata(arr); z = (r - r.mean()) / r.std(ddof=0)
    ac_rk = [float(np.dot(z[:-k], z[k:]) / len(arr)) for k in range(1, 6)]
    print(f"  {lbl}:")
    print(f"    raw  lags 1-5 = {[round(v, 4) for v in ac_raw]}")
    print(f"    rank lags 1-5 = {[round(v, 4) for v in ac_rk]}")

N_PERM = 50000
print(f"\n1B. Exact Distribution-Free Permutation Tests ({N_PERM:,} perms; floor=1/{N_PERM+1}={1/(N_PERM+1):.2e})")
print("    Note: chi2_10 and t p-values are ASYMPTOTIC approximations, NOT finite-sample distribution-free.")
th1_results = {}
for name, arr in [
    ("GPTS2020 full interior (incl CNS)", durs_int),
    ("GPTS2020 interior (CNS deleted)",   durs_int_nocns),
    ("GPTS2020 C-seq (0.77-83.65 Ma)",    durs_c_int),
    ("GPTS2020 C-seq excl C33n/C33r",     durs_c_no33),
    ("GPTS2020 M-seq (120.96-156.83 Ma)", durs_m_int),
    ("CK95 C-seq interior (0.78-79.08)",  durs_ck95_int),
    ("GTS12 C-seq interior (0.78-79.90)", durs_gts12_int),
]:
    res = exact_perm_test(arr, n_perm=N_PERM)
    th1_results[name] = res
    r1, pr1, Q, pQ, pQa, C, pC, rho, prho_p, prho_a = res
    print(f"  {name:34s} (n={len(arr):3d}): r1={r1:+.4f} (p_perm={pr1:.2e}) | "
          f"Q(10)={Q:6.2f} (p_perm={pQ:.2e}, asy_chi2={pQa:.2e}) | "
          f"CUSUM={C:.3f} (p_perm={pC:.2e}) | rho={rho:+.4f} (p_perm={prho_p:.2e}, asy_t={prho_a:.2e})")

assert th1_results["GPTS2020 full interior (incl CNS)"][2] > 100.0
assert th1_results["GPTS2020 full interior (incl CNS)"][3] <= 1.0 / (N_PERM + 1) + 1e-12
assert th1_results["GPTS2020 full interior (incl CNS)"][4] < 1e-16
assert th1_results["GPTS2020 interior (CNS deleted)"][3] <= 1.0 / (N_PERM + 1) + 1e-12
assert th1_results["GPTS2020 interior (CNS deleted)"][4] < 1e-15
assert th1_results["GPTS2020 C-seq (0.77-83.65 Ma)"][3] <= 1.0 / (N_PERM + 1) + 1e-12
assert th1_results["GPTS2020 C-seq (0.77-83.65 Ma)"][7] > 0.40
assert th1_results["GPTS2020 M-seq (120.96-156.83 Ma)"][3] < 1e-3
assert th1_results["GPTS2020 M-seq (120.96-156.83 Ma)"][7] < -0.40
assert th1_results["CK95 C-seq interior (0.78-79.08)"][3] <= 1.0 / (N_PERM + 1) + 1e-12
assert th1_results["GTS12 C-seq interior (0.78-79.90)"][3] <= 1.0 / (N_PERM + 1) + 1e-12

# 1C. Numerical check: Stationary 1D bistable Fokker-Planck barrier-crossing process
# produces i.i.d. asymptotically exponential waiting times (renewal process -> excluded by Theorem 1,
# NOT a Cox process covered by Theorem 2):
print("\n1C. Bistable 1D Fokker-Planck Barrier-Crossing Check (Renewal, NOT Cox):")
rng_fp = np.random.default_rng(20260810)
sigma_fp = 0.45
dt_fp = 0.01
sqrt_dt_fp = math.sqrt(dt_fp)
x_fp = 1.0; pol_fp = 1; t_fp = 0.0; rev_fp = []
while len(rev_fp) < 600:
    dw = rng_fp.normal(0.0, sqrt_dt_fp, size=100000)
    for w in dw:
        x_fp = x_fp + (x_fp - x_fp * x_fp * x_fp) * dt_fp + sigma_fp * w
        t_fp += dt_fp
        if pol_fp == 1 and x_fp < -0.8:
            pol_fp = -1; rev_fp.append(t_fp)
            if len(rev_fp) >= 600: break
        elif pol_fp == -1 and x_fp > 0.8:
            pol_fp = 1; rev_fp.append(t_fp)
            if len(rev_fp) >= 600: break
dts_fp = np.diff(rev_fp)
r1_fp, Q_fp, _, _ = rank_stats(dts_fp, max_lag=10)
ks_fp = stats.kstest(dts_fp, 'expon', args=(0.0, dts_fp.mean()))
p_fp_r1 = stats.spearmanr(dts_fp[:-1], dts_fp[1:]).pvalue
print(f"  1D double-well Langevin SDE (n={len(dts_fp)} crossings): CV={dts_fp.std(ddof=1)/dts_fp.mean():.3f}, "
      f"KS vs Exp p={ks_fp.pvalue:.3f}, lag-1 rank r1={r1_fp:+.4f} (p={p_fp_r1:.3f}), Q(10)={Q_fp:.2f} (asy_chi2 p={stats.chi2.sf(Q_fp,10):.3f})")
assert ks_fp.pvalue > 0.05 and p_fp_r1 > 0.05

# ==============================================================================
# SECTION 2: THEOREM 2 — DIRICHLET-FORM / FEYNMAN-KAC COX BOUNDS & CT-MMPP
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 2: THEOREM 2 — COX-PROCESS DIRICHLET BOUNDS, COUNTEREXAMPLE & CT-MMPP")
print("=" * 78)

def mu_min_closed(gamma_s, l_bar, l_upper):
    """Exact closed-form Corollary 2A/2B lower bound on survival decay rate mu_*."""
    disc = (gamma_s + l_upper) ** 2 - 4.0 * gamma_s * l_bar
    return (2.0 * gamma_s * l_bar) / (gamma_s + l_upper + math.sqrt(max(0.0, disc)))

def look_elsewhere_bound(mu, T_total, L):
    """Exact non-asymptotic look-elsewhere upper bound on P(exists empty window of length L in [0, T_total])
    using mesh delta = 1 / mu (valid whenever mu * L > 1)."""
    if mu * L <= 1.0:
        return 1.0
    M = math.ceil(mu * (T_total - L))
    return min(1.0, M * math.exp(1.0 - mu * L))

# 2A. Algebraic & Numerical Proof Checks for Theorem 2:
print("2A. Algebraic & Numerical Proof Checks for Theorem 2 (Cox processes):")
lam_grid = np.linspace(0.0, 50.0, 1000)
for c_val in [0.1, 1.0, 5.0]:
    for leff in [2.0, 6.0, 15.0]:
        Q_lam = (1.0 / c_val) - ((2.0 * leff + c_val) / (c_val * (leff + c_val) ** 2)) * lam_grid \
                + (1.0 / (c_val * (leff + c_val) ** 2)) * (lam_grid ** 2)
        lhs = Q_lam - 1.0 / (lam_grid + c_val)
        rhs = (lam_grid * (lam_grid - leff) ** 2) / (c_val * ((leff + c_val) ** 2) * (lam_grid + c_val))
        assert np.max(np.abs(lhs - rhs) / (1.0 + np.abs(rhs))) < 1e-13
        assert np.all(lhs >= -1e-12)

max_ratio_eff = 0.0
max_ratio_max = 0.0
for _ in range(100):
    K = 5
    Q = rng.exponential(1.0, size=(K, K))
    np.fill_diagonal(Q, 0.0)
    np.fill_diagonal(Q, -Q.sum(axis=1))
    A = np.vstack([Q.T[:-1], np.ones((1, K))]); b = np.zeros(K); b[-1] = 1.0
    pi = np.linalg.solve(A, b)
    sp = np.sqrt(pi)
    S = 0.5 * ((sp[:, None] * Q) / sp[None, :] + ((sp[:, None] * Q) / sp[None, :]).T)
    gamma_s = -np.linalg.eigvalsh(S)[-2]
    lams = rng.exponential(2.0, size=K)
    l_bar_r = float(np.dot(pi, lams))
    l_max_r = float(np.max(lams))
    l_eff_r = float(np.dot(pi, lams ** 2) / l_bar_r)
    L_test = 2.0
    surv_exact = float(pi @ linalg.expm((Q - np.diag(lams)) * L_test) @ np.ones(K))
    b_eff = math.exp(-mu_min_closed(gamma_s, l_bar_r, l_eff_r) * L_test)
    b_max = math.exp(-mu_min_closed(gamma_s, l_bar_r, l_max_r) * L_test)
    assert surv_exact <= b_eff + 1e-12
    assert b_eff <= b_max + 1e-12
    max_ratio_eff = max(max_ratio_eff, surv_exact / b_eff)
    max_ratio_max = max(max_ratio_max, surv_exact / b_max)

g_chk = 2.0; lb_chk = 1.9; lm_chk = 15.0; p1_chk = lb_chk / lm_chk; p0_chk = 1.0 - p1_chk
Q2_chk = np.array([[-g_chk * p1_chk, g_chk * p1_chk], [g_chk * p0_chk, -g_chk * p0_chk]])
M2_chk = Q2_chk - np.diag([0.0, lm_chk])
mu_exact_2 = -np.max(np.linalg.eigvals(M2_chk).real)
mu_closed_2 = mu_min_closed(g_chk, lb_chk, lm_chk)
assert abs(mu_exact_2 - mu_closed_2) < 1e-13
print(f"  100 random 5-state non-reversible CTMCs: 0 violations (max surv/bound_eff={max_ratio_eff:.4f}, "
      f"max surv/bound_max={max_ratio_max:.4f}); Bernoulli sharpness diff={abs(mu_exact_2 - mu_closed_2):.2e}")

# 2B. Empirical Inversion on GPTS2020 & Necessity of a Rate Ceiling (Counterexample!)
print("\n2B. Non-Asymptotic Dirichlet-Form Superchron Bounds (Conditional on Rate Ceiling lambda_up):")
tau_d = 0.056  # Myr (56 kyr, Meduri & Wicht 2016)
tau_c = 1.5e-4 # Myr (150 yr, Olson & Amit 2015)
th2_bounds = {}
for l_up in [4.0, 6.0, 10.0, 15.0, 30.0, 100.0, 1000.0, 10000.0]:
    p0_max = 1.0 - lam_bar / l_up
    mu_td = mu_min_closed(1.0 / tau_d, lam_bar, l_up)
    P_td_fix = math.exp(-mu_td * L_cns)
    P_td = look_elsewhere_bound(mu_td, T_obs, L_cns)
    P_td_earth = look_elsewhere_bound(mu_td, 4500.0, L_cns)
    mu_tc = mu_min_closed(1.0 / tau_c, lam_bar, l_up)
    P_tc = look_elsewhere_bound(mu_tc, T_obs, L_cns)
    tp_05 = optimize.brentq(lambda tp: look_elsewhere_bound(mu_min_closed(1.0 / tp, lam_bar, l_up), T_obs, L_cns) - 0.05, 1e-4, 50.0)
    tp_01 = optimize.brentq(lambda tp: look_elsewhere_bound(mu_min_closed(1.0 / tp, lam_bar, l_up), T_obs, L_cns) - 0.01, 1e-4, 50.0)
    th2_bounds[l_up] = (P_td_fix, P_td, P_td_earth, tp_05, tp_01)
    print(f"  l_up={l_up:7.1f}/Myr (p0<={p0_max*100:6.3f}%): P_LE(tau_c)<={P_tc:.2e} | "
          f"P_fix(tau_d)<={P_td_fix:.2e}, P_LE(tau_d)<={P_td:.2e} (4.5Gyr:{P_td_earth:.2e}) | "
          f"tau_P_min(0.05)={tp_05:.4f}, (0.01)={tp_01:.4f} Myr")

assert th2_bounds[4.0][3] > 2.34 and th2_bounds[30.0][3] < 0.301 and th2_bounds[30.0][3] > 0.299
assert th2_bounds[15.0][1] < 2.0e-15 and th2_bounds[30.0][1] < 1.0e-9

# Explicit verification of the unbounded-rate counterexample (2-state chain: lambda in {0, 10000}/Myr, tau_P = 56 kyr):
lam_ce = 10000.0
gam_ce = 1.0 / tau_d
p1_ce = lam_bar / lam_ce
p0_ce = 1.0 - p1_ce
Q_ce = np.array([[-gam_ce * p1_ce, gam_ce * p1_ce], [gam_ce * p0_ce, -gam_ce * p0_ce]])
pi_ce = np.array([p0_ce, p1_ce])
surv_ce_exact = float(pi_ce @ linalg.expm((Q_ce - np.diag([0.0, lam_ce])) * L_cns) @ np.ones(2))
mu_ce = mu_min_closed(gam_ce, lam_bar, lam_ce)
surv_ce_bound = math.exp(-mu_ce * L_cns)
stay0_ce = 1.0 / (gam_ce * p1_ce)
stay1_ce_kyr = 1e3 / (gam_ce * p0_ce)
burst_ce = lam_ce / (gam_ce * p0_ce)
# Monte Carlo look-elsewhere probability for the counterexample (2,000 runs):
rng_ce = np.random.default_rng(20260811)
n_ce_mc = 2000
hits_ce = 0
for _ in range(n_ce_mc):
    st_ce = 1 if rng_ce.random() < p1_ce else 0
    t_ce = 0.0; evs_ce = [0.0]
    while t_ce < T_obs:
        dt_sw = rng_ce.exponential(1.0 / (gam_ce * p0_ce if st_ce == 1 else gam_ce * p1_ce))
        t_nx = min(t_ce + dt_sw, T_obs)
        if st_ce == 1:
            n_ev = rng_ce.poisson(lam_ce * (t_nx - t_ce))
            if n_ev > 0:
                evs_ce.extend(np.sort(rng_ce.uniform(t_ce, t_nx, size=n_ev)).tolist())
        t_ce = t_nx; st_ce = 1 - st_ce
    evs_ce.append(T_obs)
    if np.max(np.diff(evs_ce)) >= L_cns:
        hits_ce += 1
F5_ce = 1.0 + 2.0 * (lam_ce - lam_bar) * tau_d * (1.0 - (tau_d / 5.0) * (1.0 - math.exp(-5.0 / tau_d)))
F30_ce = 1.0 + 2.0 * (lam_ce - lam_bar) * tau_d * (1.0 - (tau_d / 30.0) * (1.0 - math.exp(-30.0 / tau_d)))
print("\n  Explicit Counterexample Without Rate Ceiling (2-state chain, lambda={0, 10000}/Myr, tau_P=56 kyr):")
print(f"    p0={p0_ce:.6f}, p1={p1_ce:.6e}; mean quiet stay={stay0_ce:.2f} Myr, mean burst={stay1_ce_kyr:.2f} kyr ({burst_ce:.1f} revs/burst)")
print(f"    Exact P_pi(N([0, {L_cns:.3f} Myr]) = 0) = {surv_ce_exact:.4f} (bound exp(-mu_min*L) = {surv_ce_bound:.4f})")
print(f"    MC look-elsewhere P(gap >= {L_cns:.3f} Myr in [0, {T_obs:.3f} Ma]) = {hits_ce/n_ce_mc:.4f} ({hits_ce}/{n_ce_mc})")
print(f"    Population Fano: F(5)={F5_ce:.2f}, F(30)={F30_ce:.2f}, rate-free ratio (F(30)-1)/(F(5)-1)={(F30_ce-1)/(F5_ce-1):.4f}")
assert abs(surv_ce_exact - 0.8812) < 0.001

# 2C. Multiscale Fano-Factor Ceiling, Exact Analytic Elasticity Proof, & Finite-Sample MC
print("\n2C. Multiscale Fano-Factor Ceiling & Exact Analytic Elasticity Check:")
xm = np.linspace(0.05, 20.0, 2000)
Em = (np.exp(xm) - 1.0 - xm) / ((xm - 1.0) * np.exp(xm) + 1.0)
dEm_num = np.gradient(Em, xm)
dEm_exact = -2.0 * np.exp(xm) * (np.cosh(xm) - 1.0 - 0.5 * xm ** 2) / (((xm - 1.0) * np.exp(xm) + 1.0) ** 2)
assert np.max(np.abs(dEm_num[10:-10] - dEm_exact[10:-10])) < 1e-6
assert np.all(dEm_exact < 0.0)
print(f"  Analytic E_h'(x) < 0 verified to {np.max(np.abs(dEm_num[10:-10] - dEm_exact[10:-10])):.2e} across x in [0.05, 20].")

Ws = [5.0, 10.0, 20.0, 30.0]
F_obs = {}
for W in Ws:
    nb = int(T_obs // W)
    cnt, _ = np.histogram(rev_times, bins=np.arange(nb + 1) * W)
    F_obs[W] = cnt.var(ddof=1) / cnt.mean()

ratio_obs_30_5 = (F_obs[30.0] - 1.0) / (F_obs[5.0] - 1.0)
def two_scale_bound(W1, W2, tau_P):
    return (1.0 - (tau_P / W2) * (1.0 - math.exp(-W2 / tau_P))) / (1.0 - (tau_P / W1) * (1.0 - math.exp(-W1 / tau_P)))

print(f"  Observed F(W): " + ", ".join(f"F({int(W)})={F_obs[W]:.2f}" for W in Ws))
print(f"  Observed sample (F(30)-1)/(F(5)-1) = {ratio_obs_30_5:.3f} | Reversible population ceiling: "
      f"tau_d={two_scale_bound(5,30,tau_d):.4f}, tau_P=1Myr={two_scale_bound(5,30,1.0):.3f}, tau_P=5Myr={two_scale_bound(5,30,5.0):.3f}")

def sim_bernoulli_mmpp_F(tau_P, lam_max, n_sim=2000):
    gamma = 1.0 / tau_P
    p1 = lam_bar / lam_max; p0 = 1.0 - p1
    q01 = gamma * p1; q10 = gamma * p0
    F_sims = {W: np.empty(n_sim) for W in Ws}
    n5 = int(T_obs // 5.0); T5 = n5 * 5.0
    for s in range(n_sim):
        act5 = np.zeros(n5)
        state = 1 if rng.random() < p1 else 0
        t = 0.0
        while t < T5:
            dt = rng.exponential(1.0 / (q10 if state == 1 else q01))
            t_next = min(t + dt, T5)
            if state == 1:
                i0 = int(t // 5.0); i1 = int((t_next - 1e-12) // 5.0)
                if i0 == i1:
                    act5[i0] += (t_next - t)
                else:
                    act5[i0] += (i0 + 1) * 5.0 - t
                    if i1 > i0 + 1: act5[i0 + 1:i1] += 5.0
                    act5[i1] += t_next - i1 * 5.0
            t = t_next; state = 1 - state
        cnt5 = rng.poisson(lam_max * act5)
        for W in Ws:
            k = int(W // 5.0); nb = int(T_obs // W)
            cntW = cnt5[:nb * k].reshape(nb, k).sum(axis=1)
            m = cntW.mean()
            F_sims[W][s] = cntW.var(ddof=1) / m if m > 0 else 0.0
    return F_sims

for tau_P in [tau_d, 0.5]:
    Fs = sim_bernoulli_mmpp_F(tau_P, 15.0, n_sim=2000)
    print(f"  Finite-sample MC (2-state Bernoulli model, ASSUMED lam_max=15/Myr, tau_P={tau_P:.3f} Myr, 2000 runs):")
    for W in Ws:
        arr = Fs[W]
        ceil = 1.0 + 2.0 * (15.0 - lam_bar) * tau_P * (1.0 - (tau_P / W) * (1.0 - math.exp(-W / tau_P)))
        pmc = (int(np.sum(arr >= F_obs[W])) + 1) / (len(arr) + 1)
        print(f"    W={W:4.1f} Myr: F_obs={F_obs[W]:5.2f} | ceil={ceil:5.2f} | MC mean={arr.mean():5.2f}, 99%={np.quantile(arr,0.99):5.2f}, max={arr.max():5.2f}, p_MC={pmc:.3e}")
        if tau_P == tau_d:
            assert pmc < 1e-3
        if tau_P == 0.5 and W == 30.0:
            assert pmc < 0.02

# 2D. Parametric Finite-State Continuous-Time MMPP Fits & Profile-LRT Bounds
print("\n2D. Parametric Finite-State CT-MMPP Fits & Profile-LRT Bounds (Model-Specific, NOT General Dynamo Bounds):")

def mmpp_loglik_rev_fast(pi, Q, lams, dts):
    sp = np.sqrt(pi); inv_sp = 1.0 / sp
    M = Q - np.diag(lams)
    S = (sp[:, None] * M) * inv_sp[None, :]
    S = 0.5 * (S + S.T)
    w, U = np.linalg.eigh(S)
    A = inv_sp[:, None] * U
    B = U.T * sp[None, :]
    B_ev = B * lams[None, :]
    T = B_ev @ A
    b_ev_sum = B_ev.sum(axis=1)
    b_end_sum = B.sum(axis=1)
    E = np.exp(np.outer(dts, w))
    c = pi @ A
    ll = 0.0
    n_ev = len(dts) - 1
    if len(lams) == 2:
        t00, t01, t10, t11 = float(T[0, 0]), float(T[0, 1]), float(T[1, 0]), float(T[1, 1])
        bs0, bs1 = float(b_ev_sum[0]), float(b_ev_sum[1])
        c0, c1 = float(c[0]), float(c[1])
        e0_arr = E[:, 0].tolist(); e1_arr = E[:, 1].tolist()
        for idx in range(n_ev):
            u0 = c0 * e0_arr[idx]; u1 = c1 * e1_arr[idx]
            s = u0 * bs0 + u1 * bs1
            if s <= 0.0 or not math.isfinite(s): return -1e18
            ll += math.log(s)
            inv_s = 1.0 / s
            c0 = (u0 * t00 + u1 * t10) * inv_s
            c1 = (u0 * t01 + u1 * t11) * inv_s
        s_end = c0 * e0_arr[n_ev] * float(b_end_sum[0]) + c1 * e1_arr[n_ev] * float(b_end_sum[1])
        if s_end <= 0.0 or not math.isfinite(s_end): return -1e18
        return ll + math.log(s_end)
    elif len(lams) == 3:
        t00, t01, t02 = float(T[0,0]), float(T[0,1]), float(T[0,2])
        t10, t11, t12 = float(T[1,0]), float(T[1,1]), float(T[1,2])
        t20, t21, t22 = float(T[2,0]), float(T[2,1]), float(T[2,2])
        bs0, bs1, bs2 = float(b_ev_sum[0]), float(b_ev_sum[1]), float(b_ev_sum[2])
        c0, c1, c2 = float(c[0]), float(c[1]), float(c[2])
        e0_arr = E[:, 0].tolist(); e1_arr = E[:, 1].tolist(); e2_arr = E[:, 2].tolist()
        for idx in range(n_ev):
            u0 = c0 * e0_arr[idx]; u1 = c1 * e1_arr[idx]; u2 = c2 * e2_arr[idx]
            s = u0 * bs0 + u1 * bs1 + u2 * bs2
            if s <= 0.0 or not math.isfinite(s): return -1e18
            ll += math.log(s)
            inv_s = 1.0 / s
            c0 = (u0 * t00 + u1 * t10 + u2 * t20) * inv_s
            c1 = (u0 * t01 + u1 * t11 + u2 * t21) * inv_s
            c2 = (u0 * t02 + u1 * t12 + u2 * t22) * inv_s
        s_end = c0*e0_arr[n_ev]*float(b_end_sum[0]) + c1*e1_arr[n_ev]*float(b_end_sum[1]) + c2*e2_arr[n_ev]*float(b_end_sum[2])
        if s_end <= 0.0 or not math.isfinite(s_end): return -1e18
        return ll + math.log(s_end)
    for idx in range(n_ev):
        u = c * E[idx]
        s = float(u @ b_ev_sum)
        if s <= 0.0 or not math.isfinite(s): return -1e18
        ll += math.log(s)
        c = (u @ T) / s
    s_end = float((c * E[n_ev]) @ b_end_sum)
    if s_end <= 0.0 or not math.isfinite(s_end): return -1e18
    return ll + math.log(s_end)

def mmpp_loglik_expm(pi, Q, lams, dts):
    M = Q - np.diag(lams); v = pi.copy(); ll = 0.0
    for idx, dt in enumerate(dts):
        v = v @ linalg.expm(M * dt)
        if idx < len(dts) - 1: v = v * lams
        s = v.sum()
        if s <= 0.0 or not np.isfinite(s): return -1e18
        ll += math.log(s); v /= s
    return ll

def mmpp_loglik_gen_fast(Q, lams, dts):
    K = len(lams)
    A = np.vstack([Q.T[:-1], np.ones((1, K))]); b = np.zeros(K); b[-1] = 1.0
    try: pi = np.linalg.solve(A, b)
    except np.linalg.LinAlgError: return -1e18
    if np.any(pi < -1e-12): return -1e18
    pi = np.maximum(pi, 0.0); pi /= pi.sum()
    M = Q - np.diag(lams)
    w, V = np.linalg.eig(M)
    try: Vinv = np.linalg.inv(V)
    except np.linalg.LinAlgError: return -1e18
    if not np.isfinite(Vinv).all() or np.linalg.cond(V) > 1e8: return -1e18
    E = np.exp(np.outer(dts, w))
    v = pi.astype(np.complex128); ll = 0.0; n = len(dts)
    for idx in range(n):
        v = (((v @ V) * E[idx]) @ Vinv).real
        if idx < n - 1: v = v * lams
        s = v.sum()
        if s <= 0.0 or not np.isfinite(s): return -1e18
        ll += math.log(s); v /= s
    return ll

p_chk = np.array([0.2, 0.4, 0.4])
Q_chk = np.array([[-0.05, 0.04, 0.01], [0.02, -0.05, 0.03], [0.005, 0.03, -0.035]])
l_chk = np.array([0.05, 1.4, 4.4])
assert abs(mmpp_loglik_expm(p_chk, Q_chk, l_chk, durs) - mmpp_loglik_rev_fast(p_chk, Q_chk, l_chk, durs)) < 1e-11

def make_Q_rev(p_raw, c_raw, K, gamma_target=None):
    p = np.exp(p_raw - np.max(p_raw)); p = np.append(p, 1.0); p /= p.sum()
    if np.min(p) < 1e-6: return None, None, None
    Q = np.zeros((K, K)); idx = 0
    for i in range(K):
        for j in range(i + 1, K):
            cij = math.exp(c_raw[idx]); idx += 1
            Q[i, j] = cij / p[i]; Q[j, i] = cij / p[j]
    for i in range(K): Q[i, i] = -np.sum(Q[i, :])
    sp = np.sqrt(p); S = 0.5 * ((sp[:, None] * Q) / sp[None, :] + ((sp[:, None] * Q) / sp[None, :]).T)
    gap = -np.linalg.eigvalsh(S)[-2]
    if gap <= 1e-14: return None, None, None
    if gamma_target is not None:
        Q = Q * (gamma_target / gap); gap = gamma_target
    return p, Q, gap

def fit_K2(dts, lam0_zero=False, gamma_fixed=None):
    if lam0_zero:
        bnds = [(-4, 4), (-6, 6)] if gamma_fixed is not None else [(-4, 4), (-6, 6), (-8, 4)]
        x0 = [math.log(3.0), 0.0] if gamma_fixed is not None else [math.log(3.0), 0.0, -1.5]
        def obj(x):
            lams = np.array([0.0, math.exp(x[0])])
            p0 = 1.0 / (1.0 + math.exp(-x[1])); p = np.array([p0, 1.0 - p0])
            g = gamma_fixed if gamma_fixed is not None else math.exp(x[2])
            Q = np.array([[-g * p[1], g * p[1]], [g * p[0], -g * p[0]]])
            return -mmpp_loglik_rev_fast(p, Q, lams, dts)
        res = optimize.minimize(obj, x0, method='L-BFGS-B', bounds=bnds)
        x = res.x; p0 = 1.0 / (1.0 + math.exp(-x[1]))
        g = gamma_fixed if gamma_fixed is not None else math.exp(x[2])
        return -res.fun, np.array([0.0, math.exp(x[0])]), np.array([p0, 1.0 - p0]), 1.0 / g
    else:
        bnds = [(-6, 4), (-4, 4), (-6, 6)] if gamma_fixed is not None else [(-6, 4), (-4, 4), (-6, 6), (-8, 4)]
        best = (-1e18, None)
        n_st = 1 if gamma_fixed is not None else 3
        for st in range(n_st):
            x0 = [math.log(0.5), math.log(3.8), 0.0] if gamma_fixed is not None else [math.log(0.5), math.log(3.8), 0.0, -2.5]
            if st > 0: x0 = list(np.clip(np.array(x0) + rng.normal(0, 0.6, len(x0)), [b[0]+0.1 for b in bnds], [b[1]-0.1 for b in bnds]))
            def obj(x):
                lams = np.exp(x[:2])
                p0 = 1.0 / (1.0 + math.exp(-x[2])); p = np.array([p0, 1.0 - p0])
                g = gamma_fixed if gamma_fixed is not None else math.exp(x[3])
                Q = np.array([[-g * p[1], g * p[1]], [g * p[0], -g * p[0]]])
                return -mmpp_loglik_rev_fast(p, Q, lams, dts)
            res = optimize.minimize(obj, x0, method='L-BFGS-B', bounds=bnds, options={'maxiter': 150})
            if -res.fun > best[0]: best = (-res.fun, res.x)
        x = best[1]; lams = np.exp(x[:2]); p0 = 1.0 / (1.0 + math.exp(-x[2])); p = np.array([p0, 1.0 - p0])
        g = gamma_fixed if gamma_fixed is not None else math.exp(x[3])
        order = np.argsort(lams)
        return best[0], lams[order], p[order], 1.0 / g

def fit_rev_K(K, dts, n_starts=3, gamma_fixed=None, x_init=None):
    n_c = K * (K - 1) // 2
    n_c_free = n_c if gamma_fixed is None else n_c - 1
    bnds = [(-8, 4)] * K + [(-6, 6)] * (K - 1) + [(-10, 4)] * n_c_free
    best = (-1e18, None)
    for st in range(n_starts):
        if st == 0 and x_init is not None:
            x0 = np.clip(x_init.copy(), [b[0]+0.1 for b in bnds], [b[1]-0.1 for b in bnds])
        else:
            l0 = np.log([0.04, 1.4, 4.4]) if K == 3 else np.log([0.02, 0.8, 2.5, 5.5])
            p0 = np.zeros(K - 1); c0 = np.full(n_c_free, -3.5 if gamma_fixed is None else 0.0)
            x0 = np.concatenate([l0, p0, c0])
            if st > 0: x0 = np.clip(x0 + rng.normal(0, 0.5, len(x0)), [b[0]+0.1 for b in bnds], [b[1]-0.1 for b in bnds])
        def obj(x):
            lams = np.exp(x[:K])
            cr = x[2*K-1:] if gamma_fixed is None else np.append(x[2*K-1:], 0.0)
            p, Q, _ = make_Q_rev(x[K:2*K-1], cr, K, gamma_fixed)
            if p is None: return 1e18
            return -mmpp_loglik_rev_fast(p, Q, lams, dts)
        res = optimize.minimize(obj, x0, method='L-BFGS-B', bounds=bnds, options={'maxiter': 150})
        if -res.fun > best[0]: best = (-res.fun, res.x)
    x = best[1]; lams = np.exp(x[:K])
    cr = x[2*K-1:] if gamma_fixed is None else np.append(x[2*K-1:], 0.0)
    p, Q, gap = make_Q_rev(x[K:2*K-1], cr, K, gamma_fixed)
    order = np.argsort(lams)
    return best[0], lams[order], p[order], Q[np.ix_(order, order)], 1.0 / gap, x

ll1 = len(rev_times) * math.log(lam_bar) - lam_bar * T_obs
bic1 = 1 * math.log(len(durs)) - 2 * ll1
ll2z, l2z, p2z, t2z = fit_K2(durs, lam0_zero=True)
bic2z = 3 * math.log(len(durs)) - 2 * ll2z
ll2, l2, p2, t2 = fit_K2(durs, lam0_zero=False)
bic2 = 4 * math.log(len(durs)) - 2 * ll2
t2_95 = optimize.brentq(lambda tp: 2.0 * (ll2 - fit_K2(durs, False, 1.0 / tp)[0]) - 3.841459, 1.0, 10.0, xtol=0.02)
t2_99 = optimize.brentq(lambda tp: 2.0 * (ll2 - fit_K2(durs, False, 1.0 / tp)[0]) - 6.634897, 0.5, 8.0, xtol=0.02)
ll2_td = fit_K2(durs, False, 1.0 / tau_d)[0]

ll3, l3, p3, Q3_opt, t3, x3_opt = fit_rev_K(3, durs, n_starts=3)
bic3 = 8 * math.log(len(durs)) - 2 * ll3
x3_prof_init = np.concatenate([x3_opt[:5], np.clip(x3_opt[5:7] - x3_opt[7], -6, 3)])
ll3_td = fit_rev_K(3, durs, n_starts=3, gamma_fixed=1.0 / tau_d, x_init=x3_prof_init)[0]
t3_95 = optimize.brentq(lambda tp: 2.0 * (ll3 - fit_rev_K(3, durs, n_starts=1, gamma_fixed=1.0 / tp, x_init=x3_prof_init)[0]) - 3.841459, 8.0, 14.0, xtol=0.05)
t3_99 = optimize.brentq(lambda tp: 2.0 * (ll3 - fit_rev_K(3, durs, n_starts=1, gamma_fixed=1.0 / tp, x_init=x3_prof_init)[0]) - 6.634897, 5.0, 10.0, xtol=0.05)

bnds_nr = [(-8, 4)] * 3 + [(-10, 3)] * 6
best_nr = (-1e18, None)
r3_init = np.log(np.maximum([Q3_opt[0,1], Q3_opt[0,2], Q3_opt[1,0], Q3_opt[1,2], Q3_opt[2,0], Q3_opt[2,1]], 1e-4))
x_nr_base = np.concatenate([np.log(l3), r3_init])
for st in range(3):
    x0 = x_nr_base.copy() if st == 0 else x_nr_base + rng.normal(0, 0.5, 9)
    x0 = np.clip(x0, [b[0]+0.1 for b in bnds_nr], [b[1]-0.1 for b in bnds_nr])
    def obj_nr(x):
        lams = np.exp(x[:3]); r = np.exp(x[3:])
        Q = np.array([[-(r[0]+r[1]), r[0], r[1]], [r[2], -(r[2]+r[3]), r[3]], [r[4], r[5], -(r[4]+r[5])]])
        return -mmpp_loglik_gen_fast(Q, lams, durs)
    res = optimize.minimize(obj_nr, x0, method='L-BFGS-B', bounds=bnds_nr, options={'maxiter': 150})
    if -res.fun > best_nr[0]: best_nr = (-res.fun, res.x)
ll3_nr = best_nr[0]; rnr = np.exp(best_nr[1][3:])
Qnr = np.array([[-(rnr[0]+rnr[1]), rnr[0], rnr[1]], [rnr[2], -(rnr[2]+rnr[3]), rnr[3]], [rnr[4], rnr[5], -(rnr[4]+rnr[5])]])
pinr = np.linalg.solve(np.vstack([Qnr.T[:-1], np.ones((1, 3))]), np.array([0., 0., 1.]))
sp = np.sqrt(pinr); M0 = (sp[:, None] * Qnr) / sp[None, :]; tau3_nr = -1.0 / np.linalg.eigvalsh(0.5 * (M0 + M0.T))[-2]
bic3_nr = 9 * math.log(len(durs)) - 2 * ll3_nr

ll4, l4, p4, _, t4, _ = fit_rev_K(4, durs, n_starts=2)
bic4 = 13 * math.log(len(durs)) - 2 * ll4

durs_c_full = durs[:idx_cns]
T_c = GPTS2020_BOUNDS[idx_cns]
ll1_c = (len(durs_c_full) - 1) * math.log((len(durs_c_full) - 1) / T_c) - (len(durs_c_full) - 1)
ll2_c, l2_c, p2_c, t2_c = fit_K2(durs_c_full, lam0_zero=False)
ll2_c_td = fit_K2(durs_c_full, False, 1.0 / tau_d)[0]
t2c_95 = optimize.brentq(lambda tp: 2.0 * (ll2_c - fit_K2(durs_c_full, False, 1.0 / tp)[0]) - 3.841459, 0.5, 10.0, xtol=0.02)
t2c_99 = optimize.brentq(lambda tp: 2.0 * (ll2_c - fit_K2(durs_c_full, False, 1.0 / tp)[0]) - 6.634897, 0.5, 8.0, xtol=0.02)

print(f"  K=1 Poisson        : logL={ll1:8.3f}, BIC={bic1:6.2f}, lam={lam_bar:.4f}")
print(f"  K=2 (lam0=0)       : logL={ll2z:8.3f}, BIC={bic2z:6.2f}, lams={np.round(l2z,3)}, tau_P={t2z:.2f} Myr")
print(f"  K=2 (free)         : logL={ll2:8.3f}, BIC={bic2:6.2f}, lams={np.round(l2,3)}, tau_P={t2:.2f} Myr | 95% LB={t2_95:.2f}, 99% LB={t2_99:.2f} Myr | LRT(tau_d)={2*(ll2-ll2_td):.2f} (p_asy={stats.chi2.sf(2*(ll2-ll2_td),1):.2e})")
print(f"  K=3 (rev, BEST BIC): logL={ll3:8.3f}, BIC={bic3:6.2f}, lams={np.round(l3,3)}, pi={np.round(p3,3)}, tau_P={t3:.2f} Myr | 95% LB={t3_95:.2f}, 99% LB={t3_99:.2f} Myr | LRT(tau_d)={2*(ll3-ll3_td):.2f} (p_asy={stats.chi2.sf(2*(ll3-ll3_td),1):.2e})")
print(f"  K=3 (non-rev)      : logL={ll3_nr:8.3f}, BIC={bic3_nr:6.2f}, 2*(NR-Rev)={2*(ll3_nr-ll3):.3f} (p={stats.chi2.sf(max(0,2*(ll3_nr-ll3)),1):.3f}), tau_P(sym)={tau3_nr:.2f} Myr")
print(f"  K=4 (rev)          : logL={ll4:8.3f}, BIC={bic4:6.2f}, lams={np.round(l4,3)}, tau_P={t4:.2f} Myr")
print(f"  C-seq ONLY (0-83.65 Ma, NO CNS): K=1 logL={ll1_c:.3f}; K=2 logL={ll2_c:.3f}, lams={np.round(l2_c,3)}, tau_P={t2_c:.2f} Myr | 95% LB={t2c_95:.2f}, 99% LB={t2c_99:.2f} Myr | LRT(tau_d)={2*(ll2_c-ll2_c_td):.2f} (p_asy={stats.chi2.sf(2*(ll2_c-ll2_c_td),1):.2e})")

assert bic3 < bic2 - 20.0 and bic3 < bic4 - 20.0
assert 2.0 * (ll3 - ll2) > 40.0
assert 2.0 * (ll3 - ll3_td) > 220.0
assert t2_95 > 4.5 and t3_95 > 10.0 and t3_99 > 7.5 and t2c_95 > 3.5

# ==============================================================================
# SECTION 3: THEOREM 3 — RENEWAL NBU/NWU SIGN LAW, HAWKES COUNTEREXAMPLE & NHPP AUDIT
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 3: THEOREM 3 — RENEWAL SIGN LAW, HAWKES COUNTEREXAMPLE & NHPP AUDIT")
print("=" * 78)

def carbone_H(t_ev):
    dt = np.diff(t_ev)
    left = dt[:-1]; right = dt[1:]
    choose_left = (left <= right)
    idx = np.arange(len(left))
    valid = (choose_left & (idx >= 1)) | ((~choose_left) & (idx + 2 < len(dt)))
    d_min = np.where(choose_left, left, right)[valid]
    tau = dt[np.where(choose_left[valid], idx[valid] - 1, idx[valid] + 2)]
    denom = 2.0 * d_min + tau
    mask = denom > 0.0
    return (2.0 * d_min[mask]) / denom[mask]

_dt_chk = np.diff(rev_times)
_H_loop = np.array([
    2.0 * _dt_chk[i-1] / (2.0 * _dt_chk[i-1] + _dt_chk[i-2]) if (_dt_chk[i-1] <= _dt_chk[i])
    else 2.0 * _dt_chk[i] / (2.0 * _dt_chk[i] + _dt_chk[i+1])
    for i in range(1, len(rev_times) - 1)
    if ((_dt_chk[i-1] <= _dt_chk[i] and i - 2 >= 0) or (_dt_chk[i-1] > _dt_chk[i] and i + 1 < len(_dt_chk)))
])
assert np.allclose(carbone_H(rev_times), _H_loop, atol=1e-15)

def E_H_shifted_exp(a):
    """Exact closed form: E[H] = 1/2 + (a/2) * [1 - 3a * exp(3a) * E_1(3a)]."""
    if a == 0.0: return 0.5
    return 0.5 + 0.5 * a * (1.0 - 3.0 * a * math.exp(3.0 * a) * float(special.exp1(3.0 * a)))

print("3A. Theorem 3 Verification (Renewal Processes ONLY — i.i.d. Waiting Times):")
for a in [0.05, 0.10, 0.20, 0.50]:
    ex = E_H_shifted_exp(a)
    mc = carbone_H(np.cumsum(a + rng.exponential(1.0, size=120000))).mean()
    print(f"  Shifted-Exp (NBU) a={a:.2f}: exact E[H]={ex:.5f}, MC={mc:.5f} (diff={abs(ex-mc):.5f})")
    assert abs(ex - mc) < 0.003 and ex > 0.5

nwu_nbu_cases = [
    ("Gamma(k=0.5, NWU)",   rng.gamma(0.5, 1.0, 120000), "<"),
    ("Weibull(b=0.6, NWU)", rng.weibull(0.6, 120000),    "<"),
    ("Lomax(a=2.0, NWU)",   rng.pareto(2.0, 120000),     "<"),
    ("Exp(1.0, Poisson)",   rng.exponential(1.0, 120000),"="),
    ("Gamma(k=1.5, NBU)",   rng.gamma(1.5, 1.0, 120000), ">"),
    ("Weibull(b=1.5, NBU)", rng.weibull(1.5, 120000),    ">"),
]
for lbl, dts_sim, sign in nwu_nbu_cases:
    eh = carbone_H(np.cumsum(dts_sim)).mean()
    print(f"  {lbl:22s}: MC E[H] = {eh:.5f} (expected {sign} 0.500)")
    if sign == "<": assert eh < 0.49
    elif sign == ">": assert eh > 0.51
    else: assert abs(eh - 0.5) < 0.004

def h_ratio(z):
    return 0.5 if abs(z - 1.0) < 1e-8 else (1.0 - z + z * math.log(z)) / ((z - 1.0) ** 2)

max_eh_mix = max(
    sum(p1 * p2 * p3 * h_ratio(0.5 * (l1 + l2) / l3)
        for l1, p1 in [(1.0, p), (R, 1.0 - p)]
        for l2, p2 in [(1.0, p), (R, 1.0 - p)]
        for l3, p3 in [(1.0, p), (R, 1.0 - p)])
    for p in np.linspace(0.05, 0.95, 19) for R in [2.0, 10.0, 100.0]
)
print(f"  Max exact E[H] over 2-point scale mixtures of exponentials (NWU): {max_eh_mix:.6f} (< 0.500)")
assert max_eh_mix < 0.5

# 3B. Non-Renewal Counterexample: Clustered Linear Hawkes Processes Can Yield E[H] > 1/2!
print("\n3B. Boundary of Theorem 3 — Clustered Linear Hawkes Counterexample (Non-Renewal):")
print("    Theorem 3 requires independent intervals; serial dependence in Hawkes processes")
print("    breaks the factorization P(dt_min, tau) = P(dt_min)P(tau) and can lift E[H] > 1/2.")

def sim_hawkes_cluster(rng_local, mu, alpha, delay_sampler, T=400000.0, burn=50.0):
    """Exact Hawkes-Oakes branching-cluster simulation (zero time-discretization error)."""
    n_imm = rng_local.poisson(mu * (T + burn))
    gen = rng_local.uniform(-burn, T, size=n_imm)
    all_pts = [gen]
    while len(gen) > 0:
        n_off = rng_local.poisson(alpha, size=len(gen))
        tot_off = int(n_off.sum())
        if tot_off == 0:
            break
        parents = np.repeat(gen, n_off)
        delays = delay_sampler(rng_local, tot_off)
        gen = parents + delays
        gen = gen[gen < T]
        all_pts.append(gen)
    pts = np.sort(np.concatenate(all_pts))
    return pts[(pts >= 0.0) & (pts < T)]

def sim_hawkes_gamma_ogata(rng_local, mu, alpha, k_shape, theta, T=15000.0, burn=50.0):
    """Independent exact Ogata modified-thinning cross-check for Gamma-delayed Hawkes."""
    mode = (k_shape - 1.0) * theta
    norm_c = 1.0 / (math.gamma(k_shape) * (theta ** k_shape))
    inv_th = 1.0 / theta
    km1 = k_shape - 1.0
    g_max = norm_c * (mode ** km1) * math.exp(-mode * inv_th)
    cutoff = 2.0  # Gamma(10, 0.03) survival past 2.0 is < 1e-18
    recent = deque()
    evs = []
    t = 0.0
    T_tot = T + burn
    while t < T_tot:
        while recent and (t - recent[0]) >= cutoff:
            recent.popleft()
        ub = mu
        for tj in recent:
            age = t - tj
            if age < mode:
                ub += alpha * g_max
            else:
                ub += alpha * norm_c * (age ** km1) * math.exp(-age * inv_th)
        t += rng_local.exponential(1.0 / ub)
        if t >= T_tot:
            break
        lam_t = mu
        for tj in recent:
            age = t - tj
            if age < cutoff:
                lam_t += alpha * norm_c * (age ** km1) * math.exp(-age * inv_th)
        if rng_local.random() < lam_t / ub:
            recent.append(t)
            if t >= burn:
                evs.append(t - burn)
    return np.array(evs)

rng_hk = np.random.default_rng(20260812)

hawkes_cases = [
    ("Delayed-Gamma (reviewer CE: mu=1, a=0.3, Gamma(k=10, mean=0.3))",
     1.0, 0.3, lambda r, n: r.gamma(10.0, 0.03, size=n), 400000.0, 50.0),
    ("Exp fast      (mu=1, a=0.6, Exp(mean=0.1))",
     1.0, 0.6, lambda r, n: r.exponential(0.1, size=n), 200000.0, 50.0),
    ("Exp matched   (mu=1, a=0.3, Exp(mean=0.3))",
     1.0, 0.3, lambda r, n: r.exponential(0.3, size=n), 200000.0, 50.0),
    ("Exp slower    (mu=1, a=0.6, Exp(mean=1.0))",
     1.0, 0.6, lambda r, n: r.exponential(1.0, size=n), 200000.0, 100.0),
]

hk_summary = {}
for lbl, mu_h, alpha_h, d_fn, T_h, burn_h in hawkes_cases:
    pts_h = sim_hawkes_cluster(rng_hk, mu_h, alpha_h, d_fn, T=T_h, burn=burn_h)
    dts_h = np.diff(pts_h)
    H_h = carbone_H(pts_h)
    eh_h = float(H_h.mean())
    se_h = float(H_h.std(ddof=1) / math.sqrt(len(H_h)))
    # Randomly permute intervals -> exact i.i.d. renewal process with same marginal law (Theorem 3 applies!)
    dts_shuf = rng_hk.permutation(dts_h)
    H_shuf = carbone_H(np.concatenate([[0.0], np.cumsum(dts_shuf)]))
    eh_shuf = float(H_shuf.mean())
    dep_shift = eh_h - eh_shuf
    # Clustering diagnostics: Fano factors F(5), F(20) vs exact asymptotic (1-alpha)^(-2)
    c5 = np.histogram(pts_h, bins=np.arange(0.0, T_h + 1e-9, 5.0))[0]
    F5_h = float(c5.var(ddof=1) / c5.mean())
    c20 = np.histogram(pts_h, bins=np.arange(0.0, T_h + 1e-9, 20.0))[0]
    F20_h = float(c20.var(ddof=1) / c20.mean())
    F_inf = 1.0 / ((1.0 - alpha_h) ** 2)
    cv_h = float(dts_h.std(ddof=1) / dts_h.mean())
    r1_rk_h = float(stats.spearmanr(dts_h[:-1], dts_h[1:]).statistic)
    k_g_h, _, _ = stats.gamma.fit(dts_h[:40000], floc=0.0)
    hk_summary[lbl] = (eh_h, se_h, eh_shuf, dep_shift, F5_h, F20_h, F_inf, cv_h, r1_rk_h, k_g_h)
    print(f"  [{lbl}]")
    print(f"    N={len(pts_h):6d}, rate={len(pts_h)/T_h:.4f} (exact {mu_h/(1-alpha_h):.4f}), CV={cv_h:.3f}, "
          f"marginal Gamma k={k_g_h:.3f}, lag-1 rank r1={r1_rk_h:+.4f}")
    print(f"    Clustering: F(5)={F5_h:.3f}, F(20)={F20_h:.3f} (exact F_inf=(1-a)^-2={F_inf:.3f} > 1)")
    print(f"    E[H]={eh_h:.5f} +/- {se_h:.5f} | shuffled i.i.d. E[H_shuf]={eh_shuf:.5f} (< 0.500) | serial-dep shift={dep_shift:+.5f}")

# Independent Ogata thinning cross-check for exact reviewer counterexample:
pts_og = sim_hawkes_gamma_ogata(rng_hk, 1.0, 0.3, 10.0, 0.03, T=15000.0, burn=50.0)
H_og = carbone_H(pts_og)
eh_og = float(H_og.mean())
se_og = float(H_og.std(ddof=1) / math.sqrt(len(H_og)))
print(f"  [Ogata thinning cross-check for reviewer CE] N={len(pts_og)}, rate={len(pts_og)/15000.0:.4f}, "
      f"E[H]={eh_og:.5f} +/- {se_og:.5f}")

rev_key = "Delayed-Gamma (reviewer CE: mu=1, a=0.3, Gamma(k=10, mean=0.3))"
exp_fast_key = "Exp fast      (mu=1, a=0.6, Exp(mean=0.1))"
exp_slow_key = "Exp slower    (mu=1, a=0.6, Exp(mean=1.0))"
eh_rev, se_rev, eh_rev_shuf, _, F5_rev, F20_rev, _, cv_rev, r1_rev, _ = hk_summary[rev_key]
assert 0.509 < eh_rev < 0.515, f"Expected reviewer CE E[H] ~ 0.512, got {eh_rev}"
assert eh_rev > 0.5 + 15.0 * se_rev
assert eh_rev_shuf < 0.495, "Shuffled i.i.d. intervals must drop below 0.500"
assert F5_rev > 1.8 and F20_rev > 1.8 and cv_rev > 1.2 and r1_rev > 0.15
assert abs(eh_og - eh_rev) < 3.0 * math.hypot(se_og, se_rev) and eh_og > 0.505
assert hk_summary[exp_fast_key][0] < 0.495, "Fast exponential Hawkes gives E[H] < 0.500"
assert hk_summary[exp_slow_key][0] > hk_summary[exp_fast_key][0] + 0.010, "Longer decay timescale lifts E[H] toward/above 0.500"

print("\n3C. Time-Rescaling & Refractory NHPP Carbone H-Test Audit (GPTS2020 & CK95):")

def fit_poly_nhpp(t_ev, Ts, Te, deg):
    L = Te - Ts
    u_ev = (t_ev - Ts) / L; u_grid = np.linspace(0.0, 1.0, 2000)
    def neg_ll(b):
        x_ev = u_ev - 0.5; x_g = u_grid - 0.5
        log_ev = sum(b[j] * (x_ev ** j) for j in range(deg + 1))
        log_g = sum(b[j] * (x_g ** j) for j in range(deg + 1))
        if np.max(log_g) > 20.0: return 1e18
        return -(np.sum(log_ev) - L * np.trapezoid(np.exp(log_g), u_grid))
    b0 = np.zeros(deg + 1); b0[0] = math.log(len(t_ev) / L)
    res = optimize.minimize(neg_ll, b0, method='BFGS')
    b = res.x
    r_grid = np.exp(sum(b[j] * ((u_grid - 0.5) ** j) for j in range(deg + 1)))
    Lam_grid = np.zeros_like(u_grid)
    Lam_grid[1:] = np.cumsum(0.5 * (r_grid[:-1] + r_grid[1:]) * (L / (len(u_grid) - 1)))
    u_res = np.diff(np.interp(u_ev, u_grid, Lam_grid))
    return lambda t: math.exp(sum(b[j] * (((t - Ts) / L - 0.5) ** j) for j in range(deg + 1))), u_res

t_c = rev_times[rev_times < 83.650]
t_m = rev_times[rev_times > 120.964]
t_ck = CK95_BOUNDS[1:-1]

for label, tev, Ts, Te, deg, tau_list in [
    ("GPTS2020 C-seq (0-83.65 Ma)",      t_c,  0.0,     83.650,  2, [0.0, 0.023]),
    ("GPTS2020 M-seq (120.96-156.91 Ma)",t_m,  120.964, 156.905, 3, [0.0, 0.023, 0.035]),
    ("CK95 C-seq (0-83.00 Ma)",          t_ck, 0.0,     83.000,  2, [0.0, 0.025]),
]:
    rfn, u_res = fit_poly_nhpp(tev, Ts, Te, deg)
    ag, _, sg = stats.gamma.fit(u_res, floc=0.0)
    lrt_g = 2.0 * (np.sum(stats.gamma.logpdf(u_res, ag, scale=sg)) - np.sum(stats.expon.logpdf(u_res, scale=u_res.mean())))
    r1_u, p1_u = stats.spearmanr(u_res[:-1], u_res[1:])
    H_obs = carbone_H(tev)
    D_obs = stats.kstest(H_obs, 'uniform').statistic
    cv_u = float(u_res.std(ddof=1) / u_res.mean())
    print(f"  [{label}] deg={deg}: rescaled CV={cv_u:.3f}, Gamma k={ag:.3f} (LRT vs Exp p={stats.chi2.sf(lrt_g,1):.2e}), "
          f"lag-1 Spearman r1={r1_u:+.4f} (p={p1_u:.3f}) | obs mean(H)={H_obs.mean():.4f}, D={D_obs:.4f}")
    assert ag > 1.25 and cv_u < 1.05
    assert p1_u > 0.05
    for tau0 in tau_list:
        n_lut = 20000
        t_lut = np.linspace(Ts, Te, n_lut)
        r_lut = np.array([rfn(t) for t in t_lut])
        leff_lut = r_lut / np.maximum(1.0 - r_lut * tau0, 0.15)
        rmax = float(np.max(leff_lut)) * 1.05
        p_acc_lut = leff_lut / rmax
        scale_lut = (n_lut - 1) / (Te - Ts)
        Ds = []; ms = []
        if tau0 == 0.0:
            n_prop = int(rmax * (Te - Ts) * 1.35) + 50
            for _ in range(1500):
                ts = Ts + np.cumsum(rng.exponential(1.0 / rmax, size=n_prop))
                ts = ts[ts < Te]
                idx_l = np.minimum((ts - Ts) * scale_lut, n_lut - 1).astype(int)
                evs = ts[rng.random(len(ts)) < p_acc_lut[idx_l]]
                if len(evs) > 10:
                    Hs = carbone_H(evs)
                    Ds.append(stats.kstest(Hs, 'uniform').statistic)
                    ms.append(Hs.mean())
        else:
            p_acc_list = p_acc_lut.tolist()
            inv_rmax = 1.0 / rmax
            for _ in range(1500):
                t = Ts; evs = []
                while t < Te:
                    t += rng.exponential(inv_rmax)
                    if t >= Te: break
                    if rng.random() < p_acc_list[int((t - Ts) * scale_lut)]:
                        evs.append(t); t += tau0
                if len(evs) > 10:
                    Hs = carbone_H(np.array(evs))
                    Ds.append(stats.kstest(Hs, 'uniform').statistic)
                    ms.append(Hs.mean())
        Ds = np.array(Ds); ms = np.array(ms)
        pm = float(np.mean(ms >= H_obs.mean())); pD = float(np.mean(Ds >= D_obs))
        print(f"    MC NHPP (tau_ref={tau0*1e3:4.1f} kyr): E[mean(H)]={ms.mean():.4f}, p(mean>=obs)={pm:.4f}, p(D>=obs)={pD:.4f}")
        if tau0 == tau_list[-1]:
            assert pm > 0.10 and pD > 0.10

# ==============================================================================
# SECTION 4: CMB HEAT-FLUX SCALING & HEURISTIC PSV-ELASTICITY DIAGNOSTIC
# ==============================================================================
print("\n" + "=" * 78)
print("SECTION 4: CMB HEAT-FLUX SCALINGS & HEURISTIC PSV-ELASTICITY DIAGNOSTIC")
print("=" * 78)

# 4A. Olson & Amit (2015) Eq. (3) on GPTS2020 5-Myr sliding rates:
print("4A. GPTS2020 CMB Heat-Flux Bounds (Olson & Amit 2015 Eq. 3, q_s/q_p = 0.725):")
grid_5 = np.arange(0.0, T_obs - 5.0 + 1e-9, 0.5)
rates_5 = np.array([np.sum((rev_times >= a) & (rev_times < a + 5.0)) / 5.0 for a in grid_5])
i_peak = int(np.argmax(rates_5))
r_peak_5 = rates_5[i_peak]
r_0_5 = np.sum(rev_times < 5.0) / 5.0
r_0_31 = np.sum(rev_times < 31.0) / 31.0
r_31_74 = np.sum((rev_times >= 31.0) & (rev_times < 74.0)) / 43.0
r_0_10 = np.sum(rev_times < 10.0) / 10.0
r_66_73 = np.sum((rev_times >= 66.0) & (rev_times < 73.0)) / 7.0
print(f"  GPTS2020 regime rates: 0-5 Ma={r_0_5:.2f}, 0-10 Ma={r_0_10:.2f}, 0-31 Ma={r_0_31:.3f}, "
      f"31-74 Ma={r_31_74:.3f}, 66-73 Ma={r_66_73:.2f}, peak 5-Myr={r_peak_5:.2f}/Myr at [{grid_5[i_peak]:.1f}, {grid_5[i_peak]+5:.1f} Ma]")
qs_qp = 0.725
for Np in [4.0, r_0_5]:
    q_max_lin = (1.0 - qs_qp) * (r_peak_5 / Np) + qs_qp
    q_max_sqrt = ((1.0 - math.sqrt(qs_qp)) * (r_peak_5 / Np) + math.sqrt(qs_qp)) ** 2
    print(f"  Olson-Amit (N_p={Np:.2f}/Myr): CNS onset q_s/q_p={qs_qp:.3f}; peak Jurassic q_max/q_p={q_max_lin:.3f} (linear), {q_max_sqrt:.3f} (q^1/2)")
assert abs(r_peak_5 - 6.80) < 0.01

# 4B. Quantitative Spherical-Harmonic VGP Mapping Analysis (Why Proxy Comparison is Heuristic Only!)
print("\n4B. Spherical-Harmonic VGP Mapping Check (Why S_B Does NOT Rigorously Equal sigma_theta, S_V, or CMB R_ND):")

def vgp_colat_from_gauss(lat_deg, g10, g11=0.0, h11=0.0, g20=0.0, phi_deg=0.0):
    lam = math.radians(lat_deg)
    th = math.pi / 2.0 - lam
    phi = math.radians(phi_deg)
    B_r = 2.0 * (g10 * math.cos(th) + (g11 * math.cos(phi) + h11 * math.sin(phi)) * math.sin(th)) + 1.5 * g20 * (3.0 * math.cos(th) ** 2 - 1.0)
    B_th = g10 * math.sin(th) - (g11 * math.cos(phi) + h11 * math.sin(phi)) * math.cos(th) + 3.0 * g20 * math.cos(th) * math.sin(th)
    B_phi = g11 * math.sin(phi) - h11 * math.cos(phi)
    B_N = -B_th; B_E = B_phi; B_Z = -B_r
    B_H = math.hypot(B_N, B_E)
    D = math.atan2(B_E, B_N)
    p = math.atan2(2.0 * B_H, B_Z)
    sin_lamp = max(-1.0, min(1.0, math.sin(lam) * math.cos(p) + math.cos(lam) * math.sin(p) * math.cos(D)))
    return math.degrees(math.pi / 2.0 - math.asin(sin_lamp))

eps_sh = 1e-4
for lat in [0.0, 30.0, 73.0, 80.0, 89.0]:
    sens_g20_num = vgp_colat_from_gauss(lat, g10=-1.0, g20=-eps_sh) / math.degrees(eps_sh)
    sens_g20_ana = 0.75 * math.cos(math.radians(lat)) * (1.0 + math.sin(math.radians(lat)) ** 2)
    sens_g11_num = vgp_colat_from_gauss(lat, g10=-1.0, g11=eps_sh, phi_deg=0.0) / math.degrees(eps_sh)
    assert abs(sens_g20_num - sens_g20_ana) < 2e-4
    assert abs(sens_g11_num - 1.0) < 2e-4
    print(f"  lat={lat:4.1f} deg: |dDelta/d(g20/g10)|={sens_g20_num:.4f} (exact 3/4*cos(lat)*(1+sin^2(lat))={sens_g20_ana:.4f}) | |dDelta/d(g11/g10)|={sens_g11_num:.4f}")

r_cmb_surf = 3480.0 / 6371.0
print(f"  CMB-to-surface relative amplitude (r_o/R_E)^(l-1) (r_o/R_E={r_cmb_surf:.4f}): "
      f"l=2: {r_cmb_surf:.4f}, l=3: {r_cmb_surf**2:.4f}, l=11: {r_cmb_surf**10:.2e}")

# 4C. Heuristic Comparison of PSV-to-Reversal-Rate Elasticities (NO formal >95% exclusion claimed!)
print("\n4C. Heuristic PSV-to-Reversal-Rate Elasticity Comparison (Suggestion Only; No Formal >95% Exclusion):")
lhu_bounds = {}
for cut, s66, lo66, hi66, s0, lo0, hi0 in [
    ("Vandamme ", 25.3, 23.2, 27.6, 25.1, 23.2, 27.1),
    ("45 deg   ", 24.2, 22.3, 26.2, 23.4, 21.6, 25.1),
    ("No cutoff", 32.9, 28.7, 38.2, 31.4, 28.2, 35.4),
]:
    se_diff = math.hypot((math.log(hi66) - math.log(lo66)) / (2 * 1.96), (math.log(hi0) - math.log(lo0)) / (2 * 1.96))
    dlnS = math.log(s0 / s66)
    for rlbl, rrat in [("regime 3.25x", r_0_31 / r_31_74), ("local 4.80x", r_0_10 / r_66_73)]:
        el = dlnS / math.log(rrat); ci_hi = el + 1.96 * (se_diff / math.log(rrat)); ci_lo = el - 1.96 * (se_diff / math.log(rrat))
        lhu_bounds[(cut.strip(), rlbl)] = (el, ci_lo, ci_hi)
        print(f"  Lhuillier (2025) {cut} ({rlbl}): dln(S_B)/dln(lam) = {el:+.4f}, 95% CI [{ci_lo:+.4f}, {ci_hi:+.4f}]")

for lbl, sv1, sv2, dg1, dg2, te1, te2 in [
    ("E3R7 -> E3R9 (E=1e-3, Temp)",     0.24, 0.48, 0.44, 0.31, 183.0, 12.8),
    ("E4R78C -> E4R106C (E=3e-4, Chem)",0.26, 0.60, 0.59, 0.40, 437.0, 5.7),
]:
    rr = te1 / te2
    rnd1 = math.sqrt(1 - dg1 ** 2) / dg1; rnd2 = math.sqrt(1 - dg2 ** 2) / dg2
    el_sv = math.log(sv2 / sv1) / math.log(rr)
    el_rnd = math.log(rnd2 / rnd1) / math.log(rr)
    print(f"  Meduri & Wicht (2016) {lbl:32s}: dln(S_V)/dln(lam)={el_sv:+.4f}, dln(R_ND,CMB)/dln(lam)={el_rnd:+.4f}")

alpha1_abs = 185.0; Delta_sq = (0.2 ** 2) * alpha1_abs
def pet_eq6(eps, Dsq=Delta_sq):
    B = 2.0 * alpha1_abs * ((2.0 * eps) ** 1.5) / (3.0 * Dsq)
    return (alpha1_abs * math.sqrt(2.0 * eps - eps ** 2) / math.pi) * math.exp(-B), B

def pet_sig_harm(eps, Dsq=Delta_sq):
    return math.sqrt(Dsq / (4.0 * alpha1_abs * math.sqrt(2.0 * eps - eps ** 2)))

def pet_sig_well(eps, Dsq=Delta_sq):
    th_s = 0.5 * math.asin(1.0 - eps); th_u = 0.5 * math.pi - th_s
    th = np.linspace(th_s - 0.8, th_u, 4000)
    V = -alpha1_abs * (1.0 - eps) * th - 0.5 * alpha1_abs * np.cos(2.0 * th)
    V -= np.min(V)
    w = np.exp(-2.0 * V / Dsq); w /= np.trapezoid(w, th)
    mu = np.trapezoid(th * w, th)
    return math.sqrt(np.trapezoid(((th - mu) ** 2) * w, th))

r_bm, B_bm = pet_eq6(0.1)
assert 170.0 <= 1000.0 / r_bm <= 176.0
eps_g = np.linspace(0.001, 0.5, 4000)
eps_peak = eps_g[int(np.argmax([pet_eq6(e)[0] for e in eps_g]))]

e_cns = optimize.brentq(lambda e: pet_eq6(e)[0] - (1.0 / L_cns), eps_peak, 0.99)
e_lo = optimize.brentq(lambda e: pet_eq6(e)[0] - r_31_74, eps_peak, 0.99)
e_hi = optimize.brentq(lambda e: pet_eq6(e)[0] - r_0_31, eps_peak, 0.99)
sw_cns, sw_lo, sw_hi = pet_sig_well(e_cns), pet_sig_well(e_lo), pet_sig_well(e_hi)
sh_lo, sh_hi = pet_sig_harm(e_lo), pet_sig_harm(e_hi)
el_pet_eps_h = math.log(sh_hi / sh_lo) / math.log(r_0_31 / r_31_74)
el_pet_eps_w = math.log(sw_hi / sw_lo) / math.log(r_0_31 / r_31_74)
D_hi = optimize.brentq(lambda D: pet_eq6(e_lo, D)[0] - r_0_31, 1e-3, 1000.0)
el_pet_D_h = math.log(pet_sig_harm(e_lo, D_hi) / sh_lo) / math.log(r_0_31 / r_31_74)
el_pet_D_w = math.log(pet_sig_well(e_lo, D_hi) / sw_lo) / math.log(r_0_31 / r_31_74)

# Verify internal ~3x asymptotic ratio between Delta-modulation and eps-modulation in Petrelis (2009):
_, B_lo = pet_eq6(e_lo)
_, B_hi = pet_eq6(e_hi)
B_mid = 0.5 * (B_lo + B_hi)
assert el_pet_D_h / el_pet_eps_h > 2.5 and el_pet_D_w / el_pet_eps_w > 3.0

print(f"  Petrelis (2009) benchmark (eps=0.1): <T>={1000/r_bm:.1f} kyr (published ~170 kyr)")
print(f"  Petrelis (2009) CNS->31-74 Ma (eps {e_cns:.4f}->{e_lo:.4f}): exact-well sig_th jumps {(sw_lo/sw_cns-1)*100:+.1f}% (Lhuillier Vandamme: {(25.3/21.1-1)*100:+.1f}%, 45deg: {(24.2/21.1-1)*100:+.1f}%)")
print(f"  Petrelis (2009) internal phase-spread elasticity across 31-74->0-31 Ma (3.25x jump; B_lo={B_lo:.2f}, B_hi={B_hi:.2f}):")
print(f"    Varying eps only ({e_lo:.4f}->{e_hi:.4f}, delta={abs(e_hi-e_lo)*100:.2f}%): dln(sig_th)/dln(lam) = {el_pet_eps_h:+.4f} (harm), {el_pet_eps_w:+.4f} (exact-well)")
print(f"    Varying Delta only (x{math.sqrt(D_hi/Delta_sq):.3f}):                dln(sig_th)/dln(lam) = {el_pet_D_h:+.4f} (harm), {el_pet_D_w:+.4f} (exact-well)")
print(f"    Internal contrast ratio (Delta vs eps): {el_pet_D_h/el_pet_eps_h:.2f}x (harm), {el_pet_D_w/el_pet_eps_w:.2f}x (exact-well) [heuristic diagnostic only]")

print("\n" + "=" * 78)
print(f"ALL ASSERTIONS PASSED CLEANLY! Total runtime: {time.time() - T_START_ALL:.2f} s")
print("=" * 78)
