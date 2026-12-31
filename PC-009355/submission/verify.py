#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons Problem PC-9355 (PC-009355):
  "Proton gluon helicity distribution at the physical point and in the continuum"

Verifies:
  1. Symmetry, continuum, and covariance audit of CLQCD Delta G (arXiv:2512.24315 Table III / Eq. 15):
     - Strictly like-for-like comparisons of M0 (Eq. 15), M1 (parity-consistent common 1/E^2 + a^2),
       M2 (parity-consistent + Coulomb-gauge boost-breaking c_ht^t != c_ht^i), and M3..M6 across
       five covariance/error treatments:
         (i)   tot_diag  : uncorrelated diagonal total error,
         (ii)  data_corr : data-based shared-Z covariance (subject to d'Agostini/Peelle bias),
         (iii) t0_iter   : iterative fitted-value (Ball et al. t0) shared-Z covariance (bias-free),
         (iv)  nuis_lin  : exact linearized multiplicative nuisance-parameter profiling,
         (v)   nuis_bare : exact nonlinear bare-data Gaussian profiling of Z_e per ensemble.
     - Explicit confirmation that M1 is NOT a good fit under any shared-Z covariance (data_corr,
       t0_iter, nuis_lin, nuis_bare), and exact measurement of d'Agostini/Peelle covariance shifts.
     - Parity-violation p=0 clamping diagnostics, AICc model averaging, single-component fits,
       2-loop Z_11 comparison, RG-evolved 3-loop R_12 quark-singlet mixing, and 2-loop DGLAP evolution.
  2. Exact Dec 2026 MS-bar one-loop pseudo-PDF matching verification (Monahan & Neumann 2612.35849,
     2609.40205; cross-checked against BMR 2112.02011) to <1e-11, perturbative numerator/denominator
     convergence diagnosis, and reanalysis of all 48 published HadStruc Table V matrix elements
     (arXiv:2207.08733) WITHOUT claiming invalid uncorrelated significances:
     - Explicitly diagnoses chi2_diag/dof << 1 (3.76/28 = 0.134) as evidence of strong positive
       intra-ensemble correlation (the 48x48 covariance matrix is not publicly released).
     - Reports diagonal-weighted point estimates for B_0(z) and MS-bar vs BMR moments alongside a
       synthetic separable Toeplitz correlation sensitivity diagnostic (labeled as diagnostic only).
  3. Exact model-independent convex positivity theorems (Theorems 1-3):
     - Analytical Neyman-Pearson ceiling vs LP & strong duality check (primal = dual to <1e-11).
     - Theorem 2 central-value sensitivity (soft/standard/hard g(x), +10% NLO relaxation) AND full
       Monte Carlo (N=200,000, deterministic seed) + linear Gaussian uncertainty propagation showing
       current lattice data do NOT statistically force Delta G_- > 0.
     - Constructive LP demonstration that Theorem 2 bounds only the total negative integral Delta G_-
       and does NOT localize negative helicity to small x.
     - Theorem 3 negative-large-x exclusion thresholds M2_neg(x0) & M4_neg(x0), joint (DG, M2, M4)
       LP envelopes, and future physical-point continuum precision targets.

Dependencies: Python 3 stdlib + numpy + scipy ONLY. No network access. Deterministic.
"""

import time
import numpy as np
from scipy.integrate import quad
from scipy.optimize import linprog, brentq, minimize
from scipy.special import zeta
from scipy.stats import chi2 as chi2_dist

T0 = time.perf_counter()

CA = 3.0
Nc = 3.0
CF = 4.0 / 3.0
GAMMA_E = 0.5772156649015329
HBAR_C = 0.1973269804  # GeV * fm


# ==============================================================================
# Shared QCD Running Coupling & Exact 2-Loop / LO Singlet DGLAP Evolution
# ==============================================================================
def beta0(nf):
    return 11.0 - 2.0 * nf / 3.0


def beta1(nf):
    return 102.0 - 38.0 * nf / 3.0


def _evolve_as(as0, mu0, mu1, nf, nsteps=80):
    b0 = beta0(nf) / (4.0 * np.pi)
    b1 = beta1(nf) / (4.0 * np.pi) ** 2
    h = (np.log(mu1**2) - np.log(mu0**2)) / nsteps
    a = as0
    for _ in range(nsteps):
        k1 = -(b0 * a**2 + b1 * a**3)
        a2 = a + 0.5 * h * k1
        k2 = -(b0 * a2**2 + b1 * a2**3)
        a3 = a + 0.5 * h * k2
        k3 = -(b0 * a3**2 + b1 * a3**3)
        a4 = a + h * k3
        k4 = -(b0 * a4**2 + b1 * a4**3)
        a += (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return a


AS_MZ = 0.118
MZ = 91.1876
MB = 4.18
MC = 1.28
AS_MB = _evolve_as(AS_MZ, MZ, MB, 5)
AS_MC = _evolve_as(AS_MB, MB, MC, 4)


def alpha_s(mu):
    if mu >= MB:
        return _evolve_as(AS_MZ, MZ, mu, 5)
    if mu >= MC:
        return _evolve_as(AS_MB, MB, mu, 4)
    return _evolve_as(AS_MC, MC, mu, 3)


def evolve_DG_DS_2loop_matrix(mu0, mu1, nsteps=160):
    """Exact 2-loop MS-bar evolution matrix U(mu1 <- mu0) for (Delta G, Delta Sigma)^T."""
    U = np.eye(2)
    t0, t1 = np.log(mu0**2), np.log(mu1**2)
    h = (t1 - t0) / nsteps
    t = t0

    def gmat(mu):
        nf = 5 if mu >= MB else (4 if mu >= MC else 3)
        a = alpha_s(mu) / (4.0 * np.pi)
        g11 = beta0(nf) * a + beta1(nf) * a**2
        g12 = 3.0 * CF * a + ((71.0 / 3.0) * CA * CF - 9.0 * CF**2 - (2.0 / 3.0) * CF * nf) * a**2
        g22 = -6.0 * CF * nf * a**2
        return np.array([[g11, g12], [0.0, g22]])

    for _ in range(nsteps):
        ma = np.exp(0.5 * t)
        mm = np.exp(0.5 * (t + 0.5 * h))
        mb = np.exp(0.5 * (t + h))
        k1 = gmat(ma) @ U
        k2 = gmat(mm) @ (U + 0.5 * h * k1)
        k3 = gmat(mm) @ (U + 0.5 * h * k2)
        k4 = gmat(mb) @ (U + h * k3)
        U = U + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        t += h
    return U


def pol_gamma_LO(N, nf):
    """LO polarized singlet anomalous dimension matrix for M_N = int_0^1 x^{N-1} f(x) dx."""
    S1 = sum(1.0 / k for k in range(1, N))
    g_qq = CF * (-2.0 * S1 - 1.0 / N - 1.0 / (N + 1.0) + 1.5)
    g_qg = nf * (2.0 / (N + 1.0) - 1.0 / N)
    g_gq = CF * (2.0 / N - 1.0 / (N + 1.0))
    g_gg = 2.0 * CA * (-S1 + 1.0 / N - 2.0 / (N + 1.0)) + 0.5 * beta0(nf)
    return np.array([[g_qq, g_qg], [g_gq, g_gg]])


def evolve_moment_LO(N, mu0, mu1, nsteps=80):
    U = np.eye(2)
    h = (np.log(mu1**2) - np.log(mu0**2)) / nsteps
    t = np.log(mu0**2)
    for _ in range(nsteps):
        mm = np.exp(0.5 * (t + 0.5 * h))
        nf = 5 if mm >= MB else (4 if mm >= MC else 3)
        M = (alpha_s(mm) / (2.0 * np.pi)) * pol_gamma_LO(N, nf)
        k1 = M @ U
        k2 = M @ (U + 0.5 * h * k1)
        k3 = M @ (U + 0.5 * h * k2)
        k4 = M @ (U + h * k3)
        U = U + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        t += h
    return U


def evolve_xg_r(xg2, mu):
    nf = 4 if mu >= MC else 3
    xg_star = 16.0 / (16.0 + 3.0 * nf)
    p_exp = 2.0 * ((16.0 + 3.0 * nf) / 9.0) / beta0(nf)
    xg_mu = xg_star + (xg2 - xg_star) * (alpha_s(mu) / alpha_s(2.0)) ** p_exp
    r_mu = (1.0 - xg_mu) / xg_mu
    return xg_mu, r_mu


# ==============================================================================
# MODULE 1: Symmetry, Continuum & Covariance Audit of CLQCD Delta G (2512.24315)
# ==============================================================================
print("=" * 78)
print("MODULE 1: SYMMETRY, CONTINUUM & COVARIANCE AUDIT OF CLQCD Delta G (2512.24315)")
print("=" * 78)

# Exact raw data from arXiv:2512.24315 Supplement Table III (tab:final_result):
# (a_fm, p_GeV, Kt_B, Kt_err, Ki_B, Ki_err, Z3L, Z3L_stat, Z3L_sys, Z2L, Z2L_stat, Z2L_sys)
CLQCD_RAW = [
    (0.10524, 0.00, 0.006, 0.005, 0.212, 0.030, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.10524, 0.49, 0.110, 0.018, 0.209, 0.011, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.10524, 0.98, 0.154, 0.025, 0.187, 0.032, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.10524, 1.47, 0.195, 0.038, 0.180, 0.034, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.10524, 1.96, 0.212, 0.043, 0.202, 0.046, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.10524, 2.45, 0.214, 0.046, 0.152, 0.093, 1.09, 0.12, 0.04, 0.91, 0.09, 0.03),
    (0.08973, 0.00, 0.004, 0.007, 0.164, 0.007, 1.07, 0.12, 0.04, 0.89, 0.10, 0.04),
    (0.08973, 0.86, 0.193, 0.016, 0.202, 0.053, 1.07, 0.12, 0.04, 0.89, 0.10, 0.04),
    (0.08973, 1.29, 0.214, 0.053, 0.171, 0.063, 1.07, 0.12, 0.04, 0.89, 0.10, 0.04),
    (0.07753, 0.00, 0.001, 0.007, 0.166, 0.009, 0.98, 0.06, 0.03, 0.85, 0.05, 0.03),
    (0.07753, 1.00, 0.181, 0.010, 0.165, 0.012, 0.98, 0.06, 0.03, 0.85, 0.05, 0.03),
    (0.07753, 1.50, 0.173, 0.030, 0.176, 0.032, 0.98, 0.06, 0.03, 0.85, 0.05, 0.03),
]
A_VALS = [0.10524, 0.08973, 0.07753]


def build_clqcd_pts(use_3loop=True, include_p0=True, include_Kt_p0=True, M_p=1.0):
    pts = []
    for a, p, kt, kte, ki, kie, z3, z3s, z3y, z2, z2s, z2y in CLQCD_RAW:
        if not include_p0 and p == 0.0:
            continue
        Z = z3 if use_3loop else z2
        Z_err = np.hypot(z3s, z3y) if use_3loop else np.hypot(z2s, z2y)
        E = np.sqrt(M_p**2 + p**2)
        e_idx = A_VALS.index(a)
        if not (p == 0.0 and not include_Kt_p0):
            pts.append((a, p, "t", p / E, E, Z * kt, kte, Z, Z_err, kt, e_idx))
        pts.append((a, p, "i", 1.0, E, Z * ki, kie, Z, Z_err, ki, e_idx))
    return pts


def build_clqcd_cov(pts, mode, f_vals=None):
    N = len(pts)
    cov = np.zeros((N, N))
    for i in range(N):
        _, _, _, _, _, _, bei, Zi, Zei, bi, ei = pts[i]
        cov[i, i] += (Zi * bei) ** 2
        if mode == "tot_diag":
            cov[i, i] += (bi * Zei) ** 2
        elif mode == "data_corr":
            for j in range(N):
                _, _, _, _, _, _, _, _, _, bj, ej = pts[j]
                if ei == ej:
                    cov[i, j] += (bi * bj) * (Zei**2)
        elif mode == "t0":
            for j in range(N):
                _, _, _, _, _, _, _, Zj, _, _, ej = pts[j]
                if ei == ej:
                    cov[i, j] += (f_vals[i] * f_vals[j]) * ((Zei / Zi) ** 2)
        else:
            raise ValueError(mode)
    return cov


def gls_solve(X, y, cov):
    Cinv = np.linalg.inv(cov)
    pcov = np.linalg.inv(X.T @ Cinv @ X)
    th = pcov @ (X.T @ Cinv @ y)
    r = y - X @ th
    c2 = float(r.T @ Cinv @ r)
    return th, pcov, c2


def fit_clqcd_t0(pts, X, y):
    """Iterative Ball et al. (arXiv:0912.2276) t0 fitted-value shared-Z GLS (eliminates d'Agostini bias)."""
    th, pcov, c2 = gls_solve(X, y, build_clqcd_cov(pts, "tot_diag"))
    for _ in range(100):
        cov = build_clqcd_cov(pts, "t0", X @ th)
        th_new, pcov_new, _ = gls_solve(X, y, cov)
        if np.max(np.abs(th_new - th)) < 1e-13:
            th, pcov = th_new, pcov_new
            break
        th, pcov = th_new, pcov_new
    cov = build_clqcd_cov(pts, "t0", X @ th)
    Cinv = np.linalg.inv(cov)
    r = y - X @ th
    c2 = float(r.T @ Cinv @ r)
    return th, pcov, c2


def _hessian_cov(obj, p_opt, eps=1e-6):
    n = len(p_opt)
    H = np.zeros((n, n))
    for i in range(n):
        ei = np.zeros(n)
        ei[i] = eps
        for j in range(i, n):
            ej = np.zeros(n)
            ej[j] = eps
            val = (
                obj(p_opt + ei + ej)
                - obj(p_opt + ei - ej)
                - obj(p_opt - ei + ej)
                + obj(p_opt - ei - ej)
            ) / (4.0 * eps * eps)
            H[i, j] = H[j, i] = val
    return 2.0 * np.linalg.inv(H)


def fit_clqcd_nuis_lin(pts, X, y):
    """Exact profiling of linearized multiplicative nuisance shifts delta_e per ensemble."""
    k = X.shape[1]
    e_arr = np.array([q[10] for q in pts])
    sig_y = np.array([q[7] * q[6] for q in pts])
    rel_Z = np.array([next(q[8] / q[7] for q in pts if q[10] == e) for e in range(3)])

    def obj(params):
        th, d = params[:k], params[k:]
        pred = (X @ th) * (1.0 + d[e_arr])
        return float(np.sum(((y - pred) / sig_y) ** 2) + np.sum((d / rel_Z) ** 2))

    th0, _, _ = fit_clqcd_t0(pts, X, y)
    res = minimize(obj, np.concatenate([th0, np.zeros(3)]), method="BFGS", options={"gtol": 1e-12})
    pcov_full = _hessian_cov(obj, res.x)
    return res.x[:k], pcov_full[:k, :k], float(res.fun), res.x[k:]


def fit_clqcd_nuis_bare(pts, X, y):
    """Exact nonlinear Gaussian profiling of Z_e directly against bare b_alpha and Zhat_e."""
    k = X.shape[1]
    e_arr = np.array([q[10] for q in pts])
    b_arr = np.array([q[9] for q in pts])
    be_arr = np.array([q[6] for q in pts])
    Zhat = np.array([next(q[7] for q in pts if q[10] == e) for e in range(3)])
    Zerr = np.array([next(q[8] for q in pts if q[10] == e) for e in range(3)])

    def obj(params):
        th, Z = params[:k], params[k:]
        pred_b = (X @ th) / Z[e_arr]
        return float(np.sum(((b_arr - pred_b) / be_arr) ** 2) + np.sum(((Z - Zhat) / Zerr) ** 2))

    th0, _, _ = fit_clqcd_t0(pts, X, y)
    res = minimize(obj, np.concatenate([th0, Zhat]), method="BFGS", options={"gtol": 1e-12})
    pcov_full = _hessian_cov(obj, res.x)
    return res.x[:k], pcov_full[:k, :k], float(res.fun), res.x[k:]


def fit_scheme(pts, fn, scheme):
    X = np.array([fn(q) for q in pts], dtype=float)
    y = np.array([q[5] for q in pts], dtype=float)
    dof = len(y) - X.shape[1]
    if scheme in ("tot_diag", "data_corr"):
        th, pc, c2 = gls_solve(X, y, build_clqcd_cov(pts, scheme))
    elif scheme == "t0_iter":
        th, pc, c2 = fit_clqcd_t0(pts, X, y)
    elif scheme == "nuis_lin":
        th, pc, c2, _ = fit_clqcd_nuis_lin(pts, X, y)
    elif scheme == "nuis_bare":
        th, pc, c2, _ = fit_clqcd_nuis_bare(pts, X, y)
    else:
        raise ValueError(scheme)
    return th, pc, c2, dof


M0_FN = lambda q: [q[3], q[3] / q[4] ** 2, q[0] ** 2]
CLQCD_MODELS = [
    ("M1: Covariant 1/E^2 + common a^2", lambda q: [q[3], q[3] / q[4] ** 2, q[3] * q[0] ** 2]),
    ("M2: Sep 1/E^2 (t,i) + common a^2", lambda q: [q[3], q[3] / q[4] ** 2 if q[2] == "t" else 0.0, q[3] / q[4] ** 2 if q[2] == "i" else 0.0, q[3] * q[0] ** 2]),
    ("M3: Sep 1/E^2 (t,i) + sep a^2 (t,i)", lambda q: [q[3], q[3] / q[4] ** 2 if q[2] == "t" else 0.0, q[3] / q[4] ** 2 if q[2] == "i" else 0.0, q[3] * q[0] ** 2 if q[2] == "t" else 0.0, q[3] * q[0] ** 2 if q[2] == "i" else 0.0]),
    ("M4: Sep 1/E^2 (t,i) + a^2 + a^2 p^2", lambda q: [q[3], q[3] / q[4] ** 2 if q[2] == "t" else 0.0, q[3] / q[4] ** 2 if q[2] == "i" else 0.0, q[3] * q[0] ** 2, q[3] * (q[0] ** 2) * (q[1] ** 2)]),
    ("M5: Sep 1/E (t,i) + common a^2", lambda q: [q[3], q[3] / q[4] if q[2] == "t" else 0.0, q[3] / q[4] if q[2] == "i" else 0.0, q[3] * q[0] ** 2]),
    ("M6: Sep 1/E^2 (t,i) + linear O(a)", lambda q: [q[3], q[3] / q[4] ** 2 if q[2] == "t" else 0.0, q[3] / q[4] ** 2 if q[2] == "i" else 0.0, q[3] * q[0]]),
]

pts_all = build_clqcd_pts(True, True, True, 1.0)
pts_nkt0 = build_clqcd_pts(True, True, False, 1.0)
pts_np0 = build_clqcd_pts(True, False, True, 1.0)

# 1A. Strictly like-for-like covariance dependence for M0, M1, M2 across all 5 treatments
print("\n[1A] Like-for-like covariance dependence: M0 (Eq. 15) vs M1 (parity-only) vs M2 (parity + boost-breaking):")
print("     (3-loop Z_11, total Z error, M_p = 1.0 GeV, N = 24; published 2512.24315 Eq. 15 = 0.231(17)(44))")
like_for_like = {}
for sch in ["tot_diag", "data_corr", "t0_iter", "nuis_lin", "nuis_bare"]:
    r0 = fit_scheme(pts_all, M0_FN, sch)
    r1 = fit_scheme(pts_all, CLQCD_MODELS[0][1], sch)
    r2 = fit_scheme(pts_all, CLQCD_MODELS[1][1], sch)
    like_for_like[sch] = (r0, r1, r2)
    p0 = float(chi2_dist.sf(r0[2], r0[3]))
    p1 = float(chi2_dist.sf(r1[2], r1[3]))
    p2 = float(chi2_dist.sf(r2[2], r2[3]))
    print(f"  {sch:9s} | M0={r0[0][0]:.4f}({np.sqrt(r0[1][0,0]):.4f}) [c2={r0[2]:5.2f}/21 p={p0:.4f}]"
          f" | M1={r1[0][0]:.4f}({np.sqrt(r1[1][0,0]):.4f}) [c2={r1[2]:5.2f}/21 p={p1:.4f}, d(M1-M0)={r1[0][0]-r0[0][0]:+.4f}]"
          f" | M2={r2[0][0]:.4f}({np.sqrt(r2[1][0,0]):.4f}) [c2={r2[2]:5.2f}/20 p={p2:.3f}, d(M2-M0)={r2[0][0]-r0[0][0]:+.4f}]")

# Assert key reviewer-verified shifts and poor-fit status of M1 under shared-Z covariances
assert abs(like_for_like["data_corr"][0][0][0] - 0.2088) < 1e-3
assert abs(like_for_like["data_corr"][1][0][0] - 0.1555) < 1e-3
assert abs(like_for_like["data_corr"][2][0][0] - 0.1153) < 1e-3
assert abs(like_for_like["t0_iter"][1][0][0] - 0.1693) < 1e-3
assert abs(like_for_like["t0_iter"][2][0][0] - 0.0884) < 1e-3
assert abs(like_for_like["nuis_bare"][1][0][0] - 0.1707) < 1e-3
assert abs(like_for_like["nuis_bare"][2][0][0] - 0.0900) < 1e-3
# Under every shared-Z covariance, M1 fits NO BETTER than M0 and has p < 0.002
for sch in ["data_corr", "t0_iter", "nuis_lin", "nuis_bare"]:
    assert like_for_like[sch][1][2] > like_for_like[sch][0][2]
    assert chi2_dist.sf(like_for_like[sch][1][2], 21) < 0.002

# 1B. Parity-violation clamping diagnostic on M0 across all four primary covariance schemes
print("\n[1B] Parity-violation clamping diagnostic on CLQCD Eq. (15) [M0: (S^mu/E)(DG + c_ht/E^2) + c_a a^2]:")
for sch in ["tot_diag", "data_corr", "t0_iter", "nuis_bare"]:
    th_a, pc_a, c2_a, d_a = fit_scheme(pts_all, M0_FN, sch)
    th_k, pc_k, c2_k, d_k = fit_scheme(pts_nkt0, M0_FN, sch)
    th_0, pc_0, c2_0, d_0 = fit_scheme(pts_np0, M0_FN, sch)
    print(f"  {sch:9s} | ALL 24 pts         : DG={th_a[0]:.4f}({np.sqrt(pc_a[0,0]):.4f}) c_ht={th_a[1]:+.4f}({np.sqrt(pc_a[1,1]):.4f}) c_a={th_a[2]:+6.2f}({np.sqrt(pc_a[2,2]):.2f}) | c2/dof={c2_a:5.2f}/{d_a}")
    print(f"  {sch:9s} | drop ONLY Kt(p=0)  : DG={th_k[0]:.4f}({np.sqrt(pc_k[0,0]):.4f}) c_ht={th_k[1]:+.4f}({np.sqrt(pc_k[1,1]):.4f}) c_a={th_k[2]:+6.2f}({np.sqrt(pc_k[2,2]):.2f}) | c2/dof={c2_k:5.2f}/{d_k}")
    print(f"  {sch:9s} | drop ALL p=0 (6pt) : DG={th_0[0]:.4f}({np.sqrt(pc_0[0,0]):.4f}) c_ht={th_0[1]:+.4f}({np.sqrt(pc_0[1,1]):.4f}) c_a={th_0[2]:+6.2f}({np.sqrt(pc_0[2,2]):.2f}) | c2/dof={c2_0:5.2f}/{d_0}")
    assert th_k[2] / th_a[2] > 10.0

# 1C. Full symmetry-consistent model suite M1..M6 + AICc model averaging across all 4 schemes
print("\n[1C] Symmetry-consistent continuum/IMF suite (M1..M6, obeying exact lattice parity <K^t>(p=0)=0):")
clqcd_summary = {}
for sch in ["tot_diag", "data_corr", "t0_iter", "nuis_bare"]:
    print(f"\n  --- Covariance scheme: {sch} (3-loop Z_11, M_p = 1.0 GeV, N = 24) ---")
    rows = []
    for name, fn in CLQCD_MODELS:
        th, pc, c2, dof = fit_scheme(pts_all, fn, sch)
        th_no0, _, _, _ = fit_scheme(pts_np0, fn, sch)
        k = len(th)
        aicc = c2 + 2 * k + 2 * k * (k + 1) / (len(pts_all) - k - 1)
        pv = float(chi2_dist.sf(c2, dof))
        rows.append((name, th, pc, c2, dof, pv, aicc, th_no0[0] - th[0]))
    aicc_all = np.array([r[6] for r in rows])
    w_all = np.exp(-0.5 * (aicc_all - np.min(aicc_all)))
    w_all /= np.sum(w_all)
    w_a2 = np.exp(-0.5 * (aicc_all[:5] - np.min(aicc_all[:5])))
    w_a2 /= np.sum(w_a2)
    for idx, (name, th, pc, c2, dof, pv, aicc, shift0) in enumerate(rows):
        er = np.sqrt(pc[0, 0])
        wa2 = w_a2[idx] if idx < 5 else 0.0
        print(f"    {name:37s} | DG={th[0]:+.4f}({er:.4f}) drop_p0={shift0:+.4f} | c2/dof={c2:5.2f}/{dof:2d} p={pv:.3f} AICc={aicc:5.1f} w_a2={wa2:.3f} w_all={w_all[idx]:.3f}")
    th2, pc2 = rows[1][1], rows[1][2]
    vdiff = np.array([0.0, 1.0, -1.0, 0.0])
    diff_ht = float(vdiff @ th2)
    err_ht = float(np.sqrt(vdiff @ pc2 @ vdiff))
    z_ht = diff_ht / err_ht
    dchi2_ht = rows[0][3] - rows[1][3]
    print(f"    M2 boost-breaking HT splitting: c_ht^t={th2[1]:+.4f}({np.sqrt(pc2[1,1]):.4f}), c_ht^i={th2[2]:+.4f}({np.sqrt(pc2[2,2]):.4f}), diff={diff_ht:+.4f}({err_ht:.4f}) [{z_ht:.2f} sigma, Delta chi2={dchi2_ht:.2f}]")
    dg_a2 = np.array([r[1][0] for r in rows[:5]])
    er_a2 = np.array([np.sqrt(r[2][0, 0]) for r in rows[:5]])
    avg_a2 = float(np.sum(w_a2 * dg_a2))
    stat_a2 = float(np.sqrt(np.sum(w_a2 * er_a2**2)))
    sys_a2 = float(np.sqrt(np.sum(w_a2 * (dg_a2 - avg_a2) ** 2)))
    dg_all = np.array([r[1][0] for r in rows])
    er_all = np.array([np.sqrt(r[2][0, 0]) for r in rows])
    avg_all = float(np.sum(w_all * dg_all))
    stat_all = float(np.sqrt(np.sum(w_all * er_all**2)))
    sys_all = float(np.sqrt(np.sum(w_all * (dg_all - avg_all) ** 2)))
    print(f"    AICc avg O(a^2) [M1..M5]: DG(10 GeV^2) = {avg_a2:.4f} +- {stat_a2:.4f}(stat+Z) +- {sys_a2:.4f}(model) = {avg_a2:.4f}({np.hypot(stat_a2, sys_a2):.4f})")
    print(f"    AICc avg All    [M1..M6]: DG(10 GeV^2) = {avg_all:.4f} +- {stat_all:.4f}(stat+Z) +- {sys_all:.4f}(model) = {avg_all:.4f}({np.hypot(stat_all, sys_all):.4f})")
    clqcd_summary[sch] = {
        "M0": (like_for_like[sch][0][0][0], np.sqrt(like_for_like[sch][0][1][0, 0])),
        "M1": (rows[0][1][0], np.sqrt(rows[0][2][0, 0])),
        "M2": (rows[1][1][0], np.sqrt(rows[1][2][0, 0])),
        "avg_a2": (avg_a2, np.hypot(stat_a2, sys_a2)),
        "avg_all": (avg_all, np.hypot(stat_all, sys_all)),
        "z_ht": z_ht,
    }
    assert z_ht > 4.0

# 1D. Single-component continuum fits, 2-loop Z_11 check, and omitted quark-singlet mixing
print("\n[1D] Single-component continuum fits, 2-loop Z_11 comparison & quark-singlet mixing:")
for comp in ["i", "t"]:
    sub_c = [q for q in pts_all if q[2] == comp and not (comp == "t" and q[1] == 0.0)]
    for sch in ["data_corr", "t0_iter", "nuis_bare"]:
        th_c, pc_c, c2_c, dof_c = fit_scheme(sub_c, lambda q: [q[3], q[3] / q[4] ** 2, q[3] * q[0] ** 2], sch)
        print(f"  K^{comp}-only (n={len(sub_c):2d}) [{sch:9s}]: DG={th_c[0]:.4f}({np.sqrt(pc_c[0,0]):.4f}), c_ht={th_c[1]:+.4f}, c_a={th_c[2]:+.2f} | c2/dof={c2_c:.2f}/{dof_c}")
pts2l = build_clqcd_pts(False, True, True, 1.0)
for sch in ["data_corr", "t0_iter", "nuis_bare"]:
    th2l, pc2l, c2_2l, d_2l = fit_scheme(pts2l, CLQCD_MODELS[1][1], sch)
    print(f"  M2 with 2-loop Z_11 [{sch:9s}]: DG={th2l[0]:.4f}({np.sqrt(pc2l[0,0]):.4f}) | c2/dof={c2_2l:.2f}/{d_2l} (2L-3L shift={th2l[0]-clqcd_summary[sch]['M2'][0]:+.4f})")

z3 = zeta(3)
mu_RI = 4.0
mu_i = mu_RI * np.exp(-5.0 / 6.0)
L_i = -5.0 / 3.0
a_i = alpha_s(mu_i) / (4.0 * np.pi)
nf3 = 3
R12_i = a_i * CF * (3 * L_i + 6) + a_i**2 * (
    CA * CF * (-33 * z3 + 11 * L_i**2 + 203 * L_i / 3 + 4643 / 36)
    + CF**2 * (24 * z3 - 9 * L_i - 77 / 4)
    + CF * nf3 * (-2 * L_i**2 - 26 * L_i / 3 - 289 / 18)
)
R22_i = 1.0 + a_i**2 * CF * nf3 * (-6 * L_i - 12)
U_R = evolve_DG_DS_2loop_matrix(mu_i, np.sqrt(10.0))
R12_10 = (U_R @ np.array([[1.0, R12_i], [0.0, R22_i]]))[0, 1]
mix_shift = (0.80 - 1.03) * R12_10 * 0.44
print(f"  Quark-singlet mixing (BLM mu_RI=4 GeV -> mu_i={mu_i:.3f} GeV): R_12(mu_i)={R12_i:.4f} -> R_12(10 GeV^2)={R12_10:.4f} -> shift ~ {mix_shift:+.4f}")

# 1E. Exact 2-loop DGLAP evolution of continuum Delta G from mu^2 = 10 GeV^2
print("\n[1E] 2-loop MS-bar DGLAP evolution of continuum Delta G (Delta Sigma(10 GeV^2) = 0.35 +- 0.08):")
for nf_chk in [3, 4]:
    g12_2 = (71.0 / 3.0) * CA * CF - 9.0 * CF**2 - (2.0 / 3.0) * CF * nf_chk
    g22_3_from_R22 = (-406.0 / 3.0 + 88.0) * CA * CF * nf_chk + 18.0 * CF**2 * nf_chk + (52.0 / 3.0 - 16.0) * CF * nf_chk**2
    assert abs(g22_3_from_R22 - (-2.0 * nf_chk * g12_2)) < 1e-12
print("  Verified exact anomalous-dimension identity gamma_22^(3) = -2 n_f gamma_12^(2) to <1e-12.")

DS10, DS10_err = 0.35, 0.08
U_10_to_mc = evolve_DG_DS_2loop_matrix(np.sqrt(10.0), 1.28)
U_10_to_4 = evolve_DG_DS_2loop_matrix(np.sqrt(10.0), 2.0)
U_10_to_100 = evolve_DG_DS_2loop_matrix(np.sqrt(10.0), 10.0)
evolved_4 = {}
for label, dg10, err10 in [
    ("CLQCD published M0 (2512.24315)", 0.231, np.hypot(0.017, 0.044)),
    ("M0 Eq.15 (data_corr)", *clqcd_summary["data_corr"]["M0"]),
    ("M0 Eq.15 (t0_iter)", *clqcd_summary["t0_iter"]["M0"]),
    ("M1 parity-only (tot_diag)", *clqcd_summary["tot_diag"]["M1"]),
    ("M1 parity-only (data_corr, poor fit)", *clqcd_summary["data_corr"]["M1"]),
    ("M1 parity-only (t0_iter, poor fit)", *clqcd_summary["t0_iter"]["M1"]),
    ("M2 boost-sep (tot_diag)", *clqcd_summary["tot_diag"]["M2"]),
    ("M2 boost-sep (data_corr)", *clqcd_summary["data_corr"]["M2"]),
    ("M2 boost-sep (t0_iter)", *clqcd_summary["t0_iter"]["M2"]),
    ("M2 boost-sep (nuis_bare)", *clqcd_summary["nuis_bare"]["M2"]),
    ("AICc O(a^2) [M1..M5] (data_corr)", *clqcd_summary["data_corr"]["avg_a2"]),
    ("AICc O(a^2) [M1..M5] (t0_iter)", *clqcd_summary["t0_iter"]["avg_a2"]),
    ("AICc O(a^2) [M1..M5] (nuis_bare)", *clqcd_summary["nuis_bare"]["avg_a2"]),
]:
    v10 = np.array([dg10, DS10])
    cov10 = np.diag([err10**2, DS10_err**2])
    out = [((U @ v10)[0], float(np.sqrt((U @ cov10 @ U.T)[0, 0]))) for U in [U_10_to_mc, U_10_to_4, U_10_to_100]]
    evolved_4[label] = out[1]
    z_jam = (0.44 - dg10) / np.hypot(0.14, err10)
    print(f"  {label:37s}: 1.64->{out[0][0]:+.3f}({out[0][1]:.3f}) | 4->{out[1][0]:+.3f}({out[1][1]:.3f}) | 10->{dg10:.3f}({err10:.3f}) | 100->{out[2][0]:.3f}({out[2][1]:.3f}) | vsJAM:{z_jam:.2f}sig")


# ==============================================================================
# MODULE 2: Exact Dec 2026 MS-bar Matching & HadStruc 48-Point Reanalysis
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 2: DEC 2026 MS-BAR MATCHING & HADSTRUC 48-PT REANALYSIS (2207.08733)")
print("=" * 78)

print(f"\n[2A] 2-loop alpha_s check: alpha_s(m_c=1.28)={alpha_s(1.28):.4f} (2612.35849: 0.373), alpha_s(2 GeV)={alpha_s(2.0):.4f}, alpha_s(sqrt(10))={alpha_s(np.sqrt(10.0)):.4f}")
assert abs(alpha_s(1.28) - 0.373) < 0.001


def kernel_mellin_coeffs(n):
    I_L, _ = quad(lambda u: 2 * (1 - u + 2 * u**2) * u**n + (2 / (u - 1)) * (u**n - 1.0), 0.0, 1.0, epsabs=1e-13)
    I_L += -0.5
    I_F, _ = quad(lambda u: (3 - u + 2 * u**2) * u**n + ((3 + 4 * np.log(1 - u)) / (u - 1)) * (u**n - 1.0), 0.0, 1.0, epsabs=1e-13)
    I_F += -1.5
    num_L = CA * (I_L - 0.5)
    num_F = CA * I_F
    gq_L = -CF * (n + 4.0) / ((n + 2.0) * (n + 3.0))
    gq_F = -CF * 2.0 / ((n + 2.0) * (n + 3.0))
    return num_L, num_F, gq_L, gq_F


K_MEL = {n: kernel_mellin_coeffs(n) for n in [1, 3, 5, 7, 9, 11]}
assert abs(K_MEL[1][0] - 7.0) < 1e-12
assert abs(K_MEL[1][1] - (-2.5)) < 1e-12
assert abs(K_MEL[1][2] - (-5.0 * CF / 12.0)) < 1e-12
assert abs(K_MEL[1][3] - (-CF / 6.0)) < 1e-12

test_f = lambda x: 1.2 * (x ** (-0.2)) * ((1.0 - x) ** 5.0)
Ip_fn = lambda nu: quad(lambda x: x * np.sin(x * nu) * test_f(x), 0.0, 1.0, epsabs=1e-13, epsrel=1e-13)[0]

print("\n[2B] Direct Ioffe-time cross-check: 2612.35849 Eq. (39) vs Eq. (50)-(51) vs Mellin series (L_mu=1.2, r=1.342):")
L_chk, r_chk = 1.2, 1.342
for nu_t in [0.5, 1.5, 3.0]:
    Ip0 = Ip_fn(nu_t)
    t_B, _ = quad(lambda u: (2 * u**2 / (1 - u) + 4 * u * (1 - u)) * (Ip_fn(u * nu_t) - Ip0), 0.0, 1.0, epsabs=1e-11)
    t_D1, _ = quad(lambda u: (4 * (u + np.log(1 - u)) / (1 - u) - (1 / (1 - u) - (1 - u))) * (Ip_fn(u * nu_t) - Ip0), 0.0, 1.0, epsabs=1e-11)
    t_D2, _ = quad(lambda u: 2 * u * (1 - u) * Ip_fn(u * nu_t), 0.0, 1.0, epsabs=1e-11)
    v_bmr_mn = -Nc * (L_chk * (t_B - 0.5 * Ip0) + (t_D1 + t_D2 - 0.5 * Ip0)) + CF * (4 / 3) * r_chk * L_chk * Ip0 - ((7 / 6) * Nc + (4 / 3) * CF * r_chk) * Ip0
    t_reg, _ = quad(lambda u: (3 - u + 2 * u**2 + 2 * (1 - u + 2 * u**2) * L_chk) * Ip_fn(u * nu_t), 0.0, 1.0, epsabs=1e-11)
    t_pls, _ = quad(lambda u: ((3 + 2 * L_chk + 4 * np.log(1 - u)) / (u - 1.0)) * (Ip_fn(u * nu_t) - Ip0), 0.0, 1.0, epsabs=1e-11)
    v_direct = CA * (t_reg + t_pls + (-1.5 - 0.5 * L_chk) * Ip0) - (CA * (0.5 * L_chk) + CA * ((5 / 6) * L_chk + 8 / 3) + CF * r_chk * ((-4 / 3) * L_chk + 4 / 3)) * Ip0
    den_L = CA * (5 / 6) - CF * r_chk * (4 / 3)
    den_F = CA * (8 / 3) + CF * r_chk * (4 / 3)
    v_mel = 0.0
    fact = 1.0
    for k in range(6):
        n = 2 * k + 1
        if k > 0:
            fact *= (n - 1) * n
        Mn, _ = quad(lambda x: (x ** (n + 1)) * test_f(x), 0.0, 1.0, epsabs=1e-13)
        nl, nf_c, _, _ = K_MEL[n]
        v_mel += ((-1) ** k / fact) * (nu_t**n) * ((nl - den_L) * L_chk + (nf_c - den_F)) * Mn
    diff_12 = abs(v_bmr_mn - v_direct)
    diff_13 = abs(v_bmr_mn - v_mel)
    print(f"  nu={nu_t:.1f}: Eq(50-51)={v_bmr_mn:+.12f} | Eq(39)={v_direct:+.12f} | |diff_12|={diff_12:.2e} | |diff_Mellin|={diff_13:.2e}")
    assert diff_12 < 1e-11

print("\n[2C] Numerator vs Unpolarized-Denominator 1-loop breakdown at n=1 (JAM scale mu(z), <x_g>(2GeV)=0.420, r(2GeV)=1.381):")
a_HS = 0.094
for za in [1, 2, 3, 4, 6]:
    z_gev = za * a_HS / HBAR_C
    mu_z = max(MC, 2.0 * np.exp(-GAMMA_E) / z_gev)
    L_z = np.log(z_gev**2 * mu_z**2 * np.exp(2 * GAMMA_E) / 4.0)
    _, r_z = evolve_xg_r(0.420, mu_z)
    a2pi = alpha_s(mu_z) / (2.0 * np.pi)
    d_num = a2pi * (K_MEL[1][0] * L_z + K_MEL[1][1])
    d_den_MS = a2pi * ((CA * (5 / 6) - CF * r_z * (4 / 3)) * L_z + CA * (8 / 3) + CF * r_z * (4 / 3))
    c_lin = 1.0 + d_num - d_den_MS
    c_rat = (1.0 + d_num) / (1.0 + d_den_MS)
    c_bmr = 1.0 + a2pi * ((K_MEL[1][0] - (CA * (5 / 6) - Nc * r_z * (4 / 3))) * L_z + K_MEL[1][1] - CA * 1.5)
    print(f"  z={za}a ({za*a_HS:.3f}fm) mu={mu_z:.3f} L={L_z:+.3f} | d_num={d_num:+.3f} d_den_MS={d_den_MS:+.3f} | C1_BMR={c_bmr:.3f} C1_MS_lin={c_lin:.3f} C1_MS_rat={c_rat:.3f}")

# All 48 published HadStruc zero-flow-time matrix elements (2207.08733 Appendix C, Table V)
# NOTE: All 48 points share one gauge ensemble; only marginal errors (no 48x48 covariance) are published.
HADSTRUC_RAW = [
    (0.41, 1, 0.20, 0.697, 0.067), (0.41, 2, 0.39, 1.294, 0.122),
    (0.41, 3, 0.59, 1.859, 0.165), (0.41, 4, 0.79, 2.348, 0.244),
    (0.41, 5, 0.98, 2.682, 0.345), (0.41, 6, 1.18, 2.783, 0.414),
    (0.41, 7, 1.37, 2.891, 0.504), (0.41, 8, 1.57, 3.209, 0.591),
    (0.82, 1, 0.39, 0.386, 0.039), (0.82, 2, 0.79, 0.672, 0.061),
    (0.82, 3, 1.18, 1.000, 0.100), (0.82, 4, 1.57, 1.147, 0.119),
    (0.82, 5, 1.96, 1.445, 0.185), (0.82, 6, 2.36, 1.335, 0.219),
    (0.82, 7, 2.75, 1.470, 0.258), (0.82, 8, 3.14, 1.501, 0.271),
    (1.23, 1, 0.59, 0.272, 0.029), (1.23, 2, 1.18, 0.473, 0.050),
    (1.23, 3, 1.77, 0.644, 0.059), (1.23, 4, 2.36, 0.744, 0.087),
    (1.23, 5, 2.95, 0.936, 0.121), (1.23, 6, 3.53, 0.953, 0.154),
    (1.23, 7, 4.12, 0.984, 0.185), (1.23, 8, 4.71, 0.977, 0.213),
    (1.64, 1, 0.79, 0.215, 0.022), (1.64, 2, 1.57, 0.389, 0.040),
    (1.64, 3, 2.36, 0.512, 0.058), (1.64, 4, 3.14, 0.635, 0.076),
    (1.64, 5, 3.93, 0.685, 0.109), (1.64, 6, 4.71, 0.760, 0.123),
    (1.64, 7, 5.50, 0.798, 0.161), (1.64, 8, 6.28, 0.740, 0.159),
    (2.05, 1, 0.98, 0.188, 0.028), (2.05, 2, 1.96, 0.315, 0.045),
    (2.05, 3, 2.95, 0.456, 0.062), (2.05, 4, 3.93, 0.539, 0.079),
    (2.05, 5, 4.91, 0.646, 0.116), (2.05, 6, 5.89, 0.649, 0.140),
    (2.05, 7, 6.87, 0.817, 0.213), (2.05, 8, 7.85, 0.852, 0.208),
    (2.46, 1, 1.18, 0.175, 0.023), (2.46, 2, 2.36, 0.279, 0.046),
    (2.46, 3, 3.53, 0.419, 0.062), (2.46, 4, 4.71, 0.463, 0.081),
    (2.46, 5, 5.89, 0.549, 0.106), (2.46, 6, 7.07, 0.424, 0.105),
    (2.46, 7, 8.25, 0.560, 0.134), (2.46, 8, 9.42, 0.454, 0.133),
]
P_VALS_HS = sorted(set(r[0] for r in HADSTRUC_RAW))

print("\n[2D] Fixed-z point-estimate separation c0(p,z)/nu = B_0(z)/p^2 + A_eff(z) across z=1a..8a:")
print("     (Diagonal-weighted point estimates ONLY; full 48x48 covariance is not published, so no z-score is claimed)")
b0_vals = []
c2_b0_sum = 0.0
for za in range(1, 9):
    sub = [r for r in HADSTRUC_RAW if r[1] == za]
    p = np.array([r[0] for r in sub])
    y = np.array([r[3] / r[2] for r in sub])
    s = np.array([r[4] / r[2] for r in sub])
    W = np.diag(1.0 / s**2)
    X = np.column_stack([1.0 / p**2, np.ones_like(p)])
    pc = np.linalg.inv(X.T @ W @ X)
    th = pc @ (X.T @ W @ y)
    c2_z = float((y - X @ th).T @ W @ (y - X @ th))
    c2_b0_sum += c2_z
    b0_vals.append(th[0])
    print(f"  z={za}a ({za*a_HS:.3f}fm): B_0(z) = {th[0]:.4f} (diag_err={np.sqrt(pc[0,0]):.4f}) | A_eff(z) = {th[1]:+.4f} (diag_err={np.sqrt(pc[1,1]):.4f}) | c2_diag={c2_z:.2f}/4")
assert all(b0_vals[i] > b0_vals[i + 1] for i in range(len(b0_vals) - 1))
print(f"  Central-value trend z=1a -> 8a: {b0_vals[0]:.4f} -> {b0_vals[-1]:.4f} (-{100*(1-b0_vals[-1]/b0_vals[0]):.1f}%, strictly monotonic across all 8 z)")
print(f"  Combined diagonal residual sum: chi2_diag/dof = {c2_b0_sum:.2f}/32 = {c2_b0_sum/32:.3f} << 1 (confirms strong positive intra-ensemble correlation)")


def match_gg_gq(n, za, scheme, mu, r_val):
    z = za * a_HS / HBAR_C
    L = np.log(z**2 * mu**2 * np.exp(2 * GAMMA_E) / 4.0)
    a2pi = alpha_s(mu) / (2.0 * np.pi)
    num_L, num_F, gq_L, gq_F = K_MEL[n]
    den_L = CA * (5 / 6) - CF * r_val * (4 / 3)
    den_L_typo = CA * (5 / 6) - Nc * r_val * (4 / 3)
    den_F_BMR = CA * 1.5
    den_F_MS = CA * (8 / 3) + CF * r_val * (4 / 3)
    if scheme == "LO":
        return 1.0, 0.0
    if scheme == "BMR_printed":
        return 1.0 + a2pi * ((num_L - den_L_typo) * L + (num_F - den_F_BMR)), a2pi * (gq_L * L + gq_F)
    if scheme == "BMR_CFfixed":
        return 1.0 + a2pi * ((num_L - den_L) * L + (num_F - den_F_BMR)), a2pi * (gq_L * L + gq_F)
    if scheme == "MSbar_lin":
        return 1.0 + a2pi * ((num_L - den_L) * L + (num_F - den_F_MS)), a2pi * (gq_L * L + gq_F)
    if scheme == "MSbar_ratio":
        den = 1.0 + a2pi * (den_L * L + den_F_MS)
        return (1.0 + a2pi * (num_L * L + num_F)) / den, (a2pi * (gq_L * L + gq_F)) / den
    raise ValueError(scheme)


print("\n[2E] Global Moment Point Estimates from HadStruc Table V (mu_ref=2.0 GeV, <x_g>=0.420, <x^2 DeltaSigma>=0.050):")
print("     (Diagonal-weighted fits; diag_err & chi2_diag/dof are NOT valid correlated significances)")
xg_2, M3_S_2, M5_S_2 = 0.420, 0.050, 0.012
sub27 = [r for r in HADSTRUC_RAW if 2 <= r[1] <= 7]
y27 = np.array([r[3] * xg_2 for r in sub27])
s27 = np.array([r[4] * xg_2 for r in sub27])
W27 = np.diag(1.0 / s27**2)
X_m1 = np.array([[r[2], -(r[2] ** 3) / 6.0, xg_2 * r[2] / (r[0] ** 2)] for r in sub27])
pc_m1 = np.linalg.inv(X_m1.T @ W27 @ X_m1)
th_m1 = pc_m1 @ (X_m1.T @ W27 @ y27)
c2_m1 = float((y27 - X_m1 @ th_m1).T @ W27 @ (y27 - X_m1 @ th_m1))
zvals27 = sorted(set(r[1] for r in sub27))
X_fb = np.zeros((len(sub27), 2 + len(zvals27)))
for i, r in enumerate(sub27):
    X_fb[i, 0] = r[2]
    X_fb[i, 1] = -(r[2] ** 3) / 6.0
    X_fb[i, 2 + zvals27.index(r[1])] = xg_2 * r[2] / (r[0] ** 2)
pc_fb = np.linalg.inv(X_fb.T @ W27 @ X_fb)
th_fb = pc_fb @ (X_fb.T @ W27 @ y27)
c2_fb = float((y27 - X_fb @ th_fb).T @ W27 @ (y27 - X_fb @ th_fb))
print(f"  LO Method-I (const B0, z in [2a,7a]): <x^2 Dg>={th_m1[0]:+.4f} (diag={np.sqrt(pc_m1[0,0]):.4f}), <x^4 Dg>={th_m1[1]:+.5f} (diag={np.sqrt(pc_m1[1,1]):.5f}), c2_diag={c2_m1:.2f}/33")
print(f"  LO Free-B0(z)         (z in [2a,7a]): <x^2 Dg>={th_fb[0]:+.4f} (diag={np.sqrt(pc_fb[0,0]):.4f}), <x^4 Dg>={th_fb[1]:+.5f} (diag={np.sqrt(pc_fb[1,1]):.5f}), c2_diag={c2_fb:.2f}/28 (c2_diag/dof={c2_fb/28:.3f} << 1)")

U3_z, U5_z, xg_r_z = {}, {}, {}
for za in range(1, 9):
    mu_z = max(MC, 2.0 * np.exp(-GAMMA_E) / (za * a_HS / HBAR_C))
    U3_z[za] = evolve_moment_LO(3, 2.0, mu_z)
    U5_z[za] = evolve_moment_LO(5, 2.0, mu_z)
    xg_r_z[za] = (mu_z, *evolve_xg_r(xg_2, mu_z))
U3_4_to_10 = evolve_moment_LO(3, 2.0, np.sqrt(10.0))

hadstruc_m2 = {}
for zmin, zmax in [(1, 4), (2, 6), (2, 7)]:
    sub = [r for r in HADSTRUC_RAW if zmin <= r[1] <= zmax]
    zvals = sorted(set(r[1] for r in sub))
    nz = len(zvals)
    print(f"\n  --- JAM-scale mu(z) + RG-evolved Free-B0(z), z in [{zmin}a, {zmax}a] (N={len(sub)}, diagonal weights) ---")
    bmr_val = None
    for sc in ["BMR_printed", "BMR_CFfixed", "MSbar_lin", "MSbar_ratio"]:
        y = np.array([r[3] for r in sub])
        s = np.array([r[4] for r in sub])
        y_adj = y.copy()
        X = np.zeros((len(sub), 2 + nz))
        for i, (p, za, nu, c0, err) in enumerate(sub):
            mu_z, xg_z, r_z = xg_r_z[za]
            c1g, c1q = match_gg_gq(1, za, sc, mu_z, r_z)
            c3g, c3q = match_gg_gq(3, za, sc, mu_z, r_z)
            U3, U5 = U3_z[za], U5_z[za]
            eff_1g = (c1g * U3[1, 1] + c1q * U3[0, 1]) / xg_z
            eff_1S = (c1g * U3[1, 0] + c1q * U3[0, 0]) / xg_z
            eff_3g = (c3g * U5[1, 1] + c3q * U5[0, 1]) / xg_z
            eff_3S = (c3g * U5[1, 0] + c3q * U5[0, 0]) / xg_z
            y_adj[i] -= eff_1S * M3_S_2 * nu - (1.0 / 6.0) * eff_3S * M5_S_2 * (nu**3)
            X[i, 0] = eff_1g * nu
            X[i, 1] = -(1.0 / 6.0) * eff_3g * (nu**3)
            X[i, 2 + zvals.index(za)] = nu / (p**2)
        W = np.diag(1.0 / s**2)
        pc = np.linalg.inv(X.T @ W @ X)
        th = pc @ (X.T @ W @ y_adj)
        er = np.sqrt(np.diag(pc))
        c2 = float((y_adj - X @ th).T @ W @ (y_adj - X @ th))
        m2_10 = U3_4_to_10[1, 1] * th[0] + U3_4_to_10[1, 0] * M3_S_2
        m2_10_er = U3_4_to_10[1, 1] * er[0]
        if sc == "BMR_printed":
            bmr_val = th[0]
        rel = 100.0 * (th[0] / bmr_val - 1.0)
        print(f"    {sc:11s} | <x^2 Dg>(4)={th[0]:+.4f} (diag={er[0]:.4f}) [{rel:+5.1f}% vs BMR] | <x^2 Dg>(10)={m2_10:+.4f} ({m2_10_er:.4f}) | <x^4 Dg>(4)={th[1]:+.5f} ({er[1]:.5f}) | c2_diag={c2:.2f}/{len(sub)-2-nz}")
        hadstruc_m2[(zmin, zmax, sc)] = (th[0], er[0], th[1], er[1])
    assert hadstruc_m2[(zmin, zmax, "MSbar_ratio")][0] / hadstruc_m2[(zmin, zmax, "BMR_printed")][0] > 1.40

# 2F. Synthetic Toeplitz Correlation Sensitivity Diagnostic (explicitly NOT a measured covariance)
print("\n[2F] Synthetic separable Toeplitz correlation sensitivity diagnostic (Corr = rho_z^|dz| * rho_p^|dip|):")
print("     (DIAGNOSTIC ONLY -- illustrates error/chi2 sensitivity; true 48x48 HadStruc covariance is unavailable)")
sub26 = [r for r in HADSTRUC_RAW if 2 <= r[1] <= 6]
zvals26 = sorted(set(r[1] for r in sub26))
nz26 = len(zvals26)
for rho_z, rho_p in [(0.0, 0.0), (0.50, 0.30), (0.70, 0.50), (0.85, 0.50)]:
    # 1) LO Method-I vs Free-B0(z) on z in [2a, 7a]
    N27 = len(sub27)
    C27 = np.zeros((N27, N27))
    for i in range(N27):
        pi, zi = P_VALS_HS.index(sub27[i][0]), sub27[i][1]
        for j in range(N27):
            pj, zj = P_VALS_HS.index(sub27[j][0]), sub27[j][1]
            C27[i, j] = s27[i] * s27[j] * (rho_z ** abs(zi - zj)) * (rho_p ** abs(pi - pj))
    C27i = np.linalg.inv(C27)
    pc_m1s = np.linalg.inv(X_m1.T @ C27i @ X_m1)
    th_m1s = pc_m1s @ (X_m1.T @ C27i @ y27)
    c2_m1s = float((y27 - X_m1 @ th_m1s).T @ C27i @ (y27 - X_m1 @ th_m1s))
    pc_fbs = np.linalg.inv(X_fb.T @ C27i @ X_fb)
    th_fbs = pc_fbs @ (X_fb.T @ C27i @ y27)
    c2_fbs = float((y27 - X_fb @ th_fbs).T @ C27i @ (y27 - X_fb @ th_fbs))
    # 2) MSbar_ratio vs BMR_printed on z in [2a, 6a]
    N26 = len(sub26)
    s26 = np.array([r[4] for r in sub26])
    C26 = np.zeros((N26, N26))
    for i in range(N26):
        pi, zi = P_VALS_HS.index(sub26[i][0]), sub26[i][1]
        for j in range(N26):
            pj, zj = P_VALS_HS.index(sub26[j][0]), sub26[j][1]
            C26[i, j] = s26[i] * s26[j] * (rho_z ** abs(zi - zj)) * (rho_p ** abs(pi - pj))
    C26i = np.linalg.inv(C26)
    vals_26 = {}
    for sc in ["BMR_printed", "MSbar_ratio"]:
        y_adj = np.array([r[3] for r in sub26], dtype=float)
        X = np.zeros((N26, 2 + nz26))
        for i, (p, za, nu, c0, err) in enumerate(sub26):
            mu_z, xg_z, r_z = xg_r_z[za]
            c1g, c1q = match_gg_gq(1, za, sc, mu_z, r_z)
            c3g, c3q = match_gg_gq(3, za, sc, mu_z, r_z)
            U3, U5 = U3_z[za], U5_z[za]
            eff_1g = (c1g * U3[1, 1] + c1q * U3[0, 1]) / xg_z
            eff_1S = (c1g * U3[1, 0] + c1q * U3[0, 0]) / xg_z
            eff_3g = (c3g * U5[1, 1] + c3q * U5[0, 1]) / xg_z
            eff_3S = (c3g * U5[1, 0] + c3q * U5[0, 0]) / xg_z
            y_adj[i] -= eff_1S * M3_S_2 * nu - (1.0 / 6.0) * eff_3S * M5_S_2 * (nu**3)
            X[i, 0] = eff_1g * nu
            X[i, 1] = -(1.0 / 6.0) * eff_3g * (nu**3)
            X[i, 2 + zvals26.index(za)] = nu / (p**2)
        pc = np.linalg.inv(X.T @ C26i @ X)
        th = pc @ (X.T @ C26i @ y_adj)
        c2 = float((y_adj - X @ th).T @ C26i @ (y_adj - X @ th))
        vals_26[sc] = (th[0], np.sqrt(pc[0, 0]), c2)
    rel_26 = 100.0 * (vals_26["MSbar_ratio"][0] / vals_26["BMR_printed"][0] - 1.0)
    print(f"  rho_z={rho_z:.2f}, rho_p={rho_p:.2f} | LO[2-7a] Free-B0: M2={th_fbs[0]:.4f}({np.sqrt(pc_fbs[0,0]):.4f}) c2={c2_fbs:5.2f}/28 (M-I c2={c2_m1s:5.2f}/33)"
          f" | MS_rat[2-6a]: M2={vals_26['MSbar_ratio'][0]:.4f}({vals_26['MSbar_ratio'][1]:.4f}) [{rel_26:+5.1f}% vs BMR, c2={vals_26['MSbar_ratio'][2]:5.2f}/23]")


# ==============================================================================
# MODULE 3: Exact Model-Independent Convex Positivity Bounds (Theorems 1-3)
# ==============================================================================
print("\n" + "=" * 78)
print("MODULE 3: MODEL-INDEPENDENT CONVEX POSITIVITY BOUNDS (THEOREMS 1-3)")
print("=" * 78)

nu_mono = brentq(lambda nu: np.tan(nu) + nu, 1.8, 2.3, xtol=1e-14, rtol=1e-14)
print(f"\n[3A] Exact Ioffe-time monotonicity limit nu_mono (tan(nu) = -nu): nu_mono = {nu_mono:.7f}")
assert abs(np.tan(nu_mono) + nu_mono) < 1e-12

x_lo = np.geomspace(1e-4, 0.1, 300, endpoint=False)
x_hi = np.linspace(0.1, 1.0, 401)
XG = np.concatenate([x_lo, x_hi])
WQ = np.zeros_like(XG)
dxg = np.diff(XG)
WQ[:-1] += 0.5 * dxg
WQ[1:] += 0.5 * dxg


def make_g_vec(alpha, beta, xg_norm=0.42):
    raw = (XG ** (alpha - 1.0)) * ((1.0 - XG) ** beta)
    return raw * (xg_norm / np.sum(WQ * XG * raw))


G_SOFT = make_g_vec(-0.10, 7.0, 0.42)
G_STD = make_g_vec(-0.05, 5.5, 0.42)
G_HARD = make_g_vec(+0.05, 4.5, 0.42)

# 3B. Theorem 1 verification (analytical Neyman-Pearson ceiling vs LP & strong duality)
g_std_cont = lambda x: (0.42 / quad(lambda t: t ** (-0.05) * (1 - t) ** 5.5, 0, 1)[0]) * (x ** (-1.05)) * ((1 - x) ** 5.5)
print("\n[3B] Theorem 1 verification (analytical Neyman-Pearson U_2(DG) vs LP & strong duality):")
for dg_val in [0.038, 0.060, 0.094, 0.156, 0.240]:
    xs = brentq(lambda s: quad(g_std_cont, s, 1.0)[0] - dg_val, 1e-5, 0.999)
    u2_ana, _ = quad(lambda x: x**2 * g_std_cont(x), xs, 1.0)
    res_lp = linprog(-WQ * (XG**2), A_eq=WQ[None, :], b_eq=[dg_val], bounds=[(0.0, gi) for gi in G_STD], method="highs")
    u2_lp = -res_lp.fun
    lam_opt = -res_lp.eqlin.marginals[0]
    dual_val = lam_opt * dg_val + float(np.sum(WQ * np.maximum(0.0, XG**2 - lam_opt) * G_STD))
    print(f"  DG={dg_val:.3f}: x_*={xs:.5f} | U2_ana={u2_ana:.6f} vs U2_LP={u2_lp:.6f} (rel={abs(u2_ana-u2_lp)/u2_ana:.2e}) | primal-dual={abs(u2_lp-dual_val):.2e}")
    assert abs(u2_ana - u2_lp) / u2_ana < 5e-4
    assert abs(u2_lp - dual_val) < 1e-11


def build_U2_maps(g_vec):
    G_inc = np.cumsum((WQ * g_vec)[::-1])
    U2_inc = np.cumsum((WQ * (XG**2) * g_vec)[::-1])
    X_dec = XG[::-1]

    def U2_of_G(G_arr):
        G_arr = np.asarray(G_arr)
        return np.where(G_arr <= 0.0, 0.0, np.interp(G_arr, G_inc, U2_inc))

    def G_of_U2(M2_arr):
        M2_arr = np.asarray(M2_arr)
        return np.where(M2_arr <= 0.0, 0.0, np.where(M2_arr > U2_inc[-1], np.inf, np.interp(M2_arr, U2_inc, G_inc)))

    def xstar_of_G(G_val):
        if G_val <= 0.0:
            return 1.0
        return float(np.interp(G_val, G_inc, X_dec))

    return U2_of_G, G_of_U2, xstar_of_G


def compute_min_dg_minus_lp(g_vec, dg_val, m2_val, x_loc=0.0):
    """Solve exact LP for min Delta G_- subject to |Dg|<=g, int Dg=dg_val, int x^2 Dg=m2_val, and Dg>=0 on [0, x_loc)."""
    N = len(XG)
    A_eq = np.vstack([np.concatenate([WQ, -WQ]), np.concatenate([WQ * XG**2, -WQ * XG**2])])
    c_obj = np.concatenate([np.zeros(N), WQ])
    b_pos = [(0.0, gi) for gi in g_vec]
    b_neg = [(0.0, 0.0 if xi < x_loc else gi) for xi, gi in zip(XG, g_vec)]
    res = linprog(c_obj, A_eq=A_eq, b_eq=[dg_val, m2_val], bounds=b_pos + b_neg, method="highs")
    return float(res.fun) if res.success else np.nan


# 3C. Theorem 2 central-value sensitivity across g(x) shapes (explicitly highlighting M1 saturation & hard g(x) drop)
print("\n[3C] Theorem 2 central-value sensitivity (WITHOUT uncertainties -- diagnostic reference only, mu^2=4 GeV^2):")
dg_m2_dc, sig_m2_dc = evolved_4["M2 boost-sep (data_corr)"]
dg_m2_t0, sig_m2_t0 = evolved_4["M2 boost-sep (t0_iter)"]
dg_m1_dc, sig_m1_dc = evolved_4["M1 parity-only (data_corr, poor fit)"]
dg_m1_t0, sig_m1_t0 = evolved_4["M1 parity-only (t0_iter, poor fit)"]
m2_hs26, sig_hs26 = hadstruc_m2[(2, 6, "MSbar_ratio")][0], hadstruc_m2[(2, 6, "MSbar_ratio")][1]
m2_hs14, sig_hs14 = hadstruc_m2[(1, 4, "MSbar_ratio")][0], hadstruc_m2[(1, 4, "MSbar_ratio")][1]

for g_lbl, gv in [("Soft (b=7.0)", G_SOFT), ("Std  (b=5.5)", G_STD), ("Hard (b=4.5)", G_HARD), ("Std +10% NLO", 1.10 * G_STD)]:
    U2_fn, G_inv, _ = build_U2_maps(gv)
    d_m2dc_26 = compute_min_dg_minus_lp(gv, dg_m2_dc, m2_hs26)
    d_m2dc_14 = compute_min_dg_minus_lp(gv, dg_m2_dc, m2_hs14)
    d_m1dc_26 = compute_min_dg_minus_lp(gv, dg_m1_dc, m2_hs26)
    d_m1dc_14 = compute_min_dg_minus_lp(gv, dg_m1_dc, m2_hs14)
    d_m2t0_26 = compute_min_dg_minus_lp(gv, dg_m2_t0, m2_hs26)
    # Cross-check LP vs fast analytical inverter
    assert abs(d_m2dc_26 - max(0.0, float(G_inv(m2_hs26)) - dg_m2_dc)) < 5e-4
    print(f"  {g_lbl:13s} | U2({dg_m2_t0:.3f})={float(U2_fn(dg_m2_t0)):.4f}, U2({dg_m2_dc:.3f})={float(U2_fn(dg_m2_dc)):.4f}, U2({dg_m1_dc:.3f})={float(U2_fn(dg_m1_dc)):.4f}"
          f" | cen min DG_-: [M2_dc,2-6a]={d_m2dc_26:.4f}, [M2_dc,1-4a]={d_m2dc_14:.4f}, [M1_dc,2-6a]={d_m1dc_26:.4f}, [M1_dc,1-4a]={d_m1dc_14:.4f}, [M2_t0,2-6a]={d_m2t0_26:.4f}")
# Explicit check at the rounded inputs (DG=0.060, M2=0.0141) quoted in previous submission:
d_rnd_std = compute_min_dg_minus_lp(G_STD, 0.060, 0.0141)
d_rnd_hard = compute_min_dg_minus_lp(G_HARD, 0.060, 0.0141)
print(f"  Rounded benchmark check (DG=0.060, M2=0.0141): Std g(x) -> {d_rnd_std:.4f}, Hard g(x) -> {d_rnd_hard:.4f} (unrounded {dg_m2_dc:.4f}, {m2_hs26:.5f}: {compute_min_dg_minus_lp(G_STD, dg_m2_dc, m2_hs26):.4f} / {compute_min_dg_minus_lp(G_HARD, dg_m2_dc, m2_hs26):.4f})")
assert abs(d_rnd_hard - 0.0006) < 1e-4

# 3D. Theorem 2 FULL Uncertainty Propagation (Deterministic Monte Carlo N=200,000 + Linear Gaussian z-score)
print("\n[3D] Theorem 2 FULL uncertainty propagation (N=200,000 MC + linear Gaussian z-score for M2 - U2(DG) > 0):")
rng = np.random.default_rng(20261231)
N_MC = 200000
t2_scenarios = [
    ("M2(data_corr) + HS_rat[2-6a]", dg_m2_dc, sig_m2_dc, m2_hs26, sig_hs26),
    ("M2(data_corr) + HS_rat[1-4a]", dg_m2_dc, sig_m2_dc, m2_hs14, sig_hs14),
    ("M1(data_corr) + HS_rat[2-6a]", dg_m1_dc, sig_m1_dc, m2_hs26, sig_hs26),
    ("M1(data_corr) + HS_rat[1-4a]", dg_m1_dc, sig_m1_dc, m2_hs14, sig_hs14),
    ("M2(t0_iter)   + HS_rat[2-6a]", dg_m2_t0, sig_m2_t0, m2_hs26, sig_hs26),
    ("M2(t0_iter)   + HS_rat[1-4a]", dg_m2_t0, sig_m2_t0, m2_hs14, sig_hs14),
    ("M1(t0_iter)   + HS_rat[2-6a]", dg_m1_t0, sig_m1_t0, m2_hs26, sig_hs26),
    ("M1(t0_iter)   + HS_rat[1-4a]", dg_m1_t0, sig_m1_t0, m2_hs14, sig_hs14),
]
for g_lbl, gv in [("Std  (b=5.5)", G_STD), ("Hard (b=4.5)", G_HARD), ("Soft (b=7.0)", G_SOFT), ("Std +10% NLO", 1.10 * G_STD)]:
    U2_fn, G_inv, xstar_fn = build_U2_maps(gv)
    print(f"\n  Unpolarized g(x) = {g_lbl}:")
    for s_lbl, dg_m, dg_s, m2_m, m2_s in t2_scenarios:
        dg_samp = rng.normal(dg_m, dg_s, N_MC)
        m2_samp = rng.normal(m2_m, m2_s, N_MC)
        dgm_min = np.maximum(0.0, G_inv(np.maximum(0.0, m2_samp)) - dg_samp)
        dgm_cen = max(0.0, float(G_inv(max(0.0, m2_m))) - dg_m)
        p_pos = float(np.mean(dgm_min > 0.0))
        q05, q16, q50, q84 = np.percentile(dgm_min, [5.0, 15.865, 50.0, 84.135])
        u2_cen = float(U2_fn(max(0.0, dg_m)))
        xs_cen = xstar_fn(dg_m)
        sig_exc = np.hypot(m2_s, (xs_cen**2) * dg_s)
        z_exc = (m2_m - u2_cen) / sig_exc
        print(f"    {s_lbl:29s} | DG={dg_m:.3f}({dg_s:.3f}) M2={m2_m:.4f}({m2_s:.4f}) | cen={dgm_cen:.4f} | z(M2-U2)={z_exc:+.2f} | P(DG_->0)={100*p_pos:5.1f}% | 68%=[{q16:.4f},{q84:.4f}] 95%LB={q05:.4f}")
        if g_lbl in ("Std  (b=5.5)", "Hard (b=4.5)", "Std +10% NLO"):
            assert q05 == 0.0  # Data do NOT force Delta G_- > 0 at 95% CL for Std/Hard/NLO-relaxed g(x)

# 3E. Constructive LP check that Theorem 2 does NOT localize negative helicity to small x
print("\n[3E] Theorem 2 x-localization counterexample (g_std, DG=0.060, M2=0.0141):")
print("     Forbidding ALL negative helicity on [0, x_loc) -- negative helicity allowed ONLY on [x_loc, 1]:")
for x_loc in [0.00, 0.05, 0.10, 0.15, 0.20, 0.25]:
    val = compute_min_dg_minus_lp(G_STD, 0.060, 0.0141, x_loc=x_loc)
    status = f"FEASIBLE (min DG_- = {val:.4f})" if not np.isnan(val) else "INFEASIBLE"
    print(f"  Dg(x) >= 0 on [0, {x_loc:.2f}), neg allowed ONLY on [{x_loc:.2f}, 1]: {status}")
assert not np.isnan(compute_min_dg_minus_lp(G_STD, 0.060, 0.0141, x_loc=0.20))

# 3F. Theorem 3: Exact Negative-Large-x Exclusion Ceilings, Joint LP Envelopes, and Future Targets
print("\n[3F] Theorem 3: Exact Negative-Large-x Exclusion Ceilings M2_neg(x0) & M4_neg(x0) (mu^2=4 GeV^2):")
for x0 in [0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40]:
    m2_s = [float(np.sum(WQ[XG <= x0] * (XG[XG <= x0] ** 2) * gv[XG <= x0])) for gv in [G_SOFT, G_STD, G_HARD]]
    m4_s = [float(np.sum(WQ[XG <= x0] * (XG[XG <= x0] ** 4) * gv[XG <= x0])) for gv in [G_SOFT, G_STD, G_HARD]]
    print(f"  x0={x0:.2f} | M2_neg = [{m2_s[0]:.4f}, {m2_s[1]:.4f}, {m2_s[2]:.4f}] | M4_neg = [{m4_s[0]:.6f}, {m4_s[1]:.6f}, {m4_s[2]:.6f}]")

print("\n[3G] Exact Joint (Delta G, M2, M4) Convex LP Envelopes for Large-x Truncated Helicity Delta G_{[x0,1]} (g_std, mu^2=4 GeV^2):")
for sc_lbl, dg_v, m2_v, m4_v in [
    ("CLQCD pub (0.156) + HS MSbar_ratio (0.0141, 0.00162)", 0.156, 0.0141, 0.00162),
    ("BDSSV24   (0.240) + HS MSbar_ratio (0.0141, 0.00162)", 0.240, 0.0141, 0.00162),
]:
    print(f"  Scenario: {sc_lbl}")
    A2 = np.vstack([WQ, WQ * XG**2])
    A3 = np.vstack([WQ, WQ * XG**2, WQ * XG**4])
    b_pos = [(0.0, gi) for gi in G_STD]
    for x0 in [0.10, 0.20, 0.30, 0.50]:
        c = np.where(XG >= x0, WQ, 0.0)
        r2_lo = linprog(c, A_eq=A2, b_eq=[dg_v, m2_v], bounds=b_pos, method="highs")
        r2_hi = linprog(-c, A_eq=A2, b_eq=[dg_v, m2_v], bounds=b_pos, method="highs")
        r3_lo = linprog(c, A_eq=A3, b_eq=[dg_v, m2_v, m4_v], bounds=b_pos, method="highs")
        r3_hi = linprog(-c, A_eq=A3, b_eq=[dg_v, m2_v, m4_v], bounds=b_pos, method="highs")
        print(f"    x0={x0:.2f} | (DG,M2) non-neg: [{r2_lo.fun:.4f}, {-r2_hi.fun:.4f}] | (DG,M2,M4) non-neg: [{r3_lo.fun:.4f}, {-r3_hi.fun:.4f}]")
        assert r3_lo.fun >= r2_lo.fun - 1e-9 and (-r3_hi.fun) <= (-r2_hi.fun) + 1e-9

print("\n[3H] Quantitative 3-sigma / 5-sigma Future Physical-Point Continuum Lattice Precision Targets (mu^2=4 GeV^2):")
M2_ref, M4_ref = 0.0150, 0.00160
for x0 in [0.10, 0.15, 0.20, 0.25, 0.30]:
    m2_ceil = float(np.sum(WQ[XG <= x0] * (XG[XG <= x0] ** 2) * G_STD[XG <= x0]))
    m4_ceil = float(np.sum(WQ[XG <= x0] * (XG[XG <= x0] ** 4) * G_STD[XG <= x0]))
    sig_m2_3 = (M2_ref - m2_ceil) / 3.0 if M2_ref > m2_ceil else np.nan
    sig_m4_3 = (M4_ref - m4_ceil) / 3.0 if M4_ref > m4_ceil else np.nan
    sig_m4_5 = (M4_ref - m4_ceil) / 5.0 if M4_ref > m4_ceil else np.nan
    s2_str = f"<= {sig_m2_3:.4f}" if not np.isnan(sig_m2_3) else "impossible (M2_ref <= ceil)"
    s4_3_str = f"<= {sig_m4_3:.5f}" if not np.isnan(sig_m4_3) else "impossible (M4_ref <= ceil)"
    s4_5_str = f"<= {sig_m4_5:.5f}" if not np.isnan(sig_m4_5) else "impossible"
    print(f"  Exclude Dg<=0 on [{x0:.2f},1] | via M2 (3sig): {s2_str:27s} | via M4 (3sig): {s4_3_str:14s} | via M4 (5sig): {s4_5_str}")

elapsed = time.perf_counter() - T0
print(f"\nALL ASSERTIONS PASSED. Runtime: {elapsed:.2f} s.")
