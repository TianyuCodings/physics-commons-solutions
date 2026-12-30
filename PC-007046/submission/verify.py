#!/usr/bin/env python3
"""
Self-contained verification script for Physics Commons Problem PC-007046:
"A density functional for the leading beyond-LDA exchange and correlation corrections in three dimensions"

Uses Python 3 stdlib + numpy + scipy only. Deterministic, offline, no external data.
Verifies all mathematical identities, semiclassical locking results, conditional correlation
no-go results, numerical evidence (including reconciliation with Argaman et al., PRL 129,
153001 (2022), Redd et al., JCP 160, 044101 (2024), and Burke et al., JCP 145, 054112 (2016)),
and explicit parameter-free nonlocal functional constructions for exchange (Delta E_X^{TF-KS}[n])
and correlation (Delta E_C^{Vl-RPA}[n]) reported in submission/PC-007046/SOLUTION.md.
"""

import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import concurrent.futures
import contextlib
import io
import multiprocessing
import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.fft import rfft as sp_rfft, irfft as sp_irfft
from scipy.integrate import solve_ivp
from scipy.linalg import eigh_tridiagonal, eigh, cho_factor, cho_solve, blas
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq, minimize_scalar
from scipy.special import gammaln, airy, j0, j1, spherical_jn

A_X = 0.75 * (3.0 / np.pi) ** (1.0 / 3.0)
C_TF_KIN = 0.3 * (3.0 * np.pi**2) ** (2.0 / 3.0)
C_MB_GRAD = np.pi / (16.0 * (3.0 * np.pi**2) ** (1.0 / 3.0))


# =============================================================================
# SHARED MATHEMATICAL & RADIAL / SPECTRAL UTILITIES
# =============================================================================
def three_j_zero_sq(l1, k, l2):
    """Exact squared Wigner 3j symbol (l1 k l2; 0 0 0)^2."""
    if (l1 + k + l2) % 2 != 0 or k < abs(l1 - l2) or k > l1 + l2:
        return 0.0
    g = (l1 + k + l2) // 2
    log_val = (
        gammaln(2 * g - 2 * l1 + 1)
        + gammaln(2 * g - 2 * k + 1)
        + gammaln(2 * g - 2 * l2 + 1)
        - gammaln(2 * g + 2)
        + 2.0 * (gammaln(g + 1) - gammaln(g - l1 + 1) - gammaln(g - k + 1) - gammaln(g - l2 + 1))
    )
    return float(np.exp(log_val))


def hydrogen_radial_P_dP(n, l, r):
    """Exact normalized hydrogenic radial wavefunction P_{nl}(r) = r R_{nl}(r) and dP/dr (Z=1)."""
    x = 2.0 * r / n
    alpha = 2 * l + 1
    kmax = n - l - 1
    log_p0 = -0.5 * gammaln(alpha + 1) + (l + 1) * np.log(x) - 0.5 * x
    p_prev = np.zeros_like(x)
    p_curr = np.where(log_p0 > -700.0, np.exp(np.maximum(log_p0, -700.0)), 0.0)
    dp_prev = np.zeros_like(x)
    dp_curr = ((l + 1) / x - 0.5) * p_curr
    for k in range(1, kmax + 1):
        c1 = 1.0 / np.sqrt(k * (k + alpha))
        a_k = (2 * k - 1 + alpha - x) * c1
        b_k = np.sqrt((k - 1) * (k - 1 + alpha) / (k * (k + alpha))) if k > 1 else 0.0
        p_next = a_k * p_curr - b_k * p_prev
        dp_next = a_k * dp_curr - c1 * p_curr - b_k * dp_prev
        p_prev, p_curr = p_curr, p_next
        dp_prev, dp_curr = dp_curr, dp_next
    return p_curr / n, dp_curr * (2.0 / n**2)


def ho_radial_P_dP(nr, l, r):
    """Exact normalized 3D isotropic harmonic oscillator radial wavefunction P_{nr,l}(r) (omega=1)."""
    x = r * r
    alpha = l + 0.5
    log_p0 = 0.5 * (np.log(2.0) - gammaln(alpha + 1.0)) + (l + 1.0) * np.log(r) - 0.5 * x
    p_prev = np.zeros_like(r)
    p_curr = np.where(log_p0 > -700.0, np.exp(np.maximum(log_p0, -700.0)), 0.0)
    dp_prev = np.zeros_like(r)
    dp_curr = ((l + 1.0) / r - r) * p_curr
    for k in range(1, nr + 1):
        c1 = 1.0 / np.sqrt(k * (k + alpha))
        a_k = (2 * k - 1.0 + alpha - x) * c1
        b_k = np.sqrt((k - 1.0) * (k - 1.0 + alpha) / (k * (k + alpha))) if k > 1 else 0.0
        p_next = a_k * p_curr - b_k * p_prev
        dp_next = a_k * dp_curr - (2.0 * r) * c1 * p_curr - b_k * dp_prev
        p_prev, p_curr = p_curr, p_next
        dp_prev, dp_curr = dp_curr, dp_next
    return p_curr, dp_curr


def solve_tf_universal():
    """High-precision universal neutral-atom Thomas-Fermi function phi(x) via backward DOP853."""
    lam = (np.sqrt(73.0) - 7.0) / 2.0
    b2 = 9.0 / (36.0 - 28.0 * lam)
    t_max = 1000.0
    x0 = t_max**2
    a = 100.0
    u = a * (x0 ** (-lam))
    phi0 = (144.0 / x0**3) * (1.0 - u + b2 * u**2)
    dphi0 = (144.0 / x0**4) * (-3.0 + (3.0 + lam) * u - (3.0 + 2.0 * lam) * b2 * u**2)
    z0 = 2.0 * dphi0
    sol = solve_ivp(
        lambda t, Y: [t * Y[1], 4.0 * (max(Y[0], 0.0) ** 1.5)],
        [t_max, 0.0],
        [phi0, z0],
        method="DOP853",
        rtol=1e-13,
        atol=1e-15,
        dense_output=True,
    )
    y0, z0_end = sol.y[0, -1], sol.y[1, -1]
    c = y0 ** (-1.0 / 3.0)
    B_slope = 0.5 * (c**4) * z0_end
    b_tf = 0.5 * (3.0 * np.pi / 4.0) ** (2.0 / 3.0)

    def phi_true(x_arr):
        x_arr = np.asarray(x_arr, dtype=float)
        t_raw = np.sqrt(c * x_arr)
        out = np.empty_like(x_arr)
        m = t_raw <= t_max
        out[m] = (c**3) * np.maximum(sol.sol(t_raw[m])[0], 0.0)
        out[~m] = 144.0 / (x_arr[~m] ** 3)
        return out

    return b_tf, B_slope, phi_true


def solve_radial_lapack(x, dx, r, v, l, Z_cusp, E_min, E_max=-1e-6):
    """
    Radial Schrodinger solver on logarithmic grid x = ln(r) via LAPACK symmetric
    tridiagonal eigensolver with exact inner Kato-cusp Robin boundary condition.
    """
    inv_dx2 = 1.0 / (dx * dx)
    two_r2 = 2.0 * r * r
    base_d = (2.0 * inv_dx2) + (l + 0.5) ** 2 + two_r2 * v
    r0 = r[0]
    ratio_inner = (
        np.exp(-(l + 0.5) * dx)
        * (1.0 - Z_cusp * r0 * np.exp(-dx) / (l + 1))
        / (1.0 - Z_cusp * r0 / (l + 1))
    )
    base_d[0] -= inv_dx2 * ratio_inner

    d_s = base_d / two_r2
    e_s = -inv_dx2 / (2.0 * r[:-1] * r[1:])
    ev, vec = eigh_tridiagonal(d_s, e_s, select="v", select_range=(E_min, E_max), tol=1e-13, check_finite=False)
    if len(ev) == 0:
        return []
    inv_sqrt_rdx = 1.0 / np.sqrt(r * dx)
    return [(float(ev[i]), l, i, vec[:, i] * inv_sqrt_rdx) for i in range(len(ev))]


def compute_hartree_radial(x, dx, r, n_r):
    """Radial Hartree potential on log grid x = ln(r) via cumulative trapezoidal integration."""
    f1 = 4.0 * np.pi * (r**3) * n_r
    f2 = 4.0 * np.pi * (r**2) * n_r
    Q = np.zeros_like(r)
    Q[1:] = np.cumsum(0.5 * (f1[:-1] + f1[1:]) * dx)
    U_rev = np.zeros_like(r)
    U_rev[1:] = np.cumsum(0.5 * (f2[::-1][:-1] + f2[::-1][1:]) * dx)
    return Q / r + U_rev[::-1]


def fill_states_fermi(states, N_target, T_smear=0.0):
    """Occupy lowest spherical subshells to exact electron count N_target."""
    if T_smear <= 0.0:
        occ = []
        N_rem = float(N_target)
        for E, l, nr, P in states:
            cap = 2.0 * (2 * l + 1)
            if N_rem >= cap - 1e-12:
                occ.append((E, l, nr, P, cap))
                N_rem -= cap
                if N_rem < 1e-12:
                    break
            else:
                occ.append((E, l, nr, P, N_rem))
                break
        return occ
    Es = np.array([s[0] for s in states])
    caps = np.array([2.0 * (2 * s[1] + 1) for s in states], dtype=float)
    if np.sum(caps) <= N_target + 1e-12:
        return [(s[0], s[1], s[2], s[3], cap) for s, cap in zip(states, caps)]

    def n_of_mu(mu):
        z = np.clip((Es - mu) / T_smear, -500.0, 500.0)
        return np.sum(caps / (1.0 + np.exp(z)))

    mu = brentq(lambda m: n_of_mu(m) - N_target, Es[0] - 25.0 * T_smear, Es[-1] + 25.0 * T_smear, xtol=1e-12)
    fs = 1.0 / (1.0 + np.exp(np.clip((Es - mu) / T_smear, -500.0, 500.0)))
    return [(s[0], s[1], s[2], s[3], cap * f) for s, cap, f in zip(states, caps, fs) if cap * f > 1e-10]


def compute_ex_radial_fft(x, dx, r, occ_w, return_local=False):
    """
    Spectral FFT Slater Fock exchange, E_X^LDA, G_s2, and Ma-Brueckner int n*t^2 d^3r
    for spherical subshells (E, l, nr, P, w_occ).
    """
    N_grid = len(x)
    N_fft = 2 * N_grid
    omega = 2.0 * np.pi * np.fft.rfftfreq(N_fft, d=dx)
    w_fft = np.full(len(omega), 2.0 * dx / N_fft)
    w_fft[0] = dx / N_fft
    w_fft[-1] = dx / N_fft
    sqrt_r = np.exp(0.5 * x)

    by_l = {}
    n_tot = np.zeros(N_grid)
    N_elec = 0.0
    for E, l, nr, P, w_occ in occ_w:
        f = w_occ / (2.0 * (2 * l + 1))
        by_l.setdefault(l, []).append((P, f))
        n_tot += (w_occ / (4.0 * np.pi)) * (P**2) / (r**2)
        N_elec += w_occ

    ls = sorted(by_l.keys())
    K_mat = {}
    for l1 in ls:
        for l2 in ls:
            if l2 > l1:
                continue
            K = np.zeros_like(omega)
            for k in range(abs(l1 - l2), l1 + l2 + 1, 2):
                c = (2 * l1 + 1) * (2 * l2 + 1) * three_j_zero_sq(l1, k, l2)
                alpha = k + 0.5
                K += c * (2.0 * alpha) / (alpha**2 + omega**2)
            K_mat[(l1, l2)] = K

    Ex = 0.0
    Ix_exact = np.zeros(N_grid) if return_local else None
    P_by_l = {l: np.asarray([p for p, _ in by_l[l]]) for l in ls}
    f_by_l = {l: np.asarray([f for _, f in by_l[l]]) for l in ls}
    for l1 in ls:
        P_arr1 = P_by_l[l1]
        f_arr1 = f_by_l[l1]
        for l2 in ls:
            if l2 > l1:
                continue
            P_arr2 = P_by_l[l2]
            f_arr2 = f_by_l[l2]
            K = K_mat[(l1, l2)]
            Kw = K * w_fft
            for i1 in range(len(f_arr1)):
                P1s = sqrt_r * P_arr1[i1]
                f1 = f_arr1[i1]
                if l1 == l2:
                    P2_arr = P_arr2[: i1 + 1]
                    mults = 2.0 * f1 * f_arr2[: i1 + 1]
                    mults[i1] *= 0.5
                else:
                    P2_arr = P_arr2
                    mults = 2.0 * f1 * f_arr2
                f_batch = P2_arr * P1s[None, :]
                F_batch = sp_rfft(f_batch, n=N_fft, axis=1)
                if return_local:
                    conv_b = sp_irfft(F_batch * K[None, :], n=N_fft, axis=1)[:, :N_grid]
                    Ix_exact -= np.sum(mults[:, None] * f_batch * conv_b, axis=0)
                else:
                    pwr = F_batch.real**2 + F_batch.imag**2
                    Ex -= float(np.dot(mults @ pwr, Kw))

    if return_local:
        Ex = float(np.sum(Ix_exact) * dx)

    Ix_lda = -A_X * 4.0 * np.pi * (r**3) * (n_tot ** (4.0 / 3.0))
    Ex_lda = float(np.sum(Ix_lda) * dx)

    dn_dr = np.gradient(n_tot, dx, edge_order=2) / r
    mask = n_tot > 1e-120
    s2 = np.zeros(N_grid)
    s2[mask] = (dn_dr[mask] ** 2) / (4.0 * (3.0 * np.pi**2) ** (2.0 / 3.0) * (n_tot[mask] ** (8.0 / 3.0)))
    Ix_s2 = A_X * 4.0 * np.pi * (r**3) * (n_tot ** (4.0 / 3.0)) * s2
    G_s2 = float(np.sum(Ix_s2) * dx)

    nt2 = np.zeros(N_grid)
    nt2[mask] = C_MB_GRAD * (dn_dr[mask] ** 2) / (n_tot[mask] ** (4.0 / 3.0))
    Int_nt2 = float(np.sum(4.0 * np.pi * (r**3) * nt2) * dx)

    if return_local:
        return N_elec, Ex, Ex_lda, Ex - Ex_lda, G_s2, Int_nt2, n_tot, Ix_exact, Ix_lda, Ix_s2
    return N_elec, Ex, Ex_lda, Ex - Ex_lda, G_s2, Int_nt2, n_tot


def eval_tfks_radial(x, dx, r, n_in, N_target, l_max_cap=36, T_smear=0.0):
    """
    Explicit parameter-free density functional Delta E_X^{TF-KS}[n] for radial systems.
    Depends ONLY on n(r) (zero external potential, zero exact many-electron energies).
    """
    v_tf_n = -0.5 * ((3.0 * np.pi**2 * np.maximum(n_in, 0.0)) ** (2.0 / 3.0))
    E_min = float(np.min(v_tf_n)) - 1.0
    all_states = []
    for l in range(l_max_cap):
        ch = solve_radial_lapack(x, dx, r, v_tf_n, l, 0.0, E_min, E_max=-1e-6)
        if not ch:
            break
        all_states.extend(ch)
    all_states.sort(key=lambda s: s[0])
    occ_w = fill_states_fermi(all_states, N_target, T_smear=T_smear)
    N_t, Ex_t, Ex_lda_t, dEx_t, _, _, _ = compute_ex_radial_fft(x, dx, r, occ_w)
    return N_t, dEx_t, Ex_t, Ex_lda_t


# =============================================================================
# MODULE 1: BOHR ATOMS (M=1..35) — LOG ASYMPTOTICS & META-GGA LOCKING
# =============================================================================
def run_module_1():
    print("=" * 78)
    print("MODULE 1: BOHR ATOMS (M=1..35) — SLATER VALIDATION, LOG ASYMPTOTICS & META-GGA")
    print("=" * 78)
    t0 = time.time()

    M_max = 35
    x_min = -16.0
    r_max = 2.0 * M_max**2 + 35.0 * M_max + 50.0
    x_max = np.log(r_max) + 0.6
    N_grid = 2048
    x = np.linspace(x_min, x_max, N_grid, endpoint=False)
    dx = x[1] - x[0]
    r = np.exp(x)
    sqrt_r = np.exp(0.5 * x)
    N_fft = 2 * N_grid
    omega = 2.0 * np.pi * np.fft.rfftfreq(N_fft, d=dx)
    w_fft = np.full(len(omega), 2.0 * dx / N_fft)
    w_fft[0] = dx / N_fft
    w_fft[-1] = dx / N_fft

    # Validate spectral Slater kernels against exact rational hydrogenic integrals
    P10, _ = hydrogen_radial_P_dP(1, 0, r)
    P21, _ = hydrogen_radial_P_dP(2, 1, r)
    K0 = 2.0 * 0.5 / (0.25 + omega**2) * w_fft
    K1 = 2.0 * 1.5 / (2.25 + omega**2) * w_fft
    F10 = np.fft.rfft(sqrt_r * P10 * P10, n=N_fft)
    F10_21 = np.fft.rfft(sqrt_r * P10 * P21, n=N_fft)
    F0_1s1s = float(np.sum((F10.real**2 + F10.imag**2) * K0))
    G1_1s2p = float(np.sum((F10_21.real**2 + F10_21.imag**2) * K1))
    err_F0 = abs(F0_1s1s - 5.0 / 8.0)
    err_G1 = abs(G1_1s2p - 112.0 / 2187.0)
    print(f"Slater validation: F^0(1s,1s) err = {err_F0:.2e}, G^1(1s,2p) err = {err_G1:.2e}")
    assert err_F0 < 1e-9 and err_G1 < 1e-12

    K_mat = {}
    for l1 in range(M_max):
        for l2 in range(l1 + 1):
            K = np.zeros_like(omega)
            for k in range(abs(l1 - l2), l1 + l2 + 1, 2):
                c = (2 * l1 + 1) * (2 * l2 + 1) * three_j_zero_sq(l1, k, l2)
                alpha = k + 0.5
                K += c * (2.0 * alpha) / (alpha**2 + omega**2)
            K_mat[(l1, l2)] = K * w_fft

    Ex_tot = 0.0
    n_tot = np.zeros(N_grid)
    dn_dr = np.zeros(N_grid)
    lap_n = np.zeros(N_grid)
    tau_tot = np.zeros(N_grid)
    occ_by_l = {}
    occ_arr_by_l = {}
    rows = []

    for M in range(1, M_max + 1):
        new_orbs = []
        for l in range(M):
            P, dP = hydrogen_radial_P_dP(M, l, r)
            fac = (2 * l + 1) / (2.0 * np.pi)
            R = P / r
            dR = dP / r - P / (r**2)
            # Analytical P'' from radial Schrodinger equation (zero FD error at cusp)
            d2P = (l * (l + 1) / (r**2) - 2.0 / r + 1.0 / (M**2)) * P
            n_tot += fac * (R**2)
            dn_dr += fac * (2.0 * R * dR)
            lap_n += fac * (2.0 * (dR**2) + 2.0 * R * (d2P / r))
            tau_tot += 0.5 * fac * (dR**2 + l * (l + 1) * (R**2) / (r**2))
            new_orbs.append((l, P))

        for i1, (l1, P1_raw) in enumerate(new_orbs):
            P1s = sqrt_r * P1_raw
            for l2, P2_b in occ_arr_by_l.items():
                F_b = sp_rfft(P2_b * P1s[None, :], n=N_fft, axis=1)
                K = K_mat[(max(l1, l2), min(l1, l2))]
                Ex_tot -= 2.0 * float(np.dot(np.sum(F_b.real**2 + F_b.imag**2, axis=0), K))
            for i2 in range(i1 + 1):
                l2, P2_raw = new_orbs[i2]
                F = sp_rfft(P1s * P2_raw, n=N_fft)
                K = K_mat[(max(l1, l2), min(l1, l2))]
                mult = 1.0 if i1 == i2 else 2.0
                Ex_tot -= mult * float(np.dot(F.real**2 + F.imag**2, K))

        for l, P in new_orbs:
            occ_by_l.setdefault(l, []).append(P)
            occ_arr_by_l[l] = np.asarray(occ_by_l[l])

        if M == 2:
            # Exact analytic closed-shell M=2 (1s^2 2s^2 2p^6, Z=1): -1.747881658665
            err_M2 = abs(Ex_tot - (-1.74788165866468))
            print(f"Bohr M=2 exact exchange check: Ex={Ex_tot:.12f}, err={err_M2:.2e}")
            assert err_M2 < 1e-10

        Ex_lda = -A_X * float(np.sum(4.0 * np.pi * (r**3) * (n_tot ** (4.0 / 3.0))) * dx)
        u = M + 0.5
        # Exact TF exchange for Bohr atom (Z=1, mu=-1/(2u^2)): E_X^TF = -8/(3*pi^2) * u^2
        Ex_tf = -(8.0 / (3.0 * np.pi**2)) * (u**2)

        mask = n_tot > 1e-120
        s2 = np.zeros(N_grid)
        q_l = np.zeros(N_grid)
        am1 = np.zeros(N_grid)
        s2[mask] = (dn_dr[mask] ** 2) / (4.0 * (3.0 * np.pi**2) ** (2.0 / 3.0) * (n_tot[mask] ** (8.0 / 3.0)))
        q_l[mask] = lap_n[mask] / (4.0 * (3.0 * np.pi**2) ** (2.0 / 3.0) * (n_tot[mask] ** (5.0 / 3.0)))
        tau_W = np.zeros(N_grid)
        tau_W[mask] = (dn_dr[mask] ** 2) / (8.0 * n_tot[mask])
        tau_u = C_TF_KIN * (n_tot ** (5.0 / 3.0))
        am1[mask] = (tau_tot[mask] - tau_W[mask] - tau_u[mask]) / tau_u[mask]

        w_n43 = A_X * 4.0 * np.pi * (r**3) * (n_tot ** (4.0 / 3.0))
        G_s2 = float(np.sum(w_n43 * s2) * dx)
        G_q = float(np.sum(w_n43 * q_l) * dx)
        G_am1 = float(np.sum(w_n43 * am1) * dx)
        T_chk = float(np.sum(4.0 * np.pi * (r**3) * tau_tot) * dx)
        assert abs(T_chk - M) < 1e-8
        rows.append((M, u, Ex_tot - Ex_tf, Ex_lda - Ex_tf, Ex_tot - Ex_lda, G_s2, G_q, G_am1))

    arr = np.array(rows)
    idx = arr[:, 0] >= 15
    u = arr[idx, 1]
    X = np.column_stack([np.log(u), np.ones_like(u), u ** (-2.0 / 3.0), u ** (-4.0 / 3.0), u ** (-2.0)])
    c_xtf = np.linalg.lstsq(X, arr[idx, 2], rcond=None)[0]
    c_ltf = np.linalg.lstsq(X, arr[idx, 3], rcond=None)[0]
    c_dE = np.linalg.lstsq(X, arr[idx, 4], rcond=None)[0]
    c_Gs = np.linalg.lstsq(X, arr[idx, 5], rcond=None)[0]
    c_Gq = np.linalg.lstsq(X, arr[idx, 6], rcond=None)[0]
    c_Ga = np.linalg.lstsq(X, arr[idx, 7], rcond=None)[0]
    res_dE = float(np.max(np.abs(X @ c_dE - arr[idx, 4])))

    print(f"Bohr M=15..35 fits (max residual dE_X = {res_dE:.2e}):")
    print(f"  G_s2        ln(u) = {c_Gs[0]:+.8f}  (analytic  3/pi^2   = {+3/np.pi**2:+.8f})")
    print(f"  G_q / G_s2  ln(u) = {c_Gq[0]/c_Gs[0]:+.8f}  (exact     1/3      = {+1/3:+.8f})")
    print(f"  G_(a-1)/Gs2 ln(u) = {c_Ga[0]/c_Gs[0]:+.8f}  (analytic -20/27    = {-20/27:+.8f})")
    print(f"  E_LDA-E_TF  ln(u) = {c_ltf[0]:+.8f}  (Argaman22 +2/9pi^2 = {+2/(9*np.pi**2):+.8f})")
    print(f"  E_X  -E_TF  ln(u) = {c_xtf[0]:+.8f}  (Argaman22 -7/9pi^2 = {-7/(9*np.pi**2):+.8f})")
    print(f"  E_X - E_LDA ln(u) = {c_dE[0]:+.8f}  (Argaman22 -1/pi^2  = {-1/np.pi**2:+.8f}), const={c_dE[1]:+.6f}")
    mu_bohr = -c_dE[0] / c_Gs[0]
    print(f"  mu_eff^Bohr       = {mu_bohr:.8f}  (Argaman22 1/3 = {1/3:.8f}; GGA ratio = {(10/81)/mu_bohr:.6f} vs 10/27={10/27:.6f})")

    assert abs(c_Gs[0] - 3.0 / np.pi**2) < 3e-4
    assert abs(c_Gq[0] / c_Gs[0] - 1.0 / 3.0) < 2e-4
    assert abs(c_Ga[0] / c_Gs[0] - (-20.0 / 27.0)) < 3e-3
    assert abs(c_ltf[0] - 2.0 / (9.0 * np.pi**2)) < 2e-4
    assert abs(c_dE[0] - (-1.0 / np.pi**2)) < 2e-4
    assert abs(mu_bohr - 1.0 / 3.0) < 1e-3

    # Local radial exchange plateau on Bohr M=35 (reusing occ_by_l)
    occ_35 = [(0.0, l, i, P, 2.0 * (2 * l + 1)) for l, plist in occ_by_l.items() for i, P in enumerate(plist)]
    _, _, _, _, _, _, _, Ix_ex, Ix_lda, Ix_s2 = compute_ex_radial_fft(x, dx, r, occ_35, return_local=True)
    Ix_diff = Ix_ex - Ix_lda
    print("Bohr M=35 local exchange plateau (Slater gauge) r * 4pi r^2 [e_x - e_x^LDA]:")
    for r1, r2 in [(40, 80), (80, 160), (160, 320), (640, 1280)]:
        m = (r >= r1) & (r < r2)
        Lx = float(np.sum(m) * dx)
        a_diff = float(np.sum(Ix_diff[m]) * dx / Lx)
        a_s2 = float(np.sum(Ix_s2[m]) * dx / Lx)
        print(f"  r in [{r1:4d}, {r2:4d}]: avg(Ex-LDA)={a_diff:+.7f}, avg(Ix_s2)={a_s2:+.7f}, ratio={a_diff/a_s2:+.6f}")
        if r1 in (80, 160):
            assert -0.275 < a_diff / a_s2 < -0.245
        if r1 == 640:
            assert a_diff / a_s2 < -0.40
    print(f"Module 1 elapsed: {time.time() - t0:.2f} s\n")
    return {int(row[0]): float(row[4]) for row in rows}


# =============================================================================
# MODULE 2: NEUTRAL COULOMBIC ATOMS (FIXED TF Z<=9998 + SCF KS Z<=1600 & OPEN-SHELL AUDIT)
# =============================================================================
def solve_scf_neutral_or_ion(
    Z, N_elec, b_tf, phi_tf, N_grid=1400, l_max_cap=36, max_iter=35, tol=1e-6, T_smear=0.02, mix_beta=0.15, hist_len=7
):
    """Self-consistent radial Kohn-Sham (Hartree + xLDA) via radial-density Anderson mixing."""
    x_min = -np.log(Z) - 9.0
    x_max = np.log(40.0) if N_elec >= Z else np.log(max(8.0, 20.0 * (Z ** (-1.0 / 3.0))))
    x = np.linspace(x_min, x_max, N_grid)
    dx = x[1] - x[0]
    r = np.exp(x)
    v_nuc = -Z / r
    v_tf0 = -(Z / r) * phi_tf((Z ** (1.0 / 3.0)) * r / b_tf)
    if N_elec < Z:
        v_tf0 = np.minimum(v_tf0, -(Z - N_elec) / r)
    n_cur = (1.0 / (3.0 * np.pi**2)) * np.maximum(-2.0 * v_tf0, 0.0) ** 1.5
    n_cur *= N_elec / (np.sum(4.0 * np.pi * (r**3) * n_cur) * dx)
    E_min = -0.6 * Z**2 - 2.0
    # For positive ions (N_elec < Z), bound Rydberg states accumulate near E=0 in the -(Z-N)/r tail;
    # restrict E_max well above E_HOMO (~ -0.3 Z^(4/3)) to avoid solving thousands of empty Rydberg states.
    E_max_ion = -1e-6 if N_elec >= Z else -0.02 * (Z - N_elec) * (Z ** (1.0 / 3.0))

    hist_x, hist_f = [], []
    occ_w, err = None, 1.0
    for it in range(max_iter):
        v_eff = v_nuc + compute_hartree_radial(x, dx, r, n_cur) - ((3.0 / np.pi) ** (1.0 / 3.0)) * (
            np.maximum(n_cur, 0.0) ** (1.0 / 3.0)
        )
        all_st = []
        for l in range(l_max_cap):
            ch = solve_radial_lapack(x, dx, r, v_eff, l, Z, E_min, E_max=E_max_ion)
            if not ch:
                break
            all_st.extend(ch)
        all_st.sort(key=lambda s: s[0])
        occ_w = fill_states_fermi(all_st, N_elec, T_smear=T_smear)
        n_out = np.zeros(N_grid)
        for E, l, nr, P, w_occ in occ_w:
            n_out += (w_occ / (4.0 * np.pi)) * (P**2) / (r**2)
        n_out *= N_elec / (np.sum(4.0 * np.pi * (r**3) * n_out) * dx)
        res = 4.0 * np.pi * (r**3) * (n_out - n_cur)
        err = float(np.sum(np.abs(res)) * dx / N_elec)
        if err < tol:
            n_cur = n_out
            break
        hist_x.append(4.0 * np.pi * (r**3) * n_cur)
        hist_f.append(res)
        if len(hist_x) > hist_len:
            hist_x.pop(0)
            hist_f.pop(0)
        m = len(hist_x)
        if m <= 2:
            w_next = hist_x[-1] + mix_beta * res
        else:
            F = np.column_stack(hist_f)
            A = np.zeros((m + 1, m + 1))
            A[:m, :m] = F.T @ F + 1e-12 * np.eye(m)
            A[:m, m] = 1.0
            A[m, :m] = 1.0
            rhs = np.zeros(m + 1)
            rhs[m] = 1.0
            c = np.linalg.solve(A, rhs)[:m]
            w_next = sum(c[i] * (hist_x[i] + mix_beta * hist_f[i]) for i in range(m))
        n_cur = np.maximum(w_next / (4.0 * np.pi * (r**3)), 0.0)
        n_cur *= N_elec / (np.sum(4.0 * np.pi * (r**3) * n_cur) * dx)
    return x, dx, r, occ_w, n_cur, it + 1, err


def run_module_2():
    print("=" * 78)
    print("MODULE 2: NEUTRAL COULOMBIC ATOMS — ARGAMAN ET AL. RECONCILIATION & TF-KS AUDIT")
    print("=" * 78)
    t0 = time.time()
    b_tf, B_slope, phi_tf = solve_tf_universal()
    # Verify TF constants & Hydrogen 1s Robin BC accuracy
    x_tf = np.exp(np.linspace(-20.0, 14.0, 4000))
    dx_tf = np.log(x_tf[1] / x_tf[0])
    norm_tf = float(np.sum((x_tf**1.5) * (phi_tf(x_tf) ** 1.5)) * dx_tf)
    c0_tf = -(3.0 / 7.0) * B_slope / b_tf
    cx_tf = (A_X / (((4.0 * np.pi) ** (1.0 / 3.0)) * b_tf)) * float(
        np.sum(x_tf * (phi_tf(x_tf) ** 2)) * dx_tf
    )
    print(f"Universal TF constants: B={B_slope:.10f}, c_0={c0_tf:.10f}, c_x^TF={cx_tf:.10f}, norm={norm_tf:.9f}")
    assert abs(B_slope - (-1.588071023)) < 1e-7 and abs(norm_tf - 1.0) < 1e-6
    assert abs(c0_tf - 0.768745124) < 1e-7 and abs(cx_tf - 0.220827412) < 1e-6

    # Hydrogen 1s Z=100 Robin BC check
    x_h = np.linspace(-np.log(100.0) - 9.0, np.log(10.0), 1400)
    dx_h = x_h[1] - x_h[0]
    r_h = np.exp(x_h)
    ch_h = solve_radial_lapack(x_h, dx_h, r_h, -100.0 / r_h, 0, 100.0, -6000.0, -100.0)
    err_h1s = abs(ch_h[0][0] - (-5000.0)) / 5000.0
    print(f"Hydrogen Z=100 1s energy check: E={ch_h[0][0]:.6f} (-5000.0), rel_err={err_h1s:.2e}")
    assert err_h1s < 1e-5

    # Part 2A: Pure closed-shell Fixed-TF neutral atoms (Z=18..9998) — spatial decomp,
    # Argaman et al. (PRL 129, 153001, 2022) reconciliation, and TF-KS bulk-ripple audit
    B14 = 1.0 / (4.0 * np.pi**2)      # 0.025330 (Argaman et al. 2022 conjecture)
    B7 = 7.0 / (36.0 * np.pi**2)      # 0.019701 (inner Slater-plateau value, mu=7/27)
    B17 = 17.0 / (108.0 * np.pi**2)   # 0.015949 (PC-7045 / concurrent neutral-atom value)
    print("\nPart 2A: Pure closed-shell Fixed-TF neutral atoms (Z=18..9998, p_s=0, E_max=+0.5):")
    print(f"{'Z':>5} {'dE_ex/Z':>10} {'ovlp':>9} {'G_s2/Z':>8} {'dE_TK/Z':>10} {'diff/Z':>9} {'ratio':>8} {'d_ovlp':>8} {'d_bulk':>9} {'C(1/4pi2)':>10} {'C(17/108)':>10}")
    tf_rows = []
    Z978_cache = None
    for Z in [18, 36, 54, 86, 118, 168, 290, 462, 686, 978, 1496, 2194, 3500, 6000, 9998]:
        N_grid = 1400 if Z <= 2194 else (1600 if Z <= 6000 else 1800)
        x = np.linspace(-np.log(Z) - 9.0, np.log(40.0), N_grid)
        dx = x[1] - x[0]
        r = np.exp(x)
        v = -(Z / r) * phi_tf((Z ** (1.0 / 3.0)) * r / b_tf)
        all_st = []
        for l in range(56):
            ch = solve_radial_lapack(x, dx, r, v, l, Z, -0.6 * Z**2 - 2.0, E_max=0.5)
            if not ch:
                break
            all_st.extend(ch)
        all_st.sort(key=lambda s: s[0])
        occ_w = fill_states_fermi(all_st, Z, T_smear=0.0)
        p_s = sum(1 for E, l, nr, P, w in occ_w if 1e-6 < w / (2 * (2 * l + 1)) < 1.0 - 1e-6)
        assert p_s == 0, f"Expected pure closed shell at Fixed-TF Z={Z}, got p_s={p_s}"
        N_occ, _, _, dEx, G_s2, _, n_s, Ix_ex, Ix_lda, Ix_s2 = compute_ex_radial_fft(x, dx, r, occ_w, return_local=True)
        assert abs(N_occ - Z) < 1e-6

        # TF-KS with box regularization E_max=+0.5 (all Z electrons occupied)
        v_t = -0.5 * ((3.0 * np.pi**2 * np.maximum(n_s, 0.0)) ** (2.0 / 3.0))
        st_t = []
        for l in range(56):
            ch = solve_radial_lapack(x, dx, r, v_t, l, 0.0, float(np.min(v_t)) - 1.0, E_max=0.5)
            if not ch:
                break
            st_t.extend(ch)
        st_t.sort(key=lambda s: s[0])
        occ_t = fill_states_fermi(st_t, Z, T_smear=0.0)
        N_t, _, _, dEx_t, _, _, _, Ix_t, Ix_lda_t, _ = compute_ex_radial_fft(x, dx, r, occ_t, return_local=True)
        assert abs(N_t - Z) < 1e-6

        Ix_d = Ix_ex - Ix_lda
        dI = (Ix_t - Ix_lda_t) - Ix_d
        r_c = 5.0 / Z
        r_b = 0.25 * (Z ** (-1.0 / 3.0))
        m_c = r < min(r_c, r_b)
        m_o = (r >= r_c) & (r < r_b)
        m_b = r >= max(r_c, r_b)
        c_val = float(np.sum(Ix_d[m_c]) * dx / Z)
        o_val = float(np.sum(Ix_d[m_o]) * dx / Z)
        b_val = float(np.sum(Ix_d[m_b]) * dx / Z)
        do_val = float(np.sum(dI[m_o]) * dx / Z)
        db_val = float(np.sum(dI[m_b]) * dx / Z)
        y = dEx / Z
        c14 = -(y + B14 * np.log(Z))
        c17 = -(y + B17 * np.log(Z))
        tf_rows.append((Z, y, c_val, o_val, b_val, G_s2 / Z, dEx_t / Z, (dEx_t - dEx) / Z, do_val, db_val))
        print(f"{Z:5d} {y:10.6f} {o_val:9.5f} {G_s2/Z:8.4f} {dEx_t/Z:10.6f} {(dEx_t-dEx)/Z:+9.5f} {dEx_t/dEx:8.5f} {do_val:+8.5f} {db_val:+9.5f} {c14:10.5f} {c17:10.5f}")
        if Z == 978:
            Z978_cache = (x, dx, r, v, n_s, dEx, dEx_t)

    arr_tf = np.array(tf_rows)
    print("Window-dependent 2-parameter ln(Z) fits on pure closed-shell Fixed-TF atoms (reconciling Argaman et al. 2022):")
    w_slopes = {}
    for label, lo, hi in [("Z=36..290", 36, 290), ("Z=290..2194", 290, 2194), ("Z=462..2194", 462, 2194), ("Z=462..9998", 462, 9998), ("Z=1496..9998", 1496, 9998)]:
        m = (arr_tf[:, 0] >= lo) & (arr_tf[:, 0] <= hi)
        Z_w = arr_tf[m, 0]
        X_w = np.column_stack([np.log(Z_w), np.ones_like(Z_w)])
        c_ex = np.linalg.lstsq(X_w, arr_tf[m, 1], rcond=None)[0]
        c_tk = np.linalg.lstsq(X_w, arr_tf[m, 6], rcond=None)[0]
        c_ov = np.linalg.lstsq(X_w, arr_tf[m, 3], rcond=None)[0]
        c_gs = np.linalg.lstsq(X_w, arr_tf[m, 5], rcond=None)[0]
        mu_as = -c_ex[0] / (3.0 / (4.0 * np.pi**2))
        w_slopes[label] = float(-c_ex[0])
        print(f"  {label:13s}: B_ex={-c_ex[0]:.6f} (mu_as={mu_as:.4f}), C_ex={-c_ex[1]:.5f}, B_tk={-c_tk[0]:.6f} (slope_rat={c_tk[0]/c_ex[0]:.4f}), ovlp={-c_ov[0]:.6f}, G_s2={c_gs[0]:+.5f}")
    # 3-term asymptotic fit [ln Z, 1, Z^(-1/3)] demonstrating subleading curvature
    for zmin in [36, 118, 290]:
        m = arr_tf[:, 0] >= zmin
        Z_w = arr_tf[m, 0]
        X3 = np.column_stack([np.log(Z_w), np.ones_like(Z_w), Z_w ** (-1.0 / 3.0)])
        c3 = np.linalg.lstsq(X3, arr_tf[m, 1], rcond=None)[0]
        res3 = float(np.max(np.abs(X3 @ c3 - arr_tf[m, 1])))
        print(f"  3-term [lnZ, 1, Z^-1/3] (Z>={zmin:3d}): B={-c3[0]:.6f}, C={-c3[1]:.5f}, D={-c3[2]:.5f} (max_res={res3:.2e})")
    assert 0.025 < w_slopes["Z=36..290"] < 0.028 and 0.017 < w_slopes["Z=462..9998"] < 0.021
    assert w_slopes["Z=1496..9998"] < w_slopes["Z=290..2194"] < w_slopes["Z=36..290"]

    # Bulk shell-ripple feedback diagnostic at Z=978 (smoothing out O(Z^-1/3) radial density ripples)
    x9, dx9, r9, v9, n9, dEx9, dEx9_t = Z978_cache
    n9_tf = (1.0 / (3.0 * np.pi**2)) * np.maximum(-2.0 * v9, 0.0) ** 1.5
    v9_tf_n = -0.5 * ((3.0 * np.pi**2 * np.maximum(n9, 0.0)) ** (2.0 / 3.0))
    m9_b = (r9 > 0.25 * (978.0 ** (-1.0 / 3.0))) & (r9 < 2.0 * (978.0 ** (-1.0 / 3.0)))
    rms9_rip = float(np.sqrt(np.mean(((v9_tf_n[m9_b] - v9[m9_b]) / np.abs(v9[m9_b])) ** 2)))
    rat9 = n9 / np.maximum(n9_tf, 1e-30)
    print(f"Bulk shell-ripple feedback diagnostic at Fixed-TF Z=978 (bulk rms((v_TF-v)/|v|)={rms9_rip:.5f}, Gaussian smoothing of n/n_TF in x=ln r):")
    sm_ratios = []
    for sig_pts in [0, 5, 15]:
        rat_sm = rat9 if sig_pts == 0 else gaussian_filter1d(rat9, sigma=sig_pts)
        v_sm = -0.5 * ((3.0 * np.pi**2 * np.maximum(n9_tf * rat_sm, 0.0)) ** (2.0 / 3.0))
        st_u = []
        for l in range(48):
            ch = solve_radial_lapack(x9, dx9, r9, v_sm, l, 0.0, float(np.min(v_sm)) - 1.0, E_max=0.5)
            if not ch:
                break
            st_u.extend(ch)
        st_u.sort(key=lambda s: s[0])
        occ_u = fill_states_fermi(st_u, 978, T_smear=0.0)
        _, _, _, dEx_u, _, _, _ = compute_ex_radial_fft(x9, dx9, r9, occ_u)
        sm_ratios.append(dEx_u / dEx9)
        print(f"  sigma={sig_pts:2d} pts (sig_x={sig_pts*dx9:.3f}): dE_u/Z={dEx_u/978:.6f} (ex={dEx9/978:.6f}), diff/Z={(dEx_u-dEx9)/978:+.6f}, ratio={dEx_u/dEx9:.5f}")
    assert abs(sm_ratios[-1] - 1.0) < 0.02 and sm_ratios[0] > 1.06

    # Grid convergence check at Z = 3000
    g_vals = []
    for Ng in [1200, 1600, 2200]:
        x = np.linspace(-np.log(3000.0) - 9.0, np.log(40.0), Ng)
        dx = x[1] - x[0]
        r = np.exp(x)
        v = -(3000.0 / r) * phi_tf((3000.0 ** (1.0 / 3.0)) * r / b_tf)
        all_st = []
        for l in range(40):
            ch = solve_radial_lapack(x, dx, r, v, l, 3000.0, -0.6 * 3000.0**2 - 2.0, E_max=0.5)
            if not ch:
                break
            all_st.extend(ch)
        all_st.sort(key=lambda s: s[0])
        occ_w = fill_states_fermi(all_st, 3000.0, T_smear=0.0)
        N_g, _, _, dEx_g, _, _, _ = compute_ex_radial_fft(x, dx, r, occ_w)
        assert abs(N_g - 3000.0) < 1e-6
        g_vals.append(dEx_g / 3000.0)
    grid_spread = abs(g_vals[2] - g_vals[0]) / abs(g_vals[2])
    print(f"Grid convergence at Z=3000 (N=1200,1600,2200): {[round(float(v), 6) for v in g_vals]}, rel_spread={grid_spread:.2e}")
    assert grid_spread < 2e-3

    # Part 2B: Self-consistent KS (Hartree + xLDA) neutral atoms — Argaman et al. 12-atom set (Z<=120)
    # and extended pure closed-shell sequence (Z=18..1600)
    print("\nPart 2B: Closed-shell SCF KS (Hartree + xLDA) neutral atoms (T_smear=0.002, zero partial shells):")
    arg_m = [12, 20, 36, 38, 54, 56, 80, 86, 88, 112, 118, 120]
    arg_y = []
    for Z in arg_m:
        x, dx, r, occ_w, _, _, err = solve_scf_neutral_or_ion(Z, Z, b_tf, phi_tf, N_grid=1400, l_max_cap=24, max_iter=60, T_smear=0.001)
        assert err < 2e-6
        _, _, _, dEx, _, _, _ = compute_ex_radial_fft(x, dx, r, occ_w)
        arg_y.append(dEx / Z)
    X_am = np.column_stack([np.log(np.array(arg_m, float)), np.ones(len(arg_m))])
    c_am = np.linalg.lstsq(X_am, np.array(arg_y), rcond=None)[0]
    print(f"  Argaman et al. (PRL 2022) 12-atom set m (Z=12..120): our SCF(same n) B={-c_am[0]:.5f}, C={-c_am[1]:.5f} (vs OEP-PW92 B=0.02538(26), C=0.0560(11))")
    assert 0.025 < -c_am[0] < 0.028

    print(f"{'Z':>5} {'it':>3} {'dn_L1/Z':>9} {'N_t':>6} {'dE_SCF/Z':>10} {'dE_TFKS/Z':>10} {'diff/Z':>9} {'ratio':>8} {'G_s2/Z':>8} {'nt2/Z':>8}")
    scf_results = []
    for Z in [18, 36, 54, 86, 118, 168, 290, 680, 958, 1002, 1600]:
        Ng = 1400 if Z <= 958 else 1600
        x, dx, r, occ_w, n_scf, nit, err = solve_scf_neutral_or_ion(
            Z, Z, b_tf, phi_tf, N_grid=Ng, l_max_cap=40, max_iter=60, T_smear=0.002
        )
        p_s = sum(1 for E, l, nr, P, w in occ_w if 1e-3 < w / (2 * (2 * l + 1)) < 1.0 - 1e-3)
        N_scf, _, _, dEx, G_s2, nt2, _ = compute_ex_radial_fft(x, dx, r, occ_w)
        Nt, dEx_t, _, _ = eval_tfks_radial(x, dx, r, n_scf, Z, l_max_cap=40, T_smear=0.002)
        assert err < 2e-6 and p_s == 0 and abs(N_scf - Z) < 1e-5 and abs(Nt - Z) < 1e-5
        scf_results.append((Z, dEx / Z, dEx_t / Z, G_s2 / Z, nt2 / Z))
        print(f"{Z:5d} {nit:3d} {err:9.2e} {Nt:6.1f} {dEx/Z:10.6f} {dEx_t/Z:10.6f} {(dEx_t-dEx)/Z:+9.5f} {dEx_t/dEx:8.5f} {G_s2/Z:8.4f} {nt2/Z:8.4f}")

    arr_s = np.array(scf_results)
    for tag, lo, hi in [("Z=36..290", 36, 290), ("Z=118..1600", 118, 1600)]:
        ms = (arr_s[:, 0] >= lo) & (arr_s[:, 0] <= hi)
        Xs = np.column_stack([np.log(arr_s[ms, 0]), np.ones(np.sum(ms))])
        cs_ex = float(np.linalg.lstsq(Xs, arr_s[ms, 1], rcond=None)[0][0])
        cs_tk = float(np.linalg.lstsq(Xs, arr_s[ms, 2], rcond=None)[0][0])
        cs_gs = float(np.linalg.lstsq(Xs, arr_s[ms, 3], rcond=None)[0][0])
        cs_nt = float(np.linalg.lstsq(Xs, arr_s[ms, 4], rcond=None)[0][0])
        print(f"  SCF closed-shell {tag:11s}: B_ex={-cs_ex:.6f}, B_tk={-cs_tk:.6f} (slope_rat={cs_tk/cs_ex:.4f}), G_s2={cs_gs:+.5f}, nt2={cs_nt:+.5f}")
    assert 0.21 < cs_nt < 0.27

    # Part 2C: Open-shell SCF failure diagnosis at Z=976 and Z=1538 (reproducing reviewer's 1.138 and 1.171!)
    print("\nPart 2C: Open-shell SCF diagnosis (N_grid=2400, T_smear=0.02, dn_L1/Z < 1e-6):")
    for Z, mb, hl, mi in [(976, 0.15, 7, 250), (1538, 0.06, 5, 300)]:
        x, dx, r, occ_w, n_scf, nit, err = solve_scf_neutral_or_ion(
            Z, Z, b_tf, phi_tf, N_grid=2400, l_max_cap=36, max_iter=mi, T_smear=0.02, mix_beta=mb, hist_len=hl
        )
        N_scf, _, _, dEx, _, _, _ = compute_ex_radial_fft(x, dx, r, occ_w)
        Nt, dEx_t, _, _ = eval_tfks_radial(x, dx, r, n_scf, Z, l_max_cap=36, T_smear=0.02)
        part = [(nr + l + 1, l, w, 2 * (2 * l + 1)) for E, l, nr, P, w in occ_w if 0.02 < w / (2 * (2 * l + 1)) < 0.98]
        p_str = ", ".join(f"(n={n},l={l}):{w:.1f}/{c}" for n, l, w, c in part)
        print(f"  Z={Z:4d} (it={nit:3d}, err={err:.2e}): N_scf={N_scf:.1f}, N_bound(TF-KS)={Nt:.1f} (deficit={Z-Nt:.0f}), dE_SCF/Z={dEx/Z:.6f}, dE_TFKS/Z={dEx_t/Z:.6f}, ratio={dEx_t/dEx:.5f} | partial: {p_str}")
        assert err < 1e-6 and Nt < Z - 10.0 and dEx_t / dEx > 1.13
    print(f"Module 2 elapsed: {time.time() - t0:.2f} s\n")
    return b_tf, phi_tf


# =============================================================================
# MODULE 3: SMOOTH PERIODIC MATTER — BLOCH EXCHANGE & FINITE-AMPLITUDE NONLOCALITY
# =============================================================================
def I_disks(A, B, d):
    """Exact 2D-disk Coulomb integral int_{|p|<sqrt(A)} int_{|p'|<sqrt(B)} 4pi/(|p-p'|^2+d)."""
    S = np.sqrt((A - B) ** 2 + 2.0 * d * (A + B) + d**2)
    t1 = B - A + d
    num1 = np.where(t1 >= 0.0, t1 + S, 4.0 * d * A / np.where(t1 < 0.0, S - t1, 1.0))
    t2 = A - B + d
    num2 = np.where(t2 >= 0.0, t2 + S, 4.0 * d * B / np.where(t2 < 0.0, S - t2, 1.0))
    term1 = np.where(A > 0.0, A * np.log(np.maximum(num1, 1e-300) / (2.0 * d)), 0.0)
    term2 = np.where(B > 0.0, B * np.log(np.maximum(num2, 1e-300) / (2.0 * d)), 0.0)
    term3 = -2.0 * A * B / (S + A + B + d)
    return (term1 + term2 + term3) / (4.0 * np.pi)


def _I_disks_pos(A, B, d):
    """Fast path for I_disks when A > 0, B > 0, d > 0 (algebraically identical)."""
    S = np.sqrt((A - B) ** 2 + 2.0 * d * (A + B) + d**2)
    t1 = B - A + d
    num1 = np.where(t1 >= 0.0, t1 + S, 4.0 * d * A / np.where(t1 < 0.0, S - t1, 1.0))
    t2 = A - B + d
    num2 = np.where(t2 >= 0.0, t2 + S, 4.0 * d * B / np.where(t2 < 0.0, S - t2, 1.0))
    inv_2d = 0.5 / d
    return (A * np.log(num1 * inv_2d) + B * np.log(num2 * inv_2d) - 2.0 * A * B / (S + A + B + d)) / (4.0 * np.pi)


def solve_periodic_1d_bloch(q, v_z, mu=None, n_avg_target=None, N_k=64, N_k1=None, N_kd=400, M_pw=None, N_z=64, need_ex=True):
    """3D Bloch Fock exchange per volume for arbitrary smooth 1D periodic potential v(z)."""
    if N_k1 is None:
        N_k1 = N_k
    if M_pw is None:
        M_pw = max(7, int(np.ceil(2.5 / q)) + 4)
    m_vals = np.arange(-M_pw, M_pw + 1)
    dim = len(m_vals)

    # Exact diagonal fast path for v_z == 0 (free-electron reference bias0; machine-precision identical)
    if np.max(np.abs(v_z)) == 0.0:
        k_d = -0.5 * q + (np.arange(N_kd) + 0.5) * (q / N_kd)
        wk_d = np.full(N_kd, q / N_kd)
        ev_d = 0.5 * (k_d[:, None] + m_vals[None, :] * q) ** 2
        if mu is None:
            def avg_n_of_mu0(mu_val):
                return float(np.sum(wk_d[:, None] * np.maximum(2.0 * (mu_val - ev_d), 0.0)) / (4.0 * np.pi**2))
            mu_lo = float(np.min(ev_d)) - 0.1
            mu_hi = float(np.min(ev_d)) + 3.0
            while avg_n_of_mu0(mu_hi) < n_avg_target:
                mu_hi += 2.0
            mu = brentq(lambda m: avg_n_of_mu0(m) - n_avg_target, mu_lo, mu_hi, xtol=1e-14, rtol=1e-14)
        R2_d = np.maximum(2.0 * (mu - ev_d), 0.0)
        n_avg = float(np.sum(wk_d[:, None] * R2_d) / (4.0 * np.pi**2))
        n_z = np.full(N_z, n_avg)
        if not need_ex:
            return mu, n_z
        ex_lda = -A_X * (n_avg ** (4.0 / 3.0))
        g_s2 = 0.0
        u_t, w_t = leggauss(N_k)
        t_nodes = 0.5 * (u_t + 1.0)
        wt = 0.5 * w_t
        s_t = 10.0 * t_nodes**3 - 15.0 * t_nodes**4 + 6.0 * t_nodes**5
        ds_dt = 30.0 * (t_nodes**2) * ((1.0 - t_nodes) ** 2)
        Delta_arr = q * s_t
        w_Delta = q * ds_dt * wt
        k1_arr = -0.5 * q + (np.arange(N_k1) + 0.5) * (q / N_k1)
        wk1 = q / N_k1
        ev1 = 0.5 * (k1_arr[:, None] + m_vals[None, :] * q) ** 2
        R2_1_all = np.maximum(2.0 * (mu - ev1), 0.0)
        occ1 = np.any(R2_1_all > 0.0, axis=0)
        m1_occ = m_vals[occ1]
        R2_1 = R2_1_all[:, occ1]
        j_range = range(N_k // 2) if (N_k % 2 == 0) else range(N_k)
        sym_fac = 2.0 if (N_k % 2 == 0) else 1.0
        ex_sum = 0.0
        for j in j_range:
            Dj = Delta_arr[j]
            k2_raw = k1_arr + Dj
            shift = np.floor((k2_raw + 0.5 * q) / q).astype(int)
            k2_bz = k2_raw - shift * q
            ev2 = 0.5 * (k2_bz[:, None] + m_vals[None, :] * q) ** 2
            R2_2_all = np.maximum(2.0 * (mu - ev2), 0.0)
            occ2 = np.any(R2_2_all > 0.0, axis=0)
            m2_occ = m_vals[occ2]
            R2_2 = R2_2_all[:, occ2]
            ik, ia, ib = np.nonzero((R2_1[:, :, None] > 0.0) & (R2_2[:, None, :] > 0.0))
            if len(ik) > 0:
                G_eff = m2_occ[ib] - m1_occ[ia]
                d_nz = (Dj + (G_eff - shift[ik]) * q) ** 2
                ex_sum += sym_fac * w_Delta[j] * wk1 * float(np.sum(_I_disks_pos(R2_1[ik, ia], R2_2[ik, ib], d_nz)))
        return mu, n_z, -ex_sum / (4.0 * np.pi**2), ex_lda, g_s2

    v_fft = np.fft.fft(v_z) / len(v_z)
    Nv = len(v_z)
    V_mat = np.zeros((dim, dim), dtype=complex)
    dm_mat = m_vals[:, None] - m_vals[None, :]
    m_in = np.abs(dm_mat) < Nv // 2
    V_mat[m_in] = v_fft[dm_mat[m_in] % Nv]
    V_mat = 0.5 * (V_mat + V_mat.conj().T)
    is_real = bool(np.max(np.abs(V_mat.imag)) < 1e-13)
    if is_real:
        V_mat = V_mat.real
    is_even = is_real and bool(np.max(np.abs(V_mat - V_mat[::-1, ::-1])) < 1e-13)
    idx_diag = np.arange(dim)

    def diag_bloch(k_arr, sym_half=False):
        if sym_half and is_even and (len(k_arr) % 2 == 0):
            nh = len(k_arr) // 2
            kh = k_arr[nh:]
            H = np.broadcast_to(V_mat, (nh, dim, dim)).copy()
            H[:, idx_diag, idx_diag] += 0.5 * (kh[:, None] + m_vals[None, :] * q) ** 2
            ev_h, vec_h = np.linalg.eigh(H)
            return np.concatenate([ev_h[::-1], ev_h], axis=0), np.concatenate([vec_h[::-1, ::-1, :], vec_h], axis=0)
        Nk = len(k_arr)
        H = np.broadcast_to(V_mat, (Nk, dim, dim)).copy()
        H[:, idx_diag, idx_diag] += 0.5 * (k_arr[:, None] + m_vals[None, :] * q) ** 2
        return np.linalg.eigh(H)

    # Dense uniform BZ midpoint mesh for 1D density (eliminates Fermi-kink quadrature bias in ex_lda)
    k_d = -0.5 * q + (np.arange(N_kd) + 0.5) * (q / N_kd)
    wk_d = np.full(N_kd, q / N_kd)
    z = np.linspace(0.0, 2.0 * np.pi / q, N_z, endpoint=False)
    if is_even and (N_kd % 2 == 0):
        # Exact k <-> -k parity symmetry halves diagonalization and uses pure real BLAS matmul
        nh = N_kd // 2
        kh = k_d[nh:]
        wk_h = 2.0 * wk_d[nh:]
        H_d = np.broadcast_to(V_mat, (nh, dim, dim)).copy()
        H_d[:, idx_diag, idx_diag] += 0.5 * (kh[:, None] + m_vals[None, :] * q) ** 2
        ev_h, vec_h = np.linalg.eigh(H_d)

        def avg_n_of_mu(mu_val):
            return float(np.sum(wk_h[:, None] * np.maximum(2.0 * (mu_val - ev_h), 0.0)) / (4.0 * np.pi**2))

        if mu is None:
            mu_lo = float(np.min(ev_h)) - 0.1
            mu_hi = float(np.min(ev_h)) + 3.0
            while avg_n_of_mu(mu_hi) < n_avg_target:
                mu_hi += 2.0
            mu = brentq(lambda m: avg_n_of_mu(m) - n_avg_target, mu_lo, mu_hi, xtol=1e-14, rtol=1e-14)
        R2_h = np.maximum(2.0 * (mu - ev_h), 0.0)
        occ_h = np.any(R2_h > 0.0, axis=0)
        arg_mz = q * m_vals[:, None] * z[None, :]
        v_occ = vec_h[:, :, occ_h].swapaxes(1, 2)  # (nh, n_occ, dim)
        c_re = np.matmul(v_occ, np.cos(arg_mz))
        c_im = np.matmul(v_occ, np.sin(arg_mz))
        prob = c_re * c_re + c_im * c_im
        wt_kn = (wk_h[:, None] * R2_h[:, occ_h]).ravel()
        n_z = (wt_kn @ prob.reshape(-1, N_z)) / (4.0 * np.pi**2)
    else:
        ev_d, vec_d = diag_bloch(k_d)

        def avg_n_of_mu(mu_val):
            return float(np.sum(wk_d[:, None] * np.maximum(2.0 * (mu_val - ev_d), 0.0)) / (4.0 * np.pi**2))

        if mu is None:
            mu_lo = float(np.min(ev_d)) - 0.1
            mu_hi = float(np.min(ev_d)) + 3.0
            while avg_n_of_mu(mu_hi) < n_avg_target:
                mu_hi += 2.0
            mu = brentq(lambda m: avg_n_of_mu(m) - n_avg_target, mu_lo, mu_hi, xtol=1e-14, rtol=1e-14)

        R2_d = np.maximum(2.0 * (mu - ev_d), 0.0)
        exp_mqz = np.exp(1j * q * m_vals[:, None] * z[None, :])
        occ_d = np.any(R2_d > 0.0, axis=0)
        phi_vals = np.einsum("kmn,mz->knz", vec_d[:, :, occ_d], exp_mqz)
        prob = phi_vals.real**2 + phi_vals.imag**2
        n_z = np.einsum("k,kn,knz->z", wk_d, R2_d[:, occ_d], prob) / (4.0 * np.pi**2)
    if not need_ex:
        return mu, n_z

    n_hat = np.fft.rfft(n_z)
    freqs = np.arange(len(n_hat)) * q
    dn_dz = np.fft.irfft(1j * freqs * n_hat, n=N_z)
    ex_lda = -A_X * float(np.mean(n_z ** (4.0 / 3.0)))
    s2_z = (dn_dz**2) / (4.0 * (3.0 * np.pi**2) ** (2.0 / 3.0) * (n_z ** (8.0 / 3.0)))
    g_s2 = A_X * float(np.mean((n_z ** (4.0 / 3.0)) * s2_z))

    u_t, w_t = leggauss(N_k)
    t_nodes = 0.5 * (u_t + 1.0)
    wt = 0.5 * w_t
    s_t = 10.0 * t_nodes**3 - 15.0 * t_nodes**4 + 6.0 * t_nodes**5
    ds_dt = 30.0 * (t_nodes**2) * ((1.0 - t_nodes) ** 2)
    Delta_arr = q * s_t
    w_Delta = q * ds_dt * wt

    k1_arr = -0.5 * q + (np.arange(N_k1) + 0.5) * (q / N_k1)
    wk1 = q / N_k1
    ev1, vec1 = diag_bloch(k1_arr, sym_half=True)
    R2_1 = np.maximum(2.0 * (mu - ev1), 0.0)
    occ1 = np.any(R2_1 > 0.0, axis=0)
    vec1 = vec1[:, :, occ1]
    R2_1 = R2_1[:, occ1]
    m1_max = np.max(np.abs(vec1), axis=(0, 2))
    nz_m1 = np.nonzero(m1_max > 1e-14)[0]
    m1_lo, m1_hi = int(nz_m1[0]), int(nz_m1[-1]) + 1
    vec1_H = np.ascontiguousarray(vec1.conj().swapaxes(1, 2))

    # Exact Delta <-> q - Delta symmetry when v(z) is even (symmetric k1_arr and w_Delta)
    if is_even and (N_k % 2 == 0):
        j_range = range(N_k // 2)
        sym_fac = 2.0
    else:
        j_range = range(N_k)
        sym_fac = 1.0

    ex_sum = 0.0
    for j in j_range:
        Dj = Delta_arr[j]
        k2_raw = k1_arr + Dj
        shift = np.floor((k2_raw + 0.5 * q) / q).astype(int)
        k2_bz = k2_raw - shift * q
        ev2, vec2 = diag_bloch(k2_bz)
        R2_2 = np.maximum(2.0 * (mu - ev2), 0.0)
        occ2 = np.any(R2_2 > 0.0, axis=0)
        vec2 = np.ascontiguousarray(vec2[:, :, occ2])
        R2_2 = R2_2[:, occ2]
        m2_max = np.max(np.abs(vec2), axis=(0, 2))
        nz_m2 = np.nonzero(m2_max > 1e-14)[0]
        m2_lo, m2_hi = int(nz_m2[0]), int(nz_m2[-1]) + 1

        active = (R2_1[:, :, None] > 0.0) & (R2_2[:, None, :] > 0.0)
        G_lo = m2_lo - (m1_hi - 1)
        G_hi = (m2_hi - 1) - m1_lo
        for G_bz in range(G_lo, G_hi + 1):
            a_lo = max(m1_lo, m2_lo - G_bz)
            a_hi = min(m1_hi, m2_hi - G_bz)
            if a_lo >= a_hi:
                continue
            rho = np.matmul(vec1_H[:, :, a_lo:a_hi], vec2[:, a_lo + G_bz : a_hi + G_bz, :])
            rho2 = (rho * rho) if is_real else (rho.real**2 + rho.imag**2)
            nz = active & (rho2 > 1e-26)
            if not np.any(nz):
                continue
            ik, ia, ib = np.nonzero(nz)
            d_nz = (Dj + (G_bz - shift[ik]) * q) ** 2
            ex_sum += sym_fac * w_Delta[j] * wk1 * float(np.dot(rho2[ik, ia, ib], _I_disks_pos(R2_1[ik, ia], R2_2[ik, ib], d_nz)))

    return mu, n_z, -ex_sum / (4.0 * np.pi**2), ex_lda, g_s2


def run_module_3():
    print("=" * 78)
    print("MODULE 3: SMOOTH PERIODIC MATTER — BLOCH EXCHANGE & FINITE-AMPLITUDE NONLOCALITY")
    print("=" * 78)
    t0 = time.time()

    # 3A: Uniform gas validation of I_disks
    u, w = leggauss(128)
    xg = 0.5 * (u + 1.0)
    wx = 0.5 * w
    p1 = -1.0 + 2.0 * xg[:, None]
    y = xg[None, :]
    p2 = p1 + (1.0 - p1) * (y**2)
    jac = 4.0 * (1.0 - p1) * (2.0 * y)
    ex_u = float(np.sum(jac * I_disks(1.0 - p1**2, 1.0 - p2**2, (p2 - p1) ** 2) * wx[:, None] * wx[None, :]) / (4.0 * np.pi**2))
    err_u = abs(ex_u - 1.0 / (4.0 * np.pi**3))
    print(f"Uniform gas I_disks check: -Ex/V={ex_u:.13f} (exact={1/(4*np.pi**3):.13f}), err={err_u:.2e}")
    assert err_u < 1e-10

    # 3B: Independent brute-force direct (k1, k2) quadrature cross-check at v1=0.15, q=0.50
    q_chk, v1_chk, M_chk = 0.50, 0.15, 12
    N_z = 64
    z_chk = np.linspace(0.0, 2.0 * np.pi / q_chk, N_z, endpoint=False)
    _, _, ex_ref, lda_ref, g_ref = solve_periodic_1d_bloch(q_chk, 2.0 * v1_chk * np.cos(q_chk * z_chk), mu=0.5, N_k=64, M_pw=M_chk)
    m_vals = np.arange(-M_chk, M_chk + 1)
    dim = len(m_vals)
    V_m = np.diag(np.full(dim - 1, v1_chk), 1) + np.diag(np.full(dim - 1, v1_chk), -1)

    def bloch1(k):
        e, c = np.linalg.eigh(V_m + np.diag(0.5 * (k + m_vals * q_chk) ** 2))
        r2 = np.maximum(2.0 * (0.5 - e), 0.0)
        occ = r2 > 0
        return r2[occ], c[:, occ]

    u1, w1 = leggauss(36)
    u2, w2 = leggauss(36)
    yv = 0.5 * (u2 + 1.0)
    wy = 0.5 * w2
    sv = 10.0 * yv**3 - 15.0 * yv**4 + 6.0 * yv**5
    dsv = 30.0 * (yv**2) * ((1.0 - yv) ** 2)
    ex_dir = 0.0
    for k1, wk1 in zip(0.5 * q_chk * u1, 0.5 * q_chk * w1):
        R1, C1 = bloch1(k1)
        for a, b in [(-0.5 * q_chk, k1), (k1, 0.5 * q_chk)]:
            for k2, wk2 in zip(a + (b - a) * sv, (b - a) * dsv * wy):
                R2, C2 = bloch1(k2)
                for G in range(-(dim - 1), dim):
                    rho = C1[: dim - G, :].T @ C2[G:, :] if G >= 0 else C1[-G:, :].T @ C2[: dim + G, :]
                    rho2 = rho * rho
                    if np.max(rho2) < 1e-26:
                        continue
                    ex_dir += wk1 * wk2 * float(np.sum(rho2 * I_disks(R1[:, None], R2[None, :], (k2 - k1 + G * q_chk) ** 2)))
    ex_dir = -ex_dir / (4.0 * np.pi**2)
    diff_dir = abs(ex_dir - ex_ref)
    print(f"Direct (k1,k2) cross-check (v1=0.15, q=0.50): diff={diff_dir:.2e}, mu_ex={-(ex_ref-lda_ref)/g_ref:.6f}")
    assert diff_dir < 2e-7

    # 3C: Weak linear-response limit vs finite-amplitude smooth periodic matter (zero 3D turning points!)
    q_w = 0.20
    z_w = np.linspace(0.0, 2.0 * np.pi / q_w, N_z, endpoint=False)
    M_w = 20
    _, _, ex0, lda0, _ = solve_periodic_1d_bloch(q_w, np.zeros(N_z), mu=0.5, N_k=72, M_pw=M_w)
    _, n_w, ex_w, lda_w, g_w = solve_periodic_1d_bloch(q_w, 2.0 * 0.003 * np.cos(q_w * z_w), mu=0.5, N_k=72, M_pw=M_w)
    mu_lr = -((ex_w - lda_w) - (ex0 - lda0)) / g_w
    print(f"Weak-amplitude linear response (v1=0.003, q=0.20, eta=0.60): mu_eff={mu_lr:.6f} (exact 10/81={10/81:.6f})")
    assert abs(mu_lr - 10.0 / 81.0) < 1e-3

    print("Finite-amplitude smooth periodic cosine — NUMERICAL EVIDENCE (v1=0.15, mu=0.50, zero 3D turning points):")
    print(f"{'q':>6} {'eta=8v1/q2':>10} {'nmax/nmin':>10} {'mu_ex=-dE/G':>12} {'-(Ex-TF)/G':>12} {'(LDA-TF)/G':>12}")
    mu_fin = []
    for q, Nk in [(0.50, 64), (0.30, 64), (0.20, 64), (0.12, 72), (0.08, 48)]:
        z = np.linspace(0.0, 2.0 * np.pi / q, N_z, endpoint=False)
        v_z = 2.0 * 0.15 * np.cos(q * z)
        n_tf = (1.0 / (3.0 * np.pi**2)) * (2.0 * (0.5 - v_z)) ** 1.5
        ex_tf = -A_X * float(np.mean(n_tf ** (4.0 / 3.0)))
        M_pw = max(10, int(np.ceil(2.6 / q)) + 5)
        _, n_z, ex, lda, g = solve_periodic_1d_bloch(q, v_z, mu=0.5, N_k=Nk, M_pw=M_pw)
        mu_v = -(ex - lda) / g
        c_f = -(ex - ex_tf) / g
        c_l = (lda - ex_tf) / g
        mu_fin.append(mu_v)
        print(f"{q:6.2f} {8*0.15/q**2:10.2f} {n_z.max()/n_z.min():10.4f} {mu_v:12.6f} {c_f:12.6f} {c_l:12.6f}")
        if q <= 0.30:
            assert abs(c_l - 6.0 / 81.0) < 6e-4
    # Numerical evidence of downward shift well below 10/81 = 0.12346 (still drifting slowly at q=0.08)
    print(f"  Note: mu_ex drops monotonically ({mu_fin[0]:.6f} -> {mu_fin[-1]:.6f}) and still drifts slowly at q=0.08 (Delta={mu_fin[-1]-mu_fin[-2]:+.6f}).")
    assert mu_fin[-1] < 0.114 and mu_fin[-1] < mu_fin[-2] < mu_fin[0]
    print(f"Module 3 elapsed: {time.time() - t0:.2f} s\n")


# =============================================================================
# MODULE 4: UNIFIED PARAMETER-FREE EXCHANGE FUNCTIONAL Delta E_X^{TF-KS}[n]
# =============================================================================
def run_module_4(b_tf, phi_tf, bohr_dE_map):
    print("=" * 78)
    print("MODULE 4: UNIFIED PARAMETER-FREE FUNCTIONAL Delta E_X^{TF-KS}[n] ALL GEOMETRIES")
    print("=" * 78)
    t0 = time.time()

    # 4A: Exact uniform coordinate scaling E_X^{TF-KS}[n_lam] = lam * E_X^{TF-KS}[n]
    M_sc = 4
    N_sc = M_sc * (M_sc + 1) * (2 * M_sc + 1) // 3
    x1 = np.linspace(-11.0, np.log(2.0 * M_sc**2 + 60.0), 1600)
    dx1 = x1[1] - x1[0]
    r1 = np.exp(x1)
    n1 = np.zeros_like(r1)
    for n in range(1, M_sc + 1):
        for l in range(n):
            P, _ = hydrogen_radial_P_dP(n, l, r1)
            n1 += (2 * l + 1) / (2.0 * np.pi) * (P**2) / (r1**2)
    _, dE1, _, _ = eval_tfks_radial(x1, dx1, r1, n1, N_sc, l_max_cap=M_sc + 2)
    lam_s = 2.5
    # Under n_lam(r) = lam^3 n(lam r), map grid r2 = r1 / lam => x2 = x1 - ln(lam) (identical dx!)
    x2 = x1 - np.log(lam_s)
    r2 = np.exp(x2)
    n2 = (lam_s**3) * n1
    _, dE2, _, _ = eval_tfks_radial(x2, dx1, r2, n2, N_sc, l_max_cap=M_sc + 2)
    sc_err = abs(dE2 / (lam_s * dE1) - 1.0)
    print(f"4A-i. Exact uniform coordinate scaling (lam=2.5): dE[n_lam]/(lam*dE[n]) = {dE2/(lam_s*dE1):.14f}, err={sc_err:.2e}")
    assert sc_err < 1e-11

    # 4A-ii: Explicit size-consistency FAILURE counterexample for dissimilar infinitely separated fragments
    # n_a(r) = N a^3 exp(-a r) / (8 pi), N = 18, a_A = 5 and a_B = 10 a.u.
    # Because filling h_TF[n_A + n_B] to a single common Fermi level transfers 2 electrons from A to B
    # (18 + 18 alone -> 16 + 20 together), E_X^{TF-KS} is NOT size consistent in general.
    def _solve_exp_frag(N_val, a_val, Ng=2000, r_min=1e-6, r_max=20.0, l_max=10):
        xf = np.linspace(np.log(r_min), np.log(r_max), Ng)
        dxf = xf[1] - xf[0]
        rf = np.exp(xf)
        nf = (N_val * (a_val**3) / (8.0 * np.pi)) * np.exp(-a_val * rf)
        norm_err = abs(float(np.sum(4.0 * np.pi * (rf**3) * nf) * dxf) - N_val)
        assert norm_err < 1e-5, f"Normalization error {norm_err} for a={a_val}"
        v_tf_f = -0.5 * ((3.0 * np.pi**2 * nf) ** (2.0 / 3.0))
        st_f = []
        for l in range(l_max):
            ch = solve_radial_lapack(xf, dxf, rf, v_tf_f, l, 0.0, float(np.min(v_tf_f)) - 1.0, E_max=-1e-8)
            if not ch:
                break
            st_f.extend(ch)
        st_f.sort(key=lambda s: s[0])
        return xf, dxf, rf, st_f

    def _fill_combined_fragments(comb_states, N_total, deg_tol=1e-9):
        """Occupy combined infinitely separated spectrum with equal-weight degenerate Fermi filling."""
        ordered = sorted(comb_states, key=lambda item: item[1][0])
        by_frag = {}
        N_rem = float(N_total)
        idx = 0
        n_st = len(ordered)
        while idx < n_st and N_rem > 1e-12:
            E0 = ordered[idx][1][0]
            j = idx + 1
            while j < n_st and abs(ordered[j][1][0] - E0) <= deg_tol * max(1.0, abs(E0)):
                j += 1
            grp = ordered[idx:j]
            grp_cap = sum(2.0 * (2 * s[1] + 1) for _, s in grp)
            f_grp = 1.0 if N_rem >= grp_cap - 1e-12 else (N_rem / grp_cap)
            for frag, (E, l, nr, P) in grp:
                w = f_grp * 2.0 * (2 * l + 1)
                if w > 1e-14:
                    by_frag.setdefault(frag, []).append((E, l, nr, P, w))
            N_rem -= f_grp * grp_cap
            idx = j
        return by_frag

    xA, dxA, rA, stA = _solve_exp_frag(18.0, 5.0)
    xB, dxB, rB, stB = _solve_exp_frag(18.0, 10.0)
    assert len(stA) == len(stB) == 5
    assert max(abs(b[0] / a[0] - 4.0) for a, b in zip(stA[:4], stB[:4])) < 1e-10
    assert abs(stB[4][0] / stA[4][0] - 4.0) < 1e-4
    occA_18 = fill_states_fermi(stA, 18.0, T_smear=0.0)
    occB_18 = fill_states_fermi(stB, 18.0, T_smear=0.0)
    NA_18, _, _, dEA_18, _, _, _ = compute_ex_radial_fft(xA, dxA, rA, occA_18)
    NB_18, _, _, dEB_18, _, _, _ = compute_ex_radial_fft(xB, dxB, rB, occB_18)

    # Infinitely separated dissimilar fragments filled to a single global Fermi level (N = 36)
    occ_ab = _fill_combined_fragments([("A", s) for s in stA] + [("B", s) for s in stB], 36.0)
    NA_c, _, _, dEA_c, _, _, _ = compute_ex_radial_fft(xA, dxA, rA, occ_ab["A"])
    NB_c, _, _, dEB_c, _, _, _ = compute_ex_radial_fft(xB, dxB, rB, occ_ab["B"])
    sc_fail_diff = (dEA_c + dEB_c) - (dEA_18 + dEB_18)

    # Identical-fragment additivity check (n_A + n_A at a=5, N=18+18, equal-weight degenerate filling -> 18+18)
    occ_id = _fill_combined_fragments([("A1", s) for s in stA] + [("A2", s) for s in stA], 36.0)
    NA1_id, _, _, dEA1_id, _, _, _ = compute_ex_radial_fft(xA, dxA, rA, occ_id["A1"])
    NA2_id, _, _, dEA2_id, _, _, _ = compute_ex_radial_fft(xA, dxA, rA, occ_id["A2"])
    id_diff = (dEA1_id + dEA2_id) - 2.0 * dEA_18
    print("\n4A-ii. Size-consistency failure counterexample (n_a(r) = N a^3 exp(-a r)/(8 pi), N=18, a_A=5, a_B=10):")
    print(f"  Fragment A (a=5)  bound levels: " + ", ".join(f"(n={nr+l+1},l={l}):E={E:+.6f}" for E, l, nr, _ in stA[:5]))
    print(f"  Fragment B (a=10) bound levels: " + ", ".join(f"(n={nr+l+1},l={l}):E={E:+.6f}" for E, l, nr, _ in stB[:5]))
    print(f"  Isolated: A (N={NA_18:4.1f}) dE_X={dEA_18:+.8f}, B (N={NB_18:4.1f}) dE_X={dEB_18:+.8f}, sum={dEA_18+dEB_18:+.8f} Ha")
    print(f"  Combined: A (N={NA_c:4.1f}) dE_X={dEA_c:+.8f}, B (N={NB_c:4.1f}) dE_X={dEB_c:+.8f}, sum={dEA_c+dEB_c:+.8f} Ha")
    print(f"  Size-consistency discrepancy dE_X[n_A+n_B] - (dE_X[n_A]+dE_X[n_B]) = {sc_fail_diff:+.8f} Ha (identical A+A: N=({NA1_id:.1f},{NA2_id:.1f}), diff={id_diff:+.2e} Ha)")
    assert abs(NA_18 - 18.0) < 1e-9 and abs(NB_18 - 18.0) < 1e-9
    assert abs(NA_c - 16.0) < 1e-9 and abs(NB_c - 20.0) < 1e-9
    assert abs(NA1_id - 18.0) < 1e-9 and abs(NA2_id - 18.0) < 1e-9 and abs(id_diff) < 1e-12
    assert abs(sc_fail_diff - (-1.18454)) < 1e-3

    # 4B-i: Smooth periodic matter from cosine potentials (weak v1=0.02 & large finite amplitude v1=0.15)
    print("\n4B-i. Delta E_X^{TF-KS}[n] on smooth periodic matter (fed ONLY n_ex(z), zero v_ext):")
    N_z = 64
    for label, v1, nk1_use in [("Weak (v1=0.02)", 0.02, 160), ("Large finite (v1=0.15)", 0.15, 64)]:
        print(f"  -- {label} --")
        ratios = []
        for q in [0.80, 0.50, 0.30, 0.20]:
            z = np.linspace(0.0, 2.0 * np.pi / q, N_z, endpoint=False)
            N_D = 48 if q >= 0.30 else 56
            M_pw = max(7, int(np.ceil(2.5 / q)) + 4)
            _, _, ex0, lda0, _ = solve_periodic_1d_bloch(q, np.zeros(N_z), mu=0.5, N_k=N_D, N_k1=nk1_use, M_pw=M_pw)
            bias0 = ex0 - lda0
            _, n_ex, ex_ex, lda_ex, g_ex = solve_periodic_1d_bloch(q, 2.0 * v1 * np.cos(q * z), mu=0.5, N_k=N_D, N_k1=nk1_use, M_pw=M_pw)
            v_tf_n = -0.5 * ((3.0 * np.pi**2 * n_ex) ** (2.0 / 3.0))
            _, n_t, ex_t, lda_t, g_t = solve_periodic_1d_bloch(
                q, v_tf_n, mu=None, n_avg_target=float(np.mean(n_ex)), N_k=N_D, N_k1=nk1_use, M_pw=M_pw
            )
            dE_ex = (ex_ex - lda_ex) - bias0
            dE_t = (ex_t - lda_t) - bias0
            r_val = dE_t / dE_ex
            ratios.append(r_val)
            print(
                f"    q={q:4.2f}: nmax/nmin={n_ex.max()/n_ex.min():6.3f}, bias0/g={bias0/g_ex:+.5f}, "
                f"ratio={r_val:.6f}, mu_ex={-dE_ex/g_ex:.5f}, mu_TFKS={-dE_t/g_t:.5f}"
            )
            assert abs(bias0 / g_ex) < 1e-2
            if v1 == 0.02 and q <= 0.30:
                assert abs((-dE_ex / g_ex) - 10.0 / 81.0) < 0.01
        assert ratios[-1] > 0.985 and ratios[-1] > ratios[0]

    # 4B-ii: Prescribed formal scaled periodic profile n_zeta(r) = zeta^2 n(zeta^(1/3) r) via KS inversion
    print("\n4B-ii. Prescribed formal scaled periodic density n(z) = n0*(1 + 0.70*cos(q*z)) (KS inversion):")
    n0_p = 1.0 / (3.0 * np.pi**2)
    presc_ratios = []
    for q in [0.60, 0.40, 0.25, 0.15]:
        z = np.linspace(0.0, 2.0 * np.pi / q, N_z, endpoint=False)
        n_target = n0_p * (1.0 + 0.70 * np.cos(q * z))
        M_pw = max(10, int(np.ceil(2.8 / q)) + 5)
        v_tf_tar = -0.5 * ((3.0 * np.pi**2 * n_target) ** (2.0 / 3.0))
        v_cur = v_tf_tar - np.mean(v_tf_tar)
        hx, hf = [], []
        mu_c, inv_err = 0.5, 1.0
        for it in range(55):
            mu_c, n_c = solve_periodic_1d_bloch(q, v_cur, mu=None, n_avg_target=n0_p, N_k=48, N_kd=400, M_pw=M_pw, need_ex=False)
            inv_err = float(np.max(np.abs(n_c - n_target)) / n0_p)
            if inv_err < 1e-10:
                break
            kF_c = (3.0 * np.pi**2 * np.maximum(n_c, 1e-12)) ** (1.0 / 3.0)
            step = -(np.pi**2 / kF_c) * (n_target - n_c)
            step -= np.mean(step)
            hx.append(v_cur.copy())
            hf.append(step.copy())
            if len(hx) > 12:
                hx.pop(0)
                hf.pop(0)
            m_a = len(hx)
            if m_a <= 2:
                v_cur = v_cur + 0.7 * step
            else:
                F = np.column_stack(hf)
                G_and = F.T @ F
                reg = 1e-14 * float(np.trace(G_and)) / m_a + 1e-30
                A = np.zeros((m_a + 1, m_a + 1))
                A[:m_a, :m_a] = G_and + reg * np.eye(m_a)
                A[:m_a, m_a] = 1.0
                A[m_a, :m_a] = 1.0
                rhs = np.zeros(m_a + 1)
                rhs[m_a] = 1.0
                c = np.linalg.solve(A, rhs)[:m_a]
                v_cur = sum(c[i] * (hx[i] + 0.7 * hf[i]) for i in range(m_a))
            v_cur -= np.mean(v_cur)
        assert inv_err < 1e-7, f"KS inversion failed at q={q}: inv_err={inv_err}"
        Nk_ex = 56 if q >= 0.25 else 72
        _, _, ex0, lda0, _ = solve_periodic_1d_bloch(q, np.zeros(N_z), mu=0.5, N_k=Nk_ex, N_k1=Nk_ex, M_pw=M_pw)
        bias0 = ex0 - lda0
        mu_ks, n_ks, ex_ks, lda_ks, g_ks = solve_periodic_1d_bloch(q, v_cur, mu=mu_c, N_k=Nk_ex, N_k1=Nk_ex, M_pw=M_pw)
        _, n_tk, ex_tk, lda_tk, g_tk = solve_periodic_1d_bloch(
            q, v_tf_tar, mu=None, n_avg_target=n0_p, N_k=Nk_ex, N_k1=Nk_ex, M_pw=M_pw
        )
        v_diff = float(np.sqrt(np.mean(((v_cur - mu_ks) - v_tf_tar) ** 2)))
        dE_ks = (ex_ks - lda_ks) - bias0
        dE_tk = (ex_tk - lda_tk) - bias0
        r_p = dE_tk / dE_ks
        presc_ratios.append(r_p)
        print(
            f"  q={q:4.2f} (it={it:2d}, inv_err={inv_err:.1e}): ||v_KS-v_TF||_2={v_diff:.5f} (/q^2={v_diff/q**2:.4f}), "
            f"mu_KS={-dE_ks/g_ks:.5f}, mu_TFKS={-dE_tk/g_tk:.5f}, ratio={r_p:.6f}"
        )
        if q == 0.15:
            assert -dE_ks / g_ks < 0.118  # strictly below 10/81 = 0.12346 even for prescribed pure-cosine density
    assert presc_ratios[-1] > 0.985 and presc_ratios[-1] > presc_ratios[0]

    # 4C: High-resolution Bohr atoms (M=6..20 at N_grid=2048; reuses exact Bohr dE_ex from Module 1)
    print("\n4C. Delta E_X^{TF-KS}[n] on Bohr atoms (N_grid=2048):")
    bohr_ripple_rms = None
    for M in [6, 10, 15, 20]:
        N_ex = M * (M + 1) * (2 * M + 1) // 3
        r_max = 2.0 * M**2 + 30.0 * M + 40.0
        x = np.linspace(-11.0, np.log(r_max) + 0.5, 2048)
        dx = x[1] - x[0]
        r = np.exp(x)
        n_ex = np.zeros_like(r)
        for n in range(1, M + 1):
            for l in range(n):
                P, _ = hydrogen_radial_P_dP(n, l, r)
                n_ex += (2 * l + 1) / (2.0 * np.pi) * (P**2) / (r**2)
        dEx_ex = bohr_dE_map[M]
        N_t, dEx_t, _, _ = eval_tfks_radial(x, dx, r, n_ex, N_ex, l_max_cap=M + 3)
        print(f"  M={M:2d} (N={N_ex:5d}, N_t={N_t:5.0f}): dE_ex={dEx_ex:.6f}, dE_TFKS={dEx_t:.6f}, ratio={dEx_t/dEx_ex:.6f}")
        assert abs(N_t - N_ex) < 1e-6 and abs(dEx_t / dEx_ex - 1.0) < 5e-3
        if M == 15:
            u15 = M + 0.5
            v_b15 = -1.0 / r + 1.0 / (2.0 * u15**2)
            v_tb15 = -0.5 * ((3.0 * np.pi**2 * np.maximum(n_ex, 0.0)) ** (2.0 / 3.0))
            mb15 = (r > 20.0) & (r < 0.8 * 2.0 * u15**2)
            bohr_ripple_rms = float(np.sqrt(np.mean(((v_tb15[mb15] - v_b15[mb15]) / np.abs(v_b15[mb15])) ** 2)))
    print(f"  Bohr M=15 (N=2480) bulk potential-ripple rms((v_TF-v)/|v|) = {bohr_ripple_rms:.5f} (SO(4)-suppressed O(Z^-2/3))")

    # 4D: Self-consistent positive Coulombic ions (N = Z/2): pure closed shells Z=36..2220 + open-shell (144,72)
    print("\n4D. Delta E_X^{TF-KS}[n] on SCF positive ions (N = Z/2): closed-shell & open-shell audit (NOT tending cleanly to 1):")
    print(f"  {'Z':>5} {'N':>5} {'N_t':>6} {'dn':>8} {'dE_SCF/Z':>10} {'dE_TK/Z':>10} {'diff/Z':>9} {'ratio':>8} {'p_s/p_t':>7} {'d_ovlp':>8} {'d_bulk':>9}")
    ion_cs_rows = []
    for Z, N_e, is_open in [
        (36, 18, False), (72, 36, False), (120, 60, False), (144, 72, True),
        (236, 118, False), (576, 288, False), (1500, 750, False), (2220, 1110, False),
    ]:
        Ng = 1100 if Z <= 1000 else 1300
        x, dx, r, occ_w, n_scf, nit, err = solve_scf_neutral_or_ion(
            Z, N_e, b_tf, phi_tf, N_grid=Ng, l_max_cap=36, max_iter=60, T_smear=0.05
        )
        p_s = sum(1 for E, l, nr, P, w in occ_w if 1e-3 < w / (2 * (2 * l + 1)) < 1.0 - 1e-3)
        _, _, _, dEx, _, _, _, Ixs, Ildas, _ = compute_ex_radial_fft(x, dx, r, occ_w, return_local=True)
        v_t = -0.5 * ((3.0 * np.pi**2 * np.maximum(n_scf, 0.0)) ** (2.0 / 3.0))
        st_t = []
        for l in range(36):
            ch = solve_radial_lapack(x, dx, r, v_t, l, 0.0, float(np.min(v_t)) - 1.0, E_max=-1e-6)
            if not ch:
                break
            st_t.extend(ch)
        st_t.sort(key=lambda s: s[0])
        occ_t = fill_states_fermi(st_t, N_e, T_smear=0.05 if is_open else 0.0)
        p_t = sum(1 for E, l, nr, P, w in occ_t if 1e-3 < w / (2 * (2 * l + 1)) < 1.0 - 1e-3)
        N_t, _, _, dEx_t, _, _, _, Ixt, Ildat, _ = compute_ex_radial_fft(x, dx, r, occ_t, return_local=True)
        dI = (Ixt - Ildat) - (Ixs - Ildas)
        rc, rb = 5.0 / Z, 0.25 * (Z ** (-1.0 / 3.0))
        do_v = float(np.sum(dI[(r >= rc) & (r < rb)]) * dx / Z)
        db_v = float(np.sum(dI[r >= max(rc, rb)]) * dx / Z)
        tag_o = " [open]" if is_open else ""
        print(f"  {Z:5d} {N_e:5d} {N_t:6.1f} {err:8.1e} {dEx/Z:10.6f} {dEx_t/Z:10.6f} {(dEx_t-dEx)/Z:+9.5f} {dEx_t/dEx:8.5f} {p_s:3d}/{p_t:<3d} {do_v:+8.5f} {db_v:+9.5f}{tag_o}")
        assert err < 2e-6
        if is_open:
            assert p_s > 0 and N_t < N_e and dEx_t / dEx > 1.20
        else:
            assert abs(N_t - N_e) < 1e-3 and p_s == 0 and p_t == 0 and 1.045 < dEx_t / dEx < 1.09
            ion_cs_rows.append((Z, dEx / Z, dEx_t / Z, (dEx_t - dEx) / Z))
    arr_i = np.array(ion_cs_rows)
    mi = arr_i[:, 0] >= 120
    Xi = np.column_stack([np.log(arr_i[mi, 0]), np.ones(np.sum(mi))])
    ci_ex = float(np.linalg.lstsq(Xi, arr_i[mi, 1], rcond=None)[0][0])
    ci_tk = float(np.linalg.lstsq(Xi, arr_i[mi, 2], rcond=None)[0][0])
    print(f"  Closed-shell ions (Z>=120): slope ex={ci_ex:+.6f}, TF-KS={ci_tk:+.6f} (slope_rat={ci_tk/ci_ex:.4f}); diff/Z oscillates in [{arr_i[:,3].min():+.5f}, {arr_i[:,3].max():+.5f}]")

    # 4E: Softened-Coulomb invariance test v(r) = -1/sqrt(r^2 + 1) (zero cusp, same ln u coeff!)
    print("\n4E. Softened-Coulomb cusp invariance test v(r) = -1/sqrt(r^2 + 1) (M=10..22):")
    s_rows = []
    for M in [10, 14, 18, 22]:
        N_M = M * (M + 1) * (2 * M + 1) // 3
        x = np.linspace(-10.0, np.log(2.0 * M**2 + 30.0 * M + 40.0) + 0.5, 1400)
        dx = x[1] - x[0]
        r = np.exp(x)
        v_soft = -1.0 / np.sqrt(r**2 + 1.0)
        st = []
        for l in range(M + 2):
            ch = solve_radial_lapack(x, dx, r, v_soft, l, 0.0, -1.5, -1e-7)
            if not ch:
                break
            st.extend(ch)
        st.sort(key=lambda s: s[0])
        occ_w = fill_states_fermi(st, N_M, T_smear=0.0)
        _, _, _, dEx_s, G_s, _, _ = compute_ex_radial_fft(x, dx, r, occ_w)
        s_rows.append((M + 0.5, dEx_s, G_s))
    sa = np.array(s_rows)
    Xs = np.column_stack([np.log(sa[:, 0]), np.ones_like(sa[:, 0])])
    c_dE_s = float(np.linalg.lstsq(Xs, sa[:, 1], rcond=None)[0][0])
    c_G_s = float(np.linalg.lstsq(Xs, sa[:, 2], rcond=None)[0][0])
    print(f"  Softened Coulomb ln(u): dE={c_dE_s:+.6f} (Argaman22 Bohr -1/pi^2={-1/np.pi**2:+.6f}), G={c_G_s:+.6f} (3/pi^2={3/np.pi**2:+.6f}), mu_eff={-c_dE_s/c_G_s:.5f} (1/3={1/3:.5f})")
    assert abs(c_dE_s - (-1.0 / np.pi**2)) < 4e-3 and abs(c_G_s - 3.0 / np.pi**2) < 8e-3
    print(f"Module 4 elapsed: {time.time() - t0:.2f} s\n")


# =============================================================================
# MODULE 5: 3D HARMONIC OSCILLATOR & 3D AIRY GAS (SLATER GAUGE) NONLOCALITY
# =============================================================================
def run_module_5():
    print("=" * 78)
    print("MODULE 5: 3D HARMONIC OSCILLATOR (M=1..36) & 3D AIRY GAS (SLATER GAUGE)")
    print("=" * 78)
    t0 = time.time()

    M_max = 36
    N_grid = 2048
    x = np.linspace(-10.0, np.log(np.sqrt(2.0 * (M_max + 1.0)) + 8.0) + 0.1, N_grid, endpoint=False)
    dx = x[1] - x[0]
    r = np.exp(x)
    sqrt_r = np.exp(0.5 * x)
    N_fft = 2 * N_grid
    omega = 2.0 * np.pi * np.fft.rfftfreq(N_fft, d=dx)
    w_fft = np.full(len(omega), 2.0 * dx / N_fft)
    w_fft[0] = dx / N_fft
    w_fft[-1] = dx / N_fft

    K_mat = {}
    for l1 in range(M_max):
        for l2 in range(l1 + 1):
            K = np.zeros_like(omega)
            for k in range(abs(l1 - l2), l1 + l2 + 1, 2):
                c = (2 * l1 + 1) * (2 * l2 + 1) * three_j_zero_sq(l1, k, l2)
                alpha = k + 0.5
                K += c * (2.0 * alpha) / (alpha**2 + omega**2)
            K_mat[(l1, l2)] = K * w_fft

    Ex_tot = 0.0
    n_tot = np.zeros(N_grid)
    dn_dr = np.zeros(N_grid)
    occ_by_l = {}
    occ_arr_by_l = {}
    ho_rows = []
    for M in range(1, M_max + 1):
        K_sh = M - 1
        new_orbs = []
        for l in range(K_sh % 2, K_sh + 1, 2):
            nr = (K_sh - l) // 2
            Pl, dPl = ho_radial_P_dP(nr, l, r)
            fac = (2 * l + 1) / (2.0 * np.pi)
            n_tot += fac * (Pl**2) / (r**2)
            dn_dr += fac * (2.0 * Pl * dPl / (r**2) - 2.0 * (Pl**2) / (r**3))
            new_orbs.append((l, Pl))
        for i1, (l1, Pl1) in enumerate(new_orbs):
            P1s = sqrt_r * Pl1
            for l2, P2_b in occ_arr_by_l.items():
                F_b = sp_rfft(P2_b * P1s[None, :], n=N_fft, axis=1)
                K = K_mat[(max(l1, l2), min(l1, l2))]
                Ex_tot -= 2.0 * float(np.dot(np.sum(F_b.real**2 + F_b.imag**2, axis=0), K))
            for i2 in range(i1 + 1):
                l2, Pl2 = new_orbs[i2]
                F = sp_rfft(P1s * Pl2, n=N_fft)
                K = K_mat[(max(l1, l2), min(l1, l2))]
                Ex_tot -= (1.0 if i1 == i2 else 2.0) * float(np.dot(F.real**2 + F.imag**2, K))
        for l, Pl in new_orbs:
            occ_by_l.setdefault(l, []).append(Pl)
            occ_arr_by_l[l] = np.asarray(occ_by_l[l])
        Ex_lda = -A_X * float(np.sum(4.0 * np.pi * (r**3) * (n_tot ** (4.0 / 3.0))) * dx)
        mask = n_tot > 1e-120
        s2 = np.zeros(N_grid)
        s2[mask] = (dn_dr[mask] ** 2) / (4.0 * (3.0 * np.pi**2) ** (2.0 / 3.0) * (n_tot[mask] ** (8.0 / 3.0)))
        G_s2 = A_X * float(np.sum(4.0 * np.pi * (r**3) * (n_tot ** (4.0 / 3.0)) * s2) * dx)
        u = M + 1.0
        ho_rows.append((M, u, (Ex_tot - Ex_lda) / (u**1.5), G_s2 / (u**1.5)))

    arr_ho = np.array(ho_rows)
    idx = (arr_ho[:, 0] >= 16) & (arr_ho[:, 0] % 2 == 0)
    uu = arr_ho[idx, 1]
    X = np.column_stack([np.log(uu), np.ones_like(uu), uu ** (-2.0 / 3.0), uu ** (-4.0 / 3.0)])
    c_dE = float(np.linalg.lstsq(X, arr_ho[idx, 2], rcond=None)[0][0])
    c_G = float(np.linalg.lstsq(X, arr_ho[idx, 3], rcond=None)[0][0])
    c_G_ex = 3.0 * np.sqrt(2.0) / (2.0 * np.pi**2)
    mu_ho = -c_dE / c_G
    print(f"3D HO (even M=16..36, no cusp): G_s2/u^1.5 ln(u)={c_G:+.6f} (exact {c_G_ex:+.6f}), dE_X/u^1.5 ln(u)={c_dE:+.6f}, mu_eff^HO={mu_ho:.5f} (vs 10/81={10/81:.5f})")
    assert abs(c_G - c_G_ex) < 3e-3 and 0.175 < mu_ho < 0.205

    # 3D Airy gas (Slater gauge; v(z) = z, Laplacian(v) = 0) via Christoffel-Darboux cylindrical Hankel BLAS solver
    def eval_airy_cyl(y0, L_max=80.0, scale=0.50):
        Ai0, Aip0, _, _ = airy(y0)
        n0 = (2.0 * y0**2 * Ai0**2 - 2.0 * y0 * Aip0**2 - Ai0 * Aip0) / (3.0 * np.pi)
        dn_dz0 = -(2.0 ** (1.0 / 3.0)) * (Aip0**2 - y0 * Ai0**2) / np.pi
        ix_s2 = A_X * (dn_dz0**2) / (4.0 * (3.0 * np.pi**2) ** (2.0 / 3.0) * (n0 ** (4.0 / 3.0)))
        z0 = y0 * (2.0 ** (-1.0 / 3.0))
        kFy = (3.0 * np.pi**2 * n0) ** (1.0 / 3.0) * (2.0 ** (-1.0 / 3.0))
        s_max = np.sqrt(abs(y0) + 22.0)
        N_s = int(scale * max(300, 3.2 * L_max * s_max))
        us, ws = leggauss(N_s)
        s = 0.5 * s_max * (us + 1.0)
        w_s = 0.5 * s_max * ws
        t = s * s
        Ai_y0, Aip_y0, _, _ = airy(y0 + t)

        cut = min(6.0 / kFy, 0.3 * L_max)
        dy_hi_ai = min(L_max, 18.0 - y0)
        n_neg = int(scale * max(160, 2.0 * L_max * np.sqrt(abs(y0) + L_max)))
        n_near = int(scale * 72)
        n_pos = int(scale * max(80, 1.8 * dy_hi_ai * np.sqrt(abs(y0) + 1.0)))
        segs_y = [(-L_max, -cut, n_neg), (-cut, 0.0, n_near), (0.0, cut, n_near)]
        if dy_hi_ai > cut:
            segs_y.append((cut, dy_hi_ai, n_pos))
        if L_max > dy_hi_ai:
            segs_y.append((dy_hi_ai, L_max, 40))
        dy_l, wdy_l = [], []
        for a, b, npts in segs_y:
            ug, wg = leggauss(npts)
            dy_l.append(0.5 * (b - a) * ug + 0.5 * (b + a))
            wdy_l.append(0.5 * (b - a) * wg)
        dy = np.concatenate(dy_l)
        wdy = np.concatenate(wdy_l)
        yp = y0 + dy
        g_mat = np.zeros((len(dy), N_s))
        m_ai = yp < 20.0
        Ai_yp, Aip_yp, _, _ = airy(yp[m_ai, None] + t[None, :])
        g_mat[m_ai] = (Aip_y0[None, :] * Ai_yp - Ai_y0[None, :] * Aip_yp) / dy[m_ai, None]

        rho_cut = min(8.0 / kFy, 0.3 * L_max)
        u1, w1 = leggauss(int(scale * 72))
        u2, w2 = leggauss(int(scale * max(160, 2.2 * L_max * s_max)))
        rho = np.concatenate([0.5 * rho_cut * (u1 + 1.0), 0.5 * (L_max - rho_cut) * u2 + 0.5 * (L_max + rho_cut)])
        wrho = np.concatenate([0.5 * rho_cut * w1, 0.5 * (L_max - rho_cut) * w2])
        B = (2.0 / np.pi) * (w_s * s)[:, None] * j0(s[:, None] * rho[None, :])
        gam = g_mat @ B
        R = np.sqrt(dy[:, None] ** 2 + rho[None, :] ** 2)
        kr = kFy * R
        gam_u = 3.0 * n0 * (np.sin(kr) - kr * np.cos(kr)) / (kr**3)
        ker = (rho[None, :] / R) * (wdy[:, None] * wrho[None, :])
        d_ex = -(2.0 ** (-2.0 / 3.0) / 4.0) * (2.0 * np.pi) * float(np.sum(ker * (gam**2 - gam_u**2)))
        return abs(z0) * d_ex, abs(z0) * ix_s2, z0

    # Cross-check Christoffel-Darboux 1-RDM kernel against direct J1 integral
    us_c, ws_c = leggauss(400)
    sc = 0.5 * np.sqrt(28.0) * (us_c + 1.0)
    wsc = 0.5 * np.sqrt(28.0) * ws_c
    Ai_a, Aip_a, _, _ = airy(-6.0 + sc**2)
    Ai_b, Aip_b, _, _ = airy(-8.3 + sc**2)
    gam_cd = (2.0 / np.pi) * float(np.sum(wsc * sc * j0(1.7 * sc) * (Aip_a * Ai_b - Ai_a * Aip_b) / (-2.3)))
    gam_j1 = (4.0 / (np.pi * 1.7)) * float(np.sum(wsc * (sc**2) * Ai_a * Ai_b * j1(1.7 * sc)))
    cd_err = abs(gam_cd - gam_j1)
    assert cd_err < 1e-14

    # Explicit coarse-vs-fine convergence check at y = -6.0
    v_c6, _, _ = eval_airy_cyl(-6.0, L_max=70.0, scale=0.45)
    v_f6, _, _ = eval_airy_cyl(-6.0, L_max=110.0, scale=0.65)
    conv_err6 = abs(v_c6 - v_f6)
    assert conv_err6 < 1.5e-5

    plat_s2_z = 9.0 / (32.0 * np.pi**3)
    print(f"\n3D Airy gas (Slater gauge; v(z)=z; CD vs J1 err={cd_err:.2e}, y=-6 conv diff={conv_err6:.2e}; GGA predicts {-(10/81)*plat_s2_z:+.6f}):")
    airy_vals = []
    for y0 in [-3.0, -3.5, -4.5, -5.5, -6.0, -7.0, -7.5]:
        zd_ex, zix_s2, z0 = eval_airy_cyl(y0, L_max=80.0, scale=0.50)
        airy_vals.append(zd_ex)
        ph_pi = (4.0 / 3.0) * (abs(y0) ** 1.5) / np.pi
        print(f"  y={y0:5.1f} (z={z0:6.3f}, phase/pi={ph_pi:4.2f}): |z|*d_ex={zd_ex:+.7f}, |z|*Ix_s2={zix_s2:+.7f}")
    airy_mean = float(np.mean(airy_vals))
    print(f"  Airy scan mean(|z|*d_ex) = {airy_mean:+.7f} (positive, opposite sign to GGA {-(10/81)*plat_s2_z:+.6f})")
    assert min(airy_vals) < -1e-4 and max(airy_vals) > 5e-4 and airy_mean > 1e-4
    print(f"Module 5 elapsed: {time.time() - t0:.2f} s\n")


# =============================================================================
# MODULE 6: CORRELATION (E_C) — CONDITIONAL SEMILOCAL NO-GO & VLASOV-RPA FUNCTIONAL
# =============================================================================
def R_lind(u):
    u = np.asarray(u, dtype=float)
    out = np.empty_like(u)
    small = u < 1e-8
    large = u > 1e3
    mid = (~small) & (~large)
    out[small] = 1.0 - 0.5 * np.pi * u[small] + u[small] ** 2
    ul = u[large]
    i2 = 1.0 / (ul * ul)
    out[large] = i2 * (1.0 / 3.0 - i2 * (1.0 / 5.0 - i2 * (1.0 / 7.0 - i2 / 9.0)))
    um = u[mid]
    out[mid] = 1.0 - um * np.arctan(1.0 / um)
    return out


def csqrt_same_branch(A, k1q):
    s = np.sqrt(A * A - k1q * k1q)
    return np.where((s.real * A.real + s.imag * A.imag) < 0, -s, s)


def disk_int(A, k1_sq, qp):
    if qp < 1e-12:
        return k1_sq / (4.0 * np.pi * A)
    return k1_sq / (2.0 * np.pi * (A + csqrt_same_branch(A, np.sqrt(k1_sq) * qp)))


def quantum_bloch_vertices(qx, qz, q0, w, v1, v2_0=0.0, offdiag=False, M_harm=3, N_kz=80):
    """Exact 3D non-interacting quantum Bloch susceptibility (diagonal or off-diagonal q -> q+q0)."""
    mu = 0.5
    M_pw = int(np.ceil(1.6 / q0)) + M_harm
    m_arr = np.arange(-M_pw, M_pw + 1)
    dim = len(m_arr)
    off = np.full(dim - 1, v1)
    kg, wkg = leggauss(N_kz)
    chi_sum = 0.0
    for kz, wk in zip(0.5 * q0 * kg, 0.5 * q0 * wkg):
        H1 = np.diag(0.5 * (kz + m_arr * q0) ** 2 + v2_0) + np.diag(off, 1) + np.diag(off, -1)
        E1, C1 = np.linalg.eigh(H1)
        H2 = np.diag(0.5 * (kz + qz + m_arr * q0) ** 2 + v2_0) + np.diag(off, 1) + np.diag(off, -1)
        E2, C2 = np.linalg.eigh(H2)
        M_q = C2.T @ C1
        prod = (C2[1:, :].T @ C1[:-1, :]) * M_q if offdiag else M_q * M_q
        occ1 = E1 < mu
        E1_o = E1[occ1]
        k1_sq = 2.0 * (mu - E1_o)
        v1_s = np.sum(prod[:, occ1] * disk_int((E1_o[None, :] - E2[:, None] - 0.5 * qx**2) + 1j * w, k1_sq[None, :], qx))
        occ2 = E2 < mu
        E2_o = E2[occ2]
        k2_sq = 2.0 * (mu - E2_o)
        v2_s = np.sum(prod[occ2, :] * disk_int((E1[None, :] - E2_o[:, None] + 0.5 * qx**2) + 1j * w, k2_sq[:, None], qx))
        chi_sum += (1.0 / np.pi) * wk * (v1_s - v2_s)
    return float(chi_sum.real)


def run_module_6():
    print("=" * 78)
    print("MODULE 6: CORRELATION (E_C) — CONDITIONAL NO-GO (ASSUMING E_C=RPA AT O(zeta)) & VLASOV-RPA")
    print("=" * 78)
    t0 = time.time()

    k_s = np.sqrt(4.0 / np.pi)
    n_0 = 1.0 / (3.0 * np.pi**2)
    inv_pi2 = 1.0 / (np.pi**2)
    sg, wsg = leggauss(14)
    s_v = 0.5 * (sg + 1.0)
    ws_v = 0.5 * wsg

    def eval_trig_point(qx, qz, q0, w):
        q2 = qx**2 + qz**2
        qpz = qz + q0
        qp2 = qx**2 + qpz**2
        gdq = q0 * qz
        gdqp = q0 * qpz
        qdqp = qx**2 + qz * qpz
        w2 = w * w
        Q0 = w2 + q2
        Q1 = w2 + qp2
        d0 = w2 + qx**2
        sd0 = np.sqrt(d0)
        dth = np.arctan2(abs(q0) * sd0, w2 + qdqp)
        th0 = np.arctan2(gdq, abs(q0) * sd0)
        a = dth * s_v
        b = dth * (1.0 - s_v)
        th = th0 + a
        cth = np.cos(th)
        if dth < 1e-7:
            ua, ub, dos = s_v, 1.0 - s_v, 1.0 + dth**2 / 6.0
        else:
            sd = np.sin(dth)
            ua, ub, dos = np.sin(a) / sd, np.sin(b) / sd, dth / sd
        sQ0, sQ1 = np.sqrt(Q0), np.sqrt(Q1)
        I210 = dos / (sQ0 * Q1 * sd0) * np.sum(ws_v * ua * cth)
        I311 = dos / (Q0 * Q1 * d0) * np.sum(ws_v * ua * ub * cth**2)
        I211 = dos / (Q0 * Q1) * np.sum(ws_v * ua * ub)
        I302 = dos / (Q0 * sQ0 * sQ1 * d0) * np.sum(ws_v * ub**2 * cth**2)
        I202 = dos / (Q0 * sQ0 * sQ1) * np.sum(ws_v * ub**2)
        I403 = dos / (Q0**2 * sQ1 * d0 * sd0) * np.sum(ws_v * ub**3 * cth**3)
        I303 = dos / (Q0**2 * sQ1 * sd0) * np.sum(ws_v * ub**3 * cth)
        I412 = dos / (Q0 * sQ0 * Q1 * d0 * sd0) * np.sum(ws_v * ua * ub**2 * cth**3)
        I312 = dos / (Q0 * sQ0 * Q1 * sd0) * np.sum(ws_v * ua * ub**2 * cth)
        J12 = 2.0 * w * I210
        J22 = 8.0 * w2 * I311 - 2.0 * I211
        J31 = 4.0 * w2 * I302 - I202
        J41 = 8.0 * w * w2 * I403 - 4.0 * w * I303
        J32 = 24.0 * w * w2 * I412 - 12.0 * w * I312
        g3 = inv_pi2 * (qp2 / Q1 - w * gdqp * J12)
        t2a = inv_pi2 * gdq * (2.0 * q2 * J31 + qdqp * J22)
        t2b = inv_pi2 * gdq * (2.0 * gdq * (J31 - w * J41) + gdqp * (J22 - w * J32))
        return float(g3), float(t2a + t2b)

    # 6A: Symmetry, static limit at finite q0, and q0->0 thermodynamic identity
    g3_a, _ = eval_trig_point(0.7, 0.4, 0.5, 0.8)
    g3_b, _ = eval_trig_point(0.7, 0.9, -0.5, 0.8)
    sym_err = abs(g3_a - g3_b)

    g3_st, g4_sp = eval_trig_point(0.7, 0.4, +0.5, 1e-6)
    _, g4_sm = eval_trig_point(0.7, 0.4, -0.5, 1e-6)
    u_st = 1e-6 / np.hypot(0.7, 0.4)
    chi2_st = (1.0 / 9.0) * (inv_pi2 / (1.0 + u_st**2) - inv_pi2 * (u_st**2 - 1.0) / (1.0 + u_st**2) ** 2 + g4_sp + g4_sm)
    st_err_g3 = abs(g3_st - inv_pi2)
    st_err_c2 = abs(chi2_st - 2.0 * inv_pi2 / 9.0)

    # Thermo compressibility identity at q0 = 1e-4
    qx_t, qz_t, w_t = 0.6, 0.5, 0.7
    q2_t = qx_t**2 + qz_t**2
    u_t = w_t / np.sqrt(q2_t)
    g3_p, g4_p = eval_trig_point(qx_t, qz_t, +1e-4, w_t)
    g3_m, g4_m = eval_trig_point(qx_t, qz_t, -1e-4, w_t)
    chi2_t = (1.0 / 9.0) * (inv_pi2 / (1.0 + u_t**2) - inv_pi2 * (u_t**2 - 1.0) / (1.0 + u_t**2) ** 2 + g4_p + g4_m)
    X0_t = (k_s**2 / q2_t) * float(R_lind(u_t))
    X1_t = (1.0 / 3.0) * (k_s**2 / q2_t) / (1.0 + u_t**2)
    X2_t = -(2.0 / 9.0) * (k_s**2 / q2_t) / (1.0 + u_t**2) ** 2
    rpa2_loc_t = -(X0_t / (1.0 + X0_t)) * X2_t - (X1_t**2) / (1.0 + X0_t) ** 2
    vq_eff_t = 4.0 * np.pi / (q2_t + k_s**2 * float(R_lind(u_t)))
    rpa2_vl_t = (X0_t / (1.0 + X0_t)) * (4.0 * np.pi / q2_t) * chi2_t - 0.5 * (1.0 / 9.0) * (vq_eff_t**2) * (g3_p**2 + g3_m**2)
    thermo_err = abs(rpa2_vl_t - rpa2_loc_t)

    print(f"6A. Vlasov vertex checks: symmetry err={sym_err:.2e}, static Gamma3 err={st_err_g3:.2e}, static chi2 err={st_err_c2:.2e}, thermo(q0=1e-4) err={thermo_err:.2e}")
    assert sym_err < 1e-14 and st_err_g3 < 1e-11 and st_err_c2 < 1e-11 and thermo_err < 2e-6

    # 6B: Quantum 3D Bloch convergence to classical Vlasov vertices as lam = q/k_F -> 0
    print("\n6B. 3D quantum Bloch vertex convergence to Vlasov as lam ~ zeta^(-1/3) -> 0:")
    errs_g3 = []
    for lam in [0.40, 0.20, 0.10, 0.05]:
        v1 = 1e-4 * (lam**2)
        g3_q = quantum_bloch_vertices(0.7 * lam, 0.4 * lam, 0.5 * lam, 0.8 * lam, v1, offdiag=True, N_kz=60) / v1
        re = abs(g3_q - g3_a) / abs(g3_a)
        errs_g3.append(re)
        print(f"  Gamma3 lam={lam:4.2f}: quantum={g3_q:.10f}, Vlasov={g3_a:.10f}, rel_err={re:.3e}")
    assert errs_g3[-1] < 1e-4 and abs(errs_g3[-2] / errs_g3[-1] - 4.0) < 0.1  # exact O(lam^2) scaling!

    # Also verify diagonal 4-point vertex in the pinch regime (q=0.3*lam, q0=0.5*lam, alp=0.05, psi=0.7)
    alp_p, psi_p = 0.05, 0.7
    u_p = np.sin(alp_p) * np.tan(psi_p)
    _, g4_pp = eval_trig_point(0.3 * np.sin(alp_p), 0.3 * np.cos(alp_p), +0.5, 0.3 * u_p)
    _, g4_pm = eval_trig_point(0.3 * np.sin(alp_p), 0.3 * np.cos(alp_p), -0.5, 0.3 * u_p)
    chi2_vl_p = (1.0 / 9.0) * (inv_pi2 / (1.0 + u_p**2) - inv_pi2 * (u_p**2 - 1.0) / (1.0 + u_p**2) ** 2 + g4_pp + g4_pm)
    c2_q_list = []
    for lam in [0.20, 0.10, 0.05]:
        eps_p = 0.02 * (0.5 * lam) ** 2
        c0 = quantum_bloch_vertices(0.3 * lam * np.sin(alp_p), 0.3 * lam * np.cos(alp_p), 0.5 * lam, 0.3 * lam * u_p, 0.0, 0.0, N_kz=60)
        cp = quantum_bloch_vertices(0.3 * lam * np.sin(alp_p), 0.3 * lam * np.cos(alp_p), 0.5 * lam, 0.3 * lam * u_p, -eps_p / 3.0, (eps_p**2) / 9.0, N_kz=60)
        c2_q = (cp - c0) / (eps_p**2)
        c2_q_list.append(c2_q)
        print(f"  chi^(2) pinch lam={lam:4.2f}: quantum={c2_q:+.8f}, Vlasov={chi2_vl_p:+.8f}")
    assert abs(c2_q_list[-1] - chi2_vl_p) / abs(chi2_vl_p) < 0.025

    # 6C: Exact Ma-Brueckner limit beta_{Vl-RPA}(0+) via O(q0^2) Richardson extraction
    def compute_beta_zero(Nq=48, Nu=48):
        sg10, wsg10 = leggauss(10)
        sv10, wsv10 = 0.5 * (sg10 + 1.0), 0.5 * wsg10
        ag, wag = leggauss(6)
        cos_a = 0.5 * (ag + 1.0)[None, :]
        wa = 0.5 * wag[None, :]
        sin_a = np.sqrt(1.0 - cos_a**2)
        ug, wug = leggauss(Nu)
        phi_u = 0.25 * np.pi * (ug + 1.0)
        tu = np.tan(phi_u)
        u = (tu**2)[:, None]
        wu = (2.0 * tu * 0.25 * np.pi * wug / np.cos(phi_u) ** 2)[:, None]
        w_ua = wu * wa
        qg, wqg = leggauss(Nq)
        phi_q = 0.25 * np.pi * (qg + 1.0)
        tq = np.tan(phi_q)
        q_v = k_s * (tq**2)
        wq_v = k_s * (2.0 * tq * 0.25 * np.pi * wqg / np.cos(phi_q) ** 2)
        u2 = u * u
        Ru = R_lind(u)
        d_S2 = -inv_pi2 * (u2 - 1.0) / (1.0 + u2) ** 2
        g3_d = inv_pi2 / (1.0 + u2)

        def eval_h(q, h_rel):
            q0 = h_rel * q
            q2 = q * q
            w = q * u
            w2 = w * w
            X0 = (k_s**2 / q2) * Ru
            X1 = (1.0 / 3.0) * (k_s**2 / q2) / (1.0 + u2)
            X2 = -(2.0 / 9.0) * (k_s**2 / q2) / (1.0 + u2) ** 2
            rpa2_loc = -(X0 / (1.0 + X0)) * X2 - (X1**2) / (1.0 + X0) ** 2
            qz = q * cos_a
            qx2 = q2 * (sin_a**2)
            vq = 4.0 * np.pi / q2
            vq_eff = 4.0 * np.pi / (q2 + k_s**2 * Ru)
            g4_s = np.zeros((Nu, 6))
            off_s = np.zeros((Nu, 6))
            for sgn in (+1.0, -1.0):
                g = sgn * q0
                qpz = qz + g
                qp2 = qx2 + qpz**2
                qp = np.sqrt(qp2)
                gdq = g * qz
                gdqp = g * qpz
                qdqp = qx2 + qz * qpz
                D = w2[:, :, None] + q2 + 2.0 * gdq[:, :, None] * sv10[None, None, :] + (g**2) * (sv10[None, None, :] ** 2)
                iD = 1.0 / D
                iD2 = iD * iD
                iD3 = iD2 * iD
                iD4 = iD2 * iD2
                om = 1.0 - sv10
                J12 = np.sum((2.0 * w[:, :, None] * sv10[None, None, :] * iD2) * wsv10[None, None, :], axis=2)
                J22 = np.sum(((sv10 * om)[None, None, :] * (8.0 * w2[:, :, None] * iD3 - 2.0 * iD2)) * wsv10[None, None, :], axis=2)
                J31 = np.sum(((om**2)[None, None, :] * (4.0 * w2[:, :, None] * iD3 - iD2)) * wsv10[None, None, :], axis=2)
                J41 = np.sum(((om**3)[None, None, :] * (8.0 * (w * w2)[:, :, None] * iD4 - 4.0 * w[:, :, None] * iD3)) * wsv10[None, None, :], axis=2)
                J32 = np.sum(((om**2 * sv10)[None, None, :] * (24.0 * (w * w2)[:, :, None] * iD4 - 12.0 * w[:, :, None] * iD3)) * wsv10[None, None, :], axis=2)
                g3 = inv_pi2 * (qp2 / (w2 + qp2) - w * gdqp * J12)
                g4_s += inv_pi2 * gdq * (2.0 * q2 * J31 + qdqp * J22 + 2.0 * gdq * (J31 - w * J41) + gdqp * (J22 - w * J32))
                vqp_eff = 4.0 * np.pi / (qp2 + k_s**2 * R_lind(w / qp))
                off_s += -0.5 * (1.0 / 9.0) * vq_eff * vqp_eff * (g3**2)
            rpa2_vl = (X0 / (1.0 + X0)) * vq * (1.0 / 9.0) * (g3_d + d_S2 + g4_s) + off_s
            return (rpa2_vl - rpa2_loc) / (q0**2)

        tot = 0.0
        for q, wq in zip(q_v, wq_v):
            d1 = eval_h(q, 1e-2)
            d2 = eval_h(q, 5e-3)
            tot += wq * (q**3) * float(np.sum(w_ua * ((4.0 * d2 - d1) / 3.0)))
        return (tot / (4.0 * np.pi**3)) * (k_s**2) / (0.5 * n_0)

    beta_0 = compute_beta_zero(72, 72)
    print(f"\n6C. Exact Ma-Brueckner limit lim_{{x->0+}} beta_{{Vl-RPA}}(x) = {beta_0:.8f} (B_c = {beta_0*C_MB_GRAD:.8f})")
    assert abs(beta_0 - 0.06672455) < 1e-6

    # 6D: Full universal wavevector function beta_{Vl-RPA}(x = q0 / k_s)
    def compute_beta_x(x, N_q=32, N_psi=36, N_a=28):
        q0 = x * k_s
        ag, wag = leggauss(N_a)
        alp = 0.25 * np.pi * (ag + 1.0)
        walp = 0.25 * np.pi * wag
        sin_a = np.sin(alp)[None, :]
        cos_a = np.cos(alp)[None, :]
        pg, wpg = leggauss(N_psi)
        psi = 0.25 * np.pi * (pg + 1.0)
        wpsi = 0.25 * np.pi * wpg
        u_mat = sin_a * np.tan(psi)[:, None]
        u2 = u_mat * u_mat
        Ru = R_lind(u_mat)
        w_ua = ((1.0 / np.cos(psi) ** 2)[:, None] * wpsi[:, None]) * ((sin_a**2) * walp[None, :])

        pts = sorted([0.0, q0, k_s])
        clean_pts = [0.0]
        for p in pts[1:]:
            if p - clean_pts[-1] > 1e-5 * k_s:
                clean_pts.append(p)
        q_list, wq_list = [], []
        for i in range(len(clean_pts) - 1):
            a, b = clean_pts[i], clean_pts[i + 1]
            g1, wg1 = leggauss(N_q)
            q_list.append(0.5 * (b - a) * g1 + 0.5 * (b + a))
            wq_list.append(0.5 * (b - a) * wg1)
        q_top = clean_pts[-1]
        g3_n, wg3_n = leggauss(N_q)
        phi_q = 0.25 * np.pi * (g3_n + 1.0)
        q_list.append(q_top + q_top * np.tan(phi_q))
        wq_list.append(q_top * 0.25 * np.pi * wg3_n / np.cos(phi_q) ** 2)
        q_v, wq_v = np.concatenate(q_list), np.concatenate(wq_list)

        total = 0.0
        for q, wq in zip(q_v, wq_v):
            q2 = q * q
            vq = 4.0 * np.pi / q2
            w = q * u_mat
            w2 = w * w
            X0 = (k_s**2 / q2) * Ru
            X1 = (1.0 / 3.0) * (k_s**2 / q2) / (1.0 + u2)
            X2 = -(2.0 / 9.0) * (k_s**2 / q2) / (1.0 + u2) ** 2
            rpa2_loc = -(X0 / (1.0 + X0)) * X2 - (X1**2) / (1.0 + X0) ** 2
            d_S2 = -inv_pi2 * (u2 - 1.0) / (1.0 + u2) ** 2
            g3_diag = inv_pi2 / (1.0 + u2)
            g4_sum = np.zeros_like(u_mat)
            off_sum = np.zeros_like(u_mat)
            qz = q * cos_a
            qx2 = q2 * (sin_a**2)
            vq_eff = 4.0 * np.pi / (q2 + k_s**2 * Ru)
            for sgn in (+1.0, -1.0):
                g = sgn * q0
                qpz = qz + g
                qp2 = qx2 + qpz**2
                qp = np.sqrt(np.maximum(qp2, 1e-30))
                gdq = g * qz
                gdqp = g * qpz
                qdqp = qx2 + qz * qpz
                Q0 = w2 + q2
                Q1 = w2 + qp2
                d0 = w2 + qx2
                sd0 = np.sqrt(d0)
                dth = np.arctan2(abs(g) * sd0, w2 + qdqp)
                th0 = np.arctan2(gdq, abs(g) * sd0)
                a = dth[:, :, None] * s_v[None, None, :]
                b = dth[:, :, None] * (1.0 - s_v[None, None, :])
                cth = np.cos(th0[:, :, None] + a)
                sd = np.sin(dth)[:, :, None]
                sm = dth[:, :, None] < 1e-7
                ua = np.where(sm, s_v[None, None, :], np.sin(a) / np.where(sm, 1.0, sd))
                ub = np.where(sm, 1.0 - s_v[None, None, :], np.sin(b) / np.where(sm, 1.0, sd))
                dos = np.where(dth < 1e-7, 1.0 + dth**2 / 6.0, dth / np.where(dth < 1e-7, 1.0, np.sin(dth)))
                sQ0, sQ1 = np.sqrt(Q0), np.sqrt(Q1)
                I210 = dos / (sQ0 * Q1 * sd0) * np.sum(ws_v[None, None, :] * ua * cth, axis=2)
                I311 = dos / (Q0 * Q1 * d0) * np.sum(ws_v[None, None, :] * ua * ub * cth**2, axis=2)
                I211 = dos / (Q0 * Q1) * np.sum(ws_v[None, None, :] * ua * ub, axis=2)
                I302 = dos / (Q0 * sQ0 * sQ1 * d0) * np.sum(ws_v[None, None, :] * ub**2 * cth**2, axis=2)
                I202 = dos / (Q0 * sQ0 * sQ1) * np.sum(ws_v[None, None, :] * ub**2, axis=2)
                I403 = dos / (Q0**2 * sQ1 * d0 * sd0) * np.sum(ws_v[None, None, :] * ub**3 * cth**3, axis=2)
                I303 = dos / (Q0**2 * sQ1 * sd0) * np.sum(ws_v[None, None, :] * ub**3 * cth, axis=2)
                I412 = dos / (Q0 * sQ0 * Q1 * d0 * sd0) * np.sum(ws_v[None, None, :] * ua * ub**2 * cth**3, axis=2)
                I312 = dos / (Q0 * sQ0 * Q1 * sd0) * np.sum(ws_v[None, None, :] * ua * ub**2 * cth, axis=2)
                J12 = 2.0 * w * I210
                J22 = 8.0 * w2 * I311 - 2.0 * I211
                J31 = 4.0 * w2 * I302 - I202
                J41 = 8.0 * w * w2 * I403 - 4.0 * w * I303
                J32 = 24.0 * w * w2 * I412 - 12.0 * w * I312
                g3 = inv_pi2 * (qp2 / Q1 - w * gdqp * J12)
                g4_sum += inv_pi2 * gdq * (2.0 * q2 * J31 + qdqp * J22 + 2.0 * gdq * (J31 - w * J41) + gdqp * (J22 - w * J32))
                vqp_eff = 4.0 * np.pi / (qp2 + k_s**2 * R_lind(w / qp))
                off_sum += -0.5 * (1.0 / 9.0) * vq_eff * vqp_eff * (g3**2)
            rpa2_vl = (X0 / (1.0 + X0)) * vq * (1.0 / 9.0) * (g3_diag + d_S2 + g4_sum) + off_sum
            total += wq * (q**3) * float(np.sum(w_ua * (rpa2_vl - rpa2_loc)))
        F_univ = (total / (4.0 * np.pi**3)) / n_0
        return F_univ / (0.5 * x**2), F_univ

    # Coarse vs fine quadrature check at x = 1.0
    b_c, _ = compute_beta_x(1.0, 24, 28, 22)
    b_f, _ = compute_beta_x(1.0, 36, 40, 32)
    q_err = abs(b_c - b_f) / abs(b_f)
    print(f"\n6D. Universal wavevector kernel beta_{{Vl-RPA}}(x = q0 / k_s) (x=1.0 quad rel_diff={q_err:.2e}):")
    assert q_err < 1e-4
    print(f"{'x=q0/k_s':>9} {'beta_Vl-RPA':>14} {'B_c(x)':>13} {'F_univ(x)':>13}")
    b_vals = {}
    for x_v in [0.002, 0.01, 0.05, 0.25, 0.5, 1.0, 2.0, 4.0, 5.7, 6.0, 8.0, 16.0]:
        bv, fv = compute_beta_x(x_v, 30, 34, 26)
        b_vals[x_v] = (bv, fv)
        print(f"{x_v:9.3f} {bv:+14.8f} {bv*C_MB_GRAD:+13.8f} {fv:+13.8f}")
    # Locate exact sign-reversal root x_0 and verify closed-form short-wavelength asymptote lim_{x->inf} F_univ(x)/x
    x_zero = brentq(lambda xv: compute_beta_x(xv, 30, 34, 26)[0], 5.65, 5.75, xtol=1e-6)
    asymp_vals = []
    for N_a, N_p in [(48, 48), (96, 96)]:
        ag_a, wag_a = leggauss(N_a)
        alp_a = 0.25 * np.pi * (ag_a + 1.0)
        walp_a = 0.25 * np.pi * wag_a
        pg_a, wpg_a = leggauss(N_p)
        psi_a = 0.25 * np.pi * (pg_a + 1.0)
        wpsi_a = 0.25 * np.pi * wpg_a
        sa, ca = np.sin(alp_a)[None, :], np.cos(alp_a)[None, :]
        sp, cp = np.sin(psi_a)[:, None], np.cos(psi_a)[:, None]
        Ru_a = R_lind(sa * (sp / cp))
        integ_a = (np.sqrt(Ru_a) - 1.0) * (ca**2 / sa) * (sp**2) * (2.0 * sp**2 - 3.0 * cp**2) * cp
        asymp_vals.append((1.0 / (3.0 * np.pi)) * float(np.sum(integ_a * wpsi_a[:, None] * walp_a[None, :])))
    _, f_64 = compute_beta_x(64.0, 32, 36, 28)
    print(f"Sign-reversal root x_0 = {x_zero:.6f}; F_univ(64)/64 = {f_64/64.0:+.8f}")
    print(f"Closed-form lim_{{x->inf}} F_univ(x)/x = {asymp_vals[1]:+.8f} (48x48 vs 96x96 diff = {abs(asymp_vals[1]-asymp_vals[0]):.2e})")
    assert abs(b_vals[0.002][0] - 0.06630) < 1e-4
    assert 0.0156 < b_vals[1.0][0] < 0.0157
    assert 5.702 < x_zero < 5.704
    assert b_vals[5.7][0] > 0.0 and b_vals[6.0][0] < 0.0  # sign reversal at x_0 = 5.702786
    assert b_vals[16.0][1] < -0.10 and f_64 / 64.0 < -0.014
    assert abs(asymp_vals[1] - (-0.01875234)) < 1e-6 and abs(asymp_vals[1] - asymp_vals[0]) < 1e-7
    print(f"Module 6 elapsed: {time.time() - t0:.2f} s\n")




# =============================================================================
# MODULE 7: TRUE 3D TWO-CENTER DIATOMIC MOLECULES (PROLATE SPHEROIDAL + TF-KS)
# =============================================================================
def _gll_nodes(p):
    if p == 1:
        return np.array([-1.0, 1.0])
    k = np.arange(1, p - 1, dtype=float)
    beta = np.sqrt(k * (k + 2.0) / ((2.0 * k + 1.0) * (2.0 * k + 3.0)))
    J = np.diag(beta, 1) + np.diag(beta, -1)
    return np.concatenate(([-1.0], np.linalg.eigvalsh(J), [1.0]))


def _lagrange_eval_and_deriv(nodes, x_eval):
    n = len(nodes)
    diff_n = nodes[:, None] - nodes[None, :]
    np.fill_diagonal(diff_n, 1.0)
    w_bary = 1.0 / np.prod(diff_n, axis=1)
    m = len(x_eval)
    B = np.zeros((m, n))
    dB = np.zeros((m, n))
    for i, x in enumerate(x_eval):
        dx = x - nodes
        hit = np.where(np.abs(dx) < 1e-14)[0]
        if len(hit) > 0:
            j = hit[0]
            B[i, j] = 1.0
            for a in range(n):
                if a != j:
                    dB[i, a] = (w_bary[a] / w_bary[j]) / (nodes[j] - nodes[a])
            dB[i, j] = -np.sum(dB[i, :])
        else:
            inv_dx = 1.0 / dx
            t = w_bary * inv_dx
            S = np.sum(t)
            B[i, :] = t / S
            S_p = -np.sum(t * inv_dx)
            dB[i, :] = (-t * inv_dx * S - t * S_p) / (S * S)
    return B, dB


def _assoc_legendre_beta(m, n_basis):
    ls = np.arange(m, m + n_basis - 1, dtype=float)
    return np.sqrt((ls + 1.0 - m) * (ls + 1.0 + m) / ((2.0 * ls + 1.0) * (2.0 * ls + 3.0)))


def _eval_assoc_legendre_and_deriv(m, n_basis, eta):
    eta = np.asarray(eta, dtype=float)
    N = len(eta)
    P = np.zeros((N, n_basis))
    dP = np.zeros((N, n_basis))
    log_c0 = 0.5 * gammaln(2 * m + 2) - 0.5 * np.log(2.0) - m * np.log(2.0) - gammaln(m + 1)
    s = np.maximum(1.0 - eta * eta, 1e-300)
    P[:, 0] = np.exp(log_c0 + 0.5 * m * np.log(s))
    betas = _assoc_legendre_beta(m, n_basis)
    if n_basis > 1:
        P[:, 1] = eta * P[:, 0] / betas[0]
    for k in range(1, n_basis - 1):
        P[:, k + 1] = (eta * P[:, k] - betas[k - 1] * P[:, k - 1]) / betas[k]
    dP[:, 0] = -m * eta * P[:, 0] / s
    for k in range(1, n_basis):
        l = m + k
        dP[:, k] = (-l * eta * P[:, k] + (2.0 * l + 1.0) * betas[k - 1] * P[:, k - 1]) / s
    return P, dP


def _kappa_Q_robin(M, L_max, xi_max):
    n_L = L_max - M + 1
    l_start = L_max + 80
    r = 0.0
    ratios = np.zeros(n_L)
    for l in range(l_start, M, -1):
        r = (l + M) / ((2.0 * l + 1.0) * xi_max - (l - M + 1.0) * r)
        if l - 1 <= L_max:
            ratios[l - 1 - M] = r
    ls = np.arange(M, L_max + 1, dtype=float)
    return (ls + 1.0) * xi_max - (ls - M + 1.0) * ratios


def _solve_tf_universal():
    lam = (np.sqrt(73.0) - 7.0) / 2.0
    b2 = 9.0 / (36.0 - 28.0 * lam)
    t_max = 1000.0
    x0 = t_max**2
    u = 100.0 * (x0 ** (-lam))
    phi0 = (144.0 / x0**3) * (1.0 - u + b2 * u**2)
    dphi0 = (144.0 / x0**4) * (-3.0 + (3.0 + lam) * u - (3.0 + 2.0 * lam) * b2 * u**2)
    sol = solve_ivp(
        lambda t, Y: [t * Y[1], 4.0 * (max(Y[0], 0.0) ** 1.5)],
        [t_max, 0.0], [phi0, 2.0 * dphi0],
        method="DOP853", rtol=1e-13, atol=1e-15, dense_output=True,
    )
    c = sol.y[0, -1] ** (-1.0 / 3.0)
    b_tf = 0.5 * (3.0 * np.pi / 4.0) ** (2.0 / 3.0)

    def phi_true(x_arr):
        x_arr = np.asarray(x_arr, dtype=float)
        shape = x_arr.shape
        xf = x_arr.ravel()
        t_raw = np.sqrt(c * xf)
        out = np.empty_like(xf)
        m = t_raw <= t_max
        out[m] = (c**3) * np.maximum(sol.sol(t_raw[m])[0], 0.0)
        out[~m] = 144.0 / (xf[~m] ** 3)
        return out.reshape(shape)

    return b_tf, phi_true


class StretchedProlateRadial:
    """Global C^infinity stretched GLL spectral radial basis on mu in [0, mu_max]."""
    def __init__(self, mu_max, p_order=42, gamma=2.0, n_quad=None):
        self.mu_max = float(mu_max)
        self.xi_max = float(np.cosh(mu_max))
        self.p_order = int(p_order)
        self.gamma = float(gamma)
        self.n_dof_full = p_order + 1
        self.n_q = int(n_quad if n_quad is not None else max(p_order + 16, int(1.5 * p_order)))

        self.ref_nodes = _gll_nodes(p_order)
        ug, wg = leggauss(self.n_q)
        u_q = 0.5 * (ug + 1.0)
        wu_q = 0.5 * wg
        if abs(gamma) < 1e-10:
            self.mu_q = mu_max * u_q
            dmu_du = np.full_like(u_q, mu_max)
        else:
            egm1 = np.expm1(gamma)
            self.mu_q = mu_max * np.expm1(gamma * u_q) / egm1
            dmu_du = mu_max * gamma * np.exp(gamma * u_q) / egm1

        self.w_q = wu_q * dmu_du
        self.xi_q = np.cosh(self.mu_q)
        self.sinh_q = np.sinh(self.mu_q)

        B_ref, dB_dref = _lagrange_eval_and_deriv(self.ref_nodes, ug)
        self.B_full = B_ref
        self.dB_full = dB_dref * (2.0 / dmu_du[:, None])

        w_sh = self.w_q * self.sinh_q
        self.S_full = (self.B_full.T * w_sh[None, :]) @ self.B_full
        self.X_full = (self.B_full.T * (w_sh * self.xi_q)[None, :]) @ self.B_full
        self.K0_full = (self.dB_full.T * w_sh[None, :]) @ self.dB_full
        w_inv_sh = self.w_q / self.sinh_q
        B_no0 = self.B_full[:, 1:]
        self.C_no0 = (B_no0.T * w_inv_sh[None, :]) @ B_no0
        self._dvr_cache = {}

    def eval_basis_at_mu(self, mu_pts):
        mu_pts = np.asarray(mu_pts, dtype=float)
        if abs(self.gamma) < 1e-10:
            u = mu_pts / self.mu_max
        else:
            u = np.log1p((mu_pts / self.mu_max) * np.expm1(self.gamma)) / self.gamma
        B, _ = _lagrange_eval_and_deriv(self.ref_nodes, 2.0 * u - 1.0)
        return B

    def build_schrodinger_dvr(self, m):
        if m in self._dvr_cache:
            return self._dvr_cache[m]
        i0 = 0 if m == 0 else 1
        i1 = self.n_dof_full - 1
        S = self.S_full[i0:i1, i0:i1]
        X = self.X_full[i0:i1, i0:i1]
        K = 0.5 * (self.K0_full[i0:i1, i0:i1] if m == 0 else (self.K0_full[i0:i1, i0:i1] + (m * m) * self.C_no0[: i1 - 1, : i1 - 1]))
        ev_s, U_s = eigh(S)
        S_inv_sqrt = (U_s * (1.0 / np.sqrt(ev_s))[None, :]) @ U_s.T
        xi_dvr, V_x = eigh(S_inv_sqrt @ X @ S_inv_sqrt)
        C = S_inv_sqrt @ V_x
        T_mu = 0.5 * (C.T @ K @ C + (C.T @ K @ C).T)
        E_q = self.B_full[:, i0:i1] @ C
        dE_q = self.dB_full[:, i0:i1] @ C
        mu_dvr = np.arccosh(np.maximum(xi_dvr, 1.0))
        res = (xi_dvr, mu_dvr, T_mu, C, i0, i1, E_q, dE_q)
        self._dvr_cache[m] = res
        return res

    def build_poisson_inverses(self, M, L_max):
        i0 = 0 if M == 0 else 1
        S = self.S_full[i0:, i0:]
        K_base = self.K0_full[i0:, i0:] if M == 0 else (self.K0_full[i0:, i0:] + (M * M) * self.C_no0)
        n_sub = S.shape[0]
        kappas = _kappa_Q_robin(M, L_max, self.xi_max)
        n_L = L_max - M + 1
        A_inv = np.empty((n_L, n_sub, n_sub))
        eye = np.eye(n_sub)
        for idx in range(n_L):
            l = M + idx
            A = K_base + (l * (l + 1.0)) * S
            A[-1, -1] += kappas[idx]
            cf = cho_factor(A, lower=True)
            A_inv[idx] = cho_solve(cf, eye)
        return self.B_full[:, i0:], A_inv


def _build_eta_dvr(m, n_eta, eta_quad):
    betas = _assoc_legendre_beta(m, n_eta)
    Y = np.diag(betas, 1) + np.diag(betas, -1)
    eta_dvr, U = eigh(Y)
    U *= np.where(U[0:1, :] < 0.0, -1.0, 1.0)
    ls = np.arange(m, m + n_eta, dtype=float)
    T_eta = 0.5 * (U.T * (ls * (ls + 1.0))[None, :]) @ U
    P_q, dP_q = _eval_assoc_legendre_and_deriv(m, n_eta, eta_quad)
    return eta_dvr, T_eta, U, P_q @ U, dP_q @ U


def _solve_and_fill_diatomic(rad, a, V_eval_fn, m_max, n_eta, eta_q, E_max, N_target, homonuclear=False):
    """
    Solve 2D prolate-spheroidal Schrodinger equation, fill lowest N_target states (exact T=0
    equal-weight degenerate ensemble), and materialize quadrature arrays ONLY for occupied states!
    """
    raw_states = []
    ch_meta = {}
    for m in range(m_max + 1):
        xi_dvr, mu_dvr, T_mu, C_mu, i0, i1, E_mu_q, dE_mu_q = rad.build_schrodinger_dvr(m)
        eta_dvr, T_eta, U_eta, E_eta_q, dE_eta_q = _build_eta_dvr(m, n_eta, eta_q)
        n_mu = len(xi_dvr)
        Xi, Eta = np.meshgrid(xi_dvr, eta_dvr, indexing="ij")
        D = a * np.sqrt(Xi * Xi - Eta * Eta)
        inv_D = 1.0 / D
        V_mat = V_eval_fn(m, xi_dvr, mu_dvr, eta_dvr)

        if homonuclear and (n_eta % 2 == 0):
            half = n_eta // 2
            ev_list, vec_list = [], []
            idx_h = np.arange(half)
            for sign in (+1.0, -1.0):
                R = np.zeros((n_eta, half))
                R[idx_h, idx_h] = 1.0 / np.sqrt(2.0)
                R[n_eta - 1 - idx_h, idx_h] = sign / np.sqrt(2.0)
                T_eh = R.T @ T_eta @ R
                N2 = n_mu * half
                H = np.zeros((N2, N2))
                H4 = H.reshape(n_mu, half, n_mu, half)
                for j in range(half):
                    H4[:, j, :, j] += T_mu
                for i in range(n_mu):
                    H4[i, :, i, :] += T_eh
                inv_f = inv_D[:, :half].ravel()
                H *= inv_f[:, None]
                H *= inv_f[None, :]
                H[np.arange(N2), np.arange(N2)] += V_mat[:, :half].ravel()
                ev_p, vec_p = eigh(H, subset_by_value=(-np.inf, E_max), driver="evr")
                if len(ev_p) > 0:
                    v_full = np.einsum("ijk,lj->ilk", vec_p.reshape(n_mu, half, -1), R)
                    ev_list.append(ev_p)
                    vec_list.append(v_full.reshape(n_mu * n_eta, -1))
            if not ev_list:
                if m > 0:
                    break
                continue
            ev_b = np.concatenate(ev_list)
            vec_b = np.concatenate(vec_list, axis=1)
        else:
            N2 = n_mu * n_eta
            H = np.zeros((N2, N2))
            H4 = H.reshape(n_mu, n_eta, n_mu, n_eta)
            for j in range(n_eta):
                H4[:, j, :, j] += T_mu
            for i in range(n_mu):
                H4[i, :, i, :] += T_eta
            inv_f = inv_D.ravel()
            H *= inv_f[:, None]
            H *= inv_f[None, :]
            H[np.arange(N2), np.arange(N2)] += V_mat.ravel()
            ev_b, vec_b = eigh(H, subset_by_value=(-np.inf, E_max), driver="evr")
            if len(ev_b) == 0:
                if m > 0:
                    break
                continue

        ch_meta[m] = (n_mu, n_eta, 1.0 / (np.sqrt(a) * D), C_mu, i0, i1, U_eta, E_mu_q, dE_mu_q, E_eta_q, dE_eta_q)
        for k in range(len(ev_b)):
            raw_states.append((float(ev_b[k]), m, k, vec_b[:, k]))

    raw_states.sort(key=lambda s: s[0])
    occ = []
    N_rem = float(N_target)
    for E, m, k, v_col in raw_states:
        cap = 2.0 if m == 0 else 4.0
        w_occ = cap if N_rem >= cap - 1e-12 else N_rem
        n_mu, n_et, scale, C_mu, i0, i1, U_eta, E_mu_q, dE_mu_q, E_eta_q, dE_eta_q = ch_meta[m]
        psi_dvr = v_col.reshape(n_mu, n_et) * scale
        coeff = np.zeros((rad.n_dof_full, n_et))
        coeff[i0:i1, :] = C_mu @ psi_dvr @ U_eta.T
        Phi_q = E_mu_q @ psi_dvr @ E_eta_q.T
        dPhi_mu_q = dE_mu_q @ psi_dvr @ E_eta_q.T
        dPhi_eta_q = E_mu_q @ psi_dvr @ dE_eta_q.T
        occ.append((E, m, k, Phi_q, dPhi_mu_q, dPhi_eta_q, coeff, w_occ))
        N_rem -= w_occ
        if N_rem < 1e-12:
            break
    return occ, N_rem, raw_states


def _eval_density_fast(rad, occ_states, mu_pts, eta_pts):
    B_mu = rad.eval_basis_at_mu(mu_pts)
    by_m = {}
    for st in occ_states:
        by_m.setdefault(st[1], []).append((st[6], st[7]))
    n_out = np.zeros((len(mu_pts), len(eta_pts)))
    for m, clist in by_m.items():
        coeffs = np.asarray([c for c, _ in clist])
        ws = np.asarray([w for _, w in clist]) / (2.0 * np.pi)
        P_m, _ = _eval_assoc_legendre_and_deriv(m, coeffs.shape[2], eta_pts)
        tmp = np.tensordot(coeffs, P_m, axes=([2], [1]))
        Phi = np.tensordot(tmp, B_mu, axes=([1], [1])).transpose(0, 2, 1)
        n_out += np.tensordot(ws, Phi * Phi, axes=([0], [0]))
    return n_out


def _compute_diatomic_ex(rad, a, eta_q, w_eta_q, occ_states, V_q=None, L_max=32):
    xi2 = rad.xi_q[:, None]
    sh2 = rad.sinh_q[:, None]
    et2 = eta_q[None, :]
    s_et2 = np.maximum(1.0 - et2 * et2, 1e-300)
    met2 = (a * a) * (xi2 * xi2 - et2 * et2)
    dV = 2.0 * np.pi * (a**3) * (xi2 * xi2 - et2 * et2) * (rad.w_q * rad.sinh_q)[:, None] * w_eta_q[None, :]

    n_q = np.zeros_like(met2)
    dn_mu = np.zeros_like(met2)
    dn_et = np.zeros_like(met2)
    tau_q = np.zeros_like(met2)
    lap_n = np.zeros_like(met2) if V_q is not None else None
    by_m = {}
    N_elec = 0.0

    for E, m, k, Phi, dPhi_mu, dPhi_eta, coeff, w_occ in occ_states:
        cap = 2.0 if m == 0 else 4.0
        by_m.setdefault(m, []).append((Phi, w_occ / cap))
        N_elec += w_occ
        fac = w_occ / (2.0 * np.pi)
        n_q += fac * (Phi * Phi)
        dn_mu += fac * (2.0 * Phi * dPhi_mu)
        dn_et += fac * (2.0 * Phi * dPhi_eta)
        grad2 = (dPhi_mu**2 + s_et2 * (dPhi_eta**2)) / met2
        if m > 0:
            grad2 = grad2 + (m * m) * (Phi**2) / ((a * a) * (sh2 * sh2) * s_et2)
        tau_q += 0.5 * fac * grad2
        if V_q is not None:
            lap_n += fac * (2.0 * grad2 + 4.0 * (V_q - E) * (Phi * Phi))

    N_chk = float(np.sum(dV * n_q))
    Ex_lda = -A_X * float(np.sum(dV * (n_q ** (4.0 / 3.0))))
    grad_n2 = (dn_mu**2 + s_et2 * (dn_et**2)) / met2
    mask = n_q > 1e-110
    c_k = 4.0 * (3.0 * np.pi**2) ** (2.0 / 3.0)
    s2 = np.zeros_like(n_q)
    s2[mask] = grad_n2[mask] / (c_k * (n_q[mask] ** (8.0 / 3.0)))
    G_s2 = A_X * float(np.sum(dV * (n_q ** (4.0 / 3.0)) * s2))

    G_q, G_am1 = None, None
    if V_q is not None:
        ql = np.zeros_like(n_q)
        ql[mask] = lap_n[mask] / (c_k * (n_q[mask] ** (5.0 / 3.0)))
        G_q = A_X * float(np.sum(dV * (n_q ** (4.0 / 3.0)) * ql))
        tau_W = np.zeros_like(n_q)
        tau_W[mask] = grad_n2[mask] / (8.0 * n_q[mask])
        tau_u = C_TF_KIN * (n_q ** (5.0 / 3.0))
        am1 = np.zeros_like(n_q)
        am1[mask] = (tau_q[mask] - tau_W[mask] - tau_u[mask]) / tau_u[mask]
        G_am1 = A_X * float(np.sum(dV * (n_q ** (4.0 / 3.0)) * am1))

    ms = sorted(by_m.keys())
    M_needed = set()
    for m1 in ms:
        for m2 in ms:
            if m2 <= m1:
                M_needed.add(m1 - m2)
                if m1 > 0 and m2 > 0:
                    M_needed.add(m1 + m2)

    w_mu_sh = rad.w_q * rad.sinh_q
    poisson_cache = {}
    for M in sorted(M_needed):
        L_use = max(L_max, M + 14)
        P_M, _ = _eval_assoc_legendre_and_deriv(M, L_use - M + 1, eta_q)
        B_sub, A_inv = rad.build_poisson_inverses(M, L_use)
        poisson_cache[M] = (P_M * w_eta_q[:, None], B_sub * w_mu_sh[:, None], A_inv)

    def eval_batch_K(F_met, M):
        P_M_w, B_sub_w, A_inv = poisson_cache[M]
        sig = np.tensordot(F_met, P_M_w, axes=([2], [0]))
        b = np.tensordot(sig, B_sub_w, axes=([1], [0]))
        b_t = np.ascontiguousarray(b.transpose(1, 0, 2))
        Ab = np.matmul(b_t, A_inv)
        return 2.0 * a * np.sum(b_t * Ab, axis=(0, 2))

    Ex = 0.0
    for m1 in ms:
        list1 = by_m[m1]
        for m2 in ms:
            if m2 > m1:
                continue
            list2 = by_m[m2]
            pairs, m_diff, m_sum = [], [], []
            for i1, (Phi1, f1) in enumerate(list1):
                j_max = i1 + 1 if m1 == m2 else len(list2)
                for i2 in range(j_max):
                    Phi2, f2 = list2[i2]
                    pairs.append(Phi1 * Phi2)
                    ff = f1 * f2
                    same = (m1 == m2) and (i1 == i2)
                    if m1 == 0 and m2 == 0:
                        m_diff.append((1.0 if same else 2.0) * ff)
                        m_sum.append(0.0)
                    elif m2 == 0:
                        m_diff.append(4.0 * ff)
                        m_sum.append(0.0)
                    else:
                        fac = 2.0 if same else 4.0
                        m_diff.append(fac * ff)
                        m_sum.append(fac * ff)
            for start in range(0, len(pairs), 512):
                end = min(start + 512, len(pairs))
                F_met = np.asarray(pairs[start:end]) * met2[None, :, :]
                Ex -= float(np.dot(m_diff[start:end], eval_batch_K(F_met, m1 - m2)))
                if m1 > 0 and m2 > 0:
                    Ex -= float(np.dot(m_sum[start:end], eval_batch_K(F_met, m1 + m2)))

    return dict(N_elec=N_elec, N_chk=N_chk, Ex=Ex, Ex_lda=Ex_lda, dEx=Ex - Ex_lda, G_s2=G_s2, G_q=G_q, G_am1=G_am1)


# =============================================================================
# MODULE 7: TRUE 3D TWO-CENTER COULOMBIC DIATOMIC MOLECULES
# =============================================================================
def run_module_7():
    print("=" * 84)
    print("MODULE 7: TRUE 3D TWO-CENTER DIATOMIC MOLECULES (PROLATE SPHEROIDAL + TF-KS)")
    print("=" * 84)
    t0 = time.time()

    # 7A: Unit validations
    Q0_10 = 0.5 * np.log(11.0 / 9.0)
    err_kap = abs(_kappa_Q_robin(0, 10, 10.0)[0] - 1.0 / Q0_10)
    assert err_kap < 1e-14

    a1 = 1.0
    rad_u = StretchedProlateRadial(mu_max=4.6, p_order=40, gamma=0.0)
    eq_u, weq_u = leggauss(56)
    _, _, raw_h2p = _solve_and_fill_diatomic(
        rad_u, a1, lambda m, xi, mu, eta: -(2.0 * xi[:, None]) / (a1 * (xi[:, None] ** 2 - eta[None, :] ** 2)),
        m_max=1, n_eta=24, eta_q=eq_u, E_max=-0.3, N_target=2, homonuclear=False,
    )
    m0 = [s[0] for s in raw_h2p if s[1] == 0]
    m1 = [s[0] for s in raw_h2p if s[1] == 1]
    err_1sg = abs(m0[0] + 1.1026342144949)
    err_1su = abs(m0[1] + 0.6675343922024)
    err_1pu = abs(m1[0] + 0.4287718198957)
    assert err_1sg < 1e-9 and err_1su < 1e-9 and err_1pu < 1e-9

    r1_u = a1 * (rad_u.xi_q[:, None] + eq_u[None, :])
    r2_u = a1 * (rad_u.xi_q[:, None] - eq_u[None, :])
    Phi_1sA = np.sqrt(2.0) * np.exp(-r1_u)
    Phi_1sB = np.sqrt(2.0) * np.exp(-r2_u)
    L_u = 28
    P0_u, _ = _eval_assoc_legendre_and_deriv(0, L_u + 1, eq_u)
    B0_u, Ainv0_u = rad_u.build_poisson_inverses(0, L_u)
    B0_w = B0_u * (rad_u.w_q * rad_u.sinh_q)[:, None]
    met_u = (a1 * a1) * (rad_u.xi_q[:, None] ** 2 - eq_u[None, :] ** 2)
    sigA = (met_u * Phi_1sA**2) @ (P0_u * weq_u[:, None])
    sigB = (met_u * Phi_1sB**2) @ (P0_u * weq_u[:, None])
    bA = (B0_w.T @ sigA).T
    bB = (B0_w.T @ sigB).T
    J_AA = 2.0 * a1 * float(np.sum(bA * np.einsum("lab,lb->la", Ainv0_u, bA)))
    J_AB = 2.0 * a1 * float(np.sum(bA * np.einsum("lab,lb->la", Ainv0_u, bB)))
    J_AB_ex = 0.5 - np.exp(-4.0) * (0.5 + 11.0 / 8.0 + 1.5 + 4.0 / 6.0)
    err_JAA, err_JAB = abs(J_AA - 0.625), abs(J_AB - J_AB_ex)
    u_H1s = 4.0 * np.pi * np.einsum("lab,lb->la", Ainv0_u, bA / (2.0 * np.pi))
    VH_1s = (rad_u.B_full @ u_H1s.T) @ P0_u.T
    err_VH = float(np.max(np.abs(VH_1s - (1.0 / r1_u - (1.0 + 1.0 / r1_u) * np.exp(-2.0 * r1_u)))))
    assert err_JAA < 1e-10 and err_JAB < 1e-10 and err_VH < 1e-9

    rad_h = StretchedProlateRadial(mu_max=5.4, p_order=40, gamma=1.8)
    occ_M2, rem_m2, _ = _solve_and_fill_diatomic(
        rad_h, a1, lambda m, xi, mu, eta: -1.0 / (a1 * (xi[:, None] + eta[None, :])),
        m_max=1, n_eta=28, eta_q=eq_u, E_max=-0.08, N_target=10, homonuclear=False,
    )
    assert rem_m2 < 1e-9
    obs_M2 = _compute_diatomic_ex(rad_h, a1, eq_u, weq_u, occ_M2, V_q=None, L_max=28)
    err_M2 = abs(obs_M2["Ex"] - (-1.74788165866468))
    print(
        f"7A. Unit validations: kappa err={err_kap:.1e}, H2+ (1sg/1su/1pu) err=({err_1sg:.1e},{err_1su:.1e},{err_1pu:.1e}),\n"
        f"    J(1sA,1sA) err={err_JAA:.1e}, J(1sA,1sB) err={err_JAB:.1e}, Hartree 1s err={err_VH:.1e}, off-center Bohr M=2 E_X err={err_M2:.1e}"
    )
    assert err_M2 < 1e-8

    # 7B: Bare two-center Coulomb diatomic molecules (homonuclear Z1=Z2=1 and heteronuclear Z1=2, Z2=1, R_tilde=2.0)
    R_tilde = 2.0
    print("\n7B. Bare two-center Coulomb diatomic molecules (R_tilde=2.0): IBP, Gauss-law G_s2 & Delta E_X^{TF-KS}[n]:")
    for Z1, Z2, zetas in [(1, 1, [10, 20, 40, 80, 150, 250]), (2, 1, [8, 16, 32, 64, 100])]:
        Z_tot = Z1 + Z2
        homo = (Z1 == Z2)
        tag = f"Homonuclear ({Z1},{Z2})" if homo else f"Heteronuclear ({Z1},{Z2})"
        print(f"  -- {tag} --")
        print(f"  {'zeta':>5} {'N':>5} {'dE_X/(Zt*z)':>12} {'G_s2/(Zt*z)':>12} {'Gq/Gs':>10} {'Ga/Gs':>9} {'TFKS/ex':>10}")
        rows = []
        for zeta in zetas:
            N_e = zeta * Z_tot
            a = 0.5 * R_tilde * (zeta ** (-1.0 / 3.0))
            q1, q2 = zeta * Z1, zeta * Z2
            p_ord = 38 if (not homo) else (40 if N_e <= 200 else 44)
            n_eta = 28 if (not homo) else (30 if N_e <= 200 else 34)
            n_eq = max(46, n_eta + 16)
            L_ex = 28 if N_e <= 250 else 32
            r_max_t = 2.7 * (Z_tot ** (-1.0 / 3.0)) + 0.5 * R_tilde + 12.0 * (zeta ** (-1.0 / 3.0)) + 4.0
            mu_max = float(np.arccosh(max(2.0 * r_max_t / R_tilde, 10.0)))
            rad = StretchedProlateRadial(mu_max=mu_max, p_order=p_ord, gamma=2.0)
            eta_q, w_eta_q = leggauss(n_eq)
            # Tight E_cut (~2x above E_HOMO) avoids solving thousands of empty Rydberg states!
            E_cut = -0.22 * (Z_tot ** (4.0 / 3.0)) * (zeta ** (4.0 / 3.0))
            m_max = int(np.ceil((1.8 * N_e) ** (1.0 / 3.0))) + 3

            V_c = lambda m, xi, mu, eta: -((q1 + q2) * xi[:, None] - (q1 - q2) * eta[None, :]) / (a * (xi[:, None] ** 2 - eta[None, :] ** 2))
            occ, rem, raw_s = _solve_and_fill_diatomic(rad, a, V_c, m_max, n_eta, eta_q, E_cut, N_e, homonuclear=homo)
            if rem > 1e-9:
                occ, rem, raw_s = _solve_and_fill_diatomic(rad, a, V_c, m_max, n_eta, eta_q, 0.25 * E_cut, N_e, homonuclear=homo)
            assert rem < 1e-9 and len(raw_s) > len(occ)
            Xi_q, Eta_q = np.meshgrid(rad.xi_q, eta_q, indexing="ij")
            V_q = -((q1 + q2) * Xi_q - (q1 - q2) * Eta_q) / (a * (Xi_q * Xi_q - Eta_q * Eta_q))
            obs = _compute_diatomic_ex(rad, a, eta_q, w_eta_q, occ, V_q=V_q, L_max=L_ex)

            def V_tf(m, xi, mu, eta):
                nd = _eval_density_fast(rad, occ, mu, eta)
                return -0.5 * ((3.0 * np.pi**2 * np.maximum(nd, 0.0)) ** (2.0 / 3.0))

            occ_tf, rem_tf, _ = _solve_and_fill_diatomic(rad, a, V_tf, m_max, n_eta, eta_q, -1e-5, N_e, homonuclear=homo)
            if rem_tf > 1e-9:
                occ_tf, rem_tf, _ = _solve_and_fill_diatomic(rad, a, V_tf, m_max, n_eta, eta_q, 0.2 * abs(occ[-1][0]), N_e, homonuclear=homo)
            assert rem_tf < 1e-9
            obs_tf = _compute_diatomic_ex(rad, a, eta_q, w_eta_q, occ_tf, V_q=None, L_max=L_ex)
            rat = obs_tf["dEx"] / obs["dEx"]
            den = Z_tot * zeta
            ibp = obs["G_q"] / obs["G_s2"]
            ga = obs["G_am1"] / obs["G_s2"]
            print(f"  {zeta:5d} {N_e:5d} {obs['dEx']/den:12.6f} {obs['G_s2']/den:12.6f} {ibp:10.7f} {ga:9.5f} {rat:10.6f}")
            assert abs(obs["N_chk"] - N_e) < 1e-6 and abs(ibp - 1.0 / 3.0) < 2e-5
            rows.append((zeta, obs["dEx"] / den, obs["G_s2"] / den, rat))

        arr = np.array(rows)
        sub = arr[-4:]
        X = np.column_stack([np.log(sub[:, 0]), np.ones_like(sub[:, 0])])
        s_dE = float(np.linalg.lstsq(X, sub[:, 1], rcond=None)[0][0])
        s_Gs = float(np.linalg.lstsq(X, sub[:, 2], rcond=None)[0][0])
        print(f"    ln(zeta) slope (last 4): dE_X/(Zt*z)={s_dE:+.6f}, G_s2/(Zt*z)={s_Gs:+.6f} (Gauss-law 1/pi^2={1/np.pi**2:+.6f}), mu_eff={-s_dE/s_Gs:.5f}")
        assert abs(s_Gs - 1.0 / np.pi**2) < 0.015 and (-s_dE / s_Gs) > 0.21 and 0.99 < arr[-1, 3] < 1.06

    # Spectral convergence check at homonuclear zeta=80 (N=160)
    a_c = 0.5 * R_tilde * (80.0 ** (-1.0 / 3.0))
    conv_vals = []
    for p_c, ne_c, L_c in [(40, 30, 28), (50, 40, 44)]:
        rad_c = StretchedProlateRadial(mu_max=4.2, p_order=p_c, gamma=2.0)
        eq_c, weq_c = leggauss(max(ne_c + 20, L_c + 16))
        Vc = lambda m, xi, mu, eta: -(160.0 * xi[:, None]) / (a_c * (xi[:, None] ** 2 - eta[None, :] ** 2))
        oc_c, rem_c, _ = _solve_and_fill_diatomic(rad_c, a_c, Vc, 10, ne_c, eq_c, -180.0, 160, homonuclear=True)
        assert rem_c < 1e-9
        ob_c = _compute_diatomic_ex(rad_c, a_c, eq_c, weq_c, oc_c, V_q=None, L_max=L_c)
        conv_vals.append(ob_c["dEx"] / 160.0)
    rel_c = abs(conv_vals[1] - conv_vals[0]) / abs(conv_vals[1])
    print(f"  Spectral convergence check (homo zeta=80, N=160): coarse={conv_vals[0]:.7f}, fine={conv_vals[1]:.7f}, rel_diff={rel_c:.2e}")
    assert rel_c < 2e-4

    # 7C: Neutral TF-screened diatomic molecules (multicenter nuclear-overlap additivity + TF-KS)
    b_tf, phi_tf = _solve_tf_universal()
    print("\n7C. Neutral TF-screened diatomic molecules (R_tilde=2.0): multicenter additivity & TF-KS:")
    for Z1, Z2, zetas in [(1, 1, [18, 36, 72, 140, 260]), (2, 1, [12, 24, 48, 96])]:
        Z_tot = Z1 + Z2
        homo = (Z1 == Z2)
        tag = f"Homonuclear ({Z1},{Z2})" if homo else f"Heteronuclear ({Z1},{Z2})"
        print(f"  -- {tag} --")
        print(f"  {'zeta':>5} {'N':>5} {'dE_X/(Zt*z)':>12} {'G_s2/(Zt*z)':>12} {'Gq/Gs':>10} {'TFKS/ex':>10}")
        rows = []
        for zeta in zetas:
            N_e = zeta * Z_tot
            a = 0.5 * R_tilde * (zeta ** (-1.0 / 3.0))
            q1, q2 = zeta * Z1, zeta * Z2
            mu_max = float(np.arccosh(max(28.0 / a, 18.0)))
            p_ord_s = 40 if (not homo) else (44 if N_e <= 300 else 48)
            n_eta = 28 if (not homo) else (30 if N_e <= 300 else 34)
            rad = StretchedProlateRadial(mu_max=mu_max, p_order=p_ord_s, gamma=2.4)
            eta_q, w_eta_q = leggauss(n_eta + 18)
            m_max = int(np.ceil((1.8 * N_e) ** (1.0 / 3.0))) + 3

            def V_scr(m, xi, mu, eta):
                Xi, Eta = np.meshgrid(xi, eta, indexing="ij")
                r1, r2 = a * (Xi + Eta), a * (Xi - Eta)
                return -(q1 / r1) * phi_tf((q1 ** (1.0 / 3.0)) * r1 / b_tf) - (q2 / r2) * phi_tf((q2 ** (1.0 / 3.0)) * r2 / b_tf)

            E_cut = -0.05 if zeta >= 18 else 0.05
            occ, rem, _ = _solve_and_fill_diatomic(rad, a, V_scr, m_max, n_eta, eta_q, E_cut, N_e, homonuclear=homo)
            if rem > 1e-9:
                occ, rem, _ = _solve_and_fill_diatomic(rad, a, V_scr, m_max, n_eta, eta_q, 0.3, N_e, homonuclear=homo)
            assert rem < 1e-9
            Xi_q, Eta_q = np.meshgrid(rad.xi_q, eta_q, indexing="ij")
            r1q, r2q = a * (Xi_q + Eta_q), a * (Xi_q - Eta_q)
            V_q = -(q1 / r1q) * phi_tf((q1 ** (1.0 / 3.0)) * r1q / b_tf) - (q2 / r2q) * phi_tf((q2 ** (1.0 / 3.0)) * r2q / b_tf)
            obs = _compute_diatomic_ex(rad, a, eta_q, w_eta_q, occ, V_q=V_q, L_max=30)

            def V_tf(m, xi, mu, eta):
                nd = _eval_density_fast(rad, occ, mu, eta)
                return -0.5 * ((3.0 * np.pi**2 * np.maximum(nd, 0.0)) ** (2.0 / 3.0))

            occ_tf, rem_tf, _ = _solve_and_fill_diatomic(rad, a, V_tf, m_max, n_eta, eta_q, -1e-4, N_e, homonuclear=homo)
            if rem_tf > 1e-9:
                occ_tf, rem_tf, _ = _solve_and_fill_diatomic(rad, a, V_tf, m_max, n_eta, eta_q, 0.3, N_e, homonuclear=homo)
            assert rem_tf < 1e-9
            obs_tf = _compute_diatomic_ex(rad, a, eta_q, w_eta_q, occ_tf, V_q=None, L_max=30)
            rat = obs_tf["dEx"] / obs["dEx"]
            den = Z_tot * zeta
            ibp = obs["G_q"] / obs["G_s2"]
            print(f"  {zeta:5d} {N_e:5d} {obs['dEx']/den:12.6f} {obs['G_s2']/den:12.6f} {ibp:10.7f} {rat:10.6f}")
            assert abs(ibp - 1.0 / 3.0) < 2e-4
            rows.append((zeta, obs["dEx"] / den, obs["G_s2"] / den, obs_tf["dEx"] / den, rat))

        arr = np.array(rows)
        sub = arr[-4:]
        X = np.column_stack([np.log(sub[:, 0]), np.ones_like(sub[:, 0])])
        s_dE = float(np.linalg.lstsq(X, sub[:, 1], rcond=None)[0][0])
        s_Gs = float(np.linalg.lstsq(X, sub[:, 2], rcond=None)[0][0])
        s_tk = float(np.linalg.lstsq(X, sub[:, 3], rcond=None)[0][0])
        print(f"    ln(zeta) slopes (last 4, per-atom Z_a<=260): dE_X={s_dE:+.6f}, dE_TFKS={s_tk:+.6f} (slope_rat={s_tk/s_dE:.4f}), G_s2={s_Gs:+.6f} (exact 3/4pi^2={3/(4*np.pi**2):+.6f}), mu_eff={-s_dE/s_Gs:.5f}")
        assert abs(s_Gs - 3.0 / (4.0 * np.pi**2)) < 0.008 and (-s_dE / s_Gs) > 0.25
        assert 0.90 < s_tk / s_dE < 1.08 and arr[-1, 4] < 1.09

    print(f"Module 7 elapsed: {time.time() - t0:.2f} s\n")

# =============================================================================
# MODULE 8: NON-PERTURBATIVE 3D SPHERICAL VLASOV-RPA CORRELATION ON FINITE ATOMS
# =============================================================================
def equatorial_weights_pos_m(l):
    """Normalized equatorial spherical-harmonic weights for m >= 0 (l-m even)."""
    ms = np.arange(l % 2, l + 1, 2)
    log_p = (
        gammaln(l - ms + 1)
        + gammaln(l + ms + 1)
        - 2.0 * l * np.log(2.0)
        - 2.0 * gammaln((l - ms) // 2 + 1)
        - 2.0 * gammaln((l + ms) // 2 + 1)
    )
    ws = np.exp(log_p) * np.where(ms == 0, 1.0, 2.0)
    return ms, ws


def g_rpa(X):
    """ln(1 + X) - X without small-X catastrophic cancellation."""
    X = np.asarray(X, dtype=float)
    out = np.empty_like(X)
    sm = X < 1e-5
    xs = X[sm]
    out[sm] = -(xs**2) * (0.5 - xs * (1.0 / 3.0 - xs * (0.25 - 0.2 * xs)))
    xl = X[~sm]
    out[~sm] = np.log1p(xl) - xl
    return out


def Q_lindhard_imag(y, u):
    """Exact 3D quantum imaginary-frequency Lindhard function Q(q/(2 k_F), omega/(q k_F))."""
    y, u = np.broadcast_arrays(np.asarray(y, dtype=float), np.asarray(u, dtype=float))
    out = np.empty_like(y)
    r2 = y**2 + u**2
    big = r2 > 100.0
    sy = (~big) & (y < 1e-4)
    md = (~big) & (~sy)
    if np.any(big):
        sb = y[big] + 1j * u[big]
        invs = 1.0 / sb
        invs2 = invs * invs
        acc = np.zeros_like(sb)
        p = invs
        for k in range(8):
            acc += p / ((2 * k + 1) * (2 * k + 3))
            p = p * invs2
        out[big] = acc.real / y[big]
    if np.any(sy):
        ys, us = y[sy], u[sy]
        out[sy] = R_lind(us) - (ys**2) / (3.0 * (1.0 + us**2) ** 2)
    if np.any(md):
        ym, um = y[md], u[md]
        t1 = np.log(((1.0 + ym) ** 2 + um**2) / np.maximum((1.0 - ym) ** 2 + um**2, 1e-300))
        t2 = np.arctan2(1.0 + ym, um) + np.arctan2(1.0 - ym, um)
        out[md] = 0.5 + ((1.0 + um**2 - ym**2) / (8.0 * ym)) * t1 - 0.5 * um * t2
    return np.maximum(out, 0.0)


def eps_c_q_rpa_unif(rs_arr, Ny=40, Nu=36):
    """Exact 3D uniform-gas quantum RPA correlation energy per electron eps_c^{Q-RPA}(r_s)."""
    rs_arr = np.atleast_1d(np.asarray(rs_arr, dtype=float))
    alp = (4.0 / (9.0 * np.pi)) ** (1.0 / 3.0)
    ug, wg = leggauss(Nu)
    pu = 0.25 * np.pi * (ug + 1.0)
    tu = np.tan(pu)
    u_g = tu**2
    wu_g = 2.0 * tu / (np.cos(pu) ** 2) * (0.25 * np.pi * wg)

    g1, wg1 = leggauss(Ny // 2)
    g2, wg2 = leggauss(Ny)
    g3, wg3 = leggauss(Ny // 2)
    p3 = 0.25 * np.pi * (g3 + 1.0)
    t3 = np.tan(p3)
    yc = 2.0 + 2.0 * (t3**2)
    wyc = 4.0 * t3 / (np.cos(p3) ** 2) * (0.25 * np.pi * wg3)

    out = np.empty_like(rs_arr)
    for i, rs in enumerate(rs_arr):
        if rs <= 0.0:
            out[i] = 0.0
            continue
        y1 = min(1.0, max(np.sqrt(alp * rs / np.pi), 1e-4))
        ya, wya = 0.5 * y1 * (g1 + 1.0), 0.5 * y1 * wg1
        la, lb = np.log(y1), np.log(2.0)
        ly = 0.5 * (lb - la) * g2 + 0.5 * (lb + la)
        yb = np.exp(ly)
        wyb = yb * 0.5 * (lb - la) * wg2
        y_all = np.concatenate([ya, yb, yc])
        wy_all = np.concatenate([wya, wyb, wyc])
        Q = Q_lindhard_imag(y_all[:, None], u_g[None, :])
        X = (alp * rs / np.pi) * Q / (y_all[:, None] ** 2)
        inner = np.sum(g_rpa(X) * wu_g[None, :], axis=1)
        out[i] = (12.0 / (np.pi * (alp**2) * (rs**2))) * float(np.sum((y_all**3) * inner * wy_all))
    return out


# =============================================================================
# AUTONOMOUS LOG-EMDEN-FOWLER UNIVERSAL NEUTRAL TF SOLVER (14-DIGIT ACCURATE)
# =============================================================================
def solve_tf_universal_exact():
    lam = 0.5 * (np.sqrt(73.0) - 7.0)
    N_ser = 10
    c = np.zeros(N_ser + 1)
    c[0], c[1] = 1.0, -1.0
    b32 = np.zeros(N_ser + 1)
    b32[0] = 1.0
    for m in range(1, N_ser + 1):
        b32[m] = b32[m - 1] * (1.5 - (m - 1)) / m
    for k in range(2, N_ser + 1):
        y = c.copy()
        y[0] = 0.0
        y[k:] = 0.0
        rhs = 0.0
        ypow = y.copy()
        for m in range(2, k + 1):
            ypow = np.convolve(ypow, y)[: k + 1]
            rhs += 12.0 * b32[m] * ypow[k]
        c[k] = rhs / ((k * lam) ** 2 + 7.0 * (k * lam) - 6.0)

    eps0 = 1e-6
    u0 = sum(c[k] * (eps0**k) for k in range(N_ser + 1))
    v0 = sum((-k * lam) * c[k] * (eps0**k) for k in range(1, N_ser + 1))
    s_min = -48.0
    sol = solve_ivp(
        lambda s, Y: [Y[1], -Y[1] ** 2 + 7.0 * Y[1] - 12.0 + 12.0 * np.exp(0.5 * Y[0])],
        [0.0, s_min],
        [np.log(u0), v0 / u0],
        method="DOP853",
        rtol=1e-13,
        atol=1e-15,
        dense_output=True,
    )
    w_end, p_end = sol.y[0, -1], sol.y[1, -1]
    s_shift = (w_end - 3.0 * s_min + np.log(144.0) - (p_end - 3.0)) / 3.0
    x_B2 = 1e-4
    w_B2, _ = sol.sol(np.log(x_B2) - s_shift)
    phi_B2 = 144.0 * np.exp(w_B2 - 3.0 * np.log(x_B2))
    B_slope = (phi_B2 - 1.0 - (4.0 / 3.0) * (x_B2**1.5) - (1.0 / 3.0) * (x_B2**3)) / (x_B2 + 0.4 * (x_B2**2.5))
    B_slope = (
        phi_B2 - 1.0 - (4.0 / 3.0) * (x_B2**1.5) - (1.0 / 3.0) * (x_B2**3) - (3.0 / 70.0) * (B_slope**2) * (x_B2**3.5)
    ) / (x_B2 + 0.4 * (x_B2**2.5))
    b_tf = 0.5 * (3.0 * np.pi / 4.0) ** (2.0 / 3.0)

    def phi_fn(x_arr):
        scalar = np.ndim(x_arr) == 0
        x_a = np.atleast_1d(np.asarray(x_arr, dtype=float))
        s_raw = np.log(x_a) - s_shift
        phi = np.empty_like(x_a)
        ms = s_raw < s_min
        ml = s_raw > 0.0
        mm = (~ms) & (~ml)
        if np.any(mm):
            phi[mm] = 144.0 * np.exp(sol.sol(s_raw[mm])[0] - 3.0 * np.log(x_a[mm]))
        if np.any(ms):
            xs = x_a[ms]
            phi[ms] = 1.0 + B_slope * xs + (4.0 / 3.0) * (xs**1.5) + 0.4 * B_slope * (xs**2.5)
        if np.any(ml):
            xl = x_a[ml]
            eps = eps0 * np.exp(-lam * s_raw[ml])
            u_l = np.zeros_like(eps)
            ep = np.ones_like(eps)
            for k in range(N_ser + 1):
                u_l += c[k] * ep
                ep = ep * eps
            phi[ml] = 144.0 * u_l / (xl**3)
        return float(phi[0]) if scalar else phi

    return b_tf, B_slope, phi_fn


# =============================================================================
# SPHERICAL ACTION-ANGLE VLASOV-RPA TRACE ENGINE (CANONICAL x = ln r BASIS)
# =============================================================================
def build_coulomb_sqrt_sine(l, N_b, x_min, x_max):
    L = x_max - x_min
    alp = l + 0.5
    a = np.arange(1, N_b + 1, dtype=float)
    p = (np.pi / L) * a
    inv_d = 1.0 / (p**2 + alp**2)
    V = np.diag(4.0 * np.pi * inv_d)
    q = p * inv_d
    e_aL = np.exp(-alp * L)
    fac = (4.0 * np.pi) / (alp * L)
    q_odd = np.where((np.arange(1, N_b + 1) % 2) == 1, q, 0.0)
    q_evn = np.where((np.arange(1, N_b + 1) % 2) == 0, q, 0.0)
    V += fac * (2.0 * (1.0 + e_aL)) * np.outer(q_odd, q_odd)
    V += fac * (2.0 * (1.0 - e_aL)) * np.outer(q_evn, q_evn)
    evals, evecs = np.linalg.eigh(V)
    return (evecs * np.sqrt(evals)[None, :]) @ evecs.T


def precompute_orbits(W_fn, x_star, L_max, N_L, N_sh, x_min, x_max, N_b):
    ag, wag = leggauss(N_L)
    alp = 0.25 * np.pi * (ag + 1.0)
    walp = 0.25 * np.pi * wag
    L_arr = L_max * np.sin(alp)
    w_L = (L_max**2) * np.sin(alp) * np.cos(alp) * walp

    eta_h = np.linspace(0.0, np.pi, N_sh + 1)
    deta = np.pi / N_sh
    gl_x, gl_w = leggauss(6)
    gl_s, gl_ws = 0.5 * (gl_x + 1.0), 0.5 * gl_w

    N_steps = 2 * N_sh
    N_nodes = N_steps + 1
    r_all = np.empty((N_L, N_nodes))
    x_all = np.empty((N_L, N_nodes))
    dt_all = np.empty((N_L, N_steps))
    dpsi_steps = np.empty((N_L, N_steps))
    t_from_0 = np.empty((N_L, N_nodes))
    psi_all = np.empty((N_L, N_nodes))
    T_r_arr = np.empty(N_L)
    dpsi_arr = np.empty(N_L)

    for i in range(N_L):
        L = L_arr[i]
        L2 = L * L
        x_lo = np.log(0.25 * L2) - 2.0
        while W_fn(x_lo) >= L2:
            x_lo -= 2.0
        x_hi = x_star + 2.0
        while W_fn(x_hi) >= L2:
            x_hi += 2.0
        xm = brentq(lambda xl: W_fn(xl) - L2, x_lo, x_star, xtol=1e-14, rtol=1e-14)
        xp = brentq(lambda xl: W_fn(xl) - L2, x_star, x_hi, xtol=1e-14, rtol=1e-14)
        x_mid, dx_h = 0.5 * (xm + xp), 0.5 * (xp - xm)
        xh = x_mid - dx_h * np.cos(eta_h)
        rh = np.exp(xh)

        eta_sub = eta_h[:-1, None] + deta * gl_s[None, :]
        x_sub = x_mid - dx_h * np.cos(eta_sub)
        r_sub = np.exp(x_sub)
        den = np.sqrt(np.maximum(W_fn(x_sub) - L2, 1e-14 * L2))
        jac = dx_h * np.sin(eta_sub) / den
        dt_sub = np.sum((r_sub**2) * jac * gl_ws[None, :], axis=1) * deta
        dpsi_sub = np.sum(L * jac * gl_ws[None, :], axis=1) * deta

        dt_f = np.concatenate([dt_sub, dt_sub[::-1]])
        dp_f = np.concatenate([dpsi_sub, dpsi_sub[::-1]])
        dt_all[i] = dt_f
        dpsi_steps[i] = dp_f
        t_from_0[i] = np.concatenate([[0.0], np.cumsum(dt_f)])
        psi_all[i] = np.concatenate([[0.0], np.cumsum(dp_f)])
        T_r_arr[i] = 2.0 * float(np.sum(dt_sub))
        dpsi_arr[i] = 2.0 * float(np.sum(dpsi_sub))
        x_all[i] = np.concatenate([xh, xh[-2::-1]])
        r_all[i] = np.concatenate([rh, rh[-2::-1]])

    L_box = x_max - x_min
    a_idx = np.arange(1, N_b + 1, dtype=float)
    inside = (x_all > x_min) & (x_all < x_max)
    u_box = (x_all - x_min) / L_box
    norm_f = np.sqrt(2.0 / L_box) * np.where(inside, r_all ** (-0.5), 0.0)
    # Store as contiguous (N_nodes, N_L, N_b) for cache-optimal step marching!
    Phi_T = np.ascontiguousarray(
        np.transpose(norm_f[:, :, None] * np.sin(np.pi * u_box[:, :, None] * a_idx[None, None, :]), (1, 0, 2))
    )

    w_trap = np.zeros((N_L, N_nodes), dtype=float)
    w_trap[:, :-1] += 0.5 * dt_all
    w_trap[:, 1:] += 0.5 * dt_all
    sw_T = np.ascontiguousarray(np.sqrt((1.0 / (2.0 * np.pi**2)) * (w_L[:, None] * w_trap)).T)  # (N_nodes, N_L)

    return {
        "N_L": N_L,
        "N_steps": N_steps,
        "N_nodes": N_nodes,
        "dt_T": np.ascontiguousarray(dt_all.T),          # (N_steps, N_L)
        "dpsi_T": np.ascontiguousarray(dpsi_steps.T),    # (N_steps, N_L)
        "t0_T": np.ascontiguousarray(t_from_0.T),        # (N_nodes, N_L)
        "psi_T": np.ascontiguousarray(psi_all.T),        # (N_nodes, N_L)
        "sw_T": sw_T,
        "T_r": T_r_arr,
        "dpsi": dpsi_arr,
        "Phi_T": Phi_T,
    }


def _phi12_complex(z):
    E = np.exp(-z)
    sm = np.abs(z) < 1e-3
    zs = np.where(sm, z, 0.0)
    zl = np.where(sm, 1.0, z)
    phi1 = np.where(sm, 1.0 - 0.5 * zs + zs**2 / 6.0 - zs**3 / 24.0 + zs**4 / 120.0, (1.0 - E) / zl)
    phi2 = np.where(sm, 0.5 - zs / 6.0 + zs**2 / 24.0 - zs**3 / 120.0 + zs**4 / 720.0, (1.0 - phi1) / zl)
    return E, phi1, phi2


def compute_M_m_fast(orbits, m, omega, buf=None):
    """Single-pass, cache-contiguous rotating-frame Magnus builder for M^{(m)}(omega)."""
    N_L = orbits["N_L"]
    N_steps = orbits["N_steps"]
    N_nodes = orbits["N_nodes"]
    dt_T = orbits["dt_T"]
    dpsi_T = orbits["dpsi_T"]
    t0_T = orbits["t0_T"]
    psi_T = orbits["psi_T"]
    sw_T = orbits["sw_T"]
    T_r = orbits["T_r"]
    dpsi = orbits["dpsi"]
    Phi_T = orbits["Phi_T"]  # (N_nodes, N_L, N_b)
    N_b = Phi_T.shape[2]

    if buf is None:
        buf = {
            "Ur": np.empty((N_nodes, N_L, N_b), dtype=float),
            "Ui": np.empty((N_nodes, N_L, N_b), dtype=float),
            "tmp": np.empty((N_nodes, N_L, N_b), dtype=float),
            "t1": np.empty((N_L, N_b), dtype=float),
            "t2": np.empty((N_L, N_b), dtype=float),
        }

    wdt = omega * dt_T
    exp_wT = np.exp(-np.minimum(omega * T_r, 700.0))
    exp_wt = np.exp(-np.minimum(omega * t0_T, 700.0))
    w_T = sw_T * sw_T

    if m == 0:
        E, phi1, phi2 = _phi12_complex(wdt)
        c1, c0 = wdt * phi2, wdt * (phi1 - phi2)
        U = buf["Ur"]
        tmp = buf["tmp"]
        U[0] = 0.0
        np.multiply(c0[:, :, None], Phi_T[:-1], out=U[1:])
        np.multiply(c1[:, :, None], Phi_T[1:], out=tmp[1:])
        U[1:] += tmp[1:]
        for j in range(N_steps):
            U[j + 1] += E[j, :, None] * U[j]
        u0 = U[N_steps] / (1.0 - exp_wT)[:, None]
        np.subtract(Phi_T, U, out=U)
        B = np.einsum("jl,jlb->lb", w_T * exp_wt, U)
        S = np.sum(w_T * (exp_wt * exp_wt), axis=0)
        U *= sw_T[:, :, None]
        M = blas.dsyrk(1.0, U.reshape(-1, N_b), trans=1, lower=0)
        M = np.triu(M) + np.triu(M, 1).T
        Bu = B.T @ u0
        M -= Bu + Bu.T
        M += (u0.T * S[None, :]) @ u0
    else:
        z = wdt + 1j * (m * dpsi_T)
        E, phi1, phi2 = _phi12_complex(z)
        c1, c0 = wdt * phi2, wdt * (phi1 - phi2)
        Er, Ei = E.real, E.imag
        Ur, Ui, tmp = buf["Ur"], buf["Ui"], buf["tmp"]
        Ur[0] = 0.0
        Ui[0] = 0.0
        np.multiply(c0.real[:, :, None], Phi_T[:-1], out=Ur[1:])
        np.multiply(c1.real[:, :, None], Phi_T[1:], out=tmp[1:])
        Ur[1:] += tmp[1:]
        np.multiply(c0.imag[:, :, None], Phi_T[:-1], out=Ui[1:])
        np.multiply(c1.imag[:, :, None], Phi_T[1:], out=tmp[1:])
        Ui[1:] += tmp[1:]
        t1, t2 = buf["t1"], buf["t2"]
        for j in range(N_steps):
            er = Er[j, :, None]
            ei = Ei[j, :, None]
            ur = Ur[j]
            ui = Ui[j]
            np.multiply(er, ur, out=t1)
            np.multiply(ei, ui, out=t2)
            t1 -= t2
            Ur[j + 1] += t1
            np.multiply(er, ui, out=t1)
            np.multiply(ei, ur, out=t2)
            t1 += t2
            Ui[j + 1] += t1
        u0_c = (Ur[N_steps] + 1j * Ui[N_steps]) / (1.0 - exp_wT * np.exp(-1j * m * dpsi))[:, None]
        u0r, u0i = u0_c.real, u0_c.imag
        hom = exp_wt * np.exp(-1j * m * psi_T)
        wh_r = w_T * hom.real
        wh_i = w_T * hom.imag
        np.subtract(Phi_T, Ur, out=Ur)
        Br = np.einsum("jl,jlb->lb", wh_r, Ur) - np.einsum("jl,jlb->lb", wh_i, Ui)
        Bi = np.einsum("jl,jlb->lb", wh_i, Ur) + np.einsum("jl,jlb->lb", wh_r, Ui)
        S = np.sum(w_T * (exp_wt * exp_wt), axis=0)
        Ur *= sw_T[:, :, None]
        Ui *= sw_T[:, :, None]
        M = blas.dsyrk(1.0, Ur.reshape(-1, N_b), trans=1, lower=0)
        M = blas.dsyrk(1.0, Ui.reshape(-1, N_b), beta=1.0, c=M, trans=1, lower=0, overwrite_c=1)
        M = np.triu(M) + np.triu(M, 1).T
        Bu = Br.T @ u0r - Bi.T @ u0i
        M -= Bu + Bu.T
        M += (u0r.T * S[None, :]) @ u0r + (u0i.T * S[None, :]) @ u0i
    return 0.5 * (M + M.T)


def eval_vlasov_rpa_atom(W_fn, kF_fn, x_star, L_max, x_min, x_max, r_lda, wx_lda,
                         N_b=120, N_sh=160, N_L=40, l_max=16, N_w=18, w_scale=0.45):
    """Single-process 3D non-perturbative Vlasov-RPA evaluation with Bessel LDA & UV p-tail."""
    L_box = x_max - x_min
    p_cut = np.pi * (N_b + 0.5) / L_box
    orbs = precompute_orbits(W_fn, x_star, L_max, N_L, N_sh, x_min, x_max, N_b)
    Vs_list = [build_coulomb_sqrt_sine(l, N_b, x_min, x_max) for l in range(l_max + 1)]

    bessel_tables = []
    for l in range(l_max + 1):
        z1 = l + 70.0
        n1 = max(180, int(np.ceil(z1 * 2.8)))
        u1, w1 = leggauss(n1)
        z_a = 0.5 * z1 * (u1 + 1.0)
        wz_a = 0.5 * z1 * w1
        bessel_tables.append((z1, z_a, wz_a, spherical_jn(l, z_a) ** 2))

    kF_l = kF_fn(r_lda)
    ml = kF_l > 1e-15
    r_arr, wx_arr, kF_arr = r_lda[ml], wx_lda[ml], kF_l[ml]
    r2_ks2 = (4.0 / np.pi) * (r_arr**2) * kF_arr

    xg_b, wg_b = leggauss(160)
    xl_b = 0.5 * L_box * xg_b + 0.5 * (x_min + x_max)
    wx_b = 0.5 * L_box * wg_b
    r_b = np.exp(xl_b)
    kF_b = kF_fn(r_b)
    mb = kF_b > 1e-15
    r_box, wx_box, kF_box = r_b[mb], wx_b[mb], kF_b[mb]
    r2_ks2_b = (4.0 / np.pi) * (r_box**2) * kF_box

    u2, w2 = leggauss(52)
    phi2 = 0.25 * np.pi * (u2 + 1.0)
    t2_g = np.tan(phi2)
    t2_sq = t2_g**2
    wt2_rel = 2.0 * t2_g / (np.cos(phi2) ** 2) * (0.25 * np.pi * w2)

    ug, wg = leggauss(N_w)
    phi_w = 0.25 * np.pi * (ug + 1.0)
    t_w = np.tan(phi_w)
    w_grid = w_scale * (t_w**3)
    ww_grid = w_scale * 3.0 * (t_w**2) / (np.cos(phi_w) ** 2) * (0.25 * np.pi * wg)

    eq_wts = [equatorial_weights_pos_m(l) for l in range(l_max + 1)]
    dF_mat = np.empty((N_w, l_max + 1), dtype=float)
    N_nodes = orbs["N_nodes"]
    m_buf = {
        "Ur": np.empty((N_nodes, N_L, N_b), dtype=float),
        "Ui": np.empty((N_nodes, N_L, N_b), dtype=float),
        "tmp": np.empty((N_nodes, N_L, N_b), dtype=float),
        "t1": np.empty((N_L, N_b), dtype=float),
        "t2": np.empty((N_L, N_b), dtype=float),
    }

    for iw, omega in enumerate(w_grid):
        M_list = [compute_M_m_fast(orbs, m, omega, m_buf) for m in range(l_max + 1)]
        a_r = omega * r_arr / kF_arr
        a_rb = omega * r_box / kF_box
        p_scale = np.maximum(p_cut, a_rb)
        p_g = p_cut + p_scale[:, None] * t2_sq[None, :]
        wp_g = p_scale[:, None] * wt2_rel[None, :]
        p_g2 = p_g**2

        for l in range(l_max + 1):
            ms, w_ms = eq_wts[l]
            C = np.zeros((N_b, N_b), dtype=float)
            for m, wm in zip(ms, w_ms):
                C += wm * M_list[m]
            A = Vs_list[l] @ C @ Vs_list[l]
            ev = np.maximum(np.linalg.eigvalsh(0.5 * (A + A.T)), 0.0)
            F_vl = float(np.sum(g_rpa(ev)))

            z1, z_a, wz_a, jl2_a = bessel_tables[l]
            X1 = (r2_ks2[:, None] / (z_a[None, :] ** 2)) * R_lind(a_r[:, None] / z_a[None, :])
            I1 = np.sum((z_a[None, :] ** 2) * jl2_a[None, :] * g_rpa(X1) * wz_a[None, :], axis=1)
            z_sc = np.maximum(z1, a_r)
            z_b = z1 + z_sc[:, None] * t2_sq[None, :]
            wz_b = z_sc[:, None] * wt2_rel[None, :]
            z2_env = z_b / (2.0 * np.sqrt(z_b**2 - (l + 0.5) ** 2))
            X2 = (r2_ks2[:, None] / (z_b**2)) * R_lind(a_r[:, None] / z_b)
            I2 = np.sum(z2_env * g_rpa(X2) * wz_b, axis=1)
            F_lda = float((2.0 / np.pi) * np.sum((I1 + I2) * wx_arr))

            z2p = p_g2 + (l + 0.5) ** 2
            Xp = (r2_ks2_b[:, None] / z2p) * R_lind(a_rb[:, None] / np.sqrt(z2p))
            F_tail = float(np.sum((np.sum(g_rpa(Xp) * wp_g, axis=1) / np.pi) * wx_box))
            dF_mat[iw, l] = (F_vl + F_tail) - F_lda

    deg = 2.0 * np.arange(l_max + 1) + 1.0
    w_dE = deg * ((ww_grid @ dF_mat) / (2.0 * np.pi))
    cum = float(np.sum(w_dE))

    ls_e = np.array([l for l in range(max(6, l_max - 8), l_max + 1) if l % 2 == 0], dtype=float)
    ls_o = np.array([l for l in range(max(6, l_max - 8), l_max + 1) if l % 2 == 1], dtype=float)
    c3e = float(np.mean(((ls_e[-2:] + 0.5) ** 3) * np.array([w_dE[int(l)] for l in ls_e[-2:]])))
    c3o = float(np.mean(((ls_o[-2:] + 0.5) ** 3) * np.array([w_dE[int(l)] for l in ls_o[-2:]])))
    ls_t = np.arange(l_max + 1, 20000, dtype=float)
    tail = float(
        np.sum(c3e * ((ls_t[ls_t % 2 == 0] + 0.5) ** (-3)))
        + np.sum(c3o * ((ls_t[ls_t % 2 == 1] + 0.5) ** (-3)))
    )
    return cum, tail, cum + tail, w_dE


# =============================================================================
# QUANTUM RADIAL LINDHARD & QUANTUM RADIAL RPA CROSS-CHECK UTILITIES
# =============================================================================
def solve_radial_all(x, dx, r, v, l, Z_cusp):
    inv_dx2 = 1.0 / (dx * dx)
    two_r2 = 2.0 * r * r
    base_d = (2.0 * inv_dx2) + (l + 0.5) ** 2 + two_r2 * v
    r0 = r[0]
    ratio_inner = (
        np.exp(-(l + 0.5) * dx)
        * (1.0 - Z_cusp * r0 * np.exp(-dx) / (l + 1))
        / (1.0 - Z_cusp * r0 / (l + 1))
    )
    base_d[0] -= inv_dx2 * ratio_inner
    return eigh_tridiagonal(base_d / two_r2, -inv_dx2 / (2.0 * r[:-1] * r[1:]))


def compute_quantum_rpa_single(Z, v_fn, occ_spec, x_min, x_max, N_grid=260, N_b=110, l_max=14, N_w=20, w_scale=1.0):
    x = np.linspace(x_min, x_max, N_grid)
    dx = x[1] - x[0]
    r = np.exp(x)
    v = v_fn(r)
    l_need_max = max(occ_spec.keys()) + l_max
    spec = {l: solve_radial_all(x, dx, r, v, l, Z) for l in range(l_need_max + 1)}

    n_r = np.zeros(N_grid)
    N_elec = 0.0
    occ_info = {}
    for l, info in occ_spec.items():
        ev, vec = spec[l]
        lst = [(i, 1.0) for i in range(info)] if isinstance(info, int) else info
        occ_info[l] = lst
        for idx, f_occ in lst:
            w_occ = 2.0 * (2 * l + 1) * f_occ
            n_r += (w_occ / (4.0 * np.pi)) * (vec[:, idx] ** 2) / ((r**3) * dx)
            N_elec += w_occ

    mask = n_r > 1e-30
    rs_arr = (3.0 / (4.0 * np.pi * n_r[mask])) ** (1.0 / 3.0)
    E_c_lda = float(np.sum(4.0 * np.pi * (r[mask] ** 3) * n_r[mask] * eps_c_q_rpa_unif(rs_arr, 32, 28)) * dx)

    L_box = x_max - x_min
    a_idx = np.arange(1, N_b + 1, dtype=float)
    Phi_grid = np.sqrt(2.0 / L_box) * (r[:, None] ** (-0.5)) * np.sin(np.pi * ((x - x_min) / L_box)[:, None] * a_idx[None, :])

    pairs_data = {}
    for l1, lst1 in occ_info.items():
        ev1, vec1 = spec[l1]
        for l2 in range(l1 + l_max + 1):
            if l2 > l_need_max:
                continue
            ev2, vec2 = spec[l2]
            occ_map2 = {idx: f for idx, f in occ_info.get(l2, [])}
            dE_l, w_l, prods = [], [], []
            for idx1, f1 in lst1:
                E1, v1 = ev1[idx1], vec1[:, idx1]
                for idx2 in range(N_grid):
                    f2 = occ_map2.get(idx2, 0.0)
                    if f2 >= 1.0 - 1e-12:
                        continue
                    dE = ev2[idx2] - E1
                    if dE <= 1e-10:
                        continue
                    dE_l.append(dE)
                    w_l.append(f1 * (1.0 - f2))
                    prods.append(v1 * vec2[:, idx2])
            if dE_l:
                pairs_data[(l1, l2)] = (np.array(dE_l), np.array(prods) @ Phi_grid, np.array(w_l))

    Vs_list = [build_coulomb_sqrt_sine(l, N_b, x_min, x_max) for l in range(l_max + 1)]
    ug, wg = leggauss(N_w)
    phi_w = 0.25 * np.pi * (ug + 1.0)
    t_w = np.tan(phi_w)
    w_grid = w_scale * (t_w**3)
    ww_grid = w_scale * 3.0 * (t_w**2) / (np.cos(phi_w) ** 2) * (0.25 * np.pi * wg)

    F_mat = np.empty((N_w, l_max + 1), dtype=float)
    for iw, omega in enumerate(w_grid):
        Q_pair = {k: (O * (wp * dE / (omega**2 + dE**2))[:, None]).T @ O for k, (dE, O, wp) in pairs_data.items()}
        for l in range(l_max + 1):
            C = np.zeros((N_b, N_b), dtype=float)
            for (l1, l2), Qm in Q_pair.items():
                c3j = three_j_zero_sq(l1, l, l2)
                if c3j > 0.0:
                    C += ((1.0 / np.pi) * (2 * l1 + 1) * (2 * l2 + 1) * c3j) * Qm
            A = Vs_list[l] @ C @ Vs_list[l]
            ev = np.maximum(np.linalg.eigvalsh(0.5 * (A + A.T)), 0.0)
            F_mat[iw, l] = float(np.sum(g_rpa(ev)))

    deg = 2.0 * np.arange(l_max + 1) + 1.0
    w_E_l = deg * ((ww_grid @ F_mat) / (2.0 * np.pi))
    ls_f = np.arange(l_max - 3, l_max + 1, dtype=float) + 0.5
    coef = np.linalg.lstsq(np.column_stack([ls_f ** (-4), ls_f ** (-5)]), w_E_l[l_max - 3 : l_max + 1], rcond=None)[0]
    ls_t = np.arange(l_max + 1, 20000, dtype=float) + 0.5
    E_tail = float(np.sum(coef[0] * (ls_t ** (-4)) + coef[1] * (ls_t ** (-5))))
    E_tot = float(np.sum(w_E_l)) + E_tail
    return N_elec, E_tot, E_c_lda, E_tot - E_c_lda


def compute_kli_potential_radial(x, dx, r, occ_w):
    """Radial KLI (Krieger-Li-Iafrate) local exact-exchange potential for closed-shell spherical atoms."""
    N_grid = len(x)
    N_fft = 2 * N_grid
    omega = 2.0 * np.pi * np.fft.rfftfreq(N_fft, d=dx)
    sqrt_r = np.exp(0.5 * x)
    orbs = []
    n_tot = np.zeros(N_grid)
    for E, l, nr, P, w_occ in occ_w:
        f = w_occ / (2.0 * (2 * l + 1))
        orbs.append((E, l, nr, P, w_occ, f))
        n_tot += (w_occ / (4.0 * np.pi)) * (P**2) / (r**2)
    ls = sorted(set(o[1] for o in orbs))
    K_mat = {}
    for l1 in ls:
        for l2 in ls:
            if l2 > l1:
                continue
            K = np.zeros_like(omega)
            for k in range(abs(l1 - l2), l1 + l2 + 1, 2):
                c = (2 * l1 + 1) * (2 * l2 + 1) * three_j_zero_sq(l1, k, l2)
                alpha = k + 0.5
                K += c * (2.0 * alpha) / (alpha**2 + omega**2)
            K_mat[(l1, l2)] = K
    n_orbs = len(orbs)
    rho_u = np.zeros((n_orbs, N_grid))
    rho_i = np.zeros((n_orbs, N_grid))
    for i, (_, l1, _, P1, w1, f1) in enumerate(orbs):
        rho_i[i] = w1 * r * (P1**2)
        P1s = sqrt_r * P1
        acc = np.zeros(N_grid)
        for _, l2, _, P2, _, f2 in orbs:
            f_prod = P1s * P2
            K = K_mat[(max(l1, l2), min(l1, l2))]
            conv = sp_irfft(sp_rfft(f_prod, n=N_fft) * K, n=N_fft)[:N_grid]
            acc -= 2.0 * f1 * f2 * f_prod * conv
        rho_u[i] = acc
    rho_tot = 4.0 * np.pi * (r**3) * n_tot
    safe = rho_tot > 1e-120
    v_slater = np.zeros(N_grid)
    v_slater[safe] = np.sum(rho_u, axis=0)[safe] / rho_tot[safe]
    m_idx = n_orbs - 1
    if m_idx <= 0:
        return v_slater
    M = np.zeros((m_idx, m_idx))
    rhs = np.zeros(m_idx)
    for j in range(m_idx):
        wj = orbs[j][4]
        rhs[j] = float(np.sum(rho_i[j, safe] * v_slater[safe] - rho_u[j, safe]) * dx / wj)
        for i in range(m_idx):
            M[j, i] = float(np.sum(rho_i[j, safe] * rho_i[i, safe] / rho_tot[safe]) * dx / wj)
    c_kli = np.linalg.solve(np.eye(m_idx) - M, rhs)
    v_kli = v_slater.copy()
    for i in range(m_idx):
        v_kli[safe] += (rho_i[i, safe] / rho_tot[safe]) * c_kli[i]
    return v_kli


def run_module_8():
    print("=" * 78)
    print("MODULE 8: NON-PERTURBATIVE 3D VLASOV-RPA CORRELATION ON FINITE ATOMS")
    print("=" * 78)
    t0 = time.time()

    # 8A: 14-digit universal neutral TF ODE & classical Fermi-shell orbit check
    b_tf, B_slope, phi_tf = solve_tf_universal_exact()
    xg, wg = leggauss(320)
    xl = 15.0 * xg - 3.0
    wx_tf = 15.0 * wg
    r_tf = np.exp(xl)
    norm_tf = float(np.sum(((r_tf / b_tf) ** 1.5) * (phi_tf(r_tf / b_tf) ** 1.5) * wx_tf))
    W_tf = lambda xl_: 2.0 * np.exp(xl_) * phi_tf(np.exp(xl_) / b_tf)
    kF_tf = lambda r_: np.sqrt(2.0 * phi_tf(r_ / b_tf) / r_)
    res = minimize_scalar(lambda xl_: -W_tf(xl_), bounds=(-2.0, 4.0), method="bounded", options={"xatol": 1e-14})
    x_star_tf = float(res.x)
    L_max_tf = np.sqrt(W_tf(x_star_tf))
    exact_loc = float(np.sum((r_tf**3) * (kF_tf(r_tf) / np.pi**2) * np.exp(-r_tf) * wx_tf))
    ag, wag = leggauss(64)
    alp = 0.25 * np.pi * (ag + 1.0)
    walp = 0.25 * np.pi * wag
    eta_m = (np.arange(128) + 0.5) * (np.pi / 128)
    orb_loc = 0.0
    for a_i, wa_i in zip(alp, walp):
        L = L_max_tf * np.sin(a_i)
        L2 = L * L
        w_L = (L_max_tf**2) * np.sin(a_i) * np.cos(a_i) * wa_i
        x_lo = np.log(0.25 * L2) - 2.0
        while W_tf(x_lo) >= L2:
            x_lo -= 2.0
        x_hi = x_star_tf + 2.0
        while W_tf(x_hi) >= L2:
            x_hi += 2.0
        xm = brentq(lambda xl_: W_tf(xl_) - L2, x_lo, x_star_tf, xtol=1e-14, rtol=1e-14)
        xp = brentq(lambda xl_: W_tf(xl_) - L2, x_star_tf, x_hi, xtol=1e-14, rtol=1e-14)
        xo = 0.5 * (xm + xp) - 0.5 * (xp - xm) * np.cos(eta_m)
        ro = np.exp(xo)
        dt_d = (ro**2) * 0.5 * (xp - xm) * np.sin(eta_m) / np.sqrt(np.maximum(W_tf(xo) - L2, 1e-300))
        orb_loc += (1.0 / np.pi**2) * w_L * float(np.sum(dt_d * np.exp(-ro)) * (np.pi / 128))
    loc_err = abs(exact_loc - orb_loc) / exact_loc
    print(f"8A. Universal TF ODE & orbits: B={B_slope:.10f}, norm_err={abs(norm_tf-1.0):.2e}, L_max={L_max_tf:.8f}, local_orbit_err={loc_err:.2e}")
    assert abs(B_slope - (-1.588071023)) < 1e-7 and abs(norm_tf - 1.0) < 1e-11 and loc_err < 1e-11

    # 8B: Bohr static limit (Kepler zero-mode subtraction) & Quantum Lindhard O(M^-2) convergence
    u_b = (1.5) ** (1.0 / 3.0)
    a_b = u_b**2
    R_b = 2.0 * a_b
    W_b = lambda xl_: np.maximum(2.0 * np.exp(xl_) - np.exp(2.0 * xl_) / a_b, 0.0)
    kF_b = lambda r_: np.sqrt(np.maximum(2.0 / r_ - 1.0 / a_b, 0.0))

    f_l1 = lambda r_: r_ * np.exp(-0.5 * r_) * (1.0 + 0.3 * r_)
    ag_b, wag_b = leggauss(48)
    alp_b = 0.25 * np.pi * (ag_b + 1.0)
    e_b = np.cos(alp_b)
    w_Lb = np.sin(alp_b) * e_b * (0.25 * np.pi * wag_b)
    eta_b = (np.arange(96) + 0.5) * (np.pi / 96)
    ks_b = np.arange(-50, 51)
    ut_b, wt_b = leggauss(128)
    th_b = 0.25 * np.pi * (ut_b + 1.0)
    r_tb = 2.0 * (np.sin(th_b) ** 2)
    dr_tb = 4.0 * np.sin(th_b) * np.cos(th_b) * (0.25 * np.pi * wt_b)
    tf_l1 = float(np.sum((r_tb**2) * (np.sqrt(np.maximum(2.0 / r_tb - 1.0, 0.0)) / np.pi**2) * (f_l1(r_tb) ** 2) * dr_tb))
    vl_b_vals = {}
    for w_t in [0.0, 1e-4]:
        Dv = 0.0
        for i in range(48):
            e = e_b[i]
            rr = 1.0 - e * np.cos(eta_b)
            wt_e = (1.0 / np.pi) * rr * (np.pi / 96)
            M_a = eta_b - e * np.sin(eta_b)
            psi = 2.0 * np.arctan2(np.sqrt(1.0 + e) * np.sin(0.5 * eta_b), np.sqrt(1.0 - e) * np.cos(0.5 * eta_b))
            c_k = np.cos(ks_b[:, None] * M_a[None, :] - (psi - M_a)[None, :]) @ (wt_e * f_l1(rr))
            Om = ks_b + 1.0
            wd = np.where(ks_b + 1 == 0, 1.0, 0.0) if w_t == 0.0 else (w_t**2) / (w_t**2 + Om**2)
            Dv += (1.0 / (2.0 * np.pi**2)) * w_Lb[i] * (2.0 * np.pi) * float(np.sum(wd * (c_k**2)))
        vl_b_vals[w_t] = tf_l1 - Dv
    st_diff = abs(vl_b_vals[0.0] - vl_b_vals[1e-4])

    q_errs = []
    for M in [6, 8, 12, 16]:
        u = M + 0.5
        Ng_m = 650 if M <= 8 else (850 if M == 12 else 1050)
        x_q = np.linspace(-7.0, np.log(12.0 * u**2), Ng_m)
        dx_q = x_q[1] - x_q[0]
        r_q = np.exp(x_q)
        fv = f_l1(r_q / (u**2))
        spec_q = {l: solve_radial_all(x_q, dx_q, r_q, -1.0 / r_q, l, 1.0) for l in range(M + 1)}
        q0 = 0.0
        for l1 in range(M):
            ev1, vc1 = spec_q[l1]
            no1 = M - l1
            for l2 in [l1 - 1, l1 + 1]:
                if l2 < 0 or l2 > M:
                    continue
                c3j = three_j_zero_sq(l1, 1, l2)
                ev2, vc2 = spec_q[l2]
                no2 = max(0, M - l2)
                ov = vc2[:, no2:].T @ (fv[:, None] * vc1[:, :no1])
                dE = ev2[no2:, None] - ev1[None, :no1]
                q0 += ((1.0 / np.pi) * (2 * l1 + 1) * (2 * l2 + 1) * c3j) * float(np.sum((ov**2) / dE))
        q_errs.append((M, u, q0 / (u**5), (q0 / (u**5) - vl_b_vals[0.0]) / vl_b_vals[0.0]))
    print(f"\n8B. Bohr l=1 static limit (w=0 vs 1e-4 diff={st_diff:.2e}, zero-mode={tf_l1-vl_b_vals[0.0]:.6f}) & Quantum Lindhard -> Vlasov:")
    for M, u, qv, re in q_errs:
        print(f"    M={M:2d} (u={u:4.1f}): Q/u^5={qv:.8f} vs Vlasov={vl_b_vals[0.0]:.8f} (rel_err={re:+.3e}, err*u^2={re*u**2:+.3f})")
    assert st_diff < 1e-6 and abs(q_errs[-1][3]) < 7e-3 and abs(q_errs[-1][3]) < abs(q_errs[0][3]) / 3.5

    # 8C: Direct non-perturbative 3D Vlasov-RPA trace on Neutral Bohr & Universal Neutral TF atoms
    print("\n8C. Direct non-perturbative 3D Vlasov-RPA trace (extended box, Bessel LDA + UV p-tail):")
    ut_l, wt_l = leggauss(240)
    th_l = 0.25 * np.pi * (ut_l + 1.0)
    r_bl = R_b * (np.sin(th_l) ** 2)
    wx_bl = (2.0 * R_b * np.sin(th_l) * np.cos(th_l) * (0.25 * np.pi * wt_l)) / r_bl

    t1 = time.time()
    c_b, t_b, tot_b, wl_b = eval_vlasov_rpa_atom(
        W_b, kF_b, np.log(a_b), u_b, -9.5, np.log(R_b) + 1.5, r_bl, wx_bl,
        N_b=110, N_sh=150, N_L=36, l_max=14, N_w=18, w_scale=0.45,
    )
    print(f"  Neutral Bohr atom (u=(3/2)^(1/3), N=1): sum(l<=14)={c_b:+.7f}, tail={t_b:+.7f}, C_C^{{Bohr,Vl-RPA}}={tot_b:+.7f} ({time.time()-t1:.1f}s)")
    print(f"    leading shells: l=0:{wl_b[0]:+.6f}, l=1:{wl_b[1]:+.6f}, l=2:{wl_b[2]:+.6f}, l=3:{wl_b[3]:+.6f}, l=14:{wl_b[14]:+.7f}")

    t1 = time.time()
    c_tf1, t_tf1, tot_tf1, _ = eval_vlasov_rpa_atom(
        W_tf, kF_tf, x_star_tf, L_max_tf, -9.5, 5.5, r_tf, wx_tf,
        N_b=90, N_sh=130, N_L=40, l_max=12, N_w=16, w_scale=0.45,
    )
    t_c1 = time.time() - t1
    t1 = time.time()
    c_tf2, t_tf2, tot_tf2, wl_tf = eval_vlasov_rpa_atom(
        W_tf, kF_tf, x_star_tf, L_max_tf, -10.0, 6.0, r_tf, wx_tf,
        N_b=116, N_sh=156, N_L=48, l_max=15, N_w=18, w_scale=0.45,
    )
    t_c2 = time.time() - t1
    tf_spread = abs(tot_tf2 - tot_tf1) / abs(tot_tf2)
    print(f"  Universal Neutral TF atom (coarse Nb=90, NL=40,l<=12): C_C={tot_tf1:+.7f} ({t_c1:.1f}s)")
    print(f"  Universal Neutral TF atom (fine   Nb=116,NL=48,l<=15): sum={c_tf2:+.7f}, tail={t_tf2:+.7f}, C_C^{{TF,Vl-RPA}}={tot_tf2:+.7f} ({t_c2:.1f}s, rel_diff={tf_spread:.2e})")
    print(f"    leading shells: l=0:{wl_tf[0]:+.6f}, l=1:{wl_tf[1]:+.6f}, l=2:{wl_tf[2]:+.6f}, l=3:{wl_tf[3]:+.6f}, l=15:{wl_tf[15]:+.7f}")
    assert 0.0593 < tot_b < 0.0604
    assert 0.0420 < tot_tf2 < 0.0432 and tf_spread < 1e-2

    # 8D: Independent Quantum Radial RPA cross-check on uniform gas, Bohr atoms, and neutral TF atoms
    print("\n8D. Independent Quantum Radial RPA cross-check:")
    t1 = time.time()
    ec_u = eps_c_q_rpa_unif([1e-3, 1.0], 48, 40)
    c0_gb = ec_u[0] - ((1.0 - np.log(2.0)) / np.pi**2) * np.log(1e-3)
    print(f"  Uniform-gas Q-RPA: c0^RPA(r_s=1e-3)={c0_gb:+.6f} (-0.07110), eps_c^RPA(r_s=1)={ec_u[1]:+.6f} (-0.07880)")
    assert abs(c0_gb - (-0.0711)) < 4e-4 and abs(ec_u[1] - (-0.07880)) < 1e-4

    bohr_q = []
    for M in [2, 3, 4, 5]:
        N_M = M * (M + 1) * (2 * M + 1) // 3
        Z = float(N_M)
        u = M + 0.5
        rm = (2.0 * u**2 + 40.0 * u + 40.0) / Z
        _, _, _, dE = compute_quantum_rpa_single(
            Z, lambda r_, ZZ=Z: -ZZ / r_, {l: M - l for l in range(M)},
            -np.log(Z) - 7.5, np.log(rm) + 0.5, N_grid=240, N_b=100, l_max=12, N_w=18, w_scale=0.5 * Z,
        )
        bohr_q.append((M, N_M, dE / N_M))
    print("  Neutral Bohr Q-RPA dE_C/N: " + ", ".join(f"M={m}(N={n}):{v:+.5f}" for m, n, v in bohr_q) + f"  -> Vl-RPA {tot_b:+.5f}")
    assert bohr_q[-1][2] > bohr_q[0][2] and 0.054 < bohr_q[-1][2] < tot_b

    tf_q = []
    for Z in [18, 36, 54, 86, 118, 168, 290]:
        xm_z, xM_z = -np.log(Z) - 7.5, np.log(28.0)
        Ng_z = 240 if Z <= 118 else 300
        Nb_z = 100 if Z <= 118 else 125
        lm_z = 12 if Z <= 118 else 15
        xz = np.linspace(xm_z, xM_z, Ng_z)
        dxz = xz[1] - xz[0]
        rz = np.exp(xz)
        vfz = lambda ra, ZZ=float(Z): -(ZZ / ra) * phi_tf((ZZ ** (1.0 / 3.0)) * ra / b_tf)
        vz = vfz(rz)
        st = []
        for l in range(16):
            ev, _ = solve_radial_all(xz, dxz, rz, vz, l, float(Z))
            for idx in range(min(22, len(ev))):
                if ev[idx] < 0.2:
                    st.append((float(ev[idx]), l, idx))
        st.sort(key=lambda s: s[0])
        occ = {}
        rem = float(Z)
        for E, l, idx in st:
            cap = 2.0 * (2 * l + 1)
            if rem >= cap - 1e-12:
                occ.setdefault(l, []).append((idx, 1.0))
                rem -= cap
                if rem < 1e-12:
                    break
            else:
                occ.setdefault(l, []).append((idx, rem / cap))
                break
        _, _, _, dE = compute_quantum_rpa_single(
            float(Z), vfz, occ, xm_z, xM_z, N_grid=Ng_z, N_b=Nb_z, l_max=lm_z, N_w=18, w_scale=0.5 * Z,
        )
        tf_q.append((Z, dE / Z))
    print(f"  Neutral TF   Q-RPA dE_C/Z (non-monotonic shell variation): " + ", ".join(f"Z={z}:{v:+.5f}" for z, v in tf_q) + f"  -> Vl-RPA {tot_tf2:+.5f} ({time.time()-t1:.1f}s)")
    assert tf_q[-1][1] > tf_q[0][1] and 0.0415 < tf_q[-1][1] < tot_tf2

    # 8E: Burke et al. (JCP 145, 054112, 2016) discrepancy audit (4.2-4.8 mHa gap vs Table III atomic RPA)
    print("\n8E. Burke et al. (JCP 145, 054112, 2016) comparison & 4.2-4.8 mHa discrepancy audit:")
    t_8e = time.time()
    x_tf_u = r_tf / b_tf
    f_tf_u = (phi_tf(x_tf_u) / x_tf_u) ** 1.5
    I2_tf = float(np.sum((x_tf_u**3) * f_tf_u * np.log(f_tf_u) * wx_tf))
    c0_gb_ex = (1.0 - np.log(2.0)) / (np.pi**2)
    Ac_ex = 2.0 * c0_gb_ex / 3.0
    ec_hd = eps_c_q_rpa_unif([1e-5], 64, 56)[0]
    c1_rpa_exact = float(-(ec_hd - c0_gb_ex * np.log(1e-5)))
    Bc_lda_ex = (c0_gb_ex / 3.0) * (np.log(3.0 * b_tf**3) - I2_tf) - 0.04664
    Bc_lda_rpa_burke = (c0_gb_ex / 3.0) * (np.log(3.0 * b_tf**3) - I2_tf) - 0.07082
    Bc_lda_rpa_exact = (c0_gb_ex / 3.0) * (np.log(3.0 * b_tf**3) - I2_tf) - c1_rpa_exact
    Bc_vl_burke = Bc_lda_rpa_burke + tot_tf2
    Bc_vl_exact = Bc_lda_rpa_exact + tot_tf2
    dBc_rpa_ae = 0.0181 - Bc_lda_rpa_burke
    dBc_rpa_nob = 0.0187 - Bc_lda_rpa_burke
    print(f"  Exact UEG high-density c1^RPA (r_s=1e-5) = {c1_rpa_exact:.6f} (vs Burke et al. 0.07082); I2={I2_tf:.6f}")
    print(f"  B_C^LDA={Bc_lda_ex*1e3:+.2f} mHa, B_C^LDA-RPA={Bc_lda_rpa_burke*1e3:+.2f} mHa (Burke c1) / {Bc_lda_rpa_exact*1e3:+.2f} mHa (exact c1)")
    print(f"  C_C^{{TF,Vl-RPA}}={tot_tf2*1e3:+.2f} mHa => B_C^{{TF,Vl-RPA}}={Bc_vl_burke*1e3:+.2f} mHa (Burke c1) / {Bc_vl_exact*1e3:+.2f} mHa (exact c1)")
    print(f"  Discrepancy vs Burke Table III atomic RPA (B_C=18.1-18.7 mHa, Delta B_C={dBc_rpa_ae*1e3:.2f}-{dBc_rpa_nob*1e3:.2f} mHa):")
    print(f"    Gap = {(dBc_rpa_ae-tot_tf2)*1e3:.2f}-{(dBc_rpa_nob-tot_tf2)*1e3:.2f} mHa (Burke c1) / {(0.0181-Bc_vl_exact)*1e3:.2f}-{(0.0187-Bc_vl_exact)*1e3:.2f} mHa (exact c1), exceeding their <=1.5 mHa extrap error.")

    # Direct KLI exact-exchange Q-RPA on noble gases Z=10..86 vs Burke et al. Tables I-II (LEXX)
    burke_rpa_nob = {10: -0.0601, 18: -0.0615, 36: -0.0719, 54: -0.0759, 86: -0.0839}
    kli_rows = []
    for nH, Z in [(2, 10), (3, 18), (4, 36), (5, 54), (6, 86)]:
        xk, dxk, rk, occ_k, n_k, _, _ = solve_scf_neutral_or_ion(
            Z, Z, b_tf, phi_tf, N_grid=900, l_max_cap=8, max_iter=50, T_smear=0.001
        )
        v_eff_k = -Z / rk + compute_hartree_radial(xk, dxk, rk, n_k) - ((3.0 / np.pi) ** (1.0 / 3.0)) * (np.maximum(n_k, 0.0) ** (1.0 / 3.0))
        kli_res = 1.0
        for _ in range(45):
            n_cur = np.zeros_like(rk)
            for _, _, _, P, w in occ_k:
                n_cur += (w / (4.0 * np.pi)) * (P**2) / (rk**2)
            v_new = -Z / rk + compute_hartree_radial(xk, dxk, rk, n_cur) + compute_kli_potential_radial(xk, dxk, rk, occ_k)
            v_eff_k = 0.7 * v_eff_k + 0.3 * v_new
            st_k = []
            for l in range(6):
                ch = solve_radial_lapack(xk, dxk, rk, v_eff_k, l, float(Z), -0.6 * Z**2 - 2.0, E_max=-1e-6)
                if ch:
                    st_k.extend(ch)
            st_k.sort(key=lambda s: s[0])
            occ_new = fill_states_fermi(st_k, float(Z), T_smear=0.0)
            n_new = np.zeros_like(rk)
            for _, _, _, P, w in occ_new:
                n_new += (w / (4.0 * np.pi)) * (P**2) / (rk**2)
            occ_k = occ_new
            kli_res = float(np.sum(4.0 * np.pi * (rk**3) * np.abs(n_new - n_cur)) * dxk / Z)
            if kli_res < 1e-5:
                break
        assert kli_res < 1e-5, f"KLI SCF did not converge for Z={Z}: res={kli_res}"

        def _vfn_k(ra, xs_=xk, vs_=v_eff_k, Z_=float(Z)):
            lx = np.log(ra)
            out = np.interp(lx, xs_, vs_)
            return np.where(lx < xs_[0], -Z_ / ra, np.where(lx > xs_[-1], -1.0 / ra, out))

        xm_z, xM_z = -np.log(Z) - 7.5, np.log(28.0)
        xz = np.linspace(xm_z, xM_z, 260)
        dxz = xz[1] - xz[0]
        rz = np.exp(xz)
        vz = _vfn_k(rz)
        st = []
        for l in range(8):
            ev, _ = solve_radial_all(xz, dxz, rz, vz, l, float(Z))
            for idx in range(min(14, len(ev))):
                if ev[idx] < -1e-5:
                    st.append((float(ev[idx]), l, idx))
        st.sort(key=lambda s: s[0])
        occ = {}
        rem = float(Z)
        for _, l, idx in st:
            cap = 2.0 * (2 * l + 1)
            if rem >= cap - 1e-12:
                occ.setdefault(l, []).append((idx, 1.0))
                rem -= cap
                if rem < 1e-12:
                    break
            else:
                occ.setdefault(l, []).append((idx, rem / cap))
                break
        _, Etot, Elda, dE = compute_quantum_rpa_single(
            float(Z), _vfn_k, occ, xm_z, xM_z, N_grid=260, N_b=100, l_max=12, N_w=18, w_scale=0.5 * Z
        )
        kli_rows.append((nH, Z, Etot / Z, Elda / Z, dE / Z, Etot / Z + Ac_ex * np.log(Z)))
        if Z == 86:
            # Converged grid/basis check for Rn (Z=86): (Ng=400, Nb=160, l_max=18, N_w=24, r_max=40)
            xm_f, xM_f = -np.log(86.0) - 7.5, np.log(40.0)
            xz_f = np.linspace(xm_f, xM_f, 400)
            dxz_f = xz_f[1] - xz_f[0]
            rz_f = np.exp(xz_f)
            vz_f = _vfn_k(rz_f)
            st_f = []
            for l in range(8):
                ev_f, _ = solve_radial_all(xz_f, dxz_f, rz_f, vz_f, l, 86.0)
                for idx in range(min(14, len(ev_f))):
                    if ev_f[idx] < -1e-5:
                        st_f.append((float(ev_f[idx]), l, idx))
            st_f.sort(key=lambda s: s[0])
            occ_f, rem_f = {}, 86.0
            for _, l, idx in st_f:
                cap = 2.0 * (2 * l + 1)
                if rem_f >= cap - 1e-12:
                    occ_f.setdefault(l, []).append((idx, 1.0))
                    rem_f -= cap
                    if rem_f < 1e-12:
                        break
                else:
                    occ_f.setdefault(l, []).append((idx, rem_f / cap))
                    break
            _, Etot_rn_f, _, dE_rn_f = compute_quantum_rpa_single(
                86.0, _vfn_k, occ_f, xm_f, xM_f, N_grid=400, N_b=160, l_max=18, N_w=24, w_scale=0.5 * 86.0
            )
            rn_fine = (Etot_rn_f / 86.0, dE_rn_f / 86.0)
    print("  KLI exact-exchange Q-RPA vs Burke et al. Tables I-II (LEXX):")
    for nH, Z, er, el, de, eac in kli_rows:
        br = burke_rpa_nob[Z]
        print(f"    Z={Z:2d} (nH={nH}): E_RPA/Z={er*1e3:+7.2f} vs Burke {br*1e3:+6.1f} (diff={(er-br)*1e3:+5.2f} mHa), dE_C/Z={de*1e3:+6.2f}, e_ac={eac*1e3:+6.2f} mHa")
    print(f"    Rn finer check (400,160,18,24,rmax=40): E_RPA/Z={rn_fine[0]*1e3:+7.2f} vs Burke {burke_rpa_nob[86]*1e3:+6.1f} (diff={(rn_fine[0]-burke_rpa_nob[86])*1e3:+5.2f} mHa), dE_C/Z={rn_fine[1]*1e3:+6.2f} mHa")
    inv_k36 = np.array([1.0 / r[0] for r in kli_rows[1:]])
    Xk36 = np.column_stack([np.ones_like(inv_k36), inv_k36])
    bk36 = float(np.linalg.lstsq(Xk36, [r[5] for r in kli_rows[1:]], rcond=None)[0][0])
    dk36 = float(np.linalg.lstsq(Xk36, [r[4] for r in kli_rows[1:]], rcond=None)[0][0])
    print(f"    KLI nH=3..6 linear 1/nH extrap: B_C^RPA={bk36*1e3:+.2f} mHa (vs Burke +18.7 mHa), dE_C/Z={dk36*1e3:+.2f} mHa")
    assert kli_rows[-1][2] < burke_rpa_nob[86] - 0.0010 and rn_fine[0] < burke_rpa_nob[86] - 0.0010 and bk36 < 0.0165

    # Extended SCF (Hartree + xLDA) Q-RPA Z=18..290 demonstrating concave-down 1/nH curvature
    scf_q = []
    z290_fine_de = None
    for nH, Z in [(3, 18), (4, 36), (5, 54), (6, 86), (7, 118), (8, 168), (10, 290)]:
        xs, dxs, rs, _, n_s, _, _ = solve_scf_neutral_or_ion(
            Z, Z, b_tf, phi_tf, N_grid=1200, l_max_cap=16, max_iter=60, T_smear=0.001
        )
        v_eff_s = -Z / rs + compute_hartree_radial(xs, dxs, rs, n_s) - ((3.0 / np.pi) ** (1.0 / 3.0)) * (np.maximum(n_s, 0.0) ** (1.0 / 3.0))

        def _vfn_s(ra, xs_=xs, vs_=v_eff_s, Z_=float(Z)):
            lx = np.log(ra)
            out = np.interp(lx, xs_, vs_)
            return np.where(lx < xs_[0], -Z_ / ra, np.where(lx > xs_[-1], 0.0, out))

        xm_z, xM_z = -np.log(Z) - 7.5, np.log(28.0)
        Ng_z = 260 if Z <= 118 else 300
        Nb_z = 100 if Z <= 118 else 125
        lm_z = 12 if Z <= 118 else 15
        xz = np.linspace(xm_z, xM_z, Ng_z)
        dxz = xz[1] - xz[0]
        rz = np.exp(xz)
        vz = _vfn_s(rz)
        st = []
        for l in range(16):
            ev, _ = solve_radial_all(xz, dxz, rz, vz, l, float(Z))
            for idx in range(min(20, len(ev))):
                if ev[idx] < -1e-6:
                    st.append((float(ev[idx]), l, idx))
        st.sort(key=lambda s: s[0])
        occ = {}
        rem = float(Z)
        for _, l, idx in st:
            cap = 2.0 * (2 * l + 1)
            if rem >= cap - 1e-12:
                occ.setdefault(l, []).append((idx, 1.0))
                rem -= cap
                if rem < 1e-12:
                    break
            else:
                occ.setdefault(l, []).append((idx, rem / cap))
                break
        _, Etot, Elda, dE = compute_quantum_rpa_single(
            float(Z), _vfn_s, occ, xm_z, xM_z, N_grid=Ng_z, N_b=Nb_z, l_max=lm_z, N_w=18, w_scale=0.5 * Z
        )
        scf_q.append((nH, Z, Etot / Z, Elda / Z, dE / Z, Etot / Z + Ac_ex * np.log(Z), Elda / Z + Ac_ex * np.log(Z)))
        if Z == 290:
            # Finer grid/basis check for Z=290 SCF Q-RPA: (Ng=360, Nb=150, l_max=18, N_w=22)
            xz_f = np.linspace(xm_z, xM_z, 360)
            dxz_f = xz_f[1] - xz_f[0]
            rz_f = np.exp(xz_f)
            vz_f = _vfn_s(rz_f)
            st_f = []
            for l in range(16):
                ev_f, _ = solve_radial_all(xz_f, dxz_f, rz_f, vz_f, l, 290.0)
                for idx in range(min(20, len(ev_f))):
                    if ev_f[idx] < -1e-6:
                        st_f.append((float(ev_f[idx]), l, idx))
            st_f.sort(key=lambda s: s[0])
            occ_f, rem_f = {}, 290.0
            for _, l, idx in st_f:
                cap = 2.0 * (2 * l + 1)
                if rem_f >= cap - 1e-12:
                    occ_f.setdefault(l, []).append((idx, 1.0))
                    rem_f -= cap
                    if rem_f < 1e-12:
                        break
                else:
                    occ_f.setdefault(l, []).append((idx, rem_f / cap))
                    break
            _, _, _, dE_290_f = compute_quantum_rpa_single(
                290.0, _vfn_s, occ_f, xm_z, xM_z, N_grid=360, N_b=150, l_max=18, N_w=22, w_scale=0.5 * 290.0
            )
            z290_fine_de = dE_290_f / 290.0
    print("  SCF (Hartree+xLDA) Q-RPA Z=18..290 (concave-down 1/nH curvature test):")
    print("    dE_C/Z: " + ", ".join(f"Z={z}(nH={n}):{de*1e3:+.2f}" for n, z, _, _, de, _, _ in scf_q) + f" mHa (Z=290 finer (360,150,18,22): {z290_fine_de*1e3:+.2f} mHa) -> Vl-RPA {tot_tf2*1e3:+.2f} mHa")
    ev_pairs = [("nH=4,6 (36,86)", [1, 3]), ("nH=6,8 (86,168)", [3, 5]), ("nH=8,10 (168,290)", [5, 6])]
    ex_de_list = []
    for lbl, idxs in ev_pairs:
        sub = [scf_q[i] for i in idxs]
        inv_n = np.array([1.0 / r[0] for r in sub])
        Xn = np.column_stack([np.ones_like(inv_n), inv_n])
        b_r = float(np.linalg.lstsq(Xn, [r[5] for r in sub], rcond=None)[0][0])
        b_l = float(np.linalg.lstsq(Xn, [r[6] for r in sub], rcond=None)[0][0])
        c_d = float(np.linalg.lstsq(Xn, [r[4] for r in sub], rcond=None)[0][0])
        ex_de_list.append(c_d)
        print(f"    Even-row 1/nH extrap {lbl:18s}: B_C^RPA={b_r*1e3:+6.2f}, B_C^LDA-RPA={b_l*1e3:+6.2f}, dE_C/Z={c_d*1e3:+6.2f} mHa")
    print(f"  8E elapsed: {time.time() - t_8e:.1f} s")
    assert ex_de_list[2] < ex_de_list[1] < ex_de_list[0] and 0.0415 < scf_q[-1][4] < tot_tf2 and 0.0415 < z290_fine_de < tot_tf2

    print(f"Module 8 elapsed: {time.time() - t0:.2f} s\n")

def _detect_workers(max_cap=4):
    env_w = os.environ.get("VERIFY_WORKERS")
    if env_w is not None:
        try:
            return max(1, min(max_cap, int(env_w)))
        except ValueError:
            return 1
    cpus = os.cpu_count() or 1
    try:
        with open("/sys/fs/cgroup/cpu.max") as fh:
            parts = fh.read().split()
            if len(parts) == 2 and parts[0] != "max":
                cpus = min(cpus, max(1, int(float(parts[0]) / float(parts[1]))))
    except OSError:
        pass
    return max(1, min(max_cap, cpus))


def _capture_call(fn, *args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        res = fn(*args)
    return buf.getvalue(), res


def _worker_group_14():
    out1, bohr_dE_map = _capture_call(run_module_1)
    b_tf, _, phi_tf = solve_tf_universal()
    out4, _ = _capture_call(run_module_4, b_tf, phi_tf, bohr_dE_map)
    return {1: out1, 4: out4}


def _worker_group_2():
    out2, _ = _capture_call(run_module_2)
    return {2: out2}


def _worker_group_3567():
    out3, _ = _capture_call(run_module_3)
    out5, _ = _capture_call(run_module_5)
    out6, _ = _capture_call(run_module_6)
    out7, _ = _capture_call(run_module_7)
    return {3: out3, 5: out5, 6: out6, 7: out7}


def _worker_group_8():
    out8, _ = _capture_call(run_module_8)
    return {8: out8}


def main():
    t_all = time.time()
    n_workers = _detect_workers(4)
    if n_workers > 1:
        try:
            ctx = multiprocessing.get_context("spawn")
            with concurrent.futures.ProcessPoolExecutor(max_workers=n_workers, mp_context=ctx) as pool:
                futs = [
                    pool.submit(_worker_group_8),
                    pool.submit(_worker_group_14),
                    pool.submit(_worker_group_2),
                    pool.submit(_worker_group_3567),
                ]
                outputs = {}
                for fut in futs:
                    outputs.update(fut.result())
            for k in range(1, 9):
                print(outputs[k], end="")
            print("=" * 78)
            print(f"ALL MODULES PASSED CLEANLY! Total runtime: {time.time() - t_all:.2f} s")
            print("=" * 78)
            return
        except (OSError, PermissionError, RuntimeError):
            pass

    bohr_dE_map = run_module_1()
    b_tf, phi_tf = run_module_2()
    run_module_3()
    run_module_4(b_tf, phi_tf, bohr_dE_map)
    run_module_5()
    run_module_6()
    run_module_7()
    run_module_8()
    print("=" * 78)
    print(f"ALL MODULES PASSED CLEANLY! Total runtime: {time.time() - t_all:.2f} s")
    print("=" * 78)


if __name__ == "__main__":
    main()
