#!/usr/bin/env python3
"""
Self-Contained Pure-NumPy/SciPy Verification Suite for Physics Commons PC-001864 (PC-1864):
  "Does the event-free elastic strain interval survive in very large glasses?"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network, no external files).

Four independent verification suites:
  Suite 1: Exact Analytical Propositions:
           - Proposition 1: Directional Quartic-Fold 4-Regime Stability Window Theorem (<1e-14),
             treating BOTH signs of tau*kappa and BOTH loading directions (gamma > 0 and gamma < 0),
             explicitly verifying the reflection symmetry (q -> -q flips both tau and kappa, leaving
             tau*kappa invariant), the reviewer's counterexample (tau=-1.5, omega=chi=kappa=1: zero
             jump for gamma >= 0 with U''(q) = 1 + 1.5q + q^2/2 >= 1, vs. reversible hysteron jump at
             gamma_1 = -5/12 and snap-back at -1/3 under gamma < 0), and all 4 regimes/sign combinations.
           - Proposition 2: Sign-Safe Cauchy-Interlacing Local-Instability Upper Bound
             (including explicit counterexample test H = -(I - J/4), sharp positive test
             H = +(I - J/4), and 2,550 random symmetric zero-translation matrices across
             d=1,2,3 and positive/indefinite/negative spectra).
           - Proposition 3: Two-Population Intensive-Hazard Crossover Law exact identity
             N* = c1^(-q2/(q2-q1)) * c2^(q1/(q2-q1)) and asymptotic limits.
  Suite 2: From-Scratch Pure-NumPy/SciPy Atomistic Engine Verification (2D & 3D exact analytical
           potential/force/stress/Hessian/Xi/G_Born/G vs central finite differences) + Fully Logged
           Live Swap-MC Equilibration Diagnostic (exact sweep counts, acceptance rates, e_IS(t),
           COM-subtracted MSD, F_s(k*, t), and hexatic C_psi6(t)) + Live Quench -> AQS -> Unloading
           at both dynamically decorrelated T_bath=1.00 and partially relaxed deep-annealed T_bath=0.08.
  Suite 3: Machine-Precision Live Certification of 4 Embedded N=128 Mechanical-Equilibrium Glass
           Configurations (nominal T_p=1.00, 0.08, 0.06 ultra-localized cage, 0.06 collective QLM):
           independent force/Hessian equilibrium, AQS fold, pre-event unloading return, sign-safe
           Cauchy interlacing, and post-event reversible-hysteron return verification.
  Suite 4: Complete, Unfiltered Statistical Reproduction of Every Table & Bound in SOLUTION.md
           directly from the embedded 10,710-sample raw measurement archive (9,630 2D + 1,080 3D
           swap-MC-annealed polydisperse soft-sphere AQS samples indexed by nominal bath parameter T_p
           and directly verified inherent-structure energy e_IS; note: original campaign generation
           scripts and swap-MC equilibration logs are unarchived, so thermal equilibration at T_p is
           NOT claimed for the archive):
           - Table 1: All 29 2D ensembles (means, e_IS, beta_eff, unloading & hysteron fractions,
             plus cross-N e_IS consistency spans).
           - Table 2: Complete 42-row (30 2D + 12 3D) N-homogeneity LRT audit (unilateral + and
             bilateral +-; 2D T_p=1.00 bilateral excludes N=4096 which has + shear only), plus
             explicit listing of all rows with p < 0.10 and sparse-count parametric bootstrap.
           - Table 3: Complete 2D & 3D censored Weibull MLEs (theta, beta, model-free g_min,
             profile-likelihood g0_95, 2dLL) across cutoffs and shear modes, plus per-N pooling
             diagnostic showing why theta is not uniquely determined by these finite-size data.
           - Table 4: Annealing-depth depletion of h(gamma_0) and QLM A_g ordered directly by
             measured e_IS, plus the descriptive empirical nominal-T_p exponential parameterization
             (explicitly NOT claimed as a certified equilibrium Boltzmann activation energy).
           - Table 5: Proposition 3 two-population MLEs with Fisher SEs, 2dLL tests against q1=5/4
             and q1=5/3, exact N* scaling exponents, c2 variation, and fixed-(q1,q2) checks.
           - Table 6: 3D ensemble summary, cross-N e_IS consistency, and mean-decay slopes.
"""
import io
import os
import lzma
import math
import time
import base64

# Prevent OpenBLAS/OMP thread-pool contention on small (N<=128) Hessian solves/eigensolves
for _blas_var in (
    "OPENBLAS_NUM_THREADS",
    "OMP_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_blas_var, "1")

import numpy as np
from scipy.stats import chi2
from scipy.optimize import minimize, brentq
from scipy.integrate import quad

# ================================================================================================
# Canonical Polydisperse Non-Additive r^-12 Glass Potential Constants
# (Ninarello-Berthier-Coslovich PRX 7, 021039 (2017); Berthier et al. Nat. Comm. 10, 1508 (2019))
# Note: 2D simulations here use rho = 1.00 (L = sqrt(N)), whereas Berthier et al. (2019) used
# rho = 1.01; 3D simulations use rho = 1.00 (L = N^(1/3)), matching Ninarello et al. (2017).
# ================================================================================================
XC = 1.25
C0 = -28.0 / (XC ** 12)
C2 = 48.0 / (XC ** 14)
C4 = -21.0 / (XC ** 16)
EPS_NA = 0.2
SIGMA_MIN = 0.725
SIGMA_MAX = 0.725 / 0.45


def load_archive():
    raw = lzma.decompress(base64.b85decode(_ARCHIVE_B85.replace("\n", "")))
    return np.load(io.BytesIO(raw))


# ================================================================================================
# Pure-NumPy/SciPy 2D & 3D Atomistic Glass Engine
# ================================================================================================
def draw_diameters_quantiles(N, rng=None):
    u = (np.arange(N, dtype=np.float64) + 0.5) / N
    i2min = 1.0 / (SIGMA_MIN ** 2)
    i2max = 1.0 / (SIGMA_MAX ** 2)
    sig = 1.0 / np.sqrt(i2min - u * (i2min - i2max))
    if rng is not None:
        rng.shuffle(sig)
    return sig


def pair_sig_matrix(sig):
    s_sum = sig[:, None] + sig[None, :]
    s_dif = np.abs(sig[:, None] - sig[None, :])
    return 0.5 * s_sum * (1.0 - EPS_NA * s_dif)


def wrap_2d(pos, L, gamma):
    p = pos.copy()
    ny = np.floor(p[:, 1] / L)
    p[:, 1] -= ny * L
    p[:, 0] -= ny * gamma * L
    p[:, 0] -= np.floor(p[:, 0] / L) * L
    return p


def energy_forces_stress_2d(pos, sig_mat, L, gamma):
    N = pos.shape[0]
    dy = pos[:, None, 1] - pos[None, :, 1]
    ny = np.round(dy / L)
    dy -= ny * L
    dx = pos[:, None, 0] - pos[None, :, 0] - ny * gamma * L
    dx -= L * np.round(dx / L)
    r2 = dx * dx + dy * dy
    rcut2 = (XC * sig_mat) ** 2
    mask = (r2 < rcut2) & (r2 > 0.0)
    iu, ju = np.where(np.triu(mask, 1))
    if len(iu) == 0:
        return 0.0, np.zeros_like(pos), 0.0
    dxp = dx[iu, ju]
    dyp = dy[iu, ju]
    r2p = r2[iu, ju]
    sp = sig_mat[iu, ju]
    inv_s2 = 1.0 / (sp * sp)
    x2 = r2p * inv_s2
    inv_x2 = 1.0 / x2
    inv_x6 = inv_x2 * inv_x2 * inv_x2
    inv_x12 = inv_x6 * inv_x6
    v = inv_x12 + C0 + C2 * x2 + C4 * x2 * x2
    U = float(np.sum(v))
    fac = (12.0 * inv_x12 * inv_x2 - 2.0 * C2 - 4.0 * C4 * x2) * inv_s2
    fx = fac * dxp
    fy = fac * dyp
    F = np.zeros((N, 2), dtype=np.float64)
    np.add.at(F[:, 0], iu, fx)
    np.add.at(F[:, 0], ju, -fx)
    np.add.at(F[:, 1], iu, fy)
    np.add.at(F[:, 1], ju, -fy)
    sxy = float(-np.sum(fac * dxp * dyp) / (L * L))
    return U, F, sxy


def hessian_xi_gborn_2d(pos, sig_mat, L, gamma):
    N = pos.shape[0]
    dy = pos[:, None, 1] - pos[None, :, 1]
    ny = np.round(dy / L)
    dy -= ny * L
    dx = pos[:, None, 0] - pos[None, :, 0] - ny * gamma * L
    dx -= L * np.round(dx / L)
    r2 = dx * dx + dy * dy
    rcut2 = (XC * sig_mat) ** 2
    iu, ju = np.where(np.triu((r2 < rcut2) & (r2 > 0.0), 1))

    H = np.zeros((2 * N, 2 * N), dtype=np.float64)
    Xi = np.zeros(2 * N, dtype=np.float64)
    if len(iu) == 0:
        return H, Xi, 0.0

    dxp = dx[iu, ju]
    dyp = dy[iu, ju]
    r2p = r2[iu, ju]
    sp = sig_mat[iu, ju]
    inv_s2 = 1.0 / (sp * sp)
    x2 = r2p * inv_s2
    inv_x2 = 1.0 / x2
    inv_x6 = inv_x2 * inv_x2 * inv_x2
    inv_x12 = inv_x6 * inv_x6

    k_par = (156.0 * inv_x12 * inv_x2 + 2.0 * C2 + 12.0 * C4 * x2) * inv_s2
    k_perp = (-12.0 * inv_x12 * inv_x2 + 2.0 * C2 + 4.0 * C4 * x2) * inv_s2
    dk = k_par - k_perp
    inv_r2 = 1.0 / r2p
    nx2 = dxp * dxp * inv_r2
    nxy = dxp * dyp * inv_r2
    ny2 = dyp * dyp * inv_r2

    hxx = dk * nx2 + k_perp
    hxy = dk * nxy
    hyy = dk * ny2 + k_perp

    i0, i1 = 2 * iu, 2 * iu + 1
    j0, j1 = 2 * ju, 2 * ju + 1
    np.add.at(H, (i0, i0), hxx); np.add.at(H, (i0, i1), hxy)
    np.add.at(H, (i1, i0), hxy); np.add.at(H, (i1, i1), hyy)
    np.add.at(H, (j0, j0), hxx); np.add.at(H, (j0, j1), hxy)
    np.add.at(H, (j1, j0), hxy); np.add.at(H, (j1, j1), hyy)
    np.add.at(H, (i0, j0), -hxx); np.add.at(H, (i0, j1), -hxy)
    np.add.at(H, (i1, j0), -hxy); np.add.at(H, (i1, j1), -hyy)
    np.add.at(H, (j0, i0), -hxx); np.add.at(H, (j0, i1), -hxy)
    np.add.at(H, (j1, i0), -hxy); np.add.at(H, (j1, i1), -hyy)

    xix = -(dk * nx2 * dyp + k_perp * dyp)
    xiy = -(dk * nxy * dyp)
    np.add.at(Xi, i0, xix); np.add.at(Xi, j0, -xix)
    np.add.at(Xi, i1, xiy); np.add.at(Xi, j1, -xiy)

    G_born = float(np.sum(dk * nx2 * dyp * dyp + k_perp * dyp * dyp) / (L * L))
    return H, Xi, G_born


def energy_forces_stress_3d(pos, sig_mat, L, gamma):
    N = pos.shape[0]
    dy = pos[:, None, 1] - pos[None, :, 1]
    ny = np.round(dy / L)
    dy -= ny * L
    dx = pos[:, None, 0] - pos[None, :, 0] - ny * gamma * L
    dx -= L * np.round(dx / L)
    dz = pos[:, None, 2] - pos[None, :, 2]
    dz -= L * np.round(dz / L)
    r2 = dx * dx + dy * dy + dz * dz
    rcut2 = (XC * sig_mat) ** 2
    iu, ju = np.where(np.triu((r2 < rcut2) & (r2 > 0.0), 1))
    if len(iu) == 0:
        return 0.0, np.zeros_like(pos), 0.0
    dxp, dyp, dzp, r2p = dx[iu, ju], dy[iu, ju], dz[iu, ju], r2[iu, ju]
    inv_s2 = 1.0 / (sig_mat[iu, ju] ** 2)
    x2 = r2p * inv_s2
    inv_x2 = 1.0 / x2
    inv_x12 = (inv_x2 ** 3) ** 2
    U = float(np.sum(inv_x12 + C0 + C2 * x2 + C4 * x2 * x2))
    fac = (12.0 * inv_x12 * inv_x2 - 2.0 * C2 - 4.0 * C4 * x2) * inv_s2
    F = np.zeros((N, 3), dtype=np.float64)
    for c, dp in enumerate((dxp, dyp, dzp)):
        fc = fac * dp
        np.add.at(F[:, c], iu, fc)
        np.add.at(F[:, c], ju, -fc)
    sxy = float(-np.sum(fac * dxp * dyp) / (L ** 3))
    return U, F, sxy


def lowest_nontrivial_mode_2d(H, N):
    H_reg = H.copy()
    tx = np.zeros(2 * N); tx[0::2] = 1.0 / math.sqrt(N)
    ty = np.zeros(2 * N); ty[1::2] = 1.0 / math.sqrt(N)
    shift = max(100.0, float(np.max(np.diag(H))) * 2.0)
    H_reg += shift * (np.outer(tx, tx) + np.outer(ty, ty))
    evals, evecs = np.linalg.eigh(H_reg)
    return float(evals[0]), evecs[:, 0]


def shear_modulus_2d(H, Xi, G_born, L, N):
    tx = np.zeros(2 * N); tx[0::2] = 1.0 / math.sqrt(N)
    ty = np.zeros(2 * N); ty[1::2] = 1.0 / math.sqrt(N)
    H_reg = H + 10.0 * (np.outer(tx, tx) + np.outer(ty, ty))
    v_na = np.linalg.solve(H_reg, Xi)
    v_na -= np.dot(v_na, tx) * tx + np.dot(v_na, ty) * ty
    return float(G_born - np.dot(Xi, v_na) / (L * L)), v_na


def minimize_2d(pos, sig_mat, L, gamma, f_tol=1e-11, maxiter=1500):
    N = pos.shape[0]
    def fun_jac(x):
        p = x.reshape(N, 2)
        U, F, _ = energy_forces_stress_2d(p, sig_mat, L, gamma)
        return U, -F.ravel()
    res = minimize(fun_jac, pos.ravel(), method="L-BFGS-B", jac=True,
                   options={"gtol": max(1e-12, f_tol * 0.1), "ftol": 0.0, "maxiter": maxiter, "maxcor": 20})
    p = wrap_2d(res.x.reshape(N, 2), L, gamma)
    U, F, sxy = energy_forces_stress_2d(p, sig_mat, L, gamma)
    fmax = float(np.max(np.abs(F)))
    if fmax > f_tol:
        tx = np.zeros(2 * N); tx[0::2] = 1.0 / math.sqrt(N)
        ty = np.zeros(2 * N); ty[1::2] = 1.0 / math.sqrt(N)
        P_tr = 10.0 * (np.outer(tx, tx) + np.outer(ty, ty))
        for _ in range(12):
            if fmax <= f_tol:
                break
            H, _, _ = hessian_xi_gborn_2d(p, sig_mat, L, gamma)
            lam0, _ = lowest_nontrivial_mode_2d(H, N)
            if lam0 <= 1e-8:
                break
            dr = np.linalg.solve(H + P_tr, F.ravel())
            dr -= np.dot(dr, tx) * tx + np.dot(dr, ty) * ty
            step = float(np.max(np.abs(dr)))
            if step > 0.02:
                dr *= 0.02 / step
            p_new = wrap_2d(p + dr.reshape(N, 2), L, gamma)
            U_new, F_new, sxy_new = energy_forces_stress_2d(p_new, sig_mat, L, gamma)
            if U_new <= U + 1e-13:
                p, U, F, sxy = p_new, U_new, F_new, sxy_new
                fmax = float(np.max(np.abs(F)))
            else:
                break
    return p, U, sxy, fmax


def disp_com_max_2d(p1, p0, L, gamma):
    dy = p1[:, 1] - p0[:, 1]
    ny = np.round(dy / L)
    dy -= ny * L
    dx = p1[:, 0] - p0[:, 0] - ny * gamma * L
    dx -= L * np.round(dx / L)
    dx -= np.mean(dx)
    dy -= np.mean(dy)
    return float(np.max(np.sqrt(dx * dx + dy * dy)))


def track_first_plastic_2d(p0, sig_mat, L, gamma_max=0.12, dg_init=1e-4, dg_max=1.5e-3, tol_gamma=2e-6):
    N = p0.shape[0]
    p_cur = wrap_2d(p0, L, 0.0)
    U_cur, _, s_cur = energy_forces_stress_2d(p_cur, sig_mat, L, 0.0)
    g_cur = 0.0
    dg = dg_init

    while g_cur < gamma_max:
        dg_use = min(dg, gamma_max - g_cur)
        g_try = g_cur + dg_use
        p_aff = p_cur.copy()
        p_aff[:, 0] += dg_use * p_aff[:, 1]
        p_aff = wrap_2d(p_aff, L, g_try)
        p_new, U_new, s_new, _ = minimize_2d(p_aff, sig_mat, L, g_try, f_tol=1e-10)
        R_U = (U_new - U_cur) - 0.5 * (L * L) * (s_cur + s_new) * dg_use
        drm = disp_com_max_2d(p_new, p_aff, L, g_try)
        triggered = (R_U < -max(1e-6, 2e-3 * (L * L) * dg_use * dg_use)) or (drm > max(0.05, 50.0 * dg_use))
        if not triggered:
            p_cur, U_cur, s_cur, g_cur = p_new, U_new, s_new, g_try
            dg = min(dg_max, dg * 1.35)
            continue

        g_lo, p_lo, U_lo, s_lo = g_cur, p_cur.copy(), U_cur, s_cur
        g_hi, p_hi, U_hi, s_hi = g_try, p_new.copy(), U_new, s_new
        for _ in range(30):
            if g_hi - g_lo <= tol_gamma:
                break
            g_mid = 0.5 * (g_lo + g_hi)
            dg_m = g_mid - g_lo
            p_aff_m = p_lo.copy()
            p_aff_m[:, 0] += dg_m * p_aff_m[:, 1]
            p_aff_m = wrap_2d(p_aff_m, L, g_mid)
            p_mid, U_mid, s_mid, _ = minimize_2d(p_aff_m, sig_mat, L, g_mid, f_tol=1e-10)
            R_Um = (U_mid - U_lo) - 0.5 * (L * L) * (s_lo + s_mid) * dg_m
            drm_m = disp_com_max_2d(p_mid, p_aff_m, L, g_mid)
            if (R_Um < -max(5e-7, 2e-3 * (L * L) * dg_m * dg_m)) or (drm_m > max(0.03, 50.0 * dg_m)):
                g_hi, p_hi, U_hi, s_hi = g_mid, p_mid, U_mid, s_mid
            else:
                g_lo, p_lo, U_lo, s_lo = g_mid, p_mid, U_mid, s_mid

        dg_fin = g_hi - g_lo
        p_lo_aff = p_lo.copy()
        p_lo_aff[:, 0] += dg_fin * p_lo_aff[:, 1]
        p_lo_aff = wrap_2d(p_lo_aff, L, g_hi)
        U_drop = float(U_lo + 0.5 * (L * L) * (s_lo + s_hi) * dg_fin - U_hi)
        drm_fin = disp_com_max_2d(p_hi, p_lo_aff, L, g_hi)
        if U_drop < 5e-7 and drm_fin < 0.02:
            p_cur, U_cur, s_cur, g_cur = p_hi, U_hi, s_hi, g_hi
            dg = max(dg_init, 0.5 * dg_use)
            continue

        H_pre, _, _ = hessian_xi_gborn_2d(p_lo, sig_mat, L, g_lo)
        lam_pre, e_pre = lowest_nontrivial_mode_2d(H_pre, N)
        norms2 = e_pre[0::2] ** 2 + e_pre[1::2] ** 2
        n_part_pre = float(1.0 / np.sum(norms2 ** 2))
        return {
            "found": True, "gamma_1": 0.5 * (g_lo + g_hi), "g_lo": g_lo, "g_hi": g_hi,
            "p_lo": p_lo, "p_hi": p_hi, "U_drop": U_drop,
            "lam_pre": lam_pre, "e_pre": e_pre, "H_pre": H_pre, "n_part_pre": n_part_pre,
        }

    return {"found": False}


def unload_to_zero_2d(p_start, g_start, p_ref0, sig_mat, L, max_dg=2e-3):
    n_steps = max(4, int(math.ceil(g_start / max_dg)))
    p = p_start.copy()
    for k in range(n_steps - 1, -1, -1):
        g_next = g_start * (k / n_steps)
        dg = g_next - g_start * ((k + 1) / n_steps)
        p[:, 0] += dg * p[:, 1]
        p = wrap_2d(p, L, g_next)
        p, _, _, _ = minimize_2d(p, sig_mat, L, g_next, f_tol=1e-10)
    return disp_com_max_2d(p, p_ref0, L, 0.0)


def bond_orient_psi6_2d(pos, sig, L, r_factor=1.35):
    """Per-particle hexatic bond-orientational order parameter psi_6,i for neighbors r_ij < r_factor * sigma_ij."""
    N = len(sig)
    smat = pair_sig_matrix(sig)
    dx = pos[None, :, 0] - pos[:, None, 0]
    dy = pos[None, :, 1] - pos[:, None, 1]
    dx -= L * np.round(dx / L)
    dy -= L * np.round(dy / L)
    r2 = dx * dx + dy * dy
    nb = (r2 > 0.0) & (r2 < (r_factor * smat) ** 2)
    theta = np.arctan2(dy, dx)
    exp6 = np.where(nb, np.exp(6j * theta), 0.0j)
    cnt = np.sum(nb, axis=1)
    psi6 = np.where(cnt > 0, np.sum(exp6, axis=1) / np.maximum(cnt, 1), 0.0j)
    return psi6


def smc_pure_numpy_2d_logged(pos, sig, L, T, n_sweeps, dr, rng, p_swap=0.20):
    """Pure-NumPy 2D Swap MC returning updated (pos, sig), exact unwrapped displacements, and acceptance stats."""
    N = len(sig)
    beta = 1.0 / T
    p = pos.copy()
    s = sig.copy()
    unw = np.zeros((N, 2), dtype=np.float64)
    tr_att = tr_acc = sw_att = sw_acc = 0

    def e_single(i, xi, yi, si, skip_j=-1):
        dx = xi - p[:, 0]; dx -= L * np.round(dx / L)
        dy = yi - p[:, 1]; dy -= L * np.round(dy / L)
        r2 = dx * dx + dy * dy
        sij = 0.5 * (si + s) * (1.0 - EPS_NA * np.abs(si - s))
        m = (r2 < (XC * sij) ** 2)
        m[i] = False
        if skip_j >= 0:
            m[skip_j] = False
        if not np.any(m):
            return 0.0
        x2 = r2[m] / (sij[m] ** 2)
        ix6 = (1.0 / x2) ** 3
        return float(np.sum(ix6 * ix6 + C0 + C2 * x2 + C4 * x2 * x2))

    for _ in range(n_sweeps * N):
        if rng.random() < p_swap:
            sw_att += 1
            i = int(rng.integers(0, N))
            j = int(rng.integers(0, N - 1))
            if j >= i:
                j += 1
            if abs(s[i] - s[j]) < 1e-12:
                continue
            E_old = e_single(i, p[i, 0], p[i, 1], s[i], j) + e_single(j, p[j, 0], p[j, 1], s[j], i)
            E_new = e_single(i, p[i, 0], p[i, 1], s[j], j) + e_single(j, p[j, 0], p[j, 1], s[i], i)
            dE = E_new - E_old
            if dE <= 0.0 or rng.random() < math.exp(-beta * dE):
                s[i], s[j] = s[j], s[i]
                sw_acc += 1
        else:
            tr_att += 1
            i = int(rng.integers(0, N))
            ox, oy = p[i, 0], p[i, 1]
            dx_m = (rng.random() - 0.5) * 2.0 * dr
            dy_m = (rng.random() - 0.5) * 2.0 * dr
            nx = (ox + dx_m) % L
            ny = (oy + dy_m) % L
            dE = e_single(i, nx, ny, s[i]) - e_single(i, ox, oy, s[i])
            if dE <= 0.0 or rng.random() < math.exp(-beta * dE):
                p[i, 0], p[i, 1] = nx, ny
                unw[i, 0] += dx_m
                unw[i, 1] += dy_m
                tr_acc += 1

    stats = {
        "n_sweeps": n_sweeps,
        "acc_tr": tr_acc / max(1, tr_att),
        "acc_sw": sw_acc / max(1, sw_att),
    }
    return p, s, unw, stats


# ================================================================================================
# Exact Statistical Estimators (Profile-Likelihood CIs, LRT N-Homogeneity, Censored Weibull MLE)
# ================================================================================================
def test_N_homogeneity(datasets_by_N, g):
    Ns, ks, Ms = [], [], []
    for N, g1 in sorted(datasets_by_N.items()):
        Ns.append(float(N))
        ks.append(float(np.sum(g1 <= g)))
        Ms.append(float(len(g1)))
    Ns, ks, Ms = np.array(Ns), np.array(ks), np.array(Ms)
    if np.sum(ks) == 0.0:
        h_hi = -math.log(0.05) / float(np.sum(Ns * Ms))
        return 0.0, 0.0, h_hi, 0.0, max(1, len(Ns) - 1), 1.0

    def neg_ll_h(lh):
        h = math.exp(float(lh[0]))
        p = np.clip(-np.expm1(-Ns * h), 1e-300, 1.0 - 1e-16)
        return -float(np.sum(ks * np.log(p) + (Ms - ks) * np.log(1.0 - p)))

    h_init = max(1e-10, float(np.sum(ks)) / float(np.sum(Ns * Ms)))
    res = minimize(neg_ll_h, [math.log(h_init)], method="Nelder-Mead", options={"xatol": 1e-10})
    h_hat = math.exp(float(res.x[0]))
    ll_0 = -float(res.fun)
    ll_1 = 0.0
    for k, M in zip(ks, Ms):
        if k > 0:
            ll_1 += k * math.log(k / M)
        if k < M:
            ll_1 += (M - k) * math.log(1.0 - k / M)
    G_stat = max(0.0, 2.0 * (ll_1 - ll_0))
    df = max(1, len(Ns) - 1)
    p_val = float(1.0 - chi2.cdf(G_stat, df))

    target = ll_0 - 0.5 * 3.841458820694124
    lh0 = math.log(h_hat)
    lo, hi = lh0 - 6.0, lh0
    if -neg_ll_h([lo]) < target:
        for _ in range(55):
            mid = 0.5 * (lo + hi)
            if -neg_ll_h([mid]) >= target:
                hi = mid
            else:
                lo = mid
        h_lo = math.exp(0.5 * (lo + hi))
    else:
        h_lo = 0.0
    lo, hi = lh0, lh0 + 6.0
    for _ in range(55):
        mid = 0.5 * (lo + hi)
        if -neg_ll_h([mid]) >= target:
            lo = mid
        else:
            hi = mid
    h_hi = math.exp(0.5 * (lo + hi))
    return h_hat, h_lo, h_hi, G_stat, df, p_val


def parametric_bootstrap_lrt(datasets_by_N, g, B=10000, seed=1864):
    """Fast vectorized parametric bootstrap p-value for sparse N-homogeneity LRT."""
    Ns = np.array([float(N) for N in sorted(datasets_by_N)], dtype=np.float64)
    Ms = np.array([len(datasets_by_N[int(N)]) for N in Ns], dtype=np.int64)
    h_hat, _, _, G_obs, _, _ = test_N_homogeneity(datasets_by_N, g)
    if h_hat <= 0.0:
        return 1.0
    rng = np.random.default_rng(seed)
    p_null = -np.expm1(-Ns * h_hat)
    ks_sim = rng.binomial(Ms[None, :], p_null[None, :], size=(B, len(Ns))).astype(np.float64)
    tot_k = np.sum(ks_sim, axis=1)
    nonzero = tot_k > 0
    G_sim = np.zeros(B, dtype=np.float64)
    if np.any(nonzero):
        ks_nz = ks_sim[nonzero]
        Ms_f = Ms[None, :].astype(np.float64)
        Ns_r = Ns[None, :]
        h = np.maximum(1e-12, np.sum(ks_nz, axis=1, keepdims=True) / np.sum(Ns_r * Ms_f, axis=1, keepdims=True))
        for _ in range(15):
            x = Ns_r * h
            ex = np.exp(-x)
            p = np.clip(-np.expm1(-x), 1e-300, 1.0 - 1e-16)
            grad = np.sum(Ns_r * (ks_nz / p - Ms_f), axis=1, keepdims=True)
            hess = -np.sum(ks_nz * (Ns_r ** 2) * ex / (p ** 2), axis=1, keepdims=True)
            step = grad / np.minimum(hess, -1e-30)
            h_new = np.maximum(1e-14, h - step)
            h = np.where(np.abs(step) > 0.5 * h, np.maximum(1e-14, h * np.exp(-np.clip(step / h, -1.0, 1.0))), h_new)
        p0 = np.clip(-np.expm1(-Ns_r * h), 1e-300, 1.0 - 1e-16)
        ll0 = np.sum(ks_nz * np.log(p0) + (Ms_f - ks_nz) * np.log(1.0 - p0), axis=1)
        phat = ks_nz / Ms_f
        t1 = np.where(ks_nz > 0, ks_nz * np.log(np.maximum(phat, 1e-300)), 0.0)
        t2 = np.where(ks_nz < Ms_f, (Ms_f - ks_nz) * np.log(np.maximum(1.0 - phat, 1e-300)), 0.0)
        ll1 = np.sum(t1 + t2, axis=1)
        G_sim[nonzero] = np.maximum(0.0, 2.0 * (ll1 - ll0))
    return float(np.mean(G_sim >= G_obs - 1e-12))


def mle_weibull_censored(g1_list, N_list, gamma_cut):
    g_arr = np.concatenate(g1_list)
    N_arr = np.concatenate([np.full(len(g), float(N)) for g, N in zip(g1_list, N_list)])
    obs = (g_arr <= gamma_cut) & (g_arr > 0.0) & np.isfinite(g_arr)
    K = int(np.sum(obs))
    if K < 8:
        return None
    g_obs = g_arr[obs]
    g_cens = np.minimum(np.where(np.isfinite(g_arr), g_arr, gamma_cut), gamma_cut)
    sum_log_g = float(np.sum(np.log(g_obs)))
    const_N = float(np.sum(np.log(N_arr[obs])))

    def neg_ll_q(qv):
        q = float(qv[0])
        if q <= 0.1 or q > 15.0:
            return 1e30
        den = float(np.sum(N_arr * (g_cens ** q)))
        c_h = K / den
        return -(K * math.log(c_h * q) + (q - 1.0) * sum_log_g - K)

    res = minimize(neg_ll_q, [1.5], method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-11})
    q_hat = float(res.x[0])
    S0 = float(np.sum(N_arr * (g_cens ** q_hat)))
    c_hat = K / S0
    ll_0 = -float(res.fun) + const_N
    S1 = float(np.sum(N_arr * (g_cens ** q_hat) * np.log(g_cens)))
    S2 = float(np.sum(N_arr * (g_cens ** q_hat) * (np.log(g_cens) ** 2)))
    I_cc, I_cq, I_qq = c_hat * S0, c_hat * S1, K / (q_hat * q_hat) + c_hat * S2
    det = I_cc * I_qq - I_cq * I_cq
    se_q = math.sqrt(I_cc / det)

    g_min = float(np.min(g_obs))
    def neg_ll_gap(params):
        q, g0 = float(params[0]), float(params[1])
        if q <= 0.1 or q > 15.0 or g0 < 0.0 or g0 >= g_min * 0.9999:
            return 1e30
        gc = np.maximum(0.0, g_cens - g0)
        den = float(np.sum(N_arr * (gc ** q)))
        if den <= 0.0:
            return 1e30
        c_h = K / den
        return -(K * math.log(c_h * q) + (q - 1.0) * float(np.sum(np.log(g_obs - g0))) - K)

    best_gap = (ll_0, q_hat, 0.0)
    for frac in (0.1, 0.5, 0.85):
        rg = minimize(neg_ll_gap, [q_hat, frac * g_min], method="Nelder-Mead", options={"xatol": 1e-8})
        ll_g = -float(rg.fun) + const_N
        if ll_g > best_gap[0]:
            best_gap = (ll_g, float(rg.x[0]), float(rg.x[1]))

    ll_max = max(ll_0, best_gap[0])
    g0_95 = g_min
    for frac in np.linspace(0.0, 0.999, 100):
        g0_t = frac * g_min
        r1 = minimize(lambda qv: neg_ll_gap([qv[0], g0_t]), [q_hat], method="Nelder-Mead")
        if 2.0 * (ll_max - (-float(r1.fun) + const_N)) <= 3.841458820694124:
            g0_95 = g0_t

    return {
        "K": K, "q": q_hat, "theta": q_hat - 1.0, "se_theta": se_q,
        "beta": 1.0 / q_hat, "se_beta": se_q / (q_hat * q_hat),
        "c": c_hat, "g_min": g_min, "g0_95": g0_95,
        "two_dLL": max(0.0, 2.0 * (best_gap[0] - ll_0)),
    }


def prop2_sign_safe_bound(lam_SS_min, S_size, N):
    """Exact sign-safe Proposition 2 item 2 upper bound:
       lam_min^perp(H) <= max(lam_min(H_SS), lam_min(H_SS) / (1 - |S|/N))."""
    denom = 1.0 - float(S_size) / float(N)
    assert denom > 0.0, "Proposition 2 item 2 requires |S| < N"
    return lam_SS_min / denom if lam_SS_min >= 0.0 else lam_SS_min


# ================================================================================================
# SUITE 1: Exact Analytical Propositions (Propositions 1, 2, and 3)
# ================================================================================================
def run_suite_1():
    print("=" * 100)
    print("SUITE 1: EXACT ANALYTICAL PROPOSITIONS (PROPOSITIONS 1, 2, AND 3)")
    print("=" * 100)

    # --- Proposition 1: Directional Quartic-Fold 4-Regime Stability Window Theorem ---
    def U_raw(q, om, chi, tau, kap, gam):
        return 0.5 * om * om * q * q - (tau / 6.0) * (q ** 3) + (chi / 24.0) * (q ** 4) - kap * gam * q

    def dU_raw(q, om, chi, tau, kap, gam):
        return om * om * q - 0.5 * tau * q * q + (chi / 6.0) * (q ** 3) - kap * gam

    def d2U_raw(q, om, chi, tau):
        return om * om - tau * q + 0.5 * chi * q * q

    def g_plus(a):
        uc = a - math.sqrt(a * a - 2.0)
        return (uc * uc / 6.0) * (3.0 * a - 2.0 * uc)

    def g_minus(a):
        uc = a + math.sqrt(a * a - 2.0)
        return (uc * uc / 6.0) * (3.0 * a - 2.0 * uc)

    def dE_asym(a):
        umin = 0.5 * (3.0 * a + math.sqrt(9.0 * a * a - 24.0))
        val1 = -(umin * umin / 24.0) * (umin * umin - 4.0 * a * umin + 12.0)
        val2 = (umin * umin / 24.0) * (a * umin - 6.0)
        assert abs(val1 - val2) < 1e-12 * max(1.0, abs(val1))
        return val2

    # 1a. Verify gauge reflection symmetry q -> -q flips BOTH tau and kappa (leaving tau*kappa invariant)
    #     and verify exact dimensionless reduction for all 4 sign combinations of (tau, kappa) and both gamma signs.
    rng_p1 = np.random.default_rng(186401)
    for _ in range(40):
        om = float(rng_p1.uniform(0.5, 2.5))
        chi = float(rng_p1.uniform(0.4, 3.0))
        tau_abs = float(rng_p1.uniform(0.2, 4.0))
        kap_abs = float(rng_p1.uniform(0.3, 2.0))
        q_val = float(rng_p1.uniform(-3.0, 3.0))
        for s_tau in (+1.0, -1.0):
            for s_kap in (+1.0, -1.0):
                tau, kap = s_tau * tau_abs, s_kap * kap_abs
                for gam in (-0.8, 0.0, +0.8):
                    # Reflection q -> -q maps (tau, kappa) -> (-tau, -kappa), preserving tau*kappa
                    assert abs(U_raw(-q_val, om, chi, tau, kap, gam) - U_raw(q_val, om, chi, -tau, -kap, gam)) < 1e-13
                    # Exact reduction with u = sgn(tau) * (sqrt(chi)/om) * q and g = sgn(tau) * (sqrt(chi)/om^3) * kap * gam
                    u = s_tau * (math.sqrt(chi) / om) * q_val
                    a = tau_abs / (math.sqrt(chi) * om)
                    g = s_tau * (math.sqrt(chi) / (om ** 3)) * kap * gam
                    assert abs(g - math.copysign(1.0, tau * kap) * (math.sqrt(chi) / (om ** 3)) * kap_abs * gam) < 1e-14
                    U_tilde = 0.5 * u * u - (a / 6.0) * (u ** 3) + (1.0 / 24.0) * (u ** 4) - g * u
                    assert abs(U_raw(q_val, om, chi, tau, kap, gam) - ((om ** 4) / chi) * U_tilde) < 1e-12

    # 1b. Explicit verification of Reviewer Request 2 counterexample:
    #     tau = -1.5, omega = chi = kappa = 1 (a = 1.5 in (sqrt(2), sqrt(8/3)), tau*kappa = -1.5 < 0)
    om_ce, chi_ce, tau_ce, kap_ce = 1.0, 1.0, -1.5, 1.0
    # Positive loading gamma >= 0 (anti-aligned: tau*kappa*gamma <= 0) -> strictly convex, NO jump
    gam_pos_grid = np.linspace(0.0, 10.0, 201)
    q_branch_pos = []
    for gam in gam_pos_grid:
        q_root = brentq(lambda q: dU_raw(q, om_ce, chi_ce, tau_ce, kap_ce, gam), -1e-9, 20.0)
        curv = d2U_raw(q_root, om_ce, chi_ce, tau_ce)
        assert q_root >= -1e-12 and curv >= 1.0 - 1e-12
        # Verify uniqueness on q >= 0 (since d2U_raw(q) = 1 + 1.5q + 0.5q^2 >= 1 for all q >= 0)
        assert abs(curv - (1.0 + 1.5 * q_root + 0.5 * q_root * q_root)) < 1e-14
        q_branch_pos.append(q_root)
    assert all(q_branch_pos[k + 1] > q_branch_pos[k] for k in range(len(q_branch_pos) - 1))

    # Negative loading gamma <= 0 (aligned: tau*kappa*gamma >= 0) -> exact Regime-2 reversible hysteron!
    gam_jump_exact = -g_plus(1.5)   # = -5/12
    gam_back_exact = -g_minus(1.5)  # = -1/3
    assert abs(gam_jump_exact - (-5.0 / 12.0)) < 1e-15
    assert abs(gam_back_exact - (-1.0 / 3.0)) < 1e-15
    assert abs(d2U_raw(-1.0, om_ce, chi_ce, tau_ce)) < 1e-15
    assert abs(d2U_raw(-2.0, om_ce, chi_ce, tau_ce)) < 1e-15

    # Track branch continuation numerically on gamma: 0 -> -0.50 -> 0 for tau=-1.5, omega=chi=kappa=1
    def real_stable_roots(om, chi, tau, kap, gam):
        # (chi/6) q^3 - (tau/2) q^2 + om^2 q - kap*gam = 0
        rts = np.roots([chi / 6.0, -0.5 * tau, om * om, -kap * gam])
        reals = sorted([float(r.real) for r in rts if abs(r.imag) < 1e-9])
        return [q for q in reals if d2U_raw(q, om, chi, tau) > 1e-10]

    # Just before and just after jump at gamma = -5/12
    r_pre = real_stable_roots(om_ce, chi_ce, tau_ce, kap_ce, gam_jump_exact + 1e-4)
    r_post = real_stable_roots(om_ce, chi_ce, tau_ce, kap_ce, gam_jump_exact - 1e-4)
    assert len(r_pre) == 2 and len(r_post) == 1 and r_post[0] < -2.0  # jumped across unstable region (-2, -1)
    # Unloading back across gamma = -1/3: just below -1/3 still has secondary branch, just above -1/3 snaps back to q ~ 0
    r_unld_pre = real_stable_roots(om_ce, chi_ce, tau_ce, kap_ce, gam_back_exact - 1e-4)
    r_unld_post = real_stable_roots(om_ce, chi_ce, tau_ce, kap_ce, gam_back_exact + 1e-4)
    r_zero = real_stable_roots(om_ce, chi_ce, tau_ce, kap_ce, 0.0)
    assert len(r_unld_pre) == 2 and len(r_unld_post) == 1 and r_unld_post[0] > -1.0
    assert len(r_zero) == 1 and abs(r_zero[0]) < 1e-14

    # 1c. Verify ALL 4 sign combinations (tau, kappa) in {(+/-1.5, +/-1.0)} under both loading directions
    for s_tau in (+1.0, -1.0):
        for s_kap in (+1.0, -1.0):
            tau_t, kap_t = 1.5 * s_tau, 1.0 * s_kap
            s_dir = math.copysign(1.0, tau_t * kap_t)
            # Anti-aligned direction (-s_dir): strictly positive curvature and unique branch from q=0
            for mag in (0.1, 0.42, 1.0, 5.0):
                gam_anti = -s_dir * mag
                # Branch connected to q=0 has sgn(q) = sgn(kap*gam) = -s_tau
                q_anti = brentq(lambda q: dU_raw(q, 1.0, 1.0, tau_t, kap_t, gam_anti), -20.0, 20.0)
                assert d2U_raw(q_anti, 1.0, 1.0, tau_t) >= 1.0 - 1e-12
            # Aligned direction (+s_dir): 2 stable roots at |gam|=0.38, 1 jumped root at |gam|=0.42, unique root q=0 at gam=0
            assert len(real_stable_roots(1.0, 1.0, tau_t, kap_t, s_dir * 0.38)) == 2
            assert len(real_stable_roots(1.0, 1.0, tau_t, kap_t, s_dir * 0.42)) == 1
            assert len(real_stable_roots(1.0, 1.0, tau_t, kap_t, s_dir * 0.30)) == 1

    # 1d. Exact regime boundaries and large-a asymptotics along softening-aligned loading (tau*kappa*gamma > 0)
    a_cusp = math.sqrt(2.0)
    a_hyst = math.sqrt(8.0 / 3.0)
    a_deg = math.sqrt(3.0)
    assert abs(g_plus(a_cusp) - math.sqrt(2.0) / 3.0) < 1e-14
    assert abs(g_minus(a_cusp) - math.sqrt(2.0) / 3.0) < 1e-14
    assert abs(g_plus(a_hyst) - 4.0 * math.sqrt(6.0) / 27.0) < 1e-14
    assert abs(g_minus(a_hyst) - 0.0) < 1e-14
    assert abs(g_plus(a_deg) - 1.0 / 3.0) < 1e-14
    assert abs(dE_asym(a_deg) - 0.0) < 1e-14
    # Cusp a = sqrt(2): f(u) = sqrt(2)/3 + (u - sqrt(2))^3 / 6 is strictly monotonic (no jump)
    for u_t in np.linspace(-3.0, 5.0, 41):
        f_val = u_t - 0.5 * a_cusp * u_t * u_t + (u_t ** 3) / 6.0
        assert abs(f_val - (a_cusp / 3.0 + ((u_t - a_cusp) ** 3) / 6.0)) < 1e-13

    for a, exp_hyst in [(1.50, True), (1.60, True), (1.68, False), (2.50, False)]:
        fp, fm = g_plus(a), g_minus(a)
        roots_hi = np.roots([1.0 / 6.0, -0.5 * a, 1.0, -(fp + 1e-4)])
        assert int(np.sum(np.abs(roots_hi.imag) < 1e-10)) == 1
        has_second_min_at_0 = (9.0 * a * a - 24.0) > 0.0
        assert (not has_second_min_at_0) == exp_hyst
        assert (fm > 0.0) == exp_hyst

    a_big = 200.0
    assert abs(g_plus(a_big) / (1.0 / (2.0 * a_big)) - 1.0) < 2e-4
    assert abs(dE_asym(a_big) / (9.0 * (a_big ** 4) / 8.0) - 1.0) < 2e-4

    print("  [PASS] Proposition 1 (Directional Quartic-Fold 4-Regime Window Theorem, verified to <1e-14):")
    print("         Symmetry check: q -> -q flips BOTH tau and kappa, leaving tau*kappa invariant (40 random sets x 4 sign combos).")
    print("         Counterexample (tau=-1.5, omega=chi=kappa=1; a=1.5, tau*kappa=-1.5 < 0):")
    print("           gamma >= 0 (anti-aligned, tau*kappa*gamma <= 0): U''(q)=1+1.5q+q^2/2 >= 1 for all q>=0 -> ZERO jump.")
    print(f"           gamma <  0 (aligned,      tau*kappa*gamma >  0): Regime-2 hysteron jump at gamma_1={gam_jump_exact:.6f} (-5/12), snap-back at {gam_back_exact:.6f} (-1/3).")
    print(f"         Aligned boundaries (tau*kappa*gamma > 0): a_cusp=sqrt(2)={a_cusp:.6f} (g+={g_plus(a_cusp):.6f}, continuous cusp),")
    print(f"           a_hyst=sqrt(8/3)={a_hyst:.6f} (g+={g_plus(a_hyst):.6f}, g-=0), a_deg=sqrt(3)={a_deg:.6f} (g+=1/3, dE_asym=0).")
    print("         Large-a asymptotics: g_+(a) ~ 1/(2a), dE_asym(a) ~ (9/8) a^4 = (9/8) tau^4 / chi^3.")

    # --- Proposition 2: Sign-Safe Cauchy-Interlacing Local-Instability Upper Bound ---
    N_ce = 4
    J4 = np.ones((N_ce, N_ce))
    t4 = np.ones(N_ce) / math.sqrt(N_ce)
    H_neg = -(np.eye(N_ce) - J4 / N_ce)
    lam_perp_neg = float(np.linalg.eigvalsh(H_neg + 100.0 * np.outer(t4, t4))[0])
    lam_SS_neg = float(np.linalg.eigvalsh(H_neg[:2, :2])[0])
    bnd_neg = prop2_sign_safe_bound(lam_SS_neg, 2, N_ce)
    old_err_neg = lam_SS_neg / (1.0 - 2.0 / N_ce)
    assert abs(lam_perp_neg - (-1.0)) < 1e-14
    assert abs(lam_SS_neg - (-1.0)) < 1e-14
    assert abs(old_err_neg - (-2.0)) < 1e-14 and not (lam_perp_neg <= old_err_neg)
    assert abs(bnd_neg - (-1.0)) < 1e-14 and lam_perp_neg <= bnd_neg + 1e-14

    H_pos = +(np.eye(N_ce) - J4 / N_ce)
    lam_perp_pos = float(np.linalg.eigvalsh(H_pos + 100.0 * np.outer(t4, t4))[0])
    lam_SS_pos = float(np.linalg.eigvalsh(H_pos[:2, :2])[0])
    bnd_pos = prop2_sign_safe_bound(lam_SS_pos, 2, N_ce)
    assert abs(lam_perp_pos - 1.0) < 1e-14
    assert abs(lam_SS_pos - 0.5) < 1e-14
    assert abs(bnd_pos - 1.0) < 1e-14 and lam_perp_pos <= bnd_pos + 1e-14

    rng_p2 = np.random.default_rng(186402)
    n_p2_checks = 0
    for d in (1, 2, 3):
        for N_t in (4, 6, 10):
            T_mat = np.zeros((d * N_t, d))
            for a in range(d):
                T_mat[a::d, a] = 1.0 / math.sqrt(N_t)
            P_perp = np.eye(d * N_t) - T_mat @ T_mat.T
            for trial in range(50):
                A = rng_p2.normal(size=(d * N_t, d * N_t))
                H = P_perp @ (A + A.T) @ P_perp
                if trial % 3 == 0:
                    H += 5.0 * P_perp
                elif trial % 3 == 1:
                    H -= 5.0 * P_perp
                shift = float(np.linalg.norm(H, 2)) + 10.0
                lam_p = float(np.linalg.eigvalsh(H + shift * (T_mat @ T_mat.T))[0])
                for s_sz in range(1, N_t):
                    S = rng_p2.choice(N_t, size=s_sz, replace=False)
                    dofs = np.sort(np.concatenate([d * S + a for a in range(d)]))
                    H_ss = H[np.ix_(dofs, dofs)]
                    l_ss = float(np.linalg.eigvalsh(H_ss)[0])
                    bnd = prop2_sign_safe_bound(l_ss, s_sz, N_t)
                    assert lam_p <= bnd + 1e-10, f"Prop 2 item 2 failed: {lam_p} > {bnd}"
                    if l_ss <= 0.0:
                        assert lam_p <= l_ss + 1e-10 and lam_p <= 1e-10
                    if s_sz >= 2:
                        Ts = np.zeros((d * s_sz, d))
                        for a in range(d):
                            Ts[a::d, a] = 1.0 / math.sqrt(s_sz)
                        l_zcom = float(np.linalg.eigvalsh(H_ss + shift * (Ts @ Ts.T))[0])
                        assert lam_p <= l_zcom + 1e-10, f"Prop 2 item 1 failed: {lam_p} > {l_zcom}"
                    n_p2_checks += 1

    print("  [PASS] Proposition 2 (Sign-Safe Cauchy-Interlacing Local-Instability Upper Bound):")
    print(f"         Counterexample H = -(I - J/4), |S|=2, N=4: lam_min^perp = {lam_perp_neg:.1f} <= "
          f"corrected bound = {bnd_neg:.1f} (sharp; old formula gave {old_err_neg:.1f})")
    print(f"         Positive sharp H = +(I - J/4), |S|=2, N=4: lam_min^perp = {lam_perp_pos:.1f} <= "
          f"corrected bound = {bnd_pos:.1f} (lam_min(H_SS) = {lam_SS_pos:.1f})")
    print(f"         Random symmetric zero-translation stress test: {n_p2_checks} (d, N, S) checks across pos/indef/neg spectra PASSED.")

    # --- Proposition 3: Exact Two-Population Crossover Identity & Asymptotic Slopes ---
    for c1, q1, c2, q2 in [(8.209e-3, 0.982, 179.9, 4.13), (2.725e-3, 1.262, 1319.0, 5.09), (2.298e-2, 1.25, 253.2, 4.29)]:
        gx = (c1 / c2) ** (1.0 / (q2 - q1))
        Nstar_def = 1.0 / (c1 * (gx ** q1))
        Nstar_pow = (c1 ** (-q2 / (q2 - q1))) * (c2 ** (q1 / (q2 - q1)))
        assert abs(Nstar_def - Nstar_pow) / Nstar_def < 1e-14
        def mean_g(N_val):
            gs = min((N_val * c1) ** (-1.0 / q1), (N_val * c2) ** (-1.0 / q2))
            val, _ = quad(lambda t: math.exp(-N_val * (c1 * ((gs * t) ** q1) + c2 * ((gs * t) ** q2))),
                          0.0, 40.0, epsabs=1e-13, epsrel=1e-11)
            return gs * val
        b_small = -math.log(mean_g(1e-3 * Nstar_def) / mean_g(5e-4 * Nstar_def)) / math.log(2.0)
        b_large = -math.log(mean_g(2e3 * Nstar_def) / mean_g(1e3 * Nstar_def)) / math.log(2.0)
        assert abs(b_small - 1.0 / q2) < 0.02, f"Small-N slope mismatch: {b_small} vs {1.0/q2}"
        assert abs(b_large - 1.0 / q1) < 0.02, f"Large-N slope mismatch: {b_large} vs {1.0/q1}"
    print("  [PASS] Proposition 3 (Two-Population Crossover Identity N* = c1^(-q2/(q2-q1)) c2^(q1/(q2-q1))):")
    print("         Exact algebraic identity verified to <1e-14; asymptotic slopes beta_eff -> 1/q2 (N<<N*) and 1/q1 (N>>N*) verified.")


# ================================================================================================
# SUITE 2: Pure-NumPy/SciPy Atomistic Engine FD Checks + Fully Logged Live Swap-MC Diagnostics
# ================================================================================================
def run_suite_2():
    print("\n" + "=" * 100)
    print("SUITE 2: FROM-SCRATCH PURE-NUMPY/SCIPY ATOMISTIC ENGINE & LOGGED LIVE SWAP-MC DIAGNOSTICS")
    print("=" * 100)
    rng = np.random.default_rng(20261864)

    N2 = 36
    L2 = math.sqrt(N2)
    sig2 = draw_diameters_quantiles(N2, rng)
    smat2 = pair_sig_matrix(sig2)
    p2 = rng.random((N2, 2)) * L2
    p2, _, _, fm2 = minimize_2d(p2, smat2, L2, 0.0, f_tol=1e-12)
    assert fm2 < 1e-11
    g_test = 0.015
    p2g = p2.copy(); p2g[:, 0] += g_test * p2g[:, 1]; p2g = wrap_2d(p2g, L2, g_test)
    p2g, U0, s0, _ = minimize_2d(p2g, smat2, L2, g_test, f_tol=1e-12)
    U_a, F_a, s_a = energy_forces_stress_2d(p2g, smat2, L2, g_test)
    H_a, Xi_a, Gb_a = hessian_xi_gborn_2d(p2g, smat2, L2, g_test)
    G_a, _ = shear_modulus_2d(H_a, Xi_a, Gb_a, L2, N2)

    eps = 1e-6
    max_F_err = 0.0
    max_H_err = 0.0
    for idx in range(0, N2, 6):
        for c in range(2):
            pp = p2g.copy(); pp[idx, c] += eps
            pm = p2g.copy(); pm[idx, c] -= eps
            Up, Fp, _ = energy_forces_stress_2d(pp, smat2, L2, g_test)
            Um, Fm, _ = energy_forces_stress_2d(pm, smat2, L2, g_test)
            max_F_err = max(max_F_err, abs(F_a[idx, c] - (-(Up - Um) / (2.0 * eps))))
            col_fd = -(Fp - Fm).ravel() / (2.0 * eps)
            max_H_err = max(max_H_err, float(np.max(np.abs(H_a[:, 2 * idx + c] - col_fd))))

    dg = 1e-6
    pp = p2g.copy(); pp[:, 0] += dg * pp[:, 1]
    pm = p2g.copy(); pm[:, 0] -= dg * pm[:, 1]
    Up, Fp, sp = energy_forces_stress_2d(pp, smat2, L2, g_test + dg)
    Um, Fm, sm = energy_forces_stress_2d(pm, smat2, L2, g_test - dg)
    s_err = abs(s_a - (Up - Um) / (2.0 * dg * L2 * L2))
    Xi_err = float(np.max(np.abs(Xi_a - (Fp - Fm).ravel() / (2.0 * dg))))
    Gb_err = abs(Gb_a - (sp - sm) / (2.0 * dg))
    dg_na = 1e-5
    p_na_p = p2g.copy(); p_na_p[:, 0] += dg_na * p_na_p[:, 1]
    _, _, s_na_p, _ = minimize_2d(p_na_p, smat2, L2, g_test + dg_na, f_tol=1e-12)
    p_na_m = p2g.copy(); p_na_m[:, 0] -= dg_na * p_na_m[:, 1]
    _, _, s_na_m, _ = minimize_2d(p_na_m, smat2, L2, g_test - dg_na, f_tol=1e-12)
    G_err = abs(G_a - (s_na_p - s_na_m) / (2.0 * dg_na))

    assert max_F_err < 1e-7 and max_H_err < 1e-6 and s_err < 1e-7
    assert Xi_err < 1e-6 and Gb_err < 1e-6 and G_err < 1e-5
    print(f"  [PASS] 2D Analytical vs Central-FD errors: F={max_F_err:.2e}, H={max_H_err:.2e}, "
          f"s_xy={s_err:.2e}, Xi={Xi_err:.2e}, G_Born={Gb_err:.2e}, G_NA={G_err:.2e}")

    N3 = 32
    L3 = N3 ** (1.0 / 3.0)
    sig3 = draw_diameters_quantiles(N3, rng)
    smat3 = pair_sig_matrix(sig3)
    p3 = rng.random((N3, 3)) * L3
    for _ in range(40):
        _, F3, _ = energy_forces_stress_3d(p3, smat3, L3, 0.0)
        fn = float(np.max(np.abs(F3)))
        if fn < 50.0:
            break
        p3 = (p3 + 0.02 * F3 / fn) % L3
    _, F3_a, s3_a = energy_forces_stress_3d(p3, smat3, L3, 0.02)
    max_F3_err = 0.0
    for idx in range(0, N3, 8):
        for c in range(3):
            pp3 = p3.copy(); pp3[idx, c] += eps
            pm3 = p3.copy(); pm3[idx, c] -= eps
            Up3, _, _ = energy_forces_stress_3d(pp3, smat3, L3, 0.02)
            Um3, _, _ = energy_forces_stress_3d(pm3, smat3, L3, 0.02)
            max_F3_err = max(max_F3_err, abs(F3_a[idx, c] - (-(Up3 - Um3) / (2.0 * eps))))
    pp3 = p3.copy(); pp3[:, 0] += dg * pp3[:, 1]
    pm3 = p3.copy(); pm3[:, 0] -= dg * pm3[:, 1]
    Up3, _, _ = energy_forces_stress_3d(pp3, smat3, L3, 0.02 + dg)
    Um3, _, _ = energy_forces_stress_3d(pm3, smat3, L3, 0.02 - dg)
    s3_err = abs(s3_a - (Up3 - Um3) / (2.0 * dg * (L3 ** 3)))
    assert max_F3_err < 1e-6 and s3_err < 1e-6
    print(f"  [PASS] 3D Analytical vs Central-FD errors: F={max_F3_err:.2e}, s_xy={s3_err:.2e}")

    # --- Fully Logged Live Swap-MC Equilibration Diagnostics + AQS -> Unloading (N=64, rho=1.0) ---
    N_live = 64
    L_live = math.sqrt(N_live)
    k_star = 2.0 * math.pi  # k* = 2*pi / <sigma>, <sigma> = 1.0

    def eval_eIS(pos_in, sig_in):
        sm = pair_sig_matrix(sig_in)
        _, U_is, _, _ = minimize_2d(pos_in, sm, L_live, 0.0, f_tol=1e-9, maxiter=500)
        return U_is / N_live

    # Case A: High-temperature liquid (T_bath = 1.00, 200 warmup + 600 production sweeps, p_swap=0.20, dr=0.28)
    # Demonstrates certified dynamical decorrelation live (MSD, F_s, C_psi6) + AQS + unloading.
    print(f"  --- Live Logged Swap-MC Diagnostic (N={N_live}, rho=1.00, p_swap=0.20) ---")
    for seed_live in (186401, 186407):
        rng_r = np.random.default_rng(seed_live)
        s_l = draw_diameters_quantiles(N_live, rng_r)
        p_l = rng_r.random((N_live, 2)) * L_live
        p_l, s_l, _, _ = smc_pure_numpy_2d_logged(p_l, s_l, L_live, 1.00, 200, 0.28, rng_r)
        e_start = eval_eIS(p_l, s_l)
        psi0 = bond_orient_psi6_2d(p_l, s_l, L_live)
        p_l, s_l, unw1, st1 = smc_pure_numpy_2d_logged(p_l, s_l, L_live, 1.00, 300, 0.28, rng_r)
        e_mid = eval_eIS(p_l, s_l)
        p_l, s_l, unw2, st2 = smc_pure_numpy_2d_logged(p_l, s_l, L_live, 1.00, 300, 0.28, rng_r)
        e_end = eval_eIS(p_l, s_l)
        psi1 = bond_orient_psi6_2d(p_l, s_l, L_live)
        unw_tot = unw1 + unw2
        unw_tot -= np.mean(unw_tot, axis=0, keepdims=True)
        msd = float(np.mean(np.sum(unw_tot ** 2, axis=1)))
        fs = float(np.mean(0.5 * (np.cos(k_star * unw_tot[:, 0]) + np.cos(k_star * unw_tot[:, 1]))))
        c_psi6 = float(np.real(np.sum(psi1 * np.conj(psi0))) / max(1e-12, float(np.sum(np.abs(psi0) ** 2))))
        acc_tr = 0.5 * (st1["acc_tr"] + st2["acc_tr"])
        acc_sw = 0.5 * (st1["acc_sw"] + st2["acc_sw"])
        assert msd > 0.30 and fs < 0.35 and abs(c_psi6) < 0.35
        sm_l = pair_sig_matrix(s_l)
        p0_l, _, _, fm_l = minimize_2d(p_l, sm_l, L_live, 0.0, f_tol=1e-11)
        H0_l, _, _ = hessian_xi_gborn_2d(p0_l, sm_l, L_live, 0.0)
        lam0_l, _ = lowest_nontrivial_mode_2d(H0_l, N_live)
        assert fm_l < 1e-10 and lam0_l > 0.0
        tr = track_first_plastic_2d(p0_l, sm_l, L_live, gamma_max=0.20, dg_init=1e-3, dg_max=5e-3, tol_gamma=1e-5)
        assert tr["found"] and tr["U_drop"] > 1e-7
        err_pre = unload_to_zero_2d(tr["p_lo"], tr["g_lo"], p0_l, sm_l, L_live, max_dg=8e-3)
        assert err_pre < 1e-6
        print(f"  [PASS] Live T_bath=1.00 (seed={seed_live}, 200+600 sw, dr=0.28): acc_tr={acc_tr:.2f}, acc_sw={acc_sw:.2f}, "
              f"e_IS=[{e_start:.4f},{e_mid:.4f},{e_end:.4f}], MSD={msd:.3f}, Fs={fs:.3f}, C_psi6={c_psi6:.3f} "
              f"-> gamma_1={tr['gamma_1']:.5f}, unld_pre={err_pre:.1e}")

    # Case B: Deep-annealing equilibration-cost check at T_bath=0.08
    # Schedule: T=1.00 (200 sw, dr=0.28) -> T=0.20 (400 sw, dr=0.16) -> T=0.12 (600 sw, dr=0.12)
    #           -> T=0.08 (1000 warmup + 1000 logged sweeps, dr=0.09)
    rng_d = np.random.default_rng(186408)
    s_d = draw_diameters_quantiles(N_live, rng_d)
    p_d = rng_d.random((N_live, 2)) * L_live
    for T_st, sw_st, dr_st in ((1.00, 200, 0.28), (0.20, 400, 0.16), (0.12, 600, 0.12), (0.08, 1000, 0.09)):
        p_d, s_d, _, _ = smc_pure_numpy_2d_logged(p_d, s_d, L_live, T_st, sw_st, dr_st, rng_d)
    ed_start = eval_eIS(p_d, s_d)
    psi0_d = bond_orient_psi6_2d(p_d, s_d, L_live)
    p_d, s_d, unw_d1, sd1 = smc_pure_numpy_2d_logged(p_d, s_d, L_live, 0.08, 500, 0.09, rng_d)
    ed_mid = eval_eIS(p_d, s_d)
    p_d, s_d, unw_d2, sd2 = smc_pure_numpy_2d_logged(p_d, s_d, L_live, 0.08, 500, 0.09, rng_d)
    ed_end = eval_eIS(p_d, s_d)
    psi1_d = bond_orient_psi6_2d(p_d, s_d, L_live)
    unw_dt = unw_d1 + unw_d2
    unw_dt -= np.mean(unw_dt, axis=0, keepdims=True)
    msd_d = float(np.mean(np.sum(unw_dt ** 2, axis=1)))
    fs_d = float(np.mean(0.5 * (np.cos(k_star * unw_dt[:, 0]) + np.cos(k_star * unw_dt[:, 1]))))
    c_psi6_d = float(np.real(np.sum(psi1_d * np.conj(psi0_d))) / max(1e-12, float(np.sum(np.abs(psi0_d) ** 2))))
    acc_tr_d = 0.5 * (sd1["acc_tr"] + sd2["acc_tr"])
    acc_sw_d = 0.5 * (sd1["acc_sw"] + sd2["acc_sw"])
    # Assert e_IS drops deep (< 0.185) while 1000-sweep Fs remains > 0.45 (not yet dynamically decorrelated!)
    assert ed_end < 0.185 and fs_d > 0.45
    sm_d = pair_sig_matrix(s_d)
    p0_d, _, _, fm_d = minimize_2d(p_d, sm_d, L_live, 0.0, f_tol=1e-11)
    H0_d, _, _ = hessian_xi_gborn_2d(p0_d, sm_d, L_live, 0.0)
    lam0_d, _ = lowest_nontrivial_mode_2d(H0_d, N_live)
    assert fm_d < 1e-10 and lam0_d > 0.0
    tr_d = track_first_plastic_2d(p0_d, sm_d, L_live, gamma_max=0.20, dg_init=1e-3, dg_max=5e-3, tol_gamma=1e-5)
    assert tr_d["found"] and tr_d["U_drop"] > 1e-7
    err_pre_d = unload_to_zero_2d(tr_d["p_lo"], tr_d["g_lo"], p0_d, sm_d, L_live, max_dg=8e-3)
    assert err_pre_d < 1e-6
    print(f"  [PASS] Live T_bath=0.08 staged cool (1200+1000+1000 sw, dr=0.09): acc_tr={acc_tr_d:.2f}, acc_sw={acc_sw_d:.2f},")
    print(f"         e_IS=[{ed_start:.4f},{ed_mid:.4f},{ed_end:.4f}], 1000-sw MSD={msd_d:.3f}, Fs={fs_d:.3f}, C_psi6={c_psi6_d:.3f}")
    print(f"         -> gamma_1={tr_d['gamma_1']:.5f}, unld_pre={err_pre_d:.1e} "
          f"(confirms low e_IS alone does NOT certify dynamical equilibration without multi-1e5-sweep C_psi6/Fs logs)")


# ================================================================================================
# SUITE 3: Machine-Precision Live Certification of 4 Embedded N=128 Glass Equilibria + Interlacing
# ================================================================================================
def run_suite_3(arch):
    print("\n" + "=" * 100)
    print("SUITE 3: LIVE MACHINE-PRECISION CERTIFICATION OF 4 N=128 MECHANICAL EQUILIBRIA & INTERLACING")
    print("=" * 100)
    tags = [
        ("T100",     "Poorly annealed liquid quench (nominal T_p=1.00)"),
        ("T008",     "Deeply annealed glass, reversible hysteron (nominal T_p=0.08)"),
        ("T006",     "Deeply annealed glass, ultra-localized cage event (nominal T_p=0.06)"),
        ("T006_qlm", "Deeply annealed glass, collective QLM reversible hysteron (nominal T_p=0.06)"),
    ]
    for tag, desc in tags:
        pos = arch[f"cert_{tag}_pos"]
        sig = arch[f"cert_{tag}_sig"]
        meta = arch[f"cert_{tag}_meta"]
        N = int(round(meta[1]))
        L = math.sqrt(N)
        smat = pair_sig_matrix(sig)

        U0, F0, _ = energy_forces_stress_2d(pos, smat, L, 0.0)
        fmax0 = float(np.max(np.abs(F0)))
        e_IS = U0 / N
        H0, Xi0, Gb0 = hessian_xi_gborn_2d(pos, smat, L, 0.0)
        lam0, _ = lowest_nontrivial_mode_2d(H0, N)
        G0, _ = shear_modulus_2d(H0, Xi0, Gb0, L, N)
        assert fmax0 < 1e-11 and lam0 > 0.0
        assert abs(e_IS - meta[2]) < 1e-5 and abs(G0 - meta[3]) < 1e-3 and abs(lam0 - meta[4]) < 1e-3

        tr = track_first_plastic_2d(pos, smat, L, gamma_max=0.06, dg_init=2e-4, dg_max=2.5e-3, tol_gamma=2e-6)
        assert tr["found"] and abs(tr["gamma_1"] - meta[5]) < 3e-5 and tr["U_drop"] > 1e-6
        assert tr["lam_pre"] < 0.25 * lam0

        e_pre = tr["e_pre"]
        H_pre = tr["H_pre"]
        w_part = e_pre[0::2] ** 2 + e_pre[1::2] ** 2
        S_size = 24
        S_idx = np.argsort(w_part)[-S_size:]
        dof_S = np.sort(np.concatenate([2 * S_idx, 2 * S_idx + 1]))
        H_SS = H_pre[np.ix_(dof_S, dof_S)]
        lam_SS_min = float(np.linalg.eigvalsh(H_SS)[0])
        bound_gen = prop2_sign_safe_bound(lam_SS_min, S_size, N)
        tx_S = np.zeros(2 * S_size); tx_S[0::2] = 1.0 / math.sqrt(S_size)
        ty_S = np.zeros(2 * S_size); ty_S[1::2] = 1.0 / math.sqrt(S_size)
        sh_S = max(100.0, float(np.max(np.diag(H_SS))) * 2.0)
        bound_zcom = float(np.linalg.eigvalsh(H_SS + sh_S * (np.outer(tx_S, tx_S) + np.outer(ty_S, ty_S)))[0])
        assert tr["lam_pre"] <= bound_gen + 1e-12 and tr["lam_pre"] <= bound_zcom + 1e-12

        err_pre = unload_to_zero_2d(tr["p_lo"], tr["g_lo"], pos, smat, L, max_dg=4e-3)
        err_post = unload_to_zero_2d(tr["p_hi"], tr["g_hi"], pos, smat, L, max_dg=4e-3)
        is_hyst = (err_post < 1e-4)
        assert err_pre < 1e-6 and is_hyst == (meta[8] > 0.5)

        print(f"  [PASS] {tag:8s} | {desc}")
        print(f"         fmax0={fmax0:.1e}, e_IS={e_IS:.5f}, G0={G0:.2f}, lam0={lam0:.4f} -> lam_pre={tr['lam_pre']:.4e}")
        print(f"         gamma_1={tr['gamma_1']:.6f}, U_drop={tr['U_drop']:.3e}, n_part={tr['n_part_pre']:.1f}, "
              f"unld_pre={err_pre:.1e}, post_hysteron={is_hyst} (unld_post={err_post:.1e})")
        print(f"         Prop 2 Sign-Safe Interlacing (|S|={S_size}/{N}): lam_min={tr['lam_pre']:.4e} "
              f"<= bound_gen={bound_gen:.4e} (lam_SS={lam_SS_min:.4e}), zero-COM={bound_zcom:.4e}")


# ================================================================================================
# SUITE 4: Complete, Unfiltered Statistical Reproduction of All 2D & 3D Tables & Audits
# ================================================================================================
def decode_2d(arch):
    data = {}
    for k in arch.files:
        if k.startswith("d2_") and k.endswith("_gp"):
            base = k[:-3]
            parts = base.split("_")
            T = float(parts[1][1:])
            N = int(parts[2][1:])
            gp = arch[base + "_gp"].astype(np.float64) * 1e-6
            gm = arch[base + "_gm"].astype(np.float64) * 1e-6
            fl = arch[base + "_fl"]
            fp = (fl & 1) > 0
            fm = (fl & 2) > 0
            gp = np.where(fp, gp, np.inf)
            gm = np.where(fm, gm, np.inf)
            u_pre_has = (fl & 8) > 0
            u_pre_ok = (fl & 4) > 0
            u_post_has = (fl & 16) > 0
            u_post_ret = (fl & 32) > 0
            ei = arch[base + "_ei"].astype(np.float64) * 1e-5
            if (base + "_g0") in arch.files:
                g0_raw = arch[base + "_g0"]
                g0 = np.where(g0_raw != -2147483648, g0_raw.astype(np.float64) * 1e-3, np.nan)
            else:
                g0 = None
            l0 = arch[base + "_l0"].astype(np.float64) * 1e-5 if (base + "_l0") in arch.files else None
            npt = arch[base + "_np"].astype(np.float64) * 1e-2 if (base + "_np") in arch.files else None
            data.setdefault(T, {})[N] = {
                "gp": gp, "gm": gm, "fp": fp, "fm": fm, "ei": ei,
                "g0": g0, "l0": l0, "npt": npt,
                "u_pre_has": u_pre_has, "u_pre_ok": u_pre_ok,
                "u_post_has": u_post_has, "u_post_ret": u_post_ret,
            }
    return data


def decode_3d(arch):
    data = {}
    for k in arch.files:
        if k.startswith("d3_") and k.endswith("_gp"):
            base = k[:-3]
            parts = base.split("_")
            T = float(parts[1][1:])
            N = int(parts[2][1:])
            gp = arch[base + "_gp"].astype(np.float64) * 1e-6
            gm = arch[base + "_gm"].astype(np.float64) * 1e-6
            fl = arch[base + "_fl"]
            fp = (fl & 1) > 0
            fm = (fl & 2) > 0
            gp = np.where(fp, gp, np.inf)
            gm = np.where(fm, gm, np.inf)
            ei = arch[base + "_ei"].astype(np.float64) * 1e-5
            data.setdefault(T, {})[N] = {"gp": gp, "gm": gm, "fp": fp, "fm": fm, "ei": ei}
    return data


def run_suite_4(arch):
    print("\n" + "=" * 100)
    print("SUITE 4: COMPLETE STATISTICAL AUDIT OF ALL 2D (9,630 SAMPLES) & 3D (1,080 SAMPLES) ENSEMBLES")
    print("=" * 100)
    d2 = decode_2d(arch)
    d3 = decode_3d(arch)

    n2_tot = sum(len(d2[T][N]["gp"]) for T in d2 for N in d2[T])
    n3_tot = sum(len(d3[T][N]["gp"]) for T in d3 for N in d3[T])
    n2_ens = sum(len(d2[T]) for T in d2)
    n3_ens = sum(len(d3[T]) for T in d3)
    assert n2_tot == 9630 and n3_tot == 1080 and n2_ens == 29 and n3_ens == 9
    print(f"  Loaded archive: {n2_tot} 2D samples ({n2_ens} ensembles) + {n3_tot} 3D samples ({n3_ens} ensembles) = {n2_tot+n3_tot} total.")
    print("  Provenance note: T_p denotes the nominal swap-MC bath temperature parameter (campaign scripts and")
    print("  equilibration sweep logs are unarchived, so thermal equilibrium at T_p is NOT claimed; annealing depth")
    print("  is directly quantified by measured e_IS and G0). 2D T_p=1.00 N=4096 has +xy shear only (fm=0).\n")

    # --- 4A. Table 1: 2D Ensemble Summary, Effective Slopes, Unloading & Hysteron Fractions ---
    print("  --- TABLE 1: 2D Ensemble Summary, Cross-N e_IS Consistency & Effective Mean-Decay Slopes beta_eff ---")
    hyst_256 = {}
    eIS_mean_2d = {}
    for T in sorted(d2.keys(), reverse=True):
        Ns = sorted(d2[T].keys())
        Ns_ge128 = [N for N in Ns if N >= 128]
        eis_ge128 = [float(np.mean(d2[T][N]["ei"])) for N in Ns_ge128]
        e_pool = float(np.mean(np.concatenate([d2[T][N]["ei"] for N in Ns_ge128])))
        e_span = max(eis_ge128) - min(eis_ge128)
        eIS_mean_2d[T] = e_pool
        means, ses = [], []
        print(f"  2D nominal T_p = {T:.2f} (N>=128 pooled e_IS = {e_pool:.5f}, cross-N span = {e_span:.5f}):")
        for N in Ns:
            rec = d2[T][N]
            gp, fp = rec["gp"], rec["fp"]
            M, n_fnd = len(gp), int(np.sum(fp))
            n_fm = int(np.sum(rec["fm"]))
            assert n_fnd >= M - 6 and (N < 256 or n_fnd == M)
            gv = gp[fp]
            mn = float(np.mean(gv))
            se = float(np.std(gv, ddof=1) / math.sqrt(len(gv)))
            means.append(mn); ses.append(se)
            g0s = f"{np.nanmean(rec['g0']):5.2f}" if rec["g0"] is not None else "  -  "
            if np.any(rec["u_pre_has"]):
                u_frac = float(np.mean(rec["u_pre_ok"][rec["u_pre_has"]]))
                assert (u_frac == 1.0) if N == 256 else (u_frac >= 0.998)
            hs = "   - "
            if np.any(rec["u_post_has"]):
                hf = 100.0 * float(np.mean(rec["u_post_ret"][rec["u_post_has"]]))
                hs = f"{hf:5.1f}%"
                if N == 256:
                    hyst_256[T] = hf
            print(f"    N={N:4d} M={M:4d} f+={n_fnd:4d} f-={n_fm:4d} e_IS={np.mean(rec['ei']):.5f} G0={g0s} "
                  f"<g1+>={mn:.5f}+/-{se:.5f} med={np.median(gv):.5f} min={np.min(gv):.5f} hyst={hs}")
        betas = []
        for i in range(len(Ns) - 1):
            b = -math.log(means[i + 1] / means[i]) / math.log(Ns[i + 1] / Ns[i])
            sb = math.sqrt((ses[i] / means[i]) ** 2 + (ses[i + 1] / means[i + 1]) ** 2) / math.log(Ns[i + 1] / Ns[i])
            betas.append(f"{Ns[i]}->{Ns[i+1]}:{b:.3f}+/-{sb:.3f}")
        print("    beta_eff: " + ", ".join(betas))
    assert hyst_256[1.00] < 55.0 and hyst_256[0.20] < 55.0
    assert hyst_256[0.12] > 75.0 and hyst_256[0.08] > 88.0 and hyst_256[0.06] > 85.0 and hyst_256[0.05] > 88.0
    # Verify e_IS decreases monotonically with nominal T_p and is flat across N>=128 for nominal T_p <= 0.12
    assert eIS_mean_2d[1.00] > eIS_mean_2d[0.20] > eIS_mean_2d[0.12] > eIS_mean_2d[0.08] > eIS_mean_2d[0.06] > eIS_mean_2d[0.05]
    for T_chk in (0.12, 0.08, 0.06, 0.05):
        eis_c = [float(np.mean(d2[T_chk][N]["ei"])) for N in d2[T_chk] if N >= 128]
        assert (max(eis_c) - min(eis_c)) < 8e-4

    # --- 4B. Table 2: Complete 42-Row 2D & 3D N-Homogeneity LRT Audit (Zero Omitted Rows) ---
    print("\n  --- TABLE 2: COMPLETE 2D & 3D Intensive Cumulative Hazard h_pool(gamma; nom T_p) [x1e-4 / particle] & N-Homogeneity LRT ---")
    h_table_2d = {}
    grid_2d = {
        1.00: [0.001, 0.002, 0.004, 0.008],
        0.20: [0.001, 0.002, 0.004, 0.008, 0.015],
        0.12: [0.002, 0.005, 0.010, 0.020, 0.030, 0.040, 0.055],
        0.08: [0.005, 0.010, 0.020, 0.030, 0.040, 0.055],
        0.06: [0.015, 0.020, 0.030, 0.040, 0.055],
        0.05: [0.030, 0.040, 0.055],
    }
    grid_3d = {
        0.50: [0.002, 0.005, 0.010, 0.015],
        0.20: [0.002, 0.005, 0.010, 0.015],
        0.08: [0.005, 0.010, 0.020, 0.030],
    }
    low_p_records = []

    def per_N_str(ds, g, scale=1.0):
        parts = []
        for N, arr in sorted(ds.items()):
            k, M = int(np.sum(arr <= g)), len(arr)
            p = k / M
            h = (-math.log(1.0 - p) / N) * scale if 0.0 < p < 1.0 else (0.0 if p == 0.0 else float("inf"))
            parts.append(f"N={N}:{k}/{M}({h*1e4:.1f})")
        return ", ".join(parts)

    for T in sorted(d2.keys(), reverse=True):
        Ns_p = [N for N in sorted(d2[T]) if N >= 128]
        Ns_pm = [N for N in Ns_p if np.sum(d2[T][N]["fm"]) > 0]
        ds_p = {N: d2[T][N]["gp"] for N in Ns_p}
        ds_pm = {N: np.minimum(d2[T][N]["gp"], d2[T][N]["gm"]) for N in Ns_pm}
        print(f"  2D nom T_p = {T:.2f} (e_IS={eIS_mean_2d[T]:.4f}; +: N in {Ns_p}; +-: N in {Ns_pm}):")
        for g in grid_2d[T]:
            hp, hlo, hhi, Gp, dfp, pv = test_N_homogeneity(ds_p, g)
            hpm, hpmlo, hpmhi, Gpm, dfpm, pvpm = test_N_homogeneity(ds_pm, g)
            h_table_2d[(T, g)] = (hp, hlo, hhi, pv, hpm * 0.5, hpmlo * 0.5, hpmhi * 0.5, pvpm)
            N_med = math.log(2.0) / hp if hp > 0 else np.inf
            N_95 = math.log(20.0) / hlo if hlo > 0 else np.inf
            P_1e5 = math.exp(-1e5 * hlo) if hlo > 0 else 1.0
            P_1e6 = math.exp(-1e6 * hlo) if hlo > 0 else 1.0
            flag = " *" if (pv < 0.10 or pvpm < 0.10) else ""
            print(f"    g={g:.3f}: h+={hp*1e4:6.2f}[{hlo*1e4:5.2f},{hhi*1e4:6.2f}] (p={pv:.3f}) | "
                  f"h+-/2={hpm*0.5e4:6.2f}[{hpmlo*0.5e4:5.2f},{hpmhi*0.5e4:6.2f}] (p={pvpm:.3f}) | "
                  f"N_med={N_med:7.0f} N_95<={N_95:8.0f} P_hi(1e5)<={P_1e5:.2e} P_hi(1e6)<={P_1e6:.2e}{flag}")
            if pv < 0.10 or pvpm < 0.10:
                low_p_records.append((f"2D T={T:.2f} g={g:.3f}", pv, pvpm, per_N_str(ds_p, g, 1.0), per_N_str(ds_pm, g, 0.5)))

    for T in sorted(d3.keys(), reverse=True):
        Ns = sorted(d3[T].keys())
        ds_p = {N: d3[T][N]["gp"] for N in Ns}
        ds_pm = {N: np.minimum(d3[T][N]["gp"], d3[T][N]["gm"]) for N in Ns}
        e3_pool = float(np.mean(np.concatenate([d3[T][N]["ei"] for N in Ns])))
        print(f"  3D nom T_p = {T:.2f} (e_IS={e3_pool:.4f}; N in {Ns}):")
        for g in grid_3d[T]:
            hp, hlo, hhi, Gp, dfp, pv = test_N_homogeneity(ds_p, g)
            hpm, hpmlo, hpmhi, Gpm, dfpm, pvpm = test_N_homogeneity(ds_pm, g)
            N_med = math.log(2.0) / hp if hp > 0 else np.inf
            N_95 = math.log(20.0) / hlo if hlo > 0 else np.inf
            P_1e5 = math.exp(-1e5 * hlo) if hlo > 0 else 1.0
            P_1e6 = math.exp(-1e6 * hlo) if hlo > 0 else 1.0
            flag = " *" if (pv < 0.10 or pvpm < 0.10) else ""
            print(f"    g={g:.3f}: h+={hp*1e4:6.2f}[{hlo*1e4:5.2f},{hhi*1e4:6.2f}] (p={pv:.3f}) | "
                  f"h+-/2={hpm*0.5e4:6.2f}[{hpmlo*0.5e4:5.2f},{hpmhi*0.5e4:6.2f}] (p={pvpm:.3f}) | "
                  f"N_med={N_med:7.0f} N_95<={N_95:8.0f} P_hi(1e5)<={P_1e5:.2e} P_hi(1e6)<={P_1e6:.2e}{flag}")
            if pv < 0.10 or pvpm < 0.10:
                low_p_records.append((f"3D T={T:.2f} g={g:.3f}", pv, pvpm, per_N_str(ds_p, g, 1.0), per_N_str(ds_pm, g, 0.5)))

    print("\n  Summary of ALL rows with p+ < 0.10 or p+- < 0.10 (marked * above):")
    for tag, pvp, pvpm, sp, spm in low_p_records:
        print(f"    {tag}: p+={pvp:.3f}, p+-={pvpm:.3f}")
        print(f"       [+]  {sp}")
        print(f"       [+-] {spm}")

    p_boot_05 = parametric_bootstrap_lrt({N: d2[0.05][N]["gp"] for N in [128, 256, 512]}, 0.040, B=10000, seed=1864)
    print(f"  Sparse-count check (2D nom T_p=0.05, g=0.040, + shear, 4 total events): p_chi2={h_table_2d[(0.05, 0.040)][3]:.4f}, p_param_boot={p_boot_05:.4f}")
    for g_chk in (0.030, 0.040, 0.055):
        _, _, _, _, _, p_256 = test_N_homogeneity({N: d2[0.12][N]["gp"] for N in [256, 512, 1024]}, g_chk)
        _, _, _, _, _, p_neg = test_N_homogeneity({N: d2[0.12][N]["gm"] for N in [128, 256, 512, 1024]}, g_chk)
        print(f"  2D nom T_p=0.12 g={g_chk:.3f} diagnostic: p+(N>=128)={h_table_2d[(0.12, g_chk)][3]:.3f}, p+(N>=256)={p_256:.3f}, p-(N>=128)={p_neg:.3f}")

    for g in (0.005, 0.010, 0.020, 0.030, 0.040, 0.055):
        hp, hlo, _, pv, _, _, _, pvpm = h_table_2d[(0.08, g)]
        assert hlo > 0.0 and pv > 0.25 and pvpm > 0.50
    for g in (0.015, 0.020, 0.030, 0.040, 0.055):
        hp, hlo, _, pv, _, _, _, pvpm = h_table_2d[(0.06, g)]
        assert hlo > 0.0 and pv > 0.12 and pvpm > 0.30
    assert h_table_2d[(0.05, 0.040)][1] > 1e-5 and h_table_2d[(0.05, 0.055)][1] > 8e-5
    assert h_table_2d[(0.12, 0.030)][3] < 0.05 and h_table_2d[(0.12, 0.040)][3] < 0.03 and h_table_2d[(0.12, 0.055)][3] < 0.02
    assert 0.07 < h_table_2d[(0.05, 0.040)][3] < 0.09
    assert h_table_2d[(0.20, 0.004)][7] < 0.025
    _, _, _, _, _, p3_020_015_pm = test_N_homogeneity({N: np.minimum(d3[0.20][N]["gp"], d3[0.20][N]["gm"]) for N in [128, 256, 512]}, 0.015)
    assert p3_020_015_pm < 0.005

    # --- 4C. Table 3: Complete 2D & 3D Censored Weibull-Hazard MLEs & Gap Bounds ---
    print("\n  --- TABLE 3: COMPLETE 2D & 3D Censored Weibull-Hazard MLEs (theta NOT uniquely pinned down) & Hard-Gap Bounds ---")
    mle_specs_2d = [
        (1.00, 0.010), (1.00, 0.015),
        (0.20, 0.005), (0.20, 0.015),
        (0.12, 0.025),
        (0.08, 0.015), (0.08, 0.025), (0.08, 0.035),
        (0.06, 0.035), (0.06, 0.045),
        (0.05, 0.055),
    ]
    for T, gc in mle_specs_2d:
        Ns_p = [N for N in sorted(d2[T]) if N >= 128]
        Ns_pm = [N for N in Ns_p if np.sum(d2[T][N]["fm"]) > 0]
        fp = mle_weibull_censored([d2[T][N]["gp"] for N in Ns_p], Ns_p, gc)
        fpm = mle_weibull_censored([np.minimum(d2[T][N]["gp"], d2[T][N]["gm"]) for N in Ns_pm], Ns_pm, gc)
        print(f"    2D nom T={T:.2f} g_cut={gc:.3f}: [+] K={fp['K']:4d} theta={fp['theta']:6.3f}+/-{fp['se_theta']:.3f} "
              f"gmin={fp['g_min']:.5f} g0_95<{fp['g0_95']:.5f} (2dLL={fp['two_dLL']:.2f}) | "
              f"[+-] K={fpm['K']:4d} theta={fpm['theta']:6.3f}+/-{fpm['se_theta']:.3f} "
              f"gmin={fpm['g_min']:.5f} g0_95<{fpm['g0_95']:.5f} (2dLL={fpm['two_dLL']:.2f})")
        if T == 0.12 and gc == 0.025:
            assert abs(fpm["theta"] - 0.052) < 0.01
        if T == 0.08 and gc == 0.035:
            assert abs(fp["theta"] - 0.342) < 0.01
        if T == 0.06 and gc == 0.035:
            assert 0.95 < fp["theta"] < 1.05
        if T == 0.06 and gc == 0.045:
            assert 1.38 < fp["theta"] < 1.46 and fp["g0_95"] < 0.0055
        if T == 0.05 and gc == 0.055:
            assert 4.4 < fp["theta"] < 4.8

    mle_specs_3d = [(0.50, 0.015), (0.20, 0.015), (0.08, 0.015), (0.08, 0.025)]
    for T, gc in mle_specs_3d:
        Ns = sorted(d3[T].keys())
        fp = mle_weibull_censored([d3[T][N]["gp"] for N in Ns], Ns, gc)
        fpm = mle_weibull_censored([np.minimum(d3[T][N]["gp"], d3[T][N]["gm"]) for N in Ns], Ns, gc)
        print(f"    3D nom T={T:.2f} g_cut={gc:.3f}: [+] K={fp['K']:4d} theta={fp['theta']:6.3f}+/-{fp['se_theta']:.3f} "
              f"gmin={fp['g_min']:.5f} g0_95<{fp['g0_95']:.5f} (2dLL={fp['two_dLL']:.2f}) | "
              f"[+-] K={fpm['K']:4d} theta={fpm['theta']:6.3f}+/-{fpm['se_theta']:.3f} "
              f"gmin={fpm['g_min']:.5f} g0_95<{fpm['g0_95']:.5f} (2dLL={fpm['two_dLL']:.2f})")
        if T == 0.20 and gc == 0.015:
            assert abs(fp["theta"] - 0.029) < 0.01
        if T == 0.08 and gc == 0.025:
            assert fp["g0_95"] < 0.00060 and abs(fpm["theta"] - 0.265) < 0.03

    per_N_th = []
    for N in [128, 256, 512, 1024, 2048, 4096]:
        r_n = mle_weibull_censored([d2[1.0][N]["gp"]], [N], 0.015)
        per_N_th.append(f"N={N}:{r_n['theta']:.3f}+/-{r_n['se_theta']:.3f}")
    print("    Per-N pooling-bias check (2D nom T_p=1.00, +, g_cut=0.015): " + ", ".join(per_N_th))

    # --- 4D. Table 4: Direct Annealing-Depth (e_IS) Depletion + Descriptive Nominal-T_p Fit & QLM A_g ---
    print("\n  --- TABLE 4: 2D Defect Depletion vs Directly Verified e_IS, QLM A_g, & Descriptive Nominal-T_p Fit ---")
    print("  (Note: archive thermal equilibration at T_p is uncertified; nominal-T_p exponential fits below are")
    print("   descriptive parameterizations only, NOT certified equilibrium Boltzmann activation energies.)")
    print("  Direct annealing-depth ordering (e_IS -> h+ at g0=0.020, 0.040, 0.055 and QLM A_g at N=128):")
    for T in [1.00, 0.20, 0.12, 0.08, 0.06, 0.05]:
        rec = d2[T][128]
        lam0 = rec["l0"][rec["l0"] > 0]
        G0 = float(np.nanmean(rec["g0"]))
        om_ph = (2.0 * math.pi / math.sqrt(128.0)) * math.sqrt(G0)
        om = np.sqrt(lam0)
        om_c = 0.55 * om_ph
        k = int(np.sum(om < om_c))
        Ag = (5.0 * k) / (128.0 * float(np.sum(np.minimum(om, om_c) ** 5)))
        se_Ag = Ag / math.sqrt(max(1, k))
        h04s = f"{h_table_2d[(T, 0.040)][0]*1e4:5.2f}e-4" if (T, 0.040) in h_table_2d else "   -   "
        h055s = f"{h_table_2d[(T, 0.055)][0]*1e4:5.2f}e-4" if (T, 0.055) in h_table_2d else "   -   "
        print(f"    nom T_p={T:.2f} | e_IS={eIS_mean_2d[T]:.5f}, G0(128)={G0:.2f} | h+(0.040)={h04s}, h+(0.055)={h055s} | "
              f"QLM A_g(K={k:3d}/{len(om)}, om_c={om_c:.3f})={Ag:.4e}+/-{se_Ag:.2e}")

    print("  Empirical nominal-T_p parameterization h(g0; T_p) ~ h_0 exp(-E_nom / T_p) [NOT certified equilibrium]:")
    for mode, idx_h, idx_lo, idx_hi in [("+", 0, 1, 2), ("+-", 4, 5, 6)]:
        for g0, Ts_fit in [(0.020, [0.12, 0.08, 0.06]), (0.030, [0.12, 0.08, 0.06]),
                           (0.040, [0.12, 0.08, 0.06, 0.05]), (0.055, [0.12, 0.08, 0.06, 0.05])]:
            invT = np.array([1.0 / T for T in Ts_fit])
            lnh = np.array([math.log(h_table_2d[(T, g0)][idx_h]) for T in Ts_fit])
            sig_ln = np.array([(math.log(h_table_2d[(T, g0)][idx_hi]) - math.log(h_table_2d[(T, g0)][idx_lo])) / (2.0 * 1.959964) for T in Ts_fit])
            w = 1.0 / (sig_ln ** 2)
            S, Sx, Sy, Sxx, Sxy = np.sum(w), np.sum(w * invT), np.sum(w * lnh), np.sum(w * invT * invT), np.sum(w * invT * lnh)
            det = S * Sxx - Sx * Sx
            E_nom = -(S * Sxy - Sx * Sy) / det
            se_E = math.sqrt(S / det)
            a_int = (Sxx * Sy - Sx * Sxy) / det
            chi2_val = float(np.sum(w * (lnh - (a_int - E_nom * invT)) ** 2))
            print(f"    [{mode:2s}] g0={g0:.3f} (nom Ts={Ts_fit}): E_nom = {E_nom:.4f} +/- {se_E:.4f}, h_0 = {math.exp(a_int):.4f}, "
                  f"chi2 = {chi2_val:.2f} (df={len(Ts_fit)-2})")
            if mode == "+" and g0 == 0.040:
                assert 0.35 < E_nom < 0.42 and chi2_val < 0.5

    # --- 4E. Table 5: Proposition 3 Two-Population Fits, Exact N* Scaling & c2 Variation ---
    print("\n  --- TABLE 5: Proposition 3 Two-Population Intensive-Hazard Crossover Fits (2D nom T_p=0.12, 0.08, 0.06) ---")
    two_pop_store = {}
    for T in (0.12, 0.08, 0.06):
        Ns = sorted([N for N in d2[T] if N >= 128])
        for mode, getter in [("+", lambda r: r["gp"]), ("+-", lambda r: np.minimum(r["gp"], r["gm"]))]:
            g_all = np.concatenate([getter(d2[T][N]) for N in Ns])
            N_all = np.concatenate([np.full(len(getter(d2[T][N])), float(N)) for N in Ns])
            fin = np.isfinite(g_all)
            g_all, N_all = g_all[fin], N_all[fin]

            def nll_2p(p, fix_q1=None):
                if fix_q1 is None:
                    lc1, q1, lc2, q2 = p
                else:
                    lc1, lc2, q2 = p; q1 = fix_q1
                if q1 < 0.5 or q1 > 3.0 or q2 <= q1 + 0.5 or q2 > 20.0:
                    return 1e30
                c1, c2 = math.exp(lc1), math.exp(lc2)
                h = c1 * (g_all ** q1) + c2 * (g_all ** q2)
                hp = c1 * q1 * (g_all ** (q1 - 1.0)) + c2 * q2 * (g_all ** (q2 - 1.0))
                return -float(np.sum(np.log(N_all * hp) - N_all * h))

            rf = minimize(nll_2p, [math.log(0.01), 1.25, math.log(1e3), 5.0],
                          method="Nelder-Mead", options={"maxiter": 10000, "xatol": 1e-10, "fatol": 1e-10})
            rf = minimize(nll_2p, rf.x, method="BFGS")
            c1, q1, c2, q2 = math.exp(rf.x[0]), float(rf.x[1]), math.exp(rf.x[2]), float(rf.x[3])
            eps_h = 1e-4
            H_nll = np.zeros((4, 4))
            for i in range(4):
                for j in range(4):
                    ei = np.zeros(4); ei[i] = eps_h
                    ej = np.zeros(4); ej[j] = eps_h
                    H_nll[i, j] = (nll_2p(rf.x + ei + ej) - nll_2p(rf.x + ei - ej)
                                   - nll_2p(rf.x - ei + ej) + nll_2p(rf.x - ei - ej)) / (4.0 * eps_h * eps_h)
            cov = np.linalg.inv(H_nll)
            se_q1, se_q2 = math.sqrt(max(0.0, cov[1, 1])), math.sqrt(max(0.0, cov[3, 3]))

            rx125 = minimize(lambda p: nll_2p(p, fix_q1=1.25), [math.log(0.01), math.log(1e3), 5.0],
                             method="Nelder-Mead", options={"maxiter": 8000, "xatol": 1e-10, "fatol": 1e-10})
            rx167 = minimize(lambda p: nll_2p(p, fix_q1=5.0 / 3.0), [math.log(0.01), math.log(1e3), 5.0],
                             method="Nelder-Mead", options={"maxiter": 8000, "xatol": 1e-10, "fatol": 1e-10})
            c1f, c2f, q2f = math.exp(rx125.x[0]), math.exp(rx125.x[1]), float(rx125.x[2])

            gx = (c1 / c2) ** (1.0 / (q2 - q1))
            Nst = (c1 ** (-q2 / (q2 - q1))) * (c2 ** (q1 / (q2 - q1)))
            assert abs(Nst - 1.0 / (c1 * (gx ** q1))) / Nst < 1e-12
            gxf = (c1f / c2f) ** (1.0 / (q2f - 1.25))
            Nstf = (c1f ** (-q2f / (q2f - 1.25))) * (c2f ** (1.25 / (q2f - 1.25)))
            dll_125 = max(0.0, 2.0 * (rx125.fun - rf.fun))
            dll_167 = max(0.0, 2.0 * (rx167.fun - rf.fun))
            two_pop_store[(T, mode)] = (c1, q1, c2, q2, gx, Nst, c1f, c2f, q2f, gxf, Nstf, dll_125, dll_167)

            print(f"    2D nom T_p={T:.2f} [{mode:2s}] free  : c1={c1:.3e}, q1={q1:.3f}+/-{se_q1:.3f} (th={q1-1:+.3f}), "
                  f"c2={c2:.3e}, q2={q2:.2f}+/-{se_q2:.2f} -> g_x={gx:.4f}, N*={Nst:.0f} "
                  f"[exp_c1={-q2/(q2-q1):.3f}, exp_c2={q1/(q2-q1):.3f}]")
            print(f"                   [{mode:2s}] q1=5/4: c1={c1f:.3e}, c2={c2f:.3e}, q2={q2f:.2f} -> "
                  f"g_x={gxf:.4f}, N*={Nstf:.0f}, 2dLL(q1=5/4)={dll_125:.2f}, 2dLL(q1=5/3)={dll_167:.2f}")
            if mode == "+" and T in (0.08, 0.06):
                for N_chk in Ns:
                    pred, _ = quad(lambda g: math.exp(-N_chk * (c1 * g ** q1 + c2 * g ** q2)), 0.0, 0.25, epsabs=1e-10)
                    obs = float(np.mean(d2[T][N_chk]["gp"]))
                    assert abs(pred - obs) / obs < 0.04

    assert two_pop_store[(0.08, "+")][11] > 10.0
    assert two_pop_store[(0.08, "+-")][11] > 11.0
    c2_ratio_free = two_pop_store[(0.06, "+")][2] / two_pop_store[(0.08, "+")][2]
    c2_ratio_fix = two_pop_store[(0.06, "+")][7] / two_pop_store[(0.08, "+")][7]
    Nst_ratio_free = two_pop_store[(0.06, "+")][5] / two_pop_store[(0.08, "+")][5]
    Nst_ratio_fix = two_pop_store[(0.06, "+")][10] / two_pop_store[(0.08, "+")][10]
    arr_factor = math.exp(0.3866 * (1.0 / 0.06 - 1.0 / 0.08))
    assert c2_ratio_free > 5.0 and c2_ratio_fix > 4.0 and Nst_ratio_free > 8.0
    print(f"    Prop 3 nom T_p=0.08 -> 0.06 scaling check (+ shear):")
    print(f"      c2(0.06)/c2(0.08) = {c2_ratio_free:.2f}x (free), {c2_ratio_fix:.2f}x (q1=5/4)")
    print(f"      N*(0.06)/N*(0.08) = {Nst_ratio_free:.2f}x (free), {Nst_ratio_fix:.2f}x (q1=5/4) vs naive exp(E_nom*Delta(1/T)) = {arr_factor:.2f}x")

    for fq1, fq2 in ((1.00, 4.5), (1.25, 4.5)):
        vals_f = {}
        for T in (0.08, 0.06):
            Ns = sorted([N for N in d2[T] if N >= 128])
            g_all = np.concatenate([d2[T][N]["gp"] for N in Ns])
            N_all = np.concatenate([np.full(len(d2[T][N]["gp"]), float(N)) for N in Ns])
            def nll_fq(p):
                c1, c2 = math.exp(p[0]), math.exp(p[1])
                h = c1 * (g_all ** fq1) + c2 * (g_all ** fq2)
                hp = c1 * fq1 * (g_all ** (fq1 - 1.0)) + c2 * fq2 * (g_all ** (fq2 - 1.0))
                return -float(np.sum(np.log(N_all * hp) - N_all * h))
            r = minimize(nll_fq, [math.log(0.01), math.log(500.0)], method="Nelder-Mead", options={"maxiter": 8000})
            c1, c2 = math.exp(r.x[0]), math.exp(r.x[1])
            Nst = (c1 ** (-fq2 / (fq2 - fq1))) * (c2 ** (fq1 / (fq2 - fq1)))
            vals_f[T] = (c1, c2, Nst)
        print(f"      Fixed (q1={fq1:.2f}, q2={fq2:.1f}): c1_08/c1_06={vals_f[0.08][0]/vals_f[0.06][0]:.2f}, "
              f"c2_06/c2_08={vals_f[0.06][1]/vals_f[0.08][1]:.2f}, N*_06/N*_08={vals_f[0.06][2]/vals_f[0.08][2]:.2f} "
              f"(N*: {vals_f[0.08][2]:.0f} -> {vals_f[0.06][2]:.0f})")

    # --- 4F. Table 6: 3D Ensemble Summary & Effective Slopes ---
    print("\n  --- TABLE 6: 3D Ensemble Summary (Ninarello-Berthier-Coslovich 2017 potential, rho=1.0) ---")
    for T in sorted(d3.keys(), reverse=True):
        Ns = sorted(d3[T].keys())
        eis3 = [float(np.mean(d3[T][N]["ei"])) for N in Ns]
        e3_pool = float(np.mean(np.concatenate([d3[T][N]["ei"] for N in Ns])))
        means, ses = [], []
        print(f"  3D nom T_p = {T:.2f} (pooled e_IS = {e3_pool:.5f}, cross-N span = {max(eis3)-min(eis3):.5f}):")
        for N in Ns:
            rec = d3[T][N]
            gv = rec["gp"][rec["fp"]]
            mn = float(np.mean(gv))
            se = float(np.std(gv, ddof=1) / math.sqrt(len(gv)))
            means.append(mn); ses.append(se)
            print(f"    N={N:4d} M={len(rec['gp']):3d} f+={int(np.sum(rec['fp'])):3d} f-={int(np.sum(rec['fm'])):3d} "
                  f"e_IS={np.mean(rec['ei']):.5f} <g1+>={mn:.5f}+/-{se:.5f} med={np.median(gv):.5f} min={np.min(gv):.5f}")
        betas = []
        for i in range(len(Ns) - 1):
            b = -math.log(means[i + 1] / means[i]) / math.log(Ns[i + 1] / Ns[i])
            sb = math.sqrt((ses[i] / means[i]) ** 2 + (ses[i + 1] / means[i + 1]) ** 2) / math.log(Ns[i + 1] / Ns[i])
            betas.append(f"{Ns[i]}->{Ns[i+1]}:{b:.3f}+/-{sb:.3f}")
        print("    beta_eff: " + ", ".join(betas))
    for g in (0.005, 0.010, 0.020, 0.030):
        _, hlo, _, _, _, pvp = test_N_homogeneity({N: d3[0.08][N]["gp"] for N in [128, 256, 512]}, g)
        _, _, _, _, _, pvpm = test_N_homogeneity({N: np.minimum(d3[0.08][N]["gp"], d3[0.08][N]["gm"]) for N in [128, 256, 512]}, g)
        assert hlo > 1.5e-4 and pvp > 0.20 and pvpm > 0.11


def main():
    t0 = time.time()
    arch = load_archive()
    run_suite_1()
    run_suite_2()
    run_suite_3(arch)
    run_suite_4(arch)
    print("\n" + "=" * 100)
    print(f"ALL 4 VERIFICATION SUITES PASSED WITH ZERO FAILURES in {time.time() - t0:.2f}s.")
    print("=" * 100)


_ARCHIVE_B85 = """
{Wp48S^xk9=GL@E0stWa8~^|S5YJf5;x07r{#^hl61-
q3Zsr8L*|>e8n(Oov@!tRe&v(}*NRNIu#|>~HRA#IB$VR1raPXXvB3#ocokk@!rp~6^kiylA0xz+LsX@#V4^g6e70@TGYLmA)KE^
I;YrRAxs5Kob&M;aFd;1o#sEh5l5S=Tv(e3Jb`ba3utMRbiBy)tt&UFL+?1=T#A}Y6-
uN9!5*j$qVlc#Agmvh@1{fys<%3T+`^{HgPit$OK!N~>-YJ{(GOq-SQ=6#J~`;W>Auah)#r$#d!=`QJZc-
7E(qMs7jm+hm?Z$&Uyc+4RwNKwFJKW<aEV~1#Cr!Yy|K;l7Wq!oE)ZZ!N^D}R_!WOG%xA?lkytJ#m3-*3OQaWeFe6P}Ikgr2-
i<XoLHs>Kkh)_Hj?r2E*a!X6;VWsme|iO`?&S<>7<^s;ok`)t96hy~G@gP=3eb1YNzy?&SXn>NX;UtyeRztEcx@N9`ND_fy&TU6X
b6WxsSPq9`mnMMX#v|&Py0_en<$jEsGs1c>E*y+sqNj*c^9_wWaCb_BG3Yu`kys*mDBDaR+&K6+a#vivUiw1=d|5EK(YR}XUiv=6
c>Y&u(_r|PCR$87|jg6`QO+4#>;aAnA!8HdB7c@yVBNI$M96NpR>i@^tT>QE@B{_L)2x~@!yR~dWW4OFx>l0|_ZUS@Crmtq>russ
#B*(h87SVZjbis``jNKjUIbNfHJ!Jl13*Q9033x(y2(bo98AGE2v-
PNbmk<5|zXIEZA+A$wj$5Wi1+RBTPNs&Sr3&uT5;%_r60f1%2-
bg*=!v;nvAFDKyA;Lc`bpC)gkN5`5x@N#xX|da4yKHk>^4E+IPdM3<WXda{=&#30ApJ~gcep?iBfQ3c-
biMqrGMjA+{Q+qr|?g5WFfwX#VfBJAsNrI1vUDa0?>L>#z+wZah2BUB|)`F|ODL2OdsEt6b-V(Sx3+Ku9+O21=HSF(8J&uU-
G(5uc^)J}u&MMsDl+@mP`*ea6tkn{@E;+nmb6Hb&hecSYf(3{5Y5@9RnS<JxSSgsEJeZa^l6^4iu7*QsTm=SRV|G5p*fp~kS;e!n
5?ijsrM?s*NH*iQXP<*qt|uR)o%)_h=Ol!Qo=`tsYlS9fOxYUL`v16%*Zi=RT&?2z&hb=SRk7XkDgaQSnMh<a6Y;{L#qsg5YsTQX
uWaTnuQdSH_W1*%<Mv3AoVQKmRBK{36J)P&och@BmF=1Kn_0qJz6z4$71#y)|#2~!X_tM89^gCv{9I4|Qe^<_)*G@@f?^-
fVyn@1AnNTda?sIWD;$+cpi6bi&@B7a8ILAV2@YAYpw2>$}`d?3eX-GQD?2Ev&gq~^T$xCCR%d&6(VM{8t{*++Hl??O(*z>3;h?8
Rzaua8@X4MUmhRFN39ku`8Pkp&R$tAjuT^j^=axOxX{>t<}V+-
R9WDg+tjYxxs{taV~<{yvN`p|n6Gd&K%pwdVGAtOz#y9vO*E*u)ID+nPHAS04@X<h@3@lOvT}$iq*@Ziv_yv3BQGl=e(W`(#*_!}
uV?P6P(d+I2)vtCr(1DY8i8xHa6@{p(6<V9IYIa_Rm-s^&{?YavYVEs?wSfWDGQA9eU<I?p1C1$%XafvhJO-
<&m_y<CN$t^wl5ZDa=C0{e@Vkfks6EkRGFe<BPfT#d|b7sWc^1FvsRD|RLR+wuCqi<z<p^A`GH!oU1?`!v#E9X`#NluxbV_Kkyt4
H`ISow9F;kXe%6%mBw52b-
IBMrdGdq#06!zYHAEBq(6js9){_i@a=DJeQkGyD0B{_8V2TV;9we;L4DzTKrB4$90=JIuIWedVYg2I@X|(`x}DNr^CTuk)kv{&~z
#>(8+o+Ep{t|;X&1m4B7~rE9mZU1#^h&^C|FPsMW&4%3wN5aLj*_p+`yFPL*>igaMz+>1u<Zr20DgE@{yAUpi=}bm^Al=nL@clPC
Qf30j;4!j??l2(@04p%7DOl)D*QHgUk=8TH|~XzG(_WZdJs=XCNWEt9=;76z_uZOF2+cj&#+>z&Eo*7ChEq*Rruhq$sE&BZJ^6xB
RDjMU1A^}M{gZ`|12ZWtcLk{R5J&1eJ1;#JpNk5An_&-
C6ZHzJY4@8<4Fr@?AnIn_#Orqzuvrsa#4lj2yW%EZC1=eaV5V9gqd7@{&ea`J4gEvQfu*W#qMR+_c(BO0&Cndt_G9bWEP(|M7G&p
q`Qo`M$gL_dL8HK`HIu6jvwP7y**crQ0;Pi+Hr^JL+#%Y2t9g~F{sSEY{-
x?Q7iZss5T@d6NY<A1y)XWNOYU(dM9WDt;K+Zf}r1yf~`+n(MGL?9#GRsT6HX{l^NOd!JXq7QD%q_c|h#5@-}OPl)Vrl}-
)@fc1zK+<#xewCK@c(IwLf~KYZ1$Y0v&ry>7wy#dFP1vw)%k%A3x-hpAyKSJ4Jfgj-_S>T<`k3Beg=Y>M(oK0sb<c3oS?T|rIX8u
?I5TO?CSjWfLSw|b_$M7lXUx~{0HXK*N*B3-
DfO3@MT@xuQ~guFX;u}u9E4DOjWcm_HJL_Lp#~bpNM5Hk=*^%_8t!{DBN`u~d!(q3LV)!$n9pZ?yUGeW0eo8^doTh-
Z|}9nwmWJy!=9!>hd;uWKCdKc{`Pq<neE6VgeSHLnday7YZTJnK1EHhw=s&05S3ct4nNUMn<rm4&Wp_Nw8pGZ9F0gnj9y>i(x^-
;h_=k1L3w;eku=E(2X&LL0|?p56HS#^BkR6dEL+Lbn}p`R)H<|Z25ZhFc}WNBuD1g9>ynh8ryBsolVaav@^jj4!HP$oN_OeiSvF7
+V)XgZq3?mFC+TwqwQvq1p&D*tu)1_q2UH4);4WQBI5?$|+o3SLEPEKIgeadTd*ZjxhS`MaZ*#7zkl)!jyRMI8|6X`vnXPn5I)Z&
eVlD8xOB!`=$@v<M&!2hHkeF<JYZZoU^~Q7l>k3V_=D?V{XMCpnW_9Gy4#jzA{BU?6c%k^_pK$bvzc*jj*+q#Vk(z7XdrzNK(Vkb
fP;tBbq7j+kghW-
s73rwl4&|S5oMHyS^nz8YL!(h7&8N9hR+kBfJ91;=mJE?G3Vz3L^Xj1nr=E}EBOTO9c>w1XRM*Te$m+K~4J3c~<UG+njhWL>w|_9
Y6MG?TR6GpU+qd%RFDMi`nPm#_1-;}H4y~W3nm_UAH#D>5-f5G<SQwU{Bcm;Go#Irht>!vD-HkZUFf!xC(FF&-
h4A4<V0X_V26#@STymV?-VCXZ^zyVgK~qr`qnMZ?U1H$Yipf9k_GbiFf9CdV$kU&-Z0VcITc2GQeIU{X(chqMhO!%-
vdRI6?TGpPDLz0BwW~6R1`u3c&A39@>@f_nFi5fJsAZan4qw!D%-xnFb^b*nc|)Qcn`UY4y%~9udOe85mU?kM%{O-
auH$DBOj1tcf>hum>6L}MutC7y5NcN1)P&vw27$th;aT}Np(jcmtfoy-gia+%0MqNc>{pE>CZgk^rU$5lGOC?zN)|;bYUQC7ix~G
_26}w&XxX9+Pl2SLczq`DYbjudj&y{OV<8EAS;9^qpbcVsla(iHYs!57?25$kI%rFeG3L~~AV~T%k+xdKstKRcZ(C9Eyc2k`Cybo
6Gt*P<&2zBz&U7teIUErfzF}9?ggDdNcW8%GA`9ME=DbdCMpoC3B)3uMo)uvIHPL$Ol-gqk7qaVNH8ma+C;11JQ9LD}`o{{PP5h#
FfBp@mg~q0w0LQGWY)HbZcx<}6cI?sGX{WQi#pB^kZ4WfLVq%*)A$ora?o{`JI#iU*!zzL0S?Xl!be{nHi)(3rZ8d*+M0RZ=FoSD
cJhXhBkz-QhQfkjU{pn^(^}?k4;W^!;g-_(cj#2Z7ZCQ;klwEV+T<DCHdw%?3l7;Rck0qJ}ZeD$DXR|L!-
~IQvux@LSy(NKcKE7xiPC0eJ_NZ>_HLNQ{p_P&*HymMH{}Xma28Ch0q0yIwZE{Kk_)omIg;(Eo!1^KJswDU+xh1WGH023z?6Kyde
8;gZ+{#}GiGm)-tp~pEmg47ujhl92t=LE7(B*6->OxRp^M9BiB5AeX9R=rkClsI3+Sb&tK*QQ-ROjClYWbIz6-
UOEk|hv*3Z{}KZ^XdhXd@WM;*dxQ=NC@Xy^OICIVM+~NE*hxWff)xj<fzkAsf=<B@QuDi^<1Fmg{9D<km{kVCgH*qFUa^23Iu+)9
dpLgVDhSCn%{<l8Q;?ZgWTQJFX|U=0}Hchb`V&;vTQH+-3$nrWxUnPXWbz@~G<GQZuMKJ@*5kZd~N~R40jY#`-<bhS`-
h4X^K)b9-migB_<NT)Q!W>s>VMDIP1T8(lbd)cUn(QcrE)4vITi!{!WUNpR=XB;WHu`7DkS{+jq7gusn?{4D$r#XN9MdBA3$-
ZDdZ(rnP(@hh@tE7pi3+TE4d7nNsHL%=J*T7*O#IGmCfI!8^2qAb|Kt~~@R97aUn_gY<(ecvl*c}a5I3#$<=$N$V5G3`Iqo}|#G@
RTOa>W$=7ih_jG*}Q5jJ{twJ@E5b~Qg$8Uzor%qEwO&t$~ZalRe!d+al4SHZ`%a3y4`!){FMg^)FxUO463gK<6YNkIHuN1#b)r@q
eP(abuB9M2lPQT6?8ADxdqS1*t);+Vv2l+RbM}GS2E~_8rXU39bK;cB6wA6WUpofAK9j(ekAR*T5=?gPvLMctm+79p+o-
w<9Y~N7LZqNb<p9Y1xDtY=N%0;;;lkd%Qym;3Ss`13T5hVEc7*@sZ0r{yFcfN2^_Ln`5u3?v(So}Wjy&<MEYrm3U9n2((XVF`1b*
79Xm1F1Nj$z5a20-v|Xppo>X74(5`aRS4$1TMT;J7-myClDV$Sk^7wS*;ES-HZlJ`yJpN5c)NSY(m<$-G%g9P23E-
P@p=e)8fUNn6TsA4-Bce;$Ay)D5NrK-
?yC2glSv)?zG#RQdZwP<46WZfIo28Ci)ueL(AN$LM=+*VG&f!fh$_bi$6~LsDtE{C^NQ_JqOYWT>fSnR{dsW)%@>S!X!sj^ki{T@
<!?=QX?Z9@-9}+5C56(r?-?xsQ&bKIHI+V-nFqpD?teMY!SwZDImgevoaRntjO5{)nG8tw4EEg;2MlAsCTNU-sScZr~Y<rBKsEVj
k()CV5MW>!+k``<a!RUx~X7mW^)n5!Sq<@tL*5jxUVJ1{*pkHF}#DV^~>7+)=iCU^x7M#fDo+0Zd1iQ}3?xAok6G=Z(?>0!VOF!l
%uFDa9iZ|&0*HjB!c<Ond@o`Vr<f)LNz(w#K_0tfxTYtDf!so5kF4x9mV1zUMOl*7h;B9MzDAW}&L}273zIUDxGbi54gbZRQrib^
9;n_4<+zhp^OqqA!l<4!j^5#OF33*iPFLY2rp&2{p2zCI4t-d)3g0dxFq=*qUEK!VK(m3J-zXeAThiXVI)7Rk6cMeNc-
(R8RHHRwEI0(7eBsv}K5X*7IvEpr{f*Lg3Wh&&L2uYmReYbW%*Q|j9J{!nhnD@_C6_m=Mos@SWVUX<aPk2GuZ$qf*gMGRVE_8<W8
1hU+!(!)KL7jhePt}_N3pl<wzg`5<VOHE!8^3>*9X@F=!OK)<ak4`ElkcRhv|7ROBuHFPmeiFSBcq_DJMCDa9nw^G-u0&-
q(t6LW-
I0IsliaFUI7GL>7CD{%%4>?Nc%Bm=Nln7bai$(M+@RD<0^|31!4rS^dMjab3Y}Q+&DXLAEe>QW9X*MN`lMEGNmWeF7~^e#0+C*6s
F9>FQuRI<RlTeV!N_vtOhZqpwGXKxwZH#LcI*oonpx7nj`6au%N<Cb4_iVwJRrVVw79-n-
!N2(F=AD3a~Lem5fIiZT>79K!|ck3o)wP%V|7w%+W!wRuW~^>55>VSBt|)ewX*tY7Fj|_3As`2c;GODJDM>U$<4GEd<smjdxxFU0
b>Xp@<ldS#B?^8?jE4!Dq%y?{_S1(8Y!3>-*`A51N{y=^JJtC-
1&z+U(9fZL2U2>4%#8n{gEUPE^jz=ai5S@;9%L8Q_&W=y^3im!C|tVu+DBgJ}^vM>NuzB0;)m!E?%VKVX95YZroaVV@H=PIZiWE;
}hP$0h@r*9Kcrh9Tc;Ut0A<=_5E*Uvy&6Mx*HUbP{eTw!RMsIhL_{Ff!ip>I-
Y+Iza8EWpVDErJo>R=qnS@>Z1LrBzO?XtX_q;JLP5Uy{2?eH>%iv>{!+^#Zo{)6RRJ7K0bV<-0&rfQBemo-
T(~obwtieu*3@bcl&2K7(v<KN&G!LL1g!<<=DqjSTi<yTT<vZp<FwmAdY!5D=ZUcE>Mp$fYpZHJDuxKHjH4g1{er3cVcXHWHa%8B
|Rv!1eo09#FCO)YWH5%OvpHhjT};k|Kv-pEJo2>t|0uH&sV4JSP7#3=UF~~{BVf7Z5`Nf*{d`S_KaRBv=gj<Iourfs`(X~#Y@_$u
S=>$KZ~{;Nr5ZDm~@Mjq6B_^;Z>Bolutunl?Oh<JHKN&bnx7ae-hP_SGX#O0$Iv_Lax%X;hIE&XU;)XO?bI9>S@oM%|)r=ddh81g
<c?+Q5I0E`vwe{bMpcfe7l}#w`MqI@~JC4sPe6*QdlUfKF%|D)cAfoSRlXTfh#`F9C7Ltm`~eiraVjp&v@v9h`6nMt(@(FU}4bIP
#{ylg&%1Lp(Y2MHCTD9>ZwY6&!-CX-jMW_3?y(f<;VDG$4;vK9>_qbn^M+TH0gJt9+J0D5jl7PaobIFEBE50zVKzH!&Mr(e5cxaq
D?9S)L&w!A&8j8^&G1-^n|-U{VLfeL!(-DJ7vKyoK5DiHQdlLz-
f!F6Cv=OsCh~_N()CEL>T?w{^D3l#rZL9%lcJaZNK>EzZo}Gs>0nF=dpo>b#p3V!Yw-hu)kV6tgo-
s&8L)7K`WqkfNL4=l=s+9UKfg6M3CkcFz^+sJ3JFzL`{$MO+&%gH_e1jwwD9){gj;KRydTKmd?sV#Q6rbZ4RTWuK!Jsy8&N~MqAz
jRj=y+JORy|H+{LLRVw%&y?#H7foI4UJ?jBM|JAe*TEnn{2t1N0B>Im{RcO8M<@~}l%C*cw>>joJs<<*ffzLX-=|1-
6dXmieW;D(7mbL#xROoXesjy$nnTSn?9t+|+4hi%BvB!IF5WJL2^Gv66X#{!(@KgnHDmgo4FvMJd_=nuo%ejOk_ZvRov?s(gDOwl
iq0^ms?ZJYl|Mc&jJ;zeky&J27Q09!$`LJwCdjSyt;cNbzN|xAn{}psu&{ncxQxc$B)BT&n3MJ+nW~<FMA+E|fde6xYWHwWK8_i2
6kQjg)!dsY{S}1ma-J4O6?81s<hZa|_&1Gz4s87KQ+8S4^eD^nE-PUvGNn0I|Gm<Xre}a&6GFb&48FT$6ZylLAkHu#(rb=C8fS<l
k)I8Ny9ta_vt1VVerQNia`>o{{W`sDG6AXXsQL(8F+jrCJV258nc{B&3&%I{0GME!wERi&y-sx${YI{ex&b={lRRXMkL_Jc-hO|a
K&-S#e@oZdb6xRQ{g(s#0M0192C`gSMyAhU1ZmKl%M3KpczrYGd!5b3GF<A7S4%CP-|A1y`;=-
cO#^>;9ek_H+Qd8A$uMQClm?Hcf${j4<FQg0JnV;XWIJ4-
RVWn!$+n%nV7GQJN`3YiN_rEmSN}=joMHxC;#z(HV1$F6FLP32#iaTHSN-
^=7w1XtXYA41W$@H5dZhW!Zh_oM8$9m8EmK38g_Q6}A-
;|~}MmPu>cY__tg54zg_~h@c`Kiv=QZD%`oC@9B8W`fsvcOs8kNF(lk6~ok$4xVSnG`V<$)LJ}qDy3&-
7QD)DmibPG;M|1vv+^nsmkwTr}W!##OJYC(&|%|NEb<rjT!eNOD=EpT<W{rTbPsL!4a-
=@);8D!U(R~u=BBhoA(2}{+vEDFE!;+NIM~7@?(w~yvM!QYbr*Z9;1~3djxp0sBjkK+N3hR=HA3C{mQ0EB?w_ycrU<pIi_-we;&b
0%Xpyk_)AodFSU;43vq34&jTopE%|Kiq!U^>X99UHiP(U>j=}5Db51f8{EN*6l;zPkHYbW@iaF6#5g6T97Y%1aOrEI*W9F>Dt$@~
TxcCaLLCsnQ<UBfT{veNLbJ0Oxp~oEKFpxgqwd>OUFr>|~L4b$La{jBmOg8nWpw~!szDg-~k^*%bsi?icx>oV-
^k~0`+jZv+LqXiCx|1Lbrm5xzeWOje>~|-Ij38)vmRPUQu4!QK=&M`iG&Q(IqJ(ZBo<+ymm4(LW-XdBPV-
e~oU$?G87OSI%ppd0fzCj1i^I4VjQzcy7qfVtKG#XA~b77da!s_$VqLPnU=pOfNb*gmxK{;kN2MOFj13>2Lz(rU@e<BYy*t$dO&z
~y973gX$r2FEdF5hc1x>GuCNx<?+x^y*nYC#yriHpr)`MTAEmgwBxq^o53yu1tKXH8sq3NlZpb5Z(MDwWT5_B^FiM2@z`pXFjdPE
L4Tv=V0rnL4(a4$+w!u>tk&{Rp5obbn_d=(Z<v1C}1GV9zqUYk&4tLMM<=c~7Kfm6<p31Q)&|kL;4A$GM(Rvt9{QM82m?Neo$4hb
D}`fF=UotT8NzG^forcMTy#0Byob3n?PScQaRQUVamWcOTtOnSP@uZ;QcveXmeVIx~7<Q61E<gx%xON!BwZ_VXU6k$DT2mYX0~%<
JUNl(4G?{#@Y1aa*YlIR+*^2!MhWUAKcH!CnXm_1!x9Et0akCi<hIv!=|Z4_d~s*zPih&LKL-
bWwo#_7I;#*d6Yp^ly|C&?E0GZV{G(J=Nxu1hAK-_Ytoniw0E@&KcN5oumAiX*RNrf1-
l30hfdUifUDZRZV1$@G~ChCjbOCn>DeMmQrx`wkR<XS@oXxfyd+7u&n3b7%TcZceCg~S;h5L*i>C~5oPuNMZ-
%BZZae=rxh)~jB$+CTDRs#p5^QreXgP8UQ14Ry5A97JOz(h&>j#;IVOF1-~))WHDh3U6}6Y$pD5-
^3a@ebp%LkU+VeA@EC0TY76TFwWIlxrvv`+z$G0Vf!-
qsF6XvOA$GSYYHBedOHf2Dd2eO1+2Q;Jt^_che%l&xQIo&<2=SKwPV_6w_EcFSZjIfX^E;U<(q6$bRU~g1_HDO!*m}3yX-
4$+5klg#2{mlQdk$+K#h1&Q%A{S}}iV9x|Fl@O?tHmn|<R<qZ`ooAG-
<|Fn5W_iBlNVk6_|6P$<9nP`6?Q#|jL%b%OxqtrB$Jz(g8?NjpdvgH<9K+r1Tl*Tsg2gtbw6xPxC6zF#(JETNFkrBepe`X6{}RZ@
v_egxjNh~F`__`6+q0&#U=XAB2m+}l+2hP=I!PibFSPp>fYxo_gT{B#9*YqY{#iUe?=~k+Jvc*`>9K?K0|^0k3RxHGuA(ax^%sfv
$cUp6C8PPAm927q1mzlVfZXtxuV|IrAm?AkK0qPV*yW%CghbA*bR|D#|%FHhqNnr>5d>uEyG}cFw|M~Ip7?oBJzxP;l0xKm|XpGq
%BoYd)_D9YqYE5)KVC>3t`5Q3OXQC_{7_G$x6{+4id#O5^YVrQ<u=qll6F1@pNV4#WZXCd`qfUqZ;Pk*j-
=eH;h@HSx&&!>~`52Tu^n0r-I*4`6?o(6DbV;To7>}LMkO>BiEBVbjC96FV+CIDUKFL0pct=`zmow6A0Fig1-
ck5%^pbip>%VPKCBDnLRSV1R_thO}v|v9|$K3J&<@rAeaDkV(JYTN`BXSGrLd90^k3QH363>a6jxfr48t<j_`z~Wmty#VIp8+a)H
fRoWD?8!vid|=B?)6EU2qChL97tr#-4lG#N%cPeq2@S?(I-
4v=*bz4XfJsaRQav1;P0(n(z$+{`A4<UFk$n=kY8r!)TSixzU^n8$3mS^MNkk?@{F3^Vf08VVqKv(z2gbmjEg%4&e*HE}?bwm*oR
npS|R)#$jLj7iEw;bdroP03eM7_G4_0;4|uQ?6|}rlbY@BRxekt)x;WD$}xdGvsuzHngxGE(=@2?9!q@B6c)@63KQLHg}FnUoI15
q=b<tSHahsZ-gYJ;{HHZPEOG8hDWiJEVEKqY4xnlI1i-&3k6wI<T<WhFOeG$GvC-
n10q%Wqu}P<2iOaH*iQ((u%KfFYt`i&ViGeD$RObvBwkewF($k_<jIHeLs_Y*x8IB^r0#9x=n9{@86mx=bFZ7Qg|My0qJZMSi|S#
;E1JF(u{Z^SnxB%1Wzojz?2YD*J*{jZ5jKC-VJo+HdM7a?yH^3rsHLr#*bx`2OcZqNxlNn<CuLBNmt8kr!ITeEWL_mW=>~x~Ft|f
XE#8=y?^7<K6m9GTu*ku#l1K*WFd~eT&oseBhQc2E6AZA=PeGA#zo=U~6J6fz1p2<9p}3@k%*XmImz&GsKguIbMNSG_YnO*lnJ1}
b9O0@Ln+1Q~XFBoNRFlA}g8PUTV~JwgrY(UXKXAlvc@%XtKCE))r)bNu*>aK*ru|?wHuI!#N)A*_UWb{AV6A@#22~;7J}A2G_OgU
*ZU3?!=<88u^>uOChm9<4nb7N%Wa%&|J1Q0OegNRB(7ZYgzK{IWLg^V<nBPYzq}$onvl+17!Mm)M^b*9;>5}?tN#S@U5PRK0HP>J
5Ui9Lp4$-lc#`;6+Ezb@`lW(*1>^-`EvjJbV6y@;P7(ra=^-
p~=2A6%wi7c6~KQI?hj_9F6=#zI3MoSPWEM5a;W=||_``Y8Y@T8=GA^#u=cM}0Yn(uCc?v(rs@9UIfy`RDp7jYw8wCb%#=AIaP{s
^IS`@TIk`kkl@%f~HQ0zRokstQ+39&hSC0;63$2V4tgTQjtEQ`f(p7FCaezE6=}Qwob9r-
Yzh;#^Qsl0yJ(>^H`hHm+d#7ALJ|aBsuakT+G8rSyQeX5Wvo6_Wl&_gkyf5n7G}lJu}}>8>=4!G3q8p{|pS$(Y!Z4l=&a`p{46u5
1`Pt|6KCIOjGk%}p-
Iq>F;;!U5;H^eJL<aDChO`iao4hd8b8r&3JUa6X*0#jf}TIIUgO_uJxDexKdl)H>wula2@Gs#{4}IXB<uLo<b`9rWAl>r!gfb5#{
N$$ODwS^hJhc1X4ALTh5L(FwQ%X2h|pXc{6)i78gl?MZucA}va4I*vTBgu|s1wb>4|<Xm!2>jaL#vWx=neydd1b`$c35<*ROHyh|
F-KT=Pw7S3)U<aByLKSH-nWelGXCgnyu+1|@qzirCnXa;TDC2WVaV|PkN8zjWV!VTRp`SFGZant3|1-
3g5WP?oXwIozBv%aILIbF8PUOF~Cy(TCleRWMkHulA+zHJ6Ip9{T>VQYHgt6yf<T9m87^Zil%~$6&dc0hQ3lgxjqgv1#n46(F_3s
7pSM`Kv5i5vAMC!)8;9mlY=3uDo<u}orVunAJ2kq>zh`1o?Vus9hl%P5#akefEe|Gp{xk-
*1#kWfj7mS9+E!k#k<pE*AYMVC8WpT3P7O(*S>rJ9wX~r9J0_}jTJ=lDp#Nf~05}Q{zr8r2kM<T83<9BI<^|IlbVeRxROrlJs{F(
moBz%zmM=!nq=<+(x;f{mm&L;Zsm&&Zgf}ZV|%Jc}xiWe$g6(OHLo*S*X=6K6X^Sew9_b!3CC6GA}Qhut+qQmh5#_KabUPCkjd>O
sdRy{!xp!;rV{qW3@*^Wkh+XOAlW-mG#%x-
!Ld4xPw`G@Ny2UZ1kK^F@y##8<b@c7m2$8|b&t!gekoCg$$`r0vQFIkDmjf?(W_W3a2+915(`7#>+m7F9ZiW<&zt~l)wVym5KfY#
hHR-Pb7yWRgwyd33JR;nd(=cIDr-Y-_ah@y@~stCp*;;8TEAgPoNcO=q%AH(YSLnGt6FhP`b*+v<}`Kh>hYABU<?NnGNBG%onALl
uRn-
h~^SYuq0%Y<nkIpDJ2l}l!3YPzKYHXVt>+BWaXS;RJATZp?disO~@;;7gJ^~V5|@h`V<hQ=%^XR~ExRGbc9wGSIFI$E!HFu#WSiB
R~dn{TcP*~03H*>0d`w{--Ac!xbhe4=4&RuKKhr4n$nT0{E@1Jc=tZ+j_`?e(w4-7q6_FgIWsSFO=5?ag%{s|aBih;S-
s*ekLQW>_ZBfBTk(1}UdYMn)od<Yiv@b$d>+@eS8m!Za-diUnZjw;RL7nVGgkbwB_%yLgqZoe3V(r)-
7mmy+g%Xs^~zCq5VQdA&CN4anYxf(%CIUUT)(J*#{Crp7!^UvZPnU`h+AmNsF@&Qry?4V3j<@l%__<^vpc7*cIi4dcv^xB9BpOQ;
L}`DMVAyG<(?qZcgP?Gw!{46O8$_=?75hdIqOj4kS?8pnYFhUJ80OQHI4Q4=duf97OZ=1hm(??af*h(m$-
X?z>;=RB+hIBl$4Gk|i-WY@kSN5KSWBqKd-iU{XTSzli{UB%>yDHUxL-NwN0uyVR5`jw0oZc$xH%zp{z(XD~I=YO4mTvryAFG~xo
L6#4`H6;ktuTnEh3!BBT4qNPOnZ(L?!c9yXHu?@B;kDw#)nDQ>CJfm;Toi0)nk;z5{TE@(W15GEq>87wTifLeL|v_H1{nHKu&z8z
3DJfB?g{RU!B7sr<d(qQsivnWnlqcLxfRJd))F$2>H|<bYl!#|R^1aoU4tP&mll7sf?ELo=#|v(yo>mQOi#?XhbFEc-
O{C|GlPfLZ7`)8UKPSu+c)XhG5Og`xkp>E!f!X+0adl_sl#NbB0k6s)jV-
3OT1D2WTx}LFpue?ffAod(ire*y5I@DOy<C!v=vUDg*{(d!~h2pzS*rma6SVFYowr23MyTFG-;nZ0*8|3$p!yGX}A;D<6_iKhP-t
_T~ix*)F_Bp^yxCFq8f?Xl<j|!2jHiRLKKH$U*oOoKNzb-H*Gw|^Ur5rObryan)K-
Be&TB#^G1$xiWccR5}lP4VQY|&sBNYc{4azPyNseVA3xxHkBfCcQF70}!mZI(s_#06z*R}2=sVl)N3{gaD~5Nvm4kl)a3ArqpK$x
d#xpE-)vS~Jw1*On8uMS2&3IQXm3B|`=M8#P$L5lQ6QHx|i;mIm`{{>Hz+=Urb-
c@Zb!6Y<E<l)@gO>ZR2L{g}&SS$seB6ZWZz^_@2pQi^sb+TOkJJG!AMPB&(U$}GL9}1k1clAiYRFixtj}b1Tj@c@9_FDxU+^RgTh
L^9InQsT1V=Zm3MWz})Aw@$mrODz?!<l2`!iYO4Haa+8Z}l`Y^+NqNQ%V1EPR?R#E1^UN&7`ap#f>6>Pj(0_^-
s?MR__3BG=)`Cl|nKEJ{tgW(C7gn;+kLii*~|fJ*^`*zscPSQD(v7)RU7yec$PNc$QK+*UJU)D`VnKC>v_I2j8mYO~-j-
`cdPTa`4)sU@+YcgkN`T{hjl8t}nf(Axsz$DuuK2{WG+behoa{(SdVRU{CvnVEV#m;DpjXd|x4b%uIaeF3=4R_INqAEKPq4<)V+P
070bz;82*Z!Vq!&D6mpYG;5T##?4RBBVB)Ojp6JFTuy)K2>7TrepaYD447&HnWgDg|O`_9lJabRhzV()9+30dV*h=bw+|YjSB9A+
ASU}q_W!LrJd`j15x5OD`_Oqs!!&;;M{Csld9%b@WK^;G+v1dV<S&GUGaTNa$OVWV|Uo(N0k}*hS_6-
2<Rw(d3JI}<>Bl9UAvJBJSw_4UZ~m~@01eb19aYzVIS8==AT}-
R1<Pn3NE1*&2oW(7mS!#&;WMC<;8gmlsC~D*s&)7>hjeho%$qr!Il_FLlg193_r>L+_YWwl5jUoTmT^#AgY1VKlJ)jzHhu0vZkoK
NtLdyU*r)phtGD+1S?Z9q6|!PJS9zKoQUU=>|Pt`xnzGNR!v6s!J}#Q^CS^xs~K;w0LZ*a2&Si;pEiF4$C`y=1L9id0lB+t5_sHz
>}YEc>fl|t+yIVbnX&m&V8Y^Ty}*hpg>D%>;PMB!A2clN*I!2l8m3IMylMM+28qVcKBU_dO4w-
m5uR_1=1gP`2cutQ;}bHsTHM=I^WMb^#34p>^6NJcogOi1c0LV}NFWwuNuG@e)>Z?S83qMykg_1-
#N082@>%hm0SaJtOq9Q)SFofnsQXyyb(dpPr^Bmraj(Nm23-QqU7U;B5?rLygLYaOV-$F1*%@D{;EuC3bj-
4X1AL3warKkTZUuYwYTh_`tZmgT?QXoo!qdsq&;s-
Fu;o){RHyA6a`}=&69eZy8a>oPlvIMMjfDD1j43pX2JkealZh~d^8u}+7UmI3sI@&GoR+__<^wfJD27vY%-
%_GJ6cABN7b*}O3YHDc{;Upe^SXcY6Zw0?tBdFpxt>viFoa<O!ITxKLV>UFsz3Oy#$4PG5;`+JSSLXz+3hS{cj^%E{`^30=G>kXI
Y{XQzunM5bqrl^4Fcf4;NrTD?Y3Y9#W{RLMmPfLgy|w#?EWIYbRY9)4b+IKa0sp6~AiKI~3m7m}9KQ`ym>8lUL^OIs0d8k{(U_`W
*$RJr^R&S}C0Rb#8z-gM>2t)TByq@1e548CIY5^3MK(B0=t^0EUBn6l=dwVvS5=r*7i>PO~$U8eE@8D(jB)3~SS{K-
bp6Xmvs7Mi<>pfV|{~l8^5$N+ZxjS#o;Qp4=rIro9^ia>{!)O~??dC?!-}q_^>9vRh-
<pwWmj96%eQNW<d&T95!BS)<+f1TknxXs0BHfD6H{@(&qF7vIoBxmxgGnzIj2&R-
_`E^6i3CURz6dnR>M9n}4)Ry_pa{1=qK41h`=F#QE-%)?r`2U)&KBZTa^-w!}+Y`|<zVW-
o5E5d(^2&)=hIxf=U9<h=m+jB}OmgfMNn}qo;oq$P2DzZ;Dxm%iXF}}oA1)t-
hkflS|rD~UWhX_5NXisF8D6V}q9E$T2IOHB3)JZ{>T|g3m*~{^}8ILfDpMa(?xz(s9`t;-
=NnxjL@P4|S*b8%6C19sq%tv0rwlI_mYxyLxd3@!x+7|tIb~KFa`o7;4RNlLe<tM*ynkF)?wT_!ritU_Xi*m>UrBy$-
05SdeE@K?VpNUD3)V64Mm`7%@%UVrOZw#OfA;NWt$6~r<0ED+@%t&ARb9%q2VJ|XdUh9z#y#KMwyzHX#7(Yr#ZYrA62tze=7*gS<
yuKuNgLDRyZ*IX|{tFfR2!ar-BXo`vjKG_>)PuVELqxj)YaIs(!vJkObOl6k1)=x-
(@rL&`Le*{<n4X9gf%5bEaV+;V$cI<gMVjA{0LfqiieK~I>-
o!jaq|ye8)~drV2cQBi!5{1E+bL578=wV~F_KVR5f8dv(D>NRk}nP6_$PzZ@C{peo@GXfh*hQodW}KPrp}3%n{T_5n)!V{Rc>L?{
LOjFPgBoF~`MRv_WEpe5ne`8uRvy&dZlJ*(4>HOs)aRVf&C;xI~j+)P~7#rf&z<+u8;cF#I6yp$bfK85nhs3$W^R}w=c2))17cwW
n|7sOO03xmtmy69SK4Q$SJJB(~mCt&azoS@!w;ZmaKlqCOd2pw|Hj?rR=aApH$La`LeYD~uVT7cN6*Sz`5)6K30_2bBoQ;`+LD&I
=rUeXl7uXWIAog=?C2-
T&A*Mn|pCcC`%%h%LO97cJ4K&LX!REaHB6_VS?JOaqld=KHeOd}$R{sDF&Mgp!#sPNtR>pq;TU>B<SEbFL?>H;Y+0TGBR!ml(Wl6
1dsxvpt^9%2jKkK;5#Te;=g0ewSV*~uoP?Fm}awG%3<%Z$)_K-
%i(7w0<vJ7#h#Bz`VC9Kux1!#$<2JAPkJ_xt9=H93oxZoZ!wHOH#AS%M~P!GZHsT5rzwgr4DzL8bdzZSBl5{Q3?KFp~mD<O3et$v
^&zy0B5?SEg?_0k0|QijS`#6P`Q!W^X)D{V(~5Sge!6h=m^^NvbH}bRw=H+URV@VhNxzXN+X+Ct0Yu<K%8S#s~}fY3FzGpvk;)rG
eR%n4x-+Y?%wS7`}bJ0kaJEHY`$V_|r1Pm!;13EoVxI)ZbhSP-dJnZW`DNS}QzH%886>R=Q9N^OvE({PdpA^1?9u24XzSHw+?TgG
pYdZ}(&Y9U9Ibq78Lf*n4)dPO-r=aT;N)*PzhE#2P|#n3F@c-
V$LyYRmqO7b;e<8(ees6QLJj6(Oxxm(9H(AEJ{wadGk<2tD!wRk-
68E_SImN=q_2G@hk2!l*9$^SN0YLEeJb?Jc!*)GQL8<%%k0LQdEeDL{_;Uf<ODl2=D*t0tIJo%@K8`zi`_7s7$fw#ZeSMFNc6u!L
I<tg&F_%-
j;20QHziL$)4KDkpN!ExzMVQg!EER&(4i9A$Y#>_w+PSfu3*UJWfoVjs(R8@F~sQr^bg2`7IM^MiDyR0$RXeDUf549avMx(g`W#~
{C%+z#ZjR!Q?Fi#S2JOWo*6`7l)U6o%^-
D)AYmb%BA_l%LP%Rd_7H%R|V<SI)<emkF(v0l#h8;e6l<Eg!~cO9C8PD6UEUj%3tK*kV>)`g@Guu?$hCxH0D%5J$bR;ZJ-yORvxX
qI%ayi>?0Vhbeb*=X84hU9NCC20Ue~+=&dn!>I1zf8Ir=R`3m-
j0lq1$LKUnvGE{o;_;<>j?N`)?d*%PUILZ(R0PyREmbl)LsRd5xY^OGCDb(st>+!_6(SbvWRs5!5?J^`I4Gdl2V-
mMW+jfxflt`=RTlwn%F@x&c;q!1%Sw7Vp|^D7P{o@7p9;P8x{Tn|bNtR_;N!0X7~elsS)7+{USh%&5@xYBNZyZCSj&1#ws9C9to8
RK4s@{d;^f~2@yYWnYdKh{*3Batfn^KGu=m&bCgybHC`D}PlIC0|(+~Slw|H^Twk?N3`;sYmx<79aq7wVcbf_ISN@So2l&0f`3CK
q>`DB;3!EBHx;s)j0Q~!R;$_m|qvG3qOBZ+kyUty=@oV@iF(Xb3cfy8hjfie0oL#u9AxVK?CT=zGsKvXiOsyUnre0I3&<nIgwlH!
opv)l7?iwaYI94#vPhjVz_zplb$A@#zz>tM$uqZrgCWk-Ms7HuA)ocB?Bwmiw%+{9OL$L&WD55YU07n;H~mGb>qm=cb}zTxwcKLF
RB>~i1b8e}t)*E=69y(_ED2$vZ&{*)j;r1piMmHK=o@7|)+k7+Jkq+hm#tOy>(03Gj)+N<eHA*pfT0G?F3#(X5RyvCJwA6_T(C}7
W~ZnBRXxw<u9mP94N*C7ho{Q~0Ty<x5)S)~l3&*4VaK5Ouetj#fcXdugp*i>7qOS;`OYs;Xg1T12|1!dSr)m+%Ksfw?${^(r<+5;
Y(BTJueZp!SL0njOV7YoqTo#jnt&a8>u(vf}~VRK;ULW{}@lgcGGd&}cWk*p`ga&1O977kM3yr~P&<r_N+0foQ0Q<7CiFyCjFW}H
?$jbl10rQVPX(ug%_3A>nK$coBhxxEz<?bW?K@|i+pTuV+-
WG%Z)gL?*lkOWDx`(@2AvNd~FQ=+(mGy*@)hIhR)GzXgWt(QpheIgCT>kV{Ex%JqndM~|b!(7$5cjdn&bN#D$&sX5E_q&!7Swsft
!#yxl3PA8rSxLV<^!CoU=*;q6DDbF~&*Ad1MvSuacw0cWP84838`@tggu04M?$2qXQRuEmo7TFEZZYJCr!^Fbx{r{Y5<Xenh@k++
6H*&e0Z)hy6{Y#rBrvXHM_7URhshstnBWF*mef%@02|A8vr}CdT**3`NO(;c*8U}Z^moq}&<MTXYhax_>ow9Yo1-
53|Dw=pu9*=S2s~=Dn|Y$8q=4(T9{+0h>y6A~{-
sroIwkdk?QV;`c?kX_dw4*N9qh^Uq^@w?9;pt1zyXIbP(fW=#7G9f+LG8EpT)r~yJ?VE6`Ch{l8MwPF#U&*Lqs0{&|>Jlpd=lHn^
oxy?N=>3d;|~Ctxq?v3LWB6%*B`!j_n&&2^HPzQLWpvvRfi0Anz?^S@Wxkm?|!Fx&y=Pog#gw-tRB+^^rlxASEBdo#A4wMXbfV-g
D@2)jNR&qTjXS+d5<y7`B_3<cEs~lMuiehG?S-
g#sTsaW~CQqbku%T`grO+xjal{2Fb|$l=@YTYjb<J#(&BTLM8lk4`oJ&u+1s5lK=zz1+C!QlMwUh4oU$HNTj(MZhU^>6);@<qqeD
*aW_aGK=DQ)p2u)xWuyuOXk*kT!X|pq{GNx7Jn{EBi^4~z%G%f;k`0jv9jKu2dA99dHu|M(~rNgCv4)N$}y!%0Mv&r2qRC2X7>r*
14W4X15Dzxa^201JCzkPRB5se;93BzHT)}fhbZ#D;H?Fv@6k;Kg+TDfQ%SS#WJ3-
s9bFKAHCj+Mbwg!GoSWRF`1;TX$50dTi9Mn(pu^-
J1!izjAd>cI=Tx33k2(30x^>3A!iVOijE<!l{<;@m9b`LBEOEO8`U^ezG)qWnnL*Vk)MB2PiJ_Ad%EudT!#KE#y6v%vYSIxKmRt&
y0@x2NLqde}UaQGj{LtrVCx<$RG-=P)>UD&gyJ9ApnI*CpOci-TV`S9UNVeWdRn`76_Bt>?8>qv3pav+IKNJbz`1W&Bk~f&}+-
oI%5ov3ic=B^cIL*8b**r%4EG+s;MHd*LAIJx!=E5-
b9YYq|n@>v3=mpOUe_4q9_>QI2S;{TXQ0j~G8d$oMUpV+wX8X@AZ5znCA)ME;ml;I41)3HItaaNCkidm~c`!f0#H^N7^VAA|Y5nV
rYL+GfJ(<_KnIo@IzoHU0eDTYdJs5hb?6ebY2vmv1(Ry&yWDAU~4y_I*9de#l4;3U0mGD2D_|r^X+ccY!WQXme+C_bVwRB^iX@Tx
Iyw5%8PEV13!fck7>D|{UJWbV{Y*tbeg251|NX<gQnGt@(fcqb5j=cv4Ajw;}Acy2rHUFdZ!pnIlz<ix1Izb9O8@n$w+NmmupZu^
&#EOFcXqJuO>K9KDgxniqlJSpScG^4`?ILx^#XGDxzl~Et27DM`%S9&YxK6<1cDWBW&?rf13gr6nezV?9nWY47*Zz(wG8=JgB>>o
&R7tBuiSD1hV>Qp@=H$5eXI)E<ih>Nm0<lRWwVhyz{dCnJMbpG*shdB?f&f(jB;zz~)neu&Py(9nX{uZs5@1zPxb-SAq%x+5=Kgd
EAI>ud2mk~csIc=fft2?KQ;1j<VOP%iw6%xNI!9;Y=|-|t=|a-
K^|<P+==GRm@khjrdKD^YzWC+R8Fq|bL(7PDwYWfJtieTM5}U=GNSYad!C-%u-&KM}`76)z-#}~}A>G?~#-
4KAAEZwyD~36h3hL&A^hlff#Y1yld-k@P0rGawK+MDuG4MJrxXr-Ks%$vLw4>ANSi5K%Q`uxmhK~|g_!g08ZwF2)Eq$iYzkKUr6@
IxVff3dnh}*m0nnQSS@6jXaK10k}@@q5`om1-
m?iZtQYO<mXrHk^TT4^FG?PvuTCpT~0f>|_Eg)60v<o&{NcyLBy{giBL+L&<qrONK(W~Q@v2U%#GtZUF554Ry1)?Ww(!~tygZ`zx
;^toN7bRb2MI~+NDE8`5|G#%wPXR>+?VylDhJ`o<VS7VfffLOtDz3GPG8EF2r&+Q(?QHm+g=JAxVYGmv4R#AId9KP`U%mw~sx)a$
P2QtG|hg&3hdiyMDwIB8hovUOy;N@z$Qkcv#5aQps{19vFO&ekrEwl!_@CbOYXH_xq*)nx^{74y0IUe+pcalZ8du4N&xT36;*m*A
kS^gvT*S1U;+57EWgk!3<Uq%f1y92@f;?_Q*Q{uvw*#&#gv3nvsQ0qc|ZhqqYfkp;lvzOu3>PM$|8>C_V)UQVPu=g0tb+NfIi;K>
A?gq&KhEAh92?|2F7tiFLp5|%YMx7?YyJaS&(|%aLjbWLo-LumxG83}}g@HK`TvO8|UGkeH5#8tzTkM?l^8!*{+kYghQOY+j_kax
GSfdxVg~KAz+88WSwYO28ajiK8h4((IWZgtSURqepf+2K%S6nIbQ;_N8i9`5Ay&P$5CUwppfqn&Cr)-
0BY!=={<;J%axVZ#8OV)I(=?S4q;jF6md=|oQSy~V>I9UC6#o~X2td{GN|55|5TZG{Tlu|r~qecZ0I6bu*5R@@+@v|2U;=t7WN=Q
CYT(Hlv(}|jzWvxV0r`}^asH4r<Z<`su;-
Gbgqosp4i7ymxfbAlvR4$C5*vEZ>)A;{B&rP9Z$(Ch`F<!&yzcHT2dAvViyALRPibkT=*{t>I$K{<U*HQ8D?9DPyWHlGFFAS)eag
mqWp`flC6z#BSN8hHR>;Ir6us6@^?%D94a*zl!;8yKgL!>A|bO$MK%;t0tFnAt?jX5~8S(4anG^KNR2B3?y-
yT)w)Opa#0TCWaC5p+*!sAw08$X{O50MDZ3RkaH`8!k`s}WvpE(?ZIarua%%jmKn+gmgUZ$Z%}`&J;GD)I9Oj#~qT=wCM*DTCJ7i
_pfc3+Q#+)Z1P*ImqC0A5H%Ja};JeJ7KxcDR1VMD*|96>|*YOkj@Bm6?0!PX3uI2JQ)fD1eP67lXnpgi-cw;!{*pQa{;?4>6B{`+
nw4gs{VDDGGsoi9hy~21iwY4-
<r(<>>xlSMRQ0j#Bo#diz6x<G%?q_(T|D%3%FAoQh*><Z*!_Sz`WIGp;qVDzTCkU8NW?qA)oTW{~VyC%_>4S6(u=k6!p?F&=OF$K
djSf5vv_&f@pvP<T_q@YhXmS*q!Xu_m^juy|v}B6|<DqJ6G9^Ej}?k(+m{V>-
{3Elm#!>O?L>sd~&wA6xt#C+Q;E5+5E19YcCYZQg4Q=L2G~vrW0iP2mNN(B<lx~_pZVFtz4%<x{@3qk|HpBs)uE63!6F2Ad#VUpP
GO2%!3Uw4$XYG{^%+P*k8N$hHGp5?#$qxQB>;#=dQE`A{13ta~bt&?c@#ngEEX05~;)P-e@}C>fCFO3q_15eXD-
<7Ml)76`;&=Xz1@UmbRZBWMiejmsAkohs%QLuQpEWf$3rT8T+H@Vo1sguH@ew;U64-
k)%GR=F6xWWaI;pzcq>l$c1Bw0p()dT8Z!HR@a>FJc&E^_%$rf*C%n%3dJ=M(%gX*T(afjyv(m?U{E!?0hHDa>?Y)0I?|J6-
X_So==h{lBSx+Z?qJiGG#S{1ZFqXf9JC*`otvodJi685)$CI|MF6i5d1=ZNn+JR6J$sS(MW$67xhJ+tOh|Vq#gQh}q(R86txTU0u
(g(apda)~o!Kl~(fgh-!c2uM%`F@Xx!%K*`-
BT`pK!obf?ufS^cvXj;(kNRb5QWV@ipPH@8Ci<^z}KpJLk$P?ADJ7tgCcIpNxu0HC&i^boLG(k)2Ly=c2acbD3d<KUkFJDN(7r#Z
MXxDVMU-7ZMjL1{bu!ES9B}APBVTmfr}1&r#9J=jcm<-ns8jCFiedNYt8*&21Q~h`J3xU*AtnZ$LvVEn3Z>wu_-8-
&^C?$#i)E^~GqcRr>8^b4Rn;=gZUD_(2C=t2F?{U=H7{Gf&wrt4*fQw_b=<-
B>{Q^lj8dNa~MxjFP^I+fAlC{+!5Yy&e{N%R=O}jIUBF8cLS$o!F68V(t<wW;Qv0k536h<(ESvaCAdxbXE(Mjp+pCuW>#-
i4bCUk41LtKtJ>t@nO?(r`p`*7UXw6<{YuyMA(PzoFRB5{@0%hJ)L1{nw$1lQ+B|8^}f`_lY>=B&d|GPs20GoCHHLTs9Zx7t4Eg~
8(1ixsp#bF^akwvDRG@`P?+`jIlAK9h0)AIV)4=uM-okV#l>&Z3&NV3*~7gr#(8H~mLxmaxn4_k=Eu1^Ec?R8o(zx$;y(!bK;xJD
4uZy#eq#@WV#-XCGP==(2@OE*08;kIfxzy`rL_V3)W;UF848%Jb+%9eL)6>3$~t}h&(N%D?Ir$T(Ar^nJoq-
8*OPXkz^BFH+aK?aU)N$bW9%WcKP4*}DORb&AP5Fh_$rd*k7!wWEYJ%p;QY2B>Oi5OnUxr^C&+|5nJ|<e=Oq+OZ~eAvb=y7D4O+E
Sw58f0ckLg4h^)Bvt|#Z6z|{XF49Vc*iYl6|fIvBB%tclM3ykrTM%ND;SfFmQXH4Sy^&kJwbP^Quxr0*+1ayl57pR{T1K9o6Y3$t
~wq}JJ>jLeOtLz*l%Rh$Ur8B`Wk@5`lt{Y{^2Z5daeAQf%pCY71YdX_onmUCMI4OCkDB(&HMXWdiWl@kO;F+w^%y|&9g!2iv&sz^
zL@;qd_=6V%ut1~d?!0J7L;o~VzhWt4&MeS2SV^v&c2f?!&I!^WjdMg14%qev&@A5T<yNI(cB)RrPPf;skc)Dyvp)xID?jFBtCnp
VD>v2+XB<y2@76~JLIZ5NJNS;T*DVL*Q{M|jym|kL>&JL3IyYeN3kyVX)2N|u4hGQ>N0cHzm{Rf^9X-
;{z;n#;Z~aay*X$<p?f0f~*?9(*ZOj7^rtlPMCgM%!P4TfP+OYn$tXH642RPro5H|!jh(!`W`p3CZ`Nw!#5&Sbw&s9hPQgmLeQg3
bchSYd*J_a@5v&cw9i%$l(oJXzO*paY*pqc$*TwE~?#y!PZS$fPh3iME(8v;kffUrVR*x|UMPA~j_Fcn?etlnr?Aw$+xVli2BzvD
!SU17lOXMBT-zg{Xj*Uvn$fW@|}WjqrAL$TV{=4{N|fr=hvDb=HipaY<CVUNK@eIWZ1{S7zyJcgLVj$#tMKq;IHq7%dJBXH^rN$t
MlxM8X+(1Dpsh>J8W8VDG0viPYG-3-w@n7UhA-Ir_I{PJ2mhH!fUg)_h%7jy&#T$2UR47fnI;4(^n_Q{EhnnuIK7De~U!b6?k`%o
EkxTjOaVLl6#-rR^2%HT53^0EupEpZNpw4=tTsBjqKaUAR3KeyihlqfxbdmZk+^-
5o)k>)!j$@%<eu>Yepp6E>*!TpA6BOpy9QGb4Y71;(3TS3Ft!wxiyBt`GMq~3Mo?!Gsk`nX-
V3YRLlitmVf(e=|LJZIS#WW7sf#!tI%npJL>56vo|M&x+}tdJ<j>>3p;-
w41LX84~R=do9!lf1*H5UNI`R&$y!RBQv~gTkX+z`eB&AU-
=pQkwp?H|sBVKf1M2oC@;#;y6%4kMQ1e1JNLsFUQ_7ly>;nx`L`WEBUJIt~EzG3wOTFM_m>DQ-cETBn$O%Ki^4L%l=P!Vh&2~SOH
`u<TOp-h<`?(9<aFKq^(x<**myINNt>*eLDw&`A;LwsoDQjGVYptxQTc&)jN;Da3v{n3cES&h=^X4qs_|Xk-
W?aHQ5awWlIMWl|Ib{0<r0C0qb%$ti0X}Q)S!i2Q-~jSge(tIWYz#9?)<QGXmQ0MbSCJ8pwoX>00!g%XbWR!M>0oU(k1Mm=En-
7a19^qbOT0F`H+LJ4k4*2*M8kZTBwGu^St{^$vn#1mBX1hv-
`B;OQgRgK(u9>|m`2;~LuUVU1x6aK#<H?{LpoULHDYT*wpB0gpQ=af&+VW~=E~d&E8L0)w!)n$7(K!aJsLi<hWdmO@hrO$Hmu>HO
t4;Z}U7My|q+QjLE3-E61^Lpo}~QaU~yi61id0ey-$=;z($F=hX@+vGF3ohhRtzxWZaZPz*Y;zz;@(%9;qxZ#*?+dr@47e0_<(-
JSGyh&D_LA9*!4fW>HRwd>J2!z+7cFd%-m4_J1vGQ?#XGuU)b>#2S0-
jdG*kKEnkb=^q`#8!EX;N?n&r+sfiGuXe69dSayZyF1uvKjH&SauuHS46^wj1toBN}dt(T5Bo)&s_^NN(EEIRIy7k8CY(*-0-
|e&SY+SeqbW6gJQwxIaIlj}SADI>L!K#hf&M_5e?!!~%H2lx9^gs4`QPe+8~=0yi(Rv5NC!^;zPq8(ot8y3!s=Ghvo1hyalHc2gJ
{7e}C7`NRlcn+<4c*styCeac@NSK0Yjk)~Kk8U1X|c)kEI2xo+dxLnK)Tu|PpcXH)4sNhHTF(TZ7IA2Ja_R2oeN@yL^?h2JhLHe_
)@*bG+gmg97xS>2uuG7A9b94GXvj*!zt=$Tui$yHGXd|`YZU^RWA!-uze81;SDgz4%CcwOZQ|vSoGdV-^NZue)X@Y3IVQA-
)7CYG5caFok0xQx?VXgGcgJKyazZlb}$;Yu()!p?YBPiH6@J=_+rc5lwagDRfIPkp@(UK<pP?yWDL6rx$*AubF+M&(E{p(WQ@y!V
SiR%c9-=Cil`6~7H)lk{GrWw4|#5T$@k`wA8D=+8WI}QO}jLkNpV79e6QhWJ%V*ZH}K?j&UN-
d{S`*RhZm!N*x?j#JxmPL?Z0txJ+zatYBiJL$WWg5=hSCfK<z&nQYbKiHRJ#z3}5baFifEZuz;Sv7#nC7s?L5PqHu91+ISfm4(e4
_Uue8g!G^J1Zr#@}IQH=nU%hWtmV6-E8$6fA-Vccv=>25~?)7+y3UmS0$wX+oIjb**zJjk~UJDT`|YEiMVz)W1hJ+K9vf;sggcd{
d!j^nE>`LxH2oDy|ugm+47!*3GZhpdnk+=7zqhGsW!FD@h%!c}a1cZN1xbRIM&nW2Cu(1%d0~m9mSjXtYDkq1DGf8rDN{pSl-
I(>>EHO*A}d-Zt@S#=5yPCoJH0pF(vgMVq04kre07h4-7NpJJA#&AHEb4>liQVew2IX)^^zzkJ6;-
Lnq(IS}d@kHggIj$a%#zUi5!_B}j?l)xR?OLKjfu^iSA5?83oGx>F3MC5+!F1j7Wv0}*S1yz)`vOEK8BG~6JINto#*Kwz+C-
XrTv52%1pB7?=+HPtd(oVw0S)xh!J*w^1Fk~_x0+H47byO;qWfVcexTeGOC-VuTHumHgV-
k&nfJL@N`*zCrfDML`SBTGqIIT2$NHD1!bX@1tv5H97F1_5G34j2nB0+#yQ;OK*d#M)Y@SX=Ax&P2%6Sk@ul%aoyG=Yf7^rzHfw0
4UC-7TmVY9LKo&tp|@S(O<b&EB2LB{OsHTi%5ky*_YKGdtxq>5|}5zf{VVe7P!plEo>~72=v@>WKKsd^O8M4|L{-
w3Ya}arSy<J1P8RC_)--F=(eo3>;R#@VKYCS8iomTO$}9-kL?&{8y-
E#IqG>W}L`gcXja8+bm0(B>enD21rFx`~+;(6dlr8f($GPw3*eG1CF8^%To2~%}3SgE1G!AK`z#5x|&1lo(IYmADC1A2=A@?DkJ#
ej4?*tP}xx|`M#zLit=AQM5MbkZM?5d4`OmGHStP8<}9@fdgwqP%;upja1xG)Sdu376Y0|<fMBQj$_}Zs#1c!Yf26>$){I!^^4-
r?p?W54@eiIGaywN8a?{0xtb`P)%f{CR1X6JbK|o>~nmofKS-Vv=T`wNvw$>1r?CpwQEMq&qw6-
BeTYdCn81ZjW($eKT^0C*h!Qp@lC4cbpZ)MBH6dGv&ys)YZEMXduJS=k^=V)E+fRBQuBr#qf>o3seI`OwRQ6scodc;E0+=-Du8f-
E<_~tFL#$YKqu(5Sg`@a(P%oO~<R-6U{>KYJaM}dRJG|F2vnUi{ol{y)A-
7&^lYQb{dVasfLzyEgy^CfcXijbv<E*J}BXg_c&CNWn90%bh(mo4Ga#@z_1Ae?v>Ip5@DQqR-Zb~U8wk*BaQ+viAbz8S)Us<pS4U
)t5C@@QwQU?#Yr(k(h&bcUF6{n!v4W=X|;X#e$pQMk+&3Yvj&sBk*{b8dxsiML_@&}|E~IW0HI20DOptdppCC2;kga;AQ2I&{bc4
ea=MUG5Bad#wsgosx+S_^I&TV_L&|En7v(-gq%M49|f17^q$jnboSOMS^x$H*ETNcS%ev*>Lw|bn?`ul_Cp>Jntz6`;>7gT-_fV7
WO+`?4Sy91HwCdWD4eum#)1L|1^Jy4nspM7M9U$33}cw04g@<7lYE3_47`RoWf{xNvjc1HL_@vxEzE!{Fp=@frG5Vrtq?O)i3u&>
^a#<&r3>$ohj@9E{V<vHr)Bs_RL1Jr4QuSy;NW`&s1Fj%;5TL1#5}xg5l;2Sit9>Dc*)X%ks7+xH@g8=|cn1e<u$jr6W+p9ZS7ON
`3aDGN+)_xb{Hn5(<&Y#WcDqiq?zl3pEBNzr}S{SeB8Vpjgf{e-
{N{qntDYXM+NFh>0)0#jycGMqP5+Wd{j4uGJd;6~v~u!^{pQ3%#p+rnG{%NtL?;_QlV^WQ=S)a<&?8E1S8Pw)MDk&ykWnQm_~Dlw
d>8FHnk8`5lgIA(5^~d5e+gH3pXO9@KPcE=+50?Q`0o;*IIZH?A2AjQULJhWY_GNAz|{WGq{_P1$psV2AMr51idIWzToxNyEy9@2
-KmDJ?>F>KkB^mjOU#sWZ&Ri9S+wfXx76j)>-f-Y7Di@1kNkR_U<a)4FbOb%sNJtLEOQ;x)BO#Zyq1i6$-L=Hi=-
772!9D}^u3Sz(<!F=VTe+&MSP(NPzEGUzX_18%8%=%4OO24Ge4^=e>Aed5a*IokXWZn)z3I}5-
&IMJ76wkgYD?F|<YoDe$;Cbvn*8XfClS6}Q!jX$k1(_T=$(I2Fml?j39`>1Ro0Fu_^;WOR;U2bZq-NdwI$r{oL2PWp+aHH~n($=`
e+rOjO^U0s|JUVsYx&i%G0cdpi=Sa(<+A947Em_#<@5}4;@gYmqh6yEuL88k3qv{7l8TuKslx_=itZ$<RUuk^I>E;ve(@2>xb0&!
YC-))Z-E*rd_-
i=l&OBf;5aoC>PNi#Z8kf{}?`GLQU!%CqT@vebY>XmDE0!C(*gjLoeK*We{XZ}^%9~6{70i6<koZ<>WmmT^{7<>$`UrIS6iS~7+e
&A?myMYXf^5!;EvOHO?)VD|=d~ad;0OhblWGva&L#gJz{5fRRMxIIFW!0I8izipeVbm+bsNA?7+qlXfX3Z)B1KIrPjG8#i<P-
%b3DNy6pzJZd*_X-
3~?6%*YT%c*&Scp@$K=;*wL4fbdNyj9EJp?sEO#FDpUpOmq{>WIhQ=Ec{Y%5q5z=2&V(m2SU`YQfQz@fb*hk6W{f%{yRc2QAs`D@
cJ**c=Wa>_GKP?LRdcmk9TWd-OBby7UE86Mj1NjwMmAU5d4?eFhY)+S;}xxjz&m!L!w=Q4z4<C^BfR%?I%W&0@hh7>4t_YOLrxaP
MjCc@IHvIEg&(|N={Kn)0WA^<G<O6V)tp(^9U4unL;PRSJTfQ6%ig2li@7=-
TYL}e!P4%4kkFK}9;9M$JQqv?_kc^Ddqs}xqM=%`V;%j2?@xo5*S;fD)_@PpSPL2NpLbOs0Z}oCJhZqvQYot!#kPFl<A_|lMeGIm
{I26G^OQ)oI}AFhAP6rrVt~nc0x}EaF_Y46k+BqOy;R7vM6`wxOxrdppN*S}QA<7hsZZjm5Mu#+z(9i~(91LUK(4<>Pf1@swAJ-M
dVq`G?uHs@luMY0T6##>M)lQ55Gpn=m-
XbSHPgJdT=}PC0t687$u)LsYMVfyweu<OV(AZ3Tw&RgZrh8O<q2@4*^h6F7gzm3!GsrotJnXniUu7F%Zx%I+GG#KJW=nqz#ES94i
luDs+Ql7Nhmo17X}wzZ~qw8Ai#cArn4EAIs(&MQq+Xti3B$bJfdCv|IYR<<n-
LLR67`3$w@<#Us^68rmjrU&$>;W16S)+IuyYMPkrVyqL_pj8eJdsF3`cXS_59;(=A?8@H2eYvDDm+&sK+CnR76T=s2_eS&CfFq11
~k`Kc*P&-ivv_q4iw>3A*QK*3-U0i$3f=VsC<XKv_54tJw}ye(Qukf5L^@4+24MiJg$Iwg!XU2i(-
D1PXW1;{(XC%1{rP_g3wWz%wsM`-
L#U}PR25=&g{S<Km#B<_Kv3}G!)KHC}Bdiy{r94D+IL!1+&r1oeld=kq+T4B=%W|YRzFucY$7*nRKbPDMXGX^DjGC!REuu$FuhWJ
O6#wwDT{NNh|7Jj|1bHD=XK|PpHi?J)&^QfK&C}C}ZL({*UP!zRNvC#D&wb6#q!hSmob=QxSQ=nDq3@n@@a9#>p303nN&J=YpXuV
hY0?~3&BIw#1-
4SLZRO8mPldksA?aRXOuIrHZJ%Bjfq?Gau^vlAr%+=Xzg}v=KoCFewneSb3uj?xFKI~e4@{Oz_tF8YX#+{Q^!U8KQ>QDRdB6e49x
gvYtSIbB2S+UxHg?-T!@Zk%FT<+<B8$7tW`=r%;L1cEEy_HCVF|_AvXzH`aZ-me-#%Q#DK@Z&0na=(s-
^)q&$xKFjVLK2!`jL`cmT!UKaKshTc8gV@D8*JkV$4Y&NRC2s`+Y)nh-
~gjBCsW<N|&N~3@}=aU<m2C>t21Eu{xU><hKC8cH~3{$?2c$<IZG?Bt=jFA#mCKl!sMKG@6W`NAaiLr52WSw-ySr%Vkdg2wK((sc
;(ytuqTMPXHnx{ynCAr!@X+do3}bS;K9f2qBsFs>;X$iD5-N4GhjMIk#qKhZ*$>(&baJ<|8<ewz#0Z&tk9X=m-
(pFwIY>>Zdzo6g6xBYcJ>xw>%BCu_XZ}r@VRwcc){UB8s)s^Dp!Oi_)A`hQ_?KTo2S3Ob1Kh@c3MJZZsZIuaF_?sdj7WXBWQk8%_
w%#8u!%8H=Q~bu&vg?W?@ThCxSet?kUGCzMZ&_?>$6G$XM6aIKhX8O_;CmX^6=e?IOvLO_B6>dIy^uaO_&GjZS2-
scN@6M+U`eGCUHUn?Dt{`{<J**skV1Kk`3*Oho8()B-(rZ}-+kv}!37bgT9SrI)_XX-txWtzNCG7uxrUk`5_?Yv9Lhlz<|Qkm}P$
_#eb$90kHuh83$fpQ@PaV8rw0|RxItoLJ%6h-
|R$L8}AE+K~xSAl(w(oKrxGtBr)!B>0T*>K}PQpLlF#pDN<^SxrU5o&`XCV^tW;dVA3Gim@&&vMJNtfp8}L9&*W{XQb8(jphwd3}
qq5Y7$z1P=BoMFj9jr;$@jzL-
#mYszEm5Za#E2}L>S%~b6Nn)qHmww++(pFV1RrP}nC=XXI?#%?(pe|Z>fC#rDI)L7;#B^KDoBWdhgHAo3c>*=e<2H3SSg5n|YmRh
3!N5Di9pd!+MtS*FV5L-
5*7XlRO#9Jz#^wk5L0fM1Li3`4Fv;<vtBwN4H5rrzuRlvHAddqD3%8x3Da=!fGH9=K=gkr7f9|X;q0)&cG{MwLdV$w8a#{UMVp%I
Z$L*A_$M2k)Y*vlxxsw&sgH@*FEWD2G<IWD<EX@gw~@Dz-
p+)kaN=cNs@^Qllskc|24o08^~#2>HNfT8Ar*4t(^#iNZu`|P&n64{pjbG5aJA5P*br8q@>GETbb*GC!I9Y?S6M9LmZ8l^*olF4m
?n}zoeF7&+}VBzF3Qx~#tB%?z`SgZSKUGO{b*W%6K1@?IVIizFL98kLW=Y)ZC`{rqWb+>z@-
Bc?JR$+SO;#Kw;x<gw>6s6kl+dnq0tr)ZQpnCc^41rbjPmpHM9xq(Rx8=47f+tscc9@LCj2#*gEa9SmwMYf#woLjFlikfj!S2qJU
Ir*6(od0`Tp?kZI{m_bj*Kc}Nv-t&RS&^j5gDN+f5H?Ducu5b#IQLG%eS<uY46SD-)=)AO<naDGV-
{80XMvs<RT(jJmo8z!<gXz;+dayMZeQn)vti&g8jpoSS8s^GTVeI6To=N@PV^L2svQOn$7++hPk}Wg)O13$1xQMR$vSf^0K=9pq#
a25VMpjjqa~aIo`#MaMa!zJyocU<-~>3QS~!?1`Mfz^R-
d+3F)^i#Dfbeg9#}E($R|;+D)Ln&Jw}7G>^OHgQ6^X(*bC8@|fxInWOzR#adr2c)@}hR*8k3Q0kQ7K&jcyep4?^#?Q%AOD-Eg(OE
f3Kl#2C?D#r4fL!a#?D;jY*2J;kV*SU>uQwfvx|&toBQ~YAZ4Ua%DsFBUP;jZfpm*AP2q*IS(R@_M_oWvPytn6nDMamSV9O&C(Pv
43@ww;*Jt+N~DqY75|3xhKCxVE-H6ODOxcE!+tVinT-hM9;(|sgM(`N~*5$P;vicEQfHb;f@W_M8Hi_`@L2pyyklPg;DQG_Woitu
Za1f)ULIx4i}>3?<^?ni386G|U*L;D99^8B-L;Md~vltHD;r?SM+(3ATU$8me*5$t@Hw`1Ui=Qb2oG9%`E8?awflfJe~FJ-WGRdU
SZv7fky(ES_bwf`s{^H#UV&!Xvko+Dn;qnDgbD35ulaS_%y3%GuR(Y*+dEL-
>55Q)cD7Vc#2o1<joz%x;Wzc#`pqN67BZYy&lRroB!cDBG^ax=tw7gQhB6^Z}_pJD)Ys?XqMwZA0$8o-
?Z{81o>YW$@&YjNNV2z+y|Eta*4<7Ci+?6*qHLVtH`H^6<eL%=;zNZ*etUC3PxSmC*i<x3VRo7Oh5{YIFArGVpgOYE0CY}aydq%&
pps$~A%6Dca`6#En5^?a3>?hx=r%rCo=^2w$E!^YuvO}ZACr7d@2=rBo}fY3kqV%mxga;${sB~9l9c^!=joZ7{d#<mNIs2}tt)Fr
Lnf-i@lz!=~aZCKYxmjcTwcBv^SX}Nkg75%KV2}5ryz#}4}pd0d^R?lL)ub85V3;pdK(m=E?H%?}Dy#hpSmv;33W2}8;N-
9MEn>YQE$}8x`14a3!%chv-
(fQKH^ql=w<LeKJzNWU2VMaNH$pb#q4`j6YRvLJMCuOmyW|++4C&{D}tAnnRnI}fJH!kt~*Dgt#3MaZ*5u4M<vt!9uES*@IJ|K1d
OpYkc@nkn&`HhY?kCf{Rb}O({)$|s9cb!sURk)jo8vGTlO{)iA0ko9O&O4}<Pj*N$`Vsrl<#*tcAulK}oIJUNlv^AJfc}zc{A{#S
H{sN$1r>gsHw^n22O_TN-
B#a60h}wRNZhJV%U7~?(zmZa{q&Z&mx$U8a|7Aj@B0fDuWfhurdZ~Kb)_tUc9P)OStLNUr9{!<Fin2J6yBaEeeKr_Yxsh1<odWUR
5zOc^!bM^#=D9mE{@>UepZgqxIH-J@>^fT##<`N;*oV7VQ27lMkx4~z0NL`+~b*#H$E1I&;>A%N4l_Td}-
<WDBU$jWGV%?xGL?K8k8$9%|2z}Mm-|mayN@MM<$R4@e%D7ij8^Cwjwz2X(nt9(t>(C{DzT*-
Gm*Rx$^q5YwV!C=1LHKPc0!q5MXPvfX~c*zxB`mDQw1^u!rpFSJ6tYd<7OS4sf*kbRVO_p#duApmShqD{^qd@h-u*lEjj-MY!=w0
UvVJ!P-Y0YJ{IqmHD5(Me74k65saCXj(<P-
Z;ZV&}dVt(|0cZoUthRwV$&5l6N>k_FgF_vM1M~8D7>*m2|0^Mm0qYM)@3wOG)qQx{|XQcQjL9zApFqVwKc+W~6Y0?2;oF>Hu0dQ
Gi*WFU^YHzjv?P5DzO7Fdb3b5cWCPTFd<`*C)(q*X}BSwS;GRQ`TA<6w=nW_LCZ&u)^_F%(-
GEH^9({kl4TlH1Lb_uS_+U?$clGo9fE$-buRS$D@`drR-
G0BBsL^_e$7tEj_xruIa4~rxBqQb0+t%X2r`g!QikB=++w5pD1J_x9`2nHcWDj{K+m!6qhTYv2J}&EsEBdxsHKWQGQmO+lkYWV??
<LFX8wuB>KqXP!pIdNY{P&2MaIuE(`5Pz{5pDhb&`uM<_@?88cAH?skD`3Nk|0AVBL-nYV&YyWn)m_xf`)fH3wh%0K<ls*aldGLo
3Y5Ck(B*`<R`HTS$EC@bo~QE#wM#q9t3(juu`!-NwCi01YTLMh3&LOFrp-
U0!yrYj_CKUXJ5YC_zeo~a`Uq^P%L3k^gJqw#ZIFWH5^Z?frsu5sxFVV#L_SwZ-lY%;g?bN;j0KT0A%Yc?CHa)aKLpdG)fb^^ed4
e{C`6Y+^uwP)MZh`l+f!6{+t^_N@$BSp{o2)`GHbUhOpoE86LA(bFak6W}f!pqWP#aN`EcwN$_SAmJZGLh~q`6Vhe$J|f%^Sk^gR
8V&}ostfQ?x^biCujidAg<VL*M7WOcSz7hFe%m|S}e1Bq1R=7vWGECcCd#x9_wJ@4d}GoS%%)G6kx~Pt1<;E*c$Ud-
;2#)<3nY%<8n5c$9OHAn|KGR_DrsAJ3Ugch9b3OAqw`l>XdN(eOUDmWE+b^F3)PyePgQ%=A^{?wg}WLH8|yoT*0=i1uJr}VWJ@x^
x{1pts-fYWvi<L5v#7DF(F$M6%>H~O^oB%`=bk|;z`!Dk4S?RTY2T$am&P5-
=bL+_cWL2F*I8q{edjt+qg3K?Lzmtz_D8x`W{%H4i8nQ!`RHp`rjsMOOUk5N9&~wTYUc0T_6A9hcGp85=4-
+XUKQ(2nmKdOJJ{%1*r{#Y%$%>0-&UXb(<oYnr2!aXf{?d-;J(c@2V;t6{)}y@I)Pi<-Xg&n?%x3q)sX8Mhb9TvveP*A^QuPd-cP
aC6tg3CrewVNPnsYt_CAW`ppVjyu?if)9Ei6Hm3+Lh3PASX~DJ^tgj6;|Fce*HS=gWqmN5#PHA8Lg+YFW5wZs2*l7*x@3{#}dkKl
jnJE{F-0Yg?RW&;1<ArgPI3{wv{I2r5m02h%i<_6!#?x9I%d2wQIJPElMFM(k8ww^v@ly{R;lknEwH)Ie@p-
q~I<HzjG6waMO%JG@o;9VLZ=6paDAZ4W#Mc@{Q78_Srbqa>o3+C8eCKT81mn<djS)tw&H;j#D*8j^vkV@@wvP(H>z#IWr7nVDjs~
|w<iWQ|W2h^OBu>z5)0&tDoCX&|%%8iWGcK*&X1>co4X_>d*-
M3(qF?J(^=?Pm4N2W8r0ZI0DX7WjfD*S&Ufc3ErE~o8HC{u4KN|`ah~#6o1eVSBu#@A{>bC`c@G4k68bHxuTF4X+mIyfR7d4TuQA
p6D$CcMyo$6koFqYN@yZrSy8J+KL58YCb3VFEeOk5%{w!O2Vf(*(Hs91c>9i~^%GvrJrW?P6IwyD3UvT1O^MFH`S0Q1wUqEga(Ad
be7zXWIBa8G@GZshA$+Gz3)6@&^!J8=}&hb5-(jL*I5F69WEP2f-
nM{)LlOrEp%Qd~#0e$Ph*Cl!#>!|DJeMx@@)=hb#Pai}Mo2BSSn<dD&I?_-
%{>4Ou2+^ZBM*`~$)%5l8yUc_CzX6lvh%*ZRL<aitgFv2duIb#E|6RrqQ?1lW|5sb^(_J3c{T>ZrceqNXaSY)KB?__}Sh)>qO!))
c9y)fa9crsOx#K;7L6#m0-
K47@n%jA08%f2l}$ij~sSvt~{raegAQw=5%Njy|W1wa)kZR2Fod9broV5BmW14L(PZk+R3*yx~7PpT(6{WK(*CfirPP6MZG7r9V3
Z!MrJUE(3#9J#bxb)z>+YG4ru!Th^HG|YKfe8Pao{tjNX(60Lb(q?jP__*UZrrvrnYN$<AYD+fP%LLIL<@ZF5Td%rFJ3iQ5%pwUF
57_qvKrT;s%m?cmeM-E#w<e#x%-
hhTIIyYkOTchdSfD}LqKwhO?KV1?KNma=WvfT6_j>fy&h0Me)pQS#k82Vu1qE*EgC?oW3!p!e=^4lhS>k8A9g85Js^3AOBsy*KBf
%`1(>Rt^Y@;Kzk3Y`PnI`uC`|3x)?bizea^ngNWnU|f^UG<ZL8#)*NL0EppuDd@@P<a@ysuCW4lV8exV^c`)r-
j;zodgZK~71$d3K)Ydt!N6y(~lZ``MqW8!9f4h@R7fzj^pqgkP7-lC{VC%|z-
QkF+sYKYj4oC%;eZ<!yJ5F~E_CJVPk&!?OjpJD0jPdwHP2!|@-
RsiocB{%r2?0>}~_1Cbe+QG_;$Gf_M<jsdvp%hV;SDMtSRR!4}3K@nd0BDuaaG*n`-
YZJ*P$Pe{@%?j~!_^05JaA>;&FFFo(=DaBrTMGnE7@yN4B)&;G2i_??0?MRa6HM<%-
@hXSDZ+`3w!)O&yq_8_jN6I?tYZ;ctGIQ+wLWW^b{0L>FxiG*JiSed87u})a{13$Oi@l?st3~<ZRu&V_fRR1MYwVz6^i6Q@}x9@i
+_Ey26JuBH-el>vp~3(r7YH#8iGj~(uWD~6GP)km*wyonqU*=y?(UrJ}-
JAM;p;`=ZVWGI{K2X#Nol<ss}o$q^80R4aTb{l;N8BMY0ghQ}qZ2sk73>+PhTrt}BUK;ogJ1gchTnv|E6Sa<odL^x0aDL1mjYESo
q``4V{6HX68p$wfqeB=ztl;ocU-
T~^URB{T*H$)KG9fb*6lN?{x%b1Ly*Et=CRcR9Pt(yw4_rrVjUh6Zw2Smo&r(2a|e46`EX&IaTIsd5uTThrwR{NkWhriEYo!BST!
2euO2VSDVxCdch!^?tJBnT^ZdQ8}`4<Hn)2&9Sg=hkhEkK7QOG*3?6Q#XxOu&^pvtof`2QQ)&(rMAyO$UZqLnlLN*W+s|3p2(%L)
j6sK<B~;lRHX&@fuVA(*i)hr4#FZp<>qB(~|1#_nZ(~P=^{2F3g~FDV|4}?}<SMCZm^j#GL7z9qASKYbjM*~eJQ)?-
Q+=#M(p0dTL!da^Q%GoPp2u~((~bzUWzu)5lIJSMqC)VLX84Vv)Fb;}M>q1o1M-
{reCi{t6FbDajsou2M*p^0uNyu_S(Lowjlv~T)Y21kSs5eZ{W)`fp861?YW=NnmOFBxEq1)miVT!cvJyS~zeL@hVw#{p_UjZ29DI
Op!xOQQn)}K!*8^fQWS}^qzROc0!-
bwbwXfTXaQ2#Pu23|BX|Y;KtisX_uuM!WxRz`3I{<Sb%#L5~PK^ksOR%e%fdYml@Q3PdR(M39d6$K>U(297`H<h@CIc2B!MhG4*O
Sa87>jlOZmA_tb#VXH-9;3yyeLg9%17)TBXv90%T$cjgBdGq`s-qh2y6yQW<LYs{m8pO6nF~>^#?JSj;z-
vRj5QrDRYqObCBZ*dVewrXz*5BShN=1?vv$s$(CUsEIgT#*>yo_K>H#KG)nS=yyT(|-OJ7g74qr1fNMP+W&p|f&kKfyId;;t-
_f88Pxko%k8`(nH0<nr{u$x^*wyAz3zC6rDjZv5p9Mhf`;j?K?L<j1=w4%(kg(-9d5k}{bA$C>r)~T?$@<p;UV>KXwhY-
hwXVgqv37A7Ehm5``^X;7?3l>}3Sc&Bc5@zoTikC_f{>{IHeOG6{RX^$T_as)@K&1Pj^nCf!$EQ#rrv*5ywJE-lfbt(W=;qaXuE!
=RJ?!_2uz2OYiSHq%+A$>dyhOiVB8tyBgb!Pf>qK%#mL5`NoGQ~nY~RyVCR;S7#fO_rQs2*3fyyNJK@>C3<4Owq`G_lFI=K{hK_^
qyPF^$dpz9rcj&;{;I(!1;Rss*9A@FuIm8?!1%N;yI+LY~cYpVPmiW?0jokF(f-?5&6`%VvVg3rVmIfWHDDZJU@-4Bh+Utm7FEo-
+BU#p3;`DV<s}alN!?;86QKR^1c<@A;{D=3bw{2tHaWjViGw4MkbXhe=w57Nd5}Cxk%Ks(5!8zTESzUnDz#bn1>lMgk`#juFLJm2
-NMRjeZJ?=tk8ic6YYV7$bZpg9g5#JOKxRiD+7}-
A!XHO;B9x9JdlDXwoV0wxU0aO)Pd4eWkH1JPRiVSLx8NskJ?JWsC8gl0oM%eOH%WhL6GY^lP=Ht8l?y_mOaC_t4?q}sGzsZRjp?-
X${Y=cqJuEBaOE2X<oQc*<96cxB@X90p3pGfj<<Q6$8AZO_OCP{01ToW-pOCN?I?q?Z<1DJ%%{J0XQuqHZEwgtauy(0pd8&a;-B-
ntilGJHlYgQxkK~ljp&$~Cc&M<YeRSK8U!E}!b+IjWd`4`l@)oc6ZyaS0WPi_c*Sn>gu>cdSVJ*P@Y|2={{z&LNZhAC8Fl4Ee5*`
L#e=v1HQ8$;Ot_BAd@9A_FBk-v(kQjXTyP@wbq+V+a-
s}6V{kmkNoD|@L!A2k4Y>Cxn9rlxcjDU=xMC{|OCnl)0)q^(btcw`ZN+QXihGQQ2f$>{r4>p7a^X*dO$y{d07<M-
HzcM`hXlPjbl=}09yJffB8PK$;o|lX)L)`U7oI*xpu(0Y|82K#W7Z-
u;_a^GJlDCsq7G3Z&QK<7W$QXOJK@bGaXM*QZqbp3uwEuhQeWIYp=&#}K#4V8sIXV|*7T`8ND3q!G(eL<mW>(JqD71bw~u%l#ny}
a5S!=Snb=jEIx)CGfWp}Hs!nh1`7(pvU-fzmF8s)xrA~hO&$eJG!D{ppkBI5Ffw;DmK6Y95VRIs&OXhgDb5vM2-
Lx0(PQEuIxSFRcZj=DuEuSs=E}*`>nXf8z$;zoqnA?!;cW^$Als&C+Q#{zI*Qc}>iGuLSr1U>b*vro8E1;@yy>Hj%&P`oyeNw_MW
~3!Ph`VKXT(hm<{$BiQBE$a}`-Zgqg^6kGar~|bXr`0u8n>@yG!%*fgKbPy!dbbS)fn-IZ{UHA6Dv8n)+2>dd_YLEQ*VeXY{~rR(
?WaF4MIR(*q>zeZKu=(R{~A$@<06WiLuw3kTI{jTc$6EZ3R{i^XRAlr8zVSS;mwPi<E6TQ3}<abIzq$Q;(cJNGFJivw(qZQ)3h7B
v=a>DE~>jSfe5L8$*1(qh*^C0+Czg@jYKsn~bK(18a99&pD;~O+4}M#02{<oCKd$Uc&Ak{`Qc&8e(aO#MNCMW9n63QI@J2(@0}w-
Gyevs+~rJ#w+$05bEhHXC&Y<KgiX=@$?^|+B}lyZuN9p%|OL?zW!Kj(Mz!wm?pdG^hgT=L7MY~no@6LN=VG82k?eyYgIPo`p&EN#
CYkIaX72)o@n983=|~NOgP-cnr|4019_&s;^yjeXLZ9DH;lB{Xlx>h9!Dt~zZEfzKJ%wy7}x9kp=NOQ7&kBz57Jp$7QT-
!D6A)g{lFb8ZGJKjiJvA!p5whg!x2KudGe-SOJ-Y{uwEQbK=P{AByQOB;Ha95l-z!mqK17RT9g(xY(D;uGE+usKa;|WB;$6>B-
2tg#eu*@Z#?pz9?!3wn)1~iRah)4Jx=xw^1y|78{&FK4ZK-
s^7XbZvR%8zSWQ1hpT^?8hwDT^t?X$MbQElwcD)L;a0<uU`iRS63eU9&0CU*?3$cHHFrKG@g$?1C`IALh#<ZrfLGjY^b3|W3-
_L>ek6!!8s1#S6E0{_)#0#cBzCgXo^psS)6mCL1{A76Y@v_V=t`xXdRj8O2DwV_M12m8K^LG)1eD6uvi0Zk3K=RlarXPl^Ow|w9f
D8RqwG_=3J02Bw9zzPxlpFv3RnFPaS7p&zZWm1s%0W&Go%+3}$kA*ORJ`sKcri`TD#!8%2Z29P8(j_B#tRlqTOxppP*9{T61HSh)
vu(i=Qw{6g2#@HNf|ciFK3n9uS~`>SS_l9e!+N$M5=PR)CR#{Xy@~e9S$U$riHk$Mb>K+K}6ELy<uQKW@<&77WaKxyN}Gb5@<d24
l=($&A6>E;=%ihySU7jbzY6lOwucGaXbBRfX}#&o~(UAmjV9@1u&OVCrm{rG6akSD|?U1T(-
EQIREdhwQE1wGt`dd5H<Xl%$y@ce@{;)*91N#Mr}RQxYB)SWc`Epx5Eb6j~4&ys0(T7;Vq|csBQ~;A|U)ZA!IFcH?p810Od{Ws~2
IWtRaHlv_trx{k@5hwwf&6jKkQECr-NSLe1`OGDAV{met%n;|E>Sigy9PPwt@)y;Z@HA5I2(vOQlrAj2k|d9vGuEqX=^XU@_zARP
Vp8`^VTvH^h~%kJ=@F%yH8VF^K}nTB{&#3&U`byUng)Fpvd^X*W{LQBtCjQBg`GOG!dNSx8lyMt+0w6O^y!z-
eJdSxEJn&L9~>;&R7qEi~>+>BgF#M*$_wqu{9fWT;k5Xg9&<w&G7W)@bp6tf84Au;PggvGsnE#M;kaP-
$6LSsl^|13_Tsv>51J1=Xw(^^dwB;{Jk|0vfkGKP;LY^q$+_1GfPmF@zS3!R9nTp9g42Y5|s--Tp8D#q6@M(phozOfv|kRvS;piD
$Y0Pc=2ieY?4!T=#*K)bS?)KX3m{`gFP^owX(YXAsSq;=r&N!}Vc(?bdR3xKv>s9Ljy`xM(@&7x>9`~;(`BRUJJz{%~g0Y*JoL2=
(~p3f_HFNu095Pp80^F<EDDtu6y7B{-
9#}B<o{`ZUB?rR9`^ME*AkdRS7cX^+h=aoC5Y8i%M+Q;cv|ANzL?OcO$8#3vc=@igZGQwQ44VeqQ`Jzj|_ASX7c0V+Yb|}F?cQaG
1=EKv6btl*fgSE7(WyE=Hekn?GaP#q5SZ*`LF<`I}%YHHm=eJ#skDL8xxrw}K?^ex{pem1umJ47|vz$^)Z`iEwQ3c8wD1XS!VG12
}--2s*$D>E$-
gode7Js!P@8Y_6l?TE=WWIx4sdSoyPkRFi8zQv)wOW7j^O~T?GQYxvPa$%nikKod?3*Bjd8Ou~73XBM@A_{LeOE;v72ooouq|sRT
qxb}(&-EJ-rM^2h$mL_w?u+ZG{SP(MSfp4Vuv8TKV7h=`wkeZCHTZV0-
$lJQdN#1P0_HXc%>@q1W6GJ#@@UNk{l{^BFjHI6tIOZK}4AQ%A?8^%j9^xLV+`dqb{<B_t@NDJk_Cu^<-
9(Q<7^RH5b!$P`bIRM??{F{`1pze<629Ztds%%eTc<e=3o6ku7fLN&oW(<OduW1HH+Uh0M1sBCBTS%;7~+*MCIDH;Jjz;;ewjZky
NysSpes9eX(cejz*wBC7}XGG&vwuB9hfN)21au`^@&rD=a40l0k|Ll%FTE>OzGpU?DshSrU~1JDW9ad4#|tDLr*?9=gL{LMp@yh?
bX1Wg)eud`;OP9V<=BKi%oN7Qac_++E)qsfM>SL;l!wp&PCs<n-
bqNNLkDG*SS&LT=rmgPSs)XxG!y`*8_ar_X$=I|s#udXe0@QMHoj*_KMmZ+#{N@QKk{Ud0t)fN=$sbu$VsrQ@AI&5^f2>v0Tys~S
3gwP$AO|UBL)^-2ffzH+tS)97B;az%G(}h+H3~AfF0%{eIc4oP#wYY=~n{w|vNu`LTICXRbTqB#|c1IcFMU-Y7wF(pcV$Tb3`-
S`|XF0HtdcLLFFRSoCfVMhTJAuDm_5HFQ&i>hB9K3Yo2z99mz;f?XWdqJvM+XKYq`m9RVA_Qggx4DQo4DFS{|ouU3;2=k5Wwomb}
-5KMA5iRu$O6{Q*e4VGL&to!TP0owJGLxI{01*=QR-DXTfFEHkwlPUc~GX#t>P-T_XiYTNTcpbc*K=odE!JflL_YWqN-
h{b(Og0{7^)S7y!<-<vS>UG;iETa#YWOv?#MJy38^01gbRW*w=|{GwcwS*67X;=N-
A6_&N>q$G68X^?}B`=ki!$xK=}5E@T>eg1W1Is`f;QVOK$8z(Q|qnP)d%BnGwjeodrFUzrOL)CK$Yt3UDHsuENJAGlU^}>~H-
)if|L>+zxf9!%krjQQiVt5_-*6|@OKYR+9Jk-Yq7C~5+-
&asi{lQJqr$s1fK@T(I8Q>8vU*ts<W`*(qa1<jSmkq4K2=!wbPQ46sXI``)n?%R8cW0Q6!`1Z10d4cBZK-
|akxR$G*%!(!a;14Lc6w%z3ynaAahS*p`?F{Q-u${It)1Bjthi2f`Zc93gKG=D8bb+6CLS7y<8Vy<yA-sHlGpC{i8=dd#gbKNk7H
cM|G|jo9A5xOBYZX(92a1tf6s8SPh<DWs8RjKTQ&pKXhIe=5xd$l-Iuf@gLQ*s(hPttOxv%qwWO>Tg3MT&v+f@dr$s;ng~Gc>{j-
7ajnn`!N#lCfmA;ubOJ=#<vUpnxEnkCsPES?wkm?V2t=KWyCr#Xz9i3u%aK5nNS0ZMPnJncJs=>=K5@G7^5;8Q3LUbpe#Y4vYLK(
vP)yZfy6@$iTpW);~{mH}y<BD|Xp>#tJvQ#7SFp-
S^yz%O10X9}A!23mrzMfzZ8_?~r_LJeoHr=H$gJoQ^JgLkIKj#&uEN@}lDZH=6G0tiBZ`JD!Ve`G|a}_6JA7DECl+tX?2)<6J3e-
7Re8?ge_*?@UPBy(2D+MVI(}VaEkGR8dzP)kjv7@xc;mUC94pChvS(xbH&!p&xIb1gtW)-
sdMW5c5r%T{A7f9P!3fm@T1VauFgf8yV>)jBal%7E~h#!fs6;biMe$yAAHMW-
$iLt&|BI7J+)#zcxSfueR6oCG~Fc^ZC8QV&<UIppeE~I;ja|HOmSxJTqtxWeeMLF<BH=5!>`Lcy<Se~e5M1={$d1PuMDddY3(}}9
mc(yiU!;i?<C!i}^snFT!$G-
r@z%<+6<9BY<qT7Wow5>D&IoQ;GZE=8q0Twt3U1J+M0o~UEOTc34rMdQB#X{of89o}oJ@x!;aoxmpSS@!ez}VtJENNjzjQ#%zqc0
wI$qDLZD-R%EnVKqeX`P%afb7IQEKmq_Xl&;9wMyrUewH8Lb-Gee6oOoaz1mj8!WAmJ)ik!9qGLnm&9}=f;kspFSNEPE(zSet=P!
DV)^+P}O80FHG7eY6iU~Rcg2_CnwK;nBb1WqVxu?NJKI<_`(tX|<CWXt=-mtu0E?ehz7zp{zIAtc#w>v%~SuUJyb&~9-
Mbw?m@S@{qP^O<e1vh?5AM*DT>X@@}0B3q~Q0ttI8=f^hgKCM{r0R8arpa};|Ma)C{=T9w7DFfZi;7F&ELvOPZWEq{Xj%-
Vn#f;JOxw%1wk#O(_3lrv)9Gzzc0OCrQw8+2xpx#H=ecz2d!HcpL|9Bi5*35WY;y5DTR)9@0(@YLV^HbFu}g`GBI8<F<HW*tMvDo
4!oQm5@yqQCyw9O@4cSoCnc)nXKju4sL?14iVRxV>r*+<{mmQ2`uK?vBPUt0nQg>*j9C~WVN#74#PNKu~9=|gl8!D$f(yo6$w3`n
@Xsk!Loi9Op(MZp!tQM?Q(k@RY#!R)^GAK#6f|EjkyurKV)2G56H5L#x;efl>`<T_-3~v5x;(6ve!CW78d`EY-
<8$&18i~3&jb$K9%2kknsv*dU6{Iqc7Ee89kG%Lc0KmE(%_NH7tr8()J1SzOS7HIp<@Xml+7vo8c=q_%*#n9zpPQV++og&sBOv3x
-+0Y-LVcP`Z75j<gxTLxpDVP`-->|n-<_Ep5~_-
xJ_;7H;rRAmAV(gEuI*h(xfncykJo$fDjXJ<$4;ZdI>9(Ni{0=H#MtJt9Sowa*A!TF;SUDYfs}%@x57f(U{)sC!AH@h{}zzuF7dE
})jd;C75pflLV(|eZ~V5<dhPQaMoreMWNP2k!`FC&&X9_B!K|<x|G9UU(+_Hy*8Z8|J!V^HUPTRlXT--fBzAxoY51nD<onQyb!m|
zrGeajk<A5|6cF#$szIb}2q)E9+~R|@D4jdxLzP}={}|MfJ{VL(rDQPM&C8VL@@27v9i*(~LdS)uMA<IVgMh+2k#;u_xmtn1{144
#av>i={6eU!!rYGgGYAts8B`U#^8u4WW4ENM{k!=xh#cF6Z~n!29~1Y6(ZckSM?I(D#y6}3{lFqb@B0Pw{|JVO;GU>xoRpoC_Wzy
yD92|a`EFfODXx5B;!eF>SZtVP#j`!)>YLG14H8R$=rcRw32VfZ3=cLsl79>vaT)9If48#|)x`D>6}<`oD8E+N=k6RWBvv3I01MW
<juC0xlThmLyy`e14tjCWuUx8H40tQCuuTL3qigy>mner2Mi@w@BIG|oQVT_-wa=LK&7r+cpE%i!8nG)Pc%Oo%&f?g(rU>Jnd~Mj
gMN&4;AOEW2Vq=eoh6W!>rwBo2Y@;Yc1IhP&GF%ABHb*I)zu~(vUOg!4U01Jru{FDk(TGDcY-
E5dB=_Cn|GKO&XvyVBeoLVH4A6t%`TIH^1vQmTO;Svh*}#J#@CtCud`T^@uRIa8dsUO%<|hH6O|JqKKFFl?z_H}P#OXA2k!9!W3H
?c~a5uBQxUBqI<VMM(%XF3T;mGk2nI!uy854H9)Lt%j1m1*afK_k!SwtbvaOE<%Wn2D1s|}ghuw(BC402`k7cNAkUezYjXSZ+R5N
h^zsG1^b0tp-G0iV&Sia06T;1BGjijFeHxF%tccW{nmwl6EgDHcZ$x4ka>$EtD?H|CrfQ1YeS@-
#AHK%eNi9O;8o5e+BzHMHvpquZSBVDd^YzAn16oAM`ONnc=G2(0<=+8P+ylm-
7&@{7Y*<0SU!cROJNSlM&q*ebG!M^v00DZq)=x{4-uH)N2MgCX;brlCR3PN*~Q`w07a!d3NlroD-
9E|kcn=r8iDy{1>?yI3Qy0NpxlvOV;CAVW|<tZOGfZ6l>H6+^+7fFgn(?`}j8*OwX<d+OF}kZGv_Bk~NFs~fIKr|^Joy9=^{-
>a}OE%4jCWDbNIK>|{f*kg$3JmO%yg=J!FSCjWe%l7y!6Q`V{t{<rh>%(F@1>|1+NZeyvZOBcvK=Hsp?RhE8J!y49nZ7*T!-
7ik%Ejc6sSs8FiNM`W;GcAWmx_%DV`a=lD(rK=k+7#|&UEI6NMZd}C6?VsmfTr!$G_`~H3`;d)-4;yzi7L-
qntmqHlqm1s4RrYA4c6d@*(fg+hf_OT)=kq%{MbHDq~SF@yg>HfT=wya*lVU45|u37sRgNU!W<3iPs>(Zn*1~i*J6J%PqVvn=P_m
yvr)4F3rJ!Cq`97oz<ZHT}`R+p+T>)`~3O7eCWM2`343mk8UE*;3y`<C7C-yQ=asd`a#i?TAy&YF;?-
l_yMN;N;<rpb+utGFf(%)`%FLktdSl1uWN$C5I;=nYCL_5yjhSV785>;k6}_~07(A`-
V5H!?s+^VSROq}V5dg_+t_ya8YSa^vm=C)=_`e7eYd!mwa-B5gSP~-
ysi(k&k4E)Zk8LEMZD}be4<Stag_9tV)3a{AB#q&?jHvbdnp|cr!v5mQm}kb%RWICsemZj&fEjRfcd~&;b-
^URrA;{qu@n{Mg5H^-o0rb6nuL}OnqO~K`b`wBbZ2hh*~C@PjE$7NxWH@A4Ou(6EeO!wZDU3BH)m230k>BOH-ZxDfOYvwC`mqjlb
i_p&IVKw$`#rs3<9Loo(WWlUL>gj9~+0=TLQBvsK@)%nf4Ky1nAw!xcc!BA%5uu>8&8yvK%j3m!9APH&QXunCZTJI5#*dJ*n}&9e
Xyj7+kr&4*=HPE*#6prSC@rswyW^p&o{P2vf1u>;jLoFbEh40N!*_|?clG89R>rlF*i<=?0THD&Vcbt&X+;xVjO%IphWl%xplh?q
^B-7EQmN{8wXjE%t6e5+x!Y-sj5vc5W_kZ@)&?tWHAw6l68<+Bn;!c6V25grJ3a-S-b5nle^jOCD*9M+bTsQ-
@s{s^FMIBMD82H|{Ufh4X$ZTT-KS2r+Y1{s@@=xr0L;2=qgESo?D8xNf22b-
Z5<^VD(YB*qCoCcEc0wG8*NwP%%%<PCg{T|qBB}9c>N7<XRa=@&1)U|u85j%4)*$pSAR39qFS!!j<G*fb?;~obK(dS-
O1S8?5Z<UbnUah6eb6O+WjWsDC!5Ngt8l&OHcdW3_*l}c5i;i`2SJFMV1Vevp)o!yQY+GPG-
6OR2==vk?#^u35G5UzL({9<c(^>*ede!~3KxnL`-^`sgW)CFG#?IQ3(ME^n`g^IfXnSsuZj-
y<)@~iz6Th$}GOlc4QekEafM{OMV1EI^=js&vn1pI=qkNqDx;<@0=}z(3Tg5cg&#0n;xq@32;#ilgX-okJ;l9kNhz<4&SN=U27#*
!mCfT_!qhLojvm{<>G7@A?jgpmv&Z@<XjYh};iGP9vtG_DzEdF}_q-
Y$#E8>moY;m0aWd&wJ>R6M$D;TW*IoaPcR8!O7t~9Jj&16dxwtJL^rW7t`vV+J~b)`UgYj1)n{(q4CV|G*=)($5946M5cBer;VPV
7QiU7(^A*ZpRR$qeDr73ri~M*pZ_M0MvfNg~aFRp9vYW2Trg?bhTy9gqLYMu6@zLDQg_nSk0e_E52*)x}5s9*Bv6v_4F#Dv6jM1Q
Dqk9gHpS3!FBR&h;6FO|~QydF3hq?*zr5GlB}>7B1be1MsYfi#$4x**dd^cfW>trTxV)z7UQ%stS&owN|Br(236`xjnfSmR{J5Ek
(RM9~1KUQxEVVI|lQj&A4b{A_RZ>{68wr69!2Ui`UH64|Rb*5eiRwu&QZ&rHdyOXI*f$>CSrBWOQ11>x%tXL+W@}51I9#T;Hdy@(
7_)MbIt`3Sl_r9sf%;K74CMeczDfTl}3GREcl&-
va4+m8AsEoCfUnHZe}PVeR~L>!o`BXZ~pfP3F+HZnxhYOH?hwCRkD9KL;~S=hl1=HdeU%*o?gpscu*rS9#lt;<AHl-EWd1;NUoyh
wphrt@F#ixt?O(QS@5VCv9*+<58c|ocl;%3Kd>?f&*4l>;=erc!B9A^#K~Vd4^;-Q0+0|bk53R5C-
4CGZf}#xA$2VB%WOoU9~5Ro=M1n^ZBex5LYuyMcO=&Cin{+R}AU3$-8##-
vIqjEQQfg@Uf?|GZ9j7OPdtfNRaf!rWyN5jZ(=(QdwCX^3R?yao3#9{rK6!uSowCk3Ose$CCwi06_f`6e18$n$kHOCdX>xx&AsYr
87UvLhgk6?9b~Ce5$23v{*sO+AFQF8oN1SHywylZwf!tm>!@^^bfaPfp4y0v@pP(E*B9q1#0J%Lrc8+9zuSWvnPMSSDNOnS{A*%j
NUGPPI1u9Mm@LfG&`|$I3}(te-
j6$5fDH}H|c71Upj$?+%3UCSOLCZ1=C*FX)Xkk%fMDjm3B{0i0q2pwTc9xF6>ko3zN_TJ*ep15P~?l8l)K=fNS~Q;q})s<cRir$5
o=KgHCA{;2HqnW1th6<T+y466_AHxQkd|#+>p_;BMPijf2`B0bsXe6vk>$+dzk)1OZ!V_xDnSLk4fQb(U6f!Z>Y_PJrF3*h^|jt!
@tJ%Gf82^>viHZ)@+04VGC&p@7=*U^SRgLARPDRg;>f38^6H%!TzL78VP)*_wb)jfnlwvtYfW{QJO!yFJJv;RSw6R)OQNK~d{Ag2
6dkTI8nr`zQy;GoZ}3OWZY1*#<dutBIqIEkQSLxMf3l$x^suu_f(H)Oa$GW77bnvgX4y7Fa0{@=T1_<e1Z0+!*L#e!qi7iW3KsJg
p8rDUZhfF@=Vkp6k6_PK+|pbdWzFyUL>>UiCBH-
h$nDo`MICgO$nLh<IctZ1C^`%T$82n8hiwIg$Zlhbsm2Y3NvD4wxufC;%Yht0lKl_V>zc99%BS=m_0<kpV}W|0`d!1|bIj-
GumAz_YQyPNwYVV%2fzO+$+90hi+JPyCaYs-wPWZD|lzjUQ4is)7QWcpnxMamRW#8sh6ou}wG>$UwzvA|HnoC=hnYwA_G@$8EXJN
@dgQ9BOHqV9I4v<BV0QXi;ZUQv-I1i5m;@u7(WAvilN?+1CVLm6JXH?LiQpYy!TSXP>!);<7XjS>-
76$9!f;xMP3bxG2Mtvzxg?bwrpXoRsU=0`Zc|fi}r+BYLDpB8z84q5S=Q;Ttkxy1ujp+Z;$M&?B6v=NUV_S%@Cny<J$)f%Rbwjs@
;c9=?JZfCDCDn3Xzi0~P)GSR*V4$CM;vTz+FMT0b!*Lko65&0;U>iO|3*T@WyZe-
5z+(8c?d8IGzrM$FM)34j1#)91~7?bn*XR>ys1_XOFvX~Q-
U6;V0%kCe}W``4rHE8sK2wW{<fnP1&2JtA4MfNDHGa^AWL0za4Hb33>aq?IRxG{qQ<qSqYn#Yi`ODGFx!<%A-
kbg)tJLQ2W2T*;iF8T>((rXu`vVXcZ8iNR5NR0C0*5U=y%0=49CHe)K9G-
0Y|y~WHg0>Ma2k9{rc&=P<~M3b%?AG?n&0dII|t&2i)DnwQ1x5O}z0j~NQA3xV)HGY;7<dDK@i^06026XG!6kwW$8R0a?ZY7;VU(
O2Gqf+^5>D&8(<Jspk^fAdi_f^0kmt(*}dKf)ab}uCnec^A>r(esu9I5Z(zcKMdzT}cn6j8Oy&RSw=a_P~})!X_;K)p%rMLopLg^
-ViyH2rvU05P`D0&9WP*tE$IgiUu(>7PG1Q4(63SKw0;g5<?3(zcS^vfJc{vrL>4>U~ZkI$jvPDqS#B9bZrh+g=7h43~MCqSsW+A
Q*7S`-SoyjQKUKlkHaQr~rZ3Uwv=1LxPYaTYC4a~V+MKwJdisC&qA`GK;nm2sq(zm!1Gy$}9p2Lw=ZybiYD@TVbdcxIWXo+#-
NC`G6+s*ba^dbXzNwk*DcrT<dkabH7Gt~d0kKr=G$??cW#AfUkPFf_D?-
qQ#GU8L(J>nQB2`KW+s@CzDW)V}FTbjKki%8$^g1bl}LZzEV~6uUYw^W7%j5L!vcrnXBtmnJs6J-
b4WiLm#^JbEv1PzKeeK#b6`zy`+#Y2&l46%d+QEnyK7a1^?Nq9Fclo|ekY=Yp%tIR{cd!`^}c=DRigpEa)$a<*#=>9f}Jw~SCNIH
{c%gy);Qar_QPVYNI_bgUPf#bv8)+D}7GiAaK@iJH3DEggWADM92FB)>2l7Kcvk-I$=ASaN&g7X-S-
!vV1T0^ZSOhsXYImcTfT?Rr}8FbDE|`I0Y!I}(L?)mYc>P`C}|gd(CMoO8Oe1uIvG_fOH<7o@YnQQLk$-)}X-4}B*Ua_A=-4-
i6lE6h%6fuW*CC3l+UnAk@XLhD*$vY4o1R`*6QHp+jAq}~)VawhYX4c3J#ch3XkW@O=D+i#7z;#kE-
*Xa}G8J~CoUaC)v1=yUmG0)T<v#!2lAr1rtZ;)12?tl{=<67f0)p!Pym0i;NOPwE@#hJjFF}`N%?siiRxlx{UCjka66Jka6RdJ0{
;!^+sS$K%)X(oRL3v&(@&uM?H<R##!ZvCjcWF5;BJOej*Ni0PT)-
XL3_?*URoTz6*d{F=BoFv(mpN?>lZ*8BD4pVx5eTp>dw^c4QTuH40KV-6Zn-
%PY9GF+`u9}Bqd<VMRSN)UGn1qTlbh@YTG%gL?85}0^enUQr7fvlTHRSE?vAd8XZ1o3D(f0eI`?xRk>MCrN)tF9kA_R@HJxMz<QY
+XjJXMgr-EGiy7V#rtJG@MLS52v<6My0JxMxgKaAVOT;Tf$R2C-yHS@h8T|Cmt34zE~DotKAb-9|G4gH;|(Zts8N5fR@S^-
Dm}l6XhZ01foqqx(Y|?c32vC%EtS*G1nR359a|-
$)kS>bBlY{#)ET`mL~kl|h=5vprcn&O04@h0q;s71dir+&xT~ZUw1=F%OZ$X_Ga~yqIHytL0m(1c*F`OGO8x+tk>DS<K{H0#U4}D
x>xcJkAu4h*kzxYsv<}VRFQrKyvI$`eVt_YqwsN^2Ov5YkPLjZV53-
{mbwU3OWm_p3=YVNbJwsKD~f!N>NTjBwIqtK@!GtWO)>yX&cV;#Po_S$d^28RGb0GVOCzJDmYuw-
%xL(yc7ma**$w%2O=3RtOwR?KDN5&c%`0&tH)EuA0O~6`Ac3aBqT<lFV234YDs?LaxM&d?VqwkEN%tx-njEoQ4hFtn|X$E4;Exc6
4wM>ShuRTTxnTWdGMbzJ#)O4^u6pVr*=Xme;E}rF5Y6Fx!qTvspsPE5}a7kbAFNjUM`d_Jqn+f{Xbe4QrK_K5EuffJn?~&15QJV1
|V7i^<y9jN^h0QOplDLJzE#%uaP=Au8S1(khH5IVW7dG_`1vvQw?OXp!BqrE?KuEB9yP?98CA{FVc}E+izg2xfP)>cg0E+byrYAT
q-=KL=%UgKYB_EG4}6zb_{RW-wM%Ni0=25@+DhlblLNV{$6?OLM`J+YK4rJsyW_%1XTo^z7UXru@AU(fj-
7O>ib=W#*iF^*p?{&0fDSOQmW0C`;X#X!m^sQMcw@Gn4eL;5<1sa8BTwQ{G^;dq`Myh$2}w{A^BHajJR}o7@oc3C1<fPx`jAeR7}
jCXi%~HhT00h`isXRlCltENQ9UxY8T<i8=Cu_bET1@zy2}IKR_neU8S4X8U42x(udG-
3|0La!TMZ9QLk#}{|GncSU@^D^&|KMzIse~`wM1=?O!ne`=42K&gS4IgfHV(ORrOqCe?tm&Gy-SYfJlqJf{p1UD|=QTbDoM6}auE
;Xybz^xS|8q9Mp_G}nULd`f=P&}<9|Sh_RV@q`dK`PA2qpb)J1^Anr)nb1u0YSz^WV+|Vfl?QcMusX!#E%^>#xGcd9B_3LV(bY0g
4Uk8YOq;5sGf0ZeKe?n%Gi&%Ih-iqmc3y5&G;c-rfO+FZGv}@(A5<*%IK1%7<Fv8l8ITYQ)uObLb-yPm2(2sHhIB@p*<VlZHzY;u
YNLJ?I!EzSYqZXpT3e6Ojh(|ht4?mVaQS8A_5G&@NznDUzC6GxprZjohjTPK|6x4e$2!)vQ4G*A{Cd#u)BP)@#TVQC5T2*4`*@b!
ron|!D{u*-t}(o&(4?z!a4Ih7TT>)-Y^vMIHZi-9C=J}}zcs{KPAmQ$y577LfkDS~?olILmGB+#IZFM$;LuBYJKfv-
L~rTqJtwS!Lrj0Qf>V~fN>m|oG@LNSK2vV?c!{M2%(6|oul<12h}pdlQ8yEfIU_t?Hr3@dduXvfvPZTwrSH>82MCC6m81|j^^P;X
LIw;XAwtJ74Ik3?v(}x4e+R{BWySRQ9w8U&ORO0Q*v#iam`n+0-nbNqr>}ZH#RqC{?5Ah`q%(Q$hROjDNh6F-
Xor$|qE@arN8X6csy5oo;Fb8PO$g85;qT{=PuU!=^IWN_vRYk5EdC_6+T9;H?Vv6%pZAQ}QBT^{G)sorq<>m3<HdV}Iv6v;AI5tR
{b6bMog?Az9OlF^clpO%Hrm;Q%-XlQbf8)6%{PYB1ANgjMap)C<Zol~BOUgeB{!H)qpHtx3VJ)N4*?-5hPHO=Zb6+MditE97&cO-
Nc?|pbk81Ex3QHcvV5o*7#*zN_dEeS_-
))`>(#P&!1m~jU3tAa@*FAS<8URDdDU1;b`eh2@G?2mvz?eRXb6e+n%PCPB)62c{|k%&4q@GX$e8W`H>$Ed(u#*6M|@Zz)pS#c@x
{ujrd4AKe8jO^7G8Y|thk9{U<I7iRD5~izn9SLQ!S|yb9cF~o|&BESWyO9;dCp>puS;<2(sDvfif8DR<wsP_r^m7(TFI|i18VV_D
Ub}+#=#(!ODM*$KOSHPIhtt(QX-
b!S%&+f^!=ijA%CGDW&?TuH_M<@C+H^e;DH>@+{J+OlUI16ya7}^de&fjF5H3S(+6U2Ub$F9G`QFTO|jp+Y1bAxY}Mb0-
Y8QD9v9Rz5Yeo`)9cWS5p}c)dD^qoCkAm`zuG<D!*JaBMQZ39{?LC2cdDB2I`k>5|=TAks1-n@*a>?p-
0QOfVMZ*>kmQu=;@>k)=hvYDt8|gEy3VMCgAr8MKK|N6BX{xsMqN`U=2B#!r1u`i#?P)7$iT2QqlGyaxL%Wjg*gG9Bh4v4WU0NPd
IlUu~KdWr()Yh@G?&pX3a*v&Ne8Q*o8?<f-
Rbq%nE?8d09xG2sFGlc4+&5{R#@6GUa&H9#D~Cz2(wIgBQI&jsY|ejGn|ie}auX5|UAUXxcCp!syWUl4-
Ak4i2N_0+}c4IZmT5P9RxGJ_(Ols9*BJRB-
3a#xB{^w54Ms7ZU|oyC#X(7sX)vFx9j?4V9EEr+@22OV37}bIpj!9JT6pL^(hRIXHj(ETvyueL0m&5t}CeAaA$wJYNRR!5UH2*o4
!5ClgtcFtS;I!6f=e&IdT@81khyk2b;~H^*%?sP==d6ntLuvu_lqD?tNHwxp;uEv)dSI_^}J4&eE7Vc}To%;q`1jJa?ijvaOk;@+
EflQ+`l2jw8GJv0vlEqG05bFnv~+&DXabgom=OYKfY>na%dmTf0ulJZ<3yT2F2j8j9UH#yT_0fyCy8A^$)xh9hnSYcK&DgWC^?F?
Sn*s-iXFs?WWSb<a*Rf*&u9ae12E+Rk27mtcbD-sz~C^io|8Z^|P*x<t&1CpE3t6f8J)`E>by3AVDL^tj+JR?`X=KPFxHo+jquR<
U*x~(J6<*^A_bUdG=ZVSAeNJ?${_YwgWkgF<S?Fd}YHey`!<Bi?Szqa((2!!N|Bt!Q`0sitUBgrc1&|auE(Dm4)pL`q&r@eF0@%T
;+$?79rPf8Rn&BPi00i!X(h<kP4bwJaQPBgwwPjE>`o@D~a(a9Y5Sek2%n)=WDB8n-
=Q_eMbN&d<M$~h__T8Ep~cFL_=LXG9KwDpP~`Z<GliLo4YpcyOVs2WlM%3V&I&zr5PgA<R`{_<bEll<ax8AIshK&SHtrq7N?I?Jp
H@aVrZdL{fTz_LgMhp{XyX$pa<(igzEav_?Bzb=NSke2a&5r_2xk70?6n8*ME#o8~w6T6h7**A)fkq0p*=Y6riUso{L@$TF$LcqR
9I&NeKRzTP9!B_<#*~=M$>2r?CNc#sP+Iw01;Rgl$ogY>%D7Lu}A09*~YI-
3ZS|UOcGtuy0!;dYBsn9X8X+t_*Y|Wo2<<U($TQXirrcEIUFT@+%h6aPr8bg%sLXAk2A@BLU=Rxa&Gy(_o!z}K+nZDS;34Sp!x-
&e73aIL)64gBcTJSNHL#)VgpU85;S7~RO^$98G5kP3dH*q{=9j++_^M6fjDAp0mA3A^f-
{;n13J~K_PpY^uv=pkZjc=dL``hN{g;CWQn51k$u)9uR98%XO##T5K-kxJvP0AfSsBg{f#PVw#h}-^}+EQQQ3$mwsf?jp;#-
vhFj1LbE+|s8tSX_&`RB)%%WkgRYLl9HKu5|noC=zC#&Pb!HrK7+}XJIX$OXGT&AoBgerDF+#8aJ<_(z61;TKQ<+G&R&%nD!ZUCv
2&0_ZLHGxl;zGn?H7=Fl4xRE(e_nl)eXE)uYYfS+0JcFGd*jPDJD-8-
5zA*%}`93U$u+&Pv|@eAY*r<(Wk_g@@AI`I)`~EHWBWXI0&pr&Pbr1Nzh8tu5GO7=3EAOU`9yQb5p}u3Du-@v>Xc7!-2-jl-gvMm
ftLoLL{z8v@jPtTs4B>ux&2QbUav&i@B1>EJjj+r-?41MzE<hRdX{h52=RZ~(=s$rrytpqixJTLKmRDD%0gqR}8(-
D*~0KY%)y5;OPpS&{J4Uc1<a#Tyv8U0;k|KsJ&2{&RW*HCsROT=M-
T%9lF@@!_~L92;JdMG`_hUK!|171b_gT`Q~9A2kgUM5$}}wJ73^ol|RLUgF^PFkK^?n}URt<jsWy67dBf<X2Q&@Rs1_f<*r<IYc8
wI?7kYpDm3w)AoTFBd!#gT}@?rH<uY~l0byW$}!Y-
hnJ+D=I*kBFRK9D$H!)hX};&T#0&ggaZdaSD&8*?2l>0zFGpE_p3U5ZjcmO*uff4*lWHBM#Hd`Nt`~X7Io0j(tr)jO`3l~1bKI*N
#)>Bt-
s15T^X)&icW>qGL4Tb7E5?GcC=OkA(Q;?f33J8z4@Apt?02z+eK_~@@^x%kdDm{C$c&vJdnT{Gx5muVc185Q!;{oZ?sg*jzZ5R;K
AkGXB%JyKH*YtGQ#$8VT))z$aQ&1Er_yNFe%CJkB{!dxo^=%^G;Kg91K^*d<w2I-
GnKf7A_gf$!E`4HNX$+p^NrUh{gL6uRq#1qLGqDCu<XVc%RV?K=MTfb1-
QjWO+Rs?DIV&@Kc3Q+Bud5c>BvQAOQBYz4wfMTS)9W@+*lk*`c0Iyf7dp;R!2yhi3MD_uxCX=69P%0w^Bv9p>*BVZK7<8-
}G8DH)us{+tg<Yy~K^#0?6T3?|OELbYgc7i`B975eF6R)h$LxVJF2A^}opwVe;Y6Mh|j2yAts1$!A$g%litSKQ6oG3M9R|7|4NE0
`DfOasSPiV2wt2*AU*eza37owt8MN@&<>rXRy%j2Tv4k?+RRzehRGiMv8dg@RDSG;Dh67LBvX<9t5|Y$w|Lq2GmBP5irp_9q^AOY
650(G(gW8P^@Dhm9`1R9i%*z?BO~evd;FU)f!{@KW<^10NNTL8TW=n%wutat;vPqko-
&$EAW889k`V^x}F~pIeexvSuj&;(Q^HvE0+FVMzvi`^3FfS&XLhSr%Lmj4+P=cCjl&viSG2D#Qo5TYLzHbTFrY856AL#^12}9cV~
f-
SGJ3Uu=jdx7a^|RX&!DJl=RI!?Q3txURX?#u9Ux6Ko@>`(ek`)nt!GEZfrqXCobX`?Bi|lp*P!o<5Rn%&yat+=xmXjwOJzRnWWBF
JQLHQLjZ~OJKSdQ(x545GS$a>t8SW246=C|Wzjc5Ah&e9<fs;7F6=@O+2#hd$aLOS3Z`~an#44453eC}Gfj8{%2WF#O`w@s)NV*Y
$4O9t#8alldK#sC{0*p<_dMrxaZ@7daDGcYc3upWo86m<OCHRSf0MhR&5zBTmVA0x7noLEThcXWIZT91o-
=CZ4`DUvpw@{vMf#_KB7`iS$UU*5N0h>MV-
i9Jrr00Og>={ru<nMT<X~!5tVP_`&U#7O26lCM{~5o=q^Ye(`x}QSdO4UhI)pDeSGJ1<>#rG>0o;`m<A}V*qqAlWKl)o8N;jOW5)
SysV>6@Xcyc<GWVL@2Zlens({A8JRMw~q3V{E1N>&(2$8ZYEzTHsnlV*Q_fd|HI6$rzZ+;i%2o7lG0=CAF{aN|rP#=1C$s+&xJ^V
5bJuGto7ivMivz5;TGq!CE5GL~EzAaY|%xlBkoC{#$##bSx7@+w6|(ZzoOt<LtQIE)j1r(94`>$yObmp8Pue-
#`Geq?_)?&0(6R#m5B^=2<~Kc2XU>7*O6AjY;o`dnJW_Y6Vc_j8c~u}d>Ee4_b4%z?>gK-
|@rNkVIP@NgrL>b+vYZug)T<^Ycw(~!%n3!Q3=rym<iVhn_W%Fz`!-
Dd(48M{e=gHP3fxx@NUw|>0<*1`$9^_4pCC2B}|Bw7y(cjc6-
_%_u9b!+)Q4IwVIZmotNW(dBMXB4UnZ|CTwb$J$e*R4`&;Htl|QSHRI<k_Qu%L_8J_Y54<Jm64pc28^~G-
|5BBerer>+MbZ+D&>rWF9r!k{5Zc2-
|_WS#W<+!&>;wE<It%=hmNfffc}U6)`_PhDgFZ9n_c#SE=TU%Kbcf7zAYlNDWGSaJ^Ju#J2G|;WqS_3QL%4{i8cQvUb;v?zkMIOG
+BYW2%}D#Bj?hD7%^4QmY_HR0mk$``LT}57@SI=Bq8)401+zatTsDwLNi2xK<PC=4g}vZoOH=DRZJ#;mKfBEl29h><sG!a3sVA(r
6cuNTu7%Hsjn-a?psa?L!_~*IJ*bE`AD^1jNDJ-!IwHA)?ljK(*A9|A{Na{Q&ZDJ|i`;4bhFF35nNBq#ZsFni{oQ-XDiS7|lePYx
O=?!a9VbgKAQ_Qgq!W!*M316Mn0w82vClD+C$$d9<S<J4sk?P%5Ame|x|8J_3Ae4sH{I)H&Y{wGsgFubibEci$35gOBSGifD9oj-
HGK8B}_t1?axr^^SOZGNPqsDVuQoursu%if<}UV$(oV2=K5oRCR}&1hlB^&}z(&S7yH9{hHifSt2O^_s{0_MA7M4X|VBiEvWcFB4
k}bfAcSqMyQD;ryCHcU;X0b{$M`GXA)w^Pbk1H46wXTSH)M4clzmWgF8ON?76H}Pjzo@C3iV)G;(PXkY5mvcP-E)i@69YyM9-
D8nSkN`~ir7z&2jLQ(!lP%B_B5SMf8q0E!=s$LGN58URujo01)TxKen5i0k8wtEF|4#F#EvMXQ+Z%|uESC*P6}@q*dW=Sc^Qwa6n
b5whqRwY|Y56s!-
;Sgl)m<@W92Pwk#D|HV)4Kcyp|pt@o}2JN<=41Q~yjpig6T|^5XM51k4J}eF7KMGrkrXQh7GnP+3suLeK2L8cKc%b|3yWDjoKJSz
NS=oY~$J|NK5uR-Up}PKi-if%lMFXMG?AHS_X%bInAjv6>ElL_~m*3uqzmP-RX-
J(?IHoBimv~o!H@MkI0Qi7wFTR&>J;ulhI1t%>tBxxIFsdvnts4rndD0TGxvc+7dhfg<C&?5*W01cIWUA0!P?h3<%Mv0XN)Ux3X9
j0?qCI}OH33Fbn-x^vx&A~Z2;=0kGM1)}p}7R6U)N$IVIK3n@v%sgZ+lQ5Px)Gpy{rc60xD?uP1z9-
n0S^z85<3vdds^6{w@0wtRO<47r{7K5bWRb@lX2{0c9`v3b6>y2zyW1QZ;XolSgNbE_;?OpiSF#s(-
GAfkU`A^F7`?A*nM1Rf4ACHz6WToFvbJ<&yXMcgM)vt&Qz>YB{<AfY%tw2nuToHEQ@ciS*FsD^~v0$P!@+T_>8f2MQq{b*<|0sKR
Kkf$gX9O<o~Fm{zV6=Q+dXCHzF54E{Zwn{oZH@6(@m2dDrdNB$xHJ%ZLt+@o24*7vob$lf^R1}xPKN%2g#o@8EJeInksBW=&MikA
ijl6>wk&%(>4qFJSiz^u=`?z;c9G#ifk<L?OEMSMG8Aw`b}3p|J42H`yXW;XjDoFrqpZV>W#Am&EVYnn2z0{n4VG;CMAkD9gS&86
ZePvNt0i=5n$Q<bsZ=WS+kwVB%JU+2kckz9qkE))yS$QUAv3pNkt;TBa7+QZE;mp3YQtU#>)gWS&<07>`eBi-
0IFiMkPB~yZjeO@>Cg?wKH>-g`#WC11@4-
6Ii!+nC0W@_w3UUjDRAP*w%;Nx=Vc*s6%MTUk~Qc^q6xPkya9Ln52IzOnUKl6Dki0Cq{-
ji2Lu&fj9Kp6i}RGjYU6@u?P*BPP*C#l@-
Qw?zON@7JM;WC@o6Ikd~bde@=qsQJDKde#!STSQBX)FI{qOOIvZo*&oHblg{y{pw0kqhFs!TEa}2;4mk)$VR{{|-
Qa()@jy5UqQ)DLNxM3zcp-Rk(*w6uG!0of&hm4Jq%xPjZbrK}99OkWe%I8vuJ<7id!W{i)xzdYVw==pZKOkQP1HTrk2wOqP&SxAl
x2J_YENDY&<grLfKKCsq2nYl1*ol`yPjDy9k(8eJXr^H^x4cZ0md@shNUS0|~t2}Oq$hfV^JOQ~$@U?!52s$z6(mUzRfvvx6UCbE
{URLLe5Oqwtg79a(Oi?V&7ZUR)UIZ+-
|Tq<YF(1h&^07&gK<<zaFrS4gyzf(#gy><50?4a0F0{EuhmR15QKC)C25kO~nyZD^K2~1|?cGU62KU;{gLgd7!XC<`*%zn~47iD@
)EQleT?k7jo9FhG&Q&u|>R#3Q>iB}^$N0Co9?&fn%8xtl@0$LxKfSmi5FZ(mb+HBSwZ6M5Mp@nz_BO-tc&q7`EvOnQORPZH1Et9=
|%5FJ0Mqas3rWlMYW_&2WQ8Pb|;$Hynb`cYdjm`41LkyXt=I<;tBs&HlBdvHm+*b3udp~0cT0%l&+4m-
8Jh76!=Y}hRXm`8>XUKc=VWG@}_(f9StHDleeiXbY&=|Ct2%Tz(3u!n%KT9v7Yx;U!xvLNfDt56b{u2+DAkaOOB<1|?B|wIV4$%s
Qwf`^eGbygQf=gsR#1|=BnR4OR>lGQ+NHc>oW?@8!y`)1~XLBDv5LfTdrOQ+>ktleC8usJO<7z318wvdO(d(Xnn8#u5a)IE(n1i0
Hy-|GGR=+TD4tP{lmQv|LqWxqU@dtZi^_mM-
f4jlva8hm>ANu3;LHG_Cw_JpYoP&NO5w~eMo$lD}YH22Q0GB(r59+@<9EyjWNd~&xaXjzy&qk~0q;sy4l8U@zY4lvZo*8S#Sp0wk
Jj_U#55&&Tq)abz3q+C_d@R4#g+iqI&jj%5FI$Edbc5MiPi}dP>Smt@boZbT<cHb3ywto*lO2I8ADzf-w_d8+VdfN5x%9-
AN(olqXMkp;sr<)MXNP?U1a@YFavE0YAB3`&YyFzq?p}u7iRfbf2~Q-
rt)Bk}IKo)HaRLEFQP()H)WZJ!iU?jjn_&6*<N&AY=}AYW;o<D4BN}mq?}VAwdVm|0M*&-IBIr~5Ry)UrG@z`-
<nrnHzD(!+*`|UfqzYW1&q4iK${}om`Xf+-
QgQPBztZc`zq?Hr`Kz`2`yFB}r0v}nSq3<}pnCk?;j%<oEb4S=nh^t(h6Ei+lZQ~Ap)Jr3b25k=vHG;VJqz&C#09_o<x{b-
qb5lmfVp?n@d9SgR$ypujH@l50qq1DnrerrmgPpP&irbYPI%EJE=Ujd*=p$k$ex%)b*B>xOUKy<4&7QKlJf_IZ8n_%dx^WJETkJx
TAUVIZz{H9U;iLn(9ukF0qdXw<^JG;P)j`4mxqwJxm+0s+;ch0OcmF*y<oRcrM>(rnSST6(q*itdhO|qM?B-
KLViQh#%_A&kp1h#hy^b;c94Mxiu~Wu!W4?=mh!^YHH!;%K^XcPa!O++#eA#bX`HVP=z;ENArRdgS5KJ`mY-
;_oKl0L>yH0j4w&eppV;mq3c9niC?9i;j^dC&tnm_qSqADIaW*ZMHe%n`pT8-
oj)ki@jKz5gtKRdLDMjpcmDgB0`Imsy|JY3L^<4@a3S`ESoCB4oxzaWRVrOfh%>b+jxgGF&Fbo^UEHpX2D@Gb8@2mksmU<TTNMc1
B9OFwK$=`<&V|tFE%PG!6Gn0#r#GeU++$dp>{L(%iVbqF)Ny@g84FuCg1h`Wyy{Jn*&MuXA^u6>M<jnntEr_J3cqRugH|w~H6l5Q
_mN0!UQ@m_bBB`adV4bbN#ejLX-hU4@(Y_}Im4d);I`ZMessK^watks+6Bmip>A>a4kpuDttvH=n2XbMs>_1+lLFmyNZ7P!VwW}}
q2yeCX_v}i9b>DxRzFO_z+beKv93mDIAg#<vS>ErT`b2Mqr)9H19z64|vQz;J{B3dR>ZFqlwH0_Ok~BTDj%+*sxA<|7Gn!GIFexI
Q7O9Pjfh2heVc;m}DQIUy)dc}xoZ-uo(vIQ|-
4<ao!w8j<?y5a@s*^n=?f*T1>6y>AXS??AW5%pNjw=m*R;+B>`?$^i)7sDU?^J*dRMHrkG(89RoD7udo&%*lfw1$9HM8io&V$eSw
ZP}_3R9Q-YHB=}caAg48yF*K(nkKnHw!%f@{b|zBSDsTTwYv;sWu3(^eKks5{~72k%?nogl-`1Bj{$8B-
cgoW_wTfP&6HZiOO)}+Q2EEf}^dsNfn9IxwUSPZUC8d%3VWutIRhB=0xmKE)y-
<6AK9<L$E!^uIFWMCOmQpw!z~gUj;d~$&mHQbN3G%FH359QLk%zq)bA=Y_vGhX76{ZN7sRf4{)N<v~8#OLlG+@uc4<@z6rG2W`9d
a#NFJF26`DbdbKUVkV}U?&|_^q9J-2WQ1dC}t`U5O%~z<l;eRoUl{y&rjrA^mq=eF_XI7@$vm{PWq$RKabj7n3#q{!HahARnYg-U
IF~1$>Q~o_NQaJ{!%5GiIb`Sr@#Dzr2Av`=+0k!!mJ#szSi+9JGLRT#dgCQ**a^dhOrLIa+t(t}2h`|^5^d-
%QaN;Fu9Y5{lrE=nucFAx}q<+@@LtM?~;=Y>#r1GZa3{4|UG3ojCAQd_>&BD6x9qth%3{SZ7JMiT*Ek;=!>y;r1_(Jv0MCA%{<g6
sG@rA=3fi82w0`E%Grv4Q{L=QZvX*!bFE_y#Fgra8FgJPS-+(P$VC&)wo2LP13AAe-DU0-ZY^QybEmq$0|OtI-
8auU~mm52sXKp1H<2W67T7+^yu`2$kNbEl<@>M{kh3p>+i2W^DIqT^ys(N?mRRGE`|pC4r}cb}cnurJU^fHQ(lbPM>61p2KQKL<F
ji&lqwRs`F}<8B%y7}j4`#2cVAZ;tn_F%b#7eMH_%(<i|a%WXWLg$wk%g#oCUBXU2NKe2-
?I|mtcM=qkHl}^ntSDF)4o~oC6vhVKu3U@1|%}#As#@{<>r_{LvFU_re!UP!d+{)eYQX~*F_z&7vGG!a$CYzApc_TC$yZ-
%hc<2;3wXyZrAomq!V@YZC*;uAr1S_e-&E-
|_kcB&48nPJqxTWFzMEGD=d)Ic!Z9K3^;JeGW85dB?dxiu|H=h(7pX}A*yh|Px)3uV>@`IVrVHbei=;M7gM)?;?B`O-
+g%LM^Ue}9RmD45Q&~#49_6v~SmyNlzJ^ci0)kZN~#UbQa=h^bGEJ-5hEfC+4DY3Yu#q*QdcmQd;7$-
HRqQ#V&BY_v`$ShCsyhhiMda%8+Zda0e4ESdJ<$=SMokLHeYmf;r3h?tw>#Fl%R|)OyFF;gKPc`6)*v|^!PPSKbIz*$*F!(^5hoA
{s*V&8U;(8yD%3;KbNpXYYTgx!8t>ajFRc=^v5>rDQ%=b~U?_ezVg(-hnr-
`;JO!Af9NwpRz6o@wf;ruI5!iY*I@J0(ZB3QoR(y6kFO|;e*(j7=R+QY~m4PP|;afgy@eVQK%N7LIqyYi&NOJwt`mQcoj@v@x4!4
=*#3P<qI?n9oi=2KKFO1(l%5Hda%tg5~|wxkb<lsLba<`}5AXw!D(36g;q9z0}GcZTG3K#Q%S(JaoHZ0$SPlJ9PgnG6hpG`-
!Sra2@3+{nE211`!X8S^yHbdlA)#iR%D?Yu$khDaT+a%l(TyP4un%nI87Y4QK6tWL--<?>5K6*<$FCCJ*-
#HDeZU>$b;&^r9hG8>=dB4lB{X{ft*2Xc#)lK4App<dmay0lVd>p=2_O?j~SFcrp)iv6kUurnIFs$hxU-
mh0d754E4ZU?oNEY1n)xIL1&jUVzyCTCgf{@R<MJG$hf%EU%n6hr&D=K>NJ5!XS_V-yFLWOFDbbz}r?7hn~$feh*;5CjgBD<$cEO
U(-H%2|AnB8-v4`|?PIB$@pP{~;%jGHk4}a5zl^+ded|3ZA%IfjtRJ>Zdsl=4s^XF-$kF-#z|Mz;S|K8M$)X-
$o$m=?14hwSPei^y&Ln_NV`<lnava9!A>t9J2!tD@*@A*6sPKy|(QN`O@STWO#uU;0F<5Qgq#(0Sl0kd;8G<0F+%pE!QcH!Fn#7m
LT9pdFo1qJLU$O0Oqmkw_ITVm+yZSVWlz~)#(8(-
g{QJuUI&&)A4b}>?KRO)R?xPGVZK0Zg_jsN1(Y?og=%p^NoG&(WsVpfb{)WSZ6dxuvhGb8}z9qEp!2wxA6e~ymb{SYto--Yl<8Pc
{;AnRp6s)SJDa*JeXt8DD&3kqRYy%pUn>sxq&|u(?$XJTyIGUChqU2S-J$B&$Q|bk26akit=}J&}0o~Bq!Xs)LRFcH}o-
m2S#nioXYP<UqfZSjK4@5wDp>l%kC=*MzAF%g<g6l6kAS<&}|||s~d+s`Q!;$$MbU8p=h6zJ<#k1u}QNNF1}q;a0m8TQp;$$2&R)
H8-
^=P*S6$a<icIFU8HA5;7FNNMK!(AL}CGaGwN4OZ@>m_Z!4H(*Efr{P5OU&E=5cRM?DLtZ@~?yiGmqcensBMG)0PFj2!5JY&=XRz;
o3uf@JGhHZqZ(yKD42bQuEhU`h_knFbXh6WsRMqhVU9(Gm5Jf%sNLjk_<9QI>oo!3|spOh2lDv4S}!N^S(f9=K0cB8Tb*6l;ScHF
9ILZpgYd*b3fiK#jbk|Hj0pLXhxLR6WV!fzu+~K4yd57gQdfN)AVn&B?a{iDySJ`E@-
mTbZ?;sM}=(SVLfEXxmH0@PMbZD$>npKlS8xG&Vaojsta@qch^?TiO`-
yp~My8Lu;OPWpg=ro}I_IL+El;Kaci)yPxzIz%<GZAT@hu*8k-
124m|DI@TH)rmc2bbFS0einu|8r<BKIsQ>lx)Hm5seb?(eK=yx#zJp~_wJB4Ki(61i_KjKEM&mrGR|l0HX)JcO?noRN#-
`y`59ah?80e(N<=u(ivv6%ZKqbVt$dJtf{aCdILrNI0ytA|eL*X$d4l;;eon>HhtNra@1Kn4bA>$vZaG;JXqY(^bsa~u-
J)GV1^~4UvM*ztYw%oMvMhqxf@{?N;WB#!3P{=oBsYH%_-v6-
G8l$e<Q5#Z#OVsi7(`%=%^mpTB10Xh!B>g=Er7w!)AtErDh6U^YeK|N9uxg~(_~AcoEHu28|4g>Jtk`|jnatsOJ<-
rS;TX4`z|DFX{j`SI%g&DJcQCLoK=<^;rrXNXt|A1ylmL0MJ1BrLw*>D652yMky7)g=N-
3dVA8Cl3?vDmKd|_a%)^ePNG}u5$W;O(LY;{e@sV6*8yf)uP4e-
ul2q?f&=`tZ*for)Aq~pHs&K}%BU0AIN+Ml#XEf*U90;3*at0ROn(*DH>%l%RsL@sm_?Kp8878js#)?2Kuug2n4@b+nU>Uz9HZ&B
~9BDSz382Vo;S&Xt2Cu^R3h1kW+M;(do5{oNRd13+4Wg?LsXbwD=lvuma)rqwBVQWC7K+4KWLk-aT2(FY<Z^g7Bk3@Zd5qa@ZcFE
A86~d5umd!z3WX9cRd_aSbAR54*b9;Wb=b&zGWtEEA3z5+$Xp?Vqm$u?kiLY={sjG5(oe;d_X)s##7%FA%emq8_ULr)Dss0x5fQ7
egjKRyC=NK>7aTcB(0COPTv`CiROMHWZvlR}T<tRsNp!HAu&SpG6rj9v0!Ww47YRPs^8$m+K8!?wmFtT`YGN+)I?j^mXkA#fpx`E
r+6w%J1b5Pp$NeGa4Hch?4yw_0peSIuc?>P$bnNmi<kfWYtDA~*!}A8E<?8qi8Cz!%qkyi%WDp@7YF_;HdrJ+bsI0i|7x;iND}00
VzC1t`RDIt%UsdDUb7Xw_CD&0nb!@G&C!DHZ5uFZ&;)D&`$o_oW!tvzP0-
o^F^`FxdH8(qFH6c>Bvb0})74<8la)8$fZ9fGuh|*~*bTl`kF4`>BEn^;?cH31yTGV^QT@aOC)TIf+1oIOKvt5=R;R2@9e~;M8c3
OS7iJ5A~8_q>{Zp{dj?XzGe5A|;&54yr0s_@*ZF}!tJ(n4n2UrjF|rHdV;?=vN!e$h2oO8yF54PKKa3M7?7^X4nzCnS#*5Z;TQ&5
a|X3WhK=K4OALyzfD%_CJx~Muv087w`+DsZP)V#4*%yJ+1vd$nV-8lY0&M1-
~vTscx95SHgY}Zr@DyV9~|>`#vW&&}Z$K^rH7c7m1HC&n&z+_%mN$<2<(r+98BTHw#Nh)QefU;VbW7stijV4ertQ;t3Y6sTuxl>3
BVpCknq$Zfb{Mc4tp&l&vJ#ZmOoGhjmXtna4}9W^7=I)fB<$ugN1&#W*+qwC6+k=hOG*NwG|rk(e%FTI^^JKRh68i1T%)@2R2rgF
k>Qo5BBu1$+1ic2rgx-cYy%8579go#S!$*7@#SZ`gp|3=GsBf%o=8-Scz`gY-
4N)}ag*rb?(*UitZWk+wWB<z)yLI@NXq1YLSY+p}#!VZ=U!>&DZSNzd;hg|$uQSo8a{&o!Qo{ku%i=7SxfMf{W9!fDkMWB4TOn-
;hKgB<whH!7Now;Cbtj|6TBCIO5M7{(pz_^h99*yc@4BA)&IGg*Uo>bawl>N{fk1Bm3e^$%*F<<Xpy;#ktSaB@S6C@po8M_Lwam>
%tfSR{`v?Wed?w2csMU+s92Rl}zP8|cG>ZAw^F`mkvPgzC2iaUwn%W5b}ZmRa$oOW5l^!{C*(jjT0O0Fw3<625NI)Ne}9jINp-
7k@@zGzQ``hcBn-al4_IZV-;h-
8T&m35Q^KbO$kg2OiTgO4G10A=}HzE5ZCJ{3!P}8WXfCZHvxhzA2^Sziz_v@l?&`fY{t;^IVC|dt-8M7+fQIHVq6s-
zfc;2iWayb<o73dNsqRJ&t|nPZ4ZRwNR>kisq|q5G^{y5Lu}sDF&G(Bvrruqcr$Y<*Sc>T}yWI^K)`&ieHl*%z9B1hrD}q#Ru#Bl
fEFJS!PS_*HcaZ*jG}`Mt*GMBNitPk$;W=)K4Pi#ViG+TPXG=F{++PCZST$%9A8<CYtz<3YjUvQ$u}Ew#yPO<*BSQ<hn-
TeTxrUWO=K2C!Ammf-%x%@zQz^-t{x}9WbC*fwGVZ1m4Iw-3ipg9!zTdl=Q7xcokz(G^4&~-gH-sPu*b5JF_ENRdigFfUf)-
ki=`HetZ4Mv!qlT`h>r)uEV5S;(5_M<-
oa15BX}}S`KCQpGG@!wzrqd!qT!bX|x7D=@LlE<sTo>rNWakrz>0mY@vCOdWy(djVQb}xu)d(MdhIR91{)Rn!t_oWU1Q9N|=&*6y
F|7a=w6sxz}~r_2bI+H8m`vJ4E*)&T9XE%}YMd(Z0e(nCNsK-
q*P?LNe@?mdRzyW3g5)Z(yQEl@zHju(ib)x<21zqz0sAF{QtOFR0~Ya)UYBB^P&cV$sNts=*mr%KLgbSbv~i>9Tw)z@P5y#Z=xQ^
i*NHtI*g`OW_LV&wJ~+a|;q&d1bBy8Xm7_E36YfeH<nHxT#@kSjN)KxWZn)?7@be?oysJa-<nEj1h{=uygv#-L#w-
=lsmB0jzn;xXY0mRaR{uTz2Yi!I-CSbNNPxTJ%FE>MKUirW{hO?d8DH2HZVFoP|hRkr{h5NW*B-(n~X#IFk!qZiV_T&zG#lSp-
d!5hyi+ogJTckEbU8U0e_PJZr_UUBjS?`Gt{j^6Uj&fYiG1<#3-
B#w28D)9Kyl+78;;W#yb(mrALk==p7p0aiq|?Fm?`gU~0;@Q;1#Z9oCv7`nT?q;E}{`@0KUv6c>=0K@ew1NWW*#J|ly6U1*4IPj_
9t5qQP$gTDL8IDMFO}*xJM8>27o_0#!*So}`;U=D3s|pVf56x_C%gh)wx+=Z*$b;yvdOGCZFh~|u2|CjU)SzTLZ}&NKa15}?EE_`
A1dO&XcxVYZ=y^t@>zlSQG8-
0KTTM2H?|)!hdtehEb4bcs|7$eBc;i1jgSklWMDNEoi}fQ9nyD`s6;ZNT<Z}q^VAXr8t_BZ1vImaC4fyL?IDLA_n><ugYK87h`>M
~E9YJ)Lf`#c`n_X_R{k-
xtE)YFo;rAuzz~Ch`K@!Z?6+t2x&;Hd2Os2mxkMeGvK^)w1Cmd=I7oYVaxR^qN!s4QQxq$fqoH}qBDA8MWiCAHM-
D@E4h7b2jlbgpZI`&VDRV0Nh0rVb8VXRiP)zW{W3)y3+QP`p;-mhm1q_1Ubj-hU1BTe`Z5>8P74cA8p%;(IX*^}I!;L;&{LbVt3y
;`fZAXHx`_WKwMlujq>#(p<e_)IJ+*!F9B226)2ZZs_Svp`D^e07!q&ZoUzksH(a-
ZF(f2lIK$kzdNSS=8@_o=w)~yY_7rOppb|igjIy9)&D%aVE6u?eD|_HbrBCe#Hp-
;H^MJjx_h);SYpspF>0?EkTvT@RL%w3eK*cyaE`mDg?r(fF}$=<NSgMpIHY8LFP2k`px+9^z7jF1dDYBu6oY4z~i|J*yb537i{ZS
8a_H!ZGHX5F83Xf4<)?m(><hf5HaRM;gwW;cLA8mwRx<*{yyhVe%D2cn1fyXuz1=~m2Rq1v8Rq;F9B`tDt|cn)xqpNbs0kLimwy(
b?G4S>KxUU=DFEtk=FN2?_lZnbUC&KCfhpkqKJr+3-8!46Hlb?FM`=)XMzzSpUy!q7*H<r^NpUd&e#-
zI&&3_BR++~tHgJNInIw()^!L&FZl8MUC~gmU}{8D?W0~eTQJLPVd*v5+x9iqE-O_LU0mDVqz9iS!I~!;`mFOr9_TrHso?^NoCZn
!RL~d;cywY=XiW-E+(n((#cQcCp|3nuJ#dOS$(7UTKh*EgfgD@{5V_i+Pg?d;U2gx~0*S{OgB?&FGdy&haV%c;=6cQk3)gW%_-
kT8yQ9mR5C_DQKxl2uegj!ch1_9!JNu#inA=Ler@0Tm^8I&Rm-}zie09d?t?8-
kZ_?>aA4NoPB@pm?9C%c@%!bi`j(*PtP`)UWJVQJ&MzC2us2`o8+N`+_9PC11k0pC@Cm_zJA4E-
zV)5IuMY<3bA&}&AC@qBZqSHL05qzqniloI3tq`IVQLC&K>O4!UtbY=H@`>QxyGr}t5CJqyNc)71&{N&H`Us!Qa02FC6$SwXT0<9
!$&s0q23Mn#d~bUI`fDf?pNS&1h!6Myc~zV--qGSV4Fo~rTQPC_&q}wV_FiIC;Ch|&Olw9>9yX53p}}Ze$F^!}Au>H#j$P>=ufH_
OzrCWL;D|JxDe*V^gn<~%;(`3L2nW!c>C|4F5%U$H(gaB2v&SLnxZ0`q*Cou+N_ZFyrLL=c$cl{~NskL&%xYw;H0^=cIhgkMf8oW
Q1b?n2^-
uKuMy!`nS}>Pwr(5yrF$wR`yoWKQ;bfuCbbE)oGw^lmS~Ny+`@5uYPOyen6$PhBu3JtZ6(0dKj#xMPin0nRfxv#f0w7F%yoggum~
LbkGM3<)aeL}fEN*!;I?KTjB}}*%cll182K8J^9$u;b-pp;;{kZ*~Kp-Atz%&My+zJR0?uzD|w{BmZxS2;en`RxY?mlV@yR)ZG;n
U^MY{pa;jN5^>PNU{KzQt$iO>I6YZA9+OshSEtt@w43li0omdh<Ik<Q^rOb@-fsD{w-
iSDjQcjUaQh4admI;)XVyxKyohk61ms)GB|Ad0y51yArq2gquGIp;HS;X_b9i{D7LuZoeW?{*=7+LuAH1Kyu%?cxjCV4_roy_Z}e
SR&|w~>)5?#q6uxK^77p)|4NiUWtf@ihrmv+W5ma=$Y~Yn49x6^uCBzx*tzMc-cM?`Di9UMXJI4MBur$oPoP#RL<C-LM~Dkbz-lo
mm%AUQszu2p4Y=@!GI4HqVWBHu|0$i^70nl@^(Tb8OnL#S%tJP*eB;?LEZbPE_dp87Y?X4FT)Wl$7rg4FELFP`{r5aXQ3>S$2sX%
<Q^Ms&|08He9xS}QPYciaXqK^qUodfZISFFF+-
Ur(z22`f*9YDvmHAZlf<c>4SMFWv;Ir&UQBHdd1mV>IBeD;<jfEhLzcf}BMXGe+kVb}WkH)`e_IjRGK&tIp*siFF)*v*FZIW=#{9
dU}(2Kv;lJh&k(hL>|vy%-;sn$Ub7!CIkygRjAKUk<8&X(iK<i5JFpjxL3mP(H~vN-wh@+{RN%JesCit&qRTnN4c7#VjT)E%6NS=
4_8yB362NB}tw8r-
mL25RUc6RB_|`3A5V>1b#|X>Z+O1N%c?7f;1(xgaf%W&hyvlsAkcD!%Iex`OD|=0SxUjRTD@+Zd}$S=dJUdxClxqTFH24;9=$1J|
QN8;JY5u)I{$;z^XSXvDe8H>%1KAYku-HU#9-?7B?MOz+QiJREHro94`PDWvYR_kQ-
97+BnNEL5UR=W7Hm0}v%Uz1=BIE0=b*HtC6v#{$CV*0IZzAN)_rHUkZz6qRWL2MHiOnc3dOFX>M_*1RMWQ_o4_JCHsszuV1NhoHU
Z0nLgZs$&L#RDYCRMt7Iw8=vmfsV#IJ-ZT9&)Jz<Vi}Py<wyZ2qDe8SP+-
Sm7WFa_bnNjSfy)6vTiJ`^F3bPxNfo{zjfbs>I=n=!GtjSdQq-0oaWE<ZqTFkANyF<l<a<58|mzl3-WBq{tY5j}-
L*Y)9=ejvtAFCZf^}kKgSmH$jV+mt80xzbR;sV~{z5#(m36nXUw7AH~$?{VbC1Ggj)LSFM8i_({s04+07DPxKgl5kQONO04vn#R+
Mz=0=+Jl(6KRbHKhyH(&2e}&`5j+HGcU?0br^>ADcl+Ant`J~T!#{CNv=qMusJ;P+f=8RFUl4>7ZZy*KRBbvNSYzh%1g59tE=toc
s7FVC4HYX_hNph`OmNKJ>`8Is;!xH{wCUCyv97-
sM1rWyqOb@GYsQWXUS{@4IZyh2hm984WW`u)iSB!LfjM9_u$X;MG#0Cw%)nU&*5kYHURJ*MQizs`#<L&PnL?srwWhDGr=NTikvFJ
1d%yKxjx=nFK)VX5el9txbW%N1v0EKr)y{!2lU!2M!3K6;5Y6+WqZ{|tgz{D%q<j$Qj8oHe=)pV$sl*`>5N}-
1907ueUz#v7m6|SQ=>Mc<U?*mu9i6`+EI#7cT3k$(x6A7PWJXpu!ze+Q<*gKfStmNp8etmHF!sdE2~eNq!2g&eijac%5M3}<%mu{
}noP>ea|RNxs$9xA(Od}E)p6aU7U@QWl=2J>6#nLG-K>Tv=|O%-jExutbaWi>%+;wGE3n-
$1PoUKGfV2ts+m9~z)SLo5qey^N;Ro@G59mm>((OA4cIHYgJF#3FpikMppovX2CL=`8kCe4c8yaA;B^}H(#jcevOY1-
ejc%D#X<ro`<Js5z}h>5Q&6#6hp9n_B>8@-Wy^<z{K$=FqvpYSCrSFBybD?yqp~SisKwxC8%ykSe72`>I-
oyEp}&4FZVxX)3*M|>ACWdnT5+r1rRlXUQ9&aO<Agg~8$%EQqlFu|c11|sTAxtrtZbFK`$6-
SM5(3{rcNQt;qU{U;M2dkfumdDOe|0JeGZxaUCX{2y}fnd(`^l2LcH+~oqfqthPvg$N|txr*gwj=g1nGV21=M&^~*4f67(uOn=j|
eP&H~<W&;BeV&Qx{ff=td=LM~b>&X%;uIHFe4kFc912P2+h9M$Xtz?LVs{QoTM$EjBVf_k_ZN%*KHwUv5i(46Jb));@lX9{R{>~V
>0g=r_L+Ie3?fp=SHlDXthfP0^b|^rz_K^J@I59BH^`k&l5SHJVr5AgBj>^3RURbg-
?r9w&x>_rYZa0`Pd$74{`81_dBFnJI$kb*NDSQ<KL{>R4H{(aiJ@xpQzG<rq45ynCzT~I_Q+SNg0vw9yzVQFEiusQpwgU=?4rtnQ
mXv*{{B|8&m*e$874pQpUMu9Eo)Ay2L@VxqvPuGD85-
p!!kTJkdV3b`#^9fQ52mWJ(shKH;6V|nIrW1T17UArHF%y%KBpayj5`}qjMTTg3GSM-4ql?c)N|Wx$BD<|zrZi-gqTeaU6}>76>f
KI4ZaV!<n0lN#G}sv8Lyt&r`{u8C3RqBwlZK4=%vd<H~!Ld>;#C?^Z|}p_L>Mv1y3MgBm8lVtO2$w*$h7-
d*|6G39Z!@ki+Pb3By~~#@9Txa<%5T5sJ!61Coc?eaYI{;u=(LJ>5dS(8Tl}kYd}54M=yw7An5_j3vWyb6XgqkOVkob!m5eo)G>c
<#g7^@O~)|N2~3LjrymLzXdHs%#b9Zn~N^(Ky;b8+djX<B62K)WkmITFR&&_CD(hS@QBv<B(7KF!>jna_BP@#Ydf!dkSTR5F(PQl
e7SyBt|DaM1yzCH+&m-FBQPuirG4NfL4>*8O?)qDM3;&(l2y=FDreQ}INWfbN_3vGzF?7DWw0xQshu6usFai{G6eqE-vSVX0RHy&
apy5ZotG8A(*1S#v)kvRCnjI{$?@RCz18;-#d1}!o0Ux$mYf2;Y`i-
4%SVII;=lVM030EgAi6J*sPKq(RQ?(kevFvay%e3YKRphD>Bsr*;KzfN`HnUkPVA{<7*L&Ew!|@S*YuwEyg;k91+sPdUp14K3#r$
h-pF#o0_l}ZWFJq}sLJQ^`*Kb2Kr`Oyg|)c@uoEyW$vzU`^n_?{RkudBq^g+TDB{Is+XO3HktmeZ@gWEfQ+{$-
OLk4UX%~$jw}cy_0=Yv|I{6}!EsUCc%yNlDve}d+BA!kCKs<vXJ?Ed*-
4RYUH3Onxa5EwF4t%S8q|+*0+HAo1huaI&V7qlGMbibJ?q}W^R;wp1KO@uiWs~&Sfi+84++YFzbn+ZdS_%(FsyGOv6o#{=!Vboiy
acssdc4{FrpznA8pw4KBSS;`W6z+Rlk%+cjS^q!zWzV1rUq9Y4@a}2sZAJ<%5|JAJhCq~?%sh8=1w=yr)JHVU#NUGlu6}7a`V?Q{
w=IT=wuCE)&QC@#E$F?{Ei)qty|q2;y)N%){p(eQg|WcFDFp8%%Sa~Mpd$K@~8Dd-V-BNqtBGxZNQ5rz}l7O;Cm0LdZ*^rIKB^q<
fUIpzHZc!ddmq(fb5DAmw(^d9Mi4U!nJcHz?FHTzxF2fCO)p{`1d>Q^WQIY(}oGs%C^!r`i=&gaCVg)gPRDQpOP>GJXSS4Lf0s!t
O*6rWK{5asAr*rncv+2-4PeM-
#iYd8pyoPVa9h+zU3#Ul%6>94H`=?<=e>1ht+t4(5R)VJZJOa;IAX63M8tIkPoP?5`)BlM=_7#uWUi^_Y~iYM>XZ$j5RPkxjplqR
J|ImS>g^vAlOhwwh#p7CM<ucI>gO?jRJZ`*~+!C=Um01_E;%pp!U$2S_*SqOSTS!wOzS+#9QjG)K<R0E|W17LUJl&e2!TH4jE;sg
+!LHLRtY*5!`<X%?q0JPbdSTu?Z_7h>;I;Hn($^!>8t>p(Y(9df&982i3vU_0T*8ePRM^gVhU>Qja<nJ!Cs`%TMBR(^Vv8EcqWK<
#l8b?c-wLMY>W|O6NRx#gi1$o(1@o3uWwyuBkhhc-Vg1OcowLLp6Q&8+tzrL^b?Y9(SW8V4AWnZkOQD{BAm`z3b7X7a^*G@QL}S3
Wyiuf414P!$r19L=lTEQV(A~L-8|*;06A@?6y-
aB+Lt287b=O>wFyrZb_qC$7Ke6VT#t~fC&OL;7G)z;AwOf0=pOTvKf>I#Km%ok&G+u>5!WIPi8I{e($DTV}!;;`maWa*lCvx325%
GKuAYBZjV_5fEWy_;0bpOHgqD7G!d*!RS|aNW`X;Qw&2bY84!n<N2Y=7@!2&lmNjCKO}h)s!!6afE;5LkeaB{^Vm${#*b7mu=(N1
pXf_bY!AEOk`k-coS-V}(MLbrTVcw?@{zrpvYKOJPt-36)5>&DD@9W+)JH7CF8oUs_!Dv%PXEIXVLY-arg|$+dcW;MbRdIEx9+H(
nl_r#zyQYKk=mn<?o#LOtmlWB<Z^Qb;x-
7=i(F3ZOg~&sfnF=si=brPTemCN8A1*m$j)sxm9a0)X24j&rKXTSTYz;Sy*(ZkYg^&sakVypI&WHV>kHBS9+w^r?66=XA3P_J5=u
QM!2ot>tTem;D(Klx`n?|9mqrB#6@y%t}iyznB6gQP09~}Rx8a}|aMOGtUpxhRq<>ng$stgqQvvWzT%$=bcylF)PMT+w6Tjtlge|
`!af)$X=*vq?o$_CBpZ|G$i13(0lPI}GlhMT6tly(1Vy>2zF#>&J3YwJWlhXzuj&9={XH5e$EUgxnQnaLMS3^D3xQ`Yvl-zK^ENG
Y;C;hX<_WM@EVLirVBz#$?dtLmZ0SNifDpl;&}0|TM&%^STiYnG2ek;p@{P#q~kZ>&@A%Wci0Xe25mX)D4E1e!aev4#=TY<2`JPZ
G=H6TAMUcPnGRgtdx(R%)nQxr@)VI3T+^om_qOYhoO#IQGR)ZPtxm(NFQKQo~yrN2Cx9NQ)^H%zC@Vp0md~N>aHh|8;a98pzvRMS
M~jbYy^Wz60<YQO<nj894Sr6Io*Itp=pEtq^C#l{9e>K{y#av)G=i$n^KK>{%eD#rVd(3DD{>N>M4lD7u}Tb?J@svw*w>C(utN$p
%n1cA@bX`YSp97c^YmLM6a>h6TmW@;CCl6AhPGR6f#3%;0hmi#v4;Z%`%CQ<FN=^mX)l7T1Sl$_0l!$i!m$8pVS;WvPaH+w&KA5#
ZRqGY#yNq(aN(n<6@}9VQfWtJlrDQH!O>`8zGjnBH@wUB@6R(DIgHfgl|zQGopIi1djmrw?ov8*4iRtSksBQbk3JY12T{PS+Sxws
G%weGR?XNMC%K3-
abzFh%IYL?72VEwHvZWu0q#;ZZaTfWHVT4@J=MVmBFYM%O4cd2U|C`+D7OhjZyX+FulBCLRf~wX2&nv)QXPTfp>2x5RWp@-
GZQnT#07Ha<l>Lv;@-
2${GcQSEpNQ{JUV57PJn)(SnxQM$)VLK70f?OZyf@m4n`%Q0$_5HmTFBUI95U)H;}`c+K~4d0Q?uw>%bM2$sHZE@(?{proNpP5l9
CLJ8Q&ix?J4Wf_avBBkZ|Myts<oG>X`d632T9v7kMZz@HSPg(1BO3`#<C8|Sk7S*3RmDo2Zzh}KPXGHAaK#bYloj=c!;?2Rsh%Zk
=dU^n{-
w8fja)uzdGu1KFP~^Ia;6g%+k;=i0A*1wm@+bKEEAMuDPlg8SSS7R$=#sTEaE1b0&jO+6`2xy&<OKTAs1+PJ;Eyl=dqD_$%Ix*HV
Z}lT0VN>fq1PP;q&<0$(XTME;NP;dOj@ei&lo>V~$)gXUT8eP(^UcywhwuK<<E`0XJS#wdC(#0t5;Xc20oUI)km>Vm}t#+wxzXkl
1Kl9ZGg2Iw`_ZIiCEdtVq7dD|A1oDz!`@JCGIxw2L6Rz*G|~3&QlgL%PVzCJ55hoa`&9GXKZJV4SXx^N8W?CX;~Jr*Gn}pYu10NG
F)6=OG{RIDjUfG={R6if8*5HfWlVz7~Hs!8{K?dlCbXDcnZO*?qEyfo4`z?}~=gW=O_TIAHr9(CJw3Hvn?>i&(BC?0wVUutJ)=JN
wx(w+beKv2x#2j*%tc`OC2tJ9+86>8p33jVG6*s{Ii`dEGI+UE_tG8-6=(ghS-iyPoo=STKN0GFHXOsm)$${QcwdqNpN$8MyBfvp
ulw>C-)I312(zIUVcCGtynH)d~8Z%r-nGH?G}vh&P4CcH~!b<4$!nVgOu+eI?Uw8#7iV-?{d<a834}ktcllNh=-
SD8P@1mr|4Gqp!648d>6m3O$!&1=`foR;fDEBZkwT%cl8)Ti8@q9h&`f`n^j0=t(D8q+)J~?Aoh#bT&JMjP7*~WC@N10M9xFBWRM
R;K4G_yl~8TQI$XwU&7VxpO5P0n-
LKG6OKT>+)X4+N>nj6U^gB3Yde>0MF}G`iP^{n&)p#X7Ld(NRuHKdW)qphGNx{xjRf67>o@tiKHVEG>G`<fQ8cSN$CAa8>p2=QI{
6>>{wo~U{-6nyR3k6wr4qdoWcP?qgdhuz!FLL?nFYz#GZ3cV>7z%u5;8qWJ-
{!F2;J+&JI3e2TP$xgDtNW+;7R9FmAhKjX2<kg^~IvQTicb<EE6J<U_#Tq^M}7z=;=Vt5`RgL=K{)}_3(HQd2x_S525F_6T+tNuN
+8OVs<;jpI$VQ`X(q@dh6!>&sNririMA=MxLd1dsDPz@!2GfN!Xz-
ye|*YkT{8V;P<+LLkDPgvwEr%7?aItK;XjRmJFf73{u5XzN5du-
HV`uNp&BYM~lCL>r8l|-22~HgUH_L@meXoi;qQDUmROl_;YST4>o};%R?Hwel7Ai-gKZ?ID`2trKjOObcF+X`H~?Ti@bXdJ>32Z!
8L;kr?wog{n&!M!vH7{ds{}(Ri#vQDj{{|py8)la!Gw8v>rLhNF@WT3osaGF{sElFe{!9Nn*F6;u-t-YNAm9hdtKJ*I+vqSkh8xm
Z0ng(jY5x2{H&Jk*@BsBd5Hl4$}jpwcTM!VV_U8Eo?HAdY{!FAe$kHudy7klpjs|Eg{VuJwA5FIvTlcefT9@`+w#fouF#0NVzCn#
jy-C6l3L-
()SJ0<4gAv#?HOw><>1w(=N|oAXsMM(#ZEO)6tO0&Y%6(m4SNawqDAZ7cXd|VUo&6vw?u=UBJV_vD|!=cp{D7*C{A(g18a_@+*w0
8^`?@CBQ_&euSJPauhsS@A^=_g$Rnasb5_1xY$F8F0v0>pD$Y5_9jy&dczp6B4b46D-
`V#jiO)CUQ3juw!9zSyUbqUS^xQj@`Bm*Ly?Of+=W8Rb<qa8yA(H%1|zFn{ju&%FkBLC)M=p0CU?>&p~K(DboEGxh@YPlo5Xr9W1
&c8k<ZX>E+L5a=L&h5HKw<nxu=xUKen;VSVx*iAzD-N=e9&g-
lckv_7)jL8`r2A10Ul&N`0)bm6IPnL|hKDUXjqnZB#cdXU*wTRjp-c{X9@Us@-
n$X1JfHhU=C4v|Pn&trpP40aS>D=!&Ok@i&|{fBHcF*KisotGt=^OZ(!K2V?OWL?k7L;AqZ~YL5Xd-Lx>&7siUq=DD0nCN>xgqK6
Fg%i1z6Cm1gJsk(FYHDn#Nj=X2#g!FpoGT$kxeW!)6xESRF@Yr>*!PeGgW+Y*ziWRl0DzM^X0I5b=i$WN=U+`fq2K1l0f^~`GfeB
gVLZn_76eC{$TVNyPPf49nu~4|Qgk0@p6r=FFS@nv4OL2xo45s?Yfi1GHrUPt$YI$wFM8N_1$kbMtkf3{zFZ7@75*0_U;g57ov5t
uU2!(@AC`}EC(Te7aCE{*fF><L_X>1skf$xN5?bS0Lu074Bt(()Rhfu7#3qhM<kWKx0)e>%F_rr@5pK>(Rm~sgJB!Q}0f)4&eUM{
=sA2Gu5`*9BTDJB~0<53Qssla>C2*b8<|D$#0sc{3*od%UeJmo0A;(x?0xFod$a#{c$vmvxIJ56D7KT~Q92E`jm8_ml8ajq<GPgQ
27GMW0ddvNJIZOBl44%`QGlOI(Ht_i%6>o|KuXv|J9nNDMB<Ok~Q`nL;~SB+UZ2YTW9?$?2W2dQh%3gk3GYK4D0HvGv|%X{Ssy99
W$(c9PDSOaNA@9A(wiIDU^-N6DhKP#J)lGS0gWtjpOjFpl-
{E$j?V8E|xGGjaz!+xWGx^>(aiKccna*jgAP%0Qz^yxl0cSll`$CB*vsBw+Sb1I+5980^wN@I_m2ml&lWElOfowI3oe2*2wDD>0I
N~HSa?`t%|lbdBi*0~-M94$=hz`u;Q-gA}iStF=Rm5TnJ-fkMHUHQ0nC5S)}Y@7h_hJnPb{>X4c!mv$;&tv$vq1N%WTg#cBYL-
7bfE>gVs=NZk9d4~*sZql7=`Yba;CI-~)J&S$b<Hz1=y7%Dbub*Aw{Bq8&}x-
7pDnd&*mzSdN>n(W<1GXBa!hj(>Iua1_7C3;oIcUUa#t|P9uT>bt@b{(W*sc8@kCiZPG|X@aWI6@qQf(njH511p^lo5?5*GMj86`
8bsuRkU>~)d8g_?T_({HSNg!?3W6nG!Ao-
$C>M*tEOz_t}?t5Re@9}Z(1N_USWk80PP<Fs{Z*TrQ*h7o0#pgZx^8qPzEHUkFU<6#0siMw^J^wV?jLzX6QUDXeZJ$?EnKFnPOwu
K*o5YjB?>2w|AW>U(a5kNOquAUuMV%=Uo9i>B#y1Rz{<)b^+cguNtX{y5<cpS5*g1TsN(feJ=)yE7!hGzAaT9&nxh?7l+GZ@amrY
EE%IW?!Jll<x{ZsFhV%m7P^UGC20eQ(WVdF<1*~aMj`0yU$mCaJ<T5v0NnA=B3f=<^>y|Om$_uEr1jhpNw^)!{uoba)bj7ofD2&u
;4Tr~3@Nt%|)^iP}h0@BsVb19R$J3q{X72EXVQp3lEJa4fSN8U{(E}<pTzF@%J60Yx|`;;i99Xi}dA@;;~!fP*IL%r|G^$2)d0sE
2W8k)5W@MY`?QMCLtWK~?#&gSm!lU{q|P&%xUT~gODgfKIDp_*7;A(-
YMV(ry7wQkTe=}tGkMyfAN!CJppg!nW`0qeVH5F$ee(xf04mY$r2km*=^8>PH7pNZRHelI7(I5))eTdIe~_~B02{F?l+_W3T+7J3
rY|9a@i&)5_Sr!?<;l7H-
k70>o;8vo|k>$LaWy!>lQ55(Y7W>W{<mrgqe5s`C&rAf1IyelU0cc+DS0*lu|Ww1n{T6zbOZUlxWv<_snMpkR=Swj6aV-
!|lv~7w`Mxt-EpdFF2A3=VSHlxu3uWx!G!e#im&g@xacOiJI3af0m!9{l}g=e#FHuF~jVs`r5!gPzKH(uLYQF_{SraAh_6OGY`u}
X<>et~Fi6uFnZmJItXj0TBhA9LH{LpFhyDz_+#AgYe85ct)-4i^CE>7>!1gWn-eiqZ`sH369xCTAUe$K6PnnY>Z$8HvO6&``9E09
3`rey$|klCP$`>?8DJA0H$hka4Sp0zN$Mj+d~YF5?4kmMZb<zrTs+zCcOqmztHAv5#WyE9@$EEay>KLzGzn=<j;N%A@92ZFT&Sv!
VtBVPSW|)o7PG(e_==6rq%z=t7m+(`Ga`N0j{}DjP*-
+G4iSg7j5l3c@qSzjNLnAYCZ9`&|akS%Vmw_R?z?^ha3P02ZjwIb@uf@koq|DMH#Q47yQUCr*lOQTerF!kFSqL?^awhV2N3A6>1_
?PyWGny$Q$JKZtmRfS?-v6Z_d5>tY_pb5JOSn=Fz@H#Y@&ej(Jug^K^`J@P*y35Hj5Tl7Q0w*-SvX5^LKZ{54$5T$WA&l-
D9((Hb_)Cg3C#2qrbjIMu4u&`eL>swBgPMl(`H+!+`M+G<)tniY@;JiAN^+)HVLmB2jz4CD13xnRW-
&QrP~XP+&)h<+OCE7BPNDzNK#C81iKJj&>ugxe<b85NwEeBUFmu|NV^^UTr{_(3Zncqtjv5}cQ}o4N^X`^}A$DLgwy~g1H7O=kLZ
|TZ>PCxSMEg2cm(Y$TzXpqmY>3Tp>!ZM(f%hEL7SP}#aj2pako0dBj<@lAv{R@L<=uT-
a3{=P`C}XJE;xE0R`qW97EWO7YdNmzufwdL@z@ki;k2_NyXu$XkR!#FfOiU!G~)SyG)+);Q%7aieAywIc3!=m1Qg8Pb*qGqu0pa_
NM-D?{XviW8JlXPq(9N^{`e?XW0b02N#^)_d-u+utJmzsJv|#e)Cq#ToLJ&UkQmInvDM}9XWAY2SaI#i-
LYnk{bTPXwl@SE6G{h@l}E9cA3jYOS3bf{Zy`M4^v37oanPmn(jK>xSsz#egm9(Nm{`&@nl#e4F+mhnEZR%Vl~=#L`ch@ysVwzLp
VIj5oW-uKI-F?C_obB&j=4kzkNN^4&lProHBG^k8#-
&Se&y_&#?e1EE?~9j3K!L(QE$MEVODCMJldt3gzQbL=hB%4<N=E%>8R6P>z;ku6;!%!;OiO(VbLrOv7@-
`Aj&uh2<i(%066TyZb~D^%mW;hQ0@24#W8gC{+fao)MRngr#*GFoGNpTPd&e%Z!%G({y}9RnqzC^7;s3fwG7Nk^Q^|VdvljG8OHR
zL{ag@fyQ)mHxp@M%ybySjU#mMWU|CAzGwMT94!BbgAsVS(8^wl@pys)XuUuyRn#x+=%E&D^)cgo&k2Uioj_V5zyq2$O)ODKv5Il
d!o+F7mjSBp;1z|;k|p{3FQ!;&I1hY+pyW1z$|o8T>y?C@m2qN9l@O@gslk482y*Vt{~-4J-@`bfWPhh44CKzzq$~$ge-
Bj8<WuF4=XY3teu%t!h$Wt)gS;flX#ks0h=^Q%jKHM;iYlMmv$zh-yYj%V2t%ro+OIwMmbmaTGjNz*C<o#hjEDjgXwIOf*|#ck8A
D)Dd&c890pY*}TiZ0x^&(k%u<hPqz)LSU<>R2T=;(i*L@tq70tJi{7n><7Ul4j?-
==!(9Hi=T6vWHcfasr~&c0YkRfQw}r7St~b<ht?y~z^X&gwPsl8R4aijA1M-6-
mDQ4~&`8PyKx{q_OJSYfcSDgWAau315Pt(+Z=17&m3gQlgb!W)gKbn|JCC?U&Y_S8Uimv))A>Z@zLF1KRjO4@&$1z9mU(w%ReQ3^
<m>}Zr!EtU)x@*8>L$2Lksxcf9a+JbR@6*tyOz{idc2ZJ60lz_OdmV?9f?9%cRr6MS|+S^bC&QZgUAJAX+Xd!%L_rQH?@^yVv4i2
bw)Z7rOS;qoB5!49kmMVU%Xx9FNdo~9l(;8d<4xgG-5cuj*r(CSN2(~G;X>?`{$4L+UE~79m{vpZ6_f^Uh<Ci98-
a3$Aow{XOmjnproW#fdK`k?xq8kc#_s{FjOZ2Bp_p*K6T`@`WNF?WZshC2C<r+PEskuN^{1hT`OBW#BAGmB6C-
W8O6&ai1e?LsETO+b^lHL+Za2zuLVwOBV7YU&%miwAO0_D;8uJW?l^bvAUpQm@$qN`FXT*iB-
A4lfY7d!PPXts+vz2D}aI9Ch)ZQxZrpEn;wt{jF@u|mYlVMI*uaXo5gxBT3^q^+?s!kq$-
9QzLqg}5n6k;Q#?oYEPKv=dJzNka*8i>T!I7b1K(d!FbsJukBKB&7lrU2HqDgQ2>ptVcuus+Wk#Ah;Tv=xh`4i}se%lG>67-
3rJzIq8EQ)~Ya~<Kh#Vp5pL;wQp>4IB#ISKwJJ1HfIv8zqq9%JaZsfK=aY3WWy-qwq^8(^=79mG%N$2${-
8c38Eol?t^CJ_Y%^l@;4xm^}5_(*3DomnRHwS^wajvJf7ISo#pf?@(9ls%qLY;?X9m8!BW{pkMN)yhC}bp*ixPKNKhIFOR_xy)x4
kxI2)w>lrmDs8%s%z0&>qi=1eeqs7L5UA9N!kAg!;;&A;B;UGdZT@YZ394}bK+?JdPy?0kSLihV{IQ!Cm4HjqzM$Cg?#O7=Z5f&q
M@;bLWgVTYjjW~&Rtp#>vj!7e~}7S@3yYh6DXvCMEZ)Pn2J3Gk;RlE5C_GVM#&$eQfeC!L$F?|C*7O`i0lhi$@t5UjwYR9;8-
<uE<^pNJQd!QrH$VHUJ7L0)+P<c1hfm$0<C-
7J21Em~KhK{pp3bGJ0e*G4=4KyR<xgtYay_OEd3$S#qaL7&%4faM~Khr>Oj@dg5W#z01Xpz6CPFPOrZz45=rTzAzR&%A8Wr1Nj~!
U1BsUWvKR@ZH6wQ@>erV8futi^|7_4EI1Od$C-
EEm3nQ$>#m)%>IUpTf*mO#1QUxX7iu+CU5mk$A+2(#CfqH*h>s;U;nQ_l$q8mgvSiHa$-
fD(Y?Oc3I+~~R0gDpt$7fghN~sI`LKlui)f{^;s+u%se9(*XA}0z$HSgzS`!=@km74t>YWFz0jq*M1+CC&Qt5{q89AgN2hpB(?ml
W7TPYY-
>CHT8>J)wg)Xj=6R1DVzMtj&I?V`Zp)zf(9!19Ewp65k6C$k1U7bXDVvVlWI;MyG}aiYy@?n8}!mot~tmwo0U1!7Ir^P;CNYsKVa
+&xI7z>pOcut5T88}$(Uv(M4m3Rf$@MWbj1O)l^)g4=n17&za~@WQyKnUA&a&{a?-`P;`4Uhl68AgC1uMyyn-
&dHgc+$;cGfYrs458CKTWP8Jt;iZ4ptZb%)R_C7=v;MI<=1t)c*V_Kr18}*k;aT%c)I@HJRe%tFHh=elA`VOl+g)*)%w%4<ELNVj
-mAwLYU^`eyN|9V5?wX~YD0w!iFHaQiIc+{{HT&RPZzlcT$)c@K(g8|<EeQZYp%$nr-
)@7bg}hJPUEf5OmxrHOE;wVs;{htLfn9|lryxNl&mlaiBy{3$8W{}SnxGg_1PU2F`)+Y{_SJB6uSecUdT{bVen-
2AZ}!c8Z=ezNj8cZF*#C~pt?$3tPkD@(-Bs6F;a9tB-D2sMW{#C^nOs-
|DxGH;B1<C?_K#ey2mMVdoDq08?QDwdAC+un(x<n%+i|*zuTcgH=v8o++FvdgCFIVo`MRM#;RvnPV{B~NlyAGQkF~?3Xeh<6GmEW
7X~_UDxzlWBAqlt6pO0m^$yq#))>xn)O7)xyem}Hs?;2sau#|#o5RALxo~&hk#%e^VipUi2mUjCM`Ang`@s2?vEZ;cnMr?Ta0ucM
laQ7HZ%!JpamT?ICm$+ZuNys#&w`7OuU#GnoBCCbHC!tw3GuG1=9!sz*~_CfJ3ZsTyQg$S@B|}>ULLY&M`_(zChHjotIMwWlOM#{
`yaP47DNl+F~n?_>Q5W}zL_R&-dmyN5v=RUppU|s=WH|Mg2O{f?A>?vYD|~<`EVT_=g`H<8g;?JNK@eyp#q_T5ttO@>MB-ezlXd9
A89FaPMQK7s1?nPD&ZYr$FTwq8f_#M=Gz`g#GKd!?JmOyuH0`jFsS0d?0LaeB@&8Gk^v9`VNHXH<&#Be&+t;#Yxx9An+xyw7&ZZz
LDEX3%s0@~h3_4NX?apDxQb`}!UR`ir^3!(MJ`}VZIO_d<{Vy&Cnn8e?2<*L|BH$m+@Z_$wg3pmC0p{Qw>@r2vj;8srKrFd0{6?H
SUzii$cdNE-Z(&AUdzGH`P!H!q^I9nT;V|0-oj<M(3jj%EE~LggxWF@1uisZwsp|19{Lsg-JIYRf$oVgELsyurqFq<gC5{JfdNE^
X0cQLxu>x%AdMJL{-Z4g9G}UPnTQcDg%ixN?!v>n`A|AH1Lg;WII}=f>5El(lsr+3__L}}sVW?(0o=9AOo->{cKkQZ<&@=b*l&-
HN)3%A{J3=YVIS0)U%B`|T}Db)YO^Mrh?OoWS~BXdiHbmdj9NLe*pi8yc@&_sp8rSnmoq+3oC4gMm@@ID>0N7{KADR&wJQl9mN%C
=3T%_J8rIj3a-?2b;LR-VaXKwsD%#_`dAHOJkn+*0XP|-
I{zd@jNa*Gk${j~|3xs(i#$Rw6=>Zp#?_3Dvqd#6+wMa~^5$Lz+8Ysan?Tof3;#OHYS+uZIP(Zo0`UXKU!h{Ko8W&?f5CPpw_ind
9#!cvV&i|jH#mt-Xwxdt+O2@&yq+(539rvL=rDnwjiDkK8<?|ma!+BoWDfI@6MWt$^#IZi=?K~BX<@lb3hj)o^`6LzF(Z=hGxgCd
GBT43O<EorwaUVr$<+Rnx5K;B4<LSlTyNGJjU1lmWa(h3yRfd{i+-
!ar`a?8?gRQL&1U85k_@V!zh@?ZOlc{mA)JMQ5qp#6Vy%94cDJpL%=*M`M=_u)U9U$+R4IW1l2Av?n`;n=EUQDoP)5)I#4Dmtujw
fcO_+(9qeApY=tuM{@RGf3fS_EP{6$rT-
D{osQ4yGn|N7Pcbr7V|_BfIvE2q+DeY>`3Oc1~RKPRQoPi=YoDpf8np31Or~doYVT5UEFytPpP<GKJ4hsVVl`$Ok0?j^uUwRt55T
Z?2021_HIVS<2=}Ds<jhD^MG5P!o#phiHJ05)IV-i>kLdTvH<;m{%s^8d$NjjJ3ON`5ZP#ZE?GzK>Rd3lM_vpE0w8~T7<-
7@Ah5T7>S#<MrIVzxDQcb=JfLFiCLwow}wRgvW4&li7on#Gd#}yHEm^J8_+K+FKNgwNcS$A51gen^3tNgVmZmk1*vT?C*43pk-hU
ccXBJGlu_A&5+kI*BvW`mb8y>H>k0<X4coZr237~7jaase4;V9Gky+z+wkII85f(j%ee-k`<}vaH=%5u1Q;M9#SP|}VR~7fykt1-
$j#mlq0qrBpL!~mZz@<{d*w*j`#KgB%>Z?1_aN<cU@~XmAR%7pqQlMomG0wS!=SG=oTX+bsBDNio$kGowMfDxxyPKSu5N8Bb$2Jy
=iu5h3TjKF~ql~CGZF`N?H!9WzX|^mYL9zd<_O>!Ep2w(mxa4$9cbLXo@}OsO(Jx7m{tixh#Zr$Wq7s(>z{e$%q(geRC_QgA(W`c
IK|4>x`f7#nLkbpa<3~zXIDI9)iUGyI&T=KO-utYADgxv`X~{2pcMQ7-<@L?-
{z;769{5N@s9z_Y3I%s=Ka<9thv;X8AFFA+L6el9fs}<`$ftPBUYnEi;s2zNuMdQ_&oz=S^%1DEB&H}+lMFI(QG|I0VM;LQeyd3O
kSt18A>LkxNqE4TDcyraf$p*r9V3<|G58|YAvn{iM6Bi~p8JO|dYW)XM&Io?wrD4Uy-Dh6xzfv^C3W9&?ng-sMY=RNRkM-lSjyn`
dSf-
|*@YDQSh&7Iot3%e?6@4mvy!Ok;y1_O?gA<rX|__5TmizGz+*xaF0;oy_sC+pL+IqPxl%jUY%w;jOAy;0Oa_c~dSL%HuOmV#a`6h
;cYI)QZcwaT%~;slSh?8+@r!7*Ifd=sQga7u5r*kPq?MpKj|*8?)woFpnVuMX{N<ge?0o2x6aIthJBu~wnEu0D762rM2KN&hSdP#
V^O5YAd~Llxvv&O=op`&7w*&gxAOlq8@salb3xY00@BRRu&A0u}Gg;ZgZ0cD9&KQX;Y^f}0*N}r<pn_T1ikknhh|q}48hg1ES)bK
7M$zLeL`CLwamkTf8HktTl1K8|3nvt^az9dIfDo0SYW1C5Rv=E(72A-SLdn1b*l<Z3Zkk-dazu_8DjjxP7DP0EnO5z$l6k~7C5N@
q7*_>m0$&kUi>&y$t+1#g4VRdT{!?gIN`<zHSxibJs;nx^^b+E7=PxpCd<*l>Un?f0$>MU*e7y(_%#Vk;@D|!kdmF)c55IV|(l2C
3=5`cS*6>bQMu`UP`)pt)4&2GH^MqNRIO|)C2{~$Ab^q417YvY$EJ$3-m(yJj8o-
jD{17dd72>Q;GV0GB>{gNgSth2ujzoIGQM;7>gcKxFzwI6BPVkO1eq49Y2KQZJrt^@(BfyCFd_NpXz&r<a((R_l^zMbz=<H1x0x+
LuK6h(+{ujQKE4{5Y<?+~`I}Mbhcb#xncsm3L>5VRedJa7Vs_d{sZks~3c7xZU9u-Co7D?%TO}ls-$b64=0o-
<=r)m?IHfP_@hw3xsZzU=p+)gAU(<#M-Z@9F8-8yn6B5_u`tvWxq23XKPx8{>A01GB0_Ts)~9neryi_J>GEruk9KGZR){=d6Yw-
}iUPY@0=gKvnjP4@II>za2A#<j#}wDBCkSOuhdJ|kJM3&cLD#HKBbnPi1~(}By!O^1}IXSh586h7j!&Hi1^{}vu7A%+fgb<ZfeCO
I-TA;{cg^0mu~7J@A87yLd9H{5bkLH+J8!;OE!Uv|}1p>)8<Bs46Y)Z5Pu`e<*tWYDOctN%fmPXXwMMk)ya;==2e{=M+%_>F0N4(
vGaPSUbJ)_;V6g^g{DXU<!H>;pbcs01Gco+o7d_j?)YyO}KWWB}-
rO!t=LSkEL1W)4p4Kfh28$T<X5^Rj*cRCpYVdO(sm5!Bo&$jjpzDtu+h;5o@hbrzKtvYjRk*{EM5j~a4Qs6`HEMai~=d;cw#3B>8
6H790>>gk$)Q~fp)pOpjOMgv?-nr4X^QreIZN2kV$Za4{*-
N{U~jlF%^QbN7)46;@1j28Pyad>k##w^2PpMS5?i99O;zqRGjA7>*RQ(hxgx)7Q&hs|~!on-
=gt7J~#3*<c^uBA8uHYfq6i?1K4<Q3vwPRf0Sn+Gv&-
p)hZ$GHA71k80Re7~v;7PxH%fbu+ulPw3fy0cF)!s9=n+*KR3J)dA3d^jIMXyeGMGf$k}c!?tSDC4!VxUQ``8h(NF^$_+fWps|9P
R>_@=}Y)ShugpZSkBV`$ULUoD*RO{>E}bVJ@M%*v`$wdpt=sR@e*FhredaDp75Kzv}eNxrlue^<^b4nJZNO8Q{vPE9UUee)-
$6gSF=i(?(}Owd!5m#@1#?lBP9<XQdh!;|Jh$z_cVdwlw?8O$CjMq4o9JM6!6x!kXEX9|H|f8HpMYs1GE<dq{;?*l%aOo@SLH*0r
HRoY{qcU!u)I+MfAC~B~F2^W$WT%N}vQ9Wr1oS=WA3FfqnS1<=jDo)Jar&PrOvOFLmDo8jC=^9<01K#R#uDd<KGeORNPrAlrRTrU
M6tINz$s*k2v&{}7ZiC<YA3rQ6=38u)0<cVXWSQ$ca*Vw(lh6&*L-OTI7GJ^v?0&-
s$g6w16rmTJs{k^FyIGw77VsI_6EJT;&*Hrm#7^C_8x*-
1m#2Bv<Dg9u$2TaLQI)eMtIRy(Fwu!a^gg`#FIftK^s%Dwhd{m&?*0RiLb5(EqaNG#TkC9E>)B}%8X{#xe1%f6_3k=V6<5ZyqGfp
7ZOll06g75fJeagl(*^#hk;-?~#v^p4#tH~DvmUJ?C)gRbVFi1qH59W3_N_25GW*>lGn-TDdSfLcFJ7v9y}Ds={a(mnQU7)V3+sM
*JmhRgKTEg?w4|L#^<L-ec_v>71eUY<G9qP;(x-
KAz9m5Q4ALVrJGmvf?3O_j!HIZg8<UHA~3NPks_>weIZCpp7i7fjik@u93jwrwQc#DoVW#rgg$hD(x<FaBdY*<#!sA^l#|7q0^Bl
+Eb^PjkuHwe|XO0gz8p;3CFH39vL*y&EPYkf~HC67i5McfD?@Mys}o(4Z~;f<Px=5Z>6pL|Xf^4l$oX6a_sl0$NaclW6A_0Jl<n%
}4Q!4C17`YQq(J{@AjJ;n=Z4?!ar$i}6i0c}>$6qdXqA*(alP%RUo?=y#`GA@Bp&)#EETv_aCz>@;JM>g^~7b3wf{Ox<>tAJN2h-
@h^#9luGUFCa9_2jw^~B5oNFsPEfJhnB1y^hd-bO=Dk!d@Y9UEMGW4CQ0F^t?%q+Yt5s1>ZwNE@UYx@D}WqB8>^2%8@~^Z4NXd*J
BK!7F<}40Wcgs=2o<_5gfr)o6*c9hV>;CN;B0n}hT;pMJi@*grz9yJw!y^u*aVeM(3ItjG46cO@m=Y@h&>GX67tn4LAc*ADvkmaA
<gIt!#NK?aX4Ry6X#_SX*Wwoc<Y+lNGYgSQ}!6+FO}?fV|46Zp0PyP!ok71evS*q^&@DcDponexL@a7eD|_8P?E&NB(p`{k-
5P*To@~1LWYiVI4@@<p~932wwvEAb1=kQSm~mS$B1TqB>%>n5zb{sqCPrNWXutJcj+LtGb^^o-HnypQ0DOFt!-
qx+QBnwJC&F2;GD&2^M*`szu%QR(gvaI(qEN?0FFT6yrqBz^PGfQC9y2PCU1FA%KZt71V`lfJva}?jqd1W+vwpiCU_d{VXk7?dR1
Cu69$Jf+M{SowoGDmd&XB%+!11;KJ7%}9Td>`lPWJ>M^5e4h6N4RwnvYrmq~qC2NiF&eP~Iytz_(*hilTw5J}gaB_aO?-
1#6^QZFvb*;hYhp{cXuRgl336uS#XHRAIA$<w<kGdpC!yzP-i^bn8*hIDIIR%-
qJvu6fu$g+t9PemWI<7Yny*P0$XvQdm33JJL<TFt51K0Cpb&U1~JLY}-
4(DzfI{{I#Id+5;VKyiJJbrOl!G1=`$gHIPSd&=koJF#8ElN<dTLY%JiL#Mj7MLndH@`$u?;tR}(B}(Ih(<)M>a&!vexXz&yMlYd
?_qD|?w(IK)pe=CZ+4OL(rme<;1F=_~S+@rO9gz=iI2qBS0OpyCpkYeBsp^y%y98>}W6569NWX|VF-Qt)cT8ijX<&r%9}+`TUN{&
6gURs=h1}SXo14B$OIr2RoA4~)4kMpFCcFhfxF{J|szJx`|B_rszY&x%bf|vpfHS7T*?nnsx&F#=@uutzs)ytk?q{}ZLJ*|-
{=ituE*YV*ilBJ{Ed`bPWlp;Fu_#kky<X)<xDBy}8Z}{RBfr%yfb!^JkQnfy7kg*4Q^vBg8AZ)ocd`U#pbDM(0RuXq35nh7lipy}
3*jO5$9o3ASfD@XVS55zFsFETm8IRNV=Az-EE%q9)IR^t2xs({Q#9A8C437Ts)`;{cu{G3=@e`<VZmi`T_Rqvo4o1aqTLIpkxZ11
;tolbmou|ss%xZAI>(G|wZ}EBB4W=Vd(Gl<O1alTwg8yh+9VGOT1Ew}nBQXik@Ckpat4M;9-
h$wlj4>3QX8fqpZH9Q3HRsBJ92u^-
28)rGe6Cvg<|9v1AgVe@uoD=7ni!=OxD_r^ZA+MFvqO4)z0xn`I!of&O|(fk+&3!P`+`bbfh`L`Sv(?=ol)=#O}#HCPTF`!G{bJP
ixwSV#g(oxcJB*kHA@Z@*34?+Qa}25NHul9xSzgjhSl<rBy3nu`WqQlWqK&&FTFuCu(WaDPmkFk6tCc-Qq$dcB_hP9h<k`cB(xTy
Q59BPKXWHsLxs*J%>rUSsW><+;S_qi5TL=3z6mEh_0KqP}c`FyTQMJl*4H~mO2oVyD(iKFRyV7I4(fpcugt0MHl?+!q(~|$!<7>l
DDeU&<7IMdvNx{y~Q~smYN8qAOu`E1I*8&gGtZM>`u@&WBPjTacFVN)$l^d#2Eu*)nGuoAnoLa6PZd^E4L7x0I=7LKmsmNHk{R3L
v&O|#_)U@f%rk;y)XWaBS<Rrq^;ZFC_zL;5(dU2lR*e6U)`qn=4T@d#@cvZW(Q<Ti$H9Ul&xZY3cA&Vyu@QM=EpCXa%3Zh3pJEZO
~#JUfkf%O<QkVzujf+zcU4=mAL<8fW;_gSnT*GE0p@;*;!&j_N)$AeUyEgp{A&;m3sR^RpWstVa~X2ww`RljP|^jCPrFM%8}4<wr
S)TdLD{#)@33Ndo(Yfj3$n_8;}W)hjT?{Vuk5nZT`8z~PJbJp>uAJK+C@(d62?u^b6=c?o^qC|@<bmMITpQ#7(TW_CEaD|EHFj6w
AX1-*324|s7sQzR9=F`L<gabXb<r<F?n^{qFX2c|Do%6TCfIhDM-QxZ`3)0D90l|2(lz;ggm^8Qfs{tqO-#kv6Y-
I?U)D^Rfheba;H{0rNUu(;s_V>SfrInYsy`;JV%{jUwcZ;;x{f;R28jZ_KIzj_wiP^`v~cLpzu)1wbZsbx#io!N%^0;4Z0Y!2+4X
nBYhud@{QUm{)+iq9|g49Rgsy5^ZFE_)8k$F)pp4?<m9HL@YilfAz5Oq-MBvHN62<3i*378VUT6a?Mor!mhzjw)>F_`d@+xIHp--
VOrV&eHh6FiJRr>$_5}s1g3qe5*5fst6MEn%XzJilPH>hOo?Jc|xtxgXdJQe7rX$u#TI8s1Q`f`|?~Q~pfWAUtH85AekJjXdD7-
P2sgHQ@=<<XWb9%l^hd^fswznEu&oy>FE32ad$6}^<<*)KEyxKng1CH?cjLKpg0r*+=Y`%{-
;$1<p1)gC>9++pRDRfjVN%iKz)sF~6A=OS3iRG}@PP;f)VLo%qqVdv+|H0GDg&ce5@~kNEja0kEe{CW{igUDbcPUU>E&)jMZ8}Em
rZn@nCEA7FTWVCj$M%3c^-++!1%bLpxJp*1T{!4Qx97jU<>OtwLe}-
q4w7$Fz97T4AQ1NOGL>mH+!DW<_9l|)m@e6Fgg)ON8k;HOqdJ(%e9!mZaxIgcU01_O1^{e<Kk0GsAH^E5uy{01t`!irFi-
3s=xjXPGUEYpr$N)#I@lF3T4WgH$CF}If-F)9(}HOfJ_o-
~zy`FC*svxCRS|2R;VF~EzgV3s$F*W42BZw>M`N7H`>jPWSURGO<!#bjLi~xQtvQMGfOG7x>NyWr$wNe5c{(K;HL(s)a0t!7fMM2
a!$DTI1)xJKe8Q5?DWlTq2t%X-^^O^W3qBWm7-5N%;tTuwVu;W!GB*xq0a~5kD?`+uGXUS5jy>67F19-
(0$2l}uc0^x!j|4R<%$~yr=;$&TzRJMW(5+nG}Liy=$Q9Pc><t4x@2LudhYk5dqO)9kCG&)RKD$XK{!`tB4}w0n11O0*W(26#;PL
PuLzyL<(}Z$=Z@gbMP)B$e5%-hx>NY!^xVoZS$0$ByZ{lK!Iq-JsexijslwHZZfv&sO$m?gSAX<Z+)6<ubq(F^di1JK_?@~g3WAN
=8XqpnP)7X-
?pymD3I(Z@SH<#pgvGiLeNy`rOkuMGCRylhUGl#v)p0e(K3^KlTV3nOeVg`+ATt!nRlmcm|G|MHC0%t~7}YigWUjx&b8kwO()_d|
s~tWbn%#>nitQ)gTM;<v+HG823t>(*VwQI}ZZACa!~k09r+%R`wxrf%*elUX*sxc!vy=KhA+~F0G8X2(7c@(iDd6pd;Of=AzY@C2
Oz2mz3<npSD=}!BE{17|9wl4Y7sA#YdNgt<nK9zUO)tLNnq*N_QbR;yhtmlm0GJ%t+YIT}!VY`gH@s47{6EMxBWhuh#YDl?yOpX1
!wvMDnPVWw?~2%X?gCM6QPz(=Z>ce}f#3me2<3nC*qyvkD)DSER)7)8P{!faXRiI`su{+7A3yN+DXncT!tRsmnx3Gjl|Tc<qEh;N
31mMaFwtFTR&wV=QflA5M?fW|AKsFKg{NxL_|9o0q-
|JSvyJh!Lh%@pJSF?=Or=`^(YFkzzhUW#0%VkZrpW`)N_(IS?M)|GNFYskVyqQ8?B8j)I5Cl1>-
gu&Yw~R(dMVvosE6NyHqpp0A~qcSLn8A%R{8sSr<gW~R?}j0<buX~cVavp-
i2by<FWS>NkGO;8F^%G`)bPqv^qs|WN88O3xqi~5A|ZmYU?LAifz{loH9e@8HG{G$#Zq0;e9bBb|P@UGk3f|Y|Nny*ICC0Phm0;F
@s`q>5X(%tb!wLYUKKG49*W0f!OK9c~Itb&M;_Xnf|lXqlln4?6^ZXhPy!oLq5EkrIt(+XcH+Mcapq(l?jmLq%b1uiB2(M=+zX&&
#N2k7y)%ilHG~OrJaT6czLej8`5;agoBH%O<xba^Tkd56OR7IZTrK9Tnnq?vApRjE#!6$W*uUjq_oXpZU+C>awCJTOZpqAi~1;KA
Q;5(QfHey-
t5lw(ECfVZYrHIC|PMyfz|bRe2gBJ+wUO97uYH@guv8<7!&{n_MUAH*1#ihzwo(bB4DJ?@;D#ed6hD}h`KWk7elJX6RjG`(j$?fS
p~Km>*w(5>EiwaKj%-9Dx5_LYc;|hQG$it|GeAgO0%;MV5W_^uh>3KYE6nQ#njLAXdQ1hC`PBMF3D$}#UF-
e=TcJ<K0&6L>Ojp^D2kCYq}d$%?u{@=E}S-
_sT=ITOGs0Hkp;8n9xfpkpUPe<uotWE;T=fL_80dHLYO6N2`HP4U6{vwZmA{$Y2{16g<pg^Lnl0p1H^lUDjJzheu(gCP?;8*^S38
@Omt|qL(2;-oTU6l_b)p0xery&{<a+zRGB^N7Sy&VdT~sSoJ8@6O)HnPLeQ(3EMfyv<t<s;+$`<^d+Kn-
H?^L|daU7ByAVqX;03FiaeY!uYi=t5qQW#uZkqC8+R#tGkBa1?*08;;;sxQ54-
79(Km4|0`Ty4tQ2Un>Zf==pbI(S8K&Qk~1(G|9=RSL3M<Xk8BF&IVbblFW;I!F$TwbB<eqFSPW?tC7{j%Rh@=eZ1=}^9$vV;O2it
q?|NW&lrYbO$ZA}AYc4trAjEP6}JEK?ju?9D$Ep!5F0?3{xm2optip1=7*dl@8V)gR2{>=t~;m#yc9H~J<Jw-
w6HZn4L`A;|<r+e3TN>UplOLTEJ7DX%iZ0ra`lbp}=S==9A2#T|bg*O)cMq!vn1#msZhlJ6W%M1mtU3Gltd=OP;4svBm)n>t52-
BaU4j3zH2aVbw_Fw#~YENG3fEVVhk#*I7ZMEfL3kHN%uOo82zP#nlc2ZuwrUUTUX!HhMOOjGDFSp$Sc1oik#UbTtDtd49(NzytAL
<)S%e3FQ7*$ykjCDs!D_JQs?8PW(a=#EZfV_KeimeNMR+Z!KOZ{gzP;cb(AjGor|)Xd;zA+Mmm=P&r1>ycNyBk$m*pnRB4ECFlA6
_HNBYTL;msKu&ixd{gj)ROX()$c%nl>a%*R!J#&IxhxtBbMFC51t^v>&!w|(`B$J-
ASpN+gf$i5x!ZKsTT5dB?EqxLKqv(1;l4^>ZNHBPa#41eP7Bgic`?ujG}@;!X5>Uyxz99B(X+?SD-Cvq51WMap}>+w)$N_!b0I}%
+Yp7Q`+NIxD(;vT+|p3K9CTOL>?NuXcH*Cr>@XRk}bqA^`+5r8`YcMgx?7(t4cT#bGv7xJ!0x~?%7;p`yUxe69gTTPD(t5x#`fzb
W$Ss-q_pmRUdgYX(*E2ut*WkSs8YGK^BBa&xdkQC=rzt!f(ug3N44g&fhmJ)1%bE<H<1EFfnT}!%o)=T{`0#Ve=frf$?zpw%d^Bj
|ZzB?1Xa<wAGEVH4YY8+Nn|$!7dgp#8(-
T!;!Hs^p1qp0vS&9qYgD)=A!6qmc3p@WJy1fBKWM5&5jIqa`9mi;D6wdIt>SYj0CfQ#Br&kg7?;_`=p$iJyoM%MX!fSdL{VMSgYN
kJ?GWbVJ1b88C=@Aj}ZaZ>~Pl)e!#E6g<wrlz3+1t)oGgsgOxK6TVA}3u~|R|b<E(nnqT0_LMWy3KYUd*MTtB&?|&^laW&*-
=F$>BHnx9L1oiK5ji#YJrJddJED32AZ!C8uB``ovm!>B5Z1)G$HCnhI&$5|L1a3Q=KE<~5!#Oeox=ru~WbqZ-Huk;_ROC|~!Y&Uy
zB>+@Uzpc}4-^3dKBp^0Y0Qf|=%^XsizGg)BTTM~eN2kmEBiKUx}eG4x`JBH)QZ{h_zWB$rb&+WMA9;!-
Qhn=NsLXz^<jaYoA5C<RAsaug%X-
0PT&S=>|lS}*wIz37nW7O&0D4gq<V$6u)vSZ025EEkxq_+KiY_~W_8=6_8MPvhq{?Oc|L6nMIH<7ph_YM=_{4&Dwk;@b@HaH)w46
-n|bkp+|p7qM<(Rtw-YYex>%~KdC<YQ{TZ1LinZl(qZ-FGS~UrUacq`n^=MA++}f_MyQ!&$)u1fRECk`)23<5ly(sGBPBj=J9U-
1odiFT@)(`fyHAdPv$f|8IIK6^d=W*j@?s5aY$siL@*JZV-1iq>Za66I)9dS?vJ@VWjE$4?Xw;?x)iR=;b8pCO_Umk*<`wB-
;MP!PN$REL3Qe=JPvgj964kk@+WbuPjYU4nFA8+hF3%;Gc9e(gLiWe^@S>?~lU15~?fQn0e{e<SeUfOGfO=_<tbRn>^m9<$Yg>=7
|E<m9cyT5xg5x99mH<j-
RKML@iRcMzFimIgZUc(^u|Jhd785{}X<Rpw@`Q2{zgaGeQ_}3BeUxi}tS`r>Z?@0qJP`y9>`9Y|_K~im}gil#M{ch~X*>LbIFQ&P
4f*7}M^<7c!>C<`S^{w$Vxs<xc*{h;5pe$N;$c*08JZ^K=PY+oowST@|XQ<+_X`!BFTgfqE9V+EbBh11GBE6~F%G9esaefrdVPX&
i8zkOI3=N*4RLaLABZsc3wMZ{ik24&4Yp@myR1^cX;HNGesWej<a}F&v+jD%@P~?GQ`8c(dJ!<WbeIVnHd`FVCGK}CrWVP(hftpN
F%8zo^U$Zmkg*uWoXQLte(>`tQwhoP($&91vzCHR;7Ah3G2<Mme7g`F?13hee1gPb8eg(A=!=D_zAe_W$AMBPf*`K_h&(MG=31+8
)UH<ZBcrLxbf$*yHM!*4C;fJ0_+;LH}HO9%%2?hyeY@sfmTLIRP_{qV{GHGBKAU?_%xAxeocIrmz-MPtUe<2Weu@F2slWKOGA<TT
S9mG}0J|_+Y34;+Dsqu)p>vEY)Nc-
8frDY*ljD<52#;fWF$I2nI>$$GX%lvuEMqa>@+L<)_D3(xU%eCC7$%ZN7%j$B)*!w*AD)O`nYz%9N(EQ^1+w0Bs<Z_n+p*@e0j6g
$sy-F#;Z%6LFiv-u(`PSp1Ec%ubY4yQLD}xN19<`<FI+<MHQ;(*>>Bb7_evFX43PGZi6GOwW){5~CIhO>~Sr8uff)0-
*qS*SPkf4u$5J7$G$ctF05-2E4h!IkZ?%CT;Ili%2@EHkJTY^c=6f?|y%l!9>T@`99M?D_Gm&04E2N8-qcM;)y7;<`c0fF#-
;{ooWoxPx|G^MBMd^JZH*{79RyPxFT(U4R0#pWf`X?d1?<ZXo9AqZ=eqYvvSXGLP|vz9ZdStUFwH?1;4&x7+)?)TXXA0h|+3sG!#
RC6On&jVMiBE?zzZfG3$H|vW(Zo^}B`kGEZNW65Uj<A{1;U@O7kynR#20V8?_n`d}iXbF%aYedIN?l4#si{Mt4ki4>b7f&WA0il$
G=P%hCycnykr=i8sx*u;Nv?MxRKVL#Z;5PI6oftzrwXgj7^Tdc{Gf_1t}Nw!oHFt%At~0xr=q+7L7)BBXHCQ}94QWT4)Q9Ek6mY1
YKfAIB+wtd4tIgjIvEhdv#=u8+EHLLIf{%N7;-
U^ebo19(N}4#{(Ay2o35}6)Ufv&3lG4&K7(Pg0}+U@cl?M#oY%KS_XNnXqY1XZ%SibD(!;G+Dd1RPlWh7NKYRPgocGgegw1;OBOa
WrpWH#n@ia1Tb`GJNFbllIX2a4DD76GS>g^RvCB$3C%5QK$P4wz;fBr=JZPX`I;!dcQWir9d$uT^DgRBymLnt?As?NStoe|*9XGp
O)MSP-r$wUk;bGE^}nCG-sbBTVEV4$peyEq`yO^Il>8>Sl#9}QxF_2S0Hpf3&a!XUg#Stis?>#>+XHc7LYmAd>oBr$S9I#gXBeA$
k@?xp3>;5(2gbfIZbD7FODw?*u(V)%E$$wVP6G>zcFG{9}{-u1&%r=5KG^Ed!|t$KTH7@q6khxhp12-
F**AtNZd`DG$yW#1AeZX5{(?-
X;sJNT7d99pIhwG@BSPY8k{De7Jv5$hB}nKne)f)Gd@%VC9Sw${h<FMjEiY@gMVt>Mx+K!WpqR&fC>F&iNK1HUZSn&4?l+IrpyWF
hopW~<2PQ39PpB`;gYdI24$MJo{i>w%1Gae0Nq6<fM>)Hp}^wMk8MblwvH^+mH8Q6!NA5P1@q(&<j|9f_1F*zv^*=pKjctWN_z3v
&R=jbC}<Y9hCDrJVRzmQ+hUXrII9LMtMpr65qs^;sf9Hx^+wB>LRB@Gw9oZpAijpNgoh$M<n<I65a)HS>Hot5*?(5xv8NM=_Uw?G
EbDM%q^6L1-Wdbb~qE2Gky}UvZsv_6!Jis{VKwJt*U%4C*4{702sj1+({rSnE{y6)auj7%@(nV2-
`f$Cyyz9l{z4pVZ^yP6@!s33jGikf+7^o38{z^YadZI2j?3;&JYeAEhyxyd_Ww>0HE%V;gg!2$?cAH^ZNzQ>m{CZWXTFo30@Ry69
3$#|}e?ap$ra+ylSmh^RJUI;ZpRYCN$r3a9uk-
U&y}Xeqj*@!1hU!B5)|#p+(%r|+jod`3uLE|{RyfeWFL9^ds8Z|NxsBR5{hyUl4ZCEZDd0xVFSS<?0}L2ZDh*IhYo#(2bB3lZK|i
cvZ&f4O;4TD`G*5DJB*@(7?tHNz?b^jo!}eb_8oDxc>#Iu(Z6JE2j+(_?#;2vXEOdD8W&ioUA#hfdKCk7NcQ!PoAUsQUHU0$$JuN
XJ|U$dDL0Hr4<h!m<(RH6}Kg5KE8FcBd)mK-dt?je!T?qs}7!2|N~gcsh_1X?tKYr~x@`6ZR2s72{b(B>u6uax0h)0g6x2Y`hP=4
!J0>H0h>4Vc*&4^)EG)V2P)nG9yIycC4G-
^~O?DhiXv;avk1`e)!HI@^*B3uCEF6EwUVm6~RFSZT3af*zNLE4qXw{Tw&!VKofL8&96i`9Bv$Sf1t4zkZ9-
kZ0)2{C$yIH6*kKGK;lTSJV3#3-Tx$FU4#NHEd-=cAwTuW`1;uYMSwYeXFlN#)Vcb4CP=FylrEya5MeZ9%vM6CvixjDp-
N(WH)Ue_(u@?8iRDSF84-Oqm}>wK{m@1D)Tdcc49BlapTEgIpD?mgVeD9P<ExqJ+dW-Rw#~YBAMkY~9Uk^T8372{V=;X;MqiwzGQ
h4`cBdh33}^X(Iyk90C-TCZ@wJc?&K8L4z#g39*w8c=MZnvpBP*c>qPc=<K<mngAd`ECM`qtOK6hQ-bZL0~aIP(O&`PcPZcz-
51BO>pgO}x4X-
`m>XtN$w2Y}A{(d($WjyW!HUb75(8z^<Txt6Sg+1{M(i;ZKJ0d!l}Z|NpXXS$zOh(7PdWiU7rImm1#=uCP~j$N<Yd}mtQ!MVm^y@
zdm4uYIpT}UA#FqXOM3%{Z$s#WG?pY0u^+=m@3>I&yCx?^2;V8=Qjo)g62E2^&LpMw<LgAnf@>Jwj?$z%jfemroq8j(PCUD7A-
hN!`XA6Wd!V+<q6b@rK~0s^V;T83$v;7!q-^iRg5H;@>mNUidtbrB}yse|sXBp#9Rp57~6OQjrEaA-
5ZLrdu(WE=16@eluPpComp$|q69*DnbO&NrIaOi@7Yr*soyWP*&duMqnG=pytVL*O5X2CAzd!RONU+supBwqKgzTiJYE-
;!TFd|ViP$iwGm9aOB&oXc%On4{i5PC*A9D{%V?MbVeVa`PSw$XP1&$N<fpW%>hgjl4M?_SP?uQeI&rWc+&g55nyx-
*K?RMwr)1fC|nR(Nku1qWRhAE2ZpsLb78&%|>w7y#iA9#RTU}*W5AF^~=mUUuqxmpbb;(fW%PFu}~NG-
T6nFdjsXqtRcSbuM7MfNIG|#1Za9YupjLG&Dzv-@I-N+Xx`7<n<p$ws8U$b<-
G997wGEAk*DeK{$uDN4T(tH;$u}ppooYW=fiFGtI)YT8hNBz3^2ngm>t#1ErQ;uWCmB~JY(?eWOy;)tA`<ptlHkKD2GPnFb8YKV7
l7Md^x)H#5a%EmXpp=noy2Jf~ezK14sXZT|vxD#hMa8!pH-
p+d(%<5D`AsEK_KT7#~2Q*<P;D4h#rZI%5POYn?6lG?__vMTucy_9ZCbmbv7fX$YLB8tbVg9Q5?eL%FA=CQvXWF-
U0A<QrVok<*^I!^9#4Ud?Xt3ObHYi0Mf4e!rHo$rkia!;)Q$3Lk1}+f@dsLHZ9Ew|$PG-nigg2HSFlDGJ5}R{$q7qNVC_M*&3+=F
S2$UR2~{^8n_fIZ?o%Kl1U3%14nw{b<;1D8y8tcB)k&%Yt8m){E@gENC^5`d9^-!KC5PT;l)BE~B&Gvi{fA`1h1ftAWqT)v#s+-
R7R2(=vSpsj;SOSv@2Nhh`|CECbH;<Hutx7t$^JJzg2_p6A!=+Dm%WXN`wc*UzHV;v3-
J%C%~ceg^d)B!m8^EENK4M5q3+?*_L+@WOozAz#PrY5c~}qr0TuN<HrPtY7{HdgJVqv(9++Kc##=v!ju7!-
QH@ys{V(W6y$v;=XKu!U(}u%k(fgLw;5dni>nWz>6O*D%0t(_e#aN6{4!x4bfzSkBF?9e+bmOV0=L3D0I#;KHXe{DsWBSI?+Kd`+
zY-A4_eUrxMaTW7Oz#J1GntlB;2JF=MY(rpFHkfcs#z_oO~%ZMn$0`e<*p*^bP!rD2-
+eG7nW<sK{$J4qPbUzv+axOxG(s$i(6Kh+T3n8S$iq5X2X4g7ymzn{H`9z~fwr4oe5ivlEofI=f==6sb8=qTj;bm0@dN2M33f{AN
$eEvNZ^;NR@^B@Ba(nSit_-_*UVsCa&r`~j$hy;{z-4<M$D#IDWjXuN21yVZ@?1&Jd-GI>sN~QX}bjEHBT1<GN9+cxu$LAE~_<KC
di;p9Phk>Fz>vzSZ{TtaDQHlV_k~_CQLG`ry=X`srIGnk4*<nh<$B8sj6F(O_<b~;zSxgJ@nczH@7_J?koAZH;dL<JvPl%xs4mJX
QGDR+rhv1@pvAmr-
h8u{w(vdxqF<wV4Hpg&+9=Gl#CEch1^iTz<aeb>hKru(vwQ$+WG+n4{N$PJ!+7wpr2O{n1Ig+O5(nH3xDspS`tvp(<WP3yjEDs21
5ZeJ`apDE^a?MZGFOM3!{0*e&;*3RU4|uCTlyV@HE;6+!tbTxv@1z3e|5dZ0Z6UrN8s!gZyFk8{hSq+PDjwzQJ}F3Dzl7a`F1+c7
@Zrlva_`<k!w$VlN)eyZWiQcezF{qH-
3w`bsy;`^aA5%pnlJvu#%tw11N2LPV(aWtW@Dj>PhY+J2(ia?Cxqmi_|Z;5%!w3~>L?(5G8x_^DBIp8(U_Zi;S6NWQE@p9re7)>?
nykGn6EI<#e|4;zcy=i>^ZN?kA+XDX<d|MLjU4Goi4e4EF)|ITf|T{_~d=u00JoH(t0$DrerVzk1Wp(1ZS;CNd$5LOb%lDBFmJQq
71_tsS8P6=#d}6{&|Vt$vsX1|I$@j*fJu$rnR3NtIX7CrUdz*Pb#R09(QIC*ue^t5c*?VuOn-S69;>F_TysO-
?)qzi~W>MAsjhA!`nAaD9J%G{{XBdgBi=+Hr&oD=UYk^b90royb{+lfUT!&A^PtwX~yu38~>unznzKf#^jjwVc%@kV=eUJ2+rrV%
jqh_V7)9r90c_P`#gVzl{`z6Yh5@K^C?&JPgc+clHd1kkce1!qF1c2-
$sq}Cc4VFwEwO@L^j2zO&NMitvdo(l~Dhp&Nrrt1`$TH39QAWR0nI*I^PCy&5!678BP`CJY1fEj0ojdhccYusToGbg?JT(W$+C>7
eyKgQmd3p7W_b#_yr(0!`17LMU}@a`qlyp?f=?Qd~SQt<dw`g^4?edFhz+)yM<`FTA;HIZwc%D7Vxy1OqaJI3}FQvS$8phv2t2@d
&~&YyvkVozj5#T6k_G^dQRB$l@&qHEtIS5f(YePtFt%#a-
(?yj`WN(3fA@%Aetaeq?Ofki)c%W<0}Aa0JuAsq_Uz!J!eOa)PD)$YhNt~)U<bxNbUR;)<f?$@4R+lY;zXh9c{pcEbL*3VOj`Qii
ng<-<*K-
DZVGV<S0{0?kX|Z({WRRX+IaJxVf!N6)LxYE3Dm=tEVd}3}|>`D}U@IWD*_dh@4N6Z7xb`>RHE(Dt(1bU{5ag%{eV|E#Qc^gK@wE
_$!Z*2qJ7KkDN=6T>bQ)O#E*~e2dXV6RLL;4Y?xQ?y`~;mscss$V^X(zyTuKrTL1Vvkb6~mj*){!sUIa$#RVQWAxjr;F9*U?xeeU
i{t+Mde;PnVq<0kttQA(mZGYsY_@^v;m?4{2%djX<qIB0v)i&0M`6`(2Yd2z%cL25x~RX)5e37lJK!rutBX+ACu<z}$fG%pLV;b@
qK(`kPW<N4Qm<HKzCKTHTS9Ow(}7!s5HZ2dUW$yjXk}6HV*w%+@x*vH_n4yrG7w}LT@Vw@Y6%8==m6xF3!>a%tcW`U-|-
noGz=wzH|o6K=8<XTb$TV3#ka!c8rMNqgAN#^%I6Ji&V5K9)~CIuh#BcRSf~Wff?{jjxfq+4m%o$29JkW5b6cIV)j{&q{L7uj9A_
Dg_g%865#Atkr;_urj%hcm`v{S1!%k&%y3Wc}5OgJ1;Pr&rs*iA^RT%CE&N(^!Nl0#7FY;b6K?9_;CGv9YNev5;M!CKcwail5E?_
wqfc*w|dus!yU0BxS6Dk9a$;tAB@zCd<HF9>y-!G?RC7l{UUHNB4`DW;I^PwgxA)vJA(G?I`0pjVPkCl6zQ$DOKd;}p}+^-
AYPq=^g)d+6r>d?#UYYH4_8LrWd?W`S(qz0DMDJC;5V5uAza<+&X;9XuXsQwb@Qdym~js9n@aC<P1=epi>Q5O1Osxq+yHj6%a9a|
dG*^LnNbKM|R3^KQqLVJ_UO$_?~7h%pm2Hue$bTLKkBKpRc4y`CY@GaNlc0EUr=r>SnBOvAH1dDq9WIA!rTW8ODpsm$BDcp!T3%#
k!I0kEdtvYJ}IDPN~3XbFlnuE5PU{!QDgu0Ua>zDL!mGsWQj}SWkpd_h4w`5~L57zGe)yizm6S^q-
Ud2Ic?Kz+T2^wt(DG~8;FtuML#9$-Hn=R%{cki`rE?a00d=c_C3WW)-
)@vN#Io|iIO&FS5lQGiXzHz*gg!&zyDhXfOfzEFVvO|<PkmEKT(OH&t@7^=~&EC|KpSzSVZepQq<kp7P<r6TW*)<qLPS3E1b}uG6
Mubzd$t)SJbs3$mkrbsLN2>O42b}|yPGZ&DxmWR6@rqJg)Rf3#jGHy4-
M2k`H5b2|_{>9Bd9tLiCjvm}y(j%`XYT2ill3r18n(35ld*@TLY^EJR1n({mVcwNGy;!ZfOTf4C6z{<cC&Wj)}_$wl5=kNMjp&_!
v0_-;7ZJ04fGqy?xFmo6I6vJe0t0lrTlvLIB_V*T-Arci5QQ&kJmW%tM3GpYsFlap-EY@w?b`0u$OnS@Uu69CQYxv4v)h<hOeXF=
6gsCy%e?80L<`Ny9WniJ}Eb~Y4h>(yhiXt2Px^u6Hho)86bh%472+y)tPh`LXklW4EWA!GCB+Yz7w1N@G@I<oksMRhz&FIX^U$hJ
4h7ebt3+o2h~U7cRtY#Z$U@S%#B#m$U?dkDzhv)*d$J+1|O92{^e-
q%C$#16xzw>6Axo*ch7pz_oZAQX76kEU&O)a0_6N3hU&H5yAwW~*uW;pP8~9S`K|Di(*r>x<FBNQU>G)eRr=Dt@I*Kfgies=DeYh
cUW(S2e=pE??Mtkf)qm3p5E1r@bmG@v3WOi>Ojec`35vY>AjCj*>zSOiiW48`t$-c_GFo(#z||iWgP4E!#H)>de8pcaPH9-
9@XZ?v6C1yehG4ouQheGuNz`Ltf<s7$GlW7tG~2l-azHK-
i3u!h!*<%8L3Iw9){}fCn#QVUHC;qVR|<9jeCSAS8?^F2UN=)ujWi`8k<KNp-
7gvzG5`FNN$%R{gz=AK1z7RCTc=sc4tGNjAb4=Bd!#~q1DKW~k_ox(l+kv42MXdAn-
u&4=4kZ2G~!w>Xf`3P>e^?1#4!OJqd57Bq7oj6G@sS&&c)N1+)PdPi=5fHdtzRRHL0^QR0)Od0Yr5%uT`DS9y-
X846^z!Gr!QP@eCv-eyfo+HBUw6H-
AJrRJ76N+|~!_pZ=BroNp|#xZ@AWT|>#BM?;GqXU^*?g>}UP>@d?5kM333C8TcA8;OZ%%>#0FS*4a0nxYl>E}R9_b@U&%TR_Rxow
V7Do^LVR@KzT-;TK(i&;YVRUw^-
A$tTzkvDQg#7MmXpM){}Ni&bIvNL2U<MwZ*>7DB+^g)H9p_@FXJQ^4I?idR^LW{981GR~xBEK9bI^3jY`ko97xf30nS1a;KNXp?I
cuhPv`M{EU)k8E&#>)^&}n>o_<>yD2rVD0yoXLkN_{m@7!JhD$@j2O;K@}Vx;R#Oo6%*@VVVi|E`!^>cv*j^c;+$CyhOO(oYtr4I
je!<E=#8FI{tP)>_F55SOkx@*x48Nh6$sNA<6Eo+Sxqf7MsDfvc?f5uS93_ar(}p22{Ci@V2@boR3rQ0H5tmcUP85T_#Je`vu_^U
22)!ZAEm>rBjEaDpPT_iN4T9-l^8bSFWWt0y>kujQ0bBa8V$Pxu7(vuj835opEQR>(@QXHgHk$CiVqp5P*-P0_h-#@VQxG!sgb-
u0L_l^Lu$Iq$%4%*POQC4NBryrkE<QsSH8F(o=kcOr|LNU-y0=Dl>by@&Th3oov-fv@R)i;9YmHeM$(|NH?OwKkh~dMqGH9X!H^b
kHoY<Sy=oE$LkWW%C`kS2877j2;XZ`eJ^JBk2I!%E{bShN^0U*%f=NaJ9ey=$av2QQh8d{-=boc|$a-
&>GHpWOYSDe7&iXfMf5h7QjW?>#Id>j;!_+ZDWck82@2ZIH2p6-
j%8<JZX2kLNpvx5waS>d+Dck`9^H2o4riaL2RH3%!sFt+Q1o@kjPadbV50a;+cRm~8I^+yGg*);Z!0q+_Q`9P;P-
9GAd4L0Mc@SeLUFD+=EF9?SbM<BPQee^_-
)WnHFf6%^=+xLfyhfKrnaFHc<Q%+Xq_t3`a6;d4)Zxk#2_Tw2ie0QX=!p3s!RZI8;IQ_SDpYXFK+vsIcGtRI@-
G!=UveNaL;yQc+vIH*#B%M{3UkbmSZeF(#T_;ZvDyww(s!Gj#Lt6TlGaUAK_8Rg{ilipMF$oT4cO1L9=Z{FJ2!KHBjcIbfTn9{-
{;mI_>DXhFR|1T1FtM^8YQ8Fn>aoU`GX^1N1?(02pd9(eAX4}B;aU1fyEi`XhC?s&11sk6Rmj~LIJ#xu5&)4QZudEu2GNB*Rskc^
vW=}C>hSpz#lYbLIjZHtq>a_HF|6a@xEX3Wm<wFC+bSt8tkNFil|ahB^Oh!0;&4MXfnMPE0;CI!rJP&=qN7kRJ(lw(>m$KRoyZ?@
WuYzhp7Er*LT+eBnJ9X#TT`rBB_N+B7+VpZ4_D3{aEj@M$&sWLJgiE(8V7mo9K<;(({)x;D|E^IERgrJ!kS^ZT!(c^q~Q$o-
S6LO&)Koi2>&Zt_<92yAs2W9Wm;?O^6c6XH|j3XUFpv!U!TqV?4|PdxNr#f9JobeQxA(ryn8pE0$~TW*@xAJba~079`m95?AMQ93
;?=FF7T6LF>Ma<d=*VQzX>Xh{z>CneOi)!0&a^Nyj^*dUurli%R5}fii2DA_s3C@+UyM}ZCYF8t<7yb76u805U-
MU`kog)t9d>rV=L{Qv*(qxcp9|TiT{8)*tu<0C7{EqKmXH3J9Tub9suLpy7g<Mx@|Z51eEz*TfcC%kW0cqZ!`)7*;`o0byDl6NZg
#QYBM8FFA#o5Xd$&uj;WHwSDv+uo(?PH8xz*m*EDfek>vm<0j)KCbQf2PEX@I-NxqqE(f<gjfHMawHPJLw<-
iMT(>fT5<Rn$1HUx*+#;BoA{$(m59n#H^eO^gY6RzD`%2=Sq)H3?st@Wo%0j%AjEkrsf%Ht#d*ww_a6EZmebN0X7JhU}Aaj^QDwQ
yU=ZsGh~SXC8X^WCPu%r}cjm$k`t(d^D6EwHT5r3h}#aHE8N%^u<Yh0;kHfia(PqJ7N81v)68b*Nv|KLpby!aZ2usc&AV`%9|y&9
P)8D~at|@d>0;+8X=|!Hr1}(Zeu)vPFjQ1&#jX!K~*Zl<<pKPDsj-$1LS9pB@+Q9REq~caES}9sJO|d>NJK2W+IT#YAR{DED-^@-
#C;0M%hk2cw>!x$m-
+%e$cbG55tf0k0AqRtQxVJ6`ArSgAvk?hFQG0E>W&TbMsn2!V<u)tWePE`Tzboyfxa>`69&e+qtO$6HEW?JxFWiMO<L=WFd($qAa
QwvvGlf4r<NJVsS_GADZnecp#-
91yE!Y0<2aaFLhNa!4=>uKyHcxsBE_eWO&HC+n&%I%r*|U1eW6J6?`(P($)6`j*LEx>o>_OlQQpm|D$>;p$1jrNTb;2edelKzZux
`wRL=7L;mC_H(3CAaOKs?rm+mXpp6f8b2ujc|O{@zi48bKbU_-gigy_18Qv4j4@lPg!i31U;t^qZbq{6LZODb>lqO7l6^?puG)A=
v0ePwTMS3a7>pH6>0UwyxLd{m=*>mNt|vYnnZ_rojjFp`6EZLlopn&nRU=Q?1Y`%Ehu$fRX~)Z`pI6`e#p^$mFFs*ewVx(J-
l_7R>StRQe<%#%PD08(I*jTI6};G6ImgIX(V!OG)UIV5D(DIp{jA;eOW*%&9-
<Y<@Y=_jn_piWI?XGY67P`+`wq$oRzUpyIXPCxH>V0b%9_RWr7$`DM<BQ4QpWCxIDhDx-5*3O*@C52s47NemD6+Rzr1^^4|BW7v-
Uq6oehk3e_{5zvT^!ap|{dX-
B^FpqJy}vfS7e*O~j2afeUP*Yfu%F9O7OFr)jd3s#$n@ggCPBf}7&!c%PnxXCxb&fsO8LIPV9AK|^(9fVKEt;<%VNO@MHWbQ4l~4
zP(#dA%_yB~VGE)5_OzZ2xnsD^@gDZHdZVFu07FgJ?;w4Lp$(!eI2o-E)c8t7}wf_2<|iv%m-0!u*a>h-
>n*{G<Dqd9&k<q_ep;8w>*T<57MH@%k=K@&V{H#}X7^KP)+wM3aI{&-
WCISy}xV1llGnzg>4;$9SCy%>||^%2fB&p27qBVvTRxCm={8C<&Zk%*OY1`BG02I+;RtqZvP##%_SOE)R){HXFSW6NUaj{s!TT{R
dp@DKgPFm;7<7chm{=khLf-uNOc^_E^h<Q(M?}c}J;MUglH<aT5|g6_1maXw0m1564s3qFwICY-mjesLomA&MNbmiAo~FcJ-
f<X3U{YErg|?w^wb<C8!LWc?B5FaPQsZ^d>_>utUmEgbWzX@*U4nOd{Vx3==e+3(qxrIp6t)&}9MTbkH<Jc)!ur1j1GixSlOgRr*
n2(sqANUSYmMZ!x2KX4MGyRn>dcT_JjsndOO1zh6IN$WOeyqFOhK1Na}C0{#GzPL-ju+&4Au(P!e%<|0JN(_9Re`*(oGeO6{A7U3
d3C;+epZ!2xyDat_JL4@P`JdPpL%}5D?r_f)1D!_9=(7vK08!+bez%|zau7N$0Hntob159DBslZqfq%~IeRpKj#FOjjf=4M#N8id
UpHS@wW`iuiG)WkBxiuhc+LRP6{9K_7+#2deX@9YRz@Yc%VRiju{MDKQfSxQ&b2GwEhTofjLN(DJZE3kpAKKc;ZRC8v_Ug)&dI$~
YU^%os;Lj0OLB+hxf$jM`P-*zzx_VMINfI?XJyx>j4o?aD|hq>Z9-_Xaf3`!Y$7f7)-
brffUptm=OhHR^!+z!H>yOGHFD2aHP)_`N_gt#8YN;Y`NFc57@G-
$8R$CUu*P7@MzmDK(anS1mca>+z&`3@_j^#qp~hW6&Ym{{z9uXx~SugDGD?-O^05R$^RzzK>S!XV-jh4PTGjAcO}1y4+hKKcD-
8BMGifkka6z`JB8GxRqtGpPzLOG~C(U3*J93m~6>I2<t&r$yu`;A#x8N=!m}pZ0~Ao1S1H*}iph)40$aSY@*5S|~obuv0`+WHphC
y^0RAJ(cfD-Ti(P{YE`Jm<4sf7`o>`hp~~W@e)ZK^kpbmVTX5S>OD6Rr&)4qy0Z5jthQph4)|8q#&G2zGr<Q`ox`B$Lk9_r*}<JE
{W6U)km*Gq9lK~;V8hII^rZ;Akzg5XAkB29-GND3nxSH7BxCX+9-
prM8Wc~Kk+!cChAS&+*!q~s4b$+Tas*Kz*BJo;u=o&{$<=L;4f%e?%|@A&tVeIh4P%S51QQ_wdP;a#;y}h4v%bjSLUd%FxVP>lvE
l02b$0x%AmrawU2o#UOsbpaTse!A%7_N;e1d8jN1FW_&#yu1Mjv)%!V>eeV4m3g>l|T<wlJ#rQu#JT)sSvOmFon3fSD6CubFNJgy
U^NFg%YUki&}QO8UBNlQ5Z%hA2xI?rtLq4o+QGW&zr_CU7&%?CjNsDfxbY47a9hp^=5eKGtx)c|owe4LXAE3C3_#*9G`DZXJAz-B
JSKEj9qJX|jw6Xj(p4{^TkBXxm3v(pfh;xOLQM|AL_Wnj?)P*{Ef``eSyi>!U-
l2Ib0_LM0M|NnbJ2oYAV4=$=)zNsrPgiZ7P7q>X6HRA0$^BP3Ns2-
PyiAV{|AzcjGsNRD>oY*ID4ir?}q#|lKYcb|SelKd98{@PvIssU!f%_s_v|K@;`@ko~$uE6T5hCc^F@Z^-
KCwsyJuc*yJxDmfV(nIofDRRn$VMN*m@VdMh{MXh_wNjLm+Y@ru3KL<@$OoKnuHNEb^)d(cVGGu$ayJK=2F6Y}>gXvMR#w!SieUG
-uN*Tx+Y!$}z!uhNvpJn~HNtiH{8rYYv1U0Go>q+GEhQhn4jXO}1~64+h0{bn_%}k%7cEUIZfPz;91i?V^C$BZ<fR0~!!D$%J;48
(Ht?yho2>s0B`<Tizn-+MEzP;2`RupLe-nRldEVM0XEHMJet%xVuIxkh4r0Zu-
2)?DLi9!B`DYWxZB+BHR;kYM<}rlG2)Lz<|3CYnsaW6!{v!1Q5M4T^!_tvLHhvs%M~(d&oY%@YqW%R-7iTzc!?zW18e_Ef-gm8@$
}*rPinXsQgqe0`dB(O=U)}*ZANgrD$fD+ICDHgwXjv=pX{O;+o1h@NeDn)#_ioTsaJayWb!Q0qaQtwwc>y4*-
!0d5Tlpsp<Xg!`PLh&AA7zi@bwlXr`1Et5%itSQh{&~QWB4!Y=8QDppm3S6_oz8I-
Hp(?1)~=9P<fA!Tdnl97j`20p+TcLpn>4aA#kIENLBIba+%<5h>+IQrroyhypw7G|M*!F>q+2)S0A-
$Jv>!#9@lPGn|Z$SbLNT?^Wap(rJyZH=CUqN;24y7e`pe+UaGd;hZL+c{eq3vz&d>kYv!Rjge}&wc$ri#p!cyd8BB~OgBhug^9iQ
9w|j$OEPEBvRmAewj&~77oa}KH2eojhASoIO%;H+y-uB(xbHxC@C-5{z(prP;lxcSx-
08+R2i>_G0eYq(=X%E!P;g5?O`2O6K4Auv_=!Y3dL6ftgL!r363vazJfeFM<S1x#S{UIokV=+PuIPpu_53<a?RMNp#T2k4z3?F`S
6#NI%`36{h-y<iXzngpShSz18=q0b?fl7#^6Wf<SEtHPX5aVx)>^Uy{Uqetax5<Xh`wB&^yJl@kOa%4uMUiJ*VYT*2sA6B{a%-
dYztRpj+=hX79j4)&@6I?KCF$(-j&sK_Rx|aL#_T_iB`rFxKvBrbheOsM+LJBEL2A?xzGi*F%Fo+7b`-
^v61GCof$fY0(04)KSeh#PEF^$c^!~XY-Hi2JTt=#>@m5{+|0hIySnD!bH5N9MBl+Py#=!fBg`M^^nNqSUNgd}1E(^g48EP)4BFO
Ig<D)IBOUHtI;&7%hR$^HufC%*1P%mW(=ux?^4>kET-l(*LW-CAK{v=ZAUqnF=@}J(;<6F@ZyeGXmDAlxZoI*7ix6siETr8b9{9m
_pdF!$gy^pW2apTgqU>i%DV|A$i`KIENv^)%EIe(9-@AKdrE!;Odv(ttV6$=jOUjg)0Xjc=ZNt}j;^lj7b-
xu;N_?i9#6Q+r4wIr$Fr=u5D(^9zk3MO()dOMG0u7lk35Z^Ikp+wqt@`>d-
Mhh_G<)Lik0{nr3Q(%l>;(V^qud<RUkS52cp@9?#+AehS#{hoHyhY7NzA?u{Nl+!V-
4MH?&148d@HU3#_!`?Eld!WOWksXsu;GIRrzA(T;u_kbP?4HNoJ9x389DVAX!Xwu8g&e=W*1GeR#J#9c>gL5&knUwm>s3r$5ECh1
Lc#)}Uy0q^<v#B2Zzw?V9M>IZpWu!v8NEu>Vh+O49k3$QEPjOD7(C@ZriSF0hqT7Fpj?+O+L>Pi#v-
K#qWy0#*)D>U5c}e;p1_AF6P<{B@T;%PAUx8DVX=4x82I@sT><pN-
t62mD6CN;?MZwyN3BPt_wS7CC^3Jrw?PbZv33qMOeJ7*_6Kj#aUc^#>eKSmZ-
`!<l)`BwpTFFL*Gzz=|L<#Igs8x>^PPHlskvl~>vY0kGUh_2o?A;8i(TTd)hn<)@H`ePfV9_&W2*rND-C-
;dYPaq{*xL~>QIGAg0;@HGo$?tRm!*QC$}nOmJ~>0`29Pj0wDY9~iE-
jlq!{JHh;O`Qel#VZ_@g{CWiJ30k<EKeV}x#!=~BCbei?(gdI>R;f1KJz-QFzOTh5LMx;4_|pA?K{czBE(BtYOizz;7mSh2HLVSN
G&X~+Rq{rg2J#NQ2C#ugi`-5!e$7xi6*2}k_o+dK=dY~>n*Nd8oT58_@L4Rp`LLyYNz-uanjZ+8=#tC$Asi~4W350lQz{NjP3ZVW
){Emv_KvUUcFrju!TWT+0iX&Ib1Kk5p%6JP5D$#WSwF8euDygfTE-=s##AgVQ9DlrDBO$5T<}xEo7P-
6!GQ*E(#VXi;_N`jGiJ3K0ah)?yV$7<zX^6{=C}=6p=^9LuX<j)w)l^4nTAvIZOWg>o#-PQ>{Gl@IN^;EB0@A@-
o#zd>pMUeaimwEAa$@a~C?V>JJZZdVS4OBL6;%iCg^eRw3t<S@{ATZ;{Qy_l#l&o_;pnK2i`L*3jT)dhGb&_QlE~-
rB$H9WKiAyy(sau}!KJeJmzb<4!b7*oslj=Cl9fD?0tczGvI5Nqrc-z?RPYg-Bj#yKkWpgMJJExw%1?u2n0!wd*~B%RSxRBTjRUa
pEfU=iZcIF9Z#T7kABiBDie80l9oXJD&?<A4w0{W+mIdtyIBIp;OL6X^Bx70y}Z7W2xyecd%ubC&m)MfJ-
2>PoPb5ot}PbU$1&C0z~vv2jKL{-
6l8SAKey_g(ZwLV(#$9PUIAq|CG;zjuYoAnJNj?rw;Q{VP6;1Ti*fgDZ_L}xy*;)UDfCr97s_A*?Sk;^YyBqXex$|O;67#08$ZY;
T+RUe=nay`3p2J$!{673L<_ivI!Ji9|FN*iJGJLzJR6ML|>*F9#_z#$*B=o+?Y^fivMs0%^-^^-xa(~?MiqUzH3S{7*-
aKf7t8YohS`jBJ!EcL`LbwaOqEvDVe=IAD>H(OFFCj;_akuF@~*46;nrw)*$#Y7||NVJ+sl4pox&NC=7`J3&}(l68mU;t*XjBR;9
C+Cx|ywhoD(LXcDQ5ufeu-w7m?1LJo&GgxpITi)ZQo_rp1^m4-b`pc!tGx{F;3+EJFwW~{Uks^;SfbN&8_!z$Rx+LA-
xB(@H;pucygRpK&Qvw|rXp&av@A!@W8Sg_UzTt#HkiN`!1ldFH%)8fNda@o1$xKscH%>QbZ_-
QYzz!8zB-;z-$nL1QxeRN(R|D^Fcwsca%ectK2fwSKIzzM3z+@#_V^XkRK--p?B-
Mow7&3f0}m>~!VoxPg^bZfP?y+`#x876u_)o%fpKe=r7Bdg=_oo`Sb$Ev|I?SlHHmC<dR!!6ci-
T1h?!xqpP2a9A8KZb%V*a4oTOC}~x3r_VEKC3O3tB|XBqvp3<XfSWOrfDQ8c`X+HwO{EtuXW6k|1yyK=c!>`#kIx^Ct6mODkg9#O
tnW?tmB9}W+Yu124$Sd)zL^ka`Q}?n6fy7=hXg(8g^y`;g*9kI^OQ6g=e<y0}@L%hRP@$s*~1J(ms`?PZB<5`ZGV|9w^H`8h_HIc
}2uom>iXedafEgyS_^DbTcf>wrRO_i`rX+VcRc%Gb;=P-L^kaoSDOWcUEgl2T-@r_WXr?#+{|-
OR|RRg8|!_=(rhtmHtd{WZ)T);VKw|$LCziYB{uCkvA_SW;W{)`w$T9_O><R=eXzG!_LgFnNLIr6k3OyQ3SWp6{^8q8K>rBy(bd7
<frr!`C-
SwuAa%kGcGn7xe~1>s79EjHiQCZVgzv%M{mipd+lFl58o))A=uI4xwNH(MF7V?J)=b>zpcIk+WnIog!E>{jUO&rAYhRNtz$Vh0Ey
mklY*!bYl8WYbFka%&|y$lpL}krJR(PouEJcn{r22ng-c9>XH89P2{Fe)5=8d1q3ublf|esXXhG+FyU>UNS2saf&trg=6L-
kPiyVGvstnfXnP~-1sU{XrBk^+IDruZ;uXqQyH=MhSIul`#CQP-
$B^l}50Z7c((ek?@NAdv%4%dLx`!z;l8Y7D0DR4=H3+*V=c6J5pvU6UqyeR@b8%7+I-
_&&<SW><>djc}gkNh?o{9*+;kQu~{UR1?QSVaQu+JV_*)Sq3_25V>EzcEeHFz%&5+FjRSbdXMN<RsNC?CXllQinfhd4XZ^b9vYcT
r7yHmCz7r5PNk6Js#2{!~)$?R2$Z+Lq6-XDKEO-0wa)7PSn+*+>S<=;~TCOve5m()9>VD$36hG$(vhay1Qo-wV6VgX21dps!E)&Q
gWeDUIVwzSQU^QR5<ZK@cJmR_y5MSEs*-9u6jpGhsRVFyv{-;W1EUsVqw%AQQ@MJvjIzOt8qcdPZ%0^G^@BE_@^JdimE@-
NTOessTPRkp0<&B2RHA!9zRU|LV7LHiahduV4Uez;+_rmKM<+C5E9&aMH?UKqoFO5i3C?UW=7ERD7wY77})lbC|E@!V@(4c`!6!?
Ttf#K#4zckxbV&bKVX<K*?D+yQn5@RO-
sB^#GS&$MKDzl_6}~fq7tp^vu8go(nOGI+!pc@n0kpjyLonrmC5%&bh1+8%-)~*&g>^qR%gfOxsJc-yW_;4OYkuKXu`rJiGF1btd
>Biy{|gJ3DO8=RCXX0)7O8V>TdE6Qzpi3VqGKQ1&AU;Usz$rbghXYt8)u{OPp?o3|$GW(WU}u4GE^f>8+lt)Btt)*YtckD{>uU6}
nIKos!uA86l<&THu5p{B|m@M>L9SYmX-dLdf<N8WiGDkynE)&>S-l^esvyfjkwSF#caHP}knuE~)Q0-
U&<pAZ=lQ>M1Wd@9_$aaq7XMK3;RLCiR=jatzh6OanR>gOuDHi%cT(xER8Ic$xCHkI4IRgpxx81dH%GV3&19o~RH5+t-
3gvAJ~I&W|jXHOc<Roe+DyA&z+p5uXRkIc_y5JG`1@DHn_<_0jv^Ecnpe1f${&-
LC$8lkm8D$VLaq<o&mF+oE={Wx}Vd9t39=I>*RKUgUCWyW(WC{LRWB&aD!>4?nLbNwc9TbEW}f0H9J(+?A2;pp5eW>J5YCPqK$pA
yd`F<0B+D)ytplf`4>1IqXd~hJD0im3;6>NL(-
ARl3D1G;=S|B?5%jZ58UQjNZ)9@9;^NpPn_&*o2{<@vsD!M;Ip_#}k6h@XP4_lp!g+wHA#h6%g_AdSa}tO~QY=8L85<+aGDtL64T
EOV_kBGmpjJn+5(!Mvs%5FR0G<T1^<E9VsTUO#EuSBQp_;xo4{Qc{ZVI;uXsNf(jN&eS=v!LPa7lQq3FRFgfk>{@)pB@eUyr!M5X
`$&S%~8xWHlu-|Bw?XVCH=vT~EO548nZzqjf6l^CDC=?Y1{XEy-shk;6eDrDY?MIUYR!939p&X>fbH)Guu(%yIaI};vy+^9o5n!J
mWP1xtiDH*biKo65H!H5EU-
G0)CeRlg!HY!tW_R8Jd{~NwVyPTCh@>BjdaNCzy(?RERpG=<_4GBaSG7`kRSyM_AT!h`&z~Cvwyf;%P)qL#;rL3vQKZA_2$g4v=)
&%t!(4mXHa|WVZZRP`d2lNZ0`QuN6Vd)A5nsWZ!vo0hkw={QE?5LUeg2f=B4&f;eutqi?A!ZBS(Hn<z%6^Io2JzahdL)VPg4i^R@
e5i@+8IEYfz9UpPFD6e`T;XNd1M$wWgbevwE}t)0spEU#2GUl{jl+FB7mIQIa8&OmguRIm}%>=K27fLG%{x452LO2XLsU!^@zL9^
jYgepwbj2MP;Tyl$?I;koHD`U?Z)S(bXw{p5UI)NyhTaGd&*Rr%HVIRGG&N}UhJOBo(_6~4!^sg7~hqFLR^<xi_tNx?h;V2u9vyI
B~q+!+|tCj!b2@9O3`vVLA#+11IQd|`>nsgPA_ZI8B$6H@(t!@6yVh4}R#COLi7s)}DZ8J$z+jmQ9V#L+Vp{iAISmda0xMNnd-TP
<VUhg7!gB=B*T!6qNp6ec_`sQ=?~115OqTv{VV(gTlhyWxBX!4y@YLDn}O$;gC-C-
}1=K^`fVSXT1XZM869l6y{#uRN6dILV=epQ^`chLcXvzqI*TGglfwYKcCY%m7UGJfd88;fV4|HimzsCG-
<~WntXN;05Y^ZrPKA39@C%BJYmc<hqJEXcFMkaYB4#V%cENYI$YHq9J=ZY&nwPgEd49oqJd#6jAxw1P?v&58Cn%e&=}RX+|c!aJ-
V1xzgY87F5UaECtMqBOW>O+;Or)$&Ln<oH=l1h@-H3Kmv3H`)KuHb3u$=?X>|DLvsE<C0ZY)R+5NXZ<dO^ZDluUEjj46CGC-SKB#
$3*G&O2lVy3=QlPa!s6entfXwRbtaSLnb-2q*-
_b(@U7ioH(LqKd6m0&U@NvassBJ9*r>bn@EncadW#vREi<=q!;i{6qS!3Fu@X?mKpk(^ry55&kCAFA*qbK3B$c{D{Xa=e^@a7dt3
<nUee)QIvy~{}L8Zo~-
E3~#2ud7>n0?feRpWQ`x9}x&G4K7`58wuzyHN2x?)TksuC<hg4*E)!%?NV>>RPPtI0Zw7=JQb>3(o0z{(;7SosrB!sYngoWL6`;=
B`!^)B#^0lKC+r%bhIG!VS84q3iHt3Y70CExZoptGz|a?gMv^2S!EvtLA2sG8BVZ~I@>nKMGrGGPA0?$^OC8{F=^+x3DshgjTDQV
n-G6Ol;V!~%Bzc$_o}ChYWpHIwu-UUkCLv4L60XfXXd{hU1?ABBHl0oC6a?@Y2`@9gY2O_{q6!ccVW<GyNpnuG%-
pctqDX9x9FB^WRdO4KDBiE@JYMdSyeb5pAoHLc0h!e5IgKHuiW0nb2U%3TO}d3_o{kHns#v}0^sv1=rYUOGH^=NIrzm81ubBg^Ha
LyxvY&ZRv^S@-m@rQIL3gO&)hQdIwIb{4&w55x6sxqaBxr0Cjcm~N&g>FY>jeP1qA-
=r0e?7m0M2KBQV6e8gTwsK$rf23py9L?WS5Ui>Xl{XdNcwpF$F<vnb*x#eEhOxlbze#6ZOZmoxQ14r4bL|CyVTd|bOc31a_|A?b@
8NAUaLG=HipJ~o4Wj$+hlv9bygHL3klmu9l*dTgtn!kADIS55HZE1?QTykD?H?WKXM<uVYh$qz??yYJaO*wxQljyg*`-
oeWXWCu*{Wh8ccWVr5C@Dna2MY}!;n{G~oap*v*ru*+hCu^=y{$6AXRBB3imkvsb5v)WH9T>2*H*3l8L-@A?DGEo!c-
I6Ait2;J?f0iUHb%^H7t=Ty^Z(QT=WsH55${f9K48s%**`R-(-
{Mnp0>_*>IomQlY+Bbq4S$S)W`9R>Z(`h2Rh9~A8Fq|v?%?S{y4RS_n>Ntf~I2&S!E`A-
gTXO@r<;shh}3MNWvxX>EG%d?&r|{v?H)pWE7QC)%n?wl^Ja(Gl7ilZxRhW81#nW$cHKG<QGJy$3lKi2B2L3`2vV<?*smTPf*;P*
BY<TuL_ukoIZYQ9+qLu47P;h@u`uVcW#Jh+*<fISUN;Bt$vTpcG^}FubDem*PZD8c>ucW;v6B|W}_0w+X7omiYmOt%?OD-
1i$DQIJnU~M(d@6qBoi8aTS<E!LKmQW$b2ooOvZiInS3Sq`wQBBj#QjCj;DZkJq-F-
y*Uuq(f}JZMLRy*?b^^6Wd|%U&F7N7ORP8)S3cVN!z94!0!ys4it6!_DoX6iL6H#Pdq3h^s<*zQ>ztTp6Apq3EAxK<Hh@$>grvjg
_C}1b)J6R8wNl)%;-~e<_cAQ49(q92AFQ_T8-
wDgliWXRXJz&!A|=cZqJdHZdiu>ivmisbOkbqJk?oDJpxu^|5;EF?f{_suQ)FZz3;gb!!ITif$35uFIVa>mC^=|yetWKo(XBeo7G
iQovxo2T`%NY6UMR<v}KkF$aV`?f3L6}DP}=O3by?l4aG9grSj#<l_MGp8FFs+VGo`Y{X)uMy8(L}Lm_UIrK0CWxBg6AMKeSnN>u
G>5vAiD>gjb}%JoGo@!ke|IZ{kxaCJLE+hjsU042U~IzkI@#-
N?)*f^>4o{`huD5$mHL}JWL`=n3qhrVp~Mx=v|`BGSo@#|DJj<3M2o%Z47Q3=4NzxQ*eH$*v!Lj7joXRu!xE1J@E5XcODeBCcZ#%
=$(D-)Mtr071&3o=WU&)kIjc@D|MCvG@nwtDLs&0aNUtEEx?%bStZpFQm_wiF9k1u-
qamXP)Y<@qWN0$gYnMTF&YZ2Ad}rE^dYm$~}DqdQ?gcmwuilP&TWZmrL~9zzasn1y2bK#tNNqPI!PnAKKA<|_sh3B&TnOJ#hFM5`
j5Xn_yn6Z<!wAp(3SvB6!b@1kIemQxK;bng`m;aG7j{;&XOrCQKrS+%lHcu4t4c_|J3`{^2BQ#qG@P}oid!@d`kR^>+o>@+6&XGl
cqCB5o(<a?y#ye2Dx4vLwujD6;)x7?ET?GgE!Gp$%<OIY;~!Z=&!Tz>$1;Y9cb6{EEU4R9&&>@q$GR!eNt?-mmCzGcVU*91-
Fco;)`McJQ_aovsy1oK3QxK!K>Vw_)eagxO+V~TWp&o$Do-Ug4fJbGbk2U>-E5(cv9(VE{Ybn|M}3RG<SrB{wz-YK~$bK!`3jmz4
l!6k7IdzJv<=bbgWxQMWt(}5H9JbPYe^90M|tm!7R$>};EC==yNV30TN1)>!BhbPl#*G6jvHr<8<h@o0|jI1o}dHn(s$Qla=o~w4
%RRUC&Gb-w^Y=KKbz7esm6NF%`4)&77K|)xk^9t^l=yP=7V-
L`AYoyl~X;ACwA*Vu@Mrgx?_}+!UoqYxzs3~W;@)uvz6rTl7LksBbjM2ncjohcI)eqtEOX5*pc%+#>Lg9|I71GRmAf#W%uePh!DU
qQ*zN2R2!fy$C#>Bx{rTMQ)-Cd^IH6!W@C5Y2i7QfB;jUp2K;v<(7DPrr%lVe-_AgUhJ%YdFPQvV?A^9eDOz~T!1NpFR5kzo)5En
xNRt(L`Rdw|aOpFIYt`XdbiNdV3y>OJv9Y4n)>v)xWqs%WP~W;axx2D@ql<T?O7)J?c0!$=<5Wmb_E!LnF!`&ZSaLurnX(O`_e$t
mec-
T;~4ntMu5yw$RiL_07YWX1w^;*!>2*Gl9kkFs|2gG#*<?E@Bkw|yT*8&1KsO#5E<t9xFHN%;_mu8P6Pna7Q@P1I}Jz=03;9185eK
Umm-j<Z$wbOAERtzE0ai6`y(9AZI&*IJb$@iZMHLAR$%Wldk4+pX7`g{fYy7<sZ7a6TY~RMyrT(beie&B5f%s}!0eG{h>-?-
!`FrA5ae-tdd@){8?(2Cdu|eC}7abr;Q?$RaPZblKf&jYXo>^5s~2d(E2T`|bH|UUK!lhG%cE-
~e@bODhmW@b?E+a5p;05P6|P_`CD(98C#z=sGb#O0g>~DWR+U3;=+mgOmwxrw8Y@x1%w_?N$?19$k`}Em99G0$0lT+EGnr@-
y;YaiQ3r665j>>R7V%M3NQQczL%fX(aaa%#%z0v1hY`t;RP(CFexLUEt7v4_C=uwzc~HELAG=Lmp_(4d&qNE?&qhv^fNKy}mN6MS
EpmH3Z1AbfJM9QSH!8gS8$&`jvxaK1^($A`-*LrW^iZa{rg*R#(lY^)vfb-
4zg_88W=>MnaZXJvu90%@A!i@`s!J6A>Lk$H8vZVF#~EW1^Y8MZ=j>*KhQ%4fsL%r~0L4>*5A_1~1&zADFe(FSubaKfqAHC@oZXc
o9?mmKGdkX<eWrAE2xkX@<Vk%r$2*pP5e$9%Pq+`^nj17{nH+bt7#y%FXS>a+~9-
J^8ji?D+(W%uNUwBgf;4TAMu9h^?!K#7v%;5iv2^kI=Y8&P@42wc04lSPWv2JTg`IYS1U9jLX6ja_`EZ<euEo<R~cnsQ8U`-
UPyzjCNXGD;rDp)o2~os5VJ6|Ix(uj@n~&5M1;L^mefwsHAYdp$=Lg47~lvnA!$LqU3WnkAmq{;gR*!7vlJU!6hDO4Z(s-
lUJEF>~+U}l;KtydNR{S;DC&hcSqA{V>wDJ-
@T;6(`yv*6|niiS7r!JE`j~^`7L?S#<#R49*dbo;j@zqXk5C>PFANTi1&3(n@+}oN(t{e$`I^MExF<<6ma6H3ltphX7yY>ST-
2mcxu<L!48eVkfiY{-pwQFMJHsT^B%$9c40s|q)T`6C3FeTqg~xT@n!FeL#KQxrNk?me7$V<B%oP+<K`gMtoI|zq;S-
@KzUr6DYWBMZ1=9plY5vl6LJc>U#?ft`Mqeo(G|PIFMlUrEg|N0<77&c;IpP2)FoD~fXivl9ccHu3e|)zF>;++!hx~ebfy5L_Mnv
;%JV{e1moD9=y><fjr{L6Qn4DF`x>oPurV{D6m0Gi+BsCqzBCL=F=BrQ5EQ}?SLt)19UU&XWWV48Lw*bm=#X6<aC#G=TVRTkq&PR
KW{h2$_kA*cdC~{f+vf#z0e{K{y>-^J>55dmZEh1ru`woBW)B>c$sQPRnFYxcxMuC={-2)u#9gAB-Wl2gzX_+-
AKz(yM9x+5tmb}8up2$x4MFp-
2<BR)QlK^xD*iC%PXl@f$vtYOkXaO>FwEY_op;>80!5j}eORh66s9)=%c>=i?lEQA!!4<!$ldHTXlHXY|LofH)6ltXq>6*0{8A$|
jn%?k4FO6h&<7WiT1+fcBmP%j&+tZ2oJgWkTM=?D(mW=CD2c4@u9^}wy~42YeH_q`6z3sogNj=WHf~n8y4Td?B>&yvSEA-
?l<sv~g$r+(gS><l;4-
9l1@(e!hkglU$BUGaE`e49Z6gp5BoPM1!NZ~yAcEVXp^^p4O9z<N)?oHB{{G*AwrQq!7O6Vjbj)`)W+J}{Wla*eE53>$)1cqg^ND
VrZ!tKDj7G3g>rxT#G<_aarmIS4=@gS~dU*MDp*>n4-
f(Mr;R|e(8>DCiW%JNA7dMf!);*SXa~0>#Uu3CKY|SMC<3uTetV}=**h}{-0~asfU!y(;?(bF#y+%rfVIeo2-
MAbD@UibR=TprrEJ1ta8_)nbhQ@c|!Bj#%hf4(MlD2ts!WvXPXNzmg!vHt~%ci<RVsaNBm7kFO&DN~Ce!n`cXHL^oDmhojzgf|;-
~_zd(H<*P*`S>)KqVx8AA+~>TWEIxzchUTX7>1%gX!o_8l)oMjR06WSU{YdYi~JjkNb?s>08PN7yK;@4na+xKatrLZ>r}@{V6t|D
tj=6sp#7aXQOoPQ$jUFGAw&bTo6K5#Ddk`10jN1DoF|gtt*vwzYqz;`&UEl9;7-
YLR5@tYqG)^d<F;z>twK1jQ^mhMb2i~3?IMbncn%WQ`f{2$6z#}gQ~A$brFXy<z()!<41uNY*w;7s#1Pto4;;p?&oX&UsUY59M71
h;w65*N>A&E`vWv-j1sX^#%9cwTnEp`!Nl<ZoAqgZ4c+T$RGX%404@t3itDPAD;3@NY6()@2q|-<4M~Q>+N*GP9B4#X9e-
{P2wTMN$dqJF)qtm3HLq7-$>}wk#CT86znGbO)OG&BlY+c{udlTlIe|&0hkHn{IS3vW;x%g8efACu=!0-_E>-
NP#7B*USD)F)CfR4z9|JZlQ#+%TlJh6K4_P=I32{q~!+IVecm1&+v5IQC#RjpU&4LJr!S<R;_g$!kj@f|<;q$a#-
;}Fh!?s=gt>_Wl(sAftb;AhmpG*iMXRKRRjt4W0(hZ-Ko62c@Ld_BzJ9&F}q!GO~I6bL=w>h@_-Z@`!t-
1e30EFr}95?z1(w}czieBN>`NcsizhqBp3-Rfj(UpM`sce*%)q)`E%rad4P<+VT>|EkQV_|!kd%jG4!D-
2%K~5`<v2Xd=eBp6t!x@wwwpjkmS$H|IH#T7!3w}sC_5NeojJ*5uW=cpZy^4Lhd>xRLeM5Y-M(+$9DJwoaH3Br!_&l99dQR-
_7k^@a!SQk%SusSiHlbI%^8=jK6C^R;AEkDhd3+qLfrYP&Qw&-
TDy+zj?l&J<a(zZDBjhk#Mm%XIizeEe{HJ4s2g&u@h**tuj3EBbM5V(Z+#*Rq@^Sc%q9xt`^VCXCw8AUA$ZfH1SG~QK(j^RX^a}%
DDy?MeD|4Csy%J*AyWHOI1P#zMmEcT^kYt1LucdGnNGqDHW)JB_Y0YGFhT{-
w%YGT2=sVaN;NjucO{SuYDWMf0a;4+?zlWe|9m_%;s9Ww^5<Y~l-)=BL`iR`(>>}jri-
mQ$m4zw`D60jN@-A|;Jp>B4rNINCN+3w#$VG_@E}K;pIVIiS#=HT%s+a-9wb9qNO;H@y<5VeVF!Vjj@xE<c<8#wrNasHQ(eQ-BdK
yU(UmBO)_MK;Xr$H<(_=D_>IaP`42hue5ikRs`2(;OEKvM5m3Au(DP=h|W&q<(Ku#}hZ&R#8bIzkamH@ZV2O}hiMq1{~od_GrjtJ
r;8_gup)ZK%Fz5){~i-z>&{l80Gj7fq;+8NWf9B77@5X*hR4zfN>-
dh2$Ag&kzoo^oaD$JANnEXBLy#q)I)@s{<7B8`0@nOk!VeBaH5hRI;vSNwjL_BficavE5<vg5W`<1sNDh(#W~|5kO1=di9V5JHx(
%iHpucFXGOV%T&&)1$1B#!&Kx*0z8xu`EX-
V&uDV<flr(s&rBf^9xZQ4OI*ZPUlnxXTa^qc^Q&(1vz^{gW793Po!ePx7>k>guMtL7H<}BRz#7KLsu?RgMl8c+(`Wx@h_P4i#!Hp
V8uQ1qXZy{iJ%&*%N6t(7!ZY5cc>k=D_2QZPI_f@mb~#kIWbFU#IBKLxAX-QkJsfe&T2QBMzb|BzPXwSxq7)d$4}h|YUBX9%MC<5
zrbdsUNv7Vn2+UgPXNYc#B0tpYVq8(qgrLxT{*-I(L};f@W2x4WlV}x8Qa3MC#-~|mH-
?TyIUgH{GsH&jtcz_c&{L(mj7qZm$IL}BSmgCTkh)##65pk*~8$!w|uBNLuOt#Ss*TPnDm0Np61>?0qk!tWc=%Q_GB7c9JgrO_2w
x0F+kZ5?-ez<NJ%z$;jY}*CKf-H{nr-f_PNq+R4d9=V2~pdfDWu{3|r{V&~<+eUM1O7l9E*<&-w-
6<7}PVK4q6Jcz<pyr}ZPT@!L_Bw?|n{j-?LXMgdm;{+CfU0ct3&?btB|mdkOy72_%^L)}YNIo6vOY_zc24~BiVE9yvSG1-
g01`~76kA<n22&3^(b02sVvxS!yT2t0cQM6%QataV^w|H97L5P@V*HGyulGiby?64V`VXl=W8Mz>U8aUx3>X1s?&L?T9cj*rlP5u
-z5Dm5XVC^=gIN@OdDcnP3yC(nJw62I-*Maj~z(GqAp<mtqgUHS-
6_2ajoCEfi7;+0?0dl>|OVP>k#bde8DgSTo=B(dZBNX|2*?x8BRyl0j%}uFjXalO9f5Ni-ZvVzx;4(cAcS^Ck(Cc+8xCG)I0i3Qp
ktxq=aTejdz&ky#A4}P@#?&ROSmmcP23_k48X`P)MgMK<4$ZS*U+|ZT`5DA=Ha>pn8+bKOYn&-
A7BD&K7gZ_!5h=kXFy0)AmJw;y<`iMNmV7pY5vxlM66<LE&hqs7`MD`A{Ap{sS}7`HcheJK^Fn$rQ@IL$(aIx&N#p8{9vW2Oo&51
d1I7Tox(@zW_BomVe1amP4Jyfeuh%|<9g(W~a+bNDA-ZoD^bi=A8fxqSa6!+D{(%f-
h*lHawE&$IkKjLYMD1im@9heWK^+h4PU0T{-
AEWW^4l<5ruAVmp)+!0m9kTNf5TOG?zBT8OSnR;o)sO=;0#c{`u@;re<kJ(bg<d02;1li2}01#$8Ilz(D<{s#P-
9+#u9rB6F5dO4dK_5w~kMkHxxDllOSGp21r4$oQbnqTA#5B(JRC_bVek}{q(rTfkX`ZpHgNH{xn*-
?)H~wN>t{<6pqet#<$t?*DqrCjC7YPirz38IhV2#pQ=T>aPQuC6W}bIBtR{uq{-
H5sIG$psmx|FM0!9<71;v#_i5dU0|VDK<RBCwZ^fdc(ZL}tSneyuT}}E)ebeCX@cS{o6QsY58HFnF_$Oyt5~L~bQloN{n69pU?Wk
g6;njgnZ)-
n?@knBwRHZa&D>d09lR1vAfbvrb5}Y4ssJu||S_Qls)xtB2kcKZeoB>omui4G(USB`Yy&txWVSm87HEit>BOJNGM1p)>>^38Guc;
^^umUE6lq^#(|2R(9kks$8rUU}4<40p5DRI37T+B1Rk;>CgYBtt8+4Mmujw<Fo%=Op+7m5z3(c{!Tqf5f_E}P_tH_Re^?J#K7`vd
GWCF^JbT9J?F2%Xwru6=rPDZ`mL5U-D746YBuRzzxvt<PkDZaANLdjq@8!gmcU+@;y(+{klQrR&5^AJP=&_+z>iec5Nk#dqQA-ag
tRyV;J=%Wy>oTQoXfR)jAGG_QO>i?%1ntq<8E(EBHp{-vBeyCO~nq)D{uAxT|fxLgp4ir_Gn2qk_58vl-$-
x<6Em7!op!)&}y1b^te<x)r?StCz>mM^ibS}9?IGF(z;ThU}0Xou`~y7OioJSKO_qjCAgxikt;OMCF5m2uwX0m9JNeJO`9z=JG!$
gAv7(RcLDS#fIhGRH&wKn04q?f=toNdm}cK_bhlC>X700EujG1yGMm%&=773pu~Mu}zBW(bCFnGHi)DLyrfrd6CSb&!9!XGqBd1u
ie(nlEIn8dB%@|w%R?izgx^Fa*UtoWGF)(F2)x&d^(Q*@2NdlI2w>w2yS3RG5dViN7k<Gaoq!CU%^KWXVrGLn}PFtx_QvkcJyZ%?
unw;IDy$AMOZ`hYW=o9Vyf1gQx*6iNf89J8w6&U>7mFk-MGg?Lt4NO^NaUk0;1a&r=mScS4j?biyNW8-
CJ+P<Vj+TeHOtzBmwOf=N0A}ptk}WmJ3^5US*IG0X;!SVh<VbwID!oMo*zdlTJhO2!v?FqA40`d}89)r>}V960+fdeSJf=3Ls4`E
@CEoD&0U8IE}bx+9q$A|N6)enFi*oL<VZ0y~j<wh4<VZ2KUf~Qtp*i4+OvgP85XCId~t4-h&|WTtg-
4y?;$@mW3xXrB_pALI+vAr`K=ZxORqE)@p4)!2&MyDK<xmj*BQM+!_5>y^^<1t?ka<+e4`?;kubwT5KQ<{CPa!@|*pu$wPi<?q80
oSr3kl78LyNJ$XQxm@l;+qzLQd(aCEbXZmnSixR12Va0@L)U@L#RmrS6IPW}yO7`E?92|!2v9LRe5KMebfp_1oxZ5?y!)0RWu-lT
hSQXgME}Qqb6ahO&W@d=pBr@}&^MW!X)9i852a|xLt;-
JBdVlo^EIzHuJx!XEOF<sK2kX((iboZC*pY^e+X9*uXg_QLLB3U|N0o3oJ7Z;$&oi1<+xk|v4S$VA(gMf*1s#iX8a#rz#Wl<lDFr
Q-W!_~S9(5qWZ-
??8vS7_OL^Z9vhU2RNn9P+*5G{*_i8_q{uE}Lw9>oUFb!qEJb51}}hl=L`%pKht%Z#p0^4p`|02ok3+2a2Ej<r!^*}^F8FBuLU47
|{N5=NDR2l*S!(x;J(h6k#7v&;OEY3PqBhI38G%zCgqc=N3ISB@Yo`<+1JK472C$djdNV`2T!o5P13$DaDOT4JBRH+a*K&)SD_??
tTxU7|nCG==nl(6N-n+%L+3Y?TOq==&qkw~eL^GDS-h5|I6j<ePc$`Fk+tO+n*H@+E3-O89m`3*S24a*TK^XagtZ-
~>9#VpPpuykHMJU=LK;4DufSxpGU+mO1JN7#KrWNvleBD;*)ST2kM%RW;e!=E~q&YHkb|HH|wU7$iOwp3v^GSh>8JCTn=WFah=t0
m;mtfkj)^TV9e>usxVEbc6FDg<JBgO2ck5ST0*BsWI|B_Q<bbz}7QR4K_+03`-
({^H%zLvUWRpt@o*&9DdDmnqF?z_cl18niLaA4@gwOf2=&WIp<h3o5?}lzJI6F9kx0{VlXW&VN^|#cHt*x=|Svg5go;tY;$sK3@;
X7LJ+h<;6XC7^vQ%t>xMO<H7#XY%D$OHI>Vi?!x&1*FN|j*?W|(h6r4qP<~Hl?8f~KwuAt>S^?rln!wXvCDX{^0o-
@=EFvd6c5uqvbPQI_yu_~I9U=b&S{QL!HGKhE*n*c8NBv$ln=y<?Osu4&O%)ePy^+q=RUZGZuxB?MDd}9igq&ZwmKsPbfj^pgi3f
{?}rxb#482@od5|C6SQ#Q@e5rKB#BtUR&Z*S6oD9@70kxvC!%s%SkgL>Aux7}>b)pbnf%Kd~bU;F5ygg&kQzl@5^Dz<Pda@}}BCM
D8YpZhrB0MdMjIz{Derno00LrD_&+1inV?`#A8LsE~5mTrAh%<Wui{v|@QO7B!C*sC##WV6;)k`e<QGKwtYb~Zd)n+(Q1%FlC~7i
>kaAbw>f+A8nCFoMg_`Gw`9Ly_%T4pxd0|3x<1N47o?3yCBiqhB`6c*|N#sMm2Dj{0znE&|DAb={&4?^pqGm1{)=x}yB|#oURYq-
B3~b7H!|RpC)?(xbs2QjitSV<p)&9%dYZ=YhQ2EkzM;g4`oPyeSq?H=X)&dEk#AAIkvZ37qOu)y#(IXB(O#uuOA<!BenNf!=n2|J
{QxF#@%ehe~u{oYcY{i!?y|uS=>Mu+I8A?Ml`L*a%U_biE-!(&K|d-$)grZ-{p7xEgiJxojq-
F+R~NU&c*77~IwT!ZEfY!77?{2UAUsB|x|l-
DGUg=?@7O_#^J{I&K#EO0A_@{x99UvpImvuXOQL3xzvl+`&)WD8&XS47u~E^UePHJuAJI&L!fzVT|Bn0QqgZc|oHa)7xWr-
&;DE*m?kh2a&RvPan>G#^!_Ljmo@Mhf5W)SkO*>GlU?BzBk;2pXQGP&55g<2_@u(=+WvbP)RKgO@hkTk~x;V&5|(36vri+XlMnRx
$^MqxdrR!$O21IxuY2_290%uO%2)^l1kwBu_7@)@)6o81#RT{xRh~XcW~8=ob^I#PAap}+LSVNA8BZEC-dz2bkHi@0Zih;Bw9OZN
7HQiA~)>WW6vh3XX1Y6c@q4v!=S*sy*vSh6+9*tXBdE&r3uRL)g|<paIN^S%HRu%_@MCI;Z;P6$ezsTgvO5u5+n$zk<UhL4A|lc-
anh5DS_F8fFfvd_8M;2<eVh{=WlZnOUQq*2WJe#A$^yzN`CrOcim_zNi(9R5Fw@K7!?K;k)p{ocaz<*DtI+(Gg}>Dpf^lqii=k>$
8y|AGjH;7+=elpgkdEe(rcY<F4Br^`x$@2wIh8GoMdC^Na5vm)^@&D(~zN9JRheK(v~`U0RLzpvyxMg$gp(o+nZ%T=T(er=o@9#|
7}}YfSX9_&#C!6dfQgj#BYVsc5FmrU0w*L>#ZbM4cbxcUP#aw^F&&Qa4+QxhYzX@Y9mZr-}#;~>JtgK%Ne~`u-
?8R>r#HDoxzwW;(9>|b-
%+0h%DHwB~3Q5f85t~A@zN|u`=$R%r;SqT2EV&HTP2{$OBKnoea3we!zra0$WsKJUFm0s=^z;CyDpqVgXzOHL5dlU6X4CNps?!*#
<6tY?M>VX2dgBY4vy4-<={v&y(05j@RIYL(sxq&}_jAE;JI7U=dpKpHo#7Z12fGdVV?SH1YhRcjUFW8GaDFF5A@zFav-
baPuj#cd_WSS|)gk-bfW0ZJ!fG<*y#><5X-
DB^f@!T<6^K#;Txc2}R~$S(BaxoE)qH;HNwWiCy0G1m1o(EAs0wPFC6B%QA;$YYij|>t+$XpimoDDa5vsg}W+68GqE}te_ZMry0O
jH<lUozEJ$B9UmP+6hDSTp=!`zKF0E?z%mvRJF$3#_l0c42t&~mrk-DC$0v?BD=zd1oL^q%ZZojZvcsQPclGIZcz<zsy8*%o*CNz
I=eaR98NeqUYewzy?Z>DQ8a>_dPj#jj!tXAAzV>_FaMckpoJ=B*uA0Ls5yQ{I>efNe{Oc8|5=gQGbuDzLyS;Y}<lqI!V9_a$r?}+
AlI^cI=Y~^@Pn-Lu0(T-EVy6RlCy=XbA3Oyl7tXGqk31v&KPsV`-)^FJAFb~{-
WI9eNh08;rX{WC%kg%OXT+0Hz*0V3mzjSoq?QxDQJoI&eYRv0=%q$8LJ*sFF-6l#r0~D0U4+8}0^?B4U7!l6?f}3VVN%;x?-
wiS0ZM1i=PC!e(GHMIPTQ~VtYYMZr()f9lJ?ZYs(3yN8NN2|s&~WE5`;D_bCkgR5RIC>i03VM$m*4V5bc0EME=<=JhB=1Qfy2{>)
59Y=GTqI#b|F-F8lT0xA}&fcJk)v5)!fkMT5gwB!vW1ks)CXG@7s5lfe=bB`l>!zUAgkyNk~?rcIJ)TS-
6tcXgPWbM8PM%phiE5bT;FNITlh7`iAH(t#h$WVSN$vVc(c?7g`t6^wTRJ*HmAJK`UKB-y0uUC~E~-
yl!@o6*j1M!K_qpnRMs%nRgVfOj#Kln%Dp4ZNAbZ7a+WsWS#6{gHP~n)u7~wFIbp0vDs6qpTy%GhIdpt?)etFCV3s<+fRb91qeI+
({y$BD#+YMxO@ja<*+mvbT)n&a}eHRY+-DVgjdxpa9&)tydvtRgO3~APE9e?y-
MJugTsVjeSssE{HF4S^WzYy#asz8v=qhrIq%YRX;@2Km`d?*qDp_x<}V{rh$BDLOkO2y3QTdT3Ol#C3Z1hX*1e#ZQafxwc&|Vp7-
M!0|A!ma5f97@A!hxU%((Caz>`Gee=;+!r*lZn!Sc97Ya!;;2-CMt{S!yrb%DYiVaU7J|fj#5Tok6S=?jM+-
KIZ_7T=1)_rgBL$!n`?K$wMPF|ck;D=n5F5Mt{@9VmgzF<_`fcYfk-
x#^^?kCv%*~Ifc$K>%LQ%Q%JkMMqjm*wjCdt2Ctcj>ybrMa`4b`mDHW-pNYhsO!zde#;{Zhgc-
>n!l&GdD<4q1PfF#6HM+C5%^nLyiBq-
6D5|=l5|uSX~cWJ$18(C0m9)j!=ctCgAE&9+qElLg19;!vhi`s7>wV8>yKr{|KJ@;6?LqD$Uzf(bMmZ$uj=NkkT@I@s#NLPmy!nC
(jgPPqAE=9-rylK~Fx%)1ehEI|T%~^WDEAMV>{F5fM`O=$j*d@3@C?4hc7C7V?p)`K~Nl1Vfm<7p7uB{ZOsopP~fwXc?W-
<AR<gtW4rcVVA%@k1p7c@HpXA{IO?|ZC5U7<SSI0OnU+?GCG<|KRtp`B8Q@<+$q0P%d~{EN=+VucjfxSka2xnTYx6jB@3#yAXwPf
E=O|nMcJK?`wW>%i%6y(XEU#Vu}~Xtvwh5=x^qd50tj)SzD+n-
Ox{!U9T8IN1394u4C}OiH<iv8L^`~&VqnhyNhadX`=XFP!ppfFD)tA&MdaKA_c?moI{!0Su2~r;NzE+<_4*l@Sv;t@^C!)-
)wsa&FyTryJ%CmxBlL95d!Rzl75%w&qDH~weefxmQ(YAGOy~@Sg3B0Vr!SjRvh97#TQ-SI(AfI{X-8o+-
>LZ)wGHy{7iXK*GINLtv|iodbOuJFL)QW{3N5}*O#lo4XD0Gq^Wjo?4-
;J<S;5qg6KIi0mEpQX#~SPP1OlE=oV0PJGYCwAQxUk9eGJf(0?Bou1$vBa(OwNjiSe2-
DoQ9|ks3BIshFvyz5<?x=dAw`&LAix+EQVJ=NB#r779cXirPQLDnG!ckb()j8-
mQCRo$sgGk!OiQM=+n)A9UubPc%>vZLuMG&;`_O!WwRYP7FU_3-oDc_?E(p+r$`fVRF0`Z^^8gVZ?ucgc;z#c{U`#@~PNKPRQM@-
6Xj2)=93xzNq?UN$!HAL9>nHj<?otfy{hhU&Fvw{|v#!?8U^flcQ?*$7`7oPFHuzSJNhor|eHSoMMIvQOMB4-
}+&W}b;Zp{etG2A3o~SWdi8$dLgQ;FGkTzKnQp$b4?hiRipN$@v%_+D#Z8o%@o^DO!(xX*&8lclYV5o9Yj}jPbzg4Ts{`K=`t&$M
0iWipR>JhHBJ*GcM7hk6UQUqIzfiP(VFi!X=zo?^cb#mm;A)&vq#AVn%6iMhy1-XLCie7dI9=F0tSME$>B`y3I-
8kC<2{jXqkjk*!#i5uE?>KU)g}-
C4+kWxZe|)Mgvd1y;8mmc%$b^@()`YW;rmb<<QFBKrczZa_d7=jnaM_arS+B2e$TN`034AWbPqOYk#v0-4m;8|rmj9ctA#%mM-
P*QjVlMUL|H4fS9ONO9|?`i>|!5F&zklE&mzTpOf>yvSl6!Dc3~!+rK}g>L13+B5}o>lDNSiG8t3;NqJaQgy11HTv_|PhGPwRiPn
Xtbj{w<wkVFl9h}_M&fq4$SrSV71SOM;h$Ngr+B_HqpBS-x!&pvy8*NJ`1h3_=$6UTtP-Ii97*F{!TIuIVZyL)jy=Em;f7n;Mnh!
GXO23Z#d<jV<@yj7J&%vdFjkV=de{@w+y}$N>Ow<1S%XNJWZIfP6%eeWmtE#=DEZj)w7i|g+twh`1GQ8A679#ubF!ru!+@EKj~DT
3C!~dTc(bjPyjivKF00-rp6J0~vhqmocIBJlQBLH|O(<()CF}{{@(3PEP^%x=sJhLKddK?fl%(8j{W-
l<%YVcir6WIIO@vm#x@ch()t%qKzA?_fyaPq}H`ASzm8KlA`|;o*&s<<9O$}+N&Cm3$i<|Z99}rbRTp+p6$?yU6rD`vGixGVz&lA
)+=SR{jR{ah4xVqbgfnvZ>v(wa4gD}sN^#4Ka7rCW(P5@vZ)9y22?7aAuT32x8>J&f*%MuIwZSu;oz+(wid})Cff-
hLdVumGGe{rGHh}ByD%-P>~{a@r$cdVSA^`{|{&wly%DsqdVRe61nt-DOy>(4&EUweFjp)}OlfU0co-_EK4NBpkC;|{w^dfqt8N=
12ET(M$>p5VHz^3~nZ+C&b>q1K^@?ORlt@?V5@h#M`SDeY!HV$kr|`4RbuF5reHoQru!ZeK>mL(iB+WhkrZWSn4x63Tpi;-
w3pOtWGnGTa~D%k4I&d+x3k7c6V{8x=KeOo7z;J`333y_PHzAQmD&-
w>H~2J&|GQ2Kk<_B0qr7&SlHGrGj>pcsq|Xk=igaBmk{9oRBCki){(h!lh1`eFJ=3zFLES{%32bS;Y*e5Pis_0<J~;;zDZF$ix9C
Hb8f$9SPm1SGc+`}v$hP{gF)46H^}*~a~bo|V!Q&!6C$>mn#I--q`4yTk7C7w`ryle)3D9^?IVPOq<1K%6z@57Ugo&|X<%vD3lb6
~jbg4W)%!Q#PhuWv^BQ7F=5K^qm^_M!y#?D4$~dx66YydZU&%VDoFEtUAvmOHj*ViH{fsWPr=hwq64k8tfh3^<6OK$A{k*j3mBlo
s`xIp=yIS^+7`n@Wq-
c?ecZTC{EWYs+ee`_cRi~qE14=4V4%YjqC>Pf*3Kak?VKXxOR2jF#SH#Sh0%F^#5etFC1DmN~*m?PdZ6%W5Ija83hj2?~_ff$cT~
qLhJk$D{81I4MHBzTc4muLx>dX>^o{nyK}02Tugk8H+C6(Rlh%}X!K0f6EO>m{sYX}s$w_2ovr<6uaJB=m^2xI6Lj=03aBsY43is
(M4*0>fQ$wtsLa+Y;qNf@G%ZdSJ5lwzaUNqeFc@RCA^GCCq^P^G6(HATt(9Tea1BYHweUWaDyWNW!}`8n(~e2?fX2@2+8P@g;F%G
@At?Aje^T8+s?`<H+6?V`mlry`Vh2U_0jroTBCyML74X8K5#n!%%^Q?qT7Rfy74wH79P~{oDF~E6JGzAu*zyK?DO1jX&=M!a+Wp-
n;kr9sZfy(FRmx~VW7e}spo9xpg7hVE(4^<06VtuyZR0gvegO92`KLLgYBdd245-
g{%q}gI_0tfx*t{Z>^uo6d$kWwo?wMk|1_2un%bg?6%8sVbW@_pn&O4G}_rE8z@z{_~RLa<GCkZ<`dhWbi<%UdhXGmx>#X4<bz2(
$ug|961ENIP?DR{3Qu0fc!(E)GG)oW*z&pr6=nR<jY_-Nn6@LjY=TCV;;It<1opF($UIis7YeMLDv0B&Uq1%|<>8(WD+zeKaR@qC
rW<R*{JyI8)p#p}hkGK)ZGGuy(#M?$q&lghi!y6tHd!zB@ZW1!wmfL$MZc3ye?*+oEU*gp#1s`$+L^g10I*9&s$SZG+?#<t4e%Fw
c*x!#vyj>Kg(vE;(pjIvS>JK0f#oA>@A2xMhl{ky;%z4ZP?0IISxP0E<S6@=rIR~W!t>~>pg5sVdRSfU?<l+qIJ&wy1mWen;h;R>
wJFs%Cvr>os2Ui01XW<@ZK`o$o)sg$cWq~3~Aml&3}z#?r4^;(}mv6RYNg0kwD`W5B5uX0b?k7KA6z;D`v6@Fda7<p_50PI_-aH}
yv63l>Ue9-
d5biE`LSpZS&ZsNot6W3dBU)~tq8Es6X+NAv=uQwx~GCIGt9`k0{3tsUDh#{hFsr!dhfBX&t*8ji*N{I0i3g)oI@GcExa%)xjKa@
77qDaw59Q+B}cLSY|*xMgK1l@}-@UI~KUgS#VF)IQl12b3XGY`JR*1}7C>Xt+|VL84BxTf%@O(AusLV%%-
Dz#yIV<QpAh3+bk_vwPF#Inl_FEi?w|0>LeK>ru93pMnPnh28?S}iD%=k(S14<z={z*%|~UUhcHZLCGyCL`m!=eR|eJ#1|L>!`?%
tH_u<WwhyPD8tV_ic`ZXz9p?z2s*`pf$`kq8I8$ZIpx31e;xB?So`|X0T;eYzr5X18ysprx0NJRxF7V+HP`Q--J4~oa9OAsZ|Byg
;M#toX$#1`C)$B#Y4qPiFjAf7&$}_}l`<cL_axV!a&SW;6?GiUv~?j8aq4`_pCgsIE3(4NwpiU<t>p)RE-
h;}FBjFh#196t2fd&qt1+L&dCBE9B1`%T(4R|ra4(AoG@B_mC~=Lrt_Ag;Bzm7E?YvfUjpD+jez!k^!$jRsEtzLhP&w?jkHKwp(^
9G4Et{LMP^hwGxgr?a_K{goHNvWQt%OpPREk{izc0Y4()w{;vR)(5T$G{Q@M$B&k$YB3_5AW{SU}uY(w{Mf1+!XdT?oxhX#FWX`U
hG-4Hm0>D-
!O>L%@Ua2c~f4cdR&E*R(yg>eH4e2xx!(lVO42Oc%_DjkvyB43kL@TB<k>s24Nd><P0Bdt_AQ`4Wza6Th)?Ux^`Z7!z@=rS@-
Lz6*nfd}tIZx(vxf^Q1K77Z#tG<Tzod!X&$)q^!=ooXz?KfJu;s#6E6@sSD{DJZy+yvB6>iDcv`xJzTH+?1<SA7-
lh7L}G5{zqqLz!Gz|_`XV(N4Qg>HShybLK@lHK|ApQWx|zCign3w(k(<r&3nzNiHOQ=$GmY134K2VZ?yi-LT1BSiBF&J4R!9$}hD
i((bWs9rAyvpxyNMPxQ1Jo_y~;+wk=l?~Vj_kI{QULH!UU7=hX7o0p+sv-
0Uou&`8RT0@v0byonmsbde{S49jmsrZnU<g*Qmi){j~KHs*R^#;&ESsx|$hVkp7Gk0vu^nDh{j8BBtT_#@;wVR=(yfAcx~xWj$h9
>9TLWw^su#N}Q(CpjDpFP~LnO;J)PvTIzXYLUPKDCRmlKC%occsCg$^In5~~4O$Yi7Ll9YL*PuAGO7z1O-
Qc?6#%12X`@=I8|ng4x}Dni1#Z@Ed(`e<;-ocyDruYH&Wl6Sb8x^iD-XZ{Vxn@H44}&%Uz&Wk7v?|Z*P&zEFp2sFY#~X5aZ995S<
!va-+CWK)FZNKPOmXcDWrEhp%|>;+;4AW1EEB2hlYwQ?RWcS(QC=icc;PF8+PpeTe`;hX}F`?)CTWnTab8FVHbPw<w)oA$LF+n)-
VSY^Ty4*yZfG&nJo0P>Ub2Rkn+=*)ZNO@y19BfDdZFTQ|G;tbQ{sP)rsa1bTziDpRs#jPq`YhF5%xL$b34q0DQBhy_KcFv_B!jk8
1G%@&Ezn{mrb4;qUE(MSF0e*O4+<1jN>ip%@YfE|(7klISfT;1#i6J+fIAJ>5?kkJ5c7chTAYRyyXv^2r|@g_4ZXjW6f^J6!IBDm
tvb#7ciVrVc|(xW-
j#?~iXse*{?ci+gKgi?$8h!lBU8MGm}L(!C0nU3{EtuwlMs6XNA!U>KS#fk6eRNv)2*@$>@!Ht`_^UDT%1<#kQZJBQ(Z_sk1bHcj
&cj%zug@N}AZ4W9=FyEWweti=Ri@-
lG3;D1#Kh|cGY64u=E|KN8Aiy7w0xOK8(t})Dj*9UMYQ@;Oxh&H`H=hB$(xPao;;SrdWBmy+rdrr=tl$KYzYYj@<J~FpLm2a<NK$
;TyfJ}S*Zr0hAAifOWhX}|v^@D#)uuhf(_cq}Ysp;|WiaOSf3Ssm+nou530go$HQS1@GzdXH^fNmh{7`Sy3hhR6*=2|Tc;PP~z|G
YLV2uYW%6jOTcVZQJWfO20F<hm)e>h8~OE!fCgCU$kb{L!PLZiLUiDCrYbviYMZ?C}$&3`a4262#c#h7?z4X*<25D#&{I&i`3e=>
AqCk8yh7qQ;Wouc08!xC)##d#A|3X|Gp|ey}%Ff=OqB2*TcI-IKUg98scf<<cGgX~a)(Us)iXM%bl5#@r6n(R|&3+<U}B+bk#KjS
uMKQ5%*a#&;xpvg3-
FtSh}G2ra4?hIrZ6ovx>_Gn+>}Hy_wdy<pmJszY*tC@kYAY9QAMLeL8fuYA(`+`kT)Af?vD|F$hv0eY#EV@I&VmZ1M!oF`z0zYI4
@>-
NjZp<(KLLJ78Sfu>9U;0=}^^{~p!n#ZawTYE{FtR<uAm%P<(A3cz39bphbM}Yu8{}F_8fbJ)ps|Gi(EAW5g=8%G<zq#+bCEn>@p5
8yVBAGO55pVnB8cProY9S%6^{xAu8u~VEXNSAq+%M&eTR)Oc9Miv`Y7<nON{LiEDvo%!#}GuyuE0Rk56JtW!AQ#kz4z8KNK9e)nY
3@CS~qNT0<Y4*Sd?F1bdj(j-
7loMqn%S{WnVG#iuX(0Bte~c+b!u;VR7Vy%V&Rc_nH}AzGy3t02>Jet!hzm3*dH+)E|a1*HkYQ!e9!H7IX3R32WXYV7b%@q@4KAE
9XKpS?X1A7n%3h6}PSnEgdz43JX7;j2ci)ennYY{#3oz)0)sDSKc@zq~hl6Oh$A@jc~e(+?JS{{66*B6_Vc{)G*V9MN}^7Lv1tXu
nnmU(`JLs$_iD4<U;Uo1k-I-_3ndeFoMQ+*?6+!9naMJOnT7ua}n&^)Gb((a<{=RVz{}bW#FQ~|JCB49e%Q$RWg7-
LjR4j&&ZA1KjsAWFK}3*^I1J;pLZ6`dM|j#P+CX{qg%j4+++E2oe|nyZC%R~BL(@2?13;D$l%<4UFd@(u53n6EQml17y0!xW94L)
Sft!`RSBz5Ka{s~A9eqdp{Q3nX)ovl*Y+piQdn^Vg^|Zs&eh3>;mI$jnSUrHplU%6O!#J-
6x(}2!E31kA?y&V(FRIPG^S7F@^?<Jj4BL2mkxsp0h5>$U|3yW3m*z4d7YyVi5DO{FPZ9A<9%AmXy`8n=~6=LCI}}+yLGLO87R)v
+^2h9ZaEZ<!}YHT<$`t(<sH0zgLew5CUY<lG_XMEreim++VsJ2K>G{vg3~n7ed$b9i)s@jmmdNSdi9-
MH*ll{Y5~L)WnA%bLRYCIwLjP-o(<fi7gN~H`TB4gcI-VR{MA{eu2JdA_s;Zr8)S1=dOVP#u`l;1!&Squ=YKW11zE@viH+j`56Ug
^d?lvNYjHp5E?EP+qq9UK87L;Edv$2)ORO*;at|WMI9-
AAy_8|G#_PPwAOE19(u(c95e+*GnO%bHkMusp1Pa;s9&hmOXwEb&00z8{9C?B)TjjgK^l-
34A!wpr3h$)+X$OKbhv03+5@)gk7LjuK^{V>wY58Elo!<+C)H3xkxh@b6<M&TWEP(g*cuLt032@9uK4!;YxyZ(=DxDqpm6K0{d#n
^-E#)>CEf>S4{zXAc^opYw{hSe?kFw#U^;W!~3qq<(pY-
77eY9y6BHe<yoAye?3TSy8HOXx^*9JPQj@I8;##PIMNA!y2J6hE(+i)$FV`4c6{op!ct&apuy(C?r-
BJ}@Bz6&^q<O8;Y;D_rV;By61mGPey<hm$i1k)rg#8fbQ9#s#gxSa~If{ncW7Fg`J0+03fd7ClXP19_|LDCcJDQ7}<~moinCt>_k
QtSR3G*0r(6Fo#ADDde{Z5SMukzFo^IcMNF|(FLg1dZS>X5%+Kp4eBG*_;;BNH3Tql3WQUii#;R!P!@*<AUeTO8lM9u3^m0RNl5A
mr^+OZq1saN|(XCb-QcQjz8*rfp<t?~x7GG5=VL9e9TsGEtQis&Qec5tV2lLg1&cA~==-
>i9Dw9f%V3b)Yyt`#;i%D+?BbHx0fit?_#yhDkY1!+^bos9l9`XAS~|AWgtU;DVZiy_yjoU`nqI=TagEx*%sjj3yLi>E}J~Y|*j|
M)T)&g|;5naF9KiEPWD%j!W_`o3|t?llkKt`k~X>YD4<gj9iM*s{xbE_89`a8Bo-EW-
X5B{;hbken~}(kcVaoz(SonW7Jdhh2iUUWLJ^S`jF$`Jwqf{)W(EWZLI#oIAhj9OKrF{$fo^N;1kULKlnjh^KFRsLDHV8nIu{v9}
O$@1c!2?={Y%7;vweM6{Ean55&IUVC71~N+Ez&b8toj&eNzn&bEVi(tZ<F>3cAJAzDU*JVaIE@$HXTwB>ixdRbAan#wQUuq&pFg!
0`;+UupyroA^Ez)PID=5IBH$O-a2e0Q+<pVb~rPNa;?9KcHZH@Rh^!es~EKuFH*`>~2T&Ll^T-M3xgMCpu5_-
KO*H{v{=1UWeffHIF>KRIM3pilDm{ijSR|8GNz>~DPnj3ggs!^?+vQhdhX<MeLREu0&D6a9pg@N0%`Hjq9dTzD?#psQ6z;V~7hDC
ye!7Uq^b8dkBitqSa1nl^j*Dk3j`@S)XmwhH1)Has`}u}hIl@W<Upt!kXAafKb#5RT;#p)AbWjeqjeZ`HKHiIl#Yx1W&p@a0}G4k
oMgp#@B93Zsr9AO*yEzESClryDooHg~?Q7!-@K5(vz_e$nb*wnt3T9S#7zNkpRC#l#VFfT8k-
eGx{MHnX_*9tQ0X=kO`Q*oq<;sGY+d77L9#`OH^l$c&&T{>GGvg%PJWkgmsd7W&DGf2oc^J&aU^(&@sIluPgCz*b0<SX^7xnyI)e
@wt~haRfRM|HtQ%Cr!dB#jrz5{s3)nK=!Zl6d)Ldzt&<ORT~{tV3i_GSXsEfsBohtv6Q^zZ&=`=1fbl<BDLl+A(BrPWyiZTu@jZ`
XxB=-
A1@V_=tw8aY6k~fZHFQ2X(Y*&M{IYVy{{M@{M_CNFurB(%wGS7ecUPi3v}vUMTsE4Y<5lcNAAA7z_b7(xIu`^Li)beDOo?e8RfKa
d2Bagw@@Fk4pQcyfhI||c%N%>w0e>BFd)Y*nsho1(`p_%{PzS_+35zSlU8Qgr4>XImJ+}E(j&NRzn}vj?@UBu8f@qpcN{DxkT^vs
Wi%$G#kpIcZxA8qbcb&m6h~~}Z}j$LzZ)@d0B(K!gKWg~Ru2>Vz0@n5L?U7;7dq6>V6i->W`a82m)sPfLJ@JddvM+?H-
F=mgR2HZppNBj7btsTE9JSP&KxK*H>sm^BF`&>pUgF!V9e)ChKN>su1LzRQcl^#Mn0l)Z(-6WIUN0eNF-FzQ5ywFGe5ojd^*axbj
@$SPz}mr+HeY9E<=9o#cLU;veG>8p@1>S1O3rKLgyy^)%7hwt?p{OCezHqEoM9v>TAm!fy`I!{P+R}!RWdmnW;WF!`j{zrA4nS=k
KOqjnei0TLZakizXqo{dq<P(F{aCF!IGR&&|z*SgEAb$X|^bOdTeK|E0+O`T;j0QIbkzcPP$4OA}8OQL!~Bu>rGyze7_`FaLe~ZK
19+p#V#p%I#Y+`Z&GXXS5WGDVeOjsFpzWV=}UM87Js1SDgKNzVDIcTv&54_-
ih4zPs0$`#|P17sL9QY?_RKx|r1m`#{<K%Z@c~Nkc|tE-
r9I&ikMq07bKF@L8)90*cRh)S^8rb8m3;OG+R&oXXT5OqORH&A^Qw1rq!4$=mfr#(<b<$($DxtU{syC<q>9Ch-
LvY6?0LrUQSuRO~fc=j)|pJ-aexjk9h`i-mEc{^Y!0CwME~@tLbD$8`1t82%*{WnRzAPXH}cCHd)@1=~kfeE!B&k3)-
1J3Z)N`33_TS}Cy`_jv)dR3NCcc*gH_j<RL)6s=_fbX1AId2lj5Wf{VTx13{r!bwL3vL$-
fk^OeN7t(DvCkxv9W%T}V!<eK&aw?vsB<rua!R38nIDa~n3>yoE^e{@6Ie%cCkPrGCc59g~J4|(3Vdds2d7+&z-
ZYitN#t3b2Q9>$NUH*S)n?GLA#U)|jgq@t@ELlA7rb^X)DW5fMBe6zwcJ3CB_y?c257U)bPWA<k^pdHRz&`oTa0&N$DW()-
KwpkU+1EnypNXGhi(~BOxd!j6!_2v!3)^qhRXO&Y3b_z<C60N?=6ObZF|aX>$1@=u#I%Jg=GbDCFw2`!3w?-
F1%+}HJ>R(SvDGL(~&QB^4SL#&R8j0TizHlcE|i6mk-y2^K+cv-
=moiMSxKDB7z|W`b*se6@+n9<zqS2{%25WY81f$jO9DYU*t4G>I(7%Ro?#bCoN_?UA#{|PW~HFdV~mqY|~(wtXO9Uq&O^6R`Mu;u
sRIx&#=9Mmc0=cLvQruEdBL(Qe$~2?lfQ}5ju?tHNZH(&t0WN527QvO7@;k4mj1*4FCe+cJCIkHH^MWJ|w`<WNd^fY6z*gjko!sV
h85Qw$&Z^2^<A0jog?^<LpLAcRQ2I#2@U!bm*QufrSFm3RxA=>gx-uMuV;s1IOJx@JO;g(u9P_F4)63yk5$KouopGqFACE_u#2lT
4oZX2w6k?2>!&QuJddu-6Ejm)>#>ae$O@s%*}9Yq3G6KP@VSOX{!+<Vhdh5c$_JCpcE)mF$BV(23uR&IR8oyZF=J5-
4Z@|sns>WUQcwUlGE%s$5}+pi7+P3huBMBr=I+kLmS;IXI-
{$Z4UlOMDuH8>3LSxGYeBl_#)*MN|b!sbtcIhAg3sO;$;+gP7k(7hr0_U9BK2}gP&3Sc<2+>c11mrFMPbru@4ToZXMEZp*_I!STL
S0*N3kv%?8TUPdr2O{=|=KL8Lh!vfUht+1B{};<o&93kNb{qfG!v6db>g1c#b{i@B3E^g$>@;I9W1LLgexC8C*x#D}9nRbwF!Sj+
PpERx0SEf+-
6Gk<7ZVb&fmcjfS;vx$>useGU~k|b*n@vEN@(h0oXnV6YV#Q+^t2j02@VE`Iqu)TVR;RHHX5PhMw^0b&A98Ujs(FFhXGRO#{j|Dm
#BJ&y73?7G0ny$u`Yr3isgPqCp;Q8kmtS4=#dq~5#thM;4)LR9XCGVm1LZ88+b-Hx!v;??SLu2lj-
d=!|*`sPph1|S*KRlvZ;{dWYrxUcch($ObIMf&iRcNGAsFj5DeR$lUZSNdAsqe+Ru$m`u`q3osQOP?s7^pNMAbnJqP!ty(_u5#y2
&$4dihBi9_+3^TgVsPi^xD*-
m#A%0sLd!c@gL?Jdf2Ep;aCqmQ6ygvl?lM$<rt}ZLPa^WL#(FIudc~^b$BekUEK#HfzmvL(etOs@0DPNNL_T%8{>5`!KZs49Sy${
dj&##EbmCP0lN%>bPv965IKbG4-@%L#bB;&wP^PKdFUW;z_-
g!7bVyzHaHFSXLKgIuA=29a}^@sOI3KB9)A*jeYk}iZaa`)5Q&+99hU7z-
=2_dk(dHPXT1oqn?C30YA*8DF7jS<3b1M&U1pclUV7<WNOjVivTj%gNKm9$!p~CRugmrfJ*zz13BpR*whQxo=qtfmoZ^9qgV^j~g
3$1Fq6GAdeCq<-%u1c=m3Y<7D-Yl8t>dKN%6O00zk7h>{au5zHfMs4weYofXMeuw^qFr_Ab=M-
=FvkurU*xCQIwC}T~v1`x4tWhI?w@$LM}mI=`oNYbc~~C4@PO*+5}Z3rIUXpc$Gu^<f!14_IFMao8=EV4;No?wjeU#v~k5eFlsl#
SbLo1ya9;;q;{^I7zfzAXloXKHG`4lee4}~C}GD0S27~^d53?MQeOK3+qWF}nM@5`JQ4caoB3mWb?AQK0ZA*~BbD>8dl9yvM{!Q%
B5jDvYCf~<M6@)>XUBe22zhCLpu|ie%U*_wyOV;#FPr%mO0W7X412c;{@RokhR)bJT8V6biZMy4eHPf`w-
vU9n|&)DZEP>a>A#pIm@PKIwTghpR;1@%5lFJ(kp=|8Wj7%WU`9&iGRD*6J?_v507t!(S}NUi)XVIZ_gzS}z%Pm!1vEk<?46M47o
uZD1ul$4-
*1{^{*}|La=+`(33vt}r46)`1+fh%O=Jd^^$7ejp7YPp>NYlW!o>4^BeXI#aL^GIn+6o1OfW>2;3_Rr9*$x;YuHRheB_-
4KBEnb#D?nFpV~(t3dt6jMj^HFTuL8(huD6eiQfRMrMFnry*PCM^vnR1x{UAcN-
9hU4x^*0#I86<QH0YS<Ro_KohPb0XQ_<!vZXo8a&>Ay&g#=C>kgtG48Dl5mBHKRxDch?+*7<z;dg!noKZT^a*Tt9mNLkM<{lE8^J
<&S$rk``C)C~>5zVy*2<h&0PWJHvk$`y$l@~ML|06fuEq18DPRn_dw4luyGb{J_CZ;ZF`1M4b(+eUOQ_nKAR0s99;Df6h%1l5J|M
f=ULQknCMVXqE&ZZg{a;#Z!=ftBP0I692r~b#;tF&h@v%LGra?8;Q*e?7WhL!R5{-+vKIE6@yQ{IPz+7E&-
dZlpaG1Q+HmW&J)riG5?A8X{5kGVtrabO{_=D*7`<&AJIwoAC)FT>(HAT&UQ&JSYbuI_8o)1Uthaux77o?9BDu$723#jxT|QXI1$
gij}^hbFIaHP}h+N)DYAGrZ9i2QLOQNizC$kX4mLgdXM-
S!jL3>*wOZ;htLx>m{UPXpC$0whj%Ds5qYgG6pnYL&TbB!LRQ100)^myGFtDdj5vDr${gz`oc1D<K~6<94MwI)w<J*9)cJI<f_lA
<KqTImdstg?Jb3a;1(b|-rhKg4&KQXsPaP{Zr*<i4$PN56Yf`LAQG6xt&!+`Ntka>tQJ8%NpJ{-
w(=PU3l{TIBMF`_BZM#o)0$nZf%tO3XDGHfqyJsQ@}Ri)@T<~rM%|&YJn~d6rC5fqn<3Ok2JhO9y2IJkRC0@*Is}F$eE-AyK02`#
nuV)E9F>K||H>&y-
Nuyx*rl6GxgD?fR(Jxv>bj4xh|40nSY~ir5DUa+4QPq!6pCbz(|Hi442gqZ@)4EW>@Pp9B%JCDbU{Jz(^=%V_cC1-
X@zrZpDLFXF>S>%DCheM4ZO%$r!d(x%@>wATdYunBVbH&CvJo<CY(U9-
y@@HXL$`c^fh2x3<YCK3sgr^Xj^(b7~c=BIsBsslx1mb-@)pFEhOXFFy2z}7aP2!GU&r?CM`JoCev*ff0*qD`LlVqMleoXN-
~f2FNJ;t5*T~#QcWwt7sWfTojQOepD-4uZPFWy6^g^EgKiNkW!5Cln3aXnx7$cL+U#IPSn-yTxf7i~heQu1ATS%rsC~iwtFm(IPQ
~V&Os{<`O1_tNKj<SXa_DL?x)}!?RW9=98K4Vu9|KkLwaUcnz?a|^R=Ho%s!k8y0vPIdBnXdzU+LZwKzi$Lkd-
W!+O}yWwcTdMJ7=p{J>6CqUUM7hqSAi+tiB(_v36~{r(=g3MXL@1&vK3#21&&5j1ouejterHIc;p(Wts+Z(NH%tH6dNN9DaCaab|
S^q?#H;n@d>{!0D5zGMtMt2K?v4C*rrG##`Apa1~tt_E1Yia}`vn-)n7|A10D0vH$b=qMM?y{G<QgJR9+E78G_ip!FyL-Ovw|N3=
$b7G+kzPE?MzZD!d<YuqWgi$=rx0CVyjstW<L6Z&gjrelQ2EpI$P%-
=<z;1FY{uV_5P_o<0szxArJJNOIz7a^`jlhmog>iWQQIrzBiak38$UE7wLZ_L6JV&PY7cTh3d`sLOoPs)jl&<r`Zj96zRSfd*45Y
yJFB-JOJZ2+#=07b;8SQ#=?IlfY0GjHLGd=(L1)5Cdr??q+7`PT5ntV$e>8lIml!_0Wy(i|7`aNP(-Srhg*h9270J^|-
^o$n~H5+mt=t$$!NN-f3c<@_*hPnp5lR~VHd^W|b#T^v(#C`mUft$yRX$0Gem8-
(|*X2!12PW_|AR&L`##P%~hjZ3r97(Y@_vIgHOgF=B)r16@I&>0c$$fg<PbQX27H<PxKHKk>>w;u!yvft#+PP=sei))K_`B)0aki
fRBwViGV!cD6zkl^{UacBnYy^d#?BPAsf`*p7$U0;kIP6?ndUq}BXW<m*`82rea%FAtcqbo-
AVMPA_H-U|_44Taxd}=o~lXjZ+{@m5?bUb))C~$b#zvSYnB%Wa7_S-^ml|o;%$+7ER2@`+gw>~%Ex-
fzDK$CPJo{Z6@BebV;4c!Mjq%7yh7=_=by)wJC7kU^nhOg$sB%xTZDi)#Z6QT9?`X_g97K^L3AB0@5&;4<C6B(&Tfzm0@q@VaOL-
AslTFn+-p{>Bx?Il1}4JvZ-vpqT!zdHZ_Hoemmp#Td21C}vqWA5Bs2qfsrGI3G-
kus4?l5?29=e!)Z3+gTgStMbrW3VxY54}zE>Izn3K>(uC^EZ1RH1^;gl|nI-
=<<h&_Au**O9%WM*v?@YSB?uN7P2Y205AXwkr6EAu4o=%6JQhdrDoc~a7cn1N@4ZHnQNq+(i;mGE!#(<U0qs6d-
Md=s@tkh^F(fdf=<-SJf0V%R_l;FBzWswZ*Y_S$l|y;Uoms}2sf5}-
}Ql!6!AFg8VDTF;cpTIQF%}3#zaEE7$Vz9j~(Fk*tD^tAEuT~VUB=be3)gFf`#hkCTsOlPp#-c08-__Jd0Vv-
<e7uk|J04G(p&ctNs2FbC3<WsOM30yfYnT$5c<4K}5m#o+CG3^z%#=B<{69D<c1>`{{i=4pq^+<^7yT+r9kc*GLy%U<}GxIBJu35
UgF95*;6D7U*?0FwB7;ab`QtmW#v;RViG|y~i%|5e_3H`aqG}EE#byJX&7=DmO=`g84|Q1#}xhqCR*2d*A?GY4Re3^IcUivG}&G8
%6gr8$UdXl*K*~w~;S46>pXkU?9xisEc%9z@`UV*_H8zj30TcIT+wEu}u;DW>M>&1z)t8dR@_!XN|wS(x{Szu5%3w!szziAIA%mb
iIlA(j(0Rm+u-
ZEpJFKDV})DDO!+8vy11HBJoKCZ*k!D<#Crj$FirYSP8uyn3sRii@yyL0DhZL%;_Vde<nwQT8K<=Q9t^x9o@D=P&+B6)ghRO40-
%p#NFc9%VfG^Jj3t`Vam(PIa5wx>3*F3C|U%#j*}b3UkQo6+r<Eu-
k3l0#);7OrHhvY`95)98`h(XGsatqI^djxujFZ5Uef*&LJA?Ff@p&>q6w{i&2oyw73^AiCx3TKdAZB95o*zCUYx(K$011}d^JS%z
bxF7qOIi8&HO1O+9$sw%bQnp?&^|O5MRh_s>I4(+jNC*lADx|0{-t!n>;@0WQ5o6iZ(AH`~A_dDz0q<);7w7-
D=Mp(1Vlr$SYDSkUh+el%R6uOJ8E3G1olLNNc{sQZ?uG5o-
XUC2zIS0R{N?JYy;!Z!EmT>Qa>}7pd%G10GkA7JKJiR)_Ye+7)=<T_oF0GL6Y4=H~uGp)*W6{eVgUoK8ENRcXZ3AU1;+n-
E7=oBy>+=M0%=n!wo>&d_q+wcRZqlqyaE)O?OUga|P+&G!N)L}tes4x}^cm$KB&-
dP&aL{87E)=XQ;pRC<Oa=etaKdfq~E=ydBh1!3is{`J8eRx}7k$n-M$VY@=rodbsGi-<cm@j-
=|99i;pi_s2jCI>#zkgPbGkX1j$v#7@M~C3#8l}Z~E|0LqzhjNDk#){0h>RS~ko4lXf-pOfaAn0q9?Cjbs*Ya$j|5bBaS}0*w539
wZH;q+kjovQ)9Vbr>Caw(@Kx7UtI%g-
4)XhFd?~*=uE{R48I#BDy7qn38I0WKKLJOv1n*%7F%H+fWux%q_LheOXh6ZfEie4XSuT_XVVNw;G+1>#AOVc^%=3u=qv=-
%j%YbfDSu#Ht7x7Fv(3U}N2WG?OxNl~^RB1q_UhnWgwM+%Z~`W@{}kMl=?*Z~j7b3NA%qqT$aD13JX`}rc_B^PW88N{ZcpkQ6pGn
;56!6)gRQ-rIJ@#8(~O+tns(}odqR~0A6=gg<qt%Qk5V|zax;GYj9+t7<s*Bw)O5@}DmgD9D?;$B3rKyiYSAHsf~d+CHy^wt&XGs
xo+*-T#g9T&44X)>fer@g){hP=XKIoKSRmPh-
{cFH_)n~5H8V>x=L44tuYv11vsc7*ed6!@a0er$p!CqMSJ9)accwSzvqzunU)K<0vJL{d`PTCB5FI5jS6x?py^C1lODO!+=^rSb0
s&Kf_(hp;+vtU;3P+<><-
GJ4^mRSacW_?hfAx^j$Kc*A1WmTge+8@*jmv!VA2Zjhyc8gm6n!o~>4k|iWSPM84Hn86FS?ldSX0*dP8RYQ|1t?B{uhtepL(mERE
=R0{`-&Dj{QE601{>qm)wGphJ64UjvQmDEEBBZSQ$2+6uG|G!BFV{4<h|n1gVexo_^Ef$JVu?#`(%g+f@Jwq&{-
lJ5na!73;!G{@Uv(nuR;iTrguGB_S9eHc54}%|kY53^0rhso650S7-Hx>-
AP=FRKVgr%?~lP4bo>GwtZrxvPR~Llxg?aueHUn56iP>g-
5_%16;nHp|y2Cns2Oech=xgqY}CdFu|?4svC0*sMRnO{yBX`JeGksGy5B7b(v7dE)wpo7PmmeF6M@KaQ;_v>1SHf;4xtm-eO^(@B
lJ1Np=C1<t>oNX;9PpY7a6Ne-
^DIScTboT|(1bym&Y(M*v7lpU4>93{5$Ly$+#dL5an&X2NvW9MWWGePE{N#C#hxFiKxx233KkWJ5m<~?ZJ$b+)tx%phr_<lYr5u9
%cO6VLhBI1+$UWd@soC34=FR0IlFy{S>4PB~!_*If)O0ga#%!0pCt<#Q7c5ln>SVRvH?@upW6$)4+H7-P8t&d}-
OtvNOJ{$Wrwd1K?u@moA4HnzTk|MfxK>a%d3wzm+^tyZIZq`QRyFga5^)=M+AeIi%^ld=0pUEdxUHM3bAglSL8M~v7>)f*YFJH5w
!kicR48RYYW^e)^&5t_?+Zu7g+-
B+d2g5mTgV>2v)vo~6h6Q)5<gk5|sBmX6CTR+9Fxc`;EqCbMz8w+S8Iv8+NGPGs8^tLae@Dr(UXUV{FPxHb@#<;?awjcMnjWQnjG
jI_Vz`Qz!2~IWxICAb=fAVlD+gxJ(b~hgLXob#@F*-
n9ZPGlqg;so;0d&D=H%z3YV(fuVtxz<H{}Ml>o`gtz*s=tBnRNrg?bTFiFDF{@nB&s-8s38OiaMun>L~pUd}(&Tidui-oYjM225f
7hz1lrKApP+?2v%ZCF6_Id<*1!RP&tSkjhrYv{Vw>>l_h6-
Q_UB;}&}>TOlzFCMOmM!D{kk+p8G{Y0|^PXK2q^&6Kx@`=uchhGVC24#ag19LU}a7^3M+<(~KqXLYE`!ua2L)PL*(HdZtdq<NQq2
Hda$3}3(<WZ_?T=^v{U<a%7BQr-xH2rcY*4&Hu(#~?)g>MVm?mEXIxls%1nzTIcyxNi=3Wk7WAhTqnVwMImW8ZTcx%iuEtFb7HEa
qj4^5l$`I0oxIyUu*HJCHO^BKp9;4Jt63(<)}*7rkf=_+^$8613nniwMY5znkX;;I;iZBmV1n&RuOxH>KMX8WU*Jxosnfh6>Y%Q_
+rL`-
<0XTx~N4jrAk77nv`LuZ%cU4AUiG)Nv_LKG2#5a_iJyK)%MbP3m8rc#n@&n=d~Qe;}Sh|GilNsseTSNF0zdh6Rz`v$I&Ri&%ylw>
Qi6vbWTVsB5Z|AQxSSAauPO)CqqOglTvc<S%~Lit~R|2EH4{;$6SK4I8sn@!325~9DmaPwPSOkOWo*;l>Goh@jOLxH*C;{n5`{+P
lEsCvKA!qjkCT->ts-QuKC$Pw*PCjw;T;H;TEu0jB1$-
nqa1lc71s$OHO&CBK_S8M{g0)!cokcvw*hEOTgsW5a$Gm`S?D&UMQ51zX5ys^-1T-LL<%nVRvbV>2q;EMtK!)KB&v-)i&g%-
A`<Q-oA5dnjc14ou1^GKv}iv%HPE|!;vYl52I>g(9$P?xqWaI?Qr3p(oL?IUK#C4UjHu5c>WkSm2O5dW-
_j^O-jCl2p#QQz1a4@(dVK;K}p?)1d;v%hasznkr-Toe|7)l$M2*>U^5tV6V!zga-+-
JK;0bA9Rs5?DLWa$IuMYq(<l<@cO+*KO~chkc2!E0eThF`)9(wX9}I&G+TV=HZ?^V0@o_r#w419?0yA2Mh8It*u&1Ziqo|M@81)1
V-
CLAyQU(PvnzuFcz|Tw&<L4}NEmOB9L7Eb@0LE*0pn`Y*vAjZ_$nIngM<8rS$~i38?Fe<qY55M%Bn_{{5dZ!mVn{fG{!m)HyMuiw=
nR(sL;gd|Jy4W~RHea3>CKIf!hUuUZ1Gq{Bc(-Z{v**@*|~R8%7qZw3Sbs0nlw#v7aqY+l7J-
=(ysm>nb;#pGJpQGZLZpl`6Sz&sNGH{C<|Jcu1x#HgcnJsL+u=m$-
{h2K62*<Rfv3OJ?RW9=GQrj2KUITT&~<zdu@uaV$FH`mFy3x0eng%q=^4|A6IHa(>?pblYXA%&@}iKq>V}iVXEH#rGl^}F{S~TvB
$Zx>Z|1*`IWTnxw~ESzbW39K2|_B_6hK*R35c!;u_+>g-I|1XF!-+B;_n_Le9%RC%xpO5--12%>_wn6cRjm`1bH!OlXlSH<L2hhW
9!>244E+wRNJ)eL7KK#qI1tDbvja+>>$a{m#uQBBWf)#YZ^j*H1H|_q~F7fWRjU%X|Dh@P+xO#+r)Vy?)ZTI#jC_=j~DEjxA8M)p
ho>pJy3_n3iM@wd%aBv7<x`=|~*7u|hdDiDdV*rM+H^PZhpSLS?8#=#ci@q!sWz{f%$c9PfDKU5U@sH1HTWj^R#A5qu&$kt9rpFC
$2MnX4syp%G#d38Mf|C?uD=Kz@3uQq2fQzk^1|^JVhsE&%*ySXm#!vZ7Csj-LKL{HROffCm*JJi)@(smi?=**-e=u#R`0V`6>h-
Hi@hawcILwBU_o{@aG+pY765mH}ti#m2wYV=!G1l7sX98<o+_o9_ME({0B!*b{B~<>ZrVP5A)ObDa^r#To32N;Hr{7f<mkZpDZo<
#HUjmdP4e3sPE`Uz!GLK1~({eR$-UdN7={Mb&-
Hw#QOw#x|va8vuz5UR7UE+oiY@d{w&yXEH17W<GQX3Q(r$6rmoK8v2WEjJR40U;JqnrbUk+fq%OWO}&-
ZCB6!TwrRlKcGD`hL)$4Njqpn0FbArMYe4b$$U+|&O}-
fsc3n_<mTFEuAe_Fmsyk%b|8_g1$fZ?{AE&t0J%{xnj!msJZNPE+EXS#m(OSCT;c@eb7;w%Rxi9GdA9dhQ(#7{B9mfa^G-
Hj8Sc?FoFqMwFv8QHWf0RqOw&o6nS_r}JPwYXC4sWK;bU^kmw2ZM|JYuy}pUE`Tzx<-i$%e<V5BuABQtUS5$TgNN+|v}o-
o3b{Y)g;M%J{OqDO`zU@u{{+&nK-^M$xRNHaw3anV^|Rw|Ko2M%_=p`Jpn_T9DeR{l&fb2fT8OMDr`kQjY2sX)A8-
(13&#egK+v)+uT<W0S*|g4!2Hu#+SVqqnH;V~~cFUCz<w8;L>-
m@I622K4=HNtkj?rv16Vf}l{p7(}J;y1q5d$Pj|3Ek!=OK1U?#U2TOR)N#o6hI#(_*wARRx-
@{;?Vc7;{d`^>|Deoy4rzDd7V}93?7~4#w>T}&GZPn<ypcJoxCoi;VEicu_i*a?--2WiO+S+}e$1zpWdEV)q0BDH#M%AsdP2FEB(
b(9TQ0L7N_r-7K{awm9_==dc5C78wxZ!aR*|CVUrRAuE40%h&z;NT-
*eSEZSNldKkgs{1?$U$Ot~9H{4l;GEP)mpK;7w7uq(QO$($Xv0e!wS04h~5IOzE*oQSx;gemx3y*>z37?{bY0qZb2^T>lmEtd)O{
7p}N*ATuWdbP#TF^)y+lSB5Kz?lGzKvb|DBTnDN#A?W%6nz7qn(0q1Wn^1|fExp#t)@2p*;ef2-5(HvgVSbt-xPp0;|W|!*?qQdo
~xCVI%TNY>&Y}VQFQ$M;CioR#dPEI?V6UrUtVslOv0P>)dJtxCgG}yq0uD4ZGOJ`rDbn#;9Y!>#WLjnBdKV;A7i@yfQwb&PBhRkX
7nM;gN16wE*E<NaLG8AN&{l-
iE>Yu&mNh35Ak2>cRA^E^}qcN<y07bP6;sd!1aH_Ue}D~%YV;aS8@mw)AyZ2u<39#bmL+z3!}`mZ{)k|v+SBiGTz|VI0RmSYpLia
XsU54v7otZl;7^Z?%BEG3=i7ZD?kPCyd2B_lfr%p-
csyWvcvbsmpYJ$dr0yEuKUg{EC&KV0K9cGv6F>%2^2(oJGd|Dw{ehozZFA%A||9~6qAB!*_1AD+Thd|CKoRIi;{;#?uTH+6O;kqX
0LCbfIQldYg>O`x<nS#`IfxVI60^?7T7o2Tk@dPmh>=8<d@Oxa5E68A@7vGs>-
rNV&hU|WZ@OitQ=lm*%T^y%IsuYZrWFmU%J6*$8V*HiJl2Qnx{4Vle(P?49|P_&%vudg0Ez!MfWx3$|9|Ivr_HJmM{>ysuRXzW(T
7ugg~8fDYiq+k^wt6*Z-nPa`|^tqNOD#r0prMPE_Paqo#<Ygh@+zrt*m{^wP-uq?e3bF_BtXCK;^_q`$697E@D^?0=&3@D{IuG02
#5W7?cejfonPc6|Xt*=;?^K^rr6S*pO9mf;V!No#3o_z0UY+w;A;5pR7hC_betN|A>HV^E05-
Hz|scV6Mb=oPeZIykt&+K^ixs7YPVjY(zhodFk5qz`J11k&ws<FIbIK&s&N7Equ1HpHN&Et$+O3a25dc#f&bM&?snH?~!{*tz+QR
*}h}w$J=)KD+lw>3@!y!}_41PRe#BK`@a1Ltr_`q{QE{DrCoVx(~oLO~2@Gh{L094OP&95}Z_*Mi(}Ms@QLJQ;l2a2I$O?r2A~1R
+cB9<jKJ_nnY-TKnNv<uGxzPkYY?I_Ew}VBAnZo`}xwEV>kM#b>pz5v|F`b4~fR|kUEiK`zDKgDxY$JJnP<9p^kbQ$p~NVB6|<V=
9icZwy%X#L4m78V1w8)dUa*>ao<A(N}gD`In+clDEMhv(qoAS*fg9_5qt`?p5@5O26b0Z>FEm5-
GV&_U6QHypLkiDSMaafI2{uKV6d=uOXzz=t(#fqrWudAony?R`SM>^AI%h(;T@gr>cHjIA5WdXf3W++EQP^1IV8Cj4Z0Ck06!F=I
pc9*GfSd25Op56qOg*Ryq};ml$rt#a!CJqby00XZvp$na+9&A(cCB6XSlt)*VUdXyD!z1FH!XEcJbAImXD(~GoM2+{L-
5q@YdB9SSx=#0QWagGVU%Q>rn27474c=I@M+a_b{mi|3Gres){YJ=X`o<UY>z?Ca+`^0fcY+8v&H!xN>@XRt{Nv9Q>ZD2-
$vW{eVXByj$7))~5gc#l18M`dLtwpQ3TTtdfK1t2eFl-
c<d;Z7vJj<l@AUt*op;C8A>=bb&E7rgU?Ic4C|`bU%ByyLu^*O!>?qt?GQ}xLxSB#jOl%qefA7B_;-
)7|dt;U0V4w=kWHWs3pl<Gd?PoO0@E<6se<o2g{|>u0MPw7Q3Ks>i|tyZ&g<TS+Zp^Q7<ETj=4<a6AZrEGcSK2Z^@i(tBu@cPc`5
uDKCUJwecM%pEN}s&Z9^@>%je}BMhZ0yM23%v6zk%Y{MS`!``QtTOFdtbhv1#ukwS>7X$61)cr!uM#(5q-
QX4<RzM<Z6$Okf8#oUWAM0DcDH`+doECjb4a@?1-tPwG{KuaNmaj$QYSqSj0t{aFvap_q_3EIoH=Qk+0w%6fwD&kycjN-lftkLLo
PDig)o6MaO=BZ=pen_#7Kdj_j^$Vbhm4E66HlJ4NY@V;+B_Wn!9HETD$fdNu<GNgNLy$e)T2%V6S9?H(7D3=E0cU?DH08+4&k$J_
EDS=p~CB25X@WR;ney^^3RbQKF&;$;Mu`=S(9&k-
b9=Yb}a&lP+4)LwM0E|>a1zU&j?G5*?SR(j0asf*S$OPp$3Ct44`v6K*Q~P5Yjt)fc~Q7dcJgTjCLLSUq-xK2>hzVYml7!j@s3za
zXIOchrmXYN^+kJRmjPbQw0Xc_}90ig<*n7*h2#A8RVEf4))WgSp<OP)qB(U^ZMJB0*L|m=|+ZwJI8swQ1%IzX+^UCQv3VleEEUY
d_K}E=w!<$g~lG)SRbFc-
b=LN}kno!IfT#dV&bm+C@=g16QAhy{xc={3u+`o&@q(@Z@#Nl1x&O>rb|85)3!<bOzvNFNZi*0CQ(n{E0Y6uXt9cu-
5xMnMasA4&zCvC_w3YmqGM>!91b;l&@XaReo*re`w3{O~tV_?RSPkZnnrS)M3)8DG(jR6dVse6!L%6aIvT=Q!#1PNBhyy3%N0;`)
7r*))<&;EH9MROlPhm%76AwfafoR6yc;FwidNV?YF=(H<0~f50OKg@^E`d^4aO9%rC~r>s2!8fPRRA<A#6;7(YX3tSi;V<)IaZwo
1gAQ$3-
@odrqH*nQa|xU5*^qKdxs*U0R3x=0y%l?Ro=sqx2UJaY2|dKFp`q+axZjHmM_L}G!tcyqDcEbD$i%$I+A7;R{;+v}Uu2Y0UWMm7x
dKj8iqEfi9+TW__>anYeq1$QM?S_T5ol}*phiozJ!or7?^wOekhP>vq1q^`pL+U5{YNh|Tt{&S<+InQ5Q<}qKp%oD1-
D3iA_@2BdOO;$}7V<qQaS7>ysjJbDL7@B*^eW$G!53e+Gtc~0UhGkxOdz4%X11Qy*;6U!n&Qk}4a@yW)@<v#HK9_h{GKNh6;0sD~
oX!qDK-83D)ii3pKAW^NPFG*{aU=%76}e;I6U;K^yY!tW?K5Ht7%vyUG{zVf9ktLDJIwBbUoeMGKuP-
u1uglzv(%eFlVnW;<>^d#=nY9zxP?T!#5ctAcE>kEwZ{?$S>hVyI?HjyJJic!TH1Xr9GKcD*}~CRm+`=0@YcAj<xuD?Z()I|VZ>-
yi}kn?tbXFs&x$i&0<8P~FFc|A12aB@($^f)I30sD*r2a&H-cK!m|9%F#?5xFDY*F}bWE-
3@})BuEEk0QUJ$2_fn%;`t=w|_dNC9R7Xui^Iw*zn1{Y=$5nf~BrYq$N)cQZ6xeUe&RiFil>+{%pc%O~9FSfC8aV~BZaCn$AyjF>
kVUoK90<0m6#GMDUa&Z=LEiAE4iQUr<ZP*9jKsYlsJtMCT7$bAMG*c;v%)|+YhI}<BylhPy01v7S)9&}5|LeMY{j1P}oVn!L1ib3
|A_Z+*C7{bWQL=H$mNEs_lToE9{krP(zR6&t>uMq?)_o~1$QtPfG68{o?Q_Wm#rxO%-
6OSFd=wdcD1XPFqQcoqU(e5Hn?SnPp#gMp|1}arGOYSHkRTVNzO+<y4d|fOsJp<bJ3RB<LKf3j_G-pys-qtH%V8*cI}-
OwI=b;_9NkNKPSt<C-
Mhbc)HGDWyXnf(ke!(1y;?c`)tqWRiSa%Vc^M=;O&J{&M_zuQwp;{w1v~IWx!eT8NYb$XVsjiYOMPu3)qv%CCqIqMPM}sCTh$h#=
PJB*5i8^K=4OgWl0wbfjv)zrH^Q7wGTXzRITnAnUm~yptJ@N!An!*ZmMeQ_r`E1zPO>wIiRj0sRX^Ksx5=uJW@dx5YWklhls`>pS
r;sgd#n@`4(7NI9z$d&Ont{zm_JjfO=-1INfoh|E2xefaB*53z$lbW6+@-7hV>0vWP?Kzi+G!ukCF6|cC7?s-
D_+gv?yLCt?vzi8^}kF+Nm{2*+*N`o0KM-oSH<>xH;|mcNgz=8vfpx)*wA#Iqh;J!WPhR>rS{v^Y7g=T@%&Axi5F>*{G!pW}Gf|u
}ULc`1H(#!1cOQj$c}@e<zOqLc<swn@>$=f%sUs0}{KOHB3Bj#}2VJ7U;~dg`{_^KgeejEmAc*$%rg@s`0(qPUU7=0H>l(<UPh=c
oB(`(cKqmdUJ?_7#9`~;~Df@`=uO$2tM;NgoR^}B-^E-
S3B4HZYS_3m&}c|0(neYQq+#tl_tv30EaoGQ&xoEZYK$Vd2>_2VBA+<aGvsa7pm2r3e4beu_5y7=(?PaI=ht(87d+XiPlT5dTU>S
SH(l}-
1EbQ8bTzyge%rS{@jJ+$bL{Y%1F^6AmRJ)ZZiCTP|;~l<_(J40Zl5wr1a^BF@L(7LiBvm$wB|IZj?ZcFA_B6+=X2V`DkN$i-mu-S
v@h8RUeKT=Na(b{ienv(|(`3>ijhqGc6s=j095dx&d%CtD}}22Sb<ANS4>~@_?voQRGrduXkCL1(u+#!kMioyA?LYPLXGJPeSiKn
F}mg8NIS2IM4Q8Lv{6-5*KK1?Uz3acp1kWSgqOh`;DT`^Nwg%q^h@rf-fcTOxi6)-
51x3@bQuF*ilI7>3w0*bJ1eUHmQ|;EPNIz$WY1Nz~lrFT@w&romh-
I$YVS}V*^x}>3l7OK<U*G9JFj6>AYp5bODNuwBJxSn)1ztfH%l}i6ocaQ~78L^vkr?+5|8a;uXv0OKel2|NUWgBxIWV-py|1#hW$
R%XSJe&p#6KL^q8APpU+fW^GfK!DPRBK89<tXtLM1X=?2>M992P5n7=Er>5sIWXQm0kQa)>>t4OR+whz1t1Xb?28c|dy3|;@J?^T
t5UGXqc|Yj>xj-
e5j{OjSnO&>C`%Mq>9^RV&O*y`M^pn3x2CijN^_ZJ8=FUs;PoZRaEC{!kOU;bw7fQuEljx9IZ>!C^_Dr@*ugXao0z`p?R!K8iipu
-8En5@O9F(Kor)+6_p#2&mGva9q_4qzp->#qk;K-{XNfH+lHb(Cme=bqyP-
5MQ51F;9arB*9L|&hqdPl%Lsu2zSrGyxJX`v+8Ra132dbLyGrIsaTP1SWN{I~M;Nj-J@b-
mfJLzHmJMaRVt1vh5t6)^WWC4?T0M5&v_8MgCc^5WeAay$yQYMJiwB&;H1DeLE=2~lR*8H3!F@wk4Y%-4Ug-Pp(^LcBevA3F>s3y
%!?A~T5oZ(XzWC&-JORGL`pDX4kw+v#Gn^LG9=F0#>43y7^)0&$^cQ@Mq#fB$F(n@#&GGxW}GVjlgSQ4jKi-
;c}VVpn}~K~|+|eApZS!CF2?z2koMWWZpW`W5%KeJbg%`47H>Q|u-
XqL1S7$OmP7_@j7&t@KK<#r}C^2K@$DlErBb4MdFS77kpW&-
q2e;geB%W+Q&e^6+bH*8$L4FM@fT0*AO$B|*<|E~Zc~7qroWwY|>y5O&<?;*BM*={pKI3CRZ&C3?&o?ou*xcnLCaOw>o>Klg8nUj
g&_hH8}8TZ^#&7=+~%oFuPfa~GnVd~DwxREJGXOgqXH2}JbLe0HIQIshGC5rMgS)4ae;<O~t351+5aXQ#|mjIKYPvuxENu!(=ETQ
~dPBdMi6lr7sEtqdJ|-<Rx623)|Wguwm;yH1T{dibJ26(WIFFnt$s3>>mX{*qA~UQ%Wa^a~F(d&05JZkuAIO-HH#hIuaNIj@@vpp
@n&+j~C)VEh`3lZwXIOZL9mai5M%B~Fu2%wex40xTjZ3D`=k2S@y6vnpElAViPU2@k2;4Q$wN8hseG1RE%dR-
6jYMbm^AO&{^DGFgP`20e&obshJ>Qc5qGUxbE`(-
izNy}+JmQLvlT)Xc7|<%!^Byj*pOTCGQmWt>n;g(FE8h7wwn5_S<s)Dl#se8eKuKTj?8LXfJ%N<rj%i__!0KdO)h5ptd@XwniDNC
3-X*@M-
9G8&N{JuN{8w;tIz%DJgI#W|^<c}UHpLDAF+#4bfz()1KJncC93^&2~QYN1@fWCxG9_RztJ$pBi?m3zZO$HqX)W0O+`r5(-
9DPcD|g7jll30^KMQt9Q}D=3LN@q^=0KzMxPkTk>B#}}6D)QXIn6BXx&^qp_nHDIU#qN=2iwoaSC1JAMgD&~^3@qp>-wIXF-
bL<K=bu$dMNjk2!yY0E}2J%z!7d)vt0J8giug=+ClN+;%{ivVO$)QDV33jh%@(y<`X<lz-
mW<bHz~D4SuaQDLolfqGecZFdqljp(ec-$mTceMu+q-FbpTF3f(8S>@CdX2+q(SmypV#zXk$=gO+ZMjiP^IyLS-MC92AW+y7<ojj
<N6zHm+KXyfNv7BOvrfu%FZDiK-
=%=MI4Bu?p8G6ikhr#7BrdlcYMcT1S%*mChlD>^X`ASpF=fwwkp>B@;(Ntl>nEGO9xl`6R!wpH0f^h?Db)l&U~gqTyz$^kVmW;*8
uvr(oh$hk|00dvhmQ;+6ylY_7(x|V$_eyY)ks8ldGw|<Fs+W_c<%?RRL|(p+c1}Noj-C-d_n;w6ehL9e^Y%DXxh?=IAJ&+AKEA|B
p!`h#`l@NmKpUXV;4{BzUOh<61$ii_4mC1x8?kYr=4-
9ZBX2s+gNWC%kA8O@!yH&P|+nI0MD4Wo!R^M`G`Sts;?idlj?duSOpCI@$d@NAxjfUZZ$3x)FRaMk|Hh<xG!cE~bdA3XwTJdxUGM
I?b2+-
+~RUVi}Khz5kiA5Qv)JM#QO)#a|>n3~@e;yD#6f@r=7N#5Jcl_YUO@UxDx^h~`SnU$=%l(wuLD0B)8=KVMCCl^1GF&QiV?;j*Z#2
@^T=*1jlcT>edeF;M`CSEsd-?03k@Vkf_|$?Q#K2-#@aP?YsY{yVFM2fB+u<Ihtu-O9A~Yp5o|NiQ^hlMbE==hxbUMZ&q(de`t-
Ge%{UIVmEPTQ`^-
DyYTC=c7_B+P~rv_YvS9NoDj4S60^%axxbOkBl605QztMy(7@rw{!Jl@Zl9iSlWXG$`#^B1qm3Wu>kGT{zgrBC=bU^@YvQ+H42yZ
JI^;8V;pn72l2!WArE=y50L|GG$$zT#q85Fl(308Yr5iN2#CH4%TP2>Wv2Y;<C@}B7>yqAZQQ}X%n7A-
Bj5v%wQW6Pcp^A|Ua(TBj>==y3gEQjw$+1K02s|<S$5<nhd4{X;ql~n*rCZoh?qtAEm?f#Z?bRcp~7z_Vm6py%#w&aCJ;8CVGAgU
E6f2gLQ@!G63M?Anm2;KOURbA!5l6>%<>bWflPRxS2<HC5HyKp4)a+(9OhKoJ=qIQ;}8`)W2)D99`8KCjV1$C;Y&!+Ehl$n-
t*ONd7OLUGL8|kl%fE#=JzbEq8rcE+Xo4qDk-QVO}oIE$-tyRC8HF}jYBM2q-
(`wYxHoW0|zarmR{|T3B%Fp$_vwl;&mT7$SEXdtw%`^Ac!R4z{uieggujB$wc`oi&ok3`~cIq{>BWa@uy0dm@jPo`r+_!y(w-
z4iG8nDmlUm52Xx&YS$A%(5s|?T<Wmt-jtM5`N(*@U^ogn$<6%i_+Z@M15qOhp15LW|5}%x@fF&KM&-26Gdt@A_B1}-
&eX|WKtA~1!;@mJsjAmEZvPB|ku(GR3V!hrM!MOc%e}G87BINf@o31d-
Zp11!J3Eov{D{2Y%B5WJ|)*6)I7R^RdI+O;;mgYD$vrMk>=PkBhoCfxb!C*1equ<e@}O)fb__DLu5SYXLw5iGYK|;Dpe>`UjQu~2
@SP@J{7ttsL(*eG8a~sXWwc(cFq{q3UFSSNcrzF@C_cdI*%_kTu|nKmR}p`nOj-
N(@tZ|PV}01V>1YHbxz2^U9>8P%KiZ&Ea31z!w6!AcAr-;?QO906Xc~p#1uXCRR|zkk-WlBX~Cc!0Uddq<Rz<&R(`V-
=9m~fM1}ke?-j>hl7Wntg^N*t>S1-oss#nV&l^-
oZwx#Kt+998QF%xON1FUd1L=V=;g{X(Y1JR_!&3{6GNlZ%E?dKU7yqpbeiC`U-
C$bm_EVb&^;U!iU0C_m0x6TyJpz78ZtxGkX*uR2u4#m+71J;J;Z?W0c^XT9-
w8KaRyD4jj|PGQj$<+Y?~_o@nEMsv^tCxb4^Y#N_PpK-
B7zyeTJP5&mz{cZ*DPNKHsq9$%D)k9l2s20vWhLDGe}cV$<gCH<s;$Cr#56FQYn=Ra;GTI?v{EP8-
M9~NE$sZJ3=Vi5|+v+q;VK=lM>eoasaqFvuhL5(!9R7E~?aj);}zW)LLXX*$8U=B50&{SPS+L6}t79F<7HUs8UB<F|0vm5=!>%e9
`^F*zn=W31P+yNRf`TVHRW+C-
l{W|FyWQQKGcqWhTc{LpsLp(zvhB%w)|yE^luG(d<|JK?TkTg7^2Uk7aAwF(TkhfLZ3aAzPbTJERUX=nyh4id{C5w>_y&xvHVf|2
47D(Q;AM-e+ye=~xMejlZkHL1F{KmbUPJaP#9}E?f%d$=h+HN0oJ?&^m(1t9eTfAvb|CSefUx@dq91n<l&1PiBGr-AjIop@!=-
@Ge#r_T7xT-A!wlv^r%rC$j@#?X5Bp2)tO-
0F|;gA$mCE=pXf)zwDrtXmaD&MhsVJcve#^l@DA%GzUyj*P&_ZN8^rl$(&8};T1hF3f+=1QCP*8DB%M`bJGl8BAZh(Y2JS8c&1?&
z`g&PLA?Bz<?$Ic<X5Sof_TDRfm{1cv1>$&NH;7=hjJDUp*TuYA0f>|pD0&`-dY3QFDh9tJ%I$Dx}&)1zba#Ez~tq&ICWx>%v-
W=HZ8MVMD(x`!LnZFfIGnJ)FPmYc)|m;yOxzu@b^El;@eZCzmTqO=D=i%H6zjxX0u|f9L5tf6b2w8+U8J0p>SuZNO<MDXWmvrKsw
)vm|K7f87Y3%q!<A~Egz+uOonWaw<%y{cb7EiVuzYmOJJ$jvf?xz*gkNR25_cec(s@9NcFqJSAJc>0Q*?E%=;VCNut2FarDbb+|G
^!tvnTS!!YG^9K~pi3u9W@%SO^Cmdbq@MT!5rHv-ECJlAb9wM&$OdsVOUJ{YgzsYON{OO8aWv;s@ejtiydf*7GoQ8c#iHa$}V=<0
yP;BC863|_LCP~Z1p=Z$#G*|C~?wam}EcER7T7)tSb9m=ollmbKc6HxL{-
c~`io>9KL@pqH_9{V^0HG?ZwSIk?l=}asG3P<;aIwbBBm;{=dzXJ>B_hvwRsd=k{^IW|%qDEcV8LeREEEAd6_i=D@Hi>SEP;C|JN
AER|z)~6m|8z)vVh!glS(9g#pYl5J{4ZtB^~xKO%=J!Eqe&S{(z<oPuEBh^5;!55!aSP8qv$JAhv9eVukk>l9`(ctOE=DQ1J;007
}DBoC%yrJ^z7k|m4d@*_$($)Nx^V}f^kKJ<DnvyP+lt()^(NPNt3cS6g|*yl9^>eKP&k(RMNyx&cU~6YyY$EJJfIc5|}M3RAuqeZ
lSk!HxEU^d<jvQpx=|B4iCgye?l@sLVBVneKkSmjFE5YD@<&O!vewCGVtk1MI7szyx?E!zZ(4JqQrAu(nD=uV&hAlPLGl$utVC~0
bTBGRbGN?GpMXVjDH>6m0&Zq1L0`#75qYaL0DmsD;{F`+3q!f=Gz*8*|-A87UNS&-
<~HLy`?VbaqQ$~b&yvfLy6eMPN6s!7M=31zCxa-
^NjRzOcl)!?3bDz%oR|i`eEi{?59m(SEU{v8~o+D;6+&;q2#a<#oGeJR<t{_xcm(()o+c=70aSKg@R&4`YYftr2khzXcw#^B3RxV
csUKv)dMhMAikRcI8jQH*$$^g;lI4NEUgU4@eaQEAun<3CJ2yNQ@iX5tx*7|aGRl-
=}O}&H?R~3y`PX?*%+p!NVqjK^nya+KW0J1>B;LGwYwnd0j4}%n%YsR6h2-
%8%GIl4EU&IBDDN+6W1Y5j)oUE>;P3rlslkzJBZ>(r&O}*+=EBPA=?chlok$83+rY9B?@%SJsN6nVo%*rm{ou&F{{gu|9@S!v2_8
T3xmS-HISVPi#`guY|J!~=(G`<A{!wN?KEpr+qW3S?DK*sW2wz*=vh5oloznVyXDGl<AUX#s<$#eztk1lu7XEQmas)y!M0DX%C(v
ZQS?JJB7G<k_INFL+7!%V{9<03*(SXT1HCz~ypp}Eq@yXg7Z#w4T!b>MFKvHrcO1YWZ>Kb!a_1I7Y9n1uNvn~9x|95vM7$Lg>Kk7
__0Q#xd;M`m#X^T{+yLz9CRcN}<&XdkbqwJSlAoj|w)S#1UMRF<B?F8@n(4oo5HSDTka9lGeCzm!*t~}z7_+wx`tAm29im-
1BDhMQAV;dIM|ptonhXdsq++%m<9vR6iev}4^Aj^|;w<Cfu)3oi_UK$F|Ic~G^FVn*=}ll@_jo3agMi{Ci6LP+b#_L|%}>G{>6EG
y>h_c#3^UT;Vb1pohGk(O8q{^nx7cxQs~k)zd;-mZ?*X0jqBK-
5`SgI@w3LuHO?P%Ov=UP16)r`|`1OE!L*6YEzsO=ynZ&x*5Z+HFN{J7e?C>r2wz-
<fudP2R%F#Lk1EIS~MV27x>|U}GX8;475L4Cg(W2;LqpW1*!C_|;M>;IItsEMFH!7EM0)=QlbEutA3D;(dz`1a7zb}8umdzZz345
Mnrl_J_7AU9rv4?x{`*~FJvJwgp*H~5JN;_lTUGi$)nTa3>8naV=^r*0Tq57quSb6u$^gwr>(#X#`jR-
*h@_D0EO$ET>%;J?QYVeEpoMiT(LThBMRz!gSo)n|!sf16G+@<Q(@M$!E!BNXd-
tfQTeRv-{w8C<Ve=CRvpQ?p?U=WpoqCxm?$pZ{%NAr{0lQqAIZ6q(V7iJo4vM-tuBYZG8ozAVtzxIRa-Hxx2zi}f<4J!bAUvCs7L
Ah*`!EXa+Z8Da__S#G4l^$BMCp%DIrnl_i@36hnv~Do{_Avc8%#=uUmT&<RSZ7*g1j&5F=go)wH|Ns0m3P)TFxJJ|s>}1ly8Md9<
pAYXmH(n<-T}3f*AhoH=B!9kU!QTRb8KpLeKo!!T?a2@`cyO=a<nCyJT0aacY8&=Uq)Cc+IpEE#Tk$vU=y-
+#kl4cinb^5BXQ2rbbdFzL~Px7eW$+6gE}%?n(MWmTe|9z$X3x}1&e{|!Q3`#1R*^bGp;YfP8XkMgtZO?N9rCWF!)10Yj%S&b5&n
WD(DzY@Xg!hhF#78$5Z`8<$#xT=vI!*k{8Rlx*^Vs^_mU%%eRWj$y=agNIfxj=FN^d>BA@SqdAUulWP&z+ueR>hdxwQFT&+KKFE^
_tjZ^As(oj=qjrw5UY+}x@2B!NDC|&ei|$0zp5%0Bv7$)SwbG$QjwHFFmb^0RZoqxtuf;M-
JSn4$tr75a0BL}Zmyzy~R7val&6+m}^6iC=K!+8ECgr=M0PNX=k8uTpib^E~;Mr$4@m3B-
H$j0FR%<)$`e&b6**;w+xgue7+5}qx&@iD>i`~ttfekQ*$&IXjk<ZU@yOTqhewzzC6mad`-
_FG9n){;@__nRW*Pci;=4~k?=7`S~&wIr3qd}LwSJ!%et*etxdEjUdB5br>mIjX}x4Yk-
W`yHzSv!Q&ix`hee>cS`a0GYO7mEHW6`&w%;J_SP-
S;D&V#mFW;?zN!y@3(e=0=xMus4xM(U5aIyO^dZmTlB|QD(ttO%(MrSD!!?f?J85<T;c_%w0}~x`w}LlC6j~z+HtAvqC<h_Bnswb
oJq;R>%aVs1KH*@1=y>t-|!w>HJ3J!P+z)m3R&oR-
&Y=$RZ(WbkLBzDUF>LcX%HpB4o{u+wDDELebTsIiRveNHZ3l*a1}facva@!wCI!YAKOX;9v_zv{;lG#4As)r15EmA$hCW&n2CYTo
L{`z?<xs>earv@il#N^fM2JcZYX-o&Kw$h2MneTjc~G&4-5%2-ec6-
*J=OCy<Jr_fzC5T_d$6e9<k2>`{XiBL<pV)2hzNW#(rMD%ep^AR3@H;@3PUlb~0Q0#>$7D*xClTt%y6)`n7|;~W@FrrNUS*8!h*)
hJ6%C^0o-
C=E4zUL^2H&J?HTbB;_4no=zPX^vtIIW@T3zp;Wj9}q}RiPV0aeU;hpxz5#0Wx~FEfdE$wBW@F1p_>L&lkBYjPyqjP52!WaiZ{P-
y_fJXU0F&AwM|rbF)QJE$Z5O_*NYApG;6Yf>wI6{Rm+=rD7uKmLw>pZgcFYQwVUgH6hu-GE&Q+6PO=Df!v@g!OSFp^n(jIp>%x!i
x0tWUFhc2dv+F<6(9Qboy4SOll*Ta84L86Ext#W|Q2oy#7oieCKtP{NWkPrYH8s)vnJ(H5ziXfz>lb^hx`*el|5w2suF#zzzIo?X
_yxO)H1ur(nt@p+sHVynJc=N!$Zm2~9&(58@gIeZ<bT{;1)$@&H9tmL)W7JS`))7QP~3o9l(D|KSaXre&Jg`K@`XN(Hbr}yc1NXa
Z~WfeSx6tWvADuwC=gSr1q*UtxWcbL1>eTFb0XLQ5yjYwydUY(QDA?GE97PAqwW6o!hog6OV?ZR?Vb;OaclaVOHCaWJr$+9An6Hj
a6>sgD{IV&M+t`#2V>n-
n~DWOYBPJ7nwHy9$U1a|vSjL<0zZ8cEd@MRW527Wt%dI%f;7@_{)qBNU(!4uvnzG{wWY2m%~s|om?CvSW_D;u7RuirB$$(fzO+g`
K@&YCcb_fuJASlSvwyk^yN|Psw{dj;%LE~bz>lgJUJ3?)`oUC4KsC-
40ODzyNG6myy>DXthPwlEw~nu3#f0ui&pJzZl5N2G8H2r`Pmlq?%h=ntsB0nHtPIp6XVgiSWBuNIJ!u%6^hW_*A7Vjzp1eyW?j(c
ve%O425j8a?$OskcN80%157K{@0YeuDXzEihN*(O%7WKC;unp9wOs~i0F)-06!$-
|ZGL(nC+TX<z6__WV!Z5I|2d*v_bP+bH?3q7CG~1Uycz?{D1{mAm-
#FI(fRWDUMSLId%9F_GbG?!eSLURty%e!F(POmZ<2n9*`2P(d+XoYm6(LUl<|R$^o6I^d8S*WiWhoo`8k<9WyL1mcieo;VrrNcED
Gg7KSJH6I!U7soqoXs<iLFfBBp5TBy`fkwu=Da=gkqIt##m4#1&h{1qG^`vZ$IUuLYmk^CceR>DDc(OwEGCc<}kA>7E6HH4Y@@<=
~j1V8gDf_Y&(cj-pzxRr1esatu7^?N`s3~yepIPKC!SrshlDPLFZexW0Yn&m?Z><ABZou^Q?~&X6VOT&kvoWv2y=`>DSIct+&lqd
p6O3Zdts!|FcqGo<?>dCXkR5kSoAKG)(|zzOcc#l{zBam#ZZ6=amJq-&@r3(pF4yZ7}{)xk@-
lz+o%AGe&poifDvJ4AdkKGym7{^;C0p-W4EF_8i2DtXC3hJC3Q6mPkx{HF8o{?FzF%-
;jk$$8&CbnDbI9<XB^BIQW#H4S(TR5yCT%-
wl2OY%6Ycr3{+@m+o&MpdkD!e{;CETS~%_X;l*{@nSSvpD;N0l^K#?JCJlJ5>AJP4oT7$2C2y4f_H!2-
EG4r$VrQ1xbC*r;Mm_BL@JA=yUCEVm~(?6R)=HtK_lHVZKhk(TlUo(v>|7__Zj!t35V^0V4cFRGK6W4QUjIga`{vc`K@7=+j@*9(
HM}Otf2-%=j(3+bb{FQ-#u?i|L5V_-
o*vCs!IInBal=%zS~I%HK@~1Li&iA1X)(|xilxD(BxdFyU8#|@HpBk*!8J?wK3RLTKTWu3bz#3u$jFzhEVJe;<`T=xHORuae^He_
XgO~!j3mk5;Y6sPzmWV8n!stvX1^xO+NbRp<qm3Y$WB~N#LmXX;<N!taiU{Q$qVsp_<&7W{vU*XM7qAq>ke9eO39T;u1DWvOspH2
Y0w)WD)HEh(3fK=^GU9AT;2}XMY?OcXRJyJq`?$&9L;sb$45;QHC$xi)-
!1Yv%0~xzMdT4&2^EszbY!{R^ztH;^B2$H^CUcyre4ue>oi0D-lzVH**|Uy*?;1LUWpp~ysg-nCZx45G4$3C;qA^o8;9A#QRBTqL
h8o`GZmpkb>E5X837Kt0~PwaGp++}5kjSjDfXstn5Ceog*B^Ld2s;jDn|@e9GqDm@wb1%ftF@x6V&5PxY0dRk?beY6Hu>6PiFKT`
3j(PPCFx0-hUd-@RG;~2+Yk;jh7+ya|>D?q`JrPhJ_9-
K1`1^O8*By6lL13fTO&w2;${t{G+2dxb9<Rr|mw#Eh>BL_Mdj)je1^cSiiCqZRRVs%nY#zOGwl?qTDhXBdCNk)Zf)zOvj@kt!C<q
{12PRsa*t&)xy*L*Je5~nPH!WH_}I2iBaKW{4nH_6X7gy#q)h5k5+Jstrdlx3}*O=N&vD@B+tTW<T(!xg0F{6SuLl3flSP|QH5=T
&77R!5Qz>%`ECQTKMG)1wYt@@mbH>70rK8z>K9<HyS(Elmi~^y~BJUIbDrf|^yPf#g4upSE4U-
^GGV)Z}ysQ()C16cNCY!k=|)%=RY0Kf{Ez=+GAw3w#t03S*43r+{p^xwbGl$*f*DU$<iDWc8Jaz1Rg@XALOsh1W2M@#=BhC4+WPI
2%(QH7$fi0Z;sFvbc~{nl3C&Jul%c+RP?}j$f7mvJQJ4-
wc5nx<DqSIfvcXHgAq@n}|>?p)dEK^;Jd@I;=P7ynhz_kS!i#J=8$cdM2Puon@RI0*e^x_OjH!cpT0Bc{tNN|F;t5Gu0{BKWEYWJ
$BnBo6=BIEHr~{ckVlAc{2TqcGcO|6b^wG+78WwXuP8z7u`@}`lE9|xS5XB){d^&EPJd86*Hqxm&L*;j1Go74pk#&;UzESC2K^rx
0D6b8_o`ujth5v<&@F>4`6BJ6Cd@V#2Ez!l5|P|(3@u`L~h5NN(o&bzE$zaN-bPHFMgpzI}(;uYXL?t%RD+lg)4X-
zOigjg%gJ&i+WQo*phx8*3BdJEmsC%#86=2W4asgMOl}bE(C@cG1etbJR``w0_CK{5T-F{T-~c-
Zi4D=G^u+}oA%W75xfe|G(M$`D2J#I=TO(FI_FR@+v=U!wq79dGHN!uPetuz;0K_{u`y!moQi1ub}gxD#xU(7CDGy}H}}yzhuV4#
wt6rq&An!SsT*|(mIWe6?piFm<7Iz))Q5UQ@9`Uyjm&d1w5v9#Ra@vfO+3R1WQtvL>5=VPUyB~Srpkfifr*?=s~Jk9+xPlzoSGGt
a^a!QkJ6C~e;QR?*~$8C9HE*A<mR9nswNiJiMW_Hka|AjXslv9&W{QRXV3GU<=_(^i5-
!DoA~=l>!Xq@f_NwLQaBlo@Ao2IIvEaPO%r;9j|wUbvus68t!mvPDIo7KrD^{V%X2Id0b{W<!A3~(HI3J^Uof8^BBJwB%3kc3p<K
prkY(S#^37+<V)-IISUMgr@iXDj>46HqdVTz|DoEOX>-WDj*+f+w8+O-1U-
?VUszii6qzty?uuQ%+g!>)HFz%aNCXo~ULszSNW5ug#ve^UL&ahL8ZGuvyEL`AOgD|rs9w301_9ARsvDrxL67Z?Etb&=%5{J;ZZo
JRC;DC(EKC=4oq(iN|{uv#9B4C)*=q_#&3I-yB**0M6z{On&_p!Sz&Ahg>oF^9z-
z}tbog31AP+sBBTYHip=l&|V=TO*d!^L{|?)^4`W{0I3Pj}17ObcPS=9#$y^cgA;uLCFWgW!K;&M6+^!2oK{ouP7_Aamxi0sTHTq
$*dfu`pDl&FPIVV&p&JIBmP*{M)14^Bi(!X(#deb^VEbNh*%|G>2PP`xNqyEKeUbH`toydH)yfVFJO(OW+|6kKRpu<u&yTp99O)-
NKm5uz7@Fv_x`LIRe>13Pl=Vt7}e6X}GmSF8%URc|i~6u4kcnrlJ57z*|}HQ08mUBz<TGX@1R9@%==ZN4yO^zDU9yjA;%K`jz4nz
(oL`dhUh}Y)QKG9S3P;elV>6yL;mjI$XhJ=b4^4f%S!KJ#gwv_z~RqU9BP0DF5_BH>g^cp1Md!*<ez@HOV#DMOWwNTfOHRQveqVI
C$?&_^?J5{ZEa>Ic=rwJ@1Ed_G@roIoXblEYLiO<QIPy;K`Z%ffECLQe1i2IU=r294(Uc^p$*|uV~JAyn6VeZ#-
CywBa)ACyfPLH9~>Y-I)8mvBxB-vBL^SJ4+Ff<`8(ixm1>^DHyHUEn>1CVdA$u?Hb$20C{<az;eCLQsXtJZEA=|d_Wn;>PR1#XIt
>_bvP1h1UC$(=Xt&(oC;(i_^`@Di}Aunfbc9+_p1fdi5KN}$Md4HfqYIM*a`X2Q3xv6{9cHCsxN8g833@5NLR~)77fOq5Ygf}j<U
%h(Ek~gimX>=8<AXuiN};5)?qx#3s=nKOxNQmcoMo#m9JuX@Rn}yoZgxo(cE+gFqF`aN^3m!kh2AUQ6Yk&-
VSPg5rsYcx`h#G#G_e?$WMGi(i6RfjLeDJb`2f<dpQ95fRxzJsl*BLQ7~<pftcQv2?dfRU%C9JjL3;3o5~dz+j2BIpUgG53ja<yF
VEVxcWAh5C7c>19Nzex>Lm=7yK?iBNC>4bbkn<j6n5OE?~)Ew!(s(3`08gncaBz~c%`MpJt91-
3+vE^K(H0xyGChims3A$Utc`kNDt_*YZf+!$_*nlVvrfXksT-
C6tQ$asvn8G{_w72hb!cgMfY>r$zhB`D~A{D)lc0Li~H;q_8D%ebbcZG%XA-
(OCHBR=*#yK>ca$oDBBt3N4CVZzS`v`0H7M{2vL~FxwSRvjZA2wDB5!N{bSUZ&~rl{2y!AfAU3-
x76G}e?jb>zWdB!`8kCO_WBYb5pr67per0;UuiVtc{<$<@0pb&8t;4&?Onfa*w%;bPxy%!g*J01QUVhO05?b`y30nz=ZyE76MI1t
hgxzvjE1^4<@cZ0Doo+o7m67-
?U$<K;em)6@)553jvPgKP{Jwt?eVR9zE890EP=lgZjM)kiGxOMx;64N^GNMa!b)%A7nh88Aa9a(TxvlB?FCXu<BM6(MB+qr3I4eQ
_M~ccj*O$*XrzZ{+nV6h-93Ah+cQsA#BIgZ;#z2O25X4>X+@b<pQs$x*xTnFxTiS6-=cZ1dpJi+>*#d1bw*0|KF!>F#D0)_|mH|-
q6&;r=Q`AW8oK7$vN3eOKdsD*!X<v2%e)rq=KHt+qUR)%B5I<TjqI9j+l25nn1P!(2abxpr5Sx<Y%qa2LnURAiUT98g=|jKShQ9$
6cUB#!jcN2}Oll)v5tKzwr*SbIjPXb2QajVw3+j~I>stlV(<>KU528_Pd00%UUiQ&FztNupo8ca)*du9DM|s0czB=U6BosrsD}Qr
*ZH@D~+g*a?tfE5(a8PdXMaP=B&Kx`IB~AX`J0@Z^=0j$JDXi=avUdhEds!0}Q{%oVOh%7eg)7Vd^lBj;aeL*o(NMLxd||_;I&V&
>9w+wIbLENt{D00%nRflMsI$zOlftFrgwHij_s;z`3+nnjHW5N7z)so=N;xfEDnaYaKRf-
P|Gk~(fKi{aeKz%$I_6hF9vM6P1e}i^{tF`AaWi<V@OAN=nk`93Y-
?i1$e|vYV*T(uFp?7BIk1_BinjbR&YPhlMkHspp)sSY4<S3El!^h+A{l=P$hNg~rz$RVi7azj$@IwY!j=%lbB)SJ%h403Ka%&zMm
1`Z;e*cjiBo9{PZVM#Q4So1q;*dYn7W)1J(oC}`j)UkXTDcBl0gM+r9)7OfuTBhFLU__PK!*R1$KDxV*n0cY3uqmfI1GeKYTB%nB
YkIPBJb-Rh34R;i{O_IG}&;s}fQ<NMjG&%r*lehhze#W(-*THg>TF6eLQn3|IM)H>%Ld3iQzp&cwdVXg6wKPKts|^4-
mTXFJRRUZzWeF|>bN{mOkV@w%`;yj8ecE-!LsFF9kaoAjYRVr6iMYclis=^@eP-
S{uYqM}u_dOc$H6q39z*vOa%3kngr!lckTl#jyCwMMankSe4aOzH+AwL)Fm2ADRKF2H5>y|Tmi=f55RfZ7*WAh<@NAC&Z*@7dLr-
>12wyS0oOJ9|bHD}+}{%^64>*)iLUEEw!ktL#XU9W{x2#`n4isq5d@+E=%>;K*PQ1upgu5Mo+AqrR`M(VV;w>vQ!xGb0VUV(dR)8
X3Qqdeh{r76S@P4>ey9e-
0^Xq&Z>FU_s#qum`<vK)RDqNxdabsOM@Fh>!UxyX$bweIxHx2vQ}gHbML79!h>`)+kfpcp5ta>}{h_WI)6XzU;T2SVP7Cu%+x|X&
(0q0DG3eT#c(|+JijMgJ}6tbT=3I4WYAFx>7WL)#P3aCZPw$V(aG!Ugs!7e?G4~6@5;HHM#9&IL26*pT?wb+@pB8xVX%Lr1N$Ee*
H&0OG5%UaQ&N^NUx(v2`Sa5l64SP91j9g(oFmc-k_pqwxI0-Cr0|2OJ&@A@^A@<87Epr-
?z*|E+nXxQ?KmxB}ZhEe6UvbMEU9i%aQ_-
*Nzkp+AzsHgo3wMX~zY`cAdf^rOEY&pYSUqpWuIjwxUqii}+uwxveZkGos<?Z+?hUR4G)A$mv}@tZqnAsI<j6`hlvy)JkoSO=P!C
`1Wg^FejsO9^EETn84EgL4i;Z9aIp2pX!uWrzI>EOx0vH8`clZhM<Ddo5I8X&=rBwA5S*9s(=%jYmg8<emLsB`paiu{MY9bb5{;g
*4@e{tRPXJ?{**G@ig+NJ#mMv>Z9cxKiZho3BASsRc>aw?kZYfie=VMgXXkP;jpfH%hWolUn9L5QWoahl*I(EqO(f35pl!YqNi?W
5!8P;5wwg|-
*J2dw!Mmp>Pxxk=;$vH55ktoGdXViXCV;BP@kZ2V9akiLaXW?p?1=|r$(IGsm}qm3Ry3)zP~s?TxCBPt*)8bDxB2ZrI}j+$TCP_*
{T&VhF9K{P)t@)jAIG*2gOSh^sxvu93sFNwJ)FYegK-
c9jg*kA3<CYTz`2)ZJ){pa$BPY^t{yGYktHk5q2||#6&gOynD?BZbq?$ztyW^Zi@T48=RM#T)B0Lr4sCAv3Y7<G^lTew~-
+ZYNS1)N4bx`tZT6cH1C{y&}Z=?of%>bTQ7}q>E>x)Cn2y-_=;BG1Mt%Z$48i>jKF9T#|A6i)~dym+zqb0^-
(V9+UNfKaWz|;gt9iA%LDhE3uZ0oB|i3rCo`d-
Guf~+epZUW2a)Soslk@5=YVXtG0Z;Ik=H$OP`78?MRnIF3i*Fw?@~FeJiUy_^}?F4jP9p-
+_fGz`H(Pa)TBv2==ev!3;*u$Dui@Oxi#J}UWGIQ{Q%NSg=RFRLnk^vnub6NLf*hzGsNliZddm^G|&EMU9jj{0o*TB58(nK<p3gP
dD`XK8;^TY|E0p(KW_H8od)J1iTh2AvfZy{>KH*4%(HJUy(T2_f|lgcpQhmafrDf#qF<5;=%l#VB}zL70uL$9A3z-
v>akyF9+sd*G^Z`gZw3pm{wWWVtiUgn(?yzeh$PE4yM4w#*)U#1vSj?1g#DZJtpf#?P3|r?FsMTSwvT>>v_%HL6d4<)ir~j8W@<!
A0Y%N{*ToH-
#5TB}1G^q$h@h^x{0DPw_<GwYoC;T<c5}WV1S|@<I#r2ZIv*Jg5C)&P`EiWw5;87U{Gdi94Xb#On;FjdyGJ9_YZJs__^rL<qd;#-
(}RXeu?$)<0v{?bP#!aB31ZVpM1Ejyu0GL9to?y1j;UN)o5)ys|83o4PXPIwH1$9<vVt$u23R_ZHggw<L20oY!q9p9sYm9z1X30m
1sri&QeTjv+tG(PL6%^{$@e%VfBiESR4yc8t-
eM=TdlX8@9w65%h`v#OgOh&Fha+?z{#&v(y2a*t`=0z2Fj9$|EBKlelna0_r~hn?c<P1g|-
a8X9ZoJ;ZE&LqgNu%mfmTQa$czwe*q!02NY<K?w;D~{%s8H=H%kG32ICi<Hfh+<X-
ypxJRf2Z+@KqYjCH7$c>ZdjWwQc!VC7v@j+n^))C{5GV<C=OY@2enB4yuJzly^AY_#GF~V}QjQUS?Kd?>=<y?wfVXbE{c1~6@B@a
jTGmKSRTlaWb$yA%Cn61-y5yY+!V458A-)Y&I7W!$#Tr8>JQQmt0PaDe{LDRSCc!}=6J#$MgwE<SFm@#MM<W-
wqXdPjZxX@S{pOX9juwh9B#>hsi_b0$5l;t*FhbBtn|B<D%EY7$duP3v<XeaVHmPe(@lLCf|l+v;Vk~8x6Dp^}{C|dxQi9zRhQkB
w)H8Q&0ZqMUm{?F!Vhk(WlqhViXIOcmQJO!lt;Gl0yguRiXOqOrs30I^6pRhRatPDk>?*Rk%JeLliRK5Aa%&Qx@DVmJ!@HHGS4to
u|!MXuv@0yK0mXbtTS^s(p!>pJR6bem~L^pB3Q!W1=j;PF{sg;)bg_dpR-q#hr?VfW5p-
MQrF1ww`x^^&S8kRiLdtHzV>uOI_ZE_Ng42oO{lBJ~{Lh&HTB+Yi1fWLZYss<rlDdFGykAP8da`e6bDct8x#OiWbr%i>u{ZN$)bA
WTDEV}^2&1Kko_P;cjlYX%e+KkszhY!1g`Xj=aF31~pbjn7~9-^2wDzBQ$c-i9!a{}n+k)p6$H8?vT-?+k0-
>F2jh}cnIr`xgKyS8;!1a4+yRZ_m-xC<CI)iU3O8fv13c@AcWG{pbyt;d<}d1lPqs{)b!9UTAQH#J=AW!}pDCq`qhlpU{0PV0c~+
|PfC<`NByO5(%oQn283J6^p<=tEC}SUHNImH|nvP6ervJXLD1##DSXTtOE4Em0BsG9Zx$>X_*iHO;xvP(1d`J!j*2F^uO(I(y5&#
o=>^?{15MDRMa)Qb~Sv9o8#Y@unwqg}aV?4;(R$C8QE~SB|c+ahf=}Q592S&Q>b)W(A3aUu(wHAN2wtoUn)QO*Z6(HP$8^0#2j|v
^c!h{U&ECMY&FlWl)oT8+4A9e)PJu3}pi7Sspkk<4irLtvVvzHx~I0F(TNeCAPdTK!%#!jT`dHiZcZ|yy?=1Cu;OV=s}%GEwcm1Z
9{P<+UOr<dJCN-)$Es%Tpep7LV9sU&qJ|<_bHwEBovf*=qOo&<8H0NOjx!F^PPEwhH;IQ7okZE!00Imy`-mki3rob8l|-
+*enRa>cdqL%1cddACF0a7#DthSSqo>%;XoLBUO<j@fndmHk;+BJ1;bHR%_3iMz!J_s{zbjOjUuVD|(s9D{b)E&tb|egW*fFMRuI
~l)U~W*e(1;bFdsXG^3IRu_SQJk$=%&PL~^C<<VO(rEguylhSuI7B6bE_}Dh{qrp%N0Toflg#G!S#V>)Y=k*ZQY7T-
s^Gt0%=Tj)$#IhVDocRwnLxe4u@ESvG>qffbKb*;Z1*h(uvSNz5twgQADfz6Wzno&xzCa$E-
kgS`#KYRO7Fm;u=Z4?YL+ckhqyo+t0vXL*w+t`Ee*HbG34n#l?$Byjh__#l3Xgt-kfk+-+e)Y3x#)|UXOS!eX*}kYtFM%-
b+63y%8X(S`T>QkjcupRPON5Cn$}FLkHmNHDrd44R>Wzei6O)VEI+Z#HJs1>t=<Pul~SrN9kf=<Xb`)uf~{AO<^V2N?b!qB`|*SO
A@EAAAwm@Ow)upeM=B;aj%Ztc%MC41!qTi10w{NMPuL9s76mtQVvM>-dMojgbx_`b^qPAK!)!_!R;G---wq%f9q}%@U=~K6+}7P6
qO*h!VYhzWj}-LfBLBI3e!68jmMrrHH-
9u|aBSKznk1;{%pGSS<BC`94?zI0Ko816GV7Z?#tBCiaWgvucQ;i<`<D9%%mps0tcpR=)2bIJs3K<sY3qW*S(h9`5En+GK5!Bi&&
YPe%~Mf*JTi=`JvF6{zdGV<mUOtqD7R#rR}Jl<C(LXhU|9RFT_1}x;I4r^n`b&-
TI5G5{3~K#_mHnf)|<a4jSh3!v3>ixFj=<CPPGN};4=a<Rr=*<_Yf7gZ#`PAK7*M<Q~U}!vPpI-UZY^XOb=9U5YFSEx{c1{wxtYF
NrcnX68&<wKgU)B<~kI))!{=(<Xe}<?kX>uI~H!=;UiNi2&B3!+HSpbl8O}}Qc~M0YW(~|g~6l`S0mv_ck!Z&IRvmy7Vr0Yea(cd
<jt}=F$GoCP|~|iRXV;G1e-}c?h@q{qLHI%wQpf~oN2Pg1x4g!avQzVLou7mCOen?=fZl^ETDXMM-YJi!_uk<Hl_cl*=fL0tRT+0
3cSL!DfKhyt}tyNzxF=LlKx}@cniAtb7!N>{B!Fas%;D9*CQ>E@i_c>fUgSj6}ZbpW@{uL3aquqg;pzI8Yyh`iLQ7UOd+e(P#11S
oZIe{!X1#)$leu%9qqB7dgo`<_j46y9~#ra3Pj)?C0nP^K_|Zt+eSR}ke+Fn3xqI@F0-;}o08`k$Y8Cy+~SkRmJRzVi|t;cd4h)-
PKRlCI%uvM1!}y0(_7V9X07mb$1tkoCF^<%OakZDN!${^>_g3lE#%2Wk0T<FC3n8ZIMM&^jiK6QYl#<r%w2=!%LolMg~?)$UR20?
#6TRT+4&+2;x@b`6Q7Mw;~s)+2BR=XhpxPoPd=oEITo20Chel{$M?<&19OVVoDakozdVcQkpIf*cLwS(6~*qaDv@@jZuzWCRe|Jx
NsC=ma+QTW$ms%0;v|OQ@SeuC7S_=6Jqyr(_D$L^L+@QfB@khh(S9abICX*yO@xVlxwzguhfAP&TngHu-J2m1Cv(nme-
&lY^b=|8(k0PV;zBo)5_{*#`*o@c<zsa!oNMea@o0+r8}63MK8+Y-;q`(S+$qNH<*+r@iI`>`)VQzXaZkoG;&B>--
~*AjU5}{8L&qU8NT-AoMcFK`*c4HjPPv_;sZ@`3@&DF8mV-tHl?y4J6*YN9pXrW+p6C)Zia=(rb#drl5d9z*tOk6Pza1X%k5DFaN
(WMn7OQSpvy)%~(By*{wegI&)k_55;3Ln>%&Vwo<c4BBwY=i^&jyEpmMXnZ!e|5%Zy&D~5N$(Dds_BCI>4+b9G(rcOel*sjkbNQm
9na#*MjyS6cpOJpX-MMF)X%rOo^s+|Gn6w3fW)>{Pu-oM?$UYFsR?7kf0i(tjVVoZj?WY@yW@zyQ%A)XI#Gpaweq}Y)n=)&q=w8q
BxrTUyJOGxI`V>hZZ5;{7V>Q=@;8MGE_^O!<eHdi5No8%Yw`85gEX3;C$xUG-WD2>qbTwzw1w9u4g5ca2gtLjAKNkA)gr;NufG6-
&3Gg2+o2Yb6CRW_n9Of48Vl5;1TIQfhJ>}J8JfDr-Q~zsZA6|B!Kw(`v9j1LN~K!vbGEKUs}OJr?s$XZu-
z7=Gbl4d5b$D>+_#7FiUNh=T1l2)Ml+D&TOyDJQvqX2!69K8iVI@6RJv2AYHv34-3q~CzMdI3;oOXKNdU}n-J;VHVF^_-
JLgTi&Z3xsAjIQZ_J6(m2$B^&@Vi}im3Hcxb~j7nUneXLmkYFx5Ov=XG*Z4UJ}qG_Hwr1?MTOtR?U7l%RE1YsG_eTB})}$Fe*vIu
{w#Jt4f4S-
Rd2`8^RhW9kJm<kRL>y2hkK;R~WFv>}RUVn)}Q(X=CznPh)2630*dJb@evVGUz1uHQ!$sCq|2T$Ys^EnPw@{MmmD_96tjY)ba9*@
0!5`=#3}YPnH1J?x}M^2-kIBP1e`s9h?-|FK|VHL1DT-
4l|{Elbhm(`U0*zqFBlG>LA0r%3CFYZQ0g@!=c2jq`{$^?6cdBie1@g(&GqVR4xVrgaVOa_LCBW-ey2W0il9_<*r(iRcusEEG(2g
t0k!uS@i{nIRUdAuR@S+*XCP0S9(GWKAQhR+kP*%XUi|K92nCLxniz9m7p5xUww#ZE6s6hkAmo)-
!OB0ya`9@UzCHh+(kvFw9VPK%j$}GtT}_jMuMn8HgY#bRx5-
Ls|z=bO0L+yl;afYMgxS;WNBS3xY#A0{b>5uYA8uAPxrIzgHZ4H(Z#IF!?tbHjLhjjFj*ZGA{xS_Up_<T^64kaST9d@l3wgMx$#~
(S+WOYR=Gj$-
<jCW&XfNMjYhu!4)cs0U9%>$cvK2t5ylcVi){1MTu1?5*d%zsK=XV8q$C;${ELg9M3mU^$X1tbR^F7Xt@&Hgq~no+a>`o^vINqpl
6rtQhX;Bqs6ATRW8fGya!o6Z;Q4W?z9S0y(NAa7FA{C#od=$hfhJ!3lpGJQxbw~E9m;vo+Oi9J(apek;gC-
D>gAXSw%fwo3EKQM?X3|*I}+U|qg04vsh<()H7dfZ!)?+Seo*w5+4+_1nZnEye5v(SqD4nZ(h7C2A`8EMLRS%D(3bnud1ryxS`%;
HDR6!~i*rGMdr5~J{rZC(eQQr35`Grr0AHHM?)>i(v^X&%Mg;sfodey|wi;)37?}SY*_{$aTW;iO%4Rva$T-
Yn?i3F3<1rYZ1PZ+SF1~cV`3Bls0x(`1Wb9#FAWuiCpOv8r7Z(AFzyTmsWiE7@5{CUJ&`i;EwBr?czxiFmHqNUvUroq!FD^C+<lA
U<kbWLp_7!)KL7OAdDTv2Y;gb;qZVa33B1qSpDEcRh_Yj#l;SsWhqj0w&-
}tFIZl)ux{Ek2@Aq*p$deAgV)yNY^2+7QrsYo`VkTq~Hld9cyEqFxFs~mQuAhTfa!*ZO@49n?@3Z>{Hwmo$vAQ+ZPA8Xe0{uwMw{
N-
El;opQE?sAWgj#{~Kad(YA$B)F#TXQ1*ZPhM6Gf#~`fJZtFFd@ucE{HBfAk_#QVdnBahm?L|uDutoK^N}8WGQV>{6=N#7aN5;j2V
*zACP_3Rl{1%7-jBPhdU`+E%@-m*yM`lv;!X2p-2#B8VdQAMDb7Rn?K!Qc7z_}pgII~3r{3ISLjfy5N9-
;e0(h@L72;%_@AY)ESc$uGUGUTrQ>~{zZFyhf=L7JX}Z$*IYsJRKfy$TDXcCIit4-
@rq{Z2_t&WDop%<}5QEvyaws6v+oFEd%Va5`>5c%UxXvc}?t(Fu2Nng9#+*u0)`Zh4-
mAKMbK@svTtyXe#){E%{iYp5m%b#nVImk)hO_UknSxyi)mP7E?;_*n*$D982OTj8;;Ml0D4iyqdCJRt3C&><zYGy!v$dNWEN)&tZ
ym8qx?1X)Sq9a8G+^ymcwD6Wr#Yqq&c=HKNGUUtSK*?!54_%@EKj@VVUdcyg+!=mR>~|t)mraxXe~tXP!3pT86JoL^YPMmh?xvGz
!8O9R>sN^b-SCo;0}?083o-ea<8_VB*}<k5wUypyhY&SjnOyM*%zbiVZ5Hg;DY7@i7}{D17O66BF;<D&)uq`f5K-
R4#O)Qel0i|l{o4vm;Utw(l6oTq`qFjFI-^CU8MtrPEU41fVHAcTx)M^pW^l{DtEuZv*e1lEC*HbFXmTcpM2HcN+bBav-
H^QI1k@ZdJCvYuW4d@;eVS9Dz8~P{;%3Jr8yMEb|roxafpNex5*3OJl%oCblNeuWKVA1S8X|ch;`p1tS{Y=!<>Q|OSp%wy3PuxR!
%pNf&^B9Zz$PIviZC{k#5Da{MUi~u@X}Ic^jCZej7ZUEd@jcgsvCO$Y1EZoa#rR0`FE*J}jbq(MT&8rri*=%7ZG3j;}!z;(V1A!$
0Xt*d#w&=1xiyX?*VZ%4x74ghn`aAAD5@#d+K%B&J0LCZ2CB83-
*dy?Cm5f=W&ULhrVP(nYZD{@;VZo){Lg5dt|DY@?lCs~*$Yyw+Bq?=&VM)p|@jL!A!`F?Q{&FXZ#(71nx`9AMgvzVBl)OGjvKM^8
Y!Y_L~c^Jm{#%vvQw?AP1AVlsmbT|i}Cv4_JX`&dOj7R<TB;j~RBkXHIaaW7s8Ei{>Q=?6DP!Wn}p$rFj};;lu*A@lBRBcPh&9%F
6n#NoSkcR6G@)Tdv_Kdnv@nio?Et3&~bU$p@7r<NjsoExw9mEUlY@<40KluZ0L&d?+gf;?&TLY#@J0Fn4!=34d`1r6O#ad7MaVA<
%E8vSfr@mrY4Wqo<nA<X05K4Ft(+>N*AumXWS@~cA%qFQ0F=Y9BhR}{|xA`N}E7uUIGY?IV|FRa84{%A@nebZrj9V5}~Z6MwA3w}
O1K9pxV_4JMMF!o%v8Q{dHlm2h<Gi?LA2q@b;DOB}$&noLvs-AK@W>%YV`!Ej%y_|W6a*I!<Bwz()Mre;cO$@EcD{Z{8i*0}`u({
e)Hu2LzCq`~0lWMBtH>ffSIWi#pU@2pELjP9Xqg~PWKFm`bw-`f*m%J=&)I*z!0d)-
6Dn<iu#RteR`1(;?S+#l>$W(0939vaF4X9IE0Ol(L%aso1K9<`G0QY4OqJ0@hz`=2o`G|rL6X|Z&b`?^DBv^*LfyVtk0=7&bVLe<
VnfWNxd&-Os|JGgY%^+jI95bfjK>a#QDHEvo&CulYee@mlc;mUHrNA#Na^Lgza-
?HtO@c)H*}@Uq!9pFd*lsE+0#)q<R;8?tJc_*f)6mUkoDDt-
M=WV8JUL6?FAg)|!zUrKb$#sERbpIoPQhh@U_8^|U^yRYAuMVj3@bTuRlw;(ZUttuopy31bi*d`vPl0n(cW`wj^Nmz$5zf|Q1Wt_
478xc6Ds9wvBGzhfMc|}vEr44E7HU9c56b)s~Q}pi9`aA*!gla+)5N|j)q!Hz>|7X`@&=&CRx5U>(k$Qx1erfk~DvLnIHdM*q}zG
0+KgZJ0L7g?eV}WzE$M)mbC%YHE%XcNAXQLv*01u$(pluC~phzRJYepkLWrJ?CH)SF1!Q72j~9cuUtz9b{Re&eO~n(TestkI4rn&
X>9?mu3Zo5S#A*qwD?!8NQ(9TpFyC;nw>8WVIfiS$kur%H?;(e8Xz?nY{*!rJMOR%uj1cgZxCrEJDlU!HZ1U;z*YHhPQ8v^vATWu
uH0NU@Y1`hgG@m8)VD^_8}xpQNlYfz0B{@Mvcdz(S0O}^A{<wB6qS>8!_%5II)04v99*!rHr>v(^<aNzX(fZAQG4ZruIiUjI9{}q
)urXj+*@YlN?0if!R-
fSF<$DWR}8b+l_o@j^8^;0VS~;hPY{3X34`wG33f=h?Vj&FNcKmzl(<Z>QFvoy<~VrzGA|TI*_6iTxVwex(Sj$Ji*P7_&41cA2p(
B6AhYv0wv`@;7M1Cn#$|E!$2~MgI<~0Nj7LF`Nd(ChmFhr@gw%~WkMHY$N^~8F9kzigQb>`TWzg`Qi#GS9nuEeL`cJ@MTs?afyC$
H`IHyfpym6xL>M%ImT_DBg!R)o2&n6_xB0FsY9O}cnSuQd7%4NWTuG*~EHZoqqX8qHkIgyXA-blUNGvM=BN}(&eAy2C^WnGqZo(B
s%&Lj?6C5SJYoBCF%<TAKWd|(U(Mr~cf_O~N&U0sX2L3}s%sDu$bh{6)@BP9X^XW!&-
F~5eFrh~s5;6n%k)IneKJ|E`e?~6fCrLPS+sI8k)%2`d?2`>^zH?JVaf*MhhxhCh%Y9ru$TAUeS%Cr&mHt7DLg>KPj-
c%P>eRPcLdI>0_OnifSh}v{CP!E+KtjXsZ;slJal{dl}N3^iT)rfLfdhk+iG9NvKFn7LLY-
}f8$WLFT&svx=u=s@``<F;_n0PXr=Kk5$CX&YHuE%~{q!)yFV2S<R3C;2^L$%N%$RxW+K2T_i2Gn!G_XBnEnwrGVc}sVu*+u?Pi>
MEG!zw3afMd8t{&H1xU|jJOD{2-q4ug@mnIN7}jgs;c%Fn1V@c0PC_-
T{cRPj}V5K4L};?4e#Elrv%J>47Q#X=}qQdjU@*XQm)(_dmugmoxm<e_ss>EdAV5k6q`-v&GLs5su(C-
>hky5f;)(gCfM340;L%vcR^kXo?TQFEQHSl<6GV%2A;v^<qF?Wty-
$!!1)w#a#m@k1^OiL2b6z7c5Myo%SuQ!DyCLz&3Lx9ul$$V$Bjh?TBp^MSUBZgkUtCwm1H{a-D%HW-tutUa5MC|G0Rx+Z&&XzhM2
o;Q7w_RSDmq)*KbT6TaNYl=Cu;&VefiQd%7vwBC!OU@TpinYE{GJcP|>IT+v+SRg@SI*KAS;XFbRtauBh*Y=Zn;((li+_(~rxsT0
((wQ8mBOjkgfr~_($5Ld%Dx@hh`kO)ARJ;!Nv%w0QLY_mSy)WGO+v#(cqMJg<el$MZHaO3KEX5b37B$#@}&YRkA#pa-SEpqe0OZ`
I7KxMkl#N;vQ)=+CYgPV=&b01IA`<~tNMb5%0FRMIqjxn^RCkJ^=o-7YyHxYqzI8Qoe!~AHJ1z_xG9&;??U-
eFq)tf#Mwi9$q2>t!v@c@)-ZuPA{8_Hmvqkvj0o#FtdEdwh_{%XqtPFUad;1gxhJPK*+SuN)+Rgawu+=nAxVJWh>?-
5*>iBR#h1rQm)^{4TK2GsqWhi8*drRx$lJhGXsy|g&_UCXCw}!<=mtT};Op*y$M4p7if%@7;}<MQqvq7r9jmmjITcZzZl`-
?IIn;11N*&4V0h^Y18@~ML|?l%`rm4~RZ-
g`C<6;r>F5Vs7y_`MaDFCA`W?vYAlL)R>vbNTS5;c>Na~8VJX^Oyka6Y`%??Vxegfh)30tE8(QsFHXOiZM)vpu`EBgk=&W03=>Y*
hDD&h+Udar$qFiR+g-
3mt!#<ThRERG2!+JY6Sly;;>SZ;6<k4D=4)6309U+=heh}4%AP}iYAdS{~=4!zdE`TcDt)%e>ii+{_j2qq0xB(U{f(J~6MX8`=wd
dJOuCcwMEt27nBG|8+*6U#08I_zfRk==vYNTV+}$gRf7bW}Mk=|pFSl5md>Pjd2Q;dO|5k7pk+HjjUbA7Y@Hf*hd~1thAXt>B&f>
gL<pQR7_El=om=9f(CxFYPud1%GY120N+b+mvg3O|qEO&BXRs@p4e5t&ek8n5RYV)+7XiBzSh=9Q0U;VCd)WvlOyL=$#;<p8Rb*R
l97%A3h-Vl6k+}h974smH1_l?Ub9WmGEqq!D>>Ggdue}$e-uO6JDJH--TFl{E&Veyo7_0TA_NVII#+3B?xtL3lb_&k{t#Uy2$`ub
s~<6CFhBRS{WF`m=!>q&MVfkNny2aFUiGd7dg4+rGqNvV^hI5EG68yVLNOuf;wdb3O|pZ9-
{vE{oYfmRxiw2ZdRRj;T?*Xley>F6K+qKNkv{%*n}(CZO(SdOz2!khHt5vp*-
EYOrYqo!N5rMm0A>KN8XhAV2x;&Nl=;XC(Hi2mC20H>fCcyhM|~^-`_!Wb!x^c6&p<0cS;m@p5z-N3gbUuc4O}g^*{jF-
YNSsc<IX5R@bMH<s)?h+>K>K@Lj@lGTf(5yTHi0wxV~iTlaiqSwYlNZ*T!|Rb+c0Xt-gMUM77zd50SGxP%F76i?kIL<?fsJPq@O5
8ywPZMHUHpk;HHIiBd%=jxrO1S~Uf%n!z9!tnETYepvp^1fu7c^NRh2FQMjD<-f0$&jH>NPI6ey=n{VL7BDI-
3n%ao5s&$M$A0dNSJ6U-Jn=)iQhLOCxXjP&y6RFC9Q}j?+7&pkW$vbE03RL2A23+UQdsPg?DtxVymVkRo{!O-
`Qx{YiG9$Q`dJA$J%q${wsi2E>e_LD)JU)`S{tfRkt@2+>UZ=+TvAp7SlbhN-
0q6FZnui3PT)!GukJ(Wo(4J^aAMs_@%9pdO80K#CjpU{<CG7{sp_nVN8NGg|<?V=AS~>d4Y3R>;(eM7?%(u%lf|l^i4_bqAi7Y_0
COP(3dzd*GHciLIkTJr)nxHeJ9UrorI{sTip{Tw}QQQ(h^(xB&kU_-
b|fZNX}o$UhZoG`;EfDF|Ry;L_B~=(MV$5085qo0=0y7_lhAMZj0fTdFl<+ps{|ToB)S>=}P6k;x2G+NL{i?rob+Bvlrc`&d~tz;
x;D_iMXB;O((4{U;<j3Tu*d*u=N#c9H*@WO#Cn#!gk$<+X38G*XPgx+I;H*Qwq{mG-
=!l(~o{RnreCnk9dmy<}v5PFKjv|Q3AfWtb_&sGvc_dAaVb3BuS@7-
DolTS4<FL@rVtmFqY&$Ja!=*oC8tPQA_{6%mvAA+srDo#T_dJlIxfAeLIaak&Tu_k{egcmt+S@wt=LLu3nFNq_Jcuy!|d--
vzj*=;(>!fg-@1-A5mV!F|fiAz<04X>mh>O9%koz~9}T+Vx(!&R;p=Vru*$x66gGarL)lpRe?8dXKP|^Z>LTmLKb;?7jr1SaliR-
oS$}-
0+}mlNzoa@V2w(rEbTN#wL+8;Upd3a@n!tnx22m0>vP&UI3<s!HwW@I`z{WnAk0w?IcqYb||rFW^Ub}zpG|S7QslZH!jC?lFJckB
3_bmb(?B;6%R}R&Y;+?*LT6}=!73SqenI1dLZvmoK|+R;6#@Hrehi3v3!+rN1(_EGcUY1?6?L~6i|i8ex-of9mZ0JkOz$PKl`bJD
_MdDAImR$Sz+m2=rBXfy{>*oB-
m2f2>d3==WiDonubM2^i{J6eIl?CT2Os$0pr^*gFuhbK89qY6Ncj!PPd@^Eb=XqsK#bDmzU9bBC*$EWT4i~nU`g~1y@R@!^L}sh9
@^sVMnR9^OZ=oVQG$uvFLq935|KE4PQre?f!nk);Nh>6lVNYgcF7Hj@6R90Lz`~J8GBj7f5Rp8CY!#LmAR7>i#-
Ffgb6Q_%!pV1P1Io_S~eyc<sdo-!9A3d2GhAe}-
UJq>*9(B{fPsEhkezKgel?a7*t&5dDxXctJ|gFA@@#iUCLx)Y}5`P{&u3)D!WNeI7mwH+#W|5j?LkDf~_9Y39_~dg=+hZ%d#2=R7
g0VEZt9m}{zM=Nn5%nL(c7OZZuiK-)y*wcJLZPDWcZ$f@by@IpajWD(a7?Pqrv{4q2X-
h`EPxJYqWBzpW2ID~Qu#$}f0TKita_py6*57fDOB1M=f%0N}&LTSh?HvB+;iIOh27)x79{+12egW`9kFaHocWw`9Xu}#vn?R~DlX
0^Wm1N1%#tXKSEber=%YA<d=A4gqYnG@z+bX4pI(+D@Pz?j+)9tG+}LjTX{pTJ})lZ?jY>a|nX&2;4#zTWL|2|zJG(9>Sje_zBJL
KQ6w!^|HilVou{*aP3(UJNu$BwZ&s$W;*D_35-@7Puu3fMc(T(l9z%uc9F$mt-
d2kw$JqO_X#8RX8|N<qY^=8=AOl@p(6Q6+av+%Dzn8a6~JNbzig1X`cj7S~(})e+Go9n}!H%ONL_g&cdrHu}2KE&MhdK2ND8&4SQ
DjF=fy_JcgaxX8;TljrRwP5rG+czc&5K%YVcRE;v6z-
?Jj!f8TIIcaB(KBisI|&qp@_wSBn$Q%Z)GmjulVyS$TVEz*r`|6y&YncSqOYrA59G6x{TnWF_?cl;ax5lh2wc1`22r%KcI`Cb4xl
ukl=?iMjfOPQK`mnn}JP?;J<W!%QYt8d`+Y__$0yZpJf_>bR1pJCoDki~{Y&g=C;xZ!)W?#5jgjV`F=uQumAuZsyVTDA@PwBkT4m
nM{1GcJru+zyE9+7rL{i<D_b7Gk%=T-
2uL3HGTvLHiKIgeWcsJS{v}@QMlZ`*&w?ldY^$iQ2IH+qb&f7l7Ng*{K>l`Vte&cabrRh7gWISk)9N93bFqU#86yxFYS6psD$MNi
58&iX5&X25W28<HP5gYWwpN3rL@vWN#Wy47R`UZ=U)m^3D&V4vxnN(dtD1VlfPC&l_0OO}DsIMHnG^rPa~U_irnv3x_vx2TWK;SA
`_m+*ur*(U~m=UAurm6caoz)(L=Bxk<g{F9W4iA6z$l1LZDSZ?961UkC0zn&?X9(Lk!0pr!`RS-GdD$xaVvSB|9=i@ju1DYtu=4R
|M2Lm=bABvkX&il9?#=w+xwDVdK37VL?G0jMZzMVz&nL%)!jHxATbdksXUbDwU+&ruUrym(CX;OOCn)4zd6Y}?Uk5Oh@7s@v9C{C
ccR<P|k#sQyt1kXug?l2^0qG*$kT#b8*(0MB;~m};jVfB?9MCiWJ6-&}T<-Vw7SF-WqQv#j`#D$3H+i8LdiK1#0(-^prHUUO+d-
I2}{)UFTF16{5^n%vmjUtS<$JmpseSAi~XsdiW#!9P8zbMxWmMRoy@I;R<aQA@jLQ4ynD5mbYv58%T`?M#Ezb8t&60)2uwgz<wnx
=~lH!Elo%ZN_H=Jf$L$KTUzCa|)l1z4CHu1&vK(S8Tb>BY-ZJXvN$TE!Rl5QA|t848eL0%&ieP8VvaXouPL*Y!j*x8Er!EOzFMqt
r;+(w%wv?d~p%9<w{>94l~G<bl@oWsF;XW0zfykAEw}86CtAP^=z`R=n|}VGt(BE<|_N)A6DrD)6NyJIbl*}YNC{iY(=Pkku@f6^
n~@;EWqu;!cX-KuVstdlwMvM5l~aAy6i2@WmdNvrWqpdnWjeI^fa8`9aSOy3oNc@#`bo&h6vL4VY$M20}Kky{3KUh-js3SYMDSz$
m^ZRnM6pP;D#K{KE&lzXE*pY@N<hTP=&lLo=(&LOm-
b#;(*gXjVNaina2!*cRi=%Y=ntYw%6fE=j*tF&_Y&v9gDVwR7Q=xYpsjWtzBNB(Njk>VGD=A{b;GAZROxQj^qVznP!{CsQBUeNsY
}3E4K_NUoq3fo++*ax_*k3`J@r2ZNnI|WBlt%<iqNTvxf9Eu!BY(Hk#-
_DKy2nSSh#<hI6b?c!h}b50)@Jaw`Wy_JQ(7Dq5cQ#i|YC41q3O75R=K%Y8QTdGB2^_;qp%k#8F)XVr15Pn;A#e&WB!m-
fn8%iHCT{3#Ok?Mv{7CTV|$?9FJJXTHK<pr6!08WCUC=(Yc1uv&P~YVlHI64Sr5T$_p7(1-
BB;vjDsoo$^LEDjLe{rlx4<bC2xm!~q`i*UJuhHbBe!@211M6~ZSfMLTRP^saKgL4JWjt)4G2OdQ!xJq^{^~_OrC{7*6Lv$a;8ll
}^3n&J2+`!-Lc;3~wb4bn-!tMML2!e0Lr<f2oJC^GY<yh4Y@%0}v_s1yCy55-8rn$S&-JbvWg!fvwxuLyZ-
7`&*|9*x@iePdv8#VLL`;99gWmeEPbJ{x7l^NEJH$Z0)n+YyA>NZq<DUQ_m%7hP>qj^tYjoh1Kj_SR^2@?5d?X^{&__*gf$CM<LU
oY7O#KBNnnk)Cdup-{@9#-#R_b!{uF-acmvz|#FRI%d|2)*oLrT(<Q972A_8*C-
BN!ZlF1M<hdRDe2Y1^5?!C@ZZxW2jc=EqA&Cx(e?MqC*Ijs1KkFA*&@{VYAj@icL<-
3nymFvHV%1)sC1ofd7j(%pjaI4xFZZoFd{K6iU0|M%K6X`186f`4X(7HJoRv303{ZcM~OSK+2e$o*En=*fxOK^Li@6plg^>hxmjJ
L*A}|cW>(fIZ}veLz5?MzWiMAYq|Bu;iR?a{sEgD2fRn-#8y6c!UDb@jOv5k+{BB`PyxlC(tp~M)KcW-XuoMGntaqU>71PaHg4&l
g<y_bqb$QYo#<Z`50NYu0=Gc;{&_sj<Yn@I6Az2`jsfk=vaDbIF6eaM1(9z3tamK=0XDg>qye@FakEab?|1n{%?b#BoP*b~&i`>6
Jm(8_c%E6+F}D7F);iZx#vp<Iy?j2r-
9zo{53}TJ2}?fB$U~C{h{P^hl=_2D!hlTzp`(M<F<Dlg39t9juK8o!!VBAPZ;QiWdFgfHKyERzE?tcP?G}3AF}o7_*CrM>pg`vhl
v(26;fHg$dXAHL=tTgbr!c55rqXFb<G6K)kfjuzRSW@EIV!<(0j>i<1iQ>9Wuvrai&lge#_=!{fnC;yL=p;x3MDN7?9Ty(uPV7od
i6#3w${j`M2lSfE{SAjIz;sPJIHPpC;~yq!v!&W_8qwK1d{O{jB~cxrHs88=Q<{)&P{!1N`Nxz0rVrMv3^q>9Nb3)LWiL^L+~s-
wfbfVMv9_G1l*R$88r(u3@VegcI`&?XF(&YC02b5)i+4R0r~PPg2`f+J4JRJV7Q*;nVdFb(IASqA*?72YRjfl^uQ!_Hg*oD6IMZv
fg*r{3J%YPX|GECno4Z0NA_pu-<bmV92uc15~PWj#kHbAqMY%I3V+srW|na1avALtR`x~qiEi{IlI8L=KtI%#-
P}XIP3{|40x{WVHk{$tH6%2-
YOhU34Pfjd#22W!zSSaR53u29Cmf*T(w1sH>bk=wp1M+x3BD}6H7bDcLcE(G;Yd!0FWwa~v@F$gZHqhN?`HCRg2_jeO<)j5>gDJH
n)sTSV9EO4XN!07iNyAgFff&B+RJxR`&9DZV&;I12mnU=%H$h}VxK($w>qgaNvF6ZZ9?SeNlG>V)W!XD0bm!sNJ&|O8woJTbw{6~
Rr^z!F1;QjEraOt2erPyo`kfYg1GWubvty`_wm)de;&n5b~n65kRDHc;cUN<Dys69t&>GQt36cSGy68ExH$@$X_umFVF(AyCc@we
49K60{%GT3ujPE#^sjceG*hB=LE|(zKK@%~L_~@5l(1(Zh+hTEh#jJ9Fu!Q>K2Je9=N!ydOex+ODP7wqEqhH@6nGNWtf2&8_(4eH
bSuT~V=*m4ST9GmiF%-<mOq-^f0O*?JFR)$YF?#U(bYzHGA|&g0)0+3uM*vrEUCrDtnxT)qmqo67Lj;=)qheXAo=-
v`Pt6cnqHtN#N9J$<ANO2T&C!<>`1ZQ1UDIGUV-l%vEgF<xhS~R_QJ4(js29J>;K#(W;vP(yQxG~EEe#02<AdN{d3Oc-
F4Z!ZL7KsG163k4S5|n#a7_XiHQj?5}8n>Uyt*=tc3t>A@s+iSHsi!&?s$V6E@_1)XI2UiF8ZbfT{`wsXQUc?I$dRnFRKh$RPgd@
6f<6&ljo!oVXt|tesf@@*+2vJ037!P0Itj8<4LgwtP+P4!u!GUP-t9Af^bD5Txq@!7h_B5X-
z)jn(_@T7|YsK<*E0grppK<nBkXPXK;4|1UfYTJ~-VItNFeSxb&la7{8dp4sXM^W>7dX^{V2-
cDfl0lvv)T9X3A^e8+n<Hkwewy}(EZRny_?6Gx1_)&gA6JWa_&bZ^<aVH_y6#@W>b(-
P8_|`&spkD`**!XsBXM|F%WQPQJI5%vbI1_pN@huxNJ9~kM4U>1n#s>BKaCo?2BYI8ifU=snaU?}_iaM%{&=m=Ec1NdK=~`2`PxX
8ViEMWub@(>(ZmAbKJY{)xnrX$>kM9DiTm??z$!cGyvnZqCIh=ROwjen8BeV@f%xc8_M+F~+dFoS^GL~7}o)>CW<x@taa)xx|&!9
K091_%24-}7>j)5=IJ(dQOm4<&kToG#?(+)=9-|C+{<C51}eZp+NeY2B~4s)*|<&AHI&r$8p-
y1aA8RGh_!A?SItlsliA3Ev@VoW$)f>iicEEFu);`KSu;Y6{4=!yW?MPTOx^#1{oS5qVByH(MieVzaS-
jS%Y>?Y@e00G~b2%w-7{<mJrvBYQl0ssI200dcD
"""

if __name__ == "__main__":
    main()
