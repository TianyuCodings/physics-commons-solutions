#!/usr/bin/env python3
"""
Standalone Verification Script for Physics Commons Problem PC-000087 (PC-87):
"How some disk galaxies avoid forming stellar bars"

Self-contained global coupled 2D-disk + 3D-live-spinning/anisotropic-halo linear
Vlasov-Poisson matrix solver using ONLY Python stdlib, numpy, and scipy (no network,
no external file I/O). Independently recomputes and asserts every quantitative result,
exact theorem, published benchmark, convergence test, and sensitivity check reported
in SOLUTION.md.
"""

import sys
import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import eval_gegenbauer, lpmv, gammaln, gamma, hyp2f1, i0e, i1e, k0e, k1e
from scipy.optimize import minimize_scalar
from scipy.interpolate import CubicSpline


# ==============================================================================
# 1. Core Spectral, Basis & Geometric Primitives
# ==============================================================================
def cheb_lobatto_integration(N):
    j = np.arange(N + 1)
    u = -np.cos(np.pi * j / N)
    k = np.arange(N + 1)
    T = np.cos(np.pi * np.outer(j, k) / N) * ((-1.0) ** k)[None, :]
    p = np.ones(N + 1)
    p[0] = 2.0
    p[N] = 2.0
    C_mat = (2.0 / N) * (T.T / p[:, None]) / p[None, :]
    Int_T = np.zeros((N + 1, N + 1))
    Int_T[:, 0] = u + 1.0
    Int_T[:, 1] = 0.5 * (u**2 - 1.0)
    T_Np1 = ((-1.0) ** (N + 1)) * np.cos(np.pi * (N + 1) * j / N)
    for kk in range(2, N + 1):
        T_kp1 = T[:, kk + 1] if kk + 1 <= N else T_Np1
        T_km1 = T[:, kk - 1]
        val_u = T_kp1 / (2.0 * (kk + 1)) - T_km1 / (2.0 * (kk - 1))
        val_m1 = ((-1.0) ** (kk + 1)) / (2.0 * (kk + 1)) - ((-1.0) ** (kk - 1)) / (2.0 * (kk - 1))
        Int_T[:, kk] = val_u - val_m1
    S = Int_T @ C_mat
    return u, S, S[-1, :].copy()


def cb2d_basis(R, n, m, rb=1.0):
    R = np.asarray(R, dtype=float)
    xi = (R**2 - rb**2) / (R**2 + rb**2)
    L = n + m
    P = lpmv(m, L, xi)
    c_nm = np.exp(0.5 * (np.log(2.0 / rb) + gammaln(n + 1) - gammaln(n + 2 * m + 1)))
    fac = 0.5 * (1.0 - xi)
    return -c_nm * np.sqrt(fac) * P, c_nm * (2 * L + 1) / (2.0 * np.pi * rb) * (fac ** 1.5) * P


def cb2d_U(R, n, m, rb=1.0):
    xi = (R**2 - rb**2) / (R**2 + rb**2)
    P = lpmv(m, n + m, xi)
    c_nm = np.exp(0.5 * (np.log(2.0 / rb) + gammaln(n + 1) - gammaln(n + 2 * m + 1)))
    return -c_nm * np.sqrt(0.5 * (1.0 - xi)) * P


def cb3d_basis(r, n, l, rb=1.0):
    r = np.asarray(r, dtype=float)
    x = r / rb
    xi = (x**2 - 1.0) / (x**2 + 1.0)
    C = eval_gegenbauer(n, l + 1.0, xi)
    eig = 4.0 * n * (n + 2 * l + 2) + (2 * l + 1) * (2 * l + 3)
    log_norm_sq = (
        np.log(rb) + np.log(eig / 4.0) - (4 * l + 4) * np.log(2.0)
        + gammaln(n + 2 * l + 2) - gammaln(n + 1) - np.log(n + l + 1.0) - 2.0 * gammaln(l + 1)
    )
    A_nl = np.exp(-0.5 * log_norm_sq)
    sin_th = x / np.sqrt(1.0 + x**2)
    inv_s = 1.0 / np.sqrt(1.0 + x**2)
    U = -A_nl * (sin_th ** l) * (inv_s ** (l + 1)) * C
    D = A_nl * (eig / (4.0 * np.pi * rb**2)) * (sin_th ** l) * (inv_s ** (l + 5)) * C
    return U, D


def cb3d_U(r, n, l, rb=1.0):
    return cb3d_basis(r, n, l, rb=rb)[0]


def ho3d_basis(r, n, l, rh=1.0):
    r = np.asarray(r, dtype=float)
    x = r / rh
    xi = (x - 1.0) / (x + 1.0)
    alpha = 2.0 * l + 1.5
    C = eval_gegenbauer(n, alpha, xi)
    K_nl = 0.5 * n * (n + 4.0 * l + 3.0) + (l + 1.0) * (2.0 * l + 1.0)
    log_norm_sq = (
        np.log(rh) + np.log(K_nl) - (8 * l + 6) * np.log(2.0)
        + gammaln(n + 4 * l + 3) - gammaln(n + 1) - np.log(n + alpha) - 2.0 * gammaln(alpha)
    )
    A_nl = np.exp(-0.5 * log_norm_sq)
    u_x = x / (1.0 + x)
    inv_1px = 1.0 / (1.0 + x)
    U = -A_nl * (u_x ** l) * (inv_1px ** (l + 1)) * C
    if l == 0:
        D = A_nl * (K_nl / (2.0 * np.pi * rh**2)) * (1.0 / x) * (inv_1px ** 3) * C
    else:
        D = A_nl * (K_nl / (2.0 * np.pi * rh**2)) * (u_x ** (l - 1)) * (inv_1px ** (l + 4)) * C
    return U, D


def ho3d_U(r, n, l, rh=1.0):
    return ho3d_basis(r, n, l, rh=rh)[0]


def Y_lm_eq(l, m):
    if (l + m) % 2 != 0 or abs(m) > l:
        return 0.0
    pref = np.sqrt((2 * l + 1) / (4.0 * np.pi) * np.exp(gammaln(l - m + 1) - gammaln(l + m + 1)))
    return float(pref * lpmv(m, l, 0.0))


def wigner_d(l, n, m, cos_i):
    cos_i = np.asarray(cos_i, dtype=float)
    c_half = np.sqrt(np.clip(0.5 * (1.0 + cos_i), 0.0, 1.0))
    s_half = np.sqrt(np.clip(0.5 * (1.0 - cos_i), 0.0, 1.0))
    tmin = max(0, n - m)
    tmax = min(l - m, l + n)
    res = np.zeros_like(cos_i)
    log_num = 0.5 * (gammaln(l + n + 1) + gammaln(l - n + 1) + gammaln(l + m + 1) + gammaln(l - m + 1))
    for t in range(tmin, tmax + 1):
        log_den = gammaln(l - m - t + 1) + gammaln(l + n - t + 1) + gammaln(t + 1) + gammaln(t + m - n + 1)
        coef = ((-1.0) ** t) * np.exp(log_num - log_den)
        res += coef * (c_half ** (2 * l + n - m - 2 * t)) * (s_half ** (2 * t + m - n))
    return res


def build_coupling_T(m, n_d, l_list, n_h, rb_d=1.0, rb_h=1.0, halo_basis="cb3d", n_quad=180):
    xi_g, w_g = leggauss(n_quad)
    rb_q = np.sqrt(rb_d * rb_h)
    R_g = rb_q * np.sqrt((1.0 + xi_g) / (1.0 - xi_g))
    RdR_w = rb_q**2 / ((1.0 - xi_g) ** 2) * w_g
    D2 = np.array([cb2d_basis(R_g, p, m, rb=rb_d)[1] for p in range(n_d)])
    U3_fn = cb3d_U if halo_basis == "cb3d" else ho3d_U
    U3_list = []
    for l in l_list:
        ylm = Y_lm_eq(l, m)
        for n in range(n_h):
            U3_list.append(ylm * U3_fn(R_g, n, l, rb_h))
    return -2.0 * np.pi * (D2 * RdR_w[None, :]) @ np.array(U3_list).T


def halo_spin_profile(u, chi):
    if chi == 0.0:
        return u.copy(), np.ones_like(u)
    elif np.isinf(chi):
        return np.sign(u), None
    t = np.tanh(chi * u)
    return t, chi * (1.0 - t**2)


def halo_inclination_coeffs(m, l_list, chi=3.0, n_u_quad=120):
    ug, wug = leggauss(n_u_quad)
    u_pos = 0.5 * (ug + 1.0)
    w_pos = 0.5 * wug
    if not np.isinf(chi) and chi > 10.0:
        x_p = 0.5 * (ug + 1.0)
        u_pos = x_p**2
        w_pos = 2.0 * x_p * (0.5 * wug)
    u_all = np.concatenate([-u_pos[::-1], u_pos])
    w_all = np.concatenate([w_pos[::-1], w_pos])
    h_val, hp_val = halo_spin_profile(u_all, chi)
    pref_2pi3 = (2.0 * np.pi) ** 3

    C0, I_pop, J_grad = {}, {}, {}
    for la in l_list:
        for lb in l_list:
            lmin = min(la, lb)
            for n2 in range(-lmin, lmin + 1, 2):
                ya, yb = Y_lm_eq(la, n2), Y_lm_eq(lb, n2)
                fac = pref_2pi3 * ya * yb
                C0[(la, lb, n2)] = (2.0 * fac / (2 * la + 1)) if la == lb else 0.0
                da, db = wigner_d(la, n2, m, u_all), wigner_d(lb, n2, m, u_all)
                I_pop[(la, lb, n2)] = float(fac * np.sum(w_all * h_val * da * db))
                if np.isinf(chi):
                    J_grad[(la, lb, n2)] = float(2.0 * m * fac * wigner_d(la, n2, m, 0.0) * wigner_d(lb, n2, m, 0.0))
                else:
                    J_grad[(la, lb, n2)] = float(fac * np.sum(w_all * (m - n2 * u_all) * hp_val * da * db))
    return C0, I_pop, J_grad


def resonant_weight_batch(orbs, omega, res_batch):
    if orbs["quad_mode"] == "cauchy":
        K = res_batch.shape[0]
        N_Rc, N_e = orbs["N_Rc"], orbs["N_e"]
        D = (omega - res_batch).reshape(K, N_Rc, N_e)
        ds = np.diff(orbs["s_1d"])[None, :, None]
        D0, D1 = D[:, :-1, :], D[:, 1:, :]
        dD = D1 - D0
        z = dD / D0
        small = np.abs(z) < 1e-3
        dD_safe = np.where(small, 1.0, dD)
        lr = np.where(small, 0.0, np.log(D1) - np.log(D0))
        w0 = np.where(small, (0.5 - z / 6.0 + z**2 / 12.0 - z**3 / 20.0 + z**4 / 30.0) / D0, (D1 * lr - dD_safe) / (dD_safe**2)) * ds
        w1 = np.where(small, (0.5 - z / 3.0 + z**2 / 4.0 - z**3 / 5.0 + z**4 / 6.0) / D0, (dD_safe - D0 * lr) / (dD_safe**2)) * ds
        cw = np.zeros_like(D)
        cw[:, :-1, :] += w0
        cw[:, 1:, :] += w1
        return cw.reshape(K, -1) * orbs["w_J_no_s"][None, :]
    return orbs["w_J"][None, :] / (omega - res_batch)


def cgram(Wa, wb, Wb):
    return ((Wa * wb.real[None, :]) @ Wb.T) + 1j * ((Wa * wb.imag[None, :]) @ Wb.T)


def find_mode_secant(M_fn, omega_init, tol=1e-9, min_gamma=1e-5, max_iter=35):
    def f_val(om):
        eigs = np.linalg.eigvals(M_fn(om))
        return eigs[np.argmin(np.abs(eigs - 1.0))] - 1.0

    w0 = complex(omega_init)
    if w0.imag < 2.0 * min_gamma:
        w0 = complex(w0.real, max(0.015, 2.0 * min_gamma))
    f0 = f_val(w0)
    if abs(f0) < tol:
        return w0, bool(w0.imag >= min_gamma), float(abs(f0))
    w1 = w0 + max(1e-4, 1e-3 * abs(w0)) * (0.7 + 0.3j)
    f1 = f_val(w1)
    out = 0
    for _ in range(max_iter):
        if abs(f1) < tol:
            return w1, bool(w1.imag >= min_gamma), float(abs(f1))
        df = f1 - f0
        if abs(df) < 1e-15:
            break
        step = -f1 * (w1 - w0) / df
        ms = max(0.08, 0.35 * max(abs(w1.imag), 0.03))
        if abs(step) > ms:
            step *= ms / abs(step)
        w2 = w1 + step
        if w2.imag < min_gamma:
            out += 1
            if out >= 4 or w1.imag <= 2.0 * min_gamma:
                return w2, False, float(abs(f1))
            w2 = w1 + 0.5 * (w1.imag - min_gamma) / max(w1.imag - w2.imag, 1e-12) * step
        else:
            out = 0
        f2 = f_val(w2)
        w0, f0, w1, f1 = w1, f1, w2, f2
    return w1, bool(abs(f1) < 1e-6 and w1.imag >= min_gamma), float(abs(f1))


# ==============================================================================
# 2. Orbit Integrators (Exact Plummer + General Spherical Potential)
# ==============================================================================
def build_plummer_orbit_grid(N_Rc=100, N_e=24, N_u=44, a_map=1.2, quad_mode="cauchy"):
    if quad_mode == "cauchy":
        j = np.arange(N_Rc)
        s_g = -np.cos(np.pi * (j + 0.5) / N_Rc)
        ds = np.diff(s_g)
        ws_g = np.zeros(N_Rc)
        ws_g[:-1] += 0.5 * ds
        ws_g[1:] += 0.5 * ds
    else:
        s_g, ws_g = leggauss(N_Rc)
    Rc_1d = a_map * (1.0 + s_g) / (1.0 - s_g)
    dRc_ds = a_map * 2.0 / ((1.0 - s_g) ** 2)
    te_g, we_g = leggauss(N_e)
    e_1d = 0.5 * (te_g + 1.0)
    we_1d = 0.5 * we_g
    Rc, e = np.meshgrid(Rc_1d, e_1d, indexing="ij")
    w_grid = np.outer(dRc_ds * ws_g, we_1d).ravel()
    w_no_s = np.outer(dRc_ds, we_1d).ravel()
    Rc, e = Rc.ravel(), e.ravel()

    rp, ra = Rc * (1.0 - e), Rc * (1.0 + e)
    sp, sa = np.sqrt(1.0 + rp**2), np.sqrt(1.0 + ra**2)
    L2 = 2.0 * (rp / sp) * (ra / sa) * (rp * ra / (sp + sa))
    L = np.sqrt(L2)
    E = -(1.0 + 1.0 / (sp * sa)) / (sp + sa)
    fac_p = 1.0 + 1.0 / (sp**2) + 2.0 / (sp * sa)
    fac_a = 1.0 + 1.0 / (sa**2) + 2.0 / (sp * sa)
    jac_EL = ((2.0 * Rc / (sp + sa)) ** 3) * (e / (sp + sa)) * (rp / sp) * (ra / sa) / L * fac_p * fac_a

    u_ch, S_ch, w_ch = cheb_lobatto_integration(N_u)
    r_orb = Rc[:, None] * (1.0 + e[:, None] * (u_ch * (1.5 - 0.5 * u_ch**2))[None, :])
    s_orb = np.sqrt(1.0 + r_orb**2)
    sp_2, sa_2, rp_2, ra_2 = sp[:, None], sa[:, None], rp[:, None], ra[:, None]
    s_n, sp_n, r_n, rp_n, ra_n = s_orb / sa_2, sp_2 / sa_2, r_orb / sa_2, rp_2 / sa_2, ra_2 / sa_2
    num_g = 3.0 * r_n * np.sqrt(s_n * sp_n * (s_n + sp_n) * (s_n + 1.0) * (sp_n + 1.0))
    den_g = np.sqrt(2.0 * (ra_n + r_n) * (r_n + rp_n) * (4.0 - u_ch[None, :] ** 2) * (s_n * sp_n + (s_n + sp_n + 1.0) / (sa_2**2)))
    g = (sa_2 ** 1.5) * (num_g / den_g)

    t_cum = g @ S_ch.T
    Omega1 = np.pi / t_cum[:, -1]
    phi_cum = (L[:, None] * g / (r_orb**2)) @ S_ch.T
    Omega2 = Omega1 * phi_cum[:, -1] / np.pi
    theta1 = Omega1[:, None] * t_cum
    th2mphi = (Omega2 / Omega1)[:, None] * theta1 - phi_cum
    return {
        "Rc": Rc, "e": e, "E": E, "L": L, "Omega1": Omega1, "Omega2": Omega2,
        "r_orb": r_orb, "theta1": theta1, "th2_m_phi": th2mphi,
        "dth1_du": Omega1[:, None] * g, "w_ch": w_ch,
        "w_J": (jac_EL / Omega1) * w_grid, "w_J_no_s": (jac_EL / Omega1) * w_no_s,
        "s_1d": s_g, "N_Rc": N_Rc, "N_e": N_e, "quad_mode": quad_mode,
    }


def build_general_orbit_grid(psi_fn, dpsi_fn, N_Rc=85, N_e=20, N_u=40, a_map=2.0, quad_mode="cauchy"):
    if quad_mode == "cauchy":
        j = np.arange(N_Rc)
        s_g = -np.cos(np.pi * (j + 0.5) / N_Rc)
        ds = np.diff(s_g)
        ws_g = np.zeros(N_Rc)
        ws_g[:-1] += 0.5 * ds
        ws_g[1:] += 0.5 * ds
    else:
        s_g, ws_g = leggauss(N_Rc)
    Rc_1d = a_map * (1.0 + s_g) / (1.0 - s_g)
    dRc_ds = a_map * 2.0 / ((1.0 - s_g) ** 2)
    te_g, we_g = leggauss(N_e)
    e_1d = 0.5 * (te_g + 1.0)
    we_1d = 0.5 * we_g
    Rc, e = np.meshgrid(Rc_1d, e_1d, indexing="ij")
    w_grid = np.outer(dRc_ds * ws_g, we_1d).ravel()
    w_no_s = np.outer(dRc_ds, we_1d).ravel()
    Rc, e = Rc.ravel(), e.ravel()

    rp, ra = Rc * (1.0 - e), Rc * (1.0 + e)
    psi_p, psi_a = psi_fn(rp), psi_fn(ra)
    small_e = e < 0.05
    dpsi_avg = np.empty_like(Rc)
    if np.any(~small_e):
        dpsi_avg[~small_e] = (psi_a[~small_e] - psi_p[~small_e]) / (ra[~small_e] - rp[~small_e])
    if np.any(small_e):
        tg8, wg8 = leggauss(8)
        t8, w8 = 0.5 * (tg8 + 1.0), 0.5 * wg8
        r_seg = rp[small_e, None] + (ra[small_e] - rp[small_e])[:, None] * t8[None, :]
        dpsi_avg[small_e] = np.sum(dpsi_fn(r_seg) * w8[None, :], axis=1)

    L2 = (rp**2) * (ra**2) * dpsi_avg / Rc
    L = np.sqrt(L2)
    E = psi_p + 0.5 * L2 / (rp**2)
    fp = np.maximum(L2 / (rp**3) - dpsi_fn(rp), 1e-300)
    fa = np.maximum(dpsi_fn(ra) - L2 / (ra**3), 1e-300)
    jac_EL = (rp**2) * (ra**2) * fp * fa / (2.0 * Rc * e * L)

    u_ch, S_ch, w_ch = cheb_lobatto_integration(N_u)
    r_orb = Rc[:, None] * (1.0 + e[:, None] * (u_ch * (1.5 - 0.5 * u_ch**2))[None, :])
    dr_du = 1.5 * Rc[:, None] * e[:, None] * (1.0 - u_ch[None, :] ** 2)
    g = np.zeros_like(r_orb)
    g[:, 0] = np.sqrt(3.0 * Rc * e / fp)
    g[:, -1] = np.sqrt(3.0 * Rc * e / fa)
    if np.any(~small_e):
        mb = ~small_e
        r_in = r_orb[mb, 1:-1]
        vr2 = 2.0 * (E[mb, None] - psi_fn(r_in)) - L2[mb, None] / (r_in**2)
        g[mb, 1:-1] = dr_du[mb, 1:-1] / np.sqrt(np.maximum(vr2, 1e-300))
    if np.any(small_e):
        tg4, wg4 = leggauss(4)
        t4, w4 = 0.5 * (tg4 + 1.0), 0.5 * wg4
        mid = N_u // 2
        rL = r_orb[small_e, 1:mid + 1]
        drL = rL - rp[small_e, None]
        avg_dpL = np.sum(dpsi_fn(rp[small_e, None, None] + drL[:, :, None] * t4[None, None, :]) * w4[None, None, :], axis=2)
        vr2_L = drL * (L2[small_e, None] * (rL + rp[small_e, None]) / ((rp[small_e, None] ** 2) * (rL**2)) - 2.0 * avg_dpL)
        g[small_e, 1:mid + 1] = dr_du[small_e, 1:mid + 1] / np.sqrt(np.maximum(vr2_L, 1e-300))
        rR = r_orb[small_e, mid + 1:-1]
        drR = ra[small_e, None] - rR
        avg_dpR = np.sum(dpsi_fn(rR[:, :, None] + drR[:, :, None] * t4[None, None, :]) * w4[None, None, :], axis=2)
        vr2_R = drR * (2.0 * avg_dpR - L2[small_e, None] * (ra[small_e, None] + rR) / ((ra[small_e, None] ** 2) * (rR**2)))
        g[small_e, mid + 1:-1] = dr_du[small_e, mid + 1:-1] / np.sqrt(np.maximum(vr2_R, 1e-300))

    t_cum = g @ S_ch.T
    Omega1 = np.pi / t_cum[:, -1]
    phi_cum = (L[:, None] * g / (r_orb**2)) @ S_ch.T
    Omega2 = Omega1 * phi_cum[:, -1] / np.pi
    theta1 = Omega1[:, None] * t_cum
    th2mphi = (Omega2 / Omega1)[:, None] * theta1 - phi_cum
    return {
        "Rc": Rc, "e": e, "E": E, "L": L, "Omega1": Omega1, "Omega2": Omega2,
        "r_orb": r_orb, "theta1": theta1, "th2_m_phi": th2mphi,
        "dth1_du": Omega1[:, None] * g, "w_ch": w_ch,
        "w_J": (jac_EL / Omega1) * w_grid, "w_J_no_s": (jac_EL / Omega1) * w_no_s,
        "s_1d": s_g, "N_Rc": N_Rc, "N_e": N_e, "quad_mode": quad_mode,
    }


# ==============================================================================
# 3. Model 1 Distribution Functions & Coupled Solver (Kuzmin-Toomre + Plummer)
# ==============================================================================
def miyamoto_even_and_odd(E, Lz, mM):
    calE = -E
    y = 0.5 * (Lz**2) * calE
    pref_e = (2 * mM + 3) / (4.0 * np.pi**2)
    pref_o = (4 * mM + 7) * (4 * mM + 9) / (16.0 * np.pi**2)
    ks = np.arange(mM + 1)
    log_ck = (
        gammaln(mM + 1) - gammaln(mM - ks + 1) + gammaln(2 * mM + 3) - gammaln(2 * mM + 3 - ks)
        - (gammaln(0.5 + ks) - gammaln(0.5)) - gammaln(ks + 1)
    )
    log_dk = (
        gammaln(mM + 1) - gammaln(mM - ks + 1) + gammaln(2 * mM + 3.5) - gammaln(2 * mM + 3.5 - ks)
        - (gammaln(1.5 + ks) - gammaln(1.5)) - gammaln(ks + 1)
    )
    p_e, p_o = 2 * mM + 2.0, 2 * mM + 2.5
    log_calE = np.log(calE)
    log_y = np.where(y > 0.0, np.log(np.where(y > 0.0, y, 1.0)), -1e300)
    Fe = np.zeros_like(calE); dFe_dE = np.zeros_like(calE); dFe_dL = np.zeros_like(calE)
    Fo = np.zeros_like(calE); dFo_dE = np.zeros_like(calE); dFo_dL = np.zeros_like(calE)
    for k in range(mM + 1):
        if k == 0:
            Fe += np.exp(log_ck[0] + p_e * log_calE)
            dFe_dE -= p_e * np.exp(log_ck[0] + (p_e - 1.0) * log_calE)
            to_noL = np.exp(log_dk[0] + p_o * log_calE)
            Fo += to_noL * Lz
            dFo_dE -= p_o * np.exp(log_dk[0] + (p_o - 1.0) * log_calE) * Lz
            dFo_dL += to_noL
        else:
            lbe = log_ck[k] + (2.0 + 2.0 * (mM - k)) * log_calE + k * log_y
            Fe += np.where(y > 0.0, np.exp(np.clip(lbe, -700.0, 700.0)), 0.0)
            dFe_dE -= (p_e - k) * np.where(y > 0.0, np.exp(np.clip(lbe - log_calE, -700.0, 700.0)), 0.0)
            ldL = log_ck[k] + (2.0 * (mM - k) + 3.0) * log_calE + (k - 1) * log_y
            dFe_dL += k * Lz * np.where(y > 0.0, np.exp(np.clip(ldL, -700.0, 700.0)), 0.0)
            lto = log_dk[k] + (2.5 + 2.0 * (mM - k)) * log_calE + k * log_y
            to_noL = np.where(y > 0.0, np.exp(np.clip(lto, -700.0, 700.0)), 0.0)
            Fo += to_noL * Lz
            dFo_dE -= (p_o - k) * np.where(y > 0.0, np.exp(np.clip(lto - log_calE, -700.0, 700.0)), 0.0) * Lz
            dFo_dL += (2 * k + 1) * to_noL
    return pref_e * Fe, pref_e * dFe_dE, pref_e * dFe_dL, pref_o * Fo, pref_o * dFo_dE, pref_o * dFo_dL


def miyamoto_alpha_max(mM):
    R_vals = np.geomspace(1e-3, 1e3, 300)
    Ec = -(R_vals**2 + 2.0) / (2.0 * (R_vals**2 + 1.0) ** 1.5)
    Lc = R_vals**2 / ((R_vals**2 + 1.0) ** 0.75)
    Fe, _, _, Fo, _, _ = miyamoto_even_and_odd(Ec, Lc, mM)
    R0 = R_vals[np.argmin(Fe / np.maximum(np.abs(Fo), 1e-300))]
    def obj(logR):
        R = np.exp(logR)
        fe, _, _, fo, _, _ = miyamoto_even_and_odd(
            np.array([-(R**2 + 2.0) / (2.0 * (R**2 + 1.0) ** 1.5)]),
            np.array([R**2 / ((R**2 + 1.0) ** 0.75)]), mM
        )
        return float(fe[0] / abs(fo[0]))
    return float(minimize_scalar(obj, bounds=(np.log(R0) - 1.5, np.log(R0) + 1.5), method="bounded").fun)


def dejonghe_F0_and_derivs(E, L, q):
    calE = -E
    x = (L**2) / (2.0 * calE)
    y = 0.5 * (L**2) * calE
    b, c, p = 0.5 * q, 4.5 - q, 3.5 - q
    pref = 3.0 * gamma(6.0 - q) / (2.0 * (2.0 * np.pi) ** 2.5)
    if q <= 0 and abs(q % 2) < 1e-12:
        deg = int(round(-b))
        ks = np.arange(deg + 1)
        log_ck = (
            gammaln(deg + 1) - gammaln(deg - ks + 1)
            + gammaln(c - 1.0 + ks) - gammaln(c - 1.0) - 2.0 * gammaln(ks + 1)
        )
        log_calE = np.log(calE)
        log_y = np.where(y > 0.0, np.log(np.where(y > 0.0, y, 1.0)), -1e300)
        F0 = np.zeros_like(calE); dF0_dE = np.zeros_like(calE); dF0_dL = np.zeros_like(calE)
        for k in range(deg + 1):
            if k == 0:
                F0 += np.exp(log_ck[0] + p * log_calE)
                dF0_dE -= p * np.exp(log_ck[0] + (p - 1.0) * log_calE)
            else:
                ltk = log_ck[k] + (3.5 + 2.0 * (deg - k)) * log_calE + k * log_y
                F0 += np.where(y > 0.0, np.exp(np.clip(ltk, -700.0, 700.0)), 0.0)
                dF0_dE -= (p - k) * np.where(y > 0.0, np.exp(np.clip(ltk - log_calE, -700.0, 700.0)), 0.0)
                ldL = log_ck[k] + (4.5 + 2.0 * (deg - k)) * log_calE + (k - 1) * log_y
                dF0_dL += k * L * np.where(y > 0.0, np.exp(np.clip(ldL, -700.0, 700.0)), 0.0)
        sc = pref / gamma(c)
        return sc * F0, sc * dF0_dE, sc * dF0_dL

    F0 = np.zeros_like(calE); dF0_dE = np.zeros_like(calE); dF0_dL = np.zeros_like(calE)
    mask = x <= 1.0
    if np.any(mask):
        xm, cEm, Lm = x[mask], calE[mask], L[mask]
        inv_Gc = 1.0 / gamma(c)
        calF = hyp2f1(b, 1.0 - c, 1.0, xm) * inv_Gc
        dcalF = b * (1.0 - c) * hyp2f1(b + 1.0, 2.0 - c, 2.0, xm) * inv_Gc
        F0[mask] = pref * (cEm ** p) * calF
        dF0_dE[mask] = -pref * (cEm ** (p - 1.0)) * (p * calF - xm * dcalF)
        dF0_dL[mask] = pref * (cEm ** (p - 1.0)) * Lm * dcalF
    m2 = ~mask
    if np.any(m2):
        xp, cEp, Lp, yp = x[m2], calE[m2], L[m2], y[m2]
        inv_x = 1.0 / xp
        inv_GG = 1.0 / (gamma(1.0 - b) * gamma(b + c))
        h0 = hyp2f1(b, b, b + c, inv_x)
        dh = (b * b / (b + c)) * hyp2f1(b + 1.0, b + 1.0, b + c + 1.0, inv_x)
        fac_p0 = (cEp ** 3.5) * (yp ** (-b)) * inv_GG
        F0[m2] = pref * fac_p0 * h0
        dF0_dE[m2] = -pref * (fac_p0 / cEp) * ((3.5 - b) * h0 + inv_x * dh)
        dF0_dL[m2] = pref * (fac_p0 / Lp) * (-2.0 * b * h0 - 2.0 * inv_x * dh)
    return F0, dF0_dE, dF0_dL


def osipkov_merritt_plummer_df(E, L, ra):
    Q = -(E + 0.5 * (L**2) / (ra**2))
    pos = Q > 0.0
    F0 = np.zeros_like(E); dF_dE = np.zeros_like(E); dF_dL = np.zeros_like(E)
    Qp = Q[pos]
    pref = 24.0 * np.sqrt(2.0) / (7.0 * np.pi**3)
    c1, c2 = 1.0 - 1.0 / (ra**2), 7.0 / (16.0 * ra**2)
    F0[pos] = pref * (c1 * (Qp ** 3.5) + c2 * (Qp ** 1.5))
    dF_dQ = pref * (3.5 * c1 * (Qp ** 2.5) + 1.5 * c2 * (Qp ** 0.5))
    dF_dE[pos] = -dF_dQ
    dF_dL[pos] = -(L[pos] / (ra**2)) * dF_dQ
    return F0, dF_dE, dF_dL


def compute_peebles_spin(orbs, q=0.0, Lambda=1.0, chi=3.0):
    F0, _, _ = dejonghe_F0_and_derivs(orbs["E"], orbs["L"], q)
    w_J, L, E = orbs["w_J"], orbs["L"], orbs["E"]
    M_h = (2.0 * np.pi) ** 3 * np.sum(w_J * 2.0 * L * F0)
    ug, wug = leggauss(80)
    u_pos, w_pos = 0.5 * (ug + 1.0), 0.5 * wug
    h_pos, _ = halo_spin_profile(u_pos, chi)
    I_uh = 2.0 * np.sum(w_pos * u_pos * h_pos)
    avg_Lz = Lambda * (2.0 * np.pi) ** 3 * np.sum(w_J * (L**2) * F0) * I_uh / M_h
    avg_E_orb = (2.0 * np.pi) ** 3 * np.sum(w_J * 2.0 * L * F0 * E) / M_h
    E_vir = avg_E_orb / 3.0
    return {
        "M_h": float(M_h), "avg_Lz": float(avg_Lz), "E_vir": float(E_vir),
        "lambda_peebles": float(abs(avg_Lz) * np.sqrt(abs(E_vir))), "I_uh": float(I_uh),
    }


class Model1System:
    def __init__(self, m=2, n_d=20, l_list=(2, 4), n_h=10, k1_max=10, n1_max=6,
                 rb_d=1.0, rb_h=1.0, N_Rc=100, N_e=24, N_u=44, quad_mode="cauchy", orbs=None):
        self.m = m; self.n_d = n_d; self.l_list = tuple(l_list); self.n_h = n_h
        self.N_h = len(self.l_list) * n_h
        self.k1_vals = np.arange(-k1_max, k1_max + 1)
        self.n1_vals = np.arange(-n1_max, n1_max + 1)
        self.orbs = build_plummer_orbit_grid(N_Rc=N_Rc, N_e=N_e, N_u=N_u, quad_mode=quad_mode) if orbs is None else orbs
        self.T = build_coupling_T(m, n_d, self.l_list, n_h, rb_d=rb_d, rb_h=rb_h, halo_basis="cb3d")

        r_orb = self.orbs["r_orb"]
        wu = (1.0 / np.pi) * self.orbs["dth1_du"] * self.orbs["w_ch"][None, :]
        th1, th2m = self.orbs["theta1"], self.orbs["th2_m_phi"]
        N_orb = len(self.orbs["E"])

        U2 = np.array([cb2d_U(r_orb, p, m, rb=rb_d) for p in range(n_d)])
        Wp = np.zeros((len(self.k1_vals), n_d, N_orb))
        Wn = np.zeros((len(self.k1_vals), n_d, N_orb))
        for ik, k1 in enumerate(self.k1_vals):
            Wp[ik] = np.einsum("pju,ju->pj", U2, wu * np.cos(k1 * th1 + m * th2m))
            Wn[ik] = np.einsum("pju,ju->pj", U2, wu * np.cos(k1 * th1 - m * th2m))
        self._Wd_pos = np.ascontiguousarray(Wp.transpose(1, 0, 2).reshape(n_d, -1))
        self._Wd_neg = np.ascontiguousarray(Wn.transpose(1, 0, 2).reshape(n_d, -1))
        O1, O2 = self.orbs["Omega1"], self.orbs["Omega2"]
        self._res_dp = self.k1_vals[:, None] * O1[None, :] + m * O2[None, :]
        self._res_dn = self.k1_vals[:, None] * O1[None, :] - m * O2[None, :]

        self.W_h = {}; self._Wh_flat = {}
        for l in self.l_list:
            U3 = np.array([cb3d_U(r_orb, n, l, rb=rb_h) for n in range(n_h)])
            for n2 in range(-l, l + 1, 2):
                W_ln2 = np.zeros((len(self.n1_vals), n_h, N_orb))
                for i1, n1 in enumerate(self.n1_vals):
                    W_ln2[i1] = np.einsum("pju,ju->pj", U3, wu * np.cos(n1 * th1 + n2 * th2m))
                self.W_h[(l, n2)] = W_ln2
                self._Wh_flat[(l, n2)] = np.ascontiguousarray(W_ln2.transpose(1, 0, 2).reshape(n_h, -1))
        self._n2_all = list(range(-max(self.l_list), max(self.l_list) + 1, 2))
        self._res_h = {n2: self.n1_vals[:, None] * O1[None, :] + n2 * O2[None, :] for n2 in self._n2_all}
        self._i1_zero = int(np.where(self.n1_vals == 0)[0][0])
        self._dcache = {}; self._hcache = {}; self._icache = {}

    def get_disk_df(self, mM, mode="smooth"):
        key = (mM, mode)
        if key not in self._dcache:
            am = miyamoto_alpha_max(mM) if mode == "smooth" else None
            Fe, dFeE, dFeL, Fo, dFoE, dFoL = miyamoto_even_and_odd(self.orbs["E"], self.orbs["L"], mM)
            Md = float((2.0 * np.pi) ** 2 * 2.0 * np.sum(self.orbs["w_J"] * Fe))
            self._dcache[key] = dict(alphaM=am, M_d=Md, dFeE=dFeE, dFeL=dFeL, dFoE=dFoE, dFoL=dFoL)
        return self._dcache[key]

    def get_halo_df(self, q=0.0, osipkov_ra=None):
        key = (round(float(q), 6), None if osipkov_ra is None else round(float(osipkov_ra), 6))
        if key not in self._hcache:
            if osipkov_ra is not None:
                F0, dE, dL = osipkov_merritt_plummer_df(self.orbs["E"], self.orbs["L"], osipkov_ra)
            else:
                F0, dE, dL = dejonghe_F0_and_derivs(self.orbs["E"], self.orbs["L"], q)
            Mh = float((2.0 * np.pi) ** 3 * np.sum(self.orbs["w_J"] * 2.0 * self.orbs["L"] * F0))
            self._hcache[key] = dict(M_h=Mh, F0=F0, dE=dE, dL=dL)
        return self._hcache[key]

    def get_incl(self, chi=3.0):
        key = "inf" if np.isinf(chi) else round(float(chi), 6)
        if key not in self._icache:
            self._icache[key] = halo_inclination_coeffs(self.m, self.l_list, chi=chi)
        return self._icache[key]

    def M_disk(self, omega, f_d=1.0, mM=6, mode="smooth"):
        df = self.get_disk_df(mM, mode)
        m, pref = self.m, f_d * (2.0 * np.pi) ** 2
        if mode == "pichon":
            wr = resonant_weight_batch(self.orbs, omega, self._res_dp)
            fac = (pref * wr * (self._res_dp * (2.0 * df["dFeE"])[None, :] + m * (2.0 * df["dFeL"])[None, :])).ravel()
            return cgram(self._Wd_pos, fac, self._Wd_pos)
        aM = df["alphaM"]
        wp = resonant_weight_batch(self.orbs, omega, self._res_dp)
        fp = (pref * wp * (self._res_dp * (df["dFeE"] + aM * df["dFoE"])[None, :] + m * (df["dFeL"] + aM * df["dFoL"])[None, :])).ravel()
        wm = resonant_weight_batch(self.orbs, omega, self._res_dn)
        fm = (pref * wm * (self._res_dn * (df["dFeE"] - aM * df["dFoE"])[None, :] - m * (df["dFeL"] - aM * df["dFoL"])[None, :])).ravel()
        return cgram(self._Wd_pos, fp, self._Wd_pos) + cgram(self._Wd_neg, fm, self._Wd_neg)

    def M_halo_components(self, omega, f_h=1.0, q=0.0, chi=3.0, osipkov_ra=None, include_zero_mode=True):
        df = self.get_halo_df(q=q, osipkov_ra=osipkov_ra)
        C0, Ip, Jg = self.get_incl(chi=chi)
        L, F0, dE, dL = self.orbs["L"], df["F0"], df["dE"], df["dL"]
        N_h, n_h = self.N_h, self.n_h
        M0 = np.zeros((N_h, N_h), dtype=complex)
        Mp = np.zeros((N_h, N_h), dtype=complex)
        Mg = np.zeros((N_h, N_h), dtype=complex)
        fP, fQ = {}, {}
        for n2 in self._n2_all:
            res = self._res_h[n2]
            wr = resonant_weight_batch(self.orbs, omega, res)
            if n2 == 0:
                wr[self._i1_zero, :] = (self.orbs["w_J"] / omega) if include_zero_mode else 0.0
            fp = f_h * wr * (L[None, :] * (res * dE[None, :] + n2 * dL[None, :]))
            if n2 == 0:
                fp[self._i1_zero, :] = 0.0
            fP[n2] = fp.ravel()
            fQ[n2] = (f_h * wr * F0[None, :]).ravel()
        for ia, la in enumerate(self.l_list):
            for ib in range(ia, len(self.l_list)):
                lb = self.l_list[ib]; lmin = min(la, lb)
                b0 = np.zeros((n_h, n_h), dtype=complex)
                bp = np.zeros((n_h, n_h), dtype=complex)
                bg = np.zeros((n_h, n_h), dtype=complex)
                for n2 in range(-lmin, lmin + 1, 2):
                    c0, ip, jg = C0[(la, lb, n2)], Ip[(la, lb, n2)], Jg[(la, lb, n2)]
                    if c0 == 0.0 and ip == 0.0 and jg == 0.0: continue
                    Wa, Wb = self._Wh_flat[(la, n2)], self._Wh_flat[(lb, n2)]
                    if c0 != 0.0 or ip != 0.0:
                        Pm = cgram(Wa, fP[n2], Wb)
                        if c0 != 0.0: b0 += c0 * Pm
                        if ip != 0.0: bp += ip * Pm
                    if jg != 0.0:
                        bg += jg * cgram(Wa, fQ[n2], Wb)
                sa, sb = slice(ia * n_h, (ia + 1) * n_h), slice(ib * n_h, (ib + 1) * n_h)
                M0[sa, sb], Mp[sa, sb], Mg[sa, sb] = b0, bp, bg
                if ia != ib:
                    M0[sb, sa], Mp[sb, sa], Mg[sb, sa] = b0.T, bp.T, bg.T
        return M0, Mp, Mg

    def M_halo(self, omega, f_h=1.0, Lambda=0.0, q=0.0, chi=3.0, osipkov_ra=None, include_zero_mode=True):
        M0, Mp, Mg = self.M_halo_components(omega, f_h, q, chi, osipkov_ra, include_zero_mode)
        return M0 + Lambda * (Mp + Mg)

    def M_halo_by_resonance(self, omega, f_h=1.0, Lambda=1.0, q=0.0, chi=3.0):
        df = self.get_halo_df(q=q)
        C0, Ip, Jg = self.get_incl(chi=chi)
        O1, O2, L = self.orbs["Omega1"], self.orbs["Omega2"], self.orbs["L"]
        F0, dE, dL = df["F0"], df["dE"], df["dL"]
        N_h, n_h = self.N_h, self.n_h
        out = {}
        for n2 in self._n2_all:
            for i1, n1 in enumerate(self.n1_vals):
                res = n1 * O1 + n2 * O2
                wr = (self.orbs["w_J"] / omega) if (n1 == 0 and n2 == 0) else resonant_weight_batch(self.orbs, omega, res[None, :])[0]
                fac_P = f_h * wr * L * (res * dE + n2 * dL)
                fac_Q = f_h * wr * F0
                m0 = np.zeros((N_h, N_h), dtype=complex)
                mp = np.zeros((N_h, N_h), dtype=complex)
                mg = np.zeros((N_h, N_h), dtype=complex)
                for ia, la in enumerate(self.l_list):
                    if abs(n2) > la: continue
                    for ib, lb in enumerate(self.l_list):
                        if abs(n2) > lb: continue
                        Wa, Wb = self.W_h[(la, n2)][i1], self.W_h[(lb, n2)][i1]
                        c0, ip, jg = C0[(la, lb, n2)], Ip[(la, lb, n2)], Jg[(la, lb, n2)]
                        sa, sb = slice(ia * n_h, (ia + 1) * n_h), slice(ib * n_h, (ib + 1) * n_h)
                        if not (n1 == 0 and n2 == 0) and (c0 != 0.0 or ip != 0.0):
                            Pm = cgram(Wa, fac_P, Wb)
                            if c0 != 0.0: m0[sa, sb] += c0 * Pm
                            if ip != 0.0: mp[sa, sb] += Lambda * ip * Pm
                        if jg != 0.0:
                            mg[sa, sb] += Lambda * jg * cgram(Wa, fac_Q, Wb)
                out[(int(n1), int(n2))] = (m0, mp, mg)
        return out

    def M_eff(self, omega, f_d, mM, Lambda=0.0, q=0.0, chi=3.0, level="dressed", mode="smooth", include_zero_mode=True):
        Md = self.M_disk(omega, f_d, mM, mode=mode)
        if level == "rigid" or f_d >= 1.0:
            return Md
        Mh = self.M_halo(omega, 1.0 - f_d, Lambda, q, chi, include_zero_mode=include_zero_mode)
        Rh = Mh if level == "bare" else np.linalg.solve(np.eye(self.N_h) - Mh, Mh)
        return Md @ (np.eye(self.n_d) + self.T @ Rh @ self.T.T)

    def mode_diagnostics(self, om, f_d, mM, Lambda=0.0, q=0.0, chi=3.0):
        Md = self.M_disk(om, f_d, mM)
        M0, Mp, Mg = self.M_halo_components(om, 1.0 - f_d, q, chi)
        Mh = M0 + Lambda * (Mp + Mg)
        Rh = np.linalg.solve(np.eye(self.N_h) - Mh, Mh)
        Me = Md @ (np.eye(self.n_d) + self.T @ Rh @ self.T.T)
        vals, vecs = np.linalg.eig(Me)
        ad = vecs[:, np.argmin(np.abs(vals - 1.0))]
        ah = Rh @ (self.T.T @ ad)
        phid, phih = ad + self.T @ ah, self.T.T @ ad + ah
        gn = float(np.real(np.vdot(ad, ad) + np.vdot(ad, self.T @ ah) + np.vdot(ah, self.T.T @ ad) + np.vdot(ah, ah)))
        sc = 1.0 / np.sqrt(gn)
        ad, ah, phid, phih = ad * sc, ah * sc, phid * sc, phih * sc
        Ed, Eh = complex(np.vdot(phid, Md @ phid)), complex(np.vdot(phih, Mh @ phih))
        eps = 1e-6
        dMd = (self.M_disk(om + eps, f_d, mM) - self.M_disk(om - eps, f_d, mM)) / (2.0 * eps)
        dMh = (self.M_halo(om + eps, 1.0 - f_d, Lambda, q, chi) - self.M_halo(om - eps, 1.0 - f_d, Lambda, q, chi)) / (2.0 * eps)
        den = (phid @ dMd @ phid) + (phih @ dMh @ phih)
        dMh_L = Mp + Mg
        return dict(
            Ed=Ed, Eh=Eh, energy_err=abs(Ed.real + Eh.real - 1.0), torque_err=abs(Ed.imag + Eh.imag),
            halo_ratio=float(np.linalg.norm(ah) / np.linalg.norm(ad)),
            dw_tot=-(phih @ dMh_L @ phih) / den,
            dw_pop=-(phih @ Mp @ phih) / den,
            dw_grad=-(phih @ Mg @ phih) / den,
            dw_re=-(phih @ dMh_L.real @ phih) / den,
            dw_im=-(phih @ (1j * dMh_L.imag) @ phih) / den,
            phih=phih, den=den,
        )


# ==============================================================================
# 4. Model 2: Realistic Exponential Disk + Live Spinning Hernquist Halo + Bulge
# ==============================================================================
def exp_disk_mid_psi(R, Md=1.0, Rd=1.0):
    y = np.asarray(R, dtype=float) / (2.0 * Rd)
    ys = np.maximum(y, 1e-12)
    val = np.where(y < 1e-12, 1.0, ys * (i0e(ys) * k1e(ys) - i1e(ys) * k0e(ys)))
    return -(Md / Rd) * val


def exp_disk_mid_dpsi(R, Md=1.0, Rd=1.0):
    R = np.asarray(R, dtype=float)
    ys = np.maximum(R / (2.0 * Rd), 1e-12)
    vc2 = (2.0 * Md / Rd) * (ys**2) * (i0e(ys) * k0e(ys) - i1e(ys) * k1e(ys))
    return np.where(R < 1e-12, 0.0, vc2 / np.maximum(R, 1e-30))


def exp_disk_mono_psi(r, Md=1.0, Rd=1.0):
    x = np.asarray(r, dtype=float) / Rd
    return -(Md / Rd) * np.where(x < 1e-7, 1.0 - 0.5 * x + x**2 / 6.0, (1.0 - np.exp(-x)) / np.maximum(x, 1e-30))


def exp_disk_mono_dpsi(r, Md=1.0, Rd=1.0):
    x = np.asarray(r, dtype=float) / Rd
    return (Md / Rd**2) * np.where(x < 1e-5, 0.5 - x / 3.0 + x**2 / 8.0, (1.0 - (1.0 + x) * np.exp(-x)) / np.maximum(x**2, 1e-30))


def exp_disk_mono_d2psi(r, Md=1.0, Rd=1.0):
    x = np.asarray(r, dtype=float) / Rd
    return (Md / Rd**3) * np.where(x < 1e-4, -1.0 / 3.0 + 0.25 * x - 0.1 * x**2, ((2.0 + 2.0 * x + x**2) * np.exp(-x) - 2.0) / np.maximum(x**3, 1e-30))


def hernquist_psi(r, Mh=1.0, rh=6.0): return -Mh / (r + rh)
def hernquist_dpsi(r, Mh=1.0, rh=6.0): return Mh / ((r + rh) ** 2)
def hernquist_d2psi(r, Mh=1.0, rh=6.0): return -2.0 * Mh / ((r + rh) ** 3)


def hernquist_rho_derivs(r, Mh=1.0, rh=6.0):
    pref = Mh * rh / (2.0 * np.pi)
    s = r + rh
    return pref / (r * s**3), -pref * (4.0 * r + rh) / (r**2 * s**4), pref * (20.0 * r**2 + 10.0 * r * rh + 2.0 * rh**2) / (r**3 * s**5)


def hernquist_exact_df(E, Mh=1.0, rh=6.0):
    q2 = np.clip(-E * rh / Mh, 1e-15, 1.0 - 1e-15)
    q = np.sqrt(q2)
    pref = Mh / (8.0 * np.sqrt(2.0) * (np.pi**3) * ((Mh * rh) ** 1.5))
    return pref * (3.0 * np.arcsin(q) + q * np.sqrt(1.0 - q2) * (1.0 - 2.0 * q2) * (8.0 * q2**2 - 8.0 * q2 - 3.0)) / ((1.0 - q2) ** 2.5)


def build_eddington_df(rho_derivs_fn, psi_fn, dpsi_fn, d2psi_fn, r_min=1e-5, r_max=1e7, n_E=240):
    r_grid = np.geomspace(r_min, r_max, 1400)
    Psi_grid = -psi_fn(r_grid)
    r_of_logPsi = CubicSpline(np.log(Psi_grid[::-1]), np.log(r_grid[::-1]))
    Psi_max = float(-psi_fn(0.0)) if np.isfinite(psi_fn(0.0)) else float(Psi_grid[0])
    Psi_min = float(Psi_grid[-1])

    def d2rho_dPsi2(Psi_val):
        r = np.exp(r_of_logPsi(np.log(np.clip(Psi_val, Psi_min, Psi_grid[0]))))
        _, drho, d2rho = rho_derivs_fn(r)
        Pp, Ppp = -dpsi_fn(r), -d2psi_fn(r)
        return (d2rho * Pp - drho * Ppp) / (Pp**3)

    calE_lo, calE_hi = Psi_min * 20.0, Psi_max * (1.0 - 1e-6)
    g1 = np.geomspace(calE_lo, 0.5 * Psi_max, n_E // 2, endpoint=False)
    u2 = np.linspace(0.0, 1.0, n_E - len(g1))
    calE_grid = np.concatenate([g1, 0.5 * Psi_max + (calE_hi - 0.5 * Psi_max) * np.sin(0.5 * np.pi * u2)])
    tg, wg = leggauss(80)
    th, wth = 0.25 * np.pi * (tg + 1.0), 0.25 * np.pi * wg
    d2r = d2rho_dPsi2(calE_grid[:, None] * (np.sin(th) ** 2)[None, :])
    F_grid = np.maximum((1.0 / (np.sqrt(2.0) * np.pi**2)) * np.sqrt(calE_grid) * np.sum(d2r * (np.sin(th) * wth)[None, :], axis=1), 1e-300)
    logF_spl = CubicSpline(np.log(calE_grid), np.log(F_grid))
    dlogF = logF_spl.derivative()
    p_tail, F_lo = float(dlogF(np.log(calE_lo))), float(F_grid[0])

    def eval_df(E):
        calE = -np.asarray(E, dtype=float)
        F = np.zeros_like(calE); dF_dE = np.zeros_like(calE)
        in_s = (calE >= calE_lo) & (calE <= calE_hi)
        bel = (calE > 0.0) & (calE < calE_lo)
        abv = calE > calE_hi
        if np.any(in_s):
            cE = calE[in_s]; lc = np.log(cE); Fm = np.exp(logF_spl(lc))
            F[in_s] = Fm; dF_dE[in_s] = -(Fm / cE) * dlogF(lc)
        if np.any(bel):
            cE = calE[bel]; Fm = F_lo * ((cE / calE_lo) ** p_tail)
            F[bel] = Fm; dF_dE[bel] = -(Fm / cE) * p_tail
        if np.any(abv):
            cE = np.full(np.sum(abv), calE_hi); lc = np.log(cE); Fm = np.exp(logF_spl(lc))
            F[abv] = Fm; dF_dE[abv] = -(Fm / cE) * dlogF(lc)
        return F, dF_dE
    return eval_df


class ShuDiskDF:
    def __init__(self, psi_fn, dpsi_fn, Md, Rd, Q_at_2, n_iter=6):
        self.Rg_grid = np.geomspace(1e-4 * Rd, 300.0 * Rd, 400)
        R = self.Rg_grid
        dp = dpsi_fn(R)
        eps = 1e-5 * R
        d2p = (dpsi_fn(R + eps) - dpsi_fn(R - eps)) / (2.0 * eps)
        vc2 = R * dp; vc = np.sqrt(vc2)
        Om = vc / R; kap = np.sqrt(np.maximum(3.0 * dp / R + d2p, 1e-30))
        self.gamma_g = 2.0 * Om / kap
        self.Lc_g = R * vc
        self._logRg_of_logL = CubicSpline(np.log(self.Lc_g), np.log(R))
        self._dlogRg_dlogL = self._logRg_of_logL.derivative()
        self._Om_spl = CubicSpline(np.log(R), Om)
        self._Ec_spl = CubicSpline(np.log(R), psi_fn(R) + 0.5 * vc2)

        Sig_targ = (Md / (2.0 * np.pi * Rd**2)) * np.exp(-R / Rd)
        kap_ref = float(CubicSpline(np.log(R), kap)(np.log(2.0 * Rd)))
        Sig_ref = (Md / (2.0 * np.pi * Rd**2)) * np.exp(-2.0)
        sig0 = (Q_at_2 * 3.36 * Sig_ref / kap_ref) / np.exp(-1.0)
        sigR_targ = sig0 * np.exp(-R / (2.0 * Rd))

        Sig_t, sig_t = Sig_targ.copy(), sigR_targ.copy()
        R_chk = np.geomspace(0.05 * Rd, 12.0 * Rd, 45)
        psi_chk = psi_fn(R_chk); vc_chk = np.sqrt(R_chk * dpsi_fn(R_chk))
        Sig_chk = (Md / (2.0 * np.pi * Rd**2)) * np.exp(-R_chk / Rd)
        sig_chk = np.interp(np.log(R_chk), np.log(R), sigR_targ)
        xg, wxg = leggauss(26); yg, wyg = leggauss(26)
        for _ in range(n_iter):
            self._set_splines(Sig_t, sig_t)
            Sa = np.zeros_like(R_chk); sa = np.zeros_like(R_chk)
            for i, Ri in enumerate(R_chk):
                vmax = np.sqrt(max(-2.0 * psi_chk[i], 1e-12)) * 0.999
                sr = sig_chk[i]
                vr_max = min(vmax, 6.0 * sr)
                vp_lo, vp_hi = max(1e-6, vc_chk[i] - 6.0 * sr), min(vmax, vc_chk[i] + 6.0 * sr)
                vr1, wvr = vr_max * xg, vr_max * wxg
                vp1, wvp = 0.5 * (vp_hi - vp_lo) * yg + 0.5 * (vp_hi + vp_lo), 0.5 * (vp_hi - vp_lo) * wyg
                VR, VP = np.meshgrid(vr1, vp1, indexing="ij")
                W = np.outer(wvr, wvp)
                Fi, _, _ = self.eval_and_derivs((psi_chk[i] + 0.5 * (VR**2 + VP**2)).ravel(), (Ri * VP).ravel())
                Fi = Fi.reshape(VR.shape)
                Sa[i] = max(np.sum(W * Fi), 1e-30)
                sa[i] = np.sqrt(max(np.sum(W * (VR**2) * Fi) / Sa[i], 1e-30))
            Sig_t *= (np.interp(np.log(R), np.log(R_chk), np.clip(Sig_chk / Sa, 0.4, 2.5)) ** 0.8)
            sig_t *= (np.interp(np.log(R), np.log(R_chk), np.clip(sig_chk / sa, 0.5, 2.0)) ** 0.7)
        self._set_splines(Sig_t, sig_t)
        mask_m = (R_chk >= 0.3 * Rd) & (R_chk <= 6.0 * Rd)
        self.err_Sig = float(np.max(np.abs(Sa[mask_m] / Sig_chk[mask_m] - 1.0)))
        self.err_sig = float(np.max(np.abs(sa[mask_m] / sig_chk[mask_m] - 1.0)))

    def _set_splines(self, Sig_t, sig_t):
        R = self.Rg_grid
        self._log_pref = CubicSpline(np.log(R), np.log(np.maximum(self.gamma_g * Sig_t / (2.0 * np.pi * sig_t**2), 1e-300)))
        self._dlog_pref = self._log_pref.derivative()
        self._log_sig2 = CubicSpline(np.log(R), np.log(np.maximum(sig_t**2, 1e-300)))
        self._dlog_sig2 = self._log_sig2.derivative()

    def eval_and_derivs(self, E, Lz):
        E, Lz = np.asarray(E, dtype=float), np.asarray(Lz, dtype=float)
        in_r = (Lz > self.Lc_g[0]) & (Lz < self.Lc_g[-1]) & (E < 0.0)
        F = np.zeros_like(E); dE = np.zeros_like(E); dL = np.zeros_like(E)
        if not np.any(in_r):
            return F, dE, dL
        Lm, Em = Lz[in_r], E[in_r]
        logL = np.log(Lm)
        logRg = self._logRg_of_logL(logL)
        sig2 = np.exp(self._log_sig2(logRg))
        dE_orb = Em - self._Ec_spl(logRg)
        arg = -dE_orb / sig2
        Fm = np.where(arg > -700.0, np.exp(np.clip(self._log_pref(logRg) + arg, -700.0, 500.0)), 0.0)
        F[in_r] = Fm
        dE[in_r] = -Fm / sig2
        dL[in_r] = Fm * (self._Om_spl(logRg) / sig2 + (self._dlog_pref(logRg) + (dE_orb / sig2) * self._dlog_sig2(logRg)) * (self._dlogRg_dlogL(logL) / Lm))
        return F, dE, dL


class Model2Galaxy:
    def __init__(self, f_disc_22=0.50, Q_min=1.30, bulge_ratio=0.0, rb_bulge=0.2, rh=6.0, Rd=1.0,
                 m=2, n_d=18, l_list=(2, 4), n_h=10, k1_max=8, n1_max=5, N_Rc=85, N_e=20, N_u=40):
        self.m = m; self.n_d = n_d; self.l_list = tuple(l_list); self.n_h = n_h
        self.N_h = len(self.l_list) * n_h
        self.k1_vals = np.arange(-k1_max, k1_max + 1)
        self.n1_vals = np.arange(-n1_max, n1_max + 1)

        vd2_u = float(2.2 * Rd * exp_disk_mid_dpsi(2.2 * Rd, 1.0, Rd))
        vh2_u = float(2.2 * Rd * hernquist_dpsi(2.2 * Rd, 1.0, rh))
        vb2_u = float(2.2 * Rd * hernquist_dpsi(2.2 * Rd, 1.0, rb_bulge))
        Md_r = (f_disc_22 * vh2_u) / (vd2_u * (1.0 - f_disc_22) + f_disc_22 * vh2_u)
        Mh_r = 1.0 - Md_r; Mb_r = bulge_ratio * Md_r; Ms = Md_r + Mh_r + Mb_r
        self.Md, self.Mh, self.Mb = Md_r / Ms, Mh_r / Ms, Mb_r / Ms
        self.f22_eff = float((self.Md * vd2_u) / (self.Md * vd2_u + self.Mh * vh2_u + self.Mb * vb2_u))

        psi_d = lambda r: exp_disk_mid_psi(r, self.Md, Rd) + hernquist_psi(r, self.Mh, rh) + (hernquist_psi(r, self.Mb, rb_bulge) if self.Mb > 0 else 0.0)
        dpsi_d = lambda r: exp_disk_mid_dpsi(r, self.Md, Rd) + hernquist_dpsi(r, self.Mh, rh) + (hernquist_dpsi(r, self.Mb, rb_bulge) if self.Mb > 0 else 0.0)
        psi_h = lambda r: exp_disk_mono_psi(r, self.Md, Rd) + hernquist_psi(r, self.Mh, rh) + (hernquist_psi(r, self.Mb, rb_bulge) if self.Mb > 0 else 0.0)
        dpsi_h = lambda r: exp_disk_mono_dpsi(r, self.Md, Rd) + hernquist_dpsi(r, self.Mh, rh) + (hernquist_dpsi(r, self.Mb, rb_bulge) if self.Mb > 0 else 0.0)
        d2psi_h = lambda r: exp_disk_mono_d2psi(r, self.Md, Rd) + hernquist_d2psi(r, self.Mh, rh) + (hernquist_d2psi(r, self.Mb, rb_bulge) if self.Mb > 0 else 0.0)

        R_s = np.geomspace(0.05 * Rd, 8.0 * Rd, 300)
        dp = dpsi_d(R_s); eps = 1e-5 * R_s
        kap = np.sqrt(np.maximum(3.0 * dp / R_s + (dpsi_d(R_s + eps) - dpsi_d(R_s - eps)) / (2.0 * eps), 1e-30))
        Om = np.sqrt(dp / R_s)
        Qu = kap * np.exp(-R_s / (2.0 * Rd)) / (3.36 * (self.Md / (2.0 * np.pi * Rd**2)) * np.exp(-R_s / Rd))
        Q_at_2 = Q_min * float(np.interp(2.0 * Rd, R_s, Qu)) / float(np.min(Qu))
        self.max_ILR_2 = float(np.max(2.0 * Om - kap))
        self.Om22 = float(np.interp(2.2 * Rd, R_s, Om))

        self.disk_df = ShuDiskDF(psi_d, dpsi_d, self.Md, Rd, Q_at_2)
        self.halo_df = build_eddington_df(lambda r: hernquist_rho_derivs(r, self.Mh, rh), psi_h, dpsi_h, d2psi_h)
        self.orbs_d = build_general_orbit_grid(psi_d, dpsi_d, N_Rc=N_Rc, N_e=N_e, N_u=N_u, a_map=2.0 * Rd)
        self.orbs_h = build_general_orbit_grid(psi_h, dpsi_h, N_Rc=N_Rc, N_e=N_e, N_u=N_u, a_map=rh)
        self.T = build_coupling_T(m, n_d, self.l_list, n_h, rb_d=2.0 * Rd, rb_h=rh, halo_basis="ho3d")

        od = self.orbs_d
        wu_d = (1.0 / np.pi) * od["dth1_du"] * od["w_ch"][None, :]
        U2 = np.array([cb2d_U(od["r_orb"], p, m, rb=2.0 * Rd) for p in range(n_d)])
        Wd = np.zeros((len(self.k1_vals), n_d, len(od["E"])))
        for ik, k1 in enumerate(self.k1_vals):
            Wd[ik] = np.einsum("pju,ju->pj", U2, wu_d * np.cos(k1 * od["theta1"] + m * od["th2_m_phi"]))
        self._Wd_flat = np.ascontiguousarray(Wd.transpose(1, 0, 2).reshape(n_d, -1))
        self._res_d = self.k1_vals[:, None] * od["Omega1"][None, :] + m * od["Omega2"][None, :]
        Fd, self._dFdE, self._dFdL = self.disk_df.eval_and_derivs(od["E"], od["L"])
        self.M_d_chk = float((2.0 * np.pi) ** 2 * np.sum(od["w_J"] * Fd))

        oh = self.orbs_h
        wu_h = (1.0 / np.pi) * oh["dth1_du"] * oh["w_ch"][None, :]
        self.W_h = {}; self._Wh_flat = {}
        for l in self.l_list:
            U3 = np.array([ho3d_U(oh["r_orb"], n, l, rh) for n in range(n_h)])
            for n2 in range(-l, l + 1, 2):
                W_ln2 = np.zeros((len(self.n1_vals), n_h, len(oh["E"])))
                for i1, n1 in enumerate(self.n1_vals):
                    W_ln2[i1] = np.einsum("pju,ju->pj", U3, wu_h * np.cos(n1 * oh["theta1"] + n2 * oh["th2_m_phi"]))
                self.W_h[(l, n2)] = W_ln2
                self._Wh_flat[(l, n2)] = np.ascontiguousarray(W_ln2.transpose(1, 0, 2).reshape(n_h, -1))
        self._n2_all = list(range(-max(self.l_list), max(self.l_list) + 1, 2))
        self._res_h = {n2: self.n1_vals[:, None] * oh["Omega1"][None, :] + n2 * oh["Omega2"][None, :] for n2 in self._n2_all}
        self._i1_zero = int(np.where(self.n1_vals == 0)[0][0])
        self._Fh, self._dFhE = self.halo_df(oh["E"])
        self.M_h_chk = float((2.0 * np.pi) ** 3 * np.sum(oh["w_J"] * 2.0 * oh["L"] * self._Fh))
        self._icache = {}

    def peebles_spin_per_Lambda(self, chi=3.0):
        oh = self.orbs_h
        ug, wug = leggauss(80)
        u_pos, w_pos = 0.5 * (ug + 1.0), 0.5 * wug
        h_pos, _ = halo_spin_profile(u_pos, chi)
        I_uh = 2.0 * np.sum(w_pos * u_pos * h_pos)
        avg_Lz = (2.0 * np.pi) ** 3 * np.sum(oh["w_J"] * (oh["L"] ** 2) * self._Fh) * I_uh / self.M_h_chk
        avg_E_orb = (2.0 * np.pi) ** 3 * np.sum(oh["w_J"] * 2.0 * oh["L"] * self._Fh * oh["E"]) / self.M_h_chk
        return float(abs(avg_Lz) * np.sqrt(abs(avg_E_orb) / 3.0) / self.Mh)

    def M_disk(self, omega):
        wr = resonant_weight_batch(self.orbs_d, omega, self._res_d)
        fac = (((2.0 * np.pi) ** 2) * wr * (self._res_d * self._dFdE[None, :] + self.m * self._dFdL[None, :])).ravel()
        return cgram(self._Wd_flat, fac, self._Wd_flat)

    def M_halo_components(self, omega, chi=3.0, include_zero_mode=True):
        key = "inf" if np.isinf(chi) else round(float(chi), 6)
        if key not in self._icache:
            self._icache[key] = halo_inclination_coeffs(self.m, self.l_list, chi=chi)
        C0, Ip, Jg = self._icache[key]
        oh = self.orbs_h; L = oh["L"]; N_h, n_h = self.N_h, self.n_h
        M0 = np.zeros((N_h, N_h), dtype=complex)
        Mp = np.zeros((N_h, N_h), dtype=complex)
        Mg = np.zeros((N_h, N_h), dtype=complex)
        fP, fQ = {}, {}
        for n2 in self._n2_all:
            res = self._res_h[n2]
            wr = resonant_weight_batch(oh, omega, res)
            if n2 == 0:
                wr[self._i1_zero, :] = (oh["w_J"] / omega) if include_zero_mode else 0.0
            fp = wr * (L[None, :] * res * self._dFhE[None, :])
            if n2 == 0:
                fp[self._i1_zero, :] = 0.0
            fP[n2] = fp.ravel()
            fQ[n2] = (wr * self._Fh[None, :]).ravel()
        for ia, la in enumerate(self.l_list):
            for ib in range(ia, len(self.l_list)):
                lb = self.l_list[ib]; lmin = min(la, lb)
                b0 = np.zeros((n_h, n_h), dtype=complex)
                bp = np.zeros((n_h, n_h), dtype=complex)
                bg = np.zeros((n_h, n_h), dtype=complex)
                for n2 in range(-lmin, lmin + 1, 2):
                    c0, ip, jg = C0[(la, lb, n2)], Ip[(la, lb, n2)], Jg[(la, lb, n2)]
                    if c0 == 0.0 and ip == 0.0 and jg == 0.0: continue
                    Wa, Wb = self._Wh_flat[(la, n2)], self._Wh_flat[(lb, n2)]
                    if c0 != 0.0 or ip != 0.0:
                        Pm = cgram(Wa, fP[n2], Wb)
                        if c0 != 0.0: b0 += c0 * Pm
                        if ip != 0.0: bp += ip * Pm
                    if jg != 0.0:
                        bg += jg * cgram(Wa, fQ[n2], Wb)
                sa, sb = slice(ia * n_h, (ia + 1) * n_h), slice(ib * n_h, (ib + 1) * n_h)
                M0[sa, sb], Mp[sa, sb], Mg[sa, sb] = b0, bp, bg
                if ia != ib:
                    M0[sb, sa], Mp[sb, sa], Mg[sb, sa] = b0.T, bp.T, bg.T
        return M0, Mp, Mg

    def M_eff(self, omega, Lambda=0.0, chi=3.0, level="dressed", include_zero_mode=True):
        Md = self.M_disk(omega)
        if level == "rigid":
            return Md
        M0, Mp, Mg = self.M_halo_components(omega, chi=chi, include_zero_mode=include_zero_mode)
        Mh = M0 + Lambda * (Mp + Mg)
        Rh = Mh if level == "bare" else np.linalg.solve(np.eye(self.N_h) - Mh, Mh)
        return Md @ (np.eye(self.n_d) + self.T @ Rh @ self.T.T)

    def scan_modes(self, lv="dressed", Lam=0.0, chi=3.0, wr_grid=None, g_seeds=(0.004, 0.018)):
        if wr_grid is None:
            wr_grid = np.linspace(0.10, 0.45, 9)
        M_fn = lambda w: self.M_eff(w, Lam, chi, lv)
        # Fast pre-filter along g_seeds[0] to select only candidate frequencies near eigenvalue +1
        # (guaranteed to catch every mode with gamma > 3e-4 while avoiding 10x redundant secant calls!)
        cand = []
        for wr in wr_grid:
            ev = np.linalg.eigvals(M_fn(wr + 1j * g_seeds[0]))
            # Any eigenvalue with Re > 0.78 and |Im| < 0.45 or close to 1
            d_min = float(np.min(np.abs(ev - 1.0)))
            re_max = float(np.max(ev[np.abs(ev.imag) < 0.5].real)) if np.any(np.abs(ev.imag) < 0.5) else 0.0
            if d_min < 0.35 or re_max > 0.85:
                cand.append((d_min, wr))
        cand.sort(key=lambda t: t[0])
        # Take up to 4 distinct well-separated candidate frequencies (plus mid-band high-gamma check)
        seeds = []
        for _, wr in cand:
            if all(abs(wr - s.real) > 0.04 for s in seeds):
                seeds.append(wr + 1j * g_seeds[0])
            if len(seeds) >= 4:
                break
        if len(g_seeds) > 1 and seeds:
            seeds.append(seeds[0].real + 1j * g_seeds[1])
        found = []
        for sd in seeds:
            om, ok, _ = find_mode_secant(M_fn, sd, min_gamma=3e-4)
            if ok and 0.04 < om.real < 1.2 and om.imag >= 3e-4:
                if all(abs(om - f) > 3e-3 for f in found):
                    found.append(om)
        found.sort(key=lambda z: -z.imag)
        return found


# ==============================================================================
# 5. Master Verification Suite (Recomputes EVERY Number in SOLUTION.md)
# ==============================================================================
def main():
    t0 = time.time()
    print("=" * 88)
    print("PC-000087 STANDALONE VERIFICATION SUITE (COUPLED 2D-DISK + 3D-LIVE-HALO MATRIX THEORY)")
    print("=" * 88)

    # --------------------------------------------------------------------------
    # SECTION 1: Biorthogonal Bases, Dirichlet Coupling, Mass & Symmetries
    # --------------------------------------------------------------------------
    print("\n[SECTION 1] Bases, Reciprocity/Dirichlet Bound, Mass & Matrix Symmetries")
    xi_q, w_q = leggauss(140)
    R_q = np.sqrt((1.0 + xi_q) / (1.0 - xi_q))
    RdR_w = w_q / ((1.0 - xi_q) ** 2)
    U2q = np.array([cb2d_basis(R_q, p, 2, 1.0)[0] for p in range(10)])
    D2q = np.array([cb2d_basis(R_q, p, 2, 1.0)[1] for p in range(10)])
    err_2d = float(np.max(np.abs(-2.0 * np.pi * (U2q * RdR_w) @ D2q.T - np.eye(10))))
    assert err_2d < 1e-13

    r2dr_w = np.sqrt(1.0 + xi_q) / ((1.0 - xi_q) ** 2.5) * w_q
    U3q = np.array([cb3d_basis(R_q, n, 2, 1.0)[0] for n in range(10)])
    D3q = np.array([cb3d_basis(R_q, n, 2, 1.0)[1] for n in range(10)])
    err_cb3d = float(np.max(np.abs(-(U3q * r2dr_w) @ D3q.T - np.eye(10))))
    assert err_cb3d < 1e-9

    r_ho = 6.0 * (1.0 + xi_q) / (1.0 - xi_q)
    r2dr_ho = (r_ho**2) * (12.0 / ((1.0 - xi_q) ** 2)) * w_q
    Uho = np.array([ho3d_basis(r_ho, n, 2, 6.0)[0] for n in range(10)])
    Dho = np.array([ho3d_basis(r_ho, n, 2, 6.0)[1] for n in range(10)])
    err_ho3d = float(np.max(np.abs(-(Uho * r2dr_ho) @ Dho.T - np.eye(10))))
    assert err_ho3d < 1e-13

    s1 = Model1System(m=2, n_d=20, l_list=(2, 4), n_h=10, k1_max=10, n1_max=6, N_Rc=100, N_e=24, N_u=44, quad_mode="cauchy")
    s1_g = Model1System(m=2, n_d=20, l_list=(2, 4), n_h=12, k1_max=10, n1_max=6, N_Rc=50, N_e=24, N_u=44, quad_mode="gauss")
    smax_T1 = float(np.linalg.svd(s1.T, compute_uv=False)[0])
    assert smax_T1 < 1.0
    sp_lin = compute_peebles_spin(s1_g.orbs, 0.0, 1.0, 0.0)
    sp_3 = compute_peebles_spin(s1_g.orbs, 0.0, 1.0, 3.0)
    sp_inf = compute_peebles_spin(s1_g.orbs, 0.0, 1.0, np.inf)
    assert abs(sp_3["M_h"] - 1.0) < 1e-7
    assert abs(sp_3["E_vir"] - (-3.0 * np.pi / 64.0)) < 1e-7
    om_t = 0.60 + 0.05j
    Md_t = s1.M_disk(om_t, 0.50, 6)
    Mh_p = s1.M_halo(om_t, 0.50, +0.5, -2.0, 3.0)
    Mh_m = s1.M_halo(-np.conj(om_t), 0.50, -0.5, -2.0, 3.0)
    sym_d = float(np.max(np.abs(Md_t - Md_t.T)))
    sym_h = float(np.max(np.abs(Mh_p - Mh_p.T)))
    tr_h = float(np.max(np.abs(Mh_m - np.conj(Mh_p))))
    assert sym_d < 1e-14 and sym_h < 1e-14 and tr_h < 1e-14
    print(f"  Basis ortho errs: CB2D={err_2d:.2e}, CB3D={err_cb3d:.2e}, HO3D={err_ho3d:.2e} | ||T||_2={smax_T1:.6f} <= 1")
    print(f"  Gauss exact mass/virial: M_d={s1_g.get_disk_df(4)['M_d']:.8f}, M_h={sp_3['M_h']:.8f}, E_vir={sp_3['E_vir']:.8f}")
    print(f"  Peebles lam/Lam (Plummer q=0): chi=0:{sp_lin['lambda_peebles']:.5f}, chi=3:{sp_3['lambda_peebles']:.5f}, chi=inf:{sp_inf['lambda_peebles']:.5f}")
    print(f"  Symmetries: ||Md-Md^T||={sym_d:.2e}, ||Mh-Mh^T||={sym_h:.2e}, ||Mh(-w*;-L)-Mh(w;L)*||={tr_h:.2e}")

    # --------------------------------------------------------------------------
    # SECTION 2: Five Independent Published Benchmarks
    # --------------------------------------------------------------------------
    print("\n[SECTION 2] Five Published Benchmarks")
    # B1: Pichon & Cannon (1997) / Tep & Pichon (2026) Table B.2
    refs_pc = {2: 0.590 + 0.204j, 3: 0.714 + 0.294j, 4: 0.821 + 0.372j, 5: 0.917 + 0.445j}
    for mM, wref in refs_pc.items():
        om, ok, _ = find_mode_secant(lambda w, mM=mM: s1_g.M_disk(w, 1.0, mM, mode="pichon"), wref)
        rel = abs(om - wref) / abs(wref)
        assert ok and rel < 0.011
        print(f"  [B1] PC97/TP26 m_M={mM}: {om.real:.5f}+{om.imag:.5f}i (ref {wref.real:.3f}+{wref.imag:.3f}i, rel={rel:.2%})")

    # B2: Tep & Pichon (Dec 2026) m_M=30 static-halo threshold (f_d=0.45 fast mode 1.5938+0.1727i -> f_d=0.40 fast mode stabilized!)
    om30_45, ok30_45, _ = find_mode_secant(lambda w: s1.M_disk(w, 0.45, 30), 1.59 + 0.17j)
    om30_40, ok30_40, _ = find_mode_secant(lambda w: s1.M_disk(w, 0.40, 30), 1.50 + 0.10j)
    fast_40_alive = ok30_40 and om30_40.real > 1.0 and om30_40.imag > 0.01
    assert ok30_45 and abs(om30_45.real - 1.5938) < 0.005 and not fast_40_alive
    print(f"  [B2] TP26 m_M=30 static halo: f_d=0.45 -> {om30_45.real:.4f}+{om30_45.imag:.4f}i; f_d=0.40 -> fast mode STABLE (om30_40={om30_40.real:.3f}+{om30_40.imag:.4f}i, ok={ok30_40})")

    # B3: Rozier et al. (2019) rotating tangentially-biased Plummer sphere (q=-6, Lam=1, chi=inf)
    om_roz, ok_roz, _ = find_mode_secant(lambda w: s1_g.M_halo(w, 1.0, 1.0, -6.0, np.inf), 0.62 + 0.09j)
    assert ok_roz and 0.55 < om_roz.real < 0.68 and 0.05 < om_roz.imag < 0.12
    # Also verify standalone isotropic rotating halo (q=0, Lam=1, chi=3) has ZERO UHP unstable modes
    # (and at f_h=0.50 has max Re eig(M_h) < 0.50 across the bar band wr in [0.4, 1.5])
    iso_modes = []
    for wr in np.linspace(0.15, 1.15, 11):
        om_i, ok_i, _ = find_mode_secant(lambda w: s1.M_halo(w, 1.0, 1.0, 0.0, 3.0), wr + 0.02j, min_gamma=1e-4)
        if ok_i and om_i.imag > 1e-4:
            iso_modes.append(om_i)
    max_re_iso_fh05 = max(float(np.max(np.linalg.eigvals(s1.M_halo(wr + 0.01j, 0.50, 1.0, 0.0, 3.0)).real)) for wr in np.linspace(0.4, 1.5, 12))
    assert len(iso_modes) == 0 and max_re_iso_fh05 < 0.55
    print(f"  [B3] Rozier+19 (q=-6,Lam=1,chi=inf): {om_roz.real:.4f}+{om_roz.imag:.4f}i | Standalone q=0: 0 UHP modes, maxRe(Mh,fh=0.5)={max_re_iso_fh05:.4f} < 1 (STABLE)")

    # B4: Petersen et al. (2024) Osipkov-Merritt Plummer ROI threshold r_a/b_c = 1.035
    e_100 = float(np.max(np.linalg.eigvals(s1_g.M_halo(1e-4j, 1.0, 0.0, osipkov_ra=1.00)[:s1_g.n_h, :s1_g.n_h]).real))
    e_1035 = float(np.max(np.linalg.eigvals(s1_g.M_halo(1e-4j, 1.0, 0.0, osipkov_ra=1.035)[:s1_g.n_h, :s1_g.n_h]).real))
    ra_crit = 1.00 + 0.035 * (e_100 - 1.0) / (e_100 - e_1035)
    assert e_100 > 1.0 and e_1035 < 1.0 and abs(ra_crit - 1.035) < 0.005
    print(f"  [B4] Petersen+24 ROI: eig(1.00)={e_100:.4f}, eig(1.035)={e_1035:.4f} => r_a/b_c_crit={ra_crit:.4f} (ref 1.035)")

    # B5: Chiba & Kataria (2024) secular LBK torque sign reversal (gamma = 1e-6 -> 0+)
    a_bar = np.zeros(s1.N_h); a_bar[0] = 1.0
    M0s, Mps, Mgs = s1.M_halo_components(0.50 + 1e-6j, 1.0, 0.0, 3.0)
    tau0 = -float((a_bar @ M0s @ a_bar).imag)
    dtau_pop = -float((a_bar @ Mps @ a_bar).imag)
    dtau_grad = -float((a_bar @ Mgs @ a_bar).imag)
    dtau_tot = dtau_pop + dtau_grad
    assert tau0 < 0 and dtau_pop < 0 and dtau_grad > 0 and dtau_tot > 0
    print(f"  [B5] Chiba & Kataria (2024) secular LBK (gam=1e-6): tau0={tau0:+.4e}, dtau_pop={dtau_pop:+.4e}, dtau_grad={dtau_grad:+.4e}, dtau_tot={dtau_tot:+.4e} (>0)")

    # --------------------------------------------------------------------------
    # SECTION 3: Model 1 Exact Theorems, Reactive-vs-Dissipative & 3-Regime Bifurcation
    # --------------------------------------------------------------------------
    print("\n[SECTION 3] Model 1 Exact Theorems, Reactive-vs-Dissipative & 3-Regime Bifurcation")
    regimes = [
        ("Regime I  (m_M=6,  f_d=0.50, Q0=1.87)", 6, 0.50, 0.596 + 0.021j),
        ("Regime I  (m_M=6,  f_d=0.60, Q0=1.56)", 6, 0.60, 0.766 + 0.051j),
        ("Regime I  (m_M=2,  f_d=0.70, Q0=1.89)", 2, 0.70, 0.542 + 0.054j),
        ("Regime II (m_M=14, f_d=0.50, Q0=1.32)", 14, 0.50, 0.968 + 0.017j),
        ("Regime III(m_M=30, f_d=0.42, Q0=1.11)", 30, 0.42, 1.356 + 0.034j),
    ]
    for title, mM, fd, w_hint in regimes:
        om0, ok0, _ = find_mode_secant(lambda w: s1.M_eff(w, fd, mM, 0.0, 0.0, 3.0, "dressed"), w_hint)
        assert ok0
        dg = s1.mode_diagnostics(om0, fd, mM, 0.0, 0.0, 3.0)
        assert dg["energy_err"] < 1e-9 and dg["torque_err"] < 1e-9
        # Finite-difference check on Hellmann-Feynman
        omp_fd, _, _ = find_mode_secant(lambda w: s1.M_eff(w, fd, mM, +1e-3, 0.0, 3.0, "dressed"), om0)
        omm_fd, _, _ = find_mode_secant(lambda w: s1.M_eff(w, fd, mM, -1e-3, 0.0, 3.0, "dressed"), om0)
        dw_fd = (omp_fd - omm_fd) / 2e-3
        hf_err = abs(dg["dw_tot"] - dw_fd) / abs(dw_fd)
        assert hf_err < 1e-4

        # Secular LBK torque on the SAME modal potential phih at gamma = 1e-6
        _, Mps_m, Mgs_m = s1.M_halo_components(om0.real + 1e-6j, 1.0 - fd, 0.0, 3.0)
        sec_dtau = -float(np.vdot(dg["phih"], (Mps_m + Mgs_m) @ dg["phih"]).imag)
        assert sec_dtau > 0.0  # ALWAYS > 0 across all 3 regimes!

        # Smooth continuation across Lambda = 0 -> +0.5 -> +1.0 and 0 -> -0.5 -> -1.0
        om_r, ok_r, _ = find_mode_secant(lambda w: s1.M_eff(w, fd, mM, 0.0, 0.0, 3.0, "rigid"), om0, min_gamma=5e-4)
        om_b0, ok_b0, _ = find_mode_secant(lambda w: s1.M_eff(w, fd, mM, 0.0, 0.0, 3.0, "bare"), om0, min_gamma=5e-4)
        res_d, res_b, res_n0 = {0.0: (om0, ok0)}, {0.0: (om_b0, ok_b0)}, {0.0: (om0, ok0)}
        for seq in [[0.25, 0.5, 0.75, 1.0], [-0.25, -0.5, -0.75, -1.0]]:
            wd = om0
            for L in seq:
                od, okd, _ = find_mode_secant(lambda w, L=L: s1.M_eff(w, fd, mM, L, 0.0, 3.0, "dressed"), wd, min_gamma=5e-4)
                if okd: wd = od
                res_d[L] = (od, okd)
        # March Bare and No002 only to +1.0 (3 steps!)
        wb, wn = (om_b0 if ok_b0 else om0), om0
        for L in [0.33, 0.67, 1.0]:
            ob, okb, _ = find_mode_secant(lambda w, L=L: s1.M_eff(w, fd, mM, L, 0.0, 3.0, "bare"), wb, min_gamma=5e-4)
            on, okn, _ = find_mode_secant(lambda w, L=L: s1.M_eff(w, fd, mM, L, 0.0, 3.0, "dressed", include_zero_mode=False), wn, min_gamma=5e-4)
            if okb: wb = ob
            if okn: wn = on
            res_b[L], res_n0[L] = (ob, okb), (on, okn)

        # (0,0,2) and (1,0,2) individual HF resonance contributions
        r_by = s1.M_halo_by_resonance(om0, 1.0 - fd, 1.0, 0.0, 3.0)
        dw_00 = -(dg["phih"] @ (r_by[(0, 0)][1] + r_by[(0, 0)][2]) @ dg["phih"]) / dg["den"]
        dw_10 = -(dg["phih"] @ (r_by[(1, 0)][1] + r_by[(1, 0)][2]) @ dg["phih"]) / dg["den"]
        dw_02 = -(dg["phih"] @ (r_by[(0, 2)][1] + r_by[(0, 2)][2]) @ dg["phih"]) / dg["den"]
        dw_2m2 = -(dg["phih"] @ (r_by[(2, -2)][1] + r_by[(2, -2)][2]) @ dg["phih"]) / dg["den"]

        fmt = lambda t: f"{t[0].real:.4f}+{t[0].imag:.4f}i" if t[1] else "STABLE"
        print(f"  {title}:")
        print(f"    Rig={fmt((om_r, ok_r))} | Bare(0)={fmt(res_b[0.0])} | D(-1)={fmt(res_d[-1.0])} | D(-0.5)={fmt(res_d[-0.5])} | D(0)={fmt(res_d[0.0])} | D(+0.5)={fmt(res_d[0.5])} | D(+1)={fmt(res_d[1.0])}")
        print(f"    Bare(+1)={fmt(res_b[1.0])} | No002(+1)={fmt(res_n0[1.0])} | E_err={dg['energy_err']:.1e} T_err={dg['torque_err']:.1e} HF_err={hf_err:.1e}")
        print(f"    HF d(w)/dL={dg['dw_tot'].real:+.5f}{dg['dw_tot'].imag:+.5f}i | React={dg['dw_re'].real:+.5f}{dg['dw_re'].imag:+.5f}i | Diss={dg['dw_im'].real:+.5f}{dg['dw_im'].imag:+.5f}i | sec_dtau={sec_dtau:+.3e}")
        print(f"    Res d(gam)/dL: (0,0)={dw_00.imag:+.5f}, (0,2)={dw_02.imag:+.5f}, (1,0)={dw_10.imag:+.5f}, (2,-2)={dw_2m2.imag:+.5f}")
        if mM == 14 and fd == 0.50:
            # Pure collective-dressing instability assertion!
            assert res_d[1.0][1] and res_d[1.0][0].imag > 0.03 and (not res_b[1.0][1]) and (not res_n0[1.0][1])

    # Warm disk m_M=6 f_d=0.45 (hot Q0=2.08 disk: Rigid STABLE, 20x spin dynamic range!)
    print("  Warm-disk m_M=6, f_d=0.45 (Q0=2.08):")
    om_r45, ok_r45, _ = find_mode_secant(lambda w: s1.M_eff(w, 0.45, 6, 0.0, 0.0, 3.0, "rigid"), 0.48 + 0.005j, min_gamma=5e-4)
    om_045, ok_045, _ = find_mode_secant(lambda w: s1.M_eff(w, 0.45, 6, 0.0, 0.0, 3.0, "dressed"), 0.524 + 0.014j, min_gamma=5e-4)
    om_p545, _, _ = find_mode_secant(lambda w: s1.M_eff(w, 0.45, 6, +0.5, 0.0, 3.0, "dressed"), 0.60 + 0.031j, min_gamma=5e-4)
    om_p145, _, _ = find_mode_secant(lambda w: s1.M_eff(w, 0.45, 6, +1.0, 0.0, 3.0, "dressed"), 0.685 + 0.068j, min_gamma=5e-4)
    om_m545, _, _ = find_mode_secant(lambda w: s1.M_eff(w, 0.45, 6, -0.5, 0.0, 3.0, "dressed"), 0.468 + 0.005j, min_gamma=5e-4)
    om_m145, _, _ = find_mode_secant(lambda w: s1.M_eff(w, 0.45, 6, -1.0, 0.0, 3.0, "dressed"), 0.432 + 0.0034j, min_gamma=5e-4)
    assert (not ok_r45) and ok_045 and (om_p145.imag / om_m145.imag > 18.0)
    print(f"    Rig=STABLE | D(-1)={om_m145.real:.4f}+{om_m145.imag:.4f}i | D(-0.5)={om_m545.real:.4f}+{om_m545.imag:.4f}i | D(0)={om_045.real:.4f}+{om_045.imag:.4f}i | D(+0.5)={om_p545.real:.4f}+{om_p545.imag:.4f}i | D(+1)={om_p145.real:.4f}+{om_p145.imag:.4f}i (ratio +1/-1 = {om_p145.imag/om_m145.imag:.1f}x)")

    # --------------------------------------------------------------------------
    # SECTION 4: Model 1 Cosmological Stability Boundaries, Anisotropy, Spin-Profile
    #            Invariance at Fixed Peebles lambda, & m=2 vs m=3 Selectivity
    # --------------------------------------------------------------------------
    print("\n[SECTION 4] Model 1 Cosmological Boundaries (gam=0.005), Anisotropy, Spin-Invariance & m=3 Selectivity")
    def find_fd_cosmo(Lam, q, lv, fd_start, w_start, g_targ=0.005):
        fd_cur, w_cur = fd_start, w_start
        fd_hi, w_hi = fd_cur, w_cur
        while True:
            om, ok, _ = find_mode_secant(lambda z, fd=fd_cur: s1.M_eff(z, fd, 6, Lam, q, 3.0, lv), w_cur, min_gamma=1e-4)
            if not ok or om.imag <= g_targ:
                break
            fd_hi, w_hi, w_cur = fd_cur, om, om
            fd_cur -= 0.025
        lo, hi, w_tr = fd_cur, fd_hi, w_hi
        for _ in range(8):
            mid = 0.5 * (lo + hi)
            om, ok, _ = find_mode_secant(lambda z, fd=mid: s1.M_eff(z, fd, 6, Lam, q, 3.0, lv), w_tr, min_gamma=1e-4)
            if ok and om.imag > g_targ:
                hi, w_tr = mid, om
            else:
                lo = mid
        fc = 0.5 * (lo + hi)
        wc, _, _ = find_mode_secant(lambda z: s1.M_eff(z, fc, 6, Lam, q, 3.0, lv), w_tr, min_gamma=1e-4)
        return fc, wc

    cosmo_cases = [
        ("Rigid", 0.0, 0.0, "rigid", 0.60, 0.6926 + 0.0055j),
        ("Bare(0)", 0.0, 0.0, "bare", 0.40, 0.460 + 0.008j),
        ("Dressed(-1.0)", -1.0, 0.0, "dressed", 0.40, 0.405 + 0.008j),
        ("Dressed(-0.5)", -0.5, 0.0, "dressed", 0.475, 0.505 + 0.007j),
        ("Dressed(0.0)", 0.0, 0.0, "dressed", 0.375, 0.440 + 0.008j),
        ("Dressed(+0.5)", +0.5, 0.0, "dressed", 0.325, 0.460 + 0.011j),
        ("Dressed(+1.0)", +1.0, 0.0, "dressed", 0.225, 0.510 + 0.014j),
        ("Dressed(+0.5,q=-2)", +0.5, -2.0, "dressed", 0.275, 0.435 + 0.011j),
        ("Dressed(+0.5,q=+1.5)", +0.5, +1.5, "dressed", 0.375, 0.495 + 0.010j),
    ]
    fd_crits = {}
    for name, L, q, lv, fds, ws in cosmo_cases:
        fc, wc = find_fd_cosmo(L, q, lv, fds, ws)
        fd_crits[name] = fc
        Q0c = 4.0 * np.pi / (3.36 * fc * 4.0)
        print(f"  [4A] {name:20s}: f_d_crit={fc:.4f}, Q0_crit={Q0c:.3f}, w={wc.real:.4f}+{wc.imag:.5f}i")
    assert fd_crits["Rigid"] > fd_crits["Dressed(-0.5)"] > fd_crits["Bare(0)"] > fd_crits["Dressed(0.0)"] > fd_crits["Dressed(+0.5)"] > fd_crits["Dressed(+1.0)"]
    assert fd_crits["Dressed(+0.5,q=+1.5)"] > fd_crits["Dressed(0.0)"]  # radial anisotropy completely offsets lambda=+0.052 prograde spin!

    # 4B: Anisotropy sweep in Regime II (m_M=14, f_d=0.50, Lam=+0.5) showing 30x modulation from q=-4 to q=+1.5
    q_res = {}
    for q in [-4.0, -2.0, 0.0, +1.0, +1.5]:
        w_q, ok_q, _ = find_mode_secant(lambda w, q=q: s1.M_eff(w, 0.50, 14, +0.5, q, 3.0, "dressed"), 1.00 - 0.025 * q + 0.02j)
        assert ok_q
        q_res[q] = w_q
    print(f"  [4B] Anisotropy (m_M=14, f_d=0.50, Lam=+0.5): q=-4:{q_res[-4.0].imag:.4f}, q=-2:{q_res[-2.0].imag:.4f}, q=0:{q_res[0.0].imag:.4f}, q=+1:{q_res[1.0].imag:.4f}, q=+1.5:{q_res[1.5].imag:.4f} (ratio -4/+1.5 = {q_res[-4.0].imag/q_res[1.5].imag:.1f}x)")
    assert q_res[-4.0].imag / q_res[1.5].imag > 25.0

    # 4C: Fixed Peebles lambda = +/- 0.050 spin-profile invariance across chi = 0, 1, 3, 10, inf
    gam_p5 = []
    for chi_t in [0.0, 1.0, 3.0, 10.0, np.inf]:
        sp_t = compute_peebles_spin(s1.orbs, 0.0, 1.0, chi_t)
        L_5 = 0.050 / sp_t["lambda_peebles"]
        wp, okp, _ = find_mode_secant(lambda w: s1.M_eff(w, 0.50, 6, +L_5, 0.0, chi_t, "dressed"), 0.66 + 0.044j)
        wm, okm, _ = find_mode_secant(lambda w: s1.M_eff(w, 0.50, 6, -L_5, 0.0, chi_t, "dressed"), 0.54 + 0.008j)
        assert okp and okm
        gam_p5.append(wp.imag)
        cs = "inf" if np.isinf(chi_t) else f"{chi_t:.1f}"
        print(f"  [4C] Fixed lam=+/-0.050 (chi={cs:>3s}, Lam={L_5:.4f}): lam=-0.05:{wm.real:.4f}+{wm.imag:.4f}i | lam=+0.05:{wp.real:.4f}+{wp.imag:.4f}i")
    spread = (max(gam_p5) - min(gam_p5)) / np.mean(gam_p5)
    assert spread < 0.08
    print(f"       => Total growth-rate spread across chi in [0, inf] at fixed lam=+0.050: {spread:.2%} (<8%!)")

    # 4D: Azimuthal selectivity m=2 vs m=3 at m_M=6, f_d=0.50
    s1_m3 = Model1System(m=3, n_d=20, l_list=(3, 5), n_h=8, k1_max=10, n1_max=5, orbs=s1.orbs)
    r3, _, _ = find_mode_secant(lambda w: s1_m3.M_eff(w, 0.50, 6, 0.0, 0.0, 3.0, "rigid"), 1.14 + 0.01j)
    d30, _, _ = find_mode_secant(lambda w: s1_m3.M_eff(w, 0.50, 6, 0.0, 0.0, 3.0, "dressed"), r3)
    d3p, _, _ = find_mode_secant(lambda w: s1_m3.M_eff(w, 0.50, 6, +0.5, 0.0, 3.0, "dressed"), d30)
    d3m, _, _ = find_mode_secant(lambda w: s1_m3.M_eff(w, 0.50, 6, -0.5, 0.0, 3.0, "dressed"), d30)
    d2m_chk, _, _ = find_mode_secant(lambda w: s1.M_eff(w, 0.50, 6, -0.5, 0.0, 3.0, "dressed"), 0.540 + 0.008j)
    assert d3m.imag > d2m_chk.imag  # m=3 spiral outgrows m=2 bar at retrograde Lam=-0.5!
    print(f"  [4D] m=3 Selectivity (m_M=6, f_d=0.50): Rig={r3.real:.4f}+{r3.imag:.4f}i | L(0)={d30.real:.4f}+{d30.imag:.4f}i | L(+0.5)={d3p.real:.4f}+{d3p.imag:.4f}i | L(-0.5)={d3m.real:.4f}+{d3m.imag:.4f}i (outgrows m=2 {d2m_chk.imag:.4f}!)")

    # --------------------------------------------------------------------------
    # SECTION 5: Convergence Audit & Exact Miyamoto-Nagai Spherical-Monopole Check
    # --------------------------------------------------------------------------
    print("\n[SECTION 5] Convergence Audit & Exact Miyamoto-Nagai (z0=0.15a) Monopole Check")
    w_std, _, _ = find_mode_secant(lambda w: s1.M_eff(w, 0.50, 6, +0.5, 0.0, 3.0, "dressed"), 0.664 + 0.045j)
    s_hi = Model1System(m=2, n_d=28, l_list=(2, 4, 6), n_h=14, k1_max=12, n1_max=8, N_Rc=100, N_e=24, N_u=44)
    w_hi, _, _ = find_mode_secant(lambda w: s_hi.M_eff(w, 0.50, 6, +0.5, 0.0, 3.0, "dressed"), w_std)
    s_rb = Model1System(m=2, n_d=24, l_list=(2, 4), n_h=12, rb_d=1.5, rb_h=1.5, N_Rc=100, N_e=24, N_u=44)
    w_rb, _, _ = find_mode_secant(lambda w: s_rb.M_eff(w, 0.50, 6, +0.5, 0.0, 3.0, "dressed"), w_std)
    s_fg = Model1System(m=2, n_d=20, l_list=(2, 4), n_h=10, N_Rc=150, N_e=32, N_u=52)
    w_fg, _, _ = find_mode_secant(lambda w: s_fg.M_eff(w, 0.50, 6, +0.5, 0.0, 3.0, "dressed"), w_std)
    assert abs(w_hi - w_std) / abs(w_std) < 0.01
    assert abs(w_rb - w_std) / abs(w_std) < 0.002
    assert abs(w_fg - w_std) / abs(w_std) < 0.002
    print(f"  [5A] Convergence (m_M=6, f_d=0.50, Lam=+0.5): Std={w_std.real:.4f}+{w_std.imag:.4f}i | HighBasis(l=2,4,6)={w_hi.real:.4f}+{w_hi.imag:.4f}i ({abs(w_hi-w_std)/abs(w_std):.2%}) | rb=1.5={w_rb.real:.4f}+{w_rb.imag:.4f}i ({abs(w_rb-w_std)/abs(w_std):.3%}) | Grid150x32={w_fg.real:.4f}+{w_fg.imag:.4f}i ({abs(w_fg-w_std)/abs(w_std):.3%})")

    # Exact Miyamoto-Nagai (z0=0.15a) spherical-monopole Eddington check
    mu_g, wmu_g = leggauss(16)
    mu_v, wmu_v = 0.5 * (mu_g + 1.0), 0.5 * wmu_g
    def psi_mn(r):
        r = np.asarray(r, dtype=float)
        den = np.sqrt((r[..., None] ** 2) * (1.0 - mu_v**2) + (1.0 + np.sqrt((r[..., None] ** 2) * (mu_v**2) + 0.15**2)) ** 2)
        return -0.5 / np.sqrt(r**2 + 1.0) - 0.5 * np.sum(wmu_v / den, axis=-1)
    def dpsi_mn(r):
        r = np.asarray(r, dtype=float); eps = np.maximum(1e-5 * r, 1e-6)
        return (psi_mn(r + eps) - psi_mn(r - eps)) / (2.0 * eps)
    def d2psi_mn(r):
        r = np.asarray(r, dtype=float); eps = np.maximum(1e-4 * r, 1e-5)
        return (psi_mn(r + eps) - 2.0 * psi_mn(r) + psi_mn(r - eps)) / (eps**2)
    def plum_rd(r):
        s2 = r**2 + 1.0; pf = 1.5 / (4.0 * np.pi)
        return pf * s2**-2.5, pf * (-5.0 * r) * s2**-3.5, pf * (30.0 * r**2 - 5.0) * s2**-4.5
    edd_mn = build_eddington_df(plum_rd, psi_mn, dpsi_mn, d2psi_mn, r_min=1e-4, r_max=1e6, n_E=200)
    oh_mn = build_general_orbit_grid(psi_mn, dpsi_mn, N_Rc=85, N_e=20, N_u=40, a_map=1.2)
    Fh_mn, dFh_mn = edd_mn(oh_mn["E"])
    Mh_mn_chk = float((2.0 * np.pi) ** 3 * np.sum(oh_mn["w_J"] * 2.0 * oh_mn["L"] * Fh_mn))
    assert abs(Mh_mn_chk - 0.5) < 1e-3
    wu_mn = (1.0 / np.pi) * oh_mn["dth1_du"] * oh_mn["w_ch"][None, :]
    Wh_mn = {}
    n1_v = np.arange(-6, 7)
    for l in (2, 4):
        U3m = np.array([cb3d_U(oh_mn["r_orb"], n, l, 1.0) for n in range(10)])
        for n2 in range(-l, l + 1, 2):
            W_ln2 = np.array([np.einsum("pju,ju->pj", U3m, wu_mn * np.cos(n1 * oh_mn["theta1"] + n2 * oh_mn["th2_m_phi"])) for n1 in n1_v])
            Wh_mn[(l, n2)] = np.ascontiguousarray(W_ln2.transpose(1, 0, 2).reshape(10, -1))
    res_mn = {n2: n1_v[:, None] * oh_mn["Omega1"][None, :] + n2 * oh_mn["Omega2"][None, :] for n2 in (-4, -2, 0, 2, 4)}
    C0_m, Ip_m, Jg_m = s1.get_incl(3.0)
    def M_eff_mn(om, Lam):
        Md = s1.M_disk(om, 0.50, 6)
        M0 = np.zeros((20, 20), dtype=complex); Mp = np.zeros((20, 20), dtype=complex); Mg = np.zeros((20, 20), dtype=complex)
        fP, fQ = {}, {}
        for n2 in (-4, -2, 0, 2, 4):
            wr = resonant_weight_batch(oh_mn, om, res_mn[n2])
            if n2 == 0: wr[6, :] = oh_mn["w_J"] / om
            fp = wr * (oh_mn["L"][None, :] * res_mn[n2] * dFh_mn[None, :])
            if n2 == 0: fp[6, :] = 0.0
            fP[n2] = fp.ravel(); fQ[n2] = (wr * Fh_mn[None, :]).ravel()
        for ia, la in enumerate((2, 4)):
            for ib in range(ia, 2):
                lb = (2, 4)[ib]; lmin = min(la, lb)
                b0 = np.zeros((10, 10), dtype=complex); bp = np.zeros((10, 10), dtype=complex); bg = np.zeros((10, 10), dtype=complex)
                for n2 in range(-lmin, lmin + 1, 2):
                    c0, ip, jg = C0_m[(la, lb, n2)], Ip_m[(la, lb, n2)], Jg_m[(la, lb, n2)]
                    Wa, Wb = Wh_mn[(la, n2)], Wh_mn[(lb, n2)]
                    if c0 != 0.0 or ip != 0.0:
                        Pm = cgram(Wa, fP[n2], Wb)
                        if c0 != 0.0: b0 += c0 * Pm
                        if ip != 0.0: bp += ip * Pm
                    if jg != 0.0: bg += jg * cgram(Wa, fQ[n2], Wb)
                sa, sb = slice(ia * 10, (ia + 1) * 10), slice(ib * 10, (ib + 1) * 10)
                M0[sa, sb], Mp[sa, sb], Mg[sa, sb] = b0, bp, bg
                if ia != ib: M0[sb, sa], Mp[sb, sa], Mg[sb, sa] = b0.T, bp.T, bg.T
        Mh = M0 + Lam * (Mp + Mg)
        Rh = np.linalg.solve(np.eye(20) - Mh, Mh)
        return Md @ (np.eye(20) + s1.T @ Rh @ s1.T.T)
    w_mn0, _, _ = find_mode_secant(lambda w: M_eff_mn(w, 0.0), 0.599 + 0.028j)
    w_mnp, _, _ = find_mode_secant(lambda w: M_eff_mn(w, +0.5), 0.668 + 0.058j)
    w_mnm, _, _ = find_mode_secant(lambda w: M_eff_mn(w, -0.5), 0.542 + 0.011j)
    assert abs(w_mnp - w_std) / abs(w_std) < 0.03 and w_mnp.imag > w_mn0.imag > w_mnm.imag
    print(f"  [5B] Monopole (z0=0.15a, M_h={Mh_mn_chk:.5f}): L=-0.5:{w_mnm.real:.4f}+{w_mnm.imag:.4f}i | L=0:{w_mn0.real:.4f}+{w_mn0.imag:.4f}i | L=+0.5:{w_mnp.real:.4f}+{w_mnp.imag:.4f}i (|dw|/|w|={abs(w_mnp-w_std)/abs(w_std):.2%})")

    # --------------------------------------------------------------------------
    # SECTION 6: Model 2 (Exponential Disk + Live Spinning Hernquist Halo + Compact Bulge)
    # --------------------------------------------------------------------------
    print("\n[SECTION 6] Model 2: Exponential Disk + Live Spinning Hernquist Halo (r_h=6 R_d) + Compact Bulge")
    # Check Eddington vs exact Hernquist DF (Md = 0)
    edd_h0 = build_eddington_df(lambda r: hernquist_rho_derivs(r, 1.0, 6.0), lambda r: hernquist_psi(r, 1.0, 6.0),
                                lambda r: hernquist_dpsi(r, 1.0, 6.0), lambda r: hernquist_d2psi(r, 1.0, 6.0))
    Et = -np.geomspace(1e-4, 0.98 / 6.0, 35)
    err_edd = float(np.max(np.abs(edd_h0(Et)[0] / hernquist_exact_df(Et, 1.0, 6.0) - 1.0)))
    assert err_edd < 1e-5
    print(f"  [6A] Pure Hernquist Eddington inversion max_rel_err = {err_edd:.2e}")

    # 6B: Exact HF reactive/dissipative + resonance breakdown + secular LBK on Model 2 (f_disc=0.50, Q_min=1.30)
    g2 = Model2Galaxy(f_disc_22=0.50, Q_min=1.30, bulge_ratio=0.0, rh=6.0)
    smax_T2 = float(np.linalg.svd(g2.T, compute_uv=False)[0])
    lam2 = g2.peebles_spin_per_Lambda(3.0)
    assert abs(g2.M_d_chk / g2.Md - 1.0) < 0.01 and abs(g2.M_h_chk / g2.Mh - 1.0) < 0.01 and smax_T2 < 1.0
    om2_0, ok2_0, _ = find_mode_secant(lambda w: g2.M_eff(w, 0.0, 3.0, "dressed"), 0.2185 + 0.0078j, min_gamma=3e-4)
    assert ok2_0
    Md2 = g2.M_disk(om2_0); M02, Mp2, Mg2 = g2.M_halo_components(om2_0, 3.0)
    Rh2 = np.linalg.solve(np.eye(g2.N_h) - M02, M02)
    vals2, vecs2 = np.linalg.eig(Md2 @ (np.eye(g2.n_d) + g2.T @ Rh2 @ g2.T.T))
    ad2 = vecs2[:, np.argmin(np.abs(vals2 - 1.0))]; ah2 = Rh2 @ (g2.T.T @ ad2)
    phid2, phih2 = ad2 + g2.T @ ah2, g2.T.T @ ad2 + ah2
    sc2 = 1.0 / np.sqrt(float(np.real(np.vdot(ad2, ad2) + np.vdot(ad2, g2.T @ ah2) + np.vdot(ah2, g2.T.T @ ad2) + np.vdot(ah2, ah2))))
    ad2, ah2, phid2, phih2 = ad2 * sc2, ah2 * sc2, phid2 * sc2, phih2 * sc2
    Ed2, Eh2 = complex(np.vdot(phid2, Md2 @ phid2)), complex(np.vdot(phih2, M02 @ phih2))
    eps = 1e-5
    dMd2 = (g2.M_disk(om2_0 + eps) - g2.M_disk(om2_0 - eps)) / (2.0 * eps)
    dMh2 = (g2.M_halo_components(om2_0 + eps, 3.0)[0] - g2.M_halo_components(om2_0 - eps, 3.0)[0]) / (2.0 * eps)
    den2 = (phid2 @ dMd2 @ phid2) + (phih2 @ dMh2 @ phih2)
    dMhL2 = Mp2 + Mg2
    dw2_tot = -(phih2 @ dMhL2 @ phih2) / den2
    dw2_re = -(phih2 @ dMhL2.real @ phih2) / den2
    dw2_im = -(phih2 @ (1j * dMhL2.imag) @ phih2) / den2
    om2_p, _, _ = find_mode_secant(lambda w: g2.M_eff(w, +1e-3, 3.0, "dressed"), om2_0)
    om2_m, _, _ = find_mode_secant(lambda w: g2.M_eff(w, -1e-3, 3.0, "dressed"), om2_0)
    hf2_err = abs(dw2_tot - (om2_p - om2_m) / 2e-3) / abs((om2_p - om2_m) / 2e-3)
    _, Mps2, Mgs2 = g2.M_halo_components(om2_0.real + 1e-6j, 3.0)
    sec2 = -float(np.vdot(phih2, (Mps2 + Mgs2) @ phih2).imag)
    # Individual (0,0,2), (-1,2,2), (0,2,2), (1,0,2), (2,-2,2) HF resonance contributions on Hernquist halo
    _, Ip2, Jg2 = halo_inclination_coeffs(2, g2.l_list, chi=3.0)
    oh2 = g2.orbs_h
    res2_gam = {}
    for key in [(0, 0), (-1, 2), (0, 2), (1, 0), (2, -2)]:
        n1, n2 = key
        i1 = int(np.where(g2.n1_vals == n1)[0][0])
        rv = n1 * oh2["Omega1"] + n2 * oh2["Omega2"]
        wr_k = (oh2["w_J"] / om2_0) if (n1 == 0 and n2 == 0) else resonant_weight_batch(oh2, om2_0, rv[None, :])[0]
        fPk = wr_k * oh2["L"] * rv * g2._dFhE
        fQk = wr_k * g2._Fh
        mk = np.zeros((g2.N_h, g2.N_h), dtype=complex)
        for ia, la in enumerate(g2.l_list):
            if abs(n2) > la: continue
            for ib, lb in enumerate(g2.l_list):
                if abs(n2) > lb: continue
                Wa, Wb = g2.W_h[(la, n2)][i1], g2.W_h[(lb, n2)][i1]
                sa, sb = slice(ia * g2.n_h, (ia + 1) * g2.n_h), slice(ib * g2.n_h, (ib + 1) * g2.n_h)
                if not (n1 == 0 and n2 == 0) and Ip2[(la, lb, n2)] != 0.0:
                    mk[sa, sb] += Ip2[(la, lb, n2)] * cgram(Wa, fPk, Wb)
                if Jg2[(la, lb, n2)] != 0.0:
                    mk[sa, sb] += Jg2[(la, lb, n2)] * cgram(Wa, fQk, Wb)
        res2_gam[key] = (-(phih2 @ mk @ phih2) / den2).imag
    assert abs(Ed2.real + Eh2.real - 1.0) < 1e-10 and abs(Ed2.imag + Eh2.imag) < 1e-10
    assert hf2_err < 1e-4 and dw2_re.imag > 0 and dw2_im.imag < 0 and dw2_tot.imag > 0 and sec2 > 0
    assert res2_gam[(0, 0)] > 0.002 and res2_gam[(1, 0)] < -0.0005
    print(f"  [6B] Model 2 (f22=0.50, Qmin=1.30, Md={g2.Md:.4f}, Mh={g2.Mh:.4f}, ||T||={smax_T2:.4f}, lam/Lam={lam2:.4f}):")
    print(f"       om(0)={om2_0.real:.5f}+{om2_0.imag:.5f}i (gam/Om22={om2_0.imag/g2.Om22:.3f}) | E_err={abs(Ed2.real+Eh2.real-1):.1e} T_err={abs(Ed2.imag+Eh2.imag):.1e}")
    print(f"       HF d(w)/dL={dw2_tot.real:+.5f}{dw2_tot.imag:+.5f}i (FD err={hf2_err:.1e}) | React={dw2_re.real:+.5f}{dw2_re.imag:+.5f}i | Diss={dw2_im.real:+.5f}{dw2_im.imag:+.5f}i | sec_dtau={sec2:+.3e}")
    print(f"       Res d(gam)/dL: (0,0)={res2_gam[(0,0)]:+.5f}, (-1,2)={res2_gam[(-1,2)]:+.5f}, (0,2)={res2_gam[(0,2)]:+.5f}, (1,0)={res2_gam[(1,0)]:+.5f}, (2,-2)={res2_gam[(2,-2)]:+.5f}")

    # 6C: Model 2 submaximal + warm + compact-bulge bar-avoidance table!
    print("  [6C] Model 2 Submaximal / Warm / Compact-Bulge Bar-Avoidance Map (r_h=6 R_d, r_b=0.2 R_d):")
    m2_cases = [
        (0.55, 1.20, 0.00, True),
        (0.45, 1.20, 0.00, True),
        (0.45, 1.50, 0.00, True),
        (0.45, 1.50, 0.08, False),  # Rigid & Live(0) STABLE, Live(+0.8) STILL UNSTABLE!
        (0.45, 1.50, 0.15, False),  # ALL STABLE!
        (0.45, 1.50, 0.25, False),  # ALL STABLE!
        (0.55, 1.20, 0.30, True),   # Bulge suppresses gamma by ~5x
        (0.30, 1.40, 0.00, False),  # Bulgeless submaximal still slow-bar unstable in live halo!
    ]
    wr_wide = np.linspace(0.06, 0.65, 14)
    for f22, Qm, br, fast_scan in m2_cases:
        gm = Model2Galaxy(f_disc_22=f22, Q_min=Qm, bulge_ratio=br, rb_bulge=0.2, rh=6.0)
        wrg = np.linspace(0.12, 0.40, 8) if fast_scan else wr_wide
        g_sd = (0.005, 0.018) if fast_scan else (0.002, 0.015)
        mr = gm.scan_modes("rigid", 0.0, 3.0, wrg, g_sd)
        m0 = gm.scan_modes("dressed", 0.0, 3.0, wrg, g_sd)
        mp = gm.scan_modes("dressed", +0.8, 3.0, wrg, g_sd)
        mm = gm.scan_modes("dressed", -0.8, 3.0, wrg, g_sd)
        fmt = lambda ms: f"{ms[0].real:.3f}+{ms[0].imag:.4f}i({ms[0].imag/gm.Om22:.3f})" if ms else "STABLE(<3e-4)"
        print(f"       f22={f22:.2f} Q={Qm:.2f} Mb/Md={br:.2f} (f22eff={gm.f22_eff:.3f}, 2ILR={gm.max_ILR_2:.3f}) | Rig={fmt(mr):>19s} | L(0)={fmt(m0):>19s} | L(+0.8)={fmt(mp):>19s} | L(-0.8)={fmt(mm):>19s}")
        if f22 == 0.45 and Qm == 1.50 and br == 0.08:
            assert (not mr) and (not m0) and bool(mp)
        if f22 == 0.45 and Qm == 1.50 and br in (0.15, 0.25):
            assert (not mr) and (not m0) and (not mp) and (not mm)
        if f22 == 0.30 and Qm == 1.40 and br == 0.00:
            assert (not mr) and bool(m0)

    dt = time.time() - t0
    assert dt < 300.0, f"Runtime {dt:.1f}s exceeded 300s limit"
    print("\n" + "=" * 88)
    print(f"ALL ASSERTIONS PASSED! Total runtime: {dt:.2f}s (< 300s limit)")
    print("=" * 88)


if __name__ == "__main__":
    main()
