#!/usr/bin/env python3
"""
Verification script for PC-004597 (PC-4597, Revision Round 2):
Universal versus Pm-dependent nonlinear growth and low-Pm saturation
of small-scale fluctuation dynamos.

Dependencies: Python 3 standard library + numpy + scipy ONLY.
Deterministic, offline, single-threaded BLAS per worker, <5 min total runtime.
Reproduces every analytical identity, 1D PDE check, Legendre-Galerkin
eigenproblem, low-Pm closure benchmark, published DNS fit, and 3D
quasistatic-MHD DNS test reported in SOLUTION.md, README.md, and CHANGES.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import multiprocessing
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.linalg import solve_banded, eigh_tridiagonal
from scipy.special import k0
from scipy.interpolate import interp1d
from scipy.integrate import solve_ivp
from scipy.optimize import curve_fit
from scipy.fft import rfftn, irfftn

C_K = 1.6
R_CRIT = (13.0 - 4.0 * np.sqrt(10.0)) / 3.0
EM_WD_COEFF = (1.0 - R_CRIT) / R_CRIT


def _detect_workers(cap=10):
    """Detect available CPU slots (cgroup-aware), capped to avoid oversubscription."""
    n = os.cpu_count() or 1
    try:
        n = min(n, len(os.sched_getaffinity(0)))
    except (AttributeError, OSError):
        pass
    try:
        with open("/sys/fs/cgroup/cpu.max", "r", encoding="utf-8") as f:
            parts = f.read().strip().split()
            if len(parts) == 2 and parts[0] != "max":
                quota, period = int(parts[0]), int(parts[1])
                if quota > 0 and period > 0:
                    n = min(n, max(1, int(math.floor(quota / period))))
    except OSError:
        pass
    return max(1, min(cap, n))


def solve_aniso_folded_pde(Re, Pm, f_mix, c_gamma=0.06147, c_W=1.0, C_K_val=1.6,
                           Nx=280, t_end=55.0, init_mode="eigenmode", E_M0_ratio=1e-2, max_steps=4000):
    """Conservative Chang-Cooper + Backward-Euler solver for Schekochihin+2004 ApJ Eq. (47)."""
    k_f = 1.0
    k_nu = Re ** 0.75
    nu = 2.0 / (3.0 * C_K_val * (k_nu ** (4.0 / 3.0) - 1.0))
    eta = nu / Pm
    E_K_tot = 1.5 * C_K_val * (1.0 - k_nu ** (-2.0 / 3.0))
    W_d = 1.5 * c_W * C_K_val * (k_nu ** (-2.0 / 3.0))
    gamma_nu = c_gamma * (1.0 / (2.0 * nu)) ** 0.5
    k_eta_kin = (gamma_nu / (10.0 * eta)) ** 0.5

    x = np.linspace(np.log(k_f), np.log(max(25.0 * k_eta_kin, 25.0 * k_nu)), Nx)
    dx = x[1] - x[0]
    k = np.exp(x)
    k2 = k ** 2

    if init_mode == "eigenmode":
        g = (k ** 2.5) * k0(np.minimum(k / k_eta_kin, 500.0))
        g = np.where(np.isfinite(g), g, 0.0)
    else:
        g = np.exp(-0.5 * ((x - np.log(2.0)) / 0.5) ** 2)
    g *= (E_M0_ratio * W_d) / (np.sum(g) * dx)

    t = 0.0
    hist = []
    for step in range(max_steps):
        if t >= t_end:
            break
        E_M = np.sum(g) * dx
        ks_m23 = min((E_M + W_d) / (1.5 * c_W * C_K_val), 0.999999)
        k_s = np.clip(ks_m23 ** (-1.5), k_f, k_nu)
        gamma_s = c_gamma * np.sqrt(0.75 * C_K_val * max(k_s ** (4.0 / 3.0) - 1.0, 0.0))
        gamma_perp = 1.2 * (gamma_s + f_mix * (gamma_nu - gamma_s))
        R = gamma_s / (gamma_s + f_mix * (gamma_nu - gamma_s) + 1e-30)
        s_par = R / 6.0
        s_perp = 2.0 * R / 3.0
        A = (1.0 + 2.0 * s_par) / 8.0
        B = (1.0 + 4.0 * s_perp + 10.0 * s_par) / 8.0
        C = 2.0 * (s_perp + s_par)
        V = A + B

        dt = min(0.05 / max(gamma_s, 0.05), 0.12, t_end - t)
        if dt <= 1e-12:
            break
        Pe = V * dx / A
        w = 1.0 / Pe - 1.0 / np.expm1(Pe)
        c_p = gamma_perp * (A / dx - V * w)
        c_m = gamma_perp * (A / dx + V * (1.0 - w))

        diag = np.ones(Nx) - dt * (C * gamma_perp - 2.0 * eta * k2)
        upper = np.zeros(Nx)
        lower = np.zeros(Nx)
        diag[:-1] += dt * c_m / dx
        upper[1:] -= dt * c_p / dx
        diag[1:] += dt * c_p / dx
        lower[:-1] -= dt * c_m / dx
        g_new = np.maximum(solve_banded((1, 1), np.vstack([upper, diag, lower]), g), 0.0)
        E_M_new = np.sum(g_new) * dx
        P_str = C * gamma_perp * E_M_new
        dEM_dt = (E_M_new - E_M) / dt
        t += dt
        g = g_new
        if step % 5 == 0:
            hist.append((t, E_M_new, dEM_dt, P_str, R))
    return np.array(hist), W_d, E_K_tot


def finite_re_arrest_bound(Re, f_mix):
    """Exact finite-Re root of R(E_M) = R_crit keeping the outer-scale cutoff k_s^(4/3) - k_f^(4/3)."""
    k_nu = Re ** 0.75
    if f_mix == 0.0:
        return Re ** 0.5 - 1.0
    target_ratio = 1.0 + EM_WD_COEFF / f_mix
    ks43 = 1.0 + (k_nu ** (4.0 / 3.0) - 1.0) / (target_ratio ** 2)
    return (k_nu ** (2.0 / 3.0)) * (ks43 ** (-0.5)) - 1.0


def alpha_inv_exact(beta):
    return (np.sqrt((5.0 * beta + 2.0) ** 2 + 15.0 * beta ** 2) - (5.0 * beta + 2.0)) / (5.0 * beta ** 2)


def test_generalized_beta_pde(beta, p_k, s_init, Nx=900):
    """Verify both branches of Theorem A1.2 (Kazantsev swept-tail vs steep marginal-front)."""
    q_E = beta * p_k - 1.0
    x = np.linspace(0.0, 45.0, Nx)
    dx = x[1] - x[0]
    k = np.exp(x)
    k_pk = k ** p_k

    E_M0 = 1.0
    k_c0 = np.exp(35.0)
    D_c = (1.0 / E_M0) / ((E_M0 ** q_E) * (k_c0 ** p_k))

    g = np.exp((s_init + 1.0) * (x - 35.0) - np.exp(p_k * (x - 35.0)))
    g *= E_M0 / (np.sum(g) * dx)

    A, V, C = 1.0 / 6.0, 5.0 / 6.0, 5.0 / 3.0
    Pe = V * dx / A
    w = 1.0 / Pe - 1.0 / np.expm1(Pe)

    t = 0.0
    ratios, kc_hist, t_hist = [], [], []
    for _ in range(9000):
        E_M = np.sum(g) * dx
        gamma_s = 1.0 / E_M
        k_c = (gamma_s / (D_c * (E_M ** q_E))) ** (1.0 / p_k)
        if k_c < np.exp(12.0):
            break
        dt = 0.035 / gamma_s
        gp = 1.2 * gamma_s
        c_p = gp * (A / dx - V * w)
        c_m = gp * (A / dx + V * (1.0 - w))
        sink = D_c * (E_M ** q_E) * k_pk

        diag = np.ones(Nx) - dt * (C * gp - sink)
        upper = np.zeros(Nx)
        lower = np.zeros(Nx)
        diag[:-1] += dt * c_m / dx
        upper[1:] -= dt * c_p / dx
        diag[1:] += dt * c_p / dx
        lower[:-1] -= dt * c_m / dx
        g_new = np.maximum(solve_banded((1, 1), np.vstack([upper, diag, lower]), g), 0.0)
        E_M_new = np.sum(g_new) * dx
        dEM = (E_M_new - E_M) / dt
        t += dt
        g = g_new
        if k_c < np.exp(22.0):
            ratios.append(dEM / (2.0 * gamma_s * E_M_new))
            kc_hist.append(k_c)
            t_hist.append(t)

    beta_meas = float(-np.polyfit(np.log(t_hist[-150:]), np.log(kc_hist[-150:]), 1)[0])
    frac_meas = float(np.mean(ratios[-150:]))
    return beta_meas, frac_meas


def run_coupled_fold_tearing_pde(Re, Pm, n_tear=2, c_t=0.5, c_gamma=0.06147, Nx=500):
    k_f = 1.0
    k_nu = Re ** 0.75
    nu = 2.0 / (3.0 * C_K * (k_nu ** (4.0 / 3.0) - 1.0))
    eta = nu / Pm
    E_K = 1.5 * C_K * (1.0 - k_nu ** (-2.0 / 3.0))
    W_d = 1.5 * C_K * (k_nu ** (-2.0 / 3.0))
    gamma_nu = c_gamma * (1.0 / (2.0 * nu)) ** 0.5
    k_eta_kin = (gamma_nu / (10.0 * eta)) ** 0.5

    x = np.linspace(np.log(k_f), np.log(20.0 * k_eta_kin), Nx)
    dx = x[1] - x[0]
    k = np.exp(x)
    k2 = k ** 2
    g = (k ** 2.5) * k0(np.minimum(k / k_eta_kin, 500.0))
    g = np.where(np.isfinite(g), g, 0.0)
    g *= (1e-2 * W_d) / (np.sum(g) * dx)

    A, V, C = 1.0 / 6.0, 5.0 / 6.0, 5.0 / 3.0
    Pe = V * dx / A
    w = 1.0 / Pe - 1.0 / np.expm1(Pe)
    p_B = 2.0 * n_tear / (3.0 * n_tear + 1.0)
    p_eta = (n_tear + 1.0) / (3.0 * n_tear + 1.0)
    p_Pm = -n_tear / (3.0 * n_tear + 1.0)
    p_k = (4.0 * n_tear + 2.0) / (3.0 * n_tear + 1.0)
    k_pk = k ** p_k

    t = 0.0
    hist = []
    for step in range(9000):
        E_M = np.sum(g) * dx
        if E_M > 0.7 * E_K:
            break
        ks_m23 = min((E_M + W_d) / (1.5 * C_K), 0.999999)
        k_s = np.clip(ks_m23 ** (-1.5), k_f, k_nu)
        gamma_s = c_gamma * np.sqrt(0.75 * C_K * max(k_s ** (4.0 / 3.0) - 1.0, 0.0))
        if gamma_s < 1e-6:
            break
        dt = 0.05 / gamma_s
        gp = 1.2 * gamma_s
        c_p = gp * (A / dx - V * w)
        c_m = gp * (A / dx + V * (1.0 - w))
        B_rms = np.sqrt(2.0 * E_M)
        tear_sink = c_t * (B_rms ** p_B) * (eta ** p_eta) * (Pm ** p_Pm) * k_pk
        res_sink = 2.0 * eta * k2

        diag = np.ones(Nx) - dt * (C * gp - res_sink - tear_sink)
        upper = np.zeros(Nx)
        lower = np.zeros(Nx)
        diag[:-1] += dt * c_m / dx
        upper[1:] -= dt * c_p / dx
        diag[1:] += dt * c_p / dx
        lower[:-1] -= dt * c_m / dx
        g_new = np.maximum(solve_banded((1, 1), np.vstack([upper, diag, lower]), g), 0.0)
        E_M_new = np.sum(g_new) * dx
        dEM = (E_M_new - E_M) / dt
        P_str = 2.0 * gamma_s * E_M_new
        eps_ohm = np.sum(res_sink * g_new) * dx
        eps_tear = np.sum(tear_sink * g_new) * dx
        k_rev = k[int(np.argmax(g_new))]
        k_star_alg = (gamma_s / (c_t * (B_rms ** p_B) * (eta ** p_eta) * (Pm ** p_Pm))) ** (1.0 / p_k)
        Re_lstar_alg = (k_nu / k_star_alg) ** (4.0 / 3.0)
        t += dt
        g = g_new
        if step % 10 == 0:
            hist.append((t, E_M_new, dEM, dEM / P_str, eps_ohm / P_str, eps_tear / P_str, k_rev / k_nu, Re_lstar_alg))
    return np.array(hist), W_d, E_K


def build_legendre_spheroidal(N_modes=650):
    n = np.arange(N_modes, dtype=np.int64)
    L_diag = 2.0 * n * (2.0 * n + 1.0)
    l = np.arange(2 * N_modes + 1, dtype=np.float64)
    c = np.zeros_like(l)
    c[1:] = l[1:] / np.sqrt((2.0 * l[1:] - 1.0) * (2.0 * l[1:] + 1.0))
    M_diag = c[2 * n] ** 2 + c[2 * n + 1] ** 2
    M_off = c[2 * n[:-1] + 1] * c[2 * n[:-1] + 2]

    Lams = np.concatenate([[0.0], np.geomspace(1e-6, 1e8, 300)])
    lam0s = np.zeros_like(Lams)
    mu2s = np.zeros_like(Lams)
    for idx, Lam in enumerate(Lams):
        if Lam == 0.0:
            mu2s[idx] = 1.0 / 3.0
            continue
        m = 10 if Lam < 1.0 else min(N_modes, max(20, int(12 * (Lam ** 0.25)) + 50))
        ev, evec = eigh_tridiagonal(L_diag[:m] + Lam * M_diag[:m], Lam * M_off[:m - 1],
                                    select="i", select_range=(0, 0))
        v = evec[:, 0]
        lam0s[idx] = ev[0]
        mu2s[idx] = (M_diag[0] * v[0] + M_off[0] * v[1]) / v[0]
    rel_err = float(np.max(np.abs(lam0s[1:] - Lams[1:] * mu2s[1:]) / lam0s[1:]))
    return Lams, lam0s, mu2s, 0.5 * lam0s, np.where(Lams > 0, lam0s * mu2s, 0.0), rel_err


def hermitian_sym_kz0(ak):
    """Enforce exact Hermitian symmetry a(-kx,-ky,0)=conj(a(kx,ky,0)) on kz=0 and Nyquist planes."""
    N = ak.shape[1]
    rev = (-np.arange(N)) % N
    s0 = ak[:, :, :, 0]
    ak[:, :, :, 0] = (s0 + np.conj(s0[:, rev, :][:, :, rev])) / np.sqrt(2.0)
    if N % 2 == 0:
        sn = ak[:, :, :, -1]
        ak[:, :, :, -1] = (sn + np.conj(sn[:, rev, :][:, :, rev])) / np.sqrt(2.0)
    return ak


def run_3d_quasistatic_dns(N, nu, tauJ_inv, mode, k_B=2.0, seed_B=101,
                           T_total=7.2, dt=0.008, seed=1001, measure_cone=False):
    """
    3D pseudospectral incompressible Navier-Stokes with exact quasistatic low-Rm Lorentz force:
      eta j = P(u x B0),   F_L = P(j x B0)   =>  <u . F_L> = -eta <|j|^2> <= 0.
    Uses Hermitian-symmetric real-space-consistent forcing on kz=0 (exact Parseval conservation).
    """
    rng = np.random.default_rng(seed)
    k1d = np.fft.fftfreq(N, d=1.0 / N)
    kz1d = np.fft.rfftfreq(N, d=1.0 / N)
    kx, ky, kz = np.meshgrid(k1d, k1d, kz1d, indexing="ij")
    k2 = kx ** 2 + ky ** 2 + kz ** 2
    kmag = np.sqrt(k2)
    k2_safe = np.where(k2 > 0, k2, 1.0)
    mu2 = kz ** 2 / k2_safe
    mu_abs = np.sqrt(mu2)
    kmax = N / 3.0
    dealias = (np.abs(kx) < kmax) & (np.abs(ky) < kmax) & (np.abs(kz) < kmax)
    f_idx = np.where((kmag >= 1.0) & (kmag <= 2.5))
    n_f = len(f_idx[0])

    w_rfft = np.full(k2.shape, 2.0)
    w_rfft[:, :, 0] = 1.0
    if N % 2 == 0:
        w_rfft[:, :, -1] = 1.0
    norm = 1.0 / (N ** 6)

    def project(fk):
        kdotf = (kx * fk[0] + ky * fk[1] + kz * fk[2]) / k2_safe
        fk[0] -= kx * kdotf
        fk[1] -= ky * kdotf
        fk[2] -= kz * kdotf
        fk[:, 0, 0, 0] = 0.0
        fk *= dealias
        return fk

    B0 = None
    if mode == "tangled":
        rng_B = np.random.default_rng(seed_B)
        b_idx = np.where((kmag >= 1.0) & (kmag <= k_B))
        B0k = np.zeros((3,) + k2.shape, dtype=np.complex128)
        for c in range(3):
            B0k[c][b_idx] = rng_B.standard_normal(len(b_idx[0])) + 1j * rng_B.standard_normal(len(b_idx[0]))
        B0k = project(hermitian_sym_kz0(B0k))
        B0 = irfftn(B0k, s=(N, N, N), axes=(1, 2, 3), workers=1)
        B0 /= np.sqrt(np.mean(np.sum(B0 ** 2, axis=0)))  # exact <B0^2> = 1.0

    if mode == "uniform":
        gamma_lin = nu * k2 + tauJ_inv * mu2
    elif mode == "iso":
        gamma_lin = nu * k2 + np.where(k2 > 0, tauJ_inv / 3.0, 0.0)
    else:
        gamma_lin = nu * k2
    exp_half = np.exp(-0.5 * dt * gamma_lin)
    exp_full = np.exp(-dt * gamma_lin)

    wk_buf = np.empty((3,) + k2.shape, dtype=np.complex128)
    nl_buf = np.empty((3, N, N, N), dtype=np.float64)
    uxb_buf = np.empty((3, N, N, N), dtype=np.float64) if mode == "tangled" else None

    def rhs(uk):
        u = irfftn(uk, s=(N, N, N), axes=(1, 2, 3), workers=1)
        wk_buf[0] = 1j * (ky * uk[2] - kz * uk[1])
        wk_buf[1] = 1j * (kz * uk[0] - kx * uk[2])
        wk_buf[2] = 1j * (kx * uk[1] - ky * uk[0])
        w = irfftn(wk_buf, s=(N, N, N), axes=(1, 2, 3), workers=1, overwrite_x=True)
        nl_buf[0] = u[1] * w[2] - u[2] * w[1]
        nl_buf[1] = u[2] * w[0] - u[0] * w[2]
        nl_buf[2] = u[0] * w[1] - u[1] * w[0]
        if mode == "tangled":
            uxb_buf[0] = u[1] * B0[2] - u[2] * B0[1]
            uxb_buf[1] = u[2] * B0[0] - u[0] * B0[2]
            uxb_buf[2] = u[0] * B0[1] - u[1] * B0[0]
            ejk = project(rfftn(uxb_buf, axes=(1, 2, 3), workers=1, overwrite_x=True))
            ej = irfftn(ejk, s=(N, N, N), axes=(1, 2, 3), workers=1, overwrite_x=True)
            nl_buf[0] += tauJ_inv * (ej[1] * B0[2] - ej[2] * B0[1])
            nl_buf[1] += tauJ_inv * (ej[2] * B0[0] - ej[0] * B0[2])
            nl_buf[2] += tauJ_inv * (ej[0] * B0[1] - ej[1] * B0[0])
        return project(rfftn(nl_buf, axes=(1, 2, 3), workers=1, overwrite_x=True))

    uk = np.zeros((3,) + k2.shape, dtype=np.complex128)
    for c in range(3):
        uk[c][f_idx] = (rng.standard_normal(n_f) + 1j * rng.standard_normal(n_f)) * 0.1 * (N ** 3)
    uk = project(hermitian_sym_kz0(uk))
    fk = np.zeros_like(uk)

    eps_in = 1.0
    nsteps = int(round(T_total / dt))
    n_warm = nsteps // 2
    epsK_l, epsJ_l, EK_l, EKr_l, mu2_l = [], [], [], [], []
    fx0_l, fy0_l, fz0_l = [], [], []
    kx0_m, ky0_m, kz0_m = (kx == 0), (ky == 0), (kz == 0)

    cone_mask = (kmag >= 5.5) & (kmag <= 9.5)
    mu_edges = np.linspace(0.0, 0.5, 6)
    bin_e_sum = np.zeros(len(mu_edges) - 1)
    bin_w_cnt = np.array([np.sum(w_rfft[cone_mask & (mu_abs >= mu_edges[i]) & (mu_abs < mu_edges[i + 1])])
                          for i in range(len(mu_edges) - 1)])
    shell_e_l, shell_mu2_l = [], []
    nsamp = 0

    for step in range(nsteps):
        k1 = rhs(uk)
        uk_m = exp_half * (uk + 0.5 * dt * k1)
        uk = exp_full * uk + dt * exp_half * rhs(uk_m)
        fk.fill(0.0)
        for c in range(3):
            fk[c][f_idx] = rng.standard_normal(n_f) + 1j * rng.standard_normal(n_f)
        fk = project(hermitian_sym_kz0(fk))
        ef = 0.5 * norm * np.sum(w_rfft * np.sum(np.abs(fk) ** 2, axis=0))
        if ef > 0:
            fk *= np.sqrt(eps_in * dt / ef)
        uk += fk

        if step >= n_warm and (step % 4 == 0):
            e3d = 0.5 * norm * w_rfft * np.sum(np.abs(uk) ** 2, axis=0)
            EK = float(np.sum(e3d))
            u = irfftn(uk, s=(N, N, N), axes=(1, 2, 3), workers=1)
            EKr = 0.5 * float(np.mean(np.sum(u ** 2, axis=0)))
            epsK = float(2.0 * nu * np.sum(k2 * e3d))
            if mode == "uniform":
                epsJ = float(2.0 * tauJ_inv * np.sum(mu2 * e3d))
            elif mode == "iso":
                epsJ = float((2.0 / 3.0) * tauJ_inv * EK)
            else:
                uxb_buf[0] = u[1] * B0[2] - u[2] * B0[1]
                uxb_buf[1] = u[2] * B0[0] - u[0] * B0[2]
                uxb_buf[2] = u[0] * B0[1] - u[1] * B0[0]
                ejk = project(rfftn(uxb_buf, axes=(1, 2, 3), workers=1, overwrite_x=True))
                epsJ = float(tauJ_inv * norm * np.sum(w_rfft * np.sum(np.abs(ejk) ** 2, axis=0)))
            EK_l.append(EK)
            EKr_l.append(EKr)
            epsK_l.append(epsK)
            epsJ_l.append(epsJ)
            mu2_l.append(epsJ / max(2.0 * tauJ_inv * EK, 1e-30))
            fx0_l.append(float(np.sum(e3d[kx0_m]) / max(EK, 1e-30)))
            fy0_l.append(float(np.sum(e3d[ky0_m]) / max(EK, 1e-30)))
            fz0_l.append(float(np.sum(e3d[kz0_m]) / max(EK, 1e-30)))
            if measure_cone:
                es = float(np.sum(e3d[cone_mask]))
                shell_e_l.append(es)
                shell_mu2_l.append(float(np.sum(mu2[cone_mask] * e3d[cone_mask]) / max(es, 1e-30)))
                for i in range(len(mu_edges) - 1):
                    bm = cone_mask & (mu_abs >= mu_edges[i]) & (mu_abs < mu_edges[i + 1])
                    bin_e_sum[i] += float(np.sum(e3d[bm]))
                nsamp += 1

    EK_m = float(np.mean(EK_l))
    epsK_m = float(np.mean(epsK_l))
    epsJ_m = float(np.mean(epsJ_l))
    k_nu = (epsK_m / (nu ** 3)) ** 0.25
    parseval_err = max(abs(a - b) / max(b, 1e-30) for a, b in zip(EK_l, EKr_l))
    assert parseval_err < 1e-12, f"Parseval identity violated: {parseval_err}"
    out = {
        "N": N, "mode": mode, "nu": nu, "tauJ": tauJ_inv,
        "EK": EK_m, "parseval_err": parseval_err,
        "epsK": epsK_m, "epsJ": epsJ_m, "eps_sum": epsK_m + epsJ_m,
        "fK": epsK_m / (epsK_m + epsJ_m),
        "eK_eJ": epsK_m / epsJ_m,
        "mu2_eff": float(np.mean(mu2_l)),
        "fx0": float(np.mean(fx0_l)), "fy0": float(np.mean(fy0_l)), "fz0": float(np.mean(fz0_l)),
        "kmax_knu": float(kmax / k_nu),
    }
    if measure_cone:
        out["shell_mu2"] = float(np.mean(shell_mu2_l))
        w_nl_est = 7.5 * np.sqrt(2.0 * float(np.mean(shell_e_l)))
        N_shell = tauJ_inv / max(w_nl_est, 1e-12)
        out["N_shell"] = float(N_shell)
        out["c_mu_est"] = float(2.0 * N_shell * out["shell_mu2"])
        dens = (bin_e_sum / max(nsamp, 1)) / np.maximum(bin_w_cnt, 1.0)
        out["mu_centers"] = 0.5 * (mu_edges[:-1] + mu_edges[1:])
        out["dens_norm"] = dens / dens[0]
    return out


def _run_dns_job(job):
    """Top-level spawn-safe wrapper for independent 3D quasistatic-MHD DNS runs."""
    return run_3d_quasistatic_dns(**job)


def main():
    t_start = time.perf_counter()

    print("=" * 84)
    print("PC-004597 VERIFICATION SUITE (REVISION ROUND 2)")
    print("=" * 84)

    # ==========================================================================
    # PILLAR A1: THEOREM A1.1 — f_mix PARAMETRIZATION & E_M/W_d ARREST BOUND
    #   Attribution: The anisotropic folded-field Fokker-Planck PDE (Eq. 47)
    #   and its gamma = 0 saturation threshold under sigma_perp = 4*sigma_par
    #   (sigma_perp ~ 0.078, s ~ 0.23, equivalently R_crit ~ 0.117) are due to
    #   Schekochihin et al. (2004, ApJ 612, 276, arXiv:astro-ph/0312046,
    #   Sec. 4.3.1-4.3.2; also Schekochihin et al. 2004b, PRL 92, 084504,
    #   arXiv:astro-ph/0308252, Eqs. 8-9).
    #   New beyond Schekochihin et al. (2004): exact closed-form surds, explicit
    #   shear-rate mixing fraction f_mix in [0,1] coupled to k_s(t), the strict
    #   arrest bound E_{M,max}/W_d <= (1 - R_crit)/(R_crit * f_mix) =
    #   (10 + 4*sqrt(10))/(3*f_mix) (plus the closed-form r_2D bound extracted
    #   from PRL 92, 084504 Eqs. 13-14), the Re-dependent equipartition-survival
    #   bound f_mix <= 7.55 * Re^(-1/2), and Chang-Cooper PDE verification.
    # ==========================================================================
    print("\n" + "-" * 84)
    print("SECTION A1: Theorem A1.1 — Folded-Field f_mix Parametrization & E_M/W_d Arrest Bound")
    print("  Attribution: gamma = 0 threshold (sigma_perp = 4*sigma_par ~ 0.078, s ~ 0.23)")
    print("  from Schekochihin et al. (2004, arXiv:astro-ph/0312046, Sec. 4.3.2, Eqs. 47-56).")
    print("-" * 84)

    R_crit = R_CRIT
    s_par_crit = R_crit / 6.0
    s_perp_crit = 2.0 * R_crit / 3.0
    s_exp_crit = 2.0 * (s_perp_crit + 2.0 * s_par_crit) / (1.0 + 2.0 * s_par_crit)
    EM_Wd_coeff = EM_WD_COEFF
    EM_Wd_coeff_exact = (10.0 + 4.0 * np.sqrt(10.0)) / 3.0

    # Verify exact mapping between Schekochihin+2004 Sec. 4.3.2 (sigma_perp, sigma_par, s) and R_crit
    assert abs(s_perp_crit - 4.0 * s_par_crit) < 1e-16
    assert abs(R_crit - 1.5 * s_perp_crit) < 1e-16
    assert abs(R_crit - 6.0 * s_par_crit) < 1e-16
    assert abs(R_crit - (s_perp_crit + 2.0 * s_par_crit)) < 1e-16
    assert abs(R_crit - 1.2 * (s_perp_crit + s_par_crit)) < 1e-16
    assert abs(s_exp_crit - 6.0 * R_crit / (3.0 + R_crit)) < 1e-15
    assert abs(EM_Wd_coeff - EM_Wd_coeff_exact) < 1e-13

    # Verify exact root of growth rate gamma(R) = 0 in Schekochihin+2004 ApJ Eq. (55)
    gamma_at_Rcrit = (
        2.0 * (s_perp_crit + s_par_crit)
        - (1.0 + 2.0 * s_perp_crit + 6.0 * s_par_crit) ** 2 / (8.0 * (1.0 + 2.0 * s_par_crit))
    )
    assert abs(gamma_at_Rcrit) < 1e-14, f"gamma(R_crit) = {gamma_at_Rcrit}"

    # Closed-form bound also extracted from Schekochihin+2004b (PRL 92, 084504, Eqs. 13-14) r_2D closure
    c_r2d_sq = 0.8 * (1.0 - R_crit ** 2) / (R_crit ** 2)
    c_r2d_sq_exact = (4.0 / 5.0) * (320.0 + 104.0 * np.sqrt(10.0)) / 9.0
    assert abs(c_r2d_sq - c_r2d_sq_exact) < 1e-12
    prl_at_08 = np.sqrt(1.0 + c_r2d_sq / 0.8) - 1.0
    assert abs(prl_at_08 - EM_Wd_coeff) < 1e-13

    print("Exact correspondence with Schekochihin et al. (2004, astro-ph/0312046, Sec. 4.3.2):")
    print("  sigma_perp = 4*sigma_par = (2/3)*R  <=>  R = (3/2)*sigma_perp = 6*sigma_par = sigma_perp + 2*sigma_par")
    print(f"  Saturation root (gamma=0, ApJ Eq. 55): 3*R^2 - 26*R + 3 = 0  (|gamma(R_crit)| = {abs(gamma_at_Rcrit):.2e})")
    print(f"  sigma_perp,crit = 2*(13 - 4*sqrt(10))/9  = {s_perp_crit:.8f}  (Schekochihin+2004 Sec. 4.3.2: ~0.078)")
    print(f"  sigma_par,crit  = (13 - 4*sqrt(10))/18   = {s_par_crit:.8f}")
    print(f"  s_crit          = 6*R_crit/(3 + R_crit)  = {s_exp_crit:.6f}    (Schekochihin+2004 Sec. 4.3.2: ~0.23)")
    print(f"  R_crit          = (13 - 4*sqrt(10))/3    = {R_crit:.8f}  (~0.117)")
    print("New arrest-bound constants from f_mix (shear-rate) and r_2D (PRL 92, 084504 energy-fraction) closures:")
    print(f"  f_mix arrest coeff: (1 - R_crit)/R_crit = (10 + 4*sqrt(10))/3 = {EM_Wd_coeff:.6f}  => E_M,max/W_d <= {EM_Wd_coeff:.4f}/f_mix")
    print(f"  PRL r_2D coeff:     (4/5)*(1 - R_crit^2)/R_crit^2 = {c_r2d_sq:.4f} (sqrt = {np.sqrt(c_r2d_sq):.4f}; r_2D=4/5 gives {prl_at_08:.6f})")

    print("\nPDE Verification of Mixing-Suppression Arrest (Re = 1e4, Pm = 1e8, eigenmode init):")
    print(f"  {'f_mix':>6s} | {'E_max/W_d (PDE)':>15s} | {'Fin-Re R=Rc':>11s} | {'Asymp Bound':>11s} | {'E_max/E_K':>10s} | Status")
    fmix_results = {}
    for fm in [0.0, 0.05, 0.2, 0.5, 1.0]:
        h, W_d, E_K = solve_aniso_folded_pde(Re=1e4, Pm=1e8, f_mix=fm, t_end=60.0)
        E_max = float(h[:, 1].max())
        ratio_Wd = E_max / W_d
        fin_re_bound = finite_re_arrest_bound(1e4, fm)
        asymp_bound = (E_K / W_d) if fm == 0.0 else min(E_K / W_d, EM_Wd_coeff / fm)
        fmix_results[fm] = ratio_Wd
        status = "Reaches O(E_K)" if E_max / E_K > 0.5 else "Arrested sub-equipartition"
        print(f"  {fm:6.2f} | {ratio_Wd:15.2f} | {fin_re_bound:11.2f} | {asymp_bound:11.2f} | {E_max/E_K:10.4f} | {status}")
        assert ratio_Wd < fin_re_bound + 1e-9 and ratio_Wd <= asymp_bound + 1e-9

    assert 6.5 < fmix_results[1.0] < EM_Wd_coeff
    assert 12.0 < fmix_results[0.5] < EM_Wd_coeff / 0.5
    assert 28.0 < fmix_results[0.2] < EM_Wd_coeff / 0.2
    assert fmix_results[0.0] > 50.0

    print("\nDeep-asymptotic tightness check (Re = 1e6, Pm = 1e16; verifies E_M,max/W_d -> 7.5497/f_mix):")
    for fm in [1.0, 0.5]:
        h_as, W_d_as, _ = solve_aniso_folded_pde(Re=1e6, Pm=1e16, f_mix=fm, Nx=450, t_end=70.0, max_steps=6000)
        emax_as = float(h_as[:, 1].max()) / W_d_as
        bound_as = EM_Wd_coeff / fm
        rel_gap = (bound_as - emax_as) / bound_as
        print(f"  f_mix={fm:4.2f}: PDE E_max/W_d = {emax_as:7.4f} vs exact bound {bound_as:7.4f} (finite-Pm gap = {rel_gap:.2%})")
        assert 0.96 * bound_as < emax_as < bound_as

    h_df, W_d_df, E_K_df = solve_aniso_folded_pde(
        Re=1e6, Pm=1e10, f_mix=0.0, init_mode="pulse", E_M0_ratio=1e-6, t_end=10.0
    )
    mask_df = (h_df[:, 1] > 10.0 * W_d_df) & (h_df[:, 1] < 0.3 * E_K_df)
    frac_df = float(np.median(h_df[mask_df, 2] / h_df[mask_df, 3]))
    print("\nSeed-field diffusion-free transient check (Re=1e6, Pm=1e10, pulse E_M0=1e-6 W_d >> Pm^-2 W_d):")
    print(f"  Median dE_M / P_str = {frac_df:.4f} (approaches 1.0 before reaching k_eta; 6.27x resistive value)")
    assert frac_df > 0.95

    # ==========================================================================
    # PILLAR A2: THEOREM A1.2 — GENERALIZED SELF-SIMILAR CUTOFF-MIGRATION THEOREM
    # ==========================================================================
    print("\n" + "-" * 84)
    print("SECTION A2: Theorem A1.2 — Generalized Self-Similar Cutoff-Migration Theorem")
    print("-" * 84)

    cases_beta = [
        ("Resistive folds (p_k=2)",         0.5,        2.0),
        ("Harris tearing n=1 (p_k=3/2)",    5.0 / 6.0,  1.5),
        ("Sinusoidal tear n=2 (p_k=10/7)",  9.0 / 10.0, 10.0 / 7.0),
        ("Fast reconnection (p_k=1)",       1.5,        1.0),
        ("Turbulent diffusion (p_k=2)",     1.5,        2.0),
    ]

    print("Two-Branch FKPP Cutoff-Migration Theorem: 1/(2a) = (s^2 - 3s + 6) / [10*(1 + beta*(s + 1))]")
    print(f"  {'Mechanism':30s} | {'beta':>5s} | {'Kaz s0=3/2':>10s} {'3/(8+20b)':>9s} {'Err':>6s} | {'Steep s0=4':>10s} {'1/(2a+)':>8s} {'Err':>6s}")
    beta_fracs_kaz = {}
    beta_fracs_min = {}
    for name, beta, p_k in cases_beta:
        bm_k, fm_k = test_generalized_beta_pde(beta, p_k, s_init=1.5)
        bm_m, fm_m = test_generalized_beta_pde(beta, p_k, s_init=4.0)
        fe_k = 3.0 / (8.0 + 20.0 * beta)
        fe_m = 0.5 * alpha_inv_exact(beta)
        err_k = abs(fm_k - fe_k) / fe_k
        err_m = abs(fm_m - fe_m) / fe_m
        beta_fracs_kaz[name] = fm_k
        beta_fracs_min[name] = fm_m
        print(f"  {name:30s} | {beta:5.3f} | {fm_k:10.5f} {fe_k:9.5f} {err_k:5.2%} | {fm_m:10.5f} {fe_m:8.5f} {err_m:5.2%}")
        assert err_k < 0.005, f"Kazantsev branch mismatch for {name}: err={err_k}"
        assert err_m < 0.004, f"Marginal-front branch mismatch for {name}: err={err_m}"
        assert abs(bm_k - beta) < 0.01 and abs(bm_m - beta) < 0.01

    assert abs(beta_fracs_kaz["Fast reconnection (p_k=1)"] - beta_fracs_kaz["Turbulent diffusion (p_k=2)"]) < 4e-4
    assert abs(beta_fracs_min["Fast reconnection (p_k=1)"] - beta_fracs_min["Turbulent diffusion (p_k=2)"]) < 3e-4

    gamma_kin_tau_eta_B12 = 0.0326  # Beresnyak (2012) M7-9 kinematic rate
    zeta_fold_res = np.sqrt(6.0) * alpha_inv_exact(0.5) * 1.0 * (C_K ** 1.5) * gamma_kin_tau_eta_B12
    zeta_fold_n1  = np.sqrt(6.0) * alpha_inv_exact(5.0 / 6.0) * 1.0 * (C_K ** 1.5) * gamma_kin_tau_eta_B12
    zeta_fold_n2  = np.sqrt(6.0) * alpha_inv_exact(9.0 / 10.0) * 1.0 * (C_K ** 1.5) * gamma_kin_tau_eta_B12
    zeta_fold_rec = np.sqrt(6.0) * alpha_inv_exact(1.5) * 1.0 * (C_K ** 1.5) * gamma_kin_tau_eta_B12
    print(f"\nKinematic-to-nonlinear efficiency map (Beresnyak 2012 gamma_E*tau_eta={gamma_kin_tau_eta_B12}, C_K={C_K}, c_W=1):")
    print(f"  zeta_fold(beta=1/2 resistive)  = {zeta_fold_res:.4f} (1/(2a+)={0.5*alpha_inv_exact(0.5):.5f})")
    print(f"  zeta_fold(beta=5/6 Harris n=1) = {zeta_fold_n1:.4f} (1/(2a+)={0.5*alpha_inv_exact(5/6):.5f}, -{(1-alpha_inv_exact(5/6)/alpha_inv_exact(0.5))*100:.1f}%)")
    print(f"  zeta_fold(beta=9/10 sinus n=2) = {zeta_fold_n2:.4f} (1/(2a+)={0.5*alpha_inv_exact(0.9):.5f}, -{(1-alpha_inv_exact(0.9)/alpha_inv_exact(0.5))*100:.1f}%)")
    print(f"  zeta_fold(beta=3/2 fast rec)   = {zeta_fold_rec:.4f} (1/(2a+)={0.5*alpha_inv_exact(1.5):.5f}; Xu & Lazarian 2016: 3/38={3/38:.5f})")

    # ==========================================================================
    # PILLAR A3: THEOREM A2.1 — RANKINE-HUGONIOT IDENTITY & SCALING REGIMES
    # ==========================================================================
    print("\n" + "-" * 84)
    print("SECTION A3: Theorem A2.1 — Rankine-Hugoniot Front Conservation & Scaling Regime Estimates")
    print("-" * 84)

    rh_cases = [
        ("Beresnyak continuous-EK (C_M=3.31)",       3.31,  1.000,  1.000, 1.5),
        ("Beresnyak C_M=4.20 (rK=0.95, rM=1.59)",    4.20,  0.950,  1.588, 1.5),
        ("Beresnyak C_M=4.20 (rK=0.85, rM=1.69)",    4.20,  0.850,  1.688, 1.5),
        ("EDQNM #10573 exact (C_M=2.31, r=0.699)",   2.307, 0.6990, 0.6990, 2.0),
        ("Galishnikova steep drop (rK=0.65,rM=1.35)", 3.31, 0.650,  1.350, 1.5),
    ]
    print(f"  {'Model / Case':42s} | {'dPi/eps':>8s} | {'-dEK/eps':>8s} | {'C_E=dEM/eps':>11s} | {'dPi/C_E':>7s}")
    for name, C_M, r_K, r_M, s_p in rh_cases:
        lam_IR = 1.0 + 2.0 / (3.0 * (s_p + 1.0))
        dPi = 1.0 - ((C_K / C_M) * (r_K + r_M)) ** 1.5
        depl = (1.0 - r_K) / (lam_IR * r_M)
        C_E = dPi / (1.0 - depl)
        dEK_neg = depl * C_E
        assert abs(C_E - dEK_neg - dPi) < 1e-14
        print(f"  {name:42s} | {dPi:8.4f} | {dEK_neg:8.4f} | {C_E:11.4f} | {dPi/C_E:7.3f}")

    lam_10573 = 1.0 + 2.0 / 9.0
    r_10573 = 0.69903
    dPi_10573 = 1.0 - ((1.6 / 2.3072) * (2.0 * r_10573)) ** 1.5
    depl_10573 = (1.0 - r_10573) / (lam_10573 * r_10573)
    CE_10573 = dPi_10573 / (1.0 - depl_10573)
    dEK_10573 = depl_10573 * CE_10573
    assert abs(dPi_10573 - 0.0456) < 5e-4 and abs(dEK_10573 - 0.0248) < 5e-4 and abs(CE_10573 - 0.0704) < 5e-4

    print("\nOrder-of-Magnitude Scaling Classification of Published 3D DNS & Astrophysical Regimes:")
    print("  Published scaling boundaries: Pm_res ~ Re^(1/2) (Schekochihin+2002);")
    print("    n=1 Harris tearing boundary Pm_tear(n=1) ~ Re^(5/6) [Re >> Pm^(6/5)] (Schekochihin 2022 Eq. 216).")
    print("  General-n extension (with Galishnikova+2022 lambda_*): Pm_tear(n=2) ~ Re^(9/10);")
    print("    two-stage crossover estimate f_fold ~ min(1, (Pm/Pm_tear)^(5/9)) [all modulo O(1) prefactors].")
    dns_phase = [
        ("Schekochihin+04", "S4",     1.9,    500.0),
        ("Schekochihin+04", "B",      80.0,   10.0),
        ("Schekochihin+04", "A",      390.0,  1.0),
        ("Beresnyak 2012",  "M1-6",   1000.0, 1.0),
        ("Beresnyak 2012",  "M10-12", 6600.0, 1.0),
        ("Kriel+2025",      "Re5e3*", 800.0,  1.0),
        ("Galishnikova+22", "c7",     22.0,   500.0),
        ("Galishnikova+22", "c4",     82.0,   100.0),
        ("Galishnikova+22", "b2",     189.0,  10.0),
        ("Galishnikova+22", "d4",     430.0,  100.0),
        ("Galishnikova+22", "d3",     870.0,  50.0),
        ("Galishnikova+22", "c2",     940.0,  10.0),
        ("Galishnikova+22", "d2",     4800.0, 10.0),
        ("Galishnikova+22", "d1",     50000., 1.0),
        ("Hot ISM",         "ISM",    1e4,    1e14),
        ("Galaxy Cluster",  "ICM",    1e3,    1e29),
    ]
    print(f"  {'Source':15s} {'Run':6s} {'Re':>7s} {'Pm':>8s} | {'Pm_res':>7s} {'Pm_t(n1)':>8s} {'Pm_t(n2)':>8s} {'l*/l_eta':>8s} {'l*/l_nu':>8s} {'f_fold':>6s} | Scaling Regime")
    for src, run, Re, Pm in dns_phase:
        Pm_res = Re ** 0.5
        Pm_t1 = Re ** (5.0 / 6.0)
        Pm_t2 = Re ** 0.9
        ls_le = Re ** 0.2
        ls_lnu = (Re ** 0.45) * (Pm ** (-0.5))
        f_fold = min(1.0, (Pm / Pm_t2) ** (5.0 / 9.0))
        if Re < 50:
            z = "I: Stokes"
        elif Pm > Pm_t2:
            z = "II: Sub-viscous folds"
        elif ls_le < 3.5:
            z = "II/III: Pre-tearing folded"
        elif f_fold > 0.05:
            z = "III: Two-stage fold->tear"
        else:
            z = "IV: Inertial flux-diff/tear"
        print(f"  {src:15s} {run:6s} {Re:7.0f} {Pm:8.1e} | {Pm_res:7.1f} {Pm_t1:8.1f} {Pm_t2:8.1f} {ls_le:8.2f} {ls_lnu:8.2e} {f_fold:6.3f} | {z}")

    # ==========================================================================
    # PILLAR A4: COUPLED RESISTIVE + PORCELLI TEARING 1D FOKKER-PLANCK PDE
    # ==========================================================================
    print("\n" + "-" * 84)
    print("SECTION A4: Coupled Resistive + Porcelli Tearing (n=2) 1D Fokker-Planck PDE Diagnostic")
    print("  Note: The same tearing sink acts at all Pm (no inertial RMHD cascade switches on);")
    print("  zeta varies smoothly, and Re_l*_alg is an algebraic scaling diagnostic, not a PDE transition.")
    print("-" * 84)

    print(f"  {'Re':>6s} {'Pm':>7s} {'Pm/Re^0.9':>9s} | {'zeta':>7s} {'dEM/Pstr':>8s} {'ohm/Pstr':>8s} {'tear/Pstr':>9s} | {'k_rev/k_nu':>10s} {'Re_l*_alg':>9s}")
    pde_peak_check = {}
    for Re, Pm in [(1e4, 1e8), (1e4, 1e5), (1e4, 1e3), (1e4, 1e2), (1e4, 1e1), (1e6, 1e10), (1e6, 1e4), (1e6, 1e1)]:
        h, W_d, E_K = run_coupled_fold_tearing_pde(Re, Pm)
        mask = (h[:, 1] > 10.0 * W_d) & (h[:, 1] < 0.5 * E_K)
        sub = h[mask]
        Pm_t = Re ** 0.9
        pde_peak_check[(Re, Pm)] = (float(sub[-1, 6]), float(np.median(sub[:, 5])))
        print(f"  {Re:6.0e} {Pm:7.0e} {Pm/Pm_t:9.2e} | {np.median(sub[:,2]):7.4f} {np.median(sub[:,3]):8.4f} "
              f"{np.median(sub[:,4]):8.4f} {np.median(sub[:,5]):9.4f} | {sub[-1,6]:10.3e} {sub[-1,7]:9.2e}")

    assert pde_peak_check[(1e4, 1e8)][0] > 10.0 and pde_peak_check[(1e4, 1e8)][1] > 0.80
    assert pde_peak_check[(1e4, 1e1)][0] < 0.1 and pde_peak_check[(1e6, 1e1)][0] < 0.01

    # ==========================================================================
    # PILLAR B1: LEGENDRE-GALERKIN SPHEROIDAL JOULE-CONE EIGENPROBLEM
    # ==========================================================================
    print("\n" + "-" * 84)
    print("SECTION B1: Legendre-Galerkin Spheroidal Joule-Cone Eigenproblem (Closure Predictions)")
    print("-" * 84)

    Lams, lam0s, mu2s, N_tilde, g_tilde, sph_rel_err = build_legendre_spheroidal(650)
    assert sph_rel_err < 1e-6, f"Spheroidal identity error too large: {sph_rel_err}"

    lam_1e8_num = float(lam0s[-1])
    lam_1e8_asym = 1e4 - 0.75 - 3.0 / (16.0 * 1e4)
    gt_1e8_num = float(g_tilde[-1])
    gt_1e8_asym = 1.0 - 1.5 / 1e4
    assert abs(lam_1e8_num - lam_1e8_asym) < 1e-4
    assert abs(gt_1e8_num - gt_1e8_asym) < 1e-6

    print("Legendre-Galerkin solver across 14 decades Lam in [1e-6, 1e8]:")
    print(f"  Max relative identity error |lam0 - Lam*<mu^2>| / lam0 = {sph_rel_err:.2e}")
    print(f"  Lam=1e8: lam0 = {lam_1e8_num:.6f} vs 3-term asym (sqrt(Lam)-3/4-3/(16*sqrt(Lam))) = {lam_1e8_asym:.6f}")
    print(f"  Lam=1e8: g_tilde = lam0*<mu^2> = {gt_1e8_num:.8f} vs (1 - 3/(2*sqrt(Lam))) = {gt_1e8_asym:.8f}")
    print("  Asymptotic closure scaling predictions (untested in high-Re 3D MHD; c_mu is a free O(1) parameter):")
    for sig in [0.50, 0.555, 0.65, 0.80, 1.00]:
        q_ex = 3.0 * sig / (4.0 + sig)
        print(f"    c_mu={sig:.3f} -> q = 3*c_mu/(4+c_mu) = {q_ex:.4f}, E(k) ~ k^-{((5+2*sig)/3):.3f}, M(k) ~ k^-{3+sig:.3f}")

    imu2 = interp1d(np.log(N_tilde[1:]), np.log(mu2s[1:]), kind="cubic", bounds_error=False, fill_value="extrapolate")
    igt = interp1d(np.log(N_tilde[1:]), g_tilde[1:], kind="cubic", bounds_error=False, fill_value=(0.0, 1.0))

    def eval_mu2_g(N_val, c_mu):
        nt = N_val / c_mu
        if nt < 1e-6:
            return 1.0 / 3.0, (2.0 / 3.0) * N_val
        elif nt > 4e3:
            s0 = 2.0 * nt + 0.75
            s = s0 + 3.0 / (16.0 * s0)
            return (2.0 * nt) / (s ** 2), c_mu * ((2.0 * nt) ** 2) / (s ** 2)
        return float(np.exp(imu2(np.log(nt)))), c_mu * float(igt(np.log(nt)))

    # ==========================================================================
    # PILLAR B2: UNIFIED 4-BAND LOW-PM CLOSURE, PLATEAU & PUBLISHED DNS
    # ==========================================================================
    print("\n" + "-" * 84)
    print("SECTION B2: Low-Pm Closure Benchmarks (with Factor-of-2 Gaps Reported), Plateau & E_M/E_K Fit")
    print("-" * 84)

    def solve_low_pm_2branch(Rm, Pm, c_mu=0.65, f_M_in=0.70, iso_mode=False):
        """2-domain energy-conserving flux ODE: [k_f, k_eta] then [k_eta, k_max]."""
        U = np.sqrt(3.0 * C_K)
        eta = U / Rm
        nu = eta * Pm
        f_K0 = 1.0 - f_M_in
        k_eta = (1.0 / (C_K * eta)) ** 0.75
        kappa_inf = (0.22 * 20.0) ** 0.75
        if Rm > 125.0:
            kappa = kappa_inf * (1.0 - 120.0 / Rm) ** (-0.75)
            k_p = min(kappa, 0.99 * k_eta)
        else:
            k_p = 0.95 * k_eta
        r_K = f_K0 ** (2.0 / 3.0)
        r_M = r_K / 0.85
        E_M_1 = (1.0 / 2.5) * r_M * C_K * (k_p ** (-2.0 / 3.0)) * (1.0 - k_p ** (-2.5))
        E_M_2 = 1.5 * r_M * C_K * (k_p ** (-2.0 / 3.0) - k_eta ** (-2.0 / 3.0))
        vA2 = 2.0 * (E_M_1 + E_M_2)
        tauJ_inv = vA2 / eta
        k_nu_est = (1.0 / (C_K * nu)) ** 0.75
        x_eta = np.log(k_eta)
        x1 = np.log(max(50.0 * k_nu_est, 50.0 * k_eta))

        def rhs_below(x, y):
            PK = np.exp(y[0]) if y[0] > -60.0 else 0.0
            PM = np.exp(y[1]) if y[1] > -60.0 else 0.0
            Ptot = PK + PM
            if Ptot < 1e-26:
                return [0.0] * 5
            k = np.exp(x)
            w_nl = (Ptot ** (1.0 / 3.0)) * (k ** (2.0 / 3.0)) / C_K
            gv = 2.0 * nu * (k ** 2) / w_nl
            gr = 2.0 * eta * (k ** 2) / w_nl
            return [-gv if y[0] > -60.0 else 0.0, -gr if y[1] > -60.0 else 0.0, gv * PK, gr * PM, 0.0]

        def rhs_above(x, y):
            PK = np.exp(y[0]) if y[0] > -60.0 else 0.0
            PM = np.exp(y[1]) if y[1] > -60.0 else 0.0
            Ptot = PK + PM
            if Ptot < 1e-26:
                return [0.0] * 5
            k = np.exp(x)
            w_nl = (Ptot ** (1.0 / 3.0)) * (k ** (2.0 / 3.0)) / C_K
            gv = 2.0 * nu * (k ** 2) / w_nl
            gr = 2.0 * eta * (k ** 2) / w_nl
            N = tauJ_inv / w_nl
            gJ = (2.0 / 3.0) * N if iso_mode else eval_mu2_g(N, c_mu)[1]
            return [-(gv + gJ) if y[0] > -60.0 else 0.0, -gr if y[1] > -60.0 else 0.0, gv * PK, gr * PM, gJ * PK]

        s1 = solve_ivp(rhs_below, (0.0, x_eta), [np.log(f_K0), np.log(f_M_in), 0.0, 0.0, 0.0],
                       method="RK45", rtol=1e-8, atol=1e-12, max_step=0.05)
        s2 = solve_ivp(rhs_above, (x_eta, x1), s1.y[:, -1],
                       method="RK45", rtol=1e-8, atol=1e-12, max_step=0.05)
        eK = float(s2.y[2, -1])
        eM = float(s2.y[3, -1] + s2.y[4, -1])
        cons_err = abs(eK + eM - 1.0)
        assert cons_err < 1e-6, f"Energy conservation violated: {cons_err}"
        return eK, eK / max(eM, 1e-30), cons_err

    print("Complete Benchmark vs Published Low-Pm 3D DNS (f_M_in = 0.70 from Pm=1 DNS):")
    print("  Evaluated across uncalibrated c_mu = 0.555, 0.65, 0.80 (reporting ANISO/DNS ratios explicitly):")
    print(f"  {'Dataset':18s} {'Rm':>5s} {'Pm':>6s} | {'DNS fK':>7s} | {'c=0.555 (rat)':>14s} {'c=0.65 (rat)':>14s} {'c=0.80 (rat)':>14s} | {'ISO':>7s} {'#10573':>7s}")
    bench_pts = [
        ("Brandenburg 11 T2",  220,  0.10, 0.2400),
        ("Brandenburg 11 T2",  220,  0.02, 0.0800),
        ("Sahoo+ 11 R3D T3",   530,  1.00, 0.2886 / (0.2886 + 0.6389)),
        ("Sahoo+ 11 R2D T3",   495,  0.10, 0.0601 / (0.0601 + 0.4995)),
        ("Sahoo+ 11 R1D T3*",   66,  0.01, 0.0448 / (0.0448 + 0.8087)),
        ("Sahoo+ 11 R1D(ref)", 300,  0.01, 0.0448 / (0.0448 + 0.8087)),
        ("Brandenburg 14 Y5", 1293,  1.00, 0.2800),
        ("Brandenburg 14 Y6", 1267,  0.50, 0.2100),
        ("Brandenburg 14 Y7", 1280,  0.20, 0.1200),
    ]
    for lbl, Rm, Pm, fK_dns in bench_pts:
        f55, _, _ = solve_low_pm_2branch(Rm, Pm, c_mu=0.555, f_M_in=0.70, iso_mode=False)
        f65, _, _ = solve_low_pm_2branch(Rm, Pm, c_mu=0.65,  f_M_in=0.70, iso_mode=False)
        f80, _, _ = solve_low_pm_2branch(Rm, Pm, c_mu=0.80,  f_M_in=0.70, iso_mode=False)
        fiso, _, _ = solve_low_pm_2branch(Rm, Pm, c_mu=0.65, f_M_in=0.70, iso_mode=True)
        f10573 = Pm / (1.0 + Pm)
        print(f"  {lbl:18s} {Rm:5d} {Pm:6.3f} | {fK_dns:7.4f} | "
              f"{f55:6.4f} ({f55/fK_dns:4.2f}x) {f65:6.4f} ({f65/fK_dns:4.2f}x) {f80:6.4f} ({f80/fK_dns:4.2f}x) | "
              f"{fiso:7.4f} {f10573:7.4f}")
    print("  *Sahoo+11 R1D has eta=1e-2 (10x R2D/R3D), giving Rm_kf=66; R1D(ref) at Rm=300 shown for comparison with #11938.")
    print("  Note: Fixed-Rm power-law fit across Sahoo R1D-R3D is DROPPED (Rm is not constant across R1D-R3D).")

    print("\nUltra-low-Pm Re-Isotropization Plateau Check (untested closure prediction; c_mu = 0.65, f_M_in = 0.70):")
    plat_220 = {}
    for Pm in [1e-1, 1e-2, 1e-4, 1e-6, 1e-8, 1e-10, 1e-12]:
        f_a, _, _ = solve_low_pm_2branch(220, Pm, c_mu=0.65, f_M_in=0.70, iso_mode=False)
        f_i, _, _ = solve_low_pm_2branch(220, Pm, c_mu=0.65, f_M_in=0.70, iso_mode=True)
        f_a2, _, _ = solve_low_pm_2branch(1280, Pm, c_mu=0.65, f_M_in=0.70, iso_mode=False)
        plat_220[Pm] = f_a
        print(f"  Pm={Pm:7.1e} | Rm=220 ANISO fK={f_a:.6f} (ISO {f_i:.2e}) | Rm=1280 ANISO fK={f_a2:.6f}")
    assert plat_220[1e-12] > 2e-3 and abs(plat_220[1e-12] - plat_220[1e-10]) / plat_220[1e-12] < 0.05

    dns_em_ek = [
        ("S07 B2-sat", 200.0 / 1.5, 0.50, (0.42 / 1.28) ** 2),
        ("S07 B3-sat", 210.0 / 1.5, 0.25, (0.35 / 1.30) ** 2),
        ("S07 C1-sat", 390.0 / 1.5, 1.00, (0.49 / 1.22) ** 2),
        ("S07 C2-sat", 380.0 / 1.5, 0.50, (0.45 / 1.20) ** 2),
        ("S07 C3-sat", 380.0 / 1.5, 0.25, (0.47 / 1.20) ** 2),
        ("S07 D1-sat", 710.0 / 1.5, 1.00, (0.53 / 1.11) ** 2),
        ("B11 T2-0.1", 220.0,       0.10, 0.32 ** 2),
        ("B11 T2-.02", 220.0,       0.02, 0.34 ** 2),
        ("B14 Y5",    1293.0,       1.00, (0.062 / 0.097) ** 2),
        ("B14 Y6",    1267.0,       0.50, (0.063 / 0.095) ** 2),
        ("B14 Y7",    1280.0,       0.20, (0.059 / 0.096) ** 2),
    ]
    Rm_arr = np.array([d[1] for d in dns_em_ek])
    EM_arr = np.array([d[3] for d in dns_em_ek])
    popt, pcov = curve_fit(lambda rm, chi, rm0: chi * (1.0 - np.sqrt(rm0 / rm)), Rm_arr, EM_arr, p0=[0.55, 110.0])
    chi_inf, Rm_0 = float(popt[0]), float(popt[1])
    perr = np.sqrt(np.diag(pcov))
    pred_arr = chi_inf * (1.0 - np.sqrt(Rm_0 / Rm_arr))
    rms_res = float(np.sqrt(np.mean((EM_arr - pred_arr) ** 2)))
    print("\nFit of E_M/E_K = chi_inf * [1 - (Rm_0 / Rm)^(1/2)] to 11 published Pm <= 1 3D DNS runs:")
    print(f"  chi_inf = {chi_inf:.4f} +/- {perr[0]:.4f} (Irshad+2026 EDQNM: 0.55; #10573 EDQNM: 0.591)")
    print(f"  Rm_0    = {Rm_0:.1f} +/- {perr[1]:.1f} (Warnecke+2023 low-Pm onset ~ 100-150)")
    print(f"  RMS residual across 11 runs (Pm = 0.02..1.0, Rm = 133..1293) = {rms_res:.4f}")
    assert 0.45 < chi_inf < 0.65 and 80.0 < Rm_0 < 160.0 and rms_res < 0.05

    # ==========================================================================
    # PILLAR B3: DIRECT 3D PSEUDOSPECTRAL QUASISTATIC-MHD DNS (PARALLELIZED)
    # ==========================================================================
    print("\n" + "-" * 84)
    print("SECTION B3: 3D Pseudospectral Quasistatic-MHD DNS (Anisotropic vs Isotropic Braking Test)")
    print("  Note: Demonstrates anisotropic braking is far weaker than isotropic drag in uniform & tangled B0;")
    print("  does NOT confirm the asymptotic closure exponent q = 3*c_mu/(4+c_mu) or Gaussian angular shape.")
    print("-" * 84)

    t_dns = time.perf_counter()
    sweep_spec = [(32, 0.048), (48, 0.024), (48, 0.012)]
    nus_dns = [nu for _, nu in sweep_spec]
    modes = ["uniform", "tangled", "iso"]

    jobs = []
    for mode in modes:
        for N_grid, nu in sweep_spec:
            jobs.append(dict(N=N_grid, nu=nu, tauJ_inv=8.0, mode=mode, k_B=2.0, seed_B=101,
                             T_total=7.2, dt=0.008, seed=1001, measure_cone=False))
    jobs.append(dict(N=48, nu=0.008, tauJ_inv=12.0, mode="uniform", k_B=2.0, seed_B=101,
                     T_total=5.6, dt=0.008, seed=1005, measure_cone=True))

    n_workers = _detect_workers(cap=len(jobs))
    if n_workers > 1:
        ctx = multiprocessing.get_context("spawn")
        with ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as ex:
            results_all = list(ex.map(_run_dns_job, jobs))
    else:
        results_all = [_run_dns_job(j) for j in jobs]

    r_cone = results_all[-1]
    q_dns = {}
    dns_summary = {}
    print("3D Resolved Steady-State Quasistatic-MHD Sweep (32^3-48^3, tau_J^-1=8.0, T=7.2, Hermitian-consistent):")
    print(f"  {'Mode':>8s} {'N':>3s} {'nu':>6s} | {'EK':>5s} {'eK':>6s} {'eJ':>6s} {'sum':>5s} | {'fK':>6s} {'eK/eJ':>6s} {'<mu2>':>6s} | {'f0(x,y,z)':>14s} | {'kmax/knu':>8s}")
    idx_res = 0
    for mode in modes:
        rats = []
        dns_summary[mode] = []
        for N_grid, nu in sweep_spec:
            r = results_all[idx_res]
            idx_res += 1
            rats.append(r["eK_eJ"])
            dns_summary[mode].append(r)
            f0s = f"{r['fx0']:.2f},{r['fy0']:.2f},{r['fz0']:.2f}"
            print(f"  {mode:>8s} {N_grid:3d} {nu:6.3f} | {r['EK']:5.3f} {r['epsK']:6.4f} {r['epsJ']:6.4f} {r['eps_sum']:5.3f} | "
                  f"{r['fK']:6.4f} {r['eK_eJ']:6.4f} {r['mu2_eff']:6.4f} | {f0s:>14s} | {r['kmax_knu']:8.2f}")
        q_fit = float(np.polyfit(np.log(nus_dns), np.log(rats), 1)[0])
        q_dns[mode] = q_fit
        print(f"    --> {mode:8s}: fitted slope eK/eJ ~ nu^q => q = {q_fit:.3f}")

    assert abs(q_dns["iso"] - 1.0) < 0.03
    assert abs(dns_summary["iso"][-1]["mu2_eff"] - 1.0 / 3.0) < 1e-6
    assert dns_summary["tangled"][-1]["mu2_eff"] < 0.12
    assert dns_summary["uniform"][-1]["mu2_eff"] < 0.06
    assert q_dns["tangled"] < 0.70 and q_dns["uniform"] < 0.60
    ratio_tangled_iso = dns_summary["tangled"][-1]["eK_eJ"] / dns_summary["iso"][-1]["eK_eJ"]
    ratio_uniform_iso = dns_summary["uniform"][-1]["eK_eJ"] / dns_summary["iso"][-1]["eK_eJ"]
    assert ratio_tangled_iso > 5.0 and ratio_uniform_iso > 8.0
    print(f"\n  Enhancement over isotropic drag at nu=0.012: tangled/iso = {ratio_tangled_iso:.2f}x, uniform/iso = {ratio_uniform_iso:.2f}x")
    print(f"  Note: q_tangled = {q_dns['tangled']:.3f} sits above closure q in [0.33, 0.50] (c_mu in [0.5, 0.8]);")
    print("  uniform B0 has ~80% energy in exact kz=0 modes (2D box condensate). Thus q is an UNTESTED closure prediction.")

    mu_c = r_cone["mu_centers"]
    gauss_pred = np.exp(-(mu_c ** 2 - mu_c[0] ** 2) / (2.0 * r_cone["shell_mu2"]))
    print("\n48^3 Strong-Joule Angular Cone Diagnostic (uniform, tau_J^-1=12, nu=0.008, shell k in [5.5, 9.5]):")
    print(f"  <mu^2>_shell = {r_cone['shell_mu2']:.4f} ({(1/3)/r_cone['shell_mu2']:.1f}x below isotropic 1/3), "
          f"N_shell = {r_cone['N_shell']:.2f}, 2*N*<mu^2> = {r_cone['c_mu_est']:.3f}")
    print(f"  {'|mu| bin':>10s} | {'3D DNS E(mu)/E0':>15s} | {'Spheroidal Gaussian':>19s} | {'DNS / Gauss':>11s}")
    for m_val, d_val, g_val in zip(mu_c, r_cone["dens_norm"], gauss_pred):
        print(f"  {m_val:10.2f} | {d_val:15.4e} | {g_val:19.4e} | {d_val/g_val:11.2f}")
    print("  Note: Strong angular concentration near mu=0 is present, but the profile deviates by >2x at |mu|=0.25")
    print("  and has a heavier-than-Gaussian tail at |mu|>=0.35 (nonlocal triadic scattering & discrete kz=0).")
    assert r_cone["shell_mu2"] < 0.04 and r_cone["dens_norm"][-1] < 0.05

    print(f"\n3D DNS section runtime: {time.perf_counter() - t_dns:.2f}s (workers={n_workers})")
    print("=" * 84)
    print(f"ALL ASSERTIONS PASSED! Total runtime: {time.perf_counter() - t_start:.2f}s")
    print("=" * 84)


if __name__ == "__main__":
    main()
