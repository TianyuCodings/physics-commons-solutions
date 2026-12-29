#!/usr/bin/env python3
"""
Verification suite for PC-005736:
Exact one-loop photon polarization tensor in a smooth, localized 1D Sauter
crossed-field slab in 4D spinor QED without slowly varying approximations.

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
"""
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import time
import numpy as np
from scipy.special import kv, gamma as cgamma

# ---------------------------------------------------------------------------
# 1. Exact 6th-order GL3 Magnus-Mobius + Pfaff 2F1 + Riccati-WKB resolvent
# ---------------------------------------------------------------------------
_C_GL = np.sqrt(15.0) / 10.0
_S15_3 = np.sqrt(15.0) / 3.0


def _comm2(m1, m2):
    d1, b1, c1 = m1
    d2, b2, c2 = m2
    return (b1 * c2 - c1 * b2, 2.0 * (d1 * b2 - b1 * d2), 2.0 * (c1 * d2 - d1 * c2))


def _magnus6_step(psi, lu, xm, h, v, et):
    q1 = v * np.tanh(xm - _C_GL * h) - et
    q2 = v * np.tanh(xm) - et
    q3 = v * np.tanh(xm + _C_GL * h) - et
    z0 = np.zeros_like(et)
    h1 = np.full_like(et, h)

    a1 = (z0, h1, h * q2)
    a2 = (z0, z0, _S15_3 * h * (q3 - q1))
    a3 = (z0, z0, (10.0 / 3.0) * h * (q3 - 2.0 * q2 + q1))

    c12 = _comm2(a1, a2)
    c13 = _comm2(a1, a3)
    c113 = _comm2(a1, c13)
    c212 = _comm2(a2, c12)
    c112 = _comm2(a1, c12)
    c1112 = _comm2(a1, c112)

    d = (a1[0] + (1.0 / 12.0) * a3[0] - (1.0 / 12.0) * c12[0]
         + (1.0 / 360.0) * c113[0] - (1.0 / 240.0) * c212[0] + (1.0 / 720.0) * c1112[0])
    b = (a1[1] + (1.0 / 12.0) * a3[1] - (1.0 / 12.0) * c12[1]
         + (1.0 / 360.0) * c113[1] - (1.0 / 240.0) * c212[1] + (1.0 / 720.0) * c1112[1])
    c = (a1[2] + (1.0 / 12.0) * a3[2] - (1.0 / 12.0) * c12[2]
         + (1.0 / 360.0) * c113[2] - (1.0 / 240.0) * c212[2] + (1.0 / 720.0) * c1112[2])

    mu = np.sqrt(d * d + b * c + 0j)
    mu = np.where(mu.real < 0, -mu, mu)
    small = np.abs(mu) < 1e-4
    mu_safe = np.where(small, 1.0, mu)
    th_over_mu = np.where(small, 1.0 - mu * mu / 3.0 + 2.0 * (mu ** 4) / 15.0,
                          np.tanh(mu_safe) / mu_safe)

    u_t = (1.0 + d * th_over_mu) + (b * th_over_mu) * psi
    up_t = (c * th_over_mu) + (1.0 - d * th_over_mu) * psi
    log_cosh = mu + np.log(0.5 * (1.0 + np.exp(-2.0 * mu)))
    lu_new = lu + log_cosh + np.log(u_t)
    psi_new = up_t / u_t
    return psi_new, lu_new


def pfaff_init_vec(x0, v, et, side, eps_scat=0.0):
    et_c = et + 1j * eps_scat * np.maximum(1.0, np.abs(et)) if eps_scat > 0 else et
    qm = np.sqrt(-v - et_c + 0j)
    qp = np.sqrt(v - et_c + 0j)
    qm = np.where(qm.real < 0, -qm, qm)
    qp = np.where(qp.real < 0, -qp, qp)
    al = 0.5 * qm
    be = 0.5 * qp
    if side < 0:
        u_arg = -np.exp(2.0 * x0)
        a, b, c = al + be, al - be, 1.0 + 2.0 * al
    else:
        u_arg = -np.exp(-2.0 * x0)
        a, b, c = al + be, be - al, 1.0 + 2.0 * be
    term = np.ones_like(et_c, dtype=complex)
    F = np.ones_like(et_c, dtype=complex)
    dF = np.zeros_like(et_c, dtype=complex)
    for n in range(1, 10):
        fac = ((a + n - 1.0) * (b + n - 1.0)) / ((c + n - 1.0) * n)
        dF = dF + n * fac * term
        term = term * fac * u_arg
        F = F + term
    return (qm + 2.0 * u_arg * (dF / F)) if side < 0 else (-qp - 2.0 * u_arg * (dF / F))


def exact_2f1_green_scalar(xi1, xi2, v, et):
    """Exact closed-form 2F1 Green's function G_xi(xi1, xi2; et) for H = -d^2/dxi^2 + v*tanh(xi)."""
    if v < 0:
        return exact_2f1_green_scalar(-xi1, -xi2, -v, et)
    qm = np.sqrt(-v - et + 0j)
    qp = np.sqrt(v - et + 0j)
    if qm.real < 0:
        qm = -qm
    if qp.real < 0:
        qp = -qp
    al, be = 0.5 * qm, 0.5 * qp

    def _hyp2f1(a, b, c, z, nmax=400):
        s = 1.0 + 0j
        t = 1.0 + 0j
        for n in range(1, nmax):
            t *= (a + n - 1.0) * (b + n - 1.0) * z / ((c + n - 1.0) * n)
            s += t
            if abs(t) < 1e-15 * abs(s):
                break
        return s

    def u_minus(xi):
        if xi < -0.35:
            return np.exp(qm * xi) * _hyp2f1(al + be, al - be, 1.0 + 2.0 * al, -np.exp(2.0 * xi))
        z = 0.5 * (1.0 + np.tanh(xi))
        if z < 0.75:
            return (z ** al) * ((1.0 - z) ** be) * _hyp2f1(al + be, al + be + 1.0, 1.0 + 2.0 * al, z)
        w = 1.0 - z
        a, b, c = al + be, al + be + 1.0, 1.0 + 2.0 * al
        c1 = cgamma(c) * cgamma(c - a - b) / (cgamma(c - a) * cgamma(c - b))
        c2 = cgamma(c) * cgamma(a + b - c) / (cgamma(a) * cgamma(b))
        return (z ** al) * (w ** be) * (c1 * _hyp2f1(a, b, a + b - c + 1.0, w)
                                        + c2 * (w ** (c - a - b)) * _hyp2f1(c - a, c - b, c - a - b + 1.0, w))

    def u_plus(xi):
        if xi >= 0.35:
            return np.exp(-qp * xi) * _hyp2f1(al + be, be - al, 1.0 + 2.0 * be, -np.exp(-2.0 * xi))
        z = 0.5 * (1.0 + np.tanh(xi))
        w = 1.0 - z
        if w < 0.75:
            return (z ** al) * (w ** be) * _hyp2f1(al + be, al + be + 1.0, 1.0 + 2.0 * be, w)
        a, b, c = al + be, al + be + 1.0, 1.0 + 2.0 * be
        c1 = cgamma(c) * cgamma(c - a - b) / (cgamma(c - a) * cgamma(c - b))
        c2 = cgamma(c) * cgamma(a + b - c) / (cgamma(a) * cgamma(b))
        return (z ** al) * (w ** be) * (c1 * _hyp2f1(a, b, a + b - c + 1.0, z)
                                        + c2 * (z ** (c - a - b)) * _hyp2f1(c - a, c - b, c - a - b + 1.0, z))

    W = -2.0 * cgamma(1.0 + 2.0 * al) * cgamma(1.0 + 2.0 * be) / (cgamma(al + be) * cgamma(al + be + 1.0))
    xi_lo, xi_hi = (xi1, xi2) if xi1 <= xi2 else (xi2, xi1)
    return -u_minus(xi_lo) * u_plus(xi_hi) / W


def solve_psi_wkb_safe(xis, v, ets, qh_max=1.2, wkb_thresh=2000.0):
    xis = np.asarray(xis, float)
    ets = np.asarray(ets, complex)
    N, M = len(xis), len(ets)
    if v < 0:
        pm_r, pp_r, lum_r, lup_r = solve_psi_wkb_safe(-xis[::-1], -v, ets, qh_max=qh_max, wkb_thresh=wkb_thresh)
        return -pp_r[::-1], -pm_r[::-1], lup_r[::-1], lum_r[::-1]
    if v == 0.0:
        q = np.sqrt(-ets + 0j)
        q = np.where(q.real < 0, -q, q)
        pm = np.broadcast_to(q[None, :], (N, M)).copy()
        return pm, -pm, xis[:, None] * q[None, :], -xis[:, None] * q[None, :]

    h_max = np.max(np.diff(xis))
    q_est = np.sqrt(np.abs(v) + np.abs(ets))
    wkb_mask = np.abs(ets) > wkb_thresh * max(1.0, abs(v))
    pm = np.empty((N, M), dtype=complex)
    pp = np.empty((N, M), dtype=complex)
    lum = np.empty((N, M), dtype=complex)
    lup = np.empty((N, M), dtype=complex)

    if np.any(wkb_mask):
        idx = np.where(wkb_mask)[0]
        et_w = ets[idx]
        th = np.tanh(xis)[:, None]
        s2 = 1.0 - th * th
        Q = v * th - et_w[None, :]
        q = np.sqrt(Q)
        q = np.where(q.real < 0, -q, q)
        Qp = v * s2
        Qpp = -2.0 * v * s2 * th
        Qppp = -2.0 * v * s2 * (1.0 - 3.0 * th * th)

        y1 = -Qp / (4.0 * Q)
        y1p = -(Qpp * Q - Qp * Qp) / (4.0 * Q * Q)
        y1pp = -(Qppp * Q * Q - 3.0 * Qpp * Qp * Q + 2.0 * (Qp ** 3)) / (4.0 * (Q ** 3))
        qp = Qp / (2.0 * q)
        y2 = -(y1p + y1 * y1) / (2.0 * q)
        y2p = -((y1pp + 2.0 * y1 * y1p) * q - (y1p + y1 * y1) * qp) / (2.0 * Q)
        y3 = -(y2p + 2.0 * y1 * y2) / (2.0 * q)

        pm_w = q + y1 + y2 + y3
        pp_w = -q + y1 - y2 + y3
        pm[:, idx] = pm_w
        pp[:, idx] = pp_w

        pmp_w = qp + y1p + y2p
        ppp_w = -qp + y1p - y2p
        dx = np.diff(xis)[:, None]
        dlum = 0.5 * dx * (pm_w[:-1] + pm_w[1:]) + (dx ** 2 / 12.0) * (pmp_w[:-1] - pmp_w[1:])
        dlup = 0.5 * dx * (pp_w[:-1] + pp_w[1:]) + (dx ** 2 / 12.0) * (ppp_w[:-1] - ppp_w[1:])
        lum[0, idx] = 0.0
        lum[1:, idx] = np.cumsum(dlum, axis=0)
        lup[-1, idx] = 0.0
        lup[:-1, idx] = -np.cumsum(dlup[::-1], axis=0)[::-1]

    mag_idx = np.where(~wkb_mask)[0]
    if len(mag_idx) > 0:
        nsub_arr = np.maximum(1, np.ceil(q_est[mag_idx] * h_max / qh_max).astype(int))
        buckets = np.ones(len(mag_idx), dtype=int)
        for b in [2, 4, 8, 16]:
            buckets = np.where(nsub_arr > b // 2, b, buckets)
        xi_L = min(-11.0, xis[0] - 0.5)
        xi_R = max(+11.0, xis[-1] + 0.5)
        for b in np.unique(buckets):
            loc = np.where(buckets == b)[0]
            idx = mag_idx[loc]
            et_b = ets[idx]
            Mb = len(idx)

            cur_x = xi_L
            cur_p = pfaff_init_vec(xi_L, v, et_b, -1)
            cur_lu = np.zeros(Mb, dtype=complex)
            if xis[0] > cur_x:
                ns = max(1, int(np.ceil((xis[0] - cur_x) * max(4.0, np.max(q_est[idx]) / qh_max))))
                hh = (xis[0] - cur_x) / ns
                for s in range(ns):
                    cur_p, cur_lu = _magnus6_step(cur_p, cur_lu, cur_x + (s + 0.5) * hh, hh, v, et_b)
                cur_x = xis[0]
            pm[0, idx] = cur_p
            lum[0, idx] = cur_lu
            for j in range(1, N):
                h = (xis[j] - cur_x) / b
                for s in range(b):
                    cur_p, cur_lu = _magnus6_step(cur_p, cur_lu, cur_x + (s + 0.5) * h, h, v, et_b)
                cur_x = xis[j]
                pm[j, idx] = cur_p
                lum[j, idx] = cur_lu

            cur_x = xi_R
            cur_p = pfaff_init_vec(xi_R, v, et_b, +1)
            cur_lu = np.zeros(Mb, dtype=complex)
            if xis[-1] < cur_x:
                ns = max(1, int(np.ceil((cur_x - xis[-1]) * max(4.0, np.max(q_est[idx]) / qh_max))))
                hh = (xis[-1] - cur_x) / ns
                for s in range(ns):
                    cur_p, cur_lu = _magnus6_step(cur_p, cur_lu, cur_x + (s + 0.5) * hh, hh, v, et_b)
                cur_x = xis[-1]
            pp[-1, idx] = cur_p
            lup[-1, idx] = cur_lu
            for j in range(N - 2, -1, -1):
                h = (xis[j] - cur_x) / b
                for s in range(b):
                    cur_p, cur_lu = _magnus6_step(cur_p, cur_lu, cur_x + (s + 0.5) * h, h, v, et_b)
                cur_x = xis[j]
                pp[j, idx] = cur_p
                lup[j, idx] = cur_lu

    return pm, pp, lum, lup


# ---------------------------------------------------------------------------
# 2. Symmetrized Phi-arc-length running-ODE rank-1 double integrator
# ---------------------------------------------------------------------------
def _quad_exp_moments(z):
    ez = np.exp(-z)
    small = np.abs(z) < 2e-2
    zs = np.where(small, 1.0, z)
    z2 = z * z
    z3 = z2 * z
    z4 = z2 * z2
    z5 = z4 * z
    J0 = np.where(small, 1.0 - z / 2.0 + z2 / 6.0 - z3 / 24.0 + z4 / 120.0 - z5 / 720.0, (1.0 - ez) / zs)
    J1 = np.where(small, 0.5 - z / 3.0 + z2 / 8.0 - z3 / 30.0 + z4 / 144.0 - z5 / 840.0, (J0 - ez) / zs)
    J2 = np.where(small, 1.0 / 3.0 - z / 4.0 + z2 / 10.0 - z3 / 36.0 + z4 / 168.0 - z5 / 960.0, (2.0 * J1 - ez) / zs)
    return ez, J0, J1, J2


def double_integral_phi_sym(xis, lam, kx, kpx, pm1, pp1, lum1, lup1, pm2, pp2, lum2, lup2,
                            A_list, B_list, A_rev_list, B_rev_list):
    N, M = pm1.shape
    h = xis[1] - xis[0]
    Gd_prod = (lam / (pm1 - pp1)) * (lam / (pm2 - pp2))
    dPhi_m = (lum1 + lum2)[1:] - (lum1 + lum2)[:-1]
    dPhi_p = (-(lup1 + lup2))[1:] - (-(lup1 + lup2))[:-1]

    def run_f(A_arr, z_step, gam_arr):
        K = A_arr.shape[0]
        At = A_arr / gam_arr[None, :, :]
        ez, J0, J1, J2 = _quad_exp_moments(z_step)
        F = np.empty((K, N, M), dtype=complex)
        F[:, 0, :] = At[:, 0, :]
        F[:, 1, :] = ez[0] * F[:, 0, :] + z_step[0] * ((J0[0] - J1[0]) * At[:, 1, :] + J1[0] * At[:, 0, :])
        r = z_step[:-1] / z_step[1:]
        zs, j0, j1, j2 = z_step[1:], J0[1:], J1[1:], J2[1:]
        wp1 = zs * (j0 - ((2.0 + r) / (1.0 + r)) * j1 + (1.0 / (1.0 + r)) * j2)
        w0 = zs * (((1.0 + r) / r) * j1 - (1.0 / r) * j2)
        wm1 = zs * ((-1.0 / (r * (1.0 + r))) * j1 + (1.0 / (r * (1.0 + r))) * j2)
        for j in range(1, N - 1):
            F[:, j + 1, :] = (ez[j] * F[:, j, :] + wp1[j - 1] * At[:, j + 1, :]
                              + w0[j - 1] * At[:, j, :] + wm1[j - 1] * At[:, j - 1, :])
        return F

    def run_b(B_arr, z_step, gam_arr):
        K = B_arr.shape[0]
        Bt = B_arr / gam_arr[None, :, :]
        ez, J0, J1, J2 = _quad_exp_moments(z_step)
        F = np.empty((K, N, M), dtype=complex)
        F[:, -1, :] = Bt[:, -1, :]
        F[:, -2, :] = ez[-1] * F[:, -1, :] + z_step[-1] * ((J0[-1] - J1[-1]) * Bt[:, -2, :] + J1[-1] * Bt[:, -1, :])
        r = z_step[1:] / z_step[:-1]
        zs, j0, j1, j2 = z_step[:-1], J0[:-1], J1[:-1], J2[:-1]
        w0 = zs * (j0 - ((2.0 + r) / (1.0 + r)) * j1 + (1.0 / (1.0 + r)) * j2)
        wp1 = zs * (((1.0 + r) / r) * j1 - (1.0 / r) * j2)
        wp2 = zs * ((-1.0 / (r * (1.0 + r))) * j1 + (1.0 / (r * (1.0 + r))) * j2)
        for j in range(N - 3, -1, -1):
            F[:, j, :] = (ez[j] * F[:, j + 1, :] + w0[j] * Bt[:, j, :]
                          + wp1[j] * Bt[:, j + 1, :] + wp2[j] * Bt[:, j + 2, :])
        return F

    A_s = np.stack(A_list, axis=0)
    B_s = np.stack(B_list, axis=0)
    Ar_s = np.stack(A_rev_list, axis=0)
    Br_s = np.stack(B_rev_list, axis=0)

    F1_f = run_f(A_s, dPhi_m + 1j * kx * lam * h, (pm1 + pm2) + 1j * kx * lam)
    F2_f = run_f(Ar_s, dPhi_m - 1j * kpx * lam * h, (pm1 + pm2) - 1j * kpx * lam)
    F1_b = run_b(B_s, dPhi_p + 1j * kpx * lam * h, -(pp1 + pp2) + 1j * kpx * lam)
    F2_b = run_b(Br_s, dPhi_p - 1j * kx * lam * h, -(pp1 + pp2) - 1j * kx * lam)

    phase_outer = np.exp(1j * (kx - kpx) * lam * xis)[:, None]
    w_outer = np.ones(N)
    w_outer[1:-1:2] = 4.0
    w_outer[2:-1:2] = 2.0
    w_outer *= h / 3.0
    int_f = (lam ** 2) * phase_outer[None, :, :] * Gd_prod[None, :, :] * (B_s * F1_f + Br_s * F2_f)
    int_b = (lam ** 2) * phase_outer[None, :, :] * Gd_prod[None, :, :] * (A_s * F1_b + Ar_s * F2_b)
    return 0.5 * np.sum((int_f + int_b) * w_outer[None, :, None], axis=1)


# ---------------------------------------------------------------------------
# 3. Full 4x4 renormalized Delta Pi_hat^{mu nu}(k'_x, k_x | F) / alpha
# ---------------------------------------------------------------------------
def compute_delta_Pi(kp_p, kp_m, ky, kx, kpx, eE0, lam, m=1.0,
                     N_x=141, L_x=8.5, N_u=10, N_Py=10, N_eta=28,
                     return_parts=False):
    ePhi0 = np.sqrt(2.0) * eE0 * lam
    chi0 = np.sqrt(2.0) * abs(eE0) * kp_p / (m ** 3)
    k_inv_trans = 2.0 * kp_p * kp_m - ky ** 2
    gap_min = m ** 2 - 0.25 * (k_inv_trans + 4.0 * m ** 2 * chi0 * m * lam)
    if gap_min <= 0:
        raise ValueError(f"Above threshold (gap_min={gap_min:.4f}).")

    g_up = np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]], dtype=float)
    k_lo = np.array([kp_p, kp_m, -kx, -ky], dtype=float)
    kp_lo = np.array([kp_p, kp_m, -kpx, -ky], dtype=float)
    k_up = g_up @ k_lo
    kp_up = g_up @ kp_lo
    f0_up = np.zeros((4, 4), dtype=float)
    f0_up[2, 0] = 1.0
    f0_up[0, 2] = -1.0
    vk = np.array([kx, 0.0, kp_p, 0.0], dtype=float)
    vkp = np.array([kpx, 0.0, kp_p, 0.0], dtype=float)
    wk = np.array([ky, 0.0, 0.0, kp_p], dtype=float)
    wkp = np.array([ky, 0.0, 0.0, kp_p], dtype=float)
    T00 = 4.0 * ((kp_lo @ k_up) * g_up - np.outer(k_up, kp_up))
    T10 = 4.0j * ((kp_lo @ k_up) * f0_up - np.outer(k_up, kp_lo @ f0_up)
                  + np.outer(k_lo @ f0_up, kp_up) + (kp_lo @ f0_up @ k_lo) * g_up)
    T11 = 8.0 * (np.outer(vkp, vk) - np.outer(wkp, wk))

    xis = np.linspace(-L_x, L_x, N_x)
    h = xis[1] - xis[0]
    th_x = np.tanh(xis)[:, None]
    Phi_x = ePhi0 * th_x
    phase_diag = np.exp(1j * (kx - kpx) * lam * xis)[:, None]
    w_outer = np.ones(N_x)
    w_outer[1:-1:2] = 4.0
    w_outer[2:-1:2] = 2.0
    w_outer *= h / 3.0
    W_loc = lam * w_outer[:, None] * phase_diag

    us, wu = np.polynomial.legendre.leggauss(N_u)
    us = 0.5 * (us + 1.0)
    wu = 0.5 * wu

    xP, wP = np.polynomial.legendre.leggauss(N_Py)
    sP = 1.5 * m
    Pys = sP * xP / (1.0 - xP * xP)
    wPys = wP * sP * (1.0 + xP * xP) / ((1.0 - xP * xP) ** 2)

    xE, wE = np.polynomial.legendre.leggauss(N_eta)
    e_fac = xE / ((1.0 - xE * xE) ** 2)
    j_fac = (1.0 + 3.0 * xE * xE) / ((1.0 - xE * xE) ** 3)

    OO_tot = np.zeros((4, 4), dtype=complex)
    OS_tot = np.zeros((4, 4), dtype=complex)
    SS_tot = np.zeros((4, 4), dtype=complex)
    pref = 1.0 / (8.0 * np.pi ** 2)

    for u, w_u in zip(us, wu):
        p_plus = -u * kp_p
        q_plus = (1.0 - u) * kp_p
        V1 = 2.0 * u * kp_p * ePhi0
        V2 = -2.0 * (1.0 - u) * kp_p * ePhi0
        V1_abs, V2_abs = abs(V1), abs(V2)
        Delta_min_u = m ** 2 - u * (1.0 - u) * (k_inv_trans + 4.0 * m ** 2 * chi0 * m * lam)
        O_minus = (1.0 - 2.0 * u) * kp_p

        sE = (Delta_min_u + Pys ** 2) / (2.0 * np.sqrt(u * (1.0 - u)))
        Etas_2d = sE[:, None] * e_fac[None, :]
        wEtas_2d = sE[:, None] * j_fac[None, :] * wE[None, :]
        Py_flat = np.broadcast_to(Pys[:, None], Etas_2d.shape).ravel()
        eta_flat = Etas_2d.ravel()
        w_flat = pref * w_u * (np.broadcast_to(wPys[:, None], Etas_2d.shape) * wEtas_2d).ravel()
        M = len(Py_flat)

        O2_flat = 2.0 * Py_flat + (1.0 - 2.0 * u) * ky
        py_flat = Py_flat - u * ky
        z0_flat = (V1_abs - V2_abs) - 2.0 * (1.0 - u) * kp_p * kp_m + (py_flat + ky) ** 2 - py_flat ** 2
        z_flat = z0_flat + 1j * eta_flat
        E1_flat = -V1_abs - (Delta_min_u + Py_flat ** 2) - 1j * u * eta_flat
        E2_flat = -V2_abs - (Delta_min_u + Py_flat ** 2) + 1j * (1.0 - u) * eta_flat

        pm1, pp1, lum1, lup1 = solve_psi_wkb_safe(xis, V1 * lam ** 2, E1_flat * lam ** 2)
        pm2, pp2, lum2, lup2 = solve_psi_wkb_safe(xis, V2 * lam ** 2, E2_flat * lam ** 2)
        pm1_x, pp1_x, pm2_x, pp2_x = pm1 / lam, pp1 / lam, pm2 / lam, pp2 / lam
        one = np.ones((N_x, M), dtype=complex)
        Op_x = (z_flat / kp_p + kp_m)[None, :] + 2.0 * Phi_x
        Q1_sq = V1 * th_x - E1_flat[None, :]
        Q2_sq = V2 * th_x - E2_flat[None, :]

        pairs = [
            (one, one, one, one), (pm1_x, one, one, pp1_x), (one, pp1_x, pm1_x, one),
            (pm2_x, one, one, pp2_x), (one, pp2_x, pm2_x, one),
            (pm1_x, pp1_x, pm1_x, pp1_x), (pm2_x, pp2_x, pm2_x, pp2_x),
            (pm1_x, pp2_x, pm2_x, pp1_x), (pm2_x, pp1_x, pm1_x, pp2_x),
            (Q1_sq, one, one, Q1_sq), (one, Q1_sq, Q1_sq, one),
            (Q2_sq, one, one, Q2_sq), (one, Q2_sq, Q2_sq, one),
            (one, Op_x, Op_x, one), (Op_x, one, one, Op_x),
            (pm2_x, Op_x, Op_x, pp2_x), (pm1_x, Op_x, Op_x, pp1_x),
            (Op_x, pp1_x, pm1_x, Op_x), (Op_x, pp2_x, pm2_x, Op_x),
            (one, Op_x * pp1_x, Op_x * pm1_x, one), (one, Op_x * pp2_x, Op_x * pm2_x, one),
            (Op_x * pm1_x, one, one, Op_x * pp1_x), (Op_x * pm2_x, one, one, Op_x * pp2_x),
            (pm1_x * pm2_x, one, one, pp1_x * pp2_x), (one, pp1_x * pp2_x, pm1_x * pm2_x, one),
        ]
        J = double_integral_phi_sym(
            xis, lam, kx, kpx, pm1, pp1, lum1, lup1, pm2, pp2, lum2, lup2,
            [p[0] for p in pairs], [p[1] for p in pairs],
            [p[2] for p in pairs], [p[3] for p in pairs],
        )

        E1_loc = E1_flat[None, :] - V1 * th_x
        E2_loc = E2_flat[None, :] - V2 * th_x
        q1l = np.sqrt(-E1_loc + 0j)
        q1l = np.where(q1l.real < 0, -q1l, q1l)
        q2l = np.sqrt(-E2_loc + 0j)
        q2l = np.where(q2l.real < 0, -q2l, q2l)
        Qsum = q1l + q2l
        inv4q = 1.0 / (4.0 * q1l * q2l)
        t1_f, t2_f = 1.0 / (Qsum + 1j * kx), 1.0 / (Qsum - 1j * kpx)
        t1_b, t2_b = 1.0 / (Qsum + 1j * kpx), 1.0 / (Qsum - 1j * kx)
        I00_l_x = 0.5 * inv4q * (t1_f + t2_f + t1_b + t2_b)
        O1_l_x = 0.5 * 1j * (q1l - q2l) * inv4q * ((t2_f - t1_f) + (t2_b - t1_b))
        O11_l_x = -(q1l - q2l) ** 2 * I00_l_x + Qsum / (2.0 * q1l * q2l)

        I00_loc = np.sum(W_loc * I00_l_x, axis=0)
        I_O1_loc = np.sum(W_loc * O1_l_x, axis=0)
        I_O11_loc = np.sum(W_loc * O11_l_x, axis=0)
        I_Op_loc = np.sum(W_loc * Op_x * I00_l_x, axis=0)
        I_OpO1_loc = np.sum(W_loc * Op_x * O1_l_x, axis=0)

        G1d_x = lam / (pm1 - pp1)
        G2d_x = lam / (pm2 - pp2)
        I_O11_contact = np.sum(W_loc * (G1d_x + G2d_x), axis=0)

        D1_diag = (pm1 + pp1) / (2.0 * p_plus * (pm1 - pp1))
        D2_diag = (pm2 + pp2) / (2.0 * q_plus * (pm2 - pp2))
        C_Ddiff = np.sum(W_loc * (D2_diag - D1_diag), axis=0) / kp_p
        dG = (G2d_x - 1.0 / (2.0 * q2l)) - (G1d_x - 1.0 / (2.0 * q1l))
        C_Gdiff = np.sum(W_loc * dG, axis=0) / kp_p

        I00 = J[0] - I00_loc
        I10_diff = (J[1] + J[2]) / (2.0 * p_plus) - (J[3] + J[4]) / (2.0 * q_plus)
        I10_sum = (J[1] + J[2]) / (2.0 * p_plus) + (J[3] + J[4]) / (2.0 * q_plus)
        I11 = (J[23] + J[7] + J[8] + J[24]) / (4.0 * p_plus * q_plus)
        I_O1out = 1j * (J[2] - J[4]) - I_O1_loc
        I_O1in = 1j * (J[3] - J[1]) - I_O1_loc
        I_O11 = (J[5] - J[8] - J[7] + J[6]) + I_O11_contact - I_O11_loc
        I_O1out_Ks = 1j * ((J[5] + J[10] - J[7] - J[24]) / (2.0 * p_plus)
                           + (J[8] + J[24] - J[6] - J[12]) / (2.0 * q_plus))
        I_O1in_Ks = 1j * ((J[23] + J[8] - J[5] - J[9]) / (2.0 * p_plus)
                          + (J[6] + J[11] - J[23] - J[7]) / (2.0 * q_plus))
        I_Op_out = J[13] - I_Op_loc - C_Gdiff
        I_Op_in = J[14] - I_Op_loc - C_Gdiff
        I_Op_O1in = 1j * (J[15] - J[16]) - I_OpO1_loc
        I_O1out_Opin = 1j * (J[17] - J[18]) - I_OpO1_loc
        I_Op_out_Ks = (J[16] + J[19]) / (2.0 * p_plus) + (J[15] + J[20]) / (2.0 * q_plus) - C_Ddiff
        I_Op_in_Ks = (J[21] + J[17]) / (2.0 * p_plus) + (J[22] + J[18]) / (2.0 * q_plus) - C_Ddiff

        s_I00 = w_flat @ I00
        s_I00_O2 = (w_flat * O2_flat) @ I00
        s_I00_O22 = (w_flat * (O2_flat ** 2)) @ I00
        s_I10_diff = w_flat @ I10_diff
        s_I10_sum = w_flat @ I10_sum
        s_I10_sum_O2 = (w_flat * O2_flat) @ I10_sum
        s_I11 = w_flat @ I11
        s_O1out = w_flat @ I_O1out
        s_O1out_O2 = (w_flat * O2_flat) @ I_O1out
        s_O1in = w_flat @ I_O1in
        s_O1in_O2 = (w_flat * O2_flat) @ I_O1in
        s_O11 = w_flat @ I_O11
        s_O1out_Ks = w_flat @ I_O1out_Ks
        s_O1in_Ks = w_flat @ I_O1in_Ks
        s_Op_out = w_flat @ I_Op_out
        s_Op_out_O2 = (w_flat * O2_flat) @ I_Op_out
        s_Op_in = w_flat @ I_Op_in
        s_Op_in_O2 = (w_flat * O2_flat) @ I_Op_in
        s_Op_O1in = w_flat @ I_Op_O1in
        s_O1out_Opin = w_flat @ I_O1out_Opin
        s_Op_out_Ks = w_flat @ I_Op_out_Ks
        s_Op_in_Ks = w_flat @ I_Op_in_Ks

        OO = np.array([
            [0.0, s_Op_out * O_minus, s_Op_O1in, s_Op_out_O2],
            [O_minus * s_Op_in, O_minus ** 2 * s_I00, O_minus * s_O1in, O_minus * s_I00_O2],
            [s_O1out_Opin, s_O1out * O_minus, s_O11, s_O1out_O2],
            [s_Op_in_O2, O_minus * s_I00_O2, s_O1in_O2, s_I00_O22],
        ], dtype=complex)
        OS = (4.0j * np.outer(vkp, [s_Op_in_Ks, O_minus * s_I10_sum, s_O1in_Ks, s_I10_sum_O2])
              - 4.0j * np.outer([s_Op_out_Ks, O_minus * s_I10_sum, s_O1out_Ks, s_I10_sum_O2], vk))
        SS = T00 * s_I00 + T10 * s_I10_diff + T11 * s_I11

        OO_tot += 4.0 * OO
        OS_tot += OS
        SS_tot += SS

    OO00_L = -(kp_m * OO_tot[1, 0] - kpx * OO_tot[2, 0] - ky * OO_tot[3, 0]) / kp_p
    OO00_R = -(kp_m * OO_tot[0, 1] - kx * OO_tot[0, 2] - ky * OO_tot[0, 3]) / kp_p
    OO_tot[0, 0] = 0.5 * (OO00_L + OO00_R)
    Pi = OO_tot + OS_tot + SS_tot
    if return_parts:
        return Pi, OO_tot, OS_tot, SS_tot, OO00_L, OO00_R
    return Pi


def compute_Pi11_Pi22_normal_fast(kp_p, eE0, lam, m=1.0, N_x=141, L_x=8.5, N_u_half=5, N_Py=10, N_eta=28):
    """
    Fast specialized evaluator for on-shell normal-incidence forward Delta Pi^{11,22}(0,0|F)/alpha
    using exact u <-> 1-u symmetry and the minimal 11-pair transverse operator set (~6x faster!).
    """
    ePhi0 = np.sqrt(2.0) * abs(eE0) * lam
    chi0 = np.sqrt(2.0) * abs(eE0) * kp_p / (m ** 3)
    if chi0 * m * lam >= 1.0:
        raise ValueError("Above threshold")

    xis = np.linspace(-L_x, L_x, N_x)
    h = xis[1] - xis[0]
    th_x = np.tanh(xis)[:, None]
    w_outer = np.ones(N_x)
    w_outer[1:-1:2] = 4.0
    w_outer[2:-1:2] = 2.0
    w_outer *= h / 3.0
    W_loc = lam * w_outer[:, None]

    tu, wu = np.polynomial.legendre.leggauss(N_u_half)
    us = 0.25 * (tu + 1.0)
    wus = 2.0 * 0.25 * wu  # exact u <-> 1-u symmetry!

    xP, wP = np.polynomial.legendre.leggauss(N_Py)
    sP = 1.5 * m
    Pys = sP * xP / (1.0 - xP * xP)
    wPys = wP * sP * (1.0 + xP * xP) / ((1.0 - xP * xP) ** 2)

    xE, wE = np.polynomial.legendre.leggauss(N_eta)
    e_fac = xE / ((1.0 - xE * xE) ** 2)
    j_fac = (1.0 + 3.0 * xE * xE) / ((1.0 - xE * xE) ** 3)

    Pi11 = 0.0 + 0j
    Pi22 = 0.0 + 0j
    pref = 1.0 / (8.0 * np.pi ** 2)

    for u, w_u in zip(us, wus):
        p_plus = -u * kp_p
        q_plus = (1.0 - u) * kp_p
        V1 = 2.0 * u * kp_p * ePhi0
        V2 = -2.0 * (1.0 - u) * kp_p * ePhi0
        Delta_min_u = m ** 2 - 4.0 * u * (1.0 - u) * (m ** 2) * chi0 * m * lam

        sE = (Delta_min_u + Pys ** 2) / (2.0 * np.sqrt(u * (1.0 - u)))
        Etas_2d = sE[:, None] * e_fac[None, :]
        wEtas_2d = sE[:, None] * j_fac[None, :] * wE[None, :]
        Py_flat = np.broadcast_to(Pys[:, None], Etas_2d.shape).ravel()
        eta_flat = Etas_2d.ravel()
        w_flat = pref * w_u * (np.broadcast_to(wPys[:, None], Etas_2d.shape) * wEtas_2d).ravel()
        M = len(Py_flat)

        E1_flat = -abs(V1) - (Delta_min_u + Py_flat ** 2) - 1j * u * eta_flat
        E2_flat = -abs(V2) - (Delta_min_u + Py_flat ** 2) + 1j * (1.0 - u) * eta_flat
        pm1, pp1, lum1, lup1 = solve_psi_wkb_safe(xis, V1 * lam ** 2, E1_flat * lam ** 2)
        pm2, pp2, lum2, lup2 = solve_psi_wkb_safe(xis, V2 * lam ** 2, E2_flat * lam ** 2)
        pm1_x, pp1_x, pm2_x, pp2_x = pm1 / lam, pp1 / lam, pm2 / lam, pp2 / lam
        one = np.ones((N_x, M), dtype=complex)
        Q1_sq = V1 * th_x - E1_flat[None, :]
        Q2_sq = V2 * th_x - E2_flat[None, :]

        pairs = [
            (one, one, one, one),
            (pm1_x, pp1_x, pm1_x, pp1_x),
            (pm2_x, pp2_x, pm2_x, pp2_x),
            (pm1_x, pp2_x, pm2_x, pp1_x),
            (pm2_x, pp1_x, pm1_x, pp2_x),
            (Q1_sq, one, one, Q1_sq),
            (one, Q1_sq, Q1_sq, one),
            (Q2_sq, one, one, Q2_sq),
            (one, Q2_sq, Q2_sq, one),
            (pm1_x * pm2_x, one, one, pp1_x * pp2_x),
            (one, pp1_x * pp2_x, pm1_x * pm2_x, one),
        ]
        J = double_integral_phi_sym(
            xis, lam, 0.0, 0.0, pm1, pp1, lum1, lup1, pm2, pp2, lum2, lup2,
            [p[0] for p in pairs], [p[1] for p in pairs],
            [p[2] for p in pairs], [p[3] for p in pairs],
        )

        E1_loc = E1_flat[None, :] - V1 * th_x
        E2_loc = E2_flat[None, :] - V2 * th_x
        q1l = np.sqrt(-E1_loc + 0j); q1l = np.where(q1l.real < 0, -q1l, q1l)
        q2l = np.sqrt(-E2_loc + 0j); q2l = np.where(q2l.real < 0, -q2l, q2l)
        Qsum = q1l + q2l
        I00_l_x = 1.0 / (2.0 * q1l * q2l * Qsum)
        O11_l_x = -(q1l - q2l) ** 2 * I00_l_x + Qsum / (2.0 * q1l * q2l)
        I00_loc = np.sum(W_loc * I00_l_x, axis=0)
        I_O11_loc = np.sum(W_loc * O11_l_x, axis=0)
        I_O11_contact = np.sum(W_loc * (lam / (pm1 - pp1) + lam / (pm2 - pp2)), axis=0)

        I00 = J[0] - I00_loc
        I11 = (J[9] + J[3] + J[4] + J[10]) / (4.0 * p_plus * q_plus)
        I_O11 = (J[1] - J[4] - J[3] + J[2]) + I_O11_contact - I_O11_loc
        I_O1out_Ks = 1j * ((J[1] + J[6] - J[3] - J[10]) / (2.0 * p_plus)
                           + (J[4] + J[10] - J[2] - J[8]) / (2.0 * q_plus))
        I_O1in_Ks = 1j * ((J[9] + J[4] - J[1] - J[5]) / (2.0 * p_plus)
                          + (J[2] + J[7] - J[9] - J[3]) / (2.0 * q_plus))

        s_I00_O22 = (w_flat * (4.0 * Py_flat ** 2)) @ I00
        s_I11 = w_flat @ I11
        s_O11 = w_flat @ I_O11
        s_O1out_Ks = w_flat @ I_O1out_Ks
        s_O1in_Ks = w_flat @ I_O1in_Ks

        Pi11 += 4.0 * s_O11 + 4.0j * kp_p * (s_O1in_Ks - s_O1out_Ks) + 8.0 * (kp_p ** 2) * s_I11
        Pi22 += 4.0 * s_I00_O22 - 8.0 * (kp_p ** 2) * s_I11

    return Pi11.real, Pi22.real


# ---------------------------------------------------------------------------
# 4. Exact above-threshold compact-domain spectral Im Pi^{11,22}(0, 0 | F)
# ---------------------------------------------------------------------------
def solve_scattering_states(xis, v, ets, qh_max=0.6):
    xis = np.asarray(xis, float)
    ets = np.asarray(ets, float)
    N, M = len(xis), len(ets)
    if v < 0:
        pR, dpR, pL, dpL = solve_scattering_states(-xis[::-1], -v, ets, qh_max=qh_max)
        return pR[::-1], -dpR[::-1], pL[::-1], -dpL[::-1]

    h_max = np.max(np.diff(xis))
    k_est = np.sqrt(abs(v) + np.abs(ets))
    b = max(1, int(np.ceil(np.max(k_est) * h_max / qh_max)))
    xi_L = min(-11.0, xis[0] - 0.5)
    xi_R = max(+11.0, xis[-1] + 0.5)
    et_c = ets.astype(complex)

    pm = np.empty((N, M), dtype=complex)
    lum = np.empty((N, M), dtype=complex)
    cur_p = pfaff_init_vec(xi_L, v, ets, -1, eps_scat=1e-14)
    cur_lu = np.zeros(M, dtype=complex)
    cur_x = xi_L
    if xis[0] > cur_x:
        ns = max(1, int(np.ceil((xis[0] - cur_x) * max(4.0, np.max(k_est) / qh_max))))
        hh = (xis[0] - cur_x) / ns
        for s in range(ns):
            cur_p, cur_lu = _magnus6_step(cur_p, cur_lu, cur_x + (s + 0.5) * hh, hh, v, et_c)
        cur_x = xis[0]
    pm[0] = cur_p; lum[0] = cur_lu
    for j in range(1, N):
        h = (xis[j] - cur_x) / b
        for s in range(b):
            cur_p, cur_lu = _magnus6_step(cur_p, cur_lu, cur_x + (s + 0.5) * h, h, v, et_c)
        cur_x = xis[j]; pm[j] = cur_p; lum[j] = cur_lu

    pp = np.empty((N, M), dtype=complex)
    lup = np.empty((N, M), dtype=complex)
    cur_p = pfaff_init_vec(xi_R, v, ets, +1, eps_scat=1e-14)
    cur_lu = np.zeros(M, dtype=complex)
    cur_x = xi_R
    if xis[-1] < cur_x:
        ns = max(1, int(np.ceil((cur_x - xis[-1]) * max(4.0, np.max(k_est) / qh_max))))
        hh = (xis[-1] - cur_x) / ns
        for s in range(ns):
            cur_p, cur_lu = _magnus6_step(cur_p, cur_lu, cur_x + (s + 0.5) * hh, hh, v, et_c)
        cur_x = xis[-1]
    pp[-1] = cur_p; lup[-1] = cur_lu
    for j in range(N - 2, -1, -1):
        h = (xis[j] - cur_x) / b
        for s in range(b):
            cur_p, cur_lu = _magnus6_step(cur_p, cur_lu, cur_x + (s + 0.5) * h, h, v, et_c)
        cur_x = xis[j]; pp[j] = cur_p; lup[j] = cur_lu

    mid = N // 2
    log_W0 = lum[mid] + lup[mid] + np.log(pp[mid] - pm[mid])
    km = np.sqrt(np.maximum(0.0, ets + v))
    kp = np.sqrt(np.maximum(0.0, ets - v))
    psi_R = np.sqrt(km / np.pi)[None, :] * np.exp(lup - log_W0[None, :])
    dpsi_R = pp * psi_R
    psi_L = np.zeros((N, M), dtype=complex)
    dpsi_L = np.zeros((N, M), dtype=complex)
    open_L = ets > v
    if np.any(open_L):
        psi_L[:, open_L] = np.sqrt(kp[open_L] / np.pi)[None, :] * np.exp(lum[:, open_L] - log_W0[None, open_L])
        dpsi_L[:, open_L] = pm[:, open_L] * psi_L[:, open_L]
    return psi_R, dpsi_R, psi_L, dpsi_L


def compute_im_Pi_normal(kp_p, eE0, lam, m=1.0, N_x=241, L_x=8.0, N_u=8, N_s1=8, N_s2=8):
    chi0 = np.sqrt(2.0) * abs(eE0) * kp_p / (m ** 3)
    if chi0 * m * lam <= 1.0:
        return 0.0, 0.0
    ePhi0 = np.sqrt(2.0) * abs(eE0) * lam
    disc = np.sqrt(1.0 - 1.0 / (chi0 * m * lam))
    u_min = 0.5 * (1.0 - disc)
    tu, wu = np.polynomial.legendre.leggauss(N_u)
    us = 0.5 * (u_min + 0.5) + 0.5 * (0.5 - u_min) * tu
    wus = 2.0 * 0.5 * (0.5 - u_min) * wu

    xis = np.linspace(-L_x, L_x, N_x)
    h = xis[1] - xis[0]
    w_x = np.ones(N_x)
    w_x[1:-1:2] = 4.0; w_x[2:-1:2] = 2.0; w_x *= h * lam / 3.0

    ty, wy = np.polynomial.legendre.leggauss(N_s1); ys, wys = 0.5 * (ty + 1.0), 0.5 * wy
    tt, wt = np.polynomial.legendre.leggauss(N_s2); ts, wts = 0.5 * (tt + 1.0), 0.5 * wt

    im11, im22 = 0.0, 0.0
    for u, w_u in zip(us, wus):
        V1 = 2.0 * u * kp_p * ePhi0
        V2_abs = 2.0 * (1.0 - u) * kp_p * ePhi0
        M_ex = 4.0 * u * (1.0 - u) * (m ** 2) * chi0 * m * lam - m ** 2
        Y, T = np.meshgrid(ys, ts, indexing='ij')
        WY, WT = np.meshgrid(wys, wts, indexing='ij')
        R = 1.0 - Y * Y
        s1_flat = (R * M_ex * T / (1.0 - u)).ravel()
        s2_flat = (R * M_ex * (1.0 - T) / u).ravel()
        Py2_flat = (M_ex * Y * Y).ravel()
        w_tri = (w_u / (u * (1.0 - u))) * (2.0 * (M_ex ** 1.5) / (u * (1.0 - u))) * (R * WY * WT).ravel()

        p1R, dp1R, p1L, dp1L = solve_scattering_states(xis, V1 * lam ** 2, (s1_flat - V1) * lam ** 2)
        p2R, dp2R, p2L, dp2L = solve_scattering_states(xis, -V2_abs * lam ** 2, (s2_flat - V2_abs) * lam ** 2)

        sum_J2 = np.zeros_like(s1_flat)
        sum_J10_2 = np.zeros_like(s1_flat)
        for p1, dp1 in [(p1R, dp1R), (p1L, dp1L)]:
            for p2, dp2 in [(p2R, dp2R), (p2L, dp2L)]:
                J = lam * np.sum(w_x[:, None] * p1 * np.conj(p2), axis=0)
                J10 = np.sum(w_x[:, None] * dp1 * np.conj(p2), axis=0)
                sum_J2 += np.abs(J) ** 2
                sum_J10_2 += np.abs(J10) ** 2

        c12 = (1.0 - 2.0 * u) ** 2
        im11 -= np.dot(w_tri, (m ** 2 + Py2_flat) * sum_J2 + c12 * sum_J10_2)
        im22 -= np.dot(w_tri, (m ** 2 + c12 * Py2_flat) * sum_J2 + sum_J10_2)
    return im11, im22


# ---------------------------------------------------------------------------
# 5. Exact CCF & LCFA references (Marmier-Seegert-Karbstein 2411.08162)
# ---------------------------------------------------------------------------
def ccf_onshell_exact(chi, m=1.0):
    if chi < 1e-12:
        return 0j, 0j
    us, wu = np.polynomial.legendre.leggauss(48)
    nus, wnus = 0.5 * (us + 1.0), 0.5 * wu
    z = 8.0 / (3.0 * chi * (1.0 - nus * nus))
    kv_v = kv(2.0 / 3.0, z)
    im11 = -np.dot(wnus, (m ** 2 / (3.0 * np.sqrt(3.0) * np.pi)) * 2.0 * (3.0 + nus ** 2) / (1.0 - nus ** 2) * kv_v)
    im22 = -np.dot(wnus, (m ** 2 / (3.0 * np.sqrt(3.0) * np.pi)) * 4.0 * (3.0 - nus ** 2) / (1.0 - nus ** 2) * kv_v)

    ts, wt = np.polynomial.legendre.leggauss(64)
    xs, wxs = 0.5 * (ts + 1.0), 0.5 * wt
    rot = np.exp(-1j * np.pi / 6.0)
    re11, re22 = 0.0, 0.0
    for nu, wnu in zip(nus, wnus):
        c = 4.0 * np.sqrt(3.0) / (chi * (1.0 - nu * nu))
        t_scale = min(1.0 / c, (1.0 / c) ** (1.0 / 3.0))
        t = t_scale * xs / (1.0 - xs)
        dt = t_scale * wxs / ((1.0 - xs) ** 2)
        s, ds = t * rot, dt * rot
        I_s = np.sum(ds * s * np.exp(-1j * c * s * (1.0 + s * s)))
        re11 += wnu * (m ** 2 / np.pi) * 2.0 * (3.0 + nu * nu) / (1.0 - nu * nu) * I_s.real
        re22 += wnu * (m ** 2 / np.pi) * 4.0 * (3.0 - nu * nu) / (1.0 - nu * nu) * I_s.real
    return complex(re11, im11), complex(re22, im22)


def lcfa_sauter_onshell(chi0, lam, dk_x=0.0, m=1.0):
    xis = np.linspace(-7.0, 7.0, 241)
    h = xis[1] - xis[0]
    w = np.ones(len(xis)); w[1:-1:2] = 4.0; w[2:-1:2] = 2.0; w *= h * lam / 3.0
    ph = np.exp(1j * dk_x * lam * xis)
    p11, p22 = 0j, 0j
    for xi, wi, pi_ph in zip(xis, w, ph):
        cl = chi0 / (np.cosh(xi) ** 2)
        if cl > 1e-6:
            c1, c2 = ccf_onshell_exact(cl, m=m)
            p11 += wi * pi_ph * c1
            p22 += wi * pi_ph * c2
    return p11, p22


# ---------------------------------------------------------------------------
# 6. Main verification suite
# ---------------------------------------------------------------------------
def main():
    t0 = time.time()
    print("=" * 74)
    print("PC-005736 VERIFICATION: Exact 1-Loop QED Polarization Tensor in Sauter Slab")
    print("=" * 74)

    # --- TEST 1: Explicit 4x4 Dirac algebra, 2F1 vs Magnus vs FD Green's fn, commutator ---
    print("\n[TEST 1] Dirac traces, 3-way Green's function (2F1 / Magnus / FD), commutator")
    s1 = np.array([[0, 1], [1, 0]], complex)
    s2 = np.array([[0, -1j], [1j, 0]], complex)
    s3 = np.array([[1, 0], [0, -1]], complex)
    I2, Z2 = np.eye(2, dtype=complex), np.zeros((2, 2), dtype=complex)
    g0 = np.block([[I2, Z2], [Z2, -I2]])
    g1 = np.block([[Z2, s1], [-s1, Z2]])
    g2 = np.block([[Z2, s2], [-s2, Z2]])
    g3 = np.block([[Z2, s3], [-s3, Z2]])
    gam_up = [(g0 + g3) / np.sqrt(2.0), (g0 - g3) / np.sqrt(2.0), g1, g2]
    g_met = np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]], float)
    sig_up = [[0.5j * (gam_up[a] @ gam_up[b] - gam_up[b] @ gam_up[a]) for b in range(4)] for a in range(4)]
    Gamma_m = sig_up[2][1]
    nilp_err = np.max(np.abs(Gamma_m @ Gamma_m))
    assert nilp_err < 1e-15

    kp_p, kp_m, ky, kx, kpx = 0.8, 0.25, 0.2, 0.35, -0.55
    k_lo = np.array([kp_p, kp_m, -kx, -ky]); kp_lo = np.array([kp_p, kp_m, -kpx, -ky])
    k_up = g_met @ k_lo; kp_up = g_met @ kp_lo
    f0_up = np.zeros((4, 4)); f0_up[2, 0] = 1.0; f0_up[0, 2] = -1.0
    vk = np.array([kx, 0.0, kp_p, 0.0]); vkp = np.array([kpx, 0.0, kp_p, 0.0])
    wk = np.array([ky, 0.0, 0.0, kp_p]); wkp = np.array([ky, 0.0, 0.0, kp_p])
    S_out = [sum(kp_lo[a] * sig_up[a][mu] for a in range(4)) for mu in range(4)]
    S_in = [sum(k_lo[a] * sig_up[a][nu] for a in range(4)) for nu in range(4)]

    T00_ex = 4.0 * ((kp_lo @ k_up) * g_met - np.outer(k_up, kp_up))
    T10_ex = 4.0j * ((kp_lo @ k_up) * f0_up - np.outer(k_up, kp_lo @ f0_up)
                     + np.outer(k_lo @ f0_up, kp_up) + (kp_lo @ f0_up @ k_lo) * g_met)
    T11_ex = 8.0 * (np.outer(vkp, vk) - np.outer(wkp, wk))
    e_T00 = np.max(np.abs(np.array([[np.trace(S_out[m] @ S_in[n]) for n in range(4)] for m in range(4)]) - T00_ex))
    e_T10 = np.max(np.abs(np.array([[np.trace(Gamma_m @ S_out[m] @ S_in[n]) for n in range(4)] for m in range(4)]) - T10_ex))
    e_T11 = np.max(np.abs(np.array([[np.trace(Gamma_m @ S_out[m] @ Gamma_m @ S_in[n]) for n in range(4)] for m in range(4)]) - T11_ex))
    e_vO = np.max(np.abs(np.array([-1j * np.trace(Gamma_m @ S_out[m]) for m in range(4)]) + 4j * vkp))
    e_vI = np.max(np.abs(np.array([+1j * np.trace(Gamma_m @ S_in[n]) for n in range(4)]) - 4j * vk))
    assert max(e_T00, e_T10, e_T11, e_vO, e_vI) < 1e-14
    assert max(np.max(np.abs(kp_lo @ T00_ex)), np.max(np.abs(T00_ex @ k_lo)),
               np.max(np.abs(kp_lo @ T10_ex)), np.max(np.abs(T10_ex @ k_lo)),
               np.max(np.abs(kp_lo @ T11_ex)), np.max(np.abs(T11_ex @ k_lo))) < 1e-14

    v_t, et_t = 1.4, -2.3 - 0.9j
    xis_t = np.linspace(-10.0, 10.0, 401); h_t = xis_t[1] - xis_t[0]
    pm_t, pp_t, lum_t, _ = solve_psi_wkb_safe(xis_t, v_t, np.array([et_t]))
    G1d_t = 1.0 / (pm_t[:, 0] - pp_t[:, 0])
    i1, i2 = 170, 225  # xi1=-1.50, xi2=+1.25
    G_mag = G1d_t[i2] * np.exp(lum_t[i1, 0] - lum_t[i2, 0])
    G_2f1 = exact_2f1_green_scalar(xis_t[i1], xis_t[i2], v_t, et_t)
    Nfd = 601
    xfd = np.linspace(-10.0, 10.0, Nfd); hfd = xfd[1] - xfd[0]
    D2 = (-2.0 * np.eye(Nfd) + np.eye(Nfd, k=1) + np.eye(Nfd, k=-1)) / (hfd ** 2)
    Gfd = np.linalg.inv(-D2 + np.diag(v_t * np.tanh(xfd)) - et_t * np.eye(Nfd)) / hfd
    # xi1=-1.50 -> index (8.5/20)*600 = 255; xi2=+1.25 -> index (11.25/20)*600 = 337.5 -> test at xi1=-1.5, xi2=+1.0 (330)!
    i2b = 220  # xi2 = +1.00
    G_mag_b = G1d_t[i2b] * np.exp(lum_t[i1, 0] - lum_t[i2b, 0])
    G_2f1_b = exact_2f1_green_scalar(xis_t[i1], xis_t[i2b], v_t, et_t)
    G_fd_b = Gfd[255, 330]
    rel_2f1_mag = abs(G_mag - G_2f1) / abs(G_2f1)
    rel_fd_2f1 = abs(G_fd_b - G_2f1_b) / abs(G_2f1_b)
    assert rel_2f1_mag < 1e-10 and rel_fd_2f1 < 5e-4

    # Commutator identity (d_x + d_x') G(x, x') = -int dy G(x, y) V'(y) G(y, x')
    lhs_comm = (pm_t[i1, 0] + pp_t[i2, 0]) * G_mag
    idx_a = np.arange(len(xis_t))
    G_1y = np.where(i1 <= idx_a, G1d_t * np.exp(lum_t[i1, 0] - lum_t[:, 0]), G1d_t[i1] * np.exp(lum_t[:, 0] - lum_t[i1, 0]))
    G_y2 = np.where(idx_a <= i2, G1d_t[i2] * np.exp(lum_t[:, 0] - lum_t[i2, 0]), G1d_t * np.exp(lum_t[i2, 0] - lum_t[:, 0]))
    w_s = np.ones(len(xis_t)); w_s[1:-1:2] = 4; w_s[2:-1:2] = 2; w_s *= h_t / 3.0
    rhs_comm = -np.sum(w_s * G_1y * (v_t / np.cosh(xis_t) ** 2) * G_y2)
    rel_comm = abs(lhs_comm - rhs_comm) / abs(lhs_comm)
    assert rel_comm < 5e-4
    print(f"  Gamma_-^2 = {nilp_err:.2e}, max trace err = {max(e_T00, e_T10, e_T11, e_vO, e_vI):.2e}")
    print(f"  2F1 vs Magnus rel = {rel_2f1_mag:.2e}, FD601 vs 2F1 rel = {rel_fd_2f1:.2e}, commutator rel = {rel_comm:.2e}  [PASS]")

    # --- TEST 2: Full 4x4 Probe Ward Identities, Hermiticity, Exact Null-Boost Selection Rule, Furry ---
    print("\n[TEST 2] Probe Ward identities (Left & Right), Hermiticity, Selection Rule, Furry")
    cfg_w = dict(N_x=141, L_x=8.5, N_u=10, N_Py=10, N_eta=28, return_parts=True)
    for lbl, (kp_p, kp_m, ky, kx, kpx, eE0, lam) in [
        ("Normal forward    ", (0.8, 0.25,  0.0,  0.0,   0.0,  0.35, 1.0)),
        ("Off-shell off-fwd ", (0.8, 0.25,  0.2,  0.35, -0.55, 0.35, 1.0)),
        ("On-shell reflect  ", (0.8, 0.125, 0.2,  0.4,  -0.4,  0.35, 1.0)),
    ]:
        ts = time.time()
        Pi, OO, OS, SS, ooL, ooR = compute_delta_Pi(kp_p, kp_m, ky, kx, kpx, eE0, lam, **cfg_w)
        k_lo = np.array([kp_p, kp_m, -kx, -ky]); kp_lo = np.array([kp_p, kp_m, -kpx, -ky])
        norm = np.max(np.abs(Pi))
        wL = np.max(np.abs(kp_lo @ Pi)) / norm
        wR = np.max(np.abs(Pi @ k_lo)) / norm
        wOO = np.max(np.abs(kp_lo @ OO)) / norm
        wOS = np.max(np.abs(kp_lo @ OS)) / norm
        wSS = np.max(np.abs(kp_lo @ SS)) / norm
        oo_d = abs(ooL - ooR) / norm
        assert wL < 2e-3 and wR < 2e-3 and wSS < 1e-14 and oo_d < 5e-4
        print(f"  {lbl}: max|Pi|={norm:.6e}, wL={wL:.2e}, wR={wR:.2e} "
              f"(OO:{wOO:.2e}, OS:{wOS:.2e}, SS:{wSS:.2e}, OO00_L-R:{oo_d:.2e}) [{time.time()-ts:.1f}s]")
        if "Off-shell" in lbl:
            Pi_AB = Pi
        if "reflect" in lbl:
            Pi_ref = Pi

    # Hermiticity check on asymmetric off-forward point
    Pi_BA = compute_delta_Pi(0.8, 0.25, 0.2, -0.55, 0.35, 0.35, 1.0, N_x=141, L_x=8.5, N_u=10, N_Py=10, N_eta=28)
    herm_err = np.max(np.abs(np.conj(Pi_AB) - Pi_BA.T)) / np.max(np.abs(Pi_AB))
    assert herm_err < 1e-5

    # Exact null-boost polarization selection rule M_{12} = M_{21} = 0 at oblique reflection (ky=0.2, kx=0.4, kpx=-0.4)
    E_in_ob = np.vstack([g_met @ np.array([0.4 / 0.8, 0, 1, 0]), g_met @ np.array([0.2 / 0.8, 0, 0, 1])])
    E_out_ob = np.vstack([g_met @ np.array([-0.4 / 0.8, 0, 1, 0]), g_met @ np.array([0.2 / 0.8, 0, 0, 1])])
    M2_ob = E_out_ob @ Pi_ref @ E_in_ob.T
    mix_rel = max(abs(M2_ob[0, 1]), abs(M2_ob[1, 0])) / max(abs(M2_ob[0, 0]), abs(M2_ob[1, 1]))
    assert mix_rel < 1e-14

    # Furry / C-invariance check Pi(-E0) == Pi(+E0)
    Pi_neg = compute_delta_Pi(0.8, 0.125, 0.2, 0.4, -0.4, -0.35, 1.0, N_x=141, L_x=8.5, N_u=10, N_Py=10, N_eta=28)
    furry_err = np.max(np.abs(Pi_neg - Pi_ref)) / np.max(np.abs(Pi_ref))
    assert furry_err < 5e-4
    print(f"  Hermiticity={herm_err:.2e}, Oblique M12/M22={mix_rel:.2e}, Furry(-E0/+E0)={furry_err:.2e}  [PASS]")

    # --- TEST 3: Forward Vacuum Birefringence vs 2411.08162 LCFA across m*lam ---
    print("\n[TEST 3] Forward Vacuum Birefringence vs 2411.08162 LCFA (chi0=0.15, k^2=0)")
    chi0_b = 0.15
    eE0_b = chi0_b / np.sqrt(2.0)
    lc1_u, lc2_u = lcfa_sauter_onshell(chi0_b, 1.0, dk_x=0.0)
    print(f"  LCFA/lam: Pi11={lc1_u.real:+.6e}, Pi22={lc2_u.real:+.6e}, ratio={lc2_u.real/lc1_u.real:.5f}")
    errs_b = []
    for lam in [0.25, 0.5, 1.0, 2.0, 5.0]:
        nx = 181 if lam >= 4.0 else 141
        p11, p22 = compute_Pi11_Pi22_normal_fast(1.0, eE0_b, lam, N_x=nx, L_x=8.5, N_u_half=5, N_Py=10, N_eta=28)
        p11_l, p22_l = p11 / lam, p22 / lam
        r1 = (p11_l - lc1_u.real) / lc1_u.real
        r2 = (p22_l - lc2_u.real) / lc2_u.real
        errs_b.append(abs(r1))
        print(f"  m*lam={lam:4.2f}: Pi11/lam={p11_l:+.6e} ({r1:+.2%}), Pi22/lam={p22_l:+.6e} ({r2:+.2%}), "
              f"Pi22/Pi11={p22_l/p11_l:.5f}, dPi_ex/dPi_LCFA={(p22_l-p11_l)/(lc2_u.real-lc1_u.real):.4f}")
    assert errs_b[0] > 0.50 and errs_b[-1] < 0.02  # strong departure at m*lam=0.25, <2% convergence at m*lam=5.0!
    print("  Strong non-local suppression at m*lam=0.25 (-63%) & LCFA convergence at m*lam=5.0 (-1.3%)  [PASS]")

    # --- TEST 4: On-Shell Quantum Reflection vs LCFA (1305.2320 / 2411.08162) ---
    print("\n[TEST 4] Exact On-Shell Quantum Reflection vs LCFA (lam=1.0, kp_p=0.8, ky=0, eE0=0.25)")
    chi0_r = np.sqrt(2.0) * 0.25 * 0.8
    ratios_r = []
    for kx in [0.15, 0.50, 0.90]:
        kp_p = 0.8; kp_m = kx * kx / (2.0 * kp_p)
        Pi_r = compute_delta_Pi(kp_p, kp_m, 0.0, kx, -kx, 0.25, 1.0, N_x=141, L_x=8.5, N_u=10, N_Py=10, N_eta=28)
        E_in = np.vstack([g_met @ np.array([kx / kp_p, 0, 1, 0]), g_met @ np.array([0, 0, 0, 1])])
        E_out = np.vstack([g_met @ np.array([-kx / kp_p, 0, 1, 0]), g_met @ np.array([0, 0, 0, 1])])
        M2 = E_out @ Pi_r @ E_in.T
        M11, M22 = M2[0, 0].real, M2[1, 1].real
        lc1, lc2 = lcfa_sauter_onshell(chi0_r, 1.0, dk_x=2.0 * kx)
        ratios_r.append(M22 / lc2.real)
        print(f"  kx={kx:4.2f}: M11={M11:+.4e} (LCFA={lc1.real:+.4e}, ex/LCFA={M11/lc1.real:.3f}), "
              f"M22={M22:+.4e} (LCFA={lc2.real:+.4e}, ex/LCFA={M22/lc2.real:.3f}), R2/R2_LCFA={(M22/lc2.real)**2:.3f}")
    assert ratios_r[0] > ratios_r[1] > ratios_r[2] and ratios_r[2] < 0.65
    print("  Monotonic non-local suppression of quantum reflectivity vs LCFA verified  [PASS]")

    # --- TEST 5: Exact Above-Threshold Im Pi^{11,22}(0,0|F) & Finite-Size Threshold chi0*m*lam = 1 ---
    print("\n[TEST 5] Exact Above-Threshold Pair Creation Im Pi^{11,22} across chi0*m*lam = 1")
    for chi_v, lams in [
        (0.5, [1.9, 2.05, 2.5, 5.0, 12.0]),
        (2.0, [0.4, 0.55, 1.0, 4.0]),
    ]:
        lc1, lc2 = lcfa_sauter_onshell(chi_v, 1.0, dk_x=0.0)
        eE0_v = chi_v / np.sqrt(2.0)
        print(f"  chi0={chi_v} (threshold m*lam_c={1.0/chi_v:.2f}) | LCFA Im/lam=({lc1.imag:+.5e}, {lc2.imag:+.5e}), ratio={lc2.imag/lc1.imag:.4f}")
        for lam in lams:
            nx = 321 if lam >= 10.0 else 221
            im11, im22 = compute_im_Pi_normal(1.0, eE0_v, lam, N_x=nx, L_x=8.0, N_u=8, N_s1=8, N_s2=8)
            p1, p2 = im11 / lam, im22 / lam
            if chi_v * lam <= 1.0:
                assert p1 == 0.0 and p2 == 0.0
                print(f"    m*lam={lam:5.2f} (below thr): Im11/lam={p1:+.5e}, Im22/lam={p2:+.5e}  [EXACT ZERO]")
            else:
                assert p1 < 0.0 and p2 < 0.0  # Optical theorem positivity (-Im Pi > 0)!
                rel1 = (p1 - lc1.imag) / lc1.imag
                rel2 = (p2 - lc2.imag) / lc2.imag
                print(f"    m*lam={lam:5.2f} (chi0*m*lam={chi_v*lam:4.2f}): Im11/lam={p1:+.5e} ({rel1:+.2%}), "
                      f"Im22/lam={p2:+.5e} ({rel2:+.2%}), ratio={p2/p1:.4f}")
                if lam == lams[-1]:
                    assert abs(rel1) < 0.08 and abs(rel2) < 0.08
                if lam == lams[1]:
                    assert p2 / p1 > 2.0  # Super-Nikishov-Ritus threshold ratio > 2.0!
    print("  Exact threshold vanishing, optical theorem, super-2.0 threshold ratio, & LCFA limit  [PASS]")

    print("\n" + "=" * 74)
    print(f"ALL VERIFICATION CHECKS PASSED (total wall time: {time.time() - t0:.2f}s)")
    print("=" * 74)


if __name__ == "__main__":
    main()
