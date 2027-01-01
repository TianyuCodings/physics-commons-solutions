#!/usr/bin/env python3
"""
Self-contained offline verification suite for Physics Commons PC-004654:
"Dependence of individual Mode-Coupling Theory approximation errors on
 microscopic dynamics and liquid fragility"

Dependencies: Python 3 standard library + numpy + scipy ONLY (no numba, no network).
Working-directory independent: loads processed data relative to this script's
location (`<script_dir>/data/`), so it runs cleanly from `/tmp` or any directory.
Runtime target: ~50-90 seconds (well under 5 minutes).

Verifies:
  Suite 1: Exact Analytical Theorem 1 & Reviewer Request #3 -- Orthogonal
           kinetic-potential split, exact t=0 sum rule M_tilde^N(0) = 2*I + M_tilde^B(0),
           Sherman-Morrison current-current projection (4*M/(N-1+2*M) -> 2),
           and direct algebraic + numerical verification of the corrected
           density-projection sign in R^B and R^pot (exact orthogonality vs.
           the old wrong sign).
  Suite 2: Exact Analytical Theorem 2 -- Newtonian & Brownian Dyson-Volterra
           equations (scalar & 2x2 unequal-mobility binary matrix), zero-th moment
           conservation, first-moment shift, universal (1-f) beta-plateau
           suppression, late-time crossover, Newtonian undamped (1/2)cos(Omega*t)
           spectral-zero catastrophe, and Wiener-Khinchin destructive-interference
           identity Re M_hat^{pot-pot}(i*Omega) = Re M_hat^{kin-kin}(i*Omega).
  Suite 3: Independent Reproduction of Published Fragility Fits & Tables 1-2 +
           MCT Relaxation-Time Errors from `data/fragility_summary.json`,
           `data/dissection_summary.json`, and all 10 `data/kernels_*.npz` files:
           refits VFT & Arrhenius fragility directly from raw tau_s(T)/tau_0(T),
           independently recomputes sum rules, R_F, R_stat, cancellation factors
           C0_BD / C0_MD, Volterra/GLE inversions, recoil & resonance diagnostics,
           unbiased c^(3) shifts, and full Newtonian + Brownian GLE integrations
           for tau_alpha (sim, MCT(3), MCT(2), and relative errors).
  Suite 4: Live Pure-NumPy/SciPy Matched-Structure MD (NVE) vs. BD (Heun)
           Short-Trajectory Cross-Check Across All Four Models (GCM, WCA, KALJ,
           NTW) + Theorem 3 Continuum Real-Space c^(2)'(r) Convergence Check
           on Live WCA Configurations.
"""

import os
import sys
import json
import math
import time
from concurrent.futures import ProcessPoolExecutor

# Prevent BLAS oversubscription inside multiprocessing workers
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(SCRIPT_DIR, "data")


# =============================================================================
# 1. Pure-NumPy Vectorized Fuchs Split-Midpoint Volterra & GLE Solvers
# =============================================================================

def cum_trapz_1d(t, y):
    out = np.zeros_like(y, dtype=np.float64)
    out[1:] = np.cumsum(0.5 * (t[1:] - t[:-1]) * (y[1:] + y[:-1]))
    return out


def cum_trapz_mat(t, A):
    out = np.zeros_like(A, dtype=np.float64)
    dt = (t[1:] - t[:-1])[:, None, None]
    out[1:] = np.cumsum(0.5 * dt * (A[1:] + A[:-1]), axis=0)
    return out


def interp_mat_vec(u_arr, t, A):
    """Vectorized linear interpolation of (n, Ns, Ns) array A at 1D array u_arr."""
    Ns = A.shape[1]
    out = np.empty((len(u_arr), Ns, Ns), dtype=np.float64)
    for a in range(Ns):
        for b in range(Ns):
            out[:, a, b] = np.interp(u_arr, t, A[:, a, b])
    return out


def solve_volterra_scalar(t, f, w, sign):
    """Solve M(t) = f(t) + sign * int_0^t M(t - tau) w(tau) dtau (Fuchs split)."""
    n = len(t)
    IW = cum_trapz_1d(t, w)
    IM = np.zeros(n)
    M = np.zeros(n)
    M[0] = f[0]
    t_mid = 0.5 * (t[:-1] + t[1:])
    for i in range(1, n):
        ti = t[i]
        m = max(0, min(int(np.searchsorted(t[:i], 0.5 * ti, side="right")) - 1, i - 1))
        s = 0.0
        if m > 0:
            s += float(np.dot(IM[1:m + 1] - IM[:m], np.interp(ti - t_mid[:m], t, w)))
        if i - 1 > m:
            dIW = np.interp(ti - t[m:i - 1], t, IW) - np.interp(ti - t[m + 1:i], t, IW)
            s += float(np.dot(0.5 * (M[m:i - 1] + M[m + 1:i]), dIW))
        dt_last = ti - t[i - 1]
        dIW_last = float(np.interp(dt_last, t, IW))
        s += 0.5 * M[i - 1] * dIW_last
        M[i] = (f[i] + sign * s) / (1.0 - sign * 0.5 * dIW_last)
        IM[i] = IM[i - 1] + 0.5 * dt_last * (M[i - 1] + M[i])
    return M


def solve_gle_brownian_scalar(t, K, S0, Gamma):
    """Solve dF/dt + Gamma*F + int_0^t K(t-tau) F'(tau) dtau = 0, F(0)=S0."""
    n = len(t)
    IK = cum_trapz_1d(t, K)
    IF = np.zeros(n)
    F = np.zeros(n)
    F[0] = S0
    t_mid = 0.5 * (t[:-1] + t[1:])
    for i in range(1, n):
        ti = t[i]
        m = max(0, min(int(np.searchsorted(t[:i], 0.5 * ti, side="right")) - 1, i - 1))
        conv = 0.0
        if m > 0:
            conv += float(np.dot(IF[1:m + 1] - IF[:m], np.interp(ti - t_mid[:m], t, K)))
        if i - 1 > m:
            dIK = np.interp(ti - t[m:i - 1], t, IK) - np.interp(ti - t[m + 1:i], t, IK)
            conv += float(np.dot(0.5 * (F[m:i - 1] + F[m + 1:i]), dIK))
        dt = ti - t[i - 1]
        dIK_last = float(np.interp(dt, t, IK))
        rhs = S0 * (1.0 + IK[i]) - Gamma * (IF[i - 1] + 0.5 * dt * F[i - 1]) - conv - 0.5 * F[i - 1] * dIK_last
        F[i] = rhs / (1.0 + 0.5 * Gamma * dt + 0.5 * dIK_last)
        IF[i] = IF[i - 1] + 0.5 * dt * (F[i - 1] + F[i])
    return F


def solve_gle_newtonian_scalar(t, M, S0, Omega2):
    """Solve F'' + Omega2*F + int_0^t M(t-tau) F'(tau) dtau = 0, F(0)=S0, F'(0)=0."""
    n = len(t)
    IM = cum_trapz_1d(t, M)
    IF = np.zeros(n)
    F = np.zeros(n)
    Fp = np.zeros(n)
    F[0] = S0
    t_mid = 0.5 * (t[:-1] + t[1:])
    for i in range(1, n):
        ti = t[i]
        m = max(0, min(int(np.searchsorted(t[:i], 0.5 * ti, side="right")) - 1, i - 1))
        conv = 0.0
        if m > 0:
            conv += float(np.dot(IF[1:m + 1] - IF[:m], np.interp(ti - t_mid[:m], t, M)))
        if i - 1 > m:
            dIM = np.interp(ti - t[m:i - 1], t, IM) - np.interp(ti - t[m + 1:i], t, IM)
            conv += float(np.dot(0.5 * (F[m:i - 1] + F[m + 1:i]), dIM))
        dt = ti - t[i - 1]
        dIM_last = float(np.interp(dt, t, IM))
        c = 0.5 * Omega2 * dt + 0.5 * dIM_last
        rhs = (2.0 / dt - c) * F[i - 1] + Fp[i - 1] + S0 * IM[i] - Omega2 * IF[i - 1] - conv
        F[i] = rhs / (2.0 / dt + c)
        Fp[i] = (2.0 / dt) * (F[i] - F[i - 1]) - Fp[i - 1]
        IF[i] = IF[i - 1] + 0.5 * dt * (F[i - 1] + F[i])
    return F


def solve_volterra_matrix(t, F_in, W_in, sign):
    """Solve M(t) = F_in(t) + sign * int_0^t M(t-tau) @ W_in(tau) dtau for Ns x Ns matrices."""
    n, Ns, _ = F_in.shape
    IW = cum_trapz_mat(t, W_in)
    IM = np.zeros_like(F_in)
    M = np.zeros_like(F_in)
    M[0] = F_in[0]
    eye = np.eye(Ns)
    t_mid = 0.5 * (t[:-1] + t[1:])
    for i in range(1, n):
        ti = t[i]
        m = max(0, min(int(np.searchsorted(t[:i], 0.5 * ti, side="right")) - 1, i - 1))
        S = np.zeros((Ns, Ns))
        if m > 0:
            Wm = interp_mat_vec(ti - t_mid[:m], t, W_in)
            S += np.einsum("tab,tbc->ac", IM[1:m + 1] - IM[:m], Wm)
        if i - 1 > m:
            dIW = interp_mat_vec(ti - t[m:i - 1], t, IW) - interp_mat_vec(ti - t[m + 1:i], t, IW)
            S += np.einsum("tab,tbc->ac", 0.5 * (M[m:i - 1] + M[m + 1:i]), dIW)
        dt = ti - t[i - 1]
        dIW_last = interp_mat_vec(np.array([dt]), t, IW)[0]
        S += 0.5 * (M[i - 1] @ dIW_last)
        M[i] = (F_in[i] + sign * S) @ np.linalg.inv(eye - sign * 0.5 * dIW_last)
        IM[i] = IM[i - 1] + 0.5 * dt * (M[i - 1] + M[i])
    return M


def solve_gle_brownian_matrix(t, K, S0, H):
    n, Ns, _ = K.shape
    Gamma = H @ np.linalg.inv(S0)
    IK = cum_trapz_mat(t, K)
    IF = np.zeros((n, Ns, Ns))
    F = np.zeros((n, Ns, Ns))
    F[0] = S0
    eye = np.eye(Ns)
    t_mid = 0.5 * (t[:-1] + t[1:])
    for i in range(1, n):
        ti = t[i]
        m = max(0, min(int(np.searchsorted(t[:i], 0.5 * ti, side="right")) - 1, i - 1))
        conv = np.zeros((Ns, Ns))
        if m > 0:
            Km = interp_mat_vec(ti - t_mid[:m], t, K)
            conv += np.einsum("tab,tbc->ac", Km, IF[1:m + 1] - IF[:m])
        if i - 1 > m:
            dIK = interp_mat_vec(ti - t[m:i - 1], t, IK) - interp_mat_vec(ti - t[m + 1:i], t, IK)
            conv += np.einsum("tab,tbc->ac", dIK, 0.5 * (F[m:i - 1] + F[m + 1:i]))
        dt = ti - t[i - 1]
        dIK_last = interp_mat_vec(np.array([dt]), t, IK)[0]
        lhs = eye + 0.5 * dt * Gamma + 0.5 * dIK_last
        rhs = (eye + IK[i]) @ S0 - Gamma @ (IF[i - 1] + 0.5 * dt * F[i - 1]) - conv - 0.5 * (dIK_last @ F[i - 1])
        F[i] = np.linalg.solve(lhs, rhs)
        IF[i] = IF[i - 1] + 0.5 * dt * (F[i - 1] + F[i])
    return F


def solve_gle_newtonian_matrix(t, M, S0, Omega2):
    n, Ns, _ = M.shape
    IM = cum_trapz_mat(t, M)
    IF = np.zeros((n, Ns, Ns))
    F = np.zeros((n, Ns, Ns))
    Fp = np.zeros((n, Ns, Ns))
    F[0] = S0
    eye = np.eye(Ns)
    t_mid = 0.5 * (t[:-1] + t[1:])
    for i in range(1, n):
        ti = t[i]
        m = max(0, min(int(np.searchsorted(t[:i], 0.5 * ti, side="right")) - 1, i - 1))
        conv = np.zeros((Ns, Ns))
        if m > 0:
            Mm = interp_mat_vec(ti - t_mid[:m], t, M)
            conv += np.einsum("tab,tbc->ac", Mm, IF[1:m + 1] - IF[:m])
        if i - 1 > m:
            dIM = interp_mat_vec(ti - t[m:i - 1], t, IM) - interp_mat_vec(ti - t[m + 1:i], t, IM)
            conv += np.einsum("tab,tbc->ac", dIM, 0.5 * (F[m:i - 1] + F[m + 1:i]))
        dt = ti - t[i - 1]
        dIM_last = interp_mat_vec(np.array([dt]), t, IM)[0]
        C = 0.5 * dt * Omega2 + 0.5 * dIM_last
        lhs = (2.0 / dt) * eye + C
        rhs = ((2.0 / dt) * eye - C) @ F[i - 1] + Fp[i - 1] + IM[i] @ S0 - Omega2 @ IF[i - 1] - conv
        F[i] = np.linalg.solve(lhs, rhs)
        Fp[i] = (2.0 / dt) * (F[i] - F[i - 1]) - Fp[i - 1]
        IF[i] = IF[i - 1] + 0.5 * dt * (F[i - 1] + F[i])
    return F


def solve_gle_newtonian_refined(t_in, M_in, S0, Omega2, t_max=None, preserve_short=True, max_unif=2400):
    ev = np.linalg.eigvals(Omega2)
    om_max = float(np.sqrt(max(float(np.max(np.real(ev))), 1e-12)))
    tmax = float(t_in[-1]) if t_max is None else float(t_max)
    dt_target = min(0.10 / om_max, tmax / 280.0)
    n_pts = int(min(max_unif, max(320, math.ceil(tmax / dt_target) + 1)))
    if tmax / n_pts > 0.18 / om_max:
        t_split = min(tmax, 22.0 / om_max)
        t_fine = np.unique(np.concatenate([
            np.linspace(0.0, t_split, 421),
            np.geomspace(t_split, tmax, 500)
        ]))
    else:
        t_fine = np.linspace(0.0, tmax, n_pts)
    if preserve_short:
        t_short_in = t_in[t_in <= min(tmax, float(t_in[min(len(t_in) - 1, 70)]))]
        t_fine = np.unique(np.concatenate([t_short_in, t_fine]))
    M_fine = interp_mat_vec(t_fine, t_in, M_in)
    if tmax > t_in[-1]:
        M_fine[t_fine > t_in[-1]] = 0.0
    F_fine = solve_gle_newtonian_matrix(t_fine, M_fine, S0, Omega2)
    return t_fine, F_fine


def get_tau_e(t, phi):
    target = math.exp(-1.0)
    for i in range(len(phi) - 1):
        if phi[i] >= target > phi[i + 1]:
            return float(t[i] + (t[i + 1] - t[i]) * (phi[i] - target) / (phi[i] - phi[i + 1]))
    if 0.0 < phi[-1] < 0.55:
        i0 = max(0, len(phi) - max(5, len(phi) // 10))
        if phi[i0] > phi[-1] > 0.0:
            rate = math.log(phi[i0] / phi[-1]) / max(t[-1] - t[i0], 1e-12)
            if rate > 0:
                return float(t[-1] + math.log(phi[-1] / target) / rate)
    return float("nan")


# =============================================================================
# 2. Suite 1: Theorem 1 & Request #3 (Density-Projection Sign & Orthogonality)
# =============================================================================

def run_suite_1():
    print("\n" + "=" * 78)
    print("SUITE 1: Theorem 1 & Request #3 -- Kinetic-Potential Split & Exact Orthogonality")
    print("=" * 78)
    rng = np.random.default_rng(202601)

    # 1a. Exact kinetic-stress variance and orthogonality to R_pot and density pairs
    N = 128
    L = 5.126
    k = 2.0 * np.pi * 6.0 / L
    q = 2.0 * np.pi * 2.0 / L
    T = 1.35
    mass = 0.85
    vth2 = T / mass
    pos = rng.uniform(0.0, L, (N, 3))
    Fz = np.sin(2.0 * np.pi * pos[:, 2] / L) + 0.7 * np.cos(4.0 * np.pi * pos[:, 0] / L)
    Fz -= Fz.mean()
    ek = np.exp(1j * k * pos[:, 2])
    eq = np.exp(1j * q * pos[:, 2])
    ekmq = np.exp(1j * (k - q) * pos[:, 2])
    R_pot = np.sum((Fz / mass) * ek)
    rho_pair = np.sum(eq) * np.sum(ekmq)

    n_vel = 40000
    vz = rng.normal(0.0, math.sqrt(vth2), (n_vel, N))
    R_kin = 1j * k * ((vz * vz - vth2) @ ek)
    norm_kin = np.mean(np.abs(R_kin) ** 2) / (N * (k ** 2) * (vth2 ** 2))
    cross_pot = np.abs(np.mean(np.conj(R_kin) * R_pot)) / (math.sqrt(N) * k * vth2 * abs(R_pot))
    cross_pair = np.abs(np.mean(np.conj(R_kin) * rho_pair)) / (math.sqrt(N) * k * vth2 * abs(rho_pair))
    print(f"  [1a] <|R_kin|^2> / (N k^2 v_th^4) = {norm_kin:.5f} (exact: 2.00000)")
    print(f"       |<R_kin* R_pot>| (norm)      = {cross_pot:.5f} (exact: 0)")
    print(f"       |<R_kin* rho_q rho_k-q>|     = {cross_pair:.5f} (exact: 0)")
    assert abs(norm_kin - 2.0) < 0.025
    assert cross_pot < 0.02
    assert cross_pair < 0.02

    # 1b. Exact Sherman-Morrison inversion of current-current Gram matrix
    N_test = 64
    print("  [1b] Sherman-Morrison current-current projection (N=64, M modes):")
    for M_modes in [16, 128, 1024, 8192]:
        proj_exact = 4.0 * M_modes / (N_test - 1.0 + 2.0 * M_modes)
        proj_diag = 4.0 * M_modes / (N_test - 1.0)
        if M_modes <= 128:
            G = N_test * (N_test - 1.0) * np.eye(M_modes) + 2.0 * N_test * np.ones((M_modes, M_modes))
            v = 2.0 * N_test * np.ones(M_modes)
            proj_num = float(v @ np.linalg.solve(G, v)) / N_test
            assert abs(proj_num - proj_exact) < 1e-12
        print(f"       M={M_modes:4d}: exact (1/N) v^T G^-1 v = {proj_exact:.5f} (-> 2.00000) | naive diag = {proj_diag:.2f} (diverges!)")
    assert abs(4.0 * 8192 / (N_test - 1.0 + 2.0 * 8192) - 2.0) < 0.01

    # 1c. Reviewer Request #3: Exact algebraic Yvon identity & proportionality check
    # For arbitrary Ns-component S(k) != diag(x), Yvon's theorem gives:
    #   <rho_k^{d*} sum_{j in a} (k_hat . beta F_j) e^{ik.r_j}> / N = -i*k*(S^{da} - x_a delta^{da}).
    # Check both single-species (S = 2.8 != 1) and binary unequal-mass mixture!
    print("  [1c] Request #3 exact Yvon orthogonality & proportionality check (corrected vs. old wrong sign):")
    for label, S_mat, x_vec, D_vec, m_vec in [
        ("1-comp (S=2.8)", np.array([[2.8]]), np.array([1.0]), np.array([1.2]), np.array([1.0])),
        ("2-comp (NTW-like)", np.array([[0.42, -0.25], [-0.25, 0.78]]), np.array([1.0 / 3.0, 2.0 / 3.0]),
         np.array([0.8, 0.8 / 0.57]), np.array([1.0, 0.57])),
    ]:
        Ns_t = len(x_vec)
        k_t = 6.5
        T_t = 0.8
        vth2_t = T_t / m_vec
        S_inv_t = np.linalg.inv(S_mat)
        # <rho^{d*} * (sum_{j in a} (k_hat . beta F_j) e^{ik.r_j})> / N = -i k (S^{da} - x_a delta^{da})
        C_yvon = -1j * k_t * (S_mat - np.diag(x_vec))  # index (d, a)
        # Corrected Brownian R^B_a = i k D_a F_mode_a - k^2 D_a sum_g [delta_{ag} - x_a S^{-1}_{ag}] rho_g
        P_B_corr = -(k_t ** 2) * D_vec[:, None] * (np.eye(Ns_t) - x_vec[:, None] * S_inv_t)
        # Old wrong sign had +k^2 D_a [delta_{ag} - x_a S^{-1}_{ag}] rho_g
        P_B_old = -P_B_corr
        # <rho^{d*} R^B_a> / N = (i k D_a) C_yvon[d, a] + sum_g S[d, g] P_B[a, g]
        ov_B_corr = (1j * k_t * D_vec[None, :]) * C_yvon + S_mat @ P_B_corr.T
        ov_B_old = (1j * k_t * D_vec[None, :]) * C_yvon + S_mat @ P_B_old.T

        # Corrected Newtonian R^pot_a = vth2_a F_mode_a + i k vth2_a sum_g [delta_{ag} - x_a S^{-1}_{ag}] rho_g
        P_N_corr = +1j * k_t * vth2_t[:, None] * (np.eye(Ns_t) - x_vec[:, None] * S_inv_t)
        P_N_old = -P_N_corr
        ov_N_corr = vth2_t[None, :] * C_yvon + S_mat @ P_N_corr.T
        ov_N_old = vth2_t[None, :] * C_yvon + S_mat @ P_N_old.T

        # Exact proportionality: R^pot_a = (vth2_a / (i k D_a)) * R^B_a
        prop_err = float(np.max(np.abs(P_N_corr - (vth2_t / (1j * k_t * D_vec))[:, None] * P_B_corr)))
        err_B_corr = float(np.max(np.abs(ov_B_corr)))
        err_B_old = float(np.max(np.abs(ov_B_old)))
        err_N_corr = float(np.max(np.abs(ov_N_corr)))
        err_N_old = float(np.max(np.abs(ov_N_old)))
        print(f"       {label:18s}: |<rho* R^B>| corr={err_B_corr:.2e} vs old={err_B_old:.2f} | "
              f"|<rho* R^pot>| corr={err_N_corr:.2e} vs old={err_N_old:.2f} | prop_err={prop_err:.2e}")
        assert err_B_corr < 1e-12 and err_N_corr < 1e-12 and prop_err < 1e-12
        assert err_B_old > 1.0 and err_N_old > 1.0

    print("  [PASS] Suite 1 verified!")


# =============================================================================
# 3. Suite 2: Theorem 2 (Ideal Gas, Two-Step Supercooled, 2x2 Binary, Resonance)
# =============================================================================

def run_suite_2():
    print("\n" + "=" * 78)
    print("SUITE 2: Theorem 2 -- Volterra, Moment Conservation, Plateau & Resonance")
    print("=" * 78)

    # --- 2a. Ideal Gas Newtonian Exact Benchmark ---
    Omega = 2.5
    Omega2 = Omega * Omega
    t = np.linspace(0.0, 14.0, 701)
    tau = Omega * t
    F_ig = np.exp(-0.5 * tau * tau)
    M_un_ig = Omega2 * (2.0 - 4.0 * tau * tau + tau ** 4) * F_ig
    W_ig = Omega * (-2.0 * tau + tau ** 3) * F_ig
    int_W_ig = float(np.trapezoid(W_ig, t))
    M_ex_ig = solve_volterra_scalar(t, M_un_ig, W_ig, sign=-1.0)
    F_rec_ig = solve_gle_newtonian_scalar(t, M_ex_ig, 1.0, Omega2)
    F_un_ig = solve_gle_newtonian_scalar(t, M_un_ig, 1.0, Omega2)

    I_ex_ig = float(np.trapezoid(M_ex_ig, t))
    I_un_ig = float(np.trapezoid(M_un_ig, t))
    I_exact_analytic = math.sqrt(0.5 * math.pi) * Omega
    err_rec_ig = float(np.max(np.abs(F_rec_ig - F_ig)))
    mask_tail = t >= 6.0
    res_err = float(np.sqrt(np.mean((F_un_ig[mask_tail] - 0.5 * np.cos(Omega * t[mask_tail])) ** 2)))
    res_amp = float(np.max(np.abs(F_un_ig[mask_tail])))
    Re_M_un_Omega = float(np.trapezoid(M_un_ig * np.cos(Omega * t), t))

    print(f"  [2a] Ideal gas (Omega={Omega}):")
    print(f"       M^N(0)/Omega^2 = {M_ex_ig[0]/Omega2:.6f} (exact: 2.000000), max|F_rec - F_ig| = {err_rec_ig:.2e}")
    print(f"       int W^N dt = {int_W_ig:+.2e} | int M_un dt = {I_un_ig:.5f} vs int M_ex dt = {I_ex_ig:.5f} (exact: {I_exact_analytic:.5f})")
    print(f"       Re M_hat_L(i*Omega) = {Re_M_un_Omega:+.2e} | tail amp={res_amp:.5f} (exact: 0.50000), RMSE={res_err:.2e}")
    assert abs(M_ex_ig[0] / Omega2 - 2.0) < 1e-12
    assert err_rec_ig < 2e-3
    assert abs(I_un_ig / I_ex_ig - 1.0) < 1e-3
    assert abs(I_ex_ig / I_exact_analytic - 1.0) < 1e-3
    assert abs(Re_M_un_Omega) < 1e-4
    assert abs(res_amp - 0.5) < 0.005 and res_err < 5e-3

    # --- 2b-BD: Supercooled Two-Step Brownian Correlator ---
    f_plat = 0.75
    tau_s = 0.02
    tau_a = 20.0
    t_bd = np.unique(np.concatenate([np.linspace(0.0, 0.25, 201), np.geomspace(0.25, 160.0, 400)]))
    phi_b = (1.0 - f_plat) * np.exp(-t_bd / tau_s) + f_plat * np.exp(-t_bd / tau_a)
    dphi_b = -(1.0 - f_plat) / tau_s * np.exp(-t_bd / tau_s) - f_plat / tau_a * np.exp(-t_bd / tau_a)
    ddphi_b = (1.0 - f_plat) / (tau_s ** 2) * np.exp(-t_bd / tau_s) + f_plat / (tau_a ** 2) * np.exp(-t_bd / tau_a)
    Gamma = -dphi_b[0]
    K_un_b = (ddphi_b + 2.0 * Gamma * dphi_b + (Gamma ** 2) * phi_b) / Gamma
    W_b = (ddphi_b + Gamma * dphi_b) / Gamma
    K_ex_b = solve_volterra_scalar(t_bd, K_un_b, W_b, sign=+1.0)
    F_rec_b = solve_gle_brownian_scalar(t_bd, K_ex_b, 1.0, Gamma)
    F_un_b = solve_gle_brownian_scalar(t_bd, K_un_b, 1.0, Gamma)

    ip = int(np.argmin(np.abs(t_bd - 0.22)))
    t_p = t_bd[ip]
    ratio_plat_b = K_un_b[ip] / K_ex_b[ip]
    ratio_exact_b = (1.0 - f_plat) * math.exp((f_plat / (1.0 - f_plat)) * (t_p / tau_a))
    ip_f = int(np.argmin(np.abs(t_bd - 0.60)))
    f_un_b_meas = F_un_b[ip_f]
    f_un_theory = f_plat / (1.0 + f_plat)
    I_K_ex = float(np.trapezoid(K_ex_b, t_bd))
    I_K_un = float(np.trapezoid(K_un_b, t_bd))
    tau_M_ex = float(np.trapezoid(t_bd * K_ex_b, t_bd)) / I_K_ex
    tau_M_un = float(np.trapezoid(t_bd * K_un_b, t_bd)) / I_K_un
    tau_F_b = float(np.trapezoid(phi_b, t_bd))
    dtau_theory_b = tau_F_b - 1.0 / Gamma
    t_cross_theory = ((1.0 - f_plat) / f_plat) * math.log(1.0 / (1.0 - f_plat)) * tau_a
    ic_after = int(np.argmin(np.abs(t_bd - 1.5 * t_cross_theory)))

    print(f"  [2b-BD] Supercooled two-step Brownian (f={f_plat}, tau_a/tau_s={tau_a/tau_s:.0f}):")
    print(f"          GLE err={np.max(np.abs(F_rec_b - phi_b)):.2e} | int K_un/K_ex={I_K_un/I_K_ex:.5f} | dtau_M={tau_M_un-tau_M_ex:.3f} (exact {dtau_theory_b:.3f})")
    print(f"          Plateau K_un/K_ex={ratio_plat_b:.4f} (exact {ratio_exact_b:.4f}) | F_un={f_un_b_meas:.4f} (f/(1+f)={f_un_theory:.4f}) | cross={K_un_b[ic_after]/K_ex_b[ic_after]:.2f}>1")
    assert np.max(np.abs(F_rec_b - phi_b)) < 3e-3
    assert abs(I_K_un / I_K_ex - 1.0) < 0.01
    assert abs((tau_M_un - tau_M_ex) / dtau_theory_b - 1.0) < 0.02
    assert abs(ratio_plat_b - ratio_exact_b) < 0.01
    assert abs(f_un_b_meas - f_un_theory) < 0.02
    assert K_un_b[ic_after] > 1.3 * K_ex_b[ic_after]

    # --- 2b-MD: Supercooled Two-Step Newtonian Correlator (exact 4x4 state-space ODE) ---
    f_n = 0.75; Omega_n = 2.0; Omega2_n = Omega_n ** 2
    tau_s_n = 0.08; ta_n = 40.0; tau_M_n = (1.0 - f_n) * ta_n
    A_s = 50.0; A_p = Omega2_n * f_n / (1.0 - f_n)
    J_ode = np.array([
        [0.0, 1.0, 0.0, 0.0],
        [-Omega2_n, 0.0, -1.0, -1.0],
        [0.0, A_s, -1.0 / tau_s_n, 0.0],
        [0.0, A_p, 0.0, -1.0 / tau_M_n],
    ])
    ev_n, V_n = np.linalg.eig(J_ode)
    c_n = np.linalg.solve(V_n, np.array([1.0, 0.0, 0.0, 0.0]))
    JV_n = J_ode @ V_n
    w_kn = ((JV_n[2, :] + JV_n[3, :]) / Omega2_n) * c_n

    def eval_ode_n(t_arr):
        Y = np.real(V_n @ (c_n[:, None] * np.exp(ev_n[:, None] * t_arr[None, :])))
        dY = np.real(J_ode @ Y)
        phi = Y[0]
        W = (dY[2] + dY[3]) / Omega2_n
        M_ex = A_s * np.exp(-t_arr / tau_s_n) + A_p * np.exp(-t_arr / tau_M_n)
        conv = np.zeros_like(t_arr)
        for A_i, a_i in [(A_s, 1.0 / tau_s_n), (A_p, 1.0 / tau_M_n)]:
            conv += np.real(np.sum(
                (A_i * w_kn / (ev_n + a_i))[:, None]
                * (np.exp(ev_n[:, None] * t_arr[None, :]) - np.exp(-a_i * t_arr[None, :])),
                axis=0
            ))
        return phi, M_ex, W, M_ex + conv

    t_mom = np.linspace(0.0, 320.0, 32001)
    phi_m, Mex_m, _, Mun_m = eval_ode_n(t_mom)
    I_M_ex_n = float(np.trapezoid(Mex_m, t_mom))
    I_M_un_n = float(np.trapezoid(Mun_m, t_mom))
    tau_Mn_ex = float(np.trapezoid(t_mom * Mex_m, t_mom)) / I_M_ex_n
    tau_Mn_un = float(np.trapezoid(t_mom * Mun_m, t_mom)) / I_M_un_n
    tau_Fn = float(np.trapezoid(phi_m, t_mom))

    t_md80 = np.unique(np.concatenate([np.linspace(0.0, 1.0, 101), np.linspace(1.0, 45.0, 881)]))
    phi_n, M_ex_true, W_n, M_un_n = eval_ode_n(t_md80)
    M_ex_n = solve_volterra_scalar(t_md80, M_un_n, W_n, sign=-1.0)
    F_rec_n = solve_gle_newtonian_scalar(t_md80, M_ex_n, 1.0, Omega2_n)
    F_un_n = solve_gle_newtonian_scalar(t_md80, M_un_n, 1.0, Omega2_n)

    ip_n = int(np.argmin(np.abs(t_md80 - 2.0)))
    t_pn = t_md80[ip_n]
    ratio_plat_n = M_un_n[ip_n] / M_ex_n[ip_n]
    ratio_exact_n = (1.0 - f_n) * math.exp((f_n / (1.0 - f_n)) * (t_pn / ta_n))
    tail_mask = t_md80 >= 25.0
    t_tail = t_md80[tail_mask]
    X_fit = np.column_stack([np.ones_like(t_tail), t_tail, np.cos(Omega_n * t_tail), np.sin(Omega_n * t_tail)])
    beta_fit, _, _, _ = np.linalg.lstsq(X_fit, F_un_n[tail_mask], rcond=None)
    res_amp_n = math.hypot(beta_fit[2], beta_fit[3])

    print(f"  [2b-MD] Supercooled two-step Newtonian (f={f_n}, Omega={Omega_n:.2f}, tau_a={ta_n:.1f}):")
    print(f"          Volterra err={np.max(np.abs(M_ex_n - M_ex_true))/M_ex_true[0]:.2e} | int M_un/M_ex={I_M_un_n/I_M_ex_n:.5f} | dtau_M={tau_Mn_un-tau_Mn_ex:.2f} (exact {tau_Fn:.2f})")
    print(f"          Plateau M_un/M_ex={ratio_plat_n:.4f} (exact {ratio_exact_n:.4f}) | resonance amp={res_amp_n:.4f} (exact 0.5000)")
    assert np.max(np.abs(F_rec_n - phi_n)) < 5e-3
    assert abs(I_M_un_n / I_M_ex_n - 1.0) < 0.005
    assert abs((tau_Mn_un - tau_Mn_ex) / tau_Fn - 1.0) < 0.02
    assert abs(ratio_plat_n - ratio_exact_n) < 0.015
    assert abs(res_amp_n - 0.5) < 0.03

    # --- 2c. 2x2 Unequal-Mobility Binary Matrix Volterra ---
    S2 = np.array([[0.85, -0.22], [-0.22, 0.72]])
    H2 = np.diag([1.0, 0.57])
    evals_S, evecs_S = np.linalg.eigh(S2)
    S_sqrt = evecs_S @ np.diag(np.sqrt(evals_S)) @ evecs_S.T
    S_isqrt = evecs_S @ np.diag(1.0 / np.sqrt(evals_S)) @ evecs_S.T
    gammas, Q = np.linalg.eigh(S_isqrt @ H2 @ S_isqrt)
    f_modes = np.array([0.72, 0.58]); tau_a_modes = np.array([8.0, 5.0])
    tau_s_modes = (1.0 - f_modes) / (gammas - f_modes / tau_a_modes)
    t_mat = np.unique(np.concatenate([np.linspace(0.0, 1.5, 121), np.geomspace(1.5, 60.0, 160)]))
    F2 = np.zeros((len(t_mat), 2, 2)); dF2 = np.zeros_like(F2); ddF2 = np.zeros_like(F2)
    for m_idx in range(2):
        fm, tsm, tam = f_modes[m_idx], tau_s_modes[m_idx], tau_a_modes[m_idx]
        pm = (1.0 - fm) * np.exp(-t_mat / tsm) + fm * np.exp(-t_mat / tam)
        dp = -(1.0 - fm) / tsm * np.exp(-t_mat / tsm) - fm / tam * np.exp(-t_mat / tam)
        ddp = (1.0 - fm) / (tsm ** 2) * np.exp(-t_mat / tsm) + fm / (tam ** 2) * np.exp(-t_mat / tam)
        vec = S_sqrt @ Q[:, m_idx]
        P_m = np.outer(vec, vec)
        F2 += pm[:, None, None] * P_m[None, :, :]
        dF2 += dp[:, None, None] * P_m[None, :, :]
        ddF2 += ddp[:, None, None] * P_m[None, :, :]
    S2_inv = np.linalg.inv(S2); H2_inv = np.linalg.inv(H2)
    Gamma_L = H2 @ S2_inv; Gamma_R = S2_inv @ H2
    K_un_2 = np.einsum("tac,cb->tab", ddF2 + np.einsum("ac,tcb->tab", Gamma_L, dF2)
                       + np.einsum("tac,cb->tab", dF2, Gamma_R)
                       + np.einsum("ac,tcd,db->tab", Gamma_L, F2, Gamma_R), H2_inv)
    W_2 = np.einsum("tac,cb->tab", ddF2 + np.einsum("tac,cb->tab", dF2, Gamma_R), H2_inv)
    K_ex_2 = solve_volterra_matrix(t_mat, K_un_2, W_2, sign=+1.0)
    F_rec_2 = solve_gle_brownian_matrix(t_mat, K_ex_2, S2, H2)
    I_un_2 = np.trapezoid(K_un_2, t_mat, axis=0)
    I_ex_2 = np.trapezoid(K_ex_2, t_mat, axis=0)
    err_rec_2 = float(np.max(np.abs(F_rec_2 - F2)))
    err_mom_2 = float(np.max(np.abs(I_un_2 - I_ex_2)) / np.max(np.abs(I_ex_2)))
    print(f"  [2c] 2x2 unequal-mobility binary matrix: max|F_rec-F|={err_rec_2:.2e}, 0th-moment diff={err_mom_2:.2e}")
    assert err_rec_2 < 3e-3 and err_mom_2 < 0.01

    # --- 2d. Wiener-Khinchin Destructive Interference Identity at omega = Omega ---
    rng = np.random.default_rng(202602)
    N_t = 4096; dt_s = 0.05
    freqs = 2.0 * np.pi * np.fft.rfftfreq(N_t, d=dt_s)
    k_om = 48; Om_d = freqs[k_om]
    rho_hat = (rng.normal(size=len(freqs)) + 1j * rng.normal(size=len(freqs))) / (1.0 + (freqs / 1.5) ** 4)
    R_N_hat = (Om_d ** 2 - freqs ** 2) * rho_hat
    R_kin_hat = (rng.normal(size=len(freqs)) + 1j * rng.normal(size=len(freqs))) / (1.0 + (freqs / 3.0) ** 2)
    R_pot_hat = R_N_hat - R_kin_hat
    P_N = np.abs(R_N_hat[k_om]) ** 2
    P_pot = np.abs(R_pot_hat[k_om]) ** 2
    P_kin = np.abs(R_kin_hat[k_om]) ** 2
    P_kp = float(np.real(np.conj(R_kin_hat[k_om]) * R_pot_hat[k_om]))
    print(f"  [2d] Wiener-Khinchin at omega=Omega: S_NN={P_N:.2e}, S_pp={P_pot:.6f}, S_kk={P_kin:.6f}, -Re S_kp={-P_kp:.6f}")
    assert P_N < 1e-24 and abs(P_pot - P_kin) / P_kin < 1e-12 and abs(P_kp + P_kin) / P_kin < 1e-12
    print("  [PASS] Suite 2 verified!")


# =============================================================================
# 4. Suite 3: Independent Verification of Processed Fragility & Dissection Data
# =============================================================================

def refit_vft_and_arrhenius(T_arr, y_arr, n_below=5):
    T = np.asarray(T_arr, dtype=np.float64)
    y = np.asarray(y_arr, dtype=np.float64)
    order = np.argsort(-T)
    T = T[order]; y = y[order]
    lny = np.log(y)

    def do_vft(Ts, lnys):
        Tmin = float(np.min(Ts))
        best = None
        for t0_frac in np.linspace(0.002, 0.90, 450):
            T0 = t0_frac * Tmin
            z = 1.0 / (Ts / T0 - 1.0)
            A = np.column_stack([np.ones_like(z), z])
            coef, _, _, _ = np.linalg.lstsq(A, lnys, rcond=None)
            ln_inf, inv_K = float(coef[0]), float(coef[1])
            if inv_K <= 0.0:
                continue
            rss = float(np.sum((ln_inf + inv_K * z - lnys) ** 2))
            if best is None or rss < best[0]:
                best = (rss, ln_inf, 1.0 / inv_K, T0)
        _, ln_inf0, K0, T00 = best
        sol = least_squares(lambda p: (p[0] + 1.0 / (p[1] * (Ts / p[2] - 1.0))) - lnys,
                            [ln_inf0, K0, T00],
                            bounds=([-20.0, 1e-4, 1e-8], [20.0, 10.0, 0.97 * Tmin]))
        li, K, T0 = [float(v) for v in sol.x]
        return {"ln_yinf": li, "K_VFT": K, "T0": T0, "rmse_ln": float(np.sqrt(np.mean(sol.fun ** 2)))}

    vft_all = do_vft(T, lny)
    vft_low = do_vft(T[-n_below:], lny[-n_below:])
    invT = 1.0 / T
    E_high = float(np.polyfit(invT[:3], lny[:3], 1)[0])
    E_low = float(np.polyfit(invT[-3:], lny[-3:], 1)[0])
    ln50 = math.log(50.0)
    if float(np.max(y)) >= 50.0 and float(np.min(y)) <= 50.0:
        T_50 = float(1.0 / np.interp(ln50, lny, invT))
    else:
        T_50 = float(vft_all["T0"] * (1.0 + 1.0 / (vft_all["K_VFT"] * max(ln50 - vft_all["ln_yinf"], 0.1))))
    return {
        "vft_all": vft_all, "vft_below_onset": vft_low,
        "E_high": E_high, "E_low": E_low, "E_low_over_E_high": E_low / E_high,
        "T_50": T_50,
        "T0_over_T50_all": vft_all["T0"] / T_50,
        "T0_over_T50_low": vft_low["T0"] / T_50,
    }


def clean_bd_psd(M_k, x):
    out = np.zeros_like(M_k)
    sqx = np.sqrt(x)
    for it in range(M_k.shape[0]):
        Ms = M_k[it] * (sqx[None, :] / sqx[:, None])
        Ms = 0.5 * (Ms + Ms.T)
        ev, V = np.linalg.eigh(Ms)
        ev = np.maximum(ev, 0.0)
        out[it] = (V @ np.diag(ev) @ V.T) * (sqx[:, None] / sqx[None, :])
    return out


def run_suite_3_data_audit():
    print("\n" + "=" * 78)
    print("SUITE 3: Independent Recomputation of Fragility & Tables 1-2 from data/")
    print("=" * 78)

    # --- 3a. Fragility Table Independent Refit ---
    frag_path = os.path.join(DATA_DIR, "fragility_summary.json")
    assert os.path.exists(frag_path), f"Missing {frag_path}"
    frag = json.load(open(frag_path))
    print("  [3a] Fragility calibration refit from raw (T, tau_s, tau_0) in data/fragility_summary.json:")
    print(f"       {'Model':6s} {'rho':5s} {'T_range':19s} {'tau_s/tau_0':13s} {'K_all':7s} {'K_low':7s} {'T0/T50(a/l)':12s} {'El/Eh':6s}")
    K_all = {}; K_low = {}; ratio_T0 = {}
    for mname in ["NTW", "KALJ", "GCM"]:
        md = frag["models"][mname]
        st = md["states"]
        T_arr = [s["T"] for s in st]
        y_arr = [s["tau_s"] / s["tau_0"] for s in st]
        # Verify tau_s_over_tau_0 matches tau_s / tau_0
        for s, y in zip(st, y_arr):
            assert abs(y - s["tau_s_over_tau_0"]) < 1e-9
        refit = refit_vft_and_arrhenius(T_arr, y_arr, n_below=5)
        saved = md["fits"]
        assert abs(refit["vft_all"]["K_VFT"] - saved["vft_all"]["K_VFT"]) < 1e-4
        assert abs(refit["vft_below_onset"]["K_VFT"] - saved["vft_below_onset"]["K_VFT"]) < 1e-4
        assert abs(refit["E_low_over_E_high"] - saved["E_low_over_E_high"]) < 1e-6
        assert abs(refit["T_50"] - saved["T_50"]) / saved["T_50"] < 1e-4
        K_all[mname] = refit["vft_all"]["K_VFT"]
        K_low[mname] = refit["vft_below_onset"]["K_VFT"]
        ratio_T0[mname] = refit["T0_over_T50_low"]
        print(f"       {mname:6s} {md['rho']:5.3f} {T_arr[0]:.2e}->{T_arr[-1]:.2e}  "
              f"{y_arr[0]:5.2f}->{y_arr[-1]:6.1f}  {K_all[mname]:7.3f} {K_low[mname]:7.3f} "
              f"{refit['T0_over_T50_all']:5.3f}/{refit['T0_over_T50_low']:5.3f}  {refit['E_low_over_E_high']:6.2f}")

    assert K_all["NTW"] < K_all["KALJ"] < K_all["GCM"], "VFT(all) fragility ordering violated!"
    assert K_low["NTW"] < K_low["KALJ"] < K_low["GCM"], "VFT(below-onset) fragility ordering violated!"
    assert ratio_T0["NTW"] < ratio_T0["KALJ"] < ratio_T0["GCM"], "T0/T50 fragility ordering violated!"
    assert 0.05 < K_low["NTW"] < 0.12 and 0.07 < K_all["NTW"] < 0.14, "NTW should bracket Coslovich-Pastore K=0.09"
    print("       Fragility hierarchy verified: NTW (strong) < KALJ (fragile) < GCM (ultra-fragile).")

    # --- 3b. Independent Recomputation of ALL 10 Dissection States from kernels_*.npz ---
    diss_path = os.path.join(DATA_DIR, "dissection_summary.json")
    assert os.path.exists(diss_path), f"Missing {diss_path}"
    states = json.load(open(diss_path))["states"]
    assert len(states) == 10, f"Expected 10 dissection states, got {len(states)}"

    print("\n  [3b] Independent recomputation of Tables 1-2 & MCT tau_alpha errors from all 10 kernels_*.npz:")
    print(f"       {'Key':14s} {'MD0':6s} {'BD0':6s} {'srErr':6s} {'orthMD':7s} {'oldMD':6s} {'RF0':5s} {'Rstat':6s} {'C0_BD':6s} | "
          f"{'tauMD(s->m3->m2)':21s} {'errMD':7s} | {'tauBD(s->m3->m2)':21s} {'errBD':7s} | {'c3_tM/B':13s}")

    by_key = {}
    for r in states:
        key = r["key"]
        npz_path = os.path.join(DATA_DIR, f"kernels_{key}.npz")
        assert os.path.exists(npz_path), f"Missing {npz_path}"
        d = np.load(npz_path)
        k_mean, T, rho, N, Ns, mid, rc_gcm = d["meta"]
        Ns = int(Ns)
        x = d["x"]; masses = d["masses"]; zetas = d["zetas"]
        vth2 = T / masses; D_sp = T / zetas
        S_md = d["S_k_md"]; S_bd = d["S_k_bd"]
        t_md_s = d["t_md_short"]; t_md_f = d["t_md_full"]
        t_bd_s = d["t_bd_short"]; t_bd_f = d["t_bd_full"]

        # 1) Matched structure & real-space Theorem 3 force ratio R_F
        g_rmse = float(np.sqrt(np.mean((d["g_md"] - d["g_bd"]) ** 2)))
        S_match = float(np.max(np.abs(S_md - S_bd)))
        assert abs(g_rmse - r["g_rmse"]) < 1e-6 and g_rmse < 0.04
        assert abs(S_match - r["S_match"]) < 1e-6
        r_grid = d["r_grid"]; g_all = d["g_all"]
        c2p_r = d["c2p_on_r"]; bare_r = d["bare_on_r"]
        num0 = den0 = 0.0
        for b in range(Ns):
            num0 += x[b] * float(np.trapezoid(r_grid ** 2 * g_all[0, b] * (c2p_r[0, b] ** 2), r_grid))
            den0 += x[b] * float(np.trapezoid(r_grid ** 2 * g_all[0, b] * (bare_r[0, b] ** 2), r_grid))
        R_F_0 = num0 / max(den0, 1e-12)
        assert abs(R_F_0 - r["R_F_0"]) / r["R_F_0"] < 1e-4

        # 2) Exact t=0 sum rule & Request #3 orthogonality & cancellation factor checks
        mB0_npz = float(d["Mun_bd_short"][0, 0, 0])
        mN0_npz = float(d["Mun_md_short"][0, 0, 0])
        mmct2_0 = float(d["Mmct2_md"][0, 0, 0])
        mmct3_0 = float(d["Mmct3_md"][0, 0, 0])
        assert abs(mB0_npz - r["mB0"]) / r["mB0"] < 1e-6
        assert abs(mN0_npz - r["mN0"]) / r["mN0"] < 0.025  # short vs full 0-lag ensemble sampling
        assert abs(mmct2_0 - r["mmct2_0"]) / r["mmct2_0"] < 1e-6
        assert abs(mmct3_0 - r["mmct3_0"]) / r["mmct3_0"] < 1e-6
        sr_err = abs(r["mN0"] - (2.0 + r["mB0"])) / r["mN0"]
        assert abs(sr_err - r["sum_rule_rel_err"]) < 1e-9
        assert sr_err < 0.03, f"{key}: t=0 sum rule error {100*sr_err:.2f}% exceeds 3%!"
        assert r["orth_ana_md"] < 0.01 and r["orth_ana_bd"] < 0.035 and r["orth_old_md"] > 0.25

        e_stat_bd = (r["moff0"] - r["mB0"]) / r["mB0"]
        e_diag_bd = (mmct2_0 - r["moff0"]) / r["mB0"]
        e_net_bd = (mmct2_0 - r["mB0"]) / r["mB0"]
        C0_bd = (abs(e_stat_bd) + abs(e_diag_bd)) / max(abs(e_net_bd), 1e-12)
        assert abs(C0_bd - r["C0_bd"]) / r["C0_bd"] < 1e-6
        assert abs(r["moff0"] / r["mp0"] - r["R_stat"]) < 1e-6

        # 3) Exact matrix Volterra inversion & GLE recovery on short MD and BD grids
        scale_md = (k_mean * k_mean * vth2)[None, :, None]
        scale_bd = (k_mean * k_mean * D_sp)[None, :, None]
        Omega2 = (k_mean * k_mean) * np.diag(x * vth2) @ np.linalg.inv(S_md)
        H_mat = np.diag((k_mean * k_mean) * x * D_sp)
        M_ex_ms = solve_volterra_matrix(t_md_s, d["Mun_md_short"] * scale_md, d["W_md_short"], sign=-1.0)
        M_ex_bs = solve_volterra_matrix(t_bd_s, d["Mun_bd_short"] * scale_bd, d["W_bd_short"], sign=+1.0)
        F_rec_ms = solve_gle_newtonian_matrix(t_md_s, M_ex_ms, S_md, Omega2)
        F_rec_bs = solve_gle_brownian_matrix(t_bd_s, M_ex_bs, S_bd, H_mat)
        gle_md = float(np.max(np.abs(F_rec_ms - d["F_md_short"])) / np.max(np.abs(S_md)))
        gle_bd = float(np.max(np.abs(F_rec_bs - d["F_bd_short"])) / np.max(np.abs(S_bd)))
        assert abs(gle_md - r["gle_rec_err_md"]) < 1e-4 and gle_md < 0.09
        assert abs(gle_bd - r["gle_rec_err_bd"]) < 1e-4 and gle_bd < 0.01

        # 4) Independent GLE integrations for ALL MD & BD MCT(2) and MCT(3) tau_alpha!
        phi_tot_md = np.sum(d["F_md_full"], axis=(1, 2)) / np.sum(S_md)
        phi_tot_bd = np.sum(d["F_bd_full"], axis=(1, 2)) / np.sum(S_bd)
        tau_md_sim = get_tau_e(t_md_f, phi_tot_md)
        tau_bd_sim = get_tau_e(t_bd_f, phi_tot_bd)
        assert abs(tau_md_sim - r["tau_tot_md_sim"]) / r["tau_tot_md_sim"] < 1e-6
        assert abs(tau_bd_sim - r["tau_tot_bd_sim"]) / r["tau_tot_bd_sim"] < 1e-6
        assert phi_tot_md[-1] < 0.06 and phi_tot_bd[-1] < 0.04, f"{key} did not reach alpha relaxation!"

        t_m2_md, F_m2_md = solve_gle_newtonian_refined(t_md_f, d["Mmct2_md"] * scale_md, S_md, Omega2)
        t_m3_md, F_m3_md = solve_gle_newtonian_refined(t_md_f, d["Mmct3_md"] * scale_md, S_md, Omega2)
        tau_md_m2 = get_tau_e(t_m2_md, np.sum(F_m2_md, axis=(1, 2)) / np.sum(S_md))
        tau_md_m3 = get_tau_e(t_m3_md, np.sum(F_m3_md, axis=(1, 2)) / np.sum(S_md))

        def solve_bd_ext(M_k):
            K_use = clean_bd_psd(M_k, x) * scale_bd
            F_b = solve_gle_brownian_matrix(t_bd_f, K_use, S_bd, H_mat)
            if np.sum(F_b[-1]) / np.sum(S_bd) > math.exp(-1.0):
                t_ext = np.unique(np.concatenate([t_bd_f, np.geomspace(t_bd_f[-1], 4.0 * t_bd_f[-1], 60)[1:]]))
                K_ext = interp_mat_vec(t_ext, t_bd_f, K_use)
                K_ext[t_ext > t_bd_f[-1]] = 0.0
                return t_ext, solve_gle_brownian_matrix(t_ext, K_ext, S_bd, H_mat)
            return t_bd_f, F_b

        t_m2_bd, F_m2_bd = solve_bd_ext(d["Mmct2_bd"])
        t_m3_bd, F_m3_bd = solve_bd_ext(d["Mmct3_bd"])
        tau_bd_m2 = get_tau_e(t_m2_bd, np.sum(F_m2_bd, axis=(1, 2)) / np.sum(S_bd))
        tau_bd_m3 = get_tau_e(t_m3_bd, np.sum(F_m3_bd, axis=(1, 2)) / np.sum(S_bd))

        assert not math.isnan(tau_md_m2) and not math.isnan(tau_bd_m2), f"{key} unresolved tau_alpha!"
        assert abs(tau_md_m2 - r["tau_tot_md_m2"]) / r["tau_tot_md_m2"] < 1e-4
        assert abs(tau_md_m3 - r["tau_tot_md_m3"]) / r["tau_tot_md_m3"] < 1e-4
        assert abs(tau_bd_m2 - r["tau_tot_bd_m2"]) / r["tau_tot_bd_m2"] < 1e-4
        assert abs(tau_bd_m3 - r["tau_tot_bd_m3"]) / r["tau_tot_bd_m3"] < 1e-4

        # 5) Recoil, integrated currents, & unbiased c^(3) checks
        i_rec = int(np.argmin(d["Mun_md_short"][:, 0, 0]))
        min_Mun = float(d["Mun_md_short"][i_rec, 0, 0])
        min_2kp = float(np.min(2.0 * d["Mkp_md_short"][:, 0, 0]))
        Moff_rec = float(d["Moff_or_md_short"][i_rec, 0, 0])
        assert abs(min_Mun - r["min_Mun"]) < 1e-5 and min_Mun < -2.0
        assert abs(min_2kp - r["min_2Mkp"]) < 1e-5 and min_2kp < -1.0
        assert abs(Moff_rec - r["Moff_rec"]) < 1e-5 and Moff_rec < -1.0

        I_m2_md = float(np.trapezoid(d["Mmct2_md"][:, 0, 0], t_md_f))
        I_m3_md = float(np.trapezoid(d["Mmct3_md"][:, 0, 0], t_md_f))
        I_m2_bd = float(np.trapezoid(d["Mmct2_bd"][:, 0, 0], t_bd_f))
        I_m3_bd = float(np.trapezoid(d["Mmct3_bd"][:, 0, 0], t_bd_f))
        c3_int_md = (I_m2_md - I_m3_md) / abs(I_m3_md)
        c3_int_bd = (I_m2_bd - I_m3_bd) / abs(I_m3_bd)
        assert abs(c3_int_md - r["c3_int_md"]) < 1e-5
        assert abs(c3_int_bd - r["c3_int_bd"]) < 1e-5

        # 6) Newtonian resonance check on moderate-T Nyquist-resolved states
        if key in ("GCM_T1e3", "WCA_T100", "KALJ_T140", "NTW_T080_k511", "NTW_T080_k793"):
            om_min = float(np.sqrt(np.min(np.real(np.linalg.eigvals(Omega2)))))
            t_win = np.where(t_md_f < 0.75 * t_md_f[-1], 1.0,
                             0.5 * (1.0 + np.cos(math.pi * (t_md_f - 0.75 * t_md_f[-1]) / (0.25 * t_md_f[-1]))))
            t_win_end = min(min(float(t_md_f[-1]) * 1.5, max(float(t_md_f[-1]), 40.0 / om_min)), 40.0 / om_min)
            t_rg = np.unique(np.concatenate([t_md_s[t_md_s <= t_win_end], np.linspace(0.0, t_win_end, 1200)]))
            Mu_r = interp_mat_vec(t_rg, t_md_f, (d["Mun_md_full"] * t_win[:, None, None]) * scale_md)
            Mp_r = interp_mat_vec(t_rg, t_md_f, (d["Mpp_md_full"] * t_win[:, None, None]) * scale_md)
            Mu_r[t_rg > t_md_f[-1]] = 0.0; Mp_r[t_rg > t_md_f[-1]] = 0.0
            Fu_r = solve_gle_newtonian_matrix(t_rg, Mu_r, S_md, Omega2)
            Fp_r = solve_gle_newtonian_matrix(t_rg, Mp_r, S_md, Omega2)
            mt = t_rg >= 0.55 * t_win_end
            su = float(np.std(Fu_r[mt, 0, 0] / S_md[0, 0]))
            sp = float(np.std(Fp_r[mt, 0, 0] / S_md[0, 0]))
            assert abs(su - r["res_std_un"]) < 1e-4 and abs(sp - r["res_std_pp"]) < 1e-4
            assert su > 0.22 and sp < 0.25 * su, f"{key}: resonance check failed ({su:.3f} vs {sp:.3f})"

        err_md = tau_md_m2 / tau_md_sim - 1.0
        err_bd = tau_bd_m2 / tau_bd_sim - 1.0
        dtau_md = tau_md_m2 / tau_md_m3 - 1.0
        dtau_bd = tau_bd_m2 / tau_bd_m3 - 1.0
        by_key[key] = {**r, "dtau_md": dtau_md, "dtau_bd": dtau_bd}
        print(f"       {key:14s} {r['mN0']:6.2f} {r['mB0']:6.2f} {100*sr_err:5.2f}% "
              f"{r['orth_ana_md']:7.4f} {r['orth_old_md']:6.3f} {R_F_0:5.2f} {r['R_stat']:5.2f}x {C0_bd:5.1f}x | "
              f"{tau_md_sim:6.2f}->{tau_md_m3:6.2f}->{tau_md_m2:6.2f} {100*err_md:+6.1f}% | "
              f"{tau_bd_sim:6.2f}->{tau_bd_m3:6.2f}->{tau_bd_m2:6.2f} {100*err_bd:+6.1f}% | "
              f"{100*dtau_md:+5.1f}%/{100*dtau_bd:+5.1f}%")

    # Cross-model scientific assertions on the 10 converged datasets
    # 1. Monotonic fragility explosion of R_F and R_stat: GCM < WCA < KALJ < NTW
    for gk in ("GCM_T1e3", "GCM_T5e4", "GCM_T44e5"):
        assert 0.90 < by_key[gk]["R_F_0"] < 1.05
        assert 0.95 < by_key[gk]["R_stat"] < 1.15
        assert abs(by_key[gk]["C0_bd"] - 1.0) < 0.05  # ZERO cancellation at t=0 in GCM BD!
        assert by_key[gk]["n_cryst"] == 0 and by_key[gk]["q6_max"] < 0.15
    assert by_key["GCM_T44e5"]["R_stat"] < by_key["WCA_T100"]["R_stat"] < by_key["KALJ_T140"]["R_stat"] < by_key["KALJ_T080"]["R_stat"] < by_key["NTW_T080_k511"]["R_stat"] < by_key["NTW_T045_k511"]["R_stat"]
    assert by_key["GCM_T44e5"]["C0_bd"] < by_key["KALJ_T080"]["C0_bd"] < by_key["NTW_T080_k511"]["C0_bd"] < by_key["NTW_T045_k511"]["C0_bd"]
    # 2. Strongest c3 impact on tau_alpha at strong NTW FSDP vs weakest in ultra-fragile GCM
    for gk in ("GCM_T1e3", "GCM_T5e4", "GCM_T44e5"):
        assert abs(by_key[gk]["dtau_md"]) < 0.04 and abs(by_key[gk]["dtau_bd"]) < 0.04
    assert by_key["NTW_T045_k511"]["dtau_md"] < -0.10 and by_key["NTW_T045_k511"]["dtau_bd"] < -0.12
    assert abs(by_key["NTW_T045_k511"]["c3_int_bd"]) > 5.0 * abs(by_key["GCM_T44e5"]["c3_int_bd"])
    # 3. Moderate-T steep-core MD MCT error > BD MCT error, converging on cooling in NTW
    assert by_key["WCA_T100"]["err_tot_md_m2"] > 2.0 * by_key["WCA_T100"]["err_tot_bd_m2"]
    assert by_key["NTW_T080_k511"]["err_tot_md_m2"] > 4.0 * by_key["NTW_T080_k511"]["err_tot_bd_m2"]
    assert abs(by_key["NTW_T045_k793"]["err_tot_md_m2"] - by_key["NTW_T045_k793"]["err_tot_bd_m2"]) < 0.03
    print("  [PASS] Suite 3 verified (all 3 fragility curves + all 10 dissection states reproduced!)")


# =============================================================================
# 5. Suite 4: Live Pure-NumPy/SciPy Matched-Structure MD vs BD + Theorem 3
# =============================================================================

MODEL_SPECS = {
    "GCM": {
        "Ns": 1, "rho": 1.0, "T": 1.0e-3, "N": 216, "x": np.array([1.0]),
        "masses": np.array([1.0]), "zetas": np.array([1.0]),
        "rc": 2.95, "skin": 0.35, "k_target": 6.86,
        "dt_eq": 0.15, "n_eq": 850,
        "dt_md": 0.12, "n_md": 120, "stride_md": 2,
        "dt_bd": 0.02, "n_bd": 180, "stride_bd": 4,
    },
    "WCA": {
        "Ns": 1, "rho": 0.95, "T": 1.0, "N": 128, "x": np.array([1.0]),
        "masses": np.array([1.0]), "zetas": np.array([1.0]),
        "rc": 2.0 ** (1.0 / 6.0), "skin": 0.30, "k_target": 7.0,
        "dt_eq": 0.004, "n_eq": 600,
        "dt_md": 0.004, "n_md": 400, "stride_md": 2,
        "dt_bd": 5.0e-5, "n_bd": 1600, "stride_bd": 20,
    },
    "KALJ": {
        "Ns": 2, "rho": 1.40, "T": 1.20, "N": 180, "x": np.array([2.0 / 3.0, 1.0 / 3.0]),
        "masses": np.array([1.0, 1.0]), "zetas": np.array([1.0, 1.0]),
        "eps": np.array([[1.0, 1.5], [1.5, 0.5]]),
        "sig": np.array([[1.0, 0.8], [0.8, 0.88]]),
        "rc": 2.50, "skin": 0.30, "k_target": 7.7,
        "dt_eq": 0.004, "n_eq": 1100,
        "dt_md": 0.004, "n_md": 160, "stride_md": 2,
        "dt_bd": 5.0e-5, "n_bd": 200, "stride_bd": 4,
    },
    "NTW": {
        "Ns": 2, "rho": 1.655, "T": 0.70, "N": 162, "x": np.array([1.0 / 3.0, 2.0 / 3.0]),
        "masses": np.array([1.0, 0.57]), "zetas": np.array([1.0, 0.57]),
        "eps": np.array([[1.0, 6.0], [6.0, 1.0]]),
        "sig": np.array([[1.0, 0.49], [0.49, 0.85]]),
        "rc": 2.20, "skin": 0.30, "k_target": 5.05,
        "dt_eq": 0.003, "n_eq": 1800,
        "dt_md": 0.0025, "n_md": 180, "stride_md": 2,
        "dt_bd": 3.0e-5, "n_bd": 220, "stride_bd": 4,
    },
}


def build_verlet_pairs(pos, L, rc_skin):
    pairs = cKDTree(pos % L, boxsize=L).query_pairs(rc_skin, output_type="ndarray")
    if len(pairs) == 0:
        return np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64)
    return pairs[:, 0].astype(np.int64), pairs[:, 1].astype(np.int64)


def compute_forces_pe(model, pos, species, L, i_idx, j_idx):
    N = pos.shape[0]
    spec = MODEL_SPECS[model]
    dr = pos[i_idx] - pos[j_idx]
    dr -= L * np.rint(dr / L)
    r2 = np.einsum("ij,ij->i", dr, dr)
    if model == "GCM":
        rc = spec["rc"]; rc2 = rc * rc
        m = r2 < rc2; r2m = r2[m]
        ex = np.exp(-r2m); ex_c = math.exp(-rc2)
        rm = np.sqrt(np.maximum(r2m, 1e-18))
        f_over_r = 2.0 * ex - 2.0 * rc * ex_c / rm
        pe = float(np.sum(ex - ex_c + 2.0 * rc * ex_c * (rm - rc)))
        im, jm, drm = i_idx[m], j_idx[m], dr[m]
    elif model == "WCA":
        rc2 = spec["rc"] ** 2
        m = r2 < rc2; r2m = r2[m]
        ir2 = 1.0 / np.maximum(r2m, 1e-12); ir6 = ir2 * ir2 * ir2
        f_over_r = 24.0 * ir2 * ir6 * (2.0 * ir6 - 1.0)
        pe = float(np.sum(4.0 * ir6 * (ir6 - 1.0) + 1.0))
        im, jm, drm = i_idx[m], j_idx[m], dr[m]
    elif model == "KALJ":
        si = species[i_idx]; sj = species[j_idx]
        sig = spec["sig"][si, sj]; eps = spec["eps"][si, sj]
        rc_pair = 2.5 * sig
        m = r2 < rc_pair * rc_pair; r2m = r2[m]
        sigm = sig[m]; epsm = eps[m]; rcm = rc_pair[m]
        rm = np.sqrt(np.maximum(r2m, 1e-12))
        sr2 = (sigm * sigm) / np.maximum(r2m, 1e-12); sr6 = sr2 ** 3
        src6 = (1.0 / 6.25) ** 3
        u_c = 4.0 * epsm * src6 * (src6 - 1.0)
        du_c = -24.0 * epsm / rcm * src6 * (2.0 * src6 - 1.0)
        f_over_r = 24.0 * epsm / np.maximum(r2m, 1e-12) * sr6 * (2.0 * sr6 - 1.0) + du_c / rm
        pe = float(np.sum(4.0 * epsm * sr6 * (sr6 - 1.0) - u_c - (rm - rcm) * du_c))
        im, jm, drm = i_idx[m], j_idx[m], dr[m]
    else:
        si = species[i_idx]; sj = species[j_idx]
        sig = spec["sig"][si, sj]; eps = spec["eps"][si, sj]
        rc_pair = 2.2 * sig
        m = r2 < rc_pair * rc_pair; r2m = r2[m]
        sigm = sig[m]; epsm = eps[m]; rcm = rc_pair[m]
        like = (si[m] == sj[m])
        rm = np.sqrt(np.maximum(r2m, 1e-12))
        sr2 = (sigm * sigm) / np.maximum(r2m, 1e-12); sr6 = sr2 ** 3; sr12 = sr6 * sr6
        src6 = (1.0 / 4.84) ** 3; src12 = src6 * src6
        u_bare = np.where(like, 4.0 * epsm * sr12, 4.0 * epsm * (sr12 - sr6))
        u_c = np.where(like, 4.0 * epsm * src12, 4.0 * epsm * (src12 - src6))
        f_c = np.where(like, 48.0 * epsm * src12 / rcm, 24.0 * epsm * (2.0 * src12 - src6) / rcm)
        f_bare_over_r = np.where(like, 48.0 * epsm * sr12 / np.maximum(r2m, 1e-12),
                                 24.0 * epsm * (2.0 * sr12 - sr6) / np.maximum(r2m, 1e-12))
        f_over_r = f_bare_over_r - f_c / rm
        pe = float(np.sum(u_bare - u_c + (rm - rcm) * f_c))
        im, jm, drm = i_idx[m], j_idx[m], dr[m]
    fpair = f_over_r[:, None] * drm
    F = np.zeros((N, 3), dtype=np.float64)
    for d in range(3):
        F[:, d] = np.bincount(im, fpair[:, d], minlength=N) - np.bincount(jm, fpair[:, d], minlength=N)
    return F, pe


def equilibrate_baoab(model, seed):
    spec = MODEL_SPECS[model]
    rng = np.random.default_rng(seed)
    N = spec["N"]; Ns = spec["Ns"]; rho = spec["rho"]; T = spec["T"]
    L = (N / rho) ** (1.0 / 3.0)
    species = np.zeros(N, dtype=np.int64)
    if Ns == 2:
        species[int(round(N * spec["x"][0])):] = 1
    masses = spec["masses"][species]
    if model == "GCM":
        # Bounded ultrasoft potential (zero hard-core singularity): uniform random start avoids lattice memory!
        pos = rng.uniform(0.0, L, (N, 3))
    else:
        n_side = int(math.ceil(N ** (1.0 / 3.0)))
        grid = np.mgrid[0:n_side, 0:n_side, 0:n_side].reshape(3, -1).T[:N]
        pos = ((grid + 0.5) * (L / n_side) + rng.uniform(-0.08, 0.08, (N, 3)) * (L / n_side)) % L
        pos = pos[rng.permutation(N)]
    vel = rng.normal(0.0, 1.0, (N, 3)) * np.sqrt(T / masses)[:, None]
    vel -= np.sum(masses[:, None] * vel, axis=0) / np.sum(masses)

    rc_skin = spec["rc"] + spec["skin"]
    i_idx, j_idx = build_verlet_pairs(pos, L, rc_skin)
    pos_ref = pos.copy()
    if model != "GCM":
        # Steepest-descent overlap removal before BAOAB NVT (matches run_dissection.py)
        for _ in range(80):
            F_sd, _ = compute_forces_pe(model, pos, species, L, i_idx, j_idx)
            maxf = float(np.max(np.linalg.norm(F_sd, axis=1)))
            if maxf < 1e-6:
                break
            pos = (pos + min(0.02 / maxf, 1e-3) * F_sd) % L
            disp = pos - pos_ref; disp -= L * np.rint(disp / L)
            if np.max(np.einsum("ij,ij->i", disp, disp)) > (0.45 * spec["skin"]) ** 2:
                i_idx, j_idx = build_verlet_pairs(pos, L, rc_skin); pos_ref = pos.copy()
    F, _ = compute_forces_pe(model, pos, species, L, i_idx, j_idx)
    dt = spec["dt_eq"]
    gamma_th = 0.35 if model == "GCM" else 2.5
    c1 = math.exp(-gamma_th * dt)
    c2 = math.sqrt(max(0.0, 1.0 - c1 * c1))
    max_f = 500.0 if model != "GCM" else 10.0
    n_eq = spec["n_eq"]
    n_hot = n_eq // 6 if model == "GCM" else (n_eq // 6)
    snaps_eq = []
    for step in range(n_eq):
        T_step = 2.0 * T if step < n_hot else T
        F_use = np.clip(F, -max_f, max_f) if step < 40 else F
        vel += 0.5 * dt * F_use / masses[:, None]
        pos += 0.5 * dt * vel
        vel = c1 * vel + c2 * np.sqrt(T_step / masses)[:, None] * rng.normal(0.0, 1.0, (N, 3))
        pos = (pos + 0.5 * dt * vel) % L
        disp = pos - pos_ref; disp -= L * np.rint(disp / L)
        if np.max(np.einsum("ij,ij->i", disp, disp)) > (0.45 * spec["skin"]) ** 2:
            i_idx, j_idx = build_verlet_pairs(pos, L, rc_skin)
            pos_ref = pos.copy()
        F, _ = compute_forces_pe(model, pos, species, L, i_idx, j_idx)
        F_use = np.clip(F, -max_f, max_f) if step < 40 else F
        vel += 0.5 * dt * F_use / masses[:, None]
        if step >= int(0.6 * n_eq) and (step - int(0.6 * n_eq)) % max(1, (n_eq - int(0.6 * n_eq)) // 8) == 0:
            snaps_eq.append(pos.copy())

    vel -= np.sum(masses[:, None] * vel, axis=0) / np.sum(masses)
    ke = 0.5 * float(np.sum(masses[:, None] * vel * vel))
    vel *= math.sqrt(T / max(2.0 * ke / (3.0 * (N - 1)), 1e-15))
    return pos, vel, species, L, snaps_eq


def get_k_shell(L, k_target, dk=0.45, max_vecs=30):
    n_max = int(math.ceil((k_target + dk) * L / (2.0 * np.pi))) + 1
    vecs = []
    for nx in range(-n_max, n_max + 1):
        for ny in range(-n_max, n_max + 1):
            for nz in range(0, n_max + 1):
                if nz == 0 and (ny < 0 or (ny == 0 and nx <= 0)):
                    continue
                km = (2.0 * np.pi / L) * math.sqrt(nx * nx + ny * ny + nz * nz)
                if abs(km - k_target) <= dk:
                    vecs.append((nx, ny, nz, km))
    vecs.sort(key=lambda v: abs(v[3] - k_target))
    vecs = vecs[:max_vecs]
    arr = np.array([[v[0], v[1], v[2]] for v in vecs], dtype=np.float64) * (2.0 * np.pi / L)
    return arr, np.array([v[3] for v in vecs], dtype=np.float64)


def eval_modes_snap(pos, vel, F, species, Ns, masses, T, kvecs, kmags, c2_r_spline=None, L=1.0, i_idx=None, j_idx=None):
    N = pos.shape[0]; nk = kvecs.shape[0]
    phases = np.exp(1j * (kvecs @ pos.T))
    khat = kvecs / kmags[:, None]
    rho = np.zeros((Ns, nk), dtype=np.complex128)
    R_pot = np.zeros((Ns, nk), dtype=np.complex128)
    R_kin = np.zeros((Ns, nk), dtype=np.complex128) if vel is not None else None
    R_c2 = None
    if c2_r_spline is not None:
        dr = pos[i_idx] - pos[j_idx]; dr -= L * np.rint(dr / L)
        r = np.sqrt(np.einsum("ij,ij->i", dr, dr))
        m = (r > 1e-8) & (r < c2_r_spline["rc"])
        rm = r[m]; im = i_idx[m]; jm = j_idx[m]; drm = dr[m]
        si = species[im]; sj = species[jm]
        c2p_val = np.zeros(len(rm), dtype=np.float64)
        for a in range(Ns):
            for b in range(a, Ns):
                sp_mask = ((si == a) & (sj == b)) | ((si == b) & (sj == a))
                if np.any(sp_mask):
                    c2p_val[sp_mask] = c2_r_spline[(a, b)](rm[sp_mask])
        f_eff = (T * c2p_val / rm)[:, None] * drm
        F_eff = np.zeros((N, 3), dtype=np.float64)
        for d in range(3):
            F_eff[:, d] = np.bincount(im, f_eff[:, d], minlength=N) - np.bincount(jm, f_eff[:, d], minlength=N)
        R_c2 = np.zeros((Ns, nk), dtype=np.complex128)
    for a in range(Ns):
        am = (species == a); pa = phases[:, am]
        rho[a] = np.sum(pa, axis=1)
        R_pot[a] = np.sum(((khat @ F[am].T) / masses[a]) * pa, axis=1)
        if vel is not None:
            vth2 = T / masses[a]; kdotv = khat @ vel[am].T
            R_kin[a] = 1j * kmags * np.sum((kdotv * kdotv - vth2) * pa, axis=1)
        if R_c2 is not None:
            R_c2[a] = np.sum(((khat @ F_eff[am].T) / masses[a]) * pa, axis=1)
    return rho, R_pot, R_kin, R_c2


def compute_static_c2_and_g(model, snaps, species, L):
    spec = MODEL_SPECS[model]
    N = spec["N"]; Ns = spec["Ns"]; rho = spec["rho"]
    r_max = 0.49 * L; n_bins = 240
    edges = np.linspace(0.0, r_max, n_bins + 1)
    r_grid = 0.5 * (edges[:-1] + edges[1:]); dr_bin = edges[1] - edges[0]
    counts = np.zeros((Ns, Ns, n_bins), dtype=np.float64)
    n_sp = np.array([np.sum(species == a) for a in range(Ns)], dtype=np.float64)
    x = n_sp / N
    for pos in snaps:
        pairs = cKDTree(pos % L, boxsize=L).query_pairs(r_max, output_type="ndarray")
        dvec = pos[pairs[:, 0]] - pos[pairs[:, 1]]; dvec -= L * np.rint(dvec / L)
        dist = np.sqrt(np.einsum("ij,ij->i", dvec, dvec))
        si = species[pairs[:, 0]]; sj = species[pairs[:, 1]]
        for a in range(Ns):
            for b in range(a, Ns):
                if a == b:
                    h, _ = np.histogram(dist[(si == a) & (sj == a)], bins=edges)
                    counts[a, a] += 2.0 * h
                else:
                    h, _ = np.histogram(dist[((si == a) & (sj == b)) | ((si == b) & (sj == a))], bins=edges)
                    counts[a, b] += h; counts[b, a] += h
    shell_vol = (4.0 * np.pi / 3.0) * (edges[1:] ** 3 - edges[:-1] ** 3)
    g_ab = np.zeros((Ns, Ns, n_bins), dtype=np.float64)
    for a in range(Ns):
        for b in range(Ns):
            g_ab[a, b] = counts[a, b] / np.maximum(len(snaps) * n_sp[a] * (rho * x[b]) * shell_vol, 1e-12)

    n_k_grid = 800
    k_grid = np.linspace(0.05, 100.0, n_k_grid)
    S_ft = np.zeros((n_k_grid, Ns, Ns), dtype=np.float64)
    win = np.where(r_grid < 0.85 * r_max, 1.0, 0.5 * (1.0 + np.cos(np.pi * (r_grid - 0.85 * r_max) / (0.15 * r_max))))
    sinc_kr = np.sin(np.outer(k_grid, r_grid)) / np.outer(k_grid, r_grid)
    for a in range(Ns):
        for b in range(Ns):
            h_ab = (g_ab[a, b] - 1.0) * win
            integ = 4.0 * np.pi * rho * math.sqrt(x[a] * x[b]) * (sinc_kr @ (r_grid * r_grid * h_ab)) * dr_bin
            S_ft[:, a, b] = (x[a] if a == b else 0.0) + math.sqrt(x[a] * x[b]) * integ

    n_max = int(math.ceil(14.5 * L / (2.0 * np.pi)))
    n1 = np.arange(-n_max, n_max + 1)
    gx, gy, gz = np.meshgrid(n1, n1, n1, indexing="ij")
    kv_all = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1) * (2.0 * np.pi / L)
    km_all = np.linalg.norm(kv_all, axis=1)
    keep = (km_all > 0.1) & (km_all <= 14.5) & (kv_all[:, 2] >= 0)
    kv_all = kv_all[keep]; km_all = km_all[keep]
    if len(km_all) > 1500:
        idx_sub = np.linspace(0, len(km_all) - 1, 1500, dtype=int)
        kv_all = kv_all[idx_sub]; km_all = km_all[idx_sub]

    S_dir_k = np.zeros((len(km_all), Ns, Ns), dtype=np.float64)
    for pos in snaps:
        ph = np.exp(1j * (kv_all @ pos.T))
        rh = np.zeros((Ns, len(km_all)), dtype=np.complex128)
        for a in range(Ns):
            rh[a] = np.sum(ph[:, species == a], axis=1)
        S_dir_k += np.real(np.einsum("ak,bk->kab", rh, np.conj(rh))) / N
    S_dir_k /= len(snaps)

    S_grid = S_ft.copy()
    valid_direct = []
    for ik, kv in enumerate(k_grid):
        if kv <= 13.5:
            m = np.abs(km_all - kv) <= 0.25
            if np.sum(m) >= 3:
                Sd = np.mean(S_dir_k[m], axis=0)
                valid_direct.append((ik, Sd))
                S_grid[ik] = Sd if kv <= 11.5 else (1.0 - (kv - 11.5) / 2.0) * Sd + ((kv - 11.5) / 2.0) * S_ft[ik]
    if valid_direct:
        first_ik, first_Sd = valid_direct[0]
        for ik in range(first_ik): S_grid[ik] = first_Sd
        for idx_v in range(len(valid_direct) - 1):
            i0, s0 = valid_direct[idx_v]; i1, s1 = valid_direct[idx_v + 1]
            for ik in range(i0 + 1, i1):
                w = (ik - i0) / (i1 - i0)
                S_grid[ik] = (1.0 - w) * s0 + w * s1

    c2_k = np.zeros_like(S_grid)
    X_inv = np.diag(1.0 / x); ev_floor = 1.0e-5 * float(np.min(x))
    for ik in range(n_k_grid):
        Sm = 0.5 * (S_grid[ik] + S_grid[ik].T)
        ev, evec = np.linalg.eigh(Sm); ev = np.maximum(ev, ev_floor)
        S_grid[ik] = evec @ np.diag(ev) @ evec.T
        c2_k[ik] = (X_inv - evec @ np.diag(1.0 / ev) @ evec.T) / rho

    # Smooth Gaussian RPA low-k extrapolation for ultrasoft GCM (zero Gibbs ringing!)
    if model == "GCM":
        q_ref = max(1.25, 2.0 * math.pi / L + 0.15)
        c2_ref = float(np.interp(q_ref, k_grid, c2_k[:, 0, 0]))
        m_low = k_grid < q_ref
        c2_k[m_low, 0, 0] = c2_ref * np.exp(-0.25 * (k_grid[m_low] ** 2 - q_ref ** 2))
        S_grid[m_low, 0, 0] = 1.0 / (1.0 - rho * c2_k[m_low, 0, 0])

    dk_g = k_grid[1] - k_grid[0]
    k_damp = np.where(k_grid > 75.0, 0.5 * (1.0 + np.cos(np.pi * (k_grid - 75.0) / 25.0)), 1.0)
    r_c2 = np.linspace(0.05, r_max, 260)
    kr = np.outer(r_c2, k_grid)
    ker_p = (kr * np.cos(kr) - np.sin(kr)) / np.maximum(r_c2[:, None] ** 2, 1e-12) * k_grid[None, :] * k_damp[None, :]
    c2_spline = {"rc": r_max, "r_grid": r_c2}
    for a in range(Ns):
        for b in range(a, Ns):
            c2p = (1.0 / (2.0 * np.pi * np.pi)) * (ker_p @ c2_k[:, a, b]) * dk_g
            c2_spline[(a, b)] = CubicSpline(r_c2, c2p)
            c2_spline[(b, a)] = c2_spline[(a, b)]
    return r_grid, g_ab, k_grid, S_grid, c2_k, c2_spline


def _worker_equil_and_run(args):
    model, ens_id, seed, kvecs, kmags = args
    spec = MODEL_SPECS[model]
    N = spec["N"]; Ns = spec["Ns"]; T = spec["T"]
    masses_sp = spec["masses"]; zetas_sp = spec["zetas"]
    pos0, vel0, species, L, snaps_eq = equilibrate_baoab(model, seed)
    masses = masses_sp[species]; zetas = zetas_sp[species]
    rc_skin = spec["rc"] + spec["skin"]

    pos = pos0.copy(); vel = vel0.copy()
    i_idx, j_idx = build_verlet_pairs(pos, L, rc_skin)
    pos_ref = pos.copy()
    F, pe0 = compute_forces_pe(model, pos, species, L, i_idx, j_idx)
    E_list = []; PE_list = []; T_list = []

    dt_md = spec["dt_md"]; n_md = spec["n_md"]; smd = spec["stride_md"]
    n_out_md = n_md // smd + 1; nk = len(kmags)
    rho_md = np.zeros((n_out_md, Ns, nk), dtype=np.complex128)
    Rp_md = np.zeros((n_out_md, Ns, nk), dtype=np.complex128)
    Rk_md = np.zeros((n_out_md, Ns, nk), dtype=np.complex128)
    pos_md = np.zeros((n_out_md, N, 3), dtype=np.float64)
    snaps_md = []
    out_i = 0
    for step in range(n_md + 1):
        if step % smd == 0:
            ke = 0.5 * float(np.sum(masses[:, None] * vel * vel))
            E_list.append(ke + pe0); PE_list.append(pe0); T_list.append(2.0 * ke / (3.0 * (N - 1)))
            r0, rp, rk, _ = eval_modes_snap(pos, vel, F, species, Ns, masses_sp, T, kvecs, kmags)
            rho_md[out_i] = r0; Rp_md[out_i] = rp; Rk_md[out_i] = rk; pos_md[out_i] = pos
            if out_i in (0, n_out_md // 3, 2 * n_out_md // 3, n_out_md - 1):
                snaps_md.append(pos.copy())
            out_i += 1
        if step == n_md:
            break
        vel += 0.5 * dt_md * F / masses[:, None]
        pos = (pos + dt_md * vel) % L
        disp = pos - pos_ref; disp -= L * np.rint(disp / L)
        if np.max(np.einsum("ij,ij->i", disp, disp)) > (0.45 * spec["skin"]) ** 2:
            i_idx, j_idx = build_verlet_pairs(pos, L, rc_skin); pos_ref = pos.copy()
        F, pe0 = compute_forces_pe(model, pos, species, L, i_idx, j_idx)
        vel += 0.5 * dt_md * F / masses[:, None]

    dE_rel = float(np.std(E_list) / max(np.std(PE_list), 1e-12))

    rng_bd = np.random.default_rng(seed + 99991)
    pos = pos0.copy()
    i_idx, j_idx = build_verlet_pairs(pos, L, rc_skin); pos_ref = pos.copy()
    F, _ = compute_forces_pe(model, pos, species, L, i_idx, j_idx)
    dt_bd = spec["dt_bd"]; n_bd = spec["n_bd"]; sbd = spec["stride_bd"]
    n_out_bd = n_bd // sbd + 1
    rho_bd = np.zeros((n_out_bd, Ns, nk), dtype=np.complex128)
    Rp_bd = np.zeros((n_out_bd, Ns, nk), dtype=np.complex128)
    pos_bd = np.zeros((n_out_bd, N, 3), dtype=np.float64)
    snaps_bd = []
    sqrt_2Ddt = np.sqrt(2.0 * (T / zetas) * dt_bd)[:, None]
    mu_dt = (dt_bd / zetas)[:, None]
    out_i = 0
    for step in range(n_bd + 1):
        if step % sbd == 0:
            r0, rp, _, _ = eval_modes_snap(pos, None, F, species, Ns, masses_sp, T, kvecs, kmags)
            rho_bd[out_i] = r0; Rp_bd[out_i] = rp; pos_bd[out_i] = pos
            if out_i in (0, n_out_bd // 3, 2 * n_out_bd // 3, n_out_bd - 1):
                snaps_bd.append(pos.copy())
            out_i += 1
        if step == n_bd:
            break
        xi = sqrt_2Ddt * rng_bd.normal(0.0, 1.0, (N, 3))
        pos_pred = (pos + mu_dt * F + xi) % L
        disp = pos_pred - pos_ref; disp -= L * np.rint(disp / L)
        if np.max(np.einsum("ij,ij->i", disp, disp)) > (0.45 * spec["skin"]) ** 2:
            i_idx, j_idx = build_verlet_pairs(pos_pred, L, rc_skin); pos_ref = pos_pred.copy()
        F_pred, _ = compute_forces_pe(model, pos_pred, species, L, i_idx, j_idx)
        pos = (pos + 0.5 * mu_dt * (F + F_pred) + xi) % L
        F, _ = compute_forces_pe(model, pos, species, L, i_idx, j_idx)

    return {
        "dE_rel": dE_rel, "T_md_meas": float(np.mean(T_list)), "species": species,
        "rho_md": rho_md, "Rp_md": Rp_md, "Rk_md": Rk_md, "pos_md": pos_md,
        "rho_bd": rho_bd, "Rp_bd": Rp_bd, "pos_bd": pos_bd,
        "snaps_eq": snaps_eq, "snaps_md": snaps_md, "snaps_bd": snaps_bd,
    }


def _worker_eval_rc2(args):
    model, pos_md, pos_bd, species, Ns, masses_sp, T, rho, kvecs, kmags, c2_spline, k_grid, c2_k, L = args
    if model == "GCM":
        # Gibbs-free 3D q-space off-diagonal mode (exact match to run_dissection.py!)
        # For GCM, c2(q) ~ exp(-q^2/4) < 1e-14 for q > 11.5, so q_max=11.5 is exact to machine precision!
        q_max = 11.5
        n_max = int(math.ceil(q_max * L / (2.0 * math.pi)))
        n1 = np.arange(-n_max, n_max + 1)
        gx, gy, gz = np.meshgrid(n1, n1, n1, indexing="ij")
        iv = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1)
        iv = iv[np.any(iv != 0, axis=1)]
        qv = iv * (2.0 * math.pi / L); qm = np.linalg.norm(qv, axis=1)
        keep = qm <= q_max; iv = iv[keep]; qv = qv[keep]; qm = qm[keep]
        # Fast O(1) 3D array lookup instead of Python dict loop
        sz = 2 * n_max + 1
        tbl = np.full((sz, sz, sz), -1, dtype=np.int64)
        tbl[iv[:, 0] + n_max, iv[:, 1] + n_max, iv[:, 2] + n_max] = np.arange(len(iv), dtype=np.int64)
        c2_q = np.interp(qm, k_grid, c2_k[:, 0, 0])
        nr = np.arange(-n_max, n_max + 1)
        ix, iy, iz = iv[:, 0] + n_max, iv[:, 1] + n_max, iv[:, 2] + n_max
        nk = len(kmags)
        k_int_list = np.rint(kvecs * L / (2.0 * math.pi)).astype(np.int64)
        kpairs = []
        for ik in range(nk):
            kvi = k_int_list[ik]; khat = kvecs[ik] / kmags[ik]
            pi = kvi[None, :] - iv
            inb = np.all((pi >= -n_max) & (pi <= n_max), axis=1)
            qa0 = np.where(inb)[0]
            pa0 = tbl[pi[qa0, 0] + n_max, pi[qa0, 1] + n_max, pi[qa0, 2] + n_max]
            ok = pa0 >= 0
            qa = qa0[ok]; pa = pa0[ok]
            kpairs.append((qa, pa, (qv[qa] @ khat) * c2_q[qa] + (qv[pa] @ khat) * c2_q[pa]))
        pref = (-1j * rho * T) / (2.0 * (L ** 3))

        def eval_q(p_arr):
            nt = p_arr.shape[0]
            out = np.empty((nt, 1, nk), dtype=np.complex128)
            for ti in range(nt):
                ang = (2.0 * math.pi / L) * p_arr[ti]
                ex = np.exp(1j * np.outer(nr, ang[:, 0]))
                ey = np.exp(1j * np.outer(nr, ang[:, 1]))
                ez = np.exp(1j * np.outer(nr, ang[:, 2]))
                rho_q = np.empty(len(qv), dtype=np.complex128)
                for c0 in range(0, len(qv), 1024):
                    c1 = min(len(qv), c0 + 1024)
                    rho_q[c0:c1] = np.sum(ex[ix[c0:c1]] * ey[iy[c0:c1]] * ez[iz[c0:c1]], axis=1)
                for ik, (qa, pa, Vq) in enumerate(kpairs):
                    out[ti, 0, ik] = pref * np.sum(Vq * rho_q[qa] * rho_q[pa])
            return out

        return eval_q(pos_md), eval_q(pos_bd)

    rc_c2 = c2_spline["rc"]
    zeros_F = np.zeros_like(pos_md[0])
    Rc2_md = np.zeros((pos_md.shape[0], Ns, len(kmags)), dtype=np.complex128)
    for t_i in range(pos_md.shape[0]):
        i_c2, j_c2 = build_verlet_pairs(pos_md[t_i], L, rc_c2)
        _, _, _, rc2 = eval_modes_snap(pos_md[t_i], None, zeros_F, species, Ns, masses_sp, T, kvecs, kmags, c2_spline, L, i_c2, j_c2)
        Rc2_md[t_i] = rc2
    Rc2_bd = np.zeros((pos_bd.shape[0], Ns, len(kmags)), dtype=np.complex128)
    for t_i in range(pos_bd.shape[0]):
        i_c2, j_c2 = build_verlet_pairs(pos_bd[t_i], L, rc_c2)
        _, _, _, rc2 = eval_modes_snap(pos_bd[t_i], None, zeros_F, species, Ns, masses_sp, T, kvecs, kmags, c2_spline, L, i_c2, j_c2)
        Rc2_bd[t_i] = rc2
    return Rc2_md, Rc2_bd


def compute_mct_t0_live(model, k_mean, k_grid, S_grid, c2_k):
    spec = MODEL_SPECS[model]
    Ns = spec["Ns"]; rho = spec["rho"]; x = spec["x"]
    q_max_int = 22.0 if model == "GCM" else 42.0
    q_grid = np.linspace(0.2, q_max_int, 100)
    S_i = np.zeros((len(q_grid), Ns, Ns)); c2_i = np.zeros((len(q_grid), Ns, Ns))
    for a in range(Ns):
        for b in range(Ns):
            S_i[:, a, b] = np.interp(q_grid, k_grid, S_grid[:, a, b])
            c2_i[:, a, b] = np.interp(q_grid, k_grid, c2_k[:, a, b])
    q_vals = np.zeros((len(q_grid), Ns, Ns))
    for iq, q in enumerate(q_grid):
        p_lo = max(0.05, abs(k_mean - q)); p_hi = min(k_mean + q, q_max_int)
        if p_hi <= p_lo + 1e-6:
            continue
        p_arr = np.linspace(p_lo, p_hi, 32)
        wp = np.full(len(p_arr), p_arr[1] - p_arr[0]); wp[0] *= 0.5; wp[-1] *= 0.5
        Sp = np.zeros((len(p_arr), Ns, Ns)); c2p = np.zeros((len(p_arr), Ns, Ns))
        for a in range(Ns):
            for b in range(Ns):
                Sp[:, a, b] = np.interp(p_arr, k_grid, S_grid[:, a, b])
                c2p[:, a, b] = np.interp(p_arr, k_grid, c2_k[:, a, b])
        kq = (k_mean ** 2 + q ** 2 - p_arr ** 2) / (2.0 * k_mean)
        kp = (k_mean ** 2 + p_arr ** 2 - q ** 2) / (2.0 * k_mean)
        V = np.zeros((len(p_arr), Ns, Ns, Ns))
        for a in range(Ns):
            for m in range(Ns): V[:, a, m, a] += kq * c2_i[iq, a, m]
            for n in range(Ns): V[:, a, a, n] += kp * c2p[:, a, n]
        VS = np.einsum("pamn,mr,pns->pars", V, S_i[iq], Sp)
        q_vals[iq] = np.einsum("pars,pbrs,p->ab", VS, V, wp * q * p_arr)
    M_mct = np.trapezoid(q_vals, q_grid, axis=0)
    for b in range(Ns):
        M_mct[:, b] *= rho / (8.0 * np.pi * np.pi * (k_mean ** 3) * x[b])
    return M_mct


def verify_theorem_3_live(wca_snaps, wca_species, wca_L, wca_kvecs, wca_kmags, wca_kgrid, wca_c2k, wca_c2spl):
    print("\n  [4b] Theorem 3 live real-space c^(2)'(r) vs explicit 3D q-space sum (12 WCA configs):")
    L = wca_L; T = 1.0
    kv = wca_kvecs[0]; km = wca_kmags[0]; khat = kv / km
    n_max = int(math.ceil(32.0 * L / (2.0 * np.pi)))
    n1 = np.arange(-n_max, n_max + 1)
    gx, gy, gz = np.meshgrid(n1, n1, n1, indexing="ij")
    q_grid3 = np.stack([gx.ravel(), gy.ravel(), gz.ravel()], axis=1) * (2.0 * np.pi / L)
    qm3 = np.linalg.norm(q_grid3, axis=1)
    keep = (qm3 > 0.1) & (qm3 <= 32.0)
    q_grid3 = q_grid3[keep]; qm3 = qm3[keep]
    w_q = (q_grid3 @ khat) * np.interp(qm3, wca_kgrid, wca_c2k[:, 0, 0])
    mask12 = qm3 <= 12.0
    vals_real = []; vals_q12 = []; vals_q32 = []
    for pos in wca_snaps[:12]:
        i_c2, j_c2 = build_verlet_pairs(pos, L, wca_c2spl["rc"])
        rho_k, _, _, Rc2 = eval_modes_snap(pos, None, np.zeros_like(pos), wca_species, 1, np.array([1.0]), T,
                                           kv[None, :], np.array([km]), wca_c2spl, L, i_c2, j_c2)
        exp_q = np.exp(1j * (q_grid3 @ pos.T))
        rho_q = np.sum(exp_q, axis=1)
        rho_p = np.conj(exp_q) @ np.exp(1j * (pos @ kv))
        term = w_q * (rho_q * rho_p - rho_k[0, 0])
        vals_real.append(Rc2[0, 0] / T)
        vals_q12.append(-(1j / (L ** 3)) * np.sum(term[mask12]))
        vals_q32.append(-(1j / (L ** 3)) * np.sum(term))
    vr = np.array(vals_real); v12 = np.array(vals_q12); v32 = np.array(vals_q32)
    cos12 = float(np.real(np.vdot(vr, v12)) / (np.linalg.norm(vr) * np.linalg.norm(v12)))
    cos32 = float(np.real(np.vdot(vr, v32)) / (np.linalg.norm(vr) * np.linalg.norm(v32)))
    amp_ratio = float(np.linalg.norm(v32) / np.linalg.norm(vr))
    print(f"       q_max=12 cosine={cos12:.4f} -> q_max=32 cosine={cos32:.4f}, amplitude ratio={amp_ratio:.4f}")
    assert cos32 > cos12 and cos32 > 0.90 and 0.80 < amp_ratio < 1.20


def run_suite_4_live():
    print("\n" + "=" * 78)
    print("SUITE 4: Live Pure-NumPy/SciPy Matched-Structure MD vs BD Cross-Check (4 Models)")
    print("=" * 78)
    n_workers = min(10, os.cpu_count() or 1)
    models_order = ["GCM", "WCA", "KALJ", "NTW"]
    n_ens_map = {"GCM": 10, "WCA": 14, "KALJ": 10, "NTW": 10}
    summary = {}
    wca_cache = None

    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        for m_idx, model in enumerate(models_order):
            t0 = time.time()
            spec = MODEL_SPECS[model]
            Ns = spec["Ns"]; N = spec["N"]; T = spec["T"]; rho = spec["rho"]
            x = spec["x"]; masses = spec["masses"]; zetas = spec["zetas"]
            L = (N / rho) ** (1.0 / 3.0)
            kvecs, kmags = get_k_shell(L, spec["k_target"], dk=0.45, max_vecs=30)
            k_mean = float(np.mean(kmags))

            run_args = [(model, i, 51000 * (m_idx + 1) + i, kvecs, kmags) for i in range(n_ens_map[model])]
            results = list(ex.map(_worker_equil_and_run, run_args))
            species = results[0]["species"]
            dE_rel = float(np.mean([r["dE_rel"] for r in results]))

            snaps_eq = [s for r in results for s in r["snaps_eq"]]
            snaps_md = [s for r in results for s in r["snaps_md"]]
            snaps_bd = [s for r in results for s in r["snaps_bd"]]
            all_snaps = snaps_eq + snaps_md + snaps_bd
            r_grid, g_all, k_grid, S_grid, c2_k, c2_spline = compute_static_c2_and_g(model, all_snaps, species, L)
            _, g_md, _, _, _, _ = compute_static_c2_and_g(model, snaps_md, species, L)
            _, g_bd, _, _, _, _ = compute_static_c2_and_g(model, snaps_bd, species, L)
            g_rmse = float(np.sqrt(np.mean((g_md - g_bd) ** 2)))

            rpa_ratio = float("nan")
            if model == "GCM":
                r_chk = np.linspace(0.7, 1.4, 30)
                rpa_ratio = float(np.median(c2_spline[(0, 0)](r_chk) / ((2.0 * r_chk * np.exp(-r_chk ** 2)) / T)))
            elif model == "WCA":
                r_chk = np.linspace(0.96, 1.08, 20)
                ir = 1.0 / r_chk
                rpa_ratio = float(np.median(c2_spline[(0, 0)](r_chk) / ((24.0 * ir ** 7 * (2.0 * ir ** 6 - 1.0)) / T)))

            rc2_args = [(model, r["pos_md"], r["pos_bd"], species, Ns, masses, T, rho, kvecs, kmags, c2_spline, k_grid, c2_k, L) for r in results]
            rc2_res = list(ex.map(_worker_eval_rc2, rc2_args))
            Rc2_mds = [x_r[0] for x_r in rc2_res]; Rc2_bds = [x_r[1] for x_r in rc2_res]

            def corr_multi(A_list, B_list, n_lags):
                out = np.zeros((n_lags, Ns, Ns), dtype=np.float64)
                for A, B in zip(A_list, B_list):
                    nt = A.shape[0]
                    for lag in range(n_lags):
                        out[lag] += np.real(np.einsum("tak,tbk->ab", np.conj(A[:nt - lag]), B[lag:])) / ((nt - lag) * len(kmags))
                return out / (len(A_list) * N)

            nt_md = results[0]["rho_md"].shape[0]; nt_bd = results[0]["rho_bd"].shape[0]
            nl_md = min(nt_md // 2 + 12, nt_md - 4); nl_bd = min(nt_bd // 2 + 12, nt_bd - 4)
            t_md = np.arange(nl_md) * spec["dt_md"] * spec["stride_md"]
            t_bd = np.arange(nl_bd) * spec["dt_bd"] * spec["stride_bd"]

            rho_mds = [r["rho_md"] for r in results]; Rp_mds = [r["Rp_md"] for r in results]
            Rk_mds = [r["Rk_md"] for r in results]
            rho_bds = [r["rho_bd"] for r in results]; Rp_bds = [r["Rp_bd"] for r in results]
            F_md = corr_multi(rho_mds, rho_mds, nl_md); F_bd = corr_multi(rho_bds, rho_bds, nl_bd)
            S_k_md = 0.5 * (F_md[0] + F_md[0].T); S_k_bd = 0.5 * (F_bd[0] + F_bd[0].T)
            S_inv_md = np.linalg.inv(S_k_md); S_inv_bd = np.linalg.inv(S_k_bd)

            # Live Request #3 analytical orthogonality check (corrected vs. old wrong sign)!
            vth2 = T / masses
            P_ana_md = +1j * k_mean * vth2[:, None] * (np.eye(Ns) - x[:, None] * S_inv_md)
            P_ana_bd = +1j * k_mean * vth2[:, None] * (np.eye(Ns) - x[:, None] * S_inv_bd)
            Rp_ana_md = [hp + np.einsum("ab,tbk->tak", P_ana_md, rh) for hp, rh in zip(Rp_mds, rho_mds)]
            Rp_ana_bd = [hp + np.einsum("ab,tbk->tak", P_ana_bd, rh) for hp, rh in zip(Rp_bds, rho_bds)]
            Rp_old_md = [hp - np.einsum("ab,tbk->tak", P_ana_md, rh) for hp, rh in zip(Rp_mds, rho_mds)]

            def check_orth(R_list, rh_list, S_ref):
                C = np.zeros((Ns, Ns), dtype=np.complex128); cnt = 0
                for Ra, rha in zip(R_list, rh_list):
                    C += np.einsum("tak,tbk->ab", np.conj(rha), Ra) / (N * len(kmags)); cnt += Ra.shape[0]
                C /= cnt
                R2 = np.mean([np.mean(np.abs(Ra) ** 2, axis=(0, 2)) / N for Ra in R_list], axis=0)
                return float(np.max(np.abs(C) / np.sqrt(np.outer(np.diag(S_ref), np.maximum(R2, 1e-18)))))

            orth_md = check_orth(Rp_ana_md, rho_mds, S_k_md)
            orth_bd = check_orth(Rp_ana_bd, rho_bds, S_k_bd)
            orth_old = check_orth(Rp_old_md, rho_mds, S_k_md)

            def ortho_mode(M_list, R_list, S_inv_ref):
                C = np.zeros((Ns, Ns), dtype=np.complex128); cnt = 0
                for Ma, Ra in zip(M_list, R_list):
                    C += np.einsum("tak,tbk->ab", Ma, np.conj(Ra)) / (N * len(kmags)); cnt += Ma.shape[0]
                P = (C / cnt) @ S_inv_ref
                return [Ma - np.einsum("ab,tbk->tak", P, Ra) for Ma, Ra in zip(M_list, R_list)]

            RpQ_mds = ortho_mode(Rp_mds, rho_mds, S_inv_md); Rc2Q_mds = ortho_mode(Rc2_mds, rho_mds, S_inv_md)
            RpQ_bds = ortho_mode(Rp_bds, rho_bds, S_inv_bd); Rc2Q_bds = ortho_mode(Rc2_bds, rho_bds, S_inv_bd)

            norm_mat = (k_mean * k_mean) * np.outer(vth2, vth2 * x)
            Mpp_md = corr_multi(RpQ_mds, RpQ_mds, nl_md) / norm_mat[None, :, :]
            Mkk_md = corr_multi(Rk_mds, Rk_mds, nl_md) / norm_mat[None, :, :]
            Mkp_md = 0.5 * (corr_multi(Rk_mds, RpQ_mds, nl_md) + corr_multi(RpQ_mds, Rk_mds, nl_md)) / norm_mat[None, :, :]
            Mun_md = Mpp_md + Mkk_md + 2.0 * Mkp_md
            Moff_md = corr_multi(Rc2Q_mds, Rc2Q_mds, nl_md) / norm_mat[None, :, :]
            Mun_bd = corr_multi(RpQ_bds, RpQ_bds, nl_bd) / norm_mat[None, :, :]
            Moff_bd = corr_multi(Rc2Q_bds, Rc2Q_bds, nl_bd) / norm_mat[None, :, :]

            Mmct0 = compute_mct_t0_live(model, k_mean, k_grid, S_grid, c2_k)
            mN0 = float(Mun_md[0, 0, 0]); mp0 = float(Mpp_md[0, 0, 0]); mk0 = float(Mkk_md[0, 0, 0])
            mB0 = float(Mun_bd[0, 0, 0])
            moff0 = float(0.5 * (Moff_md[0, 0, 0] + Moff_bd[0, 0, 0]))
            mmct0 = float(Mmct0[0, 0])
            R_stat = moff0 / mp0
            e_s = (moff0 - mB0) / mB0; e_d = (mmct0 - moff0) / mB0
            C0_bd = (abs(e_s) + abs(e_d)) / max(abs(e_s + e_d), 1e-12)
            i_rec = int(np.argmin(Mun_md[:min(40, nl_md), 0, 0]))
            min_2kp = float(np.min(2.0 * Mkp_md[:min(40, nl_md), 0, 0]))
            moff_rec = float(Moff_md[i_rec, 0, 0])
            I_2kp = float(np.trapezoid(2.0 * Mkp_md[:, 0, 0], t_md))

            wca_res_un = wca_res_pp = float("nan")
            if model == "WCA":
                S0 = float(S_k_md[0, 0])
                Om2 = (k_mean * k_mean * T / masses[0]) / S0
                sc = k_mean * k_mean * T / masses[0]
                t_ext = np.linspace(0.0, 3.6, 451)
                Fu = solve_gle_newtonian_scalar(t_ext, np.interp(t_ext, t_md, Mun_md[:, 0, 0], right=0.0) * sc, S0, Om2) / S0
                Fp = solve_gle_newtonian_scalar(t_ext, np.interp(t_ext, t_md, Mpp_md[:, 0, 0], right=0.0) * sc, S0, Om2) / S0
                wca_res_un = float(np.std(Fu[t_ext >= 1.8]))
                wca_res_pp = float(np.std(Fp[t_ext >= 1.8]))
                wca_cache = (all_snaps, species, L, kvecs, kmags, k_grid, c2_k, c2_spline)

            summary[model] = {
                "mN0": mN0, "mp0": mp0, "mk0": mk0, "mB0": mB0, "R_stat": R_stat, "C0_bd": C0_bd,
                "orth_md": orth_md, "orth_bd": orth_bd, "orth_old": orth_old,
                "dE_rel": dE_rel, "g_rmse": g_rmse, "rpa_ratio": rpa_ratio,
                "min_2kp": min_2kp, "I_2kp": I_2kp, "moff_rec": moff_rec,
                "wca_res_un": wca_res_un, "wca_res_pp": wca_res_pp,
            }
            print(f"  [4a-{model:4s}] ({time.time()-t0:4.1f}s) MD={mN0:5.2f} ({mp0:5.2f}+{mk0:4.2f}) vs BD={mB0:5.2f} | "
                  f"orth(MD/BD)={orth_md:.4f}/{orth_bd:.4f} (old={orth_old:.3f}) | "
                  f"R_stat={R_stat:5.2f}x, C0_BD={C0_bd:5.1f}x | min2kp={min_2kp:+.2f}, MoffRec={moff_rec:+.2f}")
            if model == "WCA":
                print(f"            Live WCA GLE resonance tail: std(F_un^MD)={wca_res_un:.3f} (undamped!) vs std(F_pp^MD)={wca_res_pp:.3f} (damped!)")

    verify_theorem_3_live(*wca_cache)

    # Live cross-model assertions
    for model in models_order:
        s = summary[model]
        assert s["dE_rel"] < 0.05 and s["g_rmse"] < 0.12
        assert abs(s["mk0"] - 2.0) < 0.25
        assert abs(s["mN0"] - (2.0 + s["mB0"])) / s["mN0"] < 0.09
        assert s["orth_md"] < 0.05 and s["orth_bd"] < 0.08 and s["orth_old"] > 0.20
        assert s["min_2kp"] < -0.8 and s["I_2kp"] < 0.0
    assert 0.85 < summary["GCM"]["rpa_ratio"] < 1.15
    assert summary["WCA"]["rpa_ratio"] > 1.3 * summary["GCM"]["rpa_ratio"]
    assert summary["WCA"]["wca_res_un"] > 0.20 and summary["WCA"]["wca_res_pp"] < 0.4 * summary["WCA"]["wca_res_un"]
    assert summary["GCM"]["R_stat"] < summary["WCA"]["R_stat"] < summary["KALJ"]["R_stat"] < summary["NTW"]["R_stat"]
    assert summary["GCM"]["R_stat"] < 1.25 and summary["NTW"]["R_stat"] > 5.5
    assert summary["GCM"]["C0_bd"] < 3.0 and summary["GCM"]["C0_bd"] < summary["KALJ"]["C0_bd"] and summary["NTW"]["C0_bd"] > 20.0
    assert summary["KALJ"]["moff_rec"] < 0.0 and summary["NTW"]["moff_rec"] < 0.0
    print("  [PASS] Suite 4 live matched-structure MD vs BD & Theorem 3 verified!")


def main():
    t_start = time.time()
    print("=" * 78)
    print("PC-004654 OFFLINE VERIFICATION SUITE (Pure Python + NumPy + SciPy)")
    print(f"Data directory: {DATA_DIR}")
    print("=" * 78)
    run_suite_1()
    run_suite_2()
    run_suite_3_data_audit()
    run_suite_4_live()
    print("\n" + "=" * 78)
    print(f"ALL VERIFICATION SUITES PASSED SUCCESSFULLY in {time.time() - t_start:.1f}s!")
    print("=" * 78)


if __name__ == "__main__":
    main()
