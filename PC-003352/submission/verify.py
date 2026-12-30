#!/usr/bin/env python3
"""
Standalone verification script for Physics Commons problem PC-3352 (PC-003352):
"Sharp Bose-polaron peaks at strong coupling in three-dimensional atomic condensates"

Uses Python 3 standard library, numpy, and scipy ONLY (no network access).
Reproduces every claimed numerical result, verifies all analytical benchmarks,
internal consistency identities, potential universality, contour-angle invariance,
and sharpness boundaries across Regimes I, II, III and real ultracold mixtures.
"""
import time
import warnings
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy import linalg, optimize
from scipy.fft import dst
from scipy.integrate import quad


# =============================================================================
# 1. PILLAR 1: Static & Real-Time 3D Self-Stabilized Modified GPE
#    Units: k_n = (6 pi^2 n)^(1/3) = 1, E_n = hbar^2 k_n^2 / (4 m_r) = 1, t_n = 1
# =============================================================================

def bogoliubov_squeezing_factor(eta_m):
    """Exact analytic integral I(eta_m) = 4 int_0^inf sqrt(u + 2/eta_m)/(u + 2)^2 du."""
    b = 2.0 / eta_m
    val, _ = quad(lambda u: 4.0 * np.sqrt(u + b) / (u + 2.0) ** 2, 0.0, np.inf, limit=200)
    return val


def pt_a_inv_continuum(lam, r0):
    N = 3000
    y_max = 25.0
    dy = y_max / N
    c = lam * (lam + 1.0)
    u, du = 0.0, 1.0
    for i in range(N):
        y = i * dy
        s1 = 1.0 / np.cosh(y) ** 2
        s2 = 1.0 / np.cosh(y + 0.5 * dy) ** 2
        s4 = 1.0 / np.cosh(y + dy) ** 2
        k1u, k1v = du, -c * s1 * u
        k2u, k2v = du + 0.5 * dy * k1v, -c * s2 * (u + 0.5 * dy * k1u)
        k3u, k3v = du + 0.5 * dy * k2v, -c * s2 * (u + 0.5 * dy * k2u)
        k4u, k4v = du + dy * k3v, -c * s4 * (u + dy * k3u)
        u += (dy / 6.0) * (k1u + 2 * k2u + 2 * k3u + k4u)
        du += (dy / 6.0) * (k1v + 2 * k2v + 2 * k3v + k4v)
    return (du / (y_max * du - u)) / r0


def find_pt_lambda_continuum(a_inv_target, r0):
    if abs(a_inv_target) < 1e-14:
        return 1.0
    lo = 0.002 if a_inv_target < 0 else 1.0
    hi = 1.0 if a_inv_target < 0 else 1.995
    return optimize.brentq(lambda l: pt_a_inv_continuum(l, r0) - a_inv_target, lo, hi, xtol=1e-11)


def pt_a_inv_discrete(lam, r0, dr):
    n_steps = max(40, int(np.ceil(25.0 * r0 / dr)))
    c = lam * (lam + 1.0) * (dr / r0) ** 2
    u_prev, u_curr = 0.0, dr
    for j in range(1, n_steps):
        sech2 = 1.0 / np.cosh(min(j * dr / r0, 50.0)) ** 2
        u_next = (2.0 - c * sech2) * u_curr - u_prev
        u_prev, u_curr = u_curr, u_next
    r_end = n_steps * dr
    slope = (u_curr - u_prev) / dr
    return slope / (r_end * slope - u_curr)


def find_pt_lambda_discrete(a_inv_target, r0, dr):
    lam_u = optimize.brentq(lambda l: pt_a_inv_discrete(l, r0, dr), 0.7, 1.3, xtol=1e-12)
    if abs(a_inv_target) < 1e-14:
        return lam_u
    if a_inv_target < 0:
        return optimize.brentq(lambda l: pt_a_inv_discrete(l, r0, dr) - a_inv_target, 0.002, lam_u, xtol=1e-12)
    return optimize.brentq(lambda l: pt_a_inv_discrete(l, r0, dr) - a_inv_target, lam_u, 1.98, xtol=1e-12)


def exact_filon_sine_transform(x, y, q_arr):
    """Exact piecewise-linear Filon quadrature for int y(x) sin(q x) dx."""
    dx = np.diff(x)
    m = np.diff(y) / dx
    out = np.empty(len(q_arr), dtype=np.float64)
    small = q_arr * x[-1] < 1e-3
    if np.any(small):
        qs = q_arr[small][:, None]
        out[small] = np.trapezoid(y[None, :] * np.sin(qs * x[None, :]), x, axis=1)
    big = ~small
    if np.any(big):
        qb = q_arr[big][:, None]
        dm = np.empty_like(x)
        dm[0] = -m[0]
        dm[1:-1] = m[:-1] - m[1:]
        dm[-1] = m[-1]
        term1 = (y[0] * np.cos(qb[:, 0] * x[0]) - y[-1] * np.cos(qb[:, 0] * x[-1])) / qb[:, 0]
        term2 = (np.sin(qb * x[None, :]) @ dm) / (qb[:, 0] ** 2)
        out[big] = term1 + term2
    return out


def solve_static_gpe(a_inv, a_B, alpha=1.0, r0=0.03, N=520, x_max=40.0):
    """Solve static modified GPE on scale-matched sinh grid x(s) = x0 sinh(gamma s)."""
    eta_m = alpha / (1.0 + alpha)
    n0 = 1.0 / (6.0 * np.pi ** 2)
    xi_bar = np.sqrt(3.0 * np.pi / (4.0 * eta_m * a_B))
    E_xibar = (1.0 / (3.0 * np.pi ** 2)) * xi_bar
    N_xibar = (1.0 / (6.0 * np.pi ** 2)) * xi_bar ** 3

    lam = find_pt_lambda_continuum(a_inv, r0)
    x0 = r0 / xi_bar
    gamma = np.arcsinh(x_max / x0)

    ds = 1.0 / N
    s = np.linspace(0.0, 1.0, N + 1)
    x = x0 * np.sinh(gamma * s)
    xp = x0 * gamma * np.cosh(gamma * s)
    xpp = x0 * (gamma ** 2) * np.sinh(gamma * s)

    xi_in, xp_in, xpp_in = x[1:-1], xp[1:-1], xpp[1:-1]
    M = N - 1
    c_main = 2.0 / (xp_in ** 2 * ds ** 2)
    c_plus = -1.0 / (xp_in ** 2 * ds ** 2) + xpp_in / (2.0 * xp_in ** 3 * ds)
    c_minus = -1.0 / (xp_in ** 2 * ds ** 2) - xpp_in / (2.0 * xp_in ** 3 * ds)

    V_tilde = -lam * (lam + 1.0) / (x0 ** 2 * np.cosh(np.minimum(xi_in / x0, 50.0)) ** 2)
    bc_right = x[-1]
    u = xi_in.copy()

    n_ramp = 8 if a_inv > -0.3 else 4
    ab = np.zeros((3, M))
    ab[0, 1:] = c_plus[:-1]
    ab[2, :-1] = c_minus[1:]
    for ir in range(1, n_ramp + 1):
        V_cur = (ir / n_ramp) * V_tilde
        for _ in range(35):
            phi = u / xi_in
            F = c_main * u + (V_cur + phi ** 2 - 1.0) * u
            F[1:] += c_minus[1:] * u[:-1]
            F[:-1] += c_plus[:-1] * u[1:]
            F[-1] += c_plus[-1] * bc_right
            if np.max(np.abs(F)) < 1e-10:
                break
            ab[1, :] = c_main + V_cur + 3.0 * phi ** 2 - 1.0
            du = linalg.solve_banded((1, 1), ab, -F, overwrite_ab=False, overwrite_b=True)
            step = 1.0
            while step > 1e-4:
                un = u + step * du
                if np.all(un > 0.99 * xi_in):
                    u = un
                    break
                step *= 0.5
            else:
                u = np.maximum(u + 0.05 * du, xi_in)

    phi_full = np.empty(N + 1)
    phi_full[1:-1] = u / xi_in
    phi_full[-1] = 1.0
    phi_full[0] = (phi_full[1] * x[2] ** 2 - phi_full[2] * x[1] ** 2) / (x[2] ** 2 - x[1] ** 2)

    w_int = 4.0 * np.pi * (x ** 2) * xp * ds
    w_int[0] *= 0.5
    w_int[-1] *= 0.5

    dE_virial = -0.5 * E_xibar * np.sum(w_int * (phi_full ** 4 - 1.0))
    dphi_dx = np.gradient(phi_full, ds, edge_order=2) / xp
    V_full = -lam * (lam + 1.0) / (x0 ** 2 * np.cosh(np.minimum(x / x0, 50.0)) ** 2)
    dE_func = E_xibar * np.sum(w_int * (dphi_dx ** 2 + V_full * phi_full ** 2 + 0.5 * (phi_full ** 2 - 1.0) ** 2))
    dN = N_xibar * np.sum(w_int * (phi_full ** 2 - 1.0))
    lnZ_bare = -N_xibar * np.sum(w_int * (phi_full - 1.0) ** 2)

    tq, wq = leggauss(180)
    q_max = max(80.0, 25.0 / x0)
    u_q = 0.5 * np.log(1.0 + q_max) * (tq + 1.0)
    q = np.exp(u_q) - 1.0
    dq = np.exp(u_q) * 0.5 * np.log(1.0 + q_max) * wq

    dphi_q = (4.0 * np.pi / np.maximum(q, 1e-14)) * exact_filon_sine_transform(x, x * (phi_full - 1.0), q)
    lnZ_bare_k = -N_xibar * np.sum((q ** 2 * dq / (2.0 * np.pi ** 2)) * (dphi_q ** 2))
    W_inv = np.sqrt(q ** 2 + 2.0 / eta_m) / np.maximum(q, 1e-14)
    lnZ_Bog = -N_xibar * np.sum((q ** 2 * dq / (2.0 * np.pi ** 2)) * W_inv * (dphi_q ** 2))

    return {
        "E_En": dE_virial,
        "E_func_En": dE_func,
        "dN": dN,
        "lnZ_GP": lnZ_bare,
        "lnZ_GP_kcheck": lnZ_bare_k,
        "Z_GP": np.exp(lnZ_bare),
        "lnZ_BogGP": lnZ_Bog,
        "Z_BogGP": np.exp(lnZ_Bog),
        "n0_ratio": phi_full[0] ** 2,
        "local_gas_param": n0 * (phi_full[0] ** 2) * (a_B ** 3),
        "xi_bar": xi_bar,
        "delta": 1.05 * r0 / xi_bar,
    }


def solve_static_gpe_gaussian_unitary(a_B, alpha=1.0, rg=0.04, N=520, x_max=40.0):
    """Unitary Gaussian potential static GPE cross-check for potential universality."""
    def gauss_a_inv(v0):
        N_rk, ymax = 2400, 8.0
        dy = ymax / N_rk
        u, du = 0.0, 1.0
        for i in range(N_rk):
            y = i * dy
            s1, s2, s4 = np.exp(-y ** 2), np.exp(-(y + 0.5 * dy) ** 2), np.exp(-(y + dy) ** 2)
            k1u, k1v = du, -v0 * s1 * u
            k2u, k2v = du + 0.5 * dy * k1v, -v0 * s2 * (u + 0.5 * dy * k1u)
            k3u, k3v = du + 0.5 * dy * k2v, -v0 * s2 * (u + 0.5 * dy * k2u)
            k4u, k4v = du + dy * k3v, -v0 * s4 * (u + dy * k3u)
            u += (dy / 6.0) * (k1u + 2 * k2u + 2 * k3u + k4u)
            du += (dy / 6.0) * (k1v + 2 * k2v + 2 * k3v + k4v)
        return du / (ymax * du - u)

    v0_u = optimize.brentq(gauss_a_inv, 2.0, 3.5, xtol=1e-11)
    N_rk, ymax = 2400, 8.0
    dy = ymax / N_rk
    ys = np.linspace(0, ymax, N_rk + 1)
    us = np.zeros(N_rk + 1)
    u, du = 0.0, 1.0
    for i in range(N_rk):
        y = i * dy
        s1, s2, s4 = np.exp(-y ** 2), np.exp(-(y + 0.5 * dy) ** 2), np.exp(-(y + dy) ** 2)
        k1u, k1v = du, -v0_u * s1 * u
        k2u, k2v = du + 0.5 * dy * k1v, -v0_u * s2 * (u + 0.5 * dy * k1u)
        k3u, k3v = du + 0.5 * dy * k2v, -v0_u * s2 * (u + 0.5 * dy * k2u)
        k4u, k4v = du + dy * k3v, -v0_u * s4 * (u + dy * k3u)
        u += (dy / 6.0) * (k1u + 2 * k2u + 2 * k3u + k4u)
        du += (dy / 6.0) * (k1v + 2 * k2v + 2 * k3v + k4v)
        us[i + 1] = u
    us /= us[-1]
    R_gauss = rg / (np.trapezoid(us[1:] ** 4 / ys[1:] ** 2, ys[1:]) + 1.0 / ymax)

    eta_m = alpha / (1.0 + alpha)
    xi_bar = np.sqrt(3.0 * np.pi / (4.0 * eta_m * a_B))
    E_xibar = (1.0 / (3.0 * np.pi ** 2)) * xi_bar
    N_xibar = (1.0 / (6.0 * np.pi ** 2)) * xi_bar ** 3
    x0 = rg / xi_bar
    gamma = np.arcsinh(x_max / x0)
    ds = 1.0 / N
    s = np.linspace(0.0, 1.0, N + 1)
    x = x0 * np.sinh(gamma * s)
    xp = x0 * gamma * np.cosh(gamma * s)
    xpp = x0 * (gamma ** 2) * np.sinh(gamma * s)
    xi_in, xp_in, xpp_in = x[1:-1], xp[1:-1], xpp[1:-1]
    M = N - 1
    c_main = 2.0 / (xp_in ** 2 * ds ** 2)
    c_plus = -1.0 / (xp_in ** 2 * ds ** 2) + xpp_in / (2.0 * xp_in ** 3 * ds)
    c_minus = -1.0 / (xp_in ** 2 * ds ** 2) - xpp_in / (2.0 * xp_in ** 3 * ds)
    V_tilde = -(v0_u / x0 ** 2) * np.exp(-np.minimum((xi_in / x0) ** 2, 100.0))

    u = xi_in.copy()
    bc_right = x[-1]
    ab = np.zeros((3, M))
    ab[0, 1:] = c_plus[:-1]
    ab[2, :-1] = c_minus[1:]
    for ir in range(1, 9):
        V_cur = (ir / 8.0) * V_tilde
        for _ in range(35):
            phi = u / xi_in
            F = c_main * u + (V_cur + phi ** 2 - 1.0) * u
            F[1:] += c_minus[1:] * u[:-1]
            F[:-1] += c_plus[:-1] * u[1:]
            F[-1] += c_plus[-1] * bc_right
            if np.max(np.abs(F)) < 1e-10:
                break
            ab[1, :] = c_main + V_cur + 3.0 * phi ** 2 - 1.0
            du = linalg.solve_banded((1, 1), ab, -F, overwrite_ab=False, overwrite_b=True)
            step = 1.0
            while step > 1e-4:
                un = u + step * du
                if np.all(un > 0.99 * xi_in):
                    u = un
                    break
                step *= 0.5
    phi_full = np.empty(N + 1)
    phi_full[1:-1] = u / xi_in
    phi_full[-1] = 1.0
    phi_full[0] = (phi_full[1] * x[2] ** 2 - phi_full[2] * x[1] ** 2) / (x[2] ** 2 - x[1] ** 2)
    w_int = 4.0 * np.pi * (x ** 2) * xp * ds
    w_int[0] *= 0.5
    w_int[-1] *= 0.5
    dE = -0.5 * E_xibar * np.sum(w_int * (phi_full ** 4 - 1.0))
    tq, wq = leggauss(180)
    q_max = max(80.0, 25.0 / x0)
    u_q = 0.5 * np.log(1.0 + q_max) * (tq + 1.0)
    q = np.exp(u_q) - 1.0
    dq = np.exp(u_q) * 0.5 * np.log(1.0 + q_max) * wq
    dphi_q = (4.0 * np.pi / np.maximum(q, 1e-14)) * exact_filon_sine_transform(x, x * (phi_full - 1.0), q)
    W_inv = np.sqrt(q ** 2 + 2.0 / eta_m) / np.maximum(q, 1e-14)
    lnZ_Bog = -N_xibar * np.sum((q ** 2 * dq / (2.0 * np.pi ** 2)) * W_inv * (dphi_q ** 2))
    return {"R_eff": R_gauss, "E_En": dE, "Z_BogGP": np.exp(lnZ_Bog)}


def solve_static_gpe_repulsive_cavity(a_inv, a_B, alpha=1.0, N=450, x_max=40.0):
    """Hard-sphere repulsive-polaron cavity GPE: phi(r) = 0 for r <= a."""
    eta_m = alpha / (1.0 + alpha)
    xi_bar = np.sqrt(3.0 * np.pi / (4.0 * eta_m * a_B))
    E_xibar = (1.0 / (3.0 * np.pi ** 2)) * xi_bar
    N_xibar = (1.0 / (6.0 * np.pi ** 2)) * xi_bar ** 3
    x_a = (1.0 / a_inv) / xi_bar

    gamma = 5.0
    ds = 1.0 / N
    s = np.linspace(0.0, 1.0, N + 1)
    x = x_a + x_max * np.sinh(gamma * s) / np.sinh(gamma)
    xp = x_max * gamma * np.cosh(gamma * s) / np.sinh(gamma)
    xpp = x_max * (gamma ** 2) * np.sinh(gamma * s) / np.sinh(gamma)
    xi_in, xp_in, xpp_in = x[1:-1], xp[1:-1], xpp[1:-1]
    M = N - 1
    c_main = 2.0 / (xp_in ** 2 * ds ** 2)
    c_plus = -1.0 / (xp_in ** 2 * ds ** 2) + xpp_in / (2.0 * xp_in ** 3 * ds)
    c_minus = -1.0 / (xp_in ** 2 * ds ** 2) - xpp_in / (2.0 * xp_in ** 3 * ds)

    u = xi_in * np.tanh((xi_in - x_a) / np.sqrt(2.0))
    bc_right = x[-1]
    ab = np.zeros((3, M))
    ab[0, 1:] = c_plus[:-1]
    ab[2, :-1] = c_minus[1:]
    for _ in range(40):
        phi = u / xi_in
        F = c_main * u + (phi ** 2 - 1.0) * u
        F[1:] += c_minus[1:] * u[:-1]
        F[:-1] += c_plus[:-1] * u[1:]
        F[-1] += c_plus[-1] * bc_right
        if np.max(np.abs(F)) < 1e-11:
            break
        ab[1, :] = c_main + 3.0 * phi ** 2 - 1.0
        du = linalg.solve_banded((1, 1), ab, -F, overwrite_ab=False, overwrite_b=True)
        u = np.maximum(u + du, 1e-10)

    phi_full = np.empty(N + 1)
    phi_full[0] = 0.0
    phi_full[1:-1] = u / xi_in
    phi_full[-1] = 1.0
    x_cav = np.linspace(0.0, x_a, 35, endpoint=False)
    x_all = np.concatenate([x_cav, x])
    phi_all = np.concatenate([np.zeros_like(x_cav), phi_full])

    w_ext = 4.0 * np.pi * (x ** 2) * xp * ds
    w_ext[0] *= 0.5
    w_ext[-1] *= 0.5
    vol_cav = (4.0 * np.pi / 3.0) * x_a ** 3
    dphi_dx = np.gradient(phi_full, ds, edge_order=2) / xp
    dE_RP = E_xibar * (0.5 * vol_cav + np.sum(w_ext * (dphi_dx ** 2 + 0.5 * (phi_full ** 2 - 1.0) ** 2)))

    tq, wq = leggauss(180)
    q_max = max(80.0, 20.0 / max(x_a, 0.05))
    u_q = 0.5 * np.log(1.0 + q_max) * (tq + 1.0)
    q = np.exp(u_q) - 1.0
    dq = np.exp(u_q) * 0.5 * np.log(1.0 + q_max) * wq
    dphi_q = (4.0 * np.pi / np.maximum(q, 1e-14)) * exact_filon_sine_transform(x_all, x_all * (phi_all - 1.0), q)
    W_inv = np.sqrt(q ** 2 + 2.0 / eta_m) / np.maximum(q, 1e-14)
    lnZ_Bog = -N_xibar * np.sum((q ** 2 * dq / (2.0 * np.pi ** 2)) * W_inv * (dphi_q ** 2))
    return {"E_En": dE_RP, "Z_BogGP": np.exp(lnZ_Bog)}


def solve_tdgpe_quench(a_inv, a_B, alpha=1.0, r0=0.04, R_max=65.0, N_r=2200, t_max=16.0, dt=0.008):
    """Real-time 3D spherical self-stabilized TDGPE quench dynamics with exact DST Bogoliubov overlap."""
    eta_m = alpha / (1.0 + alpha)
    n0 = 1.0 / (6.0 * np.pi ** 2)
    mu = (8.0 / (3.0 * np.pi)) * eta_m * a_B

    M = N_r - 1
    dr = R_max / N_r
    r = np.arange(1, N_r) * dr
    lam = find_pt_lambda_discrete(a_inv, r0, dr)
    V = -2.0 * lam * (lam + 1.0) / (r0 ** 2 * np.cosh(np.minimum(r / r0, 50.0)) ** 2)

    kin_diag = 4.0 / (dr ** 2)
    kin_off = -2.0 / (dr ** 2)
    k_modes = np.pi * np.arange(1, M + 1) / R_max
    if a_B > 0:
        xi_std = np.sqrt(3.0 * np.pi / (4.0 * a_B))
        W_k = (k_modes * xi_std) / np.sqrt((k_modes * xi_std) ** 2 + 2.0)
    else:
        W_k = np.ones_like(k_modes)
    W_inv_k = 1.0 / W_k

    n_steps = int(round(t_max / dt))
    save_every = max(1, n_steps // 250)
    t_list, S_bog_list = [0.0], [1.0 + 0.0j]
    phi_tot_phase = 0.0
    w = np.zeros(M, dtype=np.complex128)

    def nl_term(w_cur):
        if mu == 0.0:
            return np.zeros(M, dtype=np.float64)
        phi = 1.0 + w_cur / r
        return mu * (phi.real ** 2 + phi.imag ** 2 - 1.0)

    def dPhi_dt(w_cur):
        nl = nl_term(w_cur)
        return 4.0 * np.pi * n0 * dr * np.sum(r * V * (r + w_cur.real) - 0.5 * nl * (w_cur.real ** 2 + w_cur.imag ** 2))

    ab = np.zeros((3, M), dtype=np.complex128)
    off_L = 0.5j * dt * kin_off
    ab[0, 1:] = off_L
    ab[2, :-1] = off_L

    def cn_step(w_cur, nl_mid):
        V_eff = V + nl_mid
        ab[1, :] = 1.0 + 0.5j * dt * (kin_diag + V_eff)
        rhs = (1.0 - 0.5j * dt * (kin_diag + V_eff)) * w_cur - 1j * dt * V_eff * r
        rhs[1:] -= off_L * w_cur[:-1]
        rhs[:-1] -= off_L * w_cur[1:]
        return linalg.solve_banded((1, 1), ab, rhs, overwrite_ab=False, overwrite_b=True)

    rate_prev = dPhi_dt(w)
    fac = np.pi * n0 * (dr ** 2) / R_max
    for step in range(1, n_steps + 1):
        nl0 = nl_term(w)
        if mu > 0.0:
            w_pred = cn_step(w, nl0)
            w_new = cn_step(w, 0.5 * (nl0 + nl_term(w_pred)))
        else:
            w_new = cn_step(w, nl0)
        rate_new = dPhi_dt(w_new)
        phi_tot_phase += 0.5 * dt * (rate_prev + rate_new)
        w = w_new
        rate_prev = rate_new
        if step % save_every == 0 or step == n_steps:
            Yr = dst(w.real, type=1)
            Yi = dst(w.imag, type=1)
            exp_bog = -fac * np.sum(W_inv_k * (Yr ** 2) + W_k * (Yi ** 2))
            t_list.append(step * dt)
            S_bog_list.append(np.exp(exp_bog - 1j * phi_tot_phase))
    return np.array(t_list), np.array(S_bog_list)


def spectrum_from_S(t, S, omegas, gamma_damp):
    dt_arr = np.diff(t)
    w_t = np.zeros_like(t)
    w_t[0], w_t[-1] = 0.5 * dt_arr[0], 0.5 * dt_arr[-1]
    w_t[1:-1] = 0.5 * (dt_arr[:-1] + dt_arr[1:])
    env = np.exp(-gamma_damp * t)
    integrand = (w_t * env * S)[None, :] * np.exp(1j * omegas[:, None] * t[None, :])
    return (1.0 / np.pi) * np.real(np.sum(integrand, axis=1))


def extract_mode_and_hwhm(omegas, A):
    idx = np.argmax(A)
    Ep, Ap = omegas[idx], A[idx]
    half = 0.5 * Ap
    iL = idx
    while iL > 0 and A[iL] > half:
        iL -= 1
    iR = idx
    while iR < len(omegas) - 1 and A[iR] > half:
        iR += 1
    wL = omegas[iL] + (half - A[iL]) / max(A[iL + 1] - A[iL], 1e-14) * (omegas[iL + 1] - omegas[iL])
    wR = omegas[iR - 1] + (half - A[iR - 1]) / min(A[iR] - A[iR - 1], -1e-14) * (omegas[iR] - omegas[iR - 1])
    return Ep, 0.5 * (wR - wL)


# =============================================================================
# 2. PILLAR 2: Exact Continuum Two-Channel Bogoliubov-STM Solver (eta = 0+)
# =============================================================================

def vacuum_efimov_a_minus_over_Rstar(alpha=1.0, n_k=140):
    m_r = alpha / (1.0 + alpha)
    t, wt = leggauss(n_k)
    u_min, u_max = -6.0 * np.log(10.0), 3.0 * np.log(10.0)
    u = 0.5 * (u_max - u_min) * t + 0.5 * (u_max + u_min)
    du = 0.5 * (u_max - u_min) * wt
    k = np.exp(u)
    dk = k * du
    q_fac = np.sqrt(alpha * (2.0 + alpha)) / (1.0 + alpha)
    diag0 = (m_r / (2.0 * np.pi)) * (-(q_fac * k) ** 2 - q_fac * k)
    Kk, Kp = k[:, None], k[None, :]
    num = (Kk ** 2 + Kp ** 2) / (2.0 * m_r) + Kk * Kp / alpha
    den = (Kk ** 2 + Kp ** 2) / (2.0 * m_r) - Kk * Kp / alpha
    K_ang = -(alpha / (2.0 * Kk * Kp)) * np.log(num / den)
    w_sym = np.sqrt(k ** 2 * dk / (2.0 * np.pi ** 2))
    M = (2.0 * np.pi / m_r) * (np.diag(diag0) - (w_sym[:, None] * K_ang * w_sym[None, :]))
    evals = linalg.eigvalsh(M)
    pos = evals[evals > 0]
    return -1.0 / pos[::-1]


class ExactContinuumSTM:
    def __init__(self, a_B=0.01, alpha=1.0, R_star=1e-4, theta=0.18, n_k=60, n_p=84, k_scale=1.5):
        self.a_B = float(a_B)
        self.alpha = float(alpha)
        self.R_star = float(R_star)
        self.theta = float(theta)
        self.m_r = self.alpha / (1.0 + self.alpha)
        self.E_n = 1.0 / (4.0 * self.m_r)
        self.n0 = 1.0 / (6.0 * np.pi ** 2)
        self.mu = 4.0 * np.pi * self.a_B * self.n0
        self.n_k = n_k

        rot = np.exp(-1j * self.theta)
        t, wt = leggauss(n_k)
        s = k_scale * (1.0 + t) / (1.0 - t)
        ds = k_scale * 2.0 * wt / (1.0 - t) ** 2
        self.k, self.dk = s * rot, ds * rot

        tp, wtp = leggauss(n_p)
        sp = max(2.0, k_scale) * (1.0 + tp) / (1.0 - tp)
        dsp = max(2.0, k_scale) * 2.0 * wtp / (1.0 - tp) ** 2
        self.p, self.dp = sp * rot, dsp * rot

        self.eps_B_k, self.eps_I_k, self.eps_D_k, self.xi_k, self.u_k, self.v_k = self._bog(self.k)
        _, _, _, self.xi_p, self.u_p, _ = self._bog(self.p)
        self.wk = (self.k ** 2 * self.dk) / (2.0 * np.pi ** 2)
        self.sqwk = np.sqrt(self.wk)
        self.wp = (self.p ** 2 * self.dp) / (2.0 * np.pi ** 2)

    def _bog(self, q):
        eps_B = 0.5 * q ** 2
        eps_I = 0.5 * q ** 2 / self.alpha
        eps_D = 0.5 * q ** 2 / (1.0 + self.alpha)
        if self.a_B <= 0.0:
            return eps_B, eps_I, eps_D, eps_B, np.ones_like(q), np.zeros_like(q)
        xi = np.sqrt(eps_B * (eps_B + 2.0 * self.mu))
        ratio = (eps_B + self.mu) / xi
        return eps_B, eps_I, eps_D, xi, np.sqrt(0.5 * (ratio + 1.0)), np.sqrt(0.5 * (ratio - 1.0))

    def _ang_avg(self, z, ka, pa, xip):
        ap = z - xip - (ka + pa) ** 2 / (2.0 * self.alpha)
        am = z - xip - (ka - pa) ** 2 / (2.0 * self.alpha)
        return -(self.alpha / (2.0 * ka * pa)) * (np.log(ap) - np.log(am))

    def G_1ex(self, omega_En, a_inv):
        w = omega_En * self.E_n
        pi0 = np.sum(self.wp * (self.u_p ** 2 / (w - self.xi_p - self.p ** 2 / (2.0 * self.alpha)) + 2.0 * self.m_r / self.p ** 2))
        Tinv0 = (self.m_r / (2.0 * np.pi)) * a_inv + (self.m_r ** 2 * self.R_star / np.pi) * w - pi0
        return (1.0 / (w - self.n0 / Tinv0)) * self.E_n

    def G_2ex(self, omega_En, a_inv):
        w = omega_En * self.E_n
        pi0 = np.sum(self.wp * (self.u_p ** 2 / (w - self.xi_p - self.p ** 2 / (2.0 * self.alpha)) + 2.0 * self.m_r / self.p ** 2))
        Tinv0 = (self.m_r / (2.0 * np.pi)) * a_inv + (self.m_r ** 2 * self.R_star / np.pi) * w - pi0
        ang_pi = self._ang_avg((w - self.xi_k)[:, None], self.k[:, None], self.p[None, :], self.xi_p[None, :])
        pi_k = np.sum(self.wp[None, :] * (self.u_p[None, :] ** 2 * ang_pi + 2.0 * self.m_r / self.p[None, :] ** 2), axis=1)
        Tinv_k = (self.m_r / (2.0 * np.pi)) * a_inv + (self.m_r ** 2 * self.R_star / np.pi) * (w - self.xi_k - self.eps_D_k) - pi_k
        denom_B = w - self.eps_I_k - self.xi_k
        K_ang = self._ang_avg((w - self.xi_k)[:, None], self.k[:, None], self.k[None, :], self.xi_k[None, :])
        K_mat = (self.sqwk * self.u_k)[:, None] * K_ang * (self.sqwk * self.u_k)[None, :]

        N = self.n_k
        M = np.zeros((N + 2, N + 2), dtype=np.complex128)
        M[0, 0] = w
        M[0, 1] = M[1, 0] = -np.sqrt(self.n0)
        M[1, 1] = Tinv0
        M[0, 2:] = M[2:, 0] = self.sqwk * self.v_k
        M[1, 2:] = M[2:, 1] = -np.sqrt(self.n0) * self.sqwk * self.u_k / denom_B
        M[2:, 2:] = -K_mat + np.diag(Tinv_k - self.n0 / denom_B)

        rhs = np.zeros(N + 2, dtype=np.complex128)
        rhs[0] = 1.0
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", linalg.LinAlgWarning)
            sol = linalg.solve(M, rhs)
        return sol[0] * self.E_n


def analyze_peak(ws, A):
    idx = np.argmax(A)
    if idx == 0 or idx == len(A) - 1 or A[idx] <= 0:
        return None
    Ep, Ap = ws[idx], A[idx]
    half = 0.5 * Ap
    iL = idx
    while iL > 0 and A[iL] > half:
        iL -= 1
    wL = ws[0] if A[iL] > half else ws[iL] + (half - A[iL]) / (A[iL + 1] - A[iL]) * (ws[iL + 1] - ws[iL])
    iR = idx
    while iR < len(A) - 1 and A[iR] > half:
        iR += 1
    wR = ws[-1] if A[iR] > half else ws[iR - 1] + (half - A[iR - 1]) / (A[iR] - A[iR - 1]) * (ws[iR] - ws[iR - 1])
    hwhm = 0.5 * (wR - wL)
    m_int = (ws >= max(ws[0], Ep - 4.0 * hwhm)) & (ws <= min(ws[-1], Ep + 4.0 * hwhm))
    return {"Ep": Ep, "hwhm": hwhm, "ratio": hwhm / abs(Ep), "Z_int": np.trapezoid(A[m_int], ws[m_int]), "Z_lor": np.pi * Ap * hwhm}


# =============================================================================
# 3. PILLAR 3: Exact Efimov s_0(alpha) & Hyperspherical Unitary Recombination
# =============================================================================

def efimov_s0_BBI(alpha):
    theta = np.arcsin(1.0 / (1.0 + alpha))
    sc = np.sin(theta) * np.cos(theta)
    f = lambda s: s * sc * np.cosh(0.5 * np.pi * s) - np.sinh(s * theta)
    hi = 0.5
    while f(hi) <= 0:
        hi *= 2.0
    return optimize.brentq(f, 1e-6, hi, xtol=1e-12)


def unitary_recomb_HWHM_En(alpha, eta_star=0.2):
    """
    Hyperspherical unitarity-limited three-body recombination spectral HWHM / E_n
    for a zero-momentum impurity in a BEC (includes BEC 1/2! factor & inelasticity 1 - e^{-4 eta_*}):
      hbar Gamma_rec / E_n = (4 / (3 pi^2)) * (1 - exp(-4 eta_*)) * sqrt(alpha*(2+alpha)) / (1 + alpha)
    """
    return (4.0 / (3.0 * np.pi ** 2)) * (1.0 - np.exp(-4.0 * eta_star)) * np.sqrt(alpha * (2.0 + alpha)) / (1.0 + alpha)


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("=" * 78)
    print("PC-3352 VERIFICATION SUITE: Sharp Bose-Polaron Peaks at Strong Coupling")
    print("=" * 78)

    # --- SECTION 1: EXACT BENCHMARKS & INTERNAL CONSISTENCY ---
    print("\n[1] EXACT BENCHMARKS & CONSISTENCY CHECKS")
    s_id = ExactContinuumSTM(a_B=0.0, alpha=1.0, R_star=0.0, theta=0.15, n_k=48, n_p=120)
    E1_id = optimize.brentq(lambda w: np.real(1.0 / s_id.G_1ex(w, 0.0)), -1.0, -0.5)
    dw = 1e-5
    Z1_id = 1.0 / ((np.real(1.0 / s_id.G_1ex(E1_id + dw, 0.0)) - np.real(1.0 / s_id.G_1ex(E1_id - dw, 0.0))) / (2 * dw))
    E1_exact = -4.0 / (18.0 * np.pi ** 2) ** (1.0 / 3.0)
    print(f"  1ex ideal BEC unitary: E={E1_id:.6f} (exact {E1_exact:.6f}), Z={Z1_id:.6f} (exact 0.666667)")
    assert abs(E1_id - E1_exact) < 1e-5 and abs(Z1_id - 2.0 / 3.0) < 1e-5

    am_eq = vacuum_efimov_a_minus_over_Rstar(alpha=1.0, n_k=140)[0]
    s0_eq = efimov_s0_BBI(1.0)
    print(f"  Vacuum Efimov (alpha=1): a_-/(2 R*) = {am_eq/2.0:.2f} (Yoshida/Alhyder: -2467), s_0 = {s0_eq:.5f} (HHP: 0.41370)")
    assert abs(am_eq / 2.0 - (-2466.90)) < 1.0 and abs(s0_eq - 0.41370) < 1e-4

    t_fda, S_fda = solve_tdgpe_quench(0.0, 0.0, alpha=1.0, r0=0.05, R_max=60.0, N_r=2200, t_max=6.0, dt=0.008)
    c_fda = 16.0 / (9.0 * np.pi ** 1.5)
    err_fda = np.max(np.abs(np.abs(S_fda) - np.exp(-c_fda * t_fda ** 1.5)))
    print(f"  Real-time TDGPE (a_B=0) vs exact FDA |S(t)| on [0, 6 t_n]: max abs err = {err_fda:.2e}")
    assert err_fda < 1e-3

    st_pt = solve_static_gpe(0.0, 0.05, alpha=1.0, r0=0.03, N=700)
    st_ga = solve_static_gpe_gaussian_unitary(0.05, alpha=1.0, rg=0.03 * 1.05 / 0.773535, N=700)
    parseval_err = abs(st_pt["lnZ_GP"] - st_pt["lnZ_GP_kcheck"])
    virial_rel = abs(st_pt["E_En"] - st_pt["E_func_En"]) / abs(st_pt["E_En"])
    univ_rel = abs(st_pt["Z_BogGP"] - st_ga["Z_BogGP"]) / st_pt["Z_BogGP"]
    print(f"  Static GPE checks (a_B=0.05): Parseval err={parseval_err:.2e}, virial rel={virial_rel:.2e}, PT-vs-Gauss Z rel={univ_rel:.2e}")
    assert parseval_err < 1e-3 and virial_rel < 5e-3 and univ_rel < 5e-3

    A_th1 = -np.imag(ExactContinuumSTM(a_B=0.02, alpha=1.0, R_star=5.0, theta=0.14, n_k=72, n_p=104).G_2ex(0.409, 0.0)) / np.pi
    A_th2 = -np.imag(ExactContinuumSTM(a_B=0.02, alpha=1.0, R_star=5.0, theta=0.22, n_k=72, n_p=104).G_2ex(0.409, 0.0)) / np.pi
    th_rel = abs(A_th1 - A_th2) / A_th1
    print(f"  Continuum STM contour-angle invariance (k_n R*=5, w=0.409): th=0.14:{A_th1:.5f}, th=0.22:{A_th2:.5f} (rel={th_rel:.2e})")
    assert th_rel < 1e-3

    # --- SECTION 2: REGIME I — REAL-TIME TDGPE AT UNITARITY & SHARP-PEAK BOUNDARY ---
    print("\n[2] REGIME I: Real-Time 3D TDGPE at Unitarity (alpha=1, r0=0.04, gam_rec=0.0644 E_n)")
    gam_rec_eq = unitary_recomb_HWHM_En(1.0, eta_star=0.2)
    omegas = np.linspace(-3.0, 3.0, 1201)
    tdgpe_summary = {}
    for a_B in [0.0, 0.008, 0.028, 0.050, 0.080, 0.120, 0.200]:
        if a_B > 0:
            st = solve_static_gpe(0.0, a_B, alpha=1.0, r0=0.04)
            E_st, Z_bog, Z_gp = st["E_En"], st["Z_BogGP"], st["Z_GP"]
        else:
            E_st, Z_bog, Z_gp = np.nan, 0.0, 0.0
        t, Sbog = solve_tdgpe_quench(0.0, a_B, alpha=1.0, r0=0.04, R_max=65.0, N_r=2200, t_max=16.0, dt=0.008)
        below = np.where(np.abs(Sbog) < np.exp(-1.0))[0]
        t_1e = t[below[0]] if len(below) > 0 else np.inf
        if a_B > 0 and Z_bog > 1e-4:
            A_inc = spectrum_from_S(t, Sbog - Z_bog * np.exp(-1j * E_st * t), omegas, gam_rec_eq)
            A_coh = (Z_bog / np.pi) * gam_rec_eq / ((omegas - E_st) ** 2 + gam_rec_eq ** 2)
            A_tot = A_coh + A_inc
        else:
            A_tot = spectrum_from_S(t, Sbog, omegas, gam_rec_eq)
        Em, hwhm = extract_mode_and_hwhm(omegas, A_tot)
        tdgpe_summary[a_B] = (E_st, Z_bog, Em, hwhm, hwhm / abs(Em))
        print(f"  k_n a_B={a_B:5.3f} | E_st={E_st:+6.3f}, Z_GP={Z_gp:8.2e}, Z_Bog={Z_bog:8.2e} | "
              f"t_1/e={t_1e:5.2f} | E_m={Em:+6.3f}, HWHM={hwhm:5.3f}, G/|E|={hwhm/abs(Em):5.2f}")
    assert tdgpe_summary[0.008][1] < 1e-5 and tdgpe_summary[0.008][4] > 0.8
    assert tdgpe_summary[0.120][1] > 0.50 and tdgpe_summary[0.120][4] < 0.20

    print("\n[3] REGIME I: Sharp-Peak Multi-Boson Threshold (k_n a_B)_c vs Mass Ratio (1/a=0, k_n R=0.0315)")
    for name, alpha in [
        ("6Li-133Cs (light)",   6.0 / 133.0),
        ("40K-87Rb (JILA)",    40.0 / 87.0),
        ("39K-39K (equal)",     1.0),
        ("40K-23Na (MIT)",     40.0 / 23.0),
        ("87Rb-23Na (heavy)",  87.0 / 23.0),
        ("133Cs-23Na (heavy)",133.0 / 23.0),
        ("Static (inf)",       1e6),
    ]:
        eta_m = alpha / (1.0 + alpha)
        I_fac = bogoliubov_squeezing_factor(eta_m) / (np.sqrt(2.0) * np.pi)
        ac = {}
        for Zt in [0.1, 0.2, 0.5]:
            f_r = lambda ab: solve_static_gpe(0.0, ab, alpha=alpha, r0=0.03)["Z_BogGP"] - Zt
            ac[Zt] = optimize.brentq(f_r, 0.002, 1.5, xtol=5e-4) if f_r(1.5) > 0 else np.nan
        print(f"  {name:20s} (eta_m={eta_m:.3f}, I/sq2pi={I_fac:.3f}): "
              f"(k_n a_B)_c[Z=0.1]={ac[0.1]:.4f}, [Z=0.2]={ac[0.2]:.4f}, [Z=0.5]={ac[0.5]:.4f}")

    # --- SECTION 3: REGIME II — REPULSIVE POLARON (2ex STM + CAVITY GPE) ---
    print("\n[4] REGIME II: Repulsive Polaron in 0 <= 1/(k_n a) <= 1.0 (alpha=1, Broad R*=0.02)")
    s_rp = ExactContinuumSTM(a_B=0.008, alpha=1.0, R_star=0.02, theta=0.18, n_k=60, n_p=84)
    ws_rp = np.linspace(0.01, 2.5, 180)
    rp_res = {}
    for a_inv in [0.0, 0.2, 0.4, 0.5, 0.6, 0.8, 1.0]:
        A2 = np.array([-np.imag(s_rp.G_2ex(w, a_inv)) / np.pi for w in ws_rp])
        p2 = analyze_peak(ws_rp, A2)
        rp_res[a_inv] = p2
        if a_inv >= 0.5:
            c08 = solve_static_gpe_repulsive_cavity(a_inv, 0.008, alpha=1.0)["Z_BogGP"]
            c10 = solve_static_gpe_repulsive_cavity(a_inv, 0.100, alpha=1.0)["Z_BogGP"]
            c20 = solve_static_gpe_repulsive_cavity(a_inv, 0.200, alpha=1.0)["Z_BogGP"]
            cav = f"Z_cav(aB=0.008/0.10/0.20)={c08:.3f}/{c10:.3f}/{c20:.3f}"
        else:
            cav = "dissolved"
        s2 = f"E={p2['Ep']:.3f}, G/E={p2['ratio']:.3f}, Z_2ex={p2['Z_int']:.3f}" if p2 else "NO PEAK"
        print(f"  1/(k_n a)={a_inv:4.2f} | 2ex-STM: [{s2:31s}] | {cav}")
    assert rp_res[0.0] is None and rp_res[0.2] is None
    assert rp_res[0.8] is not None and rp_res[0.8]["ratio"] < 0.30

    # --- SECTION 4: EFIMOV DECAY & REGIME III NARROW-RESONANCE UNITARY DOUBLET ---
    print("\n[5A] EXACT CONTINUUM 2ex STM: Efimov Hybridization & Upper-Branch Decay (1/a=0, a_B=0.05)")
    for kn_am in [3.898, 10.0, 40.0, 140.0]:
        Rst = kn_am / abs(am_eq)
        s = ExactContinuumSTM(a_B=0.05, alpha=1.0, R_star=Rst, theta=0.18, n_k=60, n_p=84)
        E1 = optimize.brentq(lambda w: np.real(1.0 / s.G_1ex(w, 0.0)), -2.0, -0.1)
        ws_gs = np.linspace(-4.0, E1 - 0.005, 80)
        re_inv = np.array([np.real(1.0 / s.G_2ex(w, 0.0)) for w in ws_gs])
        E_gs, Z_gs = np.nan, np.nan
        for i in range(len(ws_gs) - 1):
            if re_inv[i] < 0 and re_inv[i + 1] > 0:
                E_gs = optimize.brentq(lambda w: np.real(1.0 / s.G_2ex(w, 0.0)), ws_gs[i], ws_gs[i + 1])
                Z_gs = 1.0 / ((np.real(1.0 / s.G_2ex(E_gs + dw, 0.0)) - np.real(1.0 / s.G_2ex(E_gs - dw, 0.0))) / (2 * dw))
                break
        ws_up = np.linspace(E1 + 0.01, -0.02, 160)
        p_up = analyze_peak(ws_up, np.array([-np.imag(s.G_2ex(w, 0.0)) / np.pi for w in ws_up]))
        if p_up and p_up["hwhm"] < 0.04:
            ws_f = np.linspace(max(E1 + 0.005, p_up["Ep"] - 6 * p_up["hwhm"]), min(-0.01, p_up["Ep"] + 6 * p_up["hwhm"]), 120)
            p_up = analyze_peak(ws_f, np.array([-np.imag(s.G_2ex(w, 0.0)) / np.pi for w in ws_f]))
        print(f"  k_n|a_-|={kn_am:6.2f}: E_GS={E_gs:+.3f} (Z_GS={Z_gs:.3f}) | "
              f"Upper(eta=0+): E_up={p_up['Ep']:+.3f}, G_up={p_up['hwhm']:.4f}, G/|E|={p_up['ratio']:.3f}, Z_up={p_up['Z_lor']:.3f}")

    print("\n[5B] REGIME III: Broad-to-Narrow Feshbach Crossover at EXACT Unitarity (1/a=0, a_B=0.02)")
    narrow_res = {}
    xi_bar_02 = np.sqrt(3.0 * np.pi / (4.0 * 0.5 * 0.02))
    I_half = bogoliubov_squeezing_factor(0.5)
    for Rst in [0.01, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0]:
        s = ExactContinuumSTM(a_B=0.02, alpha=1.0, R_star=Rst, theta=0.18, n_k=60, n_p=84)
        OmR = 4.0 / np.sqrt(6.0 * np.pi * Rst)
        E1 = optimize.brentq(lambda w: np.real(1.0 / s.G_1ex(w, 0.0)), -max(3.0, 2.0 * OmR), -0.02)
        ws_gs = np.linspace(max(-10.0, 2.5 * E1), E1 - 0.005, 80)
        re_inv = np.array([np.real(1.0 / s.G_2ex(w, 0.0)) for w in ws_gs])
        E_gs2, Z_gs2 = np.nan, np.nan
        for i in range(len(ws_gs) - 1):
            if re_inv[i] < 0 and re_inv[i + 1] > 0:
                E_gs2 = optimize.brentq(lambda w: np.real(1.0 / s.G_2ex(w, 0.0)), ws_gs[i], ws_gs[i + 1])
                Z_gs2 = 1.0 / ((np.real(1.0 / s.G_2ex(E_gs2 + dw, 0.0)) - np.real(1.0 / s.G_2ex(E_gs2 - dw, 0.0))) / (2 * dw))
                break
        w_hi = min(3.5, max(1.5, 2.2 * OmR))
        ws_p = np.linspace(0.01, w_hi, 160)
        p2 = analyze_peak(ws_p, np.array([-np.imag(s.G_2ex(w, 0.0)) / np.pi for w in ws_p]))
        if p2 and p2["hwhm"] < 0.05:
            ws_f = np.linspace(max(0.005, p2["Ep"] - 6 * p2["hwhm"]), p2["Ep"] + 6 * p2["hwhm"], 120)
            p2 = analyze_peak(ws_f, np.array([-np.imag(s.G_2ex(w, 0.0)) / np.pi for w in ws_f]))
        narrow_res[Rst] = (E_gs2, Z_gs2, p2)
        Nph_nar = (I_half / (4.0 * np.pi)) * xi_bar_02 / Rst
        rp_str = f"E+={p2['Ep']:.3f}, G/E={p2['ratio']:.3f}, Z+={p2['Z_lor']:.3f}" if p2 else "NO RP"
        print(f"  k_n R*={Rst:5.2f} (OmR={OmR:5.3f}) | E-={E_gs2:+.3f} (Z-={Z_gs2:.3f}) | 2ex RP:[{rp_str:27s}] | N_ph_nar={Nph_nar:.2f}")
    assert narrow_res[0.1][2] is None and narrow_res[0.5][2] is None
    assert narrow_res[5.0][2] is not None and narrow_res[5.0][2]["ratio"] < 0.20
    assert narrow_res[10.0][2] is not None and narrow_res[10.0][2]["ratio"] < 0.12

    # --- SECTION 5: MASTER REAL ATOMIC MIXTURE TABLE AT UNITARITY ---
    print("\n[6] MASTER REAL-ATOMIC-MIXTURE TABLE AT EXACT UNITARITY (1/a = 0)")
    mixtures = [
        ("39K-39K (Camb 526G)",     1.0,        0.008, 0.031, 0.20, "BROAD (OC shakeup)"),
        ("39K-39K (Camb 445G max)", 1.0,        0.028, 0.031, 0.20, "MARGINAL (Z<0.1)"),
        ("39K-39K (stiff BEC)",     1.0,        0.080, 0.031, 0.20, "SHARP ATTRACTIVE"),
        ("40K-87Rb (JILA box)",     40.0 / 87., 0.090, 0.045, 0.15, "SHARP ATTRACTIVE"),
        ("40K-23Na (MIT low-n)",    40.0 / 23., 0.040, 0.035, 0.15, "SHARP ATTRACTIVE"),
        ("40K-23Na (MIT high-n)",   40.0 / 23., 0.065, 0.045, 0.15, "SHARP ATTRACTIVE"),
        ("87Rb-23Na (heavy box)",   87.0 / 23., 0.055, 0.040, 0.15, "SHARP ATTRACTIVE"),
        ("133Cs-23Na (heavy box)", 133.0 / 23., 0.055, 0.045, 0.15, "SHARP ATTRACTIVE"),
        ("6Li-133Cs (light)",        6.0 / 133.,0.100, 0.035, 0.20, "BROAD/UNSTABLE (OC+Efimov)"),
    ]
    print(f"  {'Mixture':24s} {'alpha':>5s} {'knaB':>5s} {'s_0':>5s} {'E_att':>6s} {'Z_Bog':>6s} {'G_rec':>6s} {'Gr/|E|':>6s} {'n0aB3':>8s}  Regime")
    for name, alpha, a_B, kR, eta_s, regime in mixtures:
        st = solve_static_gpe(0.0, a_B, alpha=alpha, r0=kR / 1.05)
        s0 = efimov_s0_BBI(alpha)
        g_rec = unitary_recomb_HWHM_En(alpha, eta_star=eta_s)
        print(f"  {name:24s} {alpha:5.2f} {a_B:5.3f} {s0:5.3f} {st['E_En']:+6.3f} {st['Z_BogGP']:6.3f} "
              f"{g_rec:6.3f} {g_rec/abs(st['E_En']):6.3f} {st['local_gas_param']:8.2e}  {regime}")

    print(f"\nALL VERIFICATION CHECKS PASSED in {time.time() - t0:.1f}s.")


if __name__ == "__main__":
    main()
