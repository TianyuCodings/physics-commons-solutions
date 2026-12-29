#!/usr/bin/env python3
"""
Standalone verification suite for PC-001685:
3+1 Vacuum Einstein Resonant System on Global AdS_4, SL(2,R) Spectral Diagonalization,
Dias-Santos (1705.03065) Resolution, 4D Rotating Geon Stability Dichotomy, and Dual-Cascade Dynamics.

Dependencies: Python 3 stdlib, numpy, scipy only (no network, runtime < 60s).
"""
import math
import time
from fractions import Fraction
import numpy as np
from scipy.linalg import eigh_tridiagonal
from scipy.integrate import solve_ivp


# =============================================================================
# PART 1: Spectral Grids & Smooth Spin-Weighted Spherical Tensor Harmonics
# =============================================================================
def cheb_gauss_grid(N, a, b):
    """Chebyshev-Gauss nodes in (a, b) ascending, differentiation matrix D, Clenshaw-Curtis weights."""
    k = np.arange(1, N + 1)
    psi = (2 * k - 1) * np.pi / (2 * N)
    xi = -np.cos(psi)  # ascending in (-1, 1)
    x = 0.5 * (b - a) * xi + 0.5 * (b + a)
    # Barycentric differentiation matrix on Chebyshev-Gauss nodes
    bw = ((-1.0) ** (k - 1)) * np.sin(psi)
    dxi = xi[:, None] - xi[None, :]
    np.fill_diagonal(dxi, 1.0)
    D_xi = (bw[None, :] / bw[:, None]) / dxi
    np.fill_diagonal(D_xi, 0.0)
    D_xi -= np.diag(np.sum(D_xi, axis=1))
    D = D_xi * (2.0 / (b - a))
    # Fejer-1 quadrature weights on Chebyshev-Gauss nodes
    n = np.arange(N)
    sgn = (-1.0) ** n
    T = np.cos(np.outer(psi, n)) * sgn[None, :]
    C_fwd = (2.0 / N) * T.T
    C_fwd[0, :] *= 0.5
    int_T = np.zeros(N)
    for j in range(0, N, 2):
        int_T[j] = 2.0 / (1.0 - j * j)
    w = 0.5 * (b - a) * (int_T @ C_fwd)
    return x, D, w


def cheb_lobatto_grid(N, a, b):
    """Chebyshev-Gauss-Lobatto nodes in [a, b] ascending and differentiation matrix D."""
    k = np.arange(N + 1)
    xi = -np.cos(np.pi * k / N)
    x = 0.5 * (b - a) * xi + 0.5 * (b + a)
    c = np.ones(N + 1)
    c[0] = c[N] = 2.0
    c *= (-1.0) ** k
    dxi = xi[:, None] - xi[None, :]
    np.fill_diagonal(dxi, 1.0)
    D_xi = (c[:, None] / c[None, :]) / dxi
    np.fill_diagonal(D_xi, 0.0)
    D_xi -= np.diag(np.sum(D_xi, axis=1))
    return x, D_xi * (2.0 / (b - a))


def bary_interp_matrix(x_src, bw_src, x_dst):
    diff = x_dst[:, None] - x_src[None, :]
    M = np.zeros((len(x_dst), len(x_src)), dtype=np.float64)
    for i in range(len(x_dst)):
        z = np.where(np.abs(diff[i]) < 1e-14)[0]
        if len(z) > 0:
            M[i, z[0]] = 1.0
        else:
            t = bw_src / diff[i]
            M[i] = t / np.sum(t)
    return M


def cheb_gauss_bw(N):
    k = np.arange(1, N + 1)
    psi = (2 * k - 1) * np.pi / (2 * N)
    return ((-1.0) ** (k - 1)) * np.sin(psi)


def cheb_lobatto_bw(N):
    k = np.arange(N + 1)
    bw = (-1.0) ** k
    bw[0] *= 0.5
    bw[N] *= 0.5
    return bw


def fourier_theta_grid(Mth):
    """
    Uniform half-shifted grid on theta in [0, 2*pi) avoiding 0 and pi, with Fourier
    differentiation matrix D_th and quadrature weights W_s2 for 2*pi*int_0^pi f(th)*sin(th) dth.
    """
    j = np.arange(Mth)
    th = (j + 0.5) * (2.0 * np.pi / Mth)
    k = np.fft.fftfreq(Mth, d=1.0 / Mth)
    ik = 1j * k
    if Mth % 2 == 0:
        ik[Mth // 2] = 0.0
    I = np.eye(Mth, dtype=np.complex128)
    D_th = np.real(np.fft.ifft(ik[:, None] * np.fft.fft(I, axis=0), axis=0))
    k_int = np.round(k).astype(int)
    I_k = np.zeros(Mth, dtype=np.complex128)
    for idx, kk in enumerate(k_int):
        if Mth % 2 == 0 and idx == Mth // 2:
            I_k[idx] = 0.0
        elif kk == 1:
            I_k[idx] = 0.5j * np.pi
        elif kk == -1:
            I_k[idx] = -0.5j * np.pi
        elif kk % 2 == 0:
            I_k[idx] = 2.0 / (1.0 - kk ** 2)
    W_s2 = np.real((2.0 * np.pi / Mth) * (I_k @ np.exp(-1j * np.outer(k_int, th))))
    return th, D_th, W_s2


def assoc_legendre_poly_part(l, m_abs, u):
    """Evaluate P_l^{(m_abs)}(u) = (d/du)^{m_abs} P_l(u) smoothly via stable recurrence."""
    if m_abs > l:
        return np.zeros_like(u)
    p_mm = np.ones_like(u)
    for k in range(1, m_abs + 1):
        p_mm = p_mm * (2 * k - 1)
    if l == m_abs:
        return p_mm
    p_mmp1 = u * (2 * m_abs + 1) * p_mm
    if l == m_abs + 1:
        return p_mmp1
    p_prev2, p_prev1 = p_mm, p_mmp1
    for ll in range(m_abs + 2, l + 1):
        p_cur = ((2 * ll - 1) * u * p_prev1 - (ll + m_abs - 1) * p_prev2) / (ll - m_abs)
        p_prev2, p_prev1 = p_prev1, p_cur
    return p_prev1


def tensor_harmonics_smooth(l, m, th):
    """
    Orthonormal-frame scalar, vector (E, B), and symmetric traceless tensor (TE, TB)
    harmonics on S^2 at theta = th (with e^{i m phi} stripped, 2*pi-periodic in theta).
    """
    ma = abs(m)
    s = np.sin(th)
    c = np.cos(th)
    norm_val = math.sqrt((2 * l + 1) * math.factorial(l - ma) / (4.0 * math.pi * math.factorial(l + ma)))
    cs = ((-1.0) ** ma) if m >= 0 else 1.0
    pref = cs * norm_val

    P = assoc_legendre_poly_part(l, ma, c)
    P1 = assoc_legendre_poly_part(l, ma + 1, c)
    P2 = assoc_legendre_poly_part(l, ma + 2, c)

    s_ma = s ** ma
    Y = pref * s_ma * P

    if ma == 0:
        dY = pref * (-s * P1)
        Y_over_s = np.zeros_like(th)
        d2Y = pref * (-c * P1 + (s ** 2) * P2)
        dY_minus_cotY_over_s = np.zeros_like(th)
    elif ma == 1:
        dY = pref * (c * P - (s ** 2) * P1)
        Y_over_s = pref * P
        d2Y = pref * (-s * P - 3.0 * s * c * P1 + (s ** 3) * P2)
        dY_minus_cotY_over_s = pref * (-s * P1)
    else:
        s_m1 = s ** (ma - 1)
        s_m2 = s ** (ma - 2)
        dY = pref * (ma * s_m1 * c * P - (s ** (ma + 1)) * P1)
        Y_over_s = pref * s_m1 * P
        d2Y = pref * (
            s_m2 * (ma * (ma - 1) * (c ** 2) - ma * (s ** 2)) * P
            - (2 * ma + 1) * s_ma * c * P1
            + (s ** (ma + 2)) * P2
        )
        dY_minus_cotY_over_s = pref * ((ma - 1) * s_m2 * c * P - s_ma * P1)

    E_2 = dY.astype(np.complex128)
    E_3 = (1j * m * Y_over_s).astype(np.complex128)
    B_2 = E_3.copy()
    B_3 = (-dY).astype(np.complex128)
    TE_22 = (d2Y + 0.5 * l * (l + 1) * Y).astype(np.complex128)
    TE_33 = -TE_22
    TE_23 = (1j * m * dY_minus_cotY_over_s).astype(np.complex128)
    TB_22 = TE_23.copy()
    TB_33 = -TE_23
    TB_23 = -TE_22
    return {
        "Y": Y.astype(np.complex128),
        "E_2": E_2, "E_3": E_3,
        "B_2": B_2, "B_3": B_3,
        "TE_22": TE_22, "TE_33": TE_33, "TE_23": TE_23,
        "TB_22": TB_22, "TB_33": TB_33, "TB_23": TB_23,
    }


def decompose_source_on_smooth(S_on, l, m, x, th, W_s2):
    """Project orthonormal-frame symmetric tensor S_on(4,4,Nx,Nth) onto (l, m) polar & axial harmonics."""
    H = tensor_harmonics_smooth(l, m, th)
    S00 = (S_on[0, 0] * np.conj(H["Y"])[None, :]) @ W_s2
    S01 = (S_on[0, 1] * np.conj(H["Y"])[None, :]) @ W_s2
    S11 = (S_on[1, 1] * np.conj(H["Y"])[None, :]) @ W_s2
    Sp = (0.5 * (S_on[2, 2] + S_on[3, 3]) * np.conj(H["Y"])[None, :]) @ W_s2
    Nx = len(x)
    if l >= 1:
        f1 = 1.0 / (l * (l + 1))
        S0_E = f1 * ((S_on[0, 2] * np.conj(H["E_2"])[None, :] + S_on[0, 3] * np.conj(H["E_3"])[None, :]) @ W_s2)
        S1_E = f1 * ((S_on[1, 2] * np.conj(H["E_2"])[None, :] + S_on[1, 3] * np.conj(H["E_3"])[None, :]) @ W_s2)
        S0_B = f1 * ((S_on[0, 2] * np.conj(H["B_2"])[None, :] + S_on[0, 3] * np.conj(H["B_3"])[None, :]) @ W_s2)
        S1_B = f1 * ((S_on[1, 2] * np.conj(H["B_2"])[None, :] + S_on[1, 3] * np.conj(H["B_3"])[None, :]) @ W_s2)
    else:
        S0_E = S1_E = S0_B = S1_B = np.zeros(Nx, dtype=np.complex128)
    if l >= 2:
        lam_f = (l - 1) * l * (l + 1) * (l + 2)
        Sm_on = (
            (
                S_on[2, 2] * np.conj(H["TE_22"])[None, :]
                + 2.0 * S_on[2, 3] * np.conj(H["TE_23"])[None, :]
                + S_on[3, 3] * np.conj(H["TE_33"])[None, :]
            )
            @ W_s2
        ) / lam_f
        SB2_on = (
            (
                S_on[2, 2] * np.conj(H["TB_22"])[None, :]
                + 2.0 * S_on[2, 3] * np.conj(H["TB_23"])[None, :]
                + S_on[3, 3] * np.conj(H["TB_33"])[None, :]
            )
            @ W_s2
        ) / lam_f
    else:
        Sm_on = SB2_on = np.zeros(Nx, dtype=np.complex128)
    return (S00, S01, S11, S0_E, S1_E, Sp, Sm_on), (S0_B, S1_B, SB2_on)


# =============================================================================
# PART 2: Pole-Free Fefferman-Graham Conformal Palatini 3+1 Vacuum Einstein Engine
# =============================================================================
def esu_on_background(x, th):
    """Minkowski frame metric eta_{AB} and ESU spin connection om^A_{BC} (A,B,C,Nx,Nth)."""
    Nx, Nth = len(x), len(th)
    eta = np.zeros((4, 4, Nx, Nth), dtype=np.float64)
    eta[0, 0] = -1.0
    eta[1, 1] = eta[2, 2] = eta[3, 3] = 1.0
    om = np.zeros((4, 4, 4, Nx, Nth), dtype=np.float64)
    cotx = (np.cos(x) / np.sin(x))[:, None]
    cotth_s = (1.0 / np.sin(x))[:, None] * (np.cos(th) / np.sin(th))[None, :]
    om[2, 2, 1] = cotx
    om[1, 2, 2] = -cotx
    om[3, 3, 1] = cotx
    om[1, 3, 3] = -cotx
    om[3, 3, 2] = cotth_s
    om[2, 3, 3] = -cotth_s
    return eta, om


def _frame_deriv_cp(T, p, w, m, D_x, D_th, x, th):
    cx = np.cos(x)[:, None]
    sx = np.sin(x)[:, None]
    inv_sx = 1.0 / sx
    inv_sth = 1.0 / np.sin(th)[None, :]
    sl = (None,) * (T.ndim - 2) + (slice(None), slice(None))
    c_b, s_b = cx[sl], sx[sl]
    out = np.empty((4,) + T.shape, dtype=np.complex128)
    out[0] = c_b * (-1j * w * T)
    out[1] = c_b * np.einsum("ij,...jk->...ik", D_x, T) - p * s_b * T
    out[2] = (c_b * inv_sx[sl]) * np.einsum("kl,...jl->...jk", D_th, T)
    out[3] = (c_b * inv_sx[sl] * inv_sth[sl]) * (1j * m * T)
    return out


def covd_cov2_cp(T, p, w, m, D_x, D_th, x, th, om):
    cx = np.cos(x)[None, None, None, :, None]
    dT = _frame_deriv_cp(T, p, w, m, D_x, D_th, x, th)
    return (
        dT
        - cx * np.einsum("abcxy,adxy->bcdxy", om, T)
        - cx * np.einsum("abdxy,caxy->bcdxy", om, T)
    )


def covd_cov1_cp(V, p, w, m, D_x, D_th, x, th, om):
    cx = np.cos(x)[None, None, :, None]
    dV = _frame_deriv_cp(V, p, w, m, D_x, D_th, x, th)
    return dV - cx * np.einsum("abcxy,axy->bcxy", om, V)


def div_gam_cp(G, p, w, m, D_x, D_th, x, th, om):
    cx = np.cos(x)[None, None, :, None]
    dG = _frame_deriv_cp(G, p, w, m, D_x, D_th, x, th)
    om_tr = np.einsum("aadxy->dxy", om)
    return (
        np.einsum("aabcxy->bcxy", dG)
        + cx * np.einsum("dxy,dbcxy->bcxy", om_tr, G)
        - cx * np.einsum("dabxy,adcxy->bcxy", om, G)
        - cx * np.einsum("dacxy,abdxy->bcxy", om, G)
    )


def _add_dict(d, key, val):
    if key in d:
        d[key] = d[key] + val
    else:
        d[key] = val.copy()


def _prune(d, tol=1e-17):
    return {k: v for k, v in d.items() if np.max(np.abs(v)) > tol}


def compute_linear_E_cp(H_dict, p, D_x, D_th, x, th):
    """Compute E^{(1)}[c^p H] / c^{p-2} with zero division by cos(x)."""
    eta, om = esu_on_background(x, th)
    cx, sx = np.cos(x)[:, None], np.sin(x)[:, None]
    om_1 = om[1]
    out = {}
    for (w, m), H in H_dict.items():
        GI1 = -np.einsum("acxy,cdxy,dbxy->abxy", eta, H, eta)
        dH = covd_cov2_cp(H, p, w, m, D_x, D_th, x, th, om)
        B1 = 0.5 * (np.transpose(dH, (1, 0, 2, 3, 4)) + np.transpose(dH, (1, 2, 0, 3, 4)) - dH)
        G1 = np.einsum("adxy,dbcxy->abcxy", eta, B1)
        G1_tr = np.einsum("aacxy->cxy", G1)
        E = div_gam_cp(G1, p - 1, w, m, D_x, D_th, x, th, om)
        dV = covd_cov1_cp(G1_tr, p - 1, w, m, D_x, D_th, x, th, om)
        E = E - np.transpose(dV, (1, 0, 2, 3)) + 2.0 * sx[None, None, :, :] * G1[1]
        phi1 = (
            -(cx ** 2 + 3.0 * (sx ** 2)) * GI1[1, 1]
            + sx * cx * np.einsum("dexy,dexy->xy", GI1, om_1)
            + sx * np.einsum("dexy,dexy->xy", eta, G1[1])
        )
        out[(w, m)] = E + eta * phi1[None, None, :, :]
    return _prune(out)


def compute_S2c_from_H1(H1_dict, D_x, D_th, x, th):
    """Compute S2c = -E^{(2)}[c^3 H1, 0] / c^4 with zero division by cos(x)."""
    eta, om = esu_on_background(x, th)
    cx, sx = np.cos(x)[:, None], np.sin(x)[:, None]
    om_1 = om[1]
    GI1, B1, G1, G1_tr, phi1 = {}, {}, {}, {}, {}
    for (w, m), H in H1_dict.items():
        gi = -np.einsum("acxy,cdxy,dbxy->abxy", eta, H, eta)
        dH = covd_cov2_cp(H, 3, w, m, D_x, D_th, x, th, om)
        b = 0.5 * (np.transpose(dH, (1, 0, 2, 3, 4)) + np.transpose(dH, (1, 2, 0, 3, 4)) - dH)
        g = np.einsum("adxy,dbcxy->abcxy", eta, b)
        gtr = np.einsum("aacxy->cxy", g)
        p1 = (
            -(cx ** 2 + 3.0 * (sx ** 2)) * gi[1, 1]
            + sx * cx * np.einsum("dexy,dexy->xy", gi, om_1)
            + sx * np.einsum("dexy,dexy->xy", eta, g[1])
        )
        GI1[(w, m)], B1[(w, m)], G1[(w, m)], G1_tr[(w, m)], phi1[(w, m)] = gi, b, g, gtr, p1

    GI2, G2 = {}, {}
    for (w1, m1), h1 in H1_dict.items():
        for (w2, m2), gi1 in GI1.items():
            _add_dict(GI2, (w1 + w2, m1 + m2), -np.einsum("acxy,cdxy,dbxy->abxy", eta, h1, gi1))
    for (w1, m1), gi1 in GI1.items():
        for (w2, m2), b1 in B1.items():
            _add_dict(G2, (w1 + w2, m1 + m2), np.einsum("adxy,dbcxy->abcxy", gi1, b1))
    GI2, G2 = _prune(GI2), _prune(G2)
    G2_tr = {k: np.einsum("aacxy->cxy", v) for k, v in G2.items()}

    E2 = {}
    for (w, m), g2 in G2.items():
        _add_dict(E2, (w, m), div_gam_cp(g2, 5, w, m, D_x, D_th, x, th, om))
        _add_dict(E2, (w, m), 2.0 * sx[None, None, :, :] * g2[1])
    for (w, m), v2 in G2_tr.items():
        dv2 = covd_cov1_cp(v2, 5, w, m, D_x, D_th, x, th, om)
        _add_dict(E2, (w, m), -np.transpose(dv2, (1, 0, 2, 3)))
    for (w1, m1), v1 in G1_tr.items():
        for (w2, m2), g1 in G1.items():
            _add_dict(E2, (w1 + w2, m1 + m2), np.einsum("dxy,dbcxy->bcxy", v1, g1))
    for (w1, m1), ga in G1.items():
        for (w2, m2), gb in G1.items():
            _add_dict(E2, (w1 + w2, m1 + m2), -np.einsum("abdxy,dacxy->bcxy", ga, gb))
    for (w1, m1), h1 in H1_dict.items():
        for (w2, m2), p1 in phi1.items():
            _add_dict(E2, (w1 + w2, m1 + m2), h1 * p1[None, None, :, :])

    phi2 = {}
    for (w, m), gi2 in GI2.items():
        _add_dict(phi2, (w, m), -(cx ** 2 + 3.0 * (sx ** 2)) * gi2[1, 1] + sx * cx * np.einsum("dexy,dexy->xy", gi2, om_1))
    for (w, m), g2 in G2.items():
        _add_dict(phi2, (w, m), sx * np.einsum("dexy,dexy->xy", eta, g2[1]))
    for (w1, m1), gi1 in GI1.items():
        for (w2, m2), g1 in G1.items():
            _add_dict(phi2, (w1 + w2, m1 + m2), sx * np.einsum("dexy,dexy->xy", gi1, g1[1]))
    for (w, m), p2 in phi2.items():
        _add_dict(E2, (w, m), eta * p2[None, None, :, :])
    return {k: -v for k, v in _prune(E2).items()}


def compute_S3c_from_H1_H2(H1_dict, H2_dict, D_x, D_th, x, th, target_modes=None):
    """Compute S3c = -E^{(3)}[c^3 H1, c^2 H2, 0] / c^3 with zero division by cos(x)."""
    eta, om = esu_on_background(x, th)
    cx, sx = np.cos(x)[:, None], np.sin(x)[:, None]
    om_1 = om[1]

    def wanted(k):
        return (target_modes is None) or (k in target_modes)

    GI1, B1, G1, G1_tr, phi1 = {}, {}, {}, {}, {}
    for (w, m), H in H1_dict.items():
        gi = -np.einsum("acxy,cdxy,dbxy->abxy", eta, H, eta)
        dH = covd_cov2_cp(H, 3, w, m, D_x, D_th, x, th, om)
        b = 0.5 * (np.transpose(dH, (1, 0, 2, 3, 4)) + np.transpose(dH, (1, 2, 0, 3, 4)) - dH)
        g = np.einsum("adxy,dbcxy->abcxy", eta, b)
        gtr = np.einsum("aacxy->cxy", g)
        p1 = (
            -(cx ** 2 + 3.0 * (sx ** 2)) * gi[1, 1]
            + sx * cx * np.einsum("dexy,dexy->xy", gi, om_1)
            + sx * np.einsum("dexy,dexy->xy", eta, g[1])
        )
        GI1[(w, m)], B1[(w, m)], G1[(w, m)], G1_tr[(w, m)], phi1[(w, m)] = gi, b, g, gtr, p1

    GI2, B2, G2 = {}, {}, {}
    for (w, m), H in H2_dict.items():
        _add_dict(GI2, (w, m), -np.einsum("acxy,cdxy,dbxy->abxy", eta, H, eta))
        dH = covd_cov2_cp(H, 2, w, m, D_x, D_th, x, th, om)
        B2[(w, m)] = 0.5 * (np.transpose(dH, (1, 0, 2, 3, 4)) + np.transpose(dH, (1, 2, 0, 3, 4)) - dH)
        _add_dict(G2, (w, m), np.einsum("adxy,dbcxy->abcxy", eta, B2[(w, m)]))
    c4_b = (cx ** 4)[None, None, :, :]
    c4_g = (cx ** 4)[None, None, None, :, :]
    for (w1, m1), h1 in H1_dict.items():
        for (w2, m2), gi1 in GI1.items():
            _add_dict(GI2, (w1 + w2, m1 + m2), -c4_b * np.einsum("acxy,cdxy,dbxy->abxy", eta, h1, gi1))
    for (w1, m1), gi1 in GI1.items():
        for (w2, m2), b1 in B1.items():
            _add_dict(G2, (w1 + w2, m1 + m2), c4_g * np.einsum("adxy,dbcxy->abcxy", gi1, b1))
    GI2, G2 = _prune(GI2), _prune(G2)
    G2_tr = {k: np.einsum("aacxy->cxy", v) for k, v in G2.items()}

    phi2 = {}
    for (w, m), gi2 in GI2.items():
        _add_dict(phi2, (w, m), -(cx ** 2 + 3.0 * (sx ** 2)) * gi2[1, 1] + sx * cx * np.einsum("dexy,dexy->xy", gi2, om_1))
    for (w, m), g2 in G2.items():
        _add_dict(phi2, (w, m), sx * np.einsum("dexy,dexy->xy", eta, g2[1]))
    for (w1, m1), gi1 in GI1.items():
        for (w2, m2), g1 in G1.items():
            _add_dict(phi2, (w1 + w2, m1 + m2), (sx * (cx ** 4)) * np.einsum("dexy,dexy->xy", gi1, g1[1]))
    phi2 = _prune(phi2)

    GI3, G3 = {}, {}
    for (w1, m1), h1 in H1_dict.items():
        for (w2, m2), gi2 in GI2.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(GI3, k, -np.einsum("acxy,cdxy,dbxy->abxy", eta, h1, gi2))
    for (w1, m1), h2 in H2_dict.items():
        for (w2, m2), gi1 in GI1.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(GI3, k, -np.einsum("acxy,cdxy,dbxy->abxy", eta, h2, gi1))
    for (w1, m1), gi1 in GI1.items():
        for (w2, m2), b2 in B2.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(G3, k, np.einsum("adxy,dbcxy->abcxy", gi1, b2))
    for (w1, m1), gi2 in GI2.items():
        for (w2, m2), b1 in B1.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(G3, k, np.einsum("adxy,dbcxy->abcxy", gi2, b1))
    GI3, G3 = _prune(GI3), _prune(G3)
    G3_tr = {k: np.einsum("aacxy->cxy", v) for k, v in G3.items()}

    E3 = {}
    for (w, m), g3 in G3.items():
        _add_dict(E3, (w, m), div_gam_cp(g3, 4, w, m, D_x, D_th, x, th, om))
        _add_dict(E3, (w, m), 2.0 * sx[None, None, :, :] * g3[1])
    for (w, m), v3 in G3_tr.items():
        dv3 = covd_cov1_cp(v3, 4, w, m, D_x, D_th, x, th, om)
        _add_dict(E3, (w, m), -np.transpose(dv3, (1, 0, 2, 3)))
    for (w1, m1), v1 in G1_tr.items():
        for (w2, m2), g2 in G2.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(E3, k, np.einsum("dxy,dbcxy->bcxy", v1, g2))
    for (w1, m1), v2 in G2_tr.items():
        for (w2, m2), g1 in G1.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(E3, k, np.einsum("dxy,dbcxy->bcxy", v2, g1))
    for (w1, m1), g1 in G1.items():
        for (w2, m2), g2 in G2.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(E3, k, -np.einsum("abdxy,dacxy->bcxy", g1, g2) - np.einsum("abdxy,dacxy->bcxy", g2, g1))
    for (w1, m1), h1 in H1_dict.items():
        for (w2, m2), p2 in phi2.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(E3, k, h1 * p2[None, None, :, :])
    for (w1, m1), h2 in H2_dict.items():
        for (w2, m2), p1 in phi1.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(E3, k, h2 * p1[None, None, :, :])
    phi3 = {}
    for (w, m), gi3 in GI3.items():
        _add_dict(phi3, (w, m), -(cx ** 2 + 3.0 * (sx ** 2)) * gi3[1, 1] + sx * cx * np.einsum("dexy,dexy->xy", gi3, om_1))
    for (w, m), g3 in G3.items():
        _add_dict(phi3, (w, m), sx * np.einsum("dexy,dexy->xy", eta, g3[1]))
    for (w1, m1), gi1 in GI1.items():
        for (w2, m2), g2 in G2.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(phi3, k, sx * np.einsum("dexy,dexy->xy", gi1, g2[1]))
    for (w1, m1), gi2 in GI2.items():
        for (w2, m2), g1 in G1.items():
            k = (w1 + w2, m1 + m2)
            if wanted(k):
                _add_dict(phi3, k, sx * np.einsum("dexy,dexy->xy", gi2, g1[1]))
    for (w, m), p3 in phi3.items():
        _add_dict(E3, (w, m), eta * p3[None, None, :, :])
    return {k: -v for k, v in _prune(E3).items()}


def polar_master_rhs_factored(pol_cp, p, l, x, D_x):
    S00, S01, S11, S0_E, S1_E, Sp, Sm_on = pol_cp
    s, c = np.sin(x), np.cos(x)
    lam_f = (l - 1) * l * (l + 1) * (l + 2)
    return (c ** (p - 3)) * (
        (4.0 / lam_f) * (
            s * (S11 - S00)
            + s * ((l - 1) * (l + 2) * (c ** 2) - 2.0 + 2.0 * p * (s ** 2)) * Sp
            - 2.0 * (s ** 2) * c * (D_x @ Sp)
            - 2.0 * l * (l + 1) * s * c * S1_E
        )
        + 4.0 * s * (c ** 2) * Sm_on
    )


def axial_master_rhs_factored(ax_cp, p, l, x, D_x):
    _, S1_B, SB2_on = ax_cp
    s, c = np.sin(x), np.cos(x)
    return (c ** (p - 2)) * (-2.0 * c * S1_B + 2.0 * s * (c * (D_x @ SB2_on) - p * s * SB2_on))


def build_H1_minimal_twist(l, x, th):
    Nx, Nth = len(x), len(th)
    cx, sx = np.cos(x), np.sin(x)
    w = l + 1
    H = tensor_harmonics_smooth(l, l, th)
    H1 = np.zeros((4, 4, Nx, Nth), dtype=np.complex128)
    pref = (l + 1) * (l + 2)
    c1 = -0.25 * pref
    c0 = 1j * pref * (l - 3) / 12.0
    c2_k = c1 / 3.0
    h00 = (0.5 * pref - 2j * w * c0 * (sx ** 2)) * (sx ** l)
    h11 = -0.5 * l * pref * (sx ** l)
    h01 = c0 * (l + 5) * (sx ** (l + 1)) * cx
    h0_E = (c0 - 1j * w * c2_k) * (sx ** (l + 1))
    h1_E = c2_k * (l + 3) * (sx ** l) * cx
    hL = -l * (l + 1) * c2_k * (sx ** l)
    hT = 2.0 * c2_k * (sx ** l)
    H1[0, 0] = np.outer(h00, H["Y"])
    H1[1, 1] = np.outer(h11, H["Y"])
    H1[0, 1] = H1[1, 0] = np.outer(h01, H["Y"])
    H1[0, 2] = H1[2, 0] = np.outer(h0_E, H["E_2"])
    H1[0, 3] = H1[3, 0] = np.outer(h0_E, H["E_3"])
    H1[1, 2] = H1[2, 1] = np.outer(h1_E, H["E_2"])
    H1[1, 3] = H1[3, 1] = np.outer(h1_E, H["E_3"])
    H1[2, 2] = np.outer(hL, H["Y"]) + np.outer(hT, H["TE_22"])
    H1[3, 3] = np.outer(hL, H["Y"]) + np.outer(hT, H["TE_33"])
    H1[2, 3] = H1[3, 2] = np.outer(hT, H["TE_23"])
    return H1


def reconstruct_H2_polar_l0(pol_c4, w, x, th, x_lob, D_lob, M_g2l, M_l2g):
    S00, S01, S11, _, _, Sp, _ = pol_c4
    s, c = np.sin(x), np.cos(x)
    s_l, c_l = np.sin(x_lob), np.cos(x_lob)
    f = S00 + S11
    if abs(w) < 1e-12:
        g0_lob = M_g2l @ ((c ** 2) * (0.5 * f + Sp))
        b0_lob = np.linalg.solve(s_l[:, None] * D_lob + np.diag(3.0 * c_l), g0_lob)
        H11 = c * (s ** 2) * (M_l2g @ b0_lob)
        M_tot = np.real((1.0 / np.sqrt(4.0 * np.pi)) * 0.5 * b0_lob[-1])
    else:
        H11 = s * (c ** 3) * S01 / (-1j * w)
        M_tot = 0.0
    Z_lob = np.linalg.solve(c_l[:, None] * D_lob - np.diag(6.0 * s_l), s_l * (M_g2l @ f))
    H00 = H11 - (c ** 4) * (M_l2g @ Z_lob)
    H0 = tensor_harmonics_smooth(0, 0, th)
    H2 = np.zeros((4, 4, len(x), len(th)), dtype=np.complex128)
    H2[0, 0] = np.outer(H00, H0["Y"])
    H2[1, 1] = np.outer(H11, H0["Y"])
    return H2, M_tot


def reconstruct_H2_polar_l1(pol_c4, m, w, x, th, x_lob, D_lob, M_g2l, M_l2g):
    S00, S01, S11, S0_E, S1_E, Sp, _ = pol_c4
    s, c = np.sin(x), np.cos(x)
    s_l, c_l = np.sin(x_lob), np.cos(x_lob)
    a = M_l2g @ np.linalg.solve(s_l[:, None] * D_lob + np.diag(3.0 * c_l), M_g2l @ ((c ** 2) * (c * S01 + 2.0 * S0_E)))
    b = M_l2g @ np.linalg.solve(s_l[:, None] * D_lob + np.diag(4.0 * c_l), M_g2l @ ((c ** 2) * (0.5 * (S00 + S11) + Sp)))
    H01 = (s ** 2) * a
    H11 = c * (s ** 2) * b
    g1 = 2.0 * (c ** 2) * S1_E - 1j * w * s * a - (1.0 + s ** 2) * b
    W1 = M_l2g @ np.linalg.solve(c_l[:, None] * D_lob - np.diag(3.0 * s_l), M_g2l @ g1)
    H00 = s * c * W1
    H1 = tensor_harmonics_smooth(1, m, th)
    H2 = np.zeros((4, 4, len(x), len(th)), dtype=np.complex128)
    H2[0, 0] = np.outer(H00, H1["Y"])
    H2[0, 1] = H2[1, 0] = np.outer(H01, H1["Y"])
    H2[1, 1] = np.outer(H11, H1["Y"])
    return H2


def reconstruct_H2_static_axial(ax_c4, l, m, x, th, x_lob, D_lob, M_g2l, M_l2g):
    S0_B = ax_c4[0]
    N_l = len(x_lob) - 1
    S_lob = M_g2l @ S0_B
    D2 = D_lob @ D_lob
    s_l, c_l = np.sin(x_lob), np.cos(x_lob)
    L_mat = (
        ((s_l ** 2) * c_l)[:, None] * D2
        + (2.0 * s_l * (1.0 - 3.0 * (s_l ** 2)))[:, None] * D_lob
        - np.diag(c_l * (l * (l + 1) + 8.0 * (s_l ** 2)))
    )
    rhs = 2.0 * (s_l ** 2) * (c_l ** 2) * S_lob
    L_mat[0, :] = 0.0
    L_mat[0, 0] = 1.0
    rhs[0] = 0.0
    L_mat[N_l, :] = D_lob[N_l, :]
    rhs[N_l] = 0.0
    w_lob = np.linalg.solve(L_mat, rhs)
    J_val = np.real(0.5 * np.sqrt(3.0 / (4.0 * np.pi)) * w_lob[N_l]) if (l == 1 and m == 0) else 0.0
    H0_B = -np.cos(x) * (M_l2g @ w_lob)
    Hl = tensor_harmonics_smooth(l, m, th)
    H2 = np.zeros((4, 4, len(x), len(th)), dtype=np.complex128)
    H2[0, 2] = H2[2, 0] = np.outer(H0_B, Hl["B_2"])
    H2[0, 3] = H2[3, 0] = np.outer(H0_B, Hl["B_3"])
    return H2, J_val


def reconstruct_H2_polar_lge2(F_p, pol_c4, l, m, w, x, th, D_x, x_lob, D_lob, M_g2l, M_l2g):
    Nx, Nth = len(x), len(th)
    s, c = np.sin(x), np.cos(x)
    c2 = c ** 2
    N_l = len(x_lob) - 1
    s_l, c_l = np.sin(x_lob), np.cos(x_lob)
    D2 = D_lob @ D_lob
    F_lob = M_g2l @ F_p
    L_u = (
        -(s_l ** 2)[:, None] * D2
        - (4.0 * s_l * c_l)[:, None] * D_lob
        + np.diag(l * (l + 1) - 2.0 + (4.0 - w ** 2) * (s_l ** 2))
    )
    rhs_u = F_lob.copy()
    L_u[N_l, :] = D_lob[N_l, :]
    rhs_u[N_l] = 0.0
    u_lob = np.linalg.solve(L_u, rhs_u)
    ddPhi_lob = (l * (l + 1) - (w ** 2) * (s_l ** 2)) * u_lob - F_lob
    q_lob = np.linalg.solve(c_l[:, None] * D_lob - np.diag(s_l), ddPhi_lob)
    dq_lob = D_lob @ q_lob

    u, ddPhi, q, dq = M_l2g @ u_lob, M_l2g @ ddPhi_lob, M_l2g @ q_lob, M_l2g @ dq_lob
    Phi = (s ** 2) * u
    Z1_s = -0.25 * (w ** 2) * s * u - 0.25 * s * ddPhi + (0.5 * (s ** 2) - 1.0) * q
    Z1 = s * Z1_s
    Z0_s = 1j * w * Z1 + 1j * w * ((w ** 2) - 1.0) * Phi / 3.0
    Z0 = s * Z0_s
    dZ1, dZ0 = D_x @ Z1, D_x @ Z0

    S00, S01, S11, S0_E, S1_E, Sp, Sm_on = pol_c4
    lam_f = (l - 1) * l * (l + 1) * (l + 2)
    dSp, dS01 = D_x @ Sp, D_x @ S01
    A_alpha_c2 = -(1.0 / lam_f) * (
        2.0 * (s ** 2) * (S00 - S11)
        - (l - 1) * (l + 2) * (s ** 2) * c2 * (S00 + S11)
        + 4.0 * (s ** 3) * (c * dSp - 4.0 * s * Sp)
        + 4.0 * (s ** 2) * (2.0 * c2 + 1.0) * Sp
        - 4j * w * (s ** 3) * c * S01
    ) - 2.0 * (s ** 2) * c2 * Sm_on
    beta_c2 = (4.0 / lam_f) * (
        l * (l + 1) * (s ** 2) * c * S0_E
        - (s ** 2) * (4.0 - (1.0 + 0.5 * l * (l + 1)) * c2) * S01
        - (s ** 3) * (c * dS01 - 6.0 * s * S01)
    )
    gamma_c2 = -(4.0 / lam_f) * (
        (s ** 2) * S00
        + l * (l + 1) * (s ** 2) * c * S1_E
        + (s ** 2) * (2.0 + (1.0 - 0.5 * l * (l + 1)) * c2) * Sp
        + (s ** 3) * (c * dSp - 4.0 * s * Sp)
    ) + 2.0 * (s ** 2) * c2 * Sm_on

    brack_c = 0.5 * (1.0 + s ** 2) * dq + 1.5 * s * c * q
    H11 = s * brack_c + c * q + A_alpha_c2 + 2.0 * dZ1
    H00 = s * brack_c + c * q + A_alpha_c2 + 4.0 * (s ** 2) * c2 * Sm_on - 2j * w * c * Z0
    H01 = -1j * w * (s * q + Phi) + beta_c2 + c * dZ0 - 3.0 * s * Z0 - 1j * w * Z1
    H0_E = c * Z0_s - 1j * w * (c / 3.0) * Z1
    H1_E = (2.0 * c2 / 3.0) * Z1_s + (c / 3.0) * dZ1
    HL = c * (-0.5 * (w ** 2) * s * u - q) + gamma_c2 - l * (l + 1) * (c / 3.0) * Z1_s
    HT = (2.0 * c / 3.0) * Z1_s

    H = tensor_harmonics_smooth(l, m, th)
    H2 = np.zeros((4, 4, Nx, Nth), dtype=np.complex128)
    H2[0, 0] = np.outer(H00, H["Y"])
    H2[0, 1] = H2[1, 0] = np.outer(H01, H["Y"])
    H2[1, 1] = np.outer(H11, H["Y"])
    H2[0, 2] = H2[2, 0] = np.outer(H0_E, H["E_2"])
    H2[0, 3] = H2[3, 0] = np.outer(H0_E, H["E_3"])
    H2[1, 2] = H2[2, 1] = np.outer(H1_E, H["E_2"])
    H2[1, 3] = H2[3, 1] = np.outer(H1_E, H["E_3"])
    H2[2, 2] = np.outer(HL, H["Y"]) + np.outer(HT, H["TE_22"])
    H2[3, 3] = np.outer(HL, H["Y"]) + np.outer(HT, H["TE_33"])
    H2[2, 3] = H2[3, 2] = np.outer(HT, H["TE_23"])
    return H2


def reconstruct_H2_axial_lge2_dyn(F_a, ax_c4, l, m, w, x, th, x_lob, D_lob, M_g2l, M_l2g):
    _, _, SB2_c4 = ax_c4
    s, c = np.sin(x), np.cos(x)
    c2 = c ** 2
    N_l = len(x_lob) - 1
    s_l, c_l = np.sin(x_lob), np.cos(x_lob)
    D2 = D_lob @ D_lob
    F_lob = M_g2l @ F_a
    L_v = (
        -((s_l ** 2) * c_l)[:, None] * D2
        + (2.0 * s_l * (s_l ** 2 - 2.0 * (c_l ** 2)))[:, None] * D_lob
        + np.diag(c_l * (l * (l + 1) - 2.0 + (9.0 - w ** 2) * (s_l ** 2)))
    )
    rhs_v = F_lob.copy()
    L_v[N_l, :] = D_lob[N_l, :]
    rhs_v[N_l] = 0.0
    v_lob = np.linalg.solve(L_v, rhs_v)
    v, dv = M_l2g @ v_lob, M_l2g @ (D_lob @ v_lob)
    H0_B = -s * ((3.0 * c * v + s * dv + 2.0 * c2 * SB2_c4) / (-1j * w) - 1j * w * c * v / 3.0)
    H1_B = -(1.0 / 3.0) * c * s * dv
    HT_B = -(2.0 / 3.0) * c * v
    Hl = tensor_harmonics_smooth(l, m, th)
    H2 = np.zeros((4, 4, len(x), len(th)), dtype=np.complex128)
    H2[0, 2] = H2[2, 0] = np.outer(H0_B, Hl["B_2"])
    H2[0, 3] = H2[3, 0] = np.outer(H0_B, Hl["B_3"])
    H2[1, 2] = H2[2, 1] = np.outer(H1_B, Hl["B_2"])
    H2[1, 3] = H2[3, 1] = np.outer(H1_B, Hl["B_3"])
    H2[2, 2] = np.outer(HT_B, Hl["TB_22"])
    H2[3, 3] = np.outer(HT_B, Hl["TB_33"])
    H2[2, 3] = H2[3, 2] = np.outer(HT_B, Hl["TB_23"])
    return H2


def setup_grid(Nx, Mth):
    x, D_x, w_x = cheb_gauss_grid(Nx, 0.0, np.pi / 2)
    th, D_th, W_s2 = fourier_theta_grid(Mth)
    x_lob, D_lob = cheb_lobatto_grid(Nx, 0.0, np.pi / 2)
    M_g2l = bary_interp_matrix(x, cheb_gauss_bw(Nx), x_lob)
    M_l2g = bary_interp_matrix(x_lob, cheb_lobatto_bw(Nx), x)
    return dict(x=x, D_x=D_x, w_x=w_x, th=th, D_th=D_th, W_s2=W_s2,
                x_lob=x_lob, D_lob=D_lob, M_g2l=M_g2l, M_l2g=M_l2g)


def solve_multimode(amps, g, target_modes, check_E2=False):
    x, D_x, th, D_th, W_s2 = g["x"], g["D_x"], g["th"], g["D_th"], g["W_s2"]
    x_lob, D_lob, M_g2l, M_l2g = g["x_lob"], g["D_lob"], g["M_g2l"], g["M_l2g"]
    H1_dict = {}
    l_max_1 = max(amps.keys())
    for l, A in amps.items():
        if abs(A) == 0:
            continue
        w = l + 1
        H1_l = A * build_H1_minimal_twist(l, x, th)
        H1_dict[(w, l)] = H1_l
        H1_dict[(-w, -l)] = np.conj(H1_l)
    S2c_dict = compute_S2c_from_H1(H1_dict, D_x, D_th, x, th)
    H2_dict = {}
    M_tot = J_tot = 0.0
    for (w2, m2), S2c in sorted(S2c_dict.items()):
        if w2 < 0 or (w2 == 0 and m2 < 0):
            continue
        H2_m = np.zeros_like(S2c)
        for l in range(abs(m2), 2 * l_max_1 + 1):
            pol_c4, ax_c4 = decompose_source_on_smooth(S2c, l, m2, x, th, W_s2)
            if (l - abs(m2)) % 2 == 0:
                if l == 0:
                    hl, Mv = reconstruct_H2_polar_l0(pol_c4, w2, x, th, x_lob, D_lob, M_g2l, M_l2g)
                    if (w2, m2) == (0, 0):
                        M_tot = Mv
                    H2_m += hl
                elif l == 1:
                    H2_m += reconstruct_H2_polar_l1(pol_c4, m2, w2, x, th, x_lob, D_lob, M_g2l, M_l2g)
                else:
                    F_p = polar_master_rhs_factored(pol_c4, 4, l, x, D_x)
                    if np.max(np.abs(F_p)) > 1e-13:
                        H2_m += reconstruct_H2_polar_lge2(
                            F_p, pol_c4, l, m2, w2, x, th, D_x, x_lob, D_lob, M_g2l, M_l2g
                        )
            else:
                if abs(w2) < 1e-12:
                    if np.max(np.abs(ax_c4[0])) > 1e-13:
                        hl, Jv = reconstruct_H2_static_axial(ax_c4, l, m2, x, th, x_lob, D_lob, M_g2l, M_l2g)
                        if l == 1 and (w2, m2) == (0, 0):
                            J_tot = Jv
                        H2_m += hl
                elif l >= 2:
                    F_a = axial_master_rhs_factored(ax_c4, 4, l, x, D_x)
                    if np.max(np.abs(F_a)) > 1e-13:
                        H2_m += reconstruct_H2_axial_lge2_dyn(
                            F_a, ax_c4, l, m2, w2, x, th, x_lob, D_lob, M_g2l, M_l2g
                        )
        H2_dict[(w2, m2)] = H2_m
        if (w2, m2) != (0, 0):
            H2_dict[(-w2, -m2)] = np.conj(H2_m)

    max_E2 = 0.0
    if check_E2:
        E2 = compute_linear_E_cp(H2_dict, 2, D_x, D_th, x, th)
        c4_b = (np.cos(x) ** 4)[None, None, :, None]
        max_E2 = max(np.max(np.abs((E2[k] - c4_b * S2c_dict[k])[:, :, 4:, :])) for k in S2c_dict)

    S3c_dict = compute_S3c_from_H1_H2(H1_dict, H2_dict, D_x, D_th, x, th, target_modes=target_modes)
    return H1_dict, H2_dict, S3c_dict, M_tot, J_tot, max_E2


def project_M1_coeff(S3c_mode, l_out, g):
    x, D_x, w_x, th, W_s2 = g["x"], g["D_x"], g["w_x"], g["th"], g["W_s2"]
    S3_pol, _ = decompose_source_on_smooth(S3c_mode, l_out, l_out, x, th, W_s2)
    F3 = polar_master_rhs_factored(S3_pol, 3, l_out, x, D_x)
    e0 = np.sin(x) ** (l_out + 1)
    proj = np.dot(w_x, e0 * F3) / np.dot(w_x, e0 * e0)
    return -proj / (2.0 * (l_out + 1))


def project_ppp(S3c_mode, l_ppp, g):
    x, D_x, w_x, th, W_s2 = g["x"], g["D_x"], g["w_x"], g["th"], g["W_s2"]
    S3_pol, _ = decompose_source_on_smooth(S3c_mode, l_ppp, l_ppp, x, th, W_s2)
    F3 = polar_master_rhs_factored(S3_pol, 3, l_ppp, x, D_x)
    e1 = (np.sin(x) ** (l_ppp + 1)) * ((l_ppp + 1) + (l_ppp + 2) * np.cos(2.0 * x))
    return np.dot(w_x, e1 * F3) / np.sqrt(np.dot(w_x, e1 * e1))


def build_aads_gauge_pert(w, m, xi_cp, p_xi, g):
    x, D_x, th, D_th = g["x"], g["D_x"], g["th"], g["D_th"]
    eta, om = esu_on_background(x, th)
    sx = np.sin(x)[None, None, :, None]
    dxi = covd_cov1_cp(xi_cp, p_xi, w, m, D_x, D_th, x, th, om)
    dH2 = dxi + np.transpose(dxi, (1, 0, 2, 3)) + 2.0 * sx * xi_cp[1][None, None, :, :] * eta
    if p_xi > 3:
        dH2 = (np.cos(x) ** (p_xi - 3))[None, None, :, None] * dH2
    return dH2


# =============================================================================
# PART 3: Closed-Form SL(2,R) Spectrum, Rational Clebsch-Gordan & Resonant ODE
# =============================================================================
def lam_rational(j):
    H = 5 + 2 * j
    C2 = H * (H - 1)
    return Fraction(-2, 2 * H - 1) - Fraction(
        64 * (2 * H - 1) * ((C2 + 3) ** 2),
        C2 * (C2 - 2) * (C2 - 6) * (C2 - 12),
    )


def lam_float(j):
    H = 5.0 + 2.0 * j
    C2 = H * (H - 1.0)
    return -2.0 / (2.0 * H - 1.0) - 64.0 * (2.0 * H - 1.0) * ((C2 + 3.0) ** 2) / (
        C2 * (C2 - 2.0) * (C2 - 6.0) * (C2 - 12.0)
    )


def norm2_single(n):
    return Fraction(math.factorial(n) * math.factorial(n + 4), 24)


def M_closed(l):
    return Fraction(
        (l - 1) * l * ((l + 1) ** 3) * (l + 2) * math.factorial(2 * l + 2),
        64 * (4 ** (l + 1)) * (math.factorial(l + 1) ** 2),
    )


def cg_unnorm_vec(j, k):
    N0 = 2 * j
    c = [Fraction(0)] * (N0 + 1)
    c[0] = Fraction(1)
    for p in range(N0):
        c[p + 1] = -Fraction((N0 - p) * (N0 - p + 4), (p + 1) * (p + 5)) * c[p]
    v = c
    for _ in range(k):
        M = len(v)
        nv = [Fraction(0)] * (M + 1)
        for p in range(M):
            nv[p] += v[p]
            nv[p + 1] += v[p]
        v = nv
    return v


def cg_C_rational(a, b, c, d):
    """Return (R, S) Fractions with C[a+2, b+2; c+2, d+2] = R * sqrt(S)."""
    assert a + b == c + d
    N = a + b
    total = Fraction(0)
    for j in range(N // 2 + 1):
        k = N - 2 * j
        v = cg_unnorm_vec(j, k)
        n2 = sum((v[p] ** 2) * norm2_single(p) * norm2_single(N - p) for p in range(N + 1))
        total += lam_rational(j) * v[a] * v[c] / n2
    S = norm2_single(a) * norm2_single(b) * norm2_single(c) * norm2_single(d)
    return total, S


def build_K_full_level(N, two_h=5):
    m = N // 2 + 1
    if N == 0:
        return np.array([[lam_float(0)]])
    def c_n(n):
        return math.sqrt((n + 1) * (n + two_h)) if n >= 0 else 0.0
    a_col = np.zeros(m)
    b_col = np.zeros(m)
    for p in range(m):
        q = N - p
        if p == q:
            a_col[p] = math.sqrt(2.0) * c_n(p - 1)
        else:
            if p > 0:
                a_col[p] = c_n(p - 1)
            b_col[p] = (math.sqrt(2.0) if q == p + 1 else 1.0) * c_n(q - 1)
    L0 = two_h + N
    diag = L0 * (L0 - 1.0) - (a_col ** 2 + b_col ** 2)
    off = -(b_col[:-1] * a_col[1:])
    evals, U = eigh_tridiagonal(diag, off)
    expected = np.array([(two_h + 2 * j) * (two_h + 2 * j - 1) for j in range(m)], dtype=float)
    assert np.allclose(evals, expected, atol=1e-9)
    lams = np.array([lam_float(j) for j in range(m)])
    return (U * lams[None, :]) @ U.T


def build_resonant_ode(M):
    K_blocks, p_starts = [], []
    for N in range(2 * M - 1):
        K_full = build_K_full_level(N)
        p0 = max(0, N - (M - 1))
        K_blocks.append(K_full[p0:, p0:].copy())
        p_starts.append(p0)
    sqrt2 = math.sqrt(2.0)
    inv_sqrt2 = 1.0 / sqrt2

    def rhs_c(a):
        out = np.zeros(M, dtype=np.complex128)
        for N in range(2 * M - 1):
            p0 = p_starts[N]
            ps = np.arange(p0, N // 2 + 1)
            qs = N - ps
            psi = a[ps] * a[qs]
            if ps[-1] == qs[-1]:
                psi[:-1] *= sqrt2
            else:
                psi *= sqrt2
            y = K_blocks[N] @ psi
            if ps[-1] == qs[-1]:
                if len(ps) > 1:
                    out[ps[:-1]] += inv_sqrt2 * np.conj(a[qs[:-1]]) * y[:-1]
                    out[qs[:-1]] += inv_sqrt2 * np.conj(a[ps[:-1]]) * y[:-1]
                out[ps[-1]] += np.conj(a[ps[-1]]) * y[-1]
            else:
                out[ps] += inv_sqrt2 * np.conj(a[qs]) * y
                out[qs] += inv_sqrt2 * np.conj(a[ps]) * y
        return -1j * out

    def inv_fn(a):
        ns = np.arange(M, dtype=float)
        abs2 = np.abs(a) ** 2
        N_tot = float(np.sum(abs2))
        J_tot = float(np.sum((ns + 2.0) * abs2))
        E_tot = J_tot + N_tot
        c_n = np.sqrt((ns[:-1] + 1.0) * (ns[:-1] + 5.0))
        Z = complex(np.sum(c_n * np.conj(a[1:]) * a[:-1]))
        H_val = 0.0
        for N in range(2 * M - 1):
            p0 = p_starts[N]
            ps = np.arange(p0, N // 2 + 1)
            qs = N - ps
            psi = a[ps] * a[qs]
            if ps[-1] == qs[-1]:
                psi[:-1] *= sqrt2
            else:
                psi *= sqrt2
            H_val += 0.5 * float(np.real(np.vdot(psi, K_blocks[N] @ psi)))
        return N_tot, J_tot, E_tot, Z, H_val

    return rhs_c, inv_fn


# =============================================================================
# PART 4: Master Verification Runner
# =============================================================================
def main():
    t_start = time.time()
    checks_passed = 0

    def ok(msg):
        nonlocal checks_passed
        checks_passed += 1
        print(f"  [PASS #{checks_passed:02d}] {msg}")

    # -------------------------------------------------------------------------
    print("=== SUITE 1: Theorems 1 & 2 (Central Inversion, Twist Bounds, SL(2,R) Branching) ===")
    # 1a. Central inversion I = -I_5 eigenvalue is -1 for all polar & axial modes
    for l in range(2, 21):
        for p in range(0, 11):
            w_pol = l + 1 + 2 * p
            I_pol = ((-1) ** w_pol) * ((-1) ** l)
            assert I_pol == -1
            w_ax = l + 2 + 2 * p
            I_ax = ((-1) ** w_ax) * ((-1) ** (l + 1))
            assert I_ax == -1
    ok("Theorem 1: Central inversion eigenvalue I = -1 verified for all polar & axial modes (l=2..20, p=0..10)")

    # 1b. Twist T = w - m >= 1; T=1 uniquely M_1; T=3 even parity dim == (0,1,2,3,3,...)
    t1_modes = []
    for l in range(2, 40):
        for m in range(-l, l + 1):
            for p in range(0, 10):
                T_pol = (l + 1 + 2 * p) - m
                T_ax = (l + 2 + 2 * p) - m
                assert T_pol >= 1 and T_ax >= 2
                if T_pol == 1:
                    assert l == m and p == 0
                    t1_modes.append(l)
    assert t1_modes == list(range(2, 40))
    ok("Theorem 2a: Twist T = w - m >= 1 with T=1 iff (l, m=l, p=0)_s (l >= 2)")

    # Mode count of V_{T=3}^{even} at each m (L_0 = m + 3/2)
    for m in range(-5, 35):
        cnt = 0
        for l in range(max(2, abs(m)), abs(m) + 10):
            for p in range(0, 5):
                if (l + 1 + 2 * p) - m == 3 and (l - m) % 2 == 0:
                    cnt += 1
                if (l + 2 + 2 * p) - m == 3 and (l - m + 1) % 2 == 0:
                    cnt += 1
        expected_dim = 0 if m < 0 else (1 if m == 0 else (2 if m == 1 else 3))
        assert cnt == expected_dim, (m, cnt, expected_dim)
    ok("Theorem 2b: V_{T=3}^{even} = D^+_{3/2} (+) D^+_{5/2} (+) D^+_{7/2} (max lowest weight 7/2 < 15/2 => (+++) = 0)")

    # -------------------------------------------------------------------------
    print("\n=== SUITE 2: Rational Q Verification of lam_j Formula & Dias-Santos (1705.03065) ===")
    # 2a. Verify partial-fraction identity & strict negativity for j=0..100
    for j in range(101):
        H = 5 + 2 * j
        C2 = H * (H - 1)
        f_main = lam_rational(j)
        f_pf = Fraction(1, 2 * H - 1) * (
            Fraction(-2) + Fraction(4, C2) - Fraction(180, C2 - 2)
            + Fraction(900, C2 - 6) - Fraction(980, C2 - 12)
        )
        assert f_main == f_pf and f_main < 0
        if j > 0:
            assert lam_rational(j - 1) < f_main
    ok("lam_j partial-fraction identity, strict negativity, and monotonicity verified over Q for j=0..100")

    # 2b. Rational match with ALL 4 published DHS (1109.1825) & DS (1705.03065) geon shifts
    published_shifts = {
        2: Fraction(-4901, 5670),
        3: Fraction(-74351, 288288),
        4: Fraction(-890231, 7657650),
        6: Fraction(-502800391, 13117860756),
    }
    for l, pub in published_shifts.items():
        n = l - 2
        R, _ = cg_C_rational(n, n, n, n)
        C_ll = R * (norm2_single(n) ** 2)
        dw_ratio = C_ll / Fraction((l + 1) ** 2)
        assert dw_ratio == pub, (l, dw_ratio, pub)
    ok("All 4 published DHS/DS rational geon frequency shifts (l=2, 3, 4, 6) matched identically over Q")

    # 2c. Rational match with BOTH Dias-Santos (1705.03065) Eqs. (925)-(926) secular holographic amplitudes
    R2644, S2644 = cg_C_rational(0, 4, 2, 2)
    R8466, S8466 = cg_C_rational(6, 2, 4, 4)

    def A_sq_rational(l_out, R_c, S_c, l_a, l_b):
        h00 = Fraction((l_out - 1) * l_out * (l_out + 1) * (l_out + 2), 6)
        pref_sq = Fraction(9, 256) * (h00 ** 2) * Fraction(
            math.factorial(2 * l_out + 1) * (l_out + 1),
            (4 ** l_out) * (math.factorial(l_out) ** 2),
        ) / M_closed(l_out)
        return pref_sq * (R_c ** 2) * S_c / Fraction(((l_a + 1) ** 2) * (l_b + 1))

    e4_sq = Fraction(4, 1575) ** 2
    e6_sq = (Fraction(2, 72765) ** 2) * Fraction(2, 15)
    assert A_sq_rational(2, R2644, S2644, 4, 6) == (e4_sq ** 2) * e6_sq * (Fraction(15601838844375, 7072) ** 2)
    assert A_sq_rational(8, R8466, S8466, 6, 4) == e4_sq * (e6_sq ** 2) * (Fraction(1181585584929605625, 162656) ** 2)
    # Cross-shift C[4,6;4,6] = -1124671 / 646646 != 0 (correcting DS Eqs. 909-912)
    R46, _ = cg_C_rational(2, 4, 2, 4)
    C46 = R46 * norm2_single(2) * norm2_single(4)
    assert C46 == Fraction(-1124671, 646646)
    # Equal-energy canonical amplitude vs holographic peak ratio decomposition
    da8_over_da2 = math.sqrt(float(((R8466 ** 2) * S8466) / ((R2644 ** 2) * S2644) * Fraction(5, 7)))
    ratio_holo = math.sqrt(float(A_sq_rational(8, R8466, S8466, 6, 4) / A_sq_rational(2, R2644, S2644, 4, 6)))
    assert abs(da8_over_da2 - 0.89794402) < 1e-6 and abs(ratio_holo - 13.0124465) < 1e-6
    ok(f"DS (1705.03065) Eqs. (925)-(926) matched identically over Q; C[4,6;4,6]={C46}; "
       f"holo ratio={ratio_holo:.4f} vs |da8|/|da2|={da8_over_da2:.5f}, E8/E2={3*da8_over_da2**2:.4f}")

    # 2d. Rational discriminant for l0 = 5 geon instability
    R55, _ = cg_C_rational(3, 3, 3, 3); C55_q = R55 * (norm2_single(3) ** 2)
    R25, _ = cg_C_rational(0, 3, 0, 3); C25_q = R25 * norm2_single(0) * norm2_single(3)
    R85, _ = cg_C_rational(6, 3, 6, 3); C85_q = R85 * norm2_single(6) * norm2_single(3)
    R2855, S2855 = cg_C_rational(0, 6, 3, 3)
    Disc53_q = (2 * C25_q + 2 * C85_q - 2 * C55_q) ** 2 - 4 * (R2855 ** 2) * S2855
    assert Disc53_q == Fraction(-58333267925094959, 1244260716120922500) and Disc53_q < 0
    ok(f"Rational l0=5 geon discriminant Disc(5,3) = {Disc53_q} = {float(Disc53_q):.12f} < 0")

    # -------------------------------------------------------------------------
    print("\n=== SUITE 3: Direct 3+1 Vacuum Einstein PDE Checks (Pole-Free Conformal Palatini) ===")
    g = setup_grid(Nx=56, Mth=64)
    x, th = g["x"], g["th"]

    # 3a. Single modes l = 2, 3, 4, 5, 6: E1, E2, M_l, E/J, C_ll, and (+++) vanishing
    M_unit = {}
    C_diag = {}
    for l in [2, 3, 4, 5, 6]:
        w = l + 1
        H1_p = build_H1_minimal_twist(l, x, th)
        E1 = compute_linear_E_cp({(w, l): H1_p}, 3, g["D_x"], g["D_th"], x, th)
        res1 = max((np.max(np.abs(v[:, :, 4:, :])) for v in E1.values()), default=0.0)
        assert res1 < 1e-9, (l, res1)
        targets = {(w, l)} if l > 4 else {(w, l), (3 * w, 3 * l)}
        _, _, S3c, Mv, Jv, maxE2 = solve_multimode({l: 1.0}, g, target_modes=targets, check_E2=(l <= 3))
        if l <= 3:
            assert maxE2 < 1e-4, (l, maxE2)
        M_ex = float(M_closed(l))
        assert abs(Mv - M_ex) / M_ex < 1e-12
        assert abs(Mv / Jv - (l + 1) / l) < 1e-12
        C_pde = float(np.real(project_M1_coeff(S3c[(w, l)], l, g))) / (Mv / (np.pi * w))
        n = l - 2
        R_q, _ = cg_C_rational(n, n, n, n)
        C_q = float(R_q * (norm2_single(n) ** 2))
        assert abs(C_pde - C_q) / abs(C_q) < 1e-10, (l, C_pde, C_q)
        if l <= 4:
            ppp = abs(project_ppp(S3c[(3 * w, 3 * l)], 3 * l, g))
            assert ppp < 1e-12, (l, ppp)
        M_unit[l] = Mv
        C_diag[l] = C_pde
    ok("Direct 3+1 PDE single modes l=2..6: |E1|<1e-9, |E2|<1e-4, M_l & E/J <1e-12, C_ll <1e-10, (+++) <1e-12")

    # 3b. Out-of-sample single mode l = 15 (j = 13) on higher grid!
    g_hi = setup_grid(Nx=88, Mth=100)
    _, _, S3_15, M15, J15, _ = solve_multimode({15: 1.0}, g_hi, target_modes={(16, 15)}, check_E2=False)
    C15_pde = float(np.real(project_M1_coeff(S3_15[(16, 15)], 15, g_hi))) / (M15 / (np.pi * 16))
    K30 = build_K_full_level(26)
    C15_formula = K30[13, 13]
    rel15 = abs(C15_pde - C15_formula) / abs(C15_formula)
    assert rel15 < 1e-9 and abs(M15 - float(M_closed(15))) / M15 < 1e-12
    ok(f"Out-of-sample 3+1 PDE check at l=15 (j=13): C_PDE={C15_pde:.12f}, formula={C15_formula:.12f}, rel_err={rel15:.2e}")

    # 3c. Mixed-triple (+++) vanishing: (2,2,3)->(7,7,1) and (2,3,3)->(8,8,1)
    _, _, S3_23_ppp, _, _, maxE2_23 = solve_multimode({2: 1.0, 3: 1.0}, g, target_modes={(10, 7), (11, 8)}, check_E2=True)
    ppp_223 = abs(project_ppp(S3_23_ppp[(10, 7)], 7, g))
    ppp_233 = abs(project_ppp(S3_23_ppp[(11, 8)], 8, g))
    assert maxE2_23 < 1e-4 and ppp_223 < 1e-12 and ppp_233 < 1e-12
    ok(f"Mixed-triple (+++) vanishing & l=1 polar / dyn-axial PDE check: |E2|={maxE2_23:.2e}, "
       f"(2,2,3)={ppp_223:.2e}, (2,3,3)={ppp_233:.2e}")

    # 3d. Gauge invariance of C[2,2;2,2] under smooth aAdS O(eps^2) diffeomorphism
    H1_2, H2_2, S3_2_orig, _, _, _ = solve_multimode({2: 1.0}, g, target_modes={(3, 2)})
    R2_orig = project_M1_coeff(S3_2_orig[(3, 2)], 2, g)
    sx, cx = np.sin(x), np.cos(x)
    sth, cth = np.sin(th), np.cos(th)
    xi_64 = np.zeros((4, len(x), len(th)), dtype=np.complex128)
    xi_64[0] = np.outer((sx ** 4) * cx, sth ** 4)
    xi_64[1] = np.outer(sx ** 5, sth ** 4)
    xi_64[2] = np.outer((sx ** 5) * cx, (sth ** 3) * cth)
    xi_64[3] = 1j * np.outer((sx ** 5) * cx, sth ** 3)
    dH2_64 = build_aads_gauge_pert(6, 4, xi_64, 4, g)
    E_g64 = compute_linear_E_cp({(6, 4): dH2_64}, 2, g["D_x"], g["D_th"], x, th)
    res_g64 = max((np.max(np.abs(v[:, :, 4:, :])) for v in E_g64.values()), default=0.0)
    H2_2_mod = dict(H2_2)
    H2_2_mod[(6, 4)] = H2_2[(6, 4)] + 3.0 * dH2_64
    H2_2_mod[(-6, -4)] = np.conj(H2_2_mod[(6, 4)])
    S3_2_mod = compute_S3c_from_H1_H2(H1_2, H2_2_mod, g["D_x"], g["D_th"], x, th, target_modes={(3, 2)})
    R2_mod = project_M1_coeff(S3_2_mod[(3, 2)], 2, g)
    rel_gauge = abs(R2_mod - R2_orig) / abs(R2_orig)
    assert res_g64 < 1e-7 and rel_gauge < 1e-12
    ok(f"Gauge invariance of C[2,2;2,2]: |Delta_L(dH2)|={res_g64:.2e}, |dC/C|={rel_gauge:.2e}")

    # 3e. Direct 3+1 PDE verification of off-diagonal pairs (2,3), (4,6), (2,5), (5,8) & 4-mode quartet (2,7;4,5)
    def nf(l):
        return math.sqrt(float(M_closed(l)) / (np.pi * (l + 1)))

    def C_sl2_float(l1, l2, l3, l4):
        a, b, c, d = l1 - 2, l2 - 2, l3 - 2, l4 - 2
        K = build_K_full_level(a + b)
        m1 = 1.0 if a == b else 2.0
        m2 = 1.0 if c == d else 2.0
        return K[min(a, b), min(c, d)] / math.sqrt(m1 * m2)

    # Pair (2, 3) -> C[2,3;2,3] = 0.5*C[2,2;2,2] and C[4,2;3,3]
    _, _, S3_23, _, _, _ = solve_multimode({2: 1.0 / nf(2), 3: 1.0 / nf(3)}, g, target_modes={(3, 2), (4, 3), (5, 4)})
    C23_a = 0.5 * (nf(2) * project_M1_coeff(S3_23[(3, 2)], 2, g) - C_sl2_float(2, 2, 2, 2)).real
    C23_b = 0.5 * (nf(3) * project_M1_coeff(S3_23[(4, 3)], 3, g) - C_sl2_float(3, 3, 3, 3)).real
    C4233 = (nf(4) * project_M1_coeff(S3_23[(5, 4)], 4, g)).real
    assert abs(C23_a - C23_b) / abs(C23_a) < 1e-10
    assert abs(C23_a - C_sl2_float(2, 3, 2, 3)) / abs(C23_a) < 1e-10
    assert abs(C4233 - C_sl2_float(4, 2, 3, 3)) / abs(C4233) < 1e-10
    ok(f"Pair (2,3) 3+1 PDE vs SL(2,R): C[2,3;2,3]={C23_a:.12f}, C[4,2;3,3]={C4233:.12f} (<1e-10)")

    # Pair (4, 6) -> C[4,6;4,6] != 0, C[2,6;4,4], C[8,4;6,6]
    g64 = setup_grid(Nx=64, Mth=72)
    _, _, S3_46, _, _, _ = solve_multimode({4: 1.0 / nf(4), 6: 1.0 / nf(6)}, g64, target_modes={(5, 4), (7, 6), (3, 2), (9, 8)})
    C46_a = 0.5 * (nf(4) * project_M1_coeff(S3_46[(5, 4)], 4, g64) - C_sl2_float(4, 4, 4, 4)).real
    C46_b = 0.5 * (nf(6) * project_M1_coeff(S3_46[(7, 6)], 6, g64) - C_sl2_float(6, 6, 6, 6)).real
    C2644 = (nf(2) * project_M1_coeff(S3_46[(3, 2)], 2, g64)).real
    C8466 = (nf(8) * project_M1_coeff(S3_46[(9, 8)], 8, g64)).real
    assert abs(C46_a - C46_b) / abs(C46_a) < 1e-10
    assert abs(C46_a - float(C46)) / abs(C46_a) < 1e-10
    assert abs(C2644 - C_sl2_float(2, 6, 4, 4)) / abs(C2644) < 1e-10
    assert abs(C8466 - C_sl2_float(8, 4, 6, 6)) / abs(C8466) < 1e-10
    ok(f"Pair (4,6) 3+1 PDE vs SL(2,R): C[4,6;4,6]={C46_a:.12f} != 0, C[2,6;4,4]={C2644:.12f}, C[8,4;6,6]={C8466:.12f} (<1e-10)")

    # Pairs (2, 5) & (5, 8) -> direct 3+1 PDE verification of l0 = 5 geon exponential instability!
    _, _, S3_25, _, _, _ = solve_multimode({2: 1.0 / nf(2), 5: 1.0 / nf(5)}, g64, target_modes={(3, 2), (6, 5), (9, 8)})
    _, _, S3_58, _, _, _ = solve_multimode({5: 1.0 / nf(5), 8: 1.0 / nf(8)}, g64, target_modes={(6, 5), (9, 8), (3, 2)})
    C25_p = 0.5 * (nf(2) * project_M1_coeff(S3_25[(3, 2)], 2, g64) - C_sl2_float(2, 2, 2, 2)).real
    C85_p = 0.5 * (nf(8) * project_M1_coeff(S3_58[(9, 8)], 8, g64) - C_sl2_float(8, 8, 8, 8)).real
    C8255_p = (nf(8) * project_M1_coeff(S3_25[(9, 8)], 8, g64)).real
    C2855_p = (nf(2) * project_M1_coeff(S3_58[(3, 2)], 2, g64)).real
    assert abs(C8255_p - C2855_p) / abs(C8255_p) < 1e-9
    disc53_pde = (2 * C25_p + 2 * C85_p - 2 * C_diag[5]) ** 2 - 4 * (0.5 * (C8255_p + C2855_p)) ** 2
    assert disc53_pde < -0.0468 and abs(disc53_pde - float(Disc53_q)) / abs(float(Disc53_q)) < 1e-8
    ok(f"Direct 3+1 PDE confirmation of l0=5 geon instability: Disc_PDE={disc53_pde:.12f} (gamma={0.5*math.sqrt(-disc53_pde):.10f})")

    # 4-distinct-mode quartet (2, 7; 4, 5)
    _, _, S3_457, _, _, _ = solve_multimode({4: 1.0 / nf(4), 5: 1.0 / nf(5), 7: 1.0 / nf(7)}, g64, target_modes={(3, 2)})
    C2745_p = 0.5 * (nf(2) * project_M1_coeff(S3_457[(3, 2)], 2, g64)).real
    C2745_s = C_sl2_float(2, 7, 4, 5)
    assert abs(C2745_p - C2745_s) / abs(C2745_s) < 1e-9
    ok(f"4-distinct-mode quartet C[2,7;4,5]: PDE={C2745_p:.12f}, SL(2,R)={C2745_s:.12f} (rel_err={abs(C2745_p-C2745_s)/abs(C2745_s):.2e})")

    # -------------------------------------------------------------------------
    print("\n=== SUITE 4: Geon Stability Dichotomy, Coherent-State Orbit & Dual-Cascade ODE ===")
    # 4a. k=1 boost zero-mode identity D_- D_+ == G^2 & sharp threshold l0 = 5 across l0 = 2..60
    K_cache = {}
    def C_fast(l1, l2, l3, l4):
        a, b, c, d = l1 - 2, l2 - 2, l3 - 2, l4 - 2
        N = a + b
        if N not in K_cache:
            K_cache[N] = build_K_full_level(N)
        m1 = 1.0 if a == b else 2.0
        m2 = 1.0 if c == d else 2.0
        return K_cache[N][min(a, b), min(c, d)] / math.sqrt(m1 * m2)

    max_k1_det = 0.0
    for l0 in range(2, 61):
        C0 = C_fast(l0, l0, l0, l0)
        n_unst = 0
        best_g = 0.0
        best_k = 0
        for k in range(1, l0 - 1):
            Dm = 2.0 * C_fast(l0 - k, l0, l0 - k, l0) - C0
            Dp = 2.0 * C_fast(l0 + k, l0, l0 + k, l0) - C0
            G = C_fast(l0 - k, l0 + k, l0, l0)
            if k == 1:
                max_k1_det = max(max_k1_det, abs(Dm * Dp - G * G))
            disc = (Dm + Dp) ** 2 - 4.0 * G * G
            if disc < -1e-11:
                n_unst += 1
                gm = 0.5 * math.sqrt(-disc)
                if gm > best_g:
                    best_g, best_k = gm, k
        if l0 <= 4:
            assert n_unst == 0
        else:
            assert n_unst >= 1
        if l0 == 6:
            assert abs(best_g - 0.23992398) < 1e-6 and best_k == 4
        if l0 == 60:
            assert best_k == 40 and abs(l0 * best_g - 1.8094) < 1e-3
    assert max_k1_det < 1e-12
    ok(f"Geon stability l0=2..60: k=1 boost zero-mode |D-D+-G^2|={max_k1_det:.2e}; "
       f"stable l0<=4, unstable all l0>=5 (l0=60 peak k=40, l0*gamma=1.8094)")

    # 4b. Boosted (2,2,0)_s geon coherent-state stationarity & Lyapunov global minimum check
    M_cs = 50
    rhs_cs, inv_cs = build_resonant_ode(M_cs)
    p_boost = 0.25 * np.exp(0.7j)
    b_amp = 0.8
    ns = np.arange(M_cs)
    a_cs = b_amp * np.array([math.sqrt(math.comb(n + 4, 4)) for n in ns]) * (p_boost ** ns)
    N_cs, _, _, _, H_cs = inv_cs(a_cs)
    da_cs = rhs_cs(a_cs)
    # Must satisfy i * da_cs = Omega * a_cs with Omega = lam_0 * N_cs * (1 - |p|^2)^5?
    # Check: N_cs = |b|^2 / (1 - |p|^2)^5, so Omega = lam_0 * |b|^2 / (1 - |p|^2)^5 = lam_0 * N_cs !!
    # Wait: check H_cs == 0.5 * lam_0 * N_cs^2!
    Omega_cs = lam_float(0) * N_cs
    res_cs = np.max(np.abs(1j * da_cs[:35] - Omega_cs * a_cs[:35])) / np.max(np.abs(Omega_cs * a_cs))
    rel_Hmin = abs(H_cs - 0.5 * lam_float(0) * (N_cs ** 2)) / abs(H_cs)
    assert res_cs < 1e-11 and rel_Hmin < 1e-12
    ok(f"Boosted (2,2,0)_s coherent-state orbit: |i da/dt - W a|/|W a|={res_cs:.2e}, "
       f"H_res/(0.5*lam_0*N^2) - 1 = {rel_Hmin:.2e}")

    # 4c. Nonlinear ODE integrations:
    #     (i) Unstable l0=6 geon vs stable l0=4 geon
    #     (ii) DS (4,4)+(6,6) dual cascade & truncation convergence (M=50 vs M=60)
    def run_ode(a0_dict, M, T_max):
        rhs_c, inv_f = build_resonant_ode(M)
        a0 = np.zeros(M, dtype=np.complex128)
        for l, v in a0_dict.items():
            a0[l - 2] = v
        N0, J0, _, Z0, H0 = inv_f(a0)
        def f_r(t, y):
            a = y[:M] + 1j * y[M:]
            da = rhs_c(a)
            return np.concatenate([da.real, da.imag])
        t_eval = np.linspace(0.0, T_max, 201)
        sol = solve_ivp(f_r, (0.0, T_max), np.concatenate([a0.real, a0.imag]),
                        method="DOP853", t_eval=t_eval, rtol=1e-10, atol=1e-12)
        assert sol.success
        a_end = sol.y[:M, -1] + 1j * sol.y[M:, -1]
        Nt, Jt, _, Zt, Ht = inv_f(a_end)
        ws = np.arange(3, M + 3, dtype=float)
        H2 = np.array([np.sum((ws ** 4) * (np.abs(sol.y[:M, i] + 1j * sol.y[M:, i]) ** 2)) for i in range(len(t_eval))])
        H3 = np.array([np.sum((ws ** 6) * (np.abs(sol.y[:M, i] + 1j * sol.y[M:, i]) ** 2)) for i in range(len(t_eval))])
        drifts = (abs(Nt - N0), abs(Jt - J0), abs(Zt - Z0), abs(Ht - H0))
        return t_eval, sol, H2, H3, drifts

    # (i) Unstable l0=6 geon exponential growth rate check + stable l0=4 quiescence
    t6, sol6, H2_6, H3_6, d6 = run_ode({6: 1.0, 2: 1e-6, 10: 1e-6}, M=36, T_max=70.0)
    assert max(d6) < 1e-7
    # Measure exponential growth rate of |a_2(t)| in clean linear regime t in [15, 35]
    a2_6 = np.abs(sol6.y[0] + 1j * sol6.y[36])
    mask_g = (t6 >= 15.0) & (t6 <= 35.0)
    slope_6 = np.polyfit(t6[mask_g], np.log(a2_6[mask_g]), 1)[0]
    assert abs(slope_6 - 0.23992398) / 0.23992398 < 1e-3, slope_6
    assert np.max(a2_6 ** 2) > 0.08  # > 8e10x amplification of 1e-12 sideband energy!
    _, _, _, H3_4, d4 = run_ode({4: 1.0, 2: 1e-3, 6: 1e-3}, M=36, T_max=50.0)
    assert max(d4) < 1e-7 and (np.max(H3_4) / H3_4[0]) < 1.001
    ok(f"Nonlinear ODE geon dichotomy: l0=6 slope={slope_6:.5f} (Floquet 0.23992), peak |a_2|^2={np.max(a2_6**2):.4f}; "
       f"l0=4 H3_max/H3_0={np.max(H3_4)/H3_4[0]:.6f}")

    # (ii) DS (4,4)+(6,6) dual cascade & truncation convergence M=50 vs M=60 up to T=300
    a0_46 = {4: 1.0 / math.sqrt(10.0), 6: 1.0 / math.sqrt(14.0)}
    _, _, H2_50, H3_50, d50 = run_ode(a0_46, M=50, T_max=300.0)
    _, _, H2_60, H3_60, d60 = run_ode(a0_46, M=60, T_max=300.0)
    assert max(d50) < 1e-7 and max(d60) < 1e-7
    conv_H2 = abs(H2_60[-1] - H2_50[-1]) / H2_60[-1]
    conv_H3 = abs(H3_60[-1] - H3_50[-1]) / H3_60[-1]
    assert conv_H2 < 1e-4 and conv_H3 < 5e-4 and (H3_60[-1] / H3_60[0]) > 100.0 and (H2_60[-1] / H2_60[0]) > 8.0
    ok(f"DS (4,4)+(6,6) dual cascade (T=300): H2/H2(0)={H2_60[-1]/H2_60[0]:.2f} (diff={conv_H2:.2e}), "
       f"H3/H3(0)={H3_60[-1]/H3_60[0]:.1f} (diff={conv_H3:.2e}), max_drift={max(d60):.2e}")

    print(f"\nALL {checks_passed}/{checks_passed} CHECKS PASSED in {time.time() - t_start:.2f}s!")


if __name__ == "__main__":
    main()
