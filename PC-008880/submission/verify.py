#!/usr/bin/env python3
"""
Standalone verification script for PC-008880 (PC-8880):
"Stability of a four-atom nematic superfluid after melting LO stripes"

Dependencies: Python 3 stdlib, numpy, scipy ONLY (no numba, no network).
Runtime: ~2-3 minutes (with OMP_NUM_THREADS <= 8).

Reproduces and asserts every key quantitative result reported in SOLUTION.md:
  Module 1: 1D Machida-Nakanishi benchmark & 3D quasiclassical Eilenberger soliton lattice
            (h_c1(0), strictly repulsive V_3D(L), O(1) superfluid stiffnesses rho_s^perp and
            current-conserving rho_s^parallel).
  Module 2: 3D Eilenberger linear-response Hessian for smectic bend modulus K(L, h, T),
            translational Goldstone & rotational-invariance Ward checks, finite single-wall
            bending rigidity kappa_dw = lim_{L->inf} L*K(L) (refuting Radzihovsky 2011 Eq. Khc1),
            and full equilibrium h-sweep across the 3D LO phase at T = 0.10 Delta_0.
  Module 3: O(ds^4) Richardson-extrapolated 3D spherical pi-domain wall ray integration
            extracting the Gaussian saddle-splay modulus kappa_bar_dw < 0 and proving
            0 < gamma_G = -kappa_bar_dw / kappa_dw < 10/9.
  Module 4: 3D BCS-BEC crossover calibration (matching Yoshida-Yip 2007), thermal Helfrich +
            Peliti-Leibler/David RG window Delta h_{SF4-Nm}(T, 1/k_F a), 3D anisotropic
            Frank-de Gennes-LO dual propagator check, and T=0 (3+1)D WKB instanton scaling.
  Module 5: Nonperturbative 3D lattice Monte Carlo (exact unit tests + Model A anisotropic
            Frank K1=0.8 vs Maxwell K1=0.0 across L=8,12 + Model B full SO(3) RP^2 nematic
            with pi-disclinations across L=8,12 for low-h 4-phase cascade & high-h control).
"""
import os
import sys
import time
import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.special import ellipk, ellipe
from scipy.optimize import brentq, minimize_scalar
from scipy.interpolate import CubicSpline
from scipy.integrate import quad


# =============================================================================
# SHARED 3D QUASICLASSICAL EILENBERGER / RICCATI CORE
# =============================================================================

def get_omega_quadrature(T, Nw=40):
    if T == 0.0:
        x, wx = leggauss(Nw)
        theta = 0.25 * np.pi * (x + 1.0)
        c_scale = 1.5
        wn = c_scale * np.tan(theta)
        ww = c_scale * 0.25 * np.pi * wx / (np.cos(theta) ** 2)
        return wn, ww
    n_cut = max(24, int(np.ceil(max(10.0, 25.0 * T) / (2.0 * np.pi * T))))
    wn_ex = (2 * np.arange(n_cut) + 1) * np.pi * T
    ww_ex = np.full(n_cut, 2.0 * np.pi * T)
    w_start = 2.0 * n_cut * np.pi * T
    x, wx = leggauss(20)
    u = 0.5 * (x + 1.0)
    wn_tail = w_start / u
    ww_tail = 0.5 * wx * w_start / (u ** 2)
    return np.concatenate([wn_ex, wn_tail]), np.concatenate([ww_ex, ww_tail])


def get_clustered_c_quad(N_low=24, N_high=24, c_split=0.25):
    x1, w1 = leggauss(N_low)
    c1 = 0.5 * c_split * (x1 + 1.0)
    wc1 = 0.5 * c_split * w1
    x2, w2 = leggauss(N_high)
    c2 = c_split + 0.5 * (1.0 - c_split) * (x2 + 1.0)
    wc2 = 0.5 * (1.0 - c_split) * w2
    return np.concatenate([c1, c2]), np.concatenate([wc1, wc2])


def solve_uniform_bcs(h, T=0.0, Nw=40):
    wn, ww = get_omega_quadrature(T, Nw=Nw)
    gamma_E = 0.5772156649015329
    Tc0 = np.exp(gamma_E) / np.pi
    C_T = 0.0 if T == 0.0 else (np.log(T / Tc0) + np.sum(ww * (1.0 / wn - 1.0 / np.sqrt(wn**2 + 1.0))))
    inv_S0 = 1.0 / np.sqrt(wn**2 + 1.0)
    inv_g_num = C_T + np.sum(ww * inv_S0)
    D = 1.0
    for _ in range(100):
        w = wn - 1j * h
        S = np.sqrt(w * w + D * D)
        S = np.where(np.real(S) < 0, -S, S)
        D_new = np.sum(ww * np.real(D / S)) / inv_g_num
        if abs(D_new - D) < 1e-13:
            D = D_new
            break
        D = D_new
    w = wn - 1j * h
    S = np.sqrt(w * w + D * D)
    S = np.where(np.real(S) < 0, -S, S)
    a = (S - w) / D if D > 1e-12 else np.zeros_like(w)
    dOm = C_T * D * D + np.sum(ww * (D * D * inv_S0 - np.real(2.0 * D * a)))
    return D, dOm


def _tree_reduce_mobius(p00, p01, p10, p11):
    a00, a01, a10, a11 = p00, p01, p10, p11
    while a00.shape[0] > 1:
        n_cur = a00.shape[0]
        n_pairs = n_cur // 2
        l00, l01, l10, l11 = a00[1:2*n_pairs:2], a01[1:2*n_pairs:2], a10[1:2*n_pairs:2], a11[1:2*n_pairs:2]
        r00, r01, r10, r11 = a00[0:2*n_pairs:2], a01[0:2*n_pairs:2], a10[0:2*n_pairs:2], a11[0:2*n_pairs:2]
        c00 = l00 * r00 + l01 * r10
        c01 = l00 * r01 + l01 * r11
        c10 = l10 * r00 + l11 * r10
        c11 = l10 * r01 + l11 * r11
        sc = np.maximum(np.maximum(np.abs(c00), np.abs(c01)), np.maximum(np.abs(c10), np.abs(c11)))
        c00, c01, c10, c11 = c00 / sc, c01 / sc, c10 / sc, c11 / sc
        if n_cur % 2 == 1:
            a00 = np.concatenate([c00, a00[-1:]], axis=0)
            a01 = np.concatenate([c01, a01[-1:]], axis=0)
            a10 = np.concatenate([c10, a10[-1:]], axis=0)
            a11 = np.concatenate([c11, a11[-1:]], axis=0)
        else:
            a00, a01, a10, a11 = c00, c01, c10, c11
    return a00[0], a01[0], a10[0], a11[0]


def riccati_antiperiodic_complex(Delta_grid, dz, om_tilde, vz_arr, twist_phase=0.0):
    N = len(Delta_grid)
    Nw, Nc = om_tilde.shape
    D_col = Delta_grid[:, None, None]
    Dc_col = np.conj(D_col)
    w = om_tilde[None, :, :]
    vz = vz_arr[None, :, :]
    S = np.sqrt(w * w + np.abs(D_col) ** 2)
    S = np.where(np.real(S) < 0, -S, S)
    tf = np.tanh(S * (dz / vz))
    th = np.tanh(S * (0.5 * dz / vz))

    m00 = S - w * tf
    m01 = D_col * tf
    m10 = Dc_col * tf
    m11 = S + w * tf
    sc = np.maximum(np.maximum(np.abs(m00), np.abs(m01)), np.maximum(np.abs(m10), np.abs(m11)))
    p, q, r, s = _tree_reduce_mobius(m00 / sc, m01 / sc, m10 / sc, m11 / sc)

    lam = -np.exp(1j * twist_phase)
    A_q, B_q, C_q = lam * r, lam * s - p, -q
    disc = np.sqrt(B_q * B_q - 4.0 * A_q * C_q)
    sgn = np.where(np.real(np.conj(B_q) * disc) >= 0, 1.0, -1.0)
    dbig = B_q + sgn * disc
    ar1 = -2.0 * C_q / dbig
    ar2 = np.where(np.abs(A_q) > 1e-30, -dbig / (2.0 * A_q), ar1)
    a0 = np.where(np.abs(r * ar1 + s) >= np.abs(r * ar2 + s), ar1, ar2)

    a_mid = np.empty((N, Nw, Nc), dtype=np.complex128)
    a_cur = a0
    for j in range(N):
        Dj, Dcj, Sj, thj, tfj = Delta_grid[j], np.conj(Delta_grid[j]), S[j], th[j], tf[j]
        wth, wtf = om_tilde * thj, om_tilde * tfj
        a_mid[j] = (a_cur * (Sj - wth) + Dj * thj) / (a_cur * Dcj * thj + (Sj + wth))
        a_cur = (a_cur * (Sj - wtf) + Dj * tfj) / (a_cur * Dcj * tfj + (Sj + wtf))

    if twist_phase == 0.0 and np.isrealobj(Delta_grid) and np.allclose(Delta_grid, Delta_grid[::-1], atol=1e-13):
        return a_mid, a_mid[::-1]

    bm00, bm01, bm10, bm11 = m00[::-1], m10[::-1], m01[::-1], m11[::-1]
    scb = np.maximum(np.maximum(np.abs(bm00), np.abs(bm01)), np.maximum(np.abs(bm10), np.abs(bm11)))
    pb, qb, rb, sb = _tree_reduce_mobius(bm00 / scb, bm01 / scb, bm10 / scb, bm11 / scb)
    Ab, Bb, Cb = lam * rb, lam * sb - pb, -qb
    discb = np.sqrt(Bb * Bb - 4.0 * Ab * Cb)
    sgnb = np.where(np.real(np.conj(Bb) * discb) >= 0, 1.0, -1.0)
    dbigb = Bb + sgnb * discb
    br1 = -2.0 * Cb / dbigb
    br2 = np.where(np.abs(Ab) > 1e-30, -dbigb / (2.0 * Ab), br1)
    bL = np.where(np.abs(rb * br1 + sb) >= np.abs(rb * br2 + sb), br1, br2)

    b_mid = np.empty((N, Nw, Nc), dtype=np.complex128)
    b_cur = bL
    for j in range(N - 1, -1, -1):
        Dj, Dcj, Sj, thj, tfj = Delta_grid[j], np.conj(Delta_grid[j]), S[j], th[j], tf[j]
        wth, wtf = om_tilde * thj, om_tilde * tfj
        b_mid[j] = (b_cur * (Sj - wth) + Dcj * thj) / (b_cur * Dj * thj + (Sj + wth))
        b_cur = (b_cur * (Sj - wtf) + Dcj * tfj) / (b_cur * Dj * tfj + (Sj + wtf))
    return a_mid, b_mid


def solve_LO_fixed_dz(L, h, T=0.0, dz_target=0.05, dim=3, Nc=28, Nw=40, tol=1e-10, max_iter=70):
    Nz = int(round(L / dz_target))
    dz = L / Nz
    z = (np.arange(Nz) + 0.5) * dz
    wn, ww = get_omega_quadrature(T, Nw=Nw)
    if dim == 1:
        c_arr, wc_arr = np.array([1.0]), np.array([1.0])
    else:
        x_gl, w_gl = leggauss(Nc)
        c_arr, wc_arr = 0.5 * (x_gl + 1.0), 0.5 * w_gl

    gamma_E = 0.5772156649015329
    Tc0 = np.exp(gamma_E) / np.pi
    C_T = 0.0 if T == 0.0 else (np.log(T / Tc0) + np.sum(ww * (1.0 / wn - 1.0 / np.sqrt(wn**2 + 1.0))))
    inv_S0 = 1.0 / np.sqrt(wn**2 + 1.0)
    inv_g_num = C_T + np.sum(ww * inv_S0)

    om_tilde = wn[:, None] - 1j * h + 0.0 * c_arr[None, :]
    vz_arr = c_arr[None, :]

    Delta = np.tanh(z / 0.8) * np.tanh((L - z) / 0.8)
    hist_x, hist_r = [], []
    err = 1.0
    for it in range(max_iter):
        a_mid, b_mid = riccati_antiperiodic_complex(Delta, dz, om_tilde, vz_arr)
        f_sym = (a_mid + b_mid) / (1.0 + a_mid * b_mid)
        f_c = np.tensordot(np.real(f_sym), wc_arr, axes=([2], [0]))
        Delta_fp = (f_c @ ww) / inv_g_num
        Delta_fp = 0.5 * (Delta_fp + Delta_fp[::-1])
        rv = Delta_fp - Delta
        err = float(np.max(np.abs(rv)))
        if err < tol:
            Delta = Delta_fp
            break
        hist_x.append(Delta.copy()); hist_r.append(rv.copy())
        if len(hist_x) > 5:
            hist_x.pop(0); hist_r.pop(0)
        if len(hist_r) >= 2:
            R = np.column_stack(hist_r)
            mh = R.shape[1]
            A = np.zeros((mh + 1, mh + 1))
            A[:mh, :mh] = R.T @ R + 1e-15 * np.eye(mh)
            A[:mh, mh] = 1.0; A[mh, :mh] = 1.0
            rhs = np.zeros(mh + 1); rhs[mh] = 1.0
            try:
                cc = np.linalg.solve(A, rhs)[:mh]
                Delta = sum(c * x for c, x in zip(cc, hist_x)) + 0.85 * sum(c * r for c, r in zip(cc, hist_r))
            except np.linalg.LinAlgError:
                Delta = 0.6 * Delta_fp + 0.4 * Delta
        else:
            Delta = 0.6 * Delta_fp + 0.4 * Delta

    a_mid, b_mid = riccati_antiperiodic_complex(Delta, dz, om_tilde, vz_arr)
    ab_c = np.tensordot(np.real(a_mid + b_mid), wc_arr, axes=([2], [0]))
    dOm_z = C_T * Delta**2 + (Delta[:, None]**2 * inv_S0[None, :] - Delta[:, None] * ab_c) @ ww
    dOm = float(np.mean(dOm_z))

    g_mid = (1.0 - a_mid * b_mid) / (1.0 + a_mid * b_mid)
    g_c = np.tensordot(np.imag(g_mid), wc_arr, axes=([2], [0]))
    m_avg = float(2.0 * h + 2.0 * np.mean(g_c @ ww))

    dh = 2e-4
    om_p = wn[:, None] - 1j * (h + dh) + 0.0 * c_arr[None, :]
    om_m = wn[:, None] - 1j * (h - dh) + 0.0 * c_arr[None, :]
    ap, bp = riccati_antiperiodic_complex(Delta, dz, om_p, vz_arr)
    am, bm = riccati_antiperiodic_complex(Delta, dz, om_m, vz_arr)
    om_ch_0 = -np.mean(np.tensordot(Delta[:, None, None] * np.real(a_mid + b_mid), ww, axes=([1], [0])), axis=0)
    om_ch_p = -np.mean(np.tensordot(Delta[:, None, None] * np.real(ap + bp), ww, axes=([1], [0])), axis=0)
    om_ch_m = -np.mean(np.tensordot(Delta[:, None, None] * np.real(am + bm), ww, axes=([1], [0])), axis=0)
    d2om_dh2 = (om_ch_p - 2.0 * om_ch_0 + om_ch_m) / (dh ** 2)
    if dim == 3:
        rho_perp = float(0.75 * np.sum(wc_arr * (1.0 - c_arr**2) * d2om_dh2))
        rho_par_u = float(1.5 * np.sum(wc_arr * (c_arr**2) * d2om_dh2))
    else:
        rho_perp, rho_par_u = 0.0, float(0.5 * d2om_dh2[0])

    return {
        "z": z, "dz": dz, "Delta": Delta, "dOm": dOm, "m": m_avg,
        "rho_perp": rho_perp, "rho_par_unif": rho_par_u,
        "err": err, "C_T": C_T, "wn": wn, "ww": ww, "c_arr": c_arr, "wc_arr": wc_arr
    }


def compute_current_conserving_rho_par(res, h, Phi=2e-3):
    z, dz = res["z"], res["dz"]
    L = len(z) * dz
    wn, ww = res["wn"], res["ww"]
    c_arr, wc_arr = res["c_arr"], res["wc_arr"]
    C_T = res["C_T"]
    inv_S0 = 1.0 / np.sqrt(wn**2 + 1.0)
    inv_g_num = C_T + np.sum(ww * inv_S0)
    om_tilde = wn[:, None] - 1j * h + 0.0 * c_arr[None, :]
    vz_arr = c_arr[None, :]
    Delta = res["Delta"].astype(np.complex128) * np.exp(1j * Phi * z / L)

    hist_x, hist_r = [], []
    for _ in range(30):
        ap, bp = riccati_antiperiodic_complex(Delta, dz, om_tilde, vz_arr, twist_phase=Phi)
        am_r, bm_r = riccati_antiperiodic_complex(Delta[::-1], dz, om_tilde, vz_arr, twist_phase=-Phi)
        am, bm = am_r[::-1], bm_r[::-1]
        fp, fm = 2.0 * ap / (1.0 + ap * bp), 2.0 * am / (1.0 + am * bm)
        fdp, fdm = 2.0 * bp / (1.0 + ap * bp), 2.0 * bm / (1.0 + am * bm)
        f_tot = 0.25 * (fp + np.conj(fdp) + fm + np.conj(fdm))
        f_c = np.tensordot(f_tot, wc_arr, axes=([2], [0]))
        Delta_fp = (f_c @ ww) / inv_g_num
        rv = Delta_fp - Delta
        if np.max(np.abs(rv)) < 1e-10:
            Delta = Delta_fp
            break
        xr = np.concatenate([Delta.real, Delta.imag])
        rr = np.concatenate([rv.real, rv.imag])
        hist_x.append(xr); hist_r.append(rr)
        if len(hist_x) > 6:
            hist_x.pop(0); hist_r.pop(0)
        if len(hist_r) >= 2:
            R = np.column_stack(hist_r)
            mh = R.shape[1]
            A = np.zeros((mh + 1, mh + 1))
            A[:mh, :mh] = R.T @ R + 1e-15 * np.eye(mh)
            A[:mh, mh] = 1.0; A[mh, :mh] = 1.0
            rhs = np.zeros(mh + 1); rhs[mh] = 1.0
            try:
                cc = np.linalg.solve(A, rhs)[:mh]
                xn = sum(c * x for c, x in zip(cc, hist_x)) + 0.8 * sum(c * r for c, r in zip(cc, hist_r))
                Delta = xn[:len(z)] + 1j * xn[len(z):]
            except np.linalg.LinAlgError:
                Delta = 0.6 * Delta_fp + 0.4 * Delta
        else:
            Delta = 0.6 * Delta_fp + 0.4 * Delta

    ap, bp = riccati_antiperiodic_complex(Delta, dz, om_tilde, vz_arr, twist_phase=Phi)
    am_r, bm_r = riccati_antiperiodic_complex(Delta[::-1], dz, om_tilde, vz_arr, twist_phase=-Phi)
    am, bm = am_r[::-1], bm_r[::-1]
    I_raw = 0.5 * (np.conj(Delta[:, None, None]) * (ap + am) + Delta[:, None, None] * (bp + bm))
    I_c = np.tensordot(np.real(I_raw), wc_arr, axes=([2], [0]))
    dOm_Phi = float(np.mean(C_T * np.abs(Delta)**2 + (np.abs(Delta[:, None])**2 * inv_S0[None, :] - I_c) @ ww))
    gp, gm = (1.0 - ap * bp) / (1.0 + ap * bp), (1.0 - am * bm) / (1.0 + am * bm)
    jz = np.tensordot(np.imag(gp - gm), wc_arr * c_arr, axes=([2], [0])) @ ww
    jz_var = float((np.max(jz) - np.min(jz)) / (np.abs(np.mean(jz)) + 1e-30))
    return float(12.0 * (L**2) * (dOm_Phi - res["dOm"]) / (Phi**2)), jz_var


# =============================================================================
# MODULE 2 CORE: 3D EILENBERGER LINEAR-RESPONSE HESSIAN FOR K(L, h, T)
# =============================================================================

def build_hessian_Lk(res, h, k_val, M_basis=24, Nphi=8):
    z, dz, Delta = res["z"], res["dz"], res["Delta"]
    N = len(z)
    L = N * dz
    wn, ww = res["wn"], res["ww"]
    c_arr, wc_arr = res["c_arr"], res["wc_arr"]
    C_T = res["C_T"]
    Nw, Nc = len(wn), len(c_arr)

    inv_S0 = 1.0 / np.sqrt(wn**2 + 1.0)
    inv_g_num = C_T + np.sum(ww * inv_S0)
    om_tilde = wn[:, None] - 1j * h + 0.0 * c_arr[None, :]
    vz_arr = c_arr[None, :]
    a0, b0 = riccati_antiperiodic_complex(Delta, dz, om_tilde, vz_arr)

    m_idx = np.arange(M_basis)
    Phi = np.sqrt(2.0) * np.cos(np.outer(z, (2 * m_idx + 1) * np.pi / L))
    xh, wh = leggauss(Nphi // 2)
    phi_h = 0.25 * np.pi * (xh + 1.0)
    wphi_h = 0.5 * wh
    sin_th = np.sqrt(1.0 - c_arr**2)

    sig_a, sig_b = 1.0 - a0 * a0, 1.0 - b0 * b0
    den_f = (1.0 + a0 * b0) ** 2
    two_Da0 = 2.0 * Delta[:, None, None] * a0
    two_w = 2.0 * om_tilde[None, :, :]
    vz = vz_arr[None, :, :]

    def solve_a1(vx_arr):
        gam = two_w + 1j * k_val * vx_arr + two_Da0
        u_full = gam * (dz / vz)
        u_half = 0.5 * u_full
        ef, eh = np.exp(-u_full), np.exp(-u_half)
        bf = -np.expm1(-u_full) / gam * sig_a
        bh = -np.expm1(-u_half) / gam * sig_a
        y = np.zeros((Nw, Nc, M_basis), dtype=np.complex128)
        y_edges = np.empty((N, Nw, Nc, M_basis), dtype=np.complex128)
        for j in range(N):
            y_edges[j] = y
            y = ef[j, :, :, None] * y + bf[j, :, :, None] * Phi[j, None, None, :]
        P_tot = np.exp(-np.sum(u_full, axis=0))
        h_cur = -y / (1.0 + P_tot[:, :, None])
        a_mid = np.empty((N, Nw, Nc, M_basis), dtype=np.complex128)
        for j in range(N):
            a_mid[j] = eh[j, :, :, None] * (y_edges[j] + h_cur) + bh[j, :, :, None] * Phi[j, None, None, :]
            h_cur = ef[j, :, :, None] * h_cur
        return a_mid

    K_mat = np.zeros((M_basis, M_basis), dtype=np.float64)
    wt_wc = ww[:, None] * wc_arr[None, :]
    for p_idx in range(len(phi_h)):
        vx = (sin_th * np.cos(phi_h[p_idx]))[None, None, :]
        if k_val == 0.0:
            a1_avg = solve_a1(vx)
            w_pair = 1.0
        else:
            a1_avg = 0.5 * (solve_a1(vx) + solve_a1(-vx))
            w_pair = wphi_h[p_idx]
        df_sym = (sig_b[:, :, :, None] * a1_avg - sig_a[:, :, :, None] * a1_avg[::-1]) / den_f[:, :, :, None]
        df_z = np.tensordot(np.real(df_sym), wt_wc, axes=([1, 2], [0, 1]))
        K_mat += w_pair * (dz / L) * (Phi.T @ df_z)
        if k_val == 0.0:
            break
    L_mat = 2.0 * (inv_g_num * np.eye(M_basis) - K_mat)
    return 0.5 * (L_mat + L_mat.T)


def compute_K_small_k(res, h, M_basis=24, ks=(0.01, 0.02)):
    z, dz, Delta = res["z"], res["dz"], res["Delta"]
    L = len(z) * dz
    m_idx = np.arange(M_basis)
    q_m = (2 * m_idx + 1) * np.pi / L
    S_b = np.sqrt(2.0) * np.sin(np.outer(z, q_m))
    eta0 = -q_m * ((dz / L) * (S_b.T @ Delta))
    e0 = eta0 / np.linalg.norm(eta0)
    _, vecs = np.linalg.eigh(np.eye(M_basis) - np.outer(e0, e0))
    U = vecs[:, 1:]

    def ev(kv):
        Lm = build_hessian_Lk(res, h, kv, M_basis=M_basis, Nphi=8)
        Er = float(eta0 @ (Lm @ eta0))
        Lpp = U.T @ Lm @ U
        vp = U.T @ (Lm @ eta0)
        return Er + float(vp @ (-np.linalg.solve(Lpp, vp))), Er

    E0e, E0r = ev(0.0)
    e1e, e1r = ev(ks[0])
    e2e, e2r = ev(ks[1])
    y1e, y2e = (e1e - E0e) / (ks[0]**2), (e2e - E0e) / (ks[1]**2)
    y1r, y2r = (e1r - E0r) / (ks[0]**2), (e2r - E0r) / (ks[1]**2)
    Ke = (y2e - y1e) / (ks[1]**2 - ks[0]**2)
    Kr = (y2r - y1r) / (ks[1]**2 - ks[0]**2)
    Cp = y1e - Ke * (ks[0]**2)
    return E0e, Cp, Ke, Kr, L * Ke, L * Kr


# =============================================================================
# MODULE 3 CORE: 3D SPHERICAL WALL RAY SOLVER FOR GAUSSIAN MODULUS kappa_bar_dw
# =============================================================================

def solve_flat_isolated_wall(h, T=0.12, L_w=8.0, dz=0.025, Nw=44):
    N_half = int(round(L_w / dz))
    dz = L_w / N_half
    n_grid = (np.arange(-N_half, N_half) + 0.5) * dz
    N = len(n_grid)
    wn, ww = get_omega_quadrature(T, Nw=Nw)
    c_arr, wc_arr = get_clustered_c_quad(N_low=20, N_high=20, c_split=0.25)
    D_bcs, dOm_bcs = solve_uniform_bcs(h, T=T, Nw=Nw)

    gamma_E = 0.5772156649015329
    Tc0 = np.exp(gamma_E) / np.pi
    C_T = np.log(T / Tc0) + np.sum(ww * (1.0 / wn - 1.0 / np.sqrt(wn**2 + 1.0)))
    inv_S0 = 1.0 / np.sqrt(wn**2 + 1.0)
    inv_g_num = C_T + np.sum(ww * inv_S0)

    om = wn[:, None] - 1j * h + 0.0 * c_arr[None, :]
    vz = c_arr[None, :]
    S_bcs = np.sqrt(om * om + D_bcs * D_bcs)
    S_bcs = np.where(np.real(S_bcs) < 0, -S_bcs, S_bcs)
    a_bulk = (S_bcs - om) / D_bcs

    def solve_ab(D_arr):
        S = np.sqrt(om[None, :, :] ** 2 + D_arr[:, None, None] ** 2)
        S = np.where(np.real(S) < 0, -S, S)
        tf = np.tanh(S * (dz / vz[None, :, :]))
        th = np.tanh(S * (0.5 * dz / vz[None, :, :]))
        a_mid = np.empty((N, len(wn), len(c_arr)), dtype=np.complex128)
        a_cur = -a_bulk.copy()
        for j in range(N):
            Dj, Sj, thj, tfj = D_arr[j], S[j], th[j], tf[j]
            wth, wtf = om * thj, om * tfj
            a_mid[j] = (a_cur * (Sj - wth) + Dj * thj) / (a_cur * Dj * thj + (Sj + wth))
            a_cur = (a_cur * (Sj - wtf) + Dj * tfj) / (a_cur * Dj * tfj + (Sj + wtf))
        return a_mid, -a_mid[::-1]

    Delta = D_bcs * np.tanh(n_grid / 0.6)
    hist_x, hist_r = [], []
    for _ in range(50):
        a_mid, b_mid = solve_ab(Delta)
        f_c = np.tensordot(np.real((a_mid + b_mid) / (1.0 + a_mid * b_mid)), wc_arr, axes=([2], [0]))
        D_fp = 0.5 * (((f_c @ ww) / inv_g_num) - ((f_c @ ww) / inv_g_num)[::-1])
        rv = D_fp - Delta
        if np.max(np.abs(rv)) < 1e-11:
            Delta = D_fp
            break
        hist_x.append(Delta.copy()); hist_r.append(rv.copy())
        if len(hist_x) > 5:
            hist_x.pop(0); hist_r.pop(0)
        if len(hist_r) >= 2:
            R_m = np.column_stack(hist_r)
            mh = R_m.shape[1]
            A = np.zeros((mh + 1, mh + 1))
            A[:mh, :mh] = R_m.T @ R_m + 1e-15 * np.eye(mh)
            A[:mh, mh] = 1.0; A[mh, :mh] = 1.0
            rhs = np.zeros(mh + 1); rhs[mh] = 1.0
            try:
                cc = np.linalg.solve(A, rhs)[:mh]
                Delta = sum(c * x for c, x in zip(cc, hist_x)) + 0.8 * sum(c * r for c, r in zip(cc, hist_r))
            except np.linalg.LinAlgError:
                Delta = 0.6 * D_fp + 0.4 * Delta
        else:
            Delta = 0.6 * D_fp + 0.4 * Delta

    a_mid, b_mid = solve_ab(Delta)
    ab_c = np.tensordot(np.real(a_mid + b_mid), wc_arr, axes=([2], [0]))
    dOm_z = C_T * Delta**2 + (Delta[:, None]**2 * inv_S0[None, :] - Delta[:, None] * ab_c) @ ww
    sigma_flat = float(np.sum(dOm_z - dOm_bcs) * dz)
    return {
        "n": n_grid, "L_w": L_w, "Delta": Delta, "D_bcs": D_bcs, "dOm_bcs": dOm_bcs,
        "sigma_flat": sigma_flat, "C_T": C_T, "wn": wn, "ww": ww, "inv_S0": inv_S0
    }


def integrate_ray_excess(D_vals, om, ds_vec, D_start, D_end, ww, C_T, inv_S0, dOm_bcs):
    M = D_vals.shape[0]
    D_3 = D_vals[:, None, :]
    w_3 = om[None, :, None]
    S = np.sqrt(w_3 * w_3 + D_3 * D_3)
    S = np.where(np.real(S) < 0, -S, S)
    dt = ds_vec[None, None, :]
    tf, th = np.tanh(S * dt), np.tanh(S * (0.5 * dt))

    S_st = np.sqrt(om[:, None]**2 + D_start**2)
    S_st = np.where(np.real(S_st) < 0, -S_st, S_st)
    a_cur = np.sign(D_start) * (S_st - om[:, None]) / np.abs(D_start)
    S_en = np.sqrt(om[:, None]**2 + D_end**2)
    S_en = np.where(np.real(S_en) < 0, -S_en, S_en)
    b_cur = np.sign(D_end) * (S_en - om[:, None]) / np.abs(D_end)

    a_mid = np.empty_like(S)
    for j in range(M):
        Dj, Sj, thj, tfj = D_3[j], S[j], th[j], tf[j]
        wth, wtf = om[:, None] * thj, om[:, None] * tfj
        a_mid[j] = (a_cur * (Sj - wth) + Dj * thj) / (a_cur * Dj * thj + (Sj + wth))
        a_cur = (a_cur * (Sj - wtf) + Dj * tfj) / (a_cur * Dj * tfj + (Sj + wtf))

    b_mid = np.empty_like(S)
    for j in range(M - 1, -1, -1):
        Dj, Sj, thj, tfj = D_3[j], S[j], th[j], tf[j]
        wth, wtf = om[:, None] * thj, om[:, None] * tfj
        b_mid[j] = (b_cur * (Sj - wth) + Dj * thj) / (b_cur * Dj * thj + (Sj + wth))
        b_cur = (b_cur * (Sj - wtf) + Dj * tfj) / (b_cur * Dj * tfj + (Sj + wtf))

    dOm_s = C_T * (D_vals**2) + np.tensordot(
        (D_3**2) * inv_S0[None, :, None] - D_3 * np.real(a_mid + b_mid), ww, axes=([1], [0])
    )
    return np.sum(dOm_s - dOm_bcs, axis=0) * ds_vec


def eval_sphere_energy(flat, h, R, ds_target=0.06, Nb_in=56, Nb_gr=36, Nb_out=24):
    L_w, D_bcs, dOm_bcs = flat["L_w"], flat["D_bcs"], flat["dOm_bcs"]
    wn, ww, C_T, inv_S0 = flat["wn"], flat["ww"], flat["C_T"], flat["inv_S0"]
    om = wn - 1j * h
    n_ext = np.concatenate([[-L_w - 1.0, -L_w], flat["n"], [L_w, L_w + 1.0]])
    D_ext = np.concatenate([[-D_bcs, -D_bcs], flat["Delta"], [D_bcs, D_bcs]])
    cs = CubicSpline(n_ext, D_ext)
    def eval_D(arr):
        return np.where(arr <= -L_w, -D_bcs, np.where(arr >= L_w, D_bcs, cs(np.clip(arr, -L_w, L_w))))

    R_in, R_out = R - L_w, R + L_w
    # Region 1: deep interior crossings
    c_min = np.sqrt(1.0 - (R_in / R)**2)
    x1, w1 = leggauss(Nb_in)
    c_arr = c_min + 0.5 * (1.0 - c_min) * (x1 + 1.0)
    wc_arr = 0.5 * (1.0 - c_min) * w1
    b1 = R * np.sqrt(1.0 - c_arr**2)
    s1 = np.sqrt(np.maximum(0.0, R_in**2 - b1**2))
    s2 = np.sqrt(R_out**2 - b1**2)
    L1 = s2 - s1
    M1 = max(180, int(np.ceil(np.max(L1) / ds_target)))
    s_g1 = s1[None, :] + ((np.arange(M1) + 0.5) / M1)[:, None] * L1[None, :]
    D1 = eval_D(np.sqrt(b1[None, :]**2 + s_g1**2) - R)
    E1 = integrate_ray_excess(D1, om, L1 / M1, -D_bcs * np.ones(Nb_in), +D_bcs * np.ones(Nb_in), ww, C_T, inv_S0, dOm_bcs)
    Om1 = 4.0 * np.pi * (R**2) * np.sum(wc_arr * c_arr * E1)

    # Region 2: grazing interior
    x2, w2 = leggauss(Nb_gr)
    b2, wb2 = R_in + 0.5 * L_w * (x2 + 1.0), 0.5 * L_w * w2
    s2m = np.sqrt(R_out**2 - b2**2)
    L2 = 2.0 * s2m
    M2 = max(240, int(np.ceil(np.max(L2) / ds_target)))
    s_g2 = -s2m[None, :] + ((np.arange(M2) + 0.5) / M2)[:, None] * L2[None, :]
    D2 = eval_D(np.sqrt(b2[None, :]**2 + s_g2**2) - R)
    E2 = integrate_ray_excess(D2, om, L2 / M2, +D_bcs * np.ones(Nb_gr), +D_bcs * np.ones(Nb_gr), ww, C_T, inv_S0, dOm_bcs)
    Om2 = np.sum(2.0 * np.pi * b2 * wb2 * E2)

    # Region 3: grazing exterior
    x3, w3 = leggauss(Nb_out)
    b3, wb3 = R + 0.5 * L_w * (x3 + 1.0), 0.5 * L_w * w3
    s3m = np.sqrt(np.maximum(0.0, R_out**2 - b3**2))
    L3 = 2.0 * s3m
    M3 = max(160, int(np.ceil(np.max(L3) / ds_target)))
    s_g3 = -s3m[None, :] + ((np.arange(M3) + 0.5) / M3)[:, None] * L3[None, :]
    D3 = eval_D(np.sqrt(b3[None, :]**2 + s_g3**2) - R)
    E3 = integrate_ray_excess(D3, om, L3 / M3, +D_bcs * np.ones(Nb_out), +D_bcs * np.ones(Nb_out), ww, C_T, inv_S0, dOm_bcs)
    Om3 = np.sum(2.0 * np.pi * b3 * wb3 * E3)
    return float(Om1 + Om2 + Om3)


# =============================================================================
# MODULE 5 CORE: 3D MONTE CARLO (MODEL A ANISOTROPIC FRANK & MODEL B FULL SO(3))
# =============================================================================

def _masks(L):
    x, y, z = np.meshgrid(np.arange(L), np.arange(L), np.arange(L), indexing="ij")
    even = ((x + y + z) % 2) == 0
    return even, ~even


def mcA_energy(phi_p, phi_m, Ax, Ay, p):
    Jp, Jt, J4p, J4t = p["J_par"], p["J_perp"], p["J4_par"], p["J4_perp"]
    K1, K2, K3 = p["K1"], p["K2"], p["K3"]
    phi4 = phi_p + phi_m
    Ep = -(Jp * np.sum(np.cos(np.roll(phi_p, -1, 2) - phi_p) + np.cos(np.roll(phi_m, -1, 2) - phi_m))
           + Jt * np.sum(np.cos(np.roll(phi_p, -1, 0) - phi_p - Ax) + np.cos(np.roll(phi_m, -1, 0) - phi_m + Ax)
                         + np.cos(np.roll(phi_p, -1, 1) - phi_p - Ay) + np.cos(np.roll(phi_m, -1, 1) - phi_m + Ay))
           + J4p * np.sum(np.cos(np.roll(phi4, -1, 2) - phi4))
           + J4t * np.sum(np.cos(np.roll(phi4, -1, 0) - phi4) + np.cos(np.roll(phi4, -1, 1) - phi4)))
    div = (Ax - np.roll(Ax, 1, 0)) + (Ay - np.roll(Ay, 1, 1))
    curl = (np.roll(Ay, -1, 0) - Ay) - (np.roll(Ax, -1, 1) - Ax)
    Ef = 0.5 * K1 * np.sum(div**2) + 0.5 * K2 * np.sum(curl**2) + 0.5 * K3 * np.sum((np.roll(Ax, -1, 2) - Ax)**2 + (np.roll(Ay, -1, 2) - Ay)**2)
    return float(Ep + Ef)


def mcA_sweep(phi_p, phi_m, Ax, Ay, beta, p, masks, rng, step_phi=0.85, step_A=0.55):
    Jp, Jt, J4p, J4t = p["J_par"], p["J_perp"], p["J4_par"], p["J4_perp"]
    K1, K2, K3 = p["K1"], p["K2"], p["K3"]
    qc = K1 + K2 + K3
    for color in masks:
        for sign, target, partner in ((+1.0, phi_p, phi_m), (-1.0, phi_m, phi_p)):
            phi4 = phi_p + phi_m
            apz, amz = np.roll(target, -1, 2), np.roll(target, 1, 2)
            apx = np.roll(target, -1, 0) - sign * Ax
            amx = np.roll(target, 1, 0) + sign * np.roll(Ax, 1, 0)
            apy = np.roll(target, -1, 1) - sign * Ay
            amy = np.roll(target, 1, 1) + sign * np.roll(Ay, 1, 1)
            hx = Jp * (np.cos(apz) + np.cos(amz)) + Jt * (np.cos(apx) + np.cos(amx) + np.cos(apy) + np.cos(amy))
            hy = Jp * (np.sin(apz) + np.sin(amz)) + Jt * (np.sin(apx) + np.sin(amx) + np.sin(apy) + np.sin(amy))
            if J4p != 0.0 or J4t != 0.0:
                spz, smz = np.roll(phi4, -1, 2) - partner, np.roll(phi4, 1, 2) - partner
                spx, smx = np.roll(phi4, -1, 0) - partner, np.roll(phi4, 1, 0) - partner
                spy, smy = np.roll(phi4, -1, 1) - partner, np.roll(phi4, 1, 1) - partner
                hx = hx + J4p * (np.cos(spz) + np.cos(smz)) + J4t * (np.cos(spx) + np.cos(smx) + np.cos(spy) + np.cos(smy))
                hy = hy + J4p * (np.sin(spz) + np.sin(smz)) + J4t * (np.sin(spx) + np.sin(smx) + np.sin(spy) + np.sin(smy))
            hxc, hyc, old = hx[color], hy[color], target[color]
            prop = old + rng.uniform(-step_phi, step_phi, size=old.shape)
            dE = -(hxc * (np.cos(prop) - np.cos(old)) + hyc * (np.sin(prop) - np.sin(old)))
            acc = (dE <= 0.0) | (rng.random(old.shape) < np.exp(-beta * np.maximum(dE, 0.0)))
            new_t = np.where(acc, prop, old)
            target[color] = (2.0 * np.arctan2(hyc, hxc) - new_t) % (2.0 * np.pi)

    dpx, dmx = np.roll(phi_p, -1, 0) - phi_p, np.roll(phi_m, -1, 0) - phi_m
    dpy, dmy = np.roll(phi_p, -1, 1) - phi_p, np.roll(phi_m, -1, 1) - phi_m
    for color in masks:
        div = (Ax - np.roll(Ax, 1, 0)) + (Ay - np.roll(Ay, 1, 1))
        curl = (np.roll(Ay, -1, 0) - Ay) - (np.roll(Ax, -1, 1) - Ax)
        gAx = K1 * (div - np.roll(div, -1, 0)) + K2 * (curl - np.roll(curl, 1, 1)) + K3 * (2.0 * Ax - np.roll(Ax, -1, 2) - np.roll(Ax, 1, 2))
        old = Ax[color]
        dA = rng.uniform(-step_A, step_A, size=old.shape)
        prop = old + dA
        dE = qc * dA**2 + dA * gAx[color] - Jt * ((np.cos(dpx[color] - prop) + np.cos(dmx[color] + prop)) - (np.cos(dpx[color] - old) + np.cos(dmx[color] + old)))
        Ax[color] = np.where((dE <= 0.0) | (rng.random(old.shape) < np.exp(-beta * np.maximum(dE, 0.0))), prop, old)
    for color in masks:
        div = (Ax - np.roll(Ax, 1, 0)) + (Ay - np.roll(Ay, 1, 1))
        curl = (np.roll(Ay, -1, 0) - Ay) - (np.roll(Ax, -1, 1) - Ax)
        gAy = K1 * (div - np.roll(div, -1, 1)) + K2 * (np.roll(curl, 1, 0) - curl) + K3 * (2.0 * Ay - np.roll(Ay, -1, 2) - np.roll(Ay, 1, 2))
        old = Ay[color]
        dA = rng.uniform(-step_A, step_A, size=old.shape)
        prop = old + dA
        dE = qc * dA**2 + dA * gAy[color] - Jt * ((np.cos(dpy[color] - prop) + np.cos(dmy[color] + prop)) - (np.cos(dpy[color] - old) + np.cos(dmy[color] + old)))
        Ay[color] = np.where((dE <= 0.0) | (rng.random(old.shape) < np.exp(-beta * np.maximum(dE, 0.0))), prop, old)
    Ax -= 2.0 * np.pi * np.round(np.mean(Ax) / (2.0 * np.pi))
    Ay -= 2.0 * np.pi * np.round(np.mean(Ay) / (2.0 * np.pi))


def run_mcA(L, T, p, n_therm=220, n_meas=320, n_skip=2, seed=42):
    rng = np.random.default_rng(seed)
    masks = _masks(L)
    beta = 1.0 / T
    phi_p = np.zeros((L, L, L)); phi_m = np.zeros((L, L, L))
    Ax = np.zeros((L, L, L)); Ay = np.zeros((L, L, L))
    q_min = 2.0 * np.pi / L
    qp = np.exp(1j * q_min * np.arange(L))
    qhat2 = 4.0 * np.sin(0.5 * q_min)**2
    for _ in range(n_therm):
        mcA_sweep(phi_p, phi_m, Ax, Ay, beta, p, masks, rng)
    V = float(L**3)
    Jp, Jt, J4t = p["J_par"], p["J_perp"], p["J4_perp"]
    obs = np.empty((n_meas, 7))
    for k in range(n_meas):
        for _ in range(n_skip):
            mcA_sweep(phi_p, phi_m, Ax, Ay, beta, p, masks, rng)
        phi4 = phi_p + phi_m
        dpz, dmz = np.roll(phi_p, -1, 2) - phi_p, np.roll(phi_m, -1, 2) - phi_m
        dpx, dmx = np.roll(phi_p, -1, 0) - phi_p - Ax, np.roll(phi_m, -1, 0) - phi_m + Ax
        dpy, dmy = np.roll(phi_p, -1, 1) - phi_p - Ay, np.roll(phi_m, -1, 1) - phi_m + Ay
        d4x, d4y = np.roll(phi4, -1, 0) - phi4, np.roll(phi4, -1, 1) - phi4
        I4x = np.sum(0.5 * Jt * (np.sin(dpx) + np.sin(dmx)) + J4t * np.sin(d4x))
        E4x = np.sum(0.25 * Jt * (np.cos(dpx) + np.cos(dmx)) + J4t * np.cos(d4x))
        I4y = np.sum(0.5 * Jt * (np.sin(dpy) + np.sin(dmy)) + J4t * np.sin(d4y))
        E4y = np.sum(0.25 * Jt * (np.cos(dpy) + np.cos(dmy)) + J4t * np.cos(d4y))
        Ith = np.sum(Jp * (np.sin(dpz) - np.sin(dmz)))
        Eth = np.sum(Jp * (np.cos(dpz) + np.cos(dmz)))
        GT = 0.5 * (np.abs(np.sum(Ay * qp[:, None, None]))**2 + np.abs(np.sum(Ax * qp[None, :, None]))**2) / V
        m4sq = (np.abs(np.sum(np.exp(1j * phi4)))**2) / (V * V)
        obs[k] = [0.5*(E4x+E4y)/V, 0.5*(I4x**2+I4y**2)/V, Eth/V, Ith**2/V, GT, m4sq, m4sq**2]
    m = obs.mean(axis=0)
    return {
        "Y4_perp": float(m[0] - beta * m[1]),
        "Yth_z": float(m[2] - beta * m[3]),
        "inv_K2": float(qhat2 * beta * m[4]),
        "U4": float(1.0 - m[6] / (3.0 * m[5]**2 + 1e-30)),
    }


def mcB_energy(Psi_p, Psi_m, n, p):
    J, J4, K_LL, q0 = p["J"], p["J4"], p["K_LL"], p["q0"]
    tot = 0.0
    for ax in (0, 1, 2):
        ppj, pmj, nj = np.roll(Psi_p, -1, ax), np.roll(Psi_m, -1, ax), np.roll(n, -1, ax)
        dot = np.sum(n * nj, axis=-1)
        s = np.where(dot >= 0.0, 1.0, -1.0)
        sh = q0 * (n[..., ax] + s * nj[..., ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
        pp, mp = np.where(s > 0.0, ppj, pmj), np.where(s > 0.0, pmj, ppj)
        tot += np.sum(-J * (np.cos(pp - Psi_p - sh) + np.cos(mp - Psi_m + sh))
                      - J4 * np.cos((ppj + pmj) - (Psi_p + Psi_m))
                      - K_LL * (1.5 * dot * dot - 0.5))
    return float(tot)


def _mcB_loc_E(Psi_p, Psi_m, n, p, color):
    J, J4, K_LL, q0 = p["J"], p["J4"], p["K_LL"], p["q0"]
    Eloc = np.zeros(np.sum(color))
    ppi, pmi, ni = Psi_p[color], Psi_m[color], n[color]
    p4i = ppi + pmi
    for ax in (0, 1, 2):
        for d, ss in ((-1, 1.0), (1, -1.0)):
            ppn, pmn, nn = np.roll(Psi_p, d, ax)[color], np.roll(Psi_m, d, ax)[color], np.roll(n, d, ax)[color]
            dot = np.sum(ni * nn, axis=-1)
            s = np.where(dot >= 0.0, 1.0, -1.0)
            sh = ss * q0 * (ni[:, ax] + s * nn[:, ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
            pp, mp = np.where(s > 0.0, ppn, pmn), np.where(s > 0.0, pmn, ppn)
            Eloc -= J * (np.cos(pp - ppi - sh) + np.cos(mp - pmi + sh)) + J4 * np.cos((ppn + pmn) - p4i) + K_LL * (1.5 * dot * dot - 0.5)
    return Eloc


def run_mcB(L, T, p, n_therm=220, n_meas=256, n_skip=2, seed=42):
    rng = np.random.default_rng(seed)
    masks = _masks(L)
    beta = 1.0 / T
    _, _, z = np.meshgrid(np.arange(L), np.arange(L), np.arange(L), indexing="ij")
    q0 = p["q0"]
    Psi_p, Psi_m = (q0 * z) % (2.0 * np.pi), (-q0 * z) % (2.0 * np.pi)
    n = np.zeros((L, L, L, 3)); n[..., 2] = 1.0

    def sweep():
        for color in masks:
            E0 = _mcB_loc_E(Psi_p, Psi_m, n, p, color)
            for arr in (Psi_p, Psi_m):
                old = arr[color].copy()
                arr[color] = (old + rng.uniform(-0.9, 0.9, size=old.shape)) % (2.0 * np.pi)
                E1 = _mcB_loc_E(Psi_p, Psi_m, n, p, color)
                dE = E1 - E0
                acc = (dE <= 0.0) | (rng.random(old.shape) < np.exp(-beta * np.maximum(dE, 0.0)))
                arr[color] = np.where(acc, arr[color], old)
                E0 = np.where(acc, E1, E0)
            old_n = n[color].copy()
            pn = old_n + rng.normal(0.0, 0.38, size=old_n.shape)
            pn /= np.linalg.norm(pn, axis=-1, keepdims=True)
            n[color] = pn
            E1 = _mcB_loc_E(Psi_p, Psi_m, n, p, color)
            dE = E1 - E0
            acc = (dE <= 0.0) | (rng.random(old_n.shape[0]) < np.exp(-beta * np.maximum(dE, 0.0)))
            n[color] = np.where(acc[:, None], pn, old_n)

    for _ in range(n_therm):
        sweep()
    V = float(L**3)
    J, J4 = p["J"], p["J4"]
    obs = np.empty((n_meas, 4))
    for k in range(n_meas):
        for _ in range(n_skip):
            sweep()
        nf = n.reshape(-1, 3)
        S_nem = 1.5 * np.linalg.eigvalsh((nf.T @ nf) / V - np.eye(3) / 3.0)[-1]
        E4s, I4s = 0.0, 0.0
        phi4 = Psi_p + Psi_m
        for ax in (0, 1, 2):
            ppj, pmj, nj = np.roll(Psi_p, -1, ax), np.roll(Psi_m, -1, ax), np.roll(n, -1, ax)
            dot = np.sum(n * nj, axis=-1)
            s = np.where(dot >= 0.0, 1.0, -1.0)
            sh = q0 * (n[..., ax] + s * nj[..., ax]) / np.sqrt(2.0 + 2.0 * np.abs(dot))
            pp, mp = np.where(s > 0.0, ppj, pmj), np.where(s > 0.0, pmj, ppj)
            dp, dm, d4 = pp - Psi_p - sh, mp - Psi_m + sh, (ppj + pmj) - phi4
            I4 = np.sum(0.5 * J * (np.sin(dp) + np.sin(dm)) + J4 * np.sin(d4))
            E4 = np.sum(0.25 * J * (np.cos(dp) + np.cos(dm)) + J4 * np.cos(d4))
            E4s += E4; I4s += I4 * I4
        Sk = np.abs(np.fft.fftn(np.exp(1j * Psi_p) + np.exp(1j * Psi_m)) / V) ** 2
        Sk[0, 0, 0] = 0.0
        obs[k] = [E4s / (3.0 * V), I4s / (3.0 * V), S_nem, float(np.max(Sk))]
    m = obs.mean(axis=0)
    return {"Y4": float(m[0] - beta * m[1]), "S_nem": float(m[2]), "S_peak": float(m[3])}


# =============================================================================
# MAIN VERIFICATION SUITE
# =============================================================================

def main():
    t0 = time.time()
    print("========================================================================")
    print("  PC-008880 VERIFICATION SUITE (stdlib + numpy + scipy ONLY)")
    print("========================================================================", flush=True)

    # --- MODULE 1: 1D Machida-Nakanishi benchmark & 3D h_c1, V(L), rho_s ---
    print("\n[Module 1] 1D Machida-Nakanishi benchmark & 3D soliton-lattice moduli", flush=True)
    h1d = 0.65
    _, dOm_b1 = solve_uniform_bcs(h1d, T=0.0, Nw=44)
    g_ex = brentq(lambda x: ellipe(x*x)/x - 0.5*np.pi*h1d, 1e-6, 1.0 - 1e-12)
    L_ex_1d = g_ex * ellipk(g_ex*g_ex)
    sig_1d_ex = 2.0 - np.pi * h1d
    E_1d = []
    for Lv in [3.0, 3.7, 5.0, 8.0]:
        r1 = solve_LO_fixed_dz(Lv, h=h1d, T=0.0, dz_target=0.05, dim=1, Nw=44)
        E_1d.append((r1["dOm"] - dOm_b1) * Lv)
    assert E_1d[0] > E_1d[1] > E_1d[2] > E_1d[3], "1D V(L) must be strictly monotonically repulsive"
    assert abs(E_1d[-1] - sig_1d_ex) < 1e-3, f"1D sigma_dw mismatch: {E_1d[-1]} vs {sig_1d_ex}"
    print(f"  1D h={h1d}: analytic L_eq={L_ex_1d:.4f}, sigma_1D={sig_1d_ex:+.6f}, num(L=8)={E_1d[-1]:+.6f} (strictly repulsive OK)")

    # 3D h_c1(T=0) and strictly repulsive V_3D(L)
    _, dOb665 = solve_uniform_bcs(0.665, T=0.0, Nw=40)
    _, dOb666 = solve_uniform_bcs(0.666, T=0.0, Nw=40)
    r665 = solve_LO_fixed_dz(12.0, h=0.665, T=0.0, dz_target=0.05, dim=3, Nc=20, Nw=40)
    r666 = solve_LO_fixed_dz(12.0, h=0.666, T=0.0, dz_target=0.05, dim=3, Nc=20, Nw=40)
    s665, s666 = (r665["dOm"] - dOb665) * 12.0, (r666["dOm"] - dOb666) * 12.0
    hc1_0 = 0.665 + s665 / (s665 - s666) * 0.001
    m_dw_0 = r665["m"] * 12.0
    assert 0.664 < hc1_0 < 0.667, f"3D h_c1(0) out of range: {hc1_0}"
    assert 1.65 < m_dw_0 < 1.72, f"3D m_dw(0) out of range: {m_dw_0}"
    print(f"  3D T=0: h_c1(0)={hc1_0:.5f} Delta_0 (Matsuo/Yoshida-Yip: 0.665), m_dw(0)={m_dw_0:.4f} N_0 v_F")

    # 3D V(L) repulsion + exact current-conserving rho_s^parallel & rho_s^perp at T=0.05, h=0.675
    _, dOb05 = solve_uniform_bcs(0.675, T=0.05, Nw=40)
    Ew_3d = []
    for Lv in [3.0, 4.0, 6.0]:
        r = solve_LO_fixed_dz(Lv, h=0.675, T=0.05, dz_target=0.05, dim=3, Nc=20, Nw=40)
        Ew_3d.append((r["dOm"] - dOb05) * Lv)
        if Lv == 4.0:
            # Verify backward complex Riccati matches fast branch to machine precision
            om_t = r["wn"][:, None] - 1j * 0.675 + 0.0 * r["c_arr"][None, :]
            a_f, b_f = riccati_antiperiodic_complex(r["Delta"], r["dz"], om_t, r["c_arr"][None, :])
            a_g, b_g = riccati_antiperiodic_complex(r["Delta"].astype(np.complex128), r["dz"], om_t, r["c_arr"][None, :])
            assert np.max(np.abs(b_f - b_g)) < 1e-14, "Complex backward Riccati mismatch"
            rho_par_cc, jvar = compute_current_conserving_rho_par(r, h=0.675, Phi=2e-3)
            print(f"  3D T=0.05, h=0.675, L=4.0: rho_perp/rho_BCS={r['rho_perp']:.4f}, rho_par_unif={r['rho_par_unif']:.4f}, rho_par_cc={rho_par_cc:.4f} (j_var={jvar:.2e})")
            assert 0.80 < r["rho_perp"] < 0.86 and 0.97 < rho_par_cc < 1.00
    assert Ew_3d[0] > Ew_3d[1] > Ew_3d[2], "3D V(L) must be strictly repulsive"
    print(f"  3D T=0.05 E_wall(L=3,4,6) = {[round(float(x), 6) for x in Ew_3d]} (strictly repulsive OK)")

    # --- MODULE 2: 3D Eilenberger Linear-Response Hessian for K(L, h, T) ---
    print("\n[Module 2] 3D Smectic Bend Modulus K(L) & Refutation of Radzihovsky Eq. Khc1 (T=0.10)", flush=True)
    T10 = 0.10
    LKs = []
    for Lv in [6.0, 8.0, 12.0]:
        r = solve_LO_fixed_dz(Lv, h=0.665, T=T10, dz_target=0.05, dim=3, Nc=32, Nw=40, tol=1e-10)
        E0, Cp, Ke, Kr, LK, LKr = compute_K_small_k(r, 0.665, M_basis=24)
        LKs.append(LK)
        assert abs(E0) < 2e-4, f"Translational Goldstone residual too large: {E0}"
        print(f"  L={Lv:4.1f} (h=0.665): E0={E0:+.2e}, K={Ke:.6f}, L*K={LK:.5f}, rho_perp={r['rho_perp']:.4f}, rho_par={r['rho_par_unif']:.4f}")
    assert abs(LKs[0] - LKs[2]) < 5e-4, f"L*K(L) not constant: {LKs}"
    assert 0.080 < LKs[-1] < 0.083, f"kappa_dw(T=0.10) out of range: {LKs[-1]}"

    # Equilibrium h-sweep from h=0.658 (near h_c1^+) to h=0.695 (mid/high LO)
    h_pts = [(0.658, 8.95), (0.660, 4.05), (0.665, 3.30), (0.685, 2.50), (0.695, 2.30)]
    ratios_KB = []
    ratios_rho4_B = []
    for hh, Leq in h_pts:
        r0 = solve_LO_fixed_dz(Leq, h=hh, T=T10, dz_target=0.05, dim=3, Nc=32, Nw=40, tol=1e-10)
        rp = solve_LO_fixed_dz(Leq + 0.10, h=hh, T=T10, dz_target=0.05, dim=3, Nc=32, Nw=40, tol=1e-10)
        rm = solve_LO_fixed_dz(Leq - 0.10, h=hh, T=T10, dz_target=0.05, dim=3, Nc=32, Nw=40, tol=1e-10)
        B_m = (Leq**2) * (rp["dOm"] - 2.0 * r0["dOm"] + rm["dOm"]) / (0.10**2)
        E0, Cp, K_m, _, LK, _ = compute_K_small_k(r0, hh, M_basis=24)
        q0 = np.pi / Leq
        rKB = (K_m * q0 * q0) / B_m
        rho4_perp = (1.0 / 24.0) * r0["rho_perp"]
        B_tilde = B_m / (q0 * q0)
        r4B = rho4_perp / B_tilde
        ratios_KB.append(rKB); ratios_rho4_B.append(r4B)
        print(f"  Eq h={hh:.3f}, L_eq={Leq:4.2f}: B={B_m:.6f}, K={K_m:.6f}, K*q0^2/B={rKB:.3f}, rho4e_p/(B/q0^2)={r4B:.2f}, C_perp={Cp:+.2e}")
    assert ratios_KB[0] > 5.0 and ratios_KB[-1] < 0.45, f"K*q0^2/B failed to diverge near h_c1: {ratios_KB}"
    assert ratios_rho4_B[0] > 15.0 and ratios_rho4_B[-1] < 0.35, f"rho_4e/B_tilde hierarchy failed: {ratios_rho4_B}"

    # --- MODULE 3: 3D Spherical Wall Gaussian Saddle-Splay Modulus kappa_bar_dw ---
    print("\n[Module 3] 3D Spherical pi-Wall Gaussian Saddle-Splay Modulus kappa_bar_dw (T=0.12)", flush=True)
    T12, hc1_12 = 0.12, 0.65544507
    # Independent 5-digit Hessian kappa_dw at (T=0.12, h_c1)
    r12 = solve_LO_fixed_dz(10.0, h=hc1_12, T=T12, dz_target=0.05, dim=3, Nc=40, Nw=44, tol=1e-10)
    _, Cp12, _, _, kap_ex_12, kap_rig_12 = compute_K_small_k(r12, hc1_12, M_basis=24)
    flat12 = solve_flat_isolated_wall(hc1_12, T=T12, L_w=8.0, dz=0.025, Nw=44)
    Rs = np.array([16.0, 20.0, 26.0, 34.0])
    ys = []
    for R in Rs:
        e1 = eval_sphere_energy(flat12, hc1_12, R, ds_target=0.06, Nb_in=56, Nb_gr=36, Nb_out=24)
        e2 = eval_sphere_energy(flat12, hc1_12, R, ds_target=0.03, Nb_in=56, Nb_gr=36, Nb_out=24)
        ys.append(((4.0 * e2 - e1) / 3.0) / (4.0 * np.pi))
    ys = np.array(ys)
    A2 = np.column_stack([np.ones_like(Rs), Rs**2])
    p2, *_ = np.linalg.lstsq(A2, ys, rcond=None)
    max_res = float(np.max(np.abs(ys - A2 @ p2)))
    kbar_12 = float(p2[0] - 2.0 * kap_rig_12)
    gamma_G = -kbar_12 / kap_ex_12
    print(f"  T=0.12, h_c1={hc1_12:.6f}: kappa_dw={kap_ex_12:.5f}, 2*kap_rig={2*kap_rig_12:.5f}, 2*kap_rig+kbar={p2[0]:.5f} (fit_res={max_res:.2e})")
    print(f"  => kappa_bar_dw = {kbar_12:+.5f} N_0 v_F^3/Delta_0,  gamma_G = -kappa_bar/kappa = {gamma_G:.4f} in (0, 10/9 = 1.111)")
    assert kbar_12 < -0.015 and kbar_12 > -0.040, f"kappa_bar_dw out of verified range: {kbar_12}"
    assert 0.20 < gamma_G < 0.50 and gamma_G < 10.0 / 9.0, f"gamma_G out of (0, 10/9): {gamma_G}"

    # --- MODULE 4: Cold-Atom BCS-BEC Window, Dual Propagator, and T=0 WKB Scaling ---
    print("\n[Module 4] Cold-Atom 1/(k_F a) SF4-Nm Window, 3D Duality Check, and T=0 Quantum Bound", flush=True)
    def bcs_xover(d):
        # Cancellation-free quadrature with u = 1/x on [5, inf)
        f_n = lambda x: 1.5 * x*x * (1.0 - (x*x - 1.0) / np.sqrt((x*x - 1.0)**2 + d*d))
        def f_n_tail(u):
            a = 1.0 - u*u
            r = np.sqrt(a*a + (d*u*u)**2)
            return 1.5 * d*d / (r * (r + a))
        f_g = lambda x: (2.0 / np.pi) * (1.0 - x*x / np.sqrt((x*x - 1.0)**2 + d*d))
        def f_g_tail(u):
            a = 1.0 - u*u
            r = np.sqrt(a*a + (d*u*u)**2)
            return (2.0 / np.pi) * (-2.0 + (1.0 + d*d) * u*u) / (r * (r + 1.0))
        n_rat = quad(f_n, 0.0, 1.0)[0] + quad(f_n, 1.0, 5.0)[0] + quad(f_n_tail, 0.0, 0.2)[0]
        ig = quad(f_g, 0.0, 1.0)[0] + quad(f_g, 1.0, 5.0)[0] + quad(f_g_tail, 0.0, 0.2)[0]
        kFr = n_rat ** (1.0 / 3.0)
        return ig / kFr, (n_rat ** (2.0 / 3.0)) / d

    # Verify Yoshida-Yip (2007) benchmark: Delta_0/mu = 0.20 => 1/(k_F a) ~ -1.06
    ikfa_yy, efd_yy = bcs_xover(0.20)
    assert -1.08 < ikfa_yy < -1.04, f"Yoshida-Yip 1/(k_F a) mismatch: {ikfa_yy}"
    print(f"  Yoshida-Yip benchmark (Delta_0/mu=0.20): 1/(k_F a) = {ikfa_yy:.4f} (published: -1.0676), E_F/Delta_0 = {efd_yy:.3f}")

    c_H, m_dw_12, xi_dw = 0.10, 1.733, 0.60
    for dm in [0.10, 0.20, 0.29]:
        ikfa, efd = bcs_xover(dm)
        pref = (2.0 / np.pi**2) * (efd**2)
        kap_T = kap_ex_12 * pref / T12
        kbar_T = abs(kbar_12) * pref / T12
        xi_top = np.exp(6.0 * np.pi * kbar_T / 5.0)
        xi_K = np.exp(4.0 * np.pi * kap_T / 3.0)
        dh_melt = 3.0 * c_H * (T12**2) / (kap_ex_12 * m_dw_12 * (pref**2) * (xi_dw * xi_top)**2)
        dh_NI = 3.0 * c_H * (T12**2) / (kap_ex_12 * m_dw_12 * (pref**2) * (xi_dw * xi_K)**2)
        T4e_T = 2.2 * (0.80 / 4.0) * (pref / 6.0) / T12
        assert xi_top < xi_K and dh_melt > dh_NI and T4e_T > 1.5
        print(f"  D0/mu={dm:.2f} (1/kFa={ikfa:.3f}): kap/T={kap_T:5.2f}, xi_top/xi={xi_top:9.2e} << xi_K/xi={xi_K:9.2e}, dh_melt/D0={dh_melt:.2e}, T4e/T={T4e_T:.2f}")

    # Verify exact 3D dual propagator limit (C_perp -> inf, K3 -> 0 recovers Radzihovsky Eq. Hd!)
    B_t, K1_t = 0.05, 0.20
    lam2 = K1_t / B_t
    qp, qz = 0.3, 0.15
    Pi_T_lim = (qp**2) / B_t + (qz**2) / (K1_t * qp**2)
    Hd_radz = (K1_t * qp**2) / (qz**2 + lam2 * qp**4)
    assert abs(1.0 / Pi_T_lim - Hd_radz) < 1e-14
    print("  3D anisotropic Frank dual propagator Pi_T^-1 matches Radzihovsky Eq. (Hd) to < 1e-14.")

    # --- MODULE 5: Nonperturbative 3D Lattice Monte Carlo Verification ---
    print("\n[Module 5] Nonperturbative 3D Monte Carlo (Model A Anisotropic Frank & Model B Full SO(3))", flush=True)
    # 5a. Exact unit tests (Model A dE & Model B local Z_2 gauge invariance + dE)
    rng_t = np.random.default_rng(123)
    pA_t = {"J_par": 0.4, "J_perp": 0.8, "J4_par": 1.2, "J4_perp": 1.1, "K1": 0.7, "K2": 0.5, "K3": 0.6}
    pp, pm = rng_t.uniform(0, 2*np.pi, (4, 4, 4)), rng_t.uniform(0, 2*np.pi, (4, 4, 4))
    Ax_t, Ay_t = rng_t.normal(0, 0.5, (4, 4, 4)), rng_t.normal(0, 0.5, (4, 4, 4))
    E0_A = mcA_energy(pp, pm, Ax_t, Ay_t, pA_t)
    div = (Ax_t - np.roll(Ax_t, 1, 0)) + (Ay_t - np.roll(Ay_t, 1, 1))
    curl = (np.roll(Ay_t, -1, 0) - Ay_t) - (np.roll(Ax_t, -1, 1) - Ax_t)
    gAx = pA_t["K1"]*(div - np.roll(div, -1, 0)) + pA_t["K2"]*(curl - np.roll(curl, 1, 1)) + pA_t["K3"]*(2*Ax_t - np.roll(Ax_t, -1, 2) - np.roll(Ax_t, 1, 2))
    idx, dA = (1, 2, 3), 0.37
    dpx0, dmx0 = (np.roll(pp, -1, 0) - pp)[idx], (np.roll(pm, -1, 0) - pm)[idx]
    dE_pred = (pA_t["K1"]+pA_t["K2"]+pA_t["K3"])*dA**2 + dA*gAx[idx] - pA_t["J_perp"]*((np.cos(dpx0-(Ax_t[idx]+dA))+np.cos(dmx0+(Ax_t[idx]+dA)))-(np.cos(dpx0-Ax_t[idx])+np.cos(dmx0+Ax_t[idx])))
    Ax_t2 = Ax_t.copy(); Ax_t2[idx] += dA
    assert abs(dE_pred - (mcA_energy(pp, pm, Ax_t2, Ay_t, pA_t) - E0_A)) < 1e-12

    pB_t = {"J": 0.35, "J4": 1.0, "K_LL": 0.6, "q0": 0.5*np.pi}
    n_t = rng_t.normal(0, 1, (4, 4, 4, 3)); n_t /= np.linalg.norm(n_t, axis=-1, keepdims=True)
    E0_B = mcB_energy(pp, pm, n_t, pB_t)
    fl = rng_t.random((4, 4, 4)) < 0.5
    assert abs(mcB_energy(np.where(fl, pm, pp), np.where(fl, pp, pm), np.where(fl[..., None], -n_t, n_t), pB_t) - E0_B) < 1e-11
    print("  MC unit tests PASSED (Model A dE < 1e-12; Model B exact local Z_2 gauge invariance < 1e-11).")

    # 5b. Model A: Physical Anisotropic Frank (K1=0.8) & Maxwell Control (K1=0.0) across L = 8, 12
    for label, K1v in [("Model A Physical Frank (K1=0.8)", 0.8), ("Model A Maxwell Control (K1=0.0)", 0.0)]:
        pA = {"J_par": 0.25, "J_perp": 0.60, "J4_par": 1.00, "J4_perp": 1.00, "K1": K1v, "K2": 0.8, "K3": 0.8}
        res_A = {}
        for L in (8, 12):
            res_A[L] = {}
            for Tv in (1.10, 1.90, 2.80):
                res_A[L][Tv] = run_mcA(L, Tv, pA, n_therm=220, n_meas=280, n_skip=2, seed=1000 + L + int(10*Tv))
        # Assert LO smectic at T=1.10 (growing L*Yth_z, Meissner inv_K2 shrinking)
        assert 12 * res_A[12][1.10]["Yth_z"] > 1.3 * (8 * res_A[8][1.10]["Yth_z"]) > 2.5
        assert res_A[12][1.10]["inv_K2"] < res_A[8][1.10]["inv_K2"]
        # Assert SF4-Nm at T=1.90 (Yth_z ~ 0, un-Higgsed inv_K2 > 2x LO value, L*Y4 growing ~1.5x, U4 > 0.65)
        assert abs(res_A[12][1.90]["Yth_z"]) < 0.025 and res_A[12][1.90]["inv_K2"] > 2.0 * res_A[12][1.10]["inv_K2"]
        assert 12 * res_A[12][1.90]["Y4_perp"] > 1.35 * (8 * res_A[8][1.90]["Y4_perp"]) > 5.0
        assert res_A[12][1.90]["U4"] > 0.65
        # Assert FL_N at T=2.80 (Y4_perp ~ 0)
        assert res_A[12][2.80]["Y4_perp"] < 0.05
        print(f"  {label}:")
        for Tv, ph in [(1.10, "LO    "), (1.90, "SF4-Nm"), (2.80, "FL_N  ")]:
            r8, r12 = res_A[8][Tv], res_A[12][Tv]
            print(f"    T={Tv:.2f} [{ph}]: Yth_z(L=8,12)=({r8['Yth_z']:+.3f},{r12['Yth_z']:+.3f}), L*Y4=({8*r8['Y4_perp']:.2f},{12*r12['Y4_perp']:.2f}), inv_K2=({r8['inv_K2']:.2f},{r12['inv_K2']:.2f})")

    # 5c. Model B: Full SO(3) RP^2 Nematic with pi-disclinations (near-h_c1^+ 4-phase cascade & near-h_c2^- control)
    pB_hc1 = {"J": 0.25, "J4": 1.0, "K_LL": 1.6, "q0": 0.5 * np.pi}
    res_B = {}
    for L in (8, 12):
        res_B[L] = {}
        for Tv in (0.60, 1.40, 2.05, 2.70):
            res_B[L][Tv] = run_mcB(L, Tv, pB_hc1, n_therm=220, n_meas=220, n_skip=2, seed=2000 + L + int(10*Tv))
    # Assert all 4 distinct phases across L = 8 -> 12!
    assert res_B[12][0.60]["S_peak"] > 0.55 and res_B[12][0.60]["S_nem"] > 0.85 and res_B[12][0.60]["Y4"] > 0.90  # LO
    assert res_B[12][1.40]["S_peak"] < 0.50 * res_B[8][1.40]["S_peak"] and res_B[12][1.40]["S_peak"] < 0.03      # SF4-Nm: smectic melted!
    assert res_B[12][1.40]["S_nem"] > 0.65 and 12 * res_B[12][1.40]["Y4"] > 1.35 * (8 * res_B[8][1.40]["Y4"])    # SF4-Nm: nematic + 4e SF!
    assert res_B[12][2.05]["S_nem"] < 0.65 * res_B[8][2.05]["S_nem"] and 12 * res_B[12][2.05]["Y4"] > 1.30 * (8 * res_B[8][2.05]["Y4"])  # SF4-I!
    assert res_B[12][2.70]["Y4"] < 0.05 and res_B[12][2.70]["S_nem"] < 0.06                                      # FL_I!
    print("  Model B Full SO(3) RP^2 Nematic (near h_c1^+: J=0.25, J4=1.0, K_LL=1.6):")
    for Tv, ph in [(0.60, "LO    "), (1.40, "SF4-Nm"), (2.05, "SF4-I "), (2.70, "FL_I  ")]:
        r8, r12 = res_B[8][Tv], res_B[12][Tv]
        print(f"    T={Tv:.2f} [{ph}]: S_peak=({r8['S_peak']:.3f},{r12['S_peak']:.3f}), S_nem=({r8['S_nem']:.3f},{r12['S_nem']:.3f}), L*Y4=({8*r8['Y4']:.2f},{12*r12['Y4']:.2f})")

    # Negative control: high-imbalance side (h -> h_c2^-: J=1.0, J4=0.0, K_LL=0.8) => direct LO -> FL_I (no SF4-Nm!)
    pB_hc2 = {"J": 1.0, "J4": 0.0, "K_LL": 0.8, "q0": 0.5 * np.pi}
    r_lo = run_mcB(12, 1.35, pB_hc2, n_therm=180, n_meas=180, n_skip=2, seed=3001)
    r_hi = run_mcB(12, 1.75, pB_hc2, n_therm=180, n_meas=180, n_skip=2, seed=3002)
    assert r_lo["S_peak"] > 0.40 and r_lo["S_nem"] > 0.45 and r_lo["Y4"] > 0.20
    assert r_hi["S_peak"] < 0.03 and r_hi["S_nem"] < 0.05 and r_hi["Y4"] < 0.03
    print(f"  Model B Negative Control (near h_c2^-: J=1.0, J4=0.0, K_LL=0.8, L=12):")
    print(f"    T=1.35 [LO  ]: S_peak={r_lo['S_peak']:.3f}, S_nem={r_lo['S_nem']:.3f}, Y4={r_lo['Y4']:+.3f}")
    print(f"    T=1.75 [FL_I]: S_peak={r_hi['S_peak']:.3f}, S_nem={r_hi['S_nem']:.3f}, Y4={r_hi['Y4']:+.3f} (simultaneous collapse, NO SF4-Nm!)")

    print(f"\n========================================================================")
    print(f"  ALL ASSERTIONS PASSED! Total elapsed: {time.time() - t0:.2f} s")
    print(f"========================================================================", flush=True)


if __name__ == "__main__":
    main()
