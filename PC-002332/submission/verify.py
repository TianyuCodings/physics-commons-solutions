#!/usr/bin/env python3
"""
Verification script for Physics Commons Problem PC-002332 (revised):
Superfluid coherence of two-dimensional repulsive tilted-dipole Bose stripe crystals.

Dependencies: Python 3 standard library, numpy, scipy ONLY (strictly offline).
Reproduces every analytical identity, statistical audit with full error propagation,
exact 1D Galilean ceiling check, continuum 1D dipolar Bose PIMC, Fourier-Bessel
coupled-stripe (t_perp = 0) 2D dipolar PIMC, anisotropic-torus winding check,
elliptic-integral Leggett-Bragg upper bound, and 1-loop/2-loop coupled-stripe
SLL RG flow separatrix reported in SOLUTION.md and CHANGES.md.
"""

import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import math
import time
from multiprocessing import Pool
import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar
from scipy.special import ellipe, ellipk, ellipkm1, k0, k1, zeta


# =============================================================================
# Core Mathematical Functions
# =============================================================================

def f_1d(gamma):
    """1D Galilean / Luttinger-liquid winding-number scaling function:
       f_1D(gamma) = gamma * sum_W W^2 exp(-gamma W^2 / 2) / sum_W exp(-gamma W^2 / 2).
    """
    W = np.arange(-50, 51, dtype=np.float64)
    g = np.atleast_1d(np.asarray(gamma, dtype=np.float64))
    out = np.empty_like(g)
    for idx, gv in enumerate(g):
        if gv < 1e-8:
            out[idx] = 1.0
        elif gv > 200.0:
            out[idx] = 0.0
        else:
            p = np.exp(-0.5 * gv * W * W)
            out[idx] = gv * np.sum(W * W * p) / np.sum(p)
    return float(out[0]) if np.ndim(gamma) == 0 else out


def ratio_galilean_sector(alpha, gamma):
    """Exact momentum-sector stiffness ratio g(alpha; gamma)/h(alpha; gamma)
       computed in the cancellation-free dual (momentum) representation:
       1 - (4 pi^2 / gamma) * sum_m (m+alpha)^2 exp(-2 pi^2 (m+alpha)^2 / gamma)
                              / sum_m exp(-2 pi^2 (m+alpha)^2 / gamma).
    """
    t = 2.0 * (math.pi ** 2) / gamma
    m_max = max(20, int(math.ceil(math.sqrt(50.0 / t))) + 2)
    ms = np.arange(-m_max, m_max + 1, dtype=np.float64) + alpha
    x2 = ms * ms
    # Shift by minimum exponent for overflow/underflow safety
    u = t * x2
    u -= np.min(u)
    w = np.exp(-u)
    return float(1.0 - (4.0 * math.pi * math.pi / gamma) * np.sum(x2 * w) / np.sum(w))


def leggett_bragg_exact(C1):
    """
    Variational Leggett upper bound over ALL nonnegative periodic density profiles
    rho(y) >= 0 with mean 1 and fundamental Fourier amplitude
    C1 = (1/d_y) int_0^{d_y} (rho(y)/n) cos(G y) dy = sqrt(S_Bragg(0, G) / N):
       f_{s,max}^{Leggett}(C1) = pi^2 / (4 K(m) E(m)),
       C1(m) = (2 - m)/m - (2/m) E(m)/K(m),   m in (0, 1).
    """
    if C1 <= 0.0:
        return 1.0, 0.0

    def K_of_u(u):
        m1 = math.exp(-u)
        return float(ellipkm1(m1)) if u > 2.0 else float(ellipk(1.0 - m1))

    def E_of_u(u):
        m1 = math.exp(-u)
        return float(ellipe(1.0 - m1))

    def C1_of_u(u):
        m = -math.expm1(-u)
        return (2.0 - m) / m - (2.0 / m) * (E_of_u(u) / K_of_u(u))

    u_star = brentq(lambda u: C1_of_u(u) - C1, 1e-12, 80.0, xtol=1e-14, rtol=1e-14)
    K = K_of_u(u_star)
    E = E_of_u(u_star)
    m_star = -math.expm1(-u_star)
    return (math.pi ** 2) / (4.0 * K * E), m_star


def leggett_wrapped_gaussian(C1):
    """Leggett upper bound for a wrapped Gaussian density profile with <cos(phi)> = C1."""
    sig2 = -2.0 * math.log(C1)
    phi = np.linspace(0.0, 2.0 * math.pi, 4000, endpoint=False)
    ks = np.arange(-6, 7)
    rg = np.sum(np.exp(-0.5 * ((phi[:, None] - 2.0 * math.pi * ks[None, :]) ** 2) / sig2), axis=1)
    rg /= np.mean(rg)
    return float(1.0 / np.mean(1.0 / rg))


def dipolar_fourier_kernel(kx, y, alpha):
    """Exact 1D Fourier transform v_hat(kx, y) = int_{-inf}^{inf} V(x, y) cos(kx x) dx (y != 0)."""
    ay = abs(y)
    c2 = math.cos(alpha) ** 2
    s2 = math.sin(alpha) ** 2
    if kx == 0.0:
        return 2.0 * c2 / (ay * ay)
    ak = abs(kx)
    return 2.0 * ak * c2 * float(k1(ak * ay)) / ay + 2.0 * s2 * (ak * ak) * float(k0(ak * ay))


def dipolar_fourier_kernel_vec(kx, y, alpha):
    """Vectorized positive-kx Fourier-Bessel kernel."""
    ay = abs(y)
    c2 = math.cos(alpha) ** 2
    s2 = math.sin(alpha) ** 2
    ak = np.abs(kx)
    return 2.0 * ak * c2 * k1(ak * ay) / ay + 2.0 * s2 * (ak * ak) * k0(ak * ay)


# =============================================================================
# Suite 2 Helpers: 1D Continuum Dipolar PIMC & Coupled-Stripe (t_perp=0) 2D PIMC
# =============================================================================

def _pair_V_1d(dx, L, g, M_img=8):
    """Periodic 1D dipolar potential V_1D(x) = g / |x|^3 with analytic Hurwitz tail."""
    dx = dx - L * np.floor(dx / L + 0.5)
    ms = np.arange(-M_img, M_img + 1, dtype=np.float64)
    d = np.maximum(np.abs(dx[..., None] + ms * L), 1e-12)
    v = np.sum(1.0 / (d * d * d), axis=-1)
    v += 1.0 / ((L ** 3) * ((M_img + 0.5) ** 2))
    return g * v


def _run_1d_dipolar_pimc_worker(args):
    """Continuous-space 1D dipolar Bose PIMC on a ring of length L = N / n_l."""
    label, N, n_l, T, alpha, M, B, n_therm, n_meas, seed = args
    rng = np.random.default_rng(seed)
    L = N / n_l
    g = 1.0 - 3.0 * (math.sin(alpha) ** 2)
    beta = 1.0 / T
    tau = beta / M

    x = np.empty((B, M, N), dtype=np.float64)
    for j in range(N):
        x[:, :, j] = (j + 0.5) * L / N
    s_wind = np.zeros(B, dtype=np.int64)

    mb_max = min(8, M // 2)
    dx_shift = L / N
    b_i = np.arange(B)
    b_i2 = b_i[:, None]
    j_arange = np.arange(N)[None, :]
    t_ramp = (np.arange(M, dtype=np.float64) / M)[None, :, None]

    def boundary_target(x0, s_arr):
        j_idx = j_arange + s_arr[:, None]
        wraps = np.floor_divide(j_idx, N)
        j_mod = np.remainder(j_idx, N)
        return x0[b_i2, j_mod] + wraps * L

    W2_samples = []
    acc_w = 0
    att_w = 0

    for step in range(n_therm + n_meas):
        # 1. Global cyclic winding shift s -> s +/- 1 (dV === 0 identically)
        for _ in range(4):
            ds = rng.choice(np.array([-1, 1], dtype=np.int64), size=B)
            s_new = s_wind + ds
            d_int_old = x[:, 1:, :] - x[:, :-1, :]
            d_int_new = d_int_old + (ds * (L / (M * N)))[:, None, None]
            tgt_old = boundary_target(x[:, 0, :], s_wind)
            tgt_new = boundary_target(x[:, 0, :], s_new)
            d_bnd_old = tgt_old - x[:, M - 1, :]
            d_bnd_new = tgt_new - (x[:, M - 1, :] + ((M - 1.0) / M) * (ds * dx_shift)[:, None])
            dK = (np.sum(d_int_new * d_int_new - d_int_old * d_int_old, axis=(1, 2)) +
                  np.sum(d_bnd_new * d_bnd_new - d_bnd_old * d_bnd_old, axis=1)) / (2.0 * tau)
            acc = (dK <= 0.0) | (rng.random(B) < np.exp(-np.clip(dK, -50.0, 50.0)))
            acc_w += int(np.sum(acc))
            att_w += B
            if np.any(acc):
                s_wind[acc] = s_new[acc]
                x[acc] += t_ramp * (ds[acc] * dx_shift)[:, None, None]

        # 2. Staging Brownian-bridge moves for interior segments (strict 1D non-crossing)
        for j in range(N):
            mb = int(rng.integers(2, mb_max + 1))
            t_s = int(rng.integers(0, M - mb + 1))
            t_e = t_s + mb
            x_start = x[:, t_s, j].copy()
            x_end = x[:, t_e, j].copy() if t_e < M else boundary_target(x[:, 0, :], s_wind)[:, j]
            dx_end = x_end - x_start
            ux = np.zeros(B)
            new_xs = np.empty((B, mb - 1))
            for k in range(1, mb):
                rem = mb - k
                frac = 1.0 / (rem + 1.0)
                sig = math.sqrt(tau * rem * frac)
                ux = ux + (dx_end - ux) * frac + sig * rng.normal(size=B)
                new_xs[:, k - 1] = x_start + ux
            int_ts = list(range(t_s + 1, t_e))
            sub = x[:, int_ts]
            jm = (j - 1) % N
            jp = (j + 1) % N
            lo_b = sub[:, :, jm] - (L if j == 0 else 0.0)
            hi_b = sub[:, :, jp] + (L if j == N - 1 else 0.0)
            ok = np.all((new_xs > lo_b) & (new_xs < hi_b), axis=1)
            if not np.any(ok):
                continue
            others = np.arange(N) != j
            ox = sub[ok][:, :, others]
            old_x = sub[ok, :, j][:, :, None]
            dV = np.sum(_pair_V_1d(new_xs[ok, :, None] - ox, L, g) -
                        _pair_V_1d(old_x - ox, L, g), axis=(1, 2))
            dU = tau * dV
            acc_sub = (dU <= 0.0) | (rng.random(int(np.sum(ok))) < np.exp(-np.clip(dU, -50.0, 50.0)))
            idx_acc = np.where(ok)[0][acc_sub]
            if len(idx_acc) > 0:
                for ki, tsl in enumerate(int_ts):
                    x[idx_acc, tsl, j] = new_xs[idx_acc, ki]

        # 3. Single-bead thermalization on slice t = 0 (strict 1D non-crossing)
        for j in range(N):
            dx0 = rng.normal(0.0, math.sqrt(tau), size=B)
            old_x0 = x[:, 0, j]
            new_x0 = old_x0 + dx0
            jm = (j - 1) % N
            jn = (j + 1) % N
            lo_b = x[:, 0, jm] - (L if j == 0 else 0.0)
            hi_b = x[:, 0, jn] + (L if j == N - 1 else 0.0)
            ok = (new_x0 > lo_b) & (new_x0 < hi_b)
            if not np.any(ok):
                continue
            jp = (j - s_wind[ok]) % N
            wraps_p = np.floor_divide(jp + s_wind[ok], N)
            x_prev = x[b_i[ok], M - 1, jp] - wraps_p * L
            x_next = x[ok, 1, j]
            dK = (((new_x0[ok] - x_prev) ** 2 + (x_next - new_x0[ok]) ** 2) -
                  ((old_x0[ok] - x_prev) ** 2 + (x_next - old_x0[ok]) ** 2)) / (2.0 * tau)
            others = np.arange(N) != j
            ox0 = x[ok, 0][:, others]
            dV = np.sum(_pair_V_1d(new_x0[ok, None] - ox0, L, g) -
                        _pair_V_1d(old_x0[ok, None] - ox0, L, g), axis=1)
            dU = dK + tau * dV
            acc_sub = (dU <= 0.0) | (rng.random(int(np.sum(ok))) < np.exp(-np.clip(dU, -50.0, 50.0)))
            idx_acc = np.where(ok)[0][acc_sub]
            if len(idx_acc) > 0:
                x[idx_acc, 0, j] = new_x0[idx_acc]

        if step >= n_therm:
            W2_samples.append((s_wind.astype(np.float64)) ** 2)

    assert np.all(np.diff(x, axis=2) > 0.0) and np.all((x[:, :, 0] + L) - x[:, :, -1] > 0.0)

    W2 = np.array(W2_samples)
    gamma = T * L / n_l
    rhos_rep = (T * L * L / N) * np.mean(W2, axis=0)
    return label, gamma, float(np.mean(rhos_rep)), float(np.std(rhos_rep, ddof=1) / math.sqrt(B)), acc_w / att_w


def _run_coupled_stripe_tperp0_worker(args):
    """
    Continuous-space p-stripe 2D dipolar PIMC with ZERO inter-stripe particle exchange
    (t_perp = 0) and full long-range 2D dipolar intra- and inter-stripe interactions
    evaluated via the exact Fourier-Bessel expansion (O(p*q) per sweep).
    """
    label, p, q, n, theta, T, r_asp, scale_inter, M, B, n_therm, n_meas, seed = args
    rng = np.random.default_rng(seed)
    if r_asp is None:
        L = math.sqrt((p * q) / n)
        Lx = Ly = L
        dy = Ly / p
        nl = q / Lx
    else:
        dy = math.sqrt(r_asp / n)
        nl = n * dy
        Lx = q / nl
        Ly = p * dy
    g_intra = 1.0 - 3.0 * (math.sin(theta) ** 2)
    beta = 1.0 / T
    tau = beta / M

    m_max = max(8, int(math.ceil(26.0 * Lx / (2.0 * math.pi * dy))))
    km = (2.0 * math.pi / Lx) * np.arange(1, m_max + 1, dtype=np.float64)
    K_mat = np.zeros((p, p, m_max), dtype=np.float64)
    for s in range(p):
        for sp in range(p):
            if s == sp:
                continue
            ds_min = min((sp - s) % p, p - ((sp - s) % p))
            vsum = np.zeros(m_max, dtype=np.float64)
            for a_img in range(-2, 3):
                ysep = abs(ds_min + a_img * p) * dy
                if ysep > 0.0:
                    vsum += dipolar_fourier_kernel_vec(km, ysep, theta)
            K_mat[s, sp, :] = scale_inter * (2.0 / Lx) * vsum

    # Monotonically ordered staggered initial positions (strictly within [0, Lx))
    x = np.empty((B, M, p, q), dtype=np.float64)
    for s in range(p):
        for j in range(q):
            x[:, :, s, j] = (j + 0.25 + 0.5 * (s % 2)) * (Lx / q)
    W = np.zeros((B, p), dtype=np.int64)
    rho = np.sum(np.exp(1j * x[..., None] * km[None, None, None, None, :]), axis=3)
    t_ramp = np.arange(M, dtype=np.float64) / M
    dx_shift = Lx / q
    phase_plus = np.exp(1j * (t_ramp[:, None] * dx_shift) * km[None, :])
    phase_minus = np.conj(phase_plus)
    b_idx = np.arange(B)
    b_idx2 = b_idx[:, None]
    j_arange = np.arange(q)[None, :]
    mb_max = min(6, M // 2)

    def bnd_target(x0_s, Ws):
        ji = j_arange + Ws[:, None]
        return x0_s[b_idx2, np.remainder(ji, q)] + np.floor_divide(ji, q) * Lx

    Wtot2 = []
    Ws2 = []
    acc_ind = att_ind = 0

    for step in range(n_therm + n_meas):
        # 1. Collective winding shift (dV === 0 identically)
        for _ in range(2):
            dw = rng.choice(np.array([-1, 1], dtype=np.int64), size=B)
            W_new = W + dw[:, None]
            dK = np.zeros(B)
            for s in range(p):
                d_old = x[:, 1:, s, :] - x[:, :-1, s, :]
                d_new = d_old + (dw * (Lx / (M * q)))[:, None, None]
                t_old = bnd_target(x[:, 0, s, :], W[:, s])
                t_new = bnd_target(x[:, 0, s, :], W_new[:, s])
                db_old = t_old - x[:, M - 1, s, :]
                db_new = t_new - (x[:, M - 1, s, :] + ((M - 1.0) / M) * (dw * dx_shift)[:, None])
                dK += (np.sum(d_new * d_new - d_old * d_old, axis=(1, 2)) +
                       np.sum(db_new * db_new - db_old * db_old, axis=1)) / (2.0 * tau)
            acc = (dK <= 0.0) | (rng.random(B) < np.exp(-np.clip(dK, -50.0, 50.0)))
            if np.any(acc):
                W[acc] = W_new[acc]
                x[acc] += t_ramp[None, :, None, None] * (dw[acc] * dx_shift)[:, None, None, None]
                if scale_inter != 0.0:
                    ph = np.where(dw[acc, None, None] > 0, phase_plus[None, :, :], phase_minus[None, :, :])
                    rho[acc] *= ph[:, :, None, :]

        # 2. Individual stripe winding shift
        for _ in range(2):
            for s in range(p):
                dw = rng.choice(np.array([-1, 1], dtype=np.int64), size=B)
                Ws_new = W[:, s] + dw
                d_old = x[:, 1:, s, :] - x[:, :-1, s, :]
                d_new = d_old + (dw * (Lx / (M * q)))[:, None, None]
                t_old = bnd_target(x[:, 0, s, :], W[:, s])
                t_new = bnd_target(x[:, 0, s, :], Ws_new)
                db_old = t_old - x[:, M - 1, s, :]
                db_new = t_new - (x[:, M - 1, s, :] + ((M - 1.0) / M) * (dw * dx_shift)[:, None])
                dK = (np.sum(d_new * d_new - d_old * d_old, axis=(1, 2)) +
                      np.sum(db_new * db_new - db_old * db_old, axis=1)) / (2.0 * tau)
                if scale_inter != 0.0:
                    F_s = np.einsum("bmpk,pk->bmk", rho, K_mat[s])
                    rho_old = rho[:, :, s, :]
                    ph = np.where(dw[:, None, None] > 0, phase_plus[None, :, :], phase_minus[None, :, :])
                    rho_new = rho_old * ph
                    dV = np.sum(np.real((rho_new - rho_old) * np.conj(F_s)), axis=(1, 2))
                else:
                    dV = 0.0
                dU = dK + tau * dV
                acc = (dU <= 0.0) | (rng.random(B) < np.exp(-np.clip(dU, -50.0, 50.0)))
                acc_ind += int(np.sum(acc))
                att_ind += B
                if np.any(acc):
                    W[acc, s] = Ws_new[acc]
                    x[acc, :, s, :] += t_ramp[None, :, None] * (dw[acc] * dx_shift)[:, None, None]
                    if scale_inter != 0.0:
                        rho[acc, :, s, :] = rho_new[acc]

        # 3. Rigid center-of-mass slide of each stripe
        if scale_inter != 0.0:
            for s in range(p):
                shift = rng.normal(0.0, 0.25 * Lx / q, size=B)
                F_s = np.einsum("bmpk,pk->bmk", rho, K_mat[s])
                rho_old = rho[:, :, s, :]
                rho_new = rho_old * np.exp(1j * shift[:, None, None] * km[None, None, :])
                dU = tau * np.sum(np.real((rho_new - rho_old) * np.conj(F_s)), axis=(1, 2))
                acc = (dU <= 0.0) | (rng.random(B) < np.exp(-np.clip(dU, -50.0, 50.0)))
                if np.any(acc):
                    x[acc, :, s, :] += shift[acc, None, None]
                    rho[acc, :, s, :] = rho_new[acc]

        # 4. Staging Brownian-bridge moves + slice-0 local thermalization (strict intra-stripe non-crossing)
        for s in range(p):
            for _ in range(3):
                j_p = int(rng.integers(0, q))
                mb = int(rng.integers(2, mb_max + 1))
                t_s = int(rng.integers(0, M - mb + 1))
                t_e = t_s + mb
                x_start = x[:, t_s, s, j_p].copy()
                x_end = x[:, t_e, s, j_p].copy() if t_e < M else bnd_target(x[:, 0, s, :], W[:, s])[:, j_p]
                dx_end = x_end - x_start
                ux = np.zeros(B)
                new_xs = np.empty((B, mb - 1))
                for k in range(1, mb):
                    rem = mb - k
                    frac = 1.0 / (rem + 1.0)
                    sig = math.sqrt(tau * rem * frac)
                    ux = ux + (dx_end - ux) * frac + sig * rng.normal(size=B)
                    new_xs[:, k - 1] = x_start + ux
                int_ts = slice(t_s + 1, t_e)
                jm = (j_p - 1) % q
                jn = (j_p + 1) % q
                lo_b = x[:, int_ts, s, jm] - (Lx if j_p == 0 else 0.0)
                hi_b = x[:, int_ts, s, jn] + (Lx if j_p == q - 1 else 0.0)
                ok = np.all((new_xs > lo_b) & (new_xs < hi_b), axis=1)
                if not np.any(ok):
                    continue
                others = np.arange(q) != j_p
                old_xs = x[ok, int_ts, s, j_p]
                ox = x[ok, int_ts, s, :][:, :, others]
                dV_intra = np.sum(_pair_V_1d(new_xs[ok, :, None] - ox, Lx, g_intra, M_img=2) -
                                  _pair_V_1d(old_xs[:, :, None] - ox, Lx, g_intra, M_img=2), axis=(1, 2))
                if scale_inter != 0.0:
                    drho = (np.exp(1j * new_xs[ok, :, None] * km[None, None, :]) -
                            np.exp(1j * old_xs[..., None] * km[None, None, :]))
                    F_seg = np.einsum("bmpk,pk->bmk", rho[ok, int_ts, :, :], K_mat[s])
                    dV_inter = np.sum(np.real(drho * np.conj(F_seg)), axis=(1, 2))
                else:
                    dV_inter = 0.0
                dU = tau * (dV_intra + dV_inter)
                acc_sub = (dU <= 0.0) | (rng.random(int(np.sum(ok))) < np.exp(-np.clip(dU, -50.0, 50.0)))
                idx_acc = np.where(ok)[0][acc_sub]
                if len(idx_acc) > 0:
                    x[idx_acc, int_ts, s, j_p] = new_xs[idx_acc]
                    if scale_inter != 0.0:
                        rho[idx_acc, int_ts, s, :] += drho[acc_sub]

            for _ in range(2):
                j_p = int(rng.integers(0, q))
                dx0 = rng.normal(0.0, math.sqrt(tau), size=B)
                old_x0 = x[:, 0, s, j_p].copy()
                new_x0 = old_x0 + dx0
                jm = (j_p - 1) % q
                jn = (j_p + 1) % q
                lo_b = x[:, 0, s, jm] - (Lx if j_p == 0 else 0.0)
                hi_b = x[:, 0, s, jn] + (Lx if j_p == q - 1 else 0.0)
                ok = (new_x0 > lo_b) & (new_x0 < hi_b)
                if not np.any(ok):
                    continue
                jp = (j_p - W[ok, s]) % q
                wp = np.floor_divide(jp + W[ok, s], q)
                x_prev = x[b_idx[ok], M - 1, s, jp] - wp * Lx
                x_next = x[ok, 1, s, j_p]
                dK = (((new_x0[ok] - x_prev) ** 2 + (x_next - new_x0[ok]) ** 2) -
                      ((old_x0[ok] - x_prev) ** 2 + (x_next - old_x0[ok]) ** 2)) / (2.0 * tau)
                others = np.arange(q) != j_p
                ox = x[ok, 0, s, :][:, others]
                dV_intra = np.sum(_pair_V_1d(new_x0[ok, None] - ox, Lx, g_intra, M_img=2) -
                                  _pair_V_1d(old_x0[ok, None] - ox, Lx, g_intra, M_img=2), axis=1)
                if scale_inter != 0.0:
                    drho = (np.exp(1j * new_x0[ok, None] * km[None, :]) -
                            np.exp(1j * old_x0[ok, None] * km[None, :]))
                    F_sl = np.einsum("bpk,pk->bk", rho[ok, 0, :, :], K_mat[s])
                    dV_inter = np.sum(np.real(drho * np.conj(F_sl)), axis=1)
                else:
                    dV_inter = 0.0
                dU = dK + tau * (dV_intra + dV_inter)
                acc_sub = (dU <= 0.0) | (rng.random(int(np.sum(ok))) < np.exp(-np.clip(dU, -50.0, 50.0)))
                idx_acc = np.where(ok)[0][acc_sub]
                if len(idx_acc) > 0:
                    x[idx_acc, 0, s, j_p] = new_x0[idx_acc]
                    if scale_inter != 0.0:
                        rho[idx_acc, 0, s, :] += drho[acc_sub]

        if step >= n_therm:
            Wf = W.astype(np.float64)
            Wtot2.append(np.sum(Wf, axis=1) ** 2)
            Ws2.append(np.sum(Wf * Wf, axis=1))

    assert np.all(np.diff(x, axis=3) > 0.0) and np.all((x[:, :, :, 0] + Lx) - x[:, :, :, -1] > 0.0)

    gamma = T * Lx / nl
    rtot = (gamma / p) * np.mean(Wtot2, axis=0)
    rself = (gamma / p) * np.mean(Ws2, axis=0)
    return (label, gamma, f_1d(gamma), float(np.mean(rtot)),
            float(np.std(rtot, ddof=1) / math.sqrt(B)), float(np.mean(rself)),
            acc_ind / att_ind)


# =============================================================================
# Suite 3 Helper: Exact 2D Canonical Free Bosons via Landsberg Recursion
# =============================================================================

def exact_2d_free_bosons_torus(N, Lx, Ly, T, n_max=14):
    """Exact superfluid fractions of N non-interacting 2D bosons on an Lx x Ly torus."""
    beta = 1.0 / T
    nx = np.arange(-n_max, n_max + 1, dtype=np.float64)[:, None]
    ny = np.arange(-n_max, n_max + 1, dtype=np.float64)[None, :]

    def log_Z(phi_x, phi_y):
        kx = (2.0 * math.pi * nx - phi_x) / Lx
        ky = (2.0 * math.pi * ny - phi_y) / Ly
        E = 0.5 * (kx * kx + ky * ky)
        E0 = float(np.min(E))
        dE = E - E0
        z1 = [0.0] + [float(np.sum(np.exp(-l * beta * dE))) for l in range(1, N + 1)]
        Z = [0.0] * (N + 1)
        Z[0] = 1.0
        for m in range(1, N + 1):
            Z[m] = sum(z1[l] * Z[m - l] for l in range(1, m + 1)) / m
        return math.log(Z[N]) - N * beta * E0

    dphi = 1e-3
    lZ0 = log_Z(0.0, 0.0)
    d2x = (log_Z(dphi, 0.0) + log_Z(-dphi, 0.0) - 2.0 * lZ0) / (dphi * dphi)
    d2y = (log_Z(0.0, dphi) + log_Z(0.0, -dphi) - 2.0 * lZ0) / (dphi * dphi)
    rhos_x = -(T * Lx * Lx / N) * d2x
    rhos_y = -(T * Ly * Ly / N) * d2y
    return rhos_x, rhos_y


# =============================================================================
# Suite 5 Helpers: Classical Madelung Lattice & 1-Loop / 2-Loop SLL RG Flow
# =============================================================================

def classical_madelung_energy(alpha, r):
    """Exact Madelung energy per particle (n=1 units) via Poisson-Bessel summation."""
    dx = 1.0 / math.sqrt(r)
    dy = math.sqrt(r)
    e0 = float(zeta(3)) * (1.0 - 3.0 * (math.sin(alpha) ** 2)) * (r ** 1.5)
    e_k0 = (math.pi ** 2) * (math.cos(alpha) ** 2) / (3.0 * math.sqrt(r))
    e_osc = 0.0
    for k in range(1, 9):
        yk = k * dy
        for p in range(1, 9):
            kx = 2.0 * math.pi * p / dx
            if kx * yk > 45.0:
                break
            sgn = -1.0 if ((k * p) & 1) else 1.0
            e_osc += sgn * dipolar_fourier_kernel(kx, yk, alpha)
    return e0 + e_k0 + (2.0 / dx) * e_osc


_XIS_RG = np.linspace(-math.pi, math.pi, 64, endpoint=False) + math.pi / 64
_B2_RG = (math.pi ** 2) / 6.0 - 0.5 * math.pi * np.abs(_XIS_RG) + 0.25 * (_XIS_RG ** 2)
_OMC_RG = 1.0 - np.cos(_XIS_RG)


def _run_sll_rg_2loop(K0, coeff, yJ0, yC0, cJ=0.5, cC=2.0, l_max=250.0):
    """Integrate 2-loop coupled SLL RG flow until max(yJ, yC) reaches 1.
       Canonical self-dual hard-cutoff OPE coefficients: cJ = 1/2, cC = 2 (cJ/cC = 1/4).
    """
    invK_init = np.sqrt(1.0 / (K0 ** 2) + coeff * _B2_RG)
    y0 = np.concatenate([[yJ0, yC0], invK_init])

    def rhs(l, y):
        yJ, yC = y[0], y[1]
        invK = np.maximum(y[2:], 1e-4)
        K = 1.0 / invK
        dJ = float(np.mean(_OMC_RG * 0.5 * invK))
        dC = float(np.mean(_OMC_RG * 2.0 * K))
        return np.concatenate([
            [(2.0 - dJ) * yJ, (2.0 - dC) * yC],
            _OMC_RG * (cC * yC * yC - cJ * yJ * yJ * invK * invK),
        ])

    def ev_stop(l, y):
        return 1.0 - max(y[0], y[1])

    ev_stop.terminal = True
    ev_stop.direction = -1
    sol = solve_ivp(rhs, [0.0, l_max], y0, events=ev_stop, rtol=1e-6, atol=1e-8, max_step=0.5)
    y_end = sol.y[:, -1]
    if y_end[0] >= 0.999:
        return "J"
    if y_end[1] >= 0.999:
        return "CDW"
    return "NONE"


def _yJ_crit_2loop(K0, coeff, yC0, cJ=0.5, cC=2.0):
    """Find 2-loop separatrix y_J^crit(0) directly from the 2-loop ODE (no 1-loop short-circuit)."""
    if _run_sll_rg_2loop(K0, coeff, 1.0, yC0, cJ=cJ, cC=cC) != "J":
        return float("inf")
    if _run_sll_rg_2loop(K0, coeff, 0.0, yC0, cJ=cJ, cC=cC) != "CDW":
        return 0.0
    if _run_sll_rg_2loop(K0, coeff, 1e-14, yC0, cJ=cJ, cC=cC) == "J":
        return 1e-14
    lo, hi = -14.0, 0.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        if _run_sll_rg_2loop(K0, coeff, 10.0 ** mid, yC0, cJ=cJ, cC=cC) == "J":
            hi = mid
        else:
            lo = mid
    return 10.0 ** (0.5 * (lo + hi))


def _sll_rg_case_worker(args):
    lbl, n, th, r, C_zp, z3 = args
    dy = math.sqrt(r / n)
    nl = n * dy
    eta = nl * (1.0 - 3.0 * (math.sin(th) ** 2))
    c_cl = 12.0 * z3 * eta
    c_zp = 8.75 * C_zp * math.sqrt(eta)
    k_lo = math.pi / math.sqrt(math.pi ** 2 + c_zp + c_cl)
    k_mid = min(1.0, math.pi / math.sqrt(c_zp + c_cl))
    k_hi = math.pi / math.sqrt(math.pi ** 2 + c_cl)
    coeff = 4.0 * (math.cos(th) ** 2) / ((math.pi ** 2) * nl * (dy ** 2))
    xis = np.linspace(-math.pi, math.pi, 2000, endpoint=False) + math.pi / 2000
    B2 = (math.pi ** 2) / 6.0 - 0.5 * math.pi * np.abs(xis) + 0.25 * (xis ** 2)

    def eval_K(K0, A1=1.0, cJ=0.5, cC=2.0, r_override=None):
        rr = r if r_override is None else r_override
        dy_r = math.sqrt(rr / n)
        nl_r = n * dy_r
        eta_r = nl_r * (1.0 - 3.0 * (math.sin(th) ** 2))
        if r_override is not None:
            c_cl_r = 12.0 * z3 * eta_r
            c_zp_r = 8.75 * C_zp * math.sqrt(eta_r)
            K0_use = min(1.0, math.pi / math.sqrt(c_zp_r + c_cl_r))
            coeff_r = 4.0 * (math.cos(th) ** 2) / ((math.pi ** 2) * nl_r * (dy_r ** 2))
        else:
            K0_use = K0
            coeff_r = coeff
        Kxi = 1.0 / np.sqrt(1.0 / (K0_use ** 2) + coeff_r * B2)
        K0_mod = float(1.0 / math.sqrt(1.0 / (K0_use ** 2) + coeff_r * (math.pi ** 2 / 6.0)))
        Kpi = float(1.0 / math.sqrt(1.0 / (K0_use ** 2) - coeff_r * (math.pi ** 2 / 12.0)))
        dJ = float(np.mean((1.0 - np.cos(xis)) / (2.0 * Kxi)))
        dC = float(np.mean(2.0 * (1.0 - np.cos(xis)) * Kxi))
        v_cdw = dipolar_fourier_kernel(2.0 * math.pi * nl_r, dy_r, th)
        yC0 = (A1 ** 2) * (2.0 * Kpi / (math.pi ** 2)) * (v_cdw / nl_r)
        y1 = float("inf") if dJ >= 2.0 else (0.0 if dC >= 2.0 else yC0 ** ((2.0 - dJ) / (2.0 - dC)))
        y2 = _yJ_crit_2loop(K0_use, coeff_r, yC0, cJ=cJ, cC=cC)
        c0 = math.pi * nl_r / K0_mod
        return dJ, dC, K0_mod, Kpi, c0, yC0, y1, y2

    res_lo = eval_K(k_lo, 1.0)
    res_md = eval_K(k_mid, 1.0)
    res_hi = eval_K(k_hi, 1.0)
    y2_A05 = eval_K(k_mid, 0.5)[7]
    y2_A15 = eval_K(k_mid, 1.5)[7]
    # Vary cJ/cC by 4x above and below exact self-dual ratio 1/4: (1.0, 1.0) and (0.25, 4.0)
    y2_cup = eval_K(k_mid, 1.0, 1.0, 1.0)[7]
    y2_cdn = eval_K(k_mid, 1.0, 0.25, 4.0)[7]
    # Aspect-ratio sensitivity over r in [1.35, 1.80] at K_mid
    y2_r135 = eval_K(k_mid, 1.0, 0.5, 2.0, r_override=1.35)[7]
    y2_r180 = eval_K(k_mid, 1.0, 0.5, 2.0, r_override=1.80)[7]
    return (lbl, n, th, r, eta, res_lo, res_md, res_hi, y2_A05, y2_A15, y2_cup, y2_cdn, y2_r135, y2_r180)


# =============================================================================
# Main Verification Driver
# =============================================================================

def run_all_suites():
    t_start = time.time()
    print("=" * 84)
    print("PC-002332 REVISED VERIFICATION SUITE (stdlib + numpy + scipy ONLY, strictly offline)")
    print("=" * 84)

    # -------------------------------------------------------------------------
    # SUITE 1: Anisotropic BKT Consistency Audit with Full Error Propagation
    # -------------------------------------------------------------------------
    print("\n[SUITE 1] Anisotropic BKT Consistency Audit & Error-Propagated Bounds (Points A-K)")
    # Exact Table I of BMB (2017) [arXiv:1708.07673]: (label, n, theta, rx, drx, ry, dry)
    bmb_2017 = [
        ("A", 512, 0.50, 1.06,  0.08,  0.610, 0.080),
        ("B", 512, 0.53, 0.99,  0.08,  0.260, 0.030),
        ("C", 512, 0.55, 0.92,  0.08,  0.140, 0.020),
        ("D", 512, 0.57, 0.95,  0.08,  0.043, 0.004),
        ("E", 512, 0.60, 0.95,  0.08,  0.027, 0.003),
        ("F", 400, 0.50, 1.07,  0.08,  1.040, 0.080),
        ("G", 400, 0.55, 1.001, 0.007, 0.260, 0.030),
        ("H", 400, 0.60, 1.07,  0.08,  0.028, 0.003),
        ("I", 256, 0.55, 1.03,  0.08,  1.080, 0.080),
        ("J", 256, 0.60, 1.00,  0.08,  0.080, 0.006),
        ("K", 128, 0.60, 0.97,  0.07,  0.930, 0.070),
    ]
    print(f"  {'Pt':>2s} {'n':>4s} {'th':>4s} | {'rx(0)':>12s} {'ry(0)':>12s} | "
          f"{'T_max/n (uncl)':>16s} | {'T_max/n (r<=1)':>16s}")
    bounds = {}
    for lbl, n, th, rx, drx, ry, dry in bmb_2017:
        t_u = 0.5 * math.pi * math.sqrt(rx * ry)
        dt_u = t_u * 0.5 * math.hypot(drx / rx, dry / ry)
        rx_c = min(rx, 1.0)
        ry_c = min(ry, 1.0)
        t_c = 0.5 * math.pi * math.sqrt(rx_c * ry_c)
        # If clipped to exact upper limit 1, zero uncertainty on clipped factor
        rel_x = 0.0 if rx >= 1.0 else drx / rx_c
        rel_y = 0.0 if ry >= 1.0 else dry / ry_c
        dt_c = t_c * 0.5 * math.hypot(rel_x, rel_y)
        bounds[lbl] = (t_u, dt_u, t_c, dt_c)
        print(f"  {lbl:>2s} {n:4d} {th:4.2f} | {rx:5.3f}+/-{drx:5.3f} {ry:5.3f}+/-{dry:5.3f} | "
              f"{t_u:6.4f} +/- {dt_u:6.4f} | {t_c:6.4f} +/- {dt_c:6.4f}")

    # Reviewer Point 1 check (a): Point J T=0 bound vs BMB (2019) Tc/n = 0.49(4) is ONLY ~1 sigma!
    tJu, dtJu, tJc, dtJc = bounds["J"]
    diff_J_u = 0.49 - tJu
    sig_J_u = math.hypot(0.04, dtJu)
    z_J_u = diff_J_u / sig_J_u
    diff_J_c = 0.49 - tJc
    sig_J_c = math.hypot(0.04, dtJc)
    z_J_c = diff_J_c / sig_J_c
    print("\n  Point J (n=256, theta=0.60) T=0 bound vs BMB (2019) Tc/n = 0.49(4):")
    print(f"    Unclipped T_max/n = {tJu:.4f} +/- {dtJu:.4f} -> diff = {diff_J_u:+.4f} +/- {sig_J_u:.4f} ({z_J_u:.2f} sigma; COMPATIBLE)")
    print(f"    With rx<=1        = {tJc:.4f} +/- {dtJc:.4f} -> diff = {diff_J_c:+.4f} +/- {sig_J_c:.4f} ({z_J_c:.2f} sigma; COMPATIBLE)")
    assert abs(tJu - 0.4443) < 1e-4 and abs(dtJu - 0.0244) < 2e-4
    assert 0.8 < z_J_u < 1.2 and 0.8 < z_J_c < 1.2

    # Reviewer Point 1 check (b): Points F and I are statistically compatible with Leggett's limit < 1!
    z_F = (1.04 - 1.0) / 0.08
    z_I = (1.08 - 1.0) / 0.08
    print(f"  Leggett limit compatibility: Point F ry=1.04(8) is +{z_F:.2f}s above 1; Point I ry=1.08(8) is +{z_I:.2f}s above 1 (BOTH COMPATIBLE)")
    assert z_F <= 1.0 + 1e-12 and z_I <= 1.0 + 1e-12

    # Reviewer Point 1 check (c): AT T/n = 0.49(4) itself, BMB's own numbers fail the anisotropic BKT jump!
    # NOTE: This does NOT bound T_BKT/n < 0.28, because stiffnesses can grow at T < 0.49 n.
    G_req = (2.0 / math.pi) * 0.49
    dG_req = (2.0 / math.pi) * 0.04
    # Independent error propagation using BMB Table I n_s^arith = 0.31(3), ry < 0.05 => rx = 2*0.31 - 0.05 = 0.57(6)
    G_cap_57 = math.sqrt(0.05 * 0.57)
    dG_cap_57 = (0.05 / G_cap_57) * 0.03
    def_57 = G_req - G_cap_57
    ddef_57 = math.hypot(dG_req, dG_cap_57)
    z_57 = def_57 / ddef_57
    # Even looser rx <= 0.62(6):
    G_cap_62 = math.sqrt(0.05 * 0.62)
    dG_cap_62 = (0.05 / G_cap_62) * 0.03
    def_62 = G_req - G_cap_62
    ddef_62 = math.hypot(dG_req, dG_cap_62)
    z_62 = def_62 / ddef_62
    # Correlated A = (2/pi)*Tc/n (since BMB defines n_s(Tc)/n = (2/pi)*Tc/n):
    G_cap_corr = math.sqrt(0.05 * (2.0 * G_req - 0.05))
    def_corr = G_req - G_cap_corr
    ddef_corr = abs(1.0 - 0.05 / G_cap_corr) * dG_req
    z_corr = def_corr / ddef_corr
    # Dropping Table I n_s^arith=0.31(3) entirely (allowing absolute physical max rx <= 1) with ry < 0.05:
    G_cap_abs = math.sqrt(1.0 * 0.05)
    def_abs = G_req - G_cap_abs
    z_abs = def_abs / dG_req
    # Table I n_s^arith=0.31(3) even if ry rose up to BMB(2017) T=0 value 0.080(6):
    ry0, dry0 = 0.080, 0.006
    G_cap_080 = math.sqrt(ry0 * (2.0 * 0.31 - ry0))
    dG_cap_080 = math.hypot((ry0 / G_cap_080) * 0.03, ((0.31 - ry0) / G_cap_080) * dry0)
    def_080 = G_req - G_cap_080
    ddef_080 = math.hypot(dG_req, dG_cap_080)
    z_080 = def_080 / ddef_080
    G_cap_080c = math.sqrt(ry0 * (2.0 * G_req - ry0))
    def_080c = G_req - G_cap_080c
    ddef_080c = math.hypot(abs(1.0 - ry0 / G_cap_080c) * dG_req, ((G_req - ry0) / G_cap_080c) * dry0)
    z_080c = def_080c / ddef_080c
    print("\n  Point J internal consistency AT T_c^BMB/n = 0.49(4) itself (arithmetic vs geometric mean):")
    print(f"    Required geometric mean G_req = (2/pi)(0.49+/-0.04) = {G_req:.4f} +/- {dG_req:.4f}")
    print(f"    Max geometric mean (rx=0.57(6), ry<0.05): G_cap < {G_cap_57:.4f} +/- {dG_cap_57:.4f} (deficit {def_57:.4f}+/-{ddef_57:.4f}, {z_57:.2f} sigma)")
    print(f"    Max geometric mean (rx<=0.62(6), ry<0.05): G_cap < {G_cap_62:.4f} +/- {dG_cap_62:.4f} (deficit {def_62:.4f}+/-{ddef_62:.4f}, {z_62:.2f} sigma)")
    print(f"    Correlated ratio G_cap/G_req < {G_cap_corr/G_req:.4f} (deficit {def_corr:.4f}+/-{ddef_corr:.4f}, {z_corr:.2f} sigma)")
    print(f"    Dropping Table I n_s^arith (rx<=1, ry<0.05): G_cap < {G_cap_abs:.4f} (deficit {def_abs:.4f}+/-{dG_req:.4f}, {z_abs:.2f} sigma)")
    print(f"    Table I n_s^arith=0.31(3) with ry<=0.080(6) (T=0): G_cap <= {G_cap_080:.4f}+/-{dG_cap_080:.4f} (def {def_080:.4f}+/-{ddef_080:.4f}, {z_080:.2f}s; corr {z_080c:.2f}s)")
    assert z_57 > 5.0 and z_62 > 5.0 and z_corr > 7.5 and z_abs > 3.4 and z_080 > 3.5 and z_080c > 6.0

    # -------------------------------------------------------------------------
    # SUITE 2: Universal 1D Galilean Ceiling, BMB Fig. 4 pi-Error,
    #          1D Dipolar PIMC & Coupled-Stripe (t_perp = 0) 2D Dipolar PIMC
    # -------------------------------------------------------------------------
    print("\n[SUITE 2] Universal 1D Galilean Ceiling, Fig. 4 pi-Error, 1D & Coupled-Stripe (t_perp=0) PIMC")
    # 2a. Jacobi modular duality AND universal momentum-sector ceiling theorem
    max_dual_err = max(abs(f_1d(g) + f_1d(4.0 * math.pi * math.pi / g) - 1.0)
                       for g in [0.5, 1.0, 2.5, 4.5, 6.2831853, 12.0, 25.0])
    alphas_chk = np.linspace(0.0, 0.5, 201)[1:]
    max_sector_viol = max(
        ratio_galilean_sector(a, g) - f_1d(g)
        for g in [0.2, 0.5, 1.0, 2.0, 5.0, 8.0, 15.0]
        for a in alphas_chk
    )
    print(f"  Jacobi modular duality max |f_1D(g) + f_1D(4pi^2/g) - 1| = {max_dual_err:.2e}")
    print(f"  Universal 1D Galilean ceiling max_{{a>0}}[ratio(a,g) - f_1D(g)] = {max_sector_viol:+.3e} (strictly < 0)")
    assert max_dual_err < 1e-13 and max_sector_viol < 0.0

    # 2b. Verify BMB (2019) Fig. 4 (scaling_1D.eps) factor-of-pi plotting error
    bmb_fig4_eps = [(0.996, 0.9541), (2.004, 0.4980), (3.000, 0.1663), (3.996, 0.0472)]
    print("  Audit of BMB (2019) Fig. 4 (scaling_1D.eps) plotted '1D-LL' curve:")
    for gv, y_eps in bmb_fig4_eps:
        fpig = f_1d(math.pi * gv)
        fg = f_1d(gv)
        diff = abs(y_eps - fpig)
        print(f"    gamma={gv:5.3f}: BMB EPS={y_eps:.4f} | f_1D(pi*g)={fpig:.4f} (|diff|={diff:.2e}) | true f_1D(g)={fg:.4f}")
        assert diff < 5e-4

    # 2c. Spurious BKT crossing of completely uncoupled 1D stripes (rho_s^perp === 0)
    N_bmb = np.array([40.0, 77.0, 135.0, 198.0])
    p_bmb = np.array([5.0, 7.0, 9.0, 11.0])
    Tc_bmb = np.array([0.7343, 0.6770, 0.6460, 0.5961])
    t_uncoupled = np.array([brentq(lambda t: 0.5 * f_1d(pv * t) - (2.0 / math.pi) * t, 0.05, 1.5) for pv in p_bmb])
    x_ln2 = 1.0 / (np.log(np.sqrt(N_bmb)) ** 2)
    _, intercept_u = np.polyfit(x_ln2, t_uncoupled, 1)
    _, intercept_b = np.polyfit(x_ln2, Tc_bmb, 1)
    print(f"\n  Spurious 1/ln^2(sqrt(N)) intercept for uncoupled 1D stripes (rho_perp=0): {intercept_u:.4f} (vs BMB Fig. 3: {intercept_b:.4f})")
    assert abs(intercept_u - 0.3124) < 1e-3

    # 2d. Direct continuum 1D dipolar Bose PIMC at all 4 CB (2020) points
    print("\n  Running continuum 1D dipolar Bose PIMC across all 4 CB (2020) points (4 workers)...")
    t_p1 = time.time()
    cb_1d_jobs = [
        ("CB-1: N1=8,  nl=20.24, T=128",  8, 20.24, 128.0, 0.60, 24, 48, 160, 320, 1001),
        ("CB-2: N1=8,  nl=14.60, T=72 ",  8, 14.60,  72.0, 0.60, 24, 48, 160, 320, 1002),
        ("CB-3: N1=12, nl=14.60, T=60 ", 12, 14.60,  60.0, 0.60, 24, 48, 160, 320, 1003),
        ("CB-4: N1=32, nl=14.60, T=30 ", 32, 14.60,  30.0, 0.60, 24, 48, 160, 320, 1004),
    ]
    cb_pub = ["0.98(2)", "~1.00  ", "0.95(4)", "0.74(6)"]
    with Pool(processes=4) as pool:
        pimc_1d = pool.map(_run_1d_dipolar_pimc_worker, cb_1d_jobs)
    print(f"  1D dipolar Bose PIMC completed in {time.time() - t_p1:.1f}s:")
    for (lbl, gam, r_mc, e_mc, aw), pub in zip(pimc_1d, cb_pub):
        f_ex = f_1d(gam)
        z = (r_mc - f_ex) / e_mc
        print(f"    {lbl} | g={gam:5.3f} | f_1D={f_ex:.4f} | 1D PIMC={r_mc:.4f}({e_mc:.4f}) [{z:+.1f}s] | CB(2020)={pub}")
        assert abs(r_mc - f_ex) < 3.0 * e_mc + 0.02

    # 2e. Exact Fourier-Bessel coupled-stripe (t_perp = 0) 2D dipolar PIMC + audit of N=135 & N=209
    # First validate O(pq) Fourier-Bessel dV_inter against direct periodic sum and kinetic detailed balance!
    p_chk, q_chk, n_chk, th_chk = 9, 15, 256.0, 0.60
    L_chk = math.sqrt((p_chk * q_chk) / n_chk)
    dy_chk = L_chk / p_chk
    m_chk = max(8, int(math.ceil(26.0 * L_chk / (2.0 * math.pi * dy_chk))))
    km_chk = (2.0 * math.pi / L_chk) * np.arange(1, m_chk + 1, dtype=np.float64)
    K_chk = np.zeros((p_chk, p_chk, m_chk))
    for s in range(p_chk):
        for sp in range(p_chk):
            if s == sp:
                continue
            ds_m = min((sp - s) % p_chk, p_chk - ((sp - s) % p_chk))
            vsum = np.zeros(m_chk)
            for ay in range(-2, 3):
                ys = abs(ds_m + ay * p_chk) * dy_chk
                if ys > 0.0:
                    vsum += dipolar_fourier_kernel_vec(km_chk, ys, th_chk)
            K_chk[s, sp, :] = (2.0 / L_chk) * vsum
    rng_chk = np.random.default_rng(42)
    x_chk = rng_chk.uniform(0.0, L_chk, size=(p_chk, q_chk))
    x_chk2 = x_chk.copy()
    x_chk2[2, 3] += 0.037
    s2_chk = math.sin(th_chk) ** 2
    nxs_chk = np.arange(-800, 801, dtype=np.float64)

    def _dir_single_v(pos):
        tot = 0.0
        for sp in range(p_chk):
            if sp == 2:
                continue
            ds_m = min((sp - 2) % p_chk, p_chk - ((sp - 2) % p_chk))
            for ay in range(-2, 3):
                ys = abs(ds_m + ay * p_chk) * dy_chk
                dx = (pos[2, 3] - pos[sp, :])[:, None] + nxs_chk[None, :] * L_chk
                r2 = dx * dx + ys * ys
                tot += float(np.sum((1.0 - 3.0 * s2_chk * dx * dx / r2) / (r2 * np.sqrt(r2))))
        return tot

    dV_dir_chk = _dir_single_v(x_chk2) - _dir_single_v(x_chk)
    rho_chk = np.sum(np.exp(1j * x_chk[..., None] * km_chk[None, None, :]), axis=1)
    drho_chk = np.exp(1j * x_chk2[2, 3] * km_chk) - np.exp(1j * x_chk[2, 3] * km_chk)
    dV_fb_chk = float(np.sum(np.real(drho_chk * np.conj(np.einsum("pk,pk->k", rho_chk, K_chk[2])))))
    fb_rel_err = abs(dV_dir_chk - dV_fb_chk) / abs(dV_dir_chk)

    # Kinetic winding-shift incremental dK & detailed-balance reversibility check
    M_db, tau_db = 16, 1.0 / (0.57 * 256.0 * 16.0)
    x_db = np.sort(rng_chk.uniform(0.0, L_chk, size=(M_db, q_chk)), axis=1)
    t_rmp = (np.arange(M_db, dtype=np.float64) / M_db)[:, None]
    dxs_db = L_chk / q_chk
    j_db = np.arange(q_chk)

    def _K_act(xs, Ws):
        ji = j_db + Ws
        tg = xs[0, np.remainder(ji, q_chk)] + np.floor_divide(ji, q_chk) * L_chk
        return float((np.sum((xs[1:, :] - xs[:-1, :]) ** 2) + np.sum((tg - xs[M_db - 1, :]) ** 2)) / (2.0 * tau_db))

    db_rel_err = 0.0
    for W0 in [-2, -1, 0, 1, 2]:
        for dw in [-1, 1]:
            xn = x_db + t_rmp * (dw * dxs_db)
            dK_ex = _K_act(xn, W0 + dw) - _K_act(x_db, W0)
            dK_rv = _K_act(x_db, W0) - _K_act(xn, W0 + dw)
            d_o = x_db[1:, :] - x_db[:-1, :]
            d_n = d_o + dw * (L_chk / (M_db * q_chk))
            t_o = x_db[0, np.remainder(j_db + W0, q_chk)] + np.floor_divide(j_db + W0, q_chk) * L_chk
            t_n = x_db[0, np.remainder(j_db + W0 + dw, q_chk)] + np.floor_divide(j_db + W0 + dw, q_chk) * L_chk
            db_o = t_o - x_db[M_db - 1, :]
            db_n = t_n - (x_db[M_db - 1, :] + ((M_db - 1.0) / M_db) * (dw * dxs_db))
            dK_inc = float((np.sum(d_n * d_n - d_o * d_o) + np.sum(db_n * db_n - db_o * db_o)) / (2.0 * tau_db))
            db_rel_err = max(db_rel_err, abs(dK_inc - dK_ex) / max(abs(dK_ex), 1.0),
                             abs(dK_ex + dK_rv) / max(abs(dK_ex), 1.0))
    print(f"\n  Coupled-stripe PIMC checks: Fourier-Bessel dV_inter rel err = {fb_rel_err:.2e}; kinetic winding DB rel err = {db_rel_err:.2e}")
    assert fb_rel_err < 1e-9 and db_rel_err < 1e-12

    print("  Running Fourier-Bessel coupled-stripe (t_perp = 0) 2D dipolar PIMC (4 workers)...")
    t_p2 = time.time()
    # Exact commensurate aspect ratio r for Point K N=209 (11x19) at T=72.5 matching BMB Fig. 4 gamma = 6.410
    r_k209_exact = 72.5 * 19.0 / (128.0 * 6.410)
    cs_jobs = [
        ("TEST uncoupled J N=40",    5,  8, 256.0, 0.60, 0.50 * 256.0, None,         0.0, 16, 32, 120, 280, 2001),
        ("J N=135 (9x15) T/n=0.57",  9, 15, 256.0, 0.60, 0.57 * 256.0, None,         1.0, 16, 32, 120, 280, 2002),
        ("J N=135 (9x15) T/n=0.64",  9, 15, 256.0, 0.60, 0.64 * 256.0, None,         1.0, 16, 32, 120, 280, 2003),
        ("K N=209(11x19) g=6.41",   11, 19, 128.0, 0.60, 72.5,         r_k209_exact, 1.0, 16, 32, 120, 280, 2004),
    ]
    with Pool(processes=4) as pool:
        cs_res = pool.map(_run_coupled_stripe_tperp0_worker, cs_jobs)
    print(f"  Coupled-stripe (t_perp = 0) 2D dipolar PIMC completed in {time.time() - t_p2:.1f}s:")
    cs_map = {}
    for lbl, gam, fex, rmc, emc, s_mc, ai in cs_res:
        cs_map[lbl] = (gam, fex, rmc, emc)
        print(f"    {lbl:24s} | g={gam:5.3f} | 0.5*f1D={0.5*fex:.4f} | coupled(t_p=0) half={0.5*rmc:.4f}+/-{0.5*emc:.4f} | ai={ai:.2f}")
        # Verify uncoupled test matches f_1D and coupled runs remain close to/bounded by f_1D
        assert abs(rmc - fex) < 3.0 * emc + 0.02

    # Compare against BMB (2019) Fig. 3 (N=135, where CB 2020 agree on averaged n_s/n!)
    # and Fig. 4 (N=209, where structure_factor.eps pins p=11!)
    print("\n  Excess of reported 2D PIMC data above t_perp=0 ceiling (9x15 at N=135; 11x19 at N=209):")
    n135_audit = [
        ("J N=135 (9x15) T/n=0.57", 0.57, 0.4803, 0.0297),
        ("J N=135 (9x15) T/n=0.64", 0.64, 0.4330, 0.0271),
        (None,                      0.71, 0.3191, 0.0234),
    ]
    gam_135_r160 = 15.0 / 1.60  # commensurate r=1.60: 9.375 * (T/n)
    for key, tn, obs, err in n135_audit:
        ceil_sq = 0.5 * f_1d(9.0 * tn)
        ceil_cm = 0.5 * f_1d(gam_135_r160 * tn)
        z_sq = (obs - ceil_sq) / err
        z_cm = (obs - ceil_cm) / err
        extra = ""
        if key is not None:
            _, _, rmc, emc = cs_map[key]
            z_cs = (obs - 0.5 * rmc) / math.hypot(err, 0.5 * emc)
            extra = f" | vs coupled-PIMC(t_p=0): {z_cs:+.2f}s"
            assert z_cs > 3.5
        print(f"    Point J N=135 T/n={tn:.2f}: obs={obs:.4f}+/-{err:.4f} | sq 0.5*f1D={ceil_sq:.4f} ({z_sq:+.2f}s) | r=1.60 {ceil_cm:.4f} ({z_cm:+.2f}s){extra}")
        assert z_sq > 3.0

    # All 6 digitized N=209 points from BMB (2019) Fig. 4 (scaling_1D.eps)
    n209_fig4 = [
        (4.420, 0.5677, 0.0898),
        (6.410, 0.5130, 0.0737),
        (7.074, 0.3644, 0.0679),
        (9.064, 0.3044, 0.0644),
        (9.724, 0.1323, 0.0357),
        (10.389, 0.1835, 0.0820),
    ]
    z209_list = []
    for gv, obs, err in n209_fig4:
        c0 = 0.5 * f_1d(gv)
        zv = (obs - c0) / err
        z209_list.append(zv)
    z209_stouffer = sum(z209_list) / math.sqrt(len(z209_list))
    # Sensitivity of Stouffer z to BMB's n_l = 14.6 +/- 0.3 uncertainty (shifting n_l -> 14.9 lowers gamma by 4.0%)
    s_nl_hi = (14.6 / 14.9) ** 2
    z209_nl_hi = sum((obs - 0.5 * f_1d(gv * s_nl_hi)) / err for gv, obs, err in n209_fig4) / math.sqrt(len(n209_fig4))
    _, _, rmc_k, emc_k = cs_map["K N=209(11x19) g=6.41"]
    z_k209_cs = (0.5130 - 0.5 * rmc_k) / math.hypot(0.0737, 0.5 * emc_k)
    print(f"    Point K N=209 (6 pts, Fig. 4): individual z vs 0.5*f1D = {[round(z, 2) for z in z209_list]}")
    print(f"    Point K N=209 combined Stouffer z = +{z209_stouffer:.2f}s (+{z209_nl_hi:.2f}s at n_l=14.9); at g=6.41 vs coupled-PIMC(t_p=0) = +{z_k209_cs:.2f}s")
    assert z209_stouffer > 5.5 and z209_nl_hi > 5.0 and z_k209_cs > 3.5

    # -------------------------------------------------------------------------
    # SUITE 3: Known Torus Aspect-Ratio Formula (PS 2000; MSS 2004; You 2012),
    #          Point J Null-Result Diagnostic & BMB Reply Fig. 1 Re-analysis
    # -------------------------------------------------------------------------
    print("\n[SUITE 3] Known Torus Aspect-Ratio Winding Formula, Point J Diagnostic & Reply Fig. 1")
    f_conf_bkt = f_1d(0.5 * math.pi)
    print(f"  Square/conformal torus factor at gamma = pi/2: f_1D(pi/2) = {f_conf_bkt:.7f} (tabulated 0.9998247 in Melko et al. 2004 Table I)")
    assert abs(f_conf_bkt - 0.9998247) < 5e-7

    # Reviewer Point 2 explicit check: Point J square-box value if rho_perp/n = 0.080 at T/n = 0.25!
    sq_J_080 = 0.080 * f_1d(0.25 / 0.080)
    print(f"  Point J diagnostic (T/n = 0.25, rho_perp/n = 0.080): square-box rho_wind = {sq_J_080:.4f} (>> CB limit ~1e-4; NOT explained by box shape!)")
    assert abs(sq_J_080 - 0.0764) < 1e-4

    # Narrow regime where square-box suppression DOES drop below 1e-3 or 1e-4:
    print("  Square-torus (Lx/Ly=1) vs elongated (Lx/Ly=3, 5) winding response:")
    for Tn in [0.50, 0.25, 0.125]:
        row = []
        for ry in [0.08, 0.05, 0.03, 0.02, 0.015, 0.01]:
            sq = ry * f_1d(Tn / ry)
            el3 = ry * f_1d((Tn / ry) / 3.0)
            row.append(f"ry={ry:.3f}:sq={sq:.2e}/x3={el3:.2e}")
        print(f"    T/n={Tn:.3f}: " + " | ".join(row[:4]))
    # Find exact threshold ry_crit where square-box drops below 1e-3 and 1e-4 at T/n = 0.25 and 0.50
    for Tn in [0.25, 0.50]:
        ry_1e3 = brentq(lambda r: r * f_1d(Tn / r) - 1e-3, 1e-4, 0.10)
        ry_1e4 = brentq(lambda r: r * f_1d(Tn / r) - 1e-4, 1e-4, 0.10)
        print(f"    Masking threshold at T/n={Tn:.2f}: sq < 1e-3 iff ry/n < {ry_1e3:.4f}; sq < 1e-4 iff ry/n < {ry_1e4:.4f}")

    # Exact 2D canonical free bosons on an anisotropic torus via Landsberg recursion
    rx_fb, ry_fb = exact_2d_free_bosons_torus(16, 1.2, 0.8, 30.0)
    print(f"  Landsberg 2D free bosons (N=16, Lx=1.2, Ly=0.8, T=30): rx/n={rx_fb:.5f}, ry/n={ry_fb:.5f}")
    assert abs(rx_fb - 0.23843) < 5e-4 and abs(ry_fb - 0.50923) < 5e-4

    # Re-analysis of BMB (2020) Reply Fig. 1 (superfluid_y.pdf, Point K, T = 0.67 T_BKT)
    N_rep = np.array([40.0, 84.0, 135.0, 209.0])
    ry_rep = np.array([0.3290, 0.2813, 0.2748, 0.1784])
    ry_err = np.array([0.0300, 0.0540, 0.0671, 0.0620])
    w_rep = 1.0 / (ry_err ** 2)
    print("  Re-analysis of BMB (2020) Reply Fig. 1 (superfluid_y.pdf, Point K):")
    for name, x_fit in [("1/N (BMB Reply)", 1.0 / N_rep), ("1/sqrt(N) = 1/L", 1.0 / np.sqrt(N_rep))]:
        X = np.vstack([np.ones_like(x_fit), x_fit]).T
        cov = np.linalg.inv(X.T @ (w_rep[:, None] * X))
        coef = cov @ (X.T @ (w_rep * ry_rep))
        chi2_dof = float(np.sum(w_rep * (ry_rep - X @ coef) ** 2)) / 2.0
        sig0 = math.sqrt(cov[0, 0])
        print(f"    {name:16s}: intercept = {coef[0]:.4f} +/- {sig0:.4f} ({coef[0]/sig0:.2f} sigma), chi2/dof = {chi2_dof:.3f}")

    # -------------------------------------------------------------------------
    # SUITE 4: Convex-Variational Elliptic-Integral Leggett-Bragg Upper Bound
    # -------------------------------------------------------------------------
    print("\n[SUITE 4] Variational Elliptic-Integral Leggett-Bragg Bound (with Error Propagation)")
    th_q = np.linspace(0.0, math.pi, 8000, endpoint=False) + 0.5 * math.pi / 8000
    ct_q = np.cos(th_q)
    for C1 in [0.10, 0.30, 0.342, 0.426, 0.60, 0.80]:
        fm, m_st = leggett_bragg_exact(C1)
        fg = leggett_wrapped_gaussian(C1)
        if C1 <= 0.70:
            a_par = m_st / (2.0 - m_st)
            w = 1.0 / np.sqrt(1.0 - a_par * ct_q)
            c1_num = float(np.mean(w * ct_q) / np.mean(w))
            f_num = 1.0 / float(np.mean(w) * np.mean(1.0 / w))
            assert abs(c1_num - C1) < 1e-6 and abs(f_num - fm) < 1e-6
        assert fg <= fm + 1e-9
    print("  Verified closed-form pi^2/(4 K(m) E(m)) against direct numerical quadrature to < 1e-6.")

    # Application to BMB (2019) Fig. 5 (structure_factor.eps, Point K, T = 0.93 T_BKT)
    # Digitized with exact EPS error bars:
    #   S(11 dk = 53.543) = 25.445 +/- 3.984
    #   S(12 dk = 58.400) = 14.483 +/- 2.687
    #   S_bg (median k > 125) = 1.019
    S_11, dS_11 = 25.445, 3.984
    S_12, dS_12 = 14.483, 2.687
    S_bg = 1.019
    eps_d = 1e-5
    for desc, S_net, dS_net in [
        ("Single-bin (11 dk only)",           S_11 - S_bg,              dS_11),
        ("Split-Bragg (11 dk + 12 dk - 2bg)", S_11 + S_12 - 2.0 * S_bg, math.hypot(dS_11, dS_12)),
    ]:
        for N_k in [209, 213]:
            C1 = math.sqrt(S_net / N_k)
            dC1 = dS_net / (2.0 * N_k * C1)
            fm, _ = leggett_bragg_exact(C1)
            df_dC1 = (leggett_bragg_exact(C1 + eps_d)[0] - leggett_bragg_exact(C1 - eps_d)[0]) / (2.0 * eps_d)
            dfm = abs(df_dC1) * dC1
            z_k = (0.93 - fm) / math.hypot(0.07, dfm)
            fg = leggett_wrapped_gaussian(C1)
            print(f"  {desc:34s} N={N_k}: C1={C1:.4f}+/-{dC1:.4f} -> f_max={fm:.4f}+/-{dfm:.4f} "
                  f"(Gauss {fg:.4f}; vs 0.93(7): {z_k:+.2f} sigma)")
            if "Single-bin" in desc and N_k == 209:
                assert abs(fm - 0.7956) < 5e-4 and abs(dfm - 0.0292) < 5e-4
            if "Split-Bragg" in desc and N_k == 209:
                assert abs(fm - 0.7028) < 5e-4 and abs(dfm - 0.0311) < 5e-4

    # -------------------------------------------------------------------------
    # SUITE 5: Closed-Form Dipolar Kernel, Madelung Lattice & Coupled-Stripe
    #          1-Loop / 2-Loop SLL RG Conditional Separatrices (Points A-K)
    # -------------------------------------------------------------------------
    print("\n[SUITE 5] Dipolar Fourier-Bessel Kernel, Madelung Lattice & 1L/2L SLL RG Separatrices")
    max_kerr = 0.0
    for alpha_t in [0.50, 0.55, 0.60]:
        lam2 = math.sin(alpha_t) ** 2
        for kx_t in [0.0, 2.0, 10.0, 40.0]:
            y_t = 0.12
            val_ex = dipolar_fourier_kernel(kx_t, y_t, alpha_t)
            if kx_t == 0.0:
                val_q, _ = quad(
                    lambda x: 2.0 * (1.0 - 3.0 * lam2 * x * x / (x * x + y_t * y_t))
                    / ((x * x + y_t * y_t) ** 1.5),
                    0.0, np.inf, epsabs=1e-12, epsrel=1e-12,
                )
            else:
                x_sp = 4.0 * y_t
                v1, _ = quad(
                    lambda x: 2.0 * (1.0 - 3.0 * lam2 * x * x / (x * x + y_t * y_t))
                    / ((x * x + y_t * y_t) ** 1.5) * math.cos(kx_t * x),
                    0.0, x_sp, limit=200, epsabs=1e-12, epsrel=1e-12,
                )
                v2, _ = quad(
                    lambda x: 2.0 * (1.0 - 3.0 * lam2 * x * x / (x * x + y_t * y_t))
                    / ((x * x + y_t * y_t) ** 1.5),
                    x_sp, np.inf, weight="cos", wvar=kx_t, limlst=200, epsabs=1e-12, epsrel=1e-12,
                )
                val_q = v1 + v2
            max_kerr = max(max_kerr, abs(val_ex - val_q) / max(abs(val_ex), 1e-12))
    print(f"  1D dipolar Fourier-Bessel kernel max relative error vs SciPy quad = {max_kerr:.2e}")
    assert max_kerr < 1e-10
    dy_J = math.sqrt(1.60 / 256.0)
    nl_J = 256.0 * dy_J
    v_ratio_J = dipolar_fourier_kernel(2.0 * math.pi * nl_J, dy_J, 0.60) / dipolar_fourier_kernel(0.0, dy_J, 0.60)
    print(f"  Point J bare CDW/q=0 dipolar ratio v_hat(2pi*nl, dy)/v_hat(0, dy) = {v_ratio_J:.4e}")
    assert v_ratio_J < 1e-3

    # Classical Madelung check at theta = 0 (equilateral triangular lattice sqrt(3)/2) and 0.60
    res_0 = minimize_scalar(lambda r: classical_madelung_energy(0.0, r), bounds=(0.5, 2.0), method="bounded", options={"xatol": 1e-12})
    res_60 = minimize_scalar(lambda r: classical_madelung_energy(0.60, r), bounds=(1.0, 6.0), method="bounded", options={"xatol": 1e-12})
    print(f"  Classical Madelung optimal r_cl: theta=0 -> {res_0.x:.6f} (sqrt(3)/2={math.sqrt(3)/2:.6f}); theta=0.60 -> {res_60.x:.4f}")
    assert abs(res_0.x - math.sqrt(3.0) / 2.0) < 1e-6

    # Harmonic 1D dipolar zero-point constant C_zp
    xis_zp = np.linspace(1e-6, math.pi, 4000)
    ms_zp = np.arange(1, 200)
    I_zp = float(np.mean(np.sqrt(np.sum((1.0 - np.cos(xis_zp[:, None] * ms_zp[None, :])) / (ms_zp[None, :] ** 5), axis=1))))
    C_zp = 0.5 * math.sqrt(24.0) * I_zp
    z3 = float(zeta(3))
    print(f"  1D dipolar harmonic ZP constant C_zp = {C_zp:.6f} (K_mid(1.30) = {math.pi/math.sqrt(12*z3*1.30 + 8.75*C_zp*math.sqrt(1.30)):.4f})")
    assert abs(C_zp - 2.259820) < 1e-5

    # Coupled 1-loop & 2-loop SLL RG conditional separatrices across all 11 Points A-K
    sll_cases = [
        ("K", 128, 0.60, 1.665, C_zp, z3),
        ("J", 256, 0.60, 1.600, C_zp, z3),
        ("H", 400, 0.60, 1.650, C_zp, z3),
        ("E", 512, 0.60, 1.650, C_zp, z3),
        ("D", 512, 0.57, 1.650, C_zp, z3),
        ("I", 256, 0.55, 1.500, C_zp, z3),
        ("G", 400, 0.55, 1.500, C_zp, z3),
        ("C", 512, 0.55, 1.500, C_zp, z3),
        ("B", 512, 0.53, 1.490, C_zp, z3),
        ("F", 400, 0.50, 1.350, C_zp, z3),
        ("A", 512, 0.50, 1.486, C_zp, z3),
    ]
    t_rg = time.time()
    with Pool(processes=4) as pool:
        rg_rows = pool.map(_sll_rg_case_worker, sll_cases)
    print(f"\n  Coupled-stripe 1-loop & self-dual 2-loop (cJ=1/2, cC=2) SLL RG separatrices y_J^crit(0) ({time.time()-t_rg:.2f}s):")
    print(f"  {'Pt':>2s} {'n':>4s} {'th':>4s} {'r':>5s} | {'dJ(mid)':>7s} {'dC(mid)':>7s} | {'yC(A=1)':>8s} | "
          f"{'yJc_1L':>8s} {'yJc_2L':>8s} | {'K_hi..K_lo (2L)':>19s} | {'A1=0.5..1.5 (2L)':>19s} | {'cJ/cC=1..1/16':>19s} | {'r=1.35..1.80':>19s}")
    max_yJ_60_lo = 0.0
    min_yJ_le57_hi = 1e9
    max_yJ_60_r = 0.0
    min_yJ_le57_r = 1e9
    for lbl, n, th, r, eta, r_lo, r_md, r_hi, yA05, yA15, ycup, ycdn, yr135, yr180 in rg_rows:
        dJ_m, dC_m, K0m, Kpim, c0m, yC0, y1, y2 = r_md
        y2_hi = r_hi[7]
        y2_lo = r_lo[7]
        print(f"  {lbl:>2s} {n:4d} {th:4.2f} {r:5.3f} | {dJ_m:7.3f} {dC_m:7.3f} | {yC0:8.2e} | "
              f"{y1:8.2e} {y2:8.2e} | [{y2_hi:8.2e},{y2_lo:8.2e}] | [{yA05:8.2e},{yA15:8.2e}] | [{ycup:8.2e},{ycdn:8.2e}] | [{yr135:8.2e},{yr180:8.2e}]")
        if th == 0.60:
            max_yJ_60_lo = max(max_yJ_60_lo, y2_lo)
            max_yJ_60_r = max(max_yJ_60_r, yr135, yr180, y2)
        if th <= 0.57:
            min_yJ_le57_hi = min(min_yJ_le57_hi, y2_hi)
            min_yJ_le57_r = min(min_yJ_le57_r, yr135, yr180, y2)
    # Verify non-overlapping order-of-magnitude separation across opposite extremes of K bracket AND across r in [1.35, 1.80]!
    print(f"  Worst-case separation across K-bracket: max y_J^crit(theta=0.60, K_lo) = {max_yJ_60_lo:.2e} << min y_J^crit(theta<=0.57, K_hi) = {min_yJ_le57_hi:.2e}")
    print(f"  Worst-case separation across r in [1.35, 1.80] (K_mid): max(theta=0.60) = {max_yJ_60_r:.2e} << min(theta<=0.57) = {min_yJ_le57_r:.2e}")
    assert max_yJ_60_lo < 7e-4 and min_yJ_le57_hi > 2.0e-3
    assert max_yJ_60_r < 5e-5 and min_yJ_le57_r > 1.0e-2

    # Competing-order crossover angle theta*(n=256, r=1.60) where Delta_J = Delta_CDW
    xi_g = np.linspace(-math.pi, math.pi, 4000, endpoint=False) + math.pi / 4000
    B2_g = (math.pi ** 2) / 6.0 - 0.5 * math.pi * np.abs(xi_g) + 0.25 * (xi_g ** 2)

    def gap_J_C(th, mode):
        dy = math.sqrt(1.60 / 256.0)
        nl = 256.0 * dy
        eta = nl * (1.0 - 3.0 * (math.sin(th) ** 2))
        c_cl = 12.0 * z3 * eta
        c_zp = 8.75 * C_zp * math.sqrt(eta)
        ks = (math.pi / math.sqrt(math.pi ** 2 + c_zp + c_cl),
              min(1.0, math.pi / math.sqrt(c_zp + c_cl)),
              math.pi / math.sqrt(math.pi ** 2 + c_cl))
        K0 = ks[mode]
        coeff = 4.0 * (math.cos(th) ** 2) / ((math.pi ** 2) * nl * (dy ** 2))
        Kxi = 1.0 / np.sqrt(1.0 / (K0 ** 2) + coeff * B2_g)
        return float(np.mean((1.0 - np.cos(xi_g)) / (2.0 * Kxi) - 2.0 * (1.0 - np.cos(xi_g)) * Kxi))

    th_lo = brentq(lambda t: gap_J_C(t, 2), 0.54, 0.605)
    th_md = brentq(lambda t: gap_J_C(t, 1), 0.54, 0.605)
    th_hi = brentq(lambda t: gap_J_C(t, 0), 0.54, 0.605)
    print(f"  Crossover angle theta*(n=256, r=1.60) where Delta_J = Delta_CDW: [{th_lo:.4f}, {th_md:.4f}, {th_hi:.4f}] rad")
    assert 0.56 < th_lo < th_md < th_hi < 0.595

    # -------------------------------------------------------------------------
    # SUITE 6: BCH Propagator Order Check (Primitive O(tau^2) vs TI / Chin 4A O(tau^4))
    # -------------------------------------------------------------------------
    print("\n[SUITE 6] BCH Propagator Order Check (1D Harmonic Oscillator, beta=2, omega=1)")
    beta_ho = 2.0
    E_exact = 0.5 / math.tanh(0.5 * beta_ho)
    errs_prim, errs_ti, errs_c4a = [], [], []
    for M in [4, 8, 16]:
        def lnZ_prim(b):
            t = b / M
            w = math.acosh(1.0 + 0.5 * t * t) / t
            return -math.log(2.0 * math.sinh(0.5 * b * w))

        def lnZ_ti(b):
            t = b / M
            w = math.acosh(1.0 + 0.5 * t * t * (1.0 + t * t / 12.0)) / t
            return -math.log(2.0 * math.sinh(0.5 * b * w))

        def lnZ_c4a(b):
            t = b / M
            A = np.array([[1.0, 0.5 * t], [0.0, 1.0]])
            B_e = np.array([[1.0, 0.0], [(1.0 / 3.0) * t, 1.0]])
            B_m = np.array([[1.0, 0.0], [(2.0 / 3.0) * t + (t ** 3) / 36.0, 1.0]])
            w = math.acosh(0.5 * float(np.trace(B_e @ A @ B_m @ A))) / t
            return -math.log(2.0 * math.sinh(0.5 * b * w))

        db = 1e-5
        e_p = -(lnZ_prim(beta_ho + db) - lnZ_prim(beta_ho - db)) / (2.0 * db)
        e_t = -(lnZ_ti(beta_ho + db) - lnZ_ti(beta_ho - db)) / (2.0 * db)
        e_c = -(lnZ_c4a(beta_ho + db) - lnZ_c4a(beta_ho - db)) / (2.0 * db)
        errs_prim.append(abs(e_p - E_exact))
        errs_ti.append(abs(e_t - E_exact))
        errs_c4a.append(abs(e_c - E_exact))
        print(f"  M={M:2d}: |dE_Prim|={errs_prim[-1]:.3e}, |dE_TI|={errs_ti[-1]:.3e}, |dE_Chin4A|={errs_c4a[-1]:.3e}")
    ord_p = math.log2(errs_prim[1] / errs_prim[2])
    ord_t = math.log2(errs_ti[1] / errs_ti[2])
    ord_c = math.log2(errs_c4a[1] / errs_c4a[2])
    print(f"  Measured orders (M=8 -> M=16): Primitive={ord_p:.2f}, TI={ord_t:.2f}, Chin4A={ord_c:.2f}")
    assert abs(ord_p - 2.0) < 0.05 and abs(ord_t - 4.0) < 0.05 and abs(ord_c - 4.0) < 0.05

    print("\n" + "=" * 84)
    print(f"ALL 6 VERIFICATION SUITES PASSED IN {time.time() - t_start:.2f}s (EXIT 0)")
    print("=" * 84)


if __name__ == "__main__":
    run_all_suites()
